"""Observation-only physical camera pipeline (U07.01–U07.09).

ESP32-CAM HTTP MJPEG -> latest-frame buffer -> optional local AI detector ->
camera-local IoU tracker -> PhysicalCameraObservation adapter.

Zero physical actuation, zero cloud transmission, zero recording, and zero AI
inference on simulated camera previews. Optional YOLO inference loads lazily
only when `ultralytics` + `opencv-python` are explicitly installed and local
weights are configured (no silent downloads or dependency installs).
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import os
import threading
import time
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen

from fastapi import HTTPException, Response

from mesh.contracts import (
    CameraCalibration,
    CameraDetection,
    CameraFeedState,
    CameraPosition,
    ImageBox,
    PhysicalCameraObservation,
    ValidityStatus,
    is_fresh,
    monotonic_now,
)

LOGGER = logging.getLogger(__name__)

MAX_FRAME_BYTES = 2_000_000
_SOI = b"\xff\xd8"
_EOI = b"\xff\xd9"

# Classes actually available from standard COCO pretrained YOLO models.
# Does NOT claim SUV, minibus, or emergency-vehicle recognition.
SUPPORTED_TRAFFIC_CLASSES: dict[str, str] = {
    "car": "Car",
    "bus": "Bus",
    "truck": "Truck",
    "motorcycle": "Motorcycle",
    "bicycle": "Bicycle",
    "person": "Pedestrian",
}

DETECTION_CLASS_COLORS: dict[str, tuple[str, str]] = {
    "Car": ("#16a34a", "#ffffff"),
    "Bus": ("#ea580c", "#ffffff"),
    "Truck": ("#eab308", "#0f172a"),
    "Motorcycle": ("#0891b2", "#ffffff"),
    "Bicycle": ("#0d9488", "#ffffff"),
    "Pedestrian": ("#2563eb", "#ffffff"),
}


def normalize_stream_url(raw: str) -> str:
    """Accept a full stream URL or bare IP/host (defaults to http://<host>/stream)."""
    val = raw.strip()
    if not val:
        return ""
    if val.startswith("http://") or val.startswith("https://"):
        return val
    return f"http://{val}/stream"


@dataclass(frozen=True)
class PhysicalCameraConfig:
    """Configuration for a single physical ESP32-CAM endpoint (U07.01, CH01, CH02-R3)."""

    camera_id: str
    junction_id: str
    position: CameraPosition
    stream_url: str
    enabled: bool = True
    timeout_s: float = 3.0
    stale_after_s: float = 2.0
    delayed_after_s: float = 1.0
    max_backoff_s: float = 10.0
    model_profile: str = "M02"
    model_weights_path: str = ""
    model_is_temporary: bool = False
    zones: tuple[Any, ...] = ()


@dataclass(frozen=True)
class FramePacket:
    """Single bounded latest-frame slot."""

    seq: int
    received_at_monotonic: float
    jpeg: bytes


@dataclass(frozen=True)
class RawDetection:
    class_name: str
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float


def _iou(a: ImageBox, b: ImageBox) -> float:
    ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
    ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, a.x2 - a.x1) * max(0.0, a.y2 - a.y1)
    area_b = max(0.0, b.x2 - b.x1) * max(0.0, b.y2 - b.y1)
    denom = area_a + area_b - inter
    return inter / denom if denom > 0.0 else 0.0


@dataclass
class _Track:
    track_id: int
    class_name: str
    bbox: ImageBox
    confidence: float | None
    missed: int = 0


class IoUTracker:
    """Camera-local multi-object tracker with persistent IDs and track expiration (U07.04)."""

    def __init__(self, *, iou_threshold: float = 0.3, max_missed: int = 5) -> None:
        self._iou_threshold = iou_threshold
        self._max_missed = max_missed
        self._next_id = 1
        self._tracks: dict[int, _Track] = {}

    def reset(self) -> None:
        self._tracks.clear()
        self._next_id = 1

    def update(self, detections: list[RawDetection]) -> tuple[CameraDetection, ...]:
        matched_tracks: set[int] = set()
        results: list[CameraDetection] = []

        for det in detections:
            box = ImageBox(det.x1, det.y1, det.x2, det.y2)
            best_id: int | None = None
            best_score = self._iou_threshold
            for tid, tr in self._tracks.items():
                if tid in matched_tracks or tr.class_name != det.class_name:
                    continue
                score = _iou(tr.bbox, box)
                if score >= best_score:
                    best_score = score
                    best_id = tid
            if best_id is None:
                best_id = self._next_id
                self._next_id += 1
                self._tracks[best_id] = _Track(best_id, det.class_name, box, det.confidence, 0)
            else:
                tr = self._tracks[best_id]
                tr.bbox = box
                tr.confidence = det.confidence
                tr.missed = 0
            matched_tracks.add(best_id)
            results.append(
                CameraDetection(
                    track_id=best_id,
                    class_name=det.class_name,
                    bbox=box,
                    confidence=det.confidence,
                )
            )

        for tid in list(self._tracks.keys()):
            if tid not in matched_tracks:
                self._tracks[tid].missed += 1
                if self._tracks[tid].missed > self._max_missed:
                    del self._tracks[tid]

        return tuple(results)


class OptionalYoloDetector:
    """Lazy local YOLO-family detector wrapper (U07.03).

    Never downloads weights or installs dependencies automatically. Activates only
    when `ultralytics` and `cv2` are installed AND a local weights file is provided
    via `MESH_YOLO_WEIGHTS` or constructor argument.
    """

    def __init__(
        self,
        *,
        weights_path: str | None = None,
        conf_threshold: float = 0.35,
        imgsz: int = 640,
        device: str = "cpu",
        min_interval_s: float = 0.15,
    ) -> None:
        self._weights_path = weights_path or os.getenv("MESH_YOLO_WEIGHTS", "").strip()
        self._conf = conf_threshold
        self._imgsz = imgsz
        self._device = device
        self.min_interval_s = max(0.05, min_interval_s)
        self._model: Any = None
        self._cv2: Any = None
        self._np: Any = None
        self._init_done = False
        self._lock = threading.Lock()
        self.status_reason: str = "Not initialized"
        self.model_name: str | None = None

    def ensure_loaded(self) -> bool:
        with self._lock:
            if self._init_done:
                return self._model is not None
            self._init_done = True
            if not self._weights_path:
                self.status_reason = "No local weights configured (MESH_YOLO_WEIGHTS)"
                return False
            if not os.path.isfile(self._weights_path):
                self.status_reason = f"Weights file not found: {self._weights_path}"
                return False
            try:
                import cv2  # type: ignore[import-not-found]
                import numpy as np  # type: ignore[import-not-found]
                from ultralytics import YOLO  # type: ignore[import-not-found]
            except ImportError as exc:
                self.status_reason = f"Optional AI dependency missing ({exc.name})"
                return False
            try:
                self._model = YOLO(self._weights_path)
                self._cv2 = cv2
                self._np = np
                self.model_name = os.path.basename(self._weights_path)
                self.status_reason = f"Loaded {self.model_name} on {self._device}"
                return True
            except Exception as exc:
                LOGGER.warning("Failed to load optional YOLO model: %s", exc)
                self.status_reason = f"Model load failed: {exc}"
                return False

    def detect_jpeg(self, jpeg: bytes) -> tuple[list[RawDetection] | None, int | None, int | None]:
        if not self.ensure_loaded():
            return None, None, None
        try:
            arr = self._np.frombuffer(jpeg, dtype=self._np.uint8)
            frame = self._cv2.imdecode(arr, self._cv2.IMREAD_COLOR)
            if frame is None:
                return None, None, None
            h, w = int(frame.shape[0]), int(frame.shape[1])
            with self._lock:
                results = self._model.predict(
                    source=frame,
                    conf=self._conf,
                    imgsz=self._imgsz,
                    device=self._device,
                    verbose=False,
                )
            detections: list[RawDetection] = []
            if results:
                res = results[0]
                names = getattr(res, "names", {})
                boxes = getattr(res, "boxes", None)
                if boxes is not None:
                    for box in boxes:
                        cls_idx = int(box.cls[0])
                        raw_name = str(names.get(cls_idx, "")).lower()
                        display_cls = SUPPORTED_TRAFFIC_CLASSES.get(raw_name)
                        if display_cls is None:
                            continue
                        x1, y1, x2, y2 = (float(v) for v in box.xyxy[0].tolist())
                        conf = float(box.conf[0])
                        detections.append(RawDetection(display_cls, x1, y1, x2, y2, conf))
            return detections, w, h
        except Exception as exc:
            LOGGER.warning("Optional AI inference error: %s", exc)
            return None, None, None

    def release(self) -> None:
        with self._lock:
            self._model = None
            self._cv2 = None
            self._np = None
            self._init_done = False
            self.status_reason = "Released"


class PhysicalCameraWorker:
    """Bounded acquisition + optional AI/tracking worker for one ESP32-CAM (U07.02/U07.08, CH01–CH11)."""

    def __init__(self, config: PhysicalCameraConfig, detector: OptionalYoloDetector) -> None:
        from mesh.camera_intelligence import CameraByteTracker, DEFAULTS

        self.config = config
        self._detector = detector
        self._defaults = DEFAULTS
        self._tracker = CameraByteTracker(defaults=DEFAULTS)
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._acq_thread: threading.Thread | None = None
        self._ai_thread: threading.Thread | None = None
        self._frame: FramePacket | None = None
        self._last_ai_seq: int = -1
        self._observation: PhysicalCameraObservation | None = None
        self._connected: bool = False
        self._last_error: str = ""
        self._recovery_streak: int = 0
        self._calibration = CameraCalibration()

    @property
    def is_running(self) -> bool:
        return self._acq_thread is not None and self._acq_thread.is_alive()

    def set_zones(self, zones: tuple[Any, ...]) -> None:
        """Update normalized CH01 zones live without interrupting the camera stream."""
        with self._lock:
            self.config = PhysicalCameraConfig(
                camera_id=self.config.camera_id,
                junction_id=self.config.junction_id,
                position=self.config.position,
                stream_url=self.config.stream_url,
                enabled=self.config.enabled,
                timeout_s=self.config.timeout_s,
                stale_after_s=self.config.stale_after_s,
                delayed_after_s=self.config.delayed_after_s,
                max_backoff_s=self.config.max_backoff_s,
                model_profile=self.config.model_profile,
                model_weights_path=self.config.model_weights_path,
                model_is_temporary=self.config.model_is_temporary,
                zones=tuple(zones),
            )

    def start(self) -> None:
        if self.is_running or not self.config.enabled or not self.config.stream_url:
            return
        self._stop.clear()
        self._tracker.reset()
        self._recovery_streak = 0
        self._last_ai_seq = -1
        self._acq_thread = threading.Thread(target=self._acquire_loop, daemon=True, name=f"cam-acq-{self.config.camera_id}")
        self._ai_thread = threading.Thread(target=self._ai_loop, daemon=True, name=f"cam-ai-{self.config.camera_id}")
        self._acq_thread.start()
        self._ai_thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._acq_thread is not None:
            self._acq_thread.join(timeout=1.5)
            self._acq_thread = None
        if self._ai_thread is not None:
            self._ai_thread.join(timeout=1.5)
            self._ai_thread = None
        with self._lock:
            self._connected = False
            self._frame = None
            self._observation = None
            self._recovery_streak = 0
            self._tracker.reset()

    def latest_frame(self) -> FramePacket | None:
        with self._lock:
            return self._frame

    def health_summary(self) -> tuple[str, str]:
        """Return independent (camera_health, ai_health) statuses (CH11.03)."""
        now = monotonic_now()
        with self._lock:
            frame = self._frame
            obs = self._observation
            err = self._last_error
        if frame is None:
            cam_h = f"offline ({err})" if err else "offline"
        else:
            age = max(0.0, now - frame.received_at_monotonic)
            if age > self.config.stale_after_s:
                cam_h = f"stale ({age:.1f}s)"
            elif age > self.config.delayed_after_s:
                cam_h = f"delayed ({age:.1f}s)"
            else:
                cam_h = "ok"

        if obs is not None and obs.validity == "valid" and is_fresh(obs.frame_at_monotonic, self.config.stale_after_s, now):
            ai_h = "ok"
        else:
            ai_h = self._detector.status_reason or "unavailable"
        return cam_h, ai_h

    def feed_state(self) -> tuple[CameraFeedState, str]:
        now = monotonic_now()
        with self._lock:
            frame = self._frame
            obs = self._observation
            err = self._last_error
        if frame is None:
            return ("DISCONNECTED", err or "No frame received")
        age = max(0.0, now - frame.received_at_monotonic)
        if age > self.config.stale_after_s:
            return ("STALE", f"Frame age {age:.1f}s > {self.config.stale_after_s:.1f}s")
        if age > self.config.delayed_after_s:
            return ("DELAYED", f"Frame delayed ({age:.1f}s)")
        # Never show AI LIVE unless the completed observation corresponds to a fresh frame.
        if (
            obs is not None
            and obs.validity == "valid"
            and is_fresh(obs.frame_at_monotonic, self.config.stale_after_s, now)
        ):
            tmp = " (temp)" if self.config.model_is_temporary else ""
            return ("AI LIVE", f"{obs.model_name or self.config.model_profile}{tmp}")
        return ("CAMERA LIVE", self._detector.status_reason)

    def observation(self) -> PhysicalCameraObservation:
        from mesh.camera_intelligence import evaluate_zones

        now = monotonic_now()
        with self._lock:
            frame = self._frame
            obs = self._observation
            zones = self.config.zones
            streak = self._recovery_streak
        cam_h, ai_h = self.health_summary()
        unobserved = evaluate_zones(zones, (), observed=False, defaults=self._defaults) if zones else ()
        if frame is None:
            return PhysicalCameraObservation(
                camera_id=self.config.camera_id,
                junction_id=self.config.junction_id,
                position=self.config.position,
                source="physical_camera",
                frame_seq=0,
                frame_at_monotonic=0.0,
                observed_at_monotonic=now,
                validity="unavailable",
                image_width=None,
                image_height=None,
                detections=(),
                calibration=self._calibration,
                metric_positions_available=False,
                model_profile=self.config.model_profile,
                model_is_temporary=self.config.model_is_temporary,
                camera_health=cam_h,
                ai_health=ai_h,
                zone_states=unobserved,
                fallback_active=True,
                recovery_ready=False,
            )
        if not is_fresh(frame.received_at_monotonic, self.config.stale_after_s, now):
            return PhysicalCameraObservation(
                camera_id=self.config.camera_id,
                junction_id=self.config.junction_id,
                position=self.config.position,
                source="physical_camera",
                frame_seq=frame.seq,
                frame_at_monotonic=frame.received_at_monotonic,
                observed_at_monotonic=now,
                validity="stale",
                image_width=obs.image_width if obs else None,
                image_height=obs.image_height if obs else None,
                detections=(),
                calibration=self._calibration,
                metric_positions_available=False,
                model_profile=self.config.model_profile,
                model_is_temporary=self.config.model_is_temporary,
                camera_health=cam_h,
                ai_health=ai_h,
                zone_states=unobserved,
                fallback_active=True,
                recovery_ready=False,
            )
        if obs is not None and (obs.frame_seq == frame.seq or is_fresh(obs.frame_at_monotonic, self.config.stale_after_s, now)):
            return PhysicalCameraObservation(
                camera_id=obs.camera_id,
                junction_id=obs.junction_id,
                position=obs.position,
                source=obs.source,
                frame_seq=obs.frame_seq,
                frame_at_monotonic=obs.frame_at_monotonic,
                observed_at_monotonic=obs.observed_at_monotonic,
                validity=obs.validity,
                image_width=obs.image_width,
                image_height=obs.image_height,
                detections=obs.detections,
                calibration=obs.calibration,
                metric_positions_available=False,
                model_name=obs.model_name,
                model_profile=self.config.model_profile,
                model_is_temporary=self.config.model_is_temporary,
                camera_health=cam_h,
                ai_health=ai_h,
                zone_states=evaluate_zones(zones, obs.detections, observed=True, defaults=self._defaults) if zones else (),
                fallback_active=False,
                recovery_ready=streak >= self._defaults.recovery_min_samples,
            )
        return PhysicalCameraObservation(
            camera_id=self.config.camera_id,
            junction_id=self.config.junction_id,
            position=self.config.position,
            source="physical_camera",
            frame_seq=frame.seq,
            frame_at_monotonic=frame.received_at_monotonic,
            observed_at_monotonic=now,
            validity="valid",
            image_width=None,
            image_height=None,
            detections=(),
            calibration=self._calibration,
            metric_positions_available=False,
            model_profile=self.config.model_profile,
            model_is_temporary=self.config.model_is_temporary,
            camera_health=cam_h,
            ai_health=ai_h,
            zone_states=unobserved,
            fallback_active=True,
            recovery_ready=False,
        )

    def _acquire_loop(self) -> None:
        backoff = 0.5
        seq = 0
        url = normalize_stream_url(self.config.stream_url)
        while not self._stop.is_set():
            try:
                with urlopen(url, timeout=self.config.timeout_s) as resp:
                    with self._lock:
                        self._connected = True
                        self._last_error = ""
                    backoff = 0.5
                    buf = bytearray()
                    while not self._stop.is_set():
                        chunk = resp.read(16384)
                        if not chunk:
                            break
                        buf.extend(chunk)
                        if len(buf) > MAX_FRAME_BYTES:
                            # Keep tail only to prevent unbounded memory growth.
                            del buf[:-65536]
                        start = buf.find(_SOI)
                        if start < 0:
                            continue
                        end = buf.find(_EOI, start + 2)
                        if end < 0:
                            continue
                        jpeg = bytes(buf[start : end + 2])
                        del buf[: end + 2]
                        seq += 1
                        pkt = FramePacket(seq=seq, received_at_monotonic=monotonic_now(), jpeg=jpeg)
                        with self._lock:
                            self._frame = pkt
            except (URLError, TimeoutError, OSError, ValueError) as exc:
                with self._lock:
                    self._connected = False
                    self._last_error = str(exc)
                    self._recovery_streak = 0
                    self._tracker.reset()
                    self._observation = None
            if self._stop.wait(backoff):
                break
            backoff = min(self.config.max_backoff_s, backoff * 2.0)

    def _ai_loop(self) -> None:
        while not self._stop.wait(self._detector.min_interval_s):
            with self._lock:
                frame = self._frame
                zones = self.config.zones
            if frame is None or frame.seq == self._last_ai_seq:
                continue
            if not is_fresh(frame.received_at_monotonic, self.config.stale_after_s):
                with self._lock:
                    self._observation = None
                    self._recovery_streak = 0
                    self._tracker.reset()
                continue
            raw_dets, w, h = self._detector.detect_jpeg(frame.jpeg)
            if raw_dets is None or not w or not h:
                continue
            self._last_ai_seq = frame.seq
            tracks = self._tracker.update(
                raw_dets,
                timestamp_s=frame.received_at_monotonic,
                img_w=w,
                img_h=h,
                zones=zones,
            )
            obs = PhysicalCameraObservation(
                camera_id=self.config.camera_id,
                junction_id=self.config.junction_id,
                position=self.config.position,
                source="physical_camera",
                frame_seq=frame.seq,
                frame_at_monotonic=frame.received_at_monotonic,
                observed_at_monotonic=monotonic_now(),
                validity="valid",
                image_width=w,
                image_height=h,
                detections=tracks,
                calibration=self._calibration,
                metric_positions_available=False,
                model_name=self._detector.model_name,
                model_profile=self.config.model_profile,
                model_is_temporary=self.config.model_is_temporary,
            )
            with self._lock:
                # Guard against writing stale detections after disconnect.
                if self._frame is not None and is_fresh(frame.received_at_monotonic, self.config.stale_after_s):
                    self._observation = obs
                    self._recovery_streak += 1


class PhysicalCameraManager:
    """Manages configured ESP32-CAM workers (max 2 per junction: MD-01 A/B) and shared detector cache."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._detector = OptionalYoloDetector()
        self._detectors_by_weights: dict[str, OptionalYoloDetector] = {}
        self._workers: dict[str, PhysicalCameraWorker] = {}

    @property
    def detector(self) -> OptionalYoloDetector:
        return self._detector

    def _detector_for(self, weights_path: str) -> OptionalYoloDetector:
        key = weights_path.strip()
        if not key:
            return self._detector
        det = self._detectors_by_weights.get(key)
        if det is None:
            det = OptionalYoloDetector(weights_path=key)
            self._detectors_by_weights[key] = det
        return det

    def configure(self, config: PhysicalCameraConfig) -> PhysicalCameraConfig:
        profile = config.model_profile if config.model_profile in ("M01", "M02") else "M02"
        clean = PhysicalCameraConfig(
            camera_id=config.camera_id.strip(),
            junction_id=config.junction_id.strip().upper(),
            position=config.position,
            stream_url=normalize_stream_url(config.stream_url),
            enabled=config.enabled,
            timeout_s=max(0.5, float(config.timeout_s)),
            stale_after_s=max(0.5, float(config.stale_after_s)),
            delayed_after_s=max(0.2, float(config.delayed_after_s)),
            max_backoff_s=max(1.0, float(config.max_backoff_s)),
            model_profile=profile,
            model_weights_path=config.model_weights_path.strip(),
            model_is_temporary=bool(config.model_is_temporary),
            zones=tuple(config.zones),
        )
        if not clean.camera_id:
            raise ValueError("Camera ID is required")
        with self._lock:
            # Ensure only one camera occupies a given (junction_id, position) slot.
            for cid, w in list(self._workers.items()):
                if cid != clean.camera_id and w.config.junction_id == clean.junction_id and w.config.position == clean.position:
                    w.stop()
                    del self._workers[cid]
            old = self._workers.get(clean.camera_id)
            if old is not None:
                old.stop()
            det = self._detector_for(clean.model_weights_path)
            self._workers[clean.camera_id] = PhysicalCameraWorker(clean, det)
        return clean

    def update_zones(self, camera_id: str, zones: tuple[Any, ...]) -> bool:
        with self._lock:
            worker = self._workers.get(camera_id)
        if worker is None:
            return False
        worker.set_zones(zones)
        return True

    def connect(self, camera_id: str) -> bool:
        with self._lock:
            worker = self._workers.get(camera_id)
        if worker is None:
            return False
        worker.start()
        return True

    def disconnect(self, camera_id: str) -> bool:
        with self._lock:
            worker = self._workers.get(camera_id)
        if worker is None:
            return False
        worker.stop()
        return True

    def remove(self, camera_id: str) -> bool:
        with self._lock:
            worker = self._workers.pop(camera_id, None)
        if worker is None:
            return False
        worker.stop()
        return True

    def list_cameras(self) -> list[PhysicalCameraWorker]:
        with self._lock:
            return list(self._workers.values())

    def get_camera(self, camera_id: str) -> PhysicalCameraWorker | None:
        with self._lock:
            return self._workers.get(camera_id)

    def get_for_slot(self, junction_id: str, position: CameraPosition) -> PhysicalCameraWorker | None:
        with self._lock:
            for worker in self._workers.values():
                if worker.config.junction_id == junction_id and worker.config.position == position and worker.config.enabled:
                    return worker
        return None

    def stop_all(self) -> None:
        with self._lock:
            workers = list(self._workers.values())
            extra_detectors = list(self._detectors_by_weights.values())
            self._detectors_by_weights.clear()
        for worker in workers:
            worker.stop()
        self._detector.release()
        for det in extra_detectors:
            det.release()


_DEFAULT_CAMERA_MANAGER = PhysicalCameraManager()


def get_physical_camera_manager() -> PhysicalCameraManager:
    return _DEFAULT_CAMERA_MANAGER


def mount_physical_camera_routes(app: Any) -> None:
    """Serve latest fresh JPEG frame locally with no-store headers; no recording."""

    @app.get("/mesh-camera/{camera_id}.jpg")
    def get_camera_frame(camera_id: str) -> Response:
        worker = get_physical_camera_manager().get_camera(camera_id)
        if worker is None:
            raise HTTPException(status_code=404)
        pkt = worker.latest_frame()
        if pkt is None or not is_fresh(pkt.received_at_monotonic, worker.config.stale_after_s):
            return Response(status_code=204, headers={"Cache-Control": "no-store"})
        return Response(pkt.jpeg, media_type="image/jpeg", headers={"Cache-Control": "no-store"})

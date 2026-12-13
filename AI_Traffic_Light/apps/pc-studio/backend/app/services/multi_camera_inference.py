"""One background inference service using the latest frame from every available camera."""
from __future__ import annotations

from threading import Event, Lock, Thread
import time
from typing import Any

from app.core.logging_config import get_logger
from app.services.inference import inference_service
from app.services.camera_frames import camera_frame_service
from app.services.crosswalk_signals import crosswalk_signal_service
from app.services.remote_camera_manager import remote_camera_manager
from app.services.runtime_settings import runtime_settings_service
from app.services.experimental_tracking import ExperimentalTrackingService

logger = get_logger(__name__)
STALE_RESULT_MS = 5000


def _is_new_source_frame(previous: tuple[Any, ...] | None, current: tuple[Any, ...]) -> bool:
    """Accept fresh source samples; reconnect frame-number resets are allowed."""
    if previous is None:
        return True
    if previous[:2] != current[:2]:  # Model or confidence was changed.
        return True
    return current[3] > previous[3]  # Timestamp beats a potentially reset frame number.


class MultiCameraInferenceService:
    def __init__(self, *, tracking_service=None) -> None:
        self._experimental = tracking_service or ExperimentalTrackingService(remote_camera_manager)
        self._stop = Event()
        self._lock = Lock()
        self._thread: Thread | None = None
        self._results: dict[str, dict[str, Any]] = {}
        self._keys: dict[str, tuple[Any, ...]] = {}
        self._tokens: dict[str, tuple[tuple[bool, int], int]] = {}

    def _tracking_call(self, method, *args):
        try:
            return getattr(self._experimental, method)(*args)
        except Exception as exc:
            logger.warning("Experimental tracking unavailable", extra={"error":str(exc)[:200]})
            self._experimental.clear()
            return None

    def reset_experimental_tracking(self):
        self._tracking_call("clear")

    def start(self) -> None:
        with self._lock:
            if self._thread and self._thread.is_alive():
                return
            self._stop.clear()
            self._thread = Thread(target=self._run, name="aitl-multi-camera-ai", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self.reset_experimental_tracking()
        thread = self._thread
        if thread and thread.is_alive():
            thread.join(timeout=2.0)
        with self._lock:
            # A slow inference may outlive the bounded join. Keep its reference so
            # start() cannot clear the stop flag and launch a second worker.
            if thread is self._thread and not (thread and thread.is_alive()):
                self._thread = None
            self._results.clear()
            self._keys.clear()
            self._tokens.clear()

    @staticmethod
    def _result_is_current(source_id, item, token) -> bool:
        timestamp = (item.get("diagnostics") or {}).get("source_timestamp_ms")
        return bool(token is not None and isinstance(timestamp, int)
                    and remote_camera_manager.observation_is_current(source_id, token, timestamp))

    def result(self, source_id: str) -> dict[str, Any]:
        with self._lock:
            item = self._results.get(source_id)
            token = self._tokens.get(source_id)
            payload = dict(item) if item else {"source_id": source_id, "frame": None, "error": None}
        frame = payload.get("frame")
        now_ms = int(time.time() * 1000)
        timestamp = frame.get("timestamp_ms") if isinstance(frame, dict) else None
        if timestamp is None:
            timestamp = (payload.get("diagnostics") or {}).get("source_timestamp_ms")
        age = now_ms - timestamp if isinstance(timestamp, (int, float)) else None
        if item is not None and not self._result_is_current(source_id, item, token):
            payload["frame"], payload["error"] = None, "Camera observation unavailable"
        elif frame is not None and payload.get("model_id") != inference_service.status()["active_model_id"]:
            payload["frame"], payload["error"] = None, "Model changed"
        elif frame is not None and (age is None or not 0 <= age <= STALE_RESULT_MS):
            payload["frame"], payload["error"] = None, "Frame is stale"
        payload["diagnostics"] = {
            **(payload.get("diagnostics") or {}),
            "frame_age_ms": round(age) if age is not None and age >= 0 else None,
            "fresh": payload.get("frame") is not None and payload.get("error") is None,
        }
        if self._experimental.enabled:
            payload["experimental_tracking"] = self._tracking_call("result", source_id) or {
                "enabled":True,"state":"unavailable","experimental":True,
                "authoritative":False,"physical_output_allowed":False,"tracks":[]}
        return payload

    def _run(self) -> None:
        while not self._stop.is_set():
            start = time.monotonic()
            try:
                settings = runtime_settings_service.get()
                model_id = inference_service.status()["active_model_id"]
                if model_id is None:
                    self.reset_experimental_tracking()
                    with self._lock:
                        self._results.clear()
                        self._keys.clear()
                        self._tokens.clear()
                else:
                    inputs = remote_camera_manager.inference_inputs()
                    tracking_model = (model_id, settings["default_confidence"])
                    self._tracking_call("prepare", inputs, tracking_model)
                    seen = {frame.source_id for frame, _ in inputs}
                    with self._lock:
                        for source_id in list(self._results):
                            if source_id not in seen:
                                self._results.pop(source_id, None)
                                self._keys.pop(source_id, None)
                                self._tokens.pop(source_id, None)
                    for frame, token in inputs:
                        if self._stop.is_set():
                            break
                        key = (model_id, settings["default_confidence"], frame.frame_number, frame.received_at_ms)
                        if not remote_camera_manager.observation_is_current(frame.source_id, token, frame.received_at_ms):
                            continue
                        with self._lock:
                            if (self._tokens.get(frame.source_id) == token
                                    and not _is_new_source_frame(self._keys.get(frame.source_id), key)):
                                continue
                        started_inference = time.perf_counter()
                        try:
                            result = inference_service.detect_frame(frame, confidence_threshold=settings["default_confidence"])
                            if inference_service.status()["active_model_id"] != model_id:
                                break
                            item = {"source_id": frame.source_id, "frame": result, "error": None, "model_id": model_id}
                        except Exception as exc:  # One failed camera must not stop others.
                            logger.warning("Camera AI inference failed", extra={"source_id": frame.source_id, "error": str(exc)})
                            item = {"source_id": frame.source_id, "frame": None, "error": str(exc)[:200], "model_id": model_id}
                            self._tracking_call("fail", frame.source_id, exc)
                        item["diagnostics"] = {
                            "inference_latency_ms": round((time.perf_counter() - started_inference) * 1000, 2),
                            "source_timestamp_ms": frame.received_at_ms,
                            "source_frame_number": frame.frame_number,
                            "source_origin": frame.origin,
                        }
                        if not remote_camera_manager.observation_is_current(frame.source_id, token, frame.received_at_ms):
                            continue
                        with self._lock:
                            # Stop may finish while inference is still blocked; discard
                            # that late result instead of reviving the cleared cache.
                            if self._stop.is_set():
                                return
                            self._results[frame.source_id] = item
                            self._keys[frame.source_id] = key
                            self._tokens[frame.source_id] = token
                        if item["error"] is None:
                            self._tracking_call("submit", frame, token, result, tracking_model)
                    if not self._stop.is_set():
                        self._tracking_call("drain")
                # Publish per-camera detections to the correct simulated crossing
                # irrespective of whether the Network page is currently open.
                with self._lock:
                    snapshot = dict(self._results)
                    tokens = dict(self._tokens)
                snapshot = {source_id: item for source_id, item in snapshot.items()
                            if self._result_is_current(source_id, item, tokens.get(source_id))}
                active_model_id = inference_service.status()["active_model_id"]
                simulation_enabled = camera_frame_service.simulation_enabled
                now_ms = int(time.time() * 1000)
                virtual_preview = not simulation_enabled and bool(active_model_id) and any(
                    item.get("error") is None and item.get("model_id") == active_model_id
                    and isinstance(item.get("frame"), dict)
                    and isinstance(item["frame"].get("timestamp_ms"), (int, float))
                    and 0 <= now_ms - item["frame"]["timestamp_ms"] <= STALE_RESULT_MS
                    for item in snapshot.values()
                )
                # Do not forward completed AI observations during shutdown.
                if self._stop.is_set():
                    return
                crosswalk_signal_service.ingest_camera_results(
                    snapshot,
                    simulation_enabled=simulation_enabled,
                    simulation_paused=camera_frame_service.simulation_paused,
                    virtual_preview=virtual_preview,
                    model_id=active_model_id,
                )
            except Exception:
                logger.exception("Global multi-camera inference iteration failed")
            try:
                interval = runtime_settings_service.get()["inference_interval_ms"] / 1000
            except Exception:
                interval = 0.5
            self._stop.wait(max(0.01, interval - (time.monotonic() - start)))


multi_camera_inference_service = MultiCameraInferenceService()

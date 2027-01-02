"""Camera intelligence pipeline (CH01–CH11, CH-I01–CH-I06).

Pure-Python, bounded, observation-only processing for physical camera feeds:
- CH01: Normalized image-space polygon zones (no manual calibration).
- CH02-R3: Model profile metadata (M01 miniature custom / M02 full-size pretrained).
- CH03 / CH10-B: Timestamp-based ByteTrack-style two-stage association with bounded
  lost-track retention (distinct from fresh observations).
- CH04 / CH05.02-R2 / CH06-B: Bottom-centre smoothed movement direction, SC01–SC06
  size-ratio relative speed (no physical km/h), and trend-based acceleration class.
- CH07-A / CH08-R1 / CH09-R3: Zone-based vehicle queues, waiting pedestrians, and
  separate crossing occupancy (unobserved != zero demand).
- CH11: Delayed/stale gating and adaptive-compatible fallback/recovery status.

No adaptive control, no physical actuation, no AI inference on simulation feeds.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import math
import statistics
from typing import Any, Literal

from mesh.contracts import CameraDetection, ImageBox

ZoneType = Literal["vehicle_inbound", "vehicle_outbound", "ped_waiting", "ped_crossing"]
MovementDir = Literal["stationary", "forward", "lateral", "reverse", "unknown"]
AccelState = Literal["accelerating", "steady", "decelerating", "stopped", "unknown"]
ModelProfileId = Literal["M01", "M02"]

VALID_ZONE_TYPES: tuple[ZoneType, ...] = (
    "vehicle_inbound",
    "vehicle_outbound",
    "ped_waiting",
    "ped_crossing",
)

ZONE_TYPE_LABELS: dict[ZoneType, str] = {
    "vehicle_inbound": "Vehicle Inbound / Queue",
    "vehicle_outbound": "Vehicle Outbound",
    "ped_waiting": "Pedestrian Waiting",
    "ped_crossing": "Pedestrian Crossing",
}

ZONE_TYPE_COLORS: dict[ZoneType, str] = {
    "vehicle_inbound": "#ea580c",   # orange
    "vehicle_outbound": "#16a34a",  # green
    "ped_waiting": "#2563eb",       # blue
    "ped_crossing": "#7c3aed",      # purple
}

BEHAVIOR_COLORS: dict[str, str] = {
    "moving": "#22c55e",      # green
    "slow_ped": "#eab308",    # yellow
    "waiting": "#f97316",     # orange
    "stationary": "#94a3b8",  # grey
    "unreliable": "#94a3b8",  # grey outlined dot
}

VEHICLE_CLASSES: frozenset[str] = frozenset({"Car", "Bus", "Truck", "Motorcycle", "Bicycle"})
PEDESTRIAN_CLASSES: frozenset[str] = frozenset({"Pedestrian"})

MODEL_PROFILES: dict[ModelProfileId, dict[str, str]] = {
    "M01": {
        "label": "M01 · Miniature Custom",
        "description": "Custom YOLO fine-tuned for miniature demonstration objects.",
        "default_kind": "custom",
    },
    "M02": {
        "label": "M02 · Pretrained Road Users",
        "description": "Pretrained YOLO model for full-size road users (COCO).",
        "default_kind": "pretrained",
    },
}


@dataclass(frozen=True)
class CameraIntelligenceDefaults:
    """Centralized provisional defaults for CH03–CH11 / TM02 (unvalidated starting values)."""

    position_history_s: float = 0.5
    ref_min_samples: int = 5
    speed_trend_window_s: float = 1.0
    stationary_confirm_s: float = 1.0
    lost_track_retention_s: float = 1.0
    delayed_obs_s: float = 1.0
    stale_obs_s: float = 2.0
    edge_clip_margin: float = 0.015
    min_box_norm_size: float = 0.012
    min_box_confidence: float = 0.35
    stationary_speed_eps: float = 0.03
    slow_ped_speed_max: float = 0.08
    direction_min_speed: float = 0.02
    accel_trend_eps: float = 0.04
    recovery_min_samples: int = 3
    motion_vector_scale: float = 160.0
    max_demand_icons: int = 8
    max_tracks: int = 128
    max_history_len: int = 40


DEFAULTS = CameraIntelligenceDefaults()


@dataclass(frozen=True)
class CameraZone:
    """Normalized image-space polygon zone (CH01)."""

    zone_id: str
    name: str
    zone_type: ZoneType
    points: tuple[tuple[float, float], ...]
    expected_direction: tuple[float, float] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "zone_id": self.zone_id,
            "name": self.name,
            "zone_type": self.zone_type,
            "points": [[round(x, 4), round(y, 4)] for x, y in self.points],
            "expected_direction": (
                [round(self.expected_direction[0], 4), round(self.expected_direction[1], 4)]
                if self.expected_direction is not None
                else None
            ),
        }

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> CameraZone | None:
        ztype = str(raw.get("zone_type", ""))
        if ztype not in VALID_ZONE_TYPES:
            return None
        pts_raw = raw.get("points")
        if not isinstance(pts_raw, list) or len(pts_raw) < 3:
            return None
        pts: list[tuple[float, float]] = []
        for p in pts_raw:
            if not isinstance(p, (list, tuple)) or len(p) != 2:
                return None
            x, y = float(p[0]), float(p[1])
            if not (math.isfinite(x) and math.isfinite(y)):
                return None
            pts.append((max(0.0, min(1.0, x)), max(0.0, min(1.0, y))))
        dir_raw = raw.get("expected_direction")
        exp_dir: tuple[float, float] | None = None
        if isinstance(dir_raw, (list, tuple)) and len(dir_raw) == 2:
            dx, dy = float(dir_raw[0]), float(dir_raw[1])
            norm = math.hypot(dx, dy)
            if math.isfinite(norm) and norm > 1e-6:
                exp_dir = (dx / norm, dy / norm)
        zid = str(raw.get("zone_id", "")).strip() or f"zone-{len(pts)}"
        name = str(raw.get("name", zid)).strip() or zid
        return cls(zone_id=zid, name=name, zone_type=ztype, points=tuple(pts), expected_direction=exp_dir)  # type: ignore[arg-type]


def point_in_polygon(nx: float, ny: float, points: tuple[tuple[float, float], ...]) -> bool:
    """Ray-casting point-in-polygon check in normalized image coordinates."""
    n = len(points)
    if n < 3:
        return False
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = points[i]
        xj, yj = points[j]
        if (yi > ny) != (yj > ny):
            denom = yj - yi
            if abs(denom) > 1e-12:
                x_int = (xj - xi) * (ny - yi) / denom + xi
                if nx < x_int:
                    inside = not inside
        j = i
    return inside


def _iou(a: ImageBox, b: ImageBox) -> float:
    ix1, iy1 = max(a.x1, b.x1), max(a.y1, b.y1)
    ix2, iy2 = min(a.x2, b.x2), min(a.y2, b.y2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, a.x2 - a.x1) * max(0.0, a.y2 - a.y1)
    area_b = max(0.0, b.x2 - b.x1) * max(0.0, b.y2 - b.y1)
    denom = area_a + area_b - inter
    return inter / denom if denom > 0.0 else 0.0


def _is_box_reliable(
    nx1: float,
    ny1: float,
    nx2: float,
    ny2: float,
    conf: float,
    cfg: CameraIntelligenceDefaults,
) -> bool:
    """SC06: exclude clipped, degenerate, or low-confidence boxes from size/position histories."""
    if conf < cfg.min_box_confidence:
        return False
    m = cfg.edge_clip_margin
    if nx1 <= m or ny1 <= m or nx2 >= 1.0 - m or ny2 >= 1.0 - m:
        return False
    if (nx2 - nx1) < cfg.min_box_norm_size or (ny2 - ny1) < cfg.min_box_norm_size:
        return False
    return True


@dataclass
class TrackMotionState:
    """Per-track bounded observation history and derived CH04–CH10 state."""

    track_id: int
    class_name: str
    bbox: ImageBox
    confidence: float | None
    last_seen_s: float
    retained: bool = False
    pos_hist: deque[tuple[float, float, float]] = field(default_factory=lambda: deque(maxlen=DEFAULTS.max_history_len))
    size_init: list[tuple[float, float]] = field(default_factory=list)
    ref_w: float | None = None
    ref_h: float | None = None
    speed_hist: deque[tuple[float, float]] = field(default_factory=lambda: deque(maxlen=DEFAULTS.max_history_len))
    smoothed_speed: float | None = None
    speed_confidence: float | None = None
    movement_dir: MovementDir = "unknown"
    accel_state: AccelState = "unknown"
    stationary_since_s: float | None = None
    stationary_s: float = 0.0
    zone_ids: tuple[str, ...] = ()


class CameraByteTracker:
    """Timestamp-based ByteTrack-style two-stage tracker with bounded lost-track retention (CH03, CH10-B).

    Associates high-confidence detections first, then recovers temporarily occluded/low-confidence
    tracks in a second pass. Uses wall-clock monotonic duration (`lost_track_retention_s`) rather
    than frame count so retention remains consistent across variable ESP32-CAM frame rates.
    """

    def __init__(
        self,
        *,
        high_conf: float = 0.45,
        low_conf: float = 0.15,
        iou_high: float = 0.30,
        iou_low: float = 0.20,
        defaults: CameraIntelligenceDefaults = DEFAULTS,
    ) -> None:
        self._high_conf = high_conf
        self._low_conf = low_conf
        self._iou_high = iou_high
        self._iou_low = iou_low
        self._cfg = defaults
        self._next_id = 1
        self._tracks: dict[int, TrackMotionState] = {}

    def reset(self) -> None:
        self._tracks.clear()
        self._next_id = 1

    def _associate(
        self,
        candidates: list[tuple[str, ImageBox, float]],
        track_ids: list[int],
        iou_thresh: float,
    ) -> tuple[list[tuple[int, tuple[str, ImageBox, float]]], list[tuple[str, ImageBox, float]], set[int]]:
        pairs: list[tuple[float, int, int]] = []
        for d_idx, (cls_name, box, _) in enumerate(candidates):
            for tid in track_ids:
                tr = self._tracks[tid]
                if tr.class_name != cls_name:
                    continue
                score = _iou(tr.bbox, box)
                if score >= iou_thresh:
                    pairs.append((score, tid, d_idx))
        pairs.sort(key=lambda item: item[0], reverse=True)
        matched_tids: set[int] = set()
        matched_dets: set[int] = set()
        matches: list[tuple[int, tuple[str, ImageBox, float]]] = []
        for _, tid, d_idx in pairs:
            if tid in matched_tids or d_idx in matched_dets:
                continue
            matched_tids.add(tid)
            matched_dets.add(d_idx)
            matches.append((tid, candidates[d_idx]))
        unmatched = [candidates[i] for i in range(len(candidates)) if i not in matched_dets]
        return matches, unmatched, matched_tids

    def update(
        self,
        raw_detections: list[Any],
        *,
        timestamp_s: float,
        img_w: int,
        img_h: int,
        zones: tuple[CameraZone, ...] = (),
    ) -> tuple[CameraDetection, ...]:
        high: list[tuple[str, ImageBox, float]] = []
        low: list[tuple[str, ImageBox, float]] = []
        for d in raw_detections:
            box = ImageBox(float(d.x1), float(d.y1), float(d.x2), float(d.y2))
            conf = float(d.confidence)
            if conf >= self._high_conf:
                high.append((str(d.class_name), box, conf))
            elif conf >= self._low_conf:
                low.append((str(d.class_name), box, conf))

        all_tids = list(self._tracks.keys())
        m1, rem_high, matched_tids = self._associate(high, all_tids, self._iou_high)
        rem_tids = [tid for tid in all_tids if tid not in matched_tids]
        m2, _, matched_low = self._associate(low, rem_tids, self._iou_low)
        matched_tids |= matched_low

        for tid, (_, box, conf) in m1 + m2:
            tr = self._tracks[tid]
            tr.bbox = box
            tr.confidence = conf
            tr.last_seen_s = timestamp_s
            tr.retained = False
            self._update_motion(tr, timestamp_s, img_w, img_h, conf, zones)

        for cls_name, box, conf in rem_high:
            if len(self._tracks) >= self._cfg.max_tracks:
                break
            tid = self._next_id
            self._next_id += 1
            tr = TrackMotionState(
                track_id=tid,
                class_name=cls_name,
                bbox=box,
                confidence=conf,
                last_seen_s=timestamp_s,
                retained=False,
            )
            self._tracks[tid] = tr
            self._update_motion(tr, timestamp_s, img_w, img_h, conf, zones)

        # CH10-B: suspend speed/accel/bbox updates for missing tracks; expire after retention window.
        for tid in list(self._tracks.keys()):
            if tid in matched_tids or self._tracks[tid].last_seen_s == timestamp_s:
                continue
            tr = self._tracks[tid]
            if (timestamp_s - tr.last_seen_s) > self._cfg.lost_track_retention_s:
                del self._tracks[tid]
            else:
                tr.retained = True

        results: list[CameraDetection] = []
        for tr in self._tracks.values():
            results.append(
                CameraDetection(
                    track_id=tr.track_id,
                    class_name=tr.class_name,
                    bbox=tr.bbox,
                    confidence=tr.confidence,
                    movement_dir=tr.movement_dir,
                    rel_speed=round(tr.smoothed_speed, 4) if tr.smoothed_speed is not None else None,
                    accel_state=tr.accel_state,
                    retained=tr.retained,
                    stationary_s=round(tr.stationary_s, 2),
                    speed_confidence=round(tr.speed_confidence, 3) if tr.speed_confidence is not None else None,
                    zone_ids=tr.zone_ids,
                    vx_norm=round(tr.vx_norm, 5) if tr.vx_norm is not None else None,
                    vy_norm=round(tr.vy_norm, 5) if tr.vy_norm is not None else None,
                    behavior_state=tr.behavior_state,
                    waiting_s=round(tr.waiting_s, 1),
                )
            )
        return tuple(results)

    def _update_motion(
        self,
        tr: TrackMotionState,
        t: float,
        img_w: int,
        img_h: int,
        conf: float,
        zones: tuple[CameraZone, ...],
    ) -> None:
        if img_w <= 0 or img_h <= 0:
            return
        nx1 = max(0.0, min(1.0, tr.bbox.x1 / img_w))
        ny1 = max(0.0, min(1.0, tr.bbox.y1 / img_h))
        nx2 = max(0.0, min(1.0, tr.bbox.x2 / img_w))
        ny2 = max(0.0, min(1.0, tr.bbox.y2 / img_h))
        nw = max(0.0, nx2 - nx1)
        nh = max(0.0, ny2 - ny1)
        bcx = (nx1 + nx2) * 0.5
        bcy = ny2

        matched_zones = [z for z in zones if point_in_polygon(bcx, bcy, z.points)]
        tr.zone_ids = tuple(z.zone_id for z in matched_zones)

        # SC06: unreliable/clipped boxes do not corrupt position or size reference histories.
        if not _is_box_reliable(nx1, ny1, nx2, ny2, conf, self._cfg):
            return

        # SC01 / SC02: median reference initialization from reliable observations.
        if tr.ref_w is None or tr.ref_h is None:
            tr.size_init.append((nw, nh))
            if len(tr.size_init) >= self._cfg.ref_min_samples:
                tr.ref_w = statistics.median(s[0] for s in tr.size_init)
                tr.ref_h = statistics.median(s[1] for s in tr.size_init)
                tr.size_init.clear()

        tr.pos_hist.append((t, bcx, bcy))
        cutoff_pos = t - self._cfg.position_history_s
        while len(tr.pos_hist) > 2 and tr.pos_hist[0][0] < cutoff_pos:
            tr.pos_hist.popleft()

        if len(tr.pos_hist) < 2:
            return
        t0, x0, y0 = tr.pos_hist[0]
        dt = t - t0
        if dt <= 1e-4:
            return
        vx = (bcx - x0) / dt
        vy = (bcy - y0) / dt
        img_speed = math.hypot(vx, vy)

        # SC03 / SC04 / SC05: size-ratio relative speed with aspect-agreement confidence.
        if tr.ref_w is not None and tr.ref_h is not None and tr.ref_w > 1e-6 and tr.ref_h > 1e-6:
            r_w = nw / tr.ref_w
            r_h = nh / tr.ref_h
            agreement = min(r_w, r_h) / max(r_w, r_h) if max(r_w, r_h) > 1e-6 else 0.0
            size_ratio = math.sqrt(max(1e-6, r_w * r_h))
            exp = max(0.0, min(1.0, agreement))
            rel_speed = img_speed / (size_ratio ** exp)
            tr.speed_confidence = exp
        else:
            rel_speed = img_speed
            tr.speed_confidence = 0.5

        if tr.smoothed_speed is None:
            tr.smoothed_speed = rel_speed
        else:
            tr.smoothed_speed = 0.65 * tr.smoothed_speed + 0.35 * rel_speed

        # CH04 / TM02.01-R2: smoothed image-plane velocity & behavioural classification.
        if img_speed > 1e-6:
            scale = tr.smoothed_speed / img_speed
            tr.vx_norm = vx * scale
            tr.vy_norm = vy * scale
        else:
            tr.vx_norm = 0.0
            tr.vy_norm = 0.0

        in_wait_zone = (
            any(z.zone_type == "vehicle_inbound" for z in matched_zones)
            if tr.class_name in VEHICLE_CLASSES
            else any(z.zone_type == "ped_waiting" for z in matched_zones)
        )
        stop_eps = self._cfg.stationary_speed_eps
        # Hysteresis: slightly higher exit threshold prevents chatter around zero.
        exit_eps = stop_eps * 1.35 if tr.movement_dir == "stationary" else stop_eps
        if tr.smoothed_speed < exit_eps:
            tr.movement_dir = "stationary"
            if tr.stationary_since_s is None:
                tr.stationary_since_s = t
            tr.stationary_s = max(0.0, t - tr.stationary_since_s)
            if in_wait_zone and tr.stationary_s >= self._cfg.stationary_confirm_s:
                tr.behavior_state = "waiting"
                if tr.waiting_since_s is None:
                    tr.waiting_since_s = tr.stationary_since_s
                tr.waiting_s = max(0.0, t - tr.waiting_since_s)
            else:
                tr.behavior_state = "stationary"
                tr.waiting_since_s = None
                tr.waiting_s = 0.0
        else:
            tr.stationary_since_s = None
            tr.stationary_s = 0.0
            tr.waiting_since_s = None
            tr.waiting_s = 0.0
            if tr.class_name in PEDESTRIAN_CLASSES and tr.smoothed_speed < self._cfg.slow_ped_speed_max:
                tr.behavior_state = "slow_ped"
            else:
                tr.behavior_state = "moving"
            exp_dir = next((z.expected_direction for z in matched_zones if z.expected_direction is not None), None)
            if exp_dir is None or img_speed < self._cfg.direction_min_speed:
                tr.movement_dir = "unknown"
            else:
                dot = (vx * exp_dir[0] + vy * exp_dir[1]) / img_speed
                if dot >= 0.5:
                    tr.movement_dir = "forward"
                elif dot <= -0.5:
                    tr.movement_dir = "reverse"
                else:
                    tr.movement_dir = "lateral"

        # CH06-B: acceleration class from relative-speed trend window.
        tr.speed_hist.append((t, tr.smoothed_speed))
        cutoff_spd = t - self._cfg.speed_trend_window_s
        while len(tr.speed_hist) > 2 and tr.speed_hist[0][0] < cutoff_spd:
            tr.speed_hist.popleft()
        if tr.movement_dir == "stationary":
            tr.accel_state = "stopped"
        elif len(tr.speed_hist) >= 2:
            ts0, s0 = tr.speed_hist[0]
            sdt = t - ts0
            if sdt >= 0.15:
                slope = (tr.smoothed_speed - s0) / sdt
                if slope >= self._cfg.accel_trend_eps:
                    tr.accel_state = "accelerating"
                elif slope <= -self._cfg.accel_trend_eps:
                    tr.accel_state = "decelerating"
                else:
                    tr.accel_state = "steady"
            else:
                tr.accel_state = "steady"
        else:
            tr.accel_state = "unknown"


def evaluate_zones(
    zones: tuple[CameraZone, ...],
    detections: tuple[CameraDetection, ...],
    *,
    observed: bool,
    defaults: CameraIntelligenceDefaults = DEFAULTS,
) -> tuple[dict[str, object], ...]:
    """Compute CH07-A, CH08-R1, CH09-R3 demand state per zone (unobserved != zero demand)."""
    out: list[dict[str, object]] = []
    for z in zones:
        if not observed:
            out.append({
                "zone_id": z.zone_id,
                "name": z.name,
                "zone_type": z.zone_type,
                "observed": False,
                "count": None,
                "retained_count": 0,
                "occupied": None,
                "status": "unobserved",
            })
            continue
        in_zone = [d for d in detections if z.zone_id in d.zone_ids]
        if z.zone_type == "vehicle_inbound":
            queued = [
                d for d in in_zone
                if d.class_name in VEHICLE_CLASSES
                and d.movement_dir == "stationary"
                and d.stationary_s >= defaults.stationary_confirm_s
            ]
            retained = sum(1 for d in queued if d.retained)
            out.append({
                "zone_id": z.zone_id,
                "name": z.name,
                "zone_type": z.zone_type,
                "observed": True,
                "count": len(queued),
                "retained_count": retained,
                "occupied": len(queued) > 0,
                "status": f"Queue {len(queued)}" + (f" ({retained} lost)" if retained else ""),
            })
        elif z.zone_type == "ped_waiting":
            waiting = [
                d for d in in_zone
                if d.class_name in PEDESTRIAN_CLASSES
                and d.movement_dir == "stationary"
                and d.stationary_s >= defaults.stationary_confirm_s
            ]
            retained = sum(1 for d in waiting if d.retained)
            out.append({
                "zone_id": z.zone_id,
                "name": z.name,
                "zone_type": z.zone_type,
                "observed": True,
                "count": len(waiting),
                "retained_count": retained,
                "occupied": len(waiting) > 0,
                "status": f"Waiting {len(waiting)}" + (f" ({retained} lost)" if retained else ""),
            })
        elif z.zone_type == "ped_crossing":
            # CH08-R1: crossing occupancy includes BOTH moving and stationary pedestrians.
            # CH10-B: missing/retained tracks do NOT confirm safe clearance.
            peds = [d for d in in_zone if d.class_name in PEDESTRIAN_CLASSES]
            retained = sum(1 for d in peds if d.retained)
            occupied = len(peds) > 0
            out.append({
                "zone_id": z.zone_id,
                "name": z.name,
                "zone_type": z.zone_type,
                "observed": True,
                "count": len(peds),
                "retained_count": retained,
                "occupied": occupied,
                "status": "Occupied" if occupied else "Clear (observed)",
            })
        else:  # vehicle_outbound
            vehs = [d for d in in_zone if d.class_name in VEHICLE_CLASSES]
            retained = sum(1 for d in vehs if d.retained)
            out.append({
                "zone_id": z.zone_id,
                "name": z.name,
                "zone_type": z.zone_type,
                "observed": True,
                "count": len(vehs),
                "retained_count": retained,
                "occupied": len(vehs) > 0,
                "status": f"Outbound {len(vehs)}",
            })
    return tuple(out)


def aggregate_demand(
    detections: tuple[CameraDetection, ...],
    zones: tuple[CameraZone, ...],
    *,
    observed: bool,
) -> dict[str, Any]:
    """Compute authoritative TM02.03-B aggregate traffic demand (never substitutes 0 for unobserved)."""
    has_zones = bool(zones)
    has_crossing = any(z.zone_type == "ped_crossing" for z in zones)
    if not observed:
        return {
            "observed": False,
            "veh_waiting": None,
            "veh_moving": None,
            "veh_wait_mean_s": None,
            "veh_wait_max_s": None,
            "ped_waiting": None,
            "ped_moving": None,
            "ped_wait_mean_s": None,
            "ped_wait_max_s": None,
            "crossing_observed": False,
            "crossing_occupied": None,
            "retained_count": 0,
        }

    vehs = [d for d in detections if d.class_name in VEHICLE_CLASSES]
    peds = [d for d in detections if d.class_name in PEDESTRIAN_CLASSES]
    v_wait = [d for d in vehs if d.behavior_state == "waiting"]
    v_move = [d for d in vehs if d.behavior_state == "moving"]
    p_wait = [d for d in peds if d.behavior_state == "waiting"]
    p_move = [d for d in peds if d.behavior_state in ("moving", "slow_ped")]

    crossing_zone_ids = {z.zone_id for z in zones if z.zone_type == "ped_crossing"}
    crossing_peds = [d for d in peds if any(zid in crossing_zone_ids for zid in d.zone_ids)] if has_crossing else []
    retained = sum(1 for d in detections if d.retained)

    def _stats(items: list[CameraDetection]) -> tuple[float | None, float | None]:
        if not items:
            return None, None
        waits = [float(d.waiting_s) for d in items]
        return (sum(waits) / len(waits), max(waits))

    v_mean, v_max = _stats(v_wait)
    p_mean, p_max = _stats(p_wait)
    return {
        "observed": True,
        "has_zones": has_zones,
        "veh_waiting": len(v_wait),
        "veh_moving": len(v_move),
        "veh_wait_mean_s": round(v_mean, 1) if v_mean is not None else None,
        "veh_wait_max_s": round(v_max, 1) if v_max is not None else None,
        "ped_waiting": len(p_wait),
        "ped_moving": len(p_move),
        "ped_wait_mean_s": round(p_mean, 1) if p_mean is not None else None,
        "ped_wait_max_s": round(p_max, 1) if p_max is not None else None,
        "crossing_observed": has_crossing,
        "crossing_occupied": (len(crossing_peds) > 0) if has_crossing else None,
        "retained_count": retained,
    }


def render_camera_overlay_svg(
    detections: tuple[CameraDetection, ...],
    zones: tuple[CameraZone, ...],
    img_w: int,
    img_h: int,
    *,
    class_colors: dict[str, tuple[str, str]],
    zone_states: tuple[dict[str, object], ...] = (),
    show_zones: bool = False,
    zone_filter: str = "all",
    zone_opacity: float = 0.18,
    selected_track_id: int | None = None,
    defaults: CameraIntelligenceDefaults = DEFAULTS,
) -> str:
    """Shared TM02.01-R2 / TM02.02-R2 / TM02.05-B SVG overlay renderer.

    Draws normalized zone polygons (hidden by default) beneath detection boxes,
    behavioural motion vectors from box geometric centres (clipped to viewport,
    constant arrow thickness), and labels with ID + class + orange waiting time
    only when waiting (never numerical speed or acceleration).
    """
    if img_w <= 0 or img_h <= 0:
        return ""
    w, h = float(img_w), float(img_h)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {img_w} {img_h}" '
        'style="width:100%;height:100%;display:block;">'
    ]

    # 1. Zone polygons beneath boxes/vectors/labels (TM02.05-B)
    if show_zones and zones:
        z_status = {str(z.get("zone_id")): z for z in zone_states}
        op = max(0.0, min(0.6, float(zone_opacity)))
        for z in zones:
            if zone_filter != "all" and z.zone_id != zone_filter:
                continue
            col = ZONE_TYPE_COLORS.get(z.zone_type, "#ea580c")
            zs = z_status.get(z.zone_id, {})
            observed = bool(zs.get("observed", False))
            pts_str = " ".join(f"{px * w:.1f},{py * h:.1f}" for px, py in z.points)
            parts.append(
                f'<polygon points="{pts_str}" fill="{col}" fill-opacity="{op:.2f}" '
                f'stroke="{col}" stroke-width="1.6" stroke-dasharray="6 4"/>'
            )
            if z.points:
                cx = sum(p[0] for p in z.points) / len(z.points) * w
                cy = sum(p[1] for p in z.points) / len(z.points) * h
                lbl_txt = str(zs.get("status", z.name if observed else f"{z.name} (unobserved)"))
                parts.append(
                    f'<text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" fill="#fff" '
                    f'font-size="{max(9, int(h * 0.032))}" font-weight="600" '
                    f'paint-order="stroke" stroke="#18181b" stroke-width="2.5">{lbl_txt}</text>'
                )

    # 2. Detection boxes, behavioural centre dots/motion vectors, and labels
    for det in detections:
        box_col, txt_col = class_colors.get(det.class_name, ("#16a34a", "#ffffff"))
        x1 = max(0.0, min(w, det.bbox.x1))
        y1 = max(0.0, min(h, det.bbox.y1))
        x2 = max(0.0, min(w, det.bbox.x2))
        y2 = max(0.0, min(h, det.bbox.y2))
        bw, bh = x2 - x1, y2 - y1
        if bw < 2 or bh < 2:
            continue

        retained = bool(det.retained)
        is_sel = selected_track_id is not None and det.track_id == selected_track_id
        b_state = det.behavior_state or "unreliable"
        b_col = BEHAVIOR_COLORS.get(b_state, "#94a3b8")
        dash = ' stroke-dasharray="5 3"' if retained else ""
        stroke_w = "2.6" if is_sel else "1.8"
        op_val = "0.65" if retained else "1"

        parts.append(
            f'<rect x="{x1:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
            f'fill="none" stroke="{box_col}" stroke-width="{stroke_w}" opacity="{op_val}"{dash} '
            f'data-track-id="{det.track_id}" style="pointer-events:all;cursor:pointer;"/>'
        )

        # TM02.01-R2: motion vector from geometric centre (constant thickness, clipped to viewport)
        cx = (x1 + x2) * 0.5
        cy = (y1 + y2) * 0.5
        if b_state == "unreliable":
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.2" fill="none" stroke="#94a3b8" stroke-width="1.5" opacity="{op_val}"/>'
            )
        else:
            parts.append(
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.0" fill="{b_col}" opacity="{op_val}"/>'
            )
            if (
                b_state not in ("stationary", "waiting")
                and det.vx_norm is not None
                and det.vy_norm is not None
            ):
                scale = defaults.motion_vector_scale * (w / 480.0)
                ex = max(2.0, min(w - 2.0, cx + det.vx_norm * scale))
                ey = max(2.0, min(h - 2.0, cy + det.vy_norm * scale))
                if math.hypot(ex - cx, ey - cy) >= 4.0:
                    ang = math.atan2(ey - cy, ex - cx)
                    ah = 6.0
                    p1x, p1y = ex - ah * math.cos(ang - 0.5), ey - ah * math.sin(ang - 0.5)
                    p2x, p2y = ex - ah * math.cos(ang + 0.5), ey - ah * math.sin(ang + 0.5)
                    parts.append(
                        f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
                        f'stroke="{b_col}" stroke-width="1.8" opacity="{op_val}"{dash}/>'
                        f'<polygon points="{ex:.1f},{ey:.1f} {p1x:.1f},{p1y:.1f} {p2x:.1f},{p2y:.1f}" '
                        f'fill="{b_col}" opacity="{op_val}"/>'
                    )

        # TM02.02-R2: label = ID + class (+ orange waiting time ONLY when waiting; no speed/accel)
        base_lbl = f"{det.class_name} #{det.track_id:03d}" + (" LOST" if retained else "")
        wait_lbl = f" {det.waiting_s:.1f}s" if b_state == "waiting" else ""
        tag_h = max(13, int(h * 0.046))
        tag_y = y1 - tag_h if y1 >= tag_h else y1
        est_w = min(w - x1, (len(base_lbl) + len(wait_lbl)) * 6.4 + 8.0)
        parts.append(
            f'<rect x="{x1:.1f}" y="{tag_y:.1f}" width="{est_w:.1f}" height="{tag_h}" '
            f'fill="{box_col}" opacity="{"0.72" if retained else "0.95"}"/>'
        )
        wait_tspan = f'<tspan fill="#fdba74" font-weight="700">{wait_lbl}</tspan>' if wait_lbl else ""
        parts.append(
            f'<text x="{x1 + 3.5:.1f}" y="{tag_y + tag_h * 0.72:.1f}" fill="{txt_col}" '
            f'font-size="{max(9, int(tag_h * 0.66))}" font-weight="600" font-family="system-ui,sans-serif">'
            f'{base_lbl}{wait_tspan}</text>'
        )

    parts.append("</svg>")
    return "".join(parts)

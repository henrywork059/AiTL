"""Shared data contracts, formats, timestamps, and validity primitives for M.E.S.H. Core."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import time
from typing import Literal

# --- C03.03: Timestamps, validity, configuration, and status ---

ValidityStatus = Literal["valid", "stale", "invalid", "unavailable"]
ModuleState = Literal["ready", "running", "degraded", "stopped", "error"]


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def monotonic_now() -> float:
    """Return monotonic clock seconds for freshness and lease checks."""
    return time.monotonic()


def is_fresh(timestamp_s: float, max_age_s: float, now_s: float | None = None) -> bool:
    """Return True if timestamp_s is within max_age_s of now_s."""
    if max_age_s < 0:
        return False
    current = monotonic_now() if now_s is None else now_s
    return 0.0 <= (current - timestamp_s) <= max_age_s


@dataclass(frozen=True)
class EndpointConfig:
    """Local HTTP/JSON endpoint configuration."""

    host: str = "127.0.0.1"
    port: int = 8081
    timeout_s: float = 2.0


@dataclass(frozen=True)
class ModuleStatus:
    """Standardized runtime status for a M.E.S.H. module."""

    module: str
    state: ModuleState
    message: str = ""
    updated_at: str = field(default_factory=utc_now_iso)


# --- C03.01: Entity, observation, and source formats ---

SourceKind = Literal["simulation", "physical_camera", "unknown"]
EntityKind = Literal["vehicle", "pedestrian"]


@dataclass(frozen=True)
class EntityState:
    """Normalized entity state from an observation source."""

    id: int
    kind: EntityKind
    lane: int
    position: float
    speed: float | None = None
    x: float | None = None
    y: float | None = None
    heading: float | None = None
    length: float | None = None
    width: float | None = None
    height: float | None = None


@dataclass(frozen=True)
class ObservationSnapshot:
    """Normalized observation snapshot with explicit source identity."""

    source: SourceKind
    source_id: str
    tick: int
    sim_time_s: float
    observed_at_monotonic: float
    phase: str
    entities: tuple[EntityState, ...]
    vehicles: int
    pedestrians: int
    confidence: float | None = None
    signal_state: dict[str, object] | None = None


# --- C03.02: Signal, decision, command, and lease contracts ---

SignalPhase = Literal[
    "startup_all_red",
    "vehicle_red_amber",
    "vehicle_green",
    "vehicle_amber",
    "all_red_before_walk",
    "walk",
    "pedestrian_flashing_green",
    "pedestrian_clearance",
    "all_red_before_drive",
    "all_red_occupancy",
    "fault_lockout",
]


@dataclass(frozen=True)
class ControlDecision:
    """Controller decision with explicit reason and validity window."""

    decision_id: str
    requested_phase: SignalPhase
    reason: str
    issued_at_monotonic: float
    ttl_s: float


@dataclass(frozen=True)
class SignalCommand:
    """Validated signal command bound to an active control lease."""

    command_id: str
    phase: SignalPhase
    lease_id: str
    issued_at_monotonic: float
    expires_at_monotonic: float

    def is_expired(self, now_s: float | None = None) -> bool:
        """Return True if the command has passed its expiration time."""
        current = monotonic_now() if now_s is None else now_s
        return current > self.expires_at_monotonic


@dataclass(frozen=True)
class ControlLease:
    """Exclusive time-bounded lease for issuing signal commands."""

    lease_id: str
    holder_id: str
    acquired_at_monotonic: float
    expires_at_monotonic: float

    def is_active(self, now_s: float | None = None) -> bool:
        """Return True if the lease is currently valid."""
        current = monotonic_now() if now_s is None else now_s
        return self.acquired_at_monotonic <= current <= self.expires_at_monotonic


# --- U07.06 / U07.07: Physical camera observation and calibration contracts ---

CameraPosition = Literal["MD-01 A", "MD-01 B"]
CameraFeedState = Literal["SIM TRACKING", "AI LIVE", "CAMERA LIVE", "DELAYED", "STALE", "DISCONNECTED"]


@dataclass(frozen=True)
class ImageBox:
    """Axis-aligned bounding box in image pixel coordinates (NOT calibrated road space)."""

    x1: float
    y1: float
    x2: float
    y2: float


@dataclass(frozen=True)
class CameraDetection:
    """Single camera-local AI detection/track with actual model confidence and CH04–CH10/TM02 motion metadata."""

    track_id: int
    class_name: str
    bbox: ImageBox
    confidence: float | None = None
    movement_dir: str = "unknown"
    rel_speed: float | None = None
    accel_state: str = "unknown"
    retained: bool = False
    stationary_s: float = 0.0
    speed_confidence: float | None = None
    zone_ids: tuple[str, ...] = ()
    vx_norm: float | None = None
    vy_norm: float | None = None
    behavior_state: str = "unreliable"
    waiting_s: float = 0.0


@dataclass(frozen=True)
class CameraCalibration:
    """Placeholder contract for future physical road-plane homography and regions (U07.07)."""

    calibrated: bool = False
    homography: tuple[float, ...] | None = None
    approach_region: tuple[tuple[float, float], ...] | None = None
    crossing_region: tuple[tuple[float, float], ...] | None = None
    stop_line: tuple[tuple[float, float], tuple[float, float]] | None = None


@dataclass(frozen=True)
class PhysicalCameraObservation:
    """Observation-only physical camera packet; uncalibrated feeds mark metric fields unavailable."""

    camera_id: str
    junction_id: str
    position: CameraPosition
    source: SourceKind
    frame_seq: int
    frame_at_monotonic: float
    observed_at_monotonic: float
    validity: ValidityStatus
    image_width: int | None
    image_height: int | None
    detections: tuple[CameraDetection, ...]
    calibration: CameraCalibration = field(default_factory=CameraCalibration)
    metric_positions_available: bool = False
    model_name: str | None = None
    model_profile: str | None = None
    model_is_temporary: bool = False
    camera_health: str = "unknown"
    ai_health: str = "unknown"
    zone_states: tuple[dict[str, object], ...] = ()
    fallback_active: bool = True
    recovery_ready: bool = False
    receipt_note: str = "PC receipt timestamp (not true end-to-end latency)"

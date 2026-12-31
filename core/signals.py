"""Authoritative virtual-only fixed-time 7-stage signal state machine (NT01–NT12, NT-I01).

One straight two-way road with a synchronized signal-controlled pedestrian crossing:
- V01 synchronizes both vehicle approaches.
- P01 synchronizes both pedestrian signals.
- Pedestrian flashing green: 2 Hz, 50% duty cycle; no new pedestrian entry during flashing.
- Startup/restart: all-red clearance hold (3.0 s), then stage 1 (vehicle_red_amber).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

STARTUP_PHASE = "startup_all_red"
FAULT_PHASE = "fault_lockout"
STARTUP_CLEARANCE_S = 3.0
PED_FLASH_HZ = 2.0


@dataclass(frozen=True)
class StageSpec:
    index: int
    phase: str
    label: str
    vehicle_aspect: str
    ped_aspect: str
    drive: bool
    walk: bool
    default_s: float
    min_s: float
    max_s: float
    description: str


STAGE_SPECS: tuple[StageSpec, ...] = (
    StageSpec(
        1, "vehicle_red_amber", "Red + Amber", "red_amber", "red", False, False, 2.0, 1.0, 3.0,
        "Prepare vehicles to move. No vehicle entry permitted.",
    ),
    StageSpec(
        2, "vehicle_green", "Vehicle Green", "green", "red", True, False, 10.0, 10.0, 120.0,
        "Synchronized vehicle movement permitted in both directions.",
    ),
    StageSpec(
        3, "vehicle_amber", "Vehicle Amber", "amber", "red", False, False, 2.0, 2.0, 5.0,
        "Stop unless already beyond the stop line.",
    ),
    StageSpec(
        4, "all_red_before_walk", "All Red (Pre-Walk)", "red", "red", False, False, 2.0, 1.0, 5.0,
        "All-red vehicle clearance interval before pedestrian walk.",
    ),
    StageSpec(
        5, "walk", "Pedestrian Green", "red", "green", False, True, 4.0, 3.0, 30.0,
        "Synchronized pedestrian crossing permitted.",
    ),
    StageSpec(
        6, "pedestrian_flashing_green", "Pedestrian Flashing Green", "red", "flashing_green", False, False, 8.0, 3.0, 40.0,
        "2 Hz flashing clearance. No new pedestrian entry; crossing pedestrians clear.",
    ),
    StageSpec(
        7, "all_red_before_drive", "All Red (Pre-Drive)", "red", "red", False, False, 2.0, 1.0, 5.0,
        "All-red pedestrian clearance interval before next cycle.",
    ),
)

STAGE_BY_PHASE: dict[str, StageSpec] = {s.phase: s for s in STAGE_SPECS}
# Compatibility alias for legacy snapshots/tests.
STAGE_BY_PHASE["pedestrian_clearance"] = STAGE_BY_PHASE["pedestrian_flashing_green"]


@dataclass(frozen=True)
class SignalTimingConfig:
    """Validated or draft durations (seconds) for the 7 fixed-time stages."""

    durations: tuple[float, float, float, float, float, float, float] = (
        2.0, 10.0, 2.0, 2.0, 4.0, 8.0, 2.0,
    )

    @property
    def cycle_duration(self) -> float:
        return sum(self.durations)

    @property
    def vehicle_green_ratio(self) -> float:
        return self.durations[1] / self.cycle_duration if self.cycle_duration > 0 else 0.0

    @property
    def ped_green_ratio(self) -> float:
        return self.durations[4] / self.cycle_duration if self.cycle_duration > 0 else 0.0

    def duration_for(self, phase: str) -> float:
        spec = STAGE_BY_PHASE.get(phase)
        if spec is None:
            return STARTUP_CLEARANCE_S if phase == STARTUP_PHASE else 0.0
        return self.durations[spec.index - 1]

    def with_stage(self, stage_index: int, seconds: float) -> SignalTimingConfig:
        vals = list(self.durations)
        vals[stage_index - 1] = float(seconds)
        return SignalTimingConfig(tuple(vals))  # type: ignore[arg-type]

    def to_dict(self) -> dict[str, float]:
        return {spec.phase: self.durations[spec.index - 1] for spec in STAGE_SPECS}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SignalTimingConfig:
        defaults = cls().durations
        vals: list[float] = []
        for spec in STAGE_SPECS:
            raw = data.get(spec.phase, defaults[spec.index - 1])
            vals.append(float(raw))
        return cls(tuple(vals))  # type: ignore[arg-type]


DEFAULT_TIMING = SignalTimingConfig()

# Backward-compatible module constants derived from STAGE_SPECS.
PHASES: tuple[tuple[str, float], ...] = tuple((s.phase, s.default_s) for s in STAGE_SPECS)
CYCLE: float = DEFAULT_TIMING.cycle_duration


def validate_timing_config(
    config: SignalTimingConfig,
    *,
    crossing_distance_m: float = 7.0,
    walking_speed_mps: float = 1.2,
) -> tuple[bool, list[str]]:
    """Validate stage ranges and pedestrian flashing clearance against geometry."""
    errors: list[str] = []
    if len(config.durations) != len(STAGE_SPECS):
        return False, ["Timing configuration must define exactly 7 stages."]

    for spec, value in zip(STAGE_SPECS, config.durations):
        if not math.isfinite(value):
            errors.append(f"Stage {spec.index} ({spec.label}) must be a finite number.")
        elif value < spec.min_s or value > spec.max_s:
            errors.append(
                f"Stage {spec.index} ({spec.label}): {value:.1f}s is outside allowed range "
                f"{spec.min_s:.0f}–{spec.max_s:.0f}s."
            )

    if walking_speed_mps > 0 and crossing_distance_m > 0:
        min_clearance = crossing_distance_m / walking_speed_mps
        flashing_s = config.durations[5]
        if math.isfinite(flashing_s) and flashing_s + 1e-9 < min_clearance:
            errors.append(
                f"Stage 6 (Flashing Green): {flashing_s:.1f}s is shorter than required clearance "
                f"{min_clearance:.1f}s ({crossing_distance_m:.1f} m / {walking_speed_mps:.2f} m/s)."
            )

    return len(errors) == 0, errors


def permissions(phase: str) -> tuple[bool, bool]:
    """Return (vehicle_entry_allowed, pedestrian_entry_allowed).

    Red + amber and pedestrian flashing green do NOT permit new entries.
    """
    spec = STAGE_BY_PHASE.get(phase)
    if spec is None:
        return False, False
    return spec.drive, spec.walk


def signal_aspects(
    phase: str,
    *,
    elapsed_in_stage_s: float = 0.0,
    live: bool = True,
) -> dict[str, bool]:
    """Authoritative vehicle and pedestrian lamp aspects for UI, 2D SVG, and 3D."""
    if not live:
        return {
            "vehicle_red": False,
            "vehicle_amber": False,
            "vehicle_green": False,
            "ped_red": False,
            "ped_green": False,
            "ped_flashing": False,
            "ped_lit": False,
        }
    if phase == "vehicle_red_amber":
        return {
            "vehicle_red": True,
            "vehicle_amber": True,
            "vehicle_green": False,
            "ped_red": True,
            "ped_green": False,
            "ped_flashing": False,
            "ped_lit": False,
        }
    if phase == "vehicle_green":
        return {
            "vehicle_red": False,
            "vehicle_amber": False,
            "vehicle_green": True,
            "ped_red": True,
            "ped_green": False,
            "ped_flashing": False,
            "ped_lit": False,
        }
    if phase == "vehicle_amber":
        return {
            "vehicle_red": False,
            "vehicle_amber": True,
            "vehicle_green": False,
            "ped_red": True,
            "ped_green": False,
            "ped_flashing": False,
            "ped_lit": False,
        }
    if phase == "walk":
        return {
            "vehicle_red": True,
            "vehicle_amber": False,
            "vehicle_green": False,
            "ped_red": False,
            "ped_green": True,
            "ped_flashing": False,
            "ped_lit": True,
        }
    if phase in ("pedestrian_flashing_green", "pedestrian_clearance"):
        lit = ((elapsed_in_stage_s * PED_FLASH_HZ) % 1.0) < 0.5
        return {
            "vehicle_red": True,
            "vehicle_amber": False,
            "vehicle_green": False,
            "ped_red": False,
            "ped_green": lit,
            "ped_flashing": True,
            "ped_lit": lit,
        }
    # Startup all-red, all-red intervals, occupancy hold, fault lockout, or unknown: safe all-red.
    return {
        "vehicle_red": True,
        "vehicle_amber": False,
        "vehicle_green": False,
        "ped_red": True,
        "ped_green": False,
        "ped_flashing": False,
        "ped_lit": False,
    }


def phase_at(elapsed: float, config: SignalTimingConfig = DEFAULT_TIMING) -> str:
    """Stateless lookup helper retained for compatibility/preview inspection only."""
    cycle = config.cycle_duration
    remaining = elapsed % cycle
    for spec in STAGE_SPECS:
        dur = config.durations[spec.index - 1]
        if remaining < dur:
            return spec.phase
        remaining -= dur
    return STAGE_SPECS[0].phase


def upcoming_stages(
    stage_index: int,
    active_timing: SignalTimingConfig,
    *,
    count: int = 3,
    remaining_s: float = 0.0,
    startup_active: bool = False,
    fault_lockout: bool = False,
    pending_timing: SignalTimingConfig | None = None,
) -> list[dict[str, Any]]:
    """Return the next `count` scheduled stage transitions with ETA and allocated duration.

    Uses `pending_timing` automatically once the sequence crosses the cycle boundary
    (from stage 7 back to stage 1). Returns an empty list during fault lockout.
    """
    if fault_lockout or count <= 0:
        return []
    out: list[dict[str, Any]] = []
    eta = max(0.0, float(remaining_s))
    timing = active_timing
    idx = 0 if (startup_active or stage_index <= 0) else int(stage_index)
    for _ in range(count):
        if idx == 0:
            next_idx = 1
        elif idx >= len(STAGE_SPECS):
            if pending_timing is not None:
                timing = pending_timing
            next_idx = 1
        else:
            next_idx = idx + 1
        spec = STAGE_SPECS[next_idx - 1]
        dur = float(timing.durations[next_idx - 1])
        out.append({
            "stage_index": next_idx,
            "phase": spec.phase,
            "label": spec.label,
            "duration_s": dur,
            "eta_s": eta,
        })
        eta += dur
        idx = next_idx
    return out


class FixedTimeStateMachine:
    """Sequential fixed-time controller state machine (NT01–NT12).

    - Starts in 3.0 s all-red clearance hold before entering stage 1.
    - Never skips or shortens mandatory stages even on large dt updates.
    - Applies validated timing changes atomically at the next cycle boundary.
    - Critical faults lock into all-red until manual reset succeeds.
    """

    def __init__(
        self,
        timing: SignalTimingConfig = DEFAULT_TIMING,
        *,
        crossing_distance_m: float = 7.0,
        walking_speed_mps: float = 1.2,
    ) -> None:
        self._crossing_distance_m = crossing_distance_m
        self._walking_speed_mps = walking_speed_mps
        self.active_timing: SignalTimingConfig = DEFAULT_TIMING
        self.pending_timing: SignalTimingConfig | None = None
        self.startup_active: bool = True
        self.stage_index: int = 0  # 0 = startup clearance, 1..7 = STAGE_SPECS
        self.elapsed_in_stage_s: float = 0.0
        self.fault_lockout: bool = False
        self.fault_reason: str = ""
        self.just_activated_pending: bool = False

        ok, errs = validate_timing_config(
            timing,
            crossing_distance_m=crossing_distance_m,
            walking_speed_mps=walking_speed_mps,
        )
        if ok:
            self.active_timing = timing
        else:
            self.enter_fault("; ".join(errs))

    @property
    def current_phase(self) -> str:
        if self.fault_lockout:
            return FAULT_PHASE
        if self.startup_active or self.stage_index == 0:
            return STARTUP_PHASE
        return STAGE_SPECS[self.stage_index - 1].phase

    @property
    def current_duration_s(self) -> float:
        if self.fault_lockout:
            return 0.0
        if self.startup_active or self.stage_index == 0:
            return STARTUP_CLEARANCE_S
        return self.active_timing.durations[self.stage_index - 1]

    @property
    def remaining_s(self) -> float:
        if self.fault_lockout:
            return 0.0
        return max(0.0, self.current_duration_s - self.elapsed_in_stage_s)

    @property
    def cycle_elapsed_s(self) -> float:
        if self.fault_lockout or self.startup_active or self.stage_index == 0:
            return 0.0
        before = sum(self.active_timing.durations[: self.stage_index - 1])
        return min(self.active_timing.cycle_duration, before + self.elapsed_in_stage_s)

    @property
    def cycle_progress(self) -> float:
        total = self.active_timing.cycle_duration
        if self.fault_lockout or self.startup_active or total <= 0:
            return 0.0
        return min(1.0, max(0.0, self.cycle_elapsed_s / total))

    def queue_timing(
        self,
        config: SignalTimingConfig,
        *,
        crossing_distance_m: float | None = None,
        walking_speed_mps: float | None = None,
    ) -> tuple[bool, list[str]]:
        ok, errs = validate_timing_config(
            config,
            crossing_distance_m=self._crossing_distance_m if crossing_distance_m is None else crossing_distance_m,
            walking_speed_mps=self._walking_speed_mps if walking_speed_mps is None else walking_speed_mps,
        )
        if not ok:
            return False, errs
        self.pending_timing = config
        return True, []

    def enter_fault(self, reason: str) -> None:
        self.fault_lockout = True
        self.fault_reason = reason
        self.startup_active = False
        self.stage_index = 0
        self.elapsed_in_stage_s = 0.0

    def manual_reset(
        self,
        config: SignalTimingConfig | None = None,
        *,
        crossing_distance_m: float | None = None,
        walking_speed_mps: float | None = None,
    ) -> tuple[bool, list[str]]:
        target = config if config is not None else self.active_timing
        ok, errs = validate_timing_config(
            target,
            crossing_distance_m=self._crossing_distance_m if crossing_distance_m is None else crossing_distance_m,
            walking_speed_mps=self._walking_speed_mps if walking_speed_mps is None else walking_speed_mps,
        )
        if not ok:
            return False, errs
        self.active_timing = target
        self.pending_timing = None
        self.fault_lockout = False
        self.fault_reason = ""
        self.startup_active = True
        self.stage_index = 0
        self.elapsed_in_stage_s = 0.0
        self.just_activated_pending = False
        return True, []

    def advance(self, dt: float) -> bool:
        """Advance sequentially by dt simulation seconds without skipping mandatory stages.

        Returns True if a pending timing configuration became active at a cycle boundary.
        """
        self.just_activated_pending = False
        if self.fault_lockout or dt <= 0.0 or not math.isfinite(dt):
            return False

        # Step at most to the end of the current stage per iteration so no mandatory stage
        # is ever skipped or shortened on delayed updates.
        remaining_dt = dt
        activated = False
        guard = 0
        while remaining_dt > 1e-12 and guard < 16:
            guard += 1
            dur = self.current_duration_s
            time_left = max(0.0, dur - self.elapsed_in_stage_s)
            if remaining_dt + 1e-12 < time_left:
                self.elapsed_in_stage_s += remaining_dt
                break
            remaining_dt = max(0.0, remaining_dt - time_left)
            self.elapsed_in_stage_s = 0.0
            if self.startup_active or self.stage_index == 0:
                self.startup_active = False
                self.stage_index = 1
            elif self.stage_index < len(STAGE_SPECS):
                self.stage_index += 1
            else:
                # Cycle boundary: atomically activate queued timing config if present.
                if self.pending_timing is not None:
                    self.active_timing = self.pending_timing
                    self.pending_timing = None
                    activated = True
                    self.just_activated_pending = True
                self.stage_index = 1
        return activated

    def state_dict(self) -> dict[str, Any]:
        phase = self.current_phase
        return {
            "phase": phase,
            "stage_index": self.stage_index,
            "stage_elapsed_s": round(self.elapsed_in_stage_s, 3),
            "stage_duration_s": round(self.current_duration_s, 3),
            "remaining_s": round(self.remaining_s, 3),
            "cycle_elapsed_s": round(self.cycle_elapsed_s, 3),
            "cycle_duration_s": round(self.active_timing.cycle_duration, 3),
            "cycle_progress": round(self.cycle_progress, 4),
            "startup_active": self.startup_active,
            "fault_lockout": self.fault_lockout,
            "fault_reason": self.fault_reason,
            "has_pending": self.pending_timing is not None,
            "active_timing": self.active_timing.to_dict(),
            "pending_timing": self.pending_timing.to_dict() if self.pending_timing is not None else None,
            "aspects": signal_aspects(phase, elapsed_in_stage_s=self.elapsed_in_stage_s, live=True),
            "just_activated_pending": self.just_activated_pending,
        }

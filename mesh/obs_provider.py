"""Direct observation provider, normalization, and summaries (no AI inference)."""

from __future__ import annotations

from dataclasses import dataclass
import threading
import logging
from typing import Literal

from core.geometry import DEFAULT_GEOMETRY
from mesh.contracts import (
    EndpointConfig,
    ObservationSnapshot,
    ValidityStatus,
    is_fresh,
    monotonic_now,
)
from mesh.sim_backend import fetch_simulator_snapshot, get_simulation_service

ProviderMode = Literal["in_process", "http"]


@dataclass(frozen=True)
class ObservationSummary:
    """Normalized summary derived from direct simulation observations."""

    source: str
    source_id: str
    validity: ValidityStatus
    tick: int
    phase: str
    vehicles: int
    pedestrians: int
    crossing_occupied: bool
    age_s: float | None

    @property
    def live(self) -> bool:
        return self.validity == "valid"

    @property
    def vehicle_text(self) -> str:
        return str(self.vehicles) if self.live else "—"

    @property
    def pedestrian_text(self) -> str:
        return str(self.pedestrians) if self.live else "—"

    @property
    def phase_text(self) -> str:
        return phase_label(self.phase) if self.live else "Phase unknown"

    @property
    def crossing_text(self) -> str:
        if not self.live:
            return "Crossing unknown"
        return "Crossing · Occupied" if self.crossing_occupied else "Crossing · Clear"

    @property
    def freshness_text(self) -> str:
        age = f" · {self.age_s:.2f} s old" if self.age_s is not None else ""
        return f"{self.validity.capitalize()}{age}"


def summarize_observation(
    snapshot: ObservationSnapshot | None,
    *,
    max_age_s: float = 2.0,
) -> ObservationSummary:
    """Summarize an ObservationSnapshot with explicit freshness and no AI inference."""
    if snapshot is None:
        return ObservationSummary(
            source="unknown",
            source_id="unavailable",
            validity="unavailable",
            tick=0,
            phase="unknown",
            vehicles=0,
            pedestrians=0,
            crossing_occupied=False,
            age_s=None,
        )

    now = monotonic_now()
    age_s = max(0.0, now - snapshot.observed_at_monotonic)
    validity: ValidityStatus = "valid" if is_fresh(snapshot.observed_at_monotonic, max_age_s, now) else "stale"
    crossing_occupied = False
    for ent in snapshot.entities:
        if ent.x is not None and ent.y is not None:
            length = ent.length if ent.length is not None else (
                DEFAULT_GEOMETRY.ped_length if ent.kind == "pedestrian" else DEFAULT_GEOMETRY.vehicle_length
            )
            width = ent.width if ent.width is not None else (
                DEFAULT_GEOMETRY.ped_width if ent.kind == "pedestrian" else DEFAULT_GEOMETRY.vehicle_width
            )
            heading = ent.heading if ent.heading is not None else 0.0
            if DEFAULT_GEOMETRY.is_in_conflict_zone(ent.x, ent.y, length, width, heading):
                crossing_occupied = True
                break
        elif 25.0 < ent.position < 35.0:
            crossing_occupied = True
            break

    return ObservationSummary(
        source=snapshot.source,
        source_id=snapshot.source_id,
        validity=validity,
        tick=snapshot.tick,
        phase=snapshot.phase,
        vehicles=snapshot.vehicles,
        pedestrians=snapshot.pedestrians,
        crossing_occupied=crossing_occupied,
        age_s=age_s,
    )


class ObservationProvider:
    """Provides direct simulation observations from in-process or local HTTP source."""

    def __init__(
        self,
        mode: ProviderMode = "in_process",
        endpoint: EndpointConfig | None = None,
    ) -> None:
        self.mode: ProviderMode = mode
        self.endpoint = endpoint or EndpointConfig(host="127.0.0.1", port=8765, timeout_s=1.0)

    def read_snapshot(self, junction_id: str = "J01") -> ObservationSnapshot | None:
        if self.mode == "http":
            return fetch_simulator_snapshot(self.endpoint)
        return get_simulation_service(junction_id).snapshot()

    def read_summary(
        self,
        max_age_s: float = 2.0,
        junction_id: str = "J01",
    ) -> tuple[ObservationSnapshot | None, ObservationSummary]:
        snap = self.read_snapshot(junction_id=junction_id)
        return snap, summarize_observation(snap, max_age_s=max_age_s)


class PresentationPoller:
    """Demand-driven HTTP polling, independent of controller reads."""
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._key: tuple[str, EndpointConfig] | None = None
        self._generation = 0
        self._busy = False
        self._next_poll = 0.0
        self._snapshot: ObservationSnapshot | None = None

    def read(self, provider: ObservationProvider, junction_id: str) -> ObservationSnapshot | None:
        # Only J01 supports HTTP. Other worlds never touch the shared poller.
        if junction_id != "J01":
            return provider.read_snapshot(junction_id=junction_id)
        mode, endpoint = provider.mode, provider.endpoint
        key = (mode, endpoint)
        with self._lock:
            if key != self._key:
                self._key = key
                self._generation += 1
                self._snapshot = None
                self._next_poll = 0.0
            if mode == "http":
                now = monotonic_now()
                if not self._busy and now >= self._next_poll:
                    self._busy = True
                    self._next_poll = now + 0.2
                    worker = threading.Thread(
                        target=self._fetch, args=(provider, endpoint, self._generation), daemon=True
                    )
                    try:
                        worker.start()
                    except RuntimeError:
                        self._busy = False
                        self._snapshot = None
                return self._snapshot
        return provider.read_snapshot(junction_id=junction_id)

    def _fetch(self, provider: ObservationProvider, endpoint: EndpointConfig, generation: int) -> None:
        snapshot = None
        try:
            snapshot = fetch_simulator_snapshot(endpoint)
        except Exception:
            logging.getLogger(__name__).exception("Presentation HTTP observation failed")
        finally:
            with self._lock:
                if generation == self._generation and (provider.mode, provider.endpoint) == self._key:
                    self._snapshot = snapshot
                self._busy = False


_PRESENTATION_POLLER = PresentationPoller()


def read_presentation_snapshot(provider: ObservationProvider, junction_id: str) -> ObservationSnapshot | None:
    return _PRESENTATION_POLLER.read(provider, junction_id)


_DEFAULT_OBS_PROVIDER = ObservationProvider()
_LOCAL_OBS_PROVIDER = ObservationProvider()


def get_observation_provider() -> ObservationProvider:
    """Return the shared ObservationProvider instance."""
    return _DEFAULT_OBS_PROVIDER


def presentation_provider(junction_id: str) -> ObservationProvider:
    """Only J01 follows the shared local/HTTP selection."""
    return _DEFAULT_OBS_PROVIDER if junction_id == "J01" else _LOCAL_OBS_PROVIDER


def source_label(provider: ObservationProvider, summary: ObservationSummary) -> str:
    if summary.source == "physical_camera":
        return "Physical camera"
    if summary.source != "simulation":
        return "Source unavailable"
    return "Simulation · HTTP" if provider.mode == "http" else "Simulation · Local"


def phase_label(phase: str) -> str:
    return {
        "startup_all_red": "All red · Startup clearance",
        "vehicle_red_amber": "Vehicle red + amber",
        "vehicle_green": "Vehicle green",
        "vehicle_amber": "Vehicle amber",
        "walk": "Pedestrian green",
        "pedestrian_flashing_green": "Pedestrian flashing green",
        "pedestrian_clearance": "Pedestrian flashing green",
        "all_red_before_walk": "All red · Before walk",
        "all_red_before_drive": "All red · Before drive",
        "all_red_occupancy": "All red · Occupancy hold",
        "fault_lockout": "All red · Fault lockout",
    }.get(phase, "Phase unknown")

"""Headless simulation backend, safety/command validation, and HTTP adapter."""

from __future__ import annotations

import json
import threading
from urllib.error import URLError
from urllib.request import urlopen

from core.geometry import DEFAULT_GEOMETRY as _DEFAULT_GEOMETRY, MINIATURE_GEOMETRY as _MINIATURE_GEOMETRY, RoadGeometry
from core.world import World
from mesh.contracts import (
    ControlLease,
    EndpointConfig,
    EntityState,
    ObservationSnapshot,
    SignalCommand,
    SignalPhase,
    monotonic_now,
)


def snapshot_from_dict(data: dict[str, object], source_id: str = "sim-local") -> ObservationSnapshot:
    """Convert raw simulator dictionary into a normalized ObservationSnapshot."""
    raw_entities = data.get("entities", [])
    entities: list[EntityState] = []
    if isinstance(raw_entities, list):
        for item in raw_entities:
            if isinstance(item, dict):
                entities.append(
                    EntityState(
                        id=int(item["id"]),
                        kind="pedestrian" if item.get("kind") == "pedestrian" else "vehicle",
                        lane=int(item["lane"]),
                        position=float(item["position"]),
                        speed=float(item["speed"]) if isinstance(item.get("speed"), (int, float)) else None,
                        x=float(item["x"]) if isinstance(item.get("x"), (int, float)) else None,
                        y=float(item["y"]) if isinstance(item.get("y"), (int, float)) else None,
                        heading=float(item["heading"]) if isinstance(item.get("heading"), (int, float)) else None,
                        length=float(item["length"]) if isinstance(item.get("length"), (int, float)) else None,
                        width=float(item["width"]) if isinstance(item.get("width"), (int, float)) else None,
                        height=float(item["height"]) if isinstance(item.get("height"), (int, float)) else None,
                    )
                )
    produced_at = data.get("produced_at_monotonic")
    observed_at = float(produced_at) if isinstance(produced_at, (int, float)) else monotonic_now()

    raw_sig = data.get("signal_state")
    signal_state = dict(raw_sig) if isinstance(raw_sig, dict) else None

    return ObservationSnapshot(
        source="simulation",
        source_id=source_id,
        tick=int(data.get("tick", 0)),
        sim_time_s=float(data.get("time", 0.0)),
        observed_at_monotonic=observed_at,
        phase=str(data.get("phase", "all_red_occupancy")),
        entities=tuple(entities),
        vehicles=int(data.get("vehicles", 0)),
        pedestrians=int(data.get("pedestrians", 0)),
        confidence=None,
        signal_state=signal_state,
    )


def fetch_simulator_snapshot(endpoint: EndpointConfig) -> ObservationSnapshot | None:
    """Fetch read-only observation snapshot from standalone simulator HTTP endpoint."""
    url = f"http://{endpoint.host}:{endpoint.port}/observations"
    try:
        with urlopen(url, timeout=endpoint.timeout_s) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        if isinstance(payload, dict):
            return snapshot_from_dict(payload, source_id=f"{endpoint.host}:{endpoint.port}")
    except (URLError, TimeoutError, ValueError, OSError):
        return None
    return None


class SimulationService:
    """Thread-safe headless simulation service reusing core.world.World."""

    def __init__(self, seed: int = 1, geometry: RoadGeometry = _DEFAULT_GEOMETRY) -> None:
        self._seed = seed
        self._world = World(seed=seed, geometry=geometry)
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._worker: threading.Thread | None = None
        self._active_command: SignalCommand | None = None
        self._on_timing_activated: Any = None

    def set_timing_activated_callback(self, callback: Any) -> None:
        self._on_timing_activated = callback

    @property
    def geometry(self) -> Any:
        with self._lock:
            return self._world.geometry

    @property
    def is_running(self) -> bool:
        return self._worker is not None and self._worker.is_alive()

    def start(self) -> None:
        if self.is_running:
            return
        self._stop_event.clear()
        self._worker = threading.Thread(target=self._run_loop, daemon=True)
        self._worker.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._worker is not None:
            self._worker.join(timeout=1.0)
            self._worker = None

    def step_once(self) -> None:
        activated = False
        with self._lock:
            self._world.step()
            activated = self._world.controller.just_activated_pending
        if activated and self._on_timing_activated is not None:
            self._on_timing_activated()

    def reset(self, seed: int | None = None) -> None:
        with self._lock:
            if seed is not None:
                self._seed = seed
            timing = self._world.controller.active_timing
            geometry = self._world.geometry
            self._world = World(seed=self._seed, geometry=geometry, timing=timing)
            self._active_command = None

    def queue_timing(self, config: Any) -> tuple[bool, list[str]]:
        with self._lock:
            return self._world.controller.queue_timing(config)

    def apply_restored_timing(self, config: Any) -> tuple[bool, list[str]]:
        with self._lock:
            return self._world.controller.manual_reset(config)

    def manual_reset_controller(self) -> tuple[bool, list[str]]:
        with self._lock:
            self._active_command = None
            self._world.external_phase = None
            self._world.external_expires_at = None
            return self._world.controller.manual_reset()

    def signal_state(self) -> dict[str, object]:
        with self._lock:
            state = self._world.controller.state_dict()
            state["effective_phase"] = self._world.phase
            return state

    def apply_command(
        self,
        command: SignalCommand,
        lease: ControlLease | None,
    ) -> tuple[bool, str, SignalPhase | None]:
        """Validate lease, expiry, fault/startup interlock, and occupancy safety."""
        now = monotonic_now()
        if lease is None or not lease.is_active(now):
            return False, "inactive_or_missing_lease", None
        if command.lease_id != lease.lease_id:
            return False, "lease_mismatch", None
        if command.is_expired(now):
            return False, "expired_command", None

        with self._lock:
            if self._world.controller.fault_lockout:
                return False, "fault_lockout", "fault_lockout"
            if self._world.controller.startup_active:
                return False, "startup_clearance", "startup_all_red"
            safe = self._world.set_external_phase(command.phase, command.expires_at_monotonic)
            self._active_command = command
            return True, "accepted", safe  # type: ignore[return-value]

    def snapshot(self) -> ObservationSnapshot:
        with self._lock:
            raw = self._world.snapshot()
        return snapshot_from_dict(raw, source_id="in-process-world")

    def _run_loop(self) -> None:
        while not self._stop_event.wait(self._world.DT):
            activated = False
            with self._lock:
                self._world.step()
                activated = self._world.controller.just_activated_pending
            if activated and self._on_timing_activated is not None:
                try:
                    self._on_timing_activated()
                except Exception:
                    pass


_DEFAULT_SIM_SERVICE = SimulationService(seed=1, geometry=_MINIATURE_GEOMETRY)
_SIM_SERVICES: dict[str, SimulationService] = {
    "J01": _DEFAULT_SIM_SERVICE,
    "J02": SimulationService(seed=2),
    "J03": SimulationService(seed=3),
    "J04": SimulationService(seed=4),
    "J05": SimulationService(seed=5),
    "J06": SimulationService(seed=6),
    "J07": SimulationService(seed=7),
}


def get_simulation_service(junction_id: str = "J01") -> SimulationService:
    """Return the SimulationService for the given junction ID (defaults to J01)."""
    return _SIM_SERVICES.get(junction_id, _DEFAULT_SIM_SERVICE)


def get_simulation_services() -> dict[str, SimulationService]:
    """Return all registered headless SimulationService instances."""
    return dict(_SIM_SERVICES)

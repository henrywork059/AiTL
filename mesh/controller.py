"""Virtual fixed-time controller, safety interlocks, leases, and fallback."""

from __future__ import annotations

import threading
import uuid

from core.signals import permissions
from mesh.contracts import (
    ControlDecision,
    ControlLease,
    SignalCommand,
    SignalPhase,
    monotonic_now,
)
from mesh.obs_provider import get_observation_provider
from mesh.sim_backend import get_simulation_service


class ControllerService:
    """Virtual-only fixed-time controller with lease and occupancy safety interlocks."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._running = False
        self._stop_event = threading.Event()
        self._worker: threading.Thread | None = None
        self._lease: ControlLease | None = None
        self._last_decision: ControlDecision | None = None
        self._last_command_status: str = "idle"

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def active_lease(self) -> ControlLease | None:
        with self._lock:
            if self._lease is not None and not self._lease.is_active():
                self._lease = None
            return self._lease

    @property
    def last_decision(self) -> ControlDecision | None:
        with self._lock:
            return self._last_decision

    @property
    def last_command_status(self) -> str:
        with self._lock:
            return self._last_command_status

    def start(self) -> None:
        with self._lock:
            if self._running:
                return
            self._running = True
            self._stop_event.clear()
            self._worker = threading.Thread(target=self._run_loop, daemon=True)
            self._worker.start()

    def stop(self) -> None:
        with self._lock:
            self._running = False
            self._stop_event.set()
            worker = self._worker
            self._worker = None
            self._last_command_status = "stopped_fallback"
        if worker is not None:
            worker.join(timeout=1.0)

    def _run_loop(self) -> None:
        while not self._stop_event.wait(0.5):
            self.evaluate_and_issue()

    def acquire_lease(self, holder_id: str = "mesh-controller", ttl_s: float = 10.0) -> ControlLease:
        now = monotonic_now()
        lease = ControlLease(
            lease_id=f"lease-{uuid.uuid4().hex[:8]}",
            holder_id=holder_id,
            acquired_at_monotonic=now,
            expires_at_monotonic=now + max(1.0, ttl_s),
        )
        with self._lock:
            self._lease = lease
        return lease

    def release_lease(self) -> None:
        with self._lock:
            self._lease = None
            self._last_command_status = "lease_released"

    def evaluate_and_issue(self) -> ControlDecision:
        """Follow the world's authoritative sequential state machine with safety interlocks."""
        now = monotonic_now()
        snap, summary = get_observation_provider().read_summary(max_age_s=2.0)

        if snap is None or summary.validity != "valid":
            decision = ControlDecision(
                decision_id=f"dec-{uuid.uuid4().hex[:8]}",
                requested_phase="all_red_occupancy",
                reason=f"safe_fallback: observation {summary.validity}",
                issued_at_monotonic=now,
                ttl_s=1.0,
            )
            with self._lock:
                self._last_decision = decision
                self._last_command_status = "fallback_invalid_observation"
            return decision

        sig = snap.signal_state if isinstance(snap.signal_state, dict) else {}
        auth_phase = str(sig.get("phase", snap.phase))
        target_phase: SignalPhase = auth_phase  # type: ignore[assignment]
        drive, walk = permissions(target_phase)
        if sig.get("fault_lockout"):
            target_phase = "fault_lockout"
            reason = f"fault_lockout: {sig.get('fault_reason', 'critical fault')}"
        elif sig.get("startup_active"):
            target_phase = "startup_all_red"
            reason = "startup_clearance_hold"
        elif drive and walk:
            target_phase = "all_red_occupancy"
            reason = "safety_interlock: conflicting_permissions_blocked"
        elif summary.crossing_occupied and (drive or walk):
            target_phase = "all_red_occupancy"
            reason = "safety_interlock: crossing_occupied_clearance_preserved"
        else:
            rem = sig.get("remaining_s")
            rem_txt = f", rem={float(rem):.1f}s" if isinstance(rem, (int, float)) else ""
            reason = f"sequential_state_machine: stage={sig.get('stage_index', '?')}{rem_txt}"

        decision = ControlDecision(
            decision_id=f"dec-{uuid.uuid4().hex[:8]}",
            requested_phase=target_phase,
            reason=reason,
            issued_at_monotonic=now,
            ttl_s=1.0,
        )

        lease = self.active_lease
        if lease is None:
            with self._lock:
                self._last_decision = decision
                self._last_command_status = "no_active_lease"
            return decision

        cmd = SignalCommand(
            command_id=f"cmd-{uuid.uuid4().hex[:8]}",
            phase=decision.requested_phase,
            lease_id=lease.lease_id,
            issued_at_monotonic=now,
            expires_at_monotonic=now + decision.ttl_s,
        )
        accepted, msg, _ = get_simulation_service().apply_command(cmd, lease)
        with self._lock:
            self._last_decision = decision
            self._last_command_status = "accepted" if accepted else f"rejected:{msg}"
        return decision


_DEFAULT_CONTROLLER = ControllerService()


def get_controller_service() -> ControllerService:
    """Return the shared ControllerService instance."""
    return _DEFAULT_CONTROLLER

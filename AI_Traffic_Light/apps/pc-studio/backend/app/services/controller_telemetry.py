"""Bounded session-local controller telemetry; no controller authority or video."""
from collections import deque
from threading import Lock
from time import time, monotonic
from uuid import uuid4


class ControllerTelemetry:
    def __init__(self, interval_ms: int, capacity: int = 21600):
        self.interval_ms = interval_ms
        self.capacity = capacity
        self.session = uuid4().hex
        self._samples = deque(maxlen=capacity)
        self._lock = Lock()

    def record(self, state=None, *, timestamp_ms=None, monotonic_ms=None):
        state = state or {}
        policy = state.get("signal_policy")
        policy = policy if isinstance(policy, dict) and str(state.get("data_source", "")).startswith("simulation_signal+") else {}
        mode = policy.get("mode")
        if not policy:
            category = "unavailable"
        elif mode == "fixed":
            category = "fixed"
        elif mode == "test" or policy.get("dry_run") is True:
            category = "test"
        elif mode == "adaptive" and policy.get("data_fresh") is False:
            category = "fallback"
        elif mode == "adaptive" and policy.get("data_fresh") is True:
            category = "adaptive_fresh"
        else:
            category = "unavailable"
        observation = state.get("traffic_observation") or {}
        qualified = observation.get("available") is True
        sample = {
            "timestamp_ms": int(time()*1000) if timestamp_ms is None else timestamp_ms,
            "monotonic_ms": int(monotonic()*1000) if monotonic_ms is None else monotonic_ms,
            "category": category, "strategy": mode, "profile": policy.get("active_profile"),
            "phase": policy.get("phase"), "incident_hold": policy.get("incident_hold"),
            "fallback_reason": policy.get("fallback_reason") if category == "fallback" else None,
            "observation_available": qualified,
            "source_id": observation.get("source_id") if qualified else None,
            "intersection_id": observation.get("intersection_id") if qualified else None,
            "provenance": observation.get("provenance") if qualified else None,
            "session_generation": observation.get("session_generation") if qualified else None,
            "source_epoch": observation.get("source_epoch") if qualified else None,
            "mode_generation": observation.get("mode_generation") if qualified else None,
        }
        with self._lock:
            self._samples.append(sample)

    def query(self, limit=10000):
        with self._lock:
            samples = list(self._samples)[-limit:]
        return {"session": self.session, "interval_ms": self.interval_ms, "capacity": self.capacity,
                "samples": samples, "scope": "current_backend_session_simulation_controller_only",
                "persistent": False, "prototype_only": True}

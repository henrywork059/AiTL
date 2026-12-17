"""Bounded session-local controller telemetry; optional durable metadata archive."""
from collections import deque
from pathlib import Path
import sqlite3
from threading import Lock
from time import time, monotonic
from uuid import uuid4

from app.services.controller_telemetry_archive import ControllerTelemetryArchive


class ControllerTelemetry:
    def __init__(self, interval_ms: int, capacity: int = 21600, *, archive_path: Path | None = None):
        self.interval_ms = interval_ms
        self.capacity = capacity
        self.session = uuid4().hex
        self._samples = deque(maxlen=capacity)
        self._lock = Lock()
        self._archive = ControllerTelemetryArchive(archive_path, capacity) if archive_path is not None else None
        self._archive_write_failures = 0
        self._archive_write_failed = False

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
            "source_timestamp_ms": observation.get("source_timestamp_ms") if qualified else None,
            "source_frame_number": observation.get("source_frame_number") if qualified else None,
        }
        with self._lock:
            self._samples.append(sample)
            if self._archive is not None:
                try:
                    self._archive.append(self.session, self.interval_ms, sample)
                    self._archive_write_failed = False
                except (OSError, sqlite3.Error):
                    # A storage failure must not break the live sampling path or traffic recorder.
                    self._archive_write_failures += 1
                    self._archive_write_failed = True

    def query(self, limit=10000, session=None):
        with self._lock:
            current = session is None or session == self.session
            samples = list(self._samples)[-limit:] if current else []
            retained = len(self._samples) if current else 0
            interval = self.interval_ms if current else None
            archive = {"available": False, "capacity": self.capacity, "sessions": [],
                       "reason": "disabled" if self._archive is None else "storage_unavailable"}
            if self._archive is not None:
                try:
                    archive, rows, archived_interval, archived_count = self._archive.query(None if current else session, limit)
                    if not current:
                        samples, interval, retained = rows, archived_interval, archived_count
                except (OSError, sqlite3.Error, ValueError):
                    pass
            archive.update(write_failures_current_session=self._archive_write_failures,
                           last_write_failed=self._archive_write_failed)
        return {"session": self.session if current else session, "current_session": self.session,
                "interval_ms": interval, "capacity": self.capacity, "samples": samples,
                "retained_samples": retained, "archive": archive,
                "scope": "current_backend_session_simulation_controller_only" if current else "archived_backend_session_simulation_controller_only",
                "persistent": not current and archive["available"], "prototype_only": True}

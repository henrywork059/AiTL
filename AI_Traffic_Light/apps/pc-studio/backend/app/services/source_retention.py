"""Explicit metadata retention policy; absent policies preserve existing behavior."""
from __future__ import annotations
from copy import deepcopy
import math
import os
from pathlib import Path
import re
from threading import RLock
from time import time
from typing import Any
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.json_store import read_json, write_json_atomic


class SourceRetentionService:
    def __init__(self, path: Path | None = None):
        self.path = Path(os.environ.get("MESH_SOURCE_RETENTION_PATH") or path or Path(__file__).resolve().parents[5] / "config/source_retention.json")
        self.path = self.path.expanduser().resolve()
        self._lock = RLock()
        # Serialize mutations without blocking policy readers inside archive locks.
        self._mutation_lock = RLock()

    @staticmethod
    def validate(value: Any) -> dict[str, Any]:
        def invalid(message):
            raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, message, status_code=422)
        if not isinstance(value, dict) or (set(value) - {"schema_version", "policies", "controller_max_events"} or not {"schema_version", "policies"}.issubset(value)) or (type(value["schema_version"]) is not int or value["schema_version"] != 1) or not isinstance(value["policies"], list) or len(value["policies"]) > 128:
            invalid("Retention requires schema 1 and at most 128 explicit source policies.")
        capacity = value.get("controller_max_events")
        if capacity is not None and (type(capacity) is not int or not 2000 <= capacity <= 200000):
            invalid("Controller event retention must be 2000-200000 records per archive, or null to preserve existing history.")
        policies, seen = [], set()
        for raw in value["policies"]:
            if not isinstance(raw, dict) or set(raw) != {"source_id", "occupancy_max_records", "flow_max_records", "max_age_seconds"}:
                invalid("Retention policy fields are invalid.")
            source = raw["source_id"]
            if not isinstance(source, str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", source) or source in seen:
                invalid("Retention source must be a unique source ID.")
            seen.add(source)
            for field, low, high in (("occupancy_max_records", 100, 200000), ("flow_max_records", 100, 500000), ("max_age_seconds", 60, 31536000)):
                number = raw[field]
                if number is not None and (type(number) is not int or not low <= number <= high):
                    invalid("Retention bounds must be integer values in supported limits, or null to preserve global retention.")
            policies.append(dict(raw))
        return {"schema_version": 1, "policies": policies, "controller_max_events": capacity}

    def get(self) -> dict[str, Any]:
        with self._lock:
            if not self.path.exists():
                return {"schema_version": 1, "policies": [], "controller_max_events": None}
            try:
                return self.validate(read_json(self.path))
            except (OSError, ValueError, AppError) as exc:
                raise AppError(ErrorCode.SETTINGS_READ_FAILED, "Source retention configuration unavailable.", status_code=500) from exc

    def save(self, value: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
        valid, expected = self.validate(value), self.validate(expected)
        with self._mutation_lock, self._lock:
            if self.get() != expected:
                raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Retention policy changed. Reload before saving.", status_code=409)
            try:
                write_json_atomic(self.path, valid)
            except OSError as exc:
                raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Retention policy could not be saved.", status_code=500) from exc
        return deepcopy(valid)

    def apply(self, value: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
        from app.services.traffic_history import traffic_history_service
        from app.services.traffic_flow import traffic_flow_service
        with self._mutation_lock:
            return self._apply_locked(value, expected, traffic_history_service, traffic_flow_service)

    def _apply_locked(self, value, expected, traffic_history_service, traffic_flow_service):
        policy = self.save(value, expected)
        # Independent files are not an atomic transaction. Failure can follow a
        # successful first compaction; callers must reload before retrying.
        try:
            occupancy = traffic_history_service.apply_retention(policy=policy)
            flow = traffic_flow_service.apply_retention(policy=policy)
            if policy["controller_max_events"] is not None:
                from app.services.signal_rules import signal_rules_service
                from app.services.crosswalk_signals import crosswalk_signal_service
                signal_rules_service.compact_history(policy["controller_max_events"])
                crosswalk_signal_service.compact_histories(policy["controller_max_events"])
        except (AppError, OSError, ValueError, TypeError) as exc:
            raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Retention policy saved; some metadata collections may already be pruned. Reload policy and inspect history before retrying.", status_code=500) from exc
        return {"occupancy": occupancy, "flow": flow, "scope": "occupancy_flow_and_explicit_controller_event_metadata"}

    def retain(self, records: list[dict[str, Any]], kind: str, *, now_ms: int | None = None, policy: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        policies = {row["source_id"]: row for row in (self.validate(policy) if policy is not None else self.get())["policies"]}
        if not policies:
            return records
        now = int(time()*1000) if now_ms is None else now_ms
        counts, retained = {}, []
        timestamp_key = "recorded_at_ms" if kind == "occupancy" else "timestamp_ms"
        for record in reversed(records):
            source = record.get("source_id")
            policy = policies.get(source) if isinstance(source, str) else None
            if policy:
                stamp, expiry = record.get(timestamp_key), policy["max_age_seconds"]
                if expiry is not None and type(stamp) in (int, float) and math.isfinite(stamp) and 0 <= stamp < now - expiry*1000:
                    continue
                cap = policy[kind + "_max_records"]
                if cap is not None and counts.get(source, 0) >= cap:
                    continue
                counts[source] = counts.get(source, 0) + 1
            retained.append(record)
        return list(reversed(retained))


source_retention_service = SourceRetentionService()

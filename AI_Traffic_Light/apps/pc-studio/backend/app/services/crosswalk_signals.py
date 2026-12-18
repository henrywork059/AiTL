"""Independent simulation signal runtimes per saved crosswalk.

Network links are topology only; no neighbour commands or physical actuation.
"""
from __future__ import annotations

from collections import deque
from copy import deepcopy
from uuid import uuid4
import json
from pathlib import Path
from threading import RLock
import time
from typing import Any, Callable

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.services.intersection_network import intersection_network_service
from app.services.crosswalks import CrosswalkService, crosswalk_service
from app.services.crosswalk_observations import MAX_FRAME_AGE_MS, crosswalk_observation
from app.services.crosswalk_signal_coordinator import coordinate_crosswalk_signals
from app.services.emergency_evidence import confirmed_emergency, emergency_verification_summary
from app.services.signal_rules import (
    PROJECT_ROOT, SignalRulesService, signal_rules_service, read_signal_event_history,
)


class CrosswalkSignalService:
    def __init__(
        self,
        *,
        crosswalks: CrosswalkService | None = None,
        shared_rules: SignalRulesService | None = None,
        clock: Callable[[], float] = time.monotonic,
        history_root: Path | None = None,
        junction_configuration: Callable[[], dict[str, Any]] | None = None,
    ) -> None:
        self._crosswalks = crosswalks or crosswalk_service
        self._rules = shared_rules or signal_rules_service
        self._clock = clock
        self._junction_configuration = junction_configuration
        self._profile_bindings: dict[str, dict[str, Any]] = {}
        self._history_root = history_root or PROJECT_ROOT / "outputs" / "signal_rules" / "crosswalks"
        self._lock = RLock()
        self._inspection_events: deque[dict[str, Any]] = deque(maxlen=256)
        self._inspection_session = uuid4().hex
        self._controllers: dict[str, SignalRulesService] = {}
        self._rules_key: str | None = None
        self._last_tick: float | None = None
        self._elapsed_seconds = 0.0
        self._running = False
        self._controller_mode: str | None = None
        self._virtual_preview_enabled = False
        self._last_virtual_update = 0.0
        self._frame_signatures: dict[str, tuple[tuple[Any, ...], ...]] = {}
        self._observation_meta: dict[str, dict[str, Any]] = {}
        self._emergency_evidence: dict[str, dict[str, Any]] = {}
        self._active_routes: set[str] = set()
        self._priority_requests: dict[str, dict[str, Any]] = {}
        self._controller_clocks: dict[str, float] = {}
        self._held_crosswalks: set[str] = set()
        self._coordination_grants: dict[str, str] = {}
        self._coordination_released: dict[str, tuple[str, float]] = {}

    def _inspection_event_locked(self, state: str, target: str, request: dict[str, Any], reason: str) -> None:
        event = {"event_id": uuid4().hex, "timestamp_ms": int(time.time()*1000),
                 "session_id": self._inspection_session, "request_id": request.get("request_id"),
                 "source_crosswalk_id": request.get("source_crosswalk_id"), "target_crosswalk_id": target,
                 "state": state, "reason": reason, "provenance": "virtual_coordinator",
                 "verification": request.get("verification"), "physical_confirmation": None}
        self._inspection_events.append(event)
        controller = self._controllers.get(target)
        if controller is not None:
            controller.record_inspection_event("emergency_lifecycle", event)

    def _stop_locked(self) -> None:
        for target, request in self._priority_requests.items():
            self._inspection_event_locked("withdrawn", target, request, "Controller session stopped or configuration/mode changed")
        self._controllers.clear()
        self._rules_key = None
        self._last_tick = None
        self._elapsed_seconds = 0.0
        self._running = False
        self._controller_mode = None
        self._frame_signatures.clear()
        self._observation_meta.clear()
        self._emergency_evidence.clear()
        self._active_routes.clear()
        self._priority_requests.clear()
        self._controller_clocks.clear()
        self._held_crosswalks.clear()
        self._coordination_grants.clear()
        self._coordination_released.clear()

    def status(self, *, simulation_enabled: bool, simulation_paused: bool = False,
               virtual_preview: bool | None = None) -> dict[str, Any]:
        """Advance each controller on one simulation clock; never copy another crosswalk's phase."""
        config = self._crosswalks.get()
        crosswalks = config["crosswalks"]
        links = config.get("network", {}).get("links", [])
        neighbors: dict[str, set[str]] = {item["id"]: set() for item in crosswalks}
        for link in links:
            source, destination = link["source_crosswalk_id"], link["destination_crosswalk_id"]
            if source in neighbors and destination in neighbors:
                neighbors[source].add(destination)
                neighbors[destination].add(source)

        with self._lock:
            if virtual_preview is not None:
                self._virtual_preview_enabled = virtual_preview
                self._last_virtual_update = time.monotonic()
            if not simulation_enabled and (
                not self._virtual_preview_enabled
                or time.monotonic() - self._last_virtual_update > 6.0
            ):
                self._virtual_preview_enabled = False
                self._stop_locked()
                return self._response(crosswalks, neighbors, False, False, {}, False)

            now = self._clock()
            try:
                rules_configuration = self._rules.get_config()
                junctions = self._junction_configuration()["intersections"] if self._junction_configuration is not None else []
            except (AppError, OSError, ValueError, KeyError, TypeError):
                self._stop_locked()
                self._profile_bindings.clear()
                return self._response(crosswalks, neighbors, False, False, {}, simulation_enabled)
            bindings: dict[str, dict[str, Any]] = {}
            if self._junction_configuration is not None:
                for junction in junctions:
                    for crossing_id in junction["crosswalk_edges"].values():
                        if crossing_id:
                            if crossing_id in bindings:
                                bindings[crossing_id] = {"enabled": False, "signal_profile": None,
                                                         "reason": "Ambiguous junction binding"}
                            else:
                                bindings[crossing_id] = {"intersection_id": junction["id"],
                                    "signal_profile": junction["signal_profile"], "enabled": junction["enabled"]}
            settings_key = json.dumps([rules_configuration, bindings, config], sort_keys=True)
            mode = "simulation" if simulation_enabled else "virtual"
            if not self._running or settings_key != self._rules_key or mode != self._controller_mode:
                self._stop_locked()
                self._running = True
                self._rules_key = settings_key
                self._controller_mode = mode
            self._profile_bindings = bindings
            delta = max(0.0, now - self._last_tick) if self._last_tick is not None and not simulation_paused else 0.0
            self._elapsed_seconds += delta
            self._last_tick = now

            valid_ids = {item["id"] for item in crosswalks}
            for stale_id in set(self._controllers) - valid_ids:
                if stale_id in self._priority_requests:
                    self._inspection_event_locked("withdrawn", stale_id, self._priority_requests[stale_id], "Target crossing removed")
                del self._controllers[stale_id]
                self._frame_signatures.pop(stale_id, None)
                self._observation_meta.pop(stale_id, None)
                self._emergency_evidence.pop(stale_id, None)
                self._priority_requests.pop(stale_id, None)
                self._controller_clocks.pop(stale_id, None)
                self._held_crosswalks.discard(stale_id)
                self._coordination_grants.pop(stale_id, None)
                self._coordination_released.pop(stale_id, None)
            enabled_routes = {
                (link["source_crosswalk_id"], link["destination_crosswalk_id"])
                if link.get("emergency_route") == "source_to_destination"
                else (link["destination_crosswalk_id"], link["source_crosswalk_id"])
                for link in links
                if link.get("movement_conflicts") and link.get("emergency_route", "off") != "off"
            }
            self._withdraw_invalid_priority_locked(now, enabled_routes)
            states: dict[str, dict[str, Any]] = {}
            for item in crosswalks:
                crosswalk_id = item["id"]
                binding = bindings.get(crosswalk_id)
                if binding and (not binding["enabled"] or binding["signal_profile"] not in rules_configuration["profiles"]):
                    # Invalid/disabled bindings never silently select another profile.
                    continue
                if crosswalk_id not in self._controllers:
                    local_configuration = deepcopy(rules_configuration)
                    if binding:
                        local_configuration["active_profile"] = binding["signal_profile"]
                    # Existing independent runtime receives a validated in-memory profile snapshot.
                    # The shared persisted rule configuration is never overwritten.
                    self._controllers[crosswalk_id] = SignalRulesService(
                        config_path=self._rules.config_path,
                        history_path=self._history_root / (crosswalk_id + ".jsonl"),
                        respect_environment=False, runtime_configuration=local_configuration, retention=self._rules.history_retention,
                    )
                local_clock = self._controller_clocks.get(crosswalk_id, 0.0)
                if crosswalk_id not in self._held_crosswalks:
                    local_clock += delta
                self._controller_clocks[crosswalk_id] = local_clock
                states[crosswalk_id] = self._controllers[crosswalk_id].signal_state(local_clock)
            coordinated, held, grants, released = coordinate_crosswalk_signals(
                states, links, now=self._elapsed_seconds,
                previous_grants=self._coordination_grants,
                released=self._coordination_released,
                previous_held=self._held_crosswalks,
                emergency_targets={
                    crosswalk_id for crosswalk_id, priority in self._priority_requests.items()
                    if now < priority["expires_at"]
                },
            )
            self._held_crosswalks = held
            self._coordination_grants = grants
            self._coordination_released = released
            return self._response(
                crosswalks, neighbors, True, simulation_paused, coordinated, simulation_enabled,
                emergency_routes_enabled=any(link.get("emergency_route", "off") != "off" for link in links),
                conflicts_configured=any(link.get("movement_conflicts") for link in links),
            )

    def compact_histories(self, capacity: int) -> None:
        # No new controller is constructed. Include configured inactive archives;
        # removed crossing archives are preserved for explicit manual recovery.
        from app.core.json_store import write_json_atomic
        if type(capacity) is not int or not 2000 <= capacity <= 200000:
            raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Controller event retention is outside supported limits.", status_code=422)
        config = self._crosswalks.get()
        with self._lock:
            for crossing in config["crosswalks"]:
                path = self._history_root / (crossing["id"] + ".jsonl")
                if path.is_file():
                    try:
                        write_json_atomic(path, read_signal_event_history(path, capacity), jsonl=True)
                    except OSError as exc:
                        raise AppError(ErrorCode.SETTINGS_WRITE_FAILED, "Crossing event compaction failed.", status_code=500) from exc

    def _response(
        self,
        crosswalks: list[dict[str, Any]],
        neighbors: dict[str, set[str]],
        running: bool,
        paused: bool,
        states: dict[str, dict[str, Any]],
        camera_simulation_enabled: bool,
        *,
        emergency_routes_enabled: bool = False,
        conflicts_configured: bool = False,
    ) -> dict[str, Any]:
        return {
            "simulation_only": True,
            "simulation_enabled": camera_simulation_enabled,
            "virtual_preview_enabled": running and not camera_simulation_enabled,
            "simulation_paused": paused if running else False,
            "coordination_enabled": running and conflicts_configured,
            "emergency_routes_enabled": emergency_routes_enabled,
            "movement_conflicts_configured": conflicts_configured,
            "hardware_actuation_enabled": False,
            "inspection_session": self._inspection_session,
            "lifecycle_scope": "bounded_current_process_coordinator_events",
            "crosswalks": {
                item["id"]: {
                    "crosswalk_id": item["id"],
                    "controller_id": item["id"],
                    "profile_binding": {**self._profile_bindings.get(item["id"], {}),
                        "scope": "existing_virtual_crossing_controller_only",
                        "available": item["id"] in states,
                        "effective_profile": states.get(item["id"], {}).get("active_profile")},
                    "emergency_lifecycle": [dict(event) for event in self._inspection_events if event["target_crosswalk_id"] == item["id"] or event["source_crosswalk_id"] == item["id"]],
                    "signal": states.get(item["id"]),
                    "status": ("paused" if paused else "simulated" if camera_simulation_enabled else "virtual") if item["id"] in states else "unavailable",
                    "neighbors": sorted(neighbors[item["id"]]),
                    **(self._observation_meta.get(item["id"], {
                        "observation_provenance": "unavailable", "camera_sources": [],
                        "camera_coverage": "unavailable", "region_class_counts": {},
                    }) if running else {
                        "observation_provenance": "unavailable", "camera_sources": [],
                        "camera_coverage": "unavailable", "region_class_counts": {},
                    }),
                    "emergency_verification": (
                        emergency_verification_summary(self._emergency_evidence.get(item["id"]), int(time.time() * 1000), MAX_FRAME_AGE_MS)
                        if running else None
                    ),
                    "emergency_priority_remaining_ms": self._priority_display_validity_locked(item["id"]) if running else None,
                    "emergency_priority": (
                        self._priority_requests[item["id"]]
                        if running and item["id"] in self._priority_requests
                        and self._clock() < self._priority_requests[item["id"]]["expires_at"]
                        else None
                    ),
                    "coordination_reason": (
                        states[item["id"]].get("coordination_reason", "Independent signal; no conflict interlock")
                        if item["id"] in states else "Signal unavailable"
                    ),
                    "coordination_status": (
                        "held" if states.get(item["id"], {}).get("coordination_hold")
                        else "permitted" if conflicts_configured else "independent"
                    ) if running and item["id"] in states else "unavailable",
                    "coordination_wait_seconds": states.get(item["id"], {}).get("coordination_wait_seconds"),
                }
                for item in crosswalks
            },
        }

    def _priority_display_validity_locked(self, target_id: str) -> int | None:
        request = self._priority_requests.get(target_id)
        if not request:
            return None
        verification = emergency_verification_summary(self._emergency_evidence.get(request["source_crosswalk_id"]),
                                                       int(time.time() * 1000), MAX_FRAME_AGE_MS)
        if verification["state"] != "confirmed":
            return 0
        # Conservative display bound only; does not change the existing controller.
        return max(0, min(int((request["expires_at"] - self._clock()) * 1000),
                          min(source["valid_for_ms"] for source in verification["sources"])))

    def _withdraw_invalid_priority_locked(self, now: float, enabled_routes: set[tuple[str, str]]) -> None:
        """Withdraw pending virtual priority when its source evidence or route expires."""
        now_ms = int(time.time() * 1000)
        for target_id, request in list(self._priority_requests.items()):
            source_id = request["source_crosswalk_id"]
            if (now >= request["expires_at"] or (source_id, target_id) not in enabled_routes
                    or not confirmed_emergency(self._emergency_evidence.get(source_id), now_ms, MAX_FRAME_AGE_MS)):
                controller = self._controllers.get(target_id)
                if controller:
                    controller.cancel_simulated_emergency_vehicle()
                reason = "Lease expired" if now >= request["expires_at"] else "Configured route removed" if (source_id, target_id) not in enabled_routes else "Source verification expired or unavailable"
                self._inspection_event_locked("withdrawn", target_id, request, reason)
                del self._priority_requests[target_id]

    def ingest_camera_results(
        self, results: dict[str, dict[str, Any]], *, simulation_enabled: bool,
        simulation_paused: bool = False, model_id: str | None = None,
        virtual_preview: bool = False,
    ) -> None:
        """Automatically route fresh camera detections to only their assigned crossing.

        Runs from the inference worker, independent of whether Network is open.
        No real-world signal output and no crosswalk-to-crosswalk commands.
        """
        self.status(simulation_enabled=simulation_enabled, simulation_paused=simulation_paused,
                    virtual_preview=virtual_preview)
        if not simulation_enabled and not virtual_preview:
            return
        crosswalks = self._crosswalks.get()["crosswalks"]
        with self._lock:
            for crosswalk in crosswalks:
                crosswalk_id = crosswalk["id"]
                controller = self._controllers.get(crosswalk_id)
                if controller is None:
                    continue
                observation, signature, meta = crosswalk_observation(
                    crosswalk, results, model_id=model_id,
                )
                frame_observations = meta.pop("frame_observations", [])
                self._observation_meta[crosswalk_id] = meta
                if observation is None:
                    self._emergency_evidence.pop(crosswalk_id, None)
                    if crosswalk_id in self._frame_signatures:
                        controller.clear_observation()
                        self._frame_signatures.pop(crosswalk_id, None)
                elif self._frame_signatures.get(crosswalk_id) != signature:
                    controller.observe(observation)
                    self._frame_signatures[crosswalk_id] = signature

                # Confirmation is based on distinct, fresh source frames, not on
                # changes to a combined crosswalk signature between worker polls.
                if observation is not None:
                    if model_id is None or meta.get("camera_coverage") != "complete":
                        self._emergency_evidence.pop(crosswalk_id, None)
                        continue
                    evidence = self._emergency_evidence.get(crosswalk_id)
                    if evidence is None or evidence["model_id"] != model_id:
                        evidence = {"model_id": model_id, "latest": {}, "positive": {}}
                    current_sources = {frame["source_id"] for frame in frame_observations}
                    evidence["positive"] = {key: stamp for key, stamp in evidence["positive"].items()
                                            if key[0] in current_sources}
                    evidence["latest"] = {key: value for key, value in evidence["latest"].items()
                                          if key in current_sources}
                    for frame in frame_observations:
                        source = frame["source_id"]
                        frame_number = frame["source_frame_number"]
                        timestamp = frame["timestamp_ms"]
                        identity = (source, frame_number, timestamp, frame["model_id"])
                        previous = evidence["latest"].get(source)
                        # Source counters may reset on reconnect; a newer timestamp
                        # is authoritative, while repeated/older samples stay ignored.
                        if previous and timestamp <= previous[1]:
                            continue
                        if previous and frame_number <= previous[0]:
                            # Never confirm across a counter reset or reused frame ID.
                            evidence["positive"] = {key: value for key, value in evidence["positive"].items()
                                                    if key[0] != source}
                            if frame_number == previous[0]:
                                evidence["latest"][source] = (frame_number, timestamp)
                                continue
                        evidence["latest"][source] = (frame_number, timestamp)
                        if frame["ambulance_observed"]:
                            evidence["positive"][identity] = timestamp
                        else:
                            evidence["positive"] = {
                                key: value for key, value in evidence["positive"].items()
                                if key[0] != source
                            }
                    now_ms = int(time.time() * 1000)
                    evidence["positive"] = {
                        key: timestamp for key, timestamp in evidence["positive"].items()
                        if 0 <= now_ms - timestamp <= MAX_FRAME_AGE_MS
                    }
                    self._emergency_evidence[crosswalk_id] = evidence

            # Only a user-specified directed one-hop route can request a neighbour's
            # virtual vehicle phase. All-red/pedestrian transitions remain local.
            now = self._clock()
            eligible: set[str] = set()
            enabled_routes: set[tuple[str, str]] = set()
            for link in self._crosswalks.get().get("network", {}).get("links", []):
                if not link.get("movement_conflicts"):
                    continue  # Never request adjacent priority without explicit movement conflicts.
                direction = link.get("emergency_route", "off")
                if direction == "source_to_destination":
                    source_id, target_id = link["source_crosswalk_id"], link["destination_crosswalk_id"]
                elif direction == "destination_to_source":
                    source_id, target_id = link["destination_crosswalk_id"], link["source_crosswalk_id"]
                else:
                    continue
                enabled_routes.add((source_id, target_id))
                if not confirmed_emergency(self._emergency_evidence.get(source_id),
                                           int(time.time() * 1000), MAX_FRAME_AGE_MS):
                    continue
                eligible.add(link["id"])
                if link["id"] in self._active_routes:
                    continue
                controller = self._controllers.get(target_id)
                if controller:
                    request = {
                        "request_id": uuid4().hex, "source_crosswalk_id": source_id,
                        "reason": "Confirmed ambulance class; bounded protected vehicle green requested.",
                        "expires_at": now + 30.0,
                        "verification": emergency_verification_summary(self._emergency_evidence.get(source_id), int(time.time()*1000), MAX_FRAME_AGE_MS),
                    }
                    self._inspection_event_locked("requested", target_id, request, request["reason"])
                    accepted = controller.request_simulated_emergency_vehicle(self._controller_clocks.get(target_id, 0.0), source_id)
                    self._inspection_event_locked("accepted" if accepted else "rejected", target_id, request,
                                                  "Virtual controller accepted bounded priority" if accepted else "Virtual controller rejected priority; inspect interlocks/dry run")
                    if accepted:
                        previous = self._priority_requests.get(target_id)
                        if previous:
                            self._inspection_event_locked("superseded", target_id, previous, "A later accepted coordinator request replaced this request")
                        self._active_routes.add(link["id"])
                        self._priority_requests[target_id] = request
            self._active_routes.intersection_update(eligible)
            self._withdraw_invalid_priority_locked(now, enabled_routes)

    def history(self, crosswalk_id: str, *, limit: int = 100) -> dict[str, Any]:
        if crosswalk_id not in {item["id"] for item in self._crosswalks.get()["crosswalks"]}:
            raise AppError(ErrorCode.CROSSWALK_INVALID, "Unknown configured crossing.", status_code=404)
        limit = max(1, min(1000, limit))
        with self._lock:
            events = read_signal_event_history(self._history_root / (crosswalk_id + ".jsonl"), limit)
        return {"crosswalk_id": crosswalk_id, "events": events, "returned_count": len(events),
                "query_limit": limit, "prototype_only": True, "physical_confirmation": None,
                "scope": "retained_prototype_crossing_controller_events"}

    def observe(self, crosswalk_id: str, observation: dict[str, Any]) -> None:
        """Future camera/region adapter: update only one existing simulation controller."""
        with self._lock:
            controller = self._controllers.get(crosswalk_id) if self._running else None
            if controller is None:
                raise AppError(
                    ErrorCode.CROSSWALK_INVALID,
                    "The crosswalk has no active simulated controller.",
                    status_code=409,
                )
            controller.observe(observation)

    def set_test_inputs(self, crosswalk_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
        """Allow independent, simulation-only test inputs without changing global test state."""
        with self._lock:
            controller = self._controllers.get(crosswalk_id) if self._running else None
            if controller is None or self._rules.get_config()["mode"] != "test":
                raise AppError(
                    ErrorCode.CROSSWALK_INVALID,
                    "Enable simulation and Test mode before setting crosswalk test inputs.",
                    status_code=409,
                )
            return controller.set_test_inputs(inputs)


crosswalk_signal_service = CrosswalkSignalService(junction_configuration=intersection_network_service.get)

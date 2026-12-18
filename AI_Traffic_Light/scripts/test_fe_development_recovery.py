"""Offline recovery/conflict, scoped-history and lifecycle regressions.

Added during the owner-authorized no-execution development phase. This file was
not run in that phase. All fixtures use temporary files, never project data.
"""
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/pc-studio/backend"))
from app.core.exceptions import AppError
from app.services import configuration_recovery as recovery
from app.services.crosswalks import CrosswalkService
from app.services.intersection_network import IntersectionNetworkService
from app.services.runtime_settings import RuntimeSettingsService
from app.services.signal_rules import SignalRulesService
from app.services.zones import ZoneService
from app.services.crosswalk_signals import CrosswalkSignalService
from app.services.source_retention import SourceRetentionService
from app.services.traffic_history import TrafficHistoryService
from app.services.traffic_flow import TrafficFlowService


def conflict(call):
    try:
        call()
    except AppError as error:
        assert error.status_code == 409
    else:
        raise AssertionError("Stale expected configuration was accepted")


def invalid_recovery(call):
    try:
        call()
    except AppError as error:
        assert error.status_code == 422
    else:
        raise AssertionError("Malformed recovery was accepted")


def main():
    with TemporaryDirectory(prefix="mesh-recovery-") as directory:
        root = Path(directory)
        runtime = RuntimeSettingsService(settings_path=root / "runtime.json")
        network = IntersectionNetworkService(config_path=root / "network.json")
        crossings = CrosswalkService(config_path=root / "crosswalks.json")
        zones = ZoneService(zone_path=root / "zones.json")
        rules = SignalRulesService(config_path=root / "rules.json", history_path=root / "events.jsonl", respect_environment=False)
        retention = SourceRetentionService(root / "retention.json")
        with patch.multiple(recovery, source_retention_service=retention, runtime_settings_service=runtime, intersection_network_service=network,
                            crosswalk_service=crossings, zone_service=zones, signal_rules_service=rules):
            backup = recovery.configuration_backup()
            from hashlib import sha256
            assert sha256(backup["configuration_json"].encode()).hexdigest() == backup["content_sha256"]
            assert backup["physical_output_allowed"] is False
            sections = json.loads(backup["configuration_json"])
            assert set(sections) == {"runtime", "junctions", "crosswalks", "zones", "signal_rules", "retention"}
            changed = {**sections["runtime"], "training_patience": 19}
            response = recovery.recover_configuration("runtime", changed, sections["runtime"])
            assert response["configuration"]["training_patience"] == 19
            assert response["saved_data_deleted"] is False
            conflict(lambda: recovery.recover_configuration("runtime", sections["runtime"], sections["runtime"]))
            assert runtime.get()["training_patience"] == 19
            runtime_before = (root / "runtime.json").read_bytes()
            invalid_recovery(lambda: recovery.recover_configuration("runtime", {}, runtime.get()))
            invalid_recovery(lambda: recovery.recover_configuration("runtime", {**runtime.get(), "unexpected": True}, runtime.get()))
            assert (root / "runtime.json").read_bytes() == runtime_before
            for malformed in (None, {}, "zones", [None]):
                invalid_recovery(lambda: recovery.recover_configuration("zones", {"zones": malformed}, sections["zones"]))
                invalid_recovery(lambda: recovery.recover_configuration("zones", sections["zones"], {"zones": malformed}))
            assert zones.zones() == sections["zones"]["zones"]
            for section in ("junctions", "crosswalks", "zones", "signal_rules", "retention"):
                response = recovery.recover_configuration(section, sections[section], sections[section])
                assert response["physical_output_allowed"] is False
            assert not (root / "datasets").exists()
        initial = zones.zones()
        updated = [{**initial[0], "label": "Updated"}, *initial[1:]]
        zones.save(updated, expected_zones=initial)
        before = (root / "zones.json").read_bytes()
        conflict(lambda: zones.save(initial, expected_zones=initial))
        assert (root / "zones.json").read_bytes() == before
        conflict(lambda: zones.reset_defaults(expected_zones=initial))
        assert (root / "zones.json").read_bytes() == before
        old = rules.get_config()
        new = {**old, "mode": "adaptive"}
        rules.save_config(new, expected_config=old)
        conflict(lambda: rules.save_config(old, expected_config=old))
        original = crossings.get()
        crossings.save({"schema_version": 1, "crosswalks": [{"id": "a", "label": "A", "location": "", "camera_side_a_id": None, "camera_side_b_id": None, "regions": []}]}, expected_config=original)
        conflict(lambda: crossings.save(original, expected_config=original))
        default_policy = retention.get()
        policy = {"schema_version":1,"policies":[{"source_id":"quiet","occupancy_max_records":100,"flow_max_records":100,"max_age_seconds":60}]}
        records = [{"source_id":"quiet","recorded_at_ms":100000+i} for i in range(150)] + [{"source_id":"busy","recorded_at_ms":1},{"recorded_at_ms":1}]
        assert retention.retain(records,"occupancy",now_ms=110000) == records
        retention.save(policy,default_policy)
        kept = retention.retain(records,"occupancy",now_ms=110000)
        assert len(kept) == 102 and kept[-2:] == records[-2:]
        expired = retention.retain(records,"occupancy",now_ms=200000)
        assert expired == records[-2:]
        conflict(lambda:retention.save(default_policy,default_policy))
        from time import time
        now = int(time()*1000)
        history = TrafficHistoryService(history_path=root / "occupancy.jsonl", max_samples=500, retention=retention)
        flow = TrafficFlowService(flow_path=root / "flow.jsonl", max_events=500, retention=retention)
        for index in range(150):
            history.record_state({"evaluated_frame_number":index+1,"source_timestamp_ms":now-index,"evaluated_at_ms":now-index,
                                  "traffic_observation":{"available":True,"source_id":"quiet","intersection_id":"a","provenance":"simulation"}},force=True)
        flow.record_events([{"event_id":str(index),"timestamp_ms":now-index,"source_id":"quiet","event_type":"line_crossing","class_name":"car"} for index in range(150)])
        assert history.apply_retention()["stored_samples"] == 100
        assert flow.apply_retention()["stored_events"] == 100
        assert len(flow._known_event_ids) == 100
        reopened_flow = TrafficFlowService(flow_path=root / "flow.jsonl", max_events=500, retention=retention)
        assert reopened_flow.record_events([{"event_id": "149", "timestamp_ms": now}]) == 0
        flow.status()
        assert flow._known_event_ids == {str(row["event_id"]) for row in flow._read_all(full=True)}
        flow.record_events([{"event_id": "extra", "timestamp_ms": now, "source_id": "quiet"}])
        before_flow = (root / "flow.jsonl").read_bytes()
        before_ids = set(flow._known_event_ids)
        with patch("app.services.traffic_flow.write_json_atomic", side_effect=OSError("fixture")):
            try:
                flow.apply_retention()
            except AppError:
                assert (root / "flow.jsonl").read_bytes() == before_flow
                assert flow._known_event_ids == before_ids
            else:
                raise AssertionError("Compaction failure was not reported")
        # Defaults preserve existing controller events; explicit limits are needed.
        assert retention.get()["controller_max_events"] is None
        limited = {**retention.get(), "controller_max_events": 2000}
        retention.save(limited, retention.get())
        event_file = root / "bounded-events.jsonl"
        event_file.write_text("".join(json.dumps({"event_id": str(i), "details": {}, "timestamp_ms": i})+"\n" for i in range(2100)))
        bounded_rules = SignalRulesService(config_path=root / "bounded-rules.json", history_path=event_file, respect_environment=False, retention=retention)
        bounded_rules.compact_history(2000)
        assert len(event_file.read_text().splitlines()) == 2000
        assert bounded_rules.history(2000)["capacity"] == 2000
        # Software retirement censors an ongoing visit without inventing an exit.
        from app.services.object_tracking import ObjectTrackingService
        tracker = ObjectTrackingService(flow_service=flow, clock_ms=lambda: now)
        region = {"id": "wait", "type": "pedestrian_waiting", "polygon": [[0,0],[200,0],[200,200],[0,200]]}
        tracker.update({"source_id":"quiet","source_frame_number":1,"timestamp_ms":now,"image_width":1280,"image_height":720,
            "detections":[{"id":"p","class_id":0,"class_name":"person","box_xyxy":[40,40,60,60]}]},[region])
        tracker.reset_active("fixture_source_retired")
        retired = flow.query(zones=[region], minutes=0)["events"]
        assert any(event.get("censor_reason")=="fixture_source_retired" and event["event_type"]=="region_censor" for event in retired)
        assert not any(event["event_type"]=="region_exit" for event in retired)
        # Earlier quiet-source events survive a later global query cap.
        rules.record_inspection_event("source_event", {"source_id": "quiet", "physical_confirmation": None})
        for _ in range(5):
            rules.record_inspection_event("source_event", {"source_id": "busy"})
        assert rules.history(2, source_id="quiet")["events"][0]["details"]["source_id"] == "quiet"
        assert len(rules.history(2, source_id="busy")["events"]) == 2
        assert rules.history(2, source_id="missing")["events"] == []
        # Lifecycle facts remain bounded and do not claim physical output.
        coordinator = CrosswalkSignalService(crosswalks=crossings, shared_rules=rules, history_root=root / "local")
        for index in range(300):
            coordinator._inspection_event_locked("requested", "a", {"request_id": str(index), "source_crosswalk_id": "b"}, "synthetic fixture")
        assert len(coordinator._inspection_events) == 256
        assert all(event["physical_confirmation"] is None for event in coordinator._inspection_events)
        request = {"request_id": "withdraw", "source_crosswalk_id": "b", "expires_at": 0}
        coordinator._priority_requests["a"] = request
        coordinator._withdraw_invalid_priority_locked(1, set())
        assert "a" not in coordinator._priority_requests
        assert coordinator._inspection_events[-1]["state"] == "withdrawn"
        assert coordinator._inspection_events[-1]["request_id"] == "withdraw"
        coordinator.status(simulation_enabled=True)
        coordinator._inspection_event_locked("accepted","a",{"request_id":"persisted","source_crosswalk_id":"b"},"virtual fixture")
        archived = coordinator.history("a")["events"]
        assert archived[-1]["event_type"] == "emergency_lifecycle"
        assert archived[-1]["details"]["request_id"] == "persisted"
        reopened = CrosswalkSignalService(crosswalks=crossings,shared_rules=rules,history_root=root / "local")
        assert reopened.history("a")["events"][-1]["details"]["request_id"] == "persisted"
        assert not reopened._controllers
        # Bind configured profiles only to the existing virtual crossing owner.
        binding_config = network.get()
        binding_config["intersections"][0]["crosswalk_edges"]["north"] = "a"
        binding_config["intersections"][0]["signal_profile"] = "Accessibility"
        bound = CrosswalkSignalService(crosswalks=crossings, shared_rules=rules,
            history_root=root / "bound", junction_configuration=lambda: binding_config)
        shared_before = rules.get_config()
        response = bound.status(simulation_enabled=True)
        assert response["crosswalks"]["a"]["signal"]["active_profile"] == "Accessibility"
        assert response["crosswalks"]["a"]["profile_binding"]["signal_profile"] == "Accessibility"
        assert rules.get_config() == shared_before
        binding_config["intersections"][0]["signal_profile"] = "does-not-exist"
        response = bound.status(simulation_enabled=True)
        assert response["crosswalks"]["a"]["status"] == "unavailable"
        assert response["crosswalks"]["a"]["signal"] is None
        assert response["crosswalks"]["a"]["coordination_status"] == "unavailable"
        assert response["hardware_actuation_enabled"] is False
        binding_config["intersections"][0]["signal_profile"] = "Accessibility"
        assert bound.status(simulation_enabled=True)["crosswalks"]["a"]["signal"] is not None
        binding_config["intersections"][0]["enabled"] = False
        assert bound.status(simulation_enabled=True)["crosswalks"]["a"]["signal"] is None
        binding_config.clear()
        unavailable = bound.status(simulation_enabled=True)
        assert all(item["signal"] is None for item in unavailable["crosswalks"].values())
        assert unavailable["hardware_actuation_enabled"] is False
        # Schematic geometry round trip has no calibration or control authority.
        config = network.get()
        geometry = {"length": 18, "width": 5.8, "lanes": 2, "rotation_deg": 0,
                    "lane_directions": ["forward", "reverse"], "sensors": [{"x": 4, "z": -4, "height": 2, "heading_deg": 90}]}
        config["intersections"][0]["geometry"] = geometry
        result = network.save(config)
        assert result["intersections"][0]["geometry"] == geometry
        invalid = json.loads(json.dumps(config))
        invalid["intersections"][0]["geometry"]["lane_directions"] = ["forward"]
        try:
            network.save(invalid)
        except AppError as error:
            assert error.status_code == 422
        else:
            raise AssertionError("Mismatched lane directions accepted")
    print("[PASS] recovery, stale conflicts, scoped history, coordinator facts and schematic geometry")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

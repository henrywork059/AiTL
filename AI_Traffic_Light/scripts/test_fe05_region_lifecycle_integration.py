"""FE05 lifecycle integration and source-scoped retention/read regressions."""
from pathlib import Path
from tempfile import TemporaryDirectory

from test_object_tracking_flow import ZONES, det, frame
from test_traffic_history_service import state
from app.services.object_tracking import ObjectTrackingService
from app.services.observation_identity import ObservationIdentity
from app.services.traffic_flow import TrafficFlowService
from app.services.traffic_history import TrafficHistoryService


def main():
    with TemporaryDirectory() as directory:
        path = Path(directory)
        flow = TrafficFlowService(flow_path=path / "events.jsonl", max_events=1000)
        now = [0]
        tracker = ObjectTrackingService(flow_service=flow, clock_ms=lambda: now[0],
            intersection_resolver=lambda source: {"intersection_id": "j-" + source, "source_mapping_matched": True})

        def submit(n, x, source="cam-a", zones=ZONES):
            now[0] = n * 100
            data = frame(n, now[0], [] if x is None else [det("car", "car", x, 400)])
            data["source_id"] = source
            obs = ObservationIdentity(source, n, now[0], 1280, 720, "esp32_stream", 1, 1, 0)
            return tracker.update(data, zones, observation=obs)

        for n, x in enumerate([350, 450, 550, 650, 550, None, None, 550, 650, 550, 450, 350], 1):
            submit(n, x)
        query = flow.query(zones=ZONES, minutes=0, source_id="cam-a", region_id="vehicle_region")
        records = query["events"]
        exits = [e for e in records if e["event_type"] == "region_exit"]
        assert [e["visit_quality"] for e in exits] == ["observed_entry_exit", "tracking_gap", "observed_entry_exit"], exits
        assert [e["qualified_dwell_ms"] for e in exits] == [200, None, 200]
        assert len({e["visit_id"] for e in exits}) == 3
        censors = [e for e in records if e["event_type"] == "region_censor"]
        assert len(censors) == 1 and censors[0]["visit_id"] == exits[1]["visit_id"]
        assert censors[0]["source_id"] == "cam-a" and censors[0]["last_observed_frame_number"] == 5
        assert query["summary"]["visit_lifecycle"]["qualified_region_visits"] == 2
        submit(13, 450, "cam-b")
        submit(14, 550, "cam-b")
        submit(15, 650, "cam-b")
        b = flow.query(zones=ZONES, minutes=0, source_id="cam-b", region_id="vehicle_region")
        assert b["summary"]["visit_lifecycle"]["qualified_region_visits"] == 0
        assert b["summary"]["visit_lifecycle"]["censored_exit_records"] == 1
        submit(16, 550, "cam-b")
        submit(17, 550, "cam-b", zones=[z for z in ZONES if z["id"] != "vehicle_region"])
        removed = flow.query(zones=ZONES, minutes=0, source_id="cam-b", region_id="vehicle_region")
        removal = [e for e in removed["events"] if e.get("censor_reason") == "region_removed_or_retyped"]
        assert len(removal) == 1 and removal[0]["visit_quality"] == "right_censored", removal
        assert removal[0]["source_id"] == "cam-b" and removal[0]["last_observed_frame_number"] == 16
        assert "qualified_dwell_ms" not in removal[0] or removal[0]["qualified_dwell_ms"] is None
        assert removed["summary"]["visit_lifecycle"]["qualified_region_visits"] == 0
        assert removed["summary"]["visit_lifecycle"]["unresolved_retained_entries"] == 0
        a = flow.query(zones=ZONES, minutes=0, source_id="cam-a", limit=1)
        assert len(a["events"]) == 1 and a["events"][0]["source_id"] == "cam-a"
        assert a["source_scope"]["matched_before_limit"] > 1
        assert "cam-b" not in flow.export_csv(zones=ZONES, minutes=0, source_id="cam-a")
        assert not flow.query(zones=ZONES, minutes=0, source_id="missing")["events"]

        # Occupancy source scope is applied before the return cap, without modifying storage.
        history = TrafficHistoryService(history_path=path / "history.jsonl", max_samples=100)
        for n, source in enumerate(["cam-a", "cam-a", "cam-b"], 1):
            sample = state(timestamp=n * 1000, frame=n, pedestrians=0, vehicles=n,
                           left_pedestrians=0, left_vehicles=n, phase="vehicle_green")
            sample["traffic_observation"] = {"available": True, "source_id": source}
            assert history.record_state(sample, force=True)
        scoped = history.query(zones=ZONES, minutes=0, limit=1, source_id="cam-a")
        assert scoped["source_scope"] == {"source_id": "cam-a", "retained_count": 2,
            "matched_before_limit": 2, "returned_count": 1, "retention_policy": "global_record_count"}
        assert scoped["points"][0]["source_id"] == "cam-a" and scoped["points"][0]["vehicles"] == 2
        assert history.status()["stored_samples"] == 3
        assert len(history.export_csv(zones=ZONES, minutes=0, source_id="cam-a").splitlines()) == 3
        assert not history.query(zones=ZONES, minutes=0, source_id="missing")["points"]
        # Exercise the actual route with an isolated archive and no application startup.
        from unittest.mock import patch
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from app.routes import traffic
        from app.services.controller_telemetry import ControllerTelemetry

        old_session = ControllerTelemetry(1000, 10, archive_path=path / "archive.sqlite3")
        old_session.record(timestamp_ms=1000, monotonic_ms=100)
        current_session = ControllerTelemetry(500, 10, archive_path=path / "archive.sqlite3")
        current_session.record(timestamp_ms=2000, monotonic_ms=10)
        api = FastAPI()
        api.include_router(traffic.router, prefix="/api/traffic")

        @api.middleware("http")
        async def request_id(request, call_next):
            request.state.request_id = "fe05-regression"
            return await call_next(request)

        with patch.object(traffic, "controller_telemetry", current_session), TestClient(api) as client:
            endpoint = "/api/traffic/controller-telemetry"
            response = client.get(endpoint)
            assert response.status_code == 200
            current = response.json()["data"]
            assert current["session"] == current_session.session and current["samples"][0]["monotonic_ms"] == 10
            response = client.get(endpoint, params={"session": old_session.session, "limit": 1})
            assert response.status_code == 200
            archived = response.json()["data"]
            assert archived["session"] == old_session.session and archived["interval_ms"] == 1000
            assert archived["samples"][0]["monotonic_ms"] == 100 and archived["persistent"] is True
            missing = client.get(endpoint, params={"session": "0" * 32}).json()["data"]
            assert missing["samples"] == [] and missing["interval_ms"] is None
            assert client.get(endpoint, params={"session": "../bad"}).status_code == 422
    print("[PASS] actual tracker lifecycle, scoped retention and archive HTTP session contract")


if __name__ == "__main__":
    main()

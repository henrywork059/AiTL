"""Synthetic deterministic OT03–OT07 runtime evidence, not physical qualification."""
from dataclasses import replace
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/pc-studio/backend"))
from app.services.experimental_tracker import TrackObservation
from app.services.experimental_tracking import ExperimentalTrackingService
from app.services.observation_identity import ObservationIdentity
from app.services.tracking_motion_analytics import CalibrationCatalog, MotionAnalytics


def configuration(source="a", junction="junction-a"):
    return {"source_id": source, "width": 1000, "height": 1000, "provenance": "esp32_stream",
        "session_generation": 1, "source_epoch": 1, "mode_generation": 1,
        "version": "synthetic-v1", "valid_until_ms": 100000,
        "image_points": [[0, 0], [1000, 0], [1000, 1000], [0, 1000]],
        "ground_points_m": [[0, 0], [100, 0], [100, 100], [0, 100]],
        "max_reprojection_error_m": .00001, "max_reprojection_error_px": .00001,
        "reference_uncertainty_m": .001, "intersection_id": junction, "coordinate_frame": "synthetic-ground",
        "motion": {"position_uncertainty_m": .001, "clock_uncertainty_ms": 0,
            "max_interval_ms": 1000, "max_speed_mps": 50, "prediction_horizon_ms": 1000,
            "stopped_speed_mps": .1, "association_distance_m": .5, "association_max_skew_ms": 100,
            "conflict_distance_m": 1, "conflict_screen_m": 20, "conflict_max_uncertainty_m": .5},
        "roles": [{"id": "queue", "role": "queue", "polygon_m": [[1, 1], [99, 1], [99, 99], [1, 99]], "complete_visibility": True},
                  {"id": "crossing", "role": "crossing", "polygon_m": [[1, 1], [99, 1], [99, 99], [1, 99]], "complete_visibility": True}]}


def observation(source, frame, stamp):
    return ObservationIdentity(source, frame, stamp, 1000, 1000, "esp32_stream", 1, 1, 1)


def track(obs, x=50, y=50, name="car:1", label="car", state="observed"):
    return TrackObservation(name, state, (x*10-5, y*10-10, x*10+5, y*10), label, obs.received_at_ms, obs)


def main():
    now, current = [10000], [True]
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "calibration.json"

        def catalog(entries):
            path.write_text(json.dumps({"schema_version": 1, "calibrations": entries}), encoding="utf-8")
            return CalibrationCatalog(path)

        def analytics(entries):
            return MotionAnalytics(catalog(entries), lambda _: current[0], lambda: now[0], 5000)

        def update(owner, source, frame, stamp, positions, junction="junction-a"):
            now[0] = max(now[0], stamp)
            obs = observation(source, frame, stamp)
            owner.update(obs, [track(obs, **position) for position in positions], junction)
            return owner.result(source)

        queue_config = configuration()
        queue_config["roles"][0]["polygon_m"] = [[40, 40], [52, 40], [52, 60], [40, 60]]
        owner = analytics([queue_config])
        first = update(owner, "a", 1, 10000, [{}])
        assert first["tracks"][0]["speed_kmh"] is None
        stopped = update(owner, "a", 2, 10500, [{}])
        assert stopped["queue"]["count"] == 1 and stopped["tracks"][0]["behavior"] == "queued"
        waiting = update(owner, "a", 3, 11000, [{}])
        assert waiting["tracks"][0]["waiting_seconds"] == .5
        assert waiting["tracks"][0]["dwell_complete"] is False
        moving = update(owner, "a", 4, 11500, [{"x": 51}])
        assert abs(moving["tracks"][0]["speed_kmh"]-7.2) < 1e-6
        assert moving["queue"]["discharge_count"] == 0
        assert moving["queue"]["length_m"] is None
        prediction = moving["tracks"][0]["prediction_px"]
        assert prediction["state"] == "predicted" and not prediction["observed_evidence"]
        assert abs(prediction["points"][-1][0]-530) < 1e-6
        now[0] = prediction["expires_at_ms"]
        assert owner.result("a")["tracks"][0]["prediction_px"] is None
        departure = update(owner, "a", 5, 12500, [{"x": 53}])
        assert departure["queue"]["discharge_count"] == 1
        missing = update(owner, "a", 6, 13000, [{"state": "predicted"}])
        assert missing["tracks"] == [] and missing["queue"]["count"] == 0
        assert missing["queue"]["state"] == "partial" and missing["queue"]["count_is_lower_bound"]
        reacquired = update(owner, "a", 7, 13500, [{}])
        assert reacquired["tracks"][0]["speed_kmh"] is None
        assert len(reacquired["tracks"][0]["trail_px"]) == 1
        for frame in range(8, 40):
            update(owner, "a", frame, 13500+(frame-7)*100, [{}])
        assert len(owner.result("a")["tracks"][0]["trail_px"]) == 16
        assert owner.sources["a"]["history"]["car:1"]["previous"] is None

        # Geometry valid but motion uncertainty/roles absent must abstain.
        no_motion = configuration()
        no_motion["motion"] = None
        owner = analytics([no_motion])
        update(owner, "a", 1, 20000, [{}])
        absent = update(owner, "a", 2, 20500, [{"x": 51}])
        assert absent["tracks"][0]["speed_kmh"] is None
        assert absent["tracks"][0]["position_m"] is not None
        assert absent["queue"]["state"] == "unavailable"
        no_roles = configuration()
        no_roles["roles"] = []
        owner = analytics([no_roles])
        update(owner, "a", 1, 21000, [{}])
        absent = update(owner, "a", 2, 21500, [{"x": 51}])
        assert absent["tracks"][0]["behavior"] == "unknown" and absent["tracks"][0]["speed_kmh"] is not None
        assert absent["conflicts"]["state"] == "unavailable"
        no_reference_error = configuration()
        no_reference_error["reference_uncertainty_m"] = None
        owner = analytics([no_reference_error])
        update(owner, "a", 1, 21600, [{}])
        unqualified = update(owner, "a", 2, 21700, [{"x": 50.1}])
        assert unqualified["tracks"][0]["speed_kmh"] is None
        assert unqualified["tracks"][0]["prediction_px"] is None
        partial = configuration()
        partial["roles"][0]["complete_visibility"] = False
        owner = analytics([partial])
        update(owner, "a", 1, 21800, [{}])
        assert update(owner, "a", 2, 21900, [{}])["queue"]["count_is_lower_bound"]

        # Predicted proximity and interpolated observed path overlap are distinct.
        owner = analytics([configuration()])
        update(owner, "a", 1, 22000, [{"x": 47}, {"x": 50, "y": 47, "name": "person:1", "label": "person"}])
        conflict = update(owner, "a", 2, 22500, [{"x": 48}, {"x": 50, "y": 48, "name": "person:1", "label": "person"}])
        assert len(conflict["conflicts"]["advisories"]) == 1
        advisory = conflict["conflicts"]["advisories"][0]
        assert abs(advisory["closest_approach_seconds"]-1) < 1e-6 and 0 < advisory["ttc_seconds"] < 1
        assert advisory["pet_seconds"] is None and not advisory["observed_event"]
        update(owner, "a", 3, 23000, [{"x": 49}, {"x": 50, "y": 49, "name": "person:1", "label": "person"}])
        overlap = update(owner, "a", 4, 24000, [{"x": 51}, {"x": 50, "y": 51, "name": "person:1", "label": "person"}])
        pets = [item for item in overlap["conflicts"]["advisories"] if item["kind"] == "observed_path_overlap"]
        assert len(pets) == 1 and abs(pets[0]["pet_seconds"]) < 1e-7
        assert not pets[0]["observed_event"]
        assert owner.result("a")["queue"]["count"] == 0
        # Diverging observed paths do not generate TTC advisories.
        owner = analytics([configuration()])
        update(owner, "a", 1, 24100, [{"x": 40}, {"x": 60, "name": "car:2"}])
        clear = update(owner, "a", 2, 24600, [{"x": 39}, {"x": 61, "name": "car:2"}])
        assert clear["conflicts"]["advisories"] == []

        owner = analytics([configuration(), configuration("b"), configuration("c", "junction-other")])
        for source in ("a", "b", "c"):
            update(owner, source, 1, 25000, [{}], "junction-other" if source == "c" else "junction-a")
            update(owner, source, 2, 25500, [{"x": 51}], "junction-other" if source == "c" else "junction-a")
        associations = owner.result("a")["associations"]
        assert len(associations["pairs"]) == 1 and associations["pairs"][0]["other_source_id"] == "b"
        assert owner.result("c")["associations"]["pairs"] == []
        # Two equally plausible same-class candidates cause abstention.
        update(owner, "b", 3, 26000, [{"x": 52}, {"x": 52.1, "name": "car:2"}])
        update(owner, "b", 4, 26500, [{"x": 53}, {"x": 53.1, "name": "car:2"}])
        update(owner, "a", 3, 26500, [{"x": 53}])
        assert owner.result("a")["associations"]["pairs"] == []
        update(owner, "a", 4, 27000, [{"x": 54}])
        assert owner.result("a")["associations"]["pairs"] == []  # clock skew
        # Explicit retirement expires all geometry, even before wall-clock expiry.
        owner.retire_calibration("a")
        assert update(owner, "a", 5, 27500, [{"x": 55}])["reason"] == "calibration_retired"
        current[0] = False
        assert owner.result("a")["state"] == "unavailable" and "a" not in owner.sources
        current[0] = True

        bad_clock = configuration()
        bad_clock["motion"]["clock_uncertainty_ms"] = 300
        owner = analytics([bad_clock])
        update(owner, "a", 1, 28000, [{}])
        skewed = update(owner, "a", 2, 28500, [{"x": 51}])
        assert skewed["tracks"][0]["speed_kmh"] is None
        assert skewed["tracks"][0]["prediction_px"] is None
        outside = update(owner, "a", 3, 29000, [{"x": 101}])
        assert outside["tracks"][0]["position_m"] is None
        now[0] = 35000
        assert owner.result("a")["state"] == "unavailable"
        # Do not extrapolate a predicted uncertainty envelope beyond support.
        owner = analytics([configuration()])
        update(owner, "a", 1, 35100, [{"x": 98}])
        boundary = update(owner, "a", 2, 35600, [{"x": 99}])
        assert boundary["tracks"][0]["prediction_px"] is None

        # Strict configuration/read-only snapshot and explicit retirement.
        invalid = configuration()
        invalid["motion"]["position_uncertainty_m"] = float("nan")
        assert catalog([invalid]).reason == "invalid_calibration_configuration"
        invalid = configuration()
        invalid["roles"][0]["polygon_m"] = [[0, 0], [2, 2], [0, 2], [2, 0]]
        assert catalog([invalid]).reason == "invalid_calibration_configuration"
        invalid = configuration()
        invalid["session_generation"] = 2
        owner = analytics([invalid])
        mismatch = update(owner, "a", 1, 36000, [{}])
        assert mismatch["state"] == "unavailable" and mismatch["tracks"][0]["speed_kmh"] is None
        assert len(mismatch["tracks"][0]["trail_px"]) == 1
        invalid = configuration()
        invalid["valid_until_ms"] = 36000
        owner = analytics([invalid])
        assert update(owner, "a", 1, 36500, [{}])["state"] == "unavailable"
        path.write_bytes(b"x"*262145)
        assert CalibrationCatalog(path).reason == "invalid_calibration_configuration"

        # Actual service drain/result integration, with a deterministic engine.
        catalog([configuration()])
        class Engine:
            def update(self, detections):
                return [(index, str(index)) for index in range(len(detections))]
        registry = SimpleNamespace(observation_is_current=lambda *args: current[0])
        service = ExperimentalTrackingService(registry, enabled=True, clock_ms=lambda: now[0],
            engine_factory=Engine, intersection_resolver=lambda _: {"intersection_id": "junction-a", "source_mapping_matched": True},
            calibration_path=path)
        model = ("synthetic-model", 1)
        for number, stamp, x in ((1, 37000, 50), (2, 37500, 51)):
            now[0] = stamp
            obs = observation("a", number, stamp)
            frame = SimpleNamespace(observation=obs, source_id="a", frame_number=number,
                received_at_ms=stamp, width=1000, height=1000, evaluation_only=False)
            service.prepare([(frame, "token")], model)
            assert service.submit(frame, "token", {"source_id": "a", "source_frame_number": number,
                "timestamp_ms": stamp, "image_width": 1000, "image_height": 1000,
                "detections": [{"class_name": "car", "box_xyxy": track(obs, x=x).box, "confidence": .9}]}, model)
            service.drain()
        result = service.result("a")
        assert result["state"] == "current" and abs(result["analytics"]["tracks"][0]["speed_kmh"]-7.2) < 1e-6
        assert not result["authoritative"] and not result["physical_output_allowed"]
        service.prepare([], model)
        assert service.result("a")["state"] == "unavailable" and not service._analytics.sources
        service.clear()
        disabled = ExperimentalTrackingService(registry, enabled=False, calibration_path=path)
        assert disabled.result("a")["state"] == "disabled" and not disabled._analytics.catalog.entries
    print("PASS synthetic tracking calibration/motion/roles/trajectory/association/conflict runtime")


if __name__ == "__main__":
    main()

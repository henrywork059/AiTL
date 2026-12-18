from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "apps" / "pc-studio" / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

from app.core.error_codes import ErrorCode  # noqa: E402
from app.core.exceptions import AppError  # noqa: E402
from app.services.decision_context import build_decision_context  # noqa: E402
from app.services.intersection_network import IntersectionNetworkService  # noqa: E402


def expect_invalid(service: IntersectionNetworkService, config: dict) -> None:
    try:
        service.save(config)
    except AppError as exc:
        assert exc.code == ErrorCode.TRAFFIC_NETWORK_INVALID
    else:
        raise AssertionError("Invalid intersection network configuration should be rejected.")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="aitl_network_test_") as temporary:
        path = Path(temporary) / "intersections.json"
        service = IntersectionNetworkService(config_path=path)

        defaults = service.get()
        assert defaults["schema_version"] == 1
        assert defaults["active_intersection_id"] == "intersection_main"
        assert defaults["intersections"][0]["primary_source_id"] == "simulation_camera"
        assert defaults["intersections"][0]["position"] == {"x": 50.0, "y": 50.0}
        assert defaults["intersections"][0]["crosswalk_edges"] == {
            "north": None, "east": None, "south": None, "west": None,
        }
        resolved = service.resolve_source("unknown_camera")
        assert resolved["intersection_id"] == "intersection_main"
        assert resolved["source_mapping_matched"] is False

        config = {
            "schema_version": 1,
            "active_intersection_id": "intersection_a",
            "intersections": [
                {
                    "id": "intersection_a",
                    "label": "Intersection A",
                    "enabled": True,
                    "source_ids": ["camera_a"],
                    "primary_source_id": "camera_a",
                    "zone_ids": ["a_queue"],
                    "signal_profile": "Normal",
                    "position": {"x": 20, "y": 45},
                    "crosswalk_edges": {"north": "crosswalk_school", "east": None, "south": None, "west": None},
                },
                {
                    "id": "intersection_b",
                    "label": "Intersection B",
                    "enabled": True,
                    "source_ids": ["camera_b", "1camera_b"],
                    "primary_source_id": "camera_b",
                    "zone_ids": ["b_queue"],
                    "signal_profile": "Vehicle Priority",
                    "position": {"x": 55, "y": 45},
                },
                {
                    "id": "intersection_c",
                    "label": "Intersection C",
                    "enabled": False,
                    "source_ids": [],
                    "primary_source_id": None,
                    "zone_ids": [],
                    "signal_profile": "Normal",
                    "position": {"x": 82, "y": 62},
                },
            ],
            "links": [
                {
                    "id": "a_to_b",
                    "enabled": True,
                    "source_intersection_id": "intersection_a",
                    "destination_intersection_id": "intersection_b",
                    "source_approach": "eastbound",
                    "destination_approach": "westbound",
                    "travel_time_seconds": 12.5,
                },
                {
                    "id": "b_to_c",
                    "enabled": True,
                    "source_intersection_id": "intersection_b",
                    "destination_intersection_id": "intersection_c",
                    "source_approach": "southbound",
                    "destination_approach": "northbound",
                    "travel_time_seconds": 18,
                },
            ],
        }
        saved = service.save(config)
        assert path.is_file()
        assert saved == service.get()
        newer = deepcopy(saved)
        newer["intersections"][0]["label"] = "Concurrent edit"
        service.save(newer, expected_config=saved)
        try:
            service.save(saved, expected_config=saved)
        except AppError as exc:
            assert exc.status_code == 409
        else:
            raise AssertionError("Stale draft overwrote applied configuration")
        assert service.get() == newer
        assert service.save(saved, expected_config=newer) == saved
        assert saved["intersections"][1]["source_ids"] == ["camera_b", "1camera_b"]
        assert saved["intersections"][1]["primary_source_id"] == "camera_b"
        assert saved["intersections"][1]["position"] == {"x": 55.0, "y": 45.0}
        assert saved["intersections"][0]["crosswalk_edges"]["north"] == "crosswalk_school"
        assert saved["intersections"][1]["crosswalk_edges"] == {
            "north": None, "east": None, "south": None, "west": None,
        }
        assert service.resolve_source("camera_b")["intersection_id"] == "intersection_b"
        assert service.resolve_source("1camera_b")["intersection_id"] == "intersection_b"
        context_b = service.context("intersection_b")
        assert context_b["neighbor_count"] == 2
        assert {item["neighbor_intersection_id"] for item in context_b["neighbors"]} == {
            "intersection_a",
            "intersection_c",
        }
        assert context_b["cooperative_control_active"] is False

        geometry_config = deepcopy(config)
        geometry_config["intersections"][0]["geometry"] = {"length": 24, "width": 8, "lanes": 3, "rotation_deg": 90}
        assert service.save(geometry_config)["intersections"][0]["geometry"] == geometry_config["intersections"][0]["geometry"]
        assert IntersectionNetworkService(config_path=path).get()["intersections"][0]["geometry"]["lanes"] == 3
        geometry_config["intersections"][0]["geometry"]["shape"] = "four_arm"
        assert service.save(geometry_config)["intersections"][0]["geometry"]["shape"] == "four_arm"
        # Direction and device concepts belong to the same persisted draft;
        # saving them must not turn schematic geometry into calibration.
        geometry = geometry_config["intersections"][0]["geometry"]
        geometry["lane_directions"] = ["forward", "reverse", "unknown"]
        geometry["sensors"] = [
            {"x": 4.7, "z": -3.8, "height": 1.28, "heading_deg": 90},
            {"x": -7, "z": 5, "height": 3, "heading_deg": 270},
        ]
        assert service.save(geometry_config)["intersections"][0]["geometry"] == geometry
        assert IntersectionNetworkService(config_path=path).get()["intersections"][0]["geometry"] == geometry
        bad_directions = deepcopy(geometry_config)
        bad_directions["intersections"][0]["geometry"]["lane_directions"] = ["forward"]
        expect_invalid(service, bad_directions)
        bad_sensor = deepcopy(geometry_config)
        bad_sensor["intersections"][0]["geometry"]["sensors"][0]["heading_deg"] = 360
        expect_invalid(service, bad_sensor)
        too_many_sensors = deepcopy(geometry_config)
        too_many_sensors["intersections"][0]["geometry"]["sensors"] *= 3
        expect_invalid(service, too_many_sensors)
        bad_shape = deepcopy(geometry_config)
        bad_shape["intersections"][0]["geometry"]["shape"] = "unknown"
        expect_invalid(service, bad_shape)
        invalid_geometry = deepcopy(geometry_config)
        invalid_geometry["intersections"][0]["geometry"]["lanes"] = 2.5
        expect_invalid(service, invalid_geometry)
        assert "geometry" not in service.save(config)["intersections"][0]

        reloaded = IntersectionNetworkService(config_path=path)
        assert reloaded.get() == saved

        # Explicit null is a real user choice in V0311 and must not silently
        # normalize back to the first assigned source.
        no_primary = deepcopy(config)
        no_primary["intersections"][1]["primary_source_id"] = None
        no_primary_saved = service.save(no_primary)
        assert no_primary_saved["intersections"][1]["source_ids"] == ["camera_b", "1camera_b"]
        assert no_primary_saved["intersections"][1]["primary_source_id"] is None
        assert IntersectionNetworkService(config_path=path).get()["intersections"][1]["primary_source_id"] is None
        service.save(saved)

        # Schema 1 remains backward compatible: V0311 fills deterministic layout
        # and primary-source metadata for older intersection records that omit
        # the new fields. This is intentionally distinct from explicit null.
        legacy = deepcopy(config)
        for item in legacy["intersections"]:
            item.pop("position", None)
            item.pop("primary_source_id", None)
            item.pop("crosswalk_edges", None)
        migrated = service.save(legacy)
        assert migrated["intersections"][0]["primary_source_id"] == "camera_a"
        assert migrated["intersections"][1]["primary_source_id"] == "camera_b"
        assert migrated["intersections"][2]["primary_source_id"] is None
        assert all(all(value is None for value in item["crosswalk_edges"].values()) for item in migrated["intersections"])
        assert len({(item["position"]["x"], item["position"]["y"]) for item in migrated["intersections"]}) > 1
        service.save(saved)

        # Side mappings are metadata, but each crosswalk has one unique edge owner.
        # Unknown/deleted crosswalk IDs deliberately remain persisted for UI warnings.
        mapped = deepcopy(config)
        mapped["intersections"][1]["crosswalk_edges"] = {"west": "crosswalk_annex"}
        assert service.save(mapped)["intersections"][1]["crosswalk_edges"]["west"] == "crosswalk_annex"
        reloaded_mapping = IntersectionNetworkService(config_path=path).get()
        assert reloaded_mapping["intersections"][0]["crosswalk_edges"]["north"] == "crosswalk_school"
        assert reloaded_mapping["intersections"][1]["crosswalk_edges"]["west"] == "crosswalk_annex"
        service.save(config)

        duplicate_crosswalk = deepcopy(config)
        duplicate_crosswalk["intersections"][1]["crosswalk_edges"] = {"south": "crosswalk_school"}
        expect_invalid(service, duplicate_crosswalk)
        duplicate_edge = deepcopy(config)
        duplicate_edge["intersections"][0]["crosswalk_edges"]["east"] = "crosswalk_school"
        expect_invalid(service, duplicate_edge)
        bad_edge = deepcopy(config)
        bad_edge["intersections"][0]["crosswalk_edges"]["northeast"] = "crosswalk_other"
        expect_invalid(service, bad_edge)
        bad_crosswalk = deepcopy(config)
        bad_crosswalk["intersections"][0]["crosswalk_edges"]["south"] = "bad crosswalk"
        expect_invalid(service, bad_crosswalk)
        assert service.get()["intersections"][0]["crosswalk_edges"]["north"] == "crosswalk_school"

        duplicate_source = deepcopy(config)
        duplicate_source["intersections"][2]["source_ids"] = ["camera_a"]
        duplicate_source["intersections"][2]["primary_source_id"] = "camera_a"
        expect_invalid(service, duplicate_source)

        bad_primary = deepcopy(config)
        bad_primary["intersections"][1]["primary_source_id"] = "camera_a"
        expect_invalid(service, bad_primary)

        bad_position = deepcopy(config)
        bad_position["intersections"][0]["position"] = {"x": -1, "y": 50}
        expect_invalid(service, bad_position)

        missing_target = deepcopy(config)
        missing_target["links"][0]["destination_intersection_id"] = "missing"
        expect_invalid(service, missing_target)

        self_link = deepcopy(config)
        self_link["links"][0]["destination_intersection_id"] = "intersection_a"
        expect_invalid(service, self_link)

        resolution = service.resolve_source("camera_a")
        traffic_state = {
            "phase": "vehicle_green",
            "decision": "follow_simulation_signal",
            "recommended_phase": "vehicle_green",
            "recommended_decision": "extend_vehicle_green",
            "pedestrians_waiting": 2,
            "pedestrians_crossing": 0,
            "vehicles_waiting": 5,
            "vehicles_total": 7,
            "evaluated_frame_number": 42,
            "source_timestamp_ms": 123456,
            "signal_policy": {
                "mode": "adaptive",
                "base_duration_seconds": 12.0,
                "effective_duration_seconds": 17.0,
                "seconds_remaining": 9.0,
                "pending_request": "vehicle",
                "winning_scenario_id": "busy_queue",
                "winning_scenario_label": "Busy queue",
                "scenario_status": [
                    {
                        "scenario_id": "busy_queue",
                        "conditions": [
                            {
                                "source": "zone_class_count",
                                "label": "car in a_queue",
                                "operator": "gte",
                                "threshold": 4,
                                "observed": 5,
                                "matched": True,
                                "available": True,
                            }
                        ],
                    }
                ],
                "test_inputs": {},
            },
        }
        decision = build_decision_context(
            traffic_state,
            network_resolution=resolution,
            simulation_enabled=True,
        )
        assert decision["intersection_id"] == "intersection_a"
        assert decision["observation_provenance"] == "simulation"
        assert decision["scenario"]["id"] == "busy_queue"
        assert decision["scenario"]["conditions"][0]["observed"] == 5
        assert decision["neighbor_context"][0]["neighbor_intersection_id"] == "intersection_b"
        # Legacy records do not establish whether emergency priority is active.
        assert decision["emergency_context"]["active"] is None
        explicit_inactive = build_decision_context(
            {**traffic_state, "signal_policy": {**traffic_state["signal_policy"], "emergency_priority_active": False}},
            network_resolution=resolution, simulation_enabled=True,
        )
        assert explicit_inactive["emergency_context"]["active"] is False
        assert decision["cooperative_control_active"] is False
        assert decision["decision_id"].startswith("dec_")
        assert "highest-ranked eligible scenario" in decision["explanation"]

        before = service.get()
        try:
            service.reset(expected_config=service.defaults())
        except AppError as exc:
            assert exc.status_code == 409
        else:
            raise AssertionError("Stale reset was accepted")
        assert service.get() == before
        assert service.reset(expected_config=before) == service.defaults()

    print("intersection network foundation tests passed")


if __name__ == "__main__":
    main()

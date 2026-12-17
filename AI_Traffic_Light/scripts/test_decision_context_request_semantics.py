from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "apps" / "pc-studio" / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.services.decision_context import _active_requested_service, _category, build_decision_context  # noqa: E402


def _network_resolution() -> dict:
    return {
        "intersection_id": "A",
        "intersection_label": "A",
        "source_id": "cam_a",
        "source_mapping_matched": True,
        "network_context": {"neighbors": []},
    }


def main() -> int:
    legacy_signal = {"pending_request": "pedestrian", "winning_scenario_id": None}
    state = {"pedestrians_waiting": 2, "pedestrians_crossing": 0, "vehicles_waiting": 0}
    assert _active_requested_service(legacy_signal) is None
    assert _category(legacy_signal, state) == "pedestrian_observation"

    lifecycle_signal = {
        "pending_request": "pedestrian",
        "service_request": {"active": True, "service": "pedestrian"},
        "winning_scenario_id": None,
    }
    assert _active_requested_service(lifecycle_signal) == "pedestrian"
    assert _category(lifecycle_signal, state) == "pedestrian_service"

    inactive_signal = {
        "pending_request": "vehicle",
        "service_request": {"active": False, "service": "vehicle"},
        "winning_scenario_id": None,
    }
    assert _active_requested_service(inactive_signal) is None

    legacy_context = build_decision_context(
        {**state, "phase": "vehicle_green", "signal_policy": legacy_signal},
        network_resolution=_network_resolution(),
        simulation_enabled=True,
    )
    assert legacy_context["requested_service"] is None
    assert legacy_context["category"] == "pedestrian_observation"

    lifecycle_context = build_decision_context(
        {**state, "phase": "vehicle_green", "signal_policy": lifecycle_signal},
        network_resolution=_network_resolution(),
        simulation_enabled=True,
    )
    assert lifecycle_context["requested_service"] == "pedestrian"
    assert lifecycle_context["category"] == "pedestrian_service"

    scoped_state = {**state, "phase": "vehicle_green", "source_timestamp_ms": 1000, "evaluated_frame_number": 2,
                    "signal_policy": {"data_fresh": True, "phase_min_seconds": 5, "dry_run": False,
                                      "emergency_priority_active": True, "emergency_priority_source": "crossing_a"}}
    scoped = build_decision_context(scoped_state, network_resolution=_network_resolution(), simulation_enabled=True)
    assert scoped["constraints"]["phase_min_seconds"] == 5
    assert scoped["constraints"]["dry_run"] is False
    assert scoped["source_timestamp_ms"] == 1000 and scoped["source_frame_number"] == 2
    assert scoped["emergency_context"]["active"] is True
    other = build_decision_context(scoped_state, network_resolution={**_network_resolution(), "source_id": "cam_b"}, simulation_enabled=True)
    assert other["decision_id"] != scoped["decision_id"]
    assert build_decision_context(scoped_state, network_resolution=_network_resolution(), simulation_enabled=False)["emergency_context"]["active"] is None
    print("Decision-context request semantics, source identity and constraints regression OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

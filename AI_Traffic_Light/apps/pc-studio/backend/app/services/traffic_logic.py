from __future__ import annotations

from time import time
from typing import Any

from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError
from app.core.logging_config import get_logger
from app.services.camera_frames import camera_frame_service
from app.services.crosswalks import crosswalk_service
from app.services.inference import inference_service
from app.services.object_tracking import object_tracking_service
from app.services.runtime_settings import runtime_settings_service
from app.services.signal_rules import signal_rules_service
from app.services.zones import REFERENCE_HEIGHT, REFERENCE_WIDTH, zone_service
from app.services.traffic_observations import unavailable_observation, selected_observation_is_current
from app.services.intersection_network import intersection_network_service

logger = get_logger(__name__)

VALID_PHASES = {
    "vehicle_green",
    "vehicle_yellow",
    "pedestrian_green",
    "pedestrian_flashing",
    "all_red",
}
VEHICLE_CLASSES = {"car", "bus", "truck", "motorcycle", "bicycle"}


def validate_traffic_state(state: dict) -> None:
    phase = state.get("phase")
    if phase not in VALID_PHASES:
        raise AppError(
            ErrorCode.TRAFFIC_STATE_INVALID,
            details={"phase": phase, "valid_phases": sorted(VALID_PHASES)},
        )


def point_in_polygon(point: tuple[float, float], polygon: list[list[int]]) -> bool:
    x, y = point
    inside = False
    count = len(polygon)
    if count < 3:
        return False
    previous_x, previous_y = polygon[-1]
    for current_x, current_y in polygon:
        if (current_y > y) != (previous_y > y):
            denominator = previous_y - current_y
            if denominator != 0:
                intersection_x = (previous_x - current_x) * (y - current_y) / denominator + current_x
                if x < intersection_x:
                    inside = not inside
        previous_x, previous_y = current_x, current_y
    return inside


def _scaled_center(detection: dict[str, Any], width: int, height: int) -> tuple[float, float]:
    x1, y1, x2, y2 = detection["box_xyxy"]
    centre_x = (float(x1) + float(x2)) / 2
    centre_y = (float(y1) + float(y2)) / 2
    scale_x = REFERENCE_WIDTH / max(1, width)
    scale_y = REFERENCE_HEIGHT / max(1, height)
    return centre_x * scale_x, centre_y * scale_y


def count_crosswalk_regions(frame: dict[str, Any] | None, crosswalks: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Per-frame counts for the currently inferred camera only."""
    if not frame or not frame.get("source_id"):
        return {}
    source_id = frame["source_id"]
    width = int(frame.get("image_width") or REFERENCE_WIDTH)
    height = int(frame.get("image_height") or REFERENCE_HEIGHT)
    counts = {}
    for crosswalk in crosswalks:
        for side in ("a", "b"):
            if crosswalk.get(f"camera_side_{side}_id") != source_id:
                continue
            for region in crosswalk.get("regions", []):
                if region.get("camera_side") not in (None, side):
                    continue
                classes = {}
                polygon = (region.get("vertices_by_side") or {}).get(side, region["vertices"])
                for detection in frame.get("detections", []):
                    try:
                        inside = point_in_polygon(_scaled_center(detection, width, height), polygon)
                    except (KeyError, TypeError, ValueError):
                        continue
                    if inside:
                        category = str(detection.get("class_name") or "unknown")
                        classes[category] = classes.get(category, 0) + 1
                key = f"{crosswalk['id']}:{side}:{region['id']}"
                counts[key] = {"crosswalk_id": crosswalk["id"], "camera_side": side,
                               "source_id": source_id, "region_id": region["id"],
                               "physical_region_id": f"{crosswalk['id']}:{region['id']}",
                               "camera_region_id": key,
                               "label": region["label"], "class_counts": classes,
                               "total": sum(classes.values())}
    return counts


def _empty_region_counts(zones: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    return {
        zone["id"]: {"pedestrians": 0, "vehicles": 0, "total": 0}
        for zone in zones
        if zone.get("type") not in {"ignore", "counting_line"}
    }


def _empty_zone_class_counts(zones: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    """Expose every countable zone even when its current class counts are zero.

    Scenario rules use a missing zone id to distinguish a deleted/unavailable
    zone from an existing zone whose observed count is currently zero.
    """

    return {
        zone["id"]: {}
        for zone in zones
        if zone.get("type") not in {"ignore", "counting_line"}
    }


def evaluate_traffic_state(
    detection_frame: dict[str, Any] | None,
    zones: list[dict[str, Any]],
    *,
    source: str = "live_zone_evaluation",
) -> dict[str, Any]:
    """Convert one detection frame and persisted zones into prototype traffic metrics.

    Occupancy remains per-frame data. ``zone_class_counts`` is an observation
    surface for ranked user-defined signal scenarios; it does not change
    analytics semantics and it is not itself a throughput metric.
    """

    evaluated_at_ms = int(time() * 1000)
    region_counts = _empty_region_counts(zones)
    zone_class_counts = _empty_zone_class_counts(zones)
    zone_counts = {zone["id"]: 0 for zone in zones if zone.get("type") != "counting_line"}

    if detection_frame is None:
        state = {
            "phase": "vehicle_green",
            "pedestrians_waiting": 0,
            "pedestrians_crossing": 0,
            "vehicles_waiting": 0,
            "pedestrians_total": 0,
            "vehicles_total": 0,
            "decision": "await_live_detections",
            "decision_reason": "No trained-model detection frame is available yet. Load a model and provide a camera or simulation frame.",
            "extension_seconds": 0,
            "data_source": source,
            "evaluated_at_ms": evaluated_at_ms,
            "source_timestamp_ms": None,
            "evaluated_frame_number": None,
            "zone_counts": zone_counts,
            "zone_class_counts": zone_class_counts,
            "region_counts": region_counts,
            "tracking": object_tracking_service.status(),
            "prototype_only": True,
            "traffic_observation": unavailable_observation(),
        }
        validate_traffic_state(state)
        return state

    width = int(detection_frame.get("image_width") or REFERENCE_WIDTH)
    height = int(detection_frame.get("image_height") or REFERENCE_HEIGHT)
    pedestrian_waiting = 0
    pedestrian_crossing = 0
    vehicles_waiting = 0
    pedestrians_total = 0
    vehicles_total = 0
    class_counts: dict[str, int] = {}
    ignore_zones = [zone for zone in zones if zone.get("type") == "ignore"]
    countable_zones = [zone for zone in zones if zone.get("type") not in {"ignore", "counting_line"}]
    crossing_zones = [zone for zone in zones if zone.get("type") == "crossing"]
    waiting_zones = [zone for zone in zones if zone.get("type") == "pedestrian_waiting"]
    queue_zones = [zone for zone in zones if zone.get("type") == "vehicle_queue"]
    analytics_zones = [zone for zone in zones if zone.get("type") == "counting_region"]

    for detection in detection_frame.get("detections", []):
        try:
            centre = _scaled_center(detection, width, height)
        except (KeyError, TypeError, ValueError):
            continue
        if any(point_in_polygon(centre, zone["polygon"]) for zone in ignore_zones):
            continue

        class_name = str(detection.get("class_name", "")).strip() or "unknown"
        class_counts[class_name] = class_counts.get(class_name, 0) + 1
        for zone in countable_zones:
            if point_in_polygon(centre, zone["polygon"]):
                per_class = zone_class_counts[zone["id"]]
                per_class[class_name] = per_class.get(class_name, 0) + 1

        group: str | None = None
        if class_name == "person":
            pedestrians_total += 1
            group = "pedestrians"
        elif class_name in VEHICLE_CLASSES:
            vehicles_total += 1
            group = "vehicles"
        if group is None:
            # Arbitrary detector classes remain available to scenario rules via
            # zone_class_counts even when they are not traffic occupancy groups.
            continue

        for zone in countable_zones:
            if point_in_polygon(centre, zone["polygon"]):
                region = region_counts[zone["id"]]
                region[group] += 1
                region["total"] += 1

        if class_name == "person":
            crossing_matches = [zone for zone in crossing_zones if point_in_polygon(centre, zone["polygon"])]
            if crossing_matches:
                pedestrian_crossing += 1
                for zone in crossing_matches:
                    zone_counts[zone["id"]] += 1
            else:
                waiting_matches = [zone for zone in waiting_zones if point_in_polygon(centre, zone["polygon"])]
                if waiting_matches:
                    pedestrian_waiting += 1
                    for zone in waiting_matches:
                        zone_counts[zone["id"]] += 1
        else:
            queue_matches = [zone for zone in queue_zones if point_in_polygon(centre, zone["polygon"])]
            if queue_matches:
                vehicles_waiting += 1
                for zone in queue_matches:
                    zone_counts[zone["id"]] += 1
        for zone in analytics_zones:
            if point_in_polygon(centre, zone["polygon"]):
                zone_counts[zone["id"]] += 1

    if pedestrian_crossing > 0:
        phase = "pedestrian_green"
        decision = "hold_pedestrian_phase"
        extension_seconds = min(10, 2 + pedestrian_crossing * 2)
        reason = f"{pedestrian_crossing} pedestrian(s) are inside the configured crossing zone."
    elif pedestrian_waiting > 0:
        phase = "vehicle_yellow"
        decision = "prepare_pedestrian_green"
        extension_seconds = 0
        reason = f"{pedestrian_waiting} pedestrian(s) are waiting and the crossing zone is clear."
    elif vehicles_waiting >= 4:
        phase = "vehicle_green"
        decision = "extend_vehicle_green"
        extension_seconds = min(10, vehicles_waiting * 2)
        reason = f"The crossing is clear and {vehicles_waiting} queued vehicle(s) are inside vehicle queue zones."
    else:
        phase = "vehicle_green"
        decision = "hold_vehicle_green"
        extension_seconds = 0
        reason = "No pedestrian demand is currently detected in configured waiting or crossing zones."

    state = {
        "phase": phase,
        "pedestrians_waiting": pedestrian_waiting,
        "pedestrians_crossing": pedestrian_crossing,
        "vehicles_waiting": vehicles_waiting,
        "pedestrians_total": pedestrians_total,
        "vehicles_total": vehicles_total,
        "class_counts": class_counts,
        "decision": decision,
        "decision_reason": reason,
        "extension_seconds": extension_seconds,
        "data_source": source,
        "evaluated_at_ms": evaluated_at_ms,
        "source_timestamp_ms": detection_frame.get("timestamp_ms"),
        "evaluated_frame_number": detection_frame.get("source_frame_number"),
        "zone_counts": zone_counts,
        "zone_class_counts": zone_class_counts,
        "region_counts": region_counts,
        "tracking": detection_frame.get("tracking") if isinstance(detection_frame.get("tracking"), dict) else object_tracking_service.status(),
        "prototype_only": True,
    }
    state["traffic_observation"] = _qualified_observation(detection_frame, zones, state)
    validate_traffic_state(state)
    return state


def _qualified_observation(frame: dict[str, Any], zones: list[dict[str, Any]],
                           state: dict[str, Any]) -> dict[str, Any]:
    identity = frame.get("traffic_observation_identity")
    if not isinstance(identity, dict):
        return unavailable_observation()
    tracks = {track["track_id"]: track for track in frame.get("tracking", {}).get("tracks", [])
              if track.get("last_seen_ms") == identity["source_timestamp_ms"]}
    queue = {}
    width = int(frame.get("image_width") or REFERENCE_WIDTH)
    height = int(frame.get("image_height") or REFERENCE_HEIGHT)
    ignore = [zone for zone in zones if zone.get("type") == "ignore"]
    for zone in zones:
        role = zone.get("type")
        if role not in {"vehicle_queue", "pedestrian_waiting"}:
            continue
        region_id = zone["id"]
        present = 0
        stationary = set()
        for detection in frame.get("detections", []):
            name = detection.get("class_name")
            if (role == "vehicle_queue" and name not in VEHICLE_CLASSES) or (
                role == "pedestrian_waiting" and name != "person"
            ):
                continue
            try:
                centre = _scaled_center(detection, width, height)
            except (KeyError, TypeError, ValueError):
                continue
            if not point_in_polygon(centre, zone["polygon"]) or any(
                point_in_polygon(centre, item["polygon"]) for item in ignore
            ):
                continue
            present += 1
            track_id = detection.get("track_id")
            if region_id in tracks.get(track_id, {}).get("stationary_regions", []):
                stationary.add(track_id)
        queue[region_id] = {
            "role": role, "sampled_presence": present,
            "stationary_candidates": len(stationary),
            "unconfirmed_waiting": max(0, present - len(stationary)),
            "method": "reference_pixel_stationarity_8px_1000ms_not_calibrated_speed",
        }
    return {
        **identity, "available": True,
        "occupancy": state["region_counts"],
        "class_counts": state["class_counts"],
        "queue": queue if queue else None,
        "count_semantics": "single_source_sample_not_cross_camera_unique_objects",
    }


def _feed_signal_observation(state: dict[str, Any]) -> None:
    # The selected-frame lifetime and junction mapping were qualified upstream.
    # Pass only identity metadata; never add new control inputs here.
    identity = state.get("traffic_observation")
    attribution = {}
    if (isinstance(identity, dict) and identity.get("available") is True
            and identity.get("source_timestamp_ms") == state.get("source_timestamp_ms")
            and identity.get("source_frame_number") == state.get("evaluated_frame_number")):
        attribution = {key: identity.get(key) for key in (
            "source_id", "intersection_id", "provenance", "source_timestamp_ms", "source_frame_number",
            "session_generation", "source_epoch", "mode_generation",
        )}
    signal_rules_service.observe(
        {
            "pedestrians_waiting": state.get("pedestrians_waiting", 0),
            "pedestrians_crossing": state.get("pedestrians_crossing", 0),
            "vehicles_waiting": state.get("vehicles_waiting", 0),
            "zone_class_counts": state.get("zone_class_counts", {}),
            "source_frame_number": state.get("evaluated_frame_number"),
            "source_timestamp_ms": state.get("source_timestamp_ms"),
            "data_source": state.get("data_source"),
            "history_attribution": attribution,
        }
    )


def _apply_active_simulation_signal(state: dict[str, Any]) -> dict[str, Any]:
    if not camera_frame_service.simulation_enabled:
        return state
    _feed_signal_observation(state)
    signal = camera_frame_service.simulation_signal_state()
    recommendation_phase = state["phase"]
    recommendation_decision = state["decision"]
    recommendation_reason = state["decision_reason"]
    state = dict(state)
    active_scenario = signal.get("winning_scenario_label") or "normal configured timing"
    state.update(
        {
            "recommended_phase": recommendation_phase,
            "recommended_decision": recommendation_decision,
            "recommended_decision_reason": recommendation_reason,
            "phase": signal["phase"],
            "decision": "follow_simulation_signal",
            "decision_reason": (
                f"Synthetic vehicles and pedestrians obey the active {signal['phase'].replace('_', ' ')} "
                f"signal ({signal['seconds_remaining']:.1f}s remaining). Policy: {signal.get('mode', 'fixed')} / "
                f"{signal.get('active_profile', 'Normal')}; ranked scenario: {active_scenario}. Detection recommendation: "
                f"{recommendation_phase.replace('_', ' ')} — {recommendation_reason}"
            ),
            "extension_seconds": int(round(float(signal["seconds_remaining"]))),
            "data_source": f"simulation_signal+{state.get('data_source', 'traffic_evaluation')}",
            "signal_policy": signal,
        }
    )
    validate_traffic_state(state)
    return state


def get_live_traffic_state() -> dict[str, Any]:
    zones = zone_service.zones()
    frame = camera_frame_service.latest_frame()
    if frame is None:
        object_tracking_service.reset_active()
        return _apply_active_simulation_signal(evaluate_traffic_state(None, zones, source="no_camera_frame"))
    status = inference_service.status()
    if not status.get("model_loaded"):
        object_tracking_service.reset_active()
        return _apply_active_simulation_signal(evaluate_traffic_state(None, zones, source="model_not_loaded"))
    try:
        settings = runtime_settings_service.get()
        detection_frame = inference_service.detect_frame(frame, confidence_threshold=float(settings["default_confidence"]))
        detection_frame = object_tracking_service.update(detection_frame, zones, observation=frame.observation)
    except AppError as exc:
        if exc.code in {
            ErrorCode.MODEL_NOT_LOADED,
            ErrorCode.INFERENCE_SOURCE_MISSING,
            ErrorCode.INFERENCE_FAILED,
            ErrorCode.INFERENCE_RESULT_INVALID,
        }:
            object_tracking_service.reset_active()
            logger.warning("Traffic simulation could not obtain live detections", extra={"error_code": exc.code.value})
            return _apply_active_simulation_signal(evaluate_traffic_state(None, zones, source=f"inference_unavailable:{exc.code.value}"))
        raise
    identity = detection_frame.get("traffic_observation_identity")
    resolution = intersection_network_service.resolve_source(frame.source_id)
    matched = resolution.get("intersection_id") if resolution.get("source_mapping_matched") else None
    if (not identity or identity.get("intersection_id") != matched
        or not selected_observation_is_current(frame.observation)):
        return _apply_active_simulation_signal(evaluate_traffic_state(None, zones, source="observation_unavailable"))
    state = evaluate_traffic_state(detection_frame, zones)
    state["crosswalk_region_counts"] = count_crosswalk_regions(detection_frame, crosswalk_service.get()["crosswalks"])
    return _apply_active_simulation_signal(state)


def get_mock_traffic_state() -> dict[str, Any]:
    return get_live_traffic_state()

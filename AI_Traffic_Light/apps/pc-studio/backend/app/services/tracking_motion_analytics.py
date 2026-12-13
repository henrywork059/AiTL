"""Bounded, optional observed-motion analytics. No persistence or signal authority.

Configuration is an operator supplied snapshot, never a guessed scene scale or
measured accuracy claim. PC receive times are not camera capture timestamps.
"""
from __future__ import annotations

from collections import Counter, deque
import json
from math import hypot, isfinite, sqrt
from pathlib import Path

from app.services.tracking_calibration import PlanarCalibration


def _number(value, low, high):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not isfinite(value) or not low <= value <= high:
        raise ValueError("Invalid bounded numeric calibration setting")
    return float(value)


def _token(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128 or any(ord(c) < 32 for c in value):
        raise ValueError("Invalid calibration identifier")
    return value


def _inside(point, polygon):
    # Boundary counts as inside. Convex polygons are required by configuration.
    crosses = [(b[0]-a[0])*(point[1]-a[1])-(b[1]-a[1])*(point[0]-a[0])
               for a, b in zip(polygon, polygon[1:]+polygon[:1])]
    return all(v >= -1e-8 for v in crosses) or all(v <= 1e-8 for v in crosses)


def _scope(observation):
    return tuple(getattr(observation, key) for key in
                 ("source_id", "width", "height", "provenance", "session_generation", "source_epoch", "mode_generation"))


class CalibrationCatalog:
    """Read one bounded JSON file once. Reconfiguration requires a service restart.

    Source incarnation bindings reject in-process session/resolution changes and
    reassignment. Operators must revalidate after restart or camera movement;
    counters can repeat across process restarts. No calibration is created
    unless its reference points, version and expiry are explicitly supplied.
    """
    def __init__(self, path=None):
        self.entries = {}
        self.retired = set()
        self.reason = "calibration_not_configured"
        if not path:
            return
        try:
            with Path(path).open("rb") as handle:
                raw = handle.read(262145)
            if len(raw) > 262144:
                raise ValueError("Calibration file exceeds 256 KiB")
            document = json.loads(raw)
            if (not isinstance(document, dict) or set(document) != {"schema_version", "calibrations"}
                    or type(document["schema_version"]) is not int or document["schema_version"] != 1):
                raise ValueError("Unsupported calibration schema")
            entries = document["calibrations"]
            if not isinstance(entries, list) or not 1 <= len(entries) <= 16:
                raise ValueError("One to 16 calibrations required")
            for entry in entries:
                self._validate(entry)
                if entry["source_id"] in self.entries:
                    raise ValueError("Duplicate calibration source")
                self.entries[entry["source_id"]] = entry
            self.reason = None
        except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
            self.entries.clear()
            self.reason = "invalid_calibration_configuration"

    @staticmethod
    def _validate(entry):
        required = {"source_id", "width", "height", "provenance", "session_generation", "source_epoch", "mode_generation",
                    "version", "valid_until_ms", "image_points", "ground_points_m", "max_reprojection_error_m",
                    "max_reprojection_error_px", "reference_uncertainty_m", "intersection_id", "coordinate_frame", "motion", "roles"}
        if not isinstance(entry, dict) or set(entry) != required:
            raise ValueError("Explicit calibration fields required")
        for key in ("source_id", "version", "intersection_id", "coordinate_frame"):
            _token(entry[key])
        for key in ("width", "height", "valid_until_ms"):
            if type(entry[key]) is not int or entry[key] <= 0:
                raise ValueError("Invalid calibration dimensions/expiry")
        if entry["width"] > 16384 or entry["height"] > 16384 or entry["provenance"] not in ("esp32_stream", "external_upload", "simulation"):
            raise ValueError("Invalid calibration source")
        for key in ("session_generation", "source_epoch", "mode_generation"):
            if entry[key] is not None and (type(entry[key]) is not int or entry[key] < 0):
                raise ValueError("Invalid calibration generation")
        for key in ("image_points", "ground_points_m"):
            points = entry[key]
            if not isinstance(points, list) or not 4 <= len(points) <= 64:
                raise ValueError("Invalid reference point count")
            for point in points:
                if not isinstance(point, list) or len(point) != 2:
                    raise ValueError("Invalid reference point")
                for value in point:
                    _number(value, -1e6, 1e6)
        for key in ("max_reprojection_error_m", "max_reprojection_error_px"):
            _number(entry[key], 1e-9, 100)
        if entry["reference_uncertainty_m"] is not None:
            _number(entry["reference_uncertainty_m"], 0, 100)
        motion = entry["motion"]
        limits = {"position_uncertainty_m": (0.000001, 100), "clock_uncertainty_ms": (0, 1000),
                  "max_interval_ms": (1, 5000), "max_speed_mps": (.01, 100),
                  "prediction_horizon_ms": (1, 2000), "stopped_speed_mps": (0, 5),
                  "association_distance_m": (.01, 10), "association_max_skew_ms": (0, 1000),
                  "conflict_distance_m": (.01, 20), "conflict_screen_m": (.01, 100),
                  "conflict_max_uncertainty_m": (.000001, 10)}
        if motion is not None:
            if not isinstance(motion, dict) or set(motion) != set(limits):
                raise ValueError("Explicit motion tolerances required")
            for key, (low, high) in limits.items():
                _number(motion[key], low, high)
            if motion["position_uncertainty_m"] < (entry["reference_uncertainty_m"] or 0):
                raise ValueError("Position bound cannot be below reference uncertainty")
        if not isinstance(entry["roles"], list) or len(entry["roles"]) > 32:
            raise ValueError("Invalid role count")
        ids = set()
        for role in entry["roles"]:
            if not isinstance(role, dict) or set(role) != {"id", "role", "polygon_m", "complete_visibility"}:
                raise ValueError("Invalid explicit region role")
            _token(role["id"])
            if role["id"] in ids or role["role"] not in ("queue", "waiting", "walking", "crossing") or type(role["complete_visibility"]) is not bool:
                raise ValueError("Invalid region role")
            ids.add(role["id"])
            polygon = role["polygon_m"]
            if not isinstance(polygon, list) or not 3 <= len(polygon) <= 16:
                raise ValueError("Invalid role geometry")
            for point in polygon:
                if not isinstance(point, list) or len(point) != 2:
                    raise ValueError("Invalid role point")
                for value in point:
                    _number(value, -1e6, 1e6)
            turns = [(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
                     for a, b, c in zip(polygon, polygon[1:]+polygon[:1], polygon[2:]+polygon[:2])]
            # Strict convexity also excludes repeated/collinear polygon vertices.
            if not (all(v > 1e-8 for v in turns) or all(v < -1e-8 for v in turns)):
                raise ValueError("Role polygons must be strictly convex")
            if any(not _inside(point, polygon) for point in polygon):
                raise ValueError("Self-intersecting role polygon")

    def bind(self, observation, junction, validator, clock):
        if observation.source_id in self.retired:
            return None, None, "calibration_retired"
        entry = self.entries.get(observation.source_id)
        if entry is None:
            return None, None, self.reason or "source_not_calibrated"
        expected = tuple(entry[key] for key in ("source_id", "width", "height", "provenance", "session_generation", "source_epoch", "mode_generation"))
        if _scope(observation) != expected or junction != entry["intersection_id"]:
            return None, None, "calibration_source_or_junction_changed"
        try:
            calibration = PlanarCalibration.from_reference_points(observation, **{
                key: entry[key] for key in ("version", "image_points", "ground_points_m", "valid_until_ms",
                                          "max_reprojection_error_m", "max_reprojection_error_px", "reference_uncertainty_m")},
                observation_validator=validator, clock_ms=clock)
            return calibration, entry, None
        except (ValueError, TypeError, OverflowError):
            return None, None, "invalid_or_expired_calibration"


class MotionAnalytics:
    """One service-owned bounded store, cleared with the parent track lifetime."""
    def __init__(self, catalog, validator, clock, max_age_ms):
        self.catalog, self.validator, self.clock, self.max_age = catalog, validator, clock, max_age_ms
        self.sources = {}

    def clear(self):
        for source in list(self.sources):
            self.retire(source)

    def retire(self, source):
        state = self.sources.pop(source, None)
        if state and state["calibration"]:
            state["calibration"].invalidate()

    def retire_calibration(self, source):
        """Explicit movement/recalibration retirement; cannot rebind this snapshot.

        A replacement requires a newly supplied configuration and service
        restart. Tombstones are bounded by the catalog's 16 configured sources.
        """
        if source in self.catalog.entries:
            self.catalog.retired.add(source)
        self.retire(source)

    @staticmethod
    def unavailable(reason):
        return {"state": "unavailable", "reason": reason, "calibration_version": None,
                "units": "m", "time_basis": "pc_received_at_ms", "tracks": [],
                "queue": {"state": "unavailable", "count": None, "length_m": None, "discharge_count": None},
                "associations": {"state": "unavailable", "pairs": []},
                "conflicts": {"state": "unavailable", "advisories": []}}

    def update(self, observation, tracks, junction):
        source = observation.source_id
        state = self.sources.get(source)
        if state and (state["scope"] != _scope(observation) or state["junction"] != junction):
            self.retire(source)
            state = None
        if state is None:
            calibration, entry, reason = self.catalog.bind(observation, junction, self.validator, self.clock)
            state = {"scope": _scope(observation), "junction": junction, "calibration": calibration,
                     "entry": entry, "reason": reason, "history": {}, "rows": [], "observation": observation}
            self.sources[source] = state
        calibration, entry = state["calibration"], state["entry"]
        state["observation"] = observation
        if calibration is None:
            output = self.unavailable(state["reason"])
            active = {}
            for track in tracks:
                if track.state != "observed" or track.observation != observation or len(active) >= 256:
                    continue
                previous = state["history"].get(track.track_id)
                trail = deque(previous["trail"] if previous else (), maxlen=16)
                trail.append(((track.box[0]+track.box[2])/2, track.box[3]))
                active[track.track_id] = {"trail": trail}
                output["tracks"].append({"track_id": track.track_id, "trail_px": list(trail),
                    "prediction_px": None, "speed_kmh": None, "waiting_seconds": None,
                    "speed_uncertainty_kmh": None,
                    "behavior": "unknown", "position_m": None, "uncertainty_m": None,
                    "motion_state": "unavailable", "reason": state["reason"]})
            state["history"] = active
            state["output"] = output
            return
        history = state["history"]
        # Missing/predicted states break dwell continuity; never count them.
        observed = [track for track in tracks if track.state == "observed" and track.observation == observation][:256]
        active = {track.track_id for track in observed}
        for key in list(history):
            if key not in active:
                del history[key]
        rows, internals = [], []
        for track in observed:
            centre = ((track.box[0]+track.box[2])/2, track.box[3])
            point = calibration.project(observation, centre, max_age_ms=self.max_age)
            previous = history.get(track.track_id)
            if previous and (previous["track"].label != track.label or not 0 < track.observed_at_ms-previous["track"].observed_at_ms <= (entry["motion"] or {}).get("max_interval_ms", self.max_age)):
                previous = None
            trail = deque(previous["trail"] if previous else (), maxlen=16)
            trail.append(centre)
            row = {"track_id": track.track_id, "trail_px": list(trail), "prediction_px": None,
                   "speed_kmh": None, "speed_uncertainty_kmh": None, "waiting_seconds": None, "behavior": "unknown",
                   "position_m": point.position_m, "uncertainty_m": None,
                   "motion_state": "unavailable", "reason": point.reason or "motion_support_missing"}
            item = {"track": track, "trail": trail, "point": point.position_m, "velocity": None,
                    "velocity_error": None, "waiting_since": None, "role": None, "previous": None,
                    "queue_origin": None, "row": row}
            motion = entry["motion"]
            if point.position_m is not None and motion is not None and entry["reference_uncertainty_m"] is not None:
                uncertainty = motion["position_uncertainty_m"]
                row["uncertainty_m"] = uncertainty
                if previous and previous["point"] is not None:
                    speed = calibration.estimate_speed(previous["track"], track, max_age_ms=self.max_age,
                                                       max_interval_ms=int(motion["max_interval_ms"]))
                    dt = (track.observed_at_ms-previous["track"].observed_at_ms)/1000
                    clock_error = motion["clock_uncertainty_ms"]*2/1000
                    if speed.state == "estimated" and dt > clock_error:
                        velocity = tuple((b-a)/dt for a, b in zip(previous["point"], point.position_m))
                        velocity_error = (2*uncertainty+hypot(*velocity)*clock_error)/(dt-clock_error)
                        if hypot(*velocity)+velocity_error <= motion["max_speed_mps"]:
                            item.update(velocity=velocity, velocity_error=velocity_error, previous=previous)
                            row.update(speed_kmh=speed.speed_kmh, speed_uncertainty_kmh=velocity_error*3.6,
                                       motion_state="estimated", reason=None)
                            self._behavior(item, entry, observation)
                            item["queue_origin"] = (item["role"]["id"] if row["behavior"] == "queued"
                                                    else previous.get("queue_origin"))
                            self._prediction(item, calibration, entry, observation)
            rows.append(row)
            internals.append(item)
        state["rows"] = internals
        queue = self._queue(internals, entry, any(track.label == "car" and track.state != "observed" for track in tracks))
        # Keep only one previous sample: retaining item.previous here would
        # create an unbounded linked history despite the bounded trail.
        history.update({item["track"].track_id: {**item, "previous": None} for item in internals})
        state["output"] = {"state": "available", "reason": None, "calibration_version": calibration.version,
            "units": "m", "time_basis": "pc_received_at_ms", "uncertainty_basis": "operator_declared_bounds",
            "calibration": {"valid_until_ms": calibration.valid_until_ms,
                "reference_uncertainty_m": calibration.reference_uncertainty_m,
                "fit_max_error_m": calibration.fit_max_error_m, "fit_max_error_px": calibration.fit_max_error_px,
                "physical_accuracy_qualified": False},
            "tracks": rows, "queue": queue, "associations": {"state": "unavailable", "pairs": []},
            "conflicts": self._conflicts(internals, entry)}

    def _behavior(self, item, entry, observation):
        row, motion = item["row"], entry["motion"]
        # Abstain if the uncertainty disk can touch any polygon boundary.
        roles = []
        for role in entry["roles"]:
            if (item["track"].label == "car") != (role["role"] == "queue"):
                continue
            if _inside(item["point"], role["polygon_m"]):
                distances = [abs((b[0]-a[0])*(item["point"][1]-a[1])-(b[1]-a[1])*(item["point"][0]-a[0])) / hypot(b[0]-a[0], b[1]-a[1])
                             for a, b in zip(role["polygon_m"], role["polygon_m"][1:]+role["polygon_m"][:1])]
                if min(distances) > row["uncertainty_m"]:
                    roles.append(role)
        if len(roles) != 1:
            return
        role = roles[0]
        item["role"] = role
        speed = hypot(*item["velocity"])
        if speed+item["velocity_error"] <= motion["stopped_speed_mps"]:
            behavior = "queued" if role["role"] == "queue" else "waiting" if role["role"] == "waiting" else "unknown"
            if behavior != "unknown":
                previous = item["previous"]
                since = previous["waiting_since"] if previous and previous["role"] and previous["role"]["id"] == role["id"] else None
                # Dwell is a lower bound since first confirmed stopped sample.
                item["waiting_since"] = since if since is not None else observation.received_at_ms
                row["waiting_seconds"] = (observation.received_at_ms-item["waiting_since"])/1000
                row["dwell_complete"] = False
            row["behavior"] = behavior
        elif speed-item["velocity_error"] > motion["stopped_speed_mps"]:
            row["behavior"] = "moving" if role["role"] == "queue" else "crossing" if role["role"] == "crossing" else "walking" if role["role"] == "walking" else "unknown"

    def _prediction(self, item, calibration, entry, observation):
        motion = entry["motion"]
        horizon = motion["prediction_horizon_ms"]
        points = []
        for fraction in (.25, .5, .75, 1):
            future = tuple(p+v*horizon/1000*fraction for p, v in zip(item["point"], item["velocity"]))
            try:
                px = calibration.image_point(observation, future, max_age_ms=self.max_age)
                if px is None:
                    return
                # Uncertainty growth must also remain inside validated support.
                radius = item["row"]["uncertainty_m"]+item["velocity_error"]*horizon/1000*fraction
                for dx, dy in ((radius, radius), (radius, -radius), (-radius, radius), (-radius, -radius)):
                    if calibration.image_point(observation, (future[0]+dx, future[1]+dy), max_age_ms=self.max_age) is None:
                        return
                points.append(px)
            except (ValueError, OverflowError):
                return
        item["row"]["prediction_px"] = {"state": "predicted", "points": points,
            "horizon_ms": horizon, "expires_at_ms": observation.received_at_ms+horizon,
            "uncertainty_m": item["row"]["uncertainty_m"]+item["velocity_error"]*horizon/1000,
            "method": "constant_velocity", "observed_evidence": False}

    @staticmethod
    def _queue(rows, entry, lost_cars):
        regions = [role for role in entry["roles"] if role["role"] == "queue"]
        unavailable = {"state": "unavailable", "count": None, "length_m": None, "discharge_count": None}
        if not regions or not entry["motion"] or entry["reference_uncertainty_m"] is None:
            return unavailable
        cars = [item for item in rows if item["track"].label == "car"]
        queued = [item for item in cars if item["row"]["behavior"] == "queued"]
        uncertain = any(item["row"]["behavior"] == "unknown" for item in cars)
        complete = all(role["complete_visibility"] for role in regions) and not uncertain and not lost_cars
        discharge = 0
        for item in cars:
            if item["queue_origin"] is None or item["velocity"] is None:
                continue
            role = next((region for region in regions if region["id"] == item["queue_origin"]), None)
            if role is None or _inside(item["point"], role["polygon_m"]):
                continue
            margins = [abs((b[0]-a[0])*(item["point"][1]-a[1])-(b[1]-a[1])*(item["point"][0]-a[0])) / hypot(b[0]-a[0], b[1]-a[1])
                       for a, b in zip(role["polygon_m"], role["polygon_m"][1:]+role["polygon_m"][:1])]
            if min(margins) > item["row"]["uncertainty_m"] and hypot(*item["velocity"])-item["velocity_error"] > entry["motion"]["stopped_speed_mps"]:
                discharge += 1
                item["queue_origin"] = None
        # Ground contact span, not vehicle bumper-to-bumper physical length.
        spans = []
        for role in regions:
            points = [item["point"] for item in queued if item["role"]["id"] == role["id"]]
            spans.append(max((hypot(a[0]-b[0], a[1]-b[1]) for a in points for b in points), default=0))
        return {"state": "estimated" if complete else "partial", "count": len(queued),
                "count_is_lower_bound": not complete, "length_m": None,
                "observed_contact_span_m": max(spans, default=0), "discharge_count": discharge,
                "discharge_basis": "observed_queued_track_region_departure", "physical_length_state": "unavailable_vehicle_extent"}

    @staticmethod
    def _conflicts(rows, entry):
        motion = entry["motion"]
        eligible = [item for item in rows if item["velocity"] is not None and item["role"] is not None]
        result = {"state": "available" if motion and len(eligible) >= 2 else "unavailable", "advisories": [],
                  "observed_event": False, "authoritative": False}
        if motion is None:
            return result
        for index, first in enumerate(eligible[:64]):
            for second in eligible[index+1:64]:
                delta = tuple(b-a for a, b in zip(first["point"], second["point"]))
                if hypot(*delta) > motion["conflict_screen_m"]:
                    continue
                relative = tuple(b-a for a, b in zip(first["velocity"], second["velocity"]))
                squared = sum(v*v for v in relative)
                ttc = -sum(p*v for p, v in zip(delta, relative))/squared if squared > 1e-12 else -1
                horizon = motion["prediction_horizon_ms"]/1000
                uncertainty = first["row"]["uncertainty_m"]+second["row"]["uncertainty_m"]
                if 0 < ttc <= horizon:
                    bound = uncertainty+(first["velocity_error"]+second["velocity_error"])*ttc
                    miss = hypot(*(p+v*ttc for p, v in zip(delta, relative)))
                    if bound <= motion["conflict_max_uncertainty_m"] and miss+bound <= motion["conflict_distance_m"]:
                        # Entry into the declared proximity envelope under
                        # constant velocity, separately from closest approach.
                        radius = motion["conflict_distance_m"]
                        dot = sum(p*v for p, v in zip(delta, relative))
                        discriminant = dot*dot-squared*(sum(p*p for p in delta)-radius*radius)
                        entry_time = max(0, (-dot-sqrt(max(0, discriminant)))/squared)
                        result["advisories"].append({"kind": "predicted_proximity", "track_ids": [first["track"].track_id, second["track"].track_id],
                            "ttc_seconds": entry_time, "closest_approach_seconds": ttc,
                            "ttc_basis": "declared_proximity_envelope_constant_velocity", "pet_seconds": None, "uncertainty_m": bound,
                            "observed_event": False, "expires_at_ms": first["track"].observed_at_ms+int(horizon*1000)})
                # PET is based only on two observed segments intersecting, never
                # a prediction. Segment interpolation remains advisory evidence.
                previous_a, previous_b = first["previous"], second["previous"]
                if not previous_a or not previous_b or uncertainty > motion["conflict_max_uncertainty_m"]:
                    continue
                a, b = previous_a["point"], previous_b["point"]
                da = tuple(v-u for u, v in zip(a, first["point"]))
                db = tuple(v-u for u, v in zip(b, second["point"]))
                determinant = da[0]*db[1]-da[1]*db[0]
                if abs(determinant) < 1e-10:
                    continue
                offset = (b[0]-a[0], b[1]-a[1])
                alpha = (offset[0]*db[1]-offset[1]*db[0])/determinant
                beta = (offset[0]*da[1]-offset[1]*da[0])/determinant
                if 0 <= alpha <= 1 and 0 <= beta <= 1:
                    ta = previous_a["track"].observed_at_ms+alpha*(first["track"].observed_at_ms-previous_a["track"].observed_at_ms)
                    tb = previous_b["track"].observed_at_ms+beta*(second["track"].observed_at_ms-previous_b["track"].observed_at_ms)
                    speeds = min(hypot(*first["velocity"])-first["velocity_error"], hypot(*second["velocity"])-second["velocity_error"])
                    if speeds <= 0:
                        continue
                    result["advisories"].append({"kind": "observed_path_overlap", "track_ids": [first["track"].track_id, second["track"].track_id],
                        "ttc_seconds": None, "pet_seconds": abs(ta-tb)/1000,
                        "pet_uncertainty_seconds": uncertainty/speeds+2*motion["clock_uncertainty_ms"]/1000,
                        "observed_event": False, "basis": "interpolated_observed_segments"})
                if len(result["advisories"]) >= 64:
                    result["advisories"] = result["advisories"][:64]
                    return result
        return result

    def result(self, source):
        state = self.sources.get(source)
        if state is None:
            return self.unavailable("no_observation")
        observation = state["observation"]
        if not self.validator(observation) or not 0 <= self.clock()-observation.received_at_ms <= self.max_age:
            self.retire(source)
            return self.unavailable("observation_retired_or_stale")
        calibration = state["calibration"]
        if calibration and calibration._identity_reason(observation, max_age_ms=self.max_age):
            reason = calibration._identity_reason(observation, max_age_ms=self.max_age)
            self.retire(source)
            return self.unavailable(reason)
        result = dict(state.get("output", self.unavailable(state["reason"])))
        result["tracks"] = [dict(row) for row in result["tracks"]]
        for row in result["tracks"]:
            prediction = row["prediction_px"]
            if prediction and self.clock() >= prediction["expires_at_ms"]:
                row["prediction_px"] = None
        conflicts = result.get("conflicts", {})
        result["conflicts"] = {**conflicts, "advisories": [advisory for advisory in conflicts.get("advisories", [])
            if advisory.get("expires_at_ms", self.clock()+1) > self.clock()]}
        result["associations"] = self._associations(source)
        return result

    def _associations(self, source):
        current = self.sources[source]
        entry = current["entry"]
        result = {"state": "unavailable", "pairs": [], "deduplicated_observations": 0}
        if not entry or not entry["motion"] or entry["reference_uncertainty_m"] is None or not current["junction"] or len(current["rows"]) > 32:
            return result
        candidates = []
        for other_source, other in self.sources.items():
            if other_source == source or other["junction"] != current["junction"]:
                continue
            other_entry = other["entry"]
            observation = other["observation"]
            if (len(other["rows"]) > 32 or not other_entry or not other_entry["motion"] or other_entry["reference_uncertainty_m"] is None
                    or other_entry["coordinate_frame"] != entry["coordinate_frame"] or not other["calibration"]
                    or observation.provenance != current["observation"].provenance
                    or other["calibration"]._identity_reason(observation, max_age_ms=self.max_age)):
                continue
            motion, other_motion = entry["motion"], other_entry["motion"]
            skew = abs(observation.received_at_ms-current["observation"].received_at_ms)
            clock_bound = motion["clock_uncertainty_ms"]+other_motion["clock_uncertainty_ms"]
            if skew+clock_bound > min(motion["association_max_skew_ms"], other_motion["association_max_skew_ms"]):
                continue
            result["state"] = "available"
            gate = min(motion["association_distance_m"], other_motion["association_distance_m"])
            for first in current["rows"]:
                for second in other["rows"]:
                    if first["velocity"] is None or second["point"] is None or first["track"].label != second["track"].label:
                        continue
                    # Propagate earlier position to later PC receive time.
                    dt = (current["observation"].received_at_ms-observation.received_at_ms)/1000
                    second_velocity = second["velocity"] or (0, 0)
                    position = tuple(p+v*dt for p, v in zip(second["point"], second_velocity))
                    distance = hypot(*(b-a for a, b in zip(first["point"], position)))
                    uncertainty = first["row"]["uncertainty_m"]+second["row"]["uncertainty_m"]+(second["velocity_error"] or other_motion["max_speed_mps"])*abs(dt)+(hypot(*first["velocity"])+hypot(*second_velocity))*clock_bound/1000
                    if distance <= gate+uncertainty:
                        consistent_velocity = second["velocity"] is not None and hypot(*(b-a for a, b in zip(first["velocity"], second["velocity"]))) <= first["velocity_error"]+second["velocity_error"]
                        candidates.append((first["track"].track_id, other_source, second["track"].track_id, distance, uncertainty, consistent_velocity and distance+uncertainty <= gate))
        # Any plausible alternative causes abstention, including alternatives
        # just outside the accepted radius whose uncertainty touches the gate.
        first_degrees = Counter(candidate[0] for candidate in candidates)
        second_degrees = Counter(candidate[1:3] for candidate in candidates)
        for first_id, other_source, second_id, distance, uncertainty, accepted in candidates:
            if not accepted or first_degrees[first_id] != 1 or second_degrees[(other_source, second_id)] != 1:
                continue
            result["pairs"].append({"source_id": source, "track_id": first_id, "other_source_id": other_source,
                "other_track_id": second_id, "distance_m": distance, "uncertainty_m": uncertainty,
                "intersection_id": current["junction"], "state": "geometry_time_gated", "identity_persistent": False})
        result["deduplicated_observations"] = len(result["pairs"])
        return result

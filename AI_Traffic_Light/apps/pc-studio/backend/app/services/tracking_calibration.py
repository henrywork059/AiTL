"""Explicit per-camera ground-plane calibration for opt-in tracking analytics.

Reference geometry and error tolerances must be supplied by the caller. This
module has no default metres-per-pixel scale, persistence, camera polling,
association or controller authority. Homography fit residuals describe supplied
points; they are not a measured physical accuracy or uncertainty guarantee.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Callable, Literal

import numpy as np

from app.services.experimental_tracker import TrackObservation
from app.services.observation_identity import ObservationIdentity

_EPS = 1e-10  # Numerical conditioning tolerance, not an accuracy threshold.
_MAX_REFERENCE_POINTS = 64


@dataclass(frozen=True)
class CalibratedPoint:
    state: Literal["calibrated", "unavailable"]
    position_m: tuple[float, float] | None
    calibration_version: str
    source_id: str
    received_at_ms: int | None
    reason: str | None
    fit_max_error_m: float
    reference_uncertainty_m: float | None
    uncertainty_m: None = None  # Full measurement uncertainty is not established.


@dataclass(frozen=True)
class SpeedEstimate:
    state: Literal["estimated", "unavailable"]
    speed_kmh: float | None
    distance_m: float | None
    elapsed_ms: int | None
    calibration_version: str
    reason: str | None
    uncertainty_kmh: None = None
    time_basis: Literal["pc_received_at_ms"] = "pc_received_at_ms"


def _positive_integer(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _scope(observation: ObservationIdentity) -> tuple:
    return (observation.source_id, observation.width, observation.height,
            observation.provenance, observation.session_generation,
            observation.source_epoch, observation.mode_generation)


def _normalise(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    centre = points.mean(axis=0)
    distance = np.linalg.norm(points - centre, axis=1).mean()
    if not isfinite(float(distance)) or distance <= _EPS:
        raise ValueError("Degenerate reference points")
    scale = 2 ** .5 / distance
    transform = np.array([[scale, 0, -scale * centre[0]],
                          [0, scale, -scale * centre[1]], [0, 0, 1]])
    homogeneous = np.column_stack((points, np.ones(len(points))))
    return (transform @ homogeneous.T).T[:, :2], transform


def _cross(a, b, c) -> float:
    return float((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]))


def _hull(points: np.ndarray) -> np.ndarray:
    ordered = sorted(map(tuple, points))
    lower, upper = [], []
    for point in ordered:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(ordered):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    hull = np.array(lower[:-1] + upper[:-1], dtype=float)
    if len(hull) < 3:
        raise ValueError("Collinear reference support")
    return hull


def _map(matrix: np.ndarray, points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    projected = (matrix @ np.column_stack((points, np.ones(len(points)))).T).T
    denominator = projected[:, 2]
    if not np.isfinite(projected).all() or np.any(np.abs(denominator) <= _EPS):
        raise ValueError("Projective singularity")
    result = projected[:, :2] / denominator[:, None]
    if not np.isfinite(result).all():
        raise ValueError("Non-finite projection")
    return result, denominator


class PlanarCalibration:
    """One explicit calibration version bound to one source incarnation.

    Use :meth:`from_reference_points`; uncalibrated sources have no instance.
    The owning service must invalidate calibration on detected/reported camera
    movement or changed calibration criteria. The registry validator is called
    for every projection so retired sessions cannot reuse a numerical fit.
    """
    def __init__(self):
        raise TypeError("Use from_reference_points with explicit reference geometry")

    @classmethod
    def from_reference_points(
        cls, observation: ObservationIdentity, *, version: str,
        image_points, ground_points_m, valid_until_ms: int,
        max_reprojection_error_m: float, max_reprojection_error_px: float,
        observation_validator: Callable[[ObservationIdentity], bool],
        clock_ms: Callable[[], int], reference_uncertainty_m: float | None = None,
    ) -> PlanarCalibration:
        if (not isinstance(observation, ObservationIdentity)
                or not isinstance(observation.source_id, str)
                or not observation.source_id or len(observation.source_id) > 256
                or not _positive_integer(observation.width)
                or not _positive_integer(observation.height)
                or not _positive_integer(observation.frame_number)
                or not _positive_integer(observation.received_at_ms)
                or observation.provenance not in ("esp32_stream", "external_upload", "simulation")):
            raise ValueError("Invalid calibration source")
        for token in (observation.session_generation, observation.source_epoch, observation.mode_generation):
            if token is not None and (not isinstance(token, int) or isinstance(token, bool) or token < 0):
                raise ValueError("Invalid source generation")
        if (not isinstance(version, str) or not version.strip() or len(version) > 128
                or any(ord(char) < 32 for char in version)):
            raise ValueError("A bounded explicit calibration version is required")
        if (not _positive_integer(valid_until_ms) or valid_until_ms <= observation.received_at_ms
                or not callable(observation_validator) or not callable(clock_ms)):
            raise ValueError("Explicit validity and source authority are required")
        for error in (max_reprojection_error_m, max_reprojection_error_px):
            if isinstance(error, bool) or not isinstance(error, (int, float)) or not isfinite(error) or error <= 0:
                raise ValueError("Explicit finite reprojection tolerances are required")
        if reference_uncertainty_m is not None and (isinstance(reference_uncertainty_m, bool)
                or not isinstance(reference_uncertainty_m, (int, float))
                or not isfinite(reference_uncertainty_m) or reference_uncertainty_m < 0):
            raise ValueError("Invalid declared reference uncertainty")
        image = np.asarray(image_points, dtype=float)
        ground = np.asarray(ground_points_m, dtype=float)
        if (image.ndim != 2 or image.shape[1:] != (2,) or ground.shape != image.shape
                or not 4 <= len(image) <= _MAX_REFERENCE_POINTS
                or not np.isfinite(image).all() or not np.isfinite(ground).all()):
            raise ValueError("Four to 64 finite paired reference points are required")
        if (len(set(map(tuple, image))) != len(image) or len(set(map(tuple, ground))) != len(ground)
                or np.any(image < 0) or np.any(image[:, 0] > observation.width)
                or np.any(image[:, 1] > observation.height)):
            raise ValueError("Duplicate, ambiguous or out-of-image reference points")
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                normal_image, image_transform = _normalise(image)
                normal_ground, ground_transform = _normalise(ground)
                _hull(normal_image)
                _hull(normal_ground)
                equations = []
                for (x, y), (u, v) in zip(normal_image, normal_ground):
                    equations.extend(([-x, -y, -1, 0, 0, 0, u*x, u*y, u],
                                      [0, 0, 0, -x, -y, -1, v*x, v*y, v]))
                _, singular, vectors = np.linalg.svd(np.asarray(equations), full_matrices=True)
                if len(singular) < 8 or singular[7] <= singular[0] * _EPS:
                    raise ValueError("Underdetermined calibration")
                normal_matrix = vectors[-1].reshape(3, 3)
                if np.linalg.cond(normal_matrix) >= 1 / _EPS:
                    raise ValueError("Ill-conditioned calibration")
                matrix = np.linalg.inv(ground_transform) @ normal_matrix @ image_transform
                matrix /= np.linalg.norm(matrix)
                support = _hull(image)
                _, denominator = _map(matrix, support)
                if not (np.all(denominator > 0) or np.all(denominator < 0)):
                    raise ValueError("Reference support crosses the projective horizon")
                projected, _ = _map(matrix, image)
                recovered, _ = _map(np.linalg.inv(matrix), ground)
                error_m = float(np.linalg.norm(projected-ground, axis=1).max())
                error_px = float(np.linalg.norm(recovered-image, axis=1).max())
                if error_m > max_reprojection_error_m or error_px > max_reprojection_error_px:
                    raise ValueError("Inconsistent reference reprojection")
        except (np.linalg.LinAlgError, FloatingPointError) as exc:
            raise ValueError("Unstable calibration geometry") from exc
        instance = object.__new__(cls)
        instance.version = version
        instance.source = observation
        instance.valid_until_ms = valid_until_ms
        instance.reference_uncertainty_m = reference_uncertainty_m
        instance.fit_max_error_m = error_m
        instance.fit_max_error_px = error_px
        instance._matrix, instance._support = matrix, support
        instance._inverse = np.linalg.inv(matrix)
        instance._matrix.setflags(write=False)
        instance._inverse.setflags(write=False)
        instance._support.setflags(write=False)
        instance._validator, instance._clock = observation_validator, clock_ms
        instance._retired = False
        if instance._identity_reason(observation, max_age_ms=valid_until_ms-observation.received_at_ms):
            raise ValueError("Calibration observation is not current")
        return instance

    def invalidate(self) -> None:
        """Retire this version, including after camera movement or recalibration."""
        self._retired = True

    def _identity_reason(self, observation, *, max_age_ms: int) -> str | None:
        if not _positive_integer(max_age_ms):
            return "invalid_age_limit"
        if self._retired:
            return "calibration_retired"
        if not isinstance(observation, ObservationIdentity):
            return "source_changed"
        if (not _positive_integer(observation.frame_number)
                or any(token is not None and (not isinstance(token, int)
                       or isinstance(token, bool) or token < 0)
                       for token in (observation.session_generation, observation.source_epoch, observation.mode_generation))):
            return "invalid_observation"
        if _scope(observation) != _scope(self.source):
            return "source_changed"
        try:
            now = self._clock()
        except Exception:
            return "invalid_timestamp"
        if not _positive_integer(now) or not _positive_integer(observation.received_at_ms):
            return "invalid_timestamp"
        if now > self.valid_until_ms:
            return "calibration_expired"
        if not 0 <= now-observation.received_at_ms <= max_age_ms:
            return "stale_or_future_observation"
        if observation.received_at_ms < self.source.received_at_ms:
            return "before_calibration"
        try:
            if not self._validator(observation):
                return "observation_retired"
        except Exception:
            return "observation_retired"
        return None

    def project(self, observation: ObservationIdentity, point, *, max_age_ms: int) -> CalibratedPoint:
        reason = self._identity_reason(observation, max_age_ms=max_age_ms)
        position = None
        if reason is None:
            try:
                value = np.asarray(point, dtype=float)
                if value.shape != (2,) or not np.isfinite(value).all():
                    raise ValueError("Invalid point")
                # The convex support is intentionally conservative: no extrapolation.
                tolerance = _EPS * max(self.source.width, self.source.height) ** 2
                if any(_cross(a, b, value) < -tolerance
                       for a, b in zip(self._support, np.roll(self._support, -1, axis=0))):
                    reason = "outside_calibrated_support"
                else:
                    mapped, _ = _map(self._matrix, value.reshape(1, 2))
                    position = (float(mapped[0, 0]), float(mapped[0, 1]))
            except (ValueError, TypeError, OverflowError):
                reason = "invalid_or_singular_point"
        return CalibratedPoint("calibrated" if reason is None else "unavailable", position,
                               self.version, self.source.source_id,
                               observation.received_at_ms if isinstance(observation, ObservationIdentity) and _positive_integer(observation.received_at_ms) else None,
                               reason, self.fit_max_error_m, self.reference_uncertainty_m)

    def estimate_speed(self, previous: TrackObservation, current: TrackObservation, *,
                       max_age_ms: int, max_interval_ms: int) -> SpeedEstimate:
        """Estimate bottom-centre displacement using PC receive-time observations.

        Receive jitter and reference/box uncertainty are not measured here; the
        result explicitly retains its time basis and unknown full uncertainty.
        """
        reason = None
        if not _positive_integer(max_interval_ms):
            reason = "invalid_interval_limit"
        elif (not isinstance(previous, TrackObservation) or not isinstance(current, TrackObservation)
              or previous.state != "observed" or current.state != "observed"):
            reason = "track_not_observed"
        elif not previous.track_id or previous.track_id != current.track_id or previous.label != current.label:
            reason = "track_changed"
        elif (not isinstance(previous.observation, ObservationIdentity)
              or not isinstance(current.observation, ObservationIdentity)):
            reason = "invalid_observation_interval"
        elif (previous.observed_at_ms != previous.observation.received_at_ms
              or current.observed_at_ms != current.observation.received_at_ms
              or current.observation.frame_number <= previous.observation.frame_number
              or not 0 < current.observed_at_ms-previous.observed_at_ms <= max_interval_ms):
            reason = "invalid_observation_interval"
        if reason is not None:
            return SpeedEstimate("unavailable", None, None, None, self.version, reason)
        points = []
        for track in (previous, current):
            try:
                x1, y1, x2, y2 = track.box
                if (not all(isfinite(value) for value in track.box)
                        or not 0 <= x1 < x2 <= track.observation.width
                        or not 0 <= y1 < y2 <= track.observation.height):
                    raise ValueError("Invalid observed box")
                point = self.project(track.observation, ((x1+x2)/2, y2), max_age_ms=max_age_ms)
            except (ValueError, TypeError):
                return SpeedEstimate("unavailable", None, None, None, self.version, "invalid_observed_box")
            if point.state != "calibrated":
                return SpeedEstimate("unavailable", None, None, None, self.version, point.reason)
            points.append(point.position_m)
        elapsed = current.observed_at_ms-previous.observed_at_ms
        distance = hypot(points[1][0]-points[0][0], points[1][1]-points[0][1])
        speed = distance / elapsed * 3600
        if not isfinite(speed):
            return SpeedEstimate("unavailable", None, None, None, self.version, "nonfinite_speed")
        return SpeedEstimate("estimated", speed, distance, elapsed, self.version, None)

    def image_point(self, observation: ObservationIdentity, ground_point, *, max_age_ms: int):
        """Inverse-map a ground point only within the same valid reference support."""
        if self._identity_reason(observation, max_age_ms=max_age_ms):
            return None
        try:
            point = np.asarray(ground_point, dtype=float)
            if point.shape != (2,) or not np.isfinite(point).all():
                return None
            mapped, _ = _map(self._inverse, point.reshape(1, 2))
            image = tuple(float(value) for value in mapped[0])
            if self.project(observation, image, max_age_ms=max_age_ms).state != "calibrated":
                return None
            return image
        except (TypeError, ValueError, OverflowError):
            return None

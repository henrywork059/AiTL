"""Deterministic OT03 geometry/timestamp tests; reference coordinates are synthetic."""
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/pc-studio/backend"))
from app.services.experimental_tracker import TrackObservation
from app.services.observation_identity import ObservationIdentity
from app.services.tracking_calibration import PlanarCalibration


def main():
    now = [2500]
    valid = [True]
    source = ObservationIdentity("camera_a", 1, 1000, 640, 480, "esp32_stream", 3, 4, 5)
    image = [(100, 100), (500, 100), (500, 400), (100, 400), (300, 250)]
    ground = [(0, 0), (40, 0), (40, 30), (0, 30), (20, 15)]

    def create(**changes):
        arguments = dict(version="synthetic-v1", image_points=image, ground_points_m=ground,
                         valid_until_ms=10000, max_reprojection_error_m=1e-7,
                         max_reprojection_error_px=1e-5,
                         observation_validator=lambda _: valid[0], clock_ms=lambda: now[0],
                         reference_uncertainty_m=.12)
        arguments.update(changes)
        return PlanarCalibration.from_reference_points(source, **arguments)

    def rejected(**changes):
        try:
            create(**changes)
            raise AssertionError("Invalid calibration accepted")
        except ValueError:
            pass

    calibration = create()
    sample = replace(source, frame_number=2, received_at_ms=2000)
    point = calibration.project(sample, (300, 250), max_age_ms=1000)
    assert point.state == "calibrated"
    np.testing.assert_allclose(point.position_m, (20, 15), atol=1e-7)
    assert point.calibration_version == "synthetic-v1" and point.reference_uncertainty_m == .12
    assert point.uncertainty_m is None  # A fit residual is not physical accuracy.
    assert calibration.project(sample, (50, 250), max_age_ms=1000).reason == "outside_calibrated_support"
    assert calibration.project(sample, (float("nan"), 250), max_age_ms=1000).state == "unavailable"
    assert calibration.project(sample, (500, 400), max_age_ms=1000).state == "calibrated"

    def track(stamp, number, box, **changes):
        item = TrackObservation("car:1", "observed", box, "car", stamp,
                                replace(source, frame_number=number, received_at_ms=stamp))
        return replace(item, **changes)

    first = track(2000, 2, (180, 180, 220, 200))
    second = track(2500, 3, (230, 180, 270, 200))
    speed = calibration.estimate_speed(first, second, max_age_ms=1000, max_interval_ms=1000)
    assert speed.state == "estimated" and speed.uncertainty_kmh is None
    assert speed.time_basis == "pc_received_at_ms"
    assert abs(speed.speed_kmh-36) < 1e-6 and abs(speed.distance_m-5) < 1e-7
    assert speed.elapsed_ms == 500
    stopped = replace(second, box=first.box)
    assert abs(calibration.estimate_speed(first, stopped, max_age_ms=1000, max_interval_ms=1000).speed_kmh) < 1e-6
    for state in ("predicted", "missing", "expired"):
        assert calibration.estimate_speed(first, replace(second, state=state),
                                          max_age_ms=1000, max_interval_ms=1000).reason == "track_not_observed"
    assert calibration.estimate_speed(first, replace(second, track_id="car:2"),
                                      max_age_ms=1000, max_interval_ms=1000).reason == "track_changed"
    assert calibration.estimate_speed(first, replace(second, observed_at_ms=2000),
                                      max_age_ms=1000, max_interval_ms=1000).reason == "invalid_observation_interval"
    assert calibration.estimate_speed(first, second, max_age_ms=1000, max_interval_ms=100).state == "unavailable"
    assert calibration.estimate_speed(second, first, max_age_ms=1000, max_interval_ms=1000).state == "unavailable"
    outside = replace(second, box=(10, 10, 30, 30))
    assert calibration.estimate_speed(first, outside, max_age_ms=1000, max_interval_ms=1000).reason == "outside_calibrated_support"

    for field, value in (("source_id", "camera_b"), ("session_generation", 4),
                         ("source_epoch", 6), ("mode_generation", 7),
                         ("width", 1280), ("height", 720), ("provenance", "simulation")):
        wrong = replace(sample, **{field: value})
        assert calibration.project(wrong, (300, 250), max_age_ms=1000).reason == "source_changed"
    assert calibration.project(replace(sample, frame_number=0), (300, 250), max_age_ms=1000).reason == "invalid_observation"
    assert calibration.project(replace(sample, source_epoch=True), (300, 250), max_age_ms=1000).reason == "invalid_observation"
    assert calibration.project(None, (300, 250), max_age_ms=1000).received_at_ms is None
    assert calibration.estimate_speed(first, replace(second, observation=None), max_age_ms=1000, max_interval_ms=1000).state == "unavailable"
    valid[0] = False
    assert calibration.project(sample, (300, 250), max_age_ms=1000).reason == "observation_retired"
    valid[0] = True
    now[0] = 1900
    assert calibration.project(sample, (300, 250), max_age_ms=1000).reason == "stale_or_future_observation"
    now[0] = 4000
    assert calibration.project(sample, (300, 250), max_age_ms=1000).reason == "stale_or_future_observation"
    now[0] = 11000
    assert calibration.project(sample, (300, 250), max_age_ms=10000).reason == "calibration_expired"
    now[0] = 2500
    assert calibration.project(replace(sample, received_at_ms=500), (300, 250), max_age_ms=5000).reason == "before_calibration"
    calibration.invalidate()
    assert calibration.project(sample, (300, 250), max_age_ms=1000).reason == "calibration_retired"

    mirror = create(ground_points_m=[(40, 0), (0, 0), (0, 30), (40, 30), (20, 15)])
    np.testing.assert_allclose(mirror.project(sample, (200, 250), max_age_ms=1000).position_m, (30, 15), atol=1e-7)
    invalid_clock = create()
    invalid_clock._clock = lambda: (_ for _ in ()).throw(RuntimeError("clock unavailable"))
    assert invalid_clock.project(sample, (200, 250), max_age_ms=1000).reason == "invalid_timestamp"

    # Known projective mapping, independent of the fit implementation.
    projective_image = [(0, 0), (640, 0), (640, 480), (0, 480), (320, 240), (160, 120)]

    def known(x, y):
        return ((.08*x+.01*y+5)/(.0004*x+.0002*y+1),
                (.005*x+.06*y-2)/(.0004*x+.0002*y+1))

    projective_ground = [known(x, y) for x, y in projective_image]
    projective = create(image_points=projective_image, ground_points_m=projective_ground)
    np.testing.assert_allclose(projective.project(sample, (200, 170), max_age_ms=1000).position_m,
                               known(200, 170), atol=1e-7)
    assert projective.fit_max_error_m < 1e-7 and projective.fit_max_error_px < 1e-5
    # No guessed scale, collinear/duplicate/folded support or inconsistent fifth pair.
    rejected(image_points=image[:3], ground_points_m=ground[:3])
    rejected(image_points=[(100, 100), (200, 100), (300, 100), (400, 100)], ground_points_m=ground[:4])
    rejected(image_points=image[:4], ground_points_m=[(0, 0), (1, 1), (2, 2), (3, 3)])
    rejected(image_points=image[:4], ground_points_m=[(0, 0), (10, 10), (0, 10), (10, 0)])
    rejected(image_points=image[:4]+[image[0]], ground_points_m=ground)
    rejected(ground_points_m=ground[:4]+[(30, 20)])
    rejected(image_points=[(-1, 100)]+image[1:])
    rejected(ground_points_m=[(float("inf"), 0)]+ground[1:])
    rejected(version="")
    rejected(max_reprojection_error_m=0)
    rejected(max_reprojection_error_px=float("nan"))
    rejected(reference_uncertainty_m=-1)
    rejected(valid_until_ms=1000)
    rejected(observation_validator=lambda _: False)
    try:
        PlanarCalibration()
        raise AssertionError("Calibration invented without references")
    except TypeError:
        pass
    print("[PASS] synthetic affine/projective metre mapping, bounded support and explicit residual tolerances")
    print("[PASS] calibrated observed-only speed, stationary zero, unknown uncertainty and invalid timestamp/gap rejection")
    print("[PASS] camera/dimension/generation binding, retirement/expiry and degenerate/ambiguous reference rejection")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

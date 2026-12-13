"""Actual registry/scheduler/adapter integration, without optional ML packages.

Use --real for an additional local trial with genuine spawned ByteTrack workers;
its detector inputs and camera transport remain explicitly synthetic fixtures.
"""
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from types import SimpleNamespace
from unittest.mock import patch
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps/pc-studio/backend"))
from app.services import remote_camera_manager as rcm
from app.services import multi_camera_inference as mci
from app.services.camera_frames import CameraFrameService
from app.services.experimental_tracking import ExperimentalTrackingService
from app.services.experimental_tracker import ClassSeparatedByteTrackEngine
from test_remote_camera_multi import FakeSession, jpeg


class Engine:
    def __init__(self):
        self.closed = False
        self.calls = []
    def update(self, detections):
        self.calls.append(tuple(detections))
        return [(index, f"{item.label}:{index}") for index, item in enumerate(detections)]
    def close(self):
        self.closed = True


def detector(frame, **kwargs):
    return {"source_id": frame.source_id, "source_frame_number": frame.frame_number,
        "timestamp_ms": frame.received_at_ms, "image_width": frame.width, "image_height": frame.height,
        "detections": [{"class_name": "car", "confidence": .9, "box_xyxy": [2, 2, 14, 20]},
                       {"class_name": "person", "confidence": .9, "box_xyxy": [24, 2, 30, 25]}]}


def main(real=False):
    now = [int(time.time() * 1000)]
    frames = CameraFrameService()
    created = []
    def factory():
        engine = ClassSeparatedByteTrackEngine(timeout=30) if real else Engine()
        created.append(engine)
        return engine
    assignments = {f"cam_{letter}": "junction" for letter in "abcd"}
    resolve = lambda source: {"intersection_id": assignments.get(source), "source_mapping_matched": source in assignments}
    with TemporaryDirectory() as directory, patch.object(rcm, "camera_frame_service", frames):
        manager = rcm.RemoteCameraManager(registry_path=Path(directory)/"registry.json", session_factory=FakeSession)
        # Real worker startup is deliberately not scored against a 5s budget;
        # this functional trial uses a controlled synthetic acquisition clock.
        manager._now_ms = lambda: now[0]
        for index, letter in enumerate("abcd"):
            source = "cam_"+letter
            manager.save_profile(source_id=source, host=f"192.168.1.{81+index}")
            manager.connect(source_id=source, host=f"192.168.1.{81+index}")
            manager.start_stream(settings=dict(rcm.DEFAULT_CAMERA_SETTINGS))
            manager._sessions[source].emit(1, jpeg(60+index))
        tracking = ExperimentalTrackingService(manager, enabled=True, clock_ms=lambda:now[0],
            engine_factory=factory, intersection_resolver=resolve)
        try:
            inputs = manager.inference_inputs()
            assert len(inputs) == 4
            tracking.prepare(inputs, ("fixture", .5))
            for frame, token in inputs:
                assert tracking.submit(frame, token, detector(frame), ("fixture", .5))
            tracking.drain()
            assert len(created) == 4
            for source in assignments:
                result = tracking.result(source)
                assert result["state"] == "current", result
                assert len(result["tracks"]) == 2 and all(t["state"] == "observed" for t in result["tracks"])
                assert all(t["observation"]["source_id"] == source for t in result["tracks"])
                assert result["authoritative"] is False and result["physical_output_allowed"] is False
            assert len({id(t) for t in tracking._scheduler._trackers.values()}) == 4
            # Duplicate observations cannot advance tracker state or emit twice.
            assert not tracking.submit(*inputs[0], detector(inputs[0][0]), ("fixture", .5))
            old_frame, old_token = inputs[-1]
            manager.stop_stream()
            assert not manager.observation_is_current(old_frame.source_id, old_token, old_frame.received_at_ms)
            assert tracking.result(old_frame.source_id)["state"] == "expired"
            now[0] += 1
            manager.start_stream(settings=dict(rcm.DEFAULT_CAMERA_SETTINGS))
            manager._sessions["cam_d"].emit(2, jpeg(63))
            fresh = manager.inference_inputs()
            tracking.prepare(fresh, ("fixture", .5))
            assert not tracking.submit(old_frame, old_token, detector(old_frame), ("fixture", .5))
            frame, token = next(item for item in fresh if item[0].source_id == "cam_d")
            assert tracking.submit(frame, token, detector(frame), ("fixture", .5))
            tracking.drain()
            assert tracking.result("cam_d")["state"] == "current"
            # Reassignment invalidates even an otherwise-current registry token.
            assignments["cam_d"] = "other_junction"
            assert tracking.result("cam_d")["state"] == "expired"
            now[0] += 5001
            assert tracking.result("cam_a")["state"] == "expired"
            tracking.prepare(manager.inference_inputs(), ("fixture", .5))
            assert tracking._scheduler.diagnostics()["active_cameras"] == 0
            print("[PASS] actual registry retirement/reconnect, four independent trackers, replay/expiry/reassignment")
        finally:
            tracking.clear()
        if real:
            assert all(engine._closed for engine in created)
            print("[PASS] actual Windows ByteTrack processes integrated with real registry/scheduler; synthetic detections, no accuracy/performance qualification")
            return 0

        # The production worker shares inference and leaves all control-facing
        # raw detections untouched, including when one camera's detector fails.
        now[0] += 1
        for index, letter in enumerate("abcd"):
            manager._sessions["cam_"+letter].emit(3, jpeg(70+index))
        isolated = ExperimentalTrackingService(manager, enabled=True, clock_ms=lambda:now[0],
            engine_factory=factory, intersection_resolver=resolve)
        worker = mci.MultiCameraInferenceService(tracking_service=isolated)
        snapshots = []
        calls = []
        def predict(frame, **kwargs):
            calls.append(frame.source_id)
            if frame.source_id == "cam_c":
                raise RuntimeError("synthetic camera inference failure")
            return detector(frame)
        worker._stop.wait = lambda timeout: worker._stop.set()
        with ExitStack() as patches:
            patches.enter_context(patch.object(mci, "remote_camera_manager", manager))
            patches.enter_context(patch.object(mci, "camera_frame_service", frames))
            patches.enter_context(patch.object(mci, "inference_service", SimpleNamespace(status=lambda:{"active_model_id":"fixture"}, detect_frame=predict)))
            patches.enter_context(patch.object(mci, "runtime_settings_service", SimpleNamespace(get=lambda:{"default_confidence":.5,"inference_interval_ms":100})))
            patches.enter_context(patch.object(mci, "crosswalk_signal_service", SimpleNamespace(ingest_camera_results=lambda snapshot, **kwargs:snapshots.append(snapshot))))
            worker._run()
            assert sorted(calls) == sorted(assignments)
            assert isolated.result("cam_c")["state"] == "unavailable"
            for source in ("cam_a", "cam_b", "cam_d"):
                assert isolated.result(source)["state"] == "current"
                assert worker.result(source)["experimental_tracking"]["state"] == "current"
            assert all("experimental_tracking" not in item for item in snapshots[-1].values())
            assert all("track_id" not in detection for item in snapshots[-1].values() if item["frame"] for detection in item["frame"]["detections"])
            worker.reset_experimental_tracking()
            assert not isolated._results
            off = mci.MultiCameraInferenceService()
            assert not off._experimental.enabled
            assert "experimental_tracking" not in off.result("cam_a")
        print("[PASS] shared inference once per source, camera failure isolation, no control/legacy payload mutation, opt-in only")

        # Real registry retirement while the tracker callback is still running.
        now[0] += 1
        manager._sessions["cam_a"].emit(4, jpeg(80))
        entered, release = Event(), Event()
        class Slow(Engine):
            def update(self, detections):
                entered.set()
                assert release.wait(3)
                return super().update(detections)
        race = ExperimentalTrackingService(manager, enabled=True, clock_ms=lambda:now[0],
            engine_factory=Slow, intersection_resolver=resolve)
        snapshot = manager.inference_inputs()
        race.prepare(snapshot, ("fixture", .5))
        frame, token = next(item for item in snapshot if item[0].source_id == "cam_a")
        assert race.submit(frame, token, detector(frame), ("fixture", .5))
        thread = Thread(target=race.drain)
        thread.start()
        try:
            assert entered.wait(3)
            manager.select("cam_a")
            manager.disconnect()
            release.set()
            thread.join(3)
            assert not thread.is_alive() and race.result("cam_a")["state"] != "current"
            assert not race._results
        finally:
            release.set()
            thread.join(3)
            race.clear()
        print("[PASS] actual registry rejects in-flight retired callback and closes tracker")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(real="--real" in sys.argv))

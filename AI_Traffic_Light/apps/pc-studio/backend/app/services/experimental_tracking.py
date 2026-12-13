"""Opt-in per-camera shadow tracking; never an input to traffic permissions.

The existing multi-camera inference worker supplies its registry snapshot and
detector output. This owner creates no model, camera state, polling loop or file.
"""
from __future__ import annotations

from dataclasses import asdict
import os
from threading import RLock
import time

from app.services.experimental_tracking_scheduler import ExperimentalScheduler
from app.services.observation_identity import ObservationIdentity
from app.services.tracking_motion_analytics import CalibrationCatalog, MotionAnalytics


class ExperimentalTrackingService:
    def __init__(self, registry, *, enabled=None, clock_ms=None, engine_factory=None,
                 intersection_resolver=None, max_cameras=16, max_age_ms=5000,
                 calibration_path=None):
        self.enabled = (os.environ.get("MESH_EXPERIMENTAL_TRACKING") == "1") if enabled is None else bool(enabled)
        self.registry = registry
        self.clock = clock_ms or (lambda: int(time.time() * 1000))
        self.max_age = max_age_ms
        self.max_cameras = max_cameras
        self._engine_factory = engine_factory
        self._intersection_resolver = intersection_resolver
        self._lock = RLock()
        self._contexts = {}
        self._results = {}
        self._errors = {}
        self._model = None
        self._revision = 0
        self._analytics = MotionAnalytics(CalibrationCatalog(
            (calibration_path or os.environ.get("MESH_TRACKING_CALIBRATIONS")) if self.enabled else None),
            self._valid, self.clock, max_age_ms)
        self._scheduler = ExperimentalScheduler(self._tracker, self._valid, self.clock,
            enabled=self.enabled, max_cameras=max_cameras, max_age_ms=max_age_ms)

    def _junction(self, source):
        if self._intersection_resolver is None:
            from app.services.intersection_network import intersection_network_service
            resolved = intersection_network_service.resolve_source(source)
        else:
            resolved = self._intersection_resolver(source)
        return resolved.get("intersection_id") if resolved.get("source_mapping_matched") else None

    @staticmethod
    def _scope(observation):
        return (observation.width, observation.height, observation.provenance,
                observation.session_generation, observation.source_epoch, observation.mode_generation)

    def _valid(self, observation):
        with self._lock:
            context = self._contexts.get(observation.source_id)
        return bool(self.enabled and context is not None
            and context["scope"] == self._scope(observation)
            and context["junction"] == self._junction(observation.source_id)
            and 0 <= self.clock() - observation.received_at_ms <= self.max_age
            and self.registry.observation_is_current(observation.source_id, context["token"], observation.received_at_ms))

    def _tracker(self, source):
        from app.services.experimental_tracker import ExperimentalByteTrack, ClassSeparatedByteTrackEngine
        factory = self._engine_factory or ClassSeparatedByteTrackEngine
        return ExperimentalByteTrack(factory, clock_ms=self.clock,
            observation_validator=self._valid, max_gap_ms=self.max_age)

    def clear(self):
        # Retire publication before disposing engines; an in-flight callback can
        # never revive a model/source lifetime which has already been cleared.
        with self._lock:
            self._contexts.clear()
            self._results.clear()
            self._errors.clear()
            self._model = None
            self._revision += 1
            self._analytics.clear()
        self._scheduler.clear()

    def prepare(self, inputs, model_key):
        """Use the *same* inference_inputs() snapshot, without another poll."""
        if not self.enabled:
            return
        if not model_key or model_key[0] is None:
            self.clear()
            return
        if model_key != self._model:
            self.clear()
            self._model = model_key
        contexts = {}
        for frame, token in inputs:
            if len(contexts) >= self.max_cameras:
                break
            if frame.evaluation_only:
                continue
            observation = frame.observation
            if not self.registry.observation_is_current(frame.source_id, token, frame.received_at_ms):
                continue
            contexts[frame.source_id] = {"token": token, "scope": self._scope(observation),
                "junction": self._junction(frame.source_id), "revision": self._revision}
        with self._lock:
            retired = {source for source, context in self._contexts.items()
                       if contexts.get(source) != context}
            self._contexts = contexts
            for source in retired:
                self._results.pop(source, None)
                self._errors.pop(source, None)
                self._analytics.retire(source)
        for source in retired:
            self._scheduler.disconnect(source)
        self._scheduler.prune(set(contexts))

    def submit(self, frame, token, result, model_key):
        if not self.enabled:
            return False
        with self._lock:
            context = self._contexts.get(frame.source_id)
            if not context or context["token"] != token or self._model != model_key:
                return False
        from app.services.experimental_tracker import Detection
        converted = []
        try:
            if not isinstance(result, dict):
                raise ValueError("Detector result unavailable")
            if (result.get("source_id") != frame.source_id
                    or result.get("source_frame_number") != frame.frame_number
                    or result.get("timestamp_ms") != frame.received_at_ms
                    or result.get("image_width") != frame.width or result.get("image_height") != frame.height):
                raise ValueError("Detector observation identity mismatch")
            for item in result["detections"]:
                # This experimental adapter currently supports these two class
                # families only. Other detector classes remain in raw preview.
                if item["class_name"] not in ("car", "person"):
                    continue
                converted.append(Detection(item["class_name"], tuple(item["box_xyxy"]), item["confidence"]))
            accepted = self._scheduler.submit(frame.observation, converted)
        except (KeyError, TypeError, ValueError) as exc:
            self.fail(frame.source_id, exc)
            return False
        return accepted

    def fail(self, source, error):
        if not self.enabled:
            return
        self._scheduler.disconnect(source)
        with self._lock:
            self._results.pop(source, None)
            self._analytics.retire(source)
            if source in self._contexts:
                self._errors[source] = str(error)[:200]

    def drain(self):
        if not self.enabled:
            return
        # One latest pending observation per active source, one turn each. A
        # failed source is retired by the scheduler and cannot stop its peers.
        for _ in range(self.max_cameras):
            completed = self._scheduler.process_next()
            if completed is None:
                if self._scheduler.diagnostics()["pending_cameras"]:
                    continue
                break
            observation, tracks = completed
            with self._lock:
                context = self._contexts.get(observation.source_id)
                if not context or not self._valid(observation):
                    continue
                self._results[observation.source_id] = (observation, context.copy(), tuple(tracks))
                self._errors.pop(observation.source_id, None)
                try:
                    self._analytics.update(observation, tracks, context["junction"])
                except (ValueError, TypeError, ArithmeticError):
                    # Optional analytics cannot revoke a valid tracker result.
                    self._analytics.retire(observation.source_id)
        errors = self._scheduler.diagnostics()["errors"]
        with self._lock:
            for source, error in errors.items():
                if source in self._contexts:
                    self._results.pop(source, None)
                    self._analytics.retire(source)
                    self._errors[source] = error

    def result(self, source):
        payload = {"enabled": self.enabled, "experimental": True, "algorithm": "ByteTrack",
                   "authoritative": False, "physical_output_allowed": False, "supported_classes": ["car", "person"], "tracks": []}
        if not self.enabled:
            return {**payload, "state": "disabled"}
        with self._lock:
            stored = self._results.get(source)
            error = self._errors.get(source)
            model = self._model
        if error:
            return {**payload, "state": "unavailable", "error": error}
        if stored is None:
            return {**payload, "state": "unavailable"}
        observation, context, tracks = stored
        if not self._valid(observation):
            self._scheduler.disconnect(source)
            with self._lock:
                self._results.pop(source, None)
                self._analytics.retire(source)
            return {**payload, "state": "expired"}
        with self._lock:
            if context != self._contexts.get(source) or model != self._model:
                return {**payload, "state": "unavailable"}
            analytics = self._analytics.result(source)
        return {**payload, "state": "current", "model_id": model[0],
            "source_id": source, "observation": asdict(observation),
            "frame_age_ms": self.clock() - observation.received_at_ms,
            "intersection_id": context["junction"], "tracks": [asdict(track) for track in tracks],
            "analytics": analytics}

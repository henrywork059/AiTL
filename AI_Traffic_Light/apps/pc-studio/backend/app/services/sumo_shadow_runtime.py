"""Opt-in asynchronous shadow observation; never supplies live control or detections."""
from __future__ import annotations

from base64 import b64encode
from collections import deque
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Condition, Lock, Thread
import logging
import time

from app.services.sumo_shadow_adapter import SumoShadowAdapter
from app.services.sumo_shadow_fixture import PHASES, generate_controlled_fixture
from app.services.sumo_shadow_process import LibsumoSession
from app.services.sumo_lane_scenarios import generate_lane_fixture


class GeneratedSession(LibsumoSession):
    def __init__(self, seed: int, *, lane_scenario: bool = False, density: str | None = None, geometry: str = 'standard'):
        if lane_scenario and (density is not None or geometry != 'standard'):
            raise ValueError('Density preset is only supported for the controlled fixture')
        self._temp = TemporaryDirectory(prefix='mesh-shadow-')
        root = Path(self._temp.name)
        try:
            if lane_scenario:
                generate_lane_fixture(root, seed)
            else:
                generate_controlled_fixture(root, density=density, geometry=geometry)
            super().__init__(root, seed, controlled=True, lane_scenario=lane_scenario)
        except BaseException:
            self._temp.cleanup()
            raise

    @property
    def network_path(self) -> Path:
        return Path(self._temp.name) / 'network.xml'

    def close(self) -> None:
        try:
            super().close()
        finally:
            self._temp.cleanup()


class ShadowRuntime:
    """Single worker owns native I/O; camera owner enqueues only committed phases.

    Four 50 ms legacy steps make one 200 ms shadow step. Mixed phases grant
    all-red. A failed/overloaded generation is invalidated rather than skipping
    steps. Reset/stop invalidate publication immediately, then reap asynchronously.
    """
    def __init__(self, factory=GeneratedSession, *, max_backlog: int = 100,
                 max_startup_backlog: int | None = None, projection_enabled: bool = False):
        self._factory = factory
        self._projection_enabled = projection_enabled
        self._projection = None
        self._projection_lock = Lock()
        self._frame_cache = None
        self._snapshot_received_at_ms = None
        self._max_backlog = max_backlog
        # The two netconvert calls and child handshake each allow 15 s.
        # Retain bounded startup phase history without weakening steady-state overload protection.
        self._max_startup_backlog = max_backlog * 3 if max_startup_backlog is None else max_startup_backlog
        if max_backlog < 1 or self._max_startup_backlog < max_backlog:
            raise ValueError('Invalid shadow backlog limits')
        self._startup_deadline = None
        self._cv = Condition()
        self._events = deque()
        self._generation = 0
        self._thread: Thread | None = None
        self._closed = False
        self._state = 'idle'
        self._reason = None
        self._snapshot = None
        self._permission = None
        self._phases = []
        self._legacy_steps = 0
        self._requested_phase = None

    def _invalidate_locked(self, state: str, reason=None) -> None:
        self._generation += 1
        self._events.clear()
        self._phases.clear()
        self._snapshot = self._permission = self._requested_phase = None
        self._projection = None
        self._frame_cache = None
        self._snapshot_received_at_ms = None
        self._legacy_steps = 0
        self._state, self._reason = state, reason
        self._startup_deadline = None

    def _fail_locked(self, reason: str) -> None:
        self._invalidate_locked('unavailable', reason)
        self._events.append((self._generation, 'stop', None))
        self._cv.notify()

    def _startup_expired_locked(self) -> bool:
        return (self._state == 'starting' and self._startup_deadline is not None
                and time.monotonic() >= self._startup_deadline)

    def reset(self, seed: int) -> None:
        with self._cv:
            if self._closed:
                return
            self._invalidate_locked('starting')
            self._startup_deadline = time.monotonic() + 75.0
            if self._thread is None:
                self._thread = Thread(target=self._run, name='mesh-sumo-shadow', daemon=True)
                try:
                    self._thread.start()
                except Exception:
                    self._thread = None
                    self._invalidate_locked('unavailable', 'worker_start_failed')
                    return
            self._events.append((self._generation, 'reset', seed))
            self._cv.notify()

    def observe(self, phase: str) -> None:
        with self._cv:
            if self._state not in ('starting', 'running') or self._closed:
                return
            if self._startup_expired_locked():
                self._fail_locked('startup_timeout')
                return
            self._legacy_steps += 1
            self._phases.append(phase if phase in PHASES else 'all_red')
            if len(self._phases) != 4:
                return
            permission = self._phases[0] if len(set(self._phases)) == 1 else 'all_red'
            self._phases.clear()
            limit = self._max_startup_backlog if self._state == 'starting' else self._max_backlog
            if len(self._events) >= limit:
                self._fail_locked('backlog_exceeded')
            else:
                self._events.append((self._generation, 'step', permission))
                self._cv.notify()

    def stop(self) -> None:
        with self._cv:
            if self._closed:
                return
            self._invalidate_locked('idle')
            if self._thread is not None:
                self._events.append((self._generation, 'stop', None))
                self._cv.notify()

    def close(self) -> None:
        with self._cv:
            self._closed = True
            self._invalidate_locked('idle')
            thread = self._thread
            if thread is not None:
                self._events.append((self._generation, 'close', None))
                self._cv.notify()
        if thread is not None:
            thread.join(timeout=60)
            if thread.is_alive():
                raise RuntimeError('Shadow worker did not stop')

    def status(self) -> dict:
        with self._cv:
            snap = self._snapshot
            result = {'status': self._state, 'reason': self._reason,
                      'provenance': 'synthetic_sumo_shadow', 'generation': self._generation,
                      'legacy_steps': self._legacy_steps, 'pending_steps': sum(event[1] == 'step' for event in self._events),
                      'queue_limit': self._max_startup_backlog if self._state == 'starting' else self._max_backlog,
                      'requested_phase': self._requested_phase,
                      'applied_permission': self._permission}
        result['snapshot'] = None if snap is None else {
            'seed': snap.seed, 'tick': snap.tick, 'time_s': snap.time_s,
            'agents': [dict(asdict(a), id=a.id) for a in snap.agents]}
        return result

    def _cached_publisher(self, generation, snap, projection, received_at_ms):
        """Called only under the encoder lock; cache exactly one current tick."""
        with self._cv:
            cached = self._frame_cache
            if cached is not None and cached[0] == generation and cached[1] is snap:
                return cached[2]
        # Lazy import avoids importing CameraFrameService during module setup.
        from app.services.sumo_frame_publisher import NativeFramePublisher
        publisher = NativeFramePublisher()
        publisher.begin(generation)
        meta, pixels = projection.render_pixels(snap)
        publisher.prepare(meta, pixels, received_at_ms=received_at_ms, transfer_owned=True)
        with self._cv:
            if generation != self._generation or self._snapshot is not snap or self._state != "running":
                return None
            self._frame_cache = (generation, snap, publisher)
        return publisher

    def projection_frame(self, source_id: str, *, generation: int, tick: int):
        """Exact current diagnostic observation only; no fallback to another tick."""
        if not self._projection_enabled:
            return None
        with self._cv:
            snap, projection = self._snapshot, self._projection
            received_at_ms = self._snapshot_received_at_ms
            if (self._state != "running" or generation != self._generation or
                    snap is None or snap.tick != tick or projection is None):
                return None
        if not self._projection_lock.acquire(blocking=False):
            return None
        try:
            publisher = self._cached_publisher(generation, snap, projection, received_at_ms)
            frame = None if publisher is None else publisher.frame_for(source_id)
        except Exception:
            return None
        finally:
            self._projection_lock.release()
        with self._cv:
            if generation != self._generation or self._snapshot is not snap or self._state != "running":
                return None
            return frame

    def projection_bundle(self, *, scene_only: bool = False) -> dict:
        """Read one coherent generation-scoped diagnostic snapshot; never step."""
        if not self._projection_enabled:
            return {"status": "disabled", "provenance": "synthetic_sumo_projection", "snapshot": None}
        with self._cv:
            generation = self._generation
            snap, projection = self._snapshot, self._projection
            received_at_ms = self._snapshot_received_at_ms
            state, reason = self._state, self._reason
        empty = {"status": state, "provenance": "synthetic_sumo_projection",
                 "generation": generation, "snapshot": None, "reason": reason}
        if snap is None or projection is None or state != "running":
            return empty
        if scene_only:
            try:
                bundle = {**empty, "snapshot": {**projection.scene(snap), "received_at_ms": received_at_ms}}
            except Exception:
                bundle = {**empty, "status": "unavailable"}
        else:
            if not self._projection_lock.acquire(blocking=False):
                return {**empty, "status": "busy"}
            try:
                from app.services.sumo_projection import export_csv, VIEW_FLIPS
                publisher = self._cached_publisher(generation, snap, projection, received_at_ms)
                if publisher is None:
                    bundle = {**empty, "status": "busy"}
                else:
                    meta = {**projection.metadata(snap), "received_at_ms": received_at_ms}
                    bundle = {**empty, "snapshot": meta,
                              "views_png_base64": {sid: b64encode(publisher.frame_for(sid).content).decode("ascii") for sid in VIEW_FLIPS},
                              "agents_csv": export_csv(meta)}
            except Exception:
                bundle = {**empty, "status": "unavailable"}
            finally:
                self._projection_lock.release()
        with self._cv:
            if generation != self._generation or self._state != "running":
                return {"status": self._state, "provenance": "synthetic_sumo_projection",
                        "generation": self._generation, "snapshot": None, "reason": self._reason}
            if self._snapshot is not snap:
                return {**empty, "status": "busy"}
        return bundle

    def _run(self) -> None:
        session = None
        projection = None
        # The wrapped factory captures the session without sharing native handles.
        def factory(seed):
            nonlocal session
            session = self._factory(seed)
            return session
        adapter = SumoShadowAdapter(factory)
        while True:
            with self._cv:
                self._cv.wait_for(lambda: bool(self._events))
                generation, action, arg = self._events.popleft()
            try:
                if action in ('stop', 'close'):
                    adapter.shutdown()
                    session = None
                    projection = None
                    if action == 'close':
                        return
                    continue
                if action == 'reset':
                    snap = adapter.reset(seed=arg)
                    projection = None
                    if self._projection_enabled:
                        from app.services.sumo_projection import NativeProjection, Projection
                        projection = NativeProjection(Projection.load(session.network_path), generation)
                    permission = None
                else:
                    if session is None:
                        raise RuntimeError('Missing shadow session')
                    session.set_phase(arg)
                    snap = adapter.step()
                    permission = session.last_permission
                with self._cv:
                    if generation == self._generation:
                        if self._startup_expired_locked():
                            self._fail_locked('startup_timeout')
                            continue
                        # Drain startup observations in FIFO order before exposing any scene.
                        # The adapter retains the unpublished snapshot and advances normally.
                        if self._state == 'starting' and self._events:
                            continue
                        self._startup_deadline = None
                        self._snapshot, self._permission = snap, permission
                        self._snapshot_received_at_ms = time.time_ns() // 1_000_000
                        self._frame_cache = None
                        self._projection = projection
                        self._requested_phase = arg if action == 'step' else None
                        self._state = 'running'
            except Exception:
                logging.getLogger(__name__).exception("SUMO shadow worker failed during %s", action)
                try:
                    adapter.shutdown()
                except Exception:
                    pass
                session = None
                with self._cv:
                    if generation == self._generation:
                        self._invalidate_locked('unavailable', 'engine_failure')
                if action == 'close':
                    return

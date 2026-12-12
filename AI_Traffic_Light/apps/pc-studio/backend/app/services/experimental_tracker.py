"""Opt-in experimental tracker contract and isolated ByteTrack adapters.

No controller, persistence, event or counting interface; legacy remains default.
Third-party Ultralytics code is an optional external dependency (AGPL-3.0).
"""
from __future__ import annotations
from collections import OrderedDict
from dataclasses import dataclass
from typing import Literal
from math import isfinite
import multiprocessing
from typing import Protocol, Callable

from app.services.observation_identity import ObservationIdentity

@dataclass(frozen=True)
class Detection:
    label: str
    box: tuple[float, float, float, float]
    confidence: float

@dataclass(frozen=True)
class TrackObservation:
    track_id: str
    state: Literal["observed", "predicted", "missing", "expired"]
    box: tuple[float, float, float, float]
    label: str
    observed_at_ms: int
    observation: ObservationIdentity

class Tracker(Protocol):
    def update(self, observation: ObservationIdentity, detections: list[Detection]) -> tuple[TrackObservation, ...]: ...
    def reset(self) -> None: ...

class ExperimentalByteTrack:
    """Strictly scoped, ephemeral tracker. Engine returns (detection index, local track id).

    `missing` carries the last observed box and its original timestamp. It is not a
    prediction and must never be interpreted as an observed counting event.
    """
    def __init__(self, engine_factory: Callable, *, clock_ms: Callable[[], int], observation_validator: Callable[[ObservationIdentity], bool], max_gap_ms: int = 5000, max_tracks: int = 256):
        if not 1 <= max_gap_ms <= 60000 or not 1 <= max_tracks <= 4096: raise ValueError('invalid limits')
        self.factory=engine_factory; self.clock_ms=clock_ms; self.observation_validator=observation_validator; self.max_gap_ms=max_gap_ms; self.max_tracks=max_tracks
        self._engine=None; self._scope=None; self._last=None; self._active={}; self._motion={}; self._watermarks=OrderedDict()
    def reset(self):
        engine, self._engine = self._engine, None
        self._scope=None; self._last=None; self._active.clear(); self._motion.clear()
        if engine is not None and hasattr(engine,'close'):
            engine.close()
    def update(self, observation: ObservationIdentity, detections: list[Detection]) -> tuple[TrackObservation, ...]:
        if not isinstance(observation,ObservationIdentity) or not observation.source_id or observation.frame_number < 1 or observation.received_at_ms < 1 or observation.width < 1 or observation.height < 1:
            raise ValueError('invalid observation')
        if not self.observation_validator(observation): raise ValueError('retired observation')
        if not 0 <= self.clock_ms()-observation.received_at_ms <= self.max_gap_ms: raise ValueError('stale or future observation')
        if len(detections)>self.max_tracks: raise ValueError('too many detections')
        for d in detections:
            if not isinstance(d,Detection) or d.label not in ('car','person') or len(d.box)!=4 or not all(isfinite(v) for v in (*d.box,d.confidence)) or not 0<=d.confidence<=1:
                raise ValueError('invalid detection')
            x1,y1,x2,y2=d.box
            if not (0<=x1<x2<=observation.width and 0<=y1<y2<=observation.height): raise ValueError('invalid box')
        scope=(observation.source_id,observation.width,observation.height,observation.provenance,
               observation.session_generation,observation.source_epoch,observation.mode_generation)
        sample=(observation.received_at_ms,observation.frame_number)
        prior=self._watermarks.get(observation.source_id)
        if prior is not None and sample[0]<=prior[0]: raise ValueError('duplicate or stale observation')
        if self._scope==scope and self._last is not None:
            if sample[0]<=self._last[0] or sample[1]<=self._last[1]: raise ValueError('duplicate or stale observation')
            if sample[0]-self._last[0]>self.max_gap_ms: self.reset()
        elif self._scope is not None: self.reset()
        if self._engine is None: self._engine=self.factory()
        try:
            assignments=list(self._engine.update(detections))
            indexes=set(); ids=set(); seen={}
            for index,track_id in assignments:
                if not isinstance(index,int) or not 0<=index<len(detections) or index in indexes or not isinstance(track_id,str) or not track_id or track_id in ids: raise ValueError('invalid engine output')
                indexes.add(index);ids.add(track_id);d=detections[index]
                seen[track_id]=TrackObservation(track_id,'observed',d.box,d.label,sample[0],observation)
            expired={k:v for k,v in self._active.items() if sample[0]-v.observed_at_ms>self.max_gap_ms and k not in seen}
            active={k:v for k,v in self._active.items() if sample[0]-v.observed_at_ms<=self.max_gap_ms}
            for k,v in seen.items():
                previous=active.get(k)
                if previous and previous.label==v.label and v.observed_at_ms>previous.observed_at_ms:
                    dt=v.observed_at_ms-previous.observed_at_ms
                    self._motion[k]=tuple((b-a)/dt for a,b in zip(previous.box,v.box))
                else:self._motion.pop(k,None)
            active.update(seen)
            if len(active)>self.max_tracks: raise ValueError('too many tracks')
            for k in expired:self._motion.pop(k,None)
            if not self.observation_validator(observation): raise ValueError('retired observation')
            self._scope=scope;self._last=sample;self._active=active
            self._watermarks[observation.source_id]=sample;self._watermarks.move_to_end(observation.source_id)
            while len(self._watermarks)>256: self._watermarks.popitem(last=False)
            result=list(seen.values())
            for k,v in active.items():
                if k in seen:continue
                elapsed=sample[0]-v.observed_at_ms; velocity=self._motion.get(k)
                if velocity is not None and elapsed<=min(1000,self.max_gap_ms):
                    candidate=tuple(a+b*elapsed for a,b in zip(v.box,velocity))
                    x1,y1,x2,y2=candidate
                    if 0<=x1<x2<=observation.width and 0<=y1<y2<=observation.height:
                        result.append(TrackObservation(k,'predicted',candidate,v.label,v.observed_at_ms,observation));continue
                result.append(TrackObservation(k,'missing',v.box,v.label,v.observed_at_ms,observation))
            result.extend(TrackObservation(k,'expired',v.box,v.label,v.observed_at_ms,observation) for k,v in expired.items())
            return tuple(sorted(result,key=lambda item:item.track_id))
        except Exception:
            self.reset()
            raise

class _ByteTrackInput:
    """Minimal NumPy-backed detections accepted by old and current Ultralytics."""
    def __init__(self, xywh, conf, cls):
        self.xywh=xywh;self.conf=conf;self.cls=cls
    def __len__(self):
        return len(self.conf)
    def __getitem__(self, index):
        return type(self)(self.xywh[index].reshape(-1,4),self.conf[index].reshape(-1),self.cls[index].reshape(-1))


def _create_bytetrack(tracker_class, args, fps):
    # 8.3.x scales track_buffer by frame_rate / 30; 8.4.x removed that
    # constructor argument. Preserve the original effective missed-frame bound.
    from inspect import signature
    if 'frame_rate' in signature(tracker_class).parameters:
        return tracker_class(args,frame_rate=fps)
    args.track_buffer=max(1,int(fps / 30 * args.track_buffer))
    return tracker_class(args)


def _bytetrack_worker(connection, label, fps):
    """A dedicated child owns all Ultralytics global state."""
    try:
        # Importing Ultralytics must never install dependencies in a runtime worker.
        import os
        os.environ["YOLO_AUTOINSTALL"] = "false"
        import numpy as np
        from types import SimpleNamespace
        from ultralytics.trackers.byte_tracker import BYTETracker
        args=SimpleNamespace(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,track_buffer=30,match_thresh=.8,fuse_score=True)
        tracker=_create_bytetrack(BYTETracker,args,fps)
        connection.send(('ready',None))
        while True:
            detections=connection.recv()
            if detections is None:break
            indexes=[i for i,d in enumerate(detections) if d.label==label]
            b=np.asarray([detections[i].box for i in indexes],dtype=float).reshape(-1,4); xywh=b.copy()
            xywh[:,0]=(b[:,0]+b[:,2])/2;xywh[:,1]=(b[:,1]+b[:,3])/2
            xywh[:,2]=b[:,2]-b[:,0];xywh[:,3]=b[:,3]-b[:,1]
            rows=tracker.update(_ByteTrackInput(xywh=xywh,conf=np.asarray([detections[i].confidence for i in indexes]),cls=np.zeros(len(indexes))))
            connection.send(('ok',[(indexes[int(row[7])],str(int(row[4]))) for row in rows]))
    except EOFError:
        pass
    except Exception as exc:
        try:connection.send(('error',f'{type(exc).__name__}: {exc}'))
        except (EOFError,OSError):pass
    finally:connection.close()

class UltralyticsByteTrackEngine:
    """One spawn child per instance; IDs and third-party state never enter the parent.

    The worker target is a backend-qualified module function, so Windows spawn
    does not need to import a command-line script or mutate the parent's tracker.
    """
    def __init__(self, *, label: str, fps: int = 10, timeout: float = 30):
        if label not in ('car','person') or fps<=0 or timeout<=0:
            raise ValueError('invalid configuration')
        self.timeout=timeout
        self._closed=False
        self._started=False
        context=multiprocessing.get_context('spawn')
        self._pipe,child=context.Pipe()
        self._process=context.Process(target=_bytetrack_worker,args=(child,label,fps),daemon=True)
        try:
            self._process.start()
            self._started=True
            child.close()
            self._receive('ready')
        except BaseException:
            child.close()
            self.close()
            raise

    def _receive(self, expected):
        if not self._pipe.poll(self.timeout):
            raise TimeoutError('ByteTrack worker timeout')
        status,data=self._pipe.recv()
        if status!=expected:
            raise RuntimeError(f'ByteTrack worker {status}: {data}')
        return data

    def update(self,detections):
        if self._closed:
            raise RuntimeError('ByteTrack worker is closed')
        self._pipe.send(detections)
        return self._receive('ok')

    def close(self):
        if self._closed:
            return
        try:
            if self._started and self._process.is_alive():
                try:
                    self._pipe.send(None)
                except (OSError,EOFError):
                    pass
                self._process.join(timeout=2)
                if self._process.is_alive():
                    self._process.terminate()
                    self._process.join(timeout=2)
                if self._process.is_alive():
                    self._process.kill()
                    self._process.join(timeout=2)
                if self._process.is_alive():
                    raise RuntimeError('ByteTrack worker did not stop')
            self._process.close()
            self._closed=True
        finally:
            self._pipe.close()


class ClassSeparatedByteTrackEngine:
    """Camera-local engine with independent class workers and unambiguous IDs.

    Lazy workers avoid starting a class process until that class is observed.
    Existing workers still receive empty samples so their lifecycle advances.
    The optional factory permits deterministic tests without Ultralytics.
    """
    def __init__(self, *, fps: int = 10, timeout: float = 30, engine_factory=None):
        if fps<=0 or timeout<=0:
            raise ValueError('invalid configuration')
        self._factory=engine_factory or (lambda label: UltralyticsByteTrackEngine(label=label,fps=fps,timeout=timeout))
        self._engines={}
        self._closed=False

    def update(self,detections):
        if self._closed:
            raise RuntimeError('ByteTrack engines are closed')
        try:
            for label in ('car','person'):
                if label not in self._engines and any(item.label==label for item in detections):
                    self._engines[label]=self._factory(label)
            result=[]
            for label,engine in self._engines.items():
                result.extend((index,f'{label}:{track_id}') for index,track_id in engine.update(detections))
            return result
        except BaseException:
            self.close()
            raise

    def close(self):
        if self._closed:
            return
        self._closed=True
        engines,self._engines=self._engines,{}
        first_error=None
        for engine in engines.values():
            try:
                engine.close()
            except Exception as exc:
                if first_error is None:
                    first_error=exc
        if first_error is not None:
            raise first_error

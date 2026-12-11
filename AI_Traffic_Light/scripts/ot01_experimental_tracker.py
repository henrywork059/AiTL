"""Offline-only tracker contract and experimental ByteTrack adapter.

Not imported by PC Studio. No controller, persistence, event or counting interface.
Third-party Ultralytics code is an optional external dependency (AGPL-3.0).
"""
from __future__ import annotations
from collections import OrderedDict
from dataclasses import dataclass
from typing import Literal
from math import isfinite
from threading import RLock
from pathlib import Path
from typing import Protocol, Callable
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'apps/pc-studio/backend'))
from app.services.observation_identity import ObservationIdentity

@dataclass(frozen=True)
class Detection:
    label: str
    box: tuple[float, float, float, float]
    confidence: float

@dataclass(frozen=True)
class TrackObservation:
    track_id: str
    state: Literal["observed", "predicted", "missing"]  # no predicted positions are generated yet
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
    def __init__(self, engine_factory: Callable, *, clock_ms: Callable[[], int], max_gap_ms: int = 5000, max_tracks: int = 256):
        if not 1 <= max_gap_ms <= 60000 or not 1 <= max_tracks <= 4096: raise ValueError('invalid limits')
        self.factory=engine_factory; self.clock_ms=clock_ms; self.max_gap_ms=max_gap_ms; self.max_tracks=max_tracks
        self._engine=None; self._scope=None; self._last=None; self._active={}; self._watermarks=OrderedDict()
    def reset(self):
        self._engine=None; self._scope=None; self._last=None; self._active.clear()
    def update(self, observation: ObservationIdentity, detections: list[Detection]) -> tuple[TrackObservation, ...]:
        if not isinstance(observation,ObservationIdentity) or not observation.source_id or observation.frame_number < 1 or observation.received_at_ms < 1 or observation.width < 1 or observation.height < 1:
            raise ValueError('invalid observation')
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
            active={k:v for k,v in self._active.items() if sample[0]-v.observed_at_ms<=self.max_gap_ms}
            active.update(seen)
            if len(active)>self.max_tracks: raise ValueError('too many tracks')
            self._scope=scope;self._last=sample;self._active=active
            self._watermarks[observation.source_id]=sample;self._watermarks.move_to_end(observation.source_id)
            while len(self._watermarks)>256: self._watermarks.popitem(last=False)
            return tuple(seen[k] if k in seen else TrackObservation(k,'missing',v.box,v.label,v.observed_at_ms,observation) for k,v in sorted(active.items()))
        except Exception:
            self.reset()
            raise

class UltralyticsByteTrackEngine:
    """Single-class offline engine, isolated from production runtime.

    Instances of this wrapper share a lock and maintain separate ID counters.
    Do not run other unwrapped Ultralytics trackers in this process: their global
    counter is outside this lock and therefore cannot be isolated safely.
    """
    _counter_lock=RLock()
    def __init__(self, *, label: str, fps: int = 10):
        if label not in ('car','person') or fps<=0: raise ValueError('invalid configuration')
        from types import SimpleNamespace
        from ultralytics.trackers.byte_tracker import BYTETracker
        self.label=label
        args=SimpleNamespace(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,track_buffer=30,match_thresh=.8,fuse_score=True)
        from ultralytics.trackers.basetrack import BaseTrack
        self._base=BaseTrack;self._counter=0
        with self._counter_lock:
            saved=BaseTrack._count
            try:self.tracker=BYTETracker(args,frame_rate=fps)
            finally:BaseTrack._count=saved
    def update(self, detections):
        import numpy as np
        from types import SimpleNamespace
        indexes=[i for i,d in enumerate(detections) if d.label==self.label]
        b=np.asarray([detections[i].box for i in indexes],dtype=float).reshape(-1,4); xywh=b.copy()
        xywh[:,0]=(b[:,0]+b[:,2])/2;xywh[:,1]=(b[:,1]+b[:,3])/2
        xywh[:,2]=b[:,2]-b[:,0];xywh[:,3]=b[:,3]-b[:,1]
        with self._counter_lock:
            saved=self._base._count;self._base._count=self._counter
            try:
                rows=self.tracker.update(SimpleNamespace(xywh=xywh,conf=np.asarray([detections[i].confidence for i in indexes]),cls=np.zeros(len(indexes))))
                self._counter=self._base._count
            finally:self._base._count=saved
        return [(indexes[int(row[7])],str(int(row[4]))) for row in rows]

"""Disabled-by-default latest-frame scheduler for experimental tracking observations.

The validator must consult the camera registry for the exact source generation.
No output is connected to traffic decisions. One latest pending item per source.
"""
from collections import OrderedDict, deque
from threading import RLock
from app.services.observation_identity import ObservationIdentity

class ExperimentalScheduler:
    def __init__(self, tracker_factory, validator, clock_ms, *, enabled=False, max_cameras=4, max_age_ms=5000):
        if not 1 <= max_cameras <= 256 or max_age_ms <= 0: raise ValueError('invalid limits')
        self.enabled=enabled;self.factory=tracker_factory;self.validator=validator;self.clock=clock_ms
        self.max_cameras=max_cameras;self.max_age=max_age_ms;self._lock=RLock()
        self._trackers={};self._pending=OrderedDict();self._ready=deque();self._watermarks={};self._generation={}
        self._errors={};self._busy=set();self._retired=set();self._epochs={};self._next_epoch=0;self._processing=False
    def _record_error(self, source, error):
        self._errors.pop(source,None)
        self._errors[source]=str(error)[:200]
        while len(self._errors)>self.max_cameras:self._errors.pop(next(iter(self._errors)))
    def _current(self,obs):
        try:return bool(self.validator(obs) and 0 <= self.clock()-obs.received_at_ms <= self.max_age)
        except Exception:return False
    def submit(self,observation,detections):
        if not isinstance(observation,ObservationIdentity):return False
        with self._lock:
            if not self.enabled or not self._current(observation):return False
            source=observation.source_id;generation=(observation.session_generation,observation.source_epoch,observation.mode_generation)
            if source not in self._generation:
                if len(self._generation)>=self.max_cameras:return False
                self._generation[source]=generation
                self._next_epoch+=1;self._epochs[source]=self._next_epoch
            elif self._generation[source]!=generation:
                self.disconnect(source);self._generation[source]=generation
                self._next_epoch+=1;self._epochs[source]=self._next_epoch
            sample=(observation.received_at_ms,observation.frame_number);prior=self._watermarks.get(source)
            if prior and (sample[0]<=prior[0] or sample[1]<=prior[1]):return False
            self._watermarks[source]=sample
            if source not in self._pending:self._ready.append(source)
            self._pending[source]=(observation,tuple(detections),self._epochs.get(source,0))
            return True
    def process_next(self):
        with self._lock:
            if not self.enabled or not self._ready or self._processing:return None
            source=self._ready.popleft();observation,detections,epoch=self._pending.pop(source)
            if not self._current(observation):
                self.disconnect(source);return None
            tracker=self._trackers.get(source)
            if tracker is None:
                try:tracker=self.factory(source);self._trackers[source]=tracker
                except Exception as exc:
                    self._record_error(source,exc);return None
            self._processing=True;self._busy.add(source)
        try:
            result=tracker.update(observation,list(detections))
            with self._lock:
                if epoch!=self._epochs.get(source,0) or not self._current(observation):return None
                self._errors.pop(source,None)
                return observation,result
        except Exception as exc:
            with self._lock:
                self.disconnect(source)
                self._record_error(source,exc)
            return None
        finally:
            with self._lock:
                self._processing=False;self._busy.discard(source)
                if tracker in self._retired:
                    self._retired.discard(tracker)
                    try:tracker.reset()
                    except Exception:pass
    def disconnect(self,source):
        with self._lock:
            self._epochs.pop(source,None)
            self._errors.pop(source,None)
            tracker=self._trackers.pop(source,None)
            if tracker:
                if source in self._busy:self._retired.add(tracker)
                else:
                    try:tracker.reset()
                    except Exception:pass
            self._pending.pop(source,None);self._generation.pop(source,None);self._watermarks.pop(source,None)
            self._ready=deque(x for x in self._ready if x!=source)

    def prune(self, active_sources=None):
        """Expire idle/retired state even when no new detection reaches a camera."""
        with self._lock:
            for source in list(self._generation):
                sample=self._watermarks.get(source)
                if ((active_sources is not None and source not in active_sources) or sample is None
                        or not 0 <= self.clock()-sample[0] <= self.max_age):
                    self.disconnect(source)
            for source in list(self._errors):
                if active_sources is not None and source not in active_sources:self._errors.pop(source,None)
    def clear(self):
        with self._lock:
            for source in list(self._generation):self.disconnect(source)
            self._errors.clear()
    def diagnostics(self):
        with self._lock:
            return {'active_cameras':len(self._generation),'pending_cameras':len(self._pending),
                    'busy':bool(self._processing),'errors':dict(self._errors)}

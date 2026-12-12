"""Disabled-by-default offline scheduler for experimental tracking observations.

The validator must consult the camera registry for the exact source generation.
No output is connected to traffic decisions. One latest pending item per source.
"""
from collections import OrderedDict, deque
from threading import RLock
from ot01_experimental_tracker import ObservationIdentity

class ExperimentalScheduler:
    def __init__(self, tracker_factory, validator, clock_ms, *, enabled=False, max_cameras=4, max_age_ms=5000):
        if not 1 <= max_cameras <= 256 or max_age_ms <= 0: raise ValueError('invalid limits')
        self.enabled=enabled;self.factory=tracker_factory;self.validator=validator;self.clock=clock_ms
        self.max_cameras=max_cameras;self.max_age=max_age_ms;self._lock=RLock()
        self._trackers={};self._pending=OrderedDict();self._ready=deque();self._watermarks={};self._generation={}
        self._busy=set();self._retired=set();self._epochs={};self._next_epoch=0;self._processing=False
    def _current(self,obs):
        return bool(self.validator(obs) and 0 <= self.clock()-obs.received_at_ms <= self.max_age)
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
            if not self._current(observation):return None
            tracker=self._trackers.get(source)
            if tracker is None:tracker=self.factory(source);self._trackers[source]=tracker
            self._processing=True;self._busy.add(source)
        try:
            result=tracker.update(observation,list(detections))
            with self._lock:
                if epoch!=self._epochs.get(source,0) or not self._current(observation):return None
                return observation,result
        finally:
            with self._lock:
                self._processing=False;self._busy.discard(source)
                if tracker in self._retired:
                    self._retired.discard(tracker);tracker.reset()
    def disconnect(self,source):
        with self._lock:
            self._epochs.pop(source,None)
            tracker=self._trackers.pop(source,None)
            if tracker:
                if source in self._busy:self._retired.add(tracker)
                else:tracker.reset()
            self._pending.pop(source,None);self._generation.pop(source,None);self._watermarks.pop(source,None)
            self._ready=deque(x for x in self._ready if x!=source)

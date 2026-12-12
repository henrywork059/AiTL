"""Offline contract tests; no third-party tracker or runtime integration required."""
from ot01_experimental_tracker import Detection,ExperimentalByteTrack,ObservationIdentity,ClassSeparatedByteTrackEngine,UltralyticsByteTrackEngine

class Engine:
    def __init__(self): self.step=0
    def update(self,items):
        self.step+=1
        return [(0,'1')] if items else []

def obs(n,t,source='a',generation=1):
    return ObservationIdentity(source,n,t,640,480,'simulation',session_generation=generation)

def adapter_resources():
    from unittest.mock import patch
    from app.services.experimental_tracker import ExperimentalByteTrack as BackendTracker
    assert BackendTracker is ExperimentalByteTrack  # historical tools share the runtime owner
    class Child:
        def __init__(self,label): self.label=label;self.calls=0;self.closed=0
        def update(self,items):
            self.calls+=1
            return [(i,'1') for i,d in enumerate(items) if d.label==self.label]
        def close(self): self.closed+=1
    children={}
    def factory(label):
        child=Child(label);children[label]=child;return child
    combined=ClassSeparatedByteTrackEngine(engine_factory=factory)
    assert combined.update([])==[] and not children
    samples=[Detection('car',(1,1,3,3),.9),Detection('person',(4,4,6,6),.8)]
    assert combined.update(samples)==[(0,'car:1'),(1,'person:1')]
    assert combined.update([])==[] and all(c.calls==2 for c in children.values())
    combined.close();combined.close();assert all(c.closed==1 for c in children.values())
    try: combined.update(samples);raise AssertionError('closed class engine reused')
    except RuntimeError: pass
    children={}
    failed=ClassSeparatedByteTrackEngine(engine_factory=factory)
    failed.update(samples)
    def broken(_): raise RuntimeError('fixture failed update')
    children['car'].update=broken
    try: failed.update(samples);raise AssertionError('worker failure ignored')
    except RuntimeError: pass
    assert failed._closed and all(c.closed==1 for c in children.values())
    # Every child is cleaned even if one close callback itself fails.
    children={}
    closing=ClassSeparatedByteTrackEngine(engine_factory=factory);closing.update(samples)
    def bad_close(): children['car'].closed+=1;raise RuntimeError('fixture failed close')
    children['car'].close=bad_close
    try: closing.close();raise AssertionError('close error ignored')
    except RuntimeError: pass
    assert all(c.closed==1 for c in children.values())
    # Clearing tracked observations does not depend on a close callback succeeding.
    class CloseFailure(Engine):
        def close(self): raise RuntimeError('fixture close')
    tracker=ExperimentalByteTrack(CloseFailure,clock_ms=lambda:2000,observation_validator=lambda _:True)
    tracker.update(obs(1,1000),samples[:1])
    try:tracker.reset();raise AssertionError('close failure ignored')
    except RuntimeError:pass
    assert tracker._engine is None and tracker._scope is None and not tracker._active

    # Both supported constructor contracts retain the historical FPS-scaled
    # missed-frame lifetime; no production dependency/version is changed.
    from app.services.experimental_tracker import _create_bytetrack
    from types import SimpleNamespace
    class OldTracker:
        def __init__(self,args,frame_rate):self.bound=int(frame_rate/30*args.track_buffer)
    class NewTracker:
        def __init__(self,args):self.bound=args.track_buffer
    assert _create_bytetrack(OldTracker,SimpleNamespace(track_buffer=30),10).bound==10
    assert _create_bytetrack(NewTracker,SimpleNamespace(track_buffer=30),10).bound==10

    class Pipe:
        def __init__(self):self.closed=False;self.messages=[('ready',None),('ok',[(0,'1')])];self.sent=[]
        def poll(self,timeout):return True
        def recv(self):return self.messages.pop(0)
        def send(self,item):self.sent.append(item)
        def close(self):self.closed=True
    class Process:
        def __init__(self,*,fail=False):self.fail=fail;self.alive=False;self.closed=0
        def start(self):
            if self.fail:raise OSError('fixture spawn failure')
            self.alive=True
        def is_alive(self):return self.alive
        def join(self,timeout):self.alive=False
        def terminate(self):self.alive=False
        def kill(self):self.alive=False
        def close(self):self.closed+=1
    class Context:
        def __init__(self,fail=False):self.parent=Pipe();self.child=Pipe();self.process=Process(fail=fail)
        def Pipe(self):return self.parent,self.child
        def Process(self,**kwargs):
            assert kwargs['target'].__module__=='app.services.experimental_tracker'
            return self.process
    context=Context()
    with patch('app.services.experimental_tracker.multiprocessing.get_context',return_value=context):
        engine=UltralyticsByteTrackEngine(label='car');assert engine.update(samples[:1])==[(0,'1')]
        engine.close();engine.close()
    assert context.parent.closed and context.child.closed and context.process.closed==1
    assert context.parent.sent[-1] is None
    context=Context(fail=True)
    with patch('app.services.experimental_tracker.multiprocessing.get_context',return_value=context):
        try:UltralyticsByteTrackEngine(label='car');raise AssertionError('spawn failure ignored')
        except OSError:pass
    assert context.parent.closed and context.child.closed and context.process.closed==1
    print('[PASS] backend/facade identity, per-class IDs, empty lifecycle updates and all-worker cleanup')
    print('[PASS] Windows-qualified spawn target, failed-start pipe cleanup and idempotent close')

def main():
    d=Detection('car',(10,10,30,30),.8)
    now=[2500]
    a=ExperimentalByteTrack(Engine,clock_ms=lambda:now[0],observation_validator=lambda _:True,max_gap_ms=5000);b=ExperimentalByteTrack(Engine,clock_ms=lambda:now[0],observation_validator=lambda _:True,max_gap_ms=5000)
    try:a.update(obs(1,9000),[d]);raise AssertionError("accepted future")
    except ValueError:pass
    now[0]=8000
    try:a.update(obs(1,1),[d]);raise AssertionError("accepted stale")
    except ValueError:pass
    now[0]=2500
    x=a.update(obs(1,1000),[d]);assert x[0].state=='observed' and x[0].observed_at_ms==1000
    assert b.update(obs(1,1000,'b'),[d])[0].observation.source_id=='b'
    m=a.update(obs(2,1100),[]);assert m[0].state=='missing' and m[0].observed_at_ms==1000 and m[0].observation.frame_number==2
    assert a.update(obs(3,1200),[d])[0].state=='observed'
    for bad in (obs(3,1200),obs(2,1100)):
        try:a.update(bad,[d]);raise AssertionError('accepted replay')
        except ValueError:pass
    try:a.update(obs(4,1300),[Detection('car',(30,10,10,30),.9)]);raise AssertionError('accepted invalid')
    except ValueError:pass
    assert a.update(obs(4,1300),[d])[0].state=='observed'
    now[0]=8000
    assert a.update(obs(5,8000),[] )==()  # gap expiry resets the engine and old positions
    now[0]=8300
    assert a.update(obs(1,8100,'c'),[d])[0].observation.source_id=='c'
    assert a.update(obs(1,8200,'c',2),[] )==()  # generation change resets
    a.reset()
    try:a.update(obs(1,1000),[d]);raise AssertionError('accepted retired source replay')
    except ValueError:pass
    assert a.update(obs(6,8300),[d])[0].state=='observed'
    # Two observations at irregular intervals establish velocity per millisecond.
    now[0]=3000
    m=ExperimentalByteTrack(Engine,clock_ms=lambda:now[0],observation_validator=lambda _:True,max_gap_ms=5000)
    d0=Detection('car',(10,10,30,30),.9); d1=Detection('car',(20,10,40,30),.9)
    m.update(obs(1,1000,'motion'),[d0]);m.update(obs(2,1200,'motion'),[d1])
    p=m.update(obs(3,1300,'motion'),[])[0]
    assert p.state=='predicted' and p.box==(25.,10.,45.,30.) and p.observed_at_ms==1200
    assert m.update(obs(4,2400,'motion'),[])[0].state=='missing'
    now[0]=6500
    e=m.update(obs(5,6500,'motion'),[])[0];assert e.state=='expired' and e.observed_at_ms==1200
    now[0]=6600
    assert m.update(obs(6,6600,'motion'),[])==()
    from concurrent.futures import ThreadPoolExecutor
    def parallel(source):
        t=ExperimentalByteTrack(Engine,clock_ms=lambda:2500,observation_validator=lambda _:True)
        try:
            seen=t.update(obs(1,1000,source),[d])
            missing=t.update(obs(2,1100,source),[])
            return seen[0].observation.source_id,missing[0].state
        finally:t.reset()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(parallel,['left','right']))==[('left','missing'),('right','missing')]
    # A retired source cannot publish after a callback races the engine.
    valid=[True]
    class Retiring:
        def update(self,items):
            valid[0]=False
            return [(0,'1')]
    retired=ExperimentalByteTrack(Retiring,clock_ms=lambda:2500,observation_validator=lambda _:valid[0])
    try:retired.update(obs(1,1000),[d]);raise AssertionError('retired callback published')
    except ValueError:pass
    assert retired._scope is None and not retired._active
    class Broken:
        def update(self,items):return [(0,'x'),(0,'x')]
    c=ExperimentalByteTrack(Broken,clock_ms=lambda:2500,observation_validator=lambda _:True)
    try:c.update(obs(1,1000),[d]);raise AssertionError('accepted duplicate engine output')
    except ValueError:pass
    assert c._scope is None and not c._active
    adapter_resources()
    print('[PASS] experimental tracker isolation, expiry, replay, invalid input and observed/missing states')
    return 0
if __name__=='__main__':raise SystemExit(main())

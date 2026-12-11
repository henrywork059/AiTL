"""Offline contract tests; no third-party tracker or runtime integration required."""
from ot01_experimental_tracker import Detection,ExperimentalByteTrack,ObservationIdentity

class Engine:
    def __init__(self): self.step=0
    def update(self,items):
        self.step+=1
        return [(0,'1')] if items else []

def obs(n,t,source='a',generation=1):
    return ObservationIdentity(source,n,t,640,480,'simulation',session_generation=generation)

def main():
    d=Detection('car',(10,10,30,30),.8)
    now=[2500]
    a=ExperimentalByteTrack(Engine,clock_ms=lambda:now[0],max_gap_ms=5000);b=ExperimentalByteTrack(Engine,clock_ms=lambda:now[0],max_gap_ms=5000)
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
    class Broken:
        def update(self,items):return [(0,'x'),(0,'x')]
    c=ExperimentalByteTrack(Broken,clock_ms=lambda:2500)
    try:c.update(obs(1,1000),[d]);raise AssertionError('accepted duplicate engine output')
    except ValueError:pass
    assert c._scope is None and not c._active
    print('[PASS] experimental tracker isolation, expiry, replay, invalid input and observed/missing states')
    return 0
if __name__=='__main__':raise SystemExit(main())

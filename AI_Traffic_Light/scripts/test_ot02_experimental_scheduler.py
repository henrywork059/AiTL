from ot02_experimental_scheduler import ExperimentalScheduler
from ot01_experimental_tracker import ObservationIdentity
class Tracker:
 def __init__(self,source):self.source=source;self.calls=[];self.closed=False
 def update(self,obs,detections):self.calls.append((obs.frame_number,detections));return self.source
 def reset(self):self.closed=True
def main():
 now=[1000];active=set('abcd');created={}
 def factory(s):created[s]=Tracker(s);return created[s]
 def valid(o):return o.source_id in active
 s=ExperimentalScheduler(factory,valid,lambda:now[0],enabled=True,max_age_ms=500)
 def o(src,n,t,gen=1):return ObservationIdentity(src,n,t,640,480,'simulation',session_generation=gen)
 for c in 'abcd':assert s.submit(o(c,1,900),[{'id':'same'}])
 assert s.submit(o('a',2,950),[{'id':'same'}]);assert not s.submit(o('a',2,950),[])
 assert [s.process_next()[0].source_id for _ in range(4)]==list('abcd')
 assert created['a'].calls[0][0]==2 and len({id(x) for x in created.values()})==4
 assert not s.submit(o('b',2,400),[])
 active.remove('c');s.disconnect('c');assert created['c'].closed
 active.add('c');assert s.submit(o('c',1,980,2),[]);assert s.process_next()[0].source_id=='c'
 off=ExperimentalScheduler(factory,valid,lambda:now[0]);assert not off.submit(o('a',3,990),[])
 from threading import Event,Thread
 entered=Event();release=Event()
 class Slow(Tracker):
  def update(self,obs,detections):entered.set();assert release.wait(3);return self.source
 slow=ExperimentalScheduler(lambda c:Slow(c),valid,lambda:now[0],enabled=True,max_age_ms=500)
 assert slow.submit(o('a',1,900),[])
 results=[];thread=Thread(target=lambda:results.append(slow.process_next()));thread.start();assert entered.wait(3)
 assert slow.submit(o('b',1,900),[])
 for n in range(2,25):assert slow.submit(o('a',n,950+n),[])
 slow.disconnect('a');release.set();thread.join(3);assert results==[None]
 assert slow.process_next()[0].source_id=='b'
 print('[PASS] experimental latest-frame fairness, isolation, stale rejection and reconnect')
if __name__=='__main__':main()

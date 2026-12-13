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
 # Reconnecting during an in-flight update cannot publish the retired result,
 # even if a permissive test validator accepts both observations.
 entered2=Event();release2=Event()
 class SlowAgain(Tracker):
  def update(self,obs,detections):entered2.set();assert release2.wait(3);return self.source
 race=ExperimentalScheduler(lambda c:SlowAgain(c),valid,lambda:now[0],enabled=True,max_age_ms=500)
 assert race.submit(o('a',1,900,1),[])
 old=[];worker=Thread(target=lambda:old.append(race.process_next()));worker.start();assert entered2.wait(3)
 race.disconnect('a');assert race.submit(o('a',1,980,2),[])
 release2.set();worker.join(3);assert old==[None]
 assert race.process_next()[0].session_generation==2
 # Disconnected sources do not accumulate lifecycle entries.
 for i in range(1000):
  active.add(str(i));assert race.submit(o(str(i),1,990),[]);race.disconnect(str(i));active.remove(str(i))
 assert len(race._epochs)<=race.max_cameras
 # Failed engines cannot block a healthy peer; idle expiry closes resources.
 class Broken(Tracker):
  def update(self,obs,detections):raise RuntimeError('synthetic tracker failure')
 guarded=ExperimentalScheduler(lambda c:Broken(c) if c=='a' else Tracker(c),valid,lambda:now[0],enabled=True,max_age_ms=500)
 assert guarded.submit(o('a',1,900),[]) and guarded.submit(o('b',1,900),[])
 assert guarded.process_next() is None
 assert guarded.process_next()[0].source_id=='b'
 assert guarded.diagnostics()['errors']['a']=='synthetic tracker failure'
 idle=guarded._trackers['b'];now[0]=2000;guarded.prune(active)
 assert idle.closed and guarded.diagnostics()['active_cameras']==0
 for i in range(1000):
  guarded._record_error(str(i),RuntimeError('fixture'))
 assert len(guarded.diagnostics()['errors'])<=guarded.max_cameras
 print('[PASS] experimental latest-frame fairness, isolation, stale rejection and reconnect')
if __name__=='__main__':main()

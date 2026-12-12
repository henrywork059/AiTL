"""Opt-in offline replay; never writes traffic state or produces counting events."""
from __future__ import annotations
import argparse,json
from dataclasses import asdict
from pathlib import Path
from ot01_experimental_tracker import Detection,ExperimentalByteTrack,ObservationIdentity,UltralyticsByteTrackEngine

def replay(records,engine_factory):
    now=[0];tracker=ExperimentalByteTrack(engine_factory,clock_ms=lambda:now[0],observation_validator=lambda _:True);result=[]
    try:
        for row in records:
            identity=ObservationIdentity(**row['observation']);now[0]=identity.received_at_ms
            detections=[Detection(label=x['label'],box=tuple(x['box']),confidence=x['confidence']) for x in row['detections']]
            result.append([asdict(x) for x in tracker.update(identity,detections)])
        return result
    finally:tracker.reset()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--label',choices=('car','person'),required=True);p.add_argument('--fps',type=int,default=10)
    a=p.parse_args();records=json.loads(a.input.read_text(encoding='utf-8'))
    if not isinstance(records,list) or len(records)>10000:raise ValueError('expected bounded list of at most 10000 frames')
    print(json.dumps({'mode':'offline_experimental','counting_events':[], 'frames':replay(records,lambda:UltralyticsByteTrackEngine(label=a.label,fps=a.fps))}))
if __name__=='__main__':main()

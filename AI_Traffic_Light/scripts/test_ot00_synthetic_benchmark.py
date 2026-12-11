"""Exercise OT00 fixture determinism and experimental assignment parity."""
import hashlib
import json
from ot00_synthetic_benchmark import fixture, run, Optimised, ObjectTrackingService

def canonical(outputs):
    mapping={}
    result=[]
    for frame in outputs:
        row=[]
        for detection in frame:
            track=detection.get('track_id')
            if track is not None:
                if track not in mapping: mapping[track]=len(mapping)
                track=mapping[track]
            row.append((detection['id'],track))
        result.append(row)
    return result

def main():
    assert fixture(12)==fixture(12)
    expected={4:"c2dbe059e3a8f760c3d5d0baed146913fd0e2e78b2d8b3471709d5bcb9579669",
              12:"e893aab6431962689fc633eb927709eb926c714aa1d3fb9e736db7c603986f2d",
              30:"3546f0d671b5971a159ac275269ac37bda04c216783596e2b21bb3293a30235b"}
    for size in (4,12,30):
        frames=fixture(size)
        encoded=json.dumps(frames,sort_keys=True,separators=(',',':')).encode()
        assert hashlib.sha256(encoded).hexdigest()==expected[size]
        legacy,_=run(ObjectTrackingService,frames)
        optimised,_=run(Optimised,frames)
        assert canonical(legacy)==canonical(optimised), size
        assert any(d['confidence']<.5 for f in frames for d in f['frame']['detections'])
    print('[PASS] OT00 deterministic synthetic inputs and legacy assignment parity')
    return 0

if __name__=='__main__': raise SystemExit(main())

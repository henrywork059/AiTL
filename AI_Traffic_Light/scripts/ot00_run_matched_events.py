"""Run matched-event development protocol on original synthetic detections."""
import hashlib,json
from pathlib import Path
import ot00_synthetic_benchmark as base
from ot00_matched_events import extract,match_events

def run():
    result={}
    for n in (4,12,30):
        for step in (1,2):
            frames=base.fixture(n)[::step];base.FPS=10//step
            gt=[];last_raw={}
            for item in frames:
                f=item['frame']['source_frame_number']-1;resets=[]
                for g in item['gt']:
                    oid=g['id']; velocity=2 if oid%4<2 else -2;cycle=(oid*127+f*velocity)//1040
                    if oid in last_raw and cycle!=last_raw[oid]:resets.append(str(oid))
                    last_raw[oid]=cycle
                gt.append({'time_ms':item['frame']['timestamp_ms'],'objects':item['gt'],'resets':resets})
            truth=extract(gt,identity_key='id',box_key='box')
            methods={}
            for name,tracker in [('legacy',base.ObjectTrackingService),('optimised',base.Optimised),('bytetrack',None),('botsort_no_reid',None)]:
                outputs,_=base.run(tracker,frames) if tracker else base.run_ultralytics('bytetrack' if name=='bytetrack' else 'botsort',frames)
                pred=[]
                for g,out in zip(gt,outputs):
                    # Fixture detection IDs encode the underlying synthetic object. This is
                    # used only to apply known lifecycle-reset metadata in evaluation.
                    resets=set(g['resets']);retired=[]
                    for d in out:
                        if 'track_id' in d and str(d['id']).split('-')[-1] in resets:retired.append(d['track_id'])
                    pred.append({'time_ms':g['time_ms'],'objects':[d for d in out if 'track_id' in d],'resets':retired})
                methods[name]={'adjacent':match_events(truth,extract(pred,identity_key='track_id',box_key='box_xyxy')),
                    'one_per_track_approximation':match_events(truth,extract(pred,identity_key='track_id',box_key='box_xyxy',once=True))}
            result[f'{n}_step{step}']={'frames':len(frames),'gt_reset_count':sum(len(x['resets']) for x in gt),'methods':methods}
    print(json.dumps({'classification':'controlled synthetic oracle-derived inputs; NOT field evidence',
        'protocol':{'lifecycle':'source-generator modulo-cycle changes marked reset; skip crossing transition',
          'geometry':'vertical x=640, crossing y interpolated', 'matching':'same class/direction, <=300ms, <=50px, maximum cardinality',
          'observations':'adjacent only, no extrapolation; alternate one-per-track is an approximation, not production service',
          'limitations':'predicted reset mapping uses synthetic input identity; no realistic missed-gap recovery; no confidence intervals'},
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'results':result},indent=2))
if __name__=='__main__':run()

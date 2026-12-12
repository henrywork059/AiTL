"""Validate the optional offline OT00 event metrics without real camera data."""
import importlib.util

def main():
    import ot00_extended_benchmark as bench
    if importlib.util.find_spec('scipy'):
        event_metrics=bench.event_metrics
    else:
        # Exercise event lifecycle even on the standard CI environment without SciPy.
        def match(gt, det, *, with_ids):
            return {gt[0]['id']: (det[0].get('track_id') if with_ids else True)} if det else {}
        bench.matched=match
        event_metrics=bench.event_metrics
    frames=[];outputs=[]
    for i,x in enumerate((600,620,640,660,680)):
        box=[x-10,50,x+10,70]
        gt=[{'id':1,'class_name':'car','box':box}]
        visible=i not in (2,3)
        det=[{'id':str(i),'class_name':'car','box_xyxy':box,'confidence':.9}] if visible else []
        out=[{**d,'track_id':'a'} for d in det]
        frames.append({'gt':gt,'frame':{'detections':det}});outputs.append(out)
    metrics=event_metrics(frames,outputs)
    assert metrics['gt_crossings']==1 and metrics['tracked_crossings']==0,metrics
    assert metrics['occlusion_episodes_1_to_5_frames']==1 and metrics['same_id_recoveries']==1,metrics
    outputs[-1][0]['track_id']='different'
    metrics=event_metrics(frames,outputs)
    assert metrics['same_id_recoveries']==0,metrics
    print('[PASS] line crossing and short-occlusion recovery metrics')
    return 0
if __name__=='__main__': raise SystemExit(main())

"""Known crossings compare the experimental adjacent diagnostic to production flow."""
import importlib.util
import ot00_extended_benchmark as metrics
from ot00_synthetic_benchmark import _iou

def single_match(gt, det, *, with_ids):
    for d in det:
        if (not with_ids or "track_id" in d) and d["class_name"]==gt[0]["class_name"] and _iou(gt[0]["box"],d["box_xyxy"])>=.5:
            return {gt[0]["id"]:d["track_id"] if with_ids else True}
    return {}

if not importlib.util.find_spec("scipy"):
    metrics.matched=single_match
event_metrics=metrics.event_metrics
from ot00_synthetic_benchmark import ObjectTrackingService

class Sink:
    def __init__(self): self.events=[]
    def record_events(self,events): self.events.extend(events);return len(events)

def scene(missing):
    seq=[];outs=[];sink=Sink();tracker=ObjectTrackingService(flow_service=sink)
    line=[{'id':'line','type':'counting_line','polygon':[[640,0],[640,720]]}]
    # Jitter-free known transition. Detection gaps before/during/after crossing are deliberate.
    for i,x in enumerate((600,620,660,680)):
        box=[x-10,90,x+10,110]; d={'id':str(i),'class_name':'car','class_id':1,'box_xyxy':box,'confidence':.9}
        frame={'source_id':'test','source_frame_number':i+1,'timestamp_ms':1000+100*i,'image_width':1280,'image_height':720,'detections':[] if i in missing else [d]}
        seq.append({'gt':[{'id':1,'class_name':'car','box':box}],'frame':frame})
        outs.append(tracker.update(frame,line)['detections'])
    return event_metrics(seq,outs),[e for e in sink.events if e['event_type']=='line_crossing']

def main():
    for missing,diagnostic,production in [(set(),1,1),({0},1,1),({1},0,1),({2},0,1),({3},1,1)]:
        result,events=scene(missing)
        assert result['gt_crossings']==1 and result['tracked_crossings']==diagnostic,(missing,result)
        assert len(events)==production,(missing,events)
    print('[PASS] adjacent diagnostic and production counting with missing observations around a crossing')
    return 0
if __name__=='__main__': raise SystemExit(main())

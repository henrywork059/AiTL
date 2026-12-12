"""Bounded synthetic OT00 experiments. No production inference or tracker state is modified."""
from __future__ import annotations
import hashlib, json, os, platform, random, statistics, sys, threading, time
from pathlib import Path
import numpy as np
import ot00_synthetic_benchmark as base

REPETITIONS=3
WARMUPS=1
SEED=271828
METHODS=('legacy','optimised','bytetrack','botsort_no_reid')
LINE_X=640


def matched(gt, detections, *, with_ids):
    """Per-frame same-class one-to-one IoU >= .5; unmatched remain absent."""
    from scipy.optimize import linear_sum_assignment
    out={}
    for cls in ('car','person'):
        g=[v for v in gt if v['class_name']==cls]
        d=[v for v in detections if v['class_name']==cls and (not with_ids or 'track_id' in v)]
        if not g or not d: continue
        scores=np.array([[base._iou(a['box'], b['box_xyxy']) for b in d] for a in g])
        # Match count first, then IoU, so a low-quality pairing cannot displace a valid pair.
        weights=(scores>=.5).astype(float)*1000+scores
        rows,cols=linear_sum_assignment(-weights)
        for i,j in zip(rows,cols):
            if scores[i,j]>=.5: out[g[i]['id']]=d[j].get('track_id') if with_ids else True
    return out


def event_metrics(frames, outputs):
    gt_last={}; tr_last={}; gt_count=pred_count=0
    gaps={}; eligible=success=0
    for frame,output in zip(frames,outputs):
        gt=frame['gt']; detection=frame['frame']['detections']
        def count(items, last, id_key, box_key):
            now={v[id_key]:(v[box_key][0]+v[box_key][2])/2 for v in items}
            n=sum(1 for k,x in now.items() if k in last and (last[k]<LINE_X<=x or x<LINE_X<=last[k]))
            return now,n
        gt_last,n=count(gt,gt_last,'id','box'); gt_count+=n
        tr=[v for v in output if 'track_id' in v]
        tr_last,n=count(tr,tr_last,'track_id','box_xyxy'); pred_count+=n
        present=matched(gt,detection,with_ids=False); assigned=matched(gt,output,with_ids=True)
        for obj in gt:
            oid=obj['id']; state=gaps.setdefault(oid,{'last':None,'missing':0})
            if oid not in present:
                if state['last'] is not None: state['missing']+=1
            else:
                if 1<=state['missing']<=5 and state['last'] is not None:
                    eligible+=1
                    if assigned.get(oid)==state['last']: success+=1
                state['missing']=0
                state['last']=assigned.get(oid)
    return {'gt_crossings':gt_count,'tracked_crossings':pred_count,'absolute_count_error':abs(gt_count-pred_count),
            'occlusion_episodes_1_to_5_frames':eligible,'same_id_recoveries':success,
            'recovery_rate':success/eligible if eligible else None}


def timed(method, frames):
    if method=='legacy': return base.run(base.ObjectTrackingService,frames)
    if method=='optimised': return base.run(base.Optimised,frames)
    return base.run_ultralytics('bytetrack' if method=='bytetrack' else 'botsort',frames)


def measure(method, frames):
    import psutil
    process=psutil.Process(); samples=[]; done=threading.Event()
    def sample():
        while not done.wait(.005): samples.append(process.memory_info().rss)
    worker=threading.Thread(target=sample,daemon=True); worker.start()
    t=time.perf_counter(); cpu=time.process_time()
    try: out,times=timed(method,frames)
    finally: done.set(); worker.join()
    wall=time.perf_counter()-t; cpu=time.process_time()-cpu
    return out,times,{'cpu_pct_one_core':100*cpu/wall,'sampled_peak_rss_bytes':max(samples,default=process.memory_info().rss),'wall_seconds':wall}


def render_detector_inputs(frames, model_path):
    import cv2
    from ultralytics import YOLO
    model=YOLO(model_path); outputs=[]; infer_ms=[]; rendered=[]; images=[]
    model.predict(np.zeros((720,1280,3),dtype=np.uint8),conf=.1,iou=.7,imgsz=640,device="cpu",verbose=False)
    for item in frames:
        image=np.full((720,1280,3),(48,48,48),dtype=np.uint8)
        cv2.line(image,(0,360),(1279,360),(120,120,120),3)
        for obj in item['gt']:
            x1,y1,x2,y2=obj['box']
            if obj['class_name']=='car':
                cv2.rectangle(image,(x1,y1),(x2,y2),(40,80,220),-1)
                cv2.rectangle(image,(x1+6,y1+3),(x2-6,y1+12),(210,180,140),-1)
                cv2.circle(image,(x1+8,y2),4,(0,0,0),-1); cv2.circle(image,(x2-8,y2),4,(0,0,0),-1)
            else:
                cv2.circle(image,((x1+x2)//2,y1+5),5,(150,185,220),-1)
                cv2.rectangle(image,(x1+5,y1+10),(x2-5,y2-5),(200,90,40),-1)
        start=time.perf_counter_ns()
        result=model.predict(image,conf=.1,iou=.7,imgsz=640,device='cpu',verbose=False)[0]
        infer_ms.append((time.perf_counter_ns()-start)/1e6)
        ds=[]
        for i,row in enumerate(result.boxes.data.cpu().numpy()):
            x1,y1,x2,y2,confidence,cls=row[:6]; cls=int(cls)
            if cls not in (0,2): continue
            ds.append({'id':f"{item['frame']['source_frame_number']}-{i}",'class_id':cls,
                'class_name':'person' if cls==0 else 'car','confidence':float(confidence),
                'box_xyxy':[int(x1),int(y1),int(x2),int(y2)]})
        f=dict(item['frame']); f['detections']=ds
        outputs.append({'gt':item['gt'],'frame':f})
        rendered.append(hashlib.sha256(image.tobytes()).hexdigest()); images.append(image)
    return outputs,infer_ms,rendered,images


def actual_e2e(images, model_path):
    """Measure fresh model inference and stateful tracking in the same per-frame wall interval."""
    from types import SimpleNamespace
    from ultralytics import YOLO
    from ultralytics.trackers.byte_tracker import BYTETracker
    from ultralytics.trackers.bot_sort import BOTSORT
    model=YOLO(model_path)
    model.predict(images[0],conf=.1,iou=.7,imgsz=640,device='cpu',verbose=False)
    report={}
    for method in METHODS:
        if method in ('legacy','optimised'):
            tracker=(base.ObjectTrackingService if method=='legacy' else base.Optimised)(flow_service=base.Sink())
        else:
            args=SimpleNamespace(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,
                track_buffer=30,match_thresh=.8,fuse_score=True,with_reid=False,
                proximity_thresh=.5,appearance_thresh=.25,gmc_method='none')
            cls=BYTETracker if method=='bytetrack' else BOTSORT
            tracker={c:cls(args,frame_rate=10) for c in ('car','person')}
        times=[]; detection_count=0
        for f,image in enumerate(images):
            t=time.perf_counter_ns()
            result=model.predict(image,conf=.1,iou=.7,imgsz=640,device='cpu',verbose=False)[0]
            det=[]
            for i,row in enumerate(result.boxes.data.cpu().numpy()):
                x1,y1,x2,y2,conf,cls=row[:6]; cls=int(cls)
                if cls in (0,2): det.append({'id':f'{f}-{i}','class_id':cls,'class_name':'person' if cls==0 else 'car',
                    'confidence':float(conf),'box_xyxy':[int(x1),int(y1),int(x2),int(y2)]})
            detection_count+=len(det)
            if method in ('legacy','optimised'):
                tracker.update({'source_id':'synthetic','source_frame_number':f+1,'timestamp_ms':1000+100*f,
                    'image_width':1280,'image_height':720,'detections':det},[])
            else:
                for kind,instance in tracker.items():
                    ds=[d for d in det if d['class_name']==kind]
                    b=np.array([d['box_xyxy'] for d in ds],dtype=float).reshape(-1,4)
                    z=b.copy();z[:,0]=(b[:,0]+b[:,2])/2;z[:,1]=(b[:,1]+b[:,3])/2
                    z[:,2]=b[:,2]-b[:,0];z[:,3]=b[:,3]-b[:,1]
                    instance.update(SimpleNamespace(xywh=z,conf=np.array([d['confidence'] for d in ds]),
                        cls=np.array([d['class_id'] for d in ds])))
            times.append((time.perf_counter_ns()-t)/1e6)
        report[method]={'p50_ms':float(np.percentile(times,50)),'p95_ms':float(np.percentile(times,95)),
            'p99_ms':float(np.percentile(times,99)),'frames':len(times),'detections':detection_count}
    return report


def main():
    # Fixed sequence and metric protocol: seeds, lines, detector threshold and repeats precede execution.
    corpus={f'{n}_step{step}':base.fixture(n)[::step] for n in (4,12,30) for step in (1,2)}
    model_path=os.environ.get('MESH_YOLO_MODEL')
    if model_path:
        selected=base.fixture(12)[:30]
        generated,inference,render_hashes,images=render_detector_inputs(selected,model_path)
        corpus['rendered_yolo_12'] = generated
    results={}; order=list(METHODS)
    for scene, frames in corpus.items():
        step=2 if scene.endswith('step2') else 1
        base.FPS=10//step
        # With uniform timestamp spacing, tracker buffer is parameterized by fps.
        for method in order:
            for _ in range(WARMUPS): timed(method,frames)
        accum={m:{'times':[],'runs':[]} for m in order}
        for rep in range(REPETITIONS):
            for method in order[rep:]+order[:rep]:
                out,t,resources=measure(method,frames); accum[method]['times']+=t
                accum[method]['runs'].append(resources)
                if rep==0:
                    accum[method]['events']=event_metrics(frames,out)
                    accum[method]['classes']={c:base.evaluate(frames,out,c) for c in ('car','person')}
        for method in order:
            d=accum[method]; t=d.pop('times')
            d.update({'p50_ms':float(np.percentile(t,50)),'p95_ms':float(np.percentile(t,95)),
                      'p99_ms':float(np.percentile(t,99)),'updates_per_second':1000*len(t)/sum(t),'sample_count':len(t)})
            if scene.startswith('rendered_yolo'):
                d['estimated_serial_sum_p95_ms']=float(np.percentile(np.tile(inference,REPETITIONS)+np.array(t),95))
        results[scene]={'frame_count':len(frames),'frame_interval_ms':step*100,'algorithms':accum,
                        'input_sha256':hashlib.sha256(json.dumps(frames,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
    x={'classification':'synthetic; oracle-derived boxes and separately rendered-YOLO detector outputs',
       'seed':SEED,'warmups':WARMUPS,'repetitions':REPETITIONS,'line_x_px':LINE_X,
       'matching':'same-class IoU >= 0.5, one-to-one; adjacent observed boxes only for line crossing',
       'occlusion':'1-5 consecutive frames without matched input; same tracker ID before and immediately after',
       'limitations':'sampled process RSS includes loaded dependencies; CPU process time includes sampler thread; no field data; no GPU; serial sum is an estimate from separately timed inference and tracking',
       'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'fixture_source_sha256':hashlib.sha256(Path(base.__file__).read_bytes()).hexdigest(),
       'environment':{'platform':platform.platform(),'cpu_affinity':process_affinity(),'gpu':'not measured / CPU-only inference',
           'numpy':np.__version__,'python':sys.version,'threads':{k:os.getenv(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS')}},
       'model_sha256':hashlib.sha256(Path(model_path).read_bytes()).hexdigest() if model_path else None,
       'actual_e2e':actual_e2e(images,model_path) if model_path else None,
       'inference_ms':{'p50':float(np.percentile(inference,50)),'p95':float(np.percentile(inference,95)),
           'p99':float(np.percentile(inference,99)),'frames':len(inference)} if model_path else None,
       'rendered_frame_sha256':render_hashes if model_path else None,'results':results}
    print(json.dumps(x,indent=2))


def process_affinity():
    import psutil
    p=psutil.Process()
    return p.cpu_affinity() if hasattr(p,'cpu_affinity') else None

if __name__=='__main__': main()

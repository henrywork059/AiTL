"""OT00 development-only synthetic tracker experiment. No camera images or production changes.

Run with PYTHONPATH pointing at a separately installed TrackEval checkout. This is a
controlled, noisy oracle-input test, not a detector or real-world benchmark.
"""
from __future__ import annotations
import contextlib
import hashlib
import io
import importlib.metadata
import json
import os
import platform
import random
import sys
import subprocess
import time
from pathlib import Path
from math import hypot

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'apps/pc-studio/backend'))
import numpy as np
from app.services.object_tracking import ObjectTrackingService, MAX_MISSED_FRAMES, _box_center, _iou

SEED = 271828
FRAMES = 180
FPS = 10
# Fixed before evaluation: three densities, deterministic crossings and missing detections.
SCENES = {'sparse': 4, 'medium': 12, 'dense': 30}

class Sink:
    def __init__(self): self.events = []
    def record_events(self, events):
        self.events.extend(events)
        return len(events)

class Optimised(ObjectTrackingService):
    """Experiment only; same scoring and stable tie order as production _assign."""
    def _assign(self, detections, *, width, height):
        max_distance = max(45.0, hypot(width, height) * .11)
        limit2 = max_distance * max_distance
        by_class = {}
        for track_id, track in self._tracks.items():
            if track.missed_frames <= MAX_MISSED_FRAMES:
                by_class.setdefault(track.class_name, []).append((track_id, track))
        candidates = []
        for i, detection in enumerate(detections):
            box = [int(x) for x in detection['box_xyxy']]
            x, y = _box_center(box)
            for track_id, track in by_class.get(str(detection.get('class_name') or ''), []):
                dx, dy = x-track.center[0], y-track.center[1]
                # Disjoint boxes with distant centres cannot pass either gate.
                if dx*dx + dy*dy > limit2 and (box[2] <= track.box_xyxy[0] or box[0] >= track.box_xyxy[2] or box[3] <= track.box_xyxy[1] or box[1] >= track.box_xyxy[3]):
                    continue
                distance = hypot(dx, dy)
                overlap = _iou(box, track.box_xyxy)
                if distance <= max_distance or overlap >= .10:
                    candidates.append((distance-overlap*max_distance*.75+track.missed_frames*20., i, track_id))
        assignments, used = {}, set()
        for _, i, track_id in sorted(candidates, key=lambda v:v[0]):
            if i not in assignments and track_id not in used:
                assignments[i] = track_id
                used.add(track_id)
        return assignments

def fixture(n):
    rng = random.Random(SEED + n)
    frames = []
    for f in range(FRAMES):
        gt, det = [], []
        for i in range(n):
            cls = 'car' if i % 2 == 0 else 'person'
            x = 80 + ((i*127 + f*(2 if i%4 < 2 else -2)) % 1040)
            y = 70 + (i*79 % 560)
            w,h = (48,32) if cls == 'car' else (22,48)
            box = [x-w//2,y-h//2,x+w//2,y+h//2]
            gt.append({'id':i,'class_name':cls,'box':box})
            if (f+i*7)%67 in (0,1,2,3,4,5) or rng.random()<.025: continue
            jitter = [rng.randint(-2,2) for _ in range(4)]
            det.append({'id':f'{f}-{i}','class_id':0 if cls == 'person' else 1,'class_name':cls,
                        'confidence':.2 if (f+i)%13==0 else .9,
                        'box_xyxy':[a+b for a,b in zip(box,jitter)]})
        frames.append({'gt':gt,'frame':{'source_id':'synthetic','source_frame_number':f+1,'timestamp_ms':1000+f*100,
            'image_width':1280,'image_height':720,'detections':det}})
    return frames

def run(tracker_cls, frames):
    sink = Sink(); tracker = tracker_cls(flow_service=sink); out=[]; timings=[]
    for item in frames:
        start=time.perf_counter_ns(); result=tracker.update(item['frame'], []); timings.append((time.perf_counter_ns()-start)/1e6)
        out.append(result['detections'])
    return out,timings

def run_ultralytics(tracker_type, frames):
    """Separate class states; output only matched observed input boxes, not filter estimates."""
    from types import SimpleNamespace
    from ultralytics.trackers.byte_tracker import BYTETracker
    from ultralytics.trackers.bot_sort import BOTSORT
    args=SimpleNamespace(track_high_thresh=.25, track_low_thresh=.1, new_track_thresh=.25,
        track_buffer=30, match_thresh=.8, fuse_score=True, with_reid=False,
        proximity_thresh=.5, appearance_thresh=.25, gmc_method='none')
    kind=BYTETracker if tracker_type=='bytetrack' else BOTSORT
    trackers={c:kind(args,frame_rate=FPS) for c in ('car','person')}
    outputs=[]; timings=[]
    for f in frames:
        start=time.perf_counter_ns(); observed=[]
        for cls,tracker in trackers.items():
            detections=[d for d in f['frame']['detections'] if d['class_name']==cls]
            xyxy=np.array([d['box_xyxy'] for d in detections],dtype=float).reshape(-1,4)
            xywh=xyxy.copy()
            xywh[:,0]=(xyxy[:,0]+xyxy[:,2])/2; xywh[:,1]=(xyxy[:,1]+xyxy[:,3])/2
            xywh[:,2]=xyxy[:,2]-xyxy[:,0]; xywh[:,3]=xyxy[:,3]-xyxy[:,1]
            data=SimpleNamespace(xywh=xywh,conf=np.array([d['confidence'] for d in detections]),
                                 cls=np.array([d['class_id'] for d in detections]))
            for row in tracker.update(data):
                idx=int(row[7]); item=dict(detections[idx]); item['track_id']=cls+':'+str(int(row[4]))
                observed.append(item)
        timings.append((time.perf_counter_ns()-start)/1e6); outputs.append(observed)
    return outputs,timings

def evaluate(frames, outputs, cls):
    # TrackEval 12c8791 requires NumPy's removed aliases; no metric logic is modified.
    if not hasattr(np, 'float'): np.float = float
    if not hasattr(np, 'int'): np.int = int
    with contextlib.redirect_stdout(io.StringIO()):
        from trackeval.metrics.hota import HOTA
        from trackeval.metrics.identity import Identity
        from trackeval.metrics.clear import CLEAR
    gt_keys=sorted({g['id'] for f in frames for g in f['gt'] if g['class_name']==cls})
    tr_keys=sorted({d['track_id'] for out in outputs for d in out if d['class_name']==cls and 'track_id' in d})
    gi={k:i for i,k in enumerate(gt_keys)}; ti={k:i for i,k in enumerate(tr_keys)}
    data={'gt_ids':[],'tracker_ids':[],'similarity_scores':[], 'num_gt_ids':len(gi),'num_tracker_ids':len(ti),
          'num_gt_dets':0,'num_tracker_dets':0,'num_timesteps':len(frames)}
    for f,out in zip(frames,outputs):
        g=[x for x in f['gt'] if x['class_name']==cls]; t=[x for x in out if x['class_name']==cls and 'track_id' in x]
        data['gt_ids'].append(np.array([gi[x['id']] for x in g],dtype=int)); data['tracker_ids'].append(np.array([ti[x['track_id']] for x in t],dtype=int))
        data['similarity_scores'].append(np.array([[_iou(a['box'],b['box_xyxy']) for b in t] for a in g], dtype=float).reshape(len(g),len(t)))
        data['num_gt_dets']+=len(g); data['num_tracker_dets']+=len(t)
    h=HOTA().eval_sequence(data); i=Identity({'PRINT_CONFIG': False}).eval_sequence(data); c=CLEAR({'PRINT_CONFIG': False}).eval_sequence(data)
    return {'hota':float(np.mean(h['HOTA'])), 'idf1':float(i['IDF1']), 'id_switches':int(c['IDSW']),
            'gt_detections':data['num_gt_dets'],'output_detections':data['num_tracker_dets']}

def main():
    import psutil  # benchmark-only dependency, not needed by offline regressions
    with contextlib.redirect_stdout(io.StringIO()):
        import trackeval
    try:
        evaluator_commit=subprocess.check_output(['git','-C',str(Path(trackeval.__file__).parent),'rev-parse','HEAD'], stderr=subprocess.DEVNULL, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        evaluator_commit=None
    results={}; all_ms={}; hashes={}
    for name,n in SCENES.items():
        frames=fixture(n); hashes[name]=hashlib.sha256(json.dumps(frames,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        results[name]={}
        for label,tracker in [('legacy',ObjectTrackingService),('optimised',Optimised),('bytetrack',None),('botsort_no_reid',None)]:
            cpu_start=time.process_time(); wall_start=time.perf_counter()
            out, times=run(tracker,frames) if tracker is not None else run_ultralytics('bytetrack' if label=='bytetrack' else 'botsort',frames)
            wall_elapsed=time.perf_counter()-wall_start; cpu_elapsed=time.process_time()-cpu_start
            all_ms.setdefault(label,[]).extend(times)
            results[name][label]={'classes':{cls:evaluate(frames,out,cls) for cls in ('car','person')},
                 'latency_ms_p50':float(np.percentile(times,50)),'latency_ms_p95':float(np.percentile(times,95)),
                 'tracker_updates_per_second':1000*len(times)/sum(times),
                 'process_cpu_seconds':cpu_elapsed, 'wall_seconds':wall_elapsed,
                 'process_cpu_percent_one_core':100*cpu_elapsed/wall_elapsed,
                 'process_rss_bytes_after_run':psutil.Process().memory_info().rss}
    cpu = next((line.split(':',1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines() if line.startswith('model name')),None) if Path('/proc/cpuinfo').exists() else None
    print(json.dumps({'classification':'controlled synthetic noisy oracle-input; no inference', 'seed':SEED,'frames_per_scene':FRAMES,'fps':FPS,'hashes_sha256':hashes,
       'benchmark_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
       'trackeval_commit':evaluator_commit,
       'environment':{'os':platform.platform(),'python':sys.version,'cpu_model':cpu,'architecture':platform.machine(),'logical_cpus':os.cpu_count(),
       'physical_cores':psutil.cpu_count(logical=False),'cpu_affinity':psutil.Process().cpu_affinity() if hasattr(psutil.Process(),'cpu_affinity') else None,
       'ram_bytes':psutil.virtual_memory().total,'process_rss_bytes_after_run':psutil.Process().memory_info().rss,'gpu':'not measured',
       'numpy':np.__version__,'scipy':__import__('scipy').__version__,'torch':__import__('torch').__version__,'ultralytics':importlib.metadata.version('ultralytics'),'ultralytics_config':{'track_high_thresh':.25,'track_low_thresh':.1,'new_track_thresh':.25,'track_buffer':30,'match_thresh':.8,'fuse_score':True,'with_reid':False,'gmc_method':'none'},'thread_env':{k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')}},'results':results},indent=2))
if __name__=='__main__': main()

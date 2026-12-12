"""Unannotated six-frame YOLO smoke test; not a tracking accuracy evaluation.
Source: Maximilian Schönherr, Cars Passing by at Night (2024), CC BY-SA 4.0,
https://commons.wikimedia.org/wiki/File:Cars_Passing_by_at_Night.webm
Run with VIDEO_PATH and MODEL_PATH; no video, image, identities or boxes are saved.
"""
import hashlib,json,os,time
from pathlib import Path
import cv2
from ultralytics import YOLO
import ot00_synthetic_benchmark as benchmark

def main():
    video=Path(os.environ['VIDEO_PATH']);weights=Path(os.environ['MODEL_PATH'])
    assert hashlib.sha1(video.read_bytes()).hexdigest()=='5d72933f921bcd3dda2a16ba73405deaead8a2fe'
    model=YOLO(str(weights));capture=cv2.VideoCapture(str(video));frames=[]
    for i,n in enumerate((120,128,136,144,152,160)):
        capture.set(cv2.CAP_PROP_POS_FRAMES,n);ok,img=capture.read()
        if not ok:raise RuntimeError(f'Cannot read {n}')
        img=cv2.resize(img,(640,360)); result=model.predict(img,conf=.1,iou=.7,imgsz=640,device='cpu',verbose=False)[0]
        ds=[]
        for j,row in enumerate(result.boxes.data.cpu().numpy()):
            x1,y1,x2,y2,c,cls=row[:6];cls=int(cls)
            if cls not in (0,2):continue
            ds.append({'id':f'{i}-{j}','class_name':'person' if cls==0 else 'car','class_id':cls,
                       'confidence':float(c),'box_xyxy':[int(x1),int(y1),int(x2),int(y2)]})
        frames.append({'frame':{'source_id':'wiki_smoke','source_frame_number':i+1,'timestamp_ms':1000+333*i,
                       'image_width':640,'image_height':360,'detections':ds},'gt':[]})
    capture.release();benchmark.FPS=3;methods={}
    for label,cls in [('legacy',benchmark.ObjectTrackingService),('optimised',benchmark.Optimised),('bytetrack',None),('botsort_no_reid',None)]:
        outputs,_=benchmark.run(cls,frames) if cls else benchmark.run_ultralytics('bytetrack' if label=='bytetrack' else 'botsort',frames)
        methods[label]={'observed_outputs':sum('track_id' in d for out in outputs for d in out)}
    print(json.dumps({'classification':'real video, unannotated, moving camera; smoke test only',
        'source':'https://commons.wikimedia.org/wiki/File:Cars_Passing_by_at_Night.webm',
        'author':'Maximilian Schönherr','license':'CC BY-SA 4.0','video_sha1':hashlib.sha1(video.read_bytes()).hexdigest(),
        'model_sha256':hashlib.sha256(weights.read_bytes()).hexdigest(),'frames':[120,128,136,144,152,160],
        'fps_source':24,'image_size':[640,360],'confidence_threshold':.1,
        'detector_input_counts':[len(f['frame']['detections']) for f in frames], 'methods':methods,
        'limitations':'No independent labels, no accuracy, ID switch or counting evaluation; dark moving-camera footage; no retained imagery or persistent IDs.'},indent=2))
if __name__=='__main__':main()

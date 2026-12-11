"""Offline crossing evaluation; synthetic lifecycle resets are explicit inputs.

Adjacent observations only. Events match by class, direction, <=300ms and <=50px
along the line using deterministic maximum-cardinality bipartite matching.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class Event:
    t: int
    y: float
    direction: int
    label: str
    identity: str


def crossing(a,b,line_x=640):
    x0,y0=a;x1,y1=b
    if not (x0<line_x<=x1 or x1<line_x<=x0):return None
    frac=(line_x-x0)/(x1-x0)
    return (y0+frac*(y1-y0),1 if x1>x0 else -1)


def extract(frames, *, identity_key, box_key, line_x=640, reset_key='resets', once=False):
    """Each frame has time_ms, objects and reset identities; no crossing across gaps."""
    events=[];previous={};counted=set()
    for frame in frames:
        now={}
        for item in frame['objects']:
            ident=str(item[identity_key]);box=item[box_key];x=(box[0]+box[2])/2;y=(box[1]+box[3])/2
            now[ident]=(x,y,item['class_name'])
            if ident in frame.get(reset_key,()):
                counted.discard(ident)
                continue
            if ident not in previous or ident in counted:continue
            px,py,label=previous[ident]
            if label!=item['class_name']:continue
            c=crossing((px,py),(x,y),line_x)
            if c:
                events.append(Event(frame['time_ms'],c[0],c[1],label,ident))
                if once:counted.add(ident)
        previous=now
    return events


def match_events(gt: Iterable[Event],pred: Iterable[Event],*,time_ms=300,distance_px=50):
    gt=list(gt);pred=list(pred); adjacency=[]
    for p in pred:
        options=[(abs(p.t-g.t),abs(p.y-g.y),i) for i,g in enumerate(gt)
                 if p.label==g.label and p.direction==g.direction and abs(p.t-g.t)<=time_ms and abs(p.y-g.y)<=distance_px]
        adjacency.append([i for _,_,i in sorted(options)])
    owners={}
    def augment(p,seen):
        for g in adjacency[p]:
            if g in seen:continue
            seen.add(g)
            if g not in owners or augment(owners[g],seen):owners[g]=p;return True
        return False
    for p in range(len(pred)):augment(p,set())
    tp=len(owners);fp=len(pred)-tp;fn=len(gt)-tp
    return {'gt_events':len(gt),'predicted_events':len(pred),'tp':tp,'fp':fp,'fn':fn,
            'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,
            'absolute_count_error':abs(len(pred)-len(gt)),
            'relative_count_error':abs(len(pred)-len(gt))/len(gt) if gt else None}

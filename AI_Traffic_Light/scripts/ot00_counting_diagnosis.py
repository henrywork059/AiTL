"""Attribute ground-truth crossings in the existing dense synthetic fixture."""
import json
from ot00_synthetic_benchmark import fixture,run,ObjectTrackingService

def main():
    frames=fixture(30); tracked,_=run(ObjectTrackingService,frames)
    events=[]
    for i in range(1,len(frames)):
        previous={g['id']:g for g in frames[i-1]['gt']}
        for g in frames[i]['gt']:
            old=previous[g['id']];x=(g['box'][0]+g['box'][2])/2;p=(old['box'][0]+old['box'][2])/2
            if not (p<640<=x or x<640<=p):continue
            oid=g['id']
            def lookup(items,number):return next((d for d in items if d['id']==f'{number}-{oid}'),None)
            det0=lookup(frames[i-1]['frame']['detections'],i-1);det1=lookup(frames[i]['frame']['detections'],i)
            a=lookup(tracked[i-1],i-1);b=lookup(tracked[i],i)
            reason='missing_input' if not det0 or not det1 else ('track_changed' if a.get('track_id')!=b.get('track_id') else 'same_id')
            events.append({'frame':i+1,'object':oid,'previous_x':p,'current_x':x,'wraparound_jump':abs(x-p)>500,'input_and_track':reason})
    print(json.dumps({'classification':'synthetic attribution; not field evidence','line_x':640,'events':events,
        'total':len(events),'wraparound':sum(e['wraparound_jump'] for e in events),
        'missing_input':sum(e['input_and_track']=='missing_input' for e in events),
        'track_changed':sum(e['input_and_track']=='track_changed' for e in events),
        'same_id':sum(e['input_and_track']=='same_id' for e in events),
        'limitation':'event attribution uses synthetic detection IDs; original 12/20 aggregated counts include independent predicted events and cannot be interpreted as 12 matched true positives'},indent=2))
if __name__=='__main__':main()

from ot00_matched_events import Event,extract,match_events

def frame(t,x,identity='1',reset=False,label='car'):
    return {'time_ms':t,'resets':[identity] if reset else [],'objects':[{'id':identity,'class_name':label,'box':[x-5,95,x+5,105]}]}
def main():
    assert len(extract([frame(0,620),frame(100,660)],identity_key='id',box_key='box'))==1
    assert not extract([frame(0,620),frame(100,660,reset=True)],identity_key='id',box_key='box')
    assert not extract([frame(0,620),{'time_ms':100,'objects':[]},frame(200,660)],identity_key='id',box_key='box')
    assert not extract([frame(0,620),frame(100,660,'2')],identity_key='id',box_key='box')
    a=[Event(100,100,1,'car','a'),Event(100,120,1,'car','b')]
    b=[Event(110,103,1,'car','x'),Event(120,120,1,'car','y'),Event(100,100,-1,'car','z')]
    m=match_events(a,b);assert (m['tp'],m['fp'],m['fn'])==(2,1,0),m
    assert match_events(a,[Event(800,100,1,'car','x')])['tp']==0
    # Nearby boxes may jitter across the line more than once; once-per-track mode suppresses repeats.
    fs=[frame(0,639),frame(100,641),frame(200,639),frame(300,641)]
    assert len(extract(fs,identity_key='id',box_key='box'))==3
    assert len(extract(fs,identity_key='id',box_key='box',once=True))==1
    # Maximum cardinality must recover a valid assignment where greedy ordering fails.
    ambiguous=match_events([Event(0,100,1,'car','a'),Event(0,140,1,'car','b')],
                           [Event(0,110,1,'car','x'),Event(0,70,1,'car','y')])
    assert ambiguous['tp']==2,ambiguous
    # Duplicate predictions cannot consume the same ground truth twice.
    m=match_events([a[0]],[b[0],b[0]]);assert (m['tp'],m['fp'],m['fn'])==(1,1,0)
    print('[PASS] lifecycle reset, missing, ID changes, jitter, one-to-one and tolerance checks')
    return 0
if __name__=='__main__':raise SystemExit(main())

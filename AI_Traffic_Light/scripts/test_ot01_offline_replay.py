from ot01_offline_replay import replay
class Engine:
    def update(self,ds):return [(0,'1')] if ds else []
def frame(n,box):
    return {'observation':{'source_id':'sim','frame_number':n,'received_at_ms':n*100,'width':640,'height':480,'provenance':'simulation'},
            'detections':[{'label':'car','box':box,'confidence':.9}] if box else []}
def main():
    result=replay([frame(1,[10,10,30,30]),frame(2,[20,10,40,30]),frame(3,None)],Engine)
    assert [r[0]['state'] for r in result]==['observed','observed','predicted']
    assert result[-1][0]['observed_at_ms']==200
    try:replay([frame(1,[10,10,30,30]),frame(1,[10,10,30,30])],Engine);raise AssertionError('replay accepted')
    except ValueError:pass
    print('[PASS] isolated offline replay preserves timestamps and prediction states')
    return 0
if __name__=='__main__':raise SystemExit(main())

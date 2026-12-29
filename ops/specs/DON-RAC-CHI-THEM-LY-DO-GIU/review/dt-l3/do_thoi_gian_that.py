import sys,os,json
from pathlib import Path
R=Path(__file__).resolve().parent; sys.path.insert(0,str(R))
from do_doc_lap import T,pair,emit
# Same start time and filesystem for both versions; wall-clock advances by actual elapsed process time.
CHEN='''
import time,sys
from datetime import datetime as RealDateTime
start=time.monotonic()
class Clock(RealDateTime):
    @classmethod
    def now(cls,tz=None): return cls.fromtimestamp(1893456000+time.monotonic()-start,tz)
m.datetime=Clock
old_age=m.con_moi
def measured(p):
    dt=time.monotonic()-start; keep=old_age(p)
    print('MEASURE',dt,keep,file=sys.stderr)
    return keep
m.con_moi=measured
'''
measure=[]
for step in range(4):
    with T.kho() as k:
        k.nhanh('x'); root,c=T.dung_may(k,'c1','x')
        boundary=0 if step==0 else cutoff
        for p in c.rglob('*'):
            if '.git' not in p.relative_to(c).parts: os.utime(p,(1893456000-86400+boundary,)*2)
        rows=pair(k,['--kho',root,'--sao-luu',k.t/'sao_luu'],lambda:{'con':c.exists()},chen=CHEN)
        emit({'step':step,'boundary':boundary,'rows':rows})
        if step==0:
            times=[float(r['stderr'].split('MEASURE ')[1].split()[0]) for r in rows]
            cutoff=sum(times)/2
        else: measure.append(rows[0]['con'] and not rows[1]['con'])
assert any(measure),measure
emit({'REPRODUCED':sum(measure),'runs':len(measure)})

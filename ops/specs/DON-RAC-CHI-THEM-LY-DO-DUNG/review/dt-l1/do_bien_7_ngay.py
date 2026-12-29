import sys, json
from pathlib import Path
S=Path(__file__).resolve().parent
sys.path.insert(0,str(S/'kho-thu/ops'))
import don_rac_test as T
M=T.MA['don_rac']; B=S/'don_rac_nen.py'; D=S/'db_7_ngay.py'
old='datetime.strptime(bn.d["luc_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)'
s=M.read_text(); assert s.count(old)==1
D.write_text(s.replace(old,'datetime.now(timezone.utc)'))
GHIM='''from datetime import datetime as D, timezone
class Clock(D):
    calls=0
    @classmethod
    def now(cls,tz=None):
        cls.calls+=1
        return D.fromtimestamp(1893456000 if cls.calls==1 else 1893456002,tz)
m.datetime=Clock
init=m.TienDo.__init__
def init_sau_nguong(self,*args,**kw):
    init(self,*args,**kw)
    assert m.datetime.now(timezone.utc).timestamp()==1893456002
m.TienDo.__init__=init_sau_nguong
'''
for ten,ma,keep in [('base',B,True),('candidate',M,True),('mutant_read_clock_late',D,False)]:
  T.MA['don_rac']=ma
  with T.kho() as k:
    k.nhanh('cu',luc='2029-12-25T00:00:01Z'); k.gop('cu')
    rc,d,e=k.chay('nhanh',ap=True,rc_mong=None,chen=GHIM)
    assert rc==0 and k.con('cu')==keep,(ten,rc,d,e)
    print(json.dumps(dict(version=ten,rc=rc,receipt_time=d['luc_utc'],time_after_extra_checks='2030-01-01T00:00:02Z',commit_time='2029-12-25T00:00:01Z',kept=k.con('cu'),result=T.tt(d,'nhanh','cu'),passed=True)),flush=True)
print('PASS 3/3; mutant breaks the keep-at-receipt-time assertion')

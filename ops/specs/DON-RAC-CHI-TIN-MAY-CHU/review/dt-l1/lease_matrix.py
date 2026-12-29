import sys,json
from pathlib import Path
sys.path.insert(0,'ops')
import don_rac_test as T
rows=[]
base=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py'); trial=T.MA['don_rac']
# Test-only rejection probe: verifies the two Git entry paths agree before a cleanup run.
probe="""orig=m.dung_guong
def measure(a):
    g=orig(a)
    rc,o,e=m.chay(['git','-C',g,'rev-parse','--absolute-git-dir'])
    if rc or m.Path(o.decode().strip()).resolve()!=g.resolve():
        raise m.Dung(3,'TEST_IDENTITY_MISMATCH')
    return g
m.dung_guong=measure
"""
for layout in ('normal','directory','gitfile','symlink'):
  for mode in ('baseline','trial','identity_probe'):
    T.MA['don_rac']=base if mode=='baseline' else trial
    with T.kho() as k:
      k.nhanh('active'); k.gop('active')
      p,v=k.lease('hold',7,'active'); k.nhanh('ops/holder',tep={p:v})
      k.chay('nhanh',rc_mong=0)
      if layout=='directory': T.g(k.t,'init','-q','--bare',k.t/'guong'/'.git')
      elif layout in ('gitfile','symlink'):
        other=k.t/'other.git'; T.g(k.t,'init','-q','--bare',other)
        if layout=='gitfile': (k.t/'guong'/'.git').write_text('gitdir: '+str(other)+'\n')
        else: (k.t/'guong'/'.git').symlink_to(other)
      rc,d,e=k.chay('nhanh',ap=True,rc_mong=None,chen=probe if mode=='identity_probe' else None)
      kept=k.con('active')
      expected_kept=mode!='trial' or layout=='normal'
      row=dict(layout=layout,mode=mode,rc=rc,kept=kept,result=T.tt(d,'nhanh','active') if d else None,probe_seen='TEST_IDENTITY_MISMATCH' in e,ok=kept==expected_kept)
      rows.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/lease-matrix.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
assert all(x['ok'] for x in rows)
assert all(x['probe_seen'] and x['rc']==3 for x in rows if x['mode']=='identity_probe' and x['layout']!='normal')

import sys,json
from pathlib import Path
sys.path.insert(0,'ops')
import don_rac_test as T
rows=[]
for kind in ('ordinary','kept','linked','app','ordinary_mutant'):
  with T.kho() as k:
    k.nhanh('x')
    root,c=T.dung_may(k,'c1','x')
    T.g(c,'commit','-q','--allow-empty','-m','private')
    own=T.g(c,'rev-parse','HEAD')
    extras=[]
    if kind=='kept':
      keep=k.t/'keep.txt'; keep.write_text(str(c)+'\n'); extras=['--giu',keep]
    if kind=='linked':
      T.g(c,'worktree','add','-q','--detach',k.t/'dependent','origin/x')
    if kind=='app':
      parent=k.t/'.claude'/'worktrees'; parent.mkdir(parents=True)
      moved=parent/'c1'; c.rename(moved); c=moved
      extras=['--goc-clone',parent]
    T.lam_cu(c)
    rc,d,e=k.chay('may',them=['--kho',root,'--sao-luu',k.t/'save',*extras],rc_mong=0,chen='m.neo_may_chu=lambda *a: True' if kind=='ordinary_mutant' else None)
    exists_remote=T.subprocess.run([T.GIT_THAT,'--git-dir='+str(k.mc),'cat-file','-e',own],capture_output=True).returncode==0
    result=T.tt(d,'thu_muc',c)
    old_red=not exists_remote and result[1]!='D8.neo'
    allowed=result[1] in ('D8.app','D8.giu','D8.worktree','D8.nhieu_packet')
    revised_red=not allowed and old_red
    row=dict(kind=kind,rc=rc,private_oid=own,server_has_oid=exists_remote,result=result,literal_T5_red=old_red,scoped_T5_red=revised_red)
    rows.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
assert all(not r['server_has_oid'] for r in rows)
assert [r['literal_T5_red'] for r in rows]==[False,True,True,True,True]
assert [r['scoped_T5_red'] for r in rows]==[False,False,False,False,True]
# Negative controls for the proposed decision table, not claims of a product run.
assert (('se_lam',None)[1]!='D8.neo')
Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-0340943d-data/t5-oracle.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))

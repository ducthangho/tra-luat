import sys,json,subprocess
from pathlib import Path
trial=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1');sys.path.insert(0,str(trial/'ops'))
import don_rac_test as T
for kind in ('ordinary','kept','linked','app','broken_head','broken_head_core_worktree'):
 with T.kho() as k:
  k.nhanh('x');root,c=T.dung_may(k,'c1','x');_,control=T.dung_may(k,'c2','x')
  T.g(c,'commit','-q','--allow-empty','-m','private');own=T.g(c,'rev-parse','HEAD');extras=[]
  if kind=='kept':
   keep=k.t/'keep.txt';keep.write_text(str(c)+'\n');extras=['--giu',keep]
  elif kind=='linked':T.g(c,'worktree','add','-q','--detach',k.t/'dependent','origin/x')
  elif kind=='app':
   parent=k.t/'.claude'/'worktrees';parent.mkdir(parents=True);moved=parent/'c1';c.rename(moved);c=moved;extras=['--goc-clone',parent]
  elif kind.startswith('broken_head'):
   (c/'.git/HEAD').unlink()
   if kind.endswith('core_worktree'):T.g(root,'config','core.worktree',c)
  T.lam_cu(c)
  hand=subprocess.run([T.GIT_THAT,'-C',str(c),'rev-parse','HEAD'],capture_output=True)
  pinned=subprocess.run([T.GIT_THAT,'-C',str(c),'--git-dir='+str(c/'.git'),'--work-tree='+str(c),'rev-parse','HEAD'],capture_output=True)
  rc,d,e=k.chay('may',them=['--kho',root,'--sao-luu',k.t/'save',*extras],rc_mong=None)
  result=T.tt(d,'thu_muc',c)
  row={'kind':kind,'tool_rc':rc,'result':result,'manual_rc':hand.returncode,'manual_head':hand.stdout.decode().strip(),'pinned_rc':pinned.returncode,'parent_head':T.g(root,'rev-parse','HEAD'),'original_private_head':own,'control':T.tt(d,'thu_muc',control)}
  if kind.startswith('broken_head'):
   assert rc==0 and result==('khong_do_duoc','D8.neo') and hand.returncode==0 and pinned.returncode!=0
   row['T5_literal_correct']=False;row['T5_pinned_correct']=True
  print(json.dumps(row,ensure_ascii=False),flush=True)

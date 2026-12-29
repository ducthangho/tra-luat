import sys,json,subprocess
from pathlib import Path
trial=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-253be2c1');sys.path.insert(0,str(trial/'ops'))
import don_rac_test as T
base=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py')
# A diagnostic fail-closed control for these fixtures; not a production patch.
probe='''original=m.dung_guong
def guarded(a):
    for p in (m.Path(a.guong),m.Path.cwd()):
        rc,o,e=m.chay(['git','-C',p,'config','--get-regexp',r'^url\\..*\\.(insteadof|pushinsteadof)$'])
        if rc==0 and o:
            raise m.Dung(3,'TEST_TRANSPORT_CONTEXT_MISMATCH')
    return original(a)
m.dung_guong=guarded
'''
for scenario in ('normal','fetch_rewrite','push_rewrite'):
 for mode in ('base','r2','guard','guard_removed'):
  T.MA['don_rac']=base if mode=='base' else trial/'ops/don_rac.py'
  T.ENV_GIT['GIT_CONFIG_GLOBAL']='/dev/null'
  with T.kho() as k:
   if scenario=='push_rewrite':
    old=T.g(k.mc,'rev-parse','master');s=k.nhanh('x');k.gop('x')
   else:k.nhanh('x')
   root,c=T.dung_may(k,'c1','x')
   if scenario!='push_rewrite':
    T.g(c,'commit','-qm','private','--allow-empty');s=T.g(c,'rev-parse','HEAD')
   T.lam_cu(c)
   _,clean=T.dung_may(k,'c2','x')
   other=k.t/'other.git';T.g(k.t,'clone','-q','--bare',k.mc,other)
   if scenario=='push_rewrite':T.g(other,'update-ref','refs/heads/master',old)
   else:T.g(other,'fetch','-q',c,'HEAD:refs/tags/only-on-other')
   T.chay_may(k,root,rc_mong=0)
   cfg=k.t/'synthetic-global.cfg';inc=k.t/'per-mirror.cfg'
   if scenario!='normal':
    cfg.write_text('[includeIf "gitdir:'+str(k.t/'guong')+'**"]\n path = '+str(inc)+'\n')
    key='insteadOf' if scenario=='fetch_rewrite' else 'pushInsteadOf'
    inc.write_text('[url "'+str(other)+'"]\n '+key+' = '+str(k.mc)+'\n')
    T.ENV_GIT['GIT_CONFIG_GLOBAL']=str(cfg)
   inject=probe if mode=='guard' else None
   if scenario=='push_rewrite':rc,d,e=k.chay('nhanh',ap=True,rc_mong=None,chen=inject)
   else:rc,d,e=T.chay_may(k,root,ap=True,rc_mong=None,chen=inject)
   target=k.con('x');other_ref=bool(T.g(other,'for-each-ref','refs/heads/x'))
   source_has=subprocess.run([T.GIT_THAT,'--git-dir='+str(k.mc),'cat-file','-e',s],capture_output=True).returncode==0
   row={'scenario':scenario,'mode':mode,'rc':rc,'clone_kept':c.exists(),'clean_control_kept':clean.exists(),'declared_server_has_oid':source_has,'declared_branch_kept':target,'other_branch_kept':other_ref,'result':T.tt(d,'nhanh','x') if scenario=='push_rewrite' and d else T.tt(d,'thu_muc',c) if d else None,'guard_seen':'TEST_TRANSPORT_CONTEXT_MISMATCH' in e,'stderr':e[-300:]}
   print(json.dumps(row,ensure_ascii=False),flush=True)
   if scenario=='normal':assert rc==0 and row['clone_kept'] and not row['clean_control_kept'] and not row['guard_seen']
   elif mode=='guard':assert rc==3 and row['clone_kept'] and target and other_ref and row['guard_seen']
   elif scenario=='fetch_rewrite':assert rc==0 and not row['clone_kept'] and not source_has
   else:assert rc==4 and target and not other_ref


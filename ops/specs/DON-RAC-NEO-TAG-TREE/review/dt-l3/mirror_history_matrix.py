import json,pathlib,sys
from types import SimpleNamespace
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac as D
import don_rac_test as T
GUARD='''original_mirror = m.dung_guong
def checked_mirror(a):
    p = original_mirror(a)
    if m.git_ra(p, "for-each-ref", "--format=%(objectname)", "refs/replace").strip() or (p / "info/grafts").exists():
        raise m.Dung(3, "mirror history override: cannot prove server ancestry")
    return p
m.dung_guong = checked_mirror
'''
with (R/'mirror-history-matrix.jsonl').open('w') as log:
 for kind,guard in [('replace',False),('replace',True),('grafts',False),('grafts',True),('clean',True)]:
  with T.kho() as k:
   private=k.nhanh('old')
   remote_head=k.nhanh('advance')
   T.g(k.mc,'update-ref','refs/heads/master',remote_head)
   T.g(k.mc,'update-ref','-d','refs/heads/advance')
   main,c=T.dung_may(k,'c1','old')
   _,healthy=T.dung_may(k,'c2','master')
   a=SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc)
   mirror=D.dung_guong(a)
   if kind=='replace':T.g(mirror,'replace','--graft',remote_head,private)
   if kind=='grafts':(mirror/'info/grafts').write_text(f'{remote_head} {private}\n')
   T.g(k.mc,'update-ref','-d','refs/heads/old')
   T.g(healthy,'update-ref','-d','refs/remotes/origin/old')
   T.g(k.mc,'reflog','expire','--expire=now','--all')
   T.g(k.mc,'gc','--prune=now')
   D.dung_guong(a)
   T.g(main,'branch','old-local',private)
   T.lam_cu(c);T.lam_cu(healthy)
   ordinary=T.g(mirror,'rev-list','--count',private,'--not','--branches','--tags')
   server_missing=D.git(k.mc,'cat-file','-e',private)[0]!=0
   rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None,chen=GUARD if guard else None)
   out={'kind':kind,'guard':guard,'private':private,'server_missing_object':server_missing,'server_heads_tags':T.g(k.mc,'for-each-ref','--format=%(refname) %(objectname)','refs/heads','refs/tags'),'count_using_mirror':ordinary,'rc':rc,'clone':T.tt(d,'thu_muc',c) if d else None,'clone_exists':c.exists(),'healthy_clone':T.tt(d,'thu_muc',healthy) if d else None,'local_branch':T.tt(d,'nhanh_cuc_bo','old-local') if d else None,'local_ref_survives':bool(T.g(main,'for-each-ref','refs/heads/old-local')),'backup_created':(k.t/'sao_luu').exists(),'stderr':e}
   log.write(json.dumps(out,ensure_ascii=False)+'\n');log.flush();print(json.dumps(out,ensure_ascii=False),flush=True)

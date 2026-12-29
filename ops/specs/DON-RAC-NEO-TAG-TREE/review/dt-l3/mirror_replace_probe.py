import json,pathlib,sys
from types import SimpleNamespace
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac as D
import don_rac_test as T
with T.kho() as k:
 private=k.nhanh('old')
 main,c=T.dung_may(k,'c1','old')
 a=SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc)
 mirror=D.dung_guong(a)
 head=T.g(k.mc,'rev-parse','master')
 # A temporary graft made while inspecting old history, left in the managed mirror.
 # The old branch is later removed from the actual server.
 T.g(mirror,'replace','--graft',head,private)
 T.g(k.mc,'update-ref','-d','refs/heads/old')
 D.dung_guong(a)
 ordinary=T.g(mirror,'rev-list','--count',private,'--not','--branches','--tags')
 raw=T.g(mirror,'-c','core.useReplaceRefs=false','rev-list','--count',private,'--not','--branches','--tags')
 anchored=D.neo_may_chu(SimpleNamespace(g=mirror),c,False,None)
 T.g(main,'branch','old-local',private)
 T.lam_cu(c)
 rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
 out={'private':private,'server_heads_tags':T.g(k.mc,'for-each-ref','--format=%(refname) %(objectname)','refs/heads','refs/tags'),'mirror_extra':T.g(mirror,'for-each-ref','--format=%(refname) %(objectname)','refs/replace'),'count_with_replace':ordinary,'count_raw':raw,'neo':anchored,'rc':rc,'clone':T.tt(d,'thu_muc',c),'clone_exists':c.exists(),'local_branch':T.tt(d,'nhanh_cuc_bo','old-local'),'local_ref_survives':bool(T.g(main,'for-each-ref','refs/heads/old-local')),'backup_created':(k.t/'sao_luu').exists(),'stderr':e}
 print(json.dumps(out,ensure_ascii=False))
 (R/'mirror-replace.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))

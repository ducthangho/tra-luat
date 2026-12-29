import sys,json,importlib.util
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate'/'ops'))
import don_rac as D
import don_rac_test as T
s=importlib.util.spec_from_file_location('baseline',Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py'))
B=importlib.util.module_from_spec(s);s.loader.exec_module(B)
for namespace in ('refs/worktree/checkpoint','refs/bisect/good-test','refs/rewritten/checkpoint','refs/stash'):
    with T.kho() as k:
        main,c=T.dung_may(k,'c1','master')
        w=k.t/'linked'
        T.g(main,'worktree','add','-q','--detach',w,'HEAD')
        private=T.g(w,'commit-tree','HEAD^{tree}','-p','HEAD','-m','private checkpoint')
        T.g(w,'update-ref',namespace,private)
        common_sees=bool(T.g(main,'for-each-ref',namespace))
        mirror=D.dung_guong(SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc))
        old=B.neo_may_chu(SimpleNamespace(g=mirror),w,True,None)
        new=D.neo_may_chu(SimpleNamespace(g=mirror),w,True,None)
        T.lam_cu(w)
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
        common_after=bool(T.g(main,'for-each-ref',namespace))
        print(json.dumps({'namespace':namespace,'private':private,'common_sees_before':common_sees,
            'server_missing':D.git(k.mc,'cat-file','-e',private)[0]!=0,'baseline_neo':old,'candidate_neo':new,
            'rc':rc,'receipt':T.tt(d,'thu_muc',w),'exists':w.exists(),'common_sees_after':common_after,
            'object_still_in_common_store':D.git(main,'cat-file','-e',private)[0]==0,
            'backup_created':(k.t/'sao_luu').exists(),'stderr':e},ensure_ascii=False),flush=True)

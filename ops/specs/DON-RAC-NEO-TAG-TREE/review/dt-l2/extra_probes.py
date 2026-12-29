import sys, json
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate'/'ops'))
import don_rac as D
import don_rac_test as T

def emit(name, **data): print(json.dumps({'case':name,**data},ensure_ascii=False),flush=True)

def worktree_private_ref():
    with T.kho() as k:
        main,c=T.dung_may(k,'c1','master')
        w=k.t/'linked'
        T.g(main,'worktree','add','-q','--detach',w,'HEAD')
        private=T.g(w,'commit-tree','HEAD^{tree}','-p','HEAD','-m','private worktree checkpoint')
        T.g(w,'update-ref','refs/worktree/checkpoint',private)
        T.lam_cu(w)
        mirror=D.dung_guong(SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc))
        neo=D.neo_may_chu(SimpleNamespace(g=mirror),w,True,None)
        before=T.g(w,'for-each-ref','--format=%(refname) %(objectname)','refs/worktree')
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
        surviving=T.g(main,'for-each-ref','--format=%(objectname)')
        emit('worktree_private_ref',private=private,server_missing=D.git(k.mc,'cat-file','-e',private)[0]!=0,
             before=before,neo=neo,rc=rc,receipt=T.tt(d,'thu_muc',w),exists=w.exists(),
             private_ref_survives=private in surviving,stderr=e)

def ancestor_tag_only():
    with T.kho() as k:
        first=k.nhanh('x')
        descendant=k.nhanh('next',tu='x')
        T.g(k.mc,'tag','-am','server tag history','hold','next')
        main,c=T.dung_may(k,'c1','x')
        T.g(k.mc,'branch','-D','x','next')
        T.lam_cu(c)
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
        emit('ancestor_tag_only',rc=rc,receipt=T.tt(d,'thu_muc',c),exists=c.exists(),stderr=e)

def nested_inner_only():
    with T.kho() as k:
        T.g(k.mc,'tag','-am','inner','inner','master')
        T.g(k.mc,'tag','-am','outer','outer','inner')
        main,c=T.dung_may(k,'c1','master')
        T.g(c,'tag','-d','outer')
        T.g(k.mc,'tag','-d','inner')
        T.lam_cu(c)
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
        emit('nested_inner_only',rc=rc,receipt=T.tt(d,'thu_muc',c),exists=c.exists(),stderr=e)

def removed_light_commit_tag():
    with T.kho() as k:
        T.g(k.mc,'tag','removed','master')
        main,c=T.dung_may(k,'c1','master')
        T.g(k.mc,'tag','-d','removed')
        T.lam_cu(c)
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None)
        emit('removed_light_commit_tag',rc=rc,receipt=T.tt(d,'thu_muc',c),exists=c.exists(),stderr=e)

for f in (worktree_private_ref,ancestor_tag_only,nested_inner_only,removed_light_commit_tag):
    f()
old='    head = git_ra(p, "rev-parse", "HEAD").strip()\n'
new=old+'    tags = git_ra(p, "for-each-ref", "--format=%(objectname)", "refs/tags").split()\n    if tags:\n        raise Dung(3, f"UNRELATED_IO_BEFORE_NEO {tags[0]}")\n'
for name in ('m13n1_tag_tren_may_chu_kieu_nao_cung_neo','m13n2_doi_tuong_chi_o_clone_thi_giu'):
    grade,output=T.chay_dot_bien('io_before_neo_with_oid','don_rac',old,new,name)
    emit('unrelated_io_with_oid',target=name,grade=grade,output=output)

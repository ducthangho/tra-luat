import json,sys
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac as D
import don_rac_test as T
GUARD='''original_lenh_may = m.lenh_may
def guarded_may(a,bn):
    selector_names = ('GIT_DIR','GIT_COMMON_DIR','GIT_WORK_TREE','GIT_OBJECT_DIRECTORY','GIT_ALTERNATE_OBJECT_DIRECTORIES','GIT_INDEX_FILE','GIT_SHALLOW_FILE','GIT_CONFIG_PARAMETERS','GIT_CONFIG_COUNT')
    if any(name in m.os.environ for name in selector_names):
        raise m.Dung(3, 'REVIEW_GIT_CONTEXT')
    return original_lenh_may(a,bn)
m.lenh_may = guarded_may
'''
rows=[]
for mode in ('baseline','candidate','guarded','guard-removed'):
  for selectors in ('none','dir-worktree','common-worktree','dir-only'):
    for tree in (False,True):
      with T.kho() as k:
        k.nhanh('x')
        if tree:T.g(k.mc,'tag','server-tree','master^{tree}')
        main,c=T.dung_may(k,'private','master')
        private=T.g(c,'hash-object','-w','--stdin',nhap=b'PRIVATE BLOB\n')
        T.g(c,'tag','private-blob',private)
        T.lam_cu(c)
        D.dung_guong(SimpleNamespace(guong=k.t/'guong',lenh='may',remote=k.mc))
        T.g(k.w,'checkout','-q','--detach','master')
        if selectors=='dir-worktree':k.env_them={'GIT_DIR':str(k.w/'.git'),'GIT_WORK_TREE':str(k.w)}
        elif selectors=='common-worktree':k.env_them={'GIT_COMMON_DIR':str(k.w/'.git'),'GIT_WORK_TREE':str(k.w)}
        elif selectors=='dir-only':k.env_them={'GIT_DIR':str(k.w/'.git')}
        T.MA['don_rac']=R/('baseline_don_rac.py' if mode=='baseline' else 'candidate/ops/don_rac.py')
        chen=GUARD if mode=='guarded' else GUARD.replace('if any(name in m.os.environ for name in selector_names):','if False:') if mode=='guard-removed' else None
        rc,d,e=k.chay('may',ap=True,rc_mong=None,chen=chen,them=['--kho',k.w,'--goc-clone',main/'work','--sao-luu',k.t/'sao_luu'])
        row={'mode':mode,'selectors':selectors,'server_tree_tag':tree,'private_oid':private,'server_missing':D.git(k.mc,'cat-file','-e',private)[0]!=0,'mirror_missing':D.git(k.t/'guong','cat-file','-e',private)[0]!=0,'selected_repo_missing':D.git(k.w,'cat-file','-e',private)[0]!=0,'rc':rc,'receipt':T.tt(d,'thu_muc',c) if d else None,'exists':c.exists(),'backup_exists':(k.t/'sao_luu').exists(),'stderr':e}
        rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
        if mode=='guarded':assert c.exists() and rc==(0 if selectors=='none' else 3)
with T.kho() as k:
    k.nhanh('x');T.g(k.mc,'tag','server-tree','master^{tree}');main,c=T.dung_may(k,'healthy','x')
    rc,d,e=k.chay('may',ap=True,rc_mong=None,chen=GUARD,them=['--kho',main,'--sao-luu',k.t/'sao_luu'])
    assert rc==0 and T.tt(d,'thu_muc',c)==('da_lam',None) and not c.exists()
    print(json.dumps({'mode':'guarded','selectors':'none','control':'healthy','rc':rc,'receipt':T.tt(d,'thu_muc',c),'exists':c.exists()}),flush=True)
(R/'environment-matrix.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print('PASS guard retains 8/8 private fixtures; healthy control removed; guard mutation measured')

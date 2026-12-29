import json, sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'candidate/ops'))
import don_rac_test as T
import don_rac as D
g=T.g

GUARD='''old_neo = m.neo_may_chu
def checked_neo(td, cay, la_worktree, nhanh_wt):
    rc, expected, _ = m.git(cay, 'rev-parse', '--resolve-git-dir', str(cay / '.git'))
    rc2, actual, _ = m.git(cay, 'rev-parse', '--absolute-git-dir')
    if rc != 0 or rc2 != 0:
        return False
    ep = m.Path(expected.decode().strip())
    if not ep.is_absolute():
        ep = cay / ep
    if not ep.samefile(m.Path(actual.decode().strip())):
        return False
    return old_neo(td, cay, la_worktree, nhanh_wt)
m.neo_may_chu = checked_neo
'''

rows=[]
for mode in ('baseline','candidate','guarded','guard_removed'):
  for kind in ('commit','blob'):
    for tree in (False,True):
      with T.kho() as k:
        if tree:g(k.mc,'tag','server-tree','master^{tree}')
        main,c=T.dung_may(k,'private','master')
        _,healthy=T.dung_may(k,'healthy','master')
        if kind=='commit':
            g(c,'commit','-q','--allow-empty','-m','private metadata'); private=g(c,'rev-parse','HEAD')
        else:
            private=g(c,'hash-object','-w','--stdin',nhap=b'ONLY IN PRIVATE CLONE\n');g(c,'tag','private-blob',private)
        obj=c/'.git/objects'/private[:2]/private[2:]
        T.chay_may(k,main,rc_mong=None)
        missing={name:D.git(repo,'cat-file','-e',private)[0]!=0 for name,repo in (('server',k.mc),('mirror',k.t/'guong'),('parent',main))}
        assert all(missing.values()) and obj.exists()
        g(main,'config','core.worktree',str(c))
        (c/'.git/HEAD').unlink()
        toplevel=g(c,'rev-parse','--show-toplevel')
        actual_gitdir=g(c,'rev-parse','--absolute-git-dir')
        expected_rc=D.git(c,'rev-parse','--resolve-git-dir',str(c/'.git'))[0]
        T.lam_cu(c);T.lam_cu(healthy)
        T.MA['don_rac']=R/('baseline_don_rac.py' if mode=='baseline' else 'candidate/ops/don_rac.py')
        chen=GUARD if mode=='guarded' else None
        rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None,chen=chen)
        row=dict(mode=mode,kind=kind,server_tree_tag=tree,private_oid=private,missing=missing,
                 toplevel_matches=Path(toplevel).resolve()==c.resolve(),gitdir_is_parent=Path(actual_gitdir).resolve()==main/'.git',
                 explicit_gitdir_validation_rc=expected_rc,rc=rc,receipt=T.tt(d,'thu_muc',c),exists=c.exists(),
                 private_object_exists=obj.exists(),healthy=T.tt(d,'thu_muc',healthy),backup_exists=(k.t/'sao_luu').exists(),stderr=e)
        rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
        assert rc==0
        if mode=='guarded':assert c.exists() and row['receipt']==('giu','D8.neo') and row['healthy']==('da_lam',None)
        elif mode=='baseline':assert c.exists()==tree
        else:assert not c.exists() and not row['backup_exists']

# Valid .git files (separate gitdir), Unicode roots and linked worktrees must still pass.
T.MA['don_rac']=R/'candidate/ops/don_rac.py'
for kind in ('standard','unicode','separate_gitdir','linked_worktree'):
  with T.kho() as k:
    g(k.mc,'tag','server-tree','master^{tree}')
    main,c=T.dung_may(k,'hợp lệ' if kind=='unicode' else 'healthy','master')
    if kind=='separate_gitdir':g(c,'init','-q','--separate-git-dir',str(k.t/'external.git'))
    if kind=='linked_worktree':
        c=k.t/'linked';g(main,'worktree','add','-q','--detach',c,'master')
    T.lam_cu(c)
    rc,d,e=T.chay_may(k,main,ap=True,rc_mong=None,chen=GUARD)
    row=dict(mode='guarded_control',kind=kind,rc=rc,receipt=T.tt(d,'thu_muc',c),exists=c.exists(),stderr=e)
    rows.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
    assert rc==0 and not c.exists() and row['receipt']==('da_lam',None)
print(json.dumps({'passed':len(rows),'total':20}),flush=True)

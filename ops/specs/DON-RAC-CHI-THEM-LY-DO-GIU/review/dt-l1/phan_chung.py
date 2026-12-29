import sys, json, tarfile
from pathlib import Path
sys.dont_write_bytecode = True
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'cay/ops'))
import don_rac_test as T
BASE=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py')
NEW=R/'cay/ops/don_rac.py'

def setup(k,kind):
    k.nhanh('x')
    goc,c1=T.dung_may(k,'c1','x')
    _,c2=T.dung_may(k,'c2','x')
    T.MA['don_rac']=BASE
    T.chay_may(k,goc)  # dựng gương trước cả hai lượt so
    if kind in ('tag_tree','tag_tree_index'):
        T.g(c1,'tag','-am','local-tree','local-tree','HEAD^{tree}')
    elif kind=='bad_gitfile':
        (c1/'.git').rename(c1/'.git_saved')
        (c1/'.git').write_text('gitdir: missing-git-directory\n')
    elif kind=='bare':
        T.g(c1,'config','core.bare','true')
    if kind=='tag_tree_index':
        (c2/'chi_trong_index').write_text('noi dung chua commit\n')
        T.g(c2,'add','chi_trong_index')
        (c2/'chi_trong_index').unlink()
    T.g(goc,'branch','da_gop','master')
    old=k.t/'sao_luu'/'20000101T000000Z-12345678'/'old'
    old.mkdir(parents=True)
    (old/'manifest.json').write_text('{}')
    T.lam_cu(c1); T.lam_cu(c2)
    return goc,c1,c2,old.parent

kinds=sys.argv[1:] or ['tag_tree','bad_gitfile','bare','tag_tree_index']
for kind in kinds:
    with T.kho() as k:
        goc,c1,c2,backup=setup(k,kind)
        out={'kind':kind}
        if kind=='tag_tree_index':
            blob=T.g(c2,'rev-parse',':chi_trong_index')
            out['index_blob']=blob
            out['server_object']=T.g(k.mc,'cat-file','--batch-check',nhap=(blob+'\n').encode())
            assert out['server_object'].endswith(' missing')
        initial=(T.g(k.t/'guong','for-each-ref'),T.g(goc,'for-each-ref'))
        for label,code in (('base',BASE),('trial',NEW)):
            assert initial==(T.g(k.t/'guong','for-each-ref'),T.g(goc,'for-each-ref'))
            T.MA['don_rac']=code
            rc,d,e=T.chay_may(k,goc,ap=True,rc_mong=None,cho_sap=True)
            out[label]={'rc':rc,'c1_exists':c1.exists(),'c2_exists':c2.exists(),'branch_exists':bool(T.g(goc,'for-each-ref','refs/heads/da_gop')),'backup_exists':backup.exists(),'receipt':d,'stderr':e[-600:]}
        assert out['base']['rc']==3 and out['base']['c2_exists']
        assert out['trial']['rc']==0 and not out['trial']['c2_exists']
        if kind=='tag_tree_index':
            receipt=out['trial']['receipt']
            backup=Path(next(x['ban_va'] for x in receipt['muc'] if x['dich']==str(c2)))/c2.name
            out['backup_diff_bytes']=(backup/'diff.patch').stat().st_size
            with tarfile.open(backup/'untracked.tar.gz') as t: out['backup_untracked']=t.getnames()
            out['backup_files']=sorted(x.name for x in backup.iterdir())
            assert out['backup_diff_bytes']==0 and out['backup_untracked']==[]
        print(json.dumps(out,ensure_ascii=False),flush=True)
T.MA['don_rac']=NEW
print(f'PHAN_CHUNG: {len(kinds)}/{len(kinds)} DAT',flush=True)

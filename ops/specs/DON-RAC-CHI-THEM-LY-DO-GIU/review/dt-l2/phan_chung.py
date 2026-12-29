import json, shutil, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'thu/ops'))
import don_rac_test as T
NEN = R.parents[1] / 'kho/ops/don_rac.py'
MOI = R / 'thu/ops/don_rac.py'

def probe(kieu):
    with T.kho() as k:
        k.nhanh('cu'); k.gop('cu'); k.nhanh('x')
        goc, c1 = T.dung_may(k, 'c1', 'x')
        _, c2 = T.dung_may(k, 'c2', 'x')
        root2 = k.t / 'root2'; root2.mkdir()
        c2 = c2.rename(root2 / 'c2')
        T.g(c1, 'tag', '-am', 'private tag object', 'local-only', 'HEAD')
        T.g(goc, 'branch', 'cu', 'origin/cu')
        T.lam_cu(c1); T.lam_cu(c2)
        old = k.t / 'sao_luu/20200101T000000Z-0123abcd/x'
        old.mkdir(parents=True); (old / 'manifest.json').write_text('{}')
        roots = [goc / 'work', goc / 'work', root2]
        if kieu == 'alias':
            alias = k.t / 'alias'; alias.symlink_to(goc / 'work', target_is_directory=True)
            roots[1] = alias
        if kieu == 'control':
            roots = [goc / 'work', root2]
        if kieu == 'shared_gitdir':
            # c2 is independent as a worktree but its separated gitdir is stored under c1.
            shutil.move(c2 / '.git', c1 / 'gitdir-c2')
            (c2 / '.git').write_text(f'gitdir: {c1 / "gitdir-c2"}\n')
            T.lam_cu(c1); T.lam_cu(c2)
            roots = [goc / 'work', root2]
        args = ['--kho', goc, '--sao-luu', k.t / 'sao_luu']
        for p in roots: args += ['--goc-clone', p]
        results = []
        with tempfile.TemporaryDirectory() as tmp:
            snap = Path(tmp) / 'snap'; shutil.copytree(k.t, snap, symlinks=True)
            for label, code in [('nen', NEN), ('moi', MOI)]:
                for p in k.t.iterdir():
                    if p.is_symlink() or not p.is_dir(): p.unlink()
                    else: shutil.rmtree(p)
                shutil.copytree(snap, k.t, dirs_exist_ok=True, symlinks=True); k.doc()
                T.MA['don_rac'] = code
                rc, d, e = k.chay('may', them=args, ap=True, cho_sap=True)
                row = dict(ca=kieu, ban=label, rc=rc, c1_con=c1.exists(), c2_con=c2.exists(),
                           nhanh_con=bool(T.g(goc, 'for-each-ref', 'refs/heads/cu')), sao_luu_cu_con=old.exists(),
                           stderr=e[-650:], muc=d['muc'] if d else None)
                results.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
        if kieu == 'control':
            assert all(r['rc'] == 0 and not r['c2_con'] and not r['nhanh_con'] and not r['sao_luu_cu_con'] for r in results)
        else:
            assert results[0]['rc'] != 0 and all(results[0][x] for x in ['c2_con','nhanh_con','sao_luu_cu_con'])
            assert results[1]['rc'] == 0 and not any(results[1][x] for x in ['c2_con','nhanh_con','sao_luu_cu_con'])

if __name__ == '__main__':
    for kind in sys.argv[1:] or ('duplicate','alias','shared_gitdir','control'): probe(kind)

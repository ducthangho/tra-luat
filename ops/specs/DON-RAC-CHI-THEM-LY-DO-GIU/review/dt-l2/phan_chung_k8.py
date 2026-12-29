import json, shutil, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'thu/ops'))
import don_rac_test as T
with T.kho() as k:
    k.nhanh('zzz'); k.gop('zzz')
    goc = k.t / 'main'
    T.g(k.t, 'clone', '-q', k.mc, goc)
    root = T.g(goc, 'rev-list', '--max-parents=0', 'HEAD')
    merged = T.g(goc, 'rev-parse', 'origin/zzz')
    private = T.g(goc, 'commit-tree', '-p', 'HEAD', '-m', 'local extra', 'HEAD^{tree}')
    T.g(goc, 'branch', 'origin/master', private)
    T.g(goc, 'branch', 'zzz', merged)
    T.g(goc, 'update-ref', 'refs/remotes/origin/master', root)
    print(json.dumps({'root':root, 'zzz':merged, 'local_origin_master':private}), flush=True)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        snap = Path(tmp) / 'snap'; shutil.copytree(k.t, snap, symlinks=True)
        for label, code in [('nen',R.parents[1]/'kho/ops/don_rac.py'),('moi',R/'thu/ops/don_rac.py')]:
            for p in k.t.iterdir():
                p.unlink() if p.is_symlink() or not p.is_dir() else shutil.rmtree(p)
            shutil.copytree(snap, k.t, dirs_exist_ok=True, symlinks=True); k.doc()
            T.MA['don_rac'] = code
            rc,d,e = T.chay_may(k,goc,ap=True,rc_mong=None)
            row = {'ban':label,'rc':rc,'alias_con':bool(T.g(goc,'for-each-ref','refs/heads/origin/master')),
                   'zzz_con':bool(T.g(goc,'for-each-ref','refs/heads/zzz')),'muc':d['muc'] if d else None,'stderr':e}
            rows.append(row); print(json.dumps(row, ensure_ascii=False), flush=True)
    assert rows[0]['rc'] == rows[1]['rc'] == 0
    assert not rows[0]['alias_con'] and rows[0]['zzz_con']
    assert rows[1]['alias_con'] and not rows[1]['zzz_con']

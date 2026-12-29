import runpy, sys
from pathlib import Path
R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'thu/ops'))
import don_rac_test as T

def probe_k8():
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
        T.chay_may(k, goc, ap=True)

applied = '--applied' in sys.argv
T.CA = {'probe_k8':probe_k8}
sys.argv = ['do_don_dieu.py',str(R/'thu/ops'),str(R.parents[1]/'kho/ops/don_rac.py')]
if applied:
    source = (R/'do_don_dieu.py').read_text()
    source = source.replace('"ap": False', '"ap": True')
    source = source.replace('if m["trang_thai"] == "se_lam"', 'if m["trang_thai"] == "da_lam"')
    exec(compile(source,str(R/'do_don_dieu.py'),'exec'))
else:
    runpy.run_path(str(R/'do_don_dieu.py'),run_name='__main__')

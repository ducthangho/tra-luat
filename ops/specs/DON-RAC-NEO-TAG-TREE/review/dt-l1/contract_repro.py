"""Review-only assertions. Does not change the reviewed source or prototype."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'candidate'/'ops'))
import don_rac_test as T


def require_raw_annotation_preserved(nested):
    with T.kho() as k:
        k.nhanh('x')
        main, c = T.dung_may(k, 'c1', 'x')
        T.g(c, 'tag', '-am', 'local review notes', 'inner', 'HEAD')
        if nested:
            T.g(c, 'tag', '-am', 'local outer notes', 'outer', 'inner')
        T.lam_cu(c)
        _, d, _ = T.chay_may(k, main, ap=True)
        T.bang(T.tt(d, 'thu_muc', c) == ('giu', 'D8.neo') and c.exists(),
               '§2 invariant fails: local-only tag object removed without backup')


for nested in (False, True):
    name = 'r2140_preserve_' + ('nested' if nested else 'single') + '_annotation'
    try:
        require_raw_annotation_preserved(nested)
        rc, detail = 0, 'pass'
    except T.TinHieuChotCa as e:
        rc, detail = 3, str(e)
    print(json.dumps({'case':name,'rc':rc,'signal':'TinHieuChotCa' if rc else None,'detail':detail}, ensure_ascii=False), flush=True)

# Demonstrate the baseline colors claimed in T1 using the prototype tests.
baseline = '/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py'
for name in ('m13n1_tag_khong_tro_commit_tren_may_chu', 'm13n2_tag_khong_tro_commit_chi_o_clone',
             'm13n3_tag_chu_thich_cuc_bo_tro_commit_da_len'):
    rc, output = T.chay_con(name, {'DON_RAC_MA':baseline})
    print(json.dumps({'case':name,'source':'baseline','rc':rc,'output':output.strip()}, ensure_ascii=False), flush=True)

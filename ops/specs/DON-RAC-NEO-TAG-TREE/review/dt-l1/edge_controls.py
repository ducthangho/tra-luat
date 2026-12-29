import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'candidate'/'ops'))
import don_rac as D
import don_rac_test as T
base_path = Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/ops/don_rac.py')
spec = importlib.util.spec_from_file_location('don_rac_baseline', base_path)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def emit(name, data):
    print(json.dumps({'case':name, **data}, ensure_ascii=False), flush=True)


def mirror_controls(kind):
    with T.kho() as k:
        k.nhanh('x')
        T.g(k.mc, 'tag', '-am', 'inner', 'inner', 'x^{tree}')
        if kind == 'nested_server_tag':
            T.g(k.mc, 'tag', '-am', 'outer', 'outer', 'inner')
        main, c = T.dung_may(k, 'c1', 'x')
        a = SimpleNamespace(guong=k.t/'guong', lenh='may', remote=k.mc)
        mirror = D.dung_guong(a)
        if kind == 'tag_deleted':
            T.g(k.mc, 'update-ref', '-d', 'refs/tags/inner')
        elif kind == 'tag_moved':
            T.g(k.mc, 'tag', '-f', 'inner', 'x')
        D.dung_guong(a)
        neo = D.neo_may_chu(SimpleNamespace(g=mirror), c, False, None)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        emit(kind, {'neo':neo, 'rc':rc, 'clone':T.tt(receipt,'thu_muc',c), 'stderr':stderr.strip()})


def missing_object(kind):
    with T.kho() as k:
        k.nhanh('x')
        T.g(k.mc, 'tag', '-am', 'server annotation', 'public-tag', 'x')
        main, c = T.dung_may(k, 'c1', 'x')
        a = SimpleNamespace(guong=k.t/'guong', lenh='may', remote=k.mc)
        mirror = D.dung_guong(a)
        sha = T.g(c, 'rev-parse', 'HEAD' if kind == 'missing_head' else 'public-tag')
        obj = c/'.git'/'objects'/sha[:2]/sha[2:]
        assert obj.is_file(), 'fixture requires a loose object'
        obj.unlink()
        old = B.neo_may_chu(SimpleNamespace(g=mirror), c, False, None)
        new = D.neo_may_chu(SimpleNamespace(g=mirror), c, False, None)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        emit(kind, {'baseline_neo':old,'candidate_neo':new,'rc':rc,'exists':c.exists(),
                    'clone':T.tt(receipt,'thu_muc',c) if receipt else None,'stderr':stderr.strip()})


for kind in ('nested_server_tag', 'tag_deleted', 'tag_moved'):
    mirror_controls(kind)
for kind in ('missing_nonhead_tag', 'missing_head'):
    missing_object(kind)

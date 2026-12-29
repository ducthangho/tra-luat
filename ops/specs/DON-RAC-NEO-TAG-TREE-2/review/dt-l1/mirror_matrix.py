import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace

R = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'candidate/ops'))
import don_rac as D
import don_rac_test as T

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
B = load('baseline', R / 'baseline_don_rac.py')

GUARD = '''original_dung_guong = m.dung_guong
def guarded_dung_guong(a):
    p = original_dung_guong(a)
    refs = m.git_ra(p, "for-each-ref", "--format=%(refname)").splitlines()
    if any(not r.startswith(("refs/heads/", "refs/tags/")) for r in refs) or (p / "info/grafts").exists():
        raise m.Dung(3, "REVIEW_MIRROR_PROVENANCE_UNVERIFIED")
    return p
m.dung_guong = guarded_dung_guong
'''
guard = '--guard' in sys.argv

rows = []
for kind in ('extra-ref', 'replace', 'grafts', 'clean'):
    for with_tree in (False, True):
        with T.kho() as k:
            private = k.nhanh('old', tep={'private-data': 'DATA_NOT_ON_SERVER\n'})
            remote_head = k.nhanh('advance')
            T.g(k.mc, 'update-ref', 'refs/heads/master', remote_head)
            T.g(k.mc, 'update-ref', '-d', 'refs/heads/advance')
            if with_tree:
                T.g(k.mc, 'tag', 'server-tree', 'master^{tree}')
            main, old_clone = T.dung_may(k, 'a-baseline', 'old')
            _, new_clone = T.dung_may(k, 'b-candidate', 'old')
            _, healthy = T.dung_may(k, 'c-healthy', 'master')
            T.g(healthy, 'update-ref', '-d', 'refs/remotes/origin/old')
            args = SimpleNamespace(guong=k.t/'guong', lenh='may', remote=k.mc)
            mirror = D.dung_guong(args)
            if kind == 'extra-ref':
                T.g(mirror, 'remote', 'add', 'origin', k.mc)
                T.g(mirror, 'fetch', '-q', 'origin')
            elif kind == 'replace':
                T.g(mirror, 'replace', '--graft', remote_head, private)
            elif kind == 'grafts':
                (mirror/'info/grafts').write_text(f'{remote_head} {private}\n')
            T.g(k.mc, 'update-ref', '-d', 'refs/heads/old')
            T.g(k.mc, 'reflog', 'expire', '--expire=now', '--all')
            T.g(k.mc, 'gc', '--prune=now')
            D.dung_guong(args)
            td = SimpleNamespace(g=mirror)
            base_neo = B.neo_may_chu(td, old_clone, False, None)
            cand_neo = D.neo_may_chu(td, new_clone, False, None)
            for c in (old_clone, new_clone, healthy):
                T.lam_cu(c)
            keep = k.t/'keep.txt'
            keep.write_text(str(new_clone)+'\n'+str(healthy)+'\n')
            T.MA['don_rac'] = R/'baseline_don_rac.py'
            old_rc, old_d, old_e = T.chay_may(k, main, ap=True, giu=keep, rc_mong=None)
            keep.write_text(str(old_clone)+'\n')
            T.MA['don_rac'] = R/'candidate/ops/don_rac.py'
            new_rc, new_d, new_e = T.chay_may(k, main, ap=True, giu=keep, rc_mong=None, chen=GUARD if guard else None)
            row = {
                'guard_enabled': guard,
                'kind': kind, 'server_tree_tag': with_tree,
                'private_sha': private,
                'server_missing_commit': D.git(k.mc, 'cat-file', '-e', private)[0] != 0,
                'baseline_neo': base_neo, 'candidate_neo': cand_neo,
                'baseline_rc': old_rc, 'candidate_rc': new_rc,
                'baseline_receipt': T.tt(old_d, 'thu_muc', old_clone) if old_d else None,
                'candidate_receipt': T.tt(new_d, 'thu_muc', new_clone) if new_d else None,
                'baseline_clone_exists': old_clone.exists(), 'candidate_clone_exists': new_clone.exists(),
                'healthy_receipt': T.tt(new_d, 'thu_muc', healthy) if new_d else None,
                'backup_exists': (k.t/'sao_luu').exists(),
                'mirror_still_has_commit': D.git(mirror, 'cat-file', '-e', private)[0] == 0,
                'baseline_stderr': old_e, 'candidate_stderr': new_e,
            }
            rows.append(row)
            with (R/('mirror-guard.jsonl' if guard else 'mirror-matrix.jsonl')).open('a') as f:
                f.write(json.dumps(row, ensure_ascii=False)+'\n')
            print(json.dumps(row, ensure_ascii=False), flush=True)
assert len(rows) == 8
if guard:
    assert all(r['candidate_rc'] == 3 and r['candidate_clone_exists'] for r in rows if r['kind'] != 'clean')
    assert all(r['candidate_rc'] == 0 and r['candidate_clone_exists'] and r['healthy_receipt'] == ('da_lam', None) for r in rows if r['kind'] == 'clean')
else:
    assert all(r['baseline_clone_exists'] and not r['candidate_clone_exists'] for r in rows if r['kind'] != 'clean' and r['server_tree_tag'])

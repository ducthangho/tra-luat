import sys
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'candidate' / 'ops'))
import don_rac as D
import don_rac_test as T


def result(name, fn):
    try:
        print(json.dumps({'case': name, **fn()}, ensure_ascii=False), flush=True)
    except Exception as e:
        print(json.dumps({'case': name, 'exception': type(e).__name__, 'detail': str(e)}, ensure_ascii=False), flush=True)


def ancestor_with_tag(kind):
    with T.kho() as k:
        ancestor = T.g(k.w, 'rev-parse', 'HEAD')
        k.nhanh('x')
        target = 'master^{tree}' if 'tree' in kind else 'master:a'
        args = ('-am', 'tag', 'noncommit', target) if kind.startswith('annotated') else ('noncommit', target)
        T.g(k.mc, 'tag', *args)
        main, c = T.dung_may(k, 'c1', 'x')
        T.g(c, 'checkout', '-q', '--detach', ancestor)
        T.lam_cu(c)
        _, c2 = T.dung_may(k, 'c2', 'x')
        # The ancestor is not itself a direct server ref.
        T.g(k.mc, 'update-ref', 'refs/heads/master', T.g(k.mc, 'rev-parse', 'refs/heads/x'))
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        return {'rc': rc, 'stderr': stderr.strip(), 'c1': T.tt(receipt, 'thu_muc', c) if receipt else None,
                'c2': T.tt(receipt, 'thu_muc', c2) if receipt else None, 'c1_exists': c.exists(), 'c2_exists': c2.exists()}


def stale_mirror_ref():
    with T.kho() as k:
        private = k.nhanh('old')
        main, c = T.dung_may(k, 'c1', 'old')
        a = SimpleNamespace(guong=k.t/'guong', lenh='may', remote=k.mc)
        mirror = D.dung_guong(a)
        # Normal fetch into an additional remote namespace, later left stale.
        T.g(mirror, 'remote', 'add', 'origin', str(k.mc))
        T.g(mirror, 'fetch', '-q', 'origin')
        T.g(k.mc, 'update-ref', '-d', 'refs/heads/old')
        D.dung_guong(a)
        server_refs = T.g(k.mc, 'for-each-ref', '--format=%(refname) %(objectname)')
        extra_refs = T.g(mirror, 'for-each-ref', '--format=%(refname) %(objectname)', 'refs/remotes')
        anchored = D.neo_may_chu(SimpleNamespace(g=mirror), c, False, None)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        return {'private': private, 'server_refs': server_refs, 'extra_refs': extra_refs, 'neo': anchored,
                'rc': rc, 'clone': T.tt(receipt, 'thu_muc', c), 'exists': c.exists(), 'stderr': stderr.strip()}


def local_branch_stale_tracking():
    with T.kho() as k:
        main, c = T.dung_may(k, 'c1', 'master')
        private = T.g(main, 'commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'private local branch')
        T.g(main, 'update-ref', 'refs/heads/local-only', private)
        T.g(main, 'update-ref', 'refs/remotes/origin/master', private)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        return {'private': private, 'server_has_commit': D.git(k.mc, 'cat-file', '-e', private)[0] == 0,
                'rc': rc, 'branch': T.tt(receipt, 'nhanh_cuc_bo', 'local-only'),
                'ref_survives': bool(T.g(main, 'for-each-ref', 'refs/heads/local-only')), 'stderr': stderr.strip()}


def annotations(nested=False):
    with T.kho() as k:
        k.nhanh('x')
        main, c = T.dung_may(k, 'c1', 'x')
        T.g(c, 'tag', '-am', 'review notes stored only in local tag', 'private-note', 'HEAD')
        if nested:
            T.g(c, 'tag', '-am', 'second local annotation', 'outer-note', 'private-note')
        tag_objects = T.g(c, 'for-each-ref', '--format=%(objectname)', 'refs/tags').split()
        remote_missing = [s for s in tag_objects if D.git(k.mc, 'cat-file', '-e', s)[0] != 0]
        T.lam_cu(c)
        a = SimpleNamespace(guong=k.t/'guong', lenh='may', remote=k.mc)
        mirror = D.dung_guong(a)
        neo = D.neo_may_chu(SimpleNamespace(g=mirror), c, False, None)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        return {'tag_objects': tag_objects, 'remote_missing': remote_missing, 'neo': neo, 'rc': rc,
                'clone': T.tt(receipt, 'thu_muc', c), 'exists': c.exists(),
                'backup_created': (k.t/'sao_luu').exists(), 'stderr': stderr.strip()}


def ref_matrix(kind):
    with T.kho() as k:
        k.nhanh('x')
        main, c = T.dung_may(k, 'c1', 'x')
        private = T.g(c, 'commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'private')
        if kind == 'detached':
            T.g(c, 'checkout', '-q', '--detach', private)
        elif kind == 'stash':
            (c/'f_x').write_text('local stash data')
            T.g(c, 'stash', '-q')
        elif kind == 'nested_private':
            T.g(c, 'tag', '-am', 'inner', 'inner', private)
            T.g(c, 'tag', '-am', 'outer', 'outer', 'inner')
        elif kind == 'tracking_deleted':
            T.g(c, 'update-ref', 'refs/remotes/origin/deleted', private)
        elif kind == 'notes':
            T.g(c, 'notes', 'add', '-m', 'local note only')
        elif kind == 'replace':
            T.g(c, 'replace', 'HEAD', private)
        elif kind == 'linked_private':
            c = main/'linked'
            T.g(main, 'worktree', 'add', '-q', '--detach', c, 'HEAD')
            private = T.g(c, 'commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'private linked')
            T.g(c, 'checkout', '-q', '--detach', private)
        elif kind == 'clone_with_linked':
            T.g(c, 'worktree', 'add', '-q', '--detach', k.t/'linked-external', private)
        elif kind in ('shallow_clean', 'shallow_private'):
            import shutil
            shutil.rmtree(c)
            T.g(main, 'clone', '-q', '--depth=1', '-b', 'x', k.mc.as_uri(), c)
            if kind == 'shallow_private':
                T.g(c, 'commit', '-q', '--allow-empty', '-m', 'private shallow')
        T.lam_cu(c)
        rc, receipt, stderr = T.chay_may(k, main, ap=True, rc_mong=None)
        expected = ('da_lam', None) if kind == 'shallow_clean' else ('giu', 'D8.worktree' if kind == 'clone_with_linked' else 'D8.neo')
        got = T.tt(receipt, 'thu_muc', c)
        return {'rc': rc, 'expected': expected, 'actual': got, 'pass': rc == 0 and got == expected, 'exists': c.exists(), 'stderr': stderr.strip()}


if __name__ == '__main__':
    for kind in ('light_tree', 'light_blob', 'annotated_tree', 'annotated_blob'):
        result('ancestor_with_' + kind, lambda kind=kind: ancestor_with_tag(kind))
    result('stale_mirror_ref', stale_mirror_ref)
    result('local_branch_stale_tracking', local_branch_stale_tracking)
    result('local_annotation', annotations)
    result('nested_local_annotation', lambda: annotations(True))
    for kind in ('detached', 'stash', 'nested_private', 'tracking_deleted', 'notes', 'replace',
                 'linked_private', 'clone_with_linked', 'shallow_clean', 'shallow_private'):
        result(kind, lambda kind=kind: ref_matrix(kind))

"""C02: T5 must not accept an unmeasured broken linked worktree."""
from pathlib import Path
import json, shutil, subprocess, sys
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D / 'candidate/ops'))
import don_rac_test as T
source = D / 'candidate/ops/don_rac.py'
anchor = 'bn.them("thu_muc", p, "khong_do_duoc", ma="D8.neo", ghi_chu="không đọc được HEAD")'
assert source.read_text().count(anchor) == 1
bad = D / 'h5_wrong_tool.py'
bad.write_text(source.read_text().replace(anchor, 'bn.them("thu_muc", p, "se_lam", ghi_chu="không đọc được HEAD")'))
shutil.copy(source.with_name('lease_publish.py'), D / 'lease_publish.py')
# Diagnostic control only, not a production replacement for classifying non-Git directories.
a = ' or not (Path(m["dich"]) / ".git").exists()'
text = (D / 'do_t5.py').read_text(); assert text.count(a) == 1
fixed = D / 't5_measure_missing_git.py'; fixed.write_text(text.replace(a, ' or ma == "D8.dau"'))
for mode, code in [('correct_h5', source), ('wrong_h5', bad)]:
    T.MA['don_rac'] = code
    with T.kho() as k:
        k.nhanh('x')
        root, private = T.dung_may(k, 'private', 'x')
        T.g(private, 'commit', '-q', '--allow-empty', '-m', 'private'); T.lam_cu(private)
        _, clean = T.dung_may(k, 'clean', 'x')
        broken = k.t / 'linked_missing_git'
        T.g(root, 'worktree', 'add', '-q', '--detach', broken, 'origin/x')
        (broken / '.git').unlink(); T.lam_cu(broken)
        (root / 'work/plain').mkdir()
        rc, bn, err = T.chay_may(k, root, rc_mong=None)
        assert rc == 0 and bn
        T.g(k.t, 'clone', '-q', '--mirror', k.mc, k.t / 'fresh.git')
        receipt = k.t / 't5.json'; receipt.write_text(json.dumps(bn))
        for oracle_name, oracle in [('r3', D / 'do_t5.py'), ('probe', fixed), ('remove_probe', D / 'do_t5.py')]:
            r = subprocess.run([sys.executable, '-B', oracle, receipt, k.t / 'fresh.git'], capture_output=True, text=True)
            expected = 3 if mode == 'wrong_h5' and oracle_name == 'probe' else 0
            assert r.returncode == expected, (r.returncode, r.stdout, r.stderr)
            print(json.dumps(dict(mode=mode, oracle=oracle_name, tool_rc=rc, oracle_rc=r.returncode,
                                  broken_record=next(m for m in bn['muc'] if m['dich']==str(broken)),
                                  stdout=r.stdout.replace(str(k.t), '<fixture>'), stderr=r.stderr), ensure_ascii=False), flush=True)

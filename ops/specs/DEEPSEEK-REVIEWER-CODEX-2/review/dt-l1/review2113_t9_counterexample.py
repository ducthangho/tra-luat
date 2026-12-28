import importlib.util
import json
import subprocess
import sys
from pathlib import Path

root = Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/nhap/review-2113-1a39a828')
out = root.parent / 'review2113-counterexample'
out.mkdir(exist_ok=True)
path = root / '.claude/dev/packet_loop_test.py'
sys.path.insert(0, str(path.parent))
def load(name, source):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sys.modules[name] = m
    exec(compile(source, str(path), 'exec'), m.__dict__)
    return m
current = load('current2113', path.read_bytes())
old = load('old2113', subprocess.run(['git', '-C', str(root), 'show',
    '8985d23c786a457d632b45898d039e7d41612488:.claude/dev/packet_loop_test.py'],
    check=True, capture_output=True).stdout)
names = [n for n in current.MUTANTS if n.startswith('ds_') or n == 'r812_bo_h_check']
changed = [n for n in names if current.MUTANTS[n] != old.MUTANTS[n]]
name = 'ds_init_bo_reviewer_ag'
assert changed == [name], changed
rows = {'definition_changes': changed, 'outcomes': []}
source = current.CANONICAL.read_text()
for mutation, module in (('candidate', current), ('historical', old)):
    before, after, targets = module.MUTANTS[name]
    variant = source
    for x, y in module._cap_thay_the(before, after):
        assert variant.count(x) == 1
        variant = variant.replace(x, y, 1)
    directory = out / mutation
    directory.mkdir(exist_ok=True)
    script = directory / 'packet_loop.py'
    script.write_text(variant)
    (directory / 'launcher.py').write_bytes((path.parent / 'launcher.py').read_bytes())
    for harness, suite in (('candidate', current), ('historical', old)):
        values = suite.chay_suite(script, directory / harness, set(targets))
        rows['outcomes'].append(dict(mutation=mutation, harness=harness,
            results={k: dict(status=suite._phan_loai_giet(v), reason=str(v)) for k, v in values.items()}))
    for full in (False, True):
        d = directory / ('full_identity' if full else 'missing_identity')
        d.mkdir(exist_ok=True)
        rc, sd, err = current._ds_init(current.Ctx(script, d), reviewer='claude',
            rv=('claude', 'claude_code', 'machine/local') if full else ())
        rows['outcomes'].append(dict(mutation=mutation, input='full' if full else 'missing', rc=rc,
            traceback=b'Traceback' in err, error=err.decode()))
assert rows['outcomes'][0]['results']['ds1899_init']['status'] == 'GIET'
assert 'CLI sập' in rows['outcomes'][0]['results']['ds1899_init']['reason']
assert rows['outcomes'][1]['results']['ds1899_init']['status'] == 'TIN_DUNG_GIA'
(out / 'results.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(rows, ensure_ascii=False, indent=2))

"""Reviewer experiment only; not applied to the repository or candidate checkout."""
import json
import pathlib
import subprocess
import sys
import tempfile
import types

R = pathlib.Path(__file__).resolve().parent
P = R/'candidate/.claude/dev/packet_loop_test.py'
sys.path.insert(0, str(P.parent))
source = P.read_text()
anchor = '    p = subprocess.run(cmd, capture_output=True, env=env)\n'
assert source.count(anchor) == 1
replacement = '''    try:
        p = subprocess.run(cmd, capture_output=True, env=env)
    except Exception as ex:
        if _DS_DAU is not None:
            _DS_DAU.append(f"CLI did not produce a result: {type(ex).__name__}")
            raise CliSapDo(_DS_DAU[-1]) from ex
        raise
'''
fixed = source.replace(anchor, replacement)
mutation = '_DS_DAU.append(f"CLI did not produce a result: {type(ex).__name__}")'
mutated = fixed.replace(mutation, 'pass')
# Keep the CliSapDo wrapping while removing just the durable mark.
mutated = mutated.replace('raise CliSapDo(_DS_DAU[-1]) from ex', 'raise CliSapDo("CLI did not produce a result") from ex')
slow = R/'boundary_slow.py'
slow.write_text('import time\ntime.sleep(0.25)\n')
rows = []
real_run = subprocess.run

for name, text in [('r2', source), ('generic_exception_boundary', fixed), ('remove_persistent_mark', mutated)]:
    m = types.ModuleType(name)
    m.__file__ = str(P)
    sys.modules[name] = m
    exec(compile(text, str(P), 'exec'), m.__dict__)
    with tempfile.TemporaryDirectory(prefix='boundary-', dir=R/'tmp') as d:
        base = m.chay_suite(m.CANONICAL, pathlib.Path(d), {'ds1899_tu_kiem'})['ds1899_tu_kiem']
    observed = {}
    for fault in ('timeout', 'spawn'):
        def fail(cmd, *args, **kwargs):
            if fault == 'timeout':
                return real_run(cmd, *args, timeout=0.05, **kwargs)
            return real_run([str(R/'missing-interpreter'), *cmd[1:]], *args, **kwargs)
        for finish in ('collect', 'swallow'):
            def case(c):
                errors = []
                subprocess.run = fail
                try:
                    try:
                        m.run(slow, ['status'])
                    except Exception as ex:
                        errors.append(str(ex))
                finally:
                    subprocess.run = real_run
                if finish == 'collect' and errors:
                    raise m.ChotDs('aggregated CLI failure')
            old = m.CASES
            m.CASES = [('ds1899_boundary', case)]
            try:
                with tempfile.TemporaryDirectory(prefix='boundary-', dir=R/'tmp') as d:
                    result = m.chay_suite(m.CANONICAL, pathlib.Path(d))['ds1899_boundary']
                observed[fault+'_'+finish] = m._phan_loai_giet(result)
            finally:
                m.CASES = old
    def new_selftest(c):
        if set(observed.values()) != {'TIN_DUNG_GIA'}:
            raise m.ChotDs('no-result call lost its durable failure mark: '+str(observed))
    old = m.CASES
    m.CASES = [('ds1899_new_acceptance', new_selftest)]
    try:
        with tempfile.TemporaryDirectory(prefix='boundary-', dir=R/'tmp') as d:
            new = m.chay_suite(m.CANONICAL, pathlib.Path(d))['ds1899_new_acceptance']
    finally:
        m.CASES = old
    row = dict(variant=name, current_selftest=m._phan_loai_giet(base), observations=observed, new_acceptance=m._phan_loai_giet(new))
    rows.append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)
(R/'boundary-fix.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2))
assert [r['current_selftest'] for r in rows] == ['SONG']*3
assert [r['new_acceptance'] for r in rows] == ['GIET', 'SONG', 'GIET']

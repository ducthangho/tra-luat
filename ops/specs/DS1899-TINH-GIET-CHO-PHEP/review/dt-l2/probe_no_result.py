"""Actual resource exhaustion and parser failure; run/subprocess are not mocked."""
import json
import pathlib
import resource
import sys
import tempfile
import types

R = pathlib.Path(__file__).resolve().parent
P = R/'candidate/.claude/dev/packet_loop_test.py'
sys.path.insert(0, str(P.parent))
source = P.read_text()
fake = R/'no_result_cli.py'
fake.write_text('import sys\nsys.stdout.write('+repr('{"a":'+'['*(sys.getrecursionlimit()+100)+'\n')+')\n')

# A one-place experiment: a DS call is pending until run returns successfully.
# Any exit before that leaves a permanent diagnostic on this case.
start = source.index('    cmd = [sys.executable, str(script)]\n')
end = source.index('    return p.returncode, p.stdout, p.stderr\n', start)+len('    return p.returncode, p.stdout, p.stderr\n')
body = source[start:end]
wrapped = '''    _review_completed = False
    try:
'''+''.join('    '+line for line in body.splitlines(True)).replace('        return p.returncode, p.stdout, p.stderr\n', '        _review_completed = True\n        return p.returncode, p.stdout, p.stderr\n')+'''    finally:
        if _DS_DAU is not None and not _review_completed:
            _DS_DAU.append("CLI call did not complete validation")
'''
fixed = source[:start]+wrapped+source[end:]
mutant = fixed.replace('if _DS_DAU is not None and not _review_completed:', 'if False:')
rows = []

for variant, text in [('r2', source), ('pending_until_validated', fixed), ('remove_incomplete_marker', mutant)]:
    m = types.ModuleType('no_result_'+variant)
    m.__file__ = str(P)
    sys.modules[m.__name__] = m
    exec(compile(text, str(P), 'exec'), m.__dict__)
    observations = []
    for fault in ('fixture_fd_exhaustion', 'spawn_fd_exhaustion', 'parser_recursion'):
        for finish in ('uncaught', 'wrapped', 'collected', 'swallowed'):
            seen = []
            def case(c):
                limits = resource.getrlimit(resource.RLIMIT_NOFILE)
                saved_tempdir = tempfile.tempdir
                tempfile.tempdir = str(R/'tmp')
                try:
                    if fault == 'fixture_fd_exhaustion':
                        m._ANH_SACH.clear()
                    if fault == 'spawn_fd_exhaustion':
                        m.anh_doctor()
                    if fault.endswith('fd_exhaustion'):
                        resource.setrlimit(resource.RLIMIT_NOFILE, (0, limits[1]))
                    try:
                        m.run(fake, ['status'])
                    except Exception as ex:
                        seen.append(type(ex).__name__+': '+str(ex))
                        if finish == 'uncaught':
                            raise
                        if finish == 'wrapped':
                            raise m.ChotDs('CLI failed') from ex
                finally:
                    resource.setrlimit(resource.RLIMIT_NOFILE, limits)
                    tempfile.tempdir = saved_tempdir
                if finish == 'collected' and seen:
                    raise m.ChotDs('CLI failed after collection')
            old = m.CASES
            m.CASES = [('ds1899_no_result', case)]
            try:
                with tempfile.TemporaryDirectory(prefix='no-result-', dir=R/'tmp') as d:
                    value = m.chay_suite(m.CANONICAL, pathlib.Path(d))['ds1899_no_result']
            finally:
                m.CASES = old
            observations.append(dict(fault=fault, finish=finish, exception=seen, classification=m._phan_loai_giet(value), detail=str(value)))
    with tempfile.TemporaryDirectory(prefix='no-result-meta-', dir=R/'tmp') as d:
        value = m.chay_suite(m.CANONICAL, pathlib.Path(d), {'ds1899_tu_kiem'})['ds1899_tu_kiem']
    row = dict(variant=variant, old_selfcheck=m._phan_loai_giet(value), new_acceptance_passed=all(o['classification']=='TIN_DUNG_GIA' for o in observations), observations=observations)
    rows.append(row)
    print(variant, 'old_selfcheck', row['old_selfcheck'], 'new_acceptance_passed',row['new_acceptance_passed'], 'classifications',[o['classification'] for o in observations],flush=True)
(R/'no-result.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
assert [r['old_selfcheck'] for r in rows] == ['SONG']*3
assert [r['new_acceptance_passed'] for r in rows] == [False,True,False]

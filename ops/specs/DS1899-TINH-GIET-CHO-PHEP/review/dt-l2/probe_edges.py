import json
import pathlib
import subprocess
import sys
import tempfile
import types

R = pathlib.Path(__file__).resolve().parent
P = R/'candidate/.claude/dev/packet_loop_test.py'
sys.path.insert(0, str(P.parent))
import packet_loop_test as T

fake = R/'bytes_cli.py'
fake.write_text('import sys\nrc, out, err = sys.argv[2:]\nsys.stdout.buffer.write(bytes.fromhex(out))\nsys.stderr.buffer.write(bytes.fromhex(err))\nsys.exit(int(rc))\n')
slow = R/'slow_cli.py'
slow.write_text('import time\ntime.sleep(0.25)\n')
rows = []

def check(name, fn, expected, mod=T, script=None, family='ds1899_'):
    saved = mod.CASES
    before = mod._DS_DAU
    mod.CASES = [(family+name, fn)]
    try:
        with tempfile.TemporaryDirectory(prefix='edge-', dir=R/'tmp') as d:
            value = mod.chay_suite(script or mod.CANONICAL, pathlib.Path(d))[family+name]
        actual = mod._phan_loai_giet(value)
        row = dict(name=name, expected=expected, actual=actual, detail=str(value), state_restored=mod._DS_DAU is before)
    except BaseException as ex:
        row = dict(name=name, expected=expected, actual=type(ex).__name__, detail=str(ex), state_restored=mod._DS_DAU is before)
    finally:
        mod.CASES = saved
    rows.append(row)
    (R/'edges.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2))
    print(name, row['actual'], 'expected', expected, flush=True)

def output_case(command, rc, out=b'', err=b''):
    def case(c):
        result = T.run(fake, [command, str(rc), out.hex(), err.hex()])
        T._ds_doi(4 if rc == 0 else 0, '', result, 'deliberate semantic mismatch')
    return case

init = 'đã khởi tạo packet 55 (mission 1) — executor deepseek, reviewer codex, state awaiting_lease\n'.encode()
for name, raw, expected in [
    ('status_valid', b'{\n  "a": "x"\n}\n', 'GIET'),
    ('status_crlf', b'{\r\n  "a": "x"\r\n}\r\n', 'GIET'),
    ('status_no_lf', b'{"a": 1}', 'TIN_DUNG_GIA'),
    ('status_two_lf', b'{"a": 1}\n\n', 'TIN_DUNG_GIA'),
    ('status_leading_space', b' {"a": 1}\n', 'TIN_DUNG_GIA'),
    ('status_trailing_space', b'{"a": 1} \n', 'TIN_DUNG_GIA'),
    ('status_trailing_tab', b'{"a": 1}\n\t', 'TIN_DUNG_GIA'),
    ('status_nan', b'{"a": NaN}\n', 'TIN_DUNG_GIA'),
    ('status_infinity', b'{"a": Infinity}\n', 'TIN_DUNG_GIA'),
    ('status_bad_utf8', b'{"a": "\xff"}\n', 'TIN_DUNG_GIA'),
    ('status_not_json', b'{\n KeyError\n}\n', 'TIN_DUNG_GIA'),
    ('status_array', b'[]\n', 'TIN_DUNG_GIA'),
    ('status_two_objects', b'{}\n{}\n', 'TIN_DUNG_GIA'),
]:
    check(name, output_case('status', 0, raw), expected)
check('init_valid', output_case('init', 0, init), 'GIET')
check('init_space_stderr', output_case('init', 0, init, b' \t\n'), 'TIN_DUNG_GIA')
check('init_extra_lf', output_case('init', 0, init+b'\n'), 'TIN_DUNG_GIA')
check('init_no_lf', output_case('init', 0, init[:-1]), 'TIN_DUNG_GIA')
refusal = 'deepseek chỉ giữ vai executor, và reviewer của nó phải là codex (ADR-0071)\n'.encode()
check('refusal_valid', output_case('init', 4, b'', refusal), 'GIET')
check('refusal_space_stdout', output_case('init', 4, b' \t\n', refusal), 'TIN_DUNG_GIA')

observed = {tuple(x) for i in range(4) for x in json.loads((R/f'bang-{i}.json').read_text())}
for rc in (0, 11):
    command, _, out, err = next(x for x in sorted(observed) if x[0] == 'accept' and x[1] == rc)
    check(f'accept_{rc}_trailing_space', output_case(command, rc, (out[:-1]+' \n').encode(), err.encode()), 'TIN_DUNG_GIA')

# Actual subprocess failures, with no returned CompletedProcess to inspect.
real_run = subprocess.run
for fault in ('timeout', 'spawn'):
    def limited(cmd, *args, **kwargs):
        if fault == 'timeout':
            return real_run(cmd, *args, timeout=0.05, **kwargs)
        return real_run([str(R/'no-such-interpreter'), *cmd[1:]], *args, **kwargs)
    for treatment in ('uncaught', 'wrapped', 'collected', 'swallowed'):
        def case(c):
            errors = []
            subprocess.run = limited
            try:
                if treatment == 'uncaught':
                    T.run(slow, ['status'])
                else:
                    try:
                        T.run(slow, ['status'])
                    except Exception as ex:
                        if treatment == 'wrapped':
                            raise T.ChotDs('asserted CLI failed') from ex
                        errors.append(type(ex).__name__)
            finally:
                subprocess.run = real_run
            if treatment == 'collected' and errors:
                raise T.ChotDs('collected: '+str(errors))
        check(f'{fault}_{treatment}', case, 'TIN_DUNG_GIA')

def throw(ex, cause=None):
    raise ex from cause
for name, fn, expected in [
    ('ordinary_assert', lambda c: throw(AssertionError('fixture')), 'TIN_DUNG_GIA'),
    ('chot', lambda c: throw(T.ChotDs('semantic')), 'GIET'),
    ('subclass', lambda c: throw(type('Child', (T.ChotDs,), {})('subclass')), 'TIN_DUNG_GIA'),
    ('wrapped_cli', lambda c: throw(T.ChotDs('wrap'), T.CliSapDo('crash')), 'TIN_DUNG_GIA'),
    ('wrapped_group', lambda c: throw(T.ChotDs('wrap'), ExceptionGroup('group', [T.CliSapDo('crash')])), 'TIN_DUNG_GIA'),
    ('skip_plain', lambda c: throw(T.BoQua('skip')), 'TIN_DUNG_GIA'),
    ('skip_oserror', lambda c: throw(T.BoQua('skip'), OSError('fixture unavailable')), 'BO_QUA'),
    ('system_exit', lambda c: throw(SystemExit(2)), 'SystemExit'),
]:
    check(name, fn, expected)

def from_none(c):
    try:
        raise T.CliSapDo('crash')
    except T.CliSapDo:
        raise T.ChotDs('wrap') from None
check('from_none', from_none, 'TIN_DUNG_GIA')

# Repeat r1's real-product failure caught and aggregated outside except.
fault_dir = R/'product-fault'
fault_dir.mkdir(exist_ok=True)
product = T.CANONICAL.read_text(encoding='utf-8')
anchor = 'def _bieu_dien_duong(p: str, root: Path) -> set[str]:\n'
assert product.count(anchor) == 1
(fault_dir/'packet_loop.py').write_text(product.replace(anchor, anchor+'    raise ValueError("review actual failure")\n'), encoding='utf-8')
(fault_dir/'launcher.py').write_bytes((T.HERE/'launcher.py').read_bytes())
for name, script, expected in [('r1_collected_healthy', T.CANONICAL, 'SONG'), ('r1_collected_fault', fault_dir/'packet_loop.py', 'TIN_DUNG_GIA')]:
    def collected(c):
        errors = []
        try:
            T.case_ds1899_begin(c)
        except Exception as ex:
            errors.append(str(ex))
        if errors:
            raise T.ChotDs('table failures: '+repr(errors))
    check(name, collected, expected, script=script)

# Nested suites preserve the parent's existing marker and restore on every exit.
def nested(c):
    try:
        T.run(fake, ['init', '7', '', b'outside\n'.hex()])
    except T.CliSapDo:
        pass
    old = T.CASES
    T.CASES = [('ds1899_nested_ok', lambda c: None)]
    try:
        T.chay_suite(c.script, c.tmp/'nested')
    finally:
        T.CASES = old
check('nested_preserves_outer_fault', nested, 'TIN_DUNG_GIA')

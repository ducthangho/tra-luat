import json
import sys
from pathlib import Path

ROOT = Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho')
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / '.claude/dev'))
import packet_loop_test as T

source = T.CANONICAL.read_text(encoding='utf-8')
cases = {'ds1899_begin', 'ds1899_state', 'ds1899_review_codex'}
results = []
for label, function, expression in [
    ('baseline', None, None),
    ('bd_keyerror', '_bieu_dien_duong', "KeyError('reviewer probe')"),
    ('bd_calledprocesserror', '_bieu_dien_duong', "__import__('subprocess').CalledProcessError(9, 'reviewer probe')"),
    ('bd_exception', '_bieu_dien_duong', "Exception('reviewer probe')"),
    ('ds_exception', '_ds_duong', "Exception('reviewer probe')"),
    ('bd_invalidoperation', '_bieu_dien_duong', "__import__('decimal').InvalidOperation('reviewer probe')"),
]:
    target = OUT / 'm01-probes' / label
    target.mkdir(parents=True, exist_ok=True)
    code = source
    if function:
        anchor = ('def _bieu_dien_duong(p: str, root: Path) -> set[str]:\n'
                  if function == '_bieu_dien_duong' else 'def _ds_duong(v) -> list:\n')
        assert code.count(anchor) == 1
        code = code.replace(anchor, anchor + '    raise ' + expression + '\n', 1)
    script = target / 'packet_loop.py'
    script.write_text(code, encoding='utf-8')
    (target / 'launcher.py').write_bytes((T.HERE / 'launcher.py').read_bytes())
    result = T.chay_suite(script, target / 'suite', cases)
    row = {'probe': label, 'cases': {name: {'classification': T._phan_loai_giet(value), 'detail': str(value)} for name, value in result.items()}}
    results.append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)
(OUT / 'm01-probes.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

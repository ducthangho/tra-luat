import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'thu/ops'))
import don_rac_test as T

CANDIDATE = ROOT / 'thu/ops/don_rac.py'
BASE = ROOT / 'nen/don_rac.py'
MUTANT = ROOT / 'clock_mutant/don_rac.py'
MUTANT.parent.mkdir(exist_ok=True)
anchor = 'datetime.strptime(bn.d["luc_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)'
source = CANDIDATE.read_text()
assert source.count(anchor) == 2
MUTANT.write_text(source.replace(anchor, 'datetime.now(timezone.utc)'))
for name in ('lease_publish.py', 'bien_nhan_v2.py'):
    shutil.copyfile(ROOT / 'nen' / name, MUTANT.parent / name)

CLOCK = '''from datetime import datetime as D, timezone
class Clock(D):
    calls = 0
    @classmethod
    def now(cls, tz=None):
        cls.calls += 1
        return D.fromtimestamp(1893456000 if cls.calls == 1 else 1893456002, tz)
m.datetime = Clock
original = m.TienDo.__init__
def delayed(self, *args, **kwargs):
    original(self, *args, **kwargs)
    assert m.datetime.now(timezone.utc).timestamp() == 1893456002
m.TienDo.__init__ = delayed
'''

for gate in ('7_ngay', '15_ngay'):
    for version, path, expected_keep in [('base', BASE, True), ('candidate', CANDIDATE, True), ('mutant', MUTANT, False)]:
        T.MA['don_rac'] = path
        with T.kho() as k:
            if gate == '7_ngay':
                k.nhanh('cu', luc='2029-12-25T00:00:01Z')
                k.gop('cu')
                rc, d, e = k.chay('nhanh', ap=True, rc_mong=None, chen=CLOCK)
                kept = k.con('cu')
                result = T.tt(d, 'nhanh', 'cu')
            else:
                k.nhanh('x')
                root, target = T.dung_may(k, 'c.don-rac-cho-20291217T000000Z-0123abcd', 'x')
                rc, d, e = T.chay_may(k, root, ap=True, rc_mong=None, chen=CLOCK)
                kept = target.exists()
                result = T.tt(d, 'thu_muc', target)
            assert rc == 0 and kept == expected_keep, (gate, version, rc, d, e)
            print(json.dumps(dict(gate=gate, version=version, rc=rc, receipt_time=d['luc_utc'], later_time='2030-01-01T00:00:02Z', kept=kept, result=result, passed=True)), flush=True)
print('PASS 6/6: base and candidate keep at receipt time; both late-clock mutants fail the keep invariant')

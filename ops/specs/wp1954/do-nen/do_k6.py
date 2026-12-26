import importlib.util, sys, tempfile, traceback
from pathlib import Path
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).resolve() / ".claude/dev"))
root = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("plt", root / ".claude/dev/packet_loop_test.py")
m = importlib.util.module_from_spec(spec); sys.modules["plt"] = m; spec.loader.exec_module(m)
C, W, CA = m._CMT, m._WIN, m._c1106_ca
U = dict(spec_path="ops/land/X.md", them={"ops/land/x.py": "a = 1\n"})
win_ok = [{"id": "t1", "ket_qua": "passed"}]
def hai(*fs):
    return lambda x, w, h: [f(x, w, h) for f in fs]
def winsai(**doi):
    def f(x, w, h):
        if h:
            v = {"sha": h, "os": "Windows", "tests": [{"id": "t1", "ket_qua": "passed"}]}
            for k, val in doi.items():
                v[k] = val(h) if callable(val) else val
            x.update(win=v)
    return f
KHAC = "0" * 40
ca = {
 "N1_required_win": CA(0, doi=hai(C("windows: H required"), W(win_ok)), **U),
 "N1_required_mien": CA(0, doi=C("windows: H required", "windows: H mien"), **U),
 "N2_win_khong_chot": CA(12, "K6", doi=W(win_ok), **U),
 "N2_required_khong_win": CA(12, "K6", doi=C("windows: H required"), **U),
 "N2_chot_sha_khac": CA(12, "K6", doi=hai(C(f"windows: {KHAC} required"), W(win_ok)), **U),
 "N2_hai_chot": CA(12, "K6", doi=hai(C("windows: H required", "windows: H not_required"), W(win_ok)), **U),
 "N2_win_sha_khac": CA(12, "K6", doi=hai(C("windows: H required"), winsai(sha=KHAC)), **U),
 "N2_win_linux": CA(12, "K6", doi=hai(C("windows: H required"), winsai(os="Linux")), **U),
 "N2_win_rong": CA(12, "K6", doi=hai(C("windows: H required"), winsai(tests=[])), **U),
 "N2_win_failed": CA(12, "K6", doi=hai(C("windows: H required"), winsai(tests=[{"id": "t1", "ket_qua": "failed"}])), **U),
 "N2_win_trung_id": CA(12, "K6", doi=hai(C("windows: H required"), winsai(tests=[{"id": "t1", "ket_qua": "passed"}]*2)), **U),
 "N2_win_id_rong": CA(12, "K6", doi=hai(C("windows: H required"), winsai(tests=[{"id": "", "ket_qua": "passed"}])), **U),
}
script = root / ".claude/dev/packet_loop.py"
for ten, f in ca.items():
    c = m.Ctx(script, Path(tempfile.mkdtemp(prefix="k6do-")))
    try:
        f(c); print("DAT ", ten)
    except Exception as e:
        print("HONG", ten, type(e).__name__, str(e)[:160].replace("\n", " "))

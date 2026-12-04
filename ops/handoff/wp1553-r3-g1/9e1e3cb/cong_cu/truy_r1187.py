"""Driver ngoài kho: chạy ca r1187_spec_packet_int dưới đột biến r1187_spec_packet_type và in NGOẠI LỆ GỐC (ex.__cause__) làm CLI sập.
  truy_r1187.py <gốc kho>"""
import importlib.util, sys, tempfile, traceback
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True
tep = goc / ".claude/dev/packet_loop_test.py"; sys.path.insert(0, str(tep.parent))
sp = importlib.util.spec_from_file_location("plt_r", tep); T = importlib.util.module_from_spec(sp); sys.modules["plt_r"] = T; sp.loader.exec_module(T)
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="backslashreplace")
ca = dict(T.CASES)["r1187_spec_packet_int"]
ma = T.CANONICAL.read_text(encoding="utf-8"); tim, thay, dich = T.MUTANTS["r1187_spec_packet_type"]
assert ma.count(tim) == 1
with tempfile.TemporaryDirectory(prefix="r1187_") as td:
    td = Path(td)
    for nhan, than in (("ban_goc", ma), ("dot_bien", ma.replace(tim, thay, 1))):
        d = td / nhan; d.mkdir(); (d / "packet_loop.py").write_text(than, encoding="utf-8", newline="\n")
        for f in T.HERE.glob("*.py"):
            if f.name not in ("packet_loop.py",) and not (d / f.name).exists():
                (d / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        w = td / ("w_" + nhan); w.mkdir(); c = T.Ctx(d / "packet_loop.py", w)
        try:
            ca(c); print(nhan, "=> ca XANH")
        except BaseException as ex:  # noqa: BLE001
            g = ex.__cause__
            print(nhan, "=>", type(ex).__name__, str(ex)[:160])
            while g is not None:
                print("   nguyên nhân:", type(g).__name__, str(g)[:300]); [print("   tại:", Path(tb.filename).name, tb.lineno, (tb.line or "")[:230]) for tb in traceback.extract_tb(g.__traceback__)[-4:]]; g = g.__cause__

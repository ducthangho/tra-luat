"""Driver ngoài kho: chạy TỪNG BIẾN THỂ của các ca `cong_d2b_*` cho trước (không dừng ở biến thể đỏ đầu tiên) — để lập bảng biểu hiện trên một gốc.
  bien_the_d2b.py <gốc kho> <tên ca>... [-- <chuỗi con của tên biến thể>...]"""
import importlib.util, inspect, sys, tempfile
from pathlib import Path
a = sys.argv[1:]
loc = a[a.index("--") + 1:] if "--" in a else []
a = a[:a.index("--")] if "--" in a else a
goc, cas = Path(a[0]).resolve(), a[1:]
sys.dont_write_bytecode = True
tep = goc / ".claude/dev/packet_loop_test.py"
sys.path.insert(0, str(tep.parent))
sp = importlib.util.spec_from_file_location("plt_bt", tep); T = importlib.util.module_from_spec(sp); sys.modules["plt_bt"] = T; sp.loader.exec_module(T)
for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="backslashreplace")
with tempfile.TemporaryDirectory(prefix="plt_bt_") as td:
    for i, ten in enumerate(cas):
        nl = inspect.getclosurevars(T._D2B_CA[ten]).nonlocals
        (d := Path(td) / str(i)).mkdir()
        c = T.Ctx(T.CANONICAL, d); c.b4 = ten
        x = T._d1106_kho(c, **nl["kho"])
        for b in nl["bien_the"]:
            if loc and not any(k in b[0] for k in loc):
                continue
            try:
                T._d2b_do(c, x, *b[:5], **(b[5] if len(b) > 5 else {}))
                print(f"{ten}  {b[0]}  DAT")
            except Exception as ex:
                print(f"{ten}  {b[0]}  DO  {type(ex).__name__}: {str(ex)[:260]}")

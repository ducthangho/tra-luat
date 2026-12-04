"""Driver ngoài kho — ma trận ĐỘT BIẾN SẢN PHẨM × BIẾN THỂ của một ca `cong_d2b_*`: dưới mỗi đột biến của `packet_loop.py`, chạy TỪNG biến thể của ca
(không dừng ở biến thể đỏ đầu tiên) và in những biến thể đổi màu. Dùng để chứng minh một ca thật sự đo tầng D2b: gỡ chốt D2b thì biến thể nào ĐỎ.
  ma_tran_d2b.py <gốc kho> <tên ca> <tên đột biến hoặc tiền tố>...
Chỉ nhận đột biến SẢN PHẨM (không thuộc MUTANTS_NHAM_TEST). Dòng đầu: bản gốc (0 biến thể lệch thì ma trận mới có nghĩa)."""
import importlib.util, inspect, sys, tempfile
from pathlib import Path

goc, ca, *chon = sys.argv[1:]
goc = Path(goc).resolve()
sys.dont_write_bytecode = True
tep = goc / ".claude/dev/packet_loop_test.py"
sys.path.insert(0, str(tep.parent))
sp = importlib.util.spec_from_file_location("plt_mt", tep); T = importlib.util.module_from_spec(sp); sys.modules["plt_mt"] = T; sp.loader.exec_module(T)
for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="backslashreplace")
nl = inspect.getclosurevars(T._D2B_CA[ca]).nonlocals
ma = T.CANONICAL.read_text(encoding="utf-8")
with tempfile.TemporaryDirectory(prefix="plt_mt_") as td:
    td = Path(td)
    (td / "kho").mkdir()
    c0 = T.Ctx(T.CANONICAL, td / "kho"); c0.b4 = ca
    x = T._d1106_kho(c0, **nl["kho"])

    def do(script, nhan):
        (d := td / nhan).mkdir()
        c = T.Ctx(script, d); c.b4 = ca
        lech = []
        for b in nl["bien_the"]:
            try:
                T._d2b_do(c, x, *b[:5], **(b[5] if len(b) > 5 else {}))
            except T.ChotB4 as ex:
                lech.append((b[0], str(ex.args[1]).split("; stderr=")[0][len(b[0]) + 2:][:150]))
            except Exception as ex:  # noqa: BLE001 — không phải tín hiệu chốt: ghi riêng
                lech.append((b[0], f"KHONG_PHAI_CHOT {type(ex).__name__}: {str(ex)[:120]}"))
        return lech
    print(f"# ca {ca}: {len(nl['bien_the'])} biến thể · gốc {goc} · packet_loop.py sha256 {__import__('hashlib').sha256(ma.encode()).hexdigest()[:16]}")
    print(f"ban_goc\t{len(do(T.CANONICAL, 'goc'))} biến thể lệch")
    for ten, (tim, thay, dich) in T.MUTANTS.items():
        if not any(ten == k or ten.startswith(k) for k in chon):
            continue
        if ten in T.MUTANTS_NHAM_TEST or any(t not in ma for t, _ in T._cap_thay_the(tim, thay)):
            print(f"{ten}\tKHONG_AP_DUNG (đột biến harness hoặc neo vắng)")
            continue
        than = ma
        for t, th in T._cap_thay_the(tim, thay):
            than = than.replace(t, th, 1)
        (m := td / f"m_{ten}").mkdir()
        (m / "packet_loop.py").write_text(than, encoding="utf-8", newline="\n")
        (m / "launcher.py").write_text((T.HERE / "launcher.py").read_text(encoding="utf-8"), encoding="utf-8")
        lech = do(m / "packet_loop.py", f"r_{ten}")
        print(f"{ten}\tđích khai {[d.removeprefix('cong_d2b_') for d in dich]}\t{len(lech)} biến thể ĐỎ\t" + " · ".join(f"{n} ⇒ {v}" for n, v in lech))

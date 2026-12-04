#!/usr/bin/env python3
"""Driver ngoài kho: chạy MỘT TẬP ca (và tuỳ chọn một tập đột biến) của `.claude/dev/packet_loop_test.py` trên một gốc kho.
  chay_tap.py <gốc kho> ca <tiền tố hoặc tên>...        → mỗi ca một dòng `ID  KQ`, dòng tổng `TAP: N/M dat`
  chay_tap.py <gốc kho> db <tên đột biến hoặc tiền tố>... → mỗi đột biến một dòng `ID  HANG {ca: hạng}`, dòng tổng
Hạng đột biến dùng CHÍNH `_phan_loai_giet` + logic nhánh 3 của `_legacy_main` (ca đích ĐỎ đúng tín hiệu · đối chứng khác họ XANH)."""
import hashlib, importlib.util, sys, tempfile
from pathlib import Path

goc, che_do, *chon = sys.argv[1:]
goc = Path(goc).resolve()
sys.dont_write_bytecode = True
tep = goc / ".claude/dev/packet_loop_test.py"
sys.path.insert(0, str(tep.parent))
sp = importlib.util.spec_from_file_location("plt_tap", tep)
T = importlib.util.module_from_spec(sp); sys.modules["plt_tap"] = T; sp.loader.exec_module(T)
for s in (sys.stdout, sys.stderr):
    s.reconfigure(encoding="utf-8", errors="backslashreplace")
khop = lambda ten: any(ten == c or ten.startswith(c) for c in chon)
with tempfile.TemporaryDirectory(prefix="plt_tap_") as td:
    tmp = Path(td)
    if che_do == "ca":
        ten = {t for t, _ in T.CASES if khop(t)}
        ket = T.chay_suite(T.CANONICAL, tmp / "nen", chi_chay=ten)
        for t in sorted(ket):
            v = ket[t]
            print(f"{t}  {'DAT' if v is None else 'BO_QUA' if isinstance(v, T.BoQua) else 'DO'}{'' if v is None else '  ' + str(v)[:900]}")
        dat = sum(v is None for v in ket.values())
        print(f"TAP: {dat}/{len(ket)} dat (yeu cau {len(ten)})")
        sys.exit(0 if ket and dat == len(ket) == len(ten) else 1)
    goc_ma, goc_test, xau, n = T.CANONICAL.read_text(encoding="utf-8"), tep.read_text(encoding="utf-8"), 0, 0
    for ten_mut, (tim, thay, phai_chet) in T.MUTANTS.items():
        if not khop(ten_mut):
            continue
        n += 1
        cap = T._cap_thay_the(tim, thay)
        than, db_test, thieu = T._phan_loai_dot_bien(ten_mut, cap, goc_ma, goc_test)
        if thieu:
            print(f"{ten_mut}  HONG  neo vang {thieu!r}"[:400]); xau += 1; continue
        d = tmp / ("mut_" + hashlib.sha256(ten_mut.encode()).hexdigest()[:16]); d.mkdir()
        for t, th in cap:
            than = than.replace(t, th, 1)
        (d / "packet_loop.py").write_text(goc_ma if db_test else than, encoding="utf-8", newline="\n")
        (d / "launcher.py").write_text((T.HERE / "launcher.py").read_text(encoding="utf-8"), encoding="utf-8")
        suite = T
        if db_test:
            (d / "packet_loop_test.py").write_text(than, encoding="utf-8", newline="\n")
            sp2 = importlib.util.spec_from_file_location(f"plt_{ten_mut}", d / "packet_loop_test.py")
            suite = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(suite); suite.HERE, suite.ROOT = T.HERE, T.ROOT
        dc = suite._doi_chung_khac_ho(phai_chet) + suite._controls1187(ten_mut, phai_chet) + suite._controls1174(ten_mut, phai_chet)
        ket = suite.chay_suite(d / "packet_loop.py", d, chi_chay=set(phai_chet) | set(dc))
        hang = {t: suite._phan_loai_giet(ket.get(t)) for t in phai_chet}
        oan = [t for t in dc if ket.get(t) is not None]
        ok = all(h == "GIET" for h in hang.values()) and not oan
        xau += not ok
        print(f"{ten_mut}  {'GIET' if ok else 'KHONG_GIET'}  {hang}{'  OAN ' + str(oan) if oan else ''}" + ("" if ok else "  " + str({t: str(ket.get(t))[:300] for t in phai_chet})))
    print(f"DOT BIEN TAP: {n - xau}/{n} giet dung")
    sys.exit(0 if n and not xau else 1)

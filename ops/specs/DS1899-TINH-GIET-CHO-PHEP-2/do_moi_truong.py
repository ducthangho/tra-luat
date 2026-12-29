#!/usr/bin/env python3
"""T10 của DS1899-TINH-GIET-CHO-PHEP-2. do_moi_truong.py KHO KHO_NEN i/N: chạy 13 ca ds1899 trên bản gốc với thư mục tạm có tên lạ nhưng hợp lệ và với biến ngôn ngữ, múi giờ
khác. Mọi ca phải đạt, trừ ca vốn đã đỏ trên KHO_NEN trong đúng cấu hình ấy: bảng không được từ chối một lượt chạy hợp lệ chỉ vì máy khác máy."""
import os, subprocess, sys, tempfile
kho, nen, mn = *map(os.path.abspath, sys.argv[1:3]), sys.argv[3]; i, n = map(int, mn.split("/"))
CA = [("tep:" + t, {}) for t in ("a:b", "O'Brien", 'n"h', "a b ", "Quốc hội", "a+(b)[c]{2}^$|", "a\\b", "KeyError: 'x'", "<state><bien_nhan>", "a\tb", "50%", "a\r\nb", "a\nb", "a\udcffb")] + [
    (k + "=" + v, {k: v}) for k, v in (("LC_ALL", "C"), ("LC_ALL", "C.UTF-8"), ("TZ", "Asia/Ho_Chi_Minh"), ("TZ", "America/St_Johns"), ("PYTHONUTF8", "0"), ("PYTHONWARNINGS", "default"), ("NO_COLOR", "1"))]
MA = """import sys,tempfile;from pathlib import Path;sys.path.insert(0,".claude/dev");sys.argv=["x"];import packet_loop_test as T
t={t for t,_ in T.CASES if t.startswith("ds1899_")}
with tempfile.TemporaryDirectory() as d: k=T.chay_suite(T.CANONICAL,Path(d),chi_chay=t)
do={a:str(b)[:300] for a,b in k.items() if b is not None};print(len(k)-len(do),"/",len(t),*do,sep="|");print(ascii(do),file=sys.stderr);sys.exit(bool(do))"""
xau = 0
for ten, bien in CA[i::n]:
    with tempfile.TemporaryDirectory(prefix="mt_") as d:
        if ten.startswith("tep:"): os.mkdir(x := os.path.join(d, ten[4:])); bien = {"TMPDIR": x}
        def chay(k): return subprocess.run([sys.executable, "-c", MA], cwd=k, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **bien})
        do = lambda p: set(p.stdout.strip().split("|")[3:]) if "|/|" in p.stdout else {"KHÔNG CHẠY"}  # noqa: E731
        p = chay(kho); san = do(chay(nen)) if p.returncode else set(); moi = do(p) - san
        xau += bool(moi) or "KHÔNG CHẠY" in do(p); print("DO" if moi else "ok", ascii(ten), p.stdout.strip().split("|")[:3], "đỏ sẵn trên nền:" + str(sorted(san)) if san else "", (sorted(moi), p.stderr[-900:]) if moi else "", flush=True)
print("XAU", xau, "/", len(CA[i::n]))

#!/usr/bin/env python3
"""T10 của DS1899-TINH-GIET-CHO-PHEP-2. do_moi_truong.py KHO i/N: chạy 13 ca ds1899 trên bản gốc với thư mục tạm có tên lạ nhưng hợp lệ và với biến ngôn ngữ, múi giờ
khác. Mọi ca phải đạt: bảng không được từ chối một lượt chạy hợp lệ chỉ vì máy khác máy."""
import os, subprocess, sys, tempfile
kho, mn = os.path.abspath(sys.argv[1]), sys.argv[2]; i, n = map(int, mn.split("/"))
CA = [("tep:" + t, {}) for t in ("a:b", "O'Brien", 'n"h', "a b ", "Quốc hội", "a+(b)[c]{2}^$|", "a\\b", "KeyError: 'x'", "<state><bien_nhan>", "a\tb", "50%")] + [
    (k + "=" + v, {k: v}) for k, v in (("LC_ALL", "C"), ("LC_ALL", "C.UTF-8"), ("TZ", "Asia/Ho_Chi_Minh"), ("TZ", "America/St_Johns"), ("PYTHONUTF8", "0"), ("PYTHONWARNINGS", "default"), ("NO_COLOR", "1"))]
MA = """import sys,tempfile;from pathlib import Path;sys.path.insert(0,".claude/dev");sys.argv=["x"];import packet_loop_test as T
t={t for t,_ in T.CASES if t.startswith("ds1899_")}
with tempfile.TemporaryDirectory() as d: k=T.chay_suite(T.CANONICAL,Path(d),chi_chay=t)
do={a:str(b)[:300] for a,b in k.items() if b is not None};print(len(k)-len(do),"/",len(t),do);sys.exit(bool(do))"""
xau = 0
for ten, bien in CA[i::n]:
    with tempfile.TemporaryDirectory(prefix="mt_") as d:
        if ten.startswith("tep:"): os.mkdir(x := os.path.join(d, ten[4:])); bien = {"TMPDIR": x}
        p = subprocess.run([sys.executable, "-c", MA], cwd=kho, capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **bien})
        xau += p.returncode != 0; print("ok" if p.returncode == 0 else "DO", repr(ten), p.stdout.strip()[-900:] if p.returncode else p.stdout.split("{")[0], p.stderr[-400:] if p.returncode else "", flush=True)
print("XAU", xau, "/", len(CA[i::n]))

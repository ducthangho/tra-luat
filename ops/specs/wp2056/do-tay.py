"""Phép đo tay của wp2056 A2: python3 -B do-tay.py <checkout T>. Không ghi vào checkout ấy. Dòng cuối `DO TAY: n/n`."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

T = Path(sys.argv[1]).resolve()
KIEM, MA = "ops/don_rac_test.py", "ops/don_rac.py"
s, m = ((T / x).read_text(encoding="utf-8") for x in (KIEM, MA))
X20, X21, M14, Z01 = "x20_lenh_gia_mat_thi_dung", "x21_khong_do_duoc_khong_phai_dat", "m14_sao_luu_phuc_hoi_du", "z01_guong_lech_thi_do_lai"
# sửa một chỗ của bộ kiểm: ca phải hỏng với mã thoát và đoạn chữ này
TRUOC_X20 = '                sys.audit("don_rac_test.thieu_gia"'
GOC_X20 = '                os.write(2, b"thieu lenh gia'
SUA = [('args[0] in ("gh", "git"):\n            args = [sys', 'args[0] in ():\n            args = [sys', X20, 3, "DO:"), ("if not os.path.isfile(args[2]):", "if False:", X20, 3, "DO:"),
       (TRUOC_X20, "                os.system('gh')\\n" + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (TRUOC_X20, "                os.system('exit 0')\\n" + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (TRUOC_X20, '                subprocess.run([sys.executable, "-c", "pass"], executable=os.path.join(os.path.dirname(BIN), "la", "gh"))\n'
        + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (TRUOC_X20, '                subprocess.run([sys.executable, "-B", os.path.join(os.path.dirname(BIN), "la", "gh")])\n'
        + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (TRUOC_X20, '                subprocess.run([os.environ["DON_RAC_GIT_THAT"], "--version"])\n'
        + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (TRUOC_X20, '                subprocess.run([sys.executable, "-B", os.path.join(BIN, "gh")], executable=os.path.join(os.path.dirname(BIN), "la", "gh"))\n'
        + TRUOC_X20, X20, 3, "gọi lệnh ngoài danh sách"),
       (GOC_X20, '                if args[2].endswith("git"): super().__init__([sys.executable, "-B", os.path.join(BIN, "gh"), "api", "-X", "GET", "repos/o/r"]); self.wait()\n'
        + GOC_X20, X20, 3, "vẫn chạy tiếp sau khi thiếu"),
       (GOC_X20, "                os.system('exit 0')\\n" + GOC_X20, X20, 3, "vẫn chạy tiếp sau khi thiếu"),
       (GOC_X20, "                open(os.path.join(BIN, 'x'), 'w').close()\\n" + GOC_X20, X20, 3, "vẫn chạy tiếp sau khi thiếu"),
       ('return 5, f"KHONG', 'return 0, f"KHONG', X21, 3, "DO:"), ('if getattr(e, "winerror", None) != 1314:     # 1314', "if False:     # 1314", X21, 3, "DO:"),
       ('        tao_symlink(lk, dich)', '        try:\n            tao_symlink(lk, dich)\n        except KhongDoDuoc:\n            return', X21, 3, "DO:"),
       ('mock.patch.object(subprocess, "Popen", PopenGhim), ', "", Z01, 4, "FileNotFoundError")]
GIA = '''
import shutil as _s
_goc = _s.rmtree
def _gia(p, *a, **kw):
    if os.path.basename(str(p)) != "c1":
        return _goc(p, *a, **kw)
    globals()["xoa_chi_doc"] = lambda _: (_ for _ in ()).throw(OSError("gia"))
    e = PermissionError(13, "Access is denied", %s)
    if e.filename:
        os.chmod(e.filename, %s)
    raise e
_s.rmtree = _gia
'''
DT = 'str(next(Path(p).glob(".git/objects/??/*")))'
CD, KHAC = "vướng tệp chỉ đọc trong .git/objects", "vướng chỗ khác"
# gỡ clone hỏng ở một chỗ: `m14` phải đỏ mã 3 và nói đúng chỗ
HONG = [("đối tượng chỉ đọc", DT, True, CD), ("đối tượng ghi được", DT, False, KHAC), ("tệp ngoài .git", 'str(Path(p) / "moi.txt")', True, KHAC),
        (".git/HEAD", 'str(Path(p) / ".git/HEAD")', True, KHAC), ("đi vòng qua ..", 'os.path.join(str(p), ".git", "objects", "..", "..", "moi.txt")', True, KHAC),
        ("không có tên tệp", "None", True, KHAC)]
dat = tong = 0


def bao(ten, rc, ra, mong_rc, mong):
    global dat, tong
    ok = rc == mong_rc and mong in ra
    dat, tong = dat + ok, tong + 1
    print("DAT" if ok else "HONG", ten, rc, ra.strip().replace("\n", " ")[:230])


with tempfile.TemporaryDirectory() as t:
    c = Path(t) / "c"
    subprocess.run(["git", "clone", "-q", "--shared", str(T), str(c)], check=True)
    chay = lambda ca: subprocess.run([sys.executable, "-B", str(c / KIEM), "--mot-ca", ca], capture_output=True, text=True, encoding="utf-8")
    for a, b, ca, rc, mong in SUA:
        assert s.count(a) == 1, a
        (c / KIEM).write_text(s.replace(a, b), encoding="utf-8")
        q = chay(ca)
        bao(a.strip()[:60], q.returncode, q.stdout, rc, mong)
    (c / KIEM).write_text(s, encoding="utf-8")
    i = m.index("def lenh_may(")
    for ten, tep, doc, mong in HONG:
        them = GIA % (tep, 0o444 if doc else 0o644)
        (c / MA).write_text(m[:i] + them.lstrip() + "\n\n" + m[i:], encoding="utf-8")
        q = chay(M14)
        bao(ten, q.returncode, q.stdout, 3, mong)
    j = m.index("\n", i)
    (c / MA).write_text(m[:j] + '\n    raise Dung(4, "mo phong")\n' + m[j:], encoding="utf-8")
    q = chay(M14)
    bao("dừng trước biên nhận", q.returncode, q.stdout, 3, "mo phong")
print(f"DO TAY: {dat}/{tong}")
sys.exit(dat != tong)

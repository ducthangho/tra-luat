#!/usr/bin/env python3
"""wp1535: base B có hợp lệ không. Dùng: python3 -B kiem_b.py <kho> <mốc 40 hex> <B 40 hex>
rc 0 hợp lệ · 1 không hợp lệ (in từng lý do) · 2 không đo được. Chỉ đọc kho; dựng cây của B ở thư mục tạm bằng `git archive`."""
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile

GIU = ("ops/ci_duong_nhanh.py", "ops/kiem_ho_so_land.py", "ops/kiem_ho_so_land_test.py")
HAI = {"ops/land/pr1510-r1509-acl-codex-land-evidence.yaml": "6d7a210cc10aa49714c0098eb0e11b5931fbf8da785d0f183dd16038739dd0fb",
       "ops/land/pr1614-wp1604-land-evidence.yaml": "651833230cf3186967d7cc5369f356fdaed3c60663154cd4e7a339ad86630d9b"}
DO7 = "ops/land/pr1618-ci-don-ref-land-evidence.yaml"
CA = ("t55_kiem_re_chay_validator_land_toan_cay", "t58_bang_uy_nhiem_phu_dung_buoc_bi_bo", "t142_kiem_re_tu_choi_goc_khong_phai_cha_mot")


def chay(argv, **kw):
    return subprocess.run(argv, capture_output=True, timeout=300, **kw)


def main():
    if len(sys.argv) != 4 or not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in sys.argv[2:]):
        print("KHONG DO DUOC: can <kho> <moc 40 hex> <B 40 hex>")
        return 2
    kho, moc, b = sys.argv[1:]
    for x in (moc, b):
        if chay(["git", "-C", kho, "cat-file", "-e", x + "^{commit}"]).returncode:
            print(f"KHONG DO DUOC: thieu commit {x}")
            return 2
    sai = []
    d = chay(["git", "-C", kho, "diff", "--name-only", moc, b, "--", *GIU])
    goi = chay(["git", "-C", kho, "archive", b, "ops", ".claude/dev", ".github/workflows"])
    if d.returncode or goi.returncode:
        print("KHONG DO DUOC: git diff/archive hong")
        return 2
    if d.stdout.strip():
        sai.append(f"tep giu nguyen da doi: {d.stdout.decode().split()}")
    with tempfile.TemporaryDirectory(prefix="wp1535-b-") as t:
        tarfile.open(fileobj=io.BytesIO(goi.stdout)).extractall(t, filter="data")
        r = chay([sys.executable, "-B", "ops/kiem_ho_so_land.py", "--root", ".", "--json"], cwd=t)
        try:
            j = json.loads(r.stdout)
        except ValueError:
            print(f"KHONG DO DUOC: kiem_ho_so_land rc={r.returncode} khong ra JSON")
            return 2
        truot = {x["duong_dan"]: x["ly_do"] for x in j["tep"] if x["trang_thai"] == "TRUOT"}
        if set(truot) != set(HAI) or not all("ở authorization_url (" in v for v in truot.values()):
            sai.append(f"tap TRUOT lech: {truot}")
        if r.returncode != 1 or j["n_mien_tru"] or not j["n_dat"] or any(x["trang_thai"] == "LOI" for x in j["tep"]):
            sai.append(f"rc={r.returncode} mien_tru={j['n_mien_tru']} dat={j['n_dat']} hoac co LOI")
        import hashlib
        import pathlib
        for p, h in HAI.items():
            q = pathlib.Path(t, p)
            if not q.is_file() or hashlib.sha256(q.read_bytes()).hexdigest() != h:
                sai.append(f"bam {p} khac ban da duyet")
        do7 = pathlib.Path(t, DO7)
        if DO7 not in {x["duong_dan"] for x in j["tep"] if x["trang_thai"] == "DAT"} or len(re.findall(
                rb"(?m)^authorization_url: \S+?#issuecomment-\d+", do7.read_bytes())) != 1:
            sai.append(f"{DO7} khong con lam mau duoc cho dau do DO7")
        dk = chay([sys.executable, "-B", "-c", "import runpy; m = runpy.run_path('.claude/dev/ci_dang_ky_test.py'); k = 'ops/kiem_ho_so_land_test.py'; "
                   "print(k in m['MOI'] and k not in m['CACH_LY'] and k not in m['NHE'])"], cwd=t)
        if dk.stdout.decode().split()[-1:] != ["True"]:
            sai.append(f"bo test L-6 khong con dang ky chay thuong: {dk.stdout[-80:]!r} {dk.stderr[-120:]!r}")
        ci = pathlib.Path(t, ".github/workflows/ci.yml").read_text(encoding="utf-8")
        for dong in ("python ops/ci_duong_nhanh.py kiem-re", "python .claude/dev/ci_dang_ky_test.py --chay"):
            if not re.search(r"^\s+(run: )?" + re.escape(dong) + r"\s*$", ci, re.M):
                sai.append(f"ci.yml khong con goi `{dong}`")
        nguon = pathlib.Path(t, "ops/ci_duong_nhanh_test.py").read_text(encoding="utf-8")
        for x in (*(f"def {c}(" for c in CA), "def t56_dau_do_bi_bat_tren_duong_nhanh(", "\nDAU_DO = {", "\nUY_NHIEM = {", "\n_KIEM_RE_GOI = (", "def chay_that_bo_ca_du_lieu("):
            if nguon.count(x) != 1:
                sai.append(f"diem noi {x.strip()!r} co {nguon.count(x)} cho")
        if "t1535" in nguon or '"DO7"' in nguon:
            sai.append("ten t1535 hoac DO7 da co nguoi dung")
    for x in sai:
        print("SAI:", x)
    print(f"BASE: {'HOP LE' if not sai else 'KHONG HOP LE'} {b}")
    return 1 if sai else 0


if __name__ == "__main__":
    sys.exit(main())

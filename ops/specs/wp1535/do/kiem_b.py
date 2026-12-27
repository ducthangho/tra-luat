#!/usr/bin/env python3
"""wp1535: base B có hợp lệ không. Dùng: python3 -B kiem_b.py <kho> <mốc 40 hex> <B 40 hex>
rc 0 hợp lệ · 1 đã đo và nội dung B sai khác (in từng lý do) · 2 không đo được (thiếu công cụ, thiếu commit, quá hạn, lỗi đọc ghi).
Chỉ đọc kho; dựng cây của B bằng một bản clone ở thư mục tạm."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

GIU = ("ops/ci_duong_nhanh.py", "ops/kiem_ho_so_land.py", "ops/kiem_ho_so_land_test.py")
HAI = {"ops/land/pr1510-r1509-acl-codex-land-evidence.yaml": "6d7a210cc10aa49714c0098eb0e11b5931fbf8da785d0f183dd16038739dd0fb",
       "ops/land/pr1614-wp1604-land-evidence.yaml": "651833230cf3186967d7cc5369f356fdaed3c60663154cd4e7a339ad86630d9b"}
# Ca có sẵn, chạy thật trên B: y08 = bước kiem-re của gate-ops chạy đúng điều kiện và không nuốt lỗi; y10 = không job nào nuốt lỗi
# ngoài danh sách; ba ca t là ca mà packet nối thêm vào. Ca không còn đăng ký thì `--mot-ca` ra "khong co ca".
CA = ("y08_buoc_kiem_re_o_gate_ops", "y10_khong_continue_on_error_ngoai_danh_sach_cho_phep", "t55_kiem_re_chay_validator_land_toan_cay",
      "t58_bang_uy_nhiem_phu_dung_buoc_bi_bo", "t142_kiem_re_tu_choi_goc_khong_phai_cha_mot")
DANG_KY = ("import runpy; m = runpy.run_path('.claude/dev/ci_dang_ky_test.py'); k = 'ops/kiem_ho_so_land_test.py'; "
           "print('DANG_KY', k in m['MOI'] and k not in m['CACH_LY'] and k not in m['NHE'])")
BUOC_REG = ("python .claude/dev/ci_dang_ky_test.py --chay", "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", None)


class KhongDo(Exception):
    pass


def chay(argv, cwd=None):
    r = subprocess.run(argv, cwd=cwd, capture_output=True, timeout=300)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def git(*a, cwd=None):
    rc, ra, loi = chay(["git", *a], cwd)
    if rc:
        raise KhongDo(f"git {a[0]} rc={rc}: {loi.strip()[-160:]}")
    return ra


def do(kho, moc, b, t):
    sai = []
    for x in (moc, b):
        git("-C", kho, "cat-file", "-e", x + "^{commit}")
    if doi := git("-C", kho, "diff", "--name-only", moc, b, "--", *GIU).split():
        sai.append(f"tệp phải giữ nguyên đã đổi: {doi}")
    git("clone", "-q", "--no-checkout", "--no-tags", kho, t)
    git("fetch", "-q", kho, b, cwd=t)
    git("checkout", "-q", "--detach", b, cwd=t)
    rc, ra, loi = chay([sys.executable, "-B", "ops/kiem_ho_so_land.py", "--root", ".", "--json"], t)
    try:
        tep = json.loads(ra)["tep"]
    except (ValueError, KeyError, TypeError) as e:
        raise KhongDo(f"kiem_ho_so_land rc={rc} không ra JSON: {loi.strip()[-160:]}") from e
    nhom = {}
    for x in tep:
        nhom.setdefault(x["trang_thai"], {})[x["duong_dan"]] = x["ly_do"]
    if set(nhom.get("TRUOT", {})) != set(HAI) or not all("ở authorization_url (" in v for v in nhom["TRUOT"].values()):
        sai.append(f"tập TRUOT lệch: {nhom.get('TRUOT')}")
    if nhom.get("LOI") or nhom.get("MIEN_TRU") or not nhom.get("DAT"):
        sai.append(f"số theo trạng thái lệch: { {k: len(v) for k, v in nhom.items()} }")
    for p, h in HAI.items():
        q = pathlib.Path(t, p)
        if not q.is_file() or hashlib.sha256(q.read_bytes()).hexdigest() != h:
            sai.append(f"băm {p} khác bản ở đặc tả")
    rc, ra, loi = chay([sys.executable, "-B", "-c", DANG_KY], t)
    if "DANG_KY True" not in ra:
        if "DANG_KY False" not in ra:
            raise KhongDo(f"đọc đăng ký rc={rc}: {loi.strip()[-160:]}")
        sai.append("bộ test L-6 không còn đăng ký chạy thường")
    import yaml
    wf = pathlib.Path(t, ".github/workflows/ci.yml").read_text(encoding="utf-8")
    try:
        buoc = [x for x in yaml.safe_load(wf)["jobs"]["gate-registry"]["steps"] if "ci_dang_ky_test.py" in str(x.get("run"))]
    except (yaml.YAMLError, KeyError, TypeError, AttributeError) as e:
        buoc = [{"run": f"không đọc được: {type(e).__name__}"}]
    if [(str(x.get("run")).strip(), x.get("if"), x.get("continue-on-error")) for x in buoc] != [BUOC_REG]:
        sai.append(f"bước test registry của gate-registry lệch: {buoc}")
    for c in CA:
        rc, ra, loi = chay([sys.executable, "-B", "ops/ci_duong_nhanh_test.py", "--mot-ca", c], t)
        if rc == 0:
            continue
        if "KHONG DO DUOC" in ra or not (f"DO:{c}:" in ra or "khong co ca" in ra + loi):
            raise KhongDo(f"ca {c} rc={rc}: {(ra + loi).strip()[-160:]}")
        sai.append(f"ca {c}: {(ra + loi).strip()[:200]}")
    nguon = pathlib.Path(t, "ops/ci_duong_nhanh_test.py").read_text(encoding="utf-8")
    if "t1535" in nguon or '"DO7"' in nguon:
        sai.append("tên t1535 hoặc DO7 đã có người dùng")
    return sai


def main():
    if len(sys.argv) != 4 or not all(re.fullmatch(r"[0-9a-f]{40}", x) for x in sys.argv[2:]):
        print("KHÔNG ĐO ĐƯỢC: cần <kho> <mốc 40 hex> <B 40 hex>")
        return 2
    kho, moc, b = str(pathlib.Path(sys.argv[1]).resolve()), *sys.argv[2:]
    try:
        import yaml  # noqa: F401  công cụ L-6 và các ca đều cần; thiếu là lỗi máy đo, không phải lỗi của B
        with tempfile.TemporaryDirectory(prefix="wp1535-b-") as tam:
            sai = do(kho, moc, b, str(pathlib.Path(tam, "b")))
    except (KhongDo, ImportError, OSError, subprocess.SubprocessError) as e:
        print(f"KHÔNG ĐO ĐƯỢC: {type(e).__name__}: {e}")
        return 2
    for x in sai:
        print("SAI:", x)
    print(f"BASE: {'KHÔNG HỢP LỆ' if sai else 'HỢP LỆ'} {b}")
    return 1 if sai else 0


if __name__ == "__main__":
    sys.exit(main())

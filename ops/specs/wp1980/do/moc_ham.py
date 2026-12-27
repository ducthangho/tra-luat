"""Kiểm điều kiện mốc của wp1980 r2: B còn dùng được với đặc tả này không. Chỉ đọc kho.

Dùng: python3 -B moc_ham.py <kho git> <OID mốc> <OID B>   (đúng ba đối số; mỗi OID đủ 40 ký tự hex thường và là một COMMIT)
rc 0 = ĐẠT: hai tệp mã cùng blob ở hai commit, và mọi hàm test mà bảng A7 phải sửa có đúng một định nghĩa ở mức module, cùng byte ở cả
hai (kể cả dòng trang trí `@ca`). rc 1 = LỆCH: phát hành revision mới. rc 2 = KHÔNG ĐO ĐƯỢC, xét trước mọi phép đọc
tệp: thiếu hay thừa đối số, OID rỗng, viết tắt, là tên ref, là tree, blob hay tag, hoặc không có trong kho; và: git lỗi, tệp không phân tích được, hay một
tên trong bảng không có đúng một hàm ở mốc.
"""
import ast
import re
import subprocess
import sys

MA = ("ops/ci_duong_nhanh.py", "ops/kiem_lease_pr.py")
HAM = {
    "ops/ci_duong_nhanh_test.py": (
        "chay_gia", "t05_thieu_hoac_hong_sha_day_du", "t12_doi_ten_ra_khoi_vung_ma_day_du", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc",
        "t56_dau_do_bi_bat_tren_duong_nhanh", "t110_dong_bong_khong_bao_gio_vao_output", "t112_bong_cong_cu_ca_doi_khang_tren_kho_that",
        "t114_bong_phan_loai_ngu_canh_moi", "t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that",
        "t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat", "t118_bong_phan_loai_loi_doc_ngu_canh_moi_la_khong_do_duoc"),
    "ops/kiem_lease_pr_test.py": ("ca_sha_hong_thi_do", "diff_gia"),
}


def kiem_commit(kho, oid):
    """Không kiểm thì `cat-file blob :tep` (OID rỗng) đọc INDEX, và tree cũng cho ra blob: rc 0 mà chưa hề nhận được commit nào."""
    if not re.fullmatch(r"[0-9a-f]{40}", oid):
        raise ValueError(f"{oid!r} khong phai OID 40 ky tu hex")
    kieu = subprocess.run(["git", "-C", kho, "cat-file", "-t", oid], capture_output=True, check=True).stdout.strip()
    if kieu != b"commit":
        raise ValueError(f"{oid} la {kieu.decode('ascii', 'replace')}, khong phai commit")


def doc(kho, ref, tep):
    return subprocess.run(["git", "-C", kho, "cat-file", "blob", f"{ref}:{tep}"], capture_output=True, check=True).stdout


def ham(byte):
    """ten -> danh sach doan byte (tu dong trang tri dau tien toi het than) cua moi ham muc module."""
    dong, ra = byte.splitlines(keepends=True), {}
    for n in ast.parse(byte).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            dau = min([n.lineno] + [d.lineno for d in n.decorator_list])
            ra.setdefault(n.name, []).append(b"".join(dong[dau - 1:n.end_lineno]))
    return ra


def main(kho, moc, b):
    kiem_commit(kho, moc)
    kiem_commit(kho, b)
    lech = [t for t in MA if doc(kho, moc, t) != doc(kho, b, t)]
    so = 0
    for tep, ten in HAM.items():
        cu, moi = ham(doc(kho, moc, tep)), ham(doc(kho, b, tep))
        for t in ten:
            if len(cu.get(t, ())) != 1:
                raise ValueError(f"{tep}: `{t}` khong co dung mot ham o moc")
            so += 1
            if moi.get(t) != cu[t]:
                lech.append(f"{tep}::{t}")
    for x in lech:
        print("LECH", x)
    print(f"MOC: {len(MA)} tep ma, {so} ham test, {len(lech)} lech - {'LECH' if lech else 'DAT'}")
    return 1 if lech else 0


if __name__ == "__main__":
    try:
        sys.exit(main(*sys.argv[1:]))
    except (OSError, SyntaxError, ValueError, TypeError, subprocess.CalledProcessError) as e:
        print(f"KHONG DO DUOC: {type(e).__name__}: {e}")
        sys.exit(2)

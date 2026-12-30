"""Phép đo tập trung của wp2180. Dùng: python do.py <gốc cây>. Không có lựa chọn nào khác.

Đo đúng một nội dung: cây phải sạch so với commit của nó, hai tệp kiểm thử phải có blob ghi dưới đây, và mã được dịch mới từ nguồn, không đọc
`.pyc` có sẵn. Ca và đột biến gọi bằng tên đầy đủ. rc 0: mọi ca đạt, không ca nào bị bỏ qua, mỗi đột biến có đúng một dòng `ok`. rc 1: có đỏ hay
bỏ qua. rc 2: không đo được, gồm cây bẩn, lệch blob và thiếu tên. Chỉ đọc cây được đo; không phải mã sản phẩm, không vào write set."""
import contextlib
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOB = {
    "packet_loop_test.py": "d9ed3858083ff88e750d52f8206b54fe7f3d5de2",
    "packet_loop_test_manh.py": "07103ca81c1d6ad09e8393197af92ca0cf5063c3",
}
CA_MOI = "trung2180_chay_suite trung2180_ca_dang_ky".split()
# Mọi ca có sẵn gọi `chay_suite` từ bên trong, trừ các họ dựng cả harness (wp1174_, wp1303_, wp1315_: CI của PR chạy).
CA_CU = """
    windows_only_skip_khoa dot_bien_test_khai_bao_chay_va_giet_dung_ca kg_t_ho_sap kg_m6_tin_dung_giet cong_d2b_tu_kiem_phan_hang r1187_crash_credit
    r1187_failure_target_spec_TypeError r1187_failure_target_spec_KeyError r1187_failure_target_spec_AttributeError
    r1187_failure_target_spec_SystemExit r1187_failure_target_spec_UnicodeDecodeError r1187_failure_target_spec_TimeoutExpired
    r1187_failure_target_human_TypeError r1187_failure_target_human_KeyError r1187_failure_target_human_AttributeError
    r1187_failure_target_human_SystemExit r1187_failure_target_human_UnicodeDecodeError r1187_failure_target_human_TimeoutExpired
    r1187_failure_change_spec_TypeError r1187_failure_change_spec_KeyError r1187_failure_change_spec_AttributeError
    r1187_failure_change_spec_SystemExit r1187_failure_change_spec_UnicodeDecodeError r1187_failure_change_spec_TimeoutExpired
    r1187_failure_change_human_TypeError r1187_failure_change_human_KeyError r1187_failure_change_human_AttributeError
    r1187_failure_change_human_SystemExit r1187_failure_change_human_UnicodeDecodeError r1187_failure_change_human_TimeoutExpired
    r1187_failure_import_spec_TypeError r1187_failure_import_spec_KeyError r1187_failure_import_spec_AttributeError
    r1187_failure_import_spec_SystemExit r1187_failure_import_spec_UnicodeDecodeError r1187_failure_import_spec_TimeoutExpired
    r1187_failure_import_human_TypeError r1187_failure_import_human_KeyError r1187_failure_import_human_AttributeError
    r1187_failure_import_human_SystemExit r1187_failure_import_human_UnicodeDecodeError r1187_failure_import_human_TimeoutExpired
    r1187_failure_positive_spec r1187_failure_positive_human r1187_failure_oldguard r1187_docs_import_AssertionError r1187_docs_import_RuntimeError
    r1187_docs_import_TimeoutExpired r1187_docs_setup_AssertionError r1187_docs_setup_RuntimeError r1187_docs_setup_TimeoutExpired
    r1187_docs_dispatch_AssertionError r1187_docs_dispatch_RuntimeError r1187_docs_dispatch_TimeoutExpired r1187_transition_import_AssertionError
    r1187_transition_import_RuntimeError r1187_transition_import_TimeoutExpired r1187_transition_setup_AssertionError
    r1187_transition_setup_RuntimeError r1187_transition_setup_TimeoutExpired r1187_transition_dispatch_AssertionError
    r1187_transition_dispatch_RuntimeError r1187_transition_dispatch_TimeoutExpired r1187_docs_actual_cli_crash r1187_overflow_crash_credit
    cong_b4_gt6_sap cong_b4_gt6_dung cong_b4_gt6_han cong_b4_gt6_ca_khac sr1985_cham_ha_tang ds1899_tu_kiem
""".split()
DOT_BIEN_MOI = """
    t2180_khong_kiem t2180_chi_khi_chay_het t2180_chi_khi_co_loc t2180_bo_mot_ho t2180_sau_chot_windows t2180_truoc_bo_loc t2180_la_giet
    t2180_sai_kieu t2180_chi_nhom_dau t2180_dung_hai t2180_gop_ban_giong
""".split()
# Mọi đột biến có sẵn sửa thân `chay_suite`.
DOT_BIEN_CU = """
    t822_m6_boqua_rua_sap m1174_credit_wrapped_crash t2114_nhan_assert t2114_nhan_lop_con t2114_bo_chuoi t2114_bo_nhanh t2114_bo_boqua t2114_bo_dau
    t2114_dau_chi_khi_do t2114_dau_khong_xoa t2114_khong_tra_lai t2114_canh_moi_ho
""".split()
# Bộ chia mảnh chỉ đếm lượt của đột biến sản phẩm, nên nhóm toàn đột biến nhắm tệp kiểm thử cần kèm một đột biến sản phẩm có sẵn.
KEM = ["bien_nhan_root_xuong_dong_tach_tu_trai"]


class Hai(io.StringIO):
    def write(self, s):
        sys.__stdout__.write(s)
        return super().write(s)


def khong_do(vi_sao):
    print(f"KHÔNG ĐO ĐƯỢC: {vi_sao}")
    raise SystemExit(2)


def main(goc):
    thu_muc = Path(goc) / ".claude/dev"
    try:
        blob = {t: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for t in BLOB for b in [(thu_muc / t).read_bytes()]}
    except OSError as ex:
        khong_do(repr(ex))
    if blob != BLOB:
        khong_do(f"blob lệch bản đã ghim: {blob}")
    git = [subprocess.run(["git", "-C", goc, *a], capture_output=True, text=True) for a in (
        ("rev-parse", "HEAD", "HEAD^{tree}"), ("status", "--porcelain", "--untracked-files=all"))]
    if any(k.returncode for k in git) or git[1].stdout:
        khong_do(f"cây không sạch hay không phải kho git: {git[1].stdout[:300]}{git[1].stderr[:300]}")
    print("ĐO trên commit, tree:", *git[0].stdout.split())
    os.environ["PYTHONPYCACHEPREFIX"] = sys.pycache_prefix = tempfile.mkdtemp(prefix="wp2180-pyc-")   # thư mục mới, trống
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(thu_muc))
    import packet_loop_test_manh as M
    T = M.nap()
    ca, db = CA_MOI + CA_CU, DOT_BIEN_MOI + DOT_BIEN_CU + KEM
    thieu = (set(ca) - set(M.ca_dang_ky(T))) | (set(db) - set(T.MUTANTS))
    if thieu or len(set(ca)) != len(ca) or len(set(db)) != len(db):
        khong_do(f"tên không có trên nền này, hoặc ghi lặp: {sorted(thieu)}")
    with contextlib.redirect_stdout(Hai()) as ra:
        rc = M.chay(T, ca, lambda _: set(db))[0]
    van = ra.getvalue()
    hong = sorted(t for t in db if van.count(f"\n  ok  {t} → ") != 1)
    nen = re.findall(r"^nền: (\d+)/(\d+) đạt · BỎ QUA: (\d+)$", van, re.M)
    print(f"ĐO: {len(ca)} ca, nền {nen} · {len(db) - len(hong)}/{len(db)} đột biến ok, không ok: {hong} · rc bộ chia mảnh {rc}")
    if len(nen) != 1:
        khong_do("không có đúng một dòng tổng của lượt nền")
    return 0 if nen == [(str(len(ca)), str(len(ca)), "0")] and not hong and rc == 0 else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        khong_do("cần đúng một đối số là gốc cây")
    sys.exit(main(sys.argv[1]))

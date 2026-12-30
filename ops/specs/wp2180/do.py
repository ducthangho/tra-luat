"""Phép đo tập trung của wp2180. Dùng: python do.py <gốc kho git>. Không có lựa chọn nào khác.

Đo COMMIT, không đo thư mục: lấy HEAD của kho ấy ra một bản sao mới tạo cạnh nó rồi chạy từ bản sao, nên tệp chưa commit, tệp bị ignore và `.pyc`
có sẵn không lọt vào. Hai tệp kiểm thử của commit phải có blob ghi dưới đây. Ca và đột biến gọi bằng tên đầy đủ. rc 0: mọi ca đạt, không ca nào bị
bỏ qua, mỗi đột biến có đúng một dòng `ok`. rc 1: có đỏ hay bỏ qua. rc 2: không đo được, gồm lệch blob, thiếu tên và Python chạy với -O.
Không phải mã sản phẩm, không vào write set."""
import contextlib
import hashlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BLOB = {
    "packet_loop_test.py": "f352b1dc75f1f6c9234a81a9c9256b6dd8f60650",
    "packet_loop_test_manh.py": "07103ca81c1d6ad09e8393197af92ca0cf5063c3",
}
CA_MOI = "trung2180_chay_suite trung2180_ca_dang_ky".split()
# Mọi ca có sẵn gọi `chay_suite` từ bên trong, trừ `wp1174_gate_required_skip`: ca ấy dựng cả harness, CI của PR chạy.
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
# Mọi ca có sẵn đọc sổ ca hay bảng đột biến, vì bản vá thêm dòng vào cả hai; trừ họ wp1174_ và wp1303_ (CI của PR hay lượt đêm chạy).
CA_SO = """
    moc_dot_bien_phai_khop_DUNG_MOT_CHO phan_loai_dot_bien_san_pham_neo_trung_test_van_DO dot_bien_test_neo_chet_van_DO kg_t6_ban_sua kg_t_ma_tran
    kg_m5_kiem_ke r1619_go_chot_kieu_khong_sap
""".split()
DOT_BIEN_MOI = """
    t2180_khong_kiem t2180_chi_khi_chay_het t2180_chi_khi_co_loc t2180_bo_mot_ho t2180_sau_chot_windows t2180_truoc_bo_loc t2180_la_giet
    t2180_sai_kieu t2180_chi_nhom_dau t2180_dung_hai t2180_gop_ban_giong
    t2180_chi_luot_nen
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


def git(cay, *doi):
    k = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-C", str(cay), *doi], capture_output=True, text=True)
    return k.stdout.strip() if k.returncode == 0 else khong_do(f"git {doi[0]}: {k.stderr.strip()[:300]}")


def main(goc):
    if sys.flags.optimize:
        khong_do("Python chạy với -O: `assert` bị gỡ, ca chạy mà không đo")
    goc = Path(goc).resolve()
    if Path(git(goc, "rev-parse", "--show-toplevel")).resolve() != goc:
        khong_do("đối số không phải gốc của một kho git")
    commit, tree = git(goc, "rev-parse", "HEAD", "HEAD^{tree}").split()
    with tempfile.TemporaryDirectory(prefix="wp2180-ban-sao-", dir=goc.parent, ignore_cleanup_errors=True) as sao:
        git(goc, "clone", "-q", "--shared", "--no-checkout", str(goc), sao)
        git(sao, "checkout", "-q", "--detach", commit)
        print(f"ĐO commit {commit} tree {tree}")
        return do(Path(sao) / ".claude/dev")


def do(thu_muc):
    blob = {t: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() for t in BLOB for b in [(thu_muc / t).read_bytes()]}
    if blob != BLOB:
        khong_do(f"blob lệch bản đã ghim: {blob}")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(thu_muc))
    import packet_loop_test_manh as M
    T = M.nap()
    ca, db = CA_MOI + CA_CU + CA_SO, DOT_BIEN_MOI + DOT_BIEN_CU + KEM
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
        khong_do("cần đúng một đối số là gốc kho git")
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as ex:   # lỗi giàn, không phải kết quả đo
        khong_do(repr(ex))

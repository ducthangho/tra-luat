"""Phép đo tập trung của wp2180. Dùng: python do.py <gốc cây>. Không có lựa chọn nào khác; nhóm đo ghim ở ba hằng dưới đây.

rc 0: đúng số ca và đột biến đã ghim, mọi ca đạt, mỗi đột biến có đúng một dòng `ok`, không thứ gì bị bỏ qua. rc 1: có đỏ hay bỏ qua.
rc 2: không đo được, gồm nhóm lệch số đã ghim. Chỉ đọc cây được đo; không phải mã sản phẩm, không vào write set."""
import contextlib
import io
import re
import sys

# Hai ca mới; rồi mọi ca chạy `chay_suite` lồng bên trong, trừ các họ dựng cả harness (wp1174_, wp1303_, wp1315_: CI của PR chạy).
CA = {"trung2180_": 2, "windows_only_skip_khoa": 1, "dot_bien_test_khai_bao_chay_va_giet_dung_ca": 1, "kg_t_ho_sap": 1, "kg_m6_tin_dung_giet": 1,
      "cong_c_k4v_doc_mot_lan": 1, "cong_d2b_tu_kiem_phan_hang": 1, "cong_b4_gt6_": 4, "sr1985_cham_ha_tang": 1, "ds1899_tu_kiem": 1,
      "r1187_crash_credit": 1, "r1187_failure_": 39, "r1187_docs_import_": 3, "r1187_docs_setup_": 3, "r1187_docs_dispatch_": 3, "r1187_docs_actual_cli_crash": 1,
      "r1187_transition_import_": 3, "r1187_transition_setup_": 3, "r1187_transition_dispatch_": 3, "r1187_overflow_crash_credit": 1}
# Bảy đột biến mới; rồi mọi đột biến có sẵn sửa thân `chay_suite`.
DOT_BIEN = {"t2180_": 7, **dict.fromkeys(("t822_m6_boqua_rua_sap", "m1174_credit_wrapped_crash", *("t2114_" + t for t in (
    "nhan_assert", "nhan_lop_con", "bo_chuoi", "bo_nhanh", "bo_boqua", "dau_chi_khi_do", "dau_khong_xoa", "khong_tra_lai", "canh_moi_ho"))), 1), "t2114_bo_dau": 2}
# Bộ chia mảnh chỉ đếm lượt của đột biến sản phẩm, nên nhóm toàn đột biến nhắm tệp kiểm thử cần kèm một đột biến sản phẩm có sẵn.
KEM = "bien_nhan_root_xuong_dong_tach_tu_trai"


class Hai(io.StringIO):
    def write(self, s):
        sys.__stdout__.write(s)
        return super().write(s)


def khong_do(vi_sao):
    print(f"KHÔNG ĐO ĐƯỢC: {vi_sao}")
    raise SystemExit(2)


def chon(nhom, ten):
    lech = {m: sum(t.startswith(m) for t in ten) for m, n in nhom.items() if sum(t.startswith(m) for t in ten) != n}
    return khong_do(f"số tên khớp lệch số đã ghim: {lech}") if lech else [t for t in ten if t.startswith(tuple(nhom))]


def main(goc):
    sys.dont_write_bytecode = True
    sys.path.insert(0, goc + "/.claude/dev")
    try:
        import packet_loop_test_manh as M
        T = M.nap()
        ten = M.ca_dang_ky(T)
    except Exception as ex:
        khong_do(f"không nạp được bộ ca ở {goc}: {ex!r}")
    ca, db = chon(CA, ten), {*chon(DOT_BIEN, list(T.MUTANTS)), KEM}
    with contextlib.redirect_stdout(Hai()) as ra:
        rc = M.chay(T, ca, lambda _: db)[0]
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

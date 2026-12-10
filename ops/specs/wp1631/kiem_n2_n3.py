#!/usr/bin/env python3
"""Phép đo N2, N3 (phần cấu trúc) và N8 của đặc tả wp1631 r5, viết thành mã thay cho văn xuôi.

Dùng: kiem_n2_n3.py --kho <clone có object của nền và H> --nen <commit nền> --h <commit ứng viên H> --tam <thư mục CHƯA tồn tại>
Đọc hai tệp bằng `git show`, bung `.claude/dev` của H vào `--tam` bằng `git archive`, nạp `packet_loop_test.py` của H (không ghi
`.pyc`) rồi kiểm:
  N8  `git diff --numstat <nền> <H>` liệt kê đúng `.claude/dev/packet_loop.py` và `.claude/dev/packet_loop_test.py`, tổng dòng thêm ≤ 450.
  N2a tệp test của H = tệp test của nền, với dòng phân hạng chặt của mục 8.3 đổi đúng một lần, cộng MỘT khối liền chèn ngay trước
      dòng `if __name__ == "__main__":` (mọi byte trước và sau khối bằng nền); `git diff --numstat` của tệp test có đúng 1 dòng xoá.
  N2b khối mới không đọc `sys.modules[__name__]`: `_legacy_main()` nạp tệp test đã đột biến bằng `module_from_spec` mà không ghi
      vào `sys.modules`, nên tra ấy làm vòng đột biến thật sập `KeyError`.
  N2c 37 mục cuối của `CASES` là `cong_so_g01` … `cong_so_g36` rồi `cong_so_tu_kiem_phan_hang`, đúng thứ tự `TINH_HUONG` của
      `ma_tran_cong.py`; không ca nào khác mang tiền tố `cong_so_`.
  N3a tập khoá `so_chot_*` của `MUTANTS` đúng bằng `so_chot_s01` … `so_chot_s<NN>` cộng `so_chot_bo_tien_to`; mỗi `so_chot_sNN` mang ĐÚNG
      cặp (tìm, thay) của mục `SNN` trong `DOT_BIEN` và danh sách ca đích là cột đích của nó đổi `GNN` thành `cong_so_gNN`.
  N3b `so_chot_bo_tien_to` thuộc `MUTANTS_NHAM_TEST`, ca đích đúng `["cong_so_tu_kiem_phan_hang"]`, và áp nó (`replace(…, 1)`, như
      bộ chạy đột biến) lên tệp test của H ra ĐÚNG tệp test của nền cộng khối mới, tức chỉ dòng phân hạng được trả lại.
  N3c mọi mỏ neo `so_chot_*` khớp đúng MỘT chỗ, đo bằng chính `_moc_khop_sai` của tệp test (vị từ của ca
      `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO`).
Vòng đột biến thật (dòng `  ok  <tên> …` và `TỔNG:`) KHÔNG đo ở đây; N3 vẫn đòi nó.
Thoát: 0 khi mọi vế đạt; 1 khi một vế sai (mỗi vế sai một dòng `SAI:`); 2 khi không dựng được.
"""
import argparse
import importlib.util
import io
import subprocess
import sys
import tarfile
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
PT = ".claude/dev/packet_loop_test.py"
PL = ".claude/dev/packet_loop.py"
CU = 'if ten.startswith(("cong_b4_", "cong_d2b_")):'
MOI = 'if ten.startswith(("cong_b4_", "cong_d2b_", "cong_so_")):'
MAIN = '\nif __name__ == "__main__":\n'


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--h", "--tam"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    tam = Path(a.tam)
    if tam.exists():
        print(f"{tam} đã tồn tại", file=sys.stderr)
        return 2
    git = lambda *x: subprocess.run(["git", "-C", a.kho, *x], capture_output=True, check=True).stdout  # noqa: E731
    try:
        nen, h = git("show", f"{a.nen}:{PT}").decode("utf-8"), git("show", f"{a.h}:{PT}").decode("utf-8")
        numstat = [d.split("\t") for d in git("diff", "--numstat", a.nen, a.h).decode().splitlines()]
        tam.mkdir(parents=True)
        tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", a.h, "--", ".claude/dev"))).extractall(tam, filter="data")
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError) as ex:
        print(f"không dựng được: {ex}", file=sys.stderr)
        return 2
    sai, dat = [], []

    def ve(ten, ok, chi_tiet):
        (dat if ok else sai).append(f"{ten}: {chi_tiet}")

    tong_them = sum(int(d[0]) for d in numstat if d[0].isdigit())
    ve("N8", sorted(d[2] for d in numstat) == sorted([PL, PT]) and tong_them <= 450, f"tệp {[d[2] for d in numstat]}, dòng thêm {tong_them}")
    xoa_test = [d[1] for d in numstat if d[2] == PT]
    ve("N2a xoá", xoa_test == ["1"], f"dòng xoá của tệp test {xoa_test}")
    if nen.count(CU) != 1 or nen.count(MAIN) != 1:
        print("nền không có đúng một dòng phân hạng chặt và một dòng `if __name__`", file=sys.stderr)
        return 2
    nen2 = nen.replace(CU, MOI)
    i = nen2.index(MAIN) + 1
    truoc, sau = nen2[:i], nen2[i:]
    khoi = h[len(truoc):len(h) - len(sau)] if h.startswith(truoc) and h.endswith(sau) and len(h) > len(truoc) + len(sau) else None
    ve("N2a khối", khoi is not None and khoi.endswith("\n"),
       "H = nền (dòng 8.3 đã đổi) + một khối liền ngay trước `if __name__`" if khoi is not None else
       f"H không có dạng ấy (đầu khớp: {h.startswith(truoc)}, đuôi khớp: {h.endswith(sau)})")
    ve("N2b", khoi is not None and "sys.modules[__name__]" not in khoi,
       "khối mới không đọc `sys.modules[__name__]`" if khoi is not None else "không đo được vì vế N2a khối sai")

    sys.dont_write_bytecode = True
    warnings.simplefilter("ignore")
    sp = importlib.util.spec_from_file_location("ma_tran_cong", HERE / "ma_tran_cong.py")
    M = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(M)
    sys.path.insert(0, str(tam / ".claude/dev"))
    import packet_loop_test as T  # tệp test của H
    doi = [f"cong_so_{t[0].lower()}" for t in M.TINH_HUONG] + ["cong_so_tu_kiem_phan_hang"]
    ten_ca = [n for n, _ in T.CASES]
    ve("N2c", ten_ca[-len(doi):] == doi and sum(n.startswith("cong_so_") for n in ten_ca) == len(doi),
       f"{len(doi)} mục cuối của CASES đúng thứ tự; ca `cong_so_` trong CASES: {sum(n.startswith('cong_so_') for n in ten_ca)}")
    khoa = {k for k in T.MUTANTS if k.startswith("so_chot_")}
    doi_khoa = {f"so_chot_{d[0].lower()}" for d in M.DOT_BIEN} | {"so_chot_bo_tien_to"}
    ve("N3a tên", khoa == doi_khoa, f"thiếu {sorted(doi_khoa - khoa)}, thừa {sorted(khoa - doi_khoa)}")
    for ma, _, f, dich in M.DOT_BIEN:
        m = T.MUTANTS.get(f"so_chot_{ma.lower()}")
        ve(f"N3a {ma}", m is not None and tuple(m[:2]) == tuple(f.cap) and list(m[2]) == [f"cong_so_{g.lower()}" for g in dich],
           "cặp (tìm, thay) và ca đích khớp `DOT_BIEN`" if m is not None else "vắng")
    m = T.MUTANTS.get("so_chot_bo_tien_to")
    ve("N3b", m is not None and "so_chot_bo_tien_to" in T.MUTANTS_NHAM_TEST and list(m[2]) == ["cong_so_tu_kiem_phan_hang"]
       and khoi is not None and h.replace(m[0], m[1], 1) == nen[:nen.index(MAIN) + 1] + khoi + nen[nen.index(MAIN) + 1:],
       "nhắm tệp test, ca đích đúng, áp xong ra đúng tệp test của nền cộng khối mới")
    xau = T._moc_khop_sai({k: T.MUTANTS[k] for k in khoa}, T.MUTANTS_NHAM_TEST, (tam / PL).read_text(encoding="utf-8"), h)
    ve("N3c", not xau, "; ".join(xau) or f"{len(khoa)} mỏ neo, mỗi mỏ neo khớp đúng một chỗ")
    for x in dat:
        print(f"ĐẠT: {x}")
    for x in sai:
        print(f"SAI: {x}")
    print(f"TỔNG kiem_n2_n3: {len(dat)}/{len(dat) + len(sai)} vế đạt")
    return 0 if not sai else 1


if __name__ == "__main__":
    sys.exit(main())

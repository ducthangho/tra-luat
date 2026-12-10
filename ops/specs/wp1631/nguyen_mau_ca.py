#!/usr/bin/env python3
"""Nguyên mẫu các ca MỚI của wp1631 r5 (M2 của đặc tả) trong đúng bộ chạy của `packet_loop_test.py`, để đo cách PHÂN HẠNG lần giết.

Dùng: nguyen_mau_ca.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại>
Dựng clone của nền, áp `ban_ke.patch`, nạp `packet_loop_test.py` của nền, rồi:
  1. thêm tiền tố `cong_so_` vào bộ phân hạng chặt của `chay_suite` (đúng một dòng, như M2 đòi);
  2. đăng ký mỗi tình huống của `ma_tran_cong.py` thành một ca `cong_so_gNN`: ca dựng bản bị làm hỏng (nếu có) dưới thư mục riêng
     của lượt ca, rồi chấm bằng đúng hàm `cham` của `ma_tran_cong.py`. Kết cục SẬP ⇒ ném `CliSapDo`; lệch hợp đồng ⇒ ném
     `ChotB4(<tên ca>, …)`;
  3. đăng ký ca `cong_so_tu_kiem_phan_hang`: năm biến thể của mã cổng, mỗi biến thể chạy một ca, phải được phân hạng đúng
     (trên `cong_so_g01`: sập ⇒ TIN_DUNG_GIA; fixture lỗi ⇒ TIN_DUNG_GIA; S09 ⇒ GIET; `SystemExit(1)` im lặng ⇒ TIN_DUNG_GIA;
     trên `cong_so_g32`, loại `trong`: `RuntimeError` trong `_SoChot.dong` ⇒ TIN_DUNG_GIA);
  4. chạy mọi ca mới trên bản đã áp (phải đạt), rồi chạy từng đột biến S01–S50 với các ca đích của nó và phân hạng bằng
     `_phan_loai_giet` (mọi cặp phải là GIET);
  5. chạy các ca loại `trong` trên đúng `packet_loop.py` của cây kho với ghi bytecode BẬT: ảnh chụp `_snapshot1174` của cây kho
     trước và sau phải bằng nhau (không `.pyc` nào sinh trong cây);
  6. đối chứng: nạp lại `chay_suite` nguyên văn (không có `cong_so_`) và chạy ca tự kiểm — nó phải ĐỎ. Bước này đo bộ phân hạng,
     KHÔNG đo đường nạp tệp test đã đột biến của `_legacy_main()` (không qua `sys.modules`); đường ấy do N3 và `kiem_n2_n3.py` đo.
Thoát: 0 khi mọi ca mới đạt và mọi cặp là GIET; 1 khi không; 2 khi không dựng được.
"""
import argparse
import importlib.util
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
DONG_PHAN_HANG = 'if ten.startswith(("cong_b4_", "cong_d2b_")):'


def nap(ten, p):
    sp = importlib.util.spec_from_file_location(ten, p)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--tam"):
        ap.add_argument(x, required=True)
    a = ap.parse_args()
    tam = Path(a.tam)
    if tam.exists():
        print(f"{tam} đã tồn tại", file=sys.stderr)
        return 2
    kho = tam / "kho"
    for lenh in (["git", "clone", "-q", "--shared", a.kho, str(kho)], ["git", "-C", str(kho), "-c", "advice.detachedHead=false", "checkout", "-q", "--detach", a.nen],
                 ["git", "-C", str(kho), "config", "core.abbrev", "7"], ["git", "-C", str(kho), "apply", str(HERE / "ban_ke.patch")]):
        r = subprocess.run(lenh, capture_output=True)
        if r.returncode:
            print(f"không dựng được ({' '.join(lenh[:4])} …): {r.stderr.decode('utf-8', 'replace')}", file=sys.stderr)
            return 2
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(kho / ".claude/dev"))
    warnings.simplefilter("ignore")
    import packet_loop_test as T
    M = nap("ma_tran_cong", HERE / "ma_tran_cong.py")
    van = (kho / ".claude/dev/packet_loop_test.py").read_text(encoding="utf-8")
    if van.count(DONG_PHAN_HANG) != 1:
        print("không thấy đúng một dòng phân hạng chặt", file=sys.stderr)
        return 2
    i, j = van.index("def chay_suite("), van.index("\n# --- #1106", van.index("def chay_suite("))
    exec(van[i:j].replace(DONG_PHAN_HANG, 'if ten.startswith(("cong_b4_", "cong_d2b_", "cong_so_")):'), vars(T))

    def ban_canh(c, ten, src):
        d = c.tmp / f"kich-{ten}"  # dưới thư mục riêng của lượt ca: không hai bản nào dùng chung đường dẫn (bài học `.pyc` cùng giây)
        d.mkdir(parents=True)
        (d / "packet_loop.py").write_text(src, encoding="utf-8", newline="\n")
        shutil.copyfile(c.script.parent / "launcher.py", d / "launcher.py")
        return d / "packet_loop.py"

    def ca_cua(th):
        ten = f"cong_so_{th[0].lower()}"

        def ca(c):
            # loại `trong` nạp mã vào tiến trình: LUÔN nạp bản sao trong `c.tmp`, không bao giờ nạp tệp trong cây kho (`.pyc`, snapshot wp1174)
            s = c.script if th[2] is M.giu and th[3] != "trong" else ban_canh(c, ten, th[2](c.script.read_text(encoding="utf-8")))
            kq, mo_ta = M.cham(T, th, s, c.tmp / ten)
            if kq == "sap":
                raise T.CliSapDo(f"{ten} SẬP: {mo_ta}")
            if kq != "dat":
                raise T.ChotB4(ten, mo_ta)
        return ten, ca

    moi = [ca_cua(th) for th in M.TINH_HUONG]
    s09 = next(d[2] for d in M.DOT_BIEN if d[0] == "S09")
    dau = "def cmd_kiem_merge(a, state_dir: Path) -> int:\n"
    dau_dong = "    def dong(self) -> None:\n"

    def tu_kiem(c):
        bien = (("sap", M.db(dau, dau + '    raise RuntimeError("tự kiểm")\n'), False, "TIN_DUNG_GIA", "cong_so_g01"),
                ("fixture", M.giu, True, "TIN_DUNG_GIA", "cong_so_g01"),
                ("s09", s09, False, "GIET", "cong_so_g01"),
                ("im_lang", M.db(dau, dau + "    raise SystemExit(1)\n"), False, "TIN_DUNG_GIA", "cong_so_g01"),
                ("sap_trong", M.db(dau_dong, dau_dong + '        raise RuntimeError("tự kiểm")\n'), False, "TIN_DUNG_GIA", "cong_so_g32"))
        for nhan, f, hong, doi, ca_thu in bien:
            s = ban_canh(c, f"tu-kiem-{nhan}", f(c.script.read_text(encoding="utf-8")))
            goc = T._c1106
            if hong:
                T._c1106 = lambda *x, **k: (_ for _ in ()).throw(OSError("dựng fixture hỏng"))
            try:
                kq = T.chay_suite(s, c.tmp / f"tu-kiem-{nhan}-chay", chi_chay={ca_thu})
            finally:
                T._c1106 = goc
            if (duoc := T._phan_loai_giet(kq[ca_thu])) != doi:
                raise T.ChotB4("cong_so_tu_kiem_phan_hang", f"{nhan}: phân hạng {duoc}, đòi {doi}")

    moi.append(("cong_so_tu_kiem_phan_hang", tu_kiem))
    T.CASES.extend(moi)
    goc = (kho / ".claude/dev/packet_loop.py").read_text(encoding="utf-8")
    so = [0]

    def ban(src):
        so[0] += 1
        d = tam / f"b{so[0]:04d}"
        d.mkdir()
        (d / "packet_loop.py").write_text(src, encoding="utf-8", newline="\n")
        shutil.copyfile(kho / ".claude/dev/launcher.py", d / "launcher.py")
        return d / "packet_loop.py", d / "chay"

    loi = []
    kq = T.chay_suite(*ban(goc), chi_chay={n for n, _ in moi})
    for n, _ in moi:
        print(f"{n}: {'đạt' if kq[n] is None else 'KHÔNG ĐẠT · ' + str(kq[n])[:200]}")
        if kq[n] is not None:
            loi.append(f"{n} không đạt trên bản đã áp")
    dem = {}
    for ma, mo_ta, f, dich in M.DOT_BIEN:
        ten_dich = {f"cong_so_{g.lower()}" for g in dich}
        script, tmp = ban(f(goc))
        kq = T.chay_suite(script, tmp, chi_chay=ten_dich)
        shutil.rmtree(script.parent, ignore_errors=True)  # xoá ngay kẻo đầy đĩa
        hang = {n: T._phan_loai_giet(kq[n]) for n in sorted(ten_dich)}
        for n, h in hang.items():
            dem[h] = dem.get(h, 0) + 1
            if h != "GIET":
                loi.append(f"{ma} × {n}: {h} · {str(kq[n])[:200]}")
        print(f"{ma} {mo_ta}: {' '.join(f'{n[8:]}={h}' for n, h in hang.items())}")
    trong = {f"cong_so_{t[0].lower()}" for t in M.TINH_HUONG if t[3] == "trong"}
    cu_bc, sys.dont_write_bytecode = sys.dont_write_bytecode, False  # như `python packet_loop_test.py` không `-B`
    truoc = T._snapshot1174(T.ROOT)
    kq = T.chay_suite(kho / ".claude/dev/packet_loop.py", tam / "pyc", chi_chay=trong)
    sau = T._snapshot1174(T.ROOT)
    sys.dont_write_bytecode = cu_bc
    print(f"CA TRONG TRÊN SCRIPT CỦA CÂY KHO, ghi bytecode BẬT: {sum(v is None for v in kq.values())}/{len(trong)} đạt · "
          f"ảnh chụp _snapshot1174 trước/sau {'bằng nhau' if truoc == sau else 'KHÁC NHAU'}")
    if truoc != sau or any(v is not None for v in kq.values()):
        loi.append("ca loại `trong` làm đổi cây kho hoặc không đạt khi chạy trên script của cây kho")
    exec(van[i:j], vars(T))  # đối chứng: bộ phân hạng KHÔNG có `cong_so_` ⇒ ca tự kiểm phải đỏ, không thì nó không đo dòng M2 thêm vào
    kq = T.chay_suite(*ban(goc), chi_chay={"cong_so_tu_kiem_phan_hang"})["cong_so_tu_kiem_phan_hang"]
    print(f"ĐỐI CHỨNG bỏ `cong_so_` khỏi dòng phân hạng: ca tự kiểm {'ĐỎ · ' + str(kq)[:160] if kq is not None else 'VẪN ĐẠT'}")
    if kq is None:
        loi.append("ca tự kiểm vẫn đạt khi dòng phân hạng không có `cong_so_`")
    for x in loi:
        print(f"LỖI: {x}")
    print(f"CA MỚI: {len(moi)} · CẶP: {sum(dem.values())} · {' · '.join(f'{k} {v}' for k, v in sorted(dem.items()))} · {len(loi)} lỗi")
    return 0 if not loi else 1


if __name__ == "__main__":
    sys.exit(main())

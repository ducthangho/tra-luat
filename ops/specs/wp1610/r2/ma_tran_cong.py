#!/usr/bin/env python3
"""Ma trận của PHẦN SỔ CHỐT trong mã cổng (wp1610 r2, bản kê nhãn). Bảng 9d và 9e của đặc tả sinh từ tệp này (`--bang`).

Dùng: ma_tran_cong.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại>
      ma_tran_cong.py --kho <clone> --nen <H> --tam <tạm> --da-ap     H đã mang phần sổ: chỉ kiểm `git apply -R --check ban_ke.patch`
      ma_tran_cong.py --bang
Dựng một clone của nền, áp `ban_ke.patch` lên `.claude/dev/packet_loop.py`, rồi chạy các TÌNH HUỐNG bằng chính fixture của
`packet_loop_test.py` tại nền (kho git thật do `_c1106` và `_d1106` dựng). Ba loại tình huống:
  ca     một ca HIỆN CÓ của bộ test phải vẫn đạt trên bản đã áp (đối chứng: sổ chốt không đổi hành vi cổng);
  rc8    mã cổng bị làm hỏng có chủ đích, cổng phải dừng `rc=8`, stderr chứa chuỗi đòi, stdout không có dòng thành công;
  ca_do  mã cổng bị làm hỏng, một ca hiện có phải ĐỎ và thông báo của nó chứa chuỗi đòi.
Mỗi đột biến gỡ một mệnh đề của phần sổ; mọi tình huống chỉ định cho nó phải đổi màu. Đột biến không chỉ định cho một tình huống
`ca` thì phải để hai đối chứng G01 và G02 nguyên trạng; không thì cặp ấy in là KHÔNG CÔ LẬP.
Thoát: 0 khi mọi tình huống đạt trên bản đã áp và mọi cặp chỉ định đổi màu; 1 khi không; 2 khi không dựng được.
"""
import argparse
import subprocess
import sys
import warnings
from pathlib import Path

BAN_KE_PATCH = Path(__file__).resolve().parent / "ban_ke.patch"
PL = ".claude/dev/packet_loop.py"
DK0 = '    _dk("K0 đầu vào neo", k0, thieu)\n'
K2B = '        _dk("K2b làn G5", k2b, thieu)\n    else:\n        thieu.xet("K2b")\n'
KE_K = '"K7", "K2b"), "kiem-dong-wp"'
KE_D = '("D1", "D2", "D3", "D4", "D2b")}'
D2B_GOI = "        _d2b(root, bb, thieu)\n    else:\n"
DONG_M = "    thieu.dong()\n    for x in ra:\n"
DONG_D = "    thieu.dong()\n    if thieu:\n        for x in thieu:\n            print(f\"  THIẾU  {x}\", file=sys.stderr)\n        _die(RC_GATE, \"CHƯA ĐÓNG ĐƯỢC WP"
SO_SANH = "        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n"
KIEM_NHAN = '        if dong.split(" ")[0].rstrip(":") not in CHOT_CONG[self.lenh]:\n'


def db(*cap):
    def f(s):
        for a, b in zip(cap[::2], cap[1::2]):
            assert s.count(a) == 1, (a, s.count(a))
            s = s.replace(a, b)
        return s
    return f


def giu(s):
    return s


def merge(T, c):
    return T._c1106(c)


def dong_wp(T, c):
    return T._d1106(c)


def dong_wp_d2_do(T, c):
    return T._d1106(c, doi=lambda bb, ls: bb.update(landed=False))


# (mã, mô tả, phép làm hỏng trên bản đã áp, loại, đối số của loại)
TINH_HUONG = [
    ("G01", "đối chứng: kiem-merge đủ điều kiện", giu, "ca", "cong_c_merge_du"),
    ("G02", "đối chứng: kiem-dong-wp đóng được", giu, "ca", "cong_c_dong_du"),
    ("G03", "đối chứng: K3 đỏ, K5 bỏ qua có chủ đích", giu, "ca", "cong_c_k3_p1"),
    ("G04", "đối chứng: K1 đỏ, K6 bỏ qua có chủ đích", giu, "ca", "cong_c_k1_hash"),
    ("G05", "đối chứng: K2 đỏ, K2b bỏ qua có chủ đích", giu, "ca", "cong_c_k2_ci_do"),
    ("G06", "đối chứng: D1 đỏ, D3, D4 và D2b bỏ qua có chủ đích", giu, "ca", "cong_c_d1_generation_bool"),
    ("G07", "đối chứng: D2 đỏ", giu, "ca", "cong_c_d2_landed_false"),
    ("G08", "đối chứng: D2b có vi phạm", giu, "ca", "cong_d2b_c2_thieu_nguon"),
    ("G09", "thêm `_dk(\"K8 moi\", …)` mà không đăng ký", db(DK0, DK0 + '    _dk("K8 moi", k0, thieu)\n'), "rc8", (merge, "'K8'] khác bản kê")),
    ("G10", "đăng ký K8 mà không có chốt", db(KE_K, '"K7", "K2b", "K8"), "kiem-dong-wp"'), "rc8", (merge, "khác bản kê ['K0', 'K1', 'K2', 'K2b', 'K3', 'K4', 'K5', 'K6', 'K7', 'K8']")),
    ("G11", "lời gọi K2b nằm trong hàm lồng không ai gọi", db(K2B, '        def _chay_k2b_sau():\n            _dk("K2b làn G5", k2b, thieu)\n    else:\n        thieu.xet("K2b")\n'), "rc8", (merge, "sổ chốt ['K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7'] khác bản kê")),
    ("G12", "chốt K0 chạy hai lần", db(DK0, DK0 + DK0), "rc8", (merge, "sổ chốt ['K0', 'K0', ")),
    ("G13", "đăng ký D5 mà không có chốt", db(KE_D, '("D1", "D2", "D3", "D4", "D2b", "D5")}'), "rc8", (dong_wp, "khác bản kê ['D1', 'D2', 'D2b', 'D3', 'D4', 'D5']")),
    ("G14", "bỏ lời gọi `_d2b`", db(D2B_GOI, "        pass\n    else:\n"), "rc8", (dong_wp, "sổ chốt ['D1', 'D2', 'D3', 'D4'] khác bản kê")),
    ("G15", "dòng thiếu của D2 mang nhãn chưa đăng ký (`D9`)", db('        thieu.append("D2 chưa land:', '        thieu.append("D9 chưa land:'), "rc8", (dong_wp_d2_do, "dòng thiếu mang nhãn ngoài bản kê")),
    ("G16", "dòng thiếu của D2b mang nhãn chưa đăng ký (`D9`)", db('        thieu.extend(f"D2b {x}" for x in _d2b_kiem(root, bb))', '        thieu.extend(f"D9 {x}" for x in _d2b_kiem(root, bb))'), "ca_do", ("cong_d2b_c2_thieu_nguon", "ngoài bản kê")),
]

# (mã, mệnh đề của phần sổ bị gỡ, phép sửa, các tình huống phải đổi màu)
DOT_BIEN = [
    ("S01", "kiem-merge không gọi `dong()`", db(DONG_M, "    for x in ra:\n"), ("G09", "G10", "G11", "G12")),
    ("S02", "kiem-dong-wp không gọi `dong()`", db(DONG_D, DONG_D.replace("    thieu.dong()\n", "", 1)), ("G13", "G14")),
    ("S03", "`dong()` thấy lệch mà không dừng", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            print(f"{self.lenh}: sổ chốt'), ("G09", "G10", "G11", "G12", "G13", "G14")),
    ("S04", "`dong()` so tập hợp, không đếm số lần", db(SO_SANH, "        if set(self.so) != set(CHOT_CONG[self.lenh]):\n"), ("G12",)),
    ("S05", "`dong()` chỉ đòi sổ nằm trong bản kê", db(SO_SANH, "        if not set(self.so) <= set(CHOT_CONG[self.lenh]) or len(self.so) != len(set(self.so)):\n"), ("G10", "G11", "G13", "G14")),
    ("S06", "`dong()` chỉ đòi bản kê nằm trong sổ", db(SO_SANH, "        if not set(CHOT_CONG[self.lenh]) <= set(self.so) or len(self.so) != len(set(self.so)):\n"), ("G09",)),
    ("S07", "`append` không kiểm nhãn của dòng thiếu", db(KIEM_NHAN, "        if False:\n"), ("G15", "G16")),
    ("S08", "`extend` không đi qua `append`", db("        for dong in ds:\n            self.append(dong)\n", "        super().extend(ds)\n"), ("G16",)),
    ("S09", "`_dk` không ghi nhãn vào sổ", db("    if ten:\n        thieu.xet(ten.split(\" \")[0])\n", ""), ("G01",)),
    ("S10", "K5 bị bỏ qua mà không ghi sổ", db('        _dk("K5 P3", k5, thieu)\n    else:\n        thieu.xet("K5")\n', '        _dk("K5 P3", k5, thieu)\n'), ("G03",)),
    ("S11", "K6 bị bỏ qua mà không ghi sổ", db('        _dk("K6 Windows", lambda: k6(spec), thieu)\n    else:\n        thieu.xet("K6")\n', '        _dk("K6 Windows", lambda: k6(spec), thieu)\n'), ("G04",)),
    ("S12", "K2b bị bỏ qua mà không ghi sổ", db(K2B, '        _dk("K2b làn G5", k2b, thieu)\n'), ("G05",)),
    ("S13", "D3, D4, D2b bị bỏ qua mà không ghi sổ", db('        _d2b(root, bb, thieu)\n    else:\n        thieu.xet("D3", "D4", "D2b")\n', "        _d2b(root, bb, thieu)\n"), ("G06",)),
    ("S14", "D1, D2 không ghi sổ", db('    thieu.xet("D1", "D2")  # D2 chỉ đo khi D1 đạt\n', ""), ("G02",)),
    ("S15", "D3, D4 không ghi sổ", db('        thieu.xet("D3", "D4")\n', ""), ("G02",)),
    ("S16", "D2b không ghi sổ", db('    thieu.xet("D2b")\n    try:\n', "    try:\n"), ("G02",)),
    ("S17", "cổng dừng `rc` khác 8 khi sổ lệch", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            _die(RC_GATE, f"{self.lenh}: sổ chốt'), ("G09", "G13")),
    ("S18", "`append` từ chối cả dòng thiếu mang nhãn đã đăng ký", db(KIEM_NHAN, "        if dong not in CHOT_CONG[self.lenh]:\n"), ("G07", "G08")),
]


def chay(T, th, script, tmp):
    """Trả (đạt, mô tả kết quả) của một tình huống trên `script`."""
    _, _, _, loai, ds = th
    tmp.mkdir(parents=True)
    c = T.Ctx(script, tmp)
    if loai == "ca":
        try:
            dict(T.CASES)[ds](c)
            return True, "ca đạt"
        except Exception as ex:
            return False, f"{type(ex).__name__}: {str(ex)[:200]}"
    if loai == "ca_do":
        try:
            dict(T.CASES)[ds[0]](c)
            return False, "ca vẫn đạt"
        except Exception as ex:
            return ds[1] in str(ex), f"{type(ex).__name__}: {str(ex)[:200]}"
    rc, o, e = ds[0](T, c)
    o, e = T._txt(o), T._txt(e)
    dat = rc == 8 and ds[1] in e and "Traceback" not in e and "ĐỦ ĐIỀU KIỆN MERGE" not in o and "ĐÓNG ĐƯỢC WP" not in o
    return dat, f"rc={rc}; stderr={e.strip()[-200:]!r}"


def in_bang():
    print("| tình huống | mô tả | loại | đòi |\n|---|---|---|---|")
    for ma, mo_ta, _, loai, ds in TINH_HUONG:
        doi = f"ca `{ds}` vẫn đạt" if loai == "ca" else f"ca `{ds[0]}` đỏ, thông báo chứa `{ds[1]}`" if loai == "ca_do" else f"`rc=8`, stderr chứa `{ds[1]}`, stdout không có dòng thành công"
        print(f"| {ma} | {mo_ta} | {loai} | {doi} |")
    print()
    print("| đột biến | mệnh đề của phần sổ bị gỡ | tình huống đích |\n|---|---|---|")
    for ma, mo_ta, _, dich in DOT_BIEN:
        print(f"| {ma} | {mo_ta} | {' '.join(dich)} |")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--bang"]:
        in_bang()
        return 0
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--tam"):
        ap.add_argument(x, required=True)
    ap.add_argument("--da-ap", action="store_true")
    a = ap.parse_args()
    tam = Path(a.tam)
    if tam.exists():
        print(f"{tam} đã tồn tại", file=sys.stderr)
        return 2
    kho = tam / "kho"
    for lenh in (["git", "clone", "-q", "--shared", a.kho, str(kho)], ["git", "-C", str(kho), "-c", "advice.detachedHead=false", "checkout", "-q", "--detach", a.nen],
                 ["git", "-C", str(kho), "config", "core.abbrev", "7"], ["git", "-C", str(kho), "apply", *(["-R", "--check"] if a.da_ap else []), str(BAN_KE_PATCH)]):
        r = subprocess.run(lenh, capture_output=True)
        if r.returncode:
            print(f"không dựng được ({' '.join(lenh[:4])} …): {r.stderr.decode('utf-8', 'replace')}", file=sys.stderr)
            return 2
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(kho / ".claude/dev"))
    warnings.simplefilter("ignore")
    import packet_loop_test as T
    goc = (kho / PL).read_text(encoding="utf-8")
    so = [0]

    def ban(src):
        so[0] += 1
        d = tam / f"b{so[0]:03d}"
        d.mkdir()
        (d / "packet_loop.py").write_text(src, encoding="utf-8", newline="\n")
        (d / "launcher.py").write_text((kho / ".claude/dev/launcher.py").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        return d / "packet_loop.py", d / "chay"

    th_cua = {t[0]: t for t in TINH_HUONG}
    nen, loi = {}, []
    for th in TINH_HUONG:
        nen[th[0]], mo_ta = chay(T, th, *ban(th[2](goc)))
        print(f"{th[0]} [{th[3]}] {th[1]}: {'đạt' if nen[th[0]] else 'KHÔNG ĐẠT'} · {mo_ta}")
    print(f"BẢN ĐÃ ÁP: {sum(nen.values())}/{len(TINH_HUONG)} tình huống đạt")
    cap = co_lap = 0
    for ma, mo_ta, f, dich in DOT_BIEN:
        s2 = f(goc)
        giu_dc = all(chay(T, th_cua[g], *ban(s2))[0] for g in ("G01", "G02"))
        giet = []
        for g in dich:
            dat, _ = chay(T, th_cua[g], *ban(th_cua[g][2](s2)))
            if not dat:
                giet.append(g)
        cap += len(giet)
        co_lap += sum(1 for g in giet if giu_dc or th_cua[g][3] == "ca")
        loi += [f"{ma} không đổi màu tình huống chỉ định {g}" for g in dich if g not in giet]
        print(f"{ma} {mo_ta}: đổi màu {len(giet)}/{len(dich)}: {' '.join(giet) or '—'} · đối chứng G01, G02: {'giữ nguyên' if giu_dc else 'HỎNG'}")
    loi += [f"tình huống {g} không có đột biến chỉ định" for g in th_cua if not any(g in d[3] for d in DOT_BIEN)]
    for x in loi:
        print(f"LỖI: {x}")
    tong = sum(len(d[3]) for d in DOT_BIEN)
    print(f"CẶP CHỈ ĐỊNH: {cap}/{tong} đổi màu · {co_lap} cặp cô lập · {len(TINH_HUONG)} tình huống · {len(DOT_BIEN)} đột biến · {len(loi)} lỗi")
    return 0 if all(nen.values()) and not loi else 1


if __name__ == "__main__":
    sys.exit(main())

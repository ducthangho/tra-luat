#!/usr/bin/env python3
"""Ma trận của PHẦN SỔ CHỐT trong mã cổng (wp1631 r2, bản kê nhãn). Bảng 9a, 9b và 9c của đặc tả sinh từ tệp này (`--bang`).

Dùng: ma_tran_cong.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại>
      ma_tran_cong.py --kho <clone> --nen <H> --tam <tạm> --da-ap     H đã mang phần sổ: chỉ kiểm `git apply -R --check ban_ke.patch`
      ma_tran_cong.py --bang
Dựng một clone của nền, áp `ban_ke.patch` lên `.claude/dev/packet_loop.py`, rồi chạy các TÌNH HUỐNG bằng chính fixture CLI của
`packet_loop_test.py` tại nền (`_c1106`, `_d1106` dựng kho git thật và gọi lệnh thật). Mỗi tình huống là một lời gọi CLI, chấm bằng
MỘT hợp đồng đủ bốn vế, so bằng nhau tuyệt đối (không tìm chuỗi con):
  rc       mã thoát;
  stdout   danh sách LOẠI của từng dòng stdout, theo thứ tự (`MERGE`, `DONG`, `D2B_DAT`, `LAN_G5`; dòng khác giữ nguyên văn);
  thieu    danh sách nhãn của các dòng `  THIẾU  ` trên stderr, theo thứ tự;
  ly_do    dòng không rỗng CUỐI CÙNG của stderr, nguyên văn (chỉ chấm với tình huống `rc8`).
Ba loại tình huống:
  dat    đối chứng dương: rc 0, đúng các dòng stdout, không dòng THIẾU;
  thieu  đối chứng âm có sẵn: rc 12, đúng tập nhãn THIẾU, đúng các dòng stdout;
  rc8    mã cổng bị làm hỏng có chủ đích (phép làm hỏng áp SAU bản vá): rc 8, stdout RỖNG, không dòng THIẾU, đúng dòng lý do.
Kết cục SẬP (banner traceback trên stdout/stderr, hoặc rc ngoài {0, 2, 8, 12}) KHÔNG phải một lần đổi màu: cặp ấy là lỗi của bộ đo.
Mỗi đột biến gỡ một mệnh đề của phần sổ; mọi tình huống chỉ định cho nó phải đổi màu (không sập). Cặp (đột biến, tình huống) được in
là CÔ LẬP khi đột biến ấy để MỌI tình huống đối chứng (`dat`, `thieu`) ngoài danh sách đích của nó vẫn đạt.
Các BIẾN THỂ GIỚI HẠN (bảng 9c) là những phép làm hỏng mà sổ chốt KHÔNG bắt, khai trước cùng lý do; bộ đo chạy chúng trên mọi tình
huống và in tình huống nào đổi màu. Chúng không tính vào mã thoát: chúng là lời khai giới hạn có thể chạy được, không phải đích.
Thoát: 0 khi mọi tình huống đạt trên bản đã áp, mọi cặp chỉ định đổi màu không sập, mọi tình huống có đột biến chỉ định và không cặp nào
lỗi mỏ neo; 1 khi không; 2 khi không dựng được.
"""
import argparse
import re
import subprocess
import sys
import warnings
from pathlib import Path

BAN_KE_PATCH = Path(__file__).resolve().parent / "ban_ke.patch"
PL = ".claude/dev/packet_loop.py"
RC_HOP_LE = (0, 2, 8, 12)
KE_M = ["K0", "K1", "K2", "K2b", "K3", "K4", "K5", "K6", "K7"]
KE_D = ["D1", "D2", "D2b", "D3", "D4"]
DK0 = '    _dk("K0 đầu vào neo", k0, thieu)\n'
GOI_K2B = '        _dk("K2b làn G5", k2b, thieu)\n'
KE_K_TEXT = '"K7", "K2b"), "kiem-dong-wp"'
KE_D_TEXT = '("D1", "D2", "D3", "D4", "D2b")}'
GOI_D2B = "        _d2b(root, bb, thieu)\n"
DONG_M = "    thieu.dong()\n    for x in ra:\n"
DONG_D = '    thieu.dong()\n    if thieu:\n        for x in thieu:\n            print(f"  THIẾU  {x}", file=sys.stderr)\n        _die(RC_GATE, "CHƯA ĐÓNG ĐƯỢC WP'
SO_SANH = "        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n"
KIEM_NHAN = "        if _nhan_dong(dong) not in CHOT_CONG[self.lenh]:\n"
TIEN_DE = "        if (chua := [n for n in nhan if n not in self.so]) and tien_de not in map(_nhan_dong, self):\n"
KIEM_LAI = "        if la := [d for d in self if _nhan_dong(d) not in CHOT_CONG[self.lenh]]:\n"
IN_DEM = "        sys.stdout.write(self.dem.getvalue())\n"
DOI_DEM = "    cu, sys.stdout = sys.stdout, thieu.dem"
DONG_D2 = '        thieu.append("D2 chưa land:'
DONG_D2_DU = "D2 chưa land: landed, bốn mốc, nghiệm thu và CI master phải cùng đạt"
K5_DK = '    if not any(x.startswith("K3") for x in thieu):\n'
K6_DK = "    if spec is not None:\n"


def db(*cap):
    """Phép sửa: mỗi cặp (tìm, thay) phải khớp ĐÚNG MỘT chỗ; không thì `AssertionError` (lỗi mỏ neo, không phải kết cục)."""
    def f(s):
        for a, b in zip(cap[::2], cap[1::2]):
            assert s.count(a) == 1, (a[:60], s.count(a))
            s = s.replace(a, b)
        return s
    return f


def giu(s):
    return s


def ly_ngoai(lenh, dong, sau_dong=False):
    return f"{lenh}: {'sổ đóng có ' if sau_dong else ''}dòng thiếu mang nhãn ngoài bản kê: {dong[:80]!r}"


def ly_so(lenh, so, ke):
    return f"{lenh}: sổ chốt {sorted(so)} khác bản kê {sorted(ke)}"


def ly_bo(lenh, chua, tien_de):
    return f"{lenh}: bỏ qua {chua} mà không có dòng thiếu {tien_de}"


def merge(**kw):
    return lambda T, c: T._c1106(c, **kw)


def dong_wp(**kw):
    return lambda T, c: T._d1106(c, **kw)


LANDED_F = {"doi": lambda bb, ls: bb.update(landed=False)}
D2B_VP = {"doi": lambda bb, ls: bb.pop("gate_output_nguon")}


def merge_k3_do(T, c):
    """Fixture của ca `cong_c_k3_p1`: một góp ý P1 của connector trên đúng head."""
    return T._c1106(c, doi=lambda x, w, h: h and x["review_comments"].append(
        {"id": 12, "user": {"login": T._CN834}, "body": "![P1 Badge] bug", "commit_id": h, "pull_request_url": f"{T._API834}pulls/55"}))


K1_DO = {"doi": lambda x, w, h: h and x.update(lease={"spec_hash": "0" * 64})}
K2_DO = {"doi": lambda x, w, h: h and x["jobs"][0].update(conclusion="failure")}
K4_DO = {"doi": lambda x, w, h: h and x["run"].update(head="0" * 40)}
D1_DO = {"doi": lambda bb, ls: bb.update(generation=True)}

# (mã, mô tả, phép làm hỏng áp sau bản vá, loại, fixture, hợp đồng)
# hợp đồng: dat/thieu ⇒ (stdout, thieu); rc8 ⇒ dòng lý do
TINH_HUONG = [
    ("G01", "đối chứng: kiem-merge đủ điều kiện", giu, "dat", merge(), (["MERGE"], [])),
    ("G02", "đối chứng: kiem-dong-wp đóng được, D2b đạt", giu, "dat", dong_wp(), (["D2B_DAT", "DONG"], [])),
    ("G03", "đối chứng: K3 đỏ, K5 bỏ qua", giu, "thieu", merge_k3_do, ([], ["K3"])),
    ("G04", "đối chứng: K1 đỏ, K6 bỏ qua", giu, "thieu", merge(**K1_DO), ([], ["K1"])),
    ("G05", "đối chứng: K2 đỏ, K2b bỏ qua", giu, "thieu", merge(**K2_DO), ([], ["K2"])),
    ("G06", "đối chứng: D1 đỏ, D2, D3, D4 và D2b bỏ qua", giu, "thieu", dong_wp(**D1_DO), ([], ["D1"])),
    ("G07", "đối chứng: D2 đỏ, D2b đạt", giu, "thieu", dong_wp(**LANDED_F), (["D2B_DAT"], ["D2"])),
    ("G08", "đối chứng: D2b có vi phạm", giu, "thieu", dong_wp(**D2B_VP), ([], ["D2b"])),
    ("G09", "thêm `_dk(\"K8 moi\", …)` mà không đăng ký", db(DK0, DK0 + '    _dk("K8 moi", k0, thieu)\n'), "rc8", merge(),
     ly_so("kiem-merge", KE_M + ["K8"], KE_M)),
    ("G10", "đăng ký K8 mà không có chốt", db(KE_K_TEXT, '"K7", "K2b", "K8"), "kiem-dong-wp"'), "rc8", merge(),
     ly_so("kiem-merge", KE_M, KE_M + ["K8"])),
    ("G11", "lời gọi K2b nằm trong hàm lồng không ai gọi", db(GOI_K2B, "        def _chay_k2b_sau():\n    " + GOI_K2B), "rc8", merge(),
     ly_bo("kiem-merge", ["K2b"], "K2")),
    ("G12", "chốt K0 chạy hai lần", db(DK0, DK0 + DK0), "rc8", merge(), ly_so("kiem-merge", KE_M + ["K0"], KE_M)),
    ("G13", "đăng ký D5 mà không có chốt; D2b đạt", db(KE_D_TEXT, '("D1", "D2", "D3", "D4", "D2b", "D5")}'), "rc8", dong_wp(),
     ly_so("kiem-dong-wp", KE_D, KE_D + ["D5"])),
    ("G14", "bỏ lời gọi `_d2b`", db(GOI_D2B, "        pass\n"), "rc8", dong_wp(), ly_bo("kiem-dong-wp", ["D2b"], "D1")),
    ("G15", "dòng thiếu của D2 mang nhãn chưa đăng ký (`D9`)", db(DONG_D2, '        thieu.append("D9 chưa land:'), "rc8", dong_wp(**LANDED_F),
     ly_ngoai("kiem-dong-wp", "D9" + DONG_D2_DU[2:])),
    ("G16", "dòng thiếu của D2b mang nhãn chưa đăng ký (`D9`)", db('        thieu.extend(f"D2b {x}"', '        thieu.extend(f"D9 {x}"'), "rc8",
     dong_wp(**D2B_VP), ly_ngoai("kiem-dong-wp", "D9 thieu_nguon")),
    ("G17", "nhánh bỏ qua D2–D2b chạy khi D1 đạt", db("    if not sai:\n", '    if not sai and not bb["landed"]:\n'), "rc8", dong_wp(),
     ly_bo("kiem-dong-wp", ["D2", "D3", "D4", "D2b"], "D1")),
    ("G18", "K5 bị bỏ qua khi K3 đạt", db(K5_DK, K5_DK.replace("not any", "any")), "rc8", merge(), ly_bo("kiem-merge", ["K5"], "K3")),
    ("G19", "K6 bị bỏ qua khi K1 đạt", db(K6_DK, "    if spec is None:\n"), "rc8", merge(), ly_bo("kiem-merge", ["K6"], "K1")),
    ("G20", "dòng thiếu ghi vòng qua API của list, nhãn `D9`", db(DONG_D2, '        list.append(thieu, "D9 chưa land:'), "rc8",
     dong_wp(**LANDED_F), ly_ngoai("kiem-dong-wp", "D9" + DONG_D2_DU[2:], sau_dong=True)),
    ("G21", "K5 bị bỏ qua khi K3 đạt mà K4 đỏ", db(K5_DK, K5_DK.replace("not any", "any")), "rc8", merge(**K4_DO),
     ly_bo("kiem-merge", ["K5"], "K3")),
]
CHOT_DOI_CHUNG = [t[0] for t in TINH_HUONG if t[3] in ("dat", "thieu")]

# (mã, mệnh đề của phần sổ bị gỡ, phép sửa trên bản đã áp, các tình huống phải đổi màu)
DOT_BIEN = [
    ("S01", "kiem-merge không gọi `dong()`", db(DONG_M, "    for x in ra:\n"), ("G09", "G10", "G12")),
    ("S02", "kiem-dong-wp không gọi `dong()`", db(DONG_D, DONG_D.replace("    thieu.dong()\n", "", 1)), ("G02", "G07", "G13", "G20")),
    ("S03", "`dong()` thấy sổ lệch mà không dừng", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            print(f"{self.lenh}: sổ chốt'),
     ("G09", "G10", "G12", "G13")),
    ("S04", "`dong()` so tập hợp, không đếm số lần", db(SO_SANH, "        if set(self.so) != set(CHOT_CONG[self.lenh]):\n"), ("G12",)),
    ("S05", "`dong()` chỉ đòi sổ nằm trong bản kê", db(SO_SANH, "        if not set(self.so) <= set(CHOT_CONG[self.lenh]) or len(self.so) != len(set(self.so)):\n"),
     ("G10", "G13")),
    ("S06", "`dong()` chỉ đòi bản kê nằm trong sổ", db(SO_SANH, "        if not set(CHOT_CONG[self.lenh]) <= set(self.so) or len(self.so) != len(set(self.so)):\n"),
     ("G09",)),
    ("S07", "`append` không kiểm nhãn của dòng thiếu", db(KIEM_NHAN, "        if False:\n"), ("G15", "G16")),
    ("S08", "`extend` không đi qua `append`", db("        for dong in ds:\n            self.append(dong)\n", "        super().extend(ds)\n"), ("G16",)),
    ("S09", "`_dk` không ghi nhãn vào sổ", db("    if ten:\n        thieu.xet(ten.split(\" \")[0])\n", ""), ("G01", "G03", "G04", "G05")),
    ("S10", "K5 bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K3", "K5")\n', ""), ("G03",)),
    ("S11", "K6 bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K1", "K6")\n', ""), ("G04",)),
    ("S12", "K2b bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K2", "K2b")\n', ""), ("G05",)),
    ("S13", "D2, D3, D4, D2b bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("D1", "D2", "D3", "D4", "D2b")\n', ""), ("G06",)),
    ("S14", "D1 không ghi sổ", db('    thieu.xet("D1")\n', ""), ("G02", "G06", "G07", "G08")),
    ("S15", "D2, D3, D4 không ghi sổ", db('        thieu.xet("D2", "D3", "D4")\n', ""), ("G02", "G07", "G08")),
    ("S16", "D2b không ghi sổ", db('    thieu.xet("D2b")\n', ""), ("G02", "G07", "G08")),
    ("S17", "cổng dừng `rc` khác 8 khi sổ lệch", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            _die(RC_GATE, f"{self.lenh}: sổ chốt'), ("G09", "G13")),
    ("S18", "`append` từ chối cả dòng mang nhãn đã đăng ký", db(KIEM_NHAN, "        if dong not in CHOT_CONG[self.lenh]:\n"), ("G03", "G04", "G05", "G06", "G07", "G08")),
    ("S19", "bỏ qua mà không đòi dòng thiếu của chốt tiền đề", db(TIEN_DE, "        if (chua := [n for n in nhan if n not in self.so]) and False:\n"),
     ("G11", "G14", "G17", "G18", "G19")),
    ("S20", "bỏ qua chỉ đòi CÓ dòng thiếu, không đòi đúng nhãn tiền đề", db(TIEN_DE, TIEN_DE.replace("tien_de not in map(_nhan_dong, self)", "not self")),
     ("G21",)),
    ("S21", "`dong()` không kiểm lại nhãn của các dòng thiếu", db(KIEM_LAI, "        if la := []:\n"), ("G20",)),
    ("S22", "dòng `D2b ĐẠT` ra stdout ngay, không qua bộ đệm", db(DOI_DEM, "    cu = sys.stdout"), ("G13",)),
    ("S23", "`dong()` in bộ đệm trước khi kiểm sổ", db(IN_DEM, "", "    def dong(self) -> None:\n", "    def dong(self) -> None:\n" + IN_DEM),
     ("G13",)),
    ("S24", "`dong()` không in bộ đệm", db(IN_DEM, ""), ("G02", "G07")),
    ("S25", "cổng dừng sai mã kèm lý do giả", db('    thieu.xet("D2b")\n', '    thieu.xet("D2b")\n    if any("D" + str(9) + " " in getattr(k, "co_consts", ()) for k in _d2b.__code__.co_consts):\n        _die(RC_ARG, "ngoài bản kê")\n'),
     ("G16",)),
    ("S26", "kiem-merge không in dòng kết quả", db('    print(f"ĐỦ ĐIỀU KIỆN MERGE trên {h}")\n', ""), ("G01",)),
]

# (mã, phép làm hỏng sổ chốt KHÔNG bắt, lý do)
GIOI_HAN = [
    ("X01", "K5 chạy cả khi K3 đỏ", db(K5_DK, "    if True:\n"),
     "sổ chỉ đòi mỗi nhãn được xét hoặc bỏ qua đúng một lần; chốt chạy thừa vẫn là một lần xét"),
    ("X02", "dòng thiếu của D2 mang nhãn D1 (nhãn đã đăng ký, sai chốt)", db(DONG_D2, '        thieu.append("D1 chưa land:'),
     "sổ kiểm nhãn thuộc bản kê, không kiểm nhãn có đúng chốt đã ghi dòng; đối chứng G07 đổi màu nhờ hợp đồng nhãn THIẾU, không nhờ sổ"),
    ("X03", "D4 được xét mà phép kiểm bên trong bị tắt", db('        if not (ls.get("lease_id") == bb["lease_cuoi"]', '        if False and not (ls.get("lease_id") == bb["lease_cuoi"]'),
     "sổ ghi việc XÉT, không ghi nội dung phép kiểm"),
    ("X04", "kiem-merge in dòng LAN_G5 trước khi đóng sổ", db("    thieu.dong()\n    for x in ra:\n        print(x)\n", "    for x in ra:\n        print(x)\n    thieu.dong()\n"),
     "không tình huống nào có dòng LAN_G5 trên đường dừng rc 8; thứ tự này chỉ được khai, chưa đo"),
    ("X05", "`dong()` so với bản kê của BẤT KỲ cổng nào", db(SO_SANH, "        if sorted(self.so) not in [sorted(x) for x in CHOT_CONG.values()]:\n"),
     "hai bản kê không trùng nhau nên phép so lỏng này cho cùng kết cục trên mọi tình huống"),
]


def loai_dong(d):
    for loai, mau in (("MERGE", r"ĐỦ ĐIỀU KIỆN MERGE trên [0-9a-f]{40}"), ("DONG", r"ĐÓNG ĐƯỢC WP \S+ — merge [0-9a-f]{40}"),
                      ("D2B_DAT", r"D2b ĐẠT \S+@[0-9a-f]{40}"), ("LAN_G5", r"LAN_G5 .*")):
        if re.fullmatch(mau, d):
            return loai
    return d


def ket_cuc(T, rc, o, e):
    """(SẬP?, rc, stdout, thieu, lý do) của một lời gọi CLI."""
    sap = T._co_banner(o) or T._co_banner(e) or rc not in RC_HOP_LE
    o, e = o.decode("utf-8", "replace"), e.decode("utf-8", "replace")  # KHÔNG `T._txt`: nó `strip()` mất thụt đầu của dòng THIẾU đầu tiên
    dong_e = [d for d in e.split("\n") if d.strip()]
    return (sap, rc, [loai_dong(d) for d in o.split("\n") if d != ""],
            [d[len("  THIẾU  "):].split(" ")[0].rstrip(":") for d in dong_e if d.startswith("  THIẾU  ")], dong_e[-1] if dong_e else "")


def chay(T, th, script, tmp):
    """Trả ("dat" | "do" | "sap", mô tả) của một tình huống trên `script`."""
    _, _, _, loai, fx, hd = th
    tmp.mkdir(parents=True)
    rc, o, e = fx(T, T.Ctx(script, tmp))
    sap, rc, ra, thieu, ly = ket_cuc(T, rc, o, e)
    mo_ta = f"rc={rc}; stdout={ra}; thieu={thieu}; lý do={ly[:160]!r}"
    if sap:
        return "sap", "SẬP · " + mo_ta
    if loai == "rc8":
        dat = (rc, ra, thieu, ly) == (8, [], [], hd)
    else:
        dat = (rc, ra, thieu) == (0 if loai == "dat" else 12, hd[0], hd[1])
    return ("dat" if dat else "do"), mo_ta


def in_bang():
    print("| tình huống | mô tả | loại | hợp đồng |\n|---|---|---|---|")
    for ma, mo_ta, _, loai, _, hd in TINH_HUONG:
        doi = (f"`rc=8`; stdout rỗng; không dòng THIẾU; dòng lý do `{hd}`" if loai == "rc8"
               else f"`rc={0 if loai == 'dat' else 12}`; stdout `{hd[0]}`; THIẾU `{hd[1]}`")
        print(f"| {ma} | {mo_ta} | {loai} | {doi} |")
    print()
    print("| đột biến | mệnh đề của phần sổ bị gỡ | tình huống đích |\n|---|---|---|")
    for ma, mo_ta, _, dich in DOT_BIEN:
        print(f"| {ma} | {mo_ta} | {' '.join(dich)} |")
    print()
    print("| biến thể | phép làm hỏng sổ KHÔNG bắt | lý do |\n|---|---|---|")
    for ma, mo_ta, _, ly in GIOI_HAN:
        print(f"| {ma} | {mo_ta} | {ly} |")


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
        d = tam / f"b{so[0]:04d}"
        d.mkdir()
        (d / "packet_loop.py").write_text(src, encoding="utf-8", newline="\n")
        (d / "launcher.py").write_text((kho / ".claude/dev/launcher.py").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
        return d / "packet_loop.py", d / "chay"

    def chay_tren(src, th):
        try:
            s2 = th[2](src)
        except AssertionError as ex:
            return "neo", f"MỎ NEO XUNG ĐỘT {ex}"
        return chay(T, th, *ban(s2))

    th_cua = {t[0]: t for t in TINH_HUONG}
    nen, loi = {}, []
    for th in TINH_HUONG:
        kq, mo_ta = chay_tren(goc, th)
        nen[th[0]] = kq == "dat"
        print(f"{th[0]} [{th[3]}] {th[1]}: {'đạt' if kq == 'dat' else 'KHÔNG ĐẠT'} · {mo_ta}")
        if kq != "dat":
            loi.append(f"{th[0]} không đạt trên bản đã áp")
    print(f"BẢN ĐÃ ÁP: {sum(nen.values())}/{len(TINH_HUONG)} tình huống đạt")
    cap = co_lap = 0
    for ma, mo_ta, f, dich in DOT_BIEN:
        try:
            s2 = f(goc)
        except AssertionError as ex:
            loi.append(f"{ma}: mỏ neo của đột biến không khớp ({ex})")
            continue
        doi_chung_hong = [g for g in CHOT_DOI_CHUNG if g not in dich and chay_tren(s2, th_cua[g])[0] != "dat"]
        giet = []
        for g in dich:
            kq, mt = chay_tren(s2, th_cua[g])
            if kq == "do":
                giet.append(g)
            else:
                loi.append(f"{ma} × {g}: {'SẬP' if kq == 'sap' else 'mỏ neo xung đột' if kq == 'neo' else 'không đổi màu'} · {mt}")
        cap += len(giet)
        co_lap += 0 if doi_chung_hong else len(giet)
        print(f"{ma} {mo_ta}: đổi màu {len(giet)}/{len(dich)}: {' '.join(giet) or '—'} · đối chứng ngoài đích: "
              f"{'giữ nguyên' if not doi_chung_hong else 'HỎNG ' + ' '.join(doi_chung_hong)}")
    loi += [f"tình huống {g} không có đột biến chỉ định" for g in th_cua if not any(g in d[3] for d in DOT_BIEN)]
    for ma, mo_ta, f, _ in GIOI_HAN:
        kq = {th[0]: chay_tren(f(goc), th)[0] for th in TINH_HUONG}
        print(f"GIỚI HẠN {ma} {mo_ta}: đổi màu: {' '.join(g for g, k in kq.items() if k == 'do') or 'không có'} · "
              f"mỏ neo xung đột: {' '.join(g for g, k in kq.items() if k == 'neo') or 'không có'} · "
              f"sập: {' '.join(g for g, k in kq.items() if k == 'sap') or 'không có'}")
    for x in loi:
        print(f"LỖI: {x}")
    tong = sum(len(d[3]) for d in DOT_BIEN)
    print(f"CẶP CHỈ ĐỊNH: {cap}/{tong} đổi màu · {co_lap} cặp cô lập · {len(TINH_HUONG)} tình huống · {len(DOT_BIEN)} đột biến · "
          f"{len(GIOI_HAN)} biến thể giới hạn · {len(loi)} lỗi")
    return 0 if all(nen.values()) and not loi else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Ma trận của PHẦN SỔ CHỐT trong mã cổng (wp1631 r5, bản kê nhãn). Bảng 9a, 9b và 9c của đặc tả sinh từ tệp này (`--bang`).

Dùng: ma_tran_cong.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại>
      ma_tran_cong.py --kho <clone> --nen <H> --tam <tạm> --da-ap     H đã mang phần sổ: chỉ kiểm `git apply -R --check ban_ke.patch`
      ma_tran_cong.py --bang
Dựng một clone của nền, áp `ban_ke.patch` lên `.claude/dev/packet_loop.py`, rồi chạy các TÌNH HUỐNG bằng chính fixture của
`packet_loop_test.py` tại nền. Hàm `cham` là hợp đồng chấm của mọi tình huống; `nguyen_mau_ca.py` và các ca mới của packet dùng
đúng hàm ấy. Bốn loại tình huống:
  dat    đối chứng dương, một lời gọi CLI: rc 0, stdout và stderr đúng TỪNG DÒNG như cột hợp đồng;
  thieu  đối chứng âm có sẵn, một lời gọi CLI: rc 12, stdout và stderr đúng từng dòng;
  rc8    mã cổng bị làm hỏng có chủ đích (phép làm hỏng áp SAU bản vá), một lời gọi CLI: rc 8, stdout đúng từng dòng như cột hợp
         đồng (rỗng, trừ dòng `D2b ĐẠT` đã in trước lúc sổ dừng: giới hạn G11 của đặc tả), stderr đúng MỘT dòng lý do;
  trong  nạp `packet_loop.py` đang thử vào tiến trình và gọi thẳng phần sổ; kết quả là một chuỗi, phải bằng cột hợp đồng. Mỗi lời
         gọi đi qua `goi`: chỉ `SystemExit` được thu thành mã thoát; stdout và stderr được thu bằng `dong_cua` như ba loại CLI;
         mọi ngoại lệ khác thoát ra `cham` và là SẬP.
Với ba loại CLI, mọi dòng stdout và stderr được giữ, kể cả dòng rỗng (chỉ bỏ phần rỗng sau ký tự xuống dòng cuối). Trong cột hợp
đồng, bốn ký hiệu được thay bằng dòng đúng nguyên văn tính từ ngữ cảnh mà fixture vừa dựng: `MERGE` = `ĐỦ ĐIỀU KIỆN MERGE trên <head>`;
`DONG` = `ĐÓNG ĐƯỢC WP <packet> — merge <merge_commit>`; `D2B_DAT` = `D2b ĐẠT <tep>@<oid>`; `D2B_MIEN` = `D2b ĐẠT mien <thư mục>@<oid>`.
Dòng stderr mở bằng `  THIẾU  ` được so bằng `THIẾU <nhãn>`; mọi dòng khác so nguyên văn.
Kết cục SẬP (banner traceback, rc ngoài {0, 2, 8, 12}, hay ngoại lệ thoát khỏi hàm của loại `trong`) KHÔNG phải một lần đổi màu.
Mỗi đột biến gỡ một mệnh đề; mọi tình huống chỉ định cho nó phải đổi màu (không sập), và MỌI tình huống đối chứng (`dat`, `thieu`,
`trong`) ngoài danh sách đích của nó phải vẫn đạt; không thì là LỖI.
Các BIẾN THỂ GIỚI HẠN (bảng 9c) là những phép làm hỏng mà sổ KHÔNG bắt, khai trước cùng lý do; bộ đo chạy chúng trên mọi tình
huống và in tình huống nào đổi màu. Chúng không tính vào mã thoát.
Tự kiểm (`kiem_mo_ta`): mọi dấu `wp1631 r<N>` trong docstring của tệp này và của `nguyen_mau_ca.py` phải là `REVISION`, và mọi
dải `S01–S<NN>` phải kết thúc ở số đột biến thật; lệch là LỖI, cả ở chế độ `--bang`.
Thoát: 0 khi mọi tình huống đạt trên bản đã áp, mọi cặp chỉ định đổi màu không sập, mọi đột biến giữ nguyên các đối chứng ngoài
đích, mọi tình huống có đột biến chỉ định và không có lỗi mỏ neo; 1 khi không; 2 khi không dựng được.
"""
import argparse
import re
import importlib.util
import io
import shutil
import subprocess
import sys
import warnings
from pathlib import Path

REVISION = 5  # revision của đặc tả mà tệp này thuộc về; `kiem_mo_ta` đối chiếu docstring với nó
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
IN_RA = "    thieu.dong()\n    for x in ra:\n        print(x)\n"
DONG_D = '    thieu.dong()\n    if thieu:\n        for x in thieu:\n            print(f"  THIẾU  {x}", file=sys.stderr)\n        _die(RC_GATE, "CHƯA ĐÓNG ĐƯỢC WP'
SO_SANH = "        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n"
KIEM_NHAN = "        if _nhan_dong(dong) not in CHOT_CONG[self.lenh]:\n"
TIEN_DE = "        if (chua := [n for n in nhan if n not in self.so]) and tien_de not in map(_nhan_dong, self):\n"
KIEM_LAI = "        if la := [d for d in self if _nhan_dong(d) not in CHOT_CONG[self.lenh]]:\n"
D2B_DIE = '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")'
GHI_DK = "    if isinstance(thieu, _SoChot):  # cả nhãn rỗng: một chốt vô danh trên danh sách thiếu của cổng làm sổ lệch\n"
XET_D2B = '    if isinstance(thieu, _SoChot):\n        thieu.xet("D2b")\n'

DONG_D2 = '        thieu.append("D2 chưa land:'
DONG_D2_DU = "D2 chưa land: landed, bốn mốc, nghiệm thu và CI master phải cùng đạt"
K5_DK = '    if not any(x.startswith("K3") for x in thieu):\n'
K6_DK = "    if spec is not None:\n"
BANNER_M = '    print(f"ĐỦ ĐIỀU KIỆN MERGE trên {h}")\n'
BANNER_D = "    print(f\"ĐÓNG ĐƯỢC WP {bb['packet']} — merge {bb['merge_commit']}\")\n"
DAI = "D9 " + "x" * 100  # dài hơn 80 ký tự: đo phép cắt của thông báo
LAN_G5_DO = "LAN_G5 che_do_thuc_chay=khac buoc=tu_kiem lop=chua_tinh master=- ket_qua=do"


def db(*cap):
    """Phép sửa: mỗi cặp (tìm, thay) phải khớp ĐÚNG MỘT chỗ; không thì `AssertionError` (lỗi mỏ neo, không phải kết cục)."""
    def f(s):
        for a, b in zip(cap[::2], cap[1::2]):
            assert s.count(a) == 1, (a[:60], s.count(a))
            s = s.replace(a, b)
        return s
    f.cap = cap  # `kiem_n2_n3.py` đối chiếu cặp (tìm, thay) của `MUTANTS` với đúng các cặp này
    return f


def giu(s):
    return s


def ly_ngoai(lenh, dong, sau_dong=False):
    return f"{lenh}: {'sổ đóng có ' if sau_dong else ''}dòng thiếu mang nhãn ngoài bản kê: {dong[:80]!r}"


def ly_so(lenh, so, ke):
    return f"{lenh}: sổ chốt {sorted(so)} khác bản kê {sorted(ke)}"


def ly_bo(lenh, chua, tien_de):
    return f"{lenh}: bỏ qua {chua} mà không có dòng thiếu {tien_de}"


def merge(doi=None):
    """Fixture `_c1106`; ghi lại head của ứng viên vào ngữ cảnh để dựng dòng `MERGE` đúng nguyên văn."""
    def fx(T, c, ng):
        def bo(x, w, h):
            if h:
                ng["h"] = h
            if doi:
                doi(T, x, w, h)
        return T._c1106(c, doi=bo)
    return fx


def dong_wp(doi=None):
    """Fixture `_d1106`; ghi lại biên bản SAU khi `doi` sửa, để dựng `DONG`, `D2B_DAT`, `D2B_MIEN` đúng nguyên văn."""
    def fx(T, c, ng):
        def bo(bb, ls):
            if doi:
                doi(T, bb, ls)
            ng["bb"] = {k: (dict(v) if isinstance(v, dict) else v) for k, v in bb.items()}
        return T._d1106(c, doi=bo)
    return fx


K1_DO = lambda T, x, w, h: h and x.update(lease={"spec_hash": "0" * 64})  # noqa: E731
K2_DO = lambda T, x, w, h: h and x["jobs"][0].update(conclusion="failure")  # noqa: E731
K3_DO = lambda T, x, w, h: h and x["review_comments"].append(  # noqa: E731
    {"id": 12, "user": {"login": T._CN834}, "body": "![P1 Badge] bug", "commit_id": h, "pull_request_url": f"{T._API834}pulls/55"})
K4_DO = lambda T, x, w, h: h and x["run"].update(head="0" * 40)  # noqa: E731
G5_THIEU = lambda T, x, w, h: h and x.update(manh=[])  # noqa: E731 — bỏ chứng cứ G5 ⇒ K2b đỏ và in một dòng LAN_G5
D1_DO = lambda T, bb, ls: bb.update(generation=True)  # noqa: E731
D2_DO = lambda T, bb, ls: bb.update(landed=False)  # noqa: E731
D2B_VP = lambda T, bb, ls: bb.pop("gate_output_nguon")  # noqa: E731
D2B_MIEN = lambda T, bb, ls: T._d2b_mien()(bb, ls)  # noqa: E731


def nap(script):
    """Nạp `packet_loop.py` đang thử thành một module riêng, không ghi `.pyc` (tên module theo đường dẫn: hai bản không dùng chung).
    Người gọi phải truyền một BẢN SAO nằm ngoài cây kho; ca mới của packet chép script vào `c.tmp` trước khi nạp (mục 8.2)."""
    sp = importlib.util.spec_from_file_location(f"pl_{abs(hash(str(script)))}", script)
    m = importlib.util.module_from_spec(sp)
    cu_bc, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    sys.path.insert(0, str(script.parent))
    try:
        sp.loader.exec_module(m)
    finally:
        sys.path.remove(str(script.parent))
        sys.dont_write_bytecode = cu_bc
    return m


def goi(fn):
    """Gọi `fn()` trong tiến trình; trả chuỗi `rc=<mã thoát hay ok>; out=[…]; err=[…]`, hai kênh thu bằng `dong_cua` như loại CLI.
    Chỉ `SystemExit` được thu: mọi ngoại lệ khác thoát ra `cham` và là SẬP. Luồng chuẩn luôn được trả lại trong `finally`."""
    cu_out, cu_err, ra, loi = sys.stdout, sys.stderr, io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = ra, loi
    try:
        fn()
        ma = "ok"
    except SystemExit as ex:
        ma = ex.code
    finally:
        sys.stdout, sys.stderr = cu_out, cu_err
    return f"rc={ma}; out={dong_cua(ra.getvalue().encode())}; err={dong_cua(loi.getvalue().encode())}"


def kq(ma, out=(), err=()):
    """Chuỗi kết quả mà `goi` trả khi mã thoát là `ma` và hai kênh có đúng các dòng `out`, `err` (mỗi dòng kết thúc bằng xuống dòng)."""
    return f"rc={ma}; out={list(out)}; err={list(err)}"


def trong_d2b_list(T, script):
    """`_d2b` nhận một `list` thường (như lúc chưa có sổ) và phép kiểm D2b không có vi phạm: chạy như nền, không ném."""
    m = nap(script)
    m._d2b_kiem = lambda root, bb: []
    ra = []
    return f"{goi(lambda: m._d2b(None, {}, ra))} | {ra}"


def trong_d2b_loi(T, script):
    """`_d2b` khi phép kiểm D2b ném giữa chừng: cổng dừng rc 8 với đúng dòng lý do của nền."""
    m = nap(script)

    def hong(root, bb):
        yield from ()
        raise ValueError("thử")
    m._d2b_kiem = lambda root, bb: hong(root, bb)
    return goi(lambda: m._d2b(None, {}, m._SoChot("kiem-dong-wp")))


def trong_nhan(T, script):
    """Hợp đồng của `_nhan_dong` (8.1): phần trước dấu cách ĐẦU TIÊN, bỏ `:` ở CUỐI; `None` khi không phải `str`."""
    m = nap(script)
    return " | ".join(repr(m._nhan_dong(x)) for x in (None, 5, "K1: x", "K1:: x", "K1 x", ":D2 x", "D2\tx", "D2\nx", "K2b làn G5", ""))


def trong_cat(T, script):
    """Thông báo nhãn ngoài bản kê cắt 80 ký tự đầu của dòng; `dong()` báo phần tử lạ ĐẦU TIÊN."""
    m = nap(script)
    dai, ra = DAI, []
    s = m._SoChot("kiem-dong-wp")
    ra.append(goi(lambda: s.append(dai)))
    s2 = m._SoChot("kiem-dong-wp")
    s2.xet(*m.CHOT_CONG["kiem-dong-wp"])
    list.append(s2, dai)
    list.append(s2, "D8 sau")
    ra.append(goi(s2.dong))
    return " || ".join(ra)


def trong_bo_qua(T, script):
    """`bo_qua` đòi dòng mang ĐÚNG nhãn tiền đề: một dòng `K2b …` không thay được tiền đề `K2`."""
    m = nap(script)
    s = m._SoChot("kiem-merge")
    s.xet("K2b")
    list.append(s, "K2b làn G5: đỏ")  # dựng bằng API của list: tình huống đo `bo_qua`, không đo `append`
    return goi(lambda: s.bo_qua("K2", "K6"))


def trong_cheo_cong(T, script):
    """Nhãn của cổng KIA: `append` từ chối; sổ mang đủ nhãn của cổng kia thì `dong()` dừng; `dong()` kiểm nhãn dòng TRƯỚC sổ."""
    m = nap(script)
    ra = []
    s = m._SoChot("kiem-dong-wp")
    ra.append(goi(lambda: s.append("K1 hiệu lực M10: đỏ")))
    s2 = m._SoChot("kiem-merge")
    s2.xet(*m.CHOT_CONG["kiem-dong-wp"])
    ra.append(goi(s2.dong))
    s3 = m._SoChot("kiem-merge")
    list.append(s3, "D9 x")
    ra.append(goi(s3.dong))
    return " || ".join(ra)


def trong_bo_qua_da_xet(T, script):
    """Chốt con đã được xét dù tiền đề đỏ (như X01): `bo_qua` không ghi lại nhãn đã có, nên sổ vẫn đóng được."""
    m = nap(script)
    s = m._SoChot("kiem-merge")
    s.xet("K0", "K1", "K2", "K2b", "K3", "K4", "K6", "K7")
    list.append(s, "K3 connector: đỏ")
    s.xet("K5")
    s.bo_qua("K3", "K5")
    return f"{goi(s.dong)} | {s.so}"


def trong_khong_str(T, script):
    """Phần tử không phải `str`: `append` và `dong()` dừng rc 8 với thông báo của `str(phần tử)`, không sập."""
    m = nap(script)
    s, s2 = m._SoChot("kiem-dong-wp"), m._SoChot("kiem-dong-wp")
    s2.xet(*m.CHOT_CONG["kiem-dong-wp"])
    list.append(s2, 12345)
    return f"{goi(lambda: s.append(12345))} || {goi(s2.dong)}"


def trong_xet_trung(T, script):
    """`xet` đếm mọi nhãn nó nhận, kể cả nhãn trùng trong MỘT lời gọi: sổ có D1 hai lần thì `dong()` dừng."""
    m = nap(script)
    s = m._SoChot("kiem-dong-wp")
    s.xet("D1", "D1", "D2", "D3", "D4", "D2b")
    return goi(s.dong)


# (mã, mô tả, phép làm hỏng áp sau bản vá, loại, fixture, hợp đồng)
# dat/thieu ⇒ (stdout, stderr); rc8 ⇒ (stdout, dòng lý do); trong ⇒ chuỗi kết quả
TINH_HUONG = [
    ("G01", "đối chứng: kiem-merge đủ điều kiện", giu, "dat", merge(), (["MERGE"], [])),
    ("G02", "đối chứng: kiem-dong-wp đóng được, D2b đạt", giu, "dat", dong_wp(), (["D2B_DAT", "DONG"], [])),
    ("G03", "đối chứng: K3 đỏ, K5 bỏ qua", giu, "thieu", merge(K3_DO), ([], ["THIẾU K3", "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K3 connector"])),
    ("G04", "đối chứng: K1 đỏ, K6 bỏ qua", giu, "thieu", merge(K1_DO), ([], ["THIẾU K1", "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K1 hiệu lực M10"])),
    ("G05", "đối chứng: K2 đỏ, K2b bỏ qua", giu, "thieu", merge(K2_DO), ([], ["THIẾU K2", "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2 CI"])),
    ("G06", "đối chứng: D1 đỏ, D2, D3, D4 và D2b bỏ qua", giu, "thieu", dong_wp(D1_DO), ([], ["THIẾU D1", "CHƯA ĐÓNG ĐƯỢC WP: thiếu D1"])),
    ("G07", "đối chứng: D2 đỏ, D2b đạt", giu, "thieu", dong_wp(D2_DO), (["D2B_DAT"], ["THIẾU D2", "CHƯA ĐÓNG ĐƯỢC WP: thiếu D2"])),
    ("G08", "đối chứng: D2b có vi phạm", giu, "thieu", dong_wp(D2B_VP), ([], ["THIẾU D2b", "CHƯA ĐÓNG ĐƯỢC WP: thiếu D2b"])),
    ("G09", "thêm `_dk(\"K8 moi\", …)` mà không đăng ký", db(DK0, DK0 + '    _dk("K8 moi", k0, thieu)\n'), "rc8", merge(),
     ([], ly_so("kiem-merge", KE_M + ["K8"], KE_M))),
    ("G10", "đăng ký K8 mà không có chốt", db(KE_K_TEXT, '"K7", "K2b", "K8"), "kiem-dong-wp"'), "rc8", merge(),
     ([], ly_so("kiem-merge", KE_M, KE_M + ["K8"]))),
    ("G11", "lời gọi K2b nằm trong hàm lồng không ai gọi", db(GOI_K2B, "        def _chay_k2b_sau():\n    " + GOI_K2B), "rc8", merge(),
     ([], ly_bo("kiem-merge", ["K2b"], "K2"))),
    ("G12", "chốt K0 chạy hai lần", db(DK0, DK0 + DK0), "rc8", merge(), ([], ly_so("kiem-merge", KE_M + ["K0"], KE_M))),
    ("G13", "đăng ký D5 mà không có chốt; D2b đạt (dòng `D2b ĐẠT` đã in trước khi sổ dừng: giới hạn G11)", db(KE_D_TEXT, '("D1", "D2", "D3", "D4", "D2b", "D5")}'),
     "rc8", dong_wp(), (["D2B_DAT"], ly_so("kiem-dong-wp", KE_D, KE_D + ["D5"]))),
    ("G14", "bỏ lời gọi `_d2b`", db(GOI_D2B, "        pass\n"), "rc8", dong_wp(), ([], ly_bo("kiem-dong-wp", ["D2b"], "D1"))),
    ("G15", "dòng thiếu của D2 mang nhãn chưa đăng ký (`D9`)", db(DONG_D2, '        thieu.append("D9 chưa land:'), "rc8", dong_wp(D2_DO),
     ([], ly_ngoai("kiem-dong-wp", "D9" + DONG_D2_DU[2:]))),
    ("G16", "dòng thiếu của D2b mang nhãn chưa đăng ký (`D9`)", db('        thieu.extend(f"D2b {x}"', '        thieu.extend(f"D9 {x}"'), "rc8",
     dong_wp(D2B_VP), ([], ly_ngoai("kiem-dong-wp", "D9 thieu_nguon"))),
    ("G17", "nhánh bỏ qua D2–D2b chạy khi D1 đạt", db("    if not sai:\n", '    if not sai and not bb["landed"]:\n'), "rc8", dong_wp(),
     ([], ly_bo("kiem-dong-wp", ["D2", "D3", "D4", "D2b"], "D1"))),
    ("G18", "K5 bị bỏ qua khi K3 đạt", db(K5_DK, K5_DK.replace("not any", "any")), "rc8", merge(), ([], ly_bo("kiem-merge", ["K5"], "K3"))),
    ("G19", "K6 bị bỏ qua khi K1 đạt", db(K6_DK, "    if spec is None:\n"), "rc8", merge(), ([], ly_bo("kiem-merge", ["K6"], "K1"))),
    ("G20", "dòng thiếu ghi vòng qua API của list, nhãn `D9`", db(DONG_D2, '        list.append(thieu, "D9 chưa land:'), "rc8",
     dong_wp(D2_DO), (["D2B_DAT"], ly_ngoai("kiem-dong-wp", "D9" + DONG_D2_DU[2:], sau_dong=True))),
    ("G21", "K5 bị bỏ qua khi K3 đạt mà K4 đỏ", db(K5_DK, K5_DK.replace("not any", "any")), "rc8", merge(K4_DO),
     ([], ly_bo("kiem-merge", ["K5"], "K3"))),
    ("G22", "`_d2b` nhận một `list` thường, phép kiểm D2b không vi phạm", giu, "trong", trong_d2b_list, f"{kq('ok')} | []"),
    ("G23", "chốt vô danh: `_dk(\"\", …)` trên danh sách thiếu của cổng", db(DK0, DK0 + '    _dk("", k0, thieu)\n'), "rc8", merge(),
     ([], ly_so("kiem-merge", KE_M + [""], KE_M))),
    ("G24", "đối chứng: K2b đỏ, in một dòng LAN_G5", giu, "thieu", merge(G5_THIEU), ([LAN_G5_DO], ["THIẾU K2b", "CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu K2b làn G5"])),
    ("G25", "đăng ký K8 mà không có chốt; K2b đỏ có dòng LAN_G5", db(KE_K_TEXT, '"K7", "K2b", "K8"), "kiem-dong-wp"'), "rc8", merge(G5_THIEU),
     ([], ly_so("kiem-merge", KE_M, KE_M + ["K8"]))),
    ("G26", "đối chứng: kiem-dong-wp đóng được, D2b miễn", giu, "dat", dong_wp(D2B_MIEN), (["D2B_MIEN", "DONG"], [])),
    ("G27", "dòng thiếu của D2 mang nhãn `D2?`", db(DONG_D2, '        thieu.append("D2? chưa land:'), "rc8", dong_wp(D2_DO),
     ([], ly_ngoai("kiem-dong-wp", "D2?" + DONG_D2_DU[2:]))),
    ("G28", "phép kiểm D2b ném giữa chừng: dừng rc 8, đúng dòng lý do của nền, stdout rỗng", giu, "trong", trong_d2b_loi,
     kq(8, err=["KHÔNG ĐO ĐƯỢC: D2b ValueError('thử')"])),
    ("G29", "hợp đồng của `_nhan_dong`", giu, "trong", trong_nhan,
     "None | None | 'K1' | 'K1' | 'K1' | ':D2' | 'D2\\tx' | 'D2\\nx' | 'K2b' | ''"),
    ("G30", "thông báo nhãn ngoài bản kê: cắt 80 ký tự, báo phần tử đầu", giu, "trong", trong_cat,
     f"{kq(8, err=[ly_ngoai('kiem-dong-wp', DAI)])} || {kq(8, err=[ly_ngoai('kiem-dong-wp', DAI, sau_dong=True)])}"),
    ("G31", "`bo_qua` đòi đúng nhãn tiền đề, không nhận tiền tố", giu, "trong", trong_bo_qua, kq(8, err=[ly_bo("kiem-merge", ["K6"], "K2")])),
    ("G32", "nhãn của cổng kia; thứ tự hai bước của `dong()`", giu, "trong", trong_cheo_cong,
     f"{kq(8, err=[ly_ngoai('kiem-dong-wp', 'K1 hiệu lực M10: đỏ')])} || {kq(8, err=[ly_so('kiem-merge', KE_D, KE_M)])} || "
     f"{kq(8, err=[ly_ngoai('kiem-merge', 'D9 x', sau_dong=True)])}"),
    ("G33", "`_dk` với tên mà phần trước dấu cách có `:` ở cuối", db(DK0, '    _dk("K0: đầu vào neo", k0, thieu)\n'), "dat", merge(), (["MERGE"], [])),
    ("G34", "tiền đề đỏ mà chốt con đã được xét: `bo_qua` không ghi lại nhãn", giu, "trong", trong_bo_qua_da_xet,
     f"{kq('ok')} | {['K0', 'K1', 'K2', 'K2b', 'K3', 'K4', 'K6', 'K7', 'K5']}"),
    ("G35", "`xet` nhận một nhãn hai lần trong một lời gọi", giu, "trong", trong_xet_trung, kq(8, err=[ly_so("kiem-dong-wp", KE_D + ["D1"], KE_D)])),
    ("G36", "dòng thiếu không phải `str`", giu, "trong", trong_khong_str,
     f"{kq(8, err=[ly_ngoai('kiem-dong-wp', '12345')])} || {kq(8, err=[ly_ngoai('kiem-dong-wp', '12345', sau_dong=True)])}"),
]
CHOT_DOI_CHUNG = [t[0] for t in TINH_HUONG if t[3] in ("dat", "thieu", "trong")]

# (mệnh đề bị gỡ, phép sửa trên bản đã áp, các tình huống phải đổi màu); mã S01… đánh theo thứ tự
_DOT_BIEN = [
    ("kiem-merge không gọi `dong()`", db(DONG_M, "    for x in ra:\n"), ("G09", "G10", "G12", "G23", "G25")),
    ("kiem-dong-wp không gọi `dong()`", db(DONG_D, DONG_D.replace("    thieu.dong()\n", "", 1)), ("G13", "G20")),
    ("`dong()` thấy sổ lệch mà không dừng", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            print(f"{self.lenh}: sổ chốt'),
     ("G09", "G10", "G12", "G13", "G23", "G25", "G32", "G35")),
    ("`dong()` so tập hợp, không đếm số lần", db(SO_SANH, "        if set(self.so) != set(CHOT_CONG[self.lenh]):\n"), ("G12", "G35")),
    ("`dong()` chỉ đòi sổ nằm trong bản kê", db(SO_SANH, "        if not set(self.so) <= set(CHOT_CONG[self.lenh]) or len(self.so) != len(set(self.so)):\n"),
     ("G10", "G13", "G25")),
    ("`dong()` chỉ đòi bản kê nằm trong sổ", db(SO_SANH, "        if not set(CHOT_CONG[self.lenh]) <= set(self.so) or len(self.so) != len(set(self.so)):\n"),
     ("G09", "G23")),
    ("`append` không kiểm nhãn của dòng thiếu", db(KIEM_NHAN, "        if False:\n"), ("G15", "G16", "G27", "G30", "G32", "G36")),
    ("`extend` không đi qua `append`", db("        for dong in ds:\n            self.append(dong)\n", "        super().extend(ds)\n"), ("G16",)),
    ("`_dk` không ghi nhãn vào sổ", db(GHI_DK + "        thieu.xet(_nhan_dong(ten))\n", ""), ("G01", "G33", "G03", "G04", "G05", "G24")),
    ("K5 bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K3", "K5")\n', ""), ("G03",)),
    ("K6 bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K1", "K6")\n', ""), ("G04",)),
    ("K2b bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("K2", "K2b")\n', ""), ("G05",)),
    ("D2, D3, D4, D2b bị bỏ qua mà không ghi sổ", db('    thieu.bo_qua("D1", "D2", "D3", "D4", "D2b")\n', ""), ("G06",)),
    ("D1 không ghi sổ", db('    thieu.xet("D1")\n', ""), ("G02", "G06", "G07", "G08", "G26")),
    ("D2, D3, D4 không ghi sổ", db('        thieu.xet("D2", "D3", "D4")\n', ""), ("G02", "G07", "G08", "G26")),
    ("D2b không ghi sổ", db(XET_D2B, ""), ("G02", "G07", "G08", "G26")),
    ("cổng dừng `rc` khác 8 khi sổ lệch", db('            _die(RC_STATE, f"{self.lenh}: sổ chốt', '            _die(RC_GATE, f"{self.lenh}: sổ chốt'), ("G09", "G13", "G32", "G35")),
    ("`append` từ chối cả dòng mang nhãn đã đăng ký", db(KIEM_NHAN, "        if dong not in CHOT_CONG[self.lenh]:\n"),
     ("G03", "G04", "G05", "G06", "G07", "G08", "G24")),
    ("bỏ qua mà không đòi dòng thiếu của chốt tiền đề", db(TIEN_DE, "        if (chua := [n for n in nhan if n not in self.so]) and False:\n"),
     ("G11", "G14", "G17", "G18", "G19", "G31")),
    ("bỏ qua chỉ đòi CÓ dòng thiếu, không đòi đúng nhãn tiền đề", db(TIEN_DE, TIEN_DE.replace("tien_de not in map(_nhan_dong, self)", "not self")),
     ("G21", "G31")),
    ("`dong()` không kiểm lại nhãn của các dòng thiếu", db(KIEM_LAI, "        if la := []:\n"), ("G20", "G30", "G32", "G36")),
    ("cổng dừng sai mã kèm lý do giả", db(XET_D2B, XET_D2B + '    if any("D" + str(9) + " " in getattr(k, "co_consts", ()) for k in _d2b.__code__.co_consts):\n        _die(RC_ARG, "ngoài bản kê")\n'),
     ("G16",)),
    ("kiem-merge không in dòng kết quả", db(BANNER_M, ""), ("G01", "G33",)),
    ("`_dk` chỉ ghi sổ khi có nhãn", db(GHI_DK, "    if ten:\n"), ("G23",)),
    ("kiem-merge in dòng LAN_G5 trước khi đóng sổ", db(IN_RA, "    for x in ra:\n        print(x)\n    thieu.dong()\n"), ("G25",)),
    ("kiem-merge không in dòng LAN_G5", db(IN_RA, "    thieu.dong()\n    for x in ra:\n        pass\n"), ("G24",)),
    ("`dong()` in thêm một dòng chẩn đoán ra stderr", db("    def dong(self) -> None:\n", '    def dong(self) -> None:\n        print("chẩn đoán phụ", file=sys.stderr)\n'),
     ("G01", "G33", "G02", "G03", "G04", "G05", "G06", "G07", "G08", "G24", "G26", "G30", "G32", "G34", "G35", "G36")),
    ("kiem-merge in SHA khác head", db(BANNER_M, '    print(f"ĐỦ ĐIỀU KIỆN MERGE trên {a.base}")\n'), ("G01", "G33",)),
    ("kiem-dong-wp in SHA khác merge commit", db(BANNER_D, BANNER_D.replace("bb['merge_commit']", "bb['head_da_review']")), ("G02", "G26")),
    ("mất dòng `D2b ĐẠT` khi miễn", db('    if not vp:\n        print(f"D2b ĐẠT', '    if not vp and passed:\n        print(f"D2b ĐẠT'), ("G26",)),
    ("bỏ qua K2b không đòi tiền đề K2", db(TIEN_DE, TIEN_DE.replace("and tien_de not in", 'and tien_de != "K2" and tien_de not in')), ("G11", "G31")),
    ("nhãn của dòng thiếu bỏ thêm dấu `?` và `!`", db('dong.split(" ")[0].rstrip(":")', 'dong.split(" ")[0].rstrip(":!?")'), ("G27",)),
    ("`_d2b` ghi lên danh sách thường một dòng thay cho sổ", db(XET_D2B, '    getattr(thieu, "xet", lambda *n: thieu.append("D2b chưa xét"))("D2b")\n'),
     ("G22",)),
    ("`_d2b` đổi dòng lý do khi phép kiểm ném", db('_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex!r}")', '_die(RC_STATE, f"KHÔNG ĐO ĐƯỢC: D2b {ex}")'), ("G28",)),
    ("`append` bỏ cắt 80 ký tự", db('_die(RC_STATE, f"{self.lenh}: dòng thiếu mang nhãn ngoài bản kê: {str(dong)[:80]!r}")',
                                    '_die(RC_STATE, f"{self.lenh}: dòng thiếu mang nhãn ngoài bản kê: {str(dong)!r}")'), ("G30",)),
    ("`dong()` báo phần tử lạ cuối cùng", db("{str(la[0])[:80]!r}", "{str(la[-1])[:80]!r}"), ("G30",)),
    ("`_nhan_dong` ép mọi thứ về `str`", db('return dong.split(" ")[0].rstrip(":") if isinstance(dong, str) else None', 'return str(dong).split(" ")[0].rstrip(":")'), ("G29",)),
    ("`_nhan_dong` cắt `:` ở cả hai đầu", db('dong.split(" ")[0].rstrip(":")', 'dong.split(" ")[0].strip(":")'), ("G29",)),
    ("`_nhan_dong` tách theo mọi khoảng trắng", db('dong.split(" ")[0].rstrip(":")', '(dong.split() or [""])[0].rstrip(":")'), ("G29",)),
    ("`bo_qua` nhận nhãn có tiền tố là tiền đề", db(TIEN_DE, "        if (chua := [n for n in nhan if n not in self.so]) and not any(str(d).startswith(tien_de) for d in self):\n"),
     ("G31",)),
    ("`append` nhận nhãn của cả hai cổng", db(KIEM_NHAN, "        if _nhan_dong(dong) not in sum(CHOT_CONG.values(), ()):\n"), ("G32",)),
    ("`dong()` kiểm sổ trước, nhãn dòng sau", db(KIEM_LAI, "        if sorted(self.so) != sorted(CHOT_CONG[self.lenh]):\n"
                                                         "            _die(RC_STATE, f\"{self.lenh}: sổ chốt {sorted(self.so)} khác bản kê {sorted(CHOT_CONG[self.lenh])}\")\n" + KIEM_LAI),
     ("G32",)),
    ("`dong()` so với bản kê của BẤT KỲ cổng nào", db(SO_SANH, "        if sorted(self.so) not in [sorted(x) for x in CHOT_CONG.values()]:\n"), ("G32",)),
    ("`dong()` bỏ cắt 80 ký tự", db("{str(la[0])[:80]!r}", "{str(la[0])!r}"), ("G30",)),
    ("`_dk` ghi phần trước dấu cách mà không bỏ `:`", db("        thieu.xet(_nhan_dong(ten))\n", '        thieu.xet(ten.split(" ")[0])\n'), ("G33",)),
    ("`bo_qua` ghi lại nhãn đã xét khi tiền đề đỏ", db("        self.so.extend(chua)\n", "        self.so.extend(nhan if tien_de in map(_nhan_dong, self) else chua)\n"),
     ("G34",)),
    ("`xet` bỏ nhãn trùng trong một lời gọi", db("        self.so.extend(nhan)\n", "        self.so.extend(dict.fromkeys(nhan))\n"), ("G35",)),
    ("`_nhan_dong` chỉ bỏ MỘT dấu `:` ở cuối", db('dong.split(" ")[0].rstrip(":")', 'dong.split(" ")[0].removesuffix(":")'), ("G29",)),
    ("`_d2b` in một dòng `D2b ĐẠT` giả ra stdout khi phép kiểm ném", db(D2B_DIE, 'print("D2b ĐẠT giả") or ' + D2B_DIE), ("G28",)),
    ("`_d2b` ghi lý do kèm dòng trống, khoảng trắng thừa, thiếu xuống dòng cuối",
     db(D2B_DIE, '(sys.stderr.write(f"\\n\\n   KHÔNG ĐO ĐƯỢC: D2b {ex!r}   "), sys.exit(RC_STATE))'), ("G28",)),
]
DOT_BIEN = [(f"S{i:02d}", *x) for i, x in enumerate(_DOT_BIEN, 1)]

# (mã, phép làm hỏng sổ chốt KHÔNG bắt, lý do)
GIOI_HAN = [
    ("X01", "K5 chạy cả khi K3 đỏ", db(K5_DK, "    if True:\n"),
     "sổ chỉ đòi mỗi nhãn được xét hoặc bỏ qua đúng một lần; chốt chạy thừa vẫn là một lần xét"),
    ("X02", "dòng thiếu của D2 mang nhãn D1 (nhãn đã đăng ký, sai chốt)", db(DONG_D2, '        thieu.append("D1 chưa land:'),
     "sổ kiểm nhãn thuộc bản kê, không kiểm nhãn có đúng chốt đã ghi dòng; đối chứng G07 đổi màu nhờ hợp đồng stderr, không nhờ sổ"),
    ("X03", "D4 được xét mà phép kiểm bên trong bị tắt", db('        if not (ls.get("lease_id") == bb["lease_cuoi"]', '        if False and not (ls.get("lease_id") == bb["lease_cuoi"]'),
     "sổ ghi việc XÉT, không ghi nội dung phép kiểm"),
    ("X04", "mô tả của K2 đổi khác `CI`: điều kiện `startswith(\"K2 CI\")` của K2b không còn khớp, K2b chạy thừa khi K2 đỏ",
     db('_dk("K2 CI",', '_dk("K2 kiem-ci",'),
     "giống X01: chốt chạy thừa vẫn là một lần xét; điều kiện chạy của K2b là mã nền đọc cả phần mô tả, không đọc nhãn (giới hạn G12)"),
    ("X05", "thông báo nhãn ngoài bản kê bỏ `str(…)`: phần tử không phải `str` làm cổng sập thay vì dừng rc 8",
     db("{str(dong)[:80]!r}", "{dong[:80]!r}", "{str(la[0])[:80]!r}", "{la[0][:80]!r}"),
     "sập là TÍN DỤNG GIẢ theo luật phân hạng (mục 8.3), nên không đột biến nào giết được phép làm hỏng chỉ đổi dừng sạch thành sập; "
     "G36 sập dưới biến thể này. Cổng vẫn chặn (rc 1). Không đường nào của nền ghi phần tử không phải `str`"),
    ("X06", "`_d2b` ghi sổ mà không kiểm kiểu của danh sách: danh sách thường làm `_d2b` sập", db(XET_D2B, '    thieu.xet("D2b")\n'),
     "như X05: chỉ đổi đường chạy sạch thành sập (G22 sập dưới biến thể này); `_d2b` chỉ có một nơi gọi và nơi ấy truyền sổ"),
]


def mo_rong(ky, ng):
    bb = ng.get("bb") or {}
    nguon, mien = bb.get("gate_output_nguon") or {}, bb.get("gate_output_mien") or {}
    return {"MERGE": lambda: f"ĐỦ ĐIỀU KIỆN MERGE trên {ng['h']}",
            "DONG": lambda: f"ĐÓNG ĐƯỢC WP {bb['packet']} — merge {bb['merge_commit']}",
            "D2B_DAT": lambda: f"D2b ĐẠT {nguon['tep']}@{nguon['oid']}",
            "D2B_MIEN": lambda: f"D2b ĐẠT mien {mien['readback_thu_muc']}@{mien['oid']}"}.get(ky, lambda: ky)()


def dong_cua(b):
    """Mọi dòng của một kênh, kể cả dòng rỗng. Kênh khác rỗng mà không kết thúc bằng ký tự xuống dòng thì thêm một phần tử đánh dấu,
    để `b"x"` và `b"x\n"` không bị coi là một."""
    t = b.decode("utf-8", "replace").split("\n")
    return t[:-1] if t[-1] == "" else t + ["<thiếu ký tự xuống dòng cuối>"]


def cham(T, th, script, tmp):
    """Hợp đồng chấm duy nhất: trả ("dat" | "do" | "sap", mô tả) của một tình huống trên `script` (đã mang phép làm hỏng nếu có)."""
    _, _, _, loai, fx, hd = th
    tmp.mkdir(parents=True)
    if loai == "trong":
        try:
            kq = fx(T, script)
        except BaseException as ex:  # noqa: BLE001 — ngoại lệ ngoài dự kiến là SẬP, không phải đổi màu
            return "sap", f"SẬP · {type(ex).__name__}: {str(ex)[:160]}"
        return ("dat" if kq == hd else "do"), f"kết quả={kq!r}"
    ng = {}
    rc, o, e = fx(T, T.Ctx(script, tmp), ng)
    ra = dong_cua(o)
    loi = ["THIẾU " + d[len("  THIẾU  "):].split(" ")[0].rstrip(":") if d.startswith("  THIẾU  ") else d for d in dong_cua(e)]
    mo_ta = f"rc={rc}; stdout={[d[:90] for d in ra]}; stderr={[d[:120] for d in loi]}"
    if T._co_banner(o) or T._co_banner(e) or rc not in RC_HOP_LE:
        return "sap", "SẬP · " + mo_ta
    try:
        ra_doi = [mo_rong(k, ng) for k in hd[0]]
    except KeyError as ex:
        return "do", f"ngữ cảnh fixture thiếu {ex} · " + mo_ta
    if loai == "rc8":
        dat = (rc, ra, loi) == (8, ra_doi, [hd[1]])
    else:
        dat = (rc, ra, loi) == ((0 if loai == "dat" else 12), ra_doi, hd[1])
    return ("dat" if dat else "do"), mo_ta


def in_bang():
    print("| tình huống | mô tả | loại | hợp đồng |\n|---|---|---|---|")
    for ma, mo_ta, _, loai, _, hd in TINH_HUONG:
        doi = (f"`rc=8`; stdout `{hd[0]}`; stderr đúng một dòng `{hd[1]}`" if loai == "rc8"
               else f"kết quả `{hd}`" if loai == "trong"
               else f"`rc={0 if loai == 'dat' else 12}`; stdout `{hd[0]}`; stderr `{hd[1]}`")
        print(f"| {ma} | {mo_ta} | {loai} | {doi} |")
    print()
    print("| đột biến | mệnh đề bị gỡ | tình huống đích |\n|---|---|---|")
    for ma, mo_ta, _, dich in DOT_BIEN:
        print(f"| {ma} | {mo_ta} | {' '.join(dich)} |")
    print()
    print("| biến thể | phép làm hỏng sổ KHÔNG bắt | lý do |\n|---|---|---|")
    for ma, mo_ta, _, ly in GIOI_HAN:
        print(f"| {ma} | {mo_ta} | {ly} |")


def kiem_mo_ta():
    """Docstring của tệp này và của `nguyen_mau_ca.py` không được trôi khỏi revision và số đột biến thật (lớp `so-do-troi`)."""
    loi = []
    for tep in (Path(__file__).resolve(), Path(__file__).resolve().parent / "nguyen_mau_ca.py"):
        van = tep.read_text(encoding="utf-8")
        mo_ta = van.split('"""')[1] if van.count('"""') >= 2 else ""
        loi += [f"{tep.name}: docstring ghi `wp1631 r{x}`, revision là {REVISION}" for x in re.findall(r"wp1631 r(\d+)", mo_ta) if int(x) != REVISION]
        loi += [f"{tep.name}: docstring ghi `S01–S{x}`, có {len(DOT_BIEN)} đột biến" for x in re.findall(r"S01–S(\d+)", mo_ta) if int(x) != len(DOT_BIEN)]
        if f"wp1631 r{REVISION}" not in mo_ta:
            loi.append(f"{tep.name}: docstring không ghi `wp1631 r{REVISION}`")
    return loi


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    loi_mo_ta = kiem_mo_ta()
    if sys.argv[1:] == ["--bang"]:
        in_bang()
        for x in loi_mo_ta:
            print(f"LỖI: {x}", file=sys.stderr)
        return 1 if loi_mo_ta else 0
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
        script, tmp = ban(s2)
        try:
            return cham(T, th, script, tmp)
        finally:
            shutil.rmtree(script.parent, ignore_errors=True)  # mỗi lượt dựng kho git riêng: xoá ngay kẻo đầy đĩa

    th_cua = {t[0]: t for t in TINH_HUONG}
    nen, loi = {}, list(loi_mo_ta)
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
        hong = [g for g in CHOT_DOI_CHUNG if g not in dich and chay_tren(s2, th_cua[g])[0] != "dat"]
        giet = []
        for g in dich:
            kq, mt = chay_tren(s2, th_cua[g])
            if kq == "do":
                giet.append(g)
            else:
                loi.append(f"{ma} × {g}: {'SẬP' if kq == 'sap' else 'mỏ neo xung đột' if kq == 'neo' else 'không đổi màu'} · {mt}")
        if hong:
            loi.append(f"{ma}: đối chứng ngoài đích hỏng: {' '.join(hong)}")
        cap += len(giet)
        co_lap += 0 if hong else len(giet)
        print(f"{ma} {mo_ta}: đổi màu {len(giet)}/{len(dich)}: {' '.join(giet) or '—'} · đối chứng ngoài đích: "
              f"{'giữ nguyên' if not hong else 'HỎNG ' + ' '.join(hong)}")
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

#!/usr/bin/env python3
"""Ma trận ca × đột biến của NGUYÊN MẪU wp1610 r2 (bản kê nhãn). Bảng 9a và 9b của đặc tả sinh từ tệp này (`--bang`).

Dùng: ma_tran.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại> [--day-du] [--lenh "<lệnh thật>"]
      ma_tran.py --bang                      in hai bảng Markdown, không chạy gì
Dựng cây "đã làm" = `git archive <nền>` các tệp phạm vi + `ban_ke.patch` (bản kê nhãn và sổ chốt của hai cổng) + sửa help của
kiem-merge, rồi mỗi ca chép cây ấy và đổi đúng một yếu tố.
Kỳ vọng KHÔNG ghi cứng số của nền: tập chốt, số lời khai khớp, số miễn, số nguồn và các lời khai khớp được đo trên cây "đã làm".
Hàm chấm so ĐÚNG TỪNG DÒNG của stdout và stderr (không `strip`, không tìm chuỗi con ở đâu đó trong stderr).
Mặc định: mỗi đột biến chỉ chạy các ca được chỉ định cho nó. `--day-du`: chạy mọi ca dưới mọi đột biến.
`--lenh`: KHÔNG chạy nguyên mẫu và đột biến; chạy `<lệnh thật> --root <cây>` trên từng cây, chấm theo cùng kỳ vọng (N7 của đặc tả).
Một lượt làm nguyên mẫu SẬP (ngoại lệ ngoài hợp đồng) không phải một lần giết.
Mỗi cặp (đột biến, ca) được xếp CÔ LẬP khi đột biến ấy vẫn để cây "đã làm" nguyên trạng xanh; đột biến làm hỏng cả cây "đã làm"
thì mọi ca đều đổi màu, nên cặp của nó chỉ chứng minh được qua ca tích hợp và được in là KHÔNG CÔ LẬP.
Thoát: 0 khi mọi ca đạt và (không có `--lenh`) mọi cặp chỉ định là một lần giết thật, mọi ca và mọi đột biến đều có cặp; 1 khi không;
2 khi không dựng được.
"""
import argparse
import collections
import contextlib
import functools
import ast
import io
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

DAY = Path(__file__).resolve().parent
NM, BAN_KE_PATCH = DAY / "chot_khop_ma.py", DAY / "ban_ke.patch"
# Tệp cổng 7,7 nghìn dòng được phân tích lại ở mỗi lượt chạy; nhớ kết quả theo nguyên văn nguồn (cây chỉ được đọc, không bị sửa).
ast.parse = functools.lru_cache(maxsize=None)(ast.parse)
PL, PRO = ".claude/dev/packet_loop.py", "docs/PROTOCOL_DA_PHIEN.md"
A64 = "docs/adr/0064-nlm-tu-nap-lai-co-dieu-kien-phien-cloud.md"
A67 = "docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md"
CA_MOI = "docs/adr/9999-ca.md"
HK, HD = f"{PL}#help:kiem-merge", f"{PL}#help:kiem-dong-wp"
LENH = {"K": "kiem-merge", "D": "kiem-dong-wp"}
PHAM_VI = [PRO, "docs/adr", ".claude/skills", ".agents/skills", "CLAUDE.md", "AGENTS.md", "CONTEXT.md", PL]


def doc(d, p):
    return (d / p).read_bytes().decode("utf-8")


def ghi(d, p, s):
    (d / p).parent.mkdir(parents=True, exist_ok=True)
    (d / p).write_bytes(s.encode("utf-8"))


def thay(d, p, a, b):
    s = doc(d, p)
    assert s.count(a) == 1, (p, a, s.count(a))
    ghi(d, p, s.replace(a, b))


def them(p, van):
    return lambda d: ghi(d, p, (doc(d, p) if (d / p).is_file() else "# tệp của ca\n") + "\n\n" + van + "\n")


def moi(van):
    return them(CA_MOI, van)


def sua(p, a, b):
    return lambda d: thay(d, p, a, b)


def xoa(p):
    return lambda d: shutil.rmtree(d / p) if (d / p).is_dir() else (d / p).unlink()


def nhieu(*fs):
    return lambda d: [f(d) for f in fs]


def crlf_ca(d):
    (d / CA_MOI).write_bytes((d / CA_MOI).read_bytes().replace(b"\n", b"\r\n"))


def lk(dich, ten, thu_muc=False):
    return lambda d: os.symlink(dich, d / ten, target_is_directory=thu_muc)


KE_K = '"kiem-merge": ("K0", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K2b")'
KE_D = '"kiem-dong-wp": ("D1", "D2", "D3", "D4", "D2b")'
KE = "CHOT_CONG = {" + KE_K + ", " + KE_D + "}\n"
APK = 'q = sub.add_parser("kiem-merge", '
SDK = "    q.set_defaults(fn=cmd_kiem_merge)\n"
HELP_K = "(K0–K7 và K2b, không state)"
HELP_D = "(D1–D4 + D2b #1236, không state)"
# Mọi cặp yếu tố của dải (dấu nối × dấu huyền × khoảng trắng × hậu tố × chữ cái) và của liệt kê nối bằng một loại dấu
# (dấu nối × dấu huyền × hậu tố × chữ cái); hai lời khai cuối chỉ ghim việc trộn dấu nối ở dạng trần.
TO_HOP = ("`D1` - `D3b`", "`D1` — `D3b`", "`D1` đến `D3b`", "`D1`/`D2b`/`D3`", "`D1` và `D2b` và `D3`", "K0, K1/K2 và K3", "K4, K5 và K6")


def _khoa(nhan):
    m = re.fullmatch(r"[A-Z]([0-9]+)([a-z]?)", nhan)
    return (int(m.group(1)), m.group(2))


def in_tap(tap):
    return "[" + ", ".join(sorted(tap, key=_khoa)) + "]"


def _chu(nv):
    return re.search(r"[KD]", nv).group(0)


# ---- kỳ vọng. Mỗi hàm dựng dòng nhận (B, tập chốt ghi đè hoặc None) và trả ĐÚNG MỘT dòng stderr.
def r2(nv, nguon=CA_MOI, lan=1):
    return lambda B, tap=None: f"  LỆCH  R2 {nguon}: `{nv}` ({lan} lần) không bằng tập chốt của mã {in_tap(tap or B['tap'][_chu(nv)])} và không có trong bảng miễn"


def r3(nguon, nv, khai, do_duoc):
    return lambda B, tap=None: f"  LỆCH  R3 bảng miễn: {nguon}: `{nv}` khai {khai} lần, đo được {do_duoc}"


def r5(nguon, chu):
    return lambda B, tap=None: f"  LỆCH  R5 {nguon}: không có lời khai nào khớp tập chốt của {LENH[chu]} {in_tap(tap or B['tap'][chu])}"


def do(*dong):
    return ("do", dong)


def mot(nv, nguon=CA_MOI):
    return do(r2(nv, nguon))


def kdd(ly_do):
    return ("kdd", ly_do)


def lech(chu, tap_moi):
    return ("lech", chu, tuple(tap_moi))


def xanh(k=0, dd=0, nguon=0):
    return ("xanh", k, dd, nguon)


def ke(a, b):
    return sua(PL, a, b)


# (luật, mô tả, phép đổi, kỳ vọng, các đột biến PHẢI giết ca này). Mã ca C01… gán theo thứ tự.
CA = [
    # ---- R1: không đo được
    ("R1", "tệp cổng vắng", xoa(PL), kdd("FileNotFoundError"), ("kdd_thanh_sach",)),
    ("R1", "tệp cổng lỗi cú pháp", them(PL, "def (:"), kdd("SyntaxError"), ("kdd_thanh_sach",)),
    ("R1", "tệp cổng không phải UTF-8", lambda d: (d / PL).write_bytes(b"\xff\xfe" + (d / PL).read_bytes()), kdd("UnicodeDecodeError"), ("kdd_thanh_sach",)),
    ("R1", "add_parser của kiem-merge vắng", sua(PL, APK, 'q = sub.add_parser("kiem-merge-x", '), kdd("thiếu add_parser của một cổng"), ("thieu_add_parser",)),
    ("R1", "hai add_parser cho kiem-merge", sua(PL, SDK, SDK + '    q = sub.add_parser("kiem-merge", help="x")\n'), kdd("add_parser của kiem-merge trùng"), ("trung_add_parser",)),
    ("R1", "help của kiem-merge không phải chuỗi hằng", sua(PL, HELP_K + '")', HELP_K + '" + str(1))'), kdd("help của kiem-merge không phải"), ("help_khong_hang",)),
    ("R1", "bản kê vắng (hằng mang tên khác)", ke("CHOT_CONG = {", "CHOT_CONG_X = {"), kdd("phải được gán đúng một lần"), ("ke_vang",)),
    ("R1", "bản kê gán hai lần ở mức module", them(PL, 'CHOT_CONG = {"kiem-merge": ("K0", "K1"), "kiem-dong-wp": ("D1", "D2")}'), kdd("phải được gán đúng một lần"), ("ke_lay_cai_dau",)),
    ("R1", "bản kê bị gán lại trong một hàm", them(PL, "def _doi_ke_wp1610():\n    global CHOT_CONG\n    CHOT_CONG = {}"), kdd("phải được gán đúng một lần"), ("ke_chi_dem_muc_module",)),
    ("R1", "bản kê bị xoá bằng del ở mức module", them(PL, "del CHOT_CONG"), kdd("phải được gán đúng một lần"), ("ke_chi_dem_muc_module",)),
    ("R1", "một hàm trùng tên bản kê", them(PL, "def CHOT_CONG():\n    pass"), kdd("phải được gán đúng một lần"), ("ke_chi_dem_muc_module",)),
    ("R1", "bản kê bị sửa ở mức module qua chỉ số", them(PL, 'CHOT_CONG["kiem-merge"] += ("K8",)'), kdd("được dùng ở ngoài lớp _SoChot"), ("ke_dung_ngoai_so",)),
    ("R1", "lớp sổ không còn đọc bản kê (cổng so với một tập khác)", lambda d: ghi(d, PL, doc(d, PL).replace("CHOT_CONG[self.lenh]", "CHOT_KHAC[self.lenh]")), kdd("phải được đúng một lớp _SoChot"), ("ke_khong_can_so",)),
    ("R1", "bản kê không phải hằng viết thẳng", ke("CHOT_CONG = {" + KE_K + ", " + KE_D + "}", "CHOT_CONG = dict([(" + KE_K.replace(": ", ", ") + "), (" + KE_D.replace(": ", ", ") + ")])"),
     kdd("không phải một hằng viết thẳng"), ("ke_khong_hang",)),
    ("R1", "bản kê có thêm khoá của cổng thứ ba", ke(KE_D + "}", KE_D + ', "kiem-x": ("X1", "X2")}'), kdd("đúng các khoá"), ("ke_thua_khoa",)),
    ("R1", "giá trị của bản kê là một set", ke('("D1", "D2", "D3", "D4", "D2b")}', '{"D1", "D2", "D3", "D4", "D2b"}}'), kdd("phải là dãy chuỗi"), ("ke_nhan_moi_kieu",)),
    ("R1", "nhãn sai dạng trong bản kê (`K8:`)", ke('"K7", "K2b")', '"K7", "K2b", "K8:")'), kdd("không phải nhãn"), ("ke_nhan_sai_dang",)),
    ("R1", "nhãn khác chữ cái trong bản kê (`M9`)", ke('"K7", "K2b")', '"K7", "K2b", "M9")'), kdd("không mang chữ cái K"), ("ke_chu_cai",)),
    ("R1", "hai nhãn cùng giá trị trong bản kê (`K0`, `K00`)", ke('"K7", "K2b")', '"K7", "K2b", "K00")'), kdd("hai nhãn cùng giá trị"), ("ke_trung_gia_tri",)),
    ("R1", "cổng D còn một nhãn trong bản kê", ke('("D1", "D2", "D3", "D4", "D2b")}', '("D1",)}'), kdd("dưới hai nhãn"), ("ke_duoi_hai",)),
    # ---- R1: bản kê đổi, văn bản đứng yên ⇒ mọi lời khai của cổng ấy thành lệch
    ("R1", "thêm K10 vào bản kê", ke('"K7", "K2b")', '"K7", "K2b", "K10")'), lech("K", ("K0", "K1", "K2", "K2b", "K3", "K4", "K5", "K6", "K7", "K10")), ("tap_ghi_cung", "in_tap_theo_chuoi")),
    ("R1", "bớt D2b khỏi bản kê", ke('"D3", "D4", "D2b")}', '"D3", "D4")}'), lech("D", ("D1", "D2", "D3", "D4")), ("tap_ghi_cung",)),
    # ---- R1: xanh
    ("R1", "bản kê dùng list thay tuple", ke('("D1", "D2", "D3", "D4", "D2b")}', '["D1", "D2", "D3", "D4", "D2b"]}'), xanh(), ("ke_chi_tuple",)),
    ("R1", "nhãn của bản kê có số 0 đứng đầu (`K02b`)", ke('"K7", "K2b")', '"K7", "K02b")'), xanh(), ("ke_giu_nguyen_chu",)),
    # ---- R2: đỏ; mỗi ca viết vào một tệp ADR mới
    ("R2", "dải thiếu chốt hậu tố", moi("Thử: K0–K7 là đủ."), mot("K0–K7"), ("so_tap_con", "bo_gach_en")),
    ("R2", "phần kèm sai", moi("Thử: K0–K7 và K2c."), mot("K0–K7 và K2c"), ("kem_bo_va",)),
    ("R2", "nối bằng `-`", moi("Thử: K0-K6."), mot("K0-K6"), ("bo_gach_tru",)),
    ("R2", "nối bằng `—`", moi("Thử: K0—K6."), mot("K0—K6"), ("bo_gach_em",)),
    ("R2", "gạch có khoảng trắng hai bên", moi("Thử: K0 – K6."), mot("K0 – K6"), ("gach_khong_khoang",)),
    ("R2", "nối bằng `đến`", moi("Thử: K0 đến K6."), mot("K0 đến K6"), ("bo_den",)),
    ("R2", "đầu mút bọc dấu huyền", moi("Thử: `K0`–`K6`."), mot("`K0`–`K6`"), ("bo_boc_huyen",)),
    ("R2", "dải rộng quá 99", moi("Thử: K0–K500."), mot("K0–K500"), ("dai_rong_bo_qua",)),
    ("R2", "đầu mút mang hậu tố", moi("Thử: K0–K7b."), mot("K0–K7b"), ("mut_khong_hau_to",)),
    ("R2", "liệt kê thiếu, nối bằng `,`", moi("Thử: K0, K1, K2, K3 thôi."), mot("K0, K1, K2, K3"), ("lk_bo_phay",)),
    ("R2", "liệt kê thiếu, nối bằng `/`", moi("Thử: K0/K1/K2 thôi."), mot("K0/K1/K2"), ("lk_bo_gach_cheo",)),
    ("R2", "liệt kê thiếu, nối bằng `và`", moi("Thử: K0 và K1 và K2 thôi."), mot("K0 và K1 và K2"), ("lk_bo_va",)),
    ("R2", "liệt kê trộn hai chữ cái", moi("Thử: K0, K1, K2, D1, D2, D3 thôi."), do(r2("K0, K1, K2"), r2("D1, D2, D3")), ("lk_khong_cat_chu",)),
    ("R2", "dải lạ `D1–D7` ở tệp không có dòng miễn", moi("Các quyết định D1–D7."), mot("D1–D7"), ("mien_bo_duong_dan",)),
    ("R2", "dải lệch bị ngắt dòng, in nguyên văn đã gộp", moi("Thử: K0 đến\n   K6 nhé."), mot("K0 đến K6"), ("khong_gop_khoang",)),
    ("R2", "dải và phần kèm ở hai đoạn", moi("Thử: K0–K7\n\nvà K2b."), mot("K0–K7"), ("dong_trong_khong_cat",)),
    ("R2", "dải và phần kèm ở hai đoạn, tệp của ca dùng CRLF", nhieu(moi("Thử: K0–K7\n\nvà K2b."), crlf_ca), mot("K0–K7"), ("cr_khong_la_trong",)),
    ("R2", "dải ở tiêu đề, phần kèm ở dòng ngay dưới", moi("## Thử K0–K7\nvà K2b."), mot("K0–K7"), ("tieu_de_khong_khoi",)),
    ("R2", "dải lệch trong khối rào mã", moi("```\nThử: K0–K7\n```"), mot("K0–K7"), ("bo_rao_ma",)),
    ("R2", "tệp mở bằng BOM, dải ở tiêu đề đầu tệp", lambda d: (d / CA_MOI).write_bytes(b"\xef\xbb\xbf" + "# Thử K0–K7\nvà K2b.\n".encode("utf-8")), mot("K0–K7"), ("khong_bo_bom",)),
    ("R2", "đúng nhưng phần kèm trong ngoặc (G9)", moi("Thử: K0–K7 (và K2b)."), mot("K0–K7"), ("kem_mo_ngoac",)),
    ("R2", "cùng một lời khai lệch hai lần trong một nguồn", moi("Thử: K0–K7 một.\n\nLại: K0–K7 hai."), do(r2("K0–K7", lan=2)), ("r2_bo_so_lan",)),
    ("R2", "liệt kê có nhãn bọc dấu huyền", moi("Thử: `K0`, `K1`, `K2`, `K3`."), mot("`K0`, `K1`, `K2`, `K3`"), ("lk_bo_boc_huyen",)),
    ("R2", "bảy lời khai lệch, mỗi lời khai ghép nhiều yếu tố", moi("\n\n".join(f"Thử: {x} thôi." for x in TO_HOP)), do(*[r2(x) for x in TO_HOP]),
     ("den_khong_huyen", "den_khong_hau_to", "lk_mot_loai_dau", "khoang_khong_huyen", "gach_chi_k", "lk_cheo_khong_huyen", "lk_d_chi_phay")),
    ("R2", "dải có hai đầu mút là link Markdown", moi("Tập chốt là [K0](#k0)–[K6](#k6)."), mot("K0–K6"), ("khong_bo_link",)),
    ("R2", "lời khai K của protocol nằm trong chú thích HTML", lambda d: ghi(d, PRO, doc(d, PRO).replace("K0–K7 và K2b", "<!-- K0–K7 và K2b -->")), do(r5(PRO, "K")), ("khong_bo_chu_thich",)),
    ("R2", "chú thích HTML không đóng", moi("<!-- chưa đóng\n\nThử: K0–K7."), kdd("chú thích HTML không đóng"), ("chu_thich_khong_dong",)),
    # ---- R2: xanh
    ("R2", "dạng chuẩn bị ngắt dòng", moi("Thử: K0–K7\nvà\nK2b."), xanh(k=1, nguon=1), ("khong_gop_kem",)),
    ("R2", "kèm bằng `,`", moi("Thử: K0–K7, K2b."), xanh(k=1, nguon=1), ("kem_bo_phay",)),
    ("R2", "kèm bằng `+`", moi("Thử: K0–K7 + K2b."), xanh(k=1, nguon=1), ("kem_bo_cong",)),
    ("R2", "nhãn khác chữ cái đứng sau không vào phần kèm", moi("Thử: K0–K7 và K2b và D5."), xanh(k=1, nguon=1), ("kem_khac_chu",)),
    ("R2", "liệt kê đủ chín nhãn", moi("Thử: K0, K1, K2, K2b, K3, K4, K5, K6, K7."), xanh(k=1, nguon=1), ("bo_liet_ke",)),
    ("R2", "nhãn lẻ và nhóm hai nhãn", moi("K5 chỉ khi K3 không đỏ. K2, K2b cùng đọc CI."), xanh(nguon=1), ("lk_tu_hai",)),
    ("R2", "trích dẫn bị ngắt dòng", moi("> Thử: K0–K7\n> và K2b."), xanh(k=1, nguon=1), ("khong_bo_trich",)),
    ("R2", "chuỗi dính chữ ở bên trái không phải nhãn", moi("Gói SDK0–K7 và K2b của việc khác."), xanh(nguon=1), ("bo_bien_trai",)),
    ("R2", "chuỗi dính chữ ở bên phải không phải dải", moi("Mã D1–D4x9 của việc khác."), xanh(nguon=1), ("bo_bien_phai",)),
    ("R2", "hai đầu mút khác chữ cái", moi("Từ K0–D4 không phải dải."), xanh(nguon=1), ("mut_khac_chu",)),
    ("R2", "số đầu không nhỏ hơn số cuối", moi("Ngược: K7–K0."), xanh(nguon=1), ("khong_doi_tang",)),
    ("R2", "nhãn thuộc dải không vào liệt kê", moi("Thử: K1, K2, K0–K7 và K2b."), xanh(k=1, nguon=1), ("dai_vao_liet_ke",)),
    ("R2", "dòng mở bằng `#` không kèm dấu cách không phải tiêu đề", moi("#1462 thêm K0–K7\nvà K2b."), xanh(k=1, nguon=1), ("moi_thang_la_tieu_de",)),
    ("R2", "nhãn cuối dòng và mục danh sách kế tiếp", moi("xem K3\n- K5 nói sau"), xanh(nguon=1), ("ds_khong_khoi",)),
    ("R2", "dạng chuẩn của cổng D", moi("Thử: D1–D4 và D2b."), xanh(dd=1, nguon=1), ("khong_gop_kem",)),
    ("R2", "dải lệch nằm trong chú thích HTML", moi("Nháp: <!-- K0–K7 là đủ -->."), xanh(nguon=1), ("khong_bo_chu_thich",)),
    ("R2", "dải lệch trong chú thích HTML nhiều dòng", moi("<!-- nháp\nK0–K7\nhết -->"), xanh(nguon=1), ("chu_thich_mot_dong",)),
    ("R2", "chú thích HTML nằm trong khối rào mã cũng bị bỏ", moi("```\n<!-- K0–K7 -->\n```"), xanh(nguon=1), ("chu_thich_ngoai_rao",)),
    ("R2", "nhãn nằm trong đích của link không phải lời khai", moi("Xem [tệp này](ghi-chu/K0–K7.md)."), xanh(nguon=1), ("khong_bo_link",)),
    ("R2", "nhãn dài hơn bốn chữ số không phải nhãn", moi("Thử: K10000–K10007."), xanh(nguon=1), ("so_khong_gioi_han",)),
    # ---- R3
    ("R3", "mục miễn không còn gì để miễn", sua(A64, "D1–D3", "các quyết định"), do(r3(A64, "D1–D3", 1, 0)), ("mien_khong_bao_chet",)),
    ("R3", "vượt số lần của mục miễn", them(A67, "Thử: K0–K7 lần hai."), do(r3(A67, "K0–K7", 1, 2)), ("mien_khong_bao_vuot",)),
    ("R3", "dải được miễn trở thành tập đúng của cổng thì vẫn là miễn", ke('("D1", "D2", "D3", "D4", "D2b")}', '("D1", "D2", "D3")}'), lech("D", ("D1", "D2", "D3")), ("mien_chi_tinh_lech",)),
    # ---- R4
    ("R4", "protocol vắng", xoa(PRO), kdd("thiếu docs/PROTOCOL_DA_PHIEN.md"), ("thieu_proto_bo_qua",)),
    ("R4", "docs/adr vắng", xoa("docs/adr"), kdd("thiếu docs/adr/"), ("thieu_adr_bo_qua",)),
    ("R4", "tệp phạm vi không phải UTF-8", lambda d: (d / "CONTEXT.md").write_bytes((d / "CONTEXT.md").read_bytes() + b"\xff\n"), kdd("CONTEXT.md: UnicodeDecodeError"), ("utf8_thay_ky_tu",)),
    ("R4", "AGENTS.md là thư mục", nhieu(xoa("AGENTS.md"), lambda d: (d / "AGENTS.md").mkdir()), kdd("AGENTS.md: có mặt nhưng không phải tệp thường"), ("goc_chi_lay_tep",)),
    ("R4", "CONTEXT.md là symlink tới AGENTS.md", nhieu(xoa("CONTEXT.md"), lk("AGENTS.md", "CONTEXT.md")), kdd("CONTEXT.md: là symlink"), ("symlink_tep_duoc_nhan",)),
    ("R4", "thư mục con của docs/adr là symlink", nhieu(them("ngoai/x.md", "Thử: K0–K7."), lk("../../ngoai", "docs/adr/lk", True)), kdd("docs/adr/lk: là symlink"), ("symlink_thu_muc_bo_qua",)),
    ("R4", "tên tệp ADR có ký tự xuống dòng", them("docs/adr/x\ny.md", "Thử: K0–K7."), kdd("ký tự điều khiển"), ("ten_co_ky_tu_dieu_khien",)),
    ("R4", "gốc .claude/skills", them(".claude/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".claude/skills/x/SKILL.md"), ("khong_quet_claude_skills",)),
    ("R4", "gốc .agents/skills", them(".agents/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".agents/skills/x/SKILL.md"), ("khong_quet_agents_skills",)),
    ("R4", "CLAUDE.md", them("CLAUDE.md", "Thử: K0–K7."), mot("K0–K7", "CLAUDE.md"), ("khong_quet_claude_md",)),
    ("R4", "AGENTS.md", them("AGENTS.md", "Thử: K0–K7."), mot("K0–K7", "AGENTS.md"), ("khong_quet_agents_md",)),
    ("R4", "CONTEXT.md", them("CONTEXT.md", "Thử: K0–K7."), mot("K0–K7", "CONTEXT.md"), ("khong_quet_context_md",)),
    ("R4", "thư mục con của docs/adr", them("docs/adr/con/x.md", "Thử: K0–K7."), mot("K0–K7", "docs/adr/con/x.md"), ("adr_khong_de_quy",)),
    ("R4", "ADR nằm sâu bốn tầng thư mục", them("docs/adr/a/b/c/d/thu.md", "Thử: K0–K7."), mot("K0–K7", "docs/adr/a/b/c/d/thu.md"), ("adr_ba_tang",)),
    ("R4", "tên tệp ADR không phải ASCII", them("docs/adr/đối-chiếu.md", "Thử: K0–K7."), mot("K0–K7", "docs/adr/đối-chiếu.md"), ("adr_chi_ascii",)),
    ("R4", "ngoài phạm vi: ops/", them("ops/x.md", "Thử: K0–K7."), xanh(), ("quet_ca_ops",)),
    ("R4", "ngoài phạm vi: docs/ ngoài protocol và adr", them("docs/x.md", "Thử: K0–K7."), xanh(), ("quet_ca_docs",)),
    ("R4", "tệp tuỳ chọn AGENTS.md vắng", xoa("AGENTS.md"), xanh(nguon=-1), ("goc_bat_buoc",)),
    # ---- R5
    ("R5", "help kiem-merge không còn lời khai", sua(PL, HELP_K, "(không state)"), do(r5(HK, "K")), ("bo_r5_help",)),
    ("R5", "help kiem-dong-wp thiếu D2b", sua(PL, HELP_D, "(D1–D4 #1236, không state)"), do(r2("D1–D4", HD), r5(HD, "D")), ("bo_r5_help",)),
    ("R5", "protocol không còn lời khai D", sua(PRO, "D1–D4 và D2b", "các chốt D"), do(r5(PRO, "D")), ("bo_r5_proto",)),
    ("R5", "protocol không còn lời khai K", lambda d: ghi(d, PRO, doc(d, PRO).replace("K0–K7 và K2b", "các chốt K")), do(r5(PRO, "K")), ("bo_r5_proto",)),
    # ---- 8.1: dạng đầu ra
    ("8.1", "một lời khai lệch: stdout rỗng, stderr có đúng dòng lỗi và một dòng tóm tắt", moi("Chỉ có K0–K3 thôi."), mot("K0–K3"), ("lech_in_ca_stdout", "lech_bo_tom_tat", "lech_them_dong")),
    ("8.1", "không đo được: stderr đúng một dòng", them("docs/adr/x\ty.md", "Thử."), kdd("ký tự điều khiển"), ("kdd_them_dong",)),
    # ---- tích hợp
    ("TH", "cây đã làm, nguyên trạng", lambda d: None, xanh(), ("kem_bo_va", "khong_gop_kem", "bo_gach_en", "bo_den", "lk_bo_gach_cheo", "bo_rao_ma", "sach_them_dong")),
]
CA = [(f"C{i:02d}", *c) for i, c in enumerate(CA, 1)]
TH = next(c[0] for c in CA if c[1] == "TH")

RE_TOM = re.compile(r"chot-khop-ma: ([0-9]+) lỗi — kiem-merge [0-9]+ chốt, [0-9]+ lời khai khớp; kiem-dong-wp [0-9]+ chốt, [0-9]+ lời khai khớp; [0-9]+ miễn; [0-9]+ nguồn")


def nen_cua(nm, goc):
    """Đo cây "đã làm" bằng nguyên mẫu: tập chốt, số khớp, số miễn, số nguồn, và số lần của từng lời khai khớp theo (nguồn, nguyên văn)."""
    tap, khop, mien, loi, ct, nguon = nm["kiem"](goc)
    if loi:
        raise SystemExit("cây đã làm không sạch trên nguyên mẫu: đặc tả đã cũ so với nền\n  " + "\n  ".join(loi))
    dem = {c: collections.Counter((ten, nv) for ten, chu, nv, kq in ct if chu == c and kq == "khớp") for c in tap}
    return dict(tap=tap, khop=khop, mien=mien, nguon=nguon, dem=dem)


def dong_mong(ky, B):
    """Các dòng `LỆCH` mà kỳ vọng đòi, đã sắp xếp."""
    if ky[0] == "do":
        return sorted(f(B) for f in ky[1])
    _, chu, tap_moi = ky
    tap = {**B["tap"], chu: frozenset(tap_moi)}
    neo = HK if chu == "K" else HD
    return sorted([r2(nv, ten, lan)(B, tap[chu]) for (ten, nv), lan in B["dem"][chu].items()] + [r5(neo, chu)(B, tap[chu]), r5(PRO, chu)(B, tap[chu])])


def dat(ky, B, rc, out, err):
    """So ĐÚNG TỪNG DÒNG. Không `strip`: khoảng trắng thừa ở luồng phải rỗng, hay một dòng lạ trên stderr, đều là không đạt."""
    if ky[0] == "xanh":
        _, k, dd, nguon = ky
        mong = (f"chot-khop-ma: sạch — kiem-merge {len(B['tap']['K'])} chốt, {B['khop']['K'] + k} lời khai khớp; kiem-dong-wp {len(B['tap']['D'])} chốt, "
                f"{B['khop']['D'] + dd} lời khai khớp; {B['mien']} miễn; {B['nguon'] + nguon} nguồn")
        return rc == 0 and err == "" and out == mong + "\n"
    if rc != 9 or out != "" or not err.endswith("\n"):
        return False
    dong = err[:-1].split("\n")
    if ky[0] == "kdd":
        return len(dong) == 1 and dong[0].startswith("chot-khop-ma: KHÔNG ĐO ĐƯỢC: ") and ky[1] in dong[0]
    mong = dong_mong(ky, B)
    tom = RE_TOM.fullmatch(dong[-1])
    return bool(tom) and int(tom.group(1)) == len(mong) and sorted(dong[:-1]) == mong


def nap(src):
    ns = {"__name__": "nm", "__file__": str(NM)}
    exec(compile(src, "nm.py", "exec"), ns)
    return ns


def chay(src, root):
    """Chạy nguyên mẫu (đã đột biến hay chưa) trong tiến trình này. Trả (rc, stdout, stderr); rc là chuỗi `SẬP:<loại>` khi có ngoại lệ ngoài hợp đồng."""
    out, err, argv = io.StringIO(), io.StringIO(), sys.argv
    out.reconfigure = err.reconfigure = lambda **k: None
    sys.argv = ["nm", "--root", str(root)]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = nap(src)["main"]()
    except SystemExit as ex:
        rc = ex.code
    except Exception as ex:
        rc = f"SẬP:{type(ex).__name__}"
    finally:
        sys.argv = argv
    return rc, out.getvalue(), err.getvalue()


def db(*cap):
    def f(s):
        for a, b in zip(cap[::2], cap[1::2]):
            assert s.count(a) == 1, (a, s.count(a))
            s = s.replace(a, b)
        return s
    return f


QUET = "        for k in khoi_van(van, ten):\n"
GHI_CUNG = '{"kiem-merge": ("K0", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K2b"), "kiem-dong-wp": ("D1", "D2", "D3", "D4", "D2b")}'
DONG_GAN = "    if len(gan) != 1 or len(dung) != 1:\n"
VONG = "        if not a < b:\n            continue\n"
LK = "        if truoc is not None and RE_NOI_LK.fullmatch(khoi, truoc.end(), m.start()) and truoc.group(1) == m.group(1):\n"
WALK = "        cay += [Path(goc) / t for t in tep if t.endswith(\".md\") or (Path(goc) / t).is_symlink()]\n"
IN_LECH = '        for x in loi:\n            print(f"  LỆCH  {x}", file=sys.stderr)\n'
IN_TOM = '        print(f"chot-khop-ma: {len(loi)} lỗi — {tom}; {da_mien} miễn; {so_nguon} nguồn", file=sys.stderr)\n'
IN_KDD = '        print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)\n'
IN_SACH = '    print(f"chot-khop-ma: sạch — {tom}; {da_mien} miễn; {so_nguon} nguồn")\n'

# (khoá, luật, mệnh đề bị gỡ hay bị nới trên nguyên mẫu, phép sửa). Mã đột biến M01… gán theo thứ tự.
DOT_BIEN = [
    ("kdd_thanh_sach", "R1", "không đo được thì trả sạch", db(IN_KDD + "        return RC_ADR", '        print("chot-khop-ma: sạch")\n        return RC_OK')),
    ("thieu_add_parser", "R1", "thiếu add_parser của một cổng thì coi help của nó là đúng", db('        raise KhongDo("thiếu add_parser của một cổng")', '        helps = {**{c[0]: "K0–K7 và K2b" if c[1] == "K" else "D1–D4 và D2b" for c in CONG}, **helps}')),
    ("trung_add_parser", "R1", "add_parser trùng thì lấy cái đầu", db('            raise KhongDo(f"add_parser của {lenh} trùng")', "            continue")),
    ("help_khong_hang", "R1", "help không phải chuỗi hằng thì coi là đúng", db('            raise KhongDo(f"help của {lenh} không phải đúng một chuỗi hằng")', '            h = [ast.Constant("K0–K7 và K2b" if lenh == "kiem-merge" else "D1–D4 và D2b")]')),
    ("ke_vang", "R1", "bản kê vắng thì dùng tập ghi cứng", db(DONG_GAN, "    if dung and (len(gan) != 1 or len(dung) != 1):\n", "        ke = ast.literal_eval(dung[0].value)\n", f"        ke = ast.literal_eval(dung[0].value) if dung else {GHI_CUNG}\n")),
    ("ke_lay_cai_dau", "R1", "nhiều phép gán bản kê thì lấy phép gán đầu", db(DONG_GAN, "    if not dung:\n")),
    ("ke_chi_dem_muc_module", "R1", "chỉ đếm phép gán thường ở mức module, bỏ qua chỗ gắn tên khác", db(DONG_GAN, "    if len(dung) != 1:\n")),
    ("ke_dung_ngoai_so", "R1", "bản kê được dùng ở ngoài lớp sổ vẫn nhận", db("    if any(id(n) not in trong_so for n in doc):", "    if False:")),
    ("ke_khong_can_so", "R1", "không đòi lớp sổ đọc bản kê", db("    if len(so) != 1 or not doc:", "    if False:")),
    ("ke_khong_hang", "R1", "bản kê không phải hằng viết thẳng thì dùng tập ghi cứng", db('        raise KhongDo(f"{BAN_KE} không phải một hằng viết thẳng")', f"        ke = {GHI_CUNG}")),
    ("ke_thua_khoa", "R1", "bản kê được có khoá thừa", db("    if not isinstance(ke, dict) or set(ke) != {c[0] for c in CONG}:", "    if not isinstance(ke, dict) or not set(ke) >= {c[0] for c in CONG}:")),
    ("ke_nhan_moi_kieu", "R1", "giá trị của bản kê nhận mọi kiểu lặp được", db("        if not isinstance(ds, (tuple, list)) or not all(isinstance(x, str) for x in ds):", "        if not all(isinstance(x, str) for x in ds):")),
    ("ke_nhan_sai_dang", "R1", "nhãn của bản kê được có dấu `:` ở cuối", db('RE_NHAN_KE = re.compile(rf"([A-Z])({SO})([a-z]?)\\Z")', 'RE_NHAN_KE = re.compile(rf"([A-Z])({SO})([a-z]?):?\\Z")')),
    ("ke_chu_cai", "R1", "bỏ kiểm chữ cái của nhãn trong bản kê", db("            if m.group(1) != chu:", "            if False:")),
    ("ke_trung_gia_tri", "R1", "hai nhãn cùng giá trị trong bản kê thì gộp", db("        if len({_khoa(x) for x in ds}) != len(ds):", "        if False:")),
    ("ke_duoi_hai", "R1", "bản kê dưới hai nhãn vẫn nhận", db("        if len(ds) < 2:", "        if False:")),
    ("tap_ghi_cung", "R1", "tập chốt lấy từ một tập ghi cứng, không từ bản kê", db("        ds = ke[lenh]\n", f"        ds = {GHI_CUNG}[lenh]\n")),
    ("in_tap_theo_chuoi", "8.1", "tập chốt in ra sắp theo chuỗi, không theo số", db('    return "[" + ", ".join(sorted(tap, key=_khoa)) + "]"', '    return "[" + ", ".join(sorted(tap)) + "]"')),
    ("ke_chi_tuple", "R1", "giá trị của bản kê chỉ nhận tuple", db("        if not isinstance(ds, (tuple, list)) or", "        if not isinstance(ds, tuple) or")),
    ("ke_giu_nguyen_chu", "R1", "nhãn của bản kê giữ nguyên chữ, không đọc số theo giá trị", db('        tap[chu] = frozenset(f"{chu}{_khoa(x)[0]}{_khoa(x)[1]}" for x in ds)', "        tap[chu] = frozenset(ds)")),
    ("kem_mo_ngoac", "R2", "phần kèm được mở bằng ngoặc", db(r"""RE_KEM = re.compile(rf"\s*(?:{'|'.join(NOI_KEM)})""", r"""RE_KEM = re.compile(rf"\s*\(?(?:{'|'.join(NOI_KEM)})""")),
    ("khong_gop_kem", "R2", "không gộp phần kèm", db("        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:", "        while (k := None) and k.group(1) == chu:")),
    ("so_tap_con", "R2", "so tập con thay cho bằng", db("tat_ca.setdefault((ten, nv), []).append((chu, nhan == tap[chu]))", "tat_ca.setdefault((ten, nv), []).append((chu, nhan is not None and nhan <= tap[chu]))")),
    ("kem_khac_chu", "R2", "phần kèm nhận cả nhãn khác chữ cái", db("        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:", "        while (k := RE_KEM.match(khoi, cuoi)):")),
    ("kem_bo_va", "R2", "bỏ `và` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = (r"\\+", ",")')),
    ("kem_bo_cong", "R2", "bỏ `+` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = ("và", ",")')),
    ("kem_bo_phay", "R2", "bỏ `,` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = ("và", r"\\+")')),
    ("lk_bo_phay", "R2", "bỏ `,` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = ("/", "và")')),
    ("lk_bo_gach_cheo", "R2", "bỏ `/` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = (",", "và")')),
    ("lk_bo_va", "R2", "bỏ `và` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = (",", "/")')),
    ("bo_liet_ke", "R2", "bỏ dạng liệt kê", db("        if len(c) >= 3:", "        if False:")),
    ("lk_tu_hai", "R2", "liệt kê tính từ hai nhãn", db("        if len(c) >= 3:", "        if len(c) >= 2:")),
    ("lk_khong_cat_chu", "R2", "liệt kê không cắt theo chữ cái", db(" and truoc.group(1) == m.group(1):", ":")),
    ("dai_vao_liet_ke", "R2", "nhãn thuộc dải vẫn vào liệt kê", db("        if any(a <= m.start() < b for a, b in che):\n            truoc = None\n            continue\n", "")),
    ("bo_gach_tru", "R2", "bỏ gạch `-`", db('GACH = "-–—"', 'GACH = "–—"')),
    ("bo_gach_en", "R2", "bỏ gạch `–`", db('GACH = "-–—"', 'GACH = "-—"')),
    ("bo_gach_em", "R2", "bỏ gạch `—`", db('GACH = "-–—"', 'GACH = "-–"')),
    ("gach_khong_khoang", "R2", "gạch không được có khoảng trắng hai bên", db('KHOANG = r"\\s*"', 'KHOANG = r""')),
    ("bo_den", "R2", "bỏ dấu nối `đến`", db(r"(?:{KHOANG}[{GACH}]{KHOANG}|\s+đến\s+)", "(?:{KHOANG}[{GACH}]{KHOANG})")),
    ("mut_khac_chu", "R2", "hai đầu mút khác chữ cái cũng là dải", db('CHU_DAU_2 = r"\\1"', 'CHU_DAU_2 = r"[KD]"')),
    ("khong_doi_tang", "R2", "không đòi số đầu nhỏ hơn số cuối", db(VONG, "")),
    ("dai_rong_bo_qua", "R2", "dải rộng quá 99 thì bỏ qua", db("        if not a < b:\n", "        if not a < b <= a + 99:\n")),
    ("mut_khong_hau_to", "R2", "đầu mút không được mang hậu tố", db('HAU_TO_MUT = r"([a-z]?)"', 'HAU_TO_MUT = r"()"')),
    ("bo_boc_huyen", "R2", "không nhận nhãn bọc dấu huyền", db('BOC = r"`?"', 'BOC = r""')),
    ("bo_bien_trai", "R2", "bỏ biên trái của nhãn", db('TRAI = r"(?<!\\w)"', 'TRAI = r""')),
    ("bo_bien_phai", "R2", "bỏ biên phải của nhãn", db('PHAI = r"(?![0-9A-Za-z])"', 'PHAI = r""')),
    ("so_khong_gioi_han", "R2", "số của nhãn không giới hạn bốn chữ số", db('SO = r"[0-9]{1,4}"', 'SO = r"[0-9]+"')),
    ("dong_trong_khong_cat", "R2", "dòng trống không cắt khối", db("        if not d.strip():\n            dong_lai()\n", "        if not d.strip():\n            pass\n")),
    ("cr_khong_la_trong", "R2", "dòng chỉ có khoảng trắng (kể cả CR) không phải dòng trống", db("        if not d.strip():\n", '        if d == "":\n')),
    ("moi_thang_la_tieu_de", "R2", "mọi dòng mở bằng `#` là tiêu đề", db('RE_TIEU_DE = re.compile(r"\\s{0,3}#{1,6}\\s")', 'RE_TIEU_DE = re.compile(r"\\s{0,3}#")')),
    ("tieu_de_khong_khoi", "R2", "tiêu đề không mở khối riêng", db("        elif RE_TIEU_DE.match(d):", "        elif False:")),
    ("ds_khong_khoi", "R2", "mục danh sách `-` không mở khối", db('RE_DAU_DS = re.compile(r"\\s*-\\s+")', 'RE_DAU_DS = re.compile(r"(?!)")')),
    ("khong_bo_trich", "R2", "không bỏ tiền tố trích dẫn", db('d = RE_TRICH.sub("", d, count=1) if RE_TRICH.match(d) else d', "d = d")),
    ("khong_gop_khoang", "R2", "không gộp khoảng trắng trong khối", db('khoi.append(" ".join(" ".join(dang).split()))', 'khoi.append("\\n".join(dang))')),
    ("bo_rao_ma", "R2", "bỏ qua khối rào mã", db('    for d in van.split("\\n"):\n', '    rao = False\n    for d in van.split("\\n"):\n        if d.lstrip().startswith("```"):\n            rao = not rao\n            continue\n        if rao:\n            continue\n')),
    ("khong_bo_bom", "R2", "không bỏ BOM đầu tệp", db('MA_HOA = "utf-8-sig"', 'MA_HOA = "utf-8"')),
    ("r2_bo_so_lan", "R2", "dòng R2 không ghi số lần", db("`{nv}` ({la} lần) không bằng", "`{nv}` không bằng")),
    ("lk_bo_boc_huyen", "R2", "liệt kê không nhận nhãn bọc dấu huyền", db('RE_NHAN = re.compile(rf"{TRAI}{BOC}([KD])({SO})([a-z]?){BOC}{PHAI}")', 'RE_NHAN = re.compile(rf"{TRAI}([KD])({SO})([a-z]?){PHAI}")')),
    ("den_khong_huyen", "R2", "dải nối bằng `đến` không nhận đầu mút bọc dấu huyền", db(VONG, VONG + "        if 'đến' in m.group(0) and '`' in m.group(0):\n            continue\n")),
    ("den_khong_hau_to", "R2", "dải nối bằng `đến` không nhận đầu mút mang hậu tố", db(VONG, VONG + "        if 'đến' in m.group(0) and (sa or sb):\n            continue\n")),
    ("lk_mot_loai_dau", "R2", "liệt kê phải dùng một loại dấu nối suốt chuỗi", db(LK, LK.replace(":\n", " and (len(chuoi[-1]) < 2 or khoi[chuoi[-1][-2].end():truoc.start()].strip('` ') == khoi[truoc.end():m.start()].strip('` ')):\n"))),
    ("khoang_khong_huyen", "R2", "dải có khoảng trắng quanh gạch không nhận dấu huyền", db(VONG, VONG + "        if ' ' in m.group(0) and '`' in m.group(0) and 'đến' not in m.group(0):\n            continue\n")),
    ("gach_chi_k", "R2", "gạch `-` và `—` chỉ nhận cho chữ K", db(VONG, VONG + "        if chu == 'D' and ('-' in m.group(0) or '—' in m.group(0)):\n            continue\n")),
    ("lk_cheo_khong_huyen", "R2", "liệt kê nối bằng `/` không nhận nhãn bọc dấu huyền", db(LK, LK.replace(":\n", " and not ('/' in khoi[truoc.end():m.start()] and '`' in khoi[truoc.start() - 1:m.end() + 1]):\n"))),
    ("lk_d_chi_phay", "R2", "liệt kê của chữ D chỉ nhận dấu phẩy", db(LK, LK.replace(":\n", " and (m.group(1) == 'K' or ',' in khoi[truoc.end():m.start()]):\n"))),
    ("khong_bo_link", "R2", "không bỏ cú pháp link Markdown", db('    van = RE_LINK.sub(r"\\1", van)\n', "")),
    ("khong_bo_chu_thich", "R2", "không bỏ chú thích HTML", db('    van = RE_CHU_THICH.sub(" ", van)\n    if "<!--" in van:\n        raise KhongDo(f"{ten}: chú thích HTML không đóng")\n', "")),
    ("chu_thich_khong_dong", "R2", "chú thích HTML không đóng thì đọc tiếp như văn bản", db('    if "<!--" in van:\n        raise KhongDo(f"{ten}: chú thích HTML không đóng")\n', "")),
    ("chu_thich_mot_dong", "R2", "chỉ bỏ chú thích HTML nằm trọn trên một dòng", db('RE_CHU_THICH = re.compile(r"<!--.*?-->", re.S)', 'RE_CHU_THICH = re.compile(r"<!--.*?-->")', '    if "<!--" in van:\n        raise KhongDo(f"{ten}: chú thích HTML không đóng")\n', "")),
    ("chu_thich_ngoai_rao", "R2", "không bỏ chú thích HTML nằm trong khối rào mã", db('    van = RE_CHU_THICH.sub(" ", van)\n    if "<!--" in van:\n        raise KhongDo(f"{ten}: chú thích HTML không đóng")\n',
                                                                                      '    van = "```".join(RE_CHU_THICH.sub(" ", x) if i % 2 == 0 else x for i, x in enumerate(van.split("```")))\n')),
    ("mien_khong_bao_vuot", "R3", "bảng miễn không báo vượt số lần", db("        if co > so:", "        if False:")),
    ("mien_khong_bao_chet", "R3", "bảng miễn không báo mục chết", db("        if co < so:", "        if False:")),
    ("mien_bo_duong_dan", "R3", "bảng miễn bỏ đường dẫn", db("co = len(tat_ca.pop((ten, nv), []))", "co = sum(len(tat_ca.pop(k)) for k in [k for k in tat_ca if k[1] == nv])")),
    ("mien_chi_tinh_lech", "R3", "mục miễn chỉ tính lời khai đang lệch", db("        co = len(tat_ca.pop((ten, nv), []))\n", "        co = sum(not dung for _, dung in tat_ca.get((ten, nv), []))\n        if co:\n            tat_ca.pop((ten, nv))\n")),
    ("thieu_proto_bo_qua", "R4", "thiếu protocol thì bỏ qua", db('    if not (proto.exists() or proto.is_symlink()):\n        raise KhongDo(f"thiếu {PROTO}")\n', "", "    ds = [_tep_thuong(proto, root)]\n", "    ds = [_tep_thuong(proto, root)] if proto.exists() else []\n",
                                                             "            if not khop[(ten, chu)]:", "            if not khop.get((ten, chu), 1):")),
    ("thieu_adr_bo_qua", "R4", "thiếu docs/adr thì bỏ qua", db('        raise KhongDo("thiếu docs/adr/")', "        return [_tep_thuong(proto, root)]")),
    ("utf8_thay_ky_tu", "R4", "tệp không phải UTF-8 thì thay ký tự", db("p.read_bytes().decode(MA_HOA)))", 'p.read_bytes().decode(MA_HOA, "replace")))')),
    ("goc_chi_lay_tep", "R4", "tệp gốc có mặt mà không phải tệp thường thì bỏ khỏi phạm vi", db("if (root / t).exists() or (root / t).is_symlink()]", "if (root / t).is_file()]")),
    ("symlink_tep_duoc_nhan", "R4", "symlink tới tệp được nhận như tệp thường", db('    if p.is_symlink():\n        raise KhongDo(f"{ten}: là symlink")\n', "")),
    ("symlink_thu_muc_bo_qua", "R4", "symlink thư mục dưới docs/adr bị bỏ qua im lặng", db("            if (Path(goc) / t).is_symlink():\n                raise KhongDo(f\"{(Path(goc) / t).relative_to(root).as_posix()}: là symlink\")\n", "            pass\n")),
    ("ten_co_ky_tu_dieu_khien", "R4", "đường dẫn có ký tự điều khiển vẫn nhận", db("    if any(ord(c) < 32 or ord(c) == 127 for c in ten):", "    if False:")),
    ("khong_quet_claude_skills", "R4", "SKILL.md dưới .claude/skills ngoài land-packets được đếm là nguồn nhưng không được quét", db(QUET, QUET.replace("van, ten", '"" if ten.startswith(".claude/skills/") and "land-packets" not in ten else van, ten'))),
    ("khong_quet_agents_skills", "R4", "SKILL.md dưới .agents/skills được đếm là nguồn nhưng không được quét", db(QUET, QUET.replace("van, ten", '"" if ten.startswith(".agents/skills/") else van, ten'))),
    ("khong_quet_claude_md", "R4", "CLAUDE.md được đếm là nguồn nhưng không được quét", db(QUET, QUET.replace("van, ten", '"" if ten == "CLAUDE.md" else van, ten'))),
    ("khong_quet_agents_md", "R4", "AGENTS.md được đếm là nguồn nhưng không được quét", db(QUET, QUET.replace("van, ten", '"" if ten == "AGENTS.md" else van, ten'))),
    ("khong_quet_context_md", "R4", "CONTEXT.md được đếm là nguồn nhưng không được quét", db(QUET, QUET.replace("van, ten", '"" if ten == "CONTEXT.md" else van, ten'))),
    ("adr_khong_de_quy", "R4", "docs/adr không đệ quy", db(WALK, "        del thu_muc[:]\n" + WALK)),
    ("adr_ba_tang", "R4", "docs/adr chỉ đệ quy ba tầng", db(WALK, "        if len(Path(goc).relative_to(adr).parts) >= 3:\n            del thu_muc[:]\n" + WALK)),
    ("adr_chi_ascii", "R4", "bỏ ADR có tên không phải ASCII", db(WALK, WALK.replace('if t.endswith(".md") or', 'if t.isascii() and t.endswith(".md") or'))),
    ("quet_ca_docs", "R4", "quét mọi *.md dưới docs/", db("os.walk(adr, followlinks=False)", 'os.walk(root / "docs", followlinks=False)', WALK, WALK.replace('if t.endswith(".md") or', 'if (Path(goc) / t) != proto and t.endswith(".md") or'))),
    ("quet_ca_ops", "R4", "quét cả ops/", db('    ds += [_tep_thuong(root / t, root) for t in ("CLAUDE.md"', '    ds += sorted((root / "ops").rglob("*.md"))\n    ds += [_tep_thuong(root / t, root) for t in ("CLAUDE.md"')),
    ("goc_bat_buoc", "R4", "tệp gốc tuỳ chọn thành bắt buộc", db("if (root / t).exists() or (root / t).is_symlink()]", "if True]")),
    ("bo_r5_help", "R5", "bỏ R5 ở help", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', "for ten in (PROTO,):")),
    ("bo_r5_proto", "R5", "bỏ R5 ở protocol", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', 'for ten in (f"{TEP_CONG}#help:{lenh}",):')),
    ("lech_in_ca_stdout", "8.1", "khi lệch in thêm dòng tóm tắt ra stdout", db(IN_TOM, IN_TOM + '        print("chot-khop-ma: lệch")\n')),
    ("lech_bo_tom_tat", "8.1", "khi lệch không in dòng tóm tắt ở stderr", db(IN_TOM, "")),
    ("lech_them_dong", "8.1", "khi lệch in thêm một dòng lạ ở stderr", db(IN_LECH, IN_LECH + '        print("Traceback (most recent call last):", file=sys.stderr)\n')),
    ("kdd_them_dong", "8.1", "khi không đo được in thêm một dòng lạ ở stderr", db(IN_KDD, IN_KDD + '        print("Traceback (most recent call last):", file=sys.stderr)\n')),
    ("sach_them_dong", "8.1", "khi sạch in thêm một dòng trống ở stdout", db(IN_SACH, IN_SACH + "    print()\n")),
]
MA_DB = {k: f"M{i:02d}" for i, (k, *_) in enumerate(DOT_BIEN, 1)}


def ky_md(k):
    def bt(s):
        return f"`` {s} ``" if "`" in s else f"`{s}`"
    if k[0] == "kdd":
        return f"không đo được; lý do chứa {bt(k[1])}"
    if k[0] == "lech":
        return f"mọi lời khai {k[1]} đang khớp thành lệch (một dòng `R2` cho mỗi cặp nguồn và nguyên văn), cộng `R5` ở help của cổng và ở protocol; mọi dòng in tập `{in_tap(k[2])}`"
    if k[0] == "do":
        gia = dict(tap={"K": ["K?"], "D": ["D?"]})
        ds = []
        for f in k[1]:
            m = re.match(r"  LỆCH  (R[0-9])(?: bảng miễn:)? (.+?): (?:`(.*)` (?:\(([0-9]+) lần\)|khai ([0-9]+) lần, đo được ([0-9]+)))?", f(gia).replace("\n", "⏎").replace("\t", "⇥"))
            luat, nguon, nv, lan, khai, do_duoc = m.groups()
            ds.append(f"`{luat}` tại `{nguon}`" + (f" cho {bt(nv)}" if nv else "") + (f" ({lan} lần)" if lan and lan != "1" else "") + (f", khai {khai} đo {do_duoc}" if khai else ""))
        return f"đúng {len(k[1])} dòng `LỆCH`: " + "; ".join(ds)
    _, a, b, d = k
    cong = [x for x in (f"khớp K +{a}" if a else "", f"khớp D +{b}" if b else "", f"nguồn {d:+d}" if d else "") if x]
    return "xanh; dòng tóm tắt " + (", ".join(cong) if cong else "bằng cây đã làm")


def in_bang():
    print("| ca | luật | đổi đúng một yếu tố | kỳ vọng | đột biến phải giết |\n|---|---|---|---|---|")
    for ma, luat, mo_ta, _, ky, dbs in CA:
        print(f"| {ma} | {luat} | {mo_ta} | {ky_md(ky)} | {' '.join(MA_DB[x] for x in dbs)} |")
    print()
    print("| đột biến | luật | phép đổi trên nguyên mẫu | ca đích |\n|---|---|---|---|")
    for khoa, luat, mo_ta, _ in DOT_BIEN:
        print(f"| {MA_DB[khoa]} | {luat} | {mo_ta} | {' '.join(c for c, *_, dbs in CA if khoa in dbs)} |")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--bang"]:
        in_bang()
        return 0
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--tam"):
        ap.add_argument(x, required=True)
    ap.add_argument("--lenh")
    ap.add_argument("--day-du", action="store_true")
    a = ap.parse_args()
    tam = Path(a.tam)
    if tam.exists():
        print(f"{tam} đã tồn tại", file=sys.stderr)
        return 2
    goc = tam / "da_lam"
    goc.mkdir(parents=True)
    r = subprocess.run(["git", "-C", a.kho, "archive", a.nen, *PHAM_VI], capture_output=True)
    if r.returncode:
        print(r.stderr.decode("utf-8", "replace"), file=sys.stderr)
        return 2
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        t.extractall(goc, filter="data")
    r = subprocess.run(["git", "apply", str(BAN_KE_PATCH)], cwd=goc, capture_output=True)
    if r.returncode:
        print("ban_ke.patch không áp được lên nền: đặc tả đã cũ so với nền\n" + r.stderr.decode("utf-8", "replace"), file=sys.stderr)
        return 2
    thay(goc, PL, "(K0–K7, không state)", HELP_K)
    assert doc(goc, PL).count(KE) == 1, "dòng CHOT_CONG của ban_ke.patch không còn như các ca giả định"
    src = NM.read_bytes().decode("utf-8")
    B = nen_cua(nap(src), goc)
    print(f"CÂY ĐÃ LÀM: kiem-merge {len(B['tap']['K'])} chốt, {B['khop']['K']} khớp; kiem-dong-wp {len(B['tap']['D'])} chốt, {B['khop']['D']} khớp; {B['mien']} miễn; {B['nguon']} nguồn")
    for ma, _, _, sua_cay, _, _ in CA:
        shutil.copytree(goc, tam / ma, symlinks=True)
        sua_cay(tam / ma)
    if a.lenh:
        def mot_luot(_, root):
            r = subprocess.run([*shlex.split(a.lenh), "--root", str(root)], capture_output=True)
            return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
    else:
        mot_luot = chay
    ky_cua = {ma: ky for ma, _, _, _, ky, _ in CA}
    nen = {ma: dat(ky_cua[ma], B, *mot_luot(src, tam / ma)) for ma in ky_cua}
    for ma, luat, mo_ta, _, ky, _ in CA:
        if not nen[ma]:
            rc, o, e = mot_luot(src, tam / ma)
            print(f"KHÔNG ĐẠT {ma} [{luat}] {mo_ta}: rc={rc}\n    " + (o + e).strip().replace("\n", "\n    ")[:900])
    if a.lenh:
        print(f"LỆNH THẬT: {sum(nen.values())}/{len(CA)} ca đạt")
        return 0 if all(nen.values()) else 1
    print(f"NỀN: {sum(nen.values())}/{len(CA)} ca đạt trên nguyên mẫu gốc")
    khoa_db = [m[0] for m in DOT_BIEN]
    loi = [f"ca {ma} chỉ định đột biến không có: {x}" for ma, *_, dbs in CA for x in dbs if x not in khoa_db]
    loi += [f"ca {ma} không có đột biến chỉ định" for ma, *_, dbs in CA if not dbs]
    loi += [f"hai đột biến trùng khoá {x}" for x in set(khoa_db) if khoa_db.count(x) > 1]
    cap_dat = cap_co_lap = 0
    co_lap_cua = collections.Counter()
    for khoa, luat, mo_ta, f in DOT_BIEN:
        s2 = f(src)
        chi_dinh = [c for c, *_, dbs in CA if khoa in dbs]
        if not chi_dinh:
            loi.append(f"đột biến {MA_DB[khoa]} không có ca chỉ định")
        giet, sap, song = [], [], []
        for c in ([x[0] for x in CA] if a.day_du else sorted({*chi_dinh, TH})):
            if not nen[c]:
                continue
            rc, o, e = chay(s2, tam / c)
            (sap if isinstance(rc, str) else giet if not dat(ky_cua[c], B, rc, o, e) else song).append(c)
        giu_cay = TH in song
        hong = [c for c in chi_dinh if c not in giet]
        cap_dat += len(chi_dinh) - len(hong)
        for c in chi_dinh:
            if c in giet and (giu_cay or c == TH):
                cap_co_lap += 1
                co_lap_cua[c] += 1
        loi += [f"{MA_DB[khoa]} không giết ca chỉ định {c} ({'SẬP' if c in sap else 'sống'})" for c in hong]
        hien = giet if a.day_du else [c for c in giet if c in chi_dinh]
        print(f"{MA_DB[khoa]} [{luat}] {mo_ta}: giết {len(hien)}: {' '.join(hien) or '—'}" + (f" · SẬP {len(sap)}: {' '.join(sap)}" if sap else "")
              + (" · cây đã làm: giữ xanh" if giu_cay else " · cây đã làm: HỎNG (cặp không cô lập)") + (f" · chỉ định: {' '.join(chi_dinh)}" if a.day_du else ""))
    tong_cap = sum(len(dbs) for *_, dbs in CA)
    khong_co_lap = [c for c, *_ in CA if not co_lap_cua[c]]
    for x in loi:
        print(f"LỖI: {x}")
    print(f"CẶP CHỈ ĐỊNH: {cap_dat}/{tong_cap} là lần giết thật · {cap_co_lap} cặp cô lập · {len(CA)} ca · {len(DOT_BIEN)} đột biến · {len(loi)} lỗi")
    print(f"CA KHÔNG CÓ CẶP CÔ LẬP NÀO: {len(khong_co_lap)}: {' '.join(khong_co_lap) or '—'}")
    return 0 if all(nen.values()) and not loi else 1


if __name__ == "__main__":
    sys.exit(main())

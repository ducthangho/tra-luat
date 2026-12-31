#!/usr/bin/env python3
"""Ma trận ca × đột biến của NGUYÊN MẪU wp1610. Bảng 9a và 9b của đặc tả sinh từ tệp này (`--bang`).

Dùng: ma_tran.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại> [--day-du] [--lenh "<lệnh thật>"]
      ma_tran.py --bang                      in hai bảng Markdown, không chạy gì
Dựng cây "đã làm" = `git archive <nền>` các tệp phạm vi + sửa help của kiem-merge (M2), rồi mỗi ca chép cây ấy và đổi đúng một yếu tố.
Kỳ vọng KHÔNG ghi cứng số của nền: số lời khai khớp, số miễn, số nguồn và các nguồn có lời khai khớp được đo trên cây "đã làm".
Mặc định: mỗi đột biến chỉ chạy các ca được chỉ định cho nó (cột `db` của ca). `--day-du`: chạy mọi ca dưới mọi đột biến.
`--lenh`: KHÔNG chạy nguyên mẫu và đột biến; chạy `<lệnh thật> --root <cây>` trên từng cây, chấm theo cùng kỳ vọng (N7 của đặc tả).
Một lượt làm nguyên mẫu SẬP (ngoại lệ ngoài hợp đồng) không phải một lần giết: đột biến chỉ "giết" bằng sập thì bị tính là SỐNG.
Thoát: 0 khi mọi ca đạt và (không có `--lenh`) mọi cặp chỉ định là một lần giết thật, mọi ca và mọi đột biến đều có cặp; 1 khi không;
2 khi không dựng được.
"""
import argparse
import ast
import contextlib
import functools
import io
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

NM = Path(__file__).resolve().parent / "chot_khop_ma.py"
# Tệp cổng 7,7 nghìn dòng được phân tích lại ở mỗi lượt chạy; nhớ kết quả theo nguyên văn nguồn (cây chỉ được đọc, không bị sửa).
ast.parse = functools.lru_cache(maxsize=None)(ast.parse)
PL, PRO = ".claude/dev/packet_loop.py", "docs/PROTOCOL_DA_PHIEN.md"
A64 = "docs/adr/0064-nlm-tu-nap-lai-co-dieu-kien-phien-cloud.md"
A67 = "docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md"
CA_MOI = "docs/adr/9999-ca.md"
HK, HD = f"{PL}#help:kiem-merge", f"{PL}#help:kiem-dong-wp"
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


DK0 = '    _dk("K0 đầu vào neo", k0, thieu)\n'
DK5 = '        _dk("K5 P3", k5, thieu)\n'
K7 = "    def k7():"
D2 = '        thieu.append("D2 chưa land'
D2B = '        thieu.extend(f"D2b {x}" for x in _d2b_kiem(root, bb))'
SDK = "    q.set_defaults(fn=cmd_kiem_merge)\n"
APK = 'q = sub.add_parser("kiem-merge", '
HELP_K = "(K0–K7 và K2b, không state)"
HELP_D = "(D1–D4 + D2b #1236, không state)"
V2 = 'def cmd_kiem_merge_v2(a, state_dir):\n    thieu = []\n    _dk("K0 a", None, thieu)\n    _dk("K8 b", None, thieu)'
PHU = 'def _phu_wp1610(*a):\n    a[0].append("D5 moi")'
PHU2 = 'def _phu2_wp1610(ds):\n    ds.append("D2c moi")'
PHU3 = 'def _phu3a_wp1610(ds):\n    _phu3b_wp1610(ds)\n\n\ndef _phu3b_wp1610(ds2):\n    ds2.append("D2c moi")'
SO = "    so = lambda v: type(v) is int and v >= 1  # noqa: E731\n"
GAN = "    root, thieu = Path(a.root), []\n"
# Mọi cặp yếu tố của dải (dấu nối × dấu huyền × khoảng trắng × hậu tố × chữ cái) và của liệt kê (dấu nối × dấu huyền × hậu tố × chữ cái; trộn dấu nối)
TO_HOP = ("`D1` - `D3b`", "`D1` — `D3b`", "`D1` đến `D3b`", "`D1`/`D2b`/`D3`", "`D1` và `D2b` và `D3`", "K0, K1/K2 và K3", "K4, K5 và K6")


def kdd(ly_do):
    return ("kdd", ly_do)


def mot(nv, nguon=CA_MOI, luat="R2"):
    return ("do", [(luat, nguon)], f"`{nv}`" if nv else None)


def hai(*dong, co=None):
    return ("do", list(dong), co)


def lech(chu, co):
    return ("lech", chu, co)


def xanh(k=0, dd=0, nguon=0):
    return ("xanh", k, dd, nguon)


# (mã ca, luật, mô tả, phép đổi, kỳ vọng, các đột biến PHẢI giết ca này)
CA = [
    # ---- R1: không đo được
    ("C01", "R1", "tệp cổng vắng", xoa(PL), kdd("FileNotFoundError"), ("M01",)),
    ("C02", "R1", "tệp cổng lỗi cú pháp", them(PL, "def (:"), kdd("SyntaxError"), ("M01",)),
    ("C03", "R1", "tệp cổng không phải UTF-8", lambda d: (d / PL).write_bytes(b"\xff\xfe" + (d / PL).read_bytes()), kdd("UnicodeDecodeError"), ("M01",)),
    ("C04", "R1", "add_parser của kiem-merge vắng", sua(PL, APK, 'q = sub.add_parser("kiem-merge-x", '), kdd("thiếu add_parser hoặc set_defaults"), ("M02",)),
    ("C05", "R1", "hai add_parser cho kiem-merge", sua(PL, SDK, SDK + '    q = sub.add_parser("kiem-merge", help="x")\n'), kdd("add_parser của kiem-merge trùng"), ("M03",)),
    ("C06", "R1", "help của kiem-merge không phải chuỗi hằng", sua(PL, HELP_K + '")', HELP_K + '" + str(1))'), kdd("help của kiem-merge không phải"), ("M04",)),
    ("C07", "R1", "set_defaults của kiem-merge vắng", sua(PL, SDK, ""), kdd("thiếu add_parser hoặc set_defaults"), ("M02",)),
    ("C08", "R1", "hai set_defaults(fn=…) cho kiem-merge", sua(PL, SDK, SDK + SDK), kdd("set_defaults(fn=…) của kiem-merge trùng"), ("M05",)),
    ("C09", "R1", "set_defaults(fn=…) trỏ tên không có", sua(PL, SDK, "    q.set_defaults(fn=khong_co)\n"), kdd("không trỏ một hàm mức module"), ("M06",)),
    ("C10", "R1", "_dk gọi qua bí danh, ghi vào danh sách khác", sua(PL, DK0, DK0 + '    dk = _dk\n    dk("K8 moi", k0, [])\n'), kdd("ngoài lời gọi trực tiếp"), ("M08",)),
    ("C11", "R1", "_dk nhận nhãn là biến", sua(PL, DK0, DK0 + "    _dk(TEN_K8, k0, thieu)\n"), kdd("không phải chuỗi hằng"), ("M09",)),
    ("C12", "R1", "_dk nhãn sai dạng (`K8: …`)", sua(PL, DK0, DK0 + '    _dk("K8: moi", k0, thieu)\n'), kdd("không nhận ra nhãn"), ("M10",)),
    ("C13", "R1", "thieu.append không nhãn trong cổng D", sua(PL, D2, '        thieu.append("chưa land")\n' + D2), kdd("không nhận ra nhãn"), ("M10",)),
    ("C14", "R1", "thieu.append đầu động trong _d2b", sua(PL, D2B, '        thieu.append(f"{bb}")\n' + D2B), kdd("không nhận ra nhãn"), ("M10",)),
    ("C15", "R1", "_dk nhãn khác chữ cái (`M9 …`)", sua(PL, DK0, DK0 + '    _dk("M9 moi", k0, thieu)\n'), kdd("không mang chữ cái K"), ("M11",)),
    ("C16", "R1", "_dk nhãn rỗng mà ghi vào danh sách thiếu", sua(PL, DK0, DK0 + '    _dk("", k0, thieu)\n'), kdd("nhãn rỗng"), ("M12",)),
    ("C17", "R1", "gán lại danh sách thiếu bằng danh sách có sẵn phần tử", sua(PL, D2, '        thieu = ["D5 moi"]\n' + D2), kdd("ngoài danh sách cho phép"), ("M18",)),
    ("C18", "R1", "thieu += […]", sua(PL, D2, '        thieu += ["D5 moi"]\n' + D2), kdd("ngoài danh sách cho phép"), ("M24",)),
    ("C19", "R1", "thieu.insert(…)", sua(PL, D2, '        thieu.insert(0, "D5 moi")\n' + D2), kdd("ngoài danh sách cho phép"), ("M24",)),
    ("C20", "R1", "bí danh của danh sách thiếu", sua(PL, D2, '        t = thieu\n        t.append("D5 moi")\n' + D2), kdd("ngoài danh sách cho phép"), ("M24",)),
    ("C21", "R1", "chuyền danh sách thiếu cho hàm nhận *a", nhieu(sua(PL, D2, "        _phu_wp1610(thieu)\n" + D2), them(PL, PHU)), kdd("không lần được tham số"), ("M23",)),
    ("C22", "R1", "cổng D còn một nhãn", nhieu(sua(PL, D2, '        thieu2.append("D2 chưa land'), sua(PL, '            thieu.append("D3 git', '            thieu2.append("D3 git'),
                                         sua(PL, '            thieu.append("D4 lease', '            thieu2.append("D4 lease'), sua(PL, "        _d2b(root, bb, thieu)", "        _d2b(root, bb, thieu2)")), kdd("chỉ thấy 1 nhãn"), ("M25",)),
    # ---- R1: mã đổi, văn bản đứng yên ⇒ mọi lời khai của cổng ấy thành lệch
    ("C23", "R1", "dispatch sang hàm khác có K8", nhieu(sua(PL, SDK, "    q.set_defaults(fn=cmd_kiem_merge_v2)\n"), them(PL, V2)), lech("K", "['K0', 'K8']"), ("M07",)),
    ("C24", "R1", 'thêm _dk("K8 moi", …)', sua(PL, DK0, DK0 + '    _dk("K8 moi", k0, thieu)\n'), lech("K", "'K8'"), ("M15",)),
    ("C25", "R1", 'thêm _dk("K8", …) nhãn trần', sua(PL, DK0, DK0 + '    _dk("K8", k0, thieu)\n'), lech("K", "'K8'"), ("M14",)),
    ("C26", "R1", "thêm _dk có nhãn trong hàm lồng", sua(PL, K7, '    def k7_wp1610():\n        _dk("K8 moi", k0, thieu)\n\n' + K7), lech("K", "'K8'"), ("M26",)),
    ("C27", "R1", 'thêm thieu.append("D5 moi") trong cổng D', sua(PL, D2, '        thieu.append("D5 moi")\n' + D2), lech("D", "'D5'"), ("M17",)),
    ("C28", "R1", 'thêm thieu.append("D2c moi") trong _d2b', sua(PL, D2B, '        thieu.append("D2c moi")\n' + D2B), lech("D", "'D2c'"), ("M22",)),
    ("C29", "R1", "gỡ lời gọi _dk của K5, để lại chuỗi", sua(PL, DK5, '        x = "K5 P3"\n'), lech("K", "'K4', 'K6'"), ("M16",)),
    # ---- R2: đỏ; mỗi ca viết vào một tệp ADR mới
    ("C30", "R2", "dải thiếu chốt hậu tố", moi("Thử: K0–K7 là đủ."), mot("K0–K7"), ("M29", "M42")),
    ("C31", "R2", "phần kèm sai", moi("Thử: K0–K7 và K2c."), mot("K0–K7 và K2c"), ("M31",)),
    ("C32", "R2", "nối bằng `-`", moi("Thử: K0-K6."), mot("K0-K6"), ("M41",)),
    ("C33", "R2", "nối bằng `—`", moi("Thử: K0—K6."), mot("K0—K6"), ("M43",)),
    ("C34", "R2", "gạch có khoảng trắng hai bên", moi("Thử: K0 – K6."), mot("K0 – K6"), ("M44",)),
    ("C35", "R2", "nối bằng `đến`", moi("Thử: K0 đến K6."), mot("K0 đến K6"), ("M45",)),
    ("C36", "R2", "đầu mút bọc dấu huyền", moi("Thử: `K0`–`K6`."), mot("`K0`–`K6`"), ("M50",)),
    ("C37", "R2", "dải rộng quá 99", moi("Thử: K0–K500."), mot("K0–K500"), ("M48",)),
    ("C38", "R2", "đầu mút mang hậu tố", moi("Thử: K0–K7b."), mot("K0–K7b"), ("M49",)),
    ("C39", "R2", "liệt kê thiếu, nối bằng `,`", moi("Thử: K0, K1, K2, K3 thôi."), mot("K0, K1, K2, K3"), ("M34",)),
    ("C40", "R2", "liệt kê thiếu, nối bằng `/`", moi("Thử: K0/K1/K2 thôi."), mot("K0/K1/K2"), ("M35",)),
    ("C41", "R2", "liệt kê thiếu, nối bằng `và`", moi("Thử: K0 và K1 và K2 thôi."), mot("K0 và K1 và K2"), ("M36",)),
    ("C42", "R2", "liệt kê trộn hai chữ cái", moi("Thử: K0, K1, K2, D1, D2, D3 thôi."), hai(("R2", CA_MOI), ("R2", CA_MOI), co="`D1, D2, D3`"), ("M39",)),
    ("C43", "R2", "dải lạ `D1–D7` ở tệp không có dòng miễn", moi("Các quyết định D1–D7."), mot("D1–D7"), ("M64",)),
    ("C44", "R2", "dải lệch bị ngắt dòng, in nguyên văn đã gộp", moi("Thử: K0 đến\n   K6 nhé."), mot("K0 đến K6"), ("M59",)),
    ("C45", "R2", "dải và phần kèm ở hai đoạn", moi("Thử: K0–K7\n\nvà K2b."), mot("K0–K7"), ("M53",)),
    ("C46", "R2", "dải và phần kèm ở hai đoạn, tệp của ca dùng CRLF", nhieu(moi("Thử: K0–K7\n\nvà K2b."), crlf_ca), mot("K0–K7"), ("M54",)),
    ("C47", "R2", "dải ở tiêu đề, phần kèm ở dòng ngay dưới", moi("## Thử K0–K7\nvà K2b."), mot("K0–K7"), ("M56",)),
    ("C48", "R2", "dải lệch trong khối rào mã", moi("```\nThử: K0–K7\n```"), mot("K0–K7"), ("M60",)),
    ("C49", "R2", "tệp mở bằng BOM, dải ở tiêu đề đầu tệp", lambda d: (d / CA_MOI).write_bytes(b"\xef\xbb\xbf" + "# Thử K0–K7\nvà K2b.\n".encode("utf-8")), mot("K0–K7"), ("M61",)),
    ("C50", "R2", "đúng nhưng phần kèm trong ngoặc (G9)", moi("Thử: K0–K7 (và K2b)."), mot("K0–K7"), ("M27",)),
    # ---- R2: xanh
    ("C51", "R2", "dạng chuẩn bị ngắt dòng", moi("Thử: K0–K7\nvà\nK2b."), xanh(k=1, nguon=1), ("M28",)),
    ("C52", "R2", "kèm bằng `,`", moi("Thử: K0–K7, K2b."), xanh(k=1, nguon=1), ("M33",)),
    ("C53", "R2", "kèm bằng `+`", moi("Thử: K0–K7 + K2b."), xanh(k=1, nguon=1), ("M32",)),
    ("C54", "R2", "nhãn khác chữ cái đứng sau không vào phần kèm", moi("Thử: K0–K7 và K2b và D5."), xanh(k=1, nguon=1), ("M30",)),
    ("C55", "R2", "liệt kê đủ chín nhãn", moi("Thử: K0, K1, K2, K2b, K3, K4, K5, K6, K7."), xanh(k=1, nguon=1), ("M37",)),
    ("C56", "R2", "nhãn lẻ và nhóm hai nhãn", moi("K5 chỉ khi K3 không đỏ. K2, K2b cùng đọc CI."), xanh(nguon=1), ("M38",)),
    ("C57", "R2", "trích dẫn bị ngắt dòng", moi("> Thử: K0–K7\n> và K2b."), xanh(k=1, nguon=1), ("M58",)),
    ("C58", "R2", "chuỗi dính chữ ở bên trái không phải nhãn", moi("Gói SDK0–K7 và K2b của việc khác."), xanh(nguon=1), ("M51",)),
    ("C59", "R2", "chuỗi dính chữ ở bên phải không phải dải", moi("Mã D1–D4x9 của việc khác."), xanh(nguon=1), ("M52",)),
    ("C60", "R2", "hai đầu mút khác chữ cái", moi("Từ K0–D4 không phải dải."), xanh(nguon=1), ("M46",)),
    ("C61", "R2", "số đầu không nhỏ hơn số cuối", moi("Ngược: K7–K0."), xanh(nguon=1), ("M47",)),
    ("C62", "R2", "nhãn thuộc dải không vào liệt kê", moi("Thử: K1, K2, K0–K7 và K2b."), xanh(k=1, nguon=1), ("M40",)),
    ("C63", "R2", "dòng mở bằng `#` không kèm dấu cách không phải tiêu đề", moi("#1462 thêm K0–K7\nvà K2b."), xanh(k=1, nguon=1), ("M55",)),
    ("C64", "R2", "nhãn cuối dòng và mục danh sách kế tiếp", moi("xem K3\n- K5 nói sau"), xanh(nguon=1), ("M57",)),
    ("C65", "R2", "dạng chuẩn của cổng D", moi("Thử: D1–D4 và D2b."), xanh(dd=1, nguon=1), ("M28",)),
    # ---- R3
    ("C66", "R3", "mục miễn không còn gì để miễn", sua(A64, "D1–D3", "các quyết định"), mot("D1–D3", A64, "R3"), ("M63",)),
    ("C67", "R3", "vượt số lần của mục miễn", them(A67, "Thử: K0–K7 lần hai."), mot("K0–K7", A67, "R3"), ("M62",)),
    # ---- R4
    ("C68", "R4", "protocol vắng", xoa(PRO), kdd("thiếu docs/PROTOCOL_DA_PHIEN.md"), ("M65",)),
    ("C69", "R4", "docs/adr vắng", xoa("docs/adr"), kdd("thiếu docs/adr/"), ("M66",)),
    ("C70", "R4", "tệp phạm vi không phải UTF-8", lambda d: (d / "CONTEXT.md").write_bytes((d / "CONTEXT.md").read_bytes() + b"\xff\n"), kdd("CONTEXT.md: UnicodeDecodeError"), ("M67",)),
    ("C71", "R4", "AGENTS.md là thư mục", nhieu(xoa("AGENTS.md"), lambda d: (d / "AGENTS.md").mkdir()), kdd("AGENTS.md: có mặt nhưng không phải tệp thường"), ("M68",)),
    ("C72", "R4", "gốc .claude/skills", them(".claude/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".claude/skills/x/SKILL.md"), ("M69",)),
    ("C73", "R4", "gốc .agents/skills", them(".agents/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".agents/skills/x/SKILL.md"), ("M70",)),
    ("C74", "R4", "CLAUDE.md", them("CLAUDE.md", "Thử: K0–K7."), mot("K0–K7", "CLAUDE.md"), ("M71",)),
    ("C75", "R4", "AGENTS.md", them("AGENTS.md", "Thử: K0–K7."), mot("K0–K7", "AGENTS.md"), ("M72",)),
    ("C76", "R4", "CONTEXT.md", them("CONTEXT.md", "Thử: K0–K7."), mot("K0–K7", "CONTEXT.md"), ("M73",)),
    ("C77", "R4", "thư mục con của docs/adr", them("docs/adr/con/x.md", "Thử: K0–K7."), mot("K0–K7", "docs/adr/con/x.md"), ("M74",)),
    ("C78", "R4", "ngoài phạm vi: ops/", them("ops/x.md", "Thử: K0–K7."), xanh(), ("M76",)),
    ("C79", "R4", "ngoài phạm vi: docs/ ngoài protocol và adr", them("docs/x.md", "Thử: K0–K7."), xanh(), ("M75",)),
    # ---- R5
    ("C80", "R5", "help kiem-merge không còn lời khai", sua(PL, HELP_K, "(không state)"), mot(None, HK, "R5"), ("M77",)),
    ("C81", "R5", "help kiem-dong-wp thiếu D2b", sua(PL, HELP_D, "(D1–D4 #1236, không state)"), hai(("R2", HD), ("R5", HD), co="`D1–D4`"), ("M77",)),
    ("C82", "R5", "protocol không còn lời khai D", sua(PRO, "D1–D4 và D2b", "các chốt D"), mot(None, PRO, "R5"), ("M78",)),
    ("C83", "R5", "protocol không còn lời khai K", lambda d: ghi(d, PRO, doc(d, PRO).replace("K0–K7 và K2b", "các chốt K")), mot(None, PRO, "R5"), ("M78",)),
    # ---- thêm sau review lượt 3 (Q11): mệnh đề mà sai thì lọt im lặng, và dạng đã bỏ khỏi danh sách cho phép
    ("C85", "R1", "chuyền danh sách thiếu qua hai tầng hàm", nhieu(sua(PL, D2B, "        _phu2_wp1610(thieu)\n" + D2B), them(PL, PHU2)), lech("D", "'D2c'"), ("M79",)),
    ("C86", "R1", "chuyền danh sách thiếu bằng từ khoá", sua(PL, "        _d2b(root, bb, thieu)", "        _d2b(root, bb, thieu=thieu)"), kdd("ngoài danh sách cho phép"), ("M80",)),
    ("C87", "R1", "danh sách thiếu làm toán hạng của not", sua(PL, D2, "        if not thieu:\n            pass\n" + D2), kdd("ngoài danh sách cho phép"), ("M81",)),
    ("C88", "R2", "cùng một lời khai lệch hai lần trong một nguồn", moi("Thử: K0–K7 một.\n\nLại: K0–K7 hai."), hai(("R2", CA_MOI), co="`K0–K7` (2 lần)"), ("M82",)),
    ("C89", "R4", "tệp tuỳ chọn AGENTS.md vắng", xoa("AGENTS.md"), xanh(nguon=-1), ("M83",)),
    # ---- thêm sau review lượt 4: tám dạng mà một bản thi công nới danh sách cho phép của R1 (hay bỏ bọc dấu huyền) thì lọt im lặng
    ("C90", "R1", "thieu.append trong hàm lồng của cổng D", sua(PL, SO, SO + '    def _them_wp1610():\n        thieu.append("D5 moi")\n'), lech("D", "'D5'"), ("M84",)),
    ("C91", "R1", "_dk có nhãn trong hàm được lần theo (_d2b)", sua(PL, D2B, '        _dk("D2c moi", None, thieu)\n' + D2B), lech("D", "'D2c'"), ("M85",)),
    ("C92", "R1", "_dk có nhãn, ghi vào danh sách khác", sua(PL, DK0, DK0 + '    _dk("K8 moi", k0, kq_wp1610 := [])\n'), lech("K", "'K8'"), ("M86",)),
    ("C93", "R2", "liệt kê có nhãn bọc dấu huyền", moi("Thử: `K0`, `K1`, `K2`, `K3`."), mot("`K0`, `K1`, `K2`, `K3`"), ("M87",)),
    ("C94", "R1", "chuyền danh sách thiếu qua ba tầng hàm", nhieu(sua(PL, D2B, "        _phu3a_wp1610(thieu)\n" + D2B), them(PL, PHU3)), lech("D", "'D2c'"), ("M88",)),
    ("C95", "R1", "chuyền danh sách thiếu cho hàm lồng", sua(PL, SO, SO + '    def _them_wp1610(ds):\n        ds.append("D5 moi")\n    _them_wp1610(thieu)\n'), kdd("ngoài danh sách cho phép"), ("M89",)),
    ("C96", "R1", "_dk làm đối số của một lời gọi khác", sua(PL, DK0, DK0 + '    functools.partial(_dk, "K8 moi", k0)([])\n'), kdd("ngoài lời gọi trực tiếp"), ("M90",)),
    ("C97", "R1", "bí danh của thieu.append", sua(PL, D2, '        them = thieu.append\n        them("D5 moi")\n' + D2), kdd("ngoài danh sách cho phép"), ("M91",)),
    # ---- thêm sau review lượt 5: dạng chữ của R1 (a) không cấm mà nguyên mẫu cấm; và mọi cặp yếu tố của R2
    ("C98", "R2", "bảy lời khai lệch, mỗi lời khai ghép nhiều yếu tố", moi("\n\n".join(f"Thử: {x} thôi." for x in TO_HOP)), hai(*[("R2", CA_MOI)] * len(TO_HOP), co="`K0, K1/K2 và K3`"), ("M92", "M93", "M94", "M95", "M96", "M97", "M98")),
    ("C99", "R1", "gán chuỗi thieu = phu = [] rồi phu.append", nhieu(sua(PL, GAN, "    root = Path(a.root)\n    thieu = phu = []\n"), sua(PL, D2, '        phu.append("D5 moi")\n' + D2)), kdd("ngoài danh sách cho phép"), ("M99",)),
    # ---- thêm sau review lượt 6: biểu thức gán `:=` (chữ của R1 (a) trước đó không loại, nguyên mẫu cấm)
    ("C100", "R1", "biểu thức gán phu = (thieu := []) rồi phu.append", nhieu(sua(PL, GAN, "    root = Path(a.root)\n    phu = (thieu := [])\n"), sua(PL, D2, '        phu.append("D5 moi")\n' + D2)), kdd("ngoài danh sách cho phép"), ("M100",)),
    # ---- tích hợp
    ("C84", "TH", "cây đã làm, nguyên trạng", lambda d: None, xanh(), ("M13", "M15", "M17", "M19", "M20", "M21", "M22", "M28", "M31", "M35", "M42", "M45", "M60")),
]

RE_LECH = re.compile(r"^  LỆCH  (R[0-9])(?: bảng miễn:)? (.+?): ")


def nen_cua(nm, goc):
    """Đo cây "đã làm" bằng nguyên mẫu: số khớp, số miễn, số nguồn, và các cặp (nguồn, nguyên văn) của lời khai khớp."""
    tap, khop, mien, loi, ct, nguon = nm["kiem"](goc)
    if loi:
        raise SystemExit("cây đã làm không sạch trên nguyên mẫu: đặc tả đã cũ so với nền\n  " + "\n  ".join(loi))
    cap = {c: sorted({(ten, nv) for ten, chu, nv, kq in ct if chu == c and kq == "khớp"}) for c in tap}
    return dict(tap=tap, khop=khop, mien=mien, nguon=nguon, cap=cap)


def dat(ky, B, rc, out, err):
    lech_ = [x for x in err.splitlines() if x.startswith("  LỆCH  ")]
    if ky[0] == "xanh":
        _, k, dd, nguon = ky
        mong = (f"chot-khop-ma: sạch — kiem-merge {len(B['tap']['K'])} chốt, {B['khop']['K'] + k} lời khai khớp; kiem-dong-wp {len(B['tap']['D'])} chốt, "
                f"{B['khop']['D'] + dd} lời khai khớp; {B['mien']} miễn; {B['nguon'] + nguon} nguồn")
        return rc == 0 and not err.strip() and out.strip().splitlines()[-1:] == [mong]
    if ky[0] == "kdd":
        d = [x for x in err.splitlines() if "KHÔNG ĐO ĐƯỢC:" in x]
        return rc == 9 and not lech_ and len(d) == 1 and ky[1] in d[0] and not out.strip()
    cap = sorted((m.group(1), m.group(2)) for m in map(RE_LECH.match, lech_) if m)
    if rc != 9 or len(cap) != len(lech_) or "KHÔNG ĐO ĐƯỢC" in err or out.strip():
        return False
    if ky[0] == "lech":
        _, chu, co = ky
        neo = HK if chu == "K" else HD
        mong = sorted([("R2", ten) for ten, _ in B["cap"][chu]] + [("R5", neo), ("R5", PRO)])
        return cap == mong and co in err
    return cap == sorted(ky[1]) and (ky[2] is None or ky[2] in err)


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


BO2 = "\n                        "
BO1 = "\n                    "
# (mã, luật, mệnh đề bị gỡ, phép thay trên nguồn nguyên mẫu)
RAISE = '            raise KhongDo(f"{cho}: danh sách thiếu {ds} được dùng theo cách ngoài danh sách cho phép")'
VONG = "        if not a < b:\n            continue\n"
LK = "        if truoc is not None and RE_NOI_LK.fullmatch(khoi, truoc.end(), m.start()) and truoc.group(1) == m.group(1):\n"
DOT_BIEN = [
    ("M01", "R1", "không đo được thì trả sạch", db('print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)\n        return RC_ADR', 'print(f"chot-khop-ma: sạch — {ex}")\n        return RC_OK')),
    ("M02", "R1", "thiếu add_parser hay set_defaults thì lấy mặc định", db('    if set(helps) != lenh_cong or set(fn) != lenh_cong:\n        raise KhongDo("thiếu add_parser hoặc set_defaults(fn=…) của một cổng")',
                                                                '    fn = {**{"kiem-merge": "cmd_kiem_merge", "kiem-dong-wp": "cmd_kiem_dong_wp"}, **fn}\n    helps = {**{"kiem-merge": "(K0–K7 và K2b)", "kiem-dong-wp": "(D1–D4 và D2b)"}, **helps}')),
    ("M03", "R1", "bỏ kiểm add_parser trùng", db('if lenh in helps:' + BO2 + 'raise KhongDo(f"add_parser của {lenh} trùng")', "pass")),
    ("M04", "R1", "help không phải chuỗi hằng thì coi là rỗng", db('raise KhongDo(f"help của {lenh} không phải đúng một chuỗi hằng")', 'h = [ast.Constant(value="")]')),
    ("M05", "R1", "bỏ kiểm set_defaults trùng", db('if lenh in fn:' + BO1 + 'raise KhongDo(f"set_defaults(fn=…) của {lenh} trùng")', "pass")),
    ("M06", "R1", "set_defaults không trỏ hàm mức module thì bỏ qua", db('raise KhongDo(f"set_defaults(fn=…) của {lenh} không trỏ một hàm mức module")', "continue")),
    ("M07", "R1", "lấy hàm cổng theo tên cứng, bỏ dispatch", db("fn[lenh] = d[0].id", 'fn[lenh] = {"kiem-merge": "cmd_kiem_merge", "kiem-dong-wp": "cmd_kiem_dong_wp"}[lenh]')),
    ("M08", "R1", "_dk dùng ngoài lời gọi trực tiếp thì bỏ qua", db('raise KhongDo(f"{cho}: {GOM} được dùng ngoài lời gọi trực tiếp")', "pass")),
    ("M09", "R1", "_dk có đối số đầu không hằng thì bỏ qua", db('raise KhongDo(f"{cho}: đối số đầu của {GOM} không phải chuỗi hằng")', "continue")),
    ("M10", "R1", "chuỗi không mở bằng nhãn thì bỏ qua", db('        raise KhongDo(f"{cho}: không nhận ra nhãn chốt ở đầu {s!r}")', "        return")),
    ("M11", "R1", "bỏ kiểm chữ cái của nhãn", db("    if m.group(1)[0] != chu:", "    if False:")),
    ("M12", "R1", "_dk nhãn rỗng ghi vào danh sách thiếu thì bỏ qua", db('raise KhongDo(f"{cho}: {GOM} nhãn rỗng mà ghi vào danh sách thiếu")', "pass")),
    ("M13", "R1", "_dk nhãn rỗng luôn là không đo được", db("            if n.args[0].value:\n", "            if True:\n")),
    ("M14", "R1", "nhãn phải có dấu cách theo sau", db(r'RE_NHAN_DAU = re.compile(r"([A-Z][0-9]+[a-z]?)(?: |\Z)")', 'RE_NHAN_DAU = re.compile(r"([A-Z][0-9]+[a-z]?) ")')),
    ("M15", "R1", "coi mọi nhãn của _dk là rỗng: lời gọi chuyền danh sách thiếu thành không đo được", db("            if n.args[0].value:\n", "            if False:\n")),
    ("M16", "R1", "gom mọi chuỗi hằng mở bằng nhãn, không theo lời gọi", db("        cho = f\"{ten} dòng {getattr(n, 'lineno', '?')}\"\n",
                                                                     "        cho = f\"{ten} dòng {getattr(n, 'lineno', '?')}\"\n        if isinstance(n, ast.Constant) and isinstance(n.value, str) and (m0 := RE_NHAN_DAU.match(n.value)) and m0.group(1)[0] == chu:\n            nhan.add(m0.group(1))\n")),
    ("M17", "R1", "không gom nhãn từ append/extend", db("                _nhan(_chuoi_dau(ong.args[0]), chu, cho, nhan)\n", "")),
    ("M18", "R1", "gán danh sách thiếu bằng giá trị bất kỳ", db("    return isinstance(gt, ast.List) and not gt.elts", "    return True")),
    ("M19", "R1", "bỏ nhánh cho phép: điều kiện của if", db("if isinstance(n.ctx, ast.Load) and isinstance(cha, ast.If) and cha.test is n:", "if False:")),
    ("M20", "R1", "bỏ nhánh cho phép: lặp (for, comprehension)", db("if isinstance(n.ctx, ast.Load) and isinstance(cha, (ast.For, ast.comprehension)) and cha.iter is n:", "if False:")),
    ("M21", "R1", "bỏ nhánh cho phép: chuyền cho _dk", db("n in cha.args and cha.func.id == GOM:", "n in cha.args and False:")),
    ("M22", "R1", "không lần theo hàm nhận danh sách thiếu", db("                _gom(ham, cha.func.id, chu, ts[cha.args.index(n)], da_xem, nhan)\n", "")),
    ("M23", "R1", "không lần được tham số thì bỏ qua", db('raise KhongDo(f"{cho}: không lần được tham số nhận {ds} của {cha.func.id}")', "continue")),
    ("M24", "R1", "cách dùng ngoài danh sách cho phép thì bỏ qua", db('            raise KhongDo(f"{cho}: danh sách thiếu {ds} được dùng theo cách ngoài danh sách cho phép")', "            continue")),
    ("M25", "R1", "dưới hai nhãn vẫn nhận", db("        if len(nhan) < 2:", "        if False:")),
    ("M26", "R1", "không vào hàm lồng", db("nut = list(_duyet(ham[ten], vao_ham_long=True))", "nut = list(_duyet(ham[ten], vao_ham_long=False))")),
    ("M27", "R2", "phần kèm được mở bằng ngoặc", db(r"""RE_KEM = re.compile(rf"\s*(?:{'|'.join(NOI_KEM)})""", r"""RE_KEM = re.compile(rf"\s*\(?(?:{'|'.join(NOI_KEM)})""")),
    ("M28", "R2", "không gộp phần kèm", db("        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:", "        while (k := None) and k.group(1) == chu:")),
    ("M29", "R2", "so tập con thay cho bằng", db("dung = nhan == tap[chu]", "dung = nhan is not None and nhan <= tap[chu]")),
    ("M30", "R2", "phần kèm nhận cả nhãn khác chữ cái", db("        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:", "        while (k := RE_KEM.match(khoi, cuoi)):")),
    ("M31", "R2", "bỏ `và` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = (r"\\+", ",")')),
    ("M32", "R2", "bỏ `+` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = ("và", ",")')),
    ("M33", "R2", "bỏ `,` khỏi dấu nối phần kèm", db('NOI_KEM = ("và", r"\\+", ",")', 'NOI_KEM = ("và", r"\\+")')),
    ("M34", "R2", "bỏ `,` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = ("/", "và")')),
    ("M35", "R2", "bỏ `/` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = (",", "và")')),
    ("M36", "R2", "bỏ `và` khỏi dấu nối liệt kê", db('NOI_LK = (",", "/", "và")', 'NOI_LK = (",", "/")')),
    ("M37", "R2", "bỏ dạng liệt kê", db("        if len(c) >= 3:", "        if False:")),
    ("M38", "R2", "liệt kê tính từ hai nhãn", db("        if len(c) >= 3:", "        if len(c) >= 2:")),
    ("M39", "R2", "liệt kê không cắt theo chữ cái", db(" and truoc.group(1) == m.group(1):", ":")),
    ("M40", "R2", "nhãn thuộc dải vẫn vào liệt kê", db("        if any(a <= m.start() < b for a, b in che):\n            truoc = None\n            continue\n", "")),
    ("M41", "R2", "bỏ gạch `-`", db('GACH = "-–—"', 'GACH = "–—"')),
    ("M42", "R2", "bỏ gạch `–`", db('GACH = "-–—"', 'GACH = "-—"')),
    ("M43", "R2", "bỏ gạch `—`", db('GACH = "-–—"', 'GACH = "-–"')),
    ("M44", "R2", "gạch không được có khoảng trắng hai bên", db('KHOANG = r"\\s*"', 'KHOANG = r""')),
    ("M45", "R2", "bỏ dấu nối `đến`", db(r"(?:{KHOANG}[{GACH}]{KHOANG}|\s+đến\s+)", "(?:{KHOANG}[{GACH}]{KHOANG})")),
    ("M46", "R2", "hai đầu mút khác chữ cái cũng là dải", db('CHU_DAU_2 = r"\\1"', 'CHU_DAU_2 = r"[KD]"')),
    ("M47", "R2", "không đòi số đầu nhỏ hơn số cuối", db("        if not a < b:\n            continue\n", "")),
    ("M48", "R2", "dải rộng quá 99 thì bỏ qua", db("        if not a < b:\n", "        if not a < b <= a + 99:\n")),
    ("M49", "R2", "đầu mút không được mang hậu tố", db('HAU_TO_MUT = r"([a-z]?)"', 'HAU_TO_MUT = r"()"')),
    ("M50", "R2", "không nhận nhãn bọc dấu huyền", db('BOC = r"`?"', 'BOC = r""')),
    ("M51", "R2", "bỏ biên trái của nhãn", db('TRAI = r"(?<!\\w)"', 'TRAI = r""')),
    ("M52", "R2", "bỏ biên phải của nhãn", db('PHAI = r"(?![0-9A-Za-z])"', 'PHAI = r""')),
    ("M53", "R2", "dòng trống không cắt khối", db("        if not d.strip():\n            dong_lai()\n", "        if not d.strip():\n            pass\n")),
    ("M54", "R2", "dòng chỉ có khoảng trắng (kể cả CR) không phải dòng trống", db("        if not d.strip():\n", '        if d == "":\n')),
    ("M55", "R2", "mọi dòng mở bằng `#` là tiêu đề", db('RE_TIEU_DE = re.compile(r"\\s{0,3}#{1,6}\\s")', 'RE_TIEU_DE = re.compile(r"\\s{0,3}#")')),
    ("M56", "R2", "tiêu đề không mở khối riêng", db("        elif RE_TIEU_DE.match(d):", "        elif False:")),
    ("M57", "R2", "mục danh sách `-` không mở khối", db('RE_DAU_DS = re.compile(r"\\s*-\\s+")', 'RE_DAU_DS = re.compile(r"(?!)")')),
    ("M58", "R2", "không bỏ tiền tố trích dẫn", db('d = RE_TRICH.sub("", d, count=1) if RE_TRICH.match(d) else d', "d = d")),
    ("M59", "R2", "không gộp khoảng trắng trong khối", db('khoi.append(" ".join(" ".join(dang).split()))', 'khoi.append("\\n".join(dang))')),
    ("M60", "R2", "bỏ qua khối rào mã", db('    for d in van.split("\\n"):\n', '    rao = False\n    for d in van.split("\\n"):\n        if d.lstrip().startswith("```"):\n            rao = not rao\n            continue\n        if rao:\n            continue\n')),
    ("M61", "R2", "không bỏ BOM đầu tệp", db('MA_HOA = "utf-8-sig"', 'MA_HOA = "utf-8"')),
    ("M62", "R3", "bảng miễn không báo vượt số lần", db("        if co > so:", "        if False:")),
    ("M63", "R3", "bảng miễn không báo mục chết", db("        if co < so:", "        if False:")),
    ("M64", "R3", "bảng miễn bỏ đường dẫn", db("co = la.pop((ten, nv), 0)", "co = sum(la.pop(k) for k in [k for k in la if k[1] == nv])")),
    ("M65", "R4", "thiếu protocol thì bỏ qua", db('    if not proto.is_file():\n        raise KhongDo(f"thiếu {PROTO}")\n    if not adr.is_dir():', "    if not adr.is_dir():",
                                           "    ds = [proto, *sorted(p for p in adr.rglob(\"*.md\"))]", "    ds = [*([proto] if proto.is_file() else []), *sorted(p for p in adr.rglob(\"*.md\"))]",
                                           "    nguon += [(f\"{TEP_CONG}#help:{lenh}\", h) for lenh, h in sorted(helps.items())]", "    nguon += [(f\"{TEP_CONG}#help:{lenh}\", h) for lenh, h in sorted(helps.items())]\n    nguon += [(PROTO, \"K0–K7 và K2b; D1–D4 và D2b\")] * (not (root / PROTO).is_file())")),
    ("M66", "R4", "thiếu docs/adr thì bỏ qua", db('        raise KhongDo("thiếu docs/adr/")', "        pass")),
    ("M67", "R4", "tệp không phải UTF-8 thì thay ký tự", db("p.read_bytes().decode(MA_HOA)))", 'p.read_bytes().decode(MA_HOA, "replace")))')),
    ("M68", "R4", "đường dẫn không phải tệp thường thì bỏ khỏi phạm vi", db('            raise KhongDo(f"{p.relative_to(root).as_posix()}: có mặt nhưng không phải tệp thường")\n    return ds', "            pass\n    return [p for p in ds if p.is_file()]")),
    ("M69", "R4", "bỏ gốc .claude/skills", db('for goc in (".claude/skills", ".agents/skills"):', 'for goc in (".agents/skills",):')),
    ("M70", "R4", "bỏ gốc .agents/skills", db('for goc in (".claude/skills", ".agents/skills"):', 'for goc in (".claude/skills",):')),
    ("M71", "R4", "bỏ CLAUDE.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("AGENTS.md", "CONTEXT.md")')),
    ("M72", "R4", "bỏ AGENTS.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("CLAUDE.md", "CONTEXT.md")')),
    ("M73", "R4", "bỏ CONTEXT.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("CLAUDE.md", "AGENTS.md")')),
    ("M74", "R4", "docs/adr không đệ quy", db('adr.rglob("*.md")', 'adr.glob("*.md")')),
    ("M75", "R4", "quét mọi *.md dưới docs/", db('adr.rglob("*.md")', '(root / "docs").rglob("*.md") if p != proto')),
    ("M76", "R4", "quét cả ops/", db('    ds += [root / t for t in ("CLAUDE.md"', '    ds += sorted((root / "ops").rglob("*.md"))\n    ds += [root / t for t in ("CLAUDE.md"')),
    ("M77", "R5", "bỏ R5 ở help", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', "for ten in (PROTO,):")),
    ("M79", "R1", "chỉ lần theo danh sách thiếu một tầng hàm", db("    if (ten, ds) in da_xem:\n", "    if (ten, ds) in da_xem or len(da_xem) >= 2:\n")),
    ("M80", "R1", "chuyền danh sách thiếu bằng từ khoá thì bỏ qua", db('            raise KhongDo(f"{cho}: danh sách thiếu {ds} được dùng theo cách ngoài danh sách cho phép")', '            if isinstance(cha, ast.keyword):\n                continue\n            raise KhongDo(f"{cho}: danh sách thiếu {ds} được dùng theo cách ngoài danh sách cho phép")')),
    ("M81", "R1", "cho phép danh sách thiếu làm toán hạng của not", db("if isinstance(n.ctx, ast.Load) and isinstance(cha, ast.If) and cha.test is n:", "if isinstance(n.ctx, ast.Load) and (isinstance(cha, ast.If) and cha.test is n or isinstance(cha, ast.UnaryOp) and isinstance(cha.op, ast.Not)):")),
    ("M82", "R2", "dòng R2 không ghi số lần", db("`{nv}` ({so} lần) không bằng", "`{nv}` không bằng")),
    ("M83", "R4", "tệp gốc tuỳ chọn thành bắt buộc", db('if (root / t).exists() or (root / t).is_symlink()]', "if True]")),
    ("M84", "R1", "bỏ qua danh sách thiếu nằm trong hàm lồng", db("    cha_cua = {id(n): c for n, c in nut}\n", "    cha_cua = {id(n): c for n, c in nut}\n    nong = {id(x) for x, _ in _duyet(ham[ten], vao_ham_long=False)}\n",
                                                               "        elif isinstance(n, ast.Name) and n.id == ds:\n", "        elif isinstance(n, ast.Name) and n.id == ds and id(n) in nong:\n")),
    ("M85", "R1", "chỉ gom _dk trong hàm cổng, bỏ qua _dk trong hàm được lần theo", db("isinstance(n.func, ast.Name) and n.func.id == GOM:", 'isinstance(n.func, ast.Name) and n.func.id == GOM and ten.startswith("cmd_"):')),
    ("M86", "R1", "nhãn của _dk chỉ tính khi lời gọi chuyền danh sách thiếu", db("            if n.args[0].value:\n", "            if n.args[0].value and any(isinstance(x, ast.Name) and x.id == ds for x in n.args):\n")),
    ("M87", "R2", "liệt kê không nhận nhãn bọc dấu huyền", db('RE_NHAN = re.compile(rf"{TRAI}{BOC}([KD])([0-9]+)([a-z]?){BOC}{PHAI}")', 'RE_NHAN = re.compile(rf"{TRAI}([KD])([0-9]+)([a-z]?){PHAI}")')),
    ("M88", "R1", "chỉ lần theo danh sách thiếu hai tầng hàm", db("    if (ten, ds) in da_xem:\n", "    if (ten, ds) in da_xem or len(da_xem) >= 3:\n")),
    ("M89", "R1", "chuyền danh sách thiếu cho hàm không phải mức module thì bỏ qua", db(RAISE, "            if isinstance(cha, ast.Call) and isinstance(cha.func, ast.Name) and n in cha.args:\n                continue\n" + RAISE)),
    ("M90", "R1", "_dk làm đối số của một lời gọi khác thì bỏ qua", db("            if not (isinstance(cha, ast.Call) and cha.func is n):", "            if not isinstance(cha, ast.Call):")),
    ("M91", "R1", "thuộc tính append/extend của danh sách thiếu không được gọi thì bỏ qua", db(RAISE, '            if isinstance(cha, ast.Attribute) and cha.attr in ("append", "extend"):\n                continue\n' + RAISE)),
    ("M92", "R2", "dải nối bằng `đến` không nhận đầu mút bọc dấu huyền", db(VONG, VONG + "        if 'đến' in m.group(0) and '`' in m.group(0):\n            continue\n")),
    ("M93", "R2", "dải nối bằng `đến` không nhận đầu mút mang hậu tố", db(VONG, VONG + "        if 'đến' in m.group(0) and (sa or sb):\n            continue\n")),
    ("M94", "R2", "liệt kê phải dùng một loại dấu nối suốt chuỗi", db(LK, LK.replace(":\n", " and (len(chuoi[-1]) < 2 or khoi[chuoi[-1][-2].end():truoc.start()].strip('` ') == khoi[truoc.end():m.start()].strip('` ')):\n"))),
    ("M95", "R2", "dải có khoảng trắng quanh gạch không nhận dấu huyền", db(VONG, VONG + "        if ' ' in m.group(0) and '`' in m.group(0) and 'đến' not in m.group(0):\n            continue\n")),
    ("M96", "R2", "gạch `-` và `—` chỉ nhận cho chữ K", db(VONG, VONG + "        if chu == 'D' and ('-' in m.group(0) or '—' in m.group(0)):\n            continue\n")),
    ("M97", "R2", "liệt kê nối bằng `/` không nhận nhãn bọc dấu huyền", db(LK, LK.replace(":\n", " and not ('/' in khoi[truoc.end():m.start()] and '`' in khoi[truoc.start() - 1:m.end() + 1]):\n"))),
    ("M98", "R2", "liệt kê của chữ D chỉ nhận dấu phẩy", db(LK, LK.replace(":\n", " and (m.group(1) == 'K' or ',' in khoi[truoc.end():m.start()]):\n"))),
    ("M99", "R1", "gán chuỗi (nhiều đích) cho danh sách thiếu cũng nhận", db("    if isinstance(cha, ast.Assign) and cha.targets == [n]:", "    if isinstance(cha, ast.Assign) and n in cha.targets:")),
    ("M100", "R1", "biểu thức gán `:=` cho danh sách thiếu cũng nhận", db("    if isinstance(cha, ast.Assign) and cha.targets == [n]:\n        gt = cha.value\n", "    if isinstance(cha, ast.NamedExpr) and cha.target is n:\n        gt = cha.value\n    elif isinstance(cha, ast.Assign) and cha.targets == [n]:\n        gt = cha.value\n")),
    ("M78", "R5", "bỏ R5 ở protocol", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', 'for ten in (f"{TEP_CONG}#help:{lenh}",):')),
]


def ky_md(k):
    def bt(s):
        return f"`` {s} ``" if "`" in s else f"`{s}`"
    if k[0] == "kdd":
        return f"không đo được; lý do chứa {bt(k[1])}"
    if k[0] == "lech":
        return f"mọi lời khai {k[1]} đang khớp thành lệch: một dòng `R2` cho mỗi cặp (nguồn, nguyên văn), cộng `R5` ở help của cổng và ở protocol; stderr chứa {bt(k[2])}"
    if k[0] == "do":
        ds = "; ".join(f"`{luat}` tại `{nguon}`" for luat, nguon in k[1])
        return f"đúng {len(k[1])} dòng: {ds}" + (f"; stderr chứa {bt(k[2])}" if k[2] else "")
    _, a, b, d = k
    cong = [x for x in (f"khớp K +{a}" if a else "", f"khớp D +{b}" if b else "", f"nguồn {d:+d}" if d else "") if x]
    return "xanh; dòng tóm tắt " + (", ".join(cong) if cong else "bằng cây đã làm")


def in_bang():
    print("| ca | luật | đổi đúng một yếu tố | kỳ vọng | đột biến phải giết |\n|---|---|---|---|---|")
    for ma, luat, mo_ta, _, ky, dbs in CA:
        print(f"| {ma} | {luat} | {mo_ta} | {ky_md(ky)} | {' '.join(dbs)} |")
    print()
    print("| đột biến | luật | mệnh đề bị gỡ (trên nguyên mẫu) | ca đích |\n|---|---|---|---|")
    for ma, luat, mo_ta, _ in DOT_BIEN:
        print(f"| {ma} | {luat} | {mo_ta} | {' '.join(c for c, *_, dbs in CA if ma in dbs)} |")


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
    thay(goc, PL, "(K0–K7, không state)", HELP_K)
    src = NM.read_bytes().decode("utf-8")
    B = nen_cua(nap(src), goc)
    print(f"CÂY ĐÃ LÀM: kiem-merge {len(B['tap']['K'])} chốt, {B['khop']['K']} khớp; kiem-dong-wp {len(B['tap']['D'])} chốt, {B['khop']['D']} khớp; {B['mien']} miễn; {B['nguon']} nguồn")
    for ma, _, _, sua_cay, _, _ in CA:
        shutil.copytree(goc, tam / ma)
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
    ma_db = [m[0] for m in DOT_BIEN]
    loi = [f"ca {ma} chỉ định đột biến không có: {x}" for ma, *_, dbs in CA for x in dbs if x not in ma_db]
    loi += [f"ca {ma} không có đột biến chỉ định" for ma, *_, dbs in CA if not dbs]
    loi += [f"hai đột biến trùng mã {x}" for x in set(ma_db) if ma_db.count(x) > 1]
    cap_dat = 0
    for ma, luat, mo_ta, f in DOT_BIEN:
        s2 = f(src)
        chi_dinh = [c for c, *_, dbs in CA if ma in dbs]
        if not chi_dinh:
            loi.append(f"đột biến {ma} không có ca chỉ định")
        giet, sap, song = [], [], []
        for c in ([x[0] for x in CA] if a.day_du else chi_dinh):
            if not nen[c]:
                continue
            rc, o, e = chay(s2, tam / c)
            (sap if isinstance(rc, str) else giet if not dat(ky_cua[c], B, rc, o, e) else song).append(c)
        hong = [c for c in chi_dinh if c not in giet]
        cap_dat += len(chi_dinh) - len(hong)
        loi += [f"{ma} không giết ca chỉ định {c} ({'SẬP' if c in sap else 'sống'})" for c in hong]
        print(f"{ma} [{luat}] {mo_ta}: giết {len(giet)}: {' '.join(giet) or '—'}" + (f" · SẬP {len(sap)}: {' '.join(sap)}" if sap else "")
              + (f" · chỉ định: {' '.join(chi_dinh)}" if a.day_du else ""))
    tong_cap = sum(len(dbs) for *_, dbs in CA)
    for x in loi:
        print(f"LỖI: {x}")
    print(f"CẶP CHỈ ĐỊNH: {cap_dat}/{tong_cap} là lần giết thật · {len(CA)} ca · {len(DOT_BIEN)} đột biến · {len(loi)} lỗi")
    return 0 if all(nen.values()) and not loi else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Ma trận ca × đột biến của NGUYÊN MẪU wp1610. Bảng 9a và 9b của đặc tả chép từ đầu ra của tệp này.

Dùng: ma_tran.py --kho <clone không shallow> --nen <commit nền> --tam <thư mục tạm CHƯA tồn tại> [--lenh "<lệnh thật>"]
Có `--lenh`: KHÔNG chạy nguyên mẫu; chạy `<lệnh thật> --root <cây>` trên từng cây và chấm theo cùng kỳ vọng (N7 của đặc tả).
Dựng cây "đã làm" = `git archive <nền>` các tệp phạm vi + sửa help của kiem-merge (M2), rồi mỗi ca chép cây ấy và đổi đúng một yếu tố.
Thoát: 0 khi mọi ca đạt (và, không có `--lenh`, mọi đột biến giết ít nhất một ca); 1 khi không; 2 khi không dựng được.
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
A60, A68 = "docs/adr/0060-dieu-kien-merge-va-moc-ready.md", "docs/adr/0068-bat-bien-protocol-va-review-theo-lop.md"
SKL = ".claude/skills/land-packets/SKILL.md"
CA_MOI = "docs/adr/9999-ca.md"
HK, HD = f"{PL}#help:kiem-merge", f"{PL}#help:kiem-dong-wp"
PHAM_VI = [PRO, "docs/adr", ".claude/skills", ".agents/skills", "CLAUDE.md", "AGENTS.md", "CONTEXT.md", PL]
NEN_SO = dict(K=(9, 6), D=(5, 4), mien=4, nguon=84)  # cây "đã làm" trên nền 4a4a6b9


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


def crlf(d):
    for g in PHAM_VI:
        for p in ([d / g] if (d / g).is_file() else sorted((d / g).rglob("*"))):
            if p.is_file():
                p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))


def cr_don(d):
    (d / CA_MOI).write_bytes((d / CA_MOI).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r"))


def nhieu(*fs):
    return lambda d: [f(d) for f in fs]


DK0 = '    _dk("K0 đầu vào neo", k0, thieu)\n'
DK5 = '        _dk("K5 P3", k5, thieu)\n'
D2 = '        thieu.append("D2 chưa land'
D2B = '        thieu.extend(f"D2b {x}" for x in _d2b_kiem(root, bb))'
HELP_K = "(K0–K7 và K2b, không state)"
HELP_D = "(D1–D4 + D2b #1236, không state)"
V2 = '\n\ndef cmd_kiem_merge_v2(a, state_dir):\n    thieu = []\n    _dk("K0 a", None, thieu)\n    _dk("K8 b", None, thieu)\n'
# các nguồn có lời khai K / D khớp trên cây "đã làm" (khi tập chốt đổi, mỗi nguồn ra một dòng R2; hai nguồn neo thêm R5)
NG_K = [("R2", HK), ("R2", SKL), ("R2", PRO), ("R2", A60), ("R2", A68), ("R5", HK), ("R5", PRO)]
NG_D = [("R2", HD), ("R2", SKL), ("R2", PRO), ("R2", A60), ("R5", HD), ("R5", PRO)]


def kdd(ly_do):
    return ("kdd", ly_do)


def do(*dong, co=None):
    return ("do", sorted(dong), co)


def mot(nv, nguon=CA_MOI, luat="R2"):
    return ("do1", luat, nguon, nv)


def xanh(k=0, dd=0, mien=0, nguon=0):
    return ("xanh", k, dd, mien, nguon)


CA = [
    # ---- R1: không đo được
    ("C01", "R1", "tệp cổng vắng", xoa(PL), kdd("FileNotFoundError")),
    ("C02", "R1", "tệp cổng lỗi cú pháp", them(PL, "def (:"), kdd("SyntaxError")),
    ("C03", "R1", "tệp cổng không phải UTF-8", lambda d: (d / PL).write_bytes(b"\xff\xfe" + (d / PL).read_bytes()), kdd("UnicodeDecodeError")),
    ("C04", "R1", "set_defaults(fn=…) trỏ tên không có", sua(PL, "q.set_defaults(fn=cmd_kiem_merge)", "q.set_defaults(fn=khong_co)"), kdd("set_defaults")),
    ("C05", "R1", "hai add_parser cho kiem-merge", sua(PL, '    q.set_defaults(fn=cmd_kiem_merge)\n', '    q.set_defaults(fn=cmd_kiem_merge)\n    q = sub.add_parser("kiem-merge", help="x")\n'), kdd("add_parser")),
    ("C06", "R1", "help không phải chuỗi hằng", sua(PL, HELP_K + '")', HELP_K + '" + str(1))'), kdd("help")),
    ("C07", "R1", "_dk nhận nhãn là biến", sua(PL, DK0, DK0 + '    _dk(TEN_K8, k0, thieu)\n'), kdd("không phải chuỗi hằng")),
    ("C08", "R1", "_dk nhãn sai dạng (`K8: …`)", sua(PL, DK0, DK0 + '    _dk("K8: moi", k0, thieu)\n'), kdd("không nhận ra nhãn")),
    ("C09", "R1", "_dk nhãn khác chữ cái (`M9 …`)", sua(PL, DK0, DK0 + '    _dk("M9 moi", k0, thieu)\n'), kdd("không nhận ra nhãn")),
    ("C10", "R1", "thieu.append không nhãn trong cổng D", sua(PL, D2, '        thieu.append("chưa land")\n' + D2), kdd("không nhận ra nhãn")),
    ("C11", "R1", "thieu.append đầu động trong _d2b", sua(PL, D2B, '        thieu.append(f"{bb}")\n' + D2B), kdd("không nhận ra nhãn")),
    ("C12", "R1", "cổng D còn một nhãn", nhieu(sua(PL, D2, '        thieu2.append("D2 chưa land'), sua(PL, '            thieu.append("D3 git', '            thieu2.append("D3 git'),
                                         sua(PL, '            thieu.append("D4 lease', '            thieu2.append("D4 lease'), sua(PL, "        _d2b(root, bb, thieu)", "        _d2b(root, bb, thieu2)")), kdd("chỉ thấy 1 nhãn")),
    # ---- R1: mã đổi, văn bản đứng yên ⇒ lệch
    ("C13", "R1", "dispatch sang hàm khác có K8", nhieu(sua(PL, "q.set_defaults(fn=cmd_kiem_merge)", "q.set_defaults(fn=cmd_kiem_merge_v2)"), them(PL, V2.strip("\n"))), do(*NG_K, co="['K0', 'K8']")),
    ("C14", "R1", "thêm _dk(\"K8 moi\")", sua(PL, DK0, DK0 + '    _dk("K8 moi", k0, thieu)\n'), do(*NG_K, co="'K8'")),
    ("C15", "R1", "thêm _dk(\"K8\") nhãn trần", sua(PL, DK0, DK0 + '    _dk("K8", k0, thieu)\n'), do(*NG_K, co="'K8'")),
    ("C16", "R1", "thêm thieu.append(\"D5 moi\") trong cổng D", sua(PL, D2, '        thieu.append("D5 moi")\n' + D2), do(*NG_D, co="'D5'")),
    ("C17", "R1", "thêm thieu.append(\"D2c moi\") trong _d2b", sua(PL, D2B, '        thieu.append("D2c moi")\n' + D2B), do(*NG_D, co="'D2c'")),
    ("C18", "R1", "gỡ lời gọi _dk của K5, để lại chuỗi", sua(PL, DK5, '        x = "K5 P3"\n'), do(*NG_K, co="'K4', 'K6'")),
    ("C19", "R1", "thêm _dk(\"\") nhãn rỗng", sua(PL, DK0, DK0 + '    _dk("", k0, [])\n'), xanh()),
    # ---- R2: đỏ, mỗi ca thêm một tệp ADR mới
    ("C20", "R2", "dải thiếu chốt hậu tố", moi("Thử: K0–K7 là đủ."), mot("K0–K7")),
    ("C21", "R2", "hậu tố sai", moi("Thử: K0–K7 và K2c."), mot("K0–K7 và K2c")),
    ("C22", "R2", "nối `-`", moi("Thử: K0-K6."), mot("K0-K6")),
    ("C23", "R2", "nối `–` có dấu cách", moi("Thử: K0 – K6."), mot("K0 – K6")),
    ("C24", "R2", "nối `…`", moi("Thử: K0…K6 nhé."), mot("K0…K6")),
    ("C25", "R2", "nối `đến`", moi("Thử: K0 đến K6."), mot("K0 đến K6")),
    ("C26", "R2", "nối `→`", moi("Thử: K0 → K6."), mot("K0 → K6")),
    ("C27", "R2", "nối `->`", moi("Thử: K0->K6."), mot("K0->K6")),
    ("C28", "R2", "nối `~`", moi("Thử: K0~K6."), mot("K0~K6")),
    ("C29", "R2", "nối `through`", moi("Thử: K0 through K6."), mot("K0 through K6")),
    ("C30", "R2", "bỏ chữ cái thứ hai", moi("Thử: K0–6."), mot("K0–6")),
    ("C31", "R2", "đầu mút bọc dấu huyền", moi("Thử: `K0`–`K6`."), mot("`K0`–`K6`")),
    ("C32", "R2", "liệt kê thiếu bằng `,`", moi("Thử: K0, K1, K2, K3 thôi."), mot("K0, K1, K2, K3")),
    ("C33", "R2", "liệt kê thiếu bằng `/`", moi("Thử: K0/K1/K2 thôi."), mot("K0/K1/K2")),
    ("C34", "R2", "liệt kê thiếu bằng `và`", moi("Thử: K0, K1 và K2 thôi."), mot("K0, K1 và K2")),
    ("C35", "R2", "dải lạ `D1–D7` ở tệp không có dòng miễn", moi("Các quyết định D1–D7."), mot("D1–D7")),
    ("C36", "R2", "số 0 đứng đầu", moi("Thử: K00–K07 và K2b."), mot("K00–K07 và K2b")),
    ("C37", "R2", "dải lệch bị ngắt dòng, in nguyên văn đã gộp", moi("Thử: K0 đến\n   K6 nhé."), mot("K0 đến K6")),
    ("C38", "R2", "dải và phần kèm ở hai đoạn", moi("Thử: K0–K7\n\nvà K2b."), mot("K0–K7")),
    ("C39", "R2", "như C38, cả cây CRLF", nhieu(moi("Thử: K0–K7\n\nvà K2b."), crlf), mot("K0–K7")),
    ("C40", "R2", "dải và phần kèm ở hai mục danh sách", moi("- Thử: K0–K7\n- và K2b."), mot("K0–K7")),
    ("C41", "R2", "liệt kê trộn hai chữ cái", moi("Thử: K0, K1, K2, D1, D2, D3 thôi."), do(("R2", CA_MOI), ("R2", CA_MOI), co="`D1, D2, D3`")),
    ("C42", "R2", "đúng nhưng ngoài dạng chuẩn", moi("Thử: K0–K7 (và K2b)."), mot("K0–K7")),
    # ---- R2: xanh
    ("C43", "R2", "dạng chuẩn bị ngắt dòng", moi("Thử: K0–K7\nvà\nK2b."), xanh(k=1, nguon=1)),
    ("C44", "R2", "kèm bằng `,`", moi("Thử: K0–K7, K2b."), xanh(k=1, nguon=1)),
    ("C45", "R2", "kèm bằng `+`", moi("Thử: K0–K7 + K2b."), xanh(k=1, nguon=1)),
    ("C46", "R2", "liệt kê đủ chín nhãn", moi("Thử: K0, K1, K2, K2b, K3, K4, K5, K6 và K7."), xanh(k=1, nguon=1)),
    ("C47", "R2", "trích dẫn bị ngắt dòng", moi("> Thử: K0–K7\n> và K2b."), xanh(k=1, nguon=1)),
    ("C48", "R2", "nhãn lẻ và nhóm hai nhãn", moi("K5 chỉ khi K3 không đỏ. K2, K2b cùng đọc CI."), xanh(nguon=1)),
    ("C49", "R2", "không phải nhãn chốt", moi("SDK1-2 và COVID19-20; K2 - 3 lần.\n\n- xem K3\n- K5 sau\n\n| K1 |\n| K3 |"), xanh(nguon=1)),
    ("C50", "R2", "dạng chuẩn của cổng D", moi("Thử: D1–D4 và D2b."), xanh(dd=1, nguon=1)),
    # ---- R3
    ("C51", "R3", "mục miễn không còn gì để miễn", sua(A64, "D1–D3", "các quyết định"), mot("D1–D3", A64, "R3")),
    ("C52", "R3", "vượt số lần của mục miễn", them(A67, "Thử: K0–K7 lần hai."), mot("K0–K7", A67, "R3")),
    # ---- R4
    ("C53", "R4", "protocol vắng", xoa(PRO), kdd("thiếu")),
    ("C54", "R4", "docs/adr vắng", xoa("docs/adr"), kdd("thiếu")),
    ("C55", "R4", "tệp phạm vi không phải UTF-8", lambda d: (d / "CONTEXT.md").write_bytes((d / "CONTEXT.md").read_bytes() + b"\xff\n"), kdd("CONTEXT.md: UnicodeDecodeError")),
    ("C56", "R4", "AGENTS.md là thư mục", nhieu(xoa("AGENTS.md"), lambda d: (d / "AGENTS.md").mkdir()), kdd("AGENTS.md: có mặt nhưng không phải tệp thường")),
    ("C57", "R4", "gốc .claude/skills", them(".claude/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".claude/skills/x/SKILL.md")),
    ("C58", "R4", "gốc .agents/skills", them(".agents/skills/x/SKILL.md", "Thử: K0–K7."), mot("K0–K7", ".agents/skills/x/SKILL.md")),
    ("C59", "R4", "CLAUDE.md", them("CLAUDE.md", "Thử: K0–K7."), mot("K0–K7", "CLAUDE.md")),
    ("C60", "R4", "AGENTS.md", them("AGENTS.md", "Thử: K0–K7."), mot("K0–K7", "AGENTS.md")),
    ("C61", "R4", "CONTEXT.md", them("CONTEXT.md", "Thử: K0–K7."), mot("K0–K7", "CONTEXT.md")),
    ("C62", "R4", "thư mục con của docs/adr", them("docs/adr/con/x.md", "Thử: K0–K7."), mot("K0–K7", "docs/adr/con/x.md")),
    ("C63", "R4", "ngoài phạm vi: ops/", them("ops/x.md", "Thử: K0–K7."), xanh()),
    ("C64", "R4", "ngoài phạm vi: docs/ ngoài protocol và adr", them("docs/x.md", "Thử: K0–K7."), xanh()),
    ("C65", "R4", "ngoài phạm vi: tệp test", them(".claude/dev/packet_loop_test.py", "# K0–K7"), xanh()),
    # ---- R5
    ("C66", "R5", "help kiem-merge không còn lời khai", sua(PL, HELP_K, "(không state)"), mot(None, HK, "R5")),
    ("C67", "R5", "help kiem-dong-wp thiếu D2b", sua(PL, HELP_D, "(D1–D4 #1236, không state)"), do(("R2", HD), ("R5", HD), co="`D1–D4`")),
    ("C68", "R5", "protocol không còn lời khai D", sua(PRO, "D1–D4 và D2b", "các chốt D"), mot(None, PRO, "R5")),
    # ---- nền Windows, tích hợp
    ("C69", "W", "cả cây CRLF", crlf, xanh()),
    ("C70", "W", "protocol mở đầu bằng BOM", lambda d: (d / PRO).write_bytes(b"\xef\xbb\xbf" + (d / PRO).read_bytes()), xanh()),
    ("C71", "TH", "cây đã làm, nguyên trạng", lambda d: None, xanh()),
    ("C72", "R2", "dải ở tiêu đề, phần kèm ở dòng ngay dưới", moi("## Thử K0–K7\nvà K2b."), mot("K0–K7")),
    ("C73", "W", "dải và phần kèm ở hai đoạn, tệp xuống dòng bằng CR đơn", nhieu(moi("Thử: K0–K7\n\nvà K2b."), cr_don), mot("K0–K7")),
]

RE_LECH = re.compile(r"^  LỆCH  (R[0-9])(?: bảng miễn:)? (.+?): ")


def dat(ky, rc, out, err):
    lech = [x for x in err.splitlines() if x.startswith("  LỆCH  ")]
    if ky[0] == "xanh":
        _, k, dd, mien, nguon = ky
        mong = (f"chot-khop-ma: sạch — kiem-merge {NEN_SO['K'][0]} chốt, {NEN_SO['K'][1] + k} lời khai khớp; kiem-dong-wp {NEN_SO['D'][0]} chốt, "
                f"{NEN_SO['D'][1] + dd} lời khai khớp; {NEN_SO['mien'] + mien} miễn; {NEN_SO['nguon'] + nguon} nguồn")
        return rc == 0 and not err.strip() and out.strip().splitlines()[-1:] == [mong]
    if ky[0] == "kdd":
        d = [x for x in err.splitlines() if "KHÔNG ĐO ĐƯỢC:" in x]
        return rc == 9 and not lech and len(d) == 1 and ky[1] in d[0] and not out.strip()
    cap = sorted((m.group(1), m.group(2)) for m in map(RE_LECH.match, lech) if m)
    if rc != 9 or len(cap) != len(lech) or "KHÔNG ĐO ĐƯỢC" in err:
        return False
    if ky[0] == "do1":
        _, luat, nguon, nv = ky
        return cap == [(luat, nguon)] and (nv is None or f"`{nv}`" in lech[0])
    return cap == ky[1] and (ky[2] is None or ky[2] in err)


def chay(src, root):
    ns = {"__name__": "nm", "__file__": str(NM)}
    out, err, argv = io.StringIO(), io.StringIO(), sys.argv
    out.reconfigure = err.reconfigure = lambda **k: None
    sys.argv = ["nm", "--root", str(root)]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            exec(compile(src, "nm.py", "exec"), ns)
            rc = ns["main"]()
    except SystemExit as ex:
        rc = ex.code
    except Exception as ex:  # nguyên mẫu sập = ca không đạt, ghi rõ để khỏi đọc nhầm thành "đỏ đúng"
        rc, _ = f"SẬP:{type(ex).__name__}", err.write(f"SẬP {type(ex).__name__}: {ex}\n")
    finally:
        sys.argv = argv
    return rc, out.getvalue(), err.getvalue()


def db(a, b):
    def f(s):
        assert s.count(a) == 1, (a, s.count(a))
        return s.replace(a, b)
    return f


DOT_BIEN = [
    ("M01", "không gộp nhãn kèm sau dải", db("while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:", "while False:")),
    ("M02", "so tập con thay cho bằng", db("dung = nhan == tap[chu]", "dung = nhan <= tap[chu]")),
    ("M03", "bảng miễn không báo vượt số lần", db("if co != so:", "if co < so:")),
    ("M04", "bảng miễn không báo mục chết", db("if co != so:", "if co > so:")),
    ("M05", "bảng miễn bỏ đường dẫn", db("co = la.pop((ten, nv), 0)", "co = sum(la.pop(k) for k in [k for k in la if k[1] == nv])")),
    ("M06", "không đo được trả sạch", db('print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)\n        return RC_ADR', 'print(f"chot-khop-ma: sạch — {ex}")\n        return RC_OK')),
    ("M07", "bỏ gộp khoảng trắng trong khối", db('khoi.append(" ".join(" ".join(dang).split()))', 'khoi.append("\\n".join(dang))')),
    ("M08", "bỏ gốc .claude/skills", db('for goc in (".claude/skills", ".agents/skills"):', 'for goc in (".agents/skills",):')),
    ("M09", "bỏ gốc .agents/skills", db('for goc in (".claude/skills", ".agents/skills"):', 'for goc in (".claude/skills",):')),
    ("M10", "bỏ CLAUDE.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("AGENTS.md", "CONTEXT.md")')),
    ("M11", "bỏ AGENTS.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("CLAUDE.md", "CONTEXT.md")')),
    ("M12", "bỏ CONTEXT.md", db('for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md")', 'for t in ("CLAUDE.md", "AGENTS.md")')),
    ("M13", "docs/adr không đệ quy", db('adr.rglob("*.md")', 'adr.glob("*.md")')),
    ("M14", "R1 không lần theo hàm nhận danh sách thiếu", db("                _gom(ham, n.func.id, chu, ts[vt[0]] if vt else tk[0], da_xem, nhan)", "                pass")),
    ("M15", "R1 lấy hàm cổng theo tên cứng, bỏ dispatch", db("fn[lenh] = d[0].id", 'fn[lenh] = {"kiem-merge": "cmd_kiem_merge", "kiem-dong-wp": "cmd_kiem_dong_wp"}[lenh]')),
    ("M16", "R1 bỏ qua _dk có đối số không hằng", db('                raise KhongDo(f"{cho}: đối số đầu của {GOM} không phải chuỗi hằng")', "                continue")),
    ("M17", "R1 bỏ qua nhãn không nhận ra thay vì không đo được", db('        raise KhongDo(f"{cho}: không nhận ra nhãn chốt {chu} ở đầu {s!r}")\n    return m.group(1)', '        return None\n    return m.group(1)')),
    ("M18", "R1 không đòi tối thiểu hai nhãn", db("if len(nhan) < 2:", "if False:")),
    ("M19", "R1 bỏ kiểm help là chuỗi hằng duy nhất", db("if lenh in helps or len(h) != 1 or not (isinstance(h[0], ast.Constant) and isinstance(h[0].value, str)):", "if False:")),
    ("M20", "bỏ R5 ở help", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', "for ten in (PROTO,):")),
    ("M21", "bỏ R5 ở protocol", db('for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):', 'for ten in (f"{TEP_CONG}#help:{lenh}",):')),
    ("M22", "bỏ dạng liệt kê", db("        if len(c) >= 3:", "        if False:")),
    ("M23", "liệt kê tính từ hai nhãn", db("        if len(c) >= 3:", "        if len(c) >= 2:")),
    ("M24", "bỏ đổi CRLF", db('van.replace("\\r\\n", "\\n").replace("\\r", "\\n")', "van")),
    ("M25", "bỏ biên trái của nhãn", db('TRAI, PHAI = r"(?<!\\w)", r"(?![0-9A-Za-z])"', 'TRAI, PHAI = r"", r"(?![0-9A-Za-z])"')),
    ("M26", "mục danh sách không mở khối mới", db("        elif m := RE_DAU_DS.match(d):\n            dong_lai()\n", "        elif m := RE_DAU_DS.match(d):\n")),
    ("M27", "không bỏ tiền tố trích dẫn", db('d = RE_TRICH.sub("", d, count=1) if RE_TRICH.match(d) else d', "d = d")),
    ("M28", "bỏ luật số 0 đứng đầu", db('    rong = len(a) if (len(a) > 1 and a[0] == "0") or (len(b) > 1 and b[0] == "0") else 0', "    rong = 0")),
    ("M29", "dạng bỏ chữ cái nhận cả khi có dấu cách", db(r"|{TRAI}{BOC}([KD])([0-9]+){GACH}([0-9]+){BOC}{PHAI}", r"|{TRAI}{BOC}([KD])([0-9]+)\s*{GACH}\s*([0-9]+){BOC}{PHAI}")),
    ("M30", "tệp tuỳ chọn không phải tệp thường thì bỏ qua", db('            raise KhongDo(f"{p.relative_to(root).as_posix()}: có mặt nhưng không phải tệp thường")', "            pass")),
    ("M31", "liệt kê trộn chữ cái thì bỏ qua", db("and truoc.group(1) == m.group(1):", ":")),
    ("M32", "tiêu đề không mở khối mới", db('        elif d.lstrip().startswith("#"):', '        elif False:')),
]


def main():
    ap = argparse.ArgumentParser()
    for x in ("--kho", "--nen", "--tam"):
        ap.add_argument(x, required=True)
    ap.add_argument("--lenh")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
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
    for ma, _, _, sua_cay, _ in CA:
        shutil.copytree(goc, tam / ma)
        sua_cay(tam / ma)
    if a.lenh:
        def that(_, root):
            r = subprocess.run([*shlex.split(a.lenh), "--root", str(root)], capture_output=True)
            return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
        mot_luot = that
    else:
        mot_luot = chay
    nen = {ma: dat(ky, *mot_luot(src, tam / ma)) for ma, _, _, _, ky in CA}
    for ma, luat, mo_ta, _, ky in CA:
        if not nen[ma]:
            rc, o, e = mot_luot(src, tam / ma)
            print(f"KHÔNG ĐẠT {ma} [{luat}] {mo_ta}: rc={rc}\n    " + (o + e).strip().replace("\n", "\n    ")[:900])
    if a.lenh:
        print(f"LỆNH THẬT: {sum(nen.values())}/{len(CA)} ca đạt")
        return 0 if all(nen.values()) else 1
    print(f"NỀN: {sum(nen.values())}/{len(CA)} ca đạt trên nguyên mẫu gốc")
    song = 0
    for ma, mo_ta, f in DOT_BIEN:
        s2 = f(src)
        giet = [c for c, _, _, _, ky in CA if nen[c] and not dat(ky, *chay(s2, tam / c))]
        song += not giet
        print(f"{ma} {mo_ta}: " + (f"giết {len(giet)}: {' '.join(giet)}" if giet else "SỐNG"))
    print(f"ĐỘT BIẾN: {len(DOT_BIEN) - song}/{len(DOT_BIEN)} bị giết")
    return 0 if all(nen.values()) and not song else 1


if __name__ == "__main__":
    sys.exit(main())

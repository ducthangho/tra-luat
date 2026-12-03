#!/usr/bin/env python3
"""NGUYÊN MẪU của đặc tả wp1610 — KHÔNG phải bản thi công. Dùng để đo số nền và chứng minh hợp đồng R1–R5 làm được.

Dùng: chot_khop_ma.py --root <gốc kho> [--mien-rong] [--liet-ke] [--nhom-le]
`--nhom-le` chỉ IN các khối có từ ba nhãn của cổng nằm ngoài mọi lời khai (phương án đã đo rồi bỏ, mục 15 của đặc tả); không đổi mã thoát.
Thoát: 0 sạch · 9 lệch hoặc KHÔNG ĐO ĐƯỢC (dòng lỗi mở bằng `chot-khop-ma: KHÔNG ĐO ĐƯỢC:` khi không đo được).
"""
import argparse
import ast
import re
import sys
from pathlib import Path

RC_OK, RC_ADR = 0, 9
TEP_CONG = ".claude/dev/packet_loop.py"
PROTO = "docs/PROTOCOL_DA_PHIEN.md"
CONG = (("kiem-merge", "K"), ("kiem-dong-wp", "D"))  # (tên lệnh, chữ cái nhãn); hàm cổng lấy từ set_defaults(fn=…)
GOM, DS_THIEU = "_dk", "thieu"                       # hàm gom chốt và tên danh sách thiếu của hàm cổng
# R3 — bảng miễn: (đường dẫn, nguyên văn sau khi gộp khoảng trắng, số lần, lý do)
MIEN = (
    ("docs/adr/0008-topology-shard-hop-nhat-va-partial-trung-thuc.md", "D1–D7", 1, "quyết định grill D1–D7, không phải chốt của kiem-dong-wp"),
    ("docs/adr/0063-merge-spec-ref-va-human-audit.md", "K0/K2/K3/K5/K6/K7", 1, "tập con có chủ đích; ADR0063_ANCHORS đòi nguyên văn"),
    ("docs/adr/0064-nlm-tu-nap-lai-co-dieu-kien-phien-cloud.md", "D1–D3", 1, "quyết định D1–D3 của ADR-0064"),
    ("docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md", "K0–K7", 1, "giá trị mẫu trong ví dụ YAML (Q4)"),
)
BOC = r"[`*_]*"
TRAI, PHAI = r"(?<!\w)", r"(?![0-9A-Za-z])"
GACH = r"(?:[-‐-―−]+|~|…|\.\.\.?|→|->)"
CHU_NOI = r"(?:đến|den|tới|toi|to|through|thru)"
RE_DAI = re.compile(rf"{TRAI}{BOC}([KD])([0-9]+){BOC}(?:\s*{GACH}\s*|\s+{CHU_NOI}\s+){BOC}\1([0-9]+){BOC}{PHAI}"
                    rf"|{TRAI}{BOC}([KD])([0-9]+){GACH}([0-9]+){BOC}{PHAI}")
RE_KEM = re.compile(rf"\s*(?:và|\+|,|cùng|and|&)\s*{BOC}([KD])([0-9]+)([a-z]?){BOC}{PHAI}")
RE_NHAN = re.compile(rf"{TRAI}{BOC}([KD])([0-9]+)([a-z]?){BOC}{PHAI}")
RE_NOI_LK = re.compile(r"\s*(?:,\s*và|,|/|và)\s*")
RE_NHAN_DAU = re.compile(r"([A-Z][0-9]+[a-z]?)(?: |\Z)")
RE_DAU_DS = re.compile(r"\s*(?:[-*+]|[0-9]+[.)])\s+")
RE_TRICH = re.compile(r"\s*(?:>\s?)+")


class KhongDo(Exception):
    pass


def _chuoi_dau(n):
    """Phần hằng mở đầu của một biểu thức chuỗi; None khi không phải chuỗi có đầu hằng."""
    if isinstance(n, ast.GeneratorExp):
        n = n.elt
    if isinstance(n, ast.Constant) and isinstance(n.value, str):
        return n.value
    if isinstance(n, ast.JoinedStr) and n.values and isinstance(n.values[0], ast.Constant) and isinstance(n.values[0].value, str):
        return n.values[0].value
    return None


def _nhan(s, chu, cho):
    m = RE_NHAN_DAU.match(s) if s is not None else None
    if not m or m.group(1)[0] != chu:
        raise KhongDo(f"{cho}: không nhận ra nhãn chốt {chu} ở đầu {s!r}")
    return m.group(1)


def _gom(ham, ten, chu, ds, da_xem, nhan):
    """Gom nhãn trong hàm mức module `ten`, với `ds` là tên biến giữ danh sách thiếu trong hàm ấy."""
    if (ten, ds) in da_xem:
        return
    da_xem.add((ten, ds))
    for n in ast.walk(ham[ten]):
        if not isinstance(n, ast.Call):
            continue
        cho = f"{ten} dòng {n.lineno}"
        if isinstance(n.func, ast.Name) and n.func.id == GOM:
            if not (n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)):
                raise KhongDo(f"{cho}: đối số đầu của {GOM} không phải chuỗi hằng")
            if n.args[0].value:
                nhan.add(_nhan(n.args[0].value, chu, cho))
        elif isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == ds and n.func.attr in ("append", "extend"):
            if len(n.args) != 1:
                raise KhongDo(f"{cho}: {ds}.{n.func.attr} không có đúng một đối số")
            nhan.add(_nhan(_chuoi_dau(n.args[0]), chu, cho))
        elif isinstance(n.func, ast.Name) and n.func.id in ham and n.func.id != GOM:
            vt = [i for i, x in enumerate(n.args) if isinstance(x, ast.Name) and x.id == ds]
            tk = [k.arg for k in n.keywords if isinstance(k.value, ast.Name) and k.value.id == ds]
            if vt or tk:
                ts = [x.arg for x in ham[n.func.id].args.posonlyargs + ham[n.func.id].args.args]
                if len(vt) + len(tk) != 1 or (vt and vt[0] >= len(ts)) or (tk and tk[0] is None):
                    raise KhongDo(f"{cho}: không lần được tham số nhận {ds} của {n.func.id}")
                _gom(ham, n.func.id, chu, ts[vt[0]] if vt else tk[0], da_xem, nhan)


def tap_chot(root: Path):
    """R1: tập chốt từng cổng, đọc từ cấu trúc mã. Trả ({chữ: frozenset nhãn}, {tên lệnh: help})."""
    try:
        cay = ast.parse((root / TEP_CONG).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as ex:
        raise KhongDo(f"{TEP_CONG}: {type(ex).__name__}")
    ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
    lenh_cong, helps, fn = {c[0] for c in CONG}, {}, {}
    for f in ham.values():
        bien, cau = {}, sorted((n for n in ast.walk(f) if isinstance(n, (ast.Assign, ast.Expr))), key=lambda n: (n.lineno, n.col_offset))
        for n in cau:
            g = n.value
            if not isinstance(g, ast.Call) or not isinstance(g.func, ast.Attribute):
                continue
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                la_ap = g.func.attr == "add_parser" and g.args and isinstance(g.args[0], ast.Constant) and g.args[0].value in lenh_cong
                bien[n.targets[0].id] = g.args[0].value if la_ap else None
                if la_ap:
                    lenh = g.args[0].value
                    h = [k.value for k in g.keywords if k.arg == "help"]
                    if lenh in helps or len(h) != 1 or not (isinstance(h[0], ast.Constant) and isinstance(h[0].value, str)):
                        raise KhongDo(f"add_parser của {lenh} trùng, hoặc help không phải đúng một chuỗi hằng")
                    helps[lenh] = h[0].value
            elif g.func.attr == "set_defaults" and isinstance(g.func.value, ast.Name) and bien.get(g.func.value.id):
                lenh = bien[g.func.value.id]
                d = [k.value for k in g.keywords if k.arg == "fn"]
                if lenh in fn or len(d) != 1 or not (isinstance(d[0], ast.Name) and d[0].id in ham):
                    raise KhongDo(f"set_defaults(fn=…) của {lenh} trùng, hoặc không trỏ một hàm mức module")
                fn[lenh] = d[0].id
    if set(helps) != lenh_cong or set(fn) != lenh_cong:
        raise KhongDo("thiếu add_parser hoặc set_defaults(fn=…) của một cổng")
    tap = {}
    for lenh, chu in CONG:
        nhan = set()
        _gom(ham, fn[lenh], chu, DS_THIEU, set(), nhan)
        if len(nhan) < 2:
            raise KhongDo(f"{fn[lenh]}: chỉ thấy {len(nhan)} nhãn {chu}")
        tap[chu] = frozenset(nhan)
    return tap, helps


def khoi_van(van: str):
    """R2: cắt một nguồn thành khối. Dòng trống, tiêu đề và mỗi mục danh sách mở một khối mới; bỏ tiền tố trích dẫn."""
    khoi, dang = [], []

    def dong_lai():
        if dang:
            khoi.append(" ".join(" ".join(dang).split()))
            dang.clear()

    for d in van.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        d = RE_TRICH.sub("", d, count=1) if RE_TRICH.match(d) else d
        if not d.strip():
            dong_lai()
        elif d.lstrip().startswith("#"):
            dong_lai()
            dang.append(d)
            dong_lai()
        elif m := RE_DAU_DS.match(d):
            dong_lai()
            dang.append(d[m.end():])
        else:
            dang.append(d)
    dong_lai()
    return [k for k in khoi if k]


def _mo(chu, a, b):
    rong = len(a) if (len(a) > 1 and a[0] == "0") or (len(b) > 1 and b[0] == "0") else 0
    return {f"{chu}{i:0{rong}d}" for i in range(int(a), int(b) + 1)}


def loi_khai(khoi: str):
    """R2: mọi lời khai tập trong một khối ⇒ ([(chữ, frozenset nhãn, nguyên văn)], [khoảng đã nhận])."""
    ra, che = [], []
    for m in RE_DAI.finditer(khoi):
        chu, a, b = (m.group(1), m.group(2), m.group(3)) if m.group(1) else (m.group(4), m.group(5), m.group(6))
        if not int(a) < int(b) <= int(a) + 99:
            continue
        nhan, cuoi = _mo(chu, a, b), m.end()
        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:
            nhan.add(k.group(1) + k.group(2) + k.group(3))
            cuoi = k.end()
        ra.append((chu, frozenset(nhan), khoi[m.start():cuoi]))
        che.append((m.start(), cuoi))
    chuoi, truoc = [], None
    for m in RE_NHAN.finditer(khoi):
        if any(a <= m.start() < b for a, b in che):
            truoc = None
            continue
        if truoc is not None and RE_NOI_LK.fullmatch(khoi, truoc.end(), m.start()) and truoc.group(1) == m.group(1):
            chuoi[-1].append(m)
        else:
            chuoi.append([m])
        truoc = m
    for c in chuoi:
        if len(c) >= 3:
            ra.append((c[0].group(1), frozenset(x.group(1) + x.group(2) + x.group(3) for x in c), khoi[c[0].start():c[-1].end()]))
            che.append((c[0].start(), c[-1].end()))
    return ra, che


def nhom_le(khoi: str, che, tap):
    """CHẨN ĐOÁN (không thuộc hợp đồng): nhãn của cổng nằm ngoài mọi lời khai; từ ba nhãn khác nhau cùng chữ trong một khối."""
    ra = []
    for chu in sorted(tap):
        ds = [m for m in RE_NHAN.finditer(khoi) if m.group(1) == chu and (chu + m.group(2) + m.group(3)) in tap[chu]
              and not any(a <= m.start() < b for a, b in che)]
        if len({m.group(2) + m.group(3) for m in ds}) >= 3:
            ra.append((chu, " ".join(dict.fromkeys(chu + m.group(2) + m.group(3) for m in ds))))
    return ra


def tep_pham_vi(root: Path):
    """R4: danh sách tệp văn bản thuộc phạm vi."""
    proto, adr = root / PROTO, root / "docs/adr"
    if not proto.is_file() or not adr.is_dir():
        raise KhongDo(f"thiếu {PROTO} hoặc docs/adr/")
    ds = [proto, *sorted(p for p in adr.rglob("*.md"))]
    for goc in (".claude/skills", ".agents/skills"):
        ds += sorted((root / goc).glob("*/SKILL.md"))
    ds += [root / t for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md") if (root / t).exists() or (root / t).is_symlink()]
    for p in ds:
        if not p.is_file():
            raise KhongDo(f"{p.relative_to(root).as_posix()}: có mặt nhưng không phải tệp thường")
    return ds


def kiem(root: Path, mien=MIEN):
    tap, helps = tap_chot(root)
    nguon = []
    for p in tep_pham_vi(root):
        try:
            nguon.append((p.relative_to(root).as_posix(), p.read_bytes().decode("utf-8")))
        except (OSError, UnicodeDecodeError) as ex:
            raise KhongDo(f"{p.relative_to(root).as_posix()}: {type(ex).__name__}")
    nguon += [(f"{TEP_CONG}#help:{lenh}", h) for lenh, h in sorted(helps.items())]
    loi, la, chi_tiet, le = [], {}, [], []
    khop = {(ten, chu): 0 for ten, _ in nguon for chu in tap}
    for ten, van in nguon:
        for k in khoi_van(van):
            lk, che = loi_khai(k)
            for chu, nhan, nv in lk:
                dung = nhan == tap[chu]
                chi_tiet.append((ten, nv, "khớp" if dung else "lệch"))
                if dung:
                    khop[(ten, chu)] += 1
                else:
                    la[(ten, nv)] = la.get((ten, nv), 0) + 1
            le += [(ten, nv) for _, nv in nhom_le(k, che, tap)]
    da_mien = 0
    for ten, nv, so, _ in mien:
        co = la.pop((ten, nv), 0)
        if co != so:
            loi.append(f"R3 bảng miễn: {ten}: `{nv}` khai {so} lần, đo được {co}")
        da_mien += co
    for (ten, nv), so in sorted(la.items()):
        chu = re.search(r"[KD]", nv).group(0)
        loi.append(f"R2 {ten}: `{nv}` ({so} lần) không bằng tập chốt của mã {sorted(tap[chu])} và không có trong bảng miễn")
    for lenh, chu in CONG:  # R5: nguồn neo phải có lời khai khớp
        for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):
            if not khop[(ten, chu)]:
                loi.append(f"R5 {ten}: không có lời khai nào khớp tập chốt của {lenh} {sorted(tap[chu])}")
    tong = {chu: sum(v for (_, c), v in khop.items() if c == chu) for chu in tap}
    return tap, tong, da_mien, loi, chi_tiet, len(nguon), le


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--mien-rong", action="store_true")
    ap.add_argument("--liet-ke", action="store_true")
    ap.add_argument("--nhom-le", action="store_true")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    try:
        tap, khop, da_mien, loi, ct, so_nguon, le = kiem(Path(a.root), () if a.mien_rong else MIEN)
    except KhongDo as ex:
        print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)
        return RC_ADR
    if a.liet_ke:
        for ten, nv, kq in ct:
            print(f"  {kq}\t{ten}\t{nv}")
    if a.nhom_le:
        for ten, nv in le:
            print(f"  nhóm lẻ\t{ten}\t{nv}")
    for x in loi:
        print(f"  LỆCH  {x}", file=sys.stderr)
    tom = "; ".join(f"{lenh} {len(tap[chu])} chốt, {khop[chu]} lời khai khớp" for lenh, chu in CONG)
    if loi:
        print(f"chot-khop-ma: {len(loi)} lỗi — {tom}; {da_mien} miễn; {so_nguon} nguồn", file=sys.stderr)
        return RC_ADR
    print(f"chot-khop-ma: sạch — {tom}; {da_mien} miễn; {so_nguon} nguồn")
    return RC_OK


if __name__ == "__main__":
    sys.exit(main())

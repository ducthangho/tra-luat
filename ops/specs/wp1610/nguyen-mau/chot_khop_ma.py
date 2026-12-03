#!/usr/bin/env python3
"""NGUYÊN MẪU của đặc tả wp1610 — KHÔNG phải bản thi công. Dùng để đo số nền và chứng minh hợp đồng R1–R5 làm được.

Dùng: chot_khop_ma.py --root <gốc kho> [--mien-rong] [--liet-ke]
Thoát: 0 sạch · 9 lệch hoặc KHÔNG ĐO ĐƯỢC (dòng lỗi mở bằng `KHÔNG ĐO ĐƯỢC:` khi không đo được).
"""
import argparse
import ast
import re
import sys
from pathlib import Path

RC_OK, RC_ADR = 0, 9
TEP_CONG = ".claude/dev/packet_loop.py"
# (tên lệnh, hàm cổng, chữ cái nhãn)
CONG = (("kiem-merge", "cmd_kiem_merge", "K"), ("kiem-dong-wp", "cmd_kiem_dong_wp", "D"))
# R3 — bảng miễn: (đường dẫn, lời khai nguyên văn sau khi gộp khoảng trắng, số lần, lý do)
MIEN = (
    ("docs/adr/0008-topology-shard-hop-nhat-va-partial-trung-thuc.md", "D1–D7", 1, "quyết định grill D1–D7, không phải chốt của kiem-dong-wp"),
    ("docs/adr/0063-merge-spec-ref-va-human-audit.md", "K0/K2/K3/K5/K6/K7", 1, "tập con có chủ đích; ADR0063_ANCHORS đòi nguyên văn"),
    ("docs/adr/0064-nlm-tu-nap-lai-co-dieu-kien-phien-cloud.md", "D1–D3", 1, "quyết định D1–D3 của ADR-0064"),
    ("docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md", "K0–K7", 1, "giá trị mẫu trong ví dụ YAML (Q4)"),
)
BOC = r"[`*_]*"
NHAN = r"([KD])([0-9]+)([a-z]?)"
NOI = r"(?:[-‐-―−]+|~|…|\.\.\.?|→|->|đến|den|tới|toi|to|through|thru)"
RE_DAI = re.compile(rf"{BOC}([KD])([0-9]+){BOC}\s*{NOI}\s*{BOC}(?:\1)?([0-9]+){BOC}")
RE_KEM = re.compile(rf"\s*(?:và|\+|,|cùng|and|&)\s*{BOC}{NHAN}{BOC}(?![0-9A-Za-z])")
RE_LIET_KE = re.compile(rf"{BOC}{NHAN}{BOC}(?:\s*(?:,|/|và)\s*{BOC}{NHAN}{BOC}){{2,}}(?![0-9A-Za-z])")
RE_NHAN_DAU = re.compile(r"([KD][0-9]+[a-z]?) ")


class KhongDo(Exception):
    pass


def _chuoi_dau(n):
    if isinstance(n, ast.Constant) and isinstance(n.value, str):
        return n.value
    if isinstance(n, ast.JoinedStr) and n.values and isinstance(n.values[0], ast.Constant) and isinstance(n.values[0].value, str):
        return n.values[0].value
    return None


def tap_chot(root: Path):
    """R1: tập chốt từng cổng, đọc từ cấu trúc mã. Trả ({chữ: frozenset nhãn}, {tên lệnh: help})."""
    p = root / TEP_CONG
    try:
        cay = ast.parse(p.read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as ex:
        raise KhongDo(f"{TEP_CONG}: {type(ex).__name__}")
    ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
    tap, helps = {}, {}
    for lenh, ten, chu in CONG:
        if ten not in ham:
            raise KhongDo(f"không có hàm {ten}")
        goi = {n.func.id for n in ast.walk(ham[ten]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)} & set(ham)
        nhan = set()
        for h in [ten, *sorted(goi)]:
            for n in ast.walk(ham[h]):
                s = _chuoi_dau(n)
                m = RE_NHAN_DAU.match(s) if s else None
                if m and m.group(1)[0] == chu:
                    nhan.add(m.group(1))
        if len(nhan) < 2:
            raise KhongDo(f"{ten}: chỉ thấy {len(nhan)} nhãn {chu}")
        tap[chu] = frozenset(nhan)
    for n in ast.walk(cay):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_parser" and n.args
                and isinstance(n.args[0], ast.Constant) and n.args[0].value in {c[0] for c in CONG}):
            h = [k.value for k in n.keywords if k.arg == "help"]
            if len(h) != 1 or not (isinstance(h[0], ast.Constant) and isinstance(h[0].value, str)):
                raise KhongDo(f"help của {n.args[0].value} không phải chuỗi hằng")
            if n.args[0].value in helps:
                raise KhongDo(f"hai add_parser cho {n.args[0].value}")
            helps[n.args[0].value] = h[0].value
    if set(helps) != {c[0] for c in CONG}:
        raise KhongDo("thiếu add_parser của một cổng")
    return tap, helps


def loi_khai(doan: str):
    """R2: mọi lời khai tập trong một đoạn đã gộp khoảng trắng ⇒ [(chữ, frozenset nhãn, nguyên văn)]."""
    ra, che = [], []
    for m in RE_DAI.finditer(doan):
        chu, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        if not a < b <= a + 99:
            continue
        nhan, cuoi = {f"{chu}{i}" for i in range(a, b + 1)}, m.end()
        while (k := RE_KEM.match(doan, cuoi)) and k.group(1) == chu:
            nhan.add(k.group(1) + k.group(2) + k.group(3))
            cuoi = k.end()
        ra.append((chu, frozenset(nhan), doan[m.start():cuoi]))
        che.append((m.start(), cuoi))
    for m in RE_LIET_KE.finditer(doan):
        if any(a < m.end() and m.start() < b for a, b in che):
            continue
        nh = re.findall(NHAN, m.group(0))
        if len({x[0] for x in nh}) == 1:
            ra.append((nh[0][0], frozenset(a + b + c for a, b, c in nh), m.group(0)))
    return ra


def doan_van(van: str):
    return [" ".join(d.split()) for d in re.split(r"\n[ \t]*\n", van.replace("\r\n", "\n")) if d.strip()]


def tep_pham_vi(root: Path):
    """R4: danh sách tệp văn bản thuộc phạm vi, theo đường dẫn tương đối dạng POSIX."""
    proto, adr = root / "docs/PROTOCOL_DA_PHIEN.md", root / "docs/adr"
    if not proto.is_file() or not adr.is_dir():
        raise KhongDo("thiếu docs/PROTOCOL_DA_PHIEN.md hoặc docs/adr/")
    ds = [proto, *sorted(adr.glob("*.md"))]
    for goc in (".claude/skills", ".agents/skills"):
        ds += sorted((root / goc).glob("*/SKILL.md"))
    ds += [root / t for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md") if (root / t).is_file()]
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
    loi, khop, la = [], {c: 0 for c in tap}, {}
    chi_tiet = []
    for ten, van in nguon:
        for d in doan_van(van):
            for chu, nhan, nv in loi_khai(d):
                dung = nhan == tap[chu]
                chi_tiet.append((ten, nv, "khớp" if dung else "lệch"))
                if dung:
                    khop[chu] += 1
                else:
                    la[(ten, nv)] = la.get((ten, nv), 0) + 1
    da_mien = 0
    for ten, nv, so, _ in mien:
        co = la.pop((ten, nv), 0)
        if co != so:
            loi.append(f"R3 bảng miễn: {ten}: `{nv}` khai {so} lần, đo được {co}")
        da_mien += co
    for (ten, nv), so in sorted(la.items()):
        chu = re.search(r"[KD]", nv).group(0)
        loi.append(f"R2 {ten}: `{nv}` ({so} lần) không bằng tập chốt của mã {sorted(tap[chu])} và không có trong bảng miễn")
    for lenh, _, chu in CONG:  # R5: help của chính cổng phải khai đúng tập (vế dương: mỗi cổng luôn có ít nhất một lời khai khớp)
        if not any(c == chu and n == tap[chu] for c, n, _ in (x for d in doan_van(helps[lenh]) for x in loi_khai(d))):
            loi.append(f"R5 help của {lenh} không khai đúng tập chốt {sorted(tap[chu])}")
    return tap, khop, da_mien, loi, chi_tiet, len(nguon)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--mien-rong", action="store_true")
    ap.add_argument("--liet-ke", action="store_true")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    try:
        tap, khop, da_mien, loi, ct, so_nguon = kiem(Path(a.root), () if a.mien_rong else MIEN)
    except KhongDo as ex:
        print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)
        return RC_ADR
    if a.liet_ke:
        for ten, nv, kq in ct:
            print(f"  {kq}\t{ten}\t{nv}")
    for x in loi:
        print(f"  LỆCH  {x}", file=sys.stderr)
    tom = "; ".join(f"{lenh} {len(tap[chu])} chốt, {khop[chu]} lời khai khớp" for lenh, _, chu in CONG)
    if loi:
        print(f"chot-khop-ma: {len(loi)} lỗi — {tom}; {da_mien} miễn; {so_nguon} nguồn", file=sys.stderr)
        return RC_ADR
    print(f"chot-khop-ma: sạch — {tom}; {da_mien} miễn; {so_nguon} nguồn")
    return RC_OK


if __name__ == "__main__":
    sys.exit(main())

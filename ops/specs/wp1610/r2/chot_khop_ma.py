#!/usr/bin/env python3
"""NGUYÊN MẪU của đặc tả wp1610 r2 — KHÔNG phải bản thi công. Dùng để đo số nền và chứng minh hợp đồng R1–R5 làm được.

Dùng: chot_khop_ma.py --root <gốc kho> [--liet-ke]
Thoát: 0 sạch · 9 lệch hoặc KHÔNG ĐO ĐƯỢC (stderr đúng một dòng `chot-khop-ma: KHÔNG ĐO ĐƯỢC: …` khi không đo được).
R1 đọc tập chốt từ hằng `CHOT_CONG` của `.claude/dev/packet_loop.py` (bản kê nhãn, Q15), không suy từ hình dạng mã.
Mỗi mệnh đề của hợp đồng nằm trên một dòng riêng, để `ma_tran.py` gỡ đúng mệnh đề ấy bằng một phép thay chuỗi.
"""
import argparse
import ast
import os
import re
import sys
from pathlib import Path

RC_OK, RC_ADR = 0, 9
TEP_CONG = ".claude/dev/packet_loop.py"
PROTO = "docs/PROTOCOL_DA_PHIEN.md"
BAN_KE, LOP_SO = "CHOT_CONG", "_SoChot"
CONG = (("kiem-merge", "K"), ("kiem-dong-wp", "D"))  # (tên lệnh, chữ cái nhãn)
# R3 — bảng miễn: (đường dẫn, nguyên văn sau khi gộp khoảng trắng, số lần, lý do)
MIEN = (
    ("docs/adr/0008-topology-shard-hop-nhat-va-partial-trung-thuc.md", "D1–D7", 1, "quyết định grill D1–D7, không phải chốt của kiem-dong-wp"),
    ("docs/adr/0063-merge-spec-ref-va-human-audit.md", "K0/K2/K3/K5/K6/K7", 1, "tập con có chủ đích; ADR0063_ANCHORS đòi nguyên văn"),
    ("docs/adr/0064-nlm-tu-nap-lai-co-dieu-kien-phien-cloud.md", "D1–D3", 1, "quyết định D1–D3 của ADR-0064"),
    ("docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md", "K0–K7", 1, "giá trị mẫu trong ví dụ YAML (Q4)"),
)
SO = r"[0-9]{1,4}"
BOC = r"`?"
TRAI = r"(?<!\w)"
PHAI = r"(?![0-9A-Za-z])"
GACH = "-–—"
HAU_TO_MUT = r"([a-z]?)"
KHOANG = r"\s*"
CHU_DAU_2 = r"\1"
NOI_KEM = ("và", r"\+", ",")
NOI_LK = (",", "/", "và")
RE_DAI = re.compile(rf"{TRAI}{BOC}([KD])({SO}){HAU_TO_MUT}{BOC}(?:{KHOANG}[{GACH}]{KHOANG}|\s+đến\s+){BOC}{CHU_DAU_2}({SO}){HAU_TO_MUT}{BOC}{PHAI}")
RE_KEM = re.compile(rf"\s*(?:{'|'.join(NOI_KEM)})\s*{BOC}([KD])({SO})([a-z]?){BOC}{PHAI}")
RE_NHAN = re.compile(rf"{TRAI}{BOC}([KD])({SO})([a-z]?){BOC}{PHAI}")
RE_NOI_LK = re.compile(rf"\s*(?:{'|'.join(NOI_LK)})\s*")
RE_NHAN_KE = re.compile(rf"([A-Z])({SO})([a-z]?)\Z")
RE_CHU_THICH = re.compile(r"<!--.*?-->", re.S)
RE_LINK = re.compile(r"\[([^\]\n]*)\]\([^)\n]*\)")
RE_TIEU_DE = re.compile(r"\s{0,3}#{1,6}\s")
RE_DAU_DS = re.compile(r"\s*-\s+")
RE_TRICH = re.compile(r"\s*(?:>\s?)+")
MA_HOA = "utf-8-sig"


class KhongDo(Exception):
    pass


def _khoa(nhan: str):
    m = RE_NHAN_KE.match(nhan)
    return (int(m.group(2)), m.group(3))


def _in_tap(tap) -> str:
    return "[" + ", ".join(sorted(tap, key=_khoa)) + "]"


def tap_chot(root: Path):
    """R1: tập chốt từng cổng, đọc từ hằng `CHOT_CONG`. Trả ({chữ: frozenset nhãn}, {tên lệnh: help})."""
    try:
        cay = ast.parse((root / TEP_CONG).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError, ValueError) as ex:
        raise KhongDo(f"{TEP_CONG}: {type(ex).__name__}")
    gan = [n for n in ast.walk(cay) if isinstance(n, ast.Name) and n.id == BAN_KE and isinstance(n.ctx, (ast.Store, ast.Del))]
    gan += [n for n in ast.walk(cay) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == BAN_KE]
    gan += [n for n in ast.walk(cay) if isinstance(n, ast.alias) and (n.asname or n.name) == BAN_KE]
    dung = [n for n in cay.body if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == BAN_KE]
    if len(gan) != 1 or len(dung) != 1:
        raise KhongDo(f"{BAN_KE} phải được gán đúng một lần, bằng một phép gán thường ở mức module (thấy {len(gan)} chỗ gắn tên)")
    so = [n for n in cay.body if isinstance(n, ast.ClassDef) and n.name == LOP_SO]
    trong_so = {id(x) for n in so for x in ast.walk(n)}
    doc = [n for n in ast.walk(cay) if isinstance(n, ast.Name) and n.id == BAN_KE and isinstance(n.ctx, ast.Load)]
    if len(so) != 1 or not doc:
        raise KhongDo(f"{BAN_KE} phải được đúng một lớp {LOP_SO} ở mức module đọc")
    if any(id(n) not in trong_so for n in doc):
        raise KhongDo(f"{BAN_KE} được dùng ở ngoài lớp {LOP_SO}")
    try:
        ke = ast.literal_eval(dung[0].value)
    except (ValueError, TypeError, SyntaxError, MemoryError, RecursionError):
        raise KhongDo(f"{BAN_KE} không phải một hằng viết thẳng")
    if not isinstance(ke, dict) or set(ke) != {c[0] for c in CONG}:
        raise KhongDo(f"{BAN_KE} phải là dict có đúng các khoá {sorted(c[0] for c in CONG)}")
    tap = {}
    for lenh, chu in CONG:
        ds = ke[lenh]
        if not isinstance(ds, (tuple, list)) or not all(isinstance(x, str) for x in ds):
            raise KhongDo(f"{BAN_KE}[{lenh!r}] phải là dãy chuỗi")
        for x in ds:
            m = RE_NHAN_KE.match(x)
            if not m:
                raise KhongDo(f"{BAN_KE}[{lenh!r}]: {x!r} không phải nhãn")
            if m.group(1) != chu:
                raise KhongDo(f"{BAN_KE}[{lenh!r}]: nhãn {x} không mang chữ cái {chu} của cổng")
        if len(set(ds)) != len(ds):
            raise KhongDo(f"{BAN_KE}[{lenh!r}] có nhãn trùng")
        if len({_khoa(x) for x in ds}) != len(ds):
            raise KhongDo(f"{BAN_KE}[{lenh!r}] có hai nhãn cùng giá trị")
        if len(ds) < 2:
            raise KhongDo(f"{BAN_KE}[{lenh!r}] có dưới hai nhãn")
        tap[chu] = frozenset(f"{chu}{_khoa(x)[0]}{_khoa(x)[1]}" for x in ds)
    helps = {}
    for n in ast.walk(cay):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_parser"):
            continue
        if not (n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value in {c[0] for c in CONG}):
            continue
        lenh = n.args[0].value
        h = [k.value for k in n.keywords if k.arg == "help"]
        if lenh in helps:
            raise KhongDo(f"add_parser của {lenh} trùng")
        if len(h) != 1 or not (isinstance(h[0], ast.Constant) and isinstance(h[0].value, str)):
            raise KhongDo(f"help của {lenh} không phải đúng một chuỗi hằng")
        helps[lenh] = h[0].value
    if set(helps) != {c[0] for c in CONG}:
        raise KhongDo("thiếu add_parser của một cổng")
    return tap, helps


def khoi_van(van: str, ten: str = "?"):
    """R2: cắt một nguồn thành khối. Bỏ chú thích HTML và cú pháp link trước; dòng trống, tiêu đề, mục danh sách mở khối mới."""
    van = RE_CHU_THICH.sub(" ", van)
    if "<!--" in van:
        raise KhongDo(f"{ten}: chú thích HTML không đóng")
    van = RE_LINK.sub(r"\1", van)
    khoi, dang = [], []

    def dong_lai():
        if dang:
            khoi.append(" ".join(" ".join(dang).split()))
            dang.clear()

    for d in van.split("\n"):
        d = RE_TRICH.sub("", d, count=1) if RE_TRICH.match(d) else d
        if not d.strip():
            dong_lai()
        elif RE_TIEU_DE.match(d):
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


def loi_khai(khoi: str):
    """R2: mọi lời khai tập trong một khối ⇒ [(chữ, frozenset nhãn hoặc None khi dải quá rộng, nguyên văn)]."""
    ra, che = [], []
    for m in RE_DAI.finditer(khoi):
        chu, a, sa, b, sb = m.group(1), int(m.group(2)), m.group(3), int(m.group(4)), m.group(5)
        if not a < b:
            continue
        nhan = None
        if b - a <= 99:
            nhan = {f"{chu}{i}" for i in range(a, b + 1)} | {f"{chu}{x}{s}" for x, s in ((a, sa), (b, sb)) if s}
        cuoi = m.end()
        while (k := RE_KEM.match(khoi, cuoi)) and k.group(1) == chu:
            if nhan is not None:
                nhan.add(k.group(1) + str(int(k.group(2))) + k.group(3))
            cuoi = k.end()
        ra.append((chu, frozenset(nhan) if nhan is not None else None, khoi[m.start():cuoi]))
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
            ra.append((c[0].group(1), frozenset(x.group(1) + str(int(x.group(2))) + x.group(3) for x in c), khoi[c[0].start():c[-1].end()]))
    return ra


def _tep_thuong(p: Path, root: Path) -> Path:
    ten = p.relative_to(root).as_posix()
    if any(ord(c) < 32 or ord(c) == 127 for c in ten):
        raise KhongDo(f"đường dẫn phạm vi chứa ký tự điều khiển: {ten!r}")
    if p.is_symlink():
        raise KhongDo(f"{ten}: là symlink")
    if not p.is_file():
        raise KhongDo(f"{ten}: có mặt nhưng không phải tệp thường")
    return p


def tep_pham_vi(root: Path):
    """R4: danh sách tệp văn bản thuộc phạm vi. Symlink ở bất kỳ đâu trong phạm vi là không đo được."""
    proto, adr = root / PROTO, root / "docs/adr"
    if not (proto.exists() or proto.is_symlink()):
        raise KhongDo(f"thiếu {PROTO}")
    if adr.is_symlink() or not adr.is_dir():
        raise KhongDo("thiếu docs/adr/")
    ds = [_tep_thuong(proto, root)]
    cay = []
    for goc, thu_muc, tep in os.walk(adr, followlinks=False):
        for t in thu_muc:
            if (Path(goc) / t).is_symlink():
                raise KhongDo(f"{(Path(goc) / t).relative_to(root).as_posix()}: là symlink")
        cay += [Path(goc) / t for t in tep if t.endswith(".md") or (Path(goc) / t).is_symlink()]
    ds += [_tep_thuong(p, root) for p in sorted(cay)]
    for goc in (".claude/skills", ".agents/skills"):
        g = root / goc
        if not (g.exists() or g.is_symlink()):
            continue
        if g.is_symlink() or not g.is_dir():
            raise KhongDo(f"{goc}: không phải thư mục thường")
        for con in sorted(g.iterdir()):
            if con.is_symlink():
                raise KhongDo(f"{con.relative_to(root).as_posix()}: là symlink")
            s = con / "SKILL.md"
            if con.is_dir() and (s.exists() or s.is_symlink()):
                ds.append(_tep_thuong(s, root))
    ds += [_tep_thuong(root / t, root) for t in ("CLAUDE.md", "AGENTS.md", "CONTEXT.md") if (root / t).exists() or (root / t).is_symlink()]
    return ds


def kiem(root: Path, mien=MIEN):
    tap, helps = tap_chot(root)
    nguon = []
    for p in tep_pham_vi(root):
        try:
            nguon.append((p.relative_to(root).as_posix(), p.read_bytes().decode(MA_HOA)))
        except (OSError, UnicodeDecodeError) as ex:
            raise KhongDo(f"{p.relative_to(root).as_posix()}: {type(ex).__name__}")
    nguon += [(f"{TEP_CONG}#help:{lenh}", h) for lenh, h in sorted(helps.items())]
    tat_ca, chi_tiet = {}, []
    for ten, van in nguon:
        for k in khoi_van(van, ten):
            for chu, nhan, nv in loi_khai(k):
                tat_ca.setdefault((ten, nv), []).append((chu, nhan == tap[chu]))
                chi_tiet.append((ten, chu, nv, "khớp" if nhan == tap[chu] else "lệch"))
    loi, da_mien = [], 0
    for ten, nv, so, _ in mien:
        co = len(tat_ca.pop((ten, nv), []))
        if co > so:
            loi.append(f"R3 bảng miễn: {ten}: `{nv}` khai {so} lần, đo được {co}")
        if co < so:
            loi.append(f"R3 bảng miễn: {ten}: `{nv}` khai {so} lần, đo được {co}")
        da_mien += co
    khop = {(ten, chu): 0 for ten, _ in nguon for chu in tap}
    for (ten, nv), ds in sorted(tat_ca.items()):
        chu, la = ds[0][0], sum(not dung for _, dung in ds)
        khop[(ten, chu)] += len(ds) - la
        if la:
            loi.append(f"R2 {ten}: `{nv}` ({la} lần) không bằng tập chốt của mã {_in_tap(tap[chu])} và không có trong bảng miễn")
    for lenh, chu in CONG:  # R5: nguồn neo phải có lời khai khớp
        for ten in (f"{TEP_CONG}#help:{lenh}", PROTO):
            if not khop[(ten, chu)]:
                loi.append(f"R5 {ten}: không có lời khai nào khớp tập chốt của {lenh} {_in_tap(tap[chu])}")
    tong = {chu: sum(v for (_, c), v in khop.items() if c == chu) for chu in tap}
    return tap, tong, da_mien, loi, chi_tiet, len(nguon)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--liet-ke", action="store_true")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    try:
        tap, khop, da_mien, loi, ct, so_nguon = kiem(Path(a.root))
    except KhongDo as ex:
        print(f"chot-khop-ma: KHÔNG ĐO ĐƯỢC: {ex}", file=sys.stderr)
        return RC_ADR
    if a.liet_ke:
        for ten, chu, nv, kq in ct:
            print(f"  {kq}\t{chu}\t{ten}\t{nv}")
    tom = "; ".join(f"{lenh} {len(tap[chu])} chốt, {khop[chu]} lời khai khớp" for lenh, chu in CONG)
    if loi:
        for x in loi:
            print(f"  LỆCH  {x}", file=sys.stderr)
        print(f"chot-khop-ma: {len(loi)} lỗi — {tom}; {da_mien} miễn; {so_nguon} nguồn", file=sys.stderr)
        return RC_ADR
    print(f"chot-khop-ma: sạch — {tom}; {da_mien} miễn; {so_nguon} nguồn")
    return RC_OK


if __name__ == "__main__":
    sys.exit(main())

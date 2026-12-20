"""D1 và S1 trên Markdown ATX của kho. Không suy diễn nghĩa."""
import re
import sys
from pathlib import Path

DOC = "docs/GOI_AGENT_DA_NEN.md"
SKILL = ".claude/skills/cross-review/SKILL.md"
TIEU_DE = "### `{KET_QUA_FILE}` — tệp kết quả của lượt, có băm"
MOC = "bản chụp), chứ đừng dán cả prompt vào argv."
TT = "khong_chay co vang khong_hop_le khong_doc_duoc".split()
KHOA = "ket_qua_tep ket_qua_sha256 ket_qua_byte ket_qua_trang_thai".split()
CO = ["--offline-run-json", "--offline-ket-qua"]
TEN = ["verdict_lop.v1", "{KET_QUA_FILE}", *CO, DOC]


def khoi(s):
    """Khối rào đóng bằng cùng dấu, dài ít nhất bằng rào mở."""
    rao, ma, doan = "", [], []
    for d in s.splitlines() + [""]:
        if rao:
            if re.fullmatch(r" {0,3}" + rao[0] + "{%d,}" % len(rao) + r"[ \t]*", d):
                yield "ma", "\n".join(ma)
                rao, ma = "", []
            else:
                ma.append(d)
            continue
        mo = re.match(r" {0,3}(`{3,}|~{3,})", d)
        td = re.match(r" {0,3}(#{1,6})(?:\s|$)", d)
        gach = re.match(r" {0,3}[-+*](?:\s|$)", d)
        if mo or td or gach or not d.strip():
            if doan:
                yield "doan", " ".join(" ".join(doan).split())
                doan = []
            if mo:
                rao = mo[1]
            elif td:
                yield td[1], d
            elif gach:
                yield "gach", d[gach.end():].strip()
        else:
            doan.append(d)
    if rao:
        yield "loi", "rao"


def du(s, ds):
    return all(re.search(r"(?<![\w./-])" + re.escape(t) + r"(?![\w/-]|\.[\w.])", s) for t in ds)


def d1(s):
    k = list(khoi(s))
    td = [i for i, (loai, _) in enumerate(k) if loai in ("#", "##", "###")]
    vi_tri = [j for j, i in enumerate(td) if k[i][1] == TIEU_DE]
    if len(vi_tri) != 1:
        return False
    j = vi_tri[0]
    if not j or not re.match(r"^### `\{PROMPT_FILE\}`(?:\s|$)", k[td[j-1]][1]):
        return False
    muc = k[td[j]+1:(td + [len(k)])[j+1]]
    nhan = []
    for loai, x in muc:
        if loai == "loi":
            return False
        if loai == "gach":
            m = re.match(r"(`?)(\w+)\1(?=[:\s]|$)", x)
            if not m:
                return False
            nhan.append(m[2])
    van = "\n".join(x for loai, x in muc if loai in ("doan", "gach"))
    return (sorted(nhan) == sorted(TT) and du(van, KHOA)
            and any(loai == "ma" and du(x, CO) for loai, x in muc))


def s1(s):
    k = list(khoi(s))
    moc = [i for i, (loai, x) in enumerate(k) if loai == "doan" and x.endswith(MOC)]
    if len(moc) != 1 or moc[0]+1 >= len(k):
        return False
    loai, x = k[moc[0]+1]
    return loai == "doan" and du(x, TEN)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    a = d1((root / DOC).read_text(encoding="utf-8"))
    b = s1((root / SKILL).read_text(encoding="utf-8"))
    print("D1", "DAT" if a else "DO")
    print("S1", "DAT" if b else "DO")
    sys.exit(int(not (a and b)))

"""#1806 D1, D2, S1: đo tài liệu trên văn bản đã nối dòng trong TỪNG đoạn (L6 b). Dùng: kiem_tai_lieu.py <gốc kho>.
In một dòng mỗi tiêu chí; rc 0 khi cả ba ĐẠT."""
import re, sys
from pathlib import Path

def doan(van_ban):
    """Tách đoạn theo dòng trống; khối ``` là một đoạn dù có dòng trống bên trong; gộp khoảng trắng."""
    ra, cur, trong_rao = [], [], False
    for d in van_ban.splitlines():
        if d.strip().startswith("```"):
            trong_rao = not trong_rao
        if not d.strip() and not trong_rao:
            if cur: ra.append(" ".join(" ".join(cur).split())); cur = []
        else:
            cur.append(d)
    if cur: ra.append(" ".join(" ".join(cur).split()))
    return ra

def muc(van_ban, tieu_de):
    """Thân mục từ dòng tiêu đề ĐÚNG NGUYÊN VĂN tới trước tiêu đề `#{1,3} ` kế tiếp; None nếu vắng hay trùng."""
    dong = van_ban.splitlines()
    vi = [i for i, d in enumerate(dong) if d == tieu_de]
    if len(vi) != 1: return None, None
    i = vi[0]; j = next((k for k in range(i + 1, len(dong)) if re.match(r"#{1,3} ", dong[k])), len(dong))
    return "\n".join(dong[i + 1:j]), i

TIEU_DE = "### `{KET_QUA_FILE}` — tệp kết quả của lượt, có băm"
TIEU_DE_PROMPT = "### `{PROMPT_FILE}` — neo prompt kín *sau* khi sinh con"
# D1: mỗi lời khẳng định phải nằm TRỌN trong MỘT đoạn đã nối dòng của mục.
D1 = [
    "được thay bằng đường dẫn tuyệt đối `<thư mục lượt>/ket-qua.json`, ở mọi lần xuất hiện",
    "Launcher tự cấp đường dẫn này; người gọi không chọn vị trí",
    "Lệnh có `{KET_QUA_FILE}` thì `run.json` có bốn khoá `ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`",
    "Lệnh không có `{KET_QUA_FILE}` thì `run.json` không có khoá `ket_qua_*` nào",
    "- `khong_chay`:", "- `co`:", "- `vang`:", "- `khong_hop_le`:", "- `khong_doc_duoc`:",
    "Tệp được đọc một lần, một luồng, sau `_cho_cay_chet_truoc_bam`",
    "Phép đợi ấy có hạn: hết hạn thì tệp vẫn được đọc",
    "`ma_thoat` của lượt không đổi theo trạng thái tệp kết quả",
    "kiem-merge ... --offline-run-json <thư mục lượt>/run.json --offline-ket-qua <thư mục lượt>/ket-qua.json",
    "`--offline-run-json` phải đi cùng `--offline-stdout`, `--offline-ket-qua`, hoặc cả hai; dùng cả hai thì cả hai phải đạt",
]
# D2: lời khẳng định NGƯỢC cực tính — bất kỳ cái nào có mặt trong mục ⇒ đỏ (vế âm đi cặp vế dương D1 cùng ý).
D2 = [r"(?<!không )người gọi (tự )?chọn (vị trí|đường dẫn)", r"đọc trước `_cho_cay_chet_truoc_bam`",
      r"`ma_thoat` (của lượt )?(bị )?đổi theo", r"đường dẫn tương đối", r"đọc (hai|nhiều) lần"]
S1 = ["`verdict_lop.v1` vào `{KET_QUA_FILE}`", "`run.json` và tệp ấy cho `kiem-merge --offline-run-json <run.json> --offline-ket-qua <ket-qua.json>`",
      "mục `{KET_QUA_FILE}` của `docs/GOI_AGENT_DA_NEN.md`"]
MOC_S1 = "bản chụp), chứ đừng dán cả prompt vào argv."

def main(goc):
    goc = Path(goc); ok = True
    g = (goc / "docs/GOI_AGENT_DA_NEN.md").read_text(encoding="utf-8")
    than, i = muc(g, TIEU_DE)
    if than is None:
        print("D1 DO: tieu de vang hoac trung"); print("D2 DO: khong co muc de do"); ok = False
    else:
        dong = g.splitlines(); truoc = max((k for k in range(i) if re.match(r"#{1,3} ", dong[k])), default=-1)
        ke = truoc >= 0 and dong[truoc] == TIEU_DE_PROMPT
        ds = doan(than); thieu = [c for c in D1 if not any(c in d for d in ds)]
        print(f"D1 {'DAT' if not thieu and ke else 'DO'}: thieu={thieu} ngay_sau_PROMPT_FILE={ke}"); ok &= not thieu and ke
        noi = " ".join(ds); sai = [p for p in D2 if re.search(p, noi, re.I)]
        print(f"D2 {'DAT' if not sai else 'DO'}: nguoc_cuc_tinh={sai}"); ok &= not sai
    s = (goc / ".claude/skills/cross-review/SKILL.md").read_text(encoding="utf-8"); ds = doan(s)
    k = [n for n, d in enumerate(ds) if d.endswith(MOC_S1)]
    if len(k) != 1 or k[0] + 1 >= len(ds):
        print(f"S1 DO: doan moc={len(k)}"); ok = False
    else:
        thieu = [c for c in S1 if c not in ds[k[0] + 1]]
        print(f"S1 {'DAT' if not thieu else 'DO'}: thieu={thieu}"); ok &= not thieu
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

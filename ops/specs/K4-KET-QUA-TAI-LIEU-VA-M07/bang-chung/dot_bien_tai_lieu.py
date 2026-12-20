import re, shutil, subprocess, sys, tempfile, textwrap
from pathlib import Path
goc, kiem = Path(sys.argv[1]), sys.argv[2]
G, K = "docs/GOI_AGENT_DA_NEN.md", ".claude/skills/cross-review/SKILL.md"
def chay(ten, tep, f, ky_vong):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for p in (G, K):
            (d / p).parent.mkdir(parents=True, exist_ok=True); shutil.copy(goc / p, d / p)
        s = (d / tep).read_text(encoding="utf-8"); s2 = f(s); assert s2 != s, ten
        (d / tep).write_text(s2, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", kiem, str(d)], capture_output=True, text=True)
        mau = {l.split()[0]: l.split()[1].rstrip(":") for l in r.stdout.splitlines()}
        dung = all(mau.get(k) == v for k, v in ky_vong.items())
        print(f"{'OK ' if dung else 'SAI'} {ten}: {mau} (doi {ky_vong})")
        return dung
def reflow(s):
    a = s.index("### `{KET_QUA_FILE}`"); b = s.index("### Neo theo")
    than = s[a:b].split("\n\n"); ra = []
    for p in than:
        ra.append(p if p.startswith(("#", "```", "- ")) or "\n- " in p else textwrap.fill(" ".join(p.split()), 60))
    return s[:a] + "\n\n".join(ra) + s[b:]
def doi_muc_cuoi(s):
    a = s.index("### `{KET_QUA_FILE}`"); b = s.index("### Neo theo"); m = s[a:b]
    return s[:a] + s[b:] + "\n" + m
kq = [
 chay("ngat dong lai giu chu", G, reflow, {"D1": "DAT", "D2": "DAT"}),
 chay("xoa trang thai vang", G, lambda s: re.sub(r"- `vang`:.*\n", "", s), {"D1": "DO"}),
 chay("sau -> truoc _cho_cay", G, lambda s: s.replace("một luồng, sau `_cho", "một luồng, trước `_cho"), {"D1": "DO"}),
 chay("doc truoc (dao nghia)", G, lambda s: s.replace("Đưa `run.json`", "Tệp được đọc trước `_cho_cay_chet_truoc_bam`.\n\nĐưa `run.json`"), {"D2": "DO"}),
 chay("nguoi goi chon vi tri", G, lambda s: s.replace("người gọi không chọn vị trí", "người gọi chọn vị trí"), {"D1": "DO", "D2": "DO"}),
 chay("doi muc ra cuoi tep", G, doi_muc_cuoi, {"D1": "DO"}),
 chay("tach cau bon khoa bang dong trong", G, lambda s: s.replace("`ket_qua_sha256`,\n`ket_qua_byte`", "`ket_qua_sha256`,\n\n`ket_qua_byte`"), {"D1": "DO"}),
 chay("doi hau to ma_thoat", G, lambda s: s.replace("không đổi theo trạng thái tệp kết quả", "đổi thành 1 khi tệp vắng"), {"D1": "DO"}),
 chay("cau dung khong bi do oan (S04 phan chung)", G, lambda s: s.replace("và không có cờ nào để đổi nó.", "và không có cờ nào để đổi nó; không có cờ `--ket-qua-file` và người gọi không được tự chọn đường dẫn."), {"D1": "DAT", "D2": "DAT"}),
 chay("van ban dao nghia them duong dan tuong doi", G, lambda s: s.replace("Đưa `run.json`", "Có thể dùng đường dẫn tương đối do người gọi tự chọn.\n\nĐưa `run.json`"), {"D2": "DO"}),
 chay("S1 xoa verdict_lop.v1", K, lambda s: s.replace("`verdict_lop.v1` vào `{KET_QUA_FILE}`", "kết luận vào `{KET_QUA_FILE}`"), {"S1": "DO"}),
 chay("S1 ngat dong lai giu chu", K, lambda s: s.replace("bản ghi\n`verdict_lop.v1`", "bản\nghi `verdict_lop.v1`"), {"S1": "DAT"}),
 chay("S1 doan bi day xa moc", K, lambda s: s.replace("argv.\n\nĐể cổng merge", "argv.\n\nĐoạn chen.\n\nĐể cổng merge"), {"S1": "DO"}),
]
print(f"TONG {sum(kq)}/{len(kq)} dot bien dung mau")

"""python pham_vi.py <kho> <B> <T>: phần phạm vi của A5 ở đặc tả wp1951. Trả thân t56 của T về bản của B và bỏ mục đột biến mới, thì tệp phải giống B từng byte."""
import re, subprocess, sys
kho, B, T = sys.argv[1:4]; TEP = ".claude/dev/launcher_test.py"
g = lambda *a: subprocess.run(["git", "-C", kho, *a], check=True, capture_output=True).stdout.decode("utf-8")
def t56(t):
    dau = "def t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con():"
    if t.count(dau) != 1: sys.exit("KHONG THAY DUNG MOT t56")
    i = t.index(dau); return i, t.index("\n@ca\n", i)
b, t = g("show", f"{B}:{TEP}"), g("show", f"{T}:{TEP}"); (i, j), (k, l) = t56(b), t56(t)
t = t[:k] + b[i:j] + t[l:]; muc = re.findall(r'^    \("ban_chup_trao_duong_dan_goc",\n(?:     .*\n)+', t, re.M)
loi = [] if len(muc) == 1 else [f"so muc dot bien moi: {len(muc)}"]
if not loi and t.replace(muc[0], "", 1) != b: loi.append("con cho khac B ngoai than t56 va muc dot bien")
if g("diff", "--name-only", B, T).split() != [TEP]: loi.append("tep khac")
them = int(g("diff", "--numstat", B, T).split()[0])
if them > 40: loi.append(f"them {them} dong")
if subprocess.run(["git", "-C", kho, "diff", "--check", B, T]).returncode: loi.append("diff --check")
print(f"PHAM_VI them={them} loi={loi}"); sys.exit(1 if loi else 0)

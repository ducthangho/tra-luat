import shutil, sys, tempfile, os, stat
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); cach = sys.argv[2]
cp = shutil.copy2 if cach == "copy2" else shutil.copyfile
def m(p): return oct(stat.S_IMODE(os.stat(p).st_mode))
def thu(f):
    try: f(); return "GHI_DUOC"
    except PermissionError: return "PermissionError"
out = []
# 1. idiom_py_test._cay_tam: chep tung tep pham vi roi write_text vao ban sao
d = Path(tempfile.mkdtemp()); s = goc/".claude/skills/cross-review/SKILL.md"; t = d/"SKILL.md"; cp(s, t)
out.append(("idiom _cay_tam", m(t), thu(lambda: t.write_text("x", encoding="utf-8"))))
# 2. launcher_test._r886_kiem: chep cong_cu.py HAI lan vao cung dich
d = Path(tempfile.mkdtemp()); s = goc/"ops/cong_cu.py"; t = d/"cong_cu.py"; cp(s, t)
out.append(("launcher _r886_kiem", m(t), thu(lambda: cp(s, t))))
# 3. gate_output ho_so_tam: copytree thu muc fixture roi ghi tep trong ban sao
src = next(p for p in (goc/"ops/land").iterdir() if p.is_dir())
d = Path(tempfile.mkdtemp())/"x"; shutil.copytree(src, d, symlinks=True, **({} if cach=="copy2" else {"copy_function": shutil.copyfile}))
t = next(p for p in d.rglob("*") if p.is_file() and not p.is_symlink())
out.append(("gate_output ho_so_tam", m(t), thu(lambda: t.write_text("x", encoding="utf-8"))))
for o in out: print(f"{goc.name}\t{cach}\t" + "\t".join(o))

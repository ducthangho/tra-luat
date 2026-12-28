import shutil, sys, tempfile, os, stat
from pathlib import Path
goc = Path(sys.argv[1]).resolve()
ten = sys.argv[2]  # "copy2" | "copyfile"
w = Path(tempfile.mkdtemp(prefix="r1187do-"))
kw = {} if ten == "copy2" else {"copy_function": shutil.copyfile}
shutil.copytree(goc / "docs/adr", w / "docs/adr", **kw)
p = next((w / "docs/adr").glob("0063*.md"))
mode = oct(stat.S_IMODE(os.stat(p).st_mode))
try:
    p.write_text(p.read_text(encoding="utf-8").replace("spec_ref", "REMOVED"), encoding="utf-8")
    kq = "GHI_DUOC"
except PermissionError as e:
    kq = "PermissionError"
print(f"{goc.name}\t{ten}\tmode={mode}\t{kq}")
shutil.rmtree(w)

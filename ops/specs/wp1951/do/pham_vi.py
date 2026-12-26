"""python pham_vi.py <kho> <B> <T> <thay-doi.patch>: A5 ở đặc tả wp1951. T phải bằng B cộng đúng bản vá đã ghim, từng byte, và không đổi tệp nào khác.
Thiếu <T> (truyền dấu -) thì chỉ kiểm bản vá áp được lên B và in SHA-256 của tệp kết quả."""
import hashlib, pathlib, subprocess, sys, tempfile
kho, B, T, va = sys.argv[1:5]; TEP = ".claude/dev/launcher_test.py"
g = lambda *a: subprocess.run(["git", "-C", kho, *a], check=True, capture_output=True).stdout
with tempfile.TemporaryDirectory() as d:
    f = pathlib.Path(d, TEP); f.parent.mkdir(parents=True); f.write_bytes(g("show", f"{B}:{TEP}"))
    p = subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--whitespace=nowarn", str(pathlib.Path(va).resolve())], cwd=d, capture_output=True, text=True)
    if p.returncode: sys.exit("BAN VA KHONG AP DUOC: " + p.stderr)
    mong = f.read_bytes()
loi = []
if T != "-":
    if g("diff", "--name-only", B, T).decode().split() != [TEP]: loi.append("tep doi khac write_set")
    elif g("show", f"{T}:{TEP}") != mong: loi.append("T khac B cong ban va")
    if subprocess.run(["git", "-C", kho, "diff", "--check", B, T]).returncode: loi.append("diff --check")
print(f"PHAM_VI sha256={hashlib.sha256(mong).hexdigest()} loi={loi}"); sys.exit(1 if loi else 0)

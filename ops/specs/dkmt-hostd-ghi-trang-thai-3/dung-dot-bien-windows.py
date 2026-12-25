"""Dựng bốn tệp test đột biến cho Windows (#1902 §6.4: ba của G16, một của G21), chạy trên Linux.

python dung-dot-bien-windows.py <thư mục rust của skill> <thư mục ra>
"""
import hashlib, os, re, shutil, subprocess, sys
from pathlib import Path

DB = {"g16-bo-dat-quyen": ("        io.lock_acl(&tmp)?;\n", ""),
      "g16-moi-nguoi": ("&grant(user_sid()?)", '&grant("S-1-1-0")'),
      "g16-bo-thu-lai": ("for _ in 0..14 {", "for _ in 0..0 {"),
      "g21-is-ours": ("(cfg!(windows) && stem.is_empty()) || ", "")}
rust, ra = Path(sys.argv[1]), Path(sys.argv[2]).resolve()
cay, dich = ra / "cay", ra / "dich"
shutil.copytree(rust, cay, ignore=shutil.ignore_patterns("target"), dirs_exist_ok=True)
tep = cay / "dkmt-hostd/src/supervisor.rs"
goc = (rust / "dkmt-hostd/src/supervisor.rs").read_text("utf-8")
for ten, (cu, moi) in DB.items():
    assert goc.count(cu) == 1, (ten, goc.count(cu))
    tep.write_text(goc.replace(cu, moi), "utf-8")
    r = subprocess.run("cargo +1.83.0 test --locked --no-run --target x86_64-pc-windows-gnu".split(), cwd=cay / "dkmt-hostd",
                       capture_output=True, text=True, env={**os.environ, "CARGO_TARGET_DIR": str(dich)})
    assert r.returncode == 0, r.stderr[-2000:]
    exe = re.search(r"Executable .*\((.*\.exe)\)", r.stderr)[1]
    subprocess.run(["x86_64-w64-mingw32-strip", "-o", str(ra / f"{ten}.exe"), exe], check=True)
    print(hashlib.sha256((ra / f"{ten}.exe").read_bytes()).hexdigest(), f"{ten}.exe", flush=True)

import subprocess, sys, time
from pathlib import Path
W = Path(__file__).resolve().parent; PY = sys.executable
SHA = {"T88": "5636235547ec057f0f550f716bc9e6c7e919dcaf", "B88": "9e72107b9b027d2e367b0bed6ae0238a442b4428"}
g = lambda d, *a: subprocess.run(["git", "-C", str(W / d), *a], capture_output=True, text=True).stdout.strip()
with open(W / "a4.log", "w", encoding="utf-8", newline="\n") as f:
    def ghi(s): f.write(s + "\n"); f.flush()
    ghi(f"python {sys.version.split()[0]} {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    for d in ("B88", "T88"):
        h, s = g(d, "rev-parse", "HEAD"), g(d, "status", "--porcelain"); ghi(f"{d} {h} sach={not s}")
        if h != SHA[d] or s: ghi("SAI CAY"); sys.exit(1)
    for d in ("B88", "T88"):
        for i in (1, 2, 3):
            try: r = subprocess.run([PY, "-B", str(W / "a4.py"), d[0], str(W / d / ".claude/dev/launcher.py"), str(i)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60); ghi(r.stdout.strip() + f" rc={r.returncode} " + r.stderr[-300:].strip())
            except subprocess.TimeoutExpired: ghi(f"QUA HAN {d} {i}")
    ghi("A4 XONG")
    import os
    for d in ("B88", "T88"):
        for t in ("launcher_agy_test.py", "launcher_agy_run_test.py", "launcher_agy_api_test.py"):
            t0 = time.time()
            try: r = subprocess.run([PY, "-B", str(W / d / ".claude/dev" / t)], cwd=W / d, env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"), stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1200); (W / f"a5-{d}-{t}.log").write_text(r.stdout + r.stderr, encoding="utf-8"); ghi(f"A5 {d} {t} rc={r.returncode} {time.time()-t0:.0f}s {(r.stdout.strip().splitlines() or [''])[-1][:250]}")
            except subprocess.TimeoutExpired: ghi(f"A5 {d} {t} QUA HAN")
        ghi(f"{d} sach_sau={not g(d, 'status', '--porcelain')}")
    ghi("XONG")

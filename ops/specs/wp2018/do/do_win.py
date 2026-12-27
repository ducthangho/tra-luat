"""python do_win.py <gốc B> <sha B> <gốc T> <sha T> <thư mục ra>: suất Windows của đặc tả wp2018, một lệnh. Chạy đủ ba phép dù phép trước đỏ. rc 0 khi cả ba đạt."""
import os, subprocess, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); D = Path(__file__).resolve().parent; gb, sb, gt, st, ra = sys.argv[1:]; ra = Path(ra); ra.mkdir(parents=True)
PHEP = {"B-tung-ca": ("tung_ca.py", gb, sb, ra / "B.json"), "T-tung-ca": ("tung_ca.py", gt, st, ra / "T.json"), "T-dot-bien": ("do_dot_bien.py", "-", gt)}; dat = 0
for ten, l in PHEP.items():
    t = time.time(); p = subprocess.run([sys.executable, "-B", str(D / l[0]), *map(str, l[1:])], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1"))
    (ra / f"{ten}.log").write_bytes(p.stdout); dat += p.returncode == 0; print(f"{ten} rc={p.returncode} {time.time() - t:.0f}s {(p.stdout.decode('utf-8', 'replace').strip().splitlines() or [''])[-1]}", flush=True)
print(f"DO_WIN {dat}/{len(PHEP)}"); sys.exit(0 if dat == len(PHEP) else 1)

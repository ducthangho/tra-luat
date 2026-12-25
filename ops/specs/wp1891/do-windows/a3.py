"""A3 wp1891: một cặp B rồi T, trong cùng một lệnh. Từ chối chạy lần hai."""
import ctypes, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
W = Path(__file__).resolve().parent; PY = sys.executable; RA = W / "a3-91"
SHA = {"B91": "d5bc664effc7ea9dac2bb3e038cb137fec124498", "T91": sys.argv[1]}
g = lambda d, *a: subprocess.run(["git", "-C", str(W / d), *a], capture_output=True, text=True).stdout.strip()
class MS(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("l", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
def cap_phat():
    s = MS(); s.n = ctypes.sizeof(s); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return s.apf / 2**30
def ghi(s): L.write(time.strftime("%H:%M:%SZ ", time.gmtime()) + s + "\n"); L.flush()
with open(W / "a3-dk.log", "a", encoding="utf-8", newline="\n") as L:
    tam = W / "tam91"; tam.mkdir(exist_ok=True); ghi(f"python {sys.version.split()[0]}")
    for d, h in SHA.items():
        if g(d, "rev-parse", "HEAD") != h or g(d, "status", "--porcelain"): ghi(f"SAI CAY {d}"); sys.exit(5)
    dia = [round(shutil.disk_usage(o).free / 2**30, 1) for o in ("C:\\", "F:\\")]
    v = tempfile.mkdtemp(dir=tam); env = dict(os.environ, TEMP=str(tam), TMP=str(tam), TMPDIR=str(tam), PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([PY, "-m", "venv", v], env=env, capture_output=True, text=True); r2 = subprocess.run([v + r"\Scripts\python.exe", "-m", "pip", "--version"], env=env, capture_output=True, text=True) if r.returncode == 0 else r
    shutil.rmtree(v, ignore_errors=True)
    mau = []
    for _ in range(31): mau.append(cap_phat()); time.sleep(10)
    ghi(f"dia C,F={dia} GiB venv+pip rc={r2.returncode} cap phat min={min(mau):.1f} GiB trong 300s")
    if min(dia) < 5 or r2.returncode or min(mau) < 4: ghi("DIEU KIEN MAY KHONG DAT"); sys.exit(6)
    try: RA.mkdir()   # suất duy nhất: có thư mục rồi thì không chạy lại
    except FileExistsError: ghi("DA DUNG SUAT, KHONG CHAY LAI"); sys.exit(7)
    ghi("BAT DAU CAP")
    for d, h in SHA.items():
        tep = str(W / d / ".claude/dev/launcher_agy_test.py")
        for n, lenh in (("tron", [PY, "-B", tep]), ("tung-ca", [PY, "-B", str(W / "tung_ca.py"), tep, h, str(RA / f"{d}.json")])):
            t = time.time()
            with open(RA / f"{d}-{n}.log", "wb") as f:
                try: rc = subprocess.run(lenh, cwd=W / d, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=1800).returncode
                except subprocess.TimeoutExpired: rc = "QUA_HAN"
            cuoi = (RA / f"{d}-{n}.log").read_text("utf-8", "replace").strip().splitlines() or [""]
            ghi(f"{d} {n} rc={rc} {time.time() - t:.0f}s {cuoi[-1][:200]}")
        ghi(f"{d} sach_sau={not g(d, 'status', '--porcelain')}")
    ghi("XONG CAP")

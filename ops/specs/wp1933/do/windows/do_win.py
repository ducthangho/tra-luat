"""wp1933 A1, A4 trên Windows: B rồi T, một lệnh, một suất. python do_win.py <sha T>. Ghi do-win33-dk.log và log từng phép."""
import ctypes, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
W = Path(__file__).resolve().parent; PY = sys.executable; RA = W / "do-win33"; DO = W / "do33"
SHA = {"B": "04fd3eeffdd54a2f2ae3b509c7d669e0771c94d0", "T": sys.argv[1]}
BO = ("agy_route_test", "launcher_agy_test", "launcher_agy_run_test", "launcher_agy_api_test")
g = lambda d, *a: subprocess.run(["git", "-C", str(W / d), *a], capture_output=True, text=True).stdout.strip()
class MS(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("l", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
def cap():
    s = MS(); s.n = ctypes.sizeof(s); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return s.apf / 2**30
L = open(W / "do-win33-dk.log", "a", encoding="utf-8", newline="\n")
def ghi(s): L.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + s + "\n"); L.flush()
tam = W / "tam"; tam.mkdir(exist_ok=True); env = dict(os.environ, TEMP=str(tam), TMP=str(tam), TMPDIR=str(tam), PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
ghi(f"may={os.environ.get('COMPUTERNAME')} python={sys.version.split()[0]} T={SHA['T']}")
for d, h in SHA.items():
    if g(d, "rev-parse", "HEAD") != h or g(d, "status", "--porcelain"): ghi(f"SAI CAY {d}"); sys.exit(5)
if g("T", "rev-parse", "HEAD^{tree}") != sys.argv[2]: ghi("SAI TREE T"); sys.exit(5)
v = tempfile.mkdtemp(dir=tam)
r = subprocess.run([PY, "-m", "venv", v], env=env, capture_output=True); r = subprocess.run([v + r"\Scripts\python.exe", "-m", "pip", "--version"], env=env, capture_output=True) if r.returncode == 0 else r
shutil.rmtree(v, ignore_errors=True)
mau = []
for _ in range(31): mau.append(cap()); time.sleep(10)
dia = [round(shutil.disk_usage(o).free / 2**30, 1) for o in ("C:\\", "F:\\")]
ghi(f"dia C,F={dia} GiB venv+pip rc={r.returncode} cap phat min={min(mau):.1f} GiB trong 300s")
if min(dia) < 5 or r.returncode or min(mau) < 4: ghi("DIEU KIEN MAY KHONG DAT"); sys.exit(6)
try: RA.mkdir()
except FileExistsError: ghi("DA DUNG SUAT"); sys.exit(7)
hong = 0
def chay(ten, lenh, d, han=1800, mong=None):
    global hong
    t = time.time()
    with open(RA / f"{ten}.log", "wb") as f:
        try: rc = subprocess.run(lenh, cwd=W / d, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=han).returncode
        except subprocess.TimeoutExpired: rc = "QUA_HAN"
    dong = (RA / f"{ten}.log").read_text("utf-8", "replace").strip().splitlines() or [""]
    cuoi = next((x for x in reversed(dong) if mong and mong in x), dong[-1])
    ghi(f"{ten} rc={rc} {time.time() - t:.0f}s {cuoi[:220]}"); return rc, cuoi
dev = lambda d, f: str(W / d / ".claude" / "dev" / f"{f}.py")
ghi("BAT DAU")
for d in SHA:
    chay(f"{d}-tung-ca", [PY, "-B", str(DO / "tung_ca.py"), str(W / d), SHA[d], str(RA / f"{d}.json")], d, mong="TUNG_CA")
    for b in BO: chay(f"{d}-{b}", [PY, "-B", "-u", dev(d, b)], d, 3600, "dot bien GIET")
tep = {d: str(W / d / ".claude" / "dev" / "launcher_agy_test.py") for d in SHA}
chay("do-treo", [PY, "-B", str(DO / "do_treo.py"), tep["B"], tep["T"]], "T", 2400, "DO_TREO")
chay("lap", [PY, "-B", str(DO / "do_treo.py"), "--lap", tep["T"], "20"], "T", 3600, "LAP")
for d in SHA: ghi(f"{d} sach_sau={not g(d, 'status', '--porcelain')}")
ghi("XONG")

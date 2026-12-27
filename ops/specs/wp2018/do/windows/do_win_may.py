"""wp2018 A2 trên Windows: B rồi T, một lệnh, một suất. python do_win.py <sha T>. Ghi do-win18-dk.log và log từng phép."""
import ctypes, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
W = Path(__file__).resolve().parent; PY = sys.executable; N = W / "nen18"; RA = W / "do-win18"; DO = W / "goi" / "wp2018"
SHA = {"B": "cc8e7827c958a4e3ab8d06010f4fad39caaca9ff", "T": sys.argv[1]}
g = lambda d, *a: subprocess.run(["git", "-C", str(N / d), *a], capture_output=True, text=True).stdout.strip()
class MS(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("l", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in ("tp", "ap", "tpf", "apf", "tv", "av", "ae")]
def cap():
    s = MS(); s.n = ctypes.sizeof(s); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)); return s.apf / 2**30
L = open(W / "do-win18-dk.log", "a", encoding="utf-8", newline="\n")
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
# C: 2,5 GiB vì phép đo không ghi gì lên C (TEMP ở F) và chỉ mất vài phút; F giữ 5 GiB
if dia[0] < 2.5 or dia[1] < 5 or r.returncode or min(mau) < 2.5: ghi("DIEU KIEN MAY KHONG DAT"); sys.exit(6)
if RA.exists(): ghi("DA DUNG SUAT"); sys.exit(7)
ghi("BAT DAU")
p = subprocess.run([PY, "-B", str(DO / "do_win.py"), str(N / "B"), SHA["B"], str(N / "T"), SHA["T"], str(RA)], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
for x in p.stdout.decode("utf-8", "replace").splitlines(): ghi(x)
for d in SHA: ghi(f"{d} sach_sau={not g(d, 'status', '--porcelain')}")
ghi(f"XONG rc={p.returncode}")

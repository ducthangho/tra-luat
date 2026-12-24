"""#1813 r2: cho du dieu kien roi do a123, timing, a5 (mot cap duy nhat). Khong tat gi tren may. Dung: tao tep DUNG canh tep nay."""
import ctypes, csv, os, shutil, subprocess as sp, sys, threading, time
from pathlib import Path
P = Path(__file__).resolve().parent; os.chdir(P); K = P.parent / "KHOA.txt"; O = P / "out"; O.mkdir(exist_ok=True)
PY = r"C:\Program Files\Python312\python.exe"; HET = 1798167600  # 25/12/2026 10:00 gio Viet Nam: qua gio nay khong bat dau buoc moi
env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
class M(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("tai", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "ram_tong ram cap_tong cap ao_tong ao ext".split()]
def do():
    m = M(); m.n = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); g = 2 ** 30
    return round(m.cap / g, 2), round(m.ram / g, 2), round(shutil.disk_usage("C:\\").free / g, 1), round(shutil.disk_usage("F:\\").free / g, 1)
now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def noi(*a): print(now(), *a, flush=True)
buoc = ["cho"]
def ghi():
    while True:
        with open(O / "tai-nguyen.csv", "a", newline="") as f: csv.writer(f).writerow([now(), buoc[0], *do()])
        time.sleep(15 if buoc[0] != "cho" else 60)
threading.Thread(target=ghi, daemon=True).start()
def du(giay=300):
    """True khi khoa rong va tai nguyen du lien tuc `giay`; False khi het gio hoac co tep DUNG."""
    tu = None
    while time.time() < HET and not (P / "DUNG").exists():
        cap, ram, c, f = do()
        ok = cap >= 4 and c >= 5 and f >= 5 and not K.read_bytes()
        tu = (tu or time.time()) if ok else None
        if tu and time.time() - tu >= giay: return True
        time.sleep(15)
    return False
for ten, tep in (("a123", "measure.py"), ("timing", "timing.py"), ("a5", "measure.py")):
    for lan in range(1, 9):
        if not du(): noi("NGUNG cho", ten); sys.exit(3)
        if ten == "a5":
            v = Path(r"F:\tl-win\w13v")
            r = sp.run([PY, "-m", "venv", str(v)], capture_output=True).returncode or sp.run([str(v / "Scripts/python.exe"), "-m", "pip", "--version"], capture_output=True).returncode
            shutil.rmtree(v, ignore_errors=True); noi("thu venv+pip rc", r)
            if r: sys.exit(4)
        buoc[0] = ten; noi("BAT DAU", ten, lan, do())
        with open(f"{ten}-{lan}.log", "xb") as o, open(f"{ten}-{lan}.err", "xb") as e:
            rc = sp.call([PY, "-B", "-u", tep], env=dict(env, PHA=ten if ten != "timing" else "a123"), stdin=sp.DEVNULL, stdout=o, stderr=e)
        buoc[0] = "cho"; noi("XONG", ten, lan, "rc", rc)
        if rc and b"('lock'," in Path(f"{ten}-{lan}.err").read_bytes(): continue  # phien khac vua lay khoa: cho lai
        break
    else: sys.exit(5)
noi("HET VIEC")

"""A4 wp1888: con thật ngủ 12 giây, hạn 1 giây; kill thật rồi ném PermissionError."""
import importlib.util, os, subprocess, sys, time
sys.dont_write_bytecode = True
nhan, tep, luot = sys.argv[1], sys.argv[2], int(sys.argv[3])
for k in ("PYTHONUTF8",): os.environ[k] = "1"
sys.path.insert(0, os.path.dirname(tep))
sp = importlib.util.spec_from_file_location("lch", tep); m = importlib.util.module_from_spec(sp); sys.modules["lch"] = m; sp.loader.exec_module(m)
m._job_windows = lambda *a, **k: None
m._khoa_danh_tinh = lambda *a, **k: None
that = subprocess.Popen; giu = []; loi = PermissionError(13, "gia A4"); goi = []
def sinh(*a, **k):
    p = that(*a, **k); giu.append(p); goc = p.kill
    def giet():
        goi.append(1); goc(); raise loi
    p.kill = giet
    return p
subprocess.Popen = sinh
t = time.monotonic()
try: kq = repr(m._chay_agy_doctor([sys.executable, "-c", "import time; time.sleep(12)"], dict(os.environ), time.monotonic() + 1))
except PermissionError as e: kq = "NEM_DUNG" if e is loi else f"NEM_KHAC {e!r}"
except BaseException as e: kq = f"NEM_KHAC {e!r}"
rc = giu[0].returncode   # đọc thuộc tính, không poll/wait trước đó
g = time.monotonic() - t
subprocess.Popen = that
if giu[0].poll() is None: time.sleep(1)
print(f"A4 {nhan} luot={luot} os={os.name} kq={kq} returncode={rc!r} so_con={len(giu)} goi_kill={len(goi)} giay={g:.1f} con_song_sau={giu[0].poll() is None}", flush=True)

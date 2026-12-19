"""fixture T33 (chi Windows): dung lai cay tien trinh cua M3 r7 trong MOT console rieng.
O (lo SIGINT) sinh K = controller.chay_trong_nhom_rieng(K-vai), C = Popen thuong (doi chung), Z = CREATE_NEW_PROCESS_GROUP
(nhu runner). Z sinh Y (co mac dinh, con song) roi goi os.kill(Y.pid, 0) - dung loi goi cua ca test B. Ghi KQ vao log."""
import importlib.util, json, os, signal, subprocess, sys, time

vai, log = sys.argv[1], sys.argv[2]
PY = sys.executable
ME = os.path.abspath(__file__)


def ghi(**k):
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps(k) + "\n")


def song(ten, giay):
    try:
        time.sleep(giay)
        ghi(vai=ten, kq="SONG", nhom=os.environ.get("WP1748_CTL_NHOM"))
    except KeyboardInterrupt:
        ghi(vai=ten, kq="NGAT")


if vai == "O":
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    spec = importlib.util.spec_from_file_location("ctl_t33", sys.argv[3])
    ctl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ctl)
    k = ctl.chay_trong_nhom_rieng([PY, ME, "K", log])
    c = subprocess.Popen([PY, ME, "C", log])
    time.sleep(1.5)
    z = subprocess.Popen([PY, ME, "Z", log], creationflags=0x00000200)
    for p in (k, c, z):
        p.wait()
    ghi(vai="O", kq="XONG")
elif vai in ("K", "C"):
    song(vai, 8)
elif vai == "Z":
    y = subprocess.Popen([PY, "-c", "import time;time.sleep(6)"])
    time.sleep(1)
    try:
        os.kill(y.pid, 0)
        ghi(vai="Z", kill="ok", y=y.pid)
    except OSError as e:
        ghi(vai="Z", kill=type(e).__name__)
    y.wait()

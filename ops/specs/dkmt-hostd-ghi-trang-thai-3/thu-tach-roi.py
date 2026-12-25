#!/usr/bin/env python3
"""Thu that viec doi host khi dang dieu khien tu xa (dac ta #1874 r3, muc 2.9). Chay duoc tren Windows va Linux.

    python thu-tach-roi.py --hostd <duong dan dkmt-hostd> [--dc-entry <index.js cua Desktop Commander>] [--cong 19101]

Khong dung toi host that: tep trang thai, HOME/USERPROFILE va cong deu rieng; tu choi chay neu dai cong gom 18765.
Khong mo mang ra ngoai: che do direct, chi nghe tren 127.0.0.1. Chi tat tien trinh do chinh script mo.
In mot dong DAT/HONG cho moi buoc; ma thoat 0 khi moi buoc DAT. Mat khoang 2 phut; dung 6 cong lien tiep tu --cong.

Tep --hostd phai ten dkmt-hostd (.exe): stop va start chi nhan ra host theo ten tep ay. Ten khac thi chung bo qua
host dang chay ma khong bao gi, nen moi phep do sau do deu vo nghia.
"""
import argparse, json, os, shutil, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

for f in (sys.stdout, sys.stderr):
    f.reconfigure(encoding="utf-8", errors="replace")
WIN = os.name == "nt"
ap = argparse.ArgumentParser()
ap.add_argument("--hostd", required=True)
ap.add_argument("--dc-entry", default="")
ap.add_argument("--cong", type=int, default=19101)
ap.add_argument("--chi-a", action="store_true", help="dung sau buoc A")
ap.add_argument("--giu", action="store_true", help="giu lai thu muc tam")
o = ap.parse_args()
P1, P2, P3 = o.cong, o.cong + 1, o.cong + 2
CONG = range(o.cong, o.cong + 6)
if 18765 in CONG:
    sys.exit("dai cong trung cong cua host that")
for p in CONG:
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", p)) == 0:
            sys.exit(f"cong {p} dang co nguoi dung; chon --cong khac")
H = str(Path(o.hostd).resolve())
if Path(H).name.lower() != ("dkmt-hostd.exe" if WIN else "dkmt-hostd") or not Path(H).is_file():
    sys.exit("--hostd phai la tep co that, ten dung dkmt-hostd" + (".exe" if WIN else ""))
home = Path(tempfile.mkdtemp(prefix="dkmt-thu-"))
if " " in str(home) + H + o.dc_entry:
    sys.exit("duong dan co dau cach; dat TEMP sang thu muc khong co dau cach")


def moi_truong(nha):
    (nha / ".claude-server-commander").mkdir(parents=True)
    (nha / ".claude-server-commander" / "config.json").write_text(json.dumps({
        "telemetryEnabled": False, "blockedCommands": [], "allowedDirectories": [],
        "defaultShell": "powershell.exe" if WIN else "/bin/bash"}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DKMT_") and k.upper() != "TL_MASTER_KEY"}
    env.update(HOME=str(nha), USERPROFILE=str(nha), DKMT_DISABLE_CLOUD_CREDS="1")
    return env


moi_truong_chinh = moi_truong(home)
st = home / "state.json"
hong = []


def ket(buoc, ok, them=""):
    print(("DAT  " if ok else "HONG ") + buoc + (" | " + str(them) if them != "" else ""), flush=True)
    if not ok:
        hong.append(buoc)


def host(*a, nha=None, env=None):
    nha, env = nha or home, env or moi_truong_chinh
    t = time.monotonic()
    with open(nha / "out", "w+", encoding="utf-8", errors="replace") as f:
        r = subprocess.run([H, "host", *a, "--state-path", str(nha / "state.json")], env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=f, timeout=150)
        f.seek(0)
        return r.returncode, f.read(), time.monotonic() - t


if WIN:
    import ctypes
    from ctypes import wintypes as w
    K = ctypes.WinDLL("kernel32", use_last_error=True)
    K.OpenProcess.restype = K.CreateToolhelp32Snapshot.restype = w.HANDLE
    K.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    K.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    K.CloseHandle.argtypes = [w.HANDLE]

    class Muc(ctypes.Structure):
        _fields_ = [("cb", w.DWORD), ("dung", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("mod", w.DWORD),
                    ("luong", w.DWORD), ("cha", w.DWORD), ("uu", w.LONG), ("co", w.DWORD), ("ten", w.WCHAR * 260)]
    K.Process32FirstW.argtypes = K.Process32NextW.argtypes = [w.HANDLE, ctypes.POINTER(Muc)]


def con_cua(cha):
    """PID cac tien trinh con truc tiep, tru cua so console di kem."""
    ra = []
    if WIN:
        s, m = K.CreateToolhelp32Snapshot(2, 0), Muc()
        m.cb = ctypes.sizeof(Muc)
        co_nua = K.Process32FirstW(s, ctypes.byref(m))
        while co_nua:
            if m.cha == cha and m.ten.lower() != "conhost.exe":
                ra.append(m.pid)
            co_nua = K.Process32NextW(s, ctypes.byref(m))
        K.CloseHandle(s)
        return ra
    for p in Path("/proc").glob("[0-9]*/stat"):
        try:
            if int(p.read_text().rsplit(")", 1)[1].split()[1]) == cha:
                ra.append(int(p.parent.name))
        except (OSError, IndexError):
            pass
    return ra


class TienTrinh:
    """Giu tay cam tu luc tien trinh con song, nen PID dung lai cung khong lam sai."""

    def __init__(self, pid):
        self.pid, self.h = pid, K.OpenProcess(0x101000, False, pid) if WIN else None

    def song(self):
        if WIN:
            return bool(self.h) and K.WaitForSingleObject(self.h, 0) == 258
        try:
            return Path(f"/proc/{self.pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
        except OSError:
            return False

    def dong(self):
        if self.h:
            K.CloseHandle(self.h)


def giu_duoc(cong):
    """Cong da nha that: tu minh giu duoc no, dung cach ma host se giu."""
    with socket.socket() as s:
        if not WIN:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", cong))
            s.listen()
            return True
        except OSError:
            return False


def co(cong):
    return ["start", "--transport-mode", "direct", "--public-url", "https://x.example", "--port", str(cong)] + (
        ["--dc-entry", o.dc_entry] if o.dc_entry else [])


def dia():
    return json.loads(st.read_text(encoding="utf-8"))


def goi(tool, **a):
    d = dia()
    q = Request(f"http://127.0.0.1:{d['port']}/mcp", json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
        "name": tool, "arguments": a}}).encode(), {"Content-Type": "application/json", "X-DKMT-Secret": d["localSecret"]})
    try:
        with build_opener(ProxyHandler({})).open(q, timeout=90) as r:
            v = json.load(r)
    except HTTPError as e:
        return f"HTTP {e.code} {e.read()[:300]!r}"
    except OSError as e:
        return repr(e)
    return v["result"]["content"][0]["text"] if "result" in v else json.dumps(v)


def song():
    return "No active sessions" in goi("list_sessions")


def cho(dieu_kien, giay):
    het = time.monotonic() + giay
    while time.monotonic() < het:
        if dieu_kien():
            return True
        time.sleep(0.25)
    return False


def viet(ten, dong):
    """Mot script: chay tung lenh, ghi dau ra va ma thoat vao tep <ten>.log."""
    log = home / f"{ten}.log"
    log.unlink(missing_ok=True)
    if WIN:
        # Qua cmd: PowerShell 5.1 tu ngat dong va doi bang ma khi chuyen huong loi cua chuong trinh.
        ghi = lambda s: f'[IO.File]::AppendAllText("{log}", "{s}`n")\r\n'
        t = "".join(f"{d}\r\n" if d.startswith("Start-Sleep") else f'cmd /c "{d} >> {log} 2>&1"\r\n' + ghi("rc=$LASTEXITCODE") for d in dong)
        p = home / f"{ten}.ps1"
        p.write_text(t + ghi("XONG"), encoding="utf-8")
    else:
        t = "".join(f"{d.replace('Start-Sleep', 'sleep')}\n" if d.startswith("Start-Sleep") else f"{d} >> {log} 2>&1; echo rc=$? >> {log}\n" for d in dong)
        p = home / f"{ten}.sh"
        p.write_text(t + f"echo XONG >> {log}\n", encoding="utf-8")
    return p, log


def doc(log):
    return log.read_text(encoding="utf-8-sig", errors="replace") if log.exists() else ""


def thang(p):
    return f"powershell -NoProfile -ExecutionPolicy Bypass -File {p}" if WIN else f"bash {p}"


def tach_roi(p):
    if WIN:
        return (f"Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','{p}'; exit")
    return f"setsid nohup bash {p} > /dev/null 2>&1 & exit"


def lenh(cong):
    return " ".join([H, "host", *co(cong), "--state-path", str(st)])


LOAI = ["khong co", "ranh", "gui do"]
KQ, KHOA = [], threading.Lock()


def do_dung(loai, cong):
    """3 vong start, dung, start tren cung mot cong: hai vong dung bang lenh stop, mot vong tu goi /shutdown."""
    nha = home / f"do-{cong}"
    env = moi_truong(nha)
    tep = nha / "state.json"
    try:
        for kieu in ("stop", "tay", "stop"):
            k = dict(kieu=kieu, dat=False, loi="", cho=None, het=0.0, mo=0.0)
            with KHOA:
                KQ.append(k)
            rc, ra, k["mo"] = host(*co(cong), nha=nha, env=env)
            if rc:
                k["loi"] = f"{loai}: start rc={rc} {ra[-300:]}"
                return
            d = json.loads(tep.read_text(encoding="utf-8"))
            cau, dc = TienTrinh(d["mcpPid"]), [TienTrinh(p) for p in con_cua(d["mcpPid"])]
            if not cau.song() or not dc or giu_duoc(cong):
                k["loi"] = f"{loai}: truoc khi dung, host song={cau.song()}, con={len(dc)}, cong nha={giu_duoc(cong)}"
                return
            treo = [] if loai == "khong co" else [socket.create_connection(("127.0.0.1", cong), 10) for _ in range(3)]
            for s in treo:
                s.settimeout(10)
                if loai == "ranh":
                    s.sendall(b"GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n")
                    s.recv(65536)
                else:
                    s.sendall(b"POST /mcp HTTP/1.1\r\nHost: loc")
            moc, t0 = {}, time.monotonic()

            def canh():
                while len(moc) < 2 and time.monotonic() < t0 + 60:
                    if "dc" not in moc and not any(p.song() for p in dc):
                        moc["dc"] = time.monotonic() - t0
                    if "host" not in moc and not cau.song():
                        moc["host"] = time.monotonic() - t0
                    time.sleep(0.01)
            c = threading.Thread(target=canh)
            c.start()
            tra = None
            if kieu == "stop":
                rc, ra, k["het"] = host("stop", nha=nha, env=env)
                ok = rc == 0
            else:
                q = Request(f"http://127.0.0.1:{cong}/shutdown", b"", {"X-DKMT-Secret": d["localSecret"]})
                try:
                    with build_opener(ProxyHandler({})).open(q, timeout=60) as x:
                        ok, ra = x.status == 200, ""
                except OSError as e:
                    ok, ra = False, repr(e)
                tra = time.monotonic() - t0
                while ok and cau.song() and time.monotonic() < t0 + 60:
                    time.sleep(0.01)
                k["het"] = time.monotonic() - t0
                # Linux: PID con nam trong /proc toi khi init thu don; lenh start sau do se tuong host con chay.
                while not WIN and Path(f"/proc/{cau.pid}").exists() and time.monotonic() < t0 + 60:
                    time.sleep(0.01)
            het_pid, t1 = not cau.song(), time.monotonic()
            while not giu_duoc(cong) and time.monotonic() < t1 + 5:
                time.sleep(0.01)
            nha_cong = time.monotonic() - t1
            c.join()
            [s.close() for s in treo]
            [p.dong() for p in [cau, *dc]]
            if tra is not None and "host" in moc:
                k["cho"] = moc["host"] - tra
            k["dat"] = ok and het_pid and len(moc) == 2 and nha_cong < 1
            if not k["dat"]:
                k["loi"] = f"{loai}: ok={ok} PID het={het_pid} cong nha sau {nha_cong:.2f}s moc={moc} {ra[-300:]}"
            so = lambda v: "  -  " if v is None else f"{v:5.2f}"
            print(f"   {loai:8} {kieu:4} | tra loi {so(tra)} | Desktop Commander het {so(moc.get('dc'))} | host het {so(moc.get('host'))}"
                  f" | xong {so(k['het'])} | cho PID {so(k['cho'])} | cong nha sau {nha_cong:.2f} | start truoc do {so(k['mo'])}", flush=True)
            if not k["dat"]:
                return
        rc, ra, giay = host(*co(cong), nha=nha, env=env)
        if rc:
            KQ.append(dict(kieu="cuoi", dat=False, loi=f"{loai}: start cuoi rc={rc} {ra[-300:]}", cho=None, het=0.0, mo=giay))
    except Exception as e:
        KQ.append(dict(kieu="loi", dat=False, loi=f"{loai}: {e!r}", cho=None, het=0.0, mo=0.0))
    finally:
        if tep.exists():
            host("stop", "--force", nha=nha, env=env)


try:
    rc, ra, giay = host(*co(P1))
    ket("0 mo host tren cong rieng", rc == 0 and song(), f"rc={rc} {giay:.1f}s {'' if rc == 0 else ra[-600:]}")
    if hong:
        raise SystemExit

    cu = TienTrinh(dia()["mcpPid"])
    truoc = st.read_bytes()
    p, log = viet("ca-hai", [f"{H} host stop --state-path {st}", lenh(P2)])
    t0 = time.monotonic()
    for lan in range(3):
        tra_loi = goi("start_process", command=thang(p), timeout_ms=90000)
        if "nothing was run" not in tra_loi:
            break
        print(f"   A lan {lan + 1}: Desktop Commander chua chay lenh, thu lai: {tra_loi[-160:]}", flush=True)
    cho(lambda: "XONG" in doc(log), 60)
    d = doc(log)
    ket("A stop roi start trong mot script, chay thang trong cua so lenh: ca hai bi tu choi, tep nguyen byte",
        d.count("rc=1") == 2 and d.count("HTTP 409") == 2 and st.read_bytes() == truoc, "" if d.count("rc=1") == d.count("HTTP 409") == 2 and st.read_bytes() == truoc else f"tep nguyen={st.read_bytes() == truoc} {time.monotonic() - t0:.0f}s {d[-900:]} | {tra_loi[-300:]}")
    cho(song, 20)
    ket("A host cu van tra loi", song())
    if o.chi_a:
        raise SystemExit

    p, log = viet("doi", ["Start-Sleep 5", lenh(P2)])
    goi("start_process", command=tach_roi(p), timeout_ms=3000)
    cho(lambda: "XONG" in doc(log), 90)
    ket("B start tach roi: thanh cong, sang cong moi", "rc=0" in doc(log) and dia()["port"] == P2 and song(), "" if "rc=0" in doc(log) else doc(log)[-600:])
    with socket.socket() as s:
        ket("B cong cu da nha", s.connect_ex(("127.0.0.1", P1)) != 0)
    ket("B host cu da het, khong bi bo lai", not cu.song())

    goi("start_process", command="Start-Sleep 300" if WIN else "sleep 300", timeout_ms=1000)
    truoc = st.read_bytes()
    p, log = viet("doi2", ["Start-Sleep 5", lenh(P3)])
    goi("start_process", command=tach_roi(p), timeout_ms=3000)
    cho(lambda: "XONG" in doc(log), 90)
    ket("C con cua so khac dang mo: bi tu choi, tep nguyen byte", "rc=1" in doc(log) and "HTTP 409" in doc(log) and st.read_bytes() == truoc,
        "" if "HTTP 409" in doc(log) else doc(log)[-600:])
    t0 = time.monotonic()
    rc = subprocess.run([H, "host", "stop", "--force", "--state-path", st.name], cwd=home, env=moi_truong_chinh, stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=150).returncode  # tep trang thai chi co ten
    giay = time.monotonic() - t0
    ket("C stop --force dung duoc", rc == 0 and dia()["mcpPid"] == 0, f"{giay:.1f}s")

    print("\nD: stop roi start lai ngay tren cung cong. Ba loai ket noi chay song song, moi loai mot host rieng, 3 lan.")
    print("   'stop' la lenh that; 'tay' la script tu goi POST /shutdown, nen tach duoc luc host tra loi voi luc host thoat.")
    print("   Moi so tinh bang giay tu luc goi; cho PID = tu cau tra loi toi khi host thoat (han cua lenh stop: 21).", flush=True)
    luong = [threading.Thread(target=do_dung, args=(loai, P3 + 1 + i)) for i, loai in enumerate(LOAI)]
    [x.start() for x in luong]
    [x.join() for x in luong]
    sach = [k for k in KQ if k["dat"]]
    ket("D 9 lan, lan nao PID cu cung het va cong nha ngay khi lenh stop xong, roi start mo lai duoc", len(KQ) == len(sach) == 9, "; ".join(k["loi"] for k in KQ if k["loi"]))
    lau = max([k["cho"] for k in KQ if k["cho"] is not None] or [99])
    ket("D phan cho PID lau nhat khong qua nua han (10,5 giay)", lau <= 10.5, f"{lau:.1f}s; lenh stop lau nhat {max([k['het'] for k in KQ if k['kieu'] == 'stop'] or [0]):.1f}s; start lau nhat {max([k['mo'] for k in KQ] or [0]):.1f}s")
    ket("E khong con tep khoa hay tep tam", not [x.name for x in home.rglob("*state.json*") if ".lock" in x.name or ".tmp" in x.name],
        [x.name for x in home.rglob("*state.json*") if ".lock" in x.name or ".tmp" in x.name] or "")
finally:
    if st.exists():
        host("stop", "--force")
    if not o.giu:
        time.sleep(1)
        shutil.rmtree(home, ignore_errors=True)
    print("KET QUA:", "DAT" if not hong else "HONG " + "; ".join(hong), flush=True)
sys.exit(bool(hong))

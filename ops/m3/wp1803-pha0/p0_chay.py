"""wp1803 pha 0 (dac ta r2 9513ae26 muc 3): do nhan qua r1252/t62/r927 tren master a47f405c. Khong goi AI. Giu khoa may.
Hai moi truong: H = moi truong con harness r7e (venv python), F = PATH day du (Python he thong)."""
import datetime as dt, json, os, subprocess, sys, threading, time
sys.dont_write_bytecode = True

SID = "session_015GtxrYExCsKSeTKZXdryuH"
P = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\p0"
M = P + r"\m"
H = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e\harness"
VENV = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e\venv\Scripts\python.exe"
SYS = r"C:\Program Files\Python312\python.exe"
OUT = P + r"\ket-qua"
KHOA = r"C:\tl-win\KHOA.txt"
NHOM = "WP1803_P0_NHOM"
done = threading.Event()


def utc(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def beat(bd):
    with open(KHOA, encoding="utf-8") as f:
        cur = f.read()
    if cur.strip() and not cur.startswith(SID + "\t"):
        return False
    now = time.time()
    with open(KHOA, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{SID}\t{utc(bd)}\t{utc(now + 3600)}\twp1803 pha 0 do nhan qua (khong AI)\t{utc(now)}\n")
    return True


def log(**o):
    o.setdefault("t", utc())
    with open(OUT + r"\chay.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(o, ensure_ascii=False) + "\n")


def main():
    if os.environ.get(NHOM) != "1":
        p = subprocess.Popen([sys.executable, "-B", "-u", __file__], stdin=subprocess.DEVNULL,
                             env=dict(os.environ, **{NHOM: "1"}), creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        return p.wait()
    with open(KHOA, encoding="utf-8") as f:
        if f.read().strip():
            print("KHOA DANG BI GIU"); return 2
    bd = time.time()
    beat(bd)
    os.makedirs(OUT, exist_ok=False)
    threading.Thread(target=lambda: [beat(bd) for _ in iter(lambda: done.wait(600), True)], daemon=True).start()
    try:
        head = subprocess.run(["git", "-C", M, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        st = subprocess.run(["git", "-C", M, "status", "--porcelain"], capture_output=True, text=True).stdout
        log(ev="start", head=head, sach=st == "", pid=os.getpid())
        if head != "a47f405c179941db9352d275d7a93589bb8bdc48" or st:
            log(ev="stop", why="checkout"); return 6
        sys.path.insert(0, H)
        import runner
        runner.SCR = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "wp1803-p0")
        with open(os.path.join(H, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        env_h = runner.build_env(cfg, OUT, "windows", py=VENV)
        env_f = dict(os.environ)
        env_f.pop(NHOM, None)
        do = P + r"\p0_do.py"
        viec = [
            ("r927-H", VENV, env_h, ["r927", "3"]), ("r927-F", SYS, env_f, ["r927", "3"]),
            ("t62-H", VENV, env_h, ["t62", "20"]), ("t62-F", SYS, env_f, ["t62", "20"]),
            ("r1252-H-4", VENV, env_h, ["r1252", "20", None, "4"]),
            ("r1252-H-8", VENV, env_h, ["r1252", "20", None, "8"]),
            ("r1252-H-15", VENV, env_h, ["r1252", "20", None, "15"]),
        ]
        for ten, py, env, a in viec:
            a = list(a)
            if len(a) == 2:
                a.append(None)
            a[2] = OUT + "\\" + ten + ".jsonl"
            t0 = time.time()
            p = subprocess.run([py, "-B", do, *a], env=env, cwd=P, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=3600)
            log(ev="viec", ten=ten, rc=p.returncode, giay=round(time.time() - t0, 1), stdout=p.stdout[-300:], stderr=p.stderr[-1500:])
        for ca in ("r1252_trang_thai_khac_khong_bi_de", "t62_qua_han_ma_khong_giet_het_cay_phai_tra_125",
                   "r927_lenh_run_ghi_effort_va_sandbox_vao_run_json"):
            kq = []
            for i in range(10):
                t0 = time.time()
                p = subprocess.run([SYS, "-B", os.path.join(M, ".claude", "dev", "launcher_test.py"), "--lap-ca", ca, "--lan", "1"],
                                   env=env_f, cwd=M, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
                dong = [l for l in p.stdout.splitlines() if l.strip()]
                kq.append(dict(rc=p.returncode, giay=round(time.time() - t0, 1), cuoi=dong[-3:]))
            log(ev="lap_F", ca=ca, kq=kq)
        pyc = [os.path.join(r, d) for r, ds, _ in os.walk(H) for d in ds if d == "__pycache__"]
        log(ev="harness_pycache", co=pyc)
        log(ev="end", giay=round(time.time() - bd))
    finally:
        done.set()
        with open(KHOA, encoding="utf-8") as f:
            mine = f.read().startswith(SID)
        if mine:
            open(KHOA, "w").close()
        kt = time.time()
        with open(r"C:\tl-win\do-luong.csv", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{utc(kt)},{SID},wp1803,a47f405c,wp1803 pha 0 do nhan qua r1252/t62/r927 (H venv + F he thong),xem-ket-qua,xem-ket-qua,0,{int(kt - bd)},"
                    f"wp1803 pha 0,khong,khong,may=DESKTOP-T9R33P2; khoa {utc(bd)}-{utc(kt)}; out p0\\ket-qua; khong AI\n")
        print("XONG", utc(kt), "khoa nha" if mine else "KHOA KHONG CON CUA PHIEN", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

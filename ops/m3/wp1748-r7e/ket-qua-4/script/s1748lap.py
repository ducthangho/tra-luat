"""wp1748: chay lap 20 lan hai ca launcher (r1252, t62) tren B va T, Windows, moi truong con nhu harness r7e.
Khong goi AI. Giu khoa may C:\\tl-win\\KHOA.txt (ADR-0057/0058/0059). Tu chay lai trong nhom tien trinh rieng (r7d)."""
import datetime as dt, json, os, subprocess, sys, time

SID = "session_015GtxrYExCsKSeTKZXdryuH"
R = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
H = R + r"\harness"
PY = R + r"\venv\Scripts\python.exe"
OUT = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-lap20"
SCR = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "wp1748-lap20")
KHOA = r"C:\tl-win\KHOA.txt"
IDS = ["r1252_trang_thai_khac_khong_bi_de", "t62_qua_han_ma_khong_giet_het_cay_phai_tra_125"]
SHA = {"B": "93a53ff220234bb0d1636807483ebdb171c763f9", "T": "f4b1b5aeb5fe2cd987b7d452775aaf9ff67cf3cd"}
N = 20
NHOM = "WP1748_LAP_NHOM"


def utc(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ghi_khoa(bd, now):
    with open(KHOA, encoding="utf-8") as f:
        cur = f.read()
    if cur.strip() and not cur.startswith(SID):
        return False
    with open(KHOA, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{SID}\t{utc(bd)}\t{utc(now + 3600)}\twp1748 lap20 r1252+t62 B/T Windows\t{utc(now)}\n")
    return True


def main():
    if os.environ.get(NHOM) != "1":
        p = subprocess.Popen([sys.executable, "-u", __file__], stdin=subprocess.DEVNULL, env=dict(os.environ, **{NHOM: "1"}),
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        sys.exit(p.wait())
    with open(KHOA, encoding="utf-8") as f:
        if f.read().strip():
            print("KHOA DANG BI GIU - dung"); sys.exit(2)
    bd = time.time()
    ghi_khoa(bd, bd)
    os.makedirs(OUT, exist_ok=False)
    sys.path.insert(0, H)
    import runner
    runner.SCR = SCR
    os.makedirs(os.path.join(SCR, "w"), exist_ok=False)
    with open(os.path.join(H, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    log = open(os.path.join(OUT, "lap.jsonl"), "a", encoding="utf-8")
    tong = {}
    try:
        for key in ("B", "T"):
            repo = os.path.join(R, key)
            head = runner.git(repo, "rev-parse", "HEAD").stdout.strip()
            bẩn = runner.git(repo, "status", "--porcelain").stdout.strip()
            if head != SHA[key] or bẩn:
                print("REPO SAI/BAN", key, head, bool(bẩn)); sys.exit(6)
            env = runner.build_env(cfg, OUT, "windows", py=PY)
            for i in IDS:
                for n in range(1, N + 1):
                    if not ghi_khoa(bd, time.time()):
                        print("MAT KHOA - dung"); sys.exit(3)
                    ten = f"{key}-{i}-{n:02d}"
                    so, se, rp = (os.path.join(OUT, "raw", ten + x) for x in (".out", ".err", ".reap.json"))
                    os.makedirs(os.path.join(OUT, "raw"), exist_ok=True)
                    c = [PY, "-B", os.path.join(H, "reap.py"), "--timeout", str(cfg["timeouts"]["launcher_id"]),
                         "--stdout", so, "--stderr", se, "--report", rp, "--cwd", repo, "--",
                         PY, "-B", os.path.join(repo, ".claude", "dev", "launcher_test.py"), "--lap-ca", i, "--lan", "1"]
                    t0 = time.time()
                    p = subprocess.run(c, env=env, stdin=subprocess.DEVNULL, capture_output=True)
                    rep = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else None
                    txt = open(so, encoding="utf-8", errors="replace").read() if os.path.exists(so) else ""
                    dong = [l for l in txt.splitlines() if l.strip()][-3:]
                    rc = (rep or {}).get("rc", (rep or {}).get("returncode"))
                    row = dict(key=key, id=i, n=n, t0=utc(t0), s=round(time.time() - t0, 1), reap_rc=p.returncode, rep=rep, tail=dong)
                    log.write(json.dumps(row, ensure_ascii=False) + "\n"); log.flush(); os.fsync(log.fileno())
                    tong.setdefault(f"{key} {i}", []).append(rc)
                    print(ten, "rc", rc, row["s"], "s", dong[-1:] if dong else "", flush=True)
    finally:
        log.close()
        with open(os.path.join(OUT, "tong.json"), "w", encoding="utf-8") as f:
            json.dump(tong, f, ensure_ascii=False, indent=1)
        with open(KHOA, encoding="utf-8") as f:
            mine = f.read().startswith(SID)
        if mine:
            open(KHOA, "w").close()
        kt = time.time()
        with open(r"C:\tl-win\do-luong.csv", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{utc(kt)},{SID},wp1748,93a53ff2+f4b1b5ae,wp1748 lap20 r1252+t62 B/T Windows (harness r7e env; tuan tu),xem-tong,xem-tong,0,{int(kt - bd)},"
                    f"M3 wp1748 do chap chon,khong,khong,may=DESKTOP-T9R33P2; khoa {utc(bd)}-{utc(kt)}; out wp1748-lap20\n")
        print("XONG", utc(kt), "khoa nha" if mine else "KHOA KHONG CON CUA PHIEN", flush=True)


if __name__ == "__main__":
    main()

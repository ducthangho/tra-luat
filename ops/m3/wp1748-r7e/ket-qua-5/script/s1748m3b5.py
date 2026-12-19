"""wp1748 M3 suat -5 (r36, MCR-1642-37): MOT lenh reap.py + wsl_leg.py cho (B, posix), dung doi so controller.leg sinh ra;
roi ghep voi B-windows, T-windows, T-posix cua run1 (niem phong 0d12fddf) vao run4-ghep, chay table.py, SHA256SUMS. Khong goi AI.
Khoa C:\\tl-win\\KHOA.txt: da lay boi s1748khoa4.py; script nay doc lai, nhip tim 600 s (ADR-0059), nha khi xong."""
import datetime as dt, hashlib, json, os, shutil, subprocess, sys, threading, time

SID = "session_015GtxrYExCsKSeTKZXdryuH"
R = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
H = R + r"\harness"
KHOA = r"C:\tl-win\KHOA.txt"
MAN = "ad428641867e4125a38925782348177a9687afe24f718bf110aa80b554395980"
SUMS1 = "f776fa2130b1272b30766a5301ec3a11c2bbaf7fa1167202790d9f67a46e0caf"
B_SHA = "93a53ff220234bb0d1636807483ebdb171c763f9"
WORK = "/root/wp1748-m3/run5-B"
RUN4, GHEP, RUN1 = R + r"\run5", R + r"\run5-ghep", R + r"\run1"
NHOM = "WP1748_M3B5_NHOM"
lost = threading.Event()
done = threading.Event()


def utc(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def wslpath(p):
    p = os.path.abspath(p)
    return "/mnt/" + p[0].lower() + p[2:].replace("\\", "/")


LOGF = None


def log(**o):
    o.setdefault("t", utc())
    LOGF.write(json.dumps(o, ensure_ascii=False, sort_keys=True) + "\n"); LOGF.flush(); os.fsync(LOGF.fileno())


def beat():
    with open(KHOA, encoding="utf-8") as f:
        cur = f.read()
    if not cur.startswith(SID + "\t"):
        return False
    p = cur.rstrip("\n").split("\t")
    now = time.time()
    with open(KHOA, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join([SID, p[1], utc(now + 3600), p[3], utc(now)]) + "\n")
    return True


def heartbeat():
    while not done.wait(600):
        if not beat():
            lost.set(); log(ev="lock_lost"); return
        log(ev="beat")


def sums(root):
    out = []
    for r, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != "_scratch")
        for x in sorted(fs):
            p = os.path.join(r, x)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel != "SHA256SUMS":
                out.append(f"{sha(p)}  {rel}\n")
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.writelines(sorted(out, key=lambda s: s.split("  ", 1)[1]))
    return sha(os.path.join(root, "SHA256SUMS")), len(out)


def main():
    global LOGF
    if os.environ.get(NHOM) != "1":
        p = subprocess.Popen([sys.executable, "-u", __file__], stdin=subprocess.DEVNULL, env=dict(os.environ, **{NHOM: "1"}),
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        return p.wait()
    t0 = float(open(r"C:\tl-win\clock_start_m3_5.txt").read().strip())
    stop_at, abs_at = t0 + 17400, t0 + 18000
    if not beat():
        print("KHOA KHONG PHAI CUA PHIEN"); return 2
    os.makedirs(RUN4, exist_ok=False)
    LOGF = open(os.path.join(RUN4, "chay.jsonl"), "a", encoding="utf-8")
    rc = 0
    try:
        tok = R + r"\token5.txt"
        log(ev="start", pid=os.getpid(), python=sys.version, clock_start=utc(t0), stop_at=utc(stop_at), abs_at=utc(abs_at),
            token_sha256=sha(tok) if os.path.exists(tok) else None)
        if sha(H + r"\MANIFEST.sha256") != MAN or sha(RUN1 + r"\SHA256SUMS") != SUMS1:
            log(ev="stop", why="manifest/sums lech"); return 31
        h = subprocess.run(["git", "-C", R + r"\B", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        st = subprocess.run(["git", "-C", R + r"\B", "status", "--porcelain"], capture_output=True, text=True).stdout
        if h != B_SHA or st:
            log(ev="stop", why="checkout", head=h); return 31
        threading.Thread(target=heartbeat, daemon=True).start()
        out = RUN4 + r"\B-posix"
        rep = RUN4 + r"\B-posix.reap"
        tmo = max(1, int(abs_at - 300 - time.time()))
        cmd = ["wsl.exe", "-d", "Ubuntu", "-u", "root", "--", "/usr/bin/python3", "-B", wslpath(H + r"\wsl_leg.py"),
               "--src-harness", wslpath(H), "--manifest-sha256", MAN, "--src-repo", wslpath(R + r"\B"),
               "--sha", B_SHA, "--key", "B", "--work", WORK, "--back", wslpath(out), "--stop-at", str(stop_at),
               "--abs-at", str(abs_at), "--python", "/root/wp1748-m3-r7e-venv/bin/python"]
        full = [sys.executable, "-B", H + r"\reap.py", "--timeout", str(tmo), "--stdout", rep + ".out",
                "--stderr", rep + ".err", "--report", rep + ".json", "--"] + cmd
        log(ev="leg_start", key="B", platform="posix", cmd=cmd, timeout=tmo)
        p = subprocess.Popen(full, stdin=subprocess.DEVNULL)
        while True:
            try:
                lrc = p.wait(timeout=60); break
            except subprocess.TimeoutExpired:
                log(ev="progress")
        subprocess.run(["wsl.exe", "-d", "Ubuntu", "-u", "root", "--", "pkill", "-9", "-f", WORK], capture_output=True)
        ps = subprocess.run(["wsl.exe", "-d", "Ubuntu", "-u", "root", "--", "ps", "-eo", "pid=,args="],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        con = [x for x in ps.stdout.splitlines() if WORK in x and "ps -eo" not in x]
        r = json.load(open(rep + ".json", encoding="utf-8")) if os.path.exists(rep + ".json") else None
        log(ev="leg_end", key="B", platform="posix", reap_rc=lrc, report=r, wsl_ps_rc=ps.returncode, wsl_remaining=con)
        # ghep
        os.makedirs(GHEP, exist_ok=False)
        for leg in ("B-windows", "T-windows", "T-posix"):
            shutil.copytree(os.path.join(RUN1, leg), os.path.join(GHEP, leg))
            for x in (".reap.out", ".reap.err", ".reap.json"):
                if os.path.exists(os.path.join(RUN1, leg + x)):
                    shutil.copy2(os.path.join(RUN1, leg + x), os.path.join(GHEP, leg + x))
        if os.path.isdir(out):
            shutil.copytree(out, os.path.join(GHEP, "B-posix"))
        for x in (".reap.out", ".reap.err", ".reap.json"):
            if os.path.exists(rep + x):
                shutil.copy2(rep + x, os.path.join(GHEP, "B-posix" + x))
        bad = 0
        for line in open(RUN1 + r"\SHA256SUMS", encoding="utf-8"):
            hh, rel = line.rstrip("\n").split("  ", 1)
            if rel.split("/")[0].split(".")[0] in ("B-windows", "T-windows", "T-posix") and rel.split("/")[0] != "B-posix.reap":
                q = os.path.join(GHEP, rel.replace("/", os.sep))
                if not os.path.isfile(q) or sha(q) != hh:
                    bad += 1
        log(ev="ghep", lech_so_voi_run1=bad)
        tb = subprocess.run([sys.executable, "-B", H + r"\table.py", "--harness", H, "--out", GHEP],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        log(ev="table", rc=tb.returncode, stderr=tb.stderr[-2000:])
        rc = 32 if lost.is_set() else 0
        log(ev="end", rc=rc, elapsed=round(time.time() - t0))
    finally:
        done.set()
        LOGF.close()
        s4, n4 = sums(RUN4)
        sg, ng = sums(GHEP) if os.path.isdir(GHEP) else (None, 0)
        with open(KHOA, encoding="utf-8") as f:
            mine = f.read().startswith(SID)
        if mine:
            open(KHOA, "w").close()
        kt = time.time()
        with open(r"C:\tl-win\do-luong.csv", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{utc(kt)},{SID},wp1748,93a53ff2,wp1748 M3 suat -5 bu B-posix (reap+wsl_leg; harness r7e ad428641; ghep table.py),xem-bang,xem-bang,xem-bang,{int(kt - t0)},"
                    f"M3 wp1748 suat -5,khong,khong,may=DESKTOP-T9R33P2; token gh1642-wp1748-r7e-m3-03; khoa {utc(t0)}-{utc(kt)}; run5 SUMS {s4[:8]} ({n4}); run5-ghep SUMS {(sg or '-')[:8]} ({ng}); chua dien giai\n")
        print("XONG", utc(kt), "rc", rc, "run5", s4, n4, "ghep", sg, ng, "khoa nha" if mine else "KHOA KHONG CON CUA PHIEN", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())

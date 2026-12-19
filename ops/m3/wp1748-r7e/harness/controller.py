#!/usr/bin/env python3
"""controller.py - LENH M3 DUY NHAT cua wp1748 r6 tren DESKTOP-T9R33P2 (Windows native). Chi thu vien chuan.

dung: python -u controller.py --harness H --manifest-sha256 X --b-repo DIR --t-repo DIR --bundle F --out D --scratch S
                              --clock-start EPOCH --lock C:\\tl-win\\KHOA.txt --session SID --token-file F
Thu tu: (0) bam lai MANIFEST + tung tep harness + bundle + manifest ID niem phong, ghi log TRUOC khi chay B; lech => dung.
(1) kiem hai checkout: B = config.B, T = config.T, cha duy nhat cua T la B, ca hai sach. (2) bon luot theo config.order:
B-windows, B-posix, T-windows, T-posix. Windows: runner.py trong mot Job object (reap.py). POSIX: wsl_leg.py trong WSL2,
thu muc moi tren ext4; sau luot quet tien trinh trong distro con mang duong dan luot. (3) table.py sinh bang. (4) SHA256SUMS.
Ngan sach theo --clock-start: canh bao +warn, dung viec +stop (khong mo luot/don vi moi), tuyet doi +absolute. Nhip tim khoa
moi 600 s: doc lai, chi ghi khi dong van mang SID nay; mat khoa => dung ca cay ngay, khong lay lai. Khong thu lai buoc nao.
Ma thoat: 0 da di het quy trinh (KHONG noi gi ve xanh/do); 30 lech bam; 31 checkout sai; 32 mat khoa; 33 het ngan sach;
34 (r7e) thu muc scratch khong cho dat OWNER/DACL nhu fixture ACL can (#1748 7867982763) - dung truoc moi luot.
Nhom tien trinh rieng (r7d, #1748 7863977543): tren Windows `os.kill(pid, 0)` cua mot ca test gui Ctrl+C toi MOI tien trinh
chung console. Lan goi dau, main() tu chay lai controller trong CREATE_NEW_PROCESS_GROUP (Ctrl+C bi tat, con chau thua
ke) roi cho; tien trinh goc lo SIGINT. Bien NHOM_ENV danh dau lan chay trong nhom rieng va bi go truoc khi sinh con."""
import datetime as dt, hashlib, json, os, signal, subprocess, sys, threading, time

H0 = os.path.dirname(os.path.abspath(__file__))
NHOM_ENV = "WP1748_CTL_NHOM"
CREATE_NEW_PROCESS_GROUP = 0x00000200


def chay_trong_nhom_rieng(cmd, popen=None):
    """r7d: sinh `cmd` trong nhom tien trinh MOI (Ctrl+C cua console khong toi no va con chau no), danh dau NHOM_ENV."""
    popen = popen or subprocess.Popen
    return popen(cmd, stdin=subprocess.DEVNULL, env=dict(os.environ, **{NHOM_ENV: "1"}),
                 creationflags=CREATE_NEW_PROCESS_GROUP)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def utc(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def wslpath(p):
    p = os.path.abspath(p)
    return "/mnt/" + p[0].lower() + p[2:].replace("\\", "/")


def lock_beat(path, sid, now):
    """ADR-0059 muc 1 va 4: doc lai; chi ghi lai khi dong van mang `sid`. Giu `UTC bat dau` va `viec`; han = now + 1 gio
    (<= 2 gio); nhip tim = now. Tra dong da ghi, hoac None khi khoa khong con la cua phien nay (rong, phien khac, sai dang)."""
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8-sig")
    lines = [x for x in raw.splitlines() if x.strip()]
    if len(lines) != 1:
        return None
    f5 = lines[0].split("\t")
    if len(f5) not in (4, 5) or f5[0] != sid:
        return None
    line = "\t".join([sid, f5[1], utc(now + 3600), f5[3], utc(now)]) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(line)
    return line


def kiem_acl(H, scratch, chay=None):
    """r7e: chay probe_acl.py --dir <scratch> (thu muc ma runner dat TEMP cho ca test). Dat chi khi rc 0 VA JSON dat=true
    VA moi ma bang 0. Tra (dat, chi_tiet)."""
    chay = chay or subprocess.run
    r = chay([sys.executable, "-B", os.path.join(H, "probe_acl.py"), "--dir", scratch], capture_output=True, text=True,
             encoding="utf-8", errors="replace")
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        j = None
    dat = r.returncode == 0 and isinstance(j, dict) and j.get("dat") is True and bool(j.get("ket_qua")) and \
        all(v == 0 for v in j["ket_qua"].values())
    return dat, dict(rc=r.returncode, json=j, stderr=(r.stderr or "")[-300:])


class Ctl:
    def __init__(self, a):
        self.a = a
        os.makedirs(a["--out"], exist_ok=False)
        self.logf = open(os.path.join(a["--out"], "controller.jsonl"), "a", encoding="utf-8")
        self.lk = threading.Lock()
        self.lost = threading.Event()
        self.done = threading.Event()
        self.cur = None  # (kind, Popen, work path)

    def log(self, **o):
        o.setdefault("t", utc())
        with self.lk:
            self.logf.write(json.dumps(o, sort_keys=True, ensure_ascii=False) + "\n")
            self.logf.flush()
            os.fsync(self.logf.fileno())
        print(json.dumps(o, ensure_ascii=False)[:400], flush=True)

    # ---------------- khoa (ADR-0057/0058/0059)
    def heartbeat(self):
        while not self.done.wait(600):
            try:
                line = lock_beat(self.a["--lock"], self.a["--session"], time.time())
            except OSError as ex:
                line = None
                self.log(ev="lock_error", error=f"{type(ex).__name__}: {ex}")
            if line is None:
                self.log(ev="lock_lost")
                self.lost.set()
                self.kill_current()
                return
            self.log(ev="lock_heartbeat", line=line.rstrip("\n"))

    def kill_current(self):
        c = self.cur
        if not c:
            return
        kind, p, work = c
        try:
            p.kill()  # reap.py chet => job dong => ca cay Windows chet (KILL_ON_JOB_CLOSE)
        except OSError:
            pass
        if kind == "posix":
            self.wsl_kill(work)

    def wsl_kill(self, work):
        cfg = self.cfg["wsl"]
        subprocess.run(["wsl.exe", "-d", cfg["distro"], "-u", cfg["user"], "--", "pkill", "-9", "-f", work], capture_output=True)

    def wsl_ps(self, work):
        cfg = self.cfg["wsl"]
        r = subprocess.run(["wsl.exe", "-d", cfg["distro"], "-u", cfg["user"], "--", "ps", "-eo", "pid=,args="],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r.returncode, [x for x in r.stdout.splitlines() if work in x and "ps -eo" not in x]

    # ---------------- quy trinh
    def run(self):
        a = self.a
        t0 = float(a["--clock-start"])
        H = os.path.abspath(a["--harness"])
        try:
            import ctypes
            admin = bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception as ex:  # noqa: BLE001 - chi ghi nhan
            admin = f"khong do duoc: {type(ex).__name__}"
        self.log(ev="start", argv=sys.argv, python=sys.version, pid=os.getpid(), clock_start=utc(t0), elapsed=round(time.time() - t0),
                 nang_quyen=admin)
        # F-01 (review harness, P3 ctl-heartbeat-startup-delay): khoa phai dang la cua phien nay NGAY tu dau, truoc moi viec
        # khac; khong doi toi nhip tim dau tien o +600 s.
        try:
            first = lock_beat(a["--lock"], a["--session"], time.time())
        except OSError as ex:
            first = None
            self.log(ev="lock_error", error=f"{type(ex).__name__}: {ex}")
        if first is None:
            self.log(ev="stop", why="lock_not_held")
            return 32
        self.log(ev="lock_heartbeat", line=first.rstrip("\n"), first=True)
        tok = a["--token-file"]
        self.log(ev="token", file=tok, exists=os.path.exists(tok), sha256=sha256(tok) if os.path.exists(tok) else None)
        if not os.path.exists(tok):
            return 30
        if os.name == "nt":
            dat, ct = kiem_acl(H, os.path.abspath(a["--scratch"]))
            self.log(ev="acl_scratch", dat=dat, **ct)
            if not dat:
                self.log(ev="stop", why="acl_scratch")
                return 34
        man = os.path.join(H, "MANIFEST.sha256")
        if sha256(man) != a["--manifest-sha256"]:
            self.log(ev="stop", why="manifest_hash", got=sha256(man))
            return 30
        files = {}
        with open(man, encoding="utf-8") as f:
            for line in f:
                h, _, n = line.rstrip("\n").partition("  ")
                files[n] = h
        bad = [n for n, h in files.items() if sha256(os.path.join(H, n)) != h]
        extra = sorted({os.path.relpath(os.path.join(r, x), H).replace(os.sep, "/") for r, _, fs in os.walk(H) for x in fs}
                       - set(files) - {"MANIFEST.sha256"})
        with open(os.path.join(H, "config.json"), encoding="utf-8") as f:
            self.cfg = cfg = json.load(f)
        bsha = sha256(a["--bundle"])
        sealed = {k: sha256(os.path.join(H, v["file"])) == v["sha256"] for k, v in cfg["ids_sealed"].items()}
        self.log(ev="hashes", manifest=a["--manifest-sha256"], files=files, bad=bad, extra=extra, bundle=bsha,
                 bundle_expected=cfg["bundle_sha256"], ids_sealed=sealed)
        if bad or extra or bsha != cfg["bundle_sha256"] or not all(sealed.values()):
            self.log(ev="stop", why="hash_mismatch")
            return 30
        repos = {"B": os.path.abspath(a["--b-repo"]), "T": os.path.abspath(a["--t-repo"])}
        for k, r in repos.items():
            head = git(r, "rev-parse", "HEAD").stdout.strip()
            par = git(r, "rev-list", "--parents", "-n", "1", "HEAD").stdout.split()[1:]
            st = git(r, "status", "--porcelain", "--untracked-files=all")
            self.log(ev="checkout", key=k, repo=r, head=head, parents=par, clean=not st.stdout and st.returncode == 0,
                     origin=git(r, "remote", "get-url", "origin").stdout.strip())
            if head != cfg[k] or st.returncode or st.stdout or (k == "T" and par != [cfg["B"]]):
                self.log(ev="stop", why="checkout", key=k)
                return 31
        b = cfg["budget"]
        warn, stop_at, abs_at = t0 + b["warn"], t0 + b["stop"], t0 + b["absolute"]
        threading.Thread(target=self.heartbeat, daemon=True).start()
        run_id = os.path.basename(os.path.abspath(a["--out"]))
        rc = 0
        for key, plat in cfg["order"]:
            if self.lost.is_set():
                rc = 32
                break
            if time.time() >= stop_at:
                self.log(ev="leg_not_started", key=key, platform=plat, why="stop-at")
                rc = 33
                continue
            if time.time() >= warn:
                self.log(ev="budget_warn", elapsed=round(time.time() - t0))
            self.leg(H, key, plat, repos[key], run_id, stop_at, abs_at)
        self.done.set()
        if self.lost.is_set():
            rc = 32
        r = subprocess.run([sys.executable, "-B", os.path.join(H, "table.py"), "--harness", H, "--out", a["--out"]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.log(ev="table", rc=r.returncode, stderr=r.stderr[-2000:])
        ps = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                             "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*" + run_id + "*' } | "
                             "ForEach-Object { \"$($_.ProcessId)`t$($_.CommandLine)\" }"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
        con = [x for x in ps.stdout.splitlines() if x.strip() and not x.startswith(str(os.getpid()) + "\t")
               and "Get-CimInstance" not in x]
        self.log(ev="windows_processes_after", rc=ps.returncode, remaining=con, elapsed=round(time.time() - t0))
        self.log(ev="end", rc=rc, elapsed=round(time.time() - t0))
        self.logf.close()
        sums = []
        for root, dirs, fs in os.walk(a["--out"]):
            dirs[:] = sorted(x for x in dirs if x != "_scratch")
            for x in sorted(fs):
                p = os.path.join(root, x)
                rel = os.path.relpath(p, a["--out"]).replace(os.sep, "/")
                if rel != "SHA256SUMS":
                    sums.append(f"{sha256(p)}  {rel}\n")
        with open(os.path.join(a["--out"], "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(sorted(sums, key=lambda s: s.split("  ", 1)[1]))
        return rc

    def leg(self, H, key, plat, repo, run_id, stop_at, abs_at):
        cfg, a = self.cfg, self.a
        out = os.path.join(a["--out"], f"{key}-{plat}")
        # Don vi trong luot tu dung o stop-at (+17400); luot con 300 s de gom ket qua/chep ve truoc khi reap cat o abs-300.
        # 300 s cuoi cung danh cho bang + SHA256SUMS (phan don dep 600 s cua ngan sach bat dau tu stop-at).
        tmo = max(1, int(abs_at - 300 - time.time()))
        rep = os.path.join(a["--out"], f"{key}-{plat}.reap")
        if plat == "windows":
            cmd = [sys.executable, "-B", os.path.join(H, "runner.py"), "--harness", H, "--repo", repo, "--sha", cfg[key],
                   "--key", key, "--platform", "windows", "--out", out, "--stop-at", str(stop_at), "--abs-at", str(abs_at),
                   "--scratch", os.path.join(a["--scratch"], key), "--python", a["--win-python"],
                   "--wheels", os.path.join(H, "wheels", "win")]
            work = out
        else:
            w = cfg["wsl"]
            work = f"{w['work_root']}/{run_id}-{key}"
            cmd = ["wsl.exe", "-d", w["distro"], "-u", w["user"], "--", w["python"], "-B", wslpath(os.path.join(H, "wsl_leg.py")),
                   "--src-harness", wslpath(H), "--manifest-sha256", a["--manifest-sha256"], "--src-repo", wslpath(repo),
                   "--sha", cfg[key], "--key", key, "--work", work, "--back", wslpath(out), "--stop-at", str(stop_at),
                   "--abs-at", str(abs_at), "--python", a["--wsl-python"]]
        full = [sys.executable, "-B", os.path.join(H, "reap.py"), "--timeout", str(tmo), "--stdout", rep + ".out",
                "--stderr", rep + ".err", "--report", rep + ".json", "--"] + cmd
        self.log(ev="leg_start", key=key, platform=plat, cmd=cmd, timeout=tmo)
        p = subprocess.Popen(full, stdin=subprocess.DEVNULL)
        self.cur = (plat, p, work)
        while True:
            try:
                rc = p.wait(timeout=60)
                break
            except subprocess.TimeoutExpired:
                self.log(ev="progress", key=key, platform=plat, elapsed_leg=None)
        self.cur = None
        extra = {}
        if plat == "posix":
            self.wsl_kill(work)  # luon don: tien trinh Linux khong nam trong Job cua Windows
            prc, con = self.wsl_ps(work)
            extra = dict(wsl_ps_rc=prc, wsl_remaining=con)
        r = None
        if os.path.exists(rep + ".json"):
            with open(rep + ".json", encoding="utf-8") as f:
                r = json.load(f)
        self.log(ev="leg_end", key=key, platform=plat, reap_rc=rc, report=r, **extra)


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    need = {"--harness", "--manifest-sha256", "--b-repo", "--t-repo", "--bundle", "--out", "--scratch", "--clock-start",
            "--lock", "--session", "--token-file", "--win-python", "--wsl-python"}
    if len(argv) % 2 or set(d) != need or os.name != "nt":
        print(__doc__)
        return 2
    if os.environ.get(NHOM_ENV) != "1":
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        p = chay_trong_nhom_rieng([sys.executable, "-u", os.path.abspath(__file__), *argv])
        print(json.dumps(dict(ev="tach_nhom", pid=p.pid, t=utc())), flush=True)
        return p.wait()
    os.environ.pop(NHOM_ENV, None)
    return Ctl(d).run()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

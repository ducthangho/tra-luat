# Prototype wp1777 r2 (A3-2c): L = rang_buoc (doc trace2 theo ma luot + Popen.pid), T = PID tang OS (SO_PASSCRED) + inotify theo cua so.
import json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, datetime, copy, struct, ctypes, select
from pathlib import Path

GIT = shutil.which("git")
UTC = datetime.timezone.utc
SID_PID = re.compile(r"-P([0-9a-f]{8})$")


class Chan(Exception):
    pass


def now():
    return datetime.datetime.now(UTC)


# ---------------- L: chay lenh co Popen.pid ----------------
def chay_pid(lenh, env, hook=None):
    t0 = now()
    p = subprocess.Popen(lenh, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    out, err = p.communicate()
    t1 = now()
    r = {"pid": p.pid, "rc": p.returncode, "out": out.decode(), "err": err.decode(), "t0": t0, "t1": t1}
    if hook:
        hook(r)          # T: sau khi lenh ket thuc, truoc parser (DKC1)
    return r


def pid_sid(seg):
    m = SID_PID.search(seg)
    if not m:
        raise Chan("sid khong mang PID")
    return int(m.group(1), 16)


def tg(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)


MUT = set()   # dot bien prototype


def rang_buoc(ev, ma, r, loai):
    """Kiem buoc 2 (L). loai: 'local' | 'bare'. Tra (pid_goc, pid_up|None) hoac Chan."""
    su = [json.loads(x) for x in Path(ev).read_text(encoding="utf-8").splitlines()]
    if not su:
        raise Chan("trace rong")
    nhom = {}
    for d in su:
        sid = d.get("sid")
        if type(sid) is not str:
            raise Chan("sid hong")
        if "c3" not in MUT and not sid.startswith(ma + "/"):
            raise Chan("sid khong mang ma cua lenh")
        nhom.setdefault(sid, []).append(d)
    goc = [s for s in nhom if s.count("/") == ma.count("/") + 1] if "c3" not in MUT else [min(nhom, key=len)]
    if len(goc) != 1:
        raise Chan(f"khong dung mot tien trinh goc ({len(goc)})")
    g = goc[0]
    con = [s for s in nhom if s != g]
    pg = pid_sid(g.rpartition("/")[2])
    if "c9" not in MUT and pg != r["pid"]:
        raise Chan("PID goc khac Popen.pid")
    lo = r["t0"] - datetime.timedelta(seconds=2)
    hi = r["t1"] + datetime.timedelta(seconds=2)
    for s, ds in nhom.items():
        ev_ten = [d["event"] for d in ds]
        if ev_ten.count("start") != 1 or ev_ten.count("exit") != 1 or ev_ten[0] != "version" and ev_ten[0] != "start":
            raise Chan(f"sid {s[-12:]} khong dung mot start/exit")
        st = [d for d in ds if d["event"] == "start"][0]
        ex = [d for d in ds if d["event"] == "exit"][0]
        if "c8e" not in MUT and tg(st["time"]) > tg(ex["time"]):
            raise Chan("exit truoc start")
        if "c4" not in MUT and ex.get("code") != 0:
            raise Chan("exit.code khac 0")
        if "c5" not in MUT:
            for d in ds:
                if "time" in d and not (lo <= tg(d["time"]) <= hi):
                    raise Chan("ngoai cua so thoi gian")
    cs = [d for d in nhom[g] if d["event"] == "child_start"]
    ce = [d for d in nhom[g] if d["event"] == "child_exit"]
    if loai == "local":
        if "c6" not in MUT and (con or cs or ce):
            raise Chan("lenh local co tien trinh con")
        return pg, None
    if "c7" not in MUT and (len(cs) != 1 or len(ce) != 1 or cs[0].get("child_id") != ce[0].get("child_id")
                            or ce[0].get("code") != 0 or len(con) != 1):
        raise Chan("khong dung mot child_start/child_exit/upload-pack")
    u = con[0]
    if u.rpartition("/")[0] != g:
        raise Chan("upload-pack khong long duoi goc")
    pu = pid_sid(u.rpartition("/")[2])
    ten = [d.get("name") for d in nhom[u] if d["event"] == "cmd_name"]
    if ten != ["upload-pack"]:
        raise Chan("con khong phai upload-pack")
    if pu == pg:
        raise Chan("PID upload-pack = PID goc")
    if "c10" not in MUT and not cs[0].get("use_shell") and pu != ce[0].get("pid"):
        raise Chan("khong qua shell ma PID upload-pack khac child_exit.pid")
    return pg, pu


# ---------------- T: PID tang OS qua SO_PASSCRED ----------------
class Kernel:
    def __init__(self, d):
        self.p = os.path.join(d, "t.sock")
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.s.bind(self.p)
        self.s.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
        self.s.settimeout(0.2)
        self.buf, self.ten, self.run = [], [], True
        self.th = threading.Thread(target=self.doc, daemon=True)
        self.th.start()

    def doc(self):
        sz = socket.CMSG_SPACE(struct.calcsize("3i"))
        while self.run:
            try:
                data, anc, _f, _a = self.s.recvmsg(65536, sz)
            except socket.timeout:
                continue
            except OSError:
                break
            for lv, ty, cd in anc:
                if lv == socket.SOL_SOCKET and ty == socket.SCM_CREDENTIALS:
                    cot = data.decode("utf-8", "replace").split("|")
                    self.buf.append(struct.unpack("3i", cd[:12])[0])
                    self.ten.append((self.buf[-1], cot[3].strip() if len(cot) > 3 else "?"))

    def lay(self):
        time.sleep(0.15)
        x, self.buf = set(self.buf), []
        self.chuoi, self.ten = {}, self.ten
        for pid, ten in self.ten:
            self.chuoi.setdefault(pid, []).append(ten)
        self.ten = []
        return x

    def dong(self):
        self.run = False
        self.th.join(1)
        self.s.close()


# ---------------- T: inotify ----------------
IN_ACCESS, IN_OPEN, IN_ISDIR, IN_DONT_FOLLOW, IN_NONBLOCK = 0x1, 0x20, 0x40000000, 0x02000000, 0o4000
libc = ctypes.CDLL("libc.so.6", use_errno=True)


class Ino:
    def __init__(self, goc):
        self.fd = libc.inotify_init1(IN_NONBLOCK)
        self.wd = {}
        for ten, g in goc.items():
            for dp, dn, _fn in os.walk(g):
                w = libc.inotify_add_watch(self.fd, dp.encode(), IN_OPEN | IN_ACCESS | IN_DONT_FOLLOW)
                self.wd[w] = (ten, os.path.relpath(dp, g))

    def rut(self):
        su = []
        while True:
            try:
                b = os.read(self.fd, 65536)
            except BlockingIOError:
                break
            i = 0
            while i < len(b):
                w, m, _c, n = struct.unpack_from("iIII", b, i)
                ten = b[i + 16:i + 16 + n].rstrip(b"\0").decode()
                i += 16 + n
                k, rel = self.wd.get(w, ("?", "?"))
                su.append((k, os.path.normpath(os.path.join(rel, ten)), bool(m & IN_ISDIR)))
        return su


def ref_tep(su, kho):
    return [x for x in su if x[0] == kho and not x[2] and (x[1].startswith("refs") or x[1] == "packed-refs")]


# ---------------- Fixture ----------------
def g(*a, cwd=None):
    return subprocess.run([GIT, *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


def dung(goc, loose_P=False):
    goc = Path(goc)
    nguon = goc / "nguon"
    g("init", "-q", "-b", "master", str(nguon))
    (nguon / "a").write_text("x")
    g("-C", str(nguon), "add", "a")
    g("-C", str(nguon), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "c")
    P = goc / "P.git"
    g("clone", "-q", "--bare", str(nguon), str(P))
    if not loose_P:
        g("-C", str(P), "pack-refs", "--all")
    D = goc / "D.git"
    shutil.copytree(P, D)
    R = goc / "R"
    g("clone", "-q", str(P), str(R))
    Rp = goc / "Rp"
    shutil.copytree(R, Rp)
    return {"R": str(R / ".git"), "Rp": str(Rp / ".git"), "P": str(P), "D": str(D), "Rgoc": str(R), "goc": str(goc)}


def env_l(ma, ev, home, them=None):
    e = {"PATH": os.environ["PATH"], "HOME": home, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TRACE2_EVENT": ev,
         "GIT_TRACE2_PARENT_SID": ma, "LC_ALL": "C"}
    if them:
        e.update(them)
    return e


def lenh(fx, loai, ma, tm, nhan, hook=None, them=None, kern=None, ino=None):
    ev = os.path.join(tm, nhan + ".ev.json")
    home = os.path.join(tm, nhan + ".home")
    os.makedirs(home, exist_ok=True)
    e = env_l(ma, ev, home, them)
    if kern:
        e["GIT_TRACE2_PERF"] = "af_unix:dgram:" + kern.p
    if loai == "local":
        a = [GIT, "-C", fx["Rgoc"], "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"]
    elif loai == "canh":
        a = [GIT, "-C", fx["Rgoc"], "symbolic-ref", "--no-recurse", "refs/remotes/origin/HEAD"]
    else:
        a = [GIT, "-c", "protocol.allow=never", "-c", "protocol.file.allow=always", "-C", fx["goc"], "ls-remote",
             "--symref", Path(fx["P"]).as_uri(), "HEAD", "refs/heads/*"]
    truoc = ino.rut() if ino else []
    r = chay_pid(a, e)
    sau = ino.rut() if ino else []
    r["ino_truoc"], r["ino"] = truoc, sau
    r["kpid"] = kern.lay() if kern else None
    r["kchuoi"] = dict(kern.chuoi) if kern else None
    r["lenh"] = a
    r["ev"] = ev
    if hook:
        hook(r)
    return r


def ma_moi(luot, nhan):
    return "tl-" + luot + "-" + nhan + "-" + os.urandom(8).hex()

#!/usr/bin/env python3
"""runner.py - MOT luot do: mot SHA tren mot nen. Chi thu vien chuan.

dung: runner.py --harness H --repo R --sha X --key B|T --platform windows|posix --out D --stop-at EPOCH --abs-at EPOCH
                 --python <venv python> --wheels <thu muc banh xe>
                 [--scratch DIR]  (mac dinh D/_scratch; phai chua ton tai thu muc con w)
Thu tu: (1) checkout dung SHA va sach; (2) moi truong con tu danh sach cho phep; (3) sinh manifest ID bang ids_gen.py,
so BYTE voi ban niem phong (lech => dung, khong chay ID nao); (4) chay don vi (nhom packet_loop, tung ca CA_DAI, tung ID
launcher bang --lap-ca ID --lan 1, tung buoc kich ban ba ID) qua reap.py voi W tien trinh song song; (5) ghi ket qua tung ID.
Het `stop-at`: khong mo don vi moi, don vi dang chay bi dung ca cay. Moi don vi: log tho + bao cao reap rieng.
Ma thoat: 0 da ghi ket qua (KHONG noi gi ve xanh/do), 5 lech manifest ID, 6 checkout sai/ban, 7 loi setup."""
import concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, threading, time

WIN = os.name == "nt"
SCR = None  # thu muc tam cua ca test (ngan tren Windows de tranh MAX_PATH); KHONG niem phong
_LOCK = threading.Lock()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class Log:
    def __init__(self, path):
        self.f = open(path, "a", encoding="utf-8")

    def __call__(self, **obj):
        obj.setdefault("t", round(time.time(), 3))
        with _LOCK:
            self.f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n")
            self.f.flush()
            os.fsync(self.f.fileno())


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def build_env(cfg, out, platform, py=None, wheels=None):
    e = cfg["env"]
    home = os.path.join(SCR, "home")
    tmp = os.path.join(SCR, "tmp")
    for d in (home, tmp):
        os.makedirs(d, exist_ok=True)
    gc = os.path.join(home, "gitconfig")
    with open(gc, "w", encoding="utf-8", newline="\n") as f:
        f.write(e["gitconfig"])
    env = dict(e["common_fixed"])
    env.update(GIT_CONFIG_GLOBAL=gc, HOME=home, TMP=tmp, TEMP=tmp, TMPDIR=tmp)
    if wheels:  # r7 nhom A: pip chi cai tu banh xe da niem phong, khong mang
        env.update(PIP_NO_INDEX="1", PIP_FIND_LINKS=wheels, PIP_DISABLE_PIP_VERSION_CHECK="1")
    if platform == "windows":
        import shutil
        for k in e["windows_copy"]:
            if os.environ.get(k) is not None:
                env[k] = os.environ[k]
        roam, loc = os.path.join(home, "AppData", "Roaming"), os.path.join(home, "AppData", "Local")
        os.makedirs(roam, exist_ok=True)
        os.makedirs(loc, exist_ok=True)
        env.update(USERPROFILE=home, APPDATA=roam, LOCALAPPDATA=loc, HOMEDRIVE=os.path.splitdrive(home)[0],
                   HOMEPATH=os.path.splitdrive(home)[1])
        # r7 nhom D: python cua venv rieng (co PyYAML, jsonschema); KHONG con PYTHONUSERBASE tro user site that.
        sysroot = os.environ.get("SYSTEMROOT", r"C:\Windows")
        pyx = py or sys.executable
        path = [os.path.dirname(pyx), os.path.join(os.path.dirname(pyx), "Scripts")]
        for t in e["windows_path_tools"]:
            w = shutil.which(t)
            if w:
                path.append(os.path.dirname(w))
        path += [os.path.join(sysroot, "System32"), sysroot, os.path.join(sysroot, "System32", "Wbem")]
        env["PATH"] = os.pathsep.join(dict.fromkeys(path))
    else:
        env.update(e["posix_fixed"])
        if py:
            env["PATH"] = os.path.dirname(py) + os.pathsep + env["PATH"]
    return env


def units_for(ids, cfg, sha_key, platform):
    us = []
    groups = ids["packet_loop"]["groups"]
    ca_dai = set(ids["packet_loop"]["ca_dai"])
    for k, g in enumerate(groups):
        if ca_dai and set(g) == ca_dai and k == len(groups) - 1:
            for i in g:  # CA_DAI: moi ID mot don vi (ca dai nhat dat len dau hang doi)
                us.append(dict(kind="pl", group=k, only=i, name=f"pl-{k}-{i}", timeout=cfg["timeouts"]["pl_ca_dai"], prio=0))
        else:
            us.append(dict(kind="pl", group=k, only=None, name=f"pl-{k}", timeout=cfg["timeouts"]["pl_group"], prio=1))
    for i in ids["launcher"]:
        us.append(dict(kind="lt", id=i, name=f"lt-{i}", timeout=cfg["timeouts"]["launcher_id"], prio=2))
    for i, steps in sorted(cfg["scen_steps"].items()):
        for s in steps:
            us.append(dict(kind="sc", id=i, step=s, name="sc-" + re.sub(r"[^A-Za-z0-9_.-]", "_", s),
                           timeout=cfg["timeouts"]["scen_step"], prio=3))
    return sorted(us, key=lambda u: u["prio"])


def cmd_for(u, H, repo, out, py):
    if u["kind"] == "pl":
        c = [py, "-B", os.path.join(H, "pl_group.py"), "--repo", repo, "--ids", os.path.join(out, "ids.json"),
             "--group", str(u["group"]), "--tmp", os.path.join(SCR, "w", u["name"]), "--out", os.path.join(out, "pl", u["name"] + ".jsonl")]
        return c + (["--only", u["only"]] if u["only"] else [])
    if u["kind"] == "lt":
        return [py, "-B", os.path.join(repo, ".claude", "dev", "launcher_test.py"), "--lap-ca", u["id"], "--lan", "1"]
    return [py, "-B", os.path.join(H, "scen.py"), "--repo", repo, "--step", u["step"], "--tmp", os.path.join(SCR, "w", u["name"]),
            "--out", os.path.join(out, "sc", u["name"] + ".json")]


def run_unit(u, H, repo, out, py, env, stop_at, log):
    now = time.time()
    if now >= stop_at:
        log(ev="unit_not_started", unit=u["name"], why="stop-at")
        return dict(unit=u, report=None, started=False)
    tmo = max(1.0, min(u["timeout"], stop_at - now))
    raw = os.path.join(out, "raw")
    so, se, rp = (os.path.join(raw, u["name"] + x) for x in (".out", ".err", ".reap.json"))
    c = [py, "-B", os.path.join(H, "reap.py"), "--timeout", f"{tmo:.0f}", "--stdout", so, "--stderr", se, "--report", rp,
         "--cwd", repo, "--"] + cmd_for(u, H, repo, out, py)
    log(ev="unit_start", unit=u["name"], timeout=round(tmo), cmd=c[c.index("--") + 1:])
    p = subprocess.run(c, env=env, stdin=subprocess.DEVNULL, capture_output=True)
    rep = None
    if os.path.exists(rp):
        with open(rp, encoding="utf-8") as f:
            rep = json.load(f)
    log(ev="unit_end", unit=u["name"], reap_rc=p.returncode, report=rep,
        out_sha256=sha256(so) if os.path.exists(so) else None, err_sha256=sha256(se) if os.path.exists(se) else None)
    return dict(unit=u, report=rep, reap_rc=p.returncode, started=True)


_LAP = re.compile(r"^LAP (\S+): (\d+)/1 qua, (\d+) bo qua, (\d+) hong\s*$")


def parse_lt(name, out_text, rep):
    if rep is None or rep.get("timed_out") or rep.get("rc") is None:
        return "failed", f"harness: het gio/khong co ma thoat (reap={rep})", None
    lines = out_text.splitlines()
    lap = [m for m in map(_LAP.match, lines) if m and m.group(1) == name]
    if len(lap) != 1:
        return "failed", f"harness: khong co dung mot dong LAP (rc={rep['rc']})", None
    q, b, h = (int(lap[0].group(k)) for k in (2, 3, 4))
    if (q, b, h, rep["rc"]) == (1, 0, 0, 0):
        return "passed", None, None
    if (q, b, h, rep["rc"]) == (0, 1, 0, 0):
        bq = [x.strip()[len("BO QUA " + name + ": "):] for x in lines if x.strip().startswith("BO QUA " + name + ": ")]
        return "skipped", (bq[0] if len(bq) == 1 else "harness: khong doc duoc ly do BO QUA"), None
    if (q, b, h, rep["rc"]) == (0, 0, 1, 1):
        hg = [x.strip()[len("HONG " + name + ": "):] for x in lines if x.strip().startswith("HONG " + name + ": ")]
        return "failed", (hg[0] if hg else "HONG"), None
    return "failed", f"harness: dong LAP {q}/{b}/{h} khong khop rc={rep['rc']}", None


def collect(ids, cfg, results, out, sha_key, platform, skiplist=None):
    """Moi ID dung mot dong ket qua. ID khong co ket qua => not_run; ID dang chay khi don vi chet => failed."""
    rows = {}
    by_unit = {r["unit"]["name"]: r for r in results}
    for u in (r["unit"] for r in results):
        if u["kind"] == "pl":
            want = [u["only"]] if u["only"] else ids["packet_loop"]["groups"][u["group"]]
            seen, inflight = {}, None
            p = os.path.join(out, "pl", u["name"] + ".jsonl")
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    for line in f:
                        try:
                            o = json.loads(line)
                        except ValueError:
                            continue
                        if o.get("ev") == "start":
                            inflight = o["id"]
                        elif o.get("ev") == "result":
                            seen[o["id"]] = o
                            inflight = None
            rep = by_unit[u["name"]].get("report")
            for i in want:
                if i in seen:
                    o = seen[i]
                    rows[("pl", i)] = dict(label=o["label"], reason=o["reason"], cause=o["cause"], unit=u["name"])
                elif i == inflight:
                    rows[("pl", i)] = dict(label="failed", reason=f"harness: don vi dung giua ID (reap={rep})", cause=None, unit=u["name"])
                else:
                    rows[("pl", i)] = dict(label="not_run", reason=f"harness: ID chua duoc chay (reap={rep})", cause=None, unit=u["name"])
        elif u["kind"] == "lt":
            r = by_unit[u["name"]]
            so = os.path.join(out, "raw", u["name"] + ".out")
            if not r.get("started"):
                rows[("lt", u["id"])] = dict(label="not_run", reason="harness: qua stop-at", cause=None, unit=u["name"])
                continue
            with open(so, encoding="utf-8", errors="replace") as f:
                lab, why, cause = parse_lt(u["id"], f.read(), r.get("report"))
            rows[("lt", u["id"])] = dict(label=lab, reason=why, cause=cause, unit=u["name"])
    na = {x["id"]: x for x in cfg["na_list"] if x["sha"] == sha_key and x["platform"] == platform}
    sk = {(x["kind"], x["id"]): x for x in (skiplist or []) if x["platform"] == platform}
    for (kind, i), row in rows.items():
        row["raw_label"] = row["label"]
        if (kind, i) in sk:  # quyet dinh wp1748-r6-skip-nen-tang 1a/1b; 1c (nen kia da chay) do table.py xet
            x = sk[(kind, i)]
            if x.get("reason") is None:  # khuon: tien to + repr(<thu muc don vi> + hau to); thu muc don vi = SCR/w/<ten don vi>
                mong = x["reason_prefix"] + repr(os.path.join(SCR, "w", row["unit"]) + x["reason_suffix"])
            else:
                mong = x["reason"]
            row["skip_list_match"] = row["label"] == "skipped" and (row["reason"] or "").strip() == mong.strip() \
                and row["cause"] == x["cause"]
            row["skip_list_ref"] = f'{x["file"]}:{x["line"]}'
        if kind == "pl" and i in na:
            ok = row["label"] == "failed" and na[i]["diagnostic"] in (row["reason"] or "")
            row["na_diagnostic_ok"] = ok
            if ok:
                row["label"] = "not_applicable"
    return [dict(kind=k, id=i, **v) for (k, i), v in sorted(rows.items())]


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    need = {"--harness", "--repo", "--sha", "--key", "--platform", "--out", "--stop-at", "--abs-at", "--python", "--wheels"}
    if len(argv) % 2 or not need <= set(d) or set(d) - need - {"--scratch"} or d["--platform"] not in ("windows", "posix") or d["--key"] not in ("B", "T"):
        raise SystemExit(2)
    if (d["--platform"] == "windows") != WIN:
        raise SystemExit(2)
    H, repo, out = (os.path.abspath(d[k]) for k in ("--harness", "--repo", "--out"))
    os.makedirs(out, exist_ok=False)
    global SCR
    SCR = os.path.abspath(d.get("--scratch") or os.path.join(out, "_scratch"))
    for sub in ("raw", "pl", "sc"):
        os.makedirs(os.path.join(out, sub))
    os.makedirs(os.path.join(SCR, "w"), exist_ok=False)
    log = Log(os.path.join(out, "runner.jsonl"))
    stop_at = float(d["--stop-at"])
    with open(os.path.join(H, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    key, plat = d["--key"], d["--platform"]
    log(ev="leg_start", key=key, sha=d["--sha"], platform=plat, python=sys.version, executable=sys.executable,
        git=git(repo, "--version").stdout.strip(), pid=os.getpid())
    head, st = git(repo, "rev-parse", "HEAD").stdout.strip(), git(repo, "status", "--porcelain", "--untracked-files=all")
    if head != d["--sha"] or cfg[key] != head or st.returncode or st.stdout:
        log(ev="leg_stop", why="checkout", head=head, status=st.stdout[-2000:], status_rc=st.returncode)
        return 6
    py, wheels = os.path.abspath(d["--python"]), os.path.abspath(d["--wheels"])
    env = build_env(cfg, out, plat, py, wheels)
    try:
        pv = subprocess.run([py, "-c", "import sys,yaml,jsonschema;print(sys.version.split()[0],yaml.__version__,sys.prefix)"],
                            env=env, capture_output=True, text=True)
    except OSError as ex:  # python cua venv khong ton tai / khong chay duoc
        pv = subprocess.CompletedProcess([py], 127, "", f"{type(ex).__name__}: {ex}")
    log(ev="env", names=sorted(env), env=env, venv_probe=dict(rc=pv.returncode, out=pv.stdout.strip(), err=pv.stderr[-500:]))
    if pv.returncode:
        log(ev="leg_stop", why="venv")
        return 7
    # (3) manifest ID
    idp = os.path.join(out, "ids.json")
    r = subprocess.run([py, "-B", os.path.join(H, "reap.py"), "--timeout", str(cfg["timeouts"]["ids_gen"]), "--stdout",
                        os.path.join(out, "raw", "ids_gen.out"), "--stderr", os.path.join(out, "raw", "ids_gen.err"),
                        "--report", os.path.join(out, "raw", "ids_gen.reap.json"), "--cwd", repo, "--",
                        py, "-B", os.path.join(H, "ids_gen.py"), "--repo", repo, "--out", idp], env=env, capture_output=True)
    sealed = cfg["ids_sealed"][f"{key}/{plat}"]
    got = sha256(idp) if os.path.exists(idp) else None
    log(ev="ids", reap_rc=r.returncode, sha256=got, sealed=sealed["sha256"])
    if got is None or got != sealed["sha256"] or sha256(os.path.join(H, sealed["file"])) != sealed["sha256"]:
        log(ev="leg_stop", why="ids_mismatch")
        return 5
    with open(idp, encoding="utf-8") as f:
        ids = json.load(f)
    sks = cfg["skip_sealed"][key]
    skp = os.path.join(H, sks["file"])
    with open(skp, encoding="utf-8") as f:
        skd = json.load(f)
    log(ev="skiplist", sha256=sha256(skp), sealed=sks["sha256"], rows=len(skd["rows"]))
    if sha256(skp) != sks["sha256"] or skd["sha"] != head:
        log(ev="leg_stop", why="skiplist_mismatch")
        return 5
    if ids["sha"] != head or ids["platform"] != plat:
        log(ev="leg_stop", why="ids_identity")
        return 5
    # (4) don vi
    us = units_for(ids, cfg, key, plat)
    log(ev="units", n=len(us), workers=cfg["workers"])
    results = []
    # r7 race: don vi chua ho `wp1174_` chay MOT MINH truoc (khong don vi nao song song), roi moi mo pool.
    mot = [u for u in us if u["kind"] == "pl" and any(i.startswith("wp1174_") for i in
                                                       ([u["only"]] if u["only"] else ids["packet_loop"]["groups"][u["group"]]))]
    for u in mot:
        log(ev="unit_alone", unit=u["name"])
        results.append(run_unit(u, H, repo, out, py, env, stop_at, log))
    con = [u for u in us if u not in mot]
    with cf.ThreadPoolExecutor(max_workers=cfg["workers"]) as ex:
        futs = [ex.submit(run_unit, u, H, repo, out, py, env, stop_at, log) for u in con]
        for fu in futs:
            results.append(fu.result())
    rows = collect(ids, cfg, results, out, key, plat, skd["rows"])
    with open(os.path.join(out, "results.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(dict(sha=head, key=key, platform=plat, **row), sort_keys=True, ensure_ascii=False) + "\n")
    leftover = [r["unit"]["name"] for r in results if r.get("report") and r["report"].get("remaining_after_kill")]
    noreport = [r["unit"]["name"] for r in results if r.get("started") and not r.get("report")]
    st2 = git(repo, "status", "--porcelain", "--untracked-files=all")
    log(ev="leg_end", rows=len(rows), units_remaining_processes=leftover, units_without_report=noreport,
        checkout_clean_after=(st2.returncode == 0 and not st2.stdout), status_after=st2.stdout[-2000:])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

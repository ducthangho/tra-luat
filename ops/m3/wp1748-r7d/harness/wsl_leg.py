#!/usr/bin/env python3
"""wsl_leg.py - luot POSIX trong WSL2: chep harness + nguon da kiem vao thu muc MOI tren ext4, chay runner tu do, chep ket qua ve.

dung: wsl_leg.py --src-harness /mnt/c/... --manifest-sha256 X --src-repo /mnt/c/... --sha S --key B|T --work /root/... \
                 --back /mnt/c/... --stop-at E --abs-at E
Khong chay test nao tu /mnt/c: harness va repo duoc chep sang `--work` (phai CHUA ton tai, phai la ext4), harness duoc kiem
lai tung tep voi MANIFEST.sha256 (bam cua MANIFEST phai bang --manifest-sha256). Repo: clone --no-hardlinks tu ban Windows da
kiem, chep nguyen refs/remotes/origin/* va refs/tags/*, origin tro cung URL, checkout --detach S, kiem HEAD va cha.
Ma thoat: ma cua runner; 20 loi chuan bi (truoc khi chay ID nao)."""
import hashlib, json, os, shutil, subprocess, sys, time


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    need = {"--src-harness", "--manifest-sha256", "--src-repo", "--sha", "--key", "--work", "--back", "--stop-at", "--abs-at", "--python"}
    if len(argv) % 2 or set(d) != need:
        raise SystemExit(2)
    W = os.path.abspath(d["--work"])
    os.makedirs(W, exist_ok=False)
    rep = dict(ev="wsl_prep", work=W, t0=time.time())

    def stop(why, **k):
        rep.update(ok=False, why=why, **k)
        os.makedirs(d["--back"], exist_ok=True)
        with open(os.path.join(d["--back"], "wsl_prep.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, sort_keys=True, ensure_ascii=False)
        return 20
    fs = subprocess.run(["findmnt", "-no", "FSTYPE", "--target", W], capture_output=True, text=True).stdout.strip()
    rep["fstype"] = fs
    if fs != "ext4" or os.path.realpath(W).startswith("/mnt/"):
        return stop("not_ext4")
    H = os.path.join(W, "harness")
    shutil.copytree(d["--src-harness"], H)
    man = os.path.join(H, "MANIFEST.sha256")
    if not os.path.isfile(man) or sha256(man) != d["--manifest-sha256"]:
        return stop("manifest_hash")
    listed = set()
    with open(man, encoding="utf-8") as f:
        for line in f:
            h, _, name = line.rstrip("\n").partition("  ")
            listed.add(name)
            if sha256(os.path.join(H, name)) != h:
                return stop("harness_file_hash", file=name)
    extra = sorted({os.path.relpath(os.path.join(r, x), H).replace(os.sep, "/") for r, _, fs_ in os.walk(H) for x in fs_}
                   - listed - {"MANIFEST.sha256"})
    if extra:
        return stop("harness_extra_files", files=extra)
    R = os.path.join(W, "repo")
    src = d["--src-repo"]
    # F-02 (review harness, P3 wsl-clone-error-chaining): tung buoc kiem rc ROI moi sang buoc sau; loi OS (vd cwd khong ton tai)
    # cung dung sach voi ma 20 va wsl_prep.json, khong de ngoai le thoat ra.
    steps = [("clone", lambda: git("clone", "--no-hardlinks", "--no-checkout", "-q", src, R)),
             ("fetch", lambda: git("fetch", "-q", src, "+refs/remotes/origin/*:refs/remotes/origin/*", "+refs/tags/*:refs/tags/*", cwd=R)),
             ("remote", lambda: git("remote", "set-url", "origin", git("-C", src, "remote", "get-url", "origin").stdout.strip(), cwd=R)),
             ("checkout", lambda: git("checkout", "-q", "--detach", d["--sha"], cwd=R))]
    rep["git_rc"] = []
    for ten, f in steps:
        try:
            s = f()
        except OSError as ex:
            return stop("git", step=ten, err=f"{type(ex).__name__}: {ex}")
        rep["git_rc"].append(s.returncode)
        if s.returncode:
            return stop("git", step=ten, err=s.stderr[-500:])
    head = git("rev-parse", "HEAD", cwd=R).stdout.strip()
    parents = git("rev-list", "--parents", "-n", "1", "HEAD", cwd=R).stdout.split()[1:]
    rep.update(head=head, parents=parents, src_head=git("-C", src, "rev-parse", "HEAD").stdout.strip())
    if head != d["--sha"]:
        return stop("head")
    rep["ok"] = True
    out = os.path.join(W, "out")
    r = subprocess.run([sys.executable, "-B", os.path.join(H, "runner.py"), "--harness", H, "--repo", R, "--sha", d["--sha"],
                        "--key", d["--key"], "--platform", "posix", "--out", out, "--stop-at", d["--stop-at"],
                        "--abs-at", d["--abs-at"], "--python", d["--python"], "--wheels", os.path.join(H, "wheels", "linux")],
                       stdin=subprocess.DEVNULL)
    rep["runner_rc"] = r.returncode
    me = os.getpid()
    con = []
    for x in os.listdir("/proc"):
        if x.isdigit() and int(x) != me:
            try:
                with open(f"/proc/{x}/cmdline", "rb") as f:
                    cl = f.read().replace(b"\0", b" ").decode("utf-8", "replace")
            except OSError:
                continue
            if W in cl:
                con.append([int(x), cl[:300]])
    rep["processes_with_work_path_after"] = con
    # `_scratch` (cay tam cua ca test, co ten chua LF/0x80 ma NTFS khong giu duoc) KHONG chep ve, KHONG niem phong.
    if os.path.isdir(out):
        shutil.copytree(out, d["--back"], ignore=lambda r, n: ["_scratch"] if os.path.abspath(r) == os.path.abspath(out) else [])
    else:
        os.makedirs(d["--back"])
    with open(os.path.join(d["--back"], "wsl_prep.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, sort_keys=True, ensure_ascii=False)
    return r.returncode if not con else 21


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""wp1748 suat -5 (r36, MCR-1642-37): chuan bi duoi khoa, DUNG truoc M3. Khong chay test, khong goi AI, khong xoa gi.
Chay bang python -B. Khong import gi tu harness."""
import datetime as dt, hashlib, json, os, subprocess, sys, time

SID = "session_015GtxrYExCsKSeTKZXdryuH"
R = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
H = R + r"\harness"
KHOA = r"C:\tl-win\KHOA.txt"
B_SHA = "93a53ff220234bb0d1636807483ebdb171c763f9"
SUMS1 = "f776fa2130b1272b30766a5301ec3a11c2bbaf7fa1167202790d9f67a46e0caf"
MAN = "ad428641867e4125a38925782348177a9687afe24f718bf110aa80b554395980"
OUT = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\prep5.json"
WSL = ["wsl.exe", "-d", "Ubuntu", "-u", "root", "--"]


def utc(t=None):
    return dt.datetime.fromtimestamp(time.time() if t is None else t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(c):
    p = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout.strip(), p.stderr.strip()[-300:]


def cay_harness():
    if sha(H + r"\MANIFEST.sha256") != MAN:
        return dict(dat=False, why="bam MANIFEST lech")
    man = {}
    for line in open(H + r"\MANIFEST.sha256", encoding="utf-8"):
        h, rel = line.rstrip("\n").split("  ", 1)
        man[rel] = h
    co, thu_muc = set(), []
    for r, ds, fs in os.walk(H):
        thu_muc += [os.path.relpath(os.path.join(r, d), H).replace(os.sep, "/") for d in ds]
        for f in fs:
            co.add(os.path.relpath(os.path.join(r, f), H).replace(os.sep, "/"))
    thua = sorted(co - set(man) - {"MANIFEST.sha256"})
    thieu = sorted(set(man) - co)
    lech = sorted(x for x in man if x in co and sha(os.path.join(H, x.replace("/", os.sep))) != man[x])
    tm_thua = sorted(d for d in thu_muc if not any(x.startswith(d + "/") for x in man))
    return dict(tep=len(co), thua=thua, thieu=thieu, lech=lech, thu_muc_rong_thua=tm_thua,
                dat=not thua and not thieu and not lech and not tm_thua)


def kiem_sums(root, path, want):
    if sha(path) != want:
        return dict(dat=False, why="bam tep tong lech")
    n = bad = 0
    for line in open(path, encoding="utf-8"):
        h, rel = line.rstrip("\n").split("  ", 1)
        n += 1
        p = os.path.join(root, rel.replace("/", os.sep))
        if not os.path.isfile(p) or sha(p) != h:
            bad += 1
    return dict(dat=bad == 0 and n > 0, n=n, lech=bad)


def main():
    with open(KHOA, encoding="utf-8") as f:
        if f.read().strip():
            print("KHOA DANG BI GIU - dung"); return 2
    bd = time.time()
    with open(KHOA, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{SID}\t{utc(bd)}\t{utc(bd + 3600)}\twp1748 chuan bi suat -5 (khong chay test)\t{utc(bd)}\n")
    kq = dict(bat_dau=utc(bd))
    try:
        kq["cay_harness"] = cay_harness()
        rc, o, e = run(WSL + ["python3", "-B", "-c",
                              "import os,json;D='/root/wp1748-m3';l=sorted(os.listdir(D)) if os.path.isdir(D) else None;"
                              "print(json.dumps(dict(ls=l,run5B=os.path.lexists(D+'/run5-B'))))"])
        w = json.loads(o) if rc == 0 else None
        kq["wsl"] = dict(rc=rc, out=w, err=e,
                         dat=bool(w) and w["ls"] is not None and not w["run5B"] and not [x for x in w["ls"] if x.startswith("run")])
        kq["wsl_python"] = run(WSL + ["/root/wp1748-m3-r7e-venv/bin/python", "-c", "import sys;print(sys.version)"])
        rc, head, _ = run(["git", "-C", R + r"\B", "rev-parse", "HEAD"])
        rc2, st, _ = run(["git", "-C", R + r"\B", "status", "--porcelain"])
        kq["B"] = dict(head=head, sach=rc2 == 0 and st == "", dat=head == B_SHA and rc2 == 0 and st == "")
        kq["run5_chua_co"] = not os.path.exists(R + r"\run5") and not os.path.exists(R + r"\run5-ghep") and \
            not os.path.exists(R + r"\token5.txt") and not os.path.exists(r"C:\tl-win\clock_start_m3_5.txt")
        kq["run1_sums"] = kiem_sums(R + r"\run1", R + r"\run1\SHA256SUMS", SUMS1)
        kq["dat_tat_ca"] = all([kq["cay_harness"]["dat"], kq["wsl"]["dat"], kq["wsl_python"][0] == 0, kq["B"]["dat"],
                               kq["run5_chua_co"], kq["run1_sums"]["dat"]])
    finally:
        with open(KHOA, encoding="utf-8") as f:
            mine = f.read().startswith(SID)
        if mine:
            open(KHOA, "w").close()
        kt = time.time()
        kq["ket_thuc"] = utc(kt); kq["khoa_nha"] = mine
        json.dump(kq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with open(r"C:\tl-win\do-luong.csv", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"{utc(kt)},{SID},wp1748,93a53ff2,wp1748 suat -5 chuan bi (khong chay test B/T),0,0,0,{int(kt - bd)},M3 wp1748 r36,co,khong,"
                    f"may=DESKTOP-T9R33P2; khoa {utc(bd)}-{utc(kt)}; cay harness=MANIFEST {kq.get('cay_harness', {}).get('dat')}; dat_tat_ca={kq.get('dat_tat_ca')}; chua cap M3\n")
        print(json.dumps(kq, ensure_ascii=False, indent=1), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

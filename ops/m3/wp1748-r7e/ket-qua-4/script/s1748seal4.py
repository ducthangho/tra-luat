"""Niem phong M3 wp1748 suat -4 (r35): run4, run4-ghep, token, log, chuan bi, do lap 20, bang chung tep .pyc thua trong harness.
Nhanh ops/gh1642-wp1748-r7e-m3-4-niemphong tu 0d12fddf (niem phong suat -3). KHONG dien giai."""
import datetime as dt, hashlib, json, os, shutil, subprocess, sys

ROOT = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
G = os.path.join(ROOT, "nguon")
NHANH = "ops/gh1642-wp1748-r7e-m3-4-niemphong"
REL = "ops/m3/wp1748-r7e/ket-qua-4"
DICH = os.path.join(G, *REL.split("/"))
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")
PYC = os.path.join(ROOT, "harness", "__pycache__", "runner.cpython-312.pyc")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a, raw=False):
    p = subprocess.run(["git", "-C", G, *a], env=ENV, capture_output=True)
    if p.returncode:
        print("git", a[:3], "rc", p.returncode, p.stderr.decode("utf-8", "replace")[-300:]); sys.exit(1)
    return p.stdout if raw else p.stdout.decode("utf-8", "replace").strip()


def kiem(root):
    n, bad = 0, []
    for line in open(os.path.join(root, "SHA256SUMS"), encoding="utf-8"):
        h, _, rel = line.rstrip("\n").partition("  ")
        n += 1
        if sha(os.path.join(root, rel.replace("/", os.sep))) != h:
            bad.append(rel)
    return n, bad


ev = [json.loads(l) for l in open(os.path.join(ROOT, "run4", "chay.jsonl"), encoding="utf-8")]
end = [e for e in ev if e.get("ev") == "end"]
if not end:
    sys.exit("CHUA END")
for d in ("run4", "run4-ghep"):
    n, bad = kiem(os.path.join(ROOT, d))
    print(d, "SHA256SUMS", n, "lech", len(bad), flush=True)
    if bad:
        sys.exit("LECH")
if git("rev-parse", "HEAD") != "0d12fddf08a26d0358670f1d6a4bfa3f730ee775" or git("status", "--porcelain"):
    sys.exit("NGUON KHONG SACH/KHONG DUNG HEAD")
git("checkout", "-q", "-b", NHANH)
os.makedirs(DICH, exist_ok=False)
with open(os.path.join(DICH, ".gitattributes"), "wb") as f:
    f.write(b"# Ban ghi niem phong: giu NGUYEN byte (CRLF cua log Windows), de SHA256SUMS kiem duoc tu git.\n* -text\n")
shutil.copytree(os.path.join(ROOT, "run4"), os.path.join(DICH, "run4"))
shutil.copytree(os.path.join(ROOT, "run4-ghep"), os.path.join(DICH, "run4-ghep"))
shutil.copytree(r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-lap20", os.path.join(DICH, "lap20"))
for x in ("token4.txt", "run4-chay.out", "run4-chay.err"):
    shutil.copy(os.path.join(ROOT, x), os.path.join(DICH, x))
shutil.copy(r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\prep4.json", os.path.join(DICH, "prep4.json"))
os.makedirs(os.path.join(DICH, "script"))
for x in ("s1748lap.py", "s1748xoaB.py", "s1748prep4.py", "s1748khoa4.py", "s1748m3b4.py", "s1748seal4.py"):
    shutil.copy(os.path.join(r"C:\tl-win", x), os.path.join(DICH, "script", x))
st = os.stat(PYC)
f = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
json.dump(dict(path=PYC, size=st.st_size, sha256=sha(PYC), ctime_utc=f(st.st_ctime), mtime_utc=f(st.st_mtime),
               harness_listing=sorted(os.listdir(os.path.join(ROOT, "harness"))),
               ghi_chu="tep thua trong harness, khong co trong MANIFEST.sha256; wsl_leg tu choi (harness_extra_files)"),
          open(os.path.join(DICH, "harness-tep-thua.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
S4, SG = sha(os.path.join(ROOT, "run4", "SHA256SUMS")), sha(os.path.join(ROOT, "run4-ghep", "SHA256SUMS"))
git("add", "-A", REL)
git("-c", "user.name=claude-dispatcher", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
    "ops: niem phong M3 wp1748 suat -4 r35 (token gh1642-wp1748-r7e-m3-02) - B-posix dung o chuan bi (rc 20), log, ghep, do lap 20; chua dien giai\n\n"
    "SHA256SUMS run4 = " + S4 + "\nSHA256SUMS run4-ghep = " + SG + "\nend rc=" + str(end[-1].get("rc")) + "\n\n"
    "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_015GtxrYExCsKSeTKZXdryuH")
for d in ("run4", "run4-ghep"):
    bad2, n = [], 0
    for line in git("show", "HEAD:" + REL + "/" + d + "/SHA256SUMS").splitlines():
        h, _, rel = line.partition("  ")
        n += 1
        if hashlib.sha256(git("show", "HEAD:" + REL + "/" + d + "/" + rel, raw=True)).hexdigest() != h:
            bad2.append(rel)
    print("KIEM TU GIT", d, n, "lech", len(bad2), flush=True)
    if bad2:
        sys.exit(1)
for i in range(4):
    p = subprocess.run(["git", "-C", G, "push", "-q", "origin", "HEAD:refs/heads/" + NHANH], env=ENV, capture_output=True, text=True)
    print("push rc", p.returncode, p.stderr[-300:], flush=True)
    if p.returncode == 0:
        break
else:
    sys.exit("PUSH HONG")
print("NIEM PHONG", git("rev-parse", "HEAD"), "run4", S4, "ghep", SG, "end_rc", end[-1].get("rc"))

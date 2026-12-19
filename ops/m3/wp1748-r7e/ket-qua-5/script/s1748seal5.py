"""Niem phong M3 wp1748 suat -5 (r36): run5, run5-ghep, token, log, chuan bi, script. Nhanh ops/gh1642-wp1748-r7e-m3-5-niemphong tu
c4ca84ab (niem phong suat -4). KHONG dien giai. Chay bang python -B."""
import hashlib, json, os, shutil, subprocess, sys

ROOT = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
G = os.path.join(ROOT, "nguon")
NHANH = "ops/gh1642-wp1748-r7e-m3-5-niemphong"
REL = "ops/m3/wp1748-r7e/ket-qua-5"
DICH = os.path.join(G, *REL.split("/"))
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")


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


ev = [json.loads(l) for l in open(os.path.join(ROOT, "run5", "chay.jsonl"), encoding="utf-8")]
end = [e for e in ev if e.get("ev") == "end"]
if not end:
    sys.exit("CHUA END")
for d in ("run5", "run5-ghep"):
    n, bad = kiem(os.path.join(ROOT, d))
    print(d, "SHA256SUMS", n, "lech", len(bad), flush=True)
    if bad:
        sys.exit("LECH")
if git("rev-parse", "HEAD") != "c4ca84ab70f3c9309383bf672d59f144516fb712" or git("status", "--porcelain"):
    sys.exit("NGUON KHONG SACH/KHONG DUNG HEAD")
git("checkout", "-q", "-b", NHANH)
os.makedirs(DICH, exist_ok=False)
with open(os.path.join(DICH, ".gitattributes"), "wb") as f:
    f.write(b"# Ban ghi niem phong: giu NGUYEN byte (CRLF cua log Windows), de SHA256SUMS kiem duoc tu git.\n* -text\n")
shutil.copytree(os.path.join(ROOT, "run5"), os.path.join(DICH, "run5"))
shutil.copytree(os.path.join(ROOT, "run5-ghep"), os.path.join(DICH, "run5-ghep"))
for x in ("token5.txt", "run5-chay.out", "run5-chay.err"):
    shutil.copy(os.path.join(ROOT, x), os.path.join(DICH, x))
shutil.copy(r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\prep5.json", os.path.join(DICH, "prep5.json"))
for x in ("khoa5.out", "khoa5.err"):
    shutil.copy(os.path.join(r"C:\tl-win", x), os.path.join(DICH, x))
os.makedirs(os.path.join(DICH, "script"))
for x in ("s1748don5.py", "s1748prep5.py", "s1748khoa5.py", "s1748gen5.py", "s1748m3b5.py", "s1748seal5.py"):
    shutil.copy(os.path.join(r"C:\tl-win", x), os.path.join(DICH, "script", x))
S5, SG = sha(os.path.join(ROOT, "run5", "SHA256SUMS")), sha(os.path.join(ROOT, "run5-ghep", "SHA256SUMS"))
git("add", "-A", REL)
git("-c", "user.name=claude-dispatcher", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
    "ops: niem phong M3 wp1748 suat -5 r36 (token gh1642-wp1748-r7e-m3-03) - B-posix bu, ghep run5-ghep, table.py; chua dien giai\n\n"
    "SHA256SUMS run5 = " + S5 + "\nSHA256SUMS run5-ghep = " + SG + "\nend rc=" + str(end[-1].get("rc")) + "\n\n"
    "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_015GtxrYExCsKSeTKZXdryuH")
# kiem tu git: mot lan ls-tree + cat-file --batch (nhanh hon git show tung tep)
for d in ("run5", "run5-ghep"):
    want = {}
    for line in git("show", "HEAD:" + REL + "/" + d + "/SHA256SUMS").splitlines():
        h, _, rel = line.partition("  ")
        want[rel] = h
    tree = git("ls-tree", "-r", "HEAD", REL + "/" + d + "/").splitlines()
    oid = {l.split("\t", 1)[1][len(REL + "/" + d + "/"):]: l.split()[2] for l in tree}
    p = subprocess.Popen(["git", "-C", G, "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=ENV)
    bad2 = []
    for rel, h in want.items():
        if rel not in oid:
            bad2.append(rel); continue
        p.stdin.write((oid[rel] + "\n").encode()); p.stdin.flush()
        hdr = p.stdout.readline().split()
        data = p.stdout.read(int(hdr[2])); p.stdout.read(1)
        if hashlib.sha256(data).hexdigest() != h:
            bad2.append(rel)
    p.stdin.close(); p.wait()
    print("KIEM TU GIT", d, len(want), "lech", len(bad2), bad2[:5], flush=True)
    if bad2:
        sys.exit(1)
for i in range(4):
    p = subprocess.run(["git", "-C", G, "push", "-q", "origin", "HEAD:refs/heads/" + NHANH], env=ENV, capture_output=True, text=True)
    print("push rc", p.returncode, p.stderr[-300:], flush=True)
    if p.returncode == 0:
        break
else:
    sys.exit("PUSH HONG")
print("NIEM PHONG", git("rev-parse", "HEAD"), "run5", S5, "ghep", SG, "end_rc", end[-1].get("rc"))

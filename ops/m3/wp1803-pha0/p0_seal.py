"""Niem phong pha 0 wp1803: nhanh ops/wp1803-pha0-niemphong tu 6e1215f5 (nhanh dac ta). Khong dien giai."""
import hashlib, os, shutil, subprocess, sys
sys.dont_write_bytecode = True
P = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\p0"
G = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e\nguon"
NHANH = "ops/wp1803-pha0-niemphong"
REL = "ops/m3/wp1803-pha0"
DICH = os.path.join(G, *REL.split("/"))
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def git(*a, raw=False):
    p = subprocess.run(["git", "-C", G, *a], env=ENV, capture_output=True)
    if p.returncode:
        print("git", a[:3], p.returncode, p.stderr.decode("utf-8", "replace")[-300:]); sys.exit(1)
    return p.stdout if raw else p.stdout.decode("utf-8", "replace").strip()


if git("status", "--porcelain"):
    sys.exit("NGUON BAN")
git("fetch", "-q", "origin", "ops/spec-wp-flaky-win")
if git("rev-parse", "FETCH_HEAD") != "6e1215f5a72e90a90d5934b0667acbc533d32bdf":
    sys.exit("NHANH DAC TA DA DOI")
git("checkout", "-q", "-b", NHANH, "FETCH_HEAD")
os.makedirs(DICH, exist_ok=False)
with open(os.path.join(DICH, ".gitattributes"), "wb") as f:
    f.write(b"# Ban ghi niem phong: giu nguyen byte.\n* -text\n")
shutil.copytree(os.path.join(P, "ket-qua"), os.path.join(DICH, "ket-qua"))
for x in ("p0_do.py", "p0_chay.py", "p0_tong.py", "p0_seal.py", "chay.out", "chay.err"):
    shutil.copy(os.path.join(P, x), os.path.join(DICH, x))
tong = subprocess.run([sys.executable, "-B", os.path.join(P, "p0_tong.py")], capture_output=True, text=True, encoding="utf-8")
open(os.path.join(DICH, "tong.txt"), "w", encoding="utf-8", newline="\n").write(tong.stdout)
dong = []
for r, ds, fs in os.walk(DICH):
    ds.sort()
    for x in sorted(fs):
        rel = os.path.relpath(os.path.join(r, x), DICH).replace(os.sep, "/")
        if rel != "SHA256SUMS":
            dong.append(f"{sha(os.path.join(r, x))}  {rel}\n")
open(os.path.join(DICH, "SHA256SUMS"), "w", encoding="utf-8", newline="\n").writelines(sorted(dong, key=lambda s: s.split("  ", 1)[1]))
S = sha(os.path.join(DICH, "SHA256SUMS"))
git("add", "-A", REL)
git("-c", "user.name=claude-dispatcher", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
    "ops: niem phong pha 0 wp1803 (dac ta r2 9513ae26; master a47f405c; khong AI) - so lieu tho, chua dien giai\n\n"
    "SHA256SUMS = " + S + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
    "Claude-Session: https://claude.ai/code/session_015GtxrYExCsKSeTKZXdryuH")
bad = 0
for line in git("show", "HEAD:" + REL + "/SHA256SUMS").splitlines():
    h, _, rel = line.partition("  ")
    if hashlib.sha256(git("show", "HEAD:" + REL + "/" + rel, raw=True)).hexdigest() != h:
        bad += 1
print("KIEM TU GIT", len(dong), "lech", bad, flush=True)
if bad:
    sys.exit(1)
for i in range(4):
    p = subprocess.run(["git", "-C", G, "push", "-q", "origin", "HEAD:refs/heads/" + NHANH], env=ENV, capture_output=True, text=True)
    print("push rc", p.returncode, flush=True)
    if p.returncode == 0:
        break
else:
    sys.exit("PUSH HONG")
print("NIEM PHONG", git("rev-parse", "HEAD"), S)

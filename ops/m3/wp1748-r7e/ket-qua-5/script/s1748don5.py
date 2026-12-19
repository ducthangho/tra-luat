"""Duyet chu kho: xoa harness\\__pycache__ (chi khi dung 1 tep runner.cpython-312.pyc sha 90c4f33e...) va /root/wp1748-m3/run4-B.
Sau do kiem toan bo cay harness == MANIFEST.sha256 (+ chinh no). Khong chay test."""
import hashlib, json, os, subprocess, sys
R = r"C:\tl-win\session_015GtxrYExCsKSeTKZXdryuH\wp1748-m3-r7e"
H = R + r"\harness"
P = H + r"\__pycache__"
PYC_SHA = "90c4f33eec32702e1bf021a8fb618e3995160a15f8ae6182608cafd15ade3483"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


kq = {}
if os.path.isdir(P):
    ds = os.listdir(P)
    if ds != ["runner.cpython-312.pyc"] or sha(os.path.join(P, ds[0])) != PYC_SHA:
        print("PYCACHE KHAC DU KIEN", ds); sys.exit(2)
    os.remove(os.path.join(P, ds[0])); os.rmdir(P)
kq["pycache_con"] = os.path.exists(P)
w = subprocess.run(["wsl.exe", "-d", "Ubuntu", "-u", "root", "--", "python3", "-c",
                    "import os,shutil;D='/root/wp1748-m3/run4-B';"
                    "print('mtime',os.stat(D).st_mtime,'noi dung',sorted(os.listdir(D))) if os.path.isdir(D) and not os.path.islink(D) else print('KHONG CO/LINK');"
                    "shutil.rmtree(D) if os.path.isdir(D) and not os.path.islink(D) else None;"
                    "print('con',os.path.exists(D),sorted(os.listdir('/root/wp1748-m3')))"], capture_output=True, text=True)
kq["wsl"] = [w.returncode, w.stdout.strip(), w.stderr.strip()[-300:]]
man = {}
for line in open(H + r"\MANIFEST.sha256", encoding="utf-8"):
    h, rel = line.rstrip("\n").split("  ", 1)
    man[rel] = h
co = set()
for r, ds, fs in os.walk(H):
    for f in fs:
        co.add(os.path.relpath(os.path.join(r, f), H).replace(os.sep, "/"))
thua = sorted(co - set(man) - {"MANIFEST.sha256"})
thieu = sorted(set(man) - co)
lech = sorted(x for x in man if x in co and sha(os.path.join(H, x.replace("/", os.sep))) != man[x])
kq.update(manifest_sha256=sha(H + r"\MANIFEST.sha256"), tep=len(co), thua=thua, thieu=thieu, lech=lech,
          cay_dung_manifest=not thua and not thieu and not lech)
print(json.dumps(kq, ensure_ascii=False, indent=1))

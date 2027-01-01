import hashlib, pathlib, os, subprocess, sys
from pathlib import Path
def sha(s):return hashlib.sha256(s).hexdigest()
def git(*a):return subprocess.check_output(["git","--no-optional-locks",*a])
for args in (["rev-parse","HEAD","HEAD^{tree}"],["status","--porcelain=v1","--ignored=matching","--untracked-files=all"],["diff","--binary"],["diff","--cached","--binary"],["ls-files","--others","--exclude-standard"],["ls-files","--others","--ignored","--exclude-standard"]):
    out=git(*args)
    print(*args, "rc=0",len(out),out[:200],sha(out))
paths = []
for folder,dirs,files in os.walk("."):
    for f in files:
        p=Path(folder)/f
        paths.append(f"{p.lstat().st_mode:o} {sha(os.readlink(p).encode() if p.is_symlink() else p.read_bytes())} {p}\n")
data="".join(sorted(paths)).encode()
Path(sys.argv[1]).write_bytes(data)
print(len(paths),sha(data))

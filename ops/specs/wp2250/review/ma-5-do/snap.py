from pathlib import Path
from hashlib import sha256
import sys, os, subprocess as sp
def sha(b): return sha256(b).hexdigest()
data=[]
for root in [Path.cwd(),Path.cwd().parent/'sp2232']:
    print(root)
    for a in ['rev-parse HEAD HEAD^{tree}','status --porcelain=v1 --ignored=matching --untracked-files=all','diff --binary','diff --cached --binary','ls-files --others --exclude-standard','ls-files --others --ignored --exclude-standard']:
        r=sp.run(['git','--no-optional-locks',*a.split()],cwd=root,capture_output=True)
        print(a,'rc',r.returncode,len(r.stdout),sha(r.stdout),r.stdout[:140])
        r.check_returncode()
        data.append(f'{root} {a} {sha(r.stdout)}')
    ds=[]
    for directory,dirs,files in os.walk(root):
        for name in files:
            path=Path(directory)/name
            raw=os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
            ds.append(f'{path.lstat().st_mode:o} {sha(raw)} {path}')
    print('files',len(ds),sha(('\n'.join(sorted(ds))+'\n').encode()))
    data.extend(ds)
out=Path(sys.argv[1])
out.write_text('\n'.join(sorted(data))+'\n')
print('combined',len(data),sha(out.read_bytes()))

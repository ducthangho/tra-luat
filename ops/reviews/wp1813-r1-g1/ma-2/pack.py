from pathlib import Path
import hashlib, zipfile,base64,sys
root=Path(__file__).resolve().parent
label=sys.argv[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[p for d in ['out','reviewruns'] for p in (root/d).rglob('*') if p.is_file() and not p.name.startswith(chr(115)+chr(110)+chr(97)+chr(112))]
files.extend(p for p in root.iterdir() if p.is_file() and p.suffix in ['.log','.err','.rc','.py','.txt'] and p.name not in ['SHA256SUMS'])
with zipfile.ZipFile(root/(label+'.zip'),'w',8) as z:
 for p in sorted(files):z.write(p,p.relative_to(root))
 z.writestr('SHA256SUMS',''.join(sha(p)+'  '+p.relative_to(root).as_posix()+'\n' for p in sorted(files)))
f=root/(label+'.zip')
b=base64.b64encode(f.read_bytes()).decode()
for i in range(0,len(b),24000):
 (root/(label+str(i//24000)+'.b64')).write_bytes(b[i:i+24000].encode())
print(label,len(files),sha(f),len(b),(len(b)+23999)//24000)

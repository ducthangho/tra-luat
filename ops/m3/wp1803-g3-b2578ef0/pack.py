import base64,hashlib,zipfile,json,io,os,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).parent)
assert subprocess.call([sys.executable,'-B','-X','utf8','summary.py'],stdout=subprocess.DEVNULL)==0
events=[json.loads(l) for l in Path('out/run.jsonl').read_text(encoding='utf8').splitlines()]
assert events[-1]['lock']=='' and any(e.get('done') for e in events)
names=['prep.py','measure.py','summary.py','pack.py','diag.py','setup3.py','finalsetup.py','setup3.log','setup3.err','prepare_final.py','prepare_final.log','prepare_final.err','measure.log','measure.err','summary.json','ids.json']
names+=sorted(p.as_posix() for p in Path('out').iterdir() if p.is_file() and p.suffix in ('.csv','.jsonl','.journal','.log'))
assert len([e for e in events if 'end' in e])==132
buf=io.BytesIO()
hashes={}
def h(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for n in names:
        data=Path(n).read_bytes()
        z.writestr(n,data)
        hashes[n]=h(data)
    manifest=''.join(hashes[n]+'  '+n+'\n' for n in sorted(names)).encode()
    z.writestr('SHA256SUMS',manifest)
data=buf.getvalue()
s=base64.b64encode(data).decode()
for i in range(0,len(s),18000):
    Path('part%d.txt'%(i//18000)).write_bytes(s[i:i+18000].encode())
print(len(hashes),len(data),h(data),h(manifest),(len(s)+17999)//18000)


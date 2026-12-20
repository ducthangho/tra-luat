from pathlib import Path
import os,json,hashlib,base64,zipfile,io,collections
os.chdir(Path(__file__).parent)
def sha(b):return hashlib.sha256(b).hexdigest()
o=Path('out')
events=[json.loads(x) for x in (o/'run.jsonl').read_bytes().splitlines()]
assert events[-1]['lock']=='' and events[-2]['done']
rows=[x for x in events if 'mode' in x]
assert len(rows)==9
for x in rows:
    assert sha((o/(x['id']+'.run.json')).read_bytes())==x['run_sha256']
print(collections.Counter((x['mode'],x['rc'],x['reason']) for x in rows))
files=[Path('timing.py'),Path('package.py'),Path('timing.log'),Path('timing.err'),*sorted(o.iterdir())]
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    m=''
    for p in files:
        b=p.read_bytes()
        m+=sha(b)+'  '+p.as_posix()+'\n'
        z.writestr(p.as_posix(),b)
    z.writestr('SHA256SUMS',m.encode())
data=buf.getvalue()
s=base64.b64encode(data).decode()
for i in range(0,len(s),18000):Path('part%d.txt'%(i//18000)).write_bytes(s[i:i+18000].encode())
print(len(files),len(data),sha(data),sha(m.encode()),(len(s)+17999)//18000)

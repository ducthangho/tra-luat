from pathlib import Path
import os,json,hashlib,base64,zipfile,io,collections
os.chdir(Path(__file__).parent)
def sha(b):return hashlib.sha256(b).hexdigest()
o=Path('out')
events=[json.loads(x) for x in (o/'run.jsonl').read_bytes().splitlines()]
assert events[-1]['lock']=='' and events[-2]['done']
rows=[x for x in events if 'n' in x]
assert len(rows) in [20,40] and len(rows)==len(list(o.glob('*.run.json')))
assert len(set(x['n'] for x in rows))==len(rows)
for x in rows:
    n=x['n']
    for suffix,key in [('.log','stdout_sha256'),('.journal','journal_sha256'),('.run.json','run_sha256')]:
        assert sha((o/(n+suffix)).read_bytes())==x[key]
    d=json.loads((o/(n+'.run.json')).read_bytes())
    assert d['ma_thoat']==x['code'] and d['ly_do_dung']==x['reason']
print(collections.Counter((x['rc'],x['code'],x['reason']) for x in rows))
print([x['n'] for x in rows if x['rc']])
files=[Path('trace.py'),Path('packtrace.py'),Path('trace.log'),Path('trace.err'),*sorted(o.iterdir())]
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

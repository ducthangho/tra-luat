from pathlib import Path
import os,json,hashlib,base64,zipfile,io,collections
os.chdir(Path(__file__).parent)
def sha(b):return hashlib.sha256(b).hexdigest()
o=Path('out')
events=[json.loads(x) for x in Path('interrupted/out/run.jsonl').read_bytes().splitlines() if json.loads(x).get('seq',0)<=10 and json.loads(x).get('begin') not in ('A-06','B-06')]+[json.loads(x) for x in (o/'run.jsonl').read_bytes().splitlines()]
assert events[-1]['lock']=='' and events[-2]['done']
rows=[x for x in events if 'n' in x]
assert len(rows) ==80 and len(rows)==len(list(o.glob('*.run.json')))
assert len(set(x['n'] for x in rows))==len(rows)
for x in rows:
    n=x['n']
    for suffix,key in [('.log','stdout_sha256'),('.journal','journal_sha256'),('.run.json','run_sha256')]:
        assert sha((o/(n+suffix)).read_bytes())==x[key]
    d=json.loads((o/(n+'.run.json')).read_bytes())
    assert d['ma_thoat']==x['code'] and d['ly_do_dung']==x['reason']
assert len({x['id'] for x in rows})==80
assert [x['n'] for x in rows]==[f'{g}-{i:02}' for i in range(1,41) for g in ('AB' if i%2 else 'BA')]
print(collections.Counter((x['group'],x['rc'],x['code'],x['reason']) for x in rows))
print([x['n'] for x in rows if x['rc']])
files=[Path('ab.py'),Path('packab.py'),Path('ab.log'),Path('ab.err'),*sorted(p for p in Path('startup').rglob('*') if p.is_file()),*sorted(p for p in Path('interrupted').rglob('*') if p.is_file() and (p.parent.name=='interrupted' or '06.' in p.name or p.suffix in ('.csv','.jsonl'))),*sorted(o.iterdir())]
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

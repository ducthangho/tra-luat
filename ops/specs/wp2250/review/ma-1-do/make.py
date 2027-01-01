import datetime,json,re,subprocess,hashlib
from pathlib import Path
d=Path(__file__).parent
s=(d/'bao-cao.md').read_text()
spec=re.findall(r'^### (F\d+) · (P[0-3]) · `([-a-z0-9]+)`',s,re.M)
assert len(spec)==10
sha=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
assert sha=='30415a143f5019046e2c168bfd986b1952284e87'
run=json.loads(Path('../runs-rv/774c0181/run.json').read_text())
assert sha==run['head']
findings=[dict(id=i,class_slug=c,muc=m) for i,m,c in spec]
groups=[dict(class_slug=c,finding_ids=[i for i,m,k in spec if k==c],trang_thai='mo',muc_cao_nhat_con_mo=min(m for i,m,k in spec if k==c)) for c in dict.fromkeys(k for i,m,k in spec)]
v=dict(schema='verdict_lop.v1',packet_id='wp2250',loai='ma',luot=1,doi_tuong=sha,luc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), reviewer={'provider':run['provider'],'model_family':'openai'},nguon=run['run_id'],ket_luan='changes_requested',findings=findings,bang_lop=groups,doi_chieu=[])
p=d/'ma-1.json'
p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
print(groups,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest())
results={f.parent.name:json.loads(f.read_text()) for f in (d/'probes').glob('*/result.json')}
print('31/31',sorted(n for n,z in results.items() if len(z)==31 and not any(z.values())))
print('counts',len(results),sum(len(z)==31 and not any(z.values()) for z in results.values()))

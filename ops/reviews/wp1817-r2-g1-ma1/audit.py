import json,hashlib,re
from pathlib import Path
p=Path('reviewruns/2a9cfd8e')
d=json.loads((p/'run.json').read_bytes())
v=(p/'stdout.log').read_bytes()
assert d['snapshot_ket_qua']=='sach' and d['ma_thoat']==0 and d['head']=='b310f7c452816b72ee08f36454f4f0dc2da3ccd6'
assert hashlib.sha256(v).hexdigest()==d['stdout_sha256'] and v.strip().endswith(b'KET_LUAN: blocked')
text=v.decode()
findings=[dict(id=i,class_slug=c,muc=m) for i,m,c in re.findall(r'^### `(F-\d+)` · `(P\d)` · `([\w-]+)`',text,re.M)]
assert len(findings)==4,findings
a=dict(schema='verdict_lop.v1',packet_id='wp1817',loai='ma',luot=1,doi_tuong=d['head'],luc=d['ket_thuc_utc'][:19]+'Z',reviewer=dict(provider='google_antigravity',model_family='gemini'),nguon='ops/reviews/wp1817-r2-g1-ma1/reviewruns/2a9cfd8e/stdout.log',ket_luan='blocked',findings=findings,bang_lop=[],doi_chieu=[])
for x in findings:
 a['bang_lop'].append(dict(class_slug=x['class_slug'],finding_ids=[x['id']],trang_thai='mo',muc_cao_nhat_con_mo=x['muc']))
Path('ma-1.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
names=re.findall(r'^\d+\. `([a-z0-9A-Z_]+)`',text.split('**Danh sách đích danh 14')[1].split('- Kèm')[0],re.M)
assert len(names)==14
b,t=[json.load(open(k+'-returns.json'))['cases'] for k in ('base','T')]
assert set(b).issubset(t) and all([{k:v for k,v in r.items() if k!='line'} for r in rows]==[{k:v for k,v in r.items() if k!='line'} for r in t[name]] for name,rows in b.items())
with open('blocked-cases.md','w') as f:
 print('# Đối chiếu F-01 trên B và T\n\n| ID | Dòng B | Dòng T | Điều kiện | Lý do cũ |\n|---|---:|---:|---|---|',file=f)
 for name in names:
  x=next(r for r in b[name] if 'if LA_WINDOWS' in r['when'])
  y=next(r for r in t[name] if 'if LA_WINDOWS' in r['when'])
  print(f"| `{name}` | {x['line']} | {y['line']} | LA_WINDOWS | {x['expr']} |",file=f)
print(len(names),len(b),len(t),len(findings))

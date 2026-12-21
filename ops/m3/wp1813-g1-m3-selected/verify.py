import json,re,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cases(p):
 a=re.findall(r'^<<< ra +\d+ (\w+) -> (.*)$',p.read_text(),re.M)
 assert len(dict(a))==len(a)
 return dict(a)
d=Path('.')
j=[json.loads(l) for l in (d/'run.jsonl').read_bytes().splitlines()]
r=[json.loads(l) for l in (d/'resources.jsonl').read_bytes().splitlines()]
old=Path('../wp1813-g1-d3b1779/retry')
b,t=[cases(old/('full-'+i+'.journal')) for i in 'BT']
assert len(b)==482 and len(t)==487 and not (b.keys()-t.keys())
a=next(x for x in j if 'selected' in x)
assert sha(old/'full-T.journal')==a['prior']
assert a['sha']=='d3b17797fe53044ea2363dec975d209c6c8a64bf'
assert len([x for x in j if x.get('key')=='T' and x['clean'] and x['identity'][0]==a['sha']])==2
need={n for n in t if t[n].startswith(('HONG:','LOI:')) or (t[n].startswith('BO QUA') and b.get(n)=='qua')}
assert need==set(a['selected']) and len(need)==3
assert j[-1]['lock']=='' and j[-2]['done'] and (d/'selected.rc').read_text(encoding='utf16').strip()=='0'
seen=set()
for x in j:
 if 'end' not in x:continue
 name=x['end']
 for ext,key in [('log','log'),('err','stderr'),('journal','journal')]:
  assert sha(d/(name+'.'+ext))==x[key+'_sha256']
 (n,val),=cases(d/(name+'.journal')).items()
 assert n in need and n not in seen and x['complete'] and x['total']==1
 seen.add(n)
 print(n,b[n],t[n].split(':')[0],val,x['rc'],x['seconds'])
assert seen==need
print('Resource samples',len(r),'minimum available MiB:',{k:round(min(v[k] for v in r)/1048576,1) for k in ['ram_free','commit_free','c_free','f_free']})

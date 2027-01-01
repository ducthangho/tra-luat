from pathlib import Path
import json,re,hashlib,subprocess as sp
from collections import Counter
D=Path(__file__).resolve().parent
def norm(n):
    d=(D/n).read_bytes()
    d=re.sub(rb'^index [0-9a-f]+\.\.[0-9a-f]+ ',b'index ',d,flags=re.M)
    return re.sub(rb'^@@ -[0-9]+(,[0-9]+)? \+[0-9]+(,[0-9]+)? @@',rb'@@ -\1 +\2 @@',d,flags=re.M)
for x,y in [('m4.patch','m5.patch'),('drift.patch','combined.patch')]:
    assert norm(x)==norm(y)
    print('same including whitespace apart from index OIDs and hunk offsets',x,y,hashlib.sha256(norm(x)).hexdigest())
ledger=json.loads((D/'controls.json').read_text())
f=(D/'focus.log').read_text()
assert (D/'focus.rc').read_text().strip()=='0' and 'nền: 47/47 đạt · BỎ QUA: 0' in f
assert 'TỔNG: ĐẠT' in f and f.endswith('TT_MANH: rc=0 ca=47 dot_bien=105 luot=105\n')
assert 'KE_DOI_CHUNG_VANG' not in f and not re.search('^  (ĐỎ|BỎ QUA)  ',f,re.M)
def read(f):
    cases=re.findall(r'^KE_CA (\S+)$',f,re.M)
    targets=re.findall(r'^KE_DOT_BIEN (\S+) -> (\S+)$',f,re.M)
    controls=re.findall(r'^KE_DOI_CHUNG (\S+) -> (\S+)$',f,re.M)
    return cases,targets,controls
cases,targets,controls=read(f)
results=re.findall(r'^  ok  (\S+) → giết (\d+) ca đích · (\d+) đối chứng khác họ còn sống$',f,re.M)
assert len(set(cases))==len(cases)==47
assert len(ledger)==len(targets)==len(controls)==len(results)==105
assert set(ledger)=={k for k,_ in targets}=={k for k,_ in controls}=={k for k,_,_ in results}
for k,v in targets:
    assert v.split(',')==sorted(ledger[k]['targets']) and set(v.split(','))<=set(cases)
for k,v in controls:
    assert v.split(',')==sorted(ledger[k]['standard'])
for k,i,j in results:
    assert int(i)==len(ledger[k]['targets']) and int(j)==len(ledger[k]['standard']+ledger[k]['extra'])
for x,y in zip(read(Path('/tmp/wp2250-m4/focus.log').read_text()),(cases,targets,controls)):
    assert set(x)<set(y) and all((z[0] if isinstance(z,tuple) else z).startswith(('wp2192_','m2192_')) for z in set(y)-set(x))
print('focus OK',len(cases),len(results),'targets',sum(int(i) for _,i,_ in results),'controls',sum(int(j) for _,_,j in results))
for k in ('k2g2156_','k2g2210_','m2192_'):
    t=[(int(i),int(j)) for key,i,j in results if key.startswith(k)]
    print(k,len(t),sum(i for i,j in t),sum(j for i,j in t))
trace=(D/'trace.log').read_text()
assert 'TRACE COMPLETE 0 0 False 10 10' in trace and len(re.findall('^OMIT .* rejected$',trace,re.M))==8
assert 'N2 base AssertionError' in trace and 'N2 head green' in trace
assert 'REGISTRY OK' in (D/'registry.log').read_text()
assert 'CLI PASS' in (D/'interact.log').read_text() and 'FIXTURE OK 22' in (D/'fixture.log').read_text()
assert 'PREFLIGHT OK' in (D/'preflight.log').read_text()
assert 'added: Counter() removed: Counter()' in (D/'ruff-delta.log').read_text()
assert 'RUFF_CONTRACT 3 []' in (D/'contract.log').read_text()
for n in range(1,5):
    raw=Path(f'/tmp/wp2250-m{n}/ma-{n}.json').read_bytes()
    assert raw==sp.check_output(['git','-C','../sp2232','cat-file','blob',f'44302cdc3f86ad7d286f0924f3d05ab08b492c6d:ops/specs/wp2250/review/verdict_lop/ma-{n}.json'])
    v=json.loads(raw)
    print('history',n,v['doi_tuong'],hashlib.sha256(raw).hexdigest(),v['ket_luan'],Counter(f['muc'] for f in v['findings']))
    active={z['class_slug'] for z in v['bang_lop'] if z['trang_thai']=='mo'}
    if n>1:print('closed',len(prev-active),'of',len(prev))
    prev=active
print('CHECKS OK')

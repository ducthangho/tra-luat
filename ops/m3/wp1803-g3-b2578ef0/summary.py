import json,re,hashlib,sys,ast,collections
from pathlib import Path
root=Path(__file__).resolve().parent
o=root/'out'
data=[json.loads(l) for l in (o/'run.jsonl').read_text(encoding='utf8').splitlines()]
items={v['end']:v for v in data if 'end' in v}
assert len(items)==sum('end' in v for v in data)
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return p.read_text(encoding='utf8',errors='replace')
for n,x in items.items():
    assert h(o/(n+'.log'))==x['log_sha256'],n
    assert h(o/(n+'.journal'))==x['journal_sha256'],n
summary={}
for mode in 'HF':
    for case in ['r1252','t62','r927']:
        group=mode+'-'+case
        rows=[x for n,x in items.items() if n.startswith(group+'-')]
        summary[group]=dict(count=len(rows),passed=sum(x['passed'] for x in rows),skipped=sum(x['skipped'] for x in rows),exact=sum(x['skip_exact'] for x in rows),failed=[x['end'] for x in rows if x['rc'] or not x['complete']],seconds=round(sum(x['seconds'] for x in rows),2))
for n,x in items.items():
    if n.startswith(('H-','F-','full-')):continue
    s=read(o/(n+'.log'))
    summary[n]=dict(rc=x['rc'],signal=x['signature'],failed=x['failed'],details=[l[:190] for l in s.splitlines() if l.startswith('  HONG ')],spawn='spawn=DO' in s)
by={}
for k in 'BT':
    name='full-'+k
    if name not in items:continue
    x=items[name]
    text=read(o/(name+'.log'))
    reasons=dict(re.findall(r'^  BO QUA (\w+): (.*)$',text,re.M))
    rows=re.findall(r'^<<< ra +(\d+) (\w+) -> (.*)$',read(o/(name+'.journal')),re.M)
    by[k]={c:dict(index=int(i),result='passed' if v=='qua' else 'skipped' if v.startswith('BO QUA:') else 'failed',note=reasons.get(c,v)) for i,c,v in rows}
    totals=dict(collections.Counter(d['result'] for d in by[k].values()))
    assert len(by[k])==len(rows)==x['total'] and x['complete']
    assert all(totals.get(a,0)==b for a,b in [('skipped',x['skipped']),('passed',x['passed']),('failed',len(x['failed']))])
    assert f"{x['passed']}/{x['total']-x['skipped']} ca DA CHAY QUA (tong {x['total']}, bo qua {x['skipped']}, hong {len(x['failed'])})" in text
    summary[k]=dict(total=x['total'],counts=totals,red=x['failed'],seconds=x['seconds'],rc=x['rc'])
if len(by)==2:
    b,t=by.values()
    summary['only_T']=sorted(t.keys()-b.keys())
    summary['only_B']=sorted(b.keys()-t.keys())
    summary['red_T_minus_B']=sorted(set(summary['T']['red'])-set(summary['B']['red']))
    summary['changed']={c:[b[c]['result'],t[c]['result']] for c in b if c in t and b[c]['result']!=t[c]['result']}
    times=[]
    periods=[]
    for d in data:
        if 'lock' in d:
            times.append(__import__('datetime').datetime.fromisoformat(d['utc']))
            if not d['lock']:periods.append(times);times=[]
    summary['heartbeat_max_s']=max([0]+[(q-p).total_seconds() for series in periods for p,q in zip(series,series[1:])])
    (root/'ids.json').write_bytes(json.dumps(by,ensure_ascii=False,indent=1).encode())
s=json.dumps(summary,ensure_ascii=False,indent=1)
print(s)
if data[-1].get('lock')=='' and len(by)==2:(root/'summary.json').write_bytes(s.encode())


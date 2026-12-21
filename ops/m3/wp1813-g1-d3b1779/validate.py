import json,hashlib,re,ast,sys,subprocess
from pathlib import Path
from collections import Counter
D=Path(sys.argv[1])
win=(D/'out').is_dir()
O=D/'out' if win else D
B='deda408bd3a2056063ca2eacb62d7a9d11852971'
T='d3b17797fe53044ea2363dec975d209c6c8a64bf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readj(p):
 s=p.read_text(encoding='utf8')
 rows=re.findall(r'^<<< ra +\d+ (\w+) -> (.*)$',s,re.M)
 assert len(rows)==len(dict(rows))==int(re.search(r'tong so ca=(\d+)',s)[1]) and s.endswith('# XONG TRON VEN\n'),p
 return {k:v.split(':')[0] for k,v in rows}
if win:
 a=[json.loads(l) for l in (O/'run.jsonl').read_bytes().splitlines()]
 ends={x['end']:x for x in a if 'end' in x}
 begin={x['begin']:x for x in a if 'begin' in x}
 assert len(ends)==sum('end' in x for x in a)==len(begin) and list(ends)[-2:]==['full-B','full-T']
 assert a[-1]['lock']=='' and a[-2]['done']
 for n,x in ends.items():
  assert (x['complete'] or n=='full-T') and sha(O/(n+'.log'))==x['log_sha256'] and sha(O/(n+'.err'))==x['stderr_sha256'] and sha(O/(n+'.journal'))==x['journal_sha256'],n
  for f,h in x['runs'].items():assert sha(O/f)==h
  if n.startswith(('H-','F-')):
   assert len(x['runs'])==1 and x['rc']==0 and x['total']==1 and not x['failed'],n
   assert (x['skipped']==1 and x['skip_exact']) if 'r927' in n else x['passed']==1,n
   j=json.loads((O/next(iter(x['runs']))).read_bytes())
   if 't62' in n:assert j['ma_thoat']==124 and j['job_windows'] and j['giet_tron_ven'],n
   if 'r927' in n:assert j['effort_phuc_vu']==['xhigh'] and j['effort_phuc_vu_trang_thai']=='DO_DUOC',n
  elif n.startswith('control-'):assert x['rc']==0 and x['passed']==1,n
  elif not n.startswith('full-'):
   case=begin[n]['cmd'][begin[n]['cmd'].index('--lap-ca')+1]
   assert x['signature'] and x['failed']==[case] and x['rc']==1,n
   if 'go_cfg' in n:assert 'spawn=DO' in (O/(n+'.log')).read_text(encoding='utf8'),n
 for mode in 'HF':
  for ca in ['r1252','t62','r927']:
   assert all(f'{mode}-{ca}-{i:02}' in ends for i in range(1,21))
 print('A1: 120/120; A2-A3, A6-A7:',len(ends)-126,'mutations; controls: 4')
 assert not ends['full-T']['complete'] and ends['full-T']['passed']+ends['full-T']['skipped']+len(ends['full-T']['failed'])==259
 print('M3 attempt 1 INCOMPLETE',[(n,x['rc'],x['seconds']) for n,x in ends.items() if n.startswith('full-')])
 if not (D/'retry').is_dir():sys.exit(2)
 O=D/'retry'
 a=[json.loads(l) for l in (O/'run.jsonl').read_bytes().splitlines()]
 assert a[-1]['lock']=='' and a[-2]['done']
 assert [x['begin'] for x in a if 'begin' in x]==['full-B','full-T']
 for x in (x for x in a if 'end' in x):
  n=x['end']
  assert x['complete'] and sha(O/(n+'.log'))==x['log_sha256'] and sha(O/(n+'.err'))==x['stderr_sha256'] and sha(O/(n+'.journal'))==x['journal_sha256']
  print('M3 retry',n,x['rc'],x['seconds'])
sets=[]
for key,oid in [('B',B),('T',T)]:
 if not win:assert (D/(key+'.head')).read_text().strip()==oid
 j=readj(O/(('full-' if win else '')+key+'.journal'))
 source=subprocess.check_output(['git','-C','/workspace/wp1813-m2','show',oid+':.claude/dev/launcher_test.py'])
 fns={f.name:f for f in ast.parse(source).body if isinstance(f,ast.FunctionDef)}
 ids={n for n,f in fns.items() if any(isinstance(x,ast.Name) and x.id=='ca' for x in f.decorator_list)}
 assert ids==set(j), (len(ids),len(j),ids^set(j))
 used={'_bin_python_gia'}
 while True:
  prev=len(used)
  used.update(n for n,f in fns.items() if n not in used and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id in used for x in ast.walk(f)))
  if len(used)==prev:break
 bad={n for n,v in j.items() if v not in ('qua','BO QUA')}
 print(key,len(j),dict(Counter(j.values())),'red',sorted(bad))
 print(key,'skip',sorted(n for n,v in j.items() if v=='BO QUA'))
 print(key,'_bin_python_gia',dict(Counter(v for n,v in j.items() if n in used)))
 (D/(key+'-ids.json')).write_text(json.dumps({n:dict(result=v,bin_python_gia=n in used) for n,v in j.items()},indent=1))
 sets.append((bad,ids))
print('new red',sorted(sets[1][0]-sets[0][0]),'missing ID',sorted(sets[0][1]-sets[1][1]))

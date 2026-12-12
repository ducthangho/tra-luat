import pathlib,json,time,subprocess,os,hashlib
root=pathlib.Path.cwd(); ra=root.parent/'ra'; start=time.monotonic()
while True:
 rows=[json.loads(s) for s in (ra/'nghiem-thu.jsonl').read_text().splitlines() if s.strip()]
 done=[r for r in rows if r['step']=='7-luat9' and r.get('run')=='9aba7bbc']
 if done:
  assert done[-1]['rc']==0,done[-1]
  break
 assert time.monotonic()-start<14400,'scan receipt timeout'
 time.sleep(20)
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(root/'ops'))
for label,cmd in [('proof-types',['python3','-B',str(ra/'do-kieu-r2.py')]),('proof-sentinel',['python3','-B',str(ra/'do-sentinel-r2.py')]),('proof-Q',['python3','-B',str(ra/'do-phan-chung.py')]),('bo-sung',['python3','-B',str(ra/'chay-bo-sung.py')])]:
 print('BAT_DAU',label,flush=True); t=time.monotonic()
 with (ra/(label+'-run3.log')).open('w') as f: p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 row=dict(step=label,command=cmd,rc=p.returncode,seconds=time.monotonic()-t,log=str(ra/(label+'-run3.log')),test_sha256=hashlib.sha256((root/'ops/gate_output_doi_chieu_test.py').read_bytes()).hexdigest())
 with (ra/'tail-run3.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
 assert p.returncode==0,row
print('HOAN_TAT_BO_SUNG_RUN3',flush=True)

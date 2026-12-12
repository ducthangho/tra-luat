import subprocess, pathlib, hashlib, json, os, time, sys
root=pathlib.Path.cwd(); ra=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'
frozen=hashlib.sha256(target.read_bytes()).hexdigest()
env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH=str(root/'ops'), RUFF_CACHE_DIR=str(ra/'ruff-cache'))
steps=[
 ('1-test-A',['python3','-B','ops/gate_output_doi_chieu_test.py']),
 ('2-test-B',['python3','-B','ops/land_evidence_nguon_test.py']),
 ('3-nguon',['python3','-B','ops/land_evidence_nguon.py','--root','.']),
 ('4-selftest',['python3','scripts/tl.py','--selftest']),
 ('5-ruff-head',['python3','-m','ruff','check','--select','F','ops/gate_output_doi_chieu_test.py']),
 ('6-diff-check',['git','diff','--check','5fbf6db']),
 ('6-numstat',['git','diff','--numstat','5fbf6db']),
 ('7-luat9',['python3','-B','ops/reviews/wp1236-r10-soan/quet_dot_bien.py','do','ops/gate_output_doi_chieu.py','ops/gate_output_doi_chieu_test.py',str(ra/'spec/dot-a-rang-r2.kho-A.jsonl'),'--thu-muc-ra',str(ra/'dau-head'),'--song-song','4']),
]
for label,cmd in steps:
 assert hashlib.sha256(target.read_bytes()).hexdigest()==frozen
 log=ra/(label+'.log'); start=time.time(); print('BAT_DAU',label,flush=True)
 with log.open('w') as f: p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
 row=dict(step=label,command=cmd,rc=p.returncode,seconds=time.time()-start,test_sha256=frozen,log=str(log))
 with (ra/'nghiem-thu.jsonl').open('a') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(json.dumps(row),flush=True)
 if p.returncode: sys.exit(p.returncode)
print('XONG_NGHIEM_THU',flush=True)

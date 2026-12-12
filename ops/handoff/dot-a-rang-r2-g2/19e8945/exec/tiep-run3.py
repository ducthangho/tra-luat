import pathlib,subprocess,hashlib,json,os,time
root=pathlib.Path.cwd(); ra=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'; frozen=hashlib.sha256(target.read_bytes()).hexdigest()
cmd=['python3','-B','ops/reviews/wp1236-r10-soan/quet_dot_bien.py','do','ops/gate_output_doi_chieu.py','ops/gate_output_doi_chieu_test.py',str(ra/'spec/dot-a-rang-r2.kho-A.jsonl'),'--thu-muc-ra',str(ra/'dau-head'),'--song-song','4']
assert not (ra/'dau-head').exists()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(root/'ops'),RUFF_CACHE_DIR=str(ra/'ruff-cache'))
print('BAT_DAU 7-luat9',flush=True); start=time.time()
with (ra/'7-luat9.log').open('w') as f:
 p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=env)
row=dict(step='7-luat9',command=cmd,rc=p.returncode,seconds=time.time()-start,test_sha256=frozen,log=str(ra/'7-luat9.log'),run='9aba7bbc')
with (ra/'nghiem-thu.jsonl').open('a') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
print(json.dumps(row),flush=True)
assert hashlib.sha256(target.read_bytes()).hexdigest()==frozen
assert p.returncode==0
print('HOAN_TAT_LUAT9',flush=True)

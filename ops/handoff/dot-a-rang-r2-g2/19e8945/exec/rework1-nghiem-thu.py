"""Nghiệm thu tuần tự trên bytes đóng băng; tái dùng CLI và cách đo của chay-nghiem-thu/chay-bo-sung."""
import hashlib,json,os,pathlib,subprocess,time,sys
root=pathlib.Path.cwd(); ra=root.parent/'ra'; test='ops/gate_output_doi_chieu_test.py'; target=root/test
frozen=hashlib.sha256(target.read_bytes()).hexdigest(); env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',RUFF_CACHE_DIR=str(ra/'ruff-cache'),PYTHONPATH=str(root/'ops'))
rows=[]; evidence=ra/'rework1-nghiem-thu.txt'; evidence.write_text('test_sha256='+frozen+'\nHEAD nền=3db701f19296928b4ba28bc0291e6fe5d6acfeae; đo working tree chưa commit\n')
def record(row):
 rows.append(row)
 (ra/'rework1-nghiem-thu.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
 with evidence.open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(json.dumps({k:v for k,v in row.items() if k!='output'},ensure_ascii=False),flush=True)
def run(label,cmd,cwd=root):
 assert hashlib.sha256(target.read_bytes()).hexdigest()==frozen
 print('BAT_DAU',label,flush=True); start=time.monotonic(); log=ra/(label+'.log')
 with log.open('w') as f:r=subprocess.run(cmd,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env=dict(env,PYTHONPATH=str(cwd/'ops')))
 out=log.read_text(); ok=r.returncode==0
 if label in ('rw1-1-A','rw1-2-B','rw1-8-base','rw1-8-head'):
  import re
  counts=re.findall(r'^(?:CA|DOT BIEN): (\d+)/(\d+)',out,re.M)
  ok=ok and len(counts)==2 and all(int(a)==int(b)>0 for a,b in counts) and 'TONG: DAT' in out and 'TU KIEM PHAN HANG: DAT' in out
 if label=='rw1-3-nguon': ok=ok and 'TỔNG: ĐẠT' in out
 if label=='rw1-7-luat9': ok=ok and 'HOAN_TAT' in out
 row=dict(step=label,command=cmd,cwd=str(cwd),rc=r.returncode,status='passed' if ok else 'failed',seconds=time.monotonic()-start,test_sha256=frozen,measured_test_sha256=hashlib.sha256((cwd/test).read_bytes()).hexdigest(),log=str(log),output=out)
 record(row)
 if not ok: sys.exit(1)
 return row
run('rw1-1-A',['python3','-B',test])
run('rw1-2-B',['python3','-B','ops/land_evidence_nguon_test.py'])
run('rw1-3-nguon',['python3','-B','ops/land_evidence_nguon.py','--root','.'])
record(dict(step='rw1-4-selftest',status='not_run',rc=None,test_sha256=frozen,reason='prompt.snapshot: không chạy trong sandbox; điều phối đo trên bytes mới ngoài sandbox. Kết quả 1792/1792 cũ chỉ thuộc 76bc4629, không dùng làm pass cho rework1.'))
run('rw1-5-ruff',['python3','-m','ruff','check','--select','F',test])
run('rw1-6-diff-check',['git','diff','--check','5fbf6db'])
n=run('rw1-6-numstat',['git','diff','--numstat','5fbf6db'])
parts=n['output'].strip().split('\t'); assert len(parts)==3 and parts[2]==test and int(parts[0])<=300
# Dựng cả hai clone một lượt trước khi chạy thời gian, không tái sử dụng clone cũ.
for label in ['base','head']:
 path=ra/('rw1-timing-'+label); assert not path.exists()
 for cmd in [['git','clone','--shared','--no-checkout',str(root),str(path)],['git','-C',str(path),'checkout','--detach','5fbf6db913338ea02f50a6222e8cc1ab926e3b80'],['git','-C',str(path),'config','core.abbrev','7']]:
  r=subprocess.run(cmd,capture_output=True,text=True); assert r.returncode==0,(cmd,r.stderr)
 if label=='head': (path/test).write_bytes(target.read_bytes())
base=run('rw1-8-base',['python3','-B',test],cwd=ra/'rw1-timing-base')
head=run('rw1-8-head',['python3','-B',test],cwd=ra/'rw1-timing-head')
delta=head['seconds']-base['seconds']; record(dict(step='rw1-8-timing',status='passed' if delta<=60 else 'failed',rc=0,test_sha256=frozen,base=base['seconds'],head=head['seconds'],delta=delta,samples=1,order=['base','head'],authority='prompt.snapshot cho một cặp base/head'))
assert delta<=60
run('rw1-7-luat9',['python3','-B','ops/reviews/wp1236-r10-soan/quet_dot_bien.py','do','ops/gate_output_doi_chieu.py',test,str(ra/'spec/dot-a-rang-r2.kho-A.jsonl'),'--thu-muc-ra',str(ra/'dau-head-rw1'),'--song-song','4'])
print('NGHIEM_THU_DA_CHAY_XONG',flush=True)

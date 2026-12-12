"""Phép đo bổ sung tuần tự; chỉ gọi sau khi chay-nghiem-thu.py đã kết thúc."""
import pathlib,subprocess,os,json,time,hashlib,statistics
root=pathlib.Path.cwd(); ra=root.parent/'ra'; test='ops/gate_output_doi_chieu_test.py'; frozen=hashlib.sha256((root/test).read_bytes()).hexdigest()
env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(root/'ops'))
rows=[]
def run(label,cmd,cwd=root):
 print('BAT_DAU',label,flush=True); t=time.monotonic(); log=ra/(label+'.log')
 with log.open('w') as f: p=subprocess.run(cmd,cwd=cwd,env=dict(env,PYTHONPATH=str(cwd/"ops")),stdout=f,stderr=subprocess.STDOUT)
 row=dict(step=label,command=cmd,cwd=str(cwd),rc=p.returncode,seconds=time.monotonic()-t,log=str(log),test_sha256=frozen,measured_test_sha256=hashlib.sha256((cwd/test).read_bytes()).hexdigest() if (cwd/test).exists() else None)
 with (ra/'bo-sung.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True); assert p.returncode==0,row
 return row
assert json.loads((ra/'nghiem-thu.jsonl').read_text().splitlines()[-1])['step']=='7-luat9'
run('8-proof', ['python3','-B',str(ra/'do-tuong-duong-r2.py'),str(root),str(ra/'tuong-duong-r2.json')])
run('8-proof-control', ['python3','-B',str(ra/'do-tuong-duong-r2.py'),str(root),str(ra/'tuong-duong-doi-chung-r2.json'),'--doi-chung'])
# Hai cây dựng trong cùng lệnh/script, full clone có cùng base; bản head chép đúng bytes chưa commit.
base=ra/'timing-base'; head=ra/'timing-head'
for path in [base,head]:
 if not path.exists():
  run('clone-'+path.name,['git','clone','--shared','--no-checkout',str(root),str(path)])
 else:
  assert subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()=='5fbf6db913338ea02f50a6222e8cc1ab926e3b80'
 run('checkout-'+path.name,['git','checkout','--detach','5fbf6db913338ea02f50a6222e8cc1ab926e3b80'],cwd=path)
 run('config-'+path.name,['git','config','core.abbrev','7'],cwd=path)
(head/test).write_bytes((root/test).read_bytes())
for i,order in enumerate([(base,head),(head,base),(base,head)],1):
 pair={}
 for path in order:
  assert hashlib.sha256((root/test).read_bytes()).hexdigest()==frozen
  label=f'timing-{i}-'+('base' if path==base else 'head')
  r=run(label,['python3','-B',test],cwd=path); pair['base' if path==base else 'head']=r
 rows.append(dict(pair=i,order=['base' if p==base else 'head' for p in order],base=pair['base']['seconds'],head=pair['head']['seconds'],delta=pair['head']['seconds']-pair['base']['seconds']))
 (ra/'timing-samples.json').write_text(json.dumps(rows,indent=2)+'\n')
result=dict(rows=rows,median_delta=statistics.median(r['delta'] for r in rows),max_delta=max(r['delta'] for r in rows),test_sha256=frozen)
result['passed']=result['median_delta']<=60 and result['max_delta']<=120
(ra/'timing-result.json').write_text(json.dumps(result,indent=2)+'\n')
print('XONG_BO_SUNG',json.dumps(result),flush=True)
assert result['passed'],result

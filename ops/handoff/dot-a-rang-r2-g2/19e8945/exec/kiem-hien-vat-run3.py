import pathlib,subprocess,json,hashlib,re
r=pathlib.Path.cwd();a=r.parent/'ra';f='ops/gate_output_doi_chieu_test.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for label,cmd in [('diff-check',['git','diff','--check','5fbf6db']),('numstat',['git','diff','--numstat','5fbf6db']),('ruff-head',['python3','-m','ruff','check','--no-cache','--select','F',f]),('ruff-base',['python3','-m','ruff','check','--no-cache','--select','F',str(a/'gate_output_doi_chieu_test.base.py')])]:
 p=subprocess.run(cmd,capture_output=True,text=True); rows.append(dict(step=label,command=cmd,rc=p.returncode,stdout=p.stdout,stderr=p.stderr)); assert p.returncode==0,rows[-1]
assert rows[1]['stdout']=='122\t3\tops/gate_output_doi_chieu_test.py\n'
assert sha(a/'gate_output_doi_chieu_test.base.py')=='ddff3b959142460da22b52451f03918acd4b9e72d1016aeb43f9e52975134688'
for name,patterns in [('1-test-A.log',[r'CA: 84/84 dat',r'DOT BIEN: 247/247 bi giet dung ly do',r'TU KIEM PHAN HANG: DAT \(2 dot bien\)',r'TONG: DAT']),('2-test-B.log',[r'CA: 44/44 dat',r'DOT BIEN: 145/145 bi giet dung ly do',r'TU KIEM PHAN HANG: DAT \(2 dot bien\)',r'TONG: DAT']),('3-nguon.log',['TỔNG: ĐẠT'])]:
 s=(a/name).read_text(); assert all(re.search(p,s) for p in patterns),name
 rows.append(dict(step='readback-'+name,status='passed',sha256=sha(a/name),positive=patterns))
for p in sorted((a/'selftest-dieu-phoi').glob('*.log')):
 s=p.read_text(); assert '== tl selftest 1792/1792 ==' in s
 rows.append(dict(step='coordinator-'+p.name,status='passed',sha256=sha(p),positive='== tl selftest 1792/1792 ==',independently_executed_in_this_run=False,rc=None,rc_note='Prompt supplies success marker; raw child rc not stored in log'))
(a/'kiem-hien-vat-run3.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(rows,ensure_ascii=False,indent=2))

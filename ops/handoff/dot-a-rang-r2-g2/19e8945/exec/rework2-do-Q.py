import hashlib,importlib.util,json,pathlib,tempfile
root=pathlib.Path.cwd(); ra=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'; rows=[]
with tempfile.TemporaryDirectory(prefix='rw2_q_',dir=ra) as tmp:
 p=pathlib.Path(tmp)/target.name; p.write_bytes(target.read_bytes())
 spec=importlib.util.spec_from_file_location('rw2_Q',p); t=importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
 original=t.bang
 def bang(ok,msg):
  if msg.startswith(('Q1-','Q2-','Q3-','Q4:','Q5-','Q6-','Q7-')): rows.append({'passed':bool(ok),'signal':msg})
  return original(ok,msg)
 t.bang=bang
 rc,dong=t.chay_ca('a137_danh_tinh_doi_so_neo_dac_ta')
 assert rc==0 and len(rows)==21 and all(r['passed'] for r in rows),(rc,dong,rows)
 out=dict(command='python3 -B ../ra/rework2-do-Q.py',rc=rc,test_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),rows=rows)
 (ra/'rework2-Q.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 with (ra/'rework2-phan-chung.txt').open('a') as f: f.write(json.dumps(out,ensure_ascii=False)+'\n')
 print('Q: 21/21 dat; Q4 rc0; 20 bien the rc3 DO:a135')

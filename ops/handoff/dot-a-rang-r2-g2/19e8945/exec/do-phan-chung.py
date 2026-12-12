import importlib.util,sys,pathlib,json,hashlib,os,tempfile,subprocess
root=pathlib.Path.cwd(); ra=root.parent/'ra'; path=root/'ops/gate_output_doi_chieu_test.py'
sp=importlib.util.spec_from_file_location('test',path); t=importlib.util.module_from_spec(sp); sp.loader.exec_module(t)
rows=[]; original=t.bang
def bang(ok,msg):
 if str(msg).startswith(('Q1-','Q2-','Q3-','Q4:')): rows.append({'passed':bool(ok),'signal':str(msg)})
 return original(ok,msg)
t.bang=bang
rc,dong=t.chay_ca('a137_danh_tinh_doi_so_neo_dac_ta')
assert rc==0,(rc,dong)
assert len(rows)==11,len(rows)
ms={x['id']:x for x in map(json.loads,(ra/'manifest-30.jsonl').read_text().splitlines())}
kills=[]
with tempfile.TemporaryDirectory(dir=ra) as tmp:
 p=pathlib.Path(tmp)/'gate_output_doi_chieu.py'
 for ident in ['baseline','g:kiem_v4:385:42','h2:BO_SINH_V4_PHU','k3:_kiem_tep:203:75']:
  p.write_text((root/'ops/gate_output_doi_chieu.py').read_text() if ident=='baseline' else ms[ident]['src'])
  c=['python3','-B',str(path),'--mot-ca','a138_v4_khoa_bo_sinh_va_phu_thuoc']
  r=subprocess.run(c,capture_output=True,text=True,env=dict(os.environ,GATE_OUTPUT_DOI_CHIEU_MA=str(p),PYTHONDONTWRITEBYTECODE='1'))
  kills.append(dict(id=ident,command=c,rc=r.returncode,stdout=r.stdout,stderr=r.stderr))
  assert (r.returncode==0 if ident=='baseline' else r.returncode==3 and 'DO:a138_v4_khoa_bo_sinh_va_phu_thuoc:' in r.stdout),kills[-1]
out=dict(test_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),q=rows,a138=kills)
(ra/'phan-chung.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out,ensure_ascii=False,indent=2))

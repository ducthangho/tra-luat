"""Ca đối nghịch bên ngoài giàn a137/a138: có chốt xanh, gỡ chốt DO/3.
Không đổi mã repo. Tái dùng danh sách biến đổi và chay_ca/bang thật trên bản sao.
"""
import hashlib,json,os,pathlib,subprocess,tempfile
root=pathlib.Path.cwd(); ra=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'
source=(ra/'rework2-do-phan-chung.py').read_text(); ns={}
exec(compile(source[:source.index("if os.environ.get('REWORK2_IDS'):")],str(ra/'rework2-do-phan-chung.py'),'exec'),ns)
todo={r[0]:r for r in ns['todo']}; pairs=[]
def pair(key,present,removed,marker): pairs.append((key,todo[present],todo[removed],marker))
for kind in ('vang','lap'): pair('A12-'+kind,'A12-neo-'+kind,'A12-go-chot-neo-'+kind,'Q: neo phải duy nhất')
pair('A13','A13-doi-ca-khong-sua','A13-go-chot-dem-khong-sua','Q: không lời gọi nào')
pair('A13-va-neo','A13-khong-sua-va-go-neo','A13-go-chot-dem-va-neo-khong-sua','Q: không lời gọi nào')
for kind in ('duong-rc','duong-output','am-rc','am-dau'): pair('A15-'+kind,'A15-co-chot-'+kind,'A15-go-chot-'+kind,'Q4:' if kind.startswith('duong') else 'Q1-1:')
for v in ('True','False'): pair('A16-'+v,'A16-v4-'+v,'A16-go-chot-nhan-'+v,'L8v4 v4='+v+':')
pair('A17','A17-A18/g:kiem_v4:385:42','A17-go-handler-KeyError','L8v4 không được lỗi khoá trên đánh giá hợp lệ:')
for phu in ['C_PHU','"~them~"','"prefix" + C_PHU','C_PHU + "suffix"']:
 for part in ['trang-thai','ly-do']:
  pair('A18-'+phu+'-'+part,'A18-'+phu+'-'+part,'A18-go-chot-'+phu+'-'+part,'phụ thuộc ')
runner='''import importlib.util,json,sys
p,inner,outer,marker=sys.argv[1:]
spec=importlib.util.spec_from_file_location('meta_target',p); t=importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
def oracle():
 rc,dong=t.chay_ca(inner)
 print(json.dumps({'inner_rc':rc,'inner_output':dong},ensure_ascii=False),file=sys.stderr)
 t.bang(rc==3 and dong.startswith('DO:'+inner+':'+marker), 'chốt đích mất sức phân biệt: rc='+str(rc)+' '+dong)
t.CA[outer]=oracle
rc,dong=t.chay_ca(outer)
print(dong)
raise SystemExit(rc)
'''
rows=[]; frozen=hashlib.sha256(target.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory(prefix='rw2_meta_',dir=ra) as tmp, (ra/'rework2-meta-phan-chung.txt').open('w') as log:
 log.write('command: python3 -B ../ra/rework2-meta-phan-chung.py\ntest_sha256='+frozen+'\n')
 for i,(key,present,removed,marker) in enumerate(pairs):
  for label,item,expected in [('co_chot',present,0),('go_chot',removed,3)]:
   _,src,inner,_,module=item
   d=pathlib.Path(tmp)/(str(i)+'-'+label); d.mkdir(); p=d/'gate_output_doi_chieu_test.py'; p.write_text(src)
   m=d/'gate_output_doi_chieu.py'; m.write_text(module if module is not None else ns['module'])
   script=d/'oracle.py'; script.write_text(runner)
   outer='rw2_'+str(i)+'_'+key.split('-')[0]
   cmd=['python3','-B',str(script),str(p),inner,outer,marker]
   r=subprocess.run(cmd,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH=str(root/'ops'),GATE_OUTPUT_DOI_CHIEU_MA=str(m),PYTHONDONTWRITEBYTECODE='1'))
   ok=r.returncode==expected and (r.stdout.strip()=='' if expected==0 else r.stdout.startswith('DO:'+outer+':'))
   row=dict(id=key,variant=label,ca=outer,command=cmd,rc=r.returncode,expected=expected,stdout=r.stdout,stderr=r.stderr,passed=ok)
   rows.append(row); log.write(json.dumps(row,ensure_ascii=False)+'\n'); log.flush(); print(key,label,r.returncode,'PASS' if ok else 'FAIL',flush=True)
assert hashlib.sha256(target.read_bytes()).hexdigest()==frozen
(ra/'rework2-meta-phan-chung.json').write_text(json.dumps(dict(test_sha256=frozen,rows=rows),ensure_ascii=False,indent=2)+'\n')
print('META',sum(r['passed'] for r in rows),'/',len(rows),flush=True)
assert all(r['passed'] for r in rows)

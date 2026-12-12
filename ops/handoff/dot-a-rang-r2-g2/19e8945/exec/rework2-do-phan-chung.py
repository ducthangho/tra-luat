"""Phản chứng riêng rework2; tái dùng --mot-ca/chay_ca và manifest đã có, chỉ sửa bản sao."""
import ast, hashlib, json, os, pathlib, subprocess, tempfile, time
root=pathlib.Path.cwd(); ra=root.parent/'ra'; target=root/'ops/gate_output_doi_chieu_test.py'
src=target.read_text(); frozen=hashlib.sha256(target.read_bytes()).hexdigest()
names={n.name:n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)}
a135='a135_bo_sinh_dung_mien_dac_ta'; a136='a136_a135_do_khi_bo_sinh_lech_mien'; a137='a137_danh_tinh_doi_so_neo_dac_ta'; a138='a138_v4_khoa_bo_sinh_va_phu_thuoc'
rows=[]; todo=[]
def change(s,old,new):
 assert s.count(old)==1,(old,s.count(old))
 return s.replace(old,new)
def edit(fn,old,new,s=src):
 segment=ast.get_source_segment(s,next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==fn))
 return change(s,segment,change(segment,old,new))
def add(label,s=src,ca=a137,rc=3,module=None): todo.append((label,s,ca,rc,module))
for ca in [a135,a136,a137,a138]: add('control/'+ca,ca=ca,rc=0)
for label,old,new in [
 ('A1-bo-AST','set(mien) == ',''),('A1-bo-AST-va-len','len(mien) == 5 and set(goi) == set(mong) == set(mien)','5 and set(goi) == set(mong)'),
 ('A2-bo-neo',' == dac_ta',''),('A3-bo-kiem-hang','_hang_doi_so_doc_lap() and ',''),
 ('A7-bo-len-hang','len(BO_DOI_SO_DAC_TA) == ',''),
 ('A8-bo-cap-tap-goi-mong','set(goi) == set(mong) == ',''),
 ('A9-bo-cap-len-goi-mong','len(goi) == len(mong) == ','')]:
 add(label,edit('kiem_bo_sinh',old,new),ca=a136 if label.startswith(('A8','A9')) else a137)
for label,old,new in [
 ('A4-bo-so-runtime','gia_tri(gan[0].value) == BO_DOI_SO_DAC_TA','gia_tri(gan[0].value)'),
 ('A5-bo-so-phep-gan','len(gan) == 1 and ',''),
 ('A6-cho-doc-dong','raise ValueError("hằng đối số đọc nguồn động")','return eval(compile(ast.Expression(n), __file__, "eval"), globals())')]:
 add(label,edit('_hang_doi_so_doc_lap',old,new))
# Số chiều biểu thức Unicode giữ nguyên; gỡ từng vị từ (không gỡ bang chung).
f=names['kiem_bo_sinh']
for n in ast.walk(f):
 if isinstance(n,ast.Tuple) and len(n.elts)==2 and isinstance(n.elts[0],ast.Constant) and n.elts[0].value in ('so_phan_tu','category_vang','lap_category','thuoc_cam','tu_0080','cuoi_ngoai_bmp'):
  add('A11-'+n.elts[0].value,edit('kiem_bo_sinh',ast.get_source_segment(src,n),f'({n.elts[0].value!r}, True)'),ca=a136)
for label,new in [('vang','cu + "khong-co-neo"'),('lap','""')]:
 add('A12-neo-'+label,edit(a137,'bang(s.count(cu) == 1,','cu = '+new+'\n        bang(s.count(cu) == 1,'))
add('A13-doi-ca-khong-sua',edit(a137,'if (d[0], tuple(sorted(set(d[1]))) if len(d) > 1 else ()) == bo:','if False:'))
renamed=src
# Bộ 1 chỉ có một caller; chuyển sang tên vẫn hợp đồng _mien_doi_so nhưng không có số.
for n in ast.parse(src).body:
 if isinstance(n,ast.FunctionDef) and n.name.startswith('a') and n.name not in (a135,a136,a137,a138) and any(isinstance(x,ast.Call) and getattr(x.func,'id',None)=='_mau_loai_unicode' for x in ast.walk(n)):
  renamed=change(renamed,'def '+n.name+'(', 'def a_ten_'+n.name+'(')
add('A14-caller-khong-so',renamed,rc=0)
add('A14-lui-bo-loc-cu',edit(a137,'f.name[0] != "a" or f.name.split("_")[0] in ("a135", "a136")','not re.match(r"a[0-9]+_", f.name)',s=renamed))
# Từng thành phần hợp đồng kết quả, gồm đối chứng xanh có stdout thừa.
for label,cond,val in [('am-rc0','not xanh','(0, "")'),('am-rc4','not xanh','(4, "HONG:vo_can")'),('sai-ca','not xanh','(3, "DO:ca_khac:miền đối số lệch đặc tả:")'),('sai-menh-de','not xanh','(3, "DO:" + dich + ":loi_khac")'),('duong-rc3','xanh','(3, "DO:"+dich+":x")'),('duong-co-output','xanh','(0, "thua")')]:
 add('A15-'+label,edit(a137,'rc, dong = ns["chay_ca"](dich)','rc, dong = '+val+' if '+cond+' else ns["chay_ca"](dich)'))
for v in ['True','False']:
 add('A16-v4-'+v,edit(a138,'ra = m.kiem_v4({"gate_output": "passed " + C_TEN}, thu)','ra = ["sai"] if v4 == '+v+' else m.kiem_v4({"gate_output": "passed " + C_TEN}, thu)'),ca=a138)
manifest={x['id']:x for x in map(json.loads,(ra/'manifest-30.jsonl').read_text().splitlines())}
for ident in ['g:kiem_v4:385:42','h2:BO_SINH_V4_PHU','k3:_kiem_tep:203:75']:
 add('A17-A18/'+ident,ca=a138,module=manifest[ident]['src'])
# Phản chứng riêng từng vector phụ thuộc: dùng kết quả sai, đi qua ky thật.
for phu in ['C_PHU','"~them~"','"prefix" + C_PHU','C_PHU + "suffix"']:
 for part,val in [('trang-thai','("sai", [] if phu == C_PHU else ["v4_phu_thuoc_la"])'),('ly-do','("passed" if phu == C_PHU else "not_measured", ["sai"])')]:
  add('A18-'+phu+'-'+part,edit(a138,'ky(G().kiem_tep(tep, thu),','ky('+val+' if phu == '+phu+' else G().kiem_tep(tep, thu),'),ca=a138)
module=(root/'ops/gate_output_doi_chieu.py').read_text()
add('B1-import-KeyError',ca=a138,rc=4,module=module+'\n{}["nap module"]\n')
read='Path(__file__).read_text(encoding="utf-8")'
for ex in ['OSError','ValueError','TypeError','UnicodeDecodeError']:
 expr=f'{ex}("doc loi")' if ex!='UnicodeDecodeError' else 'UnicodeDecodeError("utf-8", b"x", 0, 1, "doc loi")'
 add('B2-doc-'+ex,edit('_hang_doi_so_doc_lap',read,f'(_ for _ in ()).throw({expr})'),ca=a135,rc=4)
for ex in ['SyntaxError','TypeError','ValueError']:
 add('B3-parse-'+ex,edit('_hang_doi_so_doc_lap','ast.parse('+read+')',f'(_ for _ in ()).throw({ex}("parse loi"))'),ca=a135,rc=4)
for ex in ['OSError','SyntaxError']:
 add('B4-literal-'+ex,edit('_hang_doi_so_doc_lap','return n.value',f'raise {ex}("literal vo can")'),ca=a135,rc=4)
for ex in ['ValueError','TypeError']:
 add('B4-literal-tu-choi-'+ex,edit('_hang_doi_so_doc_lap','return n.value',f'raise {ex}("literal khong hop le")'),ca=a135,rc=3)
for point,old in [('doc',read),('compile','compile(s, __file__, "exec")')]:
 add('B5-'+point,edit(a137,old,'(_ for _ in ()).throw(OSError("setup loi"))'),rc=4)
for label,old in [('fixture','byte, p = mau_c()'),('ghi-tep','tep.write_bytes(byte)'),('ghi-prov','prov.write_text(yaml.safe_dump(p), encoding="utf-8")'),('kiem-tep','ky(G().kiem_tep(tep, thu),')]:
 # write_bytes occurs twice: choose first with unique indentation + next line.
 if label=='ghi-tep': old='            tep.write_bytes(byte)'; new='            raise OSError("ghi loi")'
 elif label=='fixture': new='raise KeyError("fixture loi")'
 elif label=='ghi-prov': new='raise OSError("ghi prov loi")'
 else: new='ky((_ for _ in ()).throw(KeyError("kiem tep loi")),'
 add('B6-'+label,edit(a138,old,new),ca=a138,rc=4)
exec(compile((ra/'rework2-bo-sung-phan-chung.py').read_text(), str(ra/'rework2-bo-sung-phan-chung.py'), 'exec'))
if os.environ.get('REWORK2_IDS'):
 todo=[t for t in todo if t[0] in os.environ['REWORK2_IDS'].split(',')]
log=ra/'rework2-phan-chung.txt'
with log.open('w') as out, tempfile.TemporaryDirectory(prefix='rw2_proof_',dir=ra) as tmp:
 out.write('command: python3 -B ../ra/rework2-do-phan-chung.py\ntest_sha256='+frozen+'\n'); out.flush()
 for i,(label,s,ca,expected,mod) in enumerate(todo):
  d=pathlib.Path(tmp)/str(i); d.mkdir(); p=d/'gate_output_doi_chieu_test.py'; p.write_text(s)
  ma=d/'gate_output_doi_chieu.py'; ma.write_text(module if mod is None else mod)
  cmd=['python3','-B',str(p),'--mot-ca',ca]
  start=time.monotonic(); r=subprocess.run(cmd,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH=str(root/'ops'),GATE_OUTPUT_DOI_CHIEU_MA=str(ma),PYTHONDONTWRITEBYTECODE='1'))
  ok=r.returncode==expected and (expected==0 or r.stdout.startswith(('DO:' if expected==3 else 'HONG:')+ca+':'))
  row=dict(id=label,command=cmd,rc=r.returncode,expected=expected,stdout=r.stdout,stderr=r.stderr,passed=ok,seconds=time.monotonic()-start)
  rows.append(row); out.write(json.dumps(row,ensure_ascii=False)+'\n'); out.flush(); print(label,r.returncode,'PASS' if ok else 'FAIL',flush=True)
  if not ok: print(r.stdout,r.stderr,flush=True)
assert hashlib.sha256(target.read_bytes()).hexdigest()==frozen
(ra/'rework2-phan-chung.json').write_text(json.dumps(dict(test_sha256=frozen,rows=rows),ensure_ascii=False,indent=2)+'\n')
print('PHAN_CHUNG',sum(r['passed'] for r in rows),'/',len(rows),flush=True)
assert all(r['passed'] for r in rows)

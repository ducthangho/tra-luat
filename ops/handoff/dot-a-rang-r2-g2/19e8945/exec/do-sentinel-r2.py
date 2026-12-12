"""Probe g:_thu_muc_dung_ten:309:52 tại hai consumer thực, không so tên sentinel nội bộ."""
import pathlib,importlib.util,json,tempfile,hashlib
root=pathlib.Path.cwd(); ra=root.parent/'ra'; ms={x['id']:x for x in map(json.loads,(ra/'manifest-30.jsonl').read_text().splitlines())}
mods=[]
for name,src in [('base',(root/'ops/gate_output_doi_chieu.py').read_text()),('mutant',ms['g:_thu_muc_dung_ten:309:52']['src'])]:
 m=importlib.util.module_from_spec(importlib.util.spec_from_loader(name,loader=None)); exec(compile(src,name,'exec'),m.__dict__); mods.append(m)
rows=[]
with tempfile.TemporaryDirectory(dir=ra) as temp:
 p=pathlib.Path(temp)
 (p/'file').write_text('x'); (p/'dir').mkdir(); (p/'link').symlink_to(p/'dir',target_is_directory=True)
 for suffix in ['missing','file','dir','link','missing\0','dir/nope','dir.','DIR']:
  target=p/suffix
  for key,value in [('gate_output','passed danh-gia-gate-output-41.txt'),('gate_output','measured danh-gia-gate-output-41.txt'),('gate_output','failed danh-gia-gate-output-41.txt'),('gate_output','not_measured'),('gate_output','owner_waived https://github.com/ducthangho/tra-luat/issues/1#issuecomment-123')]:
   for landed in [True,False]:
    for fn in ['kiem_ho_so','kiem_v4']:
     out=[]
     for m in mods:
      try: result=('return',getattr(m,fn)({key:value,'landed':landed},target))
      except Exception as e: result=('exception',type(e).__name__,str(e))
      out.append(result)
     rows.append(dict(path=suffix,claim=value,landed=landed,consumer=fn,equal=out[0]==out[1],outputs=out))
assert len(rows)==160 and all(x['equal'] for x in rows)
(ra/'sentinel-r2.json').write_text(json.dumps(dict(module_sha256=hashlib.sha256((root/'ops/gate_output_doi_chieu.py').read_bytes()).hexdigest(),count=len(rows),mismatch=0,rows=rows),ensure_ascii=False,indent=2)+'\n')
print('SENTINEL 160/160: same consumer return/exception')

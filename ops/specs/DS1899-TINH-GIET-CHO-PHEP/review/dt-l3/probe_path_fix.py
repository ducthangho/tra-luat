"""Illustrate binding displayed paths to the actual invocation, without editing candidate."""
import json,sys,types,tempfile
from pathlib import Path
R=Path(__file__).parent;P=R/'candidate/.claude/dev/packet_loop_test.py';sys.path.insert(0,str(P.parent));source=P.read_text()
old='        loi = _ds_ngoai_bang(str(args[0]), p.returncode, p.stdout, p.stderr)'
new='''        duong = {}
        if state_dir is not None: duong[_DS_DUONG + r"wp55\\.json"] = re.escape(str(Path(state_dir) / "wp55.json"))
        for flag in ("--bien-nhan", "--bien-nhan-connector"):
            if flag in args: duong[_DS_DUONG + r"\\.yaml"] = re.escape(str(args[args.index(flag) + 1]))
        loi = _ds_ngoai_bang(str(args[0]), p.returncode, p.stdout, p.stderr, duong=duong)'''
assert source.count(old)==1
fixed=source.replace(old,new).replace('def _ds_ngoai_bang(lenh, rc, o, e):','def _ds_ngoai_bang(lenh, rc, o, e, duong=None):')
old2='''        else:
            dat = (not a or lenh == "accept"'''
new2='''        else:
            bang = _DS_TU_CHOI.get(rc, ())
            for tim, thay in (duong or {}).items(): bang = [x.replace(tim, thay) for x in bang]
            dat = (not a or lenh == "accept"'''
assert fixed.count(old2)==1
fixed=fixed.replace(old2,new2).replace('for x in _DS_TU_CHOI.get(rc, ()))','for x in bang)')
revert=fixed.replace('p.stdout, p.stderr, duong=duong)','p.stdout, p.stderr)')
rows=[]
for variant,text in [('r3',source),('bound_paths',fixed),('remove_binding',revert)]:
 m=types.ModuleType('pathfix_'+variant);m.__file__=str(P);sys.modules[m.__name__]=m;exec(compile(text,str(P),'exec'),m.__dict__)
 original=m._ds_ngoai_bang;noise=[]
 def measured(l,rc,o,e,**kw):
  result=original(l,rc,o,e,**kw)
  if rc in (8,11) and kw.get('duong') and result is None:
   for marker in [b" KeyError: 'x'",b'\t',b'\n']:
    target=b'/wp55.json' if rc==8 else b'.yaml'
    altered=e.replace(target,marker+target,1)
    if altered!=e:noise.append(original(l,rc,o,altered,**kw) is not None)
  return result
 m._ds_ngoai_bang=measured
 for folder in ['plain','a:b',"O'Brien"]:
  with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
   root=Path(d)/folder;root.mkdir();values=m.chay_suite(m.CANONICAL,root,{'ds1899_state','ds1899_review_0054'})
  rows.append({'variant':variant,'folder':folder,'results':{k:m._phan_loai_giet(v) for k,v in values.items()}})
 if variant=='bound_paths':rows.append({'variant':variant,'noise_tests':len(noise),'noise_rejected':sum(noise)})
(R/'path-fix.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
for r in rows:print(json.dumps(r,ensure_ascii=False),flush=True)
assert all(set(r['results'].values())=={'SONG'} for r in rows if r['variant']=='bound_paths' and 'results' in r)
assert all(set(r['results'].values())=={'TIN_DUNG_GIA'} for r in rows if r.get('folder')=='a:b' and r['variant']!='bound_paths')
assert all(r['noise_tests']==r['noise_rejected'] and r['noise_tests']>0 for r in rows if 'noise_tests' in r)

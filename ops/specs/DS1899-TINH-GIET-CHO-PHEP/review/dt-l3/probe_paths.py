import sys,types,json,tempfile
from pathlib import Path
R=Path(__file__).parent;K=R/'candidate';P=K/'.claude/dev/packet_loop_test.py';B=Path('/tmp/claude-0/s/017973176297/scratchpad/rvc/kho/.claude/dev/packet_loop_test.py');sys.path.insert(0,str(P.parent))
source=P.read_text();base=B.read_text();rows=[]
for variant,text in [('base',base),('r3',source)]:
 m=types.ModuleType('paths_'+variant);m.__file__=str(P);sys.modules[m.__name__]=m;exec(compile(text,str(P),'exec'),m.__dict__)
 for folder in ['plain','a:b',"O'Brien"]:
  with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
   root=Path(d)/folder;root.mkdir()
   values=m.chay_suite(m.CANONICAL,root,{'ds1899_state'})
   rows.append({'variant':variant,'folder':folder,'results':{n:{'classification':m._phan_loai_giet(v),'detail':str(v)} for n,v in values.items()}})
for r in rows:print(json.dumps(r,ensure_ascii=False),flush=True)
(R/'paths.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
assert rows[0]['results']['ds1899_state']['classification']=='SONG'
assert rows[1]['results']['ds1899_state']['classification']=='SONG'
assert rows[3]['results']['ds1899_state']['classification']=='SONG'
assert rows[4]['results']['ds1899_state']['classification']=='TIN_DUNG_GIA'

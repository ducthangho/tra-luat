import json, os, subprocess, sys, tempfile, types
from pathlib import Path
R=Path(__file__).resolve().parent
P=R/'candidate/.claude/dev/packet_loop_test.py'
sys.path.insert(0,str(P.parent))
import packet_loop_test as T
source=P.read_text(encoding='utf-8')
old=subprocess.run(['git','show','HEAD:.claude/dev/packet_loop_test.py'],cwd=R/'candidate',capture_output=True,text=True,check=True).stdout
rows=[]
for variant,src in [('baseline',old),('candidate',source)]:
    m=types.ModuleType('paths_'+variant);m.__file__=str(P);sys.modules[m.__name__]=m
    exec(compile(src,str(P),'exec'),m.__dict__)
    for label,component in [('plain','plain'),('colon','a:b'),('quote',"O'Brien"),('unicode','Quốc hội'),('newline','a\nb'),('crlf','a\r\nb'),('nonutf8',os.fsdecode(b'a\xffb'))]:
        with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
            path=Path(d)/component
            path.mkdir()
            out=m.chay_suite(m.CANONICAL,path,chi_chay={'ds1899_state','ds1899_review_0054'})
        for name,v in out.items():
            rows.append(dict(variant=variant,path=label,test=name,classification=m._phan_loai_giet(v),detail=str(v)))
            print(variant,label,name,m._phan_loai_giet(v),str(v)[:160],flush=True)
(R/'paths.json').write_text(json.dumps(rows,ensure_ascii=True,indent=2),encoding='utf-8')
assert len(rows)==28

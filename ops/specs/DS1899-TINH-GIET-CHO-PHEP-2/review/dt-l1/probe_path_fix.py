import json, os, sys, tempfile, types
from pathlib import Path
R=Path(__file__).resolve().parent;P=R/'candidate/.claude/dev/packet_loop_test.py'
sys.path.insert(0,str(P.parent));source=P.read_text(encoding='utf-8');rows=[]
def visible(p):
    return str(p).encode('utf-8','backslashreplace').decode('utf-8').replace('\r\n','\n')
for variant in ['candidate','normalized','revert_normalization']:
    m=types.ModuleType('fix_'+variant);m.__file__=str(P);sys.modules[m.__name__]=m
    exec(compile(source,str(P),'exec'),m.__dict__)
    original=m._ds_ngoai_bang
    def normalized(l,rc,o,e,sd=None,bn=()):
        return original(l,rc,o,e,None if sd is None else visible(sd),[visible(x) for x in bn])
    if variant=='normalized':m._ds_ngoai_bang=normalized
    for label,path,case in [('crlf_state','a\r\nb','ds1899_state'),('crlf_review','a\r\nb','ds1899_review_0054'),('nonutf8_state',os.fsdecode(b'a\xffb'),'ds1899_state')]:
        with tempfile.TemporaryDirectory(dir=R/'tmp') as d:
            p=Path(d)/path;p.mkdir()
            v=m.chay_suite(m.CANONICAL,p,chi_chay={case})[case]
        kind=m._phan_loai_giet(v)
        rows.append(dict(variant=variant,probe=label,classification=kind,detail=str(v)))
        print(variant,label,kind,flush=True)
        assert kind==('SONG' if variant=='normalized' else 'TIN_DUNG_GIA'),rows[-1]
(R/'path-fix.json').write_text(json.dumps(rows,ensure_ascii=True,indent=2),encoding='utf-8')

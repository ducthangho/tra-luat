import subprocess,json,sys,tempfile,collections,shutil
from pathlib import Path
sys.path.insert(0,"w/.claude/dev")
import packet_loop_test as t
tmp=Path(tempfile.mkdtemp(dir="scratch/tmp"))
cs=["moc_dot_bien_phai_khop_DUNG_MOT_CHO","moc_kiem_TU_NO_co_rang"]
for name,ref in (("base","cc8e782"),("H3","1c43b0b"),("proto","cc8e782")):
    d=tmp/name
    d.mkdir()
    paths=[]
    for p in ("packet_loop.py","packet_loop_test.py"):
        f=d/p
        f.write_bytes(subprocess.check_output(["git","-C","w","show",ref+":.claude/dev/"+p]))
        if p=="packet_loop.py" and name=="proto":shutil.copyfile("scratch/bin/packet_loop.py",f)
        paths.append(f)
    if name=="H3":
        import importlib.util
        sp=importlib.util.spec_from_file_location("h3",paths[1])
        h=importlib.util.module_from_spec(sp)
        sp.loader.exec_module(h)
        out=h.chay_suite(paths[0],d,cs)
    else:
        out=t.chay_suite(paths[0],d,cs)
    assert set(cs)==set(out)
    print(name,[(k,str(v)[:260] if v else "pass") for k,v in out.items()])
    if name=="H3":continue
    r=subprocess.run(["ruff","check","--no-cache","--select","F","--output-format","json",*paths],capture_output=True)
    issues=collections.Counter((v["code"],Path(v["filename"]).name,v["message"]) for v in json.loads(r.stdout))
    print(name,"ruff rc",r.returncode,"total",issues.total(),"by code",collections.Counter(k[0] for k in issues.elements()))
    if name=="base":base=issues
    else: print("delta",issues-base,base-issues)
for v in [AssertionError("setup"),t.CliSapDo("setup"),t._TinDungGia("setup"),None]:
    print(type(v).__name__,t._phan_loai_giet(v))

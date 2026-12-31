"""Đo công cụ gốc chạy KHÔNG có bộ bọc: mỗi tình huống một lượt may khô, gh giả."""
import importlib.util,json,os,subprocess as sp,sys,tempfile,time,contextlib,io
from pathlib import Path
def nap():
    s=importlib.util.spec_from_file_location("dr",sys.argv[1]);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def g(*x,cwd=None): return sp.run(["git","-c","user.name=a","-c","user.email=a@b","-c","init.defaultBranch=master",*map(str,x)],cwd=cwd,check=True,capture_output=True,text=True).stdout.strip()
BOC=None
if len(sys.argv)>2:
    _s=importlib.util.spec_from_file_location("boc",sys.argv[2]);BOC=importlib.util.module_from_spec(_s);_s.loader.exec_module(BOC)
OLD=time.time()-3*86400
def cu(p):
    for r,d,f in os.walk(p):
        for x in f: os.utime(os.path.join(r,x),(OLD,OLD),follow_symlinks=False)
def chay(ten,pha,them=()):
    t=Path(tempfile.mkdtemp(prefix="w97-")); mc=t/"mc.git"; g("init","-q","--bare",mc); k=t/"kho"; g("clone","-q",mc,k)
    (k/"a.txt").write_text("a"); g("add",".",cwd=k); g("commit","-qm","x",cwd=k); g("push","-q","origin","HEAD:master",cwd=k)
    c=t/"goc"; c.mkdir()
    for n in ("a","m","z"): g("clone","-q",mc,c/n)
    pha(t,c,mc); cu(c)
    m=BOC.nap(sys.argv[1]) if BOC else nap(); m.gh=lambda d,p="GET",x=None: [] if "/pulls" in d else ({"state":"closed"} if "/issues/" in d else {"default_branch":"master"})
    bn=t/"bn.json"; e=io.StringIO(); t0=time.time()
    try:
        with contextlib.redirect_stderr(e): rc=m.main(["may","--repo","o/r","--remote",str(mc),"--guong",str(t/"guong"),"--kho",str(k),"--goc-clone",str(c),"--sao-luu",str(t/"sl"),"--bien-nhan",str(bn),*them])
    except BaseException as x: rc=f"NÉM {type(x).__name__}"
    muc=[(Path(x["dich"]).name[:12],x["trang_thai"],x["ma"]) for x in json.loads(bn.read_text())["muc"]] if bn.exists() else "KHÔNG CÓ BIÊN NHẬN"
    r=sp.run(["git","-C",str(c/"m"),"rev-parse","HEAD"],capture_output=True); con=sorted(x.name[:18] for x in c.iterdir())
    print(f"{ten:28} rc={rc} {time.time()-t0:.1f}s | {muc} | {e.getvalue().strip()[:150]} | còn {con} m đọc rc={r.returncode}")
def khong(t,c,mc):pass
def head_hong(t,c,mc): (c/"m/.git/HEAD").write_text("rac\n")
def gitfile(t,c,mc):
    import shutil; os.rename(c/"m/.git",t/"bo"); (c/"m/.git").write_text("gitdir: /khong/co\n")
def rong(t,c,mc): os.rename(c/"m",t/"bo"); g("init","-q",c/"m")
def ref_hong(t,c,mc): (c/"m/.git/refs/heads/x").write_text("0"*39+"1\n")
def dung_chung(t,c,mc): os.rename(c/"m",t/"bo"); g("clone","-q","--shared",c/"a",c/"m")
def dau_hong(t,c,mc): os.rename(c/"m",t/"bo"); (c/"m").mkdir(); (c/"m/.don-rac.json").write_bytes(b"\xff{")
def tagcay(t,c,mc): g("tag","cay","HEAD^{tree}",cwd=c/"m")
def lk(t,c,mc): os.rename(c/"m",t/"ngoai"); os.symlink(t/"ngoai",c/"m")
def goc_file(t,c,mc): os.rename(c/"m",t/"bo"); (c/"m").mkdir(); os.symlink("/khong/co",c/"m/.git")
for f in (khong,head_hong,gitfile,rong,ref_hong,dung_chung,dau_hong,tagcay,lk,goc_file):
    chay(f.__name__,f)
chay("dung_chung --ap-dung",dung_chung,("--ap-dung",))
chay("head_hong --ap-dung",head_hong,("--ap-dung",))

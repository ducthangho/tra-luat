"""Bốn đường của #2065 trên cây sạch: sản phẩm NGUYÊN VẸN, tiêm đúng một lỗi hạ tầng, đòi xem có ra GIET không."""
import sys,importlib.util,subprocess,tempfile,os,time,textwrap
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(sys.argv[1]).resolve()
s=importlib.util.spec_from_file_location("T",R/".claude/dev/packet_loop_test.py");T=importlib.util.module_from_spec(s);sys.modules["T"]=T;s.loader.exec_module(T)
goc=Path(tempfile.mkdtemp(prefix="p2065-"))
def chay(ten,i):
    t=time.time(); v=T.chay_suite(T.CANONICAL,Path(tempfile.mkdtemp(dir=goc)),{i})[i]
    print(f"{ten:34} {i:32} {T._phan_loai_giet(v):13} {time.time()-t:5.1f}s {str(v)[:150]}"); return v
N2,I,G="sr1985_n2_dong_nhat_bo_thu","sr1985_tiem_loi_git","sr1985_goi_d4"
IDS=[N2,I,G,"sr1985_n1_dung","sr1985_n1_mien_kep"]
for i in IDS: chay("sach",i)
# đường 1: git của bộ thu, lần gọi _chay đầu tiên
nap=T._sr_nap
def nap1(c):
    ra=nap(c); G_=ra[0]; that=G_._chay; h=[]
    def f(*a,**k):
        if not h: h.append(1); raise OSError(24,"EMFILE")
        return that(*a,**k)
    G_._chay=f; return ra
T._sr_nap=nap1; chay("1 git cua bo thu",N2); T._sr_nap=nap
# đường 2: BoQua
g=T._g
def nem(*a): raise T.BoQua("ht")
T._g=nem
for i in (N2,I): chay("2 BoQua khong OSError",i)
def nem2(*a): raise T.BoQua("ht") from OSError(1,"EPERM")
T._g=nem2; chay("2b BoQua tu OSError",N2); T._g=g
# đường 3: OSError khi khởi chạy git trong _git_do
that=subprocess.run
for i,lenh in ((N2,"check-ref-format"),(I,"ls-tree"),(G,"check-ref-format")):
    hit=[]
    def f(argv,*a,**k):
        if not hit and sys._getframe(1).f_code.co_name=="_git_do" and lenh in argv: hit.append(1); raise OSError(24,"EMFILE")
        return that(argv,*a,**k)
    subprocess.run=f
    try: chay("3 OSError khoi chay git",i)
    finally: subprocess.run=that
    assert len(hit)==1
# trong tiến trình con: sitecustomize
def con(ten,i,ma):
    d=Path(tempfile.mkdtemp(dir=goc)); (d/"sitecustomize.py").write_text(textwrap.dedent(ma)); dau=d/"dau"
    cu=T.run
    T.run=lambda s,a,sd=None,env_extra=None: cu(s,a,sd,dict(env_extra or {},PYTHONPATH=str(d),DAU=str(dau)))
    try: chay(ten,i)
    finally: T.run=cu
    assert dau.exists(),"khong trung"
con("3 OSError git trong CLI con","sr1985_n1_dung","""
import subprocess,sys,os
that=subprocess.run
def f(argv,*a,**k):
    if "check-ref-format" in argv:
        subprocess.run=that; open(os.environ["DAU"],"w").close(); raise OSError(24,"EMFILE")
    return that(argv,*a,**k)
subprocess.run=f
""")
for i in ("sr1985_n1_mien_kep","sr1985_n1_mien_sai_neo","sr1985_n1_mien_sai_tac_gia"):
    con("4 EIO doc cmt.json",i,"""
import os
from pathlib import Path
rb=Path.read_bytes
def f(p):
    if p.name=="cmt.json":
        Path.read_bytes=rb; open(os.environ["DAU"],"w").close(); raise OSError(5,"EIO")
    return rb(p)
Path.read_bytes=f
""")

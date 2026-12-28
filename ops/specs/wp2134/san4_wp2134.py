import os,sys,subprocess,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
_a=sys.argv; sys.argv=[_a[0]]
import san_wp2134 as san; t=san.t; g=t.g; git=san.git; sys.argv=_a
ma,kind=sys.argv[1:3]; t.MA["don_rac"]=ma
f=Path(tempfile.mkdtemp(prefix="s4_"))
k,main,src=san.fixture(f); work=main/"work"; ng=f/"ngoai"; ng.mkdir()
b=lambda x:os.fsdecode(x)
muon=work/"muon"; g(f,"clone","-q","--no-local",k.mc,muon)
giu=[str(muon)]; args=[]; sl=f/"sao_luu"; do=[]; dich=src
def ls(r): return subprocess.run([t.GIT_THAT,"ls-remote","--heads",str(r)],env=dict(os.environ,**t.ENV_GIT),capture_output=True).returncode
wt=None
if kind.startswith("h26-"):
    subprocess.run(["rm","-r",str(src)],check=True); g(f,"clone","-q","--no-local",k.mc,src); r=ng/"remote"
    if kind=="h26-link": r.mkdir(); (r/".git").symlink_to(src/".git")
    if kind=="h26-gitfile": r.mkdir(); (r/".git").write_text(f"gitdir: {src}/.git\n")
    if kind=="h26-hauto": (ng/"remote.git").symlink_to(src/".git")
    if kind=="h26-doclap": g(f,"clone","-q","--no-local",k.mc,r)
    args+=["--remote",r]; do=[("remote",lambda:ls(r)==0)]
elif kind.startswith("h26b"):
    ten={"h26b-cach":"lien ","h26b-2028":"li\u2028en","h26b-thuong":"lien"}[kind]
    (src/".git/ghi-chu").write_text("x"); l=ng/ten; l.symlink_to(src/".git/ghi-chu"); giu.append(str(l)); do=[("duong giu",l.exists)]
elif kind in("h27-wtlf","h27-wtff"):
    dich=f/("wt\nx" if kind=="h27-wtlf" else b(b"wt-\xff")); g(main,"worktree","add","-q","--detach",dich)
elif kind=="h27-nhanh": g(main,"branch","n\u2028x")
elif kind=="h27-remote": g(k.mc,"branch","n\u2028x")
elif kind=="h27-tag": g(k.mc,"tag","n\u2028x")
elif kind.startswith("h28"):
    ten=b"wa" if kind.endswith("ascii") else b"w\xff"
    tam=f/b(ten); dich=f/"wt_ascii"; g(main,"worktree","add","-q","--detach",tam); g(main,"worktree","move",tam,dich)
    ad=main/".git/worktrees"/b(ten); print("admin",ad.exists())
    if "moi" in kind: (main/".git/worktrees/w\ufffd").mkdir()
    if "goi" in kind: (dich/"a").write_text("duy nhat\n"); sl=ad/"ban-sao"
    else:
        mk=work/"mk"; mk.mkdir(); (mk/".git").write_bytes(b"gitdir: "+os.fsencode(ad)+b"\n"); (mk/"a").write_text("a\n"); giu.append(str(mk)); do=[("kho muon",lambda:git(mk,"rev-parse","HEAD").returncode==0)]
truoc=[(n,h()) for n,h in do]
t.lam_cu(src)
if dich!=src: t.lam_cu(dich)
z=work/"z_dat"; g(f,"clone","-q","--no-local",k.mc,z); t.lam_cu(z)
keep=f/"keep.txt"; keep.write_bytes(os.fsencode("\n".join(giu)+"\n")); args=["--kho",main,"--sao-luu",sl,"--giu",keep]+args
try: rc,bn,err=k.chay("may",ap=True,rc_mong=None,cho_sap=True,them=args)
except Exception as e: rc,bn,err="?",None,repr(e)
q=[(m["trang_thai"],m["ma"],m["ghi_chu"][-60:],m["ban_va"] and Path(m["ban_va"]).exists()) for m in (bn or {"muc":[]})["muc"] if m["dich"]==str(dich)]
print(f"{kind:14} rc={rc} biennhan={bn is not None} dich_con={dich.exists()} z_con={z.exists()} truoc={truoc} sau={[(n,h()) for n,h in do]} {q!a} err={err.strip()[-160:]!a}")

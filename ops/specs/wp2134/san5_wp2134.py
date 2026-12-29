import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
_a=sys.argv; sys.argv=[_a[0]]
import san_wp2134 as san; t=san.t; g=t.g; git=san.git; sys.argv=_a
ma,kind=sys.argv[1:3]; t.MA["don_rac"]=ma
f=Path(tempfile.mkdtemp(prefix="s5_"))
k,main,src=san.fixture(f); work=main/"work"; ng=f/"ngoai"; ng.mkdir()
subprocess.run(["rm","-r",str(src)],check=True); g(f,"clone","-q","--no-local",k.mc,src)
E=dict(os.environ,**t.ENV_GIT,GIT_ALLOW_PROTOCOL="file",GIT_EDITOR="true")
def G(d,*a,**x): return subprocess.run([t.GIT_THAT,"-C",str(d),*map(str,a)],env=dict(E,**x),capture_output=True)
giu=[]; do=[]; dich=src; sl=f/"sao_luu"; chay_nd=False
muon=work/"muon"; lsr=lambda:G(muon,"ls-remote","origin").returncode==0
if kind.startswith("h29-"):
    if kind=="h29-nolocal": g(f,"clone","-q","--no-local",src,muon)
    if kind=="h29-hardlink": g(f,"clone","-q",src,muon)
    if kind=="h29-file": g(f,"clone","-q",f"file://{src}",muon)
    if kind=="h29-wt": dich=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich); g(f,"clone","-q","--no-local",dich,muon)
    if kind=="h29-doclap": g(f,"clone","-q","--no-local",k.mc,muon)
    if kind=="h29-insteadof": g(f,"clone","-q","--no-local",src,muon); g(muon,"remote","set-url","origin","tat:nguon"); g(muon,"config",f"url.{src.parent}/.insteadOf","tat:")
    if kind=="h29-tuongdoi": g(f,"clone","-q","--no-local",src,muon); g(muon,"remote","set-url","origin","../nguon")
    do=[("origin",lsr)]
    if kind=="h29-hook":
        (src/".git/hooks/pre-commit").write_text("#!/bin/sh\nexit 0\n"); (src/".git/hooks/pre-commit").chmod(0o755); g(f,"clone","-q","--no-local",k.mc,muon); g(muon,"config","core.hooksPath",src/".git/hooks"); do=[("hook",lambda:G(muon,"hook","run","pre-commit").returncode==0)]
    if kind=="h29-submodule":
        g(f,"clone","-q","--no-local",k.mc,muon); print(G(muon,"-c","protocol.file.allow=always","submodule","add",src,"con").stderr[-100:]); do=[("sm",lambda:G(muon/"con","ls-remote","origin").returncode==0)]
    giu.append(str(muon))
elif kind.startswith("h30-"):
    d=src
    if kind=="h30-rebase-wt": dich=d=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich)
    b=G(d,"rev-parse","HEAD").stdout.decode().strip()
    g(d,"checkout","-q","-b","n1"); (d/"b").write_text("b\n"); g(d,"add","b"); g(d,"commit","-qm","n1"); 
    g(d,"checkout","-q","-b","n2",b); (d/"c").write_text("c\n"); g(d,"add","c"); g(d,"commit","-qm","n2"); g(d,"push","-q",k.mc,"n1","n2"); g(d,"checkout","-q","n1")
    (d/"a").write_text("duy-nhat\n")
    if "merge" in kind: r=G(d,"merge","--autostash","--no-commit","--no-ff","n2")
    else: r=G(d,"rebase","-i","--autostash","n2",GIT_SEQUENCE_EDITOR="sed -i 1ibreak")
    if kind=="h30-xong": r=G(d,"rebase","--continue")
    print("git rc",r.returncode,"| status:",G(d,"status","--porcelain").stdout,"| a:",(d/"a").read_text()[:9])
elif kind.startswith("h31-"):
    chay_nd=True; x=work/"loi"; (x/"kin").mkdir(parents=True); os.chmod(x/"kin",0)
elif kind.startswith("h32-"):
    dich=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich); g(main,"worktree","lock","--reason",f".don-rac-thu {dich}" if kind=="h32-sot" else "giu-tay",dich)
truoc=[(n,h()) for n,h in do]
if not chay_nd: t.lam_cu(src)
if dich!=src: t.lam_cu(dich)
z=work/"z_dat"; g(f,"clone","-q","--no-local",k.mc,z); t.lam_cu(z)
if chay_nd: t.lam_cu(src)
keep=f/"keep.txt"; keep.write_text("\n".join(giu)+"\n"); args=["--kho",main,"--sao-luu",sl,"--giu",keep]
try: rc,bn,err=k.chay("may",ap=True,rc_mong=None,cho_sap=True,them=args)
except Exception as e: rc,bn,err="?",None,repr(e)
q=[(m["trang_thai"],m["ma"],m["ghi_chu"][-90:],bool(m["ban_va"])) for m in (bn or {"muc":[]})["muc"] if m["dich"]==str(dich)]
print(f"{kind:14} rc={rc} dich_con={dich.exists()} z_con={z.exists()} truoc={truoc} sau={[(n,h()) for n,h in do]} {q} err={err.strip()[-200:]!a}")

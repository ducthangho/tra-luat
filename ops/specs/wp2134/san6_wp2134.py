import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
_a=sys.argv; sys.argv=[_a[0]]
import san; t=san.t; g=t.g; sys.argv=_a
ma,kind=sys.argv[1:3]; t.MA["don_rac"]=ma
f=Path(tempfile.mkdtemp(prefix="s6_")); os.chmod(f,0o755)
k,main,src=san.fixture(f); work=main/"work"; ng=f/"ngoai"; ng.mkdir()
subprocess.run(["rm","-r",str(src)],check=True); g(f,"clone","-q","--no-local",k.mc,src)
E=dict(os.environ,**t.ENV_GIT,GIT_ALLOW_PROTOCOL="file",GIT_EDITOR="true")
def G(d,*a,**x): return subprocess.run([t.GIT_THAT,"-C",str(d),*map(str,a)],env=dict(E,**x),capture_output=True)
giu=[]; do=[]; dich=src; muon=work/"muon"; sau=lambda:None; them=[]
def lsr(d,u="origin"): return lambda:G(d,"ls-remote",u).returncode==0
def doc_lap(): g(f,"clone","-q","--no-local",k.mc,muon); giu.append(str(muon))
hook="#!/bin/sh\nexit 0\n"
if kind=="h33-khongcham": g(main,"remote","add","ban-sao","work/"+src.name); do=[("remote",lsr(main,"ban-sao"))]
elif kind=="h33-push": doc_lap(); g(muon,"remote","set-url","--push","origin",src); do=[("push",lambda:G(muon,"push","--dry-run","origin","HEAD:refs/heads/thu").returncode==0)]
elif kind=="h33-localhost": doc_lap(); g(muon,"remote","set-url","origin",f"file://localhost{src}"); do=[("origin",lsr(muon))]
elif kind=="h33-hooknhan":
    doc_lap(); (src/"pre-receive").write_text("#!/bin/sh\necho CHAY-HOOK >&2\nexit 0\n"); (src/"pre-receive").chmod(0o755); g(src,"add","."); g(src,"commit","-qm","h"); g(src,"push","-q",k.mc,"HEAD:refs/heads/x_h")
    g(muon,"config","core.hooksPath","../../"+src.name); do=[("hook nhan",lambda:b"CHAY-HOOK" in G(z2,"push",muon,"HEAD:refs/heads/thu-%d"%os.getpid(),"--force").stderr)]
    z2=ng/"z2"; g(f,"clone","-q","--no-local",k.mc,z2)
    dem=[0]
    def hk():
        dem[0]+=1; return b"CHAY-HOOK" in G(z2,"push",muon,f"HEAD:refs/heads/thu{dem[0]}").stderr
    do=[("hook nhan",hk)]
elif kind=="h33-include":
    doc_lap(); (src/"team.gitconfig").write_text("[alias]\n\tthu = version\n"); g(src,"add","."); g(src,"commit","-qm","h"); g(src,"push","-q",k.mc,"HEAD:refs/heads/x_h")
    g(muon,"config","include.path","../../"+src.name+"/team.gitconfig"); do=[("alias",lambda:G(muon,"thu").returncode==0)]
elif kind in ("h33-gitmodules","h33-gitmodules-td"):
    url=str(src)
    soan=ng/"soan"; g(f,"clone","-q","--no-local",k.mc,soan); r=G(soan,"-c","protocol.file.allow=always","submodule","add",src,"con"); assert r.returncode==0,r.stderr
    sieu=work/"sieu.git" if kind.endswith("td") else ng/"sieu.git"
    if kind.endswith("td"): g(soan,"config","-f",".gitmodules","submodule.con.url","../"+src.name)
    g(soan,"commit","-qam","sm"); g(f,"clone","-q","--bare","--no-local",soan,sieu); g(f,"clone","-q","--no-local",sieu,muon); giu.append(str(muon)); giu.append(str(sieu))
    n=[0]
    def sm():
        n[0]+=1; d=ng/f"k{n[0]}"; subprocess.run(["cp","-r",str(muon),str(d)],check=True); return G(d,"-c","protocol.file.allow=always","submodule","update","--init").returncode==0
    do=[("submodule init",sm)]
elif kind=="h33-giuoan": doc_lap(); g(muon,"remote","set-url","origin",src); g(muon,"config",f"url.{k.mc}.insteadOf",src); do=[("origin",lsr(muon))]
elif kind in ("h36-safe","h36-maint","h36-recent"): doc_lap(); g(muon,"config",{"h36-safe":"safe.directory","h36-maint":"maintenance.repo","h36-recent":"gui.recentrepo"}[kind],src); do=[("origin",lsr(muon))]
elif kind=="h36-lenh":
    doc_lap(); (src/"x.sh").write_text(hook); (src/"x.sh").chmod(0o755); g(src,"add","."); g(src,"commit","-qm","h"); g(src,"push","-q",k.mc,"HEAD:refs/heads/x_h"); g(muon,"config","alias.thu",f"!{src}/x.sh a"); do=[("lenh",lambda:G(muon,"thu").returncode==0)]
elif kind in ("h36-reftable","h36-cauhinhhong","h36-khogay"):
    doc_lap(); hong=work/"hong"; g(f,"init","-q",hong)
    if kind=="h36-cauhinhhong": (hong/".git/config").write_text("[hong\n")
    elif kind=="h36-khogay": (hong/".git/HEAD").unlink()
    else: g(hong,"config","core.repositoryformatversion","99")
    giu.append(str(hong)); do=[("origin",lsr(muon))]
elif kind in ("h34-admin","h34-config","h34-doichung"):
    cha=work/"thuong"; cha.mkdir(); m=cha/"muon"
    if kind=="h34-admin": g(f,"clone","-q","--no-local","--separate-git-dir",ng/"admin",src,m); kin=ng/"admin"
    else: g(f,"clone","-q","--no-local",src,m); kin=m/".git/config"
    do=[("origin",lsr(m))]; giu.append(str(cha))
    if kind!="h34-doichung": them=[kin]
elif kind=="h34-goc": gg=f/"goc2"; gg.mkdir(); them=[gg]
elif kind.startswith("h35-"):
    dich=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich); ly={"cach":" .don-rac-thu ","tab":"\t.don-rac-thu\t","dung":".don-rac-thu","khac":"giu-tay","muon":" .don-rac-thu "}[kind[4:]]
    if kind=="h35-muon": g(f,"clone","-q","--no-local",dich,muon); giu.append(str(muon))
    g(main,"worktree","lock","--reason",ly,dich); do=[("khoa",lambda:list((main/".git/worktrees").glob("wt_cu*/locked"))!=[] )]
if kind.startswith("h37-"):
    (src/"bin").mkdir(); (src/"bin/kiem").write_text(hook); (src/"bin/kiem").chmod(0o755); g(src,"add","."); g(src,"commit","-qm","h"); g(src,"push","-q",k.mc,"HEAD:refs/heads/x_h"); g(main,"config","alias.kiem",f"!./work/{src.name}/bin/kiem --local"); do=[("alias",lambda:G(main,"kiem").returncode==0)]
elif kind=="h39-hauto":
    dich=work/(src.name+".git"); os.rename(src,dich); nen=work/src.name; g(f,"clone","-q","--no-local",k.mc,nen); giu.append(str(nen)); doc_lap(); g(muon,"remote","set-url","origin",nen); do=[("origin",lsr(muon))]
elif kind=="h40-fifo": doc_lap(); os.mkfifo(muon/".gitmodules"); do=[("origin",lsr(muon))]
elif kind=="h41-canhbao":
    dich=work/"a_wt"; g(main,"worktree","add","-q","--detach",dich); g(main,"worktree","lock","--reason","giu-tay",dich); hong=work/"y_hong"; g(f,"init","-q",hong); (hong/".git/config").write_text("[hong\n"); t.lam_cu(hong)
elif kind in ("h42-doclap","h42-muon"):
    dich=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich)
    if kind=="h42-muon": g(f,"clone","-q","--no-local",dich,muon); giu.append(str(muon))
    g(main,"worktree","lock","--reason",f".don-rac-thu {dich}",dich); do=[("khoa",lambda:list((main/".git/worktrees").glob("wt_cu*/locked"))!=[])]
truoc=[(n,h()) for n,h in do]
quyen=[(x,x.stat().st_mode) for x in them]
src.exists() and t.lam_cu(src); dich!=src and t.lam_cu(dich)
z=work/"z_dat"; g(f,"clone","-q","--no-local",k.mc,z); t.lam_cu(z)
keep=f/"keep.txt"; keep.write_text("\n".join(giu)+"\n"); args=["--kho",main,"--sao-luu",f/"sao_luu","--giu",keep]
if kind=="h34-goc": args+=["--goc-clone",work,"--goc-clone",them[0]]
for x,_ in quyen: os.chmod(x,0o111 if x.is_dir() and kind=="h34-goc" else 0)
try: rc,bn,err=k.chay("may",ap=True,rc_mong=None,cho_sap=True,them=args)
except Exception as e: rc,bn,err="?",None,repr(e)
for x,q in quyen: os.chmod(x,q)
q=[(m["trang_thai"],m["ma"],m["ghi_chu"][-80:]) for m in (bn or {"muc":[]})["muc"] if m["dich"]==str(dich)]
print(f"{kind:17} rc={rc} bn={bn is not None} dich_con={dich.exists()} z_con={z.exists()} truoc={truoc} sau={[(n,h()) for n,h in do]} {q} err={err.strip()[-160:]!a}")

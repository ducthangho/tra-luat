"""Dữ liệu nằm trong chính thư mục sắp gỡ, ở bố trí thông thường.
Chạy: PYTHONPATH=<cây>/ops python3 -B san7_wp2141.py <cây>/ops/don_rac.py <bố trí>[-wt] (cần san_wp2134.py cùng thư mục).
Cột `mat` chỉ nói chuỗi mốc (DUY-NHAT, hay đích liên kết ở `lk-*`) có đọc lại được từ gói sao lưu không; bố trí không có chuỗi mốc luôn in MAT."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
_a=sys.argv; sys.argv=[_a[0]]
import san_wp2134 as san; t=san.t; g=t.g; sys.argv=_a
ma,kind=sys.argv[1:3]; t.MA["don_rac"]=ma
f=Path(tempfile.mkdtemp(prefix="s7_")); k,main,src=san.fixture(f); work=main/"work"
subprocess.run(["rm","-r",str(src)],check=True); g(f,"clone","-q","--no-local",k.mc,src)
E=dict(os.environ,**t.ENV_GIT,GIT_EDITOR="true",GIT_ALLOW_PROTOCOL="file")
def G(d,*a): return subprocess.run([t.GIT_THAT,"-C",str(d),*map(str,a)],env=E,capture_output=True)
wt=kind.endswith("-wt"); dich=src; k0=kind.removesuffix("-wt")
if wt: dich=f/"wt_cu"; g(main,"worktree","add","-q","--detach",dich)
tep=next(x for x in sorted(dich.iterdir()) if x.is_file() and x.name!=".git"); DN="DUY-NHAT\n"
def con(d): g(f,"init","-q",d); (d/"x").write_text(DN); g(d,"add","."); g(d,"commit","-qm","duy-nhat"); (d/"x").write_text(DN); g(d,"rm","-q","x"); g(d,"commit","-qm","xoa")
if k0=="stash": tep.write_text(DN); g(dich,"stash")
elif k0=="stash-u": (dich/"moi").write_text(DN); g(dich,"stash","-u")
elif k0=="long": con(dich/"con")
elif k0=="long-ignored": (dich/".git/info").is_dir() and (dich/".git/info/exclude").write_text("con/\n"); con(dich/"con")
elif k0=="submodule":
    r=f/"kho_con"; g(f,"init","-q",r); (r/"y").write_text("y\n"); g(r,"add","."); g(r,"commit","-qm","y"); x=G(dich,"-c","protocol.file.allow=always","submodule","add",r,"con"); assert x.returncode==0,x.stderr
    g(dich,"commit","-qm","sm"); g(dich,"push","-q",k.mc,"HEAD:refs/heads/x_sm"); (dich/"con/y").write_text(DN); g(dich/"con","commit","-qam","dn"); g(dich/"con","checkout","-q","HEAD~1")
elif k0=="wt-gan": g(dich,"worktree","add","-q","--detach",f/"wt_xa"); (f/"wt_xa/n").write_text(DN); g(f/"wt_xa","add","n"); g(f/"wt_xa","commit","-qm","dn"); g(f/"wt_xa","rm","-q","n"); g(f/"wt_xa","commit","-qm","x")
elif k0=="wt-cu": g(dich,"worktree","add","-q","--detach",f/"wt_xa"); subprocess.run(["rm","-r",str(f/"wt_xa")])
elif k0=="nhanh": g(dich,"checkout","-q","-b","rieng"); tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"checkout","-q","--detach","origin/HEAD")
elif k0=="tag": tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"tag","rieng"); g(dich,"reset","-q","--hard","HEAD~1")
elif k0=="detached": g(dich,"checkout","-q","--detach"); tep.write_text(DN); g(dich,"commit","-qam","dn")
elif k0=="reflog": tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"reset","-q","--hard","HEAD~1")
elif k0=="ita": (dich/"moi").write_text(DN); g(dich,"add","-N","moi")
elif k0=="sua": tep.write_text(DN)
elif k0=="moi": (dich/"d").mkdir(); (dich/"d/moi").write_text(DN)
elif k0=="ignored": (dich/".git/info/exclude").write_text("*.env\n"); (dich/"a.env").write_text(DN)
elif k0=="xungdot":
    g(dich,"checkout","-q","-b","n1"); tep.write_text("1\n"); g(dich,"commit","-qam","1"); a=g(dich,"rev-parse","HEAD").strip(); g(dich,"push","-q",k.mc,"HEAD:refs/heads/x_1"); g(dich,"reset","-q","--hard","HEAD~1"); tep.write_text("2\n"); g(dich,"commit","-qam","2"); g(dich,"push","-q",k.mc,"HEAD:refs/heads/x_2"); G(dich,"merge",a); tep.write_text(DN)
elif k0=="exec": tep.chmod(0o755)
elif k0=="lk-ngoai": (dich/"lk").symlink_to(f/"mc.git" if (f/"mc.git").exists() else main)
elif k0=="lk-td": (dich/"lk").symlink_to("../..")
elif k0=="lk-trong": (dich/"lk").symlink_to("a")
elif k0=="orig-moi": tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"reset","-q","--hard","HEAD~1"); g(dich,"reset","-q","--hard","HEAD")
elif k0=="fetch-head": r=f/"khac"; g(f,"clone","-q",k.mc,r); (r/tep.name).write_text(DN); g(r,"commit","-qam","dn"); g(dich,"fetch","-q","--refmap=",r,"HEAD"); subprocess.run(["rm","-r",str(r)],check=True)
elif k0 in ("rerere","merge-msg","squash","bisect","pick"):
    g(dich,"checkout","-q","--detach"); goc_=g(dich,"rev-parse","HEAD").strip(); tep.write_text("1\n"); g(dich,"commit","-qam","1"); a1=g(dich,"rev-parse","HEAD").strip(); g(dich,"reset","-q","--hard",goc_); tep.write_text("2\n" if k0=="rerere" else "1\n"); g(dich,"commit","-qam","2"); g(dich,"push","-q",k.mc,f"{a1}:refs/heads/x_1","HEAD:refs/heads/x_2")
    if k0=="rerere": g(dich,"config","rerere.enabled","true"); G(dich,"merge",a1); tep.write_text(DN); g(dich,"rerere"); g(dich,"merge","--abort"); print("postimage",[x.read_text() for x in Path(dich if not wt else main).glob(".git/rr-cache/*/postimage")],file=sys.stderr)
    elif k0=="merge-msg": print(G(dich,"merge","--no-ff","--no-commit","-m",DN,a1))
    elif k0=="squash": print(G(dich,"merge","--squash",a1))
    elif k0=="pick": print(G(dich,"cherry-pick",a1))
    else: g(dich,"bisect","start")
elif k0=="refwt": tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"update-ref","refs/worktree/giu","HEAD"); g(dich,"reset","-q","--hard","HEAD~1")
elif k0=="idx-hong": (Path(g(dich,"rev-parse","--absolute-git-dir").strip())/"index").write_bytes(b"x")
elif k0=="head-hong": (Path(g(dich,"rev-parse","--absolute-git-dir").strip())/"HEAD").write_bytes(b"")
elif k0=="ten": g(main,"worktree","move",dich,moi_:=f/'bản "thử"'); dich=moi_
elif k0 in ("rewritten","refbisect"): tep.write_text(DN); g(dich,"commit","-qam","dn"); g(dich,"update-ref",{"rewritten":"refs/rewritten/giu","refbisect":"refs/bisect/giu"}[k0],"HEAD"); g(dich,"reset","-q","--hard","HEAD~1")
elif k0=="nhap": ed=f/"ed.sh"; ed.write_text("#!/bin/sh\necho DUY-NHAT > \"$1\"; exit 1\n"); ed.chmod(0o755); subprocess.run([t.GIT_THAT,"-C",str(dich),"commit","--allow-empty","--edit"],env=dict(E,GIT_EDITOR=str(ed)),capture_output=True); print(Path(g(dich,"rev-parse","--absolute-git-dir").strip(),"COMMIT_EDITMSG").read_text(),file=sys.stderr)
elif k0=="doi-cho": goc_x=tep.read_text(); tep.write_text(DN); g(dich,"add",tep.name); tep.write_text(goc_x); gd_=Path(g(dich,"rev-parse","--absolute-git-dir").strip()); dich.rename(f/"wt_moi"); os.utime(gd_/"gitdir",(1,1))
elif k0=="partial": g(k.mc,"config","uploadpack.allowFilter","true"); subprocess.run(["rm","-r",str(dich)],check=True); g(f,"clone","-q","--filter=blob:none","file://"+str(k.mc),dich)
elif k0=="kho-gd": gd_=Path(g(dich,"rev-parse","--absolute-git-dir").strip()); r=f/"r"; con(r); g(f,"clone","-q","--bare",r,gd_/".git"); subprocess.run(["rm","-r",str(r)],check=True)
elif k0=="sach": pass
else: raise SystemExit("?")
def quet(d):
    r=b""
    for x in Path(d).rglob("*"):
        if x.is_file() and not x.is_symlink(): b=x.read_bytes(); r+=b; 
        if x.name.endswith(".tar.gz"):
            import tarfile
            with tarfile.open(x) as z: r+=b"".join(z.extractfile(m).read() if m.isfile() else m.linkname.encode() for m in z if m.isfile() or m.issym())
    return r
if k0.startswith("lk-"): DN=os.readlink(dich/"lk")
t.lam_cu(src); dich!=src and dich.exists() and t.lam_cu(dich); sl=f/"sao_luu"
try: rc,bn,err=k.chay("may",ap=True,rc_mong=None,cho_sap=True,them=["--kho",main,"--sao-luu",sl])
except Exception as e: rc,bn,err="?",None,repr(e)
q=[(m["trang_thai"],m["ma"],m["ghi_chu"][-90:]) for m in (bn or {"muc":[]})["muc"] if m["dich"]==str(dich)]
con_=dich.exists(); mat="-" if con_ else ("KHONG" if DN.encode().strip() in quet(sl) else "MAT")
if k0=="doi-cho": con_=gd_.exists(); mat="gitdir con" if con_ else "gitdir MAT"
print(f"{kind:16} rc={rc} con={con_} mat={mat} {q} {err.strip()[-150:]!a}")

import gzip,base64,hashlib,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S=Path("../win-test9"); W=r"C:\tl-win\session_015GtxraFkPSaDHtQF83oYdM\wt11"; CH=600000
R=os.path.expanduser("~/.dkmt/bin/dkmt-router")
def goi(t,ten,d):
    Path(ten+".json").write_text(json.dumps(d)); r=subprocess.run([R,"call",t,"--device","Desktop","--args-file",ten+".json"],capture_output=True,text=True); return ten,r.returncode,(r.stdout+r.stderr)[-200:]
H={}; up=[]
for f in sorted(S.iterdir()):
    b=f.read_bytes(); H[f.name]=hashlib.sha256(b).hexdigest(); s=base64.b64encode(gzip.compress(b,9)).decode()
    for i in range(0,len(s),CH): up.append((f"{f.name}_{i//CH:02d}.b64",s[i:i+CH]))
T=r'''import gzip,base64,hashlib,subprocess,time,sys,re,glob,os
from pathlib import Path
W=Path(r"@W@"); K=Path(r"C:\tl-win\KHOA.txt"); SID="session_015GtxraFkPSaDHtQF83oYdM"; H=@H@
f=lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(t)); u=lambda: f(time.time()); BD=time.time()
doc=lambda: K.read_text("utf-8-sig","replace").strip() if K.exists() else ""
dong=lambda: SID+"\t"+f(BD)+"\t"+f(BD+1200)+"\tWindows 1874 r3\t"+u()
def nhip():
    if not doc().startswith(SID+"\t"): print("MAT KHOA",doc()); sys.exit(4)
    K.write_text(dong(),"utf-8")
def cong(): return sorted({l.split()[-1] for l in subprocess.run(["netstat","-ano","-p","TCP"],capture_output=True,text=True).stdout.splitlines() if ":18765 " in l and "LISTENING" in l})
if doc(): print("KHOA BAN",doc()); print("XONG"); sys.exit(3)
K.write_text(dong(),"utf-8")
def chay(ten,lenh,han,het):
    nhip(); t=time.time()
    try: r=subprocess.run(lenh,capture_output=True,timeout=han,cwd=W,stdin=subprocess.DEVNULL); rc,o=r.returncode,(r.stdout+r.stderr).decode("utf-8","replace")
    except subprocess.TimeoutExpired as e: rc,o="QUA HAN",(e.stdout or b"").decode("utf-8","replace")
    (W/(ten+".log")).write_text(o,"utf-8")
    print(u(),ten,"rc",rc,round(time.time()-t,1),"s",[l for l in o.splitlines() if l.startswith("test result") or l.endswith("FAILED")],flush=True)
    if het: print(o[-3500:],flush=True)
try:
    for p,h in H.items():
        b=gzip.decompress(base64.b64decode("".join(x.read_text() for x in sorted(W.glob(p+"_*.b64"))))); assert hashlib.sha256(b).hexdigest()==h,p
        (W/p).write_bytes(b)
    print("bam khop",len(H),"| 18765 truoc",cong(),flush=True)
    for i in (1,2,3): chay(f"bo-{i}",[str(W/"wp1874-r3-test.exe")],150,False)
    for m in ("bo-dat-quyen","bo-thu-lai"): chay(m,[str(W/f"dotbien-1874-g16-{m}.exe"),"g16"],90,True)
    dc=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\npm-cache\_npx\*\node_modules\@wonderwhy-er\desktop-commander\dist\index.js"))
    print("dc-entry",len(dc),flush=True)
    chay("tach-roi",[sys.executable,"-X","utf8",str(W/"thu-tach-roi.py"),"--hostd",str(W/"dkmt-hostd.exe"),"--dc-entry",dc[0],"--cong","19101"],480,True)
    print("18765 sau",cong(),flush=True)
finally:
    if doc().startswith(SID+"\t"): K.write_text("","utf-8"); print("khoa da nha")
    print("XONG",flush=True)
'''.replace("@W@",W).replace("@H@",repr(H))
compile(T,"t","exec"); up.append(("t.py",T))
print(goi("create_directory","mk",{"path":W})[:2])
with ThreadPoolExecutor(4) as ex: kq=list(ex.map(lambda x:goi("write_file","u_"+x[0],{"path":W+"\\"+x[0],"content":x[1],"mode":"rewrite"}),up))
bad=[k for k in kq if k[1]]; print(len(kq),"tep, loi",bad)
if not bad: print(goi("start_process","chay",{"command":f"Start-Process python -WindowStyle Hidden -ArgumentList '-X','utf8','-u','{W}\\t.py' -RedirectStandardOutput '{W}\\kq.txt' -RedirectStandardError '{W}\\loi.txt'; Start-Sleep 12; Get-Content '{W}\\kq.txt' -Encoding utf8; Get-Content '{W}\\loi.txt'","timeout_ms":30000}))

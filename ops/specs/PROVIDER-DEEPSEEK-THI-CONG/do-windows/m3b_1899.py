"""#1899 M3: chay not luot HEAD bi may khoi dong lai cat ngang (09:47Z 25-12-2026), roi so rieng t131 xen ke BASE/HEAD.
Dung: python m3b_1899.py  |  che do con: --pk <cay> <phan> <tong>"""
import importlib.util,json,os,re,subprocess,sys,tempfile,threading,time
from pathlib import Path
SID="session_015GtxraFkPSaDHtQF83oYdM"; G=Path(r"C:\tl-win"); W=G/SID/"m3-1899"; OUT=W/"out"; KH=G/"KHOA.txt"; VIEC="#1899 PR 1917 M3 chay not luot HEAD"
GIU=("wp1315_","wp1350_","t40_","t125_")   # do o CA nen: giu ket qua da do; moi ca do khac chay lai
T131="t131_S8_tam_tran_bound_tru_1_bound_bound_cong_1_va_deadline"
def xong(loai):
    k=set()
    if loai=="pk":
        for i in range(5):
            for d in (OUT/f"HEAD-packet{i}.log").read_text("utf-8","replace").splitlines():
                m=re.match(r'^@@\{"id": "([^"]+)", "ket_qua": "(\w+)".*\}$',d)
                if m and (m[2]!="failed" or m[1].startswith(GIU)): k.add(m[1])
    else:
        for i,v in re.findall(r"^<<< ra (\S+) \S+ (QUA|DO|BO_QUA)",(OUT/"HEAD-lease.log").read_text("utf-8","replace"),re.M):
            if v!="DO" or i.startswith(GIU): k.add(i)
    return k
def nap(p,ten):
    sys.path.insert(0,str(p.parent)); sys.argv=[str(p)]
    s=importlib.util.spec_from_file_location(ten,p); m=importlib.util.module_from_spec(s); sys.modules[ten]=m; s.loader.exec_module(m); return m
if len(sys.argv)>1 and sys.argv[1]=="--pk":   # cung bo loc CASES va cach goi nhu mot_bo() cua m3_1899.py
    cay,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.chdir(cay); m=nap(Path(cay,".claude/dev/packet_loop_test.py").resolve(),"packet_loop_test")
    m.CASES=[(n,f) for n,f in m.CASES if (not n.startswith("wp1174_") or n in m.WP1174_BOTH) and n not in m._WP1303_LINUX_CASES]
    da=xong("pk"); ds=[n for n,_ in m.CASES if n not in da][a::b]
    with tempfile.TemporaryDirectory(prefix="pl_",ignore_cleanup_errors=True) as td:
        for n in ds:
            t=time.time(); kq,ct="passed",""
            try: v=m.chay_suite(m.CANONICAL,Path(td)/"b",{n})[n]
            except BaseException as e: v=f"{type(e).__name__}: {e}"
            if isinstance(v,m.BoQua): kq,ct="skipped",str(v)
            elif v is not None: kq,ct="failed",str(v) or type(v).__name__
            print("@@"+json.dumps(dict(id=n,ket_qua=kq,chi_tiet=ct[:400],giay=round(time.time()-t,1))),flush=True)
    print("@@"+json.dumps(dict(tron=len(ds),tong_ca=len(m.CASES))),flush=True); sys.exit(0)
if len(sys.argv)>1 and sys.argv[1]=="--ds-lease":
    cay,ra=sys.argv[2:4]; os.chdir(cay); m=nap(Path(cay,"ops/lease_publish_test.py").resolve(),"lease_publish_test"); da=xong("ls")
    Path(ra).write_text(json.dumps([[f.__name__ for f in m.CA],[f.__name__ for f in m.CA if f.__name__ not in da]]),"utf-8"); sys.exit(0)
utc=lambda t=0: time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(time.time()+t))
def log(*a): print(utc(),*a,flush=True)
doc=lambda: KH.read_bytes().decode("utf-8-sig","replace").strip("\x00\r\n ") if KH.exists() else ""
cho=time.time()+7200; k0=None
while (k:=doc()):   # chi vao khi khoa TRONG; khoa qua han thi khong tu tiep nhan
    if k!=k0: log("doi khoa",k.replace("\t"," ")[:150]); k0=k
    if time.time()>cho: log("HET GIO DOI KHOA"); sys.exit(4)
    time.sleep(10)
BD=utc()
def ghi(): KH.write_bytes(f"{SID}\t{BD}\t{utc(6600)}\t{VIEC}\t{utc()}".encode())
ghi(); time.sleep(2)
if not doc().startswith(SID): log("phien khac vua lay khoa, dung"); sys.exit(5)
log("da lay khoa"); het=threading.Event()
def tim():
    while not het.wait(600):
        if doc().startswith(SID): ghi()
        else: log("KHOA KHONG CON LA CUA PHIEN NAY")
threading.Thread(target=tim,daemon=True).start()
def goi(n,lenh,ten,han=7200):
    tmp=W/f"t-{ten}"; tmp.mkdir(exist_ok=True)
    env=dict(os.environ,PYTHONUTF8="1",PYTHONIOENCODING="utf-8",PYTHONDONTWRITEBYTECODE="1",TMP=str(tmp),TEMP=str(tmp),TMPDIR=str(tmp))
    with open(OUT/f"{ten}.log","ab") as f:
        try: return subprocess.run([sys.executable,"-X","utf8","-B","-u",*lenh],cwd=W/f"cay-{n}",env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,timeout=han).returncode
        except subprocess.TimeoutExpired: return "QUA_HAN"
def lease(ds,i):
    for x in ds: goi("HEAD",["ops/lease_publish_test.py","--chi-ca="+x],f"HEAD2-lease{i}",2400)
    log("lease",i,"xong",len(ds))
def pk(i): log("packet",i,"rc",goi("HEAD",[str(Path(__file__).resolve()),"--pk",str(W/"cay-HEAD"),str(i),"4"],f"HEAD2-packet{i}"))
try:
    goi("HEAD",[str(Path(__file__).resolve()),"--ds-lease",str(W/"cay-HEAD"),str(OUT/"ds-lease.json")],"ds-lease")
    tat,con=json.loads((OUT/"ds-lease.json").read_text("utf-8")); con=[x for x in con if x!=T131]; log("lease can chay",len(con),"trong",len(tat))
    ts=[threading.Thread(target=lease,args=(con[i::2],i)) for i in range(2)]+[threading.Thread(target=pk,args=(i,)) for i in range(4)]
    [t.start() for t in ts]; [t.join() for t in ts]
    for i in range(5):   # khong tai khac: xen ke hai ben
        for n in ("BASE","HEAD"): log("t131",n,i,"rc",goi(n,["ops/lease_publish_test.py","--chi-ca="+T131],f"T131-{n}",600))
    for n in ("BASE","HEAD"): log(n,"cay sau",subprocess.run(["git","-C",str(W/f"cay-{n}"),"status","--porcelain"],capture_output=True,text=True).stdout.split())
    log("DA CHAY NOT XONG")
except Exception as e: log("LOI",type(e).__name__,e)
finally:
    het.set()
    if doc().startswith(SID): KH.write_bytes(b""); log("khoa da nha")

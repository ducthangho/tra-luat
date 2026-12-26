"""#1919 + #1920 M3 (ADR-0060): mot lenh, chung mot nen; lease do tren H1920, packet do tren H1919. Theo m3_1899.py. Dung: python m3_1919_1920.py | che do con: --bo <cay> <manh>"""
import calendar,importlib.util,json,os,platform,re,shutil,subprocess,sys,tempfile,threading,time,urllib.request
from pathlib import Path
SID="session_015Gtxrc7eYECxRBWkysdj3j"; G=Path(r"C:\tl-win"); W=Path(r"F:\tl-win")/SID/"m3"; KH=G/"KHOA.txt"; VIEC="#1919 #1920 M3 cap nen/ung vien"
B="c404dd5c7673b923dd0a7e37f5acb8da66468a68"; H9="b8bdc43611c87b0477e72273818f2bff722e1b14"; H20="c7ba0c5e7630b658828717630045f1e996e1fb12"
WS={"H1919":{".claude/dev/packet_loop_test.py"},"H1920":{"ops/lease_publish_test.py"}}; MANH=4
def mot_bo(cay,loc):
    # packet_loop_test: dung bo loc CASES nhu main() cua chinh tep, chay phan nen (khong dot bien; phan ay do CI do)
    os.chdir(cay); p=Path(cay,".claude/dev/packet_loop_test.py").resolve(); sys.path.insert(0,str(p.parent)); sys.argv=[str(p)]
    s=importlib.util.spec_from_file_location("packet_loop_test",p); m=importlib.util.module_from_spec(s); sys.modules["packet_loop_test"]=m; s.loader.exec_module(m)
    hdh=platform.system(); ap=m.WP1174_REQUIRED-{"wp1174_windows_claim_rejected"} if hdh=="Linux" else m.WP1174_BOTH
    m.CASES=[(n,f) for n,f in m.CASES if (not n.startswith("wp1174_") or n in ap) and (hdh=="Linux" or n not in m._WP1303_LINUX_CASES)]
    ds=[n for n,_ in m.CASES]; ds=ds[int(loc[0])::MANH] if loc[:1].isdigit() else [n for n in ds if n.startswith(loc)]   # loc la so manh 0..4 hoac tien to ten ca
    with tempfile.TemporaryDirectory(prefix="pl_",ignore_cleanup_errors=True) as td:
        for n in ds:
            t=time.time(); kq,ct="passed",""
            try: v=m.chay_suite(m.CANONICAL,Path(td)/"b",{n})[n]
            except BaseException as e: v=f"{type(e).__name__}: {e}"
            if isinstance(v,m.BoQua): kq,ct="skipped",str(v)
            elif v is not None: kq,ct="failed",str(v) or type(v).__name__
            print("@@"+json.dumps(dict(id=n,ket_qua=kq,chi_tiet=ct[:400],giay=round(time.time()-t,1))),flush=True)
    print("@@"+json.dumps(dict(tron=len(ds),khac_nhau=len(set(ds)))),flush=True)
if len(sys.argv)>2 and sys.argv[1]=="--bo": mot_bo(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else ""); sys.exit(0)
def dat_proxy():
    p=urllib.request.getproxies_registry() if os.name=="nt" else {}
    for k,v in (("HTTP_PROXY",p.get("http")),("HTTPS_PROXY",p.get("https") or p.get("http"))):
        if v and not os.environ.get(k): os.environ[k]=v if "://" in v else "http://"+v
    if p: os.environ.setdefault("NO_PROXY","localhost,127.0.0.1,::1")
def utc(t=0): return time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(time.time()+t))
def log(*a): print(utc(),*a,flush=True)
def doc(): return KH.read_bytes().decode("utf-8-sig","replace").strip("\x00\r\n ") if KH.exists() else ""
def giay(s): return calendar.timegm(time.strptime(s[:19],"%Y-%m-%dT%H:%M:%S"))
def py():
    c="Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | % { $_.ProcessId.ToString()+'|'+$_.CreationDate.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')+'|'+$_.CommandLine }"
    o=subprocess.run(["powershell","-NoProfile","-Command",c],capture_output=True,text=True,encoding="utf-8",errors="replace"); assert o.returncode==0,o.stderr
    return [x.split("|",2) for x in o.stdout.splitlines() if x.count("|")>=2]
W.mkdir(parents=True,exist_ok=True); OUT=W/"out"; OUT.mkdir(exist_ok=True)
goc_env=dict(os.environ); dat_proxy()
trong=lambda: round(shutil.disk_usage("F:\\").free/1e9,2)
def git(*a,kt=True):
    o=subprocess.run(["git","-c","core.longpaths=true",*map(str,a)],capture_output=True,text=True,encoding="utf-8",errors="replace",stdin=subprocess.DEVNULL)
    if kt and o.returncode: raise RuntimeError(f"git {a[:4]} rc={o.returncode} {o.stderr[-300:]}")
    return o.stdout.strip()
cay={"BASE":W/"cay-B","H1919":W/"cay-9","H1920":W/"cay-20"}; SHA={"BASE":B,"H1919":H9,"H1920":H20}; log("trong GB",trong())
for n,sha in SHA.items():   # clone that, khong worktree: ca void_* can .git la thu muc
    c=cay[n]
    if not (c/".git").is_dir():
        nguon=str(W.parent/("rv-1920" if n=="H1920" else "rv-1919"))
        git("clone","-q","--no-checkout",nguon,c); git("-C",c,"remote","set-url","origin","https://github.com/ducthangho/tra-luat.git")
        for k,v in (("core.abbrev","7"),("core.longpaths","true"),("core.autocrlf","false"),("core.eol","lf")): git("-C",c,"config",k,v)
    git("-C",c,"fetch","-q","origin","+refs/heads/*:refs/remotes/origin/*"); git("-C",c,"checkout","-q","--detach",sha)
    log(n,"sha",git("-C",c,"rev-parse","HEAD"),"tree",git("-C",c,"rev-parse","HEAD^{tree}"),"ban",git("-C",c,"status","--porcelain").split(),"trong GB",trong())
for n in WS:
    doi=set(git("-C",cay[n],"diff","--name-only",B,SHA[n]).split()); cha=git("-C",cay[n],"rev-parse",SHA[n]+"^"); log(n,"cha dung",cha==B,"dung write set",doi==WS[n])
    if cha!=B or doi!=WS[n]: log("DUNG: ung vien sai"); sys.exit(4)
log("python",sys.version.split()[0],sys.platform,git("--version"))
if trong()<2.5: log("DUNG: dia thieu"); sys.exit(6)
het=time.time()+18000
while True:
    cu=doc()
    if not cu:
        p0=[(p[0],p[1]) for p in py()]
        if doc(): log("khoa vua co phien khac lay, doi tiep"); time.sleep(15); continue
        BD=utc(); KH.write_bytes(f"{SID}\t{BD}\t{utc(6600)}\t{VIEC}\t{utc()}".encode()); time.sleep(3)
        if doc().startswith(SID): log("tai:",p0); break
        log("ghi khoa bi de, doi tiep"); continue
    f=cu.split("\t")
    try: bd=giay(f[1]); han=giay(f[2]) if len(f)>=4 else bd+7200
    except Exception: bd=0; han=float("inf")   # khong doc duoc thi coi nhu con hieu luc
    if f[0]==SID: log("KHOA LA CUA PHIEN NAY, khong chay chong",cu); sys.exit(3)
    if time.time()>han:
        song=[p for p in py() if giay(p[1])>bd and "mcp" not in p[2].lower() and int(p[0])!=os.getpid()]
        if not song:
            with open(G/"do-luong.csv","a",encoding="utf-8") as h: h.write(f"{utc()},{SID},1919+1920,,tiep-nhan-khoa,,,,,,,,may=DESKTOP khoa cu {f[0]} {f[1]} ly do (a)/(b) qua han\n")
            break
    if time.time()>het: log("HET GIO DOI KHOA",cu); sys.exit(4)
    log("doi khoa",f[0],f[2] if len(f)>2 else ""); time.sleep(30)
if cu:
    if doc()!=cu: log("KHOA VUA DOI, dung"); sys.exit(5)
    BD=utc()
def ghi(): KH.write_bytes(f"{SID}\t{BD}\t{utc(6600)}\t{VIEC}\t{utc()}".encode())
ghi(); log("da lay khoa"); xong=threading.Event()
def tim():
    while not xong.wait(600):
        if doc().startswith(SID): ghi()
        else: log("KHOA KHONG CON LA CUA PHIEN NAY")
threading.Thread(target=tim,daemon=True).start()
kq={"BASE":{},"HEAD":{}}; ct={}; tronven={}
def chay(n,bo):
    nc=n if n=="BASE" else ("H1920" if bo=="lease" else "H1919"); c=cay[nc]; tmp=W/f"t-{n[0]}{bo[0]}{bo[-1]}"; tmp.mkdir(exist_ok=True); lg=OUT/f"{n}-{bo}.log"; t=time.time()
    env=dict(goc_env,PYTHONUTF8="1",PYTHONIOENCODING="utf-8",PYTHONDONTWRITEBYTECODE="1",TMP=str(tmp),TEMP=str(tmp),TMPDIR=str(tmp))
    lenh=[sys.executable,"-X","utf8","-B","-u"]+(["ops/lease_publish_test.py"] if bo=="lease" else [str(Path(__file__).resolve()),"--bo",str(c),bo[-1]])
    with open(lg,"wb") as f:
        try: rc=subprocess.run(lenh,cwd=c,env=env,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,timeout=7200).returncode
        except subprocess.TimeoutExpired: rc="QUA_HAN"
    nd=lg.read_text("utf-8","replace"); ca={}; tron=False
    if bo=="lease":
        vao=re.findall(r"^>>> vao (\S+)",nd,re.M)
        for i,v in re.findall(r"^<<< ra (\S+) \S+ (QUA|DO|BO_QUA)",nd,re.M): ca["lease::"+i]={"QUA":"passed","DO":"failed","BO_QUA":"skipped"}[v]
        for i,l in re.findall(r"^!!! do (\S+) (.*)$",nd,re.M): ct[n,"lease::"+i]=l[:400]
        tron=bool(re.search(r"^lease_publish: \d+/\d+",nd,re.M)) and len(vao)==len(ca)
    else:
        for d in nd.splitlines():
            if d.startswith("@@"):
                x=json.loads(d[2:])
                if "tron" in x: tron=x["tron"]==len(ca)
                else: ca["packet::"+x["id"]]=x["ket_qua"]; ct[n,"packet::"+x["id"]]=x["chi_tiet"]
    kq[n].update(ca); tronven[n,bo]=tron; dem=lambda v: sum(z==v for z in ca.values()); do=sorted(i for i,v in ca.items() if v=="failed")
    log(bo,n,"rc",rc,"tron",tron,"id",len(ca),"qua",dem("passed"),"bo_qua",dem("skipped"),"do",len(do),"giay",round(time.time()-t),"trong GB",trong())
    for i in do: log("   DO",n,i,ct.get((n,i),"")[:300].replace("\n"," "))
    with open(G/"do-luong.csv","a",encoding="utf-8") as h: h.write(",".join(map(str,(utc(),SID,"1919+1920",SHA[nc],bo,dem("passed"),len(ca)," ".join(do),round(time.time()-t,1),"m3_1919_1920.py","","",f"may=DESKTOP-T9R33P2 {n} rc={rc} bo_qua={dem('skipped')}")))+"\n")
try:
    for n in ("BASE","HEAD"):   # hai ben noi tiep, sau manh song song: tai cua hai ben nhu nhau
        ts=[threading.Thread(target=chay,args=(n,b)) for b in ("lease",*(f"packet{i}" for i in range(MANH)))]; [t.start() for t in ts]; [t.join() for t in ts]
    d={n:{i for i,v in kq[n].items() if v=="failed"} for n in kq}; s={n:{i for i,v in kq[n].items() if v=="skipped"} for n in kq}
    log("tron ven",tronven); log("M3b do moi tren HEAD",sorted(d["HEAD"]-d["BASE"])); log("do chi co o nen",sorted(d["BASE"]-d["HEAD"]))
    log("id chi o HEAD",sorted(set(kq["HEAD"])-set(kq["BASE"])),"id mat",sorted(set(kq["BASE"])-set(kq["HEAD"]))); log("bo qua",len(s["BASE"]),len(s["HEAD"]),"bo qua moi",sorted(s["HEAD"]-s["BASE"]))
    (OUT/"ket-qua.json").write_text(json.dumps(dict(base=B,head_packet=H9,head_lease=H20,os=platform.system(),ket_qua=kq,chi_tiet={f"{a}|{b}":v for (a,b),v in ct.items() if v}),ensure_ascii=False,indent=1),"utf-8")
    for n in cay: log(n,"ban sau",git("-C",cay[n],"status","--porcelain").split())
    log("DA CHAY DU HAI LUOT")
except Exception as e: log("LOI (luot KHONG dat)",type(e).__name__,e)
finally:
    xong.set()
    if doc().startswith(SID): KH.write_bytes(b""); log("khoa da nha")

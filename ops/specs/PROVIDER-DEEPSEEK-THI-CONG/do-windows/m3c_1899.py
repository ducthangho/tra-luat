"""#1899 M3: chay lai rieng mot ca tren BASE va HEAD (ca do vi 0xC0000409 luc may het RAM). Chi vao khi khoa trong."""
import importlib.util,json,os,subprocess,sys,tempfile,time
from pathlib import Path
CA="wp1350_nang_tran_attempts_scoped"; SID="session_015GtxraFkPSaDHtQF83oYdM"; G=Path(r"C:\tl-win"); W=G/SID/"m3-1899"; KH=G/"KHOA.txt"
if len(sys.argv)>1:
    os.chdir(sys.argv[1]); p=Path(".claude/dev/packet_loop_test.py").resolve(); sys.path.insert(0,str(p.parent)); sys.argv=[str(p)]
    s=importlib.util.spec_from_file_location("packet_loop_test",p); m=importlib.util.module_from_spec(s); sys.modules["packet_loop_test"]=m; s.loader.exec_module(m)
    with tempfile.TemporaryDirectory(prefix="pl_",ignore_cleanup_errors=True) as td: v=m.chay_suite(m.CANONICAL,Path(td)/"b",{CA})[CA]
    print("@@"+json.dumps(dict(id=CA,ket_qua="passed" if v is None else "failed",chi_tiet=str(v or "")[:300])),flush=True); sys.exit(0)
u=lambda t=0: time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime(time.time()+t)); doc=lambda: KH.read_bytes().decode("utf-8-sig","replace").strip("\x00\r\n ")
cho=time.time()+3600
while doc():
    if time.time()>cho: print(u(),"HET GIO DOI KHOA",flush=True); sys.exit(4)
    time.sleep(10)
KH.write_bytes(f"{SID}\t{u()}\t{u(900)}\t#1899 chay lai 1 ca\t{u()}".encode()); time.sleep(2)
if not doc().startswith(SID): sys.exit(5)
try:
    for n in ("BASE","HEAD"):
        t=W/f"t-c{n}"; t.mkdir(exist_ok=True); e=dict(os.environ,PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1",TMP=str(t),TEMP=str(t),TMPDIR=str(t))
        r=subprocess.run([sys.executable,"-X","utf8","-B",__file__,str(W/f"cay-{n}")],env=e,stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=400)
        print(u(),n,"rc",r.returncode,[x for x in r.stdout.splitlines() if x.startswith("@@")],r.stderr[-200:],flush=True)
finally:
    if doc().startswith(SID): KH.write_bytes(b""); print(u(),"XONG, khoa da nha",flush=True)

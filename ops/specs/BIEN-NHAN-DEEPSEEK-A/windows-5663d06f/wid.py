# wid.py KHO RA.json TIEN_TO... : chạy ca của packet_loop_test có tiền tố, ghi id -> ket_qua
import sys,os,json,tempfile
from pathlib import Path
kho,ra,*tt=sys.argv[1:]; sys.path.insert(0,kho+"/.claude/dev"); os.chdir(kho); sys.argv=["packet_loop_test.py"]
import packet_loop_test as T
ten=[t for t in dict.fromkeys(t for t,_ in T.CASES) if t.startswith(tuple(tt))]
with tempfile.TemporaryDirectory(prefix="wid_",ignore_cleanup_errors=True) as d: k=T.chay_suite(T.CANONICAL,Path(d)/"b",set(ten))
r={a:("passed" if b is None else "skipped" if isinstance(b,T.BoQua) else "failed") for a,b in k.items()}
Path(ra).write_text(json.dumps(r,ensure_ascii=False,indent=0),encoding="utf-8")
for a,b in k.items():
    if b is not None: print(r[a],a,str(b)[:600])
print(f"ca {len(ten)} chay {len(k)} dat {sum(v=='passed' for v in r.values())}"); sys.exit(len(k)!=len(ten) or "failed" in r.values())

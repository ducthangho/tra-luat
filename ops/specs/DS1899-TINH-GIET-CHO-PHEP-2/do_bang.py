#!/usr/bin/env python3
"""T1, T2, T5 của DS1899-TINH-GIET-CHO-PHEP-2. do_bang.py KHO i/N RA.json: chạy 12 ca ds1899 trên bản gốc và 47 đột biến bằng bộ chấm của chính KHO,
ghi mọi lời gọi CLI vào RA.json; dòng `tong a / b` phải có a = b. Sau đó do_hang.py KHO RA.json... kiểm mọi hàng của bảng được dùng."""
import os,sys,tempfile,json
from pathlib import Path
kho,mn,ra=sys.argv[1:]; kho=str(Path(kho).resolve()); ra=str(Path(ra).resolve()); os.chdir(kho); sys.path.insert(0,kho+"/.claude/dev"); sys.argv=["x"]
import packet_loop_test as T
that=T._ds_ngoai_bang; R=set()
def ghi(l,rc,o,e,sd=None,bn=()): R.add((l,rc,*(x.decode("utf-8","backslashreplace").replace("\r\n","\n") for x in (o,e)),sd and str(sd),*map(str,bn))); return that(l,rc,o,e,sd,bn)
T._ds_ngoai_bang=ghi; goc=T.CANONICAL.read_text(encoding="utf-8"); i,n=map(int,mn.split("/")); xau=0
viec=[("nen",[],[t for t in dict.fromkeys(t for t,_ in T.CASES) if t.startswith("ds1899_") and t!="ds1899_tu_kiem"])]+[(m,T._cap_thay_the(*T.MUTANTS[m][:2]),[x for x in T.MUTANTS[m][2] if x.startswith("ds1899_")]) for m in T.MUTANTS if m.startswith("ds_") or m=="r812_bo_h_check"]
with tempfile.TemporaryDirectory(prefix="gom_") as d:
    for j,(m,cap,dich) in enumerate(viec[i::n]):
        t=goc
        for a,b in cap: assert t.count(a)==1; t=t.replace(a,b,1)
        md=Path(d)/str(j); md.mkdir(); (md/"packet_loop.py").write_text(t,encoding="utf-8",newline="\n"); (md/"launcher.py").write_bytes((T.HERE/"launcher.py").read_bytes())
        k=T.chay_suite(md/"packet_loop.py",md,chi_chay=set(dich)); pl={x:T._phan_loai_giet(k[x]) for x in dich}; ok=set(pl.values())==({"SONG"} if m=="nen" else {"GIET"}); xau+=not ok
        print("ok" if ok else "DO",m,"" if ok else {x:(v,str(k[x])[:200]) for x,v in pl.items()},flush=True)
json.dump(sorted(R,key=repr),open(ra,"w"),ensure_ascii=False); print("tong",len(viec[i::n])-xau,"/",len(viec[i::n]))

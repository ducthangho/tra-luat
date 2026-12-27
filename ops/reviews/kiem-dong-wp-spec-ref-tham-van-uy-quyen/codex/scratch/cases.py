from fixture import Repo, P, G, GATE, HASH, SPEC, BAD, git
import os,sys,json,subprocess,time,statistics
from pathlib import Path
BASE=Path("w/.claude/dev/packet_loop.py").resolve()
SP="D4 spec_ref: "
K="KHÔNG ĐO ĐƯỢC: "
L="D4 lease: không khớp lease_cuoi/packet/generation hoặc lease_until chưa qua"
S=SP+"spec_ref_sai: spec_ref của lease phải là refs/heads/<nhánh>@<OID40>"
H=SP+"spec_hash_lech: không bản đặc tả nào đọc được có sha256 bằng spec_hash"
O=SP+K+"khong_doc_duoc_dac_ta: commit nguồn của đặc tả vắng khỏi kho, hay không nguồn nào có tệp đặc tả"
D1="D1 trường M8: thiếu hoặc sai kiểu ['revision']"
D2="D2 chưa land: landed, bốn mốc, nghiệm thu và CI master phải cùng đạt"
D3="D3 git: merge_commit^2/tree_h/tree_m/first-parent master không khớp"
B=SP+K+"không nạp được bộ thu "
STUB=GATE+b'''
def mark(x):
    with open(os.environ["EVENTS"],"a") as f: print(json.dumps(x),file=f)
mark("load")
def doc_dac_ta(root,ls,lease_oid,h,master):
    mark([str(root),ls,lease_oid,h,master])
    raise Do("ma_thu","tu blob")
'''
def inputs(x):
    bad=dict(spec_ref=BAD)
    double=dict(bad,lease_until="2999-01-01T00:00:00Z")
    yield "absent",[],{"spec_ref":"DROP"},{},None,STUB
    yield "1554",[S],bad,{},None,GATE
    yield "null",[S],dict(spec_ref=None),{},None,GATE
    yield "pin",[],{},{},None,GATE
    yield "hash",[H],dict(spec_hash="b"*64),{},None,GATE
    yield "required",[SP+"spec_hash_lech: spec_sha256_required của lease khác spec_hash"],dict(spec_sha256_required=None),{},None,GATE
    yield "oid",[O],dict(spec_ref="refs/heads/ops/spec@"+"0"*40),{},None,GATE
    yield "order",[SP+K+"khong_doc_duoc_dac_ta: spec_hash của lease không phải 64 hex thường"],dict(bad,spec_hash="DROP"),{},None,GATE
    yield "onlylease",[L],dict(lease_until=double["lease_until"]),{},None,GATE
    for key in [None,"owner","anchor","author"]:yield key or "double",[L,S],double,{},key,GATE
    yield "D1",[D1],bad,dict(revision="DROP"),None,STUB
    yield "D2",[D2,S],bad,dict(landed=False),None,GATE
    yield "D3",[D3,S],bad,dict(tree_m="0"*40),None,GATE
    yield "source",[SP+"ma_thu: tu blob"],dict(witness="sentinel"),{},None,STUB
    yield "boom",[SP+K+"loi_bat_ngo: RuntimeError"],{},{},None,STUB.replace(b'raise Do("ma_thu","tu blob")',b'raise RuntimeError("private-example")')
    yield "kdd",[SP+K+"test_kdd: detail"],{},{},None,STUB.replace(b'raise Do("ma_thu","tu blob")',b'raise KhongDoDuoc("test_kdd","detail")')
    for name,code,err in [("missing",None,"OSError"),("syntax",b"if","SyntaxError"),("exit",b"raise SystemExit(2)","SystemExit"),("noncall",GATE+b"\ndoc_dac_ta=None","TypeError")]+[("no_"+k,GATE+("\ndel "+k).encode(),"KeyError") for k in ["Do","KhongDoDuoc","doc_dac_ta"]]:
        yield name,[B+"("+err+")"],{},{},None,code
    yield "loadwaive",[B+"(OSError)"],{},{},"owner",None
def get(x,case):
    name,issues,dl,db,waive,code=case
    def merge(a,b):
        return {k:v for k,v in dict(a,**b).items() if v!="DROP"}
    ls,bb=merge(x.ls,dl),merge(x.bb,db)
    comment=dict(user=dict(login="other" if waive=="author" else "ducthangho"),body="mien_cong: "+("0"*40 if waive=="anchor" else x.m)+" D4 — chu kho mien") if waive else None
    return ls,bb,comment
def expected(x,case):
    name,issues,dl,db,waive,code=case
    waiver=waive=="owner"
    out="D2b ĐẠT "+x.bb["gate_output_nguon"]["tep"]+"@"+x.bb["gate_output_nguon"]["oid"]+"\n" if name!="D1" else ""
    if waiver or not issues:
        out+="ĐÓNG ĐƯỢC WP P"+(" (CÓ MIỄN: D4)" if waiver else "")+" — merge "+x.m+"\n"
    err="".join("  MIỄN  "+s+" (chủ kho: chu kho mien)\n" if waiver else "  THIẾU  "+s+"\n" for s in issues)
    if issues and not waiver:err+="CHƯA ĐÓNG ĐƯỢC WP: thiếu "+"; ".join(s.split(" ")[0] for s in issues)+"\n"
    return (12 if issues and not waiver else 0,out,err)
def check(x,script,case):
    name,*_,code=case
    x.master(code)
    ls,bb,cmt=get(x,case)
    tr=x.dir/"gitlog"
    tr.write_text("")
    os.environ["GIT_TRACE2_EVENT"]=str(tr)
    try:
        r=x.manual(script,ls,bb,cmt)
    finally:
        os.environ.pop("GIT_TRACE2_EVENT")
    raw=(r.returncode,r.stdout.decode(),r.stderr.decode())
    calls=[json.loads(s) for s in x.hit.read_text().splitlines()]
    reads=[e["argv"] for s in tr.read_text().splitlines() if (e:=json.loads(s))["event"]=="start" and any(G in v for v in e["argv"])]
    if not tr.stat().st_size and name!="D1":raise RuntimeError("missing Git trace")
    want=[] if name in ("D1","absent") else ["load",[str(x.root),ls,None,None,None]] if name in ("source","boom","kdd") else []
    labels=[]
    if r.returncode not in (0,12): labels=["CRASH"]
    else:
        for k,a,b in zip(["rc","out","err"],raw,expected(x,case)):
            if a!=b:labels.append(k)
        if calls!=want:labels.append("events")
        if len(reads)!=int(name not in ("D1","absent")):labels.append("reads")
    return labels,raw,len(reads),len(calls)
if __name__=="__main__":
    x=Repo()
    print("git init + objects, local origin",git(x.root,"remote","get-url","origin"),"HEAD",x.head,"pin",x.pin)
    print("HEAD:path",git(x.root,"show","HEAD:"+SPEC),"pin:path",git(x.root,"show",x.pin+":"+SPEC))
    print("workfile",git(x.root,"hash-object",G))
    results=[];failed=[]
    for c in inputs(x):
        t=time.perf_counter()
        labels,(rc,out,err),reads,events=check(x,P,c)
        results.append(time.perf_counter()-t)
        if labels:failed.append(c[0])
        print(c[0],rc,labels or "ok","read/load+call",reads,events,(err or out.splitlines()[-1]).replace("\n"," | ") if c[0] in ("1554","pin","oid","source","boom","double","owner","missing","D1") or labels else "")
        if labels:print(repr((rc,out,err)),expected(x,c))
    print("cases",len(results),"median ms incl. fixture reset",round(1000*statistics.median(results),1))
    if failed:sys.exit(str(failed))

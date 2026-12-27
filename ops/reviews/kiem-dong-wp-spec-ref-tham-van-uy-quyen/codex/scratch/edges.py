from cases import *
import kiem_dong_wp_gate as gate
from fixture import dump
x=Repo()
base=x.head
name="refs/remotes/origin/master"
other=x.node(dict(x.real,**{G:STUB}),[x.m],"local-fixture")[0]
git(x.root,"update-ref",name,other)
print("fixture ref rc=0 HEAD/server",git(x.root,"rev-parse","HEAD"),"remote tracking",git(x.root,"rev-parse",name))
print("module HEAD worktree tracking",git(x.root,"rev-parse","HEAD:"+G),git(x.root,"hash-object",G),git(x.root,"rev-parse",name+":"+G))
r=x.manual(P,x.ls,x.bb)
print("D4",r.returncode,r.stderr.decode().splitlines()[0],"events",len(x.hit.read_text().splitlines()))
rc,q=x.workflow(x.ls,x.bb)
print("collector",rc,q["ma_ly_do"])
x.master(GATE)
cs={c[0]:c for c in inputs(x)}
for k in ["D1","absent","pin"]:
    lab,r,_,_=check(x,P,cs[k])
    ev=[e["argv"] for s in (x.dir/"gitlog").read_text().splitlines() if (e:=json.loads(s))["event"]=="start"]
    print(k,"git",len(ev),"origin/master",[v[v.index("-C")+2] for v in ev if any("refs/remotes/origin/master" in a for a in v)], "gate_reads",sum(any(G in a for a in v) for v in ev))
for k in ("D1","D2","D3","double","owner","pin"):
    x.master(STUB)
    r=x.manual(P,*get(x,cs[k]))
    print("probe",k,"rc",r.returncode,"load+calls",len(x.hit.read_text().splitlines()),"ma_thu",b"ma_thu" in r.stderr)
x.master(GATE)
for k,b in [("null",b"spec_ref: null"),("binary",b"spec_ref: !!binary YQ==")]:
    ls=gate.doc_yaml(b)
    try:json.dumps(ls)
    except Exception as ex:print("json transfer",k,type(ex).__name__)
    else:print("json transfer",k,"ok")
    r=x.manual(P,dict(x.ls,**ls),x.bb)
    print(k,r.returncode,"spec_ref_sai" in r.stderr.decode())
print("test_env", "linux" if sys.platform=="linux" else "other")

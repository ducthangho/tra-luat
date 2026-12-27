from cases import *
from fixture import dump, T
from pathlib import Path
import re,ast
x=Repo()
cases={c[0]:c for c in inputs(x)}
for k in ["absent","D1"]:
    x.master(None)
    print("missing",k,x.manual(P,*get(x,cases[k])).returncode)
x.master(GATE)
r=x.manual(P,*get(x,cases["owner"]))
lines=r.stderr.splitlines(keepends=True)
print("owner lines",len(lines))
for kind,s in [("dup",lines+[lines[0]]),("rev",list(reversed(lines)))]:
    print(kind,"same set",set(s)==set(lines),"same list",s==lines)
s=P.read_text()
b=BASE.read_text()
a=lambda src,n:ast.get_source_segment(src,next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name==n))
for f in ["_spec_merge","_ap_mien","_d2b","_d5_don_rac","_yaml_cay","_git_do"]:
    print(f,"unchanged",a(b,f)==a(s,f))
for code,k in [(b"raise RuntimeError('message')","exec"),(b"", "empty"),(GATE+b"\nDo = None","wrong_class"),(GATE+b"\nKhongDoDuoc = Do","alias"),(GATE+b"\ndef doc_dac_ta(*a):return None","result")]:
    x.master(code)
    r=x.manual(P,x.ls,x.bb)
    print(k,r.returncode,r.stderr.decode().splitlines()[0])
x.master(GATE)
bad={"D1","D2","D3","double","owner"}
for k in ["absent","pin","1554","null","oid","hash","order","D1","D2","D3","double","owner"]:
    c=cases[k]
    x.master(GATE)
    code=GATE+b'''
original=doc_dac_ta
def doc_dac_ta(root,ls,lease_oid,h,master):
    with open(os.environ["EVENTS"],"a") as f: print("called",file=f)
    return original(root,ls,lease_oid,h,master)
'''
    x.master(code)
    r=x.manual(P,*get(x,c))
    print("pass-through",k,r.returncode,x.hit.read_text().count("called"))

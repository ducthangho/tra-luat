from cases import *
from fixture import dump
worker='''
import sys, json
ns={"__name__":"_d4"}
root=sys.argv[1]
src="refs/remotes/origin/master:ops/kiem_dong_wp_gate.py"
try:
    import subprocess
    b=subprocess.check_output(["git","--no-replace-objects","-C",root,"cat-file","blob",src],stderr=subprocess.DEVNULL,timeout=15)
    exec(compile(b,src,"exec"),ns)
    doc, do, kdd = ns["doc_dac_ta"],ns["Do"],ns["KhongDoDuoc"]
    ls=ns["doc_yaml"](sys.stdin.buffer.read())
    if not callable(doc) or not all(issubclass(k,Exception) for k in (do,kdd)):
        raise TypeError
except (Exception,SystemExit) as e:
    print(json.dumps(["load",type(e).__name__]))
    sys.exit(0)
try:
    if not isinstance(doc(root,ls,None,None,None),bytes):raise TypeError
    val=["ok"]
except do as e: val=["do",e.ma,e.ly_do]
except kdd as e: val=["kdd",e.ma,e.ly_do]
except Exception as e: val=["other",type(e).__name__]
print(json.dumps(val))
'''
def child(x,ls):
    if "spec_ref" not in ls:return ["absent"]
    r=subprocess.run([sys.executable,"-I","-B","-c",worker,x.root],input=dump(ls),capture_output=True,timeout=20)
    if r.returncode:raise RuntimeError(r.returncode)
    return json.loads(r.stdout)
x=Repo()
print("partial lines",len(worker.splitlines()),"worker +",len(__import__("inspect").getsource(child).splitlines()),"wrapper")
for ls in (x.ls,dict(x.ls,spec_ref=BAD),dict(x.ls,spec_ref=b"a")):
    print(child(x,ls))
times=[]
for _ in range(7):
    before=time.perf_counter()
    v=child(x,x.ls)
    times.append(1000*(time.perf_counter()-before))
print(v,"ms median over",len(times),round(statistics.median(times),1))

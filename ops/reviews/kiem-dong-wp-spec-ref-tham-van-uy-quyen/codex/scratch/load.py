import ast,sys,time,os,io,contextlib
from collections import Counter
from pathlib import Path
source=Path("w/ops/kiem_dong_wp_gate.py").read_bytes()
tree=ast.parse(source)
modules={a.name.split(".")[0] for n in tree.body if isinstance(n,ast.Import) for a in n.names}|{n.module for n in tree.body if isinstance(n,ast.ImportFrom)}
print("bytes",len(source),"top",Counter(type(n).__name__ for n in tree.body))
print("imports",sorted(modules),"nonstd",modules-sys.stdlib_module_names)
print("nested imports",[(n.lineno,a.name) for n in ast.walk(tree) if n not in tree.body and isinstance(n,ast.Import) for a in n.names])
print("calls in assigns",sorted(set(ast.unparse(n.func) for x in tree.body if isinstance(x,ast.Assign) for n in ast.walk(x) if isinstance(n,ast.Call))))
print("guards",[ast.unparse(n.test) for n in tree.body if isinstance(n,ast.If)])
events=Counter()
def audit(e,args):
    if e in ("subprocess.Popen","socket.connect","socket.getaddrinfo","os.putenv","os.unsetenv","os.chdir","os.remove","os.mkdir","tempfile.mkstemp","os.system"):events[e]+=1
    if e=="open":
        if isinstance(args[2],int) and args[2]&(os.O_WRONLY|os.O_RDWR|os.O_CREAT): events["open_write"]+=1
        else:events["open_read"]+=1
a,b=io.StringIO(),io.StringIO()
cwd,env,path=os.getcwd(),os.environ.copy(),list(sys.path)
sys.addaudithook(audit)
with contextlib.redirect_stdout(a), contextlib.redirect_stderr(b):
    ns={"__name__":"d4"}
    t=time.perf_counter()
    exec(compile(source,"gate","exec",dont_inherit=True),ns)
    dt=time.perf_counter()-t
print("no __file__ OK, ms",round(1000*dt,1),"audit",events,"stdout/err",repr(a.getvalue()),repr(b.getvalue()),"same cwd/env/path",cwd==os.getcwd(),env==dict(os.environ),path==sys.path,"yaml imported","yaml" in sys.modules)
print("timeouts",ns["HET_GIO_GIT"],ns["HET_GIO_CONG"],ns["CHO_THOAT"])

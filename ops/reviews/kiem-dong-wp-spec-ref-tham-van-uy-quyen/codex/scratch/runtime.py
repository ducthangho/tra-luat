from cases import *
import tempfile
from unittest.mock import patch
import kiem_dong_wp_gate as gate
import importlib.util
sp=importlib.util.spec_from_file_location("d4",P)
p=importlib.util.module_from_spec(sp)
sp.loader.exec_module(p)
x=Repo()
print("plain",p._1174_SCOPED.get(),"cmd decorated",hasattr(p.cmd_kiem_dong_wp,"__wrapped__"))
real_popen=subprocess.Popen
def collect(cmd,**kw):
    if cmd[0]=="git":
        print("git"," ".join(map(str,cmd[cmd.index("-C")+2:])), "noreplace", "--no-replace-objects" in cmd,"newsession",kw.get("start_new_session",False),"env_set",kw.get("env") is not None)
    return real_popen(cmd,**kw)
with patch.object(subprocess,"Popen",side_effect=collect),patch.object(tempfile,"TemporaryFile",wraps=tempfile.TemporaryFile) as tmp:
    for mode in [p._kiem_spec_ref,p._1174_scoped(p._kiem_spec_ref)]:
        print("ret",mode(x.root,x.ls),"tmp",tmp.call_count)
        tmp.reset_mock()
print("restored",p._1174_SCOPED.get())
for s in (x.ls["spec_ref"], "refs/heads/ops/spec@"+"0"*40, BAD):
    for alt in ((None,)*3,(x.m,x.pin,x.head)):
        with patch.object(gate,"doc_blob",wraps=gate.doc_blob) as b:
            try: res=gate.doc_dac_ta(x.root,dict(x.ls,spec_ref=s),*alt)
            except gate._Dung as e:res=e.ma
        print("fallback",alt[0] is not None,"calls",[c.args[1] for c in b.call_args_list],res)
with patch.object(gate,"_chay",side_effect=subprocess.TimeoutExpired("git",120)):
    try:gate.doc_dac_ta(x.root,x.ls,None,None,None)
    except gate._Dung as e:print("mock timeout",e.quyet_dinh,e.ma,e.ly_do)
def bench(k,n,fn):
    times=[]
    for _ in range(n):
        start=time.perf_counter()
        ok=fn()
        assert ok
        times.append(1000*(time.perf_counter()-start))
    print(k,n,"ms median/min/max",*(round(f(times),1) for f in (statistics.median,min,max)))
bench("direct",9,lambda:gate.doc_dac_ta(x.root,x.ls,None,None,None)==b"# spec\r\n")
bench("helper",9,lambda:p._kiem_spec_ref(x.root,x.ls) is None)
bench("no_key",9,lambda:p._kiem_spec_ref(x.root,{}) is None)
bench("base_cli",5,lambda:x.manual(BASE,x.ls,x.bb).returncode==0)
bench("new_cli",5,lambda:x.manual(P,x.ls,x.bb).returncode==0)
bench("collector_cli_to_new",3,lambda:x.workflow(x.ls,x.bb)[0]==0)

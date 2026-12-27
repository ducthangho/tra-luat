from cases import *
import kiem_dong_wp_gate as gate
from unittest.mock import patch
x=Repo()
cases={c[0]:c for c in inputs(x)}
for k in ["1554","pin","oid","hash","owner","absent","D1","source"]:
    c=cases[k]
    x.master(c[-1].replace(b"mark(\"load\")",b"pass").replace(b"    mark([str(root),ls,lease_oid,h,master])",b"    pass") if k=="source" else GATE)
    data=get(x,c)
    if k=="1554":
        r=x.manual(BASE,*data)
        print("cc8e782",k,r.returncode,r.stdout.decode().splitlines()[-1])
    r=x.manual(P,*data)
    rc,q=x.workflow(*data)
    print(k,"manual",r.returncode,"collector",rc,q["quyet_dinh"],q["ma_ly_do"],"inner",q["gate_rc"],"mien",q["mien_url"],"thieu",q["thieu"][:1])
x.master(GATE)
origin=x.readback(x.ls,x.bb)
for e in [RuntimeError("private-example"),gate.KhongDoDuoc("test_kdd","detail"),gate.Do("ma_thu","tu blob")]:
    with patch.object(gate,"doc_dac_ta",side_effect=e) as f:
        q=gate.quyet_dinh(str(x.root),1,x.dir,lambda *_:origin)
    print("inject",type(e).__name__,f.call_count,q["quyet_dinh"],q["ma_ly_do"],q["ly_do"],q["gate_rc"])
r=subprocess.run([sys.executable,"-B","w/"+G,"--root",x.root,"--lease",str(x.dir/"ls")],capture_output=True)
print("CLI only local args",r.returncode,r.stderr.decode().strip())
rc,q=x.workflow(x.ls,x.bb)
print("local ref=server",gate.so_ref(x.root)["refs/heads/master"]==x.head)

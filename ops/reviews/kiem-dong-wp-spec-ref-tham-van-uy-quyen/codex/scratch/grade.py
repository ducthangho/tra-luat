from cases import *
from fixture import T
import tempfile,importlib.util
path=P.with_name("packet_loop_test.py")
key='ten.startswith(("cong_b4_", "cong_d2b_", "cong_c_k4v_"))'
src=BASE.with_name("packet_loop_test.py").read_text()
assert src.count(key)==1
path.write_text(src.replace(key,key[:-2]+', "sr1985_"))',1))
sp=importlib.util.spec_from_file_location("temp_t",path)
t=importlib.util.module_from_spec(sp)
sp.loader.exec_module(t)
d=Path(tempfile.mkdtemp(dir="scratch/tmp"))
x=Repo()
cases={c[0]:c for c in inputs(x)}
def trial(test,script=P):
    name="sr1985_"+test
    def do(ctx):
        if test=="setup":raise OSError("setup")
        if test=="wrong":raise t.ChotB4("other","x")
        if test=="wrap":
            try:raise AttributeError
            except AttributeError as e:raise AssertionError("wrap") from e
        if test=="chain":
            try:raise t.CliSapDo("rc")
            except t.CliSapDo:raise t.ChotB4(name,"x") from None
        labels,r,*_=check(x,ctx.script,cases[test])
        if labels==["CRASH"]:raise t.CliSapDo(str(r[0]))
        if labels:raise t.ChotB4(name,labels)
    t.CASES.append((name,do))
    try:v=t.chay_suite(script,d,[name])[name]
    finally:t.CASES.pop()
    return t._phan_loai_giet(v),str(v)
for test in ["setup","wrap","wrong","chain"]:
    val=trial(test)
    print(test,val)
    assert val[0]=="TIN_DUNG_GIA"
for test in ("RC1","RC2"):
    val=trial("pin",P.with_name(test+".py"))
    print(test,val)
    assert val[0]=="TIN_DUNG_GIA"
for i,test in enumerate(["null","absent","source","source","double","owner","1554","oid","boom","missing"],1):
    b=trial(test)
    v=trial(test,P.with_name("M"+str(i)+".py"))
    print(i,test,b[0],v)
    assert b[0]=="SONG" and v[0]=="GIET"
a=t.chay_suite(P,d,["moc_dot_bien_phai_khop_DUNG_MOT_CHO","moc_kiem_TU_NO_co_rang"])
print("anchor check",a)
assert len(a)==2 and not any(a.values())

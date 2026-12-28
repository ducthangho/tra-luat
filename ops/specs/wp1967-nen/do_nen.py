"""Do luot nen lap va luot nen mot lan cua tap dot bien chinh. Chay tu goc cay can do."""
import importlib.util,sys,collections,time,json,shutil,concurrent.futures as cf,subprocess
sys.dont_write_bytecode=True
s=importlib.util.spec_from_file_location('m','ops/ci_duong_nhanh_test.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.cai_chinh_sach_han()
c=collections.Counter(x for t,tv,d in m.DOT_BIEN for x in d)
goc=m.dung_cay_tam({})
def mot(x):
    t=time.monotonic(); r=m.chay_con(x,goc); return x,c[x],round(time.monotonic()-t,3),r[0],len(r[2])
t0=time.monotonic()
with cf.ThreadPoolExecutor(4) as p: kq=list(p.map(mot,c))
print(json.dumps({"head":subprocess.run(["git","rev-parse","HEAD"],capture_output=True,text=True).stdout.strip(),"dot_bien":len(m.DOT_BIEN),"luot_dich":sum(c.values()),"ca_dich":len(c),"tuong_giay_nen_mot_lan":round(time.monotonic()-t0,1),
 "giay_nen_lap":round(sum(n*t for _,n,t,_,_ in kq),1),"giay_nen_mot_lan":round(sum(t for _,_,t,_,_ in kq),1),"khong_xanh":[k for k in kq if k[3]!=0 or k[4]],"ca":sorted(kq,key=lambda k:-k[1]*k[2])},ensure_ascii=False,indent=0))
shutil.rmtree(goc)

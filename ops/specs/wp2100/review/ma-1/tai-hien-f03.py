import sys,subprocess
sys.path.insert(0,sys.argv[1]+'/ops'); sys.dont_write_bytecode=True
import don_rac_test as t
with t.kho() as k:
    k.nhanh("x"), k.gop("x")
    t.g(k.t,"clone","-q",k.mc,goc:=k.t/"kho_chinh"); (goc/"work").mkdir()
    t.g(k.t,"clone","-q","-b","x",k.mc,nguon:=goc/"work/nguon")
    t.g(k.t,"clone","-q","--shared",nguon,muon:=goc/"work/muon")
    (muon/"viec").write_text("dang lam"); t.g(muon,"add","-A"); t.g(muon,"commit","-qm","dang lam")
    t.lam_cu(nguon)
    r=lambda: subprocess.run(["git","-C",str(muon),"log","--oneline"],capture_output=True,text=True)
    a=r(); _,d,_=t.chay_may(k,goc,ap=True); b=r()
    print("muc",[(m["dich"].split("/")[-1],m["trang_thai"],m.get("ma")) for m in d["muc"] if m["loai"]=="thu_muc"])
    print("nguon con:",nguon.exists()," git log truoc rc",a.returncode," sau rc",b.returncode,b.stderr.strip()[:200])

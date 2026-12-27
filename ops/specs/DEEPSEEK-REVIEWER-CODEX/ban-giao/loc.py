# chạy chọn lọc: loc.py KHO i/N ca|db TIEN_TO...   (ca: lượt nền; db: đột biến có đích hoặc tên khớp)
import sys,os,tempfile,time
from pathlib import Path
kho,mn,pha,*tt=sys.argv[1:]; i,n=map(int,mn.split("/"))
sys.path.insert(0,kho+"/.claude/dev"); os.chdir(kho); sys.argv=["packet_loop_test.py"]
import packet_loop_test as T
tt=tuple(tt)
if pha=="ca":
    ten=[t for t in dict.fromkeys(t for t,_ in T.CASES) if t.startswith(tt)][i::n]
    with tempfile.TemporaryDirectory(prefix="loc_") as d:
        k=T.chay_suite(T.CANONICAL,Path(d)/"b",set(ten))
    do={a:b for a,b in k.items() if b is not None}
    for a,b in do.items(): print(("BO QUA " if isinstance(b,T.BoQua) else "DO ")+a,b)
    print(f"ca: {len(k)-len(do)}/{len(k)}"); sys.exit(bool([1 for b in do.values() if not isinstance(b,T.BoQua)]))
chon=[m for m,(a,b,d) in T.MUTANTS.items() if m.startswith(tt) or any(x.startswith(tt) for x in d)][i::n]
goc,gt=T.CANONICAL.read_text(encoding="utf-8"),Path(T.__file__).read_text(encoding="utf-8"); xau=0
with tempfile.TemporaryDirectory(prefix="loc_") as d:
  for j,m in enumerate(chon):
    tim,thay,dich=T.MUTANTS[m]; cap=T._cap_thay_the(tim,thay); than,dt,thieu=T._phan_loai_dot_bien(m,cap,goc,gt)
    if thieu or dt: print("DO" if thieu else "TEST-MUT",m,"thieu neo",thieu); xau+=bool(thieu); continue
    md=Path(d)/f"m{j}"; md.mkdir(); 
    for a,b in cap: than=than.replace(a,b,1)
    (md/"packet_loop.py").write_text(than,encoding="utf-8",newline="\n"); (md/"launcher.py").write_text((T.HERE/"launcher.py").read_text(encoding="utf-8"),encoding="utf-8")
    dc=T._doi_chung_khac_ho(dich)+T._controls1187(m,dich)+T._controls1174(m,dich)
    k=T.chay_suite(md/"packet_loop.py",md,chi_chay=set(dich)|set(dc))
    song=[x for x in dich if k.get(x) is None]; gia=[x for x in dich if T._phan_loai_giet(k.get(x))=="TIN_DUNG_GIA"]; oan=[x for x in dc if k.get(x) is not None]
    bq=[x for x in dich if isinstance(k.get(x),T.BoQua)]
    ok=not(song or gia or oan); xau+=not ok
    print("ok" if ok else "DO",m,dich if ok else dict(song=song,gia=gia,oan=oan),"BO QUA" if bq else "",*( [str(k[x])[:170] for x in dich] if m.startswith("ds_") else []),sep=" | ",flush=True)
print(f"dot bien: {len(chon)-xau}/{len(chon)}"); sys.exit(bool(xau))

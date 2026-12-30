"""Độ răng của kẹp M-G-M. argv: nhóm k/n. Mỗi mục: (tên, đột biến sản phẩm hay None=trung tính, ca, kiểu tiêm, mong)."""
import sys,subprocess,tempfile,os
from pathlib import Path
import packet_loop_test as T
k,n=int(sys.argv[1]),int(sys.argv[2])
goc=Path(tempfile.mkdtemp(prefix="r2065-")); SRC=T.CANONICAL.read_text(encoding="utf-8")
N2,I,G="sr1985_n2_dong_nhat_bo_thu","sr1985_tiem_loi_git","sr1985_goi_d4"
def viet(cap):
    d=Path(tempfile.mkdtemp(dir=goc)); s=SRC
    if cap is None: s+="\n# trung tinh\n"
    else:
        a,b=cap
        i=s.index("def _kiem_spec_ref"); assert s.count(a,i)>=1,a
        s=s[:i]+s[i:].replace(a,b,1)
    (d/"packet_loop.py").write_text(s,encoding="utf-8",newline="\n"); (d/"launcher.py").write_bytes((T.HERE/"launcher.py").read_bytes()); return d/"packet_loop.py"
that=subprocess.run
def tiem(luots,lenh):
    """lỗi ở lần git đầu khớp `lenh` trong các LƯỢT ca thứ i thuộc `luots`; lượt đếm qua _chay_mot_luot"""
    st={"l":0,"h":set()}; goc1=T._chay_mot_luot
    def luot(*a,**kw):
        st["l"]+=1; return goc1(*a,**kw)
    def f(argv,*a,**kw):
        if sys._getframe(1).f_code.co_name=="_git_do" and lenh in argv and st["l"] in luots and st["l"] not in st["h"]:
            st["h"].add(st["l"]); raise OSError(24,"EMFILE")
        return that(argv,*a,**kw)
    T._chay_mot_luot=luot; subprocess.run=f
    return lambda:(setattr(T,"_chay_mot_luot",goc1),setattr(subprocess,"run",that),st)[2]
CB,LS="check-ref-format","ls-tree"
M=[("tt sach",None,N2,None,"SONG")]
for i,l in ((N2,CB),(I,LS),(G,CB)):
    M+=[("tt loi luot 1",None,i,({1},l),"TIN_DUNG_GIA"),("tt loi 1-3 (keo dai)",None,i,({1,2,3},l),"TIN_DUNG_GIA"),("tt loi 1,2",None,i,({1,2},l),"TIN_DUNG_GIA"),("GIOI HAN: loi 1 va 3, G sach",None,i,({1,3},l),"GIET")]
X=[("A02",'"spec_ref" not in ls','not ls.get("spec_ref")',N2),("H04","0-9a-f","0-9A-Fa-f",N2),("H05","{64}","{63,65}",N2),("H03","re.fullmatch","re.match",N2),
("B07",'"--literal-pathspecs", ','',N2),("B08",'"-z", ','',N2),("B04",'!= b"commit"','not in (b"commit", b"tag")',N2),("B05",'!= b"commit"','not in (b"commit", b"tree")',N2),
("B09b",'"-z", m[2]','"-z", "HEAD"',N2),("B02",'rc != 0 or loai','loai',I),("B20","if rc != 0:\n        return f\"{kdd}: git cat-file blob","if rc < 0:\n        return f\"{kdd}: git cat-file blob",I),("B11","and len(muc) == 1","",I),
("A05","return None\n","return 'KHÔNG ĐO ĐƯỢC'\n","sr1985_n1_khong_khoa"),("D03","        if (ly_do","        elif (ly_do","sr1985_n1_kep") ,("D04","D4 spec_ref:","D3 spec_ref:","sr1985_n1_1554"),("D06","is not None:  # #1985",'is not None and not ly_do.startswith("KHÔNG ĐO ĐƯỢC"):  # #1985',"sr1985_n1_kdd"),
("D07","is not None:  # #1985",'is not None and "spec_sha256_required" not in ls:  # #1985',"sr1985_n1_req_null"),("D08","if (ly_do","if not thieu and (ly_do","sr1985_n1_kep"),("D10",'{ly_do}")','{ly_do}\\nD4 thêm")',"sr1985_n1_mien_kep"),("D13","if (ly_do",'if bb["landed"] and (ly_do',"sr1985_n1_d2_sai"),
("D11","is not None:  # #1985",'is not None and ls.get("spec_ref") is not None:  # #1985',"sr1985_n1_null"),("X08",'    if not sai:\n        m, hh','    _kiem_spec_ref(root, ls)\n    if not sai:\n        m, hh',G)]
M+=[(a,(b,c),d,None,"GIET") for a,b,c,d in X]
M+=[("A02 + loi luot 1 o hang khac",('"spec_ref" not in ls','not ls.get("spec_ref")'),N2,({1},CB),"TIN_DUNG_GIA")]
for j,(ten,cap,ca,t,mong) in enumerate(M):
    if j%n!=k: continue
    p=viet(cap); go=tiem(*t) if t else (lambda:None)
    try: v=T.chay_suite(p,Path(tempfile.mkdtemp(dir=goc)),{ca})[ca]
    finally: st=go()
    h=T._phan_loai_giet(v); print("ok " if h==mong else "LECH",ten,ca[7:],h,sorted(st["h"]) if st else "", "" if h==mong else str(v)[:900],flush=True)

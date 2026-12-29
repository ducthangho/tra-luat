# hop_le.py OPS: các dạng kho HỢP LỆ phải qua chốt; dạng hỏng phải giữ mà lượt vẫn chạy
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.abspath(sys.argv[1])); import don_rac_test as T; g=T.g
def thu(ten,sua,ten_c="c1",mong="da_lam"):
    with T.kho() as k:
        k.nhanh("x"); goc,c=T.dung_may(k,ten_c,"x"); _,c2=T.dung_may(k,"c2","x"); c=sua(k,goc,c) or c; T.lam_cu(c)
        rc,d,e=T.chay_may(k,goc,ap=True,rc_mong=None); kq=T.tt(d,"thu_muc",c) if d else None; k2=T.tt(d,"thu_muc",c2) if d else None
        print("ok " if rc==0 and kq and kq[0]==mong and k2==("da_lam",None) else "SAI",ten,rc,kq,k2,e[-200:].strip())
def ln(k,goc,c): w=k.t/'wt'; g(goc,'worktree','add','-q','--detach',w,'origin/x'); return w
def sym(k,goc,c): (c/'.git').rename(k.t/'that.git'); (c/'.git').symlink_to(k.t/'that.git')
thu("thuong",lambda *a:None); thu("unicode",lambda *a:None,"hợp lệ có dấu"); thu("separate",lambda k,o,c:g(c,'init','-q','--separate-git-dir',str(k.t/'e.git')) and None)
thu("linked",ln); thu("git-symlink",sym); thu("bare-true",lambda k,o,c:g(c,'config','core.bare','true') and None,mong="da_lam")
thu("cay-tro-cho-khac",lambda k,o,c:g(c,'config','core.worktree',str(k.t)) and None)
thu("nong",lambda k,o,c:[T.shutil.rmtree(c),g(k.t,'clone','-q','--depth=1','-b','x','file://'+str(k.mc),c)] and None)
thu("HEAD-mat",lambda k,o,c:(c/'.git/HEAD').unlink(),mong="khong_do_duoc"); thu("git-rong",lambda k,o,c:[T.shutil.rmtree(c/'.git'),(c/'.git').mkdir()] and None,mong="khong_do_duoc")
thu("gitfile-chet",lambda k,o,c:[T.shutil.rmtree(c/'.git'),(c/'.git').write_text('gitdir: /khong/co\n')] and None,mong="khong_do_duoc")
thu("chua-commit",lambda k,o,c:[T.shutil.rmtree(c),g(k.t,'init','-q',c)] and None,mong="khong_do_duoc")
thu("obj-mat",lambda k,o,c:[g(c,'commit','-q','--allow-empty','-m','r'),(c/'.git/objects'/g(c,'rev-parse','HEAD')[:2]/g(c,'rev-parse','HEAD')[2:]).unlink()] and None,mong="giu")

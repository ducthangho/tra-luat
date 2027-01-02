"""Ma trận của wp2244-p2h: `python3 ma-tran-r2.py <checkout T> [tên...]`. Mỗi script bọc giả vi phạm một điều mà bảng ca của đặc tả hứa;
ca được giao (chữ cái a..j của r2244) phải ĐỎ, mã 3. Đạt khi không dòng nào mở đầu bằng `***` và dòng cuối là `XONG 243`."""
import os,re,sys,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
P=sys.argv[1]; loc=sys.argv[2:]; G=tempfile.mkdtemp(prefix='ma-tran-'); b=open(P+'/ops/don_rac_may_boc.py',encoding='utf-8').read()
CA={c[5]:c for c in re.findall(r'(?m)^def (r2244[a-j]_\w+)',open(P+'/ops/don_rac_test.py',encoding='utf-8').read())}
GIU='                bn.them("thu_muc", p, "giu", ma=e.args[0], ghi_chu=e.args[1][:300])\n'
SOT='                bn.them("thu_muc", p, "giu", ma="may.phan_sot"'
C='    m.chot_them = chot_them\n'; N='def nap(tep):\n'; T='                t.add(cay / x, arcname=x, recursive=False)\n'
L='    m.sao_luu_git = sao_luu_git\n'
def giu(ma,than): return [(GIU,f'                if e.args[0] == "{ma}":\n'+''.join('                    '+x+'\n' for x in than)+GIU)]
def sot(than): return [(SOT,''.join('                '+x+'\n' for x in than)+SOT)]
def che(than): return [(C,'    che_goc = sua_bi_che\n\n    def che_gia(cay):\n'+''.join('        '+x+'\n' for x in than)+'    sua_bi_che = che_gia\n'+C)]
def trong(than): return [(N,'trong_goc = ben_trong\n\n\ndef ben_trong(cay, cua_no):\n'+''.join('    '+x+'\n' for x in than)+'\n\n'+N)]
def luu(than): return [(L,L+'    luu_goc = m.sao_luu_git\n\n    def luu_gia(a, cay):\n        g = luu_goc(a, cay)\n'+''.join('        '+x+'\n' for x in than)+'        return g\n    m.sao_luu_git = luu_gia\n')]
def sua_goi(ten,cu,moi): return luu([f'for f in Path(g).rglob("{ten}"):',f'    f.write_bytes(f.read_bytes().replace({cu!r}, {moi!r}))'])
IDX='Path(m.git_ra(p, "rev-parse", "--absolute-git-dir").strip()) / "index"'
CO='m.git_ra(cay, "ls-files", "-v").splitlines()'
sau=lambda dk,than:[('        if che:\n','        if che:\n            pass\n        elif '+dk+':\n            '+than+'\n        if che:\n')]
DS=[
 # phan sot (b, e)
 ('sot_ghi_them',sot(['(p / "la").write_bytes(b"la")']),'be'),
 ('sot_ghi_them_chi_kho',sot(['if not a.ap_dung:','    (p / "la").write_bytes(b"la")']),'e'),
 ('sot_mat_noi_dung',sot(['for f in [f for f in p.rglob("*") if f.is_file()]:','    os.remove(f)']),'be'),
 ('sot_mat_thu_muc',sot(['for f in sorted(p.rglob("*"), reverse=True):','    if f.is_dir() and not any(f.iterdir()):','        f.rmdir()']),'be'),
 ('sot_ma_khac',[('ma="may.phan_sot"','ma="may.khac"')],'be'),
 ('sot_chi_ap',[('if p.name.startswith(DAU):   #','if a.ap_dung and p.name.startswith(DAU):   #')],'e'),
 # giu vi che (h, i, j, f)
 ('che_ghi_cay',giu('may.sua_bi_che',['(p / "la").write_bytes(b"la")']),'hijf'),
 ('che_ghi_cay_chi_kho',giu('may.sua_bi_che',['if not a.ap_dung:','    (p / "la").write_bytes(b"la")']),'hijf'),
 ('che_ghi_index',giu('may.sua_bi_che',[f'i = {IDX}','i.write_bytes(i.read_bytes() + b"x")']),'hijf'),
 ('che_index_ve_HEAD',giu('may.sua_bi_che',['m.git(p, "read-tree", "HEAD")']),'hijf'),
 ('che_mat_quyen',giu('may.sua_bi_che',['if (p / "a").is_file():','    os.chmod(p / "a", 0o644)']),'h'),
 ('che_ma_khac',[('Giu("may.sua_bi_che"','Giu("may.khac"')],'hijf'),
 ('che_bo_worktree',[('        che = sua_bi_che(p)\n','        che = [] if la_worktree else sua_bi_che(p)\n')],'hf'),
 ('che_bo_khi_co_tep_moi',che(['return [] if m.chua_theo_doi(cay) else che_goc(cay)']),'h'),
 ('che_bo_khi_khong_tep_moi',che(['return che_goc(cay) if m.chua_theo_doi(cay) else []']),'hi'),
 ('che_bo_co_S',che([f'return [] if any(x[0] in "Ss" for x in {CO}) else che_goc(cay)']),'hij'),
 ('che_bo_co_h',che([f'return [] if any(x[0].islower() for x in {CO}) else che_goc(cay)']),'hj'),
 ('che_bo_khong_co',che([f'return che_goc(cay) if any(x[0] != "H" for x in {CO}) else []']),'hi'),
 ('che_bo_tep_vang',che(['return [x for x in che_goc(cay) if os.path.lexists(cay / x)]']),'i'),
 ('che_bo_quyen',che(['return [x for x in che_goc(cay) if m.git_ra(cay, "show", ":" + x) != ((cay / x).read_text() if (cay / x).is_file() else "")]']),'h'),
 ('che_giu_moi_co',che([f'return che_goc(cay) or [x for x in {CO} if x[0] != "H"]']),'hj'),
 ('che_giu_moi_ban_add',che(['return che_goc(cay) or m.git_ra(cay, "diff", "--cached", "--name-only").split()']),'hi'),
 ('che_giu_clone_sach',che(['return che_goc(cay) or ["x"]']),'hijf'),
 ('kho_ghi_index_thu_sap_xoa',[('                ham(a, bn, td, p, *con)\n',f'                ham(a, bn, td, p, *con)\n                if not a.ap_dung and (p / ".git").exists():\n                    i = {IDX}; i.write_bytes(i.read_bytes() + b"x")\n')],'hij'),
 # goi sao luu (h, i, e, j)
 ('goi_mat_tep_moi_add',sua_goi('diff.patch',b'+moi add',b'+khac'),'h'),
 ('goi_mat_doi_ten',sua_goi('diff.patch',b'rename to a2',b'rename to a3'),'h'),
 ('goi_mat_ban_add',sua_goi('diff.patch',b'+da add',b'+khac'),'i'),
 ('goi_mat_sua',sua_goi('diff.patch',b'+sua',b'+suy'),'e'),
 ('chi_doi_ten',[('    shutil.rmtree(dai(moi), **{khoa: _go_chi_doc})\n','    os.rename(dai(moi), dai(str(p) + ".cu"))\n')],'hijfe'),
 ('khong_xoa_ma_bao_da_lam',[('    m.shutil = types.SimpleNamespace(rmtree=xoa_cay)','    m.shutil = types.SimpleNamespace(rmtree=lambda p: None)')],'hijfe'),
 # ben trong (f, g)
 ('trong_ghi_cay',giu('may.ben_trong',['(p / "la").write_bytes(b"la")']),'f'),
 ('trong_ghi_cay_chi_kho',giu('may.ben_trong',['if not a.ap_dung:','    (p / "la").write_bytes(b"la")']),'f'),
 ('trong_ma_khac',[('Giu("may.ben_trong"','Giu("may.khac"')],'f'),
 ('trong_chi_tang_goc',trong(['r = trong_goc(cay, cua_no)','return r if r and os.sep not in r else None']),'fg'),
 ('trong_bo_tep_git',trong(['r = trong_goc(cay, cua_no)','return None if r and os.path.basename(r) == ".git" and os.path.isfile(os.path.join(cay, r)) else r']),'f'),
 ('trong_bo_git_treo',trong(['r = trong_goc(cay, cua_no)','return r if r and os.path.exists(os.path.join(cay, r)) else None']),'f'),
 ('trong_bo_HOA_goc',trong(['r = trong_goc(cay, cua_no)','return None if r == ".GIT" else r']),'f'),
 ('trong_bo_clone_con',trong(['r = trong_goc(cay, cua_no)','return None if cua_no and r == os.path.join("trong", ".git") else r']),'f'),
 ('trong_bo_sot_sau',trong(['r = trong_goc(cay, cua_no)','return None if r and ".dang-xoa-" in r else r']),'fg'),
 ('trong_sai_duong',trong(['r = trong_goc(cay, cua_no)','return r and os.path.basename(r)']),'g'),
 ('trong_vao_git_cua_no',[('                    continue\n                if ten.startswith','                    cho.append(x.path)\n                    continue\n                if ten.startswith')],'g'),
 ('trong_nuot_loi_stat',[('                s = x.stat(follow_symlinks=False)\n','                try:\n                    s = x.stat(follow_symlinks=False)\n                except OSError:\n                    continue\n')],'g'),
 ('trong_nuot_loi_mo',[('        with contextlib.closing(os.scandir(thu)) as muc:','        try:\n            os.scandir(thu).__next__()\n        except StopIteration:\n            pass\n        except OSError:\n            continue\n        with contextlib.closing(os.scandir(thu)) as muc:')],'g'),
 ('trong_boc_loi',trong(['try:','    return trong_goc(cay, cua_no)','except OSError as e:','    raise OSError(*e.args) from e']),'g'),
 ('trong_giu_moi_thuong',trong(['return trong_goc(cay, cua_no) or (None if cua_no else "x")']),'f'),
 ('trong_giu_moi_clone',trong(['return trong_goc(cay, cua_no) or ("x" if cua_no else None)']),'f'),
 ('trong_truoc_dau',[('            thuong_goc(*con)\n','            chot_ben_trong(con[3]), thuong_goc(*con)\n')],'f'),
 # the cho (j)
 ('dich_them',[(T,T+'                if (cay / x).is_symlink():\n                    (Path(os.readlink(cay / x)) / "la").write_bytes(b"la")\n')],'j'),
 ('goi_thieu_lien_ket',[(T,'                if not (cay / x).is_symlink():\n    '+T),('                i, p = co[x.rstrip("/")], cay / x\n','                continue\n'),('            if set(co) != {x.rstrip("/") for x in ds}:','            if False:')],'j'),
 ('goi_them_muc',[(T,T+'                t.add(cay / x, arcname="thua", recursive=False)\n'),('            if set(co) != {x.rstrip("/") for x in ds}:','            if False:')],'j'),
 ('the_cho_bi_giu',che(['r = che_goc(cay)','return r or (["d/b"] if (cay / "d").is_symlink() or (cay / "d/b").is_dir() else [])']),'j'),
]
# Từng mẫu một: (a) bỏ giữ đúng mẫu ấy, (b) giữ thừa đúng đối chứng ấy, (c) hỏng chỉ ở lượt áp dụng, (d) báo đã xoá mà chỉ đổi tên.
co_ten=lambda x: f'cay.name.startswith({x + ".don-rac-cho"!r})'
HG='assume-unchanged skip-worktree moc-gio assume-unchanged-moi skip-worktree-moi moc-gio-moi add-roi-assume-unchanged add-roi-skip-worktree doi-quyen kho-con wt'.split()
HX='sach mot-phan da-add tep-HEAD doi-quyen-git-bo-qua chi-co-assume-unchanged chi-co-skip-worktree'.split()
IG='tra-lai sua-tiep xoa-tep-moi cay-mot-phan moc-gio'.split()
JG=[f'{x}-da-add-{c}' for x in ('thu-muc','lien-ket') for c in ('skip-worktree','assume-unchanged')]; JX=[x.replace('-da-add','') for x in JG]
XOA='def xoa_cay(p):\n'
for ca,gi,xo in (('h',HG,HX),('i',IG,['con-tren-dia']),('j',JG,JX)):
    DS+=[(f'mau_bo_giu_{ca}_{x}',che([f'return [] if {co_ten(x)} else che_goc(cay)']),ca) for x in gi]
    DS+=[(f'mau_giu_thua_{ca}_{x}',che([f'return che_goc(cay) or (["x"] if {co_ten(x)} else [])']),ca) for x in xo]
    DS+=[(f'mau_chi_doi_ten_{ca}_{x}',[(N,f'xoa_goc = xoa_cay\n\n\ndef xoa_cay(p):\n    if Path(p).name.startswith({x + ".don-rac-cho"!r}):\n        os.rename(dai(Path(p)), dai(str(p) + ".cu"))\n    else:\n        xoa_goc(p)\n\n\n'+N)],ca) for x in xo]
AP=lambda ma,lenh:giu(ma,['if a.ap_dung:','    '+lenh])
DS+=[
 ('che_ghi_cay_chi_ap',AP('may.sua_bi_che','(p / "la").write_bytes(b"la")'),'hijf'),
 ('che_ghi_index_chi_ap',AP('may.sua_bi_che',f'i = {IDX}; i.write_bytes(i.read_bytes() + b"x")'),'hijf'),
 ('che_index_ve_HEAD_chi_ap',AP('may.sua_bi_che','m.git(p, "read-tree", "HEAD")'),'hijf'),
 ('che_mat_quyen_chi_ap',AP('may.sua_bi_che','os.chmod(p / "a", 0o644) if (p / "a").is_file() else None'),'h'),
 ('che_ma_khac_chi_ap',AP('may.sua_bi_che','e.args = ("may.khac", e.args[1])'),'hijf'),
 ('trong_ghi_cay_chi_ap',AP('may.ben_trong','(p / "la").write_bytes(b"la")'),'f'),
 ('trong_ma_khac_chi_ap',AP('may.ben_trong','e.args = ("may.khac", e.args[1])'),'f'),
 ('sot_ghi_them_chi_ap',sot(['if a.ap_dung:','    (p / "la").write_bytes(b"la")']),'be'),
 ('sot_doi_byte',sot(['for f in [f for f in p.rglob("*") if f.is_file()]:','    f.write_bytes(b"khac")']),'be'),
 ('sot_doi_loai',sot(['for f in [f for f in p.rglob("*") if f.is_file()]:','    os.remove(f), f.mkdir()']),'be'),
 ('sot_trang_thai_khac',[('"giu", ma="may.phan_sot"','"khong_do_duoc", ma="may.phan_sot"')],'be'),
 ('goi_dai_hon_moi_add',sua_goi('diff.patch',b'+moi add',b'+moi add them'),'h'),
 ('goi_dai_hon_doi_ten',sua_goi('diff.patch',b'rename to a2',b'rename to a2x'),'h'),
 ('goi_dai_hon_ban_add',sua_goi('diff.patch',b'+da add',b'+da add them'),'i'),
 ('goi_sai_duong_ban_add',sua_goi('diff.patch',b'b/a',b'b/b'),'i'),
 ('goi_sai_duong_moi_add',sua_goi('diff.patch',b'them.txt',b'khac.txt'),'h'),
 ('goi_mat_dong_them',luu(['for f in Path(g).rglob("diff.patch"):','    f.write_bytes(f.read_bytes().replace(b"+da add", b" da add").replace(b"+moi add", b" moi add"))']),'hi'),
 ('goi_thieu_tep_moi',luu(['f = next(Path(g).rglob("untracked.tar.gz"))','tarfile.open(f, "w:gz").close()']),'hj'),
 ('trong_bo_HOA_goc_thuong',trong(['r = trong_goc(cay, cua_no)','return None if r == ".GIT" and not cua_no else r']),'f'),
 ('trong_bo_HOA_goc_clone',trong(['r = trong_goc(cay, cua_no)','return None if r == ".GIT" and cua_no else r']),'f'),
 ('trong_qua_lien_ket',[('follow_symlinks=False','follow_symlinks=True')],'g'),
 ('trong_qua_junction',[(' != 0xA0000003',' != 1')],'g'),
 ('trong_khong_thay_goc',trong(['r = trong_goc(cay, cua_no)','return None if r == ".git" else r']),'g'),
 ('trong_bo_git_long',trong(['r = trong_goc(cay, cua_no)','return None if r == os.path.join("d", ".git") else r']),'g'),
 ('trong_bo_HOA_long',trong(['r = trong_goc(cay, cua_no)','return None if r and r.endswith(".GIT") else r']),'g'),
 ('trong_boc_loi_mo',trong(['try:','    return trong_goc(cay, cua_no)','except PermissionError as e:','    raise PermissionError(*e.args) from e']),'g'),
 ('trong_doc_het_truoc',[('for x in muc:','for x in list(muc):')],'g'),
]
DT=[(T,'                if (cay / x).is_symlink():\n                    (Path(os.readlink(cay / x)) / "b").%s\n'+T)]
DS+=[(n,[(x,y % l) for x,y in DT],'j') for n,l in (('dich_doi_byte','write_bytes(b"khac")'),('dich_xoa','unlink()'),('dich_doi_loai','unlink(), (Path(os.readlink(cay / x)) / "b").mkdir()'))]
DS+=[('dich_chi_o_luot_kho',che(['r = che_goc(cay)','if (cay / "d").is_symlink() and not r and not KHO:','    KHO.append(1), (Path(os.readlink(cay / "d")) / "la").write_bytes(b"la")','return r'])+[(N,'KHO = []\n\n\n'+N)],'j')]
# Lỗi đọc: nuốt, hay ném một đối tượng khác, ở đúng MỘT giai đoạn; và vế còn lại của từng dòng bảng ca.
VONG='for x in muc:'; MO='        with contextlib.closing(os.scandir(thu)) as muc:'
def doc_gia(dau,viec): return [(VONG,'for x in gia(iter(muc)):'),(N,f'def gia(it):\n    co = False\n    while True:\n        try:\n            x = next(it)\n        except StopIteration:\n            return\n        except OSError as e:\n            if co is {not dau}:\n                {viec}\n            raise\n        co = True\n        yield x\n\n\n'+N)]
NEM='raise type(e)(*e.args) from e'
DS+=[
 ('mo_nuot',[(MO,'        try:\n            mo = os.scandir(thu)\n        except OSError:\n            continue\n        with contextlib.closing(mo) as muc:')],'g'),
 ('mo_nem_khac',[(MO,f'        try:\n            mo = os.scandir(thu)\n        except OSError as e:\n            {NEM}\n        with contextlib.closing(mo) as muc:')],'g'),
 ('doc_dau_nuot',doc_gia(True,'return'),'g'), ('doc_dau_nem_khac',doc_gia(True,NEM),'g'),
 ('doc_sau_nuot',doc_gia(False,'return'),'g'), ('doc_sau_nem_khac',doc_gia(False,NEM),'g'),
 ('stat_nem_khac',[('                s = x.stat(follow_symlinks=False)\n',f'                try:\n                    s = x.stat(follow_symlinks=False)\n                except OSError as e:\n                    {NEM}\n')],'g'),
 ('mo_nuot_chi_goc',[(MO,'        try:\n            mo = os.scandir(thu)\n        except OSError:\n            if thu != goc:\n                raise\n            continue\n        with contextlib.closing(mo) as muc:')],'g'),
 ('mo_nuot_chi_con',[(MO,'        try:\n            mo = os.scandir(thu)\n        except OSError:\n            if thu == goc:\n                raise\n            continue\n        with contextlib.closing(mo) as muc:')],'g'),
 ('trong_ten_tran',[('{trong!r}','{trong}')],'f'),
 ('goi_sai_rieng_quyen_tat',luu(['if '+co_ten('doi-quyen-git-bo-qua')+':','    for f in Path(g).rglob("diff.patch"):','        f.write_bytes(f.read_bytes().replace(b"+sua", b"+suy"))']),'h'),
 ('show_mat_chi_ap',giu('may.sua_bi_che',['if a.ap_dung:','    s = m.git_ra(p, "rev-parse", ":" + m.git_ra(p, "diff", "--cached", "--name-only").split()[0]).strip()','    x = p / ".git/objects" / s[:2] / s[2:]','    x.exists() and (os.chmod(x, 0o644), os.remove(x))']),'i'),
 ('packet_sai_ma',[('                ham(a, bn, td, p, *con)\n','                ham(a, bn, td, p, *con)\n                if a.packet:\n                    bn.them("thu_muc", p, "giu", ma="may.thua")\n')],'f'),
 ('worktree_con_sot',[('                ham(a, bn, td, p, *con)\n','                ham(a, bn, td, p, *con)\n                if a.ap_dung and p.name.startswith("wt-gon") and not p.exists():\n                    p.with_name(p.name + ".cu").mkdir()\n')],'f'),
 ('packet_sai_rc',[('    return m\n\n\nif __name__','    main_goc = m.main\n\n    def main(ds):\n        rc = main_goc(ds)\n        return 4 if "--packet" in ds else rc\n    m.main = main\n    return m\n\n\nif __name__')],'f'),
]
DS+=[(f'mau_giu_thua_f_{x}',[('        trong = ben_trong(p, cua_no)\n',f'        trong = ben_trong(p, cua_no) or ("x" if p.name.split(".")[0] == {x!r} else None)\n')],'f') for x in ('sach','wt-gon','thuong','zz-packet-7')]
DT2=lambda x:[(N,f'xoa_goc = xoa_cay\n\n\ndef xoa_cay(p):\n    if Path(p).name.split(".")[0] == {x!r}:\n        os.rename(dai(Path(p)), dai(str(p) + ".cu"))\n    else:\n        xoa_goc(p)\n\n\n'+N)]
DS+=[(f'mau_chi_doi_ten_f_{x}',DT2(x),'f') for x in ('sach','thuong','zz-packet-7')]+[(f'mau_chi_doi_ten_e_{x}',DT2(x),'e') for x in ('them','sua')]
RONG='tarfile.open(next(Path(g).rglob("untracked.tar.gz")), "w:gz").close()'
THEM=['import io, gzip','f = next(Path(g).rglob("untracked.tar.gz"))','tho = f.with_name("tho.tar")','tho.write_bytes(gzip.decompress(f.read_bytes()))','with tarfile.open(tho, "a") as t:','    i = tarfile.TarInfo("%s")','    t.addfile(i, io.BytesIO(b""))','f.write_bytes(gzip.compress(tho.read_bytes()))']
DS+=[(f'goi_rong_j_{x}',luu([f'if {co_ten(x)}:','    '+RONG]),'j') for x in JX]
DS+=[(f'goi_them_ben_duoi_j_{x}',luu([f'if {co_ten(x)}:',*('    '+l.replace('%s','d/thua' if x.startswith('lien-ket') else 'd/b/thua') for l in THEM)]),'j') for x in JX]
# Mục phải giữ ở chính thư mục gốc hỏng; index của kho git nằm bên trong ứng viên được giữ.
DS+=[('doc_het_goc',[('            '+VONG,'            for x in (list(muc) if thu == goc else muc):')],'g'),
 ('doc_het_con',[('            '+VONG,'            for x in (muc if thu == goc else list(muc)):')],'g')]
TRONG_IDX=lambda dk:['for q in p.rglob(".git/index"):',f'    if {dk} and q != p / ".git/index":','        m.chay(["git", "-C", q.parent.parent, "update-index", "--assume-unchanged", "a"])']
DS+=[(f'index_kho_con_{t}',giu('may.ben_trong',TRONG_IDX(dk)),'f') for t,dk in (('chi_kho','not a.ap_dung'),('chi_ap','a.ap_dung'))]
DS+=[(f'sot_index_kho_con_{t}',sot([f'if {dk} and (p / ".git").is_dir():','    (p / ".git/la").write_bytes(b"")']),'b') for t,dk in (('chi_ap','a.ap_dung'),)]
# Index của chính ứng viên được giữ: về HEAD, mất mục, hay thêm cờ; và vật thể của bản chỉ còn trong index; riêng từng lượt.
for _t,_dk in (('chi_kho','not a.ap_dung'),('chi_ap','a.ap_dung')):
    for _n,_lenh in (('ve_HEAD','m.git(p, "read-tree", "HEAD")'),('mat_muc','m.git(p, "rm", "-q", "--cached", "-f", "a")'),('them_co','m.git(p, "update-index", "--assume-unchanged", "a")'),
                     ('mat_vat_the','[(os.chmod(x, 0o644), os.remove(x)) for x in (p / ".git/objects").glob("??/*")]')):
        _than=[f'if {_dk} and (p / ".git/index").is_file():','    '+_lenh]
        DS+=[(f'trong_index_goc_{_n}_{_t}',giu('may.ben_trong',_than),'f'),(f'sot_index_goc_{_n}_{_t}',sot(_than),'be' if _t=='chi_ap' else 'e')]
ten=[x[0] for x in DS]; assert len(set(ten))==len(ten)
viec=[]
for n,sua,cas in DS:
    if loc and n not in loc: continue
    c=b
    for x,y in sua:
        assert c.count(x)==1,(n,c.count(x),x); c=c.replace(x,y)
    compile(c,n,'exec'); f=f'{G}/{n}.py'; open(f,'w',encoding='utf-8').write(c); viec+=[(n,f,x) for x in cas]
def chay(v):
    n,f,x=v
    try: r=subprocess.run([sys.executable,'-B','ops/don_rac_test.py','--mot-ca',CA[x]],cwd=P,env=dict(os.environ,DON_RAC_BOC=f),capture_output=True,text=True,timeout=170)
    except subprocess.TimeoutExpired: return n,x,'QUA_GIO',''
    return n,x,r.returncode,(r.stdout+r.stderr).strip()[:230].replace('\n',' ')
with ThreadPoolExecutor(6) as e:
    for n,x,rc,o in e.map(chay,viec): print(('OK ' if rc==3 else '*** '),n,x,rc,o,flush=True)
print('XONG',len(viec))

"""Tiêu chí A3 của wp1967-nen r2 (kế nhiệm wp1967 theo ADR-0069 Q3): bảo toàn toàn bộ vùng mã ngoài danh sách cho phép, hiệu lực đột biến có neo vị trí trên T, và chạy/kiểm A3b độc lập.

Dùng:
  python3 -B so.py a3a <kho> <B> <T>
  python3 -B so.py a3b <kho> <B> <T> --ra-log <tệp_log_ngoài_kho>

Hai cây lấy bằng `git archive` từ đúng OID ra thư mục tạm.
- `a3a`: không chạy ca nào; kiểm diff 1 tệp, bảo toàn AST cấp mô-đun ngoài danh sách cho phép,
  bảo toàn hình dạng `dung_cay_tam`, ràng buộc bytecode runtime của CA và các hàm lõi với AST nguồn T,
  hiệu lực mọi đột biến cũ khi áp thật lên T (neo tên hàm/nút bao, vị trí tương đối và ngữ cảnh),
  ánh xạ dịch chuyển có kiểm AST cho `wp1599_p11_ban_goc_bo_het_han` và ngoại lệ đổi neo
  `test_go_kiem_chung_ban_goc`, đủ ca/đột biến mới, dòng `KIEM KE:` tính độc lập và bộ tự kiểm phân hạng.
- `a3b`: chạy `a3a`, tự kiểm trạng thái sạch/HEAD/tree của <kho> trước và sau khi tự chạy trọn bộ
  `ops/ci_duong_nhanh_test.py` (không nhận log ngoài), lưu log + biên nhận JSON ngoài kho và kiểm đủ mọi dòng
  tổng kết (gồm đối chiếu đầy đủ dòng `KIEM KE:` tính độc lập từ A3a).
Mã thoát: 0 khi mọi dòng ĐẠT, 1 khi có dòng TRƯỢT, 2 khi tham số sai hoặc không đo được.
"""
import argparse
import ast
import contextlib
import hashlib
import importlib.util
import inspect
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import types
from pathlib import Path

TEP = "ops/ci_duong_nhanh_test.py"
CA_MOI = {"t1967_nen_chay_mot_lan_va_van_chan_giet"}
DB_MOI = {
    "test_nen_het_han_van_coi_la_xanh",
    "test_nen_thieu_ket_qua_coi_la_xanh",
    "test_nen_ngoai_le_coi_la_xanh",
    "test_dung_cay_nen_loi_khong_don",
    "test_lay_nen_bo_bat_ngoai_le_future",
    "test_caller_bo_doi_chieu_nen",
    "test_caller_van_lap_nen",
    "test_callee_mac_dinh_bo_nen",
}
DOI_NEO = {"test_go_kiem_chung_ban_goc": ("chay_mot_dot_bien", "ly_do_nen_hong", "rc != 0 or het", "False")}
DICH_CHUYEN_HAM = {"wp1599_p11_ban_goc_bo_het_han": ("chay_mot_dot_bien", "ly_do_nen_hong", "rc != 0 or het", "rc != 0")}
DUOC_SUA_CO_SAN = {"dung_cay_tam", "chay_mot_dot_bien", "chay_tap_dot_bien", "DOT_BIEN"}
DUOC_THEM_CO_DINH = {"t1967_nen_chay_mot_lan_va_van_chan_giet", "ly_do_nen_hong", "chay_nen", "_T1967"}
MAU_HELPER_MOI = re.compile(r"^_wp1967_[a-z0-9_]+$")
DAU_HIEU_TU_KIEM = frozenset({
    "CA", "DOT_BIEN", "TU_KIEM_KHAI", "phan_hoach_ca", "dong_kiem_ke", "chay_mot_dot_bien",
    "chay_tap_dot_bien", "phan_hang", "loi_cay_duoi_do", "__doc__", "ci_duong_nhanh_test.py",
})
HAM_LOI_RUNTIME = (
    "phan_hang", "tu_kiem_phan_hang", "chay_con", "chay_ca_trong_tien_trinh",
    "main", "dung_cay_tam", "chay_mot_dot_bien", "chay_tap_dot_bien",
)


def git(kho, *a):
    r = subprocess.run(["git", "-C", str(kho), *a], capture_output=True)
    if r.returncode:
        raise RuntimeError(f"git {a[0]} rc={r.returncode}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout


def nap(kho, oid, noi, ten):
    with tarfile.open(fileobj=io.BytesIO(git(kho, "archive", oid, ".claude", ".github", "ops"))) as t:
        t.extractall(noi, filter="data")
    s = importlib.util.spec_from_file_location(ten, Path(noi) / TEP)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _la_dunder_main(nut):
    return (
        isinstance(nut, ast.If)
        and isinstance(nut.test, ast.Compare)
        and isinstance(nut.test.left, ast.Name)
        and nut.test.left.id == "__name__"
        and len(nut.test.ops) == 1
        and isinstance(nut.test.ops[0], ast.Eq)
        and len(nut.test.comparators) == 1
        and isinstance(nut.test.comparators[0], ast.Constant)
        and nut.test.comparators[0].value == "__main__"
    )


def _ten_lenh_cap_mo_dun(nut):
    if isinstance(nut, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return nut.name
    if isinstance(nut, ast.Assign) and len(nut.targets) == 1 and isinstance(nut.targets[0], ast.Name):
        return nut.targets[0].id
    if isinstance(nut, (ast.AnnAssign, ast.AugAssign)) and isinstance(nut.target, ast.Name):
        return nut.target.id
    if _la_dunder_main(nut):
        return "__main__"
    return None


def _la_ten_moi_hop_le(ten, co_san_o_b):
    if ten is None or ten in co_san_o_b:
        return False
    return ten in DUOC_THEM_CO_DINH or bool(MAU_HELPER_MOI.match(ten))


def _bang_khoang_ast(cay):
    """Mỗi lệnh cấp mô-đun -> (dòng_bắt_đầu_gồm_decorator, dòng_kết_thúc, tên_định_danh)."""
    kq = []
    for i, n in enumerate(cay.body):
        decs = getattr(n, "decorator_list", ())
        bat_dau = min([n.lineno] + [d.lineno for d in decs])
        if i == 0 and isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
            ten = "__doc__"
        else:
            ten = _ten_lenh_cap_mo_dun(n) or f"stmt#{i}"
        kq.append((bat_dau, n.end_lineno, ten))
    return kq


def kiem_ast_mo_dun(vb_b, vb_t):
    """Bảo toàn mọi lệnh cấp mô-đun ngoài DUOC_SUA_CO_SAN và tên mới cho phép; cấm ghi đè/bóng tên cũ."""
    cb, ct = ast.parse(vb_b), ast.parse(vb_t)
    ten_b = {_ten_lenh_cap_mo_dun(n) for n in cb.body} - {None}
    dem_t, dem_b = {}, {}
    for n in ct.body:
        ten = _ten_lenh_cap_mo_dun(n)
        if ten is not None:
            dem_t[ten] = dem_t.get(ten, 0) + 1
    for n in cb.body:
        ten = _ten_lenh_cap_mo_dun(n)
        if ten is not None:
            dem_b[ten] = dem_b.get(ten, 0) + 1
    for ten, so in dem_t.items():
        if ten in DUOC_SUA_CO_SAN:
            if ten != "DOT_BIEN" and so != 1:
                return False, f"ten {ten} xuat hien {so} lan o T"
        elif ten in ten_b:
            if so != dem_b.get(ten, 0):
                return False, f"ten cu {ten} doi so lan dinh nghia ({dem_b.get(ten, 0)} -> {so})"
        elif not _la_ten_moi_hop_le(ten, ten_b):
            return False, f"them dinh nghia ngoai danh sach cho phep: {ten}"
        elif so != 1:
            return False, f"ten moi {ten} khai bao trung ({so} lan)"

    loc_b = [ast.dump(n) for n in cb.body if _ten_lenh_cap_mo_dun(n) not in DUOC_SUA_CO_SAN]
    loc_t = [
        ast.dump(n)
        for n in ct.body
        if _ten_lenh_cap_mo_dun(n) not in DUOC_SUA_CO_SAN and not _la_ten_moi_hop_le(_ten_lenh_cap_mo_dun(n), ten_b)
    ]
    if loc_b != loc_t:
        return False, "co lenh cap mo-dun ngoai vung cho phep bi doi, xoa, them hoac dao thu tu"

    fn_b = next((n for n in cb.body if isinstance(n, ast.FunctionDef) and n.name == "dung_cay_tam"), None)
    fn_t = next((n for n in ct.body if isinstance(n, ast.FunctionDef) and n.name == "dung_cay_tam"), None)
    if fn_b is None or fn_t is None:
        return False, "thieu dung_cay_tam"
    if ast.dump(fn_b) != ast.dump(fn_t):
        if ast.dump(fn_b.args) != ast.dump(fn_t.args) or len(fn_t.body) != 3:
            return False, "dung_cay_tam doi chu ky hoac cau truc ngoai lop boc try/except"
        if ast.dump(fn_t.body[0]) != ast.dump(fn_b.body[0]) or ast.dump(fn_t.body[1]) != ast.dump(fn_b.body[1]):
            return False, "dung_cay_tam doi docstring hoac dong mkdtemp"
        boc = fn_t.body[2]
        if not isinstance(boc, ast.Try) or boc.orelse or boc.finalbody or len(boc.handlers) != 1:
            return False, "dung_cay_tam khong dung cau truc try/except don gian"
        if [ast.dump(x) for x in boc.body] != [ast.dump(x) for x in fn_b.body[2:]]:
            return False, "than chinh ben trong try cua dung_cay_tam khac ban goc B"
        h = boc.handlers[0]
        if not (isinstance(h.type, ast.Name) and h.type.id == "Exception") or len(h.body) != 2:
            return False, "nhanh except cua dung_cay_tam khong phai except Exception gom rmtree + raise"
        goi_xoa = ast.unparse(h.body[0])
        if goi_xoa != "shutil.rmtree(goc, ignore_errors=True)" or not (isinstance(h.body[1], ast.Raise) and h.body[1].exc is None):
            return False, f"nhanh except cua dung_cay_tam sai: {goi_xoa}"
    return True, ""


def _sai_biet_co_neo(vb_goc, vb_sau, bang_khoang):
    """Chữ ký sai biệt có neo vị trí: (chủ_cấp_mô_đun, độ_lệch_dòng_tương_đối_nếu_1_chủ, dòng_cũ_nguyên_văn, dòng_mới_nguyên_văn, ngữ_cảnh_trước, ngữ_cảnh_sau)."""
    a, b = vb_goc.splitlines(), vb_sau.splitlines()
    lo, lim = 0, min(len(a), len(b))
    while lo < lim and a[lo] == b[lo]:
        lo += 1
    hi, rem = 0, min(len(a) - lo, len(b) - lo)
    while hi < rem and a[len(a) - 1 - hi] == b[len(b) - 1 - hi]:
        hi += 1
    dong_dau = lo + 1
    dong_cuoi = max(dong_dau, len(a) - hi)
    chu_muc = [(s, e, ten) for s, e, ten in bang_khoang if not (e < dong_dau or s > dong_cuoi)]
    if chu_muc:
        chu = tuple(ten for _, _, ten in chu_muc)
        le_tuong_doi = (dong_dau - chu_muc[0][0]) if len(chu_muc) == 1 else None
    else:
        truoc = [m for m in bang_khoang if m[1] < dong_dau]
        sau = [m for m in bang_khoang if m[0] > dong_cuoi]
        ten_truoc = truoc[-1][2] if truoc else "<BOF>"
        ten_sau = sau[0][2] if sau else "<EOF>"
        chu = (f"giua:{ten_truoc}..{ten_sau}",)
        le_tuong_doi = (dong_dau - truoc[-1][1]) if truoc else dong_dau
    ngu_canh_truoc = tuple(a[max(0, lo - 2):lo])
    ngu_canh_sau = tuple(a[len(a) - hi : min(len(a), len(a) - hi + 2)])
    return chu, le_tuong_doi, tuple(a[lo : len(a) - hi]), tuple(b[lo : len(b) - hi]), ngu_canh_truoc, ngu_canh_sau


def _kiem_doi_if_ast(vb_goc, vb_sau, ten_ham_mong, dieu_kien_cu_mong, dieu_kien_moi_mong):
    """Chứng minh đột biến chỉ đổi đúng biểu thức điều kiện của 1 lệnh `if` trong đúng hàm mong đợi."""
    ct, cs = ast.parse(vb_goc), ast.parse(vb_sau)
    if len(ct.body) != len(cs.body):
        return False, "so lenh cap mo-dun doi"
    khac = [(a, b) for a, b in zip(ct.body, cs.body) if ast.dump(a) != ast.dump(b)]
    if len(khac) != 1:
        return False, f"co {len(khac)} lenh cap mo-dun thay doi"
    fa, fb = khac[0]
    if not (isinstance(fa, ast.FunctionDef) and isinstance(fb, ast.FunctionDef) and fa.name == fb.name == ten_ham_mong):
        return False, f"ham bi sua khong khop {ten_ham_mong}: {getattr(fa, 'name', None)}"
    if_a = [n for n in ast.walk(fa) if isinstance(n, ast.If)]
    if_b = [n for n in ast.walk(fb) if isinstance(n, ast.If)]
    if len(if_a) != len(if_b):
        return False, "so nhanh if thay doi"
    doi_if = [(x, y) for x, y in zip(if_a, if_b) if ast.dump(x) != ast.dump(y)]
    if len(doi_if) != 1:
        return False, f"co {len(doi_if)} lenh if khac nhau"
    ia, ib = doi_if[0]
    if [ast.dump(x) for x in ia.body] != [ast.dump(x) for x in ib.body] or [ast.dump(x) for x in ia.orelse] != [ast.dump(x) for x in ib.orelse]:
        return False, "than hoac nhanh else cua lenh if bi thay doi"
    ib_test_cu = ib.test
    ib.test = ia.test
    trung_con_lai = ast.dump(fa) == ast.dump(fb)
    ib.test = ib_test_cu
    if not trung_con_lai:
        return False, "co thay doi khac ngoai bieu thuc dieu kien if"
    cu_thuc, moi_thuc = ast.unparse(ia.test), ast.unparse(ib.test)
    if cu_thuc != dieu_kien_cu_mong or moi_thuc != dieu_kien_moi_mong:
        return False, f"dieu kien if lech: ({cu_thuc!r} -> {moi_thuc!r}), mong ({dieu_kien_cu_mong!r} -> {dieu_kien_moi_mong!r})"
    return True, ""


def kiem_dot_bien_tren_t(mb, mt, goc_b, goc_t):
    """Kiểm từng đột biến của B còn nguyên ở T với neo vị trí/hàm/ngữ cảnh; ánh xạ dịch chuyển & đổi neo kiểm bằng AST."""
    db_b = list(mb.DOT_BIEN)
    db_t_cu = [d for d in mt.DOT_BIEN if d[0] not in DB_MOI]
    if len(db_b) != len(db_t_cu):
        return False, f"so dot bien cu lech: {len(db_b)} vs {len(db_t_cu)}"
    vb_tep_b = (Path(goc_b) / TEP).read_text(encoding="utf-8")
    vb_tep_t = (Path(goc_t) / TEP).read_text(encoding="utf-8")
    khoang_b = _bang_khoang_ast(ast.parse(vb_tep_b))
    khoang_t = _bang_khoang_ast(ast.parse(vb_tep_t))
    cache_b, cache_t = {TEP: vb_tep_b}, {TEP: vb_tep_t}

    for (ten_b, (tep_b, ham_b), dich_b, *con_b), (ten_t, (tep_t, ham_t), dich_t, *con_t) in zip(db_b, db_t_cu):
        if (ten_b, str(tep_b), tuple(dich_b), repr(con_b)) != (ten_t, str(tep_t), tuple(dich_t), repr(con_t)):
            return False, f"metadata dot bien cu lech tai {ten_b} vs {ten_t}"
        tep = str(tep_b)
        if tep not in cache_b:
            cache_b[tep] = (Path(goc_b) / tep).read_text(encoding="utf-8")
            cache_t[tep] = (Path(goc_t) / tep).read_text(encoding="utf-8")
        try:
            sau_b = ham_b(cache_b[tep])
            sau_t = ham_t(cache_t[tep])
        except Exception as e:
            return False, f"dot bien {ten_b} nem ngoai le khi ap: {type(e).__name__}: {e}"
        if sau_b == cache_b[tep] or sau_t == cache_t[tep]:
            return False, f"dot bien {ten_b} khong lam doi noi dung tep"
        if tep != TEP:
            if sau_b != sau_t:
                return False, f"dot bien {ten_b} tren {tep} cho ket qua khac B"
        elif ten_b in DOI_NEO or ten_b in DICH_CHUYEN_HAM:
            ham_cu, ham_moi, dk_cu, dk_moi = (DOI_NEO.get(ten_b) or DICH_CHUYEN_HAM[ten_b])
            ok_b, ly_b = _kiem_doi_if_ast(vb_tep_b, sau_b, ham_cu, dk_cu, dk_moi)
            if not ok_b:
                return False, f"ban goc B cua {ten_b} lech ky vong: {ly_b}"
            ok_t, ly_t = _kiem_doi_if_ast(vb_tep_t, sau_t, ham_moi, dk_cu, dk_moi)
            if not ok_t:
                return False, f"dich chuyen/doi neo {ten_b} tren T khong hop le: {ly_t}"
        else:
            sb = _sai_biet_co_neo(vb_tep_b, sau_b, khoang_b)
            st = _sai_biet_co_neo(vb_tep_t, sau_t, khoang_t)
            if not sb[0] or sb[0] != st[0]:
                return False, f"dot bien {ten_b} lech ham/nut bao: B={sb[0]} vs T={st[0]}"
            if any(c in DUOC_SUA_CO_SAN for c in sb[0]):
                # Trong ham duoc sua co san (vd chay_mot_dot_bien): cung ham bao, cung dong sua nguyen van va dong lien ke +-1
                if (sb[2], sb[3], sb[4][-1:], sb[5][:1]) != (st[2], st[3], st[4][-1:], st[5][:1]):
                    return False, f"dot bien {ten_b} trong {sb[0]} lech dong sua hoac ngu canh lien ke tren T"
            else:
                # Ngoai vung sua: cung ham bao, cung do lech dong tuong doi, cung dong sua va ngu canh +-2 dong
                if sb != st:
                    return False, f"dot bien {ten_b} lech vi tri/ngu canh trong {sb[0]} tren T"

    db_t_moi = [d for d in mt.DOT_BIEN if d[0] in DB_MOI]
    ten_moi = [d[0] for d in db_t_moi]
    if set(ten_moi) != DB_MOI or len(ten_moi) != len(DB_MOI):
        return False, f"tap dot bien moi lech: {sorted(ten_moi)}"
    ket_qua_moi = {}
    for ten, (tep, ham), dich, *_ in db_t_moi + [d for d in db_t_cu if d[0] in DOI_NEO]:
        if str(tep) != TEP or not tuple(dich):
            return False, f"dot bien moi {ten} sai tep hoac rong dich"
        try:
            sau = ham(vb_tep_t)
            compile(sau, "<mut>", "exec")
        except Exception as e:
            return False, f"dot bien {ten} loi khi ap/bien dich tren T: {type(e).__name__}: {e}"
        if sau == vb_tep_t:
            return False, f"dot bien {ten} khong sua gi tren T"
        bam = hashlib.sha256(sau.encode("utf-8")).hexdigest()
        if bam in ket_qua_moi:
            return False, f"hai dot bien cho cung ket qua tren T: {ket_qua_moi[bam]} va {ten}"
        ket_qua_moi[bam] = ten
    return True, ""


def kiem_tu_kiem(mb, mt, goc_b, goc_t):
    if mb.MAU_RC != mt.MAU_RC or len(mb.TU_KIEM_DOT_BIEN) != len(mt.TU_KIEM_DOT_BIEN):
        return False
    for (tb, (fb, hb), db, mb_h), (tt, (ft, ht), dt, mt_h) in zip(mb.TU_KIEM_DOT_BIEN, mt.TU_KIEM_DOT_BIEN):
        if (tb, str(fb), tuple(db), mb_h) != (tt, str(ft), tuple(dt), mt_h):
            return False
        vb_b = (Path(goc_b) / fb).read_text(encoding="utf-8")
        vb_t = (Path(goc_t) / ft).read_text(encoding="utf-8")
        if hb(vb_b) != ht(vb_t) or ht(vb_t) == vb_t:
            return False
    return True


def _bien_dich_ham_tu_ast(vb):
    """Biên dịch mã nguồn thành ánh xạ {tên_hàm: [code_object]} trực tiếp từ AST để đối chiếu bytecode runtime."""
    co_mod = compile(vb, "<ast_src>", "exec")
    co_theo_ten = {}
    for c in co_mod.co_consts:
        if isinstance(c, types.CodeType):
            co_theo_ten.setdefault(c.co_name, []).append(c)
    return co_theo_ten


def _chuan_hoa_hang(c, gom_dong=True):
    """Chuẩn hoá hằng số code object tất định (bất biến theo PYTHONHASHSEED với frozenset/tuple)."""
    if isinstance(c, types.CodeType):
        return ("code", _chu_ky_code(c, gom_dong=gom_dong))
    if isinstance(c, frozenset):
        return ("frozenset", tuple(sorted(_chuan_hoa_hang(x, gom_dong=gom_dong) for x in c)))
    if isinstance(c, tuple):
        return ("tuple", tuple(_chuan_hoa_hang(x, gom_dong=gom_dong) for x in c))
    return (type(c).__name__, repr(c))


def _chu_ky_code(co, gom_dong=True):
    """Chữ ký đầy đủ (đệ quy) của một code object: bytecode, bảng ngoại lệ, hằng số, tên biến, cờ, tham số và tuỳ chọn dòng đầu."""
    consts = tuple(_chuan_hoa_hang(c, gom_dong=gom_dong) for c in co.co_consts)
    return (
        co.co_code,
        getattr(co, "co_exceptiontable", b""),
        co.co_names,
        co.co_varnames,
        co.co_freevars,
        co.co_cellvars,
        co.co_argcount,
        co.co_kwonlyargcount,
        co.co_posonlyargcount,
        co.co_flags,
        co.co_firstlineno if gom_dong else None,
        consts,
    )


def _dong_goi_gia_tri(v):
    if isinstance(v, (frozenset, set)):
        return (type(v).__name__, tuple(sorted(_dong_goi_gia_tri(x) for x in v)))
    if isinstance(v, tuple):
        return ("tuple", tuple(_dong_goi_gia_tri(x) for x in v))
    if isinstance(v, list):
        return ("list", tuple(_dong_goi_gia_tri(x) for x in v))
    if isinstance(v, dict):
        return ("dict", tuple(sorted((_dong_goi_gia_tri(k), _dong_goi_gia_tri(val)) for k, val in v.items())))
    return (type(v).__name__, repr(v))


def _tinh_mac_dinh_ast(fn, ns):
    """Tính giá trị mặc định (__defaults__, __kwdefaults__) từ nút AST của hàm để đối chiếu runtime."""
    def _eval_node(node):
        try:
            return ast.literal_eval(node)
        except (ValueError, SyntaxError):
            return eval(compile(ast.Expression(node), "<ast_default>", "eval"), {"__builtins__": {}}, ns)

    pos_defs = tuple(_dong_goi_gia_tri(_eval_node(d)) for d in fn.args.defaults) if fn.args.defaults else None
    kw_pairs = [
        (arg.arg, _dong_goi_gia_tri(_eval_node(d)))
        for arg, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults)
        if d is not None
    ]
    kw_defs = tuple(sorted(kw_pairs)) if kw_pairs else None
    return pos_defs, kw_defs


def _chu_ky_mac_dinh_rt(ham):
    d = getattr(ham, "__defaults__", None)
    kd = getattr(ham, "__kwdefaults__", None)
    pos_defs = tuple(_dong_goi_gia_tri(v) for v in d) if d is not None else None
    kw_defs = tuple(sorted((k, _dong_goi_gia_tri(v)) for k, v in kd.items())) if kd is not None else None
    return pos_defs, kw_defs


_CM_WRAPPER_CODE = contextlib.contextmanager(lambda: (yield)).__code__


def _la_contextmanager_ast(fn):
    return [ast.unparse(d) for d in fn.decorator_list] == ["contextlib.contextmanager"]


def kiem_rang_buoc_runtime(mt, vb_t, vb_b=None):
    """Đối chiếu trực tiếp bytecode, bảng ngoại lệ, tham số mặc định (__defaults__/__kwdefaults__) và closure của TOÀN BỘ hàm cấp mô-đun trong T (gồm mọi ca CA, mọi helper ngoài vùng sửa, 8 hàm lõi và 2 helper mới bắt buộc) với AST nguồn T (và với AST nguồn B cho mọi hàm ngoài vùng sửa)."""
    ct = ast.parse(vb_t)
    ds_fn_t = [n for n in ct.body if isinstance(n, ast.FunctionDef)]
    fn_theo_ten = {}
    for n in ds_fn_t:
        if n.name in fn_theo_ten:
            return False, f"trung dinh nghia ham cap mo-dun: {n.name}"
        fn_theo_ten[n.name] = n
    fn_b_theo_ten = {n.name: n for n in ast.parse(vb_b).body if isinstance(n, ast.FunctionDef)} if vb_b is not None else None
    co_t = _bien_dich_ham_tu_ast(vb_t)
    co_b = _bien_dich_ham_tu_ast(vb_b) if vb_b is not None else None
    ns_t = vars(mt)

    def _khop_ham(ten, ham):
        fn = fn_theo_ten.get(ten)
        ds_co = co_t.get(ten, [])
        if fn is None or len(ds_co) != 1:
            return False, f"{ten} khong co dung 1 dinh nghia AST"
        if _la_contextmanager_ast(fn):
            wrapper = ham
            if not callable(wrapper) or getattr(wrapper, "__code__", None) is not _CM_WRAPPER_CODE:
                return False, f"{ten} sai wrapper contextlib.contextmanager"
            ham = getattr(wrapper, "__wrapped__", None)
            cv = inspect.getclosurevars(wrapper).nonlocals
            if set(cv.keys()) != {"func"} or cv.get("func") is not ham:
                return False, f"{ten} closure wrapper contextlib.contextmanager khong tro dung __wrapped__"
        if not callable(ham) or getattr(ham, "__name__", None) != ten or getattr(ham, "__module__", None) != mt.__name__:
            return False, f"{ten} sai ten/module"
        if getattr(ham, "__closure__", None) is not None:
            return False, f"{ten} co __closure__ khac None"
        co_ast, co_rt = ds_co[0], getattr(ham, "__code__", None)
        if not isinstance(co_rt, types.CodeType):
            return False, f"{ten} khong co __code__"
        if _chu_ky_code(co_rt, gom_dong=True) != _chu_ky_code(co_ast, gom_dong=True):
            return False, f"{ten} lech bytecode/bang ngoai le/hang so/dong dinh nghia so voi AST nguon T"
        try:
            md_ast = _tinh_mac_dinh_ast(fn, ns_t)
        except Exception as e:
            return False, f"{ten} khong tinh duoc mac dinh tu AST ({type(e).__name__}: {e})"
        md_rt = _chu_ky_mac_dinh_rt(ham)
        if md_rt != md_ast:
            return False, f"{ten} lech tham so mac dinh runtime {md_rt} so voi AST nguon T {md_ast}"
        la_ngoai_vung_sua = (
            ten not in DUOC_SUA_CO_SAN
            and ten not in CA_MOI
            and ten not in DUOC_THEM_CO_DINH
            and not MAU_HELPER_MOI.match(ten)
        )
        if co_b is not None and la_ngoai_vung_sua:
            ds_b = co_b.get(ten, [])
            if len(ds_b) != 1 or _chu_ky_code(co_rt, gom_dong=False) != _chu_ky_code(ds_b[0], gom_dong=False):
                return False, f"{ten} lech bytecode runtime so voi ban goc B"
            fn_b = fn_b_theo_ten.get(ten) if fn_b_theo_ten else None
            if fn_b is None or (
                [ast.dump(x) for x in fn_b.args.defaults],
                [ast.dump(x) if x is not None else None for x in fn_b.args.kw_defaults],
            ) != (
                [ast.dump(x) for x in fn.args.defaults],
                [ast.dump(x) if x is not None else None for x in fn.args.kw_defaults],
            ):
                return False, f"{ten} lech tham so mac dinh AST so voi ban goc B"
        return True, ""

    # 1. Mọi hàm cấp mô-đun trong AST nguồn T (gồm toàn bộ 249 hàm ngoài vùng sửa, 3 hàm sửa, CA mới và helper mới)
    for ten in fn_theo_ten:
        ok, ly = _khop_ham(ten, getattr(mt, ten, None))
        if not ok:
            return False, f"ham cap mo-dun {ly}"
    # 2. Đối chiếu mọi phần tử trong CA trỏ đúng đối tượng hàm cấp mô-đun
    for k, ham in mt.CA.items():
        if getattr(mt, k, None) is not ham:
            return False, f"CA[{k!r}] khong trung doi tuong ham o cap mo-dun T"
        if k not in fn_theo_ten:
            return False, f"CA[{k!r}] khong co trong AST cap mo-dun T"
    # 3. Bắt buộc có đủ 8 hàm lõi và 2 helper mới trên T (không bỏ qua khi vắng)
    for ten in HAM_LOI_RUNTIME + ("ly_do_nen_hong", "chay_nen"):
        if ten not in fn_theo_ten or not hasattr(mt, ten):
            return False, f"thieu ham bat buoc tren T: {ten}"
        ok, ly = _khop_ham(ten, getattr(mt, ten))
        if not ok:
            return False, f"ham bat buoc {ly}"
    return True, ""


def tinh_dong_kiem_ke_doc_lap(vb_t, ca_ds, dot_bien_ds):
    """Tính độc lập dòng `KIEM KE:` từ AST của T, danh sách ca và danh sách đột biến (không tin `mt.dong_kiem_ke()`)."""
    cay = ast.parse(vb_t)
    ca_tap = set(ca_ds)
    cham_noi_tang = set()
    for nut in cay.body:
        if isinstance(nut, ast.FunctionDef) and nut.name in ca_tap:
            for x in ast.walk(nut):
                ten_x = x.id if isinstance(x, ast.Name) else (x.value if isinstance(x, ast.Constant) else None)
                if ten_x in DAU_HIEU_TU_KIEM:
                    cham_noi_tang.add(nut.name)
    nhom = {"hanh_vi": [], "cau_truc_yaml": [], "so_dang_ky": [], "tu_kiem": []}
    for ten in ca_ds:
        if ten in cham_noi_tang:
            nhom["tu_kiem"].append(ten)
        elif ten.startswith("t"):
            nhom["hanh_vi"].append(ten)
        elif ten.startswith("y"):
            nhom["cau_truc_yaml"].append(ten)
        elif ten.startswith("k"):
            nhom["so_dang_ky"].append(ten)
        else:
            raise ValueError(f"ca {ten!r} khong thuoc nhom nao")
    theo_tep = {}
    for _, (tep, _), *_ in dot_bien_ds:
        t_str = str(tep)
        theo_tep[t_str] = theo_tep.get(t_str, 0) + 1
    return (
        "KIEM KE: ca "
        + " + ".join(f"{k}={len(v)}" for k, v in nhom.items())
        + f" = {len(ca_ds)}"
        + " · dot bien "
        + " + ".join(f"{t}={n}" for t, n in sorted(theo_tep.items()))
        + f" = {len(dot_bien_ds)}"
    )


def kiem_noi_dung_log(noi_dung, rc_chay, n_ca, n_db, n_rc, n_tk, dong_kiem_ke_mong):
    """Kiểm chặt đầu ra trọn bộ: không rỗng, rc=0, đúng 1 dòng và khớp trọn nội dung cho từng họ (gồm KIEM KE)."""
    if not noi_dung or not noi_dung.strip():
        return [("log không rỗng và rc 0", False)]
    cac_dong = noi_dung.replace("\r\n", "\n").rstrip("\n").split("\n")
    dong = [("rc chạy trọn bộ bằng 0", rc_chay == 0)]
    mong = [
        ("CA: ", f"CA: {n_ca}/{n_ca} dat · 0 do · 0 hong"),
        ("DOT BIEN: ", f"DOT BIEN: {n_db}/{n_db} bi giet dung ly do"),
        ("KIEM KE:", dong_kiem_ke_mong),
        ("TU KIEM PHAN HANG: ", f"TU KIEM PHAN HANG: DAT ({n_rc} mau rc, {n_tk} dot bien that)"),
        ("TONG: ", "TONG: DAT"),
    ]
    for tien_to, dung in mong:
        khop_ho = [x for x in cac_dong if x.startswith(tien_to)]
        dong.append((f"đúng 1 dòng họ `{tien_to.strip()}` và khớp đầy đủ", khop_ho == [dung]))
    bo_qua = [x for x in cac_dong if "DOT BIEN: BO QUA" in x]
    dong.append(("không chạy ở chế độ bỏ qua đột biến", not bo_qua))
    loi = [x for x in cac_dong if re.match(r"^\[(DO|HONG|DOT BIEN KHONG BI GIET DUNG|TU KIEM)\]", x)]
    dong.append(("log không có dòng lỗi", not loi))
    return dong


def chay_a3a(kho, b_ref, t_ref):
    b = git(kho, "rev-parse", "--verify", b_ref + "^{commit}").decode().strip()
    t = git(kho, "rev-parse", "--verify", t_ref + "^{commit}").decode().strip()
    with tempfile.TemporaryDirectory(prefix="wp1967_b_") as x, tempfile.TemporaryDirectory(prefix="wp1967_t_") as y:
        mb, mt = nap(kho, b, x, "nen_b"), nap(kho, t, y, "ung_vien_t")
        vb_b = (Path(x) / TEP).read_text(encoding="utf-8")
        vb_t = (Path(y) / TEP).read_text(encoding="utf-8")
        ok_ast, ly_do_ast = kiem_ast_mo_dun(vb_b, vb_t)
        ok_rb, ly_do_rb = kiem_rang_buoc_runtime(mt, vb_t, vb_b)
        ok_db, ly_do_db = kiem_dot_bien_tren_t(mb, mt, x, y)
        ok_tk = kiem_tu_kiem(mb, mt, x, y)
        cb, ct = list(mb.CA), list(mt.CA)
        n_db_b, n_db_t = len(mb.DOT_BIEN), len(mt.DOT_BIEN)
        n_rc, n_tk = len(mt.MAU_RC), len(mt.TU_KIEM_DOT_BIEN)
        dong_kk_mong = tinh_dong_kiem_ke_doc_lap(vb_t, ct, list(mt.DOT_BIEN))
        ok_kk = (mt.dong_kiem_ke() == dong_kk_mong)
    doi = git(kho, "diff", "--no-renames", "--name-only", b, t).decode().split()
    dong = [
        ("chỉ một tệp đổi", doi == [TEP]),
        (f"bảo toàn AST cấp mô-đun ngoài vùng cho phép{(': ' + ly_do_ast) if ly_do_ast else ''}", ok_ast),
        (f"ràng buộc bytecode runtime với AST nguồn T hợp lệ{(': ' + ly_do_rb) if ly_do_rb else ''}", ok_rb),
        ("ca của B còn đủ, đúng thứ tự", [x for x in ct if x not in CA_MOI] == cb),
        ("T thêm đúng ca đã khai", set(ct) - set(cb) == CA_MOI and len(ct) == len(cb) + len(CA_MOI)),
        (f"đột biến B bảo toàn hiệu lực có neo vị trí trên T và đột biến mới hợp lệ{(': ' + ly_do_db) if ly_do_db else ''}", ok_db),
        ("dòng KIEM KE của T khớp kiểm kê tính độc lập", ok_kk),
        ("bộ tự kiểm phân hạng không đổi", ok_tk),
    ]
    thong_tin = {
        "b": b, "t": t, "n_ca_b": len(cb), "n_ca_t": len(ct),
        "n_db_b": n_db_b, "n_db_t": n_db_t, "n_rc": n_rc, "n_tk": n_tk,
        "dong_kk_mong": dong_kk_mong,
    }
    return dong, thong_tin


def _nam_trong(con, cha):
    try:
        Path(con).resolve().relative_to(Path(cha).resolve())
        return True
    except ValueError:
        return False


def main(argv):
    sys.dont_write_bytecode = True
    p = argparse.ArgumentParser(description="Kiểm A3a/A3b của wp1967-nen r2")
    sub = p.add_subparsers(dest="lenh", required=True)
    for ten in ("a3a", "a3b"):
        sp = sub.add_parser(ten)
        sp.add_argument("kho")
        sp.add_argument("b")
        sp.add_argument("t")
        if ten == "a3b":
            sp.add_argument("--ra-log", required=True, help="đường dẫn tệp log ngoài kho (bắt buộc)")
    a = p.parse_args(argv)

    if a.lenh == "a3b":
        ra_log = a.ra_log.strip()
        if not ra_log:
            print("KHÔNG ĐO ĐƯỢC: --ra-log rỗng")
            return 2
        if _nam_trong(ra_log, a.kho):
            print("KHÔNG ĐO ĐƯỢC: --ra-log phải nằm NGOÀI thư mục kho")
            return 2

    dong, tt = chay_a3a(a.kho, a.b, a.t)
    bien_nhan = None
    if a.lenh == "a3b":
        if all(x[1] for x in dong):
            head_truoc = git(a.kho, "rev-parse", "--verify", "HEAD").decode().strip()
            tree_truoc = git(a.kho, "rev-parse", "--verify", "HEAD^{tree}").decode().strip()
            sach_truoc = git(a.kho, "status", "--porcelain") == b""
            tree_t = git(a.kho, "rev-parse", "--verify", tt["t"] + "^{tree}").decode().strip()
            if head_truoc != tt["t"] or tree_truoc != tree_t or not sach_truoc:
                print(f"KHÔNG ĐO ĐƯỢC: kho phải đứng sạch ở đúng T ({tt['t']}); thực tế HEAD={head_truoc} sach={sach_truoc}")
                return 2
            env = {k: v for k, v in os.environ.items() if k not in ("CI_DUONG_NHANH_CHE_DO", "CI_DUONG_NHANH_CAY")}
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            lenh_chay = [sys.executable, "-B", TEP]
            t0 = time.monotonic()
            r = subprocess.run(lenh_chay, cwd=str(a.kho), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            thoi_gian = round(time.monotonic() - t0, 2)
            head_sau = git(a.kho, "rev-parse", "--verify", "HEAD").decode().strip()
            tree_sau = git(a.kho, "rev-parse", "--verify", "HEAD^{tree}").decode().strip()
            sach_sau = git(a.kho, "status", "--porcelain") == b""
            log_path = Path(ra_log).resolve()
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_path.write_bytes(r.stdout)
            log_sha = hashlib.sha256(r.stdout).hexdigest()
            noi_dung = r.stdout.decode("utf-8", "replace")
            dong.append(("kho giữ nguyên HEAD/tree và sạch sau khi chạy", head_sau == tt["t"] and tree_sau == tree_t and sach_sau))
            dong += kiem_noi_dung_log(noi_dung, r.returncode, tt["n_ca_t"], tt["n_db_t"], tt["n_rc"], tt["n_tk"], tt["dong_kk_mong"])
            dat_tat = all(x[1] for x in dong)
            bien_nhan = {
                "base": tt["b"],
                "head": tt["t"],
                "tree": tree_t,
                "clean_before": sach_truoc,
                "clean_after": sach_sau,
                "command": lenh_chay,
                "rc": r.returncode,
                "elapsed_s": thoi_gian,
                "log_path": str(log_path),
                "log_sha256": log_sha,
                "ca": f"{tt['n_ca_b']}->{tt['n_ca_t']}",
                "dot_bien": f"{tt['n_db_b']}->{tt['n_db_t']}",
                "dong_kiem_ke": tt["dong_kk_mong"],
                "ket_qua": "DAT" if dat_tat else "TRUOT",
            }
            Path(str(log_path) + ".receipt.json").write_text(json.dumps(bien_nhan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for ten, dat in dong:
        print(("ĐẠT   " if dat else "TRƯỢT ") + ten)
    dat = all(x[1] for x in dong)
    duoi = f" log_sha256={bien_nhan['log_sha256']} thoi_gian_giay={bien_nhan['elapsed_s']}" if bien_nhan else ""
    print(f"KET QUA: {'DAT' if dat else 'TRUOT'} B={tt['b']} T={tt['t']} ca {tt['n_ca_b']}->{tt['n_ca_t']} dot bien {tt['n_db_b']}->{tt['n_db_t']}{duoi}")
    return 0 if dat else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (RuntimeError, OSError, IndexError, AttributeError, AssertionError, ValueError) as e:
        print(f"KHÔNG ĐO ĐƯỢC: {type(e).__name__}: {e}")
        raise SystemExit(2)

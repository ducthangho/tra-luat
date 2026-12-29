"""do_don_dieu.py OPS MA_NEN [REGEX_CA] [KET_QUA.json]: mỗi lần một ca của bộ test gọi công cụ, chạy khô CẢ bản thử lẫn mã nền trên cùng
trạng thái (chụp thư mục của ca trước mỗi lần chạy khô, chạy xong trả lại nguyên) rồi xếp cặp ấy vào đúng một ô:
  so          cả hai chạy hết: thứ bản thử sẽ làm phải là tập con của nền, thừa là VI PHẠM
  cung_dung   cả hai dừng cả lượt
  chi_nen     nền dừng mà bản thử chạy tiếp: VI PHẠM, kể cả khi bản thử không định làm gì
  chi_moi     bản thử dừng mà nền không: chỉ được ở các ca trong DUOC_DUNG, ngoài ra là VI PHẠM
Lời gọi không chạy được, hay ca hỏng trước hoặc giữa các lời gọi, là KHÔNG ĐO ĐƯỢC. Thoát 0: đạt · 3: có vi phạm · 4: có chỗ không đo được, hay chưa so được mục nào."""
import json, os, re, shutil, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(sys.argv[1])); import don_rac_test as T
MOI, NEN, goc = T.MA["don_rac"], T.Path(sys.argv[2]).resolve(), T.Kho.chay
DUOC_DUNG = {"r2162a", "r2162b", "r2162c", "r2162d", "r2162h"}
khoa, tl, dem, muc = threading.Lock(), threading.local(), dict.fromkeys(("so", "cung_dung", "chi_nen", "chi_moi"), 0), 0
vi_pham, khong_do, phu = [], [], {}


class MaTheoLuong(dict):
    def __getitem__(self, k):
        return getattr(tl, "ma", MOI) if k == "don_rac" else super().__getitem__(k)


T.MA = MaTheoLuong(T.MA)


def lam(k, a, kw, ma):
    """(rc, tập việc sẽ làm; None khi không có biên nhận)."""
    tl.ma = ma
    anh = T.Path(tempfile.mkdtemp(prefix="don_dieu_")) / "a"
    shutil.copytree(k.t, anh, symlinks=True)
    try:
        rc, d, _ = goc(k, *a, **{**kw, "ap": False, "rc_mong": None, "cho_sap": True})
        return rc, None if d is None else {(m["loai"], m["dich"]) for m in d["muc"] if m["trang_thai"] == "se_lam"}
    finally:
        tl.ma = MOI
        for x in k.t.iterdir():
            x.unlink() if x.is_symlink() or not x.is_dir() else shutil.rmtree(x)
        shutil.copytree(anh, k.t, symlinks=True, dirs_exist_ok=True); shutil.rmtree(anh.parent); k.doc()


def chay(k, *a, **kw):
    global muc
    tl.so = getattr(tl, "so", 0) + 1
    ten = f"{tl.ca}#{tl.so}"
    (r1, m), (r0, n) = lam(k, a, kw, MOI), lam(k, a, kw, NEN)
    with khoa:
        phu[tl.ca] = phu.get(tl.ca, 0) + 1
        o = "so" if m is not None and n is not None else "cung_dung" if m is None and n is None else "chi_nen" if n is None else "chi_moi"
        dem[o] += 1
        if o == "so":
            muc += len(m)
            if m - n or r1 != r0: vi_pham.append((ten, o, r1, r0, sorted(m - n)))
        elif o == "chi_nen" or o == "chi_moi" and tl.ca[:6] not in DUOC_DUNG:
            vi_pham.append((ten, o, r1, r0, sorted(m or [])))
    return goc(k, *a, **kw)


T.Kho.chay = chay


def ca(t):
    tl.ca, tl.so = t, 0
    try: T.CA[t]()
    except BaseException as e:
        with khoa: khong_do.append((t, tl.so, f"{type(e).__name__}: {e}"[:200]))


ds = [t for t in T.CA if re.search(sys.argv[3] if len(sys.argv) > 3 else "", t)]
with ThreadPoolExecutor(6) as ex: list(ex.map(ca, ds))
rc = 3 if vi_pham else 4 if khong_do or not muc else 0
print(json.dumps({"rc": rc, "ca": len(ds), "ca_co_goi": len(phu), **dem, "muc": muc, "vi_pham": vi_pham, "khong_do_duoc": khong_do}, ensure_ascii=False))
if len(sys.argv) > 4: T.Path(sys.argv[4]).write_text(json.dumps(phu, ensure_ascii=False, indent=1), encoding="utf-8")
sys.exit(rc)

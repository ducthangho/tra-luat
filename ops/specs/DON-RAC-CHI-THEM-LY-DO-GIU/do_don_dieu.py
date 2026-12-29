"""do_don_dieu.py OPS MA_NEN: mỗi lần một ca của bộ test gọi công cụ, chạy khô CẢ bản thử lẫn mã nền trên cùng trạng thái rồi so.
Đòi: mọi thứ bản thử sẽ gỡ, xoá, đóng thì mã nền cũng sẽ làm. Mã nền dừng cả lượt thì không so được, đếm riêng."""
import os, sys, json, threading
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(sys.argv[1])); import don_rac_test as T
MOI, NEN, goc = T.MA["don_rac"], T.Path(sys.argv[2]).resolve(), T.Kho.chay
khoa, chi_moi, dem, sai, ten = threading.Lock(), {}, dict(so=0, muc=0, nen_dung=0, moi_dung=0, khong_goi_duoc=0), [], threading.local()


class MaTheoLuong(dict):
    def __getitem__(self, k):
        return getattr(ten, "ma", MOI) if k == "don_rac" else super().__getitem__(k)


T.MA = MaTheoLuong(T.MA)


def lam(k, a, kw, ma):
    ten.ma = ma
    try:
        rc, d, _ = goc(k, *a, **{**kw, "ap": False, "rc_mong": None, "cho_sap": True})
    except Exception:
        return None, None
    finally:
        ten.ma = MOI
    return rc, None if d is None else {(m["loai"], m["dich"]) for m in d["muc"] if m["trang_thai"] == "se_lam"}


def chay(k, *a, **kw):
    (r1, m), (r0, n) = lam(k, a, kw, MOI), lam(k, a, kw, NEN)
    with khoa:
        if r1 is None or r0 is None: dem["khong_goi_duoc"] += 1
        elif m is None:
            dem["moi_dung"] += 1
            if n is not None: chi_moi[ten.ca] = chi_moi.get(ten.ca, 0) + 1
        elif n is None: dem["nen_dung"] += 1
        else:
            dem["so"] += 1; dem["muc"] += len(m)
            if m - n: sai.append((ten.ca, sorted(m - n)))
    return goc(k, *a, **kw)


T.Kho.chay = chay


def ca(t):
    ten.ca = t
    try: T.CA[t]()
    except BaseException: pass      # ca chấm việc khác; ở đây chỉ so hai bản


with ThreadPoolExecutor(6) as ex: list(ex.map(ca, T.CA))
print(json.dumps(dem), "vuot nen:", sai, "chi ban thu dung:", json.dumps(chi_moi))
sys.exit(3 if sai else 0 if dem["so"] and dem["muc"] else 4)

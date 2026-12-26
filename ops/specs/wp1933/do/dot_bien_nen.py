"""python dot_bien_nen.py <checkout có bộ test cần đo> <checkout T>: phép đối chứng M-02 của đặc tả wp1933.
Lấy ba đột biến mới từ `DB` của T, chạy ca đích của bộ test ở checkout thứ nhất trên router đã đột biến. In một dòng cho mỗi tên; `khong` là router nguyên bản."""
import importlib.util, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
TEN = ("F14_dau_ra_dau_rong_thi_thoi", "F14_nhan_dau_ra_rong", "F14_nhan_het_chuoi"); DICH = "ragy_b1_san_phien_ban_va_bien_nhan"
def nap(goc, ten):
    p = Path(goc).resolve() / ".claude" / "dev" / "agy_route_test.py"; sp = importlib.util.spec_from_file_location(ten, p)
    m = importlib.util.module_from_spec(sp); sys.modules[ten] = m; sp.loader.exec_module(m); return m
do, t = nap(sys.argv[1], "do_t"), nap(sys.argv[2], "ung_vien_t"); nguon = do.MODUN_GOC.read_text(encoding="utf-8")
cap = {x[0]: x[1:3] for x in t.DB if x[0] in TEN and x[3] == DICH}; ca = next(c for c in do.CA if c.__name__ == DICH)
if set(cap) != set(TEN) or any(nguon.count(a) != 1 for a, _ in cap.values()): sys.exit("THIEU DOT BIEN hay mo neo khong khop dung mot lan")
for ten, (cu, moi) in {"khong": ("", ""), **cap}.items():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        q = Path(td) / ".claude" / "dev" / "agy_route.py"; q.parent.mkdir(parents=True); (Path(td) / "ops").mkdir()
        shutil.copy2(do.GOC.parents[1] / "ops" / "cloud_agent_creds.py", Path(td) / "ops")
        q.write_text(nguon.replace(cu, moi) if cu else nguon, encoding="utf-8"); loi = do.chay_ca(ca, q)
        print(ten, "XANH" if loi is None else f"DO {type(loi).__name__} {getattr(loi, 'ca', '')}", flush=True)

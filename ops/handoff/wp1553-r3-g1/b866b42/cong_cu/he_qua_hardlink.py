"""Driver ngoài kho: hệ quả HARDLINK của L8, đo bằng fixture `thu_lk` của bộ test trên một gốc cho trước (mã sản phẩm của gốc ấy).
  he_qua_hardlink.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py>"""
import importlib.util, os, sys
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
M = T.G()
with T.thu_lk() as (tep, p):
    print("cay provenance khong hardlink:", M.kiem_tep(tep, p))
    os.link(p / "t.txt", p / "t-hardlink.txt")
    print("them hardlink thuong t-hardlink.txt -> t.txt (khong loi khai, khong link nao nhac toi):", M.kiem_tep(tep, p))
    if not hasattr(M, "_ten"):
        sys.exit(print("(ma nay chua co _ten)") or 0)
    d = M._ten(p)
    print("_ten(p):", {k: (None if v is None else "lstat") for k, v in sorted(d.items())} if isinstance(d, dict) else sorted(d))
    print("_tep_trong(p, 't.txt'):", M._tep_trong(p, "t.txt") and "duong dan", "| _tep_trong(p, 'sub/t.txt'):", M._tep_trong(p, "sub/t.txt") and "duong dan")

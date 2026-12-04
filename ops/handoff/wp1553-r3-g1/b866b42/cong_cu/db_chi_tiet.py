"""Driver ngoài kho: với mỗi đột biến (tên/tiền tố) của DOT_BIEN, in hạng và DÒNG assertion đã giết nó (đo ca đích chết Ở ĐÂU, không chỉ chết hay không).
  db_chi_tiet.py <gốc kho> <tên hoặc tiền tố>..."""
import importlib.util, sys
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); chon = sys.argv[2:]
sys.dont_write_bytecode = True
sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
xau = n = 0
for ten, cu, moi, dich in T.DOT_BIEN:
    if any(ten == c or ten.startswith(c) for c in chon):
        n += 1; h, ct = T.chay_dot_bien(ten, cu, moi, dich); xau += h != "GIET"; print(f"{ten}\t{dich}\t{h}\t{str(ct).strip()[:260]}")
print(f"DOT BIEN TAP: {n - xau}/{n}"); sys.exit(0 if n and not xau else 1)

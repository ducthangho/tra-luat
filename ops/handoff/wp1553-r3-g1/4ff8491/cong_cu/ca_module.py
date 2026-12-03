"""Driver ngoài kho: chạy mọi ca (hoặc ca có tiền tố cho trước) của ops/gate_output_doi_chieu_test.py, KHÔNG chạy đột biến. `db <tên…>`: chạy đột biến theo tên/tiền tố."""
import importlib.util, sys
from pathlib import Path
goc = Path(sys.argv[1]).resolve(); chon = sys.argv[2:]
sys.dont_write_bytecode = True
sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
if chon[:1] == ["db"]:
    xau = n = 0
    for ten, cu, moi, dich in T.DOT_BIEN:
        if any(ten == c or ten.startswith(c) for c in chon[1:]):
            n += 1; h, ct = T.chay_dot_bien(ten, cu, moi, dich); xau += h != "GIET"; print(ten, h, "" if h == "GIET" else ct)
    print(f"DOT BIEN TAP: {n - xau}/{n}"); sys.exit(0 if n and not xau else 1)
kq = [(t, *T.chay_ca(t)) for t in T.CA if not chon or any(t.startswith(c) for c in chon)]
for t, rc, d in kq:
    if rc: print(d[:1500])
print(f"CA TAP: {sum(rc == 0 for _, rc, _ in kq)}/{len(kq)}")
sys.exit(0 if kq and all(rc == 0 for _, rc, _ in kq) else 1)

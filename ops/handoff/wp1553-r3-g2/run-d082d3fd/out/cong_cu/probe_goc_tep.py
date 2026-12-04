"""Driver ngoài kho: `_tep_trong(gốc, t)` khi GỐC là TỆP THƯỜNG (hoặc thư mục) và t không còn thành phần nào ("", ".").
  probe_goc_tep.py <gốc có ops/gate_output_doi_chieu.py>…"""
import importlib.util, os, sys, tempfile
from pathlib import Path
for goc in sys.argv[1:]:
    sys.dont_write_bytecode = True
    sp = importlib.util.spec_from_file_location("godc_goc_tep", Path(goc) / "ops/gate_output_doi_chieu.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    with tempfile.TemporaryDirectory(prefix="godc_goc_tep_") as thu:
        tep, tm = Path(thu) / "tep.txt", Path(thu) / "tm"
        tep.write_text("x"); tm.mkdir(); (tm / "a.txt").write_text("x")
        lk = Path(thu) / "lk"; os.symlink(tep, lk)
        print(f"== {goc}")
        for nhan, g in (("goc la TEP THUONG", tep), ("goc la THU MUC", tm), ("goc la SYMLINK toi tep", lk)):
            for t in ("", ".", "./", "a.txt", "tep.txt"):
                try:
                    r = m._tep_trong(g, t)
                    r = None if r is None else "TRA " + os.path.relpath(r, thu)
                except Exception as e:  # noqa: BLE001
                    r = f"NEM {type(e).__name__}"
                print(f"KQ {nhan} | t={t!r} = {r}")

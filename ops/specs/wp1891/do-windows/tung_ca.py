"""A3 wp1891: đi qua CAC_CA theo thứ tự, gọi chay(ca, NGUON) cho từng ca, ghi từng ID."""
import importlib.util, json, sys, traceback
from pathlib import Path
sys.dont_write_bytecode = True
tep, sha, ra = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
sys.path.insert(0, str(tep.parent))
sp = importlib.util.spec_from_file_location("launcher_agy_test", tep); m = importlib.util.module_from_spec(sp); sys.modules["launcher_agy_test"] = m; sp.loader.exec_module(m)
kq = []
for ca in m.CAC_CA:
    try: m.chay(ca, m.NGUON); k = "passed"
    except BaseException: k = "failed"; traceback.print_exc()
    kq.append({"id": ca.__name__, "ket_qua": k}); print(ca.__name__, k, flush=True)
ra.write_text(json.dumps({"sha": sha, "os": "Windows" if sys.platform == "win32" else sys.platform, "tests": kq}, ensure_ascii=False, indent=1), encoding="utf-8")
ids = [x["id"] for x in kq]
ok = bool(ids) and len(ids) == len(set(ids)) == len(m.CAC_CA) and set(ids) == {c.__name__ for c in m.CAC_CA} and all(x["ket_qua"] == "passed" for x in kq)
print(f"TUNG_CA {len(ids)} ok={ok} dot_bien={len(m.DOT_BIEN) + len(m.DOT_BIEN_ROUTE)}"); sys.exit(0 if ok else 1)

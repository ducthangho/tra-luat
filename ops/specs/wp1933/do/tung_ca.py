"""python tung_ca.py <checkout> <sha> <tep json ra>: chạy từng ca của bốn bộ agy, ghi từng ID theo khuôn cổng K6 đọc.
`chay_ca` của agy_route_test TRẢ VỀ ngoại lệ; ba bộ kia NÉM. Hai quy ước xử riêng."""
import contextlib, importlib.util, json, subprocess, sys, tempfile, traceback
from pathlib import Path
sys.dont_write_bytecode = True
goc, sha, ra = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
g = lambda *a: subprocess.run(["git", "-C", str(goc), *a], check=True, capture_output=True, text=True).stdout.strip()
if g("rev-parse", "HEAD") != sha or g("status", "--porcelain"): sys.exit("SAI CAY")
dev = goc / ".claude" / "dev"; sys.path.insert(0, str(dev))
def nap(ten):
    sp = importlib.util.spec_from_file_location(ten, dev / f"{ten}.py"); m = importlib.util.module_from_spec(sp); sys.modules[ten] = m; sp.loader.exec_module(m); return m
def nem(loi):
    if loi is not None: raise loi
def tam(m, ca):
    with tempfile.TemporaryDirectory() as td: ca(m.NGUON, td)
BO = {"agy_route_test": ("CA", lambda m, ca: nem(m.chay_ca(ca, m.MODUN_GOC))), "launcher_agy_test": ("CAC_CA", lambda m, ca: m.chay(ca, m.NGUON)),
      "launcher_agy_run_test": ("CAC_CA", tam), "launcher_agy_api_test": ("CAC_CA", tam)}
kq, so = [], {}
for ten, (bien, goi) in BO.items():
    m = nap(ten); cac = getattr(m, bien); so[ten] = len(cac)
    for ca in cac:
        try: goi(m, ca); k = "passed"
        except BaseException: k = "failed"; traceback.print_exc()
        kq.append({"id": f"{ten}::{ca.__name__}", "ket_qua": k}); print(kq[-1]["id"], k, flush=True)
ra.write_text(json.dumps({"sha": sha, "os": "Windows" if sys.platform == "win32" else sys.platform, "tests": kq}, ensure_ascii=False, indent=1), encoding="utf-8")
ids = [x["id"] for x in kq]; ok = all(so.values()) and len(ids) == len(set(ids)) == sum(so.values()) and all(x["ket_qua"] == "passed" for x in kq)
print(f"TUNG_CA {len(ids)} {so} ok={ok}"); sys.exit(0 if ok else 1)

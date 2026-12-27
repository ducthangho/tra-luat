"""python tung_ca.py <checkout> <sha> <tệp json ra>: chạy từng ca của tập bắt buộc ở đặc tả wp2018, ghi từng ID theo khuôn cổng K6 đọc. Ca bỏ qua ghi `skipped`, không tính là đạt."""
import importlib.util, json, subprocess, sys, traceback
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stderr.reconfigure(encoding="utf-8", errors="replace")
CA = ("t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con", "r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO", "t117_moi_mau_dot_bien_phai_khop_DUNG_MOT_cho", "r1757_neo_va_bo_chan")
goc, sha, ra = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
g = lambda *a: subprocess.run(["git", "-C", str(goc), *a], check=True, capture_output=True, text=True).stdout.strip()
if g("rev-parse", "HEAD") != sha or g("status", "--porcelain"): sys.exit("SAI CAY")
dev = goc / ".claude" / "dev"; sys.path.insert(0, str(dev))
sp = importlib.util.spec_from_file_location("launcher_test", dev / "launcher_test.py"); t = importlib.util.module_from_spec(sp); sys.modules["launcher_test"] = t; sp.loader.exec_module(t)
t.kiem_registry(t.CA); co, kq = {c.__name__: c for c in t.CA}, []
for ten in CA:
    loi = None
    try:
        with t._co_lap_toan_cuc(): k = "skipped" if isinstance(co[ten](), str) else "passed"   # như vòng chạy của launcher_test.py: ca bỏ qua trả về một chuỗi
    except Exception as e: k, loi = "failed", f"{type(e).__name__}: {e}"[:300]; traceback.print_exc()
    kq.append({"id": f"launcher_test::{ten}", "ket_qua": k} | ({"loi": loi} if loi else {})); print(kq[-1]["id"], k, loi or "", flush=True)
ra.write_text(json.dumps({"sha": sha, "os": "Windows" if sys.platform == "win32" else sys.platform, "tests": kq}, ensure_ascii=False, indent=1), encoding="utf-8")
n = sum(x["ket_qua"] == "passed" for x in kq); print(f"TUNG_CA {n}/{len(CA)}"); sys.exit(0 if n == len(CA) else 1)

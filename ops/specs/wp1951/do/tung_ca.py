"""python tung_ca.py <checkout> <sha> <tệp json ra> [nen]: chạy từng ca của tập bắt buộc ở đặc tả wp1951, ghi từng ID theo khuôn cổng K6 đọc. Ca bỏ qua ghi `skipped`, không tính là đạt.
Có `nen` (chạy trên B): rc 0 cả khi t56 đỏ vì đúng `con khong chay`, lỗi mà packet chữa."""
import importlib.util, json, subprocess, sys, traceback
from pathlib import Path
sys.dont_write_bytecode = True
CA = ("t13_prompt_khop", "t14_prompt_lech_bi_chan", "t15_prompt_rong_bi_chan_du_sha_dung", "t18_prompt_utf8_tinh_sha_theo_BYTE", "t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con",
      "t65_run_root_TUONG_DOI_van_giao_duoc_ban_chup_cho_con", "t71_ban_chup_prompt_phai_KIN_va_bi_XOA",
      "r12_prompt_doi_ngay_sau_preflight_phai_DO", "r16_consumer_doc_dung_byte_va_trao_snapshot_cung_co_phai_DO")
goc, sha, ra = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
g = lambda *a: subprocess.run(["git", "-C", str(goc), *a], check=True, capture_output=True, text=True).stdout.strip()
if g("rev-parse", "HEAD") != sha or g("status", "--porcelain"): sys.exit("SAI CAY")
dev = goc / ".claude" / "dev"; sys.path.insert(0, str(dev))
sp = importlib.util.spec_from_file_location("launcher_test", dev / "launcher_test.py"); t = importlib.util.module_from_spec(sp); sys.modules["launcher_test"] = t; sp.loader.exec_module(t)
co, kq = {c.__name__: c for c in t.CA}, []
for ten in CA:
    loi = None
    try: k = "skipped" if isinstance(co[ten](), str) else "passed"   # như vòng chạy của launcher_test.py: ca bỏ qua trả về một chuỗi
    except Exception as e: k, loi = "failed", f"{type(e).__name__}: {e}"[:300]; traceback.print_exc()
    kq.append({"id": f"launcher_test::{ten}", "ket_qua": k} | ({"loi": loi} if loi else {})); print(kq[-1]["id"], k, loi or "", flush=True)
ra.write_text(json.dumps({"sha": sha, "os": "Windows" if sys.platform == "win32" else sys.platform, "tests": kq}, ensure_ascii=False, indent=1), encoding="utf-8")
n = sum(x["ket_qua"] == "passed" for x in kq); print(f"TUNG_CA {n}/{len(CA)}"); hong = [x for x in kq if x["ket_qua"] != "passed" and not (sys.argv[4:] == ["nen"] and "t56_" in x["id"] and x.get("loi") == "TinHieuChotCa: con khong chay")]; sys.exit(1 if hong else 0)

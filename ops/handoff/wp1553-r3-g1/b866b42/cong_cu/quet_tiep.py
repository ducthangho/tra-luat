"""Driver ngoài kho: chạy bộ quét ghim THEO ĐIỂM DỪNG, vì container của executor khởi động lại giữa chừng và lệnh `do` chỉ ghi kq.jsonl ở CUỐI.
Mỗi hàng kết quả sinh bằng CHÍNH hàm `_mot` của `quet_dot_bien.py`, cùng đối số như `chay()` gọi; ghi nối vào <thư mục ra>/diem-dung.jsonl sau từng đột biến.
Xong hết thì ghi <thư mục ra>/kq.jsonl đúng định dạng và neo của `chay()`; lượt `do` chính thức chạy SAU ĐÓ sẽ nhận lại mọi hàng qua cơ chế resume sẵn có
của công cụ (so neo + (id, sha256)) và in dòng TONG / HOAN_TAT.
  quet_tiep.py <gốc clone> <thư mục ra đã có tat_ca.jsonl do `do` sinh> <số luồng>"""
import concurrent.futures as cf, importlib.util, json, sys, tempfile, threading
from pathlib import Path
goc, ra, ss = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), int(sys.argv[3])
cc = goc / "ops/reviews/wp1236-r10-soan/quet_dot_bien.py"
sp = importlib.util.spec_from_file_location("quet_goc", cc); Q = importlib.util.module_from_spec(sp); sys.modules["quet_goc"] = Q; sp.loader.exec_module(Q)
module, test, kho = goc / "ops/gate_output_doi_chieu.py", (goc / "ops/gate_output_doi_chieu_test.py").resolve(), goc / "ops/reviews/wp1236-r10-soan/kho_dot_bien_reviewer_luot6.jsonl"
man = ra / "tat_ca.jsonl"
ms = [m for m in (json.loads(x) for x in man.read_text(encoding="utf-8").splitlines() if x.strip()) if "src" in m]
assert len({m["id"] for m in ms}) == len(ms) and all(Q._sha(m["src"]) == m["sha256"] for m in ms)
neo = {"cong_cu": Q._sha(cc.read_bytes()), "test": Q._sha(test.read_bytes()), "goc": Q._sha(module.read_bytes()), "manifest": Q._sha(man.read_bytes()),
       "python": ".".join(map(str, sys.version_info[:3])), "kho": Q._sha(kho.read_bytes())}
dd = ra / "diem-dung.jsonl"
cu = {}
if dd.exists():
    dong = [json.loads(x) for x in dd.read_text(encoding="utf-8").splitlines() if x.strip()]
    if dong and dong[0].get("neo") == neo:
        cu = {(k["id"], k.get("sha256")): k for k in dong[1:] if k.get("phan_hang") != "LOI_CHAY"}
if not cu:
    dd.write_text(json.dumps({"neo": neo}) + "\n", encoding="utf-8")
print(f"neo={json.dumps(neo, sort_keys=True)}\ntong {len(ms)} · da co {len(cu)} · con {len(ms) - len(cu)}", flush=True)
khoa = threading.Lock()
with tempfile.TemporaryDirectory(prefix="quet_db_") as thu:
    bl = Q._mot(module.read_text(encoding="utf-8"), test, thu)
    if bl["phan_hang"] != "SONG" or not bl["dat"]:
        sys.exit(f"KHONG_DO_DUOC: baseline khong xanh {bl}")
    def lam(m):
        k = dict(Q._mot(m["src"], test, thu, m["id"]), op=m["op"], dong=m.get("dong"), sha256=m["sha256"])
        with khoa, dd.open("a", encoding="utf-8") as f:
            f.write(json.dumps(k, ensure_ascii=False) + "\n"); f.flush()
        return k
    with cf.ThreadPoolExecutor(ss) as ex:
        moi = {(k["id"], k["sha256"]): k for k in ex.map(lam, [m for m in ms if (m["id"], m["sha256"]) not in cu])}
kq = [cu.get((m["id"], m["sha256"])) or moi[(m["id"], m["sha256"])] for m in ms]
(ra / "kq.jsonl").write_text(json.dumps({"neo": neo, "baseline": "SONG", "baseline_ca_dat": bl["dat"], "tap_con": False}) + "\n" + "".join(json.dumps(k, ensure_ascii=False) + "\n" for k in kq), encoding="utf-8")
print("QUET_TIEP_XONG", len(kq), {h: sum(k["phan_hang"] == h for k in kq) for h in ("GIET", "SONG", "VO_CAN", "LOI_CHAY")}, flush=True)

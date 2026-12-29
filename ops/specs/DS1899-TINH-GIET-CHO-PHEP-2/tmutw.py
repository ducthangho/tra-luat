# tmutw.py KHO RA.json : mọi đột biến t2114_* trên Windows, chạy đích `ds1899_tu_kiem` và đối chứng bằng bản test đột biến nạp từ thư mục tạm
import sys, os, json, tempfile, subprocess, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
if len(sys.argv) == 3:
    kho, ra = map(os.path.abspath, sys.argv[1:]); sys.path.insert(0, kho + "/.claude/dev"); import packet_loop_test as T
    ms = [m for m in T.MUTANTS if m.startswith("t2114_")]; kq = {}
    def mot(m):
        p = subprocess.run([sys.executable, "-W", "ignore", __file__, kho, m, "mot"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1500)
        try: return m, json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: return m, {"loi": p.stderr[-600:]}
    with ThreadPoolExecutor(3) as ex:
        for m, r in ex.map(mot, ms): kq[m] = r; print(time.strftime("%H:%M:%S"), m, r.get("dat"), "" if r.get("dat") else json.dumps(r, ensure_ascii=False)[:900], flush=True); json.dump(kq, open(ra, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dat = sum(bool(r.get("dat")) for r in kq.values()); print("dot bien", dat, "/", len(ms)); sys.exit(dat != len(ms))
kho, m = sys.argv[1:3]; os.chdir(kho); sys.path.insert(0, kho + "/.claude/dev"); sys.argv = ["x"]
import importlib.util, packet_loop_test as T
goc = Path(T.__file__).read_bytes().decode("utf-8").replace("\r\n", "\n"); khop = [goc.count(a) for a, _ in T._cap_thay_the(*T.MUTANTS[m][:2])]
for a, b in T._cap_thay_the(*T.MUTANTS[m][:2]): goc = goc.replace(a, b, 1)
with tempfile.TemporaryDirectory(prefix="tw_", ignore_cleanup_errors=True) as d:
    d = Path(d); f = d / "packet_loop_test.py"; f.write_text(goc, encoding="utf-8", newline="\n")
    for x in ("packet_loop.py", "launcher.py"): (d / x).write_bytes((Path(kho) / ".claude/dev" / x).read_bytes())
    sp = importlib.util.spec_from_file_location("dot_bien_t", f); s = importlib.util.module_from_spec(sp); sys.modules[sp.name] = s; sp.loader.exec_module(s); s.HERE, s.ROOT = T.HERE, T.ROOT
    dich = list(T.MUTANTS[m][2]); dc = list(s._doi_chung_khac_ho(dich)); k = s.chay_suite(d / "packet_loop.py", d / "c", chi_chay={*dich, *dc})
print(json.dumps({"dat": khop == [1] * len(khop) and all(s._phan_loai_giet(k.get(x)) == "GIET" for x in dich) and all(x in k and k[x] is None for x in dc), "khop": khop, "dich": {x: [s._phan_loai_giet(k.get(x)), str(k.get(x))[:300]] for x in dich}, "doi_chung": {x: str(k.get(x, "VANG"))[:200] for x in dc}}, ensure_ascii=True))

"""Driver ngoài kho: với mỗi đột biến (tên/tiền tố) của DOT_BIEN, chạy ca đích bằng CHÍNH cơ chế của bộ test (`--mot-ca` + GATE_OUTPUT_DOI_CHIEU_MA),
giữ TOÀN BỘ đầu ra (bộ test chỉ giữ 200 ký tự cuối) và đếm dấu hiệu CRASH trong bằng chứng giết: một đột biến "bị giết" mà bằng chứng chỉ gồm
AttributeError/TypeError/… hay rc 2 của CLI là đột biến chết vì mã đột biến HỎNG, không vì nó cho qua thứ phải chặn.
  db_day_du.py <gốc kho> <thư mục ra> <tên hoặc tiền tố>...
Mỗi đột biến: một dòng TSV `tên  ca  hạng  số_dấu_crash  độ_dài  200 ký tự đầu của dòng DO`, và tệp <thư mục ra>/<tên>.txt chứa đầu ra đủ."""
import importlib.util, os, re, subprocess, sys, tempfile
from pathlib import Path
goc, ra_dir, chon = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), sys.argv[3:]
ra_dir.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_dd_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
src = (goc / "ops/gate_output_doi_chieu.py").read_text(encoding="utf-8")
CRASH = re.compile(r"AttributeError|TypeError|NameError|KeyError|IndexError|UnboundLocalError|không đọc được \(|\(2, |\[2, ")
n = xau = 0
for ten, cu, moi, dich in T.DOT_BIEN:
    if not any(ten == c or ten.startswith(c) for c in chon):
        continue
    n += 1
    ca = [c for c in T.CA if c.split("_")[0] == dich][0]
    with tempfile.TemporaryDirectory(prefix="godc_dd_") as thu:
        db = Path(thu) / f"db_{ten}.py"; db.write_text(src.replace(cu, moi), encoding="utf-8")
        r = subprocess.run([sys.executable, "-B", str(goc / "ops/gate_output_doi_chieu_test.py"), "--mot-ca", ca], capture_output=True,
                           env=dict(os.environ, GATE_OUTPUT_DOI_CHIEU_MA=str(db), PYTHONDONTWRITEBYTECODE="1"), timeout=900)
    ra = (r.stdout + r.stderr).decode("utf-8", "replace")
    h = T.phan_hang(r.returncode, ra, ca); xau += h != "GIET"
    (ra_dir / f"{ten}.txt").write_text(ra, encoding="utf-8")
    do = next((l for l in ra.splitlines() if l.startswith(f"DO:{ca}:")), "")
    print(f"{ten}\t{dich}\t{h}\t{len(CRASH.findall(do))}\t{len(do)}\t{do[len(ca) + 4:204 + len(ca)]}", flush=True)
print(f"DOT BIEN TAP: {n - xau}/{n}"); sys.exit(0 if n and not xau else 1)

"""Driver ngoài kho — M3 Windows lượt 4 (WinError 206): nạp `ops/gate_output_doi_chieu_test.py` N lần trong MỘT tiến trình, đúng cách bộ test L8 nạp
(`importlib.util.spec_from_file_location` + `exec_module`, không đăng ký sys.modules), rồi đo `tempfile.tempdir` sau từng lần nạp.
  probe_nap_lai.py <gốc kho> [N=12]
In: tempdir có đổi so với trước khi nạp không · số thành phần `godc_tam_*` lồng nhau · độ dài đường dẫn (Windows MAX_PATH = 260)."""
import contextlib, importlib.util, io, sys, tempfile
from pathlib import Path
goc, n = Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else 12
sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
truoc = tempfile.tempdir
print(f"python {sys.version.split()[0]} | goc {goc.name} | tempfile.tempdir truoc khi nap: {truoc!r}")
doi = sau_max = dai_max = 0
for i in range(n):
    sp = importlib.util.spec_from_file_location(f"gate_output_doi_chieu_test_py_cho_l8_{i}", goc / "ops/gate_output_doi_chieu_test.py"); mod = importlib.util.module_from_spec(sp)
    with contextlib.redirect_stdout(io.StringIO()):
        sp.loader.exec_module(mod)
    td = tempfile.tempdir
    sau = sum(x.startswith("godc_tam_") for x in Path(td).parts) if td else 0
    doi += td != truoc; sau_max = max(sau_max, sau); dai_max = max(dai_max, len(td or ""))
    if i in (0, n - 1):
        print(f"  sau lan nap {i + 1}: tempdir doi={td != truoc} · do sau godc_tam_={sau} · do dai={len(td or '')}")
    if hasattr(mod, "chay_ca"):
        rc, dong = mod.chay_ca("a209_mien")   # một ca tạo thư mục provenance ngay dưới tempdir
        if i in (0, n - 1):
            print(f"    chay_ca a209_mien rc={rc} · tempdir sau ca == truoc khi nap: {tempfile.tempdir == truoc}")
print(f"KQ so lan nap lam doi tempdir: {doi}/{n} · do sau lon nhat: {sau_max} · do dai lon nhat: {dai_max} · 80 ky tu duoi cung them vao se la {dai_max + 80} (MAX_PATH 260)")
sys.exit(1 if doi or sau_max > 1 else 0)

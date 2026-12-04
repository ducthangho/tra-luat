"""Driver ngoài kho: `lstat` ném một ngoại lệ KHÔNG thuộc OSError/ValueError (RuntimeError) tại một tên trong thư mục provenance / tại gốc.
  probe_ngoai_le_khac.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py>
Mong: không ô nào cho qua (ném lên người gọi, hoặc not_measured, hoặc rc khác 0)."""
import contextlib, importlib.util, io, json, os, sys
from pathlib import Path
from unittest.mock import patch
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_nlk_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(T)
m, t0 = T.G(), T.ten_tep("T-v3-pass")


@contextlib.contextmanager
def bom(duong):
    lstat, st, duong = os.lstat, os.stat, os.fspath(duong)

    def gia(q, *a, **k):
        if os.fspath(q) == duong:
            raise RuntimeError("probe")
        return lstat(q, *a, **k)

    def gia_stat(q, *a, **k):
        if k.get("follow_symlinks") is False and not isinstance(q, int) and os.fspath(q) == duong:
            raise RuntimeError("probe")
        return st(q, *a, **k)
    with patch.object(os, "lstat", gia), patch.object(os, "stat", gia_stat):
        yield


def thu(f):
    try:
        return f()
    except Exception as e:  # noqa: BLE001
        return f"NEM {type(e).__name__}"


with T.ho_so_tam() as prov:
    (prov / "readback-a-issuecomment-123.json").write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
    (prov / "ngoai-cuoc.txt").write_text("x")
    hs = prov.parent / "pr9001-thu-land-evidence.yaml"
    co_hs = hs.exists()
    vao = {"kiem_mien": lambda: m.kiem_mien(T._MIEN, prov, None), "kiem_tep": lambda: list(m.kiem_tep(prov / t0, prov)),
           "kiem_ho_so": lambda: m.kiem_ho_so({"moc_gate_output": f"measured — {t0}"}, prov), "_tep_trong": lambda: m._tep_trong(prov, t0) and "DUONG DAN"}
    print("python", sys.version.split()[0], "| doi chung khong bom:", {k: thu(f) for k, f in vao.items()})
    for nhan, d in (("ten ngoai cuoc trong goc", prov / "ngoai-cuoc.txt"), ("ten duoc hoi", prov / t0), ("chinh goc", prov)):
        with bom(d):
            print(f"KQ RuntimeError tai {nhan}:", {k: thu(f) for k, f in vao.items()})

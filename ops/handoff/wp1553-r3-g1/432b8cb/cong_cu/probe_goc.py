"""Driver ngoài kho — vai GỐC của lưới ẩn số: thư mục do người gọi đưa vào là SYMLINK (phải bị từ chối), rồi bơm ẩn số vào `lstat` của CHÍNH gốc ấy.
  probe_goc.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py>"""
import importlib.util, io, contextlib, json, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_goc_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(T)
m = T.G()

@contextlib.contextmanager
def bom(duong, kieu):
    that, duong = os.lstat, os.fspath(duong)
    def gia(q, *a, **k):
        if kieu != "khong" and os.fspath(q) == duong:
            if kieu == "st_ino 0":
                s = that(q, *a, **k); return os.stat_result((s[0], 0, *s[2:10]))
            raise {"PermissionError": PermissionError(13, "probe", duong), "FileNotFoundError": FileNotFoundError(2, "probe", duong), "ValueError": ValueError("probe")}[kieu]
        return that(q, *a, **k)
    def gia_stat(q, *a, **k):   # pathlib hỏi gốc bằng os.stat(..., follow_symlinks=False), không qua os.lstat
        return gia(q) if k.get("follow_symlinks") is False and kieu != "khong" and os.fspath(q) == duong else that_stat(q, *a, **k)
    that_stat = os.stat
    with patch.object(os, "lstat", gia), patch.object(os, "stat", gia_stat if "--stat" in sys.argv else that_stat):
        yield

def thu(f):
    try:
        return f()
    except Exception as e:  # noqa: BLE001
        return f"NEM {type(e).__name__}"

print("python", sys.version.split()[0], "| bom ca os.stat(follow_symlinks=False)" if "--stat" in sys.argv else "| chi bom os.lstat")
for kieu in ("khong", "PermissionError", "FileNotFoundError", "ValueError", "st_ino 0"):
    with tempfile.TemporaryDirectory(prefix="godc_goc_") as t:   # kiem_mien: gốc là symlink tới thư mục có readback đạt
        that = Path(t) / "that"; that.mkdir(); (that / "readback-a-issuecomment-123.json").write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
        os.symlink(that, Path(t) / "lk", target_is_directory=True)
        with bom(Path(t) / "lk", kieu):
            print(f"kiem_mien, goc symlink | {kieu} =", thu(lambda: m.kiem_mien(T._MIEN, Path(t) / "lk", None)))
        with bom(that, kieu):
            print(f"kiem_mien, goc thuong   | {kieu} =", thu(lambda: m.kiem_mien(T._MIEN, that, None)))
    with T.ho_so_tam() as prov:   # _tep_trong và kiem_tep: gốc provenance là symlink
        lk = prov.parent / "lk"; os.symlink(prov, lk, target_is_directory=True); t0 = T.ten_tep("T-v3-pass")
        with bom(lk, kieu):
            print(f"_tep_trong, goc symlink | {kieu} =", thu(lambda: m._tep_trong(lk, t0) and "DUONG DAN"))
            print(f"kiem_tep, goc provenance symlink | {kieu} =", thu(lambda: list(m.kiem_tep(prov / t0, lk))))

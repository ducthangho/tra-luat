"""Driver ngoài kho — W06 (review lượt 4): `os.listdir` lỗi trên THƯ MỤC THẬT đã `lstat` được (gốc provenance, rồi thư mục CHA của nó), qua từng đường vào.
  probe_listdir.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py>"""
import contextlib, importlib.util, io, json, os, sys
from pathlib import Path
from unittest.mock import patch
goc = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(goc / "ops"))
sp = importlib.util.spec_from_file_location("godc_ld_t", goc / "ops/gate_output_doi_chieu_test.py"); T = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(T)
m, t, t41 = T.G(), T.ten_tep("T-v3-pass"), "danh-gia-gate-output-41.txt"


@contextlib.contextmanager
def bom(duong, kieu):
    that, duong = os.listdir, os.fspath(duong)

    def gia(q="."):
        if kieu != "khong" and os.fspath(q) == duong:
            raise {"PermissionError": PermissionError(13, "probe", duong), "FileNotFoundError": FileNotFoundError(2, "probe", duong), "ValueError": ValueError("probe"), "NotADirectoryError": NotADirectoryError(20, "probe", duong)}[kieu]
        return that(q)
    with patch.object(os, "listdir", gia):
        yield


def thu_(f):
    try:
        r = f()
        return list(r) if isinstance(r, tuple) else (str(r) if isinstance(r, Path) else r)
    except Exception as e:  # noqa: BLE001
        return f"NEM {type(e).__name__}"


with T.ho_so_tam() as prov:
    (prov / "readback-a-issuecomment-123.json").write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
    (prov / t41).write_bytes(T.mau_c(run=41)[0])
    hs = prov.parent / "pr9001-thu-land-evidence.yaml"; hs.write_text(f"moc_gate_output: measured — {t}\n", encoding="utf-8")

    def cli():
        with contextlib.redirect_stdout(io.StringIO()) as ra:
            rc = m.main(["kiem-ho-so", str(hs)])
        return [rc, [x.split(" ", 1)[0] + " " + x.split(": ")[-1] if x.startswith("VI_PHAM") else x.split(" ")[0] for x in ra.getvalue().strip().splitlines()]]
    vao = {"_ten(prov)": lambda: m._ten(prov) if not m._ten(prov) else "CO TEN", "_tep_trong": lambda: m._tep_trong(prov, t) and "DUONG DAN", "kiem_mien": lambda: m.kiem_mien(T._MIEN, prov, None),
           "kiem_tep": lambda: m.kiem_tep(prov / t, prov), "kiem_ho_so measured": lambda: m.kiem_ho_so({"moc_gate_output": f"measured — {t}"}, prov),
           "kiem_ho_so mien": lambda: m.kiem_ho_so({"moc_gate_output": T._MIEN}, prov), "kiem_v4": lambda: m.kiem_v4({"moc_gate_output": f"measured — {t41}"}, prov), "CLI": cli}
    print("python", sys.version.split()[0])
    for noi, d in (("goc provenance", prov), ("thu muc CHA cua provenance", prov.parent)):
        for kieu in ("khong", "PermissionError", "FileNotFoundError", "ValueError", "NotADirectoryError"):
            with bom(d, kieu):
                print(f"KQ listdir loi tai {noi} | {kieu}: " + json.dumps({k: thu_(f) for k, f in vao.items()}, ensure_ascii=False).replace(str(prov.parent), "<cha>"))

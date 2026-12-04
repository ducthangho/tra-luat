"""Driver ngoài kho — VI SAI ở vai GỐC giữa hai bản mã: (hình dạng gốc) × (đường vào) × (ẩn số tại phép hỏi gốc), bơm ở cả `os.lstat` lẫn
`os.stat(follow_symlinks=False)`. Mục đích: liệt kê MỌI ô mà kết quả của <gốc mới> khác <gốc cũ>, không chỉ các ô executor nghĩ tới.
  probe_goc_vi_sai.py <gốc cũ> <gốc mới>       (mỗi gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py)
In từng ô khác nhau, rồi `KHAC <n> / <tổng>`; ô nào bản mới NHẬN mà bản cũ từ chối thì đánh dấu `<== MOI NHAN`."""
import contextlib, importlib.util, io, json, os, subprocess, sys
from pathlib import Path
from unittest.mock import patch

AN_SO = ("khong", "PermissionError", "FileNotFoundError", "ValueError", "st_ino 0")


@contextlib.contextmanager
def bom(duong, kieu):
    lstat, st, duong = os.lstat, os.stat, os.fspath(duong)

    def gia(q, *a, **k):
        if os.fspath(q) == duong:
            if kieu == "st_ino 0":
                s = lstat(q)
                return os.stat_result((s[0], 0, *s[2:10]))
            raise {"PermissionError": PermissionError(13, "probe", duong), "FileNotFoundError": FileNotFoundError(2, "probe", duong), "ValueError": ValueError("probe")}[kieu]
        return lstat(q, *a, **k)

    def gia_stat(q, *a, **k):
        return gia(q) if k.get("follow_symlinks") is False and not isinstance(q, int) and os.fspath(q) == duong else st(q, *a, **k)
    if kieu == "khong":
        yield
        return
    with patch.object(os, "lstat", gia), patch.object(os, "stat", gia_stat):
        yield


def mot(goc):
    goc = Path(goc).resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(goc / "ops"))
    sp = importlib.util.spec_from_file_location("godc_vs_t", goc / "ops/gate_output_doi_chieu_test.py")
    T = importlib.util.module_from_spec(sp)
    with contextlib.redirect_stdout(io.StringIO()):
        sp.loader.exec_module(T)
    m, kq, t0 = T.G(), {}, T.ten_tep("T-v3-pass")
    with T.ho_so_tam() as prov:
        cha = prov.parent
        (prov / "readback-a-issuecomment-123.json").write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
        (prov / "sub").mkdir()
        os.symlink(prov, cha / "lk-thu-muc", target_is_directory=True)
        os.symlink(prov / t0, cha / "lk-tep")
        os.symlink(cha / "khong-co", cha / "lk-treo")
        goc_ = {"thu muc that": prov, "tep thuong": prov / t0, "thu muc con rong": prov / "sub", "symlink toi thu muc": cha / "lk-thu-muc",
                "symlink toi tep": cha / "lk-tep", "symlink treo": cha / "lk-treo", "vang": cha / "khong-co"}
        vao = {"kiem_mien": lambda g: m.kiem_mien(T._MIEN, g, None), "kiem_tep": lambda g: list(m.kiem_tep(prov / t0, g)),
               "kiem_ho_so": lambda g: m.kiem_ho_so({"moc_gate_output": f"measured — {t0}"}, g)}
        vao.update({f"_tep_trong {x!r}": (lambda g, x=x: m._tep_trong(g, x)) for x in ("", ".", "./", t0, "./" + t0, "sub", "sub/..", "khong-co")})

        def chuan(v):
            return json.loads(json.dumps(v, default=lambda o: "DUONG_DAN:" + os.path.relpath(o, cha), ensure_ascii=False).replace(str(cha), "<cha>"))
        for hd, g in goc_.items():
            for ten, f in vao.items():
                for kieu in AN_SO:
                    try:
                        with bom(g, kieu):
                            r = chuan(f(g))
                    except Exception as e:  # noqa: BLE001
                        r = f"NEM {type(e).__name__}"
                    kq[f"{hd} | {ten} | {kieu}"] = r
    print("KQ_VS " + json.dumps(kq, ensure_ascii=False))


def nhan(v):   # ô "nhận": không vi phạm / trả đường dẫn / passed
    return v == [] or (isinstance(v, str) and v.startswith("DUONG_DAN:")) or (isinstance(v, list) and v[:1] == ["passed"])


if __name__ == "__main__":
    if sys.argv[1] == "--mot":
        mot(sys.argv[2])
        sys.exit(0)
    hai = []
    for goc in sys.argv[1:3]:
        r = subprocess.run([sys.executable, "-B", __file__, "--mot", goc], capture_output=True, text=True, encoding="utf-8")
        dong = [x for x in r.stdout.splitlines() if x.startswith("KQ_VS ")]
        if r.returncode or not dong:
            print("PROBE_HONG", goc, r.stderr[-1500:])
            sys.exit(4)
        hai.append(json.loads(dong[-1][6:]))
    cu, moi = hai
    print("python", sys.version.split()[0], "| cu =", sys.argv[1], "| moi =", sys.argv[2])
    khac = {k: (cu[k], moi[k]) for k in cu if cu[k] != moi[k]}
    for k, (a, b) in khac.items():
        print(f"KHAC {k}: cu={json.dumps(a, ensure_ascii=False)} -> moi={json.dumps(b, ensure_ascii=False)}" + ("   <== MOI NHAN" if nhan(b) and not nhan(a) else ""))
    print("KHAC", len(khac), "/", len(cu), "| MOI NHAN", sum(1 for a, b in khac.values() if nhan(b) and not nhan(a)), "| CU NHAN, MOI TU CHOI", sum(1 for a, b in khac.values() if nhan(a) and not nhan(b)))
    print("O NHAN o ban moi:", json.dumps(sorted(k for k, v in moi.items() if nhan(v)), ensure_ascii=False))

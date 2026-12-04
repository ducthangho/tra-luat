"""Driver ngoài kho — W05 (review lượt 3): TÊN ĐỐI ỨNG có định danh CHƯA BIẾT (lstat lỗi, st_ino 0) thì bí danh còn lại có được nhận là duy nhất không.
Dùng fixture và seam của chính bộ test ở <gốc>; chỉ bơm lỗi `os.lstat` tại ĐÚNG đường dẫn của tên đối ứng. Cây tĩnh, không đổi tệp trong lúc đo.
  probe_w05.py <gốc có ops/gate_output_doi_chieu.py và ops/gate_output_doi_chieu_test.py> [<gốc khác>…]
Mỗi dòng: KQ <đường vào> | <kiểu bơm> = <kết quả>.  [] hoặc rc 0 = CHO QUA. In `MO <n>` = số ô cho qua khi có bơm (0 = fail-closed)."""
import contextlib, importlib.util, io, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch

BOM = ("khong", "PermissionError", "ValueError", "st_ino 0")


@contextlib.contextmanager
def bom(duong, kieu):
    that, duong = os.lstat, os.fspath(duong)

    def gia(q, *a, **k):
        if kieu != "khong" and os.fspath(q) == duong:
            if kieu == "st_ino 0":
                s = that(q, *a, **k)
                return os.stat_result((s[0], 0, *s[2:10]))
            raise {"PermissionError": PermissionError(13, "probe", duong), "ValueError": ValueError("probe")}[kieu]
        return that(q, *a, **k)
    with patch.object(os, "lstat", gia):
        yield


def mot(goc):
    goc = Path(goc).resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(goc / "ops"))
    sp = importlib.util.spec_from_file_location("godc_w05_t", goc / "ops/gate_output_doi_chieu_test.py")
    T = importlib.util.module_from_spec(sp)
    with contextlib.redirect_stdout(io.StringIO()):
        sp.loader.exec_module(T)
    m, kq = T.G(), {}
    t, t41 = T.ten_tep("T-v3-pass"), "danh-gia-gate-output-41.txt"

    def ghi(duong, kieu, f):
        try:
            kq[f"{duong} | {kieu}"] = f()
        except Exception as e:  # noqa: BLE001
            kq[f"{duong} | {kieu}"] = f"NEM {type(e).__name__}"
    # 1. readback: tên khớp mẫu `rb` (nội dung KHÔNG đạt) được nền mở ra mục `khac` (nội dung đạt); bơm tại `khac`
    with tempfile.TemporaryDirectory(prefix="godc_w05_") as thu:
        rbn = "readback-a-issuecomment-123.json"
        for ten, body in ((rbn, "khac"), ("khac", T.DONG)):
            (Path(thu) / ten).write_text(json.dumps(T.rb(body)), encoding="utf-8")
        kq["readback bi danh (seam) | ngoai seam, khong bom"] = m.kiem_mien(T._MIEN, Path(thu), None)
        for kieu in BOM:
            with T.ntfs(thu, tro={rbn: "khac"}), bom(os.path.join(thu, "khac"), kieu):
                ghi("readback bi danh (seam): kiem_mien", kieu, lambda: m.kiem_mien(T._MIEN, Path(thu), None))
    # 2. hardlink THẬT, không seam: một readback đạt + `mirror` là hardlink của nó; bơm tại `mirror`
    with tempfile.TemporaryDirectory(prefix="godc_w05_") as thu:
        rbn = "readback-a-issuecomment-123.json"
        (Path(thu) / rbn).write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
        os.link(Path(thu) / rbn, Path(thu) / "mirror")
        for kieu in BOM:
            with bom(os.path.join(thu, "mirror"), kieu):
                ghi("readback + hardlink that `mirror`: kiem_mien", kieu, lambda: m.kiem_mien(T._MIEN, Path(thu), None))
    # 3. thành phần (BM3) và thư mục provenance (BM4): `sai` có trong liệt kê, nền mở nó ra `dich`; bơm tại `dich`
    for thu_muc in (False, True):
        with T.ho_so_tam() as thu:
            (thu / t41).write_bytes(T.mau_c(run=41)[0])
            cha, dich = (thu.parent, thu.name) if thu_muc else (thu, "x")
            sai = dich + "b"
            if not thu_muc:
                (thu / "x").mkdir()
                for ten in (t, t41):
                    shutil.copy(thu / ten, thu / "x" / ten)
            (cha / sai).mkdir()
            for ten in (t, t41):
                (cha / sai / ten).write_bytes(b"x")
            nhan = "thu muc provenance" if thu_muc else "thanh phan"
            for kieu in BOM:
                with T.ntfs(cha, tro={sai: dich}), bom(os.path.join(cha, dich), kieu):
                    ref = (lambda ten: ten) if thu_muc else (lambda ten: f"{sai}/{ten}")
                    pd = cha / sai if thu_muc else thu
                    ghi(f"{nhan}: kiem_ho_so qua {sai!r}", kieu, lambda: m.kiem_ho_so({"moc_gate_output": f"measured — {ref(t)}"}, pd))
                    ghi(f"{nhan}: kiem_v4 qua {sai!r}", kieu, lambda: m.kiem_v4({"moc_gate_output": f"measured — {ref(t41)}"}, pd))
            if thu_muc:   # CLI: hồ sơ `<tên>-land-evidence.yaml` suy ra thư mục `<tên>-provenance`; dựng cặp (dich, sai2) với sai2 đúng dạng tên ấy
                sai2 = "pr9001-sai-provenance"
                (cha / sai2).mkdir()
                (cha / sai2 / t).write_bytes(b"x")
                hs = cha / "pr9001-sai-land-evidence.yaml"
                hs.write_text(f"moc_gate_output: measured — {t}\n", encoding="utf-8")
                for kieu in BOM:
                    with T.ntfs(cha, tro={sai2: dich}), bom(os.path.join(cha, dich), kieu), contextlib.redirect_stdout(io.StringIO()) as ra:
                        try:
                            rc = m.main(["kiem-ho-so", str(hs)])
                        except Exception as e:  # noqa: BLE001
                            rc = f"NEM {type(e).__name__}"
                    kq[f"thu muc provenance: CLI kiem-ho-so | {kieu}"] = f"rc={rc} {ra.getvalue().strip().splitlines()[-1].split(' ')[0] if ra.getvalue().strip() else ''}"
    print("KQ_W05 " + json.dumps(kq, ensure_ascii=False))


def cho_qua(v):
    return v == [] or (isinstance(v, str) and v.startswith("rc=0"))


if __name__ == "__main__":
    if sys.argv[1] == "--mot":
        mot(sys.argv[2])
        sys.exit(0)
    for goc in sys.argv[1:]:
        r = subprocess.run([sys.executable, "-B", __file__, "--mot", goc], capture_output=True, text=True, encoding="utf-8")
        dong = [x for x in r.stdout.splitlines() if x.startswith("KQ_W05 ")]
        print(f"\n== gốc {goc} · rc tiến trình con {r.returncode}")
        if r.returncode or not dong:
            print("PROBE_HONG", r.stderr[-1500:])
            continue
        kq = json.loads(dong[-1][7:])
        for k, v in kq.items():
            co_bom = not k.endswith("| khong") and "khong bom" not in k
            print(f"KQ {k} = {json.dumps(v, ensure_ascii=False)}" + ("   <== CHO QUA" if co_bom and cho_qua(v) else ""))
        print("MO", sum(1 for k, v in kq.items() if not k.endswith("| khong") and "khong bom" not in k and cho_qua(v)), "/", sum(1 for k in kq if not k.endswith("| khong") and "khong bom" not in k))

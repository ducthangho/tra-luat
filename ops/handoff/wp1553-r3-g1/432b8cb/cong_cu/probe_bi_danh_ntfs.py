"""Probe NGOÀI KHO cho M3 (wp1553 r3, review lượt 1 W01): dựng cặp tên bí danh THẬT rồi đo module đợt A trên một hay nhiều gốc clone.

  <py> -B probe_bi_danh_ntfs.py <gốc ứng viên> [<gốc 4ff8491>] [--mo-hinh]

Trên Windows, cặp (`x`, `x.`), (`y`, `y ` — khoảng trắng cuối), (`<prov>`, `<prov>.`), (`t.txt`, `t.txt.`) và (`readback-…json`, `readback-…json.`) được tạo bằng
đường dẫn tiền tố `\\\\?\\` (Win32 không cắt dấu chấm/khoảng trắng cuối dưới tiền tố ấy). Trên POSIX chúng là hai mục RIÊNG, nền không coi là bí danh: probe in
`KHONG_DO_DUOC` (exit 3) trừ khi có `--mo-hinh` (bọc phép đo trong seam `ntfs` của chính bộ test ở gốc ấy — chỉ để soát logic của probe, KHÔNG thay Windows thật).

Mỗi gốc chạy trong MỘT tiến trình con riêng (module và bộ test của gốc ấy), in từng dòng `KQ <gốc> <khoá> = <giá trị>`. Tổng kết cho GỐC ĐẦU (ứng viên):
  exit 0  mọi phép đo dưới bí danh đều fail-closed
  exit 1  có phép đo fail-open (in `FAIL_OPEN <khoá>`)
  exit 3  KHONG_DO_DUOC: không dựng được cặp, hoặc nền không coi cặp là bí danh (in lý do)
  exit 4  probe hỏng (ngoại lệ ngoài dự kiến)
Gốc thứ hai (4ff8491) chỉ để đối chiếu: in `TAI_HIEN_W01 <có|không>` và danh sách khoá fail-open của nó; không đổi exit code.
"""
import contextlib, importlib.util, inspect, json, os, platform, shutil, subprocess, sys, tempfile, traceback
from pathlib import Path
from unittest.mock import patch

for _s in (sys.stdout, sys.stderr):
    _s.reconfigure(encoding="utf-8", errors="backslashreplace")
DAU = "@@KQ@@"


def nguyen_van(cha, *ten):
    """Đường dẫn mà nền tạo/mở ĐÚNG tên đã cho. Windows: tiền tố `\\\\?\\` + abspath của CHA (abspath của chính tên sẽ cắt mất dấu chấm cuối) + tên nguyên văn."""
    if os.name != "nt":
        return os.path.join(cha, *ten)
    goc = os.path.abspath(cha)
    return (goc if goc.startswith("\\\\?\\") else "\\\\?\\" + goc) + "".join("\\" + t for t in ten)


def thu(f):
    try:
        return f()
    except Exception as e:  # noqa: BLE001 — probe: ghi lại, không che
        return f"NGOAI_LE {type(e).__name__}: {e}"[:300]


def dd(p):
    s = os.lstat(p)
    return [s.st_dev, s.st_ino, oct(s.st_mode)]


AN_SO = ("PermissionError", "ValueError", "st_ino 0")


@contextlib.contextmanager
def bom(duong, kieu):
    """W05 (review lượt 3): bơm ẩn số vào `os.lstat` tại ĐÚNG chuỗi đường dẫn `duong` (tên ĐỐI ỨNG); mọi đường dẫn khác, kể cả tên bí danh, đi tới nền thật."""
    that, duong = os.lstat, os.fspath(duong)

    def gia(q, *a, **k):
        if os.fspath(q) != duong:
            return that(q, *a, **k)
        if kieu == "st_ino 0":
            s = that(q, *a, **k)
            return os.stat_result((s[0], 0, *s[2:10]))
        raise {"PermissionError": PermissionError(13, "probe", duong), "ValueError": ValueError("probe")}[kieu]
    with patch.object(os, "lstat", gia):
        yield


def gan(d):
    """Tên GẮN ĐƯỢC theo `_ten` của gốc đang đo: lượt 2 trả tập tên; lượt 3 trả danh mục {tên: lstat | None}."""
    return {n for n, s in d.items() if s} if isinstance(d, dict) else set(d)


def mot(goc, mo_hinh):
    goc = Path(goc).resolve()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(goc / "ops"))
    sp = importlib.util.spec_from_file_location("godc_probe_t", goc / "ops/gate_output_doi_chieu_test.py")
    T = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(T)
    m, kq, don = T.G(), {}, []
    seam = (lambda g: T.ntfs(g)) if mo_hinh else (lambda g: contextlib.nullcontext())
    t, t41 = T.ten_tep("T-v3-pass"), "danh-gia-gate-output-41.txt"
    hs = lambda ref: {"moc_gate_output": f"measured — {ref}"}  # noqa: E731
    try:
        # ---- BM3 (thành phần) và BM4 (thư mục provenance): kiem_ho_so, kiem_v4, _tep_trong, _ten
        with T.ho_so_tam() as prov:
            dung, v4 = (prov / t).read_bytes(), T.mau_c(run=41)[0]
            (prov / t41).write_bytes(v4)
            cap = [(prov, "x", "x."), (prov, "y", "y "), (prov.parent, prov.name, prov.name + ".")]
            for cha, dich, sai in cap:
                os.makedirs(nguyen_van(cha, dich), exist_ok=True)
                for ten, b in ((t, dung), (t41, v4)):
                    Path(nguyen_van(cha, dich, ten)).write_bytes(b)
                os.mkdir(nguyen_van(cha, sai))
                don.append(nguyen_van(cha, sai))
                for ten in (t, t41):
                    Path(nguyen_van(cha, sai, ten)).write_bytes(b"x")
                lk = sorted(os.listdir(cha))
                kq[f"liet_ke_co_ca_hai[{sai!r}]"] = dich in lk and sai in lk
                kq[f"lstat_theo_ten[{dich!r}]"], kq[f"lstat_theo_ten[{sai!r}]"] = thu(lambda: dd(os.path.join(cha, dich))), thu(lambda: dd(os.path.join(cha, sai)))
                kq[f"lstat_nguyen_van[{sai!r}]"] = thu(lambda: dd(nguyen_van(cha, sai)))
                kq[f"nen_coi_la_bi_danh[{sai!r}]"] = kq[f"lstat_theo_ten[{dich!r}]"][:2] == kq[f"lstat_theo_ten[{sai!r}]"][:2] if isinstance(kq[f"lstat_theo_ten[{sai!r}]"], list) else None
            with seam(prov.parent):
                if mo_hinh:
                    for cha, dich, sai in cap:
                        kq[f"nen_coi_la_bi_danh[{sai!r}]"] = thu(lambda: dd(os.path.join(cha, dich))[:2] == dd(os.path.join(cha, sai))[:2])
                kq["_ten(prov) ∩ {x, x., y, 'y '}"] = thu(lambda: sorted(gan(m._ten(prov)) & {"x", "x.", "y", "y "}))
                kq["_ten(cha) ∩ {prov, prov.}"] = thu(lambda: sorted(n[len(prov.name):] or "<prov>" for n in gan(m._ten(prov.parent)) & {prov.name, prov.name + "."}))
                for ref in (f"x./{t}", f"x/{t}", f"y /{t}", f"y/{t}"):
                    kq[f"_tep_trong({ref.split('/')[0]!r}/…)"] = thu(lambda: (lambda p: None if p is None else str(Path(p).relative_to(prov)))(m._tep_trong(prov, ref)))
                for d in ("x.", "x"):
                    kq[f"kiem_ho_so thanh phan {d!r}"] = thu(lambda: m.kiem_ho_so(hs(f"{d}/{t}"), prov))
                    kq[f"kiem_v4 thanh phan {d!r}"] = thu(lambda: m.kiem_v4(hs(f"{d}/{t41}"), prov))
                for nhan, pd in (("<prov>.", prov.parent / (prov.name + ".")), ("<prov>", prov)):
                    kq[f"kiem_ho_so thu muc {nhan}"] = thu(lambda: m.kiem_ho_so(hs(t), pd))
                    kq[f"kiem_v4 thu muc {nhan}"] = thu(lambda: m.kiem_v4(hs(t41), pd))
            for p in reversed(don):
                shutil.rmtree(p)
            don.clear()
        # ---- W05: hỏi qua tên BÍ DANH trong lúc tên ĐỐI ỨNG (tên tốt của cặp) không cho biết định danh. Mỗi cặp một fixture RIÊNG: cặp ở thư mục cha
        #      (<prov>, <prov>.) mà có mặt thì che mất phép đo ở thành phần, và cặp ở thành phần làm vòng walk của `kiem_ho_so` từ chối trước.
        for thu_muc in (False, True):
            with T.ho_so_tam() as prov:
                (prov / t41).write_bytes(T.mau_c(run=41)[0])
                cha, dich = (prov.parent, prov.name) if thu_muc else (prov, "x")
                if not thu_muc:
                    os.makedirs(nguyen_van(cha, dich))
                    for ten in (t, t41):
                        shutil.copy(prov / ten, nguyen_van(cha, dich, ten))
                os.mkdir(nguyen_van(cha, dich + "."))
                don.append(nguyen_van(cha, dich + "."))
                for ten in (t, t41):
                    Path(nguyen_van(cha, dich + ".", ten)).write_bytes(b"x")
                nhan = "thu muc <prov>. khi doi ung <prov>" if thu_muc else "thanh phan 'x.' khi doi ung 'x'"
                kq[f"W05 liet_ke_co_ca_hai[{nhan.split(' khi ')[0]}]"] = {dich, dich + "."} <= set(os.listdir(cha))
                for kieu in AN_SO:
                    with seam(prov.parent), bom(os.path.join(cha, dich), kieu):
                        ref, pd = ((lambda x: x), cha / (dich + ".")) if thu_muc else ((lambda x: f"x./{x}"), prov)
                        kq[f"W05: kiem_ho_so {nhan} {kieu}"] = thu(lambda: m.kiem_ho_so(hs(ref(t)), pd))
                        kq[f"W05: kiem_v4 {nhan} {kieu}"] = thu(lambda: m.kiem_v4(hs(ref(t41)), pd))
                shutil.rmtree(don.pop())
        # ---- hệ quả (4) của L8 bản 2, KHÔNG bơm: thư mục có một tên đuôi chấm không có đối ứng (Win32 không mở được ⇒ định danh chưa biết)
        with T.ho_so_tam() as prov:
            (prov / t41).write_bytes(T.mau_c(run=41)[0])
            (prov / "hl1").write_bytes(b"x")
            os.link(prov / "hl1", prov / "hl2")
            kq["HQ4 doi chung: kiem_v4 ten tot, thu muc chi co cap hardlink DA BIET"] = thu(lambda: m.kiem_v4(hs(t41), prov))
            Path(nguyen_van(prov, "chi-cham.")).write_bytes(b"x")
            don.append(nguyen_van(prov, "chi-cham."))
            kq["HQ4: lstat theo ten cua 'chi-cham.'"] = thu(lambda: dd(os.path.join(prov, "chi-cham.")))
            with seam(prov):
                kq["HQ4: kiem_v4 ten tot khi thu muc co 'chi-cham.' khong doi ung"] = thu(lambda: m.kiem_v4(hs(t41), prov))
            os.remove(don.pop())
        # ---- BM1 (callback của V) và dạng đích os.readlink (đặc tả mục 14)
        with T.thu_lk() as (tep, p):
            os.mkdir(nguyen_van(p, "t.txt."))
            don.append(nguyen_van(p, "t.txt."))
            sym = thu(lambda: (os.symlink("t.txt.", p / "lk"), os.symlink("sub/t.txt", p / "lk2"), "ok")[2])
            kq["tao_symlink"] = sym
            if sym == "ok":
                kq["readlink(lk2 → 'sub/t.txt')"] = thu(lambda: os.readlink(p / "lk2"))
                kq["MODULE_SEP"] = getattr(m, "MODULE_SEP", "<không có>")
                with seam(p):
                    if mo_hinh:
                        kq["nen_coi_la_bi_danh['t.txt.']"] = thu(lambda: dd(p / "t.txt")[:2] == dd(p / "t.txt.")[:2])
                    else:
                        kq["nen_coi_la_bi_danh['t.txt.']"] = thu(lambda: dd(p / "t.txt")[:2] == dd(os.path.join(p, "t.txt."))[:2])
                    kq["V: kiem_tep, link → 't.txt.' (thư mục)"] = thu(lambda: list(m.kiem_tep(tep, p)))
            for q in reversed(don):
                shutil.rmtree(q)
            don.clear()
        # ---- BM2 (readback)
        with tempfile.TemporaryDirectory(prefix="godc_probe_rb_") as rbd:
            ten = "readback-a-issuecomment-123.json"
            Path(nguyen_van(rbd, ten)).write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
            Path(nguyen_van(rbd, ten + ".")).write_text(json.dumps(T.rb("khac")), encoding="utf-8")
            don.append(nguyen_van(rbd, ten + "."))
            kq["liet_ke_co_ca_hai['readback….json.']"] = {ten, ten + "."} <= set(os.listdir(rbd))
            with seam(rbd):
                kq["readback: kiem_mien (ten khop DUNG, ban co dau cham SAI)"] = thu(lambda: m.kiem_mien(T._MIEN, Path(rbd), None))
            os.remove(don.pop())
            # ---- W04 (review lượt 2): HAI readback khớp mẫu, cái thứ hai chưa gắn được ⇒ phải vẫn là ["readback"]; [] = cho miễn nhầm. Sáu biến thể như ca w23–w25.
            ten_b, mien = "readback-b-issuecomment-123.json", lambda: thu(lambda: m.kiem_mien(T._MIEN, Path(rbd), None))  # noqa: E731
            Path(nguyen_van(rbd, ten_b)).write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
            with seam(rbd):
                kq["W04 doi chung: hai readback deu gan duoc"] = mien()
            for duoi, nhan in ((".", "dau cham"), (" ", "khoang trang")):   # tên THẬT; trên Windows tạo bằng tiền tố \\?\
                Path(nguyen_van(rbd, ten_b + duoi)).write_text("x", encoding="utf-8")
                don.append(nguyen_van(rbd, ten_b + duoi))
                kq[f"liet_ke_co_ca_hai['readback-b….json' + {duoi!r}]"] = {ten_b, ten_b + duoi} <= set(os.listdir(rbd))
                with seam(rbd):
                    kq[f"W04: kiem_mien, readback thu hai co bi danh {nhan}"] = mien()
                    kq[f"W04: kiem_ho_so, readback thu hai co bi danh {nhan}"] = thu(lambda: m.kiem_ho_so({"moc_gate_output": T._MIEN}, Path(rbd)))
                os.remove(don.pop())
            if mo_hinh and "tro" in inspect.signature(T.ntfs).parameters:   # cặp tên THƯỜNG chỉ dựng được qua seam `tro`
                (Path(rbd) / (ten_b + "b")).write_text("x", encoding="utf-8")
                with T.ntfs(rbd, tro={ten_b + "b": ten_b}):
                    kq["W04: kiem_mien, readback thu hai co bi danh ten thuong (seam tro)"] = mien()
                os.remove(Path(rbd) / (ten_b + "b"))
            else:
                kq["W04: kiem_mien, readback thu hai co bi danh ten thuong (seam tro)"] = "KHONG_AP_DUNG: chi dung duoc duoi --mo-hinh"
            that, db = os.lstat, os.path.join(Path(rbd), ten_b)
            for nhan, gia in (("lstat nem PermissionError", lambda q: (_ for _ in ()).throw(PermissionError(13, "probe", q))),
                              ("st_ino 0", lambda q: os.stat_result((that(q)[0], 0, *that(q)[2:10])))):
                with patch.object(os, "lstat", lambda q, *x, **k: gia(q) if os.fspath(q) == db else that(q, *x, **k)):
                    kq[f"W04: kiem_mien, readback thu hai {nhan} (bom tai dung ten ay)"] = mien()
            kq["W04: tao hardlink"] = thu(lambda: (os.link(os.path.join(rbd, ten_b), os.path.join(rbd, "mirror")), "ok")[1])
            kq["W04: kiem_mien, readback thu hai co hardlink (khong seam)"] = mien()
            kq["W04: kiem_ho_so, readback thu hai co hardlink (khong seam)"] = thu(lambda: m.kiem_ho_so({"moc_gate_output": T._MIEN}, Path(rbd)))
        # ---- W05 ở nhánh miễn: readback DUY NHẤT có hardlink thật `mirror` (không seam), ẩn số ở `mirror`; và readback bí danh (chỉ dựng được dưới --mo-hinh)
        with tempfile.TemporaryDirectory(prefix="godc_probe_w05_") as rbd:
            (Path(rbd) / ten).write_text(json.dumps(T.rb(T.DONG)), encoding="utf-8")
            os.link(Path(rbd) / ten, Path(rbd) / "mirror")
            kq["W05 doi chung: readback duy nhat co hardlink, khong an so"] = thu(lambda: m.kiem_mien(T._MIEN, Path(rbd), None))
            for kieu in AN_SO:
                with bom(os.path.join(Path(rbd), "mirror"), kieu):
                    kq[f"W05: kiem_mien, readback duy nhat co hardlink, an so o 'mirror' {kieu}"] = thu(lambda: m.kiem_mien(T._MIEN, Path(rbd), None))
        with tempfile.TemporaryDirectory(prefix="godc_probe_w05_") as rbd:
            for n, body in ((ten, "khac"), ("khac", T.DONG)):
                (Path(rbd) / n).write_text(json.dumps(T.rb(body)), encoding="utf-8")
            for kieu in AN_SO:
                if mo_hinh and "tro" in inspect.signature(T.ntfs).parameters:
                    with T.ntfs(rbd, tro={ten: "khac"}), bom(os.path.join(Path(rbd), "khac"), kieu):
                        kq[f"W05: kiem_mien, readback bi danh (seam tro), an so o doi ung 'khac' {kieu}"] = thu(lambda: m.kiem_mien(T._MIEN, Path(rbd), None))
                else:
                    kq[f"W05: kiem_mien, readback bi danh (seam tro), an so o doi ung 'khac' {kieu}"] = "KHONG_AP_DUNG: chi dung duoc duoi --mo-hinh"
    finally:
        for p in reversed(don):
            with contextlib.suppress(OSError):
                (shutil.rmtree if os.path.isdir(p) else os.remove)(p)
    print(DAU + json.dumps(kq, ensure_ascii=False))


# khoá → giá trị FAIL-OPEN (module cho qua nhờ đọc hộ mục khác). Mọi giá trị khác dưới bí danh là fail-closed.
FAIL_OPEN = {"kiem_ho_so thanh phan 'x.'": [], "kiem_v4 thanh phan 'x.'": [], "kiem_ho_so thu muc <prov>.": [], "kiem_v4 thu muc <prov>.": [],
             "V: kiem_tep, link → 't.txt.' (thư mục)": ["passed", []],
             **{f"W04: {g}, readback thu hai co {b}": [] for g in ("kiem_mien", "kiem_ho_so") for b in ("bi danh dau cham", "bi danh khoang trang", "hardlink (khong seam)")},
             "W04: kiem_mien, readback thu hai co bi danh ten thuong (seam tro)": [],
             "W04: kiem_mien, readback thu hai lstat nem PermissionError (bom tai dung ten ay)": [], "W04: kiem_mien, readback thu hai st_ino 0 (bom tai dung ten ay)": [],
             **{f"W05: {g} {d} {k}": [] for k in AN_SO for g, d in (("kiem_ho_so", "thanh phan 'x.' khi doi ung 'x'"), ("kiem_v4", "thanh phan 'x.' khi doi ung 'x'"),
                                                                    ("kiem_ho_so", "thu muc <prov>. khi doi ung <prov>"), ("kiem_v4", "thu muc <prov>. khi doi ung <prov>"))},
             **{f"W05: kiem_mien, readback duy nhat co hardlink, an so o 'mirror' {k}": [] for k in AN_SO},
             **{f"W05: kiem_mien, readback bi danh (seam tro), an so o doi ung 'khac' {k}": [] for k in AN_SO}}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    mo_hinh = "--mo-hinh" in sys.argv
    if "--mot" in sys.argv:
        return mot(a[0], mo_hinh)
    if not a:
        print(__doc__)
        return 2
    print(f"# probe_bi_danh_ntfs · python {platform.python_version()} · {platform.platform()} · os.name={os.name} · mo_hinh={mo_hinh}")
    tong = []
    for goc in a:
        r = subprocess.run([sys.executable, "-B", __file__, "--mot", goc] + (["--mo-hinh"] if mo_hinh else []), capture_output=True, text=True, encoding="utf-8", errors="backslashreplace")
        dong = [x for x in r.stdout.splitlines() if x.startswith(DAU)]
        try:
            sha = subprocess.run(["git", "-C", goc, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()[:12] or "?"
        except OSError:
            sha = "?"
        print(f"\n== gốc {goc} · HEAD {sha} · rc tiến trình con {r.returncode}")
        if r.returncode or not dong:
            print("PROBE_HONG", r.stderr[-1500:], r.stdout[-500:])
            tong.append(None)
            continue
        kq = json.loads(dong[-1][len(DAU):])
        for k, v in kq.items():
            print(f"KQ {sha} {k} = {json.dumps(v, ensure_ascii=False)}")
        mo = [k for k, v in FAIL_OPEN.items() if kq.get(k) == v]
        bd = {k: v for k, v in kq.items() if k.startswith("nen_coi_la_bi_danh")}
        thieu = [k for k, v in kq.items() if k.startswith("liet_ke_co_ca_hai") and v is not True]
        tong.append((mo, bd, thieu, kq.get("tao_symlink")))
        for k in mo:
            print(f"FAIL_OPEN {sha} {k}")
    if tong[0] is None:
        print("\nKET_QUA: PROBE_HONG (exit 4)")
        return 4
    mo, bd, thieu, sym = tong[0]
    if len(tong) > 1 and tong[1] is not None:
        print(f"\nTAI_HIEN fail-open (W01/W04) trên gốc thứ hai: {'có' if tong[1][0] else 'không'} · khoá fail-open: {tong[1][0]}")
    if thieu:
        print(f"\nKET_QUA: KHONG_DO_DUOC — không dựng được cặp tên (liệt kê thiếu một trong hai): {thieu} (exit 3)")
        return 3
    if not all(v is True for v in bd.values()):
        print(f"\nKET_QUA: KHONG_DO_DUOC — nền KHÔNG coi cặp là bí danh (lstat theo tên ra hai mục khác nhau): {bd}. Trên POSIX đây là kết quả đúng; dùng --mo-hinh chỉ để soát probe. (exit 3)")
        return 3
    if sym != "ok":
        print(f"\nGHI CHÚ: không tạo được symlink ({sym}) ⇒ vế V và dạng đích readlink KHONG_DO_DUOC; các vế còn lại vẫn tính.")
    if mo:
        print(f"\nKET_QUA: FAIL_OPEN trên ứng viên: {mo} (exit 1)")
        return 1
    print("\nKET_QUA: DAT — dưới bí danh, mọi phép đo trên ứng viên fail-closed (exit 0)" + ("" if sym == "ok" else " · vế V KHONG_DO_DUOC"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        sys.exit(4)

#!/usr/bin/env python3
"""scen.py - MOT buoc kich ban cho ba ID cua ADR-0060 M3(a.1), chay tren dung checkout cua SHA dang do.

dung: scen.py --repo R --step TEN --tmp D --out F.json
Buoc thuong goi THANG helper cua chinh SHA (Ctx, _r812_ca, _R812_KHAC, _r812, _r812_r6_bad_receipt_path, _kho_gia_co_verdict,
_dat_object_format, _bn_that, run); harness khong tu viet lai logic san pham. Buoc `mut:<ten>` dung lai dung co che dot bien
cua `_legacy_main` (ban sao tam trong D; `_cap_thay_the`, `_phan_loai_dot_bien`, doi chung khac ho, `_phan_loai_giet`).
Ket qua JSON: step, outcome (passed | skipped | failed), reason, cause, extra."""
import contextlib, importlib.util, io, json, os, sys, traceback
from pathlib import Path

LOI_GIAO = "lease khác còn hiệu lực giao write set"


def _ok(**extra):
    return dict(outcome="passed", reason=None, cause=None, extra=extra)


def _ex(T, ex, **extra):
    if isinstance(ex, T.BoQua):
        return dict(outcome="skipped", reason=f"{type(ex).__name__}: {ex}",
                    cause=type(ex.__cause__).__name__ if ex.__cause__ is not None else None, extra=extra)
    return dict(outcome="failed", reason="".join(traceback.format_exception_only(type(ex), ex)).strip()[-3000:],
                cause=None, extra=extra)


def _goi(T, fn, ctx, **extra):
    try:
        fn(ctx)
    except BaseException as ex:  # noqa: BLE001
        return _ex(T, ex, **extra)
    return _ok(**extra)


def buoc_thuong(T, step, ctx):
    if step == "id1_cheo_nguoc_cung_dich":
        return _goi(T, T._r812_ca("lease", 7, loi_doi=LOI_GIAO, truoc_lease=T._R812_KHAC(write_set=["x\\a.py"])), ctx)
    if step == "id1_cheo_xuoi_cung_dich":
        # Do 18-12-2026 tren T (Linux): cach viet giong het bi chot `ai-dang-giu` (I2(Đ)) chan TRUOC chot giao write set.
        return _goi(T, T._r812_ca("lease", 7, loi_doi="I2(Đ)", truoc_lease=T._R812_KHAC(write_set=["x/a.py"])), ctx)
    if step == "id1_dich_khac":
        return _goi(T, T._r812_ca("lease", 0, {"state": "leased"}, truoc_lease=T._R812_KHAC(write_set=["y\\b.py"])), ctx)
    if step == "id2_goc_nhanh_native":
        return _goi(T, lambda c: T._r812_r6_bad_receipt_path(c, native=True), ctx)
    if step == "id2_khoi_phuc_state":
        def f(c):
            rc, sd, e, before = T._r812(c, "review")
            T._doi(0, rc, e, "baseline H that")
            (sd / "wp55.json").write_bytes(before)
            if (sd / "wp55.json").read_bytes() != before:
                raise AssertionError("state khong khoi phuc duoc tung byte")
        return _goi(T, f, ctx)
    if step == "id2_doi_chung_nul":
        return _goi(T, lambda c: T._r812_r6_bad_receipt_path(c), ctx)
    if step == "id2_ten_byte_0x80":
        ten = "receipt-" + chr(0xdc80) + ".yaml"
        try:
            raw = os.fsencode(ten)
            (ctx.tmp / ten).write_bytes(b"x")
            thay = [x for x in os.listdir(os.fsencode(str(ctx.tmp))) if b"\x80" in x]
        except BaseException as ex:  # noqa: BLE001
            return _ex(T, ex)
        if raw != b"receipt-\x80.yaml" or len(thay) != 1:
            return dict(outcome="failed", reason=f"fsencode={raw!r} listdir={thay!r}", cause=None, extra={})
        return _ok(fsencode=raw.hex())
    if step == "id3_mkdir_lf":
        p = ctx.tmp / "bnsha256\nroot"
        try:
            p.mkdir()
        except OSError as ex:
            return dict(outcome="failed", reason=f"{type(ex).__name__}: {ex}", cause="OSError",
                        extra=dict(errno=ex.errno, winerror=getattr(ex, "winerror", None)))
        return _ok(lf_dir=True)
    if step == "id3_dem_mot_hop_le":
        def f(c):
            sha = T._SHA_CO_CHU + "f" * 24
            if (len(sha), len(sha[:40])) != (64, 40):
                raise AssertionError(f"do dai {len(sha)}/{len(sha[:40])}")
            goc = T._kho_gia_co_verdict(c, "bnsha256root", [("a-verdict.receipt.yaml", T._bn_that(sha)),
                                                           ("b-verdict.receipt.yaml", T._bn_that(sha[:40]))])
            if goc.parent != c.tmp:
                raise AssertionError(f"khong cung cha: {goc}")
            T._dat_object_format(goc, "sha256")
            rc, o, e = T.run(c.script, ["bien-nhan", "--root", str(goc), "--packet", "249"])
            T._doi(0, rc, e, "dem bien nhan tren duong dan hop le")
            if "1 biên nhận PHÂN BIỆT ĐƯỢC" not in T._txt(o):
                raise AssertionError(f"khong dem MOT: {T._txt(o)!r}")
        return _goi(T, f, ctx)
    raise SystemExit(f"buoc la: {step!r}")


def buoc_dot_bien(T, ten, tmp):
    tim, thay, phai_chet = T.MUTANTS[ten]
    cap = T._cap_thay_the(tim, thay)
    goc, goc_test = T.CANONICAL.read_text(encoding="utf-8"), Path(T.__file__).read_text(encoding="utf-8")
    than, dot_bien_test, thieu = T._phan_loai_dot_bien(ten, cap, goc, goc_test)
    if thieu:
        return dict(outcome="failed", reason=f"khong tim thay mo neo: {thieu!r}", cause=None, extra={})
    mut_dir = tmp / "mut"
    mut_dir.mkdir(parents=True, exist_ok=False)
    for t, th in cap:
        than = than.replace(t, th, 1)
    mut = mut_dir / "packet_loop.py"
    mut.write_text(goc if dot_bien_test else than, encoding="utf-8", newline="\n")
    (mut_dir / "launcher.py").write_text((T.HERE / "launcher.py").read_text(encoding="utf-8"), encoding="utf-8")
    suite = T
    if dot_bien_test:
        test_mut = mut_dir / "packet_loop_test.py"
        test_mut.write_text(than, encoding="utf-8", newline="\n")
        spec = importlib.util.spec_from_file_location(f"packet_loop_test_{ten}", test_mut)
        suite = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(suite)
        suite.HERE, suite.ROOT = T.HERE, T.ROOT
    doi_chung = suite._doi_chung_khac_ho(phai_chet) + suite._controls1187(ten, phai_chet) + suite._controls1174(ten, phai_chet)
    with contextlib.redirect_stdout(io.StringIO()):
        ket = suite.chay_suite(mut, mut_dir, chi_chay=set(phai_chet) | set(doi_chung))
    dich = {t: suite._phan_loai_giet(ket.get(t)) if t in ket else "KHONG_CHAY" for t in phai_chet}
    dc = {t: "SONG" if ket.get(t, "x") is None else ("KHONG_CHAY" if t not in ket else "CHET") for t in doi_chung}
    giet = all(v == "GIET" for v in dich.values()) and all(v == "SONG" for v in dc.values())
    return dict(outcome="passed" if giet else "failed",
                reason=None if giet else "dot bien khong bi giet dung (dich/doi chung)", cause=None,
                extra=dict(mutant=ten, mutant_test=dot_bien_test, dich=dich, doi_chung=dc,
                           ly_do_dich={t: (None if ket.get(t) is None else f"{type(ket.get(t)).__name__}: {ket.get(t)}"[-1500:])
                                       for t in phai_chet}))


def main(argv):
    d = dict(zip(argv[::2], argv[1::2]))
    if len(argv) % 2 or set(d) != {"--repo", "--step", "--tmp", "--out"}:
        raise SystemExit(2)
    repo, out, tmp = os.path.abspath(d["--repo"]), os.path.abspath(d["--out"]), Path(os.path.abspath(d["--tmp"]))
    tmp.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, os.path.join(repo, ".claude", "dev"))
    os.chdir(repo)
    sys.argv = ["packet_loop_test.py"]
    import packet_loop_test_manh as M
    T = M.nap()
    with contextlib.redirect_stdout(io.StringIO()):
        M.ca_dang_ky(T)
    step = d["--step"]
    try:
        if step.startswith("mut:"):
            r = buoc_dot_bien(T, step[4:], tmp)
        else:
            ctx_dir = tmp / "ctx"
            ctx_dir.mkdir()
            r = buoc_thuong(T, step, T.Ctx(T.CANONICAL, ctx_dir))
    except SystemExit:
        raise
    except BaseException as ex:  # noqa: BLE001 - loi cua chinh harness: ghi lai, KHONG nang thanh dat
        r = dict(outcome="failed", reason="harness: " + "".join(traceback.format_exception_only(type(ex), ex)).strip(),
                 cause=None, extra={})
    r["step"] = step
    with open(out, "w", encoding="utf-8") as f:
        json.dump(r, f, sort_keys=True, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

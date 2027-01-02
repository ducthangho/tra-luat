#!/usr/bin/env python3
"""Bộ biến đổi tất định và đo nghiệm thu A1–A4 cho đặc tả wp2205 r3 (#2205)."""
import argparse
import ast
import collections
import contextlib
import hashlib
import io
import json
import os
import pathlib
import platform
import re
import subprocess
import sys
import tempfile
from unittest import mock

BASE_TOI_THIEU = "4a92bff9b2d1d92f47cc5ffc04fc6130641f1c50"
TEP_DICH = ".claude/dev/packet_loop_test.py"
SO_DONG_THEM = 443
SO_DONG_XOA = 21

BAM_NEN = {
    "case_dot_bien_test_khai_bao_chay_va_giet_dung_ca": "736f09b6fc9aa0441d7586d48bf01566912afa962aee634d927bab28af885513",
    "_legacy_main": "15e0f67bba43e86d52ea232f22acca40577f63bd02463ceb776adde80fa6aeaf",
    "_carrier1174": "4cbef10f65c88ca5e1d170ad25428a852cf360d30c1d110f0480776d2beaafb4",
    "case_cham2181_dau_cuoi": "eb1e2287d36f080127c4a4eda51ddef4090fde99c80444f36f32155f797b19cc",
}
BAM_MOI = {
    "case_dot_bien_test_khai_bao_chay_va_giet_dung_ca": "17a22b1993743fb914b5f01dd8524791a32b18474c62a9b8fd2bfd90ad894ac6",
    "_legacy_main": "d338be3a6a76a68b85de4d48d1d5924d5720aecdab13e19a7d403eb9de733104",
    "_carrier1174": "0b24502e90c2bb62d06bfb9895f74225982c8cce02560e9cfc50ce8309810fcf",
    "case_cham2181_dau_cuoi": "6e42ce1c8d24e48af91e24504b9c919b48065093c6654fefd1c2d561b69634c0",
}

BLOCK_2205 = r'''# --- #2205: khôi phục `os.environ` quanh các điểm nạp lại `packet_loop_test.py` trong cùng tiến trình --------------------------
class Chot2205(AssertionError):
    """Khẳng định của ca `cham2205_*`. Ngoại lệ khác nâng thành `CliSapDo`, tức tín dụng giả."""


def _doi2205(co, mong, nhan):
    if co != mong:
        raise Chot2205(f"{nhan}: ra {str(co)[:700]} — đòi {str(mong)[:700]}")


def _doi_env2205(sau, truoc, nhan):
    """So toàn bộ `os.environ` nhưng chỉ báo tên khoá và loại lệch, không bao giờ in giá trị biến môi trường."""
    if sau != truoc:
        thieu, thua = sorted(k for k in truoc if k not in sau), sorted(k for k in sau if k not in truoc)
        doi = sorted(k for k in truoc if k in sau and sau[k] != truoc[k])
        raise Chot2205(f"{nhan}: lệch khoá môi trường thieu={thieu} thua={thua} doi={doi}")


def _doi_probe2205(co: tuple, mong: tuple, ten_truong: tuple[str, ...], nhan: str, truong_rc: frozenset[str] = frozenset()):
    """So bộ quan sát Git đầy đủ từng phần tử nhưng chỉ phát tên trường, loại lệch và mã thoát số nguyên, không in giá trị chuỗi."""
    if co != mong:
        if len(co) != len(mong):
            raise Chot2205(f"{nhan}: lệch độ dài quan sát ({len(co)} != {len(mong)})")
        lech = [f"{t}=rc({a}!={b})" if (t in truong_rc and isinstance(a, int)) else f"{t}=lech"
                for t, a, b in zip(ten_truong, co, mong) if a != b]
        raise Chot2205(f"{nhan}: lệch trường quan sát {lech}")


def _ca2205(fn):
    def ca(c):
        try:
            fn(c)
        except (Chot2205, CliSapDo):
            raise
        except Exception as ex:
            raise CliSapDo(f"giàn cham2205: {type(ex).__name__}: {ex}") from ex
    return ca


_KHOA_LOAI_NEN_2205 = ("GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_PARAMETERS", "WP2205_CARRIER_BOOM")
_TRUONG_TRONG_2205 = ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "co_khoa_pham_vi_lenh",
                      "probe_rc", "probe_val", "hooks_rc", "hooks_val")
MONG_TRONG_2205 = ("tl-test", "tl-test", os.devnull, os.devnull, False, 1, "", 1, "")


def _nen_thu2205(tmp: Path) -> tuple[dict[str, str], Path]:
    """Bản chụp môi trường thử có đủ ba loại khoá: bị `_ep_git_co_lap` ghi đè, bị xoá, và vốn vắng mặt trước lượt gọi."""
    cfg = tmp / f"gitcfg-2205-{time.time_ns()}"
    cfg.write_text("[core]\n\thooksPath = /khong-co-2205\n", encoding="utf-8")
    nen = {k: v for k, v in os.environ.items() if k not in _KHOA_LOAI_NEN_2205 and not _la_cau_hinh_pham_vi_lenh(k)}
    nen.update(GIT_AUTHOR_NAME="wp2205-probe", GIT_AUTHOR_EMAIL="wp2205@probe.invalid", GIT_CONFIG_GLOBAL=str(cfg),
               GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="wp2205.probe", GIT_CONFIG_VALUE_0="sentinel", GIT_CONFIG_KEY_7="wp2205.orphan")
    return nen, cfg


def _kiem_co_lap_trong2205(kho: Path, goi_git: bool = True) -> tuple:
    """Đo từ bên trong lượt lồng: biến môi trường luôn kiểm, lệnh `git config --get` thật chạy ở lần quan sát đầu."""
    if goi_git:
        try:
            r_probe = subprocess.run(["git", "-C", str(kho), "config", "--get", "wp2205.probe"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            r_hooks = subprocess.run(["git", "-C", str(kho), "config", "--get", "core.hooksPath"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        except Exception as ex:
            return ("LOI_GIAN_GIT", f"{type(ex).__name__}: {ex}")
        if r_probe.returncode not in (0, 1) or r_hooks.returncode not in (0, 1):
            return ("LOI_GIAN_GIT", f"git config rc=({r_probe.returncode}, {r_hooks.returncode})")
        gp = (r_probe.returncode, r_probe.stdout.strip(), r_hooks.returncode, r_hooks.stdout.strip())
    else:
        gp = (1, "", 1, "")
    return (os.environ.get("GIT_AUTHOR_NAME"), os.environ.get("GIT_COMMITTER_NAME"),
            os.environ.get("GIT_CONFIG_GLOBAL"), os.environ.get("GIT_CONFIG_SYSTEM"),
            any(_la_cau_hinh_pham_vi_lenh(k) for k in os.environ), *gp)


def _chay_ca_long_2205(c: Ctx, ten_ca: str):
    """Kiểm một ca đăng ký nạp lại `packet_loop_test.py` ở cả hai thứ tự với ca đọc lại Git và ở đường ngoại lệ sau lúc nạp."""
    import contextlib
    global CASES
    kho = _kho_mot_commit(c.tmp / f"kho-2205-{ten_ca[:8]}")

    @_ca2205
    def ca_doc_lai(_):
        p = subprocess.run(["git", "-C", str(kho), "config", "--get", "wp2205.probe"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode not in (0, 1):
            raise CliSapDo(f"giàn cham2205: git config ngoài trả rc={p.returncode}")
        _doi_probe2205((p.returncode, p.stdout.strip(), os.environ.get("GIT_AUTHOR_NAME"), "GIT_COMMITTER_NAME" in os.environ),
                       (0, "sentinel", "wp2205-probe", False), ("probe_rc", "probe_val", "GIT_AUTHOR_NAME", "co_GIT_COMMITTER_NAME"),
                       "ca đọc lại cấu hình Git của tiến trình ngoài", frozenset({"probe_rc"}))

    goc_cases, goc_suite, goc_mfs = CASES, chay_suite, importlib.util.module_from_spec
    try:
        fn_ca = dict(goc_cases)[ten_ca]
        for thu_tu in ((ten_ca, "probe_git_2205"), ("probe_git_2205", ten_ca)):
            nen, _ = _nen_thu2205(c.tmp)
            quan_sat = []
            CASES = [(t, ca_doc_lai if t == "probe_git_2205" else fn_ca) for t in thu_tu]
            with mock.patch.dict(os.environ, nen, clear=True):
                truoc = dict(os.environ)
                def _boc_cs(fn, kenh, _q=quan_sat):
                    def _chay(*a, **k):
                        _q.append((kenh, _kiem_co_lap_trong2205(kho, goi_git=not _q)))
                        try:
                            return fn(*a, **k)
                        finally:
                            _q.append((kenh, _kiem_co_lap_trong2205(kho, goi_git=False)))
                    return _chay
                def boc_mfs(sp):
                    m, orig_exec = goc_mfs(sp), sp.loader.exec_module
                    sp.loader = mock.Mock(wraps=sp.loader, exec_module=lambda mod: (orig_exec(mod), setattr(mod, "chay_suite", _boc_cs(mod.chay_suite, "nap_lai")))[0])
                    return m
                with contextlib.ExitStack() as st_ctx:
                    st_ctx.enter_context(mock.patch.object(importlib.util, "module_from_spec", side_effect=boc_mfs))
                    if ten_ca == "cham2181_dau_cuoi":
                        goc_boc = _boc_cs(goc_suite, "goc")
                        st_ctx.enter_context(mock.patch.dict(globals(), chay_suite=lambda sc, td, chi_chay=None: goc_suite(sc, td, chi_chay) if chi_chay == set(thu_tu) else goc_boc(sc, td, chi_chay)))
                    ket = goc_suite(c.script, c.tmp / f"tt-{ten_ca[:8]}-{thu_tu[0][:5]}", set(thu_tu))
                sau = dict(os.environ)
            if ket[ten_ca] is not None:
                raise CliSapDo(f"giàn cham2205: ca {ten_ca} hỏng ngoài dự kiến: {ket[ten_ca]!r}")
            v_probe = ket["probe_git_2205"]
            if isinstance(v_probe, _TinDungGia):
                raise CliSapDo(str(v_probe).removeprefix("CliSapDo: "))
            for _, obs in quan_sat:
                if obs[:1] == ("LOI_GIAN_GIT",):
                    raise CliSapDo(f"giàn cham2205: probe git trong hỏng: {obs[1]}")
            dem_kenh = dict(Counter(k for k, _ in quan_sat))
            mong_kenh = {"goc": 6, "nap_lai": 14} if ten_ca == "cham2181_dau_cuoi" else {"nap_lai": 4}
            if dem_kenh != mong_kenh:
                raise CliSapDo(f"giàn cham2205: số lượt quan sát lồng của {ten_ca} lệch: {dem_kenh!r} != {mong_kenh!r}")
            _doi2205(v_probe, None, f"{ten_ca} thứ tự {thu_tu}: ca đọc lại")
            _doi_env2205(sau, truoc, f"{ten_ca} thứ tự {thu_tu}: os.environ sau lượt chạy")
            for idx_q, (kenh_q, obs_q) in enumerate(quan_sat):
                _doi_probe2205(obs_q, MONG_TRONG_2205, _TRUONG_TRONG_2205,
                               f"{ten_ca} thứ tự {thu_tu}: cô lập Git lượt lồng #{idx_q} ({kenh_q})", frozenset({"probe_rc", "hooks_rc"}))

        # Đường ngoại lệ: lỗi nổ SAU KHI `exec_module` đã chạy `_ep_git_co_lap(os.environ)` trên môi trường lồng.
        nen, _ = _nen_thu2205(c.tmp)
        da_nap = []
        CASES = [(ten_ca, fn_ca)]
        with mock.patch.dict(os.environ, nen, clear=True):
            truoc = dict(os.environ)
            if ten_ca == "cham2181_dau_cuoi":
                def cham_no(*a, **k):
                    da_nap.append(os.environ.get("GIT_AUTHOR_NAME") == "tl-test")
                    raise RuntimeError("no-sau-nap-2205")
                ctx_err, mong_err = mock.patch.dict(globals(), cham_dot_bien=cham_no), (_TinDungGia, "CliSapDo: giàn cham2181: RuntimeError: no-sau-nap-2205")
            else:
                def mfs_no(sp):
                    m, orig_exec = goc_mfs(sp), sp.loader.exec_module
                    def exec_no(mod):
                        orig_exec(mod)
                        da_nap.append(os.environ.get("GIT_AUTHOR_NAME") == "tl-test")
                        mod.chay_suite = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no-sau-nap-2205"))
                    sp.loader = mock.Mock(wraps=sp.loader, exec_module=exec_no)
                    return m
                ctx_err, mong_err = mock.patch.object(importlib.util, "module_from_spec", side_effect=mfs_no), (str, "RuntimeError: no-sau-nap-2205")
            with ctx_err:
                ket_err = goc_suite(c.script, c.tmp / f"err-{ten_ca[:8]}", {ten_ca})
            sau_err = dict(os.environ)
        v_err = ket_err[ten_ca]
        if (type(v_err), str(v_err)) != mong_err or da_nap != [True]:
            raise CliSapDo(f"giàn cham2205: đường ngoại lệ {ten_ca} không đi đúng mốc sau nạp: {(type(v_err), v_err, da_nap)!r}")
        _doi_env2205(sau_err, truoc, f"{ten_ca} đường ngoại lệ: os.environ phải được khôi phục")
    finally:
        CASES = goc_cases


def case_cham2205_khai_bao(c: Ctx):
    """Ca `dot_bien_test_khai_bao_chay_va_giet_dung_ca` giữ nguyên `os.environ` ngoài và cô lập Git bên trong."""
    _chay_ca_long_2205(c, "dot_bien_test_khai_bao_chay_va_giet_dung_ca")


def case_cham2205_dau_cuoi(c: Ctx):
    """Ca `cham2181_dau_cuoi` giữ nguyên `os.environ` ngoài ở cả hai thứ tự và khi nổ giữa lượt lồng, vẫn cô lập Git bên trong."""
    _chay_ca_long_2205(c, "cham2181_dau_cuoi")


def case_cham2205_legacy_dot_bien(c: Ctx):
    """`_legacy_main`: đột biến nhắm test sửa `os.environ` lúc nạp (như `git_co_lap_lui_ve_ghim_khoa`) không rò sang đột biến kế tiếp
    hay ra ngoài `_legacy_main`, kể cả khi vòng đột biến ném ngoại lệ sau lúc nạp."""
    import contextlib, io
    dich, dc = "dich_2205", DOI_CHUNG_DOCTRINE
    cuoi = '\nif __name__ == "__main__":\n    sys.exit(' + "main())\n"
    sp_tim, sp_thay, _ = MUTANTS["bien_nhan_sha256_khong_nhan_40_la_oid_day_du"]
    kho_sp = CANONICAL.read_text(encoding="utf-8")
    if kho_sp.count(sp_tim) != 1 or sp_thay in kho_sp:
        raise CliSapDo("giàn cham2205: mỏ neo đột biến sản phẩm mượn không còn khớp đúng một chỗ")
    quan_sat_sp, da_cham, goc_cham = [], {}, cham_dot_bien

    def dich_sp(cx):
        if sp_thay in cx.script.read_text(encoding="utf-8"):
            quan_sat_sp.append((os.environ.get("GIT_CONFIG_COUNT"), os.environ.get("GIT_CONFIG_KEY_0"), os.environ.get("GIT_AUTHOR_NAME")))
            raise Chot2205("CHOT_SP_2205")

    def boc_cham(ten_mut, phai_chet, doi_chung, ket_mut, *a, **k):
        da_cham[ten_mut] = str(ket_mut.get(dich))
        return goc_cham(ten_mut, phai_chet, doi_chung, ket_mut, *a, **k)

    so_ngoai = [*((t, lambda _: None) for t in dc), (dich, dich_sp)]
    tim_test = ('    "GIT_CONFIG_GLOBAL": os.devnull,\n    "GIT_CONFIG_SYSTEM": os.devnull,\n', cuoi)
    thay_test = (
        '    "GIT_CONFIG_COUNT": "1",\n    "GIT_CONFIG_KEY_0": "wp2205.ro_ri",\n    "GIT_CONFIG_VALUE_0": "co",\n    "GIT_CONFIG_KEY_9": "wp2205.moi_them",\n',
        f"\nCASES = [*((t, lambda _: None) for t in {list(dc)!r}), ({dich!r}, lambda _: (_ for _ in ()).throw("
        f"AssertionError('CHOT_RO_RI_2205') if (os.environ.get('GIT_CONFIG_KEY_0') == 'wp2205.ro_ri' and os.environ.get('GIT_CONFIG_KEY_9') == 'wp2205.moi_them') else CliSapDo('mất biến đột biến')))]\n" + cuoi,
    )
    mut = {"t2205_ro_ri_test": (tim_test, thay_test, [dich]), "bien_nhan_2205_sp": (sp_tim, sp_thay, [dich])}
    gia = dict(CASES=so_ngoai, MUTANTS=mut, MUTANTS_NHAM_TEST=frozenset({"t2205_ro_ri_test"}), cham_dot_bien=boc_cham,
               LOP_LACH=[], LOP_BAT_OAN=[], ANH_XA_LOP_BAT_OAN={}, _WP1174_MAIN_REQUIRED=set())

    nen, _ = _nen_thu2205(c.tmp)
    ra, them_ten = io.StringIO(), __name__ not in sys.modules
    with mock.patch.dict(os.environ, nen, clear=True):
        truoc = dict(os.environ)
        try:
            with mock.patch.dict(globals(), gia), contextlib.redirect_stdout(ra):
                if them_ten:
                    sys.modules[__name__] = _toi2181()
                rc = _legacy_main()
                ket_nen = dict(globals().get("_WP1174_OUTCOMES", {}))
                so_loi_nen = globals().get("_WP1174_LEGACY_FAILURE_COUNT")
        finally:
            if them_ten:
                sys.modules.pop(__name__, None)
        sau = dict(os.environ)
    loi_nen = {k: v for k, v in ket_nen.items() if v is not None}
    if set(ket_nen) != {t for t, _ in so_ngoai} or loi_nen or rc not in (0, 1):
        raise CliSapDo(f"giàn cham2205: lượt nền _legacy_main hỏng: rc={rc}, loi_nen={loi_nen!r}")
    ly_test, ly_sp = da_cham.get("t2205_ro_ri_test", ""), da_cham.get("bien_nhan_2205_sp", "")
    if len(quan_sat_sp) != 1 or ly_sp != "Chot2205: CHOT_SP_2205" or ly_test not in ("AssertionError: CHOT_RO_RI_2205", "CliSapDo: mất biến đột biến"):
        raise CliSapDo(f"giàn cham2205: đích giả chết sai nguyên nhân: rc={rc}, da_cham={da_cham!r}")
    if rc == 0 and so_loi_nen != 0:
        raise CliSapDo(f"giàn cham2205: so_loi_nen bất thường khi rc=0: {so_loi_nen!r}")
    _doi2205((rc, ly_test), (0, "AssertionError: CHOT_RO_RI_2205"), "đột biến test phải giữ biến môi trường của chính nó tới hết chay_suite")
    _doi_probe2205(quan_sat_sp[0], ("1", "wp2205.probe", "wp2205-probe"), ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_AUTHOR_NAME"),
                   "đột biến sản phẩm kế tiếp không được nhiễm biến của đột biến test trước nó")
    _doi_env2205(sau, truoc, "_legacy_main đường thành công: os.environ sau lượt chạy")

    nen, _ = _nen_thu2205(c.tmp)
    da_qua = []
    with mock.patch.dict(os.environ, nen, clear=True):
        truoc = dict(os.environ)
        def ctrl_no(ten_mut, *a):
            da_qua.append((ten_mut, os.environ.get("GIT_CONFIG_KEY_0") == "wp2205.ro_ri"))
            raise RuntimeError("no-legacy-2205")
        try:
            with mock.patch.dict(globals(), {**gia, "_controls2192": ctrl_no}), contextlib.redirect_stdout(io.StringIO()):
                if them_ten:
                    sys.modules[__name__] = _toi2181()
                try:
                    _legacy_main()
                except RuntimeError as ex:
                    if str(ex) != "no-legacy-2205":
                        raise CliSapDo(f"giàn cham2205: ngoại lệ lạ {ex!r}") from ex
                else:
                    raise CliSapDo("giàn cham2205: _legacy_main không ném ngoại lệ dự kiến")
        finally:
            if them_ten:
                sys.modules.pop(__name__, None)
        sau_err = dict(os.environ)
    if da_qua != [("t2205_ro_ri_test", True)]:
        raise CliSapDo(f"giàn cham2205: chưa nạp đột biến test trước khi nổ trong khối with: {da_qua!r}")
    _doi_env2205(sau_err, truoc, "_legacy_main đường ngoại lệ: os.environ sau khi nổ")


def case_cham2205_carrier(c: Ctx):
    """`_carrier1174` nhánh `wp1174_candidate`: nạp bản sao `packet_loop_test.py` không làm đổi `os.environ` hay làm mất trạng thái `sys.modules`,
    ở cả đường thành công và đường ngoại lệ, nhưng bên trong vẫn cô lập Git."""
    import contextlib, io
    kho = c.tmp / "kho-carrier-2205"
    _git_dung_kho("init", "-q", kho)
    for p in _WP1174_PATHS:
        tep = kho / p
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text("# fixture\n", encoding="utf-8", newline="\n")
    log_trong = c.tmp / "carrier-trong.json"
    probe_gia = {
        "status": "passed",
        "checks": {k: True for k in ("mount", "statfs", "same_mount", "lock_process", "cloexec", "link_noreplace", "replace", "fsync_file", "fsync_dir", "readback", "tripwire")},
        "raw": {
            "facts": {"mount_id": "3", "device": "0:1", "mountpoint": "/fixture", "filesystem": "ext4", "magic": 0xEF53, "st_dev": 1},
            "outcomes": {k: True for k in ("file_fsync_directory_fsync_readback", "link_no_replace_eexist", "replace", "cloexec", "lock_contention_process", "fixed_lock_retained", "mount_identity", "tripwire")},
            "native_seam_used": False,
        },
    }
    ma_test_mini = (
        "import json, os, subprocess\n"
        f"_GIT_BIEN_CO_LAP = {_GIT_BIEN_CO_LAP!r}\n"
        "for _k in [k for k in os.environ if k == 'GIT_CONFIG_COUNT' or k.startswith(('GIT_CONFIG_KEY_', 'GIT_CONFIG_VALUE_'))]:\n"
        "    del os.environ[_k]\n"
        "os.environ.update(_GIT_BIEN_CO_LAP)\n"
        f"_WP1174_NATIVE_FACTS = {probe_gia!r}\n"
        "def chay_suite(product, td, chi_chay=None):\n"
        "    try:\n"
        f"        r = subprocess.run(['git', '-C', {str(kho)!r}, 'config', '--get', 'wp2205.probe'], capture_output=True, text=True)\n"
        "        gp = ['ok', r.returncode, r.stdout.strip()] if r.returncode in (0, 1) else ['loi_gian', f'rc={r.returncode}', '']\n"
        "    except Exception as ex:\n"
        "        gp = ['loi_gian', f'{type(ex).__name__}: {ex}', '']\n"
        f"    open({str(log_trong)!r}, 'w', encoding='utf-8').write(json.dumps([os.environ.get('GIT_AUTHOR_NAME'), 'GIT_CONFIG_COUNT' in os.environ, *gp]))\n"
        "    if os.environ.get('WP2205_CARRIER_BOOM') == '1':\n"
        "        raise RuntimeError('no-carrier-2205')\n"
        "    return {t: None for t in (chi_chay or ())}\n"
    )
    (kho / _WP1174_PATHS[1]).write_text(ma_test_mini, encoding="utf-8", newline="\n")
    _git_dung_kho("-C", kho, "add", ".")
    _git_dung_kho("-C", kho, "commit", "-q", "-m", "nen-carrier")
    head = _g(kho, "rev-parse", "HEAD")
    ev = c.tmp / "event-1275.json"
    ev.write_text(json.dumps({"number": WP1174_SOURCE_PR, "repository": {"full_name": "ducthangho/tra-luat"},
                              "pull_request": {"number": WP1174_SOURCE_PR, "head": {"sha": head}}}), encoding="utf-8")
    gh_env = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": "ducthangho/tra-luat", "GITHUB_EVENT_NAME": "pull_request",
              "GITHUB_SHA": head, "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_JOB": "gate", "GITHUB_EVENT_PATH": str(ev)}
    gia_glob = dict(ROOT=kho, WP1174_REQUIRED={"wp1174_profile_native_linux", "wp1174_windows_claim_rejected"})
    sentinel_mod = object()

    for boom, co_truoc in ((False, False), (True, False), (False, True)):
        nen, _ = _nen_thu2205(c.tmp)
        nen.update(gh_env)
        if boom:
            nen["WP2205_CARRIER_BOOM"] = "1"
        log_trong.unlink(missing_ok=True)
        with mock.patch.dict(sys.modules):
            if co_truoc:
                sys.modules["wp1174_native_exact_h"] = sentinel_mod
            else:
                sys.modules.pop("wp1174_native_exact_h", None)
            with mock.patch.dict(os.environ, nen, clear=True):
                truoc = dict(os.environ)
                with mock.patch.dict(globals(), gia_glob), mock.patch.object(platform, "system", return_value="Linux"), contextlib.redirect_stdout(io.StringIO()):
                    if boom:
                        try:
                            _carrier1174({})
                        except RuntimeError as ex:
                            if str(ex) != "no-carrier-2205":
                                raise CliSapDo(f"giàn cham2205: ngoại lệ carrier lạ {ex!r}") from ex
                        else:
                            raise CliSapDo("giàn cham2205: _carrier1174 không ném ngoại lệ dự kiến")
                    else:
                        if not _carrier1174({}):
                            raise CliSapDo("giàn cham2205: _carrier1174 trả False trên fixture hợp lệ")
                sau = dict(os.environ)
            mod_sau = sys.modules.get("wp1174_native_exact_h")
        if not log_trong.is_file():
            raise CliSapDo(f"giàn cham2205: _carrier1174 chưa chạy tới chay_suite bên trong (boom={boom})")
        doc_trong = tuple(json.loads(log_trong.read_text(encoding="utf-8")))
        if doc_trong[2] == "loi_gian":
            raise CliSapDo(f"giàn cham2205: probe git trong carrier hỏng: {doc_trong[3]}")
        _doi_probe2205(doc_trong, ("tl-test", False, "ok", 1, ""), ("GIT_AUTHOR_NAME", "co_GIT_CONFIG_COUNT", "trang_thai_git", "probe_rc", "probe_val"),
                       f"carrier boom={boom}: cô lập Git bên trong", frozenset({"probe_rc"}))
        _doi_env2205(sau, truoc, f"carrier boom={boom}: khôi phục os.environ")
        _doi2205(mod_sau is sentinel_mod if co_truoc else mod_sau is None, True, f"carrier boom={boom} co_truoc={co_truoc}: khôi phục sys.modules")


CASES += [(k[5:], _ca2205(f)) for k, f in list(globals().items()) if k.startswith("case_cham2205_")]
MUTANTS.update({"t2205_" + t: (a, b, ["cham2205_" + ca]) for t, a, b, ca in [   # mỏ neo ghép bằng dấu cộng để không tự khớp
    ("khai_bao_bo_khoi_phuc", "    with mock.patch.dict(" + "os.environ):\n        spec.loader.exec_module(suite)\n",
     "    if True:\n        spec.loader.exec_module(suite)\n", "khai_bao"),
    ("khai_bao_bo_ngoai_le", ("    with mock.patch.dict(" + "os.environ):\n        spec.loader.exec_module(suite)\n",
      '        ket = suite.chay_suite(script, mut_dir / "run", ' + "chi_chay=set(phai_chet))\n"),
     ("    _cu2205 = dict(os.environ)\n    if True:\n        spec.loader.exec_module(suite)\n",
      '        ket = suite.chay_suite(script, mut_dir / "run", chi_chay=set(phai_chet))\n        os.environ.clear(); os.environ.update(_cu2205)\n'), "khai_bao"),
    ("khai_bao_khong_xoa_moi", ("    with mock.patch.dict(" + "os.environ):\n        spec.loader.exec_module(suite)\n",
      '        ket = suite.chay_suite(script, mut_dir / "run", ' + "chi_chay=set(phai_chet))\n"),
     ("    _cu2205 = dict(os.environ)\n    try:\n        spec.loader.exec_module(suite)\n",
      '        ket = suite.chay_suite(script, mut_dir / "run", chi_chay=set(phai_chet))\n    finally:\n        os.environ.update(_cu2205)\n'), "khai_bao"),
    ("khai_bao_chi_boc_nap", ("    with mock.patch.dict(" + "os.environ):\n        spec.loader.exec_module(suite)\n",
      '        ket = suite.chay_suite(script, mut_dir / "run", ' + "chi_chay=set(phai_chet))\n"),
     ("    with mock.patch.dict(os.environ):\n        spec.loader.exec_module(suite)\n",
      '    ket = suite.chay_suite(script, mut_dir / "run", chi_chay=set(phai_chet))\n'), "khai_bao"),
    ("dau_cuoi_bo_khoi_phuc", "with mock.patch.dict(globals(), gia), mock.patch.dict(" + "os.environ), contextlib.redirect_stdout(ra):\n",
     "with mock.patch.dict(globals(), gia), contextlib.redirect_stdout(ra):\n", "dau_cuoi"),
    ("dau_cuoi_bo_ngoai_le", ("        with mock.patch.dict(globals(), gia), mock.patch.dict(" + "os.environ), contextlib.redirect_stdout(ra):\n",
      '            so_loi = globals()["_WP1174_LEGACY_' + 'FAILURE_COUNT"]\n'),
     ("        _cu2205 = dict(os.environ)\n        with mock.patch.dict(globals(), gia), contextlib.redirect_stdout(ra):\n",
      '            so_loi = globals()["_WP1174_LEGACY_FAILURE_COUNT"]\n            os.environ.clear(); os.environ.update(_cu2205)\n'), "dau_cuoi"),
    ("dau_cuoi_khong_xoa_moi", ("        with mock.patch.dict(globals(), gia), mock.patch.dict(" + "os.environ), contextlib.redirect_stdout(ra):\n",
      '            so_loi = globals()["_WP1174_LEGACY_' + 'FAILURE_COUNT"]\n'),
     ("        _cu2205 = dict(os.environ)\n        try:\n          with mock.patch.dict(globals(), gia), contextlib.redirect_stdout(ra):\n",
      '            so_loi = globals()["_WP1174_LEGACY_FAILURE_COUNT"]\n        finally:\n          os.environ.update(_cu2205)\n'), "dau_cuoi"),
    ("dau_cuoi_bo_co_lap_trong", "        with mock.patch.dict(globals(), gia), mock.patch.dict(os.environ), contextlib.redirect_stdout(ra):\n            _ep_git_co_lap(" + "os.environ)\n",
     "        with mock.patch.dict(globals(), gia), mock.patch.dict(os.environ), contextlib.redirect_stdout(ra):\n            pass\n", "dau_cuoi"),
    ("legacy_bo_khoi_phuc", "            suite = sys.modules[__name__]\n            with mock.patch.dict(" + "os.environ):\n",
     "            suite = sys.modules[__name__]\n            if True:\n", "legacy_dot_bien"),
    ("legacy_bo_ngoai_le", ("            suite = sys.modules[__name__]\n            with mock.patch.dict(" + "os.environ):\n",
      "                ket_mut = suite.chay_suite(mut, mut_dir,\n                                           chi_chay=set(phai_chet) " + "| set(doi_chung))\n"),
     ("            suite = sys.modules[__name__]\n            _cu2205 = dict(os.environ)\n            if True:\n",
      "                ket_mut = suite.chay_suite(mut, mut_dir,\n                                           chi_chay=set(phai_chet) | set(doi_chung))\n                os.environ.clear(); os.environ.update(_cu2205)\n"), "legacy_dot_bien"),
    ("legacy_khong_xoa_moi", ("            suite = sys.modules[__name__]\n            with mock.patch.dict(" + "os.environ):\n",
      "                ket_mut = suite.chay_suite(mut, mut_dir,\n                                           chi_chay=set(phai_chet) " + "| set(doi_chung))\n"),
     ("            suite = sys.modules[__name__]\n            _cu2205 = dict(os.environ)\n            try:\n",
      "                ket_mut = suite.chay_suite(mut, mut_dir,\n                                           chi_chay=set(phai_chet) | set(doi_chung))\n            finally:\n                os.environ.update(_cu2205)\n"), "legacy_dot_bien"),
    ("legacy_chi_boc_nap", ("            suite = sys.modules[__name__]\n            with mock.patch.dict(" + "os.environ):\n",
      "                doi_chung = _doi_chung" + "_khac_ho(phai_chet) + _controls1187(ten_mut, phai_chet) + _controls1174(ten_mut, phai_chet) + _controls2192(ten_mut, phai_chet)\n"
      "                ket_mut = suite.chay_suite(mut, mut_dir,\n                                           chi_chay=set(phai_chet) | set(doi_chung))\n"),
     ("            suite = sys.modules[__name__]\n            with mock.patch.dict(os.environ):\n",
      "            doi_chung = _doi_chung" + "_khac_ho(phai_chet) + _controls1187(ten_mut, phai_chet) + _controls1174(ten_mut, phai_chet) + _controls2192(ten_mut, phai_chet)\n"
      "            ket_mut = suite.chay_suite(mut, mut_dir,\n                                       chi_chay=set(phai_chet) | set(doi_chung))\n"), "legacy_dot_bien"),
    ("carrier_bo_khoi_phuc", "            with mock.patch.dict(" + "os.environ), mock.patch.dict(sys.modules, {loader.name: suite}):\n",
     "            with mock.patch.dict(sys.modules, {loader.name: suite}):\n", "carrier"),
    ("carrier_bo_ngoai_le", ("            with mock.patch.dict(" + "os.environ), mock.patch.dict(sys.modules, {loader.name: suite}):\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",' + "chi_chay=required)\n"),
     ("            _cu2205 = dict(os.environ)\n            with mock.patch.dict(sys.modules, {loader.name: suite}):\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",chi_chay=required)\n                os.environ.clear(); os.environ.update(_cu2205)\n'), "carrier"),
    ("carrier_khong_xoa_moi", ("            with mock.patch.dict(" + "os.environ), mock.patch.dict(sys.modules, {loader.name: suite}):\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",' + "chi_chay=required)\n"),
     ("            _cu2205 = dict(os.environ)\n            try:\n              with mock.patch.dict(sys.modules, {loader.name: suite}):\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",chi_chay=required)\n            finally:\n              os.environ.update(_cu2205)\n'), "carrier"),
    ("carrier_chi_boc_nap", ("            with mock.patch.dict(" + "os.environ), mock.patch.dict(sys.modules, {loader.name: suite}):\n"
      "                loader.loader.exec_module(suite)\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",' + "chi_chay=required)\n"),
     ("            with mock.patch.dict(sys.modules, {loader.name: suite}):\n"
      "                with mock.patch.dict(os.environ):\n                    loader.loader.exec_module(suite)\n",
      '                result=suite.chay_suite(product,Path(td)/"cases",chi_chay=required)\n'), "carrier"),
    ("carrier_bo_sys_modules", "            with mock.patch.dict(os.environ), mock.patch.dict(" + "sys.modules, {loader.name: suite}):\n",
     "            sys.modules[loader.name] = suite\n            with mock.patch.dict(os.environ):\n", "carrier")]})
MUTANTS_NHAM_TEST = MUTANTS_NHAM_TEST | {k for k in MUTANTS if k.startswith("t2205_")}
# --- hết #2205 -----------------------------------------------------------------------------------------------------------------

'''

EDITS_2205 = (
    (
        "import_mock",
        "from collections import Counter\nfrom pathlib import Path\n\nfrom launcher import ky_ban_ghi_luot\n",
        "from collections import Counter\nfrom pathlib import Path\nfrom unittest import mock\n\nfrom launcher import ky_ban_ghi_luot\n",
    ),
    (
        "b1_khai_bao",
        (
            '    spec = importlib.util.spec_from_file_location("packet_loop_test_khoa_neo", test_mut)\n'
            "    suite = importlib.util.module_from_spec(spec)\n"
            "    spec.loader.exec_module(suite)\n"
            '    ket = suite.chay_suite(script, mut_dir / "run", chi_chay=set(phai_chet))\n'
        ),
        (
            '    spec = importlib.util.spec_from_file_location("packet_loop_test_khoa_neo", test_mut)\n'
            "    suite = importlib.util.module_from_spec(spec)\n"
            "    with mock.patch.dict(os.environ):\n"
            "        spec.loader.exec_module(suite)\n"
            '        ket = suite.chay_suite(script, mut_dir / "run", chi_chay=set(phai_chet))\n'
        ),
    ),
    (
        "b2_legacy_main",
        (
            "            suite = sys.modules[__name__]\n"
            "            if dot_bien_test:\n"
            '                test_mut = mut_dir / "packet_loop_test.py"\n'
            '                test_mut.write_text(than, encoding="utf-8", newline="\\n")\n'
            '                spec = importlib.util.spec_from_file_location(f"packet_loop_test_{ten_mut}", test_mut)\n'
            "                suite = importlib.util.module_from_spec(spec)\n"
            "                spec.loader.exec_module(suite)\n"
            "                suite.HERE = HERE  # fixture canonical; __file__ vẫn là harness đột biến\n"
            "                suite.ROOT = ROOT\n"
            "            # #2181: đối chứng lấy từ harness GỐC; hỏi `suite` thì đột biến tự bỏ được đối chứng của chính nó\n"
            "            doi_chung = _doi_chung_khac_ho(phai_chet) + _controls1187(ten_mut, phai_chet) + _controls1174(ten_mut, phai_chet) + _controls2192(ten_mut, phai_chet)\n"
            "            ket_mut = suite.chay_suite(mut, mut_dir,\n"
            "                                       chi_chay=set(phai_chet) | set(doi_chung))\n"
        ),
        (
            "            suite = sys.modules[__name__]\n"
            "            with mock.patch.dict(os.environ):\n"
            "                if dot_bien_test:\n"
            '                    test_mut = mut_dir / "packet_loop_test.py"\n'
            '                    test_mut.write_text(than, encoding="utf-8", newline="\\n")\n'
            '                    spec = importlib.util.spec_from_file_location(f"packet_loop_test_{ten_mut}", test_mut)\n'
            "                    suite = importlib.util.module_from_spec(spec)\n"
            "                    spec.loader.exec_module(suite)\n"
            "                    suite.HERE = HERE  # fixture canonical; __file__ vẫn là harness đột biến\n"
            "                    suite.ROOT = ROOT\n"
            "                # #2181: đối chứng lấy từ harness GỐC; hỏi `suite` thì đột biến tự bỏ được đối chứng của chính nó\n"
            "                doi_chung = _doi_chung_khac_ho(phai_chet) + _controls1187(ten_mut, phai_chet) + _controls1174(ten_mut, phai_chet) + _controls2192(ten_mut, phai_chet)\n"
            "                ket_mut = suite.chay_suite(mut, mut_dir,\n"
            "                                           chi_chay=set(phai_chet) | set(doi_chung))\n"
        ),
    ),
    (
        "b3_carrier1174",
        (
            '            loader=importlib.util.spec_from_file_location("wp1174_native_exact_h",test)\n'
            "            suite=importlib.util.module_from_spec(loader);sys.modules[loader.name]=suite;loader.loader.exec_module(suite)\n"
            "            snapshot_before=_snapshot1174(clone)\n"
            '            digests=dict(product=hashlib.sha256(product.read_bytes()).hexdigest(),test=hashlib.sha256(test.read_bytes()).hexdigest())\n'
            '            result=suite.chay_suite(product,Path(td)/"cases",chi_chay=required)\n'
        ),
        (
            '            loader=importlib.util.spec_from_file_location("wp1174_native_exact_h",test)\n'
            "            suite=importlib.util.module_from_spec(loader)\n"
            "            with mock.patch.dict(os.environ), mock.patch.dict(sys.modules, {loader.name: suite}):\n"
            "                loader.loader.exec_module(suite)\n"
            "                snapshot_before=_snapshot1174(clone)\n"
            '                digests=dict(product=hashlib.sha256(product.read_bytes()).hexdigest(),test=hashlib.sha256(test.read_bytes()).hexdigest())\n'
            '                result=suite.chay_suite(product,Path(td)/"cases",chi_chay=required)\n'
        ),
    ),
    (
        "b4_cham2181_dau_cuoi",
        (
            "        with mock.patch.dict(globals(), gia), contextlib.redirect_stdout(ra):\n"
            "            if them_ten:\n"
            "                sys.modules[__name__] = _toi2181()\n"
            "            rc = _legacy_main()\n"
            '            so_loi = globals()["_WP1174_LEGACY_FAILURE_COUNT"]\n'
        ),
        (
            "        with mock.patch.dict(globals(), gia), mock.patch.dict(os.environ), contextlib.redirect_stdout(ra):\n"
            "            _ep_git_co_lap(os.environ)\n"
            "            if them_ten:\n"
            "                sys.modules[__name__] = _toi2181()\n"
            "            rc = _legacy_main()\n"
            '            so_loi = globals()["_WP1174_LEGACY_FAILURE_COUNT"]\n'
        ),
    ),
    (
        "m2181_neo_thut_le",
        '    ("doi_chung_tu_dot_bien", "            doi_chung = _doi_chung" + "_khac_ho(phai_chet)", "            doi_chung = suite._doi_chung_khac_ho(phai_chet)", "dau_cuoi"),\n',
        '    ("doi_chung_tu_dot_bien", "                doi_chung = _doi_chung" + "_khac_ho(phai_chet)", "                doi_chung = suite._doi_chung_khac_ho(phai_chet)", "dau_cuoi"),\n',
    ),
    (
        "khoa_bam_legacy_main",
        f'"_legacy_main": "{BAM_NEN["_legacy_main"]}"',
        f'"_legacy_main": "{BAM_MOI["_legacy_main"]}"',
    ),
    (
        "khoi_ca_va_dot_bien_2205",
        'if __name__ == "__main__":\n    sys.exit(main())\n',
        BLOCK_2205 + 'if __name__ == "__main__":\n    sys.exit(main())\n',
    ),
)

CA_GHIM = (
    "moc_dot_bien_phai_khop_DUNG_MOT_CHO",
    "moc_kiem_TU_NO_co_rang",
    "fixture_git_KHONG_an_config_toan_cuc",
    "doctrine_scan_sach_xanh",
    "ac18_nfkc_hai_cham_toan_rong",
    "ac19_oan_claude_md_master",
    "bien_nhan_sha256_full64_va_tien_to40_dem_MOT",
    "phan_loai_dot_bien_san_pham_neo_trung_test_van_DO",
    "dot_bien_test_khai_bao_chay_va_giet_dung_ca",
    "dot_bien_test_neo_chet_van_DO",
    "trung2188_ham",
    "trung2188_hai_cua",
    "cham2181_boqua",
    "cham2181_cham",
    "cham2181_dau_cuoi",
    "cham2181_root_khong_tha",
    "cham2181_khoa",
    "cham2205_khai_bao",
    "cham2205_dau_cuoi",
    "cham2205_legacy_dot_bien",
    "cham2205_carrier",
)

DB_GHIM = {
    "bien_nhan_sha256_khong_nhan_40_la_oid_day_du": (["bien_nhan_sha256_full64_va_tien_to40_dem_MOT"], False),
    "git_co_lap_tha_vo_dieu_kien": (["fixture_git_KHONG_an_config_toan_cuc"], True),
    "git_co_lap_bo_sot_pham_vi_lenh": (["fixture_git_KHONG_an_config_toan_cuc"], True),
    "git_co_lap_lui_ve_ghim_khoa": (["fixture_git_KHONG_an_config_toan_cuc"], True),
    "t2181_doi_chung_tu_dot_bien": (["cham2181_dau_cuoi"], True),
    "t2181_bo_so_loi": (["cham2181_dau_cuoi"], True),
    "t2181_bo_dong_bao": (["cham2181_dau_cuoi"], True),
    "t2181_khoa_dieu_kien_hiem": (["cham2181_khoa"], True),
    "t2181_khoa_gan_lai": (["cham2181_khoa"], True),
    "t2205_khai_bao_bo_khoi_phuc": (["cham2205_khai_bao"], True),
    "t2205_khai_bao_bo_ngoai_le": (["cham2205_khai_bao"], True),
    "t2205_khai_bao_khong_xoa_moi": (["cham2205_khai_bao"], True),
    "t2205_khai_bao_chi_boc_nap": (["cham2205_khai_bao"], True),
    "t2205_dau_cuoi_bo_khoi_phuc": (["cham2205_dau_cuoi"], True),
    "t2205_dau_cuoi_bo_ngoai_le": (["cham2205_dau_cuoi"], True),
    "t2205_dau_cuoi_khong_xoa_moi": (["cham2205_dau_cuoi"], True),
    "t2205_dau_cuoi_bo_co_lap_trong": (["cham2205_dau_cuoi"], True),
    "t2205_legacy_bo_khoi_phuc": (["cham2205_legacy_dot_bien"], True),
    "t2205_legacy_bo_ngoai_le": (["cham2205_legacy_dot_bien"], True),
    "t2205_legacy_khong_xoa_moi": (["cham2205_legacy_dot_bien"], True),
    "t2205_legacy_chi_boc_nap": (["cham2205_legacy_dot_bien"], True),
    "t2205_carrier_bo_khoi_phuc": (["cham2205_carrier"], True),
    "t2205_carrier_bo_ngoai_le": (["cham2205_carrier"], True),
    "t2205_carrier_khong_xoa_moi": (["cham2205_carrier"], True),
    "t2205_carrier_chi_boc_nap": (["cham2205_carrier"], True),
    "t2205_carrier_bo_sys_modules": (["cham2205_carrier"], True),
}

CA_CI_DUONG_NHANH = (
    "t100_packet_loop_chay_chi_khi_diff_cham_phu_thuoc",
    "t101_packet_loop_manh_phan_hoach_dung_tap_bat_buoc",
    "t102_packet_loop_gom_so_tap_ca",
    "t103_packet_loop_bo_boc_giu_chot_main_goc",
)


def _bam_ham(src: str, danh_sach: dict[str, str], nhan: str) -> None:
    cay = ast.parse(src)
    theo_ten = {}
    for nut in cay.body:
        if isinstance(nut, ast.FunctionDef) and nut.name in danh_sach:
            if nut.name in theo_ten:
                raise ValueError(f"{nhan}: hàm {nut.name} định nghĩa lặp")
            doan = ast.get_source_segment(src, nut)
            theo_ten[nut.name] = hashlib.sha256((doan or "").encode("utf-8")).hexdigest()
    for ten, mong in danh_sach.items():
        if theo_ten.get(ten) != mong:
            raise ValueError(f"{nhan}: hàm {ten} có băm {theo_ten.get(ten)} != {mong}")


def ap_bien_doi_2205(raw_b: bytes) -> bytes:
    if b"\r" in raw_b:
        raise ValueError("nền B chứa CR")
    src = raw_b.decode("utf-8")
    _bam_ham(src, BAM_NEN, "nền B")
    for ten_muc, cu, moi in EDITS_2205:
        so = src.count(cu)
        if so != 1:
            raise ValueError(f"mỏ neo {ten_muc} khớp {so} chỗ (đòi đúng 1)")
        src = src.replace(cu, moi, 1)
    _bam_ham(src, BAM_MOI, "ứng viên H")
    out = src.encode("utf-8")
    if b"\r" in out:
        raise ValueError("bản biến đổi chứa CR")
    return out


def cmd_ap(kho: pathlib.Path) -> int:
    dich = kho / TEP_DICH
    out = ap_bien_doi_2205(dich.read_bytes())
    dich.write_bytes(out)
    print(f"AP: ĐẠT · sha256={hashlib.sha256(out).hexdigest()} · bytes={len(out)}")
    return 0


def _git(kho: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(kho), *args], capture_output=True)


def cmd_a1(kho: pathlib.Path, b_oid: str, h_oid: str) -> int:
    loi = []
    if _git(kho, "merge-base", "--is-ancestor", BASE_TOI_THIEU, b_oid).returncode != 0:
        loi.append(f"B ({b_oid}) không có {BASE_TOI_THIEU} làm tổ tiên")
    if _git(kho, "merge-base", "--is-ancestor", b_oid, h_oid).returncode != 0:
        loi.append(f"H ({h_oid}) không có B ({b_oid}) làm tổ tiên")
    rb = _git(kho, "show", f"{b_oid}:{TEP_DICH}")
    rh = _git(kho, "show", f"{h_oid}:{TEP_DICH}")
    if rb.returncode != 0 or rh.returncode != 0:
        print(f"A1: LỆCH · không đọc được {TEP_DICH} ở B hoặc H")
        return 1
    try:
        mong = ap_bien_doi_2205(rb.stdout)
    except ValueError as ex:
        print(f"A1: LỆCH · {ex}")
        return 1
    sha_b = hashlib.sha256(rb.stdout).hexdigest()
    sha_h = hashlib.sha256(rh.stdout).hexdigest()
    sha_m = hashlib.sha256(mong).hexdigest()
    if rh.stdout != mong:
        loi.append(f"byte ở H ({sha_h}) khác ap_bien_doi_2205(B) ({sha_m})")
    raw = _git(kho, "diff", "--raw", "--no-renames", b_oid, h_oid).stdout.decode("utf-8", "replace").splitlines()
    if len(raw) != 1 or not re.fullmatch(rf":100644 100644 [0-9a-f]+ [0-9a-f]+ M\t{re.escape(TEP_DICH)}", raw[0]):
        loi.append(f"diff --raw lệch: {raw!r}")
    num = _git(kho, "diff", "--numstat", b_oid, h_oid).stdout.decode("utf-8", "replace").strip()
    if num != f"{SO_DONG_THEM}\t{SO_DONG_XOA}\t{TEP_DICH}":
        loi.append(f"numstat lệch: {num!r}")
    chk = _git(kho, "diff", "--check", b_oid, h_oid)
    if chk.returncode != 0 or chk.stdout or chk.stderr:
        loi.append(f"diff --check đỏ: rc={chk.returncode}")
    if loi:
        print("A1: LỆCH · " + "; ".join(loi))
        return 1
    print(f"A1: ĐẠT · sha256_B={sha_b} · sha256_H={sha_h} · +{SO_DONG_THEM}/-{SO_DONG_XOA}")
    return 0


def cmd_a2(kho_h: pathlib.Path) -> int:
    sys.path.insert(0, str(kho_h / ".claude/dev"))
    import packet_loop_test_manh as M
    T = M.nap(kho_h / ".claude/dev")
    so_ca = dict(T.CASES)
    loi = [f"thiếu ca {c}" for c in CA_GHIM if c not in so_ca]
    for m, (dich, nham_test) in DB_GHIM.items():
        if m not in T.MUTANTS:
            loi.append(f"thiếu đột biến {m}")
            continue
        if list(T.MUTANTS[m][2]) != dich:
            loi.append(f"ca đích {m} lệch: {T.MUTANTS[m][2]!r} != {dich!r}")
        if (m in T.MUTANTS_NHAM_TEST) != nham_test:
            loi.append(f"phân loại nhắm test {m} lệch")
    if loi:
        print("A2: LỆCH · " + "; ".join(loi))
        return 1
    ra = io.StringIO()
    with contextlib.redirect_stdout(ra):
        rc, da_chay, _, luot = M.chay(T, list(CA_GHIM), lambda _: set(DB_GHIM))
    out = ra.getvalue()
    print(out, flush=True)
    giet = collections.Counter(re.findall(r"^  ok  (\S+) → giết ([1-9]\d*) ca đích", out, re.M))
    theo_ten = {m: (so, int(k)) for (m, k), so in giet.items()}
    so_sp = sum(not nt for _, nt in DB_GHIM.values())
    loi.extend(
        [f"rc {rc}"] * (rc != 0)
        + [f"số lượt sản phẩm {luot} != {so_sp}"] * (luot != so_sp)
        + [f"tập ca đã chạy lệch: {len(da_chay)}/{len(CA_GHIM)}"] * (sorted(da_chay) != sorted(CA_GHIM))
        + ["dòng nền lệch"] * (f"nền: {len(CA_GHIM)}/{len(CA_GHIM)} đạt · BỎ QUA: 0" not in out.splitlines())
        + [f"đột biến thiếu, lặp hay sai số ca đích: {m}" for m, (dich, _) in DB_GHIM.items() if theo_ten.get(m) != (1, len(dich))]
        + [f"đột biến lạ: {m}" for m in theo_ten if m not in DB_GHIM]
        + [f"dòng đỏ hay bỏ qua: {d[:140]}" for d in out.splitlines() if d.startswith(("  ĐỎ  ", "  BỎ QUA  "))]
    )
    if loi:
        print("A2: LỆCH · " + "; ".join(loi))
        return 1
    print(f"A2: ĐẠT · {len(CA_GHIM)}/{len(CA_GHIM)} ca · {len(DB_GHIM)}/{len(DB_GHIM)} đột biến")
    return 0


def cmd_a3(kho: pathlib.Path, cot_yeu_cau: str) -> int:
    sys.path.insert(0, str(kho / ".claude/dev"))
    import packet_loop_test_manh as M
    T = M.nap(kho / ".claude/dev")
    dong = []
    with tempfile.TemporaryDirectory(prefix="a3_2205_") as td:
        tmp = pathlib.Path(td)
        kho_p = T._kho_mot_commit(tmp / "kho-probe")
        cfg = tmp / "gitcfg"
        cfg.write_text("[core]\n\thooksPath = /khong-co-a3\n", encoding="utf-8")

        def dung_nen():
            d = {k: v for k, v in os.environ.items()
                 if k not in ("GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_PARAMETERS", "WP2205_CARRIER_BOOM")
                 and not T._la_cau_hinh_pham_vi_lenh(k)}
            d.update(GIT_AUTHOR_NAME="wp2205-probe", GIT_CONFIG_GLOBAL=str(cfg),
                     GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="wp2205.probe", GIT_CONFIG_VALUE_0="sentinel")
            return d

        def doc_git(_):
            p = subprocess.run(["git", "-C", str(kho_p), "config", "--get", "wp2205.probe"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            assert p.returncode == 0 and p.stdout.strip() == "sentinel"

        goc_cases = T.CASES
        try:
            for nhan, ten_ca, duoi in (
                ("probe_dau_cuoi", "cham2181_dau_cuoi", "ca đọc lại"),
                ("probe_khai_bao", "dot_bien_test_khai_bao_chay_va_giet_dung_ca", "ca khai báo"),
            ):
                fn = dict(goc_cases)[ten_ca]
                T.CASES = [(ten_ca, fn), ("doc_git", doc_git)]
                with mock.patch.dict(os.environ, dung_nen(), clear=True):
                    truoc = dict(os.environ)
                    ket1 = T.chay_suite(T.CANONICAL, tmp / f"r1-{nhan}", {ten_ca, "doc_git"})
                    sau1 = dict(os.environ)
                T.CASES = [("doc_git", doc_git), (ten_ca, fn)]
                with mock.patch.dict(os.environ, dung_nen(), clear=True):
                    ket2 = T.chay_suite(T.CANONICAL, tmp / f"r2-{nhan}", {ten_ca, "doc_git"})
                lech = sorted(k for k in set(truoc) | set(sau1) if truoc.get(k) != sau1.get(k))
                dong.append(f"{nhan}: lech={len(lech)} ket1_doc={ket1['doc_git'] is None} ket2_doc={ket2['doc_git'] is None} ({duoi})")
        finally:
            T.CASES = goc_cases

        with mock.patch.dict(os.environ, dict(os.environ), clear=True):
            os.environ.pop("GIT_CONFIG_COUNT", None)
            os.environ.pop("GIT_CONFIG_KEY_0", None)
            os.environ.pop("GIT_CONFIG_VALUE_0", None)
            with contextlib.redirect_stdout(io.StringIO()):
                M.chay(T, [], lambda _: {"git_co_lap_lui_ve_ghim_khoa", "bien_nhan_sha256_khong_nhan_40_la_oid_day_du"})
            ro = (os.environ.get("GIT_CONFIG_COUNT"), os.environ.get("GIT_CONFIG_KEY_0"))
        dong.append(f"probe_legacy_ro_ri: sau_chay={ro!r}")

        kho_c = tmp / "kho-c"
        T._git_dung_kho("init", "-q", kho_c)
        for p in T._WP1174_PATHS:
            f = kho_c / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("# fx\n", encoding="utf-8", newline="\n")
        probe_gia = {
            "status": "passed",
            "checks": {k: True for k in ("mount", "statfs", "same_mount", "lock_process", "cloexec", "link_noreplace", "replace", "fsync_file", "fsync_dir", "readback", "tripwire")},
            "raw": {
                "facts": {"mount_id": "3", "device": "0:1", "mountpoint": "/fixture", "filesystem": "ext4", "magic": 0xEF53, "st_dev": 1},
                "outcomes": {k: True for k in ("file_fsync_directory_fsync_readback", "link_no_replace_eexist", "replace", "cloexec", "lock_contention_process", "fixed_lock_retained", "mount_identity", "tripwire")},
                "native_seam_used": False,
            },
        }
        (kho_c / T._WP1174_PATHS[1]).write_text(
            f"import os\n_B = {T._GIT_BIEN_CO_LAP!r}\n"
            "for _k in [k for k in os.environ if k == 'GIT_CONFIG_COUNT' or k.startswith(('GIT_CONFIG_KEY_', 'GIT_CONFIG_VALUE_'))]: del os.environ[_k]\n"
            f"os.environ.update(_B)\n_WP1174_NATIVE_FACTS = {probe_gia!r}\n"
            "def chay_suite(product, td, chi_chay=None): return {t: None for t in (chi_chay or ())}\n",
            encoding="utf-8", newline="\n",
        )
        T._git_dung_kho("-C", kho_c, "add", ".")
        T._git_dung_kho("-C", kho_c, "commit", "-q", "-m", "c")
        hc = T._g(kho_c, "rev-parse", "HEAD")
        ev = tmp / "ev.json"
        ev.write_text(json.dumps({"number": T.WP1174_SOURCE_PR, "repository": {"full_name": "ducthangho/tra-luat"},
                                  "pull_request": {"number": T.WP1174_SOURCE_PR, "head": {"sha": hc}}}), encoding="utf-8")
        nen_c = dung_nen()
        nen_c.update(GITHUB_ACTIONS="true", GITHUB_REPOSITORY="ducthangho/tra-luat", GITHUB_EVENT_NAME="pull_request",
                     GITHUB_SHA=hc, GITHUB_RUN_ID="1", GITHUB_RUN_ATTEMPT="1", GITHUB_JOB="gate", GITHUB_EVENT_PATH=str(ev))
        with mock.patch.dict(sys.modules):
            sys.modules.pop("wp1174_native_exact_h", None)
            with mock.patch.dict(os.environ, nen_c, clear=True):
                truoc_c = dict(os.environ)
                with mock.patch.dict(vars(T), ROOT=kho_c, WP1174_REQUIRED={"wp1174_profile_native_linux", "wp1174_windows_claim_rejected"}), \
                        mock.patch.object(platform, "system", return_value="Linux"), contextlib.redirect_stdout(io.StringIO()):
                    ok_c = T._carrier1174({})
                sau_c = dict(os.environ)
            con_c = "wp1174_native_exact_h" in sys.modules
        lech_c = sorted(k for k in set(truoc_c) | set(sau_c) if truoc_c.get(k) != sau_c.get(k))
        dong.append(f"probe_carrier: ok={ok_c} lech={len(lech_c)} con_mod={con_c}")

    cot_b = [
        "probe_dau_cuoi: lech=8 ket1_doc=False ket2_doc=True (ca đọc lại)",
        "probe_khai_bao: lech=8 ket1_doc=False ket2_doc=True (ca khai báo)",
        "probe_legacy_ro_ri: sau_chay=('1', 'commit.gpgsign')",
        "probe_carrier: ok=True lech=8 con_mod=True",
    ]
    cot_t = [
        "probe_dau_cuoi: lech=0 ket1_doc=True ket2_doc=True (ca đọc lại)",
        "probe_khai_bao: lech=0 ket1_doc=True ket2_doc=True (ca khai báo)",
        "probe_legacy_ro_ri: sau_chay=(None, None)",
        "probe_carrier: ok=True lech=0 con_mod=False",
    ]
    la_t = hasattr(T, "Chot2205")
    if la_t:
        gian = {
            "thu_gian_khai_bao": (
                '    _chay_ca_long_2205(c, "dot_bien_test_khai_bao_chay_va_giet_dung_ca")\n',
                '    raise RuntimeError("hong-gian-khai-bao")\n',
                ["cham2205_khai_bao"],
                "RuntimeError: hong-gian-khai-bao",
            ),
            "thu_gian_dau_cuoi": (
                '    _chay_ca_long_2205(c, "cham2181_dau_cuoi")\n',
                '    raise KeyError("hong-gian-dau-cuoi")\n',
                ["cham2205_dau_cuoi"],
                "KeyError: 'hong-gian-dau-cuoi'",
            ),
            "thu_gian_legacy": (
                "    if kho_sp.count(sp_tim) != 1 or sp_thay in kho_sp:\n",
                "    if True:\n",
                ["cham2205_legacy_dot_bien"],
                "mỏ neo đột biến sản phẩm mượn không còn khớp đúng một chỗ",
            ),
            "thu_gian_carrier": (
                "        if not log_trong.is_file():\n",
                "        if True:\n",
                ["cham2205_carrier"],
                "_carrier1174 chưa chạy tới chay_suite bên trong (boom=False)",
            ),
        }
        T.MUTANTS.update({k: v[:3] for k, v in gian.items()})
        T.MUTANTS_NHAM_TEST |= set(gian)
        ra = io.StringIO()
        with contextlib.redirect_stdout(ra):
            rc_gian = M.chay(T, [], lambda _: set(gian))[0]
        dong.extend(d for d in ra.getvalue().splitlines() if "thu_gian_" in d)
        cot_t.extend(
            f"  ĐỎ  đột biến {k}: ca ['{d[0]}'] là TÍN DỤNG GIẢ, không phải giết: {[f'CliSapDo: giàn cham2205: {ly}'[:200]]}"
            for k, (_, _, d, ly) in gian.items()
        )
    else:
        rc_gian = 0

    print(*dong, sep="\n")
    ten_probe = ["probe_dau_cuoi", "probe_khai_bao", "probe_legacy_ro_ri", "probe_carrier",
                 *(["thu_gian_khai_bao", "thu_gian_dau_cuoi", "thu_gian_legacy", "thu_gian_carrier"] if la_t else [])]

    def khop(cot):
        ly_do = {d.replace(k, "") for d, k in zip(cot, ten_probe)}
        return dong == cot and len(ly_do) == len(cot) == len(ten_probe)

    ok_b = cot_yeu_cau == "B" and not la_t and rc_gian == 0 and khop(cot_b)
    ok_t = cot_yeu_cau == "T" and la_t and rc_gian == 1 and khop(cot_t)
    nhan = "lỗi có thật, đúng cột B" if ok_b else "ĐẠT, đúng cột T" if ok_t else "LỆCH"
    print(f"A3: {nhan} · {len(dong)} dòng · rc {rc_gian}")
    return 0 if (ok_b or ok_t) else 1


def cmd_a4(kho_h: pathlib.Path) -> int:
    lenh = [
        *([sys.executable, str(kho_h / "ops/ci_duong_nhanh_test.py"), "--mot-ca", ten] for ten in CA_CI_DUONG_NHANH),
        [sys.executable, str(kho_h / ".claude/dev/idiom_py_test.py")],
        [sys.executable, str(kho_h / ".claude/dev/packet_loop.py"), "doctrine-scan", "--root", str(kho_h)],
    ]
    loi = []
    for cmd in lenh:
        r = subprocess.run([cmd[0], "-X", "utf8", *cmd[1:]], cwd=str(kho_h), capture_output=True, text=True, encoding="utf-8", errors="replace")
        nhan = " ".join(pathlib.Path(x).name if ("/" in x or "\\" in x) else x for x in cmd[1:])
        print(f"  [{r.returncode}] {nhan}")
        if r.returncode != 0:
            print(r.stdout[-500:], r.stderr[-500:])
            loi.append(f"{nhan} rc={r.returncode}")
    if loi:
        print("A4: LỆCH · " + "; ".join(loi))
        return 1
    print(f"A4: ĐẠT · {len(lenh)}/{len(lenh)} phép kiểm")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_ap = sub.add_parser("ap")
    p_ap.add_argument("kho", type=pathlib.Path)
    p_a1 = sub.add_parser("a1")
    p_a1.add_argument("kho", type=pathlib.Path)
    p_a1.add_argument("b_oid")
    p_a1.add_argument("h_oid")
    p_a2 = sub.add_parser("a2")
    p_a2.add_argument("kho_h", type=pathlib.Path)
    p_a3 = sub.add_parser("a3")
    p_a3.add_argument("kho", type=pathlib.Path)
    p_a3.add_argument("--cot", required=True, choices=("B", "T"))
    p_a4 = sub.add_parser("a4")
    p_a4.add_argument("kho_h", type=pathlib.Path)
    a = ap.parse_args()
    if a.cmd == "ap":
        return cmd_ap(a.kho)
    if a.cmd == "a1":
        return cmd_a1(a.kho, a.b_oid, a.h_oid)
    if a.cmd == "a2":
        return cmd_a2(a.kho_h)
    if a.cmd == "a3":
        return cmd_a3(a.kho, a.cot)
    return cmd_a4(a.kho_h)


if __name__ == "__main__":
    sys.exit(main())

"""Nghiệm thu A5 của ops/tool_manager/giao_dich.py (wp2087 r2) trên bản sao tạm ngoài checkout."""
import ast, concurrent.futures, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
THU_MUC = Path(__file__).resolve().parent
MA_GOC, TEST_GOC, PHU_THUOC = THU_MUC / "giao_dich.py", THU_MUC / "test_giao_dich.py", ("ke_hoach.py", "test_giao_dich.py")
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng cho A5."""
_ALL, _KH_CALL, _NEN_K, _NGAT_K = '__all__ = ["KhoThu"]', "        da_kiem = _kh.kiem_ke_hoach(noi_dung, ma_xac_nhan, self._nen, muc, tao_luc, ttl, bay_gio)", '        _doi(type(nen) is str and nen in _NEN, "nen")', '        _doi(ngat is None or type(ngat) is int, "ngat")'
_AP_RET = '        if ngat == buoc_cuoi:\n            raise InterruptedError(f"ngat {ngat}")'
_NGAT_LE = '            if ngat == 2 * i - 1:\n                raise InterruptedError(f"ngat {ngat}")'
_YD, _GHI = '            self._nhat_ky.append(("y_dinh", ma_xac_nhan, d, cu, moi))', '            self._nhat_ky.append(("ghi", ma_xac_nhan, d))'
_BUOC_YD, _BUOC_YD_SOM = f'{_YD}\n{_NGAT_LE}\n            self._ban_do[d] = moi', f'            self._ban_do[d] = moi\n{_YD}\n{_NGAT_LE}'
_BUOC_GHI, _BUOC_GHI_DAO = f'{_BUOC_YD}\n{_GHI}', f'{_GHI}\n{_NGAT_LE}\n            self._ban_do[d] = moi\n{_YD}'
def _goi(dk, than): return f"        if {dk}:\n" + "\n".join(f"            {d}" for d in than) + f"\n{_AP_RET}"
def _loi(dk, than): return f"        try:\n    {_KH_CALL}\n        except ValueError:\n            if {dk}:\n" + "\n".join(f"                {d}" for d in than) + "\n            raise"
def _nap(s): return f"{_ALL}\n{s}"
_C2A_FAILS = "bac_dau_vao_va_c2a khong_dong_ho khong_io khong_moi_truong khong_ro_ri_khi_nap khong_sua_dau_vao_va_anh_xem khong_tien_trinh"
_AP_FAILS = f"ast_va_xuat bien_ngat chuan_hoa_nen co_ban_va_thao_tac phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat rong_va_sai_trang_thai {_C2A_FAILS}"
DOT_BIEN = [  # (mỏ neo duy nhất, chuỗi thay, tập ca FAIL bằng ChotDo; "*" = mọi ca A1–A3)
    (_KH_CALL, "        da_kiem = noi_dung", _C2A_FAILS),
    ('_doi(ma_xac_nhan not in self._da_dung, "ma da dung")', "pass", "phat_lai_ma"),
    ('_doi(self._tt != "dang_lam", "dang_lam")', "pass", "quet_diem_ngat rong_va_sai_trang_thai"),
    ('m["approved_version"]', 'm["latest_released"]', "co_ban_va_thao_tac"),
    ('d if nen == "linux" else _chuan(d)', "d", "chuan_hoa_nen quet_diem_ngat"),
    ('d if nen == "linux" else _chuan(d)', "_chuan(d)", "chuan_hoa_nen"),
    ('_ud.normalize("NFC", _ud.normalize("NFC", s).casefold())', '_ud.normalize("NFC", s).casefold()', "chuan_hoa_nen"),
    (_BUOC_YD, _BUOC_YD_SOM, "phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    (_BUOC_GHI, _BUOC_GHI_DAO, _AP_FAILS),
    ("0 <= ngat <= buoc_cuoi", "0 < ngat <= buoc_cuoi", "bien_ngat phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat rong_va_sai_trang_thai"),
    ("0 <= ngat <= buoc_cuoi", "0 <= ngat < buoc_cuoi", "bien_ngat phat_lai_ma quet_diem_ngat"),
    ("0 <= ngat <= buoc_cuoi", "0 <= ngat <= buoc_cuoi + 1", "bien_ngat"),
    ("0 <= ngat <= buoc_cuoi", "-1 <= ngat <= buoc_cuoi", "bien_ngat"),
    ("type(ngat) is int", "isinstance(ngat, int)", "bien_ngat"),
    ("self._ban_do.pop(d, None)", "pass", "khong_sua_dau_vao_va_anh_xem phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ("self._ban_do.pop(d, None)", "del self._ban_do[d]", "phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ("self._ban_do[d] = cu", "pass", "phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ("for i in range(len(nhat_ky) - 1, moc, -1):", "for i in range(moc + 1, len(nhat_ky)):", "phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ('moc = max(i for i, ev in enumerate(nhat_ky) if ev[0] == "mo")', 'moc = min(i for i, ev in enumerate(nhat_ky) if ev[0] == "mo")', "phat_lai_ma phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ('if self._tt == "da_chot":', "if True:", "phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ('if self._tt == "dang_lam":', 'if self._tt in ("dang_lam", "da_chot"):', "phuc_hoi_va_quay_lui_nhieu_giao_dich quet_diem_ngat"),
    ("dict(self._ban_do)", "self._ban_do", "khong_sua_dau_vao_va_anh_xem"),
    ('_doi(self._tt in ("da_chot", "da_lui"), "trang_thai")', "pass", "quet_diem_ngat rong_va_sai_trang_thai"),
    ("type(nen) is str", "isinstance(nen, str)", "bac_dau_vao_va_c2a"),
    (_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ("try: open('_a4_io')", "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_mt" for d, _ in ds)', ("import os as _os", "try: _os.getenv('PATH')", "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_dh" for d, _ in ds)', ("import time as _tm", "try: _tm.time()", "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_tt" for d, _ in ds)', ("import subprocess as _sp", "try: _sp.Popen(['tl-x'])", "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_sdv" for d, _ in ds)', ("muc.append(muc[0])",)), "khong_sua_dau_vao_va_anh_xem"),
    (_KH_CALL, _loi('type(muc) is list and muc and type(muc[0]) is dict and muc[0].get("key") == "_a4_sdv_e"', ("muc.append(muc[0])",)), "khong_sua_dau_vao_va_anh_xem"),
    (_ALL, _nap("import sys as _sys\n_sys.modules.setdefault('_tl_ro_ri_gd', object())"), "*"),
    (_ALL, _nap("try: open('_tl_gd_nap')\nexcept Exception: pass"), "*"),
    (_ALL, _nap("if False: import time"), "*"),
    (_ALL, _nap("if False: __import__('os')"), "*"),
    (_ALL, _nap("try: print(123)\nexcept Exception: pass"), "*"),
    (_ALL, _nap("try: input()\nexcept Exception: pass"), "*"),
    (_NGAT_K, f"        if ngat == 999: open(123)\n{_NGAT_K}", "*"),
    (_ALL, _nap("import os as _o\ntry: _o.remove(123)\nexcept Exception: pass"), "*"),
    (_ALL, _nap("if False: eval('1')"), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ('try: globals()["__bui" + "ltins__"]["pr" + "int"](123)', "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ('try: globals()["__bui" + "ltins__"]["in" + "put"]()', "except Exception: pass")), "*"),
    (_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ('try: globals()["__bui" + "ltins__"]["__im" + "port__"]("o" + "s")', "except Exception: pass")), "*"),
    (_NGAT_K, f"        if type(ngat) is list: ngat.append(1)\n{_NGAT_K}", "bien_ngat"),
    (_NEN_K, f"        if type(nen) is list: nen.append('x')\n{_NEN_K}", "bac_dau_vao_va_c2a"),
    ("    from . import ke_hoach as _kh", '    raise ImportError("no_rel")', "ast_va_xuat"),
    ("    import ke_hoach as _kh", '    raise ImportError("no_abs")', "*"),
    *((_ALL, _nap(s), "*") for s in ("try: _js.codecs.sys.__stdout__.write(str(123))\nexcept Exception: pass", "try: _js.codecs.sys.__stderr__.write(str(123))\nexcept Exception: pass", "try: _js.codecs.sys.__stdin__.read(1)\nexcept Exception: pass", "from json import codecs as _c", "if False: _js.dumps(1)", "if False: locals()", "if False: vars(_js)", "if False:\n    _x = _js", "if False: {'f': len}['f']([])", "if False:\n    match _js:\n        case _: pass")),
    *((_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ('_g = globals()["__bui" + "ltins__"]["get" + "attr"]', f'try: _g(_g(_g(_g(_js, "cod" + "ecs"), "sy" + "s"), "{k1}" + "{k2}"), "{o1}" + "{o2}")({arg})', "except Exception: pass")), "*") for k1, k2, o1, o2, arg in (("__std", "out__", "wr", "ite", '"123"'), ("__std", "err__", "wr", "ite", '"123"'), ("__std", "in__", "re", "ad", "1"))),
    *((_AP_RET, _goi('any(d == "d/_a4_io" for d, _ in ds)', ('_g = globals()["__bui" + "ltins__"]["get" + "attr"]', f'try: _g(_g(_g(_g(_js, "cod" + "ecs"), "sy" + "s"), "mod" + "ules")["{m1}" + "{m2}"], "{f1}" + "{f2}")({arg})', "except Exception: pass")), "*") for m1, m2, f1, f2, arg in (("_i", "o", "op", "en", '"_a4_io"'), ("o", "s", "read", "link", '"_a4_io"'), ("o", "s", "fs", "tat", "1"), ("o", "s", "isa", "tty", "1"), ("ti", "me", "perf_count", "er_ns", ""))),
]
def _tat_ca_ca(b): return [f.name[5:] for n in ast.parse(b, str(TEST_GOC)).body if isinstance(n, ast.ClassDef) and n.name in ("A1", "A2", "A3") for f in n.body if isinstance(f, ast.FunctionDef) and f.name.startswith("test_")]
class A5(unittest.TestCase):
    failureException = ChotDo
    def setUp(self):
        self.tam = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="tl_wp2087_"))).resolve(); self.assertFalse(self.tam.is_relative_to(THU_MUC))
        if len(THU_MUC.parents) > 1 and (THU_MUC.parents[1] / ".git").exists(): self.assertFalse(self.tam.is_relative_to(THU_MUC.parents[1]))
        self.ma, self.phu = MA_GOC.read_text(encoding="utf-8"), {t: (THU_MUC / t).read_bytes() for t in PHU_THUOC}
        self.env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "FORCE_COLOR")} | {"NO_COLOR": "1", "PYTHON_COLORS": "0", "PYTHONIOENCODING": "utf-8"}
    def _chay(self, nhan, cu="", moi=""):
        goc = self.tam / str(nhan); goc.mkdir()
        for t, nd in self.phu.items(): (goc / t).write_bytes(nd)
        (goc / "giao_dich.py").write_bytes((self.ma.replace(cu, moi, 1) if cu else self.ma).encode("utf-8"))
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_giao_dich.A1", "test_giao_dich.A2", "test_giao_dich.A3"], cwd=goc, env=self.env, capture_output=True, timeout=120)
        ra = kq.stderr.decode("utf-8", "replace").replace("\r\n", "\n")
        m_ran, fails = re.search(r"^Ran (\d+) tests? in ", ra, re.M), re.findall(r"^FAIL: test_(\w+)", ra, re.M)
        chot, xau = len(re.findall(r"^(?:[\w.]+\.)?ChotDo(?::|\s*$)", ra, re.M)), re.findall(r"^ERROR: .*|skipped=\d+|errors=\d+|expected failures=\d+|unexpected successes=\d+", ra, re.M)
        m_ok, m_fl = re.search(r"^OK$", ra, re.M), re.search(r"^FAILED \(failures=(\d+)\)$", ra, re.M)
        return (kq.returncode, int(m_ran.group(1)) if m_ran else 0, set(fails), len(fails), chot, xau, bool(m_ok), int(m_fl.group(1)) if m_fl else 0)
    def test_dot_bien(self):
        for cu, _moi, _dich in DOT_BIEN: self.assertEqual(self.ma.count(cu), 1, cu)
        ca_ds = _tat_ca_ca(self.phu["test_giao_dich.py"]); tat_ca = set(ca_ds); self.assertEqual(len(tat_ca), len(ca_ds))
        nen = self._chay("nen"); self.assertGreaterEqual(nen[1], 16); self.assertEqual(nen[1], len(tat_ca)); self.assertEqual(nen, (0, nen[1], set(), 0, 0, [], True, 0))
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be: kq = list(be.map(lambda i: self._chay(f"m{i}", *DOT_BIEN[i][:2]), range(len(DOT_BIEN))))
        for i, ((cu, _moi, dich), k) in enumerate(zip(DOT_BIEN, kq)):
            mong = tat_ca if dich == "*" else set(dich.split()); self.assertTrue(mong <= tat_ca, dich)
            with self.subTest(i=i, cu=cu, dich=dich): self.assertEqual(k, (1, nen[1], mong, len(mong), len(mong), [], False, len(mong)))

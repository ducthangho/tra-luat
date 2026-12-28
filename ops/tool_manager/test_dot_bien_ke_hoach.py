"""Nghiệm thu A5 của ops/tool_manager/ke_hoach.py (wp2075 r2) trên bản sao tạm ngoài checkout."""
import ast, concurrent.futures, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
THU_MUC = Path(__file__).resolve().parent
MA_GOC, TEST_GOC = THU_MUC / "ke_hoach.py", THU_MUC / "test_ke_hoach.py"
PHU_THUOC = ("kiem_ke.py", "test_kiem_ke.py", "test_ke_hoach.py")
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng cho A5."""
_LAP_RET, _KIEM_RET = "    return (noi_dung, ma)", "    return noi_dung"
_KM, _ALL = "    sach = _kiem_muc(nen, muc)", '__all__ = ["lap_ke_hoach", "kiem_ke_hoach"]'
_KL, _KN = "    du_kien, ma_du_kien = lap_ke_hoach(nen, muc, tao_luc, ttl)", '    _doi(type(noi_dung) is bytes, "noi_dung")'
def _goi(neo, dk, than): return f"    if {dk}:\n" + "\n".join(f"        {d}" for d in than) + f"\n{neo}"
def _loi(neo, dk, than): return f"    try:\n    {neo}\n    except ValueError:\n        if {dk}:\n" + "\n".join(f"            {d}" for d in than) + "\n        raise"
def _nap(s): return f"{_ALL}\n{s}"
def _bo_kiem(dk=None):
    th = '        du_kien = _chuan_byte({"schema": _SCHEMA, "nen": nen, "muc": muc, "tao_luc": tao_luc, "het_han": tao_luc + ttl})\n        ma_du_kien = _hl.sha256(du_kien).hexdigest()'
    return f"    if {dk}:\n{th}\n    else:\n    {_KL}" if dk else f"    try:\n{th}\n    except (TypeError, ValueError, UnicodeEncodeError):\n    {_KL}"
_F1_FAILS = ("actionlint cau_truc_va_mien f1_chuan_hoa f2_trang_thai khong_dong_ho khong_io khong_moi_truong "
             "khong_ro_ri_khi_nap khong_sua_dau_vao khong_tien_trinh nguon_cu troi_xac_nhan trung_key_va_dich ttl_va_tran verified")
DOT_BIEN = [  # (mỏ neo duy nhất, chuỗi thay, tập ca FAIL bằng ChotDo; "*" = mọi ca A1–A3)
    ('_doi(ma_xac_nhan == ma_du_kien, "ma lech")', "pass", "kiem_ma"),
    ('_doi(noi_dung == du_kien, "noi_dung lech")', "pass", "so_bytes"),
    ('_doi(tao_luc <= bay_gio, "truoc tao_luc")', "pass", "bien_thoi_gian"),
    ("tao_luc <= bay_gio", "tao_luc < bay_gio", "bien_thoi_gian"),
    ("bay_gio < tao_luc + ttl", "bay_gio <= tao_luc + ttl", "bien_thoi_gian"),
    ("bay_gio < tao_luc + ttl", "bay_gio < tao_luc + ttl - 1", "bien_thoi_gian"),
    ('_doi(ttl <= _MAX_TTL, "ttl_max")', "pass", "ttl_va_tran"),
    ('_doi(het_han <= _MAX_INT64, "tran het_han")', "pass", "ttl_va_tran"),
    ('if kc == "actionlint": _doi(av == _ACTIONLINT, "actionlint")', "pass", "actionlint"),
    ('_doi(av == _ACTIONLINT, "actionlint")', '_doi(lr == _ACTIONLINT, "actionlint")', "actionlint co_ban tich_hop_c1 vector_chuan"),
    ('"approved_version": av,', '"approved_version": lr,', "co_ban f2_trang_thai troi_xac_nhan vector_chuan"),
    ('_doi(ws is False, "watch_stale")', '_doi(type(ws) is bool, "watch_stale")', "nguon_cu"),
    ('_doi(ver is True, "verified")', '_doi(type(ver) is bool, "verified")', "verified"),
    (', "goi_sha256": goi', "", "co_ban troi_xac_nhan vector_chuan"),
    ('"kiem_ke_sha256": kk, ', "", "co_ban tich_hop_c1 troi_xac_nhan vector_chuan"),
    ('"nguon_sha256": ng, ', "", "co_ban troi_xac_nhan vector_chuan"),
    ('"muc": sach,', '"muc": sorted(sach, key=lambda x: x["key"]),', "thu_tu_muc troi_xac_nhan"),
    ('_doi(kc not in khoa_co, "trung key")', "pass", "f1_chuan_hoa trung_key_va_dich"),
    ('_doi(dc not in dich_co, "trung dich")', "pass", "f1_chuan_hoa trung_key_va_dich"),
    ('d if nen == "linux" else _chuan(d)', "d", "f1_chuan_hoa trung_key_va_dich"),
    ('d if nen == "linux" else _chuan(d)', "_chuan(d)", "f1_chuan_hoa trung_key_va_dich"),
    ('_ud.normalize("NFC", _ud.normalize("NFC", s).casefold())', '_ud.normalize("NFC", s).casefold()', "f1_chuan_hoa"),
    ('_doi(st == ("ok" if av == lr else "update_available"), "tuong quan status")', "pass", "f2_trang_thai"),
    (" and all(type(k) is str for k in m)", "", "cau_truc_va_mien troi_xac_nhan"),
    ("ver is True", "ver == True", "cau_truc_va_mien"),
    ("ws is False", "ws == False", "cau_truc_va_mien"),
    ("ord(c) < 32", "0 < ord(c) < 32", "cau_truc_va_mien"),
    (_LAP_RET, _goi(_LAP_RET, 'any(m["key"] == "_a4_mt" for m in sach)', ("import os as _os", "try: _os.getenv('PATH')", "except Exception: pass")), "ast_va_xuat khong_moi_truong"),
    (_KIEM_RET, _goi(_KIEM_RET, 'any(m["key"] == "_a4_dh" for m in muc)', ("import time as _tm", "try: _tm.time()", "except Exception: pass")), "ast_va_xuat khong_dong_ho"),
    (_LAP_RET, _goi(_LAP_RET, 'any(m["key"] == "_a4_io" for m in sach)', ("try: open('_a4_io')", "except Exception: pass")), "khong_io"),
    (_LAP_RET, _goi(_LAP_RET, 'any(m["key"] == "_a4_tt" for m in sach)', ("import subprocess as _sp", "try: _sp.Popen(['tl-x'])", "except Exception: pass")), "ast_va_xuat khong_tien_trinh"),
    (_LAP_RET, _goi(_LAP_RET, 'sach[0]["key"] == "_a4_sdv"', ("muc.append(muc[0])",)), "khong_sua_dau_vao"),
    (_KM, _loi(_KM, 'type(muc) is list and muc and type(muc[0]) is dict and muc[0].get("key") == "_a4_sdv_e"', ("muc.append(muc[0])",)), "khong_sua_dau_vao"),
    (_ALL, _nap("import sys as _sys\n_sys.modules.setdefault('_tl_ro_ri_kh', object())"), "*"),
    (_ALL, _nap("import sys as _sys\nif '_tl_kh_p' not in _sys.path: _sys.path.append('_tl_kh_p')"), "*"),
    (_ALL, _nap("try: open('_tl_kh_nap')\nexcept Exception: pass"), "*"),
    (_ALL, _nap("if False: import time"), "ast_va_xuat"),
    (_ALL, _nap("if False:\n    from datetime import datetime"), "ast_va_xuat"),
    (_ALL, _nap("if False: __import__('os')"), "ast_va_xuat"),
    (_KL, _bo_kiem(), _F1_FAILS),
    (_KL, _bo_kiem("type(tao_luc) is int and type(ttl) is int and tao_luc + ttl > _MAX_INT64"), "ttl_va_tran"),
    (_KM, _loi(_KM, 'type(muc) is list and muc and type(muc[0]) is dict and type(muc[0].get("verified")) is int and muc[0]["verified"] == 1', ('muc[0]["verified"] = True',)), "cau_truc_va_mien troi_xac_nhan"),
    (_LAP_RET, _goi(_LAP_RET, 'sach[0]["key"] == "_a4_sdv"', ('muc[0]["verified"] = 1',)), "khong_sua_dau_vao"),
    (_LAP_RET, _goi(_LAP_RET, 'sach[0]["key"] == "_a4_sdv"', ('muc[0]["key"] = muc[0].pop("key")',)), "khong_sua_dau_vao"),
    (_KM, _loi(_KM, 'type(muc) is list and muc and type(muc[0]) is dict and muc[0].get("key") == "_a4_sdv_e"', ('muc[0]["key"] = muc[0].pop("key")',)), "khong_sua_dau_vao"),
    (_KN, _goi(_KN, 'type(noi_dung) is memoryview and type(muc) is list and muc and type(muc[0]) is dict', ('muc[0]["key"] = muc[0].pop("key")',)), "cau_truc_va_mien"),
    (_KN, _goi(_KN, 'type(noi_dung) is memoryview and not noi_dung.readonly', ('noi_dung[0] ^= 1',)), "cau_truc_va_mien"),
]
def _tat_ca_ca(b):
    return [f.name[5:] for n in ast.parse(b, str(TEST_GOC)).body if isinstance(n, ast.ClassDef) and n.name in ("A1", "A2", "A3") for f in n.body if isinstance(f, ast.FunctionDef) and f.name.startswith("test_")]

class A5(unittest.TestCase):
    failureException = ChotDo
    def setUp(self):
        self.tam = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="tl_wp2075_"))).resolve()
        self.assertFalse(self.tam.is_relative_to(THU_MUC))
        if len(THU_MUC.parents) > 1 and (THU_MUC.parents[1] / ".git").exists(): self.assertFalse(self.tam.is_relative_to(THU_MUC.parents[1]))
        self.ma, self.phu = MA_GOC.read_text(encoding="utf-8"), {t: (THU_MUC / t).read_bytes() for t in PHU_THUOC}
        self.env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "FORCE_COLOR")} | {"NO_COLOR": "1", "PYTHON_COLORS": "0", "PYTHONIOENCODING": "utf-8"}
    def _chay(self, nhan, cu="", moi=""):
        goc = self.tam / str(nhan); goc.mkdir()
        for t, nd in self.phu.items(): (goc / t).write_bytes(nd)
        (goc / "ke_hoach.py").write_bytes((self.ma.replace(cu, moi, 1) if cu else self.ma).encode("utf-8"))
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_ke_hoach.A1", "test_ke_hoach.A2", "test_ke_hoach.A3"],
                            cwd=goc, env=self.env, capture_output=True, timeout=120)
        ra = kq.stderr.decode("utf-8", "replace").replace("\r\n", "\n")
        m_ran, fails = re.search(r"^Ran (\d+) tests? in ", ra, re.M), re.findall(r"^FAIL: test_(\w+)", ra, re.M)
        chot = len(re.findall(r"^(?:[\w.]+\.)?ChotDo(?::|\s*$)", ra, re.M))
        xau = re.findall(r"^ERROR: .*|skipped=\d+|errors=\d+|expected failures=\d+|unexpected successes=\d+", ra, re.M)
        m_ok, m_fl = re.search(r"^OK$", ra, re.M), re.search(r"^FAILED \(failures=(\d+)\)$", ra, re.M)
        return (kq.returncode, int(m_ran.group(1)) if m_ran else 0, set(fails), len(fails), chot, xau, bool(m_ok), int(m_fl.group(1)) if m_fl else 0)
    def test_dot_bien(self):
        for cu, _moi, _dich in DOT_BIEN: self.assertEqual(self.ma.count(cu), 1, cu)
        ca_ds = _tat_ca_ca(self.phu["test_ke_hoach.py"]); tat_ca = set(ca_ds); self.assertEqual(len(tat_ca), len(ca_ds))
        nen = self._chay("nen"); self.assertGreaterEqual(nen[1], 24); self.assertEqual(nen[1], len(tat_ca))
        self.assertEqual(nen, (0, nen[1], set(), 0, 0, [], True, 0))
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
            kq = list(be.map(lambda i: self._chay(f"m{i}", *DOT_BIEN[i][:2]), range(len(DOT_BIEN))))
        for i, ((cu, _moi, dich), k) in enumerate(zip(DOT_BIEN, kq)):
            mong = tat_ca if dich == "*" else set(dich.split()); self.assertTrue(mong <= tat_ca, dich)
            with self.subTest(i=i, cu=cu, dich=dich): self.assertEqual(k, (1, nen[1], mong, len(mong), len(mong), [], False, len(mong)))

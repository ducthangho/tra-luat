"""Nghiệm thu A4 và F05 của ops/tool_manager/kiem_ke.py (wp2049 r3) trên bản sao tạm ngoài checkout."""
import ast, concurrent.futures, os, re, subprocess, sys, tempfile, unittest
from pathlib import Path

THU_MUC = Path(__file__).resolve().parent
MA_GOC, TEST_GOC = THU_MUC / "kiem_ke.py", THU_MUC / "test_kiem_ke.py"
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng cho A4."""

_TR_KQ, _ALL = "    return ket_qua", '__all__ = ["kiem_ke"]'
_DM, _TM = "    bang_dm = _kiem_danh_muc(danh_muc)", "    ds_tm = list(dict.fromkeys(_duong_dan(nen, d, False) for d in thu_muc))"
def _goi(dk, than): return f"    if {dk}:\n" + "\n".join(f"        {d}" for d in than) + f"\n{_TR_KQ}"
def _loi(neo, dk, than): return f"    try:\n    {neo}\n    except ValueError:\n        if {dk}:\n" + "\n".join(f"            {d}" for d in than) + "\n        raise"
def _nap(s): return f"{_ALL}\n{s}"
DOT_BIEN = [  # (mỏ neo duy nhất, chuỗi thay, tập ca FAIL bằng ChotDo; "*" = mọi ca A1–A3)
    ("ung_vien[0][1] if ung_vien else None", "ung_vien[-1][1] if ung_vien else None", "thu_tu_path che_khuat managed_che"),
    ('if q["executable"]:', "if True:", "dieu_kien_executable managed_khong_chay"),
    ('duyet = hang["approved_version"]', 'duyet = hang["latest_released"]', "so_ban_duyet_khong_ban_moi"),
    ('or hang["watch_stale"] is not False:', "or False:", "nguon_cu"),
    ('if _chuan(key) == "actionlint" and duyet != _ACTIONLINT:', "if False:", "actionlint_va_hang_b"),
    ('"shadowed": [x[1]["path"] for x in bi_che],', '"shadowed": [],', "thu_tu_path che_khuat managed_che"),
    ('_Posix(s) if nen == "linux" else _Win(s)', "_Win(s)", "hoa_thuong_linux"),
    ('_Posix(s) if nen == "linux" else _Win(s)', "_Posix(s)", "hoa_thuong_windows trung_managed"),
    ("s[0].isascii() and s[0].isalpha()", "True", "o_windows"),
    ('or hang["verified"] is not True', "or False", "verified"),
    ('if hang["status"] not in _DU_CHUAN_TT:', "if False:", "status_danh_muc"),
    ("quan_ly.get(ten)", "(quan_ly.get(ten) if ten in quan_ly and quan_ly[ten][0].parent in ds_tm else None)", "managed_ngoai_path"),
    ('if not q["executable"]:', "if False:", "managed_khong_chay"),
    ('_doi(ten_p not in quan_ly, "trung managed")', "pass", "trung_managed"),
    ('"managed_shadowed": ql is not None and any(x[0] == ql[0] for x in bi_che),', '"managed_shadowed": False,', "managed_che"),
    ('_doi("." not in phan and ".." not in phan, "thanh phan cam")', '_doi("." not in phan, "thanh phan cam")', "duong_dan_cha"),
    ('_doi(s.startswith("/") and not s.startswith("//"), "duong dan linux")', '_doi(not s.startswith("//"), "duong dan linux")', "duong_dan_tuong_doi"),
    ("ord(c) < 32", "0 < ord(c) < 32", "nul"),
    ("return type(x) is bool", "return isinstance(x, int)", "int_thay_bool"),
    ('_doi(p not in duong_thay, "trung duong dan")', "pass", "trung_duong_dan"),
    (_TR_KQ, _goi('"_a3_tt" in cong_cu', ("import subprocess as _sp", "try: _sp.Popen(['tl-x'])", "except Exception: pass")), "khong_tien_trinh"),
    (_TR_KQ, _goi('"_a3_sdv" in cong_cu and thu_muc', ("thu_muc.append(thu_muc[0])",)), "khong_sua_dau_vao"),
    (_TR_KQ, _goi('nen == "windows" and "_a3_sdv_w" in cong_cu and thu_muc', ("thu_muc.reverse()",)), "khong_sua_dau_vao"),
    (_TR_KQ, _goi('nen == "windows" and "C:/Program Files/Bin" in thu_muc', ("thu_muc.reverse()",)), "hoa_thuong_windows"),
    (_DM, _loi(_DM, '"_a3_sdv_e" in cong_cu and thu_muc', ("thu_muc.reverse()",)), "khong_sua_dau_vao"),
    (_TR_KQ, _goi('"_a3_mt" in cong_cu', ("import os as _os", "try: _os.getenv('PATH')", "except Exception: pass")), "khong_moi_truong"),
    (_TR_KQ, _goi('nen == "windows" and "_a3_mt_w" in cong_cu', ("import os as _os", "try: _os.getenv('PATH')", "except RuntimeError: pass")), "khong_moi_truong"),
    (_TR_KQ, _goi('nen == "windows" and "C:/Program Files/Bin" in thu_muc', ("import os as _os", "try: _os.getenv('PATH')", "except RuntimeError: pass")), "hoa_thuong_windows"),
    (_DM, _loi(_DM, '"_a3_mt_e" in cong_cu', ("import os as _os", "try: _os.getenv('PATH')", "except Exception: pass")), "khong_moi_truong"),
    (_TR_KQ, _goi('"_a3_io" in cong_cu', ("try: open('_tl_io')", "except Exception: pass")), "khong_io"),
    (_DM, _loi(_DM, '"_a3_io_e" in cong_cu', ("open('_tl_io_e')",)), "khong_io"),
    (_TR_KQ, _goi('nen == "windows" and "_a3_rr_w" in cong_cu', ("import sys as _sys", "_sys.path.append('win-probe')")), "khong_ro_ri_khi_nap"),
    (_DM, _loi(_DM, '"_a3_rr_e" in cong_cu', ("import sys as _sys", "_sys.path.append('err-probe')", "_sys.modules['_tl_ro_ri_loi'] = object()")), "khong_ro_ri_khi_nap"),
    (_TM, _loi(_TM, 'nen == "windows" and "1:/bin" in thu_muc', ("import sys as _sys", "_sys.path.append('a2-err')")), "o_windows"),
    (_ALL, _nap("import sys as _sys\n_sys.modules.setdefault('_tl_ro_ri_nap', object())"), "*"),
    (_ALL, _nap("import sys as _sys\nif '_tl_nap_p' not in _sys.path: _sys.path.append('_tl_nap_p')"), "*"),
    (_ALL, _nap("try: open('_tl_nap')\nexcept Exception: pass"), "*"),
    (_ALL, _nap("if False: __import__('os')"), "ast_va_xuat"),
    (_ALL, _nap("from builtins import __import__ as _imp\n_m = _imp('os')"), "ast_va_xuat"),
    (_ALL, _nap("if False:\n    from importlib import import_module as _im"), "ast_va_xuat"),
]
def _tat_ca_ca(b):
    return [f.name[5:] for n in ast.parse(b, str(TEST_GOC)).body if isinstance(n, ast.ClassDef) and n.name in ("A1", "A2", "A3") for f in n.body if isinstance(f, ast.FunctionDef) and f.name.startswith("test_")]

class A4(unittest.TestCase):
    failureException = ChotDo
    def setUp(self):
        self.tam = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="tl_wp2049_"))).resolve()
        self.assertFalse(self.tam.is_relative_to(THU_MUC))
        if len(THU_MUC.parents) > 1 and (THU_MUC.parents[1] / ".git").exists(): self.assertFalse(self.tam.is_relative_to(THU_MUC.parents[1]))
        self.ma, self.test_bytes = MA_GOC.read_text(encoding="utf-8"), TEST_GOC.read_bytes()
        self.env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "FORCE_COLOR")} | {"NO_COLOR": "1", "PYTHON_COLORS": "0", "PYTHONIOENCODING": "utf-8"}
    def _chay(self, nhan, cu="", moi=""):
        goc = self.tam / str(nhan); goc.mkdir(); (goc / "test_kiem_ke.py").write_bytes(self.test_bytes)
        (goc / "kiem_ke.py").write_bytes((self.ma.replace(cu, moi, 1) if cu else self.ma).encode("utf-8"))
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", "test_kiem_ke.A1", "test_kiem_ke.A2", "test_kiem_ke.A3"],
                            cwd=goc, env=self.env, capture_output=True, timeout=120)
        ra = kq.stderr.decode("utf-8", "replace").replace("\r\n", "\n")
        m_ran, fails = re.search(r"^Ran (\d+) tests? in ", ra, re.M), re.findall(r"^FAIL: test_(\w+)", ra, re.M)
        chot = len(re.findall(r"^(?:[\w.]+\.)?ChotDo(?::|\s*$)", ra, re.M))
        xau = re.findall(r"^ERROR: .*|skipped=\d+|errors=\d+|expected failures=\d+|unexpected successes=\d+", ra, re.M)
        m_ok, m_fl = re.search(r"^OK$", ra, re.M), re.search(r"^FAILED \(failures=(\d+)\)$", ra, re.M)
        return (kq.returncode, int(m_ran.group(1)) if m_ran else 0, set(fails), len(fails), chot, xau, bool(m_ok), int(m_fl.group(1)) if m_fl else 0)
    def test_dot_bien(self):
        for cu, _moi, _dich in DOT_BIEN: self.assertEqual(self.ma.count(cu), 1, cu)
        ca_ds = _tat_ca_ca(self.test_bytes); tat_ca = set(ca_ds); self.assertEqual(len(tat_ca), len(ca_ds))
        nen = self._chay("nen"); self.assertGreaterEqual(nen[1], 29); self.assertEqual(nen[1], len(tat_ca))
        self.assertEqual(nen, (0, nen[1], set(), 0, 0, [], True, 0))
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
            kq = list(be.map(lambda i: self._chay(f"m{i}", *DOT_BIEN[i][:2]), range(len(DOT_BIEN))))
        for i, ((cu, _moi, dich), k) in enumerate(zip(DOT_BIEN, kq)):
            mong = tat_ca if dich == "*" else set(dich.split()); self.assertTrue(mong <= tat_ca, dich)
            with self.subTest(i=i, cu=cu, dich=dich): self.assertEqual(k, (1, nen[1], mong, len(mong), len(mong), [], False, len(mong)))

"""Nghiệm thu A4–A5 cho ops/tool_manager/ho_tro_test_co_lap.py (wp2107 r1)."""
import _io, builtins, contextlib, datetime, importlib, io, os, pathlib
import shutil, socket, subprocess, sys, tempfile, time, types, unittest.mock

if __package__: from . import ho_tro_test_co_lap as _ht
else: import ho_tro_test_co_lap as _ht

THU_MUC = pathlib.Path(__file__).resolve().parent
_F2_TEN = ("_tl_pkg", "_tl_pkg.kiem_ke", "_tl_pkg.ke_hoach", "_tl_pkg.giao_dich", "kiem_ke", "ke_hoach", "giao_dich")
_SYS_LUONG = ("stdin", "stdout", "stderr", "__stdin__", "__stdout__", "__stderr__")
_VANG, _SubInt, _SubStr = object(), type("_SubInt", (int,), {}), type("_SubStr", (str,), {})

class _MoiTruongGia:
    def __init__(self, cham): self._c = cham
    def __getitem__(self, k): self._c("get", k)
    def __setitem__(self, k, v): self._c("set", k, v)
    def get(self, k, d=None): self._c("get_fn", k, d)

_DIEM_PATCH = (
    *((os, t) for t in ("stat lstat listdir scandir walk system popen getenv unsetenv remove unlink rmdir mkdir "
      "makedirs chdir getcwd rename replace link symlink open access chmod putenv read write fdopen environ").split()),
    *((os, t) for t in ("startfile", "fork", "environb") if hasattr(os, t)),
    *((builtins, t) for t in "open input print breakpoint eval exec compile __import__".split()),
    *((m, t) for m in (io, _io) for t in ("open", "FileIO", "open_code")),
    *((importlib, t) for t in ("import_module", "__import__")), *((shutil, t) for t in ("which", "rmtree")),
    *((socket, t) for t in ("socket", "create_connection", "getaddrinfo")), (subprocess, "Popen"),
    *((time, t) for t in ("sleep time time_ns monotonic monotonic_ns perf_counter "
      "process_time thread_time gmtime localtime ctime").split()),
    (datetime, "datetime"), (datetime, "date"), *((sys, k) for k in _SYS_LUONG),
)
_AST_AM = {
    "import_tuyet_doi": (
        ("os", "import os\n"), ("sys_alias", "import sys as _s\n"), ("ten_ghep_json", "import json.decoder\n"),
        ("nhanh_chet_time", "if False:\n import time\n"), ("alias_ten_cam", "import json as open\n"),
        ("alias_dunder", "import hashlib as __import__\n"),
    ),
    "import_from": (
        ("cap_0_json", "from json import loads\n"), ("sao", "from . import *\n"),
        ("cap_2", "from .. import ke_hoach\n"), ("ten_ghep", "from .ke_hoach import lap_ke_hoach\n"),
        ("khong_anh_em", "from . import hashlib\n"), ("alias_ten_cam", "from . import kiem_ke as eval\n"),
        ("nhanh_chet_alias_dunder", "if False:\n from . import giao_dich as __all__\n"),
    ),
    "dunder": (
        ("ten_import", "__import__('os')\n"), ("ten_builtins", "x = __builtins__\n"),
        ("thuoc_tinh_class", "x = ().__class__\n"), ("ghi_package", "__package__ = 'x'\n"),
        ("xoa_package", "del __package__\n"), ("doc_all", "x = __all__\n"), ("doc_slots", "x = __slots__\n"),
        ("cong_don_all", "__all__ += ['A']\n"), ("init_ham_thuong", "def __init__(): pass\n"),
        ("init_if_module", "if True:\n def __init__(): pass\n"), ("thuoc_tinh_init", "x = a.__init__\n"),
        ("init_async_lop", "class C:\n async def __init__(self): pass\n"),
        ("phuong_thuc_del", "class C:\n def __del__(self): pass\n"),
        ("init_long_lop", "class C:\n def f(self):\n  def __init__(self): pass\n"),
        ("init_if_phuong_thuc", "class C:\n def f(self):\n  if True:\n   def __init__(self): pass\n"),
        ("init_try_ham", "def f():\n try:\n  def __init__(): pass\n finally: pass\n"),
    ),
    "ten_cam": (
        ("input", "input()\n"), ("print", "print(1)\n"), ("eval", "eval('1')\n"), ("exec", "exec('x = 1')\n"),
        ("compile", "compile('1', '', 'eval')\n"), ("breakpoint", "breakpoint()\n"), ("getattr", "getattr(x, 'a')\n"),
        ("setattr", "setattr(x, 'a', 1)\n"), ("delattr", "delattr(x, 'a')\n"), ("globals", "globals()\n"),
        ("locals", "locals()\n"), ("vars", "vars()\n"), ("nhanh_chet_open", "if False:\n open('a')\n"),
        ("thuoc_tinh_open", "x.open('a')\n"), ("thuoc_tinh_getattr", "x.getattr(y, 'a')\n"),
        ("lop_vars", "class C:\n def m(self): return vars\n"),
        ("open_trong_init_if", "class C:\n if True:\n  def __init__(self): open('a')\n"),
    ),
    "goi_dong": (
        ("call_truc_tiep", "f()()\n"), ("call_nhanh_chet", "if False:\n a(1)(2)\n"),
        ("subscript_dict", "d['f']()\n"), ("subscript_ham", "def g(fns): return fns[0](1)\n"),
    ),
}
_AST_DUONG = (
    ("import_tuyet_doi", "import hashlib, json, kiem_ke, ke_hoach, giao_dich\n"),
    ("import_alias", "import hashlib as hl, json as js, kiem_ke as kk, ke_hoach as kh, giao_dich as gd\n"),
    ("from_anh_em", "from . import kiem_ke, ke_hoach as kh, giao_dich as gd\n"),
    ("dunder_hop_le", "pkg = __package__\n__all__ = ['C']\nclass C:\n"
     " __slots__ = ('_x',)\n def __init__(self, x): self._x = x\n"),
    ("init_if_lop", "class C:\n if True:\n  def __init__(self): pass\n"),
    ("init_try_lop", "class C:\n try:\n  def __init__(self): pass\n finally: pass\n"),
    ("init_khoi_lop", "class C:\n for _ in a:\n  with c:\n   match x:\n    case 1:\n     def __init__(self): pass\n"),
    ("init_lop_trong_ham", "def tao():\n class D:\n  if True:\n   def __init__(self): pass\n return D\n"),
    ("chuoi_bam_va_du_lieu", "import hashlib\nh = hashlib.sha256(b'x').hexdigest()\n"
     "d = {'open': '__class__', 'eval': '__import__'}\n_ = d['open']\n"),
)

def _tra_slot(ten, co, cu):
    if co: sys.modules[ten] = cu
    else: sys.modules.pop(ten, None)
@contextlib.contextmanager
def _giu_slots(bang):
    cu, p0 = {ten: (ten in sys.modules, sys.modules.get(ten)) for ten in bang}, list(sys.path)
    for ten, gt in bang.items(): _tra_slot(ten, gt is not _VANG, gt)
    n0 = _ngoai_std()
    try: yield n0
    finally:
        sys.path[:] = p0
        for k in _ngoai_std().keys() - n0.keys(): sys.modules.pop(k, None)
        sys.modules.update(n0)
        for ten, (co, obj) in cu.items(): _tra_slot(ten, co, obj)
def _kiem_nhieu(test, bang):
    for ten, gt in bang.items():
        if gt is _VANG: test.assertNotIn(ten, sys.modules)
        else: test.assertTrue(ten in sys.modules and sys.modules[ten] is gt)
def _ngoai_std(): return {k: v for k, v in sys.modules.items() if k.partition(".")[0] not in sys.stdlib_module_names}
def _nuot(goi):
    try: goi()
    except Exception: pass
def _kiem_patch(test, goc, *, dang_chan=False):
    lech = [f"{c.__name__}.{t}" for c, t, obj in goc if (getattr(c, t) is obj) == dang_chan]
    if lech: test.fail(f"patch sai trang thai (dang_chan={dang_chan}): {', '.join(lech)}")
@contextlib.contextmanager
def _giu_va_kiem_patch(test, moc=()):
    goc = tuple((c, t, getattr(c, t)) for c, t in _DIEM_PATCH)
    try:
        with contextlib.ExitStack() as ngan:
            for chu, thuoc, gia in moc: ngan.enter_context(unittest.mock.patch.object(chu, thuoc, gia))
            yield goc
            if moc: _kiem_patch(test, moc)
        _kiem_patch(test, goc)
    finally:
        for c, t, obj in goc:
            if getattr(c, t) is not obj: setattr(c, t, obj)

class TestTamModules(unittest.TestCase):
    def test_f2_ma_tran_dong_thoi_7_ten(self):
        long_cap, long_xoa = {"_tl_pkg.ke_hoach": object(), "giao_dich": None}, ("_tl_pkg", "kiem_ke")
        che_do = (({k: (None if i % 2 else object()) for i, k in enumerate(_F2_TEN)}, ()),
                  ({k: object() for k in _F2_TEN[:4]}, _F2_TEN[4:]),
                  ({k: None for k in _F2_TEN[4:]}, _F2_TEN[:4]), ({}, _F2_TEN))
        for lech in range(3):
            dau = {ten: (object(), None, _VANG)[(i + lech) % 3] for i, ten in enumerate(_F2_TEN)}
            with self.subTest(lech=lech), _giu_slots(dau):
                for cap, xoa in che_do:
                    trong = {ten: cap.get(ten, _VANG) for ten in _F2_TEN}
                    for nem in (False, True):
                        ctx = self.assertRaises(RuntimeError) if nem else contextlib.nullcontext()
                        with ctx, _ht.tam_modules(cap, xoa):
                            _kiem_nhieu(self, trong)
                            with self.assertRaises(RuntimeError), _ht.tam_modules(long_cap, long_xoa):
                                _kiem_nhieu(self, {**trong, **long_cap, **{k: _VANG for k in long_xoa}})
                                raise RuntimeError("loi_long")
                            _kiem_nhieu(self, trong)
                            for i, k in enumerate(_F2_TEN): _tra_slot(k, i % 3 != 0, None if i % 3 == 1 else object())
                            if nem: raise RuntimeError("loi_khoi")
                        _kiem_nhieu(self, dau)
    def test_long_giao_ngoai_tap_va_dau_vao_sai(self):
        ten, ngoai = "_tl_pkg.ke_hoach", "_tl_ngoai_tap_wp2107"
        goc, v1, v2, v_ngoai = object(), object(), object(), object()
        with _giu_slots({ten: goc, ngoai: _VANG, "_tl_pkg": None}):
            with _ht.tam_modules(cap := {ten: v1}):
                cap.clear()
                sys.modules[ngoai] = v_ngoai
                with _ht.tam_modules({ten: v2}, xoa=("_tl_pkg",)): _kiem_nhieu(self, {ten: v2, "_tl_pkg": _VANG})
                _kiem_nhieu(self, {ten: v1, "_tl_pkg": None})
            _kiem_nhieu(self, {ten: goc, ngoai: v_ngoai, "_tl_pkg": None})
            with self.assertRaises(ValueError), _ht.tam_modules({ten: v1, "_tl_pkg": v2}, xoa=("_tl_pkg",)): pass
            _kiem_nhieu(self, {ten: goc, "_tl_pkg": None})
        for cap_s, xoa_s in (({"": v1}, ()), ({1: v1}, ()), ({}, ("",)), ({}, (None,)), ([], ()), ({}, [ten])):
            with self.subTest(cap=cap_s, xoa=xoa_s), self.assertRaises(ValueError), _ht.tam_modules(cap_s, xoa_s): pass

class TestNapTep(unittest.TestCase):
    def _tao_tam(self):
        goc = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory(prefix="tl_wp2107_"))).resolve()
        repo = THU_MUC.parents[1] if len(THU_MUC.parents) > 1 and (THU_MUC.parents[1] / ".git").exists() else None
        self.assertFalse(goc.is_relative_to(THU_MUC) or (repo is not None and goc.is_relative_to(repo)))
        return goc
    def test_nap_trung_ten_tu_thay_loi_va_goi_gia(self):
        goc = self._tao_tam()
        for n, nd in (("ok.py", "import sys\nTU_THAY = sys.modules[__name__]\nTEN = __name__\n"),
                      ("loi.py", "import sys\nsys.modules[__name__] = object()\nraise RuntimeError('h')\n"),
                      ("sub.py", "from . import dep\nKQ = dep.GIA_TRI\n")): (goc / n).write_text(nd, encoding="utf-8")
        ten, path_goc = "_tl_nap_trung_wp2107", list(sys.path)
        for ban_dau in (object(), None, _VANG):
            with _giu_slots({ten: ban_dau}):
                mod = _ht.nap_tep(ten, goc / "ok.py")
                self.assertTrue((sys.path, mod.TEN) == (path_goc, ten) and mod.TU_THAY is mod and mod is not ban_dau)
                _kiem_nhieu(self, {ten: ban_dau})
                with self.assertRaises(RuntimeError): _ht.nap_tep(ten, goc / "loi.py")
                _kiem_nhieu(self, {ten: ban_dau})
        for dep_cu in (_VANG, object()):
            dau = {"_tl_pkg": _VANG, "_tl_pkg.dep": dep_cu, "_tl_pkg.sub": _VANG}
            with _giu_slots(dau):
                pkg, dep = types.ModuleType("_tl_pkg"), types.ModuleType("_tl_pkg.dep")
                pkg.__path__, dep.GIA_TRI, pkg.dep = [], 42, dep
                with _ht.tam_modules({"_tl_pkg": pkg, "_tl_pkg.dep": dep}):
                    self.assertEqual(_ht.nap_tep("_tl_pkg.sub", goc / "sub.py").KQ, 42)
                    _kiem_nhieu(self, {"_tl_pkg.sub": _VANG})
                _kiem_nhieu(self, dau)
    def test_dau_vao_sai_va_co_lap_import(self):
        goc = self._tao_tam()
        (tep_txt := goc / "k.txt").write_text("x = 1\n", encoding="utf-8")
        for ten_s, duong_s in (("", goc / "a.py"), (1, goc / "a.py"), ("m", "rel.py"), ("m", tep_txt), ("m", 123)):
            with self.subTest(ten=ten_s, duong=duong_s), self.assertRaises(ValueError): _ht.nap_tep(ten_s, duong_s)
        for ban_dau in (object(), None, _VANG):
            with _giu_va_kiem_patch(self), _giu_slots({"ke_hoach": ban_dau}) as n0:
                _ht.nap_tep("_tl_ht_kiem_nhap", THU_MUC / "ho_tro_test_co_lap.py")
                _kiem_nhieu(self, {"ke_hoach": ban_dau})
                self.assertTrue(set(n1 := _ngoai_std()) == set(n0) and all(n1[k] is v for k, v in n0.items()))

class TestChupSoKhop(unittest.TestCase):
    def test_mau_bang_nhau_va_doc_lap(self):
        for la in (None, True, False, 0, -7, "việt", b"\x00\xff", [], (), {}):
            self.assertTrue(_ht.so_khop(la, _ht.chup(la)))
        self.assertTrue(_ht.so_khop({"b": 2, "a": 1}, _ht.chup({"a": 1, "b": 2})))
        v1, v2, a1, a2, c1, c2 = ([] for _ in range(6))
        for x, y in ((v1, v1), (v2, v2), (a1, {"n": a1, "k": 1}), (a2, {"k": 1, "n": a2})): x.append(y)
        for c, t in ((c1, t1 := (c1,)), (c2, t2 := (c2,))): c.append(t)
        for mau, ban in ((v1, v2), (a1, a2), (t1, t2)): self.assertTrue(_ht.so_khop(ban, _ht.chup(mau)))
        s1, s2 = [1, {"k": b"v"}], [1, {"k": b"v"}]
        anh = _ht.chup(goc := {"p": s1, "q": s1})
        self.assertTrue(_ht.so_khop({"q": s2, "p": s2}, anh))
        s1[1]["k"] = b"doi"
        self.assertTrue(not _ht.so_khop(goc, anh) and _ht.so_khop({"q": s2, "p": s2}, anh))
    def test_phan_chung_va_ngoai_mien(self):
        s, t_chung, v_tu, v_doi = [1], tuple([1, 2]), [], []
        for a, b in ((v_tu, v_tu), (v_doi, [v_doi])): a.append(b)
        phan_chung = (
            ("bool_vs_int", True, 1), ("int_vs_bool", 1, True), ("false_vs_zero", False, 0),
            ("bytes_vs_str", b"a", "a"), ("list_vs_tuple", [1, 2], (1, 2)), ("subint", 1, _SubInt(1)),
            ("substr_khoa", {"a": 1}, {_SubStr("a"): 1}), ("dao_vi_tri", [1, 2], [2, 1]),
            ("doi_khoa", {"a": 1}, {"b": 1}), ("them_khoa", {"a": 1}, {"a": 1, "b": 2}),
            ("sua_sau", {"a": [1, {"b": [b"ok"]}]}, {"a": [1, {"b": [b"no"]}]}),
            ("pha_chia_se", [s, s], [[1], [1]]), ("them_chia_se", [[1], [1]], [s, s]),
            ("pha_chia_se_tuple", [t_chung, t_chung], [tuple([1, 2]), tuple([1, 2])]),
            ("vong_1_vs_2", v_tu, v_doi), ("vong_2_vs_1", v_doi, v_tu),
            ("vong_2_vs_day", v_doi, [v_tu]), ("vong_vs_khong_vong", v_tu, [[]]),
        )
        for nhan, mau, khac in phan_chung:
            with self.subTest(nhan=nhan): self.assertFalse(_ht.so_khop(khac, _ht.chup(mau)))
        for x_sai in ({1: "a"}, {_SubStr("a"): 1}, {1}, 1.5, _SubInt(1)):
            with self.subTest(x_sai=repr(x_sai)), self.assertRaises(ValueError): _ht.chup(x_sai)
        with self.assertRaises(ValueError): _ht.so_khop(1, "khong_phai_anh")

class TestKiemAst(unittest.TestCase):
    def test_mau_am_va_duong(self):
        self.assertGreaterEqual(sum(len(ds) for ds in _AST_AM.values()), 32)
        for nhom, nhan, ma in ((g, n, m) for g, ds in _AST_AM.items() for n, m in ds):
            with self.subTest(nhom=nhom, nhan=nhan), self.assertRaises(ValueError): _ht.kiem_ast(ma)
        for nhan, ma in _AST_DUONG:
            with self.subTest(duong=nhan): self.assertIsNone(_ht.kiem_ast(ma))
        for sai in ("def (\n", b"x = 1", 123):
            with self.subTest(sai=repr(sai)), self.assertRaises(ValueError): _ht.kiem_ast(sai)

class TestBoChan(unittest.TestCase):
    def test_chan_nhom_voi_doi_chung_vo_hai(self):
        cham = unittest.mock.Mock(side_effect=AssertionError("cham_doi_chung"))
        dt_gia, env_gia = types.SimpleNamespace(now=cham, today=cham), _MoiTruongGia(cham)
        ca_moc = (
            ("tep_open", builtins, "open", ("_tl_k",)), ("tep_io", io, "open", ("_tl_k",)),
            ("tep_cio", _io, "open", ("_tl_k",)), ("tep_stat", os, "stat", ("_tl_k",)),
            ("tep_listdir", os, "listdir", ("_tl_k",)), ("tep_remove", os, "remove", ("_tl_k",)),
            ("tep_rmtree", shutil, "rmtree", ("_tl_k",)), ("mang_socket", socket, "socket", ()),
            ("mang_dns", socket, "getaddrinfo", ("tl.invalid", 9)),
            ("mang_conn", socket, "create_connection", (("tl.invalid", 9),)),
            ("tt_popen", subprocess, "Popen", (["tl-x"],)), ("tt_sys", os, "system", ("tl-x",)),
            ("dh_time", time, "time", ()), ("dh_mono_ns", time, "monotonic_ns", ()), ("dh_sleep", time, "sleep", (0,)),
            ("mt_getenv", os, "getenv", ("PATH",)), ("mt_putenv", os, "putenv", ("_TL_X", "1")),
            ("imp_mod", importlib, "import_module", ("os",)),
        )
        diem_moc = (
            *((c, t, cham) for _, c, t, _ in ca_moc), (datetime, "datetime", dt_gia), (datetime, "date", dt_gia),
            (os, "environ", env_gia), *((sys, k, types.SimpleNamespace(read=cham, write=cham)) for k in _SYS_LUONG),
        )
        ca_chan = (
            *((n, (lambda c=c, t=t, a=a: getattr(c, t)(*a)), t if c is builtins else f"{c.__name__}.{t}")
              for n, c, t, a in ca_moc),
            ("tt_run", lambda: subprocess.run(["tl-x"]), "subprocess.Popen"),
            ("dh_dt", lambda: datetime.datetime.now(), "datetime.datetime.now"),
            ("dh_date", lambda: datetime.date.today(), "datetime.date.today"),
            ("mt_idx", lambda: os.environ["PATH"], "os.environ.get"),
            ("mt_get", lambda: os.environ.get("PATH"), "os.environ.get"),
            ("mt_set", lambda: os.environ.__setitem__("_TL_X", "1"), "os.environ.set"),
            *((f"imp_{m}", (lambda m=m: builtins.__import__(m)), "__import__") for m in ("os", "hashlib")),
            *((f"luong_{k}", (lambda k=k: getattr(sys, k).read(1) if "in" in k else getattr(sys, k).write("x")),
               f"sys.{k}.{'read' if 'in' in k else 'write'}") for k in _SYS_LUONG),
        )
        for nhan, goi, khoa in ca_chan:
            with self.subTest(nhan=nhan), _giu_va_kiem_patch(self, diem_moc):
                with _ht.bo_chan() as dem:
                    with self.assertRaises(_ht.BiChan): goi()
                    _nuot(goi)
                self.assertEqual(dict(dem), {khoa: 2})
        with _giu_va_kiem_patch(self, diem_moc):
            with _ht.bo_chan() as dem_ok: self.assertEqual(builtins.__import__("json").__name__, "json")
            self.assertEqual(dict(dem_ok), {})
        self.assertEqual(cham.call_count, 0)
    def test_tach_bo_dem_va_phuc_hoi_khi_loi(self):
        self.assertEqual(len(set(_DIEM_PATCH)), len(_DIEM_PATCH))
        with _giu_va_kiem_patch(self) as goc:
            with _ht.bo_chan() as dem1:
                _kiem_patch(self, goc, dang_chan=True)
                with self.assertRaises(_ht.BiChan): time.time()
            _kiem_patch(self, goc)
            with _ht.bo_chan() as dem2: _kiem_patch(self, goc, dang_chan=True)
            _kiem_patch(self, goc)
            self.assertTrue(dem1 is not dem2 and (dict(dem1), dict(dem2)) == ({"time.time": 1}, {}))
            with self.assertRaises(RuntimeError), _ht.bo_chan() as dem3:
                _kiem_patch(self, goc, dang_chan=True)
                _nuot(time.time)
                raise RuntimeError("loi_bo_chan")
            self.assertEqual(dict(dem3), {"time.time": 1})

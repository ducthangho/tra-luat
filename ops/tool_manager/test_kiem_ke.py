"""Nghiệm thu A1–A3 của ops/tool_manager/kiem_ke.py (wp2049 r3); fixture trong bộ nhớ."""
import ast, builtins, collections, contextlib, copy, functools, io, ntpath, os, pathlib, posixpath
import shutil, socket, subprocess, sys, types, unicodedata, unittest
from unittest import mock

LENH = pathlib.Path(__file__).resolve().with_name("kiem_ke.py")
_ = (ntpath, posixpath, pathlib.PurePosixPath("/"), pathlib.PureWindowsPath("C:/"), unicodedata.normalize("NFC", "a"))
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng: A4 chỉ tính mutant chết bởi ChotDo."""
class BiChan(RuntimeError): """Bộ chặn đã chặn lời gọi ra ngoài."""

_CHAN_GOI = (
    (builtins, "open", "open"), (io, "open", "io.open"), (os, "stat", "os.stat"), (os, "lstat", "os.lstat"),
    (os, "open", "os.open"), (os, "listdir", "os.listdir"), (os, "scandir", "os.scandir"), (os, "access", "os.access"),
    (shutil, "which", "shutil.which"), (socket, "socket", "socket.socket"), (socket, "create_connection", "socket.create_connection"),
    (socket, "getaddrinfo", "socket.getaddrinfo"), (subprocess, "Popen", "subprocess.Popen"), (os, "system", "os.system"),
    (os, "getenv", "os.getenv"), (os, "putenv", "os.putenv"), (os, "unsetenv", "os.unsetenv"))
_CAM_MOD = frozenset(("importlib", "_imp", "_frozen_importlib", "_frozen_importlib_external"))
_CAM_TEN = frozenset(("__import__", "importlib"))

class _ChanEnv:
    def __init__(self, dem): self._d = dem
    def _b(self, op): self._d[f"os.environ.{op}"] += 1; raise BiChan(f"os.environ.{op}")
    def __getattr__(self, op):
        if op.startswith("__") and op.endswith("__"): raise AttributeError(op)
        return lambda *_a, **_k: self._b(op)
for _m, _op in (("__getitem__", "get"), ("__setitem__", "set"), ("__delitem__", "del"), ("__contains__", "in"), ("__iter__", "iter"), ("__len__", "len")):
    setattr(_ChanEnv, _m, lambda self, *_a, _op=_op: self._b(_op))

@contextlib.contextmanager
def bo_chan():
    dem = collections.Counter(); env_chan = _ChanEnv(dem)
    def chan(ten, *_a, **_k): dem[ten] += 1; raise BiChan(ten)
    with contextlib.ExitStack() as ngan:
        for chu, thuoc, ten in _CHAN_GOI: ngan.enter_context(mock.patch.object(chu, thuoc, functools.partial(chan, ten)))
        ngan.enter_context(mock.patch.object(os, "environ", env_chan))
        if hasattr(os, "environb"): ngan.enter_context(mock.patch.object(os, "environb", env_chan))
        yield dem

def _ngoai_std(): return {k: v for k, v in sys.modules.items() if k.partition(".")[0] not in sys.stdlib_module_names}
def _anh_he(): return (list(sys.path) if type(sys.path) is list else sys.path), _ngoai_std()
def _khoi_phuc_he(truoc):
    p0, m0 = truoc
    if type(sys.path) is list: sys.path[:] = p0
    else: sys.path = list(p0)
    for k in [k for k in _ngoai_std() if k not in m0]: sys.modules.pop(k, None)
    for k, v in m0.items():
        if k not in sys.modules or sys.modules[k] is not v: sys.modules[k] = v

def qs(path, version="1.0", executable=True, managed=False): return {"path": path, "executable": executable, "version": version, "managed": managed}
def dm(key, approved="1.0", latest=..., verified=True, watch_stale=False, status="ok", **them):
    return {"key": key, "approved_version": approved, "latest_released": approved if latest is ... else latest, "verified": verified, "watch_stale": watch_stale, "status": status, **them}
def muc(path, version, status): return {"path": path, "version": version, "status": status}
THIEU = muc(None, None, "missing")

class Goc(unittest.TestCase):
    failureException = ChotDo
    @classmethod
    def setUpClass(cls): cls.ma_bytes = LENH.read_bytes()
    def setUp(self): self.ns = self.nap()
    def kiem_anh_he(self, truoc, sau=None):
        p, m = _anh_he() if sau is None else sau; self.assertEqual((p, set(m)), (truoc[0], set(truoc[1])))
        for k, v in truoc[1].items(): self.assertIs(m[k], v)
    def _chay_chan(self, fn):
        truoc, bi_chan, kq = _anh_he(), None, None
        try:
            with bo_chan() as dem:
                try: kq = fn()
                except BiChan as e: bi_chan = e
        finally: sau = _anh_he(); _khoi_phuc_he(truoc)
        self.kiem_anh_he(truoc, sau); self.assertIsNone(bi_chan); self.assertEqual(dict(dem), {}); return kq
    def nap(self, ma=None):
        code, ns = compile(self.ma_bytes if ma is None else ma, str(LENH), "exec"), {"__name__": "_tl_kiem_ke_co_lap"}
        self._chay_chan(lambda: exec(code, ns)); return ns
    def goi(self, *args):
        sao = copy.deepcopy(args); kq = self._chay_chan(lambda: self.ns["kiem_ke"](*args)); self.assertEqual(args, sao); return kq
    def loi(self, *args):
        sao, thay = copy.deepcopy(args), [False]
        def _g():
            try: self.ns["kiem_ke"](*args)
            except ValueError: thay[0] = True
        self._chay_chan(_g); self.assertEqual(args, sao); self.assertTrue(thay[0], "ValueError not raised")
    def g1(self, q, cat, tm=None, cc=None, nen="linux"): return self.goi(nen, ["/d1"] if tm is None else tm, {"g": "git"} if cc is None else cc, q, cat)[0]
    def kt(self, r, sel, mng, sh=None, ms=False): self.assertEqual((r["selected"], r["managed"], r["shadowed"], r["managed_shadowed"]), (sel, mng, [] if sh is None else sh, ms))

class A1(Goc):
    def test_thu_tu_path(self):
        tm, cc, q = ["/d1", "/d2", "/d1/", "/d1//"], {"a": "alpha", "Zed": "zed"}, [qs("/d2/alpha"), qs("/d1//alpha"), qs("/d1/zed", "2.0"), qs("/d1/khac", "9.0")]
        cat, mong = [dm("a"), dm("Zed", "2.0")], [
            {"key": "Zed", "approved_version": "2.0", "latest_released": "2.0", "selected": muc("/d1/zed", "2.0", "ok"), "managed": THIEU, "shadowed": [], "managed_shadowed": False},
            {"key": "a", "approved_version": "1.0", "latest_released": "1.0", "selected": muc("/d1//alpha", "1.0", "ok"), "managed": THIEU, "shadowed": ["/d2/alpha"], "managed_shadowed": False}]
        for b in (1, -1): self.assertEqual(self.goi("linux", list(tm), dict(cc), [dict(x) for x in q[::b]], [dict(x) for x in cat]), mong)
    def test_dieu_kien_executable(self):
        for q, sel in (([qs("/d1/git", executable=False), qs("/d2/git")], muc("/d2/git", "1.0", "ok")),
                       ([qs("/d1/git"), qs("/d2/git", executable=False)], muc("/d1/git", "1.0", "ok")), ([qs("/d1/git", executable=False)], THIEU)):
            self.kt(self.g1(q, [dm("g")], ["/d1", "/d2"]), sel, THIEU)
    def test_che_khuat(self):
        r = self.g1([qs("/d1/git", managed=True), qs("/d2/git"), qs("/d3/git")], [dm("g")], ["/d1", "/d2", "/d3"])
        self.kt(r, muc("/d1/git", "1.0", "ok"), muc("/d1/git", "1.0", "ok"), ["/d2/git", "/d3/git"]); self.assertIsNot(r["selected"], r["managed"])
    def test_managed_ngoai_path(self):
        for tm, q, sel in ((["/d1"], [qs("/d1/git", "2.0"), qs("/opt/m/git", managed=True)], muc("/d1/git", "2.0", "mismatch")), ([], [qs("/opt/m/git", managed=True)], THIEU)):
            self.kt(self.g1(q, [dm("g")], tm), sel, muc("/opt/m/git", "1.0", "ok"))
    def test_managed_khong_chay(self):
        for tm, q, cat, sel, mng in (
                (["/d1"], [qs("/d1/git", executable=False, managed=True)], [dm("g")], THIEU, muc("/d1/git", "1.0", "not_executable")),
                (["/d1", "/d2"], [qs("/d1/git"), qs("/d2/git", None, False, True)], [], muc("/d1/git", "1.0", "unverified"), muc("/d2/git", None, "not_executable")),
                (["/d1"], [qs("/d1/git", "2.0", False, True)], [dm("g")], THIEU, muc("/d1/git", "2.0", "not_executable"))): self.kt(self.g1(q, cat, tm), sel, mng)
    def test_managed_che(self):
        q = [qs("/d1/git", "2.0"), qs("/d2/git", managed=True)]
        for tm, sel, sh, ms in ((["/d1", "/d2"], muc("/d1/git", "2.0", "mismatch"), ["/d2/git"], True), (["/d2", "/d1"], muc("/d2/git", "1.0", "ok"), ["/d1/git"], False)):
            self.kt(self.g1([dict(x) for x in q], [dm("g")], tm), sel, muc("/d2/git", "1.0", "ok"), sh, ms)
    def test_hoa_thuong_linux(self):
        for tm, ten, p, sel in ((["/usr/bin"], "git", "/usr/bin/GIT", THIEU), (["/usr/bin", "/usr/BIN"], "git", "/usr/BIN/git", muc("/usr/BIN/git", "1.0", "ok")),
                                (["/usr/bin"], "git", "/usr/bin/git.exe", THIEU), (["/opt/a\\b"], "git.sh", "/opt/a\\b/git.sh", muc("/opt/a\\b/git.sh", "1.0", "ok"))):
            self.assertEqual(self.g1([qs(p)], [dm("g")], tm, {"g": ten})["selected"], sel)
        r = self.goi("linux", ["/d1"], {"g1": "git", "g2": "GIT"}, [qs("/d1/git", managed=True), qs("/d1/GIT", managed=True)], [dm("g1"), dm("g2")])
        self.assertEqual([x["selected"]["path"] for x in r], ["/d1/git", "/d1/GIT"])
    def test_hoa_thuong_windows(self):
        for tm, ten, p, sel in (
                (["C:/bin"], "git", "C:/bin/GIT", muc("C:/bin/GIT", "2.45", "ok")), (["C:/bin"], "git", "C:/bin/git.exe", THIEU),
                (["C:/bin"], "git.exe", "C:/bin/GIT.EXE", muc("C:/bin/GIT.EXE", "2.45", "ok")), (["C:/bin"], "git.exe", "C:/bin/git", THIEU),
                (["C:/Program Files/Bin", "c:\\program files\\bin\\"], "my tool", "c:\\Program Files\\BIN//MY TOOL", muc("c:\\Program Files\\BIN//MY TOOL", "2.45", "ok")),
                (["C:/"], "git", "C:\\GIT", muc("C:\\GIT", "2.45", "ok"))): self.kt(self.g1([qs(p, "2.45")], [dm("git", "2.45")], tm, {"git": ten}, "windows"), sel, THIEU)
        self.loi("windows", ["C:/bin"], {"a": "git", "b": "GIT"}, [], [])
    def test_so_ban_duyet_khong_ban_moi(self):
        cat = [dm("g", "1.0", latest="2.0", status="update_available")]; r1 = self.g1([qs("/d1/git", "2.0")], cat)
        self.assertEqual((r1["approved_version"], r1["latest_released"], r1["selected"]), ("1.0", "2.0", muc("/d1/git", "2.0", "mismatch")))
        for ver, c, st in (("1.0", cat, "ok"), ("1.0-RC1", [dm("g", "1.0-rc1")], "mismatch"), (None, cat, "unverified")):
            self.assertEqual(self.g1([qs("/d1/git", ver)], c)["selected"], muc("/d1/git", ver, st))
    def test_nguon_cu(self):
        r = self.g1([qs("/d1/git")], [dm("g", watch_stale=True)]); self.assertEqual((r["approved_version"], r["latest_released"], r["selected"]), ("1.0", "1.0", muc("/d1/git", "1.0", "unverified")))
    def test_verified(self):
        for h in (dm("g", verified=False), dm("g", None, verified=False), dm("g", None, verified=None, status="unexplained")): self.assertEqual(self.g1([qs("/d1/git")], [h])["selected"], muc("/d1/git", "1.0", "unverified"))
    def test_status_danh_muc(self):
        for tt, st in (("stale", "unverified"), ("unpinned_explained", "unverified"), ("policy_violation", "unverified"), ("unexplained", "unverified"), ("ok", "ok"), ("update_available", "ok")): self.assertEqual(self.g1([qs("/d1/git")], [dm("g", status=tt)])["selected"], muc("/d1/git", "1.0", st))
    def test_actionlint_va_hang_b(self):
        py = dm("PyYAML", "6.0.5", catalog_pin=None, lock_pin="6.0.5", owner_source="ci_workflow", transitive_of=None, rationale="  x\x00 ")
        al = dm("actionlint", "1.7.7", catalog_pin="1.7.7", lock_pin="1.7.7", owner_source="ops/cong_cu.yaml", transitive_of=None, rationale=None)
        q2, cc2 = [qs("/d1/actionlint", "1.7.7"), qs("/d1/pyyaml", "6.0.5")], {"actionlint": "actionlint", "PyYAML": "pyyaml"}
        r = self.goi("linux", ["/d1"], cc2, q2, [al, py]); self.assertEqual(([x["key"] for x in r], [x["selected"]["status"] for x in r]), (["PyYAML", "actionlint"], ["ok", "ok"]))
        for k in ("actionlint", "Actionlint"):
            rs = self.g1([qs("/d1/actionlint", "1.7.8")], [dm(k, "1.7.8")], cc={k: "actionlint"})
            self.assertEqual((rs["approved_version"], rs["selected"]), ("1.7.8", muc("/d1/actionlint", "1.7.8", "unverified")))
        for pin, tt in (("1.7.8", "policy_violation"), ("1.7.7", "unexplained"), (None, "policy_violation")):
            at = dm("actionlint", None, "1.7.7", verified=None, status=tt, catalog_pin=pin, lock_pin=None, owner_source=None, transitive_of=None, rationale=None)
            self.assertEqual([x["selected"]["status"] for x in self.goi("linux", ["/d1"], cc2, q2, [at, py])], ["ok", "unverified"])
            self.assertEqual(self.g1([qs("/d1/pyyaml", "6.0.5")], [at, py], cc={"PyYAML": "pyyaml"})["selected"]["status"], "ok")
        rh = self.g1([qs("/d1/pyyaml", "6.0.5")], [py], cc={"pyyaml": "pyyaml"})
        self.assertEqual((rh["approved_version"], rh["latest_released"], rh["selected"]), (None, None, muc("/d1/pyyaml", "6.0.5", "unverified")))

class A2(Goc):
    def test_bien_rong(self):
        self.assertEqual(self.goi("linux", ["/d1"], {}, [qs("/d1/git")], [dm("actionlint", None, "1.7.7", verified=None, status="unexplained")]), [])
        r = self.g1([], [], [], nen="windows"); self.kt(r, THIEU, THIEU); self.assertEqual((r["approved_version"], r["latest_released"]), (None, None))
        for args in (("macos", [], {}, [], []), ("linux", [""], {}, [], []), ("linux", [], {}, [{"path": "/d1/g"}], []), ("linux", [], {}, [], [{"key": "a"}])): self.loi(*args)
    def test_o_windows(self):
        for sai in ("/usr/bin", "\\bin", "\\\\srv\\sh", "\\\\?\\C:\\bin", "C:", "C:bin", "1:/bin", "\u00e9:/bin", "C:/a:b"):
            self.loi("windows", [sai], {}, [], []); self.loi("windows", [], {}, [qs(sai)], [])
        self.loi("windows", [], {}, [qs("C:/bin/a:b")], [])
    def test_duong_dan_tuong_doi(self):
        for sai in ("usr/bin", "bin/git", "git", "//srv/sh", "///bin"): self.loi("linux", [sai], {}, [], []); self.loi("linux", [], {}, [qs(sai)], [])
        for sai in ("/", "/bin/", "/a/b\\c", "/a/b:c"): self.loi("linux", [], {}, [qs(sai)], [])
        for sai in ("bin\\git", "C:bin\\git", "git"): self.loi("windows", [sai], {}, [], [])
        for sai in ("C:/", "C:\\", "C:/bin/", "C:\\bin\\"): self.loi("windows", [], {}, [qs(sai)], [])
    def test_duong_dan_cha(self):
        for sai in ("/a/../b", "/a/./b", "/a/..", "/a/.", "/..", "/."): self.loi("linux", [sai], {}, [], []); self.loi("linux", [], {}, [qs(sai)], [])
        for sai in ("C:/a/../b", "C:/a/./b", "C:/a/..", "C:/a/.", "C:\\..", "C:\\."): self.loi("windows", [sai], {}, [], []); self.loi("windows", [], {}, [qs(sai)], [])
        for ten in (".", ".."): self.loi("linux", [], {"g": ten}, [], []); self.loi("windows", [], {"g": ten}, [], [])
        self.assertEqual(self.g1([qs("/a/.hidden/v1..2")], [dm("g")], ["/a/.hidden"], {"g": "v1..2"})["selected"], muc("/a/.hidden/v1..2", "1.0", "ok"))
    def test_nul(self):
        for args in (("linux", ["/a\x00b"], {}, [], []), ("linux", [], {"g\x00": "git"}, [], []), ("linux", [], {"g": "g\x00it"}, [], []), ("linux", [], {}, [qs("/d/g\x00")], []),
                     ("linux", [], {}, [qs("/d/g", "1\x000")], []), ("linux", [], {}, [], [dm("g\x00")]), ("linux", [], {}, [], [dm("g", "1\x00")]), ("linux", [], {}, [], [dm("g", "1", "2\x00")])): self.loi(*args)
    def test_int_thay_bool(self):
        for v in (0, 1):
            for args in (("linux", [], {}, [qs("/d/g", executable=v)], []), ("linux", [], {}, [qs("/d/g", managed=v)], []), ("linux", [], {}, [], [dm("g", watch_stale=v)]), ("linux", [], {}, [], [dm("g", verified=v)])): self.loi(*args)
    def test_trung_duong_dan(self):
        for nen, a, b in (("linux", "/d/g", "/d/g"), ("linux", "/d/g", "/d//g"), ("windows", "C:/d/g", "c:\\D\\G"), ("windows", "C:/d/g", "C:/d//g")): self.loi(nen, [], {}, [qs(a), qs(b)], [])
    def test_trung_managed(self):
        for nen, tm, cc, q in (
                ("linux", ["/a", "/b"], {"g": "git"}, [qs("/a/git", managed=True), qs("/b/git", managed=True)]),
                ("linux", ["/a"], {"g": "git"}, [qs("/a/git", managed=True), qs("/m/git", executable=False, managed=True)]),
                ("linux", [], {}, [qs("/m1/khac", managed=True), qs("/m2/khac", managed=True)]),
                ("windows", [], {}, [qs("C:/m1/git", managed=True), qs("C:/m2/GIT", managed=True)])): self.loi(nen, tm, cc, q, [])
    def test_cau_truc_va_mien(self):
        for sai in ("Linux", "macos", "", None, 1): self.loi(sai, [], {}, [], [])
        for args in (("linux", ("/a",), {}, [], []), ("linux", [], [], [], []), ("linux", [], {}, (), []), ("linux", [], {}, [], ())): self.loi(*args)
        for s in ("", " a", "a ", "\u00a0a", "a\nb", "a\tb", "a\x1fb", "a\ud800"): self.loi("linux", [], {s: "git"}, [], []); self.loi("linux", [], {}, [qs("/d/g", s)], [])
        for ten in ("a/b", "a\\b", "C:git", "a:b"): self.loi("linux", [], {"g": ten}, [], []); self.loi("windows", [], {"g": ten}, [], [])
        self.loi("linux", [], {"a": "git", "b": "git"}, [], [])
        for x, y in (("a", "A"), ("\u00e9", "e\u0301"), ("\u0390", "\u0399\u0308\u0301")):
            self.loi("linux", [], {x: "g1", y: "g2"}, [], []); self.loi("linux", [], {}, [], [dm(x), dm(y)])
        for q in (1, {**qs("/d/g"), "x": 1}, qs("/d/g", executable="true"), qs("/d/g", version=1)): self.loi("linux", [], {}, [q], [])
        for h in (1, dm("g", evidence_ref="x"), dm("g", status="unknown"), dm("g", watch_stale="false"), dm("g", verified="true"),
                  *(dm("g", verified=None, status=tt) for tt in ("ok", "update_available", "stale", "unpinned_explained"))): self.loi("linux", [], {}, [], [h])

class A3(Goc):
    def _kiem_ast(self, ma):
        for nut in ast.walk(ast.parse(ma, str(LENH))):
            if isinstance(nut, (ast.Import, ast.ImportFrom)):
                if isinstance(nut, ast.ImportFrom):
                    goc = (nut.module or "").partition(".")[0]
                    self.assertEqual(nut.level, 0); self.assertIn(goc, sys.stdlib_module_names); self.assertTrue(_CAM_MOD.isdisjoint((nut.module or "").split(".")))
                for a in nut.names:
                    goc = a.name.partition(".")[0]
                    if isinstance(nut, ast.Import): self.assertIn(goc, sys.stdlib_module_names); self.assertTrue(_CAM_MOD.isdisjoint(a.name.split(".")))
                    else: self.assertNotEqual(a.name, "*"); self.assertNotIn(goc, _CAM_TEN | _CAM_MOD)
                    self.assertNotIn(a.asname, _CAM_TEN)
            elif isinstance(nut, (ast.Name, ast.Attribute, ast.Constant)):
                self.assertNotIn(getattr(nut, "id", getattr(nut, "attr", getattr(nut, "value", None))), _CAM_TEN)
    def test_ast_va_xuat(self):
        self._kiem_ast(self.ma_bytes)
        for mau in (b"if False: __import__('os')\n", b"from builtins import __import__ as _x\n_m = _x('os')\n", b"from builtins import *\n",
                    b"import importlib as _i\n", b"from importlib import import_module as _i\n"): self.assertRaises(ChotDo, self._kiem_ast, mau)
        self.assertEqual(({k for k in self.ns if not k.startswith("_")}, self.ns.get("__all__"), callable(self.ns["kiem_ke"])), ({"kiem_ke"}, ["kiem_ke"], True))
    def test_doi_chung_bo_chan_va_identity(self):
        goi = [
            *((lambda c=c, t=t: getattr(c, t)("_tl_k"), n) for c, t, n in _CHAN_GOI[:4] + _CHAN_GOI[5:7] + (_CHAN_GOI[8], _CHAN_GOI[13], _CHAN_GOI[14])),
            (lambda: os.open("_tl_k", 0), "os.open"), (lambda: os.access("_tl_k", 0), "os.access"), (lambda: socket.socket(), "socket.socket"),
            (lambda: socket.create_connection(("tl.invalid", 9)), "socket.create_connection"), (lambda: socket.getaddrinfo("tl.invalid", 9), "socket.getaddrinfo"),
            (lambda: subprocess.Popen(["tl-x"]), "subprocess.Popen"), (lambda: subprocess.run(["tl-x"]), "subprocess.Popen"),
            (lambda: os.putenv("_TL_X", "1"), "os.putenv"), (lambda: os.unsetenv("_TL_X"), "os.unsetenv"),
            (lambda: os.environ["PATH"], "os.environ.get"), (lambda: os.environ.get("PATH"), "os.environ.get"),
            (lambda: "PATH" in os.environ, "os.environ.in"), (lambda: os.environ.__setitem__("_TL_X", "1"), "os.environ.set")]
        goc = (builtins.open, os.environ, os.listdir, os.scandir, subprocess.Popen)
        for ham, ten in goi:
            with bo_chan() as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1})
        with self.assertRaises(RuntimeError):
            with bo_chan(): raise RuntimeError("thu")
        for a, b in zip((builtins.open, os.environ, os.listdir, os.scandir, subprocess.Popen), goc): self.assertIs(a, b)
        ten_gia, truoc_goc = "_tl_doi_chung_mod", _anh_he()
        try:
            sys.modules[ten_gia] = types.ModuleType(ten_gia); truoc = _anh_he()
            sys.modules[ten_gia] = types.ModuleType(ten_gia); self.assertRaises(ChotDo, self.kiem_anh_he, truoc)
            sys.path.append("_tl_doi_chung_p"); self.assertRaises(ChotDo, self.kiem_anh_he, truoc)
        finally: _khoi_phuc_he(truoc_goc)
        self.kiem_anh_he(truoc_goc)
    def _a3(self, k, w=False, err=False, d2=False):
        g = f"C:/{k}" if w else f"/{k}"; tm = [f"{g}1", f"{g}2"] if d2 else [g]
        q = [qs(f"{tm[0]}/git"), qs(f"{tm[1]}/git", managed=True)] if (d2 and not w and not err) else [qs(f"{tm[0]}/git")]
        (self.loi if err else self.goi)("windows" if w else "linux", tm, {k: "git"}, q, [dm(k, status="sai" if err else "ok")])
    def test_khong_sua_dau_vao(self): self._a3("_a3_sdv", d2=True); self._a3("_a3_sdv_w", w=True, d2=True); self._a3("_a3_sdv_e", err=True, d2=True); self._a3("_a3_sdv_we", w=True, err=True, d2=True)
    def test_khong_tien_trinh(self): self._a3("_a3_tt"); self._a3("_a3_tt_w", w=True); self._a3("_a3_tt_e", err=True)
    def test_khong_moi_truong(self): self._a3("_a3_mt"); self._a3("_a3_mt_w", w=True, d2=True); self._a3("_a3_mt_e", err=True); self._a3("_a3_mt_we", w=True, err=True)
    def test_khong_io(self): self._a3("_a3_io"); self._a3("_a3_io_w", w=True); self._a3("_a3_io_e", err=True)
    def test_khong_ro_ri_khi_nap(self): self.ns = self.nap(); self._a3("_a3_rr"); self._a3("_a3_rr_w", w=True); self._a3("_a3_rr_e", err=True); self.loi("macos", [], {}, [], [])

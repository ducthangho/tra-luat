"""Nghiệm thu A4 của ops/tool_manager/giao_dich.py (wp2087 r2); nạp cô lập, chỉ stdlib."""
import ast, builtins, collections, contextlib, copy, datetime, functools, importlib, importlib.util
import _io, io, json, os, pathlib, shutil, socket, subprocess, sys, time, types, unicodedata, unittest
from unittest import mock
THU_MUC = pathlib.Path(__file__).resolve().parent
LENH, KH_LENH = THU_MUC / "giao_dich.py", THU_MUC / "ke_hoach.py"
def _nap_kh():
    try:
        m = importlib.import_module(".ke_hoach" if __package__ else "ke_hoach", __package__ or None)
        if getattr(m, "__file__", None) and pathlib.Path(m.__file__).resolve() == KH_LENH.resolve(): return m
    except ImportError: pass
    sp = importlib.util.spec_from_file_location("_tl_ke_hoach_c2a", KH_LENH); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
_KH = _nap_kh()
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng: A5 chỉ tính mutant chết bởi ChotDo."""
class BiChan(RuntimeError): """Bộ chặn đã chặn lời gọi ra ngoài."""
_SubStr, _SubInt, _SubBytes = (type(f"_Sub{t.__name__.title()}", (t,), {}) for t in (str, int, bytes))
_CHO_PHEP_MOD, _SYS_LUONG, _EXEC, _IMP = frozenset(("json", "unicodedata", "ke_hoach")), ("stdin", "stdout", "stderr", "__stdin__", "__stdout__", "__stderr__"), builtins.exec, builtins.__import__
_CHO_PHEP_ATTR = frozenset(("_ban_do", "_da_dung", "_hoan_tac", "_nen", "_nhat_ky", "_tt", "add", "append", "casefold", "decode", "get", "kiem_ke_hoach", "loads", "normalize", "pop"))
_CAM_TEN = frozenset(("__import__", "importlib", "time", "datetime", "open", "input", "print", "breakpoint", "eval", "exec", "compile", "getattr", "setattr", "delattr", "vars", "locals", "builtins", "__builtins__", "__loader__", "__spec__", "__subclasses__", "__globals__", "__dict__", "__stdin__", "__stdout__", "__stderr__", "stdin", "stdout", "stderr", "codecs", "sys", "os", "io", "socket", "subprocess", "shutil", "pathlib"))
_CHAN_GOI = (
    *((os, t, ("_tl_k",), f"os.{t}") for t in ("stat", "lstat", "listdir", "scandir", "walk", "system", "popen", "getenv", "unsetenv", "remove", "unlink", "rmdir", "mkdir", "makedirs", "chdir") + (("startfile",) if hasattr(os, "startfile") else ())),
    *((os, t, (), f"os.{t}") for t in ("getcwd",) + (("fork",) if hasattr(os, "fork") else ())), *((os, t, ("_tl_k", "_tl_k2"), f"os.{t}") for t in ("rename", "replace", "link", "symlink")),
    (builtins, "open", ("_tl_k",), "open"), (builtins, "input", (), "input"), (builtins, "print", ("_tl_k",), "print"), (builtins, "breakpoint", (), "breakpoint"), (builtins, "eval", ("1",), "eval"), (builtins, "exec", ("pass",), "exec"), (builtins, "compile", ("1", "<t>", "eval"), "compile"),
    (io, "open", ("_tl_k",), "io.open"), (io, "FileIO", ("_tl_k",), "io.FileIO"), (io, "open_code", ("_tl_k",), "io.open_code"), (_io, "open", ("_tl_k",), "_io.open"), (_io, "FileIO", ("_tl_k",), "_io.FileIO"), (_io, "open_code", ("_tl_k",), "_io.open_code"), (importlib, "import_module", ("os",), "importlib.import_module"), (importlib, "__import__", ("os",), "importlib.__import__"), (shutil, "which", ("_tl_k",), "shutil.which"), (shutil, "rmtree", ("_tl_k",), "shutil.rmtree"),
    (os, "open", ("_tl_k", 0), "os.open"), (os, "access", ("_tl_k", 0), "os.access"), (os, "chmod", ("_tl_k", 0), "os.chmod"), (os, "putenv", ("_TL_X", "1"), "os.putenv"), (os, "read", (0, 1), "os.read"), (os, "write", (1, b"x"), "os.write"), (os, "fdopen", (0,), "os.fdopen"),
    (socket, "socket", (), "socket.socket"), (socket, "create_connection", (("tl.invalid", 9),), "socket.create_connection"), (socket, "getaddrinfo", ("tl.invalid", 9), "socket.getaddrinfo"), (subprocess, "Popen", (["tl-x"],), "subprocess.Popen"), (time, "sleep", (0,), "time.sleep"),
    *((time, t, (), f"time.{t}") for t in ("time", "time_ns", "monotonic", "monotonic_ns", "perf_counter", "process_time", "thread_time", "gmtime", "localtime", "ctime")),
)
class _ChanDT:
    def __init__(self, dem, goc): self._d, self._g = dem, goc
    def _b(self, op): ten = f"{self._g}.{op}"; self._d[ten] += 1; raise BiChan(ten)
    def __call__(self, *_a, **_k): self._b("call")
    def __getattr__(self, op):
        if op.startswith("__") and op.endswith("__"): raise AttributeError(op)
        self._b(op)
for _m, _op in (("__getitem__", "get"), ("__setitem__", "set"), ("__delitem__", "del"), ("__contains__", "in"), ("__iter__", "iter"), ("__next__", "next"), ("__len__", "len"), ("__enter__", "enter")): setattr(_ChanDT, _m, lambda self, *_a, _op=_op: self._b(_op))
@contextlib.contextmanager
def bo_chan():
    dem = collections.Counter(); env_chan = _ChanDT(dem, "os.environ")
    def chan(ten, *_a, **_k): dem[ten] += 1; raise BiChan(ten)
    def imp(name, globals=None, locals=None, fromlist=(), level=0): return _IMP(name, globals, locals, fromlist, level) if (level == 0 and name in _CHO_PHEP_MOD and not fromlist) or (level == 1 and name == "" and fromlist == ("ke_hoach",)) else chan("__import__")
    with contextlib.ExitStack() as ngan:
        for chu, thuoc, _a, ten in _CHAN_GOI: ngan.enter_context(mock.patch.object(chu, thuoc, functools.partial(chan, ten)))
        ngan.enter_context(mock.patch.object(builtins, "__import__", imp))
        for k in (e for e in ("environ", "environb") if hasattr(os, e)): ngan.enter_context(mock.patch.object(os, k, env_chan))
        for mod, pre, ten in ((datetime, "datetime", "datetime"), (datetime, "datetime", "date"), *((sys, "sys", k) for k in _SYS_LUONG)): ngan.enter_context(mock.patch.object(mod, ten, _ChanDT(dem, f"{pre}.{ten}")))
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
TAO, TTL, BAY, _MV = 1700000000, 600, 1700000001, object()
_H1, _H2 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_H3 = "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
def mc(key="g", thao_tac="register", dich=None, av="1", lr=..., status=..., verified=True, watch_stale=False, kk=_H1, ng=_H2, goi=_H3):
    lr = av if lr is ... else lr; st = ("ok" if av == lr else "update_available") if status is ... else status
    return {"key": key, "thao_tac": thao_tac, "dich": f"d/{key}" if dich is None else dich, "approved_version": av, "latest_released": lr, "status": st, "verified": verified, "watch_stale": watch_stale, "kiem_ke_sha256": kk, "nguon_sha256": ng, "goi_sha256": goi}
def lap(nen, muc, tao_luc=TAO, ttl=TTL): return _KH.lap_ke_hoach(nen, muc, tao_luc, ttl)
def _chup(args): return tuple((_MV, bytes(x), x.format, x.shape, x.readonly) if isinstance(x, memoryview) else copy.deepcopy(x) for x in args)
_ = (lap("linux", [mc()]), json.loads('{"a":1}'), unicodedata.normalize("NFC", "a").casefold())
class Oracle:
    def __init__(self, nen): self.nen, self.tt, self.bd, self.nk, self.dd = nen, "rong", {}, [], set()
    def xem(self): return (self.tt, dict(self.bd), tuple(self.nk), frozenset(self.dd))
    def _d(self, s): return s if self.nen == "linux" else unicodedata.normalize("NFC", unicodedata.normalize("NFC", s).casefold())
    def ap(self, ma, muc, ngat=None):
        self.tt = "dang_lam"; self.dd.add(ma); self.nk.append(("mo", ma))
        if ngat == 0: return
        for i, m in enumerate(muc, 1):
            d, moi = self._d(m["dich"]), m["approved_version"]; self.nk.append(("y_dinh", ma, d, self.bd.get(d), moi))
            if ngat == 2 * i - 1: return
            self.bd[d] = moi; self.nk.append(("ghi", ma, d))
            if ngat == 2 * i: return
        self.nk.append(("chot", ma)); self.tt = "da_chot"
    def _lui(self, dk):
        if self.tt != dk: return
        i = len(self.nk) - 1
        while self.nk[i][0] != "mo": i -= 1
        ma = self.nk[i][1]
        for e in reversed(self.nk[i + 1:]):
            if e[0] == "y_dinh": self.bd.pop(e[2], None) if e[3] is None else self.bd.__setitem__(e[2], e[3]); self.nk.append(("hoan", ma, e[2]))
        self.nk.append(("lui", ma)); self.tt = "da_lui"
class Goc(unittest.TestCase):
    failureException = ChotDo
    @classmethod
    def setUpClass(cls): cls.ma_bytes = LENH.read_bytes()
    def setUp(self): self.ns = self.nap()
    def kiem_anh_he(self, truoc, sau=None):
        p, m = _anh_he() if sau is None else sau; self.assertEqual((p, set(m)), (truoc[0], set(truoc[1]))); self.assertTrue(all(m[k] is v for k, v in truoc[1].items()))
    def _chay(self, fn):
        truoc, bi_chan, bat, kq = _anh_he(), None, None, None
        try:
            with bo_chan() as dem:
                try: kq = fn()
                except BiChan as e: bi_chan = e
                except Exception as e: bat = e
        finally: sau = _anh_he(); _khoi_phuc_he(truoc)
        self.kiem_anh_he(truoc, sau); self.assertIsNone(bi_chan); self.assertEqual(dict(dem), {}); return kq, bat
    def _kiem_ast(self, ma):
        for nut in ast.walk(ast.parse(ma, str(LENH))):
            if isinstance(nut, ast.Import):
                for a in nut.names: self.assertIn(a.name, _CHO_PHEP_MOD); self.assertNotIn(a.asname, _CAM_TEN)
            elif isinstance(nut, ast.ImportFrom):
                self.assertEqual((nut.level, nut.module), (1, None))
                for a in nut.names: self.assertEqual(a.name, "ke_hoach"); self.assertNotIn(a.asname, _CAM_TEN)
            elif isinstance(nut, ast.Attribute): self.assertIn(nut.attr, _CHO_PHEP_ATTR)
            elif isinstance(nut, (ast.Name, ast.Constant)): self.assertNotIn(nut.id if isinstance(nut, ast.Name) else nut.value, _CAM_TEN)
    def nap(self, ma=None, *, pkg=False, bare=False):
        src = self.ma_bytes if ma is None else ma; self._kiem_ast(src); code, co_k, cu_k = compile(src, str(LENH), "exec"), "ke_hoach" in sys.modules, sys.modules.get("ke_hoach")
        ns = {"__name__": "_tl_pkg.giao_dich", "__package__": "_tl_pkg"} if pkg else ({"__name__": "_tl_gd_co_lap"} if bare else {"__name__": "_tl_gd_co_lap", "__package__": ""})
        if pkg: p = types.ModuleType("_tl_pkg"); p.__path__, p.ke_hoach = [], _KH; sys.modules.pop("ke_hoach", None); sys.modules["_tl_pkg"], sys.modules["_tl_pkg.ke_hoach"] = p, _KH
        else: sys.modules["ke_hoach"] = _KH
        try: _, err = self._chay(lambda: _EXEC(code, ns))
        finally:
            if pkg: sys.modules.pop("_tl_pkg", None); sys.modules.pop("_tl_pkg.ke_hoach", None)
            if co_k: sys.modules["ke_hoach"] = cu_k
            else: sys.modules.pop("ke_hoach", None)
        self.assertIsNone(err); return ns
    def _so_sanh_sao(self, a, b):
        if type(b) is tuple and b and b[0] is _MV:
            self.assertIs(type(a), memoryview)
            try: self.assertEqual((_MV, bytes(a), a.format, a.shape, a.readonly), b); return
            except ValueError as e: self.fail(f"memoryview bi thay doi: {e}")
        self.assertIs(type(a), type(b))
        if isinstance(a, dict): self._so_sanh_sao(tuple(a.items()), tuple(b.items()))
        elif isinstance(a, (list, tuple)):
            self.assertEqual(len(a), len(b))
            for x, y in zip(a, b): self._so_sanh_sao(x, y)
        else: self.assertEqual(a, b)
    def tao(self, nen="linux", *, ns=None): sao = _chup((nen,)); kq, err = self._chay(lambda: (self.ns if ns is None else ns)["KhoThu"](nen)); self._so_sanh_sao((nen,), sao); self.assertIsNone(err); return kq
    def tao_loi(self, nen): sao = _chup((nen,)); _, err = self._chay(lambda: self.ns["KhoThu"](nen)); self._so_sanh_sao((nen,), sao); self.assertIs(type(err), ValueError)
    def xem(self, kho): kq, err = self._chay(kho.xem); self.assertIsNone(err); return kq
    def so_xem(self, kho, ora):
        kq = self.xem(kho); self.assertEqual((type(kq), len(kq), type(kq[0]), type(kq[1]), type(kq[2]), type(kq[3])), (tuple, 4, str, dict, tuple, frozenset))
        self.assertTrue(all(type(e) is tuple for e in kq[2])); self.assertEqual(kq, ora.xem())
    def _goi_ap(self, kho, args, ngat=...):
        truoc = args if ngat is ... else (*args, ngat); sao = _chup(truoc); kq, err = self._chay(lambda: kho.ap_dung(*args) if ngat is ... else kho.ap_dung(*args, ngat=ngat)); self._so_sanh_sao(truoc, sao); return kq, err
    def ap(self, kho, nd, ma, muc, t=TAO, d=TTL, g=BAY, *, ora=None, ngat=...):
        kq, err = self._goi_ap(kho, (nd, ma, muc, t, d, g), ngat); self.assertIsNone(err); self.assertIsNone(kq)
        if ora is not None: ora.ap(ma, muc); self.so_xem(kho, ora)
    def ap_ngat(self, kho, nd, ma, muc, ngat, *, ora=None):
        _, err = self._goi_ap(kho, (nd, ma, muc, TAO, TTL, BAY), ngat); self.assertIs(type(err), InterruptedError)
        if ora is not None: ora.ap(ma, muc, ngat=ngat); self.so_xem(kho, ora)
    def ap_loi(self, kho, nd, ma, muc, t=TAO, d=TTL, g=BAY, *, ngat=...):
        truoc = self.xem(kho); _, err = self._goi_ap(kho, (nd, ma, muc, t, d, g), ngat); self.assertIs(type(err), ValueError); self.assertEqual(self.xem(kho), truoc)
    def _khop_lui(self, kho, fn, ora, dk):
        kq, err = self._chay(fn); self.assertIsNone(err); self.assertIsNone(kq)
        if ora is not None: ora._lui(dk); self.so_xem(kho, ora)
    def phuc(self, kho, ora=None): self._khop_lui(kho, kho.phuc_hoi, ora, "dang_lam")
    def lui(self, kho, ora=None): self._khop_lui(kho, kho.quay_lui, ora, "da_chot")
    def lui_loi(self, kho): truoc = self.xem(kho); _, err = self._chay(kho.quay_lui); self.assertIs(type(err), ValueError); self.assertEqual(self.xem(kho), truoc)
class A1(Goc):
    def test_co_ban_va_thao_tac(self):
        for nen in ("linux", "windows"):
            k, ora = self.tao(nen), Oracle(nen); self.so_xem(k, ora)
            m1 = [mc("a", "register", "d/a", "1.0", "1.0"), mc("actionlint", "update", "d/al", "1.7.7", "1.8.0"), mc("c", "repair", "d/c", "2.0", "2.5"), mc("d", "reinstall", "d/d", "3.0", "4.0")]
            p1, m2 = (*lap(nen, m1), m1), [mc("a-khac", "repair", "d/a", "1.0", "1.5"), mc("c-moi", "update", "d/c", "2.1", "2.9")]
            self.ap(k, *p1, ora=ora); self.ap(k, *lap(nen, m2), m2, ora=ora); self.ap(self.tao(nen), *p1, ora=Oracle(nen)); self.so_xem(k, ora)
    def test_chuan_hoa_nen(self):
        kl, ol, kw, ow = self.tao("linux"), Oracle("linux"), self.tao("windows"), Oracle("windows")
        ml1 = [mc(f"l{i}", dich=d, av=f"{i}.0") for i, d in enumerate(("d/Tool", "d/tool", "d/\u00e9", "d/e\u0301", "\u0390", "\u0399\u0308\u0301", "a\\b", "a/b"), 1)]
        ml2 = [mc("u1", "update", "d/Tool", "1.1"), mc("u2", "update", "d/\u00e9", "3.1"), mc("u3", "update", "\u0390", "5.1")]
        mw1 = [mc(f"w{i}", dich=d, av=f"{i}.0") for i, d in enumerate(("C:/Bin/Tool", "d/\u00c9", "\u0399\u0308\u0301", "d/\u00df", "C:\\Bin\\Tool", "C:/Bin/../x"), 1)]
        mw2 = [mc("v1", "update", "c:/bin/tool", "1.1"), mc("v2", "update", "d/e\u0301", "2.1"), mc("v3", "update", "\u0390", "3.1"), mc("v4", "update", "d/SS", "4.1")]
        self.ap(kl, *lap("linux", ml1), ml1, ora=ol); self.ap(kl, *lap("linux", ml2), ml2, ora=ol); self.ap(kw, *lap("windows", mw1), mw1, ora=ow); self.ap(kw, *lap("windows", mw2), mw2, ora=ow)
    def test_phat_lai_ma(self):
        k, ora = self.tao("linux"), Oracle("linux"); ps = [(*lap("linux", m), m) for m in ([mc(f"p{i}", dich=f"d/p{i}", av=f"{i}.0")] for i in range(1, 7))]
        self.ap(k, *ps[0], ora=ora); self.ap_loi(k, *ps[0]); self.lui(k, ora); self.ap_loi(k, *ps[0]); self.ap(k, *ps[1], ora=ora); self.ap(k, *ps[2], ora=ora)
        for p in ps[:3]: self.ap_loi(k, *p)
        self.lui(k, ora)
        for p in ps[:3]: self.ap_loi(k, *p)
        self.ap_ngat(k, *ps[3], 0, ora=ora); self.phuc(k, ora); self.ap_loi(k, *ps[3]); self.ap_ngat(k, *ps[4], 1, ora=ora); self.phuc(k, ora); self.ap_loi(k, *ps[4])
        self.ap_ngat(k, *ps[5], 3, ora=ora); self.ap_loi(k, *ps[5]); self.ap(self.tao("linux"), *ps[0], ora=Oracle("linux"))
    def test_bac_dau_vao_va_c2a(self):
        for sai in ("Linux", "WINDOWS", "macos", "", None, 1, _SubStr("linux"), b"linux", ["linux"], {"nen": "linux"}, bytearray(b"linux"), memoryview(bytearray(b"linux"))): self.tao_loi(sai)
        k, ora, kw, ow = self.tao("linux"), Oracle("linux"), self.tao("windows"), Oracle("windows")
        m0, m, mw, m2 = [mc("goc", dich="d/goc")], [mc("a", dich="d/a")], [mc("a", dich="d/a")], [mc("a", dich="d/a"), mc("b", dich="d/b")]
        self.ap(k, *lap("linux", m0), m0, ora=ora); nd, ma = lap("linux", m); ndw, maw = lap("windows", mw); nd2, ma2 = lap("linux", m2)
        self.ap_loi(k, ndw, maw, mw); self.ap_loi(kw, nd, ma, m); self.ap_loi(k, nd, ma, [m[0], mc("b", dich="d/b")]); self.ap_loi(k, nd2, ma2, [m2[1], m2[0]])
        for sua in ({"approved_version": "2", "latest_released": "2"}, {"dich": "d/x"}, {"key": "x"}, {"thao_tac": "repair"}, {"kiem_ke_sha256": _H3}, {"nguon_sha256": _H3}, {"goi_sha256": _H1}, {"verified": False}, {"watch_stale": True}): self.ap_loi(k, nd, ma, [{**m[0], **sua}])
        for nd_s in (nd.replace(b":", b": ", 1), b"\xef\xbb\xbf" + nd, nd + b"\n", b"{bad", b"", bytearray(nd), nd.decode(), None, _SubBytes(nd), memoryview(nd), memoryview(bytearray(nd))): self.ap_loi(k, nd_s, ma, m)
        ma_s = ma[:-1] + ("0" if ma[-1] != "0" else "1")
        for m_s in (ma_s, "a" * 63, "", None, [], _SubStr(ma), *((ma.upper(),) if ma != ma.upper() else ())): self.ap_loi(k, nd, m_s, m)
        for t, d, g in ((TAO, TTL, TAO - 1), (TAO, TTL, TAO + TTL), (TAO, TTL, TAO + TTL + 1), (TAO, TTL, True), (TAO + 1, TTL, BAY), (TAO, TTL + 1, BAY)): self.ap_loi(k, nd, ma, m, t, d, g)
        self.ap_loi(k, nd, ma, [mc("actionlint", dich="d/al", av="1.7.8", lr="1.7.8")]); self.ap(k, nd, ma, m, TAO, TTL, TAO, ora=ora); self.ap(kw, ndw, maw, mw, TAO, TTL, TAO + TTL - 1, ora=ow)
    def test_bien_ngat(self):
        k, ora = self.tao("linux"), Oracle("linux"); m1, m3, mz = [mc("a", dich="d/a")], [mc("a", dich="d/a"), mc("b", dich="d/b"), mc("c", dich="d/c")], [mc("z", dich="d/z")]
        nd1, ma1 = lap("linux", m1); nd3, ma3 = lap("linux", m3)
        for sai in (-1, -5, 4, 10, True, False, 0.0, 1.0, "0", [], {}, bytearray(b"0"), memoryview(bytearray(b"0")), _SubInt(0), _SubInt(1)): self.ap_loi(k, nd1, ma1, m1, ngat=sai)
        for sai in (-1, 8, True, False, _SubInt(7)): self.ap_loi(k, nd3, ma3, m3, ngat=sai)
        self.ap_ngat(k, nd1, ma1, m1, 0, ora=ora); self.phuc(k, ora); self.ap_ngat(k, nd3, ma3, m3, 7, ora=ora); self.ap(k, *lap("linux", mz), mz, ora=ora, ngat=None)
class A2(Goc):
    def test_rong_va_sai_trang_thai(self):
        k, ora = self.tao("linux"), Oracle("linux"); self.so_xem(k, ora); self.phuc(k, ora); self.lui_loi(k)
        m1, m2 = [mc("a", dich="d/a")], [mc("b", dich="d/b")]; p1, p2 = (*lap("linux", m1), m1), (*lap("linux", m2), m2)
        self.ap_ngat(k, *p1, 0, ora=ora); self.ap_loi(k, *p2); self.lui_loi(k); self.phuc(k, ora); self.ap(k, *p2, ora=ora)
        k2, o2 = self.tao("linux"), Oracle("linux"); self.ap_ngat(k2, *p1, 2, ora=o2); self.ap_loi(k2, *p2); self.lui_loi(k2)
    def test_quet_diem_ngat(self):
        m0, m, m_sau = [mc("cu1", dich="d/cu1", av="1.0"), mc("ngoai", dich="d/ngoai", av="9.0")], [mc("moi1", "register", "d/moi1", "1.1"), mc("cu1", "update", "d/cu1", "1.5"), mc("moi2", "reinstall", "d/moi2", "3.0")], [mc("sau", dich="d/sau", av="4.0")]
        p0, p, p_sau = (*lap("linux", m0), m0), (*lap("linux", m), m), (*lap("linux", m_sau), m_sau)
        for buoc in range(2 * len(m) + 2):
            kho, ora = self.tao("linux"), Oracle("linux"); self.ap(kho, *p0, ora=ora); self.ap_ngat(kho, *p, buoc, ora=ora)
            if buoc < 2 * len(m) + 1: self.ap_loi(kho, *p_sau); self.lui_loi(kho); self.phuc(kho, ora); self.phuc(kho, ora); self.lui(kho, ora)
            else: self.phuc(kho, ora); self.lui(kho, ora); self.lui(kho, ora)
            self.ap(kho, *p_sau, ora=ora)
        kw, ow = self.tao("windows"), Oracle("windows"); mw0, mw1 = [mc("e0", dich="C:/Bin/\u00c9", av="1.0")], [mc("m1", "register", "C:/Bin/Moi", "2.0"), mc("e1", "update", "c:/bin/e\u0301", "1.5")]
        self.ap(kw, *lap("windows", mw0), mw0, ora=ow); self.ap_ngat(kw, *lap("windows", mw1), mw1, 4, ora=ow); self.phuc(kw, ow)
    def test_phuc_hoi_va_quay_lui_nhieu_giao_dich(self):
        k, ora = self.tao("linux"), Oracle("linux")
        t1, t2 = [mc("k1", dich="d/1", av="1.0"), mc("k2", dich="d/2", av="2.0")], [mc("k1b", "update", "d/1", "1.1"), mc("k3", "register", "d/3", "3.0")]
        t3, t4, t5 = [mc("k2b", "update", "d/2", "2.1"), mc("k4", "register", "d/4", "4.0")], [mc("k2c", "update", "d/2", "2.2"), mc("k5", "register", "d/5", "5.0")], [mc("k6", "register", "d/6", "6.0")]
        self.ap(k, *lap("linux", t1), t1, ora=ora); self.ap(k, *lap("linux", t2), t2, ora=ora); self.phuc(k, ora); self.lui(k, ora); self.lui(k, ora); self.phuc(k, ora)
        self.ap(k, *lap("linux", t3), t3, ora=ora); self.ap_ngat(k, *lap("linux", t4), t4, 3, ora=ora); self.phuc(k, ora); self.ap_ngat(k, *lap("linux", t5), t5, 0, ora=ora); self.phuc(k, ora)
class A3(Goc):
    def test_ast_va_xuat(self):
        self._kiem_ast(self.ma_bytes)
        for mau in (b"import time\n", b"from datetime import datetime\n", b"import os\n", b"import sys\n", b"import pathlib\n", b"if False: __import__('os')\n", b"from builtins import __import__ as _x\n_m = _x('os')\n", b"import importlib as _i\n", b"from json import *\n", b"from json import codecs\n", b"from . import kiem_ke\n", b"from .. import ke_hoach\n", b"from . import *\n", b"from json import dumps as time\n", b"import json as _js\nif False: _js.codecs\n", b"import json as _js\nif False: _js.dumps(1)\n", b"import ke_hoach as _kh\nif False: _kh._hl\n", b"if False: open(123)\n", b"if False: print(123)\n", b"if False: input()\n", b"if False: breakpoint()\n", b"if False: eval('1')\n", b"if False: exec('1')\n", b"if False: compile('1','','eval')\n", b"if False: getattr(1,'x')\n", b"if False: __builtins__\n", b"if False: vars()\n", b"if False: ().__subclasses__()\n", b"if False: ().__class__\n", b"if False: '__stdout__'\n"): self.assertRaises(ChotDo, self._kiem_ast, mau)
        with mock.patch.object(os, "remove") as rm: self.assertRaises(ChotDo, self.nap, b"import os as _o\n_o.remove(123)\n"); self.assertEqual(rm.call_count, 0)
        for k, k1, k2, op, o1, o2, arg in (("__stdout__", "__std", "out__", "write", "wr", "ite", '"123"'), ("__stderr__", "__std", "err__", "write", "wr", "ite", '"123"'), ("__stdin__", "__std", "in__", "read", "re", "ad", "1")):
            ngoai, mau_t, mau_d = types.SimpleNamespace(**{op: mock.Mock(side_effect=OSError("ngoai"))}), f"import json as _js\ntry: _js.codecs.sys.{k}.{op}({arg})\nexcept Exception: pass\n".encode(), f'import json as _js\n_g = globals()["__bui"+"ltins__"]["get"+"attr"]\ntry: _g(_g(_g(_g(_js, "cod"+"ecs"), "sy"+"s"), "{k1}"+"{k2}"), "{o1}"+"{o2}")({arg})\nexcept Exception: pass\n'.encode()
            self._kiem_ast(mau_d)
            with mock.patch.object(sys, k, ngoai): self.assertRaises(ChotDo, self.nap, mau_t); self.assertRaises(ChotDo, self.nap, mau_d); self.assertEqual(getattr(ngoai, op).call_count, 0); self.assertIs(getattr(sys, k), ngoai)
        for mau in (b'try: globals()["__bui"+"ltins__"]["pr"+"int"](123)\nexcept Exception: pass\n', b'try: globals()["__bui"+"ltins__"]["in"+"put"]()\nexcept Exception: pass\n', b'try: globals()["__bui"+"ltins__"]["ev"+"al"]("1")\nexcept Exception: pass\n', b'try: globals()["__bui"+"ltins__"]["__im"+"port__"]("o"+"s")\nexcept Exception: pass\n'): self.assertRaises(ChotDo, self.nap, mau)
        self.assertEqual(({k for k in self.ns if not k.startswith("_")}, self.ns.get("__all__"), isinstance(self.ns["KhoThu"], type)), ({"KhoThu"}, ["KhoThu"], True))
        m = [mc("a", dich="d/a")]
        for nen, kw in (("linux", {"pkg": True}), ("windows", {"bare": True})):
            ns = self.nap(**kw); self.assertIs(ns["_kh"], _KH); self.ap(self.tao(nen, ns=ns), *lap(nen, m), m, ora=Oracle(nen))
    def test_doi_chung_bo_chan(self):
        luong_goi = tuple((k, "read" if "in" in k else "write", (1,) if "in" in k else ("x",)) for k in _SYS_LUONG)
        goi = [*((lambda c=c, t=t, a=a: getattr(c, t)(*a), n) for c, t, a, n in _CHAN_GOI), (lambda: subprocess.run(["tl-x"]), "subprocess.Popen"), (lambda: builtins.__import__("os"), "__import__"),
               *((lambda k=k, op=op, a=a: getattr(getattr(sys, k), op)(*a), f"sys.{k}.{op}") for k, op, a in luong_goi), (lambda: sys.__stdout__.buffer.write(b"x"), "sys.__stdout__.buffer"), (lambda: iter(sys.__stdin__), "sys.__stdin__.iter"),
               (lambda: os.environ["PATH"], "os.environ.get"), (lambda: os.environ.get("PATH"), "os.environ.get"), (lambda: "PATH" in os.environ, "os.environ.in"), (lambda: os.environ.__setitem__("_TL_X", "1"), "os.environ.set"),
               (lambda: datetime.datetime.now(), "datetime.datetime.now"), (lambda: datetime.datetime.fromtimestamp(0), "datetime.datetime.fromtimestamp"), (lambda: datetime.date.today(), "datetime.date.today"), (lambda: datetime.datetime(2026, 1, 1), "datetime.datetime.call")]
        def snap(): return (builtins.open, builtins.input, builtins.print, builtins.__import__, builtins.eval, builtins.exec, builtins.compile, importlib.import_module, importlib.__import__, _io.open, os.remove, os.environ, subprocess.Popen, *(getattr(sys, k) for k in _SYS_LUONG), time.time, datetime.datetime, datetime.date)
        def nuot(h):
            try: h()
            except Exception: pass
        goc = snap()
        for ham, ten in goi:
            with bo_chan() as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1}); self.assertRaises(ChotDo, self._chay, lambda h=ham: nuot(h))
        for k, op, a in luong_goi:
            ngoai = types.SimpleNamespace(**{op: mock.Mock(side_effect=OSError("ngoai"))})
            with mock.patch.object(sys, k, ngoai): self.assertRaises(ChotDo, self._chay, lambda k=k, op=op, a=a: nuot(lambda: getattr(getattr(sys, k), op)(*a))); self.assertEqual(getattr(ngoai, op).call_count, 0); self.assertIs(getattr(sys, k), ngoai)
        with self.assertRaises(RuntimeError), bo_chan(): raise RuntimeError("thu")
        for a, b in zip(snap(), goc): self.assertIs(a, b)
        ten_gia, t0 = "_tl_doi_chung_gd", _anh_he()
        try:
            sys.modules[ten_gia] = types.ModuleType(ten_gia); t1 = _anh_he(); sys.modules[ten_gia] = types.ModuleType(ten_gia); self.assertRaises(ChotDo, self.kiem_anh_he, t1)
            sys.path.append("_tl_doi_chung_gd_p"); self.assertRaises(ChotDo, self.kiem_anh_he, t1)
        finally: _khoi_phuc_he(t0)
        self.kiem_anh_he(t0)
    def _a3(self, k, w=False, err=False):
        nen = "windows" if w else "linux"; kho, ora = self.tao(nen), Oracle(nen); m = [mc(k, dich=f"d/{k}")]; nd, ma = lap(nen, m)
        if err: self.ap_loi(kho, nd, ma, [{**m[0], "thao_tac": "sai"}])
        else: self.ap(kho, nd, ma, m, ora=ora)
    def test_khong_sua_dau_vao_va_anh_xem(self):
        self._a3("_a4_sdv"); self._a3("_a4_sdv_e", err=True)
        k1, o1 = self.tao("linux"), Oracle("linux"); m_s = [mc("_a4_sdv_m", dich="d/m1")]; self.ap(k1, *lap("linux", m_s), m_s, ora=o1)
        m_s[0]["dich"], m_s[0]["approved_version"] = "HACK", "9"; m_s.append(mc("them", dich="d/them"))
        self.so_xem(k1, o1); bd = self.xem(k1)[1]; self.assertIsNot(bd, self.xem(k1)[1]); bd["hack"] = "9"; bd.clear(); self.so_xem(k1, o1); self.lui(k1, o1)
        k2, o2 = self.tao("linux"), Oracle("linux"); m_i = [mc("_a4_sdv_i", dich="d/i1")]
        self.ap_ngat(k2, *lap("linux", m_i), m_i, 2, ora=o2); m_i[0]["dich"] = "HACK"; self.xem(k2)[1]["hack"] = "9"; self.phuc(k2, o2)
        mv = memoryview(bytearray(b"ab")); anh = _chup((mv,)); mv.release()
        for a, b in (([{"v": True}], [{"v": 1}]), ({"b": 2, "a": 1}, {"a": 1, "b": 2}), ((mv,), anh)): self.assertRaises(ChotDo, self._so_sanh_sao, a, b)
        goi_kw = []; _K = type("_K", (), {"ap_dung": lambda _s, *_a, **kw: (goi_kw.append(dict(kw)), kw["ngat"].append(1) if type(kw.get("ngat")) is list else None)})
        self._goi_ap(_K(), (1,)); self._goi_ap(_K(), (1,), None); self.assertEqual(goi_kw, [{}, {"ngat": None}]); self.assertRaises(ChotDo, self._goi_ap, _K(), (1,), [])
    def test_khong_io(self): self._a3("_a4_io"); self._a3("_a4_io_w", w=True); self._a3("_a4_io_e", err=True)
    def test_khong_moi_truong(self): self._a3("_a4_mt"); self._a3("_a4_mt_w", w=True); self._a3("_a4_mt_e", err=True)
    def test_khong_dong_ho(self): self._a3("_a4_dh"); self._a3("_a4_dh_w", w=True); self._a3("_a4_dh_e", err=True)
    def test_khong_tien_trinh(self): self._a3("_a4_tt"); self._a3("_a4_tt_e", err=True)
    def test_khong_ro_ri_khi_nap(self): self.ns = self.nap(); self._a3("_a4_rr"); self._a3("_a4_rr_e", err=True)

"""Nghiệm thu A4, F1, F2 của ops/tool_manager/ke_hoach.py (wp2075 r2); nạp cô lập, chỉ stdlib."""
import ast, builtins, contextlib, copy, datetime, functools, hashlib, importlib.util, json, math, os
import pathlib, socket, subprocess, sys, time, types, unicodedata, unittest.mock
LENH, C1_LENH, C1_TEST = (pathlib.Path(__file__).resolve().with_name(t) for t in ("ke_hoach.py", "kiem_ke.py", "test_kiem_ke.py"))
_S1 = importlib.util.spec_from_file_location("_tl_c1_test_guard", C1_TEST)
_C1T = importlib.util.module_from_spec(_S1); _S1.loader.exec_module(_C1T)
BiChan, _anh_he, _khoi_phuc_he, qs, dm = _C1T.BiChan, _C1T._anh_he, _C1T._khoi_phuc_he, _C1T.qs, _C1T.dm
class ChotDo(AssertionError): """Tín hiệu chốt đỏ riêng: A5 chỉ tính mutant chết bởi ChotDo."""
_SubStr, _SubInt, _SubList, _SubDict, _SubBytes = (type(f"_Sub{t.__name__.title()}", (t,), {}) for t in (str, int, list, dict, bytes))
_CHO_PHEP_MOD, _CAM_TEN = frozenset(("hashlib", "json", "unicodedata")), frozenset(("__import__", "importlib", "time", "datetime"))
_CHAN_GIO = tuple((time, t, f"time.{t}") for t in ("time", "time_ns", "monotonic", "monotonic_ns", "perf_counter", "gmtime", "localtime"))
class _ChanDT:
    def __init__(self, dem, goc): self._d, self._g = dem, goc
    def _b(self, op): n = f"{self._g}.{op}"; self._d[n] += 1; raise BiChan(n)
    def __call__(self, *_a, **_k): self._b("call")
    def __getattr__(self, op):
        if op.startswith("__") and op.endswith("__"): raise AttributeError(op)
        return lambda *_a, **_k: self._b(op)
@contextlib.contextmanager
def bo_chan():
    with _C1T.bo_chan() as dem, contextlib.ExitStack() as ngan:
        def chan(ten, *_a, **_k): dem[ten] += 1; raise BiChan(ten)
        for chu, thuoc, ten in _CHAN_GIO: ngan.enter_context(unittest.mock.patch.object(chu, thuoc, functools.partial(chan, ten)))
        for ten in ("datetime", "date"): ngan.enter_context(unittest.mock.patch.object(datetime, ten, _ChanDT(dem, f"datetime.{ten}")))
        yield dem
def _cb(x): return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
def _hb(b): return hashlib.sha256(b).hexdigest()
_ = (_hb(b""), _cb({"a": 1}), unicodedata.normalize("NFC", "a"))
TAO, TTL, BAY, _MAX64, _RONG_ND, _RONG_MA, _MV = 1700000000, 600, 1700000001, (1 << 63) - 1, b"{}", _hb(b"{}"), object()
_H1 = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
_H2 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
_H3 = "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
VANG_ND = (
    f'{{"het_han":1700000600,"muc":[{{"approved_version":"1.7.7","dich":"bin/actionlint","goi_sha256":"{_H3}","key":"actionlint","kiem_ke_sha256":"{_H1}",'
    f'"latest_released":"1.8.0","nguon_sha256":"{_H2}","status":"update_available","thao_tac":"update","verified":true,"watch_stale":false}},'
    f'{{"approved_version":"6.0.5","dich":"đích/PyYAML","goi_sha256":"{_H2}","key":"công-cụ","kiem_ke_sha256":"{_H3}","latest_released":"6.0.5","nguon_sha256":"{_H1}",'
    '"status":"ok","thao_tac":"register","verified":true,"watch_stale":false}],"nen":"linux","schema":"ke_hoach.v1","tao_luc":1700000000}'
).encode("utf-8")
VANG_MA = hashlib.sha256(VANG_ND).hexdigest()
def mc(key="g", thao_tac="register", dich=None, av="1", lr=..., status=..., verified=True, watch_stale=False, kk=_H1, ng=_H2, goi=_H3, **them):
    lr = av if lr is ... else lr; st = ("ok" if av == lr else "update_available") if status is ... else status
    return {"key": key, "thao_tac": thao_tac, "dich": f"d/{key}" if dich is None else dich, "approved_version": av, "latest_released": lr,
            "status": st, "verified": verified, "watch_stale": watch_stale, "kiem_ke_sha256": kk, "nguon_sha256": ng, "goi_sha256": goi, **them}
def _chup(args): return tuple((_MV, bytes(x), x.format, x.shape, x.readonly) if isinstance(x, memoryview) else copy.deepcopy(x) for x in args)
def _mau_kiem(nen, muc, tao_luc, ttl, bay_gio=None):
    nd, ma, bg = _RONG_ND, _RONG_MA, BAY if bay_gio is None else bay_gio
    if all(isinstance(v, int) or (isinstance(v, float) and math.isfinite(v)) for v in (tao_luc, ttl)):
        hh = tao_luc + ttl
        if bay_gio is None:
            lo = max(0, int(tao_luc) if isinstance(tao_luc, int) else math.ceil(tao_luc))
            bg = lo + 1 if lo + 1 <= _MAX64 and lo + 1 < hh else min(_MAX64, lo)
        try: nd = _cb({"schema": "ke_hoach.v1", "nen": nen, "muc": muc, "tao_luc": tao_luc, "het_han": hh}); ma = _hb(nd)
        except (TypeError, ValueError, UnicodeEncodeError): pass
    return nd, ma, nen, muc, tao_luc, ttl, bg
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
        code, ns = compile(self.ma_bytes if ma is None else ma, str(LENH), "exec"), {"__name__": "_tl_ke_hoach_co_lap"}
        self._chay_chan(lambda: exec(code, ns)); return ns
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
        elif isinstance(a, float):
            self.assertTrue(math.isnan(b)) if math.isnan(a) else self.assertEqual((a, math.copysign(1.0, a)), (b, math.copysign(1.0, b)))
        else: self.assertEqual(a, b)
    def _goi(self, ten, *args):
        sao = _chup(args)
        try: kq = self._chay_chan(lambda: self.ns[ten](*args))
        except ValueError as e: self.fail(f"{ten} raised ValueError: {e}")
        self._so_sanh_sao(args, sao); return kq
    def _loi(self, ten, *args):
        fn, sao, bat = self.ns[ten], _chup(args), [None]
        def _g():
            try: fn(*args)
            except BiChan: raise
            except Exception as e: bat[0] = e
        self._chay_chan(_g); self._so_sanh_sao(args, sao); self.assertIs(type(bat[0]), ValueError, f"{ten}: {bat[0]!r}")
    def lap(self, nen, muc, tao_luc=TAO, ttl=TTL): return self._goi("lap_ke_hoach", nen, muc, tao_luc, ttl)
    def kiem(self, nd, ma, nen, muc, tao_luc=TAO, ttl=TTL, bay_gio=BAY): return self._goi("kiem_ke_hoach", nd, ma, nen, muc, tao_luc, ttl, bay_gio)
    def loi_lap(self, *args): self._loi("lap_ke_hoach", *args)
    def loi_kiem(self, *args): self._loi("kiem_ke_hoach", *args)
    def loi_ca_hai(self, nen, muc, tao_luc=TAO, ttl=TTL, bay_gio=None):
        self.loi_lap(nen, muc, tao_luc, ttl); self.loi_kiem(*_mau_kiem(nen, muc, tao_luc, ttl, bay_gio))
class A1(Goc):
    def test_co_ban(self):
        for nen, op in (("linux", "register"), ("windows", "repair")):
            m = [mc("PyYAML", op, "d/pyyaml", "6.0.5", "6.0.5")]; nd, ma = self.lap(nen, m)
            self.assertEqual((type(nd), type(ma), len(ma), nd.startswith(b"\xef\xbb\xbf"), nd.endswith(b"\n")), (bytes, str, 64, False, False))
            self.assertTrue(all(c in "0123456789abcdef" for c in ma)); self.assertEqual(self.lap(nen, m), (nd, ma)); self.assertIs(self.kiem(nd, ma, nen, m), nd)
        m4 = [mc("PyYAML", "register", "d/py", "6.0.5", "6.0.5"), mc("actionlint", "update", "d/al", "1.7.7", "1.8.0"),
              mc("công-cụ", "repair", "đích/tối-ưu", "2.0", "2.0"), mc("đích-4", "reinstall", "d/4", "3.0", "3.0")]
        for nen in ("linux", "windows"):
            nd, ma = self.lap(nen, m4); self.assertIn("công-cụ".encode("utf-8"), nd)
            self.assertEqual(json.loads(nd), {"schema": "ke_hoach.v1", "nen": nen, "muc": m4, "tao_luc": TAO, "het_han": TAO + TTL}); self.assertIs(self.kiem(nd, ma, nen, m4), nd)
    def test_tich_hop_c1(self):
        p0, code, c1_ns = list(sys.path), compile(C1_LENH.read_bytes(), str(C1_LENH), "exec"), {"__name__": "_tl_c1_co_lap"}
        self._chay_chan(lambda: exec(code, c1_ns)); self.assertEqual(sys.path, p0); kk = c1_ns["kiem_ke"]
        py = dm("PyYAML", "6.0.5", "6.0.5", catalog_pin=None, lock_pin="6.0.5", owner_source="ci_workflow", transitive_of=None, rationale="ci")
        al = dm("actionlint", "1.7.7", "1.8.0", status="update_available", catalog_pin="1.7.7", lock_pin="1.7.7", owner_source="ops/cong_cu.yaml", transitive_of=None, rationale="pin")
        cc, q = {"PyYAML": "pyyaml", "actionlint": "actionlint"}, [qs("/d1/actionlint", "1.7.7"), qs("/d2/actionlint", "1.7.6", managed=True), qs("/d1/pyyaml", "6.0.5")]
        r1, r2 = self._chay_chan(lambda: kk("linux", ["/d1", "/d2"], cc, q, [al, py])), self._chay_chan(lambda: kk("linux", ["/d2", "/d1"], cc, q, [al, py]))
        self.assertEqual(([r["key"] for r in r1], r1[1]["selected"]["path"], r2[1]["selected"]["path"]), (["PyYAML", "actionlint"], "/d1/actionlint", "/d2/actionlint"))
        def dung(rows): return [mc(r["key"], "update" if b["status"] == "update_available" else "register", f"bin/{r['key']}", b["approved_version"], b["latest_released"],
                                   b["status"], b["verified"], b["watch_stale"], kk=_hb(_cb(r)), ng=_hb(_cb({"id": r["key"], "ev": "run-1"})), goi=_hb(f"pkg-{r['key']}".encode())) for r, b in zip(rows, (py, al))]
        m1, m2 = dung(r1), dung(r2); self.assertNotEqual(m1[1]["kiem_ke_sha256"], m2[1]["kiem_ke_sha256"])
        nd, ma = self.lap("linux", m1); self.assertEqual(self.kiem(nd, ma, "linux", m1), nd)
        self.loi_kiem(nd, ma, "linux", m2, TAO, TTL, BAY); self.assertNotEqual(self.lap("linux", m2), (nd, ma))
    def test_vector_chuan(self):
        self.assertEqual((_hb(b""), _hb(b"abc")), (_H1, _H2))
        m_v = [mc("actionlint", "update", "bin/actionlint", "1.7.7", "1.8.0", "update_available", kk=_H1, ng=_H2, goi=_H3),
               mc("công-cụ", "register", "đích/PyYAML", "6.0.5", "6.0.5", "ok", kk=_H3, ng=_H1, goi=_H2)]
        m_dao = [dict(reversed(list(x.items()))) for x in m_v]
        for m in (m_v, m_dao): self.assertEqual(self.lap("linux", m), (VANG_ND, VANG_MA))
        self.assertEqual(self.kiem(VANG_ND, VANG_MA, "linux", m_dao), VANG_ND)
    def test_f1_chuan_hoa(self):
        x, y = "\u0390", "\u0399\u0308\u0301"
        for nen in ("linux", "windows"): self.loi_ca_hai(nen, [mc(x, dich="d1"), mc(y, dich="d2")])
        md = [mc("a", dich=x), mc("b", dich=y)]; self.loi_ca_hai("windows", md)
        nd, ma = self.lap("linux", md); self.assertEqual((self.kiem(nd, ma, "linux", md), [m["dich"] for m in json.loads(nd)["muc"]]), (nd, [x, y]))
        for nen in ("linux", "windows"):
            nd_x, ma_x = self.lap(nen, [mc(x, dich="d1")]); nd_y, ma_y = self.lap(nen, [mc(y, dich="d1")])
            self.assertEqual((json.loads(nd_x)["muc"][0]["key"], json.loads(nd_y)["muc"][0]["key"]), (x, y))
            self.assertIn(x.encode("utf-8"), nd_x); self.assertIn(y.encode("utf-8"), nd_y); self.assertNotEqual((nd_x, ma_x), (nd_y, ma_y))
            self.loi_kiem(nd_x, ma_x, nen, [mc(y, dich="d1")], TAO, TTL, BAY); self.loi_kiem(nd_y, ma_y, nen, [mc(x, dich="d1")], TAO, TTL, BAY)
    def test_f2_trang_thai(self):
        for lr, ws, st in ((None, True, "stale"), (None, False, "stale"), ("1", False, "update_available"), ("2", False, "ok"), (None, False, "ok"), (None, False, "update_available")):
            self.loi_ca_hai("linux", [mc("g", av="1", lr=lr, watch_stale=ws, status=st)])
        self.loi_ca_hai("linux", [mc("g", av="1.0-RC1", lr="1.0-rc1", status="ok")])
        for m in ([mc("g", av="1.0-RC1", lr="1.0-rc1", status="update_available")], [mc("g", av="1", lr="1", status="ok")]): nd, ma = self.lap("linux", m); self.assertEqual(self.kiem(nd, ma, "linux", m), nd)
        m2, m3 = [mc("g", av="1", lr="2", status="update_available")], [mc("g", av="1", lr="3", status="update_available")]
        nd2, ma2 = self.lap("linux", m2); nd3, ma3 = self.lap("linux", m3); self.assertEqual((self.kiem(nd2, ma2, "linux", m2), self.kiem(nd3, ma3, "linux", m3)), (nd2, nd3))
        j2, j3 = json.loads(nd2)["muc"][0], json.loads(nd3)["muc"][0]
        self.assertEqual((j2["approved_version"], j2["latest_released"], j3["approved_version"], j3["latest_released"]), ("1", "2", "1", "3"))
        self.assertNotEqual((nd2, ma2), (nd3, ma3)); self.loi_kiem(nd2, ma2, "linux", m3, TAO, TTL, BAY)
class A2(Goc):
    def test_kiem_ma(self):
        m1, m2 = [mc("a", dich="da")], [mc("b", dich="db")]
        nd1, ma1 = self.lap("linux", m1); nd2, _ = self.lap("linux", m2); nd3, _ = self.lap("linux", m1, TAO, TTL + 1); ma_sai = ma1[:-1] + ("0" if ma1[-1] != "0" else "1")
        for args in ((nd1, ma_sai, "linux", m1, TAO, TTL, BAY), (nd2, ma1, "linux", m2, TAO, TTL, BAY), (nd3, ma1, "linux", m1, TAO, TTL + 1, BAY)): self.loi_kiem(*args)
    def test_so_bytes(self):
        m = [mc("a", dich="da")]; nd, ma = self.lap("linux", m)
        for sai in (nd.replace(b":", b": ", 1), b"\xef\xbb\xbf" + nd, nd + b"\n", b'{"x":1,' + nd[1:], nd.replace(b'"linux"', b'"linuy"'), b"", b"{bad", b"\xff\xfe"): self.loi_kiem(sai, ma, "linux", m, TAO, TTL, BAY)
    def test_bien_thoi_gian(self):
        m = [mc("a", dich="da")]; nd, ma = self.lap("linux", m, 1000, 60)
        for bg in (999, 1060, 1061, -1, 1 << 63, True, False, 1000.0, "1000", None, _SubInt(1000)): self.loi_kiem(nd, ma, "linux", m, 1000, 60, bg)
        for bg in (1000, 1059): self.assertEqual(self.kiem(nd, ma, "linux", m, 1000, 60, bg), nd)
        nd0, ma0 = self.lap("linux", m, 0, 1); nd10, ma10 = self.lap("linux", m, 0, 10); self.assertEqual(self.kiem(nd0, ma0, "linux", m, 0, 1, 0), nd0)
        for bg in (-1, 1, True, False): self.loi_kiem(nd0, ma0, "linux", m, 0, 1, bg)
        for bg in (True, False): self.loi_kiem(nd10, ma10, "linux", m, 0, 10, bg)
    def test_ttl_va_tran(self):
        m, mx = [mc("a", dich="da")], _MAX64
        self.lap("linux", m, TAO, 1); nd, ma = self.lap("linux", m, TAO, 3600); self.assertEqual(self.kiem(nd, ma, "linux", m, TAO, 3600, BAY), nd); self.loi_kiem(nd, ma, "linux", m, TAO, 3601, BAY); nd_m, ma_m = self.lap("linux", m, mx - 1, 1); self.loi_kiem(nd_m, ma_m, "linux", m, mx, 1, mx - 1)
        for t, d in ((0, 1), (mx - 1, 1), (mx - 3600, 3600)): self.lap("linux", m, t, d)
        for sai in (0, -1, 3601, 1.0, True, False, "60", None, _SubInt(60)): self.loi_ca_hai("linux", m, TAO, sai)
        for t, d in ((mx, 1), (mx - 3599, 3600), *((sai, TTL) for sai in (-1, 1 << 63, True, False, 0.0, "0", None, _SubInt(0)))): self.loi_ca_hai("linux", m, t, d)
    def test_actionlint(self):
        for k in ("actionlint", "Actionlint"):
            for lr, st in (("1.7.7", "ok"), ("1.8.0", "update_available")): m = [mc(k, dich="d/al", av="1.7.7", lr=lr, status=st)]; nd, ma = self.lap("linux", m); self.assertEqual(self.kiem(nd, ma, "linux", m), nd); self.loi_kiem(nd, ma, "linux", [mc(k, dich="d/al", av="1.7.8", lr=lr, status=st)], TAO, TTL, BAY)
        for k in ("actionlint", "Actionlint", "ACTIONLINT"):
            for av, lr, st, nen in (("1.7.8", "1.7.8", "ok", "linux"), ("1.7.8", "1.7.7", "update_available", "windows"), ("1.7.7-rc1", "1.7.7", "update_available", "linux")): self.loi_ca_hai(nen, [mc(k, dich="d/al", av=av, lr=lr, status=st)])
    def test_nguon_cu(self): self.loi_ca_hai("linux", [mc("a", dich="da", watch_stale=True)]); self.loi_ca_hai("windows", [mc("a", dich="da", watch_stale=True)])
    def test_verified(self): self.loi_ca_hai("linux", [mc("a", dich="da", verified=False)]); self.loi_ca_hai("windows", [mc("a", dich="da", verified=False)])
    def test_thu_tu_muc(self):
        a, b = mc("a", dich="da"), mc("b", dich="db"); nd1, ma1 = self.lap("linux", [a, b]); nd2, ma2 = self.lap("linux", [b, a])
        self.assertNotEqual((nd1, ma1), (nd2, ma2)); self.assertEqual([x["key"] for x in json.loads(nd2)["muc"]], ["b", "a"])
        self.assertEqual(self.kiem(nd2, ma2, "linux", [b, a]), nd2); self.loi_kiem(nd1, ma1, "linux", [b, a], TAO, TTL, BAY)
        dao = [dict(reversed(list(x.items()))) for x in (a, b)]; self.assertEqual(self.lap("linux", dao), (nd1, ma1)); self.assertEqual(self.kiem(nd1, ma1, "linux", dao), nd1)
    def test_trung_key_va_dich(self):
        for nen in ("linux", "windows"):
            for x, y in (("a", "a"), ("a", "A"), ("\u00e9", "e\u0301"), ("\u00df", "SS")): self.loi_ca_hai(nen, [mc(x, dich="d1"), mc(y, dich="d2")])
            self.loi_ca_hai(nen, [mc("a", dich="d1"), mc("b", dich="d1")])
        for d1, d2 in (("d1", "D1"), ("\u00e9", "e\u0301")):
            md = [mc("a", dich=d1), mc("b", dich=d2)]; self.loi_ca_hai("windows", md); nd, ma = self.lap("linux", md); self.assertEqual(self.kiem(nd, ma, "linux", md), nd)
    def test_troi_xac_nhan(self):
        a, b = mc("a", "register", "da", "1", "1", "ok", kk=_H1, ng=_H2, goi=_H3), mc("b", "update", "db", "1", "2", "update_available", kk=_H2, ng=_H3, goi=_H1)
        c = mc("c", "repair", "dc", "1", "1", "ok"); nd, ma = self.lap("linux", [a, b])
        for nen in ("windows", "Linux", "LINUX", " linux", "linux ", "linux\n", "\u00a0linux", _SubStr("linux"), b"linux", "", None): self.loi_kiem(nd, ma, nen, [a, b], TAO, TTL, BAY)
        for muc in ([a, b, c], [a], [b, a], (a, b), _SubList([a, b]), [_SubDict(a), b], [{**a, "extra": "1"}, b], [{_SubStr("key") if k == "key" else k: v for k, v in a.items()}, b], [a, b, {**a, "dich": "dc"}],
                    [a, b, {**c, "dich": "da"}], *([{x: v for x, v in a.items() if x != k}, b] for k in a), [a, {x: v for x, v in b.items() if x != "status"}]): self.loi_kiem(nd, ma, "linux", muc, TAO, TTL, BAY)
        for t, d, g in (*((x, TTL, BAY) for x in (TAO + 1, str(TAO), f" {TAO} ", f"+{TAO}", float(TAO), _SubInt(TAO), None)), *((TAO, x, BAY) for x in (TTL + 1, str(TTL), f" {TTL} ", f"+{TTL}", float(TTL), _SubInt(TTL), None)), *((TAO, TTL, x) for x in (str(BAY), f" {BAY} ", f"+{BAY}", float(BAY), _SubInt(BAY), None))): self.loi_kiem(nd, ma, "linux", [a, b], t, d, g)
        for m_s in (" " + ma, ma + " ", ma + "\n", ma + "\x00", f"0x{ma}", f"sha256:{ma}", _SubStr(ma), ma.encode(), bytes.fromhex(ma), *((ma.upper(),) if ma != ma.upper() else ())): self.loi_kiem(nd, m_s, "linux", [a, b], TAO, TTL, BAY)
        for sua in ({"key": "a2"}, {"thao_tac": "repair"}, {"dich": "da2"}, {"approved_version": "2"}, {"latest_released": "2"}, {"status": "update_available"}, {"verified": False}, {"watch_stale": True}, {"approved_version": "2", "latest_released": "2"}, {"latest_released": "2", "status": "update_available"},
                    {"kiem_ke_sha256": _H3}, {"nguon_sha256": _H3}, {"goi_sha256": _H1}, {"status": "stale"}, {"status": 1}, {"approved_version": 1}, {"latest_released": 1}, *({"verified": x} for x in (1, "true", "True", "1", None, 0, _SubInt(1))), *({"watch_stale": x} for x in (0, "false", "False", "0", None, "", [], 1, _SubInt(0)))): self.loi_kiem(nd, ma, "linux", [{**a, **sua}, b], TAO, TTL, BAY)
        for tr, s in ((tr, s) for tr in ("key", "thao_tac", "dich", "approved_version", "latest_released", "status") for v in (a[tr],) for s in (" " + v, v + " ", v + "\n", "\u00a0" + v, v + "\x00", v + "\ud800", _SubStr(v), v.encode(), "", None, *((v.upper(),) if v != v.upper() else ()))): self.loi_kiem(nd, ma, "linux", [{**a, tr: s}, b], TAO, TTL, BAY)
        for tr, s in ((tr, s) for tr in ("kiem_ke_sha256", "nguon_sha256", "goi_sha256") for h in (a[tr],) for s in (h.upper(), " " + h, h + " ", h + "\n", h + "\x00", f"0x{h}", f"sha256:{h}", _SubStr(h), h.encode(), bytes.fromhex(h), "", None)): self.loi_kiem(nd, ma, "linux", [{**a, tr: s}, b], TAO, TTL, BAY)
        for sua in ({"approved_version": "3"}, {"approved_version": "2"}, {"latest_released": "3"}, {"latest_released": "1"}, {"status": "ok"}, {"verified": False}, {"verified": 1}, {"watch_stale": True}, {"watch_stale": 0},
                    *({"status": s} for s in ("UPDATE_AVAILABLE", " update_available", "update_available ", "update_available\n", "stale", "", None, 1, _SubStr("update_available"), b"update_available")), *({"approved_version": x} for x in (1, " 1", _SubStr("1"), None)), *({"latest_released": x} for x in (2, " 2", _SubStr("2"), None))): self.loi_kiem(nd, ma, "linux", [a, {**b, **sua}], TAO, TTL, BAY)
        nd0, ma0 = self.lap("linux", [a, b], 0, 1); nd1, ma1 = self.lap("linux", [a, b], 1, 1); w0 = mc("a", dich="\u00e9", av="1.0-rc1", lr="1.0-rc1"); nd_w, ma_w = self.lap("windows", [w0])
        for b_nd, b_ma, n_x, m_x, t, d, g in ((nd0, ma0, "linux", [a, b], False, 1, 0), (nd0, ma0, "linux", [a, b], 0, True, 0), (nd0, ma0, "linux", [a, b], 0, 1, False), (nd0, ma0, "linux", [a, b], -1, 1, 0), (nd0, ma0, "linux", [a, b], 0, 0, 0), (nd0, ma0, "linux", [a, b], 0, -1, 0), (nd1, ma1, "linux", [a, b], True, 1, 1), (nd1, ma1, "linux", [a, b], 1, True, 1), (nd1, ma1, "linux", [a, b], 1, 1, True),
                                              *((nd_w, ma_w, s, [w0], TAO, TTL, BAY) for s in ("Windows", " windows", "windows ", _SubStr("windows"))), *((nd_w, ma_w, "windows", [{**w0, **x}], TAO, TTL, BAY) for x in ({"dich": "e\u0301"}, {"dich": "\u00c9"}, {"approved_version": "1.0-RC1"}, {"latest_released": "1.0-RC1"}))): self.loi_kiem(b_nd, b_ma, n_x, m_x, t, d, g)
    def test_cau_truc_va_mien(self):
        m = mc("a", dich="da"); nd, ma = self.lap("linux", [m])
        for sai in ("Linux", "macos", "", None, 1, [], _SubStr("linux")): self.loi_ca_hai(sai, [m])
        for sai in ([], (), {}, None, "a", [1], [None], _SubList([m]), [_SubDict(m)]): self.loi_ca_hai("linux", sai)
        for k in m: m2 = dict(m); del m2[k]; self.loi_ca_hai("linux", [m2])
        for x in ({**m, "x": "1"}, {**m, "owner_source": "ci_workflow"}, {_SubStr("key") if k == "key" else k: v for k, v in m.items()}, {1 if k == "key" else k: v for k, v in m.items()}): self.loi_ca_hai("linux", [x])
        for s in ("", " a", "a ", "\u00a0a", "a\x00b", "a\nb", "a\tb", "a\x1fb", "a\ud800", None, 1, [], _SubStr("1")):
            for tr in ("key", "dich", "approved_version", "latest_released"): self.loi_ca_hai("linux", [{**m, tr: s}])
        for sai in ("install", "REGISTER", "", None, 1, [], _SubStr("register")): self.loi_ca_hai("linux", [{**m, "thao_tac": sai}])
        for sai in ("stale", "policy_violation", "unexplained", "unpinned_explained", "OK", "", None, 1, [], _SubStr("ok")): self.loi_ca_hai("linux", [{**m, "status": sai}])
        for sai in (1, 0, "true", None, []): self.loi_ca_hai("linux", [{**m, "verified": sai}]); self.loi_ca_hai("linux", [{**m, "watch_stale": sai}])
        for sai in ("a" * 63, "a" * 65, "A" * 64, "g" * 64, "\u0660" * 64, " " + "a" * 63, "a" * 63 + "\n", "", None, 1, b"a" * 64, _SubStr(ma), *((ma.upper(),) if ma != ma.upper() else ())):
            for tr in ("kiem_ke_sha256", "nguon_sha256", "goi_sha256"): self.loi_ca_hai("linux", [{**m, tr: sai}])
            self.loi_kiem(nd, sai, "linux", [m], TAO, TTL, BAY)
        for sai in (bytearray(nd), nd.decode(), None, 1, _SubBytes(nd), memoryview(nd), memoryview(bytearray(nd))): self.loi_kiem(sai, ma, "linux", [m], TAO, TTL, BAY)
class A3(Goc):
    def _kiem_ast(self, ma):
        for nut in ast.walk(ast.parse(ma, str(LENH))):
            if isinstance(nut, ast.Import):
                for a in nut.names: self.assertIn(a.name, _CHO_PHEP_MOD); self.assertNotIn(a.asname, _CAM_TEN)
            elif isinstance(nut, ast.ImportFrom):
                self.assertEqual(nut.level, 0); self.assertIn(nut.module, _CHO_PHEP_MOD)
                for a in nut.names: self.assertNotEqual(a.name, "*"); self.assertNotIn(a.name, _CAM_TEN); self.assertNotIn(a.asname, _CAM_TEN)
            elif isinstance(nut, (ast.Name, ast.Attribute, ast.Constant)):
                self.assertNotIn(getattr(nut, "id", getattr(nut, "attr", getattr(nut, "value", None))), _CAM_TEN)
    def test_ast_va_xuat(self):
        self._kiem_ast(self.ma_bytes)
        for mau in (b"import time\n", b"from datetime import datetime\n", b"import os\n", b"if False: __import__('os')\n", b"from builtins import __import__ as _x\n_m = _x('os')\n",
                    b"from builtins import *\n", b"import importlib as _i\n", b"from hashlib import *\n", b"from . import kiem_ke\n", b"from json import dumps as time\n"): self.assertRaises(ChotDo, self._kiem_ast, mau)
        self.assertEqual(({k for k in self.ns if not k.startswith("_")}, self.ns.get("__all__"), callable(self.ns["lap_ke_hoach"]), callable(self.ns["kiem_ke_hoach"])),
                         ({"lap_ke_hoach", "kiem_ke_hoach"}, ["lap_ke_hoach", "kiem_ke_hoach"], True, True))
    def test_doi_chung_bo_chan_va_identity(self):
        cg = _C1T._CHAN_GOI
        goi = [*((lambda c=c, t=t: getattr(c, t)("_tl_k"), n) for c, t, n in cg[:4] + cg[5:7] + (cg[8], cg[13], cg[14])),
               (lambda: os.open("_tl_k", 0), "os.open"), (lambda: os.access("_tl_k", 0), "os.access"), (lambda: socket.socket(), "socket.socket"),
               (lambda: socket.create_connection(("tl.invalid", 9)), "socket.create_connection"), (lambda: socket.getaddrinfo("tl.invalid", 9), "socket.getaddrinfo"),
               (lambda: subprocess.Popen(["tl-x"]), "subprocess.Popen"), (lambda: subprocess.run(["tl-x"]), "subprocess.Popen"),
               (lambda: os.putenv("_TL_X", "1"), "os.putenv"), (lambda: os.unsetenv("_TL_X"), "os.unsetenv"),
               (lambda: os.environ["PATH"], "os.environ.get"), (lambda: os.environ.get("PATH"), "os.environ.get"),
               (lambda: "PATH" in os.environ, "os.environ.in"), (lambda: os.environ.__setitem__("_TL_X", "1"), "os.environ.set"),
               *((lambda c=c, t=t: getattr(c, t)(), n) for c, t, n in _CHAN_GIO),
               (lambda: datetime.datetime.now(), "datetime.datetime.now"), (lambda: datetime.datetime.fromtimestamp(0), "datetime.datetime.fromtimestamp"),
               (lambda: datetime.date.today(), "datetime.date.today"), (lambda: datetime.datetime(2026, 1, 1), "datetime.datetime.call")]
        goc = (builtins.open, os.environ, subprocess.Popen, time.time, datetime.datetime, datetime.date)
        for ham, ten in goi:
            with bo_chan() as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1})
        with self.assertRaises(RuntimeError), bo_chan(): raise RuntimeError("thu")
        for a, b in zip((builtins.open, os.environ, subprocess.Popen, time.time, datetime.datetime, datetime.date), goc): self.assertIs(a, b)
        ten_gia, truoc_goc = "_tl_doi_chung_kh", _anh_he()
        try:
            sys.modules[ten_gia] = types.ModuleType(ten_gia); truoc = _anh_he()
            sys.modules[ten_gia] = types.ModuleType(ten_gia); self.assertRaises(ChotDo, self.kiem_anh_he, truoc)
            sys.path.append("_tl_doi_chung_kh_p"); self.assertRaises(ChotDo, self.kiem_anh_he, truoc)
        finally: _khoi_phuc_he(truoc_goc)
        self.kiem_anh_he(truoc_goc)
    def _a3(self, k, w=False, err=False):
        nen = "windows" if w else "linux"
        if err: self.loi_ca_hai(nen, [mc(k, dich=f"d/{k}", thao_tac="sai")])
        else: m = [mc(k, dich=f"d/{k}")]; nd, ma = self.lap(nen, m); self.assertEqual(self.kiem(nd, ma, nen, m), nd)
    def test_khong_sua_dau_vao(self):
        self._a3("_a4_sdv"); self._a3("_a4_sdv_w", w=True); self._a3("_a4_sdv_e", err=True)
        mv = memoryview(bytearray(b"ab")); anh = _chup((mv,)); mv.release()
        for a, b in (([{"v": True}], [{"v": 1}]), ({"b": 2, "a": 1}, {"a": 1, "b": 2}), ((mv,), anh)): self.assertRaises(ChotDo, self._so_sanh_sao, a, b)
    def test_khong_moi_truong(self): self._a3("_a4_mt"); self._a3("_a4_mt_w", w=True); self._a3("_a4_mt_e", err=True)
    def test_khong_dong_ho(self): self._a3("_a4_dh"); self._a3("_a4_dh_w", w=True); self._a3("_a4_dh_e", err=True)
    def test_khong_io(self): self._a3("_a4_io"); self._a3("_a4_io_w", w=True); self._a3("_a4_io_e", err=True)
    def test_khong_tien_trinh(self): self._a3("_a4_tt"); self._a3("_a4_tt_e", err=True)
    def test_khong_ro_ri_khi_nap(self): self.ns = self.nap(); self._a3("_a4_rr"); self._a3("_a4_rr_e", err=True)

"""Nghiệm thu A1–A4 của ops/tool_manager/danh_muc_khoa.py (wp1872 r2); chỉ ghi trong thư mục tạm.

Bộ chặn mạng/tiến trình, tín hiệu `ChotDo` và fixture bản kê lấy từ test_doi_chieu.py cùng thư mục."""
import builtins, collections, concurrent.futures, contextlib, functools, importlib.util, io, json, os, re
import subprocess, sys, tempfile, types, unicodedata, unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

import yaml

OPS = Path(__file__).resolve().parents[1]
LENH = OPS / "tool_manager" / "danh_muc_khoa.py"
def nap(ten="danh_muc_khoa_thu", tep=LENH):
    """Nạp bản riêng theo VỊ TRÍ tệp: gọi unittest từ thư mục nào cũng được, không đụng sys.path hay sys.modules."""
    spec = importlib.util.spec_from_file_location(ten, tep)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
PHA_A = nap("_tl_test_doi_chieu", Path(__file__).resolve().with_name("test_doi_chieu.py"))
CHAN, CUOI, LOI, BiChan, ChotDo, bo_chan, ke, muc = (getattr(PHA_A, t) for t in "CHAN CUOI LOI BiChan ChotDo bo_chan ke muc".split())
CK, CI, REQ = "ops/cong_cu.yaml", "ci_workflow", "requirements.txt"
PV, UN, ST, UP, UE, OK = "policy_violation unexplained stale update_available unpinned_explained ok".split()
TUAN, VET = 604800, ("st_mode", "st_dev", "st_ino", "st_size", "st_mtime_ns")

def lui(giay): return (datetime(2026, 12, 24) - timedelta(seconds=giay)).strftime("%Y-%m-%dT%H:%M:%SZ")
NAY = lui(0)
def kh(ten, pin="1", **them):
    """Một mục lock đúng luật: bản ghim là bản đã duyệt và đã kiểm; chưa ghim thì chưa duyệt."""
    return {"key": ten, "owner_source": CK, "pin": pin, "approved_version": pin, "verified": pin is not None,
            "evidence_ref": pin and "run-1", "transitive_of": None, "rationale": None, **them}
def td(ten, moi="1", giay=0, **them): return {"key": ten, "latest_released": moi, "checked_at_utc": lui(giay), **them}
def bk(cat): return ke(*(muc(json.dumps(t, ensure_ascii=False), json.dumps(p, ensure_ascii=False)) for t, p in cat.items()))
def js(**d): return json.dumps({"schema_version": 1, **d}, ensure_ascii=False)
def lk(*m, **goc): return js(**{"entries": m, **goc})
def wt(*m, **goc): return js(**{"checked_at_utc": NAY, "sources": m, **goc})
def chuan(s): return unicodedata.normalize("NFC", unicodedata.normalize("NFC", s).casefold())
def tim(ds, ten): return next((m for m in ds if chuan(m["key"]) == chuan(ten)), {})
KE, LK, WT = bk({"a": "1"}), lk(kh("a")), wt(td("a"))

# Mỗi lượt chạy vẫn exec mã mới; chỉ phép compile THUẦN theo (byte nguồn, đường dẫn) được nhớ, kẻo A4 chậm gấp đôi.
BIEN_DICH = functools.lru_cache(None)(functools.partial(compile, mode="exec", dont_inherit=True))

class Goc(unittest.TestCase):
    failureException = ChotDo
    def setUp(self):
        self.enterContext(mock.patch("importlib.machinery.SourceFileLoader.source_to_code", lambda _s, nd, p, **_k: BIEN_DICH(nd, p)))
        self.tam = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.tep = [self.tam / t for t in ("ke.yaml", "lock.json", "watch.json")]
        self.ghi()
    def ghi(self, *nd):
        for tep, x in zip(self.tep, nd + (KE, LK, WT)[len(nd):]): tep.write_bytes(x if isinstance(x, bytes) else x.encode("utf-8"))
    def doi_so(self, nay=NAY):
        return [x for c, t in zip(("--catalog", "--lock", "--watch", "--now-utc"), (*self.tep, nay)) for x in (c, str(t))]
    def chay(self, *doi_so, mod=None):
        """Gọi main trong tiến trình, LUÔN dưới bộ chặn; ngoại lệ thoát ra tương ứng rc=1 của CLI."""
        ra, err = io.TextIOWrapper(io.BytesIO(), encoding="cp1258"), io.StringIO()
        def nen(): return builtins.open, list(sys.path), dict(os.environ), {  # stdlib nạp lần đầu là hợp lệ, tên khác là rò rỉ
            t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}
        truoc = nen()
        with bo_chan() as self.dem, contextlib.redirect_stdout(ra), contextlib.redirect_stderr(err):
            try: ma = (mod or nap()).main(list(doi_so) or self.doi_so())
            except (Exception, SystemExit) as e: ma = f"1:{type(e).__name__}"
        self.assertEqual(nen(), truoc)
        ra.flush()  # thiếu dòng này thì mọi print()/help ra stdout đều vô hình
        return ma, ra.buffer.getvalue(), err.getvalue()
    def hop(self, cat, khoa, nguon, ma, tt, cu=(), giay=0, nd=None):
        """So nguyên byte. `tt` = {tên hiển thị: trạng thái} đúng thứ tự hàng; `cu` = tên có mục đã quá hạn."""
        hang = []
        for t, s in tt.items():
            m, w = tim(khoa, t), tim(nguon, t)
            hang.append({"key": t, "status": s, "catalog_pin": cat.get(t), "lock_pin": m.get("pin"), "watch_stale": t in cu or not w,
                         "latest_released": w.get("latest_released"), **{c: m.get(c) for c in (
                             "approved_version", "owner_source", "rationale", "transitive_of", "verified")}})
        dung = {"now_utc": NAY, "rows": hang, "schema_version": 1, "watch_file_stale": giay > TUAN}
        dung = json.dumps(dung, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        self.ghi(nd or bk(cat), lk(*khoa), wt(*nguon, checked_at_utc=lui(giay)))
        self.assertEqual(self.chay(), (ma, dung.encode(), ""))
    def hong(self, *nd):
        self.ghi(*nd)
        self.assertEqual(self.chay(), LOI, nd)

class A1(Goc):
    def test_tung_trang_thai(self):
        vang = ('{"now_utc":"2026-12-24T00:00:00Z","rows":[{"approved_version":"1","catalog_pin":"1","key":"a","latest_released":"1",'
                '"lock_pin":"1","owner_source":"ops/cong_cu.yaml","rationale":null,"status":"ok","transitive_of":null,"verified":true,'
                '"watch_stale":false}],"schema_version":1,"watch_file_stale":false}\n')
        self.assertEqual(self.chay(), (0, vang.encode(), ""))
        a, gt = {"a": "1"}, {"rationale": f"lý do {CUOI}"}
        self.hop(a, [kh("a", "2")], [td("a")], 2, {"a": PV})
        self.hop(a, [], [td("a")], 2, {"a": UN})
        self.hop(a, [kh("a"), kh("B", owner_source=REQ, **gt)], [td("a"), td("b")], 0, {"a": OK, "B": OK})
        self.hop(a, [kh("a")], [td("a"), td("Z")], 2, {"a": OK, "Z": UN})  # chỉ có trong theo dõi nguồn
        self.hop(a, [kh("a")], [td("a", giay=TUAN + 1)], 3, {"a": ST}, cu="a")
        self.hop(a, [kh("a", **gt)], [td("a", "2")], 0, {"a": UP})  # bản đã duyệt vẫn là "1"
        self.hop({"a": None}, [kh("a", None, **gt)], [td("a", "2")], 0, {"a": UE})
    def test_uu_tien(self):
        cat = {"f": "1", "E": None, "d": None, "c": "1", "b": "1", "\u00e9": "1"}
        khoa = [kh("f"), kh("E", None, rationale="r"), kh("d", None, approved_version="1", verified=True, evidence_ref="x",
                rationale="r"), kh("c", rationale="r"), kh("\u00e9", owner_source=CI)]
        nguon = [td("f"), td("e"), td("d", "2"), td("c", "2", TUAN + 1), td("\u00e9", "2", TUAN + 1)]
        tt = {"b": UN, "c": ST, "d": UP, "E": UE, "f": OK, "\u00e9": PV}
        for b in (1, -1):  # đảo thứ tự cả ba đầu vào vẫn cùng byte
            self.hop(dict(list(cat.items())[::b]), khoa[::b], nguon[::b], 2, tt, cu=("c", "\u00e9"))
        del cat["b"], cat["\u00e9"], tt["b"], tt["\u00e9"]
        self.hop(cat, khoa[:-1], nguon[:-1], 3, tt, cu="c")
    def test_actionlint(self):
        al, w = "actionlint", [td("actionlint", "1.7.7")]
        self.hop({al: "1.7.7"}, [kh(al, "1.7.7")], w, 0, {al: OK})
        for sai in ("1.7.8", "1.7.7-rc1", None):
            self.hop({al: sai}, [kh(al, sai)], [td(al, sai)], 2, {al: PV})
            self.hop({al: sai}, [], w, 2, {al: PV})
            for m in (kh(al, sai), kh(al, "1.7.7", approved_version=sai, verified=bool(sai))): self.hop({al: "1.7.7"}, [m], w, 2, {al: PV})
        self.hop({"a": "1"}, [kh("a")], [td("a"), *w], 2, {"a": OK, al: UN})  # chỉ có trong theo dõi nguồn
        for chu in (CI, CK):  # vắng bản kê: không chủ sở hữu nào hợp lệ
            self.hop({"a": "1"}, [kh("a"), kh(al, "1.7.7", owner_source=chu, rationale="r")], [td("a"), *w], 2, {"a": OK, al: PV})
    def test_mot_chu_so_huu(self):
        for ten, pin, m in (("jsonschema", "4", kh("jsonschema", "4", owner_source=CI, rationale="r")),
                            ("jsonschema", "4", kh("jsonschema", "5", rationale="r")), ("PyYAML", None, kh("PyYAML", "6", rationale="r")),
                            ("a", "1", kh("a", verified=False)), ("a", None, kh("a", None, approved_version="1", rationale="r")),
                            ("a", "1", kh("a", approved_version="1-rc1", rationale="r")), ("a", "1-RC1", kh("a", "1-rc1", rationale="r")),
                            ("a", "1-RC1", kh("a", "1-RC1", approved_version="1-rc1", rationale="r")),
                            ("a", "1", kh("a", approved_version=None, verified=False, rationale="r"))):
            self.hop({ten: pin}, [m], [td(ten, m["approved_version"])], 2, {ten: PV})
        for pin in ("1", None):  # `ruff` không có trong bản kê mà nhận bản kê là chủ
            self.hop({"a": "1"}, [kh("a"), kh("ruff", pin, rationale="r")], [td("a"), td("ruff")], 2, {"a": OK, "ruff": PV})
        self.hop({"PyYAML": None}, [kh("pyyaml", "6", owner_source=CI, rationale="r")], [td("pyyaml", "6")], 0, {"PyYAML": OK})
    def test_giai_trinh(self):
        cha = [kh("p")]
        for cat, m, w, sau in (({"a": None}, kh("a", None), td("a"), UE), ({"a": None}, kh("a", owner_source=CI), td("a"), OK),
                               ({"a": "1"}, kh("a", transitive_of="p"), td("a"), OK), ({"a": "1"}, kh("a"), td("a", "2"), UP),
                               ({"a": "1-RC1"}, kh("a", "1-RC1"), td("a", "1-rc1"), UP), ({}, kh("a", owner_source=REQ), td("a"), OK), ({"a": None}, kh("a", None), td("a", None), ST)):
            for ly_do, ma, s in ((None, 2, UN), ("r", 3 if sau == ST else 0, sau)):
                self.hop({**cat, "p": "1"}, [{**m, "rationale": ly_do}, *cha], [w, td("p")], ma, {"a": s, "p": OK})
    def test_bac_cau(self):
        cat, r = dict.fromkeys("abcd", "1"), {"rationale": "r"}
        dag = [kh("a"), kh("b", transitive_of="A", **r), kh("c", transitive_of="B", **r), kh("d", transitive_of="a", **r)]
        for b in (1, -1): self.hop(cat, dag[::b], [td(t) for t in cat], 0, dict.fromkeys("abcd", OK))
        for them in ([], [td("ma")]):  # đích vắng hẳn, hoặc chỉ có trong theo dõi nguồn
            self.hop({"a": "1"}, [kh("a", transitive_of="ma", **r)], [td("a"), *them], 2, {"a": PV, **{w["key"]: UN for w in them}})
        self.hop({"a": "1", "b": "1"}, [kh("a", transitive_of="b", **r)], [td("a"), td("b")], 2, {"a": OK, "b": UN})
    def test_han_bay_ngay(self):
        a, k = {"a": "1"}, [kh("a")]
        self.hop(a, k, [td("a", giay=TUAN)], 0, {"a": OK}, giay=TUAN)
        for goc in (TUAN, TUAN + 1): self.hop(a, k, [td("a", giay=TUAN + 1)], 3, {"a": ST}, cu="a", giay=goc)
        self.hop(a, k, [td("a", None)], 3, {"a": ST})  # còn tươi nhưng nguồn không kết luận được
        self.hop(a, k, [], 3, {"a": ST})
        self.hop(a, [], [], 2, {"a": UN})

class A2(Goc):
    def test_doi_so(self):
        a = self.doi_so()
        for sai in (["-h"], ["--help"], a[:-2], a[2:], a[:-1], a + ["x"], a + ["--x", "1"], ["--cat", *a[1:]]):
            self.assertEqual(self.chay(*sai), LOI, sai)
    def test_thoi_diem(self):
        sai = ("", "2026-12-24", "2026-12-24T00:00:00", "2026-12-24 00:00:00Z", "2026-02-30T00:00:00Z", "2026-13-01T00:00:00Z",
               "2026-12-23T00:00:60Z", "2026-12-23T24:00:00Z", "2026-12-24T00:00:00+07:00", "2026-12-24T00:00:00.0Z",
               NAY + "\n", " " + NAY, NAY.lower(), NAY[:-1] + "z", "\u0662" + NAY[1:])
        for s in sai:
            self.assertEqual(self.chay(*self.doi_so(s)), LOI, s)
            self.hong(KE, LK, wt(td("a"), checked_at_utc=s)); self.hong(KE, LK, wt(td("a", checked_at_utc=s))); self.ghi()
        for s in (None, 1, [NAY]): self.hong(KE, LK, wt(checked_at_utc=s)); self.hong(KE, LK, wt(td("a", checked_at_utc=s)))
        self.hong(KE, LK, wt(checked_at_utc=lui(-1)))  # đóng gói sau now_utc
        self.hong(KE, LK, wt(td("a", giay=0), checked_at_utc=lui(1)))  # mục sau mốc đóng gói
    def test_luoc_do(self):
        thieu_l, thieu_w = kh("a"), td("a")
        del thieu_l["rationale"], thieu_w["latest_released"]
        for v in (True, 1.0, 2, "1", None): self.hong(KE, lk(kh("a"), schema_version=v)); self.hong(KE, LK, wt(td("a"), schema_version=v))
        for l in ("[]", "1", "", "{", js(), lk(x=1), *(lk(entries=v) for v in ({}, None, "a")), *(lk(m) for m in (1, [], {}, thieu_l, kh("a", x=1))),
                  *(lk({**kh("a"), t: v}) for t, vs in {
                      "key": ("", " a", 1, None), "owner_source": ("ci", None, [], "requirements.txt "), "pin": ("", "1 ", 1, []),
                      "approved_version": (" 1", 1, None), "verified": (1, 0, None, "true"), "evidence_ref": (None, "", 1),
                      "transitive_of": ("", 1, "a "), "rationale": ("", " r", 1)}.items() for v in vs)): self.hong(KE, l)
        for w in ("[]", "{", js(checked_at_utc=NAY), js(sources=[]), wt(x=1), *(wt(sources=v) for v in ({}, None)), *(wt(m) for m in (1, {}, thieu_w,
                  td("a", x=1), td(""), td("a "), td(None), td("a", ""), td("a", " 2"), td("a", 2)))): self.hong(KE, LK, w)
    def test_trung_ten(self):
        for x, y in (("a", "a"), ("a", "A"), ("\u00e9", "e\u0301"), ("\u00df", "SS"), ("\u0390", "\u0399\u0308\u0301")):
            self.hong(KE, lk(kh(x), kh(y))); self.hong(KE, LK, wt(td(x), td(y)))
    def test_chu_trinh(self):
        for cap in (["aA"], ["ab", "ba"], ["ab", "bc", "ca"], ["da", "ab", "ba"], ["\u00e9\u00c9"]):
            m = [kh(x, transitive_of=y, rationale="r") for x, y in cap]
            for b in (1, -1): self.hong(KE, lk(*m[::b]))
    def test_noi_day(self):
        for i, nd in enumerate((KE, LK, WT)):
            def thay(x): return [x if j == i else y for j, y in enumerate((KE, LK, WT))]
            for x in (b"\xef\xbb\xbf" + nd.encode(), nd.encode() + b"\xff"): self.hong(*thay(x))
            if i:
                for cu, moi in (('"1"', r'"1\uD800"'), ('"1"', "NaN"), ('"1"', "Infinity"), ('"key"', r'"key\uDC00"'),
                                ('"key": "a"', '"key": "a", "key": "a"'), ('"schema_version": 1', '"schema_version": 1, "schema_version": 1')):
                    self.assertIn(cu, nd); self.hong(*thay(nd.replace(cu, moi)))
            self.ghi()
            tep, that, dem = self.tep[i], os.fstat, collections.Counter()
            ino, doc = os.lstat(tep).st_ino, type("Doc", (io.FileIO,), {"read": lambda f: dem.update(read=1) or f.readall()})
            def gia(fd):  # fstat1 đã lệch: phải dừng trước f.read()
                st = that(fd)
                return types.SimpleNamespace(**{c: getattr(st, c) + (c == "st_size" and st.st_ino == ino) for c in VET})
            with mock.patch.multiple(os, fdopen=lambda fd, *_a: doc(fd), fstat=gia): self.assertEqual(self.chay(), LOI)
            self.assertEqual(dem["read"], i)  # chỉ các tệp đứng trước được đọc
            tep.unlink(); self.assertEqual(self.chay(), LOI)
            tep.mkdir(); self.assertEqual(self.chay(), LOI); tep.rmdir()
        for x in ("  !!float nan: 1\n  .nan: 2\n", "  <<: {z: 1}\n", "  z: &n 1\n", '  z: "\\uD800"\n'): self.hong(KE + "x:\n" + x)
    def test_canh_bao(self):
        for bieu_thuc, ma in (("[[x]", 3), ("([[a]])", 0)):  # cả hai sinh FutureWarning khi re chưa có bộ đệm
            self.ghi(KE.replace("(x)", bieu_thuc)); re.purge()
            ma_ra, ra, err = self.chay()
            self.assertEqual((ma_ra, ra == LOI[1], err), (ma, ma == 3, ""))
    def test_loi_on_ao(self):
        for ten, loi in (("_nap_doi_chieu", SyntaxError), ("_danh_gia", ZeroDivisionError), ("_nap_cong_cu", ImportError)):
            with bo_chan(): mod = nap(); dc = mod._nap_doi_chieu()
            setattr(dc if ten == "_nap_cong_cu" else mod, ten, mock.Mock(side_effect=loi))
            if ten == "_nap_cong_cu": mod._nap_doi_chieu = lambda: dc
            self.assertEqual(self.chay(mod=mod), (f"1:{loi.__name__}", b"", ""))
        with mock.patch("os.fstat", side_effect=KeyboardInterrupt): self.assertRaises(KeyboardInterrupt, self.chay)
        le = self.tam / "le.py"  # CLI thật, không có doi_chieu.py nằm cạnh
        le.write_bytes(LENH.read_bytes())
        kq = subprocess.run([sys.executable, "-B", str(le), *self.doi_so()], capture_output=True, timeout=60)
        self.assertEqual((kq.returncode, kq.stdout, b"FileNotFoundError" in kq.stderr), (1, b"", True))

class A3(Goc):
    def test_doi_chung_bo_chan(self):
        for ham, ten in [*((lambda c=c, t=t: getattr(c, t)(), t) for c, t in CHAN), (lambda: subprocess.run(["tl-x"]), "Popen")]:
            with bo_chan() as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1})
    def test_ban_ke_that(self):
        nd = (OPS / "cong_cu.yaml").read_bytes()
        cat = {t: d.get("ban_ghim") for t, d in yaml.safe_load(nd)["cong_cu"].items()}
        self.assertEqual((cat["actionlint"], cat["jsonschema"], cat["PyYAML"]), ("1.7.7", "4.26.0", None))
        ngoai = [kh("PyYAML", "6.0.3", owner_source=CI, rationale="ci.yml giữ quyền ghim"), kh("ruff", "0.15", owner_source=CI, rationale="r"),
                 kh("pypdf", "6", owner_source=REQ, rationale="r"), kh("cffi", "2", owner_source=REQ, transitive_of="pypdf", rationale="r")]
        khoa = [kh(t, p, rationale=None if p else "theo máy") for t, p in cat.items() if t != "PyYAML"] + ngoai
        tt = {m["key"]: OK if m["pin"] else UE for m in sorted(khoa, key=lambda m: m["key"].casefold())}
        self.hop(cat, khoa, [td(m["key"], m["pin"] or "9") for m in khoa], 0, tt, nd=nd)
        dau, gia = self.tam / "dau", self.tam / "gia.py"  # probe của bản kê mà bị chạy thì tạo ra tệp `dau`
        gia.write_text(f"open({str(dau)!r}, 'w').close()", encoding="utf-8")
        lenh = [sys.executable, str(gia)]
        k = KE.replace("[tl-khong-co]", json.dumps(lenh))
        that = [p.read_bytes() for p in self.tep]
        def anh(): return [os.listdir(OPS), (OPS / "cong_cu.yaml").read_bytes(), *(p.read_bytes() for p in (*self.tep, *sorted(LENH.parent.glob("*.py"))))]
        for dau_vao, ma in ((that, 0), ([k], 0), ([k.replace("probe:", "prob:")], 3), ([k, "{"], 3), ([k, LK, "{"], 3)):
            self.ghi(*dau_vao); truoc = anh()
            self.assertEqual((self.chay()[0], self.dem), (ma, {}))  # chặn đạt rồi mới chạy CLI thật
            kq = subprocess.run([sys.executable, "-B", str(LENH), *self.doi_so()], capture_output=True, timeout=60)
            self.assertEqual((kq.returncode, kq.stdout, kq.stderr.decode()), self.chay())
            self.assertEqual((anh(), dau.exists()), (truoc, False))
        subprocess.run(lenh, check=True, capture_output=True, timeout=60)
        self.assertTrue(dau.exists())  # đối chứng dương: lệnh giả tạo được dấu

BAY = "        return dc._xuat(3, loi)\n    return dc"
VONG, CHA = 'dc._doi(k not in vet, "chu trình transitive_of")', "cha[k] not in ke.keys() | khoa.keys()"
def nuot(goi): return f"with __import__('contextlib').suppress(Exception): {goi}\n"
DOT_BIEN = [  # (chuỗi gốc, chuỗi thay, ĐÚNG tập ca phải đỏ)
    ('"actionlint" and k in ke and pin != ACTIONLINT', '"-"', "actionlint"), ('"actionlint" and (chu', '"-" and (chu', "actionlint"),
    ("k in ke and pin != ACTIONLINT", "pin != ACTIONLINT", "actionlint"), ("k in ke and pin !=", "k in ke and pin is not None and pin !=", "actionlint"),
    ("(chu, ghim, duyet) != (CHU, ACTIONLINT, ACTIONLINT)", "ghim != ACTIONLINT", "actionlint"),
    ('duyet is not None and not muc["verified"]', "False", "mot_chu_so_huu"),
    ("pin is not None and chu != CHU ", "False ", "mot_chu_so_huu uu_tien"),
    ("(k not in ke or ghim != pin)", "k not in ke", "mot_chu_so_huu tung_trang_thai"),
    ("(k not in ke or ghim != pin)", "ghim != pin", "mot_chu_so_huu"), ("ghim is not None and duyet != ghim", "False", "mot_chu_so_huu"),
    ('ke[k][0] if k in ke else (muc or theo_doi)["key"]', '(muc or theo_doi or {"key": ke[k][0]})["key"]', "mot_chu_so_huu"),
    ("    spec.loader.exec_module(mod)\n", "    spec.loader.exec_module(mod)\n    sys.modules.setdefault('doi_chieu_leaked', mod)\n", "actionlint"),  # chỉ ca đầu thấy tên MỚI
    ("ghim is not None and duyet != ghim", "ghim is not None and not (duyet or '').startswith(ghim)", "mot_chu_so_huu"),
    ("ghim != pin)", "str(ghim).lower() != str(pin).lower())", "mot_chu_so_huu"), (CHA, "False", "bac_cau"), (CHA, CHA + " | nguon.keys()", "bac_cau"),
    ("or ghim is None or", "or", "giai_trinh"), ("or k in cha or", "or", "giai_trinh"), ("or chu != CHU\n", "\n", "giai_trinh"),
    ("or None not in (moi, duyet) and moi != duyet)", ")", "giai_trinh"), ('if can_giai_trinh and muc["rationale"] is None', "if False", "giai_trinh"),
    ("if cu or k in nguon and moi is None", "if cu", "giai_trinh han_bay_ngay"),
    ("if cu or k in", "if k in", "han_bay_ngay tung_trang_thai uu_tien"),
    ("duyet is not None and moi != duyet: return", "False: return", "giai_trinh tung_trang_thai uu_tien"),
    ("> MAX_AGE_SECONDS", ">= MAX_AGE_SECONDS", "han_bay_ngay"), ("7 * 86400", "8 * 86400", "han_bay_ngay tung_trang_thai uu_tien"),
    ("_qua_han(nay, moc)", "False", "han_bay_ngay"), ("moc <= nay", "True", "thoi_diem"),
    ("all(t <= moc for t in luc.values())", "True", "thoi_diem"), ("MAU_UTC.fullmatch(s)", "True", "thoi_diem"),
    (VONG, "if k in vet: break", "chu_trinh"), (VONG, "if k in vet: dc._doi(len(vet) > 1, k); break", "chu_trinh"),
    (VONG, "if k in vet: dc._doi(len(vet) < 2, k); break", "chu_trinh"),
    ('"transitive_of", "rationale")}})', '"rationale")}, "transitive_of": cha.get(k)})', "bac_cau"),
    ('not m["verified"] or None not in', "True or None not in", "luoc_do"), ('type(m["verified"]) is bool', "True", "luoc_do"),
    ('m["owner_source"] in CHU_CHO_PHEP', "True", "luoc_do"), ('type(d["schema_version"]) is int and', "", "luoc_do"),
    ("dc._lap_bang((m[", "list((m[", "luoc_do trung_ten"), ("object_pairs_hook=dc._cap_khong_trung, ", "", "noi_day"),
    ("dc._kiem_mien_chuoi(d)", "pass", "noi_day"), ('simplefilter("ignore")', "resetwarnings()", "canh_bao"),
    ("add_help=False", "add_help=True", "doi_so"), (", allow_abbrev=False", "", "doi_so"),
    ("sorted(ke.keys() | khoa.keys() | nguon.keys())", "{**ke, **khoa, **nguon}", "ban_ke_that giai_trinh uu_tien"),
    ('2 if co & {"policy_violation", "unexplained"} else 3 if "stale" in co', '3 if "stale" in co else 2 if co & {"policy_violation", "unexplained"}', "uu_tien"),
    ("    cong_cu = dc._nap_cong_cu()\n    try:\n", "    try:\n        cong_cu = dc._nap_cong_cu()\n", "loi_on_ao"),
    ("SystemExit):\n" + BAY, "OSError):\n" + BAY, "ban_ke_that canh_bao"),
    ("    cong_cu = dc", "    " + nuot("__import__('subprocess').run(['tl-x'])") + "    cong_cu = dc", "ban_ke_that"),
    (BAY, "        " + nuot("__import__('socket').create_connection(('127.0.0.1', 9))") + BAY, "ban_ke_that"),
    ("    dc._kiem_mien_chuoi(d)\n", "    dc._kiem_mien_chuoi(d)\n    " + nuot("__import__('os').system('tl-x')"), "ban_ke_that")]

class A4(Goc):
    def chay_ban_sao(self, i, cu="", moi="", _dich=()):
        goc, ma = self.tam / str(i) / "ops", LENH.read_text(encoding="utf-8")
        (goc / "tool_manager").mkdir(parents=True)
        for t in ("cong_cu.py", "cong_cu.yaml", *(f"tool_manager/{x}.py" for x in ("doi_chieu", "test_doi_chieu", "test_danh_muc_khoa"))):
            (goc / t).write_bytes((OPS / t).read_bytes())
        self.assertEqual(ma.count(cu) if cu else 1, 1, cu)
        (goc / "tool_manager/danh_muc_khoa.py").write_bytes((ma.replace(cu, moi) if cu else ma).encode("utf-8"))
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", *(f"ops.tool_manager.test_danh_muc_khoa.A{c}" for c in (1, 2, 3))],
                            cwd=goc.parent, capture_output=True, timeout=300)
        ra = kq.stderr.decode("utf-8", "replace")
        # mutant hỏng vì NameError, SyntaxError, TypeError… được `chay` đổi thành chuỗi "1:…": đó là tín dụng giả
        return (kq.returncode, set(re.findall(r"^FAIL: test_(\w+)", ra, re.M)),
                re.findall(r"^ERROR: .*|skipped=\d+|'1:(?!SystemExit|ImportError|UnicodeEncode)\w+", ra, re.M), "ChotDo: " in ra)
    def test_dot_bien(self):
        self.assertEqual(self.chay_ban_sao("nen"), (0, set(), [], False))
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
            kq = list(be.map(lambda i: self.chay_ban_sao(i, *DOT_BIEN[i]), range(len(DOT_BIEN))))
        for (cu, _moi, dich), k in zip(DOT_BIEN, kq):
            print(f"A4 {cu.strip()[:48]!r}: rc={k[0]} do={sorted(k[1])}", file=sys.stderr)
            with self.subTest(cu): self.assertEqual(k, (1, set(dich.split()), [], True))

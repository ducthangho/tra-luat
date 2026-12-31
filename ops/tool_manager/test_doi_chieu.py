"""Nghiệm thu A1–A4 của ops/tool_manager/doi_chieu.py (wp1815 r3); chỉ ghi trong thư mục tạm."""
import builtins, collections, concurrent.futures, contextlib, functools, importlib.util, io, json, os, re
import socket, stat, subprocess, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock

import yaml

OPS = Path(__file__).resolve().parents[1]
LENH = OPS / "tool_manager" / "doi_chieu.py"
LOI = (3, b'{"error":"invalid_input"}\n', "")
CUOI, THOAT = "\U0001F600", [r"\uD800", r"\U0000D800", r"\uDC00", r"\uD83D\uDE00"]
CHAN = [(socket.socket, "connect"), (socket.socket, "connect_ex"), (socket, "create_connection"), (socket, "getaddrinfo"),
        (subprocess, "Popen"), *((os, n) for n in dir(os) if re.match(r"(system|startfile)$|spawn|exec|posix_spawn", n))]
class ChotDo(AssertionError): """Tín hiệu riêng của ca: A4 chỉ tính mutant chết bằng tín hiệu này."""
class BiChan(RuntimeError): """Bộ chặn đã chặn một lời gọi ra ngoài."""

@contextlib.contextmanager
def bo_chan(dich=CHAN):
    dem = collections.Counter()
    def chan(ten, *_a, **_k):
        dem[ten] += 1
        raise BiChan(ten)
    with contextlib.ExitStack() as ngan:
        for chu, ten in dich: ngan.enter_context(mock.patch.object(chu, ten, functools.partial(chan, ten)))
        yield dem

def nap():
    spec = importlib.util.spec_from_file_location("doi_chieu_thu", LENH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
def muc(ten, pin="null", bat_buoc="bat_buoc: true", probe="p", them=""):
    return (f"  {ten}:\n    {bat_buoc}\n    ban_ghim: {pin}\n{them}"
            f'    probe: [{{ten: {probe}, lenh: [tl-khong-co], regex: "(x)"}}]\n')
def ke(*cac_muc, dau="schema_version: 1\n"):
    return dau + "cong_cu:\n" + "".join(cac_muc)
def qs(*hang, **goc):
    rows = [{"key": k, "version": v} for k, v in hang]
    return json.dumps({"schema_version": 1, "rows": rows, **goc}, ensure_ascii=False)
KE, QS = ke(muc("a", '"1"')), qs(("a", "1"))

class Goc(unittest.TestCase):
    failureException = ChotDo
    def setUp(self):
        self.tam = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.ke, self.qs = self.tam / "ke.yaml", self.tam / "qs.json"
    def ghi(self, k=KE, q=QS):
        for tep, nd in ((self.ke, k), (self.qs, q)): tep.write_bytes(nd if isinstance(nd, bytes) else nd.encode("utf-8"))
    def chay(self, *doi_so, mod=None):
        """Gọi main trong tiến trình, LUÔN dưới bộ chặn; ngoại lệ thoát ra tương ứng rc=1 của CLI."""
        ra, err = io.TextIOWrapper(io.BytesIO(), encoding="cp1258"), io.StringIO()
        truoc = builtins.open, list(sys.path), dict(os.environ)
        doi_so = doi_so or ("--catalog", str(self.ke), "--observed", str(self.qs))
        with bo_chan() as self.dem, contextlib.redirect_stdout(ra), contextlib.redirect_stderr(err):
            try: ma = (mod or nap()).main(list(doi_so))
            except (Exception, SystemExit) as e: ma = f"1:{type(e).__name__}"
        self.assertEqual((builtins.open, sys.path, dict(os.environ)), truoc)
        ra.flush()  # thiếu dòng này thì mọi print()/help ra stdout đều vô hình
        return ma, ra.buffer.getvalue(), err.getvalue()
    def hop(self, k, q, ma, *hang):
        self.ghi(k, q)
        dung = {"rows": [dict(zip(("key", "pin", "observed", "status"), h)) for h in hang], "schema_version": 1}
        dung = json.dumps(dung, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        self.assertEqual(self.chay(), (ma, dung.encode(), ""))
    def hong(self, k=KE, q=QS):
        self.ghi(k, q)
        self.assertEqual(self.chay(), LOI, (k, q))

class A1(Goc):
    def test_tung_trang_thai(self):
        self.ghi()
        vang = b'{"rows":[{"key":"a","observed":"1","pin":"1","status":"match"}],"schema_version":1}\n'
        self.assertEqual(self.chay(), (0, vang, ""))
        self.hop(KE, qs(("a", "2")), 2, ("a", "1", "2", "drift"))
        self.hop(ke(muc("a")), QS, 0, ("a", None, "1", "unpinned"))
        self.hop(KE, qs(("a", "1"), ("b", "9")), 0, ("a", "1", "1", "match"), ("b", None, "9", "outside"))
    def test_null_la_unknown(self):
        self.hop(KE, qs(("a", None)), 3, ("a", "1", None, "unknown"))
        self.hop(ke(muc("a")), qs(("a", None)), 3, ("a", None, None, "unknown"))
    def test_tron_thu_tu(self):
        m = [muc(t, '"1"') for t in ("Zed", "b", "a", "\u00e9")]
        h = [("zed", "2"), ("b", None), ("\u00e9", "1")]
        for b in (1, -1):  # đảo thứ tự hai đầu vào vẫn cùng byte
            self.hop(ke(*m[::b]), qs(*h[::b]), 2, ("a", "1", None, "missing"), ("b", "1", None, "unknown"),
                     ("Zed", "1", "2", "drift"), ("\u00e9", "1", "1", "match"))
    def test_so_toan_chuoi(self):
        al = "actionlint"  # đổi pin trong fixture phải đổi phân loại: bắt hằng số chép trong mã
        for pin, thay in (("1.7.7", "1.7.7-rc1"), ("1.7.7-rc1", "1.7.7")):
            self.hop(ke(muc(al, pin)), qs((al, thay)), 2, (al, pin, thay, "drift"))
            self.hop(ke(muc(al, thay)), qs((al, thay)), 0, (al, thay, thay, "match"))

class A2(Goc):
    def test_bien_hop_le(self):
        self.hop(KE, qs(), 3, ("a", "1", None, "missing"))
        self.hop(ke(muc("a", '"1"', "bat_buoc: false")), qs(), 3, ("a", "1", None, "missing"))
        self.hop(KE, qs(("a", "1"), ("x", None)), 0, ("a", "1", "1", "match"), ("x", None, None, "outside"))
        self.hop(ke(muc("\u00c9A", '"1"')), qs(("e\u0301a", "1")), 0, ("\u00c9A", "1", "1", "match"))
    def test_trung_khoa(self):
        for k in (KE + muc("a", '"1"'), ke(muc("a", '"1"', them='    ban_ghim: "1"\n'))): self.hong(k)
        for x in ("!!float nan", ".nan"): self.hong(KE + f"extra:\n  {x}: 1\n  !!float nan: 2\n")
        for cu, moi in (("rows", "[]"), ("key", '"a"')): self.hong(q=QS.replace(f'"{cu}"', f'"{cu}": {moi}, "{cu}"'))
        for x, y in (("a", "A"), ("\u00e9", "e\u0301"), ("\u00df", "SS"), ("\u1fb4", "\u03b1\u0345\u0301"),
                     ("\u0390", "\u0399\u0308\u0301")):
            self.hong(ke(muc(x), muc(y))); self.hong(q=qs((x, "1"), (y, "1")))
        self.hop(KE + muc("b"), qs(("a", "1"), ("b", "1")), 0, ("a", "1", "1", "match"), ("b", None, "1", "unpinned"))
    def test_ban_ke_hong(self):
        for hong, lanh in (
                ("- 1\n", KE), ("a\n", KE), ("", KE), ("a: [\n", KE), (KE.encode() + b"#\xff", KE + "#"),
                (b"\xef\xbb\xbf" + KE.encode(), KE), (ke(muc("a"), dau=""), ke(muc("a"))),
                *((ke(muc("a"), dau=f"schema_version: {v}\n"), KE) for v in ("true", "1.0", "2", '"1"')),
                *((ke(muc("a", v)), ke(muc("a", '"1"'))) for v in ("1", "true", '""', '" 1"', '"1 "', "[]")),
                *((ke(muc(v)), ke(muc("a"))) for v in ('""', '" a"', '"a "', "1", "true", "null")),
                (ke(muc("a", bat_buoc="chuan_bi: true")), ke(muc("a", bat_buoc="bat_buoc: true"))),
                (KE.replace("probe:", "prob:"), KE), (KE.replace("(x)", "[[x]"), KE),
                ("x: &n 1\n" + KE, "x: 1\n" + KE), ("x: &n 1\ny: *n\n" + KE, "x: 1\ny: 1\n" + KE),
                (ke(muc("a", them="    <<: {z: 1}\n")), ke(muc("a", them='    "<<": {z: 1}\n')))):
            self.hong(hong); self.ghi(lanh)
            self.assertRegex(self.chay()[1], b'^{"rows"', hong)
    def test_quan_sat_hong(self):
        for q in ("[]", "1", "", "{", b"\xef\xbb\xbf" + QS.encode(), QS.encode() + b"\xff", '{"rows":[]}',
                  *(qs(schema_version=v) for v in (True, 1.0, 2, "1", None)), qs(them=1), qs(rows={}),
                  *(qs(rows=[r]) for r in (1, {}, {"key": "a"}, {"key": "a", "version": "1", "x": 1})),
                  *(qs((k, "1")) for k in ("", " a", "a ", 1, None)), *(qs(("a", v)) for v in ("", " 1", "1\n", 1, True)),
                  *(QS.replace('"1"', v) for v in ("NaN", "Infinity", "-Infinity")),
                  *(QS.replace(": 1,", f": 1, \"x\": {v},") for v in ("NaN", "1"))): self.hong(q=q)
    def test_doi_so_va_vung_loi(self):
        a = ["--catalog", str(self.ke), "--observed", str(self.qs)]
        self.ghi()
        for sai in (["-h"], a[:2], a + ["x"], ["--cat", *a[1:]], a[:-1]): self.assertEqual(self.chay(*sai), LOI)
        for ten, loi in (("_nap_cong_cu", ImportError), ("_doi_chieu", ZeroDivisionError)):
            with bo_chan(): mod = nap()
            setattr(mod, ten, mock.Mock(side_effect=loi))  # `mod` là bản riêng của ca này
            self.assertEqual(self.chay(mod=mod), (f"1:{loi.__name__}", b"", ""))
        with mock.patch("os.fstat", side_effect=KeyboardInterrupt): self.assertRaises(KeyboardInterrupt, self.chay)
    def test_loai_tep(self):
        self.ghi()
        that = os.lstat
        for tep in (self.ke, self.qs):
            for che_do in (stat.S_IFLNK, stat.S_IFIFO, stat.S_IFDIR, stat.S_IFCHR):  # mô phỏng, mọi nền
                def gia(p, *a, **k):
                    return types.SimpleNamespace(st_mode=che_do) if p == str(tep) else that(p, *a, **k)
                with mock.patch("os.lstat", gia), mock.patch("os.open", wraps=os.open) as mo:
                    self.assertEqual(self.chay(), LOI)
                self.assertNotIn(str(tep), [c.args[0] for c in mo.call_args_list])
            tep.rename(self.tam / "that")
            tao = [(dict, dict), (tep.mkdir, tep.rmdir)]  # cặp đầu: tệp không tồn tại
            if os.name == "posix":  # tệp đặc biệt THẬT; Windows đã có phần mô phỏng ở trên
                tao += [(lambda: os.mkfifo(tep), tep.unlink), (lambda: tep.symlink_to(self.tam / "that"), tep.unlink)]
            for dung, don in tao:
                dung(); self.assertEqual(self.chay(), LOI); don()
            (self.tam / "that").rename(tep)
        self.assertEqual(self.chay()[0], 0)
    def test_tep_doi_giua_chung(self):
        self.ghi()
        that = {"lstat": os.lstat, "fstat": os.fstat}
        cac_o = ("st_mode", "st_dev", "st_ino", "st_size", "st_mtime_ns")
        for tep in (self.ke, self.qs):
            ino = os.lstat(tep).st_ino
            for lech in [{(h, n): o} for h in that for n in (1, 2) for o in cac_o[h + str(n) == "lstat1":]] + [
                    {(h, n): "st_size" for h in that for n in (1, 2)}]:  # cả bốn mốc cùng sai độ dài
                dem, n = collections.Counter(), max(m for _, m in lech)  # lệch ở mốc 1: dừng TRƯỚC khi đọc
                doc = type("Doc", (io.FileIO,), {"read": lambda f: dem.update(read=1) or f.readall()})
                def gia(ham, p, *a, **k):
                    st = that[ham](p, *a, **k)
                    dem[ham] += st.st_ino == ino
                    o = lech.get((ham, dem[ham])) if st.st_ino == ino else None
                    return types.SimpleNamespace(**{c: getattr(st, c) + 4096 * (c == o) for c in cac_o})
                with mock.patch.multiple(os, fdopen=lambda fd, *_a: doc(fd), **{h: functools.partial(gia, h) for h in that}):
                    self.assertEqual(self.chay(), LOI, lech)
                self.assertEqual(dem, collections.Counter(lstat=n, fstat=n, read=n - 1 + (tep == self.qs)), lech)
    def test_doc_dung_mot_lan(self):
        self.ghi()
        dem, anh, nap_yaml = collections.Counter(), [], yaml.load
        def mo(goc, p, *a, **k):
            dem[str(p)] += 1  # lần mở thứ hai của cùng đường dẫn thấy nội dung KHÁC
            return goc(self.tam / "khac" if dem[str(p)] > 1 and Path(str(p)).parent == self.tam else p, *a, **k)
        def ghi_anh(luong, Loader):
            anh.append(luong if isinstance(luong, str) else luong.read())
            return nap_yaml(anh[-1], Loader=Loader)
        (self.tam / "khac").write_text(KE.replace('"1"', '"2"'), encoding="utf-8")
        that, gia = functools.partial(mo, open), functools.partial(mo, os.open)
        with mock.patch("os.open", gia), mock.patch("yaml.load", ghi_anh), mock.patch("io.open", that), \
                mock.patch("builtins.open", that): kq = self.chay()
        self.assertEqual((kq[0], dem[str(self.ke)], dem[str(self.qs)], anh), (0, 1, 1, [KE, KE]))
        doc_hong = type("DocHong", (io.FileIO,), {"read": mock.Mock(side_effect=OSError)})
        with mock.patch("os.fdopen", lambda fd, *_a: doc_hong(fd)): self.assertEqual(self.chay(), LOI)
        with mock.patch("os.fdopen", side_effect=OSError) as mo_fd, mock.patch("os.close", wraps=os.close) as dong:
            self.assertEqual(self.chay(), LOI)
        fd = mo_fd.call_args.args[0]; dong.call_count or os.close(fd); self.assertEqual(dong.call_args_list, [mock.call(fd)])
    def test_open_rieng(self):
        luong, u8 = io.StringIO("x"), {"encoding": "utf-8"}
        with bo_chan(): mo = nap()._open_rieng("k", luong)
        self.assertIs(mo("k", **u8), luong)
        for a, k in ((("z",), u8), (("k", "w"), u8), (("k",), {})): self.assertRaises(PermissionError, mo, *a, **k)
    def test_unicode_xuat(self):
        for m in [m for e in THOAT for m in (muc(f'"a{e}"', '"1"'), muc("a", f'"1{e}"'))]: self.hong(ke(m))
        self.hop(ke(muc(f'"a{CUOI}"', '"1"')), qs((f"a{CUOI}", "1")), 0, (f"a{CUOI}", "1", "1", "match"))
        self.hop(ke(muc("a", f'"1{CUOI}"')), QS, 2, ("a", f"1{CUOI}", "1", "drift"))
    def test_unicode_long(self):
        for them in [{"probe": f'"p{e}"'} for e in THOAT] + [{"them": f'    x: [{{"k{e}": 1}}]\n'} for e in THOAT]:
            self.hong(ke(muc("a", '"1"', **them)))
        self.hop(ke(muc("a", '"1"', probe=f'"p{CUOI}"')), QS, 0, ("a", "1", "1", "match"))
    def test_unicode_json(self):
        for e in (r"\uD800", r"\uDC00", r"\uDE00\uD83D"):
            for o in "a1": self.hong(q=QS.replace(f'"{o}"', f'"{o}{e}"'))
        cap = QS.replace('"a"', f'"a{THOAT[3]}"').replace('"1"', f'"1{THOAT[3]}"')  # JSON ghép cặp hợp lệ
        self.hop(ke(muc(f"a{CUOI}", f'"1{CUOI}"')), cap, 0, (f"a{CUOI}", f"1{CUOI}", f"1{CUOI}", "match"))

class A3(Goc):
    def test_doi_chung_bo_chan(self):
        print(f"A3 chặn trên {sys.platform}:", ", ".join(f"{c.__name__}.{t}" for c, t in CHAN), file=sys.stderr)
        goi = [(lambda c=c, t=t: getattr(c, t)(), t, CHAN) for c, t in CHAN]
        goi += [(lambda: subprocess.run(["tl-khong-co"]), "Popen", CHAN),
                (lambda: socket.create_connection(("tl.invalid", 9)), "getaddrinfo", CHAN[3:4])]
        for ham, ten, dich in goi:
            with bo_chan(dich) as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1})
    def test_goi_ngoai(self):
        dau, gia = self.tam / "dau", self.tam / "gia.py"
        gia.write_text(f"open({str(dau)!r}, 'w').close(); print('1')", encoding="utf-8")
        lenh = [sys.executable, str(gia)]
        k = ke(muc("a", '"1"')).replace("[tl-khong-co]", json.dumps(lenh))
        def anh(): return [os.listdir(OPS), os.listdir(LENH.parent), self.ke.read_bytes(), self.qs.read_bytes()]
        for kk, q, ma in ((k, QS, 0), (k, "{", 3), (k.replace("probe:", "prob:"), QS, 3)):
            self.ghi(kk, q); truoc = anh()
            self.assertEqual((self.chay()[0], self.dem), (ma, {}))  # chặn đạt rồi mới chạy CLI thật
            kq = subprocess.run([sys.executable, "-B", str(LENH), "--catalog", str(self.ke), "--observed",
                                 str(self.qs)], capture_output=True, timeout=60)
            self.assertEqual((kq.returncode, kq.stdout, kq.stderr.decode()), self.chay())
            self.assertEqual((anh(), dau.exists()), (truoc, False))
        subprocess.run(lenh, check=True, capture_output=True, timeout=60)
        self.assertTrue(dau.exists())  # đối chứng dương: lệnh giả tạo được dấu
    def test_ban_ke_that(self):
        nd = (OPS / "cong_cu.yaml").read_bytes()
        pin = {t: d.get("ban_ghim") for t, d in yaml.safe_load(nd)["cong_cu"].items()}
        self.assertEqual(pin["actionlint"], "1.7.7")
        hang = [(t, p, p or "0", "match" if p else "unpinned") for t, p in pin.items()]
        hang.append(("tl-ngoai", None, "5", "outside"))
        self.hop(nd, qs(*((h[0], h[2]) for h in hang)), 0, *sorted(hang, key=lambda h: h[0].casefold()))
        self.assertEqual(self.ke.read_bytes(), nd)

NUOT = "{}try:\n        {}\n    except Exception: pass\n"
DOT_BIEN = [  # (chuỗi gốc, chuỗi thay, ĐÚNG tập ca phải đỏ)
    ("thay == pin", "thay.startswith(pin)", {"so_toan_chuoi"}),
    ("pin, thay = ke[khoa][1]", 'pin, thay = {"actionlint": "1.7.7"}.get(khoa, ke[khoa][1])', {"so_toan_chuoi"}),
    ('2 if "drift" in co else 3 if co', '3 if "missing" in co else 2 if "drift" in co else 3 if co', {"tron_thu_tu"}),
    ('return "unknown"', 'return "match"', {"null_la_unknown", "tron_thu_tu"}),
    ("sorted(ke.keys() | qs.keys())", "{**ke, **qs}", {"tron_thu_tu", "ban_ke_that"}),
    ("_chuan(ten) not in bang", "True", {"trung_khoa"}), ("len(set(khoa)) == len(khoa)", "True", {"trung_khoa"}),
    ("len(d) == len(cap)", "True", {"trung_khoa"}), ("_kiem_mien_chuoi(ke)", "pass", {"unicode_xuat", "unicode_long"}),
    ("*x.keys()", "*()", {"unicode_xuat", "unicode_long"}), ("_kiem_mien_chuoi(qs)", "pass", {"unicode_json"}),
    ('getattr(self.peek_event(), "anchor", None) is None', "True", {"ban_ke_hong"}),
    ('not du_lieu.startswith(b"\\xef\\xbb\\xbf")', "True", {"ban_ke_hong"}),
    ('simplefilter("ignore")', "resetwarnings()", {"ban_ke_hong"}),
    ("stat.S_ISREG(truoc.st_mode)", "True", {"loai_tep"}), ("_vet(cuoi) == _vet(sau) == _vet(truoc)", "True", {"tep_doi_giua_chung"}),
    ("len(du_lieu) == truoc.st_size", "True", {"tep_doi_giua_chung"}),
    ("cong_cu.open = _open_rieng(duong, luong)", "pass", {"doc_dung_mot_lan"}),
    ("SystemExit):\n        return _xuat(3, loi)\n    return", "OSError): return _xuat(3, loi)\n    return", {"ban_ke_hong", "goi_ngoai"}),
    ("import yaml\n", "import yaml\n" + NUOT.format("if 1:\n    ", "import subprocess; subprocess.run(['tl-x'])"), {"goi_ngoai"}),
    ("    truoc = os.lstat(duong)\n", "    truoc = os.lstat(duong)\n" + NUOT.format(
        "    ", "import socket; socket.create_connection(('127.0.0.1', 9))"), {"goi_ngoai"}),
    ("        cong_cu.doc_ban_ke(duong)\n", "        try: cong_cu.doc_ban_ke(duong)\n        except SystemExit:\n            "
     "try: os.system('tl-x')\n            except Exception: pass\n            raise\n", {"goi_ngoai"}),
    ("_doi(_vet(dau) ==", "f.read(); f.seek(0); _doi(_vet(dau) ==", {"tep_doi_giua_chung"}),  # đọc rồi mới kiểm
    ("os.close(fd); raise", "raise", {"doc_dung_mot_lan"}), ("add_help=False", "add_help=True", {"doi_so_va_vung_loi"}),
    ("_NAN if isinstance(x, float) and x != x else x", "x", {"trung_khoa"}),
    ('"NFC", unicodedata.normalize("NFC", ten).casefold()', '"NFC", ten).casefold(', {"trung_khoa"})]

class A4(Goc):
    def chay_ban_sao(self, i, cu="", moi="", _dich=()):
        goc, ma = self.tam / str(i) / "ops", LENH.read_text(encoding="utf-8")
        (goc / "tool_manager").mkdir(parents=True)
        for t in ("cong_cu.py", "cong_cu.yaml", "tool_manager/test_doi_chieu.py"):
            (goc / t).write_bytes((OPS / t).read_bytes())
        self.assertEqual(ma.count(cu) if cu else 1, 1, cu)
        (goc / "tool_manager/doi_chieu.py").write_text(ma.replace(cu, moi) if cu else ma, encoding="utf-8")
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", *(f"test_doi_chieu.A{c}" for c in (1, 2, 3))],
                            cwd=goc / "tool_manager", capture_output=True, timeout=300)
        ra = kq.stderr.decode("utf-8", "replace")
        return (kq.returncode, set(re.findall(r"^FAIL: test_(\w+)", ra, re.M)),
                re.findall(r"^ERROR: .*|skipped=\d+", ra, re.M), "ChotDo: " in ra)
    def test_dot_bien(self):
        self.assertEqual(self.chay_ban_sao("nen"), (0, set(), [], False))
        with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
            kq = list(be.map(lambda i: self.chay_ban_sao(i, *DOT_BIEN[i]), range(len(DOT_BIEN))))
        for (cu, _moi, dich), k in zip(DOT_BIEN, kq):
            print(f"A4 {cu.strip()[:48]!r}: rc={k[0]} do={sorted(k[1])}", file=sys.stderr)
            with self.subTest(cu): self.assertEqual(k, (1, dich, [], True))

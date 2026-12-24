"""Nghiệm thu A1–A4 của khoa_cong_cu.json và theo_doi_nguon.json (wp1890 r2) — ngoại tuyến, chỉ đọc kho.

Chỉ đối chiếu nguồn khai báo CÓ CẤU TRÚC (JSON, YAML, requirements.txt); KHÔNG phân tích chuỗi `run:`,
`cai.lenh` hay tệp .sh/.ps1 (việc của B2a-2). Đột biến A4 chỉ chạy trên bản sao trong thư mục tạm."""
import concurrent.futures, contextlib, importlib.util, io, json, os, re, subprocess, sys, tempfile, unittest
from datetime import timedelta
from pathlib import Path

import yaml

GOC = Path(__file__).resolve().parents[2]
TM = GOC / "ops" / "tool_manager"
LENH, KHOA, NGUON = (TM / t for t in ("danh_muc_khoa.py", "khoa_cong_cu.json", "theo_doi_nguon.json"))
BAN_KE, YEU_CAU, WF = GOC / "ops" / "cong_cu.yaml", GOC / "requirements.txt", GOC / ".github" / "workflows"
CK, CI, REQ = "ops/cong_cu.yaml", "ci_workflow", "requirements.txt"
TRUONG = {"key", "owner_source", "pin", "approved_version", "verified", "evidence_ref", "transitive_of", "rationale"}
UP, UE, OK = "update_available", "unpinned_explained", "ok"
KY_VONG = {  # khóa → (trạng thái tại mốc chụp, bản đã duyệt)
    "actionlint": (UP, "1.7.7"), "bash": (UE, None), "cffi": (UE, None), "git": (UE, None), "jsonschema": (OK, "4.26.0"),
    "pypdf": (UE, None), "python": (UE, None), "PyYAML": (UP, "6.0.3"), "rg": (UE, None), "ruff": (UP, "0.15.15"),
    "shellcheck": (UE, None)}
TEN = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
MAU_GOI = re.compile(rf"({TEN})(?:\[{TEN}(?:,{TEN})*\])?(.*)")
MAU_MENH_DE = re.compile(r"(===|==|~=|!=|<=|>=|<|>)[ \t]*([0-9A-Za-z._+*!-]+)")

def vet_nap():
    """(sys.path, {tên: module} ngoài stdlib): nạp lười của stdlib (vd encodings.cp1258) không phải rò rỉ."""
    return list(sys.path), {t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}
def nap(ten):
    """Nạp bản riêng theo VỊ TRÍ tệp, không đụng sys.path hay sys.modules."""
    spec = importlib.util.spec_from_file_location(f"_tl_khoa_thuc_te_{ten}", TM / f"{ten}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
VET_DAU = vet_nap()
PHA_A, DC, DMK = nap("test_doi_chieu"), nap("doi_chieu"), nap("danh_muc_khoa")
VET_SAU = vet_nap()  # chụp ngay tại đây: không phụ thuộc tệp test nào được discover nạp trước hoặc sau
VET_CHAY = None
def setUpModule():
    """Mốc sau khi discover nạp xong mọi tệp test, TRƯỚC ca đầu tiên: rò từ A1 không thể lẫn vào mốc."""
    global VET_CHAY
    VET_CHAY = vet_nap()
CHAN, BiChan, ChotDo, bo_chan = PHA_A.CHAN, PHA_A.BiChan, PHA_A.ChotDo, PHA_A.bo_chan

def doi(dieu_kien, ly_do):
    if not dieu_kien: raise ChotDo(ly_do)
def giai_ma(ham, *a, **k):
    """CHỈ bọc bước đọc/giải mã đầu vào; logic khẳng định nằm ngoài để lỗi mã vẫn là ERROR ồn ào."""
    try: return ham(*a, **k)
    except (yaml.YAMLError, ValueError, OSError) as e: raise ChotDo(f"đầu vào hỏng: {e!r}") from None
def _nap_yaml(duong):
    van_ban = DC._doc_anh(duong)
    try: d = yaml.load(van_ban, Loader=DC._BoNapChat)
    except TypeError as e: raise ValueError(f"khóa YAML không băm được: {e}") from None  # vd `? [a]`
    DC._kiem_mien_chuoi(d)
    return d
def _nap_json(duong):
    d = json.loads(DC._doc_anh(duong), object_pairs_hook=DC._cap_khong_trung, parse_constant=int)
    DC._kiem_mien_chuoi(d)
    return d
def doc_muc(duong, danh_sach, truong):
    """→ (tài liệu, [mục]) với đủ kiểu và trường, để mọi tra cứu sau đó không thể ném KeyError/TypeError."""
    d = giai_ma(_nap_json, duong)
    doi(isinstance(d, dict) and isinstance(d.get(danh_sach), list), f"{duong.name}: gốc hoặc {danh_sach}")
    for m in d[danh_sach]:
        doi(isinstance(m, dict) and set(m) == truong and isinstance(m["key"], str), f"{duong.name}: mục {m!r}")
    return d, d[danh_sach]
def doc_khoa(): return {DC._chuan(m["key"]): m for m in doc_muc(KHOA, "entries", TRUONG)[1]}
def doc_nguon(): return doc_muc(NGUON, "sources", {"key", "latest_released", "checked_at_utc"})
def pin_al(khoa):
    pin = khoa.get("actionlint", {}).get("pin")
    doi(isinstance(pin, str), "khóa thiếu pin actionlint")
    return pin

def doc_ban_ke():
    """→ {khóa chuẩn: định nghĩa} của ops/cong_cu.yaml."""
    d = giai_ma(_nap_yaml, BAN_KE)
    ke = d.get("cong_cu") if isinstance(d, dict) else None
    doi(isinstance(ke, dict) and ke, "bản kê: cong_cu")
    doi(all(isinstance(t, str) and isinstance(m, dict) for t, m in ke.items()), "bản kê: mục")
    bang = {DC._chuan(t): m for t, m in ke.items()}
    doi(len(bang) == len(ke), "bản kê: khóa trùng sau chuẩn hóa")
    return bang
def doc_yeu_cau():
    """→ {khóa chuẩn: [(toán tử, phiên bản)]}; ngữ pháp ĐÓNG: dòng nào ngoài mẫu là đỏ."""
    bang = {}
    for dong in map(str.strip, giai_ma(DC._doc_anh, YEU_CAU).splitlines()):  # pip cũng tách bằng splitlines()
        if not dong or dong.startswith("#"): continue
        goi = MAU_GOI.fullmatch(dong)
        doi(goi, f"requirements.txt ngoài ngữ pháp: {dong!r}")
        menh_de = [MAU_MENH_DE.fullmatch(x) for x in goi[2].split(",")] if goi[2] else []
        doi(all(menh_de), f"requirements.txt mệnh đề ngoài ngữ pháp: {dong!r}")
        doi(DC._chuan(goi[1]) not in bang, f"requirements.txt trùng gói: {dong!r}")
        bang[DC._chuan(goi[1])] = [m.groups() for m in menh_de]
    return bang
def cac_env(ten, d):
    """Mọi khối `env` ở mức gốc, job và step của một workflow; container dị dạng là đỏ."""
    doi(isinstance(d, dict), f"{ten}: gốc")
    jobs = d.get("jobs")
    doi(isinstance(jobs, dict) and jobs, f"{ten}: jobs")
    tang = [d]
    for t, job in jobs.items():
        doi(isinstance(job, dict), f"{ten}: job {t!r}")
        buoc = job.get("steps", [])
        doi(isinstance(buoc, list) and all(isinstance(b, dict) for b in buoc), f"{ten}: steps của {t!r}")
        tang += [job, *buoc]
    ra = [x["env"] for x in tang if "env" in x]
    doi(all(isinstance(e, dict) and all(isinstance(k, str) for k in e) for e in ra), f"{ten}: env")
    return ra
def cac_workflow():
    return sorted(p for p in WF.iterdir() if p.suffix.lower() in (".yml", ".yaml"))

def doi_so(now): return ["--catalog", str(BAN_KE), "--lock", str(KHOA), "--watch", str(NGUON), "--now-utc", now]
def chay_trong(now, mod=DMK):
    """main() trong tiến trình; ngoại lệ thoát ra là ERROR thật, không đổi thành chuỗi."""
    ra, err = io.TextIOWrapper(io.BytesIO(), encoding="cp1258"), io.StringIO()
    with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(err): ma = mod.main(doi_so(now))
    ra.flush()
    return ma, ra.buffer.getvalue(), err.getvalue()
def moc_chup(giay=0):
    luc = giai_ma(DMK._doc_utc, DC, doc_nguon()[0].get("checked_at_utc"))
    try: return (luc + timedelta(seconds=giay)).strftime("%Y-%m-%dT%H:%M:%SZ")
    except OverflowError as e: raise ChotDo(f"mốc chụp tràn biên: {e}") from None

class Goc(unittest.TestCase):
    failureException = ChotDo
    maxDiff = None

class A1(Goc):
    def chay_hai_duong(self, giay):
        now = moc_chup(giay)
        ma, ra, err = chay_trong(now)
        kq = subprocess.run([sys.executable, "-B", str(LENH), *doi_so(now)], capture_output=True, timeout=60)
        self.assertEqual((kq.returncode, kq.stdout, kq.stderr), (ma, ra, b""))
        self.assertEqual(err, "")
        d = json.loads(ra)
        return ma, d.get("watch_file_stale"), d.get("rows", [])
    def test_trong_han(self):
        for giay in (0, 604800):
            ma, tep_cu, hang = self.chay_hai_duong(giay)
            self.assertEqual({h["key"]: (h["status"], h["approved_version"]) for h in hang}, KY_VONG)
            self.assertEqual((ma, tep_cu, len(hang), {h["watch_stale"] for h in hang}), (0, False, 11, {False}))
    def test_qua_han(self):
        ma, tep_cu, hang = self.chay_hai_duong(604801)
        self.assertEqual({h["key"]: (h["status"], h["watch_stale"]) for h in hang}, dict.fromkeys(KY_VONG, ("stale", True)))
        self.assertEqual((ma, tep_cu, len(hang)), (3, True, 11))

class A2(Goc):
    def test_ve_sinh(self):
        for tep, them, (_, muc) in ((KHOA, 5, doc_muc(KHOA, "entries", TRUONG)), (NGUON, 6, doc_nguon())):
            tho = giai_ma(tep.read_bytes)
            self.assertFalse(tho.startswith(b"\xef\xbb\xbf"), "BOM")
            self.assertNotIn(b"\r", tho)
            self.assertTrue(tho.endswith(b"\n") and not tho.endswith(b"\n\n"), "đúng một LF cuối")
            dong = giai_ma(tho.decode, "utf-8", "strict").removesuffix("\n").split("\n")
            self.assertEqual(len(dong), len(muc) + them, "1 object/dòng")  # không phụ thuộc số lượng công cụ
            self.assertEqual([giai_ma(json.loads, x.strip().removesuffix(",")) for x in dong[them - 2:-2]], muc)
            self.assertEqual([x for x in dong if x != x.rstrip()], [], "khoảng trắng cuối dòng")
            khoa = [DC._chuan(m["key"]) for m in muc]
            self.assertTrue(all(a < b for a, b in zip(khoa, khoa[1:])), f"thứ tự: {khoa}")
    def test_ban_ke(self):
        khoa, ke = doc_khoa(), doc_ban_ke()
        for t, m in ke.items():
            if m.get("ban_ghim") is not None:
                self.assertIn(t, khoa)
                self.assertEqual([khoa[t][x] for x in ("owner_source", "pin", "approved_version")], [CK, *[m["ban_ghim"]] * 2], t)
        for t, m in khoa.items():
            if m["owner_source"] == CK:
                self.assertIn(t, ke)
                self.assertEqual(m["pin"], ke[t].get("ban_ghim"), t)
        al = ke.get("actionlint", {})
        self.assertEqual((al.get("ban_ghim"), pin_al(khoa)), ("1.7.7", "1.7.7"))
        cai = al.get("cai")
        moi_truong = cai.get("moi_truong") if isinstance(cai, dict) else None
        nhan = f"cai.moi_truong: {moi_truong!r}"
        self.assertTrue(isinstance(moi_truong, dict) and all(isinstance(k, str) for k in moi_truong), nhan)
        # Windows gộp `al_ver` với `AL_VER`, Linux chỉ đọc `AL_VER`: đòi đúng một khóa, đúng chữ hoa
        self.assertEqual([k for k in moi_truong if k.upper() == "AL_VER"], ["AL_VER"], nhan)
        v = moi_truong["AL_VER"]
        self.assertTrue(type(v) is str and v == pin_al(khoa), f"cai.moi_truong.AL_VER: {v!r}")
    def test_yeu_cau(self):
        khoa, yeu_cau = doc_khoa(), doc_yeu_cau()
        for t, menh_de in yeu_cau.items():
            self.assertIn(t, khoa)
            pin = khoa[t]["pin"]
            if khoa[t]["owner_source"] == REQ and pin is not None:
                self.assertEqual(menh_de, [("==", pin)], t)
                self.assertNotIn("*", pin)
            else:
                self.assertEqual([m for m in menh_de if m[0] in ("==", "===")], [], f"{t}: hai chủ sở hữu pin")
        self.assertEqual({t for t, m in khoa.items() if m["owner_source"] == REQ} - yeu_cau.keys(), set())
        self.assertEqual(khoa.get("cffi", {}).get("transitive_of"), "pypdf")
    def test_al_ver(self):
        pin, tep = pin_al(doc_khoa()), giai_ma(cac_workflow)
        self.assertTrue(tep, "không có workflow nào")
        # khóa so bằng upper(): Windows coi `al_ver` và `AL_VER` là một biến
        thay = [(p.name, k, v) for p in tep for e in cac_env(p.name, giai_ma(_nap_yaml, p)) for k, v in e.items() if k.upper() == "AL_VER"]
        self.assertTrue(thay, "không có env.AL_VER nào")
        self.assertEqual([x for x in thay if not (type(x[2]) is str and x[2] == pin)], [])
    def test_tap_khoa(self):
        khoa, khai = doc_khoa(), doc_ban_ke().keys() | doc_yeu_cau().keys()
        self.assertEqual(khoa.keys(), {DC._chuan(m["key"]) for m in doc_nguon()[1]})
        self.assertEqual(khai - khoa.keys(), set())
        for t, m in khoa.items():
            if t not in khai: self.assertEqual(m["owner_source"], CI, t)
            if m["owner_source"] == CI:
                self.assertTrue(DC._chuoi_sach(m["pin"]) and m["pin"] == m["approved_version"] and m["verified"] is True, t)
                self.assertTrue(DC._chuoi_sach(m["evidence_ref"]) and DC._chuoi_sach(m["rationale"]), t)
    def test_cach_ly(self):
        self.assertEqual(VET_SAU, VET_DAU)  # gồm cả "test_doi_chieu": vắng trước khi nạp thì vẫn vắng
        truoc = vet_nap()
        chay_trong(moc_chup(), nap("danh_muc_khoa"))
        self.assertEqual(vet_nap(), truoc)
        self.assertEqual(vet_nap(), VET_CHAY or VET_SAU)  # rò từ ca chạy TRƯỚC ca này cũng phải lộ
        for t in ("danh_muc_khoa", "doi_chieu"): self.assertNotIn(t, sys.modules)

class A3(Goc):
    def test_doi_chung_bo_chan(self):
        for ham, ten in [*((lambda c=c, t=t: getattr(c, t)(), t) for c, t in CHAN), (lambda: subprocess.run(["tl-x"]), "Popen")]:
            with bo_chan() as dem: self.assertRaises(BiChan, ham)
            self.assertEqual(dem, {ten: 1})
    def test_khong_goi_ngoai(self):
        def anh():
            return sorted(os.listdir(GOC / "ops")), {p: p.read_bytes() for d in (TM, WF) for p in d.iterdir() if p.is_file()}, \
                BAN_KE.read_bytes(), YEU_CAU.read_bytes()
        ten, truoc = unittest.defaultTestLoader.getTestCaseNames(A2), anh()
        self.assertEqual(len(ten), 6)
        with bo_chan() as dem:
            for giay in (0, 604800, 604801): chay_trong(moc_chup(giay))
            for t in ten: getattr(A2(t), t)()
        self.assertEqual(dem, {})
        self.assertEqual(anh(), truoc)

CI_NHO = """name: ci
on: push
env: {AL_VER: 1.7.7}  # goc
jobs:
  a:
    runs-on: ubuntu-latest
    env: {AL_VER: 1.7.7}  # job
    steps:
      - run: "true"
        env: {AL_VER: "1.7.7"}  # step
      - uses: actions/checkout@v4
  b: {uses: ./.github/workflows/x.yml}
"""
SAO = ("ops/cong_cu.py", "ops/cong_cu.yaml", "requirements.txt", *(f"ops/tool_manager/{t}" for t in (
    "doi_chieu.py", "danh_muc_khoa.py", "test_doi_chieu.py", "khoa_cong_cu.json", "theo_doi_nguon.json", "test_khoa_thuc_te.py")))

def bang_dot_bien():
    """→ [(tên, [(tệp, chuỗi gốc | None = cả tệp, chuỗi thay | hàm)], ca phải đỏ; A2 đỏ thì khong_goi_ngoai đỏ theo)]."""
    K, N, D, B, R, W = SAO[6], SAO[7], SAO[4], SAO[1], SAO[2], ".github/workflows/ci.yml"
    dong = {t: {m["key"]: json.dumps(m, ensure_ascii=False) for m in ds} for t, ds in (
        (K, doc_muc(KHOA, "entries", TRUONG)[1]), (N, doc_nguon()[1]))}
    def sua(tep, ten, **moi): return tep, dong[tep][ten], json.dumps({**json.loads(dong[tep][ten]), **moi}, ensure_ascii=False)
    def dao(tep):
        a, b = dong[tep]["actionlint"], dong[tep]["bash"]
        return tep, f"{a},\n    {b}", f"{b},\n    {a}"
    def bo(tep): return tep, f'    {dong[tep]["ruff"]},\n', ""
    def ma(**khoa):  # công cụ ma, thêm đồng bộ vào hai tệp
        cuoi = [(t, dong[t]["shellcheck"]) for t in (K, N)]
        moi = {"key": "zz-ma", "pin": None, "approved_version": None, "verified": False, "evidence_ref": None,
               "transitive_of": None, "rationale": "r", **khoa}
        them = moi, {**json.loads(cuoi[1][1]), "key": "zz-ma"}
        return [(t, x, f"{x},\n    {json.dumps(m)}") for (t, x), m in zip(cuoi, them)]
    def al(cu, moi, nhan): return W, f"{{AL_VER: {cu}}}  # {nhan}", moi
    ghim = sua(K, "pypdf", pin="7.4.2", approved_version="7.4.2", verified=True, evidence_ref="r")
    a1, doc_k = "trong_han qua_han", "ve_sinh ban_ke yeu_cau al_ver tap_khoa"
    v12, Y, moi_truong = "{AL_VER: 1.7.12}", "PyYAML>=6.0\n", ', moi_truong: {AL_VER: "1.7.7"}'
    nap_dc = "    spec.loader.exec_module(mod)\n"
    def ro(ten, tep, lenh): return f"14 {ten}", [(tep, nap_dc, f"{nap_dc}    {lenh}\n")], "cach_ly"
    return [
        ("1", [(K, None, lambda b: b"\xef\xbb\xbf" + b)], f"{a1} {doc_k}"),
        *((f"2 {t[17:]}", [(t, None, lambda b: b.replace(b"\n", b"\r\n"))], "ve_sinh") for t in (K, N)),
        ("3a", [(K, None, lambda b: b[:-1])], "ve_sinh"), ("3b", [(K, None, lambda b: b + b"\n")], "ve_sinh"),
        ("3c", [(K, '{"key": "git", ', '{"key": "git",\n      ')], "ve_sinh"),
        ("4 lock", [dao(K)], "ve_sinh"), ("4 watch", [dao(N)], "ve_sinh"),
        ("5a", [(K, '{"key": "git", ', '{"key": "git", "key": "git", ')], f"{a1} {doc_k}"),
        ("5b", [(K, '"schema_version": 1', '"schema_version": NaN')], f"{a1} {doc_k}"),
        ("6 lock", [bo(K)], f"{a1} tap_khoa"), ("6 watch", [bo(N)], "trong_han tap_khoa"),
        ("7", [sua(N, "actionlint", checked_at_utc="2026-12-24T08:37:01Z")], a1),
        ("7 tran bien", [(N, None, lambda b: re.sub(rb'"checked_at_utc": "[^"]*"', b'"checked_at_utc": "9999-12-31T00:00:00Z"', b, count=1))],
         f"{a1} khong_goi_ngoai"),
        ("8 pin", [sua(K, "actionlint", pin="1.7.12", approved_version="1.7.12")], f"{a1} ban_ke al_ver"),
        ("8 rationale", [sua(K, "actionlint", rationale=None)], a1),
        ("9 jsonschema", [sua(K, "jsonschema", pin="4.25.0", approved_version="4.25.0")], f"{a1} ban_ke"),
        ("9 PyYAML", [sua(K, "PyYAML", approved_version="6.0.5")], f"{a1} tap_khoa"),
        ("10a", [(B, moi_truong, moi_truong.replace("1.7.7", "1.7.12"))], "ban_ke"), ("10b", [(B, moi_truong, "")], "ban_ke"),
        *((f"10b {x}", [(B, moi_truong, f", moi_truong: {{{y}}}")], "ban_ke") for x, y in (
            ("hai khoa", 'AL_VER: "1.7.7", al_ver: "1.7.12"'), ("chu thuong", 'al_ver: "1.7.7"'), ("khoa so", 'AL_VER: "1.7.7", 1: "bad"'))),
        ("10c", [(B, "\ncong_cu:\n", "\ncong_cu_x:\n")], f"{a1} ban_ke tap_khoa"),
        ("10d", [(B, "\ncong_cu:\n", "\ncong_cu: [\n")], f"{a1} ban_ke tap_khoa"),
        ("11a goc", [al("1.7.7", v12, "goc")], "al_ver"), ("11a job", [al("1.7.7", v12, "job")], "al_ver"),
        ("11a step", [al('"1.7.7"', v12, "step")], "al_ver"), ("11b", [(W, None, lambda b: b.replace(b"AL_VER", b"KHAC"))], "al_ver"),
        ("11c khoa", [(W, "jobs:\n", "? [a]\n: 1\njobs:\n")], "al_ver"),
        ("11c", [(W, "jobs:\n", "jobs: [\n")], "al_ver"),("11d float", [al("1.7.7", "{AL_VER: 1.7}", "job")], "al_ver"),
        ("11d bool", [al('"1.7.7"', "{AL_VER: true}", "step")], "al_ver"),
        ("11e", [al("1.7.7", '{AL_VER: "1.7.12", AL_VER: "1.7.7"}', "job")], "al_ver"),
        ("11f job", [al("1.7.7", '"bad"', "job")], "al_ver"), ("11f step", [al('"1.7.7"', '"bad"', "step")], "al_ver"),
        ("11g", [(".github/workflows/extra.yaml", None, lambda _b: b'env: {al_ver: "1.7.12"}\njobs: {a: {uses: x}}\n')], "al_ver"),
        ("12a", [sua(K, "cffi", transitive_of=None)], "yeu_cau"), ("12b", [(R, Y, "PyYAML==6.0.5\n")], "yeu_cau"),
        ("12c", [(R, Y, Y + "foo>=1.0\n")], "yeu_cau tap_khoa"), ("12d", [(R, Y, Y + "-r extra.txt\n")], "yeu_cau tap_khoa"),
        ("12e", [(R, Y, "PyYAML>=6.0,==6.0.5\n")], "yeu_cau"), ("12f", [(R, Y, "PyYAML==6.0.5\n" + Y)], "yeu_cau tap_khoa"),
        ("12g co", [(R, Y, "PyYAML>=6.0 -r extra.txt\n")], "yeu_cau tap_khoa"),
        ("12g trang", [(R, Y, "PyYAML>=\N{IDEOGRAPHIC SPACE}6.0\n")], "yeu_cau tap_khoa"),
        ("12g url", [(R, Y, "PyYAML @ https://example.invalid/x.whl\n")], "yeu_cau tap_khoa"),
        # requirements.txt là chủ của pin: `==<pin>` đạt (A1 đỏ vì phân bố đổi), mọi dạng khác đỏ ở yeu_cau
        ("12h dat", [ghim, (R, "pypdf>=4.0\n", "pypdf==7.4.2\n")], "trong_han"),
        *((f"12h {x}", [ghim, (R, "pypdf>=4.0\n", f"pypdf{x}\n")], "trong_han yeu_cau") for x in (">=4.0", "===7.4.2", "==7.4.*")),
        ("13a", ma(owner_source=CK), f"{a1} ban_ke tap_khoa"), ("13b", ma(owner_source=REQ), f"{a1} yeu_cau tap_khoa"),
        ("13c", ma(owner_source=CI), f"{a1} tap_khoa"),
        ro("modules", D, "sys.modules['doi_chieu'] = mod"), ro("path", D, "sys.path.append('tl-x')"),
        # tên ngoài danh sách cấm cứng; `setdefault` giữ nguyên đối tượng nên chỉ mốc VET_CHAY thấy được
        ro("spec", D, "sys.modules[spec.name] = mod"), ro("setdefault", D, "sys.modules.setdefault('doi_chieu_leaked', mod)"),
        ro("cong_cu", SAO[3], "sys.modules['cong_cu'] = mod"),
        # khóa có sẵn bị tráo đối tượng: chỉ phép so định danh thấy được
        ro("trao", D, "y = type(sys)('yaml'); y.__dict__.update(mod.yaml.__dict__); sys.modules['yaml'] = y"),
        ("A3", [(D, nap_dc, nap_dc + "    with __import__('contextlib').suppress(Exception): __import__('subprocess').run(['tl-x'])\n")], "khong_goi_ngoai")]

class A4(Goc):
    def chay_ban_sao(self, goc, sua=()):
        for t in SAO:
            (goc / t).parent.mkdir(parents=True, exist_ok=True)
            (goc / t).write_bytes((GOC / t).read_bytes())
        (goc / ".github/workflows").mkdir(parents=True)
        (goc / ".github/workflows/ci.yml").write_bytes(CI_NHO.encode())
        for tep, cu, moi in sua:
            nd = (goc / tep).read_bytes() if (goc / tep).exists() else b""
            if cu is not None: self.assertEqual(nd.count(cu.encode()), 1, (tep, cu))
            (goc / tep).write_bytes(moi(nd) if cu is None else nd.replace(cu.encode(), moi.encode()))
        kq = subprocess.run([sys.executable, "-B", "-m", "unittest", *(f"ops.tool_manager.test_khoa_thuc_te.A{c}" for c in (1, 2, 3))],
                            cwd=goc, capture_output=True, timeout=300)
        ra = kq.stderr.decode("utf-8", "replace").replace("\r\n", "\n")
        do = re.findall(r"^FAIL: test_(\w+)", ra, re.M)
        # ERROR, skipped và ngoại lệ vô can đều là tín dụng giả; MỖI ca đỏ phải chết bằng đúng một ChotDo
        gia = re.findall(r"^ERROR: .*|skipped=\d+|^[\w.]*(?:Name|Syntax|Type|Key|Attribute|Index|Import)Error\b", ra, re.M)
        return kq.returncode, set(do), gia, bool(do) and len(re.findall(r"^[\w.]*\bChotDo: ", ra, re.M)) == len(do)
    def test_dot_bien(self):
        bang = bang_dot_bien()
        with tempfile.TemporaryDirectory() as tam:
            goc = Path(tam).resolve()
            self.assertEqual(self.chay_ban_sao(goc / "nen"), (0, set(), [], False))
            with concurrent.futures.ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as be:
                kq = list(be.map(lambda i: self.chay_ban_sao(goc / str(i), bang[i][1]), range(len(bang))))
        for (ten, _sua, dich), k in zip(bang, kq):
            print(f"A4 {ten}: rc={k[0]} do={sorted(k[1])}", file=sys.stderr)
            dich = set(dich.split())
            if dich - {"trong_han", "qua_han"}: dich.add("khong_goi_ngoai")  # ca này chạy lại trọn A2, không chạy khẳng định của A1
            with self.subTest(ten): self.assertEqual(k, (1, dich, [], True))

#!/usr/bin/env python3
"""kiem-dong-wp-gate-a1 (#1878) — phản chứng của ops/kiem_dong_wp_gate.py (đặc tả r2, mục 6: N1–N25, N14b, N16b, N27; tệp này là N26).
Kho git tạm có remote bare, GitHub giả và cổng giả GIỮ TRẠNG THÁI: chúng tính câu trả lời từ thứ nhận được và ghi nhật ký; ca đọc nhật ký.
Mỗi ca, mỗi đột biến chạy trong một tiến trình con (đột biến trên BẢN SAO TẠM). GIET chỉ khi con thoát 0, stdout và stderr rỗng, tệp kết quả
đúng `TIN_HIEU <ca đích>`, mà tín hiệu ấy chỉ `BoiCanh.chot` ném ra. `loi_bat_ngo` ca không khai trước là lỗi giàn ⇒ HONG, không phải GIET.
Không cờ ⇒ bốn dòng; `--chi-tiet` thêm mỗi ID một dòng; `--ca TEN TEP` là đường của tiến trình con."""
import contextlib, functools, hashlib, http.server, importlib.util, io, json, os, pathlib, re, runpy, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")
ROOT = pathlib.Path(__file__).resolve().parents[1]
P, T, R = "ops/kiem_dong_wp_gate.py", "ops/kiem_dong_wp_gate_test.py", ".claude/dev/ci_dang_ky_test.py"
CONG, LAUNCHER = ".claude/dev/packet_loop.py", ".claude/dev/launcher.py"
SO_DOT_BIEN = 304  # đặc tả mục 6; bỏ một đột biến khỏi bảng ⇒ TONG: DO
BI_MAT = re.compile(r"(?i)TOKEN|PAT(?!H)|SECRET|KEY|AUTH|^GIT_CONFIG_")  # giữ PATH; bỏ GIT_CONFIG_KEY_n mà để lại COUNT thì git nào cũng trả 128
TEN_WIN = re.compile(r'(?i)(^|/)((con|prn|aux|nul|(com|lpt)[1-9¹²³]) *(\.[^/]*)?|[^/]*[. ])(/|$)|[<>:"|?*\\]')  # tên git hay Windows từ chối
def nap_mo_dun(ten, tep):
    sys.path.insert(0, str((ROOT / tep).parent))
    spec = importlib.util.spec_from_file_location(ten, ROOT / tep)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

C = nap_mo_dun("kdwg", P)
class TinHieuChotCa(AssertionError):
    def __init__(self, ca, msg):
        super().__init__(f"{ca}: {msg}")
        self.ca = ca
class LoiTiem(RuntimeError):
    """Lỗi do ca tiêm; mã đang kiểm không tạo ra được."""
# ---------------------------------------------------------------- hằng và bộ dựng đầu vào (kỳ vọng là hằng của test, không lấy từ mã đang kiểm)
CK, BOT, URL = "ducthangho", "github-actions[bot]", "https://github.com/o/r/issues/1"
M, M2, VANG = "a" * 40, "b" * 40, "c" * 40
T60, SPEC, LEASE = "docs/adr/0060-dieu-kien-merge-va-moc-ready.md", "ops/specs/s.md", "ops/leases/wp1.yaml"
DAC_TA, DT2 = "đặc tả\n".encode(), b"dac ta hai\n"
BO = object()  # khoá vắng hẳn
ISSUE = {"number": 1, "html_url": URL}
def sha(b): return hashlib.sha256(b).hexdigest()
def bo(d): return {a: b for a, b in d.items() if b is not BO}
def rao(nhan, nd): return f"```{nhan}\n{nd}\n```"
def J(nd): return rao("json", nd)
def Y(nd): return rao("yaml", nd)
def ls(**k):
    d = {"packet_issue": 1, "packet_id": "wp1", "lease_id": "wp1-r1-g1", "revision": 1, "generation": 1, "spec_path": SPEC, "spec_hash": sha(DAC_TA)}
    return "".join(f"{a}: {json.dumps(b)}\n" for a, b in bo({**d, **k}).items()).encode()
def m8(**k):  # giá trị là CHỮ YAML; BO = vắng
    d = {"packet": "wp1", "merge_commit": M, "tree_m": M, "lease_cuoi": "wp1-r1-g1"}
    return "\n".join(f"{a}: {b}" for a, b in bo({**d, **k}).items())
def don(dot=1, **k):
    d = {"schema": "don_rac.v1", "packet": 1, "dot": dot, "luc_utc": "2026-12-01T00:00:00Z", "lenh": "nhanh", "che_do": "ap_dung",
         "ban_ghi_m8": URL + "#issuecomment-1", "nha_lease": None, "muc": []}
    return json.dumps(bo({**d, **k}), indent=1)
def cm(i, body, login=CK, **k):
    n = int(i)
    return bo({"id": i, "created_at": f"2026-12-01T00:{n // 60:02d}:{n % 60:02d}Z", "html_url": f"{URL}#issuecomment-{i}", "body": body,
               "user": {"login": login}, **k})
def g(*a, cwd=None, nhap=None):
    r = subprocess.run(["git", *map(str, a)], cwd=cwd, input=nhap, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"giàn: git {a}: {r.stderr!r}")
    return r.stdout.decode().strip()
def nap(kho, *cs):
    """Một lượt `git fast-import`: mỗi commit = (ref, cha, {đường dẫn: byte | (mode, byte) | None = xoá}); cha là số thứ tự trong lượt hay None."""
    b = b""
    for i, (ref, cha, tep) in enumerate(cs, 1):
        b += f"reset {ref}\ncommit {ref}\nmark :{i}\ncommitter t <t@t> {1700000000 + i} +0000\ndata 0\n".encode()
        b += f"from :{cha}\n".encode() if cha else b""
        for p, nd in tep.items():
            if TEN_WIN.search(p):
                raise RuntimeError(f"giàn: đường dẫn không dựng được trên Windows: {p}")
            mode, nd = nd if type(nd) is tuple else ("100644", nd)
            b += f"D {p}\n".encode() if nd is None else f"M {mode} inline {p}\ndata {len(nd)}\n".encode() + nd + b"\n"
    return g("fast-import", "--quiet", "--force", cwd=kho, nhap=b + "".join(f"get-mark :{i + 1}\n" for i in range(len(cs))).encode()).split()

# Cổng giả nằm trên master của remote: ghi nhật ký mọi thứ nhận được, rồi mặc định kết luận theo CHÍNH tệp M8 nó đọc.
CONG_GIA = '''import json, os, re, subprocess, sys, time
a, goc, ban = sys.argv[1:], os.environ["KDWG_GIA"], "master"
co = list(zip(a[1::2], a[2::2]))
tep = [[k, open(v, "rb").read().decode("utf-8")] for k, v in co if k != "--root"]
with open(os.path.join(goc, "nk"), "a") as f:
    f.write(json.dumps({"ban": ban, "lenh": a[0], "co": co, "tep": tep, "cwd": os.getcwd(), "utf8": os.environ.get("PYTHONUTF8"),
                        "stdin": sys.stdin.read()}) + "\\n")
t = json.load(open(os.path.join(goc, "tra"), encoding="utf-8"))
if t["ngu"]:
    subprocess.Popen([sys.executable, "-c", "import sys, time\\nfor _ in range(120):\\n open(sys.argv[1], 'a').write('x'); time.sleep(0.1)", os.path.join(goc, "nhip")])
    time.sleep(t["ngu"])
def gt(k): return re.search(rf"^{k}: *(.*)$", tep[0][1], re.M)[1].strip().strip('"')
if t["ra"] is None:
    t["ra"] = f"ĐÓNG ĐƯỢC WP {gt('packet')} — merge {gt('merge_commit')}\\n"
don = [v for k, v in co if k == "--bien-nhan-don"]
sys.stdout.buffer.write(t["ra"].encode("utf-8"))
sys.stderr.buffer.write(t["loi"].replace("{don}", don[-1] if don else "").encode("utf-8"))
sys.exit(t["rc"])
'''
class BoiCanh:
    def __init__(s, ten, td):
        s.ten, s.td, s.dem = ten, pathlib.Path(td), 0
        s.tam = s.td / "tam"
        s.tam.mkdir()
        tempfile.tempdir = str(s.tam)
    def chot(s, dk, msg=""):
        if not dk:
            raise TinHieuChotCa(s.ten, msg)
    @functools.cached_property
    def kho(s):
        """master: o[0] gốc có 0060 · o[1] xoá · o[2] không có, cha cũng không · o[3] land 0060 · o[4] đỉnh; o[5] nhánh phụ · o[6] chỉ ở tag chú thích."""
        xa, kho, ma = s.td / "xa.git", s.td / "kho", "refs/heads/master"
        g("init", "-q", "--bare", "-b", "master", xa)
        s.o = nap(xa, (ma, None, {T60: b"goc"}), (ma, 1, {T60: None, "a": b"1"}), (ma, 2, {"a": b"2"}), (ma, 3, {T60: b"land"}),
                  (ma, 4, {CONG: CONG_GIA.encode(), LAUNCHER: b"x", SPEC: DAC_TA, LEASE: ls()}), ("refs/heads/nhanh/phu", 3, {T60: b"phu"}),
                  ("refs/tam/l", 5, {"a": b"3"}))
        g("tag", "-a", "-m", "x", "luu-tru/x", s.o[6], cwd=xa)
        g("update-ref", "-d", "refs/tam/l", cwd=xa)
        g("clone", "-q", xa, kho)
        return kho
    def lease(s, dac_ta=None, nd=None, duong=LEASE, mode="100644", **k):
        """Commit cục bộ ngoài các ref QR so, mang lease và (khi có) bản đặc tả; `spec_hash` theo bản ấy."""
        k = k if dac_ta is None else {"spec_hash": sha(dac_ta), **k}
        return nap(s.kho, ("refs/tam/l", None, {duong: (mode, ls(**k) if nd is None else nd), **({} if dac_ta is None else {SPEC: dac_ta})}))[0] + ":" + duong
    def doc_vao(s, cms=(), trang=None, issue=None):
        """Ghi một thư mục readback; `trang` = {tên tệp: byte hay đối tượng} thay hẳn bố cục mặc định (một trang rồi [])."""
        s.dem += 1
        d = s.td / f"r{s.dem}"
        d.mkdir()
        cs = [cm(n, c) if type(c) is str else c for n, c in enumerate(cms, 1)]
        if trang is None:
            trang = {"comments_p001.json": cs, "comments_p002.json": []} if cs else {"comments_p001.json": []}
        for ten, nd in {"issue.json": ISSUE if issue is None else issue, **trang}.items():
            (d / ten).write_bytes(nd if type(nd) is bytes else json.dumps(nd).encode())
        return d
    def goi(s, ham, lbn=()):
        """Chạy `ham()` tại chỗ, trả (kết quả, stdout, stderr). `loi_bat_ngo` có tên lớp ngoài `lbn` là lỗi giàn, không phải tín hiệu của ca."""
        ra, loi = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi):
            rc = ham()
        ma = re.search(r"(?:loi_bat_ngo|ngoại lệ bất ngờ): (\w+)", loi.getvalue())
        if ma and ma[1] not in lbn:
            raise RuntimeError(f"giàn: loi_bat_ngo {ma[1]}")
        return rc, ra.getvalue(), loi.getvalue()
    def chay(s, *cms, lease=None, tra=None, lbn=(), tim=None, giu_tam=False, **vao):
        """Một lượt quyết định. Trả (rc, JSON, nhật ký cổng giả); mọi lượt đòi đúng một dòng stdout và thư mục tạm đã xoá."""
        kho, d = s.kho, s.doc_vao(cms, **vao)
        s.gia = s.td / f"g{s.dem}"
        s.gia.mkdir()
        (s.gia / "tra").write_text(json.dumps({"rc": 0, "ra": None, "loi": "", "ngu": 0, **(tra or {})}), encoding="utf-8")
        os.environ["KDWG_GIA"] = str(s.gia)
        co = ["--issue", "1", "--readback", str(d), "--lease", lease or f"{s.o[4]}:{LEASE}", "--root", str(kho)]
        rc, s.tho, _ = s.goi(lambda: C.xuat(C.quyet_dinh(str(kho), 1, str(d), tim)) if tim else C.main(co), lbn)
        s.chot(len(s.tho.splitlines()) == 1, ("stdout", s.tho))
        s.chot(giu_tam or not os.listdir(s.tam), "còn thư mục tạm")
        nk = s.gia / "nk"
        return rc, json.loads(s.tho), [json.loads(x) for x in nk.read_text().splitlines()] if nk.exists() else []
    def ra(s, mong, *cms, **k):
        """`mong`: DAT · DO:<mã> · <mã KHONG_DO_DUOC>. Dừng trước cổng thì nhật ký cổng phải có 0 lời gọi."""
        rc, j, nk = s.chay(*cms, **k)
        qd, ma, ma_thoat = ("DAT", None, 0) if mong == "DAT" else ("DO", mong[3:], 12) if mong[:3] == "DO:" else ("KHONG_DO_DUOC", mong, 10)
        s.chot((j.get("quyet_dinh"), j.get("ma_ly_do"), rc) == (qd, ma, ma_thoat), (mong, rc, j, cms, k))
        s.chot(len(nk) == (mong == "DAT" or "cong_" in mong), ("số lần gọi cổng", len(nk), mong))
        return j, nk
    def di(s, bb, bien_nhan, *cms, mien=None, canh=None, **k):
        """Vế "đi tiếp": DAT, và cổng nhận đúng byte khối M8 `bb`, đúng dãy biên nhận, đúng comment miễn; `canh` = số comment phải có trong canh_bao (None: rỗng)."""
        j, nk = s.ra("DAT", *cms, **k)
        t = {co: [x for c, x in nk[0]["tep"] if c == co] for co in ("--bien-ban", "--bien-nhan-don", "--chu-kho-comment")}
        s.chot(t["--bien-ban"] == [bb] and t["--bien-nhan-don"] == bien_nhan, ("cổng nhận", t, bb, bien_nhan))
        s.chot(t["--chu-kho-comment"] == ([json.dumps(mien)] if mien else []) and j["mien_url"] == (mien and mien["html_url"]), ("miễn", t, j))
        s.chot(any(f"#issuecomment-{canh}:" in x for x in j["canh_bao"]) if canh else not j["canh_bao"], ("canh_bao", canh, j))
        return j, nk
def KHAI(L): return f"x\ndieu_kien_merge: ADR-0060@{L}\ny\n"
# ---------------------------------------------------------------- N1–N6: đặc tả
def rkdw_ap_0_1_dong(s):
    for dt in (b"khong co dong khai\n", KHAI(s.kho and s.o[3]).encode()):
        s.di(m8(), [], Y(m8()), lease=s.lease(dt))
def rkdw_ap_2_dong_va_sai_mau(s):
    L = s.kho and s.o[3]
    for dt in (KHAI(L) + "dieu_kien_merge: khac\n", KHAI(L + " x"), KHAI(L + "\r")):
        s.ra("DO:dieu_kien_merge_sai", Y(m8()), lease=s.lease(dt.encode()))
def rkdw_ap_ba_phep_do(s):
    for L in (s.kho and s.o[2], s.o[4], s.o[5], s.o[0]):  # (a) tại OID vắng tệp · (b) cha đã có · (c) nhánh phụ · (d) commit gốc
        s.ra("DO:dieu_kien_merge_sai", Y(m8()), lease=s.lease(KHAI(L).encode()))
def rkdw_dac_ta_truong(s):
    for k in [{"spec_hash": x} for x in (BO, "a" * 63, sha(DAC_TA).upper())] + [{"spec_path": x} for x in ("", ".", "a//b", "../x", "/x", "a\\b", " " + SPEC)]:
        s.ra("khong_doc_duoc_dac_ta", Y(m8()), lease=s.lease(**k))
def rkdw_dac_ta_spec_ref(s):
    o, h1, h2 = nap(s.kho, ("refs/tam/s", None, {SPEC: DT2}))[0], sha(DAC_TA), sha(DT2)
    def L(ref, h=h2, **k): return s.lease(spec_hash=h, spec_ref=ref, **k)
    nh = "refs/heads/ops/x@"
    s.di(m8(), [], Y(m8()), lease=L(nh + o, spec_sha256_required=h2))
    for mong, x in (("DO:spec_ref_sai", L(None)), ("DO:spec_ref_sai", L(nh[:-1])), ("DO:spec_ref_sai", L("refs/heads/a..b@" + o)),
                    ("DO:spec_hash_lech", L(nh + o, spec_sha256_required=h1)), ("DO:spec_hash_lech", L(nh + s.o[4])),
                    ("khong_doc_duoc_dac_ta", L(nh + VANG, h1)), ("khong_doc_duoc_dac_ta", L(nh + s.o[3], h1))):  # master có bản đúng h1
        s.ra(mong, Y(m8()), lease=x)
def rkdw_dac_ta_legacy(s):
    o, kc = nap(s.kho, ("refs/tam/s", None, {SPEC: DT2}))[0], s.lease(spec_hash=sha(DT2))
    s.di(m8(head_da_review=o), [], Y(m8(head_da_review=o)), lease=kc)
    for x in (s.lease(DT2), s.lease(), s.lease(DT2, spec_sha256_required=None)):  # chỉ ở commit lease · chỉ ở master · khoá null không xét
        s.di(m8(), [], Y(m8()), lease=x)
    g("update-ref", "--no-deref", "HEAD", o, cwd=s.kho)
    s.ra("DO:spec_hash_lech", Y(m8(head_da_review="HEAD")), lease=kc)
    s.ra("khong_doc_duoc_dac_ta", Y(m8(head_da_review=VANG)), lease=kc)
    s.ra("khong_doc_duoc_dac_ta", Y(m8()), lease=s.lease(spec_path="ops/specs/khong-co.md"))
    s.ra("DO:spec_hash_lech", Y(m8(head_da_review=o)), lease=s.lease(spec_hash="0" * 64))
# ---------------------------------------------------------------- N7–N10: ref, lease, mối nối A2
def tiem_git(chu, kq):
    """Tiêm vào `_chay` cho lệnh git có `chu`: ném `kq` nếu là ngoại lệ, không thì trả nó làm rc."""
    goc = C._chay
    def gia(lenh, *a, **k):
        if chu not in lenh:
            return goc(lenh, *a, **k)
        if isinstance(kq, Exception):
            raise kq
        return kq
    return patch.object(C, "_chay", gia)
def rkdw_ref(s):
    kho, xa, m = s.kho, s.td / "xa.git", Y(m8())
    s.di(m8(), [], m)  # có origin/HEAD, và tag chú thích sinh dòng ^{}
    phu, tag = "refs/remotes/origin/nhanh/phu", "refs/tags/luu-tru/x"
    for ref, cu, moi, dem in ((phu, s.o[5], None, "thiếu 1 cặp, thừa 0"), (tag, g("rev-parse", tag, cwd=kho), None, "thiếu 1 cặp, thừa 0"),
                              (phu, s.o[5], s.o[3], "thiếu 1 cặp, thừa 1"), (phu + "2", None, s.o[3], "thiếu 0 cặp, thừa 1")):
        g("update-ref", *([ref, moi] if moi else ["-d", ref]), cwd=kho)
        j, _ = s.ra("ref_lech", m)
        s.chot(dem in j["ly_do"] and "git fetch --prune origin '+refs/heads/*:refs/remotes/origin/*'" in j["ly_do"], j)
        g("update-ref", *([ref, cu] if cu else ["-d", ref]), cwd=kho)
    (kho / ".git/shallow").write_bytes(s.o[3].encode() + b"\n")
    s.ra("kho_nong", m)
    (kho / ".git/shallow").unlink()
    for chu, kq in (("--is-shallow-repository", 128), ("ls-remote", subprocess.TimeoutExpired("git", 1))):
        with tiem_git(chu, kq):
            s.ra("git_loi", m, lbn=("TimeoutExpired",))
    g("remote", "set-url", "origin", s.td / "khong-co.git", cwd=kho)
    s.ra("git_loi", m)
    g("remote", "set-url", "origin", xa, cwd=kho)
    g("update-ref", "-d", "refs/heads/master", cwd=xa), g("update-ref", "-d", "refs/remotes/origin/master", cwd=kho)
    s.ra("ref_lech", m, lease=s.lease(DAC_TA))
def rkdw_lease_doi_so(s):
    kho, d = s.kho, s.doc_vao([Y(m8())])
    for x in (f"HEAD:{LEASE}", f"{s.o[4][:39]}:{LEASE}", f"{s.o[4]}:ops/specs/s.yaml", f"{s.o[4]}:ops/leases/../leases/wp1.yaml", f"{s.o[4]}:ops/leases/wp1.json"):
        rc, ra, _ = s.goi(lambda: C.main(["--issue", "1", "--readback", str(d), "--root", str(kho)] + (["--lease", x] if x else [])))
        s.chot(rc == 2 and ra == "", (x, rc, ra))
def rkdw_lease_blob(s):
    kho, m = s.kho, Y(m8())
    s.di(m8(), [], m, lease=s.lease(duong="ops/leases/nhanh_con/wp1.yml", mode="100755"))
    b = g("hash-object", "-w", "--stdin", cwd=kho, nhap=ls())
    g("update-index", "--add", "--cacheinfo", f"120000,{b},ops/leases/lk.yaml", cwd=kho)
    cay = g("write-tree", cwd=kho)
    for x in (g("commit-tree", "-m", "x", cay, cwd=kho) + ":ops/leases/lk.yaml", f"{cay}:{LEASE}", f"{VANG}:{LEASE}", f"{s.o[3]}:{LEASE}"):
        s.ra("lease_hong", m, lease=x)
    for nd in (b"x: &n 1\ny: *n\n" + ls(), b"a: [\n", b"- 1\n"):
        s.ra("lease_hong", m, lease=s.lease(nd=nd))
    for k, gt in (("packet_issue", ("1", 1.0, True, 2)), ("lease_id", (None, "", 5, "   ", " wp1 ")), ("packet_id", (5, "   ", " wp1 ")),
                  ("revision", (True,)), ("generation", (0,))):
        for v in gt:
            s.ra("lease_hong", m, lease=s.lease(**{k: v}))
def rkdw_moi_noi_a2(s):
    kho, m, goi = s.kho, Y(m8()), []
    L = f"{s.o[4]}:{LEASE}"
    R0 = {r: o for r, o in (x.split() for x in g("for-each-ref", "--format=%(refname) %(objectname)", cwd=s.td / "xa.git").splitlines())}
    def tim(*a):
        goi.append(a)
        return L
    s.ra("DAT", m)
    tho = s.tho
    s.ra("DAT", m, tim=tim)
    s.chot(s.tho == tho and goi == [(str(kho), 1, R0, None)], (goi, s.tho))
    for nha in (BO, None, 5, M[:39], "A" * 40, VANG):
        s.ra("DAT", m, J(don(1)), J(don(2, nha_lease=nha)), tim=tim)
        s.chot(goi[-1][3] == (VANG if nha == VANG else None), (nha, goi[-1]))
    def nem(*a): raise C.KhongDoDuoc("lease_mo_ho")
    s.ra("lease_mo_ho", m, tim=nem)
# ---------------------------------------------------------------- N11, N12: YAML và rào, đối chiếu cổng của cây
def rkdw_yaml(s):
    PL = nap_mo_dun("packet_loop_cay", CONG)
    def ket(f, b):
        try:
            return repr(f(b))
        except (ValueError, RecursionError) as e:
            if re.search("NameError|AttributeError|TypeError|UnboundLocal", str(e)):  # đột biến gãy vô can, không phải "bác"
                raise RuntimeError(f"giàn: {e}")
            return "BAC"
    for b in (b"a: true\nb: 'x'\nc: null", b"a: 1\na: 2", b"x: {b: 1, b: 2}", b"- {c: 1, c: 1}", b"a: &x 1\nb: *x", b"a: &x 1", b"1: a", b"a: 1\n---\nb: 2",
              b"a: 2026-12-24T00:00:00Z", b"a: 1_852", b"a: 1852.0", b"a: !!bool nope", b"a: [", b"a: \xff"):
        s.chot(ket(C.doc_yaml, b) == ket(PL._yaml_cay, b), (b, ket(C.doc_yaml, b), ket(PL._yaml_cay, b)))
def rkdw_rao(s):
    PL = nap_mo_dun("packet_loop_cay", CONG)
    for than, mong in (
            ("```yaml\r\na: 1\r\n```\r\nb", [(0, "yaml", "a: 1")]), ("```yaml\na\u2028```\nb\n```\nc", [(0, "yaml", "a\u2028```\nb")]),
            ("x\x0b```yaml\n```a\x0cb\x85c\rd\n```\ne", [(0, "a\x0cb\x85c\rd", "")]), ("```js`x\na\n", []), ("~~~ a`b\nc\n~~~\nd", [(0, "a`b", "c")]),
            ("````yaml\na\n```\nb\n````\nc", [(0, "yaml", "a\n```\nb")]), ("```yaml\na\n``` x\nb\n```\nc", [(0, "yaml", "a\n``` x\nb")]),
            ("```yaml\na\n~~~\nb\n```\nc", [(0, "yaml", "a\n~~~\nb")]), ("    ```yaml\na\n", []), ("```yaml\na\nb", [(0, "yaml", "a\nb")]),
            ("<!-- x\n```yaml\na\n```\n--> b\n```json\nc\n```", [(1, "json", "c")]), ("   ~~~YML  t=x \na\n   ~~~  \t\nb", [(0, "yml", "a")]),
            ("<!-- a --> b\n``` \t \ne\n```\n> ```yaml\nc\n<!-- d", [(0, "", "e")])):
        che, khoi = C.khoi_rao(than)
        s.chot(che == PL._che_khong_render(than.replace("\r\n", "\n"))[0], ("che", than, che))
        s.chot(khoi == mong, ("khối", than, khoi))
# ---------------------------------------------------------------- N13, N14, N14b: M8
def rkdw_m8(s):
    a, b = m8(), m8(merge_commit=M2)
    j, _ = s.di(b, [], Y(a), Y(b))
    s.chot((j["merge_commit"], j["m8_url"], j["packet"], j["lease_id"]) == (M2, URL + "#issuecomment-2", "wp1", "wp1-r1-g1"), j)
    s.di(b, [], cm(9, Y(b)), cm(5, Y(a), created_at=cm(9, "")["created_at"]))  # trùng giờ: id lớn hơn là mới hơn, dù đứng trước trong trang
    s.di(b, [], Y(a) + "\n" + Y(b))
    for nhan in ("YML", "yaml title=x"):
        s.di(b, [], Y(a), rao(nhan, b))
    s.di(b, [], Y(a), cm(2, Y(b), BOT))
    s.di(a, [], Y(a), cm(2, Y(b), "nguoi-la"))
    s.di(a, [], Y(a), rao("text", b), canh=2)
    s.di(a, [], Y(a), "<!--\n" + Y(b) + "\n-->")
    s.di(a, [], Y(a), Y(m8(packet="wp2", merge_commit=M2)), canh=2)
    for la in (ls().decode().strip(), "role: executor\nstatus: done", "schema: khac\nmuc:\n- dich: x\n  lease_cuoi: y"):  # lease · handoff · hình 8000643195
        s.di(a, [], Y(a), Y(la))
    s.ra("khong_co_m8", "không có khối nào")
def rkdw_m8_hong(s):
    a, hong = Y(m8()), Y("packet: [\nlease_cuoi: x")
    for x in (hong, Y(m8(merge_commit=BO)), Y(m8(packet=1852)), Y(m8(packet="[wp1]"))):
        s.ra("khoi_hong", a, x)
    s.ra("khoi_hong", hong)
    s.di(m8(), [], hong, a)
def rkdw_m8_duong_rong(s):
    a, b = Y(m8()), m8(merge_commit=M2)
    rong = ['""', '"   "', "null"]
    for k in ([{"packet": x} for x in ['""', '"   "', '"\u00a0"', '"\u200b"', BO, "null", '"#1846"', '" wp1 "', "WP1"]] + [{"packet": '""', "merge_commit": BO}]
              + [{"merge_commit": x} for x in rong + ["1234567890" * 4]] + [{"lease_cuoi": x} for x in rong + ["5", BO]]):
        s.ra("khoi_hong", a, Y(m8(**k)))
    for x in ("- lease_cuoi: x\n- a", "x: [\n  lease_cuoi: a", 'x: [\n"lease_cuoi": a', "x: [\nlease_cuoi : a"):  # danh sách; YAML hỏng: thụt, có nháy, cách dấu :
        s.ra("khoi_hong", a, Y(x))
    for x in (rao("", b), J(b), J(json.dumps({"packet": "wp1", "merge_commit": M2, "lease_cuoi": "x"}))):
        s.ra("khoi_hong", a, x)
    s.di(m8(), [], a, Y(m8(packet="wp2", merge_commit=BO)), canh=2)
# ---------------------------------------------------------------- N15, N16, N16b: don_rac.v1
def rkdw_don_rac(s):
    a, d1, d2, nl = m8(), don(1), don(2, nha_lease=VANG), m8(nha_lease=VANG, ghi_chu='"schema: don_rac.v1"')
    j, _ = s.di(a, [d1, d2], Y(a), J(don(1, lenh="cu")), J(d2), J(d1))
    s.chot(j["don_rac_url"] == [f"{URL}#issuecomment-{i}" for i in (4, 3)], j)
    for bo_qua in (don(1, che_do="chay_kho"), don(None, lenh="pr"), don(None, packet=None), don(1, packet=2), don(1, packet=2, che_do=""),
                   '{"schema": "khac.v1", "ghi": "don_rac.v1", "dot": 1}'):
        s.di(a, [d1, d2], Y(a), J(d1), J(d2), J(bo_qua))
    s.di(nl, [d1, d2], J(d1), J(d2), Y(nl))
    s.di(a, [d1, d2], Y(a), J(d1), J(d2), rao("text", d1), canh=4)
def rkdw_don_rac_hong(s):
    a, d1, d2, h = Y(m8()), J(don(1)), J(don(2)), J('{"schema": "don_rac.v1", ')
    s.ra("khoi_hong", a, d1, d2, h)
    s.ra("khoi_hong", a, d1, h, d2)
    s.di(m8(), [don(1), don(2)], a, h, d1, d2)
    s.ra("khoi_hong", a, h, d1)
    s.di(m8(), [don(1), don(2)], a, d2, J(don(1, che_do="")), d1)
    for x in ('[{"x": NaN}]', '[{"x": Infinity}]', '[{"a": 1, "a": 2}]', '["\ud800"]'):
        s.ra("khoi_hong", a, d1, d2, J(don(1).replace('"muc": []', '"muc": ' + x)))
    for x in (J(don(True)), J(don(3)), J(don(1, packet="1")), "```json\n" + don(1) + "```"):
        s.ra("khoi_hong", a, d1, d2, x)
def rkdw_don_rac_duong_rong(s):
    a, d1, d2, rong = m8(), don(1), don(2), ("", "  ", None, True, BO)
    yn = "schema: don_rac.v1\npacket: 1\nmuc:\n- dich: x\n  lease_cuoi: y"
    for x in ([J(don(1, schema=v)) for v in ("", "  ", None, 5, BO, "don_rac.v1 ")] + [J("[" + d1 + "]"), J(json.dumps(d1))]
              + [J(don(1, packet=v)) for v in (0, -1) + rong] + [J(don(1, che_do=v)) for v in rong + ("chay_kho ",)]
              + [J(don(None, che_do="")), J(don(None, packet="")), J(don(None, packet=BO)), J(don(None, packet=True))] + [J(don(v)) for v in (BO, "", 0, False)]
              + [rao("", d1), Y(yn), Y("schema: don_rac.v1\npacket: [1")]):
        s.ra("khoi_hong", Y(a), J(d1), J(d2), x)
    s.di(a, [], Y(a), Y(yn), canh=2), s.di(a, [d1, d2], Y(a), Y(yn), J(d1), J(d2), canh=2)  # sai khuôn cũ hơn C[d] thì không chặn
    s.di(a, [d1, d2], Y(a), J(d1), J(d2), rao("", "$ grep don_rac.v1 ops"))
# ---------------------------------------------------------------- N17: miễn
def rkdw_mien(s):
    D5, a, bb = f"mien_cong: {M} D5 — ok", Y(m8()), m8(mien_cong=f'"{M} D5 — x"')
    c2 = cm(2, D5)
    s.di(bb, [], cm(1, Y(bb)), cm(2, rao("", D5)))
    s.di(m8(), [], cm(1, a), c2, cm(3, f"mien_cong: {VANG} K7 — miễn trước khi merge {M}"), mien=c2)
    c3 = cm(3, D5 + " hai")
    s.di(m8(), [], cm(1, a), c2, c3, mien=c3, canh=2)
    s.di(m8(), [], cm(1, a), cm(2, D5, BOT))
    s.di(m8(merge_commit="abc"), [], cm(1, Y(m8(merge_commit="abc"))), cm(2, "mien_cong: abc D5 — x"))
    for x in (M + ",", M + "x"):
        s.di(m8(), [], cm(1, a), cm(2, f"mien_cong: {x} D5 — x"), canh=2)
    s.di(m8(), [], cm(1, a), cm(2, "<!--\n" + D5 + "\n-->"))
    for than in (f"mien_cong: {M} D5 - lý do", "x\u2028" + D5, "```js`x\n" + D5, "<!-- a\u2028b -->\r\n" + D5, "<!-- a\u2028b -->\r\n   " + D5):
        s.di(m8(), [], cm(1, a), c := cm(2, than), mien=c)
    for than in ("mien_cong:", "mien_cong:   ", "<!-- x --> " + D5):
        s.di(m8(), [], cm(1, a), c2, cm(3, than), mien=c2, canh=3, lbn=("IndexError",))
    _, nk = s.di(m8(), [], cm(1, a), c2, mien=c2)
    (s.td / "c.json").write_text(dict(nk[0]["tep"])["--chu-kho-comment"], encoding="ascii")
    PL = nap_mo_dun("packet_loop_cay", CONG)
    s.chot(PL._doc_mien_cong(s.td / "c.json", M, PL.MIEN_MA_D) == ({"D5": "ok"}, False), "cổng thật không đọc được lời miễn")
# ---------------------------------------------------------------- N18–N21: readback, đối số, --lay
def rkdw_readback_tep(s):
    m, x = cm(1, Y(m8())), cm(1, "x")
    def t(*trang, **k): return dict({f"comments_p{i:03d}.json": v for i, v in enumerate(trang, 1)}, **k)
    s.di(m8(), [], trang=t([x], [cm(2, Y(m8()))], []))
    lap = json.dumps([m]).encode()
    for trang in ({"comments_p001.json": [m], "comments_p003.json": []}, t([m]), t([m], [], [cm(2, "y")]), t([m], [], **{"comments_p1.json": []}),
                  t([m], [], **{"comments_p0001.json": []}), t([m], [], **{"Comments_P9.json": []}), t([m], b"[{"), t([m], b"\xef\xbb\xbf[]"), t([m], b"[" * 200000),
                  t(lap.replace(b'{"id"', b'{"x": NaN, "id"'), []), t(lap.replace(b'{"id"', b'{"id": 1, "id"'), []), t([m], {})):
        s.ra("readback_hong", trang=trang)
    u2 = "https://github.com/o/r/issues/2"
    s.ra("readback_hong", dict(m, html_url=u2 + "#issuecomment-1"), issue=dict(ISSUE, html_url=u2))
    for i in (dict(ISSUE, number=True), dict(ISSUE, number=2), [ISSUE]):
        s.ra("readback_hong", m, issue=i)
    for v in (BO, 5, ""):
        s.ra("readback_hong", issue=bo(dict(ISSUE, html_url=v)))
    s.ra("la_pr", m, issue=dict(ISSUE, pull_request={}))
def rkdw_readback_truong(s):
    a = cm(1, Y(m8()))
    for c in ([cm(True, "x"), cm(0, "x"), cm(5, "x", id="5"), cm(5, "x", id=BO), cm(2, Y(m8(merge_commit=M2)), ""), cm(2, Y(m8(merge_commit=M2)), "  ")]
              + [cm(2, "x", created_at=v) for v in ("2026-12-01T00:00:00+07:00", "2026-02-30T00:00:00Z", BO)]
              + [cm(2, "x", html_url=v) for v in (BO, "https://github.com/o/r/issues/2#issuecomment-2")]
              + [cm(2, None)] + [cm(2, "x", user=v) for v in (BO, "ducthangho", {"login": 5})]):
        s.ra("readback_hong", *([c] if c.get("id") is True else [a, c]))
    s.ra("readback_hong", trang={"comments_p001.json": [a], "comments_p002.json": [a], "comments_p003.json": []})
    s.di(m8(), [], a, cm(2, Y(m8(merge_commit=M2)), user=None))
class Web:
    """GitHub giả giữ trạng thái: Issue và comment thật, chia trang theo per_page; `ep` là hàng đợi mã ép (0 = treo quá giờ, 302 = trỏ tới bản
    /chuyen của cùng nội dung). `nk` ghi (phương thức, đường dẫn, Authorization), `gui` giữ byte đã gửi theo đường dẫn."""
    def __init__(w, cms=(), issue=ISSUE, ep=()):
        w.cms, w.issue, w.ep, w.nk, w.gui = list(cms), issue, list(ep), [], {}
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(h):
                w.nk.append((h.command, h.path, h.headers.get("Authorization")))
                ma = w.ep.pop(0) if w.ep else 200
                if ma == 0:
                    return time.sleep(1.5)
                m = re.fullmatch(r"(?:/chuyen)?/repos/ducthangho/tra-luat/issues/1(?:/comments\?per_page=(\d+)&page=(\d+))?", h.path)
                n, k = (int(m[1]), int(m[2])) if m and m[1] else (0, 0)
                b = json.dumps(w.cms[n * (k - 1):n * k] if n else w.issue).encode() if m else b"{}"
                w.gui[h.path] = b
                h.send_response(ma if m else 404)
                h.send_header("Content-Length", str(len(b)))
                if ma == 302:
                    h.send_header("Location", "/chuyen" + h.path)
                h.end_headers()
                h.wfile.write(b)
            do_POST = do_PUT = do_PATCH = do_DELETE = do_GET
            def log_message(h, *a): pass
        w.sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        w.sv.daemon_threads, w.sv.block_on_close, w.sv.handle_error = True, False, lambda *a: None  # client đóng sớm không được làm bẩn stderr
    def __enter__(w):
        threading.Thread(target=w.sv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        w.cu, C.GOC_API = C.GOC_API, f"http://127.0.0.1:{w.sv.server_address[1]}"
        return w
    def __exit__(w, *a):
        C.GOC_API = w.cu
        w.sv.shutdown(), w.sv.server_close()
def rkdw_doi_so(s):
    d, L = str(s.td / "moi"), f"{M}:{LEASE}"
    lay = ["--lay", "--readback", d]
    with Web() as w:
        for co in ([lay + ["--issue", x] for x in ("0", "01", "+1")] + [lay + ["--issue", "1", "--repo", x] for x in ("x", "a/b/c", "a/..")]
                   + [lay + ["--issue", "1"] + x for x in (["--root", "."], ["--lease", L], ["--issue", "1"], ["--la", "x"], ["--repo"])]
                   + [["--lay", "--issue", "1", "--read", d], ["--issue", "1", "--readback", d, "--lease", L, "--repo", "a/b"], ["--lay", "--issue", "1"], []]):
            rc, ra, _ = s.goi(lambda: C.main(co))
            s.chot((rc, ra, w.nk) == (2, "", []) and not os.path.exists(d), (co, rc, ra, w.nk))
def rkdw_lay(s):
    cs = [cm(i, "x") for i in range(1, 102)]
    def lay(rc_mong, w, d=None, so_goi=None):
        s.dem += 1
        d = d or str(s.tam / f"d{s.dem}")
        with w:
            rc, ra, loi = s.goi(lambda: C.main(["--lay", "--issue", "1", "--readback", d]))
        s.chot(rc == rc_mong and ra == "" and "TOKEN" not in loi, (rc_mong, rc, ra, loi, w.nk))
        s.chot({x[0] for x in w.nk} <= {"GET"} and so_goi in (None, len(w.nk)), ("nhật ký", w.nk))
        if rc:
            s.chot(rc == 2 or not os.listdir(s.tam), ("còn dấu vết", os.listdir(s.tam)))
        else:
            ten = {k: "issue.json" if k.endswith("/1") else f"comments_p{int(k.split('=')[-1]):03d}.json" for k in w.gui}
            s.chot({x.name: x.read_bytes() for x in pathlib.Path(d).iterdir()} == {ten[k]: b for k, b in w.gui.items()}, ("byte thô", os.listdir(d)))
            shutil.rmtree(d)
        return loi
    lay(0, w := Web(cs[:1]), so_goi=3)
    s.chot({x[2] for x in w.nk} == {None}, "không có token thì phải gọi không token")
    os.environ.update(GITHUB_PAT=" TOKEN-P\n", GH_TOKEN="TOKEN-H", GITHUB_TOKEN="TOKEN-G")
    lay(0, w := Web(cs), so_goi=4)  # issue, 100, 1, []
    s.chot({x[2] for x in w.nk} == {"Bearer TOKEN-P"} and [x[1][-7:] for x in w.nk[1:]] == ["&page=1", "&page=2", "&page=3"], w.nk)
    with patch.object(C, "HET_GIO_MANG", 0.5):
        for ep in ([200, 500], [500, 0], [0, 503]):
            lay(0, Web(cs, ep=ep), so_goi=4 + sum(x != 200 for x in ep))
    rong = s.tam / "rong"
    rong.mkdir()
    lay(0, Web(cs), str(rong) + os.sep)
    for w, so_goi in ((Web(cs, ep=[200, 403]), 2), (Web(cs, ep=[500] * 3), 3), (Web(cs, ep=[200, 302]), 2), (Web(cs + cs[:1]), 4)):
        lay(10, w, so_goi=so_goi)
    s.chot("la_pr" in lay(10, Web(cs, dict(ISSUE, pull_request={}))), "stderr thiếu la_pr")
    with patch.object(C, "TRAN_TRANG", 2):
        lay(0, Web([cm(i, "x") for i in range(1, 201)]), so_goi=4)
        lay(10, Web([cm(i, "x") for i in range(1, 202)]), so_goi=4)
    os.environ["GITHUB_PAT"] = "TOKEN\nMAT"
    lay(10, Web(cs), so_goi=0)
    os.environ["GITHUB_PAT"] = "TOKEN"
    co, tep = s.tam / "co", s.tam / "tep"
    co.mkdir(), (co / "x").write_bytes(b"cu"), tep.write_bytes(b"cu"), rong.mkdir()
    for d in (co, tep, s.tam / "khong" / "co"):
        lay(2, Web(cs), str(d), so_goi=0)
    s.chot((co / "x").read_bytes() == tep.read_bytes() == b"cu", "tệp cũ bị đụng")
    with patch.object(C.os.path, "islink", lambda p: os.fspath(p) == str(rong)):  # tiêm: không cần quyền tạo symlink thật
        lay(2, Web(cs), str(rong) + os.sep, so_goi=0)
# ---------------------------------------------------------------- N22–N25: kết luận, gọi cổng, đầu ra
DAT_ = f"ĐÓNG ĐƯỢC WP wp1 — merge {M}\n"
CHUA, TH = "CHƯA ĐÓNG ĐƯỢC WP: thiếu D2b\n", "  THIẾU  "
def rkdw_quyet_dinh(s):
    a = (Y(m8()), J(don(1)), J(don(2)))
    for ra in (DAT_, "x\r\n" + DAT_.replace("\n", "\r\n"), DAT_.replace("wp1 ", "wp1 (CÓ MIỄN: D2,D3) "), DAT_.replace("wp1 ", "wp1 (CÓ MIỄN: D2b) ")):
        j, _ = s.ra("DAT", *a, tra={"ra": ra})
        s.chot(j["dong_cong"] == [x for x in ra.splitlines() if x != "x"][0] and j["gate_rc"] == 0 and j["thieu"] == [], j)
    for rc, ra, loi in ((0, DAT_.replace("wp1", "wp2"), ""), (0, DAT_.replace(M, M2), ""), (0, DAT_ + DAT_, ""), (0, "", ""), (12, "", TH + "D2b x\n"), (12, "", CHUA),
                        (1, "", TH + "D2b x\n" + CHUA), (2, "", TH + "D2b x\n" + CHUA), (8, "", TH + "D2b x\n" + CHUA)):
        s.ra("cong_khong_ro", *a, tra={"rc": rc, "ra": ra, "loi": loi})
    j, _ = s.ra("DO:cong_do", *a, tra={"rc": 12, "ra": "", "loi": TH + "D2b oid_khong_tren_remote\r\n" + TH + "D5 biên nhận {don} sai schema\n" + CHUA})
    s.chot(j["thieu"] == ["D2b oid_khong_tren_remote", "D5 biên nhận <tam>/don_rac_dot2.json sai schema"], j)
    s.chot((j["dong_cong"], j["gate_rc"]) == (CHUA.strip(), 12), j)
def rkdw_cong_khong_do(s):
    KD, HT = "D5 không đo được điều kiện áp cổng dọn rác (git lỗi)", "D5 thiếu biên nhận đợt 1 hay đợt 2"
    KD2 = "D5 biên nhận {don}: KHÔNG ĐO ĐƯỢC máy chủ có giữ nha_lease không (git/ls-remote lỗi)"
    cong = (ROOT / CONG).read_text(encoding="utf-8")
    s.chot(all(x in cong for x in (KD, HT, KD2.split("}")[1], f'"{TH}{{x}}"', DAT_.split(" wp1")[0], CHUA.split(" thiếu")[0])), "cổng của cây đổi chữ")
    a = (Y(m8()), J(don(2)), J(don(1)))
    for mong, cms, thieu in (("cong_khong_do_duoc", a, [KD]), ("cong_khong_do_duoc", a, [KD2, HT]), ("DO:cong_do", a, [KD, "D2 chưa land: x"]), ("DO:cong_do", a[:2], [KD2, HT])):
        s.ra(mong, *cms, tra={"rc": 12, "ra": "", "loi": "".join(TH + x + "\n" for x in thieu) + CHUA})
def rkdw_goi_cong(s):
    kho, bb, byte_lease = s.kho, "# chú thích\n" + m8(ghi="{a:  1}"), b"# ghi chu\n" + ls()
    (kho / CONG).write_text(CONG_GIA.replace('"master"', '"cay"'), encoding="utf-8")
    _, nk = s.di(bb, [], Y(bb), lease=s.lease(nd=byte_lease), lbn=("FileNotFoundError",))  # xoá trước khi đóng: Linux mất tệp, Windows ra canh_bao
    n = nk[0]
    s.chot(dict(n["tep"])["--lease"].encode() == byte_lease and (n["ban"], n["lenh"], n["utf8"], n["stdin"]) == ("master", "kiem-dong-wp", "1", ""), n)
    s.chot(dict(n["co"])["--root"] == str(kho) and os.path.realpath(n["cwd"]) == os.path.realpath(kho), n)
    s.ra("DO:dieu_kien_merge_sai", Y(m8()), lease=s.lease(KHAI(VANG).encode()))
    with tiem_git("kiem-dong-wp", LoiTiem("tiem")):
        rc, j, _ = s.chay(Y(m8()), lbn=("LoiTiem",))
    s.chot((rc, j["ma_ly_do"]) == (10, "loi_bat_ngo"), j)
    with patch.object(C.shutil, "rmtree", side_effect=OSError("tiem")):
        rc, j, _ = s.chay(Y(m8()), giu_tam=True)
    s.chot((rc, j["quyet_dinh"]) == (0, "DAT") and any("thư mục tạm" in x for x in j["canh_bao"]), j)
    for x in os.listdir(s.tam):
        shutil.rmtree(s.tam / x)
    for tran in (2, 5, 9):  # máy chậm: cháu chưa kịp ghi nhịp thì đo lại với trần dài hơn, không coi "không có nhịp" là đã diệt
        with patch.object(C, "HET_GIO_CONG", tran):
            bat_dau = time.monotonic()
            rc, j, _ = s.chay(Y(m8()), tra={"ngu": 12})
        s.chot((rc, j["ma_ly_do"], j["canh_bao"]) == (10, "cong_qua_gio", []) and time.monotonic() - bat_dau < 15, (j, time.monotonic() - bat_dau))
        if (s.gia / "nhip").exists():
            break
    else:
        raise RuntimeError("giàn: cháu của cổng giả không ghi được nhịp nào")
    truoc = (s.gia / "nhip").stat().st_size
    time.sleep(0.6)
    s.chot((s.gia / "nhip").stat().st_size == truoc, "cháu của cổng còn sống")

DO_, KDD = {"cong_do", "dieu_kien_merge_sai", "spec_hash_lech", "spec_ref_sai"}, {
    "readback_hong", "la_pr", "kho_nong", "ref_lech", "git_loi", "lease_hong", "khong_co_m8", "khoi_hong", "khong_doc_duoc_dac_ta", "cong_khong_do_duoc",
    "cong_khong_ro", "cong_qua_gio", "loi_bat_ngo", "khong_thay_lease", "lease_mo_ho"}
KIEU = {"schema": str, "issue": int, "quyet_dinh": str, "thieu": list, "canh_bao": list, "don_rac_url": list, "gate_rc": (int, type(None)), **dict.fromkeys(
    ("ma_ly_do", "ly_do", "lease_nguon", "lease_blob", "lease_id", "packet", "merge_commit", "m8_url", "mien_url", "master_oid", "dong_cong"), (str, type(None)))}
def rkdw_dau_ra(s):
    kho, L = s.kho, None
    for mong, cms, k in (("DAT", [Y(m8())], {}), ("DO:cong_do", [Y(m8())], {"tra": {"rc": 12, "ra": "", "loi": TH + "D2 x\n" + CHUA}}), ("khong_co_m8", ["x"], {})):
        j, _ = s.ra(mong, *cms, **k)
        s.chot(set(j) == set(KIEU) and all(isinstance(j[x], t) for x, t in KIEU.items()) and (j["schema"], j["issue"]) == ("kiem_dong_wp_gate.v1", 1), j)
        s.chot((j["ma_ly_do"] is None) == (j["ly_do"] is None) == (mong == "DAT"), j)
        L = f"{s.o[4]}:{LEASE}"
        s.chot((j["lease_nguon"], j["lease_blob"], j["master_oid"]) == (L, g("rev-parse", L, cwd=kho), s.o[4]), j)
    ma = re.findall(r'\b(KhongDoDuoc|Do)\("(\w+)"', (ROOT / P).read_text(encoding="utf-8")) + [("KhongDoDuoc", "loi_bat_ngo")]
    s.chot({x for t, x in ma if t == "Do"} == DO_ and {x for t, x in ma if t != "Do"} == KDD, ("tập ma_ly_do", ma))
    s.chot(s.goi(lambda: C.main(["--issue", "0"]))[:2] == (2, ""), "sai đối số phải là mã 2, stdout rỗng")
    with patch.object(C, "thu_m8", side_effect=LoiTiem("tiem")):
        try:
            rc, j, nk = s.chay(Y(m8()), lbn=("LoiTiem",))
        except LoiTiem:
            s.chot(False, "ngoại lệ lọt ra ngoài thay JSON")
    s.chot((rc, j["quyet_dinh"], j["ma_ly_do"], nk) == (10, "KHONG_DO_DUOC", "loi_bat_ngo", []) and set(j) == set(KIEU), j)
# ---------------------------------------------------------------- N27: mục MOI của sổ test
MAU = r"\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z"
def rkdw_dang_ky(s):
    m = runpy.run_path(str(ROOT / R))
    mau, x = m["MOI"].get(T), "CA: 28/28 dat\nDOT BIEN: 205/205 bi giet dung ly do\nTU KIEM PHAN HANG: DAT (8 dot bien)\nTONG: DAT\n"
    s.chot(mau is not None and T in m["tim"](ROOT)[0], "tệp test chưa có mục MOI")
    s.chot(all(m["bang_chung_xanh"](v, mau) for v in (x, x[:-1])), "mẫu bác đầu ra đúng")
    for v in ("FAIL\n" + x, "TONG: DO\n" + x, x + "rac\n", x.replace("28/28", "16/17"), x.replace("28/28", "0/0"), x.replace("205/205", "89/90"), x.replace("205/205", "0/0"),
              re.sub("TU KIEM.*\n", "", x), x.replace("(8 ", "(0 "), x.replace("HANG: DAT", "HANG: DO"), x.replace("TONG: DAT", "TONG: DO"), x.replace("\n", "\r\n"), ""):
        s.chot(not m["bang_chung_xanh"](v, mau), ("mẫu nhận đầu ra sai", v))

# ---------------------------------------------------------------- A2 (#1879, ops/specs/kiem-dong-wp-gate-a2-r2.md mục 6): N1–N12, tự tìm lease
MA, H1, H2, H3 = "refs/heads/master", "2026-12-01T00:00:00Z", "2026-12-02T00:00:00Z", "2026-12-03T00:00:00Z"
def LS(r=1, g=1, **k): return ls(**{"lease_id": f"wp1-r{r}-g{g}", "revision": r, "generation": g, **k})
L1, L2, HONG = LS(), LS(2), b"x: [ 1\n"  # HONG: YAML hỏng, có số 1 đứng riêng, không khai Issue
def oid(b): return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
def hai(a, b): return {"a.yaml": a, "b.yaml": b}
def dong_bo(s): g("fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*", "+refs/tags/luu-tru/*:refs/tags/luu-tru/*", cwd=s.kho)
def dung(s, *cs):
    """Thay MỌI ref của remote rồi đồng bộ bộ đệm; trả OID từng commit. `cs`: dict = commit kế tiếp của master; (ref, cha, dict) = commit của ref khác, `cha` là
    số thứ tự như `nap`. Khoá của dict là đường dẫn dưới ops/leases/, hay tính từ gốc kho khi mở đầu bằng `/`."""
    xa, nen = s.kho and s.td / "xa.git", {"/" + CONG: CONG_GIA.encode(), "/" + LAUNCHER: b"x", "/" + SPEC: DAC_TA}
    g("update-ref", "--stdin", cwd=xa, nhap=(g("for-each-ref", "--format=delete %(refname)", cwd=xa) + "\n").encode())
    cs = [(MA, i or None, c if i else {**nen, **c}) if type(c) is dict else ("refs/" + c[0], *c[1:]) for i, c in enumerate(cs)]
    o = nap(xa, *((r, cha, {p[1:] if p[0] == "/" else "ops/leases/" + p: nd for p, nd in t.items()}) for r, cha, t in cs))
    dong_bo(s)
    return o
def tim(s, mong, *cs, nha=None, luat="", cuoi="None", lbn=()):
    """Một vế: dựng `cs` (không có thì giữ ref đang có), chạy CLI KHÔNG `--lease`. `mong`: byte của lease phải được chọn, hay mã như `ra`. `nha`: commit thứ mấy vào
    `nha_lease`. Ra mã thì `lease_nguon` là null (trừ khi khai `cuoi`): `doc_lease` của A1 cũng nói `lease_hong`, không được để nó đỡ hộ."""
    o = dung(s, *cs) if cs else []
    with patch.object(C, "main", lambda co, goc=C.main: goc(co[:4] + co[6:])):  # `chay` của A1 luôn đặt --lease ở co[4:6]
        j, _ = s.ra("DAT" if type(mong) is bytes else mong, Y(m8()), *([J(don(1)), J(don(2, nha_lease=o[nha - 1]))] if nha else []), lbn=lbn)
    if type(mong) is bytes:
        s.chot((j["lease_blob"], j["lease_id"]) == (oid(mong), re.search(rb'(?m)^ *"?lease_id"?: "([^"]+)"', mong)[1].decode()), (mong, j))
    else:
        s.chot(str(j["lease_nguon"]).endswith(cuoi) and j["ly_do"].startswith(luat), (luat, j))
    return j, o
def qua(s, *nds): return tim(s, L2, {"a.yaml": L2, **{f"x{i}.yaml": nd for i, nd in enumerate(nds)}})  # mỗi blob một tệp, tệp nào cũng phải đi tiếp
def bac(s, luat, *nds):
    for nd in nds:  # từng blob một, cạnh một lease đúng khoá (2, 1): nuốt lỗi thì ra DAT
        tim(s, "lease_hong", hai(L2, nd), luat=luat)
def thang(s, so, R):
    try:
        return C.tim_lease(str(s.kho), so, R, None)
    except C.KhongDoDuoc as e:
        return e.ma
def rkdw_tim_tu_dong(s):
    (j, o), tho = tim(s, L2, hai(L1, L2)), s.tho
    s.ra("DAT", Y(m8()), lease=j["lease_nguon"])
    s.chot(s.tho == tho, (tho, s.tho))
    j, _ = s.ra("DAT", Y(m8()), lease=f"{o[0]}:ops/leases/a.yaml")
    s.chot(j["lease_blob"] == oid(L1), j)
def rkdw_tim_ref(s):
    kho, xa, cu, goc = s.kho, s.td / "xa.git", {"a.yaml": L1}, C._chay
    tim(s, L2, cu, ("tags/luu-tru/x", None, {"b.yaml": L2}))
    o = dung(s, cu, ("heads/t", None, {"b.yaml": L2}))
    s.chot(thang(s, 1, {MA: o[0]}) == f"{o[0]}:ops/leases/a.yaml", "đọc ref ngoài R")
    g("tag", "-a", "-m", "x", "luu-tru/x", o[1], cwd=xa), g("update-ref", "-d", "refs/heads/t", cwd=xa), dong_bo(s)
    s.chot(tim(s, L2)[0]["lease_nguon"] == f"{o[1]}:ops/leases/b.yaml", o)
    tim(s, L2, {"a.yaml": L2}, ("heads/k", None, {"/a": b"1"}), ("heads/l", None, {"/ops/a": b"1"}))
    j, o = tim(s, "lease_hong", {"a.yaml": L2}, ("heads/k", None, {"/ops/leases": b"x"}), luat="Q3.2:")
    s.chot(f"{o[1]}:ops/leases" in j["ly_do"], j)
    t = g("mktree", cwd=xa, nhap=b"160000 commit %s\tleases\n" % o[0].encode())  # gitlink: hỏi thẳng <oid>:ops/leases thì trông như vắng
    t = g("commit-tree", "-m", "x", g("mktree", cwd=xa, nhap=b"040000 tree %s\tops\n" % t.encode()), cwd=xa)
    g("update-ref", "refs/heads/k", t, cwd=xa), dong_bo(s), tim(s, "lease_hong", luat="Q3.2:")
    dung(s, {"a.yaml": L2}), g("tag", "luu-tru/b", oid(L2), cwd=xa), dong_bo(s), tim(s, "git_loi")
    dung(s, {"a.yaml": L2}, ("heads/k", None, {"b.yaml": L1}))
    with patch.object(C, "_chay", lambda lenh, *a, **k: goc(lenh, *a, **k) or 128 * ("--batch" in lenh)):  # đầu ra đủ mà rc 128
        tim(s, "git_loi")
    with tiem_git("--batch", subprocess.TimeoutExpired("git", 1)):
        tim(s, "git_loi")
    g("update-ref", "refs/remotes/origin/cu", nap(kho, ("refs/tam/l", None, {"ops/leases/z.yaml": LS(9)}))[0], cwd=kho), tim(s, "ref_lech")
    g("update-ref", "-d", MA, cwd=xa), dong_bo(s), tim(s, "ref_lech")
def rkdw_tim_cay(s):
    for ten, nd in (("sau/b.yaml", L2), ("b.yml", L2), ("b.yaml", ("100755", L2))):
        tim(s, L2, {"a.yaml": L1, ten: nd})
    for ten, nd in (("b.yaml", ("120000", L2)), ("b.nhap", L2)):
        tim(s, L1, {"a.yaml": L1, ten: nd})
def rkdw_tim_chu(s):
    vang, js = LS(2, packet_issue=BO), json.dumps({k: json.loads(v) for k, v in (x.split(": ", 1) for x in L2.decode().splitlines())}, indent=2).encode()
    qua(s, b"packet_issue: 2\n" + HONG, b"x: [ a\n", b"x: [ 10, 21\n")
    bac(s, "Q3.4:", HONG, *(ls(packet_issue=v) for v in ("1", 1.0, True, [1], BO, None)), b"# x\fpacket_issue: 2\nx: 1\n")
    for nd in (vang + b"packet_issue: 0x1\n", js, b'x: "a\npacket_issue: 2\nb"\n"packet_issue": 1\n' + vang):
        tim(s, nd, hai(L1, nd))
    o = dung(s, {"a.yaml": vang + b"packet_issue: 1_852\n"})
    s.chot(thang(s, 1852, {MA: o[0]}) == f"{o[0]}:ops/leases/a.yaml", "1_852 là 1852")
    o = dung(s, hai(ls(packet_issue=2), b"packet_issue: true\nx: 1\n"))
    s.chot(thang(s, 2, {MA: o[0]}) == f"{o[0]}:ops/leases/a.yaml", "true không phải số 2")
def rkdw_tim_yaml(s):
    qua(s, L1 + b"x: &n 1\ny: *n\n", L1 + b'"<<": {a: b}\n', L1 + b"posted_comment_id: 1\nposted_comment_id: 2\nx: {a: 1, a: 2}\n", LS(3, role="reviewer", spec_hash=[]),
        LS(3, role="reviewer", revision=BO) + b"revision: !!int x\n", *(L1 + x for x in (b"1: x\n", b"? [a]\n: x\n", b"x: !la y\n", b"x: &a [*a]\n")))
    tim(s, "lease_hong", hai(L1, L2 + b"x: &n 1\n"), luat="lease không đọc được", cuoi=":ops/leases/b.yaml")
    bac(s, "Q3.4:", b"revision: 9\n" + L1, L1 + b"<<: {da_bi_thay_the: wp1-r2-g1}\n")
    bac(s, "Q3.6:", ls(spec_ref={}), ls(leased_at_utc=[]), ls(lease_until={}), ls(spec_path=BO) + b"spec_path: &a [*a]\n")
def rkdw_tim_ban_sau(s):
    b, c, cu = ls(spec_hash="2" * 64), ls(spec_hash="3" * 64), ("heads/ops/x", 1, {})
    tim(s, L1, {"a.yaml": b}, {"a.yaml": c}, {"a.yaml": L1}, cu)  # (a) hình #1547
    tho = s.tho
    g("update-ref", "-d", "refs/heads/ops/x", cwd=s.td / "xa.git"), dong_bo(s), tim(s, L1)
    s.chot(s.tho == tho, (tho, s.tho))
    tim(s, LS(1, 2), hai(LS(1, 9), LS(1, 2)), {"a.yaml": L1}, cu)
    tim(s, L1, {"a.yaml": HONG}, {"a.yaml": L1}, cu)
    tim(s, "lease_mo_ho", {"a.yaml": L1}, {"a.yaml": b}, {"a.yaml": L1}, ("heads/ops/x", 2, {}), luat="Q3.9:")
    tim(s, "khong_thay_lease", {"a.yaml": L1}, {"a.yaml": ls(packet_issue=2)}, cu)
    tim(s, "lease_mo_ho", {"a.yaml": L1}, {"a.yaml": None}, {"a.yaml": b}, cu, luat="Q3.9:")
def rkdw_tim_vai(s):
    tim(s, L1, {"a.yaml": L1})
    tim(s, LS(2, role="operator"), hai(ls(role="executor"), LS(2, role="operator")))
    qua(s, *(LS(3, role=v) for v in ("reviewer", "executor_dispatcher", "operator_dispatcher")), LS(3, role="reviewer", generation=BO, packet_id=None))
    bac(s, "Q3.5:", *(ls(role=v) for v in ("Executor", "x", "", 5, ["executor"], None)))
def rkdw_tim_truong(s):
    bac(s, "Q3.6:", *(ls(lease_id=v) for v in (None, "", 5)), *(ls(**{k: v}) for k in ("lease_id", "packet_id") for v in ("   ", " wp1 ")),
        *(ls(**{k: v}) for k in ("revision", "generation") for v in (True, "1", BO, None, 0)))
def rkdw_tim_khoa(s):
    tim(s, L2, hai(L1, L2)), tim(s, LS(3), hai(LS(3), LS(2, 5)))
    tim(s, "lease_mo_ho", hai(ls(packet_id="wp0"), L2), luat="Q3.8:")
    tim(s, L2, hai(ls(packet_id="wp0", da_bi_thay_the="wp1-r2-g1"), L2))  # hình #1655
    tim(s, "lease_mo_ho", hai(*(nd + f"leased_at_utc: {h}\n".encode() for nd, h in ((L1, H2), (L2, H1)))), luat="Q3.8:")  # hình #1236, giờ không nháy như lease thật
    for v in (BO, "hôm qua", "2026-12-01", H2):
        tim(s, LS(2, leased_at_utc=v), hai(ls(leased_at_utc=H2), LS(2, leased_at_utc=v)))
def rkdw_tim_bia_mo(s):
    A, B, i2 = LS(2, da_bi_thay_the="wp2-r2"), ls(lease_id="b"), b"packet_issue: 2\n"
    tim(s, B, hai(ls(da_bi_thay_the="b"), B)), tim(s, B, hai(LS(2, da_bi_thay_the="b"), B))
    tim(s, "lease_mo_ho", hai(ls(da_bi_thay_the="b"), ls(lease_id="b", da_bi_thay_the="wp1-r1-g1")), luat="Q3.7:")
    for v in ("wp1-r2-g1", None, "", "  "):
        tim(s, LS(2, da_bi_thay_the=v), hai(L1, LS(2, da_bi_thay_the=v)))
    bac(s, "Q3.6:", ls(da_bi_thay_the=["b"]), ls(da_bi_thay_the=5))
    D, vai, cu = i2 + b"lease_id: wp2-r2\n", ls(role="reviewer", lease_id="wp2-r2"), ("heads/ops/x", 1, {})
    for nd in (D, b'{\n  "packet_issue": 2,\n  "lease_id": "wp2-r2",\n  "x": 3\n}\n', i2 + b"lease_id: 'wp2-r2'  # ct\n", i2 + b'lease_id: "wp2-r2"\n'):
        tim(s, A, hai(A, nd))
    tim(s, A, hai(A, D), {"b.yaml": i2 + b"lease_id: khac\n"}, cu)  # đích chỉ còn ở bản cũ, trên một nhánh
    for t in ([hai(A, i2 + x) for x in (b"# lease_id: wp2-r2\n", b"granted_on_instruction_readback: thay lease_id wp2-r2\n", b"previous_lease_id_expired: wp2-r2\n",
                                        b"x:\n  lease_id: wp2-r2\n", b"lease_id: wp2-r2-g1\n")]
              + [hai(A, b"lease_id: wp2-r2\n"), hai(A, vai), {**hai(A, vai), "c.yaml": D}, {"a.yaml": A}, {"a.yaml": LS(2, da_bi_thay_the="\ud800")}]):
        tim(s, "lease_mo_ho", t, luat="Q3.7:")
    tim(s, "lease_mo_ho", {**hai(A, HONG + b"# wp2-r2\n"), "c.yaml": D}, {"b.yaml": L1}, cu, luat="Q3.7:")  # blob hỏng của N, dù đã có bản sau, còn nhắc D
    a = [("heads/" + n, 1, {"a.yaml": LS(2, lease_until=h, da_bi_thay_the=v)}) for n, h, v in (("a", H1, BO), ("b", H2, "wp2-r2"))]
    tim(s, "lease_mo_ho", {}, *a, nha=2, luat="Q3.7:")
def rkdw_tim_dong_hang(s):
    for x, y in [({}, {k: v}) for k, v in (("lease_id", "b"), ("spec_hash", "0" * 64), ("spec_path", "x"), ("spec_ref", None))] + [
            ({k: v}, {k: w}) for k, v, w in (("spec_ref", "x", "y"), ("spec_sha256_required", "x", "y"), ("spec_ref", 1, True))]:
        tim(s, "lease_mo_ho", hai(ls(**x), ls(**y)), luat="Q3.9:")
    tim(s, "lease_mo_ho", hai(L1, ls(spec_hash=BO) + b"spec_hash: 0x" + b"f" * 5000 + b"\n"), luat="Q3.9:")  # số quá dài để đổi ra chữ vẫn phải ra mã
    som, muon, hong = (ls(lease_until=h) for h in (H1, H2, "x"))
    p1, p2 = (ls(lease_expires_at_utc=h, **k) for h, k in ((H1, {}), (H2, {"lease_until": ""})))
    c1, c2 = (ls(lease_until=H1, x=v) for v in (1, 2))
    for mong, x, y, nha in ((som, som, muon, 2), (som, som, hong, 2), (muon, som, muon, 1), (muon, som, muon, 4), (muon, som, muon, None), (p2, p1, p2, None),
                            ("lease_hong", som, hong, None), (min(c1, c2, key=oid), c1, c2, None)):  # commit 1 mang blob ngoài S, commit 4 là symlink cùng OID
        tim(s, mong, {"a.yaml": ls(lease_until=H3)}, ("heads/a", 1, {"a.yaml": x}), ("heads/b", 1, {"a.yaml": y}),
            ("tags/luu-tru/s", None, {"a.yaml": ("120000", x)}), nha=nha, luat="" if type(mong) is bytes else "Q3.9:", lbn=("KeyError",))
def rkdw_tim_ket_qua(s):
    def nguon(j): return re.findall(r"[0-9a-f]{40}:ops/leases/\w+\.yaml", j["ly_do"])
    def nhieu(n, k, t): return {**t, **{f"x{i}.yaml": ls(lease_id=f"b{i}", **k) for i in range(n)}}
    j, o = tim(s, L2, {"a.yaml": L2}, ("tags/luu-tru/a", None, {"a.yaml": L2}), ("heads/a", None, {"a.yaml": L2}))
    s.chot(j["lease_nguon"] == f"{o[2]}:ops/leases/a.yaml", (j, o))
    tim(s, "khong_thay_lease", {"a.yaml": ls(role="reviewer")})
    for ma, luat, k, t, lai in (("lease_mo_ho", "Q3.9:", {}, {}, "DAT"), ("lease_hong", "Q3.6:", {"generation": BO}, {"a.yaml": L2}, "lease_hong")):
        j, o = tim(s, ma, nhieu(2, k, t), luat=luat)
        s.chot(nguon(j) == [f"{o[0]}:ops/leases/x{i}.yaml" for i in (0, 1)] and "còn" not in j["ly_do"], j)
        for x in nguon(j):
            s.chot(s.ra(lai, Y(m8()), lease=x)[0]["lease_nguon"] == x, x)
        j, _ = tim(s, ma, nhieu(7, k, t), luat=luat)
        s.chot(len(nguon(j)) == 5 and j["ly_do"].endswith("còn 2 nguồn"), j)
    j, o = tim(s, "lease_hong", hai(L2, HONG), ("heads/a", None, {"b.yaml": HONG}), luat="Q3.4:")
    s.chot(nguon(j) == [f"{o[1]}:ops/leases/b.yaml"], (j, o))

CA = {k: v for k, v in dict(globals()).items() if k.startswith("rkdw_")}
# ---------------------------------------------------------------- đột biến: {ca đích: [(tên, cũ, mới[, cũ, mới…])]}, neo phải có đúng một chỗ trong tệp 1
_B1 = "if type(p) is str and re.fullmatch(_MAU_PACKET, p)"  # bước 1 của Q4.4
_B2 = '        if nhan != "json":  # bước 2'
_LA_M8 = 'return "lease_cuoi" in d or ("merge_commit" in d and "tree_m" in d), d'
_REF = "    if thieu or thua:"
DOT_BIEN = {
    "rkdw_ap_0_1_dong": [
        ("Q2_0_dong_la_khong_ap", "    if not dong:\n        return\n", '    if not dong:\n        raise Do("dieu_kien_merge_sai")\n'),
        ("Q2_tu_choi_1_dong_hop_le", "if tai_oid and co_cha and cha_vang_tep and tren_master:", "if False:")],
    "rkdw_ap_2_dong_va_sai_mau": [
        ("Q2_lay_dong_dau", "dong[0]) if len(dong) == 1 else None", "dong[0])"),
        ("Q2_bo_kiem_mau", 're.fullmatch(rb"dieu', 're.match(rb"dieu')],
    "rkdw_ap_ba_phep_do": [
        ("Q2_bo_kiem_tai_oid", "if tai_oid and co_cha", "if co_cha"),
        ("Q2_bo_kiem_cha_oid", "and cha_vang_tep and", "and"),
        ("Q2_bo_kiem_first_parent", " and tren_master:", ":"),
        ("Q2_cha_vang_la_dat", "tai_oid and co_cha and", "tai_oid and")],
    "rkdw_dac_ta_truong": [
        ("Q2_bo_kiem_hash", 'if not _khop(r"[0-9a-f]{64}", bam):', "if False:"),
        ("Q2_bo_kiem_duong_dan", "if type(duong) is not str or not _duong_sach(duong) or duong != duong.strip():", "if False:")],
    "rkdw_dac_ta_spec_ref": [
        ("Q2_bo_spec_ref", 'if "spec_ref" in ls:', "if False:"),
        ("Q2_bo_kiem_dang_ref", 'if "spec_ref" in ls:', 'if "@" in str(ls.get("spec_ref")):'),
        ("Q2_bo_check_ref_format", ' or git(root, "check-ref-format", m[1], nhan=(0, 1))[0] != 0', ""),
        ("Q2_bo_sha_required", 'if ls.get("spec_sha256_required", bam) != bam:', "if False:"),
        ("Q2_bo_kiem_spec_hash", " and hashlib.sha256(b).hexdigest() == bam", ""),
        ("Q2_thieu_object_la_do", 'if "mat" in thay or "co" not in thay:', 'if "mat" not in thay and "co" not in thay:'),
        ("Q2_roi_ve_master", "nguon = [m[2]]", "nguon = [m[2], master]")],
    "rkdw_dac_ta_legacy": [
        ("Q2_bo_nguon_h", "nguon = [h] if _khop(HEX40, h) else []", "nguon = []"),
        ("Q2_bo_nguon_lease", "nguon += [lease_oid, master]", "nguon += [master]"),
        ("Q2_bo_nguon_master", "nguon += [lease_oid, master]", "nguon += [lease_oid]"),
        ("Q2_tin_head_bat_ky", "[h] if _khop(HEX40, h) else []", "[h] if h else []"),
        ("Q2_sha_required_ca_legacy", "nguon += [lease_oid, master]", 'nguon += [lease_oid, master] if ls.get("spec_sha256_required", bam) == bam else []'),
        ("Q2_nguon_vang_la_do", '"mat" in thay or ', "")],
    "rkdw_ref": [
        ("QR_bo_so_nhanh", _REF, '    thieu, thua = ({x for x in y if "/tags/" in x[0]} for y in (thieu, thua))\n' + _REF),
        ("QR_bo_so_tag", _REF, '    thieu, thua = ({x for x in y if "/tags/" not in x[0]} for y in (thieu, thua))\n' + _REF),
        ("QR_so_ten_khong_so_oid", "R.items() - C.items(), C.items() - R.items()", "R.keys() - C.keys(), C.keys() - R.keys()"),
        ("QR_bo_ref_thua", _REF, "    if thieu:"),
        ("QR_bo_kiem_nong", 'if b.rstrip(b"\\r\\n") != b"false":', "if False:"),
        ("QR_rev_parse_loi_la_nong", 'KhongDoDuoc("git_loi", f"git rev-parse', 'KhongDoDuoc("kho_nong", f"git rev-parse'),
        ("QR_nuot_ls_loi", '"refs/heads/*", "refs/tags/luu-tru/*")', '"refs/heads/*", "refs/tags/luu-tru/*", nhan=None)'),
        ("QR_bo_bat_qua_gio", '(OSError, subprocess.SubprocessError) as e:\n            raise KhongDoDuoc("git_loi"', 'OSError as e:\n            raise KhongDoDuoc("git_loi"'),
        ("QR_bo_kiem_master", 'if "refs/heads/master" not in R:', "if False:"),
        ("QR_tinh_ca_head", ' if ref != "refs/remotes/origin/HEAD"', ""),
        ("QR_giu_dong_lot_tag", ' if not ref.endswith("^{}")', "")],
    "rkdw_lease_doi_so": [
        ("QL_nhan_ten_ref", '"([0-9a-f]{40}):(ops/leases/', '"([^:]+):(ops/leases/'),
        ("QL_bo_rao_thu_muc", ":(ops/leases/.+", ":(.+")],
    "rkdw_lease_blob": [
        ("QL_nhan_symlink", "(?:100644|100755)", "(?:100644|100755|120000)"),
        ("QL_nhan_oid_khong_phai_commit", ' or b.strip() != b"commit"', ""),
        ("QL_nuot_yaml_hong", 'raise KhongDoDuoc("lease_hong", f"lease không đọc được: {e}") from None', 'ls = __import__("yaml").safe_load(b)'),
        ("QL_bo_type_issue", 'type(ls.get("packet_issue")) is int and ls["packet_issue"] == so', 'ls.get("packet_issue") == so'),
        ("QL_bo_so_issue", ' and ls["packet_issue"] == so', ""),
        ("QL_nhan_ten_khong_chuoi", 'type(v) is str and v != "" and v == v.strip()', 'type(v) is not str or v != "" and v == v.strip()'),
        ("QL_nhan_ten_khoang_trang", " and v == v.strip() for v", " for v"),
        ("QL_nhan_bool_rev", "type(ls.get(k)) is int and ls[k]", "isinstance(ls.get(k), int) and ls[k]")],
    "rkdw_moi_noi_a2": [
        ("QL_bo_qua_bo_tim", "tim_lease(root, so, R, nha if _khop(HEX40, nha) else None)", 'f"{master}:ops/leases/wp1.yaml"'),
        ("QL_nha_lease_tho", "nha if _khop(HEX40, nha) else None", "nha")],
    "rkdw_yaml": [
        ("Q4_yaml_nhan_neo", 'if any(isinstance(e, yaml.AliasEvent) or getattr(e, "anchor", None) for e in yaml.parse(s)):', "if False:"),
        ("Q4_yaml_nhan_khoa_trung", " or len(set(khoa)) != len(khoa)", ""),
        ("Q4_yaml_doi_timestamp", "Loader=Nap", "Loader=yaml.SafeLoader")],
    "rkdw_rao": [
        ("Q4_bo_crlf", 'than = than.replace("\\r\\n", "\\n")', "than = str(than)"),
        ("Q4_tach_dong_unicode", 'than.split("\\n")', "than.splitlines()"),
        ("Q4_bo_cam_backtick_info", ' and not (m[1][0] == "`" and "`" in m[2])', ""),
        ("Q4_cam_ca_nga_info", 'not (m[1][0] == "`" and "`" in m[2])', '"`" not in m[2]'),
        ("Q4_rao_dong_ngan", " and len(m[1]) >= len(rao)", ""),
        ("Q4_rao_dong_co_chu", "_RAO_DONG.match(d)", "_RAO_MO.match(d)"),
        ("Q4_rao_lan_ky_tu", "m[1][0] == rao[0] and ", ""),
        ("Q4_thut_bon_mo_rao", '_RAO_MO = re.compile(r"^ {0,3}', '_RAO_MO = re.compile(r"^ {0,4}'),
        ("Q4_rao_ho_bo_qua", "    chu, vung, i = ", "    khoi = khoi[:-1] if rao else khoi\n    chu, vung, i = "),
        ("Q4_bo_che_html", 'while (j := chu.find("<!--", i)) != -1:', "while (j := -1) != -1:")],
    "rkdw_m8": [
        ("Q4_bo_loc_tac_gia", 'if c["user"]["login"] in TAC_GIA', 'if c["user"]["login"]'),
        ("Q4_lay_cu", "tot = (khoa, nd, d, c)", "tot = tot or (khoa, nd, d, c)"),
        ("Q4_bo_id", '(c["created_at"], c["id"], so), nhan', '(c["created_at"], 0, so), nhan'),
        ("Q4_lay_khoi_dau", 'khoi_rao(c["body"])[1])', 'khoi_rao(c["body"])[1][:1])'),
        ("Q4_nhan_chi_chu_yaml", '("yaml", "yml", "json", "")', '("yaml", "json", "")'),
        ("Q4_nhan_moi_nhan", "if nhan not in NHAN_DU_LIEU:\n            if _DAU_M8", "if False:\n            if _DAU_M8"),
        ("Q4_m8_trong_html", "\n                 if not any(j <= vt < i for j, i in vung)]", "]"),
        ("Q4_bo_kiem_packet", _B1 + " and p.casefold() != pid.casefold():", "if False:", " or p != pid or", " or"),
        ("Q4_nhan_yaml_la", _LA_M8, "return True, d"),
        ("Q4_m8_khoa_tang_trong", _LA_M8, 'return "lease_cuoi" in str(d), d'),
        ("Q4_khong_m8_la_do", 'raise KhongDoDuoc("khong_co_m8"', 'raise Do("khong_co_m8"')],
    "rkdw_m8_hong": [
        ("Q4_m8_nuot_khoi_hong", "if hong and (tot is None or hong[0] > tot[0]):", "if False:"),
        ("Q4_thieu_merge_commit_bo_qua", _B1, 'if d and "merge_commit" not in d or type(p) is str and re.fullmatch(_MAU_PACKET, p)'),
        ("Q4_packet_so_bo_qua", _B1, "if p is not None and type(p) is not str or type(p) is str and re.fullmatch(_MAU_PACKET, p)"),
        ("Q4_m8_hong_cu_cung_chan", "if hong and (tot is None or hong[0] > tot[0]):", "if hong:")],
    "rkdw_m8_duong_rong": [
        ("Q4_packet_rong_bo_qua", _B1, 'if p == "" or type(p) is str and re.fullmatch(_MAU_PACKET, p)'),
        ("Q4_packet_khoang_trang_bo_qua", _B1, 'if type(p) is str and p and not p.strip(" \\u00a0\\u200b") or type(p) is str and re.fullmatch(_MAU_PACKET, p)'),
        ("Q4_packet_vang_bo_qua", _B1, "if d and p is None or type(p) is str and re.fullmatch(_MAU_PACKET, p)"),
        ("Q4_packet_sai_mau_bo_qua", _B1, 'if type(p) is str and p.strip(" \\u00a0\\u200b")'),
        ("Q4_packet_hoa_thuong_bo_qua", "p.casefold() != pid.casefold()", "p != pid"),
        ("Q4_kiem_truong_truoc_loc", _B1, 'if "merge_commit" in d and type(p) is str and re.fullmatch(_MAU_PACKET, p)'),
        ("Q4_merge_commit_rong_la_co", 'for k in ("merge_commit", "lease_cuoi")):', 'for k in ("lease_cuoi",)) or "merge_commit" not in d:'),
        ("Q4_lease_cuoi_rong_la_co", 'for k in ("merge_commit", "lease_cuoi")):', 'for k in ("merge_commit",)) or "lease_cuoi" not in d:'),
        ("Q4_m8_thieu_lease_cuoi_bo_qua", _LA_M8, 'return "lease_cuoi" in d, d'),
        ("Q4_m8_khong_mapping_bo_qua", "return _DAU_M8.search(nd) is not None, None", "return False, None"),
        ("Q4_m8_dau_chi_cot_0", """^[ \\t]*(?:-[ \\t]+)?["']?lease_cuoi["']?[ \\t]*:""", "^(?:- )?lease_cuoi:"),
        ("Q4_m8_nhan_rong_bo_qua", "if not la_m8:", 'if not la_m8 or nhan == "":'),
        ("Q4_m8_nhan_json_bo_qua", "if not la_m8:", 'if not la_m8 or nhan == "json":')],
    "rkdw_don_rac": [
        ("Q4_chi_lay_mot_dot", "C[dot] = (khoa, nd, d, c)", "C = {dot: (khoa, nd, d, c)}"),
        ("Q4_nhan_chay_kho", ' or che_do == "chay_kho":', ":", 'che_do != "ap_dung"', 'che_do not in ("ap_dung", "chay_kho")'),
        ("Q4_dot_null_la_hong", "elif dot is None and (p is None or (type(p) is int and p == so)):", "elif False:"),
        ("Q4_bo_loc_packet_don", "if (type(p) is int and p >= 1 and p != so) or che_do", "if che_do"),
        ("Q4_bo_kiem_schema", 'if s.strip() != "don_rac.v1":', "if False:"),
        ("Q4_ghi_lai_json", 'don[x][1].encode("utf-8")', 'json.dumps(don[x][2]).encode("utf-8")'),
        ("Q4_don_rac_nhan_yaml", "        if _khoi_m8(nd)[0]:\n            continue\n", ""),
        ("Q4_don_rac_nhan_la_im_lang", "if _DAU_DON_RAC.search(nd):", "if False:")],
    "rkdw_don_rac_hong": [
        ("Q4_don_rac_nuot_khoi_hong", "for khoa, dots, c in hong:", "for khoa, dots, c in []:"),
        ("Q4_hong_so_voi_moi_nhat", "if any(x not in C or khoa > C[x][0] for x in dots):", "if not C or khoa > max(v[0] for v in C.values()):"),
        ("Q4_hong_cu_cung_chan", "if any(x not in C or khoa > C[x][0] for x in dots):", "if True:"),
        ("Q4_hong_bo_qua_dot_vang", "x not in C or khoa", "x in C and khoa"),
        ("Q4_hong_biet_dot_so_ca_hai", "(dot,) if co_dot else (1, 2)", "(1, 2)"),
        ("Q4_don_rac_nhan_nan", ", parse_constant=_hang", ""),
        ("Q4_don_rac_nhan_khoa_trung", "object_pairs_hook=_cap, ", ""),
        ("Q4_nhan_bool_dot", "co_dot = type(dot) is int and dot in (1, 2)", "co_dot = dot in (1, 2)"),
        ("Q4_nhan_dot_la", "co_dot = type(dot) is int and dot in (1, 2)", "co_dot = type(dot) is int"),
        ("Q4_ep_kieu_packet", "        co_dot = ", "        p = int(p) if type(p) is str and p.isdigit() else p\n        co_dot = "),
        ("Q4_nuot_loi_ma_hoa", 'd = doc(nd.encode("utf-8"))', 'd = doc(nd.encode("utf-8", "replace"))', 'don[x][1].encode("utf-8")', 'don[x][1].encode("utf-8", "replace")')],
    "rkdw_don_rac_duong_rong": [
        ("Q4_schema_rong_bo_qua", "elif not any(k in d for k in KHOA_RIENG):", "else:"),
        ("Q4_don_rac_loc_chu_truoc", "        if _khoi_m8(nd)[0]:", '        if "don_rac.v1" not in nd or _khoi_m8(nd)[0]:'),
        ("Q4_schema_dem_bo_qua", 'if s.strip() != "don_rac.v1":', 'if s != "don_rac.v1":'),
        ("Q4_don_rac_khong_object_bo_qua", "            d = None\n            if not (", "            if d is not None:\n                continue\n            if not ("),
        ("Q4_packet_khong_duong_bo_qua", "p >= 1 and p != so", "p != so"),
        ("Q4_don_rac_packet_rong_bo_qua", "if (type(p) is int and p >= 1", 'if p in ("", None, _VANG) or (type(p) is int and p >= 1'),
        ("Q4_che_do_rong_bo_qua", ' or che_do == "chay_kho":', ' or che_do == "chay_kho" or not che_do:'),
        ("Q4_che_do_dem_bo_qua", ' or che_do == "chay_kho":', ' or str(che_do).strip() == "chay_kho":'),
        ("Q4_dot_null_truoc_che_do", _B2, '        if nhan == "json" and dot is None and p in (None, so):\n            continue\n' + _B2),
        ("Q4_dot_null_bo_kiem_packet", "elif dot is None and (p is None or (type(p) is int and p == so)):", "elif dot is None:"),
        ("Q4_dot_vang_la_null", "elif dot is None and", "elif dot in (None, _VANG) and"),
        ("Q4_dot_rong_la_null", "elif dot is None and", "elif not dot and"),
        ("Q4_don_rac_nhan_rong_bo_qua", _B2, '        if nhan == "":\n            continue\n' + _B2),
        ("Q4_don_rac_nhan_yaml_bo_qua", _B2, '        if nhan in ("yaml", "yml"):\n            continue\n' + _B2),
        ("Q4_sai_khuon_luon_chan", "if any(x in C and khoa > C[x][0] for x in dots):", "if True:"),
        ("Q4_don_rac_log_la_ung_vien", '"don_rac.v1" in nd if nhan == "json" else _DAU_DON_RAC.search(nd)', '"don_rac.v1" in nd')],
    "rkdw_mien": [
        ("Q4_mien_doc_trong_rao", 'khoi_rao(c["body"])[0], c["body"].replace("\\r\\n", "\\n")', 'c["body"], c["body"]'),
        ("Q4_mien_khop_chuoi_con_ly_do", "elif tu and tu[0] == M:", "elif M in d:"),
        ("Q4_mien_lay_cu", "            chon = c\n", "            chon = chon or c\n"),
        ("Q4_mien_bo_loc_tac_gia", 'if c["user"]["login"] != CHU_KHO:', "if False:"),
        ("Q4_mien_bo_dong_sai", "elif tu and tu[0] == M:", 'elif tu and tu[0] == M and " — " in d:'),
        ("Q4_mien_bo_kiem_hex", "    if not _khop(HEX40, M):\n        return None\n", ""),
        ("Q4_mien_khop_tien_to", "elif tu and tu[0] == M:", "elif tu and tu[0].startswith(M):"),
        ("Q4_mien_tach_dong_lf", "che.splitlines(keepends=True)", 're.findall(r"[^\\n]*\\n|[^\\n]+", che)'),
        ("Q4_mien_trong_html", 'khoi_rao(c["body"])[0], ', 'khoi_rao(c["body"].replace("<!--", "<!__"))[0], '),
        ("Q4_truyen_body_tho", 'json.dumps(mien).encode("ascii")', 'mien["body"].encode("utf-8")'),
        ("Q4_mien_rong_loi_chi_so", "elif tu and tu[0] == M:", "elif tu[0] == M:"),
        ("Q4_mien_chu_truoc_dong", 'if goc[dau:dau + d.index("mien_cong:")].strip():', "if False:")],
    "rkdw_readback_tep": [
        ("Q1_chi_trang_1", "[doc(x) for x in trang]", "[doc(x) for x in trang[:1] + trang[-1:]]"),
        ("Q1_bo_kiem_lien_tuc", 'if trang != [f"comments_p{k:03d}.json" for k in range(1, len(trang) + 1)]:', "if False:"),
        ("Q1_bo_doi_trang_rong", "if not nd or nd[-1] or not all(nd[:-1]):", "if False:"),
        ("Q1_ten_trang_long", "if ten != trang:", "if False:"),
        ("Q1_nuot_json_hong", '_hong(f"{ten} không đọc được như JSON nghiêm: {type(e).__name__}")', "return [] if e else None"),
        ("Q1_readback_json_long", "return doc_json(f.read())", "return json.loads(f.read())"),
        ("Q1_nhan_trang_la", "if not all(isinstance(t, list) for t in nd):", "if False:"),
        ("Q1_bo_kiem_so", 'if type(i.get("number")) is not int or i["number"] != so:', "if False:"),
        ("Q1_issue_khong_object", "    if not isinstance(i, dict):\n", "    i = i[0] if isinstance(i, list) else i\n    if not isinstance(i, dict):\n"),
        ("Q1_bo_kiem_url_issue", 'if not _khop(rf"https://github\\.com/[^/\\s]+/[^/\\s]+/(issues|pull)/{so}", i.get("html_url")):', "if False:"),
        ("Q1_nhan_pr", 'if "pull_request" in i:', "if False:")],
    "rkdw_readback_truong": [
        ("Q1_nhan_id_bool", 'type(c.get("id")) is int', 'isinstance(c.get("id"), int)'),
        ("Q1_nhan_id_0", 'c["id"] >= 1', 'c["id"] >= 0'),
        ("Q1_login_rong_la_nguoi_la", ' and u["login"].strip()', ""),
        ("Q1_bo_kiem_trung_id", ' and c["id"] not in da', ""),
        ("Q1_nhan_ngay_sai", ' and _ngay(c.get("created_at"))', ""),
        ("Q1_bo_kiem_url", """c.get("html_url") == f"{i['html_url']}#issuecomment-{c['id']}" and """, ""),
        ("Q1_nhan_body_null", 'type(c.get("body")) is str and ', "", '        da.add(c["id"])\n', '        da.add(c["id"])\n        c["body"] = c.get("body") or ""\n'),
        ("Q1_user_vang_la_null", ' and "user" in c', ""),
        ("Q1_user_null_la_hong", "        if u is None:\n            continue\n", "")],
    "rkdw_doi_so": [
        ("Q1_nhan_so_0", '_khop(r"[1-9][0-9]*"', '_khop(r"[0-9]+"'),
        ("Q1_repo_bat_ky", 'if not _khop(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or {".", ".."} & set(repo.split("/")):', "if False:"),
        ("Q1_nhan_co_lac_che_do", "if set(ds) - can - them:", "if False:"),
        ("Q1_nhan_co_lap", "if co in ds:", "if False:"),
        ("Q1_nhan_co_viet_tat", "        if co not in CO:", "        co = next((x for x in CO if x.startswith(co)), co)\n        if co not in CO:")],
    "rkdw_lay": [
        ("Q1_dung_trang_dau", "if not t or type(t) is not list:", "if True:"),
        ("Q1_bo_thu_lai", "HET_GIO_MANG = 100, 3, 30", "HET_GIO_MANG = 100, 1, 30"),
        ("Q1_nuot_http", '    _hong(f"HTTP {ma}")', '    return b"[]"'),
        ("Q1_theo_chuyen_huong", "build_opener(_KhongChuyenHuong)", "build_opener()"),
        ("Q1_lay_khong_doc_lai", "        doc_readback(tam, so)\n", ""),
        ("Q1_bo_tran_trang", "range(1, TRAN_TRANG + 2)", "range(1, 999)"),
        ("Q1_ghi_thang_dich", 'tam = tempfile.mkdtemp(prefix=".kdwg-", dir=cha)', "tam = dich\n    os.makedirs(tam, exist_ok=True)",
         "        if os.path.isdir(dich):\n", "        if False:\n", "        if os.path.isdir(tam):\n", "        if False:\n"),
        ("Q1_ghi_de_dich", "(os.path.isdir(dich) and not os.listdir(dich))", "os.path.isdir(dich)"),
        ("Q1_tu_choi_dir_rong", "not (os.path.isdir(dich) and not os.listdir(dich))", "True"),
        ("Q1_bo_kiem_symlink", "os.path.islink(dich) or ", ""),
        ("Q1_lay_nhan_pr", "        doc_readback(tam, so)\n",
         '        try:\n            doc_readback(tam, so)\n        except KhongDoDuoc as e:\n            if e.ma != "la_pr":\n                raise\n'),
        ("Q1_goi_ghi", 'method="GET"', 'method="POST"'),
        ("Q1_sai_thu_tu_token", '("GITHUB_PAT", "GH_TOKEN",', '("GH_TOKEN", "GITHUB_PAT",'),
        ("Q1_in_token", "        loi = type(e).__name__\n    finally", "        loi = str(e)\n    finally"),
        ("Q1_lay_in_stdout", "        os.rename(tam, dich)\n", "        os.rename(tam, dich)\n        print(dich)\n")],
    "rkdw_quyet_dinh": [
        ("Q5_giu_tien_to_thieu", "[x[len(TIEN_TO_THIEU):] for x in loi", "[x for x in loi"),
        ("Q5_tin_rc0", "if rc == 0 and len(duong) == 1 and re.fullmatch(mau, duong[0]):", "if rc == 0:"),
        ("Q5_tu_choi_co_mien", "( \\(CÓ MIỄN: D[0-9]+b?(,D[0-9]+b?)*\\))?", ""),
        ("Q5_bo_crlf_cong", 're.split(r"\\r?\\n", ', 're.split(r"\\n", '),
        ("Q5_bo_neo_packet", "{re.escape(kq['packet'])}", "\\S+"),
        ("Q5_bo_neo_merge", "{re.escape(kq['merge_commit'])}", "\\S+"),
        ("Q5_nhan_hai_dong_duong", "len(duong) == 1 and", "duong and"),
        ("Q5_rc12_khong_chu", "if rc == 12 and chua and", "if rc == 12 and", "= chua[0]", "= chua[0] if chua else None"),
        ("Q5_rc12_khong_thieu", ' and chua and kq["thieu"]:', " and chua:"),
        ("Q5_rc_khac_la_do", "if rc == 12 and chua", "if rc and chua"),
        ("Q5_mat_dong_thieu", "for x in loi if x.startswith(TIEN_TO_THIEU)]", "for x in loi if x.startswith(TIEN_TO_THIEU)][:1]"),
        ("Q5_lo_duong_dan_tam", '.replace(td + os.sep, "<tam>/")', "")],
    "rkdw_cong_khong_do": [
        ("Q5_khong_do_la_do", 'if len(con) < len(kq["thieu"]) and', "if False and"),
        ("Q5_mot_khong_do_la_du", " and all(x == D5_THIEU_DOT and du_hai_dot for x in con):", ":"),
        ("Q5_thieu_dot_la_he_qua", " and du_hai_dot for x", " for x")],
    "rkdw_goi_cong": [
        ("Q5_dung_ban_cay", 'git(root, "show", f"{master}:{t}")[1]', 'open(os.path.join(root, t), "rb").read()'),
        ("Q5_ghi_lai_m8", 'm8.encode("utf-8")', '__import__("yaml").safe_dump(doc_yaml(m8.encode("utf-8"))).encode("utf-8")'),
        ("Q5_truyen_doi_so_lease", '"--lease", _ghi(td, "lease.yaml", lease)]', '"--lease", f"{master}:ops/leases/wp1.yaml"]'),
        ("Q5_goi_cong_du_da_do", "        ap_adr0060(root, dac_ta, master)\n",
         "        try:\n            ap_adr0060(root, dac_ta, master)\n        except Do:\n            goi_cong(root, master, nd, byte_lease, C, None, canh)\n            raise\n"),
        ("Q5_bo_don_tam", "        _xoa(td, canh)\n", "        pass\n"),
        ("Q5_don_ngoai_finally", "    finally:\n        _xoa(td, canh)\n", "    _xoa(td, canh)\n"),
        ("Q5_nuot_loi_don", 'canh.append(f"không xoá được', 'str(f"không xoá được'),
        ("Q5_bo_tran_gio", "_chay(lenh, HET_GIO_CONG,", "_chay(lenh, None,"),
        ("Q5_bo_diet_cay", "        _diet_cay(p)\n", "        p.kill()\n")],
    "rkdw_dau_ra": [
        ("Q5_thieu_khoa_ra", "json.dumps(kq), flush", "json.dumps({k: v for k, v in kq.items() if v is not None}), flush"),
        ("Q5_ma_ly_do_la", 'Do("cong_do"', 'Do("cong_tu_choi"'),
        ("Q5_sai_ma_thoat", '"DO": 12,', '"DO": 1,'),
        ("Q5_doi_so_sai_la_10", "        return 2\n", "        return 10\n"),
        ("Q5_loi_bat_ngo_lot", "except Exception as e:  # Q5.4", "except ZeroDivisionError as e:  # Q5.4")],
    "rkdw_dang_ky": [("MOI_mot_dong", f'"{T}": r"{MAU}"', f'"{T}": r"^{MAU[2:-2]}$"')],
}
_CO_ISSUE, _VET, _NUT = 'if b.count(b"packet_issue") == 1 and nhanh and', '    return ("hong" if re.search(', "        n = nap.get_single_node()\n"
_GOP, _VAI2, _HONG6 = 'if k.tag == _TAG + "merge":', '("executor", "operator"), ("reviewer",', "    if sai := [x for x, d in uv.items() if _sai_truong(d)]:"
_SO, _DICH, _KHAC = "type(x) is int and x >= 1", "if not all(packet_khac(D) for D in dich.get(a, ())):", 'if t == "khac" and b in tep[x])'
DOT_BIEN.update({  # A2: neo là chữ của Q3 trong tệp 1
    "rkdw_tim_tu_dong": [
        ("Q3_lease_van_bat_buoc", '({"--issue", "--readback"}, {"--lease", "--root"})', '({"--issue", "--readback", "--lease"}, {"--root"})'),
        ("Q3_co_lease_van_tim", 'if "--lease" in ds else tim_lease', "if False else tim_lease")],
    "rkdw_tim_ref": [
        ("Q3_chi_quet_nhanh", "sorted(R, key=_byte)", 'sorted((r for r in R if "/heads/" in r), key=_byte)'),
        ("Q3_tra_oid_tag", "    ops = [x[0] if", "    cm = [R[r] for r in ref]\n    ops = [x[0] if"),
        ("Q3_quet_ngoai_R", "    ref, cay, tep = ", '    R = {**dict(x.split() for x in git(root, "for-each-ref", "--format=%(refname) %(objectname)", "refs/remotes/origin")[1].decode()'
         '.splitlines()), **R}\n    ref, cay, tep = '),
        ("Q3_vang_cay_la_hong", 'if x and x[0] != b"40000"]:', 'if not x or x[0] != b"40000"]:'),
        ("Q3_cay_la_tep_bo_qua", "    if la := [", '    goc = [x if x and x[0] == b"40000" else None for x in goc]\n    if la := ['),
        ("Q3_dau_ref_la_bo_qua", "    cm = [x[0] for x in", '    ref = [r for r in ref if _lo(root, [R[r] + "^{commit}"], None, "--batch-check")[0][0]]\n    cm = [x[0] for x in'),
        ("Q3_nuot_loi_cat_file", "for x in ten).encode())[1]", "for x in ten).encode(), nhan=None)[1]")],
    "rkdw_tim_cay": [
        ("Q3_bo_thu_muc_con", 'ngan.append((f"{td}{t}/", h))', "pass"),
        ("Q3_chi_yaml", 't.endswith((".yaml", ".yml"))', 't.endswith(".yaml")'),
        ("Q3_nhan_symlink", '(b"100644", b"100755")', '(b"100644", b"100755", b"120000")'),
        ("Q3_nhan_duoi_la", ' and t.endswith((".yaml", ".yml")):', ":")],
    "rkdw_tim_chu": [
        ("Q3_bo_duong_nhanh", _CO_ISSUE, "if False and"),
        ("Q3_nuot_hong_cua_n", _VET, '    return ("bo" if re.search('),
        ("Q3_hong_la_cua_moi_n", 'b) else "bo"), d', 'b) else "hong"), d'),
        ("Q3_vet_dinh_so", "(?<![0-9])%d(?![0-9])", "%d"),
        ("Q3_nuot_issue_sai_kieu", _VET, '    if p is not None:\n        return "bo", d\n' + _VET),
        ("Q3_issue_so_bang_khong_kieu", "    if type(p) is int:\n", "    if p == so or type(p) is int:\n"),
        ("Q3_vang_issue_bo_qua", _VET, '    if d and p is None:\n        return "bo", d\n' + _VET),
        ("Q3_chi_so_thap_phan", "= nap.construct_object(v)", '= v.value if v.tag == _TAG + "int" and not v.value.isdigit() else nap.construct_object(v)'),
        ("Q3_do_vet_truoc_khi_doc", "    d = doc_noi(b)\n", '    if b"%d" % so not in b:\n        return "bo", {}\n    d = doc_noi(b)\n'),
        ("Q3_tach_dong_rong", 're.compile(rb"^packet_issue:', 're.compile(rb"(?:^|\\f)packet_issue:'),
        ("Q3_dong_dau_la_chu", _CO_ISSUE, "if nhanh and")],
    "rkdw_tim_yaml": [
        ("Q3_quet_bac_neo", _NUT, '        if any(getattr(e, "anchor", None) for e in yaml.parse(b.decode("utf-8"))):\n            raise ValueError("neo")\n' + _NUT),
        ("Q3_bo_qua_lease_co_neo", "    nhanh = _DONG", '    if b": &" in b:\n        return "bo", {}\n    nhanh = _DONG'),
        ("Q3_nhan_khoa_trung", "if k.value in ra:", "if False:"),
        ("Q3_bo_khoa_gop", _GOP, "if False:"),
        ("Q3_khoa_gop_theo_chu", _GOP, 'if k.value == "<<":'),
        ("Q3_trung_khoa_phu_la_hong", _NUT, _NUT + '        if len({str(k.value) for k, _ in n.value}) < len(n.value):\n            raise ValueError("trùng")\n'),
        ("Q3_sai_kieu_la_khong_doc_duoc", "ra[k.value] = SAI_KIEU\n",
         'ra[k.value] = SAI_KIEU\n            if not isinstance(v, yaml.ScalarNode):\n                raise ValueError("kiểu")\n'),
        ("Q3_tag_hong_la_khong_doc_duoc", "contextlib.suppress(Exception)", "contextlib.suppress(ZeroDivisionError)"),
        ("Q3_ung_vien_nhan_sai_kieu", " and SAI_KIEU not in d.values())", ")"),
        ("Q3_khoa_khong_chuoi_la_hong", _GOP, 'if k.tag != _TAG + "str":'),
        ("Q3_dung_ca_tai_lieu", _NUT, _NUT + "        nap.construct_document(n)\n")],
    "rkdw_tim_ban_sau": [
        ("Q3_bo_ban_sau", "    if not nhieu:", "    if True:"),
        ("Q3_ban_sau_mot_buoc", "            cho += moi\n", ""),
        ("Q3_ban_sau_sau_khoa", "cua_n.items() if x not in cu}", "cua_n.items()}",
         "    gio = {", "    S = [x for x in S if x not in cu] or [min(dung.keys() - cu, key=khoa.get)]\n    gio = {"),
        ("Q3_ban_sau_bo_ban_hong", "[x for x in hong if x not in cu]", "list(hong)"),
        ("Q3_vong_sua_bo_ca_hai", " and x not in den[y]}", "}"),
        ("Q3_ban_sau_chi_cung_issue", "_ban_cu(root, dau, {", "_ban_cu(root, [(r, c, {p: x for p, x in t.items() if x in cua_n or x in hong}) for r, c, t in dau], {"),
        ("Q3_canh_qua_xoa", 'if loai == "M" and x != y and "0" * 40 not in (x, y):', "if True:")],
    "rkdw_tim_vai": [
        ("Q3_vai_vang_la_hong", 'd.get("role", "executor") not in', 'd.get("role") not in'),
        ("Q3_bo_operator", _VAI2, '("executor",), ("operator", "reviewer",'),
        ("Q3_nhan_reviewer", _VAI2, '("executor", "operator", "reviewer"), ('),
        ("Q3_nhan_dispatcher", _VAI2 + ' "executor_dispatcher", "operator_dispatcher")', '("executor", "operator", "executor_dispatcher", "operator_dispatcher"), ("reviewer",)'),
        ("Q3_kiem_truong_truoc_vai", _HONG6, _HONG6.replace("uv.items", "con.items")),
        ("Q3_vai_la_bo_qua", '[x for x, d in con.items() if d.get("role", "executor") not in VAI + VAI_BO]', "[]"),
        ("Q3_vai_null_la_vang", "    con = {x: d for", '    con = {x: {k: v for k, v in d.items() if k != "role" or v is not None} for')],
    "rkdw_tim_truong": [
        ("Q3_nhan_ten_khong_chuoi", "type(x) is str and x and", "type(x) is not str or x and"),
        ("Q3_nhan_ten_khoang_trang", " and x == x.strip() for x", " for x"),
        ("Q3_nhan_bool_khoa", _SO, "isinstance(x, int) and x >= 1"),
        ("Q3_ep_so_khoa", _SO, "str(x).isdigit() and int(x) >= 1", '(d["revision"], d["generation"])', '(int(d["revision"]), int(d["generation"]))'),
        ("Q3_khoa_hong_bo_qua", _HONG6, '    uv = {x: d for x, d in uv.items() if all(type(d.get(k)) is int and d[k] > 0 for k in ("revision", "generation"))}\n' + _HONG6),
        ("Q3_chi_kiem_revision", '(d.get("revision"), d.get("generation"))', '(d.get("revision"),)')],
    "rkdw_tim_khoa": [
        ("Q3_lay_ban_dau", "== max(khoa.values())", "== min(khoa.values())"),
        ("Q3_so_generation_truoc", '(d["revision"], d["generation"])', '(d["generation"], d["revision"])'),
        ("Q3_bo_kiem_packet_id", 'if len({d["packet_id"] for d in dung.values()}) > 1:', "if False:"),
        ("Q3_packet_id_truoc_bia_mo", 'd["packet_id"] for d in dung.values()', 'd["packet_id"] for d in uv.values()'),
        ("Q3_bo_gio_cap", "if gio_s and any(", "if False and any("),
        ("Q3_gio_cap_vang_la_mo_ho", "if gio_s and any(gio[x] > max(gio_s)", 'if any(gio[x] > max(gio_s, default="")'),
        ("Q3_gio_cap_bang_la_muon", "gio[x] > max(gio_s)", "gio[x] >= max(gio_s)")],
    "rkdw_tim_bia_mo": [
        ("Q3_bo_bia_mo", ' if not dich.get(d["lease_id"], set()) & ten}', "}"),
        ("Q3_bia_mo_chi_cung_khoa", "set()) & ten}", 'set()) & {e["lease_id"] for e in uv.values() if (e["revision"], e["generation"]) == (d["revision"], d["generation"])}}'),
        ("Q3_vong_bia_mo_chon_bua", 'raise KhongDoDuoc("lease_mo_ho", ke("Q3.7", "mọi ứng viên đều có bia mộ trỏ nhau", uv))', 'return ":".join(nguon(min(uv)))'),
        ("Q3_bia_mo_tro_minh", ' and t != d["lease_id"]:', ":"),
        ("Q3_bia_mo_sai_kieu_bo_qua", 'type(d.get("da_bi_thay_the")) in (str, type(None)) and SAI_KIEU not in d.values()', "True",
         '(d.get("da_bi_thay_the") or "").strip()', '(d["da_bi_thay_the"] if type(d.get("da_bi_thay_the")) is str else "").strip()'),
        ("Q3_bia_mo_rong_la_co", "if t and t != ", 'if d.get("da_bi_thay_the") is not None and t != '),
        ("Q3_bia_mo_issue_khac_la_mo_ho", _DICH, "if dich.get(a):"),
        ("Q3_bia_mo_vai_bi_bo_la_dung", _DICH, 'if not all(packet_khac(D) or D in [d.get("lease_id") for x, d in con.items() if x not in uv] for D in dich.get(a, ())):'),
        ("Q3_bia_mo_mu_la_dung", _DICH, "if not all(packet_khac(D) or not any(D.encode() in b for x, b in tep.items() if x not in uv) for D in dich.get(a, ())):"),
        ("Q3_dich_chi_dong_tran", _KHAC, 'if t == "khac" and re.search(rb"(?m)^lease_id: " + re.escape(b) + rb"$", tep[x]))'),
        ("Q3_dich_bo_ban_cu", _KHAC, _KHAC[:-1] + ' and x in dict((r, t) for r, _, t in dau)["refs/heads/master"].values())'),
        ("Q3_dich_khop_chuoi_con", "return any(type(d.get", "return bool(list(ngoai)) or any(type(d.get"),
        ("Q3_dich_tang_trong", "return any(type(d.get",
         'return any(t == "khac" and re.search(rb"(?m)^ +lease_id: " + re.escape(b) + rb"$", tep[x]) for x, (t, _) in ai.items()) or any(type(d.get'),
        ("Q3_dich_khop_tien_to", 'd.get("lease_id") == D for d in ngoai', 'str(d.get("lease_id")).startswith(D) for d in ngoai'),
        ("Q3_dich_nhan_khong_ro_chu", _KHAC, 'if t in ("khac", "bo") and b in tep[x])',
         'type(d.get("packet_issue")) is int and d["packet_issue"] != so', 'd.get("packet_issue") != so'),
        ("Q3_dich_bo_loai_cua_n", 'if any(d.get("lease_id") == D for d in cua_n.values()) or any(b in tep[x] for x in hong):', "if False:"),
        ("Q3_dich_chi_blob_chon", _DICH, 'if dung[chon].get("da_bi_thay_the") and not all(packet_khac(D) for D in dich.get(a, ())):')],
    "rkdw_tim_dong_hang": [
        *((f"Q3_dt_bo_{ten}", "for k in DANH_TINH))", f'for k in DANH_TINH if k != "{k}"))') for ten, k in (
            ("lease_id",) * 2, ("spec_hash",) * 2, ("spec_path",) * 2, ("spec_ref",) * 2, ("sha_required", "spec_sha256_required"))),
        ("Q3_dt_vang_la_null", "dung[x].get(k, _VANG)", "dung[x].get(k)"),
        ("Q3_dt_bo_kieu", "tuple((type(v), v) for v in (", "tuple(v for v in ("),
        ("Q3_bo_ban_nha", "chon = nha[0] if nha else", "chon = nha[0] if False else"),
        ("Q3_tin_nha_ngoai_s", "for p in duong) if x in S]", "for p in duong) if x]"),
        ("Q3_nha_nhan_symlink", "doc_blob(root, nha_lease, p)[1] for p", 'git(root, "rev-parse", f"{nha_lease}:{p}", nhan=None)[1].decode().strip() for p'),
        ("Q3_lay_han_som", "== max(han.values())", "== min(han.values())"),
        ("Q3_bo_han_du_phong", ' or dung[x].get("lease_expires_at_utc")', ""),
        ("Q3_nuot_han_hong", "        if not nha and not all(_ngay(h)", '        han = {x: h if _ngay(h) else "" for x, h in han.items()}\n        if False and not all(_ngay(h)'),
        ("Q3_hoa_lay_oid_lon", "else min(x for x in S if han", "else max(x for x in S if han")],
    "rkdw_tim_ket_qua": [
        ("Q3_ref_ten_lon_nhat", "in dau if x in t.values())", "in reversed(dau) if x in t.values())"),
        ("Q3_khong_thay_la_mo_ho", 'KhongDoDuoc("khong_thay_lease"', 'KhongDoDuoc("lease_mo_ho"'),
        ("Q3_ly_do_thieu_nguon", "nguon[:TRAN_NGUON]", "nguon[:1]"),
        ("Q3_ly_do_khong_tran", "nguon[:TRAN_NGUON]", "nguon"),
        ("Q3_ly_do_bo_so_luat", 'f"{luat}: {viec}: "', 'f"{viec}: "'),
        ("Q3_ly_do_bo_so_con_lai", ' + (f"; còn {con} nguồn" if con > 0 else "")', ""),
        ("Q3_hong_chi_nguon_dau", 'thiếu hay sai kiểu", sai)', 'thiếu hay sai kiểu", sai[:1])')],
})
_GIET = [(P, "tot = (khoa, nd, d, c)", "tot = tot or (khoa, nd, d, c)")]  # đột biến giết thật, nền của tự kiểm
_TOT = "    tot = hong = None\n"
TU_KIEM = [  # (tên, sửa, kết quả mong đợi), ca đích rkdw_m8
    ("cu_phap", [(P, "import hashlib\n", "import hashlib(\n")], "HONG"),
    ("nhap_mo_dun", [(P, "import hashlib\n", "import khong_co_mo_dun\n")], "HONG"),
    ("thuoc_tinh", [(P, _TOT, _TOT + "    json.khong_co\n")], "HONG"),
    ("thuoc_tinh_boc", [(P, _TOT, _TOT + "    try:\n        json.khong_co\n    except Exception as e:\n        raise AssertionError(f'rkdw_m8: {e}')\n")], "HONG"),
    ("tin_hieu_ca_khac", _GIET + [(T, "raise TinHieuChotCa" + "(s.ten, msg)", 'raise TinHieuChotCa("rkdw_rao", msg)')], "HONG"),
    ("thoat_ma_khac", _GIET + [(T, "return chay_mot_ca" + "(*argv[1:])", "sys.exit(chay_mot_ca(*argv[1:]) or 9)")], "HONG"),
    ("in_stderr", _GIET + [(P, "import hashlib\n", "import hashlib\nimport sys\nprint('x', file=sys.stderr)\n")], "HONG"),
    ("vo_hai", [(P, "  # khoá vắng, khác `null` (Q4.0)", "  # khoá vắng")], "SONG"),
    ("giet_that", _GIET, "GIET"),
]
def chay_mot_ca(ten, tep):
    """Tiến trình con: chạy đúng một ca rồi ghi kết quả vào `tep`. ENV_PROBE: `chay_con` phải lọc credential từ trước, vì mã đột biến đọc env ngay lúc
    nạp và máy chủ giả ghi Authorization vào nhật ký mà ca đỏ in ra. Còn sót biến nào, kể cả mồi của `main`, thì ném, chỉ nêu TÊN."""
    if sot := sorted(k for k, v in os.environ.items() if v == "moi-kdwg" or BI_MAT.search(k)):
        raise RuntimeError(f"giàn: ENV_PROBE: tiến trình con còn thấy {sot}")
    os.environ.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", no_proxy="127.0.0.1", NO_PROXY="127.0.0.1",
                      **{f"GIT_{v}_{k}": "t@t" for v in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")})
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        try:
            CA[ten](BoiCanh(ten, td))
            kq = "DAT"
        except TinHieuChotCa as e:
            kq = f"TIN_HIEU {e.ca}\n{e}"
        except BaseException as e:  # mọi lỗi khác, kể cả AssertionError thường: không phải tín hiệu
            kq = f"LOI {type(e).__name__}\n{e!r}"
    pathlib.Path(tep).write_text(kq, encoding="utf-8", errors="backslashreplace")
def chay_con(ca, sua=()):
    """Trả (GIET | SONG | HONG, chi tiết); SONG là ca đạt. Không `sua` ⇒ chạy trên cây thật."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        goc, kq = pathlib.Path(td) / "cay" if sua else ROOT, pathlib.Path(td) / "kq"
        for tep in (P, T, R, CONG, LAUNCHER) if sua else ():
            (goc / tep).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / tep, goc / tep)
        for tep, cu, moi in sua:
            chu = (goc / tep).read_text(encoding="utf-8")
            if chu.count(cu) != 1:
                return "HONG", f"neo có {chu.count(cu)} chỗ: {cu}"
            (goc / tep).write_text(chu.replace(cu, moi), encoding="utf-8", newline="\n")
        try:
            r = subprocess.run([sys.executable, "-B", str(goc / T), "--ca", ca, str(kq)], stdin=subprocess.DEVNULL, capture_output=True, timeout=900,
                               env={k: v for k, v in os.environ.items() if not BI_MAT.search(k)})
        except subprocess.TimeoutExpired:
            return "HONG", "tiến trình con quá 900 giây"
        if r.returncode or r.stdout or r.stderr or not kq.exists():
            return "HONG", f"rc {r.returncode}: {(r.stdout + r.stderr)[-600:].decode('utf-8', 'replace')}"
        chu = kq.read_text(encoding="utf-8")
        return {"DAT": "SONG", f"TIN_HIEU {ca}": "GIET"}.get(chu.split("\n")[0], "HONG"), chu
def main(argv):
    if argv[:1] == ["--ca"]:
        return chay_mot_ca(*argv[1:])
    if argv not in ([], ["--chi-tiet"]):
        print("dùng: kiem_dong_wp_gate_test.py [--chi-tiet]", file=sys.stderr)
        return 2
    os.environ.update(dict.fromkeys(("kdwg_token", "KDWG_PAT", "kdwg_Secret", "KDWG_KEY", "kdwg_auth"), "moi-kdwg"))  # mồi của ENV_PROBE
    db = [(x[0], ca, [(R if x[0] == "MOI_mot_dong" else P, *x[i:i + 2]) for i in range(1, len(x), 2)]) for ca, ds in DOT_BIEN.items() for x in ds]
    with ThreadPoolExecutor(4) as ex:  # một hàng đợi chung: pha sau không chờ việc dài nhất của pha trước
        kq = list(ex.map(lambda v: chay_con(*v), [(t, ()) for t in CA] + [x[1:] for x in db] + [("rkdw_m8", x[1]) for x in TU_KIEM]))
    kq_ca, kq_db, kq_tk = dict(zip(CA, kq)), list(zip(db, kq[len(CA):])), list(zip(TU_KIEM, kq[len(CA) + len(db):]))
    loi =[f"CA {t}: {ct}" for t, (k, ct) in kq_ca.items() if k != "SONG"] + [f"DOT BIEN {x[0]}: {k} {ct}" for x, (k, ct) in kq_db if k != "GIET"]
    loi += [f"TU KIEM {x[0]}: {k}, mong {x[2]} {ct}" for x, (k, ct) in kq_tk if k != x[2]]
    if len({x[0] for x in db}) != SO_DOT_BIEN or len(db) != SO_DOT_BIEN:
        loi.append(f"bảng có {len(db)} đột biến, {len({x[0] for x in db})} tên; đặc tả đòi {SO_DOT_BIEN}")
    for x in loi:
        print("HONG", x[:3000], file=sys.stderr)
    if argv:
        print("\n".join([f"CA {t}: {'DAT' if k == 'SONG' else 'DO'}" for t, (k, _) in kq_ca.items()] + [f"DOT BIEN {x[0]}: {k}" for x, (k, _) in kq_db]))
    print(f"CA: {sum(k == 'SONG' for k, _ in kq_ca.values())}/{len(CA)} dat\nDOT BIEN: {sum(k == 'GIET' for _, (k, _) in kq_db)}/{len(db)} bi giet dung ly do\n"
          f"TU KIEM PHAN HANG: {'DAT' if all(k == x[2] for x, (k, _) in kq_tk) else 'DO'} ({len(TU_KIEM)} dot bien)\nTONG: {'DO' if loi else 'DAT'}")
    return 1 if loi else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

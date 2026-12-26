#!/usr/bin/env python3
"""kiem-dong-wp-gate-b (#1911) — phản chứng của ops/kiem_dong_wp_mo_lai.py và .github/workflows/ops-kiem-dong-wp.yml (đặc tả r3, mục 6: N1–N19).
Kho git tạm có remote bare và GitHub giả GIỮ TRẠNG THÁI (Issue, sự kiện, comment); mọi lời gọi mạng, tiến trình con và chữ in ra vào MỘT nhật ký
theo thứ tự thời gian. Bộ thu là bản giả đáp theo `s.tra`, trừ N17 chạy bộ thu thật. Mỗi ca, mỗi đột biến chạy trong một tiến trình con (đột biến
trên BẢN SAO TẠM); GIET chỉ khi con thoát 0, stdout và stderr rỗng, tệp kết quả đúng `TIN_HIEU <ca đích>`. Ngoại lệ bất ngờ mà vế không khai
trước là lỗi giàn ⇒ HONG. Không cờ ⇒ bốn dòng; `--chi-tiet` thêm mỗi ID một dòng; `--ca TEN TEP` là đường của tiến trình con."""
import base64, contextlib, copy, functools, hashlib, http.client, http.server, io, json, os, pathlib, re, runpy, shlex, shutil, subprocess, sys, tempfile, threading, types, unicodedata, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ops"))
import kiem_dong_wp_gate_test as A  # noqa: E402  giàn dùng chung: lọc env, tên tệp Windows, git, tín hiệu của ca
from kiem_dong_wp_gate_test import BI_MAT, BO, LoiTiem, TinHieuChotCa, bo, g, nap, rao  # noqa: E402

P, T, W = "ops/kiem_dong_wp_mo_lai.py", "ops/kiem_dong_wp_mo_lai_test.py", ".github/workflows/ops-kiem-dong-wp.yml"
R, GATE, CONG = ".claude/dev/ci_dang_ky_test.py", "ops/kiem_dong_wp_gate.py", ".claude/dev/packet_loop.py"
CHEP = (P, T, W, R, GATE, "ops/kiem_dong_wp_gate_test.py", CONG, ".claude/dev/launcher.py")
SO_CA, SO_DOT_BIEN = 19, 199  # đặc tả mục 6
BAM_TEN = "e8e63aed7e1c8f41df46c98755433831f352f41ebcd0e9825a29ca681b20c07b"  # sha256 của mọi tên ca và đột biến, xếp theo chữ, mỗi tên một dòng
M = A.nap_mo_dun("kdwg_b", P)
G = M.G
TRAN_ENV, DAT_ENV = 32767, os.putenv  # trần của Windows cho cả `TÊN=giá trị`, theo đơn vị UTF-16; quá thì CPython ở đó ném ValueError
def dat_env(ten, v):  # mọi lần ghi `os.environ`, của test lẫn của mã đang kiểm, đi qua đây: quá trần thì nền nào cũng là lỗi giàn
    if (dai := len(f"{os.fsdecode(ten)}={os.fsdecode(v)}".encode("utf-16-le", "surrogatepass")) // 2) > TRAN_ENV:
        raise RuntimeError(f"giàn: biến môi trường {os.fsdecode(ten)} dài {dai} ký tự, Windows chỉ nhận {TRAN_ENV}")
    DAT_ENV(ten, v)
os.putenv = dat_env
# ---------------------------------------------------------------- hằng và bộ dựng đầu vào (kỳ vọng là hằng của test, không lấy từ mã đang kiểm)
N, KHO, CHU, BOT = 7, "ducthangho/tra-luat", "ducthangho", "github-actions[bot]"
WEB, TOKEN = f"https://github.com/{KHO}/issues", "ghs_GIA0123"  # token bịa
B64 = base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()
MOC, TRUOC, SAU, DONG = "2026-11-04T08:36:24Z", "2026-10-01T00:00:00Z", "2026-12-01T00:00:00Z", "2026-12-20T08:00:00Z"
MA_DO = "cong_do dieu_kien_merge_sai spec_hash_lech spec_ref_sai".split()
MA_KD = ("cong_khong_do_duoc cong_khong_ro cong_qua_gio git_loi kho_nong khoi_hong khong_co_m8 khong_doc_duoc_dac_ta khong_thay_lease la_pr "
         "lease_hong lease_mo_ho loi_bat_ngo readback_hong ref_lech").split()
HONG_, CAN, KHONG_GHI = "bo_thu_hong", "cần mở lại", b"can_ghi=false\nviec=\n"
DONG_MIEN, M8 = f"mien_buoc: #{N} mo_lai_wp — lý do thật", "packet: wp7\nmerge_commit: " + "a" * 40 + "\ntree_m: x\nlease_cuoi: y"
RUNNER = {"GITHUB_ACTIONS": "true", "GITHUB_REPOSITORY": KHO, "GITHUB_RUN_ID": "99"}
ISSUE = {"number": N, "html_url": f"{WEB}/{N}", "state": "closed", "closed_at": DONG, "state_reason": "completed", "closed_by": {"login": CHU}}
def LS(**k):
    d = {"packet_issue": N, "packet_id": "wp7", "lease_id": "wp7-r1-g1", "revision": 1, "generation": 1, "role": "executor", "leased_at_utc": SAU, "lease_expires_at_utc": SAU}
    return "".join(f"{a}: {json.dumps(b)}\n" for a, b in bo({**d, **k}).items()).encode()
def cm(i, body, login=CHU):
    return {"id": i, "created_at": SAU, "html_url": f"{WEB}/{N}#issuecomment-{i}", "body": body, "user": {"login": login}}
def RB(*cms, **iss):
    """Một bản readback: Issue N đã đóng cùng các comment (chuỗi là comment của chủ kho)."""
    cs = [cm(n, c) if type(c) is str else c for n, c in enumerate(cms, 1)]
    return {"issue.json": bo({**ISSUE, **iss}), **({"comments_p001.json": cs, "comments_p002.json": []} if cs else {"comments_p001.json": []})}
def L(ma=None, rc=None, ra=None, dk=(), **k):
    """Một lượt đo của bộ thu giả: mã lý do (None là DAT), mã thoát và stdout thay hẳn, khoá JSON thay trong `k`; `dk` là khoá điều khiển giàn:
    lay, ra_lay, loi, treo ("lay" | "qd"), gio (giây trôi qua), doc (bản readback)."""
    qd = k.pop("quyet_dinh", "DAT" if ma is None else "DO" if ma in MA_DO else "KHONG_DO_DUOC")
    j = {**dict.fromkeys(G.KHOA_RA), "schema": "kiem_dong_wp_gate.v1", "issue": N, "quyet_dinh": qd, "ma_ly_do": ma, "thieu": [], "canh_bao": [], "don_rac_url": [], **k}
    return {"rc": {"DAT": 0, "DO": 12, "KHONG_DO_DUOC": 10}[qd] if rc is None else rc, "ra": json.dumps(bo(j)).encode() + b"\n" if ra is None else ra, **dict(dk)}
def V(**k):
    return bo({"schema": "kiem_dong_wp_viec.v1", "issue": N, "closed_at": DONG, "nguoi_dong": CHU, "quyet_dinh": "DO", "ma": "cong_do", "thieu": ["D2 chưa land"],
               "thieu_con": 0, "lease_id": "wp7-r1-g1", "merge_commit": None, "m8_url": None, **k})
VH = {"ma": HONG_, "quyet_dinh": "KHONG_DO_DUOC"}
def luc(giay): return (datetime.now(timezone.utc) + timedelta(seconds=giay)).strftime("%Y-%m-%dT%H:%M:%SZ")
def ev(i, giay=-3600, event="reopened", login=BOT, **k):
    return bo({"id": i, "event": event, "created_at": luc(giay), "actor": {"login": login}, **k})
def gan(x): return [x.swapcase(), x + "x", "x" + x, f" {x} "]  # gần đúng: khác hoa thường, thừa đuôi, thừa đầu, thừa khoảng trắng
def tung(**k): return [{ten: x} for ten, ds in k.items() for x in ds]  # mỗi bản sai đúng một trường
def goi(f, *a):
    """Kết quả của `f(*a)`, hay lớp ngoại lệ mà nó ném."""
    try:
        return f(*a)
    except Exception as e:
        return type(e)
def lap_khoa(khoa): return lambda v: json.dumps(v)[:-1].encode() + f', "{khoa}": {json.dumps(v[khoa])}}}'.encode()
class Web:
    """GitHub giả. `ep` = {(phương thức, đuôi sau /issues/): [cách đáp, …]} lấy dần: ma, sua (hàm sửa thân), gh=False bỏ đầu của GitHub, lam=False
    không đổi trạng thái, 301 trỏ tới bản /chuyen của cùng nội dung (đi theo thì đọc được dữ liệu trông đúng)."""
    def __init__(w, nk):
        w.nk = nk
        class H(http.server.BaseHTTPRequestHandler):
            def dap(h):
                nd = h.rfile.read(int(h.headers.get("Content-Length") or 0))
                nk.append(("mang", h.command, h.path, h.headers.get("Authorization"), nd))
                d = h.path.removeprefix("/chuyen").removeprefix(f"/repos/{KHO}/issues/")
                e = {} if h.path.startswith("/chuyen") else (w.ep.get((h.command, d)) or [{}]).pop(0)
                ma, v = (415, {}) if h.headers.get("Content-Type") != (None if h.command == "GET" else "application/json") else w.tra(h.command, d, nd) if e.get("lam", True) else (200, {})
                b = e.get("sua", lambda v: v)(v)
                b = b if type(b) is bytes else json.dumps(b).encode()
                h.send_response(e.get("ma", ma))
                for k, x in (("X-GitHub-Request-Id", "x") if e.get("gh", True) else ("X", "x"), ("Location", "/chuyen" + h.path), ("Content-Length", str(len(b)))):
                    h.send_header(k, x)
                h.end_headers()
                h.wfile.write(b)
            do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = dap
            def log_message(h, *a): pass
        w.sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        w.sv.daemon_threads, w.sv.block_on_close, w.sv.handle_error = True, False, lambda *a: None
        threading.Thread(target=w.sv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    def moi(w, so=N, ep=None, sk=(), **k):
        w.ep, w.sk, w.cm = ep or {}, list(sk), []
        w.iss = {so: bo({**ISSUE, "number": so, "html_url": f"{WEB}/{so}", **k}), N + 1: {**ISSUE, "number": N + 1, "html_url": f"{WEB}/{N + 1}"}}
    def tra(w, pt, d, nd):
        so, _, duoi = d.partition("/")
        m = re.fullmatch(r"(events|comments)\?per_page=(\d+)&page=(\d+)", duoi)
        if so == "comments" and pt == "GET":
            c = next((c for c in w.cm if str(c["id"]) == duoi), None)
            return (200, c) if c else (404, {})
        if not so.isdecimal() or int(so) not in w.iss:
            return 404, {}
        if m and pt == "GET":
            ds, n, k = w.sk if m[1] == "events" else w.cm, int(m[2]), int(m[3])
            return 200, ds[n * (k - 1):n * k]
        i = w.iss[int(so)]
        if pt == "PATCH" and not duoi:
            i.update(json.loads(nd))
            if i["state"] == "open":
                i.update(closed_at=None, closed_by=None)
                w.sk.append(ev(len(w.sk) + 1, 0))
        elif (pt, duoi) == ("POST", "comments"):
            w.cm.append({**cm(500 + len(w.cm), json.loads(nd)["body"], BOT), "created_at": luc(0), "issue_url": f"https://api.github.com/repos/{KHO}/issues/{so}"})
            return 201, w.cm[-1]
        return (200, i) if not duoi and pt in ("GET", "PATCH") else (404, {})
    def dong(w):
        """Một bên đóng Issue N lại, giờ đóng luôn mới."""
        w.lan = getattr(w, "lan", 0) + 1
        w.iss[N].update(state="closed", closed_at=f"2026-12-21T08:00:{w.lan:02d}Z", closed_by={"login": CHU}, state_reason="completed")
class Ra(io.StringIO):
    def __init__(r, nk):
        super().__init__()
        r.nk = nk
    def write(r, x):
        r.nk.append(("in", x))
        return super().write(x)
class BoiCanh:
    def __init__(s, ten, td):
        s.ten, s.td, s.nk, s.gio, s.dem, s.that, s.bo_thu_that = ten, pathlib.Path(td), [], 0.0, 0, G._chay, False
        (s.td / "tam").mkdir()
        tempfile.tempdir = str(s.td / "tam")
        s.web, G._chay = Web(s.nk), s.chay_gia
        M.GOC_API, M.time = f"http://127.0.0.1:{s.web.sv.server_address[1]}", types.SimpleNamespace(sleep=s.ngu, monotonic=lambda: s.gio)
        s.moi()
    def ngu(s, giay): s.gio += giay
    def chot(s, dk, msg=""):
        if not dk:
            raise TinHieuChotCa(s.ten, msg)
    def moi(s, *tra, fetch=(), **k):
        """Trạng thái đầu của một vế; `tra` là các lượt đáp của bộ thu giả, mục cuối dùng mãi; `fetch`: 0 chạy thật, mã lỗi, "treo", hay (giây trôi,)."""
        s.tra, s.fetch, s.luot = tra or (L("khong_co_m8"),), list(fetch), 0
        s.web.moi(**k)
        return s
    @functools.cached_property
    def kho(s):
        g("init", "-q", "--bare", "-b", "master", s.td / "xa.git")
        s.ref({"heads/ops/l": [LS()]})
        g("clone", "-q", s.td / "xa.git", s.td / "kho")
        M.ROOT = str(s.td / "kho")
        return s.td / "kho"
    def ref(s, refs, keo=False):
        """Thay MỌI ref của máy chủ (master luôn có) bằng {ref: [byte của lease, …]}; `keo` đồng bộ luôn bộ đệm cục bộ."""
        xa = s.td / "xa.git"
        g("update-ref", "--stdin", cwd=xa, nhap="".join(x + "\n" for x in g("for-each-ref", "--format=delete %(refname)", cwd=xa).splitlines()).encode())
        nap(xa, ("refs/heads/master", None, {"a": b"1"}), *(("refs/" + r, None, {f"ops/leases/x{i}.yaml": b for i, b in enumerate(ds)}) for r, ds in refs.items()))
        if keo:
            g("fetch", "-q", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*", cwd=s.kho)
    def chay_gia(s, lenh, tran, ra, loi, cwd=None, env=None, **k):
        """Thay `_chay` của bộ thu: ghi nhật ký, rồi git chạy thật còn bộ thu đáp theo `s.tra`. Treo là một tiến trình ngủ thật, do `_chay` thật canh hạn."""
        s.nk.append(("con", lenh, cwd, dict(os.environ if env is None else env)))
        def treo(): return s.that([sys.executable, "-c", "import time; time.sleep(6)"], tran, ra, loi)
        if "fetch" in lenh and s.fetch:
            x = s.fetch.pop(0)
            if x == "treo" or type(x) is int and x:
                return treo() if x == "treo" else x
            s.gio += x[0] if x else 0
        if lenh[0] == "git" or s.bo_thu_that:
            return s.that(lenh, tran, ra, loi, cwd=cwd, env=env, **k)
        lay = "--lay" in lenh
        s.luot += lay
        t, d = s.tra[min(max(s.luot, 1), len(s.tra)) - 1], pathlib.Path(lenh[lenh.index("--readback") + 1])
        loi.write(t.get("loi", b""))
        if t.get("treo") == ("lay" if lay else "qd"):
            treo()
        if lay:
            if not t.get("lay"):
                d.mkdir()
                for ten, nd in t.get("doc", RB()).items():
                    (d / ten).write_bytes(nd if type(nd) is bytes else json.dumps(nd).encode())
            ra.write(t.get("ra_lay", b""))
            return t.get("lay", 0)
        s.gio += t.get("gio", 0)
        ra.write(t["ra"])
        return t["rc"]
    def chay(s, lenh, lbn=(), **env):
        """Một lượt `main([lenh])` tại chỗ; env của lượt là biến mặc định của runner cộng `env`. `lbn`: tên lớp ngoại lệ bất ngờ được chờ (None: không xét)."""
        s.kho, s.gio = s.kho, 0.0
        s.dem, dau = s.dem + 1, len(s.nk)
        out, tt = s.td / f"out{s.dem}", s.td / f"tt{s.dem}"
        out.touch(), tt.touch()
        ra, loi = Ra(s.nk), io.StringIO()
        with patch.dict(os.environ, bo({**os.environ, **RUNNER, "GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(tt), **env}), clear=True), contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi):
            rc = M.main([lenh])
        ma = re.search(r"ngoại lệ bất ngờ: (\w+)", ra.getvalue())
        if ma and lbn is not None and ma[1] not in lbn:
            raise RuntimeError(f"giàn: ngoại lệ bất ngờ {ma[1]}")
        nk = s.nk[dau:]
        con, mang = [x for x in nk if x[0] == "con"], [x for x in nk if x[0] == "mang"]
        return types.SimpleNamespace(rc=rc, ra=ra.getvalue(), loi=loi.getvalue(), out=out.read_bytes(), tt=tt.read_text(encoding="utf-8"), nk=nk, con=con, mang=mang,
                                     fetch=sum("fetch" in x[1] for x in con), bo_thu=[x for x in con if x[1][0] != "git"], ghi=[x[1:3] + x[4:] for x in mang if x[1] != "GET"])
    def loi_mang(s, pt, *loi):
        """Một vế mới mà mỗi lời gọi mạng `pt` kế tiếp ném một lỗi trong `loi`; hết lỗi thì đi thật."""
        that, cho, _ = M.Phien._gui, list(loi), s.moi()
        def gui(p, m, *a):
            if m == pt and cho:
                raise cho.pop(0)
            return that(p, m, *a)
        return patch.object(M.Phien, "_gui", gui)
    def ket(s, r, rc, chu, che_do):
        """Mã thoát, dòng tóm tắt đủ khuôn B9, và dòng `::error::` có mặt khi và chỉ khi mã khác 0."""
        m = re.fullmatch(rf"Issue #[0-9]+: {re.escape(chu)}, mã lý do (\w+|không có), chế độ {che_do}(, .+)?\n", r.tt)
        return m and r.rc == rc and re.findall("::error::.*", r.ra) == [f"::error::kiem-dong-wp {chu if m[1] == 'không có' else m[1]}"] * (rc != 0)
    def thu(s, rc, chu, lbn=(), **env):
        """Một lượt `thu`, mặc định đường ghi thật: đòi mã thoát, chữ kết luận trong tóm tắt, và 0 phương thức khác GET trên máy chủ."""
        r = s.chay("thu", lbn, **{"GH_TOKEN": TOKEN, "SO_ISSUE": str(N), "AP_DUNG": "true", **env})
        s.chot(s.ket(r, rc, chu, "thật" if env.get("AP_DUNG", "true") == "true" else "khô") and not r.ghi and r.out.isascii(), (rc, chu, r.rc, r.tt, r.ghi, r.ra[-1500:]))
        r.viec = r.out.decode().partition("viec=")[2].strip()
        return r
    def ghi(s, rc, chu, pt, viec=None, lbn=(), **env):
        """Một lượt `ghi`; `pt` là dãy phương thức khác GET mà máy chủ nhận được. VIEC đi dạng UTF-8 vì dạng ASCII dài gấp sáu, có thể quá
        TRAN_ENV; byte ASCII nguyên từ `thu` thì rbmo_day_yaml và rbmo_tran đưa thẳng vào `ghi`."""
        r = s.chay("ghi", lbn, **{"GH_TOKEN": TOKEN, "SO_ISSUE": str(N), "VIEC": json.dumps(viec or V(), ensure_ascii=False), **env})
        s.chot(s.ket(r, rc, chu, "thật") and [x[0] for x in r.ghi] == pt.split() and r.out == b"", (rc, chu, pt, r.rc, r.tt, r.ghi, r.ra[-1500:]))
        return r
# ---------------------------------------------------------------- N1, N2, N19: tệp workflow
CK_, SP_ = "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065"
E_TOKEN, E_SO, E_VIEC = "${{ github.token }}", "${{ github.event.issue.number || inputs.issue }}", "${{ needs.thu.outputs.viec }}"
E_AP = "${{ (github.event_name == 'issues' && vars.KIEM_DONG_WP_AP_DUNG == '1') || (github.event_name == 'workflow_dispatch' && inputs.ap_dung) }}"
PY_ = {"uses": SP_, "with": {"python-version": "3.12"}}
KHUNG_ = {  # mục B1 của đặc tả
    "name": "ops-kiem-dong-wp",
    "on": {"issues": {"types": ["closed"]}, "workflow_dispatch": {"inputs": {
        "issue": {"description": "Số Issue của packet", "required": True, "type": "string"},
        "ap_dung": {"description": "Ghi thật lên Issue (mặc định chạy khô)", "required": False, "default": False, "type": "boolean"}}}},
    "permissions": {},
    "concurrency": {"group": "ops-kiem-dong-wp-" + E_SO, "cancel-in-progress": False},
    "jobs": {
        "thu": {"if": "github.repository == 'ducthangho/tra-luat'", "runs-on": "ubuntu-latest", "timeout-minutes": 25,
                "permissions": {"contents": "read", "issues": "read"},
                "outputs": {"can_ghi": "${{ steps.thu.outputs.can_ghi }}", "viec": "${{ steps.thu.outputs.viec }}"},
                "steps": [{"name": "chỉ chạy bản của nhánh mặc định", "if": "github.ref != format('refs/heads/{0}', github.event.repository.default_branch)", "run": "exit 1"},
                          {"uses": CK_, "with": {"ref": "${{ github.sha }}", "fetch-depth": 0, "persist-credentials": False}}, PY_,
                          {"run": "python3 -m pip install --quiet PyYAML==6.0.3"},
                          {"id": "thu", "run": f"python3 {P} thu", "env": {"GH_TOKEN": E_TOKEN, "SO_ISSUE": E_SO, "AP_DUNG": E_AP}}]},
        "ghi": {"needs": "thu", "if": "needs.thu.outputs.can_ghi == 'true'", "runs-on": "ubuntu-latest", "timeout-minutes": 5,
                "permissions": {"contents": "read", "issues": "write"},
                "steps": [{"uses": CK_, "with": {"ref": "${{ github.sha }}", "persist-credentials": False}}, PY_,
                          {"run": f"python3 {P} ghi", "env": {"GH_TOKEN": E_TOKEN, "SO_ISSUE": E_SO, "VIEC": E_VIEC}}]}}}
def doc_yml(chu):
    """YAML như GitHub hiểu: `on` là chuỗi, chỉ true và false là boolean; khoá trùng ⇒ ValueError."""
    class Nap(yaml.SafeLoader):
        yaml_implicit_resolvers = {k: [r for r in v if r[0] != "tag:yaml.org,2002:bool"] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
    def anh_xa(nap_, n):
        khoa = [nap_.construct_object(k) for k, _ in n.value]
        if len(set(khoa)) < len(khoa):
            raise ValueError("khoá trùng")
        return {k: nap_.construct_object(v, deep=True) for k, (_, v) in zip(khoa, n.value)}
    Nap.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile("^(?:true|false)$"), list("tf"))
    Nap.add_constructor("tag:yaml.org,2002:map", anh_xa)
    return yaml.load(chu, Nap)
def lech(a, b, d=""):
    """Đường dẫn khoá đầu tiên mà `b` khác `a`, so cả kiểu, tập khoá, số mục và thứ tự mục; "" là bằng."""
    if type(a) is not type(b) or type(a) is list and len(a) != len(b):
        return d or "."
    if type(a) is dict and (khac := sorted(a.keys() ^ b.keys())):
        return f"{d}.{khac[0]}"
    con = a.keys() if type(a) is dict else range(len(a)) if type(a) is list else None
    if con is None:
        return "" if a == b else d
    return next((x for x in (lech(a[k], b[k], f"{d}.{k}") for k in con) if x), "")
def bieu_thuc(v, d=""):
    """{đường dẫn khoá: [biểu thức]} của cả cây: mọi `${{ … }}`, và `if:` trần."""
    if type(v) in (dict, list):
        return {a: b for k, x in (v.items() if type(v) is dict else enumerate(v)) for a, b in bieu_thuc(x, f"{d}.{k}").items()}
    ds = re.findall(r"\$\{\{.*?\}\}", v, re.S) or [v] * d.endswith(".if") if type(v) is str else []
    return {d: ds} if ds else {}
def rbmo_hinh_yaml(s):
    chu = (ROOT / W).read_text(encoding="utf-8")
    d = doc_yml(chu)
    s.chot(not lech(KHUNG_, d), ("lệch khung B1 ở", lech(KHUNG_, d)))
    buoc = [j["steps"] for j in d["jobs"].values()]
    dung = [b["uses"] for bs in buoc for b in bs if "uses" in b]
    s.chot(len(dung) == 4 and all(re.fullmatch(r"actions/(checkout|setup-python)@[0-9a-f]{40}", x) for x in dung), dung)
    ban = [[b["with"]["python-version"] for b in bs if "setup-python" in b.get("uses", "")] for bs in buoc]
    s.chot([len(x) for x in ban] == [1, 1] and ban[0] == ban[1], ban)
    x = copy.deepcopy(KHUNG_)
    x["jobs"]["thu"]["steps"].reverse()
    for sai, duong in ((doc_yml(chu.replace("default: false", 'default: "false"')), ".on.workflow_dispatch.inputs.ap_dung.default"), (x, ".jobs.thu.steps.0.env")):
        s.chot(lech(KHUNG_, sai) == duong, ("phép so mù", duong, lech(KHUNG_, sai)))
    with contextlib.suppress(ValueError):
        s.chot(not doc_yml("a: 1\na: 2"), "khoá trùng không bị bác")
def rbmo_day_yaml(s):
    chu = (ROOT / W).read_text(encoding="utf-8")
    d = doc_yml(chu)
    s.chot(chu.count("${{") == 11 and len(bieu_thuc(KHUNG_)) == 14 and bieu_thuc(d) == bieu_thuc(KHUNG_), ("biểu thức", chu.count("${{"), bieu_thuc(d)))
    s.chot(not any("${{" in b.get("run", "") for j in d["jobs"].values() for b in j["steps"]), "biểu thức trong run")
    def chay(job, c):
        b = next(b for b in d["jobs"][job]["steps"] if P in b.get("run", ""))
        tinh = {E_TOKEN: TOKEN, E_SO: str(N), E_VIEC: c["viec"], E_AP: str(c["su_kien"] == "issues" and c["bien"] == "1" or c["su_kien"] == "workflow_dispatch" and c["ap"]).lower()}
        s.chot(all(x in tinh for x in b["env"].values()), ("biểu thức lạ", b["env"]))
        argv = shlex.split(b["run"])
        s.chot(argv[:2] == ["python3", P] and len(argv) == 3, argv)
        return s.chay(argv[2], **{k: tinh[x] for k, x in b["env"].items()})
    for su_kien, bien, ap, mong in (("issues", "1", False, "true"), ("issues", "", False, "false"), ("workflow_dispatch", "", False, "false"), ("workflow_dispatch", "", True, "true")):
        s.moi()
        c = {"su_kien": su_kien, "bien": bien, "ap": ap, "viec": ""}
        r = chay("thu", c)
        ra = dict(x.split("=", 1) for x in r.out.decode().splitlines())
        s.chot(r.rc == 0 and ra["can_ghi"] == mong, (c, r.rc, ra))
        if mong == "true":
            r = chay("ghi", {**c, "viec": ra["viec"]})
            s.chot(r.rc == 0 and s.web.iss[N]["state"] == "open" and len(s.web.cm) == 1, (r.rc, r.ra))
    ma = (ROOT / P).read_text(encoding="utf-8")
    mac_dinh = {*RUNNER, "GITHUB_OUTPUT", "GITHUB_STEP_SUMMARY"}
    khai = {k for j in d["jobs"].values() for b in j["steps"] for k in b.get("env", {})}
    s.chot(set(re.findall(r'_env\("(\w+)"\)', ma)) == khai | mac_dinh and ma.count("os.environ") == 2 and "getenv" not in ma, ("env tệp 2 đọc", khai))
SC_LOAI_TRU = "SC1091,SC2194,SC2050,SC2154,SC2157,SC2043"  # của t137, ops/lease_publish_test.py
def loi_lint(tep, tim=shutil.which, chay=subprocess.run):
    """N19: [] là đạt. Hai phép đo tách nhau như t137, cộng canary mỗi lần: công cụ vắng hay mù đều là lỗi."""
    al, sc = tim("actionlint"), tim("shellcheck")
    if not (al and sc):
        return ["KHONG DO DUOC: thiếu actionlint hay shellcheck"]
    chu = tep.read_text(encoding="utf-8")
    than = [b["run"] for j in doc_yml(chu)["jobs"].values() for b in j["steps"] if "run" in b]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        def do(ten, nd, *lenh):
            (pathlib.Path(td) / ten).write_bytes(nd.encode())  # LF trên mọi nền
            r = chay([*lenh, str(pathlib.Path(td) / ten)], capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
            return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").strip()
        def yml(nd): return do("w.yml", nd, al, "-shellcheck=")
        def sh(nd): return do("run.sh", nd, sc, "-s", "bash", "-e", SC_LOAI_TRU)
        kq = [yml(chu), *map(sh, than)]
        loi = [str(x) for x in kq if x[0] != 0 or x[1]]
        if len(than) != 4 or len(than) != len(re.findall(r"(?m)^ +(?:- )?run: ", chu)):
            loi.append(f"đo {len(than)} thân run")
        c1, c2 = yml(chu.replace("types: [closed]", "types: [dong]")), sh("echo $KDWG_CANARY\n")
        if c1[0] != 1 or c2[0] != 1 or "SC2086" not in c2[1]:
            loi.append(f"canary không bắt: {c1} {c2}")
    return loi
def rbmo_lint(s):
    s.chot(loi_lint(ROOT / W) == [], loi_lint(ROOT / W))
    for vang in ("actionlint", "shellcheck"):
        s.chot("KHONG DO DUOC" in " ".join(loi_lint(ROOT / W, tim=lambda x: None if x == vang else x)), ("vắng công cụ mà không đỏ", vang))
    s.chot(loi_lint(ROOT / W, chay=lambda *a, **k: subprocess.CompletedProcess(a, 0, b"", b"")), "công cụ luôn trả 0 mà không đỏ")
# ---------------------------------------------------------------- N3–N6: đầu vào, Issue, lease
def rbmo_doi_so(s):
    dung = {"GH_TOKEN": TOKEN, "SO_ISSUE": str(N), "AP_DUNG": "true", "VIEC": json.dumps(V())}
    for lenh in ("thu", "ghi"):
        for k in tung(SO_ISSUE=("123; echo pwn", "0", "01", "+1", " 12", "１２", "1２", "", "1234567890"), GITHUB_REPOSITORY=("ducthangho/khac", "", *gan(KHO)),
                      GITHUB_ACTIONS=(BO, *gan("true")), GH_TOKEN=("", "  ", "\n", "ghs\rGIA", "ghs\nGIA")):
            r = s.moi().chay(lenh, ("ValueError",), **{**dung, **k})
            s.chot((r.rc, r.mang, r.con, r.out, r.ra) == (2, [], [], b"", f"kdwg: đầu vào sai: {[*k][0]}\n"), (lenh, k, r.rc, r.mang, r.ra))
        r = s.moi().chay(lenh, ("ValueError",), **{**dung, "GH_TOKEN": f" {TOKEN} \n"})
        s.chot(r.rc == 0 and {x[3] for x in r.mang} == {f"Bearer {TOKEN}"} and {x[3]["GH_TOKEN"] for x in r.con} == ({TOKEN} if lenh == "thu" else set()), (lenh, r.rc, r.mang, r.ra))
    env = {**{k: v for k, v in os.environ.items() if k not in ("SO_ISSUE", "GH_TOKEN", "AP_DUNG", "VIEC")}, **RUNNER, "GITHUB_ACTIONS": "x", "GITHUB_REPOSITORY": "x", "PYTHONIOENCODING": "ascii"}
    for doi_so, ra in (("", "dùng: kiem_dong_wp_mo_lai.py thu | ghi"), ("thu x", "dùng: kiem_dong_wp_mo_lai.py thu | ghi"), ("ghi", "kdwg: đầu vào sai: GITHUB_ACTIONS, GITHUB_REPOSITORY, GH_TOKEN, SO_ISSUE")):
        r = subprocess.run([sys.executable, "-B", str(ROOT / P), *doi_so.split()], capture_output=True, env=env)  # một tiến trình, như Actions chạy
        s.chot((r.returncode, (r.stdout + r.stderr).decode().strip()) == (2, ra), (doi_so, r))
def rbmo_doc_issue(s):
    def ep(*ds): return {"ep": {("GET", str(N)): list(ds)}}
    for k in (tung(pull_request=({}, None), html_url=("https://github.com/ducthangho/khac/issues/7", *gan(ISSUE["html_url"])), number=(8, 7.0, "7"),
                   closed_at=("2026-12-20T08:00:00+07:00", "2026-13-01T00:00:00Z", None, BO), state=(None, BO, *gan("closed"), *gan("open")))
              + [ep(*[{"ma": x}] * lan) for x, lan in ((201, 1), (301, 1), (404, 1), (410, 1), (499, 1), (500, 3), (599, 3), (600, 1))] + [ep({"gh": False}), ep({"sua": lap_khoa("number")}), ep({"sua": lambda v: [v]})]):
        so_get = sum(map(len, k.get("ep", {}).values())) or 1  # đúng số lần đáp đã ép: chỉ 5xx mới được thử lại
        r = s.moi(**k).thu(1, "khong_doc_duoc_issue", ("AttributeError",))
        s.chot(not r.con and len(r.mang) == so_get, (k, so_get, r.con, r.mang))
    s.moi(so=1, number=True).thu(1, "khong_doc_duoc_issue", SO_ISSUE="1")
    s.moi(**ep({"ma": 500}, {"ma": 500})).thu(0, CAN)
    s.chot(not s.moi(so=123456789, state="open", closed_at=None).thu(0, "khong_can", SO_ISSUE="123456789").con, "Issue đang mở mà vẫn quét")
    het, boc = TimeoutError("lộ"), urllib.error.URLError(TimeoutError())
    for loi, rc, chu in (([het] * 2, 0, CAN), ([boc] * 2, 0, CAN), *((x, 1, "khong_doc_duoc_issue") for x in ([het] * 3, [boc] * 3, [OSError("lộ")], [http.client.IncompleteRead(b"")]))):
        with s.loi_mang("GET", *loi):  # chỉ hết giờ mới được thử lại, tối đa ba lần: thử thừa thì gặp máy chủ thật và đọc được
            r = s.thu(rc, chu, ("UnboundLocalError", type(loi[0]).__name__))
        s.chot(rc == 0 or r.tt.endswith(f", {type(loi[0]).__name__}\n"), (loi, r.tt))
def rbmo_la_packet(s):
    cu, hong, s.kho = LS(leased_at_utc=TRUOC, lease_expires_at_utc=TRUOC), b"x: [ 7\n", s.kho
    def xet(rc, chu, refs=None, fetch=()):
        if refs is not None:
            s.ref(refs)
        r = s.moi(fetch=fetch).thu(rc, chu, ("ValueError",))
        s.chot(bool(r.bo_thu) == (chu == CAN), (chu, "số lần gọi bộ thu", len(r.bo_thu)))
        return r
    for rc, chu, refs in ((0, "khong_phai_packet", {}), (0, "khong_phai_packet", {"heads/a": [LS(packet_issue=107)]}), (0, "khong_phai_packet", {"heads/a": [LS(role="reviewer")]}),
                          (0, CAN, {"tags/luu-tru/x": [LS()]}), (0, CAN, {"heads/a": [LS(role="operator")]}), (0, CAN, {"heads/a": [LS(role=BO)]}), (1, "nghi_packet", {"heads/a": [hong]}),
                          (1, "nghi_packet", {"heads/a": [LS(role="excutor")]}), (1, "nghi_packet", {"heads/a": [LS(role=None)]}), (1, "nghi_packet", {"heads/a": [cu, LS(role="excutor")]})):
        xet(rc, chu, refs)
    r = xet(0, "khong_ap", {"heads/a": [cu, hong]})
    s.chot("bỏ qua 1 blob lease hỏng" in r.tt and "bỏ qua" not in xet(0, "khong_ap", {"heads/a": [cu]}).tt, r.tt)
    dau, R = "refs/remotes/origin/HEAD", {}
    with patch.object(G, "git", lambda *a: (0, "".join(f"{'a' * 40} {x}\n" for x in [dau, *gan(dau)]).encode())), patch.object(G, "_quet", lambda goc, x: R.update(x) or ([], {})):
        xet(0, "khong_phai_packet")
    s.chot([*R] == gan(dau), ("chỉ được bỏ đúng ref HEAD", R))
    s.ref({"heads/a": [LS()]}, keo=True)
    xet(0, "khong_phai_packet", {})  # bộ đệm cục bộ còn nhánh đã xoá
    s.ref({"heads/a": [LS()]}, keo=True)
    r = xet(1, "khong_quet_duoc", fetch=[128] * 3)
    s.chot((r.fetch, s.gio, re.findall("quét lease lần (.) hỏng: git_loi", r.ra)) == (3, 40, ["1", "2", "3"]), "phải thử fetch đúng ba lần, cách nhau 20 giây")
    with patch.object(G, "HET_GIO_GIT", 2):
        xet(1, "khong_quet_duoc", fetch=["treo"] * 3)
def rbmo_ap(s):
    s.kho
    AP, KHONG, RO = (0, CAN), (0, "khong_ap"), (1, "khong_ro_moc")
    for mong, *gio in (*((RO, TRUOC, SAU[:-1] + x) for x in ("", "z", "-00:00", ".Z", ".1234567890Z", "Zx")), (AP, TRUOC, SAU[:-1] + ".123456789Z"), (AP, SAU, TRUOC), (RO, TRUOC, 5),
                       (AP, SAU, SAU), (AP, TRUOC, SAU), (AP, BO, SAU), (AP, MOC, MOC), (KHONG, TRUOC, TRUOC), (KHONG, "2026-11-04T08:36:23Z", TRUOC),
                       (AP, TRUOC, "2026-12-01T00:00:00.123456Z"), (AP, TRUOC, "2026-12-01T00:00:00.123456+00:00"), (RO, TRUOC, "2026-12-01T00:00:00+07:00"),
                       (RO, TRUOC, None), (RO, TRUOC, "2026-13-01T00:00:00Z"), (RO, BO, BO)):
        s.ref({"heads/a": [LS(leased_at_utc=gio[0], lease_expires_at_utc=gio[1])]})
        s.moi().thu(*mong, lbn=("TypeError", "KeyError"))
    s.ref({"heads/a": [LS(leased_at_utc=TRUOC, lease_expires_at_utc=TRUOC)], "heads/b": [LS(revision=2)]})
    s.moi().thu(*AP)
    s.chot(M.MOC_ADR0062 == re.search(r'(?m)^ADR0062_TIME = "([^"]+)"', (ROOT / CONG).read_text(encoding="utf-8"))[1] == MOC, "mốc lệch cổng")
# ---------------------------------------------------------------- N7, N8: bộ thu, quyết định
def rbmo_bo_thu(s):
    def do(mong, *tra, luot=1, **k):
        r = s.moi(*tra, **k).thu(0, "DAT" if mong is None else CAN, ("TypeError", "KeyError", "FileNotFoundError", "TimeoutExpired"))
        v = json.loads(r.viec) if r.viec else {"ma": None}
        s.chot(v["ma"] == mong and sum("--lay" in x[1] for x in r.bo_thu) == luot, (mong, luot, tra, v, len(r.bo_thu)))
        return r, v
    s.chot("kdwg: lượt đo 1: DAT \n" in do(None, L())[0].ra, "dòng log của lượt đo")
    _, v = do("cong_do", L("cong_do", thieu=["D2 a", "D4 b"]))
    s.chot((v["quyet_dinh"], v["thieu"]) == ("DO", ["D2 a", "D4 b"]), v)
    do("khong_co_m8", L("khong_co_m8"))
    dat, do_ = L()["ra"], L("cong_do")["ra"]
    for x in (L(rc=0, ra=do_), L(rc=12, ra=dat), L("cong_do", issue=8), L("cong_do", gate_rc=BO), L("cong_do", la=1), L("cong_do", ra=do_ + do_), L("cong_do", schema="x"), L("la"),
              L(HONG_), L("khong_co_m8", quyet_dinh="DO"), L("cong_do", quyet_dinh="KHONG_DO_DUOC"), L(quyet_dinh="DO"), L("cong_do", rc=0, quyet_dinh="DAT"),
              L("cong_do", thieu="x"), L("cong_do", thieu=[5]), L("cong_do", merge_commit=5), L("cong_do", m8_url=5), L("cong_do", lease_id=5), L(rc=1, ra=b""), L(rc=1),
              L(rc=2, ra=b""), L(dk={"lay": 2}), L(dk={"lay": 1}), L(dk={"ra_lay": b"x\n"}), L(dk={"lay": 10, "ra_lay": b"x\n"})):
        do(HONG_, x)
    def doc(rc, ma="cong_do", ra=None, **k): return goi(M.doc_ket_qua, rc, ra or L(ma, 0, **{"issue": 1, "thieu": ["a", "b"], "lease_id": "x", **k})["ra"], 1)  # N là 1 để `True` và `1.0` bằng nó
    dung, sai_kieu = L("cong_do", issue=1)["ra"], dict.fromkeys(("lease_id", "merge_commit", "m8_url"), (5, []))
    s.chot(doc(12)["thieu"] == ["a", "b"] and doc(10, HONG_) is None, "bác JSON đúng khuôn, hay nhận mã riêng của B từ bộ thu")
    s.chot(not any(doc(None, ma, quyet_dinh=x) for ma, qd in ((None, "DAT"), ("cong_do", "DO")) for x in (*gan(qd), qd[:1], qd[1:])), "bộ thu chết (rc None) mà quyết định gần đúng vẫn lọt")
    for k in (tung(schema=gan("kiem_dong_wp_gate.v1"), issue=(True, 1.0, "1"), ma_ly_do=([], 5, None), quyet_dinh=([], 5), thieu=("ab", {}, None, [5, "a"], ["a", 5], ["a", None]), **sai_kieu)
              + tung(ra=(dung + b"\n", dung[:-2] + b', "issue": 1}\n', json.dumps(G.KHOA_RA).encode(), b"5"))):
        s.chot(doc(12, **k) is None, ("nhận JSON sai khuôn", k))
    r, _ = do("cong_do", L("cong_do", dk={"loi": b"".join(b"d%d\n" % i for i in range(30))}))
    s.chot(re.findall("kdwg: d([0-9]+)\n", r.ra) == [str(i) for i in range(10, 30)] * 2, ("20 dòng stderr cuối của mỗi lần gọi", r.ra))
    r, _ = do(None, L("ref_lech"), L(), luot=2)
    s.chot(["fetch" if "fetch" in x[1] else "lay" if "--lay" in x[1] else "qd" for x in r.con if x[1][0] != "git" or "fetch" in x[1]]
           == ["fetch"] + ["fetch", "lay", "qd"] * 2, "phải fetch lại trước mỗi lượt")
    dir_ = [x[1][-1] for x in r.bo_thu[::2]]
    for x, d in zip((r.bo_thu[:2], r.bo_thu[2:]), dir_):
        dau = [sys.executable, "-B", GATE]
        s.chot([y[1] for y in x] == [dau + ["--lay", "--issue", "7", "--readback", d], dau + ["--issue", "7", "--readback", d, "--root", str(s.kho)]], ("argv", x[0][1], x[1][1]))
        s.chot({y[2] for y in x} == {str(s.kho)}, "cwd của bộ thu")
    s.chot(dir_[0] != dir_[1], "hai lượt dùng chung <dir>")
    for ma in ("ref_lech", "git_loi", "cong_khong_do_duoc"):
        s.chot(f"kdwg: lượt đo 3: KHONG_DO_DUOC {ma}\n" in do(ma, L(ma), luot=3)[0].ra and s.gio == 40, ("ba lượt đo cách nhau 20 giây", s.gio))
    do("readback_hong", L("readback_hong"))
    do("readback_hong", L(dk={"lay": 10}), luot=3)
    r, _ = do("git_loi", L(), luot=0, fetch=[0, 128, 128, 128])
    s.chot(not r.bo_thu and r.fetch == 4, ("fetch hỏng mà vẫn gọi bộ thu", r.fetch))
    do("ref_lech", L("ref_lech", dk={"gio": 470}), L())
    s.chot(do("git_loi", L(), luot=0, fetch=[(481,)]) and s.gio == 481, "quá mốc 480 giây mà còn chờ")
    do(None, L(), fetch=[(480,)])
    with patch.object(sys, "executable", "khong-co-python"):  # không khởi động được ⇒ OSError
        do(HONG_, L(dk={"treo": "lay"}))
    for treo, han in (("qd", "HAN_QUYET"), ("lay", "HAN_LAY")):
        with patch.object(M, han, 2):
            do(HONG_, L(dk={"treo": treo}))
def rbmo_quyet(s):
    def viec(ma): return json.dumps({**V(ma=ma, quyet_dinh="DO" if ma in MA_DO else "KHONG_DO_DUOC", thieu=["x"] if ma != HONG_ else [], lease_id=None)}).encode()
    for ma in MA_DO + MA_KD + [HONG_]:
        r = s.moi(L(ma, thieu=["x"])).thu(0, CAN)
        s.chot(r.out == b"can_ghi=true\nviec=" + viec(ma) + b"\n" and f"mã lý do {ma}, chế độ thật" in r.tt, (ma, r.out, r.tt))
    for ap in ("false", "", "True", "1", BO, *gan("true")):
        for ma in ("cong_do", "khong_co_m8") if ap == "false" else ("cong_do",):
            r = s.moi(L(ma)).thu(0, "CHẠY KHÔ: sẽ mở lại", AP_DUNG=ap)
            s.chot(r.out == KHONG_GHI and f"mã lý do {ma}, chế độ khô" in r.tt, (ap, r.out, r.tt))
    s.chot(s.moi(L(rc=1)).thu(1, "CHẠY KHÔ: sẽ mở lại", AP_DUNG="false").out == KHONG_GHI, "chạy khô, bộ thu hỏng")
    for rc, chu, tra, k in ((0, "DAT", L(), {}), (0, "huy", L("cong_do", dk={"doc": RB(state_reason="not_planned")}), {}), (0, "mien", L("cong_do", dk={"doc": RB(DONG_MIEN)}), {}),
                            (0, "khong_can", L(), {"state": "open"}), (1, "khong_doc_duoc_issue", L(), {"number": 8}), (1, "khong_quet_duoc", L(), {"fetch": [128] * 3})):
        s.moi(tra, **k)
        r, ma, them = s.thu(rc, chu), "cong_do" if chu in ("huy", "mien") else "không có", ", phản hồi sai một vế của B2" * (chu == "khong_doc_duoc_issue")
        s.chot(r.out == KHONG_GHI and not s.web.cm and r.tt == f"Issue #7: {chu}, mã lý do {ma}, chế độ thật{them}\n", (chu, r.tt))
    cu = dict(leased_at_utc=TRUOC, lease_expires_at_utc=TRUOC)
    for rc, chu, ds in ((0, "khong_ap", [LS(**cu)]), (0, "khong_phai_packet", []), (1, "nghi_packet", [LS(role="x")]), (1, "khong_ro_moc", [LS(**{**cu, "leased_at_utc": None})])):
        s.ref({"heads/a": ds} if ds else {})
        s.chot(s.moi().thu(rc, chu).out == KHONG_GHI, chu)
# ---------------------------------------------------------------- N9, N10: hủy, miễn
def rbmo_huy(s):
    def xet(chu, *cms, ly_do="not_planned", nguoi=CHU, **k):
        s.moi(L("khong_co_m8", dk={"doc": k.get("doc") or RB(*cms, state_reason=ly_do, closed_by=nguoi and {"login": nguoi})})).thu(0, chu, ("AttributeError",))
    xet("huy")
    xet("huy", ly_do="duplicate")
    xet("huy", cm(1, rao("yaml", M8), "nguoi-la"))
    xet("huy", "không có khối nào")
    for k in (*tung(nguoi=("nguoi-la", BOT, None, *gan(CHU))), {"ly_do": "completed"}, {"ly_do": None}, {"doc": {**RB(state_reason="not_planned"), "comments_p001.json": b"{"}}):
        xet(CAN, **k)
    for x in (rao("yaml", M8), rao("yaml", "packet: [\nlease_cuoi: x"), rao("text", M8), rao("yaml", M8.replace("wp7", "wp8")), cm(1, rao("yaml", M8), BOT)):
        for cms in ((x,), (x, rao("text", "x")), (rao("text", "x"), x)):
            xet(CAN, *cms)
    s.moi(L("ref_lech", dk={"doc": RB(state_reason="not_planned")}), L(dk={"lay": 10}))
    s.chot(json.loads(s.thu(0, CAN, ("TypeError",)).viec)["ma"] == "readback_hong", "phải là kết quả của lượt cuối")
def rbmo_mien(s):
    def dong(ly_do, so=N, buoc="mo_lai_wp", gach="—"): return f"mien_buoc: #{so} {buoc} {gach}{ly_do}"
    def xet(chu, c, ma="cong_do"):
        s.moi(L(ma, dk={"doc": RB(cm(1, "x", "nguoi-la"), {**c, "id": 2, "html_url": f"{WEB}/{N}#issuecomment-2"} if type(c) is dict else c)}))
        s.thu(0, chu)
    s.chot([goi(M.co_mien, [cm(1, dong(" x", x))], 12) for x in ("12", "1２")] == [True, False], "chữ số toàn khổ thành số của Issue")
    xet("mien", "\n".join([dong(" x", 8), dong(" <lý do>"), f"<!-- x --> {DONG_MIEN}", DONG_MIEN]))  # dòng không hợp lệ không che dòng đứng sau
    for c in (DONG_MIEN, f"a\r\nb\r\nc\r\n  {DONG_MIEN}\r\nd", dong(" <a> chữ <b>"), "  " + DONG_MIEN, dong(" <x> đã chữa tay"), rao("text", "x") + "\n" + DONG_MIEN):
        xet("mien", c)
    xet("mien", DONG_MIEN, "dieu_kien_merge_sai")
    for c in (dong(" x", 8), dong(" x", 77), rao("", DONG_MIEN), "> " + DONG_MIEN, f"<!--\n{DONG_MIEN}\n-->", f"<!-- x --> {DONG_MIEN}", dong(" x", gach="-"), dong(""), dong(" "),
              dong(" x", buoc="connector"), dong(" <lý do>"), dong(" <x>"), dong(" <>"), dong(" x").replace("#7", "a" * 40), dong(" x", "07"), dong("  x"), dong(" x").replace(" #", "  #"),
              *(cm(1, DONG_MIEN, x) for x in ("nguoi-la", BOT, *gan(CHU)))):
        xet(CAN, c)
# ---------------------------------------------------------------- N11–N13: phép ghi, trần, VIEC
def rbmo_ghi(s):
    PA, PO, CMT, LBN = ("PATCH", "7"), ("POST", "7/comments"), ("GET", "comments/500"), ("AttributeError", "TypeError", "ValueError", "Hong")
    ke = copy.deepcopy(s.web.iss[N + 1])
    r = s.ghi(0, "đã mở lại", "PATCH POST")
    s.chot(r.ghi[0] == ("PATCH", f"/repos/{KHO}/issues/{N}", b'{"state": "open"}') and r.ghi[1][1] == f"/repos/{KHO}/issues/{N}/comments", r.ghi)
    s.chot(s.web.iss[N]["state"] == "open" and s.web.iss[N + 1] == ke and len(s.web.cm) == 1, "trạng thái máy chủ")
    for k in ({"state": "open", "closed_at": None}, {"state": "open"}, {"closed_at": SAU}):
        for v, rc in ((V(), 0), (V(**VH), 1)):
            s.moi(**k).ghi(rc, "da_doi", "", v)
    for k in ({"closed_at": None}, {"state": "CLOSED"}):
        s.moi(**k).ghi(1, "khong_doc_duoc_issue", "")
    for x in ({"ma": 403, "lam": False}, {"lam": False}):
        s.moi(ep={PA: [x]}).ghi(1, "khong_mo_lai_duoc", "PATCH")
    s.moi(ep={PA: [{"ma": 502}]}).ghi(0, "đã mở lại", "PATCH POST")
    s.moi(ep={PO: [{"ma": 500, "lam": False}]})
    s.chot("POST 500 hay thân sai dạng" in s.ghi(1, "khong_comment_duoc", "PATCH POST", lbn=LBN).tt, "tóm tắt phải nêu mã của POST")
    for sua in (lambda v: [v], lap_khoa("id"), *(lambda v, x=x: {**v, "id": x} for x in (True, 0, "5", 500.0))):
        s.chot(s.moi(ep={PO: [{"sua": sua}]}).ghi(1, "khong_comment_duoc", "PATCH POST", lbn=LBN).mang[-1][1] == "POST", "còn lời gọi sau POST hỏng")
    than, API, nguoi = json.loads(r.ghi[1][2])["body"], f"https://api.github.com/repos/{KHO}/issues/{N}", [None, *tung(login=(CHU, *gan(BOT)))]
    def mot(i): return {PO: [{"sua": lambda v: {**v, "id": 1}}], ("GET", "comments/1"): [{"ma": 200, "sua": lambda v: {**s.web.cm[0], "id": i}}]}  # comment số 1, đọc lại ra `i`
    s.moi(ep=mot(1)).ghi(0, "đã mở lại", "PATCH POST")
    for ep in ([mot(True), {PO: [{"ma": 200}]}, {CMT: [{"ma": 404}]}, {CMT: [{"sua": lambda v: [v]}]}]
               + [{CMT: [{"sua": lambda v, k=k: {**v, **k}}]} for k in tung(id=(500.0, "500", 501), user=nguoi, issue_url=(API[:-1] + "8", *gan(API)), body=(than[:-1], *gan(than)))]):
        s.moi(ep=ep).ghi(1, "khong_comment_duoc", "PATCH POST", lbn=LBN)
    for loi in (OSError("lộ"), http.client.IncompleteRead(b"")):
        for pt, chu, ghi in (("PATCH", "khong_mo_lai_duoc", ""), ("POST", "khong_comment_duoc", "PATCH")):
            with s.loi_mang(pt, loi):
                r = s.ghi(1, chu, ghi, lbn=(type(loi).__name__,))
            s.chot(type(loi).__name__ in r.tt and "lộ" not in r.tt, r.tt)
    s.moi().ghi(1, "đã mở lại", "PATCH POST", V(**VH))
    with patch.dict(os.environ, {**RUNNER, "GH_TOKEN": TOKEN, "SO_ISSUE": str(N)}):
        p, dau = M.Phien(), len(s.nk)
    MO, B_, duong_cmt = {"state": "open"}, {"body": "x"}, p.goc + "/comments"
    for x in (("PATCH", p.goc[:-1] + "8", MO), ("DELETE", p.goc, MO), ("POST", p.goc, B_), ("PATCH", duong_cmt, B_), *(("PATCH", p.goc, x) for x in ({"labels": []}, {"state": "closed"}, {**MO, "x": 1})),
              *(("POST", duong_cmt, x) for x in ({**B_, "x": 1}, {"x": "x"}, *tung(body=(123, None, ["x"]))))):
        s.chot(goi(p.goi_ghi, *x) is ValueError, ("đường ghi lạ đi lọt", x))
    s.chot(len(s.nk) == dau, "đường ghi lạ đã gửi đi")
def rbmo_tran(s):
    def xet(k, sk):
        """`k` = "1/3" … là phải ghi, None là chạm trần, hay chữ kết luận khác."""
        s.moi(sk=sk)
        if k is None:
            s.ghi(1, "cham_tran", "")
        else:
            s.ghi(0, "đã mở lại", "PATCH POST", lbn=("TypeError",))
            s.chot(f" {k} trong 24 giờ" in s.web.cm[0]["body"] and ("thôi mở lại" in s.web.cm[0]["body"]) == (k == "3/3"), ("chỉ comment thứ ba nói trước trần", k, s.web.cm[0]["body"]))
    dem = [ev(i, event="labeled") for i in range(1000, 1098)]
    ba = [ev(1), ev(2), ev(3)]
    xet("1/3", [])
    xet("3/3", ba[:2])
    xet(None, ba)
    xet("3/3", [ev(1, -25 * 3600), *ba[1:]])
    xet("1/3", [ev(i, login=x) for i, x in enumerate((CHU, *gan(BOT)), 1)] + [ev(i, event=x) for i, x in enumerate(gan("reopened"), 10)])
    gio = datetime.now(timezone.utc)
    with patch.object(M, "datetime", types.SimpleNamespace(now=gio.astimezone)):  # đúng 24 giờ trước là ngoài cửa sổ, muộn hơn một giây là trong
        xet("2/3", [ev(i + 1, created_at=(gio + timedelta(hours=-24, seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ")) for i in (0, 1)])
    xet(None, dem + ba)
    xet("3/3", dem + ba[:2] + ba[1:2])
    xet(None, dem + ba[:2] + ba[1:])  # `id` lặp không che sự kiện đứng sau nó
    xet("2/3", [ev(1), ev(2, actor=None)])
    d = "7/events?per_page=100&page="
    for sk, ep in (([], {"1": [{"ma": 301}]}), ([], {"1": [{"gh": False}]}), ([ev(1)], {"1": [{"sua": lambda v: json.dumps(v)[:-2].encode() + b', "id": 1}]'}]}),
                   ([], {"1": [{"sua": lambda v: {}}]}), ([], {"1": [{"sua": lambda v: ""}]}), (dem + ba, {"2": [{"ma": 500}] * 3}),
                   *((x, {}) for hong in ([], *({**ev(2, event="closed"), **k} for k in tung(id=(True, 0, 2.0, "2"), event=("", " ", 5, None), created_at=(None,), actor=("x", {}, *tung(login=(5, None, "", "  "))))),
                                          ev(2, created_at=BO), ev(2, actor=BO)) for x in ([hong], [ev(8), hong], [hong, ev(8)]))):
        s.moi(sk=sk, ep={("GET", d + k): v for k, v in ep.items()}).ghi(1, "khong_dem_duoc", "", lbn=("AttributeError", "TypeError", "KeyError"))
    s.moi(sk=dem + ba[:2] + [ev(9, event="closed")])
    with patch.object(M, "TRAN_TRANG", 1):
        s.ghi(1, "khong_dem_duoc", "")
        xet("2/3", ba[:1])
    s.moi()
    ghi = []
    for _ in range(10):  # một bên đóng lại ngay sau mỗi lần mở
        s.web.dong()
        r = s.thu(0, CAN)
        ghi += s.chay("ghi", GH_TOKEN=TOKEN, SO_ISSUE=str(N), VIEC=r.viec).ghi
        s.web.cm.clear()
    s.chot([x[0] for x in ghi] == ["PATCH", "POST"] * 3, ("vòng lặp đóng mở", [x[0] for x in ghi]))
def rbmo_viec(s):
    """Mỗi VIEC sai phải bị bác bởi đúng các vế nêu tên, đọc từ dòng log, nên vế này không che được vế kia. N ở đây là 1 để `True` và `1.0` bằng nó."""
    ba, day, U = ["a", "b", "c"], ["a"] * 20, f"{WEB}/1#issuecomment-"
    bang = {"": ["", "x", "[]", "5", json.dumps([*V()]), json.dumps(V())[:-1] + ', "issue": 1}', {"la": 1}, {"lease_id": BO}], "schema": tung(schema=("x", None, *gan("kiem_dong_wp_viec.v1"))),
            "issue": tung(issue=(8, True, 1.0, "1", None)), "ma": tung(ma=("la", *gan("cong_do"))), "ma, quyet_dinh": tung(ma=(5, None, [])),
            "quyet_dinh": tung(quyet_dinh=("DAT", "KHONG_DO_DUOC", None, *gan("DO")), ma=("khong_co_m8",)), "closed_at": tung(closed_at=(None, 5, "2026-12-20T08:00:00+07:00")),
            "thieu": tung(thieu=(["a@b"], ["a\nb"], ["a\n"], ["\u212a"], [""], [" "], [5], [None], ["a", "@"], ["@", "a"])), "so_thieu": tung(thieu=(["a"] * 21,)), "thieu, so_thieu": tung(thieu=("a", {}, None)),
            "thieu, so_thieu, thieu_con": [{"thieu": x, "thieu_con": 1} for x in ("a" * 20, None, dict.fromkeys("abcdefghijklmnopqrst"))], "lease_id": tung(lease_id=("a@b", "", " ", 5)),
            "thieu_con": [{"thieu": x, "thieu_con": y} for x, y in ((day, -1), (day, True), (day, 1.0), (day, "1"), (day, None), (ba, 5), (["a"] * 19, 1))],
            "phu": tung(merge_commit=("a" * 39, "a" * 41, "A" * 40, "g" * 40), nguoi_dong=("a b", "-a", "a_b", "é", "a" * 40, "[bot]", "a[bot]x", "", 5),
                        m8_url=(f"{WEB}/8#issuecomment-1", U, U + "0", U + "05", U + "5x", U + "1２", f"x{U}1", U.replace("b.com", "bXcom") + "1"))}
    for ten, k in [(ten, k) for ten, ds in bang.items() for k in ds]:
        r = s.moi(so=1).chay("ghi", ("KeyError", "TypeError", "AttributeError" * (ten in ("thieu", "lease_id"))), GH_TOKEN=TOKEN, SO_ISSUE="1", VIEC=k if type(k) is str else json.dumps(V(**{"issue": 1, **k})))
        s.chot((r.rc, r.mang, r.tt, r.ra) == (2, [], "", "kdwg: đầu vào sai: VIEC" + f": {ten}" * (ten != "") + "\n"), (ten, k, r.rc, r.mang, r.ra))
    for k in ({"thieu": day, "thieu_con": 1}, {"thieu": [], "lease_id": None}, *tung(nguoi_dong=(None, "a" * 39, "a-b[bot]"), merge_commit=("a" * 40,), m8_url=(U + "10",))):
        s.chot(goi(M.doc_viec, json.dumps(V(issue=1, **k)), 1) == V(issue=1, **k), ("bác VIEC đúng", k))
# ---------------------------------------------------------------- N14, N15: chữ ra ngoài
CAM = ["skip ci", "ci skip", "no ci", "skip actions", "actions skip"]
RUA = [  # (chữ bẩn, dạng đã khử), viết tay chứ không tính bằng hàm đang kiểm
    ("@codex review", "?codex review"), ("/land apply 5", "/land apply 5"), (rao("yaml", "lease_cuoi: y\nmerge_commit: x\ntree_m: z"), "???yaml lease_cuoi: y merge_commit: x tree_m: z ???"),
    (rao("json", '{"schema": "don_rac.v1"}'), "???json ??schema?: ?don_rac.v1?? ???"), ("mien_cong: " + "a" * 40 + " D1 — x", "mien_cong: " + "a" * 40 + " D1 — x"),
    (DONG_MIEN, DONG_MIEN), ("<!-- x -->", "??-- x --?"), ("a\u2028b", "a b"), ("a\u202eb", "a?b"), ("＠codex", "?codex"), ("`x`", "?x?"), ("/blob/ops/wp7/", "/blob /ops/wp7/"),
    ("/tree/ops/wp7/", "/tree /ops/wp7/"), ("/blob/tree/x/", "/blob /tree /x/"), (" ".join(f"[{x}]" for x in CAM), " ".join(f"?{x}?" for x in CAM)), ("skip-checks: true", "skip checks: true"),
    ("skip-checks:true", "skip checks:true"), ("Skip-Checks : TRUE", "Skip Checks : TRUE"), ("SKIP-CHECKS:\ttrue", "SKIP CHECKS: true"),
    (unicodedata.normalize("NFD", "D2b thiếu tệp đánh giá"), "D2b thiếu tệp đánh giá")]
def rbmo_than(s):
    s.chot(goi(os.environ.update, {"KDWG_DAI": "\U0001d400" * (TRAN_ENV // 2)}) is RuntimeError, "chốt TRAN_ENV mù")  # 16.383 ký tự là 32.766 đơn vị UTF-16, cộng tên thì quá
    def than(thieu, nguoi={"login": CHU}, **k):
        s.moi(L("cong_do", thieu=thieu, **k), closed_by=nguoi).ghi(0, "đã mở lại", "PATCH POST", json.loads(s.thu(0, CAN, ("AttributeError",)).viec), ("TypeError",))
        b = s.web.cm[0]["body"]
        s.chot(not re.search(r"@|```|~~~|(?m:^/)|/(blob|tree)/|(?i:skip-checks)|" + "|".join(rf"\[{x}\]" for x in CAM), b) and len(b) <= 8000, ("chữ cấm hay quá dài", len(b), b[:3000]))
        canh, cms = [], [cm(500, b, BOT)]
        with contextlib.suppress(G.KhongDoDuoc):
            s.chot(not G.thu_m8(cms, "wp7", canh), "bộ thu nhận comment là M8")
        s.chot(G.thu_don_rac(cms, N, canh) == {} and G.thu_mien(cms, "a" * 40, canh) is None and not M.co_mien(cms, N) and not canh, ("bộ thu tin comment của bot", canh))
        return b
    ban, sach, tot = [a for a, _ in RUA], [b for _, b in RUA], f"{WEB}/{N}#issuecomment-5"
    for i in range(0, 20, 4):
        b = than(ban[:3] + ["", " \n"] + ban[3:] + ["x"] * 3, lease_id="\n".join(ban[i:i + 4]), m8_url=(tot, tot + " @codex", f"{WEB}/8#issuecomment-5")[i // 4 % 3], merge_commit="a" * 40)
        s.chot("\n\n" + "\n".join("    " + x for x in sach) + "\n\nCòn 3 dòng thiếu nữa" in b, ("dòng thiếu", b))
        s.chot(f"- Lease: {' '.join(sach[i:i + 4])}\n" in b and (f"M8: {tot}\n" in b) == (i % 12 == 0) and "a" * 40 + "\n" in b, ("trường phụ", i, b))
        for x in ("mã `cong_do`", DONG, f"`{CHU}`", "*not planned* hoặc *duplicate*", f"`mien_buoc: #{N} mo_lai_wp — <lý do>`", "Đo lại: đóng Issue", f"{KHO}/actions/runs/99"):
            s.chot(x in b, ("thiếu câu", x, b))
    than(["é" * 400] * 25, lease_id="y" * 400)
    for nguoi in (None, {"login": "a b"}):
        b = than([], nguoi, lease_id=" ")
        s.chot("- Người đóng: không rõ, lúc" in b and not re.search("None|Mốc thiếu|Còn|- (Lease|Merge|Bản)", b), ("trường vắng mà vẫn có dòng", b))
    with patch.dict(RUNNER, GITHUB_RUN_ID="99\n@x"):
        s.chot(than([]).endswith(f"{KHO}/actions/runs/"), "GITHUB_RUN_ID lạ vào comment")
    for ban_, sach_ in (("".join(map(chr, range(32, 127))), " ??#?%??()?+,-./0123456789:;?=???ABCDEFGHIJKLMNOPQRSTUVWXYZ????_?abcdefghijklmnopqrstuvwxyz????"), ("—…€\x07ﬁq\u0303²", "—…??ﬁq\u0303²"), ("é" * 400, "é" * 300)):
        s.chot(M.khu(ban_) == sach_, ("danh sách cho phép", M.khu(ban_)))
    s.chot("- Lease: wp7-r1-g1 đợt ế\n" in than([], lease_id="wp7-r1-g1 đợt ế"), "lease_id lành bị đổi")
    for x in ban + sach + ["a" * 296 + "/blob/x", "/tree" * 90, "skip-checks" * 40]:
        s.chot(M.khu(M.khu(x)) == M.khu(x), ("khử không luỹ đẳng", x))
def rbmo_bi_mat(s):
    s.moi(L("cong_do", thieu=["a\nb\r\n::error::y"], dk={"loi": b"::error::x\n::add-mask::x\r\n x\n"}))
    r1 = s.chay("thu", None, GH_TOKEN=TOKEN, SO_ISSUE=str(N), AP_DUNG="true")
    r2 = s.chay("ghi", None, GH_TOKEN=TOKEN, SO_ISSUE=str(N), VIEC=json.dumps(V()))
    che = f"::add-mask::{B64}\n"
    s.chot(r1.ra.count(che) == 1 and "add-mask" not in r2.ra, "phải in đúng một dòng che, chỉ ở `thu`")
    chu = "".join([r1.ra.replace(che, ""), r1.loi, r1.out.decode(), r1.tt, r2.ra, r2.loi, r2.out.decode(), r2.tt, (s.kho / ".git/config").read_text(encoding="utf-8")]
                  + [repr(x[1]) for x in r1.con + r2.con] + [x[2] + x[4].decode() for x in r1.mang + r2.mang] + [c["body"] for c in s.web.cm])
    s.chot(TOKEN not in chu and B64 not in chu, "token hay base64 của nó lọt ra")
    s.chot(next(i for i, x in enumerate(r1.nk) if x[0] == "in" and B64 in x[1]) < next(i for i, x in enumerate(r1.nk) if x[0] == "con"), "che sau tiến trình con đầu tiên")
    for x in r1.con:
        s.chot([x[3].get(k) for k in ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_0", "GIT_CONFIG_VALUE_0")] == ["1", "http.https://github.com/.extraheader", f"AUTHORIZATION: basic {B64}"], ("env con", x[1]))
    s.chot({x[1][0] == "git" for x in r1.con} == {True, False} and not r2.con, "phải thấy cả git lẫn bộ thu")
    for d in (r1.ra.replace(che, "") + r2.ra).splitlines():
        s.chot(d.startswith("kdwg: ") or re.fullmatch(r"::error::kiem-dong-wp \w+", d), ("dòng log lạ", d))
    s.chot((r1.rc, r2.rc, r1.out.count(b"\n")) == (0, 0, 2) and r1.out.startswith(b"can_ghi=true\nviec={") and "kdwg: ::error::x\n" in r1.ra, (r1.out, r1.ra))
    noi = M._noi
    def noi_hong(tep, chu):
        if "tt" in os.path.basename(tep):
            raise LoiTiem(f"x {TOKEN}")
        noi(tep, chu)
    for ten, thay in (("la_packet", lambda so: noi_hong("tt", "")), ("_noi", noi_hong)):
        s.moi()
        with patch.object(M, ten, thay):
            r = s.chay("thu", None, GH_TOKEN=TOKEN, SO_ISSUE=str(N), AP_DUNG="true")
        s.chot((r.rc, r.out) == (1, b"") and "ngoại lệ bất ngờ: LoiTiem\n" in r.ra and TOKEN not in r.ra + r.loi, (ten, r.rc, r.out, "chỉ được in tên lớp"))
# ---------------------------------------------------------------- N16–N18: tập mã, đầu cuối, sổ test
def rbmo_tap_ma(s):
    chu = (ROOT / GATE).read_text(encoding="utf-8")
    lop = {(ma, "DO" if x == "Do" else "KHONG_DO_DUOC") for x, ma in re.findall(r'\b(Do|KhongDoDuoc)\("([a-z0-9_]+)"', chu)}
    lop |= {(ma, qd) for qd, ma in re.findall(r'quyet_dinh="(\w+)", ma_ly_do="(\w+)"', chu)}
    s.chot(len(lop) == 19 and {ma for ma, _ in lop} == set(MA_DO + MA_KD), ("bộ thu đổi tập mã", lop))
    s.chot(set(M.HUONG_DAN) == {ma for ma, _ in lop} | {HONG_} and all(M.HUONG_DAN.values()), "HUONG_DAN lệch tập mã")
    s.chot((M.SO_LAN, M.HET_GIO_MANG, M.TRAN_TRANG, M.CHO_LUOT, M.HAN_BAT_DAU, M.HAN_LAY, M.HAN_QUYET, M.TRAN_MO_LAI, M.TRAN_THIEU) == (3, 30, 100, 20, 480, 180, 420, 3, 20), "hằng của B2, B4, B7")
    s.chot(set(M.QUYET_CUA.items()) == lop | {(HONG_, "KHONG_DO_DUOC")}, "nhóm quyết định lệch bộ thu")
    with patch.dict(sys.modules, {"yaml": None}):
        sys.modules.pop("kiem_dong_wp_gate")
        s.ghi(0, "đã mở lại", "PATCH POST", lbn=("ModuleNotFoundError",))
        m = A.nap_mo_dun("kdwg_khong_yaml", P)
    s.chot(m.G is not G and callable(m.ghi), "phải nạp lại được cả hai mô-đun khi vắng PyYAML")
BOC = """import importlib.util, sys
spec = importlib.util.spec_from_file_location("kdwg", {tep!r})
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
m.GOC_API = {goc!r}
sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")
sys.exit(m.main())
"""
def rbmo_dau_cuoi(s):
    (s.kho / "ops").mkdir()
    (s.kho / GATE).write_text(BOC.format(tep=str(ROOT / GATE), goc=M.GOC_API), encoding="utf-8")
    s.bo_thu_that = True
    for lan in (1, 2):  # lượt 2: readback mang comment của chính bot
        s.web.dong()
        r = s.thu(0, CAN)
        s.chot(json.loads(r.viec)["ma"] == "khong_co_m8", (lan, r.viec, r.ra))
        s.ghi(0, "đã mở lại", "PATCH POST", json.loads(r.viec))
        s.chot(s.web.iss[N]["state"] == "open" and len(s.web.cm) == lan and "`khong_co_m8`" in s.web.cm[-1]["body"], s.web.cm)
    s.web.cm.append(cm(900, DONG_MIEN))
    s.web.dong()
    s.chot(s.thu(0, "mien").out == KHONG_GHI and s.web.iss[N]["state"] == "closed" and len(s.web.cm) == 3, "lời miễn phải để Issue đóng yên")
def rbmo_dang_ky(s):
    m = runpy.run_path(str(ROOT / R))
    mau, x = m["MOI"].get(T), "CA: 19/19 dat\nDOT BIEN: 199/199 bi giet dung ly do\nTU KIEM PHAN HANG: DAT (9 dot bien)\nTONG: DAT\n"
    s.chot(mau is not None and T in m["tim"](ROOT)[0], "tệp test chưa có mục MOI")
    s.chot(all(m["bang_chung_xanh"](v, mau) for v in (x, x[:-1])), "mẫu bác đầu ra đúng")
    for v in ("FAIL\n" + x, "TONG: DO\n" + x, x + "rac\n", x.replace("19/19", "18/19"), x.replace("19/19", "0/0"), x.replace("199/199", "198/199"), x.replace("199/199", "0/0"),
              x.replace("HANG: DAT", "HANG: DO"), x.replace("TONG: DAT", "TONG: DO"), re.sub("TU KIEM.*\n", "", x), ""):
        s.chot(not m["bang_chung_xanh"](v, mau), ("mẫu nhận đầu ra sai", v))
CA = {f.__name__: f for f in (rbmo_hinh_yaml, rbmo_day_yaml, rbmo_doi_so, rbmo_doc_issue, rbmo_la_packet, rbmo_ap, rbmo_bo_thu, rbmo_quyet, rbmo_huy, rbmo_mien, rbmo_ghi,
                              rbmo_tran, rbmo_viec, rbmo_than, rbmo_bi_mat, rbmo_tap_ma, rbmo_dau_cuoi, rbmo_dang_ky, rbmo_lint)}
# ---------------------------------------------------------------- đột biến: (tên, chữ cũ, chữ mới, …); Y sửa tệp 1, chép nguyên bảng của kiem_b.py
DUNG = "      - uses: actions/"
CK, SP = DUNG + "checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2\n", DUNG + "setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5.6.0\n"
REF, SAU_, BAN = "        with:\n          ref: ${{ github.sha }}\n", "          fetch-depth: 0\n", "        with:\n          python-version: \"3.12\"\n"
PER, PIP = "          persist-credentials: false\n", "      - run: python3 -m pip install --quiet PyYAML==6.0.3\n"
GHI, NHOM = "      - run: python3 ops/kiem_dong_wp_mo_lai.py ghi\n", "ops-kiem-dong-wp-${{ github.event.issue.number || inputs.issue }}\n"
CHOT = ("      - name: chỉ chạy bản của nhánh mặc định\n        if: github.ref != format('refs/heads/{0}', github.event.repository.default_branch)\n"
        "        run: exit 1\n")
DK, HUY = "    if: needs.thu.outputs.can_ghi == 'true'\n", "  cancel-in-progress: false\n"
Y = [
    ("Y_types_thanh_closed", "  issues:\n    types: [closed]\n", "  issues: [closed]\n"),
    ("Y_nghe_reopened", "types: [closed]", "types: [closed, reopened]"),
    ("Y_bo_if_kho", "    if: github.repository == 'ducthangho/tra-luat'\n", ""),
    ("Y_bo_chot_ref", CHOT, ""),
    ("Y_chot_ref_sau_checkout", CHOT + CK + REF + SAU_ + PER, CK + REF + SAU_ + PER + CHOT),
    ("Y_checkout_ten_nhanh", "ref: ${{ github.sha }}\n" + SAU_, "ref: ${{ github.event.repository.default_branch }}\n" + SAU_),
    ("Y_bo_persist", SAU_ + PER, SAU_),
    ("Y_quyen_tep_ghi", "permissions: {}\n", "permissions:\n  issues: write\n"),
    ("Y_job_doc_co_quyen_ghi", "      issues: read\n", "      issues: write\n"),
    ("Y_job_ghi_them_contents", "      contents: read\n      issues: write\n", "      contents: write\n      issues: write\n"),
    ("Y_bo_concurrency", "concurrency:\n  group: " + NHOM + HUY, ""),
    ("Y_huy_giua_chung", HUY, "  cancel-in-progress: true\n"),
    ("Y_nhom_chung_moi_issue", "  group: " + NHOM, "  group: ops-kiem-dong-wp\n"),
    ("Y_bo_timeout", "    timeout-minutes: 25\n", ""),
    ("Y_ap_dung_mac_dinh_that", "        default: false\n", "        default: true\n"),
    ("Y_bo_bien_kho", " && vars.KIEM_DONG_WP_AP_DUNG == '1'", ""),
    ("Y_ghi_bo_dieu_kien", DK, ""),
    ("Y_pyyaml_troi", "PyYAML==6.0.3", "PyYAML"),
    ("Y_action_la", SP + BAN + PIP, SP.replace("actions/", "la/") + BAN + PIP),
    ("Y_pip_o_job_ghi", GHI, PIP + GHI),
    ("Y_checkout_tag_troi", CK + REF + PER, DUNG + "checkout@v4\n" + REF + PER),
    ("Y_setup_tag_troi", SP + BAN + PIP, DUNG + "setup-python@v5\n" + BAN + PIP),
    ("Y_sha_ngan", CK + REF + SAU_, DUNG + "checkout@11bd719\n" + REF + SAU_),
    ("Y_ghi_bo_setup_python", SP + BAN + GHI, GHI),
    ("Y_noi_suy_trong_run", "mo_lai.py thu\n", "mo_lai.py thu ${{ inputs.issue }}\n"),
    ("Y_doi_ten_env", "          VIEC: ", "          VIEC_LAM: "),
    ("Y_bieu_thuc_tieu_de_env", "          AP_DUNG: ", "          TIEU_DE: ${{ github.event.issue.title }}\n          AP_DUNG: "),
    ("Y_bieu_thuc_than_if", DK, DK[:-1] + " && !contains(github.event.issue.body, 'x')\n"),
    ("Y_bieu_thuc_nhan_concurrency", NHOM, NHOM[:-1] + "-${{ github.event.issue.labels[0].name }}\n"),
    ("Y_bieu_thuc_nguoi_with", SAU_, SAU_ + "          path: ${{ github.event.sender.login }}\n"),
    ("Y_bieu_thuc_rong_chu_thich", "        run: exit 1\n", "        run: |\n          # ${{ }}\n          exit 1\n"),
    ("Y_lint_on_sai", "types: [closed]", "types: [dong]"),
    ("Y_lint_bieu_thuc_hong", "needs.thu.outputs.viec }}", "needs.thu.outputs.viecc }}"),
    ("Y_lint_run_khong_nhay", "        run: exit 1\n", "        run: echo $KDWG_CANARY\n"),
]
_SO, _HUY_M8, _VAI = 're.fullmatch(r"[1-9][0-9]{0,8}", so)', "for _, _, nd, _ in G._khoi_cua(cm))", "if r in G.VAI]"
_GIO, _KQ, _DAT = "if not gio or None in gio:", "kq = doc_ket_qua(rc, ra, so) or _kd(BO_THU_HONG)", 'if kq["quyet_dinh"] == "DAT":'
_MO, _DOC, _LAI = 'mo_lai = (pt, duong, than) == ("PATCH", self.goc, {"state": "open"})', '    if p.doc_issue()["state"] != "open":', 'kq["ma_ly_do"] in DO_LAI, d'
_PATCH, _POST = 'p.goi_ghi("PATCH", p.goc, {"state": "open"})', 'p.goi_ghi("POST", p.goc + "/comments", {"body": %s})'
_CHE, _TT = '    print(f"::add-mask::{b64}", flush=True)', '    _noi(_env("GITHUB_STEP_SUMMARY"), dong + "\\n")\n'
def _la_dat(rc): return f'kq = dict(_kd(None), quyet_dinh="DAT") if rc == {rc} else {_KQ[5:]}'
DOT_BIEN = {
    "rbmo_hinh_yaml": Y[:24],
    "rbmo_day_yaml": Y[24:31] + [("M_doc_env_la", 'if _env("AP_DUNG") != "true":', 'if (_env("AP_DUNG") or _env("LAM_THAT")) != "true":')],
    "rbmo_doi_so": [
        ("M_so_ep_int", _SO, "so.strip().isdigit()"), ("M_so_khop_dau", _SO, _SO.replace("fullmatch", "match")),
        ("M_bo_kiem_kho", '_env("GITHUB_REPOSITORY") == KHO', "True"), ("M_bo_kiem_actions", '_env("GITHUB_ACTIONS") == "true"', "True"),
        ("M_nhan_token_rong", 'self.token != "" and ', ""), ("M_token_bo_strip", '_env("GH_TOKEN").strip()', '_env("GH_TOKEN")'),
        ("M_token_nhan_xuong_dong", ' and not re.search(r"[\\r\\n]", self.token)', "")],
    "rbmo_doc_issue": [
        ("M_nhan_pr", '                and "pull_request" not in i\n', ""), ("M_bo_kiem_url", '                and i.get("html_url") == f"{WEB}/issues/{self.so}"\n', ""),
        ("M_bo_kiem_so", ' and type(i.get("number")) is int and i["number"] == self.so', ""), ("M_theo_chuyen_huong", "build_opener(G._KhongChuyenHuong)", "build_opener()"),
        ("M_bo_thu_lai_get", "for lan in range(1, SO_LAN + 1):", "for lan in range(SO_LAN, SO_LAN + 1):"), ("M_bo_dau_github", "if not github:", "if False:"),
        ("M_bo_kiem_dang_mo", 'if i["state"] == "open":', "if False:"), ("M_json_long", "return G.doc_json(b)", "return json.loads(b)"),
        ("M_thu_bo_kiem_closed_at", '\n                and (i.get("state") != "closed" or G._ngay(i.get("closed_at")))', ""),
        ("M_state_la_la_dang_mo", 'and i.get("state") in ("open", "closed")', "and True", 'if i["state"] == "open":', 'if i.get("state") != "closed":')],
    "rbmo_la_packet": [
        ("M_moi_issue_la_packet", "    la_packet(p.so)\n", ""), ("M_nhan_vai_reviewer", _VAI, 'if r in (*G.VAI, "reviewer")]'), ("M_bo_vai_operator", _VAI, 'if r == "executor"]'),
        ("M_bo_tag_luu_tru", ', "refs/tags/luu-tru")[1]', ")[1]"), ("M_blob_hong_la_packet", "    if not V:\n", "    if hong and not V:\n        return\n    if not V:\n"),
        ("M_blob_hong_im_lang", "if L or hong:", "if L:"), ("M_vai_la_im_lang", "if L or hong:", "if hong:"), ("M_vai_la_kem_cu_im_lang", "    if L:\n", "    if False:\n"),
        ("M_hang_6_xet_hong", "    if L:\n", "    if L or hong:\n"), ("M_hong_bo_qua_im_lang", 'them=f"bỏ qua {hong} blob lease hỏng" if hong else ""', 'them=""'),
        ("M_bo_fetch_truoc_quet", "            _fetch()\n            b = ", "            b = "),
        ("M_bo_han_fetch", "G.git(ROOT, *shlex", 'setattr(G, "HET_GIO_GIT", None) or G.git(ROOT, *shlex'),
        ("M_quet_loi_la_khong_packet", 'raise KetLuan("khong_quet_duoc", 1)', 'raise KetLuan("khong_phai_packet", 0)')],
    "rbmo_ap": [
        ("M_bo_moc", "if any(g and g >= MOC_ADR0062 for g in gio):", "if True:"), ("M_chi_leased_at", 'for k in ("leased_at_utc", "lease_expires_at_utc") if', 'for k in ("leased_at_utc",) if'),
        ("M_moc_ngat", "g >= MOC_ADR0062", "g > MOC_ADR0062"), ("M_moc_lay_som_nhat", "if any(g and g >=", "if gio and all(g and g >="), ("M_khong_gio_la_cu", _GIO, "if None in gio:"),
        ("M_doi_moc", "04T08:36:24Z", "04T08:36:23Z"), ("M_gio_bo_phan_le", "(?:\\.[0-9]{1,9})?", ""),
        ("M_gio_nhan_mui_khac", "(?:Z|\\+00:00)", "(?:Z|[+-][0-9]{2}:[0-9]{2})"), ("M_gio_hong_im_lang", _GIO, "if not gio:")],
    "rbmo_bo_thu": [
        ("M_tin_ma_0", _KQ, _la_dat(0)), ("M_bo_so_ma_voi_json", "G.MA_THOAT.get(qd) == rc", "qd in G.MA_THOAT"),
        ("M_bo_kiem_issue_json", '            and type(j["issue"]) is int and j["issue"] == so\n', ""), ("M_bo_kiem_khoa_json", " or set(j) != set(G.KHOA_RA):", ":"),
        ("M_nhan_hai_dong", "G.doc_json(b) if len(b.splitlines()) == 1 else None", 'G.doc_json((b.splitlines() or [b""])[0])'),
        ("M_nhan_ma_la", "ma in QUYET_CUA and QUYET_CUA[ma] == qd", "QUYET_CUA.get(ma, qd) == qd"), ("M_bo_nhom_ma_json", " and QUYET_CUA[ma] == qd)", ")"),
        ("M_bo_kieu_thieu", '            and type(j["thieu"]) is list and all(type(x) is str for x in j["thieu"])\n', ""),
        ("M_bo_kieu_truong_phu", '\n            and all(j[k] is None or type(j[k]) is str for k in ("lease_id", "merge_commit", "m8_url"))', ""),
        ("M_ma_2_la_dat", _KQ, _la_dat(2)), ("M_ma_2_do_lai", _LAI, "rc == 2 or " + _LAI), ("M_ma_10_la_dat", _KQ, _la_dat(10)),
        ("M_khong_do_lai", "        if not lai:\n", "        if True:\n"), ("M_do_lai_mai", ', None\n    for lan in range(SO_LAN):', ", None\n    for lan in range(9):"),
        ("M_do_lai_ca_do", _LAI, 'kq["ma_ly_do"] in (*DO_LAI, "cong_do"), d'),
        ("M_bo_fetch_giua_luot", "    try:\n        _fetch()\n", '    try:\n        if d.endswith("luot0"):\n            _fetch()\n'),
        ("M_fetch_hong_di_tiep", '        return _kd("git_loi"), True, None\n', "        pass\n"), ("M_bo_moc_480", "if time.monotonic() - t0 > HAN_BAT_DAU:", "if False:"),
        ("M_lay_hong_im_lang", "if rc == 10 and not ra:", "if False:", "if rc != 0 or ra:", "if rc not in (0, 10) or ra:"),
        ("M_bo_han_bo_thu", "BO_THU, *co], han, ra, loi", "BO_THU, *co], None, ra, loi")],
    "rbmo_quyet": [
        ("M_dat_van_ghi", _DAT, "if False:"), ("M_do_bo_qua", _DAT, 'if kq["quyet_dinh"] != "KHONG_DO_DUOC":'),
        ("M_khong_do_duoc_bo_qua", _DAT, 'if kq["quyet_dinh"] != "DO" and kq["ma_ly_do"] != BO_THU_HONG:'),
        ("M_bo_thu_hong_bo_qua", _DAT, _DAT[:-1] + ' or kq["ma_ly_do"] == BO_THU_HONG:'),
        ("M_ap_dung_long", 'if _env("AP_DUNG") != "true":', 'if _env("AP_DUNG").lower() not in ("true", "1"):'), ("M_kho_im_lang", '"CHẠY KHÔ: sẽ mở lại"', '"khong_ghi"'),
        ("M_bo_dong_viec_rong", '\\nviec={e.viec}\\n")', '\\n" + (f"viec={e.viec}\\n" if e.viec else ""))'),
        ("M_viec_lot_khi_khong_ghi", "'true' if e.viec else", "'true' if e.chu[0] == 'c' else", "1 if ma == BO_THU_HONG else 0, ma)", "1 if ma == BO_THU_HONG else 0, ma, viec=dung_viec(i, kq, p.so))")],
    "rbmo_huy": [
        ("M_huy_moi_nguoi", ' and nguoi.get("login") == CHU_KHO', ""),
        ("M_huy_null_la_chu_kho", 'isinstance(nguoi, dict) and nguoi.get("login") == CHU_KHO', '(nguoi is None or nguoi.get("login") == CHU_KHO)'),
        ("M_huy_moi_ly_do", 'i.get("state_reason") in ("not_planned", "duplicate") and ', ""), ("M_huy_bo_duplicate", '("not_planned", "duplicate")', '("not_planned",)'),
        ("M_huy_bo_kiem_m8", "\n            and not any(G._khoi_m8(nd)[0] " + _HUY_M8, ""), ("M_huy_bo_qua_m8_hong", "G._khoi_m8(nd)[0] for", "G._khoi_m8(nd)[1] for"),
        ("M_huy_loc_nhan_rao", _HUY_M8, "for _, nhan, nd, _ in G._khoi_cua(cm) if nhan in G.NHAN_DU_LIEU)"), ("M_huy_loc_packet", _HUY_M8, _HUY_M8[:-1] + ' if f"wp{so}" in nd)'),
        ("M_huy_khi_mu", "        return None\n    with open(", '        return "huy"\n    with open('),
        ("M_dir_luot_truoc", "        kq, lai, d = mot_luot(", "        truoc = d\n        kq, lai, d = mot_luot(", "        if not lai:\n", "        d = d or truoc\n        if not lai:\n")],
    "rbmo_mien": [
        ("M_mien_moi_tac_gia", 'if c["user"]["login"] != CHU_KHO:', "if False:"), ("M_mien_bo_kiem_so", "if not m or int(m[1]) != so:", "if not m:"),
        ("M_mien_trong_rao", 'G.khoi_rao(c["body"])[0], ', 'c["body"].replace("\\r\\n", "\\n"), '), ("M_mien_chu_truoc", "if goc[dau:dau + len(d) - len(d.lstrip())].strip():", "if False:"),
        ("M_mien_gach_ngan", ") mo_lai_wp — (", ") mo_lai_wp [—-] ("), ("M_mien_ly_do_rong", " — (\\S.*)", " —(.*)"), ("M_mien_buoc_bat_ky", ") mo_lai_wp — (", ") \\w+ — ("),
        ("M_mien_nhan_giu_cho", 'if re.fullmatch(r"<[^<>]*>", m[2]):', "if False:"), ("M_bo_mien", 'return "mien" if co_mien(cm, so) else None', "return None")],
    "rbmo_ghi": [
        ("M_bo_patch", _PATCH + "[0]", "200"), ("M_bo_post", "    than = viet_than(v, lan)\n", '    raise KetLuan("đã mở lại", hong, v["ma"])\n    than = ""\n'),
        ("M_comment_truoc", "    try:\n        ma = " + _PATCH, "    " + _POST % "viet_than(v, lan)" + "\n    try:\n        ma = " + _PATCH),
        ("M_patch_them_truong", _MO, 'mo_lai = (pt, duong) == ("PATCH", self.goc)', _PATCH, _PATCH[:-2] + ', "state_reason": "reopened"})'),
        ("M_bo_so_closed_at", ' or i["closed_at"] != v["closed_at"]:', ":"), ("M_bo_doc_lai", _DOC, "    if False:"),
        ("M_loi_patch_la_xong", _DOC, '    if ma != 200:\n        raise KetLuan("đã mở lại", hong, v["ma"])\n' + _DOC),
        ("M_thu_lai_post", "        c = G.doc_json(b) if", "        if ma >= 500:\n            ma, _, b = " + _POST % "than" + "\n        c = G.doc_json(b) if"),
        ("M_bo_doc_lai_comment", "p.lay(f\"/repos/{KHO}/issues/comments/{c['id']}\")", '{"id": c["id"], "issue_url": f"{URL_ISSUE_API}{p.so}", "user": {"login": BOT}, "body": than}'),
        ("M_bo_kiem_issue_url", '                and r.get("issue_url") == f"{URL_ISSUE_API}{p.so}"\n', ""), ("M_bo_kiem_than", '\n                and r.get("body") == than', ""),
        ("M_noi_duong_ghi", _MO, 'mo_lai = (pt, than) == ("PATCH", {"state": "open"}) and duong.startswith(f"/repos/{KHO}/issues/")'),
        ("M_noi_phuong_thuc", "if not (mo_lai or dang):", 'if pt != "DELETE" and not (mo_lai or dang):'), ("M_bo_thu_hong_xanh", 'hong = 1 if v["ma"] == BO_THU_HONG else 0', "hong = 0"),
        ("M_da_doi_che_bo_thu_hong", 'KetLuan("da_doi", hong, ', 'KetLuan("da_doi", 0, '),
        ("M_closed_at_hong_la_da_doi", '    i = p.doc_issue()\n    if i["state"] == "open" or', '    try:\n        i = p.doc_issue()\n    except KetLuan:\n        raise KetLuan("da_doi", hong)\n    if i["state"] == "open" or'),
        ("M_than_post_json_long", "c = G.doc_json(b) if", "c = json.loads(b) if"), ("M_id_comment_nhan_bool", 'type(c.get("id")) is int', 'isinstance(c.get("id"), int)')],
    "rbmo_tran": [
        ("M_bo_tran", "if lan > TRAN_MO_LAI:", "if False:"), ("M_tran_lech_mot", "if lan > TRAN_MO_LAI:", "if lan > TRAN_MO_LAI + 1:"), ("M_dem_ca_nguoi", ' and e["actor"]["login"] == BOT', ""),
        ("M_bo_cua_so_24h", ' and e["created_at"] > moc', ""), ("M_chi_trang_dau", "if not trang:", "if not trang or k == 2:"),
        ("M_dem_hong_la_0", 'raise KetLuan("khong_dem_duoc", 1, them=str(e)) from None', "return 0"),
        ("M_dem_comment", "lan = dem_mo_lai(p) + 1", 'lan = sum(c["user"]["login"] == BOT for c in p.lay(f"{p.goc}/comments?per_page=100&page=1")) + 1'),
        ("M_cham_tran_van_comment", 'raise KetLuan("cham_tran", 1, v["ma"])', 'raise KetLuan("cham_tran", 1, str(' + _POST % '"x"' + "[0]))"),
        ("M_dem_trung_id", '                if e["id"] in da:\n                    continue\n', ""), ("M_actor_null_la_hong", '(e["actor"] is None or isinstance', "(isinstance"),
        ("M_su_kien_theo_301", "build_opener(G._KhongChuyenHuong)", 'build_opener(*[] if "/events" in duong else [G._KhongChuyenHuong])'),
        ("M_su_kien_bo_dau_github", "if not github:", 'if not github and "/events" not in duong:'),
        ("M_su_kien_json_long", "return G.doc_json(b)", 'return (json.loads if "/events" in duong else G.doc_json)(b)'),
        ("M_su_kien_bo_kiem_phan_tu", " or not all(map(dung, trang))", ""), ("M_su_kien_id_nhan_bool", 'type(e.get("id")) is int', 'isinstance(e.get("id"), int)')],
    "rbmo_viec": [
        ("M_tin_viec", 'raise DauVaoSai("VIEC: " + ", ".join(sai))', "pass"), ("M_bo_schema_viec", 'v["schema"] == SCHEMA_VIEC', "True"),
        ("M_bo_so_issue_viec", 'type(v["issue"]) is int and v["issue"] == so', "True"), ("M_bo_kiem_ma_viec", "type(ma) is str and ma in QUYET_CUA,", "True,"),
        ("M_bo_cap_quyet_ma", 'type(ma) is str and v["quyet_dinh"] == QUYET_CUA.get(ma, v["quyet_dinh"])', "True"), ("M_bo_kiem_closed_at", 'G._ngay(v["closed_at"])', "True"),
        ("M_bo_kiem_thieu_viec", "type(thieu) is list and all(map(sach, thieu))", "True"), ("M_bo_tran_thieu_viec", "type(thieu) is list and len(thieu) <= TRAN_THIEU", "True"),
        ("M_bo_kiem_thieu_con", "type(con) is int and con >= 0 and (con == 0 or type(thieu) is list and len(thieu) == TRAN_THIEU)", "True"),
        ("M_bo_kiem_lease_id", 'v["lease_id"] is None or sach(v["lease_id"])', "True"),
        ("M_bo_kiem_truong_phu", 'all(_phu_dung(k, v[k], so) for k in ("nguoi_dong", "merge_commit", "m8_url"))', "True")],
    "rbmo_than": [
        ("M_bo_khu", "def khu(s):\n", "def khu(s):\n    return s\n"), ("M_khu_danh_sach_cam", 'if c in CHO_PHEP or unicodedata.category(c)[0] in "LMN" else', 'if c not in "@[]<>`" else'),
        ("M_bo_nfc", '    s = unicodedata.normalize("NFC", s)\n', ""), ("M_bo_tach_blob", '    s = re.sub(r"/(blob|tree)(?=/)", r"/\\1 ", s)\n', ""),
        ("M_tach_blob_khong_luy_dang", '(?=/)", r"/\\1 "', '/", r"/\\1 /"'), ("M_bo_be_skip_checks", '    s = re.sub(r"(?i)skip-checks", lambda m: m[0].replace("-", " "), s)\n', ""),
        ("M_be_skip_checks_phan_biet_hoa", 'r"(?i)skip-checks"', 'r"skip-checks"'), ("M_bo_khu_lease_id", 'khu(kq["lease_id"] or "")', '(kq["lease_id"] or "")'),
        ("M_than_trong_rao", '"", *("    " + x for x in v["thieu"])]', '"```", *v["thieu"], "```"]'), ("M_bo_thut_dong", '*("    " + x for', "*(x for"),
        ("M_mat_dong_thieu", 'for x in v["thieu"])]', 'for x in v["thieu"][1:])]'), ("M_bo_so_con_lai", 'if v["thieu_con"]:', "if False:"), ("M_bo_tran_dai", "return s[:300]", "return s"),
        ("M_bo_cau_mien", "một dòng `mien_buoc: #{so} mo_lai_wp — <lý do>`", "lời miễn"), ("M_bo_chu_duplicate", " hoặc *duplicate*", ""),
        ("M_tin_m8_url", "x if _phu_dung(k, x, so) else None", 'x if k == "m8_url" or _phu_dung(k, x, so) else None')],
    "rbmo_bi_mat": [
        ("M_in_token", '    i = p.doc_issue()\n    if i["state"] == "open":', '    log(p.token)\n    i = p.doc_issue()\n    if i["state"] == "open":'),
        ("M_token_vao_url", "GOC_API + duong,", 'GOC_API + duong + "?t=" + self.token,'), ("M_bo_xac_thuc_git", 'GIT_CONFIG_COUNT="1", ', ""), ("M_bo_add_mask", _CHE, "    pass"),
        ("M_add_mask_muon", _CHE, "    pass", "    la_packet(p.so)\n", "    la_packet(p.so)\n" + _CHE + "\n"), ("M_chep_stderr_tho", "            log(d)\n", "            print(d)\n"),
        ("M_output_khong_json", "for k in KHOA_VIEC})", "for k in KHOA_VIEC}, indent=1)"), ("M_in_thong_diep_ngoai_le", "bất ngờ: {type(e).__name__}", "bất ngờ: {e}"),
        ("M_ghi_output_som", _TT, "", "    return e.thoat\n", _TT + "    return e.thoat\n")],
    "rbmo_tap_ma": [
        ("M_thieu_huong_dan", '("khong_co_m8", "khoi_hong"), "', '("khong_co_m8",), "'), ("M_thua_huong_dan", '(("cong_do",), "', '(("cong_do", "la"), "'),
        ("M_sai_nhom_ma", '"spec_hash_lech", "spec_ref_sai"), "DO"),', '"spec_hash_lech"), "DO"), "spec_ref_sai": "KHONG_DO_DUOC",'),
        ("M_ghi_can_yaml", '    v = doc_viec(_env("VIEC"), p.so)\n', '    import yaml\n    v = yaml and doc_viec(_env("VIEC"), p.so)\n')],
    "rbmo_dau_cuoi": [
        ("M_sai_root_bo_thu", '"--root", ROOT)', '"--root", os.path.dirname(ROOT))'), ("M_dir_readback_cu", 'os.path.join(td, f"luot{lan}")', 'os.path.join(tempfile.gettempdir(), "kdwg-cu")')],
    "rbmo_dang_ky": [("MOI_mot_dong", f'"{T}": r"{A.MAU}"', f'"{T}": r"^{A.MAU[2:-2]}$"')],
    "rbmo_lint": Y[31:] + [("T_lint_vang_la_dat", 'return ["KHONG DO DUOC' + ": thiếu", 'return [] and ["KHONG DO DUOC: thiếu'),
                           ("T_lint_bo_canary", 'if c1[0] != 1 or c2[0] != 1' + ' or "SC2086" not in c2[1]:', "if False:")],
}
TEP_CUA = {"Y": W, "M": P, "T": T, "MOI": R}
_GIET, _NEN = [(P, 'v["schema"] == SCHEMA_VIEC', "True")], '    ma, thieu, con = v["ma"], v["thieu"], v["thieu_con"]\n'
TU_KIEM = [  # (tên, sửa, kết quả mong đợi), ca đích rbmo_viec
    ("cu_phap", [(P, "import base64, ", "import base64(, ")], "HONG"), ("nhap_mo_dun", [(P, "import base64, ", "import khong_co_mo_dun, base64, ")], "HONG"),
    ("thuoc_tinh", [(P, _NEN, _NEN + "    json.khong_co\n")], "HONG"),
    ("thuoc_tinh_boc", [(P, _NEN, _NEN + "    try:\n        json.khong_co\n    except Exception as e:\n        raise AssertionError(f'rbmo_viec: {e}')\n")], "HONG"),
    ("tin_hieu_ca_khac", _GIET + [(T, "raise TinHieuChotCa" + "(s.ten, msg)", 'raise TinHieuChotCa("rbmo_ghi", msg)')], "HONG"),
    ("thoat_ma_khac", _GIET + [(T, "return A.chay_mot_ca" + "(*argv[1:])", "sys.exit(A.chay_mot_ca(*argv[1:]) or 9)")], "HONG"),
    ("in_stderr", _GIET + [(P, "KHOA_VIEC = (", "print('x', file=sys.stderr)\nKHOA_VIEC = (")], "HONG"),
    ("vo_hai", [(P, "  # LF trên mọi nền", "")], "SONG"), ("giet_that", _GIET, "GIET")]
def chay_con(ca, sua=()):
    """Trả (GIET | SONG | HONG, chi tiết); SONG là ca đạt. Không `sua` ⇒ chạy trên cây thật. Con không thấy biến nào mang tên bí mật."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
        goc, kq = pathlib.Path(td) / "cay" if sua else ROOT, pathlib.Path(td) / "kq"
        for tep in CHEP if sua else ():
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
        A.CA, A.BoiCanh = CA, BoiCanh  # mượn tiến trình con của bộ test bộ thu, gồm ENV_PROBE
        return A.chay_mot_ca(*argv[1:])
    if argv not in ([], ["--chi-tiet"]):
        print("dùng: kiem_dong_wp_mo_lai_test.py [--chi-tiet]", file=sys.stderr)
        return 2
    os.environ.update(dict.fromkeys(("kdwg_token", "KDWG_PAT", "kdwg_Secret", "KDWG_KEY", "kdwg_auth"), "moi-kdwg"))  # mồi của ENV_PROBE
    db = [(x[0], ca, [(TEP_CUA[x[0].split("_")[0]], *x[i:i + 2]) for i in range(1, len(x), 2)]) for ca, ds in DOT_BIEN.items() for x in ds]
    with ThreadPoolExecutor(4) as ex:
        kq = list(ex.map(lambda v: chay_con(*v), [(t, ()) for t in CA] + [x[1:] for x in db] + [("rbmo_viec", x[1]) for x in TU_KIEM]))
    kq_ca, kq_db, kq_tk = dict(zip(CA, kq)), list(zip(db, kq[len(CA):])), list(zip(TU_KIEM, kq[len(CA) + len(db):]))
    loi = [f"CA {t}: {ct}" for t, (k, ct) in kq_ca.items() if k != "SONG"] + [f"DOT BIEN {x[0]}: {k} {ct}" for x, (k, ct) in kq_db if k != "GIET"]
    loi += [f"TU KIEM {x[0]}: {k}, mong {x[2]} {ct}" for x, (k, ct) in kq_tk if k != x[2]]
    ten = sorted([*CA, *(x[0] for x in db)])
    if (len(CA), len(db), hashlib.sha256("\n".join(ten).encode()).hexdigest()) != (SO_CA, SO_DOT_BIEN, BAM_TEN):
        loi.append(f"{len(CA)} ca, {len(db)} đột biến, hay tập tên khác đặc tả")
    for x in loi:
        print("HONG", x[:3000], file=sys.stderr)
    if argv:
        print("\n".join([f"CA {t}: {'DAT' if k == 'SONG' else 'DO'}" for t, (k, _) in kq_ca.items()] + [f"DOT BIEN {x[0]}: {k}" for x, (k, _) in kq_db]))
    print(f"CA: {sum(k == 'SONG' for k, _ in kq_ca.values())}/{len(CA)} dat\nDOT BIEN: {sum(k == 'GIET' for _, (k, _) in kq_db)}/{len(db)} bi giet dung ly do\n"
          f"TU KIEM PHAN HANG: {'DAT' if all(k == x[2] for x, (k, _) in kq_tk) else 'DO'} ({len(TU_KIEM)} dot bien)\nTONG: {'DO' if loi else 'DAT'}")
    return 1 if loi else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

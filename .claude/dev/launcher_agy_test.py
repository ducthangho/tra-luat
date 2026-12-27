#!/usr/bin/env python3
"""#1807/#1808. Doctor thật, CLI và wrapper giả trong thư mục riêng."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import types
from pathlib import Path
from unittest.mock import Mock, patch

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

TEP = Path(__file__).resolve().with_name("launcher.py")
NGUON = TEP.read_text(encoding="utf-8")
KHOA = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY")
CANARY = "gia-1807-khong-duoc-in"
SUB = "antigravity"
ORDER = "agy-thu-tu"

API, HAN = MOI = ("antigravity-api", "agy-han-muc")
DUOC, CO, MAT = "DUNG_DUOC", "CO_CREDENTIAL", "CO_MAT"
KHONG, CHUA = "KHONG_DO_DUOC", "CHUA_XAC_THUC"
SET = ['--settings', '{"modelProvider":"gemini"}', 'models']
NHOM = "Gemini Models"
O1 = ["--settings", '{"modelProvider":""}']   # cờ tăng cường của router (P0), đứng đầu mọi lệnh đo đường sub
HAI = [[[*O1, "models"], [], False], [[*O1, "-p", "/usage", "--output-format", "json"], [], False]]
ROUTE = TEP.with_name("agy_route.py").read_text(encoding="utf-8") + """\n_goc = _chay
def _chay(lenh, env, timeout, **kw):
    return _goc([sys.executable, *lenh], env, timeout, **kw)\n"""
# Cùng mã giả, hai điểm vào. Nhật ký chỉ có PID, argv, tên biến và kết quả so khớp.
GIA = """import os, sys, json, time, subprocess
e, args = os.environ, sys.argv[1:]
kieu = e.get("KIEU")
khoa = sorted(k for k in e if k.upper() in %r)
if kieu == "cong" and args[-1] == "json": time.sleep(.5)
with open(e["LOG"], "a") as f:
    print(json.dumps([os.getpid(), args, khoa, e.get("GEMINI_API_KEY") == e["MONG"]]), file=f)
if __file__.endswith("tl.py"):
    e["GEMINI_API_KEY"] = "wrapper"
    sys.exit(subprocess.call([sys.executable, *args[3:]]))
buoc = "sub" if args[-1] == "models" and "gemini" not in " ".join(args) else args[-1]
if kieu == buoc or (kieu == "cong" and buoc == "json"):
    for i in range(1000):
        if os.path.exists(e["LOG"]+".thoat"): break
        time.sleep(.02)
if kieu == "cong": time.sleep(.65)
print(%r, file=sys.stderr)
if kieu in ("loi", "loi"+buoc): sys.exit(3)
print(e.get("RA", "{}") if buoc == "json" else " " if kieu == "trang" else "" if kieu == "err" else %r)
""" % ((*KHOA, "TL_MASTER_KEY"), CANARY, CANARY)
# Dòng đầu do chính CLI ghi trước khi chạy, tách khỏi đầu ra dành cho doctor.
CLI = r"""
import json, os, sys, time
kieu, *args = sys.argv[1:]
bien = sorted(k for k in os.environ if k.upper() in %r)
print(json.dumps([args, bien, os.getpid()]), flush=True)
if args == ["--version"]:
    print(os.environ.get("VER_GIA", "1.6.1"))
elif args != ["models"]:
    sys.exit(2)
elif kieu == "timeout":
    time.sleep(60)
elif kieu == "can_khoa" and not bien:
    sys.exit(3)
elif kieu != "rong":
    print("a\nb")
""" % ((*KHOA, "TL_MASTER_KEY"),)


class TinHieuChotCa(AssertionError):
    """Chỉ cặp (tên ca, điểm kiểm) đã khai mới được tính giết."""


class San:
    def __init__(self, ten, nguon, thu_muc):
        self.ten = ten
        self.tep = Path(thu_muc) / "order.json"
        self.env = {"PATH": thu_muc, "TL_AGY_ORDER_FILE": str(self.tep)}
        if os.name == "nt":
            self.env["SystemRoot"] = os.environ["SystemRoot"]
        self.log = []
        self.loi_cli = None
        self.kieu = "can_khoa"
        m = self.m = types.ModuleType("launcher_thu")
        root = self.tep.parent
        self.agt, self.tl, self.gws = (root / x for x in ("agy", "scripts/tl.py", "scripts/tl_gws.py"))
        self.tl.parent.mkdir()
        self.agt.write_text(GIA, encoding="utf-8")
        self.env.update(HOME=thu_muc, USERPROFILE=thu_muc, TEMP=thu_muc, TMP=thu_muc, TMPDIR=thu_muc, LOG=str(root/"log"), MONG=CANARY)
        tep = root / ".claude/dev/launcher.py"
        self.route = tep.with_name("agy_route.py")
        tep.parent.mkdir(parents=True)
        if ten != "rlagy_nap_loi":
            self.route.write_text(ROUTE, encoding="utf-8")
        m.__file__ = str(tep)
        exec(compile(nguon, m.__file__, "exec"), vars(m))
        m._chay_probe_nhu_shell = self.chay
        self.lenh = []
        def mo(cmd, **kw):
            self.lenh.append((cmd, kw))
            if self.env.get("KIEU") == "oserror":
                raise OSError(CANARY)
            return subprocess.Popen([sys.executable, *cmd] if cmd[0] == str(self.agt) else cmd, **kw)
        m.subprocess = types.SimpleNamespace(**dict(vars(subprocess), Popen=mo))

        def tim(c, mt):
            self.tim_voi_khoa = any(k.upper() in KHOA for k in mt)
            return [("agy", str(Path(thu_muc) / "agy"))]
        m._cac_duong_dan = tim
        m._doc_moi_truong = lambda: (self.env, {})
        m._chuan_bi_va_bo_snapshot = lambda: None
        m.tim_workspace = lambda ws: None
        m.quet_bien_moi_truong = lambda: dict(so_bien=0, nhom_trung_gia_tri={})
        m._do_bien_utf8 = lambda mt: dict(PYTHONUTF8="", PYTHONIOENCODING="", canh_bao="")
        m.MODULE_PY = []
        m.CONG_CU = [c for c in m.CONG_CU if c["ten"] == "agy"]
        for k in m.KHA_NANG:
            if k["ten"] not in (SUB, ORDER, *MOI):
                k["do"] = lambda ws, ks: ("DUNG_DUOC", "gia")

    def chot(self, dk, diem):
        if self.loi_cli is not None:
            raise RuntimeError("loi ha tang khi goi CLI") from self.loi_cli
        if not dk:
            raise TinHieuChotCa(self.ten, diem)

    def chay(self, lenh, *, env, **kw):
        # Doctor có thể bắt lỗi probe. Giữ lỗi hạ tầng riêng để không tính giết đột biến.
        try:
            ket_qua = self.chay_cli(lenh, env)
        except Exception as e:
            self.loi_cli = e
            raise
        if ket_qua is None:
            raise subprocess.TimeoutExpired(lenh, 1)
        return ket_qua

    def chay_cli(self, lenh, env):
        cmd = [sys.executable, "-I", "-S", "-c", CLI, self.kieu, *lenh[1:]]
        tep_ra = self.tep.with_name("stdout")
        tre = self.kieu == "timeout" and lenh[1:] == ["models"]
        with tep_ra.open("wb") as out, tempfile.TemporaryFile() as err:
            with subprocess.Popen(cmd, env=env, stdout=out, stderr=err, stdin=subprocess.DEVNULL) as p:
                try:
                    if tre:
                        # Đọc qua handle riêng, không đổi vị trí ghi của con trên Windows.
                        han = time.monotonic() + 15
                        while b"\n" not in tep_ra.read_bytes():
                            if p.poll() is not None or time.monotonic() >= han:
                                raise RuntimeError("CLI gia khong bao san sang")
                            time.sleep(0.02)
                    p.wait(timeout=1 if tre else 15)
                    if tre:
                        raise RuntimeError("CLI gia thoat truoc han")
                except subprocess.TimeoutExpired:
                    if not tre:
                        raise RuntimeError("CLI gia qua han")
                finally:
                    # CLI -I -S không tạo cháu. Thu hồi theo handle ngay cả khi lỗi khởi động.
                    if p.poll() is None:
                        p.kill()
                    p.wait()
            if err.tell() or p.returncode is None or (not tre and p.returncode not in (0, 3)):
                raise RuntimeError("CLI gia hong")
        dong, _, ra = tep_ra.read_bytes().partition(b"\n")
        args, bien, pid = json.loads(dong)
        if pid != p.pid or args != lenh[1:]:
            raise RuntimeError("sai tien trinh hoac lenh CLI")
        self.log.append((tuple(args), tuple(bien), pid))
        if tre:
            return None
        return subprocess.CompletedProcess(lenh, p.returncode, ra.decode(), "")

    def xuat(self, song, doi=False, js=True):
        self.log.clear()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.m.lenh_doctor(types.SimpleNamespace(json=js, kiem_song=song, doi_kha_dung=doi))
        self.chot(CANARY not in out.getvalue() + err.getvalue(), "ro")
        return rc, out.getvalue()
    def doctor(self, song=False):
        rc, ra = self.xuat(song)
        d = json.loads(ra)
        self.chot(rc == 0, "ma")
        ds = d["kha_nang"]
        ten = [x["ten"] for x in ds]
        self.chot(ten.count(SUB) == ten.count(ORDER) == 1 and
                  all(ten.count(t) == 1 for t in MOI) and ten[-2:] == list(MOI), "so_muc")
        return d["cong_cu"][0], {x["ten"]: x for x in ds}


def rlagy_go(b):
    for ds in [*((k,) for k in KHOA), KHOA]:
        for doi in (str.upper, str.lower, str.title):
            for gia_tri in ("", CANARY):
                mt = dict(b.env, **dict.fromkeys(map(doi, ds), gia_tri))
                cu = mt.copy()
                b.log.clear()
                tt, mo = b.m._do_antigravity(mt)
                b.chot(not b.tim_voi_khoa and tt == "CO_MAT" and mt == cu and "1.6.1" in mo and CANARY not in mo and
                       [(a, v) for a, v, _ in b.log] == [(("models",), ()), (("--version",), ())], "go")


def rlagy_sub(b):
    b.log.clear()
    b.env.update(dict.fromkeys(KHOA, CANARY))
    b.kieu = "duoc"
    tt, mo = b.m._do_antigravity(b.env)
    b.chot(tt == "DUNG_DUOC" and "2 model" in mo and "sub (dang nhap Google)" in mo
           and len(b.log) == 1 and not b.log[0][1], "nhan")
    for b.kieu in ("rong", "timeout"):
        b.chot(b.m._do_antigravity(b.env)[0] == "KHONG_DO_DUOC", "khong_do")
    b.m._cac_duong_dan = lambda c, mt: []
    b.chot(b.m._do_antigravity(b.env)[0] == "THIEU", "thieu")


def rlagy_thu_tu(b):
    b.m._MOI_TRUONG_DA_DOC = b.env
    do = next(k["do"] for k in b.m.KHA_NANG if k["ten"] == ORDER)
    route = b.m._nap_agy_route()

    def mong_tu_router():
        try:
            thu_tu, nguon = route.thu_tu_hieu_luc(None, dict(b.env))
            return f"{','.join(thu_tu)} ({nguon})"
        except route.LoiCauHinh:
            return None

    def kiem():
        mong = mong_tu_router()
        for song in (False, True):
            tt, mo = do(None, song)
            b.chot(not b.log, "goi")
            if mong is None:
                b.chot(tt == "KHONG_DO_DUOC" and mo and CANARY not in mo, "loi")
            else:
                b.chot((tt, mo) == ("DUNG_DUOC", mong), "nguon")

    kiem()
    b.env["TL_AGY_ORDER"] = "api,sub"
    kiem()
    b.tep.write_text('{"thu_tu":"sub"}', encoding="utf-8")
    kiem()   # biến cũ còn `api` phải lộ ra dù tệp ghi `sub` (A4)
    b.chot(mong_tu_router() is None, "loi")
    del b.env["TL_AGY_ORDER"]
    kiem()
    for du_lieu in ("{", json.dumps({"thu_tu": CANARY})):
        b.tep.write_text(du_lieu, encoding="utf-8")
        kiem()


def rlagy_doctor(b):
    route = b.m._nap_agy_route()
    tt_mong, nguon_mong = route.thu_tu_hieu_luc(None, b.env)
    chi_tiet_mong = f"{','.join(tt_mong)} ({nguon_mong})"
    for ds in [(), *((k,) for k in KHOA), KHOA]:
        for k in KHOA:
            b.env.pop(k, None)
        b.env.update(dict.fromkeys(ds, CANARY))
        for song in (False, True):
            cu = b.env.copy()
            cc, kn = b.doctor(song)
            b.chot(cc["xac_thuc_ok"] is False and kn[SUB]["trang_thai"] == "CO_MAT", "tach")
            b.chot(kn[ORDER]["chi_tiet"] == chi_tiet_mong, "thu_tu")
            models = [v for a, v, _ in b.log if a == ("models",)]
            b.chot(b.env == cu and models == [()], "dem")
            b.chot(b.log[-1][:2] == (("--version",), ()) and "1.6.1" in kn[SUB]["chi_tiet"], "lenh")
            b.log.clear()
            b.m._do_antigravity(b.env)
            b.chot([v for a, v, _ in b.log if a == ("models",)] == [], "dem")
            b.log.clear()
            b.m._do_antigravity(dict(b.env, _KHAC_BAM="1"))
            b.chot([v for a, v, _ in b.log if a == ("models",)] == [()], "dem")


def rlagy_cam_tra(b):
    class Dem(dict):
        da_tra = False

        def get(self, *args):
            self.da_tra = True
            return super().get(*args)

        __getitem__ = __contains__ = pop = get

    dem = b.m._XAC_THUC_DA_DO = Dem()
    b.m._XAC_THUC_ENV_BAM.clear()
    b.env["google_api_key"] = ""
    b.m._do_antigravity(b.env)
    b.chot(not dem.da_tra, "tra")
    b.m._XAC_THUC_ENV_BAM[(str(b.agt), ("models",))] = "bam-khac"
    b.m._do_antigravity(b.env)
    b.chot(not dem.da_tra, "tra")
    sub = b.m._env_agy_sub(b.env)
    b.m._XAC_THUC_ENV_BAM[(str(b.agt), ("models",))] = b.m._bam_env_agy(sub)
    dict.__setitem__(dem, (str(b.agt), ("models",)), (True, "", False, "m1\nm2\n"))
    b.log.clear()
    tt, mo = b.m._do_antigravity(b.env)
    b.chot(dem.da_tra and tt == "DUNG_DUOC" and "2 model" in mo and not b.log, "tra")


def rlagy_nap_loi(b):
    b.env.update(dict.fromkeys(KHOA, CANARY))
    try:
        _, kn = b.doctor()
    except Exception:
        b.chot(False, "nap")
    b.chot(kn[ORDER]["trang_thai"] == "KHONG_DO_DUOC" and "agy_route" in kn[ORDER]["chi_tiet"], "nap")
    b.chot(kn[SUB]["trang_thai"] == "CO_MAT", "du_phong")
    b.env = {k: v for k, v in b.env.items() if k not in KHOA}
    # doctor() giữ bảng bằng chứng cùng lượt với băm env đã lọc; dọn trước khi gọi lại đơn vị độc lập.
    b.m._XAC_THUC_DA_DO.clear()
    b.m._XAC_THUC_ENV_BAM.clear()
    rlagy_go(b)
    rlagy_sub(b)


def rlagy_dung_env_loi(b):
    b.env.update(dict.fromkeys((*KHOA, "gemini_api_key", "TL_MASTER_KEY", "tl_master_key"), CANARY))
    for than, diem in [
        ("return None", "kieu"),
        ("return []", "kieu"),
        (f"raise RuntimeError({CANARY!r})", "bat_loi"),
    ]:
        b.route.write_text(ROUTE + f"\ndef dung_env(*a): {than}", encoding="utf-8")
        try:
            cc, kn = b.doctor()
        except Exception:
            b.chot(False, diem)
        b.chot(cc["xac_thuc_ok"] is False and kn[SUB]["trang_thai"] == MAT, diem)
        b.chot(kn[ORDER]["trang_thai"] == DUOC, diem)
        b.chot(all(bien == () for _, bien, _ in b.log), diem)


def rlagy_khop_bo_loc(b):
    """F6 review ma-4: luật dự phòng của launcher phải cho đúng tập env như `agy_route.dung_env`."""
    cam = (*KHOA, "GOOGLE_GENAI_API_KEY", "GOOGLE_GENERATIVE_AI_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI",
           "GOOGLE_APPLICATION_CREDENTIALS", "GEMINI_ACCESS_TOKEN", "TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID",
           "AGY_LLM_GATEWAY_URL", "AGY_LLM_GATEWAY_API_KEY", "AGY_ADC_AUTH", "CLOUD_CODE_URL")
    giu = {"PATH": "p", "GOOGLE_CLOUD_PROJECT": "du-an", "ANTHROPIC_API_KEY": "khac", "TL_AGY_BIN": "x"}
    for doi in (str.upper, str.lower):
        mt = {**giu, **dict.fromkeys(map(doi, cam), CANARY)}
        b.chot(b.m._nap_agy_route().dung_env(mt, "sub") == giu, "router")
        with patch.object(b.m, "_nap_agy_route", return_value=None):
            b.chot(b.m._env_agy_sub(mt) == giu, "khop")
    la = {"PATH": "p", "BIEN_LA": "\udce9"}   # F13: POSIX đọc byte không phải UTF-8 thành surrogate; băm env không được ném
    for ham, nhan in ((b.m._bam_env_agy, "bam_launcher"), (b.m._nap_agy_route()._bam_env, "bam_router")):
        try: bam = ham(la)
        except UnicodeEncodeError: bam = None
        b.chot(bam is not None and bam != ham({**la, "BIEN_LA": "x"}), nhan)


def do(b, api, song, tt, goi=(), chu="", han=15):
    b.lenh, cu, log, ra = [], b.env.copy(), Path(b.env["LOG"]), io.StringIO()
    log.write_bytes(b"")
    with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(ra):
        nhan, mo = b.m._do_agy_bo_sung(b.env, song, b.m.time.monotonic()+han, api)
    b.chot(CANARY not in mo + ra.getvalue(), "ro")
    ds = [json.loads(x) for x in log.read_text().splitlines()]
    b.chot(api or not song or goi or not b.lenh, "cli")  # timeout sai phải dừng trước khi gọi, bất kể nhãn
    b.chot(nhan == tt and chu in mo and cu == b.env, "nhan")
    b.chot([x[1:] for x in ds] == list(goi) and len(b.lenh) == int(bool(goi) or cu.get("KIEU") == "oserror"), "cli")
    if b.lenh:
        cmd, kw = b.lenh[0]
        b.chot(kw.get("stdin") == subprocess.DEVNULL and not kw.get("shell"), "cli")
        if api:
            b.chot(cmd == ([sys.executable, str(b.tl), *goi_api(b, True)[0][0]] if cu["MONG"] == "wrapper" else [str(b.agt), *SET]), "cli")

def _copy_helper(b, rel):
    dich = b.tl.parent.parent / rel
    dich.parent.mkdir(parents=True, exist_ok=True)
    dich.write_text((TEP.resolve().parents[2] / rel).read_text(encoding="utf-8"), encoding="utf-8")
    return dich


def rlagy_api(b):
    b.gws.write_text('AGENT_CREDS_FILEID = "valid_id_12345"\n', encoding="utf-8")
    b2_path = b.tl.parent.parent / "scripts/tl_core/agent_creds_id.py"
    for co_tl in (False, True):
        if co_tl:
            b.tl.write_text(GIA, encoding="utf-8")
        elif b.tl.exists():
            b.tl.unlink()
        for co_enc in (False, True):
            enc = b.tl.parent.parent / "tl_agent_creds.enc"
            if co_enc:
                enc.touch()
            elif enc.exists():
                enc.unlink()
            for master in ("", " ", CANARY):
                b.env.update(GEMINI_API_KEY="x", GOOGLE_API_KEY="y", tl_gemini_api_key=CANARY,
                             TL_GEMINI_API_KEY=CANARY, TL_MASTER_KEY=master)
                b.env.pop("TL_AGENT_CREDS_FILEID", None)
                tt = CHUA if (not co_tl or not master.strip()) else KHONG
                chu = "" if tt == CHUA else "khong nap duoc helper ID"
                for ks in (False, True):
                    with patch("runpy.run_path", wraps=__import__("runpy").run_path) as nap:
                        do(b, True, ks, tt, (), chu)
                        b.chot(not nap.called, "phu")
    b.tl.write_text(GIA, encoding="utf-8")
    b.env["TL_MASTER_KEY"] = CANARY
    _copy_helper(b, "scripts/tl_core/agent_creds_id.py")
    for gws_nd, ov, tt_mong in [
        ('AGENT_CREDS_FILEID = "valid_id_12345"\n', None, CO),
        ('raise RuntimeError("boom")\nAGENT_CREDS_FILEID = "valid_id_12345"\n', None, CO),
        ('AGENT_CREDS_FILEID = "bad"\n', None, KHONG),
        ('AGENT_CREDS_FILEID = "bad"\n', "override_ok_12", CO),
        ('AGENT_CREDS_FILEID = (\n', "override_ok_12", CO),
        ('AGENT_CREDS_FILEID = "valid_id_12345"\n', "", KHONG),
        ('AGENT_CREDS_FILEID = "valid_id_12345"\n', "abc&confirm=0", KHONG),
        ('AGENT_CREDS_FILEID = "valid_id_12345"\n', "../x123456789", KHONG),
        ('AGENT_CREDS_FILEID = "valid_id_12345"\n', f"{CANARY}!bad", KHONG),
    ]:
        b.gws.write_text(gws_nd, encoding="utf-8")
        if ov is None:
            b.env.pop("TL_AGENT_CREDS_FILEID", None)
        else:
            b.env["TL_AGENT_CREDS_FILEID"] = ov
        chu = "chua tai, chua xac thuc" if tt_mong == CO else ""
        with patch("runpy.run_path", wraps=__import__("runpy").run_path) as nap:
            do(b, True, True, tt_mong, (), chu)
            b.chot(not nap.called, "phu")
    b2_loi = types.SimpleNamespace(
        LoiCauHinhId=type("_LoiGia", (ValueError,), {}),
        doc_mac_dinh=lambda p: "x",
        chon_fileid=lambda m, d: (_ for _ in ()).throw(RuntimeError(CANARY)),
    )
    with patch.object(b.m, "_nap_helper_tep", return_value=b2_loi):
        do(b, True, True, KHONG, (), "loi cau hinh ID (RuntimeError)")
    b2_path.unlink()


def rlagy_b8_san_phien_ban(b):
    _copy_helper(b, "ops/cloud_agent_creds.py")
    for ver, mong in [("1.1.17", "duoi_san"), ("1.6.1", "dat"), ("1.5.16-beta", "khong_doc_duoc")]:
        b.env["VER_GIA"] = ver
        cc, kn = b.doctor(False)
        b.chot(kn[SUB]["trang_thai"] == MAT and kn[SUB]["san_phien_ban"] == mong, "san")
    b.kieu = "duoc"
    for ver, mong in [("1.6.1", "dat"), ("1.1.17", "duoi_san")]:
        b.env["VER_GIA"] = ver
        _, kn = b.doctor(False)
        b.chot(kn[SUB]["trang_thai"] == DUOC and kn[SUB]["san_phien_ban"] == mong, "san_cc")
    b.kieu = "can_khoa"
    b.env["VER_GIA"] = "1.1.17"
    (b.tl.parent.parent / "ops/cloud_agent_creds.py").unlink()
    _, kn = b.doctor(False)
    b.chot(kn[SUB]["trang_thai"] == MAT and kn[SUB]["san_phien_ban"] == "khong_doc_duoc", "san")
    b.kieu = "duoc"
    cu_cc = b.m.CONG_CU
    b.m.CONG_CU = []
    b.m._XAC_THUC_DA_DO.clear()
    b.m._XAC_THUC_ENV_BAM.clear()
    _, ra = b.xuat(False, False, True)
    b.m.CONG_CU = cu_cc
    kn = {x["ten"]: x for x in json.loads(ra)["kha_nang"]}
    b.chot(kn[SUB]["trang_thai"] == DUOC and kn[SUB]["san_phien_ban"] == "chua_do", "san")


def rlagy_b6_3a_nguon(b):
    goc = Path(b.env["HOME"])
    nha_a, nha_b = goc / "nha_a", goc / "nha_b"
    for d in (nha_a, nha_b):
        d.mkdir(exist_ok=True)
    log = Path(b.env["LOG"])
    def xoa_nha():
        for d in (nha_a, nha_b):
            for x in (d / ".gemini/.env", d / ".gemini/settings.json", d / ".gemini/antigravity-cli/settings.json"):
                if x.exists():
                    x.unlink()
    def dat_env_nha(**kv):
        for k in ("HOME", "USERPROFILE", "HOMEDRIVE", "HOMEPATH"):
            b.env.pop(k, None)
        b.env.update(kv)
        b.env["RA"] = usage(.5)
    def kiem_chan_3_duong(diem):
        for song in (False, True):
            log.write_bytes(b"")
            cc, kn = b.doctor(song)
            b.chot(cc.get("trang_thai") == KHONG and kn[SUB]["trang_thai"] == KHONG, diem)
            b.chot(not [a for a, _, _ in b.log if a in (("models",), ("--version",))], diem)
            if song:
                b.chot(kn[HAN]["trang_thai"] == KHONG and log.read_text() == "", diem)
            else:
                b.chot(kn[HAN]["trang_thai"] == MAT and log.read_text() == "", diem)
    # 1. USERPROFILE-only bẩn
    xoa_nha()
    (nha_b / ".gemini").mkdir(exist_ok=True)
    (nha_b / ".gemini/.env").write_text(f"GEMINI_API_KEY={CANARY}\n", encoding="utf-8")
    dat_env_nha(USERPROFILE=str(nha_b))
    kiem_chan_3_duong("userprofile")
    # 2. HOME=<A> != USERPROFILE=<B>, bẩn ở <B>
    dat_env_nha(HOME=str(nha_a), USERPROFILE=str(nha_b))
    kiem_chan_3_duong("hop_b")
    # 3. HOME=<A> != USERPROFILE=<B>, đối xứng bẩn ở <A>
    xoa_nha()
    (nha_a / ".gemini").mkdir(exist_ok=True)
    (nha_a / ".gemini/.env").write_text(f"GOOGLE_API_KEY={CANARY}\n", encoding="utf-8")
    dat_env_nha(HOME=str(nha_a), USERPROFILE=str(nha_b))
    kiem_chan_3_duong("hop_a")
    # 4. settings.json ép provider ngoài nhánh sub
    xoa_nha()
    (nha_b / ".gemini/antigravity-cli").mkdir(parents=True, exist_ok=True)
    (nha_b / ".gemini/antigravity-cli/settings.json").write_text('{"modelProvider":"gemini"}', encoding="utf-8")
    dat_env_nha(HOME=str(nha_a), USERPROFILE=str(nha_b))
    kiem_chan_3_duong("settings")
    # 5. Tập nhà rỗng: doctor thường giữ trạng thái + nguon_home="vang" + footer; --kiem-song chặn agy-han-muc
    xoa_nha()
    dat_env_nha()
    rc, ra = b.xuat(False, False, True)
    d = json.loads(ra)
    cc, kn = d["cong_cu"][0], {x["ten"]: x for x in d["kha_nang"]}
    b.chot(rc == 0 and cc.get("nguon_home") == "vang" and kn[SUB]["trang_thai"] == MAT
           and kn[SUB].get("nguon_home") == "vang" and d.get("gioi_han_da_khai") == [b.m._GIOI_HAN_HOME_VANG], "vang")
    _, ra_txt = b.xuat(False, False, False)
    b.chot("GIOI HAN DA KHAI: " + b.m._GIOI_HAN_HOME_VANG in ra_txt, "vang")
    log.write_bytes(b"")
    _, kn_song = b.doctor(True)
    b.chot(kn_song[HAN]["trang_thai"] == KHONG and log.read_text() == "", "vang_song")


def rlagy_b6_loi_nguon(b):
    """Ba nhánh lỗi fail-closed của _kiem_nguon_agy_doctor (P2-2)."""
    for them, diem in [
        ("del kiem_nguon_sub", "b6_thieu_ham"),
        ("def kiem_nguon_sub(*a): return None", "b6_non_dict"),
        (f"def kiem_nguon_sub(*a): raise RuntimeError({CANARY!r})", "b6_ngoai_le"),
    ]:
        b.route.write_text(ROUTE + "\n" + them, encoding="utf-8")
        cc, kn = b.doctor(False)
        b.chot(cc.get("trang_thai") == KHONG and kn[SUB]["trang_thai"] == KHONG
               and not [a for a, _, _ in b.log if a in (("models",), ("--version",))], diem)


def rlagy_khoa_gia(b):
    b.env.update(dict.fromkeys(KHOA, CANARY), TL_MASTER_KEY=CANARY, tl_master_key=CANARY, RA=usage(.5))
    b.kieu = "duoc"
    for co_tl in (False, True):
        if co_tl:
            b.tl.write_text(GIA, encoding="utf-8")
        elif b.tl.exists():
            b.tl.unlink()
        for song in (False, True):
            log = Path(b.env["LOG"])
            log.write_bytes(b"")
            cc, kn = b.doctor(song)
            b.chot(cc["xac_thuc_ok"] is True and kn[SUB]["trang_thai"] == DUOC, "nhan")
            b.chot(kn[API]["trang_thai"] == (KHONG if co_tl else CHUA), "nhan")
            goi_cli = [a for a, _, _ in b.log]
            b.chot(goi_cli == [("--version",), ("models",)], "lenh")
            b.chot(all(bien == () for _, bien, _ in b.log), "go")
            if song:
                ds = [json.loads(x) for x in log.read_text().splitlines()]
                b.chot([x[1:] for x in ds] == HAI, "cli")
            else:
                b.chot(log.read_text() == "", "cli")
        b.kieu = "can_khoa"
        b.log.clear()
        cc, kn = b.doctor(False)
        b.chot(cc["xac_thuc_ok"] is False and kn[SUB]["trang_thai"] == MAT, "nhan")
        b.chot([a for a, _, _ in b.log] == [("--version",), ("models",), ("--version",)], "lenh")
        b.chot(all(bien == () for _, bien, _ in b.log), "go")
        b.kieu = "duoc"

def usage(x):
    return json.dumps({"command":{"data":{"groups":[{}, {"name":NHOM, "buckets":[{"remaining_fraction":v} for v in (x,.8)]}]}}})

def rlagy_han(b):
    b.env.update(dict.fromkeys((*KHOA, "google_api_key"), CANARY), TL_AGY_SUB_SAN=".2", RA=usage(.5))
    b.m.time = types.SimpleNamespace(monotonic=lambda: 0)
    for tran in ("inf", "nan", "-1", "0", "x", " ", "", "30"):
        b.env["TL_AGY_USAGE_TIMEOUT"] = tran
        do(b, False, False, MAT, chu="--kiem-song")
        hop_le = tran in ("", "30")
        do(b, False, True, DUOC if hop_le else KHONG, HAI if hop_le else ())
    del b.env["TL_AGY_USAGE_TIMEOUT"]
    for x, tt in [(0, MAT), (.2, MAT), (.2000001, DUOC), (True, KHONG), (float("nan"), KHONG)]:
        b.env["RA"] = usage(x)
        chu = ("het han muc · " if tt == MAT else "") + (f"{NHOM} con {x:g}" if tt != KHONG else "")
        do(b, False, True, tt, HAI, chu)
    for ra, kieu in [("{",""), (usage(.6).replace(NHOM,"x"),""), (usage(.6),"loisub"), (usage(.6),"loijson")]:
        b.env.update(RA=ra, KIEU=kieu)
        do(b, False, True, KHONG, HAI[:1] * 2 if kieu == "loisub" else HAI)   # `models` hỏng ⇒ router hỏi lại một lần (#1932)
    b.env.update(TL_AGY_SUB_SAN="x", KIEU="")
    do(b, False, True, KHONG, HAI[:1])

def rlagy_kq(b):
    loi_do = [*(dict(han_muc=x) for x in ("-0.1","1.1","inf","nan","KHONG_DO_DUOC",.5)),
                dict(dung=1), dict(nhom=CANARY), {}, None]
    for loi, tt in [*((x, KHONG) for x in loi_do), (dict(dung=True), DUOC), (dict(dung=False), MAT)]:
        kq = dict(dict(dung=True, nhom=NHOM, han_muc=".2", ly_do=CANARY), **loi) if loi else {}
        than = f"return {kq!r}" if loi is not None else f"raise ValueError({CANARY!r})"
        b.route.write_text(ROUTE + f"\ndef kiem_sub(*a): {than}", encoding="utf-8")
        b.chot(b.doctor(True)[1][HAN]["trang_thai"] == tt, "kq")
        b.xuat(True, False, False)

def rlagy_giao_dien(b):
    b.env.update(TL_GEMINI_API_KEY=CANARY, RA=usage(.5))
    for ten in ("kiem_sub", "dung_env", "thu_tu_hieu_luc", "LoiCauHinh", ""):
        chung = ten != "kiem_sub"
        for loi in ([f"del {ten}", f"{ten}=None"] if ten else [""]) + (["LoiCauHinh=object"] if ten == "LoiCauHinh" else []):
            if ten:
                b.route.write_text(ROUTE+"\n"+loi, encoding="utf-8")
            else:
                b.route.unlink()
            for ks in (False, True):
                k = b.doctor(ks)[1]
                b.chot(k[ORDER]["trang_thai"] == (KHONG if chung else DUOC) and k[SUB]["trang_thai"] == MAT, "cu")
                b.chot(k[API]["trang_thai"] == (CHUA if ten == "kiem_sub" else KHONG) and k[HAN]["trang_thai"] == KHONG, "giao")
                with patch.object(b.m, "_cac_duong_dan", return_value=[]):
                    k = b.doctor(ks)[1]
                    b.chot(all(k[t]["trang_thai"]=="THIEU" for t in MOI), "vang")

def rlagy_ket(b):
    m, ds, b.kieu, ma = b.m, b.m.KHA_NANG, "duoc", set()
    cu = ds[0]["do"], ds[1]["do"], ds[-1]["do"]
    for canh, het, thieu in [(False,False,False),(True,False,False),(False,True,False),(False,False,True)]:
        m._tran_doctor = lambda: 0 if het else 20
        ds[0]["do"], ds[1]["do"], ds[-1]["do"] = cu
        if canh:
            ds[1]["do"] = lambda *a: (CHUA,"gia")
            ds[0]["do"] = ds[-1]["do"] = lambda *a: ("SAP_HET_HAN","gia")
        if thieu:
            m.CONG_CU[0]["bat_buoc"] = True
            m._cac_duong_dan = lambda *a: []
        for ks in (False, True):
            for doi in (False, True):
                for js in (True, False):
                    def lay(cac):
                        m.KHA_NANG = cac
                        rc, ra = b.xuat(ks, doi, js)
                        ma.add(rc)
                        if js:
                            d = json.loads(ra)
                            d["kha_nang"] = [k for k in d["kha_nang"] if k["ten"] not in MOI]
                            return rc, d
                        truoc, moc, sau = ra.partition("KET LUAN  :")
                        b.chot(moc and all(truoc.count(t)==int(cac is ds) for t in MOI), "bang")
                        b.chot(not canh or ("CANH BAO SOM   codex" in sau and "CHUA DUNG DUOC claude" in sau), "cu")
                        return rc, sau
                    b.chot(lay(ds[:-2]) == lay(ds), "ket")
    b.chot(ma == {0, 12, 13}, "ma")

def rlagy_treo(b):
    b.tl.write_text(GIA)
    route = b.m._nap_agy_route()
    b.m._nap_agy_route = lambda: route
    def con_song(pid):
        if os.name != "nt":
            return b.m._con_song(pid)
        import _winapi
        try:
            h = _winapi.OpenProcess(0x100000, False, pid)  # SYNCHRONIZE
        except OSError as e:
            if e.winerror == 87:  # ERROR_INVALID_PARAMETER, PID đã mất
                return False
            raise
        try:
            return _winapi.WaitForSingleObject(h, 0) != 0
        finally:
            _winapi.CloseHandle(h)
    for kieu in ("sub", "json", "cong"):
        b.env.update(RA=usage(.5), KIEU=kieu)
        goi = HAI[:1] if kieu == "sub" else HAI
        log, thoat = Path(b.env["LOG"]), Path(b.env["LOG"]+".thoat")
        goc, doi, cho = b.m.subprocess.Popen, [], None
        def cho_san_sang(timeout):
            if doi:
                return cho(timeout=timeout)
            doi.append(timeout)
            while log.read_bytes().count(b"\n") < len(goi):
                if time.monotonic() >= bat_dau + 10 or b.p.poll() is not None:
                    b.loi_cli = RuntimeError("khong san sang")
                    break
                time.sleep(.01)
            if kieu == "cong":
                thoat.touch()
            return cho(timeout=min(timeout,2) - (.65 if kieu == "cong" else 0))  # trừ models sau khi /usage sẵn sàng
        def mo(*a, **kw):
            nonlocal cho
            p = b.p = goc(*a, **kw)
            cho, p.wait = p.wait, cho_san_sang
            return p
        def da_don(giay):
            fin = time.monotonic()+giay
            while any(con_song(json.loads(x)[0]) for x in log.read_text().splitlines()):
                if time.monotonic() >= fin:
                    return False
                time.sleep(.02)
            return True
        try:
            thoat.unlink(missing_ok=True)
            with patch.object(b.m.subprocess, "Popen", mo), patch.object(b.m, "time", types.SimpleNamespace(
                    sleep=time.sleep, monotonic=lambda: bat_dau+(14 if b.lenh else 0))):
                bat_dau = time.monotonic()
                do(b, False, True, KHONG, goi)
            b.chot(doi and 0 < doi[0] <= 1.01 and route.MODELS_TIMEOUT == 120, "han")
            con_da_don, goc_da_thoat = da_don(1), True
            try:
                cho(timeout=8)   # #1933 F16: máy bận thì gốc có thể thoát sau con; chờ có hạn thay cho hỏi một lần
            except subprocess.TimeoutExpired:
                goc_da_thoat = False
            if not (con_da_don and goc_da_thoat):
                print(f"rlagy_treo/{kieu}: con da don={con_da_don} goc da thoat={goc_da_thoat} PID goc={b.p.pid} "
                      f"PID con={[json.loads(x)[0] for x in log.read_text().splitlines()]}", file=sys.stderr)
            b.chot(con_da_don and goc_da_thoat, "don")
        finally:
            thoat.touch()
            if cho:
                cho(timeout=4)
            if not da_don(3):
                raise RuntimeError("CLI gia con song")

def rlagy_khong_job(b):
    """#1813: không gán được Job Object thì quá hạn vẫn phải dừng đúng cây của mình."""
    m, api = b.m, Mock(**{"OpenProcess.return_value": 42})
    he = Mock(wraps=os)
    he.name = "nt"
    loi, hep, la = PermissionError(13, "gia #1888"), OSError(22, "gia #1888"), RuntimeError("gia #1888")
    so, sau = os.getpid() + 1, []   # #1891: PID gia khac PID cua chinh bo test; chot moi doi het vong lap de dot bien cu van chet o chot cu
    for khoa, cay, con, me, nem in (("win:7", [(so, "win:7")], 1, 0, None), ("win:7", [(so, "win:7")], None, 1, None), (None, [], None, 1, None),
                                    *(("win:7", [(so, "win:7")], None, 1, x) for x in (loi, hep, la))):
        giet, p = [], Mock(pid=so, **{"poll.return_value": con, "wait.side_effect": [m.subprocess.TimeoutExpired("agy", 1), 0], "kill.side_effect": nem})
        with patch.object(m.subprocess, "Popen", return_value=p), patch.object(m, "os", he), \
                patch.object(m, "_job_windows", return_value=None), patch.object(m, "_api_job", return_value=api), \
                patch.object(m, "_khoa_danh_tinh", lambda pid, handle=None: khoa if pid == so else "win:sai"), \
                patch.object(m, "_giet_khong_job", lambda pid, k, anh: giet.append((pid, k))):
            try:
                kq = m._chay_agy_doctor(["agy"], {}, time.monotonic() + 5)
            except (OSError, RuntimeError) as e:
                if e is not nem:
                    raise
                kq = e
        b.chot(kq is not loi, "nem")
        b.chot(kq is not hep, "hep")
        b.chot(nem is not la or kq is la, "rong")
        b.chot(nem is None or nem is la or kq == (None, "") and p.wait.call_count == 2, "kq")
        b.chot(giet == cay and p.kill.call_count == me, "me" if con is None else "khoa")
        sau.append((kq, p.wait.call_count))
    for i, (kq, cho) in enumerate(sau[:3], 1):
        b.chot(kq == (None, ""), f"tra{i}")
        if i > 1:
            b.chot(cho == 2, f"cho{i}")


CAC_CA = (rlagy_giao_dien, rlagy_ket, rlagy_treo, rlagy_khong_job, rlagy_api, rlagy_b8_san_phien_ban, rlagy_b6_3a_nguon, rlagy_b6_loi_nguon, rlagy_khoa_gia, rlagy_han, rlagy_kq, rlagy_go, rlagy_sub, rlagy_thu_tu, rlagy_doctor, rlagy_cam_tra, rlagy_nap_loi, rlagy_dung_env_loi, rlagy_khop_bo_loc)
DOT_BIEN = [
    ('_giet_windows(p.pid, _khoa_danh_tinh(p.pid), job=job)', '_giet_windows(p.pid, job=job)', rlagy_khong_job, "khoa"),
    ('with contextlib.suppress(OSError):   # #1888', 'if True:   # #1888', rlagy_khong_job, "nem"),
    ('with contextlib.suppress(OSError):   # #1888', 'with contextlib.suppress(Exception):   # #1888', rlagy_khong_job, "rong"),
    ('with contextlib.suppress(OSError):   # #1888', 'with contextlib.suppress(PermissionError):   # #1888', rlagy_khong_job, "hep"),
    ('                p.wait(timeout=3)\n            return None, ""\n        finally:', '                pass\n            return None, ""\n        finally:', rlagy_khong_job, "kq"),
    ('_khoa_danh_tinh(p.pid), job=job)', '_khoa_danh_tinh(os.getpid()), job=job)', rlagy_khong_job, "khoa"),
    ('return None, ""\n        finally:', 'return (None if p.poll() is None else 0), ""\n        finally:', rlagy_khong_job, "tra1"),
    ('                        p.kill()\n', '                        p.kill()\n                        p.wait(timeout=3)\n                        return 0, ""\n', rlagy_khong_job, "tra2"),
    ('                        p.kill()\n', '                        p.kill()\n                        return None, ""\n', rlagy_khong_job, "cho2"),
    ('                        p.kill()\n', '                        p.kill()\n                        if _khoa_danh_tinh(p.pid) is None:\n                            p.wait(timeout=3)\n                            return 0, ""\n', rlagy_khong_job, "tra3"),
    ('                        p.kill()\n', '                        p.kill()\n                        if _khoa_danh_tinh(p.pid) is None:\n                            return None, ""\n', rlagy_khong_job, "cho3"),
    ('if p.poll() is None:   # #1813', 'if False:   # #1813', rlagy_khong_job, "me"),
    ('sub = route.dung_env(mt, "sub")', 'sub = mt', rlagy_go, "go"),
    ('f"sub (dang nhap Google) · {mo_ta}"', 'f"api · {mo_ta}"', rlagy_sub, "nhan"),
    ('route.thu_tu_hieu_luc(None, _env_da_chuan(mt))', 'route.thu_tu_hieu_luc(None, dict(mt, TL_AGY_ORDER_FILE=mt["PATH"]+"/vang"))', rlagy_thu_tu, "nguon"),
    ('"KHONG_DO_DUOC", "cau hinh thu tu agy', '"DUNG_DUOC", "cau hinh thu tu agy', rlagy_thu_tu, "loi"),
    ('route = _nap_agy_route()\n    if route is None:\n        return ("KHONG_DO_DUOC", "khong nap duoc agy_route")',
     '_do_antigravity(mt)\n    route = _nap_agy_route()\n    if route is None:\n        return ("KHONG_DO_DUOC", "khong nap duoc agy_route")', rlagy_thu_tu, "goi"),
    ('if _XAC_THUC_ENV_BAM.get((duong_agy, ("models",))) == bam_env:', 'if True:', rlagy_doctor, "dem"),
    ('moi_truong = _env_agy_sub(moi_truong_goc) if c["ten"] == "agy" else moi_truong_goc',
     'moi_truong = moi_truong_goc', rlagy_doctor, "tach"),
    ('if _XAC_THUC_ENV_BAM.get((duong_agy, ("models",))) == bam_env:', 'if False:', rlagy_doctor, "dem"),
    ('return None\n\n\ndef _do_agy_thu_tu', 'raise\n\n\ndef _do_agy_thu_tu', rlagy_nap_loi, "nap"),
    ('    ku = ten.upper()\n', '    ku = ten\n', rlagy_nap_loi, "go"),
    ('or k.upper() in ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID"))}', 'or k.upper() in ("TL_MASTER_KEY",))}', rlagy_khop_bo_loc, "khop"),
    ('"CLOUD_CODE_URL", "GOOGLE_GENAI_USE_VERTEXAI")', '"CLOUD_CODE_URL")', rlagy_khop_bo_loc, "khop"),
    (' or ku.startswith("AGY_LLM_GATEWAY")', '', rlagy_khop_bo_loc, "khop"),
    ('return ku in ("AGY_ADC_AUTH", "CLOUD_CODE_URL", ', 'return ku in (', rlagy_khop_bo_loc, "khop"),
    ('"ten": "agy-thu-tu"', '"ten": "antigravity"', rlagy_doctor, "so_muc"),
    ('return (tt, f"sub (dang nhap Google)', 'return (tt, f"gia-1807-khong-duoc-in sub (dang nhap Google)',
     rlagy_doctor, "ro"),
] + [
    ('if _XAC_THUC_ENV_BAM.get((duong_agy, ("models",))) == bam_env:',
     f'{phep_tra}\n    if _XAC_THUC_ENV_BAM.get((duong_agy, ("models",))) == bam_env:', rlagy_cam_tra, "tra")
    for phep_tra in ("duong_agy in _XAC_THUC_DA_DO", "_XAC_THUC_DA_DO[duong_agy]", "_XAC_THUC_DA_DO.pop(duong_agy, None)")
] + [('("GEMINI" in ku or "GOOGLE" in ku)', f'("{t}" in ku)', rlagy_nap_loi, "du_phong") for t in ("GEMINI", "GOOGLE")]


DOT_BIEN += [
    ('ensure_ascii=False).encode("utf-8", "surrogatepass")\n    ).hexdigest()', 'ensure_ascii=False).encode("utf-8")\n    ).hexdigest()',
     rlagy_khop_bo_loc, "bam_launcher"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     'if (mt.get("TL_GEMINI_API_KEY") or "").strip(): return ("CO_CREDENTIAL", "TL_GEMINI_API_KEY")\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "nhan"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     'if ks: return ("DUNG_DUOC", "API models")\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "nhan"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     'if (tl.parent.parent / "tl_agent_creds.enc").is_file(): return ("CO_CREDENTIAL", "enc")\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "nhan"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     '_chay_agy_doctor([agy, "models"], mt, het_han)\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "cli"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     '_chay_agy_doctor([sys.executable, str(tl), "agent-creds-exec", "--gemini", "--", agy, "models"], mt, het_han)\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "cli"),
    ('if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     'if tl.is_file(): runpy.run_path(str(tl.with_name("tl_gws.py")))\n    if not tl.is_file() or not (mt.get("TL_MASTER_KEY") or "").strip():',
     rlagy_api, "phu"),
    ('not tl.is_file() or ', '', rlagy_api, "nhan"),
    (' or not (mt.get("TL_MASTER_KEY") or "").strip()', '', rlagy_api, "nhan"),
    ('(mt.get("TL_MASTER_KEY") or "").strip()', 'mt.get("TL_MASTER_KEY")', rlagy_api, "nhan"),
    ('if callable(route.dung_env)', 'if callable(route.kiem_sub) and callable(route.dung_env)', rlagy_giao_dien, "cu"),
    ('mo = f"Gemini Models con', 'mo = route.kiem_sub(agy, mt, None)["ly_do"] + f"Gemini Models con', rlagy_kq, "ro"),
    ('if not ks:\n        return ("CO_MAT", "chua do han muc', 'if False:\n        return ("CO_MAT", "chua do han muc', rlagy_han, "nhan"),
    ('rc = p.wait(timeout=max(0, het_han - time.monotonic()))', 'rc = p.wait(timeout=120)', rlagy_treo, "han"),
    ('if not callable(route.kiem_sub):', 'route.MODELS_TIMEOUT = 7\n    if not callable(route.kiem_sub):', rlagy_treo, "han"),
    ('job = _job_windows(p.pid) if os.name == "nt" else None', 'job = None\n        _giet_windows = lambda pid, khoa, job: p.kill()', rlagy_treo, "don")
    if os.name == "nt" else ('os.killpg(p.pid, signal.SIGKILL)', 'p.kill()', rlagy_treo, "don"),
    ('tran and not 0 < float(tran) < float("inf")', 'tran and not 0 < float(tran)', rlagy_han, "cli"),
    ('not 0 < float(tran)', 'not -2 < float(tran)', rlagy_han, "cli"),
    ('tran and not 0 <', 'tran is not None and not 0 <', rlagy_han, "nhan"),
    ('if dung else ("CO_MAT"', 'if float(so) > .2 else ("CO_MAT"', rlagy_han, "nhan"),
    ('rc, ra = _chay_agy_doctor(lenh, route.dung_env(mt, "sub"), het_han)',
     'k = route.kiem_sub(agy, mt, None)\n    rc, ra = 0, json.dumps([k["dung"], k["nhom"], k["han_muc"]])', rlagy_han, "cli"),
    ('not callable(route.kiem_sub)', 'False', rlagy_giao_dien, "giao"),
    ('if not ds:', 'if not ds and False:', rlagy_giao_dien, "vang"),
    ('    if route is not None:\n        try:\n            sub = route.dung_env(mt, "sub")\n        except Exception:\n            sub = None',
     '    if route is not None:\n        sub = route.dung_env(mt, "sub")',
     rlagy_dung_env_loi, "bat_loi"),
    ('    if not isinstance(sub, dict):\n        sub = {k: mt[k]', '    if route is None:\n        sub = {k: mt[k]',
     rlagy_dung_env_loi, "kieu"),
    ('    if not isinstance(sub, dict):\n        sub = {k: mt[k]', '    if sub is None:\n        sub = {k: mt[k]',
     rlagy_dung_env_loi, "kieu"),
    ('if k["ten"] not in _AGY_BO_SUNG:', 'if True:', rlagy_ket, "ket"),
    ('if k["ten"] in _AGY_BO_SUNG:\n            continue', 'if False: continue', rlagy_ket, "ket"),
] + [(f'if k["ten"] in _AGY_BO_SUNG:  # {x}', y, rlagy_ket, diem) for x in ("khac phuc","canh bao")
     for y,diem in [("if False:","ket"),("if True:","cu")]] + [
    (x, y, rlagy_kq, "kq") for x,y in [('0 <= float(so)', 'float(so)'), ('float(so) <= 1', 'float(so)'),
        ('type(dung) is not bool', 'False'), ('nhom != "Gemini Models"', 'False'), ('not isinstance(so, str)', 'False')]] + [
    ('if len(phan) == 4 and phan[3] is True:\n        return ("KHONG_DO_DUOC", "chan nguon cau hinh agy")',
     'if len(phan) == 4 and phan[3] is True:\n        return ("CO_MAT", "chan nguon cau hinh agy")',
     rlagy_b6_3a_nguon, "userprofile"),
    ('if _kn_agy["chan"]:', 'if False:', rlagy_b6_3a_nguon, "userprofile"),
    ('return "khong_doc_duoc" if bo is None else ("dat" if mod.dat_san(bo) else "duoi_san")',
     'return "dat"', rlagy_b8_san_phien_ban, "san"),
    ('if _AGY_NGUON_HOME_DA_DO == "vang":\n            _in_an_toan',
     'if False:\n            _in_an_toan', rlagy_b6_3a_nguon, "vang"),
    ('return ("KHONG_DO_DUOC", "khong nap duoc helper ID")',
     'return ("CO_CREDENTIAL", "khong nap duoc helper ID")', rlagy_api, "nhan"),
    ('mac_dinh = None if "TL_AGENT_CREDS_FILEID" in mt else b2.doc_mac_dinh(tl.with_name("tl_gws.py"))',
     'mac_dinh = b2.doc_mac_dinh(tl.with_name("tl_gws.py"))', rlagy_api, "nhan"),
    ('b2.chon_fileid(mt, mac_dinh)', 'pass', rlagy_api, "nhan"),
    ('except b2.LoiCauHinhId as e:\n        return ("KHONG_DO_DUOC", str(e))',
     'except b2.LoiCauHinhId as e:\n        pass', rlagy_api, "nhan"),
    ('return ("KHONG_DO_DUOC", f"loi cau hinh ID ({type(e).__name__})")',
     'return ("CO_CREDENTIAL", f"loi cau hinh ID ({type(e).__name__})")', rlagy_api, "nhan"),
    ('_AGY_PHIEN_BAN_DA_DO = thay.get("phien_ban")', 'pass', rlagy_b8_san_phien_ban, "san_cc"),
    ('return {"chan": True, "nguon_home": None, "ly_do": "agy_route thieu kiem_nguon_sub/tap_thu_muc_nha"}',
     'return {"chan": False, "nguon_home": None, "ly_do": "agy_route thieu kiem_nguon_sub/tap_thu_muc_nha"}',
     rlagy_b6_loi_nguon, "b6_thieu_ham"),
    ('return {"chan": True, "nguon_home": "da_quet", "ly_do": str(ly or "loi kiem nguon")}',
     'return {"chan": False, "nguon_home": "da_quet", "ly_do": str(ly or "loi kiem nguon")}',
     rlagy_b6_loi_nguon, "b6_non_dict"),
    ('return {"chan": True, "nguon_home": "loi", "ly_do": f"loi kiem nguon ({type(e).__name__})"}',
     'return {"chan": False, "nguon_home": "loi", "ly_do": f"loi kiem nguon ({type(e).__name__})"}',
     rlagy_b6_loi_nguon, "b6_ngoai_le"),
]

DOT_BIEN_ROUTE = [
    ('KHOA_GOI = ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID")', 'KHOA_GOI = ()', rlagy_khoa_gia, "go"),
    ('KHOA_GOI = ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID")', 'KHOA_GOI = ("TL_MASTER_KEY",)', rlagy_khop_bo_loc, "router"),
    ('if not kq_nguon["sach"]:\n        return {"dung": False, "ly_do": kq_nguon["ly_do"], "nhom": "-", "han_muc": "-",\n                "chan_nguon": True, "bien_nhan": bn}',
     'if False:\n        return {}', rlagy_b6_3a_nguon, "userprofile"),
    ('return tuple(kq)', 'return tuple(kq[:1])', rlagy_b6_3a_nguon, "hop_b"),
    ('.encode("utf-8", "surrogatepass")).hexdigest()', '.encode("utf-8")).hexdigest()', rlagy_khop_bo_loc, "bam_router"),
]

def chay(ca, nguon, route_src=None):
    with tempfile.TemporaryDirectory() as tam, patch.object(sys, "dont_write_bytecode", True), \
            patch.object(tempfile, "tempdir", tam), patch.dict(os.environ, dict(HOME=tam, USERPROFILE=tam, PATH=tam, TEMP=tam, TMP=tam, TMPDIR=tam, **{
                k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}), clear=True):
        s = San(ca.__name__, nguon, tam)
        if route_src is not None:
            s.route.write_text(route_src, encoding="utf-8")
        ca(s)


def main():
    for ca in CAC_CA:
        chay(ca, NGUON)
    for cu, moi, ca, diem in DOT_BIEN:
        if NGUON.count(cu) != 1:
            raise AssertionError(("mau khong duy nhat", cu))
        try:
            chay(ca, NGUON.replace(cu, moi))
        except TinHieuChotCa as e:
            if e.args != (ca.__name__, diem):
                raise
        else:
            raise AssertionError(("dot bien song", cu))
    for cu, moi, ca, diem in DOT_BIEN_ROUTE:
        if ROUTE.count(cu) != 1:
            raise AssertionError(("mau route khong duy nhat", cu))
        try:
            chay(ca, NGUON, ROUTE.replace(cu, moi))
        except TinHieuChotCa as e:
            if e.args != (ca.__name__, diem):
                raise
        else:
            raise AssertionError(("dot bien route song", cu))
    n, m = len(CAC_CA), len(DOT_BIEN) + len(DOT_BIEN_ROUTE)
    print(f"launcher_agy tests: {n}/{n} ca QUA · {m}/{m} dot bien GIET")


if __name__ == "__main__":
    main()

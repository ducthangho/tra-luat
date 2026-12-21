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
from unittest.mock import patch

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
HAI = [[["models"], [], False], [["-p", "/usage", "--output-format", "json"], [], False]]
ROUTE = TEP.with_name("agy_route.py").read_text(encoding="utf-8") + """\n_goc = _chay
def _chay(lenh, env, timeout):
    return _goc([sys.executable, *lenh], env, timeout)\n"""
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
buoc = args[-1] if args != ["models"] else "sub"
if kieu == buoc or (kieu == "cong" and buoc == "json"):
    for i in range(1000):
        if os.path.exists(e["LOG"]+".thoat"): break
        time.sleep(.02)
if kieu == "cong": time.sleep(.65)
print(%r, file=sys.stderr)
if kieu in ("loi", "loi"+buoc): sys.exit(3)
print(e.get("RA", "{}") if buoc == "json" else " " if kieu == "trang" else "" if kieu == "err" else %r)
""" % (KHOA, CANARY, CANARY)
# Dòng đầu do chính CLI ghi trước khi chạy, tách khỏi đầu ra dành cho doctor.
CLI = r"""
import json, os, sys, time
kieu, *args = sys.argv[1:]
bien = sorted(k for k in os.environ if k.upper() in %r)
print(json.dumps([args, bien, os.getpid()]), flush=True)
if args == ["--version"]:
    print("1.6.1")
elif args != ["models"]:
    sys.exit(2)
elif kieu == "timeout":
    time.sleep(60)
elif kieu == "can_khoa" and not bien:
    sys.exit(3)
elif kieu != "rong":
    print("a\nb")
""" % (KHOA,)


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

    def kiem(mong):
        for song in (False, True):
            tt, mo = do(None, song)
            b.chot(not b.log, "goi")
            if mong is None:
                b.chot(tt == "KHONG_DO_DUOC" and mo and CANARY not in mo, "loi")
            else:
                b.chot((tt, mo) == ("DUNG_DUOC", mong), "nguon")

    kiem("sub,api (mac dinh)")
    b.env["TL_AGY_ORDER"] = "api,sub"
    kiem("api,sub (bien TL_AGY_ORDER)")
    b.tep.write_text('{"thu_tu":"sub"}', encoding="utf-8")
    kiem(f"sub (tep {b.tep})")
    for du_lieu in ("{", json.dumps({"thu_tu": CANARY})):
        b.tep.write_text(du_lieu, encoding="utf-8")
        kiem(None)


def rlagy_doctor(b):
    for ds in [(), *((k,) for k in KHOA), KHOA]:
        for k in KHOA:
            b.env.pop(k, None)
        b.env.update(dict.fromkeys(ds, CANARY))
        for song in (False, True):
            cu = b.env.copy()
            cc, kn = b.doctor(song)
            b.chot(cc["xac_thuc_ok"] is bool(ds) and kn[SUB]["trang_thai"] == "CO_MAT", "tach")
            b.chot(kn[ORDER]["chi_tiet"] == "sub,api (mac dinh)", "thu_tu")
            models = [v for a, v, _ in b.log if a == ("models",)]
            b.chot(b.env == cu and models == ([ds, ()] if ds else [()]), "dem")
            b.chot(b.log[-1][:2] == (("--version",), ()) and "1.6.1" in kn[SUB]["chi_tiet"], "lenh")


def rlagy_cam_tra(b):
    class Dem(dict):
        da_tra = False

        def get(self, *args):
            self.da_tra = True
            return super().get(*args)

        __getitem__ = __contains__ = pop = get

    dem = b.m._XAC_THUC_DA_DO = Dem()
    b.env["google_api_key"] = ""
    b.m._do_antigravity(b.env)
    b.chot(not dem.da_tra, "tra")


def rlagy_nap_loi(b):
    b.env.update(dict.fromkeys(KHOA, CANARY))
    _, kn = b.doctor()
    b.chot(kn[ORDER]["trang_thai"] == "KHONG_DO_DUOC" and "agy_route" in kn[ORDER]["chi_tiet"], "nap")
    b.chot(kn[SUB]["trang_thai"] == "CO_MAT", "du_phong")
    b.env = {k: v for k, v in b.env.items() if k not in KHOA}
    rlagy_go(b)
    rlagy_sub(b)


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

def rlagy_api(b):
    b.env.update(GEMINI_API_KEY="x", GOOGLE_API_KEY="y", tl_gemini_api_key=CANARY)
    mal = f'raise ValueError({CANARY!r})'
    def thu(tt, tl=False, cam=False):
        nguon = ("agent-creds-exec --gemini" if tl else KHOA[-1]) if tt == CO else ""
        b.env["MONG"] = "wrapper" if tl else CANARY
        for ks in (False, True):
            with patch.object(Path, "is_file", autospec=True, side_effect=Path.is_file) as kiem, \
                    patch("runpy.run_path", wraps=__import__("runpy").run_path) as nap:
                do(b, True, ks, DUOC if ks and tt == CO else tt, goi_api(b, tl) if ks and tt == CO else [], nguon)
                b.chot((not cam or not nap.called) and (tl or tt != CO or not kiem.called), "phu")
    thu(CHUA)
    b.env.update(TL_GEMINI_API_KEY=CANARY, TL_MASTER_KEY=CANARY)
    thu(CO, cam=True)
    b.gws.write_text(mal)
    thu(CO, cam=True)
    b.env["TL_GEMINI_API_KEY"] = " "
    thu(CHUA, cam=True)
    b.tl.write_text(GIA)
    (b.tl.parent.parent/"tl_agent_creds.enc").touch()
    for override in (CANARY, ""):
        b.env.update(TL_MASTER_KEY="", TL_AGENT_CREDS_FILEID=override)
        thu(CHUA, cam=True)
    b.env.update(TL_MASTER_KEY=CANARY, TL_AGENT_CREDS_FILEID=CANARY)
    thu(CO, True, True)
    b.env["TL_AGENT_CREDS_FILEID"] = ""
    for src, nhan in [(mal, KHONG), ("", KHONG), ('AGENT_CREDS_FILEID=""', CHUA), (f'import sys; sys.stderr.write({CANARY!r}); AGENT_CREDS_FILEID=" "', CO)]:
        b.gws.write_text(src)
        thu(nhan, True)
    b.env["TL_GEMINI_API_KEY"] = CANARY
    thu(CO, cam=True)
    b.gws.write_text(mal)
    thu(CO, cam=True)

def goi_api(b, tl):
    return ([[["agent-creds-exec", "--gemini", "--", str(b.agt), *SET], [], False]] if tl else []) + [[SET, [KHOA[0]], True]]

def rlagy_song(b):
    b.tl.write_text(GIA)
    for tl in (False, True):
        b.env.update(TL_MASTER_KEY=CANARY, TL_AGENT_CREDS_FILEID=" ", GEMINI_API_KEY="x", GOOGLE_API_KEY="y",
                     TL_GEMINI_API_KEY="" if tl else CANARY, MONG="wrapper" if tl else CANARY)
        for kieu, tt in [("", DUOC), ("loi", CO), ("trang", KHONG), ("err", KHONG), ("oserror", KHONG)]:
            b.env["KIEU"] = kieu
            do(b, True, True, tt, [] if kieu == "oserror" else goi_api(b, tl), "khong thanh cong" if tt == CO else "")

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
        do(b, False, True, KHONG, HAI[:1] if kieu == "loisub" else HAI)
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
    for ten in ("SETTINGS_API", "kiem_sub", "dung_env", "thu_tu_hieu_luc", "LoiCauHinh", ""):
        chung = ten not in ("SETTINGS_API", "kiem_sub")
        for loi in ([f"del {ten}", f"{ten}=None"] if ten else [""]) + (
                ['SETTINGS_API="{"', 'SETTINGS_API='+repr('{"modelProvider":"x"}')] if ten=="SETTINGS_API" else ["LoiCauHinh=object"] if ten=="LoiCauHinh" else []):
            if ten:
                b.route.write_text(ROUTE+"\n"+loi, encoding="utf-8")
            else:
                b.route.unlink()
            for ks in (False, True):
                k = b.doctor(ks)[1]
                b.chot(k[ORDER]["trang_thai"] == (KHONG if chung else DUOC) and k[SUB]["trang_thai"] == MAT, "cu")
                b.chot(k[API]["trang_thai"] == ((DUOC if ks else CO) if ten=="kiem_sub" else KHONG) and
                       k[HAN]["trang_thai"] == ((DUOC if ks else MAT) if ten=="SETTINGS_API" else KHONG), "giao")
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
    for kieu, tl in [("models",True), ("models",False), ("sub",False), ("json",False), ("cong",False)]:
        b.env.update(TL_MASTER_KEY=CANARY, TL_AGENT_CREDS_FILEID="x", TL_GEMINI_API_KEY="" if tl else CANARY,
                     MONG="wrapper" if tl else CANARY, RA=usage(.5), KIEU=kieu)
        goi = goi_api(b, tl) if kieu == "models" else HAI[:1] if kieu == "sub" else HAI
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
                do(b, kieu == "models", True, KHONG, goi)
            b.chot(doi and 0 < doi[0] <= 1.01 and route.MODELS_TIMEOUT == 120, "han")
            b.chot(da_don(1) and b.p.poll() is not None, "don")
        finally:
            thoat.touch()
            if cho:
                cho(timeout=4)
            if not da_don(3):
                raise RuntimeError("CLI gia con song")

CAC_CA = (rlagy_giao_dien, rlagy_ket, rlagy_treo, rlagy_api, rlagy_song, rlagy_han, rlagy_kq, rlagy_go, rlagy_sub, rlagy_thu_tu, rlagy_doctor, rlagy_cam_tra, rlagy_nap_loi)
DOT_BIEN = [
    ('sub = route.dung_env(mt, "sub")', 'sub = mt', rlagy_go, "go"),
    ('sub (dang nhap Google)', 'api', rlagy_sub, "nhan"),
    ('route.thu_tu_hieu_luc(None, _env_da_chuan(mt))', 'route.thu_tu_hieu_luc(None, dict(mt, TL_AGY_ORDER_FILE=mt["PATH"]+"/vang"))', rlagy_thu_tu, "nguon"),
    ('"KHONG_DO_DUOC", "cau hinh thu tu agy', '"DUNG_DUOC", "cau hinh thu tu agy', rlagy_thu_tu, "loi"),
    ('route = _nap_agy_route()\n    if route is None:\n        return',
     '_do_antigravity(mt)\n    route = _nap_agy_route()\n    if route is None:\n        return', rlagy_thu_tu, "goi"),
    ('len(sub) == len(mt)', 'True', rlagy_doctor, "tach"),
    ('len(sub) == len(mt)', 'False', rlagy_doctor, "dem"),
    ('if cung_env:', 'if True:', rlagy_cam_tra, "tra"),
    ('return None\n\n\ndef _do_agy_thu_tu', 'raise\n\n\ndef _do_agy_thu_tu', rlagy_nap_loi, "nap"),
    ('if k.upper() not in khoa', 'if k not in khoa', rlagy_nap_loi, "go"),
    ('"ten": "agy-thu-tu"', '"ten": "antigravity"', rlagy_doctor, "so_muc"),
    ('return (tt, f"sub (dang nhap Google)', 'return (tt, f"gia-1807-khong-duoc-in sub (dang nhap Google)',
     rlagy_doctor, "ro"),
] + [
    ("if cung_env:", f"{phep_tra}\n    if cung_env:", rlagy_cam_tra, "tra")
    for phep_tra in ("duong_agy in _XAC_THUC_DA_DO", "_XAC_THUC_DA_DO[duong_agy]", "_XAC_THUC_DA_DO.pop(duong_agy, None)")
] + [(f'"{k}"', '"KHOA_KHAC"', rlagy_nap_loi, "du_phong") for k in KHOA]


DOT_BIEN += [
    ('if not tl.is_file() or ', 'if tl.is_file() and not mt.get("TL_AGENT_CREDS_FILEID"): runpy.run_path(str(tl.with_name("tl_gws.py")))\n        if not tl.is_file() or ', rlagy_api, "nhan"),
    ('if callable(route.dung_env)', 'if callable(route.kiem_sub) and callable(route.dung_env)', rlagy_giao_dien, "cu"),
    ('mo = f"Gemini Models con', 'mo = route.kiem_sub(agy, mt, None)["ly_do"] + f"Gemini Models con', rlagy_kq, "ro"),
    ('if not mt.get("TL_AGENT_CREDS_FILEID"):', 'if False:', rlagy_api, "nhan"),
    ('if not mt.get("TL_AGENT_CREDS_FILEID"):', 'if (tl.parent.parent/"tl_agent_creds.enc").is_file(): return thieu\n        if not mt.get("TL_AGENT_CREDS_FILEID"):', rlagy_api, "nhan"),
    ('if not ks:\n        return ("CO_CREDENTIAL"', 'if False:\n        return ("CO_CREDENTIAL"', rlagy_api, "nhan"),
    ('if not ks:\n        return ("CO_MAT", "chua do han muc', 'if False:\n        return ("CO_MAT", "chua do han muc', rlagy_han, "nhan"),
    ("if 'GEMINI_API_KEY' not in env:", "if True:", rlagy_api, "nhan"),
    ('env = route.dung_env(mt, "api")', 'env = route.dung_env({k.upper():v for k,v in mt.items()}, "api")', rlagy_api, "nhan"),
    ('if \'GEMINI_API_KEY\' not in env:', 'if not Path(__file__).is_file() and \'GEMINI_API_KEY\' not in env:', rlagy_api, "phu"),
    ('not tl.is_file() or ', '', rlagy_api, "nhan"), (' or not mt.get("TL_MASTER_KEY")', '', rlagy_api, "nhan"),
    ('if not mt.get("TL_AGENT_CREDS_FILEID"):', 'if True:', rlagy_api, "nhan"),
    ('if not mac_dinh:', 'if False:', rlagy_api, "nhan"),
    ('"--settings", route.SETTINGS_API, ', '', rlagy_song, "cli"),
    ('"--gemini", "--", *lenh', '"--other", "--", *lenh', rlagy_song, "cli"),
    ('or (rc == 0 and not ra.strip())', '', rlagy_song, "nhan"),
    ('rc = p.wait(timeout=max(0, het_han - time.monotonic()))', 'rc = p.wait(timeout=120)', rlagy_treo, "han"),
    ('do = _agy_api if api', 'route.MODELS_TIMEOUT = 7; do = _agy_api if api', rlagy_treo, "han"),
    ('job = _job_windows(p.pid) if os.name == "nt" else None', 'job = None\n        _giet_windows = lambda pid, job: p.kill()', rlagy_treo, "don")
    if os.name == "nt" else ('os.killpg(p.pid, signal.SIGKILL)', 'p.kill()', rlagy_treo, "don"),
    ('tran and not 0 < float(tran) < float("inf")', 'tran and not 0 < float(tran)', rlagy_han, "cli"),
    ('not 0 < float(tran)', 'not -2 < float(tran)', rlagy_han, "cli"),
    ('tran and not 0 <', 'tran is not None and not 0 <', rlagy_han, "nhan"),
    ('if dung else ("CO_MAT"', 'if float(so) > .2 else ("CO_MAT"', rlagy_han, "nhan"),
    ('rc, ra = _chay_agy_doctor(lenh, route.dung_env(mt, "sub"), het_han)',
     'k = route.kiem_sub(agy, mt, None)\n    rc, ra = 0, json.dumps([k["dung"], k["nhom"], k["han_muc"]])', rlagy_han, "cli"),
    ('not callable(route.kiem_sub)', 'False', rlagy_giao_dien, "giao"),
    ('json.loads(route.SETTINGS_API) != {"modelProvider": "gemini"}', 'False', rlagy_giao_dien, "giao"),
    ('if not ds:', 'if not ds and False:', rlagy_giao_dien, "vang"),
    ('if k["ten"] not in _AGY_BO_SUNG:', 'if True:', rlagy_ket, "ket"),
    ('if k["ten"] in _AGY_BO_SUNG:\n            continue', 'if False: continue', rlagy_ket, "ket"),
] + [(f'if k["ten"] in _AGY_BO_SUNG:  # {x}', y, rlagy_ket, diem) for x in ("khac phuc","canh bao")
     for y,diem in [("if False:","ket"),("if True:","cu")]] + [
    (x, y, rlagy_kq, "kq") for x,y in [('0 <= float(so)', 'float(so)'), ('float(so) <= 1', 'float(so)'),
        ('type(dung) is not bool', 'False'), ('nhom != "Gemini Models"', 'False'), ('not isinstance(so, str)', 'False')]]

def chay(ca, nguon):
    with tempfile.TemporaryDirectory() as tam, patch.object(sys, "dont_write_bytecode", True), \
            patch.object(tempfile, "tempdir", tam), patch.dict(os.environ, dict(HOME=tam, USERPROFILE=tam, PATH=tam, TEMP=tam, TMP=tam, TMPDIR=tam, **{
                k: os.environ[k] for k in ("SystemRoot", "WINDIR") if k in os.environ}), clear=True):
        ca(San(ca.__name__, nguon, tam))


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
    n, m = len(CAC_CA), len(DOT_BIEN)
    print(f"launcher_agy tests: {n}/{n} ca QUA · {m}/{m} dot bien GIET")


if __name__ == "__main__":
    main()

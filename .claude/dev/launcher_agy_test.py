#!/usr/bin/env python3
"""#1807. Chạy doctor thật, CLI giả là một tiến trình Python cô lập, không có cháu."""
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

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

TEP = Path(__file__).resolve().with_name("launcher.py")
NGUON = TEP.read_text(encoding="utf-8")
KHOA = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY")
CANARY = "gia-1807-khong-duoc-in"
SUB = "antigravity"
ORDER = "agy-thu-tu"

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
        tep = self.tep.with_name("launcher.py") if ten == "rlagy_nap_loi" else TEP
        if tep != TEP:
            tep.write_text(nguon, encoding="utf-8")
        m.__file__ = str(tep)
        exec(compile(nguon, m.__file__, "exec"), vars(m))
        m._chay_probe_nhu_shell = self.chay

        def tim(c, mt):
            self.tim_voi_khoa = any(k.upper() in KHOA for k in mt)
            return [("agy", str(Path(thu_muc) / "agy"))]
        m._cac_duong_dan = tim
        m._doc_moi_truong = lambda: (self.env, {})
        m._chuan_bi_va_bo_snapshot = lambda: None
        m.tim_workspace = lambda ws: None
        m.quet_bien_moi_truong = lambda: {}
        m._do_bien_utf8 = lambda mt: {}
        m.MODULE_PY = []
        m.CONG_CU = [c for c in m.CONG_CU if c["ten"] == "agy"]
        for k in m.KHA_NANG:
            if k["ten"] not in (SUB, ORDER):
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

    def doctor(self, song=False):
        self.log.clear()
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = self.m.lenh_doctor(types.SimpleNamespace(json=True, kiem_song=song))
        self.chot(CANARY not in out.getvalue() + err.getvalue(), "ro")
        d = json.loads(out.getvalue())
        self.chot(rc == 0, "ma")
        ds = d["kha_nang"]
        ten = [x["ten"] for x in ds]
        self.chot(ten.count(SUB) == ten.count(ORDER) == 1 and
                  not {"antigravity-api", "agy-han-muc"}.intersection(ten), "so_muc")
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


CAC_CA = (rlagy_go, rlagy_sub, rlagy_thu_tu, rlagy_doctor, rlagy_cam_tra, rlagy_nap_loi)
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


def chay(ca, nguon):
    with tempfile.TemporaryDirectory() as tam:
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

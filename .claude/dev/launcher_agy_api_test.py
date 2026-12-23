#!/usr/bin/env python3
"""#1808 Đơn vị 3b: test ngoại tuyến và đột biến cho `launcher.py thu-agy-api` (hợp đồng B5)."""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, time, types
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"): _s.reconfigure(encoding="utf-8", errors="backslashreplace")

TEP = Path(__file__).resolve().with_name("launcher.py")
NGUON = TEP.read_text(encoding="utf-8")
CANARY = "canary-3b-khong-duoc-lo"

WRAPPER = r"""
import json, os, subprocess, sys, time
e, args = os.environ, sys.argv[1:]
raw = sys.stdin.buffer.read(4096)
hs = json.loads(raw.decode("utf-8")) if raw.strip() else {}
mode = e.get("MODE_3B", "ok")
info = {"args": args, "hs": hs,
        "khoa_cu": sorted(k for k in e if "GEMINI" in k.upper() or "GOOGLE" in k.upper()),
        "co_master": e.get("TL_MASTER_KEY") == "m-ok", "co_fid": e.get("TL_AGENT_CREDS_FILEID") == "fid_1234567890"}
if e.get("LOG_3B"): __import__("pathlib").Path(e["LOG_3B"]).write_text(json.dumps(info), encoding="utf-8")
ml = hs.get("ma_luot")
def mk(buoc, tt, da_chay=False, rc_cli=None, co_out=False, ml_out=ml, ver=1, **them):
    d = {"version": ver, "ma_luot": ml_out, "buoc": buoc, "trang_thai": tt, "da_chay_cli": da_chay, "rc_cli": rc_cli, "co_stdout": co_out}
    d.update(them); return d
def emit(rc, *a, **kw):
    print(json.dumps(mk(*a, **kw)), flush=True); sys.exit(rc)
MA = {
    "ok": (0, "cli", "CO_CREDENTIAL", True, 0, True),
    "bad_cfg": (2, "cau_hinh", "KHONG_DO_DUOC"), "no_master": (4, "cau_hinh", "CHUA_XAC_THUC"),
    "tai_loi": (4, "tai", "KHONG_DO_DUOC"), "giai_ma_loi": (4, "giai_ma", "KHONG_DO_DUOC"),
    "thieu_khoa": (4, "thieu_khoa", "CHUA_XAC_THUC"),
    "khoi_chay_127": (127, "khoi_chay", "THIEU"), "khoi_chay_126": (126, "khoi_chay", "KHONG_DO_DUOC"),
    "timeout": (124, "timeout", "KHONG_DO_DUOC"),
    "cli_rc4": (4, "cli", "KHONG_DO_DUOC", True, 4, False), "cli_rc1": (1, "cli", "KHONG_DO_DUOC", True, 1, True),
    "cli_rc0_rong": (0, "cli", "KHONG_DO_DUOC", True, 0, False),
    "co_out_int": (0, "cli", "CO_CREDENTIAL", True, 0, 1),
    "buoc_co_out": (4, "tai", "KHONG_DO_DUOC", False, None, True),
    "mau_thuan_chay": (0, "cli", "CO_CREDENTIAL", False, 0, True),
    "mau_thuan_rc": (4, "cli", "CO_CREDENTIAL", True, 0, True),
    "mau_thuan_dung_duoc": (0, "cli", "DUNG_DUOC", True, 0, True),
    "mau_thuan_tai_da_chay": (4, "tai", "KHONG_DO_DUOC", True, None, False),
}
if mode in MA: emit(*MA[mode])
ok_d = mk("cli", "CO_CREDENTIAL", True, 0, True); ok_ln = json.dumps(ok_d)
if mode == "cli_stderr": print(%r, file=sys.stderr, flush=True); emit(0, "cli", "KHONG_DO_DUOC", True, 0, False)
if mode == "fake_stderr": print(ok_ln + "\n" + %r, file=sys.stderr, flush=True); sys.exit(0)
if mode == "sai_luot": emit(0, "cli", "CO_CREDENTIAL", True, 0, True, ml_out="sai_luot_khac")
if mode == "sai_ver": emit(0, "cli", "CO_CREDENTIAL", True, 0, True, ver=2)
if mode == "extra_key": emit(0, "cli", "CO_CREDENTIAL", True, 0, True, extra_key=1)
if mode == "thieu_khoa_bn":
    d = dict(ok_d); d.pop("co_stdout"); print(json.dumps(d), flush=True); sys.exit(0)
if mode == "tran_dem": sys.stdout.write(ok_ln + " " * 4100); sys.stdout.flush(); sys.exit(0)
if mode == "hai_dong": print(json.dumps(ok_d, indent=2), flush=True); sys.exit(0)
if mode == "hai_dong_2": print(ok_ln + "\n" + ok_ln, flush=True); sys.exit(0)
if mode == "cat_ngan": sys.stdout.write('{"version":1,"ma_luot":'); sys.stdout.flush(); sys.exit(0)
if mode == "trung_khoa":
    print('{"version":1,"version":1,"ma_luot":' + json.dumps(ml) + ',"buoc":"cli","trang_thai":"CO_CREDENTIAL","da_chay_cli":true,"rc_cli":0,"co_stdout":true}', flush=True); sys.exit(0)
if mode == "treo_con":
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    if e.get("PID_3B"): __import__("pathlib").Path(e["PID_3B"]).write_text(str(p.pid), encoding="utf-8")
    time.sleep(30)
if mode == "thoat_giu_pipe":
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], stdout=sys.stdout, stderr=sys.stderr, stdin=subprocess.DEVNULL)
    if e.get("PID_3B"): __import__("pathlib").Path(e["PID_3B"]).write_text(str(p.pid), encoding="utf-8")
    emit(0, "cli", "CO_CREDENTIAL", True, 0, True)
""" % (CANARY, CANARY)


class LoiCa(AssertionError):
    pass


def _viet_agy(agy, ban):   # `--version` thật của agy giả; mọi lệnh khác do wrapper giả lo
    agy.write_text(f"@echo {ban}\n" if os.name == "nt" else f"#!/bin/sh\necho {ban}\n", encoding="utf-8"); agy.chmod(0o755)


def _tao_san(nguon, td):
    root = Path(td)
    tl = root / "scripts" / "tl.py"; tl.parent.mkdir(parents=True); tl.write_text(WRAPPER, encoding="utf-8")
    agy = root / ("agy.cmd" if os.name == "nt" else "agy"); _viet_agy(agy, "1.6.0")
    ltep = root / ".claude" / "dev" / "launcher.py"; ltep.parent.mkdir(parents=True)
    for rel in (".claude/dev/agy_route.py", "ops/cloud_agent_creds.py"):   # router và helper B1 THẬT cạnh launcher đang thử
        (root / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(TEP.parents[2] / rel, root / rel)
    nha = root / "nha"; nha.mkdir()
    m = types.ModuleType("launcher_3b_thu"); m.__file__ = str(ltep)
    exec(compile(nguon, m.__file__, "exec"), vars(m))
    m._cac_duong_dan = lambda c, mt: [("agy", str(agy))]
    log = root / "log.json"; pidf = root / "child.pid"
    env = {"PATH": td, "HOME": str(nha), "USERPROFILE": str(nha), "TL_MASTER_KEY": "m-ok", "TL_AGENT_CREDS_FILEID": "fid_1234567890", "LOG_3B": str(log), "PID_3B": str(pidf)}
    if os.name == "nt": env["SystemRoot"] = os.environ.get("SystemRoot", "")
    return m, agy, tl, log, pidf, env


def _con_song(pid: int) -> bool:
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, pid)
            if not h: return False
            code = ctypes.c_ulong(); ok = k.GetExitCodeProcess(h, ctypes.byref(code)); k.CloseHandle(h)
            return bool(ok and code.value == 259)
        os.kill(pid, 0); return True
    except OSError:
        return False


def _chot(dk, ten, msg):
    if not dk: raise LoiCa(f"{ten}: {msg}")


def _chay(m, env, mode, timeout=10.0):
    e = dict(env); e["MODE_3B"] = mode
    return m._chay_thu_agy_api(e, timeout)


def _bo_kiem_truoc(m):
    """Hạn ngắn của ca dọn cây đo wrapper và dọn cây; `agy --version` ở bước kiểm trước (t09 đo riêng) không được ăn vào hạn ấy."""
    m._kiem_truoc_thu_agy_api = lambda mt, agy_abs, het_han: (lambda: None, None)


def t01_thanh_cong(nguon, td):
    m, agy, _, log, _, env = _tao_san(nguon, td)
    kq = _chay(m, env, "ok")
    _chot(kq["trang_thai"] == "CO_CREDENTIAL" and kq["ma_thoat"] == 0, "t01", f"sai kq: {kq}")
    _chot(kq["thong_diep"] == "da liet ke model qua goi Drive", "t01", f"sai msg: {kq}")
    _chot(kq["bien_nhan_hop_le"] and kq["da_chay_cli"] and kq["rc_cli"] == 0 and kq["co_stdout"], "t01", str(kq))
    info = json.loads(log.read_text(encoding="utf-8"))
    exp = ["agent-creds-exec", "--gemini", "--", os.path.realpath(str(agy)), "--settings", '{"modelProvider":"gemini"}', "models"]
    _chot(info["args"] == exp, "t01", f"sai argv: {info['args']}")
    hs = info["hs"]
    _chot(hs["version"] == 1 and hs["muc_dich"] == "models" and 1 <= hs["remaining_ms"] <= 90000 and len(hs["ma_luot"]) >= 8, "t01", f"sai hs: {hs}")


def t02_loi_truoc_cli(nguon, td):
    m, _, _, _, _, env = _tao_san(nguon, td)
    ca = [("bad_cfg", "cau_hinh", "KHONG_DO_DUOC", 2, 15), ("no_master", "cau_hinh", "CHUA_XAC_THUC", 4, 13),
          ("tai_loi", "tai", "KHONG_DO_DUOC", 4, 15), ("giai_ma_loi", "giai_ma", "KHONG_DO_DUOC", 4, 15),
          ("thieu_khoa", "thieu_khoa", "CHUA_XAC_THUC", 4, 13),
          ("khoi_chay_127", "khoi_chay", "THIEU", 127, 12), ("khoi_chay_126", "khoi_chay", "KHONG_DO_DUOC", 126, 15),
          ("timeout", "timeout", "KHONG_DO_DUOC", 124, 124)]
    for mode, buoc, tt, rc_w, ma in ca:
        kq = _chay(m, env, mode)
        _chot(kq["buoc"] == buoc and kq["trang_thai"] == tt and kq["rc_wrapper"] == rc_w and kq["ma_thoat"] == ma
              and not kq["da_chay_cli"] and kq["rc_cli"] is None and kq["bien_nhan_hop_le"], "t02", f"{mode}: {kq}")


def t03_cli_rc4_va_loi(nguon, td):
    m, _, _, _, _, env = _tao_san(nguon, td)
    k4 = _chay(m, env, "cli_rc4")
    _chot(k4["buoc"] == "cli" and k4["da_chay_cli"] and k4["rc_cli"] == 4 and k4["rc_wrapper"] == 4
          and k4["ma_thoat"] == 15 and k4["trang_thai"] == "KHONG_DO_DUOC", "t03", f"cli_rc4: {k4}")
    k1 = _chay(m, env, "cli_rc1")
    _chot(k1["buoc"] == "cli" and k1["da_chay_cli"] and k1["rc_cli"] == 1 and k1["rc_wrapper"] == 1
          and k1["ma_thoat"] == 15 and k1["trang_thai"] == "KHONG_DO_DUOC", "t03", f"cli_rc1: {k1}")
    for mode in ("cli_rc0_rong", "cli_stderr"):
        kr = _chay(m, env, mode)
        _chot(kr["trang_thai"] == "KHONG_DO_DUOC" and kr["ma_thoat"] == 15 and kr["da_chay_cli"] and not kr["co_stdout"], "t03", f"{mode}: {kr}")
        _chot(CANARY not in json.dumps(kr), "t03", f"lo canary: {mode}")


def t04_bien_nhan_gia(nguon, td):
    m, _, _, _, _, env = _tao_san(nguon, td)
    for mode in ("fake_stderr", "sai_luot", "sai_ver", "extra_key", "thieu_khoa_bn", "tran_dem", "co_out_int",
                 "buoc_co_out", "hai_dong", "hai_dong_2", "cat_ngan", "trung_khoa",
                 "mau_thuan_chay", "mau_thuan_rc", "mau_thuan_dung_duoc", "mau_thuan_tai_da_chay"):
        kq = _chay(m, env, mode)
        _chot(kq["trang_thai"] == "KHONG_DO_DUOC" and not kq["bien_nhan_hop_le"] and kq["ma_thoat"] == 15, "t04", f"{mode}: {kq}")
        _chot(CANARY not in json.dumps(kq), "t04", f"lo canary: {mode}")
    ln = json.dumps({"version": 1, "ma_luot": "ml_123456", "buoc": "cli", "trang_thai": "CO_CREDENTIAL",
                     "da_chay_cli": True, "rc_cli": 0, "co_stdout": True})
    kl = m._xac_minh_bien_nhan_gemini((ln + " " * 4100).encode("utf-8"), "ml_123456", 0)
    _chot(kl["trang_thai"] == "KHONG_DO_DUOC" and not kl["bien_nhan_hop_le"] and kl["ma_thoat"] == 15, "t04", f"len_raw: {kl}")


def t05_loc_khoa_cu(nguon, td):
    m, _, _, log, _, env = _tao_san(nguon, td)
    e = dict(env); e.update(GEMINI_API_KEY=CANARY, google_api_key=CANARY, TL_GEMINI_API_KEY=CANARY, GOOGLE_GENAI_API_KEY=CANARY,
                              GOOGLE_APPLICATION_CREDENTIALS=CANARY, GOOGLE_GENAI_USE_VERTEXAI="1")
    kq = _chay(m, e, "ok")
    info = json.loads(log.read_text(encoding="utf-8"))
    _chot(kq["trang_thai"] == "CO_CREDENTIAL" and info["khoa_cu"] == [], "t05", f"lot khoa: {info['khoa_cu']}")
    _chot(info["co_master"] and info["co_fid"] and CANARY not in json.dumps(kq), "t05", f"env/canary: {info}")


def t06_timeout_don_cay(nguon, td):
    for mode in ("treo_con", "thoat_giu_pipe"):
        with tempfile.TemporaryDirectory() as sub:
            m, _, _, _, pidf, env = _tao_san(nguon, sub)
            _bo_kiem_truoc(m)
            t0 = time.monotonic(); kq = _chay(m, env, mode, timeout=2.5); dt = time.monotonic() - t0
            _chot(kq["trang_thai"] == "KHONG_DO_DUOC" and kq["ma_thoat"] == (125 if kq["loi_don_cay"] else 124) and dt < 10.0, "t06", f"{mode} dt={dt:.2f} kq={kq}")
            _chot(pidf.is_file(), "t06", f"{mode}: wrapper chua kip chay, phep do vo nghia: {kq}")
            pid = int(pidf.read_text(encoding="utf-8").strip()); het = time.monotonic() + 2.0
            while _con_song(pid) and time.monotonic() < het: time.sleep(0.05)
            if not kq["loi_don_cay"]: _chot(not _con_song(pid), "t06", f"{mode}: con {pid} van song")
            if mode == "thoat_giu_pipe": _chot("giu pipe" in kq["thong_diep"], "t06", f"thoat_giu_pipe: {kq}")


def t07_tham_so_va_cli(nguon, td):
    m, _, tl, _, _, env = _tao_san(nguon, td)
    for bad in (0, -1, 91, float("nan"), float("inf")):
        kq = m._chay_thu_agy_api(env, bad)
        _chot(kq["trang_thai"] == "KHONG_DO_DUOC" and kq["ma_thoat"] == 2, "t07", f"bad={bad}: {kq}")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = m.main(["thu-agy-api", "--json", "--timeout-giay", "5"])
    out = json.loads(buf.getvalue())
    _chot(rc in (0, 2, 12, 13, 15, 124, 125) and out["ma_thoat"] == rc and "trang_thai" in out, "t07", f"cli rc={rc}")
    tl.unlink(); k_tl = m._chay_thu_agy_api(env, 5)
    _chot(k_tl["trang_thai"] == "THIEU" and k_tl["ma_thoat"] == 12, "t07", f"thieu tl.py: {k_tl}")
    m._cac_duong_dan = lambda c, mt: []; tl.write_text(WRAPPER, encoding="utf-8")
    k_agy = m._chay_thu_agy_api(env, 5)
    _chot(k_agy["trang_thai"] == "THIEU" and k_agy["ma_thoat"] == 12, "t07", f"thieu agy: {k_agy}")


def t08_don_cay_loi_khong_dat(nguon, td):
    m, _, _, _, pidf, env = _tao_san(nguon, td)
    _bo_kiem_truoc(m)
    m._giet_cay = lambda pid, khoa, job=None: m.KetGiet(False, False, "gia loi don")
    kq = _chay(m, env, "treo_con", timeout=2.5)
    _chot(pidf.is_file(), "t08", f"wrapper chua kip chay, phep do vo nghia: {kq}")
    _chot(kq["trang_thai"] == "KHONG_DO_DUOC" and kq["loi_don_cay"] and kq["ma_thoat"] == 125, "t08", str(kq))


def t09_kiem_nguon_va_san_truoc_wrapper(nguon, td):
    """F7 review ma-4: nguồn bẩn, dưới sàn, vắng biến nhà hay binary đổi ⇒ rc 2 và 0 wrapper."""
    def ban(ten, sua, **bo_env):
        with tempfile.TemporaryDirectory() as sub:
            m, agy, _, log, _, env = _tao_san(nguon, sub); nha = Path(env["HOME"])
            sua(m, agy, nha); env = {k: v for k, v in {**env, **bo_env}.items() if v is not None}
            kq = _chay(m, env, "ok")
            _chot(kq["trang_thai"] == "KHONG_DO_DUOC" and kq["ma_thoat"] == 2 and kq["buoc"] == "kiem_nguon" and not log.exists(), "t09", f"{ten}: {kq}")
            _chot(CANARY not in json.dumps(kq), "t09", f"{ten}: lo gia tri")
    def ghi(rel, nd):
        def f(m, agy, nha): (nha / rel).parent.mkdir(parents=True, exist_ok=True); (nha / rel).write_text(nd, encoding="utf-8")
        return f
    def doi_binary(m, agy, nha):
        goc = m._kiem_truoc_thu_agy_api
        def boc(*a):
            kq = goc(*a); _viet_agy(agy, "1.6.1"); return kq
        m._kiem_truoc_thu_agy_api = boc
    ban("duoi san", lambda m, agy, nha: _viet_agy(agy, "1.1.17"))
    ban("dotenv nha", ghi(".gemini/.env", f"GEMINI_API_KEY={CANARY}\n"))
    ban("settings nha", ghi(".gemini/settings.json", json.dumps({"apiKey": CANARY})))
    ban("vang bien nha", lambda *a: None, HOME=None, USERPROFILE=None)
    ban("binary doi", doi_binary)
    ban("thieu router", lambda m, agy, nha: Path(m.__file__).with_name("agy_route.py").unlink())


CAC_CA = (t01_thanh_cong, t02_loi_truoc_cli, t03_cli_rc4_va_loi, t04_bien_nhan_gia,
          t05_loc_khoa_cu, t06_timeout_don_cay, t07_tham_so_va_cli, t08_don_cay_loi_khong_dat, t09_kiem_nguon_va_san_truoc_wrapper)

DOT_BIEN = (
    ("bo_kiem_ma_luot", 'obj["ma_luot"] != ma_luot', "False", t04_bien_nhan_gia),
    ("bo_kiem_version", 'obj["version"] != 1', "False", t04_bien_nhan_gia),
    ("bo_chan_hai_dong", 'if not txt or "\\n" in txt or "\\r" in txt:', "if not txt:", t04_bien_nhan_gia),
    ("bo_kiem_tap_khoa", 'frozenset(obj.keys()) != _GEMINI_BIEN_NHAN_KHOA', "False", t04_bien_nhan_gia),
    ("bo_kiem_tran", 'if tran or loi or not raw or len(raw) > _GEMINI_BIEN_NHAN_MAX:',
     'if loi or not raw or len(raw) > _GEMINI_BIEN_NHAN_MAX:', t04_bien_nhan_gia),
    ("bo_kiem_len_raw", ' or len(raw) > _GEMINI_BIEN_NHAN_MAX', "", t04_bien_nhan_gia),
    ("bo_kiem_bool_co_out", 'or type(co_out) is not bool', "", t04_bien_nhan_gia),
    ("bo_kiem_co_out_buoc", 'if buoc not in _GEMINI_BUOC_CO_DINH or rc_cli is not None or co_out:',
     'if buoc not in _GEMINI_BUOC_CO_DINH or rc_cli is not None:', t04_bien_nhan_gia),
    ("bo_kiem_trung_khoa", 'json.loads(txt, object_pairs_hook=_khong_trung)', 'json.loads(txt)', t04_bien_nhan_gia),
    ("bo_kiem_da_chay_cli", 'if not da_chay or type(rc_cli) is not int or rc_cli != rc:', "if rc_cli != rc:", t04_bien_nhan_gia),
    ("bo_kiem_da_chay_buoc", '(rc, tt, da_chay) not in _GEMINI_BUOC_CO_DINH[buoc]',
     '(rc, tt) not in {(a, b) for a, b, _ in _GEMINI_BUOC_CO_DINH[buoc]}', t04_bien_nhan_gia),
    ("bo_loc_khoa_cu", 'if not _la_khoa_google(k)}\n\n\ndef _duong_agy', "if True}\n\n\ndef _duong_agy", t05_loc_khoa_cu),
    ("bo_kiem_nguon_san", ("    if loi_kiem is not None: return loi_kiem\n", "    try: kiem_lai()\n"), ("", "    try: pass\n"),
     t09_kiem_nguon_va_san_truoc_wrapper),
    ("bo_kiem_lai_binary", "    try: kiem_lai()\n", "    try: pass\n", t09_kiem_nguon_va_san_truoc_wrapper),
    ("nang_nhan_dung_duoc", '"CO_CREDENTIAL", "da liet ke model qua goi Drive"',
     '"DUNG_DUOC", "da liet ke model qua goi Drive"', t01_thanh_cong),
    ("cho_rc0_rong_dat", 'if rc_cli == 0 and co_out:', "if rc_cli == 0:", t03_cli_rc4_va_loi),
    ("bo_chan_giu_pipe", 'if t_out.is_alive() or t_err.is_alive() or time.monotonic() >= het_han:', "if False:", t06_timeout_don_cay),
    ("che_loi_don_cay", 'MA_QUA_HAN if sach else MA_GIET_HUT', "MA_QUA_HAN", t08_don_cay_loi_khong_dat),
    ("don_cay_luon_125", 'MA_QUA_HAN if sach else MA_GIET_HUT', "MA_GIET_HUT", t06_timeout_don_cay),
    ("buoc_timeout_125", 'MA_QUA_HAN if buoc == "timeout"', 'MA_GIET_HUT if buoc == "timeout"', t02_loi_truoc_cli),
    ("sai_ma_bien_nhan", 'f"bien nhan khong hop le: {ly_do}", MA_PROBE',
     'f"bien nhan khong hop le: {ly_do}", MA_GIET_HUT', t04_bien_nhan_gia),
    ("cho_qua_tran_90s", 'if not (0 < timeout_giay <= _GEMINI_HAN_TOI_DA_GIAY):', "if False:", t07_tham_so_va_cli),
)


def main() -> int:
    qua = 0
    for ca in CAC_CA:
        with tempfile.TemporaryDirectory() as td: ca(NGUON, td)
        qua += 1
    giet = 0
    for ten, cu, moi, ca in DOT_BIEN:
        bi = NGUON
        for c, mo in ((cu, moi),) if isinstance(cu, str) else zip(cu, moi):
            assert NGUON.count(c) == 1, f"mau dot bien {ten} khop {NGUON.count(c)} cho"
            bi = bi.replace(c, mo, 1)
        try:
            with tempfile.TemporaryDirectory() as td: ca(bi, td)
        except LoiCa:
            giet += 1
        else:
            print(f"SONG SOT: {ten}", file=sys.stderr); return 1
    print(f"launcher_agy_api tests: {qua}/{len(CAC_CA)} ca QUA · {giet}/{len(DOT_BIEN)} dot bien GIET")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""wp1808 — Helper B2 (`agent_creds_id`) và hợp đồng B5 (`tl_gws.cmd_agent_creds_exec --gemini`)."""
import argparse, contextlib, io, json, os, pathlib, subprocess, sys, tempfile, threading, time, types
from unittest import mock
from urllib.parse import parse_qs, urlparse

TEST_ID = "wp1808_agent_creds_b2_b5"
_FID_A, _FID_B, _MK = "AbCdEfGhIj123456", "ZyXwVuTsRq654321", "mk1808-fixture-key-0123456789abcdef"
_SEC_NEW, _SEC_OLD, _SEC_CL = "SENT1808-new-gem", "SENT1808-old-gem", "SENT1808-claude"
_SET, _MA = '{"modelProvider":"gemini"}', "luot-1808-abc"
_AGY = "C:\\fake\\agy.exe" if os.name == "nt" else "/fake/agy"
_A3, _SENT, _REAL_POPEN = {"THIEU", "CHUA_XAC_THUC", "CO_CREDENTIAL", "KHONG_DO_DUOC"}, object(), subprocess.Popen
_HS_K = {"version": 1, "ma_luot": _MA, "muc_dich": "models", "remaining_ms": 5000}
_hs = lambda d=None, **kw: json.dumps({**_HS_K, **(d or {}), **kw}) + "\n"  # noqa: E731


class _Stream(io.StringIO):
    def isatty(self): return False


class _HangStream:
    def __init__(self, ev): self.ev = ev
    def isatty(self): return False
    def read(self, n=-1): self.ev.wait(2.0); return ""


class _FakeProc:
    def __init__(self, rc=0, out=b"", err=b"", pid=4242):
        self.returncode, self.pid, self.stdout, self.stderr = rc, pid, io.BytesIO(out), io.BytesIO(err)
    def poll(self): return self.returncode
    def wait(self, timeout=None): return self.returncode
    def kill(self): pass


def _chay_gem(tg, st, *, env=None, blob=None, lenh=None, stdin=None, claude=False, popen=None, curl=None, fid_mac=_SENT):
    tai, con, ra, loi = [], [], io.StringIO(), io.StringIO()
    base = {"TL_MASTER_KEY": _MK, "GEMINI_API_KEY": _SEC_OLD, "gemini_api_key": _SEC_OLD, "GOOGLE_API_KEY": _SEC_OLD,
            "TL_GEMINI_API_KEY": _SEC_OLD, "TL_TOKEN": _SEC_OLD, "CLAUDE_CODE_OAUTH_TOKEN": _SEC_CL,
            "TL_AGENT_CREDS_FILEID": _FID_A, "PATH": os.environ.get("PATH", "")}
    base = {k: v for k, v in {**base, **(env or {})}.items() if v is not None}
    b_data = st.encrypt(json.dumps({"schema": 1, "antigravity_api_key": _SEC_NEW}).encode(), _MK) if blob is None else blob
    _curl = lambda fid, timeout=120.0: (tai.append((fid, timeout)), curl(fid, timeout) if curl else b_data)[1]  # noqa: E731
    _pop = lambda argv, **kw: (con.append((list(argv), kw)), popen(argv, **kw) if popen else _FakeProc(0, b"model-1\n", b""))[1]  # noqa: E731
    ns = argparse.Namespace(claude=claude, gemini=True, lenh=(["--", _AGY, "--settings", _SET, "models"] if lenh is None else lenh))
    cu_fid, stin = tg.AGENT_CREDS_FILEID, (_Stream(_hs() if stdin is None else stdin) if isinstance(stdin, (str, type(None))) else stdin)
    if fid_mac is not _SENT: tg.AGENT_CREDS_FILEID = fid_mac
    try:
        with mock.patch.dict(os.environ, base, clear=True), mock.patch.object(tg, "_public_curl_bytes", _curl), \
                mock.patch.object(subprocess, "Popen", _pop), mock.patch.object(sys, "stdin", stin), \
                contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi):
            rc = tg.cmd_agent_creds_exec(ns)
    finally:
        tg.AGENT_CREDS_FILEID = cu_fid
    lines = ra.getvalue().splitlines()
    return rc, (json.loads(lines[0]) if len(lines) == 1 else None), lines, loi.getvalue(), tai, con


def _ca_b2(aci, gws_path):
    p = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import tl_core.agent_creds_id as m; assert 'tl_gws' not in sys.modules; print(m.FILEID_MAU)",
                        str(gws_path.parent)], capture_output=True, text=True, timeout=15)
    assert p.returncode == 0 and p.stdout.strip() == aci.FILEID_MAU
    assert aci.doc_mac_dinh(gws_path) == "1I0-p-FKSy3255OUNv7xkhRACy3k1zqWQ"
    with tempfile.TemporaryDirectory() as td:
        for ten, src, mong in (("vang.py", "X = 1\n", None), ("no_exec.py", f'raise RuntimeError("b")\nAGENT_CREDS_FILEID = "{_FID_A}"\n', _FID_A),
                               ("hai.py", f'AGENT_CREDS_FILEID = "{_FID_A}"\nAGENT_CREDS_FILEID = "{_FID_B}"\n', "ERR"),
                               ("bieu.py", 'AGENT_CREDS_FILEID = "a" + "b"\n', "ERR"), ("hong.py", "def (\n", "ERR")):
            f = pathlib.Path(td, ten); f.write_text(src, encoding="utf-8")
            try: assert aci.doc_mac_dinh(f) == mong, ten
            except aci.LoiCauHinhId: assert mong == "ERR", ten
    assert aci.chon_fileid({}, _FID_A) == _FID_A and aci.chon_fileid({"TL_AGENT_CREDS_FILEID": _FID_B}, "bad!") == _FID_B
    assert aci.chon_fileid({}, "a" * 10) == "a" * 10 and aci.chon_fileid({}, "Z" * 128) == "Z" * 128
    for bad in ("", " ", f"{_FID_A} ", f"{_FID_A}\n", "é" * 12, "abc/defghij", "abc&confirm=0", "../abcdefgh", "a" * 9, "a" * 129):
        try: aci.chon_fileid({"TL_AGENT_CREDS_FILEID": bad}, _FID_A); raise AssertionError(f"nhan override sai: {bad!r}")
        except aci.LoiCauHinhId as e: assert not bad.strip() or bad not in str(e)
    try: aci.chon_fileid({}, "bad"); raise AssertionError("nhan mac dinh sai")
    except aci.LoiCauHinhId: pass
    u = urlparse(aci.dung_url_tai(_FID_A))
    assert (u.scheme, u.netloc, u.path, parse_qs(u.query)) == ("https", "drive.usercontent.google.com", "/download", {"id": [_FID_A], "export": ["download"], "confirm": ["t"]})


def _ca_b5(tg, st):
    with tempfile.TemporaryDirectory() as td, mock.patch.dict(globals(), {"_AGY": str(pathlib.Path(td, "agy.exe" if os.name == "nt" else "agy"))}):
        agy, khac, mat, d_agy = pathlib.Path(_AGY), pathlib.Path(td, "khac.exe" if os.name == "nt" else "khac"), pathlib.Path(td, "mat", "agy.exe" if os.name == "nt" else "agy"), pathlib.Path(td, "d", "agy.exe" if os.name == "nt" else "agy"); agy.write_bytes(b""); khac.write_bytes(b""); d_agy.mkdir(parents=True)
        for bad_lenh, cl in ((["--", _AGY, "--settings", _SET, "models"], True), (["--", _AGY, "models"], False),
                             (["--", "agy", "--settings", _SET, "models"], False), (["--", "rel/agy", "--settings", _SET, "models"], False),
                             (["--", _AGY, "--settings", '{"modelProvider": "gemini"}', "models"], False),
                             (["--", _AGY, "--settings", _SET, "prompt"], False), (["--", _AGY, "--settings", _SET, "models", "x"], False)):
            rc, bn, lines, _, tai, con = _chay_gem(tg, st, lenh=bad_lenh, claude=cl)
            assert rc == 2 and len(lines) == 1 and bn["buoc"] == "cu_phap" and not tai and not con
        for nhan, p_bad in (("agy_ten", khac), ("agy_mat", mat), ("agy_dir", d_agy)):
            rc, bn, lines, _, tai, con = _chay_gem(tg, st, lenh=["--", str(p_bad), "--settings", _SET, "models"])
            assert rc == 2 and len(lines) == 1 and bn["buoc"] == "cu_phap" and not tai and not con, nhan
        for hs in ("", "a\nb\n", _hs() + _hs(), '{"version":1}\n',
                   '{"version":1,"ma_luot":"%s","ma_luot":"%s","muc_dich":"models","remaining_ms":500}\n' % (_MA, _MA),
                   _hs(version=True), _hs(remaining_ms=0), _hs(remaining_ms=90001), _hs(remaining_ms=True), _hs(muc_dich="exec"), "x" * 5000):
            rc, bn, lines, _, tai, con = _chay_gem(tg, st, stdin=hs)
            assert rc == 2 and len(lines) == 1 and bn["buoc"] == "handshake" and bn["ma_luot"] is None and not tai and not con
        ev = threading.Event()
        try:
            with mock.patch.object(tg, "_GEMINI_HANDSHAKE_TIMEOUT", 0.1):
                rc, bn, _, _, tai, con = _chay_gem(tg, st, stdin=_HangStream(ev))
            assert rc == 2 and bn["buoc"] == "handshake" and not tai and not con
        finally: ev.set()
        rc, bn, _, err, tai, con = _chay_gem(tg, st, env={"TL_MASTER_KEY": None, "TL_AGENT_CREDS_FILEID": "bad!"})
        assert rc == 4 and bn["trang_thai"] == "CHUA_XAC_THUC" and not tai and not con and "bad!" not in err
        for env, fm in (({"TL_AGENT_CREDS_FILEID": "bad&confirm=0"}, _SENT), ({"TL_AGENT_CREDS_FILEID": None}, "bad"), ({"TL_AGENT_CREDS_FILEID": None}, None)):
            rc, bn, _, err, tai, con = _chay_gem(tg, st, env=env, fid_mac=fm)
            assert rc == 2 and bn["buoc"] == "cau_hinh" and not tai and not con and "bad&confirm=0" not in err
        _b = lambda **d: st.encrypt(json.dumps(d).encode(), _MK)  # noqa: E731
        bad_blob = _b(schema=1, claude_oauth_token=_SEC_CL)
        for kw, mong_b in (({"curl": lambda f, t: None}, "tai"), ({"blob": b"corrupt"}, "giai_ma"),
                           ({"blob": bad_blob}, "thieu_khoa"), ({"blob": _b(schema=1, antigravity_api_key=" ")}, "thieu_khoa"),
                           ({"blob": _b(schema=2, antigravity_api_key=_SEC_NEW)}, "giai_ma"),
                           ({"blob": _b(schema=True, antigravity_api_key=_SEC_NEW)}, "giai_ma"),
                           ({"env": {"TL_MASTER_KEY": "wrong-key-1234567890"}}, "giai_ma")):
            rc, bn, _, err, _, con = _chay_gem(tg, st, **kw)
            assert rc == 4 and bn["buoc"] == mong_b and not con and _SEC_NEW not in err and _SEC_CL not in err
        rc, bn, _, err, tai, con = _chay_gem(tg, st, env={"TL_AGENT_CREDS_FILEID": _FID_B}, fid_mac="bad!")
        assert rc == 0 and tai[0][0] == _FID_B and 0 < tai[0][1] <= 5.0 and len(con) == 1
        assert bn == {"version": 1, "ma_luot": _MA, "buoc": "cli", "trang_thai": "CO_CREDENTIAL", "da_chay_cli": True, "rc_cli": 0, "co_stdout": True}
        env_c = con[0][1]["env"]
        assert env_c.get("GEMINI_API_KEY") == _SEC_NEW and con[0][1]["stdin"] == subprocess.DEVNULL and not con[0][1]["shell"]
        assert all(k.upper() not in {"GOOGLE_API_KEY", "TL_GEMINI_API_KEY", "TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID", "CLAUDE_CODE_OAUTH_TOKEN", "TL_TOKEN"} for k in env_c)
        assert all(s not in err + json.dumps(bn) for s in (_SEC_NEW, _SEC_OLD, _SEC_CL, _MK, _FID_B))
        for fn, m_rc, m_b, m_tt, m_out in (
            (lambda a, **k: _FakeProc(0, b"  \n", b""), 0, "cli", "KHONG_DO_DUOC", False),
            (lambda a, **k: _FakeProc(0, b"", b"err"), 0, "cli", "KHONG_DO_DUOC", False),
            (lambda a, **k: _FakeProc(4, b"x", b""), 4, "cli", "KHONG_DO_DUOC", True),
            (lambda a, **k: _FakeProc(1, b"x", b""), 1, "cli", "KHONG_DO_DUOC", True),
            (lambda a, **k: (_ for _ in ()).throw(PermissionError()), 126, "khoi_chay", "KHONG_DO_DUOC", False),
            (lambda a, **k: (_ for _ in ()).throw(FileNotFoundError()), 127, "khoi_chay", "THIEU", False)):
            rc, bn, _, _, _, _ = _chay_gem(tg, st, popen=fn)
            assert (rc, bn["buoc"], bn["trang_thai"], bn["co_stdout"]) == (m_rc, m_b, m_tt, m_out) and bn["trang_thai"] in _A3
        for ret in (b"x", None):
            rc, bn, _, _, _, con = _chay_gem(tg, st, stdin=_hs(remaining_ms=80), curl=lambda f, t, _r=ret: (time.sleep(0.15), _r)[1])
            assert rc == 124 and bn["buoc"] == "timeout" and not bn["da_chay_cli"] and not con
        seen = []
        class _Resp(io.BytesIO):
            def __enter__(self): return self
            def __exit__(self, *a): pass
        with mock.patch("urllib.request.urlopen", lambda u, timeout=0: (seen.append(u), _Resp(b"ok"))[1]):
            assert tg._public_curl_bytes(_FID_A) == b"ok"
        assert parse_qs(urlparse(seen[0]).query) == {"id": [_FID_A], "export": ["download"], "confirm": ["t"]}
        t_rc, t_bn, _, _, _, _ = _chay_gem(tg, st, stdin=_hs(remaining_ms=2000),
                                           popen=lambda a, **k: _REAL_POPEN([sys.executable, "-c", "import time; time.sleep(30)"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
        assert t_rc == 124 and t_bn["buoc"] == "timeout" and t_bn["da_chay_cli"] and t_bn["rc_cli"] is None
        ra_c, err_c, c_con = io.StringIO(), io.StringIO(), []
        with mock.patch.dict(os.environ, {"TL_MASTER_KEY": _MK, "TL_AGENT_CREDS_FILEID": "AC1000"}, clear=True), \
                mock.patch.object(tg, "_public_curl_bytes", lambda fid, timeout=120.0: st.encrypt(json.dumps({"schema": 1, "claude_oauth_token": _SEC_CL}).encode(), _MK)), \
                mock.patch("shutil.which", lambda x: "/cl"), mock.patch("subprocess.run", lambda a, env=None, **k: (c_con.append(env), _FakeProc(0))[1]), \
                contextlib.redirect_stdout(ra_c), contextlib.redirect_stderr(err_c):
            rc_c = tg.cmd_agent_creds_exec(argparse.Namespace(claude=True, gemini=False, lenh=["--", "cl"]))
        assert rc_c == 0 and ra_c.getvalue() == "" and c_con[0]["CLAUDE_CODE_OAUTH_TOKEN"] == _SEC_CL


def _run_mutants(tl_mod, tg, st, aci):
    src_gws, src_aci = pathlib.Path(tg.__file__).read_text(encoding="utf-8"), pathlib.Path(aci.__file__).read_text(encoding="utf-8")
    for ten, dich, neo, thay in (
        ("b2_bo_kiem_mau", "aci", "return type(gia_tri) is str and gia_tri.isascii() and bool(_FILEID_RE.fullmatch(gia_tri))", "return type(gia_tri) is str"),
        ("b2_or_mac_dinh", "aci", "if BIEN_FILEID in env:  # type: ignore[operator]", "if env.get(BIEN_FILEID):"),
        ("b2_bo_qua_override", "aci", "if BIEN_FILEID in env:  # type: ignore[operator]", "if False:"),
        ("b2_url_noi_them", "aci", "'confirm': 't'}", "'confirm': 't', 'x': '1'}"),
        ("b5_ghep_claude", "gws", 'getattr(a, "claude", False) or ', ""),
        ("b5_khong_loc_env", "gws", "env = {k: v for k, v in os.environ.items() if k.upper() in _GEMINI_ENV_GIU}", "env = dict(os.environ)"),
        ("b5_dung_duoc", "gws", 'tt = "CO_CREDENTIAL" if rc_cli == 0 and co_out[0] else "KHONG_DO_DUOC"', 'tt = "DUNG_DUOC" if rc_cli == 0 and co_out[0] else "KHONG_DO_DUOC"'),
        ("b5_bo_han_sau_tai", "gws", '    if han - _t.monotonic() <= 0:\n        return _ket(124, ma_luot, "timeout", "KHONG_DO_DUOC", "✗ hết hạn khi tải gói.")', "    pass"),
        ("b5_bo_kiem_ten_agy", "gws", "return duong_ok and ten_ok and Path(p).is_file()", "return duong_ok and Path(p).is_file()"),
        ("b5_bo_kiem_ton_tai_agy", "gws", "return duong_ok and ten_ok and Path(p).is_file()", "return duong_ok and ten_ok"),
    ):
        s = src_aci if dich == "aci" else src_gws
        assert s.count(neo) == 1, f"mutant {ten}: neo={s.count(neo)}"
        mod = types.ModuleType(f"_mut_{ten}"); mod.__file__ = aci.__file__ if dich == "aci" else tg.__file__
        exec(compile(s.replace(neo, thay, 1), f"<mut:{ten}>", "exec"), mod.__dict__)
        try:
            _ca_b2(mod, pathlib.Path(tg.__file__)) if dich == "aci" else (mod.bind(tl_mod), _ca_b5(mod, st))
        except (AssertionError, getattr(mod, "LoiCauHinhId", AssertionError)): continue
        raise AssertionError(f"mutant song sot: {ten}")


def run(tl_module):
    tg = tl_module._imp("tl_gws"); tg.bind(tl_module); st = tl_module._imp("gws_cred_store")
    from tl_core import agent_creds_id as aci
    try:
        _ca_b2(aci, pathlib.Path(tg.__file__)); _ca_b5(tg, st); _run_mutants(tl_module, tg, st, aci)
    except Exception as exc:  # noqa: BLE001
        print(f"[{TEST_ID}] ĐỎ: {exc!r}", file=sys.stderr)
        return False
    return True

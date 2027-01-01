#!/usr/bin/env python3
"""#1808 Đơn vị 3c: test ngoại tuyến và đột biến cho hợp đồng `launcher.py run` (Antigravity)."""
import argparse, contextlib, hashlib, io, os, subprocess, sys, tempfile, types
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"): _s.reconfigure(encoding="utf-8", errors="backslashreplace")

TEP = Path(__file__).resolve().with_name("launcher.py")
NGUON = TEP.read_text(encoding="utf-8")


class LoiCa(AssertionError): pass


def _chot(dk, ten, msg):
    if not dk: raise LoiCa(f"{ten}: {msg}")


def _tao_san(nguon, td):
    root = Path(td); dev = root / ".claude" / "dev"; dev.mkdir(parents=True)
    route = dev / "agy_route.py"; route.write_text("# stub agy_route\n", encoding="utf-8")
    route_sha = hashlib.sha256(route.read_bytes()).hexdigest()
    m = types.ModuleType("launcher_3c_thu"); m.__file__ = str(dev / "launcher.py")
    exec(compile(nguon, m.__file__, "exec"), vars(m))
    ws = root / "ws"; ws.mkdir(); rr = root / "runs"; rr.mkdir()
    fake = root / "fake"; fake.mkdir()
    fake_route = fake / "agy_route.py"; fake_route.write_text("# fake route\n", encoding="utf-8")
    return m, root, ws, rr, route, route_sha, fake_route


def _ns(ws, rr, lenh, agent=None):
    return argparse.Namespace(
        workspace=str(ws), run_root=str(rr), name="t3c", lenh=list(lenh),
        agent=None if agent is None else list(agent),
        expected_repo=None, expected_root_commit=None, expected_head="",
        expected_ref="", require_clean=False, prompt_file=None,
        expected_prompt_sha256=None, deadline_utc=None, json=True,
        attempt_state=None, resume_checkpoint=None, expected_checkpoint_sha256=None,
        void_reason=None, giu_ban_chup=False, chup_workspace=False, bo_qua_probe=None,
    )


def _chay_lenh_run_gia(m, ws, rr, lenh, agent=None, ws_chot=None, vet=None):   # vet: nơi ca đọc số lần khi lượt bị chặn
    so_ghi, dem = {}, {"chot": 0, "phong": 0, "ghi": 0} if vet is None else vet
    m.chay_cac_chot = lambda a: (dem.__setitem__("chot", dem["chot"] + 1) or {
        "workspace": str(ws_chot or ws), "head": "0" * 40, "ref": "main", "deadline_utc": None, "prompt_sha256": None,
    })
    m._kiem_checkpoint = lambda a, kq: None
    m._dinh_danh_van_chuyen = lambda l, ag, cwd: {
        "provider": "local_process", "execution_surface": "subprocess", "transport": "machine",
        "transport_sha256": "a" * 64, "thuc_thi_duong_dan": sys.executable, "thuc_thi_ly_do": None,
    }
    m.chay_cac_probe = lambda *a, **k: ({"workspace": {"trang_thai": "DAT", "chi_tiet": "ok"}}, None)
    m._ghi_so = lambda thu_muc, ban_ghi, khoa_ky=None: (dem.__setitem__("ghi", dem["ghi"] + 1), so_ghi.update(ban_ghi))
    m._doc_so = lambda thu_muc: {}
    m._cho_cay_chet_truoc_bam = lambda *a, **k: True
    m._khoa_danh_tinh = lambda pid: "k"
    m._nhot_job_roi_tiep_tuc = lambda p: None   # #1813: con gia khong co handle Windows de tiep tuc
    m._la_codex = lambda qd: False
    m._cho_snapshot_hoac_chan = lambda: False
    m._cap_id = lambda r: ((r / "sid-1").mkdir(parents=True, exist_ok=True) or ("rid-1", "sid-1"))
    class _P:
        pid = 999
        def wait(self, timeout=None): return 0
        def poll(self): return 0
    m._phong = lambda *a, **k: (dem.__setitem__("phong", dem["phong"] + 1) or _P())
    with contextlib.redirect_stdout(io.StringIO()):
        rc = m.lenh_run(_ns(ws, rr, lenh, agent=agent))
    return rc, so_ghi, dem


def _doi_chan(fn, ten, nhan):
    try: fn()
    except Exception as e:
        if getattr(e, "ma", None) == 2: return
        raise LoiCa(f"{ten}/{nhan}: sai ngoai le {type(e).__name__}: {e}")
    raise LoiCa(f"{ten}/{nhan}: khong bi chan")


def _cho(fn, ten, nhan):   # khuon dung bi chan oan => LoiCa (de dot bien bi giet, khong vo test)
    try: return fn()
    except Exception as e: raise LoiCa(f"{ten}/{nhan}: chan oan {type(e).__name__}: {e}") from None


def t01_chap_nhan_khuon_chuan_va_khong_bia_model(nguon, td):
    m, _, ws, rr, route, route_sha, _ = _tao_san(nguon, td)
    rc, so, dem = _chay_lenh_run_gia(m, ws, rr, [sys.executable, str(route), "exec", "--", "-p", "hi"])
    _chot(rc == 0 and dem["phong"] == 1, "t01", f"rc={rc} dem={dem}")
    _chot(so.get("agent_suy_ra") == "agy" and so.get("provider") == "google_antigravity", "t01", f"so={so}")
    _chot(so.get("execution_surface") == "antigravity" and so.get("transport") == "machine/local", "t01", f"so={so}")
    _chot(so.get("launcher_trung_gian") == ".claude/dev/agy_route.py" and so.get("agy_route_sha256") == route_sha, "t01", "sha lech")
    _chot(so.get("agy_provider") == "google" and so.get("agy_kenh") == "sub", "t01", f"kenh={so.get('agy_kenh')}")
    _chot(so.get("agy_model_khai_bao") is None and so.get("agy_ho_model_khai_bao") is None, "t01", f"bia model: {so}")
    _chot(so.get("agy_model_nguon") == "khong_co", "t01", f"nguon={so.get('agy_model_nguon')}")


def t02_metadata_model_va_co_hop_le(nguon, td):
    m, root, _, _, route, _, _ = _tao_san(nguon, td)
    ca = (
        (["python", "-Bu", "-X", "utf8", str(route), "exec", "--thu-tu", "sub", "--", "--model", "gemini-2.5-pro", "-p", "hi"], "gemini-2.5-pro", "gemini"),
        (["python3", "-W", "ignore", str(route), "exec", "--thu-tu=sub", "--", "--model=claude-sonnet-4-6", "-p", "hi"], "claude-sonnet-4-6", "claude"),
        (["py", "-3", str(route), "exec", "--", "--model", "gpt-5", "-p", "hi"], "gpt-5", "gpt"),
        (["python", ".claude/dev/agy_route.py", "exec", "--", "--model", "custom-xyz", "-p", "hi"], "custom-xyz", None),
        (["python", "-Wignore", "-BP", "--check-hash-based-pycs", "always", str(route), "exec", "--", "--model", "gemini-x", "-p", "sua agy_route.py"], "gemini-x", "gemini"),
        (["python", "--check-hash-based-pycs=always", str(route), "exec", "--", "--model", "o3", "-p", "hi"], "o3", "gpt"),
    )
    for lenh, mod, ho in ca:
        meta = _cho(lambda l=lenh: m._kiem_lenh_agy_run(l, None, str(root)), "t02", str(lenh))
        _chot(isinstance(meta, dict), "t02", f"{lenh}: None")
        _chot(meta["agy_model_khai_bao"] == mod and meta["agy_ho_model_khai_bao"] == ho, "t02", f"{lenh}: {meta}")
        _chot(meta["agy_model_nguon"] == "khai_bao_cli", "t02", f"{lenh}: {meta}")


def t03_chan_agy_tran_va_duong_dan(nguon, td):
    m, root, _, _, _, _, _ = _tao_san(nguon, td)
    cac = (["agy"], ["agy", "-p", "hi"], ["AGY.EXE", "-p", "hi"], ["agy.cmd", "-p", "hi"],
           ["/usr/local/bin/agy", "-p", "hi"], [r"C:\fake\agy.exe", "-p", "hi"], [r"C:\fake\agy.cmd"],
           # F5: lenh boc / vo shell / trinh chay goi dung truoc `agy`
           ["timeout", "600", "agy", "-p", "hi"], ["nohup", "agy", "-p", "hi"], ["nice", "-n", "5", "/opt/agy", "-p", "hi"],
           ["setsid", "--", "agy", "-p", "hi"], ["npx", "agy", "-p", "hi"], ["env", "A=1", "agy"], ["cmd", "/c", r"C:\fake\agy.cmd"],
           ["//bin/agy", "-p", "hi"], ["C:agy.exe", "-p", "hi"], ["timeout", "9", "//bin/agy/"],   # F4: UNC gia, o dia khong gach
           ["C:\\fake\\agy.exe\\.", "-p", "hi"], [r"C:\fake\agy.exe ", "-p", "hi"], [r"C:\fake\agy.exe.", "-p", "hi"],   # F4: Windows van chay
           ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--", "agy", "-p", "hi"])
    for lenh in cac:
        for ag in (None, "khong", "claude", "codex"):
            _doi_chan(lambda l=lenh, a=ag: m._kiem_lenh_agy_run(l, a, str(root)), "t03", f"{lenh}/{ag}")
    for ten in ("claude", "codex", "bash"):
        for dang in (f"C:\\x\\{ten}.exe\\.", f"{ten}.exe ", f"{ten}.exe.", f"//bin/{ten}"):
            _chot(m._ten_lenh_chuan(dang) == ten, "t03", f"ten chuan cua {dang!r}: {m._ten_lenh_chuan(dang)!r}")


def t04_chan_agy_route_sai_khuon(nguon, td):
    m, root, _, _, route, _, fake_route = _tao_san(nguon, td)
    alias = root / "alias.py"; os.link(route, alias)   # hardlink: ten khac, cung tep thuc
    cac_sai = (
        [str(route), "exec", "--", "-p", "hi"],
        ["python", "-i", str(route), "order"], ["python", "--", str(route), "order"], ["pythonw", str(route), "order"],
        ["pythonw.exe", str(route), "exec", "--", "-p", "hi"], ["python3.13t", str(route), "order"],
        ["py", "-V:3.12", str(route), "order"], ["py", "-3.12-arm64", str(route), "order"], ["python", "-i", "-m", "agy_route", "order"],
        ["cmd", "/c", "python", str(route), "order"], ["bash", "-c", "python .claude/dev/agy_route.py order"],
        ["python", "-c", "import runpy; runpy.run_path('.claude/dev/agy_route.py')"],
        ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--", "python", str(route), "order"],
        ["python", "-X", "agy_route.py", str(route), "exec", "--", "-p", "hi"],
        ["python", str(alias), "order"], ["python", "-i", str(alias), "exec", "--", "-p", "hi"],
        ["python", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "-Bu", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "-X", "utf8", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "-Wignore", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "-BP", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "--check-hash-based-pycs", "always", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "--check-hash-based-pycs=always", str(fake_route), "exec", "--", "-p", "hi"],
        ["py", "-3-64", str(fake_route), "exec", "--", "-p", "hi"],
        ["python", "-Pm", "agy_route", "exec", "--", "-p", "hi"],
        ["python", "fake/agy_route.py", "exec", "--", "-p", "hi"],
        ["python", "-m", ".claude.dev.agy_route", "exec", "--", "-p", "hi"],
        ["python", "-magy_route", "exec", "--", "-p", "hi"],
        ["python", "-Bm", "agy_route", "exec", "--", "-p", "hi"],
        ["python", str(route)], ["python", str(route), "order"], ["python", str(route), "order", "sub"],
        ["python", str(route), "order", "--", "-p", "hi"], ["python", str(route), "--", "-p", "hi"],
        ["python", str(route), "--thu-tu", "sub", "--", "-p", "hi"],
        ["python", str(route), "exec"], ["python", str(route), "exec", "-p", "hi"], ["python", str(route), "exec", "--"],
        ["python", str(route), "exec", "--thu-tu", "api", "--", "-p", "hi"],
        ["python", str(route), "exec", "--thu-tu=api", "--", "-p", "hi"],
        ["python", str(route), "exec", "--", "--settings", "{}", "-p", "hi"],
        ["python", str(route), "exec", "--", "--", "--settings", "{}", "-p", "hi"],
        ["python", str(route), "exec", "--", "--provider=gemini", "-p", "hi"],
        ["python", str(route), "exec", "--", "--model-provider", "gemini", "-p", "hi"],
        ["python", str(route), "exec", "--", "--api-key", "k", "-p", "hi"],
        ["python", str(route), "exec", "--", "--model", "a", "--model", "b", "-p", "hi"],
        ["python", str(route), "exec", "--", "--model", "--settings", "-p", "hi"],
    )
    for lenh in cac_sai:
        _doi_chan(lambda l=lenh: m._kiem_lenh_agy_run(l, None, str(root)), "t04", str(lenh))
    for ag in ("khong", "claude", "codex"):
        _doi_chan(lambda a=ag: m._kiem_lenh_agy_run(["python", str(route), "exec", "--", "-p", "hi"], a, str(root)), "t04", f"agent={ag}")


def t05_chan_tl_gemini_giu_claude(nguon, td):
    m, root, _, _, _, _, _ = _tao_san(nguon, td)
    cam = (
        ["python", "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "agy", "models"],
        ["python", "-X", "utf8", "-Bu", "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "x"],
        ["python", "-BP", "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "x"],
        ["python", "scripts/tl.py", "--profile", "vbqppl", "agent-creds-exec", "--gemini", "--", "x"],
        ["python", "/other/tl.py", "agent-creds-exec", "--gemini=1", "--", "x"],
        ["python", "-m", "scripts.tl", "agent-creds-exec", "--gemini", "--", "x"],
        ["python", "-Bmscripts.tl", "agent-creds-exec", "--gemini", "--", "x"],
        ["tl.py", "agent-creds-exec", "--gemini", "--", "x"],
        ["python", "scripts/tl.py", "agent-creds-exec", "--g", "--", "agy", "models"],
        ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--gem", "--", "x"], ["tl", "agent-creds-exec", "--gemin", "--", "x"],
        # F5: trinh thong dich/co Python/lenh boc khong nam trong danh sach da biet
        *([*dau, "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "x"] for dau in (
            ["python", "-i"], ["python", "--"], ["pythonw"], ["python3.13t"], ["py", "-V:3.12"], ["py", "-3.12-arm64"],
            ["uv", "run"], ["timeout", "90", "python"], ["nohup", "python3"])),
        ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--", "python", "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "x"],
    )
    for lenh in cam:
        for ag in (None, "khong", "claude", "codex"):
            _doi_chan(lambda l=lenh, a=ag: m._kiem_lenh_agy_run(l, a, str(root)), "t05", f"{lenh}/{ag}")
    cho = (
        ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--", "x"],
        ["python", "scripts/tl.py", "agent-creds-exec", "--claude", "--", "x", "--gemini"],
        ["python", "scripts/tl.py", "doctor", "--offline"], ["git", "log", "--", ".agy", "agy-ghim"],
    )
    for lenh in cho:
        kq = _cho(lambda l=lenh: m._kiem_lenh_agy_run(l, None, str(root)), "t05", str(lenh))
        _chot(kq is None, "t05", f"chan oan: {lenh}")


def t06_python_binh_thuong_khong_chan_oan(nguon, td):
    m, root, ws, rr, _, _, _ = _tao_san(nguon, td)
    bt = (
        [sys.executable, "-c", "print(1)"], [sys.executable, "-m", "unittest"],
        [sys.executable, "scripts/other.py", "--model", "gemini-2.5-pro"],
        ["py", "-3", "scripts/other.py"],
        [sys.executable, "-m", "pytest", ".claude/dev/agy_route_test.py"],
    )
    for lenh in bt:
        _chot(m._kiem_lenh_agy_run(lenh, None, str(root)) is None, "t06", f"chan oan: {lenh}")
    rc, so, _ = _chay_lenh_run_gia(m, ws, rr, [sys.executable, "-c", "pass"])
    _chot(rc == 0 and so.get("provider") == "local_process" and so.get("agent_suy_ra") == "khong", "t06", f"suy sai: {so}")
    _chot("agy_kenh" not in so and "agy_provider" not in so, "t06", f"gan thua agy_*: {so}")


def t07_lenh_run_tu_choi_khong_sinh_tien_trinh(nguon, td):
    m, _, ws, rr, route, _, fake_route = _tao_san(nguon, td)
    goi_popen, goc_popen = [], subprocess.Popen
    subprocess.Popen = lambda *a, **k: goi_popen.append(a)
    try:
        ds = (
            (["agy", "-p", "hi"], None), ([r"C:\fake\agy.exe", "-p", "hi"], ["khong"]),
            ([sys.executable, str(fake_route), "exec", "--", "-p", "hi"], None),
            ([sys.executable, str(route), "order"], None),
            ([sys.executable, "scripts/tl.py", "agent-creds-exec", "--gemini", "--", "x"], None),
            ([sys.executable, str(route), "exec", "--", "-p", "hi"], ["antigravity"]),
            (["agy", "-p", "hi"], ["agy"]), (["agy", "-p", "hi"], ["khac"]),
        )
        for lenh, ag in ds:
            _doi_chan(lambda l=lenh, a=ag: _chay_lenh_run_gia(m, ws, rr, l, agent=a), "t07", f"{lenh}/{ag}")
        _chot(not goi_popen, "t07", f"co tien trinh con: {goi_popen}")
    finally:
        subprocess.Popen = goc_popen


def t08_resolve_theo_workspace_cua_con(nguon, td):
    m, root, ws, rr, _, _, _ = _tao_san(nguon, td)   # dung o thu muc con `ws`; con chay o goc kho
    rc, so, _ = _cho(lambda: _chay_lenh_run_gia(m, ws, rr, [sys.executable, ".claude/dev/agy_route.py", "exec", "--", "-p", "hi"], ws_chot=root), "t08", "goc")
    _chot(rc == 0 and so.get("agy_kenh") == "sub", "t08", f"so={so}")


def _san_ds(nguon, td):   # hai bản công cụ: của kho chứa launcher (`root`) và của workspace (`ws`)
    m, root, ws, rr, *_ = _tao_san(nguon, td)
    cu = []
    for goc in (root, ws):
        tep = goc / "ops" / "deepseek_ban_va.py"; tep.parent.mkdir(); tep.write_text("# stub\n", encoding="utf-8"); cu.append(str(tep))
    return m, root, ws, rr, cu


_BA_DS = ("deepseek", "api_ban_va", "machine", "deepseek")
_BA_KHONG = ("local_process", "subprocess", "machine", "khong")


def _bon(so): return tuple(so.get(k) for k in ("provider", "execution_surface", "transport", "agent_suy_ra"))


def t09_goi_deepseek_ghi_dung_danh_tinh(nguon, td):
    m, _, ws, rr, (cua_kho, cua_ws) = _san_ds(nguon, td)
    for dau, ag in ((["python3", "-B", "ops/deepseek_ban_va.py"], ["khong"]), ([sys.executable, cua_ws], None),
                    (["py", "-3", "-X", "utf8", cua_kho], None), ([r"C:\Py\python.exe", cua_kho], [" khong "])):
        lenh = [*dau, "goi", "--lease", "origin/x:ops/leases/x.yaml", "--model", "m"]
        rc, so, dem = _cho(lambda l=lenh, a=ag: _chay_lenh_run_gia(m, ws, rr, l, agent=a), "t09", str(lenh))
        _chot(rc == 0 and dem["phong"] == 1 and _bon(so) == _BA_DS, "t09", f"{lenh}: rc={rc} {_bon(so)}")
        _chot(so.get("agent_da_khai") == (ag and "khong"), "t09", f"{lenh}: agent_da_khai={so.get('agent_da_khai')!r}")
    con = ws / "con"; con.mkdir()   # `--workspace` là thư mục con; tiến trình con chạy ở gốc kho đã chốt (như t08)
    rc, so, _ = _cho(lambda: _chay_lenh_run_gia(m, con, rr, [sys.executable, "ops/deepseek_ban_va.py", "goi"], ws_chot=ws), "t09", "goc")
    _chot(rc == 0 and _bon(so) == _BA_DS, "t09", f"goc: {_bon(so)}")


def t10_ngoai_khuon_goi_deepseek_giu_nhu_cu(nguon, td):
    m, root, ws, rr, (cua_kho, cua_ws) = _san_ds(nguon, td)
    la = root / "fake" / "deepseek_ban_va.py"; la.write_text("# khac\n", encoding="utf-8")
    for lenh in ([sys.executable, cua_ws, "ap"], [sys.executable, cua_ws, "kiem"], [sys.executable, cua_ws], [sys.executable, cua_ws, "--goc", "x", "goi"],
                 [sys.executable, str(la), "goi"], [sys.executable, "ops/khong_co.py", "goi"], [sys.executable, "-m", "ops.deepseek_ban_va", "goi"],
                 [sys.executable], ["git", "grep", "goi", cua_kho], [cua_ws, "goi"], ["bash", "-c", "python ops/deepseek_ban_va.py goi"]):
        rc, so, dem = _cho(lambda l=lenh: _chay_lenh_run_gia(m, ws, rr, l, agent=["khong"]), "t10", str(lenh))
        _chot(rc == 0 and dem["phong"] == 1 and _bon(so) == _BA_KHONG, "t10", f"{lenh}: rc={rc} {_bon(so)}")


def t11_goi_deepseek_khai_agent_khac_bi_chan(nguon, td):
    m, _, ws, rr, (_, cua_ws) = _san_ds(nguon, td)
    vet = {"chot": 0, "phong": 0, "ghi": 0}
    cu = os.environ.pop("ANTHROPIC_BASE_URL", None)   # chốt #1774 cũng trả mã 2: gỡ biến để chỉ còn chốt của M3
    try:
        for ag in ("claude", "codex"):
            try: _chay_lenh_run_gia(m, ws, rr, [sys.executable, cua_ws, "goi"], agent=[ag], vet=vet)
            except Exception as e: _chot(getattr(e, "ma", None) == 2 and "luot DeepSeek" in str(e), "t11", f"{ag}: {type(e).__name__}: {e}")
            else: raise LoiCa(f"t11/{ag}: khong bi chan")
    finally:
        if cu is not None: os.environ["ANTHROPIC_BASE_URL"] = cu
    _chot(vet == {"chot": 2, "phong": 0, "ghi": 0} and not list(rr.iterdir()), "t11", f"da ghi so hoac sinh con: {vet}")



CAC_CA = (
    t01_chap_nhan_khuon_chuan_va_khong_bia_model, t02_metadata_model_va_co_hop_le,
    t03_chan_agy_tran_va_duong_dan, t04_chan_agy_route_sai_khuon,
    t05_chan_tl_gemini_giu_claude, t06_python_binh_thuong_khong_chan_oan,
    t07_lenh_run_tu_choi_khong_sinh_tien_trinh, t08_resolve_theo_workspace_cua_con,
    t09_goi_deepseek_ghi_dung_danh_tinh, t10_ngoai_khuon_goi_deepseek_giu_nhu_cu, t11_goi_deepseek_khai_agent_khac_bi_chan,
)

DOT_BIEN = (
    ("bo_chan_agy_tran", 'if any(_ten_lenh_chuan(tk) == "agy" for tk in ds):', "if False:", t03_chan_agy_tran_va_duong_dan),
    ("chi_chan_agy_dau_lenh", 'if any(_ten_lenh_chuan(tk) == "agy" for tk in ds):',
     'if any(_ten_lenh_chuan(tk) == "agy" for tk in ds[:1]):', t03_chan_agy_tran_va_duong_dan),
    ("tach_ten_giu_duoi_cham", r'str(lenh0).rstrip("\\/. ")', r'str(lenh0).rstrip("\\/")', t03_chan_agy_tran_va_duong_dan),
    ("tach_ten_kieu_unc", r're.split(r"[\\/]|^[A-Za-z]:", str(lenh0).rstrip("\\/. "))[-1].casefold()',
     '__import__("pathlib").PureWindowsPath(str(lenh0)).name.casefold()', t03_chan_agy_tran_va_duong_dan),
    ("tach_ten_theo_nen", r're.split(r"[\\/]|^[A-Za-z]:", str(lenh0).rstrip("\\/. "))[-1].casefold()', 'str(lenh0).rsplit("/", 1)[-1].casefold()',
     t03_chan_agy_tran_va_duong_dan),
    ("bo_chan_script_khong_phai_route", "if nhac[0] < i or not _la_route(sc):", "if nhac[0] < i:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_nhac_truoc_script", "if nhac[0] < i or not _la_route(sc):", "if not _la_route(sc):", t04_chan_agy_route_sai_khuon),
    ("bo_nhac_theo_ten", "if _ROUTE_TEN_RE.search(tk) or _la_route(tk)]", "if _la_route(tk)]", t04_chan_agy_route_sai_khuon),
    ("bo_nhac_theo_duong_thuc", "if _ROUTE_TEN_RE.search(tk) or _la_route(tk)]", "if _ROUTE_TEN_RE.search(tk)]", t04_chan_agy_route_sai_khuon),
    ("chi_quet_toi_script", "for k, tk in enumerate(ds) if", "for k, tk in enumerate(ds[:i + 1]) if", t04_chan_agy_route_sai_khuon),
    ("resolve_theo_hint_khong_theo_con", 'agy_meta = _kiem_lenh_agy_run(a.lenh, agent, kq["workspace"])',
     "agy_meta = _kiem_lenh_agy_run(a.lenh, agent, a.workspace)", t08_resolve_theo_workspace_cua_con),
    ("bo_chan_thieu_exec", 'if not sau or sau[0] != "exec":', "if False:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_thieu_sep", 'if j >= len(sau) or sau[j] != "--" or j + 1 >= len(sau):', "if False:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_thu_tu_api", 'if j + 1 >= len(sau) or sau[j + 1] != "sub":', "if False:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_thu_tu_bang", 'if tk.split("=", 1)[1] != "sub":', "if False:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_co_cam_agy", 'if ten_co in _AGY_CO_CAM:', "if False:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_co_cam_sau_sep", 'if not sau_sep and x == "--":\n            sau_sep, k = True, k + 1\n            continue',
     'if not sau_sep and x == "--":\n            break', t04_chan_agy_route_sai_khuon),
    ("bo_chan_co_py_dai", 'if fl in _PY_CO_DOI_SO:\n                i += 2\n                continue',
     'if False:\n                i += 2\n                continue', t02_metadata_model_va_co_hop_le),
    ("bo_chan_co_py_cum", 'if _PY_CUM_CO_RE.fullmatch(fl) or (ten0 == "py" and _PY_CO_PY_VER.fullmatch(fl)):',
     'if (ten0 == "py" and _PY_CO_PY_VER.fullmatch(fl)):', t02_metadata_model_va_co_hop_le),
    ("bo_chan_co_py_wx_dinh", 'if fl.startswith(("-W", "-X")) and len(fl) > 2:', "if False:", t02_metadata_model_va_co_hop_le),
    ("bo_chan_co_py_check_hash_bang", 'if fl.startswith("--check-hash-based-pycs="):', "if False:", t02_metadata_model_va_co_hop_le),
    ("bo_chan_co_py_p", 'r"-[BuEsSIOqbdvPRtx]+"', 'r"-[BuEsSIOqbdv]+"', t02_metadata_model_va_co_hop_le),
    ("bo_chan_model_bat_dau_gach", 'if not val or val.startswith("-"):', "if not val:", t04_chan_agy_route_sai_khuon),
    ("bo_chan_agent_ghi_de_route", 'if agent is not None:\n        raise Chan(MA_THAM_SO, "khong dung --agent',
     'if False:\n        raise Chan(MA_THAM_SO, "khong dung --agent', t04_chan_agy_route_sai_khuon),
    ("bo_chan_gemini_wrapper", 'if len(ten) > 2 and "--gemini".startswith(ten):', "if False:", t05_chan_tl_gemini_giu_claude),
    ("bo_chan_gemini_viet_tat", 'if len(ten) > 2 and "--gemini".startswith(ten):', 'if ten == "--gemini":', t05_chan_tl_gemini_giu_claude),
    ("bo_chan_model_lap", 'if model_khai is not None:\n                raise Chan',
     'if False:\n                raise Chan', t04_chan_agy_route_sai_khuon),
    ("bia_ho_model_mac_dinh", '"agy_ho_model_khai_bao": _ho_model_agy(model_khai) if model_khai else None,',
     '"agy_ho_model_khai_bao": _ho_model_agy(model_khai) if model_khai else "gemini",', t01_chap_nhan_khuon_chuan_va_khong_bia_model),
    ("bo_overlay_identity_run_json", "if agy_meta:", "if False:", t01_chap_nhan_khuon_chuan_va_khong_bia_model),
    ("suy_google_khi_khong_nhac_route", 'exec -- ...")\n        return None',
     'exec -- ...")\n        return {"agy_kenh": "sub", "agy_provider": "google"}', t06_python_binh_thuong_khong_chan_oan),
    ("bo_quet_tl_gemini", "    _chan_tl_gemini(ds)\n", "", t05_chan_tl_gemini_giu_claude),
    ("quet_tl_gemini_qua_dau_gach", '            if y == "--":\n                break\n            ten = y',
     "            ten = y", t05_chan_tl_gemini_giu_claude),
    ("sai_nguon_model_do_may", '"agy_model_nguon": "khai_bao_cli" if model_khai else "khong_co",',
     '"agy_model_nguon": "do_may" if model_khai else "khong_co",', t02_metadata_model_va_co_hop_le),
    ("ds_bo_nhan_danh_tinh", '    elif _la_goi_deepseek(a.lenh, kq["workspace"]):', "    elif False:", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_bo_goc_workspace", "for goc in (ws, Path(__file__).resolve().parents[2]):", "for goc in (Path(__file__).resolve().parents[2],):", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_bo_goc_kho", "for goc in (ws, Path(__file__).resolve().parents[2]):", "for goc in (ws,):", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_resolve_theo_cwd_launcher", "os.path.samefile(os.path.join(ws, ds[i]),", "os.path.samefile(ds[i],", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_resolve_theo_hint_khong_theo_con", '_la_goi_deepseek(a.lenh, kq["workspace"])', "_la_goi_deepseek(a.lenh, a.workspace)", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_sai_be_mat", 'execution_surface="api_ban_va"', 'execution_surface="subprocess"', t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_khong_ghi_agent_suy_ra", 'so_agent["agent_suy_ra"] = "deepseek"', "pass", t09_goi_deepseek_ghi_dung_danh_tinh),
    ("ds_bo_lenh_con_goi", 'if ds[i + 1:i + 2] != ["goi"]:', "if i + 1 >= len(ds):", t10_ngoai_khuon_goi_deepseek_giu_nhu_cu),
    ("ds_nhan_goi_o_bat_ky_dau", 'if ds[i + 1:i + 2] != ["goi"]:', 'if "goi" not in ds[i + 1:]:', t10_ngoai_khuon_goi_deepseek_giu_nhu_cu),
    ("ds_so_theo_ten_tep", 'if os.path.samefile(os.path.join(ws, ds[i]), os.path.join(goc, "ops", "deepseek_ban_va.py")):',
     'if os.path.basename(ds[i]) == "deepseek_ban_va.py":', t10_ngoai_khuon_goi_deepseek_giu_nhu_cu),
    ("ds_bo_chan_agent_khac", 'if qd["agent_suy_ra"] != "khong":', "if False:", t11_goi_deepseek_khai_agent_khac_bi_chan),
)


def main() -> int:
    qua = 0
    for ca in CAC_CA:
        with tempfile.TemporaryDirectory() as td: ca(NGUON, td)
        qua += 1
    giet = 0
    for ten, cu, moi, ca in DOT_BIEN:
        assert NGUON.count(cu) == 1, f"mau dot bien {ten} khop {NGUON.count(cu)} cho"
        bi = NGUON.replace(cu, moi, 1)
        try:
            with tempfile.TemporaryDirectory() as td: ca(bi, td)
        except LoiCa: giet += 1
        else: print(f"SONG: {ten}", file=sys.stderr)
    print(f"launcher_agy_run tests: {qua}/{len(CAC_CA)} ca QUA · {giet}/{len(DOT_BIEN)} dot bien GIET")
    return 0 if qua == len(CAC_CA) and giet == len(DOT_BIEN) else 1


if __name__ == "__main__":
    sys.exit(main())

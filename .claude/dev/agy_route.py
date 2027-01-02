#!/usr/bin/env python3
"""agy chỉ chạy đường subscription (đăng nhập Google) — #1808 (Đơn vị 1c, B6 + B1).

  order [sub] [--reset] [--json]               thứ tự ở tệp RIÊNG ~/.tra_luat_agy.json (TL_AGY_ORDER_FILE)
  exec [--thu-tu sub] -- <đối số agy …>        kiểm nguồn HỢP, sàn B1, probes, biên nhận rồi chạy `sub`
Mã thoát: 0 xong · 2 cú pháp/cấu hình/nguồn/sàn/chưa duyệt O1-O2/agy từ chối cờ tăng cường · 3 sub không dùng được · 4 đã chạy rc≠0 · 127 thiếu agy.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

DUONG_HOP_LE = ("sub",)
MAC_DINH = ("sub",)
BIEN_THU_TU = "TL_AGY_ORDER"
BIEN_TEP = "TL_AGY_ORDER_FILE"
BIEN_SAN = "TL_AGY_SUB_SAN"
BIEN_USAGE_TIMEOUT = "TL_AGY_USAGE_TIMEOUT"
BIEN_AGY = "TL_AGY_BIN"            # đường dẫn agy (mặc định: shutil.which("agy")); ca test trỏ vào agy giả
BIEN_TL_CMD = "TL_AGY_ROUTE_TL"    # JSON list lệnh `tl` (mặc định: [python, scripts/tl.py]); ca test trỏ vào tl giả
KHOA_GOI = ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID")   # khoá gốc và biến trỏ gói Drive: KHÔNG bao giờ vào `agy` (A2)
NHOM_MAC_DINH = "Gemini Models"
MODELS_TIMEOUT = 120
HAN_VERSION = 15
GOC_KHO = Path(__file__).resolve().parents[2]
O2_GIOI_HAN_DA_KHAI = "cach ly theo danh muc, chua chung minh day du"
# O1 (biên bản P0 23-12-2026, mục "Biên bản P0" ở docs/GOI_AGENT_DA_NEN.md): `modelProvider` rỗng cho riêng phiên thắng settings trên đĩa.
P0_BIEN_BAN = "p0-2026-12-23"
TANG_CUONG_SETTINGS = '{"modelProvider":""}'
O2_CHAP_NHAN = _CWD_CHAY = None
# Biến lái `agy` khỏi đăng nhập Google mà O1 KHÔNG thắng được (P0): cổng model riêng, ADC, endpoint Cloud Code.
TIEN_TO_LAI_HUONG, BIEN_LAI_HUONG = "AGY_LLM_GATEWAY", ("AGY_ADC_AUTH", "CLOUD_CODE_URL", "GOOGLE_GENAI_USE_VERTEXAI")
GIOI_HAN_CACH_LY = ("cua so TOCTOU doi voi tep cau hinh tren dia giua buoc (2) va luc gui prompt",)
_CO_CAM = frozenset({"--settings", "--provider", "--model-provider", "--api-key", "--apikey", "--auth", "--auth-type"})
_CO_GIA_TRI = frozenset({"--model", "--effort", "--mode", "--output-format", "--input-format", "--json-schema", "--print-timeout", "--project", "--agent", "--conversation", "-r", "--resume", "--add-dir"})
_CO_BOOL = frozenset({"-p", "--print", "--prompt", "-c", "--continue", "--disable-slash-commands", "--new-project", "--no-server", "--sandbox", "-i", "--prompt-interactive"})
_LENH_CON_CAM = frozenset({"acp", "agent", "agents", "agentview", "changelog", "conversations", "help", "install", "login", "logout", "mcp", "mic-serve", "models", "plugin", "plugins", "remote-control", "server", "update", "usage"})


class LoiCauHinh(ValueError):
    """Cấu hình thứ tự/ngưỡng sai ⇒ rc 2."""


def doc_thu_tu(gia_tri):
    tho = (gia_tri or "").replace(" ", "")
    ds = tuple(x for x in tho.split(",") if x)
    if not ds or any(x not in DUONG_HOP_LE for x in ds) or len(set(ds)) != len(ds):
        raise LoiCauHinh(f"thu tu agy khong hop le: {gia_tri!r} (chi nhan sub)")
    return ds


def tep_thu_tu(env):
    return Path(env.get(BIEN_TEP) or Path.home() / ".tra_luat_agy.json")


def doc_tep(env):
    """None nếu không có tệp; dict nếu đọc được; LoiCauHinh nếu có mà hỏng (symlink đứt cũng là hỏng)."""
    tep = tep_thu_tu(env)
    if not (tep.exists() or tep.is_symlink()):
        return None
    try:
        d = json.loads(tep.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise LoiCauHinh(f"tep thu tu agy {tep} hong ({type(e).__name__}) — sua hoac `order --reset`") from e
    if not isinstance(d, dict):
        raise LoiCauHinh(f"tep thu tu agy {tep} khong phai object JSON — `order --reset`")
    return d


def thu_tu_hieu_luc(cli, env):
    """A4: kiểm hợp lệ MỌI nguồn có mặt rồi mới chọn, để cấu hình cũ còn `api` không bị nguồn ưu tiên hơn che."""
    co = []
    if cli is not None:
        co.append((doc_thu_tu(cli), "co --thu-tu"))
    d = doc_tep(env)
    if d is not None and "thu_tu" in d:
        if not isinstance(d["thu_tu"], str):
            raise LoiCauHinh(f"tep {tep_thu_tu(env)}: khoa 'thu_tu' phai la chuoi")
        co.append((_doc_nguon(d["thu_tu"], f"tep {tep_thu_tu(env)}"), f"tep {tep_thu_tu(env)}"))
    if BIEN_THU_TU in env:
        co.append((_doc_nguon(env[BIEN_THU_TU], f"bien {BIEN_THU_TU}"), f"bien {BIEN_THU_TU}"))
    return co[0] if co else (MAC_DINH, "mac dinh")


def _doc_nguon(gia_tri, nguon):
    try:
        return doc_thu_tu(gia_tri)
    except LoiCauHinh as e:
        raise LoiCauHinh(f"{nguon}: {e}") from e


def doc_san(env):
    tho, nguon = env.get(BIEN_SAN), BIEN_SAN
    if tho is None or not tho.strip():
        d = doc_tep(env) or {}
        tho, nguon = d.get("agy_sub_san", 0), "agy_sub_san"
    try:
        san = float(tho)
    except (TypeError, ValueError) as e:
        raise LoiCauHinh(f"{nguon} khong phai so: {tho!r}") from e
    if not 0 <= san <= 1:
        raise LoiCauHinh(f"{nguon} phai trong [0, 1]: {san}")
    return san


def _ghi_nguyen_tu(tep, noi_dung):
    tep.parent.mkdir(parents=True, exist_ok=True)
    fd, tam = tempfile.mkstemp(prefix=tep.name + ".", suffix=".tmp", dir=str(tep.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(noi_dung)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tam, tep)
    except BaseException:
        try:
            os.unlink(tam)
        except OSError:
            pass
        raise


def luu_thu_tu(gia_tri, env):
    thu_tu = doc_thu_tu(gia_tri)
    d = doc_tep(env) or {}                       # giữ khoá khác CỦA TỆP AGY (vd agy_sub_san)
    d["thu_tu"] = ",".join(thu_tu)
    _ghi_nguyen_tu(tep_thu_tu(env), json.dumps(d, ensure_ascii=False) + "\n")
    return thu_tu


def xoa_thu_tu(env):
    tep = tep_thu_tu(env)
    if tep.exists() or tep.is_symlink():
        tep.unlink()
        return True
    return False


def dung_env(goc, duong="sub"):
    """Bộ lọc env DUY NHẤT của đường `sub`: gỡ mọi tên khoá và biến lái hướng (Vertex, cổng model, ADC) mà B6 cấm trong `.env`, cùng khoá gốc và biến trỏ gói."""
    if duong != "sub":
        raise LoiCauHinh(f"duong agy khong hop le: {duong!r} (chi nhan sub)")
    return {k: v for k, v in goc.items() if not (_la_khoa_cam(k) or k.upper() in KHOA_GOI)}   # không phân biệt hoa thường


def _giet_cay(proc):
    """Giết cả cây (Windows: taskkill /T). Không ném. `proc.kill()` khối RIÊNG để taskkill hỏng không làm mất nó."""
    if os.name == "nt":
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        proc.kill()
    except OSError:
        pass


# #1932 F14: dòng agy 1.6.4 in khi không nhận giá trị của cờ. Dòng trợ giúp thụt đầu và cờ tên khác (`--settings-x`) không khớp.
_TU_CHOI_CO_RE = re.compile(r"^Error: --settings[:\s]", re.M)
HOI_LAI_TIMEOUT = 15   # agy 1.6.4 từ chối cờ hay đòi đăng nhập trong chưa tới 1 giây


def _chay(lenh, env, timeout, gop_loi=False):
    """(rc, stdout); rc None khi quá trần/không chạy được. stdin đóng. Ra TỆP TẠM, không ống: Windows giết `cmd.exe` không
    giết tiến trình cháu đang giữ ống ⇒ chờ EOF mãi (đo ASUS 20-12-2026). `gop_loi`: stderr vào chung stdout; mặc định bỏ stderr."""
    with tempfile.TemporaryFile() as ra:
        try:
            proc = subprocess.Popen(lenh, env=env, cwd=_CWD_CHAY, stdin=subprocess.DEVNULL, stdout=ra,
                                    stderr=subprocess.STDOUT if gop_loi else subprocess.DEVNULL)
        except OSError:
            return None, ""
        try:
            rc = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            _giet_cay(proc)
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                pass
            return None, ""
        ra.seek(0)
        return rc, ra.read().decode("utf-8", errors="replace")


def _chay_tai(lenh, env, timeout, cwd, **kw):
    global _CWD_CHAY
    cu, _CWD_CHAY = _CWD_CHAY, cwd
    try: return _chay(lenh, env, timeout, **kw)
    finally: _CWD_CHAY = cu


def _tu_choi_co(lenh, env, cwd, rc):
    """agy có từ chối cờ tăng cường không, sau khi `lenh` hỏng với `rc`. Giá trị cờ bị từ chối cũng ra rc 1 như lúc chưa đăng nhập, chỉ
    stderr nói khác; nên hỏi lại đúng lệnh ấy một lần, gộp stderr. Đầu ra chỉ để phân loại, không in ra và không trả về."""
    if rc is None or rc == 2:
        return rc == 2
    rc, ra = _chay_tai(lenh, env, HOI_LAI_TIMEOUT, cwd, gop_loi=True)
    return bool(rc) and _TU_CHOI_CO_RE.search(ra) is not None


def _nap_helper_b1():
    tep = GOC_KHO / "ops" / "cloud_agent_creds.py"
    try:
        spec = importlib.util.spec_from_file_location("tl_cloud_agent_creds_b1", tep) if tep.is_file() else None
        if spec is None or spec.loader is None: raise LoiCauHinh(f"khong nap duoc helper B1: {tep}")
        co_cu = sys.dont_write_bytecode
        try:
            sys.dont_write_bytecode = True
            spec.loader.exec_module(mod := importlib.util.module_from_spec(spec))
        finally:
            sys.dont_write_bytecode = co_cu
        ver, doc_pb, dat = getattr(mod, "AGY_VER", None), getattr(mod, "doc_phien_ban", None), getattr(mod, "dat_san", None)
    except LoiCauHinh: raise
    except Exception as e: raise LoiCauHinh(f"loi nap helper B1 ({type(e).__name__})") from e
    if not isinstance(ver, str) or not callable(doc_pb) or not callable(dat): raise LoiCauHinh("helper B1 thieu ten")
    return ver, doc_pb, dat


_DOTENV_RE = re.compile(r"""\s*(?:export\s+)?["']?([\w.-]+)["']?\s*[=:]""")


def _norm_case(p): return os.path.normcase(os.path.abspath(str(p)))


def tap_thu_muc_nha(mt):
    """Quét HỢP mọi thư mục nhà ứng viên không rỗng từ HOME, USERPROFILE, HOMEDRIVE+HOMEPATH; chuẩn hoá & bỏ trùng."""
    lay = lambda n: mt[n] if n in mt else (next((v for k, v in mt.items() if k.upper() == n), None) if os.name == "nt" else None)
    tho = [v for k in ("HOME", "USERPROFILE") if isinstance(v := lay(k), str) and v.strip()]
    if isinstance(hd := lay("HOMEDRIVE"), str) and hd.strip() and isinstance(hp := lay("HOMEPATH"), str) and hp.strip():
        tho.append(hd + hp)
    kq, thay = [], set()
    for x in tho:
        if (nc := _norm_case(ch := os.path.abspath(os.path.normpath(x)))) not in thay:
            thay.add(nc); kq.append(Path(ch))
    return tuple(kq)


def _la_khoa_cam(ten):
    ku = ten.upper()
    return ku in BIEN_LAI_HUONG or ku.startswith(TIEN_TO_LAI_HUONG) or (("GEMINI" in ku or "GOOGLE" in ku) and any(t in ku for t in ("KEY", "TOKEN", "CREDENTIALS")))


def _la_cha_hoac_bang(cha, con):
    try: return os.path.commonpath([_norm_case(cha), _norm_case(con)]) == _norm_case(cha)
    except ValueError: return False


def _quet_tep(p, nguon, loai):
    ghi = lambda tt: nguon.append({"loai": loai, "duong_dan": str(p), "trang_thai": tt})
    try: os.lstat(p)
    except (FileNotFoundError, NotADirectoryError): return ghi("vang")
    except OSError as e: ghi("chan"); return f"khong doc duoc {loai} {p} ({type(e).__name__})"
    try:
        nd = p.read_text(encoding="utf-8-sig")
        if loai == "dotenv":
            for dong in nd.splitlines():   # hai dạng gán của dotenv: `KHOA=…` và `KHOA: …`
                if not (m := _DOTENV_RE.match(dong)): continue
                if _la_khoa_cam(k := m.group(1)): ghi("chan"); return f"nguon khoa dotenv ({k}) tai {p}"
        else:
            obj = json.loads(nd)
            if type(obj) is not dict: ghi("chan"); return f"settings khong phai JSON object tai {p}"
            if (ly := _tim_xung_dot_settings(obj)): ghi("chan"); return f"{ly} tai {p}"
    except (OSError, UnicodeDecodeError, ValueError) as e:
        ghi("chan"); return f"khong doc duoc {loai} {p} ({type(e).__name__})"
    ghi("sach")


def _tim_xung_dot_settings(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str): continue
            ku, rong = k.upper(), v is None or (isinstance(v, str) and not v.strip())
            if not rong and k.lower() in ("modelprovider", "provider", "selectedtype", "selectedauthtype"): return f"cau hinh ep provider ({k})"
            if not rong and (_la_khoa_cam(k) or "API_KEY" in ku or "APIKEY" in ku): return f"nguon khoa settings ({k})"
            if (con := _tim_xung_dot_settings(v)): return con
    elif isinstance(obj, list):
        return next((c for m in obj if (c := _tim_xung_dot_settings(m))), None)


def kiem_nguon_sub(mt, cwd=None):
    """Bước (2) B6: kiểm nguồn cấu hình trên HỢP các thư mục nhà ứng viên và biên `.env` từ `cwd`."""
    cwd_thuc, homes = Path(os.path.abspath(cwd if cwd is not None else os.getcwd())), tap_thu_muc_nha(mt)
    if not homes:
        return {"sach": False, "ly_do": "tap thu muc nha ung vien rong (thieu HOME/USERPROFILE/HOMEDRIVE+HOMEPATH)",
                "thu_muc_nha": [], "nguon": [{"loai": "thu_muc_nha", "duong_dan": "", "trang_thai": "chan"}], "cwd": str(cwd_thuc)}
    nguon, da_quet, ds_nha = [], set(), [str(h) for h in homes]
    _chon = lambda tep, loai: None if (nc := _norm_case(tep)) in da_quet else (da_quet.add(nc) or _quet_tep(tep, nguon, loai))
    _chan = lambda ly: {"sach": False, "ly_do": ly, "thu_muc_nha": ds_nha, "nguon": nguon, "cwd": str(cwd_thuc)}
    for nha in homes:
        for cha in (nha / ".gemini", nha / ".gemini" / "antigravity-cli"):
            try: os.lstat(cha)
            except (FileNotFoundError, NotADirectoryError): pass
            except OSError as e: nguon.append({"loai": "thu_muc", "duong_dan": str(cha), "trang_thai": "chan"}); return _chan(f"khong doc duoc {cha} ({type(e).__name__})")
        for tep, loai in ((nha / ".gemini" / ".env", "dotenv"), (nha / ".gemini" / "settings.json", "settings"), (nha / ".gemini" / "antigravity-cli" / "settings.json", "settings")):
            if (ly := _chon(tep, loai)): return _chan(ly)
    enclosing = [_norm_case(a) for a in (Path(os.path.abspath(GOC_KHO)), *homes) if _la_cha_hoac_bang(a, cwd_thuc)]
    dirs_env = [cwd_thuc]
    if enclosing:
        cur = cwd_thuc
        while _norm_case(cur) not in enclosing and cur.parent != cur: dirs_env.append(cur := cur.parent)
    for d in dirs_env:
        for tep, loai in ((d / ".env", "dotenv"), (d / ".gemini" / ".env", "dotenv"), (d / ".gemini" / "settings.json", "settings")):
            if (ly := _chon(tep, loai)): return _chan(ly)
    return {"sach": True, "ly_do": "sach", "thu_muc_nha": ds_nha, "nguon": nguon, "cwd": str(cwd_thuc)}


def _bam_env(env): return hashlib.sha256(json.dumps(sorted(env.items()), ensure_ascii=False).encode("utf-8", "surrogatepass")).hexdigest()


def _bam_tep(duong_dan):
    try:
        if not (p := Path(duong_dan)).is_file(): raise LoiCauHinh(f"binary agy khong hop le: {duong_dan}")
        h = hashlib.sha256()
        with p.open("rb") as f:   # băm theo khối: tệp agy vài trăm MB, đọc trọn từng ném MemoryError (#2269)
            for khoi in iter(lambda: f.read(1 << 20), b""): h.update(khoi)
        return h.hexdigest()
    except LoiCauHinh: raise
    except (OSError, MemoryError) as e: raise LoiCauHinh(f"khong doc duoc binary agy {duong_dan} ({type(e).__name__})") from e


def _giai_binary(agy):
    p = Path(agy)
    if p.parent != Path(".") or os.sep in str(agy) or (os.altsep and os.altsep in str(agy)):
        return os.path.abspath(str(p))
    return os.path.abspath(shutil.which(str(agy)) or str(p))


def _tao_bien_nhan(agy, binary_sha256, version, env, cwd_thuc, kq_nguon):
    return {"schema": "bien_nhan_cach_ly.v1", "binary_path": str(agy) if agy else None, "binary_sha256": binary_sha256,
            "version": version, "env_hash": _bam_env(env), "cwd": cwd_thuc, "thu_muc_nha": list(kq_nguon["thu_muc_nha"]),
            "nguon": list(kq_nguon["nguon"]), "p0": P0_BIEN_BAN, "moc_don_dieu": time.monotonic(),
            "tang_cuong": hashlib.sha256(TANG_CUONG_SETTINGS.encode("utf-8")).hexdigest() if TANG_CUONG_SETTINGS else None,
            "gioi_han": list(GIOI_HAN_CACH_LY)}


def _tang_cuong_co():
    return ["--settings", TANG_CUONG_SETTINGS] if isinstance(TANG_CUONG_SETTINGS, str) and TANG_CUONG_SETTINGS.strip() else []


def _co_o1_hoac_o2():
    return bool(_tang_cuong_co()) or (isinstance(P0_BIEN_BAN, str) and bool(P0_BIEN_BAN.strip()) and O2_CHAP_NHAN == O2_GIOI_HAN_DA_KHAI)


def _kiem_doi_so_exec(doi_so):
    da_gap, da_prompt, sau_sep, i = set(), False, False, 0
    while i < len(doi_so):
        x = doi_so[i]
        if not sau_sep and x == "--": sau_sep, i = True, i + 1; continue
        ten = x.split("=", 1)[0]
        if ten.lower() in _CO_CAM: raise LoiCauHinh(f"tu choi co ep provider/settings: {ten}")
        if sau_sep: i += 1
        elif x.startswith("-"):
            if ten in _CO_BOOL:
                if "=" in x: raise LoiCauHinh(f"co bool khong nhan '=': {x}")
                da_prompt, i = da_prompt or ten in ("-p", "--print", "--prompt", "-i", "--prompt-interactive"), i + 1
            elif ten in _CO_GIA_TRI:
                if ten in da_gap and ten != "--add-dir": raise LoiCauHinh(f"co lap: {ten}")
                if "=" not in x and i + 1 >= len(doi_so): raise LoiCauHinh(f"co thieu gia tri: {ten}")
                if (x.split("=", 1)[1] if "=" in x else doi_so[i + 1]).startswith("-"): raise LoiCauHinh(f"gia tri cua {ten} khong duoc bat dau bang '-'")
                da_gap.add(ten); i += 1 if "=" in x else 2
            else: raise LoiCauHinh(f"co agy khong ho tro: {ten}")
        else:
            if not da_prompt and x.lower() in _LENH_CON_CAM: raise LoiCauHinh(f"tu choi subcommand: {x}")
            da_prompt, i = True, i + 1


def _doc_usage_timeout(env_cha):
    try: tran = float(env_cha.get(BIEN_USAGE_TIMEOUT) or 30)
    except ValueError as e: raise LoiCauHinh(f"{BIEN_USAGE_TIMEOUT} khong phai so") from e
    if not 0 < tran < float("inf"): raise LoiCauHinh(f"{BIEN_USAGE_TIMEOUT} phai la so duong huu han")   # cùng luật doctor
    return tran


def kiem_lai_bien_nhan(bn, env_cha):
    if _bam_tep(bn["binary_path"]) != bn["binary_sha256"] or _bam_env(dung_env(env_cha, "sub")) != bn["env_hash"]:
        raise LoiCauHinh("binary agy hoac env da doi giua luc do va luc chay")


def _chuan_bi_san_b1_b6(agy, env_cha, cwd=None, han=None):
    """Thứ tự (1)–(3) cho exec và kiem-khoa-agy: helper B1, binary sha256, kiểm nguồn HỢP, `--version`."""
    _, doc_pb, dat = _nap_helper_b1()
    cwd_thuc = os.path.abspath(cwd if cwd is not None else os.getcwd())
    agy_abs = _giai_binary(agy)
    sha_bin, env = _bam_tep(agy_abs), dung_env(env_cha, "sub")
    kq_nguon = kiem_nguon_sub(env_cha, cwd=cwd_thuc)
    bn = _tao_bien_nhan(agy_abs, sha_bin, None, env, cwd_thuc, kq_nguon)
    if not kq_nguon["sach"]: raise LoiCauHinh(kq_nguon["ly_do"])
    rc_v, ra_v = _chay_tai([agy_abs, "--version"], env, HAN_VERSION if han is None else min(HAN_VERSION, han), cwd_thuc)
    pb = doc_pb(ra_v) if rc_v == 0 else None
    if rc_v != 0 or pb is None or not dat(pb): raise LoiCauHinh(f"agy --version khong dat san B1 (rc={rc_v})")
    bn["version"] = ".".join(str(n) for n in pb)
    return agy_abs, env, bn


def chuan_bi_kiem_khoa(env_cha, agy_bin=None, cwd=None, han=None):
    """Bước (1)–(3) cho lệnh thử `launcher.py thu-agy-api`; `han` là số giây còn lại của lượt thử."""
    agy = agy_bin or shutil.which("agy")
    if not agy: raise LoiCauHinh("khong tim thay agy trong PATH")
    return _chuan_bi_san_b1_b6(agy, env_cha, cwd=cwd, han=han)


def _model_trong_doi_so(doi_so):
    for i, x in enumerate(doi_so):
        if x == "--model" and i + 1 < len(doi_so):
            return doi_so[i + 1]
        if x.startswith("--model="):
            return x.split("=", 1)[1]
    return None


def chon_nhom(groups, models_ra, model):
    """D4: có --model ⇒ nhóm có description chứa tên hiển thị (bỏ phần trong ngoặc); không khớp ⇒ Gemini Models."""
    if model:
        ten = None
        for dong in models_ra.splitlines():
            cot = dong.split("\t")
            if len(cot) >= 2 and cot[0].strip() == model:
                ten = cot[1].split("(")[0].strip()
                break
        if ten:
            for g in groups:
                if isinstance(g, dict) and ten in str(g.get("description", "")):
                    return g, f"khop --model {model} ({ten})"
    for g in groups:
        if isinstance(g, dict) and g.get("name") == NHOM_MAC_DINH:
            return g, "mac dinh"
    return None, "khong thay nhom"


def kiem_sub(agy, env_cha, model, cwd=None):
    """Bước (2) kiểm nguồn HỢP ngay đầu hàm, rồi (4) `models` + `/usage` trên cùng env đã lọc & cwd."""
    cwd_thuc = os.path.abspath(cwd if cwd is not None else os.getcwd())
    env = dung_env(env_cha, "sub")
    kq_nguon = kiem_nguon_sub(env_cha, cwd=cwd_thuc)
    bn = _tao_bien_nhan(agy, None, None, env, cwd_thuc, kq_nguon)
    if not kq_nguon["sach"]:
        return {"dung": False, "ly_do": kq_nguon["ly_do"], "nhom": "-", "han_muc": "-",
                "chan_nguon": True, "bien_nhan": bn}
    tc = _tang_cuong_co()
    rc, models_ra = _chay_tai([agy, *tc, "models"], env, MODELS_TIMEOUT, cwd_thuc)
    if rc != 0 and tc and _tu_choi_co([agy, *tc, "models"], env, cwd_thuc, rc):
        return {"dung": False, "ly_do": f"agy tu choi co tang cuong --settings (rc={rc}): kiem phien ban agy, khong phai loi dang nhap",
                "nhom": "-", "han_muc": "-", "chan_nguon": False, "tu_choi_co": True, "bien_nhan": bn}
    if rc != 0:
        return {"dung": False, "ly_do": f"agy models rc={rc} (chua dang nhap / settings ep khoa)",
                "nhom": "-", "han_muc": "-", "chan_nguon": False, "bien_nhan": bn}
    tran = _doc_usage_timeout(env_cha)
    san = doc_san(env_cha)
    rc, ra = _chay_tai([agy, *tc, "-p", "/usage", "--output-format", "json"], env, tran, cwd_thuc)
    try:
        if rc != 0:
            raise ValueError(f"rc={rc}")
        groups = json.loads(ra)["command"]["data"]["groups"]
        nhom, cach = chon_nhom(groups, models_ra, model)
        fr = [b["remaining_fraction"] for b in nhom["buckets"]]
        if not fr or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in fr):
            raise ValueError("bucket thieu remaining_fraction")
    except (ValueError, KeyError, TypeError) as e:
        return {"dung": True, "ly_do": f"/usage khong do duoc ({type(e).__name__}: {e})",
                "nhom": "-", "han_muc": "KHONG_DO_DUOC", "bien_nhan": bn}
    thap = min(fr)
    if thap <= san:
        return {"dung": False, "ly_do": f"het han muc: {nhom['name']} con {thap:g} <= san {san:g}",
                "nhom": nhom["name"], "han_muc": f"{thap:g}", "bien_nhan": bn}
    return {"dung": True, "ly_do": cach, "nhom": nhom["name"], "han_muc": f"{thap:g}", "bien_nhan": bn}


def _lenh_tl(env):
    tho = env.get(BIEN_TL_CMD)
    if tho:
        ds = json.loads(tho)
        if not (isinstance(ds, list) and ds and all(isinstance(x, str) for x in ds)):
            raise LoiCauHinh(f"{BIEN_TL_CMD} phai la JSON list chuoi")
        return ds
    return [sys.executable, str(GOC_KHO / "scripts" / "tl.py")]


def lenh_exec(cli_thu_tu, doi_so, env_cha, cwd=None):
    try:
        thu_tu, nguon = thu_tu_hieu_luc(cli_thu_tu, env_cha)
        _kiem_doi_so_exec(doi_so)
        doc_san(env_cha)
        _doc_usage_timeout(env_cha)
    except LoiCauHinh as e:
        print(f"agy_route: {e}", file=sys.stderr)
        return 2
    agy = env_cha.get(BIEN_AGY) or shutil.which("agy")
    if not agy:
        print("agy_route: khong tim thay agy (PATH hoac TL_AGY_BIN)", file=sys.stderr)
        return 127
    cwd_thuc = os.path.abspath(cwd if cwd is not None else os.getcwd())
    try:
        agy_abs, env, bn = _chuan_bi_san_b1_b6(agy, env_cha, cwd=cwd_thuc)
        k = kiem_sub(agy_abs, env_cha, _model_trong_doi_so(doi_so), cwd=cwd_thuc)
    except LoiCauHinh as e:
        print(f"agy_route: {e}", file=sys.stderr)
        return 2
    if k.get("chan_nguon"):
        print(f"agy_route: chan nguon — {k['ly_do']}", file=sys.stderr)
        return 2
    if k.get("tu_choi_co"):
        print(f"agy_route: {k['ly_do']}", file=sys.stderr)
        return 2
    if not k["dung"]:
        print(f"agy_route: bo qua sub truoc khi chay — {k['ly_do']}", file=sys.stderr)
        print(f"agy_route: khong duong nao dung duoc truoc khi chay (thu tu {','.join(thu_tu)}, nguon: {nguon})",
              file=sys.stderr)
        return 3
    if not _co_o1_hoac_o2():
        print("agy_route: dung truoc prompt — chua co bien ban P0 va xac nhan O1/O2", file=sys.stderr)
        return 2
    try:
        kiem_lai_bien_nhan(bn, env_cha)
    except LoiCauHinh as e:
        print(f"agy_route: {e}", file=sys.stderr)
        return 2
    lenh, env, nhom, han_muc = [agy_abs, *_tang_cuong_co(), *doi_so], env, k["nhom"], k["han_muc"]
    print(f"agy_route: duong=sub nhom={nhom} han_muc={han_muc} nguon_thu_tu={nguon}", file=sys.stderr)
    sys.stderr.flush()
    try:
        rc = subprocess.run(lenh, env=env, cwd=cwd_thuc).returncode
    except OSError as e:
        print(f"agy_route: khong chay duoc {lenh[0]} ({type(e).__name__})", file=sys.stderr)
        return 4
    if rc == 0:
        return 0
    print(f"agy_route: luot sub da chay va rc={rc} — dung, khong chuyen duong", file=sys.stderr)
    return 4


def lenh_order(a, env):
    try:
        if a.reset:
            if a.thu_tu is not None:
                print("agy_route: --reset khong di cung gia tri thu tu", file=sys.stderr)
                return 2
            print(("da xoa " if xoa_thu_tu(env) else "khong co ") + f"tep {tep_thu_tu(env)}", file=sys.stderr)
        elif a.thu_tu is not None:
            luu_thu_tu(a.thu_tu, env)
            print(f"da luu -> {tep_thu_tu(env)}", file=sys.stderr)
        thu_tu, nguon = thu_tu_hieu_luc(None, env)
        san = doc_san(env)
    except (LoiCauHinh, OSError) as e:
        print(f"agy_route: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps({"ok": True, "thu_tu": list(thu_tu), "nguon": nguon, "tep": str(tep_thu_tu(env)),
                          "mac_dinh": list(MAC_DINH), "san": san}, ensure_ascii=False))
    else:
        print(f"thu tu agy hieu luc: {','.join(thu_tu)}  (nguon: {nguon}) · san han muc sub: {san:g}")
        print("  chi nhan: sub · ve mac dinh: order --reset")
    return 0


def main(argv=None, env=None):
    env = dict(os.environ if env is None else env)
    p = argparse.ArgumentParser(prog="agy_route.py", allow_abbrev=False)
    sp = p.add_subparsers(dest="lenh", required=True)
    po = sp.add_parser("order", allow_abbrev=False)
    po.add_argument("thu_tu", nargs="?")
    po.add_argument("--reset", action="store_true")
    po.add_argument("--json", action="store_true")
    pe = sp.add_parser("exec", allow_abbrev=False)
    pe.add_argument("--thu-tu", dest="thu_tu")
    pe.add_argument("doi_so", nargs=argparse.REMAINDER)
    a = p.parse_args(argv)
    if a.lenh == "order":
        return lenh_order(a, env)
    doi_so = list(a.doi_so)
    if doi_so[:1] != ["--"] or len(doi_so) < 2:
        print("agy_route: cu phap: exec [--thu-tu …] -- <doi so agy …>", file=sys.stderr)
        return 2
    return lenh_exec(a.thu_tu, doi_so[1:], env)


if __name__ == "__main__":
    sys.exit(main())

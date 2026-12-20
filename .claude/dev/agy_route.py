#!/usr/bin/env python3
"""agy hai chế độ: subscription (đăng nhập Google) trước, API key (GEMINI_API_KEY) sau — packet #1802, spec r8.

Hai lệnh con:
  order [sub,api|api,sub|sub|api] [--reset] [--json]   xem / đặt / xoá thứ tự (tệp RIÊNG ~/.tra_luat_agy.json)
  exec [--thu-tu …] -- <đối số agy …>                   chạy agy theo thứ tự hiệu lực

Thứ tự hiệu lực (D1): cờ --thu-tu > tệp `TL_AGY_ORDER_FILE` (mặc định ~/.tra_luat_agy.json, khoá `thu_tu`) >
biến `TL_AGY_ORDER` > mặc định `sub,api`. Tệp hỏng ⇒ rc 2, KHÔNG lùi im lặng (lùi im lặng là đổi đường tính
tiền sau lưng người dùng). Tệp này KHÔNG dùng chung `~/.tra_luat_llm.json` của `tl llm-order` (spec mục 16:
`llm-order` ghi đè/xoá cả tệp ấy).

Chuyển đường CHỈ trước khi agy chạy (D2, D3):
  1. `agy models` (không khoá, không --settings, stdin đóng) rc≠0 ⇒ chưa đăng nhập / settings ép khoá ⇒ bỏ `sub`.
     Gọi `models` TRƯỚC `/usage` vì `/usage` TREO chờ OAuth khi chưa đăng nhập (spec mục 17, đo 20-12-2026).
  2. `agy -p /usage --output-format json` (0 token, trần `TL_AGY_USAGE_TIMEOUT` giây, mặc định 30): bucket nào
     của nhóm áp dụng có `remaining_fraction <= san` ⇒ bỏ `sub`. `san` từ `TL_AGY_SUB_SAN` > khoá `agy_sub_san`
     trong tệp > 0. `/usage` hỏng/treo ⇒ `han_muc=KHONG_DO_DUOC` và VẪN chạy `sub` (D5).
Lượt agy đã khởi chạy: con rc 0 ⇒ 0; con rc≠0 vì BẤT KỲ lý do gì ⇒ rc 4, không chuyển đường, in lệnh chạy lại
bằng `--thu-tu api`. Cố ý KHÔNG đọc chữ trong đầu ra để đoán "hết hạn mức" (bài học #1503).

Khoá (D6): cả hai đường gỡ GEMINI_API_KEY, GOOGLE_API_KEY, TL_GEMINI_API_KEY khỏi env con. `api` đặt ĐÚNG MỘT
biến GEMINI_API_KEY = TL_GEMINI_API_KEY của cha, không có thì chạy qua `tl agent-creds-exec --gemini -- agy …`.
Không ghi khoá ra tệp, không in giá trị.

Mã thoát: 0 con chạy xong · 2 cú pháp/cấu hình sai · 3 không đường nào dùng được trước khi chạy · 4 con đã chạy
mà rc≠0 · 127 không tìm thấy agy.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

DUONG_HOP_LE = ("sub", "api")
MAC_DINH = ("sub", "api")
BIEN_THU_TU = "TL_AGY_ORDER"
BIEN_TEP = "TL_AGY_ORDER_FILE"
BIEN_SAN = "TL_AGY_SUB_SAN"
BIEN_USAGE_TIMEOUT = "TL_AGY_USAGE_TIMEOUT"
BIEN_AGY = "TL_AGY_BIN"            # đường dẫn agy (mặc định: shutil.which("agy")); ca test trỏ vào agy giả
BIEN_TL_CMD = "TL_AGY_ROUTE_TL"    # JSON list lệnh `tl` (mặc định: [python, scripts/tl.py]); ca test trỏ vào tl giả
KHOA_GO = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY")
NHOM_MAC_DINH = "Gemini Models"
MODELS_TIMEOUT = 120
SETTINGS_API = '{"modelProvider":"gemini"}'
GOC_KHO = Path(__file__).resolve().parents[2]


class LoiCauHinh(ValueError):
    """Cấu hình thứ tự/ngưỡng sai ⇒ rc 2."""


def doc_thu_tu(gia_tri):
    tho = (gia_tri or "").replace(" ", "")
    ds = tuple(x for x in tho.split(",") if x)
    if not ds or any(x not in DUONG_HOP_LE for x in ds) or len(set(ds)) != len(ds):
        raise LoiCauHinh(f"thu tu agy khong hop le: {gia_tri!r} (chi nhan sub,api — khong trung)")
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
    if cli is not None:
        return doc_thu_tu(cli), "co --thu-tu"
    d = doc_tep(env)
    if d is not None and "thu_tu" in d:
        if not isinstance(d["thu_tu"], str):
            raise LoiCauHinh(f"tep {tep_thu_tu(env)}: khoa 'thu_tu' phai la chuoi")
        return doc_thu_tu(d["thu_tu"]), f"tep {tep_thu_tu(env)}"
    if (env.get(BIEN_THU_TU) or "").strip():
        return doc_thu_tu(env[BIEN_THU_TU]), f"bien {BIEN_THU_TU}"
    return MAC_DINH, "mac dinh"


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


def dung_env(goc, duong):
    """D6: gỡ cả ba biến khoá; `api` đặt lại đúng MỘT biến GEMINI_API_KEY từ TL_GEMINI_API_KEY của cha."""
    env = {k: v for k, v in goc.items() if k.upper() not in KHOA_GO}   # Windows: tên biến không phân biệt hoa thường
    if duong == "api" and (goc.get("TL_GEMINI_API_KEY") or "").strip():
        env["GEMINI_API_KEY"] = goc["TL_GEMINI_API_KEY"]
    return env


def _giet_cay(proc):
    """Giết cả cây tiến trình (Windows: `.cmd`/agy có thể sinh tiến trình cháu). Best-effort; không ném.
    `proc.kill()` ở khối RIÊNG: `taskkill` hỏng (thiếu, quá hạn) không được làm mất bước giết trực tiếp (review lượt 8)."""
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


def _chay(lenh, env, timeout):
    """(rc, stdout) — rc None khi quá trần hoặc không chạy được. stdin luôn đóng.

    Đầu ra ghi vào TỆP TẠM, không qua ống: trên Windows, giết tiến trình con (`cmd.exe` của `.cmd`) không giết
    tiến trình cháu, và cháu còn giữ ống thì `communicate()` chờ EOF mãi — trần thời gian mất tác dụng (đo trên
    ASUS-LAPTOP 20-12-2026, ca `ragy_usage_treo_sau_dang_nhap` treo 40 s). Với tệp thì không có gì để chờ."""
    with tempfile.TemporaryFile() as ra:
        try:
            proc = subprocess.Popen(lenh, env=env, stdin=subprocess.DEVNULL, stdout=ra, stderr=subprocess.DEVNULL)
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


def kiem_sub(agy, env_cha, model):
    """Trả dict: dung (bool), ly_do, nhom, han_muc. Không gọi model nào (D3)."""
    env = dung_env(env_cha, "sub")
    rc, models_ra = _chay([agy, "models"], env, MODELS_TIMEOUT)
    if rc != 0:
        return {"dung": False, "ly_do": f"agy models rc={rc} (chua dang nhap / settings ep khoa)",
                "nhom": "-", "han_muc": "-"}
    try:
        tran = float(env_cha.get(BIEN_USAGE_TIMEOUT) or 30)
    except ValueError as e:
        raise LoiCauHinh(f"{BIEN_USAGE_TIMEOUT} khong phai so") from e
    san = doc_san(env_cha)
    rc, ra = _chay([agy, "-p", "/usage", "--output-format", "json"], env, tran)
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
                "nhom": "-", "han_muc": "KHONG_DO_DUOC"}
    thap = min(fr)
    if thap <= san:
        return {"dung": False, "ly_do": f"het han muc: {nhom['name']} con {thap:g} <= san {san:g}",
                "nhom": nhom["name"], "han_muc": f"{thap:g}"}
    return {"dung": True, "ly_do": cach, "nhom": nhom["name"], "han_muc": f"{thap:g}"}


def _lenh_tl(env):
    tho = env.get(BIEN_TL_CMD)
    if tho:
        ds = json.loads(tho)
        if not (isinstance(ds, list) and ds and all(isinstance(x, str) for x in ds)):
            raise LoiCauHinh(f"{BIEN_TL_CMD} phai la JSON list chuoi")
        return ds
    return [sys.executable, str(GOC_KHO / "scripts" / "tl.py")]


def lenh_exec(cli_thu_tu, doi_so, env_cha):
    try:
        thu_tu, nguon = thu_tu_hieu_luc(cli_thu_tu, env_cha)
    except LoiCauHinh as e:
        print(f"agy_route: {e}", file=sys.stderr)
        return 2
    agy = env_cha.get(BIEN_AGY) or shutil.which("agy")
    if not agy:
        print("agy_route: khong tim thay agy (PATH hoac TL_AGY_BIN)", file=sys.stderr)
        return 127
    model = _model_trong_doi_so(doi_so)
    for duong in thu_tu:
        if duong == "sub":
            try:
                k = kiem_sub(agy, env_cha, model)
            except LoiCauHinh as e:
                print(f"agy_route: {e}", file=sys.stderr)
                return 2
            if not k["dung"]:
                print(f"agy_route: bo qua sub truoc khi chay — {k['ly_do']}", file=sys.stderr)
                continue
            lenh, env, nhom, han_muc = [agy, *doi_so], dung_env(env_cha, "sub"), k["nhom"], k["han_muc"]
        else:
            env = dung_env(env_cha, "api")
            lenh = [agy, "--settings", SETTINGS_API, *doi_so]
            if "GEMINI_API_KEY" not in env:
                try:
                    lenh = [*_lenh_tl(env_cha), "agent-creds-exec", "--gemini", "--", *lenh]
                except (LoiCauHinh, ValueError) as e:
                    print(f"agy_route: {e}", file=sys.stderr)
                    return 2
            nhom, han_muc = "-", "-"
        print(f"agy_route: duong={duong} nhom={nhom} han_muc={han_muc} nguon_thu_tu={nguon}", file=sys.stderr)
        sys.stderr.flush()
        try:
            rc = subprocess.run(lenh, env=env).returncode
        except OSError as e:
            print(f"agy_route: khong chay duoc {lenh[0]} ({type(e).__name__})", file=sys.stderr)
            return 4
        if rc == 0:
            return 0
        print(f"agy_route: luot {duong} da chay va rc={rc} — KHONG chuyen duong. Chay lai bang API key: "
              f"python .claude/dev/agy_route.py exec --thu-tu api -- …", file=sys.stderr)
        return 4
    print(f"agy_route: khong duong nao dung duoc truoc khi chay (thu tu {','.join(thu_tu)}, nguon: {nguon})",
          file=sys.stderr)
    return 3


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
        print("  doi: order sub,api | api,sub | sub | api · ve mac dinh: order --reset")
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

#!/usr/bin/env python3
"""Phản chứng cho `agy_route.py` (packet #1802, spec r8 mục 6).

agy GIẢ và tl GIẢ là script Python ghi NHẬT KÝ từng lời gọi (argv + các biến khoá) — đồ giả mô phỏng trạng thái,
không diễn kịch bản. Mỗi ca chạy `agy_route.py` thật trong tiến trình con. Bảng đột biến chạy trên BẢN SAO TẠM; một
đột biến chỉ tính GIẾT khi ca đích ném `TinHieuChotCa` mang ĐÚNG TÊN nó (mã triển khai không ném được lớp này).
Dòng tổng duy nhất: `agy_route tests: N/N ca QUA · M/M dot bien GIET` (khớp mẫu `MOI` trong ci_dang_ky_test.py).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")

GOC = Path(__file__).resolve().parent
MODUN_GOC = GOC / "agy_route.py"
SEN_TL = "SENTINEL-TL-GEMINI-7f3a"       # giá trị canh gác của TL_GEMINI_API_KEY
SEN_GEM = "SENTINEL-GEMINI-2b9c"         # của GEMINI_API_KEY ở cha
SEN_GOO = "SENTINEL-GOOGLE-5d1e"         # của GOOGLE_API_KEY ở cha
SEN_AC = "SENTINEL-AGENT-CREDS-9e4f"     # khoá tl giả (agent-creds-exec) đặt cho con
SEN_ALL = (SEN_TL, SEN_GEM, SEN_GOO, SEN_AC)
TRAN_CA = 40                             # giây cho MỘT lần chạy agy_route (agy giả treo ⇒ ca ĐỎ, không treo bộ test)

AGY_GIA = r'''
import json, os, sys, time
a = sys.argv[1:]
kieu = "models" if a[:1] == ["models"] else ("usage" if "/usage" in a else "run")
stdin = sys.stdin.read() if kieu != "run" and sys.stdin else ""
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"kieu": kieu, "argv": a, "env": {k: os.environ.get(k) for k in
        ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY", "TL_CANH_THUONG")}, "stdin": stdin,
        "khoa_thuong": sorted(k for k in os.environ if k != k.upper() and k.upper() in
                              ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY"))}) + "\n")
if kieu == "models":
    sys.stdout.write(os.environ.get("FAKE_MODELS_OUT", ""))
    sys.exit(int(os.environ.get("FAKE_MODELS_RC", "0")))
if kieu == "usage":
    u = os.environ.get("FAKE_USAGE", "")
    if u == "hang":
        with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as f:
            f.write(json.dumps({"kieu": "pid_treo", "pid": os.getpid()}) + "\n")
        time.sleep(600)
    if u == "rc2":
        sys.exit(2)
    if u.startswith("rc2body:"):
        sys.stdout.write(open(u[8:], encoding="utf-8").read()); sys.exit(2)
    if u == "notjson":
        print("khong phai json"); sys.exit(0)
    sys.stdout.write(open(u, encoding="utf-8").read()); sys.exit(0)
sys.exit(int(os.environ.get("FAKE_RUN_RC", "0")))
'''

TL_GIA = r'''
import json, os, subprocess, sys
a = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"kieu": "tl", "argv": a}) + "\n")
i = a.index("--")
env = dict(os.environ, GEMINI_API_KEY="SENTINEL-AGENT-CREDS-9e4f")
sys.exit(subprocess.run(a[i + 1:], env=env).returncode)
'''

MODELS_OUT = "gemini-4-neon-high\tGemini Neon (High)\nclaude-sonnet-x\tClaude Sonnet (Thinking)\n"


def usage_json(gem=0.5, gem5h=1.0, claude=0.65, bo_groups=False, groups_dict=False, dao=False, bool_bucket=False):
    g = [{"name": "Gemini Models", "description": "Models within this group: Gemini Neon, Gemini Carbon",
          "buckets": [{"id": "gemini-weekly", "remaining_fraction": gem},
                      {"id": "gemini-5h", "remaining_fraction": gem5h}]},
         {"name": "Claude and GPT models", "description": "Models within this group: Claude Sonnet, GPT-OSS",
          "buckets": [{"id": "cg-weekly", "remaining_fraction": claude}]}]
    if dao:
        g.reverse()
    if bool_bucket:
        g[0]["buckets"][0]["remaining_fraction"] = True
    data = {} if bo_groups else {"groups": {"x": g} if groups_dict else g}
    return json.dumps({"status": "SUCCESS", "num_turns": 0, "command": {"name": "usage", "data": data}})


class TinHieuChotCa(AssertionError):
    def __init__(self, ca, msg):
        super().__init__(f"{ca}: {msg}")
        self.ca = ca


class Ban:
    """Một bàn thử: thư mục tạm chứa agy giả, tl giả, nhật ký, tệp thứ tự agy và tệp llm-order."""

    def __init__(self, ten, modun):
        self.ten, self.modun = ten, modun
        self.d = Path(tempfile.mkdtemp(prefix="agyrt-"))
        (self.d / "agy_gia.py").write_text(AGY_GIA, encoding="utf-8")
        (self.d / "tl_gia.py").write_text(TL_GIA, encoding="utf-8")
        self.log = self.d / "log.jsonl"
        self.tep_agy = self.d / "agy.json"
        self.tep_llm = self.d / "llm.json"
        agy = self.d / ("agy_gia.cmd" if os.name == "nt" else "agy_gia")
        if os.name == "nt":
            agy.write_text(f'@"{sys.executable}" "{self.d / "agy_gia.py"}" %*\n', encoding="utf-8")
        else:
            agy.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{self.d / "agy_gia.py"}" "$@"\n', encoding="utf-8")
            agy.chmod(0o755)
        self.agy = agy
        self.pid_treo = []   # PID agy giả ở chế độ treo — giết hết khi dọn (CI đòi không còn con cháu sau khi bộ thoát)

    def env(self, **them):
        e = {k: v for k, v in os.environ.items() if not k.startswith(("TL_", "FAKE_", "GEMINI", "GOOGLE_API"))}
        e.update({"HOME": str(self.d), "USERPROFILE": str(self.d), "TL_AGY_ORDER_FILE": str(self.tep_agy),
                  "TL_LLM_ORDER_FILE": str(self.tep_llm), "TL_AGY_BIN": str(self.agy),
                  "TL_AGY_ROUTE_TL": json.dumps([sys.executable, str(self.d / "tl_gia.py")]),
                  "FAKE_LOG": str(self.log), "FAKE_MODELS_OUT": MODELS_OUT, "TL_CANH_THUONG": "thuong"})
        e.update({k: v for k, v in them.items() if v is not None})
        return e

    def usage(self, **kw):
        self.n_usage = getattr(self, "n_usage", 0) + 1   # mỗi lần một tệp: dựng sẵn nhiều biến thể không đè nhau
        p = self.d / f"usage-{self.n_usage}.json"
        p.write_text(usage_json(**kw), encoding="utf-8")
        return str(p)

    def chay(self, args, env, dau_vao=None):
        if self.log.exists():
            self.log.unlink()
        t0 = time.monotonic()
        try:
            p = subprocess.run([sys.executable, str(self.modun), *args], env=env, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=TRAN_CA,
                               **({"input": dau_vao} if dau_vao is not None else {"stdin": subprocess.DEVNULL}))
        except subprocess.TimeoutExpired:
            self._gom_pid()
            raise TinHieuChotCa(self.ten, f"agy_route treo qua {TRAN_CA}s voi {args}")
        nk = self._gom_pid()
        return p.returncode, p.stdout, p.stderr, nk, time.monotonic() - t0

    def _gom_pid(self):
        nk = [json.loads(x) for x in self.log.read_text(encoding="utf-8").splitlines()] if self.log.exists() else []
        self.pid_treo += [x["pid"] for x in nk if x["kieu"] == "pid_treo"]
        return nk

    def don(self):
        for pid in self.pid_treo:
            try:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=15)
                else:
                    os.kill(pid, 9)
            except (OSError, subprocess.SubprocessError):
                pass
        shutil.rmtree(self.d, ignore_errors=True)


def bang(ten, dk, msg):
    if not dk:
        raise TinHieuChotCa(ten, msg)


def _dem(nk, kieu):
    return sum(1 for x in nk if x["kieu"] == kieu)


def _dong_trang_thai(err):
    return [x for x in err.splitlines() if x.startswith("agy_route: duong=")]


# ─────────────────────────────── các ca (mỗi ca nhận một Ban) ───────────────────────────────

def ragy_thu_tu_uu_tien(b):
    t = "ragy_thu_tu_uu_tien"
    b.tep_agy.write_text('{"thu_tu": "api"}', encoding="utf-8")
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER="sub"))
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["api"] and json.loads(out)["nguon"].startswith("tep"),
         f"tep phai thang bien: {out}")
    b.tep_agy.unlink()
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER="api,sub"))
    bang(t, json.loads(out)["thu_tu"] == ["api", "sub"] and json.loads(out)["nguon"] == "bien TL_AGY_ORDER",
         f"bien: {out}")
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env())
    bang(t, json.loads(out)["thu_tu"] == ["sub", "api"] and json.loads(out)["nguon"] == "mac dinh", f"mac dinh: {out}")
    b.tep_agy.write_text('{"thu_tu": "sub"}', encoding="utf-8")
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "api", "--", "-p", "x"], b.env(TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 0 and _dem(nk, "models") == 0 and "nguon_thu_tu=co --thu-tu" in err, f"co phai thang tep: {err}")


def ragy_tep_hong_rc2(b):
    t = "ragy_tep_hong_rc2"
    for noi_dung in ("{khong json", "[]", '{"thu_tu": "sub,sub"}', '{"thu_tu": "x"}'):
        b.tep_agy.write_text(noi_dung, encoding="utf-8")
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 2 and nk == [], f"{noi_dung!r}: rc={rc} log={nk} err={err}")


def ragy_order_tach_tep_llm(b):
    t = "ragy_order_tach_tep_llm"
    goc = b'{"thu_tu": "api,sub", "canh": "LLM-ORDER-GIU-NGUYEN"}'
    b.tep_llm.write_bytes(goc)
    os.utime(b.tep_llm, (1_000_000_000, 1_000_000_000))
    rc1, _, _, _, _ = b.chay(["order", "api,sub"], b.env())
    sau_order = json.loads(b.tep_agy.read_text(encoding="utf-8")) if b.tep_agy.exists() else None
    b.chay(["exec", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    rc2, _, _, _, _ = b.chay(["order", "--reset"], b.env())
    bang(t, rc1 == 0 and sau_order == {"thu_tu": "api,sub"}, f"tep agy sau order: {sau_order}")
    bang(t, rc2 == 0 and not b.tep_agy.exists(), "tep agy con sau --reset")
    bang(t, b.tep_llm.read_bytes() == goc and int(b.tep_llm.stat().st_mtime) == 1_000_000_000,
         "tep llm-order bi dong toi")


def ragy_chua_dang_nhap_sang_api(b):
    t = "ragy_chua_dang_nhap_sang_api"
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    runs = [x for x in nk if x["kieu"] == "run"]
    bang(t, rc == 0 and len(runs) == 1 and runs[0]["argv"][:2] == ["--settings", '{"modelProvider":"gemini"}'],
         f"rc={rc} runs={runs} err={err}")
    bang(t, "duong=api" in err, f"phai chon api: {err}")


def ragy_het_han_muc_truoc(b):
    t = "ragy_het_han_muc_truoc"
    for gem, san, mong in ((0, None, "api"), (0.0166, None, "sub"), (0.0166, "0.05", "api")):
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"],
                                   b.env(FAKE_USAGE=b.usage(gem=gem), TL_AGY_SUB_SAN=san, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 0 and f"duong={mong}" in err and _dem(nk, "run") == 1, f"gem={gem} san={san}: {err}")


def ragy_chon_nhom(b):
    t = "ragy_chon_nhom"
    u = b.usage(gem=0, claude=0.65)
    rc, _, err, _, _ = b.chay(["exec", "--", "--model", "claude-sonnet-x", "-p", "x"],
                              b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, "duong=sub" in err and "nhom=Claude and GPT models" in err, f"--model claude: {err}")
    rc, _, err, _, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, "duong=api" in err, f"khong --model phai xet Gemini: {err}")
    for co in (["-p", "x", "--model", "claude-sonnet-x"], ["--model=claude-sonnet-x", "-p", "x"]):
        rc, _, err, _, _ = b.chay(["exec", "--", *co], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, "duong=sub" in err and "nhom=Claude and GPT models" in err, f"{co}: {err}")
    rc, _, err, _, _ = b.chay(["exec", "--", "--model", "khong-co", "-p", "x"], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, "duong=api" in err, f"model la phai xet Gemini: {err}")
    rc, _, err, _, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(gem=0, dao=True), TL_GEMINI_API_KEY=SEN_TL))
    bang(t, "duong=api" in err and "nhom=" in err, f"nhom Gemini dung sau van phai chon Gemini: {err}")


def ragy_usage_hong_van_sub(b):
    t = "ragy_usage_hong_van_sub"
    for u in ("rc2", "notjson", b.usage(bo_groups=True), b.usage(groups_dict=True), "rc2body:" + b.usage(gem=0),
              b.usage(bool_bucket=True)):
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 0 and "duong=sub" in err and "han_muc=KHONG_DO_DUOC" in err, f"{u}: {err}")


def ragy_loi_sau_khi_chay_dung(b):
    t = "ragy_loi_sau_khi_chay_dung"
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "quota exceeded"],
                               b.env(FAKE_USAGE=b.usage(), FAKE_RUN_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    runs = [x for x in nk if x["kieu"] == "run"]
    bang(t, rc == 4 and len(runs) == 1 and "--settings" not in runs[0]["argv"], f"rc={rc} runs={runs}")
    bang(t, "--thu-tu api" in err, f"thieu lenh chay lai: {err}")


def ragy_env_khoa(b):
    t = "ragy_env_khoa"
    e = dict(TL_GEMINI_API_KEY=SEN_TL, GEMINI_API_KEY=SEN_GEM, GOOGLE_API_KEY=SEN_GOO)
    if os.name != "nt":   # Windows tự gộp hoa thường; trên POSIX dựng biến chữ thường để đo bộ lọc
        e["gemini_api_key"] = SEN_GEM
    _, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), **e))
    for x in nk:   # models, usage, run của đường sub
        bang(t, x["khoa_thuong"] == [], f"bien khoa chu thuong lot sang sub: {x['khoa_thuong']}")
        bang(t, x["env"]["GEMINI_API_KEY"] is None and x["env"]["GOOGLE_API_KEY"] is None
             and x["env"]["TL_GEMINI_API_KEY"] is None and x["env"]["TL_CANH_THUONG"] == "thuong", f"sub: {x}")
    _, _, _, nk, _ = b.chay(["exec", "--thu-tu", "api", "--", "-p", "x"], b.env(**e))
    runs = [x for x in nk if x["kieu"] == "run"]
    bang(t, len(runs) == 1 and runs[0]["env"] == {"GEMINI_API_KEY": SEN_TL, "GOOGLE_API_KEY": None,
                                                  "TL_GEMINI_API_KEY": None, "TL_CANH_THUONG": "thuong"},
         f"api: {runs}")


def ragy_khong_in_khoa(b):
    t = "ragy_khong_in_khoa"
    e = dict(TL_GEMINI_API_KEY=SEN_TL, GEMINI_API_KEY=SEN_GEM, GOOGLE_API_KEY=SEN_GOO)
    bo = (([], dict(FAKE_MODELS_RC="1")), ([], dict(FAKE_USAGE="rc2")), ([], dict(FAKE_USAGE=b.usage(gem=0))),
          ([], dict(FAKE_USAGE=b.usage(), FAKE_RUN_RC="1")), (["--thu-tu", "api"], {}))
    for co, them in bo:
        _, out, err, _, _ = b.chay(["exec", *co, "--", "-p", "x"], b.env(**e, **them))
        bang(t, len(_dong_trang_thai(err)) == 1, f"phai co dung mot dong trang thai: {them} {err}")
        bang(t, not any(s in out + err for s in SEN_ALL), f"lo gia tri khoa: {them}")


def ragy_api_qua_agent_creds(b):
    t = "ragy_api_qua_agent_creds"
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "api", "--", "-p", "x"], b.env())
    tl = [x for x in nk if x["kieu"] == "tl"]
    runs = [x for x in nk if x["kieu"] == "run"]
    bang(t, rc == 0 and len(tl) == 1 and tl[0]["argv"][:3] == ["agent-creds-exec", "--gemini", "--"],
         f"phai qua agent-creds-exec: {nk}")
    bang(t, len(runs) == 1 and runs[0]["env"]["GEMINI_API_KEY"] == SEN_AC, f"khoa tu agent-creds: {runs}")


def ragy_it_lan_do(b):
    t = "ragy_it_lan_do"
    for co in ([], ["--model", "claude-sonnet-x"]):
        _, _, err, nk, _ = b.chay(["exec", "--", *co, "-p", "x"], b.env(FAKE_USAGE=b.usage(), TL_GEMINI_API_KEY=SEN_TL))
        bang(t, [x["kieu"] for x in nk] == ["models", "usage", "run"], f"{co}: {[x['kieu'] for x in nk]}")


def ragy_chua_dang_nhap_khong_treo(b):
    t = "ragy_chua_dang_nhap_khong_treo"
    rc, _, err, nk, dt = b.chay(["exec", "--", "-p", "x"],
                                b.env(FAKE_MODELS_RC="1", FAKE_USAGE="hang", TL_AGY_USAGE_TIMEOUT="20",
                                      TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 0 and _dem(nk, "usage") == 0 and "duong=api" in err and dt < 20, f"rc={rc} dt={dt:.1f} {nk}")


def ragy_usage_treo_sau_dang_nhap(b):
    t = "ragy_usage_treo_sau_dang_nhap"
    rc, _, err, nk, dt = b.chay(["exec", "--", "-p", "x"],
                                b.env(FAKE_USAGE="hang", TL_AGY_USAGE_TIMEOUT="2", TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 0 and "duong=sub" in err and "han_muc=KHONG_DO_DUOC" in err and dt < 20, f"rc={rc} dt={dt:.1f}")
    if os.name != "nt":   # POSIX: tiến trình /usage treo phải đã bị giết (review lượt 8); Windows không có os.kill(pid, 0) tin cậy
        pids = [x["pid"] for x in nk if x["kieu"] == "pid_treo"]
        con_song = []
        for pid in pids:
            try:
                os.kill(pid, 0)
                con_song.append(pid)
            except OSError:
                pass
        bang(t, len(pids) == 1 and con_song == [], f"tien trinh /usage treo con song: {pids} {con_song}")


def ragy_khong_chay_duoc_agy(b):
    t = "ragy_khong_chay_duoc_agy"
    e = b.env(TL_GEMINI_API_KEY=SEN_TL)
    e.pop("TL_AGY_BIN")
    e["PATH"] = str(b.d / "khong-co-agy")
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], e)
    bang(t, rc == 127 and nk == [] and "khong tim thay agy" in err, f"khong co agy: rc={rc} {err}")
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "api", "--", "-p", "x"],
                               b.env(TL_GEMINI_API_KEY=SEN_TL, TL_AGY_BIN=str(b.d / "khong-ton-tai")))
    bang(t, rc == 4 and "khong chay duoc" in err and len(_dong_trang_thai(err)) == 1, f"OSError: rc={rc} {err}")


def ragy_order_bien(b):
    t = "ragy_order_bien"
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER=" api , sub "))
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["api", "sub"], f"dau cach: {out}")
    rc, _, err, _, _ = b.chay(["order", "--reset", "sub"], b.env())
    bang(t, rc == 2 and "--reset khong di cung" in err, f"--reset kem gia tri: rc={rc}")
    rc, _, err, _, _ = b.chay(["order", "--reset"], b.env())
    bang(t, rc == 0 and "khong co tep" in err, f"--reset khi chua co tep: rc={rc} {err}")


def ragy_loi_cau_hinh(b):
    t = "ragy_loi_cau_hinh"
    k = dict(TL_GEMINI_API_KEY=SEN_TL, FAKE_USAGE=b.usage())
    b.tep_agy.write_text('{"thu_tu": 1}', encoding="utf-8")
    rc, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(**k))
    bang(t, rc == 2 and nk == [], f"thu_tu khong phai chuoi: rc={rc}")
    rc, _, _, _, _ = b.chay(["order", "--json"], b.env())
    bang(t, rc == 2, f"order voi tep hong: rc={rc}")
    b.tep_agy.unlink()
    for san in ("2", "abc"):
        rc, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(TL_AGY_SUB_SAN=san, **k))
        bang(t, rc == 2 and _dem(nk, "run") == 0, f"san={san}: rc={rc}")
    rc, _, _, nk, _ = b.chay(["exec", "--thu-tu", "api", "--", "-p", "x"], b.env(TL_AGY_ROUTE_TL='"x"'))
    bang(t, rc == 2 and nk == [], f"TL_AGY_ROUTE_TL sai: rc={rc}")
    rc, _, _, nk, _ = b.chay(["exec", "x"], b.env(**k))
    bang(t, rc == 2 and nk == [], f"thieu --: rc={rc}")
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "sub", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", **k))
    bang(t, rc == 3 and _dem(nk, "run") == 0 and "khong duong nao" in err, f"khong duong nao: rc={rc}")
    rc, out, _, _, _ = b.chay(["order"], b.env())
    bang(t, rc == 0 and out.startswith("thu tu agy hieu luc: sub,api"), f"order dang chu: {out}")


def ragy_do_kenh_dong_stdin_va_tl_mac_dinh(b):
    t = "ragy_do_kenh_dong_stdin_va_tl_mac_dinh"
    _, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), TL_GEMINI_API_KEY=SEN_TL),
                            dau_vao="DU-LIEU-CUA-NGUOI-DUNG\n")
    do = [x for x in nk if x["kieu"] in ("models", "usage")]
    bang(t, len(do) == 2 and all(x["stdin"] == "" for x in do), f"models//usage phai co stdin dong: {do}")
    # Tiến trình con riêng (lượt 5): không nạp mô-đun vào tiến trình đo, không bắt Exception trong ca.
    p = subprocess.run([sys.executable, "-c", "import importlib.util, json, sys; "
                        "s = importlib.util.spec_from_file_location('agy_route_kiem', sys.argv[1]); "
                        "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                        "print(json.dumps(m._lenh_tl({})))", str(b.modun)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TRAN_CA,
                       stdin=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if not k.startswith("TL_")})
    lenh = json.loads(p.stdout) if p.returncode == 0 else None
    bang(t, isinstance(lenh, list) and len(lenh) == 2 and lenh[0] == sys.executable
         and lenh[1].replace("\\", "/").endswith("scripts/tl.py"), f"tl mac dinh: rc={p.returncode} {p.stdout!r}")


CA = [ragy_thu_tu_uu_tien, ragy_tep_hong_rc2, ragy_order_tach_tep_llm, ragy_chua_dang_nhap_sang_api,
      ragy_het_han_muc_truoc, ragy_chon_nhom, ragy_usage_hong_van_sub, ragy_loi_sau_khi_chay_dung, ragy_env_khoa,
      ragy_khong_in_khoa, ragy_api_qua_agent_creds, ragy_it_lan_do, ragy_chua_dang_nhap_khong_treo,
      ragy_usage_treo_sau_dang_nhap, ragy_khong_chay_duoc_agy, ragy_order_bien, ragy_loi_cau_hinh,
      ragy_do_kenh_dong_stdin_va_tl_mac_dinh]

# (tên, chuỗi cũ — phải xuất hiện ĐÚNG MỘT lần, chuỗi mới, ca đích) — cột "đột biến" của spec mục 6.
DB = [
    ("N1_bien_thang_tep", 'if d is not None and "thu_tu" in d:',
     'if d is not None and "thu_tu" in d and not (env.get(BIEN_THU_TU) or "").strip():', "ragy_thu_tu_uu_tien"),
    ("N2_tep_hong_lui_mac_dinh",
     'raise LoiCauHinh(f"tep thu tu agy {tep} hong ({type(e).__name__}) — sua hoac `order --reset`") from e',
     "return None", "ragy_tep_hong_rc2"),
    ("N2_trung_duong_lot", "len(set(ds)) != len(ds)", "False", "ragy_tep_hong_rc2"),
    ("N3_dung_tep_llm", 'return Path(env.get(BIEN_TEP) or',
     'return Path(env.get("TL_LLM_ORDER_FILE") or env.get(BIEN_TEP) or', "ragy_order_tach_tep_llm"),
    ("N4_bo_nhanh_chua_dang_nhap", '    if rc != 0:\n        return {"dung": False',
     '    if False:\n        return {"dung": False', "ragy_chua_dang_nhap_sang_api"),
    ("N5_so_sanh_nghiem", "if thap <= san:", "if thap < san:", "ragy_het_han_muc_truoc"),
    ("N5_bo_bien_san", "tho, nguon = env.get(BIEN_SAN), BIEN_SAN", "tho, nguon = None, BIEN_SAN",
     "ragy_het_han_muc_truoc"),
    ("N6_bo_qua_model", "    if model:\n        ten = None", "    if False:\n        ten = None", "ragy_chon_nhom"),
    ("N7_usage_hong_sang_api", 'return {"dung": True, "ly_do": f"/usage khong do duoc',
     'return {"dung": False, "ly_do": f"/usage khong do duoc', "ragy_usage_hong_van_sub"),
    ("N8_chuyen_duong_sau_khi_chay", "        if rc == 0:\n            return 0\n",
     '        if rc == 0:\n            return 0\n        if duong == "sub":\n            continue\n',
     "ragy_loi_sau_khi_chay_dung"),
    ("N9_bo_mot_ten_go", 'KHOA_GO = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY")',
     'KHOA_GO = ("GEMINI_API_KEY", "TL_GEMINI_API_KEY")', "ragy_env_khoa"),
    ("R2_loc_phan_biet_hoa_thuong", "if k.upper() not in KHOA_GO", "if k not in KHOA_GO", "ragy_env_khoa"),
    ("R2_tep_khong_phai_object", "    if not isinstance(d, dict):\n", "    if False:\n", "ragy_tep_hong_rc2"),
    ("N9_chi_go_o_sub", "if k.upper() not in KHOA_GO}",
     'if duong == "api" or k.upper() not in KHOA_GO}', "ragy_env_khoa"),
    ("N10_in_env", "        sys.stderr.flush()\n",
     '        print(f"agy_route: env {env}", file=sys.stderr)\n        sys.stderr.flush()\n', "ragy_khong_in_khoa"),
    ("N10_bo_dong_trang_thai",
     '        print(f"agy_route: duong={duong} nhom={nhom} han_muc={han_muc} nguon_thu_tu={nguon}", file=sys.stderr)\n',
     "", "ragy_khong_in_khoa"),
    ("N11_api_khong_khoa", 'if "GEMINI_API_KEY" not in env:', "if False:", "ragy_api_qua_agent_creds"),
    ("N14_goi_models_hai_lan", "    san = doc_san(env_cha)\n",
     '    san = doc_san(env_cha)\n    _chay([agy, "models"], env, MODELS_TIMEOUT)\n', "ragy_it_lan_do"),
    ("N18_usage_truoc_models", '    rc, models_ra = _chay([agy, "models"], env, MODELS_TIMEOUT)\n',
     '    _chay([agy, "-p", "/usage", "--output-format", "json"], env, None)\n'
     '    rc, models_ra = _chay([agy, "models"], env, MODELS_TIMEOUT)\n', "ragy_chua_dang_nhap_khong_treo"),
    ("P3_bo_rc127", "    if not agy:\n", "    if False:\n", "ragy_khong_chay_duoc_agy"),
    ("P3_oserror_rc0", "        return 4\n        if rc == 0:", "        return 0\n        if rc == 0:", "ragy_khong_chay_duoc_agy"),
    ("R3_bo_bo_dau_cach", '(gia_tri or "").replace(" ", "")', '(gia_tri or "")', "ragy_order_bien"),
    ("R3_reset_nhan_gia_tri", "            if a.thu_tu is not None:\n", "            if False:\n", "ragy_order_bien"),
    ("R3_xoa_khong_kiem_ton_tai", "    if tep.exists() or tep.is_symlink():\n        tep.unlink()",
     "    if True:\n        tep.unlink()", "ragy_order_bien"),
    ("R4_thu_tu_khong_chuoi", '        if not isinstance(d["thu_tu"], str):\n', "        if False:\n", "ragy_loi_cau_hinh"),
    ("R4_san_ngoai_mien", "    if not 0 <= san <= 1:\n", "    if False:\n", "ragy_loi_cau_hinh"),
    ("R4_tl_cmd_sai", "        if not (isinstance(ds, list) and ds and all(isinstance(x, str) for x in ds)):\n",
     "        if False:\n", "ragy_loi_cau_hinh"),
    ("R4_rc3", "    return 3\n", "    return 0\n", "ragy_loi_cau_hinh"),
    ("R4_thieu_gach", '    if doi_so[:1] != ["--"] or len(doi_so) < 2:\n', "    if False:\n", "ragy_loi_cau_hinh"),
    ("R4_order_luon_json", "    if a.json:\n", "    if True:\n", "ragy_loi_cau_hinh"),
    ("R4_model_sau", '        if x == "--model" and i + 1 < len(doi_so):\n', "        if True:\n", "ragy_chon_nhom"),
    ("R4_model_bang", '        if x.startswith("--model="):\n', "        if False:\n", "ragy_chon_nhom"),
    ("R4_model_la", "        if ten:\n", "        if True:\n", "ragy_chon_nhom"),
    ("R4_nhom_dau_tien", '        if isinstance(g, dict) and g.get("name") == NHOM_MAC_DINH:\n', "        if True:\n",
     "ragy_chon_nhom"),
    ("R4_usage_rc_bo_qua", "        if rc != 0:\n            raise ValueError", "        if False:\n            raise ValueError",
     "ragy_usage_hong_van_sub"),
    ("R4_bucket_bool", "        if not fr or not all(", "        if False and not all(", "ragy_usage_hong_van_sub"),
    ("R5_do_khong_dong_stdin", "stdin=subprocess.DEVNULL, stdout=ra", "stdin=None, stdout=ra",
     "ragy_do_kenh_dong_stdin_va_tl_mac_dinh"),
    ("R5_tl_mac_dinh", "    if tho:\n", "    if True:\n", "ragy_do_kenh_dong_stdin_va_tl_mac_dinh"),
    ("R8_bo_kill_truc_tiep", "    try:\n        proc.kill()\n", "    try:\n        pass\n", "ragy_usage_treo_sau_dang_nhap"),
    ("N19_bo_tran_usage", '"--output-format", "json"], env, tran)', '"--output-format", "json"], env, None)',
     "ragy_usage_treo_sau_dang_nhap"),
]


# Đột biến chỉ có nghĩa trên POSIX: Windows tự gộp tên biến môi trường không phân biệt hoa thường, nên ca
# `ragy_env_khoa` không dựng được biến chữ thường và đột biến là TƯƠNG ĐƯƠNG trên nền ấy (đo ASUS-LAPTOP 20-12-2026).
CHI_POSIX = {"R2_loc_phan_biet_hoa_thuong"}


def chay_ca(ca, modun):
    b = Ban(ca.__name__, modun)
    try:
        ca(b)
        return None
    except TinHieuChotCa as e:
        return e
    except Exception as e:   # lỗi giàn ≠ tín hiệu của ca: KHÔNG đổi thành TinHieuChotCa
        return e
    finally:
        b.don()


def main():
    nguon = MODUN_GOC.read_text(encoding="utf-8")
    qua, hong = 0, []
    for ca in CA:
        loi = chay_ca(ca, MODUN_GOC)
        if loi is None:
            qua += 1
        else:
            hong.append(f"{ca.__name__}: {type(loi).__name__}: {loi}")
    for h in hong:
        print("CA HONG", h)
    ten_ca = {c.__name__: c for c in CA}
    giet, song, bo_qua = 0, [], []
    for ten, cu, moi, dich in DB:
        if ten in CHI_POSIX and os.name == "nt":
            bo_qua.append(ten)   # KHÔNG tính là giết: tương đương trên Windows, trừ khỏi mẫu số — xem CHI_POSIX
            continue
        if nguon.count(cu) != 1 or dich not in ten_ca:
            song.append(f"{ten}: chuoi cu xuat hien {nguon.count(cu)} lan / ca dich {dich} khong co")
            continue
        d = Path(tempfile.mkdtemp(prefix="agyrt-mut-"))
        try:
            m = d / "agy_route.py"
            m.write_text(nguon.replace(cu, moi), encoding="utf-8")
            loi = chay_ca(ten_ca[dich], m)
            if isinstance(loi, TinHieuChotCa) and loi.ca == dich:
                giet += 1
            else:
                song.append(f"{ten}: {type(loi).__name__ if loi else 'ca dich van XANH'}")
        finally:
            shutil.rmtree(d, ignore_errors=True)
    for s in song:
        print("DOT BIEN SONG", s)
    for ten in bo_qua:
        print("DOT BIEN BO QUA (chi POSIX)", ten)
    print(f"agy_route tests: {qua}/{len(CA)} ca QUA · {giet}/{len(DB) - len(bo_qua)} dot bien GIET")
    return 0 if qua == len(CA) and giet == len(DB) - len(bo_qua) else 1


if __name__ == "__main__":
    sys.exit(main())

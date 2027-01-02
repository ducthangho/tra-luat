#!/usr/bin/env python3
"""Phản chứng cho `agy_route.py` (packet #1802, spec r8 mục 6).

agy GIẢ và tl GIẢ là script Python ghi NHẬT KÝ từng lời gọi (argv + các biến khoá) — đồ giả mô phỏng trạng thái,
không diễn kịch bản. Mọi ca trừ `ragy_tao_ban_nguon_chi_doc` chạy `agy_route.py` thật trong tiến trình con; ca ấy chỉ kiểm giàn `Ban.tao_ban` tại chỗ. Bảng đột biến chạy trên BẢN SAO TẠM; một
đột biến chỉ tính GIẾT khi ca đích ném `TinHieuChotCa` mang ĐÚNG TÊN nó (mã triển khai không ném được lớp này).
Dòng tổng duy nhất: `agy_route tests: N/N ca QUA · M/M dot bien GIET` (khớp mẫu `MOI` trong ci_dang_ky_test.py).
"""
import ast
import hashlib
import json
import os
import shutil
import stat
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
SEN_LOI = "SENTINEL-STDERR-AGY-4c1d"     # stderr của agy giả: chỉ để phân loại, không được ra ngoài
SEN_ALL = (SEN_TL, SEN_GEM, SEN_GOO, SEN_AC)
SEN_ENV = "SENTINEL-ENV-MAY-8d2a"        # có sẵn trong `Ban.env()`: env không được vào argv của tiến trình con
TRAN_CA = 40                             # giây cho MỘT lần chạy agy_route (agy giả treo ⇒ ca ĐỎ, không treo bộ test)
MSG_CHI_DOC = "ban sao helper B1 mat quyen ghi cua chu (S_IWUSR)"

AGY_GIA = r'''
import json, os, sys, time
a = sys.argv[1:]
kieu = "version" if a == ["--version"] else ("models" if "models" in a else ("usage" if "/usage" in a else "run"))
stdin = sys.stdin.read() if kieu not in ("run", "version") and sys.stdin else ""
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps({"kieu": kieu, "argv": a, "cwd": os.getcwd(), "env": {k: os.environ.get(k) for k in
        ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY", "TL_CANH_THUONG")}, "stdin": stdin,
        "cam": sorted(k for k in os.environ if k.upper() in ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID",
            "GOOGLE_GENAI_USE_VERTEXAI", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_API_KEY",
            "GOOGLE_GENERATIVE_AI_API_KEY", "GEMINI_ACCESS_TOKEN", "AGY_ADC_AUTH", "CLOUD_CODE_URL")
            or k.upper().startswith("AGY_LLM_GATEWAY")),
        "khoa_thuong": sorted(k for k in os.environ if k != k.upper() and k.upper() in
                              ("GEMINI_API_KEY", "GOOGLE_API_KEY", "TL_GEMINI_API_KEY"))}) + "\n")
if kieu == "version":
    sys.stdout.write(os.environ.get("FAKE_VERSION_OUT", "1.6.0\n"))
    sys.exit(int(os.environ.get("FAKE_VERSION_RC", "0")))
if kieu == "models":
    sys.stderr.write(os.environ.get("FAKE_MODELS_ERR", ""))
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
        self.cwd_sach = self.d / "cwd-sach"
        self.cwd_sach.mkdir()
        self.pid_treo = []   # PID agy giả ở chế độ treo — giết hết khi dọn (CI đòi không còn con cháu sau khi bộ thoát)

    def env(self, **them):
        e = {k: v for k, v in os.environ.items() if not k.startswith(("TL_", "FAKE_", "GEMINI", "GOOGLE_"))
             and k not in ("HOMEDRIVE", "HOMEPATH")}
        e.update({"HOME": str(self.d), "USERPROFILE": str(self.d), "TL_AGY_ORDER_FILE": str(self.tep_agy),
                  "TL_LLM_ORDER_FILE": str(self.tep_llm), "TL_AGY_BIN": str(self.agy),
                  "TL_AGY_ROUTE_TL": json.dumps([sys.executable, str(self.d / "tl_gia.py")]),
                  "FAKE_LOG": str(self.log), "FAKE_MODELS_OUT": MODELS_OUT, "TL_CANH_THUONG": "thuong", "CANH_ENV": SEN_ENV})
        e.update({k: v for k, v in them.items() if v is not None})
        return e

    def usage(self, **kw):
        self.n_usage = getattr(self, "n_usage", 0) + 1   # mỗi lần một tệp: dựng sẵn nhiều biến thể không đè nhau
        p = self.d / f"usage-{self.n_usage}.json"
        p.write_text(usage_json(**kw), encoding="utf-8")
        return str(p)

    def tao_ban(self, ten="o2", p0='"P0-TEST"', o2="O2_GIOI_HAN_DA_KHAI", tc="None", co_b1=True, nguon_b1=None):
        goc = self.d / f"ban-{ten}"
        tep = goc / ".claude" / "dev" / "agy_route.py"
        tep.parent.mkdir(parents=True, exist_ok=True)
        nd = Path(self.modun).read_text(encoding="utf-8")
        neo = "O2_CHAP_NHAN = _CWD_CHAY = None\n"   # gán lại ngay SAU ba hằng thật, nên bản này không phụ thuộc giá trị chúng
        bang(self.ten, nd.count(neo) == 1, f"mat neo hang P0/O2: {nd.count(neo)}")
        tep.write_text(nd.replace(neo, f"{neo}P0_BIEN_BAN = {p0}\nO2_CHAP_NHAN = {o2}\nTANG_CUONG_SETTINGS = {tc}\n"), encoding="utf-8")
        if co_b1:
            (goc / "ops").mkdir(exist_ok=True)
            if nguon_b1 is None:
                nguon_b1 = GOC.parents[1] / "ops" / "cloud_agent_creds.py"
            shutil.copyfile(nguon_b1, goc / "ops" / "cloud_agent_creds.py")
        return tep

    def chay_o2(self, args, env, dau_vao=None, cwd=None):
        if not hasattr(self, "_modun_o2"):
            self._modun_o2 = self.tao_ban("o2")
        return self.chay(args, env, dau_vao=dau_vao, modun=self._modun_o2, cwd=self.cwd_sach if cwd is None else cwd)

    def chay(self, args, env, dau_vao=None, modun=None, cwd=None):
        if self.log.exists():
            self.log.unlink()
        t0 = time.monotonic()
        try:
            p = subprocess.run([sys.executable, str(modun or self.modun), *args], env=env, cwd=self.cwd_sach if cwd is None else cwd,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TRAN_CA,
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


def _goi_con(b, ma, vao, *doi_so, **kw):
    """Chạy `python -c ma`, trao `vao` qua stdin. Env của máy chạy test có thể mang bí mật và dài quá trần dòng lệnh Windows nên không được vào `doi_so`."""
    bang(b.ten, SEN_ENV not in str(doi_so), "env cua may chay test lot vao argv")
    return subprocess.run([sys.executable, "-c", ma, *doi_so], input=json.dumps(vao), capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=TRAN_CA, **{"cwd": b.cwd_sach, **kw})


def _dem(nk, kieu):
    return sum(1 for x in nk if x["kieu"] == kieu)


def _dong_trang_thai(err):
    return [x for x in err.splitlines() if x.startswith("agy_route: duong=")]


# ─────────────────────────────── các ca (mỗi ca nhận một Ban) ───────────────────────────────

def ragy_thu_tu_uu_tien(b):
    t = "ragy_thu_tu_uu_tien"
    b.tep_agy.write_text('{"thu_tu": "sub"}', encoding="utf-8")
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER="sub"))
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["sub"] and json.loads(out)["nguon"].startswith("tep"),
         f"tep phai thang bien: {out}")
    b.tep_agy.unlink()
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER="sub"))
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["sub"] and json.loads(out)["nguon"] == "bien TL_AGY_ORDER",
         f"bien: {out}")
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env())
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["sub"] and json.loads(out)["nguon"] == "mac dinh",
         f"mac dinh: {out}")
    for bien_sai in ("api", "", "   "):
        rc, _, _, nk, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER=bien_sai))
        bang(t, rc == 2 and nk == [], f"bien hien dien sai {bien_sai!r}: rc={rc}")
    b.tep_agy.write_text('{"thu_tu": "sub"}', encoding="utf-8")
    rc, _, err, nk, _ = b.chay_o2(["exec", "--thu-tu", "sub", "--", "-p", "x"], b.env(TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 0 and _dem(nk, "models") == 1 and _dem(nk, "tl") == 0 and "nguon_thu_tu=co --thu-tu" in err,
         f"co phai thang tep: {err}")
    # A4: cấu hình cũ còn `api` phải bị phát hiện dù nguồn ưu tiên hơn ghi `sub`; lỗi nêu đúng nguồn sai
    for co, tep, bien, chu in ((["--thu-tu", "sub"], "sub,api", None, "tep "), (["--thu-tu", "sub"], None, "api,sub", "bien "),
                               ([], "sub", "api,sub", "bien ")):
        b.tep_agy.unlink(missing_ok=True)
        if tep: b.tep_agy.write_text(json.dumps({"thu_tu": tep}), encoding="utf-8")
        rc, _, err, nk, _ = b.chay_o2(["exec", *co, "--", "-p", "x"], b.env(TL_AGY_ORDER=bien))
        bang(t, rc == 2 and nk == [] and f"agy_route: {chu}" in err, f"nguon cu bi che {co} {tep} {bien}: rc={rc} {nk} {err}")


def ragy_tep_hong_rc2(b):
    t = "ragy_tep_hong_rc2"
    for noi_dung in ("{khong json", "[]", '{"thu_tu": "sub,sub"}', '{"thu_tu": "x"}',
                     '{"thu_tu": "api"}', '{"thu_tu": "sub,api"}', '{"thu_tu": "api,sub"}'):
        b.tep_agy.write_text(noi_dung, encoding="utf-8")
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 2 and nk == [], f"{noi_dung!r}: rc={rc} log={nk} err={err}")


def ragy_order_tach_tep_llm(b):
    t = "ragy_order_tach_tep_llm"
    goc = b'{"thu_tu": "api,sub", "canh": "LLM-ORDER-GIU-NGUYEN"}'
    b.tep_llm.write_bytes(goc)
    os.utime(b.tep_llm, (1_000_000_000, 1_000_000_000))
    rc1, _, _, _, _ = b.chay(["order", "sub"], b.env())
    sau_order = json.loads(b.tep_agy.read_text(encoding="utf-8")) if b.tep_agy.exists() else None
    rc_api, _, _, _, _ = b.chay(["order", "api,sub"], b.env())
    sau_api = json.loads(b.tep_agy.read_text(encoding="utf-8")) if b.tep_agy.exists() else None
    rc_exec, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    rc2, _, _, _, _ = b.chay(["order", "--reset"], b.env())
    bang(t, rc1 == 0 and sau_order == {"thu_tu": "sub"}, f"tep agy sau order: {sau_order}")
    bang(t, rc_api == 2 and sau_api == {"thu_tu": "sub"}, f"order api phai bi tu choi khong ghi de: {rc_api} {sau_api}")
    bang(t, rc_exec == 3 and _dem(nk, "tl") == 0 and _dem(nk, "run") == 0, f"exec khi models loi: {rc_exec} {nk}")
    bang(t, rc2 == 0 and not b.tep_agy.exists(), "tep agy con sau --reset")
    bang(t, b.tep_llm.read_bytes() == goc and int(b.tep_llm.stat().st_mtime) == 1_000_000_000,
         "tep llm-order bi dong toi")


def ragy_chua_dang_nhap_dung_rc3(b):
    t = "ragy_chua_dang_nhap_dung_rc3"
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 3 and _dem(nk, "run") == 0 and _dem(nk, "tl") == 0 and _dem(nk, "usage") == 0,
         f"rc={rc} nk={nk} err={err}")
    bang(t, "khong duong nao" in err and "api" not in err.lower(), f"phai dung rc 3 khong goi api: {err}")


def ragy_het_han_muc_truoc(b):
    t = "ragy_het_han_muc_truoc"
    for gem, san, rc_mong, chu in ((0, None, 3, "khong duong nao"),
                                   (0.0166, None, 0, "duong=sub"),
                                   (0.0166, "0.05", 3, "khong duong nao")):
        rc, _, err, nk, _ = b.chay_o2(["exec", "--", "-p", "x"],
                                      b.env(FAKE_USAGE=b.usage(gem=gem), TL_AGY_SUB_SAN=san, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == rc_mong and chu in err and _dem(nk, "tl") == 0
             and _dem(nk, "run") == (1 if rc_mong == 0 else 0), f"gem={gem} san={san}: rc={rc} {err}")


def ragy_chon_nhom(b):
    t = "ragy_chon_nhom"
    u = b.usage(gem=0, claude=0.65)
    rc, _, err, nk, _ = b.chay_o2(["exec", "--", "--model", "claude-sonnet-x", "-p", "x"],
                                  b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 0 and "duong=sub" in err and "nhom=Claude and GPT models" in err, f"--model claude: {err}")
    rc, _, err, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 3 and _dem(nk, "run") == 0 and _dem(nk, "tl") == 0 and "Gemini Models" in err,
         f"khong --model phai xet Gemini va dung rc 3: {err}")
    for co in (["-p", "x", "--model", "claude-sonnet-x"], ["--model=claude-sonnet-x", "-p", "x"]):
        rc, _, err, _, _ = b.chay_o2(["exec", "--", *co], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 0 and "duong=sub" in err and "nhom=Claude and GPT models" in err, f"{co}: {err}")
    rc, _, err, nk, _ = b.chay_o2(["exec", "--", "--model", "khong-co", "-p", "x"],
                                  b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 3 and _dem(nk, "run") == 0, f"model la phai xet Gemini va dung rc 3: {err}")
    rc, _, err, nk, _ = b.chay_o2(["exec", "--", "-p", "x"],
                                  b.env(FAKE_USAGE=b.usage(gem=0, dao=True), TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 3 and _dem(nk, "run") == 0 and "Gemini Models" in err,
         f"nhom Gemini dung sau van phai chon Gemini: {err}")


def ragy_usage_hong_van_sub(b):
    t = "ragy_usage_hong_van_sub"
    for u in ("rc2", "notjson", b.usage(bo_groups=True), b.usage(groups_dict=True), "rc2body:" + b.usage(gem=0),
              b.usage(bool_bucket=True)):
        rc, _, err, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=u, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 0 and "duong=sub" in err and "han_muc=KHONG_DO_DUOC" in err and _dem(nk, "tl") == 0,
             f"{u}: {err}")


def ragy_loi_sau_khi_chay_dung(b):
    t = "ragy_loi_sau_khi_chay_dung"
    rc, _, err, nk, _ = b.chay_o2(["exec", "--", "-p", "quota exceeded"],
                                  b.env(FAKE_USAGE=b.usage(), FAKE_RUN_RC="1", TL_GEMINI_API_KEY=SEN_TL))
    runs = [x for x in nk if x["kieu"] == "run"]
    bang(t, rc == 4 and len(runs) == 1 and "--settings" not in runs[0]["argv"] and _dem(nk, "tl") == 0,
         f"rc={rc} runs={runs}")
    bang(t, "--thu-tu api" not in err and "api" not in err.lower(), f"cam nhac chay lai bang api: {err}")


def ragy_env_khoa(b):
    t = "ragy_env_khoa"
    e = dict(TL_GEMINI_API_KEY=SEN_TL, GEMINI_API_KEY=SEN_GEM, GOOGLE_API_KEY=SEN_GOO)
    e.update(dict.fromkeys(("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID", "GOOGLE_GENAI_USE_VERTEXAI", "GOOGLE_APPLICATION_CREDENTIALS",
                            "GOOGLE_GENAI_API_KEY", "GOOGLE_GENERATIVE_AI_API_KEY", "GEMINI_ACCESS_TOKEN", "AGY_LLM_GATEWAY_URL",
                            "AGY_LLM_GATEWAY_API_KEY", "AGY_ADC_AUTH", "CLOUD_CODE_URL"), SEN_GEM))
    if os.name != "nt":   # Windows tự gộp hoa thường; trên POSIX dựng biến chữ thường để đo bộ lọc
        e.update(gemini_api_key=SEN_GEM, tl_master_key=SEN_GEM)
    rc, _, _, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), **e))
    bang(t, rc == 0 and _dem(nk, "tl") == 0, f"rc={rc} nk={nk}")
    for x in nk:   # version, models, usage, run của đường sub
        bang(t, x["cam"] == [], f"khoa goc/bien tro goi/bien Google lot vao agy: {x['kieu']} {x['cam']}")
        bang(t, x["khoa_thuong"] == [], f"bien khoa chu thuong lot sang sub: {x['khoa_thuong']}")
        bang(t, x["env"]["GEMINI_API_KEY"] is None and x["env"]["GOOGLE_API_KEY"] is None
             and x["env"]["TL_GEMINI_API_KEY"] is None and x["env"]["TL_CANH_THUONG"] == "thuong", f"sub: {x}")


def ragy_khong_in_khoa(b):
    t = "ragy_khong_in_khoa"
    e = dict(TL_GEMINI_API_KEY=SEN_TL, GEMINI_API_KEY=SEN_GEM, GOOGLE_API_KEY=SEN_GOO)
    bo = (([], dict(FAKE_MODELS_RC="1"), 0), ([], dict(FAKE_USAGE="rc2"), 1),
          ([], dict(FAKE_USAGE=b.usage(gem=0)), 0), ([], dict(FAKE_USAGE=b.usage(), FAKE_RUN_RC="1"), 1),
          (["--thu-tu", "api"], {}, 0))
    for co, them, so_dong in bo:
        _, out, err, nk, _ = b.chay_o2(["exec", *co, "--", "-p", "x"], b.env(**e, **them))
        bang(t, _dem(nk, "tl") == 0, f"cam goi tl: {nk}")
        bang(t, len(_dong_trang_thai(err)) == so_dong, f"so dong trang thai sai: {them} {err}")
        bang(t, not any(s in out + err for s in (*SEN_ALL, "TL_CANH_THUONG")), f"lo gia tri env/khoa: {them}")


def ragy_tu_choi_api_khong_goi_tl(b):
    t = "ragy_tu_choi_api_khong_goi_tl"
    e = b.env(TL_GEMINI_API_KEY=SEN_TL, GEMINI_API_KEY=SEN_GEM, GOOGLE_API_KEY=SEN_GOO)
    for thu_tu in ("api", "sub,api", "api,sub"):
        rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", thu_tu, "--", "-p", "x"], e)
        bang(t, rc == 2 and nk == [] and _dem(nk, "tl") == 0, f"co --thu-tu {thu_tu}: rc={rc} nk={nk} err={err}")
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(TL_AGY_ORDER=thu_tu, TL_GEMINI_API_KEY=SEN_TL))
        bang(t, rc == 2 and nk == [], f"bien {thu_tu}: rc={rc} nk={nk}")
        b.tep_agy.write_text(json.dumps({"thu_tu": thu_tu}), encoding="utf-8")
        rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], e)
        bang(t, rc == 2 and nk == [], f"tep {thu_tu}: rc={rc} nk={nk}")
        b.tep_agy.unlink()
        rc, _, err, nk, _ = b.chay(["order", thu_tu], e)
        bang(t, rc == 2 and nk == [] and not b.tep_agy.exists(), f"order {thu_tu}: rc={rc} nk={nk}")
    p = subprocess.run([sys.executable, "-c",
                        "import importlib.util, json, sys; "
                        "s = importlib.util.spec_from_file_location('agy_route_kiem', sys.argv[1]); "
                        "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                        "loi = False\n"
                        "try:\n m.dung_env({'TL_GEMINI_API_KEY': 'x'}, 'api')\n"
                        "except m.LoiCauHinh:\n loi = True\n"
                        "print(json.dumps({'has_settings_api': hasattr(m, 'SETTINGS_API'), 'loi': loi}))",
                        str(b.modun)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TRAN_CA,
                       stdin=subprocess.DEVNULL)
    kq = json.loads(p.stdout) if p.returncode == 0 else None
    bang(t, kq == {"has_settings_api": False, "loi": True}, f"kiem module: rc={p.returncode} {p.stdout!r}")


def ragy_it_lan_do(b):
    t = "ragy_it_lan_do"
    for co in ([], ["--model", "claude-sonnet-x"]):
        _, _, err, nk, _ = b.chay_o2(["exec", "--", *co, "-p", "x"], b.env(FAKE_USAGE=b.usage(), TL_GEMINI_API_KEY=SEN_TL))
        bang(t, [x["kieu"] for x in nk] == ["version", "models", "usage", "run"], f"{co}: {[x['kieu'] for x in nk]}")


def ragy_chua_dang_nhap_khong_treo(b):
    t = "ragy_chua_dang_nhap_khong_treo"
    rc, _, err, nk, dt = b.chay(["exec", "--", "-p", "x"],
                                b.env(FAKE_MODELS_RC="1", FAKE_USAGE="hang", TL_AGY_USAGE_TIMEOUT="20",
                                      TL_GEMINI_API_KEY=SEN_TL))
    bang(t, rc == 3 and _dem(nk, "usage") == 0 and _dem(nk, "run") == 0 and _dem(nk, "tl") == 0 and dt < 20,
         f"rc={rc} dt={dt:.1f} {nk}")


def ragy_usage_treo_sau_dang_nhap(b):
    t = "ragy_usage_treo_sau_dang_nhap"
    rc, _, err, nk, dt = b.chay_o2(["exec", "--", "-p", "x"],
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
    p = subprocess.run([sys.executable, "-c",
                        "import importlib.util, io, sys, contextlib; "
                        "s = importlib.util.spec_from_file_location('agy_route_oserr', sys.argv[1]); "
                        "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                        "m.P0_BIEN_BAN = 'P0'; m.O2_CHAP_NHAN = m.O2_GIOI_HAN_DA_KHAI; "
                        "m._chay = lambda l, e, t: (0, '1.6.0\\n'); "
                        "m.kiem_sub = lambda *a, **k: {'dung': True, 'nhom': 'Gemini Models', 'han_muc': '0.5', 'ly_do': 'ok', 'bien_nhan': {'thu_muc_nha': []}}; "
                        "m.subprocess.run = lambda *a, **k: (_ for _ in ()).throw(OSError('boom')); "
                        "err = io.StringIO()\n"
                        "with contextlib.redirect_stderr(err):\n"
                        " rc = m.lenh_exec(None, ['-p', 'x'], {'TL_AGY_BIN': sys.argv[2], 'HOME': sys.argv[3], 'TL_AGY_ORDER_FILE': sys.argv[4]})\n"
                        "print(f'{rc}\\n{err.getvalue()}')",
                        str(b.modun), str(b.agy), str(b.d), str(b.tep_agy)],
                       cwd=b.cwd_sach, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TRAN_CA,
                       stdin=subprocess.DEVNULL)
    dong = p.stdout.splitlines()
    rc_os = int(dong[0]) if p.returncode == 0 and dong else -1
    err_os = "\n".join(dong[1:])
    bang(t, rc_os == 4 and "khong chay duoc" in err_os and len(_dong_trang_thai(err_os)) == 1,
         f"OSError: rc={rc_os} {err_os} stderr={p.stderr}")


def ragy_order_bien(b):
    t = "ragy_order_bien"
    rc, out, _, _, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER=" sub "))
    bang(t, rc == 0 and json.loads(out)["thu_tu"] == ["sub"], f"dau cach: {out}")
    rc, _, err, nk, _ = b.chay(["order", "--json"], b.env(TL_AGY_ORDER=" api , sub "))
    bang(t, rc == 2 and nk == [] and "chi nhan sub" in err, f"api co dau cach: {rc} {err}")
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
    for tran in ("inf", "nan", "0", "-1", "x"):
        rc, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(TL_AGY_USAGE_TIMEOUT=tran, **k))
        bang(t, rc == 2 and nk == [], f"usage timeout={tran}: rc={rc} {nk}")
    rc, _, _, nk, _ = b.chay(["exec", "x"], b.env(**k))
    bang(t, rc == 2 and nk == [], f"thieu --: rc={rc}")
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "sub", "--", "-p", "x"], b.env(FAKE_MODELS_RC="1", **k))
    bang(t, rc == 3 and _dem(nk, "run") == 0 and "khong duong nao" in err, f"khong duong nao: rc={rc}")
    rc, out, _, _, _ = b.chay(["order"], b.env())
    bang(t, rc == 0 and out.startswith("thu tu agy hieu luc: sub ") and "api" not in out.lower(),
         f"order dang chu: {out}")


def ragy_do_kenh_dong_stdin_va_tl_mac_dinh(b):
    t = "ragy_do_kenh_dong_stdin_va_tl_mac_dinh"
    _, _, _, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), TL_GEMINI_API_KEY=SEN_TL),
                               dau_vao="DU-LIEU-CUA-NGUOI-DUNG\n")
    do = [x for x in nk if x["kieu"] in ("models", "usage")]
    bang(t, len(do) == 2 and all(x["stdin"] == "" for x in do), f"models//usage phai co stdin dong: {do}")
    # Tiến trình con riêng (lượt 5): không nạp mô-đun vào tiến trình đo, không bắt Exception trong ca.
    p = subprocess.run([sys.executable, "-c", "import importlib.util, json, sys; "
                        "s = importlib.util.spec_from_file_location('agy_route_kiem', sys.argv[1]); "
                        "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                        "loi_tl = False\n"
                        "try:\n m._lenh_tl({'TL_AGY_ROUTE_TL': '\"x\"'})\n"
                        "except m.LoiCauHinh:\n loi_tl = True\n"
                        "print(json.dumps({'cmd': m._lenh_tl({}), 'loi_tl': loi_tl}))", str(b.modun)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TRAN_CA,
                       stdin=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if not k.startswith("TL_")})
    kq = json.loads(p.stdout) if p.returncode == 0 else None
    lenh = kq["cmd"] if isinstance(kq, dict) else None
    bang(t, isinstance(lenh, list) and len(lenh) == 2 and lenh[0] == sys.executable
         and lenh[1].replace("\\", "/").endswith("scripts/tl.py") and kq.get("loi_tl") is True,
         f"tl mac dinh: rc={p.returncode} {p.stdout!r}")


def ragy_kiem_nguon_hop_va_kiem_sub(b):
    t = "ragy_kiem_nguon_hop_va_kiem_sub"
    sc_ks = ("import importlib.util, json, sys; s=importlib.util.spec_from_file_location('r', sys.argv[1]); "
             "m=importlib.util.module_from_spec(s); s.loader.exec_module(m); "
             "print(json.dumps(m.kiem_sub(sys.argv[2], json.load(sys.stdin), None, cwd=sys.argv[3] or None)))")
    def chot_chan(e, cwd=None, msg=""):
        if b.log.exists(): b.log.unlink()
        cd = cwd or b.cwd_sach
        p = _goi_con(b, sc_ks, e, str(b.modun), str(b.agy), str(cd), env=e, cwd=cd)
        kq, nk1 = json.loads(p.stdout), b._gom_pid()
        bang(t, p.returncode == 0 and kq["dung"] is False and kq["chan_nguon"] is True and kq["nhom"] == "-"
             and kq["han_muc"] == "-" and nk1 == [] and not any(s in json.dumps(kq) for s in SEN_ALL), f"{msg} kiem_sub: {kq} {nk1}")
        rc, _, err, nk2, _ = b.chay(["exec", "--", "-p", "x"], e, cwd=cwd)
        bang(t, rc == 2 and nk2 == [] and not any(s in err for s in SEN_ALL), f"{msg} exec: rc={rc} {nk2} {err}")
    u1, u2, nha_a, nha_b = b.d / "up-only", b.d / "hd-hp", b.d / "nha-a", b.d / "nha-b"
    for d in (u1, u2, nha_a, nha_b): (d / ".gemini").mkdir(parents=True)
    e_up = {k: v for k, v in b.env(FAKE_USAGE=b.usage()).items() if k != "HOME"}
    e_hd = {k: v for k, v in e_up.items() if k != "USERPROFILE"}
    (u1 / ".gemini" / ".env").write_text(f"GEMINI_API_KEY={SEN_GEM}\n", encoding="utf-8")
    chot_chan(dict(e_up, USERPROFILE=str(u1)), msg="USERPROFILE-only")
    (u2 / ".gemini" / ".env").write_text(f"TL_GEMINI_API_KEY={SEN_TL}\n", encoding="utf-8")
    chot_chan(dict(e_hd, HOMEDRIVE=os.path.splitdrive(str(u2))[0] or str(u2)[:1], HOMEPATH=os.path.splitdrive(str(u2))[1] or str(u2)), msg="HOMEDRIVE+HOMEPATH")
    for tep, nd, msg in ((nha_b / ".gemini" / ".env", f"GEMINI_API_KEY={SEN_GEM}\n", "ban B"),
                         (nha_a / ".gemini" / ".env", f"GOOGLE_API_KEY={SEN_GOO}\n", "ban A"),
                         (nha_a / ".gemini" / ".env", "GOOGLE_GENAI_USE_VERTEXAI=true\n", "vertex env"),
                         (nha_a / ".gemini" / ".env", f"GEMINI_API_KEY: {SEN_GEM}\n", "dang hai cham"),
                         (nha_a / ".gemini" / ".env", f"\ufeffexport 'GOOGLE_GENAI_USE_VERTEXAI' = 1\n", "BOM + export"),
                         (nha_a / ".gemini" / "settings.json", '{"modelProvider":"gemini"}', "modelProvider"),
                         (nha_a / ".gemini" / "settings.json", '{"provider":"anthropic"}', "provider"),
                         (nha_a / ".gemini" / "settings.json", '{"security":{"auth":{"SelectedType":"gemini-api-key"}}}', "selectedType"),
                         (nha_a / ".gemini" / "settings.json", '{"selectedauthtype":"vertex-ai"}', "selectedAuthType"),
                         (nha_a / ".gemini" / "settings.json", '{hong', "json hong")):
        tep.write_text(nd, encoding="utf-8")
        chot_chan(b.env(HOME=str(nha_a), USERPROFILE=str(nha_b), FAKE_USAGE=b.usage()), msg=msg)
        tep.unlink()
    chot_chan(e_hd, msg="tap nha rong")
    ng = b.d / "ngoai"; (ng / "con").mkdir(parents=True); (ng / ".env").write_text(f"GEMINI_API_KEY={SEN_GEM}\n", encoding="utf-8")
    rc, _, err, _, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(HOME=str(nha_a), USERPROFILE=str(nha_b), FAKE_USAGE=b.usage()), cwd=ng / "con")
    bang(t, rc == 0, f"cwd ngoai kho khong leo: rc={rc} {err}")
    (ng / "con" / ".env").write_text(f"google_api_key={SEN_GOO}\n", encoding="utf-8")
    chot_chan(b.env(HOME=str(nha_a), USERPROFILE=str(nha_b), FAKE_USAGE=b.usage()), cwd=ng / "con", msg="cwd/.env")
    (ng / "con" / ".env").unlink(); (ng / "con" / ".gemini").mkdir()
    (ng / "con" / ".gemini" / ".env").write_text(f"GEMINI_API_KEY={SEN_GEM}\n", encoding="utf-8")
    chot_chan(b.env(HOME=str(nha_a), USERPROFILE=str(nha_b), FAKE_USAGE=b.usage()), cwd=ng / "con", msg="cwd/.gemini/.env")
    p = subprocess.run([sys.executable, "-c", "import importlib.util, sys; s=importlib.util.spec_from_file_location('r', sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m._chuan_bi_san_b1_b6=lambda a,e,cwd=None,han=None:(a,e,{'binary_path':a,'binary_sha256':'x','env_hash':'y','thu_muc_nha':[]}); m.kiem_sub=lambda *a,**k:{'dung':False,'nhom':'-','han_muc':'-','ly_do':'ban','chan_nguon':True,'bien_nhan':{}}; sys.exit(m.lenh_exec(None,['-p','x'],{'TL_AGY_BIN':sys.argv[2],'TL_AGY_ORDER_FILE':sys.argv[3],'HOME':sys.argv[4],'USERPROFILE':sys.argv[4]}))", str(b.modun), str(b.agy), str(b.tep_agy), str(b.d)], cwd=b.cwd_sach, capture_output=True, text=True, timeout=TRAN_CA, stdin=subprocess.DEVNULL)
    bang(t, p.returncode == 2 and "chan nguon" in p.stderr, f"chan_nguon phai rc 2: rc={p.returncode} {p.stderr}")


def ragy_b1_san_phien_ban_va_bien_nhan(b):
    t = "ragy_b1_san_phien_ban_va_bien_nhan"
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage()), modun=b.tao_ban("chua", p0="None", o2="None"))
    bang(t, rc == 2 and _dem(nk, "run") == 0 and "P0" in err, f"chua duyet O2 phai rc 2: rc={rc} {nk} {err}")
    # Bản thật chạy theo O1 (P0): cờ tăng cường đứng ĐẦU mọi lệnh trừ `--version`, đúng giá trị P0 đã đo.
    rc, _, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage()))
    bang(t, rc == 0 and [x["kieu"] for x in nk] == ["version", "models", "usage", "run"]
         and all(x["argv"][:2] == ["--settings", '{"modelProvider":""}'] for x in nk[1:]), f"O1 that: rc={rc} {nk} {err}")
    for ver, rc_v, mong in (("1.5.16\n", "0", 0), ("1.7.0\n", "0", 0), ("1.5.15\n", "0", 2),
                            ("1.5.16-beta\n", "0", 2), ("1.5.16 1.6.0\n", "0", 2), ("1.6.0\n", "1", 2)):
        rc, _, _, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), FAKE_VERSION_OUT=ver, FAKE_VERSION_RC=rc_v))
        bang(t, rc == mong and (mong == 0 or (_dem(nk, "models") == 0 and _dem(nk, "run") == 0)), f"ver={ver!r}: rc={rc} {nk}")
    (b.d / ".gemini").mkdir(exist_ok=True); (b.d / ".gemini" / ".env").write_text(f"GEMINI_API_KEY={SEN_GEM}\n", encoding="utf-8")
    rc, _, _, nk, _ = b.chay_o2(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), FAKE_VERSION_OUT="1.7.0\n"))
    bang(t, rc == 2 and nk == [], f"1.7.0 nguon ban: rc={rc} {nk}"); (b.d / ".gemini" / ".env").unlink()
    rc, _, _, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage()), modun=b.tao_ban("roi", co_b1=False))
    bang(t, rc == 2 and nk == [], f"chay roi: rc={rc} {nk}")
    for co in (["--settings", "{}"], ["--settings={}"], ["--provider=gemini"], ["--model", "a", "--model", "b"], ["login"], ["--la"],
               ["--resume", "--settings", "{}"], ["--json-schema", "--settings={}"], ["--model", "-x"], ["--model=-x"]):
        rc, _, _, nk, _ = b.chay_o2(["exec", "--", *co, "-p", "x"], b.env(FAKE_USAGE=b.usage()))
        bang(t, rc == 2 and nk == [], f"co cam {co}: rc={rc} {nk}")
    ban_o1 = b.tao_ban("o1", p0="None", o2="None", tc=repr('{"modelProvider":""}'))
    # #1932 F14: agy từ chối chính cờ tăng cường ⇒ rc 2 và nói đúng nguyên nhân; chưa đăng nhập ⇒ rc 3 như cũ; rc 0 thì không xét stderr.
    def ly(rc, tu_choi):
        return (f"agy tu choi co tang cuong --settings (rc={rc}): kiem phien ban agy, khong phai loi dang nhap" if tu_choi
                else f"agy models rc={rc} (chua dang nhap / settings ep khoa)")
    # Mỗi hàng: rc và stderr của `models`, rc của `exec`, số lời gọi `models`. Chuỗi canh gác có ở cuối MỌI dòng stderr và ở dòng thêm sau cùng.
    lenh_m = ["--settings", '{"modelProvider":""}', "models"]
    for rc_m, loi, mong, lan in ((1, 'Error: --settings: invalid value for setting "modelProvider": unrecognized value ""\n', 2, 2),
                                 (2, "flags provided but not defined: -settings\n", 2, 1),
                                 (1, "Fetching available models...\nError: --settings must be a JSON object\n", 2, 2),
                                 (1, "Error: Please sign in.\n", 3, 2),
                                 (1, "Error: Please sign in.\n  --settings\n  Error: --settings: la\n", 3, 2),
                                 (1, "Error: --settings-x: la\n", 3, 2),
                                 (0, "Error: --settings: la\n", 0, 1)):
        rc, out, err, nk, _ = b.chay(["exec", "--", "-p", "x"], b.env(FAKE_USAGE=b.usage(), FAKE_MODELS_RC=str(rc_m), FAKE_MODELS_ERR=loi.replace("\n", f" {SEN_LOI}\n") + SEN_LOI,
                                                                      GEMINI_API_KEY=SEN_GEM, AGY_LLM_GATEWAY_URL="x"), modun=ban_o1)
        loi_mong = {2: f"agy_route: {ly(rc_m, True)}\n", 0: err,
                    3: f"agy_route: bo qua sub truoc khi chay — {ly(rc_m, False)}\nagy_route: khong duong nao dung duoc truoc khi chay (thu tu sub, nguon: mac dinh)\n"}[mong]
        bang(t, rc == mong and [x["kieu"] for x in nk] == ["version", *["models"] * lan, *(["usage", "run"] if mong == 0 else [])]
             and all("--settings" in x["argv"] for x in nk[1:]) and nk[1] == nk[lan] and nk[1]["argv"] == lenh_m and nk[1]["cam"] == nk[1]["khoa_thuong"] == []
             and nk[1]["env"] == {"GEMINI_API_KEY": None, "GOOGLE_API_KEY": None, "TL_GEMINI_API_KEY": None, "TL_CANH_THUONG": "thuong"}
             and SEN_LOI not in out + err and (mong == 0 or out == "") and err == loi_mong, f"models rc={rc_m} {loi!r}: rc={rc} {nk} {out!r} {err!r}")
    # Gọi thẳng `kiem_sub`, `_chay` giả ghi MỌI lời gọi. Mỗi hàng: gửi cờ, rc các lần `models`, có từ chối cờ, các lời gọi [gộp stderr, hạn, đúng lệnh, env đã lọc, đúng cwd], đầu ra (một chuỗi cho mọi lần, hay danh sách [lần đầu, lần hỏi lại]).
    khac = os.path.abspath(os.path.join(b.cwd_sach, "khac")); os.makedirs(khac, exist_ok=True)   # khác cwd của tiến trình gọi
    dau, lai = [0, 120, True, True, True], [1, 15, True, True, True]
    ra = f"Error: --settings: {SEN_LOI}"
    hang = [[1, [1, 1], True, [dau, lai], ra], [1, [1, 0], False, [dau, lai], ra], [1, [1, None], False, [dau, lai], ra], [1, [2], True, [dau], ra],
            [1, [None], False, [dau], ra], [0, [1], False, [dau], ra], [0, [2], False, [dau], ra]]
    # Hàng thêm: hai rc khác nhau, rc âm, rc 2 ở lần hỏi lại không tự là từ chối cờ, CRLF ở xa đầu, tab hay xuống dòng ngay sau tên cờ, các dòng suýt giống (CR đứng một mình không mở dòng mới).
    suyt = "".join(f"{x} {SEN_LOI}\n" for x in ("error: --settings:", "Error:--settings:", "Error:  --settings:", "Error: -settings:", "Error: --setting :", "Error: --settings=",
                                                "Loi: --settings:", "agy: Error: --settings:", "\tError: --settings:", "tien do\rError: --settings:", "flags provided but not defined: -settings:"))
    hang += [[1, [3, 1], True, [dau, lai], ra], [1, [1, 7], True, [dau, lai], ra], [1, [-2, 1], True, [dau, lai], ra], [1, [1, -2], True, [dau, lai], ra], [1, [1, 2], True, [dau, lai], ra],
             [1, [1, 2], False, [dau, lai], suyt], [1, [2], True, [dau], ""], [0, [3], False, [dau], ra], [0, [None], False, [dau], ra],
             [1, [1, 1], True, [dau, lai], f"Fetching available models... {SEN_LOI}\r\n" * 200 + ra + "\r\n"], [1, [1, 1], True, [dau, lai], f"Error: --settings\t{SEN_LOI}"], [1, [1, 1], True, [dau, lai], f"Error: --settings\n{SEN_LOI}"]]
    # #1933 M-02: hai lần cho đầu ra khác nhau. Lần đầu rỗng vẫn phải hỏi lại; chỉ xét đầu ra lần hỏi lại, và đầu ra ấy rỗng hay hết ngay sau tên cờ thì không phải từ chối cờ.
    hang += [[1, [1, 1], True, [dau, lai], ["", ra]], [1, [1, 1], False, [dau, lai], [ra, ""]], [1, [1, 1], False, [dau, lai], [ra, f"{SEN_LOI}\nError: --settings"]]]
    nap = "import importlib.util, json, sys; s=importlib.util.spec_from_file_location('r', sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
    sc = (nap + "e, hang, sen = json.load(sys.stdin); cwd, kq, co = sys.argv[2], [], m.TANG_CUONG_SETTINGS\n"
          "def chay(lenh, env, han, gop_loi=False):\n"
          " goi.append([int(gop_loi), han, lenh == ['agy', *(['--settings', co] if gui else []), 'models'], env == m.dung_env(e, 'sub') != e, m._CWD_CHAY == cwd]); return (rcs + [1] * 9)[len(goi) - 1], ra if isinstance(ra, str) else (ra + [''] * 9)[len(goi) - 1]\n"
          "m._chay = chay\n"
          "for gui, rcs, _, _, ra in hang:\n"
          " goi, m.TANG_CUONG_SETTINGS = [], co if gui else None; k = m.kiem_sub('agy', e, None, cwd=cwd); bn = k.pop('bien_nhan', None) or {}\n"
          " mau = m._tao_bien_nhan('agy', None, None, m.dung_env(e, 'sub'), cwd, m.kiem_nguon_sub(e, cwd=cwd)); mau['moc_don_dieu'] = bn.get('moc_don_dieu')\n"
          " kq.append([k, bn == mau, sen in str(bn), goi])\n"
          "print(json.dumps(kq, sort_keys=True))")
    p = _goi_con(b, sc, [dict(b.env(), GEMINI_API_KEY="x", AGY_LLM_GATEWAY_URL="x"), hang, SEN_LOI], str(ban_o1), khac)
    # So CHUỖI JSON, không so giá trị: `0` khác `false`, thừa hay thiếu một khoá cũng khác.
    mong = [[dict({"dung": False, "ly_do": ly(h[1][0], h[2]), "nhom": "-", "han_muc": "-", "chan_nguon": False}, **({"tu_choi_co": True} if h[2] else {})), True, False, h[3]] for h in hang]
    bang(t, p.returncode == 0 and p.stderr == "" and p.stdout == json.dumps(mong, sort_keys=True) + "\n", f"kiem_sub tu choi co: rc={p.returncode} {p.stdout} {p.stderr}")
    # `_chay` thật: nơi stderr đi của từng lời gọi, và đầu ra không lẫn stderr khi không gộp.
    sc = (nap + "e, agy = json.load(sys.stdin), sys.argv[2]; ten, goc, goi = {m.subprocess.DEVNULL: 'BO', m.subprocess.STDOUT: 'GOP'}, m.subprocess.Popen, []\n"
          "def mo(lenh, **k):\n goi.append([lenh[1:], ten.get(k.get('stderr'), 'KHAC')]); return goc(lenh, **k)\n"
          "m.subprocess.Popen = mo\n"
          "k = [m.kiem_sub(agy, dict(e, FAKE_MODELS_RC=rc), None).get('tu_choi_co', False) for rc in '10']\n"
          "print(json.dumps([k, goi, m._chay([agy, 'models'], e, 30), m._chay([agy, 'models'], e, 30, gop_loi=True)]).replace('\\\\r\\\\n', '\\\\n'))")
    p = _goi_con(b, sc, b.env(FAKE_USAGE=b.usage(), FAKE_MODELS_ERR=ra + "\n"), str(ban_o1), str(b.agy))
    mong = [[True, False], [[lenh_m, "BO"], [lenh_m, "GOP"], [lenh_m, "BO"], [[*lenh_m[:2], "-p", "/usage", "--output-format", "json"], "BO"], [["models"], "BO"], [["models"], "GOP"]],
            [0, MODELS_OUT], [0, f"{ra}\n{MODELS_OUT}"]]
    bang(t, p.returncode == 0 and p.stderr == "" and p.stdout == json.dumps(mong) + "\n", f"dich stderr that: rc={p.returncode} {p.stdout} {p.stderr}")
    # Đọc chính tệp này: đối số của tiến trình con không được dựng từ env hay `json.dumps`, dù gọi qua `_goi_con` hay gọi thẳng.
    goi = [(n.lineno, x) for n in ast.walk(ast.parse(Path(__file__).read_text(encoding="utf-8"))) if isinstance(n, ast.Call)
           for x in {"_goi_con": n.args[3:], "subprocess.run": n.args[:1]}.get(ast.unparse(n.func), ())]
    lot = [dong for dong, x in goi if any(ast.unparse(y) in ("json.dumps", "os.environ", "b.env") for y in ast.walk(x) if isinstance(y, ast.Attribute))]
    bang(t, goi and lot == [], f"argv dung tu env, dong {lot}")
    sc = ("import importlib.util, json, sys; s=importlib.util.spec_from_file_location('r', sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); e=json.load(sys.stdin); "
          "a, ev, bn = m.chuan_bi_kiem_khoa(e, agy_bin=sys.argv[2]); m.kiem_lai_bien_nhan(bn, e); doi=False\ntry:\n m.kiem_lai_bien_nhan(bn, dict(e, TL_AGY_BIN='khac', KHOA_KHAC='1'))\nexcept m.LoiCauHinh:\n doi=True\nprint(json.dumps({'bn': bn, 'doi': doi}))")
    if b.log.exists(): b.log.unlink()
    p = _goi_con(b, sc, b.env(), str(b.modun), str(b.agy))
    kq, nk_kk = (json.loads(p.stdout) if p.returncode == 0 else None), b._gom_pid()
    bang(t, isinstance(kq, dict) and kq["bn"]["schema"] == "bien_nhan_cach_ly.v1" and kq["bn"]["version"] == "1.6.0" and kq["bn"]["thu_muc_nha"] and kq["doi"] and [x["kieu"] for x in nk_kk] == ["version"], f"kiem_khoa: {kq} {nk_kk}")
    dong_doi = "@rem doi\n" if os.name == "nt" else "#doi\n"
    p2 = _goi_con(b, "import importlib.util, json, sys; s=importlib.util.spec_from_file_location('r', sys.argv[1]); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); m.P0_BIEN_BAN='P0'; m.O2_CHAP_NHAN=m.O2_GIOI_HAN_DA_KHAI; goc=m.kiem_sub; m.kiem_sub=lambda *a,**k:(open(sys.argv[2],'a').write(sys.argv[3]), goc(*a,**k))[1]; sys.exit(m.lenh_exec(None,['-p','x'],json.load(sys.stdin)))", b.env(FAKE_USAGE=b.usage()), str(b.modun), str(b.agy), dong_doi)
    bang(t, p2.returncode == 2, f"doi binary giua chung phai rc 2: rc={p2.returncode} {p2.stderr}")


def ragy_b1_khong_ghi_bytecode(b):
    t = "ragy_b1_khong_ghi_bytecode"
    modun = b.tao_ban("bytecode")
    cache = modun.parents[2] / "ops" / "__pycache__"
    bang(t, not cache.exists(), "ban thu da co ops/__pycache__")
    e = b.env(FAKE_USAGE=b.usage())
    e.pop("PYTHONDONTWRITEBYTECODE", None)
    e.pop("PYTHONPYCACHEPREFIX", None)
    rc, _, err, nk, _ = b.chay(["exec", "--thu-tu", "sub", "--", "-p", "x"], e, modun=modun)
    bang(t, rc == 0 and _dem(nk, "run") == 1, f"exec khong chay den agy gia: rc={rc} {err}")
    bang(t, not cache.exists(), "nap helper B1 da tao ops/__pycache__")


def ragy_b1_tra_lai_co_bytecode(b):
    t = "ragy_b1_tra_lai_co_bytecode"
    modun = b.tao_ban("co")
    # Đo cả lúc nạp trên bản sao tạm, vì bản chưa vá cũng giữ nguyên cờ sau khi nạp.
    with (modun.parents[2] / "ops" / "cloud_agent_creds.py").open("a", encoding="utf-8") as f:
        f.write("\nimport sys\nprint('trong', sys.dont_write_bytecode)\n")
    hong = b.d / "hong"
    (hong / "ops").mkdir(parents=True)
    (hong / "ops" / "cloud_agent_creds.py").write_text("def (\n", encoding="utf-8")
    sc = """
import importlib.util, sys
from pathlib import Path
s = importlib.util.spec_from_file_location("r", sys.argv[1])
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
for co in (False, True):
    sys.dont_write_bytecode = co
    m._nap_helper_b1()
    print("sau", sys.dont_write_bytecode)
m.GOC_KHO = Path(sys.argv[2])
for co in (False, True):
    sys.dont_write_bytecode = co
    try:
        m._nap_helper_b1()
    except m.LoiCauHinh as e:
        print(type(e.__cause__).__name__, sys.dont_write_bytecode)
"""
    p = _goi_con(b, sc, None, str(modun), str(hong), env=b.env())
    mong = ["trong True", "sau False", "trong True", "sau True", "SyntaxError False", "SyntaxError True"]
    bang(t, p.returncode == 0 and p.stdout.splitlines() == mong, f"co bytecode: rc={p.returncode} {p.stdout!r} {p.stderr}")


def ragy_tao_ban_nguon_chi_doc(b):
    t = "ragy_tao_ban_nguon_chi_doc"
    nguon = b.d / "nguon-chi-doc" / "cloud_agent_creds.py"
    nguon.parent.mkdir(parents=True, exist_ok=True)
    nguon.write_bytes((GOC.parents[1] / "ops" / "cloud_agent_creds.py").read_bytes())
    os.chmod(nguon, 0o444)
    try:
        if os.stat(nguon).st_mode & stat.S_IWUSR:
            raise RuntimeError(f"nguon tam van con quyen ghi (S_IWUSR): {oct(os.stat(nguon).st_mode)}")
        dich = b.tao_ban("chi-doc", nguon_b1=nguon).parents[2] / "ops" / "cloud_agent_creds.py"
        bang(t, os.stat(dich).st_mode & stat.S_IWUSR, MSG_CHI_DOC)
        with dich.open("a", encoding="utf-8"):
            pass
    finally:
        os.chmod(nguon, 0o644)


def ragy_bam_tep_theo_khoi(b):
    """Tệp agy lớn được băm đúng, đủ tới byte cuối, không đọc trọn vào bộ nhớ; hết bộ nhớ ra `LoiCauHinh`, không ra traceback."""
    t = "ragy_bam_tep_theo_khoi"
    lon, dung, mib = b.d / "agy-lon.bin", hashlib.sha256(), 1 << 20
    with lon.open("wb") as f:
        for i in range(64):
            khoi = bytes([i + 1]) * mib
            f.write(khoi); dung.update(khoi)
        f.write(b"cuoi"); dung.update(b"cuoi")
    ma = """import importlib.util, json, sys, tracemalloc, types
d = json.load(sys.stdin)
s = importlib.util.spec_from_file_location('r', d['modun']); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
def loi(tep):
    try: m._bam_tep(tep)
    except m.LoiCauHinh as e: return 'LoiCauHinh: ' + str(e)
    except BaseException as e: return type(e).__name__
    return None
tracemalloc.start()
bam = m._bam_tep(d['lon']); dinh = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
vang = loi(d['vang'])
def het(*a): raise MemoryError
m.hashlib = types.SimpleNamespace(sha256=het)
print(json.dumps({'bam': bam, 'dinh': dinh, 'vang': vang, 'het': loi(d['lon'])}))
"""
    p = _goi_con(b, ma, {"modun": str(b.modun), "lon": str(lon), "vang": str(b.d / "khong-co")})
    bang(t, p.returncode == 0, f"con hong rc={p.returncode}: {p.stderr[-400:]}")
    kq = json.loads(p.stdout)
    bang(t, kq["bam"] == dung.hexdigest(), f"bam sai: {kq['bam']}")
    bang(t, kq["dinh"] < 8 * mib, f"dinh bo nho {kq['dinh']} byte khi bam tep 64 MiB")
    bang(t, (kq["vang"] or "").startswith("LoiCauHinh: binary agy khong hop le"), f"tep vang: {kq['vang']}")
    bang(t, (kq["het"] or "").startswith("LoiCauHinh: khong doc duoc binary agy") and "MemoryError" in kq["het"], f"het bo nho: {kq['het']}")


CA = [ragy_thu_tu_uu_tien, ragy_tep_hong_rc2, ragy_order_tach_tep_llm, ragy_chua_dang_nhap_dung_rc3,
      ragy_het_han_muc_truoc, ragy_chon_nhom, ragy_usage_hong_van_sub, ragy_loi_sau_khi_chay_dung, ragy_env_khoa,
      ragy_khong_in_khoa, ragy_tu_choi_api_khong_goi_tl, ragy_it_lan_do, ragy_chua_dang_nhap_khong_treo,
      ragy_usage_treo_sau_dang_nhap, ragy_khong_chay_duoc_agy, ragy_order_bien, ragy_loi_cau_hinh,
      ragy_do_kenh_dong_stdin_va_tl_mac_dinh, ragy_kiem_nguon_hop_va_kiem_sub, ragy_b1_san_phien_ban_va_bien_nhan,
      ragy_b1_khong_ghi_bytecode, ragy_b1_tra_lai_co_bytecode, ragy_tao_ban_nguon_chi_doc,
      ragy_bam_tep_theo_khoi]

# (tên, chuỗi cũ — phải xuất hiện ĐÚNG MỘT lần, chuỗi mới, ca đích) — cột "đột biến" của spec mục 6.
DB = [
    ("N1_bien_thang_tep", "    return co[0] if co else", "    return co[-1] if co else", "ragy_thu_tu_uu_tien"),
    ("A4_dung_o_nguon_dau", '    if BIEN_THU_TU in env:\n', '    if not co and BIEN_THU_TU in env:\n', "ragy_thu_tu_uu_tien"),
    ("A4_co_che_tep", '    if d is not None and "thu_tu" in d:', '    if cli is None and d is not None and "thu_tu" in d:',
     "ragy_thu_tu_uu_tien"),
    ("N2_tep_hong_lui_mac_dinh",
     'raise LoiCauHinh(f"tep thu tu agy {tep} hong ({type(e).__name__}) — sua hoac `order --reset`") from e',
     "return None", "ragy_tep_hong_rc2"),
    ("N2_trung_duong_lot", "len(set(ds)) != len(ds)", "False", "ragy_tep_hong_rc2"),
    ("N3_dung_tep_llm", 'return Path(env.get(BIEN_TEP) or',
     'return Path(env.get("TL_LLM_ORDER_FILE") or env.get(BIEN_TEP) or', "ragy_order_tach_tep_llm"),
    ("N4_bo_nhanh_chua_dang_nhap", '    if rc != 0:\n        return {"dung": False',
     '    if False:\n        return {"dung": False', "ragy_chua_dang_nhap_dung_rc3"),
    ("N5_so_sanh_nghiem", "if thap <= san:", "if thap < san:", "ragy_het_han_muc_truoc"),
    ("N5_bo_bien_san", "tho, nguon = env.get(BIEN_SAN), BIEN_SAN", "tho, nguon = None, BIEN_SAN",
     "ragy_het_han_muc_truoc"),
    ("N6_bo_qua_model", "    if model:\n        ten = None", "    if False:\n        ten = None", "ragy_chon_nhom"),
    ("N7_usage_hong_sang_api", 'return {"dung": True, "ly_do": f"/usage khong do duoc',
     'return {"dung": False, "ly_do": f"/usage khong do duoc', "ragy_usage_hong_van_sub"),
    ("N8_chuyen_duong_sau_khi_chay", "    if rc == 0:\n        return 0\n",
     '    if rc == 0:\n        return 0\n    if rc != 0:\n        return 0\n',
     "ragy_loi_sau_khi_chay_dung"),
    ("B4_nhac_lai_api",
     '    print(f"agy_route: luot sub da chay va rc={rc} — dung, khong chuyen duong", file=sys.stderr)\n',
     '    print(f"agy_route: luot sub da chay va rc={rc} — Chay lai bang API key: --thu-tu api", file=sys.stderr)\n',
     "ragy_loi_sau_khi_chay_dung"),
    ("B4_nhan_api_trong_duong_hop_le", 'DUONG_HOP_LE = ("sub",)', 'DUONG_HOP_LE = ("sub", "api")',
     "ragy_tu_choi_api_khong_goi_tl"),
    ("B4_mac_dinh_api", 'MAC_DINH = ("sub",)', 'MAC_DINH = ("sub", "api")', "ragy_thu_tu_uu_tien"),
    ("B4_bo_kiem_bien_thu_tu_rong", "    if BIEN_THU_TU in env:\n",
     "    if (env.get(BIEN_THU_TU) or \"\").strip():\n", "ragy_thu_tu_uu_tien"),
    ("N9_bo_mot_ten_go", '(("GEMINI" in ku or "GOOGLE" in ku)', '(("GEMINI" in ku)', "ragy_env_khoa"),
    ("A2_khoa_goc_vao_agy", "or k.upper() in KHOA_GOI)", ")", "ragy_env_khoa"),
    ("A2_bien_tro_goi_vao_agy", 'KHOA_GOI = ("TL_MASTER_KEY", "TL_AGENT_CREDS_FILEID")', 'KHOA_GOI = ("TL_MASTER_KEY",)', "ragy_env_khoa"),
    ("A2_vertex_vao_agy", '"CLOUD_CODE_URL", "GOOGLE_GENAI_USE_VERTEXAI")', '"CLOUD_CODE_URL")', "ragy_env_khoa"),
    ("P0_cong_model_vao_agy", " or ku.startswith(TIEN_TO_LAI_HUONG)", "", "ragy_env_khoa"),
    ("P0_adc_vao_agy", '("AGY_ADC_AUTH", ', "(", "ragy_env_khoa"),
    ("P0_endpoint_vao_agy", '"CLOUD_CODE_URL", ', "", "ragy_env_khoa"),
    ("P0_bo_tang_cuong", "TANG_CUONG_SETTINGS = '{\"modelProvider\":\"\"}'", "TANG_CUONG_SETTINGS = None", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("P0_tang_cuong_ep_khoa", "'{\"modelProvider\":\"\"}'", "'{\"modelProvider\":\"gemini\"}'", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("P0_tang_cuong_dung_sau", "[agy_abs, *_tang_cuong_co(), *doi_so]", "[agy_abs, *doi_so, *_tang_cuong_co()]", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_khong_hoi_lai", "    if rc is None or rc == 2:", "    if True:", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_bo_rc2_lan_dau", "    if rc is None or rc == 2:\n        return rc == 2", "    if rc is None or rc == 2:\n        return False", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_nhan_rc0_lan_hai", "bool(rc) and _TU_CHOI_CO_RE", "rc is not None and _TU_CHOI_CO_RE", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_nhan_qua_han_lan_hai", "bool(rc) and _TU_CHOI_CO_RE", "rc != 0 and _TU_CHOI_CO_RE", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_khi_qua_han", "    if rc is None or rc == 2:", "    if rc == 2:", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_nhan_khi_khong_gui_co", "if rc != 0 and tc and _tu", "if rc != 0 and _tu", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_khong_gop_stderr", "HOI_LAI_TIMEOUT, cwd, gop_loi=True)", "HOI_LAI_TIMEOUT, cwd)", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_chay_bo_qua_gop_loi", "stderr=subprocess.STDOUT if gop_loi else subprocess.DEVNULL", "stderr=subprocess.DEVNULL", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_han_dai", "_chay_tai(lenh, env, HOI_LAI_TIMEOUT, cwd", "_chay_tai(lenh, env, MODELS_TIMEOUT, cwd", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_env_chua_loc", "_chay_tai(lenh, env, HOI_LAI_TIMEOUT, cwd", "_chay_tai(lenh, dict(os.environ), HOI_LAI_TIMEOUT, cwd", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_sai_cwd", "HOI_LAI_TIMEOUT, cwd, gop", "HOI_LAI_TIMEOUT, None, gop", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_hoi_lai_bo_co", "_chay_tai(lenh, env, HOI_LAI_TIMEOUT", "_chay_tai([lenh[0], lenh[-1]], env, HOI_LAI_TIMEOUT", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_khop_dong_thut_dau", 'r"^Error: --settings[', 'r"^\\s*Error: --settings[', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_khop_co_ten_khac", '--settings[:\\s]"', '--settings"', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_bo_khoang_trang", '--settings[:\\s]"', '--settings:"', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_chi_xet_dong_dau", '--settings[:\\s]", re.M)', '--settings[:\\s]")', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_dau_ra_dau_rong_thi_thoi", "if rc != 0 and tc and _tu", "if rc != 0 and tc and (rc == 2 or models_ra) and _tu", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_nhan_dau_ra_rong", "bool(rc) and _TU_CHOI_CO_RE.search(ra) is not None", "bool(rc) and (not ra or _TU_CHOI_CO_RE.search(ra) is not None)", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_nhan_het_chuoi", '--settings[:\\s]"', '--settings(?:[:\\s]|\\Z)"', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_goi_la_chan_nguon", '"chan_nguon": False, "tu_choi_co": True', '"chan_nguon": True, "tu_choi_co": True', "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_exec_ra_rc3", '    if k.get("tu_choi_co"):\n', "    if False:\n", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("F14_in_dau_ra_hoi_lai", "HOI_LAI_TIMEOUT, cwd, gop_loi=True)\n", "HOI_LAI_TIMEOUT, cwd, gop_loi=True)\n    print(ra, file=sys.stderr)\n", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("R2_loc_phan_biet_hoa_thuong", "    ku = ten.upper()\n", "    ku = ten\n", "ragy_env_khoa"),
    ("B6_dotenv_bo_hai_cham", "\\s*[=:]", "\\s*[=]", "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_bo_gemini_env_cua_cwd", '(d / ".gemini" / ".env", "dotenv"), ', "", "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("A1_co_nuot_co_cam", '.startswith("-"): raise LoiCauHinh(f"gia tri cua', '.startswith("--khong"): raise LoiCauHinh(f"gia tri cua',
     "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("R2_tep_khong_phai_object", "    if not isinstance(d, dict):\n", "    if False:\n", "ragy_tep_hong_rc2"),
    ("B4_bo_chan_dung_env_api", '    if duong != "sub":\n', '    if False:\n', "ragy_tu_choi_api_khong_goi_tl"),
    ("N10_in_env", "    sys.stderr.flush()\n",
     '    print(f"agy_route: env {env}", file=sys.stderr)\n    sys.stderr.flush()\n', "ragy_khong_in_khoa"),
    ("N10_in_env_cha", "    lenh, env, nhom, han_muc =",
     '    print(f"agy_route: env_cha {env_cha}", file=sys.stderr)\n    lenh, env, nhom, han_muc =', "ragy_khong_in_khoa"),
    ("N10_bo_dong_trang_thai",
     '    print(f"agy_route: duong=sub nhom={nhom} han_muc={han_muc} nguon_thu_tu={nguon}", file=sys.stderr)\n',
     "", "ragy_khong_in_khoa"),
    ("N14_goi_models_hai_lan", "    san = doc_san(env_cha)\n",
     '    san = doc_san(env_cha)\n    _chay([agy, "models"], env, MODELS_TIMEOUT)\n', "ragy_it_lan_do"),
    ("N18_usage_truoc_models", '    rc, models_ra = _chay_tai([agy, *tc, "models"], env, MODELS_TIMEOUT, cwd_thuc)\n',
     '    _chay_tai([agy, *tc, "-p", "/usage", "--output-format", "json"], env, None, cwd_thuc)\n'
     '    rc, models_ra = _chay_tai([agy, *tc, "models"], env, MODELS_TIMEOUT, cwd_thuc)\n', "ragy_chua_dang_nhap_khong_treo"),
    ("P3_bo_rc127", "    if not agy:\n", "    if False:\n", "ragy_khong_chay_duoc_agy"),
    ("P3_oserror_rc0",
     '    except OSError as e:\n        print(f"agy_route: khong chay duoc {lenh[0]} ({type(e).__name__})", file=sys.stderr)\n        return 4\n',
     '    except OSError as e:\n        print(f"agy_route: khong chay duoc {lenh[0]} ({type(e).__name__})", file=sys.stderr)\n        return 0\n',
     "ragy_khong_chay_duoc_agy"),
    ("R3_bo_bo_dau_cach", '(gia_tri or "").replace(" ", "")', '(gia_tri or "")', "ragy_order_bien"),
    ("R3_reset_nhan_gia_tri", "            if a.thu_tu is not None:\n", "            if False:\n", "ragy_order_bien"),
    ("R3_xoa_khong_kiem_ton_tai", "    if tep.exists() or tep.is_symlink():\n        tep.unlink()",
     "    if True:\n        tep.unlink()", "ragy_order_bien"),
    ("R4_thu_tu_khong_chuoi", '        if not isinstance(d["thu_tu"], str):\n', "        if False:\n", "ragy_loi_cau_hinh"),
    ("R4_san_ngoai_mien", "    if not 0 <= san <= 1:\n", "    if False:\n", "ragy_loi_cau_hinh"),
    ("R4_usage_timeout_vo_han", '    if not 0 < tran < float("inf"):', "    if False:", "ragy_loi_cau_hinh"),
    ("R4_tl_cmd_sai", "        if not (isinstance(ds, list) and ds and all(isinstance(x, str) for x in ds)):\n",
     "        if False:\n", "ragy_do_kenh_dong_stdin_va_tl_mac_dinh"),
    ("R4_rc3", "        return 3\n", "        return 0\n", "ragy_loi_cau_hinh"),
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
    ("N19_bo_tran_usage", '"--output-format", "json"], env, tran, cwd_thuc)', '"--output-format", "json"], env, None, cwd_thuc)',
     "ragy_usage_treo_sau_dang_nhap"),
    ("B6_bo_kiem_nguon_dau_kiem_sub", '    kq_nguon = kiem_nguon_sub(env_cha, cwd=cwd_thuc)\n    bn = _tao_bien_nhan(agy, None, None, env, cwd_thuc, kq_nguon)\n    if not kq_nguon["sach"]:',
     '    kq_nguon = kiem_nguon_sub(env_cha, cwd=cwd_thuc)\n    bn = _tao_bien_nhan(agy, None, None, env, cwd_thuc, kq_nguon)\n    if False:',
     "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_ghi_gia_tri_vao_bien_nhan",
     'return f"nguon khoa dotenv ({k}) tai {p}"', 'return f"nguon khoa dotenv ({dong}) tai {p}"',
     "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_chan_nguon_roi_rc3", '    if k.get("chan_nguon"):\n        print(f"agy_route: chan nguon',
     '    if False:\n        print(f"agy_route: chan nguon', "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_chi_quet_ung_vien_dau", "    return tuple(kq)", "    return tuple(kq[:1])", "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_cho_chay_khi_nha_rong", '    if not homes:\n        return {"sach": False',
     '    if False:\n        return {"sach": False', "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_leo_dotenv_ngoai_kho", "    if enclosing:\n        cur = cwd_thuc",
     "    if True:\n        cur = cwd_thuc", "ragy_kiem_nguon_hop_va_kiem_sub"),
    ("B6_bo_kiem_lai_bam", "    try:\n        kiem_lai_bien_nhan(bn, env_cha)",
     "    try:\n        pass", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("B6_tu_bat_o2_chua_duyet", "    if not _co_o1_hoac_o2():", "    if False:", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("B1_bo_san_version", "    if rc_v != 0 or pb is None or not dat(pb): raise", "    if False: raise",
     "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("B1_dao_thu_tu_version_sau_models", "    if not kq_nguon[\"sach\"]: raise LoiCauHinh(kq_nguon[\"ly_do\"])",
     "    if False: raise LoiCauHinh(kq_nguon[\"ly_do\"])", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("A1_bo_kiem_co_settings", "        _kiem_doi_so_exec(doi_so)", "        pass", "ragy_b1_san_phien_ban_va_bien_nhan"),
    ("W1_bo_tat_bytecode", "            sys.dont_write_bytecode = True\n", "", "ragy_b1_khong_ghi_bytecode"),
    ("W2_khong_tra_lai_co", "            sys.dont_write_bytecode = co_cu\n", "            pass\n",
     "ragy_b1_tra_lai_co_bytecode"),
    ("W3_tra_lai_ngoai_finally", "        finally:\n            sys.dont_write_bytecode = co_cu\n",
     "            sys.dont_write_bytecode = co_cu\n        finally:\n            pass\n", "ragy_b1_tra_lai_co_bytecode"),
    ("M1_doc_tron_tep", "iter(lambda: f.read(1 << 20), b\"\")", "[f.read()]", "ragy_bam_tep_theo_khoi"),
    ("M2_chi_khoi_dau", "iter(lambda: f.read(1 << 20), b\"\")", "[f.read(1 << 20)]", "ragy_bam_tep_theo_khoi"),
    ("M3_het_bo_nho_ra_traceback", "except (OSError, MemoryError) as e", "except OSError as e", "ragy_bam_tep_theo_khoi"),
    ("M4_bo_kiem_tep_vang", "if not (p := Path(duong_dan)).is_file(): raise", "if (p := Path(duong_dan)) is None: raise", "ragy_bam_tep_theo_khoi"),
]


# Đột biến chỉ có nghĩa trên POSIX:
# - `R2_loc_phan_biet_hoa_thuong`: Windows tự gộp tên biến môi trường không phân biệt hoa thường, nên ca
#   `ragy_env_khoa` không dựng được biến chữ thường và đột biến là TƯƠNG ĐƯƠNG trên nền ấy (đo ASUS-LAPTOP 20-12-2026).
# - `R8_bo_kill_truc_tiep`: trên Windows `_giet_cay` chạy `taskkill /F /T /PID` trước `proc.kill()`, và
#   `ragy_usage_treo_sau_dang_nhap` chỉ đo `os.kill(pid, 0)` trên POSIX; bỏ `proc.kill()` là tương đương khi `taskkill` chạy.
CHI_POSIX = {"R2_loc_phan_biet_hoa_thuong", "R8_bo_kill_truc_tiep"}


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
    sys.path.insert(0, str(GOC.parents[1] / "ops"))
    from chon_dot_bien import loc
    chay, so_bo_qua, _ = loc(GOC.parents[1], ".claude/dev/agy_route_test.py", DB, lambda d: (d[0], ".claude/dev/agy_route.py", d[1], d[3]))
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
    for ten, cu, moi, dich in chay:
        if ten in CHI_POSIX and os.name == "nt":
            bo_qua.append(ten)   # KHÔNG tính là giết: tương đương trên Windows, trừ khỏi mẫu số — xem CHI_POSIX
            continue
        if nguon.count(cu) != 1 or dich not in ten_ca:
            song.append(f"{ten}: chuoi cu xuat hien {nguon.count(cu)} lan / ca dich {dich} khong co")
            continue
        d = Path(tempfile.mkdtemp(prefix="agyrt-mut-"))
        try:
            m = d / ".claude" / "dev" / "agy_route.py"
            m.parent.mkdir(parents=True, exist_ok=True)
            m.write_text(nguon.replace(cu, moi), encoding="utf-8")
            (d / "ops").mkdir(exist_ok=True)
            shutil.copy2(GOC.parents[1] / "ops" / "cloud_agent_creds.py", d / "ops" / "cloud_agent_creds.py")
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
    print(f"agy_route tests: {qua}/{len(CA)} ca QUA · {giet}/{len(chay) - len(bo_qua)} dot bien GIET" + ("" if so_bo_qua is None else f", bo qua {so_bo_qua} khong bi cham"))
    return 0 if qua == len(CA) and DB and giet == len(chay) - len(bo_qua) else 1


if __name__ == "__main__":
    sys.exit(main())

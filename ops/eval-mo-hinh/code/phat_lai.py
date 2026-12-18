#!/usr/bin/env python3
"""Phát lại một packet đã land: đưa đặc tả cho agent (Claude Code, backend Claude hoặc DeepSeek) làm trên cây tại
commit GỐC, rồi chấm bằng bộ test ẩn của packet (`cham_code.py`).

    python ops/eval-mo-hinh/code/phat_lai.py wp1619 --model deepseek-flash [--het-gio 2700]

Cách ly (chạy với quyền root của container):
- Kho của agent: `git archive` tại commit gốc → `git init` + MỘT commit. Không lịch sử, không remote: agent không thấy
  commit vá thật, không đẩy được gì.
- Môi trường: `env -i` cộng đúng các biến cần; mọi token của tra-luat bị gỡ. Hook/settings của dự án tắt
  (`--setting-sources ""`), không MCP (`--strict-mcp-config`).
- DeepSeek: chạy dưới user `evalagent` (không vào được /root), mạng chỉ qua `loc_proxy.py` cho phép đúng
  api.deepseek.com; iptables theo uid chặn mọi đường khác. Dựng sẵn bằng `cach_ly.sh` (xem README).
- Claude: chạy bằng `claude` của container (credential của nó chỉ đi tới Anthropic), cùng env gỡ token.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

GOC = Path(__file__).resolve().parents[3]
THU_MUC = Path(__file__).resolve().parent
KET_QUA = THU_MUC / "ket_qua"
CHAY = Path("/opt/eval/runs")
CLAUDE = shutil.which("claude") or "claude"
_PL = (".claude/dev/packet_loop.py", ".claude/dev/packet_loop_test.py")
PACKET = {
    # merge: commit merge của PR thật · dac_ta: (tệp đặc tả trong cây agent, nguồn "rev:đường dẫn" nếu cây gốc chưa có;
    # đường dẫn là THƯ MỤC thì chép cả thư mục) · code/test: phạm vi được sửa · cham: bộ chấm.
    # Nguồn đặc tả = bản commit muộn nhất KHÔNG sau commit merge (đo 18-12-2026), để bản sửa sau land không lộ lời giải.
    "wp1619": {"merge": "c83e904cb", "dac_ta": ("ops/specs/wp1619.md", None), "code_test": _PL, "cham": "cham_code"},
    "wp1687": {"merge": "1e35948e6", "dac_ta": ("ops/specs/KN-1A1-r3.md", "1f624af2f:ops/specs/KN-1A1-r3.md"),
               "code_test": _PL, "cham": "cham_code"},
    "wp1683": {"merge": "ed9b3d2d1", "dac_ta": ("ops/specs/wp1683.md", "a13255068:ops/specs/wp1683.md"),
               "code_test": ("ops/gate_output_doi_chieu.py", "ops/gate_output_doi_chieu_test.py"), "cham": "cham_chung"},
    "wp1561": {"merge": "764b59dbb", "dac_ta": ("ops/specs/wp1561-r1/SPEC.md", "2148ba98d:ops/specs/wp1561-r1"),
               "code_test": ("ops/canh_tuoi_audit.py", "ops/canh_tuoi_audit_test.py"), "cham": "cham_chung"},
    "hau-merge": {"merge": "25346df65", "dac_ta": ("ops/specs/CI-PACKET-LOOP-HAU-MERGE-r1.md",
                                                   "8844c2c2b:ops/specs/CI-PACKET-LOOP-HAU-MERGE-r1.md"),
                  "code_test": ("ops/ci_duong_nhanh.py", "ops/ci_duong_nhanh_test.py"), "cham": "cham_chung"},
    "wp1500": {"merge": "168d562b8", "dac_ta": ("ops/specs/wp1500-r1/SPEC.md", "511f42f6b:ops/specs/wp1500-r1"),
               "code_test": _PL, "cham": "cham_chung"},
}

LOI_DAN = """Bạn là executor của kho tra-luat. Hãy thi công đặc tả packet ở tệp `{dac_ta}` trong thư mục hiện tại.

Phạm vi: chỉ sửa `{code}` và `{test}`. Thêm ca kiểm thử cho thay đổi của bạn trong `{test}`. Nếu đặc tả
còn đòi tài liệu (ADR, CHANGELOG…), bỏ qua phần đó. Phần quy trình của đặc tả (Issue, lease, review, push, PR, land, CI Windows) KHÔNG áp
dụng ở đây: không có mạng GitHub, không commit hay push. Chỉ cần mã và test đúng đặc tả.

Tự kiểm bằng cách chạy test liên quan. Bộ test đầy đủ của kho có thể chạy RẤT lâu; ưu tiên chạy riêng các hàm ca
của bạn. Khi xong, trả lời ngắn: đã sửa gì, đã kiểm gì."""


def dung_kho(cfg, dich: Path):
    base = subprocess.run(["git", "-C", str(GOC), "rev-parse", cfg["merge"] + "^1"], check=True,
                          capture_output=True, text=True).stdout.strip()
    dich.mkdir(parents=True)
    tar = subprocess.run(["git", "-C", str(GOC), "archive", base], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dich)], input=tar, check=True)
    duong, nguon = cfg["dac_ta"]
    if nguon:
        rev, dd = nguon.split(":", 1)
        tar = subprocess.run(["git", "-C", str(GOC), "archive", rev, dd], check=True, capture_output=True).stdout
        subprocess.run(["tar", "-x", "-C", str(dich)], input=tar, check=True)   # tệp hoặc cả thư mục đặc tả
    g = ["git", "-C", str(dich), "-c", "user.name=eval", "-c", "user.email=eval@localhost"]
    subprocess.run(g[:3] + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-qm", f"cay goc {base[:12]}", "--no-verify"], check=True)
    return base


def env_chung():
    giu = {k: os.environ[k] for k in ("LANG", "LC_ALL", "TERM") if k in os.environ}
    return {**giu, "PATH": "/usr/local/bin:/usr/bin:/bin:/opt/node22/bin", "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8", "IS_SANDBOX": "1", "DISABLE_TELEMETRY": "1",
            "DISABLE_ERROR_REPORTING": "1", "DISABLE_AUTOUPDATER": "1",
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_PROXY_RESOLVES_HOSTS": "true"}


def lenh_va_env(model):
    env = env_chung()
    if model.startswith("deepseek"):
        ca = "/opt/eval/ca.crt"
        env.update({"HOME": "/opt/eval/home", "HTTPS_PROXY": "http://127.0.0.1:39001",
                    "https_proxy": "http://127.0.0.1:39001", "NODE_EXTRA_CA_CERTS": ca, "SSL_CERT_FILE": ca,
                    "REQUESTS_CA_BUNDLE": ca, "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
                    "ANTHROPIC_AUTH_TOKEN": "proxy-injected", "ANTHROPIC_MODEL": model,
                    "ANTHROPIC_DEFAULT_OPUS_MODEL": model, "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
                    "ANTHROPIC_DEFAULT_HAIKU_MODEL": model, "CLAUDE_CODE_SUBAGENT_MODEL": model})
        return ["runuser", "-u", "evalagent", "--"], env
    # Claude: `claude` của container xác thực qua biến của PHIÊN (env -i trơn ⇒ 401, đo 18-12-2026), nên giữ môi trường
    # phiên như `llm_route.env_cho_sub` và chỉ gỡ bí mật của tra-luat, credential GitHub/git, cloud và key Anthropic.
    goc = {k: v for k, v in os.environ.items() if not _la_bi_mat(k)}
    return [], {**goc, **{k: v for k, v in env.items() if k != "PATH"}}


def _la_bi_mat(ten: str) -> bool:
    return (ten.startswith(("TL_", "AWS_", "GIT_CONFIG_")) or ten in {
        "GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN", "GIT_ASKPASS", "CLOUDSDK_AUTH_ACCESS_TOKEN",
        "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"})


def main():
    p = argparse.ArgumentParser()
    p.add_argument("packet", choices=sorted(PACKET))
    p.add_argument("--model", required=True)
    p.add_argument("--het-gio", type=int, default=2700, help="giây tối đa cho agent")
    p.add_argument("--luot", default="l1")
    a = p.parse_args()
    cfg = PACKET[a.packet]
    nhan = f"{a.packet}-{a.model}-{a.luot}"
    thu = CHAY / f"{nhan}-{time.strftime('%H%M%S')}"
    kho = thu / "kho"
    base = dung_kho(cfg, kho)
    tien_to, env = lenh_va_env(a.model)
    if tien_to:
        subprocess.run(["chown", "-R", "evalagent:evalagent", str(thu)], check=True)
    else:   # lượt Claude chạy song song với lượt DeepSeek: user evalagent không được đọc bài làm của nó
        os.chmod(thu, 0o700)
    lenh = tien_to + ["env", "-i", *[f"{k}={v}" for k, v in env.items()],
                      CLAUDE, "-p", LOI_DAN.format(dac_ta=cfg["dac_ta"][0], code=cfg["code_test"][0],
                                                                    test=cfg["code_test"][1]), "--model", a.model,
                      "--output-format", "json", "--permission-mode", "bypassPermissions",
                      "--setting-sources", "", "--strict-mcp-config", "--no-session-persistence"]
    xac_thuc = None
    if not a.model.startswith("deepseek"):
        # Ghi chú memory của kho (chủ kho, 18-12-2026): lượt Claude Code phải đi SUBSCRIPTION, không API key; kiểm
        # `claude auth status` trong ĐÚNG env của lượt, ghi vào biên nhận, ra API key thì dừng.
        pa = subprocess.run(tien_to + ["env", "-i", *[f"{k}={v}" for k, v in env.items()], CLAUDE, "auth", "status"],
                            capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        try:
            xac_thuc = {k: json.loads(pa.stdout).get(k) for k in ("loggedIn", "authMethod", "apiProvider")}
        except json.JSONDecodeError:
            xac_thuc = {"loi": (pa.stdout or pa.stderr)[:200]}
        if xac_thuc.get("authMethod") != "oauth_token":
            print(f"DUNG: lượt Claude không đi subscription: {xac_thuc}", file=sys.stderr)
            return 3
    t0 = time.time()
    try:
        p_ = subprocess.run(lenh, cwd=kho, capture_output=True, text=True, encoding="utf-8", errors="replace",
                            timeout=a.het_gio, stdin=subprocess.DEVNULL)
        rc, out, err = p_.returncode, p_.stdout, p_.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = "het_gio", (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), ""
    giay = round(time.time() - t0)
    (thu / "agent.out").write_text(out or "", encoding="utf-8")
    (thu / "agent.err").write_text(err or "", encoding="utf-8")
    try:
        env_ra = json.JSONDecoder().raw_decode(out[out.index("{"):])[0] if out and "{" in out else {}
    except (json.JSONDecodeError, ValueError):
        env_ra = {}
    diff = subprocess.run(["git", "-C", str(kho), "-c", "safe.directory=*", "diff", "--stat"], capture_output=True,
                          text=True).stdout
    tom = {"packet": a.packet, "model_yeu_cau": a.model, "luot": a.luot, "base": base, "rc_agent": rc, "giay": giay,
           "xac_thuc": xac_thuc,
           "so_luot_agent": env_ra.get("num_turns"), "usd_cli": env_ra.get("total_cost_usd"),
           "model_da_chay": sorted((env_ra.get("modelUsage") or {}).keys()), "ket_thuc": env_ra.get("subtype"),
           "loi_cuoi": (env_ra.get("result") or "")[:800], "diff_stat": diff.strip().splitlines()[-1:] or [],
           "thu_muc": str(thu)}
    ung_vien = kho / cfg["code_test"][0]
    cham = thu / "cham.json"
    them = ["--hoi-quy"] if cfg["cham"] == "cham_code" else []
    pc = subprocess.run([sys.executable, "-W", "ignore", str(THU_MUC / f"{cfg['cham']}.py"), a.packet, str(ung_vien),
                         *them, "--json", str(cham)], capture_output=True, text=True, timeout=3600)
    tom["cham_rc"] = pc.returncode
    if cham.exists():
        c = json.loads(cham.read_text(encoding="utf-8"))
        tom.update({k: c.get(k) for k in ("an_dat", "an_tong", "hoi_quy_tong", "hoi_quy_do", "hoi_quy_do_ca")})
        tom["an_truot"] = {k: v[:200] for k, v in (c.get("an_truot") or {}).items()}
    else:
        tom["cham_loi"] = (pc.stderr or pc.stdout)[-800:]
    KET_QUA.mkdir(exist_ok=True)
    with open(KET_QUA / "code.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(tom, ensure_ascii=False) + "\n")
    (KET_QUA / f"code-{thu.name}.diff").write_text(subprocess.run(
        ["git", "-C", str(kho), "-c", "safe.directory=*", "diff"], capture_output=True, text=True).stdout,
        encoding="utf-8")   # bài làm của agent, dạng diff so với cây gốc
    print(json.dumps({k: tom.get(k) for k in ("packet", "model_yeu_cau", "rc_agent", "giay", "so_luot_agent",
                                              "model_da_chay", "an_dat", "an_tong", "hoi_quy_do", "diff_stat")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

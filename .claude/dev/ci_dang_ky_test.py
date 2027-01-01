#!/usr/bin/env python3
"""Sổ test sống: kiểm phạm vi, lời gọi CI, rc và bằng chứng dương."""
import argparse
import base64
import concurrent.futures
import contextlib
import datetime
import errno
import hashlib
import importlib.util
import io
import json
import math
import os
import pathlib
import re
import shlex
import shutil
import signal
import stat
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from unittest.mock import Mock, call, patch

import yaml

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="backslashreplace")

ROOT = pathlib.Path(__file__).resolve().parents[2]
GOC = (".claude/dev", ".claude/hooks", ".githooks", ".github/checks", "scripts/tl_core")
OPS_REVIEWS = "ops/reviews/"
MOI_TRUONG_CI = "github-actions/linux"
MOI_TRUONG_WINDOWS = "github-actions/windows"
MOI_TRUONG_DA_BIET = frozenset({MOI_TRUONG_CI, MOI_TRUONG_WINDOWS})
LAUNCHER_WORKFLOW = ROOT / ".github/workflows/launcher-windows.yml"
CI_WORKFLOW = ROOT / ".github/workflows/ci.yml"
WP1633 = "ops/wp1633_wire_control_test.py"
MOI = {
    WP1633: (
        r"\Atest_C01_json_bytes \([^)\n]+\) \.\.\. ok\n"
        r"test_C02_sha256 \([^)\n]+\) \.\.\. ok\n"
        r"test_C03_base64 \([^)\n]+\) \.\.\. ok\n"
        r"test_C04_sshsig \([^)\n]+\) \.\.\. "
        # C04 in bằng chứng OpenSSH giữa tên ca và kết quả unittest trên stderr.
        r"ssh-keygen executable=[^\n]+\n"
        r"ssh-keygen keygen rc=0\nssh-keygen sign rc=0\nssh-keygen correct rc=0\n"
        r'correct stdout_match=Good "wp1633-test" signature for fixture\n'
        r"ssh-keygen wrong-payload rc=[1-9][0-9]*\nwrong-payload stderr_match=incorrect signature\n"
        r"ssh-keygen wrong-namespace rc=[1-9][0-9]*\nwrong-namespace stderr_match=namespace does not match\n"
        r"ok\n\n-+\nRan 4 tests in [0-9]+(?:\.[0-9]+)?s\n\nOK\n?\Z"
    ),
    ".claude/dev/doc_receipt_thu_hoi_test.py": r'^doc_receipt_thu_hoi tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',
    ".claude/dev/agy_route_test.py": r'^agy_route tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',   # #1802
    ".claude/dev/launcher_agy_test.py": r'^launcher_agy tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',   # #1807
    ".claude/dev/launcher_agy_api_test.py": r'^launcher_agy_api tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',   # #1808 3b
    ".claude/dev/launcher_agy_run_test.py": r'^launcher_agy_run tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',   # #1808 3c
    ".claude/dev/chon_reviewer_test.py": r"(?s)nền: (\d+)/(\d+) đạt.*TỔNG: ĐẠT",
    ".claude/dev/gh_readback_test.py": r"gh_readback tests: (\d+)/(\d+) ca QUA \(hong 0\)",
    ".claude/dev/mcp_gh_test.py": r"(?s)CA\s+: (\d+)/(\d+) đạt · 0 đỏ · ĐẠT.*ĐỘT BIẾN.*ĐẠT.*TỔNG: ĐẠT",
    ".claude/dev/mcp_github_doc_test.py": r"mcp_github_doc tests: (\d+)/(\d+) ca QUA \(hong 0, bo qua 0\)",
    "scripts/tl_core/llm_route_test.py": r"^llm_route tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$",
    ".claude/dev/probe_mang_test.py": r"(?s)tự đột biến cổng: 9/9 chết.*named mutant probe_missing_tool_executes_git: 1/1 chết.*nền: 11/11 đạt.*TỔNG: ĐẠT",
    # GIU NGUYEN `\d+` — M4 dong bang hanh vi Linux, va mau nay la duong Linux di qua.
    # Lo #319 (`0/0 bi giet` lot vi `bang_chung_xanh` chi soi hai nhom CA) CO THAT va
    # co SAN tu base, nhung bit no o day la doi hanh vi Linux — ngoai pham vi packet
    # #456. Chot tuong duong duoc dat o duong WINDOWS (`MOI_WINDOWS`), la noi dot bien
    # bat buoc cua A2 thuc su bieu hien. Lo phia Linux: #647 dong o tang che do du
    # (`MAU_DAY_DU`), mau nay van giu nguyen.
    ".claude/hooks/pretooluse_guard_test.py": r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN \d+/\d+ bi giet.*TONG: DAT",
    ".claude/hooks/subagent_ghi_detect_test.py": r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN \d+/\d+ bi giet.*TONG: DAT",
    "ops/nhanh_don_duoc_test.py": r"^(\d+)/(\d+)$",
    "ops/kiem_ho_so_land_test.py": r"^(\d+)/(\d+)$",
    "ops/kiem_nhan_hint_test.py": r"^(\d+)/(\d+)$",
    "ops/codex_cloud_setup_test.py": r"^(\d+)/(\d+)$",
    "ops/land_evidence_nguon_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/don_rac_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/ci_provenance_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/danh_gia_gate_test.py": r"\A(?:A\.c17: CHƯA ĐO ĐƯỢC \(hoãn sang C\.c15\)\n)?CA: ([1-9][0-9]*)/(\1) dat\nDOT BIEN: ([1-9][0-9]*)/\3 bi giet dung ly do\nDOI CHUNG: 1/1 dat\nTONG: DAT\n?\Z",
    "ops/cloud_agent_creds_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/gate_output_doi_chieu_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/canh_tuoi_audit_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/\3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z",
    "ops/canh_do_lien_tiep_test.py": r"\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z",
    "ops/chon_dot_bien_test.py": r"\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTONG: DAT\n?\Z",
    "ops/gas_registry_test.py": r"\ACA: (48)/(48) dat\nDOI CHUNG: 20/20 dung cho\nKHUON: 9/9 bi tu choi\nTONG: DAT\n?\Z",
    "ops/deepseek_ban_va_test.py": r'^deepseek_ban_va tests: ([1-9]\d*)/(\1) ca QUA · ([1-9]\d*)/(\3) dot bien GIET$',   # #1927
    "ops/kiem_dong_wp_gate_test.py": r"\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z",
    "ops/kiem_dong_wp_mo_lai_test.py": r"\ACA: ([1-9]\d*)/(\1) dat\nDOT BIEN: ([1-9]\d*)/(\3) bi giet dung ly do\nTU KIEM PHAN HANG: DAT \([1-9]\d* dot bien\)\nTONG: DAT\n?\Z",
}
# Tap mau THAY THE, chi dung khi nen dang chay la Windows. Windows nhan HAI dang:
#   (a) dong da cat dot bien;  (b) dong Linux day du — ai do chay tay do du van DAT (A3).
# CA HAI deu doi so dot bien KHAC 0 (`[1-9]\d*`). Do la chot tuong duong `len(DOT_BIEN)>0`
# o tang so dang ky, va la thu giet dot bien bat buoc thu hai cua A2 (nhanh Windows in
# `DOT BIEN 0/0 bi giet`). Dat o DAY chu khong o `MOI` vi dot bien ay bieu hien tren
# WINDOWS; siet `MOI` se doi hanh vi Linux, trai M4 (finding P2 cross-review luot 1).
MOI_WINDOWS = {
    ".claude/hooks/pretooluse_guard_test.py": (
        r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN [1-9]\d* muc KHONG DO TREN WINDOWS"
        r".*TONG: DAT",
        r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN [1-9]\d*/[1-9]\d* bi giet"
        r".*TONG: DAT",
    ),
}
CACH_LY = {}
DA_NOI = {
    ".claude/dev/ci_dang_ky_test.py",
    ".claude/dev/codex_cred_test.py", ".claude/dev/gate_lifecycle_test.py",
    ".claude/dev/idiom_py_test.py", ".claude/dev/launcher_test.py",
    ".claude/dev/packet_loop_test.py", ".githooks/eol_policy_test.py",
    ".githooks/pre_push_test.py", ".github/checks/ci_phamvi_test.py",
    "ops/bien_nhan_v2_test.py",
    "ops/ci_duong_nhanh_test.py",
    "ops/kiem_lease_pr_test.py",   # #1445 r1: goi truc tiep tu .github/workflows/lease-pr.yml
    "ops/cong_cu_test.py", "ops/lease_publish_test.py",
    "scripts/tl_core/command_registry_test.py",
}
DANG_KY = set(MOI) | DA_NOI


def _git_bo_qua(root, ds, chay=subprocess.run):
    """Tệp Git BỎ QUA và KHÔNG tracked trong `ds`.
    WP748 r18 (G5 g17: k01 đỏ vì gương `.codex/hooks/*_test.py` bị `.gitignore` mà
    `rglob` vẫn thấy, ra "vị trí chưa biết") — fix. `check-ignore` mặc định KHÔNG báo
    tệp đã tracked, nên test tracked vẫn hiện. Fail-close: không phải gốc kho Git,
    hoặc git không chạy/không đo được (rc ngoài 0/1) ⇒ rỗng, mọi tệp vẫn được đếm."""
    if not ds or not (root / ".git").exists():
        return set()
    try:
        r = chay(["git", "-C", str(root), "check-ignore", "-z", "--stdin"],
                 input="".join(x + "\0" for x in ds), capture_output=True, text=True,
                 encoding="utf-8", errors="surrogateescape", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return set()
    if r.returncode not in (0, 1):
        return set()
    return set(r.stdout.split("\0")) & set(ds)


def tim(root, chay=subprocess.run):
    """Trả (test sống, hiện vật, vị trí lạ); ops chỉ nhận tệp mức đỉnh.
    Tệp Git bỏ qua mà không tracked không thuộc cây ⇒ không đếm (xem `_git_bo_qua`)."""
    song, hien_vat, la = set(), set(), set()
    ds = sorted(p.relative_to(root).as_posix() for p in root.rglob("*_test.py"))
    bo_qua = _git_bo_qua(root, ds, chay)
    for q in ds:
        if q in bo_qua:
            continue
        if q.startswith(OPS_REVIEWS):
            hien_vat.add(q)
        elif any(q.startswith(g + "/") for g in GOC) or (q.startswith("ops/") and q.count("/") == 1):
            song.add(q)
        else:
            la.add(q)
    return song, hien_vat, la


def bi_tat(x): return x is False or (isinstance(x, str) and x.strip().lower() in ("false", "${{ false }}"))


def _runner_matrix_dung(expr):
    if not isinstance(expr, str) or "fromJSON(" not in expr:
        return False
    compact = re.sub(r"\s+", " ", expr)
    if not all(x in compact for x in ("github.event_name", "workflow_dispatch",
                                       "inputs.runner_set", "windows-only")):
        return False
    try:
        arrays = [json.loads(x) for x in re.findall(r"'(\[[^']*\])'", expr)]
    except json.JSONDecodeError:
        return False
    return arrays == [["windows-latest"], ["windows-latest", "ubuntu-latest"]]


def _python_matrix_dung(expr):
    if not isinstance(expr, str):
        return False
    compact = re.sub(r"\s+", " ", expr)
    windows = re.search(r"matrix\.os\s*==\s*'windows-latest'.*'3\.13'.*'3\.11'", compact)
    ubuntu = re.search(r"matrix\.os\s*==\s*'ubuntu-latest'.*'3\.11'.*'3\.13'", compact)
    return bool(windows or ubuntu)


def loi_launcher_windows(source=None):
    source = LAUNCHER_WORKFLOW.read_text(encoding="utf-8") if source is None else source
    try:
        data = yaml.safe_load(source) or {}
    except yaml.YAMLError as e:
        return [f"launcher Windows YAML lỗi: {e}"], 1
    triggers = data.get("on", data.get(True))
    if not isinstance(triggers, dict):
        return ["launcher Windows thiếu trigger map"], 1
    dispatch = triggers.get("workflow_dispatch")
    runner = ((dispatch or {}).get("inputs") or {}).get("runner_set") if isinstance(dispatch, dict) else None
    expected = {"required": True, "default": "windows-only", "type": "choice",
                "options": ["windows-only", "windows-and-ubuntu"]}
    job = ((data.get("jobs") or {}).get("launcher") or {})
    matrix = ((job.get("strategy") or {}).get("matrix") or {}).get("os")
    setup = next((s for s in (job.get("steps") or [])
                  if isinstance(s, dict) and s.get("uses") == "actions/setup-python@v5"), {})
    checks = [
        (isinstance(runner, dict) and all(runner.get(k) == v for k, v in expected.items()),
         "launcher Windows sai hợp đồng workflow_dispatch.runner_set"),
        (all(name in triggers for name in ("push", "pull_request")),
         "launcher Windows thiếu hợp đồng non-dispatch"),
        (_runner_matrix_dung(matrix), "launcher Windows sai ánh xạ runner dispatch/non-dispatch"),
        (_python_matrix_dung((setup.get("with") or {}).get("python-version")),
         "launcher Windows sai ánh xạ Python Windows=3.13 Ubuntu=3.11"),
    ]
    return [message for ok, message in checks if not ok], len(checks)


_TIEN_TO_CAI = (["pip"], ["pip3"], ["uv", "pip"],
                ["python", "-m", "pip"], ["python3", "-m", "pip"])
_TUY_CHON_AN_TOAN = frozenset({"--quiet", "-q", "--no-cache-dir",
                               "--disable-pip-version-check", "--no-input"})
_TEN_GOI = re.compile(r"^([A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)(?:\[([A-Za-z0-9](?:[A-Za-z0-9._,-]*[A-Za-z0-9])?)\])?(.*)$")
_TRINH_PY = re.compile(r"^python(?:3(?:\.\d+)?)?$")

def _cuoi_thay_lenh(run, start):
    """Tìm biên $(...) theo quote/ngoặc; không thực thi nội dung."""
    i, depth, quote, word = start + 2, 1, "", False
    while i < len(run):
        c = run[i]
        if c == "\\" and quote != "'":
            word |= run[i + 1:i + 2] != "\n"
            i += 2
            continue
        if quote:
            if c == quote: quote = ""
        elif c == "#" and not word:
            end = run.find("\n", i)
            i = len(run) if end < 0 else end
            continue
        elif c in "'\"": quote = c
        elif c == "(": depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0: return i
        word = bool(quote) or c not in " \t\n;|&()"
        i += 1
    raise ValueError("command substitution chưa đóng")


def _kiem_khuon_shell(items):
    """Opaque vẫn phải thuộc grammar: list, if/then/elif/else/fi, nhóm { list; }.
    Mỗi condition/body phải có lệnh; không nhận compound trong condition hoặc header lồng inline.
    """
    stack = []
    for argv, op, key in items:
        tail = argv[1:] if key else argv
        if key in ("if", "{"):
            if stack and stack[-1][1] == "condition": raise ValueError("compound trong condition ngoài miền")
            stack.append([key, "condition" if key == "if" else "group", False])
        elif key in ("then", "elif", "else", "fi", "}"):
            if not stack: raise ValueError("từ khóa đóng không có khối")
            frame = stack[-1]
            expected = {"then": {"condition"}, "elif": {"body"}, "else": {"body"},
                        "fi": {"body", "else"}, "}": {"group"}}[key]
            if frame[1] not in expected or not frame[2]: raise ValueError("khối sai thứ tự hoặc rỗng")
            if key in ("fi", "}"):
                if tail: raise ValueError("đối số sau từ khóa đóng")
                stack.pop()
                if stack: stack[-1][2] = True
                continue
            frame[1], frame[2] = {"then": "body", "elif": "condition", "else": "else"}[key], False
        elif key or argv[0] in _KHUNG_SHELL:
            raise ValueError("cấu trúc shell ngoài miền")
        if key and not tail and op != "\n": raise ValueError("header thiếu lệnh")
        if key and tail and tail[0] in _KHUNG_SHELL: raise ValueError("header lồng inline ngoài miền")
        if tail and stack: stack[-1][2] = True
    if stack: raise ValueError("khối shell chưa đóng")


def _dong_logic(run, depth=0):
    """Lexer đóng cho lệnh trực tiếp và cấu trúc opaque do _kiem_khuon_shell nhận.
    Giữ cờ ngoài miền cùng argv; không dựng argv bằng split() khi lexer thất bại.
    Heredoc là dữ liệu của lệnh gọi: bỏ qua thân, không nhận mã nhúng thành lệnh shell.
    """
    if depth > 16: raise ValueError("lồng command substitution ngoài miền")
    out, cur, quote, bad, before, here, i = [], "", "", False, False, None, 0
    need, compound, word, items = False, False, False, []
    def emit(op=""):
        nonlocal cur, bad, before, need, compound, word
        argv = shlex.split(cur)
        if op not in ("", "\n", ";", "&", "&&", "|", "||"): raise ValueError("toán tử ngoài miền")
        if not argv and op not in ("", "\n"): raise ValueError("thiếu lệnh")
        if argv:
            key = argv[0] if argv[0] in _KHUNG_SHELL and re.match(re.escape(argv[0]) + r"(?:\s|$)", cur.lstrip()) else ""
            if need and key in ("then", "elif", "else", "fi", "}"): raise ValueError("thiếu toán hạng trước từ khóa")
            items.append((argv, op, key))
            need = op in ("&&", "||", "|")
        after = op not in ("", "\n", ";", "&&")
        compound |= after
        if argv: out.append((argv, bad or before or after))
        cur, bad, before, word = "", False, after, False
    run = run or ""
    while i < len(run):
        c = run[i]
        if not quote and ord(c) < 32 and c not in "\n\t":
            raise ValueError("ký tự điều khiển ngoài miền")
        if c == "\\" and quote != "'":
            if i + 1 == len(run): raise ValueError("escape chưa đóng")
            nxt = run[i + 1]
            if not quote and ord(nxt) < 32 and nxt not in "\n\t":
                raise ValueError("ký tự điều khiển escape ngoài miền")
            if nxt != "\n": cur += c + nxt; word = True
            i += 2; continue
        if quote != "'" and c == "$":
            while run[i + 1:i + 3] == "\\\n": run = run[:i + 1] + run[i + 3:]
            nxt = run[i + 1:i + 2]
            if nxt == "[" or (not quote and nxt in ("'", '"')):
                raise ValueError("expansion ngoài miền")
        if quote != "'" and run[i:i + 2] == "${":
            m = re.match(r"\$\{[A-Za-z_][A-Za-z0-9_]*(?::-[A-Za-z0-9_ ./+-]*)?\}", run[i:])
            if m is None: raise ValueError("parameter expansion ngoài miền hoặc chưa đóng")
            cur += "__THAM_SO__"; bad = True; word = True; i += m.end()
            continue
        if quote != "'" and run[i:i + 2] == "$(":
            end = _cuoi_thay_lenh(run, i)
            inner = _dong_logic(run[i + 2:end], depth + 1)
            if any(_nhan_lenh(t).related for t, _ in inner):
                raise ValueError("lệnh liên quan trong command substitution ngoài miền")
            # Chỉ giá trị opaque được bỏ qua; argv động của installer vẫn mang cờ bad.
            cur += "__THAY_LENH__"; bad = True; word = True; i = end + 1
            continue
        if quote != "'" and c == "`": raise ValueError("backtick ngoài miền")
        if quote:
            cur += c
            if c == quote: quote = ""
            elif quote == '"' and c in "$`": bad = True
        elif c in "'\"":
            quote = c; cur += c
        elif c == "#" and not word:
            while i < len(run) and run[i] != "\n": i += 1
            continue
        elif c in "()":
            raise ValueError("ngoặc trần ngoài miền lệnh đơn")
        elif run[i:i + 2] == "<<":
            m = re.match(r"<<(-?)[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2", run[i:])
            if m is None or here is not None: raise ValueError("heredoc ngoài miền")
            if i + m.end() < len(run) and run[i + m.end()] not in " \t\n;&|<>": raise ValueError("delimiter heredoc ngoài miền")
            here = (m[3], bool(m[1]), bool(m[2])); bad = True; word = True; cur += " <heredoc>"
            i += m.end(); continue
        elif c in "<>":
            end = i + 1
            while end < len(run) and run[end] in "<>": end += 1
            if run[i:end] not in ("<", ">", ">>"): raise ValueError("redirect ngoài miền")
            target = end
            while target < len(run):
                if run[target] in " \t": target += 1
                elif run[target:target + 2] == "\\\n": target += 2
                else: break
            if target == len(run) or run[target] in "\n;|&<>#": raise ValueError("redirect thiếu đích")
            cur += run[i:end]; bad = True; word = False; i = end
            continue
        elif c in ";&|\n":
            end = i + 1
            if c != "\n":
                while end < len(run) and run[end] in ";&|": end += 1
            emit(run[i:end]); i = end
            if c == "\n" and here:
                tag, tabs, quoted = here; here = None
                carry = ""
                while i < len(run):
                    end = run.find("\n", i); end = len(run) if end < 0 else end
                    line = run[i:end]; i = min(end + 1, len(run))
                    if not carry and (line.lstrip("\t") if tabs else line) == tag: break
                    scan_line = line.lstrip("\t") if tabs else line
                    logical = carry + scan_line
                    if not quoted and ("$(" in logical or "`" in logical):
                        raise ValueError("heredoc có command substitution ngoài miền")
                    slashes = len(logical) - len(logical.rstrip("\\"))
                    carry = logical[:-1] if not quoted and slashes % 2 else ""
                else: raise ValueError("heredoc chưa đóng")
            continue
        else:
            cur += c
            if c in "$`()<>*?[]{}": bad = True
            if c in "{}": compound = True
        word = bool(quote) or c not in " \t"
        i += 1
    if quote or here: raise ValueError("trích dẫn chưa đóng")
    emit()
    if need: raise ValueError("thiếu vế phải toán tử")
    _kiem_khuon_shell(items)
    control = {"if", "then", "elif", "else", "fi", "for", "while", "until", "do", "done", "case", "esac", "function", "select", "coproc", "time", "!", "[[", "]]"}
    conditional = compound or any(t[0] in control for t, _ in out)
    return [(t, b or conditional) for t, b in out]

def _doi_so_python(tok):
    if not tok or not _TRINH_PY.fullmatch(tok[0]): return None
    i = 1
    while i < len(tok):
        if tok[i] in ("-u", "-B", "-I", "-E", "-s", "-S", "-O", "-OO", "-q"): i += 1
        elif tok[i:i + 2] == ["-X", "utf8"]: i += 2
        else: break
    return tok[i:]

def _lenh_ruff(tok):
    for prefix in (["ruff"], ["uv", "run", "ruff"], ["uvx", "ruff"]):
        if tok[:len(prefix)] == prefix: return tok[len(prefix):]
    p = _doi_so_python(tok) or []
    if p[:2] == ["-m", "ruff"]: return p[2:]
    if p[:1] == ["-mruff"]: return p[1:]
    return None

def _chuan_ten(t):
    return re.sub(r"[-_.]+", "-", t.lower())

class _LenhRuff:
    """Một kết quả nhận dạng dùng chung; KHONG chỉ được cấp cho dạng đã nhận biết."""
    def __init__(self, kind="KHONG", probe=False, registry=0, related=False):
        self.kind, self.probe, self.registry, self.related = kind, probe, registry, related


# Đây là grammar của lệnh ngoài phạm vi cài đặt, không phải danh sách cấm installer.
# Chương trình/script được gọi là opaque theo chỉ thị chủ kho; không giải nghĩa thân.
_LENH_OPAQUE = frozenset({
    "git", "echo", "printf", "cat", "set", "test", "[", "exit", "return", "true", "false",
    "mkdir", "pwd", "ls", "wc", "sed", "awk", "rg", "chmod", "chown", "id", "cp", "mv", "rm", "sleep",
    "actionlint", "shellcheck", "bash", "sh", "pwsh", "powershell", "node",
})
_KHUNG_SHELL = frozenset({"if", "then", "elif", "else", "fi", "for", "while", "until", "do", "done",
                         "case", "esac", "function", "select", "coproc", "time", "!", "{", "}"})


def _ten_tep(t):
    return t.replace("\\", "/").rsplit("/", 1)[-1]


def _cai_truc_tiep(args):
    """Nhận dạng họ installer đã xảy ra TRƯỚC khi kiểm grammar đối số."""
    if args in (["--version"], ["-V"]):
        return _LenhRuff(related=True)
    if args[:1] != ["install"]:
        return _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    args = args[1:]
    reqs = [t for t in args if not t.startswith("-")]
    if not reqs or any(t.startswith("-") and t not in _TUY_CHON_AN_TOAN for t in args):
        return _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    parsed = [_TEN_GOI.fullmatch(t) for t in reqs]
    if any(m is None or m[3].startswith("[") for m in parsed):
        return _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    if any(m[2] and any(not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?", x)
                       for x in m[2].split(",")) for m in parsed):
        return _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    ruff = [m for m in parsed if _chuan_ten(m[1]) == "ruff"]
    if not ruff:
        # Các package khác chỉ nhận tên/extras và pin literal; URL/file/marker là ngoài miền.
        valid = all(not m[3] or re.fullmatch(r"==[A-Za-z0-9.+_-]+", m[3]) for m in parsed)
        return _LenhRuff("KHONG" if valid else "KHONG_PHAN_TICH_DUOC", related=True)
    if len(reqs) != 1:
        return _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    return _LenhRuff("GHIM" if ruff[0][3] == "==0.17.8" else "KHONG_GHIM", related=True)


def _nhan_lenh(tok):
    """Phân hoạch đóng: invocation được nhận, chương trình opaque, hoặc ngoài miền."""
    unknown = _LenhRuff("KHONG_PHAN_TICH_DUOC", related=True)
    if not tok:
        return _LenhRuff()
    if tok[0] in _KHUNG_SHELL:
        inner = _nhan_lenh(tok[1:])
        return unknown if inner.related else inner
    if tok[0] == "sudo":
        inner = _nhan_lenh(tok[1:])
        return unknown if inner.related else inner
    py = _doi_so_python(tok)
    if py is not None:
        if py[:1] in (["-c"], ["-"]) or py in (["--version"], ["-V"], ["--help"], ["-h"]):
            return _LenhRuff()
        if py[:2] == ["-m", "py_compile"]:
            return _LenhRuff()
        if py[:2] == ["-m", "pip"]:
            return _cai_truc_tiep(py[2:])
        if py[:1] == ["-mpip"]:
            return _cai_truc_tiep(py[1:])
        module = py[:2] == ["-m", "ci_dang_ky_test"] or py[:1] == ["-mci_dang_ky_test"]
        file = bool(py) and _ten_tep(py[0]) == "ci_dang_ky_test.py"
        if module or file:
            tail = py[2:] if py[:1] == ["-m"] else py[1:]
            return _LenhRuff(registry=1 if tail == ["--chay"] else -1, related=True)
        if py and not py[0].startswith("-") and _ten_tep(py[0]).endswith(".py"):
            return _LenhRuff()
    probe = _lenh_ruff(tok)
    if probe is not None:
        return _LenhRuff(probe=probe == ["--version"], related=True)
    if tok[0] in ("pip", "pip3"):
        return _cai_truc_tiep(tok[1:])
    if tok[:2] == ["uv", "pip"]:
        return _cai_truc_tiep(tok[2:])
    # Ngoài whitelist không được suy KHONG từ việc không nhìn thấy token Ruff.
    # Vì vậy global option, đường dẫn executable lạ và installer chưa biết đều đỏ,
    # kể cả khi tên package nằm trong đối số động hoặc requirements file.
    if tok[0] in _LENH_OPAQUE or _ten_tep(tok[0]).endswith((".sh", ".ps1", ".py", ".js")):
        return _LenhRuff()
    if all(re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t) for t in tok):
        return _LenhRuff()
    return unknown


def _doc_run_ruff(run):
    """Một lần tokenize/nhận dạng cho cả ba consumer: pin, probe và registry."""
    order = {"KHONG": 0, "GHIM": 1, "KHONG_GHIM": 2, "KHONG_PHAN_TICH_DUOC": 3}
    result, trace, pinned, probe, registry, any_probe = "KHONG", None, False, False, 0, False
    try:
        commands = _dong_logic(run)
    except ValueError as exc:
        return "KHONG_PHAN_TICH_DUOC", str(exc), False, -1, False
    for tok, bad in commands:
        item = _nhan_lenh(tok)
        kind = "KHONG_PHAN_TICH_DUOC" if bad and item.related else item.kind
        if order[kind] > order[result]:
            result, trace = kind, " ".join(tok)
        if kind == "GHIM":
            pinned = True
        if not bad and item.probe and pinned:
            probe = True
        any_probe |= not bad and item.probe
        flag = -1 if bad and item.registry else item.registry
        if flag == -1 or registry == -1:
            registry = -1
        elif flag == 1:
            registry = 1
    return result, trace, probe, registry, any_probe


def _phan_loai_cai_ruff(run):
    return _doc_run_ruff(run)[:2]


# wp1113 (CI-LAN-LUU-TRU r1): `if:` DUY NHAT duoc coi la khong dieu kien — bo buoc o duong nhanh ho so. Tren duong day du
# moi buoc ay deu chay; tren duong nhanh ca buoc cai Ruff/G5 lan buoc registry cung bi bo, nen thu tu "cai truoc dung" giu.
IF_DUONG_NHANH = "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"
MAU_DONG_DUONG_NHANH = re.compile(r'echo "(?:DUONG_NHANH: bo qua .+ vi diff chi gom ops/\{land,leases,reviews,specs\}/\*\*'
                                  r'|GOM: KHONG DO — duong_nhanh, 0 manh \(khong manh nao chay\))"')


def _bo_che_do_job(job):
    """Ban sao `job` khong con lop duong nhanh: bo buoc `DUONG_NHANH - …` (chi gom dong echo dung mau, khong thi GIU de
    chot khac do) va bo `if:` == IF_DUONG_NHANH. Dung de so voi workflow khong co `chuan-bi` (ci-dot-bien-du)."""
    job = json.loads(json.dumps(job or {}))
    giu = []
    for b in job.get("steps") or []:
        if (str(b.get("name", "")).startswith("DUONG_NHANH - ") and isinstance(b.get("run"), str)
                and all(MAU_DONG_DUONG_NHANH.fullmatch(d.strip()) for d in b["run"].splitlines() if d.strip())):
            continue
        if b.get("if") == IF_DUONG_NHANH:
            b.pop("if")
        giu.append(b)
    if "steps" in job:
        job["steps"] = giu
    return job


def _buoc_co_dieu_kien(step):
    return step.get("if") not in (None, IF_DUONG_NHANH)


def _shell_trong_mien(data, job, step):
    """Giải ưu tiên step → job → workflow; khai shell thì phải là chuỗi trong miền."""
    try:
        scopes = (step, job.get("defaults", {}).get("run", {}), data.get("defaults", {}).get("run", {}))
    except AttributeError:
        return False
    if any(not isinstance(scope, dict) for scope in scopes): return False
    for scope in scopes:
        if "shell" in scope:
            if scope["shell"] in ("pwsh", "powershell"):
                body = step.get("run", "")
                lines = body.split("\n") if body else []
                if body.endswith("\n"): lines.pop()
                return bool(lines) and all(re.fullmatch(
                    r"[ \t]*[A-Za-z_][A-Za-z0-9_./-]*(?:[ \t]+[A-Za-z0-9_./:=+-]+)*[ \t]*", line)
                    and line.split()[0].lower() not in _KHUNG_SHELL | {"return", "exit"} for line in lines)
            return scope["shell"] in ("bash", "sh")
    return True


def _doc_buoc_ruff(data, job, step):
    # Ngôn ngữ phải được nhận TRƯỚC khi đọc thân: không dùng kết quả misparse để miễn kiểm.
    if "run" in step and not _shell_trong_mien(data, job, step):
        return "KHONG_PHAN_TICH_DUOC", "shell ngoài miền", False, -1, False
    return _doc_run_ruff(step.get("run", ""))


def loi_ruff_ci(source=None):
    """M7/A7: chỉ lệnh trực tiếp trong YAML, không suy hành vi bên trong script được gọi.
    Miền: các mẫu argv tĩnh dưới đây và lệnh opaque trong grammar đóng của _dong_logic;
    mọi run ngoài grammar đều bị từ chối trước khi phân loại cài đặt, không mô phỏng runtime.
    Opaque: _LENH_OPAQUE, script/Python -c/stdin, assignment; không đọc thân script/env.
    List nhận newline/;/&&/||/|/& đủ hai vế, redirect </>/>> có đích, if/then/elif/else/fi
    và { list; } cân bằng với condition/body khác rỗng; compound chỉ dành cho opaque.
    Parameter nhận $TEN (ASCII), $0..$9/$@/$*/$#/$?/$-/$! /$$, ${TEN} hoặc ${TEN:-literal}
    với literal gồm chữ/số/_/space/./slash/+/-; kể cả trong nháy kép. $[ bị từ chối cả trong
    nháy kép; $' và $" ngoài nháy bị từ chối (không hỗ trợ ANSI-C/locale/arithmetic).
    Ngoài các tiền tố expansion được kiểm, $ là literal; quote/escape giữ dữ liệu nguyên dạng.
    Quoting và nối dòng theo POSIX hạn chế nêu trên.
    $(...) chỉ nhận lệnh opaque được phân tích đệ quy; backtick và heredoc động bị từ chối.
    Ngoặc trần, C0 ngoài nháy (trừ tab/newline) bị từ chối; dữ liệu nháy/heredoc giữ nguyên.
    Comment chỉ mở tại đầu từ chưa quote/escape, kể cả trong $(...).
    Shell không khai hoặc bash/sh dùng grammar trên. pwsh/powershell chỉ nhận ít nhất một
    invocation/dòng LF bằng từ ASCII theo _shell_trong_mien, không quote/expansion/toán tử/khối;
    không hỗ trợ cú pháp PowerShell tổng quát. Shell khác/null/template ngoài miền.
    Mọi bước run đều qua chốt shell trước khi phân tích thân, kể cả thân opaque/rỗng.
    Cài: pip/pip3, uv pip, python [cờ] -m pip + install + cờ cho phép + một Ruff requirement.
    Extras phải quote; global option trước install bị từ chối, không biến thành KHONG.
    Probe: ruff / python [cờ] -m ruff / uv run ruff / uvx ruff, hậu tố đúng --version.
    Registry: python [cờ] <đường dẫn ci_dang_ky_test.py> hoặc -m ci_dang_ky_test, đúng --chay.
    """
    source = CI_WORKFLOW.read_text(encoding="utf-8") if source is None else source
    try: data = yaml.safe_load(source) or {}
    except yaml.YAMLError as e: return [f"CI YAML lỗi khi kiểm Ruff: {e}"], 1
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), dict): return ["CI YAML thiếu jobs"], 3
    if any(not isinstance(j, dict) or not isinstance(j.get("steps"), list) for j in data["jobs"].values()):
        return ["CI YAML jobs/steps ngoài miền"], 3
    jobs = data["jobs"]
    if any(not isinstance(s, dict) or ("run" in s and not isinstance(s["run"], str))
           for j in jobs.values() for s in j["steps"]):
        return ["CI YAML step/run ngoài miền"], 3
    steps = {jn: [s for s in j.get("steps", []) if isinstance(s, dict)] for jn, j in jobs.items()}
    parsed = {jn: [_doc_buoc_ruff(data, jobs[jn], s) for s in bs] for jn, bs in steps.items()}
    kinds = {jn: [p[0] for p in ps] for jn, ps in parsed.items()}
    def _job_if_duoc_phep(jn):
        j = jobs[jn]
        return (jn == "gate-registry" and j.get("if") == "${{ !cancelled() }}"
                and j.get("needs") == ["chuan-bi", "gate-nhanh-gop"])
    for jn, ks in kinds.items():
        for i, kind in enumerate(ks):
            if kind != "KHONG" and (_buoc_co_dieu_kien(steps[jn][i])
                                     or (jobs[jn].get("if") is not None and not _job_if_duoc_phep(jn))):
                ks[i] = "KHONG_PHAN_TICH_DUOC"
    installs = [jn for jn, ks in kinds.items() if any(k != "KHONG" for k in ks)]
    bad_pin = [jn for jn in installs if "GHIM" not in kinds[jn] or any(k not in ("KHONG", "GHIM") for k in kinds[jn])]
    bad_probe = []
    for jn in installs:
        pinned, probed = False, False
        for i, kind in enumerate(kinds[jn]):
            if not _buoc_co_dieu_kien(steps[jn][i]):
                probed |= parsed[jn][i][2] or (pinned and parsed[jn][i][4])
                pinned |= kind == "GHIM"
        if not probed: bad_probe.append(jn)
    registry = {jn: [p[3] for p in ps] for jn, ps in parsed.items()}
    callers = [jn for jn, flags in registry.items() if 1 in flags]
    before = False
    if len(callers) == 1 and not any(-1 in flags for flags in registry.values()):
        jn = callers[0]; gi = registry[jn].index(1)
        ri = next((i for i, k in enumerate(kinds[jn]) if k == "GHIM"), -1)
        before = (0 <= ri < gi and not _buoc_co_dieu_kien(steps[jn][gi])
                  and (jobs[jn].get("if") is None or _job_if_duoc_phep(jn)))
    outside = [f"{jn}/bước {i + 1}" for jn, ks in kinds.items() for i, k in enumerate(ks) if k == "KHONG_PHAN_TICH_DUOC"]
    reason = f"; ngoài miền cú pháp: {outside}" if outside else ""
    checks = [
        (installs and not bad_pin, f"CI không chứng minh ghim Ruff 0.17.8 (job: {bad_pin or 'không job nào cài Ruff'}{reason})"),
        (installs and not bad_probe, f"CI không in probe Ruff --version (job: {bad_probe or 'không job nào cài Ruff'})"),
        (before, "CI không provision Ruff trước test registry trong cùng job "
                 f"(job chạy test registry: {callers or 'KHÔNG CÓ'})"),
    ]
    return [message for ok, message in checks if not ok], len(checks)

def loi_ci_dispatch_windows(source=None):
    """#878: hợp đồng `workflow_dispatch.inputs.runner_set` của `ci.yml` — cùng từ vựng với launcher, nhưng MẶC ĐỊNH
    giữ hai nền (đổi mặc định là quyết định riêng của chủ kho, Q3 spec wp878). Biểu thức `os` của `chuan-bi` phải đọc
    input ấy và trả đúng ba mảng theo thứ tự: chỉ Windows · hai nền · chỉ Ubuntu."""
    source = CI_WORKFLOW.read_text(encoding="utf-8") if source is None else source
    try:
        data = yaml.safe_load(source) or {}
    except yaml.YAMLError as e:
        return [f"ci.yml YAML lỗi: {e}"], 1
    triggers = data.get("on", data.get(True))
    dispatch = triggers.get("workflow_dispatch") if isinstance(triggers, dict) else None
    runner = ((dispatch or {}).get("inputs") or {}).get("runner_set") if isinstance(dispatch, dict) else None
    expected = {"required": False, "default": "windows-and-ubuntu", "type": "choice",
                "options": ["windows-and-ubuntu", "windows-only"]}
    expr = ((((data.get("jobs") or {}).get("chuan-bi") or {}).get("outputs")) or {}).get("os")
    compact = re.sub(r"\s+", " ", expr) if isinstance(expr, str) else ""
    try:
        arrays = [json.loads(x) for x in re.findall(r"'(\[[^']*\])'", compact)]
    except json.JSONDecodeError:
        arrays = None
    checks = [
        (isinstance(runner, dict) and all(runner.get(k) == v for k, v in expected.items()),
         "ci.yml sai hợp đồng workflow_dispatch.runner_set"),
        ("github.event_name == 'workflow_dispatch' && inputs.runner_set == 'windows-only'" in compact,
         "ci.yml: os của chuan-bi không đọc inputs.runner_set == 'windows-only' trong nhánh dispatch"),
        # wp1113: nhanh DAU ep chi Ubuntu khi duong nhanh ho so, roi ba mang cu.
        (arrays == [["ubuntu-latest"], ["windows-latest"], ["ubuntu-latest", "windows-latest"], ["ubuntu-latest"]],
         f"ci.yml: os của chuan-bi sai ba mảng chỉ-Windows · hai nền · chỉ-Ubuntu (thấy {arrays})"),
    ]
    return [message for ok, message in checks if not ok], len(checks)


def giet_windows_311_launcher_workflow(source):
    anchor = "'3.13'"
    if source.count(anchor) != 1:
        return False
    mutant = source.replace(anchor, "'3.11'", 1)
    return bool(loi_launcher_windows(mutant)[0])

def kiem(root=ROOT, registry=DANG_KY, workflows=None, cach_ly=CACH_LY):
    song, _, la = tim(root)
    loi = []
    loi += ["test sống chưa đăng ký: " + x for x in sorted(song - registry)]
    loi += ["mục đăng ký không có tệp: " + x for x in sorted(registry - song)]
    loi += ["test ở vị trí chưa biết: " + x for x in sorted(la)]
    loi += ["cách ly không nằm trong sổ: " + x for x in sorted(set(cach_ly) - registry)]
    for x, no in cach_ly.items():
        if not all(no.get(k) for k in ("slug", "ly_do", "moi_truong", "log")):
            loi.append("cách ly thiếu slug, lý do, môi trường hoặc log: " + x)
        elif no["moi_truong"] not in MOI_TRUONG_DA_BIET:
            loi.append("cách ly có môi trường không hợp lệ: " + x)
    if workflows is None:
        runs = []
        for p in (root / ".github/workflows").glob("*.yml"):
            data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            for job in (data.get("jobs") or {}).values():
                if not isinstance(job, dict) or bi_tat(job.get("if")): continue
                for step in (job.get("steps") or []):
                    if isinstance(step, dict) and not bi_tat(step.get("if")) and isinstance(step.get("run"), str):
                        runs.extend(line for line in step["run"].splitlines()
                                    if not line.lstrip().startswith("#"))
        workflows = "\n".join(runs)
    for x in sorted(DA_NOI):
        if x == ".claude/dev/ci_dang_ky_test.py":
            co = "python .claude/dev/ci_dang_ky_test.py --chay" in workflows
        elif x == "ops/lease_publish_test.py":
            co = "ops/chay_lease_publish_test.sh" in workflows
        elif x == ".claude/dev/packet_loop_test.py":   # wp1343: CI goi qua bo boc chia manh (nap va chay `main()` cua chinh tep nay)
            co = "python .claude/dev/packet_loop_test_manh.py" in workflows
        else:
            co = x in workflows
        if not co:
            loi.append("CI không gọi mục đăng ký: " + x)
    if "python .claude/dev/ci_dang_ky_test.py --chay" not in workflows:
        loi.append("CI không gọi nhóm đăng ký mới")
    return loi, len(song), len(registry)


def bang_chung_xanh(text, mau):
    m = re.search(mau, text, re.M)
    if not m:
        return False
    return not m.groups() or len(m.groups()) != 2 or (int(m.group(1)) > 0 and m.group(1) == m.group(2))


def moi_truong_hien_tai(env=os.environ):
    """Chỉ nhận diện khi cả hai dấu hiệu runner chuẩn cùng khớp."""
    if env.get("GITHUB_ACTIONS") == "true" and env.get("RUNNER_OS") in ("Linux", "Windows"):
        return f"github-actions/{env['RUNNER_OS'].lower()}"
    return None


def nen_la_windows(ten_nen=None):
    """Nen CHAY THAT cua tien trinh nay — KHONG phai nen CI khai trong bien moi truong.

    Phai hoi `os.name`, dung hoi `moi_truong_hien_tai()`: bo test con chay CUNG mot OS
    voi so dang ky nay, va no quyet dinh in dong Windows theo `os.name`. Neu hoi bien CI
    thi mot luot chay TAY tren may Windows (khong co GITHUB_ACTIONS) se bi coi la
    khong-Windows, va dong hop le cua no bi cham DO — do la lam tron XUONG, cung ho voi
    loi lam tron LEN ma `dem_la_do` sinh ra de chan.
    """
    return (os.name if ten_nen is None else ten_nen) == "nt"


def mau_theo_nen(path, mau, la_windows):
    """Tap mau duoc chap nhan cho `path` tren nen dang chay.

    Windows dung tap THAY THE trong `MOI_WINDOWS` — KHONG kem `mau` goc. Co chu dich:
    tap ay da chua dang Linux (sieu chat hon), nen A3 "dong Linux tren nen Windows van
    DAT" van giu, DONG THOI `0/0 bi giet` bi tu choi tren Windows. Neu kem ca `mau` goc
    thi mau long se nhan `0/0` va dot bien bat buoc thu hai cua A2 SONG.

    Nen khac: chi `mau` goc, khong doi mot chut nao so voi base (M4).
    """
    mau_nen = MOI_WINDOWS.get(path)
    return list(mau_nen) if (la_windows and mau_nen) else [mau]


def cach_ly_chap_nhan(ok, da_neo, hien_tai):
    """OS đã biết khác neo dùng kết quả thật; nền lạ vẫn không được làm tròn lên."""
    if hien_tai is None:
        return None
    if hien_tai == da_neo:
        return not ok
    return ok if hien_tai in MOI_TRUONG_DA_BIET else None


def trong_ci(env=os.environ):
    """Có đang chạy TRONG CI không — ĐỘC LẬP với `moi_truong_hien_tai`.

    Hai câu hỏi khác nhau và phải hỏi riêng: `moi_truong_hien_tai` hỏi *"nền nào"*
    và đòi CẢ `RUNNER_OS == Linux`, nên trên `windows-latest` nó trả None. Nếu dùng
    nó để suy ra "có ở CI không" thì Windows bị coi là ngoài CI và cổng lại làm tròn
    lên đúng như cũ.
    """
    return env.get("GITHUB_ACTIONS") == "true"


def dem_la_do(chap_nhan, o_trong_ci):
    """Phán quyết CÓ TÍNH LÀ ĐỎ KHÔNG — bất biến nằm ở TẦNG TIÊU THỤ.

    `cach_ly_chap_nhan` đã trung thực trả None cho trạng thái thứ ba, và đột biến
    `r4-khong-do-duoc-thanh-dat` canh đúng điều đó. Nhưng chỗ LÀM TRÒN LÊN nằm ở nơi
    TIÊU THỤ giá trị ấy, nên bất biến phải được cưỡng chế ở đây, nếu không ta chỉ có
    thêm một bảo chứng giả thứ hai (#401).

    None trong CI ⇒ ĐỎ (fail-closed). None ngoài CI ⇒ không đỏ: chạy cục bộ cũng giải
    ra None, làm đỏ ở đó thì mọi lượt `--chay` trên máy lập trình viên đỏ vĩnh viễn.
    """
    if chap_nhan is None:
        return bool(o_trong_ci)
    return not chap_nhan


# CI-SONG-SONG-REGISTRY-G5-MOT-LAN r1 (#637): M1–M3, M6, M7. Hằng số trong W1 theo spec M3.
# #643 (chủ kho chọn "b", PR #644): 3600 → 4500. Đo run 36208617323, N=2 chế độ đủ: `nhanh_don_duoc_test` 3306,45 s = 92 %
# trần cũ. KHÔNG bảo đảm cả job dưới `timeout-minutes` (#705: 105 · #910 pha B, a7da463: 150): bộ ấy còn chờ worker trống (run trên: bắt đầu sau 337 s),
# Windows ép N=1 ⇒ dài hơn; trần job là trần NGOÀI. Ca `p643-tran-bo-nho-hon-timeout-job` chỉ khoá trần bộ < trần job.
# #705 (CI-REGISTRY-NANG-TRAN-BO-DAY-DU, chủ kho Q4): 4500 → 5400, job 90 → 105 phút. `nhanh_don_duoc_test` chế độ đủ:
# 3645 s xanh (run 36642392330) rồi > 4500 s ĐỎ ba lần (36696528580 ×2, 36839918701) — runner chậm 22–42 % (hai bộ vô can
# cùng lượt: `pretooluse_guard_test` 914 → 1213–1300 s, `subagent_ghi_detect_test` 316 → 386–400 s), KHÔNG phải bộ chậm đi
# (delta tại chỗ 7b308bc 4604 s / 423b4ba 4586 s). 3645 × 1,42 ≈ 5180 ⇒ 5400 chỉ dư ~4 % — MỎNG; giải pháp bền là chia mảnh.
GIAY_TOI_DA_MOT_BO, GIAY_CHO_CAY_DUNG, BIEN_WORKERS, BIEN_MOC = 5400, 10, "CI_DANG_KY_WORKERS", "CI_DANG_KY_MOC"


def _gio_utc(): return datetime.datetime.now(datetime.timezone.utc)
def _iso(dt): return dt.astimezone(datetime.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


# CI-REGISTRY-DOT-BIEN-THEO-DIFF r1 (#643): M1 kế hoạch theo diff (fail-closed), M2 bằng chứng chế độ, M4 chốt env.
# LỆCH protocol :839-840 CÓ DUYỆT (spec §2): chỉ VÒNG ĐỘT BIẾN của bộ trong `NHE` bị bỏ; T1..T8 và mọi bộ khác chạy mọi
# lượt. Cờ nhẹ là cờ SẴN CÓ của bộ (`ops/nhanh_don_duoc_test.py:5184`), không sửa bộ nào.
# #647 (CI-REGISTRY-PRETOOLUSE-CHE-DO-NHE r1): mở rộng lệch ấy sang `pretooluse_guard_test` — cờ mới của bộ, cùng luật vùng.
# #651 (CI-REGISTRY-THU-HEP-VUNG r1): bộ thứ ba `subagent_ghi_detect_test`, cùng luật vùng + `.claude/settings.json`.
_PTG, _SGD = ".claude/hooks/pretooluse_guard_test.py", ".claude/hooks/subagent_ghi_detect_test.py"
NHE = {"ops/nhanh_don_duoc_test.py": {"NHANH_DON_DUOC_KHONG_DOT_BIEN": "1"},
       _PTG: {"PRETOOLUSE_GUARD_KHONG_DOT_BIEN": "1"}, _SGD: {"SUBAGENT_GHI_DETECT_KHONG_DOT_BIEN": "1"},
       "ops/ci_provenance_test.py": {"CI_PROVENANCE_KHONG_DOT_BIEN": "1"}}   # wp1463 (PR2): bộ thứ tư, cùng luật vùng
_DONG_DU_HOOK = r"^TONG: CA \d+/\d+ dat · DOT BIEN (\d+)/(\d+) bi giet$"
MAU_DAY_DU = {"ops/nhanh_don_duoc_test.py": r"^MUTANT: giet = (\d+) · khong giet = 0 · khong do duoc = 0 / tong (\d+)$",
              _PTG: _DONG_DU_HOOK, _SGD: _DONG_DU_HOOK, "ops/ci_provenance_test.py": MOI["ops/ci_provenance_test.py"]}
# Mẫu RIÊNG của chế độ nhẹ, chỉ được cộng thêm khi kế hoạch là nhẹ. Bộ vắng mặt ⇒ mẫu `MOI` tự nó đã chấp nhận dòng nhẹ.
# #651 M1 (P2 #649 r4111733460): bộ CÓ mặt ở đây mà in dòng khớp `MAU_DAY_DU` lúc nhẹ ⇒ ĐỎ — cờ rò hoặc nhánh hồi quy.
_DONG_NHE_HOOK = r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN [1-9]\d* muc CHE DO NHE — do khi diff cham vung.*TONG: DAT"
MAU_NHE = {_PTG: _DONG_NHE_HOOK, _SGD: _DONG_NHE_HOOK,
           "ops/ci_provenance_test.py": r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/(\1) dat\nDOT BIEN: [1-9]\d* muc CHE DO NHE — do khi diff cham vung\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z"}
# #651 M2: `ci_dang_ky_test.py` ra khỏi vùng (bộ chọn tự canh bằng `phan_chung`, chạy khi diff chạm sổ: `can_phan_chung`); `.github/**` → riêng `ci.yml`.
# Phần chốt nới ra được bù bằng lượt ĐỦ hằng tuần `ci-dot-bien-du.yml` (chốt `loi_workflow_dot_bien_du`).
VUNG_CHUNG = (".github/workflows/ci.yml", "requirements.txt")
# Tệp/tiền tố NGOÀI cặp bộ/đích. `_PTG`: mutant chạy lại `t15`/`t33` ⇒ `--kiem-bang` ⇒ `tl.py tool-inventory` + `--help`;
# audit hook `open` (d4a84ef): 32 tệp, TẤT CẢ dưới `scripts/` ⇒ tiền tố cả lớp. Đó là kiểm kê `--kiem-bang`, KHÔNG phải
# toàn vòng: `t11` chạy `ruff check .` (~264 tệp, Codex lượt 4) — NGOÀI VÙNG CÓ CHỦ ĐÍCH; ca nền chạy khi bộ được chọn (`PHU_THUOC`), lượt tuần bù.
VUNG_THEM = {_SGD: (".claude/settings.json",),
             # wp1463: tệp NGOÀI cặp bộ/đích mà bộ và `phan_chung()` (ca K8) mở — đo bằng audit hook `open`, spec mục 3.
             "ops/ci_provenance_test.py": (
                 ".claude/dev/ci_dang_ky_test.py", ".github/workflows/ops-do-workflow-definition.yml", "ops/bash_nen.py",
                 ".github/workflows/ci-dot-bien-du.yml", ".github/workflows/launcher-windows.yml",
                 "ops/specs/wp1460-r1/hop_dong/bien_nhan_audit.v1.schema.json", "ops/specs/wp1460-r1/hop_dong/fixture.json")}
TIEN_TO_THEM = {_PTG: ("scripts/",)}
# Review connector PR #645 (P2): fallback :833-836 phải giữ cho workflow/security/runner (`.github/**`) và cấu hình
# TOÀN CỤC ở gốc kho (`pyproject.toml`, `sitecustomize.py`, manifest…) — không chỉ 5 đường của `VUNG_CHUNG`.
# Codex CLI lượt 1 trên feeee4ed: script thiết lập runner của `gate-registry` nằm NGOÀI `.github/` (`cai_actionlint.sh`
# ghi GITHUB_PATH ⇒ đổi cách tìm git/tar); `cai_cong_cu.sh` đọc `ops/cong_cu.yaml`. Chốt `loi_vung_thiet_lap` dẫn
# xuất từ ci.yml để một bước cài MỚI mà quên vùng thì ĐỎ. Tài liệu gốc: danh sách CHO PHÉP, tệp gốc lạ vẫn ⇒ ĐỦ.
TIEN_TO_CHUNG = ("ops/cai_", "ops/cong_cu")
LENH_REGISTRY = frozenset({"git config --global core.autocrlf false", "git config --global core.eol lf",
                           "git config --global core.abbrev 7", "actions/checkout@v4", "actions/setup-python@v5",
                           "python -m pip install --quiet PyYAML==6.0.5 jsonschema==4.26.0", "bash ops/cai_actionlint.sh",
                           "bash ops/cai_cong_cu.sh shellcheck", "bash ops/cai_cong_cu.sh rg",
                           "python ops/cong_cu.py kiem-tra --json", "python -m pip install --quiet ruff==0.17.8",
                           "ruff --version", "python .claude/dev/ci_dang_ky_test.py --chay"})
# wp1113: gan `if:` duong nhanh + buoc liet ke buoc bo (rà vung: chi echo dung mau, xem _bo_che_do_job).
BAM_GATE_REGISTRY = "78ba5698e1b00d15a657bf050c0e14b67e431636bb3c7b241987bdca59bfe928"
# WP748 r16: hai job nay la `targeted_mutant_gate` (NHANH_DON_DUOC_DICH, gom `--gop-dich`, tran 30 phut).
# #910 pha B (PR #917, a7da463): tran job manh 30 -> 150; job gom van 10.
# wp1113: hai job mang `if:` duong nhanh o buoc + buoc liet ke / gom KHONG DO.
BAM_GATE_NHANH = "00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912"
GOC_TAI_LIEU = frozenset({"AGENTS.md", "CHANGELOG.md", "CLAUDE.md", "CONTEXT.md", "INSTALL.md", "README.md", "SKILL.md"})


def _cham_vung(x, vung):
    return x in vung or x.startswith(TIEN_TO_CHUNG) or ("/" not in x and x not in GOC_TAI_LIEU)
DAY_DU, CHE_DO_NHE, BIEN_SU_KIEN, BIEN_GOC, BIEN_DAU = "day_du", "nhe", "CI_DANG_KY_SU_KIEN", "CI_DANG_KY_GOC", "CI_DANG_KY_DAU"
ENV_REGISTRY = {BIEN_WORKERS: "2", BIEN_SU_KIEN: "${{ github.event_name }}",
                BIEN_GOC: "${{ github.event.pull_request.base.sha || github.event.before }}",
                BIEN_DAU: "${{ github.event.pull_request.head.sha || github.sha }}",
                "CI_DANG_KY_DOT_BIEN_MANH": "ops/nhanh_don_duoc_test.py",
                "CI_DANG_KY_GOP_KQ": "${{ needs.gate-nhanh-gop.result }}"}


def doc_ket_qua_gop(env=os.environ):
    """Vắng ngoài ci.yml (lượt tuần/local); khi CI ghim biến thì chỉ success là đạt."""
    raw = env.get("CI_DANG_KY_GOP_KQ")
    return None if raw is None else raw == "success"


def doc_diff(env=os.environ, chay=subprocess.run, kho=ROOT):
    """M1: tập đường dẫn đổi, hoặc None = KHÔNG ĐO ĐƯỢC (⇒ đủ). Ba trạng thái: tập · rỗng · None. `--no-renames` để
    đổi tên KHỎI vùng cũng tính là chạm vùng; SHA phải 40 hex thường, khác toàn-0 (push tạo nhánh) ⇒ không nhét cờ.
    Push: GOC phải là TỔ TIÊN của DAU — force-push lùi/phân kỳ thì ba chấm bỏ sót phía GOC (review Codex P1) ⇒ đủ."""
    su_kien, goc, dau = (env.get(k) or "" for k in (BIEN_SU_KIEN, BIEN_GOC, BIEN_DAU))
    if su_kien not in ("push", "pull_request") or not all(re.fullmatch(r"[0-9a-f]{40}", x) and x.strip("0") for x in (goc, dau)):
        return None
    try:
        if su_kien == "push" and chay(["git", "merge-base", "--is-ancestor", goc, dau], cwd=kho, capture_output=True).returncode:
            return None
        r = chay(["git", "diff", "--name-only", "--no-renames", "-z", f"{goc}...{dau}"], cwd=kho, capture_output=True)
    except Exception:
        return None
    return None if r.returncode else {x for x in r.stdout.decode("utf-8", "surrogateescape").split("\0") if x}


# #661 M4: CHỈ lượt tuần đặt biến này (ci.yml CẤM qua `loi_env_registry`); đột biến ĐỦ do job mảnh + gom (M5).
BIEN_MANH, BO_MANH, JOB_MANH, JOB_GOP, SO_MANH = ("CI_DANG_KY_DOT_BIEN_MANH", "ops/nhanh_don_duoc_test.py",
                                                  "dot-bien-manh", "dot-bien-gop", 8)   # WP748 r16: full audit 8 manh


def doc_bien_manh(env=os.environ):
    """M4: vắng/rỗng ⇒ None; ĐÚNG `BO_MANH` ⇒ nó; khác ⇒ ValueError (registry ĐỎ trước khi chạy bộ nào)."""
    raw = env.get(BIEN_MANH) or None
    if raw not in (None, BO_MANH):
        raise ValueError(f"{BIEN_MANH}={raw!r} ngoài miền {{vắng, {BO_MANH!r}}}")
    return raw


def ke_hoach(doi, nhe=NHE, manh=None):
    """M1: bộ → (chế độ, lý do). Chỉ bộ có trong `nhe` mới có thể nhẹ, và chỉ khi diff đo được mà không chạm vùng.
    #661 M4: `manh` (từ `doc_bien_manh`) ⇒ bộ ấy nhẹ bất kể diff; hai bộ kia không đổi."""
    kh = {}
    for p in nhe:
        vung = {p, p[:-len("_test.py")] + ".py", *VUNG_CHUNG, *VUNG_THEM.get(p, ())}
        cham = None if doi is None else sorted(x for x in doi if _cham_vung(x, vung) or x.startswith(TIEN_TO_THEM.get(p, ())))
        kh[p] = ((DAY_DU, "không đo được diff hoặc sự kiện không phải push/pull_request") if cham is None
                 else (DAY_DU, "diff chạm " + ", ".join(cham)) if cham else (CHE_DO_NHE, "diff không chạm vùng đột biến"))
    if manh:
        kh[manh] = (CHE_DO_NHE, "vòng đột biến do job mảnh + gom (ci-dot-bien-du.yml)")
    return kh


# CHON-BO: PR/push chỉ chạy bộ mà diff chạm phụ thuộc; chủ kho 31-12-2026: "động vào cái gì thì ta sửa cái đấy". Lượt ĐỦ hằng tuần bù.
# Giá trị = tệp hay tiền tố (kết thúc "/") mà bộ mở trên cây; chính bộ và tệp đích cùng tên tự cộng. Vùng đột biến của bộ `NHE` phải nằm trong mục của nó.
# Hai khoá `danh_gia_gate` và `canh_do_lien_tiep` không được mở đầu dòng: hai bộ ấy neo vào đúng một dòng `    "<bộ>":` ở `MOI`.
_CDK, _WF = ".claude/dev/ci_dang_ky_test.py", ".github/workflows/"
_PL = (".claude/dev/packet_loop.py", ".claude/dev/launcher.py")   # packet_loop import launcher
_HD = "ops/specs/wp1460-r1/hop_dong/"
PHU_THUOC = {
    "ops/wp1633_wire_control_test.py": (),
    ".claude/dev/doc_receipt_thu_hoi_test.py": (".claude/dev/doc_receipt_thu_hoi_git.py", _CDK, _WF + "ops-thu-hoi-admission.yml", "ops/lease_publish.py"),
    ".claude/dev/agy_route_test.py": ("ops/cloud_agent_creds.py",),
    ".claude/dev/launcher_agy_test.py": (".claude/dev/launcher.py", ".claude/dev/agy_route.py", "ops/cloud_agent_creds.py", "scripts/tl_core/agent_creds_id.py"),
    ".claude/dev/launcher_agy_api_test.py": (".claude/dev/launcher.py", ".claude/dev/agy_route.py", "ops/cloud_agent_creds.py"),
    ".claude/dev/launcher_agy_run_test.py": (".claude/dev/launcher.py",),
    ".claude/dev/chon_reviewer_test.py": (),
    ".claude/dev/gh_readback_test.py": (),
    ".claude/dev/mcp_gh_test.py": (),
    ".claude/dev/mcp_github_doc_test.py": (".claude/dev/launcher.py",),
    "scripts/tl_core/llm_route_test.py": ("scripts/docx_markup.py", "scripts/tl_core/__init__.py", "scripts/tl_core/ingest_engine.py"),
    ".claude/dev/probe_mang_test.py": (),
    ".claude/hooks/pretooluse_guard_test.py": ("scripts/",),
    ".claude/hooks/subagent_ghi_detect_test.py": (".claude/settings.json",),
    "ops/nhanh_don_duoc_test.py": (),
    "ops/kiem_ho_so_land_test.py": ("ops/land/",),
    "ops/kiem_nhan_hint_test.py": (),
    "ops/codex_cloud_setup_test.py": ("ops/codex_cloud_setup.sh", "ops/bash_nen.py"),
    "ops/land_evidence_nguon_test.py": ("ops/gate_output_doi_chieu.py", "ops/gate_output_doi_chieu_test.py", "ops/land/", _CDK),
    "ops/don_rac_test.py": ("ops/lease_publish.py", "ops/don_rac_lich_windows.ps1", "ops/bash_nen.py", *_PL, _CDK, _WF + "ops-don-rac-lich.yml"),
    "ops/ci_provenance_test.py": (_CDK, "ops/bash_nen.py", _WF + "ops-do-workflow-definition.yml", _WF + "ci-dot-bien-du.yml", _WF + "launcher-windows.yml", _WF + "ops-danh-gia-gate.yml", "ops/specs/wp1473-r2.md", _HD), "ops/danh_gia_gate_test.py": (_CDK, _WF, "ops/ci_provenance.py", "ops/gate_output_doi_chieu.py", "ops/land/pr1378-wp1319-provenance/", "ops/specs/wp1473-r2.md"),
    "ops/cloud_agent_creds_test.py": (".claude/hooks/session-start.sh", ".claude/settings.json", "ops/bash_nen.py", "references/Code.2.21.2p.gs", "references/Code.2.21.2q.gs",
                                      "scripts/_fallback/gas.py", "scripts/gas.py", "scripts/gws_cred_store.py", "scripts/tl.py", "scripts/tl_gws.py", "ops/specs/cloud-setup-p2b-wire-r2.md"),
    "ops/gate_output_doi_chieu_test.py": ("ops/ci_provenance.py", "ops/danh_gia_gate.py", "ops/danh_gia_gate_test.py", "ops/land_evidence_nguon_test.py", "ops/land_evidence_nguon.py",
                                          ".claude/dev/packet_loop.py", "ops/kiem_ho_so_land.py", _CDK, "ops/land/", "ops/specs/wp1473-r2.md"),
    "ops/canh_tuoi_audit_test.py": (_WF + "canh-tuoi-audit.yml", _HD), "ops/canh_do_lien_tiep_test.py": (_CDK, _WF),
    "ops/chon_dot_bien_test.py": (),
    "ops/deepseek_ban_va_test.py": ("ops/lease_publish.py", "scripts/pkg_secret_scan.py", ".claude/dev/packet_loop.py"),
    "ops/kiem_dong_wp_gate_test.py": (*_PL, _CDK),
    "ops/kiem_dong_wp_mo_lai_test.py": ("ops/kiem_dong_wp_gate.py", "ops/kiem_dong_wp_gate_test.py", *_PL, _CDK, _WF + "ops-kiem-dong-wp.yml"),
    "ops/gas_registry_test.py": ("ops/gas_harness.js", "ops/gas_harness_cases.json", "references/Code.2.21.2q.gs"),
}
# Bộ biết chọn đột biến theo phần sửa (`ops/chon_dot_bien.py`): PR/push đặt SHA gốc, bộ chạy trọn ca nền và chỉ đột biến bị chạm. Sửa mô-đun chọn
# hay vùng chung, hoặc không đo được diff (lượt tuần) ⇒ đủ. Lượt chọn in dòng RIÊNG, chỉ được nhận ở chế độ chọn; bộ tự lùi về đủ thì in dòng đủ.
CHE_DO_CHON, BIEN_CHON, TEP_CHON = "chon", "TL_CHON_DOT_BIEN", "ops/chon_dot_bien.py"
_DONG_CHON = (r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/\1 dat\nDOT BIEN CHON: (?!0/0 bi giet dung ly do, bo qua 0 )"
              r"(\d+)/\2 bi giet dung ly do, bo qua (\d+) khong bi cham\nTU KIEM PHAN HANG: DAT \(\d+ dot bien\)\nTONG: DAT\n?\Z")
MAU_CHON = {**dict.fromkeys(("ops/don_rac_test.py", "ops/gate_output_doi_chieu_test.py", "ops/land_evidence_nguon_test.py"), _DONG_CHON),
            ".claude/dev/agy_route_test.py": r"^agy_route tests: ([1-9]\d*)/\1 ca QUA · (?!0/0 dot bien GIET, bo qua 0 )(\d+)/\2 dot bien GIET, bo qua (\d+) khong bi cham$"}
for _p in MAU_CHON:
    PHU_THUOC[_p] += (TEP_CHON,)
PHU_THUOC_PHAN_CHUNG = (_CDK, _WF + "ci-dot-bien-du.yml", _WF + "launcher-windows.yml", "ops/bash_nen.py", _HD)


def _phu_thuoc(p):
    muc = (p, p[:-len("_test.py")] + ".py", *PHU_THUOC[p])
    return {x for x in muc if not x.endswith("/")}, tuple(x for x in muc if x.endswith("/"))


def _cham(doi, tep, dau):
    return sorted(x for x in doi if _cham_vung(x, set(tep) | set(VUNG_CHUNG)) or x.startswith(tuple(dau)))


def chon_bo(doi, ds=None):
    """Bộ → (chạy?, lý do). Fail-closed: diff rỗng hay không đo được, chạm vùng chung, bộ thiếu mục ⇒ chạy."""
    ra = {}
    for p in (MOI if ds is None else ds):
        if not doi or p not in PHU_THUOC:
            ra[p] = (True, "bộ thiếu mục PHU_THUOC" if doi else "diff rỗng hoặc không đo được")
            continue
        cham = _cham(doi, *_phu_thuoc(p))
        ra[p] = (bool(cham), "diff chạm " + ", ".join(cham[:3]) + (f" (+{len(cham) - 3})" if len(cham) > 3 else "") if cham
                 else "diff không chạm phụ thuộc")
    return ra


def can_phan_chung(doi):
    """`phan_chung()` tự kiểm chính sổ này ⇒ chỉ cần khi diff chạm sổ hay tệp nó đọc; diff rỗng/không đo được ⇒ cần."""
    return not doi or bool(_cham(doi, *([x for x in PHU_THUOC_PHAN_CHUNG if x.endswith("/") == b] for b in (False, True))))


def doc_diff_chon(env=os.environ, doc=doc_diff):
    """PR vào nhánh khác `master` ⇒ None ⇒ đủ (như `launcher`, #2151): K2 của `kiem-merge` lấy run mới nhất trên head, không lọc theo PR."""
    return None if env.get(BIEN_SU_KIEN) == "pull_request" and env.get("GITHUB_BASE_REF") != "master" else doc(env)


def lap_lich(doi, doi_che_do, manh=None):
    """(bộ sẽ chạy, kế hoạch chế độ, cần phản chứng?, dòng in). Mọi bộ có đúng một dòng, kể cả bộ không chạy. Chế độ đủ/nhẹ theo
    `doi_che_do` (`doc_diff()` như cũ), không theo `doi`: PR vào nhánh khác chạy đủ BỘ mà không vì thế chạy đủ ĐỘT BIẾN."""
    chon, can = chon_bo(doi), can_phan_chung(doi)
    ds = {p: m for p, m in MOI.items() if chon[p][0]}
    dong = [f"CI_DANG_KY_CHON {p}: {'chay' if co else 'bo_qua'} — {ly}" for p, (co, ly) in chon.items()]
    dong += [f"CI_DANG_KY_CHON phan_chung: {'chay' if can else 'bo_qua'}", f"CI_DANG_KY_CHON tong: chay={len(ds)} bo_qua={len(MOI) - len(ds)} so={len(MOI)}"]
    kh = ke_hoach(doi_che_do, manh=manh)
    if doi and not any(_cham_vung(x, {*VUNG_CHUNG, TEP_CHON}) for x in doi):
        kh.update({p: (CHE_DO_CHON, "chỉ đột biến bị diff chạm") for p in MAU_CHON})
    return ds, {p: v for p, v in kh.items() if p in ds}, can, dong


def loi_phu_thuoc(moi=None, bang=None, root=ROOT):
    """Bảng khớp một-một với `MOI`, mọi đường có thật trên cây (gõ sai, hay đổi tên mà quên bảng ⇒ ĐỎ)."""
    moi, bang = MOI if moi is None else moi, PHU_THUOC if bang is None else bang
    loi = [f"bộ thiếu mục: {p}" for p in sorted(set(moi) - set(bang))] + [f"mục thừa: {p}" for p in sorted(set(bang) - set(moi))]
    return loi + [f"đường không có: {p} → {x}" for p, ds in [*bang.items(), ("phan_chung", PHU_THUOC_PHAN_CHUNG)] for x in ds
                  if not ((root / x).is_dir() if x.endswith("/") else (root / x).is_file())]


def env_theo_che_do(path, che_do):
    """M2: nhẹ ⇒ ĐẶT cờ; đủ ⇒ GỠ cờ dù cha có — cờ rò từ cha không được lặng lẽ biến đủ thành nhẹ."""
    return {k: (v if che_do == CHE_DO_NHE else None) for k, v in NHE.get(path, {}).items()} | (
        {BIEN_CHON: os.environ.get(BIEN_GOC) if che_do == CHE_DO_CHON else None} if path in MAU_CHON else {})


def bam_gate_registry(data):
    """Băm TOÀN BỘ định nghĩa job `gate-registry` + `env`/`defaults` cấp workflow (JSON sắp khoá)."""
    d = data or {}
    goi = {"job": (d.get("jobs") or {}).get("gate-registry"), "env": d.get("env"), "defaults": d.get("defaults")}
    return hashlib.sha256(json.dumps(goi, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def bam_gate_nhanh(data):
    """Ghim trọn hai job mảnh/gom chịu trách nhiệm cho cờ nhẹ của registry."""
    jobs = (data or {}).get("jobs") or {}
    goi = {k: jobs.get(k) for k in ("gate-nhanh-manh", "gate-nhanh-gop")}
    return hashlib.sha256(json.dumps(goi, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def loi_gate_nhanh(data):
    jobs = (data or {}).get("jobs") or {}
    loi = [] if bam_gate_nhanh(data) == BAM_GATE_NHANH else ["hai job mảnh/gom nhanh_don_duoc lệch cấu hình ghim"]
    if (jobs.get("gate-registry") or {}).get("needs") != ["chuan-bi", "gate-nhanh-gop"]:
        loi.append("gate-registry không phụ thuộc phép gom đủ mảnh")
    return loi


def loi_vung_thiet_lap(data):
    """Bước của `gate-registry` theo danh sách CHO PHÉP từng chữ, VÀ cả job đóng băng bằng băm. Ba lượt Codex CLI liên
    tiếp vá một lối lại lọt lối khác (regex → `cd`/`working-directory` → `env.BASH_ENV`): liệt kê lối vào là thua từ
    thiết kế, nên mọi đổi của job (env, shell, defaults…) ⇒ ĐỎ cho tới khi ai đó cập nhật `BAM_GATE_REGISTRY` + vùng."""
    buoc = _bo_che_do_job((((data or {}).get("jobs") or {}).get("gate-registry") or {})).get("steps") or []
    loi = [] if bam_gate_registry(data) == BAM_GATE_REGISTRY else [
        f"gate-registry đổi (băm {bam_gate_registry(data)}): rà vùng đột biến rồi cập nhật BAM_GATE_REGISTRY"]
    loi += [f"gate-registry: bước có working-directory: {b.get('name')}" for b in buoc if "working-directory" in b]
    loi += [f"gate-registry: lệnh ngoài danh sách cho phép: {x!r}" for b in buoc for x in _dong_lenh(b) if x not in LENH_REGISTRY]
    return loi + ([] if buoc else ["không thấy bước nào của gate-registry"])


def loi_env_registry(data):
    """M4: đúng MỘT bước registry, `env:` BẰNG ĐÚNG `ENV_REGISTRY` (thừa, thiếu, lệch chữ ⇒ ĐỎ)."""
    buoc = [b for v in ((data or {}).get("jobs") or {}).values() for b in (v or {}).get("steps") or []
            if "python .claude/dev/ci_dang_ky_test.py --chay" in _dong_lenh(b)]
    if len(buoc) != 1:
        return [f"phải có đúng một bước registry, thấy {len(buoc)}"]
    return [] if buoc[0].get("env") == ENV_REGISTRY else [f"env bước registry lệch: {buoc[0].get('env')}"]


WF_DOT_BIEN_DU = ROOT / ".github/workflows/ci-dot-bien-du.yml"
# GHIM (Codex CLI): cron bất kỳ lọt lịch năm (lượt 2); `name`/job id tự do lọt biểu thức hỏng (lượt 4).
CRON_DOT_BIEN_DU, TEN_WF_DU, JOB_DU = "17 19 * * 6", "đột biến đủ (hằng tuần)", "dot-bien-du"


def loi_actionlint(tep, tim=shutil.which, chay=subprocess.run):
    """#651 M4 (Codex lượt 5): dict sau `safe_load` mù YAML thô (`on:`/`true:` cùng thành True, khoá trùng bị nuốt) ⇒ W3
    qua `actionlint` THẬT trên tệp thô. Vắng công cụ (tên giả ⇒ FileNotFoundError) / lỗi chạy ⇒ KHÔNG ĐO ĐƯỢC ⇒ ĐỎ."""
    try:
        r = chay([tim("actionlint") or "actionlint-VANG", "-no-color", str(tep)], capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        return [f"KHÔNG ĐO ĐƯỢC: actionlint {type(e).__name__} — fail-close"]
    return [] if r.returncode == 0 else [f"actionlint rc={r.returncode}: " + " | ".join((r.stdout + r.stderr).splitlines()[:3])]


# wp1166 (PR0): nguồn của full_mutant_audit phải là ĐÚNG SHA sự kiện ở mọi checkout và mọi biên nhận mảnh; hai lượt
# audit không được huỷ/thay nhau. GHIM nguyên văn (danh sách CHO PHÉP một phần tử): mọi cách viết khác đều ĐỎ.
REF_SU_KIEN = "${{ github.sha }}"
_RUN_DU = "${{ github.run_id }}"
_LUOT_DU = _RUN_DU + "-${{ github.run_attempt }}"
CONCURRENCY_DU = {"group": "dot-bien-du-" + _RUN_DU, "cancel-in-progress": False}
BUOC_KIEM_HEAD = {"name": "checkout phải đúng SHA sự kiện (wp1166)",
                  "run": 'h="$(git rev-parse HEAD)"\necho "CHECKOUT_SHA=$h EVENT_SHA=' + REF_SU_KIEN + " RUN=" + _RUN_DU
                         + '/${{ github.run_attempt }}"\ntest "$h" = "' + REF_SU_KIEN + '"\n'}
TEN_ARTIFACT_DU = "dot-bien-manh-" + _LUOT_DU + "-"
KQ_MANH_DU = "${{ needs.dot-bien-manh.result }}"
BUOC_BIEN_NHAN_DU = {"name": "biên nhận mảnh phải đủ, đúng SHA sự kiện, job mảnh success (wp1166)",
                     "run": 'python .claude/dev/ci_dang_ky_test.py --kiem-bien-nhan-du manh-tho --chon-ra manh --run-id "' + _RUN_DU
                            + '" --sha-su-kien "' + REF_SU_KIEN + '" --ket-qua-manh "' + KQ_MANH_DU + '"'}
# Lượt 2 (Codex P2 partial-rerun-loses-shard-artifacts): tải theo run_id (MỌI attempt), mỗi artifact một thư mục riêng.
TAI_VE_DU = {"pattern": "dot-bien-manh-" + _RUN_DU + "-*", "path": "manh-tho"}
CHE_DO_AUDIT_DU = "full_mutant_audit"
# wp1460 (B1a): MỌI job mang cặp bước dấu GHIM ngay sau bước ĐO HEAD (trước mọi bước khác); job thu `bien-nhan-audit` GHIM
# trọn: 11 bước theo đúng thứ tự, bước 7–11 `if: always()`, quyền mức job, thân bước REST và lệnh thu nguyên văn.
JOB_THU, _GH = "bien-nhan-audit", "${{ github."
KHOA_DAU = {JOB_DU: JOB_DU, JOB_MANH: JOB_MANH + "-${{ matrix.manh }}", JOB_GOP: JOB_GOP, JOB_THU: JOB_THU}
THAN_DAU = """python3 -c 'import json, os, subprocess; e = os.environ; g = lambda r:subprocess.check_output(["git", "rev-parse", r], text=True).strip(); json.dump({"schema":"dau_job.v1", "khoa_job":e["KHOA_JOB"], "run_id":int(e["RUN_ID"]), "run_attempt":int(e["RUN_ATTEMPT"]), "su_kien_sha":e["SU_KIEN_SHA"], "checkout_sha":g("HEAD"), "checkout_tree":g("HEAD^{tree}")}, open("dau-job.json", "w", encoding="utf-8"))'"""
TAI_DAU_DU = {"pattern": "dau-job-" + _RUN_DU + "-*", "path": "dau-tho"}
_WF_DU_REL = ".github/workflows/ci-dot-bien-du.yml"
BUOC_REST_DU = {"name": "REST của lượt (wp1460; mỗi điểm ghi .json hoặc .loi, không dừng giữa chừng)", "if": "always()",
                "env": {"GH_TOKEN": _GH + "token }}", "KHO": _GH + "repository }}", "RUN_ID": _RUN_DU, "WF_SHA": _GH + "workflow_sha }}"},
                "run": 'mkdir -p rest\nlay() { ten="$1"; shift; if gh api "$@" > "rest/$ten.json" 2> "rest/$ten.loi"; then rm -f "rest/$ten.loi"; '
                       'else rm -f "rest/$ten.json"; fi; }\nlay run "repos/$KHO/actions/runs/$RUN_ID"\n'
                       'lay jobs --paginate --slurp "repos/$KHO/actions/runs/$RUN_ID/jobs?filter=all&per_page=100"\n'
                       'lay artifacts --paginate --slurp "repos/$KHO/actions/runs/$RUN_ID/artifacts?per_page=100"\n'
                       'if [[ "$WF_SHA" =~ ^[0-9a-f]{40}$ ]]; then lay definition "repos/$KHO/contents/' + _WF_DU_REL + '?ref=$WF_SHA"; fi\nexit 0\n'}
DOI_SO_THU = (("kho", "repository"), ("kho-id", "repository_id"), ("workflow-ref", "workflow_ref"), ("workflow-sha", "workflow_sha"), ("su-kien", "event_name"),
              ("ref", "ref"), ("cron", "event.schedule"), ("sha-su-kien", "sha"), ("run-id", "run_id"), ("run-attempt", "run_attempt"))
BUOC_TAI_BIEN_NHAN_DU = {"if": "always()", "uses": "actions/upload-artifact@v4", "with": {
    "name": "bien-nhan-audit-" + _LUOT_DU, "path": "bien_nhan_audit.json", "if-no-files-found": "error"}}
# F03 (review mã 1): MỌI giá trị context của bước thu vào qua `env`, thân chỉ dùng biến shell ĐÃ quote (thân không chứa biểu thức Actions).
BUOC_THU_DU = {"name": "thu biên nhận audit (wp1460)", "if": "always()", "env": {a.replace("-", "_").upper(): f"{_GH}{b} }}}}" for a, b in DOI_SO_THU},
               "run": "python .claude/dev/ci_dang_ky_test.py --thu-bien-nhan-audit bien_nhan_audit.json --rest rest --manh-tho manh-tho --dau-tho dau-tho"
                      + "".join(' --%s "$%s"' % (a, a.replace("-", "_").upper()) for a, b in DOI_SO_THU)}


def _buoc_dau(ten):
    """wp1460: cặp bước dấu job GHIM của job `ten` (thân giống nhau mọi job; tham số chỉ vào qua `env`)."""
    khoa = KHOA_DAU[ten]
    return [{"name": "dấu job (wp1460)", "run": THAN_DAU,
             "env": {"KHOA_JOB": khoa, "RUN_ID": _RUN_DU, "RUN_ATTEMPT": _GH + "run_attempt }}", "SU_KIEN_SHA": REF_SU_KIEN}},
            {"uses": "actions/upload-artifact@v4", "with": {"name": "dau-job-" + _LUOT_DU + "-" + khoa, "path": "dau-job.json", "if-no-files-found": "error"}}]
_LENH_DOI_HEAD = re.compile(r"\bgit\s+(?:checkout|switch|reset|pull|fetch|merge|rebase|worktree|clone)\b")


def tim_bash_nen(tim=None):
    """g5 (gate run 44488618410): `bash` qua `ops/bash_nen.py::tim_bash()` — quyết bằng NĂNG LỰC, không gọi tên trần.
    Trả đường dẫn đã chứng minh, hoặc None = KHÔNG ĐO ĐƯỢC (không ứng viên đạt / không nạp được bộ giải / trả sai kiểu)."""
    try:
        if tim is None:
            import runpy
            tim = runpy.run_path(str(ROOT / "ops" / "bash_nen.py"))["tim_bash"]
        vo = tim()[0]
    except Exception:  # noqa: BLE001 — bộ giải hỏng theo bất kỳ kiểu nào cũng là KHÔNG ĐO ĐƯỢC, người gọi phải ĐỎ
        return None
    return vo if isinstance(vo, str) and vo else None


def chay_than_buoc(vo, than, cwd):
    """Chạy thân một bước `run:` bằng shell `vo` đã chứng minh. None khi KHÔNG ĐO ĐƯỢC (vắng shell, còn biểu thức, lỗi phóng)."""
    if not vo or "${{" in than:
        return None
    try:
        return subprocess.run([vo, "-e", "-c", than], cwd=cwd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None


def _la_checkout(b):
    return isinstance(b, dict) and str(b.get("uses", "")).split("@")[0].strip().lower() == "actions/checkout"


def _ghim_sha(steps, ten):
    """Bản sao `steps` với mọi `actions/checkout` mang `ref` = SHA sự kiện, bước ĐO HEAD ngay sau, rồi cặp bước dấu của job `ten`."""
    ra = []
    for b in json.loads(json.dumps(steps or [])):
        if _la_checkout(b):
            b["with"] = dict(b.get("with") or {}, ref=REF_SU_KIEN)
            ra += [b, json.loads(json.dumps(BUOC_KIEM_HEAD))] + _buoc_dau(ten)
        else:
            ra.append(b)
    return ra


def loi_ghim_sha_du(data):
    """wp1166: chốt RIÊNG (không dựa phép so hình) — mỗi job có ĐÚNG MỘT checkout, `ref` là ĐÚNG biểu thức SHA sự kiện
    (tên nhánh / `github.ref*` / vắng `ref` đều ĐỎ), bước liền sau ĐO `git rev-parse HEAD` với SHA ấy, không lệnh nào
    dời HEAD; concurrency theo run_id + KHÔNG huỷ; artifact và mẫu tải mang run_id + run_attempt; job gom có bước biên nhận."""
    d, loi = data or {}, []
    if not _bang_kieu(d.get("concurrency"), CONCURRENCY_DU):
        loi.append(f"wp1166 concurrency phải đúng {CONCURRENCY_DU} (lượt audit không huỷ/thay nhau): {d.get('concurrency')!r}")
    jobs = d.get("jobs") if isinstance(d.get("jobs"), dict) else {}
    for ten, job in jobs.items():
        steps = [b for b in ((job or {}).get("steps") or []) if isinstance(b, dict)] if isinstance(job, dict) else []
        co = [i for i, b in enumerate(steps) if _la_checkout(b)]
        if len(co) != 1:
            loi.append(f"wp1166 job {ten}: cần đúng một actions/checkout, thấy {len(co)}")
            continue
        i, w = co[0], steps[co[0]].get("with")
        if not isinstance(w, dict) or w.get("ref") != REF_SU_KIEN or set(w) - {"ref", "fetch-depth"}:
            loi.append(f"wp1166 job {ten}: checkout phải ghim ref SHA sự kiện {REF_SU_KIEN!r} (ref trôi/khoá lạ): {w!r}")
        if i + 1 >= len(steps) or not _bang_kieu(steps[i + 1], BUOC_KIEM_HEAD):
            loi.append(f"wp1166 job {ten}: bước liền sau checkout phải ĐO HEAD == SHA sự kiện")
        if ten in KHOA_DAU and not _bang_kieu(steps[i + 2:i + 4], _buoc_dau(ten)):
            loi.append(f"wp1460 job {ten}: cặp bước dấu job GHIM phải đứng NGAY SAU bước đo HEAD, trước mọi bước khác")
        if any(_LENH_DOI_HEAD.search(str(b.get("run", ""))) for b in steps[i + 1:]):
            loi.append(f"wp1166 job {ten}: có lệnh git dời HEAD sau checkout")
    def _buoc(ten): return [b for b in ((jobs.get(ten) if isinstance(jobs.get(ten), dict) else {}).get("steps") or []) if isinstance(b, dict)]
    tai_len = [b.get("with") for b in _buoc(JOB_MANH) if "upload-artifact" in str(b.get("uses", "")) and b not in _buoc_dau(JOB_MANH)]
    if len(tai_len) != 1 or not _bang_kieu(tai_len[0], {
            "name": TEN_ARTIFACT_DU + "${{ matrix.manh }}", "path": "manh/manh-${{ matrix.manh }}.json", "if-no-files-found": "error"}):
        loi.append(f"wp1166 artifact mảnh phải mang run_id + run_attempt, không overwrite: {tai_len!r}")
    gop = _buoc(JOB_GOP)
    tai_ve = [b.get("with") for b in gop if "download-artifact" in str(b.get("uses", ""))]
    if len(tai_ve) != 1 or not _bang_kieu(tai_ve[0], TAI_VE_DU):
        loi.append(f"wp1166 job gom phải tải artifact mảnh của ĐÚNG run_id, mọi attempt, KHÔNG merge-multiple: {tai_ve!r}")
    if len(gop) < 2 or not _bang_kieu(gop[-2], BUOC_BIEN_NHAN_DU) or "--gop-du manh" not in str(gop[-1].get("run", "")):
        loi.append("wp1166 job gom: bước biên nhận (đủ mảnh + SHA sự kiện + kết quả job mảnh) phải đứng ngay trước bước gom")
    return loi


def loi_bien_nhan_du(thu_muc, sha, ket_qua_manh, so_manh=None):
    """wp1166: biên nhận mảnh của full_mutant_audit. Rỗng <=> job mảnh `success`, ĐỦ đúng N tệp `manh-<i>.json` (thiếu/thừa
    đều ĐỎ), mỗi tệp `head` == SHA sự kiện (40 hex — tên nhánh không phải SHA), đúng chế độ, `rc` 0, có mốc kết thúc,
    mọi mục `passed`. Không đọc được / sai kiểu ⇒ ĐỎ (không đo được không phải đạt)."""
    n, loi = SO_MANH if so_manh is None else so_manh, []
    if not (isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha)):
        return [f"SHA sự kiện phải là 40 hex thường, nhận {sha!r}"]
    if ket_qua_manh != "success":
        loi.append(f"job mảnh chưa success (cancelled/failure/skipped/vắng đều ĐỎ): {ket_qua_manh!r}")
    try:
        co = sorted(x.name for x in pathlib.Path(thu_muc).iterdir())
    except OSError as e:
        return loi + [f"không đọc được thư mục biên nhận: {type(e).__name__}"]
    can = [f"manh-{i}.json" for i in range(n)]
    if sorted(can) != co:
        loi.append(f"cần đúng {n} biên nhận: thiếu {sorted(set(can) - set(co))}, thừa {sorted(set(co) - set(can))}")
    for i, ten in enumerate(can):
        if ten not in co:
            continue
        try:
            x = json.loads(pathlib.Path(thu_muc, ten).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            loi.append(f"{ten}: không đọc được ({type(e).__name__})")
            continue
        loi += [f"{ten}: {y}" for y in _loi_mot_bien_nhan(x, i, n, sha)]
    return loi


def _loi_mot_bien_nhan(x, i, n, sha):
    """Lỗi của MỘT biên nhận mảnh `i` (rỗng <=> hợp lệ: đúng SHA sự kiện, đúng chế độ/vị trí, rc 0, đã kết thúc, mọi mục passed)."""
    if not isinstance(x, dict):
        return ["không phải object"]
    loi = []
    if x.get("head") != sha:
        loi.append(f"head {x.get('head')!r} != SHA sự kiện {sha}")
    if x.get("che_do") != CHE_DO_AUDIT_DU or type(x.get("manh")) is not int or x.get("manh") != i \
            or type(x.get("so_manh")) is not int or x.get("so_manh") != n:
        loi.append(f"che_do/manh/so_manh lệch ({x.get('che_do')!r}, {x.get('manh')!r}/{x.get('so_manh')!r})")
    kq = x.get("ket_qua")
    if type(x.get("rc")) is not int or x.get("rc") != 0 or not (isinstance(x.get("ket_thuc"), str) and x.get("ket_thuc")) \
            or not (isinstance(kq, dict) and kq and all(v == "passed" for v in kq.values())):
        loi.append(f"kết quả dở/không đạt (rc={x.get('rc')!r}, ket_thuc={x.get('ket_thuc')!r})")
    return loi


def chon_bien_nhan_du(thu_muc_tho, run_id, sha, so_manh=None):
    """Lượt 2 (Codex P2): `thu_muc_tho/<tên artifact>/manh-<k>.json`, tên artifact `dot-bien-manh-<run_id>-<attempt>-<k>` —
    artifact của MỌI attempt trong CÙNG run. Trả `(loi, chon)`; `chon[k] = (attempt, tên artifact, bytes)`. Mỗi mảnh chọn
    đúng MỘT bên sản xuất HỢP LỆ, attempt cao nhất (tất định). Bên CŨ hỏng đứng cạnh bên mới hợp lệ ⇒ bỏ qua, không chọn.
    Mảnh không có bên hợp lệ nào ⇒ ĐỎ. Bên MỚI NHẤT của một mảnh mà hỏng ⇒ ĐỎ (bằng chứng mới nhất nói mảnh ấy không đạt;
    không lùi về attempt cũ). Thư mục lạ / run khác / tệp thừa trong artifact ⇒ ĐỎ."""
    n, loi, ung_vien = SO_MANH if so_manh is None else so_manh, [], {}
    if not (isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha)):
        return [f"SHA sự kiện phải là 40 hex thường, nhận {sha!r}"], {}
    if not (isinstance(run_id, str) and re.fullmatch(r"[1-9][0-9]{0,19}", run_id)):
        return [f"run_id phải là số nguyên dương, nhận {run_id!r}"], {}
    try:
        muc = sorted(pathlib.Path(thu_muc_tho).iterdir(), key=lambda p: p.name)
    except OSError as e:
        return [f"không đọc được thư mục artifact: {type(e).__name__}"], {}
    for p in muc:
        m = re.fullmatch(r"dot-bien-manh-" + run_id + r"-([1-9][0-9]{0,5})-(0|[1-9][0-9]?)", p.name)
        if not m or int(m.group(2)) >= n or not p.is_dir():
            loi.append(f"mục lạ trong thư mục artifact (không phải mảnh của run {run_id}): {p.name!r}")
            continue
        att, k = int(m.group(1)), int(m.group(2))
        try:
            ten = sorted(x.name for x in p.iterdir())
            if ten != [f"manh-{k}.json"]:
                raise ValueError(f"cần đúng một tệp manh-{k}.json, thấy {ten}")
            tho = (p / f"manh-{k}.json").read_bytes()
            ly = _loi_mot_bien_nhan(json.loads(tho.decode("utf-8")), k, n, sha)
        except (OSError, ValueError) as e:
            tho, ly = None, [f"không đọc được ({type(e).__name__}: {e})"]
        ung_vien.setdefault(k, []).append((att, p.name, tho, ly))
    chon = {}
    for k in range(n):
        uv = sorted(ung_vien.get(k, []), key=lambda u: u[0], reverse=True)
        if not uv:
            loi.append(f"mảnh {k}: không có bên sản xuất nào ở mọi attempt của run {run_id}")
        elif uv[0][3]:
            loi.append(f"mảnh {k}: bên sản xuất mới nhất (attempt {uv[0][0]}) không hợp lệ: {uv[0][3][0]}"
                       + ("" if any(not u[3] for u in uv) else " — không attempt nào hợp lệ"))
        else:
            chon[k] = uv[0][:3]
    return loi, ({} if loi else chon)


def kiem_bien_nhan_du(thu_muc_tho, ra, run_id, sha, ket_qua_manh):
    """CLI `--kiem-bien-nhan-du THO --chon-ra RA`: chọn một bên sản xuất hợp lệ mỗi mảnh, chép NGUYÊN BYTE sang `RA/manh-<k>.json`
    (RA phải chưa có hoặc rỗng), đo lại `RA` bằng `loi_bien_nhan_du`. 0 kèm dòng dương `N/N` + attempt đã dùng; 1 khi có lỗi."""
    loi, chon = chon_bien_nhan_du(thu_muc_tho, run_id, sha)
    if ket_qua_manh != "success":
        loi.append(f"job mảnh chưa success (cancelled/failure/skipped/vắng đều ĐỎ): {ket_qua_manh!r}")
    if not loi:
        try:
            ra = pathlib.Path(ra)
            ra.mkdir(parents=True, exist_ok=True)
            if any(ra.iterdir()):
                raise ValueError("thư mục ra không rỗng")
            for k, (_att, _ten, tho) in chon.items():
                (ra / f"manh-{k}.json").write_bytes(tho)
            loi += loi_bien_nhan_du(ra, sha, ket_qua_manh)
        except (OSError, ValueError) as e:
            loi.append(f"không ghi được thư mục ra: {type(e).__name__}: {e}")
    for x in loi: print("BIÊN NHẬN ĐỦ: LỖI —", x)
    if loi:
        print("BIÊN NHẬN ĐỦ: ĐỎ")
        return 1
    for k, (att, ten, _tho) in sorted(chon.items()):
        print(f"BIÊN NHẬN ĐỦ: mảnh {k} ← attempt {att} ({ten})")
    print(f"BIÊN NHẬN ĐỦ: {len(chon)}/{SO_MANH} mảnh đúng SHA sự kiện {sha} · run {run_id} · attempt đã dùng "
          f"{sorted({a for a, _, _ in chon.values()})} · job mảnh success")
    print("BIÊN NHẬN ĐỦ: ĐẠT")
    return 0


def loi_workflow_dot_bien_du(data, ci):
    """#651 M4: lượt ĐỦ hằng tuần. Danh sách CHO PHÉP ở mọi tầng; bước so BẰNG ĐÚNG `gate-registry` của `ci.yml` (trích từ
    CHÍNH hai tệp, không chép) trừ `env` bước registry = chỉ `CI_DANG_KY_WORKERS` ⇒ vắng biến diff ⇒ `ke_hoach` ĐỦ."""
    d, loi = data or {}, []
    if set(map(str, d)) - {"name", "on", "True", "permissions", "concurrency", "jobs"} or d.get("name") != TEN_WF_DU:
        loi.append(f"khoá cấp workflow ngoài danh sách cho phép: {sorted(map(str, d))}")
    on = d.get("on", d.get(True))  # PyYAML đọc khoá trần `on` thành True
    lich = on.get("schedule") if isinstance(on, dict) else None
    if not isinstance(on, dict) or set(on) != {"schedule", "workflow_dispatch"} or on["workflow_dispatch"] is not None:
        loi.append(f"`on` phải đúng schedule + workflow_dispatch trần: {on!r}")
    elif lich != [{"cron": CRON_DOT_BIEN_DU}]:
        loi.append(f"schedule phải đúng [{{cron: {CRON_DOT_BIEN_DU!r}}}] (hằng tuần): {lich!r}")
    if d.get("permissions") != {"contents": "read"}:
        loi.append(f"permissions phải đúng contents: read: {d.get('permissions')!r}")
    loi += loi_ghim_sha_du(d)
    jobs, goc = d.get("jobs") or {}, _bo_che_do_job((((ci or {}).get("jobs") or {}).get("gate-registry") or {}))
    if set(jobs) != set(KHOA_DAU) or not isinstance(jobs[JOB_DU], dict):
        return loi + [f"phải đúng bốn job {sorted(KHOA_DAU)}, thấy {sorted(map(str, jobs))}"]
    job = jobs[JOB_DU]
    if set(job) != {"runs-on", "timeout-minutes", "env", "steps"} or job["runs-on"] != "ubuntu-latest":
        loi.append(f"job: khoá {sorted(job)} / runs-on {job.get('runs-on')!r} ngoài danh sách cho phép")
    loi += [f"job: {k} lệch gate-registry" for k in ("timeout-minutes", "env") if not _bang_kieu(job.get(k), goc.get(k))]
    ky_vong = _ghim_sha(goc.get("steps") or [], JOB_DU)
    reg = [b for b in ky_vong if "python .claude/dev/ci_dang_ky_test.py --chay" in _dong_lenh(b)]
    if len(reg) != 1:
        return loi + [f"gate-registry của ci.yml có {len(reg)} bước registry, cần đúng một"]
    reg[0]["env"] = {BIEN_WORKERS: "2", BIEN_MANH: BO_MANH}
    loi += [] if _bang_kieu(job.get("steps"), ky_vong) else [f"bước lệch gate-registry của ci.yml (env registry chỉ được {reg[0]['env']})"]
    return loi + [f"job {j} lệch hình GHIM (#661 M5 / wp1460)" for j, v in zip((JOB_MANH, JOB_GOP, JOB_THU), _job_manh_gop(goc)) if not _bang_kieu(jobs[j], v)]


def _bang_kieu(a, b):
    """`==` có xét KIỂU ở mọi tầng: `False == 0`, `90.0 == 90` làm matrix/số sai kiểu lọt (Codex #661 lượt 1 F01)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_bang_kieu(a[k], b[k]) for k in a)
    return len(a) == len(b) and all(map(_bang_kieu, a, b)) if isinstance(a, list) else a == b


def _job_manh_gop(goc):
    """#661 M5: hai job GHIM trọn; bước python + `env` TRÍCH từ `gate-registry`; matrix và N cùng từ `SO_MANH`."""
    def dau(ten): return _ghim_sha([{"uses": "actions/checkout@v4"}], ten) + json.loads(json.dumps((goc.get("steps") or [])[2:3]))
    pip = json.loads(json.dumps((goc.get("steps") or [])[3:4]))  # wp1166: bước biên nhận của job gom cần PyYAML
    env, m = goc.get("env"), "${{ matrix.manh }}"
    # WP748 r16: full_mutant_audit ~73 800 s noi tiep (g12) => 8 manh x ~2,6 h => tran 360 (tran job GitHub).
    manh = {"runs-on": "ubuntu-latest", "timeout-minutes": 360, "env": env,
            "strategy": {"fail-fast": False, "matrix": {"manh": list(range(SO_MANH))}},
            "steps": dau(JOB_MANH) + [{"name": "đột biến một mảnh", "run": "python ops/nhanh_don_duoc_test.py",
                             "env": {"NHANH_DON_DUOC_DICH": f"{m}/{SO_MANH}", "NHANH_DON_DUOC_DICH_RA": f"manh/manh-{m}.json",
                                     "NHANH_DON_DUOC_DICH_DU": "1"}},
                            {"uses": "actions/upload-artifact@v4", "with": {
                                "name": TEN_ARTIFACT_DU + m, "path": f"manh/manh-{m}.json", "if-no-files-found": "error"}}]}
    gop = {"needs": JOB_MANH, "runs-on": "ubuntu-latest", "timeout-minutes": 10,
           "steps": dau(JOB_GOP) + pip + [{"uses": "actions/download-artifact@v4",
                                  "with": dict(TAI_VE_DU)},
                                 dict(BUOC_BIEN_NHAN_DU), {"name": "gom mảnh", "run": "python ops/nhanh_don_duoc_test.py --gop-du manh"}]}
    lv = {"if": "always()"}  # wp1460: bước 7–11 của job thu chạy sau BẤT KỲ bước nào hỏng trước đó
    thu = {"needs": [JOB_DU, JOB_MANH, JOB_GOP], "if": "always()", "runs-on": "ubuntu-latest", "timeout-minutes": 10,
           "permissions": {"contents": "read", "actions": "read"},
           "steps": dau(JOB_THU) + pip + [dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_VE_DU)}),
                                          dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_DAU_DU)}), dict(BUOC_REST_DU), dict(BUOC_THU_DU),
                                          dict(BUOC_TAI_BIEN_NHAN_DU)]}
    return manh, gop, thu


def doc_so_worker(env=os.environ, la_windows=None):
    """M3 miền N: vắng/rỗng ⇒ 1; đúng một chữ số 1–8 ⇒ N; khác ⇒ ValueError. Windows ⇒ 1 (Q6)."""
    raw = env.get(BIEN_WORKERS) or "1"
    if not re.fullmatch(r"[1-8]", raw):
        raise ValueError(f"{BIEN_WORKERS}={raw!r} ngoài miền 1–8")
    return 1 if nen_la_windows(la_windows) else int(raw)


def _pid_song(pid, pgid=None, moc=None):
    """PID KHÔNG-zombie (zombie = đã chết) mang `pid`, thuộc nhóm `pgid`, hoặc mang dấu `moc` trong environ: con cháu
    đã `setsid` thoát nhóm vẫn thừa kế dấu (PR #640 P2); dấu ngẫu nhiên nên không giết nhầm PID tái dùng."""
    proc, dau = pathlib.Path("/proc"), f"{BIEN_MOC}={moc}".encode()
    if not proc.is_dir():  # POSIX không /proc: không lọc được zombie ⇒ nghiêng về "còn sống" (ĐỎ)
        return [0] * (not subprocess.call(["kill", "-0", f"-{pgid}" if pid is None else str(pid)], stderr=subprocess.DEVNULL))
    ra = []
    for d in ([proc / str(pid)] if pgid is None else proc.glob("[0-9]*")):
        with contextlib.suppress(OSError, IndexError, ValueError):
            f = (d / "stat").read_text().rsplit(")", 1)[1].split()
            if f[0] != "Z" and (pgid is None or int(f[2]) == pgid or (moc and dau in (d / "environ").read_bytes())):
                ra.append(int(d.name))
    return ra


def _chay_co_lap(argv, cwd=ROOT, goc_tam=None, gioi_han=GIAY_TOI_DA_MOT_BO, env_doi=None, *, bien_tam=None):
    """M2+M3: một bộ, một subprocess, BẢN SAO env có TMPDIR/TEMP/TMP riêng; không đụng
    `os.environ`/cwd của cha. Trả `(rc, ban_in, loi_ha_tang)`; `loi_ha_tang` khác None ⇒ ĐỎ.
    #643: `env_doi` đặt khoá (giá trị chuỗi) hoặc GỠ khoá (None) trên bản sao ấy.
    `bien_tam` is an optional child-only variable set to the private temp path."""
    tam, posix, moc = pathlib.Path(tempfile.mkdtemp(prefix="bo-", dir=goc_tam)), os.name != "nt", os.urandom(8).hex()
    moc = os.environ.get(BIEN_MOC, "") + moc  # wp2052: dấu lồng nhau NỐI SAU dấu của lớp ngoài, nên `_pid_song` lớp ngoài (khớp tiền tố) thấy cả cây con
    env = dict(os.environ, TMPDIR=str(tam), TEMP=str(tam), TMP=str(tam), **{BIEN_MOC: moc})
    env = {k: v for k, v in {**env, **(env_doi or {})}.items() if v is not None}
    if bien_tam is not None:
        env[bien_tam] = str(tam)
    rc, ban_in, loi, p = -1, "", None, None
    try:
        p = subprocess.Popen(argv, cwd=cwd, env=env, text=True, encoding="utf-8", errors="backslashreplace",
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             start_new_session=posix)
        ban_in, _ = p.communicate(timeout=gioi_han)
        if posix and _pid_song(None, p.pid, moc):  # cha thoát mà con cháu còn chạy ngoài vòng quản lý (review lượt 4)
            raise ChildProcessError("con cháu còn sống sau khi bộ thoát")
    except Exception as e:  # MỌI lỗi sau khởi chạy đi CHUNG đường dừng: giết cả nhóm, chờ ≤ 10 s, rồi mới dọn
        loi = (f"hết giờ {gioi_han} giây" if isinstance(e, subprocess.TimeoutExpired)
               else f"khởi chạy/chờ thất bại: {type(e).__name__}: {e}")
        if p is not None:
            han = time.monotonic() + GIAY_CHO_CAY_DUNG
            with contextlib.suppress(OSError):  # Windows: taskkill /T là nỗ lực, KHÔNG xác nhận được (Q6)
                os.killpg(p.pid, signal.SIGKILL) if posix else subprocess.call(
                    ["taskkill", "/T", "/F", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for q in (_pid_song(None, p.pid, moc) if posix else []):
                with contextlib.suppress(OSError): os.kill(q, signal.SIGKILL)
            with contextlib.suppress(Exception):
                p.kill(); ban_in = p.communicate(timeout=GIAY_CHO_CAY_DUNG)[0] or ban_in
            while posix and _pid_song(None, p.pid, moc) and time.monotonic() < han:
                time.sleep(0.05)
            if p.returncode is None or not posix or _pid_song(None, p.pid, moc):
                loi += "; KHÔNG xác nhận được cả cây tiến trình đã dừng"
    rc = p.returncode if p is not None and isinstance(p.returncode, int) else rc
    with contextlib.suppress(OSError):
        shutil.rmtree(tam)
    if tam.exists():
        loi = (loi + "; " if loi else "") + f"dọn thư mục tạm thất bại: {tam} còn"
    return rc, ban_in or "", loi


def _chay_that(path, goc_tam=None, che_do=DAY_DU):
    if path == WP1633:
        parent = pathlib.Path(tempfile.gettempdir() if goc_tam is None else goc_tam)
        if not parent.is_absolute() or parent.resolve(strict=True).is_relative_to(ROOT):
            raise ValueError("WP1633 cần thư mục tạm tuyệt đối bên ngoài checkout")
        keygen = r"C:\Windows\System32\OpenSSH\ssh-keygen.exe" if os.name == "nt" else "/usr/bin/ssh-keygen"
        # unittest dưới -I bỏ qua PYTHON_COLORS. NO_COLOR giữ đầu ra thuần văn bản
        # (ca wp1633-unittest-color-pin-unlocked).
        return _chay_co_lap([sys.executable, "-I", "-B", path], goc_tam=parent,
                            env_doi={**env_theo_che_do(path, che_do), "WP1633_SSH_KEYGEN": keygen,
                                     "PYTHON_COLORS": "0", "NO_COLOR": "1", "FORCE_COLOR": None},
                            bien_tam="WP1633_TEMP")
    return _chay_co_lap([sys.executable, path], goc_tam=goc_tam, env_doi=env_theo_che_do(path, che_do))


def chay_moi(moi=MOI, cach_ly=CACH_LY, chay_mot=_chay_that,
             doc_moi_truong=moi_truong_hien_tai, doc_trong_ci=trong_ci,
             doc_nen_windows=nen_la_windows, so_worker=1, dong_ho=_gio_utc, bao_cao=None, kh=None):
    """Năm tham số sau là ĐƯỜNG NỐI ĐỂ ĐO, không phải cấu hình: phản chứng phải gọi
    được chính hàm này với bộ chạy giả, nếu không tầng tiêu thụ lại không ai canh.

    `doc_nen_windows` là seam thứ năm, thêm cho packet #456: nếu nền chỉ đọc được
    qua `os.name` thật thì phản chứng A3 phải có máy Windows mới chạy được, tức là
    không ai canh — đúng thứ bốn seam kia sinh ra để tránh.

    #637: `so_worker` = trần bộ ĐANG chạy; `dong_ho` = seam M1; `bao_cao` nhận JSON (không in ở
    đây ⇒ log nghiệp vụ giữ nguyên master, A5). Log theo thứ tự `MOI`; lỗi hạ tầng không qua `CACH_LY`.
    #643: `kh` = kế hoạch `ke_hoach()`; bộ vắng mặt ⇒ ĐỦ. Chế độ đủ của bộ trong `MAU_DAY_DU` đòi thêm dòng dương."""
    do = 0
    hien_tai = doc_moi_truong()
    o_trong_ci = doc_trong_ci()
    la_windows = doc_nen_windows()
    ds = list(moi.items())

    def _mot(path):
        bd = dong_ho()
        try:
            rc, ban_in, loi = (tuple(chay_mot(path)) + (None,))[:3]
        except Exception as e:
            rc, ban_in, loi = -1, "", f"ngoại lệ worker {type(e).__name__}: {e}"
        return rc, ban_in, loi, bd, dong_ho()

    ex, muc = concurrent.futures.ThreadPoolExecutor(max_workers=so_worker), []
    tuong_lai = [ex.submit(_mot, path) for path, _ in ds]
    for (path, mau), tl in zip(ds, tuong_lai):
        rc, ban_in, loi, bd, kt = tl.result()
        che_do = (kh or {}).get(path, (DAY_DU,))[0]
        muc.append({"duong_dan": path, "rc": rc, "giay": round((kt - bd).total_seconds(), 3),
                    "bat_dau_utc": _iso(bd), "ket_thuc_utc": _iso(kt), "che_do": che_do})
        print(ban_in, end="")
        if loi is not None:
            print(f"CI_DANG_KY {path}: ĐỎ — LỖI HẠ TẦNG: {loi}, rc={rc}")
            do += 1
            continue
        ok = rc == 0 and any(bang_chung_xanh(ban_in, m)
                             for m in mau_theo_nen(path, mau, la_windows)
                             + ([MAU_NHE[path]] if che_do == CHE_DO_NHE and path in MAU_NHE else [])
                             + ([MAU_CHON[path]] if che_do == CHE_DO_CHON else []))
        # #647: Windows không chạy đột biến của bộ có trong `MOI_WINDOWS` ⇒ không đòi dòng đủ ở đó.
        if (ok and che_do == DAY_DU and path in MAU_DAY_DU and not (la_windows and path in MOI_WINDOWS)
                and not bang_chung_xanh(ban_in, MAU_DAY_DU[path])):
            print(f"CI_DANG_KY {path}: chế độ đủ mà THIẾU dòng MUTANT dương")
            ok = False
        # #651 M1: nhẹ mà in dòng ĐỦ (bất kể số, cả Windows) ⇒ vòng đột biến vẫn chạy ⇒ ĐỎ.
        if ok and che_do == CHE_DO_NHE and path in MAU_NHE and re.search(MAU_DAY_DU[path], ban_in, re.M):
            print(f"CI_DANG_KY {path}: chế độ nhẹ mà VẪN in dòng đột biến ĐỦ — cờ nhẹ không có tác dụng")
            ok = False
        if path in cach_ly:
            no = cach_ly[path]
            chap_nhan = cach_ly_chap_nhan(ok, no["moi_truong"], hien_tai)
            nen = hien_tai or "không xác định"
            if chap_nhan is None and o_trong_ci:
                print(f"CI_DANG_KY {path}: ĐỎ — KHÔNG ĐO ĐƯỢC trong CI, môi trường={nen}, "
                      f"cách ly neo {no['moi_truong']}")
            elif chap_nhan is None:
                print(f"CI_DANG_KY {path}: KHÔNG ĐO ĐƯỢC (ngoài CI) — môi trường={nen}")
            elif hien_tai != no["moi_truong"]:
                print(f"CI_DANG_KY {path}: {'ĐẠT' if ok else 'ĐỎ'} — KHÔNG CÁCH LY trên {nen}, rc={rc}")
            elif not chap_nhan:
                print(f"CI_DANG_KY {path}: ĐỎ — đã xanh, hãy gỡ khỏi cách ly")
            else:
                print(f"CI_DANG_KY {path}: CÁCH LY rc={rc} nợ={no['slug']}")
            do += dem_la_do(chap_nhan, o_trong_ci)
        else:
            print(f"CI_DANG_KY {path}: {'ĐẠT' if ok else 'ĐỎ'} rc={rc}")
            do += not ok
    ex.shutdown()
    if bao_cao is not None:
        bao_cao.update(ke_hoach={p: {"che_do": c, "ly_do": ly} for p, (c, ly) in (kh or {}).items()},
                       N=so_worker, so_lop_logic=os.cpu_count(), bo=muc, so_lop_dung_duoc=len(os.sched_getaffinity(0))
                       if hasattr(os, "sched_getaffinity") else None)
    return do


def loi_json_thoi_gian(js, moi=MOI):
    """A1: đúng một mục cho mỗi khoá `moi` (đếm lúc chạy), rc nguyên, giay ≥ 0, mốc ISO UTC, kt ≥ bd."""
    bo = js.get("bo") if isinstance(js, dict) else None
    if not isinstance(bo, list) or type(js.get("N")) is not int or not {"so_lop_logic", "so_lop_dung_duoc"} <= set(js):
        return ["thiếu bo/N/so_lop_*"]
    loi = [] if sorted(m.get("duong_dan") for m in bo) == sorted(moi) else ["mục không khớp một-một với MOI"]
    for m in bo:
        mo = [m.get(k) for k in ("bat_dau_utc", "ket_thuc_utc")]
        # WP748 r19 (cung lop Codex P2 o nhanh_don_duoc_test) — NaN/Infinity qua duoc `< 0`; int KHONG goi isfinite (OverflowError).
        g = m.get("giay")
        if type(m.get("rc")) is not int or not (type(g) is int or (type(g) is float and math.isfinite(g))) or g < 0:
            loi.append(f"rc/giay sai: {m.get('duong_dan')}")
        with contextlib.suppress(TypeError, ValueError):  # PARSE rồi so thời điểm, không so chuỗi (PR #640 P2)
            mo = [datetime.datetime.fromisoformat(x[:-1] + "+00:00") for x in mo if x.endswith("Z")]
        if len(mo) != 2 or not all(isinstance(x, datetime.datetime) for x in mo) or mo[1] < mo[0]:
            loi.append(f"mốc không phải ISO UTC hoặc đảo: {m.get('duong_dan')}")
    return loi


def chon_so_worker(trung_vi_theo_N):
    """M7/A8, hàm thuần: nhận trung vị (hoặc danh sách lượt ⇒ lấy trung vị) cho N ∈ {1,2,4}.
    Ứng viên = N ∈ {2,4} nhanh hơn hẳn N=1; t_min = trung vị nhỏ nhất của ứng viên; chọn N nhỏ
    nhất có trung vị ≤ 1,10 × t_min. Không ứng viên ⇒ None (DỪNG S2)."""
    tv = {n: statistics.median(t) if isinstance(t, (list, tuple)) else t
          for n, t in trung_vi_theo_N.items()}
    ung = {n: t for n, t in tv.items() if n in (2, 4) and t < tv[1]}
    t_min = min(ung.values(), default=None)
    return min((n for n, t in ung.items() if t * 100 <= 110 * t_min), default=None)


G5_SELFTEST, G5_PROBE = "python ops/cong_cu_test.py", "python ops/cong_cu.py kiem-tra --json"
# #668: bán kính đột biến của `cong_cu_test` chia `SO_MANH_G5` job mảnh + một job gom. Mọi giá trị dưới đây GHIM, so
# BẰNG ĐÚNG (danh sách CHO PHÉP): `N` của env mảnh, matrix, tên/mẫu artifact và `if` của gom không được trôi lệch nhau.
JOB_G5_MANH, JOB_G5_GOP, SO_MANH_G5 = "gate-cong-cu", "gate-cong-cu-gop", 8
JOB_G5 = ("gate", "gate-registry", "gate-packet-loop-manh", JOB_G5_MANH, JOB_G5_GOP)   # wp1343: probe o job MANH, gom khong co
G5_GOP = "python ops/cong_cu_test.py --gop manh"
G5_LENH = {"gate": [G5_PROBE, G5_SELFTEST], JOB_G5_MANH: [G5_PROBE, G5_SELFTEST], JOB_G5_GOP: [G5_GOP]}
G5_ENV = {"gate": {"CONG_CU_TEST_BAN_KINH": "manh"},
          JOB_G5_GOP: {"CONG_CU_TEST_GOP_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"},   # wp892: gom đọc che_do
          JOB_G5_MANH: {"CONG_CU_TEST_MANH": f"${{{{ matrix.manh }}}}/{SO_MANH_G5}",
                        "CONG_CU_TEST_MANH_RA": "manh/manh-${{ matrix.manh }}.txt"}}
# wp879 (#879): Windows chỉ còn mảnh 0 và chỉ chạy ca nền ⇒ không ghi tệp mảnh, không tải lên, không có job gom Windows.
G5_MANH_LOAI = [{"os": "windows-latest", "manh": k} for k in range(1, SO_MANH_G5)]
# wp892 (#892): PR chỉ đổi hồ sơ ⇒ 8 mảnh `skipped`. Ghim NGUYÊN chuỗi: dạng `== 'day_du'` thì `che_do` rỗng/vắng cũng bỏ mảnh.
G5_MANH_IF = "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"
G5_TAI_LEN = {"if": "runner.os != 'Windows'", "uses": "actions/upload-artifact@v4", "with": {
    "name": "gate-cong-cu-manh-${{ matrix.os }}-${{ matrix.manh }}", "path": "manh/manh-${{ matrix.manh }}.txt",
    "if-no-files-found": "error"}}
G5_TAI_VE = {"uses": "actions/download-artifact@v4", "with": {
    "pattern": "gate-cong-cu-manh-${{ matrix.os }}-*", "path": "manh", "merge-multiple": True}}
G5_GOP_IF = "${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}"
G5_GOP_NEEDS, G5_GOP_LOAI = ["chuan-bi", JOB_G5_MANH], [{"os": "windows-latest"}]
G5_THIET_LAP = frozenset({"git config --global core.autocrlf false", "git config --global core.eol lf", "git config --global core.abbrev 7",
                          "python -m pip install --quiet PyYAML==6.0.5 jsonschema==4.26.0", "bash ops/cai_actionlint.sh",
                          "bash ops/cai_cong_cu.sh shellcheck", "bash ops/cai_cong_cu.sh rg",
                          "actions/checkout@v4", "actions/setup-python@v5"})
# #668 F3 (Codex lượt 2, P1): tách dòng như BASH — chỉ `\n`, và chỉ cắt `space`/`tab` (blank của Bash). `splitlines()` cắt cả
# VT/FF/`\x1c`–`\x1e`/`\x85`/U+2028/U+2029/CR, nên `# x<VT>python ops/cong_cu_test.py --gop manh` hiện ra một lệnh gom mà
# Bash coi trọn là CHÚ THÍCH ⇒ bước gom rc=0 mà không gom gì. Mọi lệch còn lại (NBSP/VT ở đầu, CR/VT ở cuối) đều làm
# Bash chạy một lệnh KHÁC lệnh ghim ⇒ không tìm thấy lệnh hay sai đối số ⇒ ĐỎ, tức lệch về phía fail-closed.
def _dong_lenh(b): return [b.get("uses")] * ("uses" in b) + [x.strip(" \t") for x in str(b.get("run", "")).split("\n") if x.strip(" \t") and not x.lstrip(" \t").startswith("#")]
# #668 F1 (Codex lượt 1, P1): lệnh đúng chưa phải lệnh CHẠY. `shell: bash -n {0}` chỉ kiểm cú pháp ⇒ `--gop` rc=0 mà không
# gom gì; `defaults.run.shell`, `working-directory`, env kế thừa, `with.ref` của checkout là những lối khác cùng hình dạng.
# Nên NGỮ NGHĨA THỰC THI của job G5 cũng theo danh sách CHO PHÉP: khoá job/bước, shell, env, `with`, `runs-on`, matrix os.
G5_JOB_ENV = {"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
G5_KHOA_JOB = frozenset({"needs", "strategy", "runs-on", "timeout-minutes", "env", "steps"})
G5_KHOA_BUOC = frozenset({"name", "run", "shell", "env", "uses", "with"})
G5_WITH = {"actions/checkout@v4": ({}, {"fetch-depth": 0}), "actions/setup-python@v5": ({"python-version": "3.12"},)}
G5_OS = "${{ fromJson(needs.chuan-bi.outputs.os) }}"


def _loi_thuc_thi_g5(j, v, buoc):
    """Lỗi ngữ nghĩa thực thi của job G5 `j` trên các bước `buoc` (từ đầu tới HẾT bước G5; job mới: mọi bước)."""
    _if_duoc = {"if"} if j in (JOB_G5_GOP, JOB_G5_MANH, "gate-registry", "gate-packet-loop-manh") else set()
    loi = [f"{j}: khoá job ngoài danh sách cho phép: {sorted(set(v) - G5_KHOA_JOB - _if_duoc)}"] \
        if set(v) - G5_KHOA_JOB - _if_duoc else []
    st = v.get("strategy") or {}
    if v.get("env") != G5_JOB_ENV or v.get("runs-on") != "${{ matrix.os }}" or set(st) != {"fail-fast", "matrix"} \
            or st.get("fail-fast") is not False or (st.get("matrix") or {}).get("os") != G5_OS:
        loi.append(f"{j}: env/runs-on/strategy cấp job lệch hình dạng ghim")
    for b in buoc:
        ten = b.get("name") or b.get("uses")
        # #668 F10 (Codex lượt 4, P1 — lần thứ BA của lớp này): GitHub nội suy `${{ }}` trên TOÀN thân `run` trước khi
        # Bash đọc, kể cả trong chú thích, nên một `fromJSON` hằng sinh được xuống dòng + lệnh mới mà ta đã bỏ đi cùng
        # chú thích. Không vá theo từng biến thể nữa: thân `run` của job G5 chỉ được có ký tự IN ĐƯỢC + `\n`, và không
        # biểu thức nào. Khi ấy thứ ta đọc (tách `\n`, cắt space/tab) CHÍNH LÀ thứ Bash đọc — đóng F3 lẫn F10 theo cấu trúc.
        than = str(b.get("run", ""))
        if "${{" in than or any(not (c == "\n" or c.isprintable()) for c in than):
            loi.append(f"{j}: bước {ten!r} có biểu thức GitHub hoặc ký tự không in được trong `run`")
        khoa = G5_KHOA_BUOC | ({"if"} if b == G5_TAI_LEN else set())   # wp879: `if` CHỈ ở đúng bước tải lên đã ghim
        if set(b) - khoa or b.get("shell", "bash") != "bash":
            loi.append(f"{j}: bước {ten!r} có khoá/shell ngoài danh sách cho phép: {sorted(set(b) - khoa)} shell={b.get('shell')!r}")
        elif "uses" in b and b.get("with", {}) not in G5_WITH.get(b["uses"], (b.get("with", {}),)):
            loi.append(f"{j}: bước {ten!r} có `with` lệch ghim: {b.get('with')}")
        elif "env" in b and not re.search(r"(?<![A-Za-z0-9_])cong_cu", str(b.get("run", ""))) and set(b["env"]) != {"AL_VER"}:
            loi.append(f"{j}: bước thiết lập {ten!r} có env ngoài AL_VER: {sorted(b['env'])}")
    return loi


def _loi_g5_manh_gop(j, v, buoc, i):
    """#668: phần RIÊNG của hai job mảnh/gom — matrix, `needs`, `if`, và bước artifact, mọi thứ so BẰNG ĐÚNG."""
    ma = ((v.get("strategy") or {}).get("matrix") or {})
    if j == JOB_G5_MANH:
        loi = [] if (ma.get("manh") == list(range(SO_MANH_G5)) and set(ma) == {"os", "manh", "exclude"}
                     and ma.get("exclude") == G5_MANH_LOAI) else [
            f"{j}: matrix phải đúng os + manh {list(range(SO_MANH_G5))} + exclude {G5_MANH_LOAI}, thấy {ma}"]
        loi += [] if v.get("needs") == "chuan-bi" and v.get("if") == G5_MANH_IF else [
            f"{j}: needs/if phải đúng 'chuan-bi'/{G5_MANH_IF!r}, thấy {v.get('needs')!r}/{v.get('if')!r}"]
        return loi + ([] if buoc[i + 1:] == [G5_TAI_LEN] else [f"{j}: sau bước G5 phải đúng MỘT bước tải lên {G5_TAI_LEN}"])
    loi = [] if set(ma) == {"os", "exclude"} and ma.get("exclude") == G5_GOP_LOAI else [
        f"{j}: matrix phải đúng os + exclude {G5_GOP_LOAI}, thấy {ma}"]
    loi += [] if v.get("needs") == G5_GOP_NEEDS and v.get("if") == G5_GOP_IF else [
        f"{j}: needs/if phải đúng {G5_GOP_NEEDS}/{G5_GOP_IF!r}, thấy {v.get('needs')!r}/{v.get('if')!r}"]
    loi += [] if i + 1 == len(buoc) else [f"{j}: bước gom phải là bước CUỐI"]
    return loi + ([] if [b for b in buoc[:i] if "download-artifact" in str(b.get("uses", ""))] == [G5_TAI_VE] else
                  [f"{j}: trước bước gom phải có đúng MỘT bước tải về {G5_TAI_VE}"])


def loi_g5_workflow(data):
    """M6 theo HÌNH DẠNG BƯỚC + danh sách CHO PHÉP (review tại chỗ lượt 1–3: nhận diện theo văn bản lọt ba lần): mỗi job G5
    đúng MỘT bước chạm `ops/cong_cu`, lệnh BẰNG ĐÚNG `G5_LENH` (mặc định [probe]), `env` BẰNG ĐÚNG `G5_ENV` (mặc định
    vắng), vô điều kiện; trước nó chỉ lệnh thiết lập (gom: thêm đúng bước tải về). #668: job mảnh/gom qua `_loi_g5_manh_gop`."""
    jobs = (data or {}).get("jobs") or {}
    loi = [f"thiếu job {j}" for j in JOB_G5 if j not in jobs]
    loi += [f"workflow có khoá `{k}` cấp workflow — kế thừa vào mọi job G5" for k in ("defaults", "env") if k in (data or {})]
    for j, v in jobs.items():
        v = _bo_che_do_job(v)   # wp1113: lop duong nhanh khong phai dieu kien cua G5 (duong day du chay du)
        buoc = (v or {}).get("steps") or []
        cham = [i for i, b in enumerate(buoc) if re.search(r"(?<![A-Za-z0-9_])cong_cu", str(b.get("run", "")))]
        if j not in JOB_G5 or len(cham) != 1:
            loi += [f"{j}: phải có đúng một bước G5 (chỉ ở {JOB_G5}), thấy {len(cham)}"] if cham or j in JOB_G5 else []
        elif _dong_lenh(buoc[cham[0]]) != G5_LENH.get(j, [G5_PROBE]):
            loi.append(f"{j}: bước G5 sai hình dạng: {_dong_lenh(buoc[cham[0]])}")
        elif buoc[cham[0]].get("env") != G5_ENV.get(j):
            loi.append(f"{j}: env bước G5 phải BẰNG ĐÚNG {G5_ENV.get(j)}, thấy {buoc[cham[0]].get('env')}")
        # #668 F14 (Codex lượt 5): VẮNG `shell` KHÔNG phải Bash — trên Windows mặc định là `pwsh`, và PowerShell lấy mã
        # thoát của lệnh CUỐI, nên probe đỏ + selftest xanh có thể thành bước xanh. Bước G5 phải KHAI RÕ `shell: bash`.
        elif buoc[cham[0]].get("shell") != "bash":
            loi.append(f"{j}: bước G5 phải khai rõ `shell: bash` (thấy {buoc[cham[0]].get('shell')!r})")
        elif {"if", "continue-on-error"} & ((set(buoc[cham[0]]) - ({"if"} if buoc[cham[0]].get("if") == IF_DUONG_NHANH else set()))
                                            | (set(v) - {"if"}
              if j == JOB_G5_GOP or (j == JOB_G5_MANH and v.get("if") == G5_MANH_IF)
              or (j == "gate-packet-loop-manh" and v.get("if") == "${{ needs.chuan-bi.outputs.packet_loop != 'bo_qua' }}")   # wp1343
              or (j == "gate-registry" and v.get("if") == "${{ !cancelled() }}"
                                         and v.get("needs") == ["chuan-bi", "gate-nhanh-gop"]) else set(v))):
            loi.append(f"{j}: bước G5 có điều kiện hoặc được phép bỏ qua lỗi")
        elif any(not set(_dong_lenh(b)) <= (G5_THIET_LAP | {G5_TAI_VE["uses"]} if j == JOB_G5_GOP else G5_THIET_LAP)
                 for b in buoc[:cham[0]]):
            loi.append(f"{j}: có lệnh ngoài danh sách thiết lập đứng trước probe G5")
        else:
            moi = j in (JOB_G5_MANH, JOB_G5_GOP)
            loi += _loi_thuc_thi_g5(j, v, buoc if moi else buoc[:cham[0] + 1])
            loi += _loi_g5_manh_gop(j, v, buoc, cham[0]) if moi else []
    return loi


# ══ wp1460 (B1a): lệnh thu `--thu-bien-nhan-audit` (mục 3–4 của đặc tả: X1–X8). Hàm thuần trên tệp, chạy offline. ══
THU_MUC_HOP_DONG = ROOT / "ops/specs/wp1460-r1/hop_dong"
_MOC_REST_DU = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"
_NHO_1460 = {}


def khoa_job_tu_ten(ten):
    """`dot-bien-manh (3)` → `dot-bien-manh-3` (khoá trong tên artifact dấu); tên job không ma trận giữ nguyên."""
    m = re.fullmatch(r"(.+) \((.+)\)", ten)
    return f"{m[1]}-{m[2]}" if m else ten


def job_ky_vong_du(wf):
    """X2: tên job kỳ vọng lập từ CHÍNH tệp workflow `wf` tại checkout, theo thứ tự tệp; không ghi cứng số hay tên job. Job không
    ma trận ⇒ tên khoá; job có ĐÚNG MỘT trục ma trận dạng danh sách ⇒ `<khoá> (<giá trị>)`. Hình khác ⇒ ValueError."""
    nd = pathlib.Path(wf).read_text(encoding="utf-8")
    try:  # F02-R2: CHỈ lời gọi bộ phân tích. Ngoài YAMLError/ValueError, PyYAML còn ném sáu lớp dưới đây trên DỮ LIỆU (lồng quá sâu; `!!bool x`;
        d = yaml.safe_load(nd)  # `!!int ""`; `!!timestamp x`; `!!timestamp {=: 1}`; `!!float` lục thập phân tràn) — đều là «hình khác» của X2, không phải lỗi mã ở đây.
    except (RecursionError, KeyError, IndexError, AttributeError, TypeError, OverflowError) as e:
        raise ValueError(f"bộ phân tích YAML vỡ trên dữ liệu của tệp ({type(e).__name__})") from None
    jobs, ra = d.get("jobs") if isinstance(d, dict) else None, []
    for k, j in (jobs.items() if isinstance(jobs, dict) else []):
        st = j.get("strategy") if isinstance(j, dict) else 0
        if not isinstance(k, str) or not isinstance(j, dict) or "name" in j or not (st is None or isinstance(st, dict)):
            raise ValueError(f"job {k!r}: hình ngoài hai dạng cho phép")
        truc = list(st["matrix"].values()) if st and isinstance(st.get("matrix"), dict) else None
        if st is not None and (not truc or len(truc) != 1 or not isinstance(truc[0], list) or not truc[0] or any(type(v) not in (int, str) or len(str(v)) > 64 for v in truc[0])):
            raise ValueError(f"job {k!r}: ma trận phải có đúng một trục dạng danh sách")
        ra += [k] if st is None else [f"{k} ({v})" for v in truc[0]]
    "".join(ra).encode("utf-8")  # F02-R2: tên job đi NGUYÊN VĂN vào biên nhận; tên không mã hoá được (surrogate từ `"\udcff"` của YAML) ⇒ UnicodeEncodeError ⊂ ValueError ⇒ X2, không vỡ lúc ghi
    if len(ra) < 2 or len(ra) != len(set(ra)):
        raise ValueError(f"kiểm kê job rỗng/trùng: {ra}")
    return ra


def _doc_json_du(p, tho=False):
    """JSON từ tệp (từ bytes khi `tho`). Vắng/hỏng/bộ phân tích không đọc nổi ⇒ None: đầu vào THU ĐƯỢC không bao giờ làm lệnh thu ném. F02-R3: KHÔNG có
    trần độ sâu nào do lệnh thu tự đặt (giới hạn còn lại là của CHÍNH bộ phân tích JSON: tệp nó không đọc nổi ⇒ None); trường mà không luật X1–X8 nào dùng không
    quyết định XANH/ĐỎ; bên dùng nào ĐỆ QUY trên dữ liệu thì tự chốt (`_gt_du`, `_hop_le_du`)."""
    try:
        return json.loads(p.decode("utf-8") if tho else pathlib.Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError):  # RecursionError: JSON lồng quá sâu (F02 — đầu vào thu được không làm lệnh thu vỡ)
        return None


def _gt_du(v):
    """F02-R3: giá trị THU ĐƯỢC đưa vào `ly_do`. Chỉ giá trị vô hướng in nguyên văn; list/dict in TÊN KIỂU — `repr` của chúng đệ quy theo độ sâu DỮ LIỆU."""
    return repr(v) if v is None or type(v) in (str, int, float, bool) else f"<{type(v).__name__}>"


def _hop_le_du(bo, x):
    """F02-R3: `is_valid` của jsonschema dựng `repr(instance)` trong thông báo lỗi ⇒ đệ quy theo độ sâu DỮ LIỆU. Tràn ⇒ KHÔNG xác nhận được hình ⇒ False."""
    try:
        return bo.is_valid(x)
    except RecursionError:
        return False


def _gop_trang_du(trang, khoa):
    """Đầu ra `gh api --paginate --slurp`: danh sách trang `{total_count, <khoa>: [...]}`. Trả mọi phần tử khi ĐÃ ĐỌC HẾT (mọi
    trang khai cùng `total_count` = số phần tử đã đọc); thiếu trang / sai hình ⇒ None."""
    if not isinstance(trang, list) or not trang or not all(
            isinstance(t, dict) and isinstance(t.get(khoa), list) and type(t.get("total_count")) is int for t in trang):
        return None
    ra = [x for t in trang for x in t[khoa]]
    return ra if {t["total_count"] for t in trang} == {len(ra)} else None


def _doc_moc_du(v):
    try:
        return datetime.datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return None


def khung_cron_du(tao):
    """X8: mốc của cron GHIM (`phút giờ * * thứ`) gần nhất ≤ `tao` — khung danh nghĩa của lượt `schedule`."""
    phut, gio, _, _, thu = CRON_DOT_BIEN_DU.split()
    t = tao.replace(hour=int(gio), minute=int(phut), second=0, microsecond=0) - datetime.timedelta(days=(tao.weekday() - (int(thu) - 1)) % 7)
    return t if t <= tao else t - datetime.timedelta(days=7)


def _khung_du(tao):
    """F02: chuỗi khung của lượt `schedule`, hoặc None khi KHÔNG tính được (phép trừ ngày tràn miền `datetime`) hay KHÔNG biểu diễn
    được đúng dạng mốc (`%Y` của glibc không đệm năm < 1000; đây cũng là công thức bên tiêu dùng dùng để tính lại)."""
    try:
        s = khung_cron_du(tao).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OverflowError, ValueError):
        return None
    return s if re.fullmatch(_MOC_REST_DU, s) else None


def bo_kiem_hop_dong(thu_muc=None):
    """Hai bộ kiểm HÌNH (biên nhận, dấu job) dựng từ schema ĐÓNG BĂNG. Vắng `jsonschema` / không đọc được schema ⇒ None
    (KHÔNG ĐO ĐƯỢC ⇒ người gọi KHÔNG XANH)."""
    try:
        import jsonschema
        S = json.loads(pathlib.Path(thu_muc or THU_MUC_HOP_DONG, "bien_nhan_audit.v1.schema.json").read_text(encoding="utf-8"))
        return {"bien_nhan": jsonschema.Draft202012Validator(S),
                "dau_job": jsonschema.Draft202012Validator({"$schema": S["$schema"], "$ref": "#/$defs/dau_job_v1", "$defs": S["$defs"]})}
    except (ImportError, OSError, ValueError, KeyError, TypeError):
        return None


def thu_bien_nhan_audit(ra, rest, manh_tho, dau_tho, c, wf=None, hop_dong=None):
    """Ghi MỘT biên nhận `bien_nhan_audit.v1` vào `ra` rồi trả 0 (XANH: quan sát được VÀ xác nhận đủ X1–X8) hoặc 1 (KHÔNG XANH:
    chỉ định danh từ context + `ly_do`). `c` = context ĐÃ kiểm dạng (`doi_so_thu`). Mọi đầu vào còn lại là thứ THU ĐƯỢC: vắng,
    hỏng hay sai đều KHÔNG XANH, không ném. Mốc `run_created_at`/khung CHỈ lấy từ `run.created_at` của REST (không có ⇒ null)."""
    ld, rest, sha, rid, att, sk = [], pathlib.Path(rest), c["sha"], c["run_id"], c["run_attempt"], c["su_kien"]

    def can(dk, ly):
        if not dk: ld.append(ly)
        return bool(dk)
    V = bo_kiem_hop_dong(hop_dong)
    can(V is not None, "KHÔNG ĐO ĐƯỢC: không nạp được jsonschema hoặc schema đóng băng")
    def doc(ten):  # F01: MỘT bộ đọc cho cả bốn điểm REST; dấu lỗi `rest/<ten>.loi` có mặt ⇒ KHÔNG quan sát được, kể cả khi còn `.json`
        return None if os.path.lexists(rest / f"{ten}.loi") else _doc_json_du(rest / f"{ten}.json")
    run, jobs, arts = doc("run"), _gop_trang_du(doc("jobs"), "jobs"), _gop_trang_du(doc("artifacts"), "artifacts")
    run = run if isinstance(run, dict) else None
    for ten, x in (("run", run), ("jobs", jobs), ("artifacts", arts)):
        can(x is not None, f"X1: rest/{ten}.json vắng, hỏng, thiếu trang (total_count khác số phần tử đã đọc) hoặc kèm dấu lỗi rest/{ten}.loi")
    run = run or {}
    kho_r = run.get("repository") if isinstance(run.get("repository"), dict) else {}
    for ten, co, ctx in (("id", run.get("id"), rid), ("run_attempt", run.get("run_attempt"), att), ("head_sha", run.get("head_sha"), sha),
                         ("path", run.get("path"), _WF_DU_REL), ("event", run.get("event"), sk),
                         ("repository.full_name", kho_r.get("full_name"), c["kho"]), ("repository.id", kho_r.get("id"), c["kho_id"])):
        can(type(co) is type(ctx) and co == ctx, f"X1: run.{ten} {_gt_du(co)} khác context {ctx!r}")
    tao = run.get("created_at")
    tao = tao if isinstance(tao, str) and re.fullmatch(_MOC_REST_DU, tao) and _doc_moc_du(tao) else None
    can(tao is not None, "X1: run.created_at vắng hoặc sai dạng (mốc ghi null, không thay bằng giờ nào khác)")
    can(sk in ("schedule", "workflow_dispatch"), f"X8: sự kiện {sk!r} ngoài schedule/workflow_dispatch")
    can(sk != "schedule" or c["cron"] == CRON_DOT_BIEN_DU, f"X8: cron {c['cron']!r} khác chuỗi ghim {CRON_DOT_BIEN_DU!r}")
    co_khung = bool(tao) and sk == "schedule" and c["cron"] == CRON_DOT_BIEN_DU
    khung = _khung_du(_doc_moc_du(tao)) if co_khung else None
    can(khung is not None or not co_khung, "X8: khung danh nghĩa không tính được / không biểu diễn được từ run.created_at (ghi null, không bịa mốc)")
    try:
        E = job_ky_vong_du(wf or WF_DOT_BIEN_DU)
    except (OSError, ValueError, yaml.YAMLError) as e:
        E = []
        ld.append(f"X2: không lập được kiểm kê job từ tệp workflow tại checkout: {type(e).__name__}: {e}")
    ban = [j for j in jobs or [] if isinstance(j, dict) and isinstance(j.get("name"), str) and all(type(j.get(k)) is int and j[k] >= 1 for k in ("id", "run_attempt"))]
    can(len(ban) == len(jobs or []), "X1: có bản ghi job sai dạng (name/id/run_attempt)")
    cap, moi = [(j["name"], j["run_attempt"]) for j in ban], {}
    for j in ban:  # tên job -> bản ghi REST có run_attempt lớn nhất
        if j["name"] not in moi or j["run_attempt"] > moi[j["name"]]["run_attempt"]:
            moi[j["name"]] = j
    can(len(cap) == len(set(cap)), "X2: REST có hai bản ghi job cùng (tên, run_attempt)")
    can(bool(E) and set(moi) == set(E), f"X2: tập job REST khác kiểm kê lập từ workflow: thiếu {sorted(set(E) - set(moi))}, thừa {sorted(set(moi) - set(E))}")
    chi_so = {t: int(m[1]) for t in E for m in [re.fullmatch(re.escape(JOB_MANH) + r" \((0|[1-9][0-9]*)\)", t)] if m}
    can(not E or (JOB_THU in E and JOB_GOP in E and bool(chi_so)), f"X2: kiểm kê thiếu job thu / job gom / job mảnh: {E}")
    khoa_E, k_E = {khoa_job_tu_ten(t) for t in E}, {str(k) for k in chi_so.values()}
    art = [a for a in arts or [] if isinstance(a, dict) and isinstance(a.get("name"), str) and type(a.get("id")) is int and a["id"] >= 1]
    can(len(art) == len(arts or []), "X1: có bản ghi artifact sai dạng (name/id)")
    ten_art = [a["name"] for a in art]
    can(len(ten_art) == len(set(ten_art)), f"X7: tên artifact trùng: {sorted({n for n in ten_art if ten_art.count(n) > 1})}")
    for n in ten_art:  # ba họ: dấu (khoá kỳ vọng), mảnh (chỉ số kỳ vọng), biên nhận của attempt TRƯỚC
        m = re.fullmatch(rf"(dau-job|{re.escape(JOB_MANH)}|{re.escape(JOB_THU)})-{rid}-([1-9][0-9]{{0,18}})(?:-(.+))?", n)
        can(bool(m) and int(m[2]) <= att and (m[3] in khoa_E if m[1] == "dau-job" else m[3] in k_E if m[1] == JOB_MANH else m[3] is None and int(m[2]) < att),
            f"X7: artifact tên ngoài ba họ (mảnh, dấu, biên nhận của attempt trước): {n!r}")

    def lay(ho, ten, tep, thu_muc):
        """Đúng MỘT bản ghi REST tên `ten`, `digest` đúng dạng, thư mục tải về có đúng một tệp `tep`. Trả (dòng artifact, bytes) hoặc (None, None)."""
        co = [a for a in art if a["name"] == ten]
        if not can(len(co) == 1, f"{ho}: cần đúng một artifact {ten!r} trong REST, thấy {len(co)}"):
            return None, None
        d = co[0].get("digest")
        if not can(isinstance(d, str) and bool(re.fullmatch(r"sha256:[0-9a-f]{64}", d)), f"X7: artifact {ten!r}: digest REST vắng/sai dạng: {_gt_du(d)}"):
            return None, None
        try:
            co_tep = sorted(x.name for x in pathlib.Path(thu_muc, ten).iterdir())
            nd = pathlib.Path(thu_muc, ten, tep).read_bytes() if co_tep == [tep] else None
        except (OSError, ValueError):  # F02-R2: tên job (từ YAML/REST) chứa NUL không thành đường dẫn được ⇒ ValueError, không phải OSError
            co_tep, nd = None, None
        if not can(nd is not None, f"{ho}: artifact {ten!r} tải về phải có đúng một tệp {tep!r}, thấy {co_tep}"):
            return None, None
        return {"id": co[0]["id"], "ten": ten, "digest": d, "sha256_noi_dung": hashlib.sha256(nd).hexdigest()}, nd
    hang, manh, cay, att_gop = [], [], set(), moi.get(JOB_GOP, {}).get("run_attempt")
    for t in E:
        j = moi.get(t)
        if j is None:
            continue
        khoa, tu = khoa_job_tu_ten(t), t == JOB_THU
        can(tu or j.get("conclusion") == "success", f"X3: job {t!r}: kết luận REST của attempt mới nhất là {_gt_du(j.get('conclusion'))}")
        can(j["run_attempt"] <= att, f"X6: job {t!r} attempt {j['run_attempt']} lớn hơn attempt của lượt {att}")
        if t in chi_so:
            can(type(att_gop) is int and j["run_attempt"] <= att_gop, f"X6: mảnh {chi_so[t]} attempt {j['run_attempt']} mới hơn job gom ({att_gop})")
            a, nd = lay("X5", f"{JOB_MANH}-{rid}-{j['run_attempt']}-{chi_so[t]}", f"manh-{chi_so[t]}.json", manh_tho)
            x = _doc_json_du(nd, tho=True) if a else None
            if a and can(isinstance(x, dict), f"X5: mảnh {chi_so[t]}: tệp không đọc được hoặc không phải object"):
                can(x.get("head") == sha, f"X5: mảnh {chi_so[t]}: head {_gt_du(x.get('head'))} khác SHA sự kiện")
                can(type(x.get("manh")) is int and x["manh"] == chi_so[t], f"X5: mảnh {chi_so[t]}: tệp khai manh {_gt_du(x.get('manh'))}")
                manh.append({"manh": chi_so[t], "khoa_job": khoa, "attempt_ben_san_xuat": j["run_attempt"], "head": x.get("head"), "artifact": a})
        a, nd = lay("X4", f"dau-job-{rid}-{j['run_attempt']}-{khoa}", "dau-job.json", dau_tho)
        dau = _doc_json_du(nd, tho=True) if a else None
        if not a or not can(V is not None and _hop_le_du(V["dau_job"], dau), f"X4: dấu job {khoa!r}: không đúng hình dau_job_v1"):
            continue
        can(dau["run_id"] == rid, f"X4: dấu job {khoa!r}: run_id nhúng {dau['run_id']} khác lượt {rid}")
        can(dau["run_attempt"] == j["run_attempt"], f"X4: dấu job {khoa!r}: run_attempt nhúng {dau['run_attempt']} khác attempt trong tên {j['run_attempt']}")
        can(dau["khoa_job"] == khoa, f"X4: dấu job {khoa!r}: khoa_job nhúng {dau['khoa_job']!r}")
        can(dau["su_kien_sha"] == sha, f"X4: dấu job {khoa!r}: su_kien_sha khác github.sha")
        can(dau["checkout_sha"] == sha, f"X4: dấu job {khoa!r}: checkout_sha khác github.sha")
        cay.add(dau["checkout_tree"])
        hang.append({"ten": t, "khoa": khoa, "job_id": j["id"], "run_attempt": j["run_attempt"], "started_at": j.get("started_at"), "checkout_sha": dau["checkout_sha"],
                     "checkout_tree": dau["checkout_tree"], "dau_job": a, "tu_than": tu, "ket_luan": None if tu else j.get("conclusion"),
                     "completed_at": None if tu else j.get("completed_at")})
    can(len(cay) <= 1, f"X4: checkout_tree lệch giữa các job: {sorted(cay)}")
    ws = c.get("workflow_sha") if isinstance(c.get("workflow_sha"), str) and re.fullmatch(r"[0-9a-f]{40}", c["workflow_sha"]) else None
    dd, nd = (doc("definition") if ws else None), None  # định danh definition: CHỈ từ github.workflow_sha + REST contents
    with contextlib.suppress(TypeError, KeyError, ValueError):
        nd = base64.b64decode(dd["content"]) if dd["path"] == _WF_DU_REL and isinstance(dd["sha"], str) else None
    if nd is not None and hashlib.sha1(b"blob %d\0" % len(nd) + nd).hexdigest() == dd["sha"]:
        dinh = {"trang_thai": "measured", "workflow_sha": ws, "blob_oid": dd["sha"], "sha256": hashlib.sha256(nd).hexdigest()}
    else:
        dinh = {"trang_thai": "not_measured", "workflow_sha": ws,
                "ly_do": "github.workflow_sha vắng hoặc không phải 40 hex" if ws is None else "không đọc được tệp workflow tại workflow_sha qua REST contents"}
    chung = {"schema": "bien_nhan_audit.v1", "kho": c["kho"], "kho_id": c["kho_id"], "workflow": {"duong_dan": _WF_DU_REL, "workflow_ref": c["workflow_ref"]},
             "luot": {"run_id": rid, "run_attempt": att}, "tao_luc": _iso(_gio_utc()),
             "cong_cu": {"duong_dan": ".claude/dev/ci_dang_ky_test.py", "sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}}
    n, b, bn = len(E) - 1, len(chi_so), None
    if not ld:
        bn = dict(chung, ok=True, su_kien=dict({"ten": sk, "sha": sha, "ref": c["ref"], "run_created_at": tao},
                                              **({"cron": c["cron"], "khung_danh_nghia_utc": khung} if sk == "schedule" else {})),
                  dinh_danh_definition=dinh, kiem_ke_job={"ky_vong": sorted(E), "thuc_co": sorted(moi)}, job=hang, manh=manh,
                  dau_hieu_duong={"job_truoc_success": f"{n}/{n}", "manh": f"{b}/{b}"})
        can(_hop_le_du(V["bien_nhan"], bn), "biên nhận xanh dựng ra KHÔNG hợp lệ theo schema (một trường thu được sai dạng)")
    if ld:
        bn = dict(chung, ok=False, ly_do=ld, su_kien={"ten": sk, "sha": sha, "ref": c["ref"], "cron": c["cron"] or None,
                                                      "khung_danh_nghia_utc": khung, "run_created_at": tao})
        if V is not None and not _hop_le_du(V["bien_nhan"], bn):  # F02: hình ĐỎ cũng kiểm trước khi ghi; mốc THU ĐƯỢC không qua schema ⇒ null
            ld.append("biên nhận không xanh dựng ra KHÔNG hợp lệ theo schema: hai mốc thu được ghi null")
            bn["su_kien"].update(khung_danh_nghia_utc=None, run_created_at=None)
    pathlib.Path(ra).write_bytes((json.dumps(bn, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    for x in ld: print("BIEN_NHAN_AUDIT: LỖI —", x)
    print("BIEN_NHAN_AUDIT: ĐỎ" if ld else f"BIEN_NHAN_AUDIT: ĐẠT job trước {n}/{n} · mảnh {b}/{b} · sha {sha} · run {rid}/{att} · job thu CHƯA XONG")
    return 1 if ld else 0


def doi_so_thu(d):
    """Ranh giới CONTEXT của lệnh thu: mọi giá trị workflow truyền qua đối số phải có mặt và đúng dạng; sai ⇒ ValueError (LỖI ĐỐI
    SỐ). `workflow_sha` KHÔNG thuộc danh sách bắt buộc (vắng ⇒ `not_measured`). `ref` BẮT BUỘC khác rỗng vì schema đòi `su_kien.ref`."""
    def lay(k, mau):
        v = d.get(k)
        if not isinstance(v, str) or not re.fullmatch(mau, v):
            raise ValueError(f"--{k.replace('_', '-')} thiếu hoặc sai dạng: {v!r}")
        v.encode("utf-8")  # F02: giá trị không mã hoá được (surrogate từ argv) ⇒ UnicodeEncodeError ⊂ ValueError ⇒ LỖI ĐỐI SỐ, không vỡ lúc ghi
        return v
    if any(d.get(k) for k in ("kiem_bien_nhan_du", "chon_ra", "ket_qua_manh", "chay", "mutant")):
        raise ValueError("--thu-bien-nhan-audit không kèm cờ của lệnh khác")
    for k in ("thu_bien_nhan_audit", "rest", "manh_tho", "dau_tho"): lay(k, r".+")
    kho, so = lay("kho", r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"), r"[1-9][0-9]{0,18}"
    return {"kho": kho, "kho_id": int(lay("kho_id", so)), "workflow_ref": lay("workflow_ref", re.escape(f"{kho}/{_WF_DU_REL}@") + r"\S+"),
            "su_kien": lay("su_kien", r"\S+"), "ref": lay("ref", r"\S+"), "cron": lay("cron", r".*"), "sha": lay("sha_su_kien", r"[0-9a-f]{40}"),
            "run_id": int(lay("run_id", so)), "run_attempt": int(lay("run_attempt", so)), "workflow_sha": d.get("workflow_sha")}


def lenh_thu_bien_nhan_audit(d, wf=None, hop_dong=None):
    """CLI `--thu-bien-nhan-audit RA …`: lỗi đối số ⇒ 2 và KHÔNG ghi biên nhận; đối số hợp lệ ⇒ LUÔN ghi một biên nhận rồi 0 / 1."""
    try:
        c = doi_so_thu(d)
    except ValueError as e:
        print("BIEN_NHAN_AUDIT: LỖI ĐỐI SỐ —", e)
        return 2
    return thu_bien_nhan_audit(d["thu_bien_nhan_audit"], d["rest"], d["manh_tho"], d["dau_tho"], c, wf, hop_dong)


# ══ wp1460 Nghiệm thu 1–4, 6, 7: ca của lệnh thu + chốt hình dạng, dưới dạng {tên: thunk} để đột biến gọi được TỪNG ca. ══
BAM_HOP_DONG = {"bien_nhan_audit.v1.schema.json": "844b5218b6f6844945f5c4c9440f09015d238fe09a60d64b3787c440787e4f46",
                "fixture.json": "ce8595739a1ab2f4a86c9c196255e5f91fb19a9f6d3865df6caa2d66f9970e6d",
                "LENH_KIEM_HOP_DONG": "d9c78e708e18a211b7d8c7309638ffd1c73200578cf3128f9f0fc4275430f24e"}
DAU_RA_LENH_KIEM = ("FIXTURE: 480/480 phep kiem dung ky vong · hinh 120 · ngu nghia 118 · tu vung 79 · doi tuong 163 · luat duoc phu 12/12\n"
                    "DOT BIEN: giet 249/249 · vi tu 57 · noi long schema 192\nTONG: DAT\n")
GH_GIA = r'''#!/usr/bin/env python3
"""`gh` giả GIỮ TRẠNG THÁI (wp1460 Nghiệm thu 4): trả lời theo ENDPOINT từ kho trạng thái, ghi nhật ký mọi lời gọi."""
import json, os, sys
d, a = os.environ["GH_GIA_KHO"], sys.argv[1:]
open(d + "/nhat-ky", "a", encoding="utf-8").write(json.dumps(a) + "\n")
x = json.load(open(d + "/trang-thai.json", encoding="utf-8")).get(a[-1])
if a[0] != "api" or x is None:
    sys.stderr.write("gh: HTTP 404\n"); sys.exit(1)
print(json.dumps((x["trang"] if "--paginate" in a and "--slurp" in a else x["trang"][0]) if "trang" in x else x["don"]))
'''


YAML_VO_1460 = (("RecursionError", b"[" * 512 + b"0" + b"]" * 512), ("KeyError", b"!!bool x"), ("IndexError", b'!!int ""'), ("AttributeError", b"!!timestamp x"),
                ("TypeError", b"!!timestamp {=: 1}"), ("OverflowError", b'!!float "1:' + b"59:" * 3000 + b'1"'))  # F02-R2: (lớp PyYAML ném, GIÁ TRỊ YAML gây ra nó)
KHE_1460 = sys.version_info < (3, 14)  # F02-R3: «khe» đo có ở 3.11.18/3.12.3/3.12.13/3.13.18; 3.14.6 KHÔNG có. wp1521 K3: KHÔNG còn là cổng — chỉ là lời khai theo phiên bản; cổng nay là PHÉP ĐO `do_khe_1460`
# K3: trạng thái thứ ba; KHONG_KHE chỉ thêm nền ĐÃ ĐO qua packet có review (1e).
class EpBoolBoQua1460(TypeError): pass
BO_QUA_1460 = type("BoQua1460", (), {"__bool__": lambda s: (_ for _ in ()).throw(EpBoolBoQua1460("BO_QUA_1460")), "__repr__": lambda s: "BO_QUA_1460"})()
KHONG_KHE_1460, SO_DO_SAU_1460, _KHE_DO, _DOC_1460 = frozenset(), 43, {}, pathlib.Path.read_bytes
_DUYET_1460, _LSTAT_1460 = os.walk, pathlib.Path.lstat  # điểm tiêm CỤC BỘ; không vá API thư viện
_LOI_KHE_1460 = {}  # ngoại lệ gốc, không đổi schema bốn trường của phép đo
V_CO_DINH_1460 = (".claude/dev/ci_dang_ky_test.py", ".github/workflows/ci.yml", "requirements.txt")
CON_1460 = ("import importlib.util as u, pathlib, sys\nsys.dont_write_bytecode = True\ns = u.spec_from_file_location('ci_dang_ky_con', sys.argv[1])\nM = u.module_from_spec(s)\n"
            "s.loader.exec_module(M)\nM.WF_DOT_BIEN_DU, M.CI_WORKFLOW, M.THU_MUC_HOP_DONG = map(pathlib.Path, sys.argv[2:5])\ntry:\n    k = M.ket_qua_ca_1460(sys.argv[5])\n"
            "    sys.exit(5 if k is M.BO_QUA_1460 else 0 if k else 1)\nexcept Exception as e:\n    print(type(e).__name__ + ': ' + str(e), file=sys.stderr)\n    sys.exit(3 if type(e).__name__ == sys.argv[6] else 4)\n")

def nen_1460():
    import importlib.metadata
    return (tuple(sys.version_info[:3]), importlib.metadata.version("jsonschema"))


def do_khe_1460(chi=None):
    """1b: phép đo DUY NHẤT của mỗi tiến trình — mỗi lượt quét `t` chạy MỘT lần (nhớ theo module), trả {t: {tran, dat_het, so_do_sau, loi}}. `chi` = các lượt cần (mặc định cả hai)."""
    if "quet" not in _KHE_DO: ca_wp1460(lambda t: False)  # dựng các lượt quét, không chạy ca nào
    chi = tuple(_KHE_DO["quet"] if chi is None else chi)
    for t in chi:
        if t not in _KHE_DO:
            _LOI_KHE_1460[t] = []  # chỉ lượt đo được nhớ mới ghi map; quét trực tiếp giữ lỗi trong list riêng
            try: _KHE_DO[t] = _KHE_DO["quet"][t](loi_goc=_LOI_KHE_1460[t])
            except Exception as e:
                _LOI_KHE_1460[t] = [e]
                _KHE_DO[t] = dict(tran=0, dat_het=False, so_do_sau=0, loi=type(e).__name__)
    return {t: _KHE_DO[t] for t in chi}


def nem_loi_1460(loi, chap_nhan=lambda e: False):
    """Ranh giới đo/phân hạng: chỉ ngoại lệ kỳ vọng được giữ lại; lỗi vô can ném NGUYÊN đối tượng."""
    for e in loi:
        if not chap_nhan(e): raise e


def quyet_khe_1460(r, ten=None):
    """Bảng 1c cho MỘT lượt quét, ưu tiên từ trên xuống. Trả True | False | BO_QUA_1460. Có `ten` ⇒ in lý do của mọi kết cục khác "CHAY"."""
    nen, bao = nen_1460(), (lambda s: print(f"{s} (nền {nen_1460()}, đo {r})") if ten else None)
    if r["loi"] is not None or r["so_do_sau"] != SO_DO_SAU_1460: return bao(f"ĐỎ {ten}: lượt quét ném hoặc chưa chạy hết dải độ sâu") or False
    if r["dat_het"] is not True: return bao(f"ĐỎ {ten}: có độ sâu mà lệnh thu không thoát 1 kèm biên nhận không xanh hợp lệ") or False
    if r["tran"] > 0: return (bao(f"ĐỎ {ten}: nền có trong KHONG_KHE_1460 mà phép đo CHẠM giới hạn đệ quy — gỡ khoá khỏi danh sách") or False) if nen in KHONG_KHE_1460 else True
    if nen not in KHONG_KHE_1460:
        return bao(f"ĐỎ {ten}: Python {'.'.join(map(str, nen[0]))} + jsonschema {nen[1]} KHÔNG chạm giới hạn đệ quy và chưa có trong KHONG_KHE_1460 — chạy `do_khe_1460()` trên "
                   "nền này, ghi đầu ra vào ops/specs/wp1521-r1/do/khe-<nền>.txt rồi thêm khoá qua một packet có review") or False
    return bao(f"BỎ QUA {ten}: nền có trong KHONG_KHE_1460 và phép đo không chạm giới hạn đệ quy") or BO_QUA_1460


def bo_qua_dot_bien_1460(env, kho, thu_muc, chay=subprocess.run, loi=None):
    """2a–2c: so byte V trên đĩa/GỐC theo đường từ vựng; mọi lỗi ⇒ chạy đủ, `loi` giữ ngoại lệ cho phân hạng."""
    sk, goc = env.get(BIEN_SU_KIEN) or "", env.get(BIEN_GOC) or ""
    if sk not in ("push", "pull_request") or not re.fullmatch(r"[0-9a-f]{40}", goc) or not goc.strip("0"): return None
    def git(*a):
        r = chay(["git", *a], cwd=kho, capture_output=True)
        if r.returncode: raise OSError(f"git {a[0]}: mã thoát {r.returncode}")
        return r.stdout
    try:
        git("cat-file", "-e", goc + "^{commit}")
        k = pathlib.Path(os.path.abspath(kho))
        def duong(p):  # đường từ vựng của bên đọc; lstat mọi thành phần, không nuốt lỗi stat
            r = pathlib.Path(os.path.relpath(p, k))
            if ".." in (*pathlib.Path(kho).parts, *pathlib.Path(p).parts, *r.parts): raise ValueError("đường ra ngoài kho")
            if any(stat.S_ISLNK(_LSTAT_1460(q).st_mode) for q in (p, *p.parents)): raise OSError("symlink")
            return r.as_posix()
        tm = duong(pathlib.Path(thu_muc))
        def loi_duyet(e): raise e
        tren_dia = set()
        for d, ds, fs in _DUYET_1460(k / tm, onerror=loi_duyet):
            for n in ds: duong(pathlib.Path(d, n))
            tren_dia.update(pathlib.Path(d, n).relative_to(k).as_posix() for n in fs)
        vung = set(V_CO_DINH_1460) | {tm}
        cha = {p.as_posix() for x in vung for p in pathlib.Path(x).parents if p.as_posix() != "."}
        tai_goc = set()
        for dong in git("--literal-pathspecs", "ls-tree", "-r", "-z", goc, "--", *sorted(vung | cha)).decode("utf-8", "surrogateescape").split("\0"):
            if not dong: continue
            meta, x = dong.split("\t", 1)
            if x in vung | cha or x.startswith(tm + "/"):
                if meta.split()[0] not in ("100644", "100755"): return None
                if x.startswith(tm + "/"): tai_goc.add(x)
        V = set(V_CO_DINH_1460) | tren_dia | tai_goc
        khac = [x for x in sorted(V) if _DOC_1460(k / duong(k / x)) != git("cat-file", "blob", f"{goc}:{x}")]  # vắng ở một phía ⇒ một trong hai phép đọc ném ⇒ chạy đủ
    except Exception as e:  # fail-close, giữ nguyên lỗi để phân hạng không cấp tín dụng giả
        if loi is not None: loi.append(e)
        return None
    return None if khac else (len(V), goc)


BOOT_LF_1460 = 'import sys, runpy; sys.stdout.reconfigure(newline="\\n"); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")'

def ca_lenh_kiem_1460(env=None, kho=None, thu_muc=None, py=(sys.executable,), chay=subprocess.run, som=False, loi=None, popen=subprocess.Popen):
    """2c: fixture so dòng đầu/cuối; dot-bien so trọn hằng hoặc BỎ QUA. `som` khởi động sớm đúng một lần."""
    tm, dong, nho = pathlib.Path(thu_muc or THU_MUC_HOP_DONG), DAU_RA_LENH_KIEM.splitlines(keepends=True), {}
    def mo(db):  # tiến trình con, tệp NGOÀI kho như đặc tả wp1460 viết
        t = pathlib.Path(tempfile.mkdtemp(prefix="wp1460-lenh-kiem-"), "lenh_kiem_hop_dong.py")
        t.write_bytes(LENH_KIEM_HOP_DONG.encode("utf-8"))
        return t, popen([*py, "-B", "-c", BOOT_LF_1460, str(t), str(tm)] + ["--dot-bien"] * db, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
    def dat(tp, mong):
        ra = tp[1].communicate(timeout=3600)[0]
        shutil.rmtree(tp[0].parent)
        return tp[1].returncode == 0 and ra == mong.encode("utf-8")
    def quyet():
        if "bq" not in nho:
            nho["bq"] = bo_qua_dot_bien_1460(os.environ if env is None else env, ROOT if kho is None else kho, tm, chay, loi)
            nho["lk"] = mo(True) if som and nho["bq"] is None else None  # chạy song song với các ca khác, CHỈ khi sẽ chạy đủ
        return nho["bq"]
    def dot_bien():
        if quyet() is None:
            return dat(nho["lk"] or mo(True), DAU_RA_LENH_KIEM)
        print(f"BỎ QUA wp1460-hop-dong-lenh-kiem-dot-bien: {nho['bq'][0]} tệp đầu vào trùng byte GỐC {nho['bq'][1][:7]}")
        return BO_QUA_1460
    if som: quyet()
    return {"wp1460-hop-dong-lenh-kiem-fixture": lambda: dat(mo(False), dong[0] + dong[-1]), "wp1460-hop-dong-lenh-kiem-dot-bien": dot_bien}


def tong_hop_wp1460(them, chi=None, bang=None):
    """1d/1f: ca BỎ QUA không vào tử/mẫu; lọc mutant và nền theo ca đích, in từng dòng và tổng số bỏ qua."""
    kq = ca_wp1460(chi)
    bo = [t for t, ok in kq.items() if ok is BO_QUA_1460]
    for t, ok in kq.items():
        if ok is not BO_QUA_1460: them(t, ok)
    bang = list(DOT_BIEN_WP1460 if bang is None else bang)
    chay = [m for m in bang if m[2] not in bo]
    for m in bang:
        if m[2] in bo: print(f"BỎ QUA {m[0]}: ca đích {m[2]} bỏ qua")
    db = dot_bien_wp1460(chay)
    for t, _ca, mong, hang in db:
        them(f"wp1460-dot-bien-{t}", hang.split(" ")[0] == mong)
    nen = dot_bien_wp1460([("nen", (), ca, "SONG") for ca in sorted({m[2] for m in chay if m[3] == "GIET"})])
    them("wp1460-dot-bien-nen-moi-ca-dich-dat-tren-ban-sao-khong-doi", bool(nen) and all(h == "SONG" for *_, h in nen))
    for t, ca, mong, hang in db + nen:
        if hang.split(" ")[0] != mong: print(f"ĐỘT BIẾN wp1460 {t} → {ca}: mong {mong}, đo {hang}")
    giet = [x for x in db if x[2] == "GIET"]
    print(f"ĐỘT BIẾN wp1460: giết đúng lý do {sum(x[3] == 'GIET' for x in giet)}/{len(giet)} · tự kiểm phân hạng {sum(x[3].split(' ')[0] == x[2] for x in db if x[2] != 'GIET')}/{len(db) - len(giet)}"
          f" · nền {sum(h == 'SONG' for *_, h in nen)}/{len(nen)} ca đích đạt trên bản sao không đổi" + f" · bỏ qua {len(bo)}" * bool(bo))


class TinHieuChotCa(AssertionError):
    """Nghiệm thu 7: tín hiệu RIÊNG «ca đích ĐỎ», `args == (tên ca,)`. Chỉ `chay_ca_dich` dựng nó. Ca tự kiểm và ranh giới
    phân hạng phải ném nguyên ngoại lệ ngoài kỳ vọng, không đổi lỗi vô can (AttributeError, KeyError…) thành tín hiệu này."""


def ket_qua_ca_1460(ten):
    k = ca_wp1460(ten)[ten]
    if "quet-bien-de-quy-" in ten:
        t = ten.split("quet-bien-de-quy-")[1]
        loi = _LOI_KHE_1460.get(t, [])
        if not loi and _KHE_DO[t]["loi"] is not None: loi = [RuntimeError(f"lỗi vô can: {_KHE_DO[t]['loi']}")]
        nem_loi_1460(loi, lambda e: ten.startswith("wp1460-con-khong-vo-") and type(e) is RecursionError)
    return k


def chay_ca_dich(ten):
    k = ket_qua_ca_1460(ten)
    if k is BO_QUA_1460: raise RuntimeError(f"ca đích bị bỏ qua: {ten}")
    if not k: raise TinHieuChotCa(ten)


def _yaml_1460():
    if "yaml" not in _NHO_1460:
        _NHO_1460["yaml"] = (yaml.safe_load(WF_DOT_BIEN_DU.read_text(encoding="utf-8")), yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8")))
    return _NHO_1460["yaml"]


def _lenh_kiem_1460():
    """Không gian tên của khối «Lệnh kiểm» (chép NGUYÊN BYTE từ đặc tả, ghim băm): cho `tieu_dung` và `bo_kiem` của bên tiêu dùng."""
    if "lk" not in _NHO_1460:
        ns = {"__name__": "lenh_kiem_wp1460"}
        exec(compile(LENH_KIEM_HOP_DONG, "<lenh kiem wp1460>", "exec"), ns)
        _NHO_1460["lk"] = ns
    return _NHO_1460["lk"]


def _buoc_chay(steps, hong):
    """Nghiệm thu 4: chỉ số các bước CHẠY khi các bước trong `hong` thất bại, theo `if` đọc từ CHÍNH YAML (không `if` ⇒ chỉ chạy
    khi mọi bước trước thành công; `always()` ⇒ luôn chạy; biểu thức khác ⇒ ValueError: không mô phỏng được)."""
    chay, tot = [], True
    for i, b in enumerate(steps):
        if b.get("if") not in (None, "always()"):
            raise ValueError(f"bước {i}: if {b.get('if')!r}")
        if tot or b.get("if") == "always()":
            chay.append(i)
            tot = tot and i not in hong
    return chay


# wp1521: ca cô lập; spy chỉ thay lệnh kiểm/runner, quyết định/tổng hợp/Git/bytes là mã thật.
K3_1521 = ("co-khe", "khong-khe", "bo-hai", "rc-sai", "schema-sai", "khai-sai", "bo-dau", "bo-xanh", "nem", "thieu", "con-ma5", "cha-ma5", "do-mot-lan", "quet-nem", "do-nem", "cache-ban-sao", "dich-bo", "bool-bo", "do-iterator", "do-dich", "do-boc", "hainguon", "hang-dung", "hang-sai", "hang-ngoai", "hang-dau", "hang-dai", "json-ngoai")
K5_1521 = ("ngoai", "push", "ma", "hop-dong", "ci", "requirements", "them", "xoa", "thu-muc-khac", "rename-merge", "nong",
           "criss-0", "criss-1", "criss-trung", "vang", "schedule", "workflow_dispatch", "su-kien-la", "goc-0", "goc-ngan", "goc-hoa", "goc-tree",
           "git-rc", "git-nem", "ls-tree-rc", "doc-loi", "duyet-loi", "fixture-byte", "fixture-crlf", "fixture-rc", "full-byte", "full-rc", "som-bo", "som-du", "working-tree", "tep-thanh-thu-muc", "literal", "duong-cha", "duong-ngoai", "kho-cha", "stat-loi", "lf-fixture", "lf-full", "lf-byte") + tuple("symlink-" + str(i) for i in range(16)) + tuple("goc-mode-" + str(i) for i in range(13)) + ("goc-mode-160000", "goc-mode-040000", "goc-mode-100600", "goc-executable", "tmp-symlink-ngoai", "tmp-symlink-push", "symlink-thieu-api", "symlink-thieu-nen", "symlink-thieu-quyen", "symlink-thieu-transport", "unsafe-duyet-loi", "unsafe-stat-loi")
K5_1521 += ("loi-link-treo", "ten-fixture-windows", "doc-thu-muc-khong-tiem") + tuple("doc-thu-muc-" + t for t in ("windows", "posix", "windows-duong-khac", "posix-duong-khac", "errno-khac", "oserror"))


def ca_wp1521():
    return {f"wp1521-{k}-{t}": lambda k=k, t=t: con_1521(k, t) for k, ds in (("k3", K3_1521), ("k5", K5_1521)) for t in ds} | {"wp1521-" + n: lambda n=n, sua=sua, ca=ca: ca_loi_1521(n, sua, ca) for n, sua, ca in LOI_VO_CAN_1521 + META_VO_CAN_1521}


def dung_hang_1521(hang, dung, sai=("GIET", "SONG")):
    """Một chốt chung cho mọi ca meta: chỉ sai ĐÚNG lý do mới đỏ; hạng khác phải giữ nguyên trong ngoại lệ."""
    if dung(hang): return True
    if hang in sai: return False
    raise RuntimeError(f"phân hạng ngoài kỳ vọng: {hang}")


def ca_loi_1521(n, sua, ca):
    dau = "vo can " + hashlib.sha256(n.encode()).hexdigest()[:12]
    sua = tuple((cu, moi.replace("vo can", dau)) for cu, moi in sua)
    hang = dot_bien_wp1460([(n, sua, ca, "TIN_DUNG_GIA")])[0][3]
    return dung_hang_1521(hang, lambda h: h.startswith("TIN_DUNG_GIA (") and dau in h)


def con_1521(k, t):
    dau = CON_1460.split("try:")[0]
    # Ép cổng phiên bản cũ False TRƯỚC nạp bảng mutant, chỉ ở tiến trình ca K3.
    if k == "k3":
        dau = dau.replace("s.loader.exec_module(M)", "exec(compile(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').replace('= sys.version_info < (3, 14)', '= False'), sys.argv[1], 'exec'), M.__dict__)")
    r = subprocess.run([sys.executable, "-B", "-c", dau + f"import json\nprint(json.dumps(M.thu_{k}_1521(sys.argv[5])))", str(pathlib.Path(__file__).resolve()),
                        str(WF_DOT_BIEN_DU), str(CI_WORKFLOW), str(THU_MUC_HOP_DONG), t], capture_output=True, timeout=1200 if t == "lf-full" else 300)
    if r.returncode:
        err = r.stderr.decode("utf-8", "replace")
        bao = "ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink" if "ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink" in err else ""
        raise RuntimeError(f"ca {k}/{t}: {r.returncode}: {bao} {err[-120:]}")
    kq = json.loads(r.stdout)
    if type(kq) is not bool: raise RuntimeError(f"kết quả ca {k}/{t} ngoài bool: {kq!r}")
    if not kq and r.stderr: print(r.stderr.decode("utf-8", "replace").rstrip(), file=sys.stderr)
    return kq


@contextlib.contextmanager
def va_api_1521(obj, ten, moi):
    """Spy chỉ sống quanh lời gọi đang thử; luôn trả API trước khi dọn fixture ngoài."""
    doc, ghi = (dict.__getitem__, dict.__setitem__) if isinstance(obj, dict) else (getattr, setattr)
    cu = doc(obj, ten)
    ghi(obj, ten, moi)
    try: yield
    finally: ghi(obj, ten, cu)


def thu_k3_1521(t):
    global do_khe_1460, KHONG_KHE_1460
    a, b = "dau-job", "bien-nhan-xanh"
    if t.startswith("hang-"):
        hang = "TIN_DUNG_GIA (NameError: vo can khac)"
        mong = {"hang-dung": True, "hang-sai": False}.get(t, "raise")
        if t == "hang-sai": hang = "GIET"
        if t == "hang-dai":
            e = KeyError("x" * 220 + " vo can dai")
            hang = phan_hang_dot_bien(lambda _: (_ for _ in ()).throw(e), "ca", TinHieuChotCa)
            return dung_hang_1521(hang, lambda h: h == f"TIN_DUNG_GIA (KeyError: {e})", (f"TIN_DUNG_GIA (KeyError: {e})"[:200],))
        try:
            if t == "hang-dau":
                globals()["dot_bien_wp1460"] = lambda ms: [("n", "ca", "TIN_DUNG_GIA", hang)]
                r = ca_loi_1521("khac", (), "ca")
            else: r = dung_hang_1521(hang, lambda h: t == "hang-dung")
        except RuntimeError as e:
            nem_loi_1460([e], lambda x: type(x) is RuntimeError and x.args == (f"phân hạng ngoài kỳ vọng: {hang}",))
            return mong == "raise"
        return r is mong
    if t == "json-ngoai":
        with va_api_1521(subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess(a, 0, b"null", b"")):
            try: con_1521("k3", "json")
            except RuntimeError as e:
                nem_loi_1460([e], lambda x: type(x) is RuntimeError and x.args == ("kết quả ca k3/json ngoài bool: None",))
                return True
            return False
    if t == "hainguon":
        ca_wp1460(lambda _: False)
        quet, e = _KHE_DO["quet"][a], RecursionError("hainguon riêng")
        _KHE_DO["quet"][a] = lambda **kw: quet(lambda thu, w: (_ for _ in ()).throw(e), **kw)
        r = do_khe_1460([a])[a]
        nem_loi_1460(_LOI_KHE_1460.get(a, ()), lambda x: x is e)
        ca = "wp1460-con-khong-vo-thu-quet-bien-de-quy-" + a
        with contextlib.redirect_stdout(io.StringIO()):
            truoc = phan_hang_dot_bien(chay_ca_dich, ca, TinHieuChotCa)
            quet()  # lượt trực tiếp lành không được thay ngoại lệ của bản ghi đã nhớ
            sau = phan_hang_dot_bien(chay_ca_dich, ca, TinHieuChotCa)
        return all([dung_hang_1521(h, lambda h: h == "GIET", ("SONG", "TIN_DUNG_GIA (RuntimeError: lỗi vô can: RecursionError)")) for h in (truoc, sau)]) and r == dict(tran=0, dat_het=True, so_do_sau=0, loi="RecursionError")
    if t == "bool-bo":
        try: bool(BO_QUA_1460)
        except EpBoolBoQua1460 as e:
            nem_loi_1460([e], lambda x: type(x) is EpBoolBoQua1460 and x.args == ("BO_QUA_1460",))
            return True
        return False
    if t == "dich-bo":
        globals()["ca_wp1460"] = lambda ten: {ten: BO_QUA_1460}
        return dung_hang_1521(phan_hang_dot_bien(chay_ca_dich, "bo", TinHieuChotCa),
            lambda h: h == "TIN_DUNG_GIA (RuntimeError: ca đích bị bỏ qua: bo)", ("GIET", "SONG", "TIN_DUNG_GIA (EpBoolBoQua1460: BO_QUA_1460)"))
    if t == "cache-ban-sao":
        _KHE_DO[a] = dict(tran=0, dat_het=True, so_do_sau=43, loi=None)
        _LOI_KHE_1460[a] = [ValueError("chỉ thuộc module nguồn")]
        with tempfile.TemporaryDirectory(prefix="wp1521-cache-") as td:
            m = nap_ban_sao(pathlib.Path(__file__).read_text(encoding="utf-8"), td, "cache")
            return m._KHE_DO == {} and m._KHE_DO is not _KHE_DO and m._LOI_KHE_1460 == {} and m._LOI_KHE_1460 is not _LOI_KHE_1460
    if t == "do-nem":
        e = ValueError("do")
        _KHE_DO["quet"] = {a: lambda **kw: (_ for _ in ()).throw(e)}
        r = do_khe_1460()[a]
        nem_loi_1460(_LOI_KHE_1460.get(a, ()), lambda x: x is e)  # do-nem
        return _LOI_KHE_1460.get(a) == [e] and r == dict(tran=0, dat_het=False, so_do_sau=0, loi="ValueError")
    if t in ("do-mot-lan", "quet-nem", "do-iterator", "do-dich", "do-boc"):
        if t == "quet-nem":
            import jsonschema
            ca_wp1460(lambda _: False)
            cu, e, loi = jsonschema.Draft202012Validator.is_valid, ValueError("do"), []
            r = _KHE_DO["quet"][a](lambda thu, w: (_ for _ in ()).throw(e), loi_goc=loi)
            nem_loi_1460(loi, lambda x: x is e)  # quet-nem
            return loi == [e] and r["loi"] == "ValueError" and r["so_do_sau"] == 0 and jsonschema.Draft202012Validator.is_valid is cu
        goi, dat = [], dict(tran=1, dat_het=True, so_do_sau=43, loi=None)
        if t in ("do-dich", "do-boc"):
            do_khe_1460, KHONG_KHE_1460 = Mock(return_value={a: dat, b: dat}), frozenset()
            ten = "wp1460-" + ("con-khong-vo-" if t == "do-boc" else "") + "thu-quet-bien-de-quy-" + a
            run = subprocess.run
            with va_api_1521(subprocess, "run", lambda argv, **kw: subprocess.CompletedProcess(argv, 0) if CON_1460 in argv else run(argv, **kw)):
                return ca_wp1460(ten)[ten] is True and do_khe_1460.call_args_list == [call([a])]
        _KHE_DO["quet"] = {x: lambda x=x, **kw: goi.append(x) or dat.copy() for x in (a, b)}
        return do_khe_1460(iter((a, b)) if t == "do-iterator" else None) == do_khe_1460() and sorted(goi) == [b, a]
    if t in ("con-ma5", "cha-ma5"):
        cmd = CON_1460.replace("try:", "M.ca_wp1460 = lambda t: {t: M.BO_QUA_1460}\ntry:")
        r = subprocess.run([sys.executable, "-B", "-c", cmd, __file__, str(WF_DOT_BIEN_DU), str(CI_WORKFLOW), str(THU_MUC_HOP_DONG), "ca", "RecursionError"], capture_output=True)
        if r.returncode not in (0, 5): raise RuntimeError(f"CON_1460 tự kiểm: mã thoát {r.returncode}: {r.stderr!r}")
        if t == "con-ma5": return r.returncode == 5
        if r.returncode != 5: return False
        run = subprocess.run
        with va_api_1521(subprocess, "run", lambda argv, **kw: subprocess.CompletedProcess(argv, 5) if CON_1460 in argv else run(argv, **kw)):
            return ca_wp1460("wp1460-con-khong-vo-thu-am-x1-rest-la-rac")["wp1460-con-khong-vo-thu-am-x1-rest-la-rac"] is False
    co = t in ("bo-hai", "rc-sai", "schema-sai", "khai-sai", "bo-dau", "bo-xanh", "nem", "thieu")
    d = {x: dict(tran=int(t in ("co-khe", "khai-sai") or (t == "bo-dau" and x == b) or (t == "bo-xanh" and x == a)), dat_het=True, so_do_sau=43, loi=None) for x in (a, b)}
    if t in ("rc-sai", "schema-sai"):
        ca_wp1460(lambda _: False)
        # Q6: đo THẬT hai kiểu sai trước khi đưa tran=0 vào chuỗi.
        for x in (a, b):
            loi = []
            d[x] = _KHE_DO["quet"][x](lambda thu, w: (0, thu(w)[1], "") if t == "rc-sai" else (1, {}, ""), loi_goc=loi)
            nem_loi_1460(loi)  # rc/schema
            if d[x]["dat_het"] or d[x]["so_do_sau"] != 43 or d[x]["loi"] is not None: return False
            d[x]["tran"] = 0
    if t == "nem": d[a]["loi"] = "ValueError"
    if t == "thieu": d[a]["so_do_sau"] = 42
    do_khe_1460 = lambda chi=None: d
    KHONG_KHE_1460 = frozenset([nen_1460()] if co else [])
    bo = {a, b} if t == "bo-hai" else {a} if t == "bo-dau" else {b} if t in ("bo-xanh", "nem", "thieu") else set()
    ca = {f"wp1460-{p}thu-quet-bien-de-quy-{x}": x for p in ("", "con-khong-vo-") for x in (a, b)}
    doi_chung = "wp1460-them-job-thu-nam-do"
    ca[doi_chung] = "doi-chung"
    bang = [m for m in DOT_BIEN_WP1460 if "quet-bien-de-quy" in m[2] or m[0] == "m6-dung-bon-job"]
    ten = {"f02r3-dau-job-is-valid-khong-chot": a, "f02r3-quet-khong-cham-gioi-han-thi-ca-do": a, "f02r3-bien-nhan-xanh-is-valid-khong-chot": b}
    ten["m6-dung-bon-job"] = "doi-chung"
    goi, boc, kq, out = [], [], {}, io.StringIO()
    def db(ms):
        goi.append([m[2] for m in ms])
        return [(n, c, h, h) for n, _, c, h in ms]
    globals()["dot_bien_wp1460"] = db
    run = subprocess.run
    def chay(argv, **kw):
        if CON_1460 in argv: return boc.append(argv[-2]) or subprocess.CompletedProcess(argv, 0)
        return run(argv, **kw)
    try:
        with va_api_1521(subprocess, "run", chay):
            with contextlib.redirect_stdout(out): tong_hop_wp1460(lambda n, ok: kq.update({n: ok}), lambda n: n in ca, bang)
    except EpBoolBoQua1460 as e:
        nem_loi_1460([e], lambda x: type(x) is EpBoolBoQua1460 and x.args == ("BO_QUA_1460",))
        return False  # chỉ lỗi ép CHÍNH sentinel, không nuốt lỗi cùng lớp nhưng khác dấu
    dong = out.getvalue().splitlines()
    mong = {n: t == "co-khe" or n == doi_chung for n, x in ca.items() if x not in bo}
    mong.update({"wp1460-dot-bien-" + n: True for n, x in ten.items() if x not in bo})
    mong["wp1460-dot-bien-nen-moi-ca-dich-dat-tren-ban-sao-khong-doi"] = True
    ca_bo = {n for n, x in ca.items() if x in bo}
    db_bo = {n for n, x in ten.items() if x in bo}
    skip = [x for x in dong if x.startswith("BỎ QUA ")]
    con = sorted({m[2] for m in bang if ten[m[0]] not in bo})
    n = 4 - len(db_bo)
    return (kq == mong and len(skip) == len(ca_bo) + len(db_bo) and {x.split(":")[0][7:] for x in skip} == ca_bo | db_bo
            and goi == [[m[2] for m in bang if ten[m[0]] not in bo], con] and boc == (["wp1460-thu-quet-bien-de-quy-" + x for x in (a, b)] if t == "co-khe" else [])
            and dong[-1] == f"ĐỘT BIẾN wp1460: giết đúng lý do {n}/{n} · tự kiểm phân hạng 0/0 · nền {len(con)}/{len(con)} ca đích đạt trên bản sao không đổi" + (f" · bỏ qua {len(ca_bo)}" if ca_bo else "")
            and (t != "khong-khe" or (f"Python {'.'.join(map(str, nen_1460()[0]))} + jsonschema {nen_1460()[1]}" in out.getvalue() and "packet có review" in out.getvalue())))


def tao_symlink_1521(p, dich, thu_muc=False):
    """Fixture cần symlink THẬT. Thiếu API/nền/quyền ⇒ ĐỎ có chẩn đoán, không bỏ qua hay coi là đạt."""
    try:
        tao = getattr(p, "symlink_to", None)
        if tao is None: raise NotImplementedError("Path.symlink_to không có")
        tao(dich, target_is_directory=thu_muc)
    except (OSError, NotImplementedError):
        print("ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink", file=sys.stderr)
        raise


class TenFixtureWindows1521(ValueError):
    """args = (đường tương đối, thành phần sai). Chỉ tín hiệu này làm ca kiểm tên đỏ."""


def thanh_phan_sai_k5_1521(p, literal_posix=False):
    """Đường Git dùng / trên cả hai nền. Chỉ ca literal POSIX dùng pathspec có dấu : ở gốc."""
    for i, x in enumerate(p.split("/")):
        if x in (".", "..") or (literal_posix and i == 0 and x == ":(literal)hop_dong"):
            continue
        goc = x.partition(".")[0].rstrip(" ")
        if (not x or x.endswith((" ", ".")) or any(c in '<>:"|?*\\' or ord(c) < 32 for c in x)
                or re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]", goc, re.I | re.ASCII)):
            return x
    return None


def ten_duong_k5_1521(p, literal_posix=False):
    x = thanh_phan_sai_k5_1521(p, literal_posix)
    if x is not None: raise TenFixtureWindows1521(p, x)
    return p


def bang_duong_k5_1521(t, windows, tm="ops/specs/wp1460-r1/hop_dong"):
    """Một bảng đường tương đối cho cả kiểm tĩnh và fixture thật; gốc thư mục tạm do OS cấp."""
    if t == "thu-muc-khac": tm = "ops/specs/khac/hop_dong"
    if t == "literal": tm = "hop_dong[xy]" if windows else ":(literal)hop_dong"
    hd, nhanh = tm + "/f.json", tm + "/nhanh"
    co_dinh = (".claude/dev/ci_dang_ky_test.py", ".github/workflows/ci.yml", "requirements.txt")
    cha_hd = ("ops/specs/wp1460-r1", "ops/specs", "ops")
    cha_co_dinh = (".claude", ".claude/dev", ".github", ".github/workflows")
    goc_mode = (hd, *co_dinh, nhanh, tm, *cha_hd, *cha_co_dinh)
    symlink = (tm, *cha_hd, nhanh, hd, *co_dinh, *cha_co_dinh, ".", ".", tm + "/treo")
    ds = {x: x for x in ("alias", "dich", "kho", "ngoai", "nong", "nhanh", "..", "hop_dong", "f", "khac.json", "crlf.py", "spy.py", "argv")}
    ds.update(tm=tm, hd=hd, nhanh_tm=nhanh, ma=co_dinh[0], ci=co_dinh[1], requirements=co_dinh[2], moi=tm + "/moi",
              doi_ten=tm + "/renamed.json", treo=tm + "/treo", tm_cha=tm + "/../hop_dong", hd_goc="ops/specs/wp1460-r1/hop_dong/f.json")
    ds.update((f"goc-mode-{i}", x) for i, x in enumerate(goc_mode))
    ds.update((f"symlink-{i}", x) for i, x in enumerate(symlink))
    return ds


def duong_fixture_k5_1521(t, windows, tm="ops/specs/wp1460-r1/hop_dong"):
    ds = bang_duong_k5_1521(t, windows, tm)
    return {k: ten_duong_k5_1521(x, t == "literal" and not windows) for k, x in ds.items()}


def bao_ten_sai_k5_1521(p, x, noi="Windows"):
    print(f"K5 {noi}: invalid component {x!a} in {p!a}", file=sys.stderr)
    return False


def ten_fixture_windows_1521():
    for t in K5_1521:
        for p in bang_duong_k5_1521(t, windows=True).values():
            x = thanh_phan_sai_k5_1521(p)
            if x is not None: return bao_ten_sai_k5_1521(p, x)
    literal = ":(literal)hop_dong"
    try: ten_duong_k5_1521(literal, literal_posix=True)
    except TenFixtureWindows1521 as e:
        if type(e) is not TenFixtureWindows1521 or e.args != (literal, literal): raise
        return bao_ten_sai_k5_1521(*e.args)
    if duong_fixture_k5_1521("literal", windows=False)["tm"] != literal: return False
    cam = ("", literal, "CON", "prn.TxT", "Aux .a", "nul", "COM0", "Lpt9.log", "com¹", "LPT².x", "COM³", "CONIN$", "conout$.txt",
           "cuoi ", "cuoi.", *("a" + c + "b" for c in '<>:"|?*\\'), *("a" + chr(i) + "b" for i in range(32)))
    thu = [(lambda p=p: duong_fixture_k5_1521("ngoai", windows=True, tm=p), p, x) for x in cam for p in (f"cha/{x}/tep",)]
    thu += [(lambda windows=windows: duong_fixture_k5_1521("ngoai", windows, tm=literal), literal, literal)
            for windows in (True, False)]
    con = f"cha/{literal}/tep"
    thu.append((lambda: ten_duong_k5_1521(con, literal_posix=True), con, literal))
    for chay, p, x in thu:
        try: chay()
        except TenFixtureWindows1521 as e:
            if type(e) is not TenFixtureWindows1521 or e.args != (p, x): raise
        else:
            print(f"K5 Windows: accepted {x!a} in {p!a}", file=sys.stderr)
            return False
    for p in ("dung/.github", "CONifer", "com10", "lpt9x.txt", "./nhanh/../hop_dong", "hop_dong[xy]"):
        try: ten_duong_k5_1521(p)
        except TenFixtureWindows1521 as e:
            if type(e) is not TenFixtureWindows1521 or e.args not in ((p, "."), (p, "..")): raise
            return bao_ten_sai_k5_1521(*e.args)
    return True


def thu_k5_1521(t, thu_loi_link=False):
    global _DOC_1460, _DUYET_1460, _LSTAT_1460
    if t == "loi-link-treo": return thu_k5_1521("symlink-15", thu_loi_link=True)
    if t == "ten-fixture-windows": return ten_fixture_windows_1521()
    duong = duong_fixture_k5_1521(t, windows=os.name == "nt")
    if t == "doc-thu-muc-khong-tiem":
        doc = _DOC_1460
        def doc_nen(p):
            if p.name == pathlib.PurePosixPath(duong["hd"]).name and p.is_dir(): raise IsADirectoryError(errno.EISDIR, "doc thu muc nen", str(p))
            return doc(p)
        with va_api_1521(globals(), "_DOC_1460", doc_nen):
            return thu_k5_1521("tep-thanh-thu-muc") and not thu_k5_1521("doc-thu-muc-posix-khong-tiem")
    if t.startswith("doc-thu-muc-"):
        # Chạy SAU con_1521 nạp module: tiêm đúng lần đọc thư mục f.json, kể cả trên Linux.
        loai, doc, da_nem = t.removeprefix("doc-thu-muc-"), _DOC_1460, []
        def doc_thu_muc(p):
            if loai == "posix-khong-tiem" or p.name != pathlib.PurePosixPath(duong["hd"]).name or not p.is_dir(): return doc(p)
            lop, ma = (IsADirectoryError, errno.EISDIR) if loai.startswith("posix") else (PermissionError, errno.EACCES)
            if loai == "errno-khac": ma = errno.EPERM
            if loai == "oserror": lop, ma = OSError, errno.EIO
            e = lop(ma, "doc thu muc gia", str(p.with_name(duong["khac.json"]) if loai.endswith("duong-khac") else p))
            da_nem.append(e)
            raise e
        with va_api_1521(globals(), "_DOC_1460", doc_thu_muc):
            try: ok = thu_k5_1521("tep-thanh-thu-muc")
            except OSError as e:
                if len(da_nem) != 1 or e is not da_nem[0]: raise
                return loai not in ("windows", "posix")
            return ok and len(da_nem) == 1 and loai in ("windows", "posix", "posix-khong-tiem")
    if t.startswith("unsafe-"):
        cu = (os.walk, pathlib.Path.lstat, subprocess.Popen, _DOC_1460, _DUYET_1460, _LSTAT_1460)
        don = Mock(wraps=shutil._rmtree_unsafe)
        hook = {"_rmtree_impl": don} if hasattr(shutil, "_rmtree_impl") else {"_use_fd_functions": False, "_rmtree_unsafe": don}
        with patch.multiple(shutil, **hook):
            ok = thu_k5_1521(t.removeprefix("unsafe-"))
        return ok and don.called and cu == (os.walk, pathlib.Path.lstat, subprocess.Popen, _DOC_1460, _DUYET_1460, _LSTAT_1460)
    if t == "symlink-thieu-transport":
        msg = "ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink"
        def run(*a, **kw): return subprocess.CompletedProcess(a, 1, b"", (msg + "\n" + "trace\n" * 100 + "PermissionError: quyen").encode())
        with va_api_1521(subprocess, "run", run):
            try: con_1521("k5", "symlink-0")
            except RuntimeError as e:
                if not str(e).startswith("ca k5/symlink-0: 1:") or not str(e).endswith("PermissionError: quyen"): raise
                return msg in str(e)
            return False
    if t.startswith("symlink-thieu-"):
        with tempfile.TemporaryDirectory(prefix="wp1521-nang-luc-") as td:
            e = PermissionError("quyen") if t.endswith("quyen") else NotImplementedError("nen")
            err, thay = io.StringIO(), None
            with va_api_1521(pathlib.Path, "symlink_to", None if t.endswith("api") else lambda *a, **kw: (_ for _ in ()).throw(e)):
                try:
                    with contextlib.redirect_stderr(err): tao_symlink_1521(pathlib.Path(td, duong["alias"]), td, True)
                except (OSError, NotImplementedError) as x:
                    if x is not e and not (t.endswith("api") and type(x) is NotImplementedError and x.args == ("Path.symlink_to không có",)): raise
                    thay = x
            return thay is not None and "ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink" in err.getvalue()
    if t.startswith("tmp-symlink-"):
        with tempfile.TemporaryDirectory(prefix="wp1521-tmp-") as td:
            td = pathlib.Path(td).resolve(); alias = td / duong["alias"]; dich = td / duong["dich"]; dich.mkdir()
            tao_symlink_1521(alias, dich, True)
            with va_api_1521(tempfile, "tempdir", str(alias)):
                try: return thu_k5_1521(t.removeprefix("tmp-symlink-"))
                except OSError as e:
                    if type(e) is not OSError or e.args != ("symlink",): raise
                    return False  # chính ca này canh TMPDIR có symlink không gây từ chối
    if t.startswith("lf-"):
        with tempfile.TemporaryDirectory(prefix="wp1521-lf-") as td:
            spy = pathlib.Path(td, duong["crlf.py"])
            spy.write_text('import sys\nsys.stdout.reconfigure(newline="\\r\\n")\nc = sys.argv[3]; sys.argv = ["-c", *sys.argv[4:]]\n' + ('try: exec(c)\nfinally: print("X", end="")' if t == "lf-byte" else 'exec(c)'), encoding="utf-8")
            ds = ca_lenh_kiem_1460(env={}, py=(sys.executable, str(spy)))
            return ds["wp1460-hop-dong-lenh-kiem-" + ("dot-bien" if t == "lf-full" else "fixture")]() is (t != "lf-byte")
    with tempfile.TemporaryDirectory(prefix="wp1521-k5-") as td, contextlib.ExitStack() as children:
        td = os.path.realpath(td)
        k = pathlib.Path(td, duong["kho"]); k.mkdir()
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        def git(*a): return subprocess.run(["git", "-c", "commit.gpgsign=false", *a], cwd=k, env=env, capture_output=True, check=True).stdout.decode().strip()
        def ghi(p, b=b"a\nb\nc\nd\ne\nf\n"):
            x = thanh_phan_sai_k5_1521(p, t == "literal" and os.name != "nt")
            if x is not None: return bao_ten_sai_k5_1521(p, x, noi="ghi")
            q = k / p
            q.parent.mkdir(parents=True, exist_ok=True)
            return q.write_bytes(b) == len(b)
        def commit():
            git("add", "-A"); git("commit", "-qm", "fixture"); return git("rev-parse", "HEAD")
        tm, hd = duong["tm"], duong["hd"]
        if not all(ghi(duong[key]) for key in ("ma", "ci", "requirements", "hd", "ngoai")): return False
        if t == "thu-muc-khac" and not ghi(duong["hd_goc"]): return False
        if t in ("symlink-0", "symlink-1"): shutil.copytree(k / duong[t], k / duong["dich"])
        if t == "goc-mode-4" and not ghi(duong["nhanh_tm"]): return False
        git("init", "-q"); goc = commit(); dau = goc
        if t in tuple("goc-mode-" + str(i) for i in range(13)):
            q = duong[t]
            blob = git("rev-parse", goc + ":" + hd)
            git("rm", "-r", "--cached", "--ignore-unmatch", q)
            git("update-index", "--add", "--cacheinfo", "120000," + blob + "," + q)
            git("commit", "-qm", "fixture mode"); goc = git("rev-parse", "HEAD"); dau = goc
        if t == "goc-executable":
            git("update-index", "--chmod=+x", hd); git("commit", "-qm", "fixture executable"); goc = git("rev-parse", "HEAD"); dau = goc
        if t == "symlink-4": (k / duong["nhanh_tm"]).mkdir()
        if t.startswith("symlink-"):
            vi = int(t.split("-")[1]); q = k / duong[t]
            if vi in (13, 14):
                q = pathlib.Path(td, duong["alias"]); tao_symlink_1521(q, k if vi == 13 else pathlib.Path(td), True); k = q if vi == 13 else q / duong["kho"]
            else:
                dest = k / duong["dich"] if vi < 2 else pathlib.Path(td, duong["dich"]); folder = q.is_dir()
                if vi != 15: shutil.rmtree(q) if vi < 2 else q.rename(dest)
                tao_symlink_1521(q, dest, folder or vi == 15)
        if t in ("ma", "ci", "requirements", "hop-dong", "thu-muc-khac", "them", "ngoai", "push"):
            p = duong[{"them": "moi", "push": "ngoai", "hop-dong": "hd", "thu-muc-khac": "hd"}.get(t, t)]
            if not ghi(p, b"doi"): return False
            dau = commit()
        if t in ("xoa", "literal"): (k / hd).unlink(); dau = commit()
        if t == "rename-merge":
            git("checkout", "-qb", "doi-ten"); git("mv", duong["ngoai"], duong["doi_ten"]); dau = commit()
            git("checkout", "-qb", "sua", goc)
            if not ghi(duong["ngoai"], b"a\nb\nc\nd\ne\nmoi\n"): return False
            commit()
            git("merge", "--no-edit", "doi-ten")
            if (k / duong["doi_ten"]).read_bytes() != b"a\nb\nc\nd\ne\nmoi\n": return False
        if t.startswith("criss"):
            tree = git("rev-parse", "HEAD^{tree}")
            a, b = [git("commit-tree", tree, "-p", goc, "-m", x) for x in ("a", "b")]
            c = git("commit-tree", tree, "-p", a, "-p", b, "-m", "c")
            d = git("commit-tree", tree, "-p", b, "-p", a, "-m", "d")
            if len(git("merge-base", "--all", c, d).splitlines()) != 2: return False
            if t != "criss-trung" and not ghi(hd, b"doi"): return False
            git("add", "-A"); ps = (c, d) if t != "criss-1" else (d, c)
            h = git("commit-tree", git("write-tree"), "-p", ps[0], "-p", ps[1], "-m", "hop"); git("reset", "--hard", h); dau = c
        if t == "nong":
            if not ghi(duong["ngoai"], b"doi"): return False
            commit(); dest = pathlib.Path(td, duong["nong"])
            git("clone", "--depth", "1", k.as_uri(), str(dest)); k = dest
            if subprocess.run(["git", "-C", str(k), "cat-file", "-e", goc], capture_output=True).returncode == 0: return False
        if t == "working-tree" and not ghi(hd, b"doi"): return False
        if t == "tep-thanh-thu-muc": (k / hd).unlink(); (k / hd).mkdir()
        e = {BIEN_SU_KIEN: "push" if t == "push" else "pull_request", BIEN_GOC: goc, BIEN_DAU: dau}
        if t in ("vang", "schedule", "workflow_dispatch", "su-kien-la"): e[BIEN_SU_KIEN] = "" if t == "vang" else t
        if t.startswith("full-") or t == "som-du": e[BIEN_SU_KIEN] = "schedule"
        if t in ("goc-0", "goc-ngan", "goc-hoa", "goc-tree"): e[BIEN_GOC] = {"goc-0": "0" * 40, "goc-ngan": goc[:7], "goc-hoa": goc.upper(), "goc-tree": git("rev-parse", "HEAD^{tree}")}[t]
        def chay(argv, **kw):
            if t == "git-nem": raise OSError("git")
            r = subprocess.run(argv, **kw)
            if t in ("git-rc", "ls-tree-rc") and ("cat-file" if t == "git-rc" else "ls-tree") in argv: r.returncode = 1
            if t == "literal" and os.name == "nt" and "ls-tree" in argv and "--literal-pathspecs" not in argv: r.stdout = b""
            if t == "goc-0": r.returncode, r.stdout = 0, (b"" if "ls-tree" in argv or "-e" in argv else b"a\nb\nc\nd\ne\nf\n")
            if t in ("goc-mode-160000", "goc-mode-040000", "goc-mode-100600") and "ls-tree" in argv:
                r.stdout = r.stdout.replace(b"100644 blob", t.removeprefix("goc-mode-").encode() + b" blob")
            # Cô lập chốt mode tổ tiên: cho blob con đọc được/trùng, nếu không chốt thiếu blob che việc gỡ mode.
            if t in tuple("goc-mode-" + str(i) for i in range(5, 13)) and "blob" in argv:
                r.returncode, r.stdout = 0, (k / argv[-1].split(":", 1)[1]).read_bytes()
            return r
        if t == "duong-cha": tm = duong["tm_cha"]
        if t == "duong-ngoai": tm = str(pathlib.Path(td, duong["hop_dong"])); pathlib.Path(tm).mkdir(); pathlib.Path(tm, duong["f"]).write_bytes(b"x")
        thu_muc = k / tm
        if t == "kho-cha": (k / duong["nhanh"]).mkdir(); k = k / duong["nhanh"] / duong[".."]  # thu_muc KHÔNG chứa .., chỉ kho chứa
        spy, log = pathlib.Path(td, duong["spy.py"]), pathlib.Path(tempfile.mkdtemp(prefix=duong["argv"], dir=td))
        spy.write_text("import sys,json,tempfile\na=sys.argv[1:]\nwith tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', delete=False, dir=" + ascii(str(log)) + ") as f: json.dump(a, f)\nb=" + repr(DAU_RA_LENH_KIEM.encode()) + "\nif '--dot-bien' not in a: first, *_, last = b.splitlines(keepends=True); b = first + last"
                       + "\nt=" + repr(t) + "\nbad=(t.startswith('full-') == ('--dot-bien' in a))\nsys.stdout.buffer.write(b.replace(b'\\n',b'\\r\\n') if bad and t.endswith('crlf') else b[:-1]+b'X' if bad and t.endswith('byte') else b)\nsys.exit(7 if bad and t in ('fixture-rc', 'full-rc') else 0)\n", encoding="utf-8")
        out, ps, popen, loi = io.StringIO(), [], subprocess.Popen, []
        def mo(*a, **kw):
            p = children.enter_context(popen(*a, **kw)); ps.append(p); return p
        doc, duyet, lstat = _DOC_1460, _DUYET_1460, _LSTAT_1460
        try:
            if t == "doc-loi": _DOC_1460 = lambda p: (_ for _ in ()).throw(OSError("doc"))
            if t == "duyet-loi": _DUYET_1460 = lambda *a, onerror=None, **kw: onerror(OSError("duyet")) if onerror else iter(())
            if t == "stat-loi": _LSTAT_1460 = lambda *a: (_ for _ in ()).throw(OSError("stat"))
            with contextlib.redirect_stdout(out):
                r = [f() for f in ca_lenh_kiem_1460(e, k, thu_muc, (sys.executable, str(spy)), chay, som=t.startswith("som-"), loi=loi, popen=mo).values()]
        finally:
            _DOC_1460, _DUYET_1460, _LSTAT_1460 = doc, duyet, lstat
            for proc in ps:
                try: proc.wait(timeout=60)
                except subprocess.TimeoutExpired as e: proc.kill(); proc.wait(); loi.append(e)
        skip = t in ("ngoai", "push", "criss-trung", "fixture-byte", "fixture-crlf", "fixture-rc", "som-bo", "goc-executable")
        def ky_vong(x, windows=os.name == "nt", link=k / duong["treo"]):  # chỉ phân biệt lỗi kỳ vọng; khẳng định bên dưới đo QUYẾT ĐỊNH, không đo lời lỗi
            if t.startswith("symlink-") and type(x) is OSError and x.args == ("symlink",): return True
            if t in ("duong-cha", "duong-ngoai", "kho-cha") and type(x) is ValueError and x.args == ("đường ra ngoài kho",): return True
            if t in ("xoa", "literal", "symlink-15") and type(x) is FileNotFoundError:
                return x.filename == str(k / (duong["treo"] if t == "symlink-15" else hd))
            if t == "symlink-15" and windows and type(x) is PermissionError and x.errno == errno.EACCES:
                if x.filename != str(link) or not link.is_symlink(): return False
                if not link.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_DIRECTORY: return False
                if pathlib.Path(str(link.readlink()).removeprefix("\\\\?\\")) != dest: return False
                try: dest.lstat()
                except FileNotFoundError: return True
                return False
            if t == "tep-thanh-thu-muc" and (type(x) is IsADirectoryError or (type(x) is PermissionError and x.errno == errno.EACCES)):
                return x.filename == str(k / hd)
            msg = {"git-nem": "git", "doc-loi": "doc", "duyet-loi": "duyet", "stat-loi": "stat", "git-rc": "git cat-file: mã thoát 1",
                   "ls-tree-rc": "git --literal-pathspecs: mã thoát 1", "nong": "git cat-file: mã thoát 128", "goc-tree": "git cat-file: mã thoát 128",
                   "them": "git cat-file: mã thoát 128", "rename-merge": "git cat-file: mã thoát 128", "duong-ngoai": "git --literal-pathspecs: mã thoát 128"}.get(t)
            return msg is not None and type(x) is OSError and x.args == (msg,)
        try: nem_loi_1460(loi, ky_vong)
        finally:
            argv = [json.loads(p.read_text(encoding="utf-8")) for p in log.iterdir()]
            if sorted(argv, key=repr) != sorted((p.args[2:] for p in ps), key=repr): raise RuntimeError("Nhật ký spy K5 không khớp các tiến trình đã mở")
            modes = sorted(a[5:] for a in argv)
            if sys.exc_info()[1] in loi and modes != ([[]] if r[1] is BO_QUA_1460 else [[], ["--dot-bien"]]): raise RuntimeError("Sai số lượt spy K5 khi có lỗi")
        if modes != ([[]] if skip else [[], ["--dot-bien"]]): return False
        if not all(a[:3] == ["-B", "-c", BOOT_LF_1460] and a[4:5] == [str(thu_muc)] and pathlib.Path(a[3]).name == "lenh_kiem_hop_dong.py" for a in argv): return False
        if thu_loi_link:
            def nhan(*, windows=True, lop=PermissionError, ma=errno.EACCES, dung_ten=True, symlink=True, thu_muc=True, dich=dest):
                link = Mock(**{"is_symlink.return_value": symlink, "readlink.return_value": dich,
                               "lstat.return_value.st_file_attributes": stat.FILE_ATTRIBUTE_DIRECTORY if thu_muc else stat.FILE_ATTRIBUTE_NORMAL})
                return ky_vong(lop(ma, "treo", str(link) if dung_ten else str(k)), windows, link)
            if not nhan() or any((nhan(windows=False), nhan(lop=IsADirectoryError), nhan(ma=errno.EPERM), nhan(dung_ten=False),
                                  nhan(symlink=False), nhan(thu_muc=False), nhan(dich=k))): return False
            dest.mkdir()
            return not nhan()
        return (r[0] is (not t.startswith("fixture-")) and (r[1] is BO_QUA_1460 if skip else r[1] is (not t.startswith("full-")))
                and out.getvalue() == (f"BỎ QUA wp1460-hop-dong-lenh-kiem-dot-bien: 4 tệp đầu vào trùng byte GỐC {goc[:7]}\n" if skip else ""))


def ca_wp1460(chi=None):
    """Mọi ca của wp1460. Trả {tên: True | False | BO_QUA_1460} của ca `chi` (một ca — bộ chạy đột biến) hoặc của tất cả. KHÔNG `try/except` trong thunk."""
    import fnmatch
    ds, (wd0, wf0), RUN, SHA, CAY = {}, _yaml_1460(), 44000000001, "a" * 40, "b" * 40
    E0 = [JOB_DU] + [f"{JOB_MANH} ({k})" for k in range(SO_MANH)] + [JOB_GOP, JOB_THU]  # kiểm kê bên tiêu dùng TỰ lập (độc lập với lệnh thu)

    def them(ten, f):
        if ten in ds:
            raise AssertionError(f"trùng tên ca wp1460: {ten}")
        ds[ten] = f
    # ── Mục 6: chốt hình dạng. Bốn job; cặp bước dấu ngay sau đo HEAD ở MỌI job; job thu GHIM trọn (11 bước, `if` từng bước). ──
    def ban(): return json.loads(json.dumps(wd0, default=str).replace('"true":', '"on":'))
    def hong_du(f):
        w = ban()
        f(w, next(iter(w["jobs"].values())))
        return bool(loi_workflow_dot_bien_du(w, wf0))
    def hong_1166(f, dau):  # ĐỎ ĐÚNG LÝ DO: chốt riêng `loi_ghim_sha_du` phải nêu `dau`
        w = ban()
        f(w)
        return any(dau in x for x in loi_ghim_sha_du(w)) and bool(loi_workflow_dot_bien_du(w, wf0))
    def _j(w, ten): return w["jobs"][ten]
    def _bt(w, ten=JOB_THU): return w["jobs"][ten]["steps"]
    def _vd(w, ten): return next(i for i, b in enumerate(_bt(w, ten)) if _la_checkout(b)) + 2  # vị trí bước dấu
    def _doi(w, a, b, ten=JOB_THU): _bt(w, ten)[a], _bt(w, ten)[b] = _bt(w, ten)[b], _bt(w, ten)[a]
    def _buoc_reg(j): return next(b for b in j["steps"] if "ci_dang_ky_test.py --chay" in str(b.get("run", "")))
    them("wp1460-yaml-that-dat", lambda: not loi_workflow_dot_bien_du(wd0, wf0) and not hong_du(lambda w, j: None))
    them("wp1460-yaml-that-job-thu-11-buoc-if-dung", lambda: wd0["jobs"][JOB_THU].get("if") == "always()" and [b.get("if") for b in _bt(wd0)]
         == [None] * 6 + ["always()"] * 5 and all("${{" not in _bt(wd0, _n)[_vd(wd0, _n)]["run"] for _n in KHOA_DAU))
    for _ten in KHOA_DAU:
        for _t, _f in (("bo-buoc-dau", lambda w, n: _bt(w, n).pop(_vd(w, n))), ("bo-buoc-tai-dau", lambda w, n: _bt(w, n).pop(_vd(w, n) + 1)),
                       ("doi-cho-cap-dau", lambda w, n: _doi(w, _vd(w, n), _vd(w, n) + 1, n)),
                       ("doi-cap-dau-qua-setup-python", lambda w, n: _bt(w, n).insert(_vd(w, n), _bt(w, n).pop(_vd(w, n) + 2))),
                       ("doi-cap-dau-xuong-cuoi", lambda w, n: _bt(w, n).extend([_bt(w, n).pop(_vd(w, n)), _bt(w, n).pop(_vd(w, n))])),
                       ("dau-truoc-do-head", lambda w, n: _doi(w, _vd(w, n) - 1, _vd(w, n), n)),
                       ("dau-them-if", lambda w, n: _bt(w, n)[_vd(w, n)].update({"if": "always()"})),
                       ("dau-nuot-loi", lambda w, n: _bt(w, n)[_vd(w, n)].update({"continue-on-error": True})),
                       ("dau-than-khac", lambda w, n: _bt(w, n)[_vd(w, n)].update(run=THAN_DAU.replace('g("HEAD")', 'e["SU_KIEN_SHA"]'))),
                       ("dau-than-co-bieu-thuc", lambda w, n: _bt(w, n)[_vd(w, n)].update(run=THAN_DAU.replace('e["SU_KIEN_SHA"]', '"' + REF_SU_KIEN + '"'))),
                       ("dau-khoa-job-khac", lambda w, n: _bt(w, n)[_vd(w, n)]["env"].update(KHOA_JOB="khac")),
                       ("dau-sha-la-ref", lambda w, n: _bt(w, n)[_vd(w, n)]["env"].update(SU_KIEN_SHA=_GH + "ref }}")),
                       ("ten-dau-khong-attempt", lambda w, n: _bt(w, n)[_vd(w, n) + 1]["with"].update(name="dau-job-" + _RUN_DU + "-" + KHOA_DAU[n])),
                       ("ten-dau-khoa-khac", lambda w, n: _bt(w, n)[_vd(w, n) + 1]["with"].update(name="dau-job-" + _LUOT_DU + "-khac")),
                       ("tai-dau-thieu-tep-khong-loi", lambda w, n: _bt(w, n)[_vd(w, n) + 1]["with"].update({"if-no-files-found": "warn"})),
                       ("tai-dau-them-if", lambda w, n: _bt(w, n)[_vd(w, n) + 1].update({"if": "always()"}))):
            them(f"wp1460-{_t}-{_ten}-do", lambda _f=_f, _n=_ten: hong_1166(lambda w: _f(w, _n), f"wp1460 job {_n}: cặp bước dấu"))
    for _ib in range(6, 11):
        them(f"wp1460-job-thu-buoc-{_ib + 1}-bo-if-do", lambda _ib=_ib: hong_du(lambda w, j: _bt(w)[_ib].pop("if")))
        them(f"wp1460-job-thu-buoc-{_ib + 1}-if-success-do", lambda _ib=_ib: hong_du(lambda w, j: _bt(w)[_ib].update({"if": "success()"})))
        them(f"wp1460-job-thu-buoc-{_ib + 1}-nuot-loi-do", lambda _ib=_ib: hong_du(lambda w, j: _bt(w)[_ib].update({"continue-on-error": True})))
    for _t, _f in [("bo-job-thu", lambda w, j: w["jobs"].pop(JOB_THU)), ("job-thu-bo-if", lambda w, j: _j(w, JOB_THU).pop("if")),
                   ("them-job-thu-nam", lambda w, j: w["jobs"].update(khac=json.loads(json.dumps(_j(w, JOB_THU))))),
                   ("job-thu-if-success", lambda w, j: _j(w, JOB_THU).update({"if": "success()"})),
                   ("job-thu-if-khong-bi-huy", lambda w, j: _j(w, JOB_THU).update({"if": "${{ !cancelled() }}"})),
                   ("job-thu-bo-quyen", lambda w, j: _j(w, JOB_THU).pop("permissions")),
                   ("job-thu-quyen-ghi-contents", lambda w, j: _j(w, JOB_THU)["permissions"].update(contents="write")),
                   ("job-thu-quyen-ghi-actions", lambda w, j: _j(w, JOB_THU)["permissions"].update(actions="write")),
                   ("job-thu-quyen-them", lambda w, j: _j(w, JOB_THU)["permissions"].update({"id-token": "write"})),
                   ("job-thu-bo-quyen-actions", lambda w, j: _j(w, JOB_THU)["permissions"].pop("actions")),
                   ("quyen-workflow-them-actions", lambda w, j: w["permissions"].update(actions="read")),
                   ("job-thu-timeout", lambda w, j: _j(w, JOB_THU).update({"timeout-minutes": 360})),
                   ("job-thu-windows", lambda w, j: _j(w, JOB_THU).update({"runs-on": "windows-latest"})),
                   ("job-thu-continue-on-error", lambda w, j: _j(w, JOB_THU).update({"continue-on-error": True})),
                   ("job-thu-needs-rong", lambda w, j: _j(w, JOB_THU).update(needs=[])),
                   ("job-thu-them-buoc-cuoi", lambda w, j: _bt(w).append({"run": "true"})), ("job-thu-them-buoc-dau", lambda w, j: _bt(w).insert(0, {"run": "true"})),
                   ("job-thu-bo-buoc-pip", lambda w, j: _bt(w).pop(5)), ("job-thu-bo-buoc-tai-dau", lambda w, j: _bt(w).pop(7)), ("job-thu-bo-buoc-rest", lambda w, j: _bt(w).pop(8)),
                   ("job-thu-bo-buoc-thu", lambda w, j: _bt(w).pop(9)), ("job-thu-bo-buoc-tai-bien-nhan", lambda w, j: _bt(w).pop(10)),
                   ("hinh-bo-cap-dau-moi-job", lambda w, j: [_bt(w, n).pop(_vd(w, n)) for n in KHOA_DAU for _ in (0, 1)]),
                   ("job-thu-bo-setup-python", lambda w, j: _bt(w).pop(4)), ("job-thu-troi-ghim-pip", lambda w, j: _bt(w)[5].update(run="python -m pip install PyYAML jsonschema")),
                   ("job-thu-doi-cho-rest-va-thu", lambda w, j: _doi(w, 8, 9)), ("job-thu-thu-truoc-tai-dau", lambda w, j: _doi(w, 7, 9)),
                   ("job-thu-tai-bien-nhan-truoc-thu", lambda w, j: _doi(w, 9, 10)), ("job-thu-bo-tai-manh", lambda w, j: _bt(w).pop(6)),
                   ("job-thu-tai-manh-merge-multiple", lambda w, j: _bt(w)[6]["with"].update({"merge-multiple": True})),
                   ("job-thu-tai-dau-merge-multiple", lambda w, j: _bt(w)[7]["with"].update({"merge-multiple": True})),
                   ("job-thu-tai-manh-chi-attempt-hien-tai", lambda w, j: _bt(w)[6]["with"].update(pattern=TEN_ARTIFACT_DU + "*")),
                   ("job-thu-tai-dau-chi-attempt-hien-tai", lambda w, j: _bt(w)[7]["with"].update(pattern="dau-job-" + _LUOT_DU + "-*")),
                   ("job-thu-tai-dau-moi-run", lambda w, j: _bt(w)[7]["with"].update(pattern="dau-job-*")),
                   ("job-thu-tai-dau-run-khac", lambda w, j: _bt(w)[7]["with"].update({"run-id": "1"})),
                   ("job-thu-tai-dau-chung-thu-muc-manh", lambda w, j: _bt(w)[7]["with"].update(path="manh-tho")),
                   ("job-thu-rest-dung-giua-chung", lambda w, j: _bt(w)[8].update(run="set -e\n" + BUOC_REST_DU["run"])),
                   ("job-thu-rest-bo-phan-trang", lambda w, j: _bt(w)[8].update(run=BUOC_REST_DU["run"].replace("--paginate --slurp ", ""))),
                   ("job-thu-rest-bo-filter-all", lambda w, j: _bt(w)[8].update(run=BUOC_REST_DU["run"].replace("filter=all&", ""))),
                   ("job-thu-rest-definition-tu-sha-su-kien", lambda w, j: _bt(w)[8]["env"].update(WF_SHA=REF_SU_KIEN)),
                   ("job-thu-rest-bo-token", lambda w, j: _bt(w)[8]["env"].pop("GH_TOKEN")),
                   ("job-thu-lenh-thu-nuot-ma", lambda w, j: _bt(w)[9].update(run=_bt(w)[9]["run"] + " || true")),
                   ("job-thu-lenh-thu-sha-la-ref-name", lambda w, j: _bt(w)[9]["env"].update(SHA_SU_KIEN=_GH + "ref_name }}")),
                   ("job-thu-lenh-thu-workflow-sha-tu-checkout", lambda w, j: _bt(w)[9]["env"].update(WORKFLOW_SHA=REF_SU_KIEN)),
                   ("job-thu-lenh-thu-attempt-ghi-cung", lambda w, j: _bt(w)[9]["env"].update(RUN_ATTEMPT="1")),
                   ("job-thu-lenh-thu-bo-env-ref", lambda w, j: _bt(w)[9]["env"].pop("REF")), ("job-thu-lenh-thu-bo-env", lambda w, j: _bt(w)[9].pop("env")),
                   ("job-thu-lenh-thu-bien-ref-khong-quote", lambda w, j: _bt(w)[9].update(run=_bt(w)[9]["run"].replace('"$REF"', "$REF"))),
                   ("job-thu-ten-bien-nhan-khong-attempt", lambda w, j: _bt(w)[10]["with"].update(name="bien-nhan-audit-" + _RUN_DU)),
                   ("job-thu-bien-nhan-overwrite", lambda w, j: _bt(w)[10]["with"].update(overwrite=True)),
                   ("job-thu-bien-nhan-thieu-tep-khong-loi", lambda w, j: _bt(w)[10]["with"].update({"if-no-files-found": "warn"})),
                   ("buoc-cu-registry-them-if", lambda w, j: _buoc_reg(j).update({"if": "always()"})),
                   ("buoc-cu-manh-them-if", lambda w, j: _bt(w, JOB_MANH)[5].update({"if": "always()"})),
                   ("buoc-cu-tai-manh-them-if", lambda w, j: _bt(w, JOB_MANH)[6].update({"if": "always()"})),
                   ("buoc-cu-gom-them-if", lambda w, j: _bt(w, JOB_GOP)[-1].update({"if": "always()"})),
                   ("job-cu-du-them-if", lambda w, j: j.update({"if": "always()"})), ("job-cu-manh-continue-on-error", lambda w, j: _j(w, JOB_MANH).update({"continue-on-error": True})),
                   ("ma-tran-9-manh", lambda w, j: _j(w, JOB_MANH)["strategy"]["matrix"].update(manh=list(range(9)))),
                   ("timeout-job-manh", lambda w, j: _j(w, JOB_MANH).update({"timeout-minutes": 350})),
                   ("cron-hang-ngay", lambda w, j: w["on"].update(schedule=[{"cron": "17 19 * * *"}])),
                   ("them-trigger-workflow-run", lambda w, j: w["on"].update(workflow_run={"workflows": ["ci"]}))] \
            + [(f"job-thu-bo-needs-{_n}", lambda w, j, _n=_n: _j(w, JOB_THU)["needs"].remove(_n)) for _n in (JOB_DU, JOB_MANH, JOB_GOP)]:
        them(f"wp1460-{_t}-do", lambda _f=_f: hong_du(_f))
    def noi_suy(run, a, b): return run.replace('"$%s"' % a.replace("-", "_").upper(), '"%s%s }}"' % (_GH, b))  # F03: dạng CŨ — biểu thức nằm thẳng trong thân shell
    for _a, _b in DOI_SO_THU:  # F03: TỪNG giá trị context một ca — đưa biểu thức của nó trở lại thân bước thu là ĐỎ
        them(f"wp1460-job-thu-lenh-thu-noi-suy-{_a}-vao-than-do", lambda _a=_a, _b=_b: noi_suy(_bt(wd0)[9]["run"], _a, _b) != _bt(wd0)[9]["run"]
             and hong_du(lambda w, j: _bt(w)[9].update(run=noi_suy(_bt(w)[9]["run"], _a, _b))))
    # ── Nghiệm thu 1: hai tệp hợp đồng đúng băm; khối «Lệnh kiểm» đúng băm và chạy ĐỦ (có `--dot-bien`) trên hai tệp đã chép. ──
    them("wp1460-hop-dong-bam-hai-tep-va-lenh-kiem", lambda: {**{t: hashlib.sha256((THU_MUC_HOP_DONG / t).read_bytes()).hexdigest() for t in BAM_HOP_DONG if "." in t},
                                                               "LENH_KIEM_HOP_DONG": hashlib.sha256(LENH_KIEM_HOP_DONG.encode("utf-8")).hexdigest()} == BAM_HOP_DONG)
    for _t, _f in ca_lenh_kiem_1460(som=chi is None).items(): them(_t, _f)
    # ── Nghiệm thu 2–3: lượt GIẢ (REST lúc job thu đang chạy + kho artifact), tải về bằng MẪU của CHÍNH YAML, lệnh thu chạy thật. ──
    lk, mau = _lenh_kiem_1460(), [_bt(wd0)[6]["with"], _bt(wd0)[7]["with"]]
    V = lk["bo_kiem"](json.loads((THU_MUC_HOP_DONG / "bien_nhan_audit.v1.schema.json").read_text(encoding="utf-8")))
    wf_tho = WF_DOT_BIEN_DU.read_bytes()
    def bam(nd): return hashlib.sha256(nd).hexdigest()
    def bam_goi(tep): return bam(b"".join(f.encode() + b"\0" + nd + b"\0" for f, nd in sorted(tep.items())))  # «gói» giả: bên tiêu dùng đo lại y hệt

    def luot(att=1, chay_lai=(), su_kien="workflow_dispatch", cron="", tao="2026-11-21T09:59:50Z"):
        w = {"jobs": [], "artifacts": [], "kho": {}, "loi": set(), "kem_loi": set(), "vang": set(), "lech": {}, "run": {
            "id": RUN, "run_attempt": att, "head_sha": SHA, "path": _WF_DU_REL, "event": su_kien, "status": "in_progress", "conclusion": None, "created_at": tao,
            "repository": {"full_name": "o/r", "id": 7}}, "definition": {
            "path": _WF_DU_REL, "encoding": "base64", "sha": hashlib.sha1(b"blob %d\0" % len(wf_tho) + wf_tho).hexdigest(), "content": base64.encodebytes(wf_tho).decode()},
            "ctx": {"kho": "o/r", "kho_id": "7", "workflow_ref": f"o/r/{_WF_DU_REL}@refs/heads/agent/x", "workflow_sha": "d" * 40, "su_kien": su_kien,
                    "ref": "refs/heads/agent/x", "cron": cron, "sha_su_kien": SHA, "run_id": str(RUN), "run_attempt": str(att)}}
        def art(ten, tep):
            w["kho"][ten] = tep
            w["artifacts"].append({"id": 14000000000 + len(w["artifacts"]), "name": ten, "expired": False, "digest": "sha256:" + bam_goi(tep)})
        for a in range(1, att + 1):
            for i, t in enumerate(E0):
                if a > 1 and t not in chay_lai and t != JOB_THU:
                    continue  # job không chạy lại GIỮ bản ghi và dấu của attempt cũ
                khoa, dang = khoa_job_tu_ten(t), t == JOB_THU and a == att
                w["jobs"].append({"id": 90000000000 + 100 * a + i, "name": t, "run_attempt": a, "status": "in_progress" if dang else "completed",
                                  "conclusion": None if dang else "success", "started_at": "2026-11-21T10:00:00Z", "completed_at": None if dang else "2026-11-21T10:30:00Z"})
                art(f"dau-job-{RUN}-{a}-{khoa}", {"dau-job.json": json.dumps({"schema": "dau_job.v1", "khoa_job": khoa, "run_id": RUN, "run_attempt": a, "su_kien_sha": SHA,
                                                                                "checkout_sha": SHA, "checkout_tree": CAY}).encode()})
                if t.startswith(JOB_MANH + " ("):
                    art(f"{JOB_MANH}-{RUN}-{a}-{i - 1}", {f"manh-{i - 1}.json": json.dumps({"head": SHA, "manh": i - 1, "so_manh": SO_MANH, "rc": 0}).encode()})
                if t == JOB_THU and a < att:
                    art(f"{JOB_THU}-{RUN}-{a}", {"bien_nhan_audit.json": b"{}"})
        return w

    def ghi(w, t, rest=True):
        for ten, x in ((("run", w["run"]), ("definition", w["definition"])) + tuple((k, [{"total_count": len(w[k]) + w["lech"].get(k, 0), k: w[k]}]) for k in ("jobs", "artifacts"))) * rest:
            (t / "rest").mkdir(exist_ok=True)
            if ten in w["loi"] | w["kem_loi"]: (t / "rest" / f"{ten}.loi").write_text("gh: HTTP 500", encoding="utf-8")  # `kem_loi`: dấu lỗi NẰM CẠNH JSON tốt (F01)
            if ten not in w["loi"] | w["vang"] and x is not None: (t / "rest" / f"{ten}.json").write_text(json.dumps(x).replace(*w.get("thay", ("\0", "\0"))), encoding="utf-8")  # `thay`: chèn JSON THÔ quá sâu để `json.dumps` dựng
        for m in mau:  # hai bước tải của job thu: mẫu + thư mục đọc từ CHÍNH tệp YAML, khớp bằng `fnmatch` như Actions
            p = m["pattern"].replace(_RUN_DU, str(RUN))
            if "${{" in p or set(m) != {"pattern", "path"}:
                raise ValueError(f"mẫu tải còn biểu thức / khoá lạ: {m}")
            (t / m["path"]).mkdir()
            for ten, tep in w["kho"].items():
                if fnmatch.fnmatchcase(ten, p):
                    (t / m["path"] / ten).mkdir()
                    for f, nd in tep.items(): (t / m["path"] / ten / f).write_bytes(nd)

    def thu(w, truoc=None):
        """Chạy lệnh thu TRONG tiến trình trên lượt giả đã ghi ra đĩa. Trả (mã thoát, biên nhận đã ghi | None, stdout)."""
        with tempfile.TemporaryDirectory(prefix="wp1460-thu-") as t:
            t, buf = pathlib.Path(t), io.StringIO()
            ghi(w, t, rest=truoc is None)
            if truoc: truoc(t)
            if w.get("wf"):  # X2: lệnh thu đọc kiểm kê từ tệp workflow được trỏ tới (bản YAML thật đã sửa), không từ hằng nào
                d = ban()
                tho = w["wf"](d)  # hàm trả bytes ⇒ ghi NGUYÊN byte ấy (YAML thô mà `safe_dump` không dựng nổi); không ⇒ ghi bản dict đã sửa
                (t / "wf.yml").write_bytes(tho if isinstance(tho, bytes) else yaml.safe_dump(d, allow_unicode=True).encode("utf-8"))
            with contextlib.redirect_stdout(buf):
                rc = lenh_thu_bien_nhan_audit(dict(w["ctx"], thu_bien_nhan_audit=str(t / "bn.json"), rest=str(t / "rest"), manh_tho=str(t / mau[0]["path"]), dau_tho=str(t / mau[1]["path"])),
                                              wf=t / "wf.yml" if w.get("wf") else None, hop_dong=w["hd"](t) if w.get("hd") else None)
            return rc, (_doc_json_du(t / "bn.json") if (t / "bn.json").exists() else None), buf.getvalue()

    def dong_duong(w): return (f"BIEN_NHAN_AUDIT: ĐẠT job trước {len(E0) - 1}/{len(E0) - 1} · mảnh {SO_MANH}/{SO_MANH} · sha {SHA} · run {RUN}/{w['ctx']['run_attempt']}"
                               " · job thu CHƯA XONG")

    def blob(nd): return hashlib.sha1(b"blob " + str(len(nd)).encode() + b"\0" + nd).hexdigest()

    def chung_mong(w):
        """F04: phần định danh CHUNG của hai hình, tính lại từ context của lượt giả và từ byte của CHÍNH tệp công cụ đang chạy."""
        return {"schema": "bien_nhan_audit.v1", "kho": w["ctx"]["kho"], "kho_id": int(w["ctx"]["kho_id"]), "workflow": {"duong_dan": _WF_DU_REL, "workflow_ref": w["ctx"]["workflow_ref"]},
                "luot": {"run_id": RUN, "run_attempt": int(w["ctx"]["run_attempt"])}, "cong_cu": {"duong_dan": ".claude/dev/ci_dang_ky_test.py", "sha256": bam(pathlib.Path(__file__).read_bytes())}}

    def mong(w, moc, dd, ws):
        """F04: biên nhận XANH kỳ vọng — MỌI trường (trừ `tao_luc`, `ly_do` của not_measured) tính lại ĐỘC LẬP từ lượt giả, không đọc giá trị nào từ
        biên nhận: byte workflow GIẢI MÃ từ REST contents, kho artifact, bản ghi REST mới nhất của từng job."""
        sk, def_ = w["ctx"]["su_kien"], {"trang_thai": dd, "workflow_sha": ws}
        if dd == "measured":
            nd = base64.b64decode(w["definition"]["content"])
            def_.update(blob_oid=blob(nd), sha256=bam(nd))
        def a_(ten, tep): return {"id": ar(w, ten)["id"], "ten": ten, "digest": "sha256:" + bam_goi(w["kho"][ten]), "sha256_noi_dung": bam(w["kho"][ten][tep])}
        job = [{"ten": t, "khoa": khoa_job_tu_ten(t), "job_id": j["id"], "run_attempt": j["run_attempt"], "started_at": j["started_at"], "checkout_sha": SHA, "checkout_tree": CAY,
                "dau_job": a_(f"dau-job-{RUN}-{j['run_attempt']}-{khoa_job_tu_ten(t)}", "dau-job.json"), "tu_than": t == JOB_THU, "ket_luan": j["conclusion"],
                "completed_at": j["completed_at"]} for t in E0 for j in [bg(w, t)]]
        manh = [{"manh": k, "khoa_job": f"{JOB_MANH}-{k}", "attempt_ben_san_xuat": a, "head": SHA, "artifact": a_(f"{JOB_MANH}-{RUN}-{a}-{k}", f"manh-{k}.json")}
                for k in range(SO_MANH) for a in [bg(w, f"{JOB_MANH} ({k})")["run_attempt"]]]
        return dict(chung_mong(w), ok=True, dinh_danh_definition=def_, kiem_ke_job={"ky_vong": sorted(E0), "thuc_co": sorted(E0)}, job=job, manh=manh,
                    su_kien=dict({"ten": sk, "sha": SHA, "ref": w["ctx"]["ref"], "run_created_at": w["run"]["created_at"]}, **({"cron": CRON_DOT_BIEN_DU, "khung_danh_nghia_utc": moc} if sk == "schedule" else {})),
                    dau_hieu_duong={"job_truoc_success": f"{len(E0) - 1}/{len(E0) - 1}", "manh": f"{SO_MANH}/{SO_MANH}"})

    def duong(w, moc=None, canh=(), dd="measured", ws="d" * 40, truoc=None):
        """XANH + bên tiêu dùng (`tieu_dung` của đặc tả) cho tập vi phạm RỖNG với đầu vào ĐỘC LẬP: REST sau khi lượt xong, E0, gói + nội dung đọc từ kho giả."""
        t0 = _iso(_gio_utc())
        rc, bn, out = thu(w, truoc)
        if rc != 0 or bn is None or not V["bien_nhan"].is_valid(bn) or out.splitlines()[-1:] != [dong_duong(w)]:
            return False
        if not t0 <= bn["tao_luc"] <= _iso(_gio_utc()) or dict(bn, tao_luc=0, dinh_danh_definition={k: v for k, v in bn["dinh_danh_definition"].items() if k != "ly_do"}) != dict(mong(w, moc, dd, ws), tao_luc=0):
            return False  # F04: so NGUYÊN biên nhận với bản tính lại độc lập; `tao_luc` phải nằm trong khoảng thời gian chạy lệnh thu
        cuoi = json.loads(json.dumps({k: w[k] for k in ("run", "jobs", "artifacts")}))
        cuoi["run"].update(status="completed", conclusion="success")
        for j in cuoi["jobs"]:
            if j["conclusion"] is None: j.update(status="completed", conclusion="success", completed_at="2026-11-21T10:31:30Z")
        ngoai = {"h": SHA, "tree_h": CAY, "job_ky_vong": list(E0), "tai_ve": {str(a["id"]): {"sha256_goi": bam_goi(w["kho"][a["name"]]), "tep": [
            {"ten": f, "sha256": bam(nd), "noi_dung": json.loads(nd)} for f, nd in w["kho"][a["name"]].items()]} for a in w["artifacts"]}}
        d = bn["dinh_danh_definition"]
        return bn["ok"] is True and lk["tieu_dung"](V, bn, cuoi, ngoai) == (set(), list(canh), moc or w["run"]["created_at"]) and (d["trang_thai"], d["workflow_sha"]) == (dd, ws) \
            and bn["luot"] == {"run_id": RUN, "run_attempt": int(w["ctx"]["run_attempt"])} and all(m["attempt_ben_san_xuat"] == (2 if f"{JOB_MANH} ({m['manh']})" in w.get("lai", ()) else 1) for m in bn["manh"])

    def am(tag, sua, **kw):
        """KHÔNG XANH đúng lý do: thoát 1, biên nhận hợp lệ theo schema, `ok: false`, có lý do mang nhãn `tag`."""
        w = luot(**kw)
        sua(w)
        rc, bn, out = thu(w)
        return rc == 1 and bn is not None and V["bien_nhan"].is_valid(bn) and bn["ok"] is False and any(x.startswith(tag) for x in bn["ly_do"]) and out.splitlines()[-1] == "BIEN_NHAN_AUDIT: ĐỎ" \
            and {k: bn[k] for k in chung_mong(w)} == chung_mong(w)

    def vong_kin(sua, ten_sk, cron_mong, tao_mong, **kw):
        """Hình không xanh với mốc KHÔNG BIẾT: mốc ghi `null` (hoặc đúng giá trị REST), không bao giờ là mốc bịa."""
        w = luot(**kw)
        sua(w)
        rc, bn, _ = thu(w)
        return rc == 1 and bn is not None and V["bien_nhan"].is_valid(bn) and bn["su_kien"] == {"ten": ten_sk, "sha": SHA, "ref": "refs/heads/agent/x", "cron": cron_mong,
                                                                                               "khung_danh_nghia_utc": None, "run_created_at": tao_mong}

    def doi_so(**doi):
        w = luot()
        w["ctx"].update(doi)
        rc, bn, out = thu(w)
        return rc == 2 and bn is None and out.startswith("BIEN_NHAN_AUDIT: LỖI ĐỐI SỐ")
    def bg(w, ten): return max((j for j in w["jobs"] if j["name"] == ten), key=lambda j: j["run_attempt"])
    def ar(w, ten): return next(a for a in w["artifacts"] if a["name"] == ten)
    def xoa(w, ten): w["artifacts"].remove(ar(w, ten)); w["kho"].pop(ten)
    def sua_tep(w, ten, tep, **doi): w["kho"][ten][tep] = json.dumps(dict(json.loads(w["kho"][ten][tep]), **doi)).encode()
    M3, LAI, LICH = f"{JOB_MANH} (3)", {"att": 2, "chay_lai": (f"{JOB_MANH} (3)", JOB_GOP)}, {"su_kien": "schedule", "cron": CRON_DOT_BIEN_DU}
    def lai(): return dict(luot(**LAI), lai=LAI["chay_lai"])
    them("wp1460-thu-duong-luot-dau", lambda: duong(luot()))
    them("wp1460-thu-duong-chay-lai-rieng-job-thu-attempt-2", lambda: duong(luot(att=2)))
    them("wp1460-thu-duong-chay-lai-mot-manh-manh-gom-thu-attempt-2", lambda: duong(lai()))
    them("wp1460-thu-duong-schedule-khung-cung-ngay", lambda: duong(luot(tao="2026-11-21T19:31:12Z", **LICH), moc="2026-11-21T19:17:00Z"))
    them("wp1460-thu-duong-schedule-truoc-moc-mot-giay-khung-tuan-truoc", lambda: duong(luot(tao="2026-11-21T19:16:59Z", **LICH), moc="2026-11-14T19:17:00Z"))
    for _t, _f, _ws in (("hong", lambda w: w["loi"].add("definition"), "d" * 40), ("blob-khac-noi-dung", lambda w: w["definition"].update(sha="c" * 40), "d" * 40),
                        ("tep-khac", lambda w: w["definition"].update(path=".github/workflows/ci.yml"), "d" * 40),
                        ("json-kem-dau-loi", lambda w: w["kem_loi"].add("definition"), "d" * 40), ("vang", lambda w: w["vang"].add("definition"), "d" * 40),
                        ("workflow-sha-vang-khong-lay-sha-checkout", lambda w: w["ctx"].update(workflow_sha=""), None),
                        ("workflow-sha-khong-phai-40-hex", lambda w: w["ctx"].update(workflow_sha="master"), None)):
        def _dn(_f=_f, _ws=_ws):
            w = luot()
            _f(w)
            return duong(w, canh=["C10"], dd="not_measured", ws=_ws)
        them(f"wp1460-thu-definition-{_t}-not-measured-van-xanh", _dn)
    def dn_khac():  # F04: byte REST KHÁC tệp tại checkout ⇒ vẫn measured, blob + sha256 theo byte REST (không theo tệp checkout)
        w, nd = luot(), wf_tho + b"\n# byte khac tep checkout\n"
        w["definition"].update(content=base64.b64encode(nd).decode(), sha=blob(nd))
        return duong(w)
    them("wp1460-thu-definition-byte-rest-khac-tep-checkout-measured-bam-theo-byte-rest", dn_khac)
    AM = [("x2-thieu-job", "X2", lambda w: w["jobs"].remove(bg(w, JOB_DU)), {}), ("x2-thua-job", "X2", lambda w: w["jobs"].append(dict(bg(w, JOB_DU), name="khac", id=5)), {}),
          ("x2-trung-job", "X2", lambda w: w["jobs"].append(dict(bg(w, JOB_GOP), id=5)), {}),
          ("x2-tep-workflow-9-manh-rest-8-manh", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_MANH]["strategy"]["matrix"].update(manh=list(range(9)))), {}),
          ("x2-ma-tran-hai-truc", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_MANH]["strategy"]["matrix"].update(os=["a"])), {}),
          ("x2-ma-tran-include", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_MANH]["strategy"]["matrix"].update(include=[{"manh": 0}])), {}),
          ("x2-ma-tran-khong-phai-danh-sach", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_MANH]["strategy"]["matrix"].update(manh="${{ fromJSON('[0]') }}")), {}),
          ("x2-ma-tran-gia-tri-5000-chu-so", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_MANH]["strategy"]["matrix"].update(manh=["9" * 5000])), {}),
          ("x7-ten-artifact-attempt-5000-chu-so", "X7", lambda w: w["artifacts"].append({"id": 6, "name": f"dau-job-{RUN}-{'9' * 5000}-{JOB_DU}", "digest": "sha256:" + "0" * 64, "expired": False}), {}),
          ("x2-job-dat-ten-rieng", "X2", lambda w: w.update(wf=lambda d: d["jobs"][JOB_GOP].update(name="gom")), {}),
          ("x2-tep-workflow-khong-co-jobs", "X2", lambda w: w.update(wf=lambda d: d.pop("jobs")), {}),
          ("x5-manh-vang-o-attempt-moi-nhat-du-co-ban-attempt-cu", "X5", lambda w: xoa(w, f"{JOB_MANH}-{RUN}-2-3"), LAI),
          ("x5-tep-manh-khong-doc-duoc", "X5", lambda w: w["kho"][f"{JOB_MANH}-{RUN}-1-0"].update({"manh-0.json": b'{"head": "cut'}), {}),
          ("x5-manh-khong-phai-object", "X5", lambda w: w["kho"][f"{JOB_MANH}-{RUN}-1-0"].update({"manh-0.json": b"[]"}), {}),
          ("x5-manh-thua-tep", "X5", lambda w: w["kho"][f"{JOB_MANH}-{RUN}-1-0"].update({"x.json": b"{}"}), {}),
          ("x5-manh-head-sai", "X5", lambda w: sua_tep(w, f"{JOB_MANH}-{RUN}-1-0", "manh-0.json", head="c" * 40), {}),
          ("x5-manh-khai-chi-so-khac", "X5", lambda w: sua_tep(w, f"{JOB_MANH}-{RUN}-1-0", "manh-0.json", manh=1), {}),
          ("x6-gom-cu-hon-manh", "X6", lambda w: (w["jobs"].remove(bg(w, JOB_GOP)), xoa(w, f"dau-job-{RUN}-2-{JOB_GOP}")), LAI),
          ("x6-job-vuot-attempt-cua-luot", "X6", lambda w: bg(w, JOB_DU).update(run_attempt=2), {}),
          ("x7-digest-vang", "X7", lambda w: ar(w, f"{JOB_MANH}-{RUN}-1-5").pop("digest"), {}),
          ("x7-digest-sai-dang", "X7", lambda w: ar(w, f"dau-job-{RUN}-1-{JOB_DU}").update(digest="md5:" + "0" * 32), {}),
          ("x7-artifact-ten-la", "X7", lambda w: w["artifacts"].append({"id": 6, "name": "khac", "digest": "sha256:" + "0" * 64, "expired": False}), {}),
          ("x7-ten-trung", "X7", lambda w: w["artifacts"].append(dict(ar(w, f"{JOB_THU}-{RUN}-1"), id=6)), {"att": 2}),
          ("x7-bien-nhan-cua-attempt-hien-tai", "X7", lambda w: w["artifacts"].append({"id": 6, "name": f"{JOB_THU}-{RUN}-1", "digest": "sha256:" + "0" * 64, "expired": False}), {}),
          ("x7-dau-cua-attempt-tuong-lai", "X7", lambda w: w["artifacts"].append({"id": 6, "name": f"dau-job-{RUN}-2-{JOB_DU}", "digest": "sha256:" + "0" * 64, "expired": False}), {}),
          ("x8-cron-lech", "X8", lambda w: w["ctx"].update(cron="0 0 * * *"), LICH), ("x8-schedule-cron-rong", "X8", lambda w: w["ctx"].update(cron=""), LICH),
          ("x8-su-kien-push", "X8", lambda w: None, {"su_kien": "push"}),
          ("x1-jobs-thieu-trang", "X1", lambda w: w["lech"].update(jobs=1), {}), ("x1-artifacts-thieu-trang", "X1", lambda w: w["lech"].update(artifacts=1), {}),
          ("x1-run-head-sha-lech", "X1: run.head_sha", lambda w: w["run"].update(head_sha="c" * 40), {}),
          ("x1-ten-kho-lech", "X1: run.repository.full_name", lambda w: w["run"]["repository"].update(full_name="o/khac"), {}),
          ("x1-id-kho-lech", "X1: run.repository.id", lambda w: w["run"]["repository"].update(id=8), {}),
          ("x1-run-id-lech", "X1: run.id", lambda w: w["run"].update(id=RUN + 1), {}), ("x1-run-attempt-lech", "X1: run.run_attempt", lambda w: w["run"].update(run_attempt=2), {}),
          ("x1-duong-dan-workflow-lech", "X1: run.path", lambda w: w["run"].update(path=".github/workflows/ci.yml"), {}),
          ("x1-ten-su-kien-lech", "X1: run.event", lambda w: w["run"].update(event="schedule"), {}),
          ("x1-started-at-sai-dang", "biên nhận xanh dựng ra KHÔNG hợp lệ", lambda w: bg(w, JOB_DU).update(started_at="hôm qua"), {})]
    AM += [(f"x1-rest-{_p}-{_t}", f"X1: rest/{_p}.json", lambda w, _p=_p, _k=_k: w[_k].add(_p), {}) for _p in ("run", "jobs", "artifacts")  # F01: ba trạng thái × ba điểm lõi
           for _t, _k in (("loi", "loi"), ("json-kem-dau-loi", "kem_loi"), ("vang", "vang"))]
    AM += [(f"x2-workflow-yaml-bo-phan-tich-vo-{_l}", f"X2: không lập được kiểm kê job từ tệp workflow tại checkout: ValueError: bộ phân tích YAML vỡ trên dữ liệu của tệp ({_l})",
            lambda w, _v=_v: w.update(wf=lambda d: wf_tho + b"\nthem: " + _v + b"\n"), {}) for _l, _v in YAML_VO_1460]
    # ── F02-R3: KHÔNG trần độ sâu. Trường DƯ lồng sâu (không luật X1–X8/C1–C12 nào dùng) ở run/jobs/artifacts/definition/mảnh GIỮ XANH + definition GIỮ measured
    # (đối chứng dương, qua `duong`: bên tiêu dùng đóng băng cho tập vi phạm rỗng); dấu thì ĐỎ vì schema dấu cấm trường dư. ──
    def ghi_chu(d): return json.loads('{"muc": ' * d + '"ghi chú hợp lệ"' + "}" * d)
    def manh_du(w, n, ten=f"{JOB_MANH}-{RUN}-1-3"):  # mảnh 3 mang ĐỦ hình của bên sản xuất cũ (chốt `_loi_mot_bien_nhan` chấp nhận) + ghi chú; digest REST tính lại
        sua_tep(w, ten, "manh-3.json", phien_ban=1, che_do=CHE_DO_AUDIT_DU, bat_dau="2026-11-21T10:00:00Z", ket_thuc="2026-11-21T10:30:00Z", ket_qua={"tk:3": "passed"}, ghi_chu=n)
        ar(w, ten).update(digest="sha256:" + bam_goi(w["kho"][ten]))
        return _loi_mot_bien_nhan(json.loads(w["kho"][ten]["manh-3.json"]), 3, SO_MANH, SHA) == []
    DU = {"run": lambda w, n: w["run"].update(ghi_chu=n), "jobs": lambda w, n: w["jobs"][0].update(ghi_chu=n), "artifacts": lambda w, n: w["artifacts"][0].update(ghi_chu=n),
          "definition": lambda w, n: w["definition"].update(ghi_chu=n), "manh": manh_du}
    def du_xanh(diem):
        ra = []
        for d in (60, 64, 70, 500):
            w = luot()
            ra.append(DU[diem](w, ghi_chu(d)) is not False and duong(w))
        return ra == [True] * 4
    for _p in DU: them(f"wp1460-thu-duong-truong-du-long-sau-{_p}", lambda _p=_p: du_xanh(_p))
    AM += [("x4-dau-truong-du-long-sau", "X4", lambda w: sua_tep(w, f"dau-job-{RUN}-1-{JOB_GOP}", "dau-job.json", ghi_chu=ghi_chu(70)), {})]
    # Ghim TỪNG chỗ dựng `ly_do` từ giá trị thu được vào `_gt_du` (list/dict ⇒ tên kiểu). Chỉ ghim VĂN BẢN: sau khi tệp ĐÃ đọc được, `repr` ở các chỗ này không
    # tới được giới hạn trên nền đã đo (xem ca quét); tính KHÔNG ĐỆ QUY đo ở `wp1460-thu-gia-tri-ly-do-khong-de-quy`.
    AM += [("x1-run-id-la-danh-sach", "X1: run.id <list> khác context", lambda w: w["run"].update(id=[RUN]), {}),
           ("x3-ket-luan-la-object", f"X3: job {M3!r}: kết luận REST của attempt mới nhất là <dict>", lambda w: bg(w, M3).update(conclusion={"a": 1}), {}),
           ("x5-head-la-danh-sach", "X5: mảnh 3: head <list> khác SHA", lambda w: sua_tep(w, f"{JOB_MANH}-{RUN}-1-3", "manh-3.json", head=[SHA]), {}),
           ("x5-manh-la-danh-sach", "X5: mảnh 3: tệp khai manh <list>", lambda w: sua_tep(w, f"{JOB_MANH}-{RUN}-1-3", "manh-3.json", manh=[3]), {}),
           ("x7-digest-la-danh-sach", f"X7: artifact {f'dau-job-{RUN}-1-{JOB_GOP}'!r}: digest REST vắng/sai dạng: <list>", lambda w: ar(w, f"dau-job-{RUN}-1-{JOB_GOP}").update(digest=["x"]), {})]
    def gt_khong_de_quy():
        x = [0]
        for _ in range(200000): x = [x]  # sâu hơn mọi giới hạn đệ quy: `repr(x)` ném RecursionError
        return [_gt_du(v) for v in (x, {"a": x}, "a", 7, 1.5, True, None)] == ["<list>", "<dict>", "'a'", "7", "1.5", "True", "None"]
    them("wp1460-thu-gia-tri-ly-do-khong-de-quy", gt_khong_de_quy)

    def quet_bien(dat, thu_gia=None, ten=None, loi_goc=None):
        """F02-R3 (ca có ĐO): quét độ sâu quanh GIỚI HẠN ĐỌC của bộ phân tích JSON trên CHÍNH nền đang chạy (tìm nhị phân, không ghi cứng số). Ở MỌI độ sâu lệnh thu
        phải thoát 1 + biên nhận không xanh hợp lệ; và ÍT NHẤT MỘT độ sâu phải làm `is_valid` THẬT của jsonschema NÉM trong lệnh thu (dấu trong `dang` còn lại ⇔ lời
        gọi không trả về) — quét mà không chạm giới hạn thì ca không đo gì ⇒ ĐỎ."""
        import jsonschema
        lo, hi = 1, 1 << 20
        while lo < hi:
            m = (lo + hi + 1) // 2
            lo, hi = (m, hi) if _doc_json_du(b"[" * m + b"]" * m, tho=True) is not None else (lo, m - 1)
        goc, dang, tran, dat_het = jsonschema.Draft202012Validator.is_valid, [], 0, True
        def do(self, x):
            dang.append(0)
            r = goc(self, x)
            dang.pop()
            return r
        jsonschema.Draft202012Validator.is_valid = do
        so, loi = 0, None
        try:
            for d in range(lo - 40, lo + 3):
                w = luot()
                dat(w, "[" * d + "0" + "]" * d)
                rc, bn, _ = thu_gia(thu, w) if thu_gia else thu(w)
                tran, dang[:] = tran + bool(dang), []
                dat_het = dat_het and rc == 1 and bn is not None and V["bien_nhan"].is_valid(bn) and bn["ok"] is False
                so += 1
        except Exception as e:  # wp1521 1c: ghi lớp lỗi, không coi thiếu phép đo là đạt
            loi = type(e).__name__
            if loi_goc is not None: loi_goc.append(e)
        finally:
            jsonschema.Draft202012Validator.is_valid = goc
        return dict(tran=tran, dat_het=dat_het, so_do_sau=so, loi=loi)
    _td0 = f"dau-job-{RUN}-1-{JOB_DU}"
    for _t, _f in (("dau-job", lambda w, s: w["kho"][_td0].update({"dau-job.json": w["kho"][_td0]["dau-job.json"].replace(json.dumps(CAY).encode(), s.encode())})),
                   ("bien-nhan-xanh", lambda w, s: (bg(w, JOB_DU).update(started_at="@SAU@"), w.update(thay=('"@SAU@"', s))))):
        _KHE_DO.setdefault("quet", {})[_t] = lambda thu_gia=None, loi_goc=None, _f=_f, _t=_t: quet_bien(_f, thu_gia, _t, loi_goc)
        them(f"wp1460-thu-quet-bien-de-quy-{_t}", lambda _t=_t: quyet_khe_1460(do_khe_1460([_t])[_t], "wp1460-thu-quet-bien-de-quy-" + _t))

    def hinh_do_bo_kiem_tran():
        """F02-R3: hình KHÔNG XANH không mang giá trị lồng nào từ đầu vào ⇒ không ĐẦU VÀO nào đẩy `is_valid` của nó tới giới hạn. Ca này đẩy bằng SCHEMA tự tham
        chiếu (bộ kiểm đệ quy vô hạn trên hình không xanh): lệnh thu vẫn thoát 1 và ghi biên nhận hợp lệ theo schema ĐÓNG BĂNG, hai mốc thu được ghi null."""
        def vong(t):
            S = json.loads((THU_MUC_HOP_DONG / "bien_nhan_audit.v1.schema.json").read_text(encoding="utf-8"))
            S["$defs"]["su_kien_khong_xanh"] = {"$ref": "#/$defs/su_kien_khong_xanh"}
            (t / "hd").mkdir()
            (t / "hd" / "bien_nhan_audit.v1.schema.json").write_text(json.dumps(S), encoding="utf-8")
            return t / "hd"
        w = luot(tao="2026-11-21T19:31:12Z", **LICH)
        bg(w, M3).update(conclusion="failure")
        rc, bn, _ = thu(dict(w, hd=vong))
        return rc == 1 and bn is not None and V["bien_nhan"].is_valid(bn) and bn["ok"] is False and (bn["su_kien"]["khung_danh_nghia_utc"], bn["su_kien"]["run_created_at"]) == (None, None)
    them("wp1460-thu-hinh-khong-xanh-bo-kiem-tran-de-quy-van-ghi", hinh_do_bo_kiem_tran)
    def ten_job_la(k):  # F02-R2: job THỪA tên `k` khớp ở cả ba nơi (YAML, REST jobs, REST artifacts) ⇒ lệnh thu đi tới chỗ dựng ĐƯỜNG DẪN từ tên ấy
        def sua(w):
            w.update(wf=lambda d: d["jobs"].update({k: {"runs-on": "ubuntu-latest"}}))
            w["jobs"].append(dict(bg(w, JOB_DU), name=k, id=5))
            w["artifacts"].append({"id": 6, "name": f"dau-job-{RUN}-1-{k}", "digest": "sha256:" + "0" * 64, "expired": False})
        return "X4: artifact %r tải về phải có đúng một tệp 'dau-job.json', thấy None" % f"dau-job-{RUN}-1-{k}", sua
    AM += [("x4-ten-job-chua-nul-khong-thanh-duong-dan", *ten_job_la("a\0b"), {}),
           ("x2-ten-job-khong-ma-hoa-duoc-utf8", "X2: không lập được kiểm kê job từ tệp workflow tại checkout: UnicodeEncodeError", ten_job_la("a\udcffb")[1], {})]
    AM += [("khong-nap-duoc-schema-dong-bang", "KHÔNG ĐO ĐƯỢC", lambda w: w.update(hd=lambda t: t / "khong-co"), {"tao": "2026-11-21T19:31:12Z", **LICH})]
    T999, nam_khong_dem = "0999-11-21T19:31:12Z", datetime.datetime(999, 1, 1).strftime("%Y") != "0999"  # F02: glibc không đệm năm < 1000
    if nam_khong_dem:
        them("wp1460-thu-am-x8-nam-999-khung-khong-bieu-dien-duoc-ghi-null-giu-moc-rest", lambda: am("X8: khung", lambda w: None, tao=T999, **LICH)
             and vong_kin(lambda w: None, "schedule", CRON_DOT_BIEN_DU, T999, tao=T999, **LICH))

    def hinh_do_kiem_lai():
        """F02: hình KHÔNG XANH cũng kiểm theo schema ĐANG DÙNG trước khi ghi. Schema chặt hơn (khung của hình không xanh chỉ nhận null) ⇒ hai
        mốc thu được ghi null kèm lý do; đối chứng với schema đóng băng: cùng lượt ấy GIỮ khung tính được."""
        def chat(t):
            S = json.loads((THU_MUC_HOP_DONG / "bien_nhan_audit.v1.schema.json").read_text(encoding="utf-8"))
            S["$defs"]["su_kien_khong_xanh"]["properties"]["khung_danh_nghia_utc"] = {"type": "null"}
            (t / "hd").mkdir()
            (t / "hd" / "bien_nhan_audit.v1.schema.json").write_text(json.dumps(S), encoding="utf-8")
            return t / "hd"
        ra = []
        for hd in (None, chat):
            w = luot(tao="2026-11-21T19:31:12Z", **LICH)
            bg(w, M3).update(conclusion="failure")
            rc, bn, _ = thu(dict(w, hd=hd))
            ra.append(rc == 1 and V["bien_nhan"].is_valid(bn) and (bn["su_kien"]["khung_danh_nghia_utc"], bn["su_kien"]["run_created_at"], any("không xanh dựng ra KHÔNG hợp lệ" in x for x in bn["ly_do"])))
        return ra == [("2026-11-21T19:17:00Z", "2026-11-21T19:31:12Z", False), (None, None, True)]
    them("wp1460-thu-hinh-khong-xanh-kiem-schema-truoc-khi-ghi", hinh_do_kiem_lai)
    AM += [(f"x3-job-truoc-{_kl}", "X3", lambda w, _kl=_kl: bg(w, M3).update(conclusion=_kl), {}) for _kl in ("failure", "cancelled", "timed_out", "skipped")]
    for _bt_, _kw, _tj in (("hien-tai", {}, JOB_GOP), ("attempt-1-cua-job-khong-chay-lai", {"att": 2}, JOB_DU)):  # X4: dấu attempt hiện tại VÀ dấu attempt 1 trong lượt attempt 2
        _td = f"dau-job-{RUN}-1-{_tj}"
        AM += [(f"x4-dau-{_t}-{_bt_}", "X4", _f, _kw) for _t, _f in (
            ("vang", lambda w, _td=_td: xoa(w, _td)), ("trung", lambda w, _td=_td: w["artifacts"].append(dict(ar(w, _td), id=6))),
            ("thu-muc-thua-tep", lambda w, _td=_td: w["kho"][_td].update({"x.json": b"{}"})),
            ("sai-schema", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", schema="dau_job.v2")), ("sai-run-id", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", run_id=RUN + 1)),
            ("sai-attempt", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", run_attempt=2)), ("sai-khoa-job", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", khoa_job="khac")),
            ("sai-su-kien-sha", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", su_kien_sha="c" * 40)),
            ("sai-checkout-sha", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", checkout_sha="c" * 40)),
            ("tree-lech", lambda w, _td=_td: sua_tep(w, _td, "dau-job.json", checkout_tree="c" * 40)))]
    def rac(nd):  # mọi tệp REST là rác: vẫn thoát 1 và ghi biên nhận không xanh hợp lệ, không ném
        def truoc(t):
            (t / "rest").mkdir()
            for ten in ("run", "jobs", "artifacts", "definition"): (t / "rest" / f"{ten}.json").write_bytes(nd)
        rc, bn, _ = thu(luot(), truoc)
        return rc == 1 and bn is not None and V["bien_nhan"].is_valid(bn) and bn["ok"] is False and bn["su_kien"]["run_created_at"] is None
    them("wp1460-thu-am-x1-rest-la-rac", lambda: all(rac(x) for x in (b'"x"', b"[]", b"{}", b"null", b"\xff", b"5", b"[" * 200000, b'[{"total_count": 1, "jobs": [5], "artifacts": [5]}]',
                                                                       b'{"id": [], "repository": 5, "created_at": 5, "sha": 5, "content": 5, "path": []}')))
    for _t, _tag, _f, _kw in AM:
        them(f"wp1460-thu-am-{_t}", lambda _tag=_tag, _f=_f, _kw=_kw: am(_tag, _f, **_kw))
    for _t, _f, _a in (("run-loi", lambda w: w["loi"].add("run"), ("workflow_dispatch", None, None, {})),
                       ("created-at-thieu", lambda w: w["run"].pop("created_at"), ("workflow_dispatch", None, None, {})),
                       ("created-at-sai-dang", lambda w: w["run"].update(created_at="2026-11-21 09:59:50"), ("workflow_dispatch", None, None, {})),
                       ("created-at-ngay-khong-ton-tai", lambda w: w["run"].update(created_at="2026-02-30T00:00:00Z"), ("workflow_dispatch", None, None, {})),
                       ("schedule-khong-biet-khung", lambda w: w["loi"].add("run"), ("schedule", CRON_DOT_BIEN_DU, None, LICH)),
                       ("su-kien-push-giu-moc-rest", lambda w: None, ("push", None, "2026-11-21T09:59:50Z", {"su_kien": "push"}))):
        them(f"wp1460-thu-vong-kin-{_t}", lambda _f=_f, _a=_a: vong_kin(_f, _a[0], _a[1], _a[2], **_a[3]))
    for _t, _ds in (("thieu-github-sha", {"sha_su_kien": None}), ("github-sha-rong", {"sha_su_kien": ""}), ("github-sha-la-ten-nhanh", {"sha_su_kien": "master"}),
                     ("run-id-khong-phai-so", {"run_id": "abc"}), ("run-id-0", {"run_id": "0"}), ("run-attempt-rong", {"run_attempt": ""}), ("id-kho-khong-phai-so", {"kho_id": "x"}),
                     ("ten-kho-sai-dang", {"kho": "khong-co-gach-cheo"}), ("workflow-ref-tro-tep-khac", {"workflow_ref": "o/r/.github/workflows/ci.yml@refs/heads/x"}),
                     ("ten-su-kien-rong", {"su_kien": ""}), ("ref-vang", {"ref": None}), ("ref-rong", {"ref": ""}), ("ref-khong-ma-hoa-duoc-utf8", {"ref": "refs/heads/\udcff"}), ("cron-vang", {"cron": None}), ("kem-co-lenh-khac", {"chay": True})):
        them(f"wp1460-thu-doi-so-{_t}-thoat-2-khong-ghi", lambda _ds=_ds: doi_so(**_ds))
    # ── Nghiệm thu 4: trình tự bước theo `if` của CHÍNH YAML; thân bước REST và thân bước dấu chạy THẬT (ngoài Windows). ──
    them("wp1460-buoc-truoc-hong-thi-buoc-7-11-van-chay", lambda: _buoc_chay(_bt(wd0), set()) == list(range(11)) and all(
        _buoc_chay(_bt(wd0), {h}) == sorted(set(range(h + 1)) | set(range(6, 11))) for h in range(11)))
    them("wp1460-job-truoc-do-thi-job-thu-van-chay", lambda: wd0["jobs"][JOB_THU].get("if") == "always()" and all("if" not in wd0["jobs"][n] for n in (JOB_DU, JOB_MANH, JOB_GOP)))

    def cli_that(w, buoc=None, vo=None):
        """Bước 10 chạy thành TIẾN TRÌNH CON theo cách Actions làm: biểu thức thay NGUYÊN VĂN vào thân, còn giá trị `env` là DỮ LIỆU. Có `vo` ⇒ thân
        chạy THẬT bằng bash (`python` trỏ về tệp này); không ⇒ tách bằng `shlex`, `"$BIẾN"` lấy từ `env` (chạy được trên mọi nền). Trả (mã thoát, biên nhận | None, stdout)."""
        buoc = buoc or _bt(wd0)[9]
        def nx(s):
            for a, b in DOI_SO_THU: s = s.replace(f"{_GH}{b} }}}}", w["ctx"][a.replace("-", "_")])
            return s
        than, mt, tep = nx(buoc["run"]), {k: nx(v) for k, v in buoc.get("env", {}).items()}, str(pathlib.Path(__file__).resolve())
        lenh = [vo, "-e", "-c", 'python() { shift; "$WP_PY" "$WP_TEP" "$@"; }\n' + than] if vo else [sys.executable, tep] + [mt[x[1:]] if x[:1] == "$" else x for x in shlex.split(than)[2:]]
        with tempfile.TemporaryDirectory(prefix="wp1460-cli-") as t:
            ghi(w, pathlib.Path(t))
            r = subprocess.run(lenh, cwd=t, capture_output=True, text=True, encoding="utf-8", timeout=120,
                               env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", WP_PY=sys.executable, WP_TEP=tep, **mt))
            return r.returncode, _doc_json_du(pathlib.Path(t, _bt(wd0)[10]["with"]["path"])), r.stdout

    def cli_luot_dau():
        w, b = luot(), _bt(wd0)[9]
        rc, bn, out = cli_that(w)
        return shlex.split(b["run"])[:2] == ["python", ".claude/dev/ci_dang_ky_test.py"] and "${{" not in b["run"] and rc == 0 and out.splitlines()[-1:] == [dong_duong(w)] \
            and V["bien_nhan"].is_valid(bn) and bn["ok"] is True

    def cli_nam_1():
        """F02: `run.created_at` năm 0001 — phép trừ ngày của khung TRÀN. Tiến trình con vẫn thoát 1 và ghi biên nhận hợp lệ: khung null, mốc REST giữ nguyên."""
        w = luot(tao="0001-01-01T00:00:00Z", **LICH)
        rc, bn, _ = cli_that(w)
        return rc == 1 and V["bien_nhan"].is_valid(bn) and any(x.startswith("X8: khung") for x in bn["ly_do"]) and bn["su_kien"] == {
            "ten": "schedule", "sha": SHA, "ref": w["ctx"]["ref"], "cron": CRON_DOT_BIEN_DU, "khung_danh_nghia_utc": None, "run_created_at": "0001-01-01T00:00:00Z"}

    def con(ten, lop):
        """F02 (toàn phần): chạy ca `ten` trong TIẾN TRÌNH CON. True = ca đạt. False = ca đỏ, HOẶC lệnh thu VỠ bằng đúng lớp ngoại lệ `lop` — hình dạng hỏng
        mà chốt của ca ấy canh. Kết cục nào khác ⇒ ném (lỗi vô can KHÔNG được tính là ca đỏ)."""
        if "quet-bien-de-quy-" in ten:
            q = quyet_khe_1460(do_khe_1460([ten.split("quet-bien-de-quy-")[1]])[ten.split("quet-bien-de-quy-")[1]], "wp1460-con-khong-vo-" + ten[7:])
            if q is not True: return q
        r = subprocess.run([sys.executable, "-B", "-c", CON_1460, str(pathlib.Path(__file__).resolve()), str(WF_DOT_BIEN_DU), str(CI_WORKFLOW), str(THU_MUC_HOP_DONG), ten, lop],
                           capture_output=True, timeout=300, env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
        if r.returncode not in (0, 1, 3, 5):
            raise RuntimeError(f"tiến trình con của ca {ten}: mã thoát {r.returncode}: {r.stderr.decode('utf-8', 'replace')}")
        return r.returncode == 0
    for _t, _lop in (("thu-am-x1-rest-la-rac", "RecursionError"), ("thu-am-x2-ma-tran-gia-tri-5000-chu-so", "ValueError"), ("thu-am-x7-ten-artifact-attempt-5000-chu-so", "ValueError"),
                     ("thu-doi-so-ref-khong-ma-hoa-duoc-utf8-thoat-2-khong-ghi", "UnicodeEncodeError"), ("thu-am-x4-ten-job-chua-nul-khong-thanh-duong-dan", "ValueError"),
                     ("thu-am-x2-ten-job-khong-ma-hoa-duoc-utf8", "UnicodeEncodeError"), ("thu-hinh-khong-xanh-bo-kiem-tran-de-quy-van-ghi", "RecursionError"),
                     ("thu-gia-tri-ly-do-khong-de-quy", "RecursionError")) + (("thu-quet-bien-de-quy-dau-job", "RecursionError"), ("thu-quet-bien-de-quy-bien-nhan-xanh", "RecursionError")) + tuple(
                         (f"thu-am-x2-workflow-yaml-bo-phan-tich-vo-{_l}", _l) for _l, _ in YAML_VO_1460):
        them(f"wp1460-con-khong-vo-{_t}", lambda _t=_t, _lop=_lop: con("wp1460-" + _t, _lop))
    them("wp1460-cli-yaml-that-luot-dau-xanh", cli_luot_dau)
    them("wp1460-cli-schedule-nam-0001-khung-tran-van-ghi-bien-nhan-hop-le", cli_nam_1)
    if not nen_la_windows():
        vo = tim_bash_nen()

        def buoc_rest(w, wf_sha="d" * 40, thieu=()):
            """Thân bước 9 lấy TỪ YAML, chạy bằng bash với `gh` giả giữ trạng thái. Trả hàm `truoc(t)` cho `thu`, và nhật ký lời gọi."""
            nk, goc = [], f"repos/o/r/actions/runs/{RUN}"
            def truoc(t):
                kho = t / "gh-gia"
                kho.mkdir()
                (kho / "gh").write_text(GH_GIA, encoding="utf-8")
                (kho / "gh").chmod(0o755)
                nua = len(w["jobs"]) // 2  # hai trang: bỏ `--paginate --slurp` là chỉ thấy trang đầu
                tt = {goc: {"don": w["run"]}, goc + "/jobs?filter=all&per_page=100": {"trang": [{"total_count": len(w["jobs"]), "jobs": x} for x in (w["jobs"][:nua], w["jobs"][nua:])]},
                      goc + "/artifacts?per_page=100": {"trang": [{"total_count": len(w["artifacts"]), "artifacts": w["artifacts"]}]},
                      f"repos/o/r/contents/{_WF_DU_REL}?ref={wf_sha}": {"don": w["definition"]}}
                (kho / "trang-thai.json").write_text(json.dumps({k: v for k, v in tt.items() if k not in [goc + x for x in thieu]}), encoding="utf-8")
                r = subprocess.run([vo, "-e", "-c", _bt(wd0)[8]["run"]], cwd=t, capture_output=True, text=True, timeout=60,
                                   env=dict(os.environ, PATH=str(kho) + os.pathsep + os.environ.get("PATH", ""), GH_GIA_KHO=str(kho), GH_TOKEN="x", KHO="o/r", RUN_ID=str(RUN), WF_SHA=wf_sha))
                nk.extend([r.returncode, sorted(p.name for p in (t / "rest").iterdir())] + [json.loads(x)[-1] for x in (kho / "nhat-ky").read_text(encoding="utf-8").splitlines()])
            return truoc, nk, [goc, goc + "/jobs?filter=all&per_page=100", goc + "/artifacts?per_page=100"]

        def rest_that_xanh():
            w = luot()
            truoc, nk, goi = buoc_rest(w)
            return duong(w, truoc=truoc) and nk == [0, ["artifacts.json", "definition.json", "jobs.json", "run.json"]] + goi + [f"repos/o/r/contents/{_WF_DU_REL}?ref=" + "d" * 40]

        def rest_that_jobs_loi():
            w = luot()
            truoc, nk, goi = buoc_rest(w, thieu=("/jobs?filter=all&per_page=100",))
            rc, bn, _ = thu(w, truoc)
            return rc == 1 and V["bien_nhan"].is_valid(bn) and any(x.startswith("X1: rest/jobs.json") for x in bn["ly_do"]) and nk[:2] == [0, ["artifacts.json", "definition.json", "jobs.loi", "run.json"]] and len(nk) == 6

        def rest_that_wf_sha_vang():
            w = luot()
            w["ctx"].update(workflow_sha="")
            truoc, nk, goi = buoc_rest(w, wf_sha="")
            return duong(w, canh=["C10"], dd="not_measured", ws=None, truoc=truoc) and nk == [0, ["artifacts.json", "jobs.json", "run.json"]] + goi

        def dau_that():
            """Thân bước dấu lấy TỪ YAML, chạy trong một kho git thật: dấu đúng `dau_job_v1`, SHA và tree bằng `git rev-parse`."""
            with tempfile.TemporaryDirectory(prefix="wp1460-dau-") as d:
                def git(*a): return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, timeout=60, env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)).stdout.strip()
                git("init", "-q")
                git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "a")
                r = subprocess.run([vo, "-e", "-c", _bt(wd0)[_vd(wd0, JOB_THU)]["run"]], cwd=d, capture_output=True, text=True, timeout=60,
                                   env=dict(os.environ, KHOA_JOB="dot-bien-manh-3", RUN_ID="7", RUN_ATTEMPT="2", SU_KIEN_SHA=SHA))
                dau = _doc_json_du(pathlib.Path(d, "dau-job.json"))
                return r.returncode == 0 and V["dau_job"].is_valid(dau) and dau == {"schema": "dau_job.v1", "khoa_job": "dot-bien-manh-3", "run_id": 7, "run_attempt": 2, "su_kien_sha": SHA,
                                                                                   "checkout_sha": git("rev-parse", "HEAD"), "checkout_tree": git("rev-parse", "HEAD^{tree}")}
        them("wp1460-buoc-rest-that-gh-gia-roi-thu-xanh", rest_that_xanh)
        them("wp1460-buoc-rest-that-mot-diem-loi-khong-dung-giua-chung", rest_that_jobs_loi)
        them("wp1460-buoc-rest-that-workflow-sha-vang-khong-goi-definition", rest_that_wf_sha_vang)
        them("wp1460-buoc-dau-that-ghi-dau-job-v1", dau_that)

        def thu_ref(ref, buoc=None):
            w = luot()
            w["ctx"].update(ref=ref, workflow_ref=f"o/r/{_WF_DU_REL}@{ref}")
            rc, bn, _ = cli_that(w, buoc, vo)
            return rc == 0 and V["bien_nhan"].is_valid(bn) and bn["ok"] is True and (bn["su_kien"]["ref"], bn["workflow"]["workflow_ref"]) == (ref, w["ctx"]["workflow_ref"])
        ref_la, cu = 'refs/heads/release"candidate$USD', {"run": _bt(wd0)[9]["run"]}  # tên nhánh HỢP LỆ theo git, chỉ là dữ liệu; `cu` = bước dạng nội suy cũ
        for _a, _b in DOI_SO_THU: cu["run"] = noi_suy(cu["run"], _a, _b)
        them("wp1460-buoc-thu-that-ref-can-quote-giu-nguyen-con-dang-noi-suy-cu-lam-mat", lambda: thu_ref(ref_la) and thu_ref("refs/heads/agent/x", cu) and not thu_ref(ref_la, cu)
             and "${{" not in _bt(wd0)[9]["run"] and subprocess.run(["git", "check-ref-format", ref_la], capture_output=True).returncode == 0)
    for _t, _f in ca_wp1521().items(): them(_t, _f)
    if chi is not None and not callable(chi) and chi not in ds:
        raise KeyError(f"không có ca wp1460 {chi!r}")
    return {t: (v if (v := f()) is BO_QUA_1460 else bool(v)) for t, f in ds.items() if chi is None or (chi(t) if callable(chi) else t == chi)}


# ══ wp1460 Nghiệm thu 7: đột biến riêng cho MỖI chốt mới. Mỗi đột biến = thay văn bản trong phần mã TRƯỚC bảng này, ghi ra BẢN SAO
# tạm (tên tệp riêng, tắt bytecode), nạp thành module rồi gọi ĐÚNG ca đích. GIẾT ⇔ ca đích ném `TinHieuChotCa` mang tên nó. ══
def phan_hang_dot_bien(chay, ca, lop):
    """`GIET` ⇔ `chay(ca)` ném ĐÚNG lớp tín hiệu `lop` với `args == (ca,)`. Ngoại lệ khác — kể cả `AssertionError` thường hay tín
    hiệu mang tên ca KHÁC — là `TIN_DUNG_GIA`; không ném là `SONG`."""
    try:
        chay(ca)
    except Exception as e:  # noqa: BLE001 — phân hạng theo LỚP + tên ca, không theo «có ném hay không»
        return "GIET" if type(e) is lop and e.args == (ca,) else f"TIN_DUNG_GIA ({type(e).__name__}: {e})"
    return "SONG"


def nap_ban_sao(nguon, thu_muc, ten):
    """Nạp `nguon` thành module từ tệp TẠM mang tên riêng `ten` (không ghi `.pyc`, xoá cache import); hằng đường dẫn trỏ về kho thật."""
    p = pathlib.Path(thu_muc, f"ci_dang_ky_ban_sao_{ten}.py")
    p.write_text(nguon, encoding="utf-8")
    cu, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        importlib.invalidate_caches()
        spec = importlib.util.spec_from_file_location(p.stem, p)
        M = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(M)
    finally:
        sys.dont_write_bytecode = cu
    M.WF_DOT_BIEN_DU, M.CI_WORKFLOW, M.THU_MUC_HOP_DONG = WF_DOT_BIEN_DU, CI_WORKFLOW, THU_MUC_HOP_DONG
    M._NHO_1460.update(_NHO_1460)
    return M


def dot_bien_wp1460(bang=None):
    """Chạy bảng đột biến. Trả [(tên, ca đích, hạng mong đợi, hạng đo được)]; `KHONG_AP_DUOC` khi văn bản cũ không xuất hiện ĐÚNG MỘT lần."""
    dau, moc, duoi = pathlib.Path(__file__).read_text(encoding="utf-8").partition("\nDOT_BIEN_WP1460 = [")
    ra = []
    with tempfile.TemporaryDirectory(prefix="wp1460-dot-bien-") as t:
        for i, (ten, sua, ca, mong) in enumerate(DOT_BIEN_WP1460 if bang is None else bang):
            moi = dau if moc else None
            for cu, thay in sua:
                moi = moi.replace(cu, thay) if moi is not None and moi.count(cu) == 1 else None
            if moi is None:
                ra.append((ten, ca, mong, "KHONG_AP_DUOC"))
                continue
            try:
                M = nap_ban_sao(moi + moc + duoi, t, f"{i}_{re.sub(r'[^a-z0-9]', '_', ten)}")
            except Exception as e:  # noqa: BLE001 — bản sao không nạp được là lỗi vô can, KHÔNG phải giết
                ra.append((ten, ca, mong, f"TIN_DUNG_GIA (nạp: {type(e).__name__})"))
                continue
            ra.append((ten, ca, mong, phan_hang_dot_bien(M.chay_ca_dich, ca, M.TinHieuChotCa)))
    return ra


DOT_BIEN_WP1460 = [
    # (tên, ((văn bản cũ, văn bản mới), …), ca đích, hạng mong đợi). Mục 6 — từng điểm của chốt hình dạng:
    ("m6-dung-bon-job", (("set(jobs) != set(KHOA_DAU) or", "set(KHOA_DAU) - set(jobs) or"),), "wp1460-them-job-thu-nam-do", "GIET"),
    ("m6-bo-job-thu", (("set(jobs) != set(KHOA_DAU) or", "{JOB_DU, JOB_MANH, JOB_GOP} - set(jobs) or"),
                       ("zip((JOB_MANH, JOB_GOP, JOB_THU), _job_manh_gop(goc))", "zip((JOB_MANH, JOB_GOP), _job_manh_gop(goc))")), "wp1460-bo-job-thu-do", "GIET"),
    ("m6-vi-tri-cap-dau-job-cu-doi-qua-setup-python", (("if ten in KHOA_DAU and not _bang_kieu(steps[i + 2:i + 4]", "if ten == JOB_THU and not _bang_kieu(steps[i + 2:i + 4]"),),
     "wp1460-doi-cap-dau-qua-setup-python-dot-bien-gop-do", "GIET"),
    ("m6-vi-tri-cap-dau-job-thu-doi-qua-setup-python", (("if ten in KHOA_DAU and not _bang_kieu(steps[i + 2:i + 4]", "if ten in KHOA_DAU and ten != JOB_THU and not _bang_kieu(steps[i + 2:i + 4]"),),
     "wp1460-doi-cap-dau-qua-setup-python-bien-nhan-audit-do", "GIET"),
    ("m6-needs", (('"needs": [JOB_DU, JOB_MANH, JOB_GOP], "if"', '"needs": [JOB_MANH, JOB_GOP], "if"'),), "wp1460-job-thu-bo-needs-dot-bien-du-do", "GIET"),
    ("m6-if-muc-job", (('[JOB_DU, JOB_MANH, JOB_GOP], "if": "always()", "runs-on"', '[JOB_DU, JOB_MANH, JOB_GOP], "runs-on"'),), "wp1460-job-thu-bo-if-do", "GIET"),
    ("m6-quyen", (('"permissions": {"contents": "read", "actions": "read"},', '"permissions": {"contents": "write", "actions": "read"},'),), "wp1460-job-thu-quyen-ghi-contents-do", "GIET"),
    ("m6-timeout", (('"runs-on": "ubuntu-latest", "timeout-minutes": 10,\n           "permissions"', '"runs-on": "ubuntu-latest", "timeout-minutes": 360,\n           "permissions"'),),
     "wp1460-job-thu-timeout-do", "GIET"),
    ("m6-if-buoc-7", (('dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_VE_DU)})', 'dict(uses="actions/download-artifact@v4", **{"with": dict(TAI_VE_DU)})'),),
     "wp1460-job-thu-buoc-7-bo-if-do", "GIET"),
    ("m6-if-buoc-8", (('dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_DAU_DU)})', 'dict(uses="actions/download-artifact@v4", **{"with": dict(TAI_DAU_DU)})'),),
     "wp1460-job-thu-buoc-8-bo-if-do", "GIET"),
    ("m6-if-buoc-9", (('không dừng giữa chừng)", "if": "always()",', 'không dừng giữa chừng)",'),), "wp1460-job-thu-buoc-9-bo-if-do", "GIET"),
    ("m6-if-buoc-10", (('"name": "thu biên nhận audit (wp1460)", "if": "always()",', '"name": "thu biên nhận audit (wp1460)",'),), "wp1460-job-thu-buoc-10-bo-if-do", "GIET"),
    ("m6-if-buoc-11", (('BUOC_TAI_BIEN_NHAN_DU = {"if": "always()", "uses"', 'BUOC_TAI_BIEN_NHAN_DU = {"uses"'),), "wp1460-job-thu-buoc-11-bo-if-do", "GIET"),
    ("m6-co-buoc-5-setup-python", (('"steps": dau(JOB_THU) + pip + [', '"steps": dau(JOB_THU)[:-1] + pip + ['),), "wp1460-job-thu-bo-setup-python-do", "GIET"),
    ("m6-co-buoc-6-pip", (('"steps": dau(JOB_THU) + pip + [', '"steps": dau(JOB_THU) + ['),), "wp1460-job-thu-bo-buoc-pip-do", "GIET"),
    ("m6-co-buoc-7-tai-manh", (('[dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_VE_DU)}),\n', "[\n"),), "wp1460-job-thu-bo-tai-manh-do", "GIET"),
    ("m6-co-buoc-8-tai-dau", (('dict(lv, uses="actions/download-artifact@v4", **{"with": dict(TAI_DAU_DU)}), dict(BUOC_REST_DU)', "dict(BUOC_REST_DU)"),), "wp1460-job-thu-bo-buoc-tai-dau-do", "GIET"),
    ("m6-co-buoc-9-rest", (("dict(BUOC_REST_DU), dict(BUOC_THU_DU),", "dict(BUOC_THU_DU),"),), "wp1460-job-thu-bo-buoc-rest-do", "GIET"),
    ("m6-co-buoc-10-thu", (("dict(BUOC_REST_DU), dict(BUOC_THU_DU),", "dict(BUOC_REST_DU),"),), "wp1460-job-thu-bo-buoc-thu-do", "GIET"),
    ("m6-co-buoc-11-tai-bien-nhan", (("dict(BUOC_THU_DU),\n                                          dict(BUOC_TAI_BIEN_NHAN_DU)]}", "dict(BUOC_THU_DU)]}"),), "wp1460-job-thu-bo-buoc-tai-bien-nhan-do", "GIET"),
    ("m6-cap-dau-co-o-moi-job", (("ra += [b, json.loads(json.dumps(BUOC_KIEM_HEAD))] + _buoc_dau(ten)", "ra += [b, json.loads(json.dumps(BUOC_KIEM_HEAD))]"),
                                 ("if ten in KHOA_DAU and not _bang_kieu(steps[i + 2:i + 4]", "if False and not _bang_kieu(steps[i + 2:i + 4]")), "wp1460-hinh-bo-cap-dau-moi-job-do", "GIET"),
    ("m6-ten-artifact-bien-nhan", (('"name": "bien-nhan-audit-" + _LUOT_DU,', '"name": "bien-nhan-audit-" + _RUN_DU,'),), "wp1460-job-thu-ten-bien-nhan-khong-attempt-do", "GIET"),
    ("m6-ten-artifact-dau", (('"name": "dau-job-" + _LUOT_DU + "-" + khoa,', '"name": "dau-job-" + _RUN_DU + "-" + khoa,'),), "wp1460-ten-dau-khong-attempt-dot-bien-manh-do", "GIET"),
    ("m6-mau-tai-dau", (('TAI_DAU_DU = {"pattern": "dau-job-" + _RUN_DU + "-*"', 'TAI_DAU_DU = {"pattern": "dau-job-*"'),), "wp1460-job-thu-tai-dau-moi-run-do", "GIET"),
    ("m6-merge-multiple", (('**{"with": dict(TAI_DAU_DU)})', '**{"with": dict(TAI_DAU_DU, **{"merge-multiple": True})})'),), "wp1460-job-thu-tai-dau-merge-multiple-do", "GIET"),
    ("m6-than-buoc-rest", (("$RUN_ID/jobs?filter=all&", "$RUN_ID/jobs?"),), "wp1460-job-thu-rest-bo-filter-all-do", "GIET"),
    ("m6-lenh-thu", (("for a, b in DOI_SO_THU)}", 'for a, b in DOI_SO_THU) + " || true"}'),), "wp1460-job-thu-lenh-thu-nuot-ma-do", "GIET"),
    # Lệnh thu — từng điều X1–X8 (X4: mỗi phép ràng buộc một đột biến) và các điểm đặc tả nêu tên:
    ("x1-so-voi-context", (("can(type(co) is type(ctx) and co == ctx,", "can(True,"),), "wp1460-thu-am-x1-run-head-sha-lech", "GIET"),
    ("x1-thieu-trang", (('return ra if {t["total_count"] for t in trang} == {len(ra)} else None', "return ra"),), "wp1460-thu-am-x1-jobs-thieu-trang", "GIET"),
    ("x2-tap-job-bang-kiem-ke", (("can(bool(E) and set(moi) == set(E),", "can(bool(E),"),), "wp1460-thu-am-x2-thua-job", "GIET"),
    ("x2-kiem-ke-khong-doc-tu-tep-workflow", (("E = job_ky_vong_du(wf or WF_DOT_BIEN_DU)", "E = job_ky_vong_du(WF_DOT_BIEN_DU)"),), "wp1460-thu-am-x2-tep-workflow-9-manh-rest-8-manh", "GIET"),
    ("x2-ma-tran-nhieu-truc", (("not truc or len(truc) != 1 or not isinstance(truc[0], list)", "not truc or not isinstance(truc[0], list)"),), "wp1460-thu-am-x2-ma-tran-hai-truc", "GIET"),
    ("x2-trung-ban-ghi", (("can(len(cap) == len(set(cap)),", "can(True,"),), "wp1460-thu-am-x2-trung-job", "GIET"),
    ("x3-ket-luan", (('can(tu or j.get("conclusion") == "success",', "can(True,"),), "wp1460-thu-am-x3-job-truoc-failure", "GIET"),
    ("x4-dung-mot-artifact", (("if not can(len(co) == 1,", "if not can(len(co) >= 1,"),), "wp1460-thu-am-x4-dau-trung-hien-tai", "GIET"),
    ("x4-hinh-dau-job-v1", (('can(V is not None and _hop_le_du(V["dau_job"], dau),', "can(isinstance(dau, dict),"),), "wp1460-thu-am-x4-dau-sai-schema-attempt-1-cua-job-khong-chay-lai", "GIET"),
    ("x4-run-id", (('can(dau["run_id"] == rid,', "can(True,"),), "wp1460-thu-am-x4-dau-sai-run-id-hien-tai", "GIET"),
    ("x4-run-attempt", (('can(dau["run_attempt"] == j["run_attempt"],', "can(True,"),), "wp1460-thu-am-x4-dau-sai-attempt-attempt-1-cua-job-khong-chay-lai", "GIET"),
    ("x4-khoa-job", (('can(dau["khoa_job"] == khoa,', "can(True,"),), "wp1460-thu-am-x4-dau-sai-khoa-job-hien-tai", "GIET"),
    ("x4-su-kien-sha", (('can(dau["su_kien_sha"] == sha,', "can(True,"),), "wp1460-thu-am-x4-dau-sai-su-kien-sha-attempt-1-cua-job-khong-chay-lai", "GIET"),
    ("x4-checkout-sha", (('can(dau["checkout_sha"] == sha,', "can(True,"),), "wp1460-thu-am-x4-dau-sai-checkout-sha-hien-tai", "GIET"),
    ("x4-tree-bang-nhau", (("can(len(cay) <= 1,", "can(True,"),), "wp1460-thu-am-x4-dau-tree-lech-attempt-1-cua-job-khong-chay-lai", "GIET"),
    ("x5-lay-manh-attempt-cu-thay", (('a, nd = lay("X5", f"{JOB_MANH}-{rid}-{j[\'run_attempt\']}-{chi_so[t]}"', 'a, nd = lay("X5", f"{JOB_MANH}-{rid}-1-{chi_so[t]}"'),),
     "wp1460-thu-am-x5-manh-vang-o-attempt-moi-nhat-du-co-ban-attempt-cu", "GIET"),
    ("x5-head", (('can(x.get("head") == sha,', "can(True,"),), "wp1460-thu-am-x5-manh-head-sai", "GIET"),
    ("x6-manh-khong-moi-hon-gom", (('can(type(att_gop) is int and j["run_attempt"] <= att_gop,', "can(True,"),), "wp1460-thu-am-x6-gom-cu-hon-manh", "GIET"),
    ("x6-job-khong-vuot-luot", (('can(j["run_attempt"] <= att,', "can(True,"),), "wp1460-thu-am-x6-job-vuot-attempt-cua-luot", "GIET"),
    ("x7-digest", (('if not can(isinstance(d, str) and bool(re.fullmatch(r"sha256:[0-9a-f]{64}", d)),', "if not can(True,"),), "wp1460-thu-am-x7-digest-sai-dang", "GIET"),
    ("x7-ten-ngoai-ba-ho", (("can(bool(m) and int(m[2]) <= att and (", "can(True or ("),), "wp1460-thu-am-x7-artifact-ten-la", "GIET"),
    ("x7-ten-trung", (("can(len(ten_art) == len(set(ten_art)),", "can(True,"),), "wp1460-thu-am-x7-ten-trung", "GIET"),
    ("x8-cron-ghim", (('can(sk != "schedule" or c["cron"] == CRON_DOT_BIEN_DU,', "can(True,"),), "wp1460-thu-am-x8-cron-lech", "GIET"),
    ("x8-su-kien-ngoai-hop-dong", (('can(sk in ("schedule", "workflow_dispatch"),', "can(True,"),), "wp1460-thu-am-x8-su-kien-push", "GIET"),
    ("x8-khung-la-moc-gan-nhat-khong-vuot-tao", (("return t if t <= tao else t - datetime.timedelta(days=7)", "return t"),), "wp1460-thu-duong-schedule-truoc-moc-mot-giay-khung-tuan-truoc", "GIET"),
    ("job-thu-tu-khai-success", (('"ket_luan": None if tu else j.get("conclusion"),', '"ket_luan": "success" if tu else j.get("conclusion"),'),), "wp1460-thu-duong-luot-dau", "GIET"),
    ("khong-xanh-ma-thoat-0", (("    return 1 if ld else 0\n", "    return 0\n"),), "wp1460-thu-am-x3-job-truoc-cancelled", "GIET"),
    ("ghi-bien-nhan-sai-schema", (("bn = dict(chung, ok=False, ly_do=ld,", "bn = dict(chung, ok=False, ly_do=ld, thua=1,"),), "wp1460-thu-am-x3-job-truoc-timed_out", "GIET"),
    ("dien-gio-hien-tai-vao-run-created-at", (('"khung_danh_nghia_utc": khung, "run_created_at": tao})', '"khung_danh_nghia_utc": khung, "run_created_at": tao or _iso(_gio_utc())[:19] + "Z"})'),),
     "wp1460-thu-vong-kin-run-loi", "GIET"),
    ("loi-doi-so-ma-van-ghi-bien-nhan", (('"BIEN_NHAN_AUDIT: LỖI ĐỐI SỐ —", e)\n        return 2', '"BIEN_NHAN_AUDIT: LỖI ĐỐI SỐ —", e)\n        pathlib.Path(d["thu_bien_nhan_audit"]).write_text("{}", encoding="utf-8")\n        return 2'),),
     "wp1460-thu-doi-so-thieu-github-sha-thoat-2-khong-ghi", "GIET"),
    ("doi-so-sha-khong-kiem-dang", (('"sha": lay("sha_su_kien", r"[0-9a-f]{40}")', '"sha": lay("sha_su_kien", r".*")'),), "wp1460-thu-doi-so-github-sha-la-ten-nhanh-thoat-2-khong-ghi", "GIET"),
    ("doi-so-run-id-khong-kiem-dang", (('"run_id": int(lay("run_id", so))', '"run_id": int(lay("run_id", r".*").strip("abc") or 1)'),), "wp1460-thu-doi-so-run-id-khong-phai-so-thoat-2-khong-ghi", "GIET"),
    ("workflow-sha-dien-tu-sha-checkout", (('dinh = {"trang_thai": "not_measured", "workflow_sha": ws,', 'dinh = {"trang_thai": "not_measured", "workflow_sha": ws or sha,'),),
     "wp1460-thu-definition-workflow-sha-vang-khong-lay-sha-checkout-not-measured-van-xanh", "GIET"),
    ("definition-khong-so-blob", (('if nd is not None and hashlib.sha1(b"blob %d\\0" % len(nd) + nd).hexdigest() == dd["sha"]:', "if nd is not None:"),),
     "wp1460-thu-definition-blob-khac-noi-dung-not-measured-van-xanh", "GIET"),
    # Tự kiểm bộ phân hạng trên ĐƯỜNG THẬT (bản sao + nạp + gọi ca): lỗi vô can KHÔNG phải giết; đột biến vô hại SỐNG; rig hỏng thì nói rõ.
    ("tu-kiem-loi-vo-can-NameError", (('run, jobs, arts = doc("run"),', 'run, jobs, arts = _ham_khong_ton_tai("run"),'),), "wp1460-thu-am-x3-job-truoc-failure", "TIN_DUNG_GIA"),
    ("tu-kiem-ban-sao-khong-nap-duoc", (("def khoa_job_tu_ten(ten):", "def khoa_job_tu_ten(ten:"),), "wp1460-thu-duong-luot-dau", "TIN_DUNG_GIA"),
    ("tu-kiem-dot-bien-vo-hai-song", (("`dot-bien-manh (3)` → `dot-bien-manh-3` (khoá", "`dot-bien-manh (4)` → `dot-bien-manh-4` (khoá"),), "wp1460-thu-duong-luot-dau", "SONG"),
    ("tu-kiem-ca-dich-khong-ton-tai", (("`dot-bien-manh (3)` → `dot-bien-manh-3` (khoá", "`dot-bien-manh (4)` → `dot-bien-manh-4` (khoá"),), "wp1460-khong-co-ca-nay", "TIN_DUNG_GIA"),
    ("tu-kiem-van-ban-cu-khong-xuat-hien", (("VĂN BẢN NÀY KHÔNG CÓ Ở PHẦN MÃ PHÍA TRÊN", "x"),), "wp1460-thu-duong-luot-dau", "KHONG_AP_DUOC"),
]
# Review mã 1 (F01–F04): mỗi ĐƯỜNG VÀO của bốn lớp một đột biến riêng (gỡ đúng một chốt ⇒ đúng ca của đường ấy đỏ).
_D, _TA, _DN, _CK = "wp1460-thu-duong-luot-dau", "wp1460-thu-am-", "wp1460-thu-definition-", "wp1460-con-khong-vo-"
_TRAN_64 = ("\ndef _tran_64(x):  # đột biến: trần 64 tầng của lượt 5 (F02-R3) trở lại\n    lop = [x]\n    for _ in range(64): lop = [v for c in lop if isinstance(c, (dict, list)) for v in (c.values() if isinstance(c, dict) else c)]\n"
            "    return None if lop else x\n\n")
_THAN_THU = '"".join(\' --%s "$%s"\' % (a, a.replace("-", "_").upper()) for a, b in DOI_SO_THU)}'
DOT_BIEN_WP1460 += [(f"f01-diem-{p}-bo-qua-dau-loi", ((f'doc("{p}")', f'_doc_json_du(rest / "{p}.json")'),), ca, "GIET") for p, ca in (
    ("run", _TA + "x1-rest-run-json-kem-dau-loi"), ("jobs", _TA + "x1-rest-jobs-json-kem-dau-loi"), ("artifacts", _TA + "x1-rest-artifacts-json-kem-dau-loi"),
    ("definition", _DN + "json-kem-dau-loi-not-measured-van-xanh"))] + [
    ("f02-khung-tran-khong-bat", (("    except (OverflowError, ValueError):\n        return None\n    return s if", "    except ZeroDivisionError:\n        return None\n    return s if"),),
     "wp1460-cli-schedule-nam-0001-khung-tran-van-ghi-bien-nhan-hop-le", "GIET"),
    ("f02-khung-khong-tinh-duoc-khong-neu-ly-do", (("can(khung is not None or not co_khung,", "can(True,"),), "wp1460-cli-schedule-nam-0001-khung-tran-van-ghi-bien-nhan-hop-le", "GIET"),
    ("f02-hinh-do-khong-kiem-schema", (('if V is not None and not _hop_le_du(V["bien_nhan"], bn):  # F02', "if False:  # F02"),), "wp1460-thu-hinh-khong-xanh-kiem-schema-truoc-khi-ghi", "GIET"),
    ("f02-json-long-qua-sau-khong-bat", (("except (OSError, ValueError, RecursionError):", "except (OSError, ValueError):"),), "wp1460-con-khong-vo-thu-am-x1-rest-la-rac", "GIET"),
    ("f02-gia-tri-ma-tran-khong-gioi-han", ((" or len(str(v)) > 64 for v in truc[0]", " for v in truc[0]"),), "wp1460-con-khong-vo-thu-am-x2-ma-tran-gia-tri-5000-chu-so", "GIET"),
    ("f02-attempt-trong-ten-artifact-khong-gioi-han", (("-{rid}-([1-9][0-9]{{0,18}})(?:", "-{rid}-([1-9][0-9]*)(?:"),), "wp1460-con-khong-vo-thu-am-x7-ten-artifact-attempt-5000-chu-so", "GIET"),
    ("f02-doi-so-khong-ma-hoa-duoc-utf8", (('        v.encode("utf-8")  # F02', "        pass  # F02"),), "wp1460-con-khong-vo-thu-doi-so-ref-khong-ma-hoa-duoc-utf8-thoat-2-khong-ghi", "GIET"),
    ("f02r2-ten-job-khong-thanh-duong-dan-khong-bat", (("        except (OSError, ValueError):  # F02-R2", "        except OSError:  # F02-R2"),), "wp1460-con-khong-vo-thu-am-x4-ten-job-chua-nul-khong-thanh-duong-dan", "GIET"),
    ("f02r2-ten-job-khong-ma-hoa-duoc-utf8", (('    "".join(ra).encode("utf-8")  # F02-R2', "    pass  # F02-R2"),), "wp1460-con-khong-vo-thu-am-x2-ten-job-khong-ma-hoa-duoc-utf8", "GIET"),
    ("f02r3-bien-nhan-khong-xanh-is-valid-khong-chot", (('not _hop_le_du(V["bien_nhan"], bn):  # F02', 'not V["bien_nhan"].is_valid(bn):  # F02'),), _CK + "thu-hinh-khong-xanh-bo-kiem-tran-de-quy-van-ghi", "GIET"),
    ("f02r3-gia-tri-ly-do-repr-de-quy", (('    return repr(v) if v is None or type(v) in (str, int, float, bool) else f"<{type(v).__name__}>"', "    return repr(v)"),), _CK + "thu-gia-tri-ly-do-khong-de-quy", "GIET"),
    ("f02r3-ly-do-run-repr", (("{_gt_du(co)}", "{co!r}"),), _TA + "x1-run-id-la-danh-sach", "GIET"), ("f02r3-ly-do-digest-repr", (("{_gt_du(d)}", "{d!r}"),), _TA + "x7-digest-la-danh-sach", "GIET"),
    ("f02r3-ly-do-ket-luan-repr", (("{_gt_du(j.get('conclusion'))}", "{j.get('conclusion')!r}"),), _TA + "x3-ket-luan-la-object", "GIET"),
    ("f02r3-ly-do-head-repr", (("{_gt_du(x.get('head'))}", "{x.get('head')!r}"),), _TA + "x5-head-la-danh-sach", "GIET"),
    ("f02r3-ly-do-manh-repr", (("{_gt_du(x.get('manh'))}", "{x.get('manh')!r}"),), _TA + "x5-manh-la-danh-sach", "GIET")] + [
    (f"f02r3-tran-do-sau-64-tro-lai-{_p}", (("        return json.loads(p.decode(", "        return _tran_64(json.loads(p.decode("), ('pathlib.Path(p).read_text(encoding="utf-8"))\n    except (OSError, ValueError, RecursionError):',
     'pathlib.Path(p).read_text(encoding="utf-8")))\n    except (OSError, ValueError, RecursionError):'), ("\ndef _gt_du(v):", _TRAN_64 + "\ndef _gt_du(v):")), "wp1460-thu-duong-truong-du-long-sau-" + _p, "GIET")
    for _p in ("run", "jobs", "artifacts", "definition", "manh")] + [
    ("f02r3-dau-job-is-valid-khong-chot", (('_hop_le_du(V["dau_job"], dau)', 'V["dau_job"].is_valid(dau)'),), _CK + "thu-quet-bien-de-quy-dau-job", "GIET"),
    ("f02r3-bien-nhan-xanh-is-valid-khong-chot", (('can(_hop_le_du(V["bien_nhan"], bn),', 'can(V["bien_nhan"].is_valid(bn),'),), _CK + "thu-quet-bien-de-quy-bien-nhan-xanh", "GIET"),
    ("f02r3-quet-khong-cham-gioi-han-thi-ca-do", (("            for d in range(lo - 40, lo + 3):", "            for d in range(60, 71):"),), _CK + "thu-quet-bien-de-quy-dau-job", "GIET")] + [
    ("tu-kiem-tien-trinh-con-vo-vi-loi-vo-can", (("except (OSError, ValueError, RecursionError):", "except (OSError, ValueError, _khong_co):"),), "wp1460-con-khong-vo-thu-am-x1-rest-la-rac", "TIN_DUNG_GIA"),
    ("f04-blob-oid", (('"blob_oid": dd["sha"],', '"blob_oid": "0" * 40,'),), _D, "GIET"),
    ("f04-definition-sha256", (('"sha256": hashlib.sha256(nd).hexdigest()}', '"sha256": "0" * 64}'),), _D, "GIET"),
    ("f04-definition-bam-tu-tep-checkout", (('"sha256": hashlib.sha256(nd).hexdigest()}', '"sha256": hashlib.sha256(pathlib.Path(wf or WF_DOT_BIEN_DU).read_bytes()).hexdigest()}'),),
     _DN + "byte-rest-khac-tep-checkout-measured-bam-theo-byte-rest", "GIET"),
    ("f04-cong-cu-sha256", (('"sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}', '"sha256": "0" * 64}'),), _D, "GIET"),
    ("f04-cong-cu-sha256-hinh-khong-xanh", (('"sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}', '"sha256": "0" * 64}'),), _TA + "x3-job-truoc-failure", "GIET"),
    ("f04-tao-luc", (('"tao_luc": _iso(_gio_utc()),', '"tao_luc": "2026-01-01T00:00:00.000Z",'),), _D, "GIET")] + [
    (f"f02r2-yaml-bo-phan-tich-vo-{_l}-khong-bat", (("(RecursionError, KeyError, IndexError, AttributeError, TypeError, OverflowError) as e:", "(RecursionError, KeyError, IndexError, AttributeError, TypeError, OverflowError) as e:".replace("%s" % _l, "ZeroDivisionError")),), f"wp1460-con-khong-vo-thu-am-x2-workflow-yaml-bo-phan-tich-vo-{_l}", "GIET")
    for _l, _ in YAML_VO_1460] + [
    (f"f03-noi-suy-{a}-vao-than", ((_THAN_THU, '"".join((\' --%s "%s%s }}"\' % (a, _GH, b) if a == "' + a + '" else \' --%s "$%s"\' % (a, a.replace("-", "_").upper())) for a, b in DOI_SO_THU)}'),),
     f"wp1460-job-thu-lenh-thu-noi-suy-{a}-vao-than-do", "GIET") for a, _ in DOI_SO_THU] + [
    ("f02-khung-nam-khong-dem-khong-kiem-dang", (("    return s if re.fullmatch(_MOC_REST_DU, s) else None", "    return s"),),
     _TA + "x8-nam-999-khung-khong-bieu-dien-duoc-ghi-null-giu-moc-rest", "GIET")] * (datetime.datetime(999, 1, 1).strftime("%Y") != "0999")
# Khối «Lệnh kiểm» của đặc tả wp1460 r8 (Nghiệm thu 1), chép NGUYÊN BYTE — băm ghim ở `BAM_HOP_DONG`; KHÔNG sửa ở đây.
# wp1521: mỗi cửa của K3/K5 có ca đích; toàn bộ thay thế chỉ đụng bản sao trước bảng.
DOT_BIEN_WP1460 += [("wp1521-" + n, ((cu, moi),), "wp1521-" + ca, "GIET") for n, cu, moi, ca in [
    ("i-truc-tiep-phien-ban", '        them(f"wp1460-thu-quet-bien-de-quy-{_t}",', '        if KHE_1460: them(f"wp1460-thu-quet-bien-de-quy-{_t}",', "k3-co-khe"),
    ("i-boc-phien-ban", '        them(f"wp1460-con-khong-vo-{_t}",', '        if KHE_1460: them(f"wp1460-con-khong-vo-{_t}",', "k3-co-khe"),
    ("i-mutant-phien-ban", '    bang = list(DOT_BIEN_WP1460 if bang is None else bang)', '    bang = list(DOT_BIEN_WP1460 if bang is None else bang) * KHE_1460', "k3-co-khe"),
    ("ii-khong-khe-dat", '    if nen not in KHONG_KHE_1460:', '    if r["tran"] == 0: return True\n    if nen not in KHONG_KHE_1460:', "k3-khong-khe"),
    ("iii-rc-sai", '    if r["dat_het"] is not True:', '    if False:', "k3-rc-sai"),
    ("iii-schema-sai", '    if r["dat_het"] is not True:', '    if False:', "k3-schema-sai"),
    ("iv-khai-sai", 'if nen in KHONG_KHE_1460 else True', 'if False else True', "k3-khai-sai"),
    ("v-luon-bo", '    if nen not in KHONG_KHE_1460:', '    if False:', "k3-khong-khe"),
    ("vi-bool", 'return {t: (v if (v := f()) is BO_QUA_1460 else bool(v)) for t, f in ds.items()', 'return {t: bool(f()) for t, f in ds.items()', "k3-bo-hai"),
    ("vii-boc-dat", 'if q is not True: return q', 'if q is not True: return True', "k3-bo-hai"),
    ("viii-boc-mat-dong", '"wp1460-con-khong-vo-" + ten[7:])', 'None)', "k3-bo-hai"),
    ("ix-giu-mau", "}/{len(giet)} · tự kiểm phân hạng", "}/{len([m for m in bang if m[3] == 'GIET'])} · tự kiểm phân hạng", "k3-bo-hai"),
    ("x-giu-nen", 'for ca in sorted({m[2] for m in chay', 'for ca in sorted({m[2] for m in bang', "k3-bo-hai"),
    ("xi-dem-dat", 'if ok is not BO_QUA_1460: them(t, ok)', 'if True: them(t, bool(ok))', "k3-bo-hai"),
    ("loc-mutant", 'chay = [m for m in bang if m[2] not in bo]', 'chay = list(bang)', "k3-bo-hai"),
    ("loi-quet", 'r["loi"] is not None or r["so_do_sau"]', 'False or r["so_do_sau"]', "k3-nem"),
    ("do-sau-thieu", 'r["so_do_sau"] != SO_DO_SAU_1460', 'False', "k3-thieu"),
    ("do-lap", 'if t not in _KHE_DO:', 'if True:', "k3-do-mot-lan"),
    ("quet-nuot-loi", 'loi = type(e).__name__', 'loi = None', "k3-quet-nem"),
    ("con-ma5", 'sys.exit(5 if k is M.BO_QUA_1460', 'sys.exit(0 if k is M.BO_QUA_1460', "k3-con-ma5"),
    ("cha-ma5", 'return r.returncode == 0\n    for _t, _lop', 'return r.returncode in (0, 5)\n    for _t, _lop', "k3-cha-ma5"),
    ("xix-lan-dau", 'if q is not True: return q', 'if any(r["tran"] == 0 for r in do_khe_1460().values()): return BO_QUA_1460\n            if q is not True: return q', "k3-bo-dau"),
    ("xix-lan-xanh", 'if q is not True: return q', 'if any(r["tran"] == 0 for r in do_khe_1460().values()): return BO_QUA_1460\n            if q is not True: return q', "k3-bo-xanh"),
    ("xii-bo-hop-dong", 'set(V_CO_DINH_1460) | tren_dia | tai_goc', 'set(V_CO_DINH_1460)', "k5-hop-dong"),
    ("xiii-thu-muc-cung", 'tm = duong(pathlib.Path(thu_muc))', 'tm = "ops/specs/wp1460-r1/hop_dong"', "k5-thu-muc-khac"),
    ("xiv-bo-ci", 'V = set(V_CO_DINH_1460) | tren_dia | tai_goc', 'V = set(V_CO_DINH_1460) - {".github/workflows/ci.yml"} | tren_dia | tai_goc', "k5-ci"),
    ("bo-ma", 'V = set(V_CO_DINH_1460) | tren_dia | tai_goc', 'V = set(V_CO_DINH_1460) - {".claude/dev/ci_dang_ky_test.py"} | tren_dia | tai_goc', "k5-ma"),
    ("bo-requirements", 'V = set(V_CO_DINH_1460) | tren_dia | tai_goc', 'V = set(V_CO_DINH_1460) - {"requirements.txt"} | tren_dia | tai_goc', "k5-requirements"),
    ("xv-bo-dia", 'set(V_CO_DINH_1460) | tren_dia | tai_goc', 'set(V_CO_DINH_1460) | tai_goc', "k5-them"),
    ("xv-bo-goc", 'set(V_CO_DINH_1460) | tren_dia | tai_goc', 'set(V_CO_DINH_1460) | tren_dia', "k5-xoa"),
    ("xvi-so-full", 'lambda: dat(mo(False), dong[0] + dong[-1])', 'lambda: dat(mo(False), DAU_RA_LENH_KIEM)', "k5-ngoai"),
    ("xvi-khong-so-byte", 'and ra == mong.encode("utf-8")', 'and True', "k5-fixture-byte"),
    ("xvi-chuan-hoa", 'ra == mong.encode("utf-8")', 'ra.replace(b"\\r\\n", b"\\n") == mong.encode("utf-8")', "k5-fixture-crlf"),
    ("fixture-rc", 'return tp[1].returncode == 0 and ra', 'return True and ra', "k5-fixture-rc"),
    ("full-byte", 'and ra == mong.encode("utf-8")', 'and True', "k5-full-byte"),
    ("full-rc", 'return tp[1].returncode == 0 and ra', 'return True and ra', "k5-full-rc"),
    ("xvii-dau-thay-dia", '_DOC_1460(k / duong(k / x)) != git("cat-file", "blob", f"{goc}:{x}")', 'git("cat-file", "blob", f"{env[BIEN_DAU]}:{x}") != git("cat-file", "blob", f"{goc}:{x}")', "k5-working-tree"),
    ("xx-doc-diff", 'return None if khac else (len(V), goc)', 'return None if khac and doc_diff(env, kho=kho) else (len(V), goc)', "k5-criss-0"),
    ("khong-goc-commit", 'git("cat-file", "-e", goc + "^{commit}")', 'pass', "k5-goc-tree"),
    ("goc-0", ' or not goc.strip("0")', '', "k5-goc-0"),
    ("goc-ngan", 'r"[0-9a-f]{40}", goc', 'r"[0-9a-f]{7,40}", goc', "k5-goc-ngan"),
    ("goc-hoa", 'r"[0-9a-f]{40}", goc', 'r"[0-9a-fA-F]{40}", goc', "k5-goc-hoa"),
    ("xviii-git-rc", 'if r.returncode: raise OSError(f"git {a[0]}: mã thoát {r.returncode}")', 'if False: raise OSError("git")', "k5-git-rc"),
    ("xviii-list-rc", 'if r.returncode: raise OSError(f"git {a[0]}: mã thoát {r.returncode}")', 'if False: raise OSError("git")', "k5-ls-tree-rc"),
    ("dich-bo-thanh-song", 'if k is BO_QUA_1460: raise RuntimeError(f"ca đích bị bỏ qua: {ten}")', 'if False: raise RuntimeError(ten)', "k3-dich-bo"),
    ("mutant-mat-dong", 'if m[2] in bo: print(f"BỎ QUA', 'if False: print(f"BỎ QUA', "k3-bo-hai"),
    ("tong-ket-mat-so-bo", '+ f" · bỏ qua {len(bo)}" * bool(bo)', '+ ""', "k3-bo-hai"),
    ("truc-tiep-mat-dong", 'do_khe_1460([_t])[_t], "wp1460-thu-quet-bien-de-quy-" + _t)', 'do_khe_1460([_t])[_t], None)', "k3-bo-hai"),
    ("rename-bo-tep-them", 'set(V_CO_DINH_1460) | tren_dia | tai_goc', 'set(V_CO_DINH_1460) | tai_goc', "k5-rename-merge"),
    ("criss-0-dau-thay-dia", '_DOC_1460(k / duong(k / x)) != git("cat-file", "blob", f"{goc}:{x}")', 'git("cat-file", "blob", f"{env[BIEN_DAU]}:{x}") != git("cat-file", "blob", f"{goc}:{x}")', "k5-criss-0"),
    ("criss-1-dau-thay-dia", '_DOC_1460(k / duong(k / x)) != git("cat-file", "blob", f"{goc}:{x}")', 'git("cat-file", "blob", f"{env[BIEN_DAU]}:{x}") != git("cat-file", "blob", f"{goc}:{x}")', "k5-criss-1"),
    ("cache-chia-se", '    M._NHO_1460.update(_NHO_1460)', '    M._NHO_1460.update(_NHO_1460); M._KHE_DO.update(_KHE_DO)', "k3-cache-ban-sao"),
    ("do-nuot-loi", 'so_do_sau=0, loi=type(e).__name__)', 'so_do_sau=0, loi=None)', "k3-do-nem"),
    ("quet-khong-tra-validator", '            jsonschema.Draft202012Validator.is_valid = goc', '            pass', "k3-quet-nem"),
    ("som-van-chay-khi-bo", 'mo(True) if som and nho["bq"] is None else None', 'mo(True) if som else None', "k5-som-bo"),
    ("som-chay-hai-lan", 'dat(nho["lk"] or mo(True), DAU_RA_LENH_KIEM)', 'dat(mo(True), DAU_RA_LENH_KIEM)', "k5-som-du"),
    ("loi-k5-mat-nguon", 'if loi is not None: loi.append(e)', 'pass', "loi-k5-ngoai"),
    ("bool-bo", '(_ for _ in ()).throw(EpBoolBoQua1460("BO_QUA_1460"))', 'True', "k3-bool-bo"),
    ("do-iterator", 'chi = tuple(_KHE_DO["quet"] if chi is None else chi)', 'chi = _KHE_DO["quet"] if chi is None else chi', "k3-do-iterator"),
    ("do-dich", 'do_khe_1460([_t])[_t]', 'do_khe_1460()[_t]', "k3-do-dich"),
    ("do-boc", 'do_khe_1460([ten.split("quet-bien-de-quy-")[1]])', 'do_khe_1460()', "k3-do-boc"),
    ("phien-ban", "Python {'.'.join(map(str, nen[0]))} + jsonschema {nen[1]}", "Python + jsonschema", "k3-khong-khe"),
    ("duyet", ', onerror=loi_duyet', '', "k5-duyet-loi"),
    ("symlink-tep-co-dinh", '_DOC_1460(k / duong(k / x))', '_DOC_1460(k / x)', "k5-symlink-6"),
    ("symlink-con", 'for n in ds: duong(pathlib.Path(d, n))', 'for n in (): duong(pathlib.Path(d, n))', "k5-symlink-4"),
    ("literal", 'git("--literal-pathspecs", "ls-tree"', 'git("ls-tree"', "k5-literal"),
    ('duong-ngoai', '*r.parts', '', 'k5-duong-ngoai'),
    ('kho-cha', '*pathlib.Path(kho).parts, ', '', 'k5-kho-cha'),
    ("stat-loi", 'if any(stat.S_ISLNK(_LSTAT_1460(q).st_mode) for q in (p, *p.parents)):', 'if False:', "k5-stat-loi"),
    ('duong-cha', '*pathlib.Path(p).parts, ', '', 'k5-duong-cha'),
] + [("su-kien-" + sk, 'sk not in ("push", "pull_request")', f'sk not in ("push", "pull_request", {sk!r})', "k5-" + ca)
     for sk, ca in (("", "vang"), ("schedule", "schedule"), ("workflow_dispatch", "workflow_dispatch"), ("su-kien-la", "su-kien-la"))]]
DOT_BIEN_WP1460 += [("wp1521-xviii-" + t, (('    except Exception as e:  # fail-close, giữ nguyên lỗi để phân hạng không cấp tín dụng giả\n        if loi is not None: loi.append(e)\n        return None',
    '    except Exception:  # noqa: BLE001\n        return (4, goc)'),), "wp1521-k5-" + t, "GIET") for t in ("doc-loi", "git-nem", "duyet-loi", "nong", "tep-thanh-thu-muc")]
LOI_VO_CAN_1521 = [(f"loi-{lop}-{p or 'truc'}", (("            for d in range(lo - 40, lo + 3):", f"            raise {lop}('vo can')\n            for d in range(lo - 40, lo + 3):"),),
    "wp1460-" + p + "thu-quet-bien-de-quy-dau-job") for lop in ("TypeError", "AttributeError") for p in ("", "con-khong-vo-")] + [
    ("loi-do", (('try: _KHE_DO[t] = _KHE_DO["quet"][t](loi_goc=_LOI_KHE_1460[t])', 'try: raise NameError("vo can")'),), "wp1460-thu-quet-bien-de-quy-dau-job"),
    ("loi-con", (('s.loader.exec_module(M)\\nM.WF_DOT_BIEN_DU', "s.loader.exec_module(M)\\nM._KHE_DO['dau-job'] = dict(tran=0, dat_het=False, so_do_sau=0, loi='TypeError'); M._LOI_KHE_1460['dau-job'] = [TypeError('vo can')]\\nM.WF_DOT_BIEN_DU"),), "wp1460-con-khong-vo-thu-quet-bien-de-quy-dau-job")
] + [("loi-k5-" + t, (('    try:\n        git("cat-file", "-e",', '    try:\n        raise NameError("vo can")\n        git("cat-file", "-e",'),), "wp1521-k5-" + t) for t in ("ngoai", "push", "criss-trung", "fixture-byte", "fixture-crlf", "fixture-rc", "som-bo")]
# G01: bao phủ từng consumer của ngoại lệ bắt được, gồm cả ca kỳ vọng CHẠY ĐỦ.
LOI_VO_CAN_1521 += [("loi-k5-" + t, (('    try:\n        git("cat-file", "-e",', '    try:\n        raise NameError("vo can")\n        git("cat-file", "-e",'),), "wp1521-k5-" + t)
    for t in ("ma", "hop-dong", "ci", "requirements", "them", "xoa", "thu-muc-khac", "rename-merge", "nong", "criss-0", "criss-1", "goc-tree",
              "git-rc", "git-nem", "ls-tree-rc", "doc-loi", "duyet-loi", "working-tree", "tep-thanh-thu-muc", "literal", "duong-cha", "duong-ngoai", "kho-cha", "stat-loi", "goc-executable",
              "tmp-symlink-ngoai", "tmp-symlink-push", *["symlink-" + str(i) for i in range(16)], *["goc-mode-" + str(i) for i in range(13)], "goc-mode-160000", "goc-mode-040000", "goc-mode-100600")]
LOI_VO_CAN_1521 += [("loi-TypeError-k3-" + t + "-" + x, (('            for d in range(lo - 40, lo + 3):', f'            if ten == {x!r}: raise TypeError("vo can")\n            for d in range(lo - 40, lo + 3):'),), "wp1521-k3-" + t)
    for t in ("rc-sai", "schema-sai", "quet-nem") for x in (("dau-job",) if t == "quet-nem" else ("dau-job", "bien-nhan-xanh"))]
LOI_VO_CAN_1521 += [("loi-do-k3-do-nem", (('try: _KHE_DO[t] = _KHE_DO["quet"][t](loi_goc=_LOI_KHE_1460[t])', 'try: raise NameError("vo can")'),), "wp1521-k3-do-nem")]
LOI_VO_CAN_1521 += [("loi-RecursionError-truc-" + x, (('            for d in range(lo - 40, lo + 3):', '            raise RecursionError("vo can")\n            for d in range(lo - 40, lo + 3):'),), "wp1460-thu-quet-bien-de-quy-" + x) for x in ("dau-job", "bien-nhan-xanh")]
LOI_VO_CAN_1521 += [("loi-" + lop + "-xanh-" + (p or "truc"), (('            for d in range(lo - 40, lo + 3):', f'            raise {lop}("vo can")\n            for d in range(lo - 40, lo + 3):'),), "wp1460-" + p + "thu-quet-bien-de-quy-bien-nhan-xanh") for lop in ("TypeError", "AttributeError") for p in ("", "con-khong-vo-")]
LOI_VO_CAN_1521 += [("loi-" + t, (('try:\\n    k = M.ket_qua_ca_1460', 'try:\\n    raise NameError(\'vo can\')\\n    k = M.ket_qua_ca_1460'),), "wp1521-k3-" + t) for t in ("con-ma5", "cha-ma5")]
DOT_BIEN_WP1460 += [("wp1521-giu-loi-" + n, ((cu, moi),), "wp1521-" + n, "GIET") for n, _, _ in LOI_VO_CAN_1521 for cu, moi in [
    ('nem_loi_1460(loi, ky_vong)', 'pass') if n.startswith("loi-k5") else
    ('if r.returncode not in (0, 5): raise RuntimeError', 'if False: raise RuntimeError') if n in ("loi-con-ma5", "loi-cha-ma5") else
    ('nem_loi_1460(_LOI_KHE_1460.get(a, ()), lambda x: x is e)  # do-nem', 'pass') if n == "loi-do-k3-do-nem" else
    ('nem_loi_1460(loi, lambda x: x is e)  # quet-nem', 'pass') if "k3-quet-nem" in n else
    ('nem_loi_1460(loi)  # rc/schema', 'pass') if "-k3-" in n else ('k = M.ket_qua_ca_1460(sys.argv[5])', 'k = M.ca_wp1460(sys.argv[5])[sys.argv[5]]') if n == "loi-con" else ('nem_loi_1460(loi, lambda e: ten.startswith("wp1460-con-khong-vo-") and type(e) is RecursionError)', 'pass')]]
DOT_BIEN_WP1460 += [("wp1521-" + n, ((cu, moi),), "wp1521-" + ca, "GIET") for n, cu, moi, ca in [("lf-" + t, r'sys.stdout.reconfigure(newline="\\n"); ' if t != "byte" else 'and ra == mong.encode("utf-8")', '' if t != "byte" else 'and True', "k5-lf-" + t) for t in ("fixture", "full", "byte")]
 + [("symlink-" + str(i), 'if any(stat.S_ISLNK(_LSTAT_1460(q).st_mode) for q in (p, *p.parents)):', 'if False:', "k5-symlink-" + str(i)) for i in range(16)] + [("resolve-" + str(i), 'tm = duong(pathlib.Path(thu_muc))', 'tm = duong(pathlib.Path(thu_muc).resolve())', "k5-symlink-" + str(i)) for i in (0, 1)]]
# G01a2: hai chốt chồng lớp. Gỡ riêng vẫn chạy đủ; KHÔNG tính hai mutant này là GIẾT.
DOT_BIEN_WP1460 = [(n, sua, ca, "SONG" if n in ("wp1521-symlink-15", "wp1521-duong-ngoai") else h) for n, sua, ca, h in DOT_BIEN_WP1460]
DOT_BIEN_WP1460 += [("wp1521-mode-" + t, (('if meta.split()[0] not in ("100644", "100755"):', 'if False:'),), "wp1521-k5-goc-mode-" + t, "GIET") for t in (*map(str, range(13)), "160000", "040000", "100600")]
DOT_BIEN_WP1460 += [("wp1521-mode-executable", (('("100644", "100755")', '("100644",)'),), "wp1521-k5-goc-executable", "GIET")]
DOT_BIEN_WP1460 += [("wp1521-realpath-" + t, (('td = os.path.realpath(td)', 'td = td'),), "wp1521-k5-tmp-symlink-" + t, "GIET") for t in ("ngoai", "push")]
DOT_BIEN_WP1460 += [("wp1521-symlink-thieu-" + t, (('print("ĐỎ: ca tự kiểm cần quyền/nền hỗ trợ tạo symlink", file=sys.stderr)', 'pass'),), "wp1521-k5-symlink-thieu-" + t, "GIET") for t in ("api", "nen", "quyen")]

DOT_BIEN_WP1460 += [("wp1521-loi-goc-" + t, ((cu, 'pass'),), "wp1521-k3-" + t, "GIET") for t, cu in (("do-nem", '_LOI_KHE_1460[t] = [e]'), ("quet-nem", 'if loi_goc is not None: loi_goc.append(e)'))]
DOT_BIEN_WP1460 += [("wp1521-mien-RecursionError-truc-" + x, (('ten.startswith("wp1460-con-khong-vo-") and type(e) is RecursionError', 'type(e) is RecursionError'),), "wp1521-loi-RecursionError-truc-" + x, "GIET") for x in ("dau-job", "bien-nhan-xanh")]

DOT_BIEN_WP1460 += [
    ("wp1521-ten-fixture-windows", (('hd, nhanh = tm + "/f.json", ' 'tm + "/nhanh"', 'hd, nhanh = tm + "/f.json", tm + "/" + "".join(("co", "n"))'),), "wp1521-k5-ten-fixture-windows", "GIET"),
    ("wp1521-cache-loi-chia-se", (('    M._NHO_1460.update(_NHO_1460)', '    M._NHO_1460.update(_NHO_1460); M._LOI_KHE_1460.update(_LOI_KHE_1460)'),), "wp1521-k3-cache-ban-sao", "GIET"),
    ("wp1521-symlink-thieu-transport", (('{bao} {err[-120:]}', '{err[-120:]}'),), "wp1521-k5-symlink-thieu-transport", "GIET"),
    ("wp1521-nem-loi-chung", (('if not chap_nhan(e): raise e', 'if False: raise e'),), "wp1521-loi-k5-ngoai", "GIET"),
]

# Mỗi cơ chế dùng cùng đường với fixture thật; các neo ghép literal để bảng không tự khớp.
DOT_BIEN_WP1460 += [("wp1521-ten-fixture-" + n, ((cu, moi),), "wp1521-k5-" + ca, "GIET") for n, cu, moi, ca in [
    ("rong", "if (not x or " + "x.endswith", "if (x.endswith", "ten-fixture-windows"),
    ("tach-duoi", 'goc = x.partition(".")[0]' + '.rstrip(" ")', 'goc = x.rstrip(" ")', "ten-fixture-windows"),
    ("lach-trang", 'x.partition(".")[0]' + '.rstrip(" ")', 'x.partition(".")[0]', "ten-fixture-windows"),
    ("chu-thuong", 'goc, re.I | ' + 're.ASCII', 'goc, re.ASCII', "ten-fixture-windows"),
    ("conin", r"|CONIN" + r"\$|", "|", "ten-fixture-windows"),
    ("conout", r"|CONOUT" + r"\$|", "|", "ten-fixture-windows"),
    ("so-khong", "[0-9" + "¹²³]", "[1-9¹²³]", "ten-fixture-windows"),
    ("so-mu", "[0-9" + "¹²³]", "[0-9]", "ten-fixture-windows"),
    ("cham", 'if x in (".", "..") or ' + '(literal_posix', 'if x == ".." or (literal_posix', "ten-fixture-windows"),
    ("hai-cham", 'if x in (".", "..") or ' + '(literal_posix', 'if x == "." or (literal_posix', "ten-fixture-windows"),
    ("ky-tu", "any(c in " + repr('<>:"|?*\\'), "any(False", "ten-fixture-windows"),
    ("dieu-khien", "or ord(c)" + " < 32", "or False", "ten-fixture-windows"),
    ("duoi", 'or x.endswith(' + '(" ", "."))', "or False", "ten-fixture-windows"),
    ("thiet-bi", 'or re.fullmatch(r"CON|' + 'PRN|AUX', 'or re.fullmatch(r"PRN|AUX', "ten-fixture-windows"),
    ("literal-posix", 'literal_posix and i == 0' + ' and x ==', 'False and x ==', "ten-fixture-windows"),
    ("literal-posix-sai-nen", 'literal_posix and ' + 'i == 0 and x ==', 'i == 0 and x ==', "ten-fixture-windows"),
    ("literal-posix-sai-vi-tri", 'literal_posix and ' + 'i == 0 and x ==', 'literal_posix and x ==', "ten-fixture-windows"),
    ("literal-posix-sai-ca", 'ten_duong_k5_1521(x, t == "literal" and ' + 'not windows)', 'ten_duong_k5_1521(x, not windows)', "ten-fixture-windows"),
    ("bo-kiem-bang", 'return {k: ten_duong_k5_1521(x, ' + 't == "literal" and not windows) for k, x in ds.items()}', 'return ds', "ten-fixture-windows"),
    ("bang-git", 'goc_mode = (hd, *co_dinh, ' + 'nhanh, tm,', 'goc_mode = (hd, *co_dinh, "ngoai", tm,', "goc-mode-4"),
    ("bang-symlink", 'symlink = (tm, *cha_hd, ' + 'nhanh, hd,', 'symlink = (tm, *cha_hd, "ngoai", hd,', "symlink-4"),
    ("ghi", 'if t == "goc-mode-4" and not ' + 'ghi(duong["nhanh_tm"])',
     'if t == "goc-mode-4" and not ghi(tm + "/" + "".join(("co", "n")))', "goc-mode-4"),
]]
# H01: giữ một tầng meta hữu hạn, dùng CHUNG quy tắc nhận hạng của ca_loi_1521.
DOT_BIEN_WP1460 += [
    ("wp1521-api-walk-toan-cuc", (('if t == "duyet-loi": _DUYET_1460 =', 'if t == "duyet-loi": os.walk ='),
        ('for d, ds, fs in _DUYET_1460(k / tm,', 'for d, ds, fs in os.walk(k / tm,')), "wp1521-k5-unsafe-duyet-loi", "TIN_DUNG_GIA"),
    ("wp1521-api-stat-toan-cuc", (('if t == "stat-loi": _LSTAT_1460 =', 'if t == "stat-loi": pathlib.Path.lstat ='),
        ('_LSTAT_1460(q).st_mode', 'q.lstat().st_mode')), "wp1521-k5-unsafe-stat-loi", "GIET"),
] + [("wp1521-api-khong-tra-" + t, (('_DOC_1460, _DUYET_1460, _LSTAT_1460 = doc, duyet, lstat', 'pass'),), "wp1521-k5-unsafe-" + t, "GIET") for t in ("duyet-loi", "stat-loi")]

# Lượt 8: lỗi đọc thư mục Windows; mỗi chốt bị gỡ phải ĐỎ đúng tên, không lấy lỗi vô can làm GIẾT.
DOT_BIEN_WP1460 += [("wp1521-doc-thu-muc-bo-dem-nhan", (('return ok and len(da_nem) == ' + '1 and loai in',
    'return ok and loai in'),), "wp1521-k5-doc-thu-muc-khong-tiem", "GIET")]
DOT_BIEN_WP1460 += [("wp1521-doc-thu-muc-" + n, ((cu, moi),), "wp1521-k5-doc-thu-muc-" + ca, "GIET") for n, cu, moi, ca in [
    ("chi-posix", '(type(x) is IsADirectoryError or (type(x) is PermissionError and x.errno == errno.EACCES))', 'type(x) is IsADirectoryError', "windows"),
    ("oserror-chung", '(type(x) is IsADirectoryError or (type(x) is PermissionError and x.errno == errno.EACCES))', 'isinstance(x, OSError)', "oserror"),
    ("bo-errno", '(type(x) is PermissionError and x.errno == errno.EACCES))', '(type(x) is PermissionError))', "errno-khac"),
] + [("bo-filename-" + t, 'return x.filename == str(k / hd)', 'return True', t + "-duong-khac") for t in ("windows", "posix")]]
DOT_BIEN_WP1460 += [("wp1521-link-treo-" + n, ((cu, moi),), "wp1521-k5-loi-link-treo", "GIET") for n, cu, moi in [
    ("nen", 'and windows and type(x)', 'and type(x)'), ("lop", 'and type(x) is PermissionError and x.errno', 'and x.errno'),
    ("errno", 'x.errno == errno.EACCES:', 'True:'), ("ten", 'x.filename != str(link) or ', ''), ("link", ' or not link.is_symlink()', ''),
    ("thu-muc", 'if not link.lstat().st_file_attributes & stat.FILE_ATTRIBUTE_DIRECTORY:', 'if False:'),
    ("dich", ' != dest: return False', ' != dest: return True'), ("con-dich", 'try: dest.lstat()', 'try: raise FileNotFoundError')]]

META_VO_CAN_1521 = [("meta-" + n, ((cu, moi),), "wp1521-" + n) for n, _, dich in LOI_VO_CAN_1521 for cu, moi in [
    ('        k = pathlib.Path(td, duong["kho"]); k.mkdir()', '        raise KeyError("vo can")\n        k = pathlib.Path(td, duong["kho"]); k.mkdir()') if n.startswith("loi-k5") else
    ('    k = ca_wp1460(ten)[ten]', f'    if ten == {dich!r}: raise KeyError("vo can")\n    k = ca_wp1460(ten)[ten]')]]
META_VO_CAN_1521 += [("meta-" + n, ((cu, moi),), ca) for n, ca, cu, moi in [
    ("dich-bo", "wp1521-k3-dich-bo", '    k = ca_wp1460(ten)[ten]', '    if ten == "bo": raise KeyError("vo can")\n    k = ca_wp1460(ten)[ten]'),
    ("bool-bo", "wp1521-k3-bool-bo", 'try: bool(BO_QUA_1460)', 'try: raise EpBoolBoQua1460("vo can")'),
    ("chuoi", "wp1521-k3-bo-hai", 'with contextlib.redirect_stdout(out): tong_hop_wp1460(', 'with contextlib.redirect_stdout(out): (_ for _ in ()).throw(EpBoolBoQua1460("vo can")); tong_hop_wp1460('),
    ("transport", "wp1521-k5-symlink-thieu-transport", 'try: con_1521("k5", "symlink-0")', 'try: raise RuntimeError("ca k5/symlink-0: 1: vo can")'),
    ("api", "wp1521-k5-symlink-thieu-api", 'if tao is None: raise NotImplementedError("Path.symlink_to không có")', 'if tao is None: raise NotImplementedError("vo can")')]]
DOT_BIEN_WP1460 += [("wp1521-" + n, ((cu, moi),), "wp1521-" + ca, "GIET") for n, cu, moi, ca in [
    ("hang-dung", 'if dung(hang): return True', 'if False: return True', 'k3-hang-dung'),
    ("hang-sai", 'if hang in sai: return False', 'if False: return False', 'k3-hang-sai'),
    ("hang-ngoai", 'raise RuntimeError(f"phân hạng ngoài kỳ vọng: {hang}")', 'return False', 'k3-hang-ngoai'),
    ("hang-dau", 'and dau in h)', 'and True)', 'k3-hang-dau'),
    ("hang-dai", 'else f"TIN_DUNG_GIA ({type(e).__name__}: {e})"', 'else f"TIN_DUNG_GIA ({type(e).__name__}: {e})"[:200]', 'k3-hang-dai'),
    ("json-ngoai", 'if type(kq) is not bool: raise RuntimeError', 'if False: raise RuntimeError', 'k3-json-ngoai'),
    ("hainguon-map", '        so, loi = 0, None', '        so, loi = 0, None\n        _LOI_KHE_1460.pop(ten, None)', 'k3-hainguon'),
    ("meta-loi", 'return dung_hang_1521(hang, lambda h: h.startswith("TIN_DUNG_GIA (") and dau in h)', 'return hang.startswith("TIN_DUNG_GIA (") and dau in hang', 'meta-loi-k5-ngoai'),
    ("meta-dich-bo", 'return dung_hang_1521(phan_hang_dot_bien(chay_ca_dich, "bo", TinHieuChotCa),', 'return (lambda h, *a: h == "TIN_DUNG_GIA (RuntimeError: ca đích bị bỏ qua: bo)")(phan_hang_dot_bien(chay_ca_dich, "bo", TinHieuChotCa),', 'meta-dich-bo'),
    ("meta-transport", ' or not str(e).endswith("PermissionError: quyen")', '', 'meta-transport'),
    ("meta-api", ' and x.args == ("Path.symlink_to không có",)', '', 'meta-api'),
]]
# J01: bộ bọc chỉ nhận đúng đối tượng do spy vừa ném. Lỗi OSError khác phải qua hết bộ phân hạng.
LOI_DOC_THU_MUC_1521 = [("loi-doc-thu-muc-" + t, (('da_nem.append(e)\n            ' + 'raise e', 'da_nem.append(e)\n            raise OSError("vo can")'),), "wp1521-k5-doc-thu-muc-" + t) for t in ("windows", "posix", "windows-duong-khac", "posix-duong-khac", "errno-khac", "oserror")]
LOI_DOC_THU_MUC_1521 += [("loi-doc-thu-muc-so-lan", (('da_nem.append(e)\n            ' + 'raise e',
    'e.filename = "vo can"\n            da_nem.extend((e, e))\n            raise e'),), "wp1521-k5-doc-thu-muc-oserror")]
LOI_TEN_FIXTURE_1521 = [
    ("loi-ten-fixture-sai-doi-so", (('        try: chay()' + '\n        except TenFixtureWindows1521 as e:',
      '        try: raise TenFixtureWindows1521("unrelated", "vo can")\n        except TenFixtureWindows1521 as e:'),),
     "wp1521-k5-ten-fixture-windows"),
    ("loi-ten-fixture-sai-lop", (('        try: chay()' + '\n        except TenFixtureWindows1521 as e:',
      '        try: raise type("vo can", (TenFixtureWindows1521,), {})(p, x)\n        except TenFixtureWindows1521 as e:'),),
     "wp1521-k5-ten-fixture-windows"),
]
LOI_VO_CAN_1521 += LOI_DOC_THU_MUC_1521 + LOI_TEN_FIXTURE_1521
META_VO_CAN_1521 += [("meta-" + n, (('    k = ca_wp1460(ten)[ten]',
    f'    if ten == {dich!r}: raise KeyError("vo can")\n    k = ca_wp1460(ten)[ten]'),), "wp1521-" + n)
    for n, _, dich in LOI_DOC_THU_MUC_1521 + LOI_TEN_FIXTURE_1521]
DOT_BIEN_WP1460 += [("wp1521-giu-" + n, (('            if type(e) is not TenFixtureWindows1521 or e.args != ' + '(p, x): raise',
    '            if type(e) is not TenFixtureWindows1521: raise' if n.endswith("doi-so") else '            if e.args != (p, x): raise'),),
    "wp1521-" + n, "GIET") for n, _, _ in LOI_TEN_FIXTURE_1521]
DOT_BIEN_WP1460 += [("wp1521-giu-" + n, (('if len(da_nem) != 1 or e is not ' + 'da_nem[0]: raise',
    'if e is not da_nem[0]: raise' if n.endswith('so-lan') else 'if len(da_nem) != 1: raise'),),
                     "wp1521-" + n, "GIET") for n, _, _ in LOI_DOC_THU_MUC_1521]
# Hai điểm bắt sentinel có cùng luật nhưng hai đường gọi phân biệt được.
DOT_BIEN_WP1460 += [("wp1521-meta-" + t, ((cu, moi),), "wp1521-meta-" + t, "GIET") for t, cu, moi in [
    ("bool-bo", '            nem_loi_1460([e], lambda x: type(x) is EpBoolBoQua1460 and x.args == ("BO_QUA_1460",))', '            pass'),
    ("chuoi", '        nem_loi_1460([e], lambda x: type(x) is EpBoolBoQua1460 and x.args == ("BO_QUA_1460",))\n        return False', '        pass\n        return False'),
]]

LENH_KIEM_HOP_DONG = r'''"""Lenh kiem hop dong bien_nhan_audit.v1 (wp1460 B1a). python3 -B <tep> <thu muc hop_dong> [--dot-bien]"""
import copy, datetime, json, re, sys
import jsonschema
JOB_THU, JOB_GOP, TIEN_TO_MANH, CRON_GHIM = "bien-nhan-audit", "dot-bien-gop", "dot-bien-manh", "17 19 * * 6"

def nap(d):
    d = d.rstrip("/") + "/"
    return (json.load(open(d + "bien_nhan_audit.v1.schema.json", encoding="utf-8")), json.load(open(d + "fixture.json", encoding="utf-8")))

def bo_kiem(S):
    jsonschema.Draft202012Validator.check_schema(S)
    return {"bien_nhan": jsonschema.Draft202012Validator(S),
            "dau_job": jsonschema.Draft202012Validator({"$schema": S["$schema"], "$ref": "#/$defs/dau_job_v1", "$defs": S["$defs"]})}

def tro(doc, duong):
    o = doc
    for k in [x.replace("~1", "/").replace("~0", "~") for x in duong.split("/")[1:]]:
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o

def ap(doc, sua):
    for s in sua or []:
        cha, _, cuoi = s["duong"].rpartition("/")
        o, cuoi = tro(doc, cha), cuoi.replace("~1", "/").replace("~0", "~")
        if isinstance(o, list) and cuoi == "-":
            o.append(s["gia_tri"])
        elif s.get("xoa"):
            del o[int(cuoi) if isinstance(o, list) else cuoi]
        else:
            o[int(cuoi) if isinstance(o, list) else cuoi] = s["gia_tri"]
    return doc

def khoa_tu_ten(ten):
    m = re.fullmatch(r"(.+) \((.+)\)", ten)
    return f"{m[1]}-{m[2]}" if m else ten

def doc_moc(v):
    try:
        return datetime.datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return None

def khung_cron(tao):
    """Moc `17 19 * * 6` (thu Bay 19:17 UTC) gan nhat <= tao."""
    t = tao.replace(hour=19, minute=17, second=0) - datetime.timedelta(days=(tao.weekday() - 5) % 7)
    return t if t <= tao else t - datetime.timedelta(days=7)

def tieu_dung(V, b, rest, ngoai, bo=None, hop_le=None):
    """Luat C cua ben tieu dung, tung VI TU co ten. Tra (tap luat vi pham, canh bao, moc tinh tuoi). `bo` = ten vi tu bi go (dot bien);
    `hop_le` = ket qua kiem hinh da co cua b (None thi tu kiem)."""
    if not (V["bien_nhan"].is_valid(b) if hop_le is None else hop_le) or b["ok"] is not True:
        return {"C1"}, [], None
    vp, run, lu, sk = set(), rest["run"], b["luot"], b["su_kien"]
    def vt(ten, dk):                           # ten = "<luat>.<vi tu>"
        if ten != bo and not dk: vp.add(ten.split(".")[0])
    E = ngoai["job_ky_vong"]                   # ten job ben tieu dung TU lap tu tep workflow tai H
    moi = {}                                   # ten job -> ban ghi REST co run_attempt lon nhat
    for j in rest["jobs"]:
        if j["name"] not in moi or j["run_attempt"] > moi[j["name"]]["run_attempt"]:
            moi[j["name"]] = j
    cap = [(j["name"], j["run_attempt"]) for j in rest["jobs"]]
    vt("C1.attempt_moi_nhat", lu["run_attempt"] == run["run_attempt"])
    vt("C2.run_completed", run["status"] == "completed")
    vt("C2.run_success", run["conclusion"] == "success")
    vt("C2.moi_job_success", all(j["conclusion"] == "success" for j in moi.values()))
    vt("C3.kho", b["kho"] == run["repository"]["full_name"])
    vt("C3.kho_id", b["kho_id"] == run["repository"]["id"])
    vt("C3.duong_dan", b["workflow"]["duong_dan"] == run["path"])
    vt("C3.run_id", lu["run_id"] == run["id"])
    vt("C3.su_kien_ten", sk["ten"] == run["event"])
    vt("C3.sha_rest", sk["sha"] == run["head_sha"])
    vt("C3.sha_h", sk["sha"] == ngoai["h"])
    hang = {r["ten"]: r for r in b["job"]}
    vt("C4.rest_khong_trung", len(cap) == len(set(cap)))
    vt("C4.rest_du", set(moi) == set(E))
    vt("C4.dong_khong_trung", len(b["job"]) == len(hang))
    vt("C4.tap_ten", set(hang) == set(E))
    vt("C4.ky_vong", b["kiem_ke_job"]["ky_vong"] == sorted(E))
    vt("C4.thuc_co", b["kiem_ke_job"]["thuc_co"] == sorted(E))
    cung = [(r, moi[t]) for t, r in hang.items() if t in moi]
    vt("C4.job_id", all(r["job_id"] == j["id"] for r, j in cung))
    vt("C4.run_attempt", all(r["run_attempt"] == j["run_attempt"] for r, j in cung))
    vt("C4.khoa", all(r["khoa"] == khoa_tu_ten(r["ten"]) for r in b["job"]))
    vt("C4.tu_than", all(r["tu_than"] == (r["ten"] == JOB_THU) for r in b["job"]))
    vt("C4.ten_dau", all(r["dau_job"]["ten"] == f"dau-job-{lu['run_id']}-{j['run_attempt']}-{khoa_tu_ten(r['ten'])}" for r, j in cung))
    vt("C5.job_sha", all(r["checkout_sha"] == sk["sha"] for r in b["job"]))
    vt("C5.manh_head", all(m["head"] == sk["sha"] for m in b["manh"]))
    vt("C5.tree_h", all(r["checkout_tree"] == ngoai["tree_h"] for r in b["job"]))
    ky = {}                                    # khoa job manh -> k, lap tu E (doc lap voi bien nhan va REST)
    for t in E:
        m = re.fullmatch(re.escape(TIEN_TO_MANH) + r" \((0|[1-9][0-9]*)\)", t)
        if m: ky[khoa_tu_ten(t)] = int(m[1])
    ten_theo_khoa = {khoa_tu_ten(t): t for t in E}
    att = lambda khoa: moi.get(ten_theo_khoa.get(khoa), {}).get("run_attempt")   # attempt REST moi nhat cua job mang khoa ay
    co = [m for m in b["manh"] if m["khoa_job"] in ky and att(m["khoa_job"]) is not None]
    vt("C6.manh_khong_trung", len(b["manh"]) == len({m["khoa_job"] for m in b["manh"]}))
    vt("C6.tap_manh", {m["khoa_job"] for m in b["manh"]} == set(ky))
    vt("C6.job_le_luot", all(j["run_attempt"] <= lu["run_attempt"] for j in moi.values()))
    vt("C6.chi_so", all(m["manh"] == ky[m["khoa_job"]] for m in co))
    vt("C6.attempt", all(m["attempt_ben_san_xuat"] == att(m["khoa_job"]) for m in co))
    vt("C6.le_gop", att(JOB_GOP) is not None and all(att(m["khoa_job"]) <= att(JOB_GOP) for m in co))
    vt("C6.ten_artifact", all(m["artifact"]["ten"] == f"{TIEN_TO_MANH}-{lu['run_id']}-{att(m['khoa_job'])}-{ky[m['khoa_job']]}" for m in co))
    vt("C7.job_truoc", b["dau_hieu_duong"]["job_truoc_success"] == f"{len(E) - 1}/{len(E) - 1}")
    vt("C7.manh", b["dau_hieu_duong"]["manh"] == f"{len(ky)}/{len(ky)}")
    kho = {a["id"]: a for a in rest["artifacts"]}
    dau = [(r["dau_job"], "dau-job.json", r) for r in b["job"]]
    mnh = [(m["artifact"], f"manh-{m['manh']}.json", m) for m in b["manh"]]
    cr = [(a, kho[a["id"]]) for a, _, _ in dau + mnh if a["id"] in kho]
    ct = [(a, ten, d, ngoai["tai_ve"][str(a["id"])]) for a, ten, d in dau + mnh if str(a["id"]) in ngoai["tai_ve"]]
    c1 = [x for x in ct if len(x[3]["tep"]) == 1 and x[3]["tep"][0]["ten"] == x[1]]      # dung MOT tep, dung ten
    vt("C8.co_trong_rest", len(cr) == len(dau + mnh))
    vt("C8.ten", all(a["ten"] == r["name"] for a, r in cr))
    vt("C8.digest_rest", all(a["digest"] == r["digest"] for a, r in cr))
    vt("C8.chua_het_han", all(r["expired"] is False for a, r in cr))
    vt("C8.da_tai", len(ct) == len(dau + mnh))
    vt("C8.goi", all(a["digest"] == "sha256:" + t["sha256_goi"] for a, _, _, t in ct))
    vt("C8.mot_tep", len(c1) == len(ct))
    vt("C8.tep_bam", all(a["sha256_noi_dung"] == t["tep"][0]["sha256"] for a, _, _, t in c1))
    nd = [(t["tep"][0]["noi_dung"], d) for a, ten, d, t in c1 if ten == "dau-job.json"]
    nho = V.setdefault("nho", {})                # nho ket qua kiem hinh dau theo noi dung
    def dau_hop_le(n):
        k = json.dumps(n, sort_keys=True)
        if k not in nho: nho[k] = V["dau_job"].is_valid(n)
        return nho[k]
    ok = [(n, d) for n, d in nd if dau_hop_le(n)]
    vt("C11.hinh", len(ok) == len(nd))
    vt("C11.khoa_job", all(n["khoa_job"] == d["khoa"] for n, d in ok))
    vt("C11.run_id", all(n["run_id"] == lu["run_id"] for n, d in ok))
    vt("C11.run_attempt", all(n["run_attempt"] == d["run_attempt"] for n, d in ok))
    vt("C11.su_kien_sha", all(n["su_kien_sha"] == sk["sha"] for n, d in ok))
    vt("C11.checkout_sha", all(n["checkout_sha"] == d["checkout_sha"] for n, d in ok))
    vt("C11.checkout_tree", all(n["checkout_tree"] == d["checkout_tree"] for n, d in ok))
    nm = [(t["tep"][0]["noi_dung"], d) for a, ten, d, t in c1 if ten != "dau-job.json"]
    om = [(n, d) for n, d in nm if isinstance(n, dict)]
    vt("C12.la_object", len(om) == len(nm))
    vt("C12.head", all(n.get("head") == d["head"] for n, d in om))
    vt("C12.manh", all(type(n.get("manh")) is int and n.get("manh") == d["manh"] for n, d in om))
    tao = doc_moc(sk["run_created_at"])
    vt("C9.tao_khop_rest", sk["run_created_at"] == run["created_at"])
    vt("C9.lich_hop_le", tao is not None)
    if sk["ten"] == "schedule":
        vt("C9.cron_ghim", sk["cron"] == CRON_GHIM)
        vt("C9.khung", tao is None or sk["khung_danh_nghia_utc"] == khung_cron(tao).strftime("%Y-%m-%dT%H:%M:%SZ"))
    canh = ["C10"] if bo != "C10.canh_bao" and b["dinh_danh_definition"]["trang_thai"] == "not_measured" else []
    return vp, canh, sk.get("khung_danh_nghia_utc") or sk["run_created_at"]

class LechDauTien(Exception):
    """Tin hieu RIENG cua bo kiem: phep kiem dau tien lech (dung cho dot bien; ngoai le khac KHONG duoc tinh la giet)."""

def chay(S, F, bo=None, som=False):
    """Chay moi phep kiem. Tra (danh sach lech, bo dem, tap luat duoc phu). `bo` (go mot vi tu) chi anh huong phan ngu nghia nen chi chay phan ay."""
    V, sai, dem, phu = bo_kiem(S), [], {"hinh": 0, "ngu_nghia": 0, "tu_vung": 0, "doi_tuong": 0}, set()
    def hop(nen, doc): return V["dau_job" if nen == "dau_job" else "bien_nhan"].is_valid(doc)
    def lech(x):
        sai.append(x)
        if som: raise LechDauTien(x)
    ten = [c["ten"] for c in F["ca"]]
    assert len(ten) == len(set(ten)), "ten ca trung"
    for t in [] if bo else F["tu_vung"]:         # moi dia diem co pattern: mau hop le; bien the thi khong
        bien = [t["mau"] + "\n", t["mau"] + "\r\n", " " + t["mau"], t["mau"] + " ", 5, None, [t["mau"]]] + t["sai"]
        for gt, mong in [(t["mau"], True)] + [(x, False) for x in bien]:
            dem["tu_vung"] += 1
            if hop(t["nen"], ap(copy.deepcopy(F["nen"][t["nen"]]), [{"duong": t["duong"], "gia_tri": gt}])) != mong:
                lech(f"TU VUNG {t['dia_diem']}: {gt!r}")
    for t in [] if bo else F["doi_tuong"]:       # moi object: go tung khoa / them khoa la / thay bang chuoi, danh sach deu KHONG hop le
        goc = ap(copy.deepcopy(F["nen"][t["nen"]]), t.get("sua_truoc"))
        o = tro(goc, t["duong"]) if t["duong"] else goc
        bien = [{k: v for k, v in o.items() if k != x} for x in o] + [dict(o, khoa_la=1), "x", [o]]
        for moi, mong in [(o, True)] + [(x, False) for x in bien]:
            dem["doi_tuong"] += 1
            doc = moi if not t["duong"] else ap(copy.deepcopy(goc), [{"duong": t["duong"], "gia_tri": moi}])
            if hop(t["nen"], doc) != mong:
                lech(f"DOI TUONG {t['nen']}{t['duong']}: {sorted(moi) if isinstance(moi, dict) else moi!r}")
    for c in F["ca"]:
        doc = ap(copy.deepcopy(F["nen"][c["nen"]]), c.get("sua"))
        hop_le = c["hinh_hop_le"] if bo else hop(c["nen"], doc)
        dem["hinh"] += 1
        if hop_le != c["hinh_hop_le"]:
            lech("HINH " + c["ten"])
            continue                             # lech hinh: bao rieng, khong roi xuong nhanh ngu nghia
        if c["nen"] == "dau_job":
            continue
        vp, canh, moc = tieu_dung(V, doc, ap(copy.deepcopy(F["nen"]["rest"]), c.get("sua_rest")), ap(copy.deepcopy(F["nen"]["ngoai"]), c.get("sua_ngoai")), bo, hop_le)
        dem["ngu_nghia"] += 1
        if sorted(vp) != sorted(["C1"] if not hop_le else c["vi_pham"]) or canh != c.get("canh_bao", []) or ("moc_tuoi" in c and moc != c["moc_tuoi"]):
            lech(f"NGU NGHIA {c['ten']}: vi pham {sorted(vp)} canh bao {canh} moc {moc}")
        phu |= set(vp) | set(canh) | ({"C9"} if "moc_tuoi" in c else set())
    can = {f"C{i}" for i in range(1, 13)}
    if bo is None and phu != can:
        lech(f"PHU LUAT thieu {sorted(can - phu)}")
    return sai, dem, phu

def vi_tri_schema(S):
    """Moi cho noi long schema: (mo ta, ham sua tren ban sao)."""
    ra = []
    def di(n, duong):
        if isinstance(n, dict):
            for k in ("pattern", "minLength", "minimum", "minItems", "uniqueItems", "const", "maxContains", "type"):
                if k in n: ra.append((f"{duong}: go {k}", duong, ("go", k)))
            if "contains" in n: ra.append((f"{duong}: go contains", duong, ("go", "contains")))
            if n.get("additionalProperties") is False: ra.append((f"{duong}: mo additionalProperties", duong, ("mo", None)))
            for x in n.get("required", []): ra.append((f"{duong}: bo required {x}", duong, ("req", x)))
            for i in range(len(n.get("oneOf", []))): ra.append((f"{duong}: bo nhanh oneOf[{i}]", duong, ("oneOf", i)))
            for k, v in n.items(): di(v, f"{duong}/{k}")
        elif isinstance(n, list):
            for i, v in enumerate(n): di(v, f"{duong}/{i}")
    di(S, "")
    return ra

def sua_schema(S, duong, lenh):
    S = copy.deepcopy(S)
    n = tro(S, duong) if duong else S
    if lenh[0] == "go":
        del n[lenh[1]]
        if lenh[1] == "contains": n.pop("maxContains", None)
    elif lenh[0] == "mo": n["additionalProperties"] = True
    elif lenh[0] == "req": n["required"].remove(lenh[1])
    else: del n["oneOf"][lenh[1]]
    return S

def dot_bien(S, F):
    """Moi dot bien phai lam `chay` bao LECH ma KHONG nem ngoai le. Tra (giet, tong, danh sach song/loi)."""
    ten_vt = sorted(set(re.findall(r'vt\("(C[0-9]+\.[a-z_0-9]+)"', open(__file__, encoding="utf-8").read())) | {"C10.canh_bao"})
    ds = [("vi tu " + t, lambda t=t: chay(S, F, bo=t, som=True)) for t in ten_vt]
    ds += [("schema " + mt, lambda d=d, l=l: chay(sua_schema(S, d, l), F, som=True)) for mt, d, l in vi_tri_schema(S)]
    def loi_gia(): raise KeyError("tu kiem")       # tu kiem bo phan hang: ngoai le KHONG duoc tinh la giet
    giet, xau = 0, []
    for ten, f in ds + [("TU KIEM ngoai le vo can", loi_gia)]:
        try:
            f()
            ket = "SONG"
        except LechDauTien:                        # CHI tin hieu rieng cua bo kiem moi la giet
            ket = "GIET"
        except Exception as e:                     # noqa: BLE001
            ket = f"LOI {type(e).__name__}"
        if ten.startswith("TU KIEM"):
            if ket != "LOI KeyError": xau.append(f"TU KIEM bo phan hang hong: {ket}")
        elif ket == "GIET": giet += 1
        else: xau.append(f"{ket} (khong tinh la giet): {ten}")
    return giet, len(ds), xau, len(ten_vt)

if __name__ == "__main__":
    S, F = nap(sys.argv[1])
    sai, dem, phu = chay(S, F)
    n = sum(dem.values())
    print(f"FIXTURE: {n - len(sai)}/{n} phep kiem dung ky vong · hinh {dem['hinh']} · ngu nghia {dem['ngu_nghia']} · tu vung {dem['tu_vung']} · doi tuong {dem['doi_tuong']} · luat duoc phu {len(phu)}/12")
    for x in sai: print("LECH:", x)
    if "--dot-bien" in sys.argv[2:] and not sai:
        giet, tong, xau, so_vt = dot_bien(S, F)
        print(f"DOT BIEN: giet {giet}/{tong} · vi tu {so_vt} · noi long schema {tong - so_vt}")
        for x in xau: print("LECH:", x)
        sai += xau
    print("TONG:", "DAT" if not sai else "DO")
    sys.exit(1 if sai else 0)
'''


MAU_PHAN_CHUNG = re.compile(r"PHẢN CHỨNG: ([1-9]\d*)/(\d+) đỏ đúng")


def nhan_phan_chung(rc, ban_in, loi):
    """wp2052: lý do KHÔNG nhận kết quả `phan_chung()` chạy ở tiến trình con ([] ⇒ nhận). Không tin rc trơn: đòi dòng tổng
    N/N là dòng CUỐI và duy nhất, cùng đúng N dòng ca `ĐỎ đúng` tên không trùng."""
    if loi is not None:
        return [f"lỗi hạ tầng: {loi}"]
    dong = ban_in.splitlines()
    ca = [x for x in dong if x.startswith("ĐỘT BIẾN ") and x.endswith((": ĐỎ đúng", ": LỌT"))]
    dat = [x for x in ca if x.endswith(": ĐỎ đúng")]
    tong = [m for m in map(MAU_PHAN_CHUNG.fullmatch, dong) if m]
    ly = [f"rc={rc}"] * (rc != 0)
    if len(tong) != 1 or not MAU_PHAN_CHUNG.fullmatch(dong[-1]) or tong[0][1] != tong[0][2]:
        return ly + ["không có đúng một dòng tổng N/N ở cuối"]
    return ly + ([] if len(ca) == len(dat) == len(set(dat)) == int(tong[0][1]) else ["số dòng ca không khớp dòng tổng"])


CO_PHAN_CHUNG = "--chi-phan-chung"


def vai_phan_chung_con(doi_so):
    """wp2052: None ⇒ không phải vai tiến trình con; 0 ⇒ chạy `phan_chung()`; 2 ⇒ cờ riêng đi kèm đối số khác. Xét TRƯỚC argparse và không
    đăng ký ở đó: `--help` đi kèm không thoát 0, còn dạng viết tắt hay `=giá trị` thành đối số lạ ⇒ argparse thoát 2."""
    if CO_PHAN_CHUNG not in doi_so: return None
    return 0 if doi_so == [CO_PHAN_CHUNG] else 2


def _phan_chung_con():
    return _chay_co_lap([sys.executable, str(pathlib.Path(__file__).resolve()), CO_PHAN_CHUNG])


def chay_cung_phan_chung(tien_kiem, chay_bo, so_worker, chay_con=_phan_chung_con, tai_cho=None, dong_ho=_gio_utc, can=True):
    """wp2052: True ⇔ phản chứng VÀ mọi bộ đạt. N ≥ 2 ⇒ `phan_chung()` ở tiến trình con CÙNG LÚC với `chay_bo()`, CỘNG THÊM vào N
    luồng bộ; N = 1 (mặc định, Windows) ⇒ tuần tự trong tiến trình này như trước. Tiền kiểm đỏ ⇒ bỏ phản chứng, vẫn chạy đủ bộ.
    Hai phía luôn chạy hết: đỏ bên này không cắt bên kia. `can` False (`can_phan_chung`) ⇒ chỉ chạy bộ."""
    if not tien_kiem:
        chay_bo()
        return False
    if not can:
        return chay_bo() is True
    if so_worker < 2:
        pc = (tai_cho or phan_chung)() is True
        return chay_bo() is True and pc
    def _do():
        bd = dong_ho()
        try:
            kq = chay_con()
        except Exception as e:  # noqa: BLE001 — cùng luật `_mot` của `chay_moi`: ngoại lệ là lỗi hạ tầng ⇒ ĐỎ
            kq = -1, "", f"ngoại lệ {type(e).__name__}: {e}"
        return kq, bd, dong_ho()
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
        tl = ex.submit(_do)
        bo = chay_bo()
        (rc, ban_in, loi), bd, kt = tl.result()
    print(ban_in, end="" if ban_in.endswith("\n") else "\n")
    ly = nhan_phan_chung(rc, ban_in, loi)
    for x in ly: print("ĐỎ: phản chứng (tiến trình con):", x)
    print("CI_DANG_KY_PHAN_CHUNG " + json.dumps({"rc": rc, "giay": round((kt - bd).total_seconds(), 3),
                                                 "bat_dau_utc": _iso(bd), "ket_thuc_utc": _iso(kt)}))
    return not ly and bo is True


def ca_wp2052(M, long_nhau=os.name != "nt"):
    """wp2052: {tên ca: đạt} đo CHÍNH hai hàm của module `M` (bản thật hay bản sao đột biến). Không ca nào chạy `phan_chung()` thật."""
    tot, kq = "ĐỘT BIẾN a: ĐỎ đúng\nĐỘT BIẾN b: ĐỎ đúng\nPHẢN CHỨNG: 2/2 đỏ đúng\n", {}
    c = "--chi-phan-chung"
    kq["vai-mot-minh"] = M.vai_phan_chung_con([c]) == 0
    kq["vai-khong-co"] = [M.vai_phan_chung_con(x) for x in ([], ["--chay"], ["--help"])] == [None] * 3
    kq["vai-di-kem"] = [M.vai_phan_chung_con(x) for x in ([c, "--chay"], ["--chay", c], [c, "--help"], ["-h", c], [c, c], ["--mutant", c])] == [2] * 6
    kq["nhan-tot"] = M.nhan_phan_chung(0, tot, None) == []
    for ten, rc, ra, loi in (("rc-1", 1, tot, None), ("loi-ha-tang", 0, tot, "hết giờ"), ("rong", 0, "", None),
                             ("mat-dong-tong", 0, tot.rsplit("PHẢN", 1)[0], None), ("tong-lech", 0, tot.replace("2/2", "2/3"), None),
                             ("tong-0", 0, "PHẢN CHỨNG: 0/0 đỏ đúng\n", None), ("tong-khong-cuoi", 0, tot + "gì đó\n", None),
                             ("hai-tong", 0, "PHẢN CHỨNG: 2/2 đỏ đúng\n" + tot, None), ("thieu-ca", 0, tot.split("\n", 1)[1], None),
                             ("trung-ten", 0, tot.replace(" b:", " a:"), None), ("co-lot", 0, "ĐỘT BIẾN c: LỌT\n" + tot, None)):
        kq["nhan-" + ten] = M.nhan_phan_chung(rc, ra, loi) != []

    def goi(tien_kiem, N, bo=True, con=None, tai_cho=True):
        nk, out = [], io.StringIO()
        def _ghi(ten, tra):
            def f():
                nk.append(ten)
                if isinstance(tra, Exception): raise tra
                return tra
            return f
        with contextlib.redirect_stdout(out):
            r = M.chay_cung_phan_chung(tien_kiem, _ghi("bo", bo), N, chay_con=_ghi("con", con or (0, tot, None)), tai_cho=_ghi("tai-cho", tai_cho))
        return r, sorted(nk) if N > 1 else nk, out.getvalue()
    kq["N1-tuan-tu-tai-cho"] = goi(True, 1)[:2] == (True, ["tai-cho", "bo"])
    kq["N1-phan-chung-do-van-chay-bo"] = goi(True, 1, tai_cho=False)[:2] == (False, ["tai-cho", "bo"])
    kq["N1-bo-do"] = goi(True, 1, bo=False)[:2] == (False, ["tai-cho", "bo"])
    kq["N2-dat"] = goi(True, 2)[:2] == (True, ["bo", "con"])
    kq["N2-bo-do"] = goi(True, 2, bo=False)[:2] == (False, ["bo", "con"])
    r = goi(True, 2, con=(1, tot, None))
    kq["N2-con-do-van-in-tron"] = r[:2] == (False, ["bo", "con"]) and tot in r[2] and "ĐỎ: phản chứng (tiến trình con): rc=1" in r[2]
    r = goi(True, 2, con=OSError("x"))
    kq["N2-con-nem-la-do"] = r[:2] == (False, ["bo", "con"]) and "ngoại lệ OSError: x" in r[2]
    kq["tien-kiem-do-bo-phan-chung-van-chay-bo"] = [goi(False, n)[:2] for n in (1, 2)] == [(False, ["bo"])] * 2
    a, b = threading.Event(), threading.Event()   # chồng nhau thật: mỗi phía CHỜ phía kia đã vào
    gap = []
    with contextlib.redirect_stdout(io.StringIO()):
        M.chay_cung_phan_chung(True, lambda: (a.set(), gap.append(b.wait(5)))[0] is None, 2,
                               chay_con=lambda: (b.set(), gap.append(a.wait(5)), (0, tot, None))[2])
    kq["N2-chay-chong-nhau"] = gap == [True, True]
    if long_nhau: kq["long-nhau-het-gio-don-ca-chau"] = _long_nhau_het_gio(M)
    return kq


def _long_nhau_het_gio(M):
    """wp2052: lớp ngoài hết giờ khi đang có `_chay_co_lap` lồng bên trong ⇒ cháu (nhóm khác, session khác) cũng phải chết; tiến trình ngoài cây còn nguyên."""
    ma = ("import importlib.util as u, sys\ns = u.spec_from_file_location('m', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m)\n"
          "m._chay_co_lap([sys.executable, '-c', 'import os, sys, time; open(sys.argv[1], \"w\").write(str(os.getpid())); time.sleep(600)', sys.argv[2]])")
    ngoai, pid = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"]), None
    with tempfile.TemporaryDirectory(prefix="wp2052-long-") as t:
        tep = pathlib.Path(t, "pid")
        try:
            for han in (10, 40, 160):   # máy chậm: cháu chưa kịp ghi PID là chưa dựng được ca, thử lại với hạn dài hơn; không tính là lỗi dọn
                tep.unlink(missing_ok=True)
                _, _, loi = M._chay_co_lap([sys.executable, "-c", ma, M.__file__, str(tep)], gioi_han=han)
                with contextlib.suppress(OSError, ValueError):
                    v = int(tep.read_text())
                    if v > 0:
                        pid = v
                        break
            if pid is None: return None   # hết ba lượt chưa có PID hợp lệ ⇒ chưa dựng được ca
            return loi == f"hết giờ {han} giây" and not M._pid_song(pid) and ngoai.poll() is None
        finally:
            ngoai.kill(); ngoai.wait()
            if pid and M._pid_song(pid):
                with contextlib.suppress(OSError): os.kill(pid, signal.SIGKILL)


DOT_BIEN_WP2052 = [   # (tên, cũ, mới, ĐÚNG tập ca phải đỏ)
    *([("dau-khong-noi", '    moc = os.environ.get(BIEN_MOC, "") + moc  #',
        lambda: f"    moc = {os.environ.get(BIEN_MOC, '')!r} + moc  #", {"long-nhau-het-gio-don-ca-chau"})] if os.name != "nt" else []),
    ("vai-nhan-di-kem", '    return 0 if doi_so == [CO_PHAN_CHUNG] else 2\n', '    return 0\n', {"vai-di-kem"}),
    ("vai-chi-xet-dau", '    if CO_PHAN_CHUNG not in doi_so: return None\n', '    if doi_so[:1] != [CO_PHAN_CHUNG]: return None\n', {"vai-di-kem"}),
    ("bo-rc", '    ly = [f"rc={rc}"] * (rc != 0)\n', '    ly = []\n', {"nhan-rc-1", "N2-con-do-van-in-tron"}),
    ("bo-loi-ha-tang", '    if loi is not None:\n        return [f"lỗi hạ tầng', '    if False:\n        return [f"lỗi hạ tầng', {"nhan-loi-ha-tang", "N2-con-nem-la-do"}),
    ("bo-so-tong", ' or tong[0][1] != tong[0][2]:', ':', {"nhan-tong-lech"}),
    ("nhan-tong-0", 'PHẢN CHỨNG: ([1-9]\\d*)/', 'PHẢN CHỨNG: (\\d+)/', {"nhan-tong-0"}),
    ("bo-tong-cuoi", ' or not MAU_PHAN_CHUNG.fullmatch(dong[-1])', '', {"nhan-tong-khong-cuoi"}),
    ("nhan-hai-tong", 'if len(tong) != 1 or', 'if not tong or', {"nhan-hai-tong"}),
    ("bo-dem-ca", 'len(ca) == len(dat) == len(set(dat)) == int(tong[0][1])', 'len(ca) == len(dat) == len(set(dat))', {"nhan-thieu-ca"}),
    ("bo-trung-ten", 'len(dat) == len(set(dat)) == int', 'len(dat) == int', {"nhan-trung-ten"}),
    ("bo-lot", 'if len(ca) == len(dat) ==', 'if len(dat) ==', {"nhan-co-lot"}),
    ("N2-tuan-tu", '        tl = ex.submit(_do)\n        bo = chay_bo()\n', '        bo = chay_bo()\n        tl = ex.submit(_do)\n', {"N2-chay-chong-nhau"}),
    ("N2-bo-qua-bo", '    return not ly and bo is True\n', '    return not ly\n', {"N2-bo-do"}),
    ("N1-cat-som", '        return chay_bo() is True and pc\n', '        return pc and chay_bo() is True\n', {"N1-phan-chung-do-van-chay-bo"}),
    ("tien-kiem-do-khong-chay-bo", '        chay_bo()\n        return False\n', '        return False\n', {"tien-kiem-do-bo-phan-chung-van-chay-bo"}),
]


def dot_bien_wp2052():
    """[(tên, giết đúng)]: bản sao đột biến phải làm đỏ ĐÚNG tập ca khai; không áp được, ném hay đỏ lệch tập ⇒ False."""
    dau, moc, duoi = pathlib.Path(__file__).read_text(encoding="utf-8").partition("\nDOT_BIEN_WP2052 = [")
    ra = []
    with tempfile.TemporaryDirectory(prefix="wp2052-dot-bien-") as t:
        for i, (ten, cu, moi, dich) in enumerate([("nen", "", "", set())] + DOT_BIEN_WP2052):
            moi = moi() if callable(moi) else moi
            ban = dau.replace(cu, moi) if cu and dau.count(cu) == 1 else dau if not cu else None
            do = None
            if ban is not None:
                try:
                    kq = ca_wp2052(nap_ban_sao(ban + moc + duoi, t, f"w{i}"), os.name != "nt" and ten in ("nen", "dau-khong-noi"))
                    do = {c if dat is False else f"CHƯA DỰNG ĐƯỢC {c}" for c, dat in kq.items() if dat is not True}
                except Exception as e:  # noqa: BLE001 — ném là lỗi vô can, KHÔNG phải giết
                    do = {f"NÉM {type(e).__name__}: {e}"}
            ra.append((ten, do == dich))
            if do != dich: print(f"ĐỘT BIẾN wp2052 {ten}: cần đỏ {sorted(dich)}, đo {sorted(do) if do is not None else 'KHÔNG ÁP ĐƯỢC'}")
    return ra


def ca_chon_bo(M):
    """{tên ca: đạt} đo CHÍNH các hàm chọn bộ của module `M`."""
    kq, tat = {}, set(M.MOI)
    def chay(doi): return {p for p, (co, _) in M.chon_bo(doi).items() if co}
    kq["khong-do-duoc-va-rong-chay-du"] = chay(None) == chay(set()) == tat and M.can_phan_chung(None) and M.can_phan_chung(set())
    kq["tai-lieu-khong-chay-gi"] = chay({"docs/x.md", "README.md", "ops/khac.py", ".agents/skills/x/y.py"}) == set() and not M.can_phan_chung({"docs/x.md"})
    kq["vung-chung-chay-du"] = all(chay({x}) == tat and M.can_phan_chung({x}) for x in (*M.VUNG_CHUNG, "pyproject.toml", "ops/cai_actionlint.sh", "ops/cong_cu.yaml"))
    kq["chinh-bo-va-tep-dich"] = all(p in chay({p}) and p in chay({p[:-len("_test.py")] + ".py"}) for p in M.MOI)
    kq["tung-phu-thuoc"] = all(p in chay({x + "tep_moi" * x.endswith("/")}) for p, ds in M.PHU_THUOC.items() for x in ds)
    kq["vung-dot-bien-nam-trong-chon"] = all(p in chay({x + "tep_moi" * x.endswith("/")}) for p in M.NHE for x in (*M.VUNG_THEM.get(p, ()), *M.TIEN_TO_THEM.get(p, ())))
    agy, ds = {".claude/dev/" + x for x in ("agy_route_test.py", "launcher_agy_test.py", "launcher_agy_api_test.py")}, "ops/deepseek_ban_va_test.py"
    kq["agy-dung-ba-bo"] = chay({".claude/dev/agy_route.py"}) == agy
    kq["launcher-dung-bay-bo"] = chay({".claude/dev/launcher.py"}) == (agy - {".claude/dev/agy_route_test.py"}) | {".claude/dev/launcher_agy_run_test.py", ".claude/dev/mcp_github_doc_test.py", "ops/don_rac_test.py",
                                                                              "ops/kiem_dong_wp_gate_test.py", "ops/kiem_dong_wp_mo_lai_test.py"}
    kq["deepseek-rieng"] = chay({"ops/deepseek_ban_va.py"}) == {ds}
    kq["bo-thieu-muc-van-chay"] = M.chon_bo({"docs/x.md"}, ["ops/moi_test.py"])["ops/moi_test.py"][0] is True
    kq["phan-chung-theo-phu-thuoc"] = all(M.can_phan_chung({x + "tep_moi" * x.endswith("/")}) for x in M.PHU_THUOC_PHAN_CHUNG)
    lay = lambda **e: M.doc_diff_chon({M.BIEN_SU_KIEN: "pull_request", **e}, doc=lambda env: {"docs/x.md"})
    kq["nhanh-dich"] = lay(GITHUB_BASE_REF="master") == {"docs/x.md"} and lay() is None and lay(GITHUB_BASE_REF="mission/a") is None \
        and M.doc_diff_chon({M.BIEN_SU_KIEN: "push"}, doc=lambda env: {"a"}) == {"a"}
    d, kh, can, dong = M.lap_lich({"ops/deepseek_ban_va.py"}, {"ops/deepseek_ban_va.py"})
    kq["lich-hep"] = list(d) == [ds] and kh == {} and can is False and len(dong) == len(tat) + 2 and dong[-1].endswith(f"chay=1 bo_qua={len(tat) - 1} so={len(tat)}")
    d, kh, can, _ = M.lap_lich(None, None, manh=M.BO_MANH)
    kq["lich-du"] = set(d) == tat and set(kh) == set(M.NHE) and kh[M.BO_MANH][0] == M.CHE_DO_NHE and all(v[0] == M.DAY_DU for p, v in kh.items() if p != M.BO_MANH) and can is True
    d, kh, _, _ = M.lap_lich(None, {"docs/x.md"})
    kq["nhanh-khac-du-bo-giu-che-do"] = set(d) == tat and {v[0] for v in kh.values()} == {M.CHE_DO_NHE}
    # Chọn đột biến theo phần sửa: chế độ, biến SHA gốc, và dòng tổng nào được nhận ở chế độ nào.
    che = lambda *x: {p for p, v in M.lap_lich(set(x), set(x))[1].items() if v[0] == M.CHE_DO_CHON}
    kq["chon-khi-cham-tep-khac"] = che(".claude/dev/packet_loop.py") == {"ops/don_rac_test.py", "ops/gate_output_doi_chieu_test.py"} and che(".claude/dev/agy_route.py") == {".claude/dev/agy_route_test.py"}
    kq["chon-dung-bon-bo"] = set(M.MAU_CHON) == {ds.replace("deepseek_ban_va", x) for x in ("don_rac", "gate_output_doi_chieu", "land_evidence_nguon")} | {".claude/dev/agy_route_test.py"} and {v[0] for v in M.lap_lich(set(), set())[1].values()} & {M.CHE_DO_CHON} == set()
    kq["chon-khong-khi-vung-chung"] = not any(che("ops/don_rac.py", x) for x in (M.TEP_CHON, *M.VUNG_CHUNG, "ops/cong_cu.yaml"))
    kq["sua-mo-dun-chon-chay-cac-bo-dung-no"] = chay({M.TEP_CHON}) == set(M.MAU_CHON) | {"ops/chon_dot_bien_test.py"}
    p = "ops/don_rac_test.py"
    with patch.dict(os.environ, {M.BIEN_GOC: "f" * 40}):
        kq["chon-env"] = M.env_theo_che_do(p, M.CHE_DO_CHON) == {M.BIEN_CHON: "f" * 40} and M.env_theo_che_do(p, M.DAY_DU) == {M.BIEN_CHON: None} and M.env_theo_che_do(ds, M.CHE_DO_CHON) == {}
    du = "CA: 2/2 dat\nDOT BIEN: 3/3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT (1 dot bien)\nTONG: DAT\n"
    ch = lambda a, b, c=2, k=9: f"CA: {c}/2 dat\nDOT BIEN CHON: {a}/{b} bi giet dung ly do, bo qua {k} khong bi cham\nTU KIEM PHAN HANG: DAT (0 dot bien)\nTONG: DAT\n"
    agy = lambda a, b, k: f"agy_route tests: 2/2 ca QUA · {a}/{b} dot bien GIET, bo qua {k} khong bi cham\n"
    def do(ra, cd, p=p):
        with contextlib.redirect_stdout(io.StringIO()):
            return M.chay_moi({p: M.MOI[p]}, chay_mot=lambda _: (0, ra), kh={p: (cd, "")}, doc_nen_windows=lambda: False)
    kq["chon-dong-tong"] = [do(ch(1, 1), M.CHE_DO_CHON), do(ch(0, 0), M.CHE_DO_CHON), do(du, M.CHE_DO_CHON), do(du, M.DAY_DU), do(ch(1, 1), M.DAY_DU), do(ch(1, 2), M.CHE_DO_CHON), do(ch(1, 1, 1), M.CHE_DO_CHON)] == [0, 0, 0, 0, 1, 1, 1]
    kq["chon-bang-rong-la-do"] = [do(ch(0, 0, k=0), M.CHE_DO_CHON), do(ch(1, 1, k=0), M.CHE_DO_CHON), do("TONG: DO\n" + ch(1, 1), M.CHE_DO_CHON)] == [1, 0, 1]
    kq["chon-du-dong-ket"] = [do(ch(1, 1).replace(x, ""), M.CHE_DO_CHON) for x in ("TU KIEM PHAN HANG: DAT (0 dot bien)\n", "TONG: DAT\n")] == [1, 1]
    a = ".claude/dev/agy_route_test.py"
    kq["chon-dong-agy"] = [do(agy(*x), cd, a) for x, cd in (((0, 0, 9), M.CHE_DO_CHON), ((1, 1, 0), M.CHE_DO_CHON), ((0, 0, 0), M.CHE_DO_CHON), ((1, 2, 9), M.CHE_DO_CHON), ((1, 1, 9), M.DAY_DU))] == [0, 0, 1, 1, 1] and do(agy(1, 1, 9).replace("2/2 ca", "1/2 ca"), M.CHE_DO_CHON, a) == 1
    nk = []
    with contextlib.redirect_stdout(io.StringIO()):
        kq["bo-phan-chung-van-chay-bo"] = [M.chay_cung_phan_chung(True, lambda: (nk.append("bo"), r)[1], n, chay_con=lambda: (nk.append("con"), (1, "", None))[1], tai_cho=lambda: nk.append("tc"), can=False)
                                           for n in (1, 2) for r in (True, False)] == [True, False] * 2 and nk == ["bo"] * 4
        bc = {}
        kq["khong-bo-nao-dat"] = M.chay_moi({}, chay_mot=lambda p: (1, ""), bao_cao=bc) == 0 and M.loi_json_thoi_gian(bc, {}) == []
    kq["bang-that-dat"] = M.loi_phu_thuoc(root=ROOT) == []
    b = dict(M.PHU_THUOC); b.pop(ds)
    kq["bang-thieu-thua-go-sai"] = [len(M.loi_phu_thuoc(bang=x, root=ROOT)) for x in (b, {**M.PHU_THUOC, "ops/la_test.py": ()}, {**M.PHU_THUOC, ds: ("ops/khong_co.py",)}, {**M.PHU_THUOC, ds: ("ops/don_rac.py/",)})] == [1] * 4
    return kq


DOT_BIEN_CHON_BO = [
    ("rong-thanh-bo-qua", "        if not doi or p not in PHU_THUOC:", "        if doi is None or p not in PHU_THUOC:", {"khong-do-duoc-va-rong-chay-du"}),
    ("phan-chung-rong-bo-qua", "    return not doi or bool(_cham(doi", "    return doi is None or bool(_cham(doi", {"khong-do-duoc-va-rong-chay-du"}),
    ("bo-vung-chung", "if _cham_vung(x, set(tep) | set(VUNG_CHUNG)) or x.startswith(tuple(dau))", "if x in tep or x.startswith(tuple(dau))", {"vung-chung-chay-du"}),
    ("bo-tien-to", " or x.startswith(tuple(dau)))\n\n\ndef chon_bo", ")\n\n\ndef chon_bo", {"tung-phu-thuoc", "vung-dot-bien-nam-trong-chon", "phan-chung-theo-phu-thuoc"}),
    ("bo-tep-dich", 'muc = (p, p[:-len("_test.py")] + ".py", *PHU_THUOC[p]', "muc = (p, *PHU_THUOC[p]", {"chinh-bo-va-tep-dich", "chon-khi-cham-tep-khac", "sua-mo-dun-chon-chay-cac-bo-dung-no", "agy-dung-ba-bo", "deepseek-rieng", "lich-hep"}),
    ("bang-thieu-vung-dot-bien", '": ("scripts/",),', '": (),', {"vung-dot-bien-nam-trong-chon"}),
    ("che-do-theo-tap-chon", "ke_hoach(doi_che_do, manh=manh)", "ke_hoach(doi, manh=manh)", {"nhanh-khac-du-bo-giu-che-do"}),
    ("nhanh-dich-nao-cung-duoc", ' and env.get("GITHUB_BASE_REF") != "master" else', " and False else", {"nhanh-dich"}),
    ("chay-het", "        ra[p] = (bool(cham), ", "        ra[p] = (True, ", {"tai-lieu-khong-chay-gi", "chon-khi-cham-tep-khac", "sua-mo-dun-chon-chay-cac-bo-dung-no", "agy-dung-ba-bo", "launcher-dung-bay-bo", "deepseek-rieng", "lich-hep"}),
    ("phan-chung-luon-chay", "    if not can:\n        return chay_bo() is True\n", "", {"bo-phan-chung-van-chay-bo"}),
    ("phan-chung-nuot-do", "    if not can:\n        return chay_bo() is True\n", "    if not can:\n        chay_bo()\n        return True\n", {"bo-phan-chung-van-chay-bo"}),
    ("chon-moi-luot", "    if doi and not any(_cham_vung(", "    if True or not any(_cham_vung(", {"lich-du", "chon-dung-bon-bo", "chon-khong-khi-vung-chung", "nhanh-khac-du-bo-giu-che-do"}),
    ("chon-bo-vung-chung", "    if doi and not any(_cham_vung(x, {*VUNG_CHUNG, TEP_CHON}) for x in doi):", "    if doi:", {"chon-khong-khi-vung-chung"}),
    ("chon-khong-dat", "kh.update({p: (CHE_DO_CHON", "({}).update({p: (CHE_DO_CHON", {"chon-khi-cham-tep-khac"}),
    ("chon-ro-bien", "if che_do == CHE_DO_CHON else None} if path", "} if path", {"chon-env"}),
    ("chon-nhan-dong-o-luot-du", "([MAU_CHON[path]] if che_do == CHE_DO_CHON else [])", "([MAU_CHON[path]] if path in MAU_CHON else [])", {"chon-dong-tong", "chon-dong-agy"}),
    ("chon-nhan-lech-so", r"(\d+)/\2 bi giet dung ly do, bo qua", r"(\d+)/\d+ bi giet dung ly do, bo qua", {"chon-dong-tong"}),
    ("chon-nhan-bang-rong", "(?!0/0 bi giet dung ly do, bo qua 0 )", "", {"chon-bang-rong-la-do"}),
    ("chon-bo-cam-do", r'r"(?ms)\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\b).*^CA: ([1-9]\d*)/\1 dat\nDOT BIEN CHON', r'r"(?ms)\A.*^CA: ([1-9]\d*)/\1 dat\nDOT BIEN CHON', {"chon-bang-rong-la-do"}),
    ("chon-agy-nhan-bang-rong", "(?!0/0 dot bien GIET, bo qua 0 )", "", {"chon-dong-agy"}),
    ("chon-agy-nhan-lech-so", r"(\d+)/\2 dot bien GIET, bo qua", r"(\d+)/\d+ dot bien GIET, bo qua", {"chon-dong-agy"}),
    ("chon-theo-nhanh-khac", "    if doi and not any(_cham_vung(x, {*VUNG_CHUNG, TEP_CHON}) for x in doi):", "    if doi_che_do and not any(_cham_vung(x, {*VUNG_CHUNG, TEP_CHON}) for x in doi_che_do):", {"nhanh-khac-du-bo-giu-che-do"}),
    ("chon-khong-doi-tu-kiem", "\\nTU KIEM PHAN HANG: DAT \\(\\d+ dot bien\\)\\nTONG: DAT\\n?\\Z\")\nMAU_CHON", ".*\\nTONG: DAT\\n?\\Z\")\nMAU_CHON", {"chon-du-dong-ket"}),
    ("chon-khong-doi-tong", "dot bien\\)\\nTONG: DAT\\n?\\Z\")\nMAU_CHON", "dot bien\\)\")\nMAU_CHON", {"chon-du-dong-ket"}),
    ("chon-agy-khong-doi-du-ca", "agy_route tests: ([1-9]\\d*)/\\1 ca QUA · (?!0/0", "agy_route tests: ([1-9]\\d*)/\\d+ ca QUA · (?!0/0", {"chon-dong-agy"}),
    ("chon-diff-rong", "    if doi and not any(_cham_vung(", "    if doi is not None and not any(_cham_vung(", {"chon-dung-bon-bo"}),
    ("chon-thieu-mot-bo", '"ops/gate_output_doi_chieu_test.py", "ops/land_evidence_nguon_test.py"), _DONG_CHON)', '"ops/gate_output_doi_chieu_test.py"), _DONG_CHON)', {"chon-dung-bon-bo"}),
    ("chon-quen-phu-thuoc", "    PHU_THUOC[_p] += (TEP_CHON,)\n", "    pass\n", {"sua-mo-dun-chon-chay-cac-bo-dung-no"}),
    ("bang-khong-kiem-duong", "                  if not ((root / x).is_dir()", "                  if False and not ((root / x).is_dir()", {"bang-thieu-thua-go-sai"}),
]


def dot_bien_chon_bo():
    """Như `dot_bien_wp2052`: bản sao đột biến phải đỏ ĐÚNG tập ca khai."""
    dau, moc, duoi = pathlib.Path(__file__).read_text(encoding="utf-8").partition("\nDOT_BIEN_CHON_BO = [")
    ra = []
    with tempfile.TemporaryDirectory(prefix="chon-bo-dot-bien-") as t:
        for i, (ten, cu, moi, dich) in enumerate([("nen", "", "", set())] + DOT_BIEN_CHON_BO):
            try:
                do = {c for c, dat in ca_chon_bo(nap_ban_sao(dau.replace(cu, moi) + moc + duoi, t, f"c{i}")).items() if dat is not True} if not cu or dau.count(cu) == 1 else {"KHÔNG ÁP ĐƯỢC"}
            except Exception as e:  # noqa: BLE001 — ném là lỗi vô can, KHÔNG phải giết
                do = {f"NÉM {type(e).__name__}: {e}"}
            ra.append((ten, do == dich))
            if do != dich: print(f"ĐỘT BIẾN chon-bo {ten}: cần đỏ {sorted(dich)}, đo {sorted(do)}")
    return ra


def phan_chung():
    """Mỗi chốt dùng một bản sao fixture riêng dưới /tmp."""
    # F02 luot 3 — MOT danh sach, MOT diem noi; ten va ket qua o CUNG mot tuple. Hai ban va truoc
    # giu HAI danh sach song song canh bang DO DAI, khong bat lech THU TU (bo ten cuoi ra 64/64
    # True, dao thu tu ra 65/65 True). Khong con `zip` — lop loi chet theo CAU TRUC.
    KQ = []
    def _them(ten, ok):
        if any(t == ten for t, _ in KQ):
            raise AssertionError(f"trung ten ca phan chung: {ten}")
        KQ.append((ten, bool(ok)))
    with tempfile.TemporaryDirectory(prefix="ci-dang-ky-") as d:
        base = pathlib.Path(d)
        for i, kind in enumerate(("thieu", "mat_tep", "mat_loi_goi", "vi_tri_la")):
            r = base / str(i)
            (r / ".claude/dev").mkdir(parents=True)
            (r / ".github/workflows").mkdir(parents=True)
            (r / ".claude/dev/a_test.py").touch()
            reg, wf = {".claude/dev/a_test.py"}, "python .claude/dev/ci_dang_ky_test.py --chay"
            old = set(DA_NOI)
            try:
                DA_NOI.clear()
                if kind == "thieu": reg.clear()
                elif kind == "mat_tep": reg.add(".claude/dev/mat_test.py")
                elif kind == "mat_loi_goi":
                    DA_NOI.add(".claude/dev/a_test.py"); wf = ""
                else:
                    (r / "la").mkdir(); (r / "la/x_test.py").touch()
                _them(("i-thieu-so", "ii-mat-tep", "iii-mat-loi-goi", "iv-vi-tri-la")[i], bool(kiem(r, reg, wf)[0]))
            finally:
                DA_NOI.clear(); DA_NOI.update(old)
        # WP748 r18 (G5 g17 k01 đỏ vì gương `.codex/` bị Git bỏ qua) — hai chiều trên kho Git
        # thật: bỏ qua+không tracked ⇒ không đếm; KHÔNG bỏ qua, hoặc tracked dù nằm trong
        # thư mục bị bỏ qua, hoặc git không đo được ⇒ vẫn là "vị trí chưa biết".
        g = base / "git-bo-qua"
        (g / ".claude/dev").mkdir(parents=True)
        (g / ".github/workflows").mkdir(parents=True)
        (g / ".claude/dev/a_test.py").touch()
        (g / ".codex/hooks").mkdir(parents=True)
        (g / ".codex/hooks/x_test.py").touch()
        (g / ".gitignore").write_text(".codex/\n", encoding="utf-8")
        def _git(*a):
            subprocess.run(["git", "-C", str(g), *a], check=True, capture_output=True, timeout=120)
        _git("init", "-q")
        reg_g, wf_g = {".claude/dev/a_test.py"}, "python .claude/dev/ci_dang_ky_test.py --chay"
        old = set(DA_NOI)
        try:
            DA_NOI.clear()
            _them("r18-git-bo-qua-khong-dem", not kiem(g, reg_g, wf_g)[0]
                  and ".codex/hooks/x_test.py" not in tim(g)[2])
            def _git_hong(*a, **k): return subprocess.CompletedProcess(a, 128, "", "fatal")
            def _git_vang(*a, **k): raise OSError("git vang")
            _them("r18-git-hong-van-thay", ".codex/hooks/x_test.py" in tim(g, _git_hong)[2]
                  and ".codex/hooks/x_test.py" in tim(g, _git_vang)[2])
            kg = base / "khong-git"
            (kg / ".codex/hooks").mkdir(parents=True); (kg / ".codex/hooks/x_test.py").touch()
            (kg / ".gitignore").write_text(".codex/\n", encoding="utf-8")
            _them("r18-khong-git-van-thay", ".codex/hooks/x_test.py" in tim(kg)[2])
            (g / "la").mkdir(); (g / "la/y_test.py").touch()
            _them("r18-khong-bo-qua-van-la", any("la/y_test.py" in x for x in kiem(g, reg_g, wf_g)[0]))
            (g / "la/y_test.py").unlink()
            _git("add", "-f", ".codex/hooks/x_test.py")
            _them("r18-tracked-trong-thu-muc-bo-qua-van-la",
                  any(".codex/hooks/x_test.py" in x for x in kiem(g, reg_g, wf_g)[0]))
        finally:
            DA_NOI.clear(); DA_NOI.update(old)
        # (a) Bản sao sổ cách ly mất slug phải đỏ.
        mutant_cu = {".claude/dev/a_test.py": {"slug": "", "ly_do": "đỏ trên CI"}}
        _them("a-cach-ly-thieu-slug", bool(kiem(r, reg, wf, mutant_cu)[0]))
        mutant = {".claude/dev/a_test.py": {"slug": "nợ", "ly_do": "đỏ trên CI",
                                                "log": "log-r3"}}
        _them("r4-thieu-moi-truong", bool(kiem(r, reg, wf, mutant)[0]))
        # r5: neo môi trường ngoài đúng nguồn giá trị phải đỏ ở tầng cấu trúc.
        mutant = {".claude/dev/a_test.py": {"slug": "nợ", "ly_do": "đỏ trên CI",
                    "moi_truong": "github-actions/lin-typo", "log": "log-r3"}}
        _them("r5-moi-truong-sai-tap", any("môi trường không hợp lệ" in x for x in kiem(r, reg, wf, mutant)[0]))
        # r5: xoá run thật, giữ nguyên lệnh trong YAML comment vẫn phải đỏ.
        yml = r / ".github/workflows/comment.yml"
        yml.write_text("jobs:\n  x:\n    steps:\n      # - run: python .claude/dev/a_test.py\n", encoding="utf-8")
        old = set(DA_NOI); DA_NOI.clear(); DA_NOI.add(".claude/dev/a_test.py")
        try: _them("r5-comment-gia-loi-goi", any("CI không gọi mục" in x for x in kiem(r, reg)[0]))
        finally: DA_NOI.clear(); DA_NOI.update(old)
        old = set(DA_NOI); DA_NOI.clear(); DA_NOI.add(".claude/dev/a_test.py")
        for level in ("step", "job", "expr", "normal"):
            yml.write_text("jobs:\n  x:\n" + ("    if: false\n" if level == "job" else "") + "    steps:\n      - " + (("if: ${{ false }}\n        " if level == "expr" else "if: false\n        ") if level in ("step", "expr") else "") + "run: python .claude/dev/a_test.py\n", encoding="utf-8")
            found = any("CI không gọi mục" in x for x in kiem(r, reg)[0])
            _them({"step": "r5-step-if-false", "job": "r5-job-if-false",
                   "expr": "r5-step-if-literal-expr", "normal": "r5-normal-step"}[level],
                  found if level != "normal" else not found)
        DA_NOI.clear(); DA_NOI.update(old)
        # (b) Bản sao chương trình cách ly chuyển xanh phải bị yêu cầu gỡ.
        green = base / "green_test.py"
        green.write_text("print('1/1')\n", encoding="utf-8")
        p = subprocess.run([sys.executable, green], text=True, stdout=subprocess.PIPE)
        xanh = p.returncode == 0 and bang_chung_xanh(p.stdout, r"^(\d+)/(\d+)$")
        _them("b-cach-ly-chuyen-xanh", not cach_ly_chap_nhan(xanh, "github-actions/linux", "github-actions/linux"))
        # r4: bỏ phép so làm bản xanh bắn ở môi trường khác; đúng ra phải là None.
        _them("r4-bo-so-moi-truong", (not xanh) is not cach_ly_chap_nhan(xanh, "github-actions/linux", None))
        # r4: đột biến đổi trạng thái thứ ba thành ĐẠT phải bị bắt.
        _them("r4-khong-do-duoc-thanh-dat", cach_ly_chap_nhan(xanh, "github-actions/linux", None) is None and True is not None)
    # Hai chiều bằng chứng: rc đỏ dù có dòng xanh; rc xanh nhưng thiếu dòng xanh.
    _them("rc-do-ban-in-xanh", not (1 == 0 and bang_chung_xanh("TỔNG: ĐẠT", r"TỔNG: ĐẠT")))
    _them("rc-xanh-thieu-ban-in", not (0 == 0 and bang_chung_xanh("", r"TỔNG: ĐẠT")))
    # r6 (#401): VỊ TỪ trung thực rồi mà NƠI TIÊU THỤ vẫn làm tròn lên được — đó là
    # khuyết tật đã sống sót qua r4 và r5. Nên canh cả hai tầng.
    _them("r6-vi-tu-none-trong-ci-la-do", dem_la_do(None, True) is True)
    _them("r6-vi-tu-none-ngoai-ci-khong-do", dem_la_do(None, False) is False)
    _them("r6-vi-tu-da-xanh-van-do", dem_la_do(False, False) is True)
    _them("r6-vi-tu-cach-ly-hop-le-khong-do", dem_la_do(True, True) is False)
    # r6: `trong_ci` phải ĐỘC LẬP với `moi_truong_hien_tai` — thiếu RUNNER_OS vẫn là CI,
    # còn không có GITHUB_ACTIONS thì dù có RUNNER_OS vẫn KHÔNG phải CI.
    _them("r6-trong-ci-khong-doi-runner-os", trong_ci({"GITHUB_ACTIONS": "true"}) is True)
    _them("r6-thieu-github-actions-khong-phai-ci", trong_ci({"RUNNER_OS": "Linux"}) is False)
    _them("r6-github-actions-false-khong-phai-ci", trong_ci({"GITHUB_ACTIONS": "false", "RUNNER_OS": "Linux"}) is False)
    _them("wp430-nhan-linux", moi_truong_hien_tai({"GITHUB_ACTIONS": "true", "RUNNER_OS": "Linux"}) == MOI_TRUONG_CI)
    _them("wp430-nhan-windows", moi_truong_hien_tai({"GITHUB_ACTIONS": "true", "RUNNER_OS": "Windows"}) == MOI_TRUONG_WINDOWS)
    _them("wp430-runner-la-fail-close", moi_truong_hien_tai({"GITHUB_ACTIONS": "true", "RUNNER_OS": "macOS"}) is None)
    _them("wp430-windows-xanh-that", cach_ly_chap_nhan(True, MOI_TRUONG_CI, MOI_TRUONG_WINDOWS) is True)
    _them("wp430-windows-do-that", cach_ly_chap_nhan(False, MOI_TRUONG_CI, MOI_TRUONG_WINDOWS) is False)
    # r6: TẦNG TIÊU THỤ — gọi chính `chay_moi` với bộ chạy giả. Gỡ phép cộng ở đó ra thì
    # ba ca này ĐỎ; đó là điều mà đột biến canh-vị-từ `r4-khong-do-duoc-thanh-dat` KHÔNG
    # bắt được, và là lý do nợ N6 lọt cổng trên windows-latest.
    gia_moi = {"gia_test.py": r"^(\d+)/(\d+)$"}
    gia_no = {"gia_test.py": {"slug": "gia", "ly_do": "gia",
                              "moi_truong": "github-actions/linux", "log": "gia"}}

    def _dem(o_trong_ci, nen, rc_ban_in, neo=MOI_TRUONG_CI):
        no = {"gia_test.py": {**gia_no["gia_test.py"], "moi_truong": neo}}
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            count = chay_moi(moi=gia_moi, cach_ly=no, chay_mot=lambda _p: rc_ban_in,
                             doc_moi_truong=lambda: nen, doc_trong_ci=lambda: o_trong_ci)
        return count, out.getvalue()

    # PHỦ TRỌN MIỀN ĐẾM, không vá lẻ từng ô. Hình dạng "tầng tiêu thụ hở một ô" đã
    # xuất hiện BA lần trong chính packet này: (1) khuyết tật gốc — trạng thái thứ ba
    # không được đếm; (2) finding P1 cross-review lượt 1 trên `dc72c16b` — nhánh
    # `chap_nhan is False` không ca nào đi qua `chay_moi`, đột biến `do += chap_nhan
    # is None and o_trong_ci` sống sót 27/27; (3) finding P1 lượt 2 trên `9ab5eb36` —
    # ô `(True, ngoài CI)` còn hở, đột biến sống sót 29/29. Cả ba đã tái lập được.
    # `PROTOCOL §12`: cùng hình dạng lần thứ BA thì phải xem lại CÁCH LÀM, không vá
    # lần thứ tư. Nên canh bằng BẢNG TRỌN MIỀN: 3 giá trị `chap_nhan` × 2 giá trị
    # `o_trong_ci` = 6 ô, mỗi ô một ca đi qua chính `chay_moi`. Thêm giá trị mới vào
    # miền mà quên ca thì bảng này hở lộ ra ngay, khác hẳn danh sách ca rời rạc.
    #
    # Cách dựng từng ô: `chap_nhan is None` cần nền KHÁC neo; `True` cần nền KHỚP neo
    # và bộ test ĐỎ (cách ly còn hiệu lực); `False` cần nền KHỚP neo và bộ test XANH
    # (đã hết nợ, phải đòi gỡ khỏi cách ly).
    MIEN_DEM = [(None, True, 1, "none-trong-ci"), (None, False, 0, "none-ngoai-ci"),
                (True, True, 0, "cach-ly-hop-le-trong-ci"), (True, False, 0, "cach-ly-hop-le-ngoai-ci"),
                (False, True, 1, "da-xanh-trong-ci"), (False, False, 1, "da-xanh-ngoai-ci")]
    for _cn, _ci, _mong, _o in MIEN_DEM:
        _nen = None if _cn is None else "github-actions/linux"
        _kq = (0, "1/1\n") if _cn is False else (1, "0/1\n")
        _them("r6-TIEU-THU-o-" + _o, _dem(_ci, _nen, _kq)[0] == _mong)
    known = _dem(True, MOI_TRUONG_WINDOWS, (1, "0/1\n"))
    unknown = _dem(True, "github-actions/macos", (1, "0/1\n"))
    windows = _dem(True, MOI_TRUONG_WINDOWS, (1, "0/1\n"), MOI_TRUONG_WINDOWS)
    _them("wp430-known-other-consumer", known[0] == 1 and "KHÔNG CÁCH LY" in known[1])
    _them("wp430-unknown-consumer", unknown[0] == 1 and "KHÔNG ĐO ĐƯỢC" in unknown[1])
    _them("wp430-windows-anchor-positive", windows[0] == 0 and "CÁCH LY" in windows[1])
    _them("wp430-unknown-predicate", cach_ly_chap_nhan(True, MOI_TRUONG_CI, "github-actions/macos") is None)
    # ── packet #456: SO DANG KY PHAN BIET DUOC NEN ────────────────────────────────────
    # Di qua chinh `chay_moi`, khong goi thang `mau_theo_nen`: khuyet tat "lam tron" nam o
    # NOI TIEU THU gia tri, va do la bai hoc r6/#401 da tra gia ba lan trong tep nay.
    # HAI CHIEU, khong phai mot: dong Windows tren Linux phai DO, VA dong Linux tren
    # Windows phai DAT (Windows do du bang tay thi khong duoc phat).
    _P456 = ".claude/hooks/pretooluse_guard_test.py"
    _WIN456 = ("TONG: CA 39/39 dat · DOT BIEN 34 muc KHONG DO TREN WINDOWS"
               " — do tren ubuntu-latest\nTONG: DAT\n")
    _LNX456 = "TONG: CA 39/39 dat · DOT BIEN 34/34 bi giet\nTONG: DAT\n"
    # `0/0 bi giet` = tap RONG thoa `not song` (#319). Tren WINDOWS phai DO — do la dot
    # bien bat buoc thu hai cua A2. Tren LINUX no VAN DUOC NHAN, y het base: lo #319 phia
    # Linux co san tu truoc, va bit no o day la doi hanh vi Linux — trai M4. Ca duoi khoa
    # ca hai chieu ay, ke ca chieu "van con lo", de khong ai vo tinh siet roi pha M4.
    _RONG456 = "TONG: CA 39/39 dat · DOT BIEN 0/0 bi giet\nTONG: DAT\n"
    # Mau Linux NGUYEN BAN cua base — neo cung, khong doc tu `MOI` (doc tu `MOI` thi
    # sua `MOI` se keo ca ca test di theo, va ca test thanh guong soi chinh no).
    _MAU_BASE456 = (r"(?s)TONG: CA (\d+)/(\d+) dat · DOT BIEN \d+/\d+ bi giet"
                    r".*TONG: DAT")

    def _dem_nen(ban_in, la_windows):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return chay_moi(moi={_P456: MOI[_P456]}, cach_ly={},
                            chay_mot=lambda _p: (0, ban_in),
                            doc_moi_truong=lambda: MOI_TRUONG_CI,
                            doc_trong_ci=lambda: True,
                            doc_nen_windows=lambda: la_windows)

    _them("p456-dong-windows-tren-linux-la-DO", _dem_nen(_WIN456, False) == 1)
    _them("p456-dong-windows-tren-windows-DAT", _dem_nen(_WIN456, True) == 0)
    _them("p456-dong-linux-tren-windows-DAT", _dem_nen(_LNX456, True) == 0)
    _them("p456-dong-linux-tren-linux-khong-doi", _dem_nen(_LNX456, False) == 0)
    _them("p456-dot-bien-0-tren-0-DO-tren-windows", _dem_nen(_RONG456, True) == 1)
    # M4 cua #456 giu o tang MAU (`MOI` y het base, hai ca duoi). Lo #319 phia Linux nay DONG o tang CHE DO:
    # #647 M2 bat che do du doi `MAU_DAY_DU` (x/x, x>0) — `0/0` KHONG con duoc nhan tren Linux.
    _them("p456-linux-0-tren-0-nay-DO-boi-647", _dem_nen(_RONG456, False) == 1)
    _them("p456-mau-linux-KHONG-DOI-so-voi-base", MOI[_P456] == _MAU_BASE456)
    _them("p456-linux-A-B-tung-dau-vao-khop-base",
          all(bang_chung_xanh(x, MOI[_P456]) is bang_chung_xanh(x, _MAU_BASE456)
              for x in (_LNX456, _RONG456, _WIN456)))
    try:
        launcher_source = LAUNCHER_WORKFLOW.read_text(encoding="utf-8")
        ci_source = CI_WORKFLOW.read_text(encoding="utf-8")
    except OSError:
        launcher_source = ci_source = ""        # doc khong duoc = DO, khong phai bo qua
    _them("windows_311_launcher_workflow",
          bool(launcher_source) and giet_windows_311_launcher_workflow(launcher_source))
    _them("launcher-semantic-spacing", bool(launcher_source) and not loi_launcher_windows(
          launcher_source.replace("fromJSON(", "fromJSON( ", 1))[0])
    # #878: hợp đồng runner_set của ci.yml — bản thật sạch; hai đột biến (đổi mặc định sang windows-only, bỏ option
    # windows-only) đều phải ĐỎ. Neo phải có đúng một lần, kẻo đột biến không đổi gì mà vẫn tính là "giết".
    _neo_md, _neo_op = "default: windows-and-ubuntu", "          - windows-only\n"
    _them("ci-dispatch-runner-set-that-sach", bool(ci_source) and not loi_ci_dispatch_windows(ci_source)[0])
    _them("ci-dispatch-runner-set-mac-dinh-windows-only-DO", ci_source.count(_neo_md) == 1 and bool(
          loi_ci_dispatch_windows(ci_source.replace(_neo_md, "default: windows-only", 1))[0]))
    _them("ci-dispatch-runner-set-bo-option-DO", ci_source.count(_neo_op) == 1 and bool(
          loi_ci_dispatch_windows(ci_source.replace(_neo_op, "", 1))[0]))
    # Doi DUNG LOAI thong diep, khong phai `bool(loi)`: bo ghim lam CA ghim LAN probe do, nen ca
    # cu van xanh khi da XOA HAN chot ghim — do duoc 102/102 (luot 8, P2 #2).
    _them("ruff-pin-required", bool(ci_source) and any("ghim Ruff" in m for m in
          loi_ruff_ci(ci_source.replace("ruff==0.17.8", "ruff", 1))[0]))
    _them("ruff-version-probe-required", bool(ci_source) and any("probe Ruff" in m for m in
          loi_ruff_ci(ci_source.replace("ruff --version", "ruff --help", 1))[0]))
    _ruff = {"name": "cài Ruff 0.17.8 và in probe dương",
             "run": "python -m pip install --quiet ruff==0.17.8\nruff --version\n"}
    _reg = {"name": "test registry", "run": "python .claude/dev/ci_dang_ky_test.py --chay"}
    _khac = {"name": "khác", "run": "python x.py"}
    def _p(lenh): return {"name": "cài Ruff (biến thể)", "run": lenh + "\nruff --version\n"}
    _probe_truoc = {"name": "cài Ruff (probe trước)",  # probe dat TRUOC lenh cai
                    "run": "ruff --version\npython -m pip install --quiet ruff==0.17.8\n"}
    def _wf(jobs, env=None, defaults=None):
        d = {"on": "push", "jobs": jobs}
        if env: d["env"] = env
        if defaults is not None: d["defaults"] = defaults
        return yaml.safe_dump(d, sort_keys=False)
    _FX = [
        ("chua-tach-tuong-thich-lui", {"gate": {"steps": [_ruff, _khac, _reg]}}, None, 0),
        ("da-tach-dung", {"gate": {"steps": [_ruff, _khac]}, "gate-registry": {"steps": [_ruff, _reg]}}, None, 0),
        ("da-tach-thieu-ruff", {"gate": {"steps": [_ruff, _khac]}, "gate-registry": {"steps": [_khac, _reg]}}, None, 1),
        ("da-tach-ruff-sau-registry", {"gate": {"steps": [_ruff, _khac]}, "gate-registry": {"steps": [_reg, _ruff]}}, None, 1),
        ("khong-job-nao-chay-registry", {"gate": {"steps": [_ruff, _khac]}}, None, 1),
        ("hai-job-chay-registry", {"gate": {"steps": [_ruff, _reg]}, "gate-registry": {"steps": [_ruff, _reg]}}, None, 1),
        ("probe-truoc-cai", {"gate": {"steps": [_ruff, _khac]},   # THU TU trong cung than `run`
                             "gate-registry": {"steps": [_probe_truoc, _reg]}}, None, 1),
    ]
    _g = {"steps": [_ruff, _khac]}
    _pm = dict(_ruff, run="python -m pip install --quiet ruff==0.17.8\npython -m ruff --version\n")
    _pc = dict(_ruff, run="python -m pip install --quiet ruff==0.17.8\nruff   --version\n")
    _toml = dict(_ruff, run='python -m pip install --quiet ruff==0.17.8\nprintf "%s\\n" "[lint]\n'
                            'select = [\\"E\\"]  # chu thich" > ruff.toml\nruff --version\n')
    _nhay = dict(_ruff, run='python -m pip install --quiet ruff==0.17.8\necho "a ; b && c | d"\n'
                            'ruff --version\n')
    _tab = dict(_reg, run="python .claude/dev/ci_dang_ky_test.py\t--chay")
    _pmm = dict(_ruff, run="python -m pip install --quiet ruff==0.17.8\npython -mruff --version\n")
    _FX += [
        ("probe-dang-module", {"gate": _g, "gate-registry": {"steps": [_pm, _reg]}}, None, 0),
        ("probe-thua-khoang-trang", {"gate": _g, "gate-registry": {"steps": [_pc, _reg]}}, None, 0),
        ("toml-nhieu-dong-va-thang", {"gate": _g, "gate-registry": {"steps": [_toml, _reg]}}, None, 0),
        ("toan-tu-trong-dau-nhay", {"gate": _g, "gate-registry": {"steps": [_nhay, _reg]}}, None, 0),
        ("registry-ngan-bang-tab", {"gate": _g, "gate-registry": {"steps": [_ruff, _tab]}}, None, 0),
        ("probe-mruff-lien", {"gate": _g, "gate-registry": {"steps": [_pmm, _reg]}}, None, 0),
    ]
    for _t, _b in [("buoc-if-false", {"if": "false"}), ("if-so-khong", {"if": "0"}),
                   ("if-bieu-thuc-false", {"if": "${{false}}"}),
                   ("if-chi-linux", {"if": "runner.os == 'Linux'"})]:
        _FX.append((_t, {"gate": {"steps": [_ruff]},
                         "gate-registry": {"steps": [dict(_ruff, **_b), _reg]}}, None, 1))
    _PIN = "python -m pip install ruff==0.17.8"
    _KPT = "KHONG_PHAN_TICH_DUOC"
    for _t, _run, _nhan in [
            ("ghim-chuan", _PIN, "GHIM"),
            ("tien-to-pip", "pip install ruff==0.17.8", "GHIM"),
            ("tien-to-pip3", "pip3 install ruff==0.17.8", "GHIM"),
            ("tien-to-uv-pip", "uv pip install ruff==0.17.8", "GHIM"),
            ("tien-to-python3", "python3 -m pip install ruff==0.17.8", "GHIM"),
            ("tuy-chon-quiet", "python -m pip install --quiet ruff==0.17.8", "GHIM"),
            ("tuy-chon-q", "python -m pip install -q ruff==0.17.8", "GHIM"),
            ("tuy-chon-no-cache-dir", "python -m pip install --no-cache-dir ruff==0.17.8", "GHIM"),
            ("tuy-chon-disable-pip-version-check",
             "python -m pip install --disable-pip-version-check ruff==0.17.8", "GHIM"),
            ("tuy-chon-no-input", "python -m pip install --no-input ruff==0.17.8", "GHIM"),
            ("ten-hoa-thuong", "python -m pip install Ruff==0.17.8", "GHIM"),
            ("extras", 'python -m pip install "ruff[all]==0.17.8"', "GHIM"),
            ("noi-dong", "python -m pip install \\\n  ruff==0.17.8", "GHIM"),
            ("chay-ruff-khong-phai-cai", "ruff check .", "KHONG"),
            ("chay-module", "python -m ruff --version", "KHONG"),
            ("chay-module-py3", "python3 -m ruff check .", "KHONG"),
            ("chay-uv-run", "uv run ruff --version", "KHONG"),
            ("chay-uvx", "uvx ruff check .", "KHONG"),
            ("chay-co-trinh-u", "python3 -u -m ruff --version", "KHONG"),
            ("chay-co-trinh-B", "python -B -m ruff check .", "KHONG"),
            ("chay-co-trinh-X", "python3 -X utf8 -m ruff --version", "KHONG"),
            ("chay-mruff-lien", "python3 -mruff --version", "KHONG"),
            ("ghep-toan-tu-va", _PIN + " && ruff --version", "GHIM"),
            ("ghep-toan-tu-cham-phay", _PIN + " ; ruff --version", "GHIM"),
            ("comment-khong-tinh", "# " + _PIN, "KHONG"),
            ("khong-ghim", "python -m pip install ruff", "KHONG_GHIM"),
            ("toan-tu-lon-hon", 'python -m pip install "ruff>=0.16"', "KHONG_GHIM"),
            ("toan-tu-la", 'python -m pip install "ruff<>0.16"', "KHONG_GHIM"),
            ("extras-khong-ghim", 'python -m pip install "ruff[all]"', "KHONG_GHIM"),
            ("co-gan-bang", "python -m pip install --target=tmp ruff==0.17.8", _KPT),
            ("co-ngan-lien", "python -m pip install -ttmp ruff==0.17.8", _KPT),
            ("co-chua-biet", "python -m pip install --no-such-flag ruff==0.17.8", _KPT),
            ("cai-them-goi-khac", _PIN + " requests", _KPT),
            ("hai-ban-ruff", _PIN + ' "ruff>=0.16"', _KPT),
            ("go-cai", _PIN + "\npip uninstall -y ruff", _KPT),
            ("trinh-ngoai-khuon", _PIN + "\npdm remove ruff", _KPT),
            ("upgrade-sau-ghim", _PIN + "\npython -m pip install --upgrade ruff", _KPT),
            ("tuy-chon-truoc-install", "python -m pip --quiet install ruff==0.17.8", _KPT)]:
        _them("nhan-" + _t, _phan_loai_cai_ruff(_run + "\nruff --version\n")[0] == _nhan)
    _them("tap-tien-to-khop-ky-vong", list(_TIEN_TO_CAI) == [
        ["pip"], ["pip3"], ["uv", "pip"], ["python", "-m", "pip"], ["python3", "-m", "pip"]])
    _them("tap-tuy-chon-khop-ky-vong", _TUY_CHON_AN_TOAN == {
        "--quiet", "-q", "--no-cache-dir", "--disable-pip-version-check", "--no-input"})
    # Miền M7 đã chốt ở Issue #463 comment 5651040630: lệnh trực tiếp; ngoài miền phải đỏ.
    for _t, _run, _want in [
        ("module-sai-hoa", _PIN + "\npython -m Ruff --version", 1),
        ("module-extras", _PIN + "\npython -m 'ruff[all]' --version", 1),
        ("probe-help-version", _PIN + "\nruff --help --version", 1),
        ("probe-subcommand-version", _PIN + "\nruff check --version", 1),
        ("extras-sai-ky-tu", "pip install 'ruff[!]==0.17.8'\nruff --version", 1),
        ("extras-dau-phay-treo", "pip install 'ruff[all,]==0.17.8'\nruff --version", 1),
        ("quote-chua-dong", _PIN + "\nruff --version\n'", 1),
        ("noi-giua-token", "pi\\\np install ruff==0.17.8\nruff --version", 0),
        ("ansi-c-ngoai-mien", "pip install $'ruff==0.17.8'\nruff --version", 1),
        ("probe-truoc-va-sau", "ruff --version\n" + _PIN + "\nruff --version", 0),
        ("or-ngoai-mien", _PIN + " || ruff --version", 1),
        ("pipe-ngoai-mien", _PIN + " | ruff --version", 1),
        ("background-ngoai-mien", _PIN + " & ruff --version", 1),
        ("requirement-dong", 'pip install "$PACKAGE"\nruff --version', 1),
        ("extras-glob-khong-quote", "pip install ruff[all]==0.17.8\nruff --version", 1),
    ]:
        _FX.append((_t, {"gate": {"steps": [{"run": _run}, _reg]}}, None, _want))
    for _t, _run in [("and-thieu-trai", "&& " + _PIN), ("and-thieu-phai", _PIN + " &&"),
                     ("than-ham", "f() {\n" + _PIN + "\n}"), ("nhom-lenh", "{\n" + _PIN + "\n}"),
                     ("ten-goi-dong", 'pip install "r${X}ff==0.17.8"'), ("dau-cham-phay-rong", "; " + _PIN)]:
        _FX.append((_t, {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, 1))
    _FX += [
        ("registry-module", {"gate": {"steps": [_ruff, {"run": "python -m ci_dang_ky_test --chay"}]}}, None, 0),
        ("registry-if", {"gate": {"steps": [_ruff, dict(_reg, **{"if": "false"})]}}, None, 1),
        ("toml-if-vo-can", {"gate": {"steps": [_ruff, {"if": "false", "run": "printf x > ruff.toml"}, _reg]}}, None, 0),
        ("heredoc-la-du-lieu", {"gate": {"steps": [_ruff, {"run": "cat <<'END'\npip install ruff==0.15.14\nEND\n"}, _reg]}}, None, 0),
    ]
    # Lớp nhận dạng: một job đúng KHÔNG được che installer ngoài miền ở job khác.
    for _t, _run in [
        ("pip-global-dong", 'pip --quiet install "$PACKAGE"'),
        ("module-global-dong", 'python -m pip --quiet install "$PACKAGE"'),
        ("python-flag-dong", 'python -u -m pip install "$PACKAGE"'),
        ("pip3-global-dong", 'pip3 -q install "$PACKAGE"'),
        ("uv-global-dong", 'uv --quiet pip install "$PACKAGE"'),
        ("uv-pip-global-dong", 'uv pip --quiet install "$PACKAGE"'),
        ("executable-path", '/usr/bin/pip install "$PACKAGE"'),
        ("executable-exe", 'pip.exe install "$PACKAGE"'),
        ("installer-la", 'poetry add "$PACKAGE"'),
        ("trinh-dong", '"$INSTALLER" install ruff'),
        ("requirement-file", "pip install -r requirements.txt"),
        ("dependency-file", "pip install ./wheel.whl"),
        ("prefix-env", 'env PACKAGE=ruff pip install "$PACKAGE"'),
        ("prefix-assignment", 'PACKAGE=ruff pip install "$PACKAGE"'),
        ("prefix-command", 'command pip install "$PACKAGE"'),
        ("prefix-sudo", 'sudo pip install "$PACKAGE"'),
        ("thay-lenh-assignment", 'X=$(pip install "$PACKAGE")'),
        ("thay-lenh-echo", 'echo "$(python -m pip install ruff)"'),
        ("thay-lenh-long", 'echo "$(echo "$(pip install ruff)")"'),
        ("backtick", 'echo `pip install ruff`'),
        ("heredoc-dong", 'cat <<END\n$(pip install ruff)\nEND\n'),
    ]:
        _FX.append((_t, {"gate": {"steps": [_ruff, _reg]},
                         "khac": {"steps": [{"run": _run}]}}, None, 1))
    # Đối chứng dương cho ranh giới script/dữ liệu; không đọc thân script hay env.
    for _t, _run in [
        ("script-opaque", "bash setup.sh"),
        ("python-c-opaque", "python -c 'print(\"pip install ruff\")'"),
        ("python-file-opaque", "python setup.py"),
        ("assignment-opaque", 'PACKAGE="ruff==0.15.14"'),
        ("du-lieu-thay-lenh", "echo '$(pip install ruff)'"),
        ("thay-lenh-opaque", 'ID="$(id -u)"'),
        ("thay-lenh-git", 'HEAD_SHA=$(git rev-parse HEAD)'),
        ("goi-khac-tinh", "pip install PyYAML==6.0.3 jsonschema==4.26.0"),
    ]:
        _FX.append((_t, {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, 0))
    for _t, _prefix in [("python-u", "python -u -m pip"), ("python-X", "python -X utf8 -m pip"),
                        ("python-B", "python3 -B -m pip"), ("python-minor", "python3.12 -m pip"),
                        ("mpip-lien", "python -mpip")]:
        _FX.append((_t, {"gate": {"steps": [_p(_prefix + " install ruff==0.17.8"), _reg]}}, None, 0))
    _install, _probe = {"run": _PIN}, {"run": "ruff --version"}
    for _t, _steps, _want in [
        ("probe-buoc-sau", [_install, _probe, _reg], 0),
        ("probe-hai-phia", [_probe, _install, _probe, _reg], 0),
        ("probe-chi-buoc-truoc", [_probe, _install, _reg], 1),
        ("probe-buoc-co-dieu-kien", [_install, dict(_probe, **{"if": "false"}), _reg], 1),
        ("registry-cung-buoc-ngoai-mien", [{"run": _PIN + "\nruff --version\n" + _reg["run"]}], 1),
        ("run-sai-kieu", [_ruff, {"run": ["pip", "install", "ruff"]}, _reg], 1),
        ("step-sai-kieu", [_ruff, "pip install ruff", _reg], 1),
    ]:
        _FX.append((_t, {"gate": {"steps": _steps}}, None, _want))
    _FX.append(("registry-job-co-dieu-kien", {"gate": {"if": "false", "steps": [_ruff, _reg]}}, None, 1))
    for _shell in ("python", "cmd", "bash {0}", "${{ matrix.shell }}"):
        _FX.append(("shell-ngoai-mien-" + _shell,
                    {"gate": {"steps": [dict(_ruff, shell=_shell), _reg]}}, None, 1))
    _FX.append(("shell-job-ngoai-mien", {"gate": {"defaults": {"run": {"shell": "python"}},
                                               "steps": [_ruff, _reg]}}, None, 1))
    _FX.append(("shell-step-uu-tien", {"gate": {"defaults": {"run": {"shell": "python"}},
                      "steps": [dict(_ruff, shell="bash"), dict(_reg, shell="bash")]}}, None, 0))
    # R12: vỏ ngôn ngữ không được miễn kiểm chỉ vì thân trông như dữ liệu/script.
    for _si, _shell in enumerate(("python", "cmd", "bash {0}", "${{ matrix.shell }}")):
        for _bi, _body in enumerate(("x=1", "echo hi", "python setup.py", "")):
            _FX.append((f"shell-vo-can-{_si}-{_bi}", {"gate": {"steps": [
                _ruff, {"shell": _shell, "run": _body}, _reg]}}, None, 1))
    # R16: assignment không thuộc miền argv ASCII của PowerShell; hai đối chứng POSIX giữ xanh.
    for _shell in ("bash", "sh", "pwsh", "powershell"):
        _ngoai = _shell not in ("bash", "sh")
        _FX.append(("shell-vo-can-" + ("ngoai-mien-" if _ngoai else "hop-le-") + _shell,
                    {"gate": {"steps": [_ruff, {"shell": _shell, "run": "x=1"}, _reg]}}, None, int(_ngoai)))
    for _shell in ("pwsh", "powershell"):
        for _i, (_body, _want) in enumerate((("if true; then echo hi; fi", 1), ("", 1), (_PIN, 0),
                                            ("pwsh -NoProfile -File scripts/don-nhanh_test.ps1", 0))):
            _FX.append((f"shell-carrier-{_shell}-{_i}", {"gate": {"steps": [
                _ruff, {"shell": _shell, "run": _body}, _reg]}}, None, _want))
        for _level in ("job", "workflow"):
            _defaults = {"run": {"shell": _shell}}
            _job = {"steps": [_ruff, {"run": "if true; then echo hi; fi"}, _reg],
                    **({"defaults": _defaults} if _level == "job" else {})}
            _errors = loi_ruff_ci(_wf({"gate": _job}, defaults=_defaults if _level == "workflow" else None))[0]
            _them(f"ruff-ci-shell-carrier-{_shell}-{_level}", bool(_errors))
        for _i, _body in enumerate(("return +", "exit -", "IF true", "echo 'text'", 'echo "$X"',
                                   "echo hi | wc", "echo hi\necho", "echo hi\n\n")):
            _FX.append((f"shell-carrier-boundary-{_shell}-{_i}", {"gate": {"steps": [
                _ruff, {"shell": _shell, "run": _body}, _reg]}}, None, int(_i != 6)))
    # R17: cô lập từng lớp ký tự; đối chứng dương và biên LF đi qua consumer thật.
    for _shell in ("pwsh", "powershell"):
        _am = ["echo $X", 'echo "ok"', "echo hi; wc", "echo {x}", "2fa.sh x", "echo a&echo b"]
        _am += ["echo a" + c + "b" for c in "!\"#$%&'()*,;<>?@[\\]^`{|}~\x7fé\u00a0"]
        _am += [c + "file.sh arg" for c in "0123456789./-"]
        _am += ["file" + c + ".sh arg" for c in ":=+"]
        _am += ["echo hi" + c + "echo ok" for c in "\v\f\x1c\x1d\x1e\r\x85\u2028\u2029"]
        _am += ["\necho hi", "echo hi\n\necho ok", "echo hi\n\n", "\n"]
        _duong = ["echo hi\n", "echo hi\necho ok\n", "echo\taA09_./:=+-", "_x.sh arg",
                  "X.sh arg", "a0_./-a.sh arg", " \techo hi \t"]
        for _want, _bodies in ((1, _am), (0, _duong)):
            for _i, _body in enumerate(_bodies):
                _FX.append((f"shell-carrier-alphabet-{_shell}-{_want}-{_i}", {"gate": {"steps": [
                    _ruff, {"shell": _shell, "run": _body}, _reg]}}, None, _want))
    # Cùng vị từ -1 phải được tiêu thụ cả khi job phụ không có một lệnh cài nào.
    for _i, _tail in enumerate(("", " --help", " --chay --mutant windows_311_launcher_workflow")):
        _FX.append((f"registry-ngoai-hop-dong-job-phu-{_i}", {
            "gate": {"steps": [_ruff, _reg]}, "phu": {"steps": [
                {"run": "python .claude/dev/ci_dang_ky_test.py" + _tail}]}}, None, 1))
    for _t, _jobs, _defaults, _want in [
        ("workflow-shell-ngoai-mien", {"gate": {"steps": [_ruff, _reg]}}, {"run": {"shell": "python"}}, 1),
        ("workflow-shell-hop-le", {"gate": {"steps": [_ruff, _reg]}}, {"run": {"shell": "bash"}}, 0),
        ("job-de-workflow", {"gate": {"defaults": {"run": {"shell": "bash"}}, "steps": [_ruff, _reg]}},
         {"run": {"shell": "python"}}, 0),
        ("step-de-hai-cap", {"gate": {"defaults": {"run": {"shell": "cmd"}},
         "steps": [dict(_ruff, shell="bash"), dict(_reg, shell="bash")]}}, {"run": {"shell": "python"}}, 0),
        ("workflow-shell-null", {"gate": {"steps": [_ruff, _reg]}}, {"run": {"shell": None}}, 1),
        ("job-shell-null", {"gate": {"defaults": {"run": {"shell": None}}, "steps": [_ruff, _reg]}}, None, 1),
        ("step-shell-null", {"gate": {"steps": [dict(_ruff, shell=None), _reg]}}, None, 1),
        ("workflow-run-sai-kieu", {"gate": {"steps": [_ruff, _reg]}}, {"run": []}, 1),
    ]:
        _errors = loi_ruff_ci(_wf(_jobs, defaults=_defaults))[0]
        _them("ruff-ci-" + _t, bool(_errors) == bool(_want))
    for _t, _step in [("lexer", {"run": "echo hi 2>&1"}), ("shell", {"shell": "python", "run": "x=1"})]:
        _errors = loi_ruff_ci(_wf({"gate": {"steps": [_ruff, _step, _reg]}}))[0]
        _them("ruff-ci-nguyen-nhan-" + _t,
              any("ngoài miền cú pháp" in m and "gate/bước 2" in m for m in _errors))
    # R13 lexical-boundary: consumer tự từ chối; không mượn lỗi runtime của shell.
    for _t, _run in [
        ("cr-installer", "pip\rinstall ruff==0.17.8\nruff --version"),
        ("cr-probe", _PIN + "\nruff\r--version"),
        ("cr-pin", _PIN + "\r\nruff --version"),
        ("cr-prefix", "python\r-m\rpip install ruff==0.17.8\nruff --version"),
    ]:
        _FX.append((_t, {"gate": {"steps": [{"run": _run}, _reg]}}, None, 1))
    for _t, _run, _want in [
        ("ngoac-sau-dollar-escape", r"echo \$(pip install ruff)", 1),
        ("comment-nuot-ngoac", "V=$(echo hi # )\nX=1", 1),
        ("comment-dong-sau", "V=$(echo hi # )\n)", 0),
        ("hash-trong-tu", "V=$(echo hi#)", 0),
        ("hash-sau-blank-escape", r"V=$(echo hi\ #)", 0),
        ("hash-sau-nhay", "V=$(echo ''#)", 0),
        ("hash-sau-escape-noi-dong", "V=$(echo hi\\\n#)", 0),
        ("hash-sau-blank-noi-dong", "V=$(echo hi \\\n# )", 1),
        ("ngoac-tran-opaque", "echo hi (there)", 1),
        ("ngoac-escape-opaque", r"echo hi \(there\)", 0),
        ("hash-sau-blank-escape-khong-che-cai", r"echo hi\ #; pip install ruff", 1),
    ]:
        _FX.append((_t, {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, _want))
    for _i, _c in enumerate(("\r", "\f", "\v", "\0") + tuple(chr(n) for n in range(32) if n not in (0, 9, 10, 11, 12, 13))):
        for _t, _run, _want in [("tran", "echo hi" + _c, 1), ("escape", "echo hi\\" + _c, 1),
                               ("nhay", "echo 'hi" + _c + "'", 0),
                               ("heredoc", "cat <<'END'\n" + _c + "\nEND\n", 0)]:
            _FX.append((f"c0-{_i}-{_t}", {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, _want))
    # R15: cú pháp ngoài miền không được KHONG hóa qua lệnh opaque.
    for _op in (";", "&", "&&", "|", "||", ";;", ";;;", "&&||", "|&", "|||"):
        for _pos, _run, _want in [("dau", _op + " echo hi", 1),
                                 ("giua", "echo hi " + _op + " echo ok", int(_op not in (";", "&", "&&", "|", "||"))),
                                 ("cuoi", "echo hi " + _op, int(_op not in (";", "&")))]:
            _FX.append((f"syntax-op-{_op}-{_pos}", {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, _want))
    for _t, _run, _want in [
        ("and-or", "echo hi && || echo hi", 1), ("pipe-comment", "echo hi | # x", 1),
        ("or-noi-dong", "echo hi ||\n# x\necho ok", 0), ("pipe-noi-dong", "echo hi |\nwc -l", 0),
        ("redirect-eof", "echo hi >", 1), ("redirect-comment", "echo hi > # x", 1),
        ("redirect-list", "echo hi > ; echo ok", 1), ("redirect-append-eof", "echo hi >>", 1),
        ("redirect-input-eof", "cat <", 1), ("redirect-input", "cat < file", 0),
        ("redirect-noi-dong-eof", "echo hi > \\\n", 1),
        ("redirect-noi-dong-comment", "echo hi > \\\n# x", 1),
        ("redirect-noi-dong-dich", "echo hi > \\\nfile", 0),
        ("heredoc-delimiter-ghep", "cat <<'END'foo\nx\nEND\n", 1),
        ("redirect-target", "echo hi > file", 0), ("redirect-append", "echo hi >> file", 0),
        ("redirect-fd", "echo hi 2>/dev/null", 0), ("redirect-quoted", "echo '>'", 0),
        ("redirect-unsupported", "echo hi <> file", 1),
        ("command-substitution-depth-limit", "X=" + "$(echo " * 17 + "hi" + ")" * 17, 1),
        ("escape-eof", "echo hi\\", 1),
        ("second-heredoc", "cat <<'A' <<'B'\nx\nB\n", 1),
        ("heredoc-dynamic-delimiter", "cat <<$X\nx\n$X\n", 1),
        ("heredoc-backtick", "cat <<END\n`pip install ruff`\nEND\n", 1),
        ("heredoc-continuation-substitution", "cat <<END\nx $\\\n(pip install ruff)\nEND\n", 1),
        ("heredoc-even-backslash-no-join", "cat <<END\nx $\\\\\n(echo data)\nEND\n", 0),
        ("heredoc-quoted-no-join", "cat <<'END'\nx $\\\n(pip install ruff)\nEND\n", 0),
        ("heredoc-continuation-hides-terminator", "cat <<END\nx\\\nEND\n", 1),
        ("heredoc-dash-tab-continuation-substitution", "cat <<-END\n\tx $\\\n\t(pip install ruff)\n\tEND\n", 1),
        ("heredoc-dash-space-no-strip", "cat <<-END\nx $\\\n (echo data)\n\tEND\n", 0),
        ("heredoc-pending-at-eof", "cat <<'END'", 1),
        ("heredoc-unclosed", "cat <<'E'\nx\n", 1),
        ("parameter-eof", "V=${x", 1), ("parameter-double", 'echo "${x"', 1),
        ("parameter-single", "echo '${x'", 0), ("parameter-ok", "V=${X}", 0),
        ("parameter-fallback", 'echo "${X:-KHONG CO}"', 0), ("parameter-unsupported", "echo ${X:?bad}", 1),
        ("if-eof", "if echo hi", 1), ("then-orphan", "then echo hi", 1),
        ("fi-orphan", "echo hi; fi", 1), ("if-body-eof", "if echo hi; then echo yes", 1),
        ("if-empty-cond", "if; then echo hi; fi", 1), ("if-empty-body", "if true; then; fi", 1),
        ("if-empty-cond-nl", "if\nthen echo hi; fi", 1), ("if-empty-body-nl", "if true; then\nfi", 1),
        ("if-wrong-phase", "if true; else echo hi; fi", 1),
        ("fi-tail", "if true; then echo hi; fi echo bad", 1),
        ("if-cond-compound", "if if true; then echo hi; fi; then echo bye; fi", 1),
        ("if-inline-header", "if true; then if false; then echo hi; fi; fi", 1),
        ("if-nested-body", "if true; then\nif false; then echo hi; fi\nfi", 0),
        ("if-empty-else", "if true; then echo hi; else; fi", 1),
        ("if-then-operand", "if true && then echo hi; fi", 1),
        ("if-ok", "if true; then echo hi; else echo bye; fi", 0),
        ("elif-ok", "if true; then echo a; elif false; then echo b; fi", 0),
        ("group-eof", "{ echo hi", 1), ("group-orphan", "echo hi; }", 1),
        ("group-empty", "{\n}", 1), ("group-ok", "echo hi || { cat file; exit 1; }", 0),
        ("group-pipe-incomplete", "{ echo hi |\n}", 1),
    ]:
        _FX.append(("syntax-" + _t, {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, _want))
    # R16: ca cô lập từng chốt; không để một lỗi khuôn khác che đột biến của chốt ấy.
    for _t, _run in [
        ("header-group-semicolon", "{ ; echo hi; }"), ("header-group-and", "{ && echo hi; }"),
        ("inline-header-isolated", "if true; then if false; fi"),
        ("condition-compound-isolated", "if true\nif false; then echo a; fi\nthen echo b; fi"),
    ]:
        _FX.append(("guard-" + _t, {"gate": {"steps": [_ruff, {"run": _run}, _reg]}}, None, 1))
    for _i, _key in enumerate(("for", "while", "until", "do", "done", "case", "esac", "function",
                               "select", "coproc", "time", "!", '"fi"', r"\f\i")):
        _FX.append((f"guard-unsupported-keyword-{_i}", {"gate": {"steps": [
            _ruff, {"run": _key + " echo hi"}, _reg]}}, None, 1))
    for _i, _target in enumerate(("\nwc", "; echo ok", "| wc", "& echo ok", "< file", "> file", "# comment")):
        _FX.append((f"guard-redirect-boundary-{_i}", {"gate": {"steps": [
            _ruff, {"run": "echo hi > " + _target}, _reg]}}, None, 1))
    for _i, _run in enumerate(("echo $[1+2", "X=$[", 'echo "$[1+2"', "echo $[1+2]",
                               "echo $'\\'", "echo $'ok'", 'echo $"ok"', "echo $((1+2))")):
        _FX.append((f"guard-expansion-outside-{_i}", {"gate": {"steps": [
            _ruff, {"run": _run}, _reg]}}, None, 1))
    for _i, _suffix in enumerate(("[1+2", "{X", "'\\'", '"ok"')):
        _FX.append((f"guard-expansion-continuation-{_i}", {"gate": {"steps": [
            _ruff, {"run": "echo $\\\n" + _suffix}, _reg]}}, None, 1))
    for _i, _run in enumerate(("echo '$[1+2'", r"echo \$[1+2", 'echo "$"', "echo $",
                               'echo "$\'ok\'"', "echo '$\"ok\"'", r"echo \$\'ok\'")):
        _FX.append((f"guard-expansion-data-{_i}", {"gate": {"steps": [
            _ruff, {"run": _run}, _reg]}}, None, 0))
    for _i, _parameter in enumerate(("$X", "$NAME_2", "$0", "$9", "$@", "$*", "$#", "$?", "$-", "$!", "$$")):
        for _j, _run in enumerate(("echo " + _parameter, 'echo "' + _parameter + '"', "V=" + _parameter)):
            _FX.append((f"parameter-bare-{_i}-{_j}", {"gate": {"steps": [
                _ruff, {"run": _run}, _reg]}}, None, 0))
    for _ten, _jobs, _env, _mong in _FX:
        _loi = len(loi_ruff_ci(_wf(_jobs, _env))[0])
        _them("ruff-ci-" + _ten, (_loi == 0) if _mong == 0 else (_loi >= 1))
    # ── #637: A1–A5, A7, A8 đi qua CHÍNH `chay_moi`/`_chay_co_lap`; đột biến mã đo ngoài cây (PR). ──
    for _t, _e, _n, _nen in (("rong", "", 1, "posix"), ("1", "1", 1, "posix"), ("4", "4", 4, "posix"),
                             ("8", "8", 8, "posix"), ("vang", None, 1, "posix"), ("windows-luon-1", "4", 1, "nt")):
        _them("p637-A4-N-" + _t, doc_so_worker({} if _e is None else {BIEN_WORKERS: _e}, _nen) == _n)
    for _v in ("0", "-1", "9", "abc", " 2", "2.0"):
        _n = 0
        with contextlib.suppress(ValueError):
            _n = doc_so_worker({BIEN_WORKERS: _v}, "posix"); _n = None
        _them(f"p637-A4-N-sai-{_v!r}", _n is not None)
    _M = {f"{c}_test.py": r"^(\d+)/(\d+)$" for c in "abcde"}
    _NO = {"e_test.py": {"slug": "gia", "ly_do": "gia", "moi_truong": MOI_TRUONG_CI, "log": "gia"}}

    def _gia(path):
        time.sleep({"a": .3, "b": .2, "c": .1}.get(path[0], 0))
        if path[0] == "d": raise RuntimeError("worker hỏng")
        return {"b": (1, "1/1\n"), "e": (-9, "treo\n", "hết giờ 1800 giây")}.get(path[0], (0, "1/1\n"))

    def _log(moi, chay_mot=_gia, **kw):
        out, bc = io.StringIO(), {}
        with contextlib.redirect_stdout(out):
            d = chay_moi(moi=moi, cach_ly=_NO, chay_mot=chay_mot, doc_moi_truong=lambda: MOI_TRUONG_CI,
                         doc_trong_ci=lambda: True, doc_nen_windows=lambda: False, bao_cao=bc, **kw)
        return d, out.getvalue(), bc
    _L3 = "1/1\nCI_DANG_KY a_test.py: ĐẠT rc=0\n1/1\nCI_DANG_KY b_test.py: ĐỎ rc=1\n1/1\nCI_DANG_KY c_test.py: ĐẠT rc=0\n"
    _L5 = _L3 + ("CI_DANG_KY d_test.py: ĐỎ — LỖI HẠ TẦNG: ngoại lệ worker RuntimeError: worker hỏng, rc=-1\n"
                 "treo\nCI_DANG_KY e_test.py: ĐỎ — LỖI HẠ TẦNG: hết giờ 1800 giây, rc=-9\n")
    _them("p637-A5-mac-dinh-giong-master", _log({k: _M[k] for k in "a_test.py b_test.py c_test.py".split()})[:2] == (1, _L3))
    _them("p637-A3-N1-thu-tu-MOI-va-ha-tang-khong-qua-cach-ly", _log(_M, so_worker=1)[:2] == (3, _L5))
    _them("p637-A3-N4-cung-log-cung-phan-quyet", _log(_M, so_worker=4)[:2] == (3, _L5))
    _t0, _nhip = datetime.datetime(2026, 9, 25, 8, tzinfo=datetime.timezone.utc), iter(range(99))
    _bc = _log(_M, dong_ho=lambda: _t0 + datetime.timedelta(seconds=1.5 * next(_nhip)))[2]
    _them("p637-A1-clock-gia-khop-chinh-xac", _bc["bo"][1] == {
        "duong_dan": "b_test.py", "rc": 1, "giay": 1.5,
        "bat_dau_utc": "2026-09-25T08:00:03.000Z", "ket_thuc_utc": "2026-09-25T08:00:04.500Z", "che_do": DAY_DU})
    _them("p637-A1-json-hop-le", not loi_json_thoi_gian(_bc, _M) and _bc["N"] == 1)
    for _t, _f in (("bo-mot-muc", lambda b: b.pop()), ("rc-sai-kieu", lambda b: b[0].update(rc="0")),
                   ("giay-am", lambda b: b[0].update(giay=-1)), ("moc-khong-utc", lambda b: b[0].update(
                       bat_dau_utc="2026-09-25T08:00:00")), ("moc-dao", lambda b: b[0].update(
                       bat_dau_utc=b[0]["ket_thuc_utc"], ket_thuc_utc=b[0]["bat_dau_utc"])),
                   ("moc-lich-khong-ton-tai", lambda b: b[0].update(bat_dau_utc="2026-99-99T99:99:99.000Z")),
                   ("giay-nan", lambda b: b[0].update(giay=float("nan"))), ("giay-inf", lambda b: b[0].update(
                       giay=float("inf"))), ("giay-am-inf", lambda b: b[0].update(giay=float("-inf")))):
        _j = json.loads(json.dumps(_bc)); _f(_j["bo"])
        _them("p637-A1-" + _t, bool(loi_json_thoi_gian(_j, _M)))
    _j["bo"] = [{**m, "bat_dau_utc": "2026-09-25T08:00:00Z", "ket_thuc_utc": "2026-09-25T08:00:00.100Z"} for m in _bc["bo"]]
    _them("p637-A1-do-chinh-xac-khac-van-dung", not loi_json_thoi_gian(_j, _M))
    _j["bo"] = [{**m, "giay": 2} for m in _bc["bo"]]          # WP748 r19: giay int huu han van DUNG
    _them("p637-A1-giay-int-van-dung", not loi_json_thoi_gian(_j, _M))
    _j["bo"] = [{**m, "giay": 10 ** 400} for m in _bc["bo"]]  # int json khong lo: DUNG, khong duoc nem OverflowError
    try:
        _kq = not loi_json_thoi_gian(_j, _M)
    except OverflowError:
        _kq = False
    _them("p637-A1-giay-int-khong-lo-khong-nem", _kq)
    _cv, _st = threading.Condition(), {"act": 0, "max": 0, "goi": []}
    def _tran(path):
        with _cv:
            _st["act"] += 1; _st["max"] = max(_st["max"], _st["act"]); _st["goi"].append(path)
            _cv.notify_all(); _cv.wait_for(lambda: _st["act"] >= 2, 2); _cv.wait_for(lambda: _st["act"] > 2, .3)
            _st["act"] -= 1
        return 0, "1/1\n"
    _M4 = {k: _M[k] for k in "a_test.py b_test.py c_test.py d_test.py".split()}
    _log(_M4, chay_mot=_tran, so_worker=2)
    _them("p637-A3b-tran-N-va-chong-lap", _st["max"] == 2 and sorted(_st["goi"]) == sorted(_M4))
    with tempfile.TemporaryDirectory() as _g, tempfile.TemporaryDirectory() as _hen:
        _env0, _SCR = dict(os.environ), (
            "import os,pathlib,sys,time,tempfile;t=pathlib.Path(tempfile.gettempdir());h=pathlib.Path(sys.argv[2]);(t/'x.txt')"
            ".write_text(sys.argv[1]);(h/sys.argv[1]).touch()\nwhile len(list(h.iterdir()))<2: time.sleep(.05)\n"
            "print(sys.argv[1],(t/'x.txt').read_text(),os.environ['TMPDIR'])")
        _o = _log({"A": "^A A ", "B": "^B B "}, so_worker=2, chay_mot=lambda p: _chay_co_lap(
            [sys.executable, "-c", _SCR, p, _hen], goc_tam=_g, gioi_han=60))[1]
        _td = re.findall(r"^[AB] [AB] (.+)$", _o, re.M)
        _them("p637-A2-khong-dung-nhau", "CI_DANG_KY A: ĐẠT" in _o and "CI_DANG_KY B: ĐẠT" in _o)
        _them("p637-A2-tmpdir-rieng", len(set(_td)) == 2 and all(pathlib.Path(x).parent == pathlib.Path(_g) for x in _td))
        _them("p637-A2-da-don", not any(pathlib.Path(_g).iterdir()))
        _them("p637-A2-environ-cha-khong-doi", dict(os.environ) == _env0)
    if os.name != "nt":  # A3c KHÔNG ĐO TRÊN WINDOWS (Q6): killpg//proc là đường POSIX
        _ngoai = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(60)"])
        with tempfile.TemporaryDirectory() as _g:
            _t = time.monotonic()
            _rc, _bi, _loi = _chay_co_lap([sys.executable, "-c", "import subprocess,sys,time;c=subprocess.Popen("
                                           "[sys.executable,'-c','import time;time.sleep(120)']);print(c.pid,flush=True);"
                                           "time.sleep(120)"], goc_tam=_g, gioi_han=2)
            _chau = int(_bi.split()[0]) if _bi.split() else -1
            _them("p637-A3c-het-gio-la-loi-ha-tang", _loi is not None and "hết giờ 2" in _loi)
            _them("p637-A3c-chau-da-chet", _chau > 0 and not _pid_song(_chau))
            _them("p637-A3c-dung-trong-han", time.monotonic() - _t < 2 + GIAY_CHO_CAY_DUNG + 3)
            _them("p637-A3c-da-don", not any(pathlib.Path(_g).iterdir()))
            _rc, _bi, _loi = _chay_co_lap([sys.executable, "-c", "import subprocess as s,sys;print(s.Popen([sys.executable,'-c','import time;"
                                           "time.sleep(60)'],stdout=s.DEVNULL,stderr=s.DEVNULL).pid)"], goc_tam=_g, gioi_han=30)
            _them("p637-A3c-con-chau-song-sau-khi-bo-thoat-la-do", "còn sống" in (_loi or "") and not _pid_song(int(_bi.split()[0])))
            _rc, _bi, _loi = _chay_co_lap([sys.executable, "-c", "import subprocess as s,sys;print(s.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=s.DEVNULL,stderr=s.DEVNULL).pid)"], goc_tam=_g, gioi_han=30)
            _them("p637-A3c-chau-setsid-thoat-nhom-van-bi-bat", "còn sống" in (_loi or "") and not _pid_song(int(_bi.split()[0])))
            _rc, _bi, _loi = _chay_co_lap([sys.executable, "-c", "import time;time.sleep(60)"], goc_tam=_g, gioi_han="x")
            _them("p637-A3c-loi-khac-het-gio-van-giet-va-cho", _rc == -signal.SIGKILL and "TypeError" in (_loi or "")
                  and not any(pathlib.Path(_g).iterdir()))
        _them("p637-A3c-ngoai-cay-khong-bi-dung", _ngoai.poll() is None)
        _ngoai.kill(); _ngoai.wait()
    _wf0 = yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8"))
    def _hong_wf(j, f):
        w = json.loads(json.dumps(_wf0)); b = w["jobs"][j]["steps"]
        f(b, next(i for i, x in enumerate(b) if G5_PROBE in str(x.get("run", ""))))
        return bool(loi_g5_workflow(w))
    _them("p637-A7-workflow-that-dat", not loi_g5_workflow(_wf0))
    _them("p637-A7-bo-probe", _hong_wf("gate-registry", lambda b, i: b.pop(i)))
    _them("p637-A7-probe-co-if", _hong_wf("gate-packet-loop-manh", lambda b, i: b[i].update({"if": "always()"})))
    _them("p637-A7-probe-sau-buoc-nang", _hong_wf("gate-registry", lambda b, i: b.append(b.pop(i))))
    _them("p637-A7-nhan-doi-selftest", _hong_wf("gate-packet-loop-manh", lambda b, i: b.insert(i, {"run": G5_SELFTEST})))
    _them("p637-A7-probe-bi-comment", _hong_wf("gate-registry", lambda b, i: b[i].update(run="# " + b[i]["run"])))
    _them("p637-A7-hai-selftest-mot-run", _hong_wf("gate", lambda b, i: b[i].update(run=b[i]["run"] + "\n" + G5_SELFTEST)))
    _them("p637-A7-nang-truoc-probe-cung-run", _hong_wf("gate-registry", lambda b, i: b[i].update(
        run="python .claude/dev/ci_dang_ky_test.py --chay\n" + b[i]["run"])))
    _them("p637-A7-comment-truoc-probe-khong-la-nang", not _hong_wf("gate-registry", lambda b, i: b[i].update(run="# x\n" + b[i]["run"])))
    for _i, _r in enumerate(("python -m ops.cong_cu_test", "python ops//cong_cu_test.py", "cd ops && python cong_cu_test.py")):
        _them(f"p637-A7-goi-tuong-duong-{_i}", _hong_wf("gate-registry", lambda b, i: b.insert(i + 1, {"run": _r})))
    _them("p637-A7-thieu-job", bool(loi_g5_workflow({"jobs": {k: v for k, v in _wf0["jobs"].items() if k != "gate-packet-loop-manh"}})))
    _them("p637-A7-selftest-trong-echo", _hong_wf("gate", lambda b, i: b[i].update(run=b[i]["run"].replace(G5_SELFTEST, f"echo '{G5_SELFTEST}'"))))
    _them("p637-A7-probe-trong-heredoc", _hong_wf("gate-registry", lambda b, i: b[i].update(run=f"cat <<'EOF'\n{G5_PROBE}\nEOF\n")))
    _them("p637-A7-nang-doi-ten-cai-truoc-probe", _hong_wf("gate-registry", lambda b, i: b.insert(i, {"name": "cài registry", "run": "python .claude/dev/ci_dang_ky_test.py --chay"})))
    _them("p637-A7-uses-truoc-probe", _hong_wf("gate-registry", lambda b, i: b.insert(i, {"uses": "docker://python:3.12", "with": {"args": "scripts/tl.py --selftest"}})))
    _them("p637-A7-probe-continue-on-error", _hong_wf("gate-registry", lambda b, i: b[i].update({"continue-on-error": True})))
    _them("p637-A7-job-continue-on-error", bool(loi_g5_workflow({"jobs": {**_wf0["jobs"], "gate": {**_wf0["jobs"]["gate"], "continue-on-error": True}}})))
    _them("p637-A7-nhan-doi-selftest-trong-gate", _hong_wf("gate", lambda b, i: b.insert(i + 1, {"run": G5_SELFTEST})))
    # ── #668 A6: job mảnh/gom — mỗi hình dạng lệch một ca, sửa trên BẢN SAO của ci.yml thật. ──
    def _hong_job(j, f):
        w = json.loads(json.dumps(_wf0)); v = w["jobs"][j]; b = v["steps"]
        f(v, b, next(i for i, x in enumerate(b) if re.search(r"(?<![A-Za-z0-9_])cong_cu", str(x.get("run", "")))))
        return bool(loi_g5_workflow(w))
    _M, _G = JOB_G5_MANH, JOB_G5_GOP
    def _moi_mau(i, b, **kv): b[i] = {**b[i], **kv}
    for _t, _j, _f in (
            ("gate-thieu-env-ban-kinh", "gate", lambda v, b, i: b[i].pop("env")),
            ("gate-env-ban-kinh-la", "gate", lambda v, b, i: _moi_mau(i, b, env={"CONG_CU_TEST_BAN_KINH": "du"})),
            ("gate-env-thua-bien", "gate", lambda v, b, i: b[i]["env"].update({"CONG_CU_TEST_MANH": "0/8"})),
            ("registry-co-env-ban-kinh", "gate-registry", lambda v, b, i: _moi_mau(i, b, env={"CONG_CU_TEST_BAN_KINH": "manh"})),
            ("manh-sai-n", _M, lambda v, b, i: b[i]["env"].update({"CONG_CU_TEST_MANH": "${{ matrix.manh }}/7"})),
            ("manh-thieu-ra", _M, lambda v, b, i: b[i]["env"].pop("CONG_CU_TEST_MANH_RA")),
            ("manh-thieu-selftest", _M, lambda v, b, i: _moi_mau(i, b, run=G5_PROBE)),
            ("manh-matrix-thieu", _M, lambda v, b, i: v["strategy"]["matrix"].update({"manh": list(range(SO_MANH_G5 - 1))})),
            ("manh-matrix-thua", _M, lambda v, b, i: v["strategy"]["matrix"].update({"manh": list(range(SO_MANH_G5 + 1))})),
            ("manh-matrix-khoa-la", _M, lambda v, b, i: v["strategy"]["matrix"].update({"include": [{"manh": 9}]})),
            ("manh-job-if", _M, lambda v, b, i: v.update({"if": "${{ !cancelled() }}"})),
            ("manh-buoc-continue", _M, lambda v, b, i: _moi_mau(i, b, **{"continue-on-error": True})),
            ("manh-bo-tai-len", _M, lambda v, b, i: b.pop(i + 1)),
            ("manh-tai-len-khong-loi", _M, lambda v, b, i: b[i + 1]["with"].update({"if-no-files-found": "warn"})),
            ("manh-them-buoc-sau", _M, lambda v, b, i: b.append({"run": "true"})),
            ("gop-khong-needs-manh", _G, lambda v, b, i: v.update({"needs": "chuan-bi"})),
            ("gop-khong-if", _G, lambda v, b, i: v.pop("if")),
            ("gop-if-always", _G, lambda v, b, i: v.update({"if": "${{ always() }}"})),
            ("gop-lenh-khac", _G, lambda v, b, i: _moi_mau(i, b, run="python ops/cong_cu_test.py --gop khac")),
            ("gop-co-env", _G, lambda v, b, i: _moi_mau(i, b, env={"CONG_CU_TEST_BAN_KINH": "manh"})),
            ("gop-bo-tai-ve", _G, lambda v, b, i: b.pop(next(k for k, x in enumerate(b) if "download" in str(x.get("uses"))))),
            ("gop-tai-ve-mau-khac", _G, lambda v, b, i: b[i - 1]["with"].update({"pattern": "gate-cong-cu-manh-*"})),
            ("gop-hai-tai-ve", _G, lambda v, b, i: b.insert(i, dict(b[i - 1]))),
            ("gop-buoc-sau-gom", _G, lambda v, b, i: b.append({"run": "true"})),
            ("gop-matrix-them-manh", _G, lambda v, b, i: v["strategy"]["matrix"].update({"manh": [0]})),
            # wp879 N4: Windows quay về 8 mảnh / chỉ loại một phần · Linux còn 1 mảnh · tải lên mất `if` · gom quay về os động
            # hoặc mất điều kiện ubuntu (lượt `windows-only` sẽ ĐỎ oan vì thiếu mảnh).
            ("wp879-windows-8-manh", _M, lambda v, b, i: v["strategy"]["matrix"].pop("exclude")),
            ("wp879-windows-loai-thieu", _M, lambda v, b, i: v["strategy"]["matrix"]["exclude"].pop()),
            ("wp879-linux-1-manh", _M, lambda v, b, i: v["strategy"]["matrix"]["exclude"].extend(
                {"os": "ubuntu-latest", "manh": k} for k in range(1, SO_MANH_G5))),
            ("wp879-tai-len-khong-if", _M, lambda v, b, i: b[i + 1].pop("if")),
            ("wp879-gop-khong-loai-windows", _G, lambda v, b, i: v["strategy"]["matrix"].pop("exclude")),
            ("wp879-gop-loai-ubuntu", _G, lambda v, b, i: v["strategy"]["matrix"].update({"exclude": [{"os": "ubuntu-latest"}]})),
            ("wp879-gop-if-cu", _G, lambda v, b, i: v.update({"if": "${{ !cancelled() }}"})),
            # wp892 N2: if mảnh bị bỏ / đảo sang `== 'day_du'` (che_do rỗng ⇒ bỏ mảnh) / so lỏng; env gom bị bỏ / lấy nguồn khác.
            ("wp892-manh-bo-if", _M, lambda v, b, i: v.pop("if")),
            ("wp892-manh-if-day-du", _M, lambda v, b, i: v.update({"if": "${{ needs.chuan-bi.outputs.che_do == 'day_du' }}"})),
            ("wp892-manh-if-contains", _M, lambda v, b, i: v.update({"if": "${{ !contains(needs.chuan-bi.outputs.che_do, 'duong') }}"})),
            ("wp892-gop-bo-env", _G, lambda v, b, i: b[i].pop("env")),
            ("wp892-gop-env-hang", _G, lambda v, b, i: b[i].update({"env": {"CONG_CU_TEST_GOP_CHE_DO": "duong_nhanh"}})),
            ("wp892-gop-env-ten-khac", _G, lambda v, b, i: b[i].update({"env": {"CONG_CU_TEST_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"}})),
            ("wp879-gop-if-windows", _G, lambda v, b, i: v.update(
                {"if": "${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'windows-latest') }}"})),
    ):
        _them(f"p668-A6-{_t}", _hong_job(_j, _f))
    for _j in (_M, _G):
        _them(f"p668-A6-thieu-job-{_j}", bool(loi_g5_workflow({"jobs": {k: v for k, v in _wf0["jobs"].items() if k != _j}})))
    # #668 F1: lệnh đúng mà KHÔNG chạy — shell/defaults/working-directory/env kế thừa/with. Mỗi lối một ca.
    _BN = "bash -n {0}"
    for _t, _j, _f in (
            ("gop-shell-chi-cu-phap", _G, lambda v, b, i: _moi_mau(i, b, shell=_BN)),
            ("manh-shell-chi-cu-phap", _M, lambda v, b, i: _moi_mau(i, b, shell=_BN)),
            ("gate-shell-chi-cu-phap", "gate", lambda v, b, i: _moi_mau(i, b, shell=_BN)),
            ("registry-shell-chi-cu-phap", "gate-registry", lambda v, b, i: _moi_mau(i, b, shell=_BN)),
            ("manh-shell-sh", _M, lambda v, b, i: _moi_mau(i, b, shell="sh")),
            ("gop-job-defaults-shell", _G, lambda v, b, i: v.update({"defaults": {"run": {"shell": _BN}}})),
            ("gate-job-defaults-shell", "gate", lambda v, b, i: v.update({"defaults": {"run": {"shell": _BN}}})),
            ("manh-working-directory", _M, lambda v, b, i: _moi_mau(i, b, **{"working-directory": "ops"})),
            ("manh-thiet-lap-working-directory", _M, lambda v, b, i: _moi_mau(0, b, **{"working-directory": "ops"})),
            ("manh-job-env-ban-kinh", _M, lambda v, b, i: v["env"].update({"CONG_CU_TEST_BAN_KINH": "manh"})),
            ("gate-job-env-thua", "gate", lambda v, b, i: v["env"].update({"BASH_ENV": "x"})),
            ("gop-runs-on-co-dinh", _G, lambda v, b, i: v.update({"runs-on": "ubuntu-latest"})),
            ("manh-matrix-os-co-dinh", _M, lambda v, b, i: v["strategy"]["matrix"].update({"os": ["ubuntu-latest"]})),
            ("manh-fail-fast", _M, lambda v, b, i: v["strategy"].update({"fail-fast": True})),
            ("gop-checkout-ref", _G, lambda v, b, i: b[1].update({"with": {"ref": "master"}})),
            ("manh-python-khac", _M, lambda v, b, i: b[2].update({"with": {"python-version": "3.11"}})),
            ("gate-thiet-lap-env-la", "gate", lambda v, b, i: b[i - 1].update({"env": {"BASH_ENV": "x"}})),
            ("manh-job-container", _M, lambda v, b, i: v.update({"container": "python:3.12"})),
    ):
        _them(f"p668-F1-{_t}", _hong_job(_j, _f))
    for _k, _v in (("defaults", {"run": {"shell": _BN}}), ("env", {"CONG_CU_TEST_BAN_KINH": "manh"})):
        _them(f"p668-F1-workflow-{_k}", bool(loi_g5_workflow({**_wf0, _k: _v})))
    # #668 F3: mọi ký tự `splitlines()` coi là xuống dòng mà Bash KHÔNG coi — giấu lệnh gom/lệnh mảnh trong một chú thích.
    for _ch in ("\x0b", "\x0c", "\r", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029"):
        for _j, _lenh in ((_G, G5_GOP), (_M, G5_PROBE + "\n" + G5_SELFTEST), ("gate", G5_PROBE + "\n" + G5_SELFTEST)):
            _them(f"p668-F3-{_j}-chu-thich-nuot-U{ord(_ch):04X}",
                  _hong_job(_j, lambda v, b, i, c=_ch, l=_lenh: _moi_mau(i, b, run="# x" + c + l.replace("\n", "\n# x" + c))))
    _them("p668-F3-nbsp-truoc-chu-thich-la-lenh-la", _hong_job(_G, lambda v, b, i: _moi_mau(i, b, run="\u00a0# x\n" + G5_GOP)))
    # #668 F10: biểu thức GitHub trong `run` (kể cả trong chú thích) — mô tả của Codex lượt 4, dựng thành ca ở đây.
    _BT = "# ${{ fromJSON('\"\\nexit 0\\n\"') }}\n"
    for _t, _j, _f in (
            ("gop-chu-thich-fromjson", _G, lambda v, b, i: _moi_mau(i, b, run=_BT + G5_GOP)),
            ("manh-chu-thich-fromjson", _M, lambda v, b, i: _moi_mau(i, b, run=_BT + b[i]["run"])),
            ("gate-chu-thich-fromjson", "gate", lambda v, b, i: _moi_mau(i, b, run=_BT + b[i]["run"])),
            ("registry-chu-thich-fromjson", "gate-registry", lambda v, b, i: _moi_mau(i, b, run=_BT + b[i]["run"])),
            ("gate-thiet-lap-chu-thich-fromjson", "gate", lambda v, b, i: _moi_mau(0, b, run=_BT + b[0]["run"])),
            ("gop-chu-thich-bien-matrix", _G, lambda v, b, i: _moi_mau(i, b, run="# ${{ matrix.os }}\n" + G5_GOP)),
            ("manh-tab-dau-lenh", _M, lambda v, b, i: _moi_mau(i, b, run="\t" + b[i]["run"])),
    ):
        _them(f"p668-F10-{_t}", _hong_job(_j, _f))
    # #668 F14: bước G5 bỏ `shell` ⇒ Windows chạy bằng pwsh ⇒ ĐỎ ở mọi job G5.
    for _j in JOB_G5:
        _them(f"p668-F14-{_j}-vang-shell", _hong_job(_j, lambda v, b, i: b[i].pop("shell")))
    _them("p637-A8-khong-ung-vien", chon_so_worker({1: 100, 2: 101, 4: 102}) is None)
    _them("p637-A8-dung-bien", chon_so_worker({1: 200, 2: 110, 4: 100}) == 2)
    _them("p637-A8-vuot-bien", chon_so_worker({1: 200, 2: 110.5, 4: 100}) == 4)
    _them("p637-A8-trung-vi-khong-phai-trung-binh", chon_so_worker({1: [300, 100, 200], 2: [90, 500, 80], 4: [95, 95, 1]}) == 2)
    # ── #643: A1–A4. doc_diff qua `chay` giả; env qua tiến trình con THẬT; bằng chứng qua CHÍNH `chay_moi`. ──
    class _R:
        def __init__(s, rc, out): s.returncode, s.stdout = rc, out
    _A, _B, _P, _K = "a" * 40, "b" * 40, "ops/nhanh_don_duoc_test.py", "NHANH_DON_DUOC_KHONG_DOT_BIEN"

    def _dd(e, rc=0, out=b"x\0y\0", ghi=None):
        return doc_diff({BIEN_SU_KIEN: "push", BIEN_GOC: _A, BIEN_DAU: _B, **e},
                        lambda argv, **kw: (ghi.append(argv) if ghi is not None else None) or _R(rc, out))
    _them("p643-A1-push-doc-duoc", _dd({}) == {"x", "y"})
    _them("p643-A1-pull-request-doc-duoc", _dd({BIEN_SU_KIEN: "pull_request"}) == {"x", "y"})
    _them("p643-A1-diff-rong-la-tap-rong", _dd({}, out=b"") == set())
    for _t, _e in (("schedule", {BIEN_SU_KIEN: "schedule"}), ("dispatch", {BIEN_SU_KIEN: "workflow_dispatch"}),
                   ("su-kien-vang", {BIEN_SU_KIEN: ""}), ("goc-toan-0", {BIEN_GOC: "0" * 40}), ("goc-vang", {BIEN_GOC: ""}),
                   ("dau-39", {BIEN_DAU: "b" * 39}), ("dau-hoa", {BIEN_DAU: "B" * 40}), ("goc-la-co", {BIEN_GOC: "--output=/x"})):
        _them("p643-A1-khong-do-duoc-" + _t, _dd(_e) is None)
    _them("p643-A1-git-rc-khac-0", _dd({BIEN_SU_KIEN: "pull_request"}, rc=128) is None)
    _them("p643-A1-push-khong-phai-to-tien", doc_diff({BIEN_SU_KIEN: "push", BIEN_GOC: _A, BIEN_DAU: _B},
                                                        lambda argv, **kw: _R(int("merge-base" in argv), b"x\0")) is None)
    _them("p643-A1-git-nem", doc_diff({BIEN_SU_KIEN: "push", BIEN_GOC: _A, BIEN_DAU: _B},
                                      lambda *a, **k: (_ for _ in ()).throw(OSError("không có git"))) is None)
    _g, _h = [], []
    _dd({}, ghi=_g)
    _dd({BIEN_SU_KIEN: "pull_request"}, ghi=_h)
    _dif = ["git", "diff", "--name-only", "--no-renames", "-z", f"{_A}...{_B}"]
    _them("p643-A1-argv-git-push", _g == [["git", "merge-base", "--is-ancestor", _A, _B], _dif])
    _them("p643-A1-argv-git-pr", _h == [_dif])
    with tempfile.TemporaryDirectory() as _k:  # git THẬT: tiến, lùi (force-push), phân kỳ
        # #923 r3: máy có `commit.gpgsign=true` mà không ký được (sandbox Codex) ⇒ `commit` thoát 128, ca đỏ vì môi trường.
        _gk = lambda *a: subprocess.run(["git", "-C", _k, "-c", "user.name=t", "-c", "user.email=t@t",
                                         "-c", "commit.gpgsign=false", *a],
                                        capture_output=True, text=True, check=True).stdout.strip()
        _gk("init", "-q"); _t = pathlib.Path(_k, "ops"); _t.mkdir()
        _c = []
        for _i, _f in enumerate(("ops/nhanh_don_duoc.py", "ops/nhanh_don_duoc.py", "docs.md")):
            if _i == 2: _gk("checkout", "-q", _c[0])
            pathlib.Path(_k, _f).write_text(str(_i)); _gk("add", "-A"); _gk("commit", "-qm", str(_i)); _c.append(_gk("rev-parse", "HEAD"))
        _dt = lambda g, d, sk="push": doc_diff({BIEN_SU_KIEN: sk, BIEN_GOC: g, BIEN_DAU: d}, kho=_k)
        _them("p643-A1-git-that-tien", _dt(_c[0], _c[1]) == {"ops/nhanh_don_duoc.py"})
        _them("p643-A1-git-that-force-push-lui", _dt(_c[1], _c[0]) is None)
        _them("p643-A1-git-that-force-push-phan-ky", _dt(_c[1], _c[2]) is None)
        _them("p643-A1-git-that-pr-ba-cham", _dt(_c[1], _c[2], "pull_request") == {"docs.md"})
    for _t, _doi, _cd in (("khong-do-duoc", None, DAY_DU), ("rong", set(), CHE_DO_NHE),
                          ("ngoai-vung", {"docs/x.md", _P + "c", "ops/nhanh_don_duoc.pyi"}, CHE_DO_NHE),
                          ("cham-bo", {_P}, DAY_DU), ("cham-dich", {"docs/x.md", "ops/nhanh_don_duoc.py"}, DAY_DU),
                          *((f"cham-chung-{_i}", {_v}, DAY_DU) for _i, _v in enumerate(VUNG_CHUNG)),
                          # #651 M2: workflow khác, `.github/checks/**`, bộ chọn, settings ⇒ NHẸ (bù bằng lượt đủ hằng tuần).
                          ("workflow-khac-nhe", {"docs/x.md", ".github/workflows/khac.yml"}, CHE_DO_NHE),
                          ("workflow-dot-bien-du-nhe", {".github/workflows/ci-dot-bien-du.yml"}, CHE_DO_NHE),
                          ("github-checks-nhe", {".github/checks/x.py"}, CHE_DO_NHE),
                          ("bo-chon-nhe", {".claude/dev/ci_dang_ky_test.py"}, CHE_DO_NHE),
                          ("settings-nhe", {".claude/settings.json"}, CHE_DO_NHE),
                          ("ci-yml-van-du", {".github/workflows/ci.yml"}, DAY_DU),
                          ("goc-pyproject", {"pyproject.toml"}, DAY_DU), ("goc-sitecustomize", {"sitecustomize.py"}, DAY_DU),
                          ("tai-lieu-va-ma-khac-van-nhe", {"docs/x.md", "ops/khac.py", "scripts/tl.py", "CLAUDE.md/x"}, CHE_DO_NHE),
                          ("tai-lieu-goc-van-nhe", {"README.md", "CLAUDE.md", "CHANGELOG.md"}, CHE_DO_NHE),
                          ("goc-md-la", {"POLICY.md"}, DAY_DU), ("goc-manifest", {"RELEASE_MANIFEST.json"}, DAY_DU),
                          *((f"thiet-lap-{_i}", {_v}, DAY_DU) for _i, _v in enumerate(
                              ("ops/cai_actionlint.sh", "ops/cai_cong_cu.sh", "ops/cong_cu.py", "ops/cong_cu.yaml")))):
        _them("p643-A1-ke-hoach-" + _t, ke_hoach(_doi)[_P][0] == _cd)
    _them("p643-A1-chi-bo-trong-NHE", set(ke_hoach(set())) == set(NHE) <= set(MOI) and set(MAU_DAY_DU) == set(NHE))
    _py, _cu = [sys.executable, "-c", f"import os; print(repr(os.environ.get({_K!r})))"], os.environ.get(_K)
    os.environ[_K] = "cha"
    try:
        _du, _nh = (_chay_co_lap(_py, env_doi=env_theo_che_do(_P, c))[1].strip() for c in (DAY_DU, CHE_DO_NHE))
    finally:
        os.environ.pop(_K) if _cu is None else os.environ.__setitem__(_K, _cu)
    _them("p643-A2-du-go-co-ro-tu-cha", _du == "None")
    _them("p643-A2-nhe-dat-co", _nh == "'1'")
    _them("p643-A2-bo-khong-trong-NHE-khong-doi-env", env_theo_che_do("a_test.py", CHE_DO_NHE) == {})
    _MUT = "MUTANT: giet = 10 · khong giet = 0 · khong do duoc = 0 / tong 10\n"

    def _kq(out, cd=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return chay_moi(moi={_P: MOI[_P]}, cach_ly={}, chay_mot=lambda p: (0, out), doc_moi_truong=lambda: MOI_TRUONG_CI,
                            doc_trong_ci=lambda: True, doc_nen_windows=lambda: False, kh=cd and {_P: (cd, "giả")})
    _them("p643-A3-du-chi-co-8-8-la-do", _kq("8/8\n", DAY_DU) == 1)
    _them("p643-A3-mac-dinh-la-du", _kq("8/8\n") == 1)
    _them("p643-A3-du-co-mutant-dat", _kq("8/8\n" + _MUT, DAY_DU) == 0)
    _them("p643-A3-nhe-8-8-dat", _kq("8/8\n", CHE_DO_NHE) == 0)
    _them("p651-A1-nhanh-don-duoc-nhe-dong-mutant-van-dat", _kq("8/8\n" + _MUT, CHE_DO_NHE) == 0)  # không trong MAU_NHE
    _them("p643-A3-du-mutant-song-la-do", _kq("8/8\n" + _MUT.replace("khong giet = 0", "khong giet = 1"), DAY_DU) == 1)
    _them("p643-A3-du-mutant-0-la-do", _kq("8/8\n" + _MUT.replace("10", "0"), DAY_DU) == 1)
    _them("p643-A3-du-mutant-lech-tong-la-do", _kq("8/8\n" + _MUT.replace("tong 10", "tong 11"), DAY_DU) == 1)
    # ── #647: A2 qua CHÍNH `chay_moi` (dòng in giống bộ thật), A3 qua `ke_hoach`, env qua `env_theo_che_do`. ──
    _NH = "TONG: CA 41/41 dat · DOT BIEN 34 muc CHE DO NHE — do khi diff cham vung\nTONG: DAT\n"
    _DU = "TONG: CA 41/41 dat · DOT BIEN 34/34 bi giet\nTONG: DAT\n"
    _WI = "TONG: CA 41/41 dat · DOT BIEN 34 muc KHONG DO TREN WINDOWS — do tren ubuntu-latest\nTONG: DAT\n"

    def _kp(out, cd=None, win=False, path=_PTG):
        with contextlib.redirect_stdout(io.StringIO()):
            return chay_moi(moi={path: MOI[path]}, cach_ly={}, chay_mot=lambda p: (0, out), doc_moi_truong=lambda: MOI_TRUONG_CI,
                            doc_trong_ci=lambda: True, doc_nen_windows=lambda: win, kh=cd and {path: (cd, "giả")})
    for _t, _kqp in (("nhe-dong-nhe-dat", _kp(_NH, CHE_DO_NHE) == 0), ("nhe-dong-du-do", _kp(_DU, CHE_DO_NHE) == 1),
                     ("du-chi-dong-nhe-do", _kp(_NH, DAY_DU) == 1), ("mac-dinh-dong-nhe-do", _kp(_NH) == 1),
                     ("du-dong-du-dat", _kp(_DU, DAY_DU) == 0), ("du-0-0-do", _kp(_DU.replace("34/34", "0/0"), DAY_DU) == 1),
                     ("du-song-do", _kp(_DU.replace("34/34", "33/34"), DAY_DU) == 1),
                     ("nhe-bang-rong-do", _kp(_NH.replace("34 muc", "0 muc"), CHE_DO_NHE) == 1),
                     ("nhe-thieu-ca-do", _kp(_NH.replace("41/41", "38/41"), CHE_DO_NHE) == 1),
                     ("nhe-dong-windows-tren-linux-do", _kp(_WI, CHE_DO_NHE) == 1),
                     ("windows-du-dong-windows-dat", _kp(_WI, DAY_DU, True) == 0),
                     ("windows-du-dong-du-dat", _kp(_DU, DAY_DU, True) == 0),
                     ("windows-du-dong-nhe-do", _kp(_NH, DAY_DU, True) == 1),  # miễn MAU_DAY_DU ⇒ chỉ MAU_NHE canh
                     ("mau-nhe-khong-rao-sang-bo-khac", _kp(_NH, CHE_DO_NHE, path=_P) == 1),
                     # #651 M1 (P2 #649): nhẹ + dòng đủ ⇒ ĐỎ ở mọi nền, bất kể số, kể cả khi dòng nhẹ cũng có mặt.
                     ("651-nhe-dong-du-mutant-song-do", _kp(_DU.replace("34/34", "33/34"), CHE_DO_NHE) == 1),
                     ("651-nhe-ca-hai-dong-do", _kp(_NH + _DU, CHE_DO_NHE) == 1),
                     ("651-windows-nhe-dong-du-do", _kp(_DU, CHE_DO_NHE, True) == 1),
                     ("651-windows-nhe-dong-windows-dat", _kp(_WI, CHE_DO_NHE, True) == 0),
                     ("651-windows-nhe-dong-nhe-dat", _kp(_NH, CHE_DO_NHE, True) == 0)):
        _them("p647-A2-" + _t, _kqp)
    # ── #651 M3: bộ thứ ba qua CHÍNH `chay_moi`/`ke_hoach`/`env_theo_che_do`. ──
    _NS, _DS = _NH.replace("41/41", "44/44").replace("34 muc", "25 muc"), _DU.replace("41/41", "44/44").replace("34/34", "25/25")
    for _t, _kqp in (("nhe-dong-nhe-dat", _kp(_NS, CHE_DO_NHE, path=_SGD) == 0),
                     ("nhe-dong-du-do", _kp(_DS, CHE_DO_NHE, path=_SGD) == 1),
                     ("du-dong-du-dat", _kp(_DS, DAY_DU, path=_SGD) == 0),
                     ("du-chi-dong-nhe-do", _kp(_NS, DAY_DU, path=_SGD) == 1),
                     ("du-0-0-do", _kp(_DS.replace("25/25", "0/0"), DAY_DU, path=_SGD) == 1),
                     ("windows-du-dong-du-dat", _kp(_DS, DAY_DU, True, path=_SGD) == 0),
                     ("windows-du-chi-dong-nhe-do", _kp(_NS, DAY_DU, True, path=_SGD) == 1),  # không miễn: không trong MOI_WINDOWS
                     ("nhe-bang-rong-do", _kp(_NS.replace("25 muc", "0 muc"), CHE_DO_NHE, path=_SGD) == 1)):
        _them("p651-M3-" + _t, _kqp)
    for _t, _doi, _cd in (("cham-hook", {".claude/hooks/subagent_ghi_detect.py"}, DAY_DU), ("cham-bo", {_SGD}, DAY_DU),
                          ("cham-settings", {".claude/settings.json"}, DAY_DU), ("cham-chung", {"requirements.txt"}, DAY_DU),
                          ("bo-chon-nhe", {".claude/dev/ci_dang_ky_test.py"}, CHE_DO_NHE),
                          ("hook-khac", {".claude/hooks/pretooluse_guard.py"}, CHE_DO_NHE), ("tai-lieu", {"docs/x.md"}, CHE_DO_NHE)):
        _them("p651-M3-ke-hoach-" + _t, ke_hoach(_doi).get(_SGD, ("vắng",))[0] == _cd)
    _them("p651-M3-settings-chi-vung-bo-subagent", ke_hoach({".claude/settings.json"}).get(_PTG, ("vắng",))[0] == CHE_DO_NHE)
    for _t, _doi, _cd in (("tl-py", {"scripts/tl.py"}, DAY_DU), ("registry", {"scripts/tl_core/command_registry.py"}, DAY_DU),
                          ("tl-gws", {"scripts/tl_gws.py"}, DAY_DU), ("tl-core-khac", {"scripts/tl_core/x/y.py"}, DAY_DU),
                          ("tien-to-gia-nhe", {"scripts_x/tl.py", "docs/scripts/tl.py"}, CHE_DO_NHE)):
        _them("p651-P2-ptg-kiem-bang-" + _t, ke_hoach(_doi).get(_PTG, ("vắng",))[0] == _cd)
    _them("p651-P2-tl-core-chi-vung-ptg", ke_hoach({"scripts/tl_core/command_registry.py"}).get(_SGD, ("vắng",))[0] == CHE_DO_NHE
          and ke_hoach({"scripts/tl.py"}).get(_P, ("vắng",))[0] == CHE_DO_NHE)
    _them("p651-M3-env", env_theo_che_do(_SGD, CHE_DO_NHE) == {"SUBAGENT_GHI_DETECT_KHONG_DOT_BIEN": "1"}
          and env_theo_che_do(_SGD, DAY_DU) == {"SUBAGENT_GHI_DETECT_KHONG_DOT_BIEN": None})
    _them("p651-M3-mau-nhe-va-day-du-cho-bo-subagent", _SGD in MAU_NHE and _SGD in MAU_DAY_DU and _SGD in MOI)
    # ── #651 M4: lượt đủ hằng tuần, trích từ CHÍNH hai tệp YAML. ──
    _wd0 = yaml.safe_load(WF_DOT_BIEN_DU.read_text(encoding="utf-8"))
    _them("p651-M4-workflow-that-dat", not loi_workflow_dot_bien_du(_wd0, _wf0))

    def _hong_du(f):
        w = json.loads(json.dumps(_wd0, default=str).replace('"true":', '"on":'))
        f(w, next(iter(w["jobs"].values())))
        return bool(loi_workflow_dot_bien_du(w, _wf0))
    _them("p651-M4-ban-json-van-dat", not _hong_du(lambda w, j: None))  # khoá `on` dạng chuỗi cũng nhận

    def _buoc_reg(j): return next(b for b in j["steps"] if "ci_dang_ky_test.py --chay" in str(b.get("run", "")))
    for _t, _f in (("them-push", lambda w, j: w["on"].update(push=None)), ("them-pull-request", lambda w, j: w["on"].update(pull_request=None)),
                   ("bo-schedule", lambda w, j: w["on"].pop("schedule")), ("schedule-rong", lambda w, j: w["on"].update(schedule=[])),
                   ("schedule-hang-nam", lambda w, j: w["on"].update(schedule=[{"cron": "17 19 1 1 *"}])),
                   ("schedule-them-cron", lambda w, j: w["on"]["schedule"].append({"cron": "0 0 1 1 *"})),
                   ("bo-dispatch", lambda w, j: w["on"].pop("workflow_dispatch")),
                   ("env-workflow-co-nhe", lambda w, j: w.update(env={"NHANH_DON_DUOC_KHONG_DOT_BIEN": "1"})),
                   ("defaults-workflow", lambda w, j: w.update(defaults={"run": {"shell": "bash"}})),
                   ("env-job-co-nhe", lambda w, j: j["env"].update(PRETOOLUSE_GUARD_KHONG_DOT_BIEN="1")),
                   ("env-reg-su-kien", lambda w, j: _buoc_reg(j)["env"].update({BIEN_SU_KIEN: "push"})),
                   ("env-reg-co-nhe", lambda w, j: _buoc_reg(j)["env"].update(SUBAGENT_GHI_DETECT_KHONG_DOT_BIEN="1")),
                   ("env-reg-N-1", lambda w, j: _buoc_reg(j)["env"].update({BIEN_WORKERS: "1"})),
                   ("troi-ghim-pip", lambda w, j: j["steps"][6].update(run=j["steps"][6]["run"].replace("6.0.5", "6.0.2"))),
                   ("them-buoc", lambda w, j: j["steps"].insert(0, {"run": "true"})),
                   ("buoc-continue-on-error", lambda w, j: _buoc_reg(j).update({"continue-on-error": True})),
                   ("job-if", lambda w, j: j.update({"if": "false"})), ("job-windows", lambda w, j: j.update({"runs-on": "windows-latest"})),
                   ("timeout-lech", lambda w, j: j.update({"timeout-minutes": 5})),
                   ("permissions-ghi", lambda w, j: w.update(permissions={"contents": "write"})), ("hai-job", lambda w, j: w["jobs"].update(khac=j)),
                   ("khoa-la", lambda w, j: w.update({"run-name": "x"})),
                   ("concurrency", lambda w, j: w.update(concurrency={"group": "${{ fromJSON(github.event_name) }}"})),
                   ("name-bieu-thuc", lambda w, j: w.update(name="${{ broken() }}")),
                   ("job-id-la", lambda w, j: w.update(jobs={"1invalid": w["jobs"].pop(JOB_DU)}))):
        _them("p651-M4-" + _t + "-do", _hong_du(_f))

    def _j(w, ten): return w["jobs"][ten]
    for _t, _f in (("thieu-gop", lambda w, j: w["jobs"].pop(JOB_GOP)), ("gop-khong-needs", lambda w, j: _j(w, JOB_GOP).pop("needs")),
                   ("matrix-3", lambda w, j: _j(w, JOB_MANH)["strategy"]["matrix"].update(manh=[0, 1, 2])),
                   ("manh-sai-N", lambda w, j: _j(w, JOB_MANH)["steps"][5]["env"].update(NHANH_DON_DUOC_DICH="${{ matrix.manh }}/3")),
                   ("manh-bo-co-du", lambda w, j: _j(w, JOB_MANH)["steps"][5]["env"].pop("NHANH_DON_DUOC_DICH_DU")),
                   ("gop-targeted", lambda w, j: _j(w, JOB_GOP)["steps"][-1].update(run="python ops/nhanh_don_duoc_test.py --gop-dich manh")),
                   ("manh-if", lambda w, j: _j(w, JOB_MANH).update({"if": "false"})),
                   ("manh-continue-on-error", lambda w, j: _j(w, JOB_MANH).update({"continue-on-error": True})),
                   ("gop-if", lambda w, j: _j(w, JOB_GOP).update({"if": "always()"})),
                   ("gop-lenh-khac", lambda w, j: _j(w, JOB_GOP)["steps"][-1].update(run="true")),
                   ("matrix-bool", lambda w, j: _j(w, JOB_MANH)["strategy"]["matrix"].update(manh=[False, True] + list(range(2, SO_MANH)))),
                   ("matrix-float", lambda w, j: _j(w, JOB_MANH)["strategy"]["matrix"].update(manh=[0.0] + list(range(1, SO_MANH)))),
                   ("manh-timeout-float", lambda w, j: _j(w, JOB_MANH).update({"timeout-minutes": 360.0})),
                   ("du-fetch-depth-false", lambda w, j: j["steps"][1]["with"].update({"fetch-depth": False})),
                   # #705 F4: SUY từ ci.yml — hằng tay trôi khỏi trần thật thì ca thắng nhờ GIÁ TRỊ, thôi đo KIỂU.
                   ("du-timeout-float", lambda w, j: j.update({"timeout-minutes": float(_wf0["jobs"]["gate-registry"]["timeout-minutes"])})),
                   ("env-reg-thieu-manh", lambda w, j: _buoc_reg(j)["env"].pop(BIEN_MANH)),
                   ("env-reg-thua", lambda w, j: _buoc_reg(j)["env"].update(X="1"))):
        _them("p661-M5-" + _t + "-do", _hong_du(_f))
    # ── wp1166 (PR0): SHA sự kiện ở mọi checkout + biên nhận; lượt audit không huỷ/thay nhau. Đọc CHÍNH tệp YAML. ──
    _them("wp1166-workflow-that-ghim-sha", not loi_ghim_sha_du(_wd0))

    def _hong_1166(f, dau):
        """ĐỎ ĐÚNG LÝ DO: chốt riêng `loi_ghim_sha_du` phải nêu `dau` (không tính lỗi của phép so hình)."""
        w = json.loads(json.dumps(_wd0, default=str).replace('"true":', '"on":'))
        try:
            f(w)
        except (KeyError, IndexError, TypeError, StopIteration):
            return False
        return any(dau in x for x in loi_ghim_sha_du(w)) and bool(loi_workflow_dot_bien_du(w, _wf0))

    def _co(w, ten): return next(b for b in w["jobs"][ten]["steps"] if _la_checkout(b))
    def _sau_co(w, ten): return w["jobs"][ten]["steps"][next(i for i, b in enumerate(w["jobs"][ten]["steps"]) if _la_checkout(b)) + 1]
    for _ten in KHOA_DAU:
        for _t, _ref in (("nhanh-master", "master"), ("refs-heads", "refs/heads/master"), ("github-ref", "${{ github.ref }}"),
                         ("github-ref-name", "${{ github.ref_name }}"), ("head-ref", "${{ github.head_ref }}"),
                         ("nhanh-mac-dinh", "${{ github.event.repository.default_branch }}"),
                         ("sha-hoac-ref", "${{ github.sha || github.ref }}"), ("sha-ghi-cung", "0" * 40)):
            _them(f"wp1166-ref-troi-{_ten}-{_t}-do", _hong_1166(lambda w, _n=_ten, _r=_ref: _co(w, _n)["with"].update(ref=_r), "ghim ref SHA"))
        _them(f"wp1166-ref-vang-{_ten}-do", _hong_1166(lambda w, _n=_ten: _co(w, _n)["with"].pop("ref"), "ghim ref SHA"))
        _them(f"wp1166-kho-khac-{_ten}-do", _hong_1166(lambda w, _n=_ten: _co(w, _n)["with"].update(repository="o/r"), "ghim ref SHA"))
        _them(f"wp1166-bo-buoc-do-head-{_ten}-do", _hong_1166(
            lambda w, _n=_ten: w["jobs"][_n]["steps"].remove(_sau_co(w, _n)), "ĐO HEAD"))
        _them(f"wp1166-buoc-do-head-rong-{_ten}-do", _hong_1166(lambda w, _n=_ten: _sau_co(w, _n).update(run="true"), "ĐO HEAD"))
        _them(f"wp1166-buoc-do-head-nuot-loi-{_ten}-do", _hong_1166(
            lambda w, _n=_ten: _sau_co(w, _n).update({"continue-on-error": True}), "ĐO HEAD"))
        _them(f"wp1166-doi-head-sau-checkout-{_ten}-do", _hong_1166(
            lambda w, _n=_ten: w["jobs"][_n]["steps"].append({"run": "git checkout origin/master"}), "dời HEAD"))
        _them(f"wp1166-hai-checkout-{_ten}-do", _hong_1166(
            lambda w, _n=_ten: w["jobs"][_n]["steps"].append({"uses": "actions/checkout@v4"}), "đúng một actions/checkout"))
    for _t, _f in (("vang", lambda w: w.pop("concurrency")), ("huy-luot-truoc", lambda w: w["concurrency"].update({"cancel-in-progress": True})),
                   ("huy-chuoi", lambda w: w["concurrency"].update({"cancel-in-progress": "false"})),
                   ("nhom-theo-workflow", lambda w: w["concurrency"].update(group="${{ github.workflow }}")),
                   ("nhom-theo-ref", lambda w: w["concurrency"].update(group="dot-bien-du-${{ github.ref }}")),
                   ("nhom-theo-sha", lambda w: w["concurrency"].update(group="dot-bien-du-${{ github.sha }}")),
                   ("nhom-co-dinh", lambda w: w["concurrency"].update(group="dot-bien-du")),
                   ("dang-chuoi", lambda w: w.update(concurrency="dot-bien-du-${{ github.run_id }}"))):
        _them(f"wp1166-concurrency-{_t}-do", _hong_1166(_f, "concurrency"))

    def _tl(w): return [b for b in w["jobs"][JOB_MANH]["steps"] if "upload-artifact" in str(b.get("uses", ""))][-1]["with"]
    def _tv(w): return next(b for b in w["jobs"][JOB_GOP]["steps"] if "download-artifact" in str(b.get("uses", "")))["with"]
    for _t, _f, _dau in (
            ("artifact-khong-run-id", lambda w: _tl(w).update(name="dot-bien-manh-${{ matrix.manh }}"), "artifact mảnh"),
            ("artifact-khong-attempt", lambda w: _tl(w).update(name="dot-bien-manh-${{ github.run_id }}-${{ matrix.manh }}"), "artifact mảnh"),
            ("artifact-overwrite", lambda w: _tl(w).update(overwrite=True), "artifact mảnh"),
            ("artifact-thieu-tep-khong-loi", lambda w: _tl(w).update({"if-no-files-found": "warn"}), "artifact mảnh"),
            ("tai-ve-moi-run", lambda w: _tv(w).update(pattern="dot-bien-manh-*"), "job gom phải tải"),
            ("tai-ve-run-khac", lambda w: _tv(w).update({"run-id": "1"}), "job gom phải tải"),
            # Lượt 2 (Codex P2): mẫu chỉ-attempt-hiện-tại làm chạy lại từng phần mất mảnh; merge-multiple ghi đè tệp trùng tên.
            ("tai-ve-chi-attempt-hien-tai", lambda w: _tv(w).update(pattern=TEN_ARTIFACT_DU + "*"), "job gom phải tải"),
            ("tai-ve-merge-multiple", lambda w: _tv(w).update({"merge-multiple": True}), "job gom phải tải"),
            ("tai-ve-thang-vao-manh", lambda w: _tv(w).update(path="manh"), "job gom phải tải"),
            ("bien-nhan-bo-run-id", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update(
                run=BUOC_BIEN_NHAN_DU["run"].replace(' --run-id "' + _RUN_DU + '"', "")), "bước biên nhận"),
            ("bien-nhan-run-id-la-attempt", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update(
                run=BUOC_BIEN_NHAN_DU["run"].replace(_RUN_DU, "${{ github.run_attempt }}")), "bước biên nhận"),
            ("bo-buoc-bien-nhan", lambda w: w["jobs"][JOB_GOP]["steps"].pop(-2), "bước biên nhận"),
            ("bien-nhan-sau-gom", lambda w: w["jobs"][JOB_GOP]["steps"].append(w["jobs"][JOB_GOP]["steps"].pop(-2)), "bước biên nhận"),
            ("bien-nhan-sha-la-nhanh", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update(
                run=BUOC_BIEN_NHAN_DU["run"].replace(REF_SU_KIEN, "${{ github.ref_name }}")), "bước biên nhận"),
            ("bien-nhan-ket-qua-ghi-cung", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update(
                run=BUOC_BIEN_NHAN_DU["run"].replace(KQ_MANH_DU, "success")), "bước biên nhận"),
            ("bien-nhan-nuot-loi", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update({"continue-on-error": True}), "bước biên nhận"),
            ("bien-nhan-if", lambda w: w["jobs"][JOB_GOP]["steps"][-2].update({"if": "false"}), "bước biên nhận")):
        _them(f"wp1166-{_t}-do", _hong_1166(_f, _dau))
    _them("wp1166-gom-chay-khi-manh-bi-huy-do", _hong_du(lambda w, j: _j(w, JOB_GOP).update({"if": "${{ !cancelled() }}"})))
    _them("wp1166-gom-needs-rong-do", _hong_du(lambda w, j: _j(w, JOB_GOP).update(needs=[])))
    _them("wp1166-yaml-that-ba-checkout-ghim", [(_co(_wd0, _n).get("with") or {}).get("ref") for _n in KHOA_DAU]
          == [REF_SU_KIEN] * 4 and WF_DOT_BIEN_DU.read_text(encoding="utf-8").count("ref: " + REF_SU_KIEN) == 4)
    # ── wp1460 (B1a): ca mục 6 + lệnh thu + hợp đồng (`ca_wp1460`), rồi đột biến riêng từng chốt, phân hạng bằng lớp tín hiệu của ca đích. ──
    tong_hop_wp1460(_them)
    def _nem(e): raise e
    _them("wp1460-dot-bien-tu-kiem-bo-phan-hang", [phan_hang_dot_bien(_f, "ca", TinHieuChotCa).split(" ")[0] for _f in (
        lambda c: _nem(TinHieuChotCa(c)), lambda c: None, lambda c: _nem(TinHieuChotCa("ca-khac")), lambda c: _nem(AssertionError(f"{c}: AttributeError")),
        lambda c: _nem(type("Con", (TinHieuChotCa,), {})(c)), lambda c: _nem(AttributeError(c)), lambda c: _nem(KeyError(c)))] == ["GIET", "SONG"] + ["TIN_DUNG_GIA"] * 5)
    # Hành vi của bước ĐO HEAD, thân lấy TỪ CHÍNH tệp YAML (không chép): HEAD đúng ⇒ 0 + dòng dương; HEAD lệch ⇒ khác 0.
    # Windows: KHÔNG thêm ca (không đếm một ca không đo là đạt). Ngoài Windows: `bash` lấy qua `ops/bash_nen.py::tim_bash()`
    # (g5: gate cấm lời gọi tên trần); bộ giải trả None / thiếu git ⇒ các ca này được THÊM và ĐỎ, không bỏ qua.
    def _dat_dung(r, b): return bool(r) and r.returncode == 0 and f"CHECKOUT_SHA={b} EVENT_SHA={b} RUN=7/1" in r.stdout
    def _dat_lech(r): return bool(r) and r.returncode != 0
    _them("wp1166-bash-khong-do-duoc-thi-ca-do-head-do", all(
        tim_bash_nen(_f) is None for _f in (lambda: (None, ["không ứng viên nào đạt"]), lambda: ("", []), lambda: (b"/bin/bash", []),
                                            lambda: None, lambda: (_ for _ in ()).throw(RuntimeError("x")))
    ) and tim_bash_nen(lambda: ("/x/bash", [])) == "/x/bash" and chay_than_buoc(None, "true", None) is None
        and chay_than_buoc(sys.executable, "${{ github.sha }}", None) is None
        and not _dat_dung(chay_than_buoc(tim_bash_nen(lambda: (None, [])), "true", None), "a") and not _dat_lech(chay_than_buoc(None, "false", None)))
    if not nen_la_windows():
        _vo = tim_bash_nen()
        with tempfile.TemporaryDirectory(prefix="wp1166-head-") as _d:
            def _git(*a): return subprocess.run(["git", "-C", _d, *a], capture_output=True, text=True, timeout=60,
                                                env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull))
            _dn = ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false")
            _git("init", "-q"); _git(*_dn, "commit", "-q", "--allow-empty", "-m", "a"); _a = _git("rev-parse", "HEAD").stdout.strip()
            _git(*_dn, "commit", "-q", "--allow-empty", "-m", "b"); _b = _git("rev-parse", "HEAD").stdout.strip()
            _hex = bool(re.fullmatch(r"[0-9a-f]{40}", _a) and re.fullmatch(r"[0-9a-f]{40}", _b) and _a != _b)
            for _ten in KHOA_DAU:
                def _chay(sha, _n=_ten):
                    than = _sau_co(_wd0, _n)["run"].replace(REF_SU_KIEN, sha).replace("${{ github.run_id }}", "7").replace(
                        "${{ github.run_attempt }}", "1")
                    return chay_than_buoc(_vo, than, _d)
                _them(f"wp1166-do-head-{_ten}-dung-sha-dat", _hex and _dat_dung(_chay(_b), _b))
                _them(f"wp1166-do-head-{_ten}-lech-sha-do", _hex and _dat_lech(_chay(_a)))
    # Biên nhận mảnh: fixture hợp lệ ĐẠT; thiếu mảnh / sai SHA / bị huỷ / dở ⇒ ĐỎ đúng dòng.
    _sha, _sha2 = "a" * 40, "b" * 40

    def _bn(i, **doi):
        return dict({"phien_ban": 1, "che_do": CHE_DO_AUDIT_DU, "manh": i, "so_manh": SO_MANH, "head": _sha, "rc": 0,
                     "bat_dau": "2026-11-19T00:00:00Z", "ket_thuc": "2026-11-19T02:00:00Z", "ket_qua": {f"tk:{i}": "passed"}}, **doi)

    def _loi_bn(sua=None, sha=_sha, kq="success", ghi=None):
        with tempfile.TemporaryDirectory(prefix="wp1166-bn-") as t:
            bn = {i: _bn(i) for i in range(SO_MANH)}
            if sua: sua(bn)
            for i, x in bn.items():
                pathlib.Path(t, f"manh-{i}.json").write_text(json.dumps(x), encoding="utf-8")
            if ghi: ghi(pathlib.Path(t))
            return loi_bien_nhan_du(t, sha, kq)
    _them("wp1166-bien-nhan-hop-le-dat", _loi_bn() == [])
    for _t, _k, _dau in (
            ("thieu-mot-manh", {"sua": lambda bn: bn.pop(3)}, "thiếu ['manh-3.json']"),
            ("thieu-manh-cuoi", {"sua": lambda bn: bn.pop(SO_MANH - 1)}, f"thiếu ['manh-{SO_MANH - 1}.json']"),
            ("khong-manh-nao", {"sua": lambda bn: bn.clear()}, f"cần đúng {SO_MANH} biên nhận"),
            ("thua-manh", {"sua": lambda bn: bn.update({SO_MANH: _bn(SO_MANH)})}, f"thừa ['manh-{SO_MANH}.json']"),
            ("tep-la", {"ghi": lambda t: (t / "khac.json").write_text("{}", encoding="utf-8")}, "thừa ['khac.json']"),
            ("mot-manh-sai-sha", {"sua": lambda bn: bn[5].update(head=_sha2)}, "manh-5.json: head"),
            ("moi-manh-sha-khac-su-kien", {"sha": _sha2}, "manh-0.json: head"),
            ("head-vang", {"sua": lambda bn: bn[0].pop("head")}, "manh-0.json: head None"),
            ("head-null", {"sua": lambda bn: bn[1].update(head=None)}, "manh-1.json: head None"),
            ("head-la-ten-nhanh", {"sua": lambda bn: bn[2].update(head="master")}, "manh-2.json: head 'master'"),
            ("head-sha-ngan", {"sua": lambda bn: bn[2].update(head=_sha[:7])}, "manh-2.json: head"),
            ("rc-khac-0", {"sua": lambda bn: bn[4].update(rc=1)}, "manh-4.json: kết quả dở"),
            ("rc-bool", {"sua": lambda bn: bn[4].update(rc=False)}, "manh-4.json: kết quả dở"),
            ("muc-chua-passed", {"sua": lambda bn: bn[6]["ket_qua"].update(x="failed")}, "manh-6.json: kết quả dở"),
            ("ket-qua-rong", {"sua": lambda bn: bn[6].update(ket_qua={})}, "manh-6.json: kết quả dở"),
            ("chua-ket-thuc", {"sua": lambda bn: bn[7].pop("ket_thuc")}, "manh-7.json: kết quả dở"),
            ("che-do-targeted", {"sua": lambda bn: bn[0].update(che_do="targeted_mutant_gate")}, "manh-0.json: che_do"),
            ("manh-doi-cho", {"sua": lambda bn: bn[0].update(manh=1)}, "manh-0.json: che_do"),
            ("so-manh-lech", {"sua": lambda bn: bn[0].update(so_manh=2)}, "manh-0.json: che_do"),
            ("tep-cut", {"ghi": lambda t: (t / "manh-2.json").write_text('{"head": "' + _sha, encoding="utf-8")}, "manh-2.json: không đọc được"),
            ("tep-khong-phai-object", {"ghi": lambda t: (t / "manh-2.json").write_text("[]", encoding="utf-8")}, "manh-2.json: không phải object"),
            ("job-manh-cancelled", {"kq": "cancelled"}, "job mảnh chưa success"),
            ("job-manh-failure", {"kq": "failure"}, "job mảnh chưa success"),
            ("job-manh-skipped", {"kq": "skipped"}, "job mảnh chưa success"),
            ("job-manh-rong", {"kq": ""}, "job mảnh chưa success"),
            ("job-manh-None", {"kq": None}, "job mảnh chưa success"),
            ("sha-su-kien-la-nhanh", {"sha": "master"}, "SHA sự kiện phải là 40 hex"),
            ("sha-su-kien-rong", {"sha": ""}, "SHA sự kiện phải là 40 hex"),
            ("sha-su-kien-hoa", {"sha": "A" * 40}, "SHA sự kiện phải là 40 hex")):
        _l = _loi_bn(**_k)
        _them(f"wp1166-bien-nhan-{_t}-do", any(_dau in x for x in _l))
    _them("wp1166-bien-nhan-thu-muc-vang-do", any("không đọc được thư mục" in x for x in loi_bien_nhan_du(
        pathlib.Path(tempfile.gettempdir(), "wp1166-khong-ton-tai-" + _sha), _sha, "success")))
    # ── Lượt 2 (Codex P2 partial-rerun-loses-shard-artifacts): chọn bên sản xuất qua MỌI attempt của cùng run. Kho artifact giả
    # dựng bằng TÊN upload và MẪU download đọc từ CHÍNH tệp YAML (thay biểu thức bằng giá trị), tải về = `fnmatch` như Actions. ──
    import fnmatch
    _ten_tl, _mau_tv, _RUN, _RUN_KHAC = _tl(_wd0)["name"], _tv(_wd0)["pattern"], "4242", "4243"

    def _ten_art(att, k, run=_RUN):
        return _ten_tl.replace("${{ github.run_id }}", run).replace("${{ github.run_attempt }}", str(att)).replace("${{ matrix.manh }}", str(k))

    def _tai_ve(kho, t, att_gom):
        """`kho`: {tên artifact: {tên tệp: bytes}}; chép vào `t` các artifact khớp MẪU thật của job gom đang ở attempt `att_gom`."""
        mau = _mau_tv.replace("${{ github.run_id }}", _RUN).replace("${{ github.run_attempt }}", str(att_gom))
        if "${{" in mau or "${{" in "".join(kho) or _tv(_wd0).get("merge-multiple"):
            raise ValueError("mẫu/tên còn biểu thức hoặc merge-multiple")
        for ten, tep in kho.items():
            if fnmatch.fnmatchcase(ten, mau):
                (t / ten).mkdir()
                for f, nd in tep.items():
                    (t / ten / f).write_bytes(nd)

    def _art(att, k, run=_RUN, **doi):
        return {_ten_art(att, k, run): {f"manh-{k}.json": json.dumps(_bn(k, **dict({"ket_qua": {f"tk:{k}": "passed", "att": "passed"},
                                                                                   "bat_dau": f"attempt-{att}"}, **doi))).encode()}}

    def _kho(*phan):
        kho = {}
        for x in phan: kho.update(x)
        return kho

    def _chon(kho, att_gom, sha=_sha, run=_RUN):
        with tempfile.TemporaryDirectory(prefix="wp1166-tho-") as t:
            try:
                _tai_ve(kho, pathlib.Path(t), att_gom)
            except (OSError, ValueError) as e:
                return [f"FIXTURE HỎNG: {e}"], {}
            loi, chon = chon_bien_nhan_du(t, run, sha)
            def _dau(nd):  # bộ chọn hỏng (đột biến) trả bytes rác/None ⇒ ca ĐỎ bằng phép so, không ném
                try:
                    return json.loads(nd)["bat_dau"]
                except (TypeError, ValueError, KeyError):
                    return None
            return loi, {k: (a, _dau(nd)) for k, (a, _n, nd) in chon.items()}
    _du1 = _kho(*[_art(1, k) for k in range(SO_MANH)])
    _c = _chon(_du1, 1)
    _them("wp1166-chon-luot-dau-8-tu-attempt-1-dat", _c == ([], {k: (1, "attempt-1") for k in range(SO_MANH)}))
    _c = _chon(_du1, 2)  # chỉ job gom chạy lại ở attempt 2: mảnh vẫn mang tên attempt 1
    _them("wp1166-chon-chi-gom-chay-lai-attempt-2-dat", _c == ([], {k: (1, "attempt-1") for k in range(SO_MANH)}))
    _bay1 = _kho(*[_art(1, k) for k in range(SO_MANH) if k != 5])
    _c = _chon(_kho(_bay1, _art(2, 5)), 2)  # mảnh 5 hỏng ở attempt 1 (không artifact), chạy lại riêng ở attempt 2
    _them("wp1166-chon-mot-manh-chay-lai-7-cu-1-moi-dat", _c == ([], {k: ((2, "attempt-2") if k == 5 else (1, "attempt-1")) for k in range(SO_MANH)}))
    for _t, _cu in (("rc-1", {"rc": 1}), ("sai-sha", {"head": _sha2}), ("muc-failed", {"ket_qua": {"x": "failed"}}), ("chua-ket-thuc", {"ket_thuc": ""})):
        _c = _chon(_kho(_bay1, _art(1, 5, **_cu), _art(2, 5)), 2)  # bên CŨ hỏng đứng cạnh bên mới hợp lệ: không được chọn bên cũ
        _them(f"wp1166-chon-ben-cu-hong-{_t}-khong-duoc-chon", _c[0] == [] and _c[1].get(5) == (2, "attempt-2") and len(_c[1]) == SO_MANH)
    _c = _chon(_kho(_bay1, {_ten_art(1, 5): {"manh-5.json": b'{"head": "cut'}}, _art(2, 5)), 2)
    _them("wp1166-chon-ben-cu-tep-cut-khong-duoc-chon", _c[0] == [] and _c[1].get(5) == (2, "attempt-2"))
    _c = _chon(_kho(_du1, _art(2, 5), _art(3, 5)), 3)  # nhiều bên hợp lệ ⇒ tất định: attempt cao nhất
    _them("wp1166-chon-nhieu-ben-hop-le-lay-attempt-cao-nhat", _c[0] == [] and _c[1].get(5) == (3, "attempt-3") and _c[1].get(0) == (1, "attempt-1"))
    _c = _chon(_kho(_du1, _art(10, 5), _art(9, 5)), 10)  # so attempt theo SỐ, không theo chuỗi ("9" > "10")
    _them("wp1166-chon-attempt-so-khong-phai-chuoi", _c[0] == [] and _c[1].get(5) == (10, "attempt-10"))
    for _t, _kho_x, _att, _dau in (
            ("thieu-manh-moi-attempt", _bay1, 2, "mảnh 5: không có bên sản xuất nào"),
            ("thieu-manh-cuoi-moi-attempt", _kho(*[_art(1, k) for k in range(SO_MANH - 1)]), 3, f"mảnh {SO_MANH - 1}: không có bên sản xuất nào"),
            ("kho-rong", {}, 1, "mảnh 0: không có bên sản xuất nào"),
            ("ben-duy-nhat-sai-sha", _kho(_bay1, _art(1, 5, head=_sha2)), 2, "mảnh 5: bên sản xuất mới nhất (attempt 1) không hợp lệ: head"),
            ("ben-duy-nhat-rc-1", _kho(_bay1, _art(2, 5, rc=1)), 2, "mảnh 5: bên sản xuất mới nhất (attempt 2) không hợp lệ: kết quả dở"),
            ("moi-ben-deu-hong", _kho(_bay1, _art(1, 5, rc=1), _art(2, 5, head=_sha2)), 2, "không attempt nào hợp lệ"),
            ("ben-moi-nhat-hong-khong-lui-ve-cu", _kho(_du1, _art(2, 5, rc=1)), 2, "mảnh 5: bên sản xuất mới nhất (attempt 2) không hợp lệ"),
            ("ben-moi-nhat-sai-sha-khong-lui-ve-cu", _kho(_du1, _art(2, 5, head=_sha2)), 2, "mảnh 5: bên sản xuất mới nhất (attempt 2) không hợp lệ: head"),
            ("manh-doi-cho-trong-artifact", _kho(_bay1, {_ten_art(1, 5): {"manh-5.json": json.dumps(_bn(4)).encode()}}), 1, "che_do/manh/so_manh lệch"),
            ("artifact-sai-ten-tep", _kho(_bay1, {_ten_art(1, 5): {"manh-4.json": json.dumps(_bn(5)).encode()}}), 1, "cần đúng một tệp manh-5.json"),
            ("artifact-thua-tep", _kho(_bay1, {_ten_art(1, 5): {"manh-5.json": json.dumps(_bn(5)).encode(), "x.json": b"{}"}}), 1, "cần đúng một tệp manh-5.json"),
            ("artifact-rong", _kho(_bay1, {_ten_art(1, 5): {}}), 1, "cần đúng một tệp manh-5.json")):
        _c = _chon(_kho_x, _att)
        _them(f"wp1166-chon-{_t}-do", _c[1] == {} and any(_dau in x for x in _c[0]))
    # Run KHÁC: mẫu tải thật không kéo artifact của run khác; có lọt vào thư mục thô thì bộ chọn cũng từ chối, không dùng để lấp mảnh thiếu.
    _c = _chon(_kho(_bay1, _art(1, 5, run=_RUN_KHAC)), 1)
    _them("wp1166-chon-artifact-run-khac-khong-lap-manh-thieu", _c[1] == {} and any("mảnh 5: không có bên sản xuất nào" in x for x in _c[0])
          and not any("mục lạ" in x for x in _c[0]))
    with tempfile.TemporaryDirectory(prefix="wp1166-la-") as _d:
        _tai_ve(_bay1, pathlib.Path(_d), 1)
        for _ten, _tep in _art(1, 5, run=_RUN_KHAC).items():
            pathlib.Path(_d, _ten).mkdir()
            for _f, _nd in _tep.items(): pathlib.Path(_d, _ten, _f).write_bytes(_nd)
        _c = chon_bien_nhan_du(_d, _RUN, _sha)
        _them("wp1166-chon-thu-muc-run-khac-bi-tu-choi", _c[1] == {} and any("mục lạ" in x and _RUN_KHAC in x for x in _c[0]))
    with tempfile.TemporaryDirectory(prefix="wp1166-la-") as _d:
        _tai_ve(_du1, pathlib.Path(_d), 1)
        for _ten, _dau in ((f"dot-bien-manh-{_RUN}-0-5", "mục lạ"), (f"dot-bien-manh-{_RUN}-1-{SO_MANH}", "mục lạ"), (f"dot-bien-manh-{_RUN}-01-5", "mục lạ"),
                           ("manh-5.json", "mục lạ")):
            _p = pathlib.Path(_d, _ten); _p.mkdir()
            _c = chon_bien_nhan_du(_d, _RUN, _sha)
            _them(f"wp1166-chon-muc-la-{_ten}-do", _c[1] == {} and any(_dau in x for x in _c[0]))
            _p.rmdir()
        _them("wp1166-chon-sau-khi-go-muc-la-dat", chon_bien_nhan_du(_d, _RUN, _sha)[0] == [])
        for _t, _k, _dau in (("sha-la-nhanh", {"sha": "master"}, "SHA sự kiện phải là 40 hex"), ("sha-hoa", {"sha": "A" * 40}, "SHA sự kiện phải là 40 hex"),
                             ("run-id-rong", {"run_id": ""}, "run_id phải là số"), ("run-id-mau", {"run_id": ".*"}, "run_id phải là số"),
                             ("run-id-int", {"run_id": int(_RUN)}, "run_id phải là số")):
            _c = chon_bien_nhan_du(_d, **dict({"run_id": _RUN, "sha": _sha}, **_k))
            _them(f"wp1166-chon-{_t}-do", _c[1] == {} and any(_dau in x for x in _c[0]))
    _them("wp1166-chon-thu-muc-vang-do", any("không đọc được thư mục artifact" in x for x in chon_bien_nhan_du(
        pathlib.Path(tempfile.gettempdir(), "wp1166-khong-ton-tai-" + _sha), _RUN, _sha)[0]))
    # CLI thật: lệnh của CHÍNH bước YAML (thay biểu thức bằng giá trị), trên kho artifact giả tải bằng mẫu thật.
    _lenh = _wd0["jobs"][JOB_GOP]["steps"][-2]["run"]

    def _cli(kho, att_gom, sha=_sha, kq="success", ra_san=None):
        with tempfile.TemporaryDirectory(prefix="wp1166-cli-") as t:
            tho, ra = pathlib.Path(t, _tv(_wd0)["path"]), pathlib.Path(t, "manh")
            tho.mkdir(); _tai_ve(kho, tho, att_gom)
            a = shlex.split(_lenh.replace(REF_SU_KIEN, sha).replace(KQ_MANH_DU, kq).replace(_RUN_DU, _RUN))
            if a[:2] != ["python", ".claude/dev/ci_dang_ky_test.py"] or "${{" in " ".join(a) or a.count(tho.name) != 1 or a.count("manh") != 1 \
                    or _wd0["jobs"][JOB_GOP]["steps"][-1].get("run") != "python ops/nhanh_don_duoc_test.py --gop-du manh":
                return None
            a[a.index(tho.name)], a[a.index("manh")] = str(tho), str(ra)
            if ra_san: ra.mkdir(); (ra / ra_san).write_text("{}", encoding="utf-8")
            r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), *a[2:]], capture_output=True, text=True,
                               encoding="utf-8", timeout=120)
            return r, ({p.name: json.loads(p.read_text(encoding="utf-8"))["bat_dau"] for p in sorted(ra.iterdir())} if ra.is_dir() and not ra_san else None)
    _du_ten = {f"manh-{k}.json": "attempt-1" for k in range(SO_MANH)}
    _r = _cli(_du1, 2)
    _them("wp1166-cli-chi-gom-chay-lai-dat-8-tep-ra", bool(_r) and _r[0].returncode == 0 and _r[1] == _du_ten
          and f"BIÊN NHẬN ĐỦ: {SO_MANH}/{SO_MANH} mảnh đúng SHA sự kiện {_sha} · run {_RUN} · attempt đã dùng [1]" in _r[0].stdout
          and "BIÊN NHẬN ĐỦ: ĐẠT" in _r[0].stdout)
    _r = _cli(_kho(_bay1, _art(1, 5, rc=1), _art(2, 5)), 2)
    _them("wp1166-cli-mot-manh-chay-lai-dat-ghi-attempt", bool(_r) and _r[0].returncode == 0 and _r[1] == dict(_du_ten, **{"manh-5.json": "attempt-2"})
          and f"mảnh 5 ← attempt 2 ({_ten_art(2, 5)})" in _r[0].stdout and f"mảnh 4 ← attempt 1 ({_ten_art(1, 4)})" in _r[0].stdout
          and "attempt đã dùng [1, 2]" in _r[0].stdout)
    for _t, _k, _dau in (("thieu-manh", {"kho": _bay1, "att_gom": 2}, "mảnh 5: không có bên sản xuất nào"),
                         ("sai-sha", {"kho": _du1, "att_gom": 1, "sha": _sha2}, "không hợp lệ: head"),
                         ("bi-huy", {"kho": _du1, "att_gom": 1, "kq": "cancelled"}, "job mảnh chưa success"),
                         ("failure", {"kho": _du1, "att_gom": 1, "kq": "failure"}, "job mảnh chưa success"),
                         ("skipped", {"kho": _du1, "att_gom": 1, "kq": "skipped"}, "job mảnh chưa success")):
        _r = _cli(**_k)
        _them(f"wp1166-cli-{_t}-rc1-khong-ghi-ra", bool(_r) and _r[0].returncode == 1 and _dau in _r[0].stdout and "BIÊN NHẬN ĐỦ: ĐỎ" in _r[0].stdout
              and "ĐẠT" not in _r[0].stdout and not _r[1])
    _r = _cli(_du1, 1, ra_san="manh-0.json")
    _them("wp1166-cli-thu-muc-ra-co-san-tep-rc1", bool(_r) and _r[0].returncode == 1 and "thư mục ra không rỗng" in _r[0].stdout)
    _r3 = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), "--kiem-bien-nhan-du", "x", "--sha-su-kien", _sha, "--ket-qua-manh", "success"],
                         capture_output=True, text=True, encoding="utf-8", timeout=120)
    _them("wp1166-cli-thieu-doi-so-rc2", _r3.returncode == 2 and "ĐẠT" not in _r3.stdout)
    _them("p661-M4-ke-hoach", all(ke_hoach(_d, manh=BO_MANH)[_P] == (CHE_DO_NHE, "vòng đột biến do job mảnh + gom (ci-dot-bien-du.yml)")
                                  and ke_hoach(_d, manh=BO_MANH)[_PTG] == ke_hoach(_d)[_PTG] for _d in (None, set(), {_P})))
    _them("p661-M4-doc-bien", [doc_bien_manh(e) for e in ({}, {BIEN_MANH: ""}, {BIEN_MANH: BO_MANH})] == [None, None, BO_MANH])
    for _v in (BO_MANH + " ", "ops/nhanh_don_duoc.py", _PTG):
        _n = 0
        with contextlib.suppress(ValueError): _n = doc_bien_manh({BIEN_MANH: _v}); _n = None
        _them(f"p661-M4-gia-tri-la-do-{_v!r}", _n is not None)
    _r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), "--chay"], capture_output=True, text=True,
                        env=dict(os.environ, **{BIEN_MANH: "ops/x.py", BIEN_WORKERS: "2"}), timeout=120)
    _them("p661-M4-main-do-truoc-khi-chay", _r.returncode == 2 and "TỔNG: ĐỎ" in _r.stdout and "CI_DANG_KY_KE_HOACH" not in _r.stdout)
    _them("p651-M4-rong-do", bool(loi_workflow_dot_bien_du(None, _wf0)))
    _them("p651-M4-ci-yml-doi-thi-do", bool(loi_workflow_dot_bien_du(_wd0, {"jobs": {}})))
    with tempfile.TemporaryDirectory() as _d:  # Codex lượt 5: YAML THÔ mà `safe_load` làm mất dấu ⇒ dict XANH, actionlint ĐỎ
        _tho, _w = WF_DOT_BIEN_DU.read_text(encoding="utf-8"), pathlib.Path(_d, "w.yml")
        for _t, _a, _b in (("goc", "", ""), ("on-thanh-true", "\non:\n", "\ntrue:\n"), ("khoa-True-rac", "\npermissions:", '\n"True": rac\npermissions:'),
                           ("cron-trung", '    - cron: "17', '    - cron: "0 0 1 1 *"\n      cron: "17'),
                           ("timeout-trung", "    timeout-minutes: 150\n", "    timeout-minutes: 5\n    timeout-minutes: 150\n")):
            _w.write_text(_v := _tho.replace(_a, _b, 1) if _a else _tho, encoding="utf-8")
            _them(f"p651-M4-yaml-tho-{_t}", not loi_actionlint(_w) if not _a else (
                _v != _tho and not loi_workflow_dot_bien_du(yaml.safe_load(_v), _wf0) and bool(loi_actionlint(_w))))
    _them("p651-M4-actionlint-vang-hoac-nem-do", all(loi_actionlint(WF_DOT_BIEN_DU, **_k) for _k in (
        {"tim": lambda _: None}, {"chay": lambda *a, **k: (_ for _ in ()).throw(OSError("x"))})))
    for _t, _doi, _cd in (("cham-hook", {".claude/hooks/pretooluse_guard.py"}, DAY_DU), ("cham-bo", {_PTG}, DAY_DU),
                          ("cham-chung", {"requirements.txt"}, DAY_DU), ("tai-lieu", {"docs/x.md"}, CHE_DO_NHE),
                          ("hook-khac", {".claude/hooks/subagent_ghi_detect.py"}, CHE_DO_NHE),
                          ("dich-bo-kia", {"ops/nhanh_don_duoc.py"}, CHE_DO_NHE)):
        _them("p647-A3-ke-hoach-" + _t, ke_hoach(_doi).get(_PTG, ("vắng",))[0] == _cd)  # .get: mất khoá ⇒ ĐỎ, không ném
    _them("p647-A3-hai-bo-doc-lap", ke_hoach({".claude/hooks/pretooluse_guard.py"})[_P][0] == CHE_DO_NHE)
    _them("p647-M2-env", env_theo_che_do(_PTG, CHE_DO_NHE) == {"PRETOOLUSE_GUARD_KHONG_DOT_BIEN": "1"}
          and env_theo_che_do(_PTG, DAY_DU) == {"PRETOOLUSE_GUARD_KHONG_DOT_BIEN": None})
    _them("p647-M2-mau-nhe-chi-cho-bo-trong-NHE", set(MAU_NHE) <= set(NHE))

    def _hong_env(f):
        w = json.loads(json.dumps(_wf0))
        f(next(b for b in w["jobs"]["gate-registry"]["steps"] if "ci_dang_ky_test.py --chay" in str(b.get("run", ""))), w)
        return bool(loi_env_registry(w))
    _them("p643-A4-workflow-that-dat", not loi_env_registry(_wf0))
    _them("p643-vung-thiet-lap-that-dat", not loi_vung_thiet_lap(_wf0))
    def _hong_reg(f):
        w = json.loads(json.dumps(_wf0)); f(w["jobs"]["gate-registry"]["steps"]); return bool(loi_vung_thiet_lap(w))
    for _i, _b in enumerate(({"run": "python scripts/tl_boot.py"}, {"run": "python scripts/'tl_boot.py'"},
                             {"run": "cd scripts\npython tl_boot.py"}, {"run": "python tl_boot.py", "working-directory": "scripts"},
                             {"run": "bash ./ops/cai_actionlint.sh"}, {"uses": "actions/cache@v4"})):
        _them(f"p643-vung-thiet-lap-buoc-la-{_i}-do", _hong_reg(lambda b: b.insert(0, dict(_b))))
    _them("p643-vung-thiet-lap-khong-co-buoc-do", bool(loi_vung_thiet_lap({"jobs": {}})))
    _them("p643-vung-thiet-lap-lenh-hop-le-doi-thu-muc-do", _hong_reg(lambda b: b.insert(0, {
        "run": "python ops/cong_cu.py kiem-tra --json", "working-directory": "scripts"})))
    _them("p643-vung-thiet-lap-bash-env-buoc-do", _hong_reg(lambda b: b[4].setdefault("env", {}).update(BASH_ENV="x.sh")))
    for _k, _v in (("env", {"BASH_ENV": "x.sh"}), ("defaults", {"run": {"shell": "bash"}})):
        _w = json.loads(json.dumps(_wf0)); _w[_k] = _v
        _them(f"p643-vung-thiet-lap-{_k}-cap-workflow-do", bool(loi_vung_thiet_lap(_w)))
    _w = json.loads(json.dumps(_wf0)); _w["jobs"]["gate-registry"].setdefault("defaults", {"run": {"working-directory": "scripts"}})
    _them("p643-vung-thiet-lap-defaults-cap-job-do", bool(loi_vung_thiet_lap(_w)))
    _w = json.loads(json.dumps(_wf0)); _w["jobs"]["gate"]["steps"].append({"run": "true"})
    _them("p643-vung-thiet-lap-job-khac-doi-van-dat", not loi_vung_thiet_lap(_w))
    # #651 M2: bộ chọn `ci_dang_ky_test.py` được miễn có chủ đích (tự canh bằng `phan_chung`; lượt đủ hằng tuần bù).
    _them("p643-lenh-registry-deu-trong-vung", all(_cham_vung(t, set(VUNG_CHUNG)) for x in LENH_REGISTRY
                                                   for t in x.split() if "/" in t and "@" not in t
                                                   and t != ".claude/dev/ci_dang_ky_test.py"))
    # #705: đo trần tới communicate qua đường runtime, không chỉ giá trị hằng.
    def _tran_runtime_dung():
        from unittest.mock import Mock, patch
        p = Mock(returncode=0, pid=1234567)
        p.communicate.return_value = ("", None)
        with patch.object(subprocess, "Popen", return_value=p), patch.dict(globals(), {"_pid_song": lambda *a: []}):
            ket_qua = _chay_that("bo-gia.py")
        return ket_qua == (0, "", None) and p.communicate.call_args.kwargs.get("timeout") == GIAY_TOI_DA_MOT_BO
    _them("p643-tran-bo-nho-hon-timeout-job", GIAY_TOI_DA_MOT_BO == 5400
          and GIAY_TOI_DA_MOT_BO < 60 * _wf0["jobs"]["gate-registry"]["timeout-minutes"] and _tran_runtime_dung())
    def _wp1633_mau_chi_do_tien_trinh_con(bo_khoa=None):
        from unittest.mock import Mock, patch
        cha = {"FORCE_COLOR": "1", "PYTHON_COLORS": "1", "NO_COLOR": ""}
        con = Mock(returncode=0, pid=1234567)
        con.communicate.return_value = ("", None)
        chay_that = _chay_co_lap

        def _bo_khoa_mau(*args, **kwargs):
            if kwargs.get("bien_tam") == "WP1633_TEMP":
                kwargs["env_doi"] = {k: v for k, v in kwargs["env_doi"].items() if k != bo_khoa}
            return chay_that(*args, **kwargs)

        with patch.dict(os.environ, cha), patch.object(subprocess, "Popen", return_value=con) as mo, \
                patch.dict(globals(), {"_pid_song": lambda *a: [], "_chay_co_lap": _bo_khoa_mau}):
            truoc = dict(os.environ)
            fixture = _chay_that(WP1633)
            bo_khac = _chay_that("bo-gia.py")
            cha_giu_nguyen = dict(os.environ) == truoc
        env_fixture, env_khac = (call.kwargs["env"] for call in mo.call_args_list)
        return (fixture == bo_khac == (0, "", None) and cha_giu_nguyen
                and "FORCE_COLOR" not in env_fixture
                and env_fixture.get("PYTHON_COLORS") == "0" and env_fixture.get("NO_COLOR") == "1"
                and all(env_khac.get(k) == v for k, v in cha.items()))
    _them("wp1633-unittest-color-pin-unlocked", _wp1633_mau_chi_do_tien_trinh_con())
    for khoa_mau in ("NO_COLOR", "FORCE_COLOR", "PYTHON_COLORS"):
        _them(f"wp1633-mau-phan-chung-{khoa_mau}", not _wp1633_mau_chi_do_tien_trinh_con(khoa_mau))
    for _k in ENV_REGISTRY:
        _them(f"p643-A4-thieu-{_k}", _hong_env(lambda b, w: b["env"].pop(_k)))
        _them(f"p643-A4-lech-{_k}", _hong_env(lambda b, w: b["env"].update({_k: b["env"][_k] + " "})))
    _them("p643-A4-thua-khoa", _hong_env(lambda b, w: b["env"].update(X="1")))
    _them("p748-M4-ci-yml-bo-bien-manh-do", _hong_env(lambda b, w: b["env"].pop(BIEN_MANH)))
    _them("p748-gop-ket-qua-vang-ngoai-ci", doc_ket_qua_gop({}) is None)
    _them("p748-gop-ket-qua-success", doc_ket_qua_gop({"CI_DANG_KY_GOP_KQ": "success"}) is True)
    for _kq in ("", "failure", "skipped", "cancelled"):
        _them("p748-gop-ket-qua-" + (_kq or "rong") + "-do",
              doc_ket_qua_gop({"CI_DANG_KY_GOP_KQ": _kq}) is False)
    _them("p748-manh-gop-cau-hinh-that-dat", not loi_gate_nhanh(_wf0))
    for ten, sua in (
        ("thieu-manh", lambda w: w["jobs"].pop("gate-nhanh-manh")),
        ("thieu-gop", lambda w: w["jobs"].pop("gate-nhanh-gop")),
        ("thieu-phan-hoach", lambda w: w["jobs"]["gate-nhanh-manh"]["strategy"]["matrix"].update(manh=[0, 1, 2, 3, 4, 5, 6])),
        # wp1113: tim buoc manh theo NOI DUNG, khong theo vi tri (buoc liet ke duong nhanh chen truoc no).
        ("bo-bien-manh", lambda w: next(b for b in w["jobs"]["gate-nhanh-manh"]["steps"]
                                        if "nhanh_don_duoc_test" in str(b.get("run", "")))["env"].pop("NHANH_DON_DUOC_DICH")),
        ("bo-gop-khoi-needs", lambda w: w["jobs"]["gate-registry"].update(needs="chuan-bi")),
    ):
        w = json.loads(json.dumps(_wf0))
        try:
            sua(w)
            _them("p748-manh-gop-" + ten, bool(loi_gate_nhanh(w)))
        except (KeyError, IndexError, TypeError):
            _them("p748-manh-gop-" + ten, False)
    _them("p643-A4-N-1", _hong_env(lambda b, w: b["env"].update({BIEN_WORKERS: "1"})))
    _them("p643-A4-bo-env", _hong_env(lambda b, w: b.pop("env")))
    _them("p643-A4-hai-buoc-registry", _hong_env(lambda b, w: w["jobs"]["gate"]["steps"].append(dict(b))))
    # Bang ten KHONG con ton tai: 47 ten cu tung nam o day, cach cho sinh ket qua hang tram dong —
    # chinh nguon lech F02 to cao. Nay ten VA ket qua o CUNG mot `_them`, khong con `zip` de cat im.
    for _t, _ok in ca_wp2052(sys.modules[__name__]).items(): _them("p2052-" + _t, _ok is True)
    for _t, _ok in dot_bien_wp2052(): _them("p2052-dot-bien-" + _t, _ok is True)
    for _t, _ok in ca_chon_bo(sys.modules[__name__]).items(): _them("chon-bo-" + _t, _ok is True)
    for _t, _ok in dot_bien_chon_bo(): _them("chon-bo-dot-bien-" + _t, _ok is True)
    for _t, _ds in (("chay", [CO_PHAN_CHUNG, "--chay"]), ("help", ["--help", CO_PHAN_CHUNG]), ("viet-tat", ["--chi-phan"]), ("gia-tri", [CO_PHAN_CHUNG + "=1"])):
        _r = subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve()), *_ds], capture_output=True, text=True, encoding="utf-8", timeout=120)
        _them("p2052-cli-" + _t, _r.returncode == 2 and "TỔNG" not in _r.stdout and "PHẢN CHỨNG" not in _r.stdout)
    for ten, ok in KQ:
        print(f"ĐỘT BIẾN {ten}: {'ĐỎ đúng' if ok else 'LỌT'}")
    print(f"PHẢN CHỨNG: {sum(ok for _, ok in KQ)}/{len(KQ)} đỏ đúng")
    return all(ok for _, ok in KQ)


def main():
    vai = vai_phan_chung_con(sys.argv[1:])
    if vai is not None:
        if vai:
            print(f"ĐỎ: {CO_PHAN_CHUNG} không đi kèm đối số khác")
            return vai
        return 0 if phan_chung() is True else 1
    ap = argparse.ArgumentParser()
    ap.add_argument("--chay", action="store_true")
    ap.add_argument("--mutant", choices=("windows_311_launcher_workflow",))
    ap.add_argument("--kiem-bien-nhan-du", metavar="THU_MUC")
    ap.add_argument("--chon-ra", metavar="THU_MUC")
    ap.add_argument("--run-id")
    ap.add_argument("--sha-su-kien")
    ap.add_argument("--ket-qua-manh")
    ap.add_argument("--thu-bien-nhan-audit", metavar="TEP_RA")  # wp1460: các cờ còn lại của lệnh thu (cùng `--run-id`, `--sha-su-kien`)
    for _a in ("rest", "manh-tho", "dau-tho", "run-attempt") + tuple(a for a, _ in DOI_SO_THU if a not in ("run-id", "run-attempt", "sha-su-kien")):
        ap.add_argument("--" + _a)
    ns = ap.parse_args()
    if ns.thu_bien_nhan_audit is not None:  # wp1460: chỉ làm việc này
        return lenh_thu_bien_nhan_audit(vars(ns))
    _bn = (ns.kiem_bien_nhan_du, ns.chon_ra, ns.run_id, ns.sha_su_kien, ns.ket_qua_manh)
    if any(x is not None for x in _bn):  # wp1166: chỉ làm việc này
        if any(x is None for x in _bn) or ns.chay or ns.mutant:
            print("BIÊN NHẬN ĐỦ: LỖI — cần đủ --kiem-bien-nhan-du THO --chon-ra RA --run-id ID --sha-su-kien SHA --ket-qua-manh KQ, không kèm cờ khác")
            return 2
        return kiem_bien_nhan_du(*_bn)
    if ns.chay:  # A4: N sai ⇒ ĐỎ TRƯỚC khi chạy bộ nào
        try:
            so_worker, manh = doc_so_worker(), doc_bien_manh()
        except ValueError as e:
            print("ĐỎ:", e); print("TỔNG: ĐỎ")
            return 2
        if doc_ket_qua_gop() is False:
            print("ĐỎ: job gom mảnh nhanh_don_duoc chưa success")
            print("TỔNG: ĐỎ")
            return 2
    if ns.mutant:
        killed = giet_windows_311_launcher_workflow(LAUNCHER_WORKFLOW.read_text(encoding="utf-8"))
        print(f"MUTANT {ns.mutant}: {'GIẾT' if killed else 'SỐNG'}")
        return 0 if killed else 1
    loi, tren_cay, trong_so = kiem()
    launcher_loi, launcher_chot = loi_launcher_windows()
    ruff_loi, ruff_chot = loi_ruff_ci()
    ci_disp_loi, _ = loi_ci_dispatch_windows()
    loi += launcher_loi
    loi += ci_disp_loi
    loi += ruff_loi
    wf = yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8"))
    loi += ["G5 (M6): " + x for x in loi_g5_workflow(wf)] + ["ENV registry (#643 M4): " + x for x in loi_env_registry(wf)] \
        + ["VÙNG thiết lập (#643): " + x for x in loi_vung_thiet_lap(wf)] \
        + ["NHANH mảnh/gom (#748): " + x for x in loi_gate_nhanh(wf)] + ["PHỤ THUỘC: " + x for x in loi_phu_thuoc()]
    try:  # tệp rỗng ⇒ None ⇒ chốt vẫn chạy và ĐỎ; chỉ lỗi đọc/phân tích mới đi nhánh này
        loi_du = loi_workflow_dot_bien_du(yaml.safe_load(WF_DOT_BIEN_DU.read_text(encoding="utf-8")), wf)
    except (OSError, yaml.YAMLError) as e:
        loi_du = [f"không đọc được {WF_DOT_BIEN_DU.name}: {type(e).__name__}"]
    loi += ["ĐỘT BIẾN ĐỦ (#651 M4): " + x for x in loi_du + loi_actionlint(WF_DOT_BIEN_DU)]
    for x in loi: print("ĐỎ:", x)
    print(f"ĐĂNG KÝ: {tren_cay}/{trong_so}")
    print(f"TRẠNG THÁI: chan={trong_so - len(CACH_LY)} cach_ly={len(CACH_LY)}")
    print(f"LAUNCHER WINDOWS: {launcher_chot - len(launcher_loi)}/{launcher_chot} hợp đồng")
    print(f"RUFF CI: {ruff_chot - len(ruff_loi)}/{ruff_chot} hợp đồng")
    ok = not loi and tren_cay == trong_so
    if ns.chay:
        ds, kh, can, dong = lap_lich(doc_diff_chon(), doc_diff(), manh)
        print("\n".join(dong))
        def _chay_bo():
            bc = {}
            for p, (cd, ly) in kh.items(): print(f"CI_DANG_KY_KE_HOACH {p}: {cd} — {ly}")
            dat = chay_moi(ds, so_worker=so_worker, bao_cao=bc, kh=kh,
                           chay_mot=lambda p: _chay_that(p, che_do=kh.get(p, (DAY_DU,))[0])) == 0
            print("CI_DANG_KY_THOI_GIAN " + json.dumps(bc, ensure_ascii=False))
            loi_js = loi_json_thoi_gian(bc, ds)
            for x in loi_js: print("ĐỎ: JSON thời gian:", x)
            return dat and not loi_js
        ok = chay_cung_phan_chung(ok, _chay_bo, so_worker, can=can)
    else:
        ok = ok and phan_chung()
    print("TỔNG:", "ĐẠT" if ok else "ĐỎ")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

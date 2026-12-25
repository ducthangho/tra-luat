#!/usr/bin/env python3
"""Bán kính đột biến của packet dkmt-test-chap-chon.

    dot-bien.py <thư mục skill dieu-khien-may-tinh đã vá> <thư mục tạm> [tên đột biến ...]

Mỗi đột biến làm hỏng mã chạy thật trong một bản sao, rồi chạy các ca có tên chứa chữ lọc.
Đạt khi tập ca đỏ đúng bằng tập đã nêu, và mỗi ca đỏ vì đúng câu đã nêu. Cây nguồn không bị ghi.
"""
import os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MJS, PY, HTTP, GATE, SUP = ("scripts/dc-mcp-server.mjs", "scripts/dc-router.py", "rust/dkmt-hostd/src/http_server.rs",
                            "rust/dkmt-hostd/src/fileguard.rs", "rust/dkmt-hostd/src/supervisor.rs")
HONG = [  # tên, tệp, chỗ thay (đúng một lần), thay bằng, chữ lọc, {ca phải đỏ: chữ có trong lý do}
    ("https_khong_tinh_lai_han", MJS, "          sock.once('secureConnect', () => {\n            onConnected();\n            if (hello) limitTotal(timeoutMs);",
     "          sock.once('secureConnect', () => {\n            onConnected();", "far:https", {"node-mcp:far:https:silent": "AssertionError: 3"}),
    ("proxy_khong_tinh_lai_han", MJS, "          limitTotal(timeoutMs);\n        } else if (method", "        } else if (method",
     "far:proxy", {"node-mcp:far:proxy:silent": "AssertionError: 3"}),
    ("loi_cau_hinh_thanh_may_tat", MJS, " || err instanceof ConfigError ?", " ?",
     "far:proxy", {"node-mcp:far:proxy:bad_credentials": "host_unreachable"}),
    ("nho_20_s", MJS, "HEARD_FOR_MS = 25_000", "HEARD_FOR_MS = 20_000", "heard_for", {"node-mcp:far:heard_for_25_s": "(24000,"}),
    ("nho_60_s", MJS, "HEARD_FOR_MS = 25_000", "HEARD_FOR_MS = 60_000", "heard_for", {"node-mcp:far:heard_for_25_s": "(50000,"}),
    ("khong_tra_gioi_han", MJS, "if (hello) agentVal.maxSockets = maxSockets;", "", "far:limit", {"node-mcp:far:limit": "more than 8 at a time"}),
    ("py_nuot_loi_cau_hinh", PY, "    except IdentityConfigError as exc:\n        return str(exc), renewed\n    except Exception as exc:\n        why = \"devtunnel_timeout\"",
     "    except Exception as exc:\n        why = \"devtunnel_timeout\"", "py:wrong_setting", {"py:wrong_setting": "host_unreachable"}),
    ("khong_mo_lai_cong", GATE, "        lock(&self.0.state).0 = GateMode::Open;", "        let _ = &self.0;",
     "hostd:late_command", {"hostd:late_command_reopens_the_gate": "running"}),
    ("khong_cho_lenh", GATE, "while !st.1.is_empty() {", "while false {", "hostd:late_command", {"hostd:late_command_reopens_the_gate": "'exiting': True"}),
    ("khong_cho_lenh_khi_thay", GATE, "while !st.1.is_empty() {", "while false {", "command:start", {"hostd:waits_for_the_command:start": "cut off"}),
    ("van_doc_khi_da_dong", GATE, "GateMode::Draining if FINISHING", "GateMode::Draining | GateMode::Sealed if FINISHING", "hostd:only_one",
     {"hostd:only_one_drain_and_reading_is_refused": "reading is not refused"}),
    ("hai_lan_dong", GATE, "st.0 == GateMode::Open && (mode", "(mode", "hostd:only_one",
     {"hostd:only_one_drain_and_reading_is_refused": "Commands still running"}),
    ("ep_dung_van_cho", SUP, "    if force {\n", "    if false {\n", "hostd:force_stops", {"hostd:force_stops_at_once": "Commands still running"}),
]
LUONG = 4


def mot(goc, tam, h):
    ten, tep, cu, moi, loc, ca = h
    cay = Path(tam) / ten
    shutil.copytree(goc, cay, ignore=shutil.ignore_patterns("target"), dirs_exist_ok=True)
    f = cay / tep
    ma = f.read_text(encoding="utf-8")
    if ma.count(cu) != 1:
        print(f"{ten}: LỆCH, thấy {ma.count(cu)} chỗ thay", flush=True)
        return False
    f.write_text(ma.replace(cu, moi), encoding="utf-8")
    lenh = [sys.executable, str(cay / "scripts/test_dkmt.py"), "--only", loc]
    if tep.startswith("rust/"):
        dich = Path(tam) / f"t-{ten}"
        subprocess.run(["cargo", "+1.83.0", "build", "--locked", "-q"], cwd=cay / "rust/dkmt-hostd", check=True,
                       env={**os.environ, "CARGO_TARGET_DIR": str(dich)})
        lenh += ["--hostd", str(dich / "debug/dkmt-hostd")]
    r = subprocess.run(lenh, capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    do = dict(re.findall(r"^FAIL (\S+): (.*)$", r.stdout, re.M))
    dung = set(do) == set(ca) and all(chu in do[c] for c, chu in ca.items())
    print(f"{ten}: {'ĐỎ đúng' if dung else 'SAI'} { {k: v[:110] for k, v in do.items()} } {r.stdout.splitlines()[-1:]}", flush=True)
    return dung


goc, tam = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
HONG = [h for h in HONG if len(sys.argv) < 4 or h[0] in sys.argv[3:]]
with ThreadPoolExecutor(LUONG) as e:
    dat = all(list(e.map(lambda h: mot(goc, tam, h), HONG))) and bool(HONG)
print("ĐẠT" if dat else "KHÔNG ĐẠT", len(HONG), "đột biến")
sys.exit(not dat)

#!/usr/bin/env python3
"""song-sau-khi-dong.py <scripts/> <dkmt-hostd.exe>: chạy trên Windows.

Mở host từ một cửa sổ console riêng, rồi đóng cửa sổ ấy như khi bấm nút X. Đối chứng: một lệnh ping
gắn với chính cửa sổ ấy phải tắt theo. Đạt khi host vẫn trả lời và dừng được bằng lệnh stop thường.
"""
import json, runpy, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.request import ProxyHandler, Request, build_opener

sys.stdout.reconfigure(encoding="utf-8")
g = runpy.run_path(sys.argv[1] + "/test_dkmt.py")
hostd = str(Path(sys.argv[2]).resolve())
nha = Path(tempfile.mkdtemp())
nguon = (Path(sys.argv[1]).parent / "rust/dkmt-hostd/src/bridge.rs").read_text(encoding="utf-8")
(nha / "dc.js").write_text(nguon.split('const SCRIPT: &str = r#"')[1].split('"#;')[0]
                          + f"\nfs.appendFileSync({json.dumps(str(nha / 'pids'))}, process.pid + '\\n');", encoding="utf-8")
tt, cong = nha / "state.json", g["closed_port"]()
lenh = [hostd, "host", "start", "--transport-mode", "direct", "--public-url", "https://x.example", "--alias", "ME", "--port", str(cong),
        "--dc-entry", str(nha / "dc.js"), "--state-path", str(tt)]
si = subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=0)
(nha / "mo.py").write_text(f"""import ctypes, os, subprocess, time
p = subprocess.Popen(["ping", "-n", "600", "127.0.0.1"], stdout=subprocess.DEVNULL)
subprocess.run({lenh!r})
open("ping", "w").write(str(p.pid))
while not os.path.exists("dong"): time.sleep(0.05)
k, u = ctypes.WinDLL("kernel32"), ctypes.WinDLL("user32")
k.GetConsoleWindow.restype, u.PostMessageW.argtypes = ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p]
u.PostMessageW(k.GetConsoleWindow(), 0x10, None, None)
time.sleep(600)
""", encoding="utf-8")
cha = subprocess.Popen([sys.executable, str(nha / "mo.py")], creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si, env=g["clean_env"](nha), cwd=nha)


def khoe():
    try:
        ma = json.loads(tt.read_text(encoding="utf-8"))["localSecret"]
        with build_opener(ProxyHandler({})).open(Request(f"http://127.0.0.1:{cong}/health", headers={"X-DKMT-Secret": ma}), timeout=3) as r:
            return r.status == 200 and json.load(r).get("mcpReady") is True
    except (OSError, ValueError, KeyError):
        return False


g["wait_until"](khoe, "host chua mo", 40)
g["wait_until"](lambda: (nha / "ping").exists(), "cửa sổ mở host chưa xong", 40)
pid, ping = json.loads(tt.read_text(encoding="utf-8"))["mcpPid"], (nha / "ping").read_text()


def con(p):
    return str(p) in subprocess.run(["tasklist", "/FI", f"PID eq {p}", "/NH"], capture_output=True, text=True).stdout


try:
    assert con(ping), "đối chứng chưa chạy"
    dc = (nha / "pids").read_text().split()
    (nha / "dong").touch()
    cha.wait(30)
    g["wait_until"](lambda: not con(ping), "đối chứng không tắt theo cửa sổ", 20)
    time.sleep(5)
    song, dc_sau = khoe(), (nha / "pids").read_text().split()
    dc_con = dc == dc_sau and all(con(p) for p in dc)
finally:
    dung = subprocess.run([hostd, "host", "stop", "--state-path", str(tt)], env=g["clean_env"](nha), capture_output=True, timeout=60).returncode
    if cha.poll() is None:
        cha.kill()
dat = song and dc_con and dung == 0
print("ĐẠT" if dat else "KHÔNG ĐẠT", {"pid": pid, "doi_chung_da_tat": True, "con_song": song, "dc_khong_mo_lai": dc_con, "stop_rc": dung})
shutil.rmtree(nha, ignore_errors=True)
sys.exit(not dat)

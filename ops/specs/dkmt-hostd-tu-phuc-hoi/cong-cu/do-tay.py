"""Đo tay §6 (a), (b) của #1907: host thử ở cổng và thư mục riêng, chế độ direct. do-tay.py <dkmt-hostd.exe> <dc index.js>"""
import ctypes, json, os, socket, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path
hostd, dc = sys.argv[1], Path(sys.argv[2]); d = Path(tempfile.mkdtemp(prefix="dkmt1907-")); st = d / "st.json"
goi = d / "goi" / "index.mjs"; goi.parent.mkdir(); goi.write_text(f"await import({json.dumps(dc.as_uri())});\n")
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
env = {k: v for k, v in os.environ.items() if not k.upper().startswith("DKMT_")}; dat = []
def ghi(ten, ok, them=""): dat.append(ok); print("DAT  " if ok else "HONG ", ten, them, flush=True)
def lenh(*a):
    with open(d / "ra.txt", "w+b") as f:
        rc = subprocess.run([hostd, *a, "--state-path", str(st)], env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=f, timeout=110).returncode
        f.seek(0); return rc, f.read().decode("utf-8", "replace").replace(secret(), "***")
def secret(): return json.loads(st.read_text("utf-8-sig"))["localSecret"] if st.exists() else "\0"
def pid(): return json.loads(st.read_text("utf-8-sig"))["mcpPid"]
def suc():
    r = urllib.request.Request(f"http://127.0.0.1:{port}/health", headers={"X-DKMT-Secret": secret()})
    return json.load(urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r, timeout=10))
def cho(muon, han):
    t = time.time()
    while time.time() - t < han:
        if suc()["mcpReady"] is muon: return round(time.time() - t, 1)
        time.sleep(1)
    return None
def con(p):
    c = f"Get-CimInstance Win32_Process -Filter 'ParentProcessId={p}' | ? Name -eq node.exe | % ProcessId"
    return [int(x) for x in subprocess.run(["powershell", "-NoProfile", "-Command", c], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.split()]
def treo(p, ham):
    k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x0800, False, p)
    r = getattr(ctypes.windll.ntdll, ham)(ctypes.c_void_p(h)); k.CloseHandle(ctypes.c_void_p(h)); return r
mo = ("start", "--port", str(port), "--alias", "THU", "--transport-mode", "direct", "--public-url", "https://x.example", "--dc-entry", str(goi))
node = []
try:
    rc, o = lenh(*mo); ghi("mo host thu", rc == 0, o[-300:] if rc else ""); cu = pid(); ghi("khoe luc dau", cho(True, 60) is not None); node = con(cu)
    ghi("treo DC", len(node) == 1 and treo(node[0], "NtSuspendProcess") == 0, str(node)); t = cho(False, 90); h = suc()
    ghi("(b) treo thi mcpReady false", t is not None and h["ok"] and " s" in (h["lastError"] or ""), f"sau {t} s: {h['lastError']}")
    goi.rename(d / "goi" / "mat.mjs"); rc, o = lenh(*mo)
    ghi("(a) thieu goi: start loi, host cu chay tiep", rc != 0 and f"(PID {cu}) keeps running" in o and pid() == cu and suc()["ok"], o.strip()[-300:])
    ghi("bo treo", treo(node[0], "NtResumeProcess") == 0); t = cho(True, 60)
    ghi("(b) bo treo thi mcpReady true, van DC cu", t is not None and con(cu) == node, f"sau {t} s")
    (d / "goi" / "mat.mjs").rename(goi)
finally:
    if node: treo(node[0], "NtResumeProcess")
    rc, o = lenh("stop", "--force", "--port", str(port)); time.sleep(1); ghi("don dep", rc == 0 and not con(cu), o.strip()[-200:] if rc else "")
print("KET QUA", "DAT" if all(dat) else "HONG", len(dat))

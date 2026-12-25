#!/usr/bin/env python3
"""va-cham.py <scripts/>: hai cách một ca nhận trúng cổng của ca khác.

1. Hệ điều hành cấp lại cổng của ca `dead_port` cho máy chủ giả của ca chạy cùng lúc. Chỉ dựng khi cổng ấy
   nằm trong dải cổng tự cấp, tức khi hệ điều hành có thể làm thế thật.
2. Một lượt chạy khác trên cùng máy chỉ còn đúng cổng ấy để chọn: `closed_port` của nó không được lấy.
Dòng cuối: XANH hoặc ĐỎ <lý do>.
"""
import importlib.util, json, subprocess, sys, tempfile, threading, time
from functools import partial
from pathlib import Path

scripts = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("t", scripts / "test_dkmt.py")
t = importlib.util.module_from_spec(spec)
sys.modules["t"] = t
spec.loader.exec_module(t)
real = [sys.executable, str(scripts / "dc-router.py")]
low, high = map(int, Path("/proc/sys/net/ipv4/ip_local_port_range").read_text().split())
Server, reuse = t.ThreadingHTTPServer, []


class Reusing(Server):
    def __init__(self, address, handler):
        super().__init__((address[0], reuse.pop() if reuse else 0), handler)


t.ThreadingHTTPServer = Reusing
with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
    go, errors = Path(one) / "go", []
    held = [sys.executable, "-c", "import os,subprocess,sys,time\nwhile not os.path.exists(sys.argv[1]): time.sleep(.01)\n"
            "sys.exit(subprocess.run(sys.argv[2:]).returncode)", str(go), *real]
    dead = threading.Thread(target=partial(t.run_case, held, one, dead=True))
    dead.start()
    while not (state := list(Path(one).glob("*/.dkmt/dkmt-host-state.json"))) or not state[0].read_text():
        time.sleep(.01)
    port = json.loads(state[0].read_text())["port"]
    time.sleep(.3)
    here, relay = t.Host(pc=t.OTHER, secret=t.SECRET), t.Host(pc=t.PC)
    if low <= port <= high:
        reuse.append(port)
    third = t.Host("foreign")
    print(f"cổng của dead_port {port}, dải tự cấp {low}-{high}, máy chủ của ca kia ở {third.port}")
    go.touch()
    dead.join()  # router của dead_port đã hỏi xong cổng ấy
    try:
        t.run_case(real, two, here=here, relay=relay, third=third)
        other = [sys.executable, "-c", "import random,runpy,sys\nrandom.sample=lambda *_: [int(sys.argv[2])]\n"
                 "print(runpy.run_path(sys.argv[1])['closed_port']())", str(scripts / "test_dkmt.py"), str(port)]
        p = subprocess.run(other, capture_output=True, encoding="utf-8")
        assert "no free port" in p.stderr, f"lượt khác cũng nhận cổng {port}: {p.stdout}{p.stderr[-200:]}"
        print("XANH")
    except AssertionError as e:
        print("ĐỎ", str(e)[:200])
        sys.exit(1)

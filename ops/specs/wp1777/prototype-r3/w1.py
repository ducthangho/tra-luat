import os, sys, types, importlib.util, tempfile, subprocess, datetime
sys.path.insert(0, os.path.dirname(__file__))
from proto import dung, ma_moi, GIT
spec = importlib.util.spec_from_file_location("lp", "/tmp/claude-0/s/032647733717/scratchpad/b1777/ops/lease_publish.py")
lp = importlib.util.module_from_spec(spec); spec.loader.exec_module(lp)
d = tempfile.mkdtemp(prefix="w1-"); fx = dung(d)
w = os.path.join(d, "git-boc"); open(w, "w").write("#!/bin/sh\n" + GIT + ' "$@"\n'); os.chmod(w, 0o755)
for exe in (GIT, w):
    ma = ma_moi("W", "local"); ev = os.path.join(d, os.path.basename(exe) + ".ev.json")
    env = {"PATH": "/usr/bin:/bin", "HOME": d, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TRACE2_EVENT": ev, "GIT_TRACE2_PARENT_SID": ma}
    p = lp._fx1777_chay([exe, "-C", fx["Rgoc"], "for-each-ref", "refs/heads"], env)
    try:
        lp._fx1777_rang_buoc(ev, ma, p, "W.local"); print(os.path.basename(exe), "L_DAT")
    except lp.Chan as e:
        print(os.path.basename(exe), "L12", e.thong_diep.split(": ", 2)[-1][:80])

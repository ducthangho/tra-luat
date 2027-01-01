"""Đứng ở gốc checkout r4. Mọi kho Git thử được tạo trong thư mục tạm."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
dev = Path(__file__).resolve().parent/"head/.claude/dev"
sys.path.insert(0, str(dev))
import packet_loop_test as t

assert subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() == "86267affe370a9469a57d8204a7d7e24e35cc6cb"
os.environ.update(GIT_AUTHOR_DATE="2025-07-07T02:03:04Z", GIT_COMMITTER_DATE="2025-07-07T02:03:04Z")
for collision in (False, True):
    files = {}
    def setup(x, w, h):
        b = x["L2"]
        name = f"{b}..{b}"
        path = name + ("" if collision else ".txt") + "/report.md"
        if h is None:
            files[path] = "fixture\n"
            return
        assert t._g(w, "ls-files", "--", path) == path
        assert t._g(w, "status", "--porcelain") == ""
        assert t._g(w, "rev-parse", "HEAD") == h
        assert t._g(w, "ls-remote", "--heads", "origin", "refs/heads/master").split()[0] == b
        assert x["runs"][0]["pull_requests"][0]["base"]["sha"] == b
        print("H", h, "B=M", b, "path", path)
        for suffix in ([], ["--"]):
            p = subprocess.run(["git", "rev-list", "--ancestry-path", name, *suffix], cwd=w, capture_output=True)
            print("rev-list", suffix, p.returncode, p.stdout, p.stderr)
            assert p.returncode == (128 if collision and not suffix else 0)
            assert p.stdout == b""
    with tempfile.TemporaryDirectory() as d:
        rc, o, e = t._c1106(t.Ctx(dev/"packet_loop.py", Path(d)), them=files, doi=setup)
        print("CLI", rc, t._txt(e))
        assert rc == 0 and not t._txt(e).strip() and "ĐỦ ĐIỀU KIỆN MERGE" in t._txt(o)

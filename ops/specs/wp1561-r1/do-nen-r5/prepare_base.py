#!/usr/bin/env python3
"""Bản sao tạm ngoài src, tự dọn; chỉ git đọc nguồn, không mạng/commit/push."""
import contextlib
import hashlib
from pathlib import Path
import subprocess
import tempfile

BASE_OID = "f40e2f4885c5f3425504470fcc3355bb1be33ca4"
HASHES = {
    "ops/canh_tuoi_audit.py": "14b5bea083d239fc94fcb3dcac61d419675421eef77b639dec736e238cd5e264",
    "ops/canh_tuoi_audit_test.py": "b76093710feeeffb8f2853304980d9cc5c6870cb4a945af35cae6d74ed3f48bb",
}

def git(src, *args, check=True):
    return subprocess.run(["git", "-C", str(src), *args], check=check, capture_output=True)

@contextlib.contextmanager
def prepare(src, receipt):
    with tempfile.TemporaryDirectory(prefix="wp1561-r5-") as tmp:
        base = Path(tmp) / "base"
        assert not base.is_relative_to(src.resolve())
        subprocess.run(["git", "clone", "--quiet", "--no-hardlinks", "--no-checkout", str(src.resolve()), str(base)], check=True, capture_output=True)
        git(base, "checkout", "--quiet", "--detach", BASE_OID)
        for key, value in [("core.abbrev", "7"), ("core.autocrlf", "false"), ("core.eol", "lf")]:
            git(base, "config", key, value)
        receipt.update(base=BASE_OID, tree=git(base, "rev-parse", "HEAD^{tree}").stdout.decode().strip(), hashes={}, outside_src=True, git_directory=(base / ".git").is_dir())
        for path, expected in HASHES.items():
            actual = hashlib.sha256((base / path).read_bytes()).hexdigest()
            assert actual == expected, (path, actual)
            receipt["hashes"][path] = actual
        try:
            yield base
        finally:
            receipt["base_tracked_diff"] = git(base, "diff", "--name-only").stdout.decode()
            assert receipt["base_tracked_diff"] == ""
    receipt["temporary_copy_removed"] = not Path(tmp).exists()

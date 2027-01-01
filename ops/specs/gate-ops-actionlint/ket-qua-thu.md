# Kết quả thử bản vá r1 (`a87e129d…`)

Máy cloud Linux, 02-01-2027 giờ Việt Nam, trên `master` 9fa3d85 áp bản vá.

| # | Phép đo | Kết quả |
|---|---|---|
| A1 | `do_ops.py` (dưới đây) | mã nền: `don_ref: 179/180`, thoát 1. Có bản vá: bước cài rc 0, bước lease-publish nghỉ, `don_ref: 180/180`, thoát 0 |
| A2 | từng ca bằng `--mot-ca` | 140/140 đạt |
| A3 | `chay_tap_dot_bien` trên trọn `DOT_BIEN`, chia bốn phần | 800/800 bị giết đúng đích |
| A4 | `actionlint`, `kiem()` của sổ, `ruff check --select F` | rc 0; 46/46 bộ, 0 lạc; sạch |
| phụ | năm ca đọc workflow của `ops/lease_publish_test.py` (t24, t31, t34, t71, t255) | đạt |

```python
"""Chạy đúng các bước của job gate-ops liên quan tới actionlint, trong ca nhóm `lease` được nghỉ, PATH không có actionlint sẵn."""
import os, pathlib, shutil, subprocess, sys, tempfile, yaml
B = yaml.safe_load(open(".github/workflows/ci.yml", encoding="utf-8"))["jobs"]["gate-ops"]["steps"]
T = pathlib.Path(tempfile.mkdtemp()); (T / "bin").mkdir(); gp = T / "gp"; gp.touch()
p = []
for d in os.environ["PATH"].split(":"):
    if os.path.exists(f"{d}/actionlint"):      # giữ mọi công cụ khác của thư mục ấy
        k = T / "bin" / str(len(p)); k.mkdir(); p.append(str(k))
        for x in os.listdir(d):
            if x != "actionlint": os.symlink(f"{d}/{x}", k / x)
    else: p.append(d)
env = {k: v for k, v in os.environ.items() if k not in ("ACTIONLINT", "AL_VER")} | {"RUNNER_TEMP": str(T / "rt"), "GITHUB_PATH": str(gp), "RUNNER_OS": "Linux"}
(T / "rt").mkdir(); assert shutil.which("actionlint", path=":".join(p)) is None
rc = 0
for b in B:
    r = str(b.get("run", ""))
    if "actionlint" not in r and "don_ref_chot_test" not in r and "chay_lease_publish_test" not in r or "DUONG_NHANH" in b["name"]: continue
    if "outputs.nghi, ',lease,'" in str(b.get("if", "")): print("NGHỈ ", b["name"]); continue
    env["PATH"] = ":".join(gp.read_text().split() + p)       # như runner: GITHUB_PATH có hiệu lực từ bước sau
    k = subprocess.run(["bash", "-eo", "pipefail", "-c", r], env=env | (b.get("env") or {}), capture_output=True, text=True)
    print(f"rc={k.returncode}", b["name"], "|", [x for x in k.stdout.splitlines() if x.startswith("don_ref:")] or ""); rc = rc or k.returncode
    if k.returncode: break
shutil.rmtree(T); sys.exit(rc)
```

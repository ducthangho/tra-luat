#!/bin/bash
# Đo nền #2022 qua đường chạy thật: `agy_route.py exec` trên cây sạch, rồi liệt kê tệp bị bỏ qua mới sinh ra.
# Dùng: do_exec.sh <gốc clone sạch>   (clone phải sạch: chạy `git clean -fdx -e .git` trước)
set -u
cd "$1" || exit 2
env -u PYTHONDONTWRITEBYTECODE -u PYTHONPYCACHEPREFIX HOME="$(mktemp -d)" TL_AGY_BIN=/bin/false \
  timeout 60 python3 .claude/dev/agy_route.py exec --thu-tu sub -- -p x </dev/null >/dev/null 2>&1
echo "rc_agy_route=$?"
git status --porcelain --ignored

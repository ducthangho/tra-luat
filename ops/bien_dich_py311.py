#!/usr/bin/env python3
"""Biên dịch (không chạy) mọi tệp .py đang sống dưới `.claude/dev` và `ops` bằng ĐÚNG Python 3.11.

Job launcher Ubuntu chạy 3.11 còn CI của PR chạy 3.12, nên cú pháp chỉ có từ 3.12 lọt PR rồi làm đỏ master (#1572).
Mã thoát: 0 mọi tệp biên dịch được · 1 có tệp hỏng · 2 KHÔNG ĐO ĐƯỢC (thiếu `PY311`, sai phiên bản, git lỗi, tập tệp rỗng).
Chạy: `PY311=<đường dẫn python3.11> python -I ops/bien_dich_py311.py`; tiến trình con chạy bằng chính `PY311` làm phép đo.
Phải có `-I` ở cả hai tiến trình: thiếu nó thì `ops/re.py` hay `ops/subprocess.py` được nạp và chạy trước khi đo.
"""
import os
import re
import subprocess
import sys

VUNG = (".claude/dev/", "ops/")
BO_QUA = ("ops/acceptance/", "ops/evidence/", "ops/land/", "ops/reviews/", "ops/specs/")   # hồ sơ lưu, không ai chạy lại


def tep_can_do(root="."):
    p = subprocess.run(["git", "-C", root, "ls-files", "-z", "--", *VUNG], capture_output=True, check=True, timeout=60)
    return [x for x in p.stdout.decode("utf-8").split("\0") if x.endswith(".py") and not x.startswith(BO_QUA)]


def goi_311(env=os.environ):
    py = env.get("PY311", "")
    if not py:
        print("KHÔNG ĐO ĐƯỢC: thiếu biến PY311")
        return 2
    try:
        p = subprocess.run([py, "-I", "-B", os.path.abspath(__file__), "--con"], stdout=subprocess.PIPE, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"KHÔNG ĐO ĐƯỢC: không chạy được PY311: {type(e).__name__}")
        return 2
    ra = p.stdout.decode("utf-8", "replace")
    print(ra, end="")
    # Mã thoát một mình không chứng minh đã đo (`PY311=/bin/true` cũng rc 0): phải khớp dòng tổng kết cuối cùng.
    m = re.search(r"^bien_dich_py311: (\d+)/(\d+)\s*\Z", ra, re.M)
    if m and int(m[2]) > 0 and p.returncode == (0 if int(m[1]) == int(m[2]) else 1):
        return p.returncode
    print(f"KHÔNG ĐO ĐƯỢC: tiến trình con rc={p.returncode}, dòng tổng kết {'không khớp' if m else 'vắng mặt'}")
    return 2


def main(root=".", phien_ban=sys.version_info):
    if tuple(phien_ban[:2]) != (3, 11):
        print(f"KHÔNG ĐO ĐƯỢC: cần Python 3.11, đang chạy {phien_ban[0]}.{phien_ban[1]}")
        return 2
    try:
        ds = tep_can_do(root)
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError) as e:
        print(f"KHÔNG ĐO ĐƯỢC: git ls-files lỗi: {type(e).__name__}")
        return 2
    thieu = [v for v in VUNG if not any(x.startswith(v) for x in ds)]
    if thieu:
        print(f"KHÔNG ĐO ĐƯỢC: không có tệp .py nào dưới {thieu}")
        return 2
    hong = []
    for x in ds:
        try:
            with open(f"{root}/{x}", "rb") as f:
                compile(f.read(), x, "exec", dont_inherit=True)
        except Exception as e:   # cả RecursionError, MemoryError: một tệp hỏng không được làm mất kết quả các tệp sau
            hong.append(x)
            print(f"HỎNG {x}: {type(e).__name__}: {e}")
    print(f"bien_dich_py311: {len(ds) - len(hong)}/{len(ds)}")
    return 1 if hong else 0


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main() if sys.argv[1:] == ["--con"] else goi_311())

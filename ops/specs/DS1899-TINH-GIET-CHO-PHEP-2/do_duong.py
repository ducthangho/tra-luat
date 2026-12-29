#!/usr/bin/env python3
"""T12 của DS1899-TINH-GIET-CHO-PHEP-2. do_duong.py KHO: mọi tên tệp mà Linux cho phép, in ra bằng đúng hàm `_cung_hoa_stdout` của sản phẩm, phải được nhận ở
hai hàng có đường dẫn. Phủ mọi ký tự Unicode trừ `/` và NUL, 128 byte không phải UTF-8 (surrogateescape), và mọi chuỗi 1 tới 4 mẩu của tập khó."""
import io, itertools, os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/.claude/dev")
import packet_loop as P, packet_loop_test as T
def in_that(cau):   # đúng luồng của sản phẩm trên Linux
    cu, sys.stderr = sys.stderr, io.TextIOWrapper(io.BytesIO(), encoding="ascii", newline="\n")
    try: P._cung_hoa_stdout(); print(cau, file=sys.stderr, flush=True); return sys.stderr.buffer.getvalue()
    finally: sys.stderr = cu
K8 = "state hỏng (ValueError: deepseek sai vai, sai bộ bốn hoặc thiếu ngữ cảnh lease (ADR-0071)) — không đoán: "
def nhan(ten):
    p = Path("/t") / ten
    return (T._ds_ngoai_bang("status", 8, b"", in_that(f"{K8}{p / 'wp55.json'}"), str(p)) is None
            and T._ds_ngoai_bang("accept", 11, b"", in_that(f"biên nhận {p} không đủ điều kiện approve: ['ho-executor']"), None, [str(p)]) is None)
def ten_that(t):
    try: return os.fsdecode(os.fsencode(t)) == t   # tên mà hệ điều hành tạo ra được
    except UnicodeEncodeError: return False
kt = [c for c in map(chr, range(1, 0x110000)) if c != "/" and ten_that(c)]
khoi = ["a" + "".join(kt[i:i + 80]) for i in range(0, len(kt), 80)]
kho = ["\r", "\n", "\r\n", "\udcff", "\\udcff", "\\", ":", "'", "é", " ", ".", "<state>", "KeyError: 'x'", "(", "\u2028", "%s", "{0}"]
chuoi = ["".join(x) for n in range(1, 5) for x in itertools.product(kho, repeat=n)]
xau = [x for x in khoi + chuoi if x not in (".", "..") and not nhan(x)]
for x in xau[:20]: print("CHÊ NHẦM", ascii(x)[:200])
print(f"{len(kt)} ký tự trong {len(khoi)} tên, {len(chuoi)} chuỗi khó, chê nhầm {len(xau)}"); sys.exit(bool(xau))

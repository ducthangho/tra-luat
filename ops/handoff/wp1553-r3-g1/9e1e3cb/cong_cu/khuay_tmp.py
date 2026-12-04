"""Driver ngoài kho: KHUẤY thư mục tạm dùng chung — tạo rồi xoá liên tục các mục trực tiếp dưới /tmp trong <giây> giây (mô phỏng tiến trình khác dùng chung /tmp)."""
import os, sys, tempfile, time
het, n = time.time() + float(sys.argv[1]), 0
while time.time() < het:
    ds = [tempfile.mkdtemp(prefix="khuay_", dir="/tmp") for _ in range(40)]
    for d in ds:
        os.rmdir(d)
    n += 40
print("da tao/xoa", n, "muc")

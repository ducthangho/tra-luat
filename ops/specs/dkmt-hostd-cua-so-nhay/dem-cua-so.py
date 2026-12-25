#!/usr/bin/env python3
"""dem-cua-so.py <thư mục scripts/> <lọc ca> [đối số khác của test_dkmt.py]: chạy trên Windows.

Đếm cửa sổ console mới hiện ra trên màn hình trong lúc test_dkmt.py chạy. Phải chạy trong phiên
đang đăng nhập; đếm thêm một cửa sổ mở có chủ ý ở đầu lượt, để biết phép đếm có thấy cửa sổ thật.
"""
import ctypes, subprocess, sys, threading, time
from ctypes import wintypes as w

u = ctypes.WinDLL("user32")
GOI = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
u.GetClassNameW.argtypes = [w.HWND, w.LPWSTR, ctypes.c_int]
u.IsWindowVisible.argtypes = [w.HWND]
u.EnumWindows.argtypes = [GOI, w.LPARAM]


def cua_so():
    ra = set()

    @GOI
    def xem(h, _):
        ten = ctypes.create_unicode_buffer(100)
        u.GetClassNameW(h, ten, 100)
        if u.IsWindowVisible(h) and (ten.value == "ConsoleWindowClass" or ten.value.startswith("CASCADIA")):
            ra.add(h)
        return True
    u.EnumWindows(xem, 0)
    return ra


def dem(viec):
    cu, moi, xong = cua_so(), set(), threading.Event()

    def nhin():
        while not xong.is_set():
            moi.update(cua_so() - cu)
            time.sleep(0.005)
    t = threading.Thread(target=nhin)
    t.start()
    ra = viec()
    time.sleep(1.5)
    xong.set()
    t.join()
    return len(moi), ra


thu, _ = dem(lambda: subprocess.run(["cmd", "/c", "ping -n 2 127.0.0.1 >nul"], creationflags=subprocess.CREATE_NEW_CONSOLE))
assert thu >= 1, "phép đếm không thấy cửa sổ mở có chủ ý"
n, r = dem(lambda: subprocess.run([sys.executable, "-B", sys.argv[1] + "/test_dkmt.py", "--only", *sys.argv[2:]],
                                  capture_output=True, encoding="utf-8", errors="replace"))
print(f"doi chung {thu}; cua so moi: {n}")
print("\n".join(l[:260] for l in r.stdout.splitlines()))
print(r.stderr[-1500:], file=sys.stderr)
sys.exit(r.returncode)

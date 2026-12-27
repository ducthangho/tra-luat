import os, stat, ctypes, shutil, sys, subprocess
from ctypes import wintypes as w
def xoa(t):
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]; k.CreateFileW.restype = w.HANDLE
    k.SetFileInformationByHandle.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD]; k.CloseHandle.argtypes = [w.HANDLE]
    h = k.CreateFileW(t, 0x10000, 7, None, 3, 0x200000, None)
    if h == w.HANDLE(-1).value: raise ctypes.WinError(ctypes.get_last_error())
    try:
        if not k.SetFileInformationByHandle(h, 21, ctypes.byref(w.DWORD(0x13)), 4): raise ctypes.WinError(ctypes.get_last_error())
    finally: k.CloseHandle(h)
os.chdir(sys.argv[1]); g = "t"; os.mkdir(g)
def ro(p): open(p, "w").write("x"); os.chmod(p, stat.S_IREAD)
ro(g+"/a"); os.link(g+"/a", g+"/ngoai")
try: os.unlink(g+"/a"); print("unlink qua?!")
except PermissionError as e: print("unlink", e.winerror)
xoa(g+"/a"); print("hardlink: a con", os.path.exists(g+"/a"), "ngoai con", os.path.exists(g+"/ngoai"), "ngoai chi doc", not os.stat(g+"/ngoai").st_mode & stat.S_IWRITE)
ro(g+"/dich"); os.symlink(os.path.abspath(g+"/dich"), g+"/lk"); xoa(g+"/lk"); print("symlink: lk con", os.path.lexists(g+"/lk"), "dich con", os.path.exists(g+"/dich"), "dich chi doc", not os.stat(g+"/dich").st_mode & stat.S_IWRITE)
os.mkdir(g+"/tm"); 
for n, p in (("thu muc", g+"/tm"), ("vang", g+"/khong")):
    try: xoa(p); print(n, "XOA DUOC?!")
    except OSError as e: print(n, type(e).__name__, e.winerror)
subprocess.run(["cmd","/c","mklink","/J",os.path.abspath(g+"/jc"),os.path.abspath(g+"/tm")],capture_output=True)
try: xoa(g+"/jc"); print("junction XOA?!")
except OSError as e: print("junction", type(e).__name__, e.winerror, "con", os.path.lexists(g+"/jc"))
ro(g+"/mo"); f = open(g+"/mo")
try: xoa(g+"/mo"); print("dang mo: XOA DUOC")
except OSError as e: print("dang mo", type(e).__name__, e.winerror)
f.close()
os.rmdir(g+"/jc")
for r,ds,fs in os.walk(g):
    for f in fs: os.chmod(os.path.join(r,f), 0o600)
shutil.rmtree(g); print("don xong", not os.path.exists(g))

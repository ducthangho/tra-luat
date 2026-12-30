# Giàn đo Windows cho ops/don_rac_test.py: chỉ thay chỗ POSIX của bộ ca (gh/git giả không đuôi, utime, execv). Không chạm ops/don_rac.py.
import os, shutil, subprocess
if os.name == "nt" and os.environ.get("RIG_GIT"):
    _u, _w = os.utime, shutil.which
    def utime(p, times=None, *, follow_symlinks=True, **k):
        if not follow_symlinks and os.path.islink(p):
            return None
        return _u(p, times, **k)
    def which(cmd, *a, **k):
        return os.environ["RIG_GIT"] if cmd == "git" and not a and not k else _w(cmd, *a, **k)
    def execv(p, argv):
        r = subprocess.call([p, *argv[1:]]); os._exit(r)
    os.utime, shutil.which, os.execv = utime, which, execv

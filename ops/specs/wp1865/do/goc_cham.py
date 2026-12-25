"""Phép đo F16: tiến trình gốc của doctor thoát, nhưng Popen báo chậm D giây. In một dòng cho mỗi D."""
import importlib.util, subprocess, sys, time
tep = sys.argv[1]; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t", tep); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
goc = subprocess.Popen
def lop(D):
    class Cham(goc):
        moc = None
        def __init__(self, cmd, *a, **k):
            super().__init__(cmd, *a, **k); self.la_goc = "kiem_sub" in " ".join(map(str, cmd))
        def _an(self):
            if self.moc is None: self.moc = time.monotonic()
            return self.la_goc and time.monotonic() < self.moc + D
        def poll(self):
            r = super().poll()
            return None if r is not None and self._an() else r
        def wait(self, timeout=None):
            het = None if timeout is None else time.monotonic() + timeout
            r = super().wait(timeout)
            while self._an():
                if het is not None and time.monotonic() >= het:
                    self.returncode_that = r; raise subprocess.TimeoutExpired(self.args, timeout)
                time.sleep(.02)
            return r
    return Cham
for D in map(float, sys.argv[2:]):
    subprocess.Popen = lop(D); kq = "XANH"; t0 = time.monotonic()
    try: t.chay(t.rlagy_treo, t.NGUON)
    except BaseException as e: kq = f"DO {type(e).__name__} {getattr(e, 'args', '')!r}"[:160]
    finally: subprocess.Popen = goc
    print(f"D={D:g} {kq} {time.monotonic()-t0:.1f}s", flush=True)

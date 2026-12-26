"""python do_treo.py <tệp launcher_agy_test.py của B> <của T>: phép đo A1 của đặc tả wp1933. rc 0 khi mọi hàng đạt.
python do_treo.py --lap <tệp của T> <n>: chạy `rlagy_treo` nguyên bản n lượt; rc 0 khi cả n lượt xanh và không in dòng nào.
Mỗi hàng chạy ca `rlagy_treo` thật trong một tiến trình riêng. Số D: tiến trình gốc của doctor đã thoát nhưng Popen báo chậm D giây.
`con`: cấy đột biến sẵn có nhắm chốt `don` (chỉ giết gốc) vào launcher.py, gốc không bị làm chậm."""
import contextlib, importlib.util, io, json, re, subprocess, sys, time
sys.dont_write_bytecode = True
DONG = r"rlagy_treo/(?:sub|json|cong): con da don=(True|False) goc da thoat=(True|False) PID goc=\d+ PID con=\[\d+(?:, \d+)*\]"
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
                if het is not None and time.monotonic() >= het: raise subprocess.TimeoutExpired(self.args, timeout)
                time.sleep(.02)
            return r
    return Cham
def mot(tep, che_do):
    sp = importlib.util.spec_from_file_location("t", tep); t = importlib.util.module_from_spec(sp); sp.loader.exec_module(t); nguon = t.NGUON
    if che_do == "con":
        (cu, moi), = [x[:2] for x in t.DOT_BIEN if x[2] is t.rlagy_treo and x[3] == "don"]
        assert nguon.count(cu) == 1; nguon = nguon.replace(cu, moi)
    else: subprocess.Popen = lop(float(che_do))
    loi, kq, t0 = io.StringIO(), "XANH", time.monotonic()
    try:
        with contextlib.redirect_stderr(loi): t.chay(t.rlagy_treo, nguon)
    except BaseException as e: kq = "DON" if type(e).__name__ == "TinHieuChotCa" and tuple(e.args) == ("rlagy_treo", "don") else "KHAC " + type(e).__name__
    print("KQ" + json.dumps([kq, round(time.monotonic() - t0, 1), [x for x in loi.getvalue().splitlines() if "rlagy_treo" in x]]))
if __name__ == "__main__" and sys.argv[1] == "--mot": mot(*sys.argv[2:]); sys.exit()
def chay(tep, cd):
    p = subprocess.run([sys.executable, "-B", __file__, "--mot", tep, cd], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    m = re.search(r"^KQ(.*)$", p.stdout, re.M); return json.loads(m[1]) if m else ["HONG " + p.stderr[-200:], -1, []]
if sys.argv[1] == "--lap":
    n = int(sys.argv[3]); xanh = 0
    for i in range(n): r = chay(sys.argv[2], "0"); xanh += r[0] == "XANH" and r[2] == []; print(i + 1, *r, flush=True)
    print(f"LAP {xanh}/{n}"); sys.exit(0 if xanh == n > 0 else 1)
B, T = sys.argv[1:3]
# Mỗi hàng: tên, tệp, chế độ, các kết quả chấp nhận, [con da don, goc da thoat] của ĐÚNG MỘT dòng chẩn đoán (None = không dòng nào).
# B ở D=0 trên Windows được phép đỏ ở `don`: đó chính là F16.
GOC, DO = ["True", "False"], ("DON", "KHAC TimeoutExpired")
HANG = [("B", B, "0", ("XANH", "DON") if sys.platform == "win32" else ("XANH",), None), ("B", B, "5", ("DON",), None), ("T", T, "0", ("XANH",), None),
        ("T", T, "5", ("XANH",), None), ("T", T, "9", ("XANH",), None), ("T", T, "13", ("DON",), GOC), ("T", T, "60", DO, GOC), ("T", T, "con", ("DON",), ["False", "True"])]
dat, giay = 0, {}
for ten, tep, cd, mong, dong in HANG:
    kq, g, ra = chay(tep, cd); khop = [re.fullmatch(DONG, x) for x in ra]; giay[ten, cd] = g
    ok = kq in mong and (ra == [] if dong is None else len(ra) == 1 and khop[0] is not None and list(khop[0].groups()) == dong)
    dat += ok; print(f"{'DAT' if ok else 'TRUOT'} {ten} {cd}: {kq} {g}s {ra}", flush=True)
hieu = giay["T", "9"] - giay["T", "0"]; ok = giay["T", "0"] >= 0 and hieu >= 18   # 3 kiểu, chờ có hạn: chênh khoảng 27 giây; ngủ cứng 8 giây: khoảng 9
dat += ok; print(f"{'DAT' if ok else 'TRUOT'} chenh thoi gian D=9 so voi D=0: {hieu:.1f}s"); print(f"DO_TREO {dat}/{len(HANG) + 1}"); sys.exit(0 if dat == len(HANG) + 1 else 1)

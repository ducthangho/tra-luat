"""python do_t56.py <gốc checkout B, hay dấu -> <gốc checkout T>: phép đo A1 của đặc tả wp1951. rc 0 khi mọi hàng đạt. Dấu - thì chỉ chấm tám hàng của T. Mỗi hàng chạy ca t56 thật trong tiến trình riêng.
Cách ép: `thuong` không ép; `khoi_dong` launcher khởi động trễ 6 giây; `truoc_bam` launcher trễ 2 giây giữa lúc ghi run.json và lúc băm lại prompt;
`loi_that` launcher mang đột biến ban_chup_trao_duong_dan_goc, lấy từ chính bảng DOT_BIEN của T (B chưa có mục ấy nên dùng cặp chép sẵn); `loi_that_muon` như thế, và ca bị giữ 4 giây ngay trước khi tệp prompt bị ghi lần hai;
`con_het_han` như `loi_that_muon`, và đồng hồ của con chạy nhanh gấp 100, và ca bị giữ tới khi con đã thoát (tối đa 60 giây); `chet_som` launcher thoát ngay rc 7;
`treo` launcher treo, đồng hồ của ca chạy nhanh gấp 40.
Lần ghi tệp prompt bắt bằng audit hook `open`, đủ cho lệnh ghi của B và của bản vá đã ghim."""
import concurrent.futures, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time, types
from pathlib import Path
sys.dont_write_bytecode = True
CA = "t56_prompt_doi_sau_khi_kiem_KHONG_toi_duoc_con"
SITE = '''import os, sys, time, pathlib
if any(str(a).endswith("launcher.py") for a in getattr(sys, "orig_argv", [])) and "run" in getattr(sys, "orig_argv", []):
    ep = os.environ.get("DO_T56_EP")
    if ep == "khoi_dong": time.sleep(6)
    if ep == "treo": time.sleep(300)
    if ep == "chet_som": os._exit(7)
    if ep == "truoc_bam":
        goc = pathlib.Path.read_bytes
        def doc(self):
            if self.name == "nhiem_vu.txt" and list(self.parent.glob("runs/*/run.json")): time.sleep(2)
            return goc(self)
        pathlib.Path.read_bytes = doc
elif os.environ.get("DO_T56_EP") == "con_het_han" and "-c" in getattr(sys, "orig_argv", []):
    import atexit; atexit.register(pathlib.Path(os.environ["DO_T56_DAU"]).touch)
    def nhanh(g, g0): return lambda: g0 + (g() - g0) * 100
    for ten in ("monotonic", "time", "perf_counter"): setattr(time, ten, nhanh(getattr(time, ten), getattr(time, ten)()))
'''
def mot(goc, ep):
    dev = Path(goc).resolve() / ".claude" / "dev"; tam = Path(tempfile.mkdtemp(prefix="do_t56_"))
    try:
        (tam / "site").mkdir(); (tam / "site" / "sitecustomize.py").write_text(SITE, encoding="utf-8")
        os.environ.update(PYTHONPATH=str(tam / "site"), DO_T56_EP=ep, DO_T56_DAU=str(tam / "con-da-thoat"), PYTHONDONTWRITEBYTECODE="1")
        sys.path.insert(0, str(dev)); sp = importlib.util.spec_from_file_location("lt", dev / "launcher_test.py"); t = importlib.util.module_from_spec(sp); sys.modules["lt"] = t; sp.loader.exec_module(t)
        if ep.startswith(("loi_that", "con_het_han")):
            shutil.copytree(dev, tam / "dev", ignore=shutil.ignore_patterns("__pycache__")); f = tam / "dev" / "launcher.py"; s = f.read_text(encoding="utf-8")
            san = ('lenh_con = [x.replace("{PROMPT_FILE}", str(ban_chup)) for x in lenh_con]', 'lenh_con = [x.replace("{PROMPT_FILE}", str(a.prompt_file)) for x in lenh_con]')
            cu, moi = next((x[1] for x in t.DOT_BIEN if x[0] == "ban_chup_trao_duong_dan_goc"), san); assert s.count(cu) == 1; f.write_text(s.replace(cu, moi), encoding="utf-8"); t.LAUNCHER_DANG_DUNG = f
        that = time.time; t.time = types.SimpleNamespace(**{k: getattr(time, k) for k in dir(time) if not k.startswith("_")})
        if ep == "treo": g0 = time.monotonic(); t.time.monotonic = lambda: g0 + (time.monotonic() - g0) * 40; t.time.sleep = lambda x: time.sleep(.05)
        ghi = []
        def nghe(sk, a):
            if sk == "open" and isinstance(a[0], (str, os.PathLike)) and Path(a[0]).name == "nhiem_vu.txt" and a[2] & (os.O_WRONLY | os.O_RDWR):
                ghi.append(1)
                if len(ghi) == 2 and ep == "loi_that_muon": time.sleep(4)
                if len(ghi) == 2 and ep == "con_het_han":
                    for _ in range(600):
                        if (tam / "con-da-thoat").exists(): break
                        time.sleep(.1)
        sys.addaudithook(nghe); b = that()
        try: getattr(t, CA)(); kq = "XANH"
        except BaseException as e: kq = f"{type(e).__name__}: {e}"
        print("KQ" + json.dumps([kq, len(ghi) == 2, round(that() - b, 1)]))
    finally: shutil.rmtree(tam, ignore_errors=True)
if sys.argv[1] == "--mot": mot(*sys.argv[2:]); sys.exit()
B, T = sys.argv[1:3]; KHONG, DOI, CHUA = r"TinHieuChotCa: con khong chay", r"TinHieuChotCa: con doc phai ban DA DOI: 'KE TAN CONG DA DOI'", r"RuntimeError: dieu kien dung: launcher chua chup prompt, "
CHAM = "|" + KHONG   # ca của B chỉ đúng trong một khe thời gian: máy chậm thì nó đỏ `con khong chay`, đúng lỗi đang chữa
# tệp, cách ép, kết quả mong, ca có đổi tệp prompt không
HANG = [(B, "thuong", "XANH" + CHAM, True), (B, "khoi_dong", KHONG, True), (B, "truoc_bam", KHONG, True), (B, "loi_that", DOI + CHAM, True), (B, "loi_that_muon", "XANH" + CHAM, True),
        (T, "thuong", "XANH", True), (T, "khoi_dong", "XANH", True), (T, "truoc_bam", "XANH", True), (T, "loi_that", DOI, True), (T, "loi_that_muon", DOI, True),
        (T, "con_het_han", KHONG, True), (T, "chet_som", CHUA + "rc=7", False), (T, "treo", CHUA + "rc=None", False)]
HANG = [h for h in HANG if h[0] != "-"]
def hang(x):
    goc, ep, mong, doi = x; p = subprocess.run([sys.executable, "-B", __file__, "--mot", goc, ep], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=400)
    m = re.search(r"^KQ(.*)$", p.stdout, re.M); kq = json.loads(m[1]) if m else ["HONG " + p.stderr[-300:], None, -1]
    ok = re.fullmatch(mong, kq[0]) is not None and kq[1] is doi; print(f"{'DAT' if ok else 'TRUOT'} {'B' if goc == B else 'T'} {ep}: {kq}", flush=True); return ok
with concurrent.futures.ThreadPoolExecutor(1 if sys.platform == "win32" else 3) as x: dat = sum(x.map(hang, HANG))
print(f"DO_T56 {dat}/{len(HANG)}"); sys.exit(0 if dat == len(HANG) else 1)

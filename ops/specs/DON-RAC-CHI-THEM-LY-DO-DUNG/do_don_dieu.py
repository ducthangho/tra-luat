"""do_don_dieu.py OPS MA_NEN [REGEX_CA] [KET_QUA.json]: mỗi lần một ca của bộ test gọi công cụ, chạy ĐÚNG lời gọi ấy (áp dụng thật thì áp dụng
thật) bằng cả hai bản, mỗi bản trên một ảnh chụp giống nhau của thư mục ca, rồi so VIỆC ĐÃ XẢY RA (đọc trạng thái trước và sau) cùng biên nhận:
  giong    mã thoát, biên nhận và việc đã xảy ra đều như nhau
  dung_som bản thử dừng (rc 2 hay 3, không biên nhận) và những gì nó đã xoá, đóng, thêm đều nằm trong những gì nền làm; chỉ được ở DUOC_DUNG
  còn lại  VI PHẠM
Ca hỏng ở bất cứ đâu là KHÔNG ĐO ĐƯỢC. Thoát 0: đạt · 3: có vi phạm · 4: có chỗ không đo được, hay chưa có lượt nào thật sự xoá gì."""
import json, os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.abspath(sys.argv[1])); import don_rac_test as T
MOI, NEN, goc = T.MA["don_rac"], T.Path(sys.argv[2]).resolve(), T.Kho.chay
DUOC_DUNG = {"r2162" + x for x in "abcdefgh"}
khoa, tl, dem = threading.Lock(), threading.local(), dict(giong=0, dung_som=0, luot_ap_dung=0, viec_xoa=0)
vi_pham, khong_do, phu = [], [], {}
# Giờ commit cố định cho cả lần đo: commit mà giàn thử tạo giữa lượt (ca đua) có cùng SHA ở hai bản
os.environ["GIT_AUTHOR_DATE"] = os.environ["GIT_COMMITTER_DATE"] = f"@{int(time.time())} +0000"
SACH = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

CHO = lambda x: re.sub(r"\.don-rac-cho-\d{8}T\d{6}Z-(?!0123abcd)[0-9a-f]{8}", ".don-rac-cho-*", x)     # tên chờ công cụ vừa đặt có giờ và mã ngẫu nhiên


class MaTheoLuong(dict):
    def __getitem__(self, k):
        return getattr(tl, "ma", MOI) if k == "don_rac" else super().__getitem__(k)


T.MA = MaTheoLuong(T.MA)


def trang_thai(k):
    """Tập mọi thứ một lượt có thể xoá, đóng hay thêm: đường dẫn (không vào trong .git, gương, tệp của giàn thử), ref của máy chủ và của từng kho, PR, Issue."""
    s, bo = set(), {"guong", k.mc.name, k.st_p.name, "bin"}
    def ref(d, ten):
        r = subprocess.run(["git", f"--git-dir={d}", "for-each-ref", "--format=%(refname) %(objectname)"], capture_output=True, text=True, encoding="utf-8", errors="surrogateescape", env=SACH)
        s.update(("ref", ten, x) for x in (r.stdout.splitlines() if r.returncode == 0 else [f"khong doc duoc {r.returncode}"]))
    ref(k.mc, "may_chu")
    ngoai = [k.t] if (k.t / ".git").exists() else []
    for d, ds, tep in os.walk(k.t):
        p = T.Path(d); r = p.relative_to(k.t)
        if p == k.t: ds[:], tep = [x for x in ds if x not in bo], [x for x in tep if x not in bo and not x.startswith("bn")]
        if ".git" in ds or ".git" in tep: ngoai.append(p) if p != k.t else None
        ds[:] = [x for x in ds if x != ".git"]
        s.update(("tep", re.sub(r"^sao_luu/\d{8}T\d{6}Z-[0-9a-f]{8}(?=/|$)", lambda m: m[0] if m[0].startswith("sao_luu/2020") else "sao_luu/*", CHO((r / x).as_posix()))) for x in [*ds, *tep])
    for p in ngoai: ref(p / ".git", CHO(p.relative_to(k.t).as_posix()))
    d = json.loads(k.st_p.read_text())
    s.update(("gh", loai, n, v.get("state")) for loai in ("pulls", "issues") for n, v in d[loai].items())
    return s


def dung_lai(k, anh):
    for x in k.t.iterdir(): x.unlink() if x.is_symlink() or not x.is_dir() else shutil.rmtree(x)
    shutil.copytree(anh, k.t, symlinks=True, dirs_exist_ok=True); k.doc()


def lam(k, a, kw, ma, anh, truoc):
    tl.ma = ma
    try:
        rc, d, e = goc(k, *a, **{**kw, "rc_mong": None, "cho_sap": True})
        sau = trang_thai(k)
        return rc, d and [(m["loai"], CHO(m["dich"]), m["trang_thai"], m["ma"]) for m in d["muc"]], truoc - sau, sau - truoc, e[-200:]
    finally:
        tl.ma = MOI; dung_lai(k, anh)


def chay(k, *a, **kw):
    tl.so += 1
    with tempfile.TemporaryDirectory(prefix="don_dieu_") as tam:
        anh = T.Path(tam, "a"); shutil.copytree(k.t, anh, symlinks=True); truoc = trang_thai(k)
        m, n = lam(k, a, kw, MOI, anh, truoc), lam(k, a, kw, NEN, anh, truoc)
    if m[:4] == n[:4]: o = "giong"
    elif m[0] in (2, 3) and m[1] is None and m[2] <= n[2] and m[3] <= n[3] and tl.ca[:6] in DUOC_DUNG: o = "dung_som"
    else: o = "vi_pham"
    with khoa:
        phu.setdefault(tl.ca, []).append(o)
        if o == "vi_pham": vi_pham.append((f"{tl.ca}#{tl.so}", m[0], n[0], sorted(map(ascii, m[2] - n[2]))[:5], sorted(map(ascii, m[3] - n[3]))[:5], m[4]))
        else: dem[o] += 1
        dem["luot_ap_dung"] += bool(kw.get("ap")); dem["viec_xoa"] += len(n[2])
    return goc(k, *a, **kw)


T.Kho.chay = chay


def ca(t):
    tl.ca, tl.so = t, 0
    try: T.CA[t]()
    except BaseException as e:
        with khoa: khong_do.append((t, tl.so, f"{type(e).__name__}: {e}"[:200]))


if len(sys.argv) > 4 and sys.argv[3] == "--con":      # tiến trình con: đúng một ca
    ca(sys.argv[4])
    print("KQ=" + json.dumps([dem, vi_pham, khong_do, phu]))
    sys.exit(0)


def con(t):
    """Mỗi ca một tiến trình: có ca tạm thay hàm của `os`, `shutil` trong tiến trình của nó."""
    r = subprocess.run([sys.executable, "-B", __file__, sys.argv[1], sys.argv[2], "--con", t], capture_output=True, text=True, encoding="utf-8", errors="replace")
    kq = [x for x in r.stdout.splitlines() if x.startswith("KQ=")]
    return json.loads(kq[-1][3:]) if r.returncode == 0 and kq else [{}, [], [[t, 0, f"tien trinh con rc={r.returncode}: {r.stderr[-200:]}"]], {}]


ds = [t for t in T.CA if re.search(sys.argv[3] if len(sys.argv) > 3 else "", t)]
with ThreadPoolExecutor(5) as ex:
    for d, v, kd, ph in ex.map(con, ds):
        for x in d: dem[x] += d[x]
        vi_pham += v; khong_do += kd; phu.update(ph)
rc = 3 if vi_pham else 4 if khong_do or not dem["viec_xoa"] else 0
print(json.dumps({"rc": rc, "ca": len(ds), "ca_co_goi": len(phu), **dem, "vi_pham": vi_pham, "khong_do_duoc": khong_do}, ensure_ascii=False))
if len(sys.argv) > 4: T.Path(sys.argv[4]).write_text(json.dumps(phu, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
sys.exit(rc)

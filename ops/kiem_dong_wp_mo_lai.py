#!/usr/bin/env python3
"""kiem-dong-wp-gate-b (#1911) — phần quyết định và phần ghi của workflow `ops-kiem-dong-wp`. Đặc tả: ops/specs/kiem-dong-wp-gate-b-r3.md
(sha256 888a2174…4772); B… trong chú thích là số mục của nó. Cưỡng chế ADR-0060 M11 cho packet thuộc phạm vi ADR-0062 N1.
  thu   đọc Issue vừa đóng, tìm lease, gọi bộ thu; ghi tóm tắt và GITHUB_OUTPUT (can_ghi, viec); không ghi gì lên GitHub
  ghi   nhận VIEC của `thu`, mở lại Issue và đăng một comment; không cần PyYAML
Mã thoát: 0 xong · 1 đỏ (không đo được, chạm trần, hay chính B hỏng) · 2 đầu vào sai. Chỉ chạy trong GitHub Actions."""
import base64, http.client, json, os, re, shlex, subprocess, sys, tempfile, time, unicodedata, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kiem_dong_wp_gate as G  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BO_THU = "ops/kiem_dong_wp_gate.py"  # tính từ ROOT
KHO, CHU_KHO, BOT = "ducthangho/tra-luat", "ducthangho", "github-actions[bot]"
GOC_API, WEB = "https://api.github.com", f"https://github.com/{KHO}"
URL_ISSUE_API = f"https://api.github.com/repos/{KHO}/issues/"  # so với `issue_url` mà GitHub trả
MOC_ADR0062 = "2026-11-04T08:36:24Z"  # B3; bằng ADR0062_TIME của packet_loop.py
SO_LAN, HET_GIO_MANG, TRAN_TRANG = 3, 30, 100
CHO_LUOT, HAN_BAT_DAU, HAN_LAY, HAN_QUYET = 20, 480, 180, 420  # B4, giây
TRAN_MO_LAI, TRAN_THIEU = 3, 20
BO_THU_HONG = "bo_thu_hong"
DO_LAI = ("ref_lech", "git_loi", "cong_khong_do_duoc")
QUYET_CUA = {  # 19 mã lý do của bộ thu và mã của chính B ⇒ quyết định
    **dict.fromkeys(("cong_do", "dieu_kien_merge_sai", "spec_hash_lech", "spec_ref_sai"), "DO"),
    **dict.fromkeys(("cong_khong_do_duoc", "cong_khong_ro", "cong_qua_gio", "git_loi", "kho_nong", "khoi_hong", "khong_co_m8", "khong_doc_duoc_dac_ta",
                     "khong_thay_lease", "la_pr", "lease_hong", "lease_mo_ho", "loi_bat_ngo", "readback_hong", "ref_lech", BO_THU_HONG), "KHONG_DO_DUOC")}
HUONG_DAN = {ma: chu for ds, chu in (  # B8: câu "làm tiếp" của từng mã, bốn nhóm
    (("cong_do",), "bổ sung từng mốc thiếu nêu ở trên, rồi đóng lại Issue."),
    (("khong_co_m8", "khoi_hong"), "đăng một bản ghi hoàn tất mới đúng khuôn ADR-0060 M8, rồi đóng lại Issue. Nếu PR vừa tự đóng Issue này bằng từ "
     "khoá trong mô tả thì làm nốt các bước sau merge đã."),
    (("khong_thay_lease", "lease_hong", "lease_mo_ho", "spec_ref_sai", "spec_hash_lech", "khong_doc_duoc_dac_ta", "dieu_kien_merge_sai"),
     f"chạy tay `{BO_THU}` với `--lease` trỏ đúng lease cuối và dán kết quả vào Issue; không chữa được nữa thì chủ kho đăng dòng miễn dưới đây."),
    (("cong_khong_do_duoc", "cong_khong_ro", "cong_qua_gio", "git_loi", "kho_nong", "la_pr", "loi_bat_ngo", "readback_hong", "ref_lech", BO_THU_HONG),
     "đây là lỗi đo, chưa phải thiếu điều kiện: đóng lại Issue để đo lại; lặp lại thì mở một Issue lỗi cho workflow này.")) for ma in ds}
KHOA_VIEC = ("schema", "issue", "closed_at", "nguoi_dong", "quyet_dinh", "ma", "thieu", "thieu_con", "lease_id", "merge_commit", "m8_url")
SCHEMA_VIEC = "kiem_dong_wp_viec.v1"
CHO_PHEP = set(".,:;()=/+-_#%—… ")
_GIO = r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2})(?:\.[0-9]{1,9})?(?:Z|\+00:00)"
_MIEN = r"mien_buoc: #([1-9][0-9]{0,8}) mo_lai_wp — (\S.*)"

class DauVaoSai(Exception):
    """Env hay VIEC sai: mã 2, không lời gọi mạng, không ghi tệp nào."""

class Hong(Exception):
    """Một phép đọc GitHub không dùng được; thông điệp là hằng, mã HTTP hay tên lớp."""

class KetLuan(Exception):
    """Điểm dừng của một lượt: chữ kết luận, mã thoát, mã lý do, chữ thêm cho tóm tắt, và `viec` (khác rỗng là phải ghi thật)."""
    def __init__(self, chu, thoat, ma="", them="", viec=""):
        super().__init__(chu)
        self.chu, self.thoat, self.ma, self.them, self.viec = chu, thoat, ma, them, viec

# ---------------------------------------------------------------- B8, B9: khử, log, tệp của runner
def khu(s):
    s = unicodedata.normalize("NFC", s)
    s = "".join(" " if c.isspace() else c if c in CHO_PHEP or unicodedata.category(c)[0] in "LMN" else "?" for c in s)
    s = re.sub(r"/(blob|tree)(?=/)", r"/\1 ", s)
    s = re.sub(r"(?i)skip-checks", lambda m: m[0].replace("-", " "), s)
    return s[:300]

def _env(ten):
    return os.environ.get(ten, "")

def log(s):
    print("kdwg: " + khu(s), flush=True)

def _noi(tep, chu):
    with open(tep, "a", encoding="utf-8", newline="\n") as f:  # LF trên mọi nền
        f.write(chu)

# ---------------------------------------------------------------- B2: env, mạng, Issue
class Phien:
    """Env đã kiểm và mọi lời gọi mạng của một lượt. `so` là Issue duy nhất mà lượt này được ghi."""
    def __init__(self):
        self.token, so = _env("GH_TOKEN").strip(), _env("SO_ISSUE")
        ve = {"GITHUB_ACTIONS": _env("GITHUB_ACTIONS") == "true", "GITHUB_REPOSITORY": _env("GITHUB_REPOSITORY") == KHO,
              "GH_TOKEN": self.token != "" and not re.search(r"[\r\n]", self.token), "SO_ISSUE": re.fullmatch(r"[1-9][0-9]{0,8}", so)}
        if sai := [k for k, dung in ve.items() if not dung]:
            raise DauVaoSai(", ".join(sai))  # chỉ tên biến
        self.so = int(so)
        self.goc = f"/repos/{KHO}/issues/{self.so}"

    def _gui(self, pt, duong, than=None):
        """Một lời gọi, không theo chuyển hướng. Trả (mã, có đầu của GitHub hay không, byte)."""
        dau = {"Accept": "application/vnd.github+json", "User-Agent": "kiem-dong-wp", "Authorization": f"Bearer {self.token}"}
        if than is not None:
            dau["Content-Type"] = "application/json"
        try:
            with urllib.request.build_opener(G._KhongChuyenHuong).open(
                    urllib.request.Request(GOC_API + duong, than, dau, method=pt), timeout=HET_GIO_MANG) as r:
                return r.status, "X-GitHub-Request-Id" in r.headers, r.read()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, "X-GitHub-Request-Id" in e.headers, b""

    def lay(self, duong):
        """Luật GET của B2; mọi cách hỏng đều ném `Hong`."""
        for lan in range(1, SO_LAN + 1):
            try:
                ma, github, b = self._gui("GET", duong)
            except (OSError, http.client.HTTPException) as e:
                if lan < SO_LAN and (isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError)):
                    continue
                raise Hong(type(e).__name__) from None
            if not 500 <= ma <= 599:
                break
        if ma != 200:
            raise Hong(f"HTTP {ma}")
        if not github:
            raise Hong("phản hồi không phải của GitHub")
        try:
            return G.doc_json(b)
        except ValueError:
            raise Hong("thân không phải JSON nghiêm") from None

    def goi_ghi(self, pt, duong, than):
        """B7: chỗ duy nhất gửi phương thức khác GET; chỉ nhận hai cặp dựng từ số Issue của lượt."""
        mo_lai = (pt, duong, than) == ("PATCH", self.goc, {"state": "open"})
        dang = (pt, duong, list(than)) == ("POST", self.goc + "/comments", ["body"]) and type(than["body"]) is str
        if not (mo_lai or dang):
            raise ValueError("ngoài hai đường ghi")
        return self._gui(pt, duong, json.dumps(than).encode("ascii"))

    def doc_issue(self):
        """GET Issue, đủ mọi vế của B2; sai vế nào cũng dừng ở mã 1."""
        try:
            i = self.lay(self.goc)
        except Hong as e:
            raise KetLuan("khong_doc_duoc_issue", 1, them=str(e)) from None
        if not (isinstance(i, dict) and type(i.get("number")) is int and i["number"] == self.so
                and "pull_request" not in i
                and i.get("html_url") == f"{WEB}/issues/{self.so}"
                and i.get("state") in ("open", "closed")
                and (i.get("state") != "closed" or G._ngay(i.get("closed_at")))):
            raise KetLuan("khong_doc_duoc_issue", 1, them="phản hồi sai một vế của B2")
        return i

# ---------------------------------------------------------------- B3: Issue này có phải packet áp ADR-0060
def _fetch():
    G.git(ROOT, *shlex.split(G.CHUA_REF)[1:])  # đúng hai refspec, hạn HET_GIO_GIT mỗi lần

def _gio(v):
    """Giờ UTC cắt về giây, None khi không đọc được."""
    m = re.fullmatch(_GIO, v) if type(v) is str else None
    return m[1] + "Z" if m and G._ngay(m[1] + "Z") else None

def la_packet(so):
    """Trở về khi là packet áp ADR-0060, không thì ném kết luận. Xét các hàng của B3 theo thứ tự."""
    for lan in range(SO_LAN):
        if lan:
            time.sleep(CHO_LUOT)
        try:
            _fetch()
            b = G.git(ROOT, "for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin", "refs/tags/luu-tru")[1]
            cap = [x.split(" ", 1) for x in b.decode("utf-8", "surrogateescape").split("\n") if x]
            tep = G._quet(ROOT, {ref: oid for oid, ref in cap if ref != "refs/remotes/origin/HEAD"})[1]
            break
        except G.KhongDoDuoc as e:
            log(f"quét lease lần {lan + 1} hỏng: {e.ma}: {e.ly_do}")
    else:
        raise KetLuan("khong_quet_duoc", 1)
    ai = [G._cua_ai(b, so) for b in tep.values()]
    hong = sum(loai == "hong" for loai, _ in ai)
    cua = [(d.get("role", "executor"), d) for loai, d in ai if loai == "N"]
    V, L = [d for r, d in cua if r in G.VAI], [d for r, d in cua if r not in G.VAI + G.VAI_BO]
    if not V:
        if L or hong:
            raise KetLuan("nghi_packet", 1)
        raise KetLuan("khong_phai_packet", 0)
    gio = [_gio(d[k]) for d in V for k in ("leased_at_utc", "lease_expires_at_utc") if k in d]
    if any(g and g >= MOC_ADR0062 for g in gio):
        return
    if not gio or None in gio:
        raise KetLuan("khong_ro_moc", 1)
    if L:
        raise KetLuan("nghi_packet", 1)
    raise KetLuan("khong_ap", 0, them=f"bỏ qua {hong} blob lease hỏng" if hong else "")  # B3 hàng 6: cố ý không xét `hong`

# ---------------------------------------------------------------- B4: gọi bộ thu
def _kd(ma):
    return dict(quyet_dinh="KHONG_DO_DUOC", ma_ly_do=ma, thieu=[], lease_id=None, merge_commit=None, m8_url=None)

def _bo_thu(han, *co):
    """(rc, stdout) của một lần gọi bộ thu; không chạy được hay quá hạn ⇒ rc None."""
    with tempfile.TemporaryFile() as ra, tempfile.TemporaryFile() as loi:
        try:
            rc = G._chay([sys.executable, "-B", BO_THU, *co], han, ra, loi, cwd=ROOT)
        except (OSError, subprocess.SubprocessError) as e:
            log(f"bộ thu không xong: {type(e).__name__}")
            rc = None
        ra.seek(0), loi.seek(0)
        for d in loi.read().decode("utf-8", "replace").splitlines()[-20:]:
            log(d)
        return rc, ra.read()

def doc_ket_qua(rc, b, so):
    """JSON của chế độ quyết định khi đúng khuôn B4, không thì None. Không tin mã thoát một mình."""
    try:
        j = G.doc_json(b) if len(b.splitlines()) == 1 else None
    except ValueError:
        j = None
    if not isinstance(j, dict) or set(j) != set(G.KHOA_RA):
        return None
    qd, ma = j["quyet_dinh"], j["ma_ly_do"]
    dung = (j["schema"] == "kiem_dong_wp_gate.v1"
            and type(j["issue"]) is int and j["issue"] == so
            and type(qd) is str and G.MA_THOAT.get(qd) == rc
            and (ma is None if qd == "DAT" else type(ma) is str and ma != BO_THU_HONG and ma in QUYET_CUA and QUYET_CUA[ma] == qd)
            and type(j["thieu"]) is list and all(type(x) is str for x in j["thieu"])
            and all(j[k] is None or type(j[k]) is str for k in ("lease_id", "merge_commit", "m8_url")))
    return j if dung else None

def mot_luot(so, d):
    """Một lượt đo vào <dir> `d`: (kết quả, có đo lại không, <dir>, hay None khi lượt ấy không lấy được readback)."""
    try:
        _fetch()
    except G.KhongDoDuoc:
        return _kd("git_loi"), True, None
    rc, ra = _bo_thu(HAN_LAY, "--lay", "--issue", str(so), "--readback", d)
    if rc == 10 and not ra:
        return _kd("readback_hong"), True, None
    if rc != 0 or ra:
        return _kd(BO_THU_HONG), False, None
    rc, ra = _bo_thu(HAN_QUYET, "--issue", str(so), "--readback", d, "--root", ROOT)
    kq = doc_ket_qua(rc, ra, so) or _kd(BO_THU_HONG)
    return kq, kq["ma_ly_do"] in DO_LAI, d

def do_bo_thu(so, t0, td):
    """Tối đa SO_LAN lượt đo. Trả (kết quả, <dir>) của lượt cuối cùng đã chạy: một lượt, một ảnh."""
    kq, d = _kd("git_loi"), None
    for lan in range(SO_LAN):
        if lan:
            time.sleep(CHO_LUOT)
        if time.monotonic() - t0 > HAN_BAT_DAU:
            break
        kq, lai, d = mot_luot(so, os.path.join(td, f"luot{lan}"))
        log(f"lượt đo {lan + 1}: {kq['quyet_dinh']} {kq['ma_ly_do'] or ''}")
        if not lai:
            break
    return kq, d

# ---------------------------------------------------------------- B5: hủy và miễn
def co_mien(cm, so):
    """Có dòng `mien_buoc: #N mo_lai_wp — <lý do>` của chủ kho, ngoài rào và comment HTML, không chữ đứng trước ở thân gốc."""
    for c in cm:
        if c["user"]["login"] != CHU_KHO:
            continue
        che, goc, vt = G.khoi_rao(c["body"])[0], c["body"].replace("\r\n", "\n"), 0
        for d in che.splitlines(keepends=True):
            dau, vt = vt, vt + len(d)
            m = re.fullmatch(_MIEN, d.strip())
            if not m or int(m[1]) != so:
                continue
            if re.fullmatch(r"<[^<>]*>", m[2]):  # chữ giữ chỗ chép từ mẫu
                continue
            if goc[dau:dau + len(d) - len(d.lstrip())].strip():
                continue
            return True
    return False

def huy_hay_mien(d, so):
    """"huy", "mien" hay None, đọc từ <dir> của lượt đo cuối; không đọc được thì không hủy, không miễn."""
    if d is None:
        return None
    try:
        cm = G.doc_readback(d, so)
    except G.KhongDoDuoc:
        return None
    with open(os.path.join(d, "issue.json"), "rb") as f:
        i = G.doc_json(f.read())
    nguoi = i.get("closed_by")
    if (i.get("state_reason") in ("not_planned", "duplicate") and isinstance(nguoi, dict) and nguoi.get("login") == CHU_KHO
            and not any(G._khoi_m8(nd)[0] for _, _, nd, _ in G._khoi_cua(cm))):  # cố ý rộng: không lọc nhãn rào hay `packet`
        return "huy"
    return "mien" if co_mien(cm, so) else None

# ---------------------------------------------------------------- B6: `thu`
def _phu_dung(khoa, v, so):
    """Luật dạng của ba trường phụ (B7.1): null hay khớp trọn mẫu."""
    mau = {"nguoi_dong": r"[A-Za-z0-9][A-Za-z0-9-]{0,38}(\[bot\])?", "merge_commit": G.HEX40,
           "m8_url": re.escape(f"{WEB}/issues/{so}#issuecomment-") + "[1-9][0-9]*"}[khoa]
    return v is None or G._khop(mau, v)

def dung_viec(i, kq, so):
    """`viec`: một dòng JSON ASCII. Trường phụ sai dạng thành null; `closed_at` chép nguyên từ lần GET của B2."""
    nguoi = i.get("closed_by")
    phu = {"nguoi_dong": nguoi.get("login") if isinstance(nguoi, dict) else None, "merge_commit": kq["merge_commit"], "m8_url": kq["m8_url"]}
    thieu = [x for x in map(khu, kq["thieu"]) if x.strip()]
    lease = khu(kq["lease_id"] or "")
    v = {"schema": SCHEMA_VIEC, "issue": so, "closed_at": i["closed_at"], "quyet_dinh": kq["quyet_dinh"], "ma": kq["ma_ly_do"],
         "thieu": thieu[:TRAN_THIEU], "thieu_con": max(0, len(thieu) - TRAN_THIEU), "lease_id": lease if lease.strip() else None,
         **{k: x if _phu_dung(k, x, so) else None for k, x in phu.items()}}
    return json.dumps({k: v[k] for k in KHOA_VIEC})

def thu(p):
    t0 = time.monotonic()
    b64 = base64.b64encode(f"x-access-token:{p.token}".encode()).decode()
    print(f"::add-mask::{b64}", flush=True)  # B9: trước tiến trình con đầu tiên; GitHub không tự che dạng base64
    os.environ.update(GH_TOKEN=p.token, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                      GIT_CONFIG_VALUE_0=f"AUTHORIZATION: basic {b64}")
    i = p.doc_issue()
    if i["state"] == "open":
        raise KetLuan("khong_can", 0)
    la_packet(p.so)
    with tempfile.TemporaryDirectory(prefix="kdwg-", ignore_cleanup_errors=True) as td:
        kq, d = do_bo_thu(p.so, t0, td)
        if kq["quyet_dinh"] == "DAT":
            raise KetLuan("DAT", 0)
        if loi_ra := huy_hay_mien(d, p.so):
            raise KetLuan(loi_ra, 0, kq["ma_ly_do"])
    ma = kq["ma_ly_do"]
    if _env("AP_DUNG") != "true":
        raise KetLuan("CHẠY KHÔ: sẽ mở lại", 1 if ma == BO_THU_HONG else 0, ma)
    raise KetLuan("cần mở lại", 0, ma, viec=dung_viec(i, kq, p.so))

# ---------------------------------------------------------------- B7, B8: `ghi`
def doc_viec(s, so):
    """B7.1: kiểm lại VIEC từ đầu; sai một vế ⇒ DauVaoSai."""
    try:
        v = G.doc_json(s.encode("utf-8"))
    except ValueError:
        v = None
    if not isinstance(v, dict) or set(v) != set(KHOA_VIEC):
        raise DauVaoSai("VIEC")
    ma, thieu, con = v["ma"], v["thieu"], v["thieu_con"]
    def sach(x):
        return type(x) is str and x.strip() != "" and khu(x) == x
    ve = {"schema": v["schema"] == SCHEMA_VIEC,
          "issue": type(v["issue"]) is int and v["issue"] == so,
          "ma": type(ma) is str and ma in QUYET_CUA,
          "quyet_dinh": type(ma) is str and v["quyet_dinh"] == QUYET_CUA.get(ma, v["quyet_dinh"]),
          "closed_at": G._ngay(v["closed_at"]),
          "thieu": type(thieu) is list and all(map(sach, thieu)),
          "so_thieu": type(thieu) is list and len(thieu) <= TRAN_THIEU,
          "thieu_con": type(con) is int and con >= 0 and (con == 0 or type(thieu) is list and len(thieu) == TRAN_THIEU),
          "lease_id": v["lease_id"] is None or sach(v["lease_id"]),
          "phu": all(_phu_dung(k, v[k], so) for k in ("nguoi_dong", "merge_commit", "m8_url"))}
    if sai := [k for k, dung in ve.items() if not dung]:
        raise DauVaoSai("VIEC: " + ", ".join(sai))
    return v

def dem_mo_lai(p):
    """B7.3: số lần bot này mở lại Issue trong 24 giờ qua, đếm sự kiện; đọc hỏng hay thiếu trang ⇒ mã 1, không ghi."""
    moc, da, dem = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ"), set(), 0
    def dung(e):
        return (isinstance(e, dict) and type(e.get("id")) is int and e["id"] >= 1 and type(e.get("event")) is str and e["event"].strip()
                and G._ngay(e.get("created_at")) and "actor" in e
                and (e["actor"] is None or isinstance(e["actor"], dict) and type(e["actor"].get("login")) is str and e["actor"]["login"].strip()))
    try:
        for k in range(1, TRAN_TRANG + 2):
            trang = p.lay(f"{p.goc}/events?per_page=100&page={k}")
            if type(trang) is not list or not all(map(dung, trang)):
                raise Hong("trang sự kiện sai dạng")
            if not trang:
                return dem
            for e in trang:
                if e["id"] in da:
                    continue
                da.add(e["id"])
                dem += e["event"] == "reopened" and e["actor"] is not None and e["actor"]["login"] == BOT and e["created_at"] > moc
        raise Hong(f"quá {TRAN_TRANG} trang sự kiện")
    except Hong as e:
        raise KetLuan("khong_dem_duoc", 1, them=str(e)) from None

def viet_than(v, lan):
    """B8: khuôn cố định; chữ lạ chỉ vào qua các trường đã kiểm ở B7.1."""
    so, luot = v["issue"], _env("GITHUB_RUN_ID")
    cuoi = " Sau lần này workflow thôi mở lại cho tới khi đủ 24 giờ: đóng nữa thì Issue nằm yên dù chưa đạt." if lan == TRAN_MO_LAI else ""
    dong = [f"**Mở lại Issue #{so}: packet chưa đủ điều kiện đóng WP** (ADR-0060 M11).", "",
            f"- Quyết định: {v['quyet_dinh']}, mã `{v['ma']}`.",
            f"- Lần mở lại {lan}/{TRAN_MO_LAI} trong 24 giờ.{cuoi}",
            f"- Người đóng: {'`' + v['nguoi_dong'] + '`' if v['nguoi_dong'] else 'không rõ'}, lúc {v['closed_at']}."]
    dong += [f"- {ten}: {v[k]}" for ten, k in (("Lease", "lease_id"), ("Merge", "merge_commit"), ("Bản ghi M8", "m8_url")) if v[k]]
    if v["thieu"]:
        dong += ["", "Mốc thiếu:", "", *("    " + x for x in v["thieu"])]
    if v["thieu_con"]:
        dong += ["", f"Còn {v['thieu_con']} dòng thiếu nữa, xem ở lượt chạy."]
    dong += ["", f"**Làm tiếp:** {HUONG_DAN[v['ma']]}", "",
             "- Đo lại: đóng Issue lần nữa, workflow tự đo từ đầu.",
             "- Packet bị hủy hay tách, chưa có bản ghi M8: chủ kho đóng Issue với lý do *not planned* hoặc *duplicate*.",
             f"- Miễn: chủ kho đăng trên Issue này một dòng `mien_buoc: #{so} mo_lai_wp — <lý do>`, thay phần trong ngoặc bằng lý do thật.", "",
             f"Lượt chạy: {WEB}/actions/runs/{luot if G._khop('[1-9][0-9]*', luot) else ''}"]
    return "\n".join(dong)

def ghi(p):
    v = doc_viec(_env("VIEC"), p.so)
    hong = 1 if v["ma"] == BO_THU_HONG else 0  # B7.6: chính B hỏng thì nhánh nào cũng đỏ
    i = p.doc_issue()
    if i["state"] == "open" or i["closed_at"] != v["closed_at"]:
        raise KetLuan("da_doi", hong, v["ma"])
    lan = dem_mo_lai(p) + 1
    if lan > TRAN_MO_LAI:
        raise KetLuan("cham_tran", 1, v["ma"])
    try:
        ma = p.goi_ghi("PATCH", p.goc, {"state": "open"})[0]
    except (OSError, http.client.HTTPException) as e:
        ma = type(e).__name__
    if p.doc_issue()["state"] != "open":  # PATCH báo gì cũng đọc lại; trạng thái thật mới quyết
        raise KetLuan("khong_mo_lai_duoc", 1, v["ma"], f"PATCH {ma}")
    than = viet_than(v, lan)
    try:
        ma, _, b = p.goi_ghi("POST", p.goc + "/comments", {"body": than})
        c = G.doc_json(b) if ma == 201 else None
        if not (isinstance(c, dict) and type(c.get("id")) is int and c["id"] >= 1):
            raise Hong(f"POST {ma} hay thân sai dạng")
        r = p.lay(f"/repos/{KHO}/issues/comments/{c['id']}")
        if not (isinstance(r, dict) and type(r.get("id")) is int and r["id"] == c["id"]
                and r.get("issue_url") == f"{URL_ISSUE_API}{p.so}"
                and isinstance(r.get("user"), dict) and r["user"].get("login") == BOT
                and r.get("body") == than):
            raise Hong("comment đọc lại không khớp")
    except (Hong, OSError, ValueError, http.client.HTTPException) as e:
        raise KetLuan("khong_comment_duoc", 1, v["ma"], str(e) if isinstance(e, Hong) else type(e).__name__) from None
    raise KetLuan("đã mở lại", hong, v["ma"], f"lần {lan}/{TRAN_MO_LAI}")

# ---------------------------------------------------------------- B9: đầu ra
def ket(lenh, so, e):
    """Log và tóm tắt một dòng; với `thu`, GITHUB_OUTPUT là việc cuối cùng của lượt."""
    che_do = "thật" if lenh == "ghi" or _env("AP_DUNG") == "true" else "khô"
    dong = khu(f"Issue #{so}: {e.chu}, mã lý do {e.ma or 'không có'}, chế độ {che_do}" + (f", {e.them}" if e.them else ""))
    log(dong)
    if e.thoat:
        print(f"::error::kiem-dong-wp {e.ma or e.chu}", flush=True)
    _noi(_env("GITHUB_STEP_SUMMARY"), dong + "\n")
    if lenh == "thu":
        _noi(_env("GITHUB_OUTPUT"), f"can_ghi={'true' if e.viec else 'false'}\nviec={e.viec}\n")
    return e.thoat

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in (["thu"], ["ghi"]):
        print("dùng: kiem_dong_wp_mo_lai.py thu | ghi", file=sys.stderr)
        return 2
    try:
        p = Phien()
        try:
            {"thu": thu, "ghi": ghi}[argv[0]](p)
        except KetLuan as e:
            return ket(argv[0], p.so, e)
    except DauVaoSai as e:
        log(f"đầu vào sai: {e}")
        return 2
    except Exception as e:  # chỉ tên lớp: thông điệp có thể chứa token hay dữ liệu lạ
        log(f"ngoại lệ bất ngờ: {type(e).__name__}")
    return 1

if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())

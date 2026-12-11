#!/usr/bin/env python3
"""wp1622 — kênh báo khi workflow lịch không chặn merge đỏ hai lượt liền. Đặc tả: ops/specs/wp1622.md r12 (nhánh
ops/wp1622-spec-r1, sha256 0c733061…43395). Đối soát theo mức (Q2 của chủ kho): đọc MỘT danh sách Issue canh mở; đọc được
thì với từng workflow canh đọc trang đầu (≤ 100) lượt chạy trên master và chọn L1/L2 theo Q-D2; đọc Issue hỏng thì cả ba
workflow `khong_do_duoc`, không đọc lượt. Quyết theo Q-D4, ghi theo Q-D7, in mỗi workflow đúng một dòng JSON (Q-D10).
Hằng nằm trong mã (I3 của wp1494): không biến môi trường hay tham số nào đổi kho, danh sách canh hay ngưỡng."""
import http.client
import json
import os
import socket
import sys
import urllib.error
import urllib.request

KHO = "ducthangho/tra-luat"
GOC_API = "https://api.github.com/repos/" + KHO + "/"
GOC_WEB = "https://github.com/" + KHO + "/actions/runs/"
DANH_SACH_CANH = (".github/workflows/packet-loop-dot-bien.yml", ".github/workflows/canh-tuoi-audit.yml",
                  ".github/workflows/canh-do-lien-tiep.yml")
TIEN_TO_TIEU_DE = "[canh-do-lien-tiep] "
BOT = "github-actions[bot]"
URL_ISSUE = "issues?state=open&creator=github-actions%5Bbot%5D&per_page=100"
TRANG = 100
SO_LAN_GET = 3
HET_GIO_GIAY = 30
HET_GIO = None  # mã transport cho hết giờ (thử lại GET); lỗi kết nối khác là 0 (không thử lại)
TRUONG_ANH = ("id", "run_number", "event", "head_branch", "status", "conclusion")

class Hong(Exception):
    """Đọc hay ghi không trọn; thông điệp là mã chi tiết đi vào dòng JSON."""

class _KhongChuyenHuong(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # Q-D8: 3xx thành HTTPError, không đi theo
        return None

def _la_het_gio(e):
    return isinstance(e, (socket.timeout, TimeoutError)) or isinstance(getattr(e, "reason", None), (socket.timeout, TimeoutError))

def transport_that(token):
    mo = urllib.request.build_opener(_KhongChuyenHuong)

    def goi(pt, url, than=None):
        rq = urllib.request.Request(url, method=pt, data=None if than is None else json.dumps(than).encode("utf-8"),
                                    headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                                             "User-Agent": "canh-do-lien-tiep", "Content-Type": "application/json"})
        ma, hd = 0, {}
        try:
            try:
                r = mo.open(rq, timeout=HET_GIO_GIAY)
            except urllib.error.HTTPError as e:
                r = e
            ma, hd = r.code, dict(r.headers or {})
            with r:  # ngoài 2xx: chốt mã ngay, không đọc thân (đọc thân hết giờ không được che mã đã biết)
                return ma, hd, (r.read() if 200 <= ma < 300 else b"")
        except (OSError, http.client.HTTPException) as e:  # chỉ lỗi mạng/HTTP; lỗi thực thi khác bay lên lưới ở main
            # mở hỏng: hết giờ ⇒ HET_GIO, khác ⇒ 0; đọc thân 2xx hỏng: hết giờ ⇒ HET_GIO (GET thử lại), khác ⇒ giữ mã 2xx
            return (HET_GIO if _la_het_gio(e) else ma), hd, b""
    return goi

def _la_so(v):
    return type(v) is int and v > 0

def _khong_hang(x):
    raise ValueError("hang_khong_hop_le:" + x)

def _goi(t, pt, duong, kieu, than=None):
    for _ in range(SO_LAN_GET if pt == "GET" else 1):
        ma, hd, b = t(pt, GOC_API + duong, than)
        if ma is not HET_GIO and not (type(ma) is int and 500 <= ma <= 599):
            break
    if type(ma) is not int or not 200 <= ma < 300:
        raise Hong(f"http:{ma}")
    if not any(k.lower() == "x-github-request-id" for k in hd):
        raise Hong("khong_dau_github")
    try:
        x = json.loads(b, parse_constant=_khong_hang)
    except (ValueError, RecursionError):
        raise Hong("json_hong")
    if not isinstance(x, kieu):
        raise Hong("json_sai_kieu")
    return x

def doc_issue(t):
    ds = _goi(t, "GET", URL_ISSUE, list)
    if len(ds) >= TRANG:
        raise Hong("issue_trang_day")
    M, da = {w: [] for w in DANH_SACH_CANH}, set()  # số Issue duy nhất trên TOÀN ảnh, không chỉ trong một W
    for x in ds:
        if not isinstance(x, dict):
            raise Hong("hinh_sai")
        u = x.get("user") if isinstance(x.get("user"), dict) else {}
        if ("pull_request" in x or x.get("state") != "open" or u.get("login") != BOT or u.get("type") != "Bot"
                or not isinstance(x.get("title"), str)):
            continue
        for w in DANH_SACH_CANH:
            if x["title"].startswith(TIEN_TO_TIEU_DE + w + " "):
                if not _la_so(x.get("number")) or x["number"] in da:
                    raise Hong("issue_sai_danh_tinh")
                da.add(x["number"])
                M[w].append(x["number"])
    return M

def doc_luot(t, w):
    ds = _goi(t, "GET", f"actions/workflows/{w.rsplit('/', 1)[1]}/runs?branch=master&per_page={TRANG}", dict)
    ds = ds.get("workflow_runs")
    if not isinstance(ds, list):
        raise Hong("json_sai_kieu")
    so = set()
    for r in ds:
        if not (isinstance(r, dict) and type(r.get("run_number")) is int and _la_so(r.get("id"))
                and r.get("head_branch") == "master" and r.get("path") == w and isinstance(r.get("event"), str)
                and isinstance(r.get("status"), str) and "conclusion" in r
                and (r["conclusion"] is None or isinstance(r["conclusion"], str))):
            raise Hong("hinh_sai")
        if r["run_number"] in so:
            raise Hong("trung_run_number")
        so.add(r["run_number"])
    return ds

def chon(ds):
    D = sorted((r for r in ds if r["event"] == "schedule"), key=lambda r: -r["run_number"])
    i = 0
    while i < len(D) and D[i]["status"] != "completed":
        i += 1
    return (D[i] if i < len(D) else None), (D[i + 1] if i + 1 < len(D) else None), len(ds) >= TRANG

def _xanh(r):
    return r["conclusion"] == "success"

def quyet(L1, L2, day, M):
    """Q-D2 năm dòng theo thứ tự, rồi Q-D4. Trả (quyet_dinh, ma)."""
    if L1 is None or (not _xanh(L1) and L2 is None):
        return ("khong_do_duoc", "trang_day") if day else ("khong_lam_gi", "it_hon_hai_luot")
    if _xanh(L1):
        return ("hoi_phuc", "") if M else ("khong_lam_gi", "xanh")
    if L2["status"] != "completed":
        return "khong_lam_gi", "chua_chot"
    if len(M) >= 2:
        return "khong_lam_gi", "nhieu_issue_mo"
    if _xanh(L2):
        return "khong_lam_gi", "mot_do"
    return ("khong_lam_gi", "da_co_issue") if M else ("canh_bao", "")

def ghi(t, pt, duong, than, kiem, n=None):
    """Một lần ghi rồi GET đọc lại đúng đối tượng. Issue mới: đọc theo số phản hồi; comment: theo id, đòi thuộc Issue n;
    PATCH: đọc lại chính Issue n đã ghi, đòi số phản hồi bằng n."""
    rec = {"phuong_thuc": pt, "url": GOC_API + duong, "doi_tuong": None, "ket_qua": "hong"}
    try:
        x = _goi(t, pt, duong, dict, than)
        la_cm = duong.endswith("/comments")
        oid = x.get("id") if la_cm else x.get("number")
        if not _la_so(oid) or (pt == "PATCH" and oid != n):
            raise Hong("doi_tuong_sai")
        rec["doi_tuong"] = oid
        doc = _goi(t, "GET", f"issues/comments/{oid}" if la_cm else f"issues/{oid}", dict)
        k = "id" if la_cm else "number"
        dung = _la_so(doc.get(k)) and doc[k] == oid  # kiểu int: 7.0 hay True không được khớp
        if la_cm:
            dung = dung and doc.get("issue_url") == f"{GOC_API}issues/{n}"
        rec["ket_qua"] = "khop" if dung and all(doc.get(k) == v for k, v in kiem.items()) else "lech"
    except Hong as e:
        rec["ket_qua"] = "hong:" + str(e)
    except Exception as e:  # lỗi bất ngờ sau khi đã gửi: giữ bản ghi và rc 2, đừng để lưới ở main xoá nhật ký
        rec["ket_qua"] = "hong:loi_bat_ngo:" + type(e).__name__
    return rec

def _anh(r):
    return None if r is None else {k: r[k] for k in TRUONG_ANH}

def _dong_luot(r):
    return f"- run_number {r['run_number']}, id {r['id']}, conclusion {r['conclusion']}: {GOC_WEB}{r['id']}"

def _dong(w, ma, M=()):
    return {"workflow": w, "quyet_dinh": "khong_do_duoc", "ma": ma, "trang_day": False, "L1": None, "L2": None,
            "issue_mo": list(M), "ghi": []}

def xu_ly(t, w, M):
    d = _dong(w, "", M)
    try:
        L1, L2, day = chon(doc_luot(t, w))
    except Hong as e:
        d["ma"] = str(e)
        return d
    d.update(trang_day=day, L1=_anh(L1), L2=_anh(L2))
    d["quyet_dinh"], d["ma"] = quyet(L1, L2, day, M)
    if d["quyet_dinh"] == "canh_bao":
        than = {"title": TIEN_TO_TIEU_DE + w + " đỏ 2 lượt lịch liền",
                "body": f"`{w}` đỏ hai lượt lịch liền trên `master` (wp1622):\n{_dong_luot(L1)}\n{_dong_luot(L2)}"}
        d["ghi"].append(ghi(t, "POST", "issues", than, than))
    elif d["quyet_dinh"] == "hoi_phuc":
        for n in M:
            than = {"body": f"Hồi phục: lượt lịch mới nhất của `{w}` xanh.\n{_dong_luot(L1)}"}
            c = ghi(t, "POST", f"issues/{n}/comments", than, than, n)
            d["ghi"].append(c)
            if c["ket_qua"] == "khop":
                d["ghi"].append(ghi(t, "PATCH", f"issues/{n}", {"state": "closed", "state_reason": "completed"},
                                    {"state": "closed"}, n))
    return d

def main(env=None, transport=None, out=None):
    env = os.environ if env is None else env
    out = out or sys.stdout
    tok = env.get("GH_TOKEN") or ""
    t, Mall, loi = None, None, "thieu_token"
    if tok:
        t = transport or transport_that(tok)
        try:
            Mall = doc_issue(t)
        except Hong as e:
            loi = str(e)
        except Exception as e:  # lưới an toàn: lỗi bất ngờ vẫn ra dòng JSON và mã thoát
            loi = "loi_bat_ngo:" + type(e).__name__
    rc = 0
    for w in DANH_SACH_CANH:
        try:
            d = xu_ly(t, w, Mall[w]) if Mall is not None else _dong(w, loi)
        except Exception as e:
            d = _dong(w, "loi_bat_ngo:" + type(e).__name__, Mall[w] if Mall else ())
        print(json.dumps(d, ensure_ascii=False, sort_keys=True), file=out, flush=True)
        if any(g["ket_qua"] != "khop" for g in d["ghi"]):
            rc = 2
        elif d["quyet_dinh"] == "khong_do_duoc" or d["ma"] == "nhieu_issue_mo":
            rc = max(rc, 1)
    return rc

if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())

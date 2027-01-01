#!/usr/bin/env python3
"""wp1622 — phản chứng của ops/canh_do_lien_tiep.py và .github/workflows/canh-do-lien-tiep.yml (đặc tả r12, mục 10).
Kỳ vọng là HẰNG CỦA TEST, không lấy từ mã đang kiểm. Đồ giả GitHub GIỮ TRẠNG THÁI, ghi nhật ký và ghi vi phạm đích ghi;
mọi lượt đều qua oracle chung (đúng 3 dòng JSON, đúng thứ tự W, đúng kiểu). Ca đỏ bằng TinHieuChotCa mang tên ca. Đột biến
chạy trên BẢN SAO TẠM, mỗi đột biến một tiến trình con chỉ chạy ca đích; con ghi kết quả vào TỆP RIÊNG sau khi ca chạy xong; GIẾT
chỉ khi con thoát 0, stdout VÀ stderr rỗng, tệp đúng `TIN_HIEU <ca đích>`. `--ca TEN TEP` chạy một ca (tiến trình con)."""
import http.server, importlib.util, io, json, pathlib, re, shlex, shutil, subprocess, sys, tempfile, threading
import yaml

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")
ROOT = pathlib.Path(__file__).resolve().parents[1]
WF = ".github/workflows/canh-do-lien-tiep.yml"
_spec = importlib.util.spec_from_file_location("cdlt", ROOT / "ops/canh_do_lien_tiep.py")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)
GOC = "https://api.github.com/repos/ducthangho/tra-luat/"
WS = (".github/workflows/packet-loop-dot-bien.yml", ".github/workflows/canh-tuoi-audit.yml", ".github/workflows/canh-do-lien-tiep.yml")
W0, W1, W2 = WS
BOT, TT = "github-actions[bot]", "[canh-do-lien-tiep] "
URL_I = GOC + "issues?state=open&creator=github-actions%5Bbot%5D&per_page=100"
def URL_R(w): return GOC + "actions/workflows/" + w.rsplit("/", 1)[1] + "/runs?branch=master&per_page=100"
class TinHieuChotCa(AssertionError):
    def __init__(self, ca, msg):
        super().__init__(f"{ca}: {msg}")
        self.ca = ca
class LoiTiem(RuntimeError):  # lỗi do ĐỒ GIẢ tiêm: danh tính riêng, mã đang kiểm không tạo ra được đúng đối tượng này
    pass
def chot(ca, dk, msg=""):
    if not dk:
        raise TinHieuChotCa(ca, msg)
def L(mau, n, w=W0, ev="schedule"):
    st = {"c": "in_progress", "q": "queued", "w": "waiting", "e": ""}.get(mau, "completed")
    kq = {"x": "success", "d": "failure", "c": None, "q": None, "w": None, "e": None, "null": None}.get(mau, mau)
    return {"id": 9000 + n, "run_number": n, "event": ev, "head_branch": "master", "status": st, "conclusion": kq,
            "path": w, "created_at": f"2026-12-{n:02d}"}
def D(*maus, w=W0):  # mới nhất trước
    return [L(m, len(maus) - i, w) for i, m in enumerate(maus)]
def IS(n, w=W0, state="open", title=None, **k):
    return dict({"number": n, "state": state, "title": title or f"{TT}{w} đỏ 2 lượt lịch liền",
                 "user": {"login": BOT, "type": "Bot"}}, **k)
def _la_canh_mo(x):
    return x["state"] == "open" and x["user"].get("login") == BOT and x["user"].get("type") == "Bot" and "pull_request" not in x \
        and any(x["title"].startswith(TT + w + " ") for w in WS)
class Gia:
    """Đồ giả GitHub giữ trạng thái. `loi[(pt, duong)]` = phản hồi ép (mã, có dấu, thân) dùng trước; mã "raise" ném LoiTiem
    và ghi lần ném THỰC TẾ vào `nem`. `lech`: "body"/"title" làm lệch Issue mới; "cm_body" làm lệch thân comment đọc lại;
    "so"/"so_cm" trả số Issue/id comment kiểu float, "state" trả Issue còn `open`, khi GET đọc lại. `thua`: số một Issue đã đóng trả thừa ở I. `doc`: mỗi lần GHI một phần
    tử (đường GET đọc lại, ID) do ĐỒ GIẢ cấp, hay None khi phản hồi ghi không cho đối tượng hợp lệ (mọi phản hồi ÉP cho ghi)."""
    def __init__(s, luot=None, issue=(), loi=None, lech=None, thua=None, so_patch=None, cm_issue=None):
        s.luot, s.issue, s.loi, s.lech, s.nk, s.cm, s.doc, s.nem = luot or {}, [dict(x) for x in issue], loi or {}, lech, [], {}, [], []
        s.thua, s.so_patch, s.cm_issue = thua, so_patch, cm_issue
    def __call__(s, pt, url, than=None):
        s.nk.append((pt, url, than))
        s.doc += [None] * (pt != "GET")
        if not url.startswith(GOC):
            return 404, s._dau(), b"{}"
        d = url[len(GOC):]
        q = s.loi.get((pt, d.split("?")[0]))
        if q:
            m, dau, b = q.pop(0)
            if m == "raise":
                s.nem.append((pt, url))
                raise LoiTiem("gia")
            return m, (s._dau() if dau else {}), b
        return s._dung(pt, d, than)
    def _dau(s):  # dấu GitHub đổi cách viết hoa thường theo từng lần gọi: Q-D8 so không phân biệt hoa thường
        return {("X-GitHub-Request-Id", "x-github-request-id", "X-GITHUB-REQUEST-ID")[len(s.nk) % 3]: "x"}
    def _ok(s, x, ma=200, dl=None):
        s.doc[-1:] = [dl] if dl else s.doc[-1:]
        return ma, s._dau(), json.dumps(x).encode()
    def _dung(s, pt, d, than):
        if d.startswith("actions/workflows/"):
            w = ".github/workflows/" + d.split("/")[2]
            r = [x for x in s.luot.get(w, []) if "branch=master" in d and ("status=completed" not in d or x["status"] == "completed")]
            return s._ok({"workflow_runs": r})
        if d.startswith("issues?"):
            return s._ok([x for x in s.issue if "state=all" in d or x["state"] == "open" or x["number"] == s.thua])  # `thua`: số một Issue ĐÃ ĐÓNG trong kho mà danh sách open vẫn trả thừa
        if pt == "POST" and d == "issues":
            n = max([x["number"] for x in s.issue] + [100]) + 1
            s.issue.append(dict(IS(n), title=than["title"], body=than["body"]))
            if s.lech in ("body", "title"):
                s.issue[-1][s.lech] += "x"
            return s._ok(s.issue[-1], 201, (f"issues/{n}", n))
        p = d.split("/")
        if p[1] == "comments":
            c = s.cm[int(p[2])]
            return s._ok(dict(c, id=float(p[2])) if s.lech == "so_cm" else dict(c, body=c["body"] + "x") if s.lech == "cm_body" else c)
        x = next((i for i in s.issue if i["number"] == int(p[1])), None)
        if x is None:
            return 404, s._dau(), b"{}"
        if pt == "POST":
            k = 500 + len(s.cm)
            s.cm[k] = {"id": k, "body": than["body"], "issue_url": GOC + f"issues/{s.cm_issue or x['number']}"}
            return s._ok(s.cm[k], 201, (f"issues/comments/{k}", k))
        if pt == "PATCH":
            x.update(than)
            return s._ok(dict(x, number=s.so_patch or x["number"]), dl=None if s.so_patch else (d, x["number"]))
        return s._ok(dict(x, number=float(x["number"])) if s.lech == "so" else dict(x, state="open") if s.lech == "state" else x)
    def ghi(s):
        return [(p, u[len(GOC):], b) for p, u, b in s.nk if p != "GET"]
    def get(s, url):
        return sum(1 for p, u, _ in s.nk if p == "GET" and u == url)
K6 = ("id", "run_number", "event", "head_branch", "status", "conclusion")
def _jd(x):
    return json.dumps(x, sort_keys=True)
def _anh_mong(ds):  # Q-D2 viết lại độc lập: lượt lịch, mới nhất trước, bỏ các lượt đầu chưa completed
    s = sorted((r for r in ds if r.get("event") == "schedule"), key=lambda r: -r["run_number"])
    while s and s[0].get("status") != "completed":
        s.pop(0)
    return [None if r is None else {k: r.get(k) for k in K6} for r in (s + [None, None])[:2]]
def _so_lan(hd, pt, u):
    """Số lần gọi mong đợi của một yêu cầu theo kế hoạch lỗi ép `hd` (tiêu thụ hàng đợi): GET gọi tối đa 3 lần (lần đầu và
    2 lần thử lại) khi hết giờ hay 500–599; ghi đúng 1 lần."""
    q, n = hd.get((pt, u[len(GOC):].split("?")[0]), []), 0
    while True:
        n += 1
        m = q.pop(0)[0] if q else 200
        if pt != "GET" or n == 3 or not (m is None or (type(m) is int and 500 <= m <= 599)):
            return n
def _ke_hoach(kh):
    """Kế hoạch do CA khai cho một W: `<quyet_dinh>[:<ma>]` rồi các lần ghi theo thứ tự — `P` = POST issues, `c7` = POST
    issues/7/comments, `p7` = PATCH issues/7 — kèm `!<ket_qua>` khi khác `khop`. Trả (quyet_dinh, ma, [(phương thức, URL, ket_qua)])."""
    (qd, _, ma), gs = kh.split()[0].partition(":"), [x.partition("!") for x in kh.split()[1:]]
    return qd, ma, [("POST" if x[0] in "Pc" else "PATCH", GOC + "issues" + ("" if x == "P" else f"/{x[1:]}" + "/comments" * (x[0] == "c")), kq or "khop") for x, _, kq in gs]
def chay(g, ca, kh):
    """Oracle ĐÓNG, mọi ca kể cả ca ép lỗi. MỖI trường đầu ra có nguồn kỳ vọng ĐỘC LẬP với dòng JSON đang kiểm: `quyet_dinh`, `ma`,
    đích/số lần/thứ tự ghi và `ket_qua` do CA khai (`kh`: chuỗi cho W0, hay dict theo W; `I:<ma>` = ảnh Issue không đọc được; W
    không khai chỉ được phép khi fixture không có lượt nào của W ấy); `trang_day`, L1/L2, `issue_mo` từ fixture (so cả KIỂU số);
    `doi_tuong` và GET đọc lại theo ID do đồ giả cấp (`g.doc`); rc = Q-D10 áp lên KHAI BÁO. Kế hoạch chỉ gồm ba dạng Q-D8 với n
    thuộc M(W). Lỗi bất ngờ phân theo NGUỒN SỰ KIỆN: nhiều hơn số lần đồ giả THỰC SỰ ném, hay khác lớp LoiTiem ⇒ LỖI GIÀN (không
    phải tín hiệu); lần ném thật phải hiện ở đúng bản ghi của đúng yêu cầu ấy. Nhật ký ĐÚNG chuỗi I, rồi mỗi W: R, các ghi kèm GET
    đọc lại — mỗi yêu cầu lặp đúng số lần kế hoạch lỗi ép quy định."""
    hd, I, kh = {k: list(v) for k, v in g.loi.items()}, not str(kh).startswith("I:"), kh if isinstance(kh, dict) else {W0: kh}
    if I and any(g.luot.get(w) and w not in kh for w in WS):  # W có lượt mà ca không khai: lỗi của CA, không phải tín hiệu
        raise RuntimeError(("thieu_ke_hoach", sorted(g.luot)))
    kh = {w: _ke_hoach(kh.get(w, "khong_lam_gi:it_hon_hai_luot") if I else "khong_do_duoc:" + kh[W0][2:]) for w in WS}
    m0 = {w: [x["number"] for x in g.issue if _la_canh_mo(x) and x["title"].startswith(TT + w + " ")] for w in WS}
    n0, nd, nn, out = len(g.nk), len(g.doc), len(g.nem), io.StringIO()
    rc = C.main({"GH_TOKEN": "t"}, g, out)
    nk, ds, doc, nem = [(p, u) for p, u, _ in g.nk[n0:]], [json.loads(x) for x in out.getvalue().splitlines()], g.doc[nd:], g.nem[nn:]
    chot(ca, [d.get("workflow") for d in ds] == list(WS), ("dong", ds))
    for d in ds:
        chot(ca, set(d) == {"workflow", "quyet_dinh", "ma", "trang_day", "L1", "L2", "issue_mo", "ghi"} and type(d["trang_day"]) is bool
             and all(r is None or set(r) == set(K6) for r in (d["L1"], d["L2"]))
             and all(set(r) == {"phuong_thuc", "url", "doi_tuong", "ket_qua"} for r in d["ghi"]), ("kieu", d))
    gh = [r for d in ds for r in d["ghi"]]
    lbn = [x for x in [d["ma"] for d in ds] + [r["ket_qua"] for r in gh] if "loi_bat_ngo" in str(x)]
    if len(lbn) > len(nem) or any(not x.endswith(":LoiTiem") for x in lbn):  # không do đồ giả ném: lỗi giàn, không phải tín hiệu
        raise RuntimeError(("loi_bat_ngo", ds, nem))
    chot(ca, [(r["phuong_thuc"], r["url"]) for r in gh if "loi_bat_ngo" in str(r["ket_qua"])] == nem, ("loi_tiem_sai_cho", ds))
    chot(ca, [x for x in nk if x[0] != "GET"] == [x[:2] for w in WS for x in kh[w][2]], ("nhat_ky_ghi", nk, kh))
    for d in ds:
        w = d["workflow"]
        qd, ma, gs = kh[w]
        R = I and not (qd == "khong_do_duoc" and ma != "trang_day")
        ok = {("POST", GOC + "issues")} | {(p, GOC + f"issues/{n}{h}") for n in m0[w] for p, h in (("POST", "/comments"), ("PATCH", ""))}
        if not all(x[:2] in ok for x in gs):  # kế hoạch ca khai trái Q-D8/M(W): lỗi của CA, không phải tín hiệu
            raise RuntimeError(("ke_hoach_sai", w, gs))
        chot(ca, _jd(d["issue_mo"]) == _jd(m0[w] if I else []) and d["trang_day"] is (R and len(g.luot.get(w, [])) >= 100)
             and _jd([d["L1"], d["L2"]]) == _jd(_anh_mong(g.luot.get(w, [])) if R else [None, None]), ("anh", d, m0[w]))
        chot(ca, (d["quyet_dinh"], d["ma"]) == (qd, ma) and [(r["phuong_thuc"], r["url"], r["ket_qua"]) for r in d["ghi"]] == gs, ("quyet_dinh_ghi", d, kh[w]))
    chot(ca, _jd([r["doi_tuong"] for r in gh]) == _jd([x and x[1] for x in doc]), ("doi_tuong", gh, doc))
    chot(ca, rc == (2 if any(x[2] != "khop" for v in kh.values() for x in v[2]) else 1 if any(
         v[0] == "khong_do_duoc" or v[1] == "nhieu_issue_mo" for v in kh.values()) else 0), ("rc", rc))
    it = iter(doc)
    kv = [("GET", URL_I)] + ([y for w in WS for y in [("GET", URL_R(w))] + [z for k in kh[w][2] for x in [next(it)] for z in [k[:2]] + ([("GET", GOC + x[0])] if x else [])]] if I else [])
    chot(ca, nk == [y for x in kv for y in [x] * _so_lan(hd, *x)], ("nhat_ky", nk, kv))
    return rc, {d["workflow"]: d for d in ds}
def chay1(ca, kh, luot, issue=(), **k):
    g = Gia({W0: luot}, issue, **k)
    rc, j = chay(g, ca, kh)
    return g, rc, j[W0]
def gx(g):
    return [(p, d) for p, d, _ in g.ghi()]
def ca_hai_do():
    g, rc, j = chay1("hai_do", "canh_bao P", D("d", "d", "x"))
    chot("hai_do", rc == 0 and j["quyet_dinh"] == "canh_bao" and gx(g) == [("POST", "issues")] and j["ghi"][0]["ket_qua"] == "khop", (rc, j))
    g2, rc2, j2 = chay1("hai_do", "canh_bao P", [L("d", 0), L("d", -1)])
    chot("hai_do", rc2 == 0 and j2["quyet_dinh"] == "canh_bao" and gx(g2) == [("POST", "issues")], (rc2, j2))
def ca_than_issue():
    g, rc, j = chay1("than_issue", "canh_bao P", D("d", "d"))
    b = g.ghi()[0][2] if g.ghi() else {}
    chot("than_issue", b.get("title") == f"{TT}{W0} đỏ 2 lượt lịch liền" and all(
        f"run_number {i - 9000}, id {i}, conclusion failure: https://github.com/ducthangho/tra-luat/actions/runs/{i}" in b.get("body", "")
        for i in (9002, 9001)), b)
def ca_mot_do():
    g, rc, j = chay1("mot_do", "khong_lam_gi:mot_do", D("d", "x"))
    chot("mot_do", rc == 0 and not g.ghi() and j["ma"] == "mot_do", j)
def ca_it_hon_hai_luot():
    for luot in ([], [dict(L("d", 9), event="workflow_dispatch")], D("d")):  # trang ngắn: không L1, hay L1 đỏ không L2
        g, rc, j = chay1("it_hon_hai_luot", "khong_lam_gi:it_hon_hai_luot", luot)
        chot("it_hon_hai_luot", rc == 0 and not g.ghi() and (j["quyet_dinh"], j["ma"]) == ("khong_lam_gi", "it_hon_hai_luot"), j)
def ca_tu_canh():  # W thứ ba là chính workflow canh: lượt đang chạy bị bỏ, dispatch không tính; đỏ hai lượt ⇒ cảnh báo, xanh ⇒ hồi phục Issue CỦA NÓ
    for luot, iss, kh in (([L("c", 4, W2), dict(L("x", 3, W2), event="workflow_dispatch")] + D("d", "d", w=W2), (), "canh_bao P"), (D("x", "d", w=W2), [IS(7, w=W2)], "hoi_phuc c7 p7")):
        chay(Gia({W2: luot}, iss), "tu_canh", {W2: kh})
    g_500 = Gia({W2: D("d", "d", w=W2)}, loi={("POST", "issues"): [(500, True, b"{}")]})
    chay(g_500, "tu_canh", {W2: "canh_bao P!hong:http:500"})
def ca_xanh_khong_issue():
    g, rc, j = chay1("xanh_khong_issue", "khong_lam_gi:xanh", D("x", "d", "d"))
    chot("xanh_khong_issue", rc == 0 and not g.ghi() and j["ma"] == "xanh", j)
def ca_url_chinh_xac():
    g, _, _ = chay1("url_chinh_xac", "khong_lam_gi:xanh", D("x"))
    chot("url_chinh_xac", [u for p, u, _ in g.nk] == [URL_I] + [URL_R(w) for w in WS], g.nk)
def ca_phong_thu_issue_dong():
    g, rc, j = chay1("phong_thu_issue_dong", "khong_lam_gi:xanh", D("x", "d", "d"), [IS(7, state="closed")], thua=7)
    chot("phong_thu_issue_dong", not g.ghi() and j["issue_mo"] == [], g.ghi())
def ca_pr_va_user():
    for th in (IS(7, pull_request={}), IS(7, pull_request=None), IS(7, user={"login": BOT, "type": "User"}), IS(7, user={"login": "ai-do", "type": "Bot"})):
        g, rc, j = chay1("pr_va_user", "canh_bao P", D("d", "d"), [th])
        chot("pr_va_user", j["issue_mo"] == [] and gx(g) == [("POST", "issues")], (th, j))
def ca_issue_sai_danh_tinh():
    for iss in ([IS(7), IS(7)], [IS(7), IS(7, w=W1)], [IS(0)], [IS(-3)], [IS(True)], [dict(IS(7), number=None)]):
        g, rc, j = chay1("issue_sai_danh_tinh", "I:issue_sai_danh_tinh", D("x", "d"), iss)
        chot("issue_sai_danh_tinh", rc == 1 and j["ma"] == "issue_sai_danh_tinh" and not g.ghi(), (iss, j))
def ca_chay_lai():
    g = Gia({W0: D("d", "d")})
    chay(g, "chay_lai", "canh_bao P"), chay(g, "chay_lai", "khong_lam_gi:da_co_issue")
    chot("chay_lai", gx(g) == [("POST", "issues")], g.ghi())
def ca_do_da_co_issue():
    g, rc, j = chay1("do_da_co_issue", "khong_lam_gi:da_co_issue", D("d", "d", "d"), [IS(7), IS(8, w=W1, user={"login": BOT, "type": "Bot", "id": 41})])
    chot("do_da_co_issue", rc == 0 and not g.ghi() and j["ma"] == "da_co_issue", j)
def ca_dong_tay_van_do():
    g, rc, j = chay1("dong_tay_van_do", "canh_bao P", D("d", "d"), [IS(7, state="closed")])
    chot("dong_tay_van_do", gx(g) == [("POST", "issues")], g.ghi())
def ca_issue_bi_doi_ten():
    for tt in ("ai đó đổi tên", f"{TT.strip()}{W0} đỏ", f"{TT}{W0}x đỏ"):
        g, rc, j = chay1("issue_bi_doi_ten", "canh_bao P", D("d", "d"), [IS(7, title=tt)])
        chot("issue_bi_doi_ten", gx(g) == [("POST", "issues")], (tt, g.ghi()))
def ca_nhieu_issue_mo():
    for luot, ma in ((D("d", "d"), "nhieu_issue_mo"), (D("d", "x"), "nhieu_issue_mo"), (D("d", "q", "d"), "chua_chot")):  # L2 xanh không che bất thường; L2 chưa chốt (Q-D2) xét TRƯỚC
        g, rc, j = chay1("nhieu_issue_mo", "khong_lam_gi:" + ma, luot, [IS(7), IS(8)])
        chot("nhieu_issue_mo", rc == (ma == "nhieu_issue_mo") and not g.ghi() and j["ma"] == ma, (rc, j))
class _TaiTrung(yaml.SafeLoader):
    pass
_BOOL = "tag:yaml.org,2002:bool"
def _map(loader, node):  # khoá bool chỉ được là chữ `on` (thành "on"); trùng so theo hash/eq nên true và 1 cũng va
    ks = []
    for k, _ in node.value:
        if k.tag == _BOOL and k.value != "on":
            raise ValueError("khoa_bool:" + k.value)
        ks.append("on" if k.tag == _BOOL else loader.construct_object(k))
    if len(dict.fromkeys(ks)) != len(ks):
        raise ValueError("khoa_trung:" + ",".join(sorted({str(k) for k in ks if ks.count(k) > 1})))
    return {k: loader.construct_object(v, deep=True) for k, (_, v) in zip(ks, node.value)}
def _bool(loader, node):  # Q-D11: chỉ literal bool YAML 1.2 (true/True/TRUE/false/False/FALSE); yes/no/on/off của YAML 1.1 ⇒ sai
    if node.value not in ("true", "True", "TRUE", "false", "False", "FALSE"):
        raise ValueError("bool_khong_chuan:" + node.value)
    return node.value.lower() == "true"
_TaiTrung.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _map)
_TaiTrung.add_constructor(_BOOL, _bool)
def _y(p=ROOT / WF):
    return yaml.load(p.read_text(encoding="utf-8"), Loader=_TaiTrung)
MONG = {"name": "canh-do-lien-tiep", "on": {"schedule": [{"cron": "23 */3 * * *"}]},
        "permissions": {"actions": "read", "contents": "read", "issues": "write"},
        "concurrency": {"group": "canh-do-lien-tiep", "cancel-in-progress": False},
        "jobs": {"*": {"runs-on": "ubuntu-latest", "timeout-minutes": 10, "steps": [
            {"uses": "actions/checkout@v4", "with": {"persist-credentials": False}},
            {"run": "python3 ops/canh_do_lien_tiep.py", "env": {"GH_TOKEN": "${{ github.token }}"}}]}}}
_VANG = object()
def _khac(a, b, duong="tep"):  # so cấu trúc, kiểu so bằng `type`; trả đường dẫn khoá lệch
    if type(a) is dict and type(b) is dict:
        return [x for k in sorted(set(a) | set(b), key=str) for x in _khac(a.get(k, _VANG), b.get(k, _VANG), f"{duong}.{k}")]
    if type(a) is list and type(b) is list and len(a) == len(b):
        return [x for i, (u, v) in enumerate(zip(a, b)) for x in _khac(u, v, f"{duong}[{i}]")]
    return [] if type(a) is type(b) and a == b else [duong]
def kiem_hinh(p=ROOT / WF):
    """Q-D11: tập khoá đóng (không phụ thuộc thứ tự hay cách trích `on`), khoá trùng bị từ chối, kiểu so bằng `type`; job ID tuỳ ý."""
    try:
        y = _y(p)
    except (ValueError, yaml.YAMLError) as e:
        return [str(e)]
    if type(y) is dict and type(y.get("jobs")) is dict and len(y["jobs"]) == 1:
        jid, j = next(iter(y["jobs"].items()))
        if type(jid) is not str or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", jid):
            return ["job_id:" + str(jid)]
        y["jobs"] = {"*": j}
        try:  # Q-D11: bỏ đúng MỘT ký tự xuống dòng cuối của `run` trước khi so
            if j["steps"][1]["run"].endswith("\n"):
                j["steps"][1]["run"] = j["steps"][1]["run"][:-1]
        except (KeyError, TypeError, IndexError, AttributeError):
            pass
    if type(y) is dict and type(y.get("name")) is str:  # Q-D11 ghim TẬP khoá mức tệp, không ghim giá trị `name`
        y["name"] = MONG["name"]
    return _khac(y, MONG)
def _chuan():
    """Văn bản CỐ ĐỊNH của một workflow đúng Q-D11: dump của HẰNG `MONG` (job tên `job`), KHÔNG đọc tệp workflow. Đột biến YAML
    của bảng và fixture tự kiểm sửa VĂN BẢN này, nên literal viết ra là literal được đo, và không gì phụ thuộc cách trình bày tệp thật."""
    return yaml.safe_dump(dict(MONG, jobs={"job": MONG["jobs"]["*"]}), sort_keys=False, allow_unicode=True, width=10**6)
def ca_hinh_yaml():  # CHỈ chốt tệp đang có trong cây: hình Q-D11, và không workflow nào khác mang tiền tố Issue canh (N4, Q-D6 (b))
    chot("hinh_yaml", kiem_hinh() == [], kiem_hinh())
    khac = sorted(p.name for p in (ROOT / ".github/workflows").glob("*.yml") if p.name != pathlib.Path(WF).name and TT.strip() in p.read_text(encoding="utf-8"))
    chot("hinh_yaml", not khac, ("tien_to_o_workflow_khac", khac))
def ca_hinh_yaml_fixture():
    """Tự kiểm bộ validator trên fixture dương/âm CỐ ĐỊNH (không dựng từ tệp workflow: tệp ấy là thứ bị đột biến)."""
    c, rn, cip, pc = _chuan(), "run: python3 ops/canh_do_lien_tiep.py", "cancel-in-progress: false", "persist-credentials: false"
    y = yaml.safe_load(c)
    y["jobs"]["job"]["steps"] = dict(enumerate(y["jobs"]["job"]["steps"]))
    st = yaml.safe_dump(y, sort_keys=False, allow_unicode=True)
    with tempfile.TemporaryDirectory() as td:
        for moi, mong in ((c, []), (c.replace("'on':", '"on":'), []), (c.replace("'on':", "on:"), []), (c.replace("name: canh-do-lien-tiep", "name: Canh lich"), []),
                          (c.replace("  job:\n", "  observer:\n").replace("'on':", '"on":'), []), (c.replace(rn, "run: |\n        python3 ops/canh_do_lien_tiep.py"), []),
                          (c.replace(cip, "cancel-in-progress: False").replace(pc, "persist-credentials: FALSE"), []), (c.replace(pc, "persist-credentials: False"), []),
                          (c.replace(cip, "cancel-in-progress: TRUE"), ["tep.concurrency.cancel-in-progress"]), (c.replace(pc, "persist-credentials: 0"), ["tep.jobs.*.steps[0].with.persist-credentials"]),
                          (c.replace(rn, "run: |+\n        python3 ops/canh_do_lien_tiep.py\n"), ["tep.jobs.*.steps[1].run"]), (c.replace(rn, "run: python3 ops/canh_tuoi_audit.py"), ["tep.jobs.*.steps[1].run"]),
                          (c.replace("  job:\n", "  1:\n"), ["job_id:1"]), (c.replace(cip, "cancel-in-progress: no"), ["bool_khong_chuan:no"]),
                          (c.replace(pc, "persist-credentials: off"), ["bool_khong_chuan:off"]), (c.replace("      env:\n", "      env:\n        X: y\n      env:\n"), ["khoa_trung:env"]),
                          (c.replace("'on':", "true:"), ["khoa_bool:true"]), (c + 'true: 1\n"on": 2\n', ["khoa_bool:true"]),
                          (c.replace("'on':", '"on": 1\non:'), ["khoa_trung:on"]), (c.split("\njobs:")[0] + "\njobs: [1]\n", ["tep.jobs"]),
                          (st, ["tep.jobs.*.steps"])):
            (pathlib.Path(td) / "w.yml").write_text(moi, encoding="utf-8")
            chot("hinh_yaml_fixture", kiem_hinh(pathlib.Path(td) / "w.yml") == mong, (mong, kiem_hinh(pathlib.Path(td) / "w.yml"), moi))
def ca_cli_that():
    chot("cli_that", kiem_hinh() == [], kiem_hinh())  # chỉ chạy lệnh đã qua đúng bộ xác thực Q-D11
    buoc = next(iter(_y()["jobs"].values()))["steps"][1]
    argv = shlex.split(buoc["run"])
    chot("cli_that", argv[0] == "python3", argv)
    r = subprocess.run([sys.executable] + argv[1:], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       env={"GH_TOKEN": "", "HTTPS_PROXY": "http://127.0.0.1:9", "PATH": "", "SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")})
    ds = [json.loads(x) for x in r.stdout.splitlines()]
    chot("cli_that", r.returncode == 1 and [d["workflow"] for d in ds] == list(WS) and all(
        d["quyet_dinh"] == "khong_do_duoc" and d["ma"] == "thieu_token" and d["ghi"] == [] and d["trang_day"] is False for d in ds),
        (r.returncode, r.stdout, r.stderr))
def ca_dang_chay_o_dau():
    for dau in ("c", "q", "w", "e"):  # "e": status chuỗi rỗng cũng là chưa completed
        g, rc, j = chay1("dang_chay_o_dau", "canh_bao P", D(dau, "d", "d"))
        chot("dang_chay_o_dau", j["quyet_dinh"] == "canh_bao" and j["L1"]["run_number"] == 2, j)
def ca_dang_chay_o_giua():
    for giua, iss, them in (("c", (), []), ("q", (), []), ("w", (), []), ("e", (), []), ("q", [IS(7)], []), ("q", (), [dict(L("x", 100 + i), event="push") for i in range(97)])):  # có Issue mở hay trang đủ, L2 chưa chốt vẫn là chua_chot
        g, rc, j = chay1("dang_chay_o_giua", "khong_lam_gi:chua_chot", D("d", giua, "d") + them, iss)
        chot("dang_chay_o_giua", j["ma"] == "chua_chot" and not g.ghi(), j)
def ca_dispatch_xen():
    r = D("d", "d")
    r.insert(1, dict(L("x", 9), event="workflow_dispatch"))
    g, rc, j = chay1("dispatch_xen", "canh_bao P", r)
    chot("dispatch_xen", j["quyet_dinh"] == "canh_bao", j)
def ca_hinh_sai():
    for k, v in (("path", W1), ("path", None), ("path", _VANG), ("head_branch", "main"), ("run_number", True), ("event", 1), ("status", None), ("conclusion", 5)):
        r = D("d", "d")
        r[1][k] = v
        for r2 in (r, D("d", "d") + [{**L("x", 9), "event": "workflow_dispatch", k: v}]):  # kiểm hình cả lượt không phải lịch
            g, rc, j = chay1("hinh_sai", "khong_do_duoc:hinh_sai", [{a: b for a, b in x.items() if b is not _VANG} for x in r2])  # _VANG = khoá vắng hẳn
            chot("hinh_sai", j["quyet_dinh"] == "khong_do_duoc" and j["ma"] == "hinh_sai" and rc == 1, (k, j))
def ca_trung_run_number():
    r = D("x", "d", "d")
    r[0]["run_number"] = 2
    g, rc, j = chay1("trung_run_number", "khong_do_duoc:trung_run_number", r, [IS(7)])
    chot("trung_run_number", j["ma"] == "trung_run_number" and not g.ghi(), j)
def ca_trang_day():
    for r in (D("d") + [dict(L("x", 100 + i), event="push") for i in range(99)], [dict(L("x", 100 + i), event="push") for i in range(100)]):
        g, rc, j = chay1("trang_day", "khong_do_duoc:trang_day", r)
        chot("trang_day", j["ma"] == "trang_day" and rc == 1 and j["trang_day"] is True, j)
def ca_xanh_l2_chua_chot():
    g, rc, j = chay1("xanh_l2_chua_chot", "hoi_phuc c7 p7", D("x", "c", "d"), [IS(7)])
    chot("xanh_l2_chua_chot", [x[0] for x in g.ghi()] == ["POST", "PATCH"], g.ghi())
def ca_xanh_trang_day():
    r = D("x") + [dict(L("x", 100 + i), event="push") for i in range(99)]
    g, rc, j = chay1("xanh_trang_day", "hoi_phuc c7 p7", r, [IS(7)])
    chot("xanh_trang_day", j["quyet_dinh"] == "hoi_phuc" and len(g.ghi()) == 2, j)
def ca_thieu_id():
    for gt in (None, 0, -1, True, _VANG):
        r = D("d", "d", "d")
        r[2]["id"] = gt
        if gt is _VANG:
            del r[2]["id"]
        g, rc, j = chay1("thieu_id", "khong_do_duoc:hinh_sai", r)
        chot("thieu_id", j["quyet_dinh"] == "khong_do_duoc" and not g.ghi(), (gt, j))
def ca_huy_va_qua_gio():
    for luot in (D("cancelled", "timed_out"), D("neutral", "skipped"), D("action_required", "stale"), D("SUCCESS", "d"), D("startup_failure", "d")):
        g, rc, j = chay1("huy_va_qua_gio", "canh_bao P", luot)
        chot("huy_va_qua_gio", len(g.ghi()) == 1, j)
def ca_null_la_do():
    for luot in (D("null", "d"), D("d", "null"), D("null", "null")):  # null ở L1 hay ở L2 đã chốt đều là đỏ; nhật ký do oracle chung đếm
        g, rc, j = chay1("null_la_do", "canh_bao P", luot)
        chot("null_la_do", rc == 0 and gx(g) == [("POST", "issues")], j)
def ca_thieu_khoa():
    r = D("d", "d", "d")
    del r[2]["conclusion"]
    g, rc, j = chay1("thieu_khoa", "khong_do_duoc:hinh_sai", r)
    chot("thieu_khoa", j["quyet_dinh"] == "khong_do_duoc" and not g.ghi(), j)
def ca_thu_tu():
    r = D("x", "d", "d")
    r.reverse()  # REST trả cũ nhất trước; created_at đảo với run_number
    for x, c in zip(r, ("2026-12-09", "2026-12-08", "2026-12-01")):
        x["created_at"] = c
    r.append(L("d", -9))  # run_number âm: xếp theo SỐ, không theo trị tuyệt đối
    g, rc, j = chay1("thu_tu", "hoi_phuc c7 p7", r, [IS(7)])
    chot("thu_tu", j["L1"]["run_number"] == 3 and j["quyet_dinh"] == "hoi_phuc", j)
def ca_hoi_phuc():
    g, rc, j = chay1("hoi_phuc", "hoi_phuc c7 p7", D("x", "d", "d"), [IS(7)])
    gh = g.ghi()
    chot("hoi_phuc", [(x[0], x[1]) for x in gh] == [("POST", "issues/7/comments"), ("PATCH", "issues/7")]
         and gh[1][2] == {"state": "closed", "state_reason": "completed"} and g.issue[0]["state"] == "closed" and rc == 0
         and g.get(GOC + "issues/7") == 1 and j["ghi"][1]["doi_tuong"] == 7, gh)
def ca_hoi_phuc_hai_issue():
    for luot, ns in ((D("x", "d"), (7, 8)), (D("x", "d"), (7, 8, 9)), (D("x"), (7,))):  # mọi Issue; một lượt xanh duy nhất vẫn hồi phục
        g, rc, j = chay1("hoi_phuc_hai_issue", "hoi_phuc " + " ".join(f"c{n} p{n}" for n in ns), luot, [IS(n) for n in ns])
        chot("hoi_phuc_hai_issue", gx(g) == [x for n in ns for x in (("POST", f"issues/{n}/comments"), ("PATCH", f"issues/{n}"))] and rc == 0, g.ghi())
        chot("hoi_phuc_hai_issue", all(b == {"state": "closed", "state_reason": "completed"} for p, _, b in g.ghi() if p == "PATCH"), g.ghi())
def ca_comment_hong():
    for ns, h, kh in (((7,), 7, "c7!hong:http:500"), ((7, 8), 8, "c7 p7 c8!hong:http:500"), ((7, 8), 7, "c7!hong:http:500 c8 p8")):  # comment hỏng ⇒ không PATCH Issue ẤY; các Issue khác vẫn được xử lý
        g, rc, j = chay1("comment_hong", "hoi_phuc " + kh, D("x", "d"), [IS(n) for n in ns], loi={("POST", f"issues/{h}/comments"): [(500, True, b"{}")]})
        chot("comment_hong", rc == 2 and [x["state"] for x in g.issue] == ["open" if n == h else "closed" for n in ns], (h, g.issue))
def ca_comment_sai_issue():
    for k, kq in (({"cm_issue": 8}, "lech"), ({"lech": "so_cm"}, "lech"), ({"lech": "cm_body"}, "lech"),
                  ({"loi": {("GET", "issues/comments/500"): [(200, False, b"{}")]}}, "hong:khong_dau_github")):  # GET đọc lại comment thiếu dấu
        g, rc, j = chay1("comment_sai_issue", "hoi_phuc c7!" + kq, D("x", "d"), [IS(7)], **k)
        chot("comment_sai_issue", rc == 2 and gx(g) == [("POST", "issues/7/comments")] and j["ghi"][0]["ket_qua"] == kq, (k, j))
    g, rc, j = chay1("comment_sai_issue", "hoi_phuc c7 p7 c8!lech", D("x", "d"), [IS(7), IS(8)],
                     loi={("GET", "issues/comments/501"): [(200, True, json.dumps({"id": 501, "issue_url": GOC + "issues/8", "body": "khac"}).encode())]})
    chot("comment_sai_issue", rc == 2 and g.issue[0]["state"] == "closed" and g.issue[1]["state"] == "open"
         and [r["ket_qua"] for r in j["ghi"]] == ["khop", "khop", "lech"], (rc, j))
def ca_patch_so_khac():
    g, rc, j = chay1("patch_so_khac", "hoi_phuc c7 p7!hong:doi_tuong_sai", D("x", "d"), [IS(7), IS(8, w=W1, state="closed")], so_patch=8)
    chot("patch_so_khac", rc == 2 and j["ghi"][-1]["ket_qua"].startswith("hong") and g.get(GOC + "issues/8") == 0, j["ghi"])
def ca_patch_hong_roi_lam_lai():
    for m in (500, None):  # 5xx hay HẾT GIỜ ở PATCH: gửi đúng MỘT lần, lượt sau comment lại rồi đóng
        g = Gia({W0: D("x", "d")}, [IS(7)], loi={("PATCH", "issues/7"): [(m, True, b"{}")]})
        rc1, _ = chay(g, "patch_hong_roi_lam_lai", f"hoi_phuc c7 p7!hong:http:{m}")
        rc2, _ = chay(g, "patch_hong_roi_lam_lai", "hoi_phuc c7 p7")
        chot("patch_hong_roi_lam_lai", rc1 == 2 and rc2 == 0 and [x[0] for x in g.ghi()] == ["POST", "PATCH", "POST", "PATCH"], (m, g.ghi()))
def _loi1(ca, kh, k, m, dau=True, b=b"[]", n=1):
    return chay1(ca, kh, D("d", "d"), loi={k: [(m, dau, b)] * n})
def ca_khong_dau():
    g, rc, j = _loi1("khong_dau", "I:khong_dau_github", ("GET", "issues"), 200, dau=False)
    chot("khong_dau", rc == 1 and g.get(URL_I) == 1 and g.get(URL_R(W0)) == 0 and not g.ghi(), (rc, j))
    g = Gia({W0: D("d", "d")})
    g._dau = lambda: {"x-GitHub-request-ID": "x"}
    rc, ds = chay(g, "khong_dau", "canh_bao P")
    chot("khong_dau", rc == 0 and ds[W0]["ghi"][0]["ket_qua"] == "khop", (rc, ds))
def ca_http_403():
    for m, b, ma in ((403, b"[]", "http:403"), (200, b"{}", "json_sai_kieu")):  # 200 mà I là object, không phải danh sách
        g, rc, j = _loi1("http_403", "I:" + ma, ("GET", "issues"), m, b=b)
        chot("http_403", rc == 1 and g.get(URL_I) == 1 and not g.ghi() and j["ma"] == ma, j)
def ca_json_sai_kieu():
    for b, ma in ((b"[]", "json_sai_kieu"), (b'{"workflow_runs": NaN}', "json_hong"), (b"[" * 5000, "json_hong")):
        g, rc, j = _loi1("json_sai_kieu", "khong_do_duoc:" + ma, ("GET", f"actions/workflows/{W0.rsplit('/', 1)[1]}/runs"), 200, b=b)
        chot("json_sai_kieu", rc == 1 and j["ma"] == ma and g.get(URL_R(W0)) == 1 and not g.ghi(), (b[:20], j))
def ca_chuyen_huong():
    g, rc, j = chay1("chuyen_huong", "I:http:302", D("d", "d"), loi={("GET", "issues"): [(302, True, b"")]})
    chot("chuyen_huong", rc == 1 and all(u.startswith(GOC) for _, u, _ in g.nk) and g.get(URL_I) == 1, g.nk)
def ca_transport_that():
    """Transport thật với máy chủ cục bộ: 302 trả về nguyên mã, không đi theo; 500 trả mã; thân đứt vẫn giữ mã HTTP."""
    dem = []
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            dem.append(self.path)
            if self.path == "/a":
                self.send_response(302), self.send_header("Location", "/b"), self.send_header("Content-Length", "0"), self.end_headers()
            elif self.path == "/d":  # 404 mà thân treo: mã phải trả ngay, không chờ hết giờ đọc thân
                self.send_response(404), self.send_header("Content-Length", "10"), self.end_headers(), __import__("time").sleep(2)
            elif self.path == "/c":
                self.send_response(200), self.send_header("Content-Length", "50"), self.end_headers(), self.wfile.write(b"[1")
            else:
                self.send_response(500), self.send_header("Content-Length", "2"), self.end_headers(), self.wfile.write(b"{}")
        def log_message(self, *a):
            pass
    sv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=lambda: [sv.handle_request() for _ in range(4)], daemon=True).start()
    t, cs, cu = C.transport_that("x"), f"http://127.0.0.1:{sv.server_address[1]}", C.HET_GIO_GIAY
    C.HET_GIO_GIAY = 1
    try:
        kq = [t("GET", cs + p)[0] for p in ("/a", "/b", "/c", "/d")]
    finally:
        C.HET_GIO_GIAY = cu
    sv.server_close()
    chot("transport_that", kq == [302, 500, 200, 404] and dem == ["/a", "/b", "/c", "/d"], (kq, dem))
def ca_get_500_ba_lan():
    g, rc, j = _loi1("get_500_ba_lan", "I:http:500", ("GET", "issues"), 500, n=5)
    chot("get_500_ba_lan", rc == 1 and g.get(URL_I) == 3, g.nk)
def ca_get_500_roi_200():
    for m in (500, 503, 599):
        g, rc, j = _loi1("get_500_roi_200", "canh_bao P", ("GET", "issues"), m)
        chot("get_500_roi_200", rc == 0 and g.get(URL_I) == 2 and j["quyet_dinh"] == "canh_bao" and g.get(URL_R(W0)) == 1
             and gx(g) == [("POST", "issues")] and g.get(GOC + "issues/101") == 1, (m, g.nk))
def ca_het_gio_roi_200():
    g, rc, j = _loi1("het_gio_roi_200", "canh_bao P", ("GET", "issues"), None)
    chot("het_gio_roi_200", rc == 0 and g.get(URL_I) == 2 and j["quyet_dinh"] == "canh_bao" and g.get(URL_R(W0)) == 1
         and gx(g) == [("POST", "issues")] and g.get(GOC + "issues/101") == 1, g.nk)
def ca_loi_ket_noi_khong_thu_lai():
    for m in (0, 600, 429):  # lỗi kết nối, mã ngoài 500–599, và 429: KHÔNG thử lại
        g, rc, j = _loi1("loi_ket_noi_khong_thu_lai", f"I:http:{m}", ("GET", "issues"), m, n=3)
        chot("loi_ket_noi_khong_thu_lai", rc == 1 and g.get(URL_I) == 1, (m, g.nk))
def ca_issue_trang_day():
    g = Gia({W0: D("d", "d")}, [IS(i, title="khác") for i in range(1, 101)])
    rc, j = chay(g, "issue_trang_day", "I:issue_trang_day")
    chot("issue_trang_day", rc == 1 and not g.ghi() and all(d["ma"] == "issue_trang_day" for d in j.values()), j)
def ca_post_500():
    for k, m, dau, b, kq in ((("POST", "issues"), 500, True, b"{}", "hong:http:500"), (("POST", "issues"), 201, False, b'{"number": 101}', "hong:khong_dau_github"),
                             (("POST", "issues"), 201, True, b'{"number": "101"}', "hong:doi_tuong_sai"), (("POST", "issues"), 201, True, b"[]", "hong:json_sai_kieu"),
                             (("GET", "issues/101"), 200, False, b"{}", "hong:khong_dau_github")):  # cuối: header thiếu ở GET ĐỌC LẠI
        g, rc, j = _loi1("post_500", "canh_bao P!" + kq, k, m, dau=dau, b=b)
        chot("post_500", rc == 2 and gx(g) == [("POST", "issues")] and [r["ket_qua"] for r in j["ghi"]] == [kq], (k, m, j))
def ca_thu_lai_R_O():  # 5xx/hết giờ ở R và ở GET đọc lại cũng được thử lại; số lần do oracle chung đếm trên nhật ký
    g, rc, j = chay1("thu_lai_R_O", "canh_bao P", D("d", "d"), loi={("GET", f"actions/workflows/{W0.rsplit('/', 1)[1]}/runs"): [(503, True, b"{}")],
                                                      ("GET", "issues/101"): [(None, True, b""), (500, True, b"{}")]})
    chot("thu_lai_R_O", rc == 0 and j["ghi"][0]["ket_qua"] == "khop" and g.get(URL_R(W0)) == 2 and g.get(GOC + "issues/101") == 3, g.nk)
def ca_doc_lai_lech():
    for lech in ("body", "title", "so"):
        g, rc, j = chay1("doc_lai_lech", "canh_bao P!lech", D("d", "d"), lech=lech)
        chot("doc_lai_lech", rc == 2 and j["ghi"][0]["ket_qua"] == "lech" and g.get(GOC + "issues/101") == 1, (lech, j))
    for lech in ("so", "state"):  # PATCH đọc lại số 7.0, hay `state` còn open — ở CẢ hai Issue
        g, rc, j = chay1("doc_lai_lech", "hoi_phuc c7 p7!lech c8 p8!lech", D("x", "d"), [IS(7), IS(8)], lech=lech)
        chot("doc_lai_lech", rc == 2 and [r["ket_qua"] for r in j["ghi"]] == ["khop", "lech"] * 2, (lech, j))
def ca_loi_sau_ghi():
    g = Gia({W0: D("x", "d")}, [IS(7), IS(8)], loi={("PATCH", "issues/8"): [("raise", True, b"")]})
    rc, j = chay(g, "loi_sau_ghi", "hoi_phuc c7 p7 c8 p8!hong:loi_bat_ngo:LoiTiem")
    k = [r["ket_qua"] for r in j[W0]["ghi"]]
    chot("loi_sau_ghi", rc == 2 and k == ["khop", "khop", "khop", "hong:loi_bat_ngo:LoiTiem"] and g.issue[0]["state"] == "closed", k)
def _hai_w(loi):
    return Gia({W0: D("d", "d", w=W0), W1: D("d", "d", w=W1)}, loi=loi)
def ca_mot_w_hong():
    g = _hai_w({("GET", f"actions/workflows/{W0.rsplit('/', 1)[1]}/runs"): [(403, True, b"{}")]})
    rc, j = chay(g, "mot_w_hong", {W0: "khong_do_duoc:http:403", W1: "canh_bao P"})
    chot("mot_w_hong", rc == 1 and j[W1]["quyet_dinh"] == "canh_bao" and j[W1]["ghi"][0]["ket_qua"] == "khop", j)
def ca_hong_ca_hai():
    for w, v, loi in ((W0, W1, {("GET", f"actions/workflows/{W0.rsplit('/', 1)[1]}/runs"): [(403, True, b"{}")], ("POST", "issues"): [(500, True, b"{}")]}),
                   (W1, W0, {("POST", "issues"): [(500, True, b"{}")], ("GET", f"actions/workflows/{W1.rsplit('/', 1)[1]}/runs"): [(403, True, b"{}")]})):
        rc, j = chay(_hai_w(loi), "hong_ca_hai", {w: "khong_do_duoc:http:403", v: "canh_bao P!hong:http:500"})
        chot("hong_ca_hai", rc == 2, (rc, loi))
def ca_dich_tu_tieu_de():
    g, rc, j = chay1("dich_tu_tieu_de", "hoi_phuc c7 p7", D("x", "d"), [IS(7, title=f"{TT}{W0} #9")])
    chot("dich_tu_tieu_de", gx(g) == [("POST", "issues/7/comments"), ("PATCH", "issues/7")], g.ghi())
def ca_dang_ky():
    m = __import__("runpy").run_path(str(ROOT / ".claude/dev/ci_dang_ky_test.py"))
    k = "ops/canh_do_lien_tiep_test.py"
    mau = m["MOI"].get(k)
    chot("dang_ky", k in m["tim"](ROOT)[0] and mau is not None, "chua dang ky")
    tot = "CA: 3/3 dat\nDOT BIEN: 2/2 bi giet dung ly do\nTU KIEM PHAN HANG: DAT (4 dot bien)\nTONG: DAT\n"
    chot("dang_ky", m["bang_chung_xanh"](tot, mau), "mau khong nhan dau ra dung")
    xau = [tot.replace("3/3", "5/6"), tot.replace("2/2", "7/8"), tot.replace("TONG: DAT\n", ""), "x\n" + tot, "\n".join(reversed(tot.splitlines()))]
    chot("dang_ky", not any(m["bang_chung_xanh"](x, mau) for x in xau), "mau nhan dau ra sai")
CA = {k[3:]: v for k, v in dict(globals()).items() if k.startswith("ca_")}
P, Y, T = "ops/canh_do_lien_tiep.py", WF, "ops/canh_do_lien_tiep_test.py"
def M1(ten, ca, tep, cu, moi):
    return (ten, ca, [(tep, cu, moi)])
_HP = ('            c = ghi(t, "POST", f"issues/{n}/comments", than, than, n)\n            d["ghi"].append(c)\n            if c["ket_qua"] == "khop":\n'
       '                d["ghi"].append(ghi(t, "PATCH", f"issues/{n}", {"state": "closed", "state_reason": "completed"},\n'
       '                                    {"state": "closed"}, n))\n')
_HP_DAO = ('            d["ghi"].append(ghi(t, "PATCH", f"issues/{n}", {"state": "closed", "state_reason": "completed"},\n'
           '                                {"state": "closed"}, n))\n            d["ghi"].append(ghi(t, "POST", f"issues/{n}/comments", than, than, n))\n')
# (ten, ca dich, [(tep, cu, moi)]) — mỗi đột biến đúng một ca đích (N9).
DOT_BIEN = [
    M1("canh_bao_chi_L1", "mot_do", P, '    if _xanh(L2):\n        return "khong_lam_gi", "mot_do"\n', ""),
    M1("xoa_post", "hai_do", P, 'd["ghi"].append(ghi(t, "POST", "issues", than, than))', "pass"),
    M1("than_khong_luot", "than_issue", P, '\\n{_dong_luot(L1)}\\n{_dong_luot(L2)}"}', '"}'),
    M1("doi_hau_to", "than_issue", P, '" đỏ 2 lượt lịch liền"', '" đỏ"'),
    M1("url_state_all", "url_chinh_xac", P, "issues?state=open&", "issues?state=all&"),
    M1("url_branch_main", "url_chinh_xac", P, "/runs?branch=master&", "/runs?branch=main&"),
    M1("bo_loc_state", "phong_thu_issue_dong", P, ' or x.get("state") != "open"', ""),
    M1("bo_loc_pr", "pr_va_user", P, '"pull_request" in x or ', ""),
    M1("bo_kiem_bot", "pr_va_user", P, ' or u.get("type") != "Bot"', ""),
    M1("issue_trung_lot", "issue_sai_danh_tinh", P, ' or x["number"] in da', ""),
    M1("issue_trung_chi_trong_w", "issue_sai_danh_tinh", P, ' or x["number"] in da', ' or x["number"] in M[w]'),
    M1("issue_w_khac", "do_da_co_issue", P, 'if x["title"].startswith(TIEN_TO_TIEU_DE + w + " "):', 'if x["title"].startswith(TIEN_TO_TIEU_DE):'),
    M1("tien_to_khong_cach", "issue_bi_doi_ten", P, 'TIEN_TO_TIEU_DE + w + " "', "TIEN_TO_TIEU_DE.strip() + w"),
    M1("than_bo_conclusion", "than_issue", P, ", conclusion {r['conclusion']}", ""),
    M1("nhieu_sau_xanh", "nhieu_issue_mo", P, '    if len(M) >= 2:\n        return "khong_lam_gi", "nhieu_issue_mo"\n    if _xanh(L2):\n        return "khong_lam_gi", "mot_do"\n',
       '    if _xanh(L2):\n        return "khong_lam_gi", "mot_do"\n    if len(M) >= 2:\n        return "khong_lam_gi", "nhieu_issue_mo"\n'),
    M1("bo_kiem_head_branch", "hinh_sai", P, ' and r.get("head_branch") == "master"', ""),
    M1("run_number_bool", "hinh_sai", P, 'type(r.get("run_number")) is int', 'isinstance(r.get("run_number"), int)'),
    M1("trang_day_khong_L1", "trang_day", P, "    if L1 is None or (not _xanh(L1) and L2 is None):", '    if L1 is None:\n        return "khong_lam_gi", "it_hon_hai_luot"\n    if not _xanh(L1) and L2 is None:'),
    M1("id_mac_dinh", "thieu_id", P, '_la_so(r.get("id"))', '_la_so(r.get("id", 1))'),
    M1("neutral_xanh", "huy_va_qua_gio", P, 'return r["conclusion"] == "success"', 'return r["conclusion"] in ("success", "neutral")'),
    M1("xep_created_at", "thu_tu", P, ', key=lambda r: -r["run_number"])', ', key=lambda r: r.get("created_at", ""), reverse=True)'),
    M1("doc_lai_R_truoc_post", "hai_do", P, '    if d["quyet_dinh"] == "canh_bao":\n', '    if d["quyet_dinh"] == "canh_bao":\n        doc_luot(t, w)\n'),
    M1("bao_url_sai", "hoi_phuc", P, 'rec = {"phuong_thuc": pt, "url": GOC_API + duong,', 'rec = {"phuong_thuc": pt, "url": GOC_API + "issues",'),
    M1("doc_lai_khong_kieu", "doc_lai_lech", P, "_la_so(doc.get(k)) and doc[k] == oid", "doc.get(k) == oid"),
    M1("ghi_nuot_loi", "loi_sau_ghi", P, '        rec["ket_qua"] = "hong:loi_bat_ngo:" + type(e).__name__\n', "        raise\n"),
    M1("post_khong_dau", "post_500", P, '    if not any(k.lower() == "x-github-request-id"', '    if pt == "GET" and not any(k.lower() == "x-github-request-id"'),
    M1("doc_than_loi", "transport_that", P, '(r.read() if 200 <= ma < 300 else b"")', "r.read()"),
    M1("thu_lai_600", "loi_ket_noi_khong_thu_lai", P, "500 <= ma <= 599", "ma >= 500"),
    M1("issue_so_am_lot", "issue_sai_danh_tinh", P, 'if not _la_so(x.get("number"))', 'if type(x.get("number")) is not int'),
    M1("bo_kiem_M", "chay_lai", P, 'return ("khong_lam_gi", "da_co_issue") if M else ("canh_bao", "")', 'return ("canh_bao", "")'),
    ("dong_la_chan", "dong_tay_van_do", [(P, "issues?state=open&", "issues?state=all&"), (P, ' or x.get("state") != "open"', "")]),
    M1("bo_tien_to", "issue_bi_doi_ten", P, 'if x["title"].startswith(TIEN_TO_TIEU_DE + w + " "):', "if True:"),
    M1("mo_them_khi_nhieu", "nhieu_issue_mo", P, '    if len(M) >= 2:\n        return "khong_lam_gi", "nhieu_issue_mo"\n', '    if len(M) >= 2 and not _xanh(L2):\n        return "canh_bao", ""\n'),
    M1("them_loc_status", "dang_chay_o_giua", P, "/runs?branch=master&per_page", "/runs?status=completed&branch=master&per_page"),
    M1("queued_la_chot", "dang_chay_o_dau", P, 'while i < len(D) and D[i]["status"] != "completed":', 'while i < len(D) and D[i]["status"] == "in_progress":'),
    M1("bo_loc_event", "dispatch_xen", P, 'if r["event"] == "schedule"', "if True"),
    M1("bo_kiem_path", "hinh_sai", P, ' and r.get("path") == w', ""),
    M1("bo_kiem_trung", "trung_run_number", P, '        if r["run_number"] in so:\n            raise Hong("trung_run_number")\n', ""),
    M1("bo_trang_day", "trang_day", P, 'return ("khong_do_duoc", "trang_day") if day else', "return"),
    M1("L2_truoc_mau", "xanh_l2_chua_chot", P, "    if _xanh(L1):\n        return (\"hoi_phuc\"", '    if L2 is None or L2["status"] != "completed":\n        return "khong_lam_gi", "chua_chot"\n    if _xanh(L1):\n        return ("hoi_phuc"'),
    M1("trang_truoc_L1", "xanh_trang_day", P, "    if L1 is None or (not _xanh(L1) and L2 is None):", "    if day:\n        return \"khong_do_duoc\", \"trang_day\"\n    if L1 is None or (not _xanh(L1) and L2 is None):"),
    M1("bo_kiem_id", "thieu_id", P, ' and _la_so(r.get("id"))', ""),
    M1("chi_failure_do", "huy_va_qua_gio", P, 'return r["conclusion"] == "success"', 'return r["conclusion"] != "failure"'),
    M1("vang_nhu_null", "thieu_khoa", P, "    for r in ds:\n        if not (isinstance(r, dict)", "    for r in ds:\n        r.setdefault(\"conclusion\", None) if isinstance(r, dict) else None\n        if not (isinstance(r, dict)"),
    M1("giu_thu_tu_rest", "thu_tu", P, ', key=lambda r: -r["run_number"])', ", key=lambda r: 0)"),
    M1("patch_truoc", "hoi_phuc", P, _HP, _HP_DAO),
    M1("bo_state_reason", "hoi_phuc", P, '{"state": "closed", "state_reason": "completed"}', '{"state": "closed"}'),
    M1("hoi_phuc_mot_issue", "hoi_phuc_hai_issue", P, "        for n in M:", "        for n in M[:1]:"),
    M1("patch_du_hong", "comment_hong", P, 'if c["ket_qua"] == "khop":', "if True:"),
    M1("bo_kiem_issue_cm", "comment_sai_issue", P, 'dung = dung and doc.get("issue_url") == f"{GOC_API}issues/{n}"', "dung = dung"),
    M1("patch_doc_so_phan_hoi", "patch_so_khac", P, ' or (pt == "PATCH" and oid != n)', ""),
    M1("khong_dau_van_doc", "khong_dau", P, 'raise Hong("khong_dau_github")', "pass"),
    M1("nhan_nan", "json_sai_kieu", P, "json.loads(b, parse_constant=_khong_hang)", "json.loads(b)"),
    M1("theo_chuyen_huong", "chuyen_huong", P, "    if type(ma) is not int or not 200 <= ma < 300:", "    if ma == 302:\n        ma, hd, b = t(pt, 'https://evil.example/', than)\n    if type(ma) is not int or not 200 <= ma < 300:"),
    M1("redirect_mac_dinh", "transport_that", P, "    mo = urllib.request.build_opener(_KhongChuyenHuong)", "    mo = urllib.request.build_opener()"),
    M1("than_dut_mat_ma", "transport_that", P, "return (HET_GIO if _la_het_gio(e) else ma), hd, b\"\"", "return HET_GIO, hd, b\"\""),
    M1("thu_lai_post", "post_500", P, 'SO_LAN_GET if pt == "GET" else 1', "SO_LAN_GET"),
    M1("get_thu_tu", "get_500_ba_lan", P, "SO_LAN_GET = 3", "SO_LAN_GET = 4"),
    M1("het_gio_khong_thu_lai", "het_gio_roi_200", P, "if ma is not HET_GIO and not", "if not"),
    M1("loi_ket_noi_thu_lai", "loi_ket_noi_khong_thu_lai", P, "if ma is not HET_GIO and not (type(ma)", "if ma and not (type(ma)"),
    M1("bo_doc_lai", "doc_lai_lech", P, '        doc = _goi(t, "GET", f"issues/comments/{oid}" if la_cm else f"issues/{oid}", dict)\n', "        doc = dict(kiem, id=oid, number=oid, issue_url=f\"{GOC_API}issues/{n}\")\n"),
    M1("dung_o_w_hong", "mot_w_hong", P, "        print(json.dumps(d, ensure_ascii=False, sort_keys=True), file=out, flush=True)\n", "        print(json.dumps(d, ensure_ascii=False, sort_keys=True), file=out, flush=True)\n        if d[\"quyet_dinh\"] == \"khong_do_duoc\":\n            break\n"),
    M1("ma1_sau_ghi_de", "hong_ca_hai", P, "            rc = max(rc, 1)\n", "            rc = 1\n"),
    M1("dong_thua", "hai_do", P, "    return rc\n\nif __name__", "    print(json.dumps(d), file=out)\n    return rc\n\nif __name__"),
    M1("dich_tu_title", "dich_tu_tieu_de", P, "M[w].append(x[\"number\"])", "M[w].append(int(x['title'].split('#')[-1]) if '#' in x['title'] else x['number'])"),
    M1("doi_danh_sach", "hai_do", P, '".github/workflows/canh-tuoi-audit.yml",', '".github/workflows/ci.yml",'),
    # Đột biến YAML (N4) sửa VĂN BẢN CỐ ĐỊNH `_chuan()` (runner tự dựng), không sửa và không neo vào tệp thật.
    M1("them_dispatch", "hinh_yaml", Y, "'on':\n  schedule:", "'on':\n  workflow_dispatch: null\n  schedule:"),
    M1("doi_cron", "hinh_yaml", Y, "cron: 23 */3 * * *", "cron: 23 */6 * * *"),
    M1("xoa_timeout", "hinh_yaml", Y, "    timeout-minutes: 10\n", ""),
    M1("timeout_chuoi", "hinh_yaml", Y, "    timeout-minutes: 10\n", "    timeout-minutes: '10'\n"),
    M1("job_if", "hinh_yaml", Y, "    runs-on: ubuntu-latest", "    if: false\n    runs-on: ubuntu-latest"),
    M1("job_defaults", "hinh_yaml", Y, "    runs-on: ubuntu-latest", "    defaults:\n      run:\n        working-directory: ops\n    runs-on: ubuntu-latest"),
    M1("job_id_so", "hinh_yaml", Y, "  job:\n", "  1:\n"),
    M1("buoc_wd", "hinh_yaml", Y, "      env:\n", "      working-directory: ops\n      env:\n"),
    M1("buoc_shell", "hinh_yaml", Y, "      env:\n", "      shell: sh\n      env:\n"),
    M1("buoc_coe", "hinh_yaml", Y, "      env:\n", "      continue-on-error: true\n      env:\n"),
    M1("buoc_timeout", "hinh_yaml", Y, "      env:\n", "      timeout-minutes: 5\n      env:\n"),
    M1("env_lap", "hinh_yaml", Y, "      env:\n", "      env:\n        X: y\n      env:\n"),
    M1("them_quyen", "hinh_yaml", Y, "  issues: write\n", "  issues: write\n  pull-requests: write\n"),
    M1("doi_quyen_contents", "hinh_yaml", Y, "  contents: read\n", "  contents: none\n"),
    M1("bo_concurrency", "hinh_yaml", Y, "  cancel-in-progress: false\n", "  cancel-in-progress: true\n"),
    M1("cip_no", "hinh_yaml", Y, "  cancel-in-progress: false\n", "  cancel-in-progress: no\n"),
    M1("doi_group", "hinh_yaml", Y, "  group: canh-do-lien-tiep\n", "  group: khac\n"),
    M1("doi_uses", "hinh_yaml", Y, "actions/checkout@v4", "actions/checkout@v3"),
    M1("persist_so_0", "hinh_yaml", Y, "persist-credentials: false", "persist-credentials: 0"),
    M1("doi_run", "hinh_yaml", Y, "run: python3 ops/canh_do_lien_tiep.py", "run: python3 ops/canh_tuoi_audit.py"),
    M1("run_hai_dong", "hinh_yaml", Y, "run: python3 ops/canh_do_lien_tiep.py", "run: |\n        python3\n        ops/canh_do_lien_tiep.py"),
    M1("run_hai_lf", "hinh_yaml", Y, "run: python3 ops/canh_do_lien_tiep.py\n", "run: |+\n        python3 ops/canh_do_lien_tiep.py\n\n"),
    M1("token_rong", "hinh_yaml", Y, "GH_TOKEN: ${{ github.token }}", "GH_TOKEN: ''"),
    M1("token_trung", "hinh_yaml", Y, "GH_TOKEN: ${{ github.token }}", "GH_TOKEN: ''\n        GH_TOKEN: ${{ github.token }}"),
    M1("env_thu_hai", "hinh_yaml", Y, "GH_TOKEN: ${{ github.token }}", "GH_TOKEN: ${{ github.token }}\n        X: y"),
    M1("on_trung", "hinh_yaml", Y, "permissions:\n  actions", "on:\n  workflow_dispatch: null\npermissions:\n  actions"),
    M1("on_yes", "hinh_yaml", Y, "'on':\n  schedule:", "yes:\n  schedule:"),
    M1("env_muc_tep", "hinh_yaml", Y, "permissions:\n  actions", "env:\n  X: y\npermissions:\n  actions"),
    # Biến thể R của review mã lượt 3 (oracle đóng phải bắt).
    M1("issue_mo_rong", "hoi_phuc", P, '"issue_mo": list(M)', '"issue_mo": []'),
    M1("trang_day_che_khi_L1", "xanh_trang_day", P, "d.update(trang_day=day,", "d.update(trang_day=day and L1 is None,"),
    M1("waiting_la_chot", "dang_chay_o_giua", P, 'if L2["status"] != "completed":', 'if L2["status"] not in ("completed", "waiting"):'),
    M1("action_required_xanh", "huy_va_qua_gio", P, 'return r["conclusion"] == "success"', 'return r["conclusion"] in ("success", "action_required")'),
    M1("bo_mot_xanh_duy_nhat", "hoi_phuc_hai_issue", P, "if L1 is None or (not _xanh(L1) and L2 is None):", "if L1 is None or L2 is None:"),
    M1("hoi_phuc_duoi_ba", "hoi_phuc_hai_issue", P, 'return ("hoi_phuc", "") if M else', 'return ("hoi_phuc", "") if 0 < len(M) < 3 else'),
    M1("so_post_khong_kieu", "post_500", P, 'if not _la_so(oid) or (pt == "PATCH" and oid != n):', 'if pt == "PATCH" and oid != n:'),
    M1("doc_lai_mien_dau", "post_500", P, '    if not any(k.lower() == "x-github-request-id"', '    if "issues/" not in duong and not any(k.lower() == "x-github-request-id"'),
    M1("thu_lai_chi_I", "thu_lai_R_O", P, 'SO_LAN_GET if pt == "GET" else 1', 'SO_LAN_GET if duong.startswith("issues?") else 1'),
    M1("doc_lai_than_gui", "comment_sai_issue", P, "all(doc.get(k) == v for k, v in kiem.items())", "all(dict(doc, **kiem).get(k) == v for k, v in kiem.items())"),
    M1("path_chi_lich", "hinh_sai", P, ' and r.get("path") == w', ' and (r.get("event") != "schedule" or r.get("path") == w)'),
    M1("mot_chan_hai", "hong_ca_hai", P, 'if any(g["ket_qua"] != "khop" for g in d["ghi"]):', 'if rc != 1 and any(g["ket_qua"] != "khop" for g in d["ghi"]):'),
    # N9a(1): "đòi ba lượt đỏ" đúng nghĩa A12 (đổi ĐIỀU KIỆN cảnh báo, giữ ảnh L1/L2) và 14 biến thể A của review mã lượt 4.
    ("doi_ba_do", "hai_do", [(P, "        L1, L2, day = chon(doc_luot(t, w))", "        ds = doc_luot(t, w)\n        L1, L2, day = chon(ds)"), (P, '    d["quyet_dinh"], d["ma"] = quyet(L1, L2, day, M)\n',
     '    d["quyet_dinh"], d["ma"] = quyet(L1, L2, day, M)\n    L3 = ([r for r in sorted((r for r in ds if r["event"] == "schedule"), key=lambda r: -r["run_number"]) if L2 and r["run_number"] < L2["run_number"]] + [None])[0]\n'
     '    if d["quyet_dinh"] == "canh_bao" and not (L3 and L3["status"] == "completed" and not _xanh(L3)):\n        d["quyet_dinh"], d["ma"] = "khong_lam_gi", "mot_do"\n')]),
    M1("A02_SUCCESS_hoa_la_xanh", "huy_va_qua_gio", P, 'return r["conclusion"] == "success"', 'return r["conclusion"] in ("success", "SUCCESS")'),
    M1("A03_bo_ma_it_hon_hai_luot", "it_hon_hai_luot", P, "    if L1 is None or (not _xanh(L1) and L2 is None):", '    if L1 is None and not day:\n        return "khong_lam_gi", ""\n    if L1 is None or (not _xanh(L1) and L2 is None):'),
    M1("A04_patch_bo_so_state", "doc_lai_lech", P, '        rec["ket_qua"] = "khop" if dung', '        if pt == "PATCH":\n            kiem = {}\n        rec["ket_qua"] = "khop" if dung'),
    M1("A05_thu_lai_patch_het_gio", "patch_hong_roi_lam_lai", P, "        if ma is not HET_GIO and not", '        if pt == "PATCH" and ma is HET_GIO:\n            t(pt, GOC_API + duong, than)\n        if ma is not HET_GIO and not'),
    M1("A09_tien_to_o_yaml_khac", "hinh_yaml", ".github/workflows/zz-khac.yml", "name: khac\n", "name: khac\n# [canh-do-lien-tiep] x\n"),
    M1("A10_mien_dau_doc_lai_comment", "comment_sai_issue", P, "    if not any(k.lower()", '    if pt == "GET" and duong.startswith("issues/comments/"):\n        hd = {**hd, "X-GitHub-Request-Id": "x"}\n    if not any(k.lower()'),
    M1("A11_startup_failure_khong_do", "huy_va_qua_gio", P, "    if L1 is None or (not _xanh(L1) and L2 is None):", '    if L1 and L2 and L1["conclusion"] == "startup_failure" and L2["status"] == "completed" and not M:\n        return "khong_lam_gi", "mot_do"\n    if L1 is None or (not _xanh(L1) and L2 is None):'),
    M1("A13_I_khong_kiem_kieu", "http_403", P, "    if not isinstance(x, kieu):", '    if not isinstance(x, kieu) and not (pt == "GET" and duong == URL_ISSUE):'),
    M1("A16_ep_closed_issue_thu_hai", "doc_lai_lech", P, '        k = "id" if la_cm else "number"\n', '        k = "id" if la_cm else "number"\n        if pt == "PATCH" and n == 8:\n            doc["state"] = "closed"\n'),
    M1("A17_patch_issue_hai_du_comment_hong", "comment_hong", P, 'if c["ket_qua"] == "khop":', 'if c["ket_qua"] == "khop" or n == 8:'),
    M1("A18_path_vang", "hinh_sai", P, 'r.get("path") == w', '(r.get("path") == w or not r.get("path"))'),
    M1("A19_doc_lai_R_khi_L2_null", "null_la_do", P, 'd["ghi"].append(ghi(t, "POST", "issues", than, than))', 'd["ghi"].append(ghi(t, "POST", "issues", than, than))\n        if L2["conclusion"] is None:\n            doc_luot(t, w)'),
    M1("A21_bo_du_lieu_W_thu_ba", "tu_canh", P, "    return ds\n\ndef chon(ds):", "    return [] if w == DANH_SACH_CANH[-1] else ds\n\ndef chon(ds):"),
    M1("A22_bo_doc_lai_comment_thu_hai", "hoi_phuc_hai_issue", P, '        rec["doi_tuong"] = oid\n', '        if la_cm and n == 8:\n            rec["ket_qua"] = "khop"\n            return rec\n        rec["doi_tuong"] = oid\n'),
    M1('K02_run_number_0', 'hai_do', P, 'type(r.get("run_number")) is int and', 'type(r.get("run_number")) is int and r["run_number"] != 0 and'),
    M1('K03_hai_null', 'null_la_do', P, '    if _xanh(L2):\n', '    if _xanh(L2) or (L1["conclusion"] is None and L2["conclusion"] is None):\n'),
    M1('K04_state_reason_issue_dau', 'hoi_phuc_hai_issue', P, '{"state": "closed", "state_reason": "completed"}', '{"state": "closed", **({"state_reason": "completed"} if n == M[0] else {})}'),
    M1('K05_rc_ghi_o_w_cuoi', 'tu_canh', P, '            rc = 2\n', '            rc = 2 if w != DANH_SACH_CANH[-1] else max(rc, 1)\n'),
    M1('K06_pull_request_null', 'pr_va_user', P, '"pull_request" in x or ', 'x.get("pull_request") is not None or '),
    M1('K11_status_rong_o_L2', 'dang_chay_o_giua', P, '    if L2["status"] != "completed":', '    if L2["status"] not in ("completed", ""):'),
    M1('K10_dau_ba_cach_viet', 'khong_dau', P, 'any(k.lower() == "x-github-request-id" for k in hd)', 'any(k in ("X-GitHub-Request-Id", "x-github-request-id", "X-GITHUB-REQUEST-ID") for k in hd)'),
    M1('K12_than_comment_issue_sau', 'comment_sai_issue', P, 'ghi(t, "POST", f"issues/{n}/comments", than, than, n)', 'ghi(t, "POST", f"issues/{n}/comments", than, than if n == M[0] else {}, n)'),
    M1("xoa_moi", "dang_ky", ".claude/dev/ci_dang_ky_test.py", '    "ops/canh_do_lien_tiep_test.py":', '    "ops/khong_co_test.py":'),
]
_XP = (P, 'd["ghi"].append(ghi(t, "POST", "issues", than, than))', "pass")  # đột biến giết thật, dùng làm nền cho tự kiểm
TU_KIEM = [  # (ten, ca, [(tep, cu, moi)], ket qua mong doi)
    ("duong", "hai_do", [_XP], "GIET"),
    ("attr", "hai_do", [(P, "    rc = 0\n    for w in DANH_SACH_CANH:", "    rc = 0\n    json.khong_co\n    for w in DANH_SACH_CANH:")], "GIA"),
    ("attr_boc", "hai_do", [(P, "    rc = 0\n    for w in DANH_SACH_CANH:", "    rc = 0\n    try:\n        json.khong_co\n    except Exception as e:\n        raise AssertionError(str(e))\n    for w in DANH_SACH_CANH:")], "GIA"),
    ("attr_ghi", "hai_do", [(P, '    if d["quyet_dinh"] == "canh_bao":\n', '    if d["quyet_dinh"] == "canh_bao":\n        json.khong_co\n')], "GIA"),
    ("marker_import", "hai_do", [(T, "ROOT" + " = pathlib", 'print("TIN_HIEU hai_do")\nROOT' + " = pathlib"), _XP], "GIA"),
    ("stderr", "hai_do", [(P, "import urllib.request\n", "import urllib.request\nsys.stderr.write('chan doan\\n')\n"), _XP], "GIA"),
    ("attr_transport", "transport_that", [(P, "            ma, hd = r.code, dict(r.headers or {})\n", "            ma, hd = r.code, dict(r.headers or {})\n            json.khong_co\n")], "GIA"),
    ("attr_loi_sau_ghi", "loi_sau_ghi", [(P, '        rec["doi_tuong"] = oid\n', '        rec["doi_tuong"] = oid\n        json.khong_co\n')], "GIA"),
    ("attr_boc_loi_sau_ghi", "loi_sau_ghi", [(P, '        rec["doi_tuong"] = oid\n', '        rec["doi_tuong"] = oid\n        try:\n            json.khong_co\n        except Exception as e:\n            raise AssertionError(str(e))\n')], "GIA"),
    # N9a(3): lỗi CÙNG TÊN LỚP với lỗi tiêm nhưng không do đồ giả ném — sai thao tác (A14), bọc từ lớp khác (A15), trước lần gọi ép lỗi (A20).
    ("A14_cung_lop_sai_thao_tac", "loi_sau_ghi", [(P, '        rec["doi_tuong"] = oid\n', '        rec["doi_tuong"] = oid\n        if pt == "PATCH" and n == 7:\n            raise type("LoiTiem", (RuntimeError,), {})("x")\n')], "GIA"),
    ("A15_boc_tu_lop_khac", "loi_sau_ghi", [(P, '        rec["doi_tuong"] = oid\n', '        rec["doi_tuong"] = oid\n        if pt == "PATCH" and n == 7:\n            try:\n                json.khong_co\n            except AttributeError as e:\n                raise type("LoiTiem", (RuntimeError,), {})("x") from e\n')], "GIA"),
    ("A20_truoc_lan_goi_ep_loi", "loi_sau_ghi", [(P, "        x = _goi(t, pt, duong, dict, than)", '        if pt == "PATCH" and n == 8:\n            raise type("LoiTiem", (RuntimeError,), {})("x")\n        x = _goi(t, pt, duong, dict, than)')], "GIA"),
    ("sai_ca", "than_issue", [(T, " " * 4 + 'chot("than_issue", b.get', " " * 4 + 'chot("hai_do", b.get'), (P, '" đỏ 2 lượt lịch liền"', '" đỏ"')], "GIA"),  # lệch chỉ chốt RIÊNG của ca thấy
    ("thoat_9", "hai_do", [(T, " " * 4 + 'pathlib.Path(tep).write_text(kq, encoding="utf-8")\n', " " * 4 + 'pathlib.Path(tep).write_text(kq, encoding="utf-8")\n' + " " * 4 + "sys.exit(9)\n"), _XP], "GIA"),
    ("song", "hai_do", [(P, "# lưới an toàn: lỗi bất ngờ", "# lưới an toàn — lỗi bất ngờ")], "SONG"),  # đối chứng no-op thật
]
def chay_dot_bien(ca, sua):
    with tempfile.TemporaryDirectory() as td:
        g = pathlib.Path(td)
        for r in (P, Y, T, ".claude/dev/ci_dang_ky_test.py"):
            (g / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / r, g / r)
        for p in (ROOT / ".github/workflows").glob("*.yml"):
            shutil.copyfile(p, g / ".github/workflows" / p.name)
        if any(tep == Y for tep, _, _ in sua):  # đột biến YAML sửa văn bản CỐ ĐỊNH `_chuan()`, không sửa tệp thật
            (g / Y).write_text(_chuan(), encoding="utf-8")
        for tep, cu, moi in sua:
            s = (g / tep).read_text(encoding="utf-8") if (g / tep).exists() else cu  # tệp chưa có: coi như tệp mới chứa đúng `cu`
            if s.count(cu) != 1:
                return "NEO_HONG"
            (g / tep).write_text(s.replace(cu, moi), encoding="utf-8")
        kq = g / "ket_qua.txt"
        r = subprocess.run([sys.executable, "-B", str(g / T), "--ca", ca, str(kq)], cwd=g, capture_output=True, text=True, encoding="utf-8", timeout=120)
        if r.returncode or r.stdout or r.stderr or not kq.exists():
            return "GIA"
        return {f"TIN_HIEU {ca}": "GIET", "DAT": "SONG"}.get(kq.read_text(encoding="utf-8"), "GIA")
def chay_mot_ca(ten, tep):
    try:
        CA[ten]()
        kq = "DAT"
    except TinHieuChotCa as e:
        kq = "TIN_HIEU " + e.ca
    except BaseException as e:  # mọi lỗi khác: tín dụng giả, không phải giết
        kq = "LOI " + type(e).__name__
    pathlib.Path(tep).write_text(kq, encoding="utf-8")
def main():
    if sys.argv[1:2] == ["--ca"]:
        return chay_mot_ca(sys.argv[2], sys.argv[3])
    dat, hong = 0, []
    for ten, f in CA.items():
        try:
            f()
            dat += 1
        except Exception as e:
            hong.append(f"{ten}: {type(e).__name__}: {e}")
    kq = {t: chay_dot_bien(ca, sua) for t, ca, sua in DOT_BIEN}
    tk = [t for t, ca, sua, mong in TU_KIEM if chay_dot_bien(ca, sua) == mong]
    for x in hong:
        print("HONG", x, file=sys.stderr)
    for t, k in kq.items():
        if k != "GIET":
            print("DOT BIEN KHONG GIET DUNG LY DO:", t, k, file=sys.stderr)
    giet = sum(k == "GIET" for k in kq.values())
    ok = not hong and giet == len(DOT_BIEN) and len(tk) == len(TU_KIEM)
    print(f"CA: {dat}/{len(CA)} dat\nDOT BIEN: {giet}/{len(DOT_BIEN)} bi giet dung ly do\n"
          f"TU KIEM PHAN HANG: {'DAT' if len(tk) == len(TU_KIEM) else 'DO'} ({len(TU_KIEM)} dot bien)\nTONG: {'DAT' if ok else 'DO'}")
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Phản chứng của ops/deepseek_ban_va.py (#1927). Kho git tạm có origin bare thật; API giả và `gh` giả GIỮ TRẠNG THÁI: ghi mọi yêu cầu nhận
được, trả lời theo hàng đợi. Cổng lease và bộ quét bí mật là bản thật của kho. Đột biến nạp từ nguồn đã sửa trong bộ nhớ. GIET chỉ khi ca đích
đỏ vì mã thoát (`rc`) hay hành vi (`chot`) sai. Ngoại lệ thoát ra, hoặc chỉ lý do in ra đổi (`noi`), không bao giờ được tính. Dòng tổng: `deepseek_ban_va tests: N/N ca QUA · M/M dot bien GIET`."""
import contextlib
import hashlib
import http.server
import io
import json
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import types
import urllib.error
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="backslashreplace")
ROOT = Path(__file__).resolve().parents[1]
MA = ROOT / "ops" / "deepseek_ban_va.py"
NGUON = MA.read_text(encoding="utf-8")
SPEC, LEASE, SO = "ops/specs/P.md", "ops/leases/l.yaml", "ops/specs/P/deepseek/L1"
MOI, URL = "m[o]i.txt", "https://github.com/ducthangho/tra-luat"  # tên có ký tự glob: git phải hiểu theo nghĩa đen
HAN = (datetime.now(timezone.utc) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")  # một giá trị cho cả tiến trình
A0 = "mot\nhai\nba\nhai\n"
# NOSYSTEM: Git cho Windows đặt core.autocrlf ở mức hệ thống
os.environ.update(GITHUB_ACTOR="", GITHUB_REPOSITORY="ke/gian", no_proxy="127.0.0.1", NO_PROXY="127.0.0.1", GIT_CONFIG_NOSYSTEM="1",
                  GH_HOST="gia.example", GIT_CONFIG_GLOBAL=os.devnull, **{f"GIT_{v}_{k}": "t@t" for v in ("AUTHOR", "COMMITTER") for k in ("NAME", "EMAIL")})

class TinHieuChotCa(AssertionError):
    def __init__(self, ca, loai, msg):
        super().__init__(f"{ca} [{loai}]: {msg}")
        self.ca, self.loai = ca, loai

def g(goc, *a):
    return subprocess.run(["git", "-C", str(goc), "-c", "core.autocrlf=false", *a], check=True, capture_output=True).stdout.decode().strip()

def gg(goc, *lenh):  # vài lệnh git không có đối số chứa dấu cách
    for x in lenh:
        g(goc, *x.split())

def ghi(goc, **tep):
    for p, v in tep.items():
        (f := Path(goc) / p).parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(v if isinstance(v, bytes) else v.encode())

def nap(nguon):
    m = types.ModuleType("dsbv")
    m.__file__ = str(MA)
    exec(compile(nguon, str(MA), "exec"), m.__dict__)
    return m

def va(dau, *cum):  # [(tệp, tìm, thay)] → bản vá đúng dạng
    return "lời dẫn\n" + "".join(f"{dau} TEP {p}\n{dau} TIM\n{t}{dau} THAY\n{m}{dau} HET\n" for p, t, m in cum) + "hết"

class May(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):  # chỉ tới đây khi ai đó đi theo chuyển hướng
        self.server.nhan.append((dict(self.headers), None))
        self.send_error(404)

    def do_POST(self):
        s = self.server
        s.nhan.append((dict(self.headers), json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
        if s.khi_nhan:
            s.khi_nhan()
        ma, chu, ly_do = s.hang.pop(0) if s.hang else (500, "", None)
        if not ma:
            return self.connection.close()  # nhận trọn yêu cầu rồi đóng, không dòng trạng thái
        self.send_response(ma)
        if ma == 302:
            self.send_header("Location", "/khac")
        self.end_headers()
        manh = [] if type(chu) is bytes else [{"model": "m-that", "id": "i", "choices": [{"delta": {"content": x}}]} for x in chu]
        manh += [{"choices": [{"delta": {}, "finish_reason": ly_do}], "usage": {"total_tokens": 7}}] if ly_do else []
        self.wfile.write(chu if type(chu) is bytes else "".join(f"data: {json.dumps(x)}\n\n" for x in manh).encode() if ma == 200 else chu.encode())

class Ca:  # một kho tạm: origin bare, clone `goc`, worktree hồ sơ `hs`, worktree mã `cay`
    def __init__(self, ten, nguon, tm):
        self.ten, self.m, self.tm = ten, nap(nguon), Path(tm)
        self.goc, self.hs, self.cay = self.tm / "goc", self.tm / "hs", self.tm / "cay"
        gg(self.tm, "init -q --bare -b master xa.git", "init -q -b master goc", f"-C goc remote add origin {URL}")
        g(self.goc, "config", f"url.{(self.tm / 'xa.git').as_posix()}.insteadOf", URL)
        ghi(self.goc, **{"a.txt": A0, "b.txt": "x\n", "c.txt": "ngoai\n", "cut.txt": "khong xuong dong", "docs/adr/0072-a.md": "a\n", "docs/adr/0072-b.md": "b\n", "crlf.txt": b"a\r\n", "to.txt": "".join(f"d{i}\n" for i in range(1, 10)),
                         "docs/adr/0071-x.md": "LUAT-BAY-MOT\n", "docs/adr/0071-x.txt": "x\n", "chay.sh": "x\n", ".claude/dev/packet_loop.py": 'HO_CANON = {"deepseek": "deepseek"}\n'})
        (self.goc / "chay.sh").chmod(0o755)
        self.nen = self.commit(self.goc, "master")
        for nhanh, cay in (("ops/hs", self.hs), ("agent/x", self.cay)):
            g(self.goc, "worktree", "add", "-q", "-b", nhanh, str(cay))
        self.dang, self.dau, self.hoi_gh = [], "@@" + hashlib.sha256(b"L1").hexdigest()[:8], []
        self.m.lp.GOI_GH = lambda *a: self.hoi_gh.append((os.environ.get("GH_HOST"), a[-1])) or subprocess.CompletedProcess(a, 0, json.dumps([self.dang]), "")
        self.may = http.server.HTTPServer(("127.0.0.1", 0), May)
        self.may.nhan, self.may.hang, self.may.khi_nhan = [], [], None
        threading.Thread(target=self.may.serve_forever, daemon=True).start()
        self.m.URL = f"http://127.0.0.1:{self.may.server_port}/"
        self.ls, self.duong_hs = f"origin/ops/hs:{LEASE}", "hs"
        self.lease()

    def commit(self, cay, nhanh, them="-A"):
        gg(cay, f"add {them}", "commit -q --allow-empty -m x", f"push -qf origin HEAD:refs/heads/{nhanh}")
        return g(cay, "rev-parse", "HEAD")

    def lease(self, spec="Theo ADR-0071.\n", dang="github-actions[bot]", tep=LEASE, **doi):
        l = {"packet_issue": 5, "packet_id": "P", "lease_id": "L1", "role": "executor", "provider": "deepseek", "executor": "deepseek",
             "model_family": "deepseek", "execution_surface": "api_ban_va", "transport": "machine", "reviewer": "google_antigravity",
             "reviewer_model_family": "gemini", "reviewer_execution_surface": "antigravity", "reviewer_transport": "machine/local",
             "du_kien_dong_them": 5, "chi_dinh_executor": "deepseek@ADR-0071", "granted_by": "ducthangho", "lease_expires_at_utc": HAN,
             "review_class": "sensitive", "effective_review_class": "sensitive", "reviewed_sha_required": self.nen, "start_from_sha": self.nen,
             "write_set": ["a.txt", "planned:" + MOI], "spec_path": SPEC, "spec_hash": hashlib.sha256(spec.encode()).hexdigest(), **doi}
        l = {k: v for k, v in l.items() if v is not None}
        ghi(self.hs, **{SPEC: spec, tep: json.dumps(l)})
        if dang:
            self.dang.append({"user": {"login": dang}, "body": self.m.lp.dung_than(l, tep).replace("\n", "\r\n")})
        return self.commit(self.hs, "ops/hs")

    def chay(self, rc, noi, *a, khong_sap=False):
        ra, loi = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi), contextlib.chdir(self.tm), mock.patch.dict(
                os.environ, GIT_DIR="khong-co", GIT_THU_PAT="bimat-19"):  # công cụ phải tự bỏ GIT_DIR; --ho-so nhận cả đường tương đối
            try:
                that = self.m.main([a[0], "--lease", self.ls, "--ho-so", self.duong_hs, "--goc", str(self.goc), *a[1:]])
            except Exception as e:  # noqa: BLE001 — chỉ lệnh được đánh dấu mới đo việc "không sập"; nơi khác thì để nguyên ngoại lệ
                self.chot(not khong_sap, f"{a}: sập {e!r}"[:400])
                raise
            self.chot("GIT_DIR" in os.environ, "không trả lại biến môi trường")
        self.chot(that == rc, f"{a}: đòi rc={rc} ({noi}), được rc={that}: {loi.getvalue()[-400:]}", "rc")
        self.chot(noi in ra.getvalue() + loi.getvalue(), f"{a}: rc={rc} đúng nhưng không nói {noi!r}: {loi.getvalue()[-400:]}", "noi")
        return ra.getvalue()

    def goi(self, rc=0, noi="", *a, tra=None, khong_sap=False):
        if tra is not None:
            self.may.hang.append(tra)
        return self.chay(rc, noi, "goi", "--model", "m", *a, khong_sap=khong_sap)

    def sua(self, **tep):
        ghi(self.hs, **tep)
        self.day()

    def gui(self, *a, **k):
        self.goi(*a, **k)
        self.day()

    def chot(self, dk, msg, loai="chot"):
        if not dk:
            raise TinHieuChotCa(self.ten, loai, msg)

    def tot(self, *cum):
        return 200, va(self.dau, *(cum or [("a.txt", "mot\n", "MOT\n"), (MOI, "", "m\n")])), "stop"

    def log(self, chu="LOI-CUA-TEST\n", ten="log"):
        ghi(self.tm, **{ten: chu})
        return "--log", str(self.tm / ten)

    def tag(self, **tep):  # tag luu-tru/x: nhánh hồ sơ cộng `tep`; nhánh hồ sơ không đổi
        ghi(self.hs, **tep)
        gg(self.hs, "add -A", "commit -qm tag", "push -qf origin HEAD:refs/tags/luu-tru/x", "reset -q --hard HEAD~1")

    def bn(self, n):
        return json.loads((self.hs / SO / f"goi-{n}" / "bien_nhan.json").read_text(encoding="utf-8"))

    def day(self):
        self.commit(self.hs, "ops/hs")

def ca_goi_du(c):
    c.goi(tra=c.tot())
    (dau, than), = c.may.nhan
    chu = than["messages"][1]["content"]
    c.chot(all(x in chu for x in ("Theo ADR-0071.", "LUAT-BAY-MOT", A0, MOI)), f"yêu cầu thiếu nguồn: {chu}")
    c.chot("ngoai" not in chu and c.dau in than["messages"][0]["content"], "gửi tệp không ai yêu cầu, hoặc thiếu dạng cụm")
    c.chot(dau["Authorization"] == "Bearer proxy-thay-khoa-that", "header khoá phải là chữ giả cố định")
    b, tra = c.bn(1), (c.hs / SO / "goi-1/tra_loi.txt").read_bytes()
    mong = {"schema": "deepseek_goi.v1", "lease_id": "L1", "lease_oid": g(c.hs, "rev-parse", "HEAD"), "nen": c.nen, "goi": 1, "luot": 1, "provider": "deepseek",
            "model_family": "deepseek", "execution_surface": "api_ban_va", "transport": "machine", "model_yeu_cau": "m", "model_tra_ve": "m-that", "id": "i",
            "usage": {"total_tokens": 7}, "http": 200, "finish_reason": "stop", "trang_thai": "xong", "log_sha256": [], "co_dac_ta": True,
            "tra_loi_sha256": hashlib.sha256(tra).hexdigest(), "yeu_cau_byte": int(dau["Content-Length"])}
    c.chot({k: b.get(k) for k in mong} == mong and set(b) == {*mong, "nguon", "yeu_cau_sha256", "bat_dau", "xong_luc"}, f"biên nhận {b}")
    c.chot([x["tep"] for x in b["nguon"]] == [SPEC, "a.txt", MOI, "docs/adr/0071-x.md"] and tra.decode() == c.tot()[1], f"nguồn {b['nguon']}")
    c.chot(os.listdir(c.hs / SO) == ["goi-1"], "để lại thư mục tạm")

def ca_ba_luot(c):
    dau = ("--tep", "b.txt", "--doan", "a.txt:2-3")
    tin = lambda chu: {"role": "user", "content": chu}  # noqa: E731
    log = lambda chu: "# LOG VÀ GÓP Ý\n\nTrả lại TOÀN BỘ bản vá so với NỀN, đã sửa.\n\n" + chu  # noqa: E731
    c.gui(10, "HTTP 429", *dau, tra=(429, "", None))
    c.goi(0, "lượt 1/", *dau, tra=c.tot())
    c.gui(4, "chưa ở trên origin", *c.log())
    c.goi(2, "lượt sửa cần --log")
    c.gui(10, "HTTP 429", *c.log("LOG-A\n"), tra=(429, "", None))
    c.gui(10, "HTTP 402", *c.log("LOG-B\n"), tra=(402, "", None))
    c.gui(0, "lượt 2/", "--tep", "to.txt", *c.log("LOG-C\r\n"), *c.log("LOG-C2\n", "log2"), tra=c.tot())
    c.sua(**{f"{SO}/goi-5/tra_loi.txt": "SUA\n"})  # lượt 2 thành lượt hỏng nằm giữa: vẫn tính, không kể
    c.gui(0, "lượt 3/", *c.log("LOG-D\n"), tra=c.tot())
    tu_choi, mot, a, b, hai, ba = (x["messages"] for _, x in c.may.nhan)
    c.chot(tu_choi == mot and len(mot) == 2 and all(x in mot[1]["content"] for x in ("# TỆP b.txt", "dòng 2 tới 3")), f"lượt đầu {mot}")
    c.chot(a == [*mot, {"role": "assistant", "content": c.tot()[1]}, tin(log("LOG-A\n"))], f"từ chối lần một {a}")
    c.chot(b == [*a, tin(log("LOG-B\n"))], f"từ chối liên tiếp {b[2:]}")
    c.chot(hai == [*b, tin("# TỆP to.txt\n\n" + "".join(f"d{i}\n" for i in range(1, 10)) + "\n\n" + log("LOG-C\n\n\nLOG-C2\n"))], f"lượt hai {hai[2:]}")
    c.chot(ba == [*b, tin(log("LOG-D\n"))], f"lượt ba {ba[2:]}")
    c.chot([x["tep"] for x in c.bn(5)["nguon"]] == ["to.txt"], "nguồn của lượt sửa")
    c.goi(9, "3/3", *c.log())
    c.chot(len(c.may.nhan) == 6, "lượt bốn không được chạm API")

def ca_log_luot_dau(c):
    c.goi(2, "lượt soạn đầu không nhận --log", *c.log())

def ca_tinh_luot(c):
    thay = []
    c.may.khi_nhan = lambda: thay.append([p.read_text(encoding="utf-8").count("dang_goi") for p in sorted((c.hs / SO).glob("goi-*/bien_nhan.json"))])
    for tra in ((402, "SECRET-THAN-LOI", None), (429, "", None)):
        c.gui(10, f"HTTP {tra[0]}", tra=tra)
    c.chot("SECRET-THAN-LOI" not in json.dumps(c.bn(1)), "ghi thân lỗi của API vào biên nhận")
    c.gui(11, "length", tra=(200, "cut", "length"))
    c.chot(thay == [[1], [0, 1], [0, 0, 1]], f"phải giữ lượt trước khi chạm mạng: {thay}")
    c.chay(11, "bi_cat", "ap", "--cay", str(c.cay))
    c.gui(11, "HTTP 408", *c.log(), tra=(408, "", None))
    with mock.patch.object(c.m, "URL", "http://127.0.0.1:1/"):
        c.gui(10, "không gửi được", *c.log())
    c.gui(12, "ngoài write set", *c.log(), tra=c.tot(("c.txt", "ngoai\n", "x\n")))
    c.goi(9, "3/3", *c.log())
    c.chot([c.bn(n)["trang_thai"] for n in range(1, 7)] == ["api_tu_choi"] * 2 + ["bi_cat", "dut", "api_tu_choi", "xong"], "trạng thái các lượt")

def ca_loi_may_chu(c):  # yêu cầu có thể đã tới API: 499, 504, 3xx, đứt lúc gửi thân
    for i, ma in enumerate((302, 499, 504)):
        c.gui(11, f"HTTP {ma}", *(c.log() if i else ()), tra=(ma, "", None))
    c.chot(len(c.may.nhan) == 3, "đi theo chuyển hướng")
    for ly_do, tt in ((ConnectionResetError(), "dut"), (TimeoutError(), "dut"), (ssl.SSLError(), "dut"), (ConnectionRefusedError(), "api_tu_choi"),
                      (socket.gaierror(), "api_tu_choi"), (ssl.SSLCertVerificationError("x"), "api_tu_choi"),
                      (OSError("Tunnel connection failed: 403 Forbidden"), "api_tu_choi")):
        with mock.patch.object(c.m.urllib.request.OpenerDirector, "open", side_effect=urllib.error.URLError(ly_do)):
            bn, _ = c.m.goi_api("m", [])
        c.chot(bn["trang_thai"] == tt, f"{ly_do!r}: {bn}")
    la = (b"[1]", b'{"choices": 5}', b'{"choices": [5]}', b'{"choices": [{"delta": 5}]}', b'{"choices": [{"delta": {"content": 5}}]}', b"\xff")
    for tra, mong in (("a\ud83d\ude00", ("xong", "a\U0001f600")), ("a\ud800", ("dut", "a?")), *((b"data: " + x + b"\n", ("dut", "")) for x in la)):
        c.may.hang.append((200, tra, "stop"))
        bn, chu = c.m.goi_api("m", [])
        c.chot((bn["trang_thai"], chu) == mong, f"surrogate: {bn} {chu!a}")

def ca_dut_sau_khi_gui(c):  # API đã nhận trọn yêu cầu rồi mới đứt, hoặc ngừng vì lý do lạ: vẫn mất lượt
    c.gui(11, "RemoteDisconnected", tra=(0, "", None))
    c.gui(11, "content_filter", *c.log(), tra=(200, "x", "content_filter"))
    c.goi(11, "không trọn", *c.log(), tra=(200, "x", None))
    c.chot([c.bn(n)["trang_thai"] for n in (1, 2, 3)] == ["dut"] * 3 and c.bn(3)["luot"] == 3, "trạng thái")

def ca_ho_so(c):  # hồ sơ là hợp của mọi nhánh origin; sửa tay tệp nào cũng lộ
    c.gui(tra=c.tot())
    khong, mot = g(c.hs, "rev-parse", "HEAD~1"), g(c.hs, "rev-parse", "HEAD")
    ba_lenh = ("goi", "--model", "m", *c.log()), ("ap", "--cay", str(c.cay)), ("kiem", "--commit", c.nen)
    for c.duong_hs in ("hs/ops", "."):  # thư mục con, thư mục ngoài git
        for a in ba_lenh:
            c.chay(4, "", *a)
    c.duong_hs = "hs"
    for ten in ("goi-1/tra_loi.txt", "goi-1/bien_nhan.json", "goi-1/la.txt", "goi-1/sau/la.txt", ".la/x", "la.txt"):
        gg(c.hs, "clean -qfd", "checkout -q -- .")
        ghi(c.hs, **{f"{SO}/{ten}": "SUA\n"})
        c.chay(4, "chưa ở trên origin", "ap", "--cay", str(c.cay))
    for a in ba_lenh:
        c.chay(4, "la.txt chưa ở trên origin", *a)
    gg(c.hs, "checkout -q -- .", "clean -qfd")
    nguyen, tra, dong = c.bn(1), (c.hs / SO / "goi-1/tra_loi.txt").read_bytes(), c.m._dong
    l = c.m.doc_lease(c.goc, c.ls)
    doc = lambda bn, **tep: c.m._doc_luot(c.goc, l, 1, {"bien_nhan.json": bn, "tra_loi.txt": tra, **tep})["bn"]  # noqa: E731
    c.chot(doc(dong(nguyen)) == nguyen, "biên nhận nguyên vẹn")
    sai = [("schema", "x"), ("lease_id", "L2"), ("nen", "0" * 40), ("goi", 2), ("goi", True), ("provider", "x"), ("trang_thai", "la"), ("la", 1), ("luot", "1"),
           ("nguon", []), ("nguon", None), ("log_sha256", {}), ("log_sha256", ["0" * 64]), ("tra_loi_sha256", "0" * 64)]
    van = [dong(nguyen | {k: v}) for k, v in sai] + [dong({k: v for k, v in nguyen.items() if k != khoa}) for khoa in ("bat_dau", "nguon")]
    van += [b"{", b"[" * 99_999, dong(nguyen).decode().encode("utf-16"), json.dumps(nguyen).encode(), dong(nguyen).replace(b"{", b'{\n "goi": 9,', 1)]
    for x in van:
        c.chot(doc(x) == {"trang_thai": "hong"}, f"phải là lượt hỏng: {x[:300]}")
    c.chot(doc(dong(nguyen), **{"log-1.txt": b""}) == doc(dong(nguyen | {"log_sha256": ["0" * 64]}), **{"log-1.txt": b""}) == {"trang_thai": "hong"}, "log lạ, log sai")
    c.sua(**{f"{SO}/goi-1/bien_nhan.json": dong(nguyen | {"trang_thai": "la"})})
    c.chay(11, "hong", "ap", "--cay", str(c.cay))
    c.gui(0, "lượt 2/3", *c.log(), tra=c.tot())
    c.gui(10, "HTTP 429", *c.log("LOG-A\n"), tra=(429, "", None))
    c.sua(**{f"{SO}/goi-2/log-1.txt": "SUA\n"})
    c.gui(11, "length", *c.log("LOG-BA\n"), tra=(200, "x", "length"))
    _, hai, tu_choi, ba = ([(t["role"], t["content"]) for t in x["messages"]] for _, x in c.may.nhan)
    c.chot(len(hai) == 2 and "ĐẶC TẢ" in hai[1][1] and "LOI-CUA-TEST" in hai[1][1], "lượt hỏng vẫn tính, không kể lại; đặc tả vẫn phải gửi")
    c.chot(tu_choi[:3] == [*hai, ("assistant", c.tot()[1])] and len(tu_choi) == 4, f"kể lại lượt hai {tu_choi[2:]}")
    c.chot(ba[:2] == [hai[0], tu_choi[3]] and len(ba) == 3 and "ĐẶC TẢ" in ba[2][1] and "LOG-BA" in ba[2][1], f"log bị sửa thì cả lượt hỏng: {ba[1:]}")
    sau = g(c.hs, "rev-parse", "HEAD")
    c.m._git(c.hs, "-c", "core.protectNTFS=false", "update-index", "--index-info",
             vao=f"100644 {g(c.hs, 'rev-parse', f'HEAD:{LEASE}')}\t{SO}/goi-1/co\ttab\n".encode())
    gg(c.hs, "commit -qm tab", "push -q origin HEAD:refs/tags/luu-tru/ops/hs", f"reset -q --hard {khong}", "push -qf origin HEAD:refs/heads/ops/hs")
    c.goi(9, "3/3", *c.log(), khong_sap=True)  # hồ sơ chỉ còn ở tag lưu trữ vẫn được đếm
    gg(c.hs, "push -q origin :refs/tags/luu-tru/ops/hs")
    c.goi(2, "lượt soạn đầu", *c.log())  # tag đã xoá trên origin thì bản cục bộ không còn được tin
    gg(c.hs, f"push -qf origin {mot}:refs/heads/ops/hs", f"push -q origin {sau}:refs/heads/ops/khac", f"checkout -q --detach {khong}",
       f"branch -f ops/hs {mot}")
    c.goi(4, "lệch nhau giữa các nhánh", *c.log())
    gg(c.hs, "push -q origin :refs/heads/ops/khac")
    c.goi(2, "lượt sửa cần --log")  # cây cục bộ chưa có lượt nào: origin vẫn là sổ
    ghi(c.hs, **{SO: "tep\n"})
    c.chay(4, "không phải thư mục", "ap", "--cay", str(c.cay))
    (c.hs / SO).unlink()
    gg(c.hs, "checkout -q ops/hs")
    c.sua(**{f"{SO}/goi-3/bien_nhan.json": "{}"})
    c.chay(4, "thiếu một lượt", "ap", "--cay", str(c.cay))
    gg(c.hs, f"rm -rq {SO}")
    c.sua(**{SO: "tep\n"})
    gg(c.hs, f"checkout -q --detach {khong}")
    c.goi(4, "không phải thư mục", *c.log())

def ca_log_bi_mat(c):
    c.gui(tra=c.tot())
    for noi, chu in (("pkg_secret_scan rc=1", "x GOCSPX-" + "a" * 24), ("GIT_THU_PAT", "in ra bimat-19\n"), ("UTF-8", b"loi \xff\n"), ("NUL", "loi \0\n")):
        c.goi(7, noi, *c.log(chu))
    c.goi(7, "trần", *c.log("x" * 200_000), *c.log("x" * 200_001, "log2"))
    c.chot(len(c.may.nhan) == 1, "log bị chặn thì không gọi API")
    c.goi(0, "", *c.log("x" * 200_000), *c.log("x" * 200_000, "log2"), "--model", "m\udcff", tra=c.tot(), khong_sap=True)

def ca_nguon_cong_khai(c):
    c.lease(start_from_sha=None, base_sha=c.nen)
    ghi(c.goc, **{"a.txt": "BI-MAT-CUC-BO\n"})
    c.goi(tra=c.tot())
    c.chot("BI-MAT-CUC-BO" not in json.dumps(c.may.nhan[0][1]), "đọc từ cây làm việc thay vì commit")
    g(c.goc, "commit", "-qam", "cuc bo")
    le = g(c.goc, "commit-tree", "HEAD^{tree}", "-m", "le")  # commit rời, bị replace che thành commit công khai
    g(c.goc, "replace", le, c.nen)
    for sha in (g(c.goc, "rev-parse", "HEAD"), le):
        c.lease(start_from_sha=sha)
        c.goi(7, "không nằm trên origin/master")

def ca_lease_sai(c):
    for noi, doi in (("lease executor của deepseek", {"role": "reviewer"}), ("hết hạn", {"lease_expires_at_utc": "2026-01-01T00:00:00Z"}),
                     ("lease executor của deepseek", {"provider": "claude", "executor": "claude", "model_family": "claude", "execution_surface": "claude_code",
                                                      "transport": "machine/local"}), ("chi_dinh_executor", {"chi_dinh_executor": None}),
                     ("lệch spec_hash", {"spec_hash": "0" * 64}), ("sai dạng", {"write_set": ["../x"]}), ("sai dạng", {"start_from_sha": 10 ** 39}),
                     ("sai dạng", {"effective_write_set": ["a.txt"]}), ("sai dạng", {"packet_id": "../x"}), ("sai dạng", {"packet_id": 7}),
                     ("sai dạng", {"lease_id": "L.1"}), ("sai dạng", {"spec_path": "ops/./specs/P.md"}), ("người giữ duy nhất", {"da_bi_thay_the": "L2"}),
                     ("chưa đăng", {"dang": None}), ("chưa đăng", {"dang": "ai-do"})):
        c.dang.clear()
        c.lease(**doi)
        c.goi(4, noi, khong_sap=not doi.keys().isdisjoint(("start_from_sha", "chi_dinh_executor")))
    c.lease(thay_the_cho="L0")  # L0 không trỏ ngược; replace cục bộ che nó bằng một bản có trỏ
    c.lease(tep="ops/leases/l0.yaml", lease_id="L0", dang=None, write_set=["b.txt"])
    ghi(c.tm, that=json.dumps({"lease_id": "L0", "da_bi_thay_the": "L1"}))
    g(c.hs, "replace", g(c.hs, "rev-parse", "HEAD:ops/leases/l0.yaml"), g(c.hs, "hash-object", "-w", str(c.tm / "that")))
    c.goi(4, "da_bi_thay_the: L1")
    c.lease()
    g(c.hs, "update-index", "--cacheinfo", f"120000,{g(c.hs, 'rev-parse', f'HEAD:{LEASE}')},{LEASE}")
    c.commit(c.hs, "ops/hs", "--refresh")
    c.goi(4, "không phải tệp thường")
    g(c.hs, "rm", "-q", "--cached", LEASE)  # nền không có symlink thì `add` giữ mode cũ
    c.sua(**{LEASE: "a: [1\n"})
    c.goi(4, "Chan", khong_sap=True)
    c.lease()
    c.goi(0, "", tra=c.tot())
    c.lease(write_set="a")  # `ai-dang-giu` cũng chặn dạng này; `kiem` thì chỉ còn chốt của công cụ
    c.chay(4, "sai dạng", "kiem", "--commit", c.nen)
    c.lease(dang=None, du_kien_dong_them=6)
    c.goi(4, "khác bản đã đăng")
    c.dang[:0] = [None, {"user": None}, {"user": {"login": "github-actions[bot]"}, "body": None}]  # trang lệch dạng không làm sập
    c.lease()
    cu, c.ls = c.ls, f"origin/ops/cu:{LEASE}"  # bản gốc còn ở nhánh khác sau khi lease bị rút hoặc bị thay bởi một lease đã hết hạn
    g(c.hs, "push", "-q", "origin", "HEAD:refs/heads/ops/cu")
    for doi in ({"status": "withdrawn"}, {"da_bi_thay_the": "L3"}):
        c.lease(dang=None, tep="ops/leases/l3.yaml", lease_id="L3", thay_the_cho="L1", lease_expires_at_utc="2026-01-01T00:00:00Z")
        c.lease(dang=None, **doi)
        c.goi(4, "bản khác của lease này", *c.log(), khong_sap=True)
    c.ls = cu
    c.lease()
    g(c.goc, "push", "-q", "origin", ":refs/heads/ops/cu")
    rut = json.dumps(json.loads((c.hs / LEASE).read_text(encoding="utf-8")) | {"status": "withdrawn"})  # bản rút chỉ còn ở tag lưu trữ
    for noi, tep in (("bản khác của lease này", {LEASE: rut, "ops/leases/a.txt": rut}), ("bản khác của lease này", {LEASE: rut.replace('"L1"', '"L\\u0031"')}),
                     ("YAML hỏng", {LEASE: "lease_id: L1\na: [1\n"})):
        c.tag(**tep)
        c.goi(4, noi, *c.log())
    c.tag(**{"ops/leases/cu.yaml": "a: [1\n"})
    c.goi(2, "lượt sửa cần --log")  # YAML hỏng của lease khác ở tag không chặn
    c.ls = g(c.hs, "rev-parse", "HEAD") + ":" + LEASE
    c.goi(2, "chỉ kiem nhận", *c.log())
    c.ls = cu
    g(c.goc, "config", "--add", f"url.{(c.tm / 'xa.git').as_posix()}.insteadOf", "https://github.com/ke/gian")
    g(c.goc, "remote", "set-url", "origin", "https://github.com/ke/gian")
    c.goi(4, "không phải ducthangho/tra-luat")
    g(c.goc, "remote", "set-url", "origin", URL)
    c.lease(tep="ops/leases/khac.yaml", lease_id="L2")
    c.goi(4, "người giữ duy nhất", *c.log())
    c.chot(len(c.may.nhan) == 1 and all(h == "github.com" and x.startswith("repos/ducthangho/tra-luat/issues/5/") for h, x in c.hoi_gh), "lease sai thì không gọi API; chỉ hỏi kho chuẩn")
    c.ls = "origin/ops/khong-co:" + LEASE
    c.goi(4, "không có nhánh")

def ca_ho_canon(c):
    ghi(c.goc, **{".claude/dev/packet_loop.py": 'HO_CANON = {"claude": "claude"}  # "deepseek": x\n'})
    c.commit(c.goc, "master")
    c.goi(4, "điều h")

def ca_nguon_yeu_cau(c):
    for noi, *a in (("vượt cuối", "a.txt:1-5"), ("vượt cuối", "a.txt:1-5", "a.txt:2-3"), ("ngược", "a.txt:3-2"), ("phải là", "a.txt"),
                    ("phải là", "a.txt:1-" + "9" * 5000)):
        c.goi(2, noi, *(x for doan in a for x in ("--doan", doan)), khong_sap=True)
    for rc, noi, tep in ((2, "không có ở nền", "khong.txt"), (2, "không sạch", "docs/../b.txt"), (7, "có CR", "crlf.txt")):
        c.goi(rc, noi, "--tep", tep)
    for so in ("0099", "0072"):
        c.lease(spec=f"Theo ADR-0071 và ADR-{so}.\n")
        c.goi(7, f"ADR-{so}")
    c.lease(write_set=["cut.txt"])
    c.goi(7, "không kết thúc bằng xuống dòng")
    c.lease()
    c.goi(0, "", "--doan", "a.txt:2-3", "--doan", "to.txt:4-5", "--tep", "b.txt", tra=c.tot())
    chu = c.may.nhan[0][1]["messages"][1]["content"]
    c.chot("# TỆP a.txt\n\n## dòng 2 tới 3\nhai\nba\n" in chu and "mot" not in chu and "d4\nd5" in chu and "d6" not in chu and "# TỆP b.txt\n\nx\n" in chu, chu)

def ca_ban_va_sai(c):
    d, mot = c.dau, ("a.txt", "mot\n", "x\n")
    l = {"lease": {"lease_id": "L1"}, "nen": c.nen, "ws": ["a.txt", MOI], "dau": d}
    for noi, chu in (("khớp 2 chỗ", va(d, ("a.txt", "hai\n", "x\n"))), ("khớp 0 chỗ", va(d, ("a.txt", "ot\n", "x\n"))),
                     ("ngoài write set", va(d, ("c.txt", "ngoai\n", "x\n"))), ("TIM rỗng", va(d, ("a.txt", "", "x\n"))),
                     ("TIM phải rỗng", va(d, (MOI, "x\n", "y\n"))), ("không đổi gì", va(d, ("a.txt", "mot\n", "mot\n"))),
                     ("không có cụm nào", "chữ"), ("cụt", va(d, mot, ("a.txt", "ba\n", "y\n")).rpartition(f"{d} HET")[0]),
                     ("cụt", va(d, mot) + f"\n{d} TEP {MOI}\n"), ("sai chỗ", f"{d} TEP {MOI}\n" + va(d, mot)[8:]),
                     ("sai chỗ", va(d, ("a.txt", "mot\n", f"{d} TIM\n"))), ("sai chỗ", va(d, mot).replace(" TIM", "TIM")),
                     ("CR hoặc NUL", va(d, ("a.txt", "mot\n", "x\r\n"))), ("CR hoặc NUL", va(d, ("a.txt", "mot\n", "\0\n"))),
                     ("không có cụm nào", va("@@00000000", mot)), ("tệp rỗng", va(d, ("a.txt", A0, "")))):
        ma, ly_do = 0, "bản vá sai được nhận"
        try:
            c.m.tinh_dich(c.goc, l, chu)
        except c.m.Dung as e:
            ma, ly_do = e.ma, str(e)
        c.chot(ma == 12, f"{noi}: {ma} {ly_do}", "rc")
        c.chot(noi in ly_do, f"{noi}: {ly_do}", "noi")
    dich = c.m.tinh_dich(c.goc, l, va(d, ("a.txt", "hai\nba\n", ""), ("a.txt", "mot\nhai\n", "@@ y\n@@00000000 HET\n\n")))
    c.chot(dich == {"a.txt": ("100644", b"@@ y\n@@00000000 HET\n\n"), MOI: None}, f"hai cụm áp lần lượt, giữ dòng trống cuối: {dich}")

def ca_dia_day(c):  # đĩa đầy sau khi API đã trả lời: lượt vẫn mất, mã thoát phải nói thế
    ghi_that = Path.write_bytes
    with mock.patch.object(Path, "write_bytes", lambda f, b: ghi_that(f, b) if f.name != "tra_loi.txt" else os.stat(c.tm / "khong-co")):
        c.gui(11, "đã tính", tra=c.tot())
    c.gui(11, "RecursionError", *c.log(), tra=(200, b"data: " + b"[" * 99_999, None), khong_sap=True)
    sse = b'data: {"choices": [{"finish_reason": "stop"}], "usage": {"n": 3, "long": {"a": 1}}}'
    c.goi(12, "không có cụm nào", *c.log(), tra=(200, sse, None))
    c.chot([(x["trang_thai"], x["luot"], x.get("usage")) for x in (c.bn(2), c.bn(3))] == [("dut", 2, None), ("xong", 3, {"n": 3})], "biên nhận cuối")

def ca_ap_kiem(c):
    c.lease(write_set=["a.txt", "planned:" + MOI, "chay.sh"])  # chay.sh không bị sửa: ap vẫn phải giữ quyền thực thi
    c.chay(4, "chưa có lời gọi nào", "ap", "--cay", str(c.cay))
    c.goi(tra=c.tot())
    c.chay(4, "chưa ở trên origin", "ap", "--cay", str(c.cay))
    c.day()
    g(c.goc, "config", "core.autocrlf", "true")
    gg(c.tm, "init -q khac", f"-C khac remote add origin {URL}-khac")
    c.chay(4, "origin của", "ap", "--cay", str(c.tm / "khac"))
    c.chay(0, "đã áp", "ap", "--cay", str(c.cay))
    c.chot((c.cay / "a.txt").read_bytes() == b"MOT\nhai\nba\nhai\n" and (c.cay / MOI).read_bytes() == b"m\n", "nội dung áp")
    c.chay(12, "không sạch", "ap", "--cay", str(c.cay))
    c.m._git(c.cay, "add", "-A")  # dưới core.autocrlf=true, blob vẫn phải đúng từng byte
    h1 = c.commit(c.cay, "agent/x", "--refresh")
    ghi(c.goc, **{".gitattributes": "a.txt -diff\n"})
    ra = json.loads(c.chay(0, "", "kiem", "--commit", h1))
    c.chot(ra == {"schema": "deepseek_kiem.v1", "commit": h1, "goi": 1, "luot": 1, "khop": True, "dong_them": 2, "du_kien_dong_them": 5}, f"kiem: {ra}")
    c.gui(0, "", *c.log(), tra=c.tot(("a.txt", "ba\n", "BA\n")))
    c.chay(13, f"a.txt, {MOI}", "kiem", "--commit", h1)
    for sai in (h1[:12], g(c.cay, "rev-parse", "HEAD^{tree}")):
        c.chay(2, "SHA 40", "kiem", "--commit", sai)
    c.chay(0, "goi-2", "ap", "--cay", str(c.cay))
    c.chot((c.cay / "a.txt").read_bytes() == b"mot\nhai\nBA\nhai\n" and not (c.cay / MOI).exists(), "lượt sau áp lên nền, không chồng lượt trước")
    h2 = c.commit(c.cay, "agent/x")
    c.chay(0, '"khop": true', "kiem", "--commit", h2)
    g(c.cay, "update-index", "--chmod=+x", "a.txt")
    c.chay(13, "ở: a.txt", "kiem", "--commit", c.commit(c.cay, "agent/x", "--refresh"))
    g(c.cay, "reset", "-q", "--hard", h2)
    ghi(c.cay, **{"b.txt": "them\n"})
    c.chay(13, "b.txt", "kiem", "--commit", c.commit(c.cay, "agent/x"))
    g(c.cay, "reset", "-q", "--hard", h2)
    c.m._git(c.cay, "update-index", "--index-info", vao=f"100644 {g(c.cay, 'rev-parse', 'HEAD:b.txt')}\tla".encode() + b"\xff\n")
    c.chay(13, "ở: la", "kiem", "--commit", c.commit(c.cay, "agent/x", "--refresh"), khong_sap=True)

def ca_sau_land(c):  # lease đã hết hạn và đã bị sửa khi rút: ap từ chối; kiem vẫn đo được bằng đúng bản đã đăng
    c.goi(tra=c.tot())
    c.dang.clear()
    cu = c.lease(lease_expires_at_utc="2026-01-01T00:00:00Z")
    c.chay(4, "hết hạn", "ap", "--cay", str(c.cay))
    c.lease(dang=None, lease_expires_at_utc="2026-01-01T00:00:00Z", status="withdrawn")
    c.chay(4, "khác bản đã đăng", "kiem", "--commit", c.nen)
    c.ls = f"{cu}:{LEASE}"
    c.chay(13, "a.txt", "kiem", "--commit", c.nen)

CA = {k[3:]: v for k, v in list(globals().items()) if k.startswith("ca_")}
nhom = lambda ca, cu, **moi: [(ten, cu, x, ca) for ten, x in moi.items()]  # noqa: E731 — nhiều đột biến trên cùng một mốc
DB = (  # (tên, chuỗi cũ, chuỗi mới, ca đích)
    ("bo_adr", "        adr += khop\n", "", "goi_du"),
    ("khoa_that", '"Authorization": KHOA_GIA', '"Authorization": "Bearer " + os.environ.get("DEEPSEEK_API_KEY", "")', "goi_du"),
    ("tran_4", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 3,", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 4,", "ba_luot"),
    ("bo_doi_log", "if bool(tinh) != bool(a.log):", "if a.log and not tinh:", "ba_luot"),
    ("nhan_log_luot_dau", "if bool(tinh) != bool(a.log):", "if tinh and not a.log:", "log_luot_dau"),
    ("bo_lich_su", "    for x in ke:\n", "    for x in ke[-1:]:\n", "ba_luot"),
    *nhom("ba_luot", '"content": x["tin"]}', bo_log_cu='"content": x["tin"].partition("# LOG")[0]}', dung_lai_tu_doi_so='"content": _tin(goc, l, l["oid"], d := x["bn"]["co_dac_ta"], _chon(goc, l, a, d), [])[0]}'),
    *nhom("ba_luot", 'for x in so[tinh[0]["goi"] - 1 if tinh else len(so):] if', ke_theo_luot_tinh="for x in tinh if", ke_tu_choi_dau="for x in so if"),
    ("hong_mat_dac_ta", 'co_dac_ta = not any(x["bn"]["co_dac_ta"] for x in ke)', "co_dac_ta = not tinh", "ho_so"),
    ("bo_tra_loi_cu", '        if x["bn"]["trang_thai"] == "xong":\n            tin', "        if False:\n            tin", "ba_luot"),
    ("log_giu_cr", '_van(b.replace(b"\\r\\n", b"\\n").replace(b"\\r", b"\\n"),', "_van(b,", "ba_luot"),
    ("ho_so_tuong_doi", "a.ho_so, a.env = os.path.abspath(a.ho_so),", "a.env =", "ba_luot"),
    ("ho_so_khong_phai_goc", "        if not os.path.samefile(a.ho_so, _goc_cay(a.ho_so)):", "        if False:", "ho_so"),
    ("cay_kho_khac", 'for kho in (a.goc, a.ho_so, getattr(a, "cay", a.goc)):', "for kho in (a.goc, a.ho_so):", "ap_kiem"),
    ("doan_so_qua_dai", r"(\d{1,9})-(\d{1,9})", r"(\d+)-(\d+)", "nguon_yeu_cau"),
    ("sse_long_sau_sap", "AttributeError, TypeError, RecursionError) as e:", "AttributeError, TypeError) as e:", "dia_day"),
    ("giu_usage_long_nhau", '{k: v for k, v in d["usage"].items() if type(v) is int}', 'd["usage"]', "dia_day"),
    ("model_la_sap", '.encode("utf-8", "backslashreplace")', ".encode()", "log_bi_mat"),
    ("dia_day_ma_4", "    except OSError as e:\n        raise Dung(RC_LUOT", "    except KeyError as e:\n        raise Dung(RC_LUOT", "dia_day"),
    ("khong_tra_moi_truong", "        os.environ.update(a.env)\n", "", "ba_luot"),
    ("giu_bien_git", 'if not k.upper().startswith("GIT_") or GIT_DUOC.match(k)}', "}", "ba_luot"),
    *nhom("tinh_luot", 'if x["bn"].get("trang_thai") != "api_tu_choi"]', tinh_ca_tu_choi="]", chi_tinh_luot_xong='if x["bn"].get("trang_thai") == "xong"]'),
    ("ghi_sau_mang", "        moi.rename(d)  #", "        d.mkdir()  #", "tinh_luot"),
    ("cut_thanh_xong", '{"stop": "xong", "length": "bi_cat"}', '{"stop": "xong", "length": "xong"}', "tinh_luot"),
    ("la_thanh_xong", '.get(bn.get("finish_reason"), "dut")', '.get(bn.get("finish_reason"), "xong")', "dut_sau_khi_gui"),
    *nhom("loi_may_chu", "if 400 <= e.code < 500 and", mien_5xx="if 400 <= e.code and", mien_3xx="if e.code < 500 and"),
    ("mien_408", "not in (408, 499):", "!= 499:", "tinh_luot"),
    ("mien_499", "not in (408, 499):", "!= 408:", "loi_may_chu"),
    ("theo_chuyen_huong", "build_opener(_KhongChuyenHuong)", "build_opener()", "loi_may_chu"),
    *nhom("loi_may_chu", "if isinstance(e.reason, CHUA_NOI) or", mien_moi_urlerror="if True or", loi_noi_tinh_luot="if"),
    ("tunnel_tinh_luot", ' or str(e.reason).startswith("Tunnel connection failed"):', ":", "loi_may_chu"),
    *nhom("loi_may_chu", "(socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError)", mien_moi_loi_tls="(ssl.SSLError,)",
          mien_thieu_dns="(ConnectionRefusedError, ssl.SSLCertVerificationError)", mien_thieu_chung_chi="(socket.gaierror, ConnectionRefusedError)"),
    *nhom("loi_may_chu", '.encode("utf-16-le", "surrogatepass").decode("utf-16-le")]', khong_ghep_surrogate="]", surrogate_le_thanh_xong='.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")]'),
    ("surrogate_sap", '.encode("utf-8", "replace").decode()', "", "loi_may_chu"),
    ("ghi_than_loi", 'loi=f"HTTP {e.code}")', 'loi=f"HTTP {e.code} {e.read(99)}")', "tinh_luot"),
    ("dut_khong_tinh", '        bn["loi"] = type(e).__name__\n', '        bn.update(loi=type(e).__name__, trang_thai="api_tu_choi")\n', "dut_sau_khi_gui"),
    ("bo_so_cuc_bo", '        if f.is_symlink() or loai != ("tree" if f.is_dir() else "blob") or', "        if False and", "ho_so"),
    ("chi_xem_goi", 'tm.rglob("*")', 'tm.glob("goi-*/*")', "ho_so"),
    ("cuc_bo_la_tep", "    if os.path.lexists(tm) and", "    if False and", "ho_so"),
    ("cat_moi_tab", 'x.split("\\t", 1)', 'x.split("\\t")', "ho_so"),
    ("bo_bam_ho_so", '"tra_loi_sha256": _bam(tep["tra_loi.txt"])}', "}", "ho_so"),
    ("bo_bam_log", ' "log_sha256": [_bam(x.encode()) for x in log], "tra', ' "tra', "ho_so"),
    ("bo_nguon", '{"nguon": nguon, "log', '{"log', "ho_so"),
    ("bo_lech_nhanh", " or any(len(x) != 1 for x in muc.values()):", ":", "ho_so"),
    ("bo_kieu", " and all(type(v) is (KHOA | KHOA_API).get(k) for k, v in bn.items())", "", "ho_so"),
    ("bo_du_khoa", " and bn.keys() >= KHOA.keys()", "", "ho_so"),
    ("bo_dang_chuan", '_dong(bn) == tep["bien_nhan.json"] and', "", "ho_so"),
    ("bo_dem_tep", " and len(tep) == len(log) + 2:", ":", "ho_so"),
    ("bo_trang_thai", ' and bn["trang_thai"] in TRANG_THAI', "", "ho_so"),
    *nhom("ho_so", "        mong = _co_dinh(l, n) |", bo_khoa_schema='        mong = _co_dinh(l, n) | {"schema": bn["schema"]} |', bo_khoa_goi='        mong = _co_dinh(l, n) | {"goi": bn["goi"]} |'),
    ("bo_tag_luu_tru", '"refs/remotes/origin", "refs/tags/luu-tru")', '"refs/remotes/origin")', "ho_so"),
    ("bo_prune", '"-q", "--prune", "origin"', '"-q", "origin"', "ho_so"),
    ("bo_loai_cay", '    if any(loai != "tree" for loai, _ in co):', '    if (co := {x for x in co if x[0] == "tree"}) is None:', "ho_so"),
    ("bo_lien_tuc", 'if goi != {f"goi-{n}" for n in range(1, len(goi) + 1)} or', "if", "ho_so"),
    ("bo_quet_bi_mat", "    if p.returncode:\n        raise Dung(RC_GUI, f\"pkg", "    if False:\n        raise Dung(RC_GUI, f\"pkg", "log_bi_mat"),
    ("log_thay_ky_tu", "_van(b.replace(", '_van(b.decode("utf-8", "replace").encode().replace(', "log_bi_mat"),
    ("bo_quet_env", "    if lo:\n", "    if False:\n", "log_bi_mat"),
    ("quet_env_da_loc", "for k, v in env.items()", "for k, v in os.environ.items()", "log_bi_mat"),
    ("env_12", "len(v) >= 8 and", "len(v) >= 12 and", "log_bi_mat"),
    *nhom("log_bi_mat", "for v in ra)) > TRAN_LOG:", bo_tran_log="for v in ra[:1])) > TRAN_LOG:", tran_log_lech_mot="for v in ra)) >= TRAN_LOG:"),
    ("bo_to_tien", '    if _git(goc, "rev-list",', '    if False and _git(goc, "rev-list",', "nguon_cong_khai"),
    ("bo_base_sha", ' or lease.get("base_sha")', "", "nguon_cong_khai"),
    ("doc_cay_lam_viec", 'return mode, _git(goc, "cat-file", "blob", oid) if', 't = Path(goc) / duong\n    return mode, t.read_bytes() if t.is_file() else _git(goc, "cat-file", "blob", oid) if', "nguon_cong_khai"),
    # hai chốt mà cổng lease cũng giữ: đột biến gỡ cả hai, nếu không thì hành vi không đổi
    ("bo_han", ("<= datetime.now(timezone.utc):", "if k.returncode != lp.RC_DANG_GIU or"), ("is None:", "if False and"), "lease_sai"),
    ("bo_nguoi_giu", "if k.returncode != lp.RC_DANG_GIU or", "if False and", "lease_sai"),
    ("bo_cong_lease", "            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)\n", "", "lease_sai"),
    ("bo_ban_chieu", "    if not any(x.replace(", "    if False and not any(x.replace(", "lease_sai"),
    ("ai_dang_cung_duoc", ' and c["user"].get("login") == BOT]', "]", "lease_sai"),
    ("trang_lech_sap", 'if type(c) is dict]', "]", "lease_sai"),
    ("than_la_sap", 'if type(c.get("body")) is str and', "if", "lease_sai"),
    ("bo_ban_khac", "    if any(x != lease for x in", "    if False and any(x != lease for x in", "lease_sai"),
    ("bo_ban_o_tag", '"refs/heads", "refs/remotes", "refs/tags/luu-tru")', '"refs/heads", "refs/remotes")', "lease_sai"),
    *nhom("lease_sai", "            if lease_id.encode() in than:\n                raise", yaml_hong_khac_chan="            if True:\n                raise", yaml_hong_bo_qua="            if False:\n                raise"),
    ("loc_id_bang_byte", "        try:\n            x = lp._yaml", "        if lease_id.encode() not in than:\n            continue\n        try:\n            x = lp._yaml", "lease_sai"),
    ("khu_trung_truoc_duoi", 're.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than)}', '{x[2]: x for x in sorted(re.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than), reverse=True)}.values()}', "lease_sai"),
    ("tin_replace", ', GIT_NO_REPLACE_OBJECTS="1")', ")", "lease_sai"),
    ("nhan_symlink", "if mode in THUONG else None", 'if mode != "040000" else None', "lease_sai"),
    ("nen_so_nguyen", 'nen if type(nen) is str else ""', "str(nen)", "lease_sai"),
    ("gh_host_la", 'GH_HOST="github.com", ', "", "lease_sai"),
    ("moi_provider", 'or lease.get("provider") != "deepseek":', "or False:", "lease_sai"),
    ("moi_vai", ('if lease.get("role") != "executor" or', "            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)\n"), ("if", ""), "lease_sai"),
    ("bo_spec_hash", 'or _bam(dac_ta[1] or b"") != lease.get("spec_hash"):', "or False:", "lease_sai"),
    *nhom("lease_sai", "for x in [*ws, spec]) \\\n", bo_duong_ws="for x in [spec]) \\\n", bo_duong_spec="for x in ws) \\\n"),
    ("ws_chuoi", "if type(ws) is not list or not ws", "if not ws", "lease_sai"),
    ("bo_effective", 'or lease.get("effective_write_set", ws) != ws \\\n', "\\\n", "lease_sai"),
    *nhom("lease_sai", 'for k in ("packet_id", "lease_id")):', bo_dang_ten='for k in ("lease_id",)):', bo_dang_lease_id='for k in ("packet_id",)):'),
    ("goi_nhan_oid", "or hieu_luc and not m[1]:", "or False:", "lease_sai"),
    ("bo_chot_origin", "    if not MAU_ORIGIN.fullmatch(", "    if False and not MAU_ORIGIN.fullmatch(", "lease_sai"),
    ("lease_hong_sap", "except (lp.Chan, OSError) as e:", "except OSError as e:", "lease_sai"),
    ("bo_ho_canon", "if not may or not re.search(", "if False and not re.search(", "ho_canon"),
    ("ho_canon_ca_chu_thich", '\\{[^\\n}]*"deepseek"', '.*"deepseek"', "ho_canon"),
    *nhom("nguon_yeu_cau", "if len(khop) != 1:", adr_thieu_duoc_qua="if len(khop) > 1:", adr_trung_duoc_qua="if len(khop) < 1:"),
    *nhom("nguon_yeu_cau", "<= cuoi <= len(dong) for dau, cuoi in doan):\n", bo_vuot_cuoi="<= cuoi for dau, cuoi in doan):\n",
          vuot_cuoi_doan_dau="<= cuoi <= len(dong) for dau, cuoi in doan[-1:]):\n"),
    ("adr_moi_duoi", ' and p.endswith(".md")]', "]", "goi_du"),
    ("bo_chot_cr", 'if "\\r" in t or "\\0" in t:', 'if "\\0" in t:', "nguon_yeu_cau"),
    ("bo_chot_nul", 'if "\\r" in t or "\\0" in t:', 'if "\\r" in t:', "ban_va_sai"),
    ("bo_duong_them", "        if not _duong_sach(p):", "        if False:", "nguon_yeu_cau"),
    ("bo_xuong_dong_cuoi", 'if p in l["ws"] and not t.endswith("\\n"):', "if False:", "nguon_yeu_cau"),
    ("bo_chot_ws", "if tep not in dich:", "if dich.setdefault(tep, _blob(goc, l[\"nen\"], tep)) == 0:", "ban_va_sai"),
    ("khop_nhieu_cho", "for i in range(len(van)))) != 1:", "for i in range(len(van)))) < 1:", "ban_va_sai"),
    ("khop_giua_dong", '"\\n" + _van(cu[1], tep, RC_VA), "\\n" + tim', '"\\n" + _van(cu[1], tep, RC_VA), tim', "ban_va_sai"),
    ("bo_chot_tim_rong", "if (cu is None) != (not tim):", "if cu is not None and not tim:", "ban_va_sai"),
    ("de_tep_rong", "    if any(x and not x[1] for x in dich.values()):", "    if False:", "ban_va_sai"),
    ("khong_doi_duoc_qua", "    if dich == nen:", "    if False:", "ban_va_sai"),
    *nhom("ban_va_sai", "    if o or trong or not ra:", nhan_cum_cut="    if trong or not ra:", nhan_tep_treo_cuoi="    if o or not ra:"),
    ("nhan_tep_treo_giua", 'lenh.startswith(" TEP ") and not trong:', 'lenh.startswith(" TEP "):', "ban_va_sai"),
    ("noi_dong_dau", "lenh = dong[len(dau):]", 'lenh = " " + dong[len(dau):].strip()', "ban_va_sai"),
    ("bo_chot_sach", 'if _git(cay, "status", "--porcelain", "--untracked-files=all"):', "if False:", "ap_kiem"),
    ("de_lai_tep_luot_truoc", '            _git(cay, "rm", "-q", "--ignore-unmatch", "--", f":(literal){p}")\n', "", "ap_kiem"),
    ("ap_bang_checkout", '{x[0]},{oid},{p}")\n', '{x[0]},{oid},{p}")\n        _git(cay, "checkout-index", "-q", "-f", "--", p)\n', "ap_kiem"),
    *([("bo_quyen", "        f.chmod(int(x[0][3:], 8))\n", "", "ap_kiem")] if os.name == "posix" else []),  # Windows không có quyền thực thi
    *nhom("ap_kiem", "if _blob(goc, a.commit, p) != x]", kiem_bo_noi_dung="if False]", kiem_bo_mode="if (_blob(goc, a.commit, p) or (0, 0))[1] != (x or (0, 0))[1]]"),
    ("kiem_bo_ngoai_ws", 'if p and p not in l["ws"]]', "if False]", "ap_kiem"),
    ("kiem_dem_theo_thuoc_tinh", '"-p", "--text", ', '"-p", ', "ap_kiem"),
    ("kiem_dem_ca_ngu_canh", 'rb"(?m)^!"', 'rb"(?m)^[! ]"', "ap_kiem"),
    ("kiem_ten_la_sap", 'a.commit).decode("utf-8", "surrogateescape")', "a.commit).decode()", "ap_kiem"),
    *nhom("ap_kiem", 'if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or _git(goc, "cat-file", "-t", a.commit) != b"commit\\n":',
          kiem_moi_chu='if _git(goc, "cat-file", "-t", a.commit) != b"commit\\n":', kiem_nhan_tree='if not re.fullmatch(r"[0-9a-f]{40}", a.commit):'),
    ("kiem_doi_han", "doc_lease(goc, a.lease, hieu_luc=False)", "doc_lease(goc, a.lease)", "sau_land"),
    ("ap_bo_han", "    l = doc_lease(goc, a.lease)\n    n, _, chu", "    l = doc_lease(goc, a.lease, hieu_luc=False)\n    n, _, chu", "sau_land"),
)

def chay_ca(ten, nguon=NGUON):
    with tempfile.TemporaryDirectory(prefix="dsbv_", ignore_cleanup_errors=True) as tm:
        try:
            CA[ten](Ca(ten, nguon, tm))
        except Exception as e:  # noqa: BLE001 — trả nguyên ngoại lệ, không đổi kiểu
            return e

def dot_bien(muc):
    ten, cu, moi, dich = muc
    nguon = NGUON
    for x, y in [(cu, moi)] if type(cu) is str else zip(cu, moi, strict=True):
        if NGUON.count(x) != 1:
            return f"{ten}: mốc khớp {NGUON.count(x)} lần"
        nguon = nguon.replace(x, y)
    e = chay_ca(dich, nguon)
    giet = isinstance(e, TinHieuChotCa) and e.ca == dich and e.loai in ("rc", "chot")
    return None if giet else f"{ten}: {getattr(e, 'loai', type(e).__name__)} {e}"

TU_KIEM = (  # không cái nào được tính là giết: hai lỗi vô can, một ở ca có lệnh đo "không sập"; một đột biến chỉ đổi chữ
    *((f"vo_can_{ca}", "def lenh_goi(a, goc):\n", "def lenh_goi(a, goc):\n    raise AttributeError\n", ca) for ca in ("ba_luot", "lease_sai")),
    ("chi_doi_chu", '"lượt sửa cần --log;', '"thiếu --log;', "ba_luot"))

def ca_nen(ten):
    e = chay_ca(ten)
    return e and f"{ten}: {type(e).__name__} {e}"

def main():
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as nhom:
        hong, song, tk = ([x for x in nhom.map(f, ds) if x] for f, ds in ((ca_nen, CA), (dot_bien, DB), (dot_bien, TU_KIEM)))
    if [x.split()[:2] for x in tk] != [["vo_can_ba_luot:", "AttributeError"], ["vo_can_lease_sai:", "AttributeError"], ["chi_doi_chu:", "noi"]]:
        hong.append(f"tự kiểm bộ chấm: {tk}")
    for x in [*hong, *song]:
        print("HONG", x[:700])
    print(f"deepseek_ban_va tests: {len(CA) - len(hong)}/{len(CA)} ca QUA · {len(DB) - len(song)}/{len(DB)} dot bien GIET")
    return 1 if hong or song else 0

if __name__ == "__main__":
    sys.exit(main())

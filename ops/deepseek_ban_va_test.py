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
A0, GHI = "mot\nhai\nba\nhai\n", Path.write_bytes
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
        manh += [{"choices": [{"delta": {}, "finish_reason": ly_do}], "usage": {"total_tokens": 7, "long": {"a": 1}}}] if ly_do else []
        self.wfile.write(chu if type(chu) is bytes else "".join(f"data: {x}\n\n" for x in [*map(json.dumps, manh), "[DONE]"]).encode() if ma == 200 else chu.encode())

class Ca:  # một kho tạm: origin bare, clone `goc`, worktree hồ sơ `hs`, worktree mã `cay`
    def __init__(self, ten, nguon, tm):
        self.ten, self.m, self.tm = ten, nap(nguon), Path(tm)
        self.goc, self.hs, self.cay = self.tm / "goc", self.tm / "hs", self.tm / "cay"
        gg(self.tm, "init -q --bare -b master xa.git", "init -q -b master goc", f"-C goc remote add origin {URL}", "init -q khac",
           f"-C khac remote add origin {URL}-khac")
        g(self.goc, "config", f"url.{(self.tm / 'xa.git').as_posix()}.insteadOf", URL)
        ghi(self.goc, **{"a.txt": A0, "b.txt": "x\n", "c.txt": "ngoai\n", "cut.txt": "khong xuong dong", "docs/adr/0072-a.md": "a\n", "docs/adr/0072-b.md": "b\n", "crlf.txt": b"a\r\n", "to.txt": "".join(f"d{i}\n" for i in range(1, 10)),
                         "docs/adr/0071-x.md": "LUAT-BAY-MOT\n", "docs/adr/0071-x.txt": "x\n", "chay.sh": "x\n", ".claude/dev/packet_loop.py": 'HO_CANON = {"deepseek": "deepseek"}\n'})
        (self.goc / "chay.sh").chmod(0o755)
        self.nen = self.commit(self.goc, "master")
        for nhanh, cay in (("ops/hs", self.hs), ("agent/x", self.cay)):
            g(self.goc, "worktree", "add", "-q", "-b", nhanh, str(cay))
        self.dang, self.dau, self.hoi_gh = [], "@@" + hashlib.sha256(b"L1").hexdigest()[:8], []
        self.m.lp.GOI_GH = lambda *a: self.hoi_gh.append((os.environ.get("GH_HOST"), a[-1])) or subprocess.CompletedProcess(a, not {"--paginate", "--slurp"} <= {*a}, json.dumps([self.dang]), "")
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
             "du_kien_dong_them": 5, "chi_dinh_executor": "deepseek@ADR-0071", "assurance_target": "cross_approved", "granted_by": "ducthangho", "lease_expires_at_utc": HAN,
             "review_class": "sensitive", "effective_review_class": "sensitive", "reviewed_sha_required": self.nen, "start_from_sha": self.nen,
             "write_set": ["a.txt", "planned:" + MOI], "spec_path": SPEC, "spec_hash": hashlib.sha256(spec.encode()).hexdigest(), **doi}
        l = {k: v for k, v in l.items() if v is not None}
        ghi(self.hs, **{SPEC: spec, tep: json.dumps(l)})
        if dang:
            self.dang.append({"user": {"login": dang}, "body": self.m.lp.dung_than(l, tep).replace("\n", "\r\n")})
        return self.commit(self.hs, "ops/hs")

    def chay(self, rc, noi, *a, khong_sap=()):  # `khong_sap`: lớp ngoại lệ mà RIÊNG lệnh này đo; lệnh ấy phải đứng sau một đối chứng đi cùng đường
        ra, loi = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi), contextlib.chdir(self.tm), mock.patch.dict(
                os.environ, GIT_DIR="khong-co", GIT_THU_PAT="bima\r\n-19\r\n", GIT_RONG_PAT=" \r\n" * 5):  # công cụ phải tự bỏ GIT_DIR; --ho-so nhận cả đường tương đối
            try:
                that = self.m.main([a[0], "--lease", self.ls, "--ho-so", self.duong_hs, "--goc", str(self.goc), *a[1:]])
            except khong_sap as e:
                self.chot(False, f"{a}: sập {e!r}"[:400])
            self.chot("GIT_DIR" in os.environ, "không trả lại biến môi trường")
        self.chot(that == rc, f"{a}: đòi rc={rc} ({noi}), được rc={that}: {loi.getvalue()[-400:]}", "rc")
        self.chot(noi in ra.getvalue() + loi.getvalue(), f"{a}: rc={rc} đúng nhưng không nói {noi!r}: {loi.getvalue()[-400:]}", "noi")
        return ra.getvalue()

    def goi(self, rc=0, noi="", *a, tra=None, khong_sap=()):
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
    nguon = ((SPEC, mong["lease_oid"], "Theo ADR-0071.\n"), ("a.txt", c.nen, A0), (MOI, c.nen, None), ("docs/adr/0071-x.md", c.nen, "LUAT-BAY-MOT\n"))
    c.chot(b["nguon"] == [{"tep": t, "commit": o, "sha256": x and hashlib.sha256(x.encode()).hexdigest(), "doan": None} for t, o, x in nguon]
           and tra.decode() == c.tot()[1], f"nguồn {b['nguon']}")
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
    for _ in range(2):  # đối chứng: cả khi hồ sơ trống lẫn khi đã có một lượt
        c.gui(10, "HTTP 429", tra=(429, "", None))
    c.goi(10, "HTTP 429", "--model", "m\udcff", tra=(429, "", None), khong_sap=UnicodeEncodeError)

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
    c.may.hang.append(c.tot())
    with mock.patch.object(c.m, "HET_GIO_LUOT", -1):
        c.chot(c.m.goi_api("m", [])[0]["trang_thai"] == "dut", "quá giờ cả lượt")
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
    for c.duong_hs in ("hs/ops", ".", "khac"):  # thư mục con, thư mục ngoài git, kho khác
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
    c.goi(9, "3/3", *c.log())
    sau = g(c.hs, "rev-parse", "HEAD")
    c.m._git(c.hs, "-c", "core.protectNTFS=false", "update-index", "--index-info",
             vao=f"100644 {g(c.hs, 'rev-parse', f'HEAD:{LEASE}')}\t{SO}/goi-1/co\ttab\n".encode())
    gg(c.hs, "commit -qm tab", "push -q origin HEAD:refs/tags/luu-tru/ops/hs", f"reset -q --hard {khong}", "push -qf origin HEAD:refs/heads/ops/hs")
    c.goi(9, "3/3", *c.log(), khong_sap=ValueError)  # hồ sơ chỉ còn ở tag lưu trữ vẫn được đếm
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
    c.gui(0, "", *c.log("x" * 200_000), *c.log("x" * 200_000, "log2"), tra=c.tot())
    c.goi(2, "không đọc được log", "--log", "khong-co")
    for noi, chu in (("pkg_secret_scan rc=1", "x GOCSPX-" + "a" * 24), ("GIT_THU_PAT", "in ra bima\n-19 day\n"), ("UTF-8", b"loi \xff\n"), ("NUL", "loi \0\n")):
        c.goi(7, noi, *c.log(chu))
    c.goi(7, "trần", *c.log("x" * 200_000), *c.log("x" * 200_001, "log2"))
    c.chot(len(c.may.nhan) == 2, "log bị chặn thì không gọi API")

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
                     ("lệch spec_hash", {"spec_hash": "0" * 64}), *(("sai dạng", {"write_set": [x]}) for x in ("../x", "a\\b", "x/a:b", "a\tb")), ("sai dạng", {"start_from_sha": 10 ** 39}),
                     ("sai dạng", {"effective_write_set": ["a.txt"]}), ("sai dạng", {"packet_id": "../x"}), ("sai dạng", {"packet_id": 7}),
                     ("sai dạng", {"lease_id": "L.1"}), ("sai dạng", {"spec_path": "ops/./specs/P.md"}), ("người giữ duy nhất", {"da_bi_thay_the": "L2"}),
                     ("chưa đăng", {"dang": None}), ("chưa đăng", {"dang": "ai-do"})):
        c.dang.clear()
        c.lease(**doi)
        c.goi(4, noi, khong_sap={"start_from_sha": TypeError, "chi_dinh_executor": c.m.lp.Chan}.get(next(iter(doi)), ()))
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
    c.goi(4, "Chan")
    c.lease()
    c.goi(0, "", tra=c.tot())
    c.lease(write_set="a")  # `ai-dang-giu` cũng chặn dạng này; `kiem` thì chỉ còn chốt của công cụ
    c.chay(4, "sai dạng", "kiem", "--commit", c.nen)
    c.lease(dang=None, du_kien_dong_them=6)
    c.goi(4, "khác bản đã đăng")
    c.lease()
    cu, c.ls = c.ls, f"origin/ops/cu:{LEASE}"  # bản gốc còn ở nhánh khác sau khi lease bị rút hoặc bị thay bởi một lease đã hết hạn
    g(c.hs, "push", "-q", "origin", "HEAD:refs/heads/ops/cu")
    for doi in ({"status": "withdrawn"}, {"da_bi_thay_the": "L3"}):
        c.lease(dang=None, tep="ops/leases/l3.yaml", lease_id="L3", thay_the_cho="L1", lease_expires_at_utc="2026-01-01T00:00:00Z")
        c.lease(dang=None, **doi)
        c.goi(4, "bản khác của lease này", *c.log())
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
    c.dang[:0] = [None, {"user": None}, {"user": {"login": "github-actions[bot]"}, "body": None}]  # trang lệch dạng không làm sập
    c.goi(2, "lượt sửa cần --log", khong_sap=AttributeError)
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
    for rc, c.ls in ((4, "origin/ops/khong-co:" + LEASE), (2, "origin/a..b:" + LEASE), (2, LEASE)):
        c.goi(rc)

def ca_ho_canon(c):
    ghi(c.goc, **{".claude/dev/packet_loop.py": 'HO_CANON = {"claude": "claude"}  # "deepseek": x\n'})
    c.commit(c.goc, "master")
    c.goi(4, "điều h")

def ca_nguon_yeu_cau(c):
    for noi, *a in (("không có ở nền", MOI + ":1-1"), ("vượt cuối", "a.txt:1-5"), ("vượt cuối", "a.txt:1-5", "a.txt:2-3"), ("ngược", "a.txt:3-2"), ("phải là", "a.txt")):
        c.goi(2, noi, *(x for doan in a for x in ("--doan", doan)))
    c.goi(2, "phải là", "--doan", "a.txt:1-" + "9" * 5000, khong_sap=ValueError)
    for rc, noi, tep in ((2, "không có ở nền", "khong.txt"), (2, "không sạch", "docs/../b.txt"), (7, "có CR", "crlf.txt")):
        c.goi(rc, noi, "--tep", tep)
    for so, cau in (("0099", "ADR-0099"), ("0072", "docs/adr/0072-a.md")):
        c.lease(spec=f"Theo ADR-0071 và {cau}.\n")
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

def ca_tra_loi_cr(c):  # .gitattributes thật của kho đổi CRLF khi commit: lượt vẫn phải nguyên, kể lại đúng từng byte
    c.sua(**{".gitattributes": (ROOT / ".gitattributes").read_bytes()})
    tra = [va(c.dau, ("a.txt", "mot\n", x)) for x in ("x\r\n", "x\ry\r\r\n", "\0\r\n")]
    for i, x in enumerate(tra):
        c.gui(12, "CR hoặc NUL", *(c.log("a\r\nb\rc\n") if i else ()), tra=(200, x, "stop"))
        c.chay(12, "CR hoặc NUL", "ap", "--cay", str(c.cay))
    c.chot([t["content"] for t in c.may.nhan[2][1]["messages"] if t["role"] == "assistant"] == tra[:2], "câu trả lời kể lại lệch byte")

def ca_dia_day(c):  # đĩa đầy sau khi API đã trả lời: lượt vẫn mất, mã thoát phải nói thế
    with mock.patch.object(Path, "write_bytes", lambda f, b: GHI(f, b) if f.name != "tra_loi.txt" else os.stat(c.tm / "khong-co")):
        c.gui(11, "đã tính", tra=c.tot())
    with mock.patch.object(c.m, "TRAN_BYTE", 9):
        c.goi(7, "yêu cầu dài", *c.log())
    for _ in range(2):  # đối chứng: lượt sau kể lại lượt trước, như lệnh dưới
        c.gui(10, "HTTP 429", *c.log(), tra=(429, "", None))
    c.goi(11, "RecursionError", *c.log(), tra=(200, b"data: " + b"[" * 99_999, None), khong_sap=RecursionError)
    c.chot(c.bn(4)["trang_thai"] == "dut", "biên nhận cuối")

def ca_ap_kiem(c):
    c.lease(write_set=["a.txt", "planned:" + MOI, "chay.sh", "planned:thu/moi.txt", "planned:vang.txt"])  # chay.sh không bị sửa: ap vẫn phải giữ quyền thực thi
    c.chay(4, "chưa có lời gọi nào", "ap", "--cay", str(c.cay))
    c.goi(tra=c.tot(("a.txt", "mot\n", "MOT\n"), (MOI, "", "m\n"), ("thu/moi.txt", "", "t\n")))
    c.chay(4, "chưa ở trên origin", "ap", "--cay", str(c.cay))
    c.day()
    ghi(c.cay, thu="tep\n")  # `thu` là tệp thì không tạo được thu/moi.txt
    gg(c.cay, "add -A", "commit -qm thu")
    c.chay(12, "", "ap", "--cay", str(c.cay))
    c.chot((c.cay / "a.txt").read_bytes() == A0.encode(), "từ chối mà vẫn áp dở")
    gg(c.cay, "reset -q --hard HEAD~1")
    ghi(c.goc / ".git/info", exclude="m*i.txt\n")
    ghi(c.cay, **{MOI: "cua nguoi khac\n"})
    c.chay(12, "git đang bỏ qua", "ap", "--cay", str(c.cay))
    gg(c.cay, "clean -xfdq", "config core.autocrlf true")
    c.chay(4, "origin của", "ap", "--cay", str(c.tm / "khac"))
    with mock.patch.object(Path, "write_bytes", lambda f, b: GHI(f, b + b"thua" if f.name == "a.txt" else b)):
        c.chay(12, "byte trên đĩa", "ap", "--cay", str(c.cay))
    gg(c.cay, "reset -q --hard", "clean -xfdq")
    c.chay(0, "đã áp", "ap", "--cay", str(c.cay / "docs"))
    c.chot(not g(c.cay, "diff", "--name-only") and (c.cay / "a.txt").read_bytes() == b"MOT\nhai\nba\nhai\n" and (c.cay / MOI).read_bytes() == b"m\n", "nội dung áp")
    c.chay(12, "không sạch", "ap", "--cay", str(c.cay))
    c.m._git(c.cay, "add", "-A")  # dưới core.autocrlf=true, blob vẫn phải đúng từng byte
    h1 = c.commit(c.cay, "agent/x", "--refresh")
    ghi(c.goc, **{".gitattributes": "a.txt -diff\n"})
    ra = json.loads(c.chay(0, "", "kiem", "--commit", h1))
    c.chot(ra == {"schema": "deepseek_kiem.v1", "commit": h1, "goi": 1, "luot": 1, "khop": True, "dong_them": 3, "du_kien_dong_them": 5}, f"kiem: {ra}")
    c.gui(0, "", *c.log(), tra=c.tot(("a.txt", "ba\n", "BA\n"), ("thu/moi.txt", "", "t\n")))
    c.chay(13, f"a.txt, {MOI}", "kiem", "--commit", h1)
    os.link(c.cay / "a.txt", c.tm / "ngoai")  # ghi đè tại chỗ sẽ sửa luôn tệp ngoài worktree
    c.chay(0, "goi-2", "ap", "--cay", str(c.cay))
    c.chot((c.cay / "a.txt").read_bytes() == b"mot\nhai\nBA\nhai\n" and not (c.cay / MOI).exists() and (c.tm / "ngoai").read_bytes()[:3] == b"MOT", "lượt sau áp lên nền, không chồng lượt trước")
    h2 = c.commit(c.cay, "agent/x")
    c.chay(0, '"khop": true', "kiem", "--commit", h2)
    for sai in (h2[:12], g(c.cay, "rev-parse", "HEAD^{tree}"), "0" * 40):
        c.chay(2, "SHA 40", "kiem", "--commit", sai)
    if os.name == "posix":  # symlink trên Windows cần quyền riêng
        gg(c.cay, "rm -rq thu")
        (c.cay / "thu").symlink_to(c.tm)
        gg(c.cay, "add -A", "commit -qm lienket")
        c.chay(12, "symlink", "ap", "--cay", str(c.cay))
        gg(c.cay, f"reset -q --hard {h2}")
    g(c.cay, "update-index", "--chmod=+x", "a.txt")
    c.chay(13, "ở: a.txt", "kiem", "--commit", c.commit(c.cay, "agent/x", "--refresh"))
    g(c.cay, "reset", "-q", "--hard", h2)
    ghi(c.cay, **{"b.txt": "them\n"})
    c.chay(13, "b.txt", "kiem", "--commit", c.commit(c.cay, "agent/x"))
    g(c.cay, "reset", "-q", "--hard", h2)
    c.m._git(c.cay, "update-index", "--index-info", vao=f"100644 {g(c.cay, 'rev-parse', 'HEAD:b.txt')}\tla".encode() + b"\xff\n")
    c.chay(13, "ở: la", "kiem", "--commit", c.commit(c.cay, "agent/x", "--refresh"), khong_sap=UnicodeDecodeError)

def ca_sau_land(c):  # lease đã hết hạn và đã bị sửa khi rút: ap từ chối; kiem vẫn đo được bằng đúng bản đã đăng
    c.goi(tra=c.tot())
    c.dang.clear()
    cu = c.lease(lease_expires_at_utc="2026-01-01T00:00:00Z")
    c.chay(4, "hết hạn", "ap", "--cay", str(c.cay))
    c.lease(dang=None, lease_expires_at_utc="2026-01-01T00:00:00Z", status="withdrawn")
    c.chay(4, "khác bản đã đăng", "kiem", "--commit", c.nen)
    c.ls = f"{cu}:{LEASE}"
    c.chay(13, "a.txt", "kiem", "--commit", c.nen)
    (c.tm / "xa.git").rename(c.tm / "mat.git")
    c.chay(4, "git fetch", "kiem", "--commit", c.nen)

CA = {k[3:]: v for k, v in list(globals().items()) if k.startswith("ca_")}
nhom = lambda cu, **moi: [(ten, cu, x) for ten, x in moi.items()]  # noqa: E731 — nhiều đột biến trên cùng một mốc
go = lambda moi, **cu: [(ten, x, moi) for ten, x in cu.items()]  # noqa: E731 — nhiều mốc cùng đổi thành một chuỗi
# {ca đích: [(tên, chuỗi cũ, chuỗi mới)]}. bo_han, moi_vai: cổng lease giữ cùng chốt, nên phải gỡ cả hai thì hành vi mới đổi
DB = [(*x, ca) for ca, ds in {
    "goi_du": (*go("", bo_tung_trang='"--paginate", "--slurp", ', bo_adr="        adr += khop\n"), ("khoa_that", '"Authorization": KHOA_GIA', '"Authorization": "Bearer " + os.environ.get("DEEPSEEK_API_KEY", "")'),
        ("giu_usage_long_nhau", '{k: v for k, v in d["usage"].items() if type(v) is int}', 'd["usage"]'), ("nguon_sai_commit", '"commit": l["nen"], ', '"commit": oid, '), ("adr_moi_duoi", ' and p.endswith(".md")]', "]"),
        ("bo_done", 'if dong == b"data: [DONE]":', "if False:")),
    "ba_luot": (*nhom('"content": x["tin"]}', bo_log_cu='"content": x["tin"].partition("# LOG")[0]}', dung_lai_tu_doi_so='"content": _tin(goc, l, l["oid"], d := x["bn"]["co_dac_ta"], _chon(goc, l, a, d), [])[0]}'),
        *nhom('for x in so[tinh[0]["goi"] - 1 if tinh else len(so):] if', ke_theo_luot_tinh="for x in tinh if", ke_tu_choi_dau="for x in so if"), ("bo_doi_log", "if bool(tinh) != bool(a.log):", "if a.log and not tinh:"),
        ("bo_tra_loi_cu", '        if x["bn"]["trang_thai"] == "xong":\n            tin', "        if False:\n            tin"), ("log_giu_cr", '_van(b.replace(b"\\r\\n", b"\\n").replace(b"\\r", b"\\n"),', "_van(b,"),
        ("tran_4", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 3,", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 4,"), ("giu_bien_git", 'if not k.upper().startswith("GIT_") or GIT_DUOC.match(k)}', "}"),
        ("ho_so_tuong_doi", "a.ho_so, a.env = os.path.abspath(a.ho_so),", "a.env ="), ("khong_tra_moi_truong", "        os.environ.update(a.env)\n", ""), ("bo_lich_su", "    for x in ke:\n", "    for x in ke[-1:]:\n")),
    "log_luot_dau": (("nhan_log_luot_dau", "if bool(tinh) != bool(a.log):", "if tinh and not a.log:"), ("model_la_sap", '.encode("utf-8", "backslashreplace")', ".encode()")),
    "ho_so": (*nhom("        mong = _co_dinh(l, n) |", bo_khoa_schema='        mong = _co_dinh(l, n) | {"schema": bn["schema"]} |', bo_khoa_goi='        mong = _co_dinh(l, n) | {"goi": bn["goi"]} |'),
        *go(":", bo_lech_nhanh=" or any(len(x) != 1 for x in muc.values()):", bo_dem_tep=" and len(tep) == len(log) + 2:"), *go("", bo_kieu=" and all(type(v) is (KHOA | KHOA_API).get(k) for k, v in bn.items())",
            bo_dang_chuan='_dong(bn) == tep["bien_nhan.json"] and', bo_trang_thai=' and bn["trang_thai"] in TRANG_THAI', bo_du_khoa=" and bn.keys() >= KHOA.keys()"), ("chi_xem_goi", 'tm.rglob("*")', 'tm.glob("goi-*/*")'),
        ("bo_loai_cay", '    if any(loai != "tree" for loai, _ in co):', '    if (co := {x for x in co if x[0] == "tree"}) is None:'), ("bo_lien_tuc", 'if goi != {f"goi-{n}" for n in range(1, len(goi) + 1)} or', "if"),
        ("bo_so_cuc_bo", '        if f.is_symlink() or loai != ("tree" if f.is_dir() else "blob") or', "        if False and"), ("bo_tag_luu_tru", '"refs/remotes/origin", "refs/tags/luu-tru")', '"refs/remotes/origin")'),
        ("ho_so_khong_phai_goc", "        if not os.path.samefile(a.ho_so, _goc_cay(a.ho_so)):", "        if False:"), ("hong_mat_dac_ta", 'co_dac_ta = not any(x["bn"]["co_dac_ta"] for x in ke)', "co_dac_ta = not tinh"),
        ("bo_bam_log", ' "log_sha256": [_bam(x.encode()) for x in log], "tra', ' "tra'), ("ho_so_kho_khac", "in (a.goc, a.ho_so, getattr(", "in (a.goc, getattr("), ("cat_moi_tab", 'x.split("\\t", 1)', 'x.split("\\t")'),
        ("cuc_bo_la_tep", "    if os.path.lexists(tm) and", "    if False and"), ("bo_bam_ho_so", '"tra_loi_sha256": _bam(tep["tra_loi.txt"])}', "}"), ("bo_prune", '"-q", "--prune", "origin"', '"-q", "origin"'),
        ("bo_nguon", '{"nguon": nguon, "log', '{"log')),
    "ap_kiem": (*nhom("if _blob(goc, a.commit, p) != x]", kiem_bo_noi_dung="if False]", kiem_bo_mode="if (_blob(goc, a.commit, p) or (0, 0))[1] != (x or (0, 0))[1]]"),
        *nhom('if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or _git(goc, "cat-file", "--batch-check=%(objecttype)", vao=a.commit.encode()) != b"commit\\n":', kiem_moi_chu='if _git(goc, "cat-file", "--batch-check=%(objecttype)", vao=a.commit.encode()) != b"commit\\n":',
            kiem_nhan_tree='if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or not _git(goc, "cat-file", "-e", a.commit) == b"":',
            kiem_sha_vang='if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or _git(goc, "cat-file", "-t", a.commit) != b"commit\\n":'), ("ap_bo_unlink", "        f.unlink(missing_ok=True)  #", "        #"),
        *go("", de_lai_tep_luot_truoc='            _git(cay, "rm", "-q", "--ignore-unmatch", "--", f":(literal){p}")\n', ap_bo_index='        _git(cay, "update-index", "--add", "--cacheinfo", f"{x[0]},{oid},{p}")\n',
            ap_bo_mkdir="        f.parent.mkdir(parents=True, exist_ok=True)\n", ap_rm_doi_co_tep='"--ignore-unmatch", '), *([("ap_cha_symlink", " or f.parent.resolve() != f.parent", "")] if os.name == "posix" else []),
        *go(":", ap_de_tep_bo_qua=' or _git(cay, "ls-files", "--others", "--", *(f":(literal){p}" for p in dich)):', ap_bo_tien_kiem=" or any(q.is_file() for q in f.parents):"),
        ("ap_bang_checkout", '{x[0]},{oid},{p}")\n', '{x[0]},{oid},{p}")\n        _git(cay, "checkout-index", "-q", "-f", "--", p)\n'), ("ap_thu_muc_con", "cay = _goc_cay(a.cay)", "cay = Path(a.cay)"),
        ("cay_kho_khac", 'for kho in (a.goc, a.ho_so, getattr(a, "cay", a.goc)):', "for kho in (a.goc, a.ho_so):"), ("bo_chot_sach", 'if _git(cay, "status", "--porcelain", "--untracked-files=all") or', "if"),
        *([("bo_quyen", "        f.chmod(int(x[0][3:], 8))\n", "")] if os.name == "posix" else []), ("kiem_ten_la_sap", 'a.commit).decode("utf-8", "surrogateescape")', "a.commit).decode()"),
        ("kiem_bo_ngoai_ws", 'if p and p not in l["ws"]]', "if False]"), ("ap_bo_doc_lai", "if f.read_bytes() != x[1]:", "if False:"), ("kiem_dem_theo_thuoc_tinh", '"-p", "--text", ', '"-p", '),
        ("kiem_dem_ca_ngu_canh", 'rb"(?m)^!"', 'rb"(?m)^[! ]"')),
    "nguon_yeu_cau": (*nhom("if len(khop) != 1:", adr_thieu_duoc_qua="if len(khop) > 1:", adr_trung_duoc_qua="if len(khop) < 1:"), ("bo_xuong_dong_cuoi", 'if p in l["ws"] and not t.endswith("\\n"):', "if False:"),
        *nhom("<= cuoi <= len(dong) for dau, cuoi in doan):\n", bo_vuot_cuoi="<= cuoi for dau, cuoi in doan):\n", vuot_cuoi_doan_dau="<= cuoi <= len(dong) for dau, cuoi in doan[-1:]):\n"),
        ("bo_duong_them", "        if not _duong_sach(p):", "        if False:"), ("bo_chot_cr", 'if "\\r" in t or "\\0" in t:', 'if "\\0" in t:'), ("doan_so_qua_dai", "(\\d{1,9})-(\\d{1,9})", "(\\d+)-(\\d+)"),
        ("doan_tep_moi_im_lang", " or doan is not None):", "):"), ("adr_bo_duong_dan", "(?:ADR-|docs/adr/)", "ADR-")),
    "dia_day": (("dia_day_ma_4", "    except OSError as e:\n        raise Dung(RC_LUOT", "    except KeyError as e:\n        raise Dung(RC_LUOT"), ("bo_tran_byte", "> TRAN_BYTE:", "> 10**12:"),
        ("sse_long_sau_sap", "AttributeError, TypeError, RecursionError) as e:", "AttributeError, TypeError) as e:")),
    "loi_may_chu": (*nhom("if 400 <= e.code < 500 and", mien_5xx="if 400 <= e.code and", mien_3xx="if e.code < 500 and"), *nhom("if isinstance(e.reason, CHUA_NOI) or", mien_moi_urlerror="if True or",
            loi_noi_tinh_luot="if"), *nhom("(socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError)", mien_moi_loi_tls="(ssl.SSLError,)",
            mien_thieu_dns="(ConnectionRefusedError, ssl.SSLCertVerificationError)", mien_thieu_chung_chi="(socket.gaierror, ConnectionRefusedError)"), ("surrogate_sap", '.encode("utf-8", "replace").decode()', ""),
        *nhom('.encode("utf-16-le", "surrogatepass").decode("utf-16-le")]', khong_ghep_surrogate="]", surrogate_le_thanh_xong='.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")]'),
        ("tunnel_tinh_luot", ' or str(e.reason).startswith("Tunnel connection failed"):', ":"), ("theo_chuyen_huong", "build_opener(_KhongChuyenHuong)", "build_opener()"), ("mien_499", "not in (408, 499):", "!= 408:"),
        ("bo_het_gio", "if time.monotonic() > het:", "if False:")),
    "sau_land": (("nuot_loi_git", '    if p.returncode:\n        raise Dung(RC_LEASE, f"git', '    if False:\n        raise Dung(RC_LEASE, f"git'), ("kiem_doi_han", "    if hieu_luc:\n", "    if True:\n"),
        ("ap_bo_han", "    l = doc_lease(goc, a.lease)\n    n, _, chu", "    l = doc_lease(goc, a.lease, hieu_luc=False)\n    n, _, chu")),
    "log_bi_mat": (*nhom('len(w := v.replace("\\r\\n", "\\n").replace("\\r", "\\n").strip()) >= 8', env_12='len(w := v.replace("\\r\\n", "\\n").replace("\\r", "\\n").strip()) >= 12', env_giu_xuong_dong="len(w := v) >= 8",
            env_giu_crlf="len(w := v.strip()) >= 8", env_nguong_truoc_strip="len(v) >= 8 and (w := v.strip()) is not None"), *nhom("for v in ra)) > TRAN_LOG:", bo_tran_log="for v in ra[:1])) > TRAN_LOG:",
            tran_log_lech_mot="for v in ra)) >= TRAN_LOG:"), ("log_vang_ma_4", "        except OSError as e:\n            raise Dung(RC_ARG", "        except KeyError as e:\n            raise Dung(RC_ARG"),
        ("bo_quet_bi_mat", '    if p.returncode:\n        raise Dung(RC_GUI, f"pkg', '    if False:\n        raise Dung(RC_GUI, f"pkg'), ("quet_env_da_loc", "for k, v in env.items()", "for k, v in os.environ.items()"),
        ("log_thay_ky_tu", "_van(b.replace(", '_van(b.decode("utf-8", "replace").encode().replace('), ("bo_quet_env", "    if lo:\n", "    if False:\n")),
    "lease_sai": (*nhom("            if lease_id.encode() in than:\n                raise", yaml_hong_khac_chan="            if True:\n                raise",
            yaml_hong_bo_qua="            if False:\n                raise"), *nhom("for x in [*ws, spec]) \\\n", bo_duong_ws="for x in [spec]) \\\n", bo_duong_spec="for x in ws) \\\n"),
        *nhom('for k in ("packet_id", "lease_id")):', bo_dang_ten='for k in ("lease_id",)):', bo_dang_lease_id='for k in ("packet_id",)):'), ("bo_effective", 'or lease.get("effective_write_set", ws) != ws \\\n', "\\\n"),
        *go("", bo_cong_lease="            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)\n", duong_cheo_nguoc=' and "\\\\" not in p', duong_ky_tu_an=" and p.isprintable()", gh_host_la='GH_HOST="github.com", ',
            lease_hai_cham='or ".." in chuoi ', duong_hai_cham=' and ":" not in p'), *go("]", ai_dang_cung_duoc=' and c["user"].get("login") == BOT]', trang_lech_sap="if type(c) is dict]"),
        *go("or False:", bo_spec_hash='or _bam(dac_ta[1] or b"") != lease.get("spec_hash"):', moi_provider='or lease.get("provider") != "deepseek":', goi_nhan_oid="or hieu_luc and not m[1]:"),
        ("khu_trung_truoc_duoi", 're.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than)}', '{x[2]: x for x in sorted(re.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than), reverse=True)}.values()}'),
        ("loc_id_bang_byte", "        try:\n            x = lp._yaml", "        if lease_id.encode() not in than:\n            continue\n        try:\n            x = lp._yaml"),
        ("moi_vai", ('if lease.get("role") != "executor" or', "            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)\n"), ("if", "")), ("lease_hong_sap", "except (lp.Chan, OSError) as e:", "except OSError as e:"),
        ("bo_han", ("<= datetime.now(timezone.utc):", "if k.returncode != lp.RC_DANG_GIU or"), ("is None:", "if False and")), ("bo_ban_khac", "    if any(x != lease for x in", "    if False and any(x != lease for x in"),
        ("bo_ban_o_tag", '"refs/heads", "refs/remotes", "refs/tags/luu-tru")', '"refs/heads", "refs/remotes")'), ("bo_chot_origin", "    if not MAU_ORIGIN.fullmatch(", "    if False and not MAU_ORIGIN.fullmatch("),
        ("bo_ban_chieu", "    if not any(x.replace(", "    if False and not any(x.replace("), ("nhan_symlink", "if mode in THUONG else None", 'if mode != "040000" else None'),
        ("bo_nguoi_giu", "if k.returncode != lp.RC_DANG_GIU or", "if False and"), ("nen_so_nguyen", 'nen if type(nen) is str else ""', "str(nen)"), ("ws_chuoi", "if type(ws) is not list or not ws", "if not ws"),
        ("than_la_sap", 'if type(c.get("body")) is str and', "if"), ("tin_replace", ', GIT_NO_REPLACE_OBJECTS="1")', ")")),
    "tinh_luot": (*nhom('if x["bn"].get("trang_thai") != "api_tu_choi"]', tinh_ca_tu_choi="]", chi_tinh_luot_xong='if x["bn"].get("trang_thai") == "xong"]'), ("mien_408", "not in (408, 499):", "!= 499:"),
        ("cut_thanh_xong", '{"stop": "xong", "length": "bi_cat"}', '{"stop": "xong", "length": "xong"}'), ("ghi_than_loi", 'loi=f"HTTP {e.code}")', 'loi=f"HTTP {e.code} {e.read(99)}")'),
        ("ghi_sau_mang", "        moi.rename(d)  #", "        d.mkdir()  #")),
    "dut_sau_khi_gui": (("dut_khong_tinh", '        bn["loi"] = type(e).__name__\n', '        bn.update(loi=type(e).__name__, trang_thai="api_tu_choi")\n'),
        ("la_thanh_xong", '.get(bn.get("finish_reason"), "dut")', '.get(bn.get("finish_reason"), "xong")')),
    "nguon_cong_khai": (("doc_cay_lam_viec", 'return mode, _git(goc, "cat-file", "blob", oid) if', 't = Path(goc) / duong\n    return mode, t.read_bytes() if t.is_file() else _git(goc, "cat-file", "blob", oid) if'),
        ("bo_to_tien", '    if _git(goc, "rev-list",', '    if False and _git(goc, "rev-list",'), ("bo_base_sha", ' or lease.get("base_sha")', "")),
    "ho_canon": (("bo_ho_canon", "if not may or not re.search(", "if False and not re.search("), ("ho_canon_ca_chu_thich", '\\{[^\\n}]*"deepseek"', '.*"deepseek"')),
    "ban_va_sai": (*nhom("    if o or trong or not ra:", nhan_cum_cut="    if trong or not ra:", nhan_tep_treo_cuoi="    if o or not ra:"), *go("if False:", de_tep_rong="if any(x and not x[1] for x in dich.values()):",
            khong_doi_duoc_qua="if dich == nen:"), ("khop_giua_dong", '"\\n" + _van(cu[1], tep, RC_VA), "\\n" + tim', '"\\n" + _van(cu[1], tep, RC_VA), tim'),
        ("bo_chot_ws", "if tep not in dich:", 'if dich.setdefault(tep, _blob(goc, l["nen"], tep)) == 0:'), ("nhan_tep_treo_giua", 'lenh.startswith(" TEP ") and not trong:', 'lenh.startswith(" TEP "):'),
        ("khop_nhieu_cho", "for i in range(len(van)))) != 1:", "for i in range(len(van)))) < 1:"), ("bo_chot_tim_rong", "if (cu is None) != (not tim):", "if cu is not None and not tim:"),
        ("noi_dong_dau", "lenh = dong[len(dau):]", 'lenh = " " + dong[len(dau):].strip()'), ("bo_chot_nul", 'if "\\r" in t or "\\0" in t:', 'if "\\r" in t:')),
    "tra_loi_cr": (("cr_khong_tra_lai", '.decode().replace("\\r\\r\\n", "\\r\\n")', ".decode()"), ("cr_theo_git", '.replace("\\r\\n", "\\r\\r\\n").encode()', ".encode()")),
}.items() for x in ds]

def chay_ca(ten, nguon=NGUON):
    with tempfile.TemporaryDirectory(prefix="dsbv_", ignore_cleanup_errors=True) as tm:
        try:
            CA[ten](Ca(ten, nguon, tm))
        except BaseException as e:  # noqa: BLE001 — cả SystemExit: trả nguyên ngoại lệ, không đổi kiểu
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

# Không cái nào được tính là giết: đột biến chỉ đổi chữ, và ngoại lệ ĐÚNG lớp mà ca đo nhưng ném ở chỗ vô can
SAP = {"nguon_yeu_cau": "ValueError()", "ho_so": "ValueError()", "log_luot_dau": 'UnicodeEncodeError("", "", 0, 0, "")', "dia_day": "RecursionError()",
       "lease_sai": "AttributeError()", "ap_kiem": 'UnicodeDecodeError("", b"", 0, 0, "")'}
TU_KIEM = [("chi_doi_chu", '"lượt sửa cần --log;', '"thiếu --log;', "ba_luot")] + [(f"vo_can_{ca}", x := f"def {ham}:\n", f"{x}    raise {loi}\n", ca) for ca, loi in SAP.items()
           for ham in ("lenh_goi(a, goc)", "doc_lease(goc, chuoi, hieu_luc=True)", "_git(goc, *a, vao=None)")]

def ca_nen(ten):
    e = chay_ca(ten)
    return e and f"{ten}: {type(e).__name__} {e}"

def main():
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as nhom:
        hong, song, tk = ([x for x in nhom.map(f, ds) if x] for f, ds in ((ca_nen, CA), (dot_bien, DB), (dot_bien, TU_KIEM)))
    if [x.split()[1] for x in tk] != ["noi", *(loi.partition("(")[0] for loi in SAP.values() for _ in range(3))]:
        hong.append(f"tự kiểm bộ chấm: {tk}")
    for x in [*hong, *song]:
        print("HONG", x[:700])
    print(f"deepseek_ban_va tests: {len(CA) - len(hong)}/{len(CA)} ca QUA · {len(DB) - len(song)}/{len(DB)} dot bien GIET")
    return 1 if hong or song else 0

if __name__ == "__main__":
    sys.exit(main())

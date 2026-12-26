#!/usr/bin/env python3
"""Phản chứng của ops/deepseek_ban_va.py (#1927). Kho git tạm có origin bare thật; API giả và `gh` giả GIỮ TRẠNG THÁI: ghi mọi yêu cầu nhận
được, trả lời theo hàng đợi. Cổng lease và bộ quét bí mật là bản thật của kho. Đột biến nạp từ nguồn đã sửa trong bộ nhớ. GIET chỉ khi ca đích
đỏ vì mã thoát (`rc`) hay hành vi (`chot`) sai; chết vì ngoại lệ, hoặc vì mỗi lý do in ra đổi (`noi`), thì dòng DB phải khai đúng thứ ấy. Dòng tổng: `deepseek_ban_va tests: N/N ca QUA · M/M dot bien GIET`."""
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

def gg(goc, *lenh):
    """Chạy lần lượt vài lệnh git không có đối số chứa dấu cách."""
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

def va(dau, *cum):
    """[(tệp, tìm, thay)] → bản vá đúng dạng."""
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
            self.send_header("Location", s.dich)
        self.end_headers()
        manh = [{"model": "m-that", "id": "i", "choices": [{"delta": {"content": x}}]} for x in chu]
        manh += [{"choices": [{"delta": {}, "finish_reason": ly_do}], "usage": {"total_tokens": 7}}] if ly_do else []
        self.wfile.write("".join(f"data: {json.dumps(x)}\n\n" for x in manh).encode() if ma == 200 else chu.encode())

class Ca:
    """Một kho tạm: origin bare, clone `goc`, worktree hồ sơ `hs`, worktree mã `cay`."""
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
        threading.Thread(target=self.may.serve_forever, args=(0.01,), daemon=True).start()
        self.m.URL = f"http://127.0.0.1:{self.may.server_port}/"
        self.ls = f"origin/ops/hs:{LEASE}"
        self.lease()

    def close(self):
        self.may.shutdown()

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

    def chay(self, rc, noi, *a):
        ra, loi = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(ra), contextlib.redirect_stderr(loi), contextlib.chdir(self.tm), mock.patch.dict(
                os.environ, GIT_DIR="khong-co", GIT_THU_PAT="bimat-19"):  # công cụ phải tự bỏ GIT_DIR; --ho-so nhận cả đường tương đối
            cu = dict(os.environ)
            that = self.m.main([a[0], "--lease", self.ls, "--ho-so", "hs", "--goc", str(self.goc), *a[1:]])
            self.chot(os.environ == cu, "không trả lại biến môi trường")
        self.chot(that == rc, f"{a}: đòi rc={rc} ({noi}), được rc={that}: {loi.getvalue()[-400:]}", "rc")
        self.chot(noi in ra.getvalue() + loi.getvalue(), f"{a}: rc={rc} đúng nhưng không nói {noi!r}: {loi.getvalue()[-400:]}", "noi")
        return ra.getvalue()

    def goi(self, rc=0, noi="", *a, tra=None):
        if tra is not None:
            self.may.hang.append(tra)
        return self.chay(rc, noi, "goi", "--model", "m", *a)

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
    c.goi(0, "", "--tep", "b.txt", "--doan", "a.txt:2-3", tra=c.tot())
    c.gui(4, "chưa ở trên origin", *c.log())
    c.goi(2, "lượt sửa cần --log")
    c.gui(10, "HTTP 429", *c.log("LOG-BI-TU-CHOI\n"), tra=(429, "", None))
    c.gui(0, "log của goi-2 không được kể lại", "--tep", "to.txt", *c.log("LOG-HAI\r\n"), *c.log("LOG-HAI-B\n", "log2"), tra=(200, c.tot()[1] + "HAI", "stop"))
    c.goi(0, "", *c.log("LOG-BA\n"), tra=c.tot())
    mot, _, hai, ba = (x["messages"] for _, x in c.may.nhan)
    c.chot(hai[:2] == mot and ba[:4] == hai and "LOG-BI-TU-CHOI" not in json.dumps(ba), "kể lại đúng từng lượt đã tính, không kể lượt bị từ chối")
    c.chot("# TỆP b.txt" in ba[1]["content"] and "dòng 2 tới 3" in ba[1]["content"] and "d9" in ba[3]["content"], "--tep, --doan của lượt cũ")
    c.chot([x["tep"] for x in c.bn(3)["nguon"]] == ["to.txt"], "nguồn của lượt sửa")
    c.chot([t["content"] for t in ba if t["role"] == "assistant"] == [c.tot()[1], c.tot()[1] + "HAI"], "câu trả lời cũ")
    c.chot("LOG-HAI\n\n\nLOG-HAI-B\n" in ba[3]["content"] and "LOG-BA" in ba[5]["content"], "log từng lượt")
    c.day()
    c.goi(9, "3/3", *c.log())
    c.chot(len(c.may.nhan) == 4, "lượt bốn không được chạm API")

def ca_log_luot_dau(c):
    c.goi(2, "lượt soạn đầu không nhận --log", *c.log())

def ca_tinh_luot(c):
    thay = []
    c.may.khi_nhan = lambda: thay.append([p.read_text(encoding="utf-8").count("dang_goi") for p in sorted((c.hs / SO).glob("goi-*/bien_nhan.json"))])
    for tra in ((402, "SECRET-THAN-LOI", None), (429, "", None)):
        c.gui(10, f"HTTP {tra[0]}", tra=tra)
    c.chot("SECRET-THAN-LOI" not in json.dumps(c.bn(1)), "ghi thân lỗi của API vào biên nhận")
    c.goi(11, "length", tra=(200, "cut", "length"))
    c.chot(thay == [[1], [0, 1], [0, 0, 1]], f"phải giữ lượt trước khi chạm mạng: {thay}")
    c.day()
    c.chay(11, "bi_cat", "ap", "--cay", str(c.cay))
    c.gui(11, "HTTP 408", *c.log(), tra=(408, "", None))
    with mock.patch.object(c.m, "URL", "http://127.0.0.1:1/"):
        c.gui(10, "không gửi được", *c.log())
    c.gui(12, "ngoài write set", *c.log(), tra=c.tot(("c.txt", "ngoai\n", "x\n")))
    c.goi(9, "3/3", *c.log())
    c.chot([c.bn(n)["trang_thai"] for n in range(1, 7)] == ["api_tu_choi"] * 2 + ["bi_cat", "dut", "api_tu_choi", "xong"], "trạng thái các lượt")

def ca_loi_may_chu(c):  # yêu cầu có thể đã tới API: 499, 504, 3xx, đứt lúc gửi thân
    may2 = http.server.HTTPServer(("127.0.0.1", 0), May)
    may2.nhan, may2.hang, may2.khi_nhan = [], [(200, "x", "stop")], None
    threading.Thread(target=may2.serve_forever, args=(0.01,), daemon=True).start()
    c.may.dich = f"http://127.0.0.1:{may2.server_port}/"
    for i, ma in enumerate((302, 499, 504)):
        c.gui(11, f"HTTP {ma}", *(c.log() if i else ()), tra=(ma, "", None))
    may2.shutdown()
    c.chot(not may2.nhan, "đi theo chuyển hướng")
    for ly_do, tt in ((ConnectionResetError(), "dut"), (TimeoutError(), "dut"), (ssl.SSLError(), "dut"), (ConnectionRefusedError(), "api_tu_choi"),
                      (socket.gaierror(), "api_tu_choi"), (ssl.SSLCertVerificationError("x"), "api_tu_choi"),
                      (OSError("Tunnel connection failed: 403 Forbidden"), "api_tu_choi")):
        with mock.patch.object(c.m.urllib.request.OpenerDirector, "open", side_effect=urllib.error.URLError(ly_do)):
            bn, _ = c.m.goi_api("m", [])
        c.chot(bn["trang_thai"] == tt, f"{ly_do!r}: {bn}")
    for tra, mong in (("a\ud83d\ude00", ("xong", "a\U0001f600")), ("a\ud800", ("dut", "a?"))):  # mỗi ký tự là một mẩu riêng
        c.may.hang.append((200, tra, "stop"))
        bn, chu = c.m.goi_api("m", [])
        c.chot((bn["trang_thai"], chu) == mong, f"surrogate: {bn} {chu!a}")

def ca_dut_sau_khi_gui(c):
    """API đã nhận trọn yêu cầu rồi mới đứt, hoặc ngừng vì lý do lạ: vẫn mất lượt."""
    c.gui(11, "RemoteDisconnected", tra=(0, "", None))
    c.gui(11, "content_filter", *c.log(), tra=(200, "x", "content_filter"))
    c.goi(11, "không trọn", *c.log(), tra=(200, "x", None))
    c.chot([c.bn(n)["trang_thai"] for n in (1, 2, 3)] == ["dut"] * 3 and c.bn(3)["luot"] == 3, "trạng thái")

def ca_ho_so(c):
    """Hồ sơ là hợp của mọi nhánh origin; sửa tay tệp nào cũng lộ."""
    c.gui(tra=c.tot())
    khong, mot = g(c.hs, "rev-parse", "HEAD~1"), g(c.hs, "rev-parse", "HEAD")
    for ten in ("goi-1/tra_loi.txt", "goi-1/bien_nhan.json", "goi-1/la.txt", "goi-1/sau/la.txt", ".la/x", "la.txt"):
        gg(c.hs, "clean -qfd", "checkout -q -- .")
        ghi(c.hs, **{f"{SO}/{ten}": "SUA\n"})
        c.chay(4, "chưa ở trên origin", "ap", "--cay", str(c.cay))
    c.goi(4, "la.txt chưa ở trên origin", *c.log())
    c.chay(4, "la.txt chưa ở trên origin", "kiem", "--commit", c.nen)
    (c.hs / SO).rename(c.tm / "cat")
    ghi(c.hs, **{SO: "tep\n"})
    c.chay(4, "không phải thư mục", "ap", "--cay", str(c.cay))
    (c.hs / SO).unlink()
    g(c.hs, "checkout", "-q", "--", ".")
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
    ghi(c.hs, **{f"{SO}/goi-1/bien_nhan.json": dong(nguyen | {"trang_thai": "la"})})
    c.day()
    c.chay(11, "hong", "ap", "--cay", str(c.cay))
    c.goi(0, "lượt 2/3", *c.log(), tra=c.tot())
    tin = c.may.nhan[1][1]["messages"]
    c.chot([t["role"] for t in tin] == ["system", "user"] and "ĐẶC TẢ" in tin[1]["content"], "lượt hỏng vẫn tính, không kể lại; đặc tả vẫn phải gửi")
    c.day()
    ghi(c.hs, **{f"{SO}/goi-2/log-1.txt": "SUA\n"})
    c.day()
    c.goi(11, "length", *c.log("LOG-BA\n"), tra=(200, "x", "length"))
    tin = c.may.nhan[2][1]["messages"]
    c.chot(len(tin) == 2 and "LOG-BA" in tin[1]["content"] and "SUA" not in tin[1]["content"], "log bị sửa thì cả lượt hỏng")
    c.day()
    sau = g(c.hs, "rev-parse", "HEAD")
    c.m._git(c.hs, "-c", "core.protectNTFS=false", "update-index", "--index-info",
             vao=f"100644 {g(c.hs, 'rev-parse', f'HEAD:{LEASE}')}\t{SO}/goi-1/co\ttab\n".encode())
    gg(c.hs, "commit -qm tab", "push -q origin HEAD:refs/tags/luu-tru/ops/hs", f"reset -q --hard {khong}", "push -qf origin HEAD:refs/heads/ops/hs")
    c.goi(9, "3/3", *c.log())  # hồ sơ chỉ còn ở tag lưu trữ vẫn được đếm
    gg(c.hs, "push -q origin :refs/tags/luu-tru/ops/hs")
    c.goi(2, "lượt soạn đầu", *c.log())  # tag đã xoá trên origin thì bản cục bộ không còn được tin
    gg(c.hs, f"push -qf origin {mot}:refs/heads/ops/hs", f"push -q origin {sau}:refs/heads/ops/khac", f"checkout -q --detach {khong}",
       f"branch -f ops/hs {mot}")
    c.goi(4, "lệch nhau giữa các nhánh", *c.log())
    gg(c.hs, "push -q origin :refs/heads/ops/khac")
    c.goi(2, "lượt sửa cần --log")  # cây cục bộ chưa có lượt nào: origin vẫn là sổ
    gg(c.hs, "checkout -q ops/hs")
    ghi(c.hs, **{f"{SO}/goi-3/bien_nhan.json": "{}"})
    c.day()
    c.chay(4, "thiếu một lượt", "ap", "--cay", str(c.cay))
    gg(c.hs, f"rm -rq {SO}")
    ghi(c.hs, **{SO: "tep\n"})
    c.day()
    gg(c.hs, f"checkout -q --detach {khong}")
    c.goi(4, "không phải thư mục", *c.log())

def ca_log_bi_mat(c):
    c.gui(tra=c.tot())
    for noi, chu in (("pkg_secret_scan rc=1", "x GOCSPX-" + "a" * 24), ("GIT_THU_PAT", "in ra bimat-19\n"), ("UTF-8", b"loi \xff\n"), ("NUL", "loi \0\n")):
        c.goi(7, noi, *c.log(chu))
    c.goi(7, "trần", *c.log("x" * 200_000), *c.log("x" * 200_001, "log2"))
    c.chot(len(c.may.nhan) == 1, "log bị chặn thì không gọi API")
    c.goi(0, "", *c.log("x" * 200_000), *c.log("x" * 200_000, "log2"), tra=c.tot())

def ca_nguon_cong_khai(c):
    c.lease(start_from_sha=None, base_sha=c.nen)
    ghi(c.goc, **{"a.txt": "BI-MAT-CUC-BO\n"})
    c.goi(tra=c.tot())
    c.chot("BI-MAT-CUC-BO" not in json.dumps(c.may.nhan[0][1]), "đọc từ cây làm việc thay vì commit")
    g(c.goc, "commit", "-qam", "cuc bo")
    kin = g(c.goc, "rev-parse", "HEAD")
    le = g(c.goc, "commit-tree", "HEAD^{tree}", "-m", "le")  # commit rời, bị replace che thành commit công khai
    g(c.goc, "replace", le, c.nen)
    for sha in (kin, le):
        c.lease(start_from_sha=sha)
        c.goi(7, "không nằm trên origin/master")

def ca_lease_sai(c):
    for noi, doi in (("chi_dinh_executor", {"chi_dinh_executor": None}), ("hết hạn", {"lease_expires_at_utc": "2026-01-01T00:00:00Z"}),
                     ("lease executor của deepseek", {"provider": "claude", "executor": "claude", "model_family": "claude", "execution_surface": "claude_code",
                                                      "transport": "machine/local"}),
                     ("lease executor của deepseek", {"role": "reviewer"}),
                     ("lệch spec_hash", {"spec_hash": "0" * 64}), ("sai dạng", {"write_set": ["../x"]}), ("sai dạng", {"start_from_sha": 10 ** 39}),
                     ("sai dạng", {"effective_write_set": ["a.txt"]}), ("sai dạng", {"packet_id": "../x"}), ("sai dạng", {"packet_id": 7}),
                     ("sai dạng", {"lease_id": "L.1"}), ("sai dạng", {"spec_path": "ops/./specs/P.md"}), ("người giữ duy nhất", {"da_bi_thay_the": "L2"}),
                     ("chưa đăng", {"dang": None}), ("chưa đăng", {"dang": "ai-do"})):
        c.dang.clear()
        c.lease(**doi)
        c.goi(4, noi)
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
    ghi(c.hs, **{LEASE: "a: [1\n"})
    c.day()
    c.goi(4, "Chan")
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
        c.goi(4, "bản khác của lease này", *c.log())
    c.ls = cu
    c.lease()
    g(c.goc, "push", "-q", "origin", ":refs/heads/ops/cu")
    ban = json.loads((c.hs / LEASE).read_text(encoding="utf-8"))
    rut = json.dumps(ban | {"status": "withdrawn"})  # bản rút chỉ còn ở tag lưu trữ
    for noi, tep in (("bản khác của lease này", {LEASE: rut, "ops/leases/a.txt": rut}), ("bản khác của lease này", {LEASE: rut.replace('"L1"', '"L\\u0031"')}),
                     ("YAML hỏng", {LEASE: "lease_id: L1\na: [1\n"})):
        c.tag(**tep)
        c.goi(4, noi, *c.log())
    c.tag(**{"ops/leases/cu.yaml": "a: [1\n"})
    c.goi(2, "lượt sửa cần --log")  # YAML hỏng của lease khác ở tag không chặn
    g(c.goc, "config", "--add", f"url.{(c.tm / 'xa.git').as_posix()}.insteadOf", "https://github.com/ke/gian")
    g(c.goc, "remote", "set-url", "origin", "https://github.com/ke/gian")
    c.goi(4, "origin không phải")
    g(c.goc, "remote", "set-url", "origin", URL)
    c.lease(tep="ops/leases/khac.yaml", lease_id="L2")
    c.goi(4, "người giữ duy nhất", *c.log())
    c.chot(len(c.may.nhan) == 1 and all(h == "github.com" and x.startswith("repos/ducthangho/tra-luat/issues/5/") for h, x in c.hoi_gh), "lease sai thì không gọi API; chỉ hỏi kho chuẩn")
    c.ls = "origin/ops/khong-co:" + LEASE
    c.goi(4, "không có nhánh")
    c.ls = g(c.hs, "rev-parse", "HEAD") + ":" + LEASE
    c.goi(2, "chỉ kiem nhận")

def ca_ho_canon(c):
    ghi(c.goc, **{".claude/dev/packet_loop.py": 'HO_CANON = {"claude": "claude"}  # "deepseek": x\n'})
    c.commit(c.goc, "master")
    c.goi(4, "điều h")

def ca_nguon_yeu_cau(c):
    for noi, *a in (("vượt cuối", "a.txt:1-5"), ("vượt cuối", "a.txt:1-5", "a.txt:2-3"), ("ngược", "a.txt:3-2"), ("phải là", "a.txt")):
        c.goi(2, noi, *(x for doan in a for x in ("--doan", doan)))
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

def ca_ap_kiem(c):
    c.lease(write_set=["a.txt", "planned:" + MOI, "chay.sh"])  # chay.sh không bị sửa: ap vẫn phải giữ quyền thực thi
    c.chay(4, "chưa có lời gọi nào", "ap", "--cay", str(c.cay))
    c.goi(tra=c.tot())
    c.chay(4, "chưa ở trên origin", "ap", "--cay", str(c.cay))
    c.day()
    g(c.goc, "config", "core.autocrlf", "true")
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
    c.chay(13, "ở: la", "kiem", "--commit", c.commit(c.cay, "agent/x", "--refresh"))

def ca_sau_land(c):
    """Lease đã hết hạn và đã bị sửa khi rút: ap từ chối; kiem vẫn đo được bằng đúng bản đã đăng."""
    c.goi(tra=c.tot())
    c.dang.clear()
    cu = c.lease(lease_expires_at_utc="2026-01-01T00:00:00Z")
    c.chay(4, "hết hạn", "ap", "--cay", str(c.cay))
    c.lease(dang=None, lease_expires_at_utc="2026-01-01T00:00:00Z", status="withdrawn")
    c.chay(4, "khác bản đã đăng", "kiem", "--commit", c.nen)
    c.ls = f"{cu}:{LEASE}"
    c.chay(13, "a.txt", "kiem", "--commit", c.nen)

CA = {k[3:]: v for k, v in list(globals().items()) if k.startswith("ca_")}
DB = (  # (tên, chuỗi cũ, chuỗi mới, ca đích)
    ("bo_adr", "        adr += khop\n", "", "goi_du"),
    ("khoa_that", '"Authorization": KHOA_GIA', '"Authorization": "Bearer " + os.environ.get("DEEPSEEK_API_KEY", "")', "goi_du"),
    ("tran_4", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 3,", "TRAN_LUOT, TRAN_BYTE, TRAN_LOG, MAX_TOKENS = 4,", "ba_luot"),
    ("bo_doi_log", "if bool(tinh) != bool(a.log):", "if a.log and not tinh:", "ba_luot"),
    ("nhan_log_luot_dau", "if bool(tinh) != bool(a.log):", "if tinh and not a.log:", "log_luot_dau"),
    ("bo_lich_su", "    for x in ke:\n", "    for x in ke[-1:]:\n", "ba_luot"),
    ("bo_log_cu", '"content": x["tin"]}', '"content": x["tin"].partition("# LOG")[0]}', "ba_luot"),
    ("dung_lai_tu_doi_so", '"content": x["tin"]}', '"content": _tin(goc, l, l["oid"], d := x["bn"]["co_dac_ta"], _chon(goc, l, a, d), [])[0]}', "ba_luot"),
    ("ke_ca_tu_choi", "    ke = [x for x in tinh if", "    ke = [x for x in so if", "ba_luot"),
    ("im_lang_bo_log", "    for x in (x for x in so[", "    for x in (x for x in so[99:][", "ba_luot", "noi"),
    ("hong_mat_dac_ta", 'co_dac_ta = not any(x["bn"]["co_dac_ta"] for x in ke)', "co_dac_ta = not tinh", "ho_so"),
    ("bo_tra_loi_cu", '        if x["bn"]["trang_thai"] == "xong":\n            tin', "        if False:\n            tin", "ba_luot"),
    ("log_giu_cr", '_van(b.replace(b"\\r\\n", b"\\n").replace(b"\\r", b"\\n"),', "_van(b,", "ba_luot"),
    ("ho_so_tuong_doi", "a.ho_so, a.env = os.path.abspath(a.ho_so),", "a.env =", "ba_luot"),
    ("giu_bien_git", 'if not k.upper().startswith("GIT_") or GIT_DUOC.match(k)}', "}", "ba_luot"),
    ("khong_tra_moi_truong", "        os.environ.update(a.env)\n", "", "ba_luot"),
    ("tinh_ca_tu_choi", 'if x["bn"].get("trang_thai") != "api_tu_choi"]', "]", "tinh_luot"),
    ("chi_tinh_luot_xong", 'if x["bn"].get("trang_thai") != "api_tu_choi"]', 'if x["bn"].get("trang_thai") == "xong"]', "tinh_luot"),
    ("ghi_sau_mang", "        moi.rename(d)  #", "        d.mkdir()  #", "tinh_luot"),
    ("cut_thanh_xong", '{"stop": "xong", "length": "bi_cat"}', '{"stop": "xong", "length": "xong"}', "tinh_luot"),
    ("la_thanh_xong", '.get(bn.get("finish_reason"), "dut")', '.get(bn.get("finish_reason"), "xong")', "dut_sau_khi_gui"),
    ("mien_5xx", "if 400 <= e.code < 500 and", "if 400 <= e.code and", "loi_may_chu"),
    ("mien_3xx", "if 400 <= e.code < 500 and", "if e.code < 500 and", "loi_may_chu"),
    ("mien_408", "not in (408, 499):", "!= 499:", "tinh_luot"),
    ("mien_499", "not in (408, 499):", "!= 408:", "loi_may_chu"),
    ("theo_chuyen_huong", "build_opener(_KhongChuyenHuong)", "build_opener()", "loi_may_chu"),
    ("mien_moi_urlerror", "if isinstance(e.reason, CHUA_NOI) or", "if True or", "loi_may_chu"),
    ("tunnel_tinh_luot", ' or str(e.reason).startswith("Tunnel connection failed"):', ":", "loi_may_chu"),
    *((f"mien_{k}", "(socket.gaierror, ConnectionRefusedError, ssl.SSLCertVerificationError)", f"({v})", "loi_may_chu") for k, v in {
        "thieu_dns": "ConnectionRefusedError, ssl.SSLCertVerificationError", "thieu_chung_chi": "socket.gaierror, ConnectionRefusedError",
        "moi_loi_tls": "socket.gaierror, ConnectionRefusedError, ssl.SSLError"}.items()),
    ("surrogate_le_thanh_xong", '.decode("utf-16-le")]', '.decode("utf-16-le", "replace")]', "loi_may_chu"),
    ("khong_ghep_surrogate", '.encode("utf-16-le", "surrogatepass").decode("utf-16-le")]', "]", "loi_may_chu"),
    ("surrogate_sap", '.encode("utf-8", "replace").decode()', "", "loi_may_chu"),
    ("ghi_than_loi", 'loi=f"HTTP {e.code}")', 'loi=f"HTTP {e.code} {e.read(99)}")', "tinh_luot"),
    ("loi_noi_tinh_luot", "if isinstance(e.reason, CHUA_NOI) or", "if", "tinh_luot"),
    ("dut_khong_tinh", '        bn["loi"] = type(e).__name__\n', '        bn.update(loi=type(e).__name__, trang_thai="api_tu_choi")\n', "dut_sau_khi_gui"),
    ("bo_so_cuc_bo", '        if f.is_symlink() or loai != ("tree" if f.is_dir() else "blob") or', "        if False and", "ho_so"),
    ("chi_xem_goi", 'tm.rglob("*")', 'tm.glob("goi-*/*")', "ho_so"),
    ("cuc_bo_la_tep", "    if os.path.lexists(tm) and", "    if False and", "ho_so"),
    ("cat_moi_tab", 'x.split("\\t", 1)', 'x.split("\\t")', "ho_so", "ValueError"),
    ("bo_bam_ho_so", '"tra_loi_sha256": _bam(tep["tra_loi.txt"])}', "}", "ho_so"),
    ("bo_bam_log", ' "log_sha256": [_bam(x.encode()) for x in log], "tra', ' "tra', "ho_so"),
    ("bo_nguon", '{"nguon": nguon, "log', '{"log', "ho_so"),
    ("bo_lech_nhanh", " or any(len(x) != 1 for x in muc.values()):", ":", "ho_so"),
    ("bo_kieu", " and all(type(v) is (KHOA | KHOA_API).get(k) for k, v in bn.items())", "", "ho_so"),
    ("bo_du_khoa", " and bn.keys() >= KHOA.keys()", "", "ho_so"),
    ("bo_dang_chuan", '_dong(bn) == tep["bien_nhan.json"] and', "", "ho_so"),
    ("bo_dem_tep", " and len(tep) == len(log) + 2:", ":", "ho_so"),
    ("bo_trang_thai", ' and bn["trang_thai"] in TRANG_THAI', "", "ho_so"),
    ("bo_khoa_schema", "        mong = _co_dinh(l, n) |", '        mong = _co_dinh(l, n) | {"schema": bn["schema"]} |', "ho_so"),
    ("bo_khoa_goi", "        mong = _co_dinh(l, n) |", '        mong = _co_dinh(l, n) | {"goi": bn["goi"]} |', "ho_so"),
    ("bo_tag_luu_tru", '"refs/remotes/origin", "refs/tags/luu-tru")', '"refs/remotes/origin")', "ho_so"),
    ("bo_prune", '"-q", "--prune", "origin"', '"-q", "origin"', "ho_so"),
    ("bo_loai_cay", '    if any(loai != "tree" for loai, _ in co):', '    if (co := {x for x in co if x[0] == "tree"}) is None:', "ho_so"),
    ("bo_lien_tuc", 'if goi != {f"goi-{n}" for n in range(1, len(goi) + 1)} or', "if", "ho_so"),
    ("bo_quet_bi_mat", "    if p.returncode:\n        raise Dung(RC_GUI, f\"pkg", "    if False:\n        raise Dung(RC_GUI, f\"pkg", "log_bi_mat"),
    ("log_thay_ky_tu", "_van(b.replace(", '_van(b.decode("utf-8", "replace").encode().replace(', "log_bi_mat"),
    ("bo_quet_env", "    if lo:\n", "    if False:\n", "log_bi_mat"),
    ("quet_env_da_loc", "for k, v in env.items()", "for k, v in os.environ.items()", "log_bi_mat"),
    ("env_12", "len(v) >= 8 and", "len(v) >= 12 and", "log_bi_mat"),
    ("bo_tran_log", "for v in ra)) > TRAN_LOG:", "for v in ra[:1])) > TRAN_LOG:", "log_bi_mat"),
    ("tran_log_lech_mot", "for v in ra)) > TRAN_LOG:", "for v in ra)) >= TRAN_LOG:", "log_bi_mat"),
    ("bo_to_tien", '    if _git(goc, "rev-list",', '    if False and _git(goc, "rev-list",', "nguon_cong_khai"),
    ("bo_base_sha", ' or lease.get("base_sha")', "", "nguon_cong_khai"),
    ("doc_cay_lam_viec", 'return mode, _git(goc, "cat-file", "blob", oid) if', 't = Path(goc) / duong\n    return mode, t.read_bytes() if t.is_file() else _git(goc, "cat-file", "blob", oid) if', "nguon_cong_khai"),
    ("bo_han", '<= datetime.now(timezone.utc):', "is None:", "lease_sai", "noi"),
    ("bo_nguoi_giu", "if k.returncode != lp.RC_DANG_GIU or", "if False and", "lease_sai"),
    ("bo_cong_lease", "            lp.kiem(lease, cay / m[3], cay, bo_qua_han=True)\n", "", "lease_sai"),
    ("bo_ban_chieu", "    if not any(x.replace(", "    if False and not any(x.replace(", "lease_sai"),
    ("ai_dang_cung_duoc", ' and c["user"].get("login") == BOT]', "]", "lease_sai"),
    ("trang_lech_sap", 'if type(c) is dict]', "]", "lease_sai", "AttributeError"),
    ("than_la_sap", 'if type(c.get("body")) is str and', "if", "lease_sai", "AttributeError"),
    ("bo_ban_khac", "    if any(x != lease for x in", "    if False and any(x != lease for x in", "lease_sai"),
    ("bo_ban_o_tag", '"refs/heads", "refs/remotes", "refs/tags/luu-tru")', '"refs/heads", "refs/remotes")', "lease_sai"),
    ("yaml_hong_khac_chan", "            if lease_id.encode() in than:\n                raise", "            if True:\n                raise", "lease_sai"),
    ("yaml_hong_bo_qua", "            if lease_id.encode() in than:\n                raise", "            if False:\n                raise", "lease_sai"),
    ("loc_id_bang_byte", "        try:\n            x = lp._yaml", "        if lease_id.encode() not in than:\n            continue\n        try:\n            x = lp._yaml", "lease_sai"),
    ("khu_trung_truoc_duoi", 're.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than)}', '{x[2]: x for x in sorted(re.findall(rb"(\\d+) ([^\\0]+)\\0([\\s\\S]{20})", than), reverse=True)}.values()}', "lease_sai"),
    ("tin_replace", ', GIT_NO_REPLACE_OBJECTS="1")', ")", "lease_sai"),
    ("nhan_symlink", "if mode in THUONG else None", 'if mode != "040000" else None', "lease_sai"),
    ("nen_so_nguyen", 'nen if type(nen) is str else ""', "str(nen)", "lease_sai", "TypeError"),
    ("gh_host_la", 'GH_HOST="github.com", ', "", "lease_sai"),
    ("moi_provider", 'or lease.get("provider") != "deepseek":', "or False:", "lease_sai"),
    ("moi_vai", 'if lease.get("role") != "executor" or', "if", "lease_sai", "noi"),
    ("bo_spec_hash", 'or _bam(dac_ta[1] or b"") != lease.get("spec_hash"):', "or False:", "lease_sai"),
    ("bo_duong_ws", "for x in [*ws, spec]) \\\n", "for x in [spec]) \\\n", "lease_sai"),
    ("bo_duong_spec", "for x in [*ws, spec]) \\\n", "for x in ws) \\\n", "lease_sai"),
    ("ws_chuoi", "if type(ws) is not list or not ws", "if not ws", "lease_sai"),
    ("bo_effective", 'or lease.get("effective_write_set", ws) != ws \\\n', "\\\n", "lease_sai"),
    ("bo_dang_ten", 'for k in ("packet_id", "lease_id")):', 'for k in ("lease_id",)):', "lease_sai"),
    ("bo_dang_lease_id", 'for k in ("packet_id", "lease_id")):', 'for k in ("packet_id",)):', "lease_sai"),
    ("goi_nhan_oid", "or hieu_luc and not m[1]:", "or False:", "lease_sai"),
    ("bo_chot_origin", "    if not MAU_ORIGIN.fullmatch(", "    if False and not MAU_ORIGIN.fullmatch(", "lease_sai"),
    ("lease_hong_sap", "except (lp.Chan, OSError) as e:", "except OSError as e:", "lease_sai", "Chan"),
    ("bo_ho_canon", "if not may or not re.search(", "if False and not re.search(", "ho_canon"),
    ("ho_canon_ca_chu_thich", '\\{[^\\n}]*"deepseek"', '.*"deepseek"', "ho_canon"),
    ("adr_thieu_duoc_qua", "if len(khop) != 1:", "if len(khop) > 1:", "nguon_yeu_cau"),
    ("adr_trung_duoc_qua", "if len(khop) != 1:", "if len(khop) < 1:", "nguon_yeu_cau"),
    ("bo_vuot_cuoi", "<= cuoi <= len(dong) for", "<= cuoi for", "nguon_yeu_cau"),
    ("vuot_cuoi_doan_dau", "for dau, cuoi in doan):\n", "for dau, cuoi in doan[-1:]):\n", "nguon_yeu_cau"),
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
    ("nhan_cum_cut", "    if o or trong or not ra:", "    if trong or not ra:", "ban_va_sai"),
    ("nhan_tep_treo_cuoi", "    if o or trong or not ra:", "    if o or not ra:", "ban_va_sai"),
    ("nhan_tep_treo_giua", 'lenh.startswith(" TEP ") and not trong:', 'lenh.startswith(" TEP "):', "ban_va_sai"),
    ("noi_dong_dau", "lenh = dong[len(dau):]", 'lenh = " " + dong[len(dau):].strip()', "ban_va_sai"),
    ("bo_chot_sach", 'if _git(cay, "status", "--porcelain", "--untracked-files=all"):', "if False:", "ap_kiem"),
    ("de_lai_tep_luot_truoc", '            _git(cay, "rm", "-q", "--ignore-unmatch", "--", f":(literal){p}")\n', "", "ap_kiem"),
    ("ap_bang_checkout", '{x[0]},{oid},{p}")\n', '{x[0]},{oid},{p}")\n        _git(cay, "checkout-index", "-q", "-f", "--", p)\n', "ap_kiem"),
    *([("bo_quyen", "        f.chmod(int(x[0][3:], 8))\n", "", "ap_kiem")] if os.name == "posix" else []),  # Windows không có quyền thực thi
    ("kiem_bo_noi_dung", "if _blob(goc, a.commit, p) != x]", "if False]", "ap_kiem"),
    ("kiem_bo_mode", "if _blob(goc, a.commit, p) != x]", "if (_blob(goc, a.commit, p) or (0, 0))[1] != (x or (0, 0))[1]]", "ap_kiem"),
    ("kiem_bo_ngoai_ws", 'if p and p not in l["ws"]]', "if False]", "ap_kiem"),
    ("kiem_dem_theo_thuoc_tinh", '"-p", "--text", ', '"-p", ', "ap_kiem"),
    ("kiem_dem_ca_ngu_canh", 'rb"(?m)^!"', 'rb"(?m)^[! ]"', "ap_kiem"),
    ("kiem_ten_la_sap", 'a.commit).decode("utf-8", "surrogateescape")', "a.commit).decode()", "ap_kiem", "UnicodeDecodeError"),
    ("kiem_moi_chu", 'if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or', "if", "ap_kiem"),
    ("kiem_nhan_tree", ' or _git(goc, "cat-file", "-t", a.commit) != b"commit\\n":', ":", "ap_kiem"),
    ("kiem_doi_han", "doc_lease(goc, a.lease, hieu_luc=False)", "doc_lease(goc, a.lease)", "sau_land"),
    ("ap_bo_han", "    l = doc_lease(goc, a.lease)\n    n, _, chu", "    l = doc_lease(goc, a.lease, hieu_luc=False)\n    n, _, chu", "sau_land"),
)

def chay_ca(ten, nguon=NGUON):
    with tempfile.TemporaryDirectory(prefix="dsbv_", ignore_cleanup_errors=True) as tm:
        try:
            with contextlib.closing(Ca(ten, nguon, tm)) as c:
                CA[ten](c)
        except Exception as e:  # noqa: BLE001 — trả nguyên ngoại lệ, không đổi kiểu
            return e

def dot_bien(muc):
    ten, cu, moi, dich, *khai = muc
    e = chay_ca(dich, NGUON.replace(cu, moi)) if NGUON.count(cu) == 1 and dich in CA else f"mốc khớp {NGUON.count(cu)} lần"
    loai = e.loai if isinstance(e, TinHieuChotCa) and e.ca == dich else type(e).__name__
    return None if loai in (khai or ("rc", "chot")) else f"{ten}: {loai} {e}"

TU_KIEM = (("vo_can", "def lenh_goi(a, goc):\n", "def lenh_goi(a, goc):\n    raise AttributeError\n", "ba_luot"),  # hai đột biến KHÔNG được tính là giết
           ("chi_doi_chu", '"lượt sửa cần --log;', '"thiếu --log;', "ba_luot"))

def ca_nen(ten):
    e = chay_ca(ten)
    return e and f"{ten}: {type(e).__name__} {e}"

def main():
    with ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as nhom:
        hong, song, tk = ([x for x in nhom.map(f, ds) if x] for f, ds in ((ca_nen, CA), (dot_bien, DB), (dot_bien, TU_KIEM)))
    if [x.split()[:2] for x in tk] != [["vo_can:", "AttributeError"], ["chi_doi_chu:", "noi"]]:
        hong.append(f"tự kiểm bộ chấm: {tk}")
    for x in [*hong, *song]:
        print("HONG", x[:700])
    print(f"deepseek_ban_va tests: {len(CA) - len(hong)}/{len(CA)} ca QUA · {len(DB) - len(song)}/{len(DB)} dot bien GIET")
    return 1 if hong or song else 0

if __name__ == "__main__":
    sys.exit(main())

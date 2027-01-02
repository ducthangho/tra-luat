#!/usr/bin/env python3
"""Bộ test của `ops/don_rac.py` và cổng D5 của `kiem-dong-wp` (DON-RAC-B, `ops/specs/wp1509-r2.md`).

Kho git thật (bare làm máy chủ) + `gh` giả GIỮ TRẠNG THÁI (tệp JSON: PR, Issue, comment, nhật ký lời gọi) + `git`
bọc để tiêm lỗi (lệch `ls-remote`, CAS, lỗi quyền). Đột biến chạy trên BẢN SAO TẠM của mã đích, mỗi đột biến chạy
đúng một ca đích trong tiến trình con; chỉ `TinHieuChotCa` của đúng ca ấy mới tính là GIẾT.

In đúng bốn dòng tổng: `CA: N/N dat` · `DOT BIEN: M/M bi giet dung ly do` · `TU KIEM PHAN HANG: DAT (K dot bien)` ·
`TONG: DAT`.

Windows (wp2187): chạy từng ca bằng `--mot-ca`; đột biến đo trên Linux. Ca cần năng lực mà máy không có thì in
`KHONG DO DUOC` kèm lý do, mã thoát 5; lượt đầy đủ tính ca ấy là không đạt.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# Shell gọi bộ kiểm (git hook, phiên còn sót biến) không được lái git thật ra kho ngoài hay đổi mã đang kiểm (wp2187): bỏ biến `GIT_*`,
# nút mô phỏng `DON_RAC_TEST_*`, và ở lượt không phải `--mot-ca` thì cả biến trỏ mã đột biến (chỉ `chay_con` đặt chúng).
for _b in [x for x in os.environ if x.upper().startswith(("GIT_", "DON_RAC_TEST_")) or "--mot-ca" not in sys.argv
           and x.upper() in ("DON_RAC_MA", "PACKET_LOOP_MA", "CI_DANG_KY_MA", "DON_RAC_WF", "DON_RAC_PS1", "DON_RAC_BOC")]:
    del os.environ[_b]
GIT_THAT = shutil.which("git") and os.path.abspath(shutil.which("git"))     # ca không cần git vẫn chạy được khi máy không có git
MA = {"don_rac": Path(os.environ.get("DON_RAC_MA") or HERE / "don_rac.py"),
      "packet_loop": Path(os.environ.get("PACKET_LOOP_MA") or ROOT / ".claude/dev/packet_loop.py"),
      "ci": Path(os.environ.get("CI_DANG_KY_MA") or ROOT / ".claude/dev/ci_dang_ky_test.py"),
      "wf": Path(os.environ.get("DON_RAC_WF") or ROOT / ".github/workflows/ops-don-rac-lich.yml"),
      "ps1": Path(os.environ.get("DON_RAC_PS1") or HERE / "don_rac_lich_windows.ps1"),
      "boc": Path(os.environ.get("DON_RAC_BOC") or HERE / "don_rac_may_boc.py")}
GOC_MA = {"don_rac": HERE / "don_rac.py", "packet_loop": ROOT / ".claude/dev/packet_loop.py",
          "ci": ROOT / ".claude/dev/ci_dang_ky_test.py", "wf": ROOT / ".github/workflows/ops-don-rac-lich.yml",
          "ps1": HERE / "don_rac_lich_windows.ps1", "boc": HERE / "don_rac_may_boc.py"}
REPO = "o/r"
SHA0 = "0" * 40


class TinHieuChotCa(AssertionError):
    """Chỉ `bang()` ném lớp này ⇒ phân biệt giết thật (chốt) với chết vì lỗi vô can."""


class KhongDoDuoc(Exception):
    """Máy Windows thiếu một năng lực mà ca cần (wp2187): ca không tính là đạt."""


CA = {}


def bang(dieu_kien, thong_diep):
    if not dieu_kien:
        raise TinHieuChotCa(thong_diep)


def ca(f):
    CA[f.__name__] = f
    return f


# ------------------------------------------------------------------ đồ giả

GH_GIA = r'''#!/usr/bin/env python3
import json, os, sys, urllib.parse
st_p = os.environ["GH_STATE"]
st = json.load(open(st_p, encoding="utf-8"))
a = sys.argv[1:]
assert a[0] == "api"
i, m, f = 1, "GET", {}
while i < len(a):
    if a[i] == "-X": m = a[i + 1]; i += 2
    elif a[i] == "-f": k, v = a[i + 1].split("=", 1); f[k] = v; i += 2
    else: p = a[i]; i += 1
st["log"].append(m + " " + p)
def luu(): json.dump(st, open(st_p, "w", encoding="utf-8"), ensure_ascii=False)
for s in st.get("loi", []):
    if s in m + " " + p:
        luu(); print("HTTP 500 (gia)", file=sys.stderr); sys.exit(1)
duong, _, q = p.partition("?")
qs = urllib.parse.parse_qs(q)
trang = int(qs.get("page", ["1"])[0])
R = "repos/" + st["repo"]
def ra(x): luu(); print(json.dumps(x)); sys.exit(0)
pulls, issues = st["pulls"], st["issues"]
if duong == R and m == "GET": ra({"default_branch": st["default_branch"]})
if duong == R + "/issues" and m == "GET":   # H9: thân mọi Issue/PR (state=all)
    ra([{"number": int(n), "body": it.get("body", "")} for n, it in issues.items()] if trang == 1 else [])
if duong == R + "/issues/comments" and m == "GET":   # H9: mọi issue comment của kho
    ra([c for it in issues.values() for c in it["comments"]] if trang == 1 else [])
if duong == R + "/pulls/comments" and m == "GET":   # H9: mọi review comment của kho
    ra(st.get("review_comments", []) if trang == 1 else [])
if duong == R + "/pulls" and m == "GET":
    if st.get("pulls_hong"): ra({"message": "khong phai danh sach"})
    ra([x for x in pulls.values() if x["state"] == "open"] if trang == 1 else [])
if duong.startswith(R + "/pulls/"):
    n = duong.rsplit("/", 1)[1]
    if m == "PATCH": pulls[n]["state"] = f["state"]
    if [m, n] == st.get("doi_pr", [])[:2]:          # tác nhân khác đẩy commit, đóng hay mở lại PR đúng lúc ấy
        if st["doi_pr"][2] == "sha": pulls[n]["head"]["sha"] = "0" * 40
        else: pulls[n]["state"] = st["doi_pr"][2]
    ra(pulls[n])
if duong.startswith(R + "/issues/") and duong.endswith("/comments"):
    n = duong.split("/")[-2]
    it = issues.setdefault(n, {"state": "open", "body": "", "comments": []})
    if m == "POST":
        it["comments"].append({"body": f["body"]}); ra({"id": 1})
    ra(it["comments"] if trang == 1 else [])
if duong.startswith(R + "/issues/"):
    ra({"state": issues[duong.rsplit("/", 1)[1]]["state"]})
if duong == "search/issues":
    qq = qs["q"][0]
    tu = qq.split('"')[1]
    la_pr = "is:pull-request" in qq
    kq = [{"number": int(n), "body": it.get("body", "")} for n, it in issues.items()
          if (n in pulls) == la_pr and (tu in it.get("body", "") or any(tu in c["body"] for c in it["comments"]))]
    ra({"items": kq})
luu(); print("khong ho tro " + m + " " + p, file=sys.stderr); sys.exit(1)
'''

GIT_GIA = r'''#!/usr/bin/env python3
import os, subprocess, sys
THAT = os.environ["DON_RAC_GIT_THAT"]
a = sys.argv[1:]
if "ls-remote" in a and "--heads" in a and os.environ.get("DON_RAC_TEST_LS_THEM"):
    r = subprocess.run([THAT, *a], capture_output=True)
    sys.stdout.buffer.write(r.stdout + os.environ["DON_RAC_TEST_LS_THEM"].replace("|", "\t").encode() + b"\n")
    sys.exit(r.returncode)
if "ls-remote" in a and "--heads" in a and os.environ.get("DON_RAC_TEST_LS_DOI"):
    r = subprocess.run([THAT, *a], capture_output=True)
    dong = r.stdout.decode().splitlines()
    dong[0] = "1" * 40 + "\t" + dong[0].split("\t", 1)[1]
    sys.stdout.write("\n".join(dong) + "\n")
    sys.exit(r.returncode)
if "push" in a and any(x.startswith(":refs/heads/") for x in a):
    if os.environ.get("DON_RAC_TEST_PUSH_LOI"):
        print("remote: Permission denied (gia)", file=sys.stderr); sys.exit(1)
    cas = os.environ.get("DON_RAC_TEST_CAS")
    if cas:
        nhanh, cay = cas.split("|", 1)
        subprocess.run([THAT, "-C", cay, "commit", "-q", "--allow-empty", "-m", "dua"], check=True)
        subprocess.run([THAT, "-C", cay, "push", "-q", "origin", "HEAD:refs/heads/" + nhanh], check=True)
if os.name == "nt":     # `execv` trên Windows trả quyền cho tiến trình cha trước khi git xong
    sys.exit(subprocess.run([THAT, *a]).returncode)
os.execv(THAT, [THAT, *a])
'''

# Chạy don_rac.py sau khi đổi `gh`, `git` trần trong chính tiến trình ấy thành bản giả theo đường dẫn tuyệt đối (wp2187): Windows không
# chạy tệp không đuôi theo shebang, và không nền nào được rơi sang lệnh thật trong PATH. Thiếu bản giả thì thoát ngay với mã riêng.
MA_THIEU_GIA = 97
CHAY_MA = f"""import importlib.util as u, os, runpy, subprocess, sys
BIN, MA, CHEN = sys.argv[1:4]
class Popen(subprocess.Popen):
    def __init__(self, args, *a, **k):
        if isinstance(args, (list, tuple)) and args and args[0] in ("gh", "git"):
            args = [sys.executable, "-B", os.path.join(BIN, args[0]), *args[1:]]
            if not os.path.isfile(args[2]):
                os.write(2, b"thieu lenh gia " + os.path.basename(args[2]).encode())
                os._exit({MA_THIEU_GIA})
        super().__init__(args, *a, **k)
subprocess.Popen = Popen
sys.path[0] = os.path.dirname(MA)
sys.argv[:4] = [MA]
if not CHEN:
    runpy.run_path(MA, run_name="__main__")
s = u.spec_from_file_location("don_rac_ma", MA)
m = u.module_from_spec(s)
s.loader.exec_module(m)
exec(CHEN)
raise SystemExit(m.main(sys.argv[1:]))
"""


NGAY_CU = "2001-01-01T00:00:00Z"   # wp1948: ngày committer mặc định của `Kho.nhanh`, đủ cũ để D6.tuoi không giữ


def g(cay, *a, nhap=None, luc=None):
    """`luc`: ngày committer tường minh, thắng biến thừa kế từ môi trường; ngày author luôn là NGAY_CU (wp1948)."""
    r = subprocess.run([GIT_THAT, "-C", str(cay), *map(str, a)], capture_output=True, input=nhap,
                       env=dict(os.environ, **ENV_GIT, **({"GIT_COMMITTER_DATE": luc, "GIT_AUTHOR_DATE": NGAY_CU} if luc else {})))   # runner CI không có danh tính git (CI #1783)
    if r.returncode:
        raise RuntimeError(f"git {a}: {r.stderr.decode()}")
    return r.stdout.decode().strip()


class PopenGhim(subprocess.Popen):
    """Cho mã don_rac.py chạy ngay trong tiến trình bộ kiểm, kể cả mô-đun nó nạp sau: `git` trần là GIT_THAT với ENV_GIT, `gh` bị cấm (wp2187)."""

    def __init__(self, args, *a, **kw):
        if isinstance(args, (list, tuple)) and args and args[0] in ("gh", "git"):
            if args[0] == "gh":
                raise RuntimeError("mã trong tiến trình gọi gh thật")
            args, kw["env"] = [GIT_THAT, *args[1:]], {**(kw.get("env") or os.environ), **ENV_GIT}
        super().__init__(args, *a, **kw)


ENV_GIT = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_CONFIG_PARAMETERS": "'maintenance.auto=false' 'gc.auto=0'"}


class Kho:
    """Máy chủ bare + cây làm việc + trạng thái GitHub giả."""

    def __init__(self, tmp: Path):
        self.t = tmp
        self.mc = tmp / "may_chu.git"
        self.w = tmp / "w"
        g(tmp, "init", "-q", "--bare", "-b", "master", self.mc)
        g(tmp, "init", "-q", "-b", "master", self.w)
        g(self.w, "remote", "add", "origin", self.mc)
        (self.w / "a").write_text("a\n")
        g(self.w, "add", "-A"), g(self.w, "commit", "-qm", "goc"), g(self.w, "push", "-q", "origin", "master")
        self.bin = tmp / "bin"
        self.bin.mkdir()
        for ten, nd in (("gh", GH_GIA), ("git", GIT_GIA)):
            (self.bin / ten).write_text(nd)
            (self.bin / ten).chmod(0o755)
        self.st_p = tmp / "gh.json"
        self.st = {"repo": REPO, "default_branch": "master", "pulls": {}, "issues": {}, "loi": [], "log": []}
        self.luu()
        self.env_them = {}

    def luu(self):
        self.st_p.write_text(json.dumps(self.st, ensure_ascii=False))

    def doc(self):
        self.st = json.loads(self.st_p.read_text())
        return self.st

    def nhanh(self, ten, tu="master", tep=None, day=True, luc=NGAY_CU):
        g(self.w, "checkout", "-q", "-B", ten, tu)
        for k, v in (tep or {"f_" + ten.replace("/", "_"): ten}).items():
            p = self.w / k
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(v)
        g(self.w, "add", "-A"), g(self.w, "commit", "-qm", ten, luc=luc)
        if day:
            g(self.w, "push", "-q", "-f", "origin", f"{ten}:refs/heads/{ten}")
        sha = g(self.w, "rev-parse", "HEAD")
        g(self.w, "checkout", "-q", "master")
        return sha

    def gop(self, ten):
        """Merge nhánh vào master (--no-ff) và đẩy."""
        g(self.w, "merge", "-q", "--no-ff", "-m", f"gop {ten}", ten)
        g(self.w, "push", "-q", "origin", "master")
        return g(self.w, "rev-parse", "HEAD")

    def lease(self, ten_lease, packet, branch, con_han=True, **them):
        han = "2099-01-01T00:00:00Z" if con_han else "2000-01-01T00:00:00Z"
        d = {"lease_id": ten_lease, "packet_issue": packet, "branch": branch, "lease_expires_at_utc": han, **them}
        return f"ops/leases/{ten_lease}.yaml", "".join(f"{k}: {json.dumps(v)}\n" for k, v in d.items())

    def pr(self, so, ref, sha, base="master", fork=False, state="open", merged=False, mc=None):
        self.st["pulls"][str(so)] = {"number": so, "state": state, "merged": merged, "merge_commit_sha": mc,
                                     "head": {"ref": ref, "sha": sha, "repo": {"full_name": "x/fork" if fork else REPO}},
                                     "base": {"ref": base}}
        self.st["issues"].setdefault(str(so), {"state": state, "body": "", "comments": []})
        self.luu()

    def chay(self, *a, ap=False, packet=None, dot=None, nha=None, land=None, rc_mong=None, them=(), cho_sap=False, chen=None, nhanh=()):
        """`chen`: mã Python chạy trên mô-đun `m` đã nạp, trước `m.main` — ghim giờ hay tiêm lỗi (wp1948)."""
        bn = self.t / f"bn{len(list(self.t.glob('bn*')))}.json"
        cmd = [sys.executable, "-B", "-c", CHAY_MA, self.bin, MA["don_rac"], chen or "", a[0], "--repo", REPO, "--remote", self.mc,
               "--guong", self.t / "guong", "--bien-nhan", bn, *a[1:], *them]
        if ap:
            cmd.append("--ap-dung")
        if packet is not None:
            cmd += ["--packet", packet, "--ban-ghi-m8", f"https://github.com/o/r/issues/{packet}#issuecomment-1"]
        for t in nhanh:                         # tên trần: ghép SHA đầu nhánh hiện có trên máy chủ
            cmd += ["--nhanh", t if "@" in t else f"{t}@{g(self.mc, 'rev-parse', 'refs/heads/' + t)}"]
        if dot is not None:
            cmd += ["--dot", dot]
        if nha:
            cmd += ["--nha-lease", nha]
        if land is not None:
            cmd += ["--land-pr", land]
        env = {**os.environ, **ENV_GIT, "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}", "GH_STATE": str(self.st_p),
               "DON_RAC_GIT_THAT": GIT_THAT, "PYTHONDONTWRITEBYTECODE": "1", **self.env_them}
        if os.name == "nt":
            env.pop("PYTHONUTF8", None)      # don_rac.py chạy với bảng mã thật của máy
        ghi_truoc, ref_truoc = sum(not x.startswith("GET ") for x in self.st["log"]), g(self.mc, "for-each-ref")
        r = subprocess.run([str(x) for x in cmd], capture_output=True, env=env, cwd=self.t, timeout=240)
        if r.returncode == MA_THIEU_GIA:
            raise RuntimeError(r.stderr.decode()[-200:])
        self.doc()
        if b"Traceback (most recent call last)" in r.stderr and not cho_sap:
            ghi = sum(not x.startswith("GET ") for x in self.st["log"]) - ghi_truoc + (g(self.mc, "for-each-ref") != ref_truoc)
            raise RuntimeError(f"don_rac.py sập, đã ghi {ghi} (lỗi vô can, không phải chốt): " + r.stderr.decode()[-300:])
        d = json.loads(bn.read_text()) if bn.exists() else None
        if rc_mong is not None:
            bang(r.returncode == rc_mong, f"rc={r.returncode} mong {rc_mong}: {r.stderr.decode()[-300:]}")
        return r.returncode, d, r.stderr.decode()

    def muc(self, d, loai, dich):
        return [m for m in d["muc"] if m["loai"] == loai and m["dich"] == dich]

    def con(self, ten):
        return bool(g(self.mc, "for-each-ref", f"refs/heads/{ten}"))


@contextlib.contextmanager
def kho():
    with tempfile.TemporaryDirectory(prefix="don_rac_t_") as t:
        yield Kho(Path(t).resolve())


def tt(d, loai, dich):
    m = [x for x in d["muc"] if x["loai"] == loai and x["dich"] == str(dich)]
    return (m[0]["trang_thai"], m[0]["ma"]) if m else None


# ------------------------------------------------------------------ H1–H3

@ca
def n01_so_tap_ten_va_sha():
    with kho() as k:
        k.nhanh("x")
        k.env_them = {"DON_RAC_TEST_LS_THEM": "2" * 40 + "|refs/heads/ma"}
        k.chay("nhanh", rc_mong=3)
        k.env_them = {"DON_RAC_TEST_LS_DOI": "1"}
        k.chay("nhanh", rc_mong=3)
        k.env_them = {}
        k.chay("nhanh", rc_mong=0)


@ca
def n02_guong_chu_quyen():
    with kho() as k:
        (k.t / "guong").mkdir()
        (k.t / "guong" / "tep_nguoi_dung").write_text("x")
        k.chay("nhanh", rc_mong=2)
        bang((k.t / "guong" / "tep_nguoi_dung").exists(), "gương lạ bị đụng")


@ca
def n03_loi_doc_gh_va_lease():
    with kho() as k:
        k.nhanh("x")
        k.st["loi"] = ["pulls"]
        k.luu()
        k.chay("nhanh", rc_mong=3)
        k.st["loi"] = []
        k.st["pulls_hong"] = True
        k.luu()
        k.chay("nhanh", rc_mong=3)
        k.st["pulls_hong"] = False
        k.luu()
        k.nhanh("hong", tep={"ops/leases/h.yaml": "a: [\n"})
        k.chay("nhanh", rc_mong=3)


# ------------------------------------------------------------------ H4–H7

def dung_packet(k, so=7, lease_con_han=False, luc=NGAY_CU):
    """Nhánh mã `claude/wp7` (đã gộp) + nhánh lease `ops/wp7-lease` (chưa gộp) của packet 7."""
    duong, nd = k.lease(f"wp{so}-r1-g1", so, f"claude/wp{so}", con_han=lease_con_han)
    sha_l = k.nhanh(f"ops/wp{so}-lease", tep={duong: nd}, luc=luc)
    sha_m = k.nhanh(f"claude/wp{so}", luc=luc)
    k.gop(f"claude/wp{so}")
    return sha_m, sha_l


@ca
def n04_quan_he_packet_khong_theo_ten():
    with kho() as k:
        sha_m, _ = dung_packet(k)
        k.nhanh("claude/wp7-gia")          # tên có wp7 nhưng không lease nào khai
        k.gop("claude/wp7-gia")
        k.nhanh("claude/wp70")
        k.gop("claude/wp70")
        _, d, _ = k.chay("nhanh", packet=7, dot=1, rc_mong=0, nhanh=["claude/wp7"])
        bang(tt(d, "nhanh", "claude/wp7") == ("se_lam", None), f"{d['muc']}")
        bang(tt(d, "nhanh", "claude/wp7-gia") is None and tt(d, "nhanh", "claude/wp70") is None, f"đụng ngoài packet {d['muc']}")


def dung_land(k):
    sha_m, sha_l = dung_packet(k)
    mc = g(k.w, "rev-parse", "master")
    k.pr(11, "claude/wp7", sha_m, merged=True, state="closed", mc=mc)
    k.nhanh("claude/wp7-cu")
    k.pr(12, "claude/wp7", sha_m)            # PR còn mở của packet, cùng head.ref
    k.pr(13, "claude/wp7", sha_m, fork=True)
    k.pr(14, "claude/khac", k.nhanh("claude/khac"))
    return mc


@ca
def n05_land_pr_chung_minh():
    with kho() as k:
        mc = dung_land(k)
        k.chay("pr", packet=7, land=11, rc_mong=0)
        k.st["pulls"]["11"]["base"]["ref"] = "khac"
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=3)
        k.st["pulls"]["11"]["base"]["ref"] = "master"
        k.st["pulls"]["11"]["merge_commit_sha"] = g(k.w, "rev-parse", "claude/wp7")
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=3)
        k.st["pulls"]["11"]["merge_commit_sha"] = mc
        k.st["pulls"]["11"]["head"]["ref"] = "claude/khac"
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=3)


@ca
def n05b_land_pr_chua_merge():
    with kho() as k:
        dung_land(k)
        k.st["pulls"]["11"]["merged"] = False
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=3)


@ca
def n06_dot1_khong_dung_ops_va_nhanh_co_lease():
    with kho() as k:
        duong, nd = k.lease("wp7-r1-g1", 7, "claude/wp7")
        k.nhanh("claude/wp7", tep={duong: nd, "m": "1"})
        k.gop("claude/wp7")
        _, d, _ = k.chay("nhanh", packet=7, dot=1, rc_mong=0, nhanh=["claude/wp7"])
        bang(tt(d, "nhanh", "claude/wp7") is None, f"đợt 1 đụng nhánh có tệp lease: {d['muc']}")
    with kho() as k:
        duong, nd = k.lease("wp7-r1-g1", 7, "claude/wp7")
        k.nhanh("ops/wp7-lease", tep={duong: nd})
        k.nhanh("ops/wp7-spec", tep={"dac_ta": "7"})      # không có tệp lease, đã gộp: chỉ còn vế `ops/` giữ nó
        k.gop("ops/wp7-spec")
        _, d, _ = k.chay("nhanh", ap=True, packet=7, dot=1, rc_mong=0, nhanh=["ops/wp7-spec"])
        bang(tt(d, "nhanh", "ops/wp7-spec") is None and g(k.mc, "for-each-ref", "refs/heads/ops/wp7-spec"), f"đợt 1 đụng nhánh ops/: {d['muc']}")
    with kho() as k:
        dung_packet(k)
        _, d, _ = k.chay("nhanh", packet=7, dot=1, rc_mong=0)
        bang([(m["dich"], m["trang_thai"], m["ma"]) for m in d["muc"]] == [("claude/wp7", "giu", "H4.can_neu_ten")], f"đợt 1 không gợi ý nhánh lease khai: {d['muc']}")


@ca
def n14_nhanh_doi_sau_khi_kiem_sha():
    """#2019 S-05: nhánh được nêu đổi ngay trước khi tạo tag: tag giữ đúng SHA đã nêu, nhánh còn nguyên. Xoá có CAS thấy lệch thì `loi`,
    rc 4; chốt D5 giữ trước đó (PR đang mở) thì `giu`, rc 0."""
    for co_pr in (False, True):
        with kho() as k:
            duong, nd = k.lease("wp7-r1-g1", 7, "claude/wp7", con_han=False)
            cu = k.nhanh("ops/wp7-lease", tep={duong: nd})
            moi = g(k.mc, "rev-parse", "refs/heads/master")
            if co_pr:
                k.pr(30, "ops/wp7-lease", cu)
            chen = ("goc = m.git\ndef gia(*a, **kw):\n    if a[1] == 'push' and 'refs/tags/' in a[-1]:\n"
                    f"        goc({str(k.mc)!r}, 'update-ref', 'refs/heads/ops/wp7-lease', {moi!r})\n    return goc(*a, **kw)\nm.git = gia")
            _, d, _ = k.chay("nhanh", ap=True, packet=7, dot=2, nha=moi, rc_mong=0 if co_pr else 4, nhanh=["ops/wp7-lease"], chen=chen)
            m = k.muc(d, "nhanh", "ops/wp7-lease")[0]
            bang((m["trang_thai"], m["ma"]) == ("giu", "D5.3") if co_pr else m["trang_thai"] == "loi" and m["ghi_chu"].startswith(
                f"cas: nhánh đã đổi sang {moi}"), f"{d['muc']}")
            bang(g(k.mc, "rev-parse", "refs/heads/ops/wp7-lease") == moi and g(k.mc, "rev-parse", "refs/tags/luu-tru/ops/wp7-lease") == cu, "nhánh hay tag sai SHA")


@ca
def n15_pr_land_con_trong_danh_sach_mo():
    """#2019: PR `--land-pr` vừa merge mà lượt liệt kê còn thấy mở: không đóng, không ghi mục, dù nhánh được nêu, chỉ được gợi ý hay lệch SHA."""
    for nhanh, lech in ((["claude/wp7"], False), ([], False), (["claude/wp7"], True)):
        with kho() as k:
            dung_land(k)
            k.st["pulls"]["11"]["state"] = "open"
            if lech:
                k.nhanh("claude/wp7", tu="claude/wp7", tep={"them.txt": "x"})
            k.luu()
            _, d, _ = k.chay("pr", packet=7, land=11, ap=True, rc_mong=0, nhanh=nhanh)
            bang(tt(d, "pr", "#11") is None and k.st["pulls"]["11"]["state"] == "open", f"{nhanh} {lech}: {d['muc']}")
            bang(lech or tt(d, "pr", "#12")[0] == ("da_lam" if nhanh else "chuyen_lich"), f"{nhanh}: {d['muc']}")


@ca
def n16_lease_khai_branch_khong_phai_chuoi():
    """#2019: lease của N có `branch:` là danh sách: bỏ qua trường ấy, lệnh vẫn chạy."""
    with kho() as k:
        dung_packet(k)
        k.nhanh("ops/wp7-r2-lease", tep=dict([k.lease("wp7-r2-g1", 7, ["claude/wp7"], con_han=False)]))
        rc, d, e = k.chay("nhanh", packet=7, dot=2, nha=SHA0, cho_sap=True)
        bang(rc == 0 and {m["dich"] for m in d["muc"]} == {"claude/wp7", "ops/wp7-lease", "ops/wp7-r2-lease"}, f"rc={rc}: {e[-200:]}")


@ca
def n08_khong_neu_ten_thi_khong_dung():
    """Lớp S-01 (#1977): lease 7 tới nhánh packet 8 bằng mọi đường, nhánh lease 7 khai được dùng tiếp cho packet 8, bia mộ ở nhánh mặc
    định: ba lệnh không tự nhận nhánh nào, chỉ gợi ý."""
    with kho() as k:
        sha_m, _ = dung_packet(k)
        k.pr(11, "claude/wp7", sha_m, merged=True, state="closed", mc=g(k.w, "rev-parse", "master"))
        d7, n7 = k.lease("wp7-r1-g1", 7, "claude/wp7", con_han=False, da_bi_thay_the="wp8-r1-g1")
        d8, n8 = k.lease("wp8-r1-g1", 8, "claude/wp8", con_han=False)
        k.nhanh("ops/dac-ta-chung")      # tách trước khi nhánh mặc định có lease nào
        k.nhanh("ops/wp9-lease", tep=dict([k.lease("wp9-r1-g1", 9, "claude/wp9", con_han=False)]))
        k.gop("ops/wp9-lease")
        k.nhanh("ops/wp7-r3-lease", tep=dict([k.lease("wp7-r3-g1", 7, "master", con_han=False)]))    # khai nhầm nhánh mặc định; lease 7 riêng, lease 9 như nhánh mặc định
        k.nhanh("ops/wp8-tach", tu="ops/wp7-lease")
        k.nhanh("ops/wp8-doi-ten", tep={"ops/leases/ten-khac.yaml": n7})
        k.nhanh("ops/wp7-ban-giao", tu="ops/wp7-lease", tep={d8: n8, "ops/specs/wp8-r1.md": "8"})
        k.nhanh("claude/wp7", tep={d8: n8, "ops/specs/wp8-r2.md": "8"})
        k.nhanh("ops/wp70-lease", tu="ops/wp7-lease")
        k.nhanh("ops/wp7-khong-lease")
        k.nhanh("ops/leases-khac", tep=dict([k.lease("wp7-r2-g1", 7, "ops/dac-ta-chung", con_han=False)]))
        k.gop("ops/leases-khac")
        k.gop("ops/wp7-lease")
        k.nhanh("claude/wp8")
        la = ["ops/wp8-tach", "ops/wp8-doi-ten", "ops/wp7-ban-giao", "claude/wp7", "claude/wp8", "ops/wp7-lease"]
        for i, ten in enumerate(la):
            goc, _ = dung_may(k, f"c{i}", ten)
        gy = {"claude/wp7", "ops/wp7-ban-giao", "ops/wp7-lease", "ops/dac-ta-chung", "ops/wp7-r3-lease"}
        for ap in (False, True):
            _, d, _ = k.chay("nhanh", packet=7, dot=2, nha=SHA0, rc_mong=0, ap=ap)
            mong = ("chuyen_lich" if ap else "giu", "H4.can_neu_ten")
            bang({m["dich"] for m in d["muc"]} == gy and all((m["trang_thai"], m["ma"]) == mong for m in d["muc"]), f"ap={ap}: {d['muc']}")
            bang(all(m["sha"] == g(k.mc, "rev-parse", "refs/heads/" + m["dich"]) for m in d["muc"]), f"gợi ý sai SHA: {d['muc']}")
            chu = {m["dich"]: m["ghi_chu"] for m in d["muc"]}
            bang(all(m["loai"] == "nhanh" for m in d["muc"]) and chu == {t: "đúng là của packet thì nêu --nhanh" + ("; còn lease của packet 8" if t in (
                "claude/wp7", "ops/wp7-ban-giao") else "") for t in gy}, f"ghi chú packet khác: {chu}")
        bang(all(k.con(t) for t in la), "có nhánh bị xoá")
        _, d, _ = k.chay("nhanh", packet=7, dot=1, rc_mong=0)
        bang(d["muc"] == [], f"đợt 1 gợi ý nhánh ops hay nhánh có lease: {d['muc']}")
        for i, ten in enumerate(la):
            k.pr(20 + i, ten, g(k.mc, "rev-parse", "refs/heads/" + ten))
        for ap in (False, True):
            _, d, _ = k.chay("pr", packet=7, land=11, rc_mong=0, ap=ap)
            bang([(m["loai"], m["trang_thai"], m["ma"]) for m in d["muc"]] == [("pr", "chuyen_lich" if ap else "giu", "H4.can_neu_ten")] * 3, f"pr ap={ap}: {d['muc']}")
            bang(all(m["sha"] == k.st["pulls"][m["dich"][1:]]["head"]["sha"] for m in d["muc"]), f"gợi ý PR sai SHA: {d['muc']}")
        bang(all(k.st["pulls"][str(20 + i)]["state"] == "open" for i in range(len(la))), "đóng PR không ai nêu")
        _, d, _ = chay_may(k, goc, packet=7, nhanh=())
        bang(d["muc"] == [], f"may: {d['muc']}")


@ca
def n09_neu_ten_thi_chi_dung_dung_nhanh_ay():
    with kho() as k:
        _, sha_l = dung_packet(k)
        k.nhanh("ops/wp7-spec", tu="ops/wp7-lease")
        _, d, _ = k.chay("nhanh", packet=7, dot=2, nha=SHA0, rc_mong=0, ap=True, nhanh=["ops/wp7-lease"])
        bang(tt(d, "nhanh", "ops/wp7-lease") == ("da_lam", None) and not k.con("ops/wp7-lease"), f"{d['muc']}")
        bang(g(k.mc, "rev-parse", "refs/tags/luu-tru/ops/wp7-lease") == sha_l, "tag lưu trữ sai")
        bang(k.con("ops/wp7-spec") and k.con("claude/wp7"), "xoá nhánh không ai nêu")
        k.nhanh("ops/dac-ta@v1")     # không tên wp7, không lease, tên có @: vẫn làm được khi nêu đích danh
        neu = ["ops/dac-ta@v1", "ops/wp7-spec"]
        _, d, _ = k.chay("nhanh", packet=7, dot=2, nha=SHA0, rc_mong=0, nhanh=[f"{t}@{g(k.mc, 'rev-parse', 'refs/heads/' + t)}" for t in neu])
        bang([m["dich"] for m in d["muc"] if m["loai"] == "nhanh" and m["trang_thai"] == "se_lam"] == neu, f"{d['muc']}")
        bang([m["dich"] for m in d["muc"] if m["ma"] == "H4.can_neu_ten"] == ["claude/wp7"], f"gợi ý nhánh đã nêu: {d['muc']}")


@ca
def n10_neu_sai_thi_dung():
    with kho() as k:
        sha_m, sha_l = dung_packet(k)
        for sai, rc in (([f"ops/wp7-lease@{sha_m}"], 3), ([f"ops/khong-co@{sha_l}"], 3), (["master"], 3), (["ops/wp7-lease@abc"], 2), ([f"ops/wp7-lease@{sha_l.upper()}"], 2),
                        ([f"ops/wp7-lease@{sha_l}\n"], 2), ([f"ops/wp7-lease@{sha_l} "], 2), ([f"ops/wp7-lease@{sha_l}0"], 2),
                        ([f"@{sha_l}"], 2), (["ops/wp7-lease", "ops/wp7-lease"], 2), (["claude/wp7", f"ops/wp7-lease@{sha_m}"], 3)):
            _, d, e = k.chay("nhanh", packet=7, dot=2, nha=SHA0, rc_mong=rc, ap=True, nhanh=sai)
            bang(d is None and "--nhanh" in e and k.con("claude/wp7") and k.con("ops/wp7-lease"), f"{sai}: {e[-200:]}")
        k.chay("nhanh", rc_mong=2, nhanh=["ops/wp7-lease"])
        k.chay("nhanh", packet=7, dot=2, nha=SHA0 + "\n", rc_mong=2, nhanh=["ops/wp7-lease"])


@ca
def n11_pr_lech_sha_da_neu():
    with kho() as k:
        dung_land(k)
        k.st["pulls"]["12"]["head"]["sha"] = SHA0
        k.luu()
        _, d, _ = k.chay("pr", packet=7, land=11, ap=True, rc_mong=0, nhanh=["claude/wp7"])
        bang(tt(d, "pr", "#12") == ("khong_do_duoc", None) and k.st["pulls"]["12"]["state"] == "open", f"{d['muc']}")


@ca
def n12_pr_doi_giua_chung():
    """#2019: PR đổi SHA hay trạng thái sau khi liệt kê, hoặc đúng lúc đóng: không báo `da_lam`, không comment."""
    for luc, doi, mong, con in (("GET", "sha", "khong_do_duoc", "open"), ("GET", "closed", "khong_do_duoc", "closed"),
                                ("PATCH", "sha", "loi", "closed"), ("PATCH", "open", "loi", "open")):
        with kho() as k:
            dung_land(k)
            k.st["doi_pr"] = [luc, "12", doi]
            k.luu()
            _, d, _ = k.chay("pr", packet=7, land=11, ap=True, rc_mong=4 if mong == "loi" else 0, nhanh=["claude/wp7"])
            bang(tt(d, "pr", "#12") == (mong, None) and k.st["pulls"]["12"]["state"] == con, f"{luc} {doi}: {d['muc']}")
            bang(any(x.startswith("PATCH") for x in k.st["log"]) == (luc == "PATCH"), f"{luc} {doi}: gọi PATCH sai lúc")
            bang(not k.st["issues"].get("12", {}).get("comments"), f"{luc} {doi}: vẫn comment")
            bang(luc != "PATCH" or k.muc(d, "pr", "#12")[0]["ghi_chu"].startswith(f"sau khi đóng: {con} ở {k.st['pulls']['12']['head']['sha']}"), f"{d['muc']}")


@ca
def n13_land_pr_theo_nhanh_neu():
    with kho() as k:
        dung_land(k)
        k.st["pulls"]["11"]["head"]["ref"] = "claude/khac"
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=0, nhanh=["claude/khac"])
        g(k.w, "push", "-q", "origin", ":refs/heads/claude/wp7")       # nhánh lease khai đã bị xoá: vẫn chứng minh được land
        k.st["pulls"]["11"]["head"]["ref"] = "claude/wp7"
        k.luu()
        k.chay("pr", packet=7, land=11, rc_mong=0)


@ca
def n07_tag_trung_ten_khac_sha():
    with kho() as k:
        sha = k.nhanh("ops/x")
        g(k.w, "push", "-q", "origin", "master:refs/tags/luu-tru/ops/x")
        _, d, _ = k.chay("nhanh", ap=True, rc_mong=0)
        bang(tt(d, "nhanh", "ops/x") == ("giu", "D4.tag_trung"), f"{d['muc']}")
        bang(g(k.mc, "rev-parse", "refs/tags/luu-tru/ops/x") != sha and k.con("ops/x"), "tag bị ghi đè hay nhánh bị xoá")


@ca
def n07c_tag_tro_tree_va_tag_long():
    """QF tag-trỏ-tree: kho thật có tag trỏ TREE (rescue/d0-2026-08-04) làm công cụ DỪNG [3]. Tag trỏ tree/blob bị bỏ qua;
    tag lồng tag về commit vẫn được tính là `luu-tru/*` giữ đúng đầu nhánh."""
    with kho() as k:
        sha = k.nhanh("ops/z")
        g(k.w, "tag", "cay-nhe", "master^{tree}")
        g(k.w, "tag", "-a", "-m", "cay", "cay-chu-thich", "master^{tree}")
        g(k.w, "tag", "-a", "-m", "l1", "long-1", sha)
        g(k.w, "tag", "-a", "-m", "l2", "luu-tru/ops/z", "long-1")
        g(k.w, "push", "-q", "origin", "refs/tags/cay-nhe", "refs/tags/cay-chu-thich", "refs/tags/long-1", "refs/tags/luu-tru/ops/z")
        _, d, _ = k.chay("nhanh", ap=True, rc_mong=0)
        bang(tt(d, "tag", "luu-tru/ops/z") is None, f"tạo lại tag đã có (tag lồng không được tính): {d['muc']}")
        bang(tt(d, "nhanh", "ops/z") == ("da_lam", None) and not k.con("ops/z"), f"nhánh có tag lồng giữ chưa được xoá: {d['muc']}")


@ca
def n07b_tag_tao_roi_xoa_lich():
    with kho() as k:
        sha = k.nhanh("ops/y")
        _, d, _ = k.chay("nhanh", ap=True, rc_mong=0)
        bang(tt(d, "tag", "luu-tru/ops/y") == ("da_lam", None) and tt(d, "nhanh", "ops/y") == ("da_lam", None), f"{d['muc']}")
        bang(g(k.mc, "rev-parse", "refs/tags/luu-tru/ops/y") == sha and not k.con("ops/y"), "tag sai hay nhánh còn")


# ------------------------------------------------------------------ D5.1–D5.8

@ca
def d51_chua_gop_dot1_giu():
    with kho() as k:
        duong, nd = k.lease("wp7-r1-g1", 7, "claude/wp7", con_han=False)
        k.nhanh("ops/wp7-lease", tep={duong: nd})
        sha = k.nhanh("claude/wp7")
        g(k.w, "push", "-q", "origin", f"{sha}:refs/tags/luu-tru/claude/wp7")
        _, d, _ = k.chay("nhanh", packet=7, dot=1, rc_mong=0, nhanh=["claude/wp7"])
        bang(tt(d, "nhanh", "claude/wp7") == ("giu", "D5.1"), f"{d['muc']}")


@ca
def d52_luu_tru_va_mac_dinh():
    with kho() as k:
        k.nhanh("luu-tru/cu")
        k.gop("luu-tru/cu")
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "luu-tru/cu") == ("giu", "D5.2"), f"{d['muc']}")


@ca
def d53_pr_mo():
    with kho() as k:
        s1 = k.nhanh("h")
        k.gop("h")
        k.nhanh("b")
        k.gop("b")
        k.pr(5, "h", s1)
        k.pr(6, "zz", SHA0, base="b")
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "h") == ("giu", "D5.3") and tt(d, "nhanh", "b") == ("giu", "D5.3"), f"{d['muc']}")


@ca
def d54_lease_ba_trang_thai():
    with kho() as k:
        duong, nd = k.lease("a1", 7, "claude/khong-ton-tai")
        k.nhanh("ops/a", tep={duong: nd})
        k.gop("ops/a")                     # lease còn hạn, không bia mộ ⇒ giữ
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/a") == ("giu", "D5.4"), f"None: {d['muc']}")


@ca
def d54b_bia_mo_mot_chieu():
    with kho() as k:
        duong, nd = k.lease("a1", 7, "claude/z", da_bi_thay_the="a2")
        k.nhanh("ops/a", tep={duong: nd})
        k.gop("ops/a")
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/a") == ("khong_do_duoc", "D5.4"), f"False: {d['muc']}")


@ca
def d54c_hai_nhanh_cung_blob():
    with kho() as k:
        duong, nd = k.lease("a1", 7, "claude/z")
        k.nhanh("ops/a", tep={duong: nd})
        k.nhanh("ops/b", tep={duong: nd})
        k.gop("ops/a")
        k.gop("ops/b")
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/a") == ("giu", "D5.4") and tt(d, "nhanh", "ops/b") == ("giu", "D5.4"), f"{d['muc']}")


@ca
def d54d_bia_mo_hai_chieu_xoa_duoc():
    with kho() as k:
        p1, n1 = k.lease("a1", 7, "claude/z", da_bi_thay_the="a2")
        p2, n2 = k.lease("a2", 7, "claude/z", con_han=False, thay_the_cho=["a1"])
        k.nhanh("ops/a", tep={p1: n1, p2: n2})
        k.gop("ops/a")
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/a") == ("se_lam", None), f"True: {d['muc']}")


@ca
def d57_lease_chua_het_han_phai_co_tren_mac_dinh():
    with kho() as k:
        p1, n1 = k.lease("a1", 7, "claude/z", da_bi_thay_the="a2")
        p2, n2 = k.lease("a2", 7, "claude/z", con_han=False, thay_the_cho=["a1"])
        k.nhanh("ops/a", tep={p1: n1, p2: n2})
        g(k.w, "push", "-q", "origin", "ops/a:refs/tags/luu-tru/ops/a")   # chưa gộp, có tag ⇒ D5.1 đạt
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/a") == ("giu", "D5.7"), f"{d['muc']}")


@ca
def d58_url_theo_ten_nhanh():
    with kho() as k:
        k.nhanh("ops/v")
        k.gop("ops/v")
        k.st["issues"]["40"] = {"state": "open", "body": "",
                                "comments": [{"body": "xem https://github.com/o/r/blob/ops/v/VERDICT.md"}]}
        k.luu()
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/v") == ("giu", "D5.8"), f"{d['muc']}")


@ca
def d58b_tim_loi_khong_do_duoc():
    with kho() as k:
        k.nhanh("ops/v")
        k.gop("ops/v")
        k.st["loi"] = ["/issues/comments"]
        k.luu()
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/v") == ("khong_do_duoc", "D5.8"), f"{d['muc']}")


@ca
def d58c_url_o_review_comment_va_than_issue():
    """H9 (wp1793): chỉ mục phủ cả review comment (bản tìm kiếm cũ bỏ sót) và thân Issue/PR."""
    with kho() as k:
        for t in ("ops/r", "ops/b", "ops/x", "ops/m"):
            k.nhanh(t)
            k.gop(t)
        (k.w / "ho-so.md").write_text("xem https://github.com/o/r/blob/ops/m/VERDICT.md\n")
        g(k.w, "add", "-A"), g(k.w, "commit", "-qm", "dan url"), g(k.w, "push", "-q", "origin", "master")
        k.st["review_comments"] = [{"body": "xem https://github.com/o/r/tree/ops/r/thu-muc"}]
        k.st["issues"]["41"] = {"state": "closed", "body": "hồ sơ https://github.com/o/r/blob/ops/b/x.md", "comments": []}
        k.luu()
        _, d, _ = k.chay("nhanh", rc_mong=0)
        bang(tt(d, "nhanh", "ops/r") == ("giu", "D5.8") and tt(d, "nhanh", "ops/b") == ("giu", "D5.8"), f"{d['muc']}")
        bang(tt(d, "nhanh", "ops/m") == ("giu", "D5.8"), f"tệp trên master dẫn URL mà không giữ: {d['muc']}")
        bang(tt(d, "nhanh", "ops/x") == ("se_lam", None), f"nhánh không bị dẫn mà bị giữ: {d['muc']}")


@ca
def d58d_chi_muc_dung_mot_lan():
    """H9: mỗi lượt đọc chỉ mục ĐÚNG MỘT lần, không tìm kiếm theo từng nhánh."""
    with kho() as k:
        for t in ("ops/p", "ops/q", "ops/s", "ops/u"):
            k.nhanh(t)
            k.gop(t)
        _, d, _ = k.chay("nhanh", rc_mong=0)
        log = k.doc()["log"]
        so = sum(1 for x in log if x.split("?")[0].endswith("/issues/comments"))
        bang(so == 1 and not any("search/issues" in x for x in log), f"chỉ mục đọc {so} lần; log={log}")


@ca
def d58e_tien_to_bang_chuoi_con():
    """H9: tra tập tiền tố tương đương dò chuỗi con `/blob/<nhánh>/` trên 3.000 văn bản ngẫu nhiên (seed cố định)."""
    import random
    spec = importlib.util.spec_from_file_location("don_rac_ma", MA["don_rac"])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for vb, ten in (("/blob/A/blob/B/ ", "B"), ("x/blob/ops/a/tree/ops/b/ y", "ops/b"), ("/blob//blob/x/", "x")):
        bang(f"/blob/{ten}/" in m._tien_to_url(vb) or f"/tree/{ten}/" in m._tien_to_url(vb), f"bỏ sót {ten!r} trong {vb!r}")
    rd, chu = random.Random(1793), ["/", "/blob/", "/tree/", "ops", "a", "b", " ", "\n", "\0", ".", "-", "x/"]
    for _ in range(3000):
        vb = "".join(rd.choice(chu) for _ in range(rd.randint(0, 25)))
        tap = m._tien_to_url(vb)
        for ten in ("ops", "a", "ops/a", "a/b", "ops/a/b", "b", "x"):
            mau = (f"/blob/{ten}/", f"/tree/{ten}/")
            bang(any(x in tap for x in mau) == any(x in vb for x in mau), f"lệch: vb={vb!r} ten={ten!r}")


@ca
def h4_toi_da_cu_nhat_truoc():
    """H4 (wp1793): lịch làm thật tối đa N nhánh mỗi lượt, commit đầu cũ nhất trước; còn lại chuyen_lich, nhánh còn nguyên."""
    with kho() as k:
        for t, ngay in (("ops/a-moi", "2001-12-03T00:00:00Z"), ("ops/z-cu", "2001-12-01T00:00:00Z"), ("ops/m-giua", "2001-12-02T00:00:00Z")):
            k.nhanh(t, luc=ngay)
            k.gop(t)
        _, d, _ = k.chay("nhanh", ap=True, them=("--toi-da", "1"), rc_mong=0)
        bang(tt(d, "nhanh", "ops/z-cu") == ("da_lam", None) and not k.con("ops/z-cu"), f"nhánh cũ nhất chưa xoá: {d['muc']}")
        bang(tt(d, "nhanh", "ops/m-giua") == ("chuyen_lich", "H4.toi_da") and k.con("ops/m-giua"), f"{d['muc']}")
        bang(tt(d, "nhanh", "ops/a-moi") == ("chuyen_lich", "H4.toi_da") and k.con("ops/a-moi"), f"{d['muc']}")
        rc, _, e = k.chay("nhanh", packet=7, dot=1, them=("--toi-da", "1"))
        bang(rc == 2 and "--toi-da" in e, f"--toi-da đi với --packet phải rc 2: rc={rc} {e[-200:]}")


L_GIA = "2020-01-08T12:34:56Z"       # `luc_utc` ghim của các ca y: mốc 7 ngày là 2020-01-01T12:34:56Z, đã qua từ lâu
GHIM = f"""goc_bn = m.BienNhan.__init__
def bn_gia(self, a):
    goc_bn(self, a); self.d["luc_utc"] = "{L_GIA}"
m.BienNhan.__init__ = bn_gia
"""


CHE_DO = {"kho": (False, ()), "kho tran": (False, ("--toi-da", "1")), "that tran": (True, ("--toi-da", "1")), "that": (True, ())}


def ref_may_chu(k):
    return dict(x.split() for x in g(k.mc, "for-each-ref", "--format=%(refname) %(objectname)").splitlines())


def commit_hong(k, ten, thay):
    """Đặt nhánh `ten` vào commit có dòng committer bị thay bằng `thay` (b"" là mất hẳn dòng ấy)."""
    nd = re.sub(rb"(?m)^(committer .*>) .*\n", thay, g(k.w, "cat-file", "commit", k.nhanh(ten, day=False)).encode()) + b"\n"
    g(k.w, "update-ref", f"refs/heads/{ten}", g(k.w, "hash-object", "-t", "commit", "-w", "--literally", "--stdin", nhap=nd))


def chay_xong(k, **kw):
    """Chạy `nhanh` tới hết và trả biên nhận. Lượt chết giữa chừng, vì bất cứ lý do gì, là lỗi vô can (mã 4), không phải chốt của ca."""
    rc, d, e = k.chay("nhanh", **kw)
    if rc != 0 or d is None:
        raise RuntimeError(f"lượt chết rc={rc}: {e.strip()[-200:]}")
    return d


def so_tron(k, nhanh, chen=GHIM, dau="", toi_da=1):
    """Ở từng chế độ: dựng lại máy chủ, chạy, rồi so TRỌN danh sách mục (có thứ tự), TRỌN ref trên máy chủ và đầu biên nhận với kết quả tính từ
    bảng `nhanh` = [(tên, loại)], xếp theo thứ tự duyệt khi có trần; loại là `cu`, `moi` hay `hong`."""
    for cd, (ap, tran) in CHE_DO.items():
        for t in ref_may_chu(k):
            if t != "refs/heads/" + k.st["default_branch"]:
                g(k.mc, "update-ref", "-d", t)
        g(k.w, "push", "-q", "-f", "origin", *(f"{t}:refs/heads/{t}" for t, _ in nhanh))
        ref, mong, da = ref_may_chu(k), [], 0
        sau = dict(ref)
        for ten, loai in (nhanh if tran else sorted(nhanh)):
            sha, tag = ref["refs/heads/" + ten], "luu-tru/" + ten
            if loai != "cu":
                mong.append(("nhanh", ten, "giu" if loai == "moi" else "khong_do_duoc", "D6.tuoi", sha))
            elif ap and tran and da >= toi_da:
                mong.append(("nhanh", ten, "chuyen_lich", "H4.toi_da", sha))
            else:
                da += 1
                mong += [("tag", tag, "da_lam" if ap else "se_lam", None, sha), ("nhanh", ten, "da_lam" if ap else "se_lam", None, sha)]
                if ap:
                    sau["refs/tags/" + tag] = sau.pop("refs/heads/" + ten)
        d = chay_xong(k, ap=ap, them=tran and ("--toi-da", str(toi_da)), chen=chen)
        co = [(m["loai"], m["dich"], m["trang_thai"], m["ma"], m["sha"]) for m in d["muc"]]
        bang(co == mong, f"[tron {cd}]{dau} {[x[1:4] for x in co if x not in mong][:1]}")
        dau_bn = {"schema": "don_rac.v1", "lenh": "nhanh", "packet": None, "dot": None, "luc_utc": L_GIA, "che_do": "ap_dung" if ap else "chay_kho"}
        bang({x: d[x] for x in dau_bn} == dau_bn, f"[dau {cd}]{dau} { {x: d[x] for x in dau_bn if d[x] != dau_bn[x]} }")
        bang(ref_may_chu(k) == sau, f"[may chu {cd}]{dau} {sorted(ref_may_chu(k).items() ^ sau.items())[:1]}")


@ca
def y01_bien_7_ngay_moi_che_do():
    """D6.tuoi (wp1948): dưới 7 ngày thì giữ, đúng 7 ngày thì xét D5, ngày hỏng thì giữ riêng nhánh ấy; so trọn kết quả ở bốn chế độ."""
    with kho() as k:
        commit_hong(k, "ops/m-thieu", b"")
        commit_hong(k, "ops/n-hong", rb"\1 hong\n")
        commit_hong(k, "ops/e-mui-gio", rb"\1 1577882096 X\n")   # múi giờ hỏng: git vẫn đọc ra ngày, ở đây thì không
        for ten, luc in (("ops/z-cu-a", "2020-01-01T12:34:55Z"), ("ops/z-cu-b", "2020-01-01T12:34:55Z"), ("ops/dung-7", "2020-01-01T12:34:56Z"),
                         ("ops/moi-1s", "2020-01-01T12:34:57Z"), ("ops/moi-gop", "2020-01-07T23:00:00Z"), ("ops/mai-sau", "2099-01-01T00:00:00Z")):
            k.nhanh(ten, luc=luc)
        k.gop("ops/moi-gop")
        so_tron(k, [("ops/e-mui-gio", "hong"), ("ops/m-thieu", "hong"), ("ops/n-hong", "hong"), ("ops/z-cu-a", "cu"), ("ops/z-cu-b", "cu"), ("ops/dung-7", "cu"),
                    ("ops/moi-1s", "moi"), ("ops/moi-gop", "moi"), ("ops/mai-sau", "moi")])


@ca
def y02_hai_dot_cua_packet_khong_xet_tuoi():
    with kho() as k:
        _, sha_l = dung_packet(k, luc="2020-01-07T00:00:00Z")
        for dot, ten, nha in ((1, "claude/wp7", None), (2, "ops/wp7-lease", sha_l)):
            for ap, mong in ((False, "se_lam"), (True, "da_lam")):
                d = chay_xong(k, ap=ap, packet=7, dot=dot, nha=nha, chen=GHIM, nhanh=[ten])
                bang(tt(d, "nhanh", ten) == (mong, None) and k.con(ten) == (not ap),
                     f"[dot{dot}{' that' if ap else ''}] {tt(d, 'nhanh', ten)}")


@ca
def y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay():
    """Commit thật có dòng committer sai khuôn, không commit-graph rồi có: giữ riêng nhánh ấy, nhánh cũ xét sau vẫn được làm."""
    thay = [rb"\1" + x + b"\n" for x in (b" 0 +0000", b" 01 +0000", b" +1 +0000", b" -1 +0000", b" -18446744073709551615 +0000",
                                         b" 18446744073709551617 +0000", b" 1", b"  1 +0000", b" 1  +0000", b" 1 +0000 ", b" 1 0000",
                                         b" 1 +000", b" 1 +00000", b" 1 X", b" abc +0000", b" 1.5 +0000", b" 1x +0000")]
    thay += [rb"\1 1 +0000\n\1 1 +0000\n", rb"\n\1 1 +0000\n"]   # hai dòng; dòng chỉ có trong thông điệp
    with kho() as k:
        ds = [(f"ops/a{i:02}-hong", "hong") for i in range(len(thay))]
        for (ten, _), x in zip(ds, thay):
            commit_hong(k, ten, x)
        k.nhanh("ops/z-cu")
        so_tron(k, ds + [("ops/z-cu", "cu")])
        chen = GHIM + ("goc_td = m.TienDo.__init__\ndef td_gia(self, a):\n    goc_td(self, a)\n"
                       "    m.git_ra(self.g, 'commit-graph', 'write', '--reachable')\nm.TienDo.__init__ = td_gia")
        so_tron(k, ds + [("ops/z-cu", "cu")], chen, " graph")


@ca
def y04_ngay_cua_dung_sha():
    """Sau khi lượt đã đọc nhánh, ref của gương lùi về commit cũ, hay gương có replace ref: ngày vẫn là của đúng SHA mà lượt dùng."""
    with kho() as k:
        cu = k.nhanh("ops/cu")
        moi = k.nhanh("ops/moi", luc="2020-01-07T00:00:00Z")
        for ten, lenh in (("ref", f"'update-ref', 'refs/heads/ops/moi', '{cu}'"), ("thay", f"'update-ref', 'refs/replace/{moi}', '{cu}'")):
            chen = GHIM + (f"m.chay(['git', '-C', {str(k.t / 'guong')!r}, 'update-ref', '-d', 'refs/replace/{moi}'])\n"     # lượt trước để lại: gương bẩn thì dừng (#2167)
                           f"goc_td = m.TienDo.__init__\ndef td_gia(self, a):\n    goc_td(self, a)\n    m.git_ra(self.g, {lenh})\nm.TienDo.__init__ = td_gia")
            so_tron(k, [("ops/cu", "cu"), ("ops/moi", "moi")], chen, f" {ten}")


@ca
def y05_ca_lenh_doc_ngay_hong_thi_dung():
    """Lệnh đọc commit trả mã lỗi, hay in ra thứ không phải commit được hỏi: dừng 3, không biên nhận, máy chủ nguyên."""
    with kho() as k:
        k.nhanh("ops/cu")
        ref = ref_may_chu(k)
        for tra, noi in (("(1, b'', b'gia')", "rc=1: gia"), ("(0, b'x missing\\n', b'')", "x missing")):
            chen = GHIM + ("goc = m.git\ndef gia(*x, **y):\n    if '--batch' not in x:\n        return goc(*x, **y)\n"
                           f"    print('DA_TOI_LENH_DOC_NGAY', file=sys.stderr)\n    return {tra}\nm.git = gia")
            for cd, (ap, tran) in CHE_DO.items():
                rc, d, e = k.chay("nhanh", ap=ap, them=tran, chen=chen)
                if rc != 0 and "DA_TOI_LENH_DOC_NGAY" not in e:
                    raise RuntimeError(f"lượt chết rc={rc} trước lệnh đọc ngày: {e.strip()[-200:]}")
                bang(rc == 3 and d is None and ref_may_chu(k) == ref and noi in e,
                     f"[ca lenh] {noi} {cd} rc={rc} biên nhận={d is not None}")


@ca
def y06_nhanh_mac_dinh_khong_phai_master():
    """Kho có nhánh mặc định `main`: `main` không bị xét, `master` là nhánh thường."""
    with kho() as k:
        k.nhanh("ops/cu")
        k.nhanh("master-moi", luc="2020-01-07T00:00:00Z")
        g(k.w, "push", "-q", "origin", "master:refs/heads/main")
        g(k.mc, "symbolic-ref", "HEAD", "refs/heads/main")
        g(k.w, "update-ref", "refs/heads/master", "master-moi")
        k.st["default_branch"] = "main"
        k.luu()
        so_tron(k, [("ops/cu", "cu"), ("master", "moi")])


@ca
def y07_tran_lon_hon_mot():
    """Trần 2: ba nhánh cũ thì làm đúng hai; còn chỗ trong trần thì nhánh mới và nhánh hỏng vẫn được giữ."""
    for ds in ([("ops/c1", "cu"), ("ops/c2", "cu"), ("ops/c3", "cu")], [("ops/a-hong", "hong"), ("ops/c1", "cu"), ("ops/b-moi", "moi")]):
        with kho() as k:
            for ten, loai in ds:
                if loai == "hong":
                    commit_hong(k, ten, b"")
                else:
                    k.nhanh(ten, luc=NGAY_CU if loai == "cu" else "2020-01-07T00:00:00Z")
            so_tron(k, ds, toi_da=2)


def _wf():
    import yaml
    return yaml.safe_load(MA["wf"].read_text(encoding="utf-8"))


def _wf_buoc_don(wf):
    return [b for b in wf["jobs"]["don-rac"]["steps"] if b.get("name") == "dọn nhánh và PR"][0]


@ca
def l01_workflow_quyen_va_khung():
    """H1, H4 (wp1793): quyền ĐÚNG tập, concurrency không huỷ, trần 45 phút, checkout không giữ credential, không `${{` trong run."""
    wf = _wf()
    on = wf.get("on", wf.get(True))
    bang(set(on) == {"schedule", "workflow_dispatch"} and on["workflow_dispatch"]["inputs"]["ap_dung"]["default"] is False, f"on: {on}")
    bang(wf["permissions"] == {"contents": "write", "pull-requests": "write", "issues": "read"}, f"quyền: {wf['permissions']}")
    bang(wf["concurrency"]["cancel-in-progress"] is False and wf["concurrency"]["group"], f"concurrency: {wf['concurrency']}")
    job = wf["jobs"]["don-rac"]
    bang(job["timeout-minutes"] == 45, f"timeout: {job['timeout-minutes']}")
    co = [b for b in job["steps"] if str(b.get("uses", "")).startswith("actions/checkout")][0]
    bang(co["with"]["persist-credentials"] is False, "checkout giữ credential")
    bang(all("${{" not in b.get("run", "") for b in job["steps"]), "biểu thức Actions trong thân run")
    up = [b for b in job["steps"] if str(b.get("uses", "")).startswith("actions/upload-artifact")][0]
    bang("github.run_id" in up["with"]["name"] and "github.run_attempt" in up["with"]["name"], f"artifact: {up['with']['name']}")


@ca
def l02_workflow_mac_dinh_chay_kho():
    """H2: biểu thức LAM_THAT đúng nguyên văn; chạy THẬT thân bước với python3 giả: chỉ LAM_THAT=true mới có --ap-dung, --toi-da."""
    b = _wf_buoc_don(_wf())
    bang(b["env"]["LAM_THAT"] == "${{ (github.event_name == 'schedule' && vars.DON_RAC_AP_DUNG == '1') || "
                                  "(github.event_name == 'workflow_dispatch' && inputs.ap_dung) }}", f"LAM_THAT: {b['env']['LAM_THAT']}")
    sys.path.insert(0, str(HERE))
    from bash_nen import tim_bash   # #570: `bash` trần trên Windows có thể là bộ phóng WSL
    bash, chan_doan = tim_bash()
    bang(bash is not None, f"KHÔNG ĐO ĐƯỢC: không có bash dùng được ({chan_doan})")
    with tempfile.TemporaryDirectory(prefix="don_rac_wf_") as t:
        t = Path(t)
        (t / "bin").mkdir()
        (t / "bin" / "python3").write_bytes(b'#!/bin/sh\nprintf "%s\\n" "$*" >> "$NHAT_KY"\n')
        (t / "bin" / "python3").chmod(0o755)
        for gt, mong in (("true", True), ("false", False), ("", False)):
            nk = t / f"nk_{gt or 'rong'}"
            env = dict(os.environ, PATH=f"{t / 'bin'}{os.pathsep}{os.environ['PATH']}", NHAT_KY=str(nk), GH_TOKEN="tok-gia",
                       REPO=REPO, LAM_THAT=gt, TOI_DA=b["env"]["TOI_DA"], RUNNER_TEMP=str(t))
            r = subprocess.run([bash, "-c", b["run"]], cwd=t, env=env, capture_output=True, timeout=60)
            dong = nk.read_text(encoding="utf-8").splitlines() if nk.exists() else []
            bang(r.returncode == 0 and len(dong) == 2, f"LAM_THAT={gt!r}: rc={r.returncode} {r.stderr.decode()[-200:]} {dong}")
            co_ap = ["--ap-dung" in x.split() for x in dong]
            bang(co_ap == [mong, mong], f"LAM_THAT={gt!r}: --ap-dung {co_ap}, mong {mong}")
            bang(("--toi-da 100" in dong[0]) == mong and "--toi-da" not in dong[1], f"--toi-da sai: {dong}")
            bang(all("tok-gia" not in x for x in dong), "token lọt vào đối số (URL remote)")


@ca
def l03_ps1_tinh_va_mac_dinh_in():
    """H6: không `$Args`; Get-Content -Raw ép vào biến kiểu string kèm kiểm null; mặc định CHỈ IN (exit trước Register)."""
    s = MA["ps1"].read_text(encoding="utf-8")
    bang(not re.search(r"\$Args\b", s, re.I), "dùng biến tự động $Args")
    bang("[string]$NoiDung = Get-Content -Raw" in s and "$null -eq $NoiDung" in s, "Get-Content -Raw không ép kiểu/kiểm null")
    i_go, i_reg = s.find("if (-not $Go)"), s.find("Register-ScheduledTask")
    bang(0 <= i_go < i_reg and "exit 0" in s[i_go:i_reg], "Register-ScheduledTask có thể chạy khi thiếu -Go")
    bang("-StartWhenAvailable" in s and "-AtLogOn" in s and "-Daily" in s, "thiếu StartWhenAvailable/AtLogOn/Daily")
    bang("'--ap-dung'" in s and "'may'" in s, "lệnh không phải `may --ap-dung`")
    pw = shutil.which("pwsh")
    if pw:   # chạy THẬT chế độ in
        r = subprocess.run([pw, "-NoProfile", "-File", str(MA["ps1"]), "-Kho", str(ROOT), "-GocClone", "/tmp/a",
                            "-SaoLuu", "/tmp/s", "-Guong", "/tmp/g"], capture_output=True, timeout=120)
        o = r.stdout.decode("utf-8", "replace")
        bang(r.returncode == 0 and "CHE_DO: chi in" in o and "may --ap-dung" in o, f"pwsh rc={r.returncode}: {o[-300:]} {r.stderr.decode()[-200:]}")


@ca
def h9_cas_va_loi_khac():
    with kho() as k:
        k.nhanh("ops/c")
        k.gop("ops/c")
        cay = k.t / "cay_dua"
        g(k.t, "clone", "-q", "-b", "ops/c", k.mc, cay)
        k.env_them = {"DON_RAC_TEST_CAS": f"ops/c|{cay}"}
        _, d, _ = k.chay("nhanh", ap=True, rc_mong=4)
        m = k.muc(d, "nhanh", "ops/c")[0]
        bang(m["trang_thai"] == "loi" and m["ghi_chu"].startswith("cas") and k.con("ops/c"), f"{m}")


@ca
def h9b_loi_quyen_khong_phai_cas():
    with kho() as k:
        k.nhanh("ops/c")
        k.gop("ops/c")
        k.env_them = {"DON_RAC_TEST_PUSH_LOI": "1"}
        _, d, _ = k.chay("nhanh", ap=True, rc_mong=4)
        m = k.muc(d, "nhanh", "ops/c")[0]
        bang(m["trang_thai"] == "loi" and m["ghi_chu"].startswith("khac"), f"{m}")


# ------------------------------------------------------------------ pr

@ca
def p10_dong_pr_cu_cua_packet():
    with kho() as k:
        dung_land(k)
        _, d, _ = k.chay("pr", packet=7, land=11, ap=True, rc_mong=0, nhanh=["claude/wp7"])
        bang(k.st["pulls"]["12"]["state"] == "closed", "PR cũ của packet chưa đóng")
        bang(k.st["pulls"]["13"]["state"] == "open" and k.st["pulls"]["14"]["state"] == "open", "đóng nhầm fork/packet khác")
        bang(any("Thay bởi #11" in c["body"] for c in k.st["issues"]["12"]["comments"]), "thiếu comment")
        m = [x for x in d["muc"] if x["dich"] == "#12"]
        bang([(x["loai"], x["trang_thai"], x["sha"]) for x in m] == [("pr", "da_lam", k.st["pulls"]["12"]["head"]["sha"])] and m[0]["ghi_chu"].startswith("Thay bởi #11"), f"{d['muc']}")


@ca
def p11_lich_dong_pr_da_gop_va_fork():
    with kho() as k:
        s = k.nhanh("h")
        k.gop("h")
        k.pr(5, "h", s)
        k.pr(6, "h", s, fork=True)
        _, d, _ = k.chay("pr", ap=True, rc_mong=0)
        bang(k.st["pulls"]["5"]["state"] == "closed" and k.st["pulls"]["6"]["state"] == "open", f"{d['muc']}")
        bang(tt(d, "pr", "#6") == ("khong_do_duoc", None), f"{d['muc']}")


# ------------------------------------------------------------------ may

def tao_symlink(lien, dich):
    try:
        Path(lien).symlink_to(dich)
    except OSError as e:
        if getattr(e, "winerror", None) != 1314:     # 1314: tài khoản Windows không có quyền tạo symlink
            raise
        raise KhongDoDuoc("tài khoản này không có quyền tạo symlink") from None


def dat_gio(p, luc):
    if os.utime in os.supports_follow_symlinks:
        os.utime(p, (luc, luc), follow_symlinks=False)
    elif p.is_symlink():
        raise RuntimeError(f"nền này không đặt được giờ của symlink: {p}")
    else:
        os.utime(p, (luc, luc))


def dung_may(k, ten="c1", tu_nhanh="claude/wp7"):
    goc = k.t / "kho_chinh"
    if not goc.exists():
        g(k.t, "clone", "-q", k.mc, goc)
        (goc / "work").mkdir()
    c = goc / "work" / ten
    g(k.t, "clone", "-q", "-b", tu_nhanh, k.mc, c)
    cu = time.time() - 3 * 86400
    for p in c.rglob("*"):
        dat_gio(p, cu)
    dat_gio(c, cu)
    return goc, c


def lam_cu(thu):
    cu = time.time() - 3 * 86400
    for p in list(Path(thu).rglob("*")) + [Path(thu)]:
        dat_gio(p, cu)


def index_cua(c):
    """Byte của tệp index thật, kể cả index của worktree nằm ngoài cây."""
    return Path(c, g(c, "rev-parse", "--git-path", "index")).read_bytes()


def chay_may(k, goc, ap=False, packet=None, giu=None, rc_mong=0, cho_sap=False, chen=None, nhanh=("claude/wp7",)):
    them = ["--kho", goc, "--sao-luu", k.t / "sao_luu"]
    if giu is not None:
        them += ["--giu", giu]
    return k.chay("may", ap=ap, packet=packet, rc_mong=rc_mong, them=them, cho_sap=cho_sap, chen=chen, nhanh=nhanh if packet else ())


@ca
def m12_loc_theo_packet():
    with kho() as k:
        dung_packet(k)
        k.nhanh("claude/khac")
        goc, c7 = dung_may(k, "c7", "claude/wp7")
        _, ck = dung_may(k, "ck", "claude/khac")
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", c7) == ("se_lam", "D8.doi_ten") and tt(d, "thu_muc", ck) is None, f"{d['muc']}")


@ca
def m12c_chu_thu_muc_la_nhanh_dang_checkout():
    """S-02: worktree hay clone đang ở nhánh packet 8 không thành của packet 7 vì dùng chung ref hay trùng SHA."""
    with kho() as k:
        sha7, _ = dung_packet(k)
        g(k.w, "push", "-q", "origin", f"{sha7}:refs/heads/claude/wp8")
        goc, c8 = dung_may(k, "c8", "claude/wp8")
        _, roi = dung_may(k, "roi", "claude/wp7")
        g(roi, "checkout", "-q", "--detach")
        _, lan = dung_may(k, "lan", "claude/wp7")
        g(lan, "branch", "claude/wp8", "origin/claude/wp8")
        w7, w8 = k.t / "w7", k.t / "w8"
        for w, b in ((w7, "claude/wp7"), (w8, "claude/wp8")):
            g(goc, "worktree", "add", "-q", "-B", b, w, f"origin/{b}")
        for x in (roi, lan, w7, w8):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", w7) == ("se_lam", "D8.doi_ten"), f"bỏ sót worktree của packet 7: {d['muc']}")
        bang(all(tt(d, "thu_muc", x) is None for x in (c8, w8, roi)), f"nhận thư mục không rõ chủ: {d['muc']}")
        bang(tt(d, "thu_muc", lan) == ("giu", "D8.nhieu_packet"), f"clone lẫn nhánh: {d['muc']}")


@ca
def m12d_clone_con_worktree_lien_ket():
    """S-03 (#1977): gỡ clone là mất gitdir (index, HEAD) của worktree liên kết ⇒ giữ khi còn đúng một liên kết, kể cả liên kết đã mất thư mục."""
    with kho() as k:
        dung_packet(k)
        goc, c7 = dung_may(k, "c7", "claude/wp7")
        _, mat = dung_may(k, "mat", "claude/wp7")
        _, don = dung_may(k, "worktree don", "claude/wp7")
        lien = goc / "work" / "lien"
        g(c7, "worktree", "add", "-q", "--detach", lien, "origin/master")
        g(mat, "worktree", "add", "-q", "--detach", k.t / "ngoai", "origin/master")
        shutil.rmtree(k.t / "ngoai")
        for x in (c7, mat, don, lien):
            lam_cu(x)
        for packet in (7, None):
            _, d, _ = chay_may(k, goc, packet=packet)
            bang(all(tt(d, "thu_muc", x) == ("giu", "D8.worktree") for x in (c7, mat)), f"packet={packet}: {d['muc']}")
            bang(tt(d, "thu_muc", don) == ("se_lam", "D8.doi_ten"), f"giữ oan clone đơn, packet={packet}: {d['muc']}")
            bang(tt(d, "thu_muc", lien) == (None if packet else ("giu", "D8.worktree")), f"worktree của clone khác: {d['muc']}")


@ca
def m12e_head_roi_khong_hay_mot_dau_nhanh():
    """B2: HEAD rời ở SHA không nhánh máy chủ nào có đầu ở đó thì không của ai; đúng một nhánh, của packet 7, thì nhận."""
    with kho() as k:
        dung_packet(k)
        goc, khong = dung_may(k, "khong", "claude/wp7")
        _, mot = dung_may(k, "mot", "claude/wp7")
        g(khong, "checkout", "-q", "--detach", "origin/master~1")
        g(mot, "checkout", "-q", "--detach")
        bang(g(khong, "rev-parse", "HEAD") not in g(k.mc, "for-each-ref", "--format=%(objectname)", "refs/heads").split(), "fixture sai")
        for x in (khong, mot):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", khong) is None, f"nhận HEAD rời không thuộc nhánh nào: {d['muc']}")
        bang(tt(d, "thu_muc", mot) == ("se_lam", "D8.doi_ten"), f"{d['muc']}")


@ca
def m12f_git_loi_khong_phai_head_roi():
    """B5: `symbolic-ref` lỗi (rc khác 0 và 1) thì dừng mã 3, không coi là HEAD rời rồi so SHA."""
    with kho() as k:
        dung_packet(k)
        goc, _ = dung_may(k, "c7", "claude/wp7")
        chen = "goc_git = m.git\nm.git = lambda *a, **kw: (128, b'', b'x') if 'symbolic-ref' in a else goc_git(*a, **kw)"
        _, d, e = chay_may(k, goc, packet=7, rc_mong=3, chen=chen)
        bang(d is None and "không đọc được HEAD" in e, f"{e[-200:]}")


@ca
def m12g_thu_tu_ma_giu():
    """B5: một clone dính nhiều chốt thì ghi đúng một mục, theo thứ tự D8.app, D8.giu, D8.worktree, D8.nhieu_packet."""
    with kho() as k:
        dung_packet(k)
        goc, c = dung_may(k, "c", "claude/wp7")
        _, lan = dung_may(k, "lan", "claude/wp7")
        for x in (c, lan):
            g(x, "branch", "claude/wp8", "origin/claude/wp7")
        g(c, "worktree", "add", "-q", "--detach", k.t / "ngoai", "origin/master")
        for x in (c, lan):
            lam_cu(x)
        giu = k.t / "giu.txt"
        giu.write_bytes(f"{c}\n{lan}\n".encode())
        for g_, mc, ml in ((None, "D8.worktree", "D8.nhieu_packet"), (giu, "D8.giu", "D8.giu")):
            _, d, _ = chay_may(k, goc, packet=7, giu=g_)
            bang([m["ma"] for m in k.muc(d, "thu_muc", str(c))] == [mc] and [m["ma"] for m in k.muc(d, "thu_muc", str(lan))] == [ml], f"{d['muc']}")
        app = goc / "work/.claude/worktrees"
        app.mkdir(parents=True)
        g(k.t, "clone", "-q", "-b", "claude/wp7", k.mc, app / "a")
        g(app / "a", "branch", "claude/wp8", "origin/claude/wp7")
        g(app / "a", "worktree", "add", "-q", "--detach", k.t / "ngoai2", "origin/master")
        giu.write_bytes(f"{app / 'a'}\n".encode())
        _, d, _ = k.chay("may", packet=7, rc_mong=0, nhanh=["claude/wp7"], them=["--kho", goc, "--sao-luu", k.t / "sao_luu", "--goc-clone", app, "--giu", giu])
        bang([m["ma"] for m in k.muc(d, "thu_muc", str(app / "a"))] == ["D8.app"], f"{d['muc']}")
        _, d, _ = chay_may(k, goc)
        bang(tt(d, "thu_muc", lan) != ("giu", "D8.nhieu_packet"), f"chốt lẫn nhánh áp cả khi không --packet: {d['muc']}")


@ca
def m12h_nhanh_mac_dinh_khong_phai_lan_nhanh():
    """B4: clone của packet 7 có thêm nhánh mặc định, và worktree ở kho có nhánh packet 8, đều không phải clone lẫn nhánh."""
    with kho() as k:
        dung_packet(k)
        goc, c = dung_may(k, "c", "claude/wp7")
        g(c, "branch", "master", "origin/master")
        w = k.t / "w7"
        g(goc, "branch", "claude/wp8", "origin/claude/wp7")
        g(goc, "worktree", "add", "-q", "-B", "claude/wp7", w, "origin/claude/wp7")
        for x in (c, w):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", c) == ("se_lam", "D8.doi_ten") and tt(d, "thu_muc", w) == ("se_lam", "D8.doi_ten"), f"{d['muc']}")


@ca
def m12i_ten_nhanh_giu_nguyen_byte():
    """B1, B4: `claude/wp7` + U+00A0 là nhánh khác `claude/wp7`; tag trùng tên không làm đổi tên nhánh đang checkout."""
    with kho() as k:
        dung_packet(k)
        la = "claude/wp7\u00a0"
        goc, dung = dung_may(k, "dung", "claude/wp7")
        g(dung, "tag", "claude/wp7", "origin/claude/wp7")
        _, lan = dung_may(k, "lan", "claude/wp7")
        g(lan, "branch", la, "origin/claude/wp7")
        _, khac = dung_may(k, "khac", "claude/wp7")
        g(khac, "checkout", "-q", "-b", la)
        w = k.t / "w_la"
        g(goc, "worktree", "add", "-q", "-b", la, w, "origin/claude/wp7")
        for x in (dung, lan, khac, w):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", khac) is None and tt(d, "thu_muc", w) is None, f"nhận nhánh khác tên: {d['muc']}")
        bang(tt(d, "thu_muc", lan) == ("giu", "D8.nhieu_packet"), f"{d['muc']}")
        bang(tt(d, "thu_muc", dung) == ("se_lam", "D8.doi_ten"), f"tag trùng tên làm bỏ sót: {d['muc']}")


@ca
def m12j_ten_nhanh_mat_byte_thi_khong_nhan():
    """B1, B4: nhánh ở clone có byte FF đọc ra trùng tên nhánh U+FFFD của N trên máy chủ thì không coi là của N."""
    with kho() as k:
        dung_packet(k)
        goc, khac = dung_may(k, "khac", "claude/wp7")
        g(khac, "push", "-q", "origin", "origin/ops/wp7-lease:refs/heads/claude/wp7\ufffd")
        g(khac, "checkout", "-q", "-b", "claude/wp7\udcff")              # `\udcff`: byte FF
        _, lan = dung_may(k, "lan", "claude/wp7")
        g(lan, "branch", "claude/wp7\udcff")
        for x in (khac, lan):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7, nhanh=("claude/wp7", "claude/wp7\ufffd"))
        bang(tt(d, "thu_muc", khac) is None and tt(d, "thu_muc", lan) == ("giu", "D8.nhieu_packet"), f"{d['muc']}")


@ca
def m12k_nhanh_mac_dinh_mat_byte():
    """B4: tên nhánh mặc định có U+FFFD thì ngoại lệ của nó không che nhánh có byte FF ở clone."""
    with kho() as k:
        dung_packet(k)
        g(k.mc, "branch", "-m", "master", "main\ufffd")
        g(k.mc, "symbolic-ref", "HEAD", "refs/heads/main\ufffd")
        k.st["default_branch"] = "main\ufffd"
        k.luu()
        goc, c = dung_may(k, "c", "claude/wp7")
        g(c, "branch", "main\udcff")
        lam_cu(c)
        _, d, _ = chay_may(k, goc, packet=7)
        bang(tt(d, "thu_muc", c) == ("giu", "D8.nhieu_packet"), f"{d['muc']}")


@ca
def m12l_head_ngoai_refs_heads():
    """B1: HEAD trỏ `refs/tags/abc` không phải đang ở nhánh `refs/tags/abc` của N (ref đầy đủ `refs/heads/refs/tags/abc`)."""
    with kho() as k:
        dung_packet(k)
        g(k.mc, "update-ref", "refs/heads/refs/tags/abc", "refs/heads/ops/wp7-lease")
        goc, c = dung_may(k, "c", "claude/wp7")
        _, dung = dung_may(k, "dung", "refs/tags/abc")
        g(c, "tag", "abc", "origin/ops/wp7-lease")
        g(c, "checkout", "-q", "--detach", "abc")
        g(c, "branch", "-D", "claude/wp7")
        g(c, "symbolic-ref", "HEAD", "refs/tags/abc")
        for x in (c, dung):
            lam_cu(x)
        _, d, _ = chay_may(k, goc, packet=7, nhanh=("claude/wp7", "refs/tags/abc"))
        bang(tt(d, "thu_muc", c) is None and tt(d, "thu_muc", dung) == ("se_lam", "D8.doi_ten"), f"{d['muc']}")


@ca
def m12b_symlink_ra_ngoai():
    with kho() as k:
        k.nhanh("x")
        k.gop("x")
        ngoai = k.t / "ngoai_quy"
        g(k.t, "clone", "-q", "-b", "x", k.mc, ngoai)
        lam_cu(ngoai)
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        (goc / "work").mkdir()
        tao_symlink(goc / "work/lien", ngoai)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(ngoai.exists() and (ngoai / "f_x").exists(), f"gỡ đích symlink ngoài gốc: {d['muc']}")
        bang(tt(d, "thu_muc", goc / "work/lien") == ("giu", "D8.symlink"), f"{d['muc']}")


@ca
def m13_app_moi_ten():
    with kho() as k:
        k.nhanh("x")
        k.gop("x")
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        wt = goc / ".claude/worktrees/agent-x"
        g(goc, "worktree", "add", "-q", "--detach", wt, "origin/x")
        lam_cu(wt)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", wt.resolve()) == ("giu", "D8.app") and wt.exists(), f"{d['muc']}")


@ca
def m13b_giu_hong_giu_tat_ca():
    with kho() as k:
        k.nhanh("x")
        goc, c = dung_may(k, "c1", "x")
        _, d, _ = chay_may(k, goc, ap=True, giu=k.t / "khong_co.txt")
        bang(tt(d, "thu_muc", c) == ("khong_do_duoc", "D8.giu") and c.exists(), f"{d['muc']}")


@ca
def m13c_neo_chi_cuc_bo():
    with kho() as k:
        k.nhanh("x")
        goc, c = dung_may(k, "c1", "x")
        g(c, "commit", "-q", "--allow-empty", "-m", "chi o day")
        g(c, "tag", "cuc-bo")
        g(c, "reset", "-q", "--hard", "origin/x")
        lam_cu(c)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", c) == ("giu", "D8.neo") and c.exists(), f"tag cục bộ: {d['muc']}")


@ca
def m13d_neo_stash():
    with kho() as k:
        k.nhanh("x")
        goc, c = dung_may(k, "c1", "x")
        (c / "f_x").write_text("doi\n")
        g(c, "stash", "-q")
        lam_cu(c)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", c) == ("giu", "D8.neo") and c.exists(), f"stash: {d['muc']}")


def _cham_2162(k, goc, c, dung, nhan="", ap=True):
    """Chấm theo KẾT CỤC: `dung` là (rc, chữ trong lời dừng). Lượt chạy hết là chốt hỏng; dừng vì lý do khác là lỗi vô can: ca vẫn đỏ mà không đột
    biến nào được tính là giết."""
    rc, _, e = chay_may(k, goc, ap=ap, rc_mong=None)
    bang(rc != 0, f"{nhan}: lượt không dừng")
    if rc != dung[0] or dung[1] not in e:
        raise RuntimeError(f"lỗi vô can {nhan}: rc={rc} {e[-300:]}")
    bang(c.exists(), f"{nhan}: mất thư mục")


def _dung_2162(k, rieng=True):
    """Hai clone đã đủ hạn chờ xoá (#2165): c1 (có commit riêng), c2 không có gì riêng. Đối chứng: khi chưa có commit riêng, chạy khô cho c1 qua mọi chốt."""
    k.nhanh("x")
    goc, c = dung_may(k, f"c1{DUOI_CU}", "x")
    rc, d, e = chay_may(k, goc, rc_mong=None)
    if rc or tt(d, "thu_muc", c) != ("se_lam", None):
        raise RuntimeError(f"lỗi vô can: clone chưa có gì riêng đã không qua chốt {e[-200:]}")
    if rieng:
        g(c, "commit", "-q", "--allow-empty", "-m", "rieng"), lam_cu(c)
    return goc, c, dung_may(k, f"c2{DUOI_CU}", "x")[1]


@ca
def r2162a_bien_moi_truong_doi_kho():
    with kho() as k:
        k.nhanh("x")
        goc, _ = dung_may(k, "c1", "x")
        g(k.t, "clone", "-q", k.mc, k.t / "sach"), g(k.t / "sach", "checkout", "-q", "--detach", "origin/x")
        k.env_them = {"GIT_EDITOR": "true", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "a.b", "GIT_CONFIG_VALUE_0": "c"}
        rc, _, e = chay_may(k, goc, rc_mong=None)
        bang(rc == 0, f"dừng vì biến không đổi kho: {e[-200:]}")
        s, loi = str(k.t / "sach" / ".git"), []         # gương nay đã dựng lành: dưới đột biến bỏ K1, hai biến cuối chạy hết lượt
        for env in ({"GIT_DIR": s}, {"GIT_DIR": s, "GIT_WORK_TREE": str(k.t / "sach")}, {"GIT_INDEX_FILE": s + "/index"}, {"GIT_NAMESPACE": "x"}):
            k.env_them = env
            rc, _, e = chay_may(k, goc, rc_mong=None)
            bang(rc != 0, f"{[*env]}: lượt không dừng")
            loi.append((next(iter(env)), rc, e))
        for ten, rc, e in loi:          # chấm sau: bỏ K1 thì chốt gương vẫn chặn hộ `GIT_DIR` bằng rc 3
            bang(rc == 2 and ten in e, f"{ten}: rc={rc}, lời dừng phải nêu tên biến: {e[-200:]}")


@ca
def r2162b_guong_khong_phai_cua_no():
    """Gương hỏng nằm trong một kho khác, hay chứa `.git` của kho khác: dừng trước khi fetch, kho kia nguyên vẹn. Kiểu `hong` thì chốt ref của gương
    cũng chặn được, nên câu chữ chấm sau cả ba kiểu và chấm lỏng: có nêu gương và cách dựng lại."""
    loi = []
    for kieu in ("hong", "thu_muc", "tep"):
        with kho() as k:
            k.nhanh("x")
            g(k.t, "init", "-q"), g(k.t, "commit", "-q", "--allow-empty", "-m", "ngoai"), g(k.t, "branch", "-q", "cua_toi"), g(k.t, "checkout", "-q", "--detach")
            k.chay("nhanh", rc_mong=0)
            gu, kia = k.t / "guong", k.t
            if kieu == "hong":
                (gu / "HEAD").unlink()
            else:
                kia = gu / ".git" if kieu == "thu_muc" else k.t / "khac.git"
                g(k.t, "init", "-q", "--bare", kia)
                if kieu == "tep":
                    (gu / ".git").write_text(f"gitdir: {kia}\n", encoding="utf-8")
            truoc = g(kia, "for-each-ref")
            rc, _, e = k.chay("nhanh", rc_mong=None)
            bang(g(kia, "for-each-ref") == truoc, f"{kieu}: fetch của gương ghi vào kho khác")
            bang(rc == 3, f"{kieu}: không dừng, rc={rc}")
            loi.append((kieu, str(gu), e))
    for kieu, gu, e in loi:
        bang(gu in e and re.search("xoá|xóa|dựng|tạo", e, re.I), f"{kieu}: lời dừng phải nêu gương và cách dựng lại: {e[-200:]}")


@ca
def r2162c_guong_co_thu_la():
    for kieu in ("ref_du", "ref_goc_tags", "head_roi", "replace", "grafts"):
        with kho() as k:
            goc, c, _ = _dung_2162(k)
            gu, p, m = k.t / "guong", g(c, "rev-parse", "HEAD"), g(k.mc, "rev-parse", "master")
            g(gu, "fetch", "-q", c, "HEAD:refs/remotes/may/x")
            if kieu == "ref_goc_tags":
                (gu / "refs" / "tags").rmdir(), (gu / "refs" / "tags").write_text(p + "\n")
            elif kieu == "head_roi":
                g(gu, "update-ref", "--no-deref", "HEAD", p)
            elif kieu == "replace":
                g(gu, "replace", "--graft", m, p)
            elif kieu == "grafts":
                (gu / "info").mkdir(exist_ok=True), (gu / "info" / "grafts").write_text(f"{m} {p}\n", encoding="utf-8")
            if kieu != "ref_du":
                g(gu, "update-ref", "-d", "refs/remotes/may/x")
            _cham_2162(k, goc, c, dung=(3, "không phải của máy chủ"), nhan=kieu)


@ca
def r2162d_git_doc_dung_thu_muc():
    """`.git` của c1 hỏng nên git leo lên kho chính, mà `core.worktree` của kho chính trỏ đúng c1: chốt gốc cây của mã cũ không thấy."""
    with kho() as k:
        goc, c, c2 = _dung_2162(k)
        (c / ".git" / "HEAD").unlink(), g(goc, "config", "core.worktree", c), lam_cu(c)
        for ap in (False, True):
            _cham_2162(k, goc, c, dung=(3, "không đọc đúng kho"), ap=ap)
        bang(c2.exists(), "lượt đã dừng mà thư mục sau vẫn bị xoá")


@ca
def r2162e_doi_tuong_khong_phai_commit():
    for ds in ([("-am", "x", "t", "origin/x")], [("-am", "x", "i", "origin/x"), ("-am", "x", "o", "i"), ("-d", "i")]):
        with kho() as k:
            g(k.mc, "tag", "-am", "x", "chung", "master")
            goc, c, c2 = _dung_2162(k, rieng=False)          # tag có chú thích của máy chủ không làm dừng: đối chứng
            for lenh in ds:
                g(c, "tag", *lenh)
            lam_cu(c)
            _cham_2162(k, goc, c, dung=(3, "chỉ có ở máy"), nhan=f"{ds}")
            bang(c2.exists(), f"{ds}: lượt đã dừng mà thư mục sau vẫn bị gỡ")


@ca
def r2162f_ref_rieng_cua_worktree():
    for ref in ("refs/worktree/a", "refs/bisect/bad", "refs/rewritten/a"):
        with kho() as k:
            goc, _, c2 = _dung_2162(k, rieng=False)
            w = k.t / f"wt1{DUOI_CU}"
            g(goc, "worktree", "add", "-q", "--detach", w, "origin/x")
            g(w, "update-ref", ref, g(w, "commit-tree", "-p", "HEAD", "-m", "chi o day", "HEAD^{tree}")), lam_cu(w)
            _cham_2162(k, goc, w, dung=(3, "chỉ có ở máy"), nhan=ref)
            bang(c2.exists(), f"{ref}: lượt đã dừng mà thư mục sau vẫn bị gỡ")


@ca
def r2162g_nhanh_cuc_bo_hoi_ca_guong():
    """`sai`: origin/master cục bộ trỏ commit máy chủ không có, nên git tưởng `rieng` đã gộp. `che`: nhánh cục bộ TÊN `origin/master` che ref theo dõi; mã cũ
    xoá nó trước rồi giữ `zzz`, nên giữ nó mà đi tiếp thì lại xoá thêm `zzz`."""
    for kieu in ("khong", "che", "sai"):          # `che` trước: đó là kiểu mà giữ rồi đi tiếp thì xoá nhầm
        with kho() as k:
            k.nhanh("cu"), k.gop("cu")
            p, goc, giu = k.nhanh("rieng"), k.t / "kho_chinh", "rieng"
            g(k.t, "clone", "-q", k.mc, goc), g(goc, "branch", "-q", "cu", "origin/cu")
            la = g(goc, "commit-tree", "-p", "origin/master", "-p", p, "-m", "sai", "HEAD^{tree}")
            if kieu == "sai":
                g(goc, "branch", "-q", "rieng", "origin/rieng"), g(goc, "update-ref", "refs/remotes/origin/master", la)
            elif kieu == "che":
                giu = "zzz"
                g(goc, "branch", "-q", "zzz", "origin/cu"), g(goc, "branch", "-q", "-D", "cu"), g(goc, "update-ref", "refs/remotes/origin/master", g(goc, "rev-list", "--max-parents=0", "HEAD"))
                g(goc, "branch", "-q", "origin/master", la)
            rc, d, e = chay_may(k, goc, ap=True, rc_mong=None)
            con = g(goc, "for-each-ref", "refs/heads/cu", f"refs/heads/{giu}")
            if kieu == "khong":
                if rc or con:
                    raise RuntimeError(f"lỗi vô can: đối chứng rc={rc} {con} {e[-300:]}")
                continue
            bang(rc != 0, f"{kieu}: lượt không dừng")
            if rc != 3 or "không nằm trong master của máy chủ" not in e:
                raise RuntimeError(f"lỗi vô can {kieu}: rc={rc} {e[-300:]}")
            bang(f"refs/heads/{giu}" in con, f"{kieu}: đã xoá {giu}")


@ca
def r2162i_ma_cu_dung_thi_van_dung():
    """Thư mục làm mã cũ dừng cả lượt (rc 3) thì nay vẫn dừng: c2, nhánh cục bộ đã gộp và sao lưu quá hạn đều còn."""
    for kieu in ("khong", "tag_tro_cay", "gitfile_hong", "bare"):
        with kho() as k:
            k.nhanh("cu"), k.gop("cu")
            goc, _, c2 = _dung_2162(k, rieng=False)
            c = dung_may(k, "c0", "x")[1]                     # lượt đầu: chỉ đổi tên
            g(goc, "branch", "-q", "cu", "origin/cu")
            sl = k.t / "sao_luu" / "20200101T000000Z-0123abcd"
            (sl / "x").mkdir(parents=True), (sl / "x" / "manifest.json").write_text("{}")
            if kieu == "tag_tro_cay":
                g(c, "tag", "-am", "x", "t", "HEAD^{tree}")
            elif kieu == "gitfile_hong":
                (c / ".git").rename(k.t / "git_cu"), (c / ".git").write_text("gitdir: /khong/co\n", encoding="utf-8")
            elif kieu == "bare":
                g(c, "config", "core.bare", "true")
            lam_cu(c)
            rc, _, e = chay_may(k, goc, ap=True, rc_mong=None)
            con = [c.exists(), c2.exists(), bool(g(goc, "for-each-ref", "refs/heads/cu")), sl.exists()]
            if kieu == "khong":
                if rc or any(con):
                    raise RuntimeError(f"lỗi vô can: đối chứng không dọn hết rc={rc} {con} {e[-200:]}")
            else:
                bang(rc == 3 and all(con), f"{kieu}: rc={rc}, còn {con}")


@ca
def r2162h_kho_chinh_hong():
    """`--kho` hỏng, nằm trong một kho khác: dừng, không xoá nhánh của kho chứa nó."""
    with kho() as k:
        k.nhanh("cu"), k.gop("cu")
        ngoai = k.t / "ngoai"
        g(k.t, "clone", "-q", k.mc, ngoai), g(ngoai, "branch", "-q", "cu", "origin/cu")
        goc = ngoai / "kho"
        g(k.t, "clone", "-q", k.mc, goc), (goc / ".git" / "HEAD").unlink()
        rc, _, e = chay_may(k, goc, ap=True, rc_mong=None)
        bang(g(ngoai, "for-each-ref", "refs/heads/cu"), "xoá nhánh của kho chứa --kho")
        bang(rc == 3 and str(goc) in e, f"phải dừng và nêu --kho, rc={rc}: {e[-200:]}")


def _dung_1997(k, hong="b1"):
    """Theo thứ tự xét: a0 đủ hạn xoá · `hong` là kho không có commit (HEAD không đọc được) · c1 đủ điều kiện đổi tên · d0 đủ hạn xoá ·
    t0 là thư mục thường của Issue đã đóng; thêm nhánh cục bộ đã gộp và gói sao lưu quá hạn. Phép hỏi trả còn hay không của
    [a0, d0, t0, nhánh, gói sao lưu]."""
    k.nhanh("cu"), k.gop("cu"), k.nhanh("x")
    goc, c1 = dung_may(k, "c1", "x")
    a0, d0 = (dung_may(k, f"{t}{DUOI_CU}", "x")[1] for t in ("a0", "d0"))
    g(goc, "branch", "-q", "cu", "origin/cu")
    h, t0 = goc / "work" / hong, goc / "work" / "t0"
    g(k.t, "init", "-q", h), lam_cu(h)
    t0.mkdir(), (t0 / ".don-rac.json").write_text('{"packet_issue": 5}'), lam_cu(t0)
    k.st["issues"]["5"] = {"state": "closed", "body": "", "comments": []}
    k.luu()
    sl = k.t / "sao_luu" / "20200101T000000Z-0123abcd"
    (sl / "x").mkdir(parents=True), (sl / "x" / "manifest.json").write_text("{}")
    return goc, c1, h, lambda: [a0.exists(), d0.exists(), t0.exists(), bool(g(goc, "for-each-ref", "refs/heads/cu")), sl.exists()]


@ca
def r1997a_gap_thu_muc_hong_thi_chi_doi_ten():
    """Từ thư mục hỏng trở đi: clone vẫn được đổi tên, không thứ gì bị xoá, có biên nhận, mã 3. Trước nó thì như thường."""
    for ap in (False, True):
        with kho() as k:
            goc, c1, h, con = _dung_1997(k)
            rc, d, e = chay_may(k, goc, ap=ap, rc_mong=None)
            bang(con() == [not ap, True, True, True, True], f"ap={ap}: còn {con()}")
            bang(rc == 3 and str(h) in e, f"ap={ap}: rc={rc}, lời dừng phải nêu thư mục hỏng: {e[-200:]}")
            bang(d is not None and tt(d, "thu_muc", h) == ("khong_do_duoc", "D8.doc_loi") and h.exists(), f"ap={ap}: {d}")
            bang(tt(d, "thu_muc", c1) == ("da_lam" if ap else "se_lam", "D8.doi_ten") and c1.exists() != ap, f"ap={ap}: c1 {d['muc']}")
            for t in (f"d0{DUOI_CU}", "t0"):
                bang(tt(d, "thu_muc", goc / "work" / t) == ("giu", "D8.doc_loi"), f"ap={ap}: {t} {d['muc']}")
            bang("dung" in d and d["dung"]["ma"] == 3 and str(h) in d["dung"]["ly_do"], f"ap={ap}: {d.get('dung')}")


@ca
def r1997c_dung_giua_chung_van_co_bien_nhan():
    """Sau khi đã đổi tên hay xoá mà lượt dừng, bằng `Dung` hay bằng lỗi lạ, thì biên nhận vẫn được ghi, trước mọi dòng ở stderr.
    Biên nhận ra stdout thì đứng trước dòng dừng; stderr bị đóng thì stdout chỉ có JSON."""
    ra_stdout = ("pt = m.phan_tich\ndef f(v):\n    a = pt(v)\n    a.bien_nhan = None\n    return a\nm.phan_tich = f\n"
                 "sys.stdout = open({0!r}, 'a', encoding='utf-8')\n")
    luong = {"dung": "", "la": "", "stdout_gop": ra_stdout + "sys.stderr = open({0!r}, 'a', encoding='utf-8', buffering=1)\n",
             "stderr_dong": ra_stdout + "sys.stderr = None\n",
             "stderr_hong": "class E:\n    def write(s, x): raise OSError('err')\n    def flush(s): pass\nsys.stderr = E()\n"}
    for kieu, chen in luong.items():
        with kho() as k:
            goc, c1, h, con = _dung_1997(k)
            shutil.rmtree(h)
            ra, loi = k.t / "stdout.txt", "m.Dung(3, 'gia')" if kieu in ("dung", "stdout_gop") else "ValueError('gia')"
            rc, d, e = chay_may(k, goc, ap=True, rc_mong=None, cho_sap=kieu in ("la", "stderr_hong"),
                                chen=(chen.format(str(ra)) if "{0" in chen else chen) + f"def g(*a): raise {loi}\nm.xu_ly_sao_luu_cu = g")
            if kieu in ("stdout_gop", "stderr_dong"):
                chu = ra.read_text(encoding="utf-8")
                bang(d is None and chu.startswith("{"), f"{kieu}: biên nhận phải đứng đầu stdout: {chu[:80]}")
                d, het = json.JSONDecoder().raw_decode(chu)
                bang(chu[het:].strip() == ("DỪNG [3]: gia" if kieu == "stdout_gop" else ""), f"{kieu}: sau JSON còn {chu[het:][:200]}")
            bang(d is not None and "dung" in d and d["dung"]["ma"] == 3 and "gia" in d["dung"]["ly_do"], f"{kieu}: {d}")
            bang(rc == 3 or kieu == "stderr_hong" and rc, f"{kieu}: rc={rc} {e[-200:]}")
            bang(tt(d, "thu_muc", c1) == ("da_lam", "D8.doi_ten") and not c1.exists() and len(d["muc"]) >= 4, f"{kieu}: {d['muc']}")


@ca
def m13e_tuoi_24_gio():
    with kho() as k:
        k.nhanh("x")
        goc, c = dung_may(k, "c1", "x")
        (c / "moi").write_text("moi\n")
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", c) == ("giu", "D8.tuoi") and c.exists(), f"{d['muc']}")


@ca
def m13f_lon_gom_bi_bo_qua():
    with kho() as k:
        k.nhanh("x", tep={".gitignore": "node_modules/\n"})
        goc, c = dung_may(k, "c1", "x")
        (c / "node_modules").mkdir()
        with open(c / "node_modules/to.bin", "wb") as f:
            f.truncate(31 * 1024 * 1024)
        lam_cu(c)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", c) == ("chuyen_lich", "D8.lon") and c.exists(), f"{d['muc']}")


# Ghi lỗi mà `shutil.rmtree` ném, đọc thẳng từ ngoại lệ ngay lúc ấy (wp2187): tệp vướng có phải tệp chỉ đọc trong `.git/objects` của clone.
GHI_LOI_GO = """import os, stat
goc_rmtree = m.shutil.rmtree
def rmtree_ghi(p, *a, **kw):
    try:
        return goc_rmtree(p, *a, **kw)
    except OSError as e:
        noi = "chỗ khác"
        try:
            trong = os.path.normcase(os.path.join(os.path.realpath(p, strict=True), ".git", "objects")) + os.sep
            st = os.lstat(e.filename)
            if os.path.normcase(os.path.realpath(e.filename, strict=True)).startswith(trong) and stat.S_ISREG(st.st_mode) and not st.st_mode & stat.S_IWRITE:
                noi = "tệp chỉ đọc trong .git/objects"
        except (OSError, TypeError):
            pass
        open({tep!r}, "w", encoding="utf-8").write(f"winerror={{getattr(e, 'winerror', None)}}, vướng {{noi}}")
        raise
m.shutil.rmtree = rmtree_ghi
"""


@ca
def m14_sao_luu_phuc_hoi_du():
    with kho() as k:
        k.nhanh("x", tep={"giu.txt": "1\n", "xoa.txt": "2\n", ".gitignore": ".env\n", "nhi.bin": "0"})
        goc, c = dung_may(k, f"c1{DUOI_CU}", "x")
        (c / "xoa.txt").unlink()
        (c / "nhi.bin").write_bytes(bytes(range(256)))
        (c / ".env").write_text("BI_MAT=1\n")
        (c / "moi.txt").write_text("moi\n")
        anh = {p.relative_to(c).as_posix(): p.read_bytes() for p in c.rglob("*") if p.is_file() and ".git" not in p.relative_to(c).parts}
        lam_cu(c)
        rc, d, loi = chay_may(k, goc, ap=True, rc_mong=None, chen=GHI_LOI_GO.format(tep=str(k.t / "loi_go")))
        bang(d is not None, f"rc={rc}, không có biên nhận: {loi[-300:]}")
        muc = k.muc(d, "thu_muc", str(c))
        bang(len(muc) == 1 and muc[0]["ban_va"], f"rc={rc}: {muc} {loi[-300:]}")
        m = muc[0]
        bv = Path(m["ban_va"]) / c.name
        with tempfile.TemporaryDirectory() as tam:
            tam = Path(tam)
            g(k.t, "clone", "-q", "-b", "x", k.mc, tam / "r")
            r = tam / "r"
            if (bv / "diff.patch").stat().st_size:
                g(r, "apply", "--binary", bv / "diff.patch")
            with tarfile.open(bv / "untracked.tar.gz") as t:
                t.extractall(r)
            moi = {p.relative_to(r).as_posix(): p.read_bytes() for p in r.rglob("*") if p.is_file() and ".git" not in p.relative_to(r).parts}
        bang(moi == anh, f"phục hồi lệch: {sorted(set(moi) ^ set(anh))}")
        bang(sorted(json.loads((bv / "manifest.json").read_text())) ==
             sorted(["diff.patch", "status.txt", "untracked.lst", "untracked.tar.gz"]), "manifest thiếu")
        go = (k.t / "loi_go").read_text(encoding="utf-8") if (k.t / "loi_go").exists() else "không rõ vướng gì"
        bang(rc == 0 and m["trang_thai"] == "da_lam" and not c.exists(), f"sao lưu đủ nhưng không gỡ được, rc={rc}, {go}: {m}")


@ca
def m14b_sao_luu_trong_dich():
    with kho() as k:
        k.nhanh("x")
        goc, c = dung_may(k, "c1", "x")
        r = k.chay("may", ap=True, rc_mong=2, them=["--kho", goc, "--sao-luu", c / "sl"])
        bang(c.exists(), f"{r}")


@ca
def m14c_doc_lai_lech_thi_giu():
    with kho() as k:
        k.nhanh("x", tep={".gitattributes": "giu.txt export-ignore\n", "giu.txt": "1\n"})
        goc, c = dung_may(k, f"c1{DUOI_CU}", "x")
        (c / "moi.txt").write_text("moi\n")
        lam_cu(c)
        _, d, _ = chay_may(k, goc, ap=True, rc_mong=4)
        bang(tt(d, "thu_muc", c)[0] == "loi" and c.exists(), f"{d['muc']}")


@ca
def m14d_go_clone_xoa_dung_ten_dang_chan():
    spec = importlib.util.spec_from_file_location("don_rac_w", MA["don_rac"])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    la_nt = os.name == "nt" and os.sep == "\\"
    if la_nt:
        import _winapi
    rmtree_that, xoa_that, lstat_that, doc = shutil.rmtree, m.xoa_chi_doc, os.lstat, lambda p: not os.lstat(p).st_mode & stat.S_IWRITE
    ro = lambda p, nd="1": (p.parent.mkdir(parents=True, exist_ok=True), p.write_text(nd, encoding="utf-8"), p.chmod(0o444), p)[-1]
    def rmtree_windows(p):
        for d, ds, ts in os.walk(p, topdown=False):
            for x in (os.path.join(d, t) for t in ts + [y for y in ds if os.path.islink(os.path.join(d, y))]):
                doc(x) and (_ for _ in ()).throw(PermissionError(13, "Access is denied", x)); os.unlink(x)
            os.rmdir(d)
    def thu(c, rmtree_fn, he="nt", xoa_fn=None, canh_xoa=True):
        da_xoa = []
        xoa_gia = xoa_fn or (lambda tep: (da_xoa.append(tep), (xoa_that if la_nt else os.unlink)(tep)))
        with mock.patch.object(shutil, "rmtree", rmtree_fn), (contextlib.nullcontext() if la_nt and he == "nt" else mock.patch.object(m.os, "name", he)), (contextlib.nullcontext() if la_nt and not canh_xoa and xoa_fn is None else mock.patch.object(m, "xoa_chi_doc", xoa_gia)):
            try: m.go_clone(c); return None, da_xoa
            except Exception as e: return e, da_xoa
    with tempfile.TemporaryDirectory(prefix="don_rac_m14d_") as tam:
        t, goi, ds_tep = Path(tam).resolve(), [], (".git/objects/ab/y", ".git/objects/pack/z", ".git/modules/s/objects/ab/t", "theo_doi")
        c = t / "c1"; [ro(c / x, "du-lieu") for x in ds_tep]; os.link(c / ".git/objects/ab/y", lk_ngoai := t / "lk_ngoai")
        ngoai_c1 = ro(t / "jc_c1/tep", "ngoai-c1") if la_nt else None
        la_nt and _winapi.CreateJunction(str(ngoai_c1.parent), str(c / "jc"))
        loi, da_xoa = thu(c, lambda p, *a, **kw: (goi.append((a, kw)), (rmtree_that if la_nt else rmtree_windows)(p))[1], canh_xoa=False)
        bang(loi is None and not c.exists() and goi and all(x == ((), {}) for x in goi) and (la_nt or len(da_xoa) == len(ds_tep)) and lk_ngoai.exists() and lk_ngoai.read_text(encoding="utf-8") == "du-lieu" and doc(lk_ngoai) and (not la_nt or (ngoai_c1.exists() and ngoai_c1.read_text(encoding="utf-8") == "ngoai-c1" and doc(ngoai_c1))), f"c1: {loi!r} {goi} {da_xoa}")
        ro((c2 := t / "c2") / "nen")
        for ngoai in (ro(t / "canh_clone"), ro(Path(f"{c2}-canh"))):
            ex_ngoai = PermissionError(13, "Access is denied", str(ngoai))
            loi, da_xoa = thu(c2, lambda p, *a, _n=ngoai, _e=ex_ngoai, **kw: (_ for _ in ()).throw(_e) if _n.exists() else None)
            bang(loi is ex_ngoai and ngoai.exists() and doc(ngoai) and not da_xoa, f"ngoài clone {ngoai}: {loi!r} {da_xoa}")
        tep_p, ex_posix = ro(t / "c3/.git/objects/ab/y"), PermissionError(13, "Access is denied", str(t / "c3/.git/objects/ab/y"))
        loi, da_xoa = thu(t / "c3", lambda p, *a, **kw: (_ for _ in ()).throw(ex_posix) if tep_p.exists() else None, he="posix")
        bang(loi is ex_posix and tep_p.exists() and doc(tep_p) and not da_xoa, f"posix: {loi!r} {da_xoa}")
        for ex_la in (PermissionError(13, "Access is denied"), PermissionError(13, "Access is denied", os.fsencode(str(tep_p)))):
            loi, da_xoa = thu(t / "c3", mock.Mock(side_effect=ex_la))
            bang(loi is ex_la and not da_xoa, f"tên {ex_la.filename!r}: {loi!r} {da_xoa}")
        c4 = t / "c4"; [ro(c4 / x) for x in ("a", "b", "nen")]
        for ds_ten, mong_lan in (([c4 / "a"], 2), ([c4 / "a", c4 / "b"], 3), (None, 5)):
            cay, dem, ex_cuoi = (c4 if ds_ten else t / "c6"), [], [None]
            not ds_ten and [ro(cay / f"san_{i}") for i in range(3)]
            def rmtree_lap(p, *a, _c=cay, _ds=ds_ten, _dem=dem, _ex=ex_cuoi, **kw):
                _dem.append(1); len(_dem) > 10 and (_ for _ in ()).throw(RuntimeError("lặp quá 10 lần"))
                tep_lap = _ds[(len(_dem) - 1) % len(_ds)] if _ds else _c / f"moi_{len(_dem)}"
                not tep_lap.exists() and ro(tep_lap); _ex[0] = PermissionError(13, "Access is denied", str(tep_lap)); raise _ex[0]
            loi, _ = thu(cay, rmtree_lap, canh_xoa=False)
            bang(len(dem) == mong_lan and loi is ex_cuoi[0], f"lặp {ds_ten}: {len(dem)}/{mong_lan}, {loi!r}")
        for ten, nem in (("c7", False), ("c8", True)):
            ro((cay := t / ten) / "san_0"); lien, dem, ex_cuoi = cay / "jc", [], [None]; dich = t / f"ngoai_{ten}" if la_nt else lien
            ba = [ro(dich / f"n_{i}", f"ngoai-{i}") for i in range(3)]
            st0 = None if la_nt else lstat_that(lien); st_jc = (_winapi.CreateJunction(str(dich), str(lien)), None)[1] if la_nt else SimpleNamespace(**{**{k: getattr(st0, k) for k in dir(st0) if k.startswith("st_")}, "st_reparse_tag": 0xA0000003})
            lstat_gia = lambda p, *a, _l=str(lien), _n=nem, _st=st_jc, **kw: ((_ for _ in ()).throw(OSError(13, "lstat giả", _l)) if _n else _st) if os.fspath(p) == _l else lstat_that(p, *a, **kw)
            with mock.patch.object(os, "lstat", lstat_gia) if nem or not la_nt else contextlib.nullcontext():
                loi, _ = thu(cay, lambda p, *a, _c=cay, _d=dem, _e=ex_cuoi, **kw: rmtree_lap(p, *a, _c=_c, _ds=None, _dem=_d, _ex=_e, **kw), canh_xoa=False)
            bang(len(dem) == 3 and loi is ex_cuoi[0] and all(x.exists() and x.read_text(encoding="utf-8") == f"ngoai-{i}" and doc(x) for i, x in enumerate(ba)), f"junction {ten}: {len(dem)}/3, {loi!r}")
        tep_mo = ro((c5 := t / "c5") / "mo")
        for phu in (FileNotFoundError(2, "No such file"), PermissionError(32, "Sharing violation"), ImportError("thiếu _ctypes"), AttributeError("thiếu hàm")):
            ex_dau = PermissionError(13, "Access is denied", str(tep_mo))
            loi, _ = thu(c5, mock.Mock(side_effect=ex_dau), xoa_fn=mock.Mock(side_effect=phu))
            bang(loi is ex_dau and loi.__cause__ is phu, f"cause: {loi!r} {getattr(loi, '__cause__', None)!r}")
        for phu in (OSError(5, "đếm lỗi"), RecursionError("quá sâu")):
            ex_dau = PermissionError(13, "Access is denied", str(tep_mo))
            with mock.patch.object(m, "dem_tep", mock.Mock(side_effect=phu)):
                loi, da_xoa = thu(c5, mock.Mock(side_effect=ex_dau))
            bang(loi is ex_dau and loi.__cause__ is phu and not da_xoa, f"đếm lỗi: {loi!r} {getattr(loi, '__cause__', None)!r} {da_xoa}")


@ca
def m14f_chi_clone_di_qua_go_clone():
    """Clone gỡ bằng `go_clone`, lỗi của nó ghi `loi`; worktree vẫn do git gỡ."""
    with kho() as k:
        k.nhanh("x"), k.gop("x")
        goc, c = dung_may(k, "c", "x")
        duoi = ".don-rac-cho-20200101T000000Z-0123abcd"
        c = c.rename(c.parent / f"c{duoi}")
        g(goc, "worktree", "add", "-q", "--detach", w := k.t / "wt-m14f", "origin/x")
        lam_cu(w)
        g(goc, "worktree", "move", w, w := k.t / f"wt-m14f{duoi}")
        chen = "def _go(p): raise PermissionError(13, 'gia go_clone')\nm.go_clone = _go"
        _, d, _ = chay_may(k, goc, ap=True, cho_sap=True, chen=chen, rc_mong=4)
        bang(tt(d, "thu_muc", c) == ("loi", None) and c.exists() and "gia go_clone" in k.muc(d, "thu_muc", str(c))[0]["ghi_chu"], f"{d and d['muc']}")
        bang(tt(d, "thu_muc", w) == ("da_lam", None) and not w.exists(), f"{d and d['muc']}")
    with kho() as k:
        k.nhanh("x"), k.gop("x")
        goc, c1 = dung_may(k, "c1", "x")
        _, c2 = dung_may(k, "c2", "x")
        c1, c2 = (c.rename(c.parent / f"{c.name}{duoi}") for c in (c1, c2))
        chen = f"""that = m.shutil.rmtree
lan = []
def _rm(p, *a, **kw):
    if str(p) != {str(c1)!r}: return that(p, *a, **kw)
    lan.append(1)
    if len(lan) == 1: raise PermissionError(13, 'chi doc', str(p) + m.os.sep + 'a')
    raise RecursionError('qua sau')
xoa, dem = m.xoa_chi_doc, m.dem_tep     # chỉ giả cho c1: c2 có tệp chỉ đọc thật trong .git/objects trên Windows
m.shutil.rmtree = _rm
m.xoa_chi_doc = lambda tep: None if tep.startswith({str(c1)!r} + m.os.sep) else xoa(tep)
m.dem_tep = lambda p: 9 if str(p) == {str(c1)!r} else dem(p)
m.os = type('O', (), {{'__getattr__': lambda s, n: 'nt' if n == 'name' else getattr(__import__('os'), n)}})()"""
        _, d, _ = chay_may(k, goc, ap=True, cho_sap=True, chen=chen, rc_mong=4)
        bang(tt(d, "thu_muc", c1) == ("loi", None) and "RecursionError" in k.muc(d, "thu_muc", str(c1))[0]["ghi_chu"], f"thử lại lỗi: {d and d['muc']}")
        bang(tt(d, "thu_muc", c2) == ("da_lam", None) and not c2.exists(), f"clone sau: {d and d['muc']}")


@ca
def m14e_xoa_chi_doc_khong_doi_thuoc_tinh():
    import ctypes
    from ctypes import wintypes as w
    spec = importlib.util.spec_from_file_location("don_rac_xoa", MA["don_rac"])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    def thu_gia(h_tra, dat_tra, ma_loi=5, that="\\\\?\\D:\\c\\tep", tep="D:\\c\\tep", dai=None):
        dll, mo, dat, dong = [], [], [], []
        k = SimpleNamespace(CreateFileW=mock.Mock(side_effect=lambda *a: (mo.append(a), h_tra)[1]), SetFileInformationByHandle=mock.Mock(side_effect=lambda h, lop, p, d: (dat.append((h, lop, p._obj.value, d)), dat_tra)[1]), CloseHandle=mock.Mock(side_effect=lambda h: (dong.append(h), 1)[1]))
        k.GetFinalPathNameByHandleW = mock.Mock(side_effect=lambda h, dem, n, co: (setattr(dem, "value", that), len(that) if dai is None else dai)[1])
        with mock.patch.object(ctypes, "WinDLL", lambda ten, **kw: (dll.append((ten, kw)), k)[1], create=True), mock.patch.object(ctypes, "WinError", lambda ma: OSError(ma, f"gia {ma}"), create=True), mock.patch.object(ctypes, "get_last_error", lambda: ma_loi, create=True):
            try: m.xoa_chi_doc(tep); loi = None
            except Exception as e: loi = e
        return k, dll, mo, dat, dong, loi
    k, dll, mo, dat, dong, loi = thu_gia(42, 1)
    _, _, _, dat_h, dong_h, loi_xoa = thu_gia(42, 0, 32)
    _, _, _, dat_m, dong_m, loi_mo = thu_gia(w.HANDLE(-1).value, 1, 2)
    bang(loi is None and dll == [("kernel32", {"use_last_error": True})] and k.CreateFileW.argtypes == [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE] and k.CreateFileW.restype is w.HANDLE and k.SetFileInformationByHandle.argtypes == [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD] and k.CloseHandle.argtypes == [w.HANDLE] and mo == [("D:\\c\\tep", 0x10000, 7, None, 3, 0x200000, None)] and not (mo[0][5] & 0x2000000) and dat == [(42, 21, 0x13, 4)] and dong == [42] and isinstance(loi_xoa, OSError) and loi_xoa.errno == 32 and dat_h == [(42, 21, 0x13, 4)] and dong_h == [42] and isinstance(loi_mo, OSError) and loi_mo.errno == 2 and not dat_m and not dong_m, f"m14e: {loi!r} {dll} {mo} {dat} {dong}")
    for kw, xoa in (({"that": "\\\\?\\UNC\\may\\o\\tep", "tep": "\\\\may\\o\\tep"}, True), ({"that": "\\\\?\\D:\\ngoai\\tep"}, False), ({"dai": 0}, False), ({"dai": 32768}, False)):
        k, _, _, dat, dong, loi = thu_gia(42, 1, **kw)
        bang((loi is None) == xoa and bool(dat) == xoa and dong == [42] and (xoa or isinstance(loi, OSError)), f"tên thật {kw}: {loi!r} {dat} {dong}")
        bang(k.GetFinalPathNameByHandleW.argtypes == [w.HANDLE, w.LPWSTR, w.DWORD, w.DWORD], f"{k.GetFinalPathNameByHandleW.argtypes}")
    with tempfile.TemporaryDirectory(prefix="don_rac_m14e_") as tam:
        t = Path(tam).resolve()
        dich, lk = t / "dich", t / "lk"
        dich.write_text("y", encoding="utf-8"), dich.chmod(stat.S_IREAD)
        tao_symlink(lk, dich)
        if os.name == "nt":
            doc = lambda p: not os.lstat(p).st_mode & stat.S_IWRITE; a, ngoai = t / "a", t / "ngoai"
            a.write_text("x", encoding="utf-8"), a.chmod(stat.S_IREAD), os.link(a, ngoai), m.xoa_chi_doc(str(a)), m.xoa_chi_doc(str(lk))
            (tm := t / "tm").mkdir()
            (tm / "tep").write_text("1", encoding="utf-8")
            try: m.xoa_chi_doc(str(tm)); loi_tm = None
            except Exception as e: loi_tm = e
            bang(not a.exists() and ngoai.exists() and ngoai.read_text(encoding="utf-8") == "x" and doc(ngoai) and not os.path.lexists(lk) and dich.exists() and doc(dich) and isinstance(loi_tm, OSError) and tm.is_dir() and (tm / "tep").exists(), f"nt: {loi_tm!r}")


@ca
def m15_nhanh_cuc_bo():
    with kho() as k:
        k.nhanh("x")
        k.gop("x")
        k.nhanh("y")
        k.gop("y")
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        g(goc, "branch", "-q", "x", "origin/x")
        g(goc, "branch", "-q", "y", "origin/y")
        g(goc, "worktree", "add", "-q", k.t / "wt_y", "y")
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "nhanh_cuc_bo", "x") == ("da_lam", None) and tt(d, "nhanh_cuc_bo", "y") is None, f"{d['muc']}")
        bang(g(goc, "for-each-ref", "refs/heads/y") != "", "xoá nhánh gắn worktree")


@ca
def m16_thu_muc_thuong():
    with kho() as k:
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        (goc / "work/t1").mkdir(parents=True)
        (goc / "work/t1/.don-rac.json").write_text('{"packet_issue": 9}')
        (goc / "work/t1/du_lieu.txt").write_bytes(b"quy\n")
        (goc / "work/t2").mkdir()
        (goc / "work/t2/.don-rac.json").write_text('{"packet_issue": "9"}')
        lam_cu(goc / "work")
        k.st["issues"]["9"] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        _, d, _ = chay_may(k, goc, ap=True)
        m = k.muc(d, "thu_muc", str((goc / "work/t1").resolve()))[0]
        bang(m["trang_thai"] == "da_lam" and m["ban_va"] and not (goc / "work/t1").exists(), f"{m}")
        with tarfile.open(Path(m["ban_va"]) / "t1/thu_muc.tar.gz") as t:
            bang(t.extractfile("du_lieu.txt").read() == b"quy\n", "gói thiếu dữ liệu")
        bang(tt(d, "thu_muc", (goc / "work/t2").resolve()) == ("khong_do_duoc", "D8.dau") and (goc / "work/t2").exists(), f"{d['muc']}")


@ca
def m16b_thu_muc_thuong_lon():
    with kho() as k:
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        t1 = goc / "work/t1"
        t1.mkdir(parents=True)
        (t1 / ".don-rac.json").write_text('{"packet_issue": 9}')
        with open(t1 / "to.bin", "wb") as f:
            f.truncate(31 * 1024 * 1024)
        lam_cu(goc / "work")
        k.st["issues"]["9"] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", t1.resolve()) == ("chuyen_lich", "D8.lon") and t1.exists(), f"{d['muc']}")


@ca
def m17_sao_luu_cu():
    with kho() as k:
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        sl = k.t / "sao_luu"
        for ten in ("20200101T000000Z-0123abcd", "ten-la", "20200101T000000Z-zzzzzzzz"):
            (sl / ten / "x").mkdir(parents=True)
            (sl / ten / "x/manifest.json").write_text("{}")
        _, d, _ = chay_may(k, goc, ap=True)
        bang(not (sl / "20200101T000000Z-0123abcd").exists() and (sl / "ten-la").exists()
             and (sl / "20200101T000000Z-zzzzzzzz").exists(), f"{d['muc']}")


DUOI_CU = ".don-rac-cho-20200101T000000Z-0123abcd"

def g_ok(cay, *a):
    r = subprocess.run([GIT_THAT, "-C", str(cay), *map(str, a)], capture_output=True, env=dict(os.environ, **ENV_GIT))
    return r.stdout.decode("utf-8", "replace").strip() if r.returncode == 0 else ""

def tim_cho(cha: Path, ten: str) -> Path:
    ds = [p for p in cha.iterdir() if p.name.startswith(f"{ten}.don-rac-cho-")]
    bang(len(ds) == 1, f"mong 1 thư mục chờ cho {ten}, thấy {ds}")
    return ds[0]

def ghi_commit(cay: Path, tep: str, nd: str) -> str:
    (cay / tep).write_text(nd)
    g(cay, "add", "-A")
    g(cay, "commit", "-qm", tep)
    return g(cay, "rev-parse", "HEAD")

def dung_wt(goc: Path, dich: Path, ref: str, nhanh=None) -> Path:
    co = [dich, ref] if nhanh is True else (["-B", nhanh, dich, ref] if nhanh else ["--detach", dich, ref])
    g(goc, "worktree", "add", "-q", *co)
    lam_cu(dich)
    return dich

def chen_cam_git(*ds: Path) -> str:
    cam = {str(p) for p in ds}
    return (f"goc_g = m.git\ncam = {cam!r}\n"
            "def _g(kho_, *a, **kw):\n    if str(m.Path(kho_).resolve()) in cam:\n"
            "        print('GOI_GIT_CAM', file=m.sys.stderr)\n    return goc_g(kho_, *a, **kw)\nm.git = _g")

def nhanh_co_sub(k: Kho, ten="x_sub") -> Path:
    nguon = k.t / "nguon_sub"
    g(k.t, "init", "-q", "-b", "master", nguon)
    ghi_commit(nguon, "s.txt", "goc\n")
    g(k.w, "checkout", "-q", "-B", ten, "master")
    g(k.w, "-c", "protocol.file.allow=always", "submodule", "add", "-q", nguon, "sub")
    g(k.w, "commit", "-qm", "them sub", luc=NGAY_CU)
    g(k.w, "push", "-q", "origin", f"{ten}:refs/heads/{ten}")
    g(k.w, "checkout", "-q", "-f", "master")
    shutil.rmtree(k.w / "sub", ignore_errors=True)
    return nguon


@ca
def m18a_doi_ten_cho_va_chay_kho():
    with kho() as k:
        k.nhanh("x")
        k.gop("x")
        nguon_sub = nhanh_co_sub(k)
        goc, c = dung_may(k, "c1", "x")
        (c / "moi.txt").write_text("moi\n")
        lam_cu(c)
        c_con = goc / "work/c_con"
        g(k.t, "-c", "protocol.file.allow=always", "clone", "-q", "--recurse-submodules", "-b", "x_sub", k.mc, c_con)
        sha_sub = ghi_commit(c_con / "sub", "s.txt", "chua_day\n")
        g(c_con, "init", "-q", "-b", "master", c_con / "kho_con")
        sha_kc = ghi_commit(c_con / "kho_con", "k.txt", "kc\n")
        g(c_con, "add", "sub", "kho_con")
        g(c_con, "commit", "-qm", "gitlink")
        g(c_con, "push", "-q", "origin", "x_sub")
        lam_cu(c_con)
        bang(g_ok(nguon_sub, "cat-file", "-t", sha_sub) == "", "sub đã bị đẩy")
        g(goc, "branch", "-q", "x", "origin/x")
        w = dung_wt(goc, k.t / "wt_a", "x", nhanh=True)
        g(w, "checkout", "-q", "--detach")
        sha_rl = ghi_commit(w, "rl.txt", "rl\n")
        sha_wt = ghi_commit(w, "wt.txt", "wt\n")
        g(w, "update-ref", "refs/worktree/nhap", sha_wt)
        g(w, "checkout", "-q", "x")
        (w / "f_x").write_text("stash\n")
        g(w, "stash", "-q")
        sha_st = g(w, "rev-parse", "stash@{0}")
        (w / "ban_wt.txt").write_text("ban\n")
        lam_cu(w)
        truoc = anh_trang_thai(k, goc)
        _, dk, _ = chay_may(k, goc, cho_sap=True)
        bang(anh_trang_thai(k, goc) == truoc and dk is not None, "chạy khô đã ghi")
        for thu in (c, c_con, w):
            m = k.muc(dk, "thu_muc", str(thu))
            bang(len(m) == 1 and (m[0]["trang_thai"], m[0]["ma"], m[0]["ghi_chu"]) == ("se_lam", "D8.doi_ten", "đổi tên chờ xoá"), f"{thu}: {m}")
        _, d, _ = chay_may(k, goc, ap=True, chen="goc_m = m.con_moi\ndef _cm(p):\n    __import__('time').sleep(1.1)\n    return goc_m(p)\nm.con_moi = _cm")
        bang(not c.exists() and not c_con.exists() and not w.exists(), "thư mục gốc chưa đổi tên")
        c_cho, c_con_cho, w_cho = tim_cho(c.parent, "c1"), tim_cho(c_con.parent, "c_con"), tim_cho(w.parent, "wt_a")
        dau_luot = d["luc_utc"].replace("-", "").replace(":", "")
        bang(all(x.name.split(".don-rac-cho-")[1][:16] > dau_luot for x in (c_cho, c_con_cho, w_cho)), "mốc chờ lấy từ đầu lượt")
        for thu, cho_p in ((c, c_cho), (c_con, c_con_cho), (w, w_cho)):
            m = k.muc(d, "thu_muc", str(thu))[0]
            bang((m["trang_thai"], m["ma"], m["ghi_chu"], m["ban_va"]) == ("da_lam", "D8.doi_ten", f"đổi tên thành {cho_p.name}", None), f"{m}")
        ds_w = {Path(x[9:]).resolve() for x in g(goc, "worktree", "list", "--porcelain").splitlines() if x.startswith("worktree ")}
        bang(w_cho in ds_w and tt(d, "nhanh_cuc_bo", "x") is None and g_ok(goc, "rev-parse", "refs/heads/x") != "", "mất worktree hay nhánh chờ")
        bang(sha_rl in g_ok(w_cho, "log", "-g", "--format=%H", "HEAD").splitlines() and g_ok(w_cho, "rev-parse", "refs/worktree/nhap") == sha_wt and g_ok(w_cho, "rev-parse", "stash@{0}") == sha_st, "mất reflog/stash/refs-worktree")
        bang((w_cho / "ban_wt.txt").read_text() == "ban\n" and (c_cho / "moi.txt").read_text() == "moi\n", "mất tệp chưa commit")
        bang(g_ok(c_con_cho / "kho_con", "rev-parse", "HEAD") == sha_kc and g_ok(c_con_cho / "sub", "rev-parse", "HEAD") == sha_sub, "mất commit kho con/submodule sau đổi tên")
        _, d2, _ = chay_may(k, goc, ap=True)
        bang(all(tt(d2, "thu_muc", p) == ("giu", "D8.cho_xoa") and p.exists() for p in (c_cho, c_con_cho, w_cho)), f"lượt chờ: {d2['muc']}")
        g(goc, "worktree", "move", w_cho, w)
        ghi_commit(w, "tiep.txt", "tiep\n")
        bang(sha_rl in g_ok(w, "log", "-g", "--format=%H", "HEAD").splitlines() and g_ok(w, "rev-parse", "refs/worktree/nhap") == sha_wt and g_ok(w, "rev-parse", "stash@{0}") == sha_st, "worktree hỏng sau đổi lại tên")
        c_con_cho.rename(c_con)
        bang(g_ok(c_con / "kho_con", "rev-parse", "HEAD") == sha_kc and g_ok(c_con / "sub", "rev-parse", "HEAD") == sha_sub, "kho con/submodule hỏng sau đổi lại tên")


@ca
def m18b_loi_doi_ten_va_khoi_phuc():
    with kho() as k:
        nhanh_co_sub(k)
        goc, c = dung_may(k, "c1", "master")
        tao_symlink(k.t / "thu_lien_ket", "khong-co")     # thiếu quyền tạo symlink thì cả ca là không đo được
        for la_lk in (False, True):
            chen = f"goc_t = m.ten_cho\ndef _t(x):\n    p = goc_t(x)\n    m.os.symlink('khong-co', p) if {la_lk} else p.mkdir()\n    return p\nm.ten_cho = _t"
            _, d, _ = chay_may(k, goc, ap=True, rc_mong=4, chen=chen)
            bang(tt(d, "thu_muc", c) == ("loi", "D8.doi_ten") and c.exists() and "đích đã tồn tại" in k.muc(d, "thu_muc", str(c))[0]["ghi_chu"], f"{d['muc']}")
            (tim_cho(c.parent, "c1").unlink if la_lk else tim_cho(c.parent, "c1").rmdir)()
        _, d, _ = chay_may(k, goc, ap=True, rc_mong=4, chen="def _err(*_):\n    raise PermissionError(13, 'gia khoa')\nm.os.rename = _err")
        bang(tt(d, "thu_muc", c) == ("loi", "D8.doi_ten") and c.exists() and "gia khoa" in k.muc(d, "thu_muc", str(c))[0]["ghi_chu"], f"{d['muc']}")
        chay_may(k, goc, ap=True)
        tim_cho(c.parent, "c1").rename(c)
        _, d2, _ = chay_may(k, goc, ap=True)
        bang(tt(d2, "thu_muc", c) == ("da_lam", "D8.doi_ten") and tim_cho(c.parent, "c1").exists(), f"quên --giu lại xoá ngay: {d2['muc']}")
        w_khoa, w_sub = dung_wt(goc, k.t / "wt_khoa", "origin/master"), dung_wt(goc, k.t / "wt_sub", "origin/x_sub")
        w_khoa2, w_sub2 = dung_wt(goc, k.t / f"wk2{DUOI_CU}", "origin/master"), dung_wt(goc, k.t / f"ws2{DUOI_CU}", "origin/x_sub")
        (w_khoa / "ban.txt").write_text("ban\n")
        for x, y in ((w_khoa, w_sub), (w_khoa2, w_sub2)):
            g(goc, "worktree", "lock", x)
            g(y, "-c", "protocol.file.allow=always", "submodule", "update", "--init", "-q")
            lam_cu(x), lam_cu(y)
        _, d3, _ = chay_may(k, goc, ap=True, rc_mong=4)
        for w_loi in (w_khoa, w_sub):
            m = k.muc(d3, "thu_muc", str(w_loi))[0]
            bang((m["trang_thai"], m["ma"], m["ban_va"]) == ("loi", "D8.doi_ten", None) and w_loi.exists() and bool(m["ghi_chu"]), f"{m}")
        bang(tt(d3, "thu_muc", w_khoa2) == ("loi", None) and w_khoa2.exists() and tt(d3, "thu_muc", w_sub2) == ("da_lam", None) and not w_sub2.exists(), f"đủ hạn, khoá/submodule: {d3['muc']}")


@ca
def m18c_bien_15_ngay_va_ten_cho_hong():
    spec = importlib.util.spec_from_file_location("don_rac_cho", MA["don_rac"])
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dt = datetime(2026, 2, 1, 12, 0, 0, tzinfo=timezone.utc)
    bang(m.tach_cho("c1", dt) is None and (m.tach_cho("c1.don-rac-cho-20260117T115959Z-0123abcd", dt) or ())[:2] == ("du", "c1"), "nhận tên thường hay biên 15 ngày 1 giây sai")
    for ten_t, mong in (("20260117T120000Z-0123abcd", "cho"), ("20260201T120000Z-0123abcd", "cho"), ("20260201T120001Z-0123abcd", "hong"), ("20200101T000000Z-0123abcd\n", "hong")):
        bang((m.tach_cho(f"c1.don-rac-cho-{ten_t}", dt) or ("khong_cho",))[0] == mong, f"{ten_t}: mong {mong}")
    for goc_t in ("", ".", "..", f"h{DUOI_CU}"):
        bang((m.tach_cho(f"{goc_t}{DUOI_CU}", dt) or ("khong_cho",))[0] == "hong", f"tên gốc {goc_t!r} phải hỏng")
    with kho() as k:
        now = datetime.now(timezone.utc)
        duoi_ngan = f".don-rac-cho-{(now - timedelta(days=14, hours=12)).strftime('%Y%m%dT%H%M%SZ')}-0123abcd"
        duoi_du = f".don-rac-cho-{(now - timedelta(days=15, hours=12)).strftime('%Y%m%dT%H%M%SZ')}-0123abcd"
        goc, c_ngan = dung_may(k, f"c_ngan{duoi_ngan}", "master")
        (c_ngan / ".git").rename(k.t / "bo_git_ngan")
        (c_ngan / ".git").write_text("gitdir: /hong\n")
        c_du, w_ngan, w_du = dung_may(k, f"c_du{duoi_du}", "master")[1], dung_wt(goc, k.t / f"wt_ngan{duoi_ngan}", "origin/master"), dung_wt(goc, k.t / f"wt_du{duoi_du}", "origin/master")
        ds_hong = [dung_wt(goc, k.t / "wt_tl.don-rac-cho-20990101T000000Z-0123abcd", "origin/master")]
        for ten_h in (".don-rac-cho-20200101T000000Z-0123abcd", "..don-rac-cho-20200101T000000Z-0123abcd", "...don-rac-cho-20200101T000000Z-0123abcd",
                      "h.don-rac-cho-sai", "h.don-rac-cho-20200101T000000Z-0123ABCD", "h.don-rac-cho-20200230T000000Z-0123abcd", f"h{DUOI_CU}{DUOI_CU}", "h.don-rac-cho-20990101T000000Z-0123abcd"):
            p_h = (goc / "work" / ten_h).resolve()
            p_h.mkdir()
            ds_hong.append(p_h)
        han = (now + timedelta(hours=12, seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        _, d, err = chay_may(k, goc, ap=True, chen=chen_cam_git(c_ngan, w_ngan))
        bang("GOI_GIT_CAM" not in err, "đã gọi git trên thư mục chờ chưa đủ ngày")
        bang(all(tt(d, "thu_muc", p) == ("khong_do_duoc", "D8.cho_xoa") and p.exists() for p in ds_hong), f"hỏng/tương lai: {d['muc']}")
        for p_cho in (c_ngan, w_ngan):
            mc = k.muc(d, "thu_muc", str(p_cho))[0]
            bang((mc["trang_thai"], mc["ma"]) == ("giu", "D8.cho_xoa") and mc["ghi_chu"] == f"chờ tới {han}" and p_cho.exists(), f"{mc}")
        bang(all(tt(d, "thu_muc", p) == ("da_lam", None) and not p.exists() for p in (c_du, w_du)), f"đủ hạn chưa xoá: {d['muc']}")


@ca
def m18d_sua_luc_cho_do_lai_d8():
    with kho() as k:
        k.nhanh("x", tep={".gitignore": "bo_qua/\n"})
        k.gop("x")
        k.st["issues"]["9"] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        goc, c_bare = dung_may(k, f"c_bare{DUOI_CU}", "x")
        g(c_bare, "config", "core.bare", "true")
        lam_cu(c_bare)
        c_mat, c_hong = (goc / f"work/c_mat{DUOI_CU}").resolve(), (goc / f"work/c_hong{DUOI_CU}").resolve()
        c_mat.mkdir()
        (c_mat / ".don-rac.json").write_text('{"packet_issue": 9}')
        lam_cu(c_mat)
        c_hong.mkdir()
        (c_hong / ".git").write_text("gitdir: /khong-co\n")
        c_sep = goc / "work/c_sep"
        g(k.t, "clone", "-q", f"--separate-git-dir={k.t / 'sep.git'}", "-b", "x", k.mc, c_sep)
        g(c_sep, "config", "core.worktree", c_sep)
        c_sep_cho = c_sep.rename(c_sep.parent / f"c_sep{DUOI_CU}")
        (c_sep_cho / "quy.txt").write_text("giu\n")
        lam_cu(c_sep_cho)
        dung_may(k, "c_sep", "x")
        c_sep2 = goc / f"work/c_sep2{DUOI_CU}"
        g(k.t, "clone", "-q", f"--separate-git-dir={k.t / 'sep2.git'}", "-b", "x", k.mc, c_sep2)
        lam_cu(c_sep2)
        _, c_neo = dung_may(k, f"c_neo{DUOI_CU}", "x")
        g(c_neo, "commit", "-q", "--allow-empty", "-m", "moi luc cho")
        lam_cu(c_neo)
        _, c_tuoi = dung_may(k, f"c_tuoi{DUOI_CU}", "x")
        (c_tuoi / "vua_sua.txt").write_text("moi\n")
        _, c_lon = dung_may(k, f"c_lon{DUOI_CU}", "x")
        (c_lon / "bo_qua").mkdir()
        with open(c_lon / "bo_qua/to.bin", "wb") as f:
            f.truncate(31 * 1024 * 1024)
        lam_cu(c_lon)
        _, d, err = chay_may(k, goc, ap=True, chen=chen_cam_git(c_mat))
        bang("GOI_GIT_CAM" not in err, "mất .git vẫn gọi git leo lên kho cha")
        bang(all(tt(d, "thu_muc", p) == ("khong_do_duoc", "D8.cho_xoa") and p.exists() for p in (c_mat, c_hong, c_bare, c_sep_cho)), f"{d['muc']}")
        bang((c_sep_cho / "quy.txt").read_text() == "giu\n", "mất tệp ở clone --separate-git-dir")
        bang(tt(d, "thu_muc", c_sep2) == ("da_lam", None) and not c_sep2.exists() and (k.t / "sep2.git/HEAD").exists(), f"--separate-git-dir mặc định: {d['muc']}")
        for p_d8, mong_d8 in ((c_neo, ("giu", "D8.neo")), (c_tuoi, ("giu", "D8.tuoi")), (c_lon, ("chuyen_lich", "D8.lon"))):
            bang(tt(d, "thu_muc", p_d8) == mong_d8 and p_d8.exists(), f"{p_d8}: {d['muc']}")


@ca
def m18e_xoa_sau_cho_va_sao_luu_90_ngay():
    with kho() as k:
        goc, c = dung_may(k, "c1", "master")
        (c / "ban1.txt").write_text("1\n")
        lam_cu(c)
        w = dung_wt(goc, k.t / "wt_e", "origin/master")
        (w / "wt1.txt").write_text("1\n")
        lam_cu(w)
        chay_may(k, goc, ap=True)
        c_cho, w_cho = tim_cho(c.parent, "c1"), tim_cho(w.parent, "wt_e")
        (c_cho / "ban2.txt").write_text("2\n")
        lam_cu(c_cho)
        c_cu = c_cho.rename(c.parent / f"c1{DUOI_CU}")
        (w_cho / "wt2.txt").write_text("2\n")
        lam_cu(w_cho)
        g(goc, "worktree", "move", w_cho, w_cu := w.parent / f"wt_e{DUOI_CU}")
        _, dk, _ = chay_may(k, goc)
        bang(all(tt(dk, "thu_muc", p) == ("se_lam", None) and k.muc(dk, "thu_muc", str(p))[0]["ghi_chu"] == "sao lưu chưa thử" and p.exists() for p in (c_cu, w_cu)), f"khô: {dk['muc']}")
        _, d2, _ = chay_may(k, goc, ap=True)
        mc, mw = k.muc(d2, "thu_muc", str(c_cu))[0], k.muc(d2, "thu_muc", str(w_cu))[0]
        ds_w = {Path(x[9:]).resolve() for x in g(goc, "worktree", "list", "--porcelain").splitlines() if x.startswith("worktree ")}
        bang(all((x["trang_thai"], x["ma"], x["ghi_chu"]) == ("da_lam", None, "") for x in (mc, mw)) and not c_cu.exists() and not w_cu.exists() and w_cu not in ds_w, f"{d2['muc']}")
        bv2_c, bv2_w = Path(mc["ban_va"]), Path(mw["ban_va"])
        bang(bv2_c.exists() and bv2_w.exists(), "thiếu sao lưu lượt xoá")
        for bv, p_cu, mong_tep in ((bv2_c, c_cu, ["ban1.txt", "ban2.txt"]), (bv2_w, w_cu, ["wt1.txt", "wt2.txt"])):
            with tarfile.open(bv / p_cu.name / "untracked.tar.gz") as t:
                bang(sorted(t.getnames()) == mong_tep, f"gói thiếu tệp sửa lúc chờ: {t.getnames()}")
        bv1_cu = Path(shutil.copytree(bv2_c, bv2_c.parent / "20200101T000000Z-1111aaaa"))
        _, d3, _ = chay_may(k, goc, ap=True)
        bang(not bv1_cu.exists() and bv2_c.exists() and bv2_w.exists(), f"hạn 90 ngày: {d3['muc']}")


@ca
def m18f_giu_va_packet_voi_thu_muc_cho():
    with kho() as k:
        dung_packet(k)
        k.nhanh("claude/wp8")
        goc, cg_cho = dung_may(k, f"cg{DUOI_CU}", "claude/wp7")
        cc_cho, wg_cho = dung_may(k, f"cc{DUOI_CU}", "claude/wp7")[1], dung_wt(goc, k.t / f"wg{DUOI_CU}", "origin/claude/wp7")
        _, dh, _ = chay_may(k, goc, ap=True, giu=k.t / "khong_co.txt")
        bang(all(tt(dh, "thu_muc", p) == ("khong_do_duoc", "D8.giu") and p.exists() for p in (cg_cho, cc_cho, wg_cho)), f"{dh['muc']}")
        tep_giu = k.t / "giu.txt"
        tep_giu.write_text(f"{goc / 'work/cg'}\n{cc_cho}\n{k.t / 'wg'}\n", encoding="utf-8")
        _, dg, _ = chay_may(k, goc, ap=True, giu=tep_giu)
        bang(all(tt(dg, "thu_muc", p) == ("giu", "D8.giu") and p.exists() for p in (cg_cho, cc_cho, wg_cho)), f"{dg['muc']}")
        duoi_ngan = f".don-rac-cho-{(datetime.now(timezone.utc) - timedelta(days=2)).strftime('%Y%m%dT%H%M%SZ')}-0123abcd"
        c7_ngan, c8_ngan = dung_may(k, f"c7_ngan{duoi_ngan}", "claude/wp7")[1], dung_may(k, f"c8_ngan{duoi_ngan}", "claude/wp8")[1]
        c7_du, c8_du = dung_may(k, f"c7_du{DUOI_CU}", "claude/wp7")[1], dung_may(k, f"c8_du{DUOI_CU}", "claude/wp8")[1]
        _, c7_lan = dung_may(k, f"c7_lan{DUOI_CU}", "claude/wp7")
        g(c7_lan, "branch", "claude/wp8", "origin/claude/wp8")
        lam_cu(c7_lan)
        w7_du, w8_du = dung_wt(goc, k.t / f"w7_du{DUOI_CU}", "origin/claude/wp7", "claude/wp7"), dung_wt(goc, k.t / f"w8_du{DUOI_CU}", "origin/claude/wp8", "claude/wp8")
        _, dp, _ = chay_may(k, goc, ap=True, packet=7, giu=tep_giu)
        bang(all(tt(dp, "thu_muc", p) == ("giu", "D8.cho_xoa") and p.exists() for p in (c7_ngan, c8_ngan)), f"chưa đủ ngày: {dp['muc']}")
        bang(all(tt(dp, "thu_muc", p) is None and p.exists() for p in (c8_du, w8_du)), f"đụng packet 8: {dp['muc']}")
        bang(tt(dp, "thu_muc", c7_lan) == ("giu", "D8.nhieu_packet") and c7_lan.exists(), f"lẫn nhánh: {dp['muc']}")
        bang(all(tt(dp, "thu_muc", p) == ("da_lam", None) and not p.exists() for p in (c7_du, w7_du)), f"packet 7 đủ ngày: {dp['muc']}")


@ca
def m18g_thuong_khong_cho_va_nhanh_wt_cho():
    with kho() as k:
        for t in ("b_cho", "b_hong", "b_roi"):
            k.nhanh(t)
            k.gop(t)
        k.st["issues"]["9"] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        goc = k.t / "kho_chinh"
        g(k.t, "clone", "-q", k.mc, goc)
        t1 = (goc / "work/t1").resolve()
        t1.mkdir(parents=True)
        (t1 / ".don-rac.json").write_text('{"packet_issue": 9}')
        (t1 / "du_lieu.txt").write_text("thuong\n")
        lam_cu(goc / "work")
        for t in ("b_cho", "b_hong", "b_roi"):
            g(goc, "branch", "-q", t, f"origin/{t}")
        duoi_ngan = f".don-rac-cho-{(datetime.now(timezone.utc) - timedelta(days=1)).strftime('%Y%m%dT%H%M%SZ')}-0123abcd"
        dung_wt(goc, k.t / f"w_cho{duoi_ngan}", "b_cho", nhanh=True)
        dung_wt(goc, k.t / "w_hong.don-rac-cho-sai", "b_hong", nhanh=True)
        _, d, _ = chay_may(k, goc, ap=True)
        bang(tt(d, "thu_muc", t1) == ("da_lam", None) and not t1.exists() and not list((goc / "work").iterdir()), f"thư mục thường: {d['muc']}")
        bang(tt(d, "nhanh_cuc_bo", "b_roi") == ("da_lam", None) and g_ok(goc, "rev-parse", "refs/heads/b_roi") == "", f"{d['muc']}")
        for t in ("b_cho", "b_hong"):
            bang(tt(d, "nhanh_cuc_bo", t) is None and g_ok(goc, "rev-parse", f"refs/heads/{t}") != "", f"xoá nhánh worktree chờ {t}: {d['muc']}")
        ds_wt = lambda: {Path(x[9:]).name for x in g(goc, "worktree", "list", "--porcelain").splitlines() if x.startswith("worktree ")}
        mat = [dung_wt(goc, k.t / f"w_mat{n}{duoi}", "origin/master") for n, duoi in enumerate((duoi_ngan, ".don-rac-cho-sai", DUOI_CU))]
        for w in mat:
            (w / "chi_index.txt").write_text("index\n")
            g(w, "add", "chi_index.txt")
            (w / ".git").rename(k.t / f"giu_{w.name}")
        bo = dung_wt(goc, k.t / "w_bo", "origin/master")
        chen = f"goc_l = m.git_ra\ndef _l(kho_, *a, **kw):\n    ra = goc_l(kho_, *a, **kw)\n    return ra.replace('worktree ' + {bo.as_posix()!r}, 'worktree ' + str(kho_)) if a[:2] == ('worktree', 'list') else ra\nm.git_ra = _l"
        bo.rename(k.t / "w_bo_doi")
        _, d2, _ = chay_may(k, goc, ap=True, chen=chen)
        bang([tt(d2, "thu_muc", w) for w in mat] == [("giu", "D8.cho_xoa")] + [("khong_do_duoc", "D8.cho_xoa")] * 2 and {w.name for w in mat} <= ds_wt(), f"prune mất sổ worktree chờ: {d2['muc']}")
        for w in mat:
            (k.t / f"giu_{w.name}").rename(w / ".git")
            bang(g_ok(w, "diff", "--cached", "--name-only") == "chi_index.txt", f"mất index {w}")
        lam_cu(mat[2])
        _, d3, _ = chay_may(k, goc, ap=True, chen=chen)
        bang(tt(d3, "thu_muc", mat[2]) == ("da_lam", None) and "w_bo" not in ds_wt(), f"không còn dọn sổ worktree đã mất: {d3['muc']}")


# ------------------------------------------------------------------ chạy khô

def anh_trang_thai(k, goc=None):
    a = {"heads": g(k.t, "ls-remote", "--heads", "--tags", k.mc), "gh": {x: k.doc()[x] for x in ("pulls", "issues")}}
    if goc:
        a["wt"] = g(goc, "worktree", "list", "--porcelain")
        a["nhanh"] = g(goc, "for-each-ref", "refs/heads")
        a["tep"] = sorted((p.relative_to(k.t).as_posix(), p.read_bytes() if p.is_file() and not p.is_symlink() else b"")
                          for p in k.t.rglob("*") if "guong" not in p.relative_to(k.t).parts[:1]
                          and not p.name.startswith("bn") and p.name != "gh.json" and "may_chu.git" not in p.relative_to(k.t).parts[:1])
    return hashlib.sha256(repr(a).encode()).hexdigest()


@ca
def k01_chay_kho_nhanh_khong_ghi():
    with kho() as k:
        k.nhanh("ops/t")                      # chưa gộp ⇒ cần tag; chạy khô: tag dự kiến, xoá dự kiến
        k.nhanh("g")
        k.gop("g")
        truoc = anh_trang_thai(k)
        _, d, _ = k.chay("nhanh", cho_sap=True)
        bang(anh_trang_thai(k) == truoc, "chạy khô đã ghi")
        bang(d is not None, "chạy khô không ra biên nhận")
        bang(tt(d, "tag", "luu-tru/ops/t") == ("se_lam", None) and tt(d, "nhanh", "ops/t") == ("se_lam", None)
             and tt(d, "nhanh", "g") == ("se_lam", None), f"kết luận khô lệch áp dụng: {d['muc']}")


@ca
def k02_chay_kho_pr_khong_ghi():
    with kho() as k:
        dung_land(k)
        truoc = anh_trang_thai(k)
        _, d, _ = k.chay("pr", packet=7, land=11, cho_sap=True, nhanh=["claude/wp7"])
        bang(anh_trang_thai(k) == truoc, "chạy khô đã ghi")
        bang(d is not None and tt(d, "pr", "#12") == ("se_lam", None), f"{d['muc']}")


@ca
def k03_chay_kho_may_khong_ghi():
    with kho() as k:
        k.nhanh("x")
        k.gop("x")
        goc, c = dung_may(k, "c1", "x")
        (c / "moi.txt").write_text("1\n")
        lam_cu(c)
        g(goc, "branch", "-q", "x", "origin/x")
        sl = k.t / "sao_luu" / "20200101T000000Z-0123abcd" / "x"
        sl.mkdir(parents=True)
        (sl / "manifest.json").write_text("{}")
        truoc = anh_trang_thai(k, goc)
        _, d, _ = chay_may(k, goc, rc_mong=None, cho_sap=True)
        bang(anh_trang_thai(k, goc) == truoc, "chạy khô đã ghi trên máy")
        bang(d is not None, "chạy khô không ra biên nhận")
        bang(tt(d, "thu_muc", c) == ("se_lam", "D8.doi_ten") and tt(d, "nhanh_cuc_bo", "x") == ("se_lam", None)
             and len(k.muc(d, "sao_luu_cu", str(sl.parent))) == 1, f"{d['muc']}")


# ------------------------------------------------------------------ mã thoát và đối số

@ca
def x19_ma_thoat():
    with kho() as k:
        k.chay("nhanh", "--dot", "1", rc_mong=2)                       # --dot thiếu --packet
        k.chay("nhanh", packet=7, dot=2, rc_mong=2)                    # đợt 2 thiếu --nha-lease
        k.st["loi"] = ["repos/o/r"]
        k.luu()
        k.chay("nhanh", rc_mong=3)


@ca
def x20_lenh_gia_mat_thi_dung():
    """wp2187: mất bản giả `gh` hay `git` (trước lần chạy đầu hay giữa hai lần chạy, có hay không `chen`) thì công cụ dừng ngay."""
    for ten in ("gh", "git"):
        for lan in (0, 1):
            for chen in (None, "pass"):
                with kho() as k:
                    la, goi_la = k.t / "la", k.t / "goi_la"
                    la.mkdir()
                    k.env_them = {"PATH": f"{la}{os.pathsep}{os.environ['PATH']}"}
                    for x in ("gh", "git"):     # lệnh lạ vô hại mà nền này thật sự chạy được bằng tên trần, để chốt hỏng cũng không tới lệnh thật
                        if os.name == "nt":
                            shutil.copy(Path(os.environ["SystemRoot"]) / "System32/hostname.exe", la / f"{x}.exe")
                        else:
                            (la / x).write_text(f"#!{sys.executable}\nopen({str(goi_la)!r}, 'a', encoding='utf-8').write({x!r} + '\\n')\nprint('la')\n", encoding="utf-8")
                            (la / x).chmod(0o755)
                        ys = (x, str(la / (x + ".exe" * (os.name == "nt"))))
                        ra = [subprocess.run([sys.executable, "-c", "import subprocess, sys\nsubprocess.run([sys.argv[1]])", y], capture_output=True,
                                             env={**os.environ, **k.env_them}).stdout for y in ys]
                        if not ra[0] or ra[0] != ra[1]:
                            raise RuntimeError(f"`{x}` trần không ra lệnh lạ của ca")
                    if os.name != "nt":
                        if not goi_la.is_file() or goi_la.read_text(encoding="utf-8").splitlines() != ["gh", "gh", "git", "git"]:
                            raise RuntimeError("lệnh lạ không ghi dấu goi_la")
                        goi_la.unlink()
                    for _ in range(lan):
                        k.chay("nhanh", rc_mong=0, chen=chen)
                    cu, log = len(list(k.t.glob("bn*"))), k.doc()["log"]
                    bang(bool(log) == bool(lan), f"{log}")
                    (k.bin / ten).unlink()
                    loi = None
                    try:
                        k.chay("nhanh", chen=chen)
                    except RuntimeError as e:
                        loi = str(e)
                    noi = f"{ten} lần {lan} chen {chen}"
                    bang(loi == f"thieu lenh gia {ten}", f"{noi}: không dừng: {loi!r}")
                    bang(len(list(k.t.glob("bn*"))) == cu, f"{noi}: thêm biên nhận")
                    if os.name != "nt":
                        bang(not goi_la.exists(), f"{noi}: đã gọi lệnh lạ")


@ca
def x22_bien_thua_ke_khong_doi_ket_qua():
    """wp2187: shell gọi bộ kiểm có biến `GIT_*` hay `DON_RAC_TEST_*` trỏ tới kho khác thì ca vẫn đạt và kho ấy giữ nguyên từng byte;
    biến trỏ mã đột biến còn sót không đổi mã mà lượt đầy đủ kiểm."""
    with tempfile.TemporaryDirectory(prefix="don_rac_x22_") as tam:
        n = Path(tam).resolve() / "ngoai"
        g(tam, "init", "-q", "-b", "master", n)
        (n / "a").write_bytes(b"a\n")
        g(n, "add", "-A"), g(n, "commit", "-qm", "goc")
        anh = lambda: {p.relative_to(n).as_posix(): p.read_bytes() for p in n.rglob("*") if p.is_file()}
        truoc = anh()
        for ten, env in (("n01_so_tap_ten_va_sha", {"GIT_INDEX_FILE": n / ".git/index"}), ("n01_so_tap_ten_va_sha", {"GIT_DIR": n / ".git"}),
                         ("n01_so_tap_ten_va_sha", {"GIT_DIR": n / ".git", "GIT_WORK_TREE": n}),
                         ("n01_so_tap_ten_va_sha", {"GIT_OBJECT_DIRECTORY": n / ".git/objects"}), ("n01_so_tap_ten_va_sha", {"GIT_TRACE": n / "vet"}),
                         ("n07b_tag_tao_roi_xoa_lich", {"DON_RAC_TEST_CAS": f"ops/y|{n}"}), ("n07b_tag_tao_roi_xoa_lich", {"DON_RAC_TEST_PUSH_LOI": 1}),
                         ("n01_so_tap_ten_va_sha", {"DON_RAC_TEST_LS_DOI": 1}), ("n01_so_tap_ten_va_sha", {"DON_RAC_TEST_LS_THEM": "2" * 40 + "|refs/heads/ma"})):
            rc, ra = chay_con(ten, {k: str(v) for k, v in env.items()})
            sau = anh()
            bang(sau == truoc, f"{sorted(env)}: kho ngoài bị đổi {sorted(x for x in {*sau, *truoc} if sau.get(x) != truoc.get(x))[:4]}")
            bang(rc == 0, f"{sorted(env)}: rc={rc} {ra[-200:]}")
        r = subprocess.run([sys.executable, "-B", "-c", "import runpy, sys; m = runpy.run_path(sys.argv[1]); sys.exit(m['MA'] != m['GOC_MA'])", __file__],
                           capture_output=True, env={**os.environ, **{x: str(n / "a") for x in BIEN_MA.values()}})
        bang(r.returncode == 0, f"biến trỏ mã còn sót đổi mã đang kiểm: rc={r.returncode} {r.stderr[-200:]}")


@ca
def x21_khong_do_duoc_khong_phai_dat():
    """wp2187: thiếu quyền tạo symlink (1314) ở m12b và m14e là không đo được: mã 5 kèm lý do, lượt đầy đủ vẫn đỏ; lỗi khác là hỏng."""
    bang(Path(__file__).read_text(encoding="utf-8").count(".symlink" + "_to(") == 1, "gọi symlink_to ngoài tao_symlink")
    e = OSError("gia")
    for ten_ca in ("m12b_symlink_ra_ngoai", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"):
        for ma, mong, dau in ((1314, 5, "KHONG DO DUOC"), (5, 4, "HONG")):
            e.winerror = ma
            gia = {"DOT_BIEN": DOT_BIEN[:1], "TU_KIEM": (), "chay_dot_bien": lambda *_: ("GIET", "")}
            for argv, rc_mong, dong in ((["--mot-ca", ten_ca], mong, None), ([], 1, {"CA: 1/2 dat", "TONG: DO"})):
                with mock.patch.dict(CA, {"n02_guong_chu_quyen": lambda: None, ten_ca: CA[ten_ca]}, clear=True), mock.patch.dict(globals(), gia), \
                        mock.patch.object(Path, "symlink_to", side_effect=e), contextlib.redirect_stdout(io.StringIO()) as o:
                    rc = main(argv)
                ra = o.getvalue()
                bang(rc == rc_mong and f"{dau}:{ten_ca}:" in ra and (dong or set()) <= set(ra.splitlines()), f"{ten_ca} {ma} {argv}: rc={rc} {ra}")


@ca
def x23_tat_auto_maintenance_va_gc_trong_env_git():
    """wp2209: ENV_GIT tắt maintenance.auto và gc.auto từ đầu (kho mẫu, clone, PopenGhim), không đụng GIT_CONFIG_COUNT của r2162a và không nuốt FileNotFoundError trong dat_gio."""
    with kho() as k:
        for cay in (k.mc, k.w):
            bang(g(cay, "config", "--default", "__MISSING__", "--get", "maintenance.auto") == "false", f"{cay}: maintenance.auto phải là false")
            bang(g(cay, "config", "--default", "__MISSING__", "--get", "gc.auto") == "0", f"{cay}: gc.auto phải là 0")
        k.nhanh("x")
        _, c = dung_may(k, "c1", "x")
        bang(g(c, "config", "--default", "__MISSING__", "--get", "maintenance.auto") == "false", "clone: maintenance.auto phải là false")
        bang(g(c, "config", "--default", "__MISSING__", "--get", "gc.auto") == "0", "clone: gc.auto phải là 0")
        for khoa, mong in (("maintenance.auto", "false"), ("gc.auto", "0")):
            p = PopenGhim(["git", "-C", str(c), "config", "--default", "__MISSING__", "--get", khoa], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            o, e = p.communicate(timeout=30)
            if p.returncode != 0:
                raise RuntimeError(f"PopenGhim {khoa}: rc={p.returncode} err={e!r}")
            bang(o.decode().strip() == mong, f"PopenGhim {khoa}: out={o!r}")
        env_song = {**os.environ, **ENV_GIT, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "a.b", "GIT_CONFIG_VALUE_0": "c"}
        for khoa, mong in (("maintenance.auto", "false"), ("gc.auto", "0"), ("a.b", "c")):
            r = subprocess.run([GIT_THAT, "-C", str(c), "config", "--default", "__MISSING__", "--get", khoa], capture_output=True, env=env_song, timeout=30)
            if r.returncode != 0:
                raise RuntimeError(f"song hành GIT_CONFIG_COUNT {khoa}: rc={r.returncode} err={r.stderr!r}")
            bang(r.stdout.decode().strip() == mong, f"song hành GIT_CONFIG_COUNT {khoa}: out={r.stdout!r}")
        try:
            dat_gio(k.t / "khong_ton_tai_2209", time.time())
        except FileNotFoundError:
            pass
        else:
            bang(False, "dat_gio không được nuốt FileNotFoundError")


# ------------------------------------------------------------------ cổng D5 (kiem-dong-wp H20–H21)

def nap_pl():
    if str(ROOT / ".claude/dev") not in sys.path:
        sys.path.insert(0, str(ROOT / ".claude/dev"))
    spec = importlib.util.spec_from_file_location("packet_loop_cho_don_rac", MA["packet_loop"])
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


class Cong:
    """Kho `w` với origin/master có (hay không) commit mang dấu cổng, merge M của packet, và lịch sử lease."""

    def __init__(self, k: Kho, co_dau=True):
        self.k = k
        w = k.w
        if co_dau:
            (w / ".claude/dev").mkdir(parents=True)
            (w / ".claude/dev/packet_loop.py").write_text('DAU = "KIEM_DONG_WP_D5_ADR0070"\n')
            g(w, "add", "-A"), g(w, "commit", "-qm", "cong")
        self.k.nhanh("pr1")
        self.m = k.gop("pr1")
        d, nd = k.lease("l1", 9, "pr1")
        self.lease_p = d
        g(w, "checkout", "-q", "-b", "ops/l")
        (w / d).parent.mkdir(parents=True, exist_ok=True)
        (w / d).write_text(nd)
        g(w, "add", "-A"), g(w, "commit", "-qm", "cap lease")
        g(w, "push", "-q", "origin", "ops/l")
        g(w, "checkout", "-q", "master")
        g(w, "push", "-q", "origin", "master")
        g(w, "fetch", "-q", "origin")

    def doi_lease(self, han, luc=None, **them):
        """`luc`: giờ commit (GIT_COMMITTER_DATE) của commit đổi lease — wp1796 H2 và F01."""
        w = self.k.w
        g(w, "checkout", "-q", "ops/l")
        d, nd = self.k.lease("l1", 9, "pr1", **them)
        nd = nd.replace("2099-01-01T00:00:00Z", han)
        (w / d).write_text(nd)
        g(w, "add", "-A")
        cu = os.environ.get("GIT_COMMITTER_DATE")
        if luc:
            os.environ["GIT_COMMITTER_DATE"] = luc
        try:
            g(w, "commit", "-qm", "doi lease")
        finally:
            os.environ.pop("GIT_COMMITTER_DATE", None)
            if cu is not None:
                os.environ["GIT_COMMITTER_DATE"] = cu
        g(w, "push", "-q", "origin", "ops/l")
        g(w, "checkout", "-q", "master")
        g(w, "fetch", "-q", "origin")
        return g(w, "rev-parse", "origin/ops/l")

    def chi_con_tag(self, nha, tag, day=True, oid_may_chu=None):
        """wp1796: như sau ADR-0070 D4 — nhánh lease bị xoá trên máy chủ, commit nhả chỉ còn được `tag` giữ.
        `day=False`: tag chỉ có trên máy. `oid_may_chu`: máy chủ có tag cùng tên nhưng trỏ OID khác."""
        w = self.k.w
        g(w, "tag", tag, oid_may_chu or nha)
        if day:
            g(w, "push", "-q", "origin", f"refs/tags/{tag}")
        g(w, "push", "-q", "origin", ":ops/l")
        g(w, "branch", "-D", "ops/l")
        g(w, "fetch", "-q", "--prune", "origin")
        if oid_may_chu:
            g(w, "tag", "-f", tag, nha)   # sau fetch: fetch từ chối ghi đè tag cục bộ
        bang(g(w, "branch", "-a", "--contains", nha) == "", "dựng ca hỏng: commit nhả vẫn trên một nhánh")

    def bien_nhan(self, dot, nha=None, muc=(), **doi):
        d = {"schema": "don_rac.v1", "packet": 9, "dot": dot, "luc_utc": "2026-12-18T00:00:00Z", "lenh": "nhanh",
             "che_do": "ap_dung", "ban_ghi_m8": "https://github.com/o/r/issues/9#issuecomment-5", "nha_lease": nha,
             "muc": list(muc)}
        d.update(doi)
        p = self.k.t / f"bnd{dot}_{len(list(self.k.t.glob('bnd*')))}.json"
        p.write_text(json.dumps(d))
        return p

    def kiem(self, tep):
        pl = nap_pl()
        a = SimpleNamespace(bien_nhan_don=[str(x) for x in tep])
        thieu = []
        pl._d5_don_rac(self.k.w, a, {"merge_commit": self.m, "lease_cuoi": "l1"}, {"packet_issue": 9}, thieu)
        return thieu


@ca
def c20_ap_theo_dau_cong():
    with kho() as k:
        c = Cong(k)
        bang(any("thiếu --bien-nhan-don" in x for x in c.kiem([])), "cổng không áp khi master có dấu")
    with kho() as k:
        c = Cong(k, co_dau=False)
        bang(c.kiem([]) == [], "cổng áp khi master chưa có dấu (hồi tố)")


@ca
def c21_rut_han_dat():
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        bang(c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)]) == [], "rút hạn hợp lệ bị chặn")


@ca
def c21b_gia_han_bi_chan():
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2199-01-01T00:00:00Z")
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "commit gia hạn được nhận")


@ca
def c21o_tang_han_lease_da_het_bi_chan():
    """Chốt giảm hạn: commit đẩy hạn của lease ĐÃ hết lùi về sau (vẫn trong quá khứ, vẫn trong dung sai) không phải commit nhả.
    Chỉ chốt `han_sau < han_truoc` phân biệt được ca này — chốt 'đã hết hạn lúc đo' (F01) không bắt được nó."""
    with kho() as k:
        c = Cong(k)
        c.doi_lease("2001-01-01T00:00:00Z")
        nha = c.doi_lease("2002-01-01T00:00:00Z")
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "commit tăng hạn được nhận")


@ca
def c21c_sha_master_bi_chan():
    with kho() as k:
        c = Cong(k)
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, c.m)])), "SHA master được nhận")


@ca
def c21f_nha_lease_khong_tren_may_chu():
    with kho() as k:
        c = Cong(k)
        w = k.w
        g(w, "checkout", "-q", "ops/l")
        d, nd = k.lease("l1", 9, "pr1")
        (w / d).write_text(nd.replace("2099-01-01T00:00:00Z", "2001-01-01T00:00:00Z"))
        g(w, "add", "-A"), g(w, "commit", "-qm", "rut han chi cuc bo")
        nha = g(w, "rev-parse", "HEAD")
        g(w, "checkout", "-q", "master")
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "commit chưa lên máy chủ được nhận")


@ca
def c21d_thieu_dot_va_chay_kho():
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        bang(any("đợt 1 hay đợt 2" in x for x in c.kiem([c.bien_nhan(1)])), "thiếu đợt 2 vẫn đạt")
        bang(any("sai schema" in x for x in c.kiem([c.bien_nhan(1, che_do="chay_kho"), c.bien_nhan(2, nha)])), "chạy khô được nhận")
        bang(any("sai schema" in x for x in c.kiem([c.bien_nhan(1, packet=8), c.bien_nhan(2, nha)])), "sai packet được nhận")
        bang(any("loi" in x for x in c.kiem([c.bien_nhan(1, muc=[{"dich": "a", "trang_thai": "loi"}]), c.bien_nhan(2, nha)])),
             "mục loi không chuyen_lich được nhận")


def _gio(phut_tu_bay_gio):
    return (datetime.now(timezone.utc) + timedelta(minutes=phut_tu_bay_gio)).strftime("%Y-%m-%dT%H:%M:%SZ")


@ca
def c21g_nha_chi_con_trong_tag_luu_tru():
    """wp1796 H1: nhánh lease đã xoá ở đợt 2, commit nhả chỉ còn trong tag `luu-tru/*` có trên máy chủ ⇒ đạt."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        c.chi_con_tag(nha, "luu-tru/ops/l")
        bang(c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)]) == [], "commit nhả giữ bằng tag luu-tru bị chặn")


@ca
def c21h_tag_ten_thuong_bi_chan():
    """wp1796 H1: tag ngoài `luu-tru/` không giữ được commit nhả (tag tên thường xoá được qua ops-don-ref)."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        c.chi_con_tag(nha, "khac/ops/l")
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "tag tên thường được nhận")


@ca
def c21i_tag_luu_tru_chi_cuc_bo_bi_chan():
    """wp1796 H1: tag `luu-tru/*` chỉ tạo trên máy, máy chủ không có ⇒ đỏ."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        c.chi_con_tag(nha, "luu-tru/ops/l", day=False)
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "tag luu-tru cục bộ được nhận")


@ca
def c21j_tag_cuc_bo_lech_oid_may_chu_bi_chan():
    """wp1796 H1: tag `luu-tru/*` cục bộ chứa commit nhả nhưng máy chủ có cùng tên trỏ OID khác ⇒ đỏ."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        c.chi_con_tag(nha, "luu-tru/ops/l", oid_may_chu=c.m)
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "tag lệch OID máy chủ được nhận")


@ca
def c21k_han_sau_commit_8_phut_dat():
    """wp1796 H2: tiền lệ rút hạn đặt hạn mới +8…+12 phút sau giờ commit ⇒ đạt."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease(_gio(-30 + 8), luc=_gio(-30))
        bang(c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)]) == [], "rút hạn +8 phút bị chặn")


@ca
def c21l_han_sau_commit_21_phut_bi_chan():
    """wp1796 H2: hạn mới quá giờ commit + 20 phút ⇒ chưa nhả thật."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease(_gio(-60 + 21), luc=_gio(-60))
        bang(any("nha_lease" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "rút hạn +21 phút được nhận")


@ca
def c21m_gio_commit_gia_tuong_lai_bi_chan():
    """Review mã wp1796 F01: giờ commit do người commit đặt; commit giờ giả +2 ngày, hạn mới +1 ngày (vẫn < hạn cũ, vẫn ≤ giờ
    commit) — lease còn sống lúc đo ⇒ chưa nhả."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease(_gio(24 * 60), luc=_gio(2 * 24 * 60))
        bang(any("nha_lease không phải" in x for x in c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])), "lease còn sống được nhận")


@ca
def c21n_ls_remote_loi_la_khong_do_duoc():
    """Review mã wp1796 F02: `ls-remote` lỗi ⇒ đỏ với trạng thái KHÔNG ĐO ĐƯỢC, không báo nhầm thành 'không phải commit nhả'."""
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2001-01-01T00:00:00Z")
        g(k.w, "remote", "set-url", "origin", k.t / "khong_co.git")
        thieu = c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)])
        bang(any("KHÔNG ĐO ĐƯỢC" in x for x in thieu) and not any("không phải commit nhả" in x for x in thieu), str(thieu))


@ca
def c21e_bia_mo_dat():
    with kho() as k:
        c = Cong(k)
        nha = c.doi_lease("2099-01-01T00:00:00Z", da_bi_thay_the="l2")
        bang(c.kiem([c.bien_nhan(1), c.bien_nhan(2, nha)]) == [], "bia mộ không được nhận")


@ca
def c22_cong_goi_d5():
    """Mã cổng thật gọi D5: kho có dấu, biên bản đúng kiểu ⇒ stderr phải có `THIẾU  D5`."""
    with kho() as k:
        c = Cong(k)
        import yaml
        bb = {"packet": "P", "revision": 1, "generation": 1, "spec_hash": "a" * 64, "head_da_review": c.m,
              "tree_h": g(k.w, "rev-parse", f"{c.m}^{{tree}}"), "review": {}, "windows": {},
              "duyet_chu_kho": "https://github.com/o/r/issues/9#issuecomment-1", "merge_commit": c.m,
              "tree_m": g(k.w, "rev-parse", f"{c.m}^{{tree}}"), "ci_master": {"run_id": 1, "conclusion": "success"},
              "nghiem_thu": {"A": "passed"}, "lease_cuoi": "l1", "landed": True,
              "moc_10_2_2": dict.fromkeys(("run", "checkout", "workflow_definition", "gate_output"), "passed")}
        (k.t / "bb.yaml").write_text(yaml.safe_dump(bb))
        (k.t / "ls.yaml").write_text(yaml.safe_dump({"lease_id": "l1", "packet_id": "P", "generation": 1,
                                                    "lease_until": "2001-01-01T00:00:00Z", "packet_issue": 9}))
        r = subprocess.run([sys.executable, "-B", str(MA["packet_loop"]), "kiem-dong-wp", "--root", str(k.w),
                            "--bien-ban", str(k.t / "bb.yaml"), "--lease", str(k.t / "ls.yaml")],
                           capture_output=True, env=dict(os.environ, **ENV_GIT, PYTHONDONTWRITEBYTECODE="1",
                                                         PYTHONPATH=str(ROOT / ".claude/dev")),
                           cwd=k.t, timeout=120)
        bang(r.returncode != 0 and "D5" in r.stderr.decode(), f"rc={r.returncode} {r.stderr.decode()[-300:]}")


# ------------------------------------------------------------------ mẫu CI (F09)

def nap_ci():
    spec = importlib.util.spec_from_file_location("ci_dang_ky_cho_don_rac", MA["ci"])
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


@ca
def ci1_mau_dang_ky_duong_va_am():
    ci = nap_ci()
    mau = ci.MOI.get("ops/don_rac_test.py")
    bang(isinstance(mau, str), "chưa đăng ký ops/don_rac_test.py vào MOI")
    tot = "CA: 5/5 dat\nDOT BIEN: 3/3 bi giet dung ly do\nTU KIEM PHAN HANG: DAT (2 dot bien)\nTONG: DAT\n"
    bang(ci.bang_chung_xanh(tot, mau), "mẫu bác đầu ra đúng")
    am = {"ca_lech": tot.replace("5/5", "2/3"), "db_lech": tot.replace("3/3", "2/3"),
          "db_0": tot.replace("3/3", "0/0"), "thieu_tu_kiem": tot.replace("TU KIEM PHAN HANG: DAT (2 dot bien)\n", ""),
          "thieu_tong": tot.replace("TONG: DAT\n", ""), "hau_to": tot.replace("TONG: DAT", "TONG: DATX"),
          "do_kem_dat": "TONG: DO\n" + tot, "chi_tong": "TONG: DAT\n"}
    for ten, ra in am.items():
        bang(not ci.bang_chung_xanh(ra, mau), f"mẫu nhận đầu ra sai: {ten}")


# ------------------------------------------------------------------ đột biến

# ------------------------------------------------------------------ gương lệch thì đo lại (wp1995), `main` gọi ngay trong tiến trình

CO_CHE_DO = ("--ap-dung", "--toi-da", "--packet", "--dot", "1", "2", "--land-pr")


@ca
def z01_guong_lech_thi_do_lai():
    """Lệch thật: máy chủ đổi đúng giữa fetch và ls-remote. Ma trận lệnh × kiểu lệch × số lần lệch, và × lệnh git hỏng × hỏng ở
    lần đo nào. `vet` ghi F fetch, L ls-remote, R đọc ref của gương, G hỏi GitHub; gương được dùng phải khớp máy chủ, cả tag.
    Ba lệnh chạy khô tới hết; mười một cấu hình sau dừng ở lần hỏi GitHub đầu tiên, tức đúng lúc gương được đem dùng.
    Thông điệp lệch là tín hiệu cho bộ bọc trên máy đo lại: đúng nguyên văn khi lệch, vắng mặt khi git hỏng."""
    with kho() as k:
        spec = importlib.util.spec_from_file_location("don_rac_z", MA["don_rac"])
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        khac = [k.nhanh(t) for t in ("y", "z", "t")]
        for t in ("x", *(a + b for a in "xyz" for b in "abcde")):   # mỗi lần đổi sáu nhánh: thông điệp chỉ nêu năm
            g(k.mc, "update-ref", f"refs/heads/{t}", "refs/heads/master")
        g(k.t, "clone", "-q", k.mc, k.t / "chinh")
        ref = lambda d: g(d, "for-each-ref", "--format=%(refname) %(objectname)")
        nhanh = lambda: {tuple(x.split(" ")) for x in g(k.mc, "for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads").splitlines()}
        goc, that, vet, so, doi, bn = ref(k.mc), m.git, [], [], [], k.t / "bn.json"
        pr = {"number": 5, "head": {"ref": "x", "sha": g(k.mc, "rev-parse", "x"), "repo": {"full_name": REPO}}, "base": {"ref": "master"}}

        def gh(duong, *_):
            if "G" not in vet:
                bang(dung and ref(dung[-1]) == ref(k.mc), f"{lenh} {dong[-1]} {kieu} lệch {lech}: gương đem dùng không khớp máy chủ")
            vet.append("G")
            if toi_gh:
                raise m.Dung(7, "tới GitHub")
            return {"default_branch": "master"} if "?" not in duong else [pr] if "/pulls?" in duong else []

        def git(kho_, *a, **kw):
            chu = {"fetch": "F", "ls-remote": "L"}.get(a[0]) or ("R" if "--format=%(refname:lstrip=2) %(objectname)" in a else "")
            vet.extend(chu)
            n = vet.count("L")
            if chu == "L" and n <= lech:
                truoc = nhanh()   # gương vừa fetch xong thì máy chủ đổi: nhánh thêm, nhánh mất, hay cùng tên khác SHA
                chu_n = "xyz"[n - 1]
                doi_ref = {"them": [f"create refs/heads/moi{n}{c} {pr['head']['sha']}" for c in "abcdef"], "doi": [f"update refs/heads/x {khac[n - 1]}"],
                           "mat": [f"delete refs/heads/{chu_n}{c}" for c in ("", *"abcde")],
                           "lon": [f"create refs/heads/moi{n} {pr['head']['sha']}", f"delete refs/heads/y{'abcde'[n]}", f"update refs/heads/x {khac[n - 1]}"]}[kieu]
                g(k.mc, "update-ref", "--stdin", nhap="".join(f"{y}\n" for y in doi_ref).encode())
                doi[:] = [(sorted(nhanh() - truoc)[:5], sorted(truoc - nhanh())[:5])]
                so.append(1)   # tag giữ commit không nhánh nào có: chỉ refspec tag mới kéo về
                g(k.mc, "update-ref", f"refs/tags/luu-tru/moi{n}", g(k.mc, "commit-tree", "-m", f"t{len(so)}", "master^{tree}"))
            return (128, b"", "hỏng (giả)".encode()) if chu and chu == hong and vet.count(chu) == lech + 1 else that(kho_, *a, **kw)

        def dat(td, ten, gt):   # gương mà cả lượt dùng là `TienDo.g`, không phải thư mục nêu ở `--guong`
            object.__setattr__(td, ten, gt)
            dung.extend([gt] if ten == "g" else [])
        m.gh, m.git, m.TienDo.__setattr__, dung = gh, git, dat, []
        may = ("--kho", k.t / "chinh", "--sao-luu", k.t / "sl", "--goc-clone", k.t / "goc")
        goi = ("--packet", 7, "--ban-ghi-m8", f"https://github.com/{REPO}/issues/7#issuecomment-1")
        for lenh, ds, toi_gh in [("nhanh", (), False), ("pr", (), False), ("may", may, False), ("may", (*may, "--ap-dung"), True)] + [
                (y, (*c, *ap), True) for y, c in (("nhanh", ("--toi-da", 100)), ("pr", ()), ("nhanh", (*goi, "--dot", 1)), ("nhanh", (*goi, "--dot", 2, "--nha-lease", "a" * 40)),
                                                  ("pr", (*goi, "--land-pr", 11))) for ap in ((), ("--ap-dung",))]:
            toi_da = 1 if lenh == "may" else 3
            # chế độ dừng ở GitHub: mỗi kiểu lệch một lần, lệch hết, và lỗi ở lần đo đầu và lần đo lại
            o_lech = [("them", 1), ("mat", 1), ("doi", 1), ("lon", 1), ("doi", 3)] if toi_gh else [(y, n) for y in ("them", "mat", "doi", "lon") for n in range(4)]
            for kieu, lech, hong in [(*y, "") for y in o_lech] + [("doi", n, h) for n in range(min(toi_da, 2 if toi_gh else 3)) for h in "FLR"]:
                g(k.mc, "update-ref", "--stdin", nhap=("".join(f"delete {d.split(' ')[0]}\n" for d in ref(k.mc).splitlines())).encode())
                g(k.mc, "update-ref", "--stdin", nhap=("".join(f"create {d}\n" for d in goc.splitlines())).encode())
                vet.clear()
                dung.clear()
                bn.unlink(missing_ok=True)
                dong = [str(y) for y in ("don_rac.py", lenh, "--repo", REPO, "--remote", k.mc, "--guong", k.t / "guong", "--bien-nhan", bn, *ds)]
                with contextlib.redirect_stderr(io.StringIO()) as loi, mock.patch.object(sys, "argv", dong), \
                        mock.patch.object(subprocess, "Popen", PopenGhim), mock.patch.dict(os.environ, PATH=str(k.t)):   # PATH không có git nào
                    rc = m.main()
                dat, o = not hong and lech < toi_da, f"{lenh} {' '.join(y for y in map(str, ds) if y in CO_CHE_DO)} {kieu} lệch {lech} hỏng {hong!r}: "
                mong = "FLR" * min(lech + (not hong), toi_da) + "FLR"[:"FLR".index(hong) + 1 if hong else 0]
                do = "".join(vet).partition("G")
                bang((rc, bn.exists(), do[0], do[1]) == (((7, False) if toi_gh else (0, True)) + (mong, "G") if dat else (3, False, mong, "")), f"{o}rc={rc}, {do[:2]} {loi.getvalue()[:200]}")
                if not dat:
                    tin = loi.getvalue()
                    bang("gương lệch" not in tin if hong else tin.splitlines() == [f"DỪNG [3]: gương lệch máy chủ: thiếu {doi[0][0]} thừa {doi[0][1]}"],
                         f"{o}sai thông điệp: {tin}")
                    continue
                if toi_gh:
                    continue
                muc = json.loads(bn.read_bytes())["muc"]
                if lenh == "nhanh":
                    bang({f"refs/heads/{x['dich']} {x['sha']}" for x in muc if x["loai"] == "nhanh"}
                         == {d for d in ref(k.mc).splitlines() if "refs/heads/" in d and "/master " not in d}, f"{o}xét sai tập nhánh: {muc}")
                if lenh == "pr":
                    bang([(x["dich"], x["trang_thai"]) for x in muc] == [("#5", "se_lam" if kieu == "them" or not lech else "khong_do_duoc")],
                         f"{o}xét PR theo gương cũ: {muc}")


# ------------------------------------------------------------------ script bọc của lịch dọn máy (#2244)

NAP_BOC = "s = u.spec_from_file_location('boc', {!r})\nb = u.module_from_spec(s)\ns.loader.exec_module(b)\nm = b.nap(MA)\n"
TEN_BOC = ("xu_ly_git", "xu_ly_thuong", "gh", "dung_guong", "neo_may_chu", "con_moi", "sao_luu_git", "lenh_may", "main", "chot_them", "kiem_moi_truong")


def may_boc(k, goc, chen="", **kw):
    """Chạy `may` qua script bọc, kèm `--goc-clone` như lịch gọi; `chen` chạy sau khi bọc, thấy script bọc `b` và công cụ đã bọc `m`."""
    return chay_may(k, goc, chen=NAP_BOC.format(str(MA["boc"])) + f"sys.argv += ['--goc-clone', {str(goc / 'work')!r}]\n" + chen, **kw)


def nap_boc(k, **thay):
    """Nạp script bọc quanh một công cụ giả chỉ có các tên nó đòi; `thay` là hành vi của công cụ giả. Trả (script bọc, công cụ đã bọc)."""
    spec = importlib.util.spec_from_file_location("boc_thu", MA["boc"])
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    gia = k.t / "cong_cu_gia.py"
    gia.write_text(f"class {'Khac' if thay.get('thieu') == 'Dung' else 'Dung'}(Exception):\n    def __init__(self, ma, ly_do):\n        self.ma, self.ly_do = ma, ly_do\nGOI = {{}}\n"
                   + "".join(f"def {t}(*a, **kw):\n    return GOI[{t!r}](*a, **kw)\n" for t in TEN_BOC if t != thay.get("thieu")), encoding="utf-8")
    m = b.nap(gia)
    m.GOI.update(thay)
    return b, m


def cay_du(p):
    """Mọi mục từ chính `p` trở xuống, kèm loại: liên kết cùng đích, tệp cùng byte, hay thư mục. Index của chính `p` thì lấy mọi mục và cờ
    thay cho byte, vì công cụ chạy `git status` ở lượt áp dụng làm mốc giờ trong index đổi."""
    anh = {os.path.relpath(x, p): ("lk", os.readlink(x)) if x.is_symlink() else ("tep", x.read_bytes()) if x.is_file() else ("thu_muc", x.is_dir()) for x in (p, *p.rglob("*"))}
    if os.path.join(".git", "index") in anh:
        muc = []
        anh[os.path.join(".git", "index")] = repr(loi_cua(RuntimeError, lambda: muc.append(g(p, "--no-optional-locks", "ls-files", "-s", "-v"))) or muc)
    return anh


def them_ban_index(c):
    """Để trong index của `c` một bản của tệp `a` mà trên đĩa và ở `HEAD` không có."""
    cu = (c / "a").read_bytes()
    (c / "a").write_bytes(b"chi con trong index\n"), g(c, "add", "a"), (c / "a").write_bytes(cu)


def kiem_goi(k, d, c, cu):
    """Cây ở `HEAD` của `c`, áp `diff.patch` rồi bung tệp chưa theo dõi, phải ra đúng ảnh `cu` chụp trước khi xoá (trừ `.git`)."""
    goi, ra = next(Path(k.muc(d, "thu_muc", str(c))[0]["ban_va"]).rglob("diff.patch")).parent, k.t / "bung" / c.name
    ra.parent.mkdir(exist_ok=True), g(k.t, "clone", "-q", "--no-checkout", k.mc, ra), g(ra, "checkout", "-q", "--detach", cu[os.path.join(".git", "refs", "heads", "master")][1].decode().strip())
    bang((loi := loi_cua(RuntimeError, g, ra, "apply", "--binary", goi / "diff.patch")) is None, f"{c.name}: không áp được diff.patch: {loi}")
    with tarfile.open(goi / "untracked.tar.gz") as x:
        bang((loi := loi_cua(tarfile.TarError, x.extractall, ra, filter="tar")) is None, f"{c.name}: không bung được gói: {loi}")
    thay, goc = ({x: v for x, v in cay.items() if Path(x).parts[:1] != (".git",)} for cay in (cay_du(ra), cu))
    bang(thay == goc, f"{c.name}: gói sao lưu dựng lại khác clone đã xoá: {thay}")


def cay_byte(p):
    return {x.relative_to(p).as_posix(): x.read_bytes() for x in Path(p).rglob("*") if x.is_file()}


def loi_cua(loai, ham, *a, **kw):
    """Lỗi thuộc `loai` mà `ham` ném, `None` khi nó chạy xong."""
    try:
        ham(*a, **kw)
    except loai as e:
        return e


@ca
def r2244a_giu_kho_dang_cho_dung_chung():
    """Kho cho mượn đối tượng, và kho chứa thư mục git của clone khác, thì giữ; kho không ai dùng thì vẫn đổi tên."""
    with kho() as k:
        dung_packet(k)
        goc, nguon = dung_may(k, "nguon", "master")
        muon = goc / "work/muon"
        g(k.t, "clone", "-q", "--shared", nguon, muon)
        chinh = dung_may(k, "chinh", "master")[1]
        tach = goc / "work/tach"
        g(k.t, "clone", "-q", "--separate-git-dir", chinh / ".git/cua-tach", k.mc, tach)
        rieng = dung_may(k, "rieng", "master")[1]
        for c in (nguon, muon, chinh, tach, rieng):
            lam_cu(c)
        cu = cay_byte(rieng)
        _, d, _ = may_boc(k, goc, ap=True)
        bang(all(tt(d, "thu_muc", c) == ("giu", "may.nguon_chung") and c.exists() for c in (nguon, chinh)), f"{d['muc']}")
        bang(tt(d, "thu_muc", rieng) == ("da_lam", "D8.doi_ten") and not rieng.exists(), f"{d['muc']}")
        bang([cay_byte(x) for x in (goc / "work").glob("rieng.*")] == [cu], "đổi tên phải giữ nguyên từng tệp")


@ca
def r2244b_thu_muc_hong_va_lien_ket_ra_ngoai():
    """Thư mục không đọc được vẫn làm công cụ thôi xoá, như khi không có script bọc. Đích nằm ngoài gốc clone thì giữ. Thiếu tên thì không nạp."""
    with kho() as k:
        goc, c1, h, con = _dung_1997(k)
        sot = k.t / "work2/.dang-xoa-cu"     # gốc thứ hai được xét sau thư mục hỏng
        g(k.t, "clone", "-q", "-b", "master", k.mc, sot), them_ban_index(sot), (sot / "x").write_text("rieng")
        anh_sot = cay_du(sot)
        _, d, _ = may_boc(k, goc, f"sys.argv += ['--goc-clone', {str(sot.parent)!r}]\n", ap=True, rc_mong=3)
        bang(tt(d, "thu_muc", sot) == ("giu", "may.phan_sot") and cay_du(sot) == anh_sot, f"phần sót sau thư mục hỏng: {d['muc']}")
        bang(con() == [False, True, True, True, True] and tt(d, "thu_muc", c1) == ("da_lam", "D8.doi_ten"), f"{d['muc']}")
        bang(tt(d, "thu_muc", h) == ("khong_do_duoc", "D8.doc_loi") and tt(d, "thu_muc", goc / f"work/d0{DUOI_CU}") == ("giu", "D8.doc_loi"), f"{d['muc']}")
        goi, ghi, ngoai = [], [], k.t / "ngoai/x"
        _, m = nap_boc(k, xu_ly_git=lambda a, bn, td, p, *con: goi.append(p))
        a, bn = SimpleNamespace(goc_clone=[str(goc / "work")], ap_dung=True), SimpleNamespace(them=lambda loai, p, *x, **kw: ghi.append((p, *x, kw["ma"])))
        ngoai.mkdir(parents=True), m.xu_ly_git(a, bn, None, ngoai, "clone", None, None, {}, goc)
        bang(ghi == [(ngoai, "giu", "may.lien_ket")] and not goi, f"{ghi} {goi}")
        for t in (*TEN_BOC, "Dung"):
            bang(f"thiếu {t};" in str(loi_cua((SystemExit, AttributeError), nap_boc, k, thieu=t)), f"công cụ thiếu {t} mà vẫn nạp")


@ca
def r2244c_doc_github_va_guong():
    """`GET` lỗi thì hỏi REST ẩn danh, lệnh ghi thì không; gương lệch thì thử tối đa ba lần, lỗi khác thì dừng ngay."""
    with kho() as k:
        def hong(*a):
            raise m.Dung(3, "gh het phien")
        b, m = nap_boc(k, gh=hong)
        hoi = []

        def mo(y, timeout):
            hoi.append((y.get_method(), y.full_url, sorted(dict(y.header_items())), y.data))
            return io.BytesIO(b'{"state": "open"}')
        with mock.patch.object(b.urllib.request, "urlopen", mo):
            bang(m.gh("repos/o/r/issues/1") == {"state": "open"} and hoi == [("GET", "https://api.github.com/repos/o/r/issues/1", ["Accept", "User-agent"], None)], f"{hoi}")
            for dau in (("POST",), ("PATCH", {"state": "closed"})):
                bang(loi_cua(m.Dung, m.gh, "repos/o/r/issues/1", *dau) and len(hoi) == 1, "lệnh ghi không được lùi về REST")
        for loi in (OSError("mat mang"), ValueError("json hong")):
            with mock.patch.object(b.urllib.request, "urlopen", side_effect=loi):
                e = loi_cua(m.Dung, m.gh, "repos/o/r/issues/1")
                bang(e and e.ma == 3 and "gh het phien" in e.ly_do and str(loi) in e.ly_do, f"REST lỗi: {e}")
        for ly_do, so_lan_lech, mong in (("gương lệch máy chủ", 2, 3), ("gương lệch máy chủ", 9, 3), ("gương có thứ lạ", 1, 1)):
            lan, tra = [], []

            def guong(a):
                lan.append(1)
                if len(lan) <= so_lan_lech:
                    raise m.Dung(3, ly_do)
                return "guong"
            m.GOI["dung_guong"] = guong
            e = loi_cua(m.Dung, lambda: tra.append(m.dung_guong(None)))
            bang(len(lan) == mong and tra == ["guong"] * (so_lan_lech == 2) and (e is None) == bool(tra), f"{ly_do}: {len(lan)} lần, {e}")


@ca
def r2244d_cung_quyet_dinh_voi_cong_cu():
    """Hỏi neo theo lô và đo tuổi bỏ `.git` cho cùng kết quả với công cụ ở từng bố trí."""
    with kho() as k:
        dung_packet(k)
        ten = ("sach", "chua_day", "stash", "tag_tot", "tag_la", "tag_blob", "blob", "mo_coi", "moi", "moi_sau", "moi_git")
        for x in ten:
            goc, c = dung_may(k, x, "master")
            if x == "chua_day":
                ghi_commit(c, "rieng", "x\n"), g(c, "branch", "giu_lai"), g(c, "reset", "-q", "--hard", "origin/master")
            elif x == "stash":
                (c / "a").write_text("doi\n"), g(c, "stash", "-q")
            elif x == "tag_tot":
                g(c, "tag", "-a", "-m", "t", "t1")
            elif x == "tag_la":
                g(c, "tag", "-a", "-m", "t", "t1", ghi_commit(c, "rieng", "x\n")), g(c, "reset", "-q", "--hard", "origin/master")
            elif x == "tag_blob":
                g(c, "tag", "-a", "-m", "t", "t1", g(c, "hash-object", "-w", "--stdin", nhap=b"blob rieng"))
            elif x == "mo_coi":     # commit còn trong gương nhưng nhánh giữ nó trên máy chủ đã xoá
                k.nhanh("tam"), chay_may(k, goc, rc_mong=None), g(c, "fetch", "-q", "origin", "tam:tam"), g(k.mc, "update-ref", "-d", "refs/heads/tam")
                mo_coi = g(c, "rev-parse", "tam")
            elif x == "blob":
                g(c, "update-ref", "refs/la/x", g(c, "hash-object", "-w", "--stdin", nhap=b"blob rieng"))
            lam_cu(c)
            if x == "moi":
                (c / "them").write_text("x")
            elif x == "moi_sau":
                (c / "thu").mkdir(), (c / "thu/them").write_text("x")
            elif x == "moi_git":
                dat_gio(c / ".git/config", time.time())
        _, d1, _ = chay_may(k, goc, rc_mong=3)
        _, d2, _ = may_boc(k, goc, rc_mong=3)
        mong = {"tag_blob": "khong_do_duoc", "sach": "se_lam", "tag_tot": "se_lam", "moi_git": "se_lam"}
        bang(g(k.t / "guong", "cat-file", "-t", mo_coi) == "commit" and not g(k.t / "guong", "for-each-ref", "--contains", mo_coi), "mo_coi: gương phải còn commit mà không còn ref giữ")
        for x in ten:
            goc_, boc_ = ([(m["trang_thai"], m["ma"]) for m in k.muc(d, "thu_muc", str(goc / "work" / x))] for d in (d1, d2))
            bang(goc_ == boc_ and [m[0] for m in goc_] == [mong.get(x, "giu")], f"{x}: công cụ {goc_}, qua script bọc {boc_}")


@ca
def r2244e_sao_luu_va_go():
    """Xoá thật: tệp chưa theo dõi nằm đủ trong gói, sửa đổi thì đi đường của công cụ, gói lệch thì giữ. Gỡ: đổi tên trước, phần sót có sẵn thì để nguyên."""
    with kho() as k:
        dung_packet(k)
        ds = {}
        for x in ("them", "sua", "lech"):
            goc, c = dung_may(k, x + DUOI_CU, "master")
            (c / "moi.txt").write_text(f"rieng {x}\n")
            if x == "sua":
                (c / "a").write_text("sua\n")
            lam_cu(c)
            ds[x] = c
        g(k.t, "clone", "-q", "-b", "master", k.mc, sot := goc / "work/.dang-xoa-cu"), them_ban_index(sot)
        (sot / "x/rong").mkdir(parents=True), (sot / "x/y").write_bytes(b"rieng")
        anh_sot = cay_du(sot)
        lech = """goc_add = b.tarfile.TarFile.add
def them_lech(t, p, **kw):
    if "lech" in str(p):
        open(p, "a").write("doi giua chung")
        r = goc_add(t, p, **kw)
        open(p, "w").write("khac")
        return r
    return goc_add(t, p, **kw)
b.tarfile.TarFile.add = them_lech
"""
        _, d, _ = may_boc(k, goc)
        bang(tt(d, "thu_muc", sot) == ("giu", "may.phan_sot") and cay_du(sot) == anh_sot, f"chạy khô: {d['muc']}")
        con_lech = {**cay_byte(ds["lech"]), "moi.txt": b"khac"}
        _, d, _ = may_boc(k, goc, lech, ap=True, rc_mong=4)
        for x in ("them", "sua"):
            m = k.muc(d, "thu_muc", str(ds[x]))[0]
            bang(m["trang_thai"] == "da_lam" and not [y for y in ds[x].parent.iterdir() if ds[x].name in y.name], f"{x}: {m}")
            va = next(Path(m["ban_va"]).rglob("diff.patch"), None)
            if x == "sua":     # áp phần sửa lên bản sạch phải ra đúng tệp đã mất
                bang(va, "mất phần sửa"), g(k.t, "clone", "-q", k.mc, k.t / "lai"), g(k.t / "lai", "apply", va)
                bang((k.t / "lai/a").read_bytes() == b"sua\n", "mất phần sửa")
            with tarfile.open(next(Path(m["ban_va"]).rglob("untracked.tar.gz"))) as t:
                bang(t.extractfile("moi.txt").read() == f"rieng {x}\n".encode(), f"{x}: gói thiếu nội dung")
        m = k.muc(d, "thu_muc", str(ds["lech"]))[0]
        bang(m["trang_thai"] == "loi" and "gói sao lưu lệch tệp moi.txt" in m["ghi_chu"] and {**cay_byte(ds["lech"]), ".git/index": con_lech[".git/index"]} == con_lech, f"gói lệch: {m}")
        bang(tt(d, "thu_muc", sot) == ("giu", "may.phan_sot") and cay_du(sot) == anh_sot, f"phần sót: {d['muc']}")
        (b, _), cay = nap_boc(k), k.t / "cay"
        (cay / "d").mkdir(parents=True), (cay / "d/x").write_text("x")
        with mock.patch.object(b.os, "rename", side_effect=PermissionError("dang mo")):
            bang(loi_cua(PermissionError, b.xoa_cay, cay) and cay_byte(cay) == {"d/x": b"x"}, "đổi tên hỏng mà đã mất tệp")
        bang(b.xoa_cay(cay) is None and not cay.exists() and not (k.t / ".dang-xoa-cay").exists(), "gỡ còn sót")


@ca
def r2244h_khong_mat_phan_sua_bi_che():
    """Cờ index hay mốc giờ che phần sửa của tệp theo dõi thì giữ nguyên clone, dù có tệp chưa theo dõi hay không; clone có kho con cũng giữ. Clone sạch, clone chỉ lấy một phần cây, và clone có thay đổi git thấy được vẫn được dọn như thường."""
    with kho() as k:
        dung_packet(k)
        ds, thay_quyen = {}, {}
        for x in ("assume-unchanged", "skip-worktree", "moc-gio", "assume-unchanged+moi", "skip-worktree+moi", "moc-gio+moi", "add-roi-assume-unchanged", "add-roi-skip-worktree", "doi-quyen", "doi-quyen-git-bo-qua", "chi-co-assume-unchanged", "chi-co-skip-worktree", "kho-con", "worktree", "sach", "mot-phan", "da-add", "tep-HEAD"):
            if x == "tep-HEAD":     # tệp theo dõi trùng tên với ref
                k.nhanh("them-head", tep={"HEAD": "x\n"}), k.gop("them-head")
            goc, c = dung_may(k, x.replace("+", "-") + DUOI_CU, "master")
            if x == "worktree":
                c = c.with_name("wt" + DUOI_CU)
                g(goc, "worktree", "add", "-q", "--detach", c, "origin/master")
            co, cu = x.removesuffix("+moi"), (c / "a").read_bytes()
            if x != co:
                (c / "moi.txt").write_bytes(b"rieng\n")
            if co == "moc-gio":     # cùng cỡ, cùng mốc giờ, git không so ctime: index cũ tin là chưa đổi
                g(c, "config", "core.trustctime", "false"), lam_cu(c), g(c, "update-index", "--refresh")
                luc = (c / "a").stat().st_mtime_ns
                (c / "a").write_bytes(cu[::-1].swapcase()), os.utime(c / "a", ns=(luc, luc))
                bang((c / "a").read_bytes() != cu, "mẫu mốc giờ không đổi gì")
            elif x == "mot-phan":
                g(c, "update-index", "--skip-worktree", "a"), (c / "a").unlink()
            elif x.startswith("add-roi-"):     # tên tệp đã có trong `git diff HEAD`, còn lần sửa tiếp sau đó thì không
                (c / "a").write_bytes(b"sua\n"), g(c, "add", "a"), g(c, "update-index", "--" + x.removeprefix("add-roi-"), "a")
                (c / "a").write_bytes(b"sua tiep\n"), bang("tiep" not in g(c, "diff", "HEAD", "--"), f"{x}: git thấy lần sửa tiếp")
            elif x.startswith("doi-quyen"):     # chỉ đổi quyền chạy sau khi add: git chỉ kể nó khi `core.filemode` bật (Windows thì tắt)
                (c / "a").write_bytes(b"sua\n"), g(c, "add", "a"), g(c, "update-index", "--assume-unchanged", "a")
                if x == "doi-quyen-git-bo-qua":
                    g(c, "config", "core.filemode", "false")
                thay_quyen[x] = g(c, "config", "core.filemode") == "true"
                quyen = (c / "a").stat().st_mode
                (c / "a").chmod(0o755)
                bang(not thay_quyen[x] or (c / "a").stat().st_mode != quyen, f"{x}: mẫu không đổi được quyền")
                bang("mode" not in g(c, "diff", "HEAD", "--"), f"{x}: git thấy lần đổi quyền")
            elif x.startswith("chi-co-"):     # có cờ mà không đổi gì: dọn như clone sạch
                g(c, "update-index", "--" + x.removeprefix("chi-co-"), "a")
            elif x == "kho-con":
                (c / "con").mkdir(), g(c, "update-index", "--add", "--cacheinfo", f"160000,{g(c, 'rev-parse', 'HEAD')},con")
            elif x == "da-add":     # tệp mới và tệp đổi tên, đã `git add` mà chưa commit; rồi có tệp mới mang tên cũ
                (c / "them.txt").write_bytes(b"moi add\n"), g(c, "add", "them.txt"), g(c, "mv", "a", "a2"), (c / "a").write_bytes(b"ten cu\n")
            elif x not in ("sach", "tep-HEAD"):
                g(c, "update-index", "--" + ("assume-unchanged" if x == "worktree" else co), "a"), (c / "a").write_bytes(b"sua\n")
            thay = x in ("da-add", "kho-con") or x.startswith(("add-roi-", "doi-quyen"))
            bang((g(c, "status", "--porcelain") == "") == (x == co and not thay) and (g(c, "diff", "HEAD", "--") == "") != thay, f"{x}: tiền điều kiện sai")
            if co != "moc-gio":
                lam_cu(c)
            elif x != co:
                dat_gio(c / "moi.txt", time.time() - 3 * 86400), dat_gio(c, time.time() - 3 * 86400)
            ds[x] = c, cay_du(c), index_cua(c)
        for ap in (False, True):
            _, d, _ = may_boc(k, goc, ap=ap)
            for x, (c, cu, chi_muc) in ds.items():
                bang(not c.exists() or index_cua(c) == chi_muc, f"ap={ap} {x}: index của clone bị ghi")
                if x in ("sach", "mot-phan", "da-add", "tep-HEAD") or x.startswith("chi-co-") or thay_quyen.get(x) is False:
                    bang(tt(d, "thu_muc", c) == ("da_lam" if ap else "se_lam", None) and [y.name for y in c.parent.iterdir() if c.name in y.name] == [c.name] * (not ap), f"ap={ap} {x}: {d['muc']}")
                else:
                    bang(tt(d, "thu_muc", c) == ("giu", "may.sua_bi_che") and cay_du(c) == cu, f"ap={ap} {x}: mất phần sửa: {d['muc']}")
                    bang(x not in thay_quyen or (c / "a").stat().st_mode & 0o777 == 0o755, f"ap={ap} {x}: mất lần đổi quyền")
                    bang(not x.startswith("add-roi-") or g(c, "show", ":a") == "sua", f"ap={ap} {x}: index không còn đọc được bản đã add")
        for x in ("da-add", *(x for x in thay_quyen if not thay_quyen[x])):
            kiem_goi(k, d, *ds[x][:2])


@ca
def r2244f_con_thu_phai_giu_ben_trong():
    """Xoá thật một thư mục thường, clone hay worktree mà bên trong còn kho git khác hay phần sót thì giữ cả hai. Bên trong không có gì như vậy thì xoá như thường."""
    with kho() as k:
        dung_packet(k)
        goc, c = dung_may(k, "co-kho" + DUOI_CU, "master")
        sach, trong = (dung_may(k, x, "master")[1] for x in ("sach" + DUOI_CU, "trong"))
        nhom, sot, thuong, khong_dau, cua_7 = (goc / "work" / x for x in ("nhom", "nhom-sot", "thuong", "khong-dau", "zz-packet-7"))
        hoa, treo, c_hoa = goc / "work/hoa", goc / "work/treo", dung_may(k, "c-hoa" + DUOI_CU, "master")[1]
        for x in ("7", "9"):
            k.st["issues"][x] = {"state": "closed", "body": "", "comments": []}
        k.luu()
        for x in (nhom, sot, thuong, khong_dau, cua_7, hoa, treo):
            (x / "tang").mkdir(parents=True), (x / "tang/x.txt").write_bytes(b"rieng")
            if x != khong_dau:     # đủ điều kiện xoá theo luật thư mục thường
                (x / ".don-rac.json").write_text('{"packet_issue": %d}' % (7 if x == cua_7 else 9))
        wt = nhom / "tang" / ("wt" + DUOI_CU)     # worktree tới hạn, có phần sửa bị che, nằm trong một thư mục cũng tới lượt xoá
        g(goc, "worktree", "add", "-q", "--detach", wt, "origin/master")
        g(wt, "update-index", "--assume-unchanged", "a"), (wt / "a").write_bytes(b"sua\n")
        la = sot / "tang" / ("la" if os.name == "nt" else os.fsdecode(b"la\xff\n"))     # tên không phải UTF-8 vẫn phải ghi được vào biên nhận
        (la / ".dang-xoa-cu").mkdir(parents=True), (khong_dau / "tang/.dang-xoa-cu").mkdir()
        trong.rename(c / "trong")
        (hoa / (".dang-xoa-cu" if os.name == "nt" else ".GIT")).mkdir(), tao_symlink(treo / ".git", "khong-co")     # thư mục thường: tên `.git` ở ngay gốc cũng không phải của nó
        (c_hoa / (".dang-xoa-cu" if os.name == "nt" else ".GIT")).mkdir()     # Windows không phân biệt hoa thường nên dùng tên khác
        them_ban_index(c), them_ban_index(c_hoa)     # P1 xét trước P2, nên mã vẫn là `ben_trong`
        wt_sach = goc / "work" / ("wt-gon" + DUOI_CU)
        g(goc, "worktree", "add", "-q", "--detach", wt_sach, "origin/master")
        for x in (c, sach, nhom, sot, thuong, khong_dau, cua_7, hoa, treo, c_hoa, wt_sach):
            lam_cu(x)
        ma = {wt: "sua_bi_che", nhom: "ben_trong", sot: "ben_trong", c: "ben_trong", hoa: "ben_trong", treo: "ben_trong", c_hoa: "ben_trong"}
        truoc, chi_muc = {x: cay_du(x) for x in ma}, index_cua(wt)
        for ap in (False, True):
            kq = []
            loi = loi_cua(RuntimeError, lambda: kq.append(may_boc(k, goc, ap=ap)[1]))
            bang("surrogates" not in str(loi), f"ap={ap}: không ghi được biên nhận vì tên lạ")
            if loi:
                raise loi
            d = kq[0]
            bang(index_cua(wt) == chi_muc, f"ap={ap}: index của worktree bị ghi")
            for x, cu in truoc.items():
                bang(tt(d, "thu_muc", x) == ("giu", "may." + ma[x]) and cay_du(x) == cu, f"ap={ap} {x.name}: {d['muc']}")
            bang(tt(d, "thu_muc", khong_dau) == ("giu", "D8.dau"), f"thư mục không có dấu: {d['muc']}")
            if not ap:
                _, d7, _ = may_boc(k, goc, packet=7, rc_mong=0)     # `zz-packet-7` xếp sau cùng: có mục của nó là lượt đã đi hết
                bang([(m["dich"], m["trang_thai"], m["ma"]) for m in d7["muc"] if m["loai"] == "thu_muc"] == [(str(khong_dau), "giu", "D8.dau"), (str(cua_7), "se_lam", None)], f"chế độ theo packet: {d7['muc']}")
            for x in (sach, thuong, cua_7, wt_sach):
                bang(tt(d, "thu_muc", x) == ("da_lam" if ap else "se_lam", None) and [y.name for y in x.parent.iterdir() if x.name in y.name] == [x.name] * (not ap), f"ap={ap} đối chứng {x.name}: {d['muc']}")


@ca
def r2244g_xem_ben_trong_dung_pham_vi_go():
    """Phép xem bên trong: thấy tên `.git` và `.dang-xoa-*` ở mọi tầng, bỏ `.git` của chính nó, không đi qua liên kết và junction, lỗi đọc thì ném ra."""
    with kho() as k:
        (b, _), cay, ngoai = nap_boc(k), k.t / "cay", k.t / "ngoai"
        (cay / ".git/modules/.git").mkdir(parents=True), (cay / "d/noi/e").mkdir(parents=True), (ngoai / ".git").mkdir(parents=True)
        tao_symlink(cay / "lk", ngoai)
        bang(b.ben_trong(cay, ".git") is None and b.ben_trong(cay, None) == ".git", "tên `.git` ở tầng gốc")
        for x in ("d/noi/.GIT", "d/.git", ".dang-xoa-a"):
            (cay / x).mkdir()
            thay = b.ben_trong(cay, ".git")
            bang(thay == os.path.join(*x.split("/")), f"{x}: {thay}")
            (cay / x).rmdir()
        (cay / "d/noi/.git").mkdir()
        (k.t / "sach/noi").mkdir(parents=True), (k.t / "sach/noi/tep").write_bytes(b"")
        that = os.scandir
        loi_gia = {"stat": OSError(5, "khong hoi duoc loai"), "mo": PermissionError(13, "khong mo duoc"), "dau": OSError(5, "hong o muc dau"), "sau": OSError(5, "hong sau cac muc")}

        def scandir(loi):     # "noi" là junction (loi None), hoặc hỏng đúng một giai đoạn: hỏi loại, mở, đọc mục đầu, đọc tiếp sau khi đã trả hết mục
            def doc(thu, noi):
                if noi and loi == "dau":
                    raise loi_gia[loi]
                for e in that(thu):
                    def loai(e=e, **kw):
                        if loi == "stat":
                            raise loi_gia[loi]
                        return SimpleNamespace(st_mode=e.stat(**kw).st_mode, st_reparse_tag=0 if loi else 0xA0000003)
                    yield SimpleNamespace(name=e.name, path=e.path, stat=loai) if e.name == "noi" else e
                if noi and loi == "sau":
                    raise loi_gia[loi]

            def mo(thu):
                if (noi := os.path.basename(thu) == "noi") and loi == "mo":
                    raise loi_gia[loi]
                return doc(thu, noi)
            return mo

        def xem(*doi_so):     # [kết quả], hay chính lỗi được ném ra
            ra = []
            return loi_cua(OSError, lambda: ra.append(b.ben_trong(*doi_so))) or ra
        for loi in (None, *loi_gia):
            nem = loi_gia.get(loi, [None])
            with mock.patch.object(b.os, "scandir", scandir(loi)):
                thay = [xem(cay, ".git")] + [xem(k.t / x, y) for x in ("sach", "sach/noi") for y in (".git", None)]
                thay += [xem(cay / "d/noi", y) for y in (".git", None)]     # mục phải giữ ở chính thư mục gốc hỏng
            goc, sach = ([".git"] if loi in (None, "stat", "sau") else nem), [[None] if loi == "stat" else nem] * 3
            bang(thay == [[os.path.join("d", "noi", ".git")] if loi == "sau" else nem, nem, nem, *sach, goc], f"{loi}: {thay}")


@ca
def r2244i_khong_mat_ban_chi_con_trong_index():
    """Bản đã `git add` mà trên đĩa không còn thì gói sao lưu không có nó, nên giữ nguyên clone. Bản đã add còn nguyên trên đĩa thì dọn như thường."""
    with kho() as k:
        dung_packet(k)
        ds = {}
        for x in ("tra-lai", "sua-tiep", "xoa-tep-moi", "cay-mot-phan", "moc-gio", "con-tren-dia"):
            goc, c = dung_may(k, x + DUOI_CU, "master")
            a, cu = c / ("moi.txt" if x == "xoa-tep-moi" else "a"), (c / "a").read_bytes()
            a.write_bytes(b"da add\n"), g(c, "add", a.name)
            if x == "tra-lai":
                a.write_bytes(cu)
            elif x == "sua-tiep":
                a.write_bytes(b"sua tiep\n")
            elif x == "moc-gio":     # sửa tiếp mà cùng cỡ, cùng mốc giờ: index của clone tin là chưa đổi
                g(c, "config", "core.trustctime", "false"), lam_cu(c), g(c, "update-index", "--refresh")
                luc = a.stat().st_mtime_ns
                a.write_bytes(b"DA ADD\n"), os.utime(a, ns=(luc, luc)), bang(g(c, "diff", "--name-only") == "", "mẫu mốc giờ: git thấy lần sửa tiếp")
            elif x != "con-tren-dia":
                a.unlink()
            if x == "cay-mot-phan":
                g(c, "update-index", "--skip-worktree", "a")
            bang(g(c, "show", ":" + a.name) in ("da add", "da add\n") and (x == "con-tren-dia") == (a.exists() and a.read_bytes() == b"da add\n"), f"{x}: tiền điều kiện sai")
            if x != "moc-gio":
                lam_cu(c)
            ds[x] = c, cay_du(c), index_cua(c)
        for ap in (False, True):
            _, d, _ = may_boc(k, goc, ap=ap)
            for x, (c, cu, chi_muc) in ds.items():
                bang(not c.exists() or index_cua(c) == chi_muc, f"ap={ap} {x}: index của clone bị ghi")
                if x == "con-tren-dia":
                    bang(tt(d, "thu_muc", c) == ("da_lam" if ap else "se_lam", None) and [y.name for y in c.parent.iterdir() if c.name in y.name] == [c.name] * (not ap), f"ap={ap} {x}: {d['muc']}")
                    if ap:
                        kiem_goi(k, d, c, cu)
                else:
                    bang(tt(d, "thu_muc", c) == ("giu", "may.sua_bi_che") and cay_du(c) == cu, f"ap={ap} {x}: mất bản đã add: {d['muc']}")
                    bang(g(c, "show", ":" + ("moi.txt" if x == "xoa-tep-moi" else "a")) == "da add", f"ap={ap} {x}: index không còn đọc được bản đã add")


@ca
def r2244j_tep_theo_doi_bi_the_cho():
    """Tệp theo dõi bị cờ che mà nay là thư mục, hay nằm sau một liên kết, thì git coi là đã xoá: dọn như thường, thứ thế chỗ vào gói. Có bản đã add thì giữ."""
    with kho() as k:
        dung_packet(k), k.nhanh("them-d", tep={"d/b": "goc\n"}), k.gop("them-d")
        ngoai, ds = k.t / "ngoai", {}
        ngoai.mkdir(), (ngoai / "b").write_bytes(b"ngoai\n")
        anh_ngoai = cay_du(ngoai)
        for co in ("skip-worktree", "assume-unchanged"):
            for x in ("thu-muc", "lien-ket", "thu-muc-da-add", "lien-ket-da-add"):
                goc, c = dung_may(k, f"{x}-{co}{DUOI_CU}", "master")
                if "add" in x:
                    (c / "d/b").write_bytes(b"da add\n"), g(c, "add", "d/b")
                g(c, "update-index", "--" + co, "d/b"), (c / "d/b").unlink()
                if x.startswith("thu-muc"):
                    (c / "d/b").mkdir(), (c / "d/b/rieng.txt").write_bytes(b"rieng\n")
                else:
                    (c / "d").rmdir(), tao_symlink(c / "d", ngoai)
                bang(("d/b" in g(c, "diff", "HEAD", "--name-only", "--")) == ("add" in x), f"{x} {co}: tiền điều kiện sai")
                lam_cu(c)
                ds[x, co] = c, cay_du(c), index_cua(c)
        for ap in (False, True):
            _, d, _ = may_boc(k, goc, ap=ap)
            bang(cay_du(ngoai) == anh_ngoai, f"ap={ap}: đích của liên kết bị đụng: {cay_du(ngoai)}")
            for (x, co), (c, cu, chi_muc) in ds.items():
                bang(not c.exists() or index_cua(c) == chi_muc, f"ap={ap} {x} {co}: index của clone bị ghi")
                if "add" in x:
                    bang(tt(d, "thu_muc", c) == ("giu", "may.sua_bi_che") and cay_du(c) == cu, f"ap={ap} {x} {co}: mất bản đã add: {d['muc']}")
                    continue
                bang(tt(d, "thu_muc", c) == ("da_lam" if ap else "se_lam", None) and [y.name for y in c.parent.iterdir() if c.name in y.name] == [c.name] * (not ap), f"ap={ap} {x} {co}: {d['muc']}")
                if ap:
                    ra = k.t / "ra" / f"{x}-{co}"     # bung gói ra phải được đúng thứ thế chỗ: loại, byte, đích của liên kết
                    with tarfile.open(next(Path(k.muc(d, "thu_muc", str(c))[0]["ban_va"]).rglob("untracked.tar.gz"))) as goi:
                        bang((loi := loi_cua(tarfile.TarError, goi.extractall, ra, filter="tar")) is None, f"{x} {co}: không bung được gói: {loi}")
                    bung, goc_d = ({t: v for t, v in cay.items() if Path(t).parts[:1] == ("d",)} for cay in (cay_du(ra), cu))
                    bang(bung == goc_d and len(list(ra.iterdir())) == 1, f"{x} {co}: gói bung ra khác thứ thế chỗ: {bung}")


DOT_BIEN = (   # (tên, tệp đích, chuỗi gốc, chuỗi thay, ca đích). Chuỗi gốc phải xuất hiện ĐÚNG MỘT lần.
    ("z_dung_ban_sao_guong_cu", "don_rac", "        self.g = dung_guong(a)", "        self.g = dung_guong(a)\n        cu = Path(f\"{self.g}-cu\")\n        shutil.rmtree(cu, ignore_errors=True)\n        shutil.copytree(self.g, cu)\n        git_ra(cu, \"update-ref\", \"-d\", \"refs/heads/x\")\n        self.g = cu", "z01_guong_lech_thi_do_lai"),
    ("z_do_mot_lan", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1)", "z01_guong_lech_thi_do_lai"),
    ("z_do_hai_lan", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" else 2)", "z01_guong_lech_thi_do_lai"),
    ("z_do_bon_lan", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" else 4)", "z01_guong_lech_thi_do_lai"),
    ("z_may_cung_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(3)", "z01_guong_lech_thi_do_lai"),
    ("z_pr_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(3 if a.lenh == \"nhanh\" else 1)", "z01_guong_lech_thi_do_lai"),
    ("z_packet_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or a.packet else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_ap_dung_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or a.ap_dung else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_dot_2_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or getattr(a, \"dot\", None) == 2 else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_ap_dung_lech_van_dung", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or a.ap_dung and a.lenh != \"may\":", "z01_guong_lech_thi_do_lai"),
    ("z_pr_that_chi_so_ten", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or a.lenh == \"pr\" and a.ap_dung and {n for n, s in may_chu} == {n for n, s in cuc_bo}:", "z01_guong_lech_thi_do_lai"),
    ("z_co_tran_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or getattr(a, \"toi_da\", None) else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_packet_kho_khong_do_lai", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or a.packet and not a.ap_dung else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_doc_dong_lenh_chi_so_ten", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or not _ and \"--ap-dung\" in sys.argv and {n for n, s in may_chu} == {n for n, s in cuc_bo}:", "z01_guong_lech_thi_do_lai"),
    ("z_lech_hon_hop_van_nhan", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or {n for n, s in may_chu} - {n for n, s in cuc_bo} and {n for n, s in cuc_bo} - {n for n, s in may_chu}:", "z01_guong_lech_thi_do_lai"),
    ("z_doc_dong_lenh_nuot_loi", "don_rac", "        for dong in git_ra(\".\", \"ls-remote\", \"--heads\", a.remote).splitlines():", "        try:\n            ds_ = git_ra(\".\", \"ls-remote\", \"--heads\", a.remote)\n        except Dung:\n            if \"--ap-dung\" not in sys.argv:\n                raise\n            may_chu, cuc_bo = {(\"?\", \"?\")}, set()\n            continue\n        for dong in ds_.splitlines():", "z01_guong_lech_thi_do_lai"),
    ("z_sua_tam_doi_so", "don_rac", "        self.g = dung_guong(a)", "        cu, a.lenh = a.lenh, \"may\" if getattr(a, \"toi_da\", None) == 1 or getattr(a, \"dot\", None) == 1 else a.lenh\n        self.g = dung_guong(a)\n        a.lenh = cu", "z01_guong_lech_thi_do_lai"),
    ("z_doc_che_do_qua_vars", "don_rac", "(1 if a.lenh == \"may\" else 3)", "(1 if a.lenh == \"may\" or vars(a).get(\"ap_dung\") else 3)", "z01_guong_lech_thi_do_lai"),
    ("z_goi_doi_doi_so", "don_rac", "        self.g = dung_guong(a)", "        self.g = dung_guong(argparse.Namespace(lenh=\"may\" if a.ap_dung else a.lenh, guong=a.guong, remote=a.remote))", "z01_guong_lech_thi_do_lai"),
    ("z_mat_tin_hieu_lech", "don_rac", "f\"gương lệch máy chủ: thiếu", "f\"snapshot máy chủ: thiếu", "z01_guong_lech_thi_do_lai"),
    ("z_tin_hieu_lech_dao_chieu", "don_rac", "thiếu {sorted(may_chu - cuc_bo)[:5]} thừa {sorted(cuc_bo - may_chu)[:5]}", "thiếu {sorted(cuc_bo - may_chu)[:5]} thừa {sorted(may_chu - cuc_bo)[:5]}", "z01_guong_lech_thi_do_lai"),
    ("z_thong_diep_them_duoi", "don_rac", "thừa {sorted(cuc_bo - may_chu)[:5]}\")", "thừa {sorted(cuc_bo - may_chu)[:5]}, đã đo lại\")", "z01_guong_lech_thi_do_lai"),
    ("z_thong_diep_khong_cat", "don_rac", "thừa {sorted(cuc_bo - may_chu)[:5]}\")", "thừa {sorted(cuc_bo - may_chu)}\")", "z01_guong_lech_thi_do_lai"),
    ("z_loi_git_mang_tin_hieu_lech", "don_rac", "        git_ra(g, \"fetch\", \"-q\", \"--prune\", \"--force\", a.remote, \"+refs/heads/*:refs/heads/*\", \"+refs/tags/*:refs/tags/*\")\n        may_chu", "        try:\n            git_ra(g, \"fetch\", \"-q\", \"--prune\", \"--force\", a.remote, \"+refs/heads/*:refs/heads/*\", \"+refs/tags/*:refs/tags/*\")\n        except Dung as e:\n            raise Dung(3, f\"gương lệch: {e.ly_do}\") from None\n        may_chu", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_khong_fetch", "don_rac", "        git_ra(g, \"fetch\",", "        _ or git_ra(g, \"fetch\",", "z01_guong_lech_thi_do_lai"),
    ("z_nuot_loi_fetch", "don_rac", "        git_ra(g, \"fetch\",", "        git(g, \"fetch\",", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_nuot_loi_fetch", "don_rac", "        git_ra(g, \"fetch\",", "        (git if _ else git_ra)(g, \"fetch\",", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_nuot_loi_ls_remote", "don_rac", "        for dong in git_ra(\".\", \"ls-remote\", \"--heads\", a.remote).splitlines():", "        try:\n            ds_ = git_ra(\".\", \"ls-remote\", \"--heads\", a.remote)\n        except Dung:\n            if not _:\n                raise\n            continue\n        for dong in ds_.splitlines():", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_nuot_loi_doc_ref", "don_rac", "        for dong in git_ra(g, \"for-each-ref\", \"--format=%(refname:lstrip=2) %(objectname)\", \"refs/heads\").splitlines():", "        try:\n            ds_ = git_ra(g, \"for-each-ref\", \"--format=%(refname:lstrip=2) %(objectname)\", \"refs/heads\")\n        except Dung:\n            if not _:\n                raise\n            continue\n        for dong in ds_.splitlines():", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_bo_prune", "don_rac", "\"-q\", \"--prune\", \"--force\", a.remote,", "\"-q\", *([] if _ else [\"--prune\"]), \"--force\", a.remote,", "z01_guong_lech_thi_do_lai"),
    ("z_do_lai_bo_tag", "don_rac", "\"+refs/tags/*:refs/tags/*\")\n        may_chu", "*([] if _ else [\"+refs/tags/*:refs/tags/*\"]))\n        may_chu", "z01_guong_lech_thi_do_lai"),
    ("z_bo_qua_ref_thua", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu <= cuc_bo:", "z01_guong_lech_thi_do_lai"),
    ("z_bo_qua_ref_thieu", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu >= cuc_bo:", "z01_guong_lech_thi_do_lai"),
    ("z_pr_chi_so_ten", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or a.lenh == \"pr\" and {n for n, s in may_chu} == {n for n, s in cuc_bo}:", "z01_guong_lech_thi_do_lai"),
    ("z_nhanh_chi_so_ten", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo or a.lenh == \"nhanh\" and {n for n, s in may_chu} == {n for n, s in cuc_bo}:", "z01_guong_lech_thi_do_lai"),
    ("z_doi_lan_cuoi", "don_rac", "        if may_chu == cuc_bo:", "        if may_chu == cuc_bo and (_ == 2 or a.lenh == \"may\"):", "z01_guong_lech_thi_do_lai"),
    ("z_lech_het_van_dung_guong", "don_rac", "    raise Dung(3, f\"gương lệch máy chủ: ", "    return g\n    raise Dung(3, f\"gương lệch máy chủ: ", "z01_guong_lech_thi_do_lai"),
    ("tag_cu_rev_parse", "don_rac", "        self.tag = self._tag_commit()", "        self.tag = {t: git_ra(self.g, \"rev-parse\", f\"refs/tags/{t}^{{commit}}\").strip() for t, _ in self._ref(\"refs/tags\")}", "n07c_tag_tro_tree_va_tag_long"),
    ("bo_boc_tag_chu_thich", "don_rac", "                if rc == 0:\n                    kq[ten] = o.decode().strip()", "                if False:\n                    kq[ten] = o.decode().strip()", "n07c_tag_tro_tree_va_tag_long"),
    ("chi_muc_moi_nhanh", "don_rac", "    if td._chi_muc is None:", "    if True:", "d58d_chi_muc_dung_mot_lan"),
    ("bo_review_comment", "don_rac", "            than += [x.get(\"body\") or \"\" for x in gh_trang(f\"repos/{td.a.repo}/pulls/comments\")]\n", "", "d58c_url_o_review_comment_va_than_issue"),
    ("bo_than_issue", "don_rac", "            than += [x.get(\"body\") or \"\" for x in gh_trang(f\"repos/{td.a.repo}/issues?state=all\")]", "            than += []", "d58c_url_o_review_comment_va_than_issue"),
    ("nuot_loi_chi_muc", "don_rac", "        except Dung as e:\n            td._chi_muc = e", "        except Dung as e:\n            td._chi_muc = \"\"", "d58b_tim_loi_khong_do_duoc"),
    ("toi_da_bo_qua", "don_rac", "        if a.toi_da is not None and a.ap_dung and da_xu_ly >= a.toi_da:", "        if False:", "h4_toi_da_cu_nhat_truoc"),
    ("toi_da_theo_ten", "don_rac", "    for ten in sorted(ung_vien, key=lambda t: (ngay.get(td.nhanh[t], 0) if a.toi_da is not None else 0, t)):", "    for ten in sorted(ung_vien):", "h4_toi_da_cu_nhat_truoc"),
    ("tuoi_bo_chot", "don_rac", "        if a.packet is None and (t is None or t > moc):", "        if False:",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_6_ngay", "don_rac", "TUOI_NHANH = timedelta(days=7)", "TUOI_NHANH = timedelta(days=6)",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_8_ngay", "don_rac", "TUOI_NHANH = timedelta(days=7)", "TUOI_NHANH = timedelta(days=8)",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_doi_dau_bien", "don_rac", "t > moc):", "t >= moc):",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_moc_theo_gio_may", "don_rac", "    moc = (datetime.strptime(bn.d[\"luc_utc\"], \"%Y-%m-%dT%H:%M:%SZ\").replace(tzinfo=timezone.utc)", "    moc = (datetime.now(timezone.utc)",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_bo_tuong_lai", "don_rac", "t > moc):", "moc < t < moc + 604800):",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_bo_nhanh_da_gop", "don_rac", "t > moc):", "t > moc) and not td.nam_tron(sha):",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_sau_tran", "don_rac", "t > moc):", "t > moc) and not (a.toi_da and a.ap_dung and da_xu_ly >= a.toi_da):",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_tinh_vao_tran", "don_rac", "\"D6.tuoi\")\n            continue\n", "\"D6.tuoi\")\n            da_xu_ly += 1\n            continue\n",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_van_tao_tag", "don_rac", "t is None else \"giu\", sha, \"D6.tuoi\")\n",
     "t is None else \"giu\", sha, \"D6.tuoi\")\n            _ = t is not None and git(td.g, \"push\", a.remote, f\"{sha}:refs/tags/luu-tru/{ten}\")\n", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_ghi_sai_duoi_sha", "don_rac", "t is None else \"giu\", sha, \"D6.tuoi\")\n", "t is None else \"giu\", sha[:7] + \"0\" * 33, \"D6.tuoi\")\n",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_xep_theo_ngay_moi_che_do", "don_rac", "(ngay.get(td.nhanh[t], 0) if a.toi_da is not None else 0, t)", "(ngay.get(td.nhanh[t], 0), t)",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_nuot_loi_lenh_khi_co_tran", "don_rac", "    ngay = ngay_theo_sha(td.g, td.nhanh.values()) if a.packet is None else {}\n",
     "    try:\n        ngay = ngay_theo_sha(td.g, td.nhanh.values()) if a.packet is None else {}\n    except Dung:\n        if a.toi_da is None:\n            raise\n        ngay = {}\n", "y05_ca_lenh_doc_ngay_hong_thi_dung"),
    ("tuoi_moi_thi_xoa_khi_kho", "don_rac", "(t is None or t > moc)",
     "(t is None or t > moc and not (not a.ap_dung and a.toi_da is None))", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_hong_thi_xoa_khi_kho", "don_rac", "(t is None or t > moc)",
     "(t is None and not (not a.ap_dung and a.toi_da is None) or t is not None and t > moc)", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_thu_tu_khi_kho", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, t), reverse=not a.ap_dung and a.toi_da is None):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_ten_khi_kho", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, tuple(-ord(c) for c in t) if not a.ap_dung and a.toi_da is None else tuple(map(ord, t)))):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_moi_thi_xoa_khi_kho_tran", "don_rac", "(t is None or t > moc)",
     "(t is None or t > moc and not (not a.ap_dung and a.toi_da is not None))", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_hong_thi_xoa_khi_kho_tran", "don_rac", "(t is None or t > moc)",
     "(t is None and not (not a.ap_dung and a.toi_da is not None) or t is not None and t > moc)", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_thu_tu_khi_kho_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, t), reverse=not a.ap_dung and a.toi_da is not None):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_ten_khi_kho_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, tuple(-ord(c) for c in t) if not a.ap_dung and a.toi_da is not None else tuple(map(ord, t)))):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_moi_thi_xoa_khi_that_tran", "don_rac", "(t is None or t > moc)",
     "(t is None or t > moc and not (a.ap_dung and a.toi_da is not None))", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_hong_thi_xoa_khi_that_tran", "don_rac", "(t is None or t > moc)",
     "(t is None and not (a.ap_dung and a.toi_da is not None) or t is not None and t > moc)", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_thu_tu_khi_that_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, t), reverse=a.ap_dung and a.toi_da is not None):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_ten_khi_that_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, tuple(-ord(c) for c in t) if a.ap_dung and a.toi_da is not None else tuple(map(ord, t)))):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_moi_thi_xoa_khi_that", "don_rac", "(t is None or t > moc)",
     "(t is None or t > moc and not (a.ap_dung and a.toi_da is None))", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_hong_thi_xoa_khi_that", "don_rac", "(t is None or t > moc)",
     "(t is None and not (a.ap_dung and a.toi_da is None) or t is not None and t > moc)", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_thu_tu_khi_that", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, t), reverse=a.ap_dung and a.toi_da is None):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_dao_ten_khi_that", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None else 0, tuple(-ord(c) for c in t) if a.ap_dung and a.toi_da is None else tuple(map(ord, t)))):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_xep_theo_ten_khi_kho_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None and not (not a.ap_dung and a.toi_da is not None) else 0, t)):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_xep_theo_ten_khi_that_tran", "don_rac", "if a.toi_da is not None else 0, t)):",
     "if a.toi_da is not None and not (a.ap_dung and a.toi_da is not None) else 0, t)):", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_doc_qua_replace", "don_rac", "\"-c\", \"core.useReplaceRefs=false\", \"cat-file\"", "\"cat-file\"", "y04_ngay_cua_dung_sha"),
    ("tuoi_mac_dinh_cung_master", "don_rac", "if t != td.mac_dinh]",
     "if t != \"master\"]", "y06_nhanh_mac_dinh_khong_phai_master"),
    ("tuoi_moc_tron_ngay", "don_rac", "- TUOI_NHANH).timestamp()",
     "- TUOI_NHANH).timestamp() // 86400 * 86400", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_doi_che_do_dau_bien_nhan", "don_rac", "    da_xu_ly = 0 ",
     "    bn.d[\"che_do\"] = \"chay_kho\"\n    da_xu_ly = 0 ", "y01_bien_7_ngay_moi_che_do"),
    ("tran_co_dinh_mot", "don_rac", "da_xu_ly >= a.toi_da:",
     "da_xu_ly >= 1:", "y07_tran_lon_hon_mot"),
    ("tuoi_moi_thi_xoa_khi_tran_con_cho", "don_rac", "(t is None or t > moc)",
     "(t is None or t > moc and not (a.ap_dung and a.toi_da and da_xu_ly < a.toi_da))", "y07_tran_lon_hon_mot"),
    ("tuoi_theo_author", "don_rac", "        if m:\n            ngay[s] = int(m[1])\n",
     "        if m:\n            ngay[s] = int(git_ra(g, \"log\", \"-1\", \"--format=%at\", s))\n", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_theo_ct", "don_rac", "        if m:\n            ngay[s] = int(m[1])\n",
     "        m = re.match(r\"[1-9][0-9]*\", git_ra(g, \"log\", \"-1\", \"--format=%ct\", s))\n        if m:\n            ngay[s] = int(m[0])\n", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_theo_rev_list", "don_rac", "        if m:\n            ngay[s] = int(m[1])\n",
     "        t = int(git_ra(g, \"rev-list\", \"--no-walk\", \"--timestamp\", s).split()[0])\n        if t:\n            ngay[s] = t\n", "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_khuon_so_0", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([0-9]{1,12}) [+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_dau_cong", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([+]?[1-9][0-9]{0,11}) [+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_dau_am", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "(-?[1-9][0-9]{0,11}) [+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_so_tran", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]*) [+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_dem_truoc", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     " *([1-9][0-9]{0,11}) [+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_dem_sau", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11}) +[+-][0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_cuoi_dong", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11}) [+-][0-9]{4} *\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_mui_gio_khong_dau", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11}) [+-]?[0-9]{4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_mui_gio_ngan", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11}) [+-][0-9]{3,4}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_mui_gio_dai", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11}) [+-][0-9]{4,}\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_khuon_khong_mui_gio", "don_rac", "([1-9][0-9]{0,11}) [+-][0-9]{4}\"",
     "([1-9][0-9]{0,11})( [+-][0-9]{4})?\"", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_nhieu_dong_committer", "don_rac", "if len(dong) == 1 else None",
     "if dong else None", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_doc_ca_thong_diep", "don_rac", "nd.partition(b\"\\n\\n\")[0].split",
     "nd.split", "y03_dong_committer_sai_khuon_thi_giu_rieng_nhanh_ay"),
    ("tuoi_ap_dot_1", "don_rac", "        if a.packet is None and (t is None or t > moc):", "        if (a.packet is None or a.dot == 1) and (True):",
     "y02_hai_dot_cua_packet_khong_xet_tuoi"),
    ("tuoi_ap_dot_1_khi_that", "don_rac", "        if a.packet is None and (t is None or t > moc):", "        if (a.packet is None or a.dot == 1 and a.ap_dung) and (True):",
     "y02_hai_dot_cua_packet_khong_xet_tuoi"),
    ("tuoi_ap_dot_2", "don_rac", "        if a.packet is None and (t is None or t > moc):", "        if (a.packet is None or a.dot == 2) and (True):",
     "y02_hai_dot_cua_packet_khong_xet_tuoi"),
    ("tuoi_ap_dot_2_khi_that", "don_rac", "        if a.packet is None and (t is None or t > moc):", "        if (a.packet is None or a.dot == 2 and a.ap_dung) and (True):",
     "y02_hai_dot_cua_packet_khong_xet_tuoi"),
    ("tuoi_hong_thi_xoa", "don_rac", "(t is None or t > moc)", "t is not None and t > moc",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_hong_thi_dung_vong", "don_rac", "\"D6.tuoi\")\n            continue\n", "\"D6.tuoi\")\n            break\n",
     "y01_bien_7_ngay_moi_che_do"),
    ("tuoi_ngay_theo_ref", "don_rac", "        t = ngay.get(sha)\n", "        t = int(git_ra(td.g, \"log\", \"-1\", \"--format=%ct\", f\"refs/heads/{ten}\"))\n",
     "y04_ngay_cua_dung_sha"),
    ("tuoi_nuot_loi_lenh", "don_rac", "    if rc != 0:\n        raise Dung(3, f\"đọc ngày commit rc=",
     "    if rc != 0:\n        return {}\n        raise Dung(3, f\"đọc ngày commit rc=", "y05_ca_lenh_doc_ngay_hong_thi_dung"),
    ("tuoi_nuot_sai_doi_tuong", "don_rac", "            raise Dung(3, f\"đọc ngày commit {s}:",
     "            return ngay\n            raise Dung(3, f\"đọc ngày commit {s}:", "y05_ca_lenh_doc_ngay_hong_thi_dung"),
    ("tuoi_loi_lenh_van_ghi_bien_nhan", "don_rac", "    ngay = ngay_theo_sha(td.g, td.nhanh.values()) if a.packet is None else {}\n",
     "    try:\n        ngay = ngay_theo_sha(td.g, td.nhanh.values()) if a.packet is None else {}\n    except Dung:\n        Path(a.bien_nhan).write_bytes(json.dumps(bn.d).encode())\n        raise\n", "y05_ca_lenh_doc_ngay_hong_thi_dung"),
    ("toi_da_voi_packet", "don_rac", "    if getattr(a, \"toi_da\", None) is not None and (a.packet is not None or a.toi_da < 1):", "    if False:", "h4_toi_da_cu_nhat_truoc"),
    ("wf_lam_that_vo_dk", "wf", "          if [ \"$LAM_THAT\" = \"true\" ]; then co=(--ap-dung --toi-da \"$TOI_DA\"); fi", "          co=(--ap-dung --toi-da \"$TOI_DA\")", "l02_workflow_mac_dinh_chay_kho"),
    ("wf_bieu_thuc_rong", "wf", "(github.event_name == 'workflow_dispatch' && inputs.ap_dung) }}", "(github.event_name == 'workflow_dispatch') }}", "l02_workflow_mac_dinh_chay_kho"),
    ("wf_token_vao_url", "wf", "          remote=\"https://github.com/${REPO}.git\"", "          remote=\"https://x-access-token:${GH_TOKEN}@github.com/${REPO}.git\"", "l02_workflow_mac_dinh_chay_kho"),
    ("wf_them_quyen", "wf", "  issues: read\n", "  issues: read\n  actions: write\n", "l01_workflow_quyen_va_khung"),
    ("wf_huy_luot", "wf", "  cancel-in-progress: false", "  cancel-in-progress: true", "l01_workflow_quyen_va_khung"),
    ("wf_giu_credential", "wf", "          persist-credentials: false", "          persist-credentials: true", "l01_workflow_quyen_va_khung"),
    ("ps1_dang_ky_khi_thieu_go", "ps1", "    Write-Output 'CHE_DO: chi in (them -Go de dang ky that)'\n    exit 0\n", "    Write-Output 'CHE_DO: chi in (them -Go de dang ky that)'\n", "l03_ps1_tinh_va_mac_dinh_in"),
    ("ps1_bo_kiem_null", "ps1", "if ($null -eq $NoiDung -or ", "if (", "l03_ps1_tinh_va_mac_dinh_in"),
    ("bo_grep_master", "don_rac", "            than = [o.decode(\"utf-8\", \"replace\")]", "            than = []", "d58c_url_o_review_comment_va_than_issue"),
    ("tien_to_bo_tree", "don_rac", "    for loai in (\"/blob/\", \"/tree/\"):\n        i = van_ban.find(loai)", "    for loai in (\"/blob/\",):\n        i = van_ban.find(loai)", "d58e_tien_to_bang_chuoi_con"),
    ("tien_to_nhay_qua_token", "don_rac", "            i = van_ban.find(loai, i + 1)", "            i = van_ban.find(loai, k)", "d58e_tien_to_bang_chuoi_con"),
    ("so_chi_ten", "don_rac", "        may_chu.add((ref.removeprefix(\"refs/heads/\"), sha))", "        may_chu.add((ref.removeprefix(\"refs/heads/\"), None))", "n01_so_tap_ten_va_sha"),
    ("bo_so_tap", "don_rac", "        if may_chu == cuc_bo:", "        if True:", "n01_so_tap_ten_va_sha"),
    ("bo_chu_quyen_guong", "don_rac", "    if g.exists() and any(g.iterdir()) and not (g / DAU_GUONG).is_file():", "    if False:", "n02_guong_chu_quyen"),
    ("nuot_loi_gh", "don_rac", "            raise Dung(3, f\"gh api {duong}: trang {trang} không phải danh sách\")", "            return tat_ca", "n03_loi_doc_gh_va_lease"),
    ("nuot_loi_gh_rc", "don_rac", "    if rc != 0:\n        raise Dung(3, f\"gh api {phuong_thuc}", "    if rc != 0:\n        return []\n        raise Dung(3, f\"gh api {phuong_thuc}", "n03_loi_doc_gh_va_lease"),
    ("pr_truoc_bo_trang_thai", "don_rac", "if do() != (\"open\", sha):", "if do()[1] != sha:",
     "n12_pr_doi_giua_chung"),
    ("pr_truoc_bo_sha", "don_rac", "if do() != (\"open\", sha):", "if do()[0] != \"open\":",
     "n12_pr_doi_giua_chung"),
    ("pr_sau_bo_trang_thai", "don_rac", "dat = sau == (\"closed\", sha)", "dat = sau[1] == sha",
     "n12_pr_doi_giua_chung"),
    ("pr_sau_bo_sha", "don_rac", "dat = sau == (\"closed\", sha)", "dat = sau[0] == \"closed\"",
     "n12_pr_doi_giua_chung"),
    ("pr_comment_du_loi", "don_rac", "        if dat:\n", "        if True:\n",
     "n12_pr_doi_giua_chung"),
    ("goi_y_bo_sha", "don_rac", "\"giu\", td.nhanh[t], \"H4.can_neu_ten\"", "\"giu\", None, \"H4.can_neu_ten\"",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("pr_goi_y_bo_sha", "don_rac", "\"giu\", sha, \"H4.can_neu_ten\"", "\"giu\", None, \"H4.can_neu_ten\"",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("dot1_bo_ops", "don_rac", 'nhanh_n if not t.startswith("ops/") and not', 'nhanh_n if not',
     "n06_dot1_khong_dung_ops_va_nhanh_co_lease"),
    ("nhanh_neu_bo_cas", "don_rac", 'f"--force-with-lease=refs/heads/{ten}:{sha}"', '"--force"',
     "n14_nhanh_doi_sau_khi_kiem_sha"),
    ("nhanh_khai_moi_kieu", "don_rac", "self.khai_n = {w[\"lease\"][\"branch\"] for w in cua_n if isinstance(w[\"lease\"].get(\"branch\"), str)}", "self.khai_n = {w[\"lease\"][\"branch\"] for w in cua_n}",
     "n16_lease_khai_branch_khong_phai_chuoi"),
    ("pr_dong_ca_land", "don_rac", "if p.get(\"number\") == a.land_pr:", "if False:",
     "n15_pr_land_con_trong_danh_sach_mo"),
    ("goi_y_dot1_rong", "don_rac", "td.goi_y = {t: v for t, v in td.goi_y.items() if not t.startswith(\"ops/\") and not td.tep_lease_tren(t)}", "td.goi_y = {}",
     "n06_dot1_khong_dung_ops_va_nhanh_co_lease"),
    ("neu_chi_nhanh_dau", "don_rac", "        return set(self.a.nhanh)\n", "        return set(list(self.a.nhanh)[:1])\n",
     "n09_neu_ten_thi_chi_dung_dung_nhanh_ay"),
    ("neu_cat_a_dau", "don_rac", "x.rpartition(\"@\")[::2]", "x.partition(\"@\")[::2]",
     "n09_neu_ten_thi_chi_dung_dung_nhanh_ay"),
    ("neu_sha_hoa", "don_rac", "    a.nhanh = dict(neu)\n", "    neu = [(t, s.lower()) for t, s in neu]\n    a.nhanh = dict(neu)\n",
     "n10_neu_sai_thi_dung"),
    ("goi_y_bo_khai", "don_rac", "            if t in self.khai_n or (cap & tren", "            if (cap & tren",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_bo_tep_lease", "don_rac", "(cap & tren and re.search(", "(re.search(",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_ca_nhanh_da_neu", "don_rac", " - set(self.a.nhanh) - {self.mac_dinh}):", " - {self.mac_dinh}):",
     "n09_neu_ten_thi_chi_dung_dung_nhanh_ay"),
    ("goi_y_ke_lease_mac_dinh", "don_rac", "for c in tren - goc}", "for c in tren}",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_ke_chinh_n", "don_rac", " - {str(n)}", "",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_dot1_bo_ops", "don_rac", "for t, v in td.goi_y.items() if not t.startswith(\"ops/\") and", "for t, v in td.goi_y.items() if",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("pr_goi_y_kho", "don_rac", "\"chuyen_lich\" if a.ap_dung else \"giu\", sha, \"H4", "\"giu\", sha, \"H4",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("pr_goi_y_im_lang", "don_rac", "td.pr_cua_packet(td.pr_mo, nhanh_n | set(td.goi_y))", "td.pr_cua_packet(td.pr_mo, nhanh_n)",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("land_bo_neu", "don_rac", "nhanh_n | td.khai_n)", "td.khai_n)",
     "n13_land_pr_theo_nhanh_neu"),
    ("land_khai_con_song", "don_rac", "nhanh_n | td.khai_n)", "nhanh_n | (td.khai_n & set(td.nhanh)))",
     "n13_land_pr_theo_nhanh_neu"),
    ("nhan_theo_ten", "don_rac", "        return set(self.a.nhanh)\n", "        return set(self.a.nhanh) | {t for t in self.nhanh if f\"wp{n}\" in t}\n",
     "n04_quan_he_packet_khong_theo_ten"),
    ("nhan_theo_khai", "don_rac", "        return set(self.a.nhanh)\n", "        return set(self.a.nhanh) | (self.khai_n & set(self.nhanh))\n",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("nhan_theo_goi_y", "don_rac", "        return set(self.a.nhanh)\n", "        return set(self.a.nhanh) | set(self.goi_y)\n",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("nhan_theo_tep_lease", "don_rac", "        return set(self.a.nhanh)\n", "        return set(self.a.nhanh) | {t for t in self.nhanh if cap & set(self.tep_lease_tren(t))}\n",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_wp70", "don_rac", "(?![0-9])\", t)", "\", t)",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_khong_ghi_chu", "don_rac", "{', '.join(sorted(khac))}\" if khac", "\" if False",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_that_van_giu", "don_rac", "            bn.them(\"nhanh\", t, \"chuyen_lich\" if a.ap_dung else \"giu\"", "            bn.them(\"nhanh\", t, \"giu\"",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("goi_y_dot1_bo_loc", "don_rac", "            td.goi_y = {t: v for t, v in td.goi_y.items() if not", "            td.goi_y = {t: v for t, v in td.goi_y.items() if True or not",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("pr_dong_goi_y", "don_rac", "            if ten in td.goi_y:", "            if False:",
     "n08_khong_neu_ten_thi_khong_dung"),
    ("neu_ten_bi_bo_qua", "don_rac", "        return set(self.a.nhanh)\n", "        return set()\n",
     "n09_neu_ten_thi_chi_dung_dung_nhanh_ay"),
    ("neu_sai_sha", "don_rac", "or self.nhanh.get(ten) != sha:", "or ten not in self.nhanh:",
     "n10_neu_sai_thi_dung"),
    ("neu_mac_dinh", "don_rac", "            if ten == self.mac_dinh or self", "            if self",
     "n10_neu_sai_thi_dung"),
    ("neu_trung", "don_rac", "len(a.nhanh) != len(neu)", "False",
     "n10_neu_sai_thi_dung"),
    ("sha40_nhan_lf_cuoi", "don_rac", 'RE_SHA40 = re.compile(r"^[0-9a-f]{40}\\Z")', 'RE_SHA40 = re.compile(r"^[0-9a-f]{40}$")', "n10_neu_sai_thi_dung"),
    ("neu_sai_khuon", "don_rac", "not all(t and RE_SHA40.match(s) for t, s in neu)", "False",
     "n10_neu_sai_thi_dung"),
    ("neu_khong_packet", "don_rac", "(a.packet is None or len(", "(len(",
     "n10_neu_sai_thi_dung"),
    ("pr_bo_so_sha", "don_rac", "            elif sha != td.nhanh[ten]:", "            elif False:",
     "n11_pr_lech_sha_da_neu"),
    ("land_bo_khai", "don_rac", "nhanh_n | td.khai_n)", "nhanh_n)",
     "n05_land_pr_chung_minh"),
    ("bo_chot_base", "don_rac", "    if (p.get(\"base\") or {}).get(\"ref\") != td.mac_dinh:", "    if False:", "n05_land_pr_chung_minh"),
    ("bo_chot_first_parent", "don_rac", "    if mc not in git_ra(td.g, \"rev-list\", \"--first-parent\", f\"refs/heads/{td.mac_dinh}\").split():", "    if False:", "n05_land_pr_chung_minh"),
    ("bo_chot_merged", "don_rac", "    if not (isinstance(p, dict) and p.get(\"merged\") is True):", "    if False:", "n05b_land_pr_chua_merge"),
    ("dot1_bo_loc_lease", "don_rac", "            ung_vien = [t for t in nhanh_n if not t.startswith(\"ops/\") and not td.tep_lease_tren(t)]", "            ung_vien = [t for t in nhanh_n if not t.startswith(\"ops/\")]", "n06_dot1_khong_dung_ops_va_nhanh_co_lease"),
    ("ghi_de_tag", "don_rac", "            if tt in td.tag and td.tag[tt] != sha:", "            if False:", "n07_tag_trung_ten_khac_sha"),
    ("dot1_nhan_tag", "don_rac", "    if not (nam_tron or (dot != 1 and co_tag)):", "    if not (nam_tron or co_tag):", "d51_chua_gop_dot1_giu"),
    ("bo_d52", "don_rac", "    if ten == td.mac_dinh or ten.lower().startswith(\"luu-tru/\"):", "    if ten == td.mac_dinh:", "d52_luu_tru_va_mac_dinh"),
    ("bo_d53", "don_rac", "        if ten in ((p.get(\"head\") or {}).get(\"ref\"), (p.get(\"base\") or {}).get(\"ref\")):", "        if False:", "d53_pr_mo"),
    ("none_la_het_giu", "don_rac", "        return \"khong_do_duoc\" if bia is False else \"giu\"", "        return \"khong_do_duoc\" if bia is False else None", "d54_lease_ba_trang_thai"),
    ("false_la_het_giu", "don_rac", "        return \"khong_do_duoc\" if bia is False else \"giu\"", "        return None if bia is False else \"giu\"", "d54b_bia_mo_mot_chieu"),
    ("dung_truong_ref", "don_rac", "    lien_quan = [w for w in td.lease if w[\"lease\"].get(\"branch\") == ten or (w[\"blob\"], w[\"path\"]) in tren]", "    lien_quan = [w for w in td.lease if w[\"lease\"].get(\"branch\") == ten or w[\"ref\"] == f\"refs/heads/{ten}\"]", "d54c_hai_nhanh_cung_blob"),
    ("bo_d57", "don_rac", "        if rc != 0 or o.decode().strip() != blob:", "        if False:", "d57_lease_chua_het_han_phai_co_tren_mac_dinh"),
    ("bo_d58", "don_rac", "        if dan_url(td, ten):", "        if False:", "d58_url_theo_ten_nhanh"),
    ("d58_nuot_loi", "don_rac", "    except Dung:\n        return \"D5.8\", \"khong_do_duoc\"", "    except Dung:\n        return None, None", "d58b_tim_loi_khong_do_duoc"),
    ("xoa_force", "don_rac", "f\"--force-with-lease=refs/heads/{ten}:{sha}\", a.remote", "\"--force\", a.remote", "h9_cas_va_loi_khac"),
    ("moi_loi_la_cas", "don_rac", "        elif con[0] != sha:", "        elif True:", "h9b_loi_quyen_khong_phai_cas"),
    ("pr_bo_chot_fork", "don_rac", "                and ((p.get(\"head\") or {}).get(\"repo\") or {}).get(\"full_name\") == self.a.repo]", "]", "p10_dong_pr_cu_cua_packet"),
    ("lich_bo_chot_fork", "don_rac", "        if (h.get(\"repo\") or {}).get(\"full_name\") != a.repo or td.nhanh.get(ref) != sha:", "        if td.nhanh.get(ref) != sha:", "p11_lich_dong_pr_da_gop_va_fork"),
    ("may_bo_loc_packet", "don_rac", "        if not cua:\n            return", "        if False:\n            return", "m12_loc_theo_packet"),
    ("chi_doc_khong_xoa", "don_rac", "                    xoa_chi_doc(tep)\n", "                    pass\n", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_ca_linux", "don_rac", "os.name != \"nt\" or ", "", "m14d_go_clone_xoa_dung_ten_dang_chan"),
    ("chi_doc_bo_duoi_p", "don_rac", "not tep.startswith(goc) or ", "", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_bo_kieu_str", "don_rac", "not isinstance(tep, str) or ", "", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_bo_da_thu", "don_rac", " or tep in da_thu", "", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_bo_gioi_han", "don_rac", "if len(da_thu) < con:", "if True:", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_gioi_han_mot", "don_rac", "con = dem_tep(p) if con is None else con", "con = 1", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_dem_qua_junction", "don_rac", "                if getattr(os.lstat(os.path.join(thu, d)), \"st_reparse_tag\", 0) != 0xA0000003:\n", "                if True:\n", "m14d_go_clone_xoa_dung_ten_dang_chan"),
    ("chi_doc_dem_nem_loi_lstat", "don_rac", "            except OSError:\n                pass\n", "            except ZeroDivisionError:\n                pass\n", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_chi_nho_gan_nhat", "don_rac", "da_thu.add(tep)\n", "da_thu = {tep}\n", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_mat_loi_goc", "don_rac", "raise ex from phu\n", "raise\n", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_doi_loi_goi", "don_rac", "return shutil.rmtree(p)", "return shutil.rmtree(p, onexc=None)", "m14d_go_clone_xoa_dung_ten_dang_chan"), ("chi_doc_thieu_bo_qua_chi_doc", "don_rac", "w.DWORD(0x13)", "w.DWORD(0x03)", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"), ("chi_doc_theo_lien_ket", "don_rac", ", 0x200000, None)", ", 0, None)", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"), ("chi_doc_quen_dong_handle", "don_rac", "    finally:\n        k.CloseHandle(h)\n", "        k.CloseHandle(h)\n    finally:\n        pass\n", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"),
    ("chi_doc_bo_ten_that", "don_rac", " or tran(that.value) != tran(tep)", "", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"),
    ("chi_doc_bo_do_dai_that", "don_rac", "not 0 < k.GetFinalPathNameByHandleW(h, that, 32768, 0) < 32768 or ", "k.GetFinalPathNameByHandleW(h, that, 32768, 0) and ", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"),
    ("chi_doc_bo_tien_to_unc", "don_rac", "(UNC(?=\\\\))?", "()", "m14e_xoa_chi_doc_khong_doi_thuoc_tinh"),
    ("chi_doc_chi_bat_oserror", "don_rac", "except Exception as phu:", "except OSError as phu:", "m14d_go_clone_xoa_dung_ten_dang_chan"),
    ("chi_doc_dem_ngoai_try", "don_rac", "            try:     # mọi lỗi của bước phụ (đếm, nạp ctypes, xoá) trả lại lỗi quyền gốc: một clone lỗi không làm mất biên nhận cả lượt\n                con = dem_tep(p) if con is None else con\n", "            con = dem_tep(p) if con is None else con\n            try:\n", "m14d_go_clone_xoa_dung_ten_dang_chan"),
    ("chi_doc_thu_lai_mat_bien_nhan", "don_rac", "raise ex if isinstance(ex, OSError) else OSError(", "raise ex if True else OSError(", "m14f_chi_clone_di_qua_go_clone"),
    ("chi_doc_khong_goi_go_clone", "don_rac", "        go_clone(p)\n", "        shutil.rmtree(p)\n", "m14f_chi_clone_di_qua_go_clone"),
    ("theo_symlink", "don_rac", "                if p.is_symlink():          # không bao giờ theo symlink ra ngoài gốc clone", "                if False:", "m12b_symlink_ra_ngoai"),
    ("bo_app", "don_rac", "    if \"/.claude/worktrees/\" in p.as_posix() + \"/\":", "    if False:", "m13_app_moi_ten"),
    ("giu_hong_la_rong", "don_rac", "    except (OSError, UnicodeDecodeError):\n        return \"hong\"", "    except (OSError, UnicodeDecodeError):\n        return None", "m13b_giu_hong_giu_tat_ca"),
    ("neo_chi_nhanh", "don_rac", "        out = git_ra(cay, \"for-each-ref\", \"--format=%(objectname)\", \"refs\")", "        out = git_ra(cay, \"for-each-ref\", \"--format=%(objectname)\", \"refs/heads\")", "m13c_neo_chi_cuc_bo"),
    ("neo_bo_stash", "don_rac", "        out = git_ra(cay, \"for-each-ref\", \"--format=%(objectname)\", \"refs\")", "        out = git_ra(cay, \"for-each-ref\", \"--format=%(objectname)\", \"refs/heads\", \"refs/tags\")", "m13d_neo_stash"),
    ("r2162_bo_kiem_moi_truong", "don_rac", "        kiem_moi_truong()\n        {\"nhanh\"", "        {\"nhanh\"", "r2162a_bien_moi_truong_doi_kho"),
    ("r2162_bo_namespace", "don_rac", "{*o.decode().split(), \"GIT_NAMESPACE\"}", "{*o.decode().split()}", "r2162a_bien_moi_truong_doi_kho"),
    ("r2162_cam_ca_cau_hinh", "don_rac", " - {\"GIT_CONFIG_PARAMETERS\", \"GIT_CONFIG_COUNT\"}", "", "r2162a_bien_moi_truong_doi_kho"),
    ("r2162_bo_kiem_guong_dung_kho", "don_rac", "    if not dung_kho(g, g):\n", "    if False:\n", "r2162b_guong_khong_phai_cua_no"),
    ("r2162_bo_kiem_guong", "don_rac", "    kiem_guong(g)\n    for _ in", "    for _ in", "r2162c_guong_co_thu_la"),
    ("r2162_bo_ref_la", "don_rac", "    la = [r for r in git_ra(g, \"for-each-ref\", \"--format=%(refname)\").splitlines() if not r.startswith((\"refs/heads/\", \"refs/tags/\"))]", "    la = []", "r2162c_guong_co_thu_la"),
    ("r2162_ref_la_thieu_gach", "don_rac", "r.startswith((\"refs/heads/\", \"refs/tags/\"))", "r.startswith((\"refs/heads\", \"refs/tags\"))", "r2162c_guong_co_thu_la"),
    ("r2162_bo_head_roi", "don_rac", "    if not (g / \"HEAD\").is_file() or not (g / \"HEAD\").read_bytes().startswith(b\"ref: refs/heads/\"):", "    if False:", "r2162c_guong_co_thu_la"),
    ("r2162_bo_grafts", "don_rac", "    if (g / \"info\" / \"grafts\").exists():", "    if False:", "r2162c_guong_co_thu_la"),
    ("r2162_bo_kiem_thu_muc", "don_rac", "    if not dung_kho(p, gitdir_cua(p)):\n", "    if False:\n", "r2162d_git_doc_dung_thu_muc"),
    ("r2162_tin_gitdir_git_bao", "don_rac", "    if not dung_kho(p, gitdir_cua(p)):\n", "    if git(p, \"rev-parse\", \"--absolute-git-dir\")[0]:\n", "r2162d_git_doc_dung_thu_muc"),
    ("r2162_khong_xet_kieu", "don_rac", "(kieu != \"commit\" or la_worktree and git(td.g,", "(la_worktree and git(td.g,", "r2162e_doi_tuong_khong_phai_commit"),
    ("r2162_bo_ref_rieng", "don_rac", "[\"refs/worktree/\", \"refs/bisect/\", \"refs/rewritten/\"] if la_worktree else [\"refs\"]", "[\"refs/khong_co/\"] if la_worktree else [\"refs\"]", "r2162f_ref_rieng_cua_worktree"),
    ("r2162_bo_hoi_lich_su", "don_rac", "git(td.g, \"rev-list\", \"--count\", sha, \"--not\", \"--branches\", \"--tags\")[1].strip() != b\"0\"", "False", "r2162f_ref_rieng_cua_worktree"),
    ("r2162_hoi_som", "don_rac", "    head = git_ra(p, \"rev-parse\", \"HEAD\").strip()\n    nhanh_cb", "    try:\n        chot_them(td, p, loai == \"worktree\")\n    except Dung:\n        return\n    head = git_ra(p, \"rev-parse\", \"HEAD\").strip()\n    nhanh_cb", "r2162i_ma_cu_dung_thi_van_dung"),
    ("r2162_nhanh_cb_bo_hoi_guong", "don_rac", "        rc, o, _ = git(td.g, \"rev-list\", \"--count\", f\"refs/heads/{td.mac_dinh}..{sha}\")", "        rc, o = 0, b\"0\"", "r2162g_nhanh_cuc_bo_hoi_ca_guong"),
    ("r2162_nhanh_cb_giu_roi_di_tiep", "don_rac", "            raise Dung(3, f\"nhánh cục bộ {ten}", "            continue\n            raise Dung(3, f\"nhánh cục bộ {ten}", "r2162g_nhanh_cuc_bo_hoi_ca_guong"),
    ("r2162_thu_muc_giu_roi_di_tiep", "don_rac", "        chot_them(td, p, loai == \"worktree\")\n", "        try:\n            chot_them(td, p, loai == \"worktree\")\n        except Dung:\n            bn.them(\"thu_muc\", p, \"giu\", head, \"D8.neo\")\n            return\n", "r2162e_doi_tuong_khong_phai_commit"),
    ("r2162_kiem_ca_luot_doi_ten", "don_rac", "    if p_goc is not None:\n        chot_them(", "    if True:\n        chot_them(", "m18a_doi_ten_cho_va_chay_kho"),
    ("r2162_khong_kiem_luot_xoa", "don_rac", "    if p_goc is not None:\n        chot_them(", "    if p_goc is None:\n        chot_them(", "r2162e_doi_tuong_khong_phai_commit"),
    ("r2162_bo_kiem_kho_chinh", "don_rac", "    if not dung_kho(kho, gitdir_cua(kho)):\n", "    if False:\n", "r2162h_kho_chinh_hong"),
    ("bo_tuoi", "don_rac", "    if con_moi(p):\n        bn.them(\"thu_muc\", p, \"giu\", head, \"D8.tuoi\")", "    if False:\n        bn.them(\"thu_muc\", p, \"giu\", head, \"D8.tuoi\")", "m13e_tuoi_24_gio"),
    ("lon_bo_ignored", "don_rac", "    rc, o, _ = git(cay, \"ls-files\", \"--others\", \"-z\")", "    rc, o, _ = git(cay, \"ls-files\", \"--others\", \"--exclude-standard\", \"-z\")", "m13f_lon_gom_bi_bo_qua"),
    ("diff_loc_xoa", "don_rac", "    rc, diff, e = git(cay, \"diff\", \"--binary\", \"HEAD\")", "    rc, diff, e = git(cay, \"diff\", \"--binary\", \"--diff-filter=d\", \"HEAD\")", "m14_sao_luu_phuc_hoi_du"),
    ("goi_bo_ignored", "don_rac", "    ds = chua_theo_doi(cay)\n    (d / \"untracked.lst\")", "    ds = [x for x in chua_theo_doi(cay) if not x.startswith(\".env\")]\n    (d / \"untracked.lst\")", "m14_sao_luu_phuc_hoi_du"),
    ("bo_chot_long", "don_rac", "        if sao_luu == p or p in sao_luu.parents:", "        if False:", "m14b_sao_luu_trong_dich"),
    ("bo_doc_lai", "don_rac", "        if not so_cay(cay, tam):", "        if False:", "m14c_doc_lai_lech_thi_giu"),
    ("xoa_nhanh_gan_wt", "don_rac", "        if ten in gan or ten == td.mac_dinh or", "        if ten == td.mac_dinh or", "m15_nhanh_cuc_bo"),
    ("thuong_khong_goi", "don_rac", "        ban_va = sao_luu_thuong(a, p)\n", "", "m16_thu_muc_thuong"),
    ("thuong_bo_lon", "don_rac", "    if sum(x.lstat().st_size for x in tep_trong(p)) > TRAN_CHUA_THEO_DOI:", "    if False:", "m16b_thu_muc_thuong_lon"),
    ("sao_luu_cu_bo_regex", "don_rac", "        if not (m and p.is_dir() and any(p.glob(\"*/manifest.json\"))):", "        if not p.is_dir():\n            continue\n        m = m or RE_SAO_LUU.match(\"20000101T000000Z-00000000\")\n        if False:", "m17_sao_luu_cu"),
    ("kho_day_tag", "don_rac", "                if a.ap_dung:\n                    rc, _, e = git(td.g, \"push\"", "                if True:\n                    rc, _, e = git(td.g, \"push\"", "k01_chay_kho_nhanh_khong_ghi"),
    ("kho_xoa_nhanh", "don_rac", "        if not a.ap_dung:\n            bn.them(\"nhanh\", ten, \"se_lam\", sha)", "        if False:\n            bn.them(\"nhanh\", ten, \"se_lam\", sha)", "k01_chay_kho_nhanh_khong_ghi"),
    ("kho_bo_tag_gia", "don_rac", "                    tag_gia[tt] = sha\n", "", "k01_chay_kho_nhanh_khong_ghi"),
    ("kho_dong_pr", "don_rac", "    if not a.ap_dung:\n        bn.them(\"pr\"", "    if False:\n        bn.them(\"pr\"", "k02_chay_kho_pr_khong_ghi"),
    ("kho_go_thu_muc", "don_rac", "    if not a.ap_dung:\n        bn.them(\"thu_muc\", p, \"se_lam\", head", "    if False:\n        bn.them(\"thu_muc\", p, \"se_lam\", head", "k03_chay_kho_may_khong_ghi"),
    ("kho_xoa_nhanh_cb", "don_rac", "        if not a.ap_dung:\n            bn.them(\"nhanh_cuc_bo\"", "        if False:\n            bn.them(\"nhanh_cuc_bo\"", "k03_chay_kho_may_khong_ghi"),
    ("kho_xoa_sao_luu_cu", "don_rac", "        if not a.ap_dung:\n            bn.them(\"sao_luu_cu\"", "        if False:\n            bn.them(\"sao_luu_cu\"", "k03_chay_kho_may_khong_ghi"),
    ("bo_doi_nha_lease", "don_rac", "    if getattr(a, \"dot\", None) == 2 and not (nha and RE_SHA40.match(nha)):", "    if False:", "x19_ma_thoat"),
    ("cong_khong_ap", "packet_loop", "        return False   # cổng chưa land", "        return False   # x\n    return False  # cổng chưa land", "c20_ap_theo_dau_cong"),
    ("cong_hoi_to", "packet_loop", "    if not dau:\n        return False", "    if not dau:\n        return True", "c20_ap_theo_dau_cong"),
    ("cong_khong_doi_giam", "packet_loop", "    return han_sau < han_truoc and han_sau <= luc_commit", "    return han_sau <= luc_commit or han_sau >= han_truoc", "c21o_tang_han_lease_da_het_bi_chan"),
    ("cong_bo_contains", "packet_loop", "    if giu is not True:\n        return giu", "    if False:\n        return giu", "c21f_nha_lease_khong_tren_may_chu"),
    ("cong_bo_het_han_luc_do", "packet_loop", " and han_sau <= datetime.now(timezone.utc)\n", "\n", "c21m_gio_commit_gia_tuong_lai_bi_chan"),
    ("cong_ls_remote_loi_thanh_khong", "packet_loop", "    return None if loi else False\n", "    return False\n", "c21n_ls_remote_loi_la_khong_do_duoc"),
    ("cong_bo_tag_luu_tru", "packet_loop", "\"refs/remotes/origin/\", \"refs/tags/luu-tru/\")", "\"refs/remotes/origin/\")", "c21g_nha_chi_con_trong_tag_luu_tru"),
    ("cong_nhan_moi_tag", "packet_loop", "\"refs/remotes/origin/\", \"refs/tags/luu-tru/\")", "\"refs/remotes/origin/\", \"refs/tags/\")", "c21h_tag_ten_thuong_bi_chan"),
    ("cong_bo_ls_remote", "packet_loop", "        if rc == 0 and f\"{oid}\\t{ref}\" in xa.decode().splitlines():", "        if True:", "c21i_tag_luu_tru_chi_cuc_bo_bi_chan"),
    ("cong_ls_remote_chi_ten", "packet_loop", "        if rc == 0 and f\"{oid}\\t{ref}\" in xa.decode().splitlines():", "        if rc == 0 and xa.strip():", "c21j_tag_cuc_bo_lech_oid_may_chu_bi_chan"),
    ("cong_bo_dung_sai", "packet_loop", "D5_DUNG_SAI_RUT_HAN = timedelta(minutes=20)", "D5_DUNG_SAI_RUT_HAN = timedelta(minutes=0)", "c21k_han_sau_commit_8_phut_dat"),
    ("cong_bo_tran_dung_sai", "packet_loop", " and han_sau <= luc_commit + D5_DUNG_SAI_RUT_HAN and", " and", "c21l_han_sau_commit_21_phut_bi_chan"),
    ("cong_khong_doi_dot2", "packet_loop", "    if not (dot[1] and dot[2]):", "    if not (dot[1] or dot[2]):", "c21d_thieu_dot_va_chay_kho"),
    ("cong_bo_bia_mo", "packet_loop", "    if isinstance(sau, dict) and isinstance(sau.get(\"da_bi_thay_the\"), str) and sau[\"da_bi_thay_the\"].strip():", "    if False:", "c21e_bia_mo_dat"),
    ("cong_khong_goi_d5", "packet_loop", "        _d5_don_rac(root, a, bb, ls, thieu)\n", "", "c22_cong_goi_d5"),
    ("noi_mau_ci", "ci", "    \"ops/don_rac_test.py\": r\"(?ms)\\A(?!.*^(?:TONG|TU KIEM PHAN HANG): DO\\b).*^CA: ([1-9]\\d*)/(\\1) dat", "    \"ops/don_rac_test.py\": r\"(?ms)\\A.*^CA: (\\d+)/(\\d+) dat", "ci1_mau_dang_ky_duong_va_am"),
    ("may_theo_ref_dung_chung", "don_rac", "        cua = bool(dang) and dang <= cua_n", "        cua = bool(set(nhanh_cb) & nhanh_n)", "m12c_chu_thu_muc_la_nhanh_dang_checkout"),
    ("may_theo_sha", "don_rac", "        cua = bool(dang) and dang <= cua_n", "        cua = head in {td.nhanh[t] for t in nhanh_n}", "m12c_chu_thu_muc_la_nhanh_dang_checkout"),
    ("may_head_roi_mo_ho", "don_rac", "bool(dang) and dang <= cua_n", "bool(dang & cua_n)", "m12c_chu_thu_muc_la_nhanh_dang_checkout"),
    ("may_ten_strip", "don_rac", ".decode(\"utf-8\", \"replace\").removesuffix(\"\\n\")}", ".decode(\"utf-8\", \"replace\").strip()}",
     "m12i_ten_nhanh_giu_nguyen_byte"),
    ("may_ten_mat_byte", "don_rac", " for t in ten if \"\\ufffd\" not in t}", " for t in ten}",
     "m12j_ten_nhanh_mat_byte_thi_khong_nhan"),
    ("may_mac_dinh_mat_byte", "don_rac", "ref_tin({td.mac_dinh})", "{f\"refs/heads/{td.mac_dinh}\"}",
     "m12k_nhanh_mac_dinh_mat_byte"),
    ("may_ten_bo_tien_to", "don_rac", ".removesuffix(\"\\n\")} if rc == 0", ".removesuffix(\"\\n\").replace(\"refs/tags/\", \"refs/heads/refs/tags/\")} if rc == 0",
     "m12l_head_ngoai_refs_heads"),
    ("may_lan_nhanh_ke_mac_dinh", "don_rac", " - ref_tin({td.mac_dinh}):", ":",
     "m12h_nhanh_mac_dinh_khong_phai_lan_nhanh"),
    ("may_lan_nhanh_ca_worktree", "don_rac", "and loai == \"clone\" and {", "and {",
     "m12h_nhanh_mac_dinh_khong_phai_lan_nhanh"),
    ("may_lan_nhanh_ca_lich", "don_rac", "if nhanh_n is not None and loai == \"clone\" and {f\"refs/heads/{t}\" for t in nhanh_cb} - cua_n - ref_tin({td.mac_dinh}):", "if loai == \"clone\" and {f\"refs/heads/{t}\" for t in nhanh_cb} - ref_tin(nhanh_n or ()) - ref_tin({td.mac_dinh}):",
     "m12g_thu_tu_ma_giu"),
    ("may_ten_rut_gon", "don_rac", "git(p, \"symbolic-ref\", \"-q\", \"HEAD\")", "git(p, \"symbolic-ref\", \"-q\", \"--short\", \"HEAD\")",
     "m12i_ten_nhanh_giu_nguyen_byte"),
    ("may_liet_ke_split", "don_rac", "\"refs/heads\").split(\"\\n\")[:-1]     #", "\"refs/heads\").split()     #",
     "m12i_ten_nhanh_giu_nguyen_byte"),
    ("may_lien_ket_ca_worktree", "don_rac", "    if loai == \"clone\" and sum(", "    if sum(",
     "m12c_chu_thu_muc_la_nhanh_dang_checkout"),
    ("may_bo_chot_clone_lan", "don_rac", "    if nhanh_n is not None and loai == \"clone\" and {", "    if False and {",
     "m12c_chu_thu_muc_la_nhanh_dang_checkout"),
    ("may_bo_chot_worktree", "don_rac", ".split(\"\\n\")) > 1:", ".split(\"\\n\")) > 2:",
     "m12d_clone_con_worktree_lien_ket"),
    ("may_dem_theo_chuoi_con", "don_rac", "sum(x.startswith(\"worktree \") for x in git_ra(p, \"worktree\", \"list\", \"--porcelain\").split(\"\\n\"))", "git_ra(p, \"worktree\", \"list\", \"--porcelain\").count(\"worktree \")",
     "m12d_clone_con_worktree_lien_ket"),
    ("may_head_roi_khong_nhanh", "don_rac", "bool(dang) and dang <= cua_n", "dang <= cua_n",
     "m12e_head_roi_khong_hay_mot_dau_nhanh"),
    ("may_bo_head_roi", "don_rac", "else {f\"refs/heads/{t}\" for t, s in td.nhanh.items() if s == head}", "else set()",
     "m12e_head_roi_khong_hay_mot_dau_nhanh"),
    ("may_nuot_loi_symbolic_ref", "don_rac", "        if rc not in (0, 1):                                         # rc 1: HEAD rời; mã khác: git lỗi", "        if False:",
     "m12f_git_loi_khong_phai_head_roi"),
    ("may_nhieu_packet_truoc", "don_rac", "    if loai == \"clone\" and sum(", "    if loai == \"clone\" and not (nhanh_n and set(nhanh_cb) - nhanh_n - {td.mac_dinh}) and sum(",
     "m12g_thu_tu_ma_giu"),
    ("cho_14_ngay", "don_rac", "timedelta(days=15, seconds=1)", "timedelta(days=14, seconds=1)", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_16_ngay", "don_rac", "timedelta(days=15, seconds=1)", "timedelta(days=16, seconds=1)", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_duoi_nhan_lf", "don_rac", 'RE_DUOI_CHO = re.compile(r"^([0-9]{8}T[0-9]{6}Z)-[0-9a-f]{8}\\Z")', 'RE_DUOI_CHO = re.compile(r"^([0-9]{8}T[0-9]{6}Z)-[0-9a-f]{8}$")', "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_bo_nhan_dau", "don_rac", "    if DAU_CHO_XOA not in ten:\n        return None", "    if True:\n        return None", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_tach_cuoi", "don_rac", "    goc_ten, _, duoi = ten.partition(DAU_CHO_XOA)", "    goc_ten, _, duoi = ten.rpartition(DAU_CHO_XOA)", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_nhan_goc_rong_cham", "don_rac", 'goc_ten in ("", ".", "..")', "False", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_sai_khuon_thanh_khong_cho", "don_rac", '    if not m:\n        return "hong", "", None', "    if not m:\n        return None", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_ngay_sai_thanh_khong_cho", "don_rac", '    except ValueError:\n        return "hong", "", None', "    except ValueError:\n        return None", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_bo_chan_tuong_lai", "don_rac", "    if luc > bay_gio:", "    if False:", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_bien_tuong_lai_bang", "don_rac", "    if luc > bay_gio:", "    if luc >= bay_gio:", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_bien_15_ngay_bang", "don_rac", "bay_gio - luc < CHO_XOA", "bay_gio - luc <= CHO_XOA", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_mat_git_van_goi_git", "don_rac", '    if not (p / ".git").exists():\n        return False', "    if False:\n        return False", "m18d_sua_luc_cho_do_lai_d8"),
    ("cho_bo_so_cay_git", "don_rac", "Path(s).resolve() == p", "True", "m18d_sua_luc_cho_do_lai_d8"),
    ("cho_cay_git_nhan_rong", "don_rac", "    return rc == 0 and bool(s) and Path(s).resolve() == p", "    return True if not s else (rc == 0 and Path(s).resolve() == p)", "m18d_sua_luc_cho_do_lai_d8"),
    ("cho_roi_sang_thuong", "don_rac", "        if cho is not None:", '        if cho is not None and (p / ".git").exists():', "m18d_sua_luc_cho_do_lai_d8"),
    ("cho_hong_thanh_giu", "don_rac", '            if kieu == "hong":\n                bn.them("thu_muc", p, "khong_do_duoc", ma="D8.cho_xoa")', '            if kieu == "hong":\n                bn.them("thu_muc", p, "giu", ma="D8.cho_xoa")', "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_chua_du_ngay_van_xet_xoa", "don_rac", '            elif kieu == "cho":', "            elif False:", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_giu_bo_ten_goc", "don_rac", "({str(p_goc)} if p_goc is not None else set())", "set()", "m18f_giu_va_packet_voi_thu_muc_cho"),
    ("cho_giu_bo_ten_cho", "don_rac", "{str(p)} | ({str(p_goc)} if p_goc is not None else set())", "({str(p_goc)} if p_goc is not None else {str(p)})", "m18f_giu_va_packet_voi_thu_muc_cho"),
    ("cho_bo_kiem_cay_git", "don_rac", "    if p_goc is not None and not cay_git_dung(p):", "    if False:", "m18d_sua_luc_cho_do_lai_d8"),
    ("cho_sai_ma_doi_ten", "don_rac", '    ma_lam = "D8.doi_ten" if p_goc is None else None', "    ma_lam = None", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_doi_ten_van_sao_luu", "don_rac", "ban = bool(ban) and p_goc is not None", "ban = bool(ban)", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_xoa_khong_sao_luu", "don_rac", "ban = bool(ban) and p_goc is not None", "ban = False", "m18e_xoa_sau_cho_va_sao_luu_90_ngay"),
    ("cho_kho_bo_ghi_chu_doi_ten", "don_rac", '"đổi tên chờ xoá" if p_goc is None else', '"" if p_goc is None else', "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_xoa_ngay_khong_doi_ten", "don_rac", "    dich = ten_cho(p) if p_goc is None else None", "    dich = None", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_moc_dau_luot", "don_rac", "    dich = ten_cho(p) if p_goc is None else None", "    dich = p.parent / (p.name + DAU_CHO_XOA + bn.d['luc_utc'].replace('-', '').replace(':', '') + '-0123abcd') if p_goc is None else None", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_prune_worktree_cho", "don_rac", "if not any(DAU_CHO_XOA in p.name and not", "if not any(False and not", "m18g_thuong_khong_cho_va_nhanh_wt_cho"),
    ("cho_khong_bao_gio_prune", "don_rac", "if not any(DAU_CHO_XOA in p.name and not (p / \".git\").exists() for p in con):", "if False:", "m18g_thuong_khong_cho_va_nhanh_wt_cho"),
    ("cho_bo_bu_1_giay", "don_rac", "timedelta(days=15, seconds=1)", "timedelta(days=15)", "m18c_bien_15_ngay_va_ten_cho_hong"),
    ("cho_prune_theo_dau_luot", "don_rac", "for p in con):", "for p in wt):", "m18g_thuong_khong_cho_va_nhanh_wt_cho"),
    ("cho_du_ngay_doi_ten_chong", "don_rac", " if p_goc is None else None\n    try:", "\n    try:", "m18e_xoa_sau_cho_va_sao_luu_90_ngay"),
    ("cho_doi_ten_ghi_de", "don_rac", "        if dich is not None and os.path.lexists(dich):", "        if False:", "m18b_loi_doi_ten_va_khoi_phuc"),
    ("cho_doi_ten_exists_thay_lexists", "don_rac", "os.path.lexists(dich)", "os.path.exists(dich)", "m18b_loi_doi_ten_va_khoi_phuc"),
    ("cho_worktree_dung_os_rename", "don_rac", "    if loai == \"worktree\":\n        rc,", "    if loai == \"worktree\" and dich is None:\n        rc,", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_nuot_loi_worktree_move", "don_rac", "        if rc != 0:\n            raise OSError(e.decode", "        if False:\n            raise OSError(e.decode", "m18b_loi_doi_ten_va_khoi_phuc"),
    ("cho_clone_khong_doi_ten", "don_rac", "        os.rename(p, dich)", "        pass", "m18a_doi_ten_cho_va_chay_kho"),
    ("cho_bo_ghi_chu_da_doi_ten", "don_rac", 'ghi_chu=f"đổi tên thành {dich.name}" if dich else ""', 'ghi_chu=""', "m18a_doi_ten_cho_va_chay_kho"),
    ("r2209_bo_maintenance_auto", "don_rac_test", "'maintenance." + "auto=false' ", "", "x23_tat_auto_maintenance_va_gc_trong_env_git"),
    ("r2209_bo_gc_auto", "don_rac_test", " 'gc." + "auto=0'", "", "x23_tat_auto_maintenance_va_gc_trong_env_git"),
    ('dung_khong_bien_nhan', 'don_rac', 'if a.lenh == "may" and bn.d["muc"]:', 'if False:', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('dung_bien_nhan_ca_khi_chua_lam', 'don_rac', 'if a.lenh == "may" and bn.d["muc"]:', 'if a.lenh == "may":', 'm12f_git_loi_khong_phai_head_roi'),
    ('dung_khong_ghi_ly_do', 'don_rac', '            bn.d["dung"] = {"ma": ma, "ly_do": ly_do}\n', '', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('dung_in_truoc_khi_ghi', 'don_rac', '            bn.d["dung"] = {"ma": ma, "ly_do": ly_do}\n', '            print("x", file=sys.stderr)\n            bn.d["dung"] = {"ma": ma, "ly_do": ly_do}\n', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('loi_la_khong_bat', 'don_rac', '        if a.lenh != "may" and not dung:', '        if not dung:', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('hong_dung_ngay', 'don_rac', '                if a.packet is not None:\n                    raise\n                bn.them("thu', '                raise\n                bn.them("thu', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('hong_packet_cung_di_tiep', 'don_rac', '                if a.packet is not None:\n                    raise\n                bn.them("thu', '                bn.them("thu', 'm12f_git_loi_khong_phai_head_roi'),
    ('hong_van_xoa_cho', 'don_rac', '            elif hong:\n', '            elif False:\n', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('hong_van_xoa_thuong', 'don_rac', '            if hong:\n', '            if False:\n', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('hong_khong_dung_cuoi', 'don_rac', '    if hong:     # kho', '    if False:     # kho', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('hong_khong_ghi_muc', 'don_rac', '                bn.them("thu_muc", p, "khong_do_duoc", ma="D8.doc_loi", ghi_chu=str(ex)[:300])\n', '', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('hong_khong_neu_ten', 'don_rac', '{hong[:5]}; sửa', '; sửa', 'r1997a_gap_thu_muc_hong_thi_chi_doi_ten'),
    ('stderr_dong_in_lan', 'don_rac', '    if sys.stderr is None:     # fd 2', '    if False:     # fd 2', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('stdout_khong_xa', 'don_rac', '        sys.stdout.flush()\n', '', 'r1997c_dung_giua_chung_van_co_bien_nhan'),
    ('r2244_nuot_loi_thu_muc', 'boc', '            except Giu as e:\n', '            except m.Dung:\n                bn.them("thu_muc", p, "khong_do_duoc")\n            except Giu as e:\n', 'r2244b_thu_muc_hong_va_lien_ket_ra_ngoai'),
    ('r2244_thieu_ten_chi_hoi_mot', 'boc', 'if not hasattr(m, ten):', 'if ten == "chot_them" and not hasattr(m, ten):', 'r2244b_thu_muc_hong_va_lien_ket_ra_ngoai'),
    ('r2244_che_tin_index_cu', 'boc', '*lenh], **kw)', '*lenh])', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_che_bo_kho_con', 'boc', 'x.startswith(b"160000 ")', 'False', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_che_tinh_ca_tep_vang', 'boc', '"--diff-filter=d", ', '', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_che_tinh_ca_sua_thay_duoc', 'boc', ' - ds(*so, "HEAD", "--", env=goc)', '', 'r2244i_khong_mat_ban_chi_con_trong_index'),
    ('r2244_index_bo_ban_da_add', 'boc', 'che |= ds(*so, "--cached"', 'ds(*so, "--cached"', 'r2244i_khong_mat_ban_chi_con_trong_index'),
    ('r2244_diff_ghi_index', 'boc', '"HEAD", "--", env=goc)   #', '"HEAD", "--")   #', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_che_theo_doi_ten', 'boc', ', "--no-renames")', ')', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_bo_sua_bi_che', 'boc', '        if che:\n', '        if False:\n', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_che_thieu_gach', 'boc', '"HEAD", "--", env=env) - ds(*so, "HEAD", "--", env=goc)', '"HEAD", env=env) - ds(*so, "HEAD", env=goc)', 'r2244h_khong_mat_phan_sua_bi_che'),
    ('r2244_index_giu_moi_ban_add', 'boc', ' & ds(*moi, *so, "--", env=env)', '', 'r2244i_khong_mat_ban_chi_con_trong_index'),
    ('r2244_index_tin_moc_gio', 'boc', '& ds(*moi, *so, "--", env=env)', '& ds(*so, "--")', 'r2244i_khong_mat_ban_chi_con_trong_index'),
    ('r2244_trong_bo_clone', 'boc', '        chot_ben_trong(p, ".git")\n', '', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_bo_thuong', 'boc', ' or chot_ben_trong(p)', '', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_thuong_mien_goc', 'boc', 'cua_no=None', 'cua_no=".git"', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_mien_ten_hoa', 'boc', 'x.name == cua_no', 'ten == cua_no', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_truoc_cong_cu', 'boc', '            thuong_goc(*con)\n', '            chot_ben_trong(con[3]), thuong_goc(*con)\n', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_ten_tran', 'boc', '{trong!r}', '{trong}', 'r2244f_con_thu_phai_giu_ben_trong'),
    ('r2244_trong_doc_het_truoc', 'boc', 'for x in muc:', 'for x in list(muc):', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_mien_moi_tang', 'boc', 'if thu == goc and x.name == cua_no:', 'if x.name == cua_no:', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_bo_kho', 'boc', ' or ten == ".git":', ':', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_bo_sot', 'boc', 'ten.startswith(DAU) or ', '', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_phan_biet_hoa', 'boc', 'x.name.lower()', 'x.name', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_qua_lien_ket', 'boc', 'follow_symlinks=False', 'follow_symlinks=True', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_trong_qua_junction', 'boc', ' != 0xA0000003', ' != 1', 'r2244g_xem_ben_trong_dung_pham_vi_go'),
    ('r2244_sot_tu_xu', 'boc', 'if p.name.startswith(DAU):   #', 'if False:   #', 'r2244e_sao_luu_va_go'),
    ('r2244_bo_nguon_chung', 'boc', 'if any(p in n.parents for n in a.nguon):', 'if False:', 'r2244a_giu_kho_dang_cho_dung_chung'),
    ('r2244_bo_alternates', 'boc', 'if alt.is_file():', 'if False:', 'r2244a_giu_kho_dang_cho_dung_chung'),
    ('r2244_bo_gitfile', 'boc', 'if dong.startswith("gitdir:"):', 'if False:', 'r2244a_giu_kho_dang_cho_dung_chung'),
    ('r2244_bo_lien_ket', 'boc', 'if con[0] != "worktree" and p.parent not in a.goc_that:', 'if False:', 'r2244b_thu_muc_hong_va_lien_ket_ra_ngoai'),
    ('r2244_thieu_ten_van_nap', 'boc', 'if not hasattr(m, ten):', 'if False:', 'r2244b_thu_muc_hong_va_lien_ket_ra_ngoai'),
    ('r2244_rest_cho_lenh_ghi', 'boc', 'if phuong_thuc != "GET":', 'if False:', 'r2244c_doc_github_va_guong'),
    ('r2244_guong_moi_loi', 'boc', 'if lan == 2 or "gương lệch" not in e.ly_do:', 'if lan == 2:', 'r2244c_doc_github_va_guong'),
    ('r2244_guong_hai_lan', 'boc', 'for lan in range(3):', 'for lan in range(1, 3):', 'r2244c_doc_github_va_guong'),
    ('r2244_neo_luon_dat', 'boc', 'return o.decode().strip() == "0"', 'return True', 'r2244d_cung_quyet_dinh_voi_cong_cu'),
    ('r2244_neo_khong_la_dat', 'boc', 'if rc == 0 and "tag" not in o.decode("utf-8", "replace").splitlines():\n                return False', 'if rc == 0 and "tag" not in o.decode("utf-8", "replace").splitlines():\n                return True', 'r2244d_cung_quyet_dinh_voi_cong_cu'),
    ('r2244_tag_luon_giu', 'boc', 'return m.neo_goc(td, cay, la_worktree, nhanh_wt)   #', 'return False   #', 'r2244d_cung_quyet_dinh_voi_cong_cu'),
    ('r2244_tuoi_khong_do', 'boc', '                return True\n        return False', '                return False\n        return False', 'r2244d_cung_quyet_dinh_voi_cong_cu'),
    ('r2244_tuoi_tinh_ca_git', 'boc', 'ds[:] = [x for x in ds if x != ".git"]', 'pass', 'r2244d_cung_quyet_dinh_voi_cong_cu'),
    ('r2244_goi_khong_doi_chieu', 'boc', '                if not ok:', '                if False:', 'r2244e_sao_luu_va_go'),
    ('r2244_sua_khong_luu', 'boc', '        if diff:\n', '        if False:\n', 'r2244e_sao_luu_va_go'),
    ('r2244_go_khong_doi_ten', 'boc', '        os.rename(dai(p), dai(moi))', '        moi = p', 'r2244e_sao_luu_va_go'),
)
TU_KIEM = (   # (tên, tệp, gốc, thay, ca đích, hạng mong đợi)
    # Lỗi vô can không được tính là giết: chốt 24 giờ luôn chặn; dừng sau khi đã ghi biên nhận
    *((f"r2162_vo_can_{t}_{c[5]}", "don_rac", a, b, c, "TIN_DUNG_GIA") for c in CA if re.match("r2162[cdef]_", c) for t, a, b in (
        ("luon_moi", "def con_moi(goc: Path) -> bool:\n", "def con_moi(goc: Path) -> bool:\n    return True\n"),
        ("rc_sau_bien_nhan", "    return 4 if bn.co_loi() else 0\n", "    return 3\n"))),
    ("vo_can_KeyError", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise KeyError('vo can')\n",
     "n02_guong_chu_quyen", "TIN_DUNG_GIA"),
    ("vo_can_trong_ca_so_tron", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise ValueError('vo can')\n",
     "y01_bien_7_ngay_moi_che_do", "TIN_DUNG_GIA"),
    ("vo_can_dung_3_trong_ca_so_tron", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise Dung(3, 'vo can')\n",
     "y01_bien_7_ngay_moi_che_do", "TIN_DUNG_GIA"),
    ("vo_can_dung_3_trong_ca_lenh_hong", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise Dung(3, 'vo can')\n",
     "y05_ca_lenh_doc_ngay_hong_thi_dung", "TIN_DUNG_GIA"),
    ("vo_can_dung_2_trong_ca_lenh_hong", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise Dung(2, 'vo can')\n",
     "y05_ca_lenh_doc_ngay_hong_thi_dung", "TIN_DUNG_GIA"),
    ("vo_can_thoat_1_trong_ca_lenh_hong", "don_rac", "def dung_guong(a) -> Path:\n", "def dung_guong(a) -> Path:\n    raise SystemExit(1)\n",
     "y05_ca_lenh_doc_ngay_hong_thi_dung", "TIN_DUNG_GIA"),
    ("chi_them_chu_thich", "don_rac", "DAU_GUONG = \"don-rac-guong.json\"\n",
     "DAU_GUONG = \"don-rac-guong.json\"  # vo hai\n", "n02_guong_chu_quyen", "SONG_SOT"),
)


def chay_con(ten_ca, env_ma):
    r = subprocess.run([sys.executable, "-B", str(HERE / "don_rac_test.py"), "--mot-ca", ten_ca], capture_output=True,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", **env_ma), timeout=900)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")


def phan_hang(rc, ra, ten_ca):
    if rc == 0:
        return "SONG_SOT"
    if rc == 3:
        return "GIET" if f"DO:{ten_ca}:" in ra else "TIN_DUNG_GIA"
    return "TIN_DUNG_GIA" if rc == 4 else "HONG"


BIEN_MA = {"don_rac": "DON_RAC_MA", "packet_loop": "PACKET_LOOP_MA", "ci": "CI_DANG_KY_MA", "wf": "DON_RAC_WF",
           "ps1": "DON_RAC_PS1", "boc": "DON_RAC_BOC"}


def chay_dot_bien(ten, tep, cu, moi, ten_ca):
    if ten_ca not in CA:
        return "HONG", f"ca đích {ten_ca} không tồn tại"
    tep_goc = HERE / "don_rac_test.py" if tep == "don_rac_test" else GOC_MA[tep]
    goc = tep_goc.read_text(encoding="utf-8")
    if goc.count(cu) != 1 or cu == moi:
        return "HONG", f"neo phải xuất hiện đúng 1 lần và đột biến phải đổi mã (thấy {goc.count(cu)})"
    with tempfile.TemporaryDirectory(prefix="don_rac_db_") as thu:
        ban_goc, ban_db = Path(thu) / f"goc_{tep_goc.name}", Path(thu) / f"db_{ten}_{tep_goc.name}"
        ban_goc.write_text(goc, encoding="utf-8")
        ban_db.write_text(goc.replace(cu, moi), encoding="utf-8")
        if tep == "don_rac_test":
            env_tu = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **{BIEN_MA[k]: str(GOC_MA[k]) for k in BIEN_MA}}
            def chay_ban(ban_script):
                r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(ban_script), "--mot-ca", ten_ca],
                                   capture_output=True, env=env_tu, timeout=900)
                return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")
            rc, ra = chay_ban(ban_goc)
            if rc != 0:
                return "HONG", f"ca đích không xanh trên bản gốc (rc={rc}): {ra[-300:]}"
            rc, ra = chay_ban(ban_db)
            return phan_hang(rc, ra, ten_ca), ra.strip()[-300:]
        if tep == "don_rac":       # bản sao phải tìm thấy lease_publish.py cạnh nó
            shutil.copy(HERE / "lease_publish.py", Path(thu) / "lease_publish.py")
        rc, ra = chay_con(ten_ca, {BIEN_MA[tep]: str(ban_goc)})
        if rc != 0:
            return "HONG", f"ca đích không xanh trên bản gốc (rc={rc}): {ra[-300:]}"
        rc, ra = chay_con(ten_ca, {BIEN_MA[tep]: str(ban_db)})
        return phan_hang(rc, ra, ten_ca), ra.strip()[-300:]


def chay_ca(ten):
    """(rc, dòng): 0 đạt · 3 `DO:<ca>:` (chỉ `TinHieuChotCa`) · 4 lỗi vô can — KHÔNG đổi lỗi vô can thành tín hiệu chốt."""
    try:
        CA[ten]()
    except TinHieuChotCa as e:
        return 3, f"DO:{ten}:{e}"
    except KhongDoDuoc as e:
        return 5, f"KHONG DO DUOC:{ten}:{e}"
    except Exception as e:
        return 4, f"HONG:{ten}:{type(e).__name__}: {e}"
    return 0, ""


def main(argv):
    if os.name == "nt" and not sys.flags.utf8_mode:     # bảng mã mặc định của máy Việt là cp1258
        return subprocess.run([sys.executable, "-B", str(HERE / "don_rac_test.py"), *argv], env=dict(os.environ, PYTHONUTF8="1")).returncode
    if len(argv) == 2 and argv[0] == "--mot-ca" and argv[1] in CA:
        rc, dong = chay_ca(argv[1])
        print(dong)
        return rc
    if argv:
        print("dung: don_rac_test.py [--mot-ca TEN]", file=sys.stderr)
        return 2
    from chon_dot_bien import dong_tong, loc
    tep_cua = {k: p.relative_to(ROOT).as_posix() for k, p in GOC_MA.items()} | {"don_rac_test": "ops/don_rac_test.py"}
    chay, bo_qua, tu_kiem = loc(ROOT, "ops/don_rac_test.py", DOT_BIEN, lambda d: (d[0], tep_cua[d[1]], d[2], d[4]), TU_KIEM)
    kq = [chay_ca(ten) for ten in CA]
    print("".join(f"[{dong}]\n" for rc, dong in kq if rc), end="")
    dat = sum(rc == 0 for rc, _ in kq)
    print(f"CA: {dat}/{len(kq)} dat")
    xau = [f"{ten}: {h} {ct}" for ten, tep, cu, moi, dich in chay for h, ct in [chay_dot_bien(ten, tep, cu, moi, dich)]
           if h != "GIET"]
    for x in xau:
        print(f"[DOT BIEN KHONG BI GIET DUNG] {x}")
    print(dong_tong(len(chay) - len(xau), len(chay), bo_qua))
    loi_tk = [f"{ten}: mong {mong}, duoc {h}" for ten, tep, cu, moi, dich, mong in tu_kiem
              for h in [chay_dot_bien(ten, tep, cu, moi, dich)[0]] if h != mong]
    for x in loi_tk:
        print(f"[TU KIEM] {x}")
    print(f"TU KIEM PHAN HANG: {'DAT' if not loi_tk else 'DO'} ({len(tu_kiem)} dot bien)")
    ok = dat == len(kq) > 0 and len(DOT_BIEN) > 0 and not xau and not loi_tk
    print(f"TONG: {'DAT' if ok else 'DO'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

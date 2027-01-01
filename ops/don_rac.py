#!/usr/bin/env python3
"""Công cụ dọn rác sau land — `ADR-0070` (đặc tả `ops/specs/wp1509-r2.md`, DON-RAC-B).

Ba lệnh: `nhanh` (đợt 1, đợt 2, lịch), `pr`, `may`. Mặc định CHẠY KHÔ: chỉ được ghi tệp biên nhận và kho gương bare
do chính công cụ tạo (nhận diện bằng `don-rac-guong.json`). Mọi ghi khác chỉ có ở `--ap-dung`. Chạy khô không thử
sao lưu (H14, H16): mục `thu_muc` ghi `se_lam` với ghi chú "sao lưu chưa thử", nên kết luận khô có thể khác
`--ap-dung` đúng ở lỗi sao lưu.

Mã thoát (H19): 0 xong (kể cả có mục `giu`) · 2 sai đối số · 3 không đo được ở mức toàn cục, không làm gì ·
4 có mục `loi`.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
import tempfile
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAU_GUONG = "don-rac-guong.json"
TRAN_CHUA_THEO_DOI = 30 * 1024 * 1024          # D8.lon
TUOI_GIU = timedelta(hours=24)                   # D8.tuoi — hằng số, không có cờ đổi
TUOI_NHANH = timedelta(days=7)                   # D6.tuoi — chỉ lượt quét toàn kho; hằng số, không có cờ đổi
GIU_SAO_LUU = timedelta(days=90)                 # H17
CHO_XOA = timedelta(days=15, seconds=1)          # D8.cho_xoa, không có cờ đổi; đếm từ mốc ngay trước lúc đổi tên, 1 giây bù phần lẻ bị cắt
DAU_CHO_XOA = ".don-rac-cho-"
RE_DUOI_CHO = re.compile(r"^([0-9]{8}T[0-9]{6}Z)-[0-9a-f]{8}\Z")
RE_SAO_LUU = re.compile(r"^(\d{8}T\d{6}Z)-[0-9a-f]{8}$")
RE_SHA40 = re.compile(r"^[0-9a-f]{40}\Z")   # không dùng `$`: `$` nhận cả LF ở cuối
RE_M8 = re.compile(r"^https://github\.com/[^/\s]+/[^/\s]+/issues/\d+#issuecomment-\d+$")
TRANG_THAI = ("se_lam", "da_lam", "giu", "khong_do_duoc", "loi", "chuyen_lich")


class Dung(Exception):
    """Dừng toàn cục với mã thoát `ma` (2 hay 3) — không làm gì thêm."""

    def __init__(self, ma: int, ly_do: str):
        super().__init__(ly_do)
        self.ma, self.ly_do = ma, ly_do


def _utf8() -> None:
    if sys.stderr is None:     # fd 2 bị đóng: print(file=None) sẽ in lẫn vào stdout, nơi có thể đang chứa biên nhận (wp1997)
        sys.stderr = open(os.devnull, "w", encoding="utf-8")
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def chay(cmd, cwd=None, nhap=None, env=None):
    r = subprocess.run([str(x) for x in cmd], cwd=None if cwd is None else str(cwd), input=nhap, capture_output=True,
                       env=env)
    return r.returncode, r.stdout, r.stderr


def git(kho, *a, nhap=None):
    return chay(["git", "-C", kho, *a], nhap=nhap)


def git_ra(kho, *a) -> str:
    rc, o, e = git(kho, *a)
    if rc != 0:
        raise Dung(3, f"git {' '.join(map(str, a))} rc={rc}: {e.decode('utf-8', 'replace').strip()}")
    return o.decode("utf-8", "replace")


def dung_kho(cay: Path, gitdir) -> bool:
    """#2167: git chạy ở `cay` có đọc đúng `gitdir` không. `.git` hỏng thì git leo lên kho chứa nó; `gitdir` None: không xác định được."""
    rc, o, _ = git(cay, "rev-parse", "--absolute-git-dir")
    that = Path(o.decode("utf-8", "replace").rstrip("\r\n"))
    return rc == 0 and gitdir is not None and that.is_dir() and that.samefile(gitdir)


def gitdir_cua(p: Path):
    """Thư mục git mà `.git` của `p` trỏ tới, theo chính git; None khi `.git` hỏng."""
    rc, o, _ = git(p, "rev-parse", "--resolve-git-dir", p / ".git")
    d = p / o.decode("utf-8", "replace").rstrip("\r\n")
    return d if rc == 0 and d.is_dir() else None


def kiem_moi_truong() -> None:
    """#2167: biến môi trường đổi kho, index hay lịch sử git đọc (danh sách của chính git, thêm `GIT_NAMESPACE`) ⇒ dừng trước mọi việc."""
    rc, o, _ = chay(["git", "rev-parse", "--local-env-vars"])
    if rc != 0:
        raise Dung(3, "không hỏi được git danh sách biến môi trường theo kho")
    co = sorted(({*o.decode().split(), "GIT_NAMESPACE"} - {"GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT"}) & set(os.environ))
    if co:
        raise Dung(2, f"môi trường có {', '.join(co)}: git có thể đọc kho khác; bỏ các biến này rồi chạy lại")


def kiem_guong(g: Path) -> None:
    """#2167: gương chỉ được có ref của máy chủ và lịch sử thật."""
    la = [r for r in git_ra(g, "for-each-ref", "--format=%(refname)").splitlines() if not r.startswith(("refs/heads/", "refs/tags/"))]
    if not (g / "HEAD").is_file() or not (g / "HEAD").read_bytes().startswith(b"ref: refs/heads/"):
        la.append("HEAD rời")
    if (g / "info" / "grafts").exists():
        la.append("info/grafts")
    if la:
        raise Dung(3, f"gương {g} có thứ không phải của máy chủ: {la[:5]}; xoá thư mục gương để công cụ dựng lại")


def gh(duong, phuong_thuc="GET", truong=None):
    """`gh api` — trả JSON; lỗi (gồm 403/429 giới hạn tỷ lệ) ném `Dung(3)`."""
    cmd = ["gh", "api", "-X", phuong_thuc, duong]
    for k, v in (truong or {}).items():
        cmd += ["-f", f"{k}={v}"]
    try:
        rc, o, e = chay(cmd)
    except OSError as ex:
        raise Dung(3, f"gh không chạy được: {ex}") from None
    if rc != 0:
        raise Dung(3, f"gh api {phuong_thuc} {duong} rc={rc}: {e.decode('utf-8', 'replace').strip()}")
    try:
        return json.loads(o.decode("utf-8") or "null")
    except ValueError as ex:
        raise Dung(3, f"gh api {duong}: JSON hỏng: {ex}") from None


def gh_trang(duong):
    """Phân trang `per_page=100&page=N` tới trang dưới 100 mục (không dùng `--paginate`)."""
    tat_ca, trang = [], 1
    noi = "&" if "?" in duong else "?"
    while True:
        muc = gh(f"{duong}{noi}per_page=100&page={trang}")
        if not isinstance(muc, list):
            raise Dung(3, f"gh api {duong}: trang {trang} không phải danh sách")
        tat_ca += muc
        if len(muc) < 100:
            return tat_ca
        trang += 1


def nap_lease_publish():
    spec = importlib.util.spec_from_file_location("lease_publish_cho_don_rac", HERE / "lease_publish.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class BienNhan:
    def __init__(self, a):
        self.d = {"schema": "don_rac.v1", "packet": a.packet, "dot": getattr(a, "dot", None),
                  "luc_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "lenh": a.lenh,
                  "che_do": "ap_dung" if a.ap_dung else "chay_kho", "ban_ghi_m8": a.ban_ghi_m8,
                  "nha_lease": getattr(a, "nha_lease", None), "muc": []}
        self.ap_dung = a.ap_dung

    def them(self, loai, dich, trang_thai, sha=None, ma=None, ban_va=None, ghi_chu=""):
        if not self.ap_dung and trang_thai not in ("se_lam", "giu", "khong_do_duoc"):
            raise AssertionError(f"chạy khô không được ghi trạng thái {trang_thai}")
        self.d["muc"].append({"loai": loai, "dich": str(dich), "sha": sha, "trang_thai": trang_thai, "ma": ma,
                              "ban_va": None if ban_va is None else str(ban_va), "ghi_chu": ghi_chu})

    def lam(self):
        return "da_lam" if self.ap_dung else "se_lam"

    def co_loi(self):
        return any(m["trang_thai"] == "loi" for m in self.d["muc"])


# ---------------------------------------------------------------- tiền đo (H1–H3)

def dung_guong(a) -> Path:
    """H1: gương bare do công cụ quản lý; fetch có prune; so TẬP cặp (tên, SHA) với `ls-remote --heads`."""
    g = Path(a.guong)
    if g.exists() and any(g.iterdir()) and not (g / DAU_GUONG).is_file():
        raise Dung(2, f"--guong {g} không rỗng và không có {DAU_GUONG}: không phải gương của công cụ")
    if not (g / DAU_GUONG).is_file():
        g.mkdir(parents=True, exist_ok=True)
        git_ra(g, "init", "-q", "--bare")
        (g / DAU_GUONG).write_text(json.dumps({"cong_cu": "ops/don_rac.py"}) + "\n", encoding="utf-8")
    if not dung_kho(g, g):
        raise Dung(3, f"gương {g} hỏng hay chứa kho khác: git không đọc đúng nó; xoá thư mục này để công cụ dựng lại")
    kiem_guong(g)
    for _ in range(1 if a.lenh == "may" else 3):   # nhánh đổi giữa fetch và ls-remote thì đo lại; `may`: bộ bọc trên máy tự đo lại
        git_ra(g, "fetch", "-q", "--prune", "--force", a.remote, "+refs/heads/*:refs/heads/*", "+refs/tags/*:refs/tags/*")
        may_chu = set()
        for dong in git_ra(".", "ls-remote", "--heads", a.remote).splitlines():
            sha, ref = dong.split("\t", 1)
            may_chu.add((ref.removeprefix("refs/heads/"), sha))
        cuc_bo = set()
        for dong in git_ra(g, "for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads").splitlines():
            ten, sha = dong.rsplit(" ", 1)
            cuc_bo.add((ten, sha))
        if may_chu == cuc_bo:
            return g
    raise Dung(3, f"gương lệch máy chủ: thiếu {sorted(may_chu - cuc_bo)[:5]} thừa {sorted(cuc_bo - may_chu)[:5]}")


class TienDo:
    """Trạng thái đọc một lần: nhánh, tag, PR mở, nhánh mặc định, lease (H1–H3)."""

    def __init__(self, a, can_lease=True):
        self.a = a
        self.g = dung_guong(a)
        info = gh(f"repos/{a.repo}")
        self.mac_dinh = info.get("default_branch") if isinstance(info, dict) else None
        if not self.mac_dinh:
            raise Dung(3, "không đọc được nhánh mặc định")
        self.pr_mo = gh_trang(f"repos/{a.repo}/pulls?state=open")
        self.nhanh = dict(self._ref("refs/heads"))
        self.tag = self._tag_commit()
        self.lp = self.lease = None
        self.lease_theo_cap = {}
        if can_lease:
            self.lp = nap_lease_publish()
            try:
                self.lease = self.lp._quet_lease_toan_kho(self.g, doi_chieu_ref=False)
            except self.lp.Chan as e:
                raise Dung(3, f"quét lease: {e.thong_diep}") from None
            for w in self.lease:
                self.lease_theo_cap[(w["blob"], w["path"])] = w
        self._tep_lease = {}
        self._chi_muc = None
        self.goi_y = {}

    def _ref(self, tien_to):
        out = git_ra(self.g, "for-each-ref", "--format=%(refname) %(objectname)", tien_to)
        return [(r.removeprefix(tien_to + "/"), s) for r, s in (d.rsplit(" ", 1) for d in out.splitlines())]

    def _tag_commit(self):
        """QF tag-trỏ-tree (#1790): tag → commit nó trỏ tới. Tag trỏ tree/blob (vd `rescue/d0-2026-08-04` trên kho thật) không giữ
        được đầu nhánh nào nên bỏ qua; git lỗi ⇒ `Dung(3)`. Tag nhẹ đọc thẳng từ một `for-each-ref`; tag có chú thích LUÔN bóc bằng
        `rev-parse ^{commit}` (không dựa `%(*objecttype)`, vì git mới bóc trọn tag lồng còn git cũ chỉ bóc một lớp)."""
        out = git_ra(self.g, "for-each-ref", "--format=%(refname) %(objecttype) %(objectname)", "refs/tags")
        kq = {}
        for d in out.splitlines():
            ref, loai, sha = d.split(" ")
            ten = ref.removeprefix("refs/tags/")
            if loai == "commit":
                kq[ten] = sha
            elif loai in ("tree", "blob"):
                continue
            else:   # tag có chú thích (một hay nhiều lớp): bóc đến cùng, chỉ bỏ qua khi đích thật là tree/blob
                rc, o, _ = git(self.g, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}")
                if rc == 0:
                    kq[ten] = o.decode().strip()
                elif git_ra(self.g, "cat-file", "-t", f"{ref}^{{}}").strip() not in ("tree", "blob"):
                    raise Dung(3, f"tag {ten}: không bóc được về commit")
        return kq

    def nam_tron(self, sha) -> bool:
        return git_ra(self.g, "rev-list", "--count", f"refs/heads/{self.mac_dinh}..{sha}").strip() == "0"

    def tep_lease_tren(self, nhanh):
        """(blob, path) của mọi tệp lease trên RIÊNG nhánh này (không dùng trường `ref` của kết quả quét)."""
        if nhanh not in self._tep_lease:
            out = git_ra(self.g, "ls-tree", "-r", f"refs/heads/{nhanh}", "--", "ops/leases")
            ds = []
            for dong in out.splitlines():
                meta, duong = dong.split("\t", 1)
                _, loai, blob = meta.split()
                if loai == "blob" and duong.endswith((".yaml", ".yml")):
                    ds.append((blob, duong))
            self._tep_lease[nhanh] = ds
        return self._tep_lease[nhanh]

    def con_giu(self, w):
        """None: không giữ · 'giu' · 'khong_do_duoc' (bảng ba trạng thái của `_bia_mo_doi_xung`)."""
        try:
            if self.lp._phan_loai_lease(w["lease"]) != "CÒN_HẠN":
                return None
        except self.lp.Chan:
            return "khong_do_duoc"
        bia = self.lp._bia_mo_doi_xung(w["lease"], self.lease)
        if bia is True:
            return None
        return "khong_do_duoc" if bia is False else "giu"

    def nhanh_packet(self, n):
        """H4 (#2019): nhánh của packet n là đúng các nhánh người chạy nêu bằng `--nhanh <tên>@<SHA>`; công cụ không suy chủ nhánh từ đâu.
        `self.khai_n`: nhánh lease của n khai ở `branch:`. `self.goi_y`: nhánh chưa nêu mà lease của n khai, hay mang tên `wp<n>` và có
        tệp lease của n, kèm ghi chú; chỉ để báo."""
        cua_n = [w for w in self.lease if type(w["lease"].get("packet_issue")) is int and w["lease"]["packet_issue"] == n]
        if not cua_n:
            raise Dung(3, f"không đọc được lease nào của packet {n}")
        for ten, sha in self.a.nhanh.items():
            if ten == self.mac_dinh or self.nhanh.get(ten) != sha:
                raise Dung(3, f"--nhanh {ten}: là nhánh mặc định, hay máy chủ không có nhánh ấy ở {sha}")
        self.khai_n = {w["lease"]["branch"] for w in cua_n if isinstance(w["lease"].get("branch"), str)}
        cap, goc = {(w["blob"], w["path"]) for w in cua_n}, set(self.tep_lease_tren(self.mac_dinh))
        for t in sorted(set(self.nhanh) - set(self.a.nhanh) - {self.mac_dinh}):
            tren = set(self.tep_lease_tren(t))
            if t in self.khai_n or (cap & tren and re.search(rf"(?i)(?<![a-z0-9])wp{n}(?![0-9])", t)):
                khac = {str(self.lease_theo_cap[c]["lease"].get("packet_issue")) for c in tren - goc} - {str(n)}
                self.goi_y[t] = "đúng là của packet thì nêu --nhanh" + (f"; còn lease của packet {', '.join(sorted(khac))}" if khac else "")
        return set(self.a.nhanh)

    def pr_cua_packet(self, ds_pr, nhanh_n):
        return [p for p in ds_pr if (p.get("head") or {}).get("ref") in nhanh_n
                and ((p.get("head") or {}).get("repo") or {}).get("full_name") == self.a.repo]


def chung_minh_land(td, n, x, nhanh_n):
    """H5: X merged · base là nhánh mặc định · merge commit trên first-parent · X là PR của packet N."""
    p = gh(f"repos/{td.a.repo}/pulls/{x}")
    if not (isinstance(p, dict) and p.get("merged") is True):
        raise Dung(3, f"--land-pr {x}: chưa merge")
    if (p.get("base") or {}).get("ref") != td.mac_dinh:
        raise Dung(3, f"--land-pr {x}: base không phải {td.mac_dinh}")
    mc = p.get("merge_commit_sha") or ""
    if mc not in git_ra(td.g, "rev-list", "--first-parent", f"refs/heads/{td.mac_dinh}").split():
        raise Dung(3, f"--land-pr {x}: merge commit không nằm trên first-parent {td.mac_dinh}")
    if not td.pr_cua_packet([p], nhanh_n):
        raise Dung(3, f"--land-pr {x}: không phải PR của packet {n}")
    return p


# ---------------------------------------------------------------- lệnh nhanh (H6–H9)

def chi_muc_url(td) -> str:
    """H9 (wp1793): MỘT chỉ mục mỗi lượt cho D5.8 — dòng `/blob/`·`/tree/` của nhánh mặc định, thân mọi Issue/PR, mọi issue
    comment, mọi review comment, nối bằng NUL.
    Thay 2 lần `search/issues` cộng đọc comment cho TỪNG nhánh (đo 19-12: 26 phút cho ~600 nhánh). Lỗi ⇒ `Dung(3)`, nhớ cả lỗi."""
    if td._chi_muc is None:
        try:
            rc, o, _ = git(td.g, "grep", "-h", "-F", "-e", "/blob/", "-e", "/tree/", f"refs/heads/{td.mac_dinh}")
            if rc not in (0, 1):
                raise Dung(3, "git grep lỗi")
            than = [o.decode("utf-8", "replace")]   # mọi dòng của nhánh mặc định có /blob/ hay /tree/, grep MỘT lần
            than += [x.get("body") or "" for x in gh_trang(f"repos/{td.a.repo}/issues?state=all")]
            than += [x.get("body") or "" for x in gh_trang(f"repos/{td.a.repo}/issues/comments")]
            than += [x.get("body") or "" for x in gh_trang(f"repos/{td.a.repo}/pulls/comments")]
            td._chi_muc = _tien_to_url("\0".join(than))
        except Dung as e:
            td._chi_muc = e
    if isinstance(td._chi_muc, Dung):
        raise td._chi_muc
    return td._chi_muc


def _tien_to_url(van_ban: str) -> frozenset:
    """Tập `/blob/<tiền tố>/` và `/tree/<tiền tố>/` có trong văn bản: sau mỗi `/blob/`·`/tree/`, mọi tiền tố của token (tới khoảng
    trắng) kết thúc bằng `/`. `/blob/<nhánh>/` là chuỗi con của văn bản ⇔ nó thuộc tập (tên nhánh không chứa khoảng trắng)."""
    tap = set()
    for loai in ("/blob/", "/tree/"):
        i = van_ban.find(loai)
        while i >= 0:
            j = i + len(loai)
            k = j
            while k < len(van_ban) and not van_ban[k].isspace() and van_ban[k] != "\0":
                if van_ban[k] == "/":
                    tap.add(loai + van_ban[j:k + 1])
                k += 1
            i = van_ban.find(loai, i + 1)
    return frozenset(tap)


def dan_url(td, ten):
    """D5.8: True nếu có chỗ dẫn hiện vật bằng URL theo TÊN nhánh; lỗi ném Dung(3) để người gọi ghi khong_do_duoc."""
    mau = (f"/blob/{ten}/", f"/tree/{ten}/")
    cm = chi_muc_url(td)
    return any(m in cm for m in mau)   # tra tập, O(1) mỗi nhánh


def ngay_theo_sha(g, ds):
    """D6.tuoi (wp1944): {SHA: giờ committer, giây unix}, đọc từ byte gốc của commit. Không qua phép đọc ngày của git (nó đổi
    số âm, số tràn và phụ thuộc commit-graph). Dòng committer không đúng khuôn, thiếu hay lặp thì SHA ấy vắng mặt."""
    ds = sorted(set(ds))
    rc, o, e = git(g, "-c", "core.useReplaceRefs=false", "cat-file", "--batch", nhap="".join(f"{s}\n" for s in ds).encode())
    if rc != 0:
        raise Dung(3, f"đọc ngày commit rc={rc}: {e.decode('utf-8', 'replace').strip()[:300]}")
    ngay, i = {}, 0
    for s in ds:
        dau, _, _ = o[i:i + 100].partition(b"\n")
        if not re.fullmatch(s.encode() + rb" commit [0-9]+", dau):
            raise Dung(3, f"đọc ngày commit {s}: {dau.decode('utf-8', 'replace')}")
        i += len(dau) + 1
        nd = o[i:i + int(dau.split()[2])]
        i += len(nd) + 1
        dong = [d for d in nd.partition(b"\n\n")[0].split(b"\n") if d.startswith(b"committer ")]
        m = re.fullmatch(rb"committer .*> ([1-9][0-9]{0,11}) [+-][0-9]{4}", dong[0]) if len(dong) == 1 else None
        if m:
            ngay[s] = int(m[1])
    return ngay


def xet_xoa(td, ten, sha, dot, tag_gia):
    """Trả (ma, trang_thai) của điều D5 đầu tiên giữ nhánh, hay (None, None) nếu xoá được."""
    nam_tron = td.nam_tron(sha)
    co_tag = any(s == sha for t, s in {**td.tag, **tag_gia}.items() if t.lower().startswith("luu-tru/"))
    if not (nam_tron or (dot != 1 and co_tag)):
        return "D5.1", "giu"
    if ten == td.mac_dinh or ten.lower().startswith("luu-tru/"):
        return "D5.2", "giu"
    for p in td.pr_mo:
        if ten in ((p.get("head") or {}).get("ref"), (p.get("base") or {}).get("ref")):
            return "D5.3", "giu"
    tren = set(td.tep_lease_tren(ten))
    for cap in tren:
        if cap not in td.lease_theo_cap:
            return "D5.4", "khong_do_duoc"
    lien_quan = [w for w in td.lease if w["lease"].get("branch") == ten or (w["blob"], w["path"]) in tren]
    for w in lien_quan:
        kq = td.con_giu(w)
        if kq:
            return "D5.4", kq
    for blob, duong in tren:
        w = td.lease_theo_cap[(blob, duong)]
        try:
            het = td.lp._phan_loai_lease(w["lease"]) != "CÒN_HẠN"
        except td.lp.Chan:
            return "D5.7", "khong_do_duoc"
        if het:
            continue
        rc, o, _ = git(td.g, "rev-parse", f"refs/heads/{td.mac_dinh}:{duong}")
        if rc != 0 or o.decode().strip() != blob:
            return "D5.7", "giu"
    try:
        if dan_url(td, ten):
            return "D5.8", "giu"
    except Dung:
        return "D5.8", "khong_do_duoc"
    return None, None


def lenh_nhanh(a, bn):
    td = TienDo(a)
    if a.packet is not None:
        nhanh_n = td.nhanh_packet(a.packet)
        if a.dot == 1:
            ung_vien = [t for t in nhanh_n if not t.startswith("ops/") and not td.tep_lease_tren(t)]
            td.goi_y = {t: v for t, v in td.goi_y.items() if not t.startswith("ops/") and not td.tep_lease_tren(t)}
        else:
            ung_vien = list(nhanh_n)
        for t, v in td.goi_y.items():
            bn.them("nhanh", t, "chuyen_lich" if a.ap_dung else "giu", td.nhanh[t], "H4.can_neu_ten", ghi_chu=v)
    else:
        ung_vien = [t for t in td.nhanh if t != td.mac_dinh]
    ngay = ngay_theo_sha(td.g, td.nhanh.values()) if a.packet is None else {}
    moc = (datetime.strptime(bn.d["luc_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) - TUOI_NHANH).timestamp()
    da_xu_ly = 0   # H4: lịch làm thật tối đa N nhánh mỗi lượt, commit đầu cũ nhất trước; ngày không đo được xếp đầu
    for ten in sorted(ung_vien, key=lambda t: (ngay.get(td.nhanh[t], 0) if a.toi_da is not None else 0, t)):
        sha = td.nhanh[ten]
        t = ngay.get(sha)
        if a.packet is None and (t is None or t > moc):   # D6.tuoi: trước khi tạo tag, trước trần H4
            bn.them("nhanh", ten, "khong_do_duoc" if t is None else "giu", sha, "D6.tuoi")
            continue
        if a.toi_da is not None and a.ap_dung and da_xu_ly >= a.toi_da:
            bn.them("nhanh", ten, "chuyen_lich", sha, "H4.toi_da", ghi_chu=f"vượt trần {a.toi_da} nhánh mỗi lượt")
            continue
        tag_gia = {}
        if a.dot != 1 and not td.nam_tron(sha) and not ten.lower().startswith("luu-tru/") and ten != td.mac_dinh:
            tt = f"luu-tru/{ten}"
            da_co = any(s == sha for t, s in td.tag.items() if t.lower().startswith("luu-tru/"))
            if tt in td.tag and td.tag[tt] != sha:
                bn.them("nhanh", ten, "giu", sha, "D4.tag_trung", ghi_chu=f"tag {tt} đã có, trỏ {td.tag[tt]}")
                continue
            if tt not in td.tag and not da_co:
                if a.ap_dung:
                    rc, _, e = git(td.g, "push", a.remote, f"{sha}:refs/tags/{tt}")
                    rc2, o, _ = git(".", "ls-remote", "--tags", a.remote, f"refs/tags/{tt}")
                    if rc != 0 or rc2 != 0 or not o.decode().startswith(sha):
                        bn.them("tag", tt, "loi", sha, ghi_chu=e.decode("utf-8", "replace").strip()[:300])
                        continue
                    td.tag[tt] = sha
                    bn.them("tag", tt, "da_lam", sha)
                else:
                    tag_gia[tt] = sha
                    bn.them("tag", tt, "se_lam", sha)
        ma, tt_giu = xet_xoa(td, ten, sha, a.dot, tag_gia)
        if ma:
            bn.them("nhanh", ten, tt_giu, sha, ma)
            continue
        if not a.ap_dung:
            bn.them("nhanh", ten, "se_lam", sha)
            continue
        da_xu_ly += 1
        rc, _, e = git(td.g, "push", f"--force-with-lease=refs/heads/{ten}:{sha}", a.remote, f":refs/heads/{ten}")
        rc2, o, e2 = git(".", "ls-remote", "--heads", a.remote, f"refs/heads/{ten}")
        con = o.decode().split()
        if rc2 != 0:
            bn.them("nhanh", ten, "loi", sha, ghi_chu=f"đọc lại lỗi: {e2.decode('utf-8', 'replace').strip()[:200]}")
        elif not con:
            bn.them("nhanh", ten, "da_lam", sha)
        elif con[0] != sha:
            bn.them("nhanh", ten, "loi", sha, ghi_chu=f"cas: nhánh đã đổi sang {con[0]}")
        else:
            bn.them("nhanh", ten, "loi", sha, ghi_chu=f"khac: {e.decode('utf-8', 'replace').strip()[:200]}")


# ---------------------------------------------------------------- lệnh pr (H10, H11)

def dong_pr(a, bn, td, so, sha, loi_noi):
    if not a.ap_dung:
        bn.them("pr", f"#{so}", "se_lam", sha, ghi_chu=loi_noi)
        return
    def do():
        p = gh(f"repos/{a.repo}/pulls/{so}")
        return p["state"], p["head"]["sha"]
    try:
        if do() != ("open", sha):       # đo lại ngay trước khi đóng; GitHub không có CAS nên đo cả sau khi đóng
            bn.them("pr", f"#{so}", "khong_do_duoc", sha, ghi_chu="PR đã đổi từ lúc liệt kê")
            return
        gh(f"repos/{a.repo}/pulls/{so}", "PATCH", {"state": "closed"})
        sau = do()
        dat = sau == ("closed", sha)
        if dat:
            gh(f"repos/{a.repo}/issues/{so}/comments", "POST", {"body": loi_noi})
    except Dung as e:
        bn.them("pr", f"#{so}", "loi", sha, ghi_chu=e.ly_do[:300])
        return
    if dat:
        bn.them("pr", f"#{so}", "da_lam", sha, ghi_chu=loi_noi)
    else:
        bn.them("pr", f"#{so}", "loi", sha, ghi_chu=f"sau khi đóng: {sau[0]} ở {sau[1]}; head đổi giữa chừng thì xem rồi mở lại PR")


def lenh_pr(a, bn):
    td = TienDo(a)
    if a.packet is not None:
        nhanh_n = td.nhanh_packet(a.packet)
        chung_minh_land(td, a.packet, a.land_pr, nhanh_n | td.khai_n)
        for p in td.pr_cua_packet(td.pr_mo, nhanh_n | set(td.goi_y)):
            ten, sha = p["head"]["ref"], p["head"].get("sha")
            if p.get("number") == a.land_pr:
                continue
            if ten in td.goi_y:
                bn.them("pr", f"#{p['number']}", "chuyen_lich" if a.ap_dung else "giu", sha, "H4.can_neu_ten", ghi_chu=f"{ten}: {td.goi_y[ten]}")
            elif sha != td.nhanh[ten]:
                bn.them("pr", f"#{p['number']}", "khong_do_duoc", sha, ghi_chu="head.sha lệch SHA đã nêu")
            else:
                dong_pr(a, bn, td, p["number"], sha, f"Thay bởi #{a.land_pr} (đã land) — ADR-0070 D7.")
        return
    for p in td.pr_mo:
        h = p.get("head") or {}
        ref, sha = h.get("ref"), h.get("sha")
        if (h.get("repo") or {}).get("full_name") != a.repo or td.nhanh.get(ref) != sha:
            bn.them("pr", f"#{p.get('number')}", "khong_do_duoc", sha, ghi_chu="fork hay head.sha lệch gương")
            continue
        if td.nam_tron(sha):
            dong_pr(a, bn, td, p["number"], sha, f"Mọi commit của head đã nằm trong {td.mac_dinh} — ADR-0070 D7.")


# ---------------------------------------------------------------- lệnh may (H12–H17)

def doc_giu(a):
    """None: không có danh sách · set: các mục · 'hong': truyền mà không đọc được (giữ MỌI ứng viên)."""
    if a.giu is None:
        return None
    try:
        return {d.strip() for d in Path(a.giu).read_text(encoding="utf-8").splitlines() if d.strip()}
    except (OSError, UnicodeDecodeError):
        return "hong"


def tep_trong(goc: Path):
    for p in sorted(goc.rglob("*")):
        if ".git" in p.relative_to(goc).parts[:1]:
            continue
        if p.is_file() or p.is_symlink():
            yield p


def con_moi(goc: Path) -> bool:
    nguong = datetime.now(timezone.utc).timestamp() - TUOI_GIU.total_seconds()
    return any(p.lstat().st_mtime > nguong for p in tep_trong(goc))


def chua_theo_doi(cay: Path):
    rc, o, _ = git(cay, "ls-files", "--others", "-z")     # không `--exclude-standard`: GỒM tệp bị bỏ qua
    if rc != 0:
        raise Dung(3, "git ls-files lỗi")
    return [x for x in o.decode("utf-8", "replace").split("\0") if x]


def tong_kich_thuoc(goc: Path, ds) -> int:
    return sum((goc / x).lstat().st_size for x in ds)


def neo_may_chu(td, cay: Path, la_worktree: bool, nhanh_wt) -> bool:
    """D8.neo: mọi commit có trong gương và đã thuộc ref máy chủ. Clone: HEAD và MỌI ref cục bộ (gồm refs/stash, tag
    cục bộ, remote-tracking). Worktree liên kết dùng chung ref với kho chính, nên chỉ HEAD và nhánh nó đang checkout."""
    if la_worktree:
        shas = {git_ra(cay, "rev-parse", "HEAD").strip()}
        if nhanh_wt:
            shas.add(git_ra(cay, "rev-parse", f"refs/heads/{nhanh_wt}").strip())
    else:
        out = git_ra(cay, "for-each-ref", "--format=%(objectname)", "refs")
        shas = set(out.split()) | {git_ra(cay, "rev-parse", "HEAD").strip()}
    for s in shas:
        rc, o, _ = git(cay, "cat-file", "-t", s)
        if rc != 0:
            return False
        if o.decode().strip() == "tag":
            s = git_ra(cay, "rev-parse", f"{s}^{{commit}}").strip()
        if git(td.g, "cat-file", "-e", f"{s}^{{commit}}")[0] != 0:
            return False
        if git_ra(td.g, "rev-list", "--count", s, "--not", "--all").strip() != "0":
            return False
    return True


def so_cay(goc: Path, ban: Path) -> bool:
    """So nội dung và kiểu từng tệp (trừ `.git`) giữa thư mục gốc và bản dựng lại từ sao lưu."""
    a = {p.relative_to(goc).as_posix(): p for p in tep_trong(goc)}
    b = {p.relative_to(ban).as_posix(): p for p in tep_trong(ban)}
    if set(a) != set(b):
        return False
    for k, p in a.items():
        q = b[k]
        if p.is_symlink() != q.is_symlink():
            return False
        if p.is_symlink():
            if os.readlink(p) != os.readlink(q):
                return False
        elif p.read_bytes() != q.read_bytes():
            return False
    return True


def ghi_manifest(thu: Path):
    m = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(thu.iterdir()) if p.is_file()}
    (thu / "manifest.json").write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8")


def thu_muc_sao_luu(a, ten) -> Path:
    goc = Path(a.sao_luu) / f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{secrets.token_hex(4)}"
    d = goc / ten
    d.mkdir(parents=True)
    return goc, d


def _giai(t, dich):
    try:
        t.extractall(dich, filter="tar")
    except TypeError:                     # Python cũ không có `filter`
        t.extractall(dich)


def sao_luu_git(a, cay: Path):
    """H14: status, diff (không lọc), danh sách và gói tệp chưa theo dõi (gồm bị bỏ qua), manifest; đọc lại so nội dung."""
    goc, d = thu_muc_sao_luu(a, cay.name)
    (d / "status.txt").write_bytes(git(cay, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all", "--ignored")[1])
    rc, diff, e = git(cay, "diff", "--binary", "HEAD")
    if rc != 0:
        raise OSError(f"git diff lỗi: {e!r}")
    (d / "diff.patch").write_bytes(diff)
    ds = chua_theo_doi(cay)
    (d / "untracked.lst").write_text("\n".join(ds) + ("\n" if ds else ""), encoding="utf-8")
    with tarfile.open(d / "untracked.tar.gz", "w:gz") as t:
        for x in ds:
            t.add(cay / x, arcname=x, recursive=False)
    ghi_manifest(d)
    with tempfile.TemporaryDirectory(prefix="don-rac-doc-lai-") as tam:
        tam = Path(tam)
        rc, arc, _ = git(cay, "archive", "--format=tar", "HEAD")
        if rc != 0:
            raise OSError("git archive lỗi")
        with tarfile.open(fileobj=io.BytesIO(arc)) as t:
            _giai(t, tam)
        if diff:
            env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(tam.parent))
            rc, _, e = chay(["git", "apply", "--binary", str(d / "diff.patch")], cwd=tam, env=env)
            if rc != 0:
                raise OSError(f"áp diff.patch lỗi: {e.decode('utf-8', 'replace')[:200]}")
        with tarfile.open(d / "untracked.tar.gz") as t:
            _giai(t, tam)
        if not so_cay(cay, tam):
            raise OSError("bản dựng lại từ sao lưu lệch thư mục gốc")
    return goc


def sao_luu_thuong(a, thu: Path):
    """H16: gói nguyên thư mục không `.git`; đọc lại so sha256 từng tệp."""
    goc, d = thu_muc_sao_luu(a, thu.name)
    with tarfile.open(d / "thu_muc.tar.gz", "w:gz") as t:
        for p in tep_trong(thu):
            t.add(p, arcname=p.relative_to(thu).as_posix(), recursive=False)
    ghi_manifest(d)
    with tempfile.TemporaryDirectory(prefix="don-rac-doc-lai-") as tam:
        with tarfile.open(d / "thu_muc.tar.gz") as t:
            _giai(t, tam)
        if not so_cay(thu, Path(tam)):
            raise OSError("gói thư mục đọc lại lệch")
    return goc


def doi_ten_hay_go(kho, loai, p, dich):
    if loai == "worktree":
        rc, _, e = git(kho, "worktree", *(["move", p, dich] if dich is not None else ["remove", "--force", p]))
        if rc != 0:
            raise OSError(e.decode("utf-8", "replace").strip()[:200])
    elif dich is not None:
        os.rename(p, dich)
    else:
        go_clone(p)


def ten_cho(p: Path) -> Path:
    """Mốc lấy ngay trước lúc đổi tên từng mục, không phải đầu lượt."""
    return p.parent / f"{p.name}{DAU_CHO_XOA}{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{secrets.token_hex(4)}"


def tach_cho(ten: str, bay_gio: datetime):
    if DAU_CHO_XOA not in ten:
        return None
    goc_ten, _, duoi = ten.partition(DAU_CHO_XOA)
    m = None if goc_ten in ("", ".", "..") else RE_DUOI_CHO.match(duoi)
    if not m:
        return "hong", "", None
    try:
        luc = datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return "hong", "", None
    if luc > bay_gio:
        return "hong", "", None
    return ("cho" if bay_gio - luc < CHO_XOA else "du"), goc_ten, luc


def cay_git_dung(p: Path) -> bool:
    if not (p / ".git").exists():
        return False
    rc, o, _ = git(p, "rev-parse", "--show-toplevel")
    s = o.decode("utf-8", "replace").rstrip("\r\n")
    return rc == 0 and bool(s) and Path(s).resolve() == p


def lenh_may(a, bn):
    td = TienDo(a, can_lease=a.packet is not None)
    kho = Path(a.kho).resolve()
    if not dung_kho(kho, gitdir_cua(kho)):
        raise Dung(3, f"--kho {kho} không phải gốc của một kho git đọc được")
    nhanh_n = td.nhanh_packet(a.packet) if a.packet is not None else None
    sao_luu = Path(a.sao_luu).resolve()
    goc_clone = [Path(x).resolve() for x in (a.goc_clone or [kho / "work"])]
    wt = {}
    cur = None
    for dong in git_ra(kho, "worktree", "list", "--porcelain").splitlines():
        if dong.startswith("worktree "):
            cur = Path(dong[9:]).resolve()
            wt[cur] = None
        elif dong.startswith("branch ") and cur is not None:
            wt[cur] = dong[7:].removeprefix("refs/heads/")
    ung = [(p, "worktree") for p in wt if p != kho]
    for g in goc_clone:
        if g.is_dir():
            for p in sorted(g.iterdir()):
                if p.is_symlink():          # không bao giờ theo symlink ra ngoài gốc clone
                    bn.them("thu_muc", p, "giu", ma="D8.symlink")
                elif p.is_dir() and p.resolve() not in wt:
                    ung.append((p.resolve(), "clone" if (p / ".git").exists() else "thuong"))
    for p, _ in ung:
        if sao_luu == p or p in sao_luu.parents:
            raise Dung(2, f"--sao-luu nằm trong ứng viên {p}")
    bay_gio = datetime.strptime(bn.d["luc_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    giu = doc_giu(a)
    hong = []     # thư mục không đọc được: từ đó trở đi lượt này chỉ đổi tên, không xoá gì (wp1997)
    for p, loai in ung:
        cho = tach_cho(p.name, bay_gio)
        if cho is not None:
            kieu, goc_ten, luc = cho
            if kieu == "hong":
                bn.them("thu_muc", p, "khong_do_duoc", ma="D8.cho_xoa")
            elif kieu == "cho":
                bn.them("thu_muc", p, "giu", ma="D8.cho_xoa", ghi_chu=f"chờ tới {(luc + CHO_XOA).strftime('%Y-%m-%dT%H:%M:%SZ')}")
            elif hong:
                bn.them("thu_muc", p, "giu", ma="D8.doc_loi", ghi_chu="không xoá: lượt này có thư mục không đọc được")
            else:
                xu_ly_git(a, bn, td, p, loai, giu, nhanh_n, wt, kho, p.parent / goc_ten)
        elif loai == "thuong":
            if hong:
                bn.them("thu_muc", p, "giu", ma="D8.doc_loi", ghi_chu="không xoá: lượt này có thư mục không đọc được")
            else:
                xu_ly_thuong(a, bn, td, p, giu)
        else:
            try:
                xu_ly_git(a, bn, td, p, loai, giu, nhanh_n, wt, kho)
            except (Dung, OSError, UnicodeError) as ex:
                if a.packet is not None:
                    raise
                bn.them("thu_muc", p, "khong_do_duoc", ma="D8.doc_loi", ghi_chu=str(ex)[:300])
                hong.append(str(p))
    if hong:     # kho hỏng có thể đang dùng chung đối tượng với mục sắp xoá: đổi tên thì lùi lại được, xoá thì không (#2167)
        raise Dung(3, f"{len(hong)} thư mục không đọc được nên từ đó lượt này không xoá gì: {hong[:5]}; sửa hay chuyển đi rồi chạy lại")
    xu_ly_nhanh_cuc_bo(a, bn, td, kho, giu, wt, nhanh_n)
    xu_ly_sao_luu_cu(a, bn, sao_luu)


def _giu_theo_danh_sach(giu, p, ten_nhanh=(), shas=(), p_goc=None):
    if giu is None:
        return None
    if giu == "hong":
        return "khong_do_duoc"
    return "giu" if ({str(p)} | ({str(p_goc)} if p_goc is not None else set()) | set(ten_nhanh) | set(shas)) & giu else None


def ref_tin(ten):
    """Tên ref đầy đủ của các nhánh so khớp được. Byte không phải UTF-8 đọc ra U+FFFD nên hai tên khác nhau thành một: tên có U+FFFD
    không vào tập này, và mọi phép nhận chủ ở `xu_ly_git` chỉ so với tập này (wp2020)."""
    return {f"refs/heads/{t}" for t in ten if "\ufffd" not in t}


def xoa_chi_doc(tep):
    """Windows: xoá đúng tên `tep` dù nó chỉ đọc, qua handle của chính nó, KHÔNG đổi thuộc tính nào (tên khác của cùng nội dung giữ nguyên cờ).
    Liên kết thì xoá chính liên kết; thư mục và junction bị Windows từ chối. Tên thật của handle phải đúng là `tep`: thư mục cha vừa
    bị đổi thành liên kết ra nơi khác thì không xoá. Không xoá được thì ném lỗi (wp2056, wp2153)."""
    import ctypes
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes, k.CreateFileW.restype = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE], w.HANDLE
    k.SetFileInformationByHandle.argtypes, k.CloseHandle.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD], [w.HANDLE]
    k.GetFinalPathNameByHandleW.argtypes = [w.HANDLE, w.LPWSTR, w.DWORD, w.DWORD]
    tran = lambda x: os.path.normcase(re.sub(r"^\\\\\?\\(UNC(?=\\))?", lambda m: "\\" if m[1] else "", x))     # bỏ `\\?\` và `\\?\UNC`
    h = k.CreateFileW(tep, 0x10000, 7, None, 3, 0x200000, None)     # DELETE; chia sẻ đủ; OPEN_EXISTING; OPEN_REPARSE_POINT
    if h == w.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        that = ctypes.create_unicode_buffer(32768)
        if not 0 < k.GetFinalPathNameByHandleW(h, that, 32768, 0) < 32768 or tran(that.value) != tran(tep):
            raise OSError(f"tên thật của handle khác tên cần xoá: {that.value!r}")
        if not k.SetFileInformationByHandle(h, 21, ctypes.byref(w.DWORD(0x13)), 4):     # DispositionInfoEx: DELETE | POSIX | IGNORE_READONLY
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        k.CloseHandle(h)


def dem_tep(p):
    """Đếm tệp còn dưới `p`, không đi qua symlink hay junction (`0xA0000003`); `lstat` lỗi cũng không đi vào thư mục ấy (wp2100)."""
    n = 0
    for thu, ds, ts in os.walk(p):
        giu = []
        for d in ds:
            try:
                if getattr(os.lstat(os.path.join(thu, d)), "st_reparse_tag", 0) != 0xA0000003:
                    giu.append(d)
            except OSError:
                pass
        ds[:] = giu
        n += len(ts)
    return n


def go_clone(p):
    """Gỡ clone `p` đã qua D8; thay đổi chưa commit, nếu có, đã sao lưu và đọc lại. `rmtree` vốn định xoá đúng tên đang chặn và
    `xoa_chi_doc` không đổi thuộc tính nào nên không xét vị trí; giữ điều kiện dưới `p` vì bộ bọc ngoài kho đổi tên thư mục trước,
    lỗi nêu tên khác. Thử lại không quá số tệp còn lúc vướng lần đầu (wp2100)."""
    goc, da_thu, con = str(p) + os.sep, set(), None
    while True:
        try:
            return shutil.rmtree(p)
        except PermissionError as ex:
            tep = ex.filename
            if os.name != "nt" or not isinstance(tep, str) or not tep.startswith(goc) or tep in da_thu:
                raise
            try:     # mọi lỗi của bước phụ (đếm, nạp ctypes, xoá) trả lại lỗi quyền gốc: một clone lỗi không làm mất biên nhận cả lượt
                con = dem_tep(p) if con is None else con
                if len(da_thu) < con:
                    da_thu.add(tep)
                    xoa_chi_doc(tep)
                    continue
            except Exception as phu:
                raise ex from phu
            raise
        except Exception as ex:     # `rmtree` ném gì khác thì cũng chỉ là lỗi của riêng clone này (wp2153)
            raise ex if isinstance(ex, OSError) else OSError(f"{type(ex).__name__}: {ex}") from ex


def chot_them(td, p: Path, la_worktree: bool) -> None:
    """#2167: hỏi ở lượt xoá thật, sau khi MỌI chốt cũ đã cho xoá, trước khi sao lưu. Không đạt ⇒ DỪNG cả lượt, không giữ
    rồi đi tiếp: mục sau có thể phụ thuộc mục này đã bị xoá hay chưa. Lượt đổi tên (#2165) không hỏi: đổi tên không làm mất gì."""
    if not dung_kho(p, gitdir_cua(p)):
        raise Dung(3, f"{p}: git không đọc đúng kho của thư mục này (`.git` hỏng); sửa hoặc chuyển nó đi rồi chạy lại")
    rieng = ["refs/worktree/", "refs/bisect/", "refs/rewritten/"] if la_worktree else ["refs"]
    may_chu = set(git_ra(td.g, "for-each-ref", "--format=%(objectname)", "refs/heads/", "refs/tags/").split())
    for dong in git_ra(p, "for-each-ref", "--format=%(objecttype) %(objectname)", *rieng).splitlines():
        kieu, sha = dong.split()
        if sha not in may_chu and (kieu != "commit" or la_worktree and git(td.g, "rev-list", "--count", sha, "--not", "--branches", "--tags")[1].strip() != b"0"):
            raise Dung(3, f"{p}: {kieu} {sha} chỉ có ở máy; đẩy nó lên máy chủ, xoá ref của nó, hay chuyển thư mục đi rồi chạy lại")


def xu_ly_git(a, bn, td, p, loai, giu, nhanh_n, wt, kho, p_goc=None):
    if p_goc is not None and not cay_git_dung(p):
        bn.them("thu_muc", p, "khong_do_duoc", ma="D8.cho_xoa")
        return
    head = git_ra(p, "rev-parse", "HEAD").strip()
    nhanh_cb = git_ra(p, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads").split("\n")[:-1]     # không cắt khoảng trắng: tên nhánh chứa được U+00A0
    if nhanh_n is not None:
        cua_n = ref_tin(nhanh_n)
        rc, o, _ = git(p, "symbolic-ref", "-q", "HEAD")             # chủ của thư mục là nhánh đang checkout, không phải ref dùng chung
        if rc not in (0, 1):                                         # rc 1: HEAD rời; mã khác: git lỗi
            raise Dung(3, f"{p}: không đọc được HEAD (git rc={rc})")
        dang = {o.decode("utf-8", "replace").removesuffix("\n")} if rc == 0 else {f"refs/heads/{t}" for t, s in td.nhanh.items() if s == head}
        cua = bool(dang) and dang <= cua_n
        if not cua:
            return
    if "/.claude/worktrees/" in p.as_posix() + "/":
        bn.them("thu_muc", p, "giu", head, "D8.app")
        return
    kq = _giu_theo_danh_sach(giu, p, nhanh_cb + ([wt[p]] if wt.get(p) else []), [head], p_goc)
    if kq:
        bn.them("thu_muc", p, kq, head, "D8.giu")
        return
    if loai == "clone" and sum(x.startswith("worktree ") for x in git_ra(p, "worktree", "list", "--porcelain").split("\n")) > 1:
        bn.them("thu_muc", p, "giu", head, "D8.worktree")   # .git của clone giữ index và HEAD của worktree liên kết
        return
    if nhanh_n is not None and loai == "clone" and {f"refs/heads/{t}" for t in nhanh_cb} - cua_n - ref_tin({td.mac_dinh}):
        bn.them("thu_muc", p, "giu", head, "D8.nhieu_packet")
        return
    if not neo_may_chu(td, p, loai == "worktree", wt.get(p)):
        bn.them("thu_muc", p, "giu", head, "D8.neo")
        return
    if con_moi(p):
        bn.them("thu_muc", p, "giu", head, "D8.tuoi")
        return
    ds = chua_theo_doi(p)
    if tong_kich_thuoc(p, ds) > TRAN_CHUA_THEO_DOI:
        bn.them("thu_muc", p, "chuyen_lich" if a.ap_dung else "giu", head, "D8.lon")
        return
    ban = git_ra(p, "--no-optional-locks", "status", "--porcelain", "--untracked-files=all", "--ignored").strip()
    if p_goc is not None:
        chot_them(td, p, loai == "worktree")
    ban = bool(ban) and p_goc is not None     # lượt đổi tên còn nguyên mọi thứ: chỉ sao lưu ngay trước khi xoá thật
    ma_lam = "D8.doi_ten" if p_goc is None else None
    if not a.ap_dung:
        bn.them("thu_muc", p, "se_lam", head, ma_lam, ghi_chu="đổi tên chờ xoá" if p_goc is None else "sao lưu chưa thử" if ban else "")
        return
    ban_va = None
    dich = ten_cho(p) if p_goc is None else None
    try:
        if ban:
            ban_va = sao_luu_git(a, p)
        if dich is not None and os.path.lexists(dich):
            raise FileExistsError(f"đích đã tồn tại: {dich}")
        doi_ten_hay_go(kho, loai, p, dich)
    except OSError as ex:
        bn.them("thu_muc", p, "loi", head, ma_lam, ban_va=ban_va, ghi_chu=str(ex)[:300])
        return
    bn.them("thu_muc", p, "da_lam", head, ma_lam, ban_va=ban_va, ghi_chu=f"đổi tên thành {dich.name}" if dich else "")


def xu_ly_thuong(a, bn, td, p, giu):
    dau = p / ".don-rac.json"
    try:
        d = json.loads(dau.read_text(encoding="utf-8"))
        ok = isinstance(d, dict) and set(d) == {"packet_issue"} and type(d["packet_issue"]) is int
    except (OSError, ValueError):
        ok = False
    if not ok:
        bn.them("thu_muc", p, "khong_do_duoc" if dau.exists() else "giu", ma="D8.dau")
        return
    if a.packet is not None and d["packet_issue"] != a.packet:
        return
    try:
        dong = (gh(f"repos/{a.repo}/issues/{d['packet_issue']}") or {}).get("state") == "closed"
    except Dung:
        bn.them("thu_muc", p, "khong_do_duoc", ma="D8.dau", ghi_chu="không đọc được trạng thái Issue")
        return
    if not dong:
        bn.them("thu_muc", p, "giu", ma="D8.dau", ghi_chu="Issue chưa đóng")
        return
    kq = _giu_theo_danh_sach(giu, p)
    if kq:
        bn.them("thu_muc", p, kq, ma="D8.giu")
        return
    if con_moi(p):
        bn.them("thu_muc", p, "giu", ma="D8.tuoi")
        return
    if sum(x.lstat().st_size for x in tep_trong(p)) > TRAN_CHUA_THEO_DOI:
        bn.them("thu_muc", p, "chuyen_lich" if a.ap_dung else "giu", ma="D8.lon")
        return
    if not a.ap_dung:
        bn.them("thu_muc", p, "se_lam", ghi_chu="sao lưu chưa thử")
        return
    ban_va = None
    try:
        ban_va = sao_luu_thuong(a, p)
        shutil.rmtree(p)
    except OSError as ex:
        bn.them("thu_muc", p, "loi", ban_va=ban_va, ghi_chu=str(ex)[:300])
        return
    bn.them("thu_muc", p, "da_lam", ban_va=ban_va)


def xu_ly_nhanh_cuc_bo(a, bn, td, kho, giu, wt, nhanh_n):
    """H15: nhánh cục bộ nằm trọn trong origin/<mặc định>, không gắn worktree, không trong danh sách giữ."""
    gan = {v for v in wt.values() if v}
    out = git_ra(kho, "for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads")
    for dong in out.splitlines():
        ten, sha = dong.rsplit(" ", 1)
        if ten in gan or ten == td.mac_dinh or (nhanh_n is not None and ten not in nhanh_n):
            continue
        if _giu_theo_danh_sach(giu, Path("/\0"), [ten], [sha]):
            continue
        rc, o, _ = git(kho, "rev-list", "--count", f"origin/{td.mac_dinh}..{sha}")
        if rc != 0 or o.decode().strip() != "0":
            continue
        rc, o, _ = git(td.g, "rev-list", "--count", f"refs/heads/{td.mac_dinh}..{sha}")     # origin/* cục bộ có thể sai: hỏi cả gương (#2167)
        if rc != 0 or o.decode().strip() != "0":
            raise Dung(3, f"nhánh cục bộ {ten} ({sha}) nằm trong origin/{td.mac_dinh} của {kho} nhưng không nằm trong {td.mac_dinh} của máy chủ; kiểm origin/{td.mac_dinh} rồi chạy lại")
        if not a.ap_dung:
            bn.them("nhanh_cuc_bo", ten, "se_lam", sha)
            continue
        rc, _, e = git(kho, "update-ref", "-d", f"refs/heads/{ten}", sha)
        bn.them("nhanh_cuc_bo", ten, "da_lam" if rc == 0 else "loi", sha, ghi_chu="" if rc == 0 else e.decode()[:200])
    if a.ap_dung:
        # worktree đang chờ mà mất `.git` (hay bị dời tay) thì prune sẽ xoá index, reflog và ref riêng của nó
        con = [Path(d[9:]) for d in git_ra(kho, "worktree", "list", "--porcelain").splitlines() if d.startswith("worktree ")]
        if not any(DAU_CHO_XOA in p.name and not (p / ".git").exists() for p in con):
            git(kho, "worktree", "prune")


def xu_ly_sao_luu_cu(a, bn, sao_luu: Path):
    """H17: chỉ thư mục tên đúng dạng, có manifest.json, cũ hơn 90 ngày theo tên."""
    if not sao_luu.is_dir():
        return
    bay_gio = datetime.now(timezone.utc)
    for p in sorted(sao_luu.iterdir()):
        m = RE_SAO_LUU.match(p.name)
        if not (m and p.is_dir() and any(p.glob("*/manifest.json"))):
            continue
        luc = datetime.strptime(m.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        if bay_gio - luc <= GIU_SAO_LUU:
            continue
        if not a.ap_dung:
            bn.them("sao_luu_cu", p, "se_lam")
            continue
        try:
            shutil.rmtree(p)
            bn.them("sao_luu_cu", p, "da_lam")
        except OSError as ex:
            bn.them("sao_luu_cu", p, "loi", ghi_chu=str(ex)[:200])


# ---------------------------------------------------------------- CLI

def phan_tich(argv):
    ap = argparse.ArgumentParser(prog="don_rac.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="lenh", required=True)
    for ten in ("nhanh", "pr", "may"):
        p = sub.add_parser(ten)
        p.add_argument("--repo", required=True, help="owner/name trên GitHub")
        p.add_argument("--remote", required=True, help="URL hay đường dẫn remote git")
        p.add_argument("--guong", required=True, help="thư mục kho gương bare do công cụ quản lý")
        p.add_argument("--bien-nhan", help="tệp JSON biên nhận (mặc định: stdout)")
        p.add_argument("--ap-dung", action="store_true", help="làm thật; thiếu cờ này là chạy khô")
        p.add_argument("--packet", type=int)
        p.add_argument("--ban-ghi-m8", help="URL comment bản ghi M8 (bắt buộc khi có --packet)")
        p.add_argument("--nhanh", action="append", default=[], metavar="TEN@SHA40", help="nhánh của packet kèm SHA đầu nhánh; lặp được")
        if ten == "nhanh":
            p.add_argument("--dot", type=int, choices=(1, 2))
            p.add_argument("--nha-lease", help="SHA40 commit nhả lease (bắt buộc ở đợt 2)")
            p.add_argument("--toi-da", type=int, help="lịch làm thật: tối đa N nhánh xoá mỗi lượt, cũ nhất trước (H4)")
        if ten == "pr":
            p.add_argument("--land-pr", type=int)
        if ten == "may":
            p.add_argument("--kho", required=True)
            p.add_argument("--goc-clone", action="append")
            p.add_argument("--sao-luu", required=True)
            p.add_argument("--giu")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        if e.code in (0, None):
            raise
        raise Dung(2, "đối số sai") from None
    if Path(a.remote).exists():
        a.remote = str(Path(a.remote).resolve())
    if a.lenh == "nhanh" and (a.packet is None) != (a.dot is None):
        raise Dung(2, "--packet và --dot phải đi cùng nhau (lịch: không có cả hai)")
    if getattr(a, "toi_da", None) is not None and (a.packet is not None or a.toi_da < 1):
        raise Dung(2, "--toi-da chỉ cho lịch (không --packet) và phải ≥ 1")
    if a.lenh == "pr" and (a.packet is None) != (a.land_pr is None):
        raise Dung(2, "--packet và --land-pr phải đi cùng nhau")
    if a.packet is not None and not (a.ban_ghi_m8 and RE_M8.match(a.ban_ghi_m8)):
        raise Dung(2, "--packet đòi --ban-ghi-m8 là URL comment trên Issue")
    if a.packet is None and a.ban_ghi_m8:
        raise Dung(2, "--ban-ghi-m8 chỉ đi với --packet")
    neu = [x.rpartition("@")[::2] for x in a.nhanh]
    a.nhanh = dict(neu)
    if neu and (a.packet is None or len(a.nhanh) != len(neu) or not all(t and RE_SHA40.match(s) for t, s in neu)):
        raise Dung(2, "--nhanh đòi --packet, dạng <tên>@<SHA40>, mỗi nhánh một lần")
    nha = getattr(a, "nha_lease", None)
    if getattr(a, "dot", None) == 2 and not (nha and RE_SHA40.match(nha)):
        raise Dung(2, "--dot 2 đòi --nha-lease SHA40")
    if getattr(a, "dot", None) != 2 and nha:
        raise Dung(2, "--nha-lease chỉ đi với --dot 2")
    return a


def main(argv=None) -> int:
    _utf8()
    try:
        a = phan_tich(sys.argv[1:] if argv is None else argv)
    except Dung as e:
        print(f"DỪNG [{e.ma}]: {e.ly_do}", file=sys.stderr)
        return e.ma
    bn = BienNhan(a)
    try:
        kiem_moi_truong()
        {"nhanh": lenh_nhanh, "pr": lenh_pr, "may": lenh_may}[a.lenh](a, bn)
    except Exception as e:
        dung = isinstance(e, Dung)
        if a.lenh != "may" and not dung:
            raise
        ma, ly_do = (e.ma, e.ly_do) if dung else (3, f"{type(e).__name__}: {e}")
        if a.lenh == "may" and bn.d["muc"]:     # lượt dừng giữa chừng có thể đã đổi tên hay xoá: để lại dấu trước, stderr có thể hỏng (wp1997)
            bn.d["dung"] = {"ma": ma, "ly_do": ly_do}
            ghi_bien_nhan(a, bn)
        if not dung:
            traceback.print_exc()
        print(f"DỪNG [{ma}]: {ly_do}", file=sys.stderr)
        return ma
    ghi_bien_nhan(a, bn)
    return 4 if bn.co_loi() else 0


def ghi_bien_nhan(a, bn):
    ra = json.dumps(bn.d, ensure_ascii=False, indent=1) + "\n"
    if a.bien_nhan:
        Path(a.bien_nhan).write_text(ra, encoding="utf-8")
    else:
        sys.stdout.write(ra)
        sys.stdout.flush()


if __name__ == "__main__":
    raise SystemExit(main())

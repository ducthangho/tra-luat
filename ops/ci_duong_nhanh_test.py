#!/usr/bin/env python3
"""Phản chứng cho `ops/ci_duong_nhanh.py` và cho các `if:` đường nhanh trong `.github/workflows/ci.yml`.

Packet #674 `CI-DUONG-NHANH-HO-SO` (đặc tả r2). Bốn tầng, mỗi tầng có ĐỘT BIẾN riêng chạy trên BẢN SAO TẠM. Danh sách và
số lượng ca/đột biến KHÔNG ghi ở đây (đã trôi hai lượt liền): nguồn duy nhất là `CA`, `DOT_BIEN` và dòng `CA:`/`DOT BIEN:` in ra.
  · ca `t*`: hành vi bộ phân loại và bước kiểm rẻ (đồ giả cho ca thuần + KHO GIT THẬT cho ca cần ngữ nghĩa git);
  · ca `y*`: cấu trúc `ci.yml`, canh `if:` cấp job của `gate-ops` và `if:` cấp bước sau G5. "Duy nhất" chỉ ĐO tới hai cổng
    dưới đây (đọc mã, chưa chạy đột biến trên mọi bộ đọc `ci.yml`). Nợ có tên
    `ci-if-cap-job-gate-ops-va-buoc-sau-g5-khong-co-cong-canh` (Q6-i chủ kho): `JOB_G5` của `ci_dang_ky_test.py` KHÔNG chứa
    `gate-ops` (đo lại sau khi #668 land: thêm `gate-cong-cu`, `gate-cong-cu-gop`, vẫn không có `gate-ops`), và
    `cong_cu_test.t6` chỉ soi các bước TRƯỚC G5;
  · ca `k*`: nối vào sổ test sống (mục `DA_NOI` và lời gọi thật trong `run:`);
  · ca khai `@ca_tu_kiem`: tự kiểm của chính bộ test (harness, phân hoạch, docstring, cây dưới đo). Nhóm KHAI tại chỗ,
    không suy từ tiền tố; `t96` đối chiếu với dấu hiệu AST độc lập, và dòng `KIEM KE:` in số từng nhóm.

CÁCH ĐO ĐỘT BIẾN — bài học CLAUDE.md "đột biến bị giết không phải bị giết ĐÚNG LÝ DO":
  · Ca đích chỉ báo ĐỎ bằng `TinHieuChotCa` (con của AssertionError) do CHÍNH `bang()` ném. Lỗi vô can trong mã
    bị đột biến (TypeError, KeyError, ...) đi ra dưới TÊN THẬT ⇒ tiến trình con thoát rc=4 ⇒ `TIN_DUNG_GIA`, không
    tính là giết. Ca KHÔNG được có `except Exception: raise TinHieuChotCa` (ca t99 quét AST canh điều đó).
  · Mỗi đột biến: neo `count == 1` (không thì lỗi hạ tầng), kiểm bản đột biến KHÁC bản gốc, chạy trên tệp tạm với
    tên riêng, bytecode tắt; ca đích còn phải XANH trên bản gốc (chứng minh lượt giết là do đột biến).
  · Đột biến cũng áp cho CHÍNH tệp test (`--nguon-test`): helper fixture (cô lập actor...) có đột biến riêng; và cho BẢN
    SAO `ops/lease_publish.py` trong cây tạm, chỉ để đo phạm vi bia mộ mà docstring D2 khai (`t21b`).
  · Phân hạng có phần tự kiểm (`tu_kiem_phan_hang`, dữ liệu ở `MAU_RC` và `TU_KIEM_DOT_BIEN`; dòng `TU KIEM PHAN HANG:` in số
    lượng ĐẾM TỪ HAI HẰNG SỐ ấy): rc=3 đúng tên ⇒ GIẾT; rc=3 sai tên ⇒ TÍN DỤNG GIẢ; rc=4 ⇒ TÍN DỤNG GIẢ; rc=0 ⇒ SỐNG SÓT;
    rc=-9 ⇒ HỎNG; đột biến KeyError vô can ⇒ TÍN DỤNG GIẢ; chỉ thêm chú thích ⇒ SỐNG SÓT; nới allowlist ⇒ GIẾT. "Sai tên ca"
    chỉ được kiểm bằng mẫu rc, chưa có đột biến thật. Không có bằng chứng dương (tập ca đích rỗng/lạ) thì KHÔNG BAO GIỜ GIẾT (`t97`).

Ra: `CA: N/N dat` · `DOT BIEN: M/M bi giet` · `TONG: DAT`. Thoát 0 chỉ khi N>0, mọi ca đạt, M>0, mọi đột biến bị giết
ĐÚNG LÝ DO, mọi ca tự kiểm đạt — `rc=0` một mình không phải bằng chứng.
"""
from __future__ import annotations

import ast
import concurrent.futures
import contextlib
import errno
import importlib.util
import io
import json
import os
import platform
import re
import shlex
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import types
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import yaml  # noqa: E402  (PyYAML đã được cài ở vùng setup của job gate-ops)

for _luong in (sys.stdout, sys.stderr):
    if hasattr(_luong, "reconfigure"):
        _luong.reconfigure(encoding="utf-8", errors="backslashreplace")

HERE = Path(__file__).resolve().parent
ROOT_THAT = HERE.parent
# Cây dưới đo: mặc định là kho thật; tiến trình con của một đột biến trỏ vào bản sao tạm qua biến này.
CAY = Path(os.environ.get("CI_DUONG_NHANH_CAY") or ROOT_THAT)
GOC_A, GOC_B = "a" * 40, "b" * 40
FAST = "needs.chuan-bi.outputs.che_do != 'duong_nhanh'"
NHANH = "needs.chuan-bi.outputs.che_do == 'duong_nhanh'"
DUOI_LOG = "vi diff chi gom ops/{land,leases,reviews,specs}/**"
BAT_BUOC = ("gate", "gate-ops", "gate-packet-loop")
N_MANH_PACKET_LOOP, DUONG_MANH = 16, ".claude/dev/packet_loop_test_manh.py"   # wp1343: LUAT cua bo test, khong doc tu ci.yml
# wp1113 (dac ta CI-LAN-LUU-TRU r1, A7): LUAT la danh sach CHO PHEP, khong phai danh sach bo. Trong sau job duoi, buoc NGOAI
# tap nay (va ngoai cac buoc chi chay o duong nhanh) phai mang `if:` co ve FAST noi `&&` o muc ngoai cung. Buoc moi them vao
# sau job ay mac dinh bi bo o duong nhanh. Tieu chi: bo khi moi kiem tra du lieu duoi bon tien to ho so da co buoc con chay dam nhiem
# (bang `UY_NHIEM` ben duoi); `eol-policy survey`, `doc-claims-check strict` va `bien-nhan v2 selftest` kiem DU LIEU cay, nen o lai.
JOB_LAN_LUU_TRU = ("gate", "gate-ops", "gate-registry", "gate-nhanh-manh", "gate-nhanh-gop")
TAP_CHO_PHEP = frozenset({
    "Force LF checkout (hash parity với manifest)", "actions/checkout@v4", "actions/setup-python@v5",
    "cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)",
    "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)", "bien-nhan v2 selftest",
    "eol-policy survey", "doc-claims-check strict", "NGHI - in nhom selftest duoc nghi"})
DA_NOI_MUC = "ops/ci_duong_nhanh_test.py"
# LUAT cua bo test (khong doc lai tu ma duoi do): ba ca du lieu ma `kiem-re` phai chay that.
CA_DU_LIEU_CHUAN = ("t23_MOI_lease_THAT_trong_kho_phai_QUA", "t26_moi_bien_nhan_review_phai_khop_BAM_tep_no_tro_toi",
                    "t27_canh_bao_trong_bien_nhan_phai_duoc_NANG_len_muc_luc")
DONG_GOI_TEST = "python ops/ci_duong_nhanh_test.py"


class TinHieuChotCa(AssertionError):
    """Chỉ `bang()` ném lớp này. Mã triển khai và lỗi vô can KHÔNG ném được nó ⇒ phân biệt được giết thật/giả."""


class KhongCoFixture(RuntimeError):
    """Rieng cho viec khong chon duoc fixture lease sach; ca chi bat DUNG lop nay de doi thanh tin hieu."""


class SuDoGia(Exception):
    """Ngoại lệ do CHÍNH ca dựng để đồ giả ném ra; ca chỉ bắt đúng lớp này (không bắt Exception trần)."""


def bang(dieu_kien, thong_diep):
    if not dieu_kien:
        raise TinHieuChotCa(thong_diep)


CA: dict = {}
TU_KIEM_KHAI: set = set()   # nhom KHAI TUONG MINH tai cho dinh nghia (luot 5: phan nhom theo TIEN TO da xep t96 vao "hanh vi")


def ca(f):
    CA[f.__name__] = f
    return f


def ca_tu_kiem(f):
    """Ca tu kiem CUA CHINH bo test (harness, phan hoach, docstring...). t96 doi chieu voi dau hieu AST doc lap."""
    TU_KIEM_KHAI.add(f.__name__)
    return ca(f)


# Dau hieu DOC LAP cua ca tu kiem (t96): than ca cham MOT trong cac ten noi tang nay cua chinh bo test.
DAU_HIEU_TU_KIEM = frozenset({"CA", "DOT_BIEN", "TU_KIEM_KHAI", "phan_hoach_ca", "dong_kiem_ke", "chay_mot_dot_bien",
                              "chay_tap_dot_bien", "phan_hang", "loi_cay_duoi_do", "__doc__",
                              "ci_duong_nhanh_test.py"})


def nap_module():
    spec = importlib.util.spec_from_file_location("ci_duong_nhanh_duoi_test", CAY / "ops" / "ci_duong_nhanh.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class KQ:
    def __init__(self, rc=0, out=b""):
        self.returncode, self.stdout, self.stderr = rc, out, b""


def nul(*duong):
    return b"".join(x.encode("utf-8", "surrogateescape") + b"\0" for x in duong)


CAY_GIA = "c" * 40
HOP_GIA = "e" * 40   # `github.sha` gia (merge ref)


def bo_attr_source(argv):
    """argv khong co `--attr-source=...` ngay sau `git` — de dinh tuyen do gia doc lap voi chot thuoc tinh (t20u do rieng)."""
    argv = list(argv)
    return argv[:1] + argv[2:] if len(argv) > 1 and str(argv[1]).startswith("--attr-source=") else argv


def _tra_gia(gia_tri):
    """Mot gia tri do gia: ngoai le => nem; (rc, out) => dung nhu vay; bytes => rc=0 neu khac rong, rc=1 neu rong."""
    if isinstance(gia_tri, BaseException):
        raise gia_tri
    if isinstance(gia_tri, tuple):
        return KQ(*gia_tri)
    return KQ(0 if gia_tri else 1, gia_tri or b"")


def _raw_tu_ten(kq):
    """`git diff --raw -z` gia dung tu dau ra `--name-only -z`: moi ten mot ban ghi `A` 000000 -> 100644 (tep thuong MOI;
    wp1113: `M` tren `ops/specs/**` nay ve DAY_DU, nen do gia mac dinh la THEM tep)."""
    ra = kq.stdout if isinstance(kq.stdout, (bytes, bytearray)) else b""
    if kq.returncode != 0 or (ra and not ra.endswith(b"\0")):
        return kq
    return KQ(0, b"".join(b":000000 100644 " + b"0" * 40 + b" " + b"1" * 40 + b" A\0" + x + b"\0" for x in ra.split(b"\0") if x))


def raw_ghi(*ban_ghi):
    """Dau ra `--raw -z` gia: moi phan tu (mode_moi, trang_thai, duong)."""
    return b"".join(f":100644 {mode} {'0' * 40} {'1' * 40} {tt}".encode() + b"\0" + d.encode() + b"\0" for mode, tt, d in ban_ghi)


def chay_gia(out=b"", rc=0, nem=None, log=None, merge_base=(GOC_A + "\n").encode(),
             merge_tree=(CAY_GIA + "\n").encode(), diff_cay=(0, b""), merge_ref=(0, b""), raw=None,
             trich=(1, b"")):
    """Do gia git. `--raw` (kiem_mode_git) mac dinh DUNG tu cung nguon `--name-only` cua cap do (tep thuong); `raw` = {"ba_cham" |
    "cay" | "hop": gia tri} ghi de rieng tung cap. `merge-base --all`, `merge-tree`, `diff goc -> cay merge` va `diff goc -> merge ref` (`HOP_GIA`) co gia tri
    RIENG, doc lap voi `out`/`rc`/`nem` cua ba cham (mac dinh: MOT base, merge sach, merge va merge ref khong doi them gi) —
    de moi chot cua ba cham van co rang rieng thay vi bi chot cua `doc_diff_merge` che. `log` ghi argv NGUYEN VAN."""
    def chay(argv, **kw):
        if log is not None:
            log.append(list(argv))
        a = bo_attr_source(argv)
        if a[:3] == ["git", "rev-list", "--parents"]:   # merge ref hai cha: cha mot = goc su kien, cha hai = dau
            return KQ(0, f"{HOP_GIA} {GOC_A} {GOC_B}\n".encode())
        if a[:3] == ["git", "merge-base", "--is-ancestor"]:
            return KQ(0, b"")
        if a[:3] == ["git", "merge-base", "--all"]:
            return _tra_gia(merge_base)
        if a[:3] == ["git", "merge-tree", "--write-tree"]:
            return _tra_gia(merge_tree)
        if a[:3] == ["git", "diff", "--raw"]:
            khoa = "hop" if a[-1] == HOP_GIA else "cay" if a[-1] == CAY_GIA else "ba_cham"
            if raw and khoa in raw:
                return _tra_gia(raw[khoa])
            if khoa == "ba_cham":
                if nem is not None:
                    raise nem
                return _raw_tu_ten(KQ(rc, out))
            return _raw_tu_ten(_tra_gia(merge_ref if khoa == "hop" else diff_cay))
        if a[:4] == ["git", "diff", "--no-renames", "--name-only"]:
            return _tra_gia(merge_ref if a[-1] == HOP_GIA else diff_cay)
        if a[:2] == ["git", "grep"]:   # wp1113 DO6: tai lieu co trich tep bi xoa khong (mac dinh: khong, rc=1)
            return _tra_gia(trich)
        if nem is not None:
            raise nem
        return KQ(rc, out)
    return chay


def env_pr(su_kien="pull_request", goc=GOC_A, dau=GOC_B, **them):
    e = {"CI_DUONG_NHANH_SU_KIEN": su_kien, "CI_DUONG_NHANH_GOC": goc, "CI_DUONG_NHANH_DAU": dau,
         "CI_DUONG_NHANH_MERGE": HOP_GIA}
    if su_kien == "pull_request":
        e.update(CI_DUONG_NHANH_NHANH_DICH="master", CI_DUONG_NHANH_NHANH_MAC_DINH="master")
    e.update(them)
    return e


def phan_loai_gia(m, duong, **kw):
    return m.phan_loai(env_pr(), chay_gia(nul(*duong), **kw))


# ---------------------------------------------------------------- tầng 1: hành vi bộ phân loại (đồ giả)
@ca
def t01_toan_ho_so_duong_nhanh():
    m = nap_module()
    for tep in ("ops/land/x.yaml", "ops/leases/y.yaml", "ops/reviews/z/verdict.md", "ops/specs/S.md"):
        che_do, ly_do = phan_loai_gia(m, [tep])
        bang(che_do == "duong_nhanh", f"{tep} phai la duong nhanh, duoc {che_do!r}: {ly_do}")
    che_do, _ = phan_loai_gia(m, ["ops/land/a.yaml", "ops/leases/b.yaml", "ops/reviews/c.md", "ops/specs/d.md"])
    bang(che_do == "duong_nhanh", "bon tien to ho so cung mot PR phai la duong nhanh")


@ca
def t02_co_tep_ma_day_du():
    m = nap_module()
    for ngoai in ("scripts/tl.py", "SKILL.md", "ops/cong_cu.py", "references/API_CONTRACT.md"):
        che_do, ly_do = phan_loai_gia(m, ["ops/leases/y.yaml", ngoai])
        bang(che_do == "day_du", f"lease + {ngoai} phai la day_du, duoc {che_do!r}")
        bang(ngoai in ly_do, f"ly do phai nen ten tep ngoai allowlist: {ly_do!r}")


@ca
def t03_push_va_dispatch_khong_goi_git():
    m = nap_module()
    # wp1113: push va workflow_dispatch NAY duoc phan loai (ca rieng t03b/t03c); con lai van khong goi git.
    for su_kien in ("", "schedule", "PULL_REQUEST", "pull_request_target", "PUSH", "workflow_run"):
        log = []
        che_do, ly_do = m.phan_loai(env_pr(su_kien), chay_gia(nul("ops/land/x.yaml"), log=log))
        bang(che_do == "day_du", f"su_kien={su_kien!r} phai la day_du, duoc {che_do!r}")
        bang(not log, f"su_kien={su_kien!r} khong duoc goi git: {log}")
        bang("khong phan loai" in ly_do and f"su_kien={su_kien!r}" in ly_do, f"ly do phai noi khong phan loai su kien nay: {ly_do!r}")
        # dau == merge ref: cap hop le theo `kiem_cap_khong_pr`, nen chi chot su kien cua `doc_diff` chan duoc loi goi git.
        bang(m.doc_diff(env_pr(su_kien, dau=HOP_GIA), chay_gia(nul("ops/land/x.yaml"), log=log)) is None and not log,
             f"doc_diff cho su_kien={su_kien!r} phai la None va khong goi git")
    log = []
    bang(m.phan_loai({}, chay_gia(log=log))[0] == "day_du" and not log, "moi truong rong phai la day_du, khong git")


@ca
def t05_thieu_hoac_hong_sha_day_du():
    m = nap_module()
    tot = nul("ops/land/x.yaml")
    hong = {
        "thieu goc": env_pr(goc=""), "thieu dau": env_pr(dau=""),
        "goc toan 0": env_pr(goc="0" * 40), "dau toan 0": env_pr(dau="0" * 40),
        "goc ngan": env_pr(goc="abc1234"), "dau 41 ky tu": env_pr(dau="b" * 41),
        "goc chu hoa": env_pr(goc="A" * 40), "dau co khoang trang": env_pr(dau=" " + "b" * 39),
        "goc khong phai hex": env_pr(goc="g" * 40), "vang bien": {"CI_DUONG_NHANH_SU_KIEN": "pull_request"},
        # cross-review luot 9: merge ref (`github.sha`) BAT BUOC — vang/hong thi KHONG DO DUOC, khong lui ve mo phong
        "thieu merge ref": env_pr(CI_DUONG_NHANH_MERGE=""), "merge ref toan 0": env_pr(CI_DUONG_NHANH_MERGE="0" * 40),
        "merge ref chu hoa": env_pr(CI_DUONG_NHANH_MERGE="E" * 40), "merge ref ngan": env_pr(CI_DUONG_NHANH_MERGE="e" * 7),
        "merge ref lac dang": env_pr(CI_DUONG_NHANH_MERGE="xyz"),
        "vang bien merge ref": {k: v for k, v in env_pr().items() if k != "CI_DUONG_NHANH_MERGE"},
    }
    for ten, env in hong.items():
        log = []
        che_do, _ = m.phan_loai(env, chay_gia(tot, log=log))
        bang(che_do == "day_du", f"{ten}: phai la day_du (fail-close), duoc {che_do!r}")
        bang(not log, f"{ten}: SHA hong thi khong duoc goi git: {log}")
        bang(m.doc_diff(env, chay_gia(tot, log=log)) is None and not log, f"{ten}: doc_diff phai la None va khong goi git: {log}")
    bang(m.phan_loai_tu_diff(None)[0] == "day_du", "diff khong do duoc phai la day_du")


@ca
def t06_git_loi_hoac_dau_ra_hong_day_du():
    m = nap_module()
    ho_so = nul("ops/land/x.yaml")
    cac = {
        "rc 128 kem dau ra sach": chay_gia(ho_so, rc=128),
        "rc 1": chay_gia(ho_so, rc=1),
        "dau ra cut (thieu NUL cuoi)": chay_gia(b"ops/land/x.yaml"),
        "dau ra khong phai bytes": chay_gia("ops/land/x.yaml\0"),
        "dau ra None": chay_gia(None),
    }
    for ten, chay in cac.items():
        try:
            che_do, _ = m.phan_loai(env_pr(), chay)
        except (TypeError, ValueError, AttributeError) as e:
            # Dau ra lac kieu la CHINH lop loi ma phan_loai phai tu xu ly (fail-close), khong duoc de no ra ngoai.
            raise TinHieuChotCa(f"{ten}: phan_loai ne {type(e).__name__} thay vi fail-close ve day_du: {e}") from e
        bang(che_do == "day_du", f"{ten}: phai la day_du (fail-close), duoc {che_do!r}")
        # wp1113: lop `--raw` cua bo phan loai cung fail-close, nen do THANG `doc_diff` de chot cua no khong bi che.
        bang(m.doc_diff(env_pr(), chay) is None, f"{ten}: doc_diff phai la None (KHONG DO DUOC)")
    try:
        che_do, _ = m.phan_loai(env_pr(), chay_gia(nem=SuDoGia("git no")))
    except SuDoGia as e:
        raise TinHieuChotCa(f"git nem ngoai le ma phan loai KHONG bat: {e}") from e
    bang(che_do == "day_du", f"git nem ngoai le: phai la day_du, duoc {che_do!r}")


@ca
def t07_diff_rong_duong_nhanh_co_dong_log_rieng():
    m = nap_module()
    che_do, ly_do = m.phan_loai(env_pr(), chay_gia(b""))
    bang(che_do == "duong_nhanh", f"diff rong (Q3) phai la duong nhanh, duoc {che_do!r}")
    bang("RONG" in ly_do, f"diff rong phai co dong log rieng phan biet: {ly_do!r}")
    _, ly_khac = phan_loai_gia(m, ["ops/land/x.yaml"])
    bang("RONG" not in ly_khac, "dong log cua diff khong rong khong duoc mang chu RONG")


@ca
def t08_doi_workflow_hoac_bo_phan_loai_day_du():
    m = nap_module()
    for ngoai in (".github/workflows/ci.yml", ".github/workflows/x.yml", "ops/ci_duong_nhanh.py",
                  "ops/ci_duong_nhanh_test.py", ".claude/dev/ci_dang_ky_test.py"):
        for tap in ([ngoai], ["ops/land/x.yaml", ngoai]):
            che_do, _ = phan_loai_gia(m, tap)
            bang(che_do == "day_du", f"{tap}: phai la day_du (tep {ngoai} ngoai allowlist), duoc {che_do!r}")


@ca
def t09_ranh_gioi_tien_to():
    m = nap_module()
    for la in ("ops/land_extra.py", "ops/landing/x.yaml", "ops/leases.yaml", "ops/specs", "ops/reviewsX/y.md",
               "ops/speclike/a", "OPS/land/x.yaml", "ops/Land/x.yaml", "xops/land/x.yaml", "ops/land"):
        che_do, _ = phan_loai_gia(m, [la])
        bang(che_do == "day_du", f"{la!r} khong thuoc tien to allowlist, phai la day_du, duoc {che_do!r}")


@ca
def t10a_duong_dan_len_ngoai_day_du():
    m = nap_module()
    bang(phan_loai_gia(m, ["ops/land/../../scripts/tl.py"])[0] == "day_du", "'..' trong duong dan phai la day_du")


@ca
def t10b_thanh_phan_rong_day_du():
    m = nap_module()
    bang(phan_loai_gia(m, ["ops/land//scripts/tl.py"])[0] == "day_du", "thanh phan rong '//' phai la day_du")


@ca
def t10c_thanh_phan_cham_day_du():
    m = nap_module()
    bang(phan_loai_gia(m, ["ops/land/./x.yaml"])[0] == "day_du", "thanh phan '.' phai la day_du")


@ca
def t10d_dau_cheo_nguoc_day_du():
    m = nap_module()
    bang(phan_loai_gia(m, ["ops/land/a\\..\\scripts"])[0] == "day_du", "dau cheo nguoc trong duong dan phai la day_du")


@ca
def t10e_ky_tu_dieu_khien_day_du():
    m = nap_module()
    for tep in ("ops/land/a\nDUONG_NHANH: gia\n.yaml", "ops/land/a\x7f.yaml", "ops/land/a\r.yaml"):
        bang(phan_loai_gia(m, [tep])[0] == "day_du", f"ky tu dieu khien trong {tep!r} phai la day_du")
    che_do, ly_do = phan_loai_gia(m, ["ops/leases/y.yaml", "scripts/a\nDUONG_NHANH: gia.py"])
    bang(che_do == "day_du" and "\n" not in ly_do, f"ly do khong duoc chua xuong dong (gia dong log): {ly_do!r}")


@ca
def t10f_duong_dan_tuyet_doi_day_du():
    m = nap_module()
    bang(phan_loai_gia(m, ["/ops/land/x.yaml"])[0] == "day_du", "duong dan tuyet doi phai la day_du")


# ---------------------------------------------------------------- kho git thật
def _env_git():
    # GITHUB_ACTOR bi loai: `lease_publish.kiem` doi actor thuoc nguoi cap lease; fixture SACH khong duoc do theo ai bam nut CI.
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "GITHUB_ACTOR"}
    e.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
             GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e.x", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e.x",
             GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.symlinks", GIT_CONFIG_VALUE_0="true")
    return e


def git(kho, *doi, kiem=True):
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
                        "-c", "core.symlinks=true", *doi],
                       cwd=kho, capture_output=True, env=_env_git())
    if kiem and r.returncode:
        raise RuntimeError(f"ha tang: git {' '.join(doi)} rc={r.returncode}: {r.stderr.decode('utf-8', 'replace')[:300]}")
    return r


def _symlink(link, target, target_is_directory=False):
    """Tao symlink di dong."""
    p = Path(link)
    p.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32":
        tgt = str(target).replace("/", "\\")
        p.symlink_to(tgt, target_is_directory=target_is_directory)
    else:
        p.symlink_to(target, target_is_directory=target_is_directory)


def chay_that(argv, **kw):
    kw.setdefault("env", _env_git())
    return subprocess.run(argv, **kw)


def viet(kho, duong, noi_dung):
    tep = Path(kho) / duong
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_bytes(noi_dung if isinstance(noi_dung, bytes) else noi_dung.encode("utf-8"))


@contextlib.contextmanager
def kho_that(nen=None, nhanh_pr=None, nen_tien=None, sao_lease_publish=False):
    """Dựng kho: commit A (nền) → nhánh `pr` (H) → `main` tiến thêm (B). Trả (kho, goc=B hoặc A, dau=H)."""
    tam = tempfile.mkdtemp(prefix="cdn_kho_")
    kho = Path(tam) / "kho"
    kho.mkdir()
    try:
        git(kho, "init", "-q", "-b", "main")
        for d, nd in (nen or {"README.md": "x\n"}).items():
            viet(kho, d, nd)
        if sao_lease_publish:
            (kho / "ops").mkdir(exist_ok=True)
            shutil.copyfile(ROOT_THAT / "ops" / "lease_publish.py", kho / "ops" / "lease_publish.py")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "nen")
        a = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "-b", "pr")
        for d, nd in (nhanh_pr or {}).items():
            if nd is None:
                git(kho, "rm", "-q", "-f", d)
            elif isinstance(nd, tuple):
                (kho / d).parent.mkdir(parents=True, exist_ok=True)
                git(kho, "mv", nd[0], d)
            else:
                viet(kho, d, nd)
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "--allow-empty", "-m", "pr")
        h = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        b = a
        if nen_tien:
            git(kho, "checkout", "-q", "main")
            for d, nd in nen_tien.items():
                viet(kho, d, nd)
            git(kho, "add", "-A")
            git(kho, "commit", "-q", "-m", "main tien")
            b = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            git(kho, "checkout", "-q", "pr")
        yield kho, b, h
    finally:
        shutil.rmtree(tam, ignore_errors=True)


def merge_ref_that(kho, goc, dau):
    """Commit merge mo phong merge ref (cha THU NHAT = goc, cha THU HAI = dau; thu tu cha cua GitHub chua tu do) dung tu cay
    `merge-tree` cua CAY LAM VIEC hien tai — ke ca khi xung dot (theo tai lieu GitHub PR xung dot khong chay workflow
    `pull_request`, chua tu do; phan loai tu fail-close o merge-tree). Khong dung duoc
    (thieu object) => SHA khong ton tai (phan loai phai tu KHONG DO DUOC)."""
    mt = git(kho, "merge-tree", "--write-tree", "--no-messages", goc, dau, kiem=False)
    cay = mt.stdout.decode("ascii", "replace").split("\n", 1)[0].strip()
    if not re.fullmatch(r"[0-9a-f]{40}", cay):
        return "f" * 40
    return git(kho, "commit-tree", cay, "-p", goc, "-p", dau, "-m", "merge ref").stdout.decode().strip()


def phan_loai_that(m, kho, goc, dau, hop=None):
    return m.phan_loai(env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=hop or merge_ref_that(kho, goc, dau)), chay_that, kho)


@ca
def t11_ba_cham_khong_tinh_nhanh_dich_da_tien():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}, nen_tien={"scripts/y.py": "print(1)\n"}) as (kho, goc, dau):
        hai_cham = git(kho, "diff", "--name-only", "-z", f"{goc}..{dau}").stdout.decode().split("\0")
        bang("scripts/y.py" in hai_cham,
             f"fixture vo hieu: base..head phai chua scripts/y.py (chung minh hai cham SAI), duoc {hai_cham}")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "duong_nhanh", f"base...head phai bo qua thay doi cua nhanh dich, duoc {che_do!r}: {ly_do}")


@ca
def t11b_nhieu_merge_base_la_khong_do_duoc():
    """Cross-review luot 8 (`phan-loai-ba-cham-mu-voi-nhieu-merge-base`): criss-cross => ba cham giau thay doi ma."""
    m = nap_module()
    ho_so = nul("ops/land/x.yaml")
    for ten, mb in (("hai merge-base", f"{GOC_A}\n{GOC_B}\n".encode()), ("khong merge-base", b""),
                    ("merge-base nem", SuDoGia("git no")), ("merge-base lac dang", b"xyz\n"),
                    ("merge-base rc=1 ma dau ra dung dang", (1, (GOC_A + "\n").encode()))):
        try:
            che_do = m.phan_loai(env_pr(), chay_gia(ho_so, merge_base=mb))[0]
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: merge-base nem ma phan loai KHONG bat: {e}") from e
        bang(che_do == "day_du", f"{ten}: phai la day_du (fail-close), duoc {che_do!r}")
    bang(m.phan_loai(env_pr(), chay_gia(ho_so))[0] == "duong_nhanh", "doi chung: mot merge-base + ho so phai duong nhanh")
    with kho_that(nhanh_pr={"ops/land/x1.yaml": "a: 1\n"}, nen={"README.md": "x\n", "scripts/tl.py": "v1\n"}) as (kho, a, x1):
        git(kho, "checkout", "-q", "main")
        viet(kho, "scripts/tl.py", "v2\n")
        git(kho, "commit", "-q", "-am", "m1")
        m1 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "merge", "-q", "--no-ff", x1, "-m", "m2")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "pr")
        git(kho, "merge", "-q", "--no-ff", m1, "-m", "x2")
        viet(kho, "scripts/tl.py", "v1\n")
        viet(kho, "ops/land/y.yaml", "b: 1\n")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "x3 dao ma + ho so")
        dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        bang(len(git(kho, "merge-base", "--all", goc, dau).stdout.split()) == 2, "fixture vo hieu: phai co hai merge-base")
        git(kho, "checkout", "-q", "--detach", goc)
        git(kho, "merge", "-q", "--no-ff", dau, "-m", "merge that")
        doi_that = git(kho, "diff", "--name-only", goc, "HEAD").stdout.decode().split()
        bang("scripts/tl.py" in doi_that, f"fixture vo hieu: merge that phai doi scripts/tl.py, duoc {doi_that}")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "day_du", f"criss-cross (merge that doi scripts/tl.py) phai la day_du, duoc {che_do!r}: {ly_do}")


def _kho_doi_ten_phia_goc(kho, cu, moi):
    """Nhanh `main` (goc) doi ten `cu` -> `moi` SAU khi PR re ra; tra SHA goc moi."""
    git(kho, "checkout", "-q", "main")
    (kho / moi).parent.mkdir(parents=True, exist_ok=True)
    git(kho, "mv", cu, moi)
    git(kho, "commit", "-q", "-m", "goc doi ten")
    goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
    git(kho, "checkout", "-q", "pr")
    return goc


def _doi_khi_merge_that(kho, goc, dau):
    cay = git(kho, "merge-tree", "--write-tree", "--no-messages", goc, dau).stdout.decode().strip()
    return set(git(kho, "diff", "--name-only", "-z", "--no-renames", goc, cay).stdout.decode().split("\0")) - {""}


@ca
def t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du():
    """Luot 9 (lop `phan-loai-ba-cham-mu-voi-nhieu-merge-base`, duong vao thu hai: MOT merge-base van noi doi): nhanh
    goc doi ten tep/thu muc ho so ra vung ma; PR sua tep ho so => merge that (ort, do doi ten) SUA tep trong vung ma,
    ba cham chi thay duong dan ho so. Phai la day_du. Kem cac cua fail-close cua `doc_diff_merge` (do gia)."""
    m = nap_module()
    dong = "".join(f"dong {i}\n" for i in range(20))
    # (a) doi ten TEP phia goc
    with kho_that(nen={"README.md": "x\n", "ops/land/f.md": dong},
                  nhanh_pr={"ops/land/f.md": dong.replace("dong 5", "dong NAM")}) as (kho, _a, dau):
        goc = _kho_doi_ten_phia_goc(kho, "ops/land/f.md", "scripts/f.py")
        bang(len(git(kho, "merge-base", "--all", goc, dau).stdout.split()) == 1, "fixture vo hieu: phai MOT merge-base")
        ba_cham = set(git(kho, "diff", "--name-only", "-z", "--no-renames", f"{goc}...{dau}").stdout.decode().split("\0")) - {""}
        bang(ba_cham == {"ops/land/f.md"}, f"fixture vo hieu: ba cham phai chi thay ho so, duoc {ba_cham}")
        bang("scripts/f.py" in _doi_khi_merge_that(kho, goc, dau), "fixture vo hieu: merge that phai SUA scripts/f.py")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "day_du" and "scripts/f.py" in ly_do, f"goc doi ten tep ho so ra vung ma: phai day_du, duoc {che_do!r}: {ly_do}")
    # (b) doi ten THU MUC phia goc: ort mac dinh (`merge.directoryRenames=conflict`) bao XUNG DOT (rc=1) — theo tai lieu
    # GitHub (chua tu do) PR xung dot khong chay workflow `pull_request`, nen day khong phai duong lot;
    # van phai la day_du (git THAT, khong do gia).
    nen = {"README.md": "x\n", **{f"ops/land/{t}.md": f"{t} noi dung dai dong mot\n" for t in "abc"}}
    with kho_that(nen=nen, nhanh_pr={"ops/land/moi.md": "moi\n"}) as (kho, _a, dau):
        git(kho, "checkout", "-q", "main")
        (kho / "scripts").mkdir(exist_ok=True)
        git(kho, "mv", "ops/land", "scripts/land")
        git(kho, "commit", "-q", "-m", "goc doi ten thu muc")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "pr")
        mt = git(kho, "merge-tree", "--write-tree", "--no-messages", goc, dau, kiem=False)
        bang(mt.returncode == 1 and b"scripts/land/moi.md" in mt.stdout,
             f"fixture vo hieu: doi ten thu muc phai la XUNG DOT dua tep moi vao scripts/land/, rc={mt.returncode}")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "day_du", f"goc doi ten thu muc ho so (merge xung dot): phai day_du, duoc {che_do!r}: {ly_do}")
    # (c) cua fail-close cua doc_diff_merge (do gia); doi chung mac dinh la duong nhanh
    ho_so = nul("ops/land/x.yaml")
    bang(m.phan_loai(env_pr(), chay_gia(ho_so))[0] == "duong_nhanh", "doi chung: merge sach + ho so phai duong nhanh")
    cac = {
        "merge doi tep ma": dict(diff_cay=nul("ops/land/x.yaml", "scripts/f.py")),
        "merge-tree xung dot rc=1": dict(merge_tree=(1, (CAY_GIA + "\n").encode())),
        "merge-tree nem": dict(merge_tree=SuDoGia("git no")),
        "merge-tree lac dang": dict(merge_tree=b"xyz\n"),
        "diff cay rc=128": dict(diff_cay=(128, b"")),
        "diff cay nem": dict(diff_cay=SuDoGia("git no")),
        "diff cay cut": dict(diff_cay=(0, b"ops/land/x.yaml\0ops/land/y")),
    }
    for ten, kw in cac.items():
        try:
            che_do = m.phan_loai(env_pr(), chay_gia(ho_so, **kw))[0]
            dd = m.doc_diff(env_pr(), chay_gia(ho_so, **kw))
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: git nem ma phan loai KHONG bat: {e}") from e
        bang(che_do == "day_du", f"{ten}: phai la day_du (fail-close), duoc {che_do!r}")
        # wp1113: do THANG doc_diff — lop `--raw` cung fail-close nen che_do day_du chua chung minh chot cua doc_diff.
        bang(dd is None or "scripts/f.py" in dd, f"{ten}: doc_diff phai None hoac chua tep ma, duoc {dd!r}")


@ca
def t11d_merge_ref_that_dung_base_moi_hon_day_du():
    """Cross-review luot 9 (`phan-loai-khong-neo-merge-ref-that`): merge-tree mo phong tu `pull_request.base.sha`; commit GitHub
    test THAT (`github.sha`) co the dung tren dau nhanh dich MOI hon (chua tu do tren GitHub; ca nay dung kho that). Nhanh dich doi ten tep ho so ra vung ma SAU base.sha
    => merge that sua ma => phai `day_du`. Kem cac cua fail-close cua diff `goc -> merge ref` (do gia)."""
    m = nap_module()
    dong = "".join(f"dong {i}\n" for i in range(20))
    with kho_that(nen={"README.md": "x\n", "ops/land/f.md": dong},
                  nhanh_pr={"ops/land/f.md": dong.replace("dong 5", "dong NAM")}) as (kho, goc_cu, dau):
        goc_moi = _kho_doi_ten_phia_goc(kho, "ops/land/f.md", "scripts/f.py")
        git(kho, "checkout", "-q", "--detach", goc_moi)
        git(kho, "merge", "-q", "--no-ff", dau, "-m", "merge ref")
        hop = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "pr")
        bang("scripts/f.py" in set(git(kho, "diff", "--name-only", f"{hop}^1", hop).stdout.decode().split()),
             "fixture vo hieu: merge that phai SUA scripts/f.py")
        bang(phan_loai_that(m, kho, goc_cu, dau)[0] == "duong_nhanh",
             "fixture vo hieu: merge ref dung tren base.sha cu phai cho duong nhanh (khong thi ca nay khong do gi)")
        che_do, ly_do = phan_loai_that(m, kho, goc_cu, dau, hop)
        bang(che_do == "day_du" and "scripts/f.py" in ly_do, f"merge ref that sua ma: phai day_du, duoc {che_do!r}: {ly_do}")
    ho_so = nul("ops/land/x.yaml")
    bang(m.phan_loai(env_pr(), chay_gia(ho_so))[0] == "duong_nhanh", "doi chung: merge ref khong doi them => duong nhanh")
    cac = {
        "merge ref doi tep ma": dict(merge_ref=nul("ops/land/x.yaml", "scripts/f.py")),
        "merge ref rc=128": dict(merge_ref=(128, b"")),
        "merge ref nem": dict(merge_ref=SuDoGia("git no")),
        "merge ref cut": dict(merge_ref=(0, b"ops/land/x.yaml\0ops/land/y")),
    }
    for ten, kw in cac.items():
        try:
            che_do = m.phan_loai(env_pr(), chay_gia(ho_so, **kw))[0]
            dd = m.doc_diff(env_pr(), chay_gia(ho_so, **kw))
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: git nem ma phan loai KHONG bat: {e}") from e
        bang(che_do == "day_du", f"{ten}: phai la day_du (fail-close), duoc {che_do!r}")
        # wp1113: do THANG doc_diff — lop `--raw` cung fail-close nen che_do day_du chua chung minh chot cua doc_diff.
        bang(dd is None or "scripts/f.py" in dd, f"{ten}: doc_diff phai None hoac chua tep ma, duoc {dd!r}")


@ca
def t11e_thuoc_tinh_cua_pr_khong_cau_hinh_duoc_merge_tree():
    """Lop `kiem-re-bi-cau-hinh-boi-du-lieu-ho-so`, cua `merge-tree` (tu do khi va luot 9): PR mang `ops/land/.gitattributes`
    `* -diff`; tep hien co duoi `ops/land/d/` la CRLF, nhanh goc doi ten thu muc ra `scripts/d/` va doi sang LF. Doc thuoc
    tinh cay lam viec thi phep do doi ten tinh bam kieu NHI PHAN => mat doi ten thu muc => merge XUNG DOT thanh merge
    SACH, tep moi cua PR o lai `ops/land/d/` => duong nhanh. Thuoc tinh GOC => xung dot => `day_du`."""
    m = nap_module()
    crlf = {f"ops/land/d/{t}.md": "".join(f"{t} dong so {i} noi dung kha dai de dem\r\n" for i in range(30)).encode()
            for t in "abc"}
    pr = {"ops/land/d/moi.md": "moi\n", "ops/land/.gitattributes": "* -diff\n"}
    with kho_that(nen={"README.md": "x\n", **crlf}, nhanh_pr=pr) as (kho, _a, dau):
        git(kho, "checkout", "-q", "main")
        (kho / "scripts").mkdir(exist_ok=True)
        git(kho, "mv", "ops/land/d", "scripts/d")
        for t in "abc":
            tep = kho / "scripts" / "d" / f"{t}.md"
            tep.write_bytes(tep.read_bytes().replace(b"\r\n", b"\n"))
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "goc doi ten thu muc + LF")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "pr")
        cay_lam_viec = git(kho, "merge-tree", "--write-tree", "--no-messages", goc, dau, kiem=False)
        bang(cay_lam_viec.returncode == 0,
             f"fixture vo hieu: thuoc tinh cay lam viec (PR) phai lam merge SACH, rc={cay_lam_viec.returncode}")
        bang(git(kho, f"--attr-source={goc}", "merge-tree", "--write-tree", "--no-messages", goc, dau, kiem=False).returncode == 1,
             "fixture vo hieu: thuoc tinh GOC phai cho merge XUNG DOT (doi ten thu muc dua tep moi vao scripts/d/)")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "day_du", f"thuoc tinh cua PR khong duoc bien merge xung dot thanh duong nhanh: {che_do!r}: {ly_do}")
        # wp1113: merge-tree cua lop `--raw` cung doc thuoc tinh tu goc va cung xung dot => do THANG doc_diff de khong bi che.
        env = env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=merge_ref_that(kho, goc, dau))
        bang(m.doc_diff(env, chay_that, kho) is None, "doc_diff phai KHONG DO DUOC (merge xung dot) khi thuoc tinh doc tu goc")


@ca
def t12_doi_ten_ra_khoi_vung_ma_day_du():
    m = nap_module()
    noi = "def f():\n    return 1\n" * 20
    with kho_that(nen={"scripts/tl.py": noi}, nhanh_pr={"ops/land/tl.py": ("scripts/tl.py",)}) as (kho, goc, dau):
        co_rename = git(kho, "diff", "--name-only", "-z", f"{goc}...{dau}").stdout.decode().split("\0")
        bang("scripts/tl.py" not in co_rename,
             f"fixture vo hieu: phat hien doi ten phai giau duong dan cu, duoc {co_rename}")
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "day_du", f"doi ten scripts/tl.py -> ops/land/ phai la day_du, duoc {che_do!r}: {ly_do}")

    # Luot 9: `doc_diff_merge` cung bat duong that o tren (diff goc -> cay merge co `--no-renames`), nen ca that KHONG
    # con do rieng `--no-renames` cua BA CHAM. Do gia mo phong dung ngu nghia vua chung minh bang fixture: thieu co thi
    # git chi in duong dan DICH; merge (gia) khong doi them gi — chi ba cham quyet dinh.
    def chay_doi_ten(argv, **kw):
        argv = bo_attr_source(argv)
        if argv[:2] == ["git", "rev-list"] or argv[:3] == ["git", "merge-base", "--is-ancestor"]:   # merge ref hai cha that
            return KQ(0, f"{HOP_GIA} {GOC_A} {GOC_B}\n".encode() if argv[1] == "rev-list" else b"")
        if argv[:3] == ["git", "merge-base", "--all"]:
            return KQ(0, (GOC_A + "\n").encode())
        if argv[:3] == ["git", "merge-tree", "--write-tree"]:
            return KQ(0, (CAY_GIA + "\n").encode())
        if argv[:4] == ["git", "diff", "--no-renames", "--name-only"]:
            return KQ(0, b"")
        # wp1113: dich doi ten dat SAU hon cap nong (`ops/land/x/tl.py`) de luat ma cap nong khong che dot bien; `--raw`
        # dung tu cung ten (do gia `_raw_tu_ten`), vi bo phan loai doc them `--raw` (luon co `--no-renames`).
        ten = nul("ops/land/x/tl.py", "scripts/tl.py") if "--no-renames" in argv else nul("ops/land/x/tl.py")
        return _raw_tu_ten(KQ(0, ten)) if "--raw" in argv else KQ(0, ten)
    che_do, ly_do = m.phan_loai(env_pr(), chay_doi_ten)
    bang(che_do == "day_du", f"ba cham PHAI tu tat do doi ten (khong dua vao merge): duoc {che_do!r}: {ly_do}")


@ca
def t13_ten_tep_co_dau_van_duong_nhanh():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/tệp-có-dấu.yaml": "a: 1\n", "ops/reviews/bản ghi 1.md": "x\n"}) as (kho, goc, dau):
        che_do, ly_do = phan_loai_that(m, kho, goc, dau)
        bang(che_do == "duong_nhanh", f"ten tep co dau/khoang trang trong allowlist phai la duong nhanh: {che_do!r} {ly_do}")


@ca
def t14_hoso_lan_ma_that_va_xoa_tep():
    m = nap_module()
    with kho_that(nen={"scripts/a.py": "x\n", "ops/land/old.yaml": "a: 1\n"},
                  nhanh_pr={"ops/land/old.yaml": None, "ops/specs/S.md": "s\n"}) as (kho, goc, dau):
        bang(phan_loai_that(m, kho, goc, dau)[0] == "duong_nhanh", "xoa tep ho so + them spec phai la duong nhanh")
    with kho_that(nen={"scripts/a.py": "x\n"}, nhanh_pr={"scripts/a.py": None, "ops/specs/S.md": "s\n"}) as (kho, goc, dau):
        bang(phan_loai_that(m, kho, goc, dau)[0] == "day_du", "XOA tep ma (scripts/a.py) phai la day_du")


@ca
def t15_thieu_object_day_du():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, _, dau):
        che_do, _ = phan_loai_that(m, kho, "c" * 40, dau)
        bang(che_do == "day_du", f"SHA dung dinh dang nhung khong co object phai la day_du, duoc {che_do!r}")
    che_do, _ = m.phan_loai(env_pr(), chay_that, Path(tempfile.gettempdir()) / "khong-ton-tai-cdn")
    bang(che_do == "day_du", "thu muc kho khong ton tai phai la day_du")


@ca
def t16_main_ghi_output_dung_che_do():
    m = nap_module()
    tam = Path(tempfile.mkdtemp(prefix="cdn_out_"))
    try:
        for ten, env, chay, mong in (
            ("hoso", env_pr(), chay_gia(nul("ops/land/x.yaml")), "duong_nhanh"),
            ("ma", env_pr(), chay_gia(nul("scripts/tl.py")), "day_du"),
            ("schedule", env_pr("schedule"), chay_gia(nul("ops/land/x.yaml")), "day_du"),
        ):
            ra = tam / f"out_{ten}.txt"
            ra.write_text("da co\n", encoding="utf-8")
            env = dict(env, GITHUB_OUTPUT=str(ra))
            bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
            rc = m.main([], env, chay, ROOT_THAT, bo_dem)
            bo_dem.seek(0)
            log = bo_dem.read()
            bang(rc == 0, f"{ten}: main phai thoat 0, duoc {rc}")
            cap = (f"goc={GOC_A}\ndau={GOC_B}\nhop={HOP_GIA}\n" if mong == "duong_nhanh" else "goc=\ndau=\nhop=\n")
            bang(ra.read_text(encoding="utf-8") == f"da co\nche_do={mong}\n" + cap + "packet_loop={0}\nlauncher={0}\n".format('chay' if ten == 'schedule' else 'bo_qua') + f"nghi={NGHI_T16[ten]}\n", f"{ten}: GITHUB_OUTPUT sai: {ra.read_text()!r}")
            bang("DUONG_NHANH" in log, f"{ten}: log phai co dong DUONG_NHANH: {log!r}")
    finally:
        shutil.rmtree(tam, ignore_errors=True)


class EnvNemKhiDocSuKien(dict):
    def get(self, khoa, mac_dinh=None):
        if khoa == "CI_DUONG_NHANH_SU_KIEN":
            raise SuDoGia("loi noi bo gia")
        return super().get(khoa, mac_dinh)


@ca
def t17_main_loi_noi_bo_fail_close():
    m = nap_module()
    tam = Path(tempfile.mkdtemp(prefix="cdn_out_"))
    try:
        ra = tam / "out.txt"
        env = EnvNemKhiDocSuKien(GITHUB_OUTPUT=str(ra))
        bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
        try:
            rc = m.main([], env, chay_gia(nul("ops/land/x.yaml")), ROOT_THAT, bo_dem)
        except SuDoGia as e:
            raise TinHieuChotCa(f"loi noi bo cua phan loai lot ra ngoai main (main phai fail-close ve day_du): {e}") from e
        bang(rc == 0, f"loi noi bo: main van phai thoat 0 (khong lam PR do oan), duoc {rc}")
        bang(ra.read_text(encoding="utf-8") == "che_do=day_du\ngoc=\ndau=\nhop=\npacket_loop=chay\nlauncher=chay\nnghi=\n",
             f"loi noi bo phai ghi day_du (cap goc/dau/hop RONG): {ra.read_text()!r}")
    finally:
        shutil.rmtree(tam, ignore_errors=True)


@ca
def t18_main_khong_ghi_duoc_output_thi_do():
    m = nap_module()
    tam = Path(tempfile.mkdtemp(prefix="cdn_out_"))
    try:
        bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
        rc = m.main([], env_pr(GITHUB_OUTPUT=str(tam)), chay_gia(nul("ops/land/x.yaml")), ROOT_THAT, bo_dem)
        bang(rc == 1, f"khong ghi duoc GITHUB_OUTPUT (la thu muc) phai thoat 1, duoc {rc}")
        bang(m.main(["la"], env_pr(), chay_gia(), ROOT_THAT, bo_dem) == 2, "doi so la phai thoat 2")
    finally:
        shutil.rmtree(tam, ignore_errors=True)


# ---------------------------------------------------------------- `kiem-re`
CA_DU_LIEU_GOI: list = []
LAND_GOI: list = []
L6_GOI: list = []


def chay_that_bo_ca_du_lieu(argv, **kw):
    """Kho tam trong ca kiem-re khong co lease_publish_test.py: chi CHAN dung lenh ca-du-lieu (ghi lai), con lai chay that."""
    if "ops/land_evidence_nguon.py" in argv:
        LAND_GOI.append(list(argv))
        return KQ(0, b"TONG: DAT\n")
    if "ops/kiem_ho_so_land.py" in argv:
        L6_GOI.append(list(argv))
        return KQ(0, "TỔNG: 1/1 · rc=0\n".encode())
    if "ops/lease_publish_test.py" in argv:
        CA_DU_LIEU_GOI.append(list(argv))
        return KQ(0, b"DAT\n")
    return chay_that(argv, **kw)


def kiem_mode_va_phan_loai(m, kho, goc, dau):
    """(loi cua kiem_mode_git, che_do cua bo phan loai) tren kho git that — wp1113: tach chot mode khoi luat ve DAY_DU."""
    env = env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=merge_ref_that(kho, goc, dau))
    doi = m.doc_diff(env, subprocess.run, kho)
    return m.kiem_mode_git(env, subprocess.run, kho, doi), m.phan_loai_day_du(env, subprocess.run, kho)[1]


def kiem_re(m, kho, goc, dau, bay_gio=None):
    bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
    CA_DU_LIEU_GOI.clear()
    env = env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=merge_ref_that(kho, goc, dau))
    rc = m.lenh_kiem_re(env, chay_that_bo_ca_du_lieu, kho, bo_dem, bay_gio)
    bo_dem.seek(0)
    return rc, bo_dem.read()


LEASE_HET_HAN = "lease_id: cu\nlease_expires_at_utc: '2020-01-01T00:00:00Z'\nghi_chu: chi de doc\n"   # THIEU truong bat buoc: KHONG hop le


def lease_that_het_han_hop_le():
    """Nguyên văn một lease THẬT đã hết hạn, không neo prompt, không bia mộ, và qua `kiem(bo_qua_han=True)` trong kho."""
    sys.path.insert(0, str(ROOT_THAT / "ops"))
    import lease_publish as lp
    for tep in sorted((ROOT_THAT / "ops" / "leases").glob("*.yaml")):
        vb = tep.read_text(encoding="utf-8")
        if any(k in vb for k in ("prompt_path", "prompt_sha256_required", "thay_the_cho", "da_bi_thay_the")):
            continue
        try:
            with mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "GITHUB_ACTOR"}, clear=True):
                lp.kiem(lp._doc_yaml(str(tep)), str(tep), str(ROOT_THAT), bo_qua_han=True)
                lp.kiem(lp._doc_yaml(str(tep)), str(tep), str(ROOT_THAT))
        except lp.Chan as e:
            if "het han" in str(e) or "hết hạn" in str(e):
                return vb
        except Exception:
            continue
    raise KhongCoFixture("khong tim thay lease that het han hop le de lam fixture")
LEASE_CON_HAN_THIEU = "schema_version: 2\nlease_id: moi\nlease_expires_at_utc: '2099-01-01T00:00:00Z'\n"


def _kiem_re_gia(m, env, chay):
    bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
    return m.lenh_kiem_re(env, chay, ROOT_THAT, bo_dem)


@ca
def t19a_kiem_re_co_tep_ma_thi_do():
    """Phan loai lai o kiem-re khong ra DUONG_NHANH (co tep ma) thi PHAI do — neu khong, kiem-re la 'DAT' gia."""
    m = nap_module()
    rc = _kiem_re_gia(m, env_pr(), chay_gia(nul("scripts/tl.py")))
    bang(rc == 1, f"co tep ma: kiem-re khong khop chuan-bi phai DO (rc=1), duoc {rc}")


@ca
def t19b_kiem_re_khong_do_duoc_thi_do():
    m = nap_module()
    for ten, env in (("push", env_pr("push")), ("thieu sha", env_pr(goc=""))):
        rc = _kiem_re_gia(m, env, chay_gia(nul("ops/land/x.yaml")))
        bang(rc == 1, f"{ten}: kiem-re khong do duoc diff phai DO (rc=1), duoc {rc}")


@ca
def t20a_kiem_re_ho_so_sach_dat():
    m = nap_module()
    pr = {"ops/land/x.yaml": "a: 1\nb: [1, 2]\n", "ops/leases/cu.yaml": lease_that_het_han_hop_le(), "ops/specs/S.md": "# s\n"}
    with kho_that(nhanh_pr=pr, sao_lease_publish=True) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0, f"ho so sach (lease het han HOP LE) phai DAT, duoc rc={rc}: {log}")
        bang("da het han" in log, f"lease het han phai in dong giai thich: {log}")
        bang("kiem-re DAT" in log, f"phai in dong tong ket DAT: {log}")
        bang(len(CA_DU_LIEU_GOI) == 1, f"kiem-re phai chay ba ca du lieu DUNG MOT lan, thay {len(CA_DU_LIEU_GOI)}")


@ca
def t20b_kiem_re_yaml_hong_do():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/hong.yaml": "a: [1, 2\nb: : :\n"}) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "YAML khong parse duoc" in log, f"YAML hong phai DO, duoc rc={rc}: {log}")


@ca
def t20c_kiem_re_dau_xung_dot_do():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/specs/X.md": "a\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> nhanh\n"}) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "diff --check" in log, f"dau xung dot con sot phai DO, duoc rc={rc}: {log}")


@ca
def t20d_kiem_re_khoang_trang_cuoi_dong_khong_do():
    m = nap_module()
    pr = {"ops/reviews/v-verdict.md": "dong co khoang trang cuoi   \nsau\n",
          "ops/reviews/goi-y.patch": "@@ -1 +1 @@\n-a  \n+b \n \n",
          "ops/reviews/tab.md": "a\n \tb\n",
          "ops/leases/thua-dong.yaml": lease_that_het_han_hop_le() + "\n"}
    with kho_that(nhanh_pr=pr, sao_lease_publish=True) as (kho, goc, dau):
        tho = git(kho, "diff", "--check", f"{goc}...{dau}", kiem=False)
        bang(tho.returncode != 0, "fixture vo hieu: `git diff --check` nguyen ban phai bat cac tep nay")
        # D1 duyet DUNG ba loai; moi loai mot tep, moi tep phai tu no lam `--check` tho do (khong thi loai ay mat chot).
        for tep, loai in (("ops/reviews/v-verdict.md", "blank-at-eol"), ("ops/leases/thua-dong.yaml", "blank-at-eof"),
                          ("ops/reviews/tab.md", "space-before-tab")):
            chi_loai = git(kho, "-c", "core.whitespace=-" + ",-".join(
                x for x in ("blank-at-eol", "blank-at-eof", "space-before-tab") if x != loai),
                "diff", "--check", f"{goc}...{dau}", "--", tep, kiem=False)
            bang(chi_loai.returncode != 0, f"fixture vo hieu: {tep} phai do DUNG loai {loai} khi chi loai ay bat")
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0, f"khoang trang cuoi dong / dong trong cuoi tep khong duoc chan oan (lop PR ma D1 sinh ra de giai, xem docstring ci_duong_nhanh.py): rc={rc}: {log}")


@ca
def t20e_kiem_re_lease_con_han_loi_do():
    m = nap_module()
    with kho_that(nhanh_pr={"ops/leases/moi.yaml": LEASE_CON_HAN_THIEU}, sao_lease_publish=True,
                  nen={"README.md": "x\n"}) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "kiem lease rc=" in log and "het han" not in log.split("kiem lease rc=")[0].splitlines()[-1], f"lease CON HAN thieu truong phai DO qua check: rc={rc}: {log}")


@ca
def t20f_kiem_re_lease_het_han_sai_schema_van_do():
    """Cross-review luot 1 (P2): het han KHONG duoc mien kiem. Lease het han thieu truong bat buoc phai DO."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/leases/cu.yaml": LEASE_HET_HAN}, sao_lease_publish=True) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "het han" in log and "CHAN" in log, f"lease HET HAN thieu truong phai DO qua kiem(bo_qua_han): rc={rc}: {log}")


@ca
def t20g_kiem_re_lease_duoi_yml_van_duoc_kiem():
    m = nap_module()
    for ten, vb in (("con-han", LEASE_CON_HAN_THIEU), ("het-han", LEASE_HET_HAN)):
        with kho_that(nhanh_pr={f"ops/leases/{ten}.yml": vb}, sao_lease_publish=True) as (kho, goc, dau):
            rc, log = kiem_re(m, kho, goc, dau)
            bang(rc == 1, f"lease `.yml` {ten} thieu truong phai DO (cung doi xu voi `.yaml`): rc={rc}: {log}")


@ca
def t20n_kiem_re_symlink_ho_so_do():
    """Cross-review luot 7 (P2 `buoc-bi-bo-doc-ca-cay`): symlink treo duoi allowlist DAT o kiem-re cu nhung lam `t82`
    (lease-publish selftest, bi bo o duong nhanh) DO tren master. Doi chung: cung PR khong symlink phai DAT."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
        rc0, log0 = kiem_re(m, kho, goc, dau)
        bang(rc0 == 0, f"doi chung khong symlink phai DAT: rc={rc0}: {log0}")
        (kho / "ops" / "specs" / "treo.md").symlink_to("khong-ton-tai")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "symlink")
        dau2 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        rc, log = kiem_re(m, kho, goc, dau2)
        # Chuoi RIENG cua `kiem_loai_tep`: `kiem_symlink_treo_ca_cay` cung bat symlink treo nay ("symlink TREO trong cay") nen
        # chi doi "symlink" thi chot ca cay CHE mat dot bien go `kiem_loai_tep` (luot 8b, HINT F2).
        bang(rc == 1 and "tep ho so la symlink" in log and "treo.md" in log, f"symlink ho so phai DO kiem-re: rc={rc}: {log}")


@ca
def t20p_kiem_re_gitattributes_trong_ho_so_khong_cau_hinh_duoc_diff_check():
    """Cross-review luot 8 (`kiem-re-bi-cau-hinh-boi-du-lieu-ho-so`): `.gitattributes` do PR mang vao (moi do sau) voi
    `conflict-marker-size` tat bao dau xung dot cua `diff --check` doc thuoc tinh tu cay lam viec. Chot: `--attr-source`
    = cay GOC; `binary` va `-diff` tat duoc y het (do 01-10-2026) nen moi thuoc tinh mot vong. Doi chung: KHONG chan
    `.gitattributes` — PR ho so co them tep nhu the duoi `ops/reviews/` (`-whitespace`: PR #667 merge 3fee59e, PR #670
    merge dcd5fe0)."""
    m = nap_module()
    xung_dot = "a\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> nhanh\n"
    for thu_muc, thuoc_tinh in (("ops/land", "* conflict-marker-size=40"), ("ops/reviews/a/b/c", "* conflict-marker-size=40"),
                                ("ops/specs", "* binary"), ("ops/leases/d", "* -diff")):
        pr = {f"{thu_muc}/.gitattributes": thuoc_tinh + "\n", f"{thu_muc}/x.md": xung_dot}
        with kho_that(nhanh_pr=pr) as (kho, goc, dau):
            tho = git(kho, "-c", "core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab",
                      "diff", "--check", f"{goc}...{dau}", kiem=False)
            bang(tho.returncode == 0, f"fixture vo hieu ({thu_muc}, {thuoc_tinh}): thuoc tinh cua PR phai TAT duoc `--check` doc cay lam viec")
            rc, log = kiem_re(m, kho, goc, dau)
            bang(rc == 1 and "diff --check" in log and f"{thu_muc}/x.md" in log,
                 f"{thu_muc}: dau xung dot phai DO du PR mang .gitattributes: rc={rc}: {log}")
    pr = {"ops/reviews/r/.gitattributes": "luot*-VERDICT.md -whitespace\n",
          "ops/reviews/r/luot1-VERDICT.md": "verdict chep nguyen byte   \n\tdong\n\n"}
    with kho_that(nhanh_pr=pr) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0, f"doi chung: PR ho so them .gitattributes `-whitespace` (nhu PR #667, #670) phai DAT: rc={rc}: {log}")


@ca
def t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc():
    """Luot 9 (lop `kiem-re-cua-fail-close-chua-co-ca`, pham vi `diff --check`): git coi tep co NUL la nhi phan va
    `--check` BO QUA no — dau xung dot trong do lot. Tai 3569472cb9: 0/1991 tep duoi allowlist la nhi phan ⇒ nhi phan
    = DO."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.md": b"a\0\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> nhanh\n"}) as (kho, goc, dau):
        bang(git(kho, "diff", "--check", f"{goc}...{dau}", kiem=False).returncode == 0,
             "fixture vo hieu: `--check` phai BO QUA tep nhi phan (khong thi ca nay khong do gi)")
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "nhi phan" in log and "ops/land/x.md" in log, f"tep ho so nhi phan phai DO kiem-re: rc={rc}: {log}")
    with kho_that(nhanh_pr={"ops/land/x.md": "van ban\n"}) as (kho, goc, dau):
        bang(m.kiem_nhi_phan(env_pr(goc=goc, dau=dau), chay_that, kho) == [], "doi chung: tep van ban khong phai nhi phan")
    for ten, chay, can in (("nem", chay_gia(nem=SuDoGia("git no")), "KHONG DO DUOC"),
                           ("rc=128", chay_gia(b"", rc=128), "rc=128"),
                           ("dau ra cut", chay_gia(b"1\t0\tops/land/a.md"), "cut")):
        try:
            loi = m.kiem_nhi_phan(env_pr(), chay)
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: numstat nem ma kiem_nhi_phan KHONG bat: {e}") from e
        bang(len(loi) == 1 and can in loi[0], f"numstat {ten} phai thanh loi, duoc {loi}")


@ca
def t20t_kiem_re_thuoc_tinh_diff_cua_pr_khong_bien_nhi_phan_thanh_van_ban():
    """Cross-review luot 9 (`kiem-re-bi-cau-hinh-boi-du-lieu-ho-so`, cua `--numstat`): `diff` (set) do PR mang vao ep tep co
    NUL la van ban cho `--numstat` doc thuoc tinh cay lam viec, trong khi `--check` (thuoc tinh GOC) van bo qua no."""
    m = nap_module()
    noi = b"a\0\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> nhanh\n"
    for thu_muc, attr in (("ops/land", "* diff\n"), ("ops/reviews/a/b", "x.md diff\n")):
        with kho_that(nhanh_pr={f"{thu_muc}/.gitattributes": attr, f"{thu_muc}/x.md": noi}) as (kho, goc, dau):
            ns = git(kho, "diff", "--numstat", f"{goc}...{dau}").stdout.decode()
            bang(f"\t{thu_muc}/x.md" in ns and f"-\t-\t{thu_muc}/x.md" not in ns,
                 f"fixture vo hieu ({thu_muc}): thuoc tinh cua PR phai ep numstat cay-lam-viec coi tep la van ban: {ns!r}")
            bang(git(kho, f"--attr-source={goc}", "diff", "--check", f"{goc}...{dau}", kiem=False).returncode == 0,
                 f"fixture vo hieu ({thu_muc}): `--check` doc thuoc tinh goc phai BO QUA tep nhi phan")
            rc, log = kiem_re(m, kho, goc, dau)
            bang(rc == 1 and "nhi phan" in log and f"{thu_muc}/x.md" in log,
                 f"{thu_muc}: tep co NUL phai DO du PR mang `diff`: rc={rc}: {log}")


# Hop dong doi so (lop `kiem-re-bi-cau-hinh-boi-du-lieu-ho-so`): MOI loi goi git chay bo may diff/merge cua bo phan loai
# va kiem-re doc thuoc tinh tu cay GOC. `merge-base --all` chi doc do thi commit nen KHONG thuoc tap nay (khai rieng).
LOI_GOI_DOC_THUOC_TINH = {
    "ba cham --name-only": lambda a: a[1:3] == ["diff", "--name-only"] and a[-1] == f"{GOC_A}...{GOC_B}",
    # Cross-review luot 12: ghim CA hai commit cua merge-tree — `goc, goc` lam cap "goc -> cay merge-tree" RONG ma van DAT.
    "merge-tree": lambda a: a[1:3] == ["merge-tree", "--write-tree"] and a[-2:] == [GOC_A, GOC_B],
    "diff goc -> cay merge-tree": lambda a: a[1:4] == ["diff", "--no-renames", "--name-only"] and a[-1] == CAY_GIA,
    "diff goc -> merge ref": lambda a: a[1:4] == ["diff", "--no-renames", "--name-only"] and a[-1] == HOP_GIA,
    "diff --check": lambda a: "--check" in a,
    "diff --numstat": lambda a: "--numstat" in a,
    "raw ba cham (kiem_mode_git)": lambda a: a[1:3] == ["diff", "--raw"] and a[-1] == f"{GOC_A}...{GOC_B}",
    "raw goc -> cay merge-tree (kiem_mode_git)": lambda a: a[1:3] == ["diff", "--raw"] and a[-2:] == [GOC_A, CAY_GIA],
    "raw goc -> merge ref (kiem_mode_git)": lambda a: a[1:3] == ["diff", "--raw"] and a[-2:] == [GOC_A, HOP_GIA],
}
# So loi goi mong doi != 1: `merge-tree` chay HAI lan o kiem-re (bo phan loai + kiem_mode_git), cung doi so.
SO_LOI_GOI = {"merge-tree": 4, "raw ba cham (kiem_mode_git)": 3, "raw goc -> cay merge-tree (kiem_mode_git)": 3,
              "raw goc -> merge ref (kiem_mode_git)": 3}   # wp1113: them mot lan cho bo phan loai, mot lan cho kiem_xoa_bi_trich


@ca
def t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc():
    """Khoa tung DUONG VAO cua lop: moi loi goi git (tru `merge-base`) mang `--attr-source=<goc>` NGAY SAU `git`. Ba duong
    (`merge-tree`, `--check`, `--numstat`) co ca hanh vi rieng (t11e, t20p, t20t); ba duong `--name-only --no-renames` so OID,
    khong do doi ten — co doc thuoc tinh hay khong la CHUA DO — nen chi hop dong nay canh — go chot o do khong doi hanh vi hom nay, nhung mo cua neu ai bo `--no-renames`."""
    m = nap_module()
    log = []
    rc = _kiem_re_gia(m, env_pr(), chay_gia(nul("ops/land/khong-co-trong-cay.md"), log=log))
    bang(rc == 0, f"fixture vo hieu: kiem-re do gia phai DAT, duoc rc={rc}")
    goi_git = [a for a in log if a[:1] == ["git"]]
    for ten, khop in LOI_GOI_DOC_THUOC_TINH.items():
        thay = [a for a in goi_git if khop(bo_attr_source(a))]
        can = SO_LOI_GOI.get(ten, 1)
        bang(len(thay) == can, f"{ten}: phai co DUNG {can} loi goi, thay {len(thay)}: {goi_git}")
        for mot in thay:
            bang(mot[1] == f"--attr-source={GOC_A}", f"{ten}: thuoc tinh phai doc tu cay GOC (--attr-source ngay sau git): {mot}")
    con_lai = [a for a in goi_git if not any(k(bo_attr_source(a)) for k in LOI_GOI_DOC_THUOC_TINH.values())]
    bang([a[1:3] for a in con_lai] == [["rev-list", "--parents"], ["merge-base", "--is-ancestor"], ["merge-base", "--all"]],
         f"loi goi git ngoai hop dong (phai xep vao LOI_GOI_DOC_THUOC_TINH hoac khai mien): {con_lai}")


def _commit_gitlink(kho, goc, duong):
    """Them tree entry gitlink (mode 160000) tai `duong` (thay tep cu neu co) va commit; dung THU MUC rong — thu git clone cuc bo
    de lai cho gitlink chua init (do 01-10-2026; actions/checkout khong init submodule theo tai lieu, chua do tren runner).
    Tra SHA dau moi."""
    git(kho, "rm", "-q", "--cached", "--ignore-unmatch", duong)
    if (kho / duong).is_file():
        (kho / duong).unlink()
    git(kho, "update-index", "--add", "--cacheinfo", f"160000,{goc},{duong}")
    git(kho, "commit", "-q", "-m", "gitlink")
    (kho / duong).mkdir(parents=True, exist_ok=True)
    return git(kho, "rev-parse", "HEAD").stdout.decode().strip()


@ca
def t20v_kiem_re_gitlink_ho_so_do():
    """Cross-review luot 10 (`kiem-re-cua-fail-close-chua-co-ca`, cua gitlink THEM MOI): tree entry mode 160000 duoi allowlist;
    checkout khong init submodule de lai THU MUC rong (git cuc bo: do; actions/checkout: theo tai lieu, chua do tren runner).
    `kiem_loai_tep` chi hoi symlink; `kiem_yaml`/`kiem_lease` coi
    `not is_file()` la DA XOA (ke ca ten `.yaml`); `--check` khong co noi dung, numstat dem duoc dong (khong ra `-`).
    Chot: mode TRONG GIT."""
    m = nap_module()
    # WP748 r6/g6: ten khong duoi tung la `con` — ten THIET BI danh rieng tren Windows, git tu choi (`Invalid path`) => fixture
    # HONG o ha tang; doi ten khac van giu dung dieu do (ten khong duoi `.yaml` duoi allowlist).
    for duong in ("ops/land/zz.yaml", "ops/specs/conl"):
        with kho_that(nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
            dau2 = _commit_gitlink(kho, goc, duong)
            bang(git(kho, "ls-tree", dau2, "--", duong).stdout.decode().startswith("160000 commit "),
                 f"fixture vo hieu: {duong} phai la gitlink")
            bang(m.kiem_yaml({duong}, kho) == [] and m.kiem_loai_tep({duong}, kho) == []
                 and m.kiem_nhi_phan(env_pr(goc=goc, dau=dau2), chay_that, kho) == []
                 and git(kho, f"--attr-source={goc}", "diff", "--check", f"{goc}...{dau2}", kiem=False).returncode == 0,
                 f"fixture vo hieu ({duong}): moi chot doc dia/noi dung phai cung KHONG thay gitlink (khong thi ca nay khong do gi)")
            rc, log = kiem_re(m, kho, goc, dau2)
            bang(rc == 1 and "mode 160000, A" in log and duong in log, f"{duong}: gitlink ho so phai DO kiem-re: rc={rc}: {log}")


@ca
def t20w_kiem_re_tep_ho_so_doi_thanh_gitlink_do():
    """Luot 10, cua DOI KIEU (git bao `T`, khong phai `A`): tep ho so da co o goc bi thay bang gitlink cung ten."""
    m = nap_module()
    with kho_that(nen={"README.md": "x\n", "ops/land/a.yaml": "a: 1\n"}, nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
        dau2 = _commit_gitlink(kho, goc, "ops/land/a.yaml")
        raw = git(kho, "diff", "--raw", "--no-abbrev", goc, dau2, "--", "ops/land/a.yaml").stdout.decode()
        bang(raw.startswith(":100644 160000 ") and raw.split("\t")[0].endswith(" T"), f"fixture vo hieu: phai la doi kieu T: {raw!r}")
        bang(m.kiem_yaml({"ops/land/a.yaml"}, kho) == [], "fixture vo hieu: kiem_yaml phai coi thu muc rong la da xoa")
        rc, log = kiem_re(m, kho, goc, dau2)
        bang(rc == 1 and "mode 160000, T" in log and "ops/land/a.yaml" in log, f"tep doi thanh gitlink phai DO kiem-re: rc={rc}: {log}")


@ca
def t20x_kiem_re_symlink_tren_nen_khong_symlink_do():
    """Luot 10, cua SYMLINK TREN DIA LA TEP THUONG: `core.symlinks=false` (mac dinh Git for Windows theo tai lieu, chua do;
    gate-ops chay Windows khi ma tran co `windows-latest`)
    checkout symlink thanh tep thuong chua duong dich => `kiem_loai_tep` (doc dia) KHONG thay. Mode trong git van la 120000."""
    m = nap_module()
    duong = "ops/land/l.yaml"
    with kho_that(nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
        (kho / duong).parent.mkdir(parents=True, exist_ok=True)
        (kho / duong).symlink_to("../../README.md")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "symlink")
        dau2 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        (kho / duong).unlink()
        git(kho, "-c", "core.symlinks=false", "checkout", "--", duong)
        bang((kho / duong).is_file() and not (kho / duong).is_symlink() and m.kiem_loai_tep({duong}, kho) == [],
             "fixture vo hieu: core.symlinks=false phai checkout symlink thanh tep thuong ma kiem_loai_tep khong thay")
        loi, che_do = kiem_mode_va_phan_loai(m, kho, goc, dau2)
        # wp1113: bo phan loai dua symlink ve DAY_DU truoc; chot `kiem_mode_git` do THANG de khong bi lop ay che.
        bang(any("mode 120000" in x and duong in x for x in loi), f"symlink (dia la tep thuong) phai DO kiem_mode_git: {loi}")
        bang(che_do == "day_du", f"wp1113: symlink duoi allowlist phai ve DAY_DU, duoc {che_do!r}")


@ca
def t20y_kiem_re_mode_755_va_tep_thanh_thu_muc_dat():
    """Doi chung cua `kiem_mode_git` (khong chan oan): 100755 la tep thuong; tep ho so doi thanh THU MUC cung ten la `D` cho
    tep cu + `A` 100644 cho tep con — ca hai phai DAT."""
    m = nap_module()
    with kho_that(nen={"README.md": "x\n", "ops/land/a.md": "a\n"}, nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
        (kho / "ops/land/a.md").chmod(0o755)
        git(kho, "add", "-A")
        # WP748 r6/g6: Windows `core.filemode` tat => `chmod` khong vao index; dat bit thuc thi THANG trong index (moi nen).
        git(kho, "update-index", "--chmod=+x", "ops/land/a.md")
        git(kho, "commit", "-q", "-m", "755")
        dau2 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        bang(git(kho, "ls-tree", dau2, "--", "ops/land/a.md").stdout.decode().startswith("100755 "), "fixture vo hieu: phai la 100755")
        loi, che_do = kiem_mode_va_phan_loai(m, kho, goc, dau2)
        bang(loi == [], f"doi chung: tep ho so 100755 la tep thuong, kiem_mode_git phai DAT: {loi}")
        bang(che_do == "day_du", f"wp1113: tep 100755 duoi allowlist phai ve DAY_DU o bo phan loai, duoc {che_do!r}")
    with kho_that(nen={"README.md": "x\n", "ops/land/a.md": "a\n"}, nhanh_pr={"ops/land/a.md": None}) as (kho, goc, _d):
        viet(kho, "ops/land/a.md/x.md", "x\n")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "tep thanh thu muc")
        dau2 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        rc, log = kiem_re(m, kho, goc, dau2)
        bang(rc == 0, f"doi chung: tep ho so doi thanh thu muc cung ten KHONG phai gitlink, phai DAT: rc={rc}: {log}")


@ca
def t20z_kiem_re_git_co_tep_ma_dia_khong_co_do():
    """Luot 10, cua GIT CO - DIA KHONG: merge ref noi `ops/land/x.yaml` la tep thuong nhung checkout khong co no (va cham ten
    khong phan biet hoa thuong, checkout thua...). `kiem_yaml` coi `not is_file()` la da xoa => bo qua trong im lang."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: [1, 2\n"}) as (kho, goc, dau):
        (kho / "ops/land/x.yaml").unlink()
        bang(m.kiem_yaml({"ops/land/x.yaml"}, kho) == [], "fixture vo hieu: kiem_yaml phai bo qua tep vang tren dia")
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "tren dia KHONG phai tep thuong" in log and "ops/land/x.yaml" in log,
             f"git co ma dia khong co phai DO kiem-re: rc={rc}: {log}")


@ca
def t20za_kiem_mode_git_doc_du_ba_cap():
    """Luot 10, cua CAP DIFF: duong dan co trong merge ref ma khong co trong head (va nguoc lai) — moi cap (`goc...dau`,
    `goc -> cay merge-tree`, `goc -> merge ref`) la mot cua rieng. Cung MOT duong dan o ca ba cap (tap khop), chi MOT cap
    mang mode 160000: bo cap do thi khong con gi DO."""
    m = nap_module()
    duong = "ops/land/g"
    thuong, gl = raw_ghi(("100644", "M", duong)), raw_ghi(("160000", "T", duong))
    with _cay_tam({duong: "g\n"}) as kho:   # dia CO tep thuong: chot dia cua cap merge ref khong xen vao phep do
        for cap, ten in (("ba_cham", "ba cham"), ("cay", "goc -> cay merge-tree"), ("hop", "goc -> merge ref")):
            raw = {k: (0, gl if k == cap else thuong) for k in ("ba_cham", "cay", "hop")}
            loi = m.kiem_mode_git(env_pr(), chay_gia(raw=raw), kho, {duong})
            bang(len(loi) == 1 and f"cap {ten}" in loi[0] and "mode 160000" in loi[0], f"{ten}: gitlink chi o cap nay phai DO: {loi}")
        raw = {k: (0, b"") for k in ("ba_cham", "cay")}
        raw["hop"] = (0, raw_ghi(("160000", "A", duong)))
        loi = m.kiem_mode_git(env_pr(), chay_gia(raw=raw), kho, {duong})
        bang(any("cap goc -> merge ref" in x for x in loi), f"gitlink CHI o merge ref (khong o head) phai DO: {loi}")


@ca
def t20zb_kiem_mode_git_khong_do_duoc_thi_do():
    """Luot 10: moi cach `kiem_mode_git` KHONG DO DUOC (git nem/loi, dau ra cut/le/ban ghi la, trang thai la, tap lech) => DO."""
    m = nap_module()
    d = "ops/land/a.md"
    tot = raw_ghi(("100644", "M", d))
    kich_ban = (
        ("merge-tree nem", dict(merge_tree=SuDoGia("mt")), "merge-tree (kiem mode) nem"),
        ("merge-tree rc=1", dict(merge_tree=(1, (CAY_GIA + "\n").encode())), "merge-tree (kiem mode) rc=1"),
        ("merge-tree dau ra la", dict(merge_tree=(0, b"khong-phai-sha\n")), "merge-tree (kiem mode) rc=0"),
        ("raw nem", dict(raw={"ba_cham": SuDoGia("raw")}), "nem SuDoGia"),
        ("raw rc=128", dict(raw={"ba_cham": (128, tot)}), "rc=128"),
        ("raw cut", dict(raw={"ba_cham": (0, tot[:-1])}), "dau ra cut"),
        ("raw le", dict(raw={"ba_cham": (0, tot + b":100644 100644\0")}), "so muc le"),
        ("raw dau ghi la", dict(raw={"ba_cham": (0, b":100644 100644 xx yy M\0" + d.encode() + b"\0")}), "ban ghi la"),
        ("raw trang thai U", dict(raw={"ba_cham": (0, raw_ghi(("100644", "U", d)))}), "ban ghi la"),
        ("raw trung duong", dict(raw={"ba_cham": (0, tot + tot)}), "ban ghi la"),
        ("D mode khac 0", dict(raw={"ba_cham": (0, raw_ghi(("160000", "D", d)))}), "mode 160000, D"),
        ("tap lech", dict(raw={"ba_cham": (0, tot + raw_ghi(("100644", "A", "ops/land/them.md")))}), "lech tap da phan loai"),
        # Cross-review luot 11 (`kiem-mode-git-chot-khong-rang`): chieu NGUOC cua chot tap — duong dan da phan loai ma KHONG cap
        # `--raw` nao liet ke thi mode cua no KHONG duoc kiem; va `D` mang mode tep thuong (khong phai 000000) la ban ghi hong.
        ("tap thieu", dict(raw={"ba_cham": (0, b""), "cay": (0, b"")}), "lech tap da phan loai"),
        ("D mode tep thuong", dict(raw={"ba_cham": (0, raw_ghi(("100644", "D", d)))}), "mode 100644, D"),
        # Luot 12 (liet ke het chot cua `_doc_raw`/`kiem_mode_git`, moi chot mot dot bien rieng): stdout KHONG phai bytes ma
        # `bytes()` van nhan (memoryview) => chot kieu la thu DUY NHAT chan; duong dan RONG trong ban ghi; bo qua loi cua mot cap.
        ("raw stdout khong phai bytes", dict(raw={"ba_cham": (0, memoryview(tot))}), "--raw " + GOC_A + "..." + GOC_B + " rc=0"),
        ("merge-tree stdout khong phai bytes", dict(merge_tree=(0, memoryview((CAY_GIA + "\n").encode()))), "merge-tree (kiem mode) rc=0"),
        ("raw duong rong", dict(raw={"ba_cham": (0, tot.split(b"\0")[0] + b"\0\0")}), "ban ghi la"),
        # Cross-review luot 12: dau ghi co DUOI THUA sau trang thai (chot `fullmatch`); mode moi 000000 ma KHONG phai `D`
        # (ve `trang_thai == "D"` cua nhanh bo qua xoa — ve `mode == "000000"` da co `mode_git_xoa_bo_kiem_mode`).
        ("raw dau ghi duoi thua", dict(raw={"ba_cham": (0, raw_ghi(("100644", "Mx", d)))}), "ban ghi la"),
        ("A mode 000000", dict(raw={"ba_cham": (0, raw_ghi(("000000", "A", d)))}), "mode 000000, A"),
    )
    for ten, kw, can in kich_ban:
        kw.setdefault("raw", {})
        kw["raw"] = {"ba_cham": (0, tot), "cay": (0, tot), "hop": (0, b""), **kw["raw"]}
        try:
            loi = m.kiem_mode_git(env_pr(), chay_gia(**kw), ROOT_THAT, {d})
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: git nem ma kiem_mode_git KHONG bat: {e}") from e
        bang(loi and any(can in x for x in loi), f"{ten}: phai DO voi '{can}', duoc {loi}")
    bang(m.kiem_mode_git(env_pr(), chay_gia(raw={"ba_cham": (0, tot), "cay": (0, tot), "hop": (0, b"")}), ROOT_THAT, {d}) == [],
         "doi chung: ba cap sach, tap khop phai DAT")


@ca
def t20zd_kiem_mode_git_dia_la_symlink_do():
    """Luot 12: chot DIA cua cap `goc -> merge ref` co HAI ve — `not is_file()` (t20z) va `is_symlink()`. Symlink tro toi tep
    thuong co `is_file()` DUNG nen chi ve `is_symlink()` chan; o muc `kiem-re` ve ay trung voi `kiem_loai_tep` (t20n/t20q), nen
    phep do nay goi THANG `kiem_mode_git` de ve ay co rang rieng theo dung hop dong docstring ("tren dia phai LA tep thuong")."""
    m = nap_module()
    duong = "ops/land/s.md"
    tot = raw_ghi(("100644", "M", duong))
    with _cay_tam({"ops/land/that.md": "t\n"}) as kho:
        (kho / duong).symlink_to("that.md")   # nhu t20n/t20q/t20x: khong tha im lang khi nen khong tao duoc symlink
        bang((kho / duong).is_file(), "fixture vo hieu: symlink phai tro toi tep thuong (is_file DUNG)")
        loi = m.kiem_mode_git(env_pr(), chay_gia(raw={k: (0, tot) for k in ("ba_cham", "cay", "hop")}), kho, {duong})
        bang(len(loi) == 1 and "tren dia KHONG phai tep thuong" in loi[0], f"git noi tep thuong ma dia la symlink phai DO: {loi}")


@ca
def t20ze_kiem_re_ten_tep_khong_utf8_dat():
    """Cross-review luot 12: bo phan loai giai ma `-z` bang `surrogateescape` nen ten tep KHONG phai UTF-8 duoi allowlist di
    duong nhanh; `_doc_raw` phai giai ma CUNG cach, khong thi `kiem_mode_git` nem UnicodeDecodeError (traceback, DO oan).
    Windows (WP748 r6/g6): `os.fsdecode` o do giai ma CHAT nen khong dung duoc ten qua cay lam viec; commit dung bang plumbing
    (`update-index -z --index-info` nhan BYTE ten tu stdin) va tep dia mang dung ten `surrogateescape` ma san pham se hoi."""
    m = nap_module()
    ten_b = b"ops/specs/t\xff.md"
    ten = ten_b.decode("utf-8", "surrogateescape")   # = os.fsdecode tren posix
    with kho_that(nhanh_pr=None if os.name == "nt" else {ten: "# s\n"}) as (kho, goc, dau):
        if os.name == "nt":
            def vao(du_lieu, *doi):
                r = subprocess.run(["git", "-c", "commit.gpgsign=false", *doi], cwd=kho, input=du_lieu, capture_output=True,
                                   env=_env_git())
                if r.returncode:
                    raise RuntimeError(f"ha tang: git {' '.join(doi)} rc={r.returncode}: {r.stderr[:300]!r}")
                return r.stdout.strip()
            blob = vao(b"# s\n", "hash-object", "-w", "--stdin")
            vao(b"100644 " + blob + b"\t" + ten_b + b"\0", "update-index", "-z", "--index-info")
            git(kho, "commit", "-q", "-m", "ten khong utf8")
            dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            viet(kho, ten, "# s\n")
        raw = git(kho, "diff", "--raw", "-z", "--no-abbrev", f"{goc}...{dau}").stdout
        bang(b"t\xff.md" in raw, f"fixture vo hieu: ten tep phai giu byte khong UTF-8: {raw!r}")
        try:
            rc, log = kiem_re(m, kho, goc, dau)
        except UnicodeError as e:   # CHI loi giai ma — dung dieu ca nay do; loi khac van la HONG (khong cap tin dung)
            raise TinHieuChotCa(f"kiem-re nem {type(e).__name__} tren ten tep khong UTF-8: {e}") from e
        bang(rc == 0, f"PR ten tep khong UTF-8 phai DAT kiem-re: rc={rc}: {log}")


@ca
def t20zf_kiem_re_symlink_doi_thanh_tep_thuong_dat():
    """Cross-review luot 13 (`kiem-mode-git-chot-khong-rang`, nhanh CHAP NHAN cua ve `trang_thai == "D" or mode not in
    MODE_THUONG`): trang thai `T` voi mode moi 100644 (symlink tren nen -> tep thuong trong PR) LA tep thuong theo git => DAT.
    Khong co ca nay thi dot bien coi moi `T` la loi (DO oan mot PR hop le) song qua moi ca."""
    m = nap_module()
    with kho_that() as (kho, _goc, _dau):
        git(kho, "checkout", "-q", "main")
        (kho / "ops" / "specs").mkdir(parents=True, exist_ok=True)
        (kho / "ops" / "specs" / "that.md").write_text("# t\n", encoding="utf-8")
        (kho / "ops" / "specs" / "x.md").symlink_to("that.md")   # nhu t20n/t20q/t20x: khong tha im lang khi nen khong tao duoc symlink
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "nen co symlink")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "-b", "pr2")
        (kho / "ops" / "specs" / "x.md").unlink()
        (kho / "ops" / "specs" / "x.md").write_text("# x\n", encoding="utf-8")
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "symlink thanh tep thuong")
        dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        raw = git(kho, "diff", "--raw", "--no-abbrev", f"{goc}...{dau}").stdout.decode()
        bang(re.search(r"^:120000 100644 [0-9a-f]+ [0-9a-f]+ T\tops/specs/x\.md$", raw, re.M) is not None,
             f"fixture vo hieu: phai la doi kieu T 120000 -> 100644: {raw!r}")
        loi, che_do = kiem_mode_va_phan_loai(m, kho, goc, dau)
        bang(loi == [], f"symlink -> tep thuong (T, 100644) phai DAT kiem_mode_git: {loi}")
        bang(che_do == "day_du", f"wp1113: doi mode tren spec da co phai ve DAY_DU, duoc {che_do!r}")


@ca
def t20zg_kiem_re_o_chap_nhan_con_lai_dat():
    """Luot 14 (`kiem-mode-git-chot-khong-rang`, tu liet ke nhanh CHAP NHAN theo trang thai x mode moi): cac o chua co ca git
    that ghim — `A` 100755 (tep ho so MOI co bit thuc thi), `M` 100644 (sua noi dung tep thuong), `T` 120000 -> 100755
    (symlink tren nen -> tep thuc thi). Ca ba LA tep thuong theo git => DAT. Moi o mot dot bien rieng coi DUNG o do la loi."""
    m = nap_module()
    with kho_that() as (kho, _goc, _dau):
        git(kho, "checkout", "-q", "main")
        (kho / "ops" / "specs").mkdir(parents=True, exist_ok=True)
        (kho / "ops" / "specs" / "that.md").write_text("# t\n", encoding="utf-8")
        (kho / "ops" / "specs" / "sua.md").write_text("# a\n", encoding="utf-8")
        (kho / "ops" / "specs" / "y.md").symlink_to("that.md")   # nhu t20zf: khong tha im lang khi nen khong tao duoc symlink
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "nen")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        git(kho, "checkout", "-q", "-b", "pr3")
        (kho / "ops" / "specs" / "sua.md").write_text("# b\n", encoding="utf-8")
        (kho / "ops" / "specs" / "y.md").unlink()
        (kho / "ops" / "specs" / "y.md").write_text("# y\n", encoding="utf-8")
        (kho / "ops" / "specs" / "y.md").chmod(0o755)
        (kho / "ops" / "specs" / "moi.md").write_text("# m\n", encoding="utf-8")
        (kho / "ops" / "specs" / "moi.md").chmod(0o755)
        git(kho, "add", "-A")
        # WP748 r6/g6: nhu t20y — Windows `core.filemode` tat, dat bit thuc thi THANG trong index (moi nen).
        git(kho, "update-index", "--chmod=+x", "ops/specs/y.md", "ops/specs/moi.md")
        git(kho, "commit", "-q", "-m", "ba o chap nhan")
        dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        raw = git(kho, "diff", "--raw", "--no-abbrev", "--no-renames", f"{goc}...{dau}").stdout.decode()
        for mau, o in ((r"^:000000 100755 [0-9a-f]+ [0-9a-f]+ A\tops/specs/moi\.md$", "A 100755"),
                       (r"^:100644 100644 [0-9a-f]+ [0-9a-f]+ M\tops/specs/sua\.md$", "M 100644"),
                       (r"^:120000 100755 [0-9a-f]+ [0-9a-f]+ T\tops/specs/y\.md$", "T 120000 -> 100755")):
            bang(re.search(mau, raw, re.M) is not None, f"fixture vo hieu: thieu o {o}: {raw!r}")
        loi, che_do = kiem_mode_va_phan_loai(m, kho, goc, dau)
        bang(loi == [], f"A 100755 / M 100644 / T -> 100755 deu la tep thuong, phai DAT kiem_mode_git: {loi}")
        bang(che_do == "day_du", f"wp1113: 100755 / sua spec da co phai ve DAY_DU, duoc {che_do!r}")


# LUAT (lop `kiem-mode-git-chot-khong-rang`, dong theo CAU TRUC o luot 14): bang quyet dinh DAY DU cua `kiem_mode_git` tren
# (trang thai, mode MOI). San pham chi quyet theo hai truong nay, nen tich duoi day la TOAN BO khong gian dau vao cua nhanh quyet
# dinh. CHI bay o CHAP NHAN; moi o con lai TU CHOI. Day la luat cua bo test, KHONG doc lai tu ma duoi do.
TRANG_THAI_BANG = ("A", "M", "T", "D")
MODE_BANG = ("000000", "100644", "100755", "120000", "160000")
O_CHAP_NHAN = frozenset({("A", "100644"), ("A", "100755"), ("M", "100644"), ("M", "100755"),
                         ("T", "100644"), ("T", "100755"), ("D", "000000")})


@ca
def t20zh_kiem_mode_git_bang_quyet_dinh_day_du():
    """Cross-review luot 14 (`kiem-mode-git-chot-khong-rang`, LAN THU 4 — chu kho chot: dong bang MOT ca bang quyet dinh roi
    DUNG lop): duyet TOAN BO {A,M,T,D} x {000000,100644,100755,120000,160000} = hai muoi o qua `kiem_mode_git` voi ban ghi `--raw`
    gia (cung dang byte voi git that — t20zf/t20zg ghim dang ay tren git that) o CA BA cap. O CHAP NHAN ⇒ khong loi; o TU CHOI
    ⇒ DUNG ba loi, moi cap mot loi, moi loi neu dung `mode <mode>, <trang thai>`.
    Bay o git KHONG sinh duoc van nam trong bang, ky vong TU CHOI (ban ghi hong ⇒ fail-close): `A`/`M`/`T` voi mode moi 000000
    (chi `D` co mode moi 000000) va `D` voi mode moi khac 000000 (git luon ghi 000000 cho phia moi cua `D`). Muoi ba o con lai
    git sinh duoc (bay CHAP NHAN; sau TU CHOI: A/M/T x 120000/160000 — them, doi dich/nang con tro, doi kieu thanh symlink/gitlink).
    Kich thuoc va phan ra ay (hai muoi = bay + muoi ba; muoi ba = bay + sau) do o dong `ha tang bang` cua chinh ca nay.
    Moi o co mot dot bien LAT RIENG (`mode_git_lat_o_*`, sinh tu chinh bang nay), cong dot bien mien tru trang thai `M` (dot bien
    X1 cua reviewer luot 14, SONG SOT toan suite truoc ca nay) — ca nay la dich DUY NHAT cua tat ca."""
    m = nap_module()
    duong = "ops/land/g"
    cap_mong = {"ba cham", "goc -> cay merge-tree", "goc -> merge ref"}
    sai = []
    with _cay_tam({duong: "g\n"}) as kho:   # dia CO tep thuong: chot dia cua cap merge ref khong xen vao phep do
        for tt in TRANG_THAI_BANG:
            for mode in MODE_BANG:
                ghi = raw_ghi((mode, tt, duong))
                loi = m.kiem_mode_git(env_pr(), chay_gia(raw={k: (0, ghi) for k in ("ba_cham", "cay", "hop")}), kho, {duong})
                if (tt, mode) in O_CHAP_NHAN:
                    if loi != []:
                        sai.append(f"({tt}, {mode}) phai CHAP NHAN, duoc {loi}")
                    continue
                cap = {k.group(1) for k in (re.search(rf"\(mode {mode}, {tt}, cap ([^)]+)\)", x) for x in loi) if k}
                if not (len(loi) == 3 and cap == cap_mong):
                    sai.append(f"({tt}, {mode}) phai TU CHOI o DUNG ba cap, duoc {loi}")
    tich = {(t, x) for t in TRANG_THAI_BANG for x in MODE_BANG}
    khong_sinh = {(t, "000000") for t in TRANG_THAI_BANG if t != "D"} | {("D", x) for x in MODE_BANG if x != "000000"}
    bang(len(tich) == 20 and O_CHAP_NHAN < tich and khong_sinh < tich and not (khong_sinh & O_CHAP_NHAN)
         and (len(khong_sinh), len(tich - khong_sinh), len(O_CHAP_NHAN), len(tich - khong_sinh - O_CHAP_NHAN)) == (7, 13, 7, 6),
         "ha tang bang: tich phai du 20 o, moi o chap nhan thuoc tich, phan ra 7 o git khong sinh + 13 o sinh duoc "
         "(7 chap nhan + 6 tu choi) phai khop docstring")
    bang(not sai, f"bang quyet dinh kiem_mode_git lech {len(sai)} o: {sai}")


@ca
def t20zc_kiem_re_doi_ten_tep_ho_so_dat():
    """Cross-review luot 11 (`kiem-mode-git-chot-khong-rang`): `git diff` mac dinh DO doi ten (`diff.renames`), ban ghi `--raw`
    khi do la `R100` kem HAI duong dan => `_doc_raw` bao dau ra hong. `--no-renames` la dieu kien de PR doi ten tep ho so
    (thao tac hop le) khong DO OAN o required check; khong ca nao khoa co ay."""
    m = nap_module()
    with kho_that(nen={"README.md": "x\n", "ops/land/a.yaml": "a: 1\nb: 2\n"},
                  nhanh_pr={"ops/land/a.yaml": None, "ops/land/b.yaml": "a: 1\nb: 2\n"}) as (kho, goc, dau):
        raw = git(kho, "diff", "--raw", "--no-abbrev", f"{goc}...{dau}").stdout.decode()
        bang(" R100\t" in raw, f"fixture vo hieu: git diff mac dinh phai do doi ten (R100): {raw!r}")
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0, f"PR doi ten tep ho so phai DAT kiem-re: rc={rc}: {log}")


@ca
def t20q_kiem_re_symlink_hop_le_moi_duoi_do():
    """Cross-review luot 8: docstring khai chan MOI symlink "treo hay khong"; t20n chi co symlink TREO duoi `.md`."""
    m = nap_module()
    for ten, duong in (("hop le .md", "ops/reviews/hop-le.md"), ("hop le .yaml", "ops/land/l.yaml")):
        with kho_that(nhanh_pr={"ops/specs/S.md": "# s\n"}) as (kho, goc, dau):
            _symlink(kho / duong, "../../README.md")
            bang((kho / duong).exists(), f"fixture vo hieu: {duong} phai la symlink HOP LE")
            git(kho, "add", "-A")
            git(kho, "commit", "-q", "-m", "symlink")
            dau2 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            rc, log = kiem_re(m, kho, goc, dau2)
            bang(rc == 1 and "tep ho so la symlink" in log, f"{ten}: symlink phai DO kiem-re: rc={rc}: {log}")


# Lop `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca` (cross-review luot 8b, P2): moi DUONG VAO mot nhanh rieng cua t20zi, moi nhanh mot
# dot bien rieng chi nhanh ay bat. Symlink HOP LE co san tren goc (vao qua PR day du); PR ho so chi XOA => symlink TREO ngoai diff.
SYMLINK_GOC = {   # duong symlink -> dich (tuong doi thu muc cha cua symlink)
    "docs/l1.md": "../ops/land/D1.md",                      # E1: ngoai allowlist, dich la TEP
    "docs/tm": "../ops/land/tm",                            # E1b: ngoai allowlist, dich la THU MUC (os.walk xep symlink treo vao TEP)
    "ops/land/l3.md": "../land/D3.md",                      # E3: DUOI allowlist nhung KHONG trong diff
    "docs/xuyen.md": ("../ops/land/qua/q.md" if sys.platform == "win32" else "../ops/land/qua/../../../README.md"),  # E4: dich ngoai ho so, DUONG DI xuyen thu muc ho so
    ".claude/l5.md": "../ops/land/D5.md",                   # E5: trong thu muc CHAM (t82 chep ca thu muc cham, tru .git)
}
NHANH_XOA = {   # nhanh PR -> (lenh git rm, symlink phai bi bao TREO)
    "e1-xoa-dich-tep": (("ops/land/D1.md",), "docs/l1.md"),
    "e1b-xoa-thu-muc-dich": (("-r", "ops/land/tm"), "docs/tm"),
    "e3-xoa-dich-trong-allowlist": (("ops/land/D3.md",), "ops/land/l3.md"),
    "e4-xoa-thu-muc-tren-duong-di": (("-r", "ops/land/qua"), "docs/xuyen.md"),
    "e5-xoa-dich-cua-thu-muc-cham": (("ops/land/D5.md",), ".claude/l5.md"),
}


@ca
def t20zi_kiem_re_symlink_treo_ngoai_diff_do():
    """Cross-review luot 8b (P2 `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca`): `kiem_loai_tep`/`kiem_mode_git` chi nhin duong dan DOI,
    con `t82` (bi bo o duong nhanh) `copytree` CA cay va theo symlink. Do tren HEAD 680301261e TRUOC khi va (rig kho tam, hai ve mot
    lenh): ca nam nhanh duoi deu `kiem-re rc=0` va `t82 rc=1 shutil.Error`. Doi chung (PR sua tep KHAC; symlink treo CHUA THEO DOI
    trong `.git/`, `__pycache__/`, `*.pyc` — t82 bo qua chung) phai DAT. Khong phai duong vao (do, khong co delta): dich doi tu
    tep thanh THU MUC (t82 van chep duoc, rc=0); ten trung tep ma t82 GHI vao ban sao (`ops/leases/hong.yaml/` la thu muc) —
    `kiem-re` DA DO nho ca du lieu t23 (glob `*.yaml`). E1b dung chung duong voi E1 (symlink treo luon nam trong danh sach TEP
    cua `os.walk`), nen khong co dot bien rieng."""
    m = nap_module()
    nen = {"README.md": "x\n", "ops/land/E.md": "# e\n", "ops/land/D1.md": "# 1\n", "ops/land/tm/a.md": "a\n",
           "ops/land/D3.md": "# 3\n", "ops/land/qua/q.md": "q\n", "ops/land/D5.md": "# 5\n", "ops/land/x.yaml": "a: 1\n"}
    with kho_that(nen=nen) as (kho, _a, _h):
        git(kho, "checkout", "-q", "main")
        for duong, dich in SYMLINK_GOC.items():
            _symlink(kho / duong, dich, target_is_directory=(duong == "docs/tm"))
        # WP748 r6/g6 (do tai 397fc2a tren Windows native): Windows giai `..` trong dich symlink theo TU VUNG nen E4 o tren
        # khong phan biet duoc nhan voi tu vung, dot bien `symlink_treo_doc_tu_vung` SONG SOT. Nen chung chung cho moi nen:
        # symlink TUONG DOI `ops/land/sub/l -> ../Y.md` HOP LE, toi qua bi danh thu muc `ops/specs/bd -> ../land/sub`. Nhan
        # giai dich theo thu muc VAT LY cua symlink (land) => ton tai; ghep tu vung theo duong bi danh (specs) => khong ton tai
        # => ban tu vung DO OAN o doi chung.
        _symlink(kho / "ops" / "land" / "sub" / "l", "../Y.md")
        viet(kho, "ops/land/Y.md", "y\n")
        _symlink(kho / "ops" / "specs" / "bd", "../land/sub", target_is_directory=True)
        git(kho, "add", "-A")
        git(kho, "commit", "-q", "-m", "PR day du: symlink hop le")
        goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        bang(all((kho / d).is_symlink() and (kho / d).exists() for d in SYMLINK_GOC),
             "fixture vo hieu: moi symlink tren goc phai HOP LE (khong thi ca nay do mot cay da hong san)")
        qua_bd = kho / "ops" / "specs" / "bd" / "l"
        bang(os.path.exists(qua_bd) and not os.path.exists(os.path.normpath(os.path.join(qua_bd.parent, os.readlink(qua_bd)))),
             "fixture vo hieu: symlink qua bi danh phai HOP LE theo nhan nhung TREO theo ghep tu vung")
        git(kho, "checkout", "-q", "-b", "doi-chung", goc)
        viet(kho, "ops/land/E.md", "# e2\n")
        git(kho, "commit", "-q", "-am", "PR ho so sua tep khac")
        dau0 = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
        rac = (kho / ".git" / "zz-treo", kho / "docs" / "__pycache__" / "zz", kho / "docs" / "zz.pyc")
        for p in rac:
            _symlink(p, "khong-co-dich")
        try:
            rc0, log0 = kiem_re(m, kho, goc, dau0)
        finally:
            for p in rac:
                p.unlink()
        bang(rc0 == 0, f"doi chung (symlink van hop le; rac treo dung cho t82 bo qua) phai DAT: rc={rc0}: {log0}")
        for nhanh, (rm, mong) in NHANH_XOA.items():
            git(kho, "checkout", "-q", "-b", nhanh, goc)
            git(kho, "rm", "-q", *rm)
            git(kho, "commit", "-q", "-m", "PR ho so xoa")
            dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            bang(phan_loai_that(m, kho, goc, dau)[0] == m.DUONG_NHANH, f"fixture vo hieu ({nhanh}): PR phai ra duong nhanh")
            bang(mong not in git(kho, "diff", "--name-only", f"{goc}...{dau}").stdout.decode().split("\n")
                 and os.path.islink(kho / mong) and not os.path.exists(kho / mong),
                 f"fixture vo hieu ({nhanh}): {mong} phai TREO tren dia ma KHONG nam trong diff")
            rc, log = kiem_re(m, kho, goc, dau)
            treo = [d for d in log.splitlines() if "symlink TREO trong cay" in d]
            bang(rc == 1 and len(treo) == 1 and repr(mong) in treo[0],
                 f"{nhanh}: symlink {mong!r} treo NGOAI diff phai DO kiem-re, dung mot dong: rc={rc}: {log}")


def loi_goi_copytree_t82(nguon):
    """(mau bo qua | None, [ly do lech]) cua loi goi `copytree` DUY NHAT trong ham `t82_*` cua `nguon`. Danh sach CHO PHEP
    cach goi: dung hai doi so vi tri (nguon, dich), khong doi so sao, dung mot tu khoa `ignore=` la `ignore_patterns(<hang>...)`.
    Moi tham so khac (`symlinks`, `ignore_dangling_symlinks`, `copy_function`, `**`, doi so vi tri thu ba = `symlinks`...) doi
    ngu nghia ma `kiem_symlink_treo_ca_cay` mo phong (theo symlink, vap o symlink treo, mo va doc tung tep) nen la LECH."""
    cay = ast.parse(nguon)
    t82 = [n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name.startswith("t82_")]
    if len(t82) != 1:
        return None, [f"phai co dung mot ham t82_, thay {len(t82)}"]
    chep = [n for n in ast.walk(t82[0]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "copytree"]
    if len(chep) != 1:
        return None, [f"t82 phai co dung mot copytree, thay {len(chep)}"]
    goi, lech = chep[0], []
    if len(goi.args) != 2 or any(isinstance(a, ast.Starred) for a in goi.args):
        lech.append(f"doi so vi tri phai DUNG (nguon, dich), khong sao: {ast.unparse(goi)}")
    kw = {k.arg: k.value for k in goi.keywords}
    if set(kw) != {"ignore"}:
        lech.append(f"tu khoa phai DUNG ignore=: {sorted(map(str, kw))}")
    mau = kw.get("ignore")
    if not (isinstance(mau, ast.Call) and getattr(mau.func, "attr", None) == "ignore_patterns" and not mau.keywords
            and all(isinstance(a, ast.Constant) for a in mau.args)):
        return None, lech + [f"ignore= phai la ignore_patterns(<hang>...): {ast.unparse(goi)}"]
    return tuple(a.value for a in mau.args), lech


def mau_bo_qua_t82():
    """Mau bo qua doc tu CHINH `t82` (khong tu san pham): fixture do `t82` bang du lieu cua `t82`."""
    mau, lech = loi_goi_copytree_t82((ROOT_THAT / "ops" / "lease_publish_test.py").read_text(encoding="utf-8"))
    if mau is None:
        raise RuntimeError(f"ha tang: khong doc duoc mau bo qua cua t82: {lech}")
    return mau


def chep_nhu_t82(kho):
    """`copytree` THAT, dung cach goi cua `t82` (khong `symlinks=True`, mau bo qua cua `t82`) => "CHEP_DUOC" hoac "VAP"."""
    dich = Path(tempfile.mkdtemp(prefix="cdn_t82_"))
    try:
        shutil.copytree(kho, dich / "ban", ignore=shutil.ignore_patterns(*mau_bo_qua_t82()))
        return "CHEP_DUOC"
    except shutil.Error:
        return "VAP"
    finally:
        shutil.rmtree(dich, ignore_errors=True)


LOAI_DONG_CAY = (("symlink TREO trong cay", "TREO"), ("VONG symlink thu muc", "VONG"), ("khong phai tep thuong", "LA"))


def phan_dong(loi):
    """[(loai, duong tuong doi)] cua tung dong `kiem_symlink_treo_ca_cay`; dong khong khop loai nao => ("?", dong)."""
    ra = []
    for x in loi:
        loai = next((ten for tien_to, ten in LOAI_DONG_CAY if x.startswith(tien_to)), None)
        ra.append((loai, ast.literal_eval(x.rsplit(": ", 1)[-1])) if loai else ("?", x))
    return ra


def goi_lai_khi_eloop_oan(duong, ham):
    """Goi `ham()`; no nem ELOOP ma `duong` ket thuc bang chuoi `/l` du dai thi goi lai, co tran so lan. Loi khac, duong khac, hay ELOOP lap
    lai toi het tran thi nem nguyen ngoai le. CHI dung cho chot chay tren fixture chuoi symlink.
    Vi sao: nhan Linux cu dem symlink hai lan khi phai phan giai lai mot duong (vd dung luc co mount hay umount tren may), nen duong HOP LE qua
    hon nua gioi han co the ra ELOOP OAN; so do va cach tai hien o #2030, comment 8141102038. Goi lai o tung loi goi he thong vi o do errno con
    nguyen: len toi ket qua cua chot thi loi cua `is_dir` da bi `os.walk` nuot mat errno."""
    for con in reversed(range(5)):
        try:
            return ham()
        except OSError as e:
            so_mat = len(re.search(r"(?:/l)*\Z", str(duong))[0]) // 2
            if e.errno != errno.ELOOP or not con or so_mat < 21:
                raise


class _Muc:
    """`os.DirEntry` that, rieng `is_dir` di qua `goi_lai_khi_eloop_oan`."""
    def __init__(self, muc):
        self._muc = muc

    def is_dir(self):
        return goi_lai_khi_eloop_oan(self._muc.path, lambda: self._muc.is_dir())

    def __getattr__(self, ten):
        return getattr(self._muc, ten)


class _LuotQuet:
    """Ket qua `os.scandir` that; doc tung muc va dong y nhu that, chi boc moi muc bang `_Muc`."""
    def __init__(self, luot):
        self._luot = luot

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self._luot.close()

    def __iter__(self):
        return self

    def __next__(self):
        return _Muc(next(self._luot))


@contextlib.contextmanager
def boc_os():
    """Trong khoi `with`, bon loi goi ma chot dung (`os.stat`, `os.lstat`, MO `os.scandir`, `DirEntry.is_dir`) di qua `goi_lai_khi_eloop_oan`."""
    that = {ten: getattr(os, ten) for ten in ("stat", "lstat", "scandir")}
    with mock.patch.multiple(os, stat=lambda p: goi_lai_khi_eloop_oan(p, lambda: that["stat"](p)),
                             lstat=lambda p: goi_lai_khi_eloop_oan(p, lambda: that["lstat"](p)),
                             scandir=lambda p: _LuotQuet(goi_lai_khi_eloop_oan(p, lambda: that["scandir"](p)))):
        yield


NEN_DIA = {"README.md": "x\n", "ops/specs/E.md": "# e\n", "ops/land/x.yaml": "a: 1\n"}


@ca
def t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82():
    """Hai chot con lai cua `kiem_symlink_treo_ca_cay`: (a) `os.walk` loi (thu muc khong doc duoc) => KHONG DO DUOC, khong nuot;
    (b) tap bo qua phai BANG DUNG tap `t82` bo qua, va CACH GOI `copytree` cua `t82` phai nam trong danh sach cho phep
    (`loi_goi_copytree_t82`) — doc lai tu chinh `ops/lease_publish_test.py` (kho that: ban sao toi thieu cua dot bien chi co
    tep cho). Cross-review luot 17 dong theo lop o luot 18: chot nay mo phong ca `followlinks`, vap o symlink treo lan mo va
    doc tung tep — them BAT KY tham so nao cho `copytree` cua `t82` (khong chi `symlinks=True`) la doi ngu nghia ay. (c) tu
    kiem bo doc cach goi: moi cach goi lech mot mau phai bi bao, cach goi dung thi khong."""
    m = nap_module()
    loi = m.kiem_symlink_treo_ca_cay(Path(tempfile.gettempdir()) / "cdn-khong-ton-tai-4f1c")
    bang(len(loi) == 1 and "KHONG DO DUOC" in loi[0], f"khong duyet duoc cay phai DO (khong nuot loi os.walk), duoc {loi}")
    mau, lech = loi_goi_copytree_t82((ROOT_THAT / "ops" / "lease_publish_test.py").read_text(encoding="utf-8"))
    bang(not lech and mau == tuple(m.BO_QUA_NHU_T82),
         f"tap bo qua lech t82 hoac cach goi copytree cua t82 doi ngu nghia: t82={mau} lech={lech} vs {m.BO_QUA_NHU_T82}")
    khung = 'def t82_x():\n    shutil.copytree({})\n'
    dung = 'HERE.parent, goc, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc")'
    _, lech0 = loi_goi_copytree_t82(khung.format(dung))
    bang(not lech0, f"doi chung: cach goi DUNG nhu t82 khong duoc bi bao lech: {lech0}")
    for ten, doi in (("symlinks", dung + ", symlinks=True"), ("ignore_dangling_symlinks", dung + ", ignore_dangling_symlinks=True"),
                     ("copy_function", dung + ", copy_function=shutil.copy"), ("**", dung + ", **kw"),
                     ("vi tri thu ba", dung.replace("goc, ", "goc, True, ")), ("sao", dung.replace("goc, ", "*goc, "))):
        _, l = loi_goi_copytree_t82(khung.format(doi))
        bang(l, f"cach goi copytree doi ngu nghia ({ten}) phai bi bao LECH: {doi}")


# Lop `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca` (cross-review luot 17 mo lai; luot 18 dong THEO LOP): bat bien la bo duyet cua
# `kiem_symlink_treo_ca_cay` di DUNG nhung duong `t82` di. Moi cho hai ben co the lech la mot ca rieng — `t20zk` bi danh thu
# muc · `t20zl` mau bo qua ap theo ten muc o moi cap · `t20zm` vong · `t20zn` chuoi khong vong · `t20zo` la khong phai tep
# thuong · `t20zj` cach goi copytree cua `t82` — moi chot mot dot bien rieng. Moi fixture tu chung minh `t82` VAP hay CHEP_DUOC
# bang `copytree` THAT voi mau bo qua doc tu CHINH `t82` (`chep_nhu_t82`), roi doi ket qua cua chot KHOP tung dong.
@ca
def t20zk_kiem_re_symlink_treo_qua_bi_danh_thu_muc_do():
    """Cross-review luot 17 (`buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca`, duong vao BI DANH THU MUC): `t82` copytree KHONG
    `symlinks=True` nen THEO symlink thu muc, con `os.walk` mac dinh thi khong. Symlink treo nam trong thu muc ten bi bo qua
    (`*.pyc`, `__pycache__`), chi voi toi qua mot bi danh thu muc TRONG cay => `t82` vap, kiem-re phai DO. Mau bo qua ap len
    TEN MUC cua bi danh, KHONG len ten DICH: moi ten dich mot nhanh con (dot bien ap mau len ten dich chi lam DO dung nhanh ay).
    Doi chung: khong bi danh (ca hai cung bo qua thu muc ay), hoac PR sua tep khac => DAT. Bien the bi danh tro RA NGOAI cay
    cung co che nay; ca rieng can dung mot symlink tro ra ngoai kho tam nen KHONG dung o day — de lai cho phien dieu phoi soan."""
    m = nap_module()
    for ten_tm, co_bi_danh in (("kho.pyc", True), ("__pycache__", True), ("kho.pyc", False)):
        nhan = f"{ten_tm}, bi danh={co_bi_danh}"
        with kho_that(nen={"README.md": "x\n", f"ops/land/{ten_tm}/f.yaml": "a: 1\n", "ops/land/E.md": "# e\n"}) as (kho, _a, _h):
            git(kho, "checkout", "-q", "main")
            (kho / "ops" / "land" / ten_tm / "s").symlink_to("f.yaml")
            if co_bi_danh:
                (kho / "ops" / "land" / "bd").symlink_to(ten_tm)
            git(kho, "add", "-A", "-f")
            git(kho, "commit", "-q", "-m", "PR day du: symlink hop le")
            goc = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            bang(chep_nhu_t82(kho) == "CHEP_DUOC", f"fixture vo hieu ({nhan}): t82 phai chep duoc cay goc")
            git(kho, "checkout", "-q", "-b", "doi-chung", goc)
            viet(kho, "ops/land/E.md", "# e2\n")
            git(kho, "commit", "-q", "-am", "PR ho so sua tep khac")
            rc0, log0 = kiem_re(m, kho, goc, git(kho, "rev-parse", "HEAD").stdout.decode().strip())
            bang(rc0 == 0, f"doi chung ({nhan}, PR sua tep khac) phai DAT: rc={rc0}: {log0}")
            git(kho, "checkout", "-q", "-b", "xoa", goc)
            git(kho, "rm", "-q", f"ops/land/{ten_tm}/f.yaml")
            git(kho, "commit", "-q", "-m", "PR ho so xoa dich")
            dau = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            bang(phan_loai_that(m, kho, goc, dau)[0] == m.DUONG_NHANH, f"fixture vo hieu ({nhan}): PR phai ra duong nhanh")
            bang(chep_nhu_t82(kho) == ("VAP" if co_bi_danh else "CHEP_DUOC"),
                 f"fixture vo hieu ({nhan}): t82 phai vap KHI VA CHI KHI co bi danh")
            rc, log = kiem_re(m, kho, goc, dau)
            treo = [d for d in log.splitlines() if "symlink TREO trong cay" in d]
            if co_bi_danh:
                bang(rc == 1 and len(treo) == 1 and repr("ops/land/bd/s") in treo[0],
                     f"{nhan}: symlink treo chi voi toi qua bi danh thu muc phai DO kiem-re, dung mot dong: rc={rc}: {log}")
            else:
                bang(rc == 0, f"doi chung ({nhan}): khong bi danh thi t82 va kiem-re cung bo qua thu muc ay, phai DAT: rc={rc}: {log}")


@ca
def t20zl_mau_bo_qua_ap_theo_ten_muc_o_moi_cap_nhu_t82():
    """Duong vao THU TU AP MAU BO QUA: `t82` goi `ignore` voi TEN MUC o MOI cap no vao, ke ca cap o sau mot bi danh, va mot bi
    danh mang ten bi bo qua thi `t82` khong theo. Ap hep hon (khong ap sau bi danh, hay theo bi danh ten bi bo qua) la DO oan
    dung cay `t82` chep duoc — chot nay doi DAT tren cay ay. Nhanh: symlink treo trong `sub.pyc/` va `__pycache__/` chi voi
    toi qua bi danh `bd`, `bd2`; bi danh `bd.pyc` va `__pycache__` (ten bi bo qua) tro vao thu muc chua symlink treo."""
    m = nap_module()
    with _cay_tam(NEN_DIA) as kho:
        land = kho / "ops" / "land"
        for tm in ("kho.pyc/sub.pyc", "that/__pycache__", "tm.pyc"):
            (land / tm).mkdir(parents=True)
            (land / tm / "s").symlink_to("khong-co")
        (land / "bd").symlink_to("kho.pyc")
        (land / "bd2").symlink_to("that")
        (land / "bd.pyc").symlink_to("tm.pyc")
        (land / "__pycache__").symlink_to("tm.pyc")
        bang(chep_nhu_t82(kho) == "CHEP_DUOC", "fixture vo hieu: t82 phai chep duoc (moi symlink treo nam duoi ten bi bo qua)")
        loi = m.kiem_symlink_treo_ca_cay(kho)
        bang(loi == [], f"t82 chep duoc thi chot phai DAT (mau bo qua ap theo TEN MUC o moi cap, ke ca sau bi danh): {loi}")


CON_DUYET_CAY = ("import importlib.util, json, sys\n"
                 "s = importlib.util.spec_from_file_location('m', sys.argv[1]); m = importlib.util.module_from_spec(s)\n"
                 "s.loader.exec_module(m); print(json.dumps(m.kiem_symlink_treo_ca_cay(sys.argv[2])))\n")


@ca
def t20zm_vong_symlink_thu_muc_do_va_khong_bung_no():
    """Duong vao VONG: `t82` theo vong toi khi nhan tu choi phan giai duong dan, roi vap; chot phai DO NGAY o bi danh khep
    vong — so danh tinh `(st_dev, st_ino)` voi TO TIEN tren chinh duong dang duyet — khong lap. Nhanh, theo thu tu: (i) doi
    chung bi danh KHONG vong toi thu muc anh em => DAT (so voi "da tham" toan cuc la DO oan); (ii) tu vong `vong -> .`;
    (iii) vong ve GOC `len -> ../..` (so moi thu muc cha la sot); (iv) vong hai buoc qua thu muc anh em; (v) khong lay duoc
    danh tinh mot thu muc => KHONG DO DUOC; (vi) HAI vong ve goc — `t82` khong ket thuc (do ngoai suite tren 41508cd cong ban
    va goi y luot 17: qua han 15 s, bo duyet chi theo symlink cung qua han) — chot chay trong tien trinh con co tran thoi gian,
    phai ra dung hai dong VONG. (vi) dung CUOI: dot bien go chot vong lam (ii) DO truoc khi toi day."""
    m = nap_module()
    with _cay_tam(dict(NEN_DIA, **{"ops/specs/a/x.md": "x\n"})) as kho:
        _symlink(kho / "ops" / "land" / "al", "../specs/a", target_is_directory=True)
        bang(chep_nhu_t82(kho) == "CHEP_DUOC", "fixture vo hieu: bi danh khong vong thi t82 phai chep duoc")
        loi = m.kiem_symlink_treo_ca_cay(kho)
        bang(loi == [], f"doi chung: bi danh KHONG vong toi thu muc anh em la duong t82 di binh thuong, phai DAT: {loi}")
    for nhan, tao, mong in (
            ("tu vong", {"ops/specs/vong": "."}, [("VONG", "ops/specs/vong")]),
            ("vong ve goc", {"ops/specs/len": "../.."}, [("VONG", "ops/specs/len")]),
            ("vong hai buoc", {"ops/specs/a/sang": "../b", "ops/specs/b/ve": "../a"},
             [("VONG", "ops/specs/a/sang/ve"), ("VONG", "ops/specs/b/ve/sang")])):
        with _cay_tam(NEN_DIA) as kho:
            for duong, dich in tao.items():
                _symlink(kho / duong, dich, target_is_directory=True)
            bang(chep_nhu_t82(kho) == "VAP", f"fixture vo hieu ({nhan}): vong symlink thu muc phai lam t82 vap")
            loi = m.kiem_symlink_treo_ca_cay(kho)
            bang(phan_dong(loi) == mong, f"{nhan}: chot phai DO dung o bi danh khep vong, moi vong mot dong VONG: {loi}")
    with _cay_tam(NEN_DIA) as kho:
        dich_hong = os.path.join(os.fspath(kho), "ops", "specs")
        that = os.stat

        def stat_gia(p, *a, **k):
            if os.fspath(p) == dich_hong:
                raise PermissionError(13, "gia: khong stat duoc", os.fspath(p))
            return that(p, *a, **k)
        with mock.patch.object(os, "stat", stat_gia):
            loi = m.kiem_symlink_treo_ca_cay(kho)
        bang(len(loi) == 1 and loi[0].startswith("KHONG DO DUOC") and repr(dich_hong) in loi[0],
             f"khong lay duoc danh tinh mot thu muc phai la KHONG DO DUOC, dung mot dong: {loi}")
    with _cay_tam(NEN_DIA) as kho:
        _symlink(kho / "ops" / "specs" / "len", "../..", target_is_directory=True)
        _symlink(kho / "ops" / "land" / "len", "../..", target_is_directory=True)
        try:
            r = subprocess.run([sys.executable, "-B", "-c", CON_DUYET_CAY, str(CAY / "ops" / "ci_duong_nhanh.py"), str(kho)],
                               capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            r = None
        bang(r is not None, "hai vong ve goc: chot khong ket thuc trong tran thoi gian (phai DO ngay o bi danh khep vong)")
        loi = json.loads(r.stdout.decode("utf-8")) if r.returncode == 0 else [f"tien trinh con rc={r.returncode}"]
        bang(phan_dong(loi) == [("VONG", "ops/land/len"), ("VONG", "ops/specs/len")],
             f"hai vong ve goc: phai dung hai dong VONG: {loi}")


@ca
def t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do():
    """Duong vao KHU TRUNG: chuoi bi danh KHONG vong (moi `d_i/l` tro toi thu muc KE TIEP cua chuoi) du dai de nhan tu choi phan giai duong dan di qua ca
    chuoi. `t82` di dung duong ay va vap; chot cung phai DO, dung mot dong TREO tai phan tu nhan tu choi. Chot KHONG duoc khu
    trung thu muc "da tham": khi thu tu ten dua thu muc cuoi chuoi toi TRUOC (nhanh `nguoc`), tap da tham toan cuc bo qua
    duong dai va lot. Moi thu tu ten la mot nhanh; nhanh xuoi la doi chung cho thay loi khu trung chi lo theo thu tu."""
    m = nap_module()
    so_pt = 65 if sys.platform == "win32" else 42
    for nhan, nguoc in (("xuoi", False), ("nguoc", True)):
        with _cay_tam(NEN_DIA) as kho:
            ten = [f"d{i:02d}" for i in range(so_pt)]
            if nguoc:
                ten.reverse()
            c = kho / "ops" / "specs" / "c"
            for t in ten:
                (c / t).mkdir(parents=True)
            for a, b in zip(ten, ten[1:]):
                _symlink(c / a / "l", f"../{b}", target_is_directory=True)
            bang(chep_nhu_t82(kho) == "VAP", f"fixture vo hieu ({nhan}): chuoi phai qua gioi han phan giai, t82 phai vap")
            with boc_os():
                pd = phan_dong(m.kiem_symlink_treo_ca_cay(kho))
            bang(len(pd) == 1 and pd[0][0] == "TREO" and re.fullmatch(rf"ops/specs/c/{ten[0]}(?:/l)+", pd[0][1]),
                 f"{nhan}: chuoi khong vong qua gioi han phan giai phai DO, dung mot dong TREO tu dau chuoi: {pd}")


def _anh_loi(e):
    """Kieu, `args`, `errno`, `strerror`, `filename`, `filename2` cua mot ngoai le, de so truoc va sau; dung `repr` de so nguyen khac so thuc cung gia tri."""
    return type(e), repr([e.args, *(getattr(e, x, None) for x in ("errno", "strerror", "filename", "filename2"))])


class _LuotGia:
    """Ket qua `os.scandir` gia: cho `so_muc` muc, sau do moi lan doc hay dong deu goi `loi_goi(duong)`."""
    def __init__(self, duong, so_muc, loi_goi):
        self._con, self.close = so_muc, lambda: loi_goi(duong)
        self._muc = types.SimpleNamespace(path=duong, is_dir=lambda: loi_goi(duong))

    def __iter__(self):
        return self

    def __next__(self):
        self._con -= 1
        return self._muc if self._con >= 0 else self.close()


@ca
def t2030a_boc_os_goi_lai_dung_tren_ca_luoi():
    """`boc_os` va `goi_lai_khi_eloop_oan` (#2030), do qua `os.*` voi loi goi that la do gia nem chuoi loi cho truoc. Luoi: noi goi (bon noi duoc goi
    lai; doc muc dau, cac muc sau va dong thi khong) x ten thu muc fixture cua `t20zn` x so mat x chuoi loi; roi cac errno khac cua may. Moi o so so lan goi that,
    duong loi goi that nhan, tra ve hay nem, dung doi tuong ngoai le, va nhung gi `_anh_loi` chup. Ca chi hua giet cac dot bien `eloop_*` ghi dich la ca nay."""
    lo, tran, kq, goc, con_lai, dem = errno.ELOOP, 5, object(), "/kho/ops/specs/c/", [], []

    def that(p):
        dem.append(p)
        if con_lai:
            raise con_lai.pop(0)
        return kq

    def quet(p):   # cap (duong, so muc) = mo duoc ngay, de thu loi sau khi mo
        return that(p) if isinstance(p, str) else _LuotGia(*p, that)

    def doc(p, so_muc):
        luot = os.scandir((p, so_muc))
        return [next(luot) for _ in range(so_muc + 1)][-1]._muc

    def dong(p, loi=None):   # `loi` nem trong khoi `with` phai di ra ngoai, va thu muc van phai dong
        try:
            with os.scandir((p, 0)):
                if loi:
                    raise loi
                return kq
        except KeyError:
            return kq
    chuoi = [[lo] * n for n in range(tran + 2)] + [[lo] * n + [errno.EIO] for n in range(tran)] + [[None]]
    mien = [(goc + f"d{d:02d}" + "/l" * n, n > 20, ma) for d in range(65) for n in range(42) for ma in chuoi]
    mien += [(goc + "d02" + "/l" * 32 + duoi, False, ma) for duoi in ("/khac", "x", "/lx", "/l/") for ma in chuoi]
    mien += [(goc + "d02" + "/l" * n, n > 20, [lo] * i + [x]) for n in range(42) for i in range(tran) for x in sorted(set(errno.errorcode) - {lo})]
    with mock.patch.multiple(os, stat=that, lstat=that, scandir=quet), boc_os():
        noi_goi = [("stat", os.stat, True), ("lstat", os.lstat, True), ("scandir", lambda p: os.scandir(p)._luot, True),
                   ("is_dir", lambda p: next(os.scandir((p, 1))).is_dir(), True), ("close", dong, False), ("close khi loi", lambda p: dong(p, KeyError()), False),
                   *((f"next {n + 1}", lambda p, n=n: doc(p, n), False) for n in range(3))]
        cach = [(*x, co_ten) for x in noi_goi for co_ten in (True, False)]
        for duong, du_dai, ma in mien:
            for noi, goi, duoc_goi_lai, co_ten in cach:
                # lan goi dau tien khong duoc goi lai: loi khac ELOOP, het tran, duong ngoai mau, hay noi khong goi lai
                dung = next((j for j, x in enumerate(ma) if x != lo or j == tran - 1 or not du_dai or not duoc_goi_lai), None)
                nem = [OSError(x, "loi gia", *[duong][:co_ten]) for x in ma]
                anh = None if dung is None else _anh_loi(nem[dung])
                con_lai[:], dem[:] = nem, []
                try:
                    duoc, da_nem = goi(duong), False
                except Exception as e:
                    duoc, da_nem = e, True
                if duoc is not (kq if dung is None else nem[dung]) or da_nem is (dung is None) or da_nem and _anh_loi(duoc) != anh or dem != [duong] * (len(ma) + 1 if dung is None else dung + 1):
                    bang(False, f"{noi} {duong}, chuoi loi {ma}: {'nem' if da_nem else 'tra ve'} {duoc!r} sau {len(dem)} lan goi {set(dem)}")


@ca
def t2030b_boc_os_khong_doi_loi_goi_cua_chot():
    """`boc_os` (#2030): chay chot that co va khong co vo boc, so nhat ky loi goi qua `os.stat`, `os.lstat`, `os.scandir`, `DirEntry.is_dir`, doc muc va
    dong; roi tiem loi vao tung vi tri cua nhat ky ay. Fixture la chuoi THU MUC THAT ten `l`, khong symlink nao tren duong, nen nhan khong the ra ELOOP oan.
    Ca chi hua giet cac dot bien `eloop_*` ghi dich la ca nay."""
    m = nap_module()
    that = {ten: getattr(os, ten) for ten in ("stat", "lstat", "scandir")}

    def chay(kho, boc, vi_tri=None, ma=()):   # -> (cac dong cua chot hay ngoai le thoat ra, nhat ky loi goi that); loi `ma` tu loi goi `vi_tri`
        so, con_lai = [], list(ma)

        def that_goi(noi, duong, ham):
            so.append((noi, str(duong)))
            if con_lai and len(so) > vi_tri:
                raise OSError(con_lai.pop(0), "loi gia", str(duong))
            return ham()

        def quet(p):
            luot = that_goi("scandir", p, lambda: that["scandir"](p))

            def doc():   # lan `next` nao cung ghi, ke ca lan het muc
                while True:
                    muc = that_goi("next", p, lambda: next(luot, None))
                    if muc is None:
                        return
                    yield types.SimpleNamespace(name=muc.name, path=muc.path, is_junction=getattr(muc, "is_junction", None),
                                                is_dir=lambda muc=muc: that_goi("is_dir", muc.path, muc.is_dir))
            g = doc()
            return _VoIterator(g, lambda: that_goi("close", p, luot.close))
        with mock.patch.multiple(os, stat=lambda p: that_goi("stat", p, lambda: that["stat"](p)),
                                 lstat=lambda p: that_goi("lstat", p, lambda: that["lstat"](p)), scandir=quet):
            with boc_os() if boc else contextlib.nullcontext():
                try:
                    return m.kiem_symlink_treo_ca_cay(kho), so
                except OSError as e:
                    return _anh_loi(e), so

    class _VoIterator:
        def __init__(self, g, dong):
            self._g, self.close = g, dong

        def __iter__(self):
            return self

        def __next__(self):
            return next(self._g)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.close()

    with _cay_tam({"ops/specs/c/d02" + "/l" * 41 + "/x.md": "x\n"}) as kho:
        _symlink(kho / ("ops/specs/c/d39" + "/l" * 30), "khong-co")
        tran_, so = chay(kho, False)
        bang(phan_dong(tran_) == [("TREO", "ops/specs/c/d39" + "/l" * 30)], f"doi chung: chi mot dong TREO: {tran_}")
        bang(chay(kho, True) == (tran_, so), "boc_os khong duoc doi ket qua hay chuoi loi goi that cua chot")
        bang({x for x, _ in so} == {"stat", "lstat", "scandir", "is_dir", "next", "close"}, f"fixture phai cham du moi noi goi: {len(so)}")
        for i, (noi, duong) in enumerate(so):
            goi_lai = noi not in ("next", "close") and duong.endswith("/l" * 21)
            for ma in ([errno.ELOOP], [errno.EIO], [errno.ELOOP, errno.EIO]):
                # goi lai duoc thi lan ELOOP dau bien mat khoi ket qua, chi de lai mot dong nhat ky; khong thi nhu khong boc
                bo = goi_lai and ma[0] == errno.ELOOP
                mong, so_mong = chay(kho, False, i, ma[bo:])
                duoc = chay(kho, True, i, ma)
                bang(duoc == (mong, so_mong[:i] + [so[i]] * bo + so_mong[i:]), f"loi {ma} o loi goi {i} ({noi} {duong}): mong {mong}, duoc {duoc[0]}")


@ca
def t2030c_t20zn_goi_chot_mot_lan_va_giu_dieu_kien():
    """`t20zn` voi chot GIA (#2030). Nhat ky chi co nam viec: nap module, kiem fixture, vao `boc_os`, goi ham cua module, ra khoi `boc_os`; hai viec kiem
    fixture va goi chot kem anh chup cay that nhan duoc. Do gia ghi truoc roi moi quan sat, quan sat hong thi ghi loi thanh du lieu. So nhat ky va ket cuc (dat, do,
    hay ngoai le) voi ban viet san cho tung ket qua gia. Viec khac cua `t20zn`, vd goi thang `os`, khong duoc ghi. Ca chi hua giet cac dot bien `eloop_*` ghi dich la ca nay."""
    def chup(kho):   # moi muc cua cay, ke ca goc: loai lay tu `lstat`, noi dung tep, dich symlink nguyen van; khong di qua symlink
        def loi_duyet(e):
            raise e
        ra = {}
        for goc, thu_muc, tep in os.walk(kho, onerror=loi_duyet):
            for x in (Path(goc), *(Path(goc, y) for y in (*thu_muc, *tep))):
                loai = stat.S_IFMT(x.lstat().st_mode)
                ra[x.relative_to(kho).as_posix()] = (loai, os.readlink(x).replace(os.sep, "/") if loai == stat.S_IFLNK else x.read_bytes() if loai == stat.S_IFREG else None)
        return ra

    def treo(ten, duoi="/l/l"):
        return f"{LOAI_DONG_CAY[0][0]}: {('ops/specs/c/' + ten + duoi)!r}"
    so_pt = 65 if sys.platform == "win32" else 42
    ten = [f"d{i:02d}" for i in range(so_pt)]
    with _cay_tam(NEN_DIA) as kho:
        nen = {**chup(kho), **{f"ops/specs/c{t}": (stat.S_IFDIR, None) for t in ("", *(f"/{x}" for x in ten))}}
    cay = [{**nen, **{f"ops/specs/c/{a}/l": (stat.S_IFLNK, f"../{b}") for a, b in zip(day, day[1:])}} for day in (ten, ten[::-1])]
    m, hong = nap_module(), set()   # cac dong loi THAT cua chot, lay bang cach cho lan luot tung loi goi qua vo boc nem loi
    with _cay_tam({"a/b/x.md": "x\n"}) as kho:
        _symlink(kho / "a/l", "b", target_is_directory=True)
        for so_loi in (errno.ELOOP, errno.EIO):
            dem, thu = [1], 0
            while len(dem) >= thu:   # luot truoc khong toi loi goi thu `thu` thi da thu het
                dem, thu = [], thu + 1

                def hong_mot_cho(duong, ham):
                    dem.append(1)
                    if len(dem) == thu:
                        raise OSError(so_loi, os.strerror(so_loi), str(duong))
                    return ham()
                with mock.patch.dict(globals(), goi_lai_khi_eloop_oan=hong_mot_cho), boc_os():
                    hong.update(m.kiem_symlink_treo_ca_cay(kho))
    for noi in ("os.walk", "os.stat", "DirEntry.is_dir (la)"):
        bang(any(f" tai {noi}: " in x for x in hong), f"phai lay duoc dong loi that tai {noi}: {sorted(hong)}")
    dung = [treo(ten[0]), treo(ten[-1])]
    cac_o = [(None, "VAP", None, "dat")]   # (nhanh bi doi, ket qua kiem fixture, ket qua chot, ket cuc)
    for n, d in enumerate(dung):   # moi dong sai dung mot minh, them sau hay them truoc dong dung
        dong_sai = [*(treo(ten[t]) for t in (0, 1, 5, -2, -1) if ten[t] not in d), treo("x" + ten[-n]), treo(ten[-n], ""), treo(ten[-n], "/l/x"), d.replace("'ops", "'x/ops"),
                    *(d.replace(LOAI_DONG_CAY[0][0], x) for x, _ in LOAI_DONG_CAY[1:]), *sorted(hong)]
        for x in (OSError(errno.EIO, "loi gia"), OSError(errno.ELOOP, "loi gia", d), RuntimeError("loi gia")):
            cac_o += [(n, "VAP", x, x), (n, x, [d], x)]
        cac_o += [(n, "VAP", [], "do"), (n, "VAP", [d, d], "do"), (n, "CHEP_DUOC", [d], "do")]
        cac_o += [(n, "VAP", [treo(ten[-n], "/l" * i)], "dat") for i in (1, 20, 21, 40, so_pt - 1)]
        cac_o += [(n, "VAP", y, "do") for x in dong_sai for y in ([x], [d, x], [x, d])]
    for nhanh, fixture, ket_qua, ket_cuc in cac_o:
        nhat_ky, anh_loi = [], isinstance(ket_cuc, Exception) and _anh_loi(ket_cuc)

        def ghi(viec, a, k):
            nhat_ky.append((viec, "chua quan sat"))
            try:
                nhat_ky[-1] = (viec, chup(*a, **k))
            except Exception as e:
                nhat_ky[-1] = (viec, repr(e))
            return next((i for i, x in enumerate(cay) if x == nhat_ky[-1][1]), None)

        def tra(x):
            if isinstance(x, Exception):
                raise x
            return x

        def kiem_fixture(*a, **k):
            return tra(fixture if ghi("fixture", a, k) == nhanh else "VAP")

        class ModuleGia:
            def kiem_symlink_treo_ca_cay(self, /, *a, **k):
                n = ghi("chot", a, k)
                return ["cay la"] if n is None else tra(ket_qua) if n == nhanh else [dung[n]]

            def __getattr__(self, ten):
                return lambda *a, **k: nhat_ky.append(("ham la", ten, a, k))

        @contextlib.contextmanager
        def boc_gia(*a, **k):
            nhat_ky.append(("vao", a, k))
            try:
                yield
            finally:
                nhat_ky.append("ra")

        def nap_gia(*a, **k):
            nhat_ky.append(("nap", a, k))
            return ModuleGia()
        with mock.patch.dict(globals(), nap_module=nap_gia, boc_os=boc_gia, chep_nhu_t82=kiem_fixture):
            try:
                t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do()
                ra = "dat"
            except TinHieuChotCa:
                ra = "do"
            except Exception as e:
                ra = e
        mong = [("nap", (), {})]
        for x in cay[:1] if nhanh == 0 and ket_cuc != "dat" else cay:
            mong += [("fixture", x), ("vao", (), {}), ("chot", x), "ra"]
        if fixture != "VAP":   # fixture vo hieu thi do ngay, khong toi chot
            del mong[-3:]
        gon = [(x[0], next((i for i, y in enumerate(cay) if y == x[1]), "cay la")) if isinstance(x[1], dict) else x for x in nhat_ky]
        bang(ra == ket_cuc and (not anh_loi or _anh_loi(ket_cuc) == anh_loi) and nhat_ky == mong, f"nhanh {nhanh}, fixture {fixture}, ket qua chot {ket_qua}: ra {ra!r}, phai la {ket_cuc!r}; nhat ky {gon}")


@ca
def t144_loi_duyet_cay_in_errno_va_noi_goi():
    """`OSError` tran gom nhieu ma loi: dong KHONG DO DUOC phai in ten va so errno cung NOI GOI (`os.walk` hay `os.stat`), kem dung
    duong dan (#2015). errno va duong dan DOC LAP: thieu cai nay khong lam mat cai kia. Cac loi trung nhau trong mot lan duyet van ra du dong."""
    m = nap_module()
    that = {"scandir": os.scandir, "stat": os.stat}

    def loi_gia(so, duong):
        e = OSError("loi gia") if so is None else OSError(so, "loi gia")
        e.filename = duong
        return e

    def do(**loi):   # ten ham cua `os` -> {duong dan: ngoai le nem ra khi ham ay cham dung duong ay}
        def gia(ham):
            def goi(p=".", *a, **k):
                if isinstance(p, str) and p in loi[ham]:
                    raise loi[ham][p]
                return that[ham](p, *a, **k)
            return goi
        with mock.patch.multiple(os, **{h: gia(h) for h in loi}):
            return m.kiem_symlink_treo_ca_cay(kho)

    def dong(e, ten, so, noi):
        return ("KHONG DO DUOC: khong duyet duoc cay de tim symlink treo: "
                f"{type(e).__name__}[{ten}/{so}] tai {noi}: {e.filename!r}")
    with _cay_tam(NEN_DIA) as kho:
        b = str(kho / "ops" / "specs")
        bang(m.kiem_symlink_treo_ca_cay(kho) == [], "doi chung: khong tiem loi thi khong dong nao")
        ma = [(x, getattr(errno, x), b) for x in ("EIO", "EMFILE", "ENOMEM", "ENOENT")]
        ma += [("khong_ro", 10 ** 6, b), ("khong_ro", None, None), ("EMFILE", errno.EMFILE, None), ("khong_ro", None, b)]
        for ham, noi in (("scandir", "os.walk"), ("stat", "os.stat")):
            for ten, so, duong in ma:
                e = loi_gia(so, duong)
                mong = [dong(e, ten, so, noi)]
                duoc = do(**{ham: {b: e}})
                bang(duoc == mong, f"{noi} {ten}/{so} {duong!r}: mong {mong}, duoc {duoc}")
        # nhieu thu muc loi trong MOT lan duyet, du kieu trung nhau: cung errno, cung noi, cung duong dan None, ca dong y het
        loi, mong = {"scandir": {}, "stat": {}}, []
        for i, (ham, noi) in enumerate((("scandir", "os.walk"), ("stat", "os.stat")) * 6):
            d = kho / "ops" / f"n{i}"
            if i in (4, 5, 10, 11):   # khac cha, cung ten cuoi, moi noi goi mot cap
                d = d / "cung"
            d.mkdir(parents=True)
            ten, co_duong = ("EIO" if i < 2 else "EMFILE"), i not in (6, 7, 8, 9)
            e = loi[ham][str(d)] = loi_gia(getattr(errno, ten), str(d) if co_duong else None)
            mong.append(dong(e, ten, e.errno, noi))
        duoc = do(**loi)
        bang(sorted(duoc) == sorted(mong), f"nhieu thu muc loi: moi loi dung mot dong, mong {mong}, duoc {duoc}")


@ca
def t145_la_khong_stat_duoc_la_khong_do_duoc():
    """`os.path.islink/exists/isfile` doi moi `OSError` thanh False: loi doc mot la doi ten TREO hay LA va mat errno (#2030). La chi TREO khi
    dich khong toi duoc VA no la symlink; co `winerror` thi chi xet `winerror`; moi loi khac la KHONG DO DUOC, co errno va noi goi. Moi phep so
    la so NGUYEN danh sach, ca noi dung lan thu tu."""
    m = nap_module()
    that = {"stat": os.stat, "lstat": os.lstat}

    def loi_gia(so, duong, win=None):
        e = OSError(so, "loi gia", duong)
        if win is not None:
            e.winerror = win
        return e

    def do(kho, **loi):   # ten ham cua `os` -> {duong dan: ngoai le nem ra khi ham ay cham dung duong ay}
        def gia(ham):
            def goi(p, *a, **k):
                if isinstance(p, str) and p in loi[ham]:
                    raise loi[ham][p]
                return that[ham](p, *a, **k)
            return goi
        with mock.patch.multiple(os, **{h: gia(h) for h in loi}):
            return m.kiem_symlink_treo_ca_cay(kho)

    def dong(e, ten, noi):
        return ("KHONG DO DUOC: khong duyet duoc cay de tim symlink treo: "
                f"{type(e).__name__}[{ten}/{e.errno}] tai {noi} (la): {e.filename!r}")
    def treo(duong):
        return [f"symlink TREO trong cay (t82 cua lease-publish selftest chep CA cay se DO): {duong!r}"]
    with _cay_tam(NEN_DIA) as kho:
        land = kho / "ops" / "land"
        _symlink(land / "sx", "x.yaml")
        tep, sx = str(land / "x.yaml"), str(land / "sx")
        bang(m.kiem_symlink_treo_ca_cay(kho) == [], "doi chung: khong tiem loi thi khong dong nao")
        for la in (tep, sx):
            for ten in ("EIO", "EMFILE", "ENOMEM", "EACCES", "EINVAL"):
                e = loi_gia(getattr(errno, ten), la)
                duoc = do(kho, stat={la: e})
                bang(duoc == [dong(e, ten, "os.stat")], f"stat {ten} tai {la!r}: phai dung mot dong KHONG DO DUOC: {duoc}")
        # ten cua ELOOP tra tu bang: so ay co the mang ten khac tren Windows
        for nhan, ten, so, win in (("ENOENT", "ENOENT", errno.ENOENT, None), ("ENOTDIR", "ENOTDIR", errno.ENOTDIR, None),
                                   ("ELOOP", errno.errorcode[errno.ELOOP], errno.ELOOP, None),
                                   ("winerror 2", "ENOENT", errno.ENOENT, 2), ("winerror 3", "ENOENT", errno.ENOENT, 3),
                                   ("winerror 1921", "EINVAL", errno.EINVAL, 1921)):
            duoc = do(kho, stat={sx: loi_gia(so, sx, win)})
            bang(duoc == treo("ops/land/sx"), f"{nhan} tai symlink la dich khong toi duoc, phai TREO: {duoc}")
            e = loi_gia(so, tep, win)
            duoc = do(kho, stat={tep: e})
            bang(duoc == [dong(e, ten, "os.stat")], f"{nhan} tai tep KHONG phai symlink phai la KHONG DO DUOC: {duoc}")
            e = loi_gia(errno.EIO, sx)
            duoc = do(kho, stat={sx: loi_gia(so, sx, win)}, lstat={sx: e})
            bang(duoc == [dong(e, "EIO", "os.lstat")], f"{nhan} roi lstat loi: phai la KHONG DO DUOC tai os.lstat: {duoc}")
        for ten, win in (("EINVAL", 5), ("ENOENT", 53), ("ENOENT", 67), ("ENOTDIR", 5), ("ELOOP", 5)):   # errno khong duoc che `winerror`
            e = loi_gia(getattr(errno, ten), sx, win)
            duoc = do(kho, stat={sx: e})
            bang(duoc == [dong(e, errno.errorcode[e.errno] if ten == "ELOOP" else ten, "os.stat")],
                 f"{ten} kem winerror {win} phai la KHONG DO DUOC: {duoc}")
        # symlink hong THAT cung cac la loi doc trong MOT lan duyet: moi la dung mot dong
        for ten, dich in (("mat", "khong-co"), ("quatep", "x.yaml/y"), ("tu", "tu")):
            _symlink(land / ten, dich)
        e1, e2 = loi_gia(errno.EIO, tep), loi_gia(errno.EIO, sx)
        duoc = do(kho, stat={tep: e1, sx: e2})
        mong = (treo("ops/land/mat") + treo("ops/land/quatep") + [dong(e2, "EIO", "os.stat")] + treo("ops/land/tu")
                + [dong(e1, "EIO", "os.stat")])
        bang(duoc == mong, f"ba symlink hong that phai TREO, hai la loi doc phai KHONG DO DUOC: {duoc}")
    with _cay_tam(NEN_DIA) as kho:   # `os.walk` nuot loi cua `DirEntry.is_dir`: thu muc roi xuong phan la, khong duoc doi ten LA
        ops, specs, scandir = str(kho / "ops"), str(kho / "ops" / "specs"), os.scandir

        class Muc:
            def __init__(self, that):
                self.name, self.path, self.that = that.name, that.path, that

            def is_dir(self, **k):
                if self.path == specs:
                    raise OSError(errno.EIO, "loi gia", specs)
                return self.that.is_dir(**k)

        class Luot:   # nhu ket qua cua `os.scandir`: vua la iterator vua la context manager
            def __init__(self, that):
                self.it = iter([Muc(x) for x in that])

            def __iter__(self):
                return self

            def __next__(self):
                return next(self.it)

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return None

        def scandir_gia(p="."):
            if p != ops:
                return scandir(p)
            with scandir(p) as it:
                return Luot(it)
        with mock.patch.object(os, "scandir", scandir_gia):
            duoc = m.kiem_symlink_treo_ca_cay(kho)
        e = OSError("loi gia")
        e.filename = specs
        bang(duoc == [dong(e, "khong_ro", "DirEntry.is_dir")], f"thu muc ma os.walk nuot loi is_dir phai la KHONG DO DUOC: {duoc}")


def _tao_socket(thu_muc, ten):
    """Socket UNIX tai `thu_muc/ten`; bind bang ten TUONG DOI vi duong dan socket co tran do dai."""
    cu = os.getcwd()
    os.chdir(thu_muc)
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            s.bind(ten)
        finally:
            s.close()
    finally:
        os.chdir(cu)


# WP748 r6/g6 (Windows native, do 14-10-2026 tai 397fc2a: `os.mkfifo` va `socket.AF_UNIX` KHONG ton tai => t20zo HONG
# AttributeError) — fix: FIFO tren Windows la symlink toi mot named pipe `\\.\pipe\...` dang mo. Do tai cho: `os.stat` theo
# symlink tra S_IFIFO, `os.path.isfile` False. Moi lan stat MO mot dau client va tieu mot instance (het instance => loi "All
# pipe instances are busy" => `exists` False => doc nham thanh TREO), nen giu SO_INSTANCE_ONG du rong cho mot nhanh.
# Ong PIPE_ACCESS_INBOUND (khach chi GHI): `copy2` cua t82 thu CopyFile2 => ERROR_ACCESS_DENIED => lui ve `copyfile` =>
# stat S_IFIFO => `SpecialFileError` "is a named pipe" — VAP DUNG ly do loai tep nhu posix (do 14-10-2026 tai 397fc2a, ca ba
# hinh dang FIFO, 64 instance: VAP "named pipe" ca lan 1 lan lan 2; chot ra `LA`). Ong DUPLEX thi CopyFile2 CHEP DUOC.
# Duoi ~8 instance (do 14-10-2026 tai 397fc2a) thi VAP doi sang "All pipe instances are busy" (sai ly do) va chot doc thanh TREO.
SO_INSTANCE_ONG = 64


def _tao_fifo(duong, don):
    """La FIFO THAT tai `duong`: posix `mkfifo`; Windows symlink toi named pipe, handle server dong khi `don` (ExitStack) dong."""
    if hasattr(os, "mkfifo"):
        os.mkfifo(duong)
        return
    import _winapi
    import uuid
    ong = "\\\\.\\pipe\\cdn-t20zo-" + uuid.uuid4().hex
    for _ in range(SO_INSTANCE_ONG):
        h = _winapi.CreateNamedPipe(ong, _winapi.PIPE_ACCESS_INBOUND, 0, _winapi.PIPE_UNLIMITED_INSTANCES, 0, 0, 0, _winapi.NULL)
        don.callback(_winapi.CloseHandle, h)
    os.symlink(ong, duong)


@ca
def t20zo_la_khong_phai_tep_thuong_do():
    """Duong vao LA: `t82` MO va DOC tung tep (copy2) — FIFO nem `SpecialFileError`, socket nem `OSError` — nen moi la ma no
    toi duoc, sau khi theo symlink, phai la TEP THUONG (danh sach CHO PHEP). Nhanh, moi nhanh mot dong LA dung duong dan:
    FIFO · socket · symlink toi FIFO nam trong thu muc ten bi bo qua (doc la THEO symlink) · FIFO chi voi toi qua bi danh thu
    muc. Doi chung: tep thuong va symlink toi tep thuong => DAT.
    Windows (khong mkfifo/AF_UNIX): FIFO = named pipe INBOUND THAT (`_tao_fifo`); tien de "t82 phai vap" GIU NGUYEN, vap vi
    "is a named pipe" (xem SO_INSTANCE_ONG). Socket: socket AF_UNIX THAT tren Windows (WinSock family 1 do tai 397fc2a, bind qua
    ws2_32; do 14-10-2026) la reparse point 0x80000023 ma `os.stat` tra S_IFREG, `isfile` True, `copytree` CHEP DUOC: tien de
    "t82 vap" KHONG dung duoc bang socket that. Nhanh socket Windows duoi day theo ngoai le chu kho
    duyet (comment 6171400658): ong THAT de t82 vap + GIA `os.stat` S_IFSOCK CHI cho dung leaf `sk`, tuc do LOGIC danh sach cho
    phep cua bo kiem, KHONG phai bang chung tao hay tu choi socket THAT tren Windows; posix van dung FIFO va socket AF_UNIX THAT."""
    m = nap_module()
    with _cay_tam(NEN_DIA) as kho:
        (kho / "ops" / "land" / "sx").symlink_to("x.yaml")
        bang(chep_nhu_t82(kho) == "CHEP_DUOC", "fixture vo hieu: tep thuong va symlink toi tep thuong thi t82 chep duoc")
        loi = m.kiem_symlink_treo_ca_cay(kho)
        bang(loi == [], f"doi chung: tep thuong va symlink toi tep thuong phai DAT: {loi}")

    def fifo(land, don):
        _tao_fifo(land / "p", don)
        return land / "p", None

    def sock(land, don):
        if hasattr(socket, "AF_UNIX"):
            _tao_socket(land, "sk")
            return land / "sk", None
        _tao_fifo(land / "sk", don)
        return land / "sk", land / "sk"

    def symlink_toi_fifo(land, don):
        (land / "kho.pyc").mkdir()
        _tao_fifo(land / "kho.pyc" / "p", don)
        _symlink(land / "sp", "kho.pyc/p")
        return land / "sp", None

    def fifo_qua_bi_danh(land, don):
        (land / "kho.pyc").mkdir()
        _tao_fifo(land / "kho.pyc" / "p", don)
        _symlink(land / "bd", "kho.pyc", target_is_directory=True)
        return land / "bd" / "p", None
    for nhan, tao, mong in (("FIFO", fifo, "ops/land/p"), ("socket", sock, "ops/land/sk"),
                            ("symlink toi FIFO", symlink_toi_fifo, "ops/land/sp"),
                            ("FIFO qua bi danh", fifo_qua_bi_danh, "ops/land/bd/p")):
        with _cay_tam(NEN_DIA) as kho, contextlib.ExitStack() as don:
            la, gia_sock = tao(kho / "ops" / "land", don)
            bang(chep_nhu_t82(kho) == "VAP", f"fixture vo hieu ({nhan}): t82 phai vap")
            if gia_sock is None:
                loi = m.kiem_symlink_treo_ca_cay(kho)
            else:
                dich_gia, that = os.path.normcase(os.fspath(gia_sock)), os.stat

                def stat_sock(p, *a, **k):
                    if os.path.normcase(os.path.abspath(os.fspath(p))) == dich_gia:
                        return os.stat_result((stat.S_IFSOCK | 0o644, 0, 0, 1, 0, 0, 0, 0, 0, 0))
                    return that(p, *a, **k)
                with mock.patch.object(os, "stat", stat_sock):
                    loi = m.kiem_symlink_treo_ca_cay(kho)
            bang(phan_dong(loi) == [("LA", mong)], f"{nhan}: la khong phai tep thuong phai DO, dung mot dong: {loi}")


@ca
def t20r_kiem_re_dau_xung_dot_moi_duoi_tep_do():
    """Cross-review luot 8: t20c chi co dau xung dot trong `.md`; `--check` thu hep ve `*.md` van xanh. Tep KHONG phai
    YAML (kiem_yaml khong bat ho) phai tu DO qua diff --check."""
    m = nap_module()
    for duong in ("ops/reviews/goi-y.patch", "ops/land/ghi.json", "ops/specs/ghi.txt"):
        with kho_that(nhanh_pr={duong: "a\n<<<<<<< HEAD\nb\n=======\nc\n>>>>>>> nhanh\n"}) as (kho, goc, dau):
            rc, log = kiem_re(m, kho, goc, dau)
            bang(rc == 1 and "diff --check" in log and duong in log, f"{duong}: dau xung dot phai DO qua diff --check: rc={rc}: {log}")


@ca
def t20o_kiem_re_yaml_nhieu_tai_lieu_hong_o_sau_do():
    """Cross-review luot 7 (P2 `kiem-re-cua-fail-close-chua-co-ca`): tai lieu DAU hop le, tai lieu SAU hong — kiem_yaml
    phai tieu thu HET `safe_load_all`, khong chi lay tai lieu dau."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/nhieu.yaml": "a: 1\n---\nb: [1, 2\n"}) as (kho, goc, dau):
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 1 and "YAML khong parse duoc" in log and "nhieu.yaml" in log, f"tai lieu sau hong phai DO: rc={rc}: {log}")


@ca
def t23_fixture_sach_khong_phu_thuoc_actor_ci():
    """Cross-review luot 2 (P2): selftest chay tren MOI PR — actor khac nguoi cap lease khong duoc lam fixture SACH do oan.
    Hai duong vao: chon fixture trong tien trinh (mock.patch.dict) va validator con (loc o `_env_git`)."""
    truoc = os.environ.get("GITHUB_ACTOR")
    os.environ["GITHUB_ACTOR"] = "notebyme88"
    try:
        try:
            lease_that_het_han_hop_le()
        except KhongCoFixture as e:
            raise TinHieuChotCa(f"duoi actor la khong chon duoc fixture sach: {e}") from e
        t20a_kiem_re_ho_so_sach_dat()
        t20d_kiem_re_khoang_trang_cuoi_dong_khong_do()
    finally:
        if truoc is None:
            os.environ.pop("GITHUB_ACTOR", None)
        else:
            os.environ["GITHUB_ACTOR"] = truoc
    bang(os.environ.get("GITHUB_ACTOR") == truoc, "actor cua tien trinh cha phai duoc khoi phuc")


@ca
def t22b_ca_du_lieu_phai_thuc_thi_tung_ca():
    """Cross-review luot 2 (P2): t22 chi do argv/rc qua do gia. O day ba ham gia mang DUNG TEN; moi lan chi MOT ham ne
    sentinel, qua chinh subprocess cua checker: no-call, bo tung ten, cwd sai deu phai lam ca nay do."""
    m = nap_module()
    with tempfile.TemporaryDirectory(prefix="cdn_data_calls_") as d:
        goc = Path(d)
        (goc / "ops").mkdir()
        for dich in CA_DU_LIEU_CHUAN:
            marker = "CHOT_DU_LIEU_" + dich
            (goc / "ops" / "lease_publish_test.py").write_text("\n".join(
                "def " + ten + "():\n    " + ("raise AssertionError(" + repr(marker) + ")" if ten == dich else "pass")
                for ten in CA_DU_LIEU_CHUAN) + "\n", encoding="utf-8")
            loi = m.kiem_ca_du_lieu(goc, chay_that)
            bang(len(loi) == 1 and marker in loi[0], f"{dich}: ca do phai thuc su duoc GOI va truyen loi, duoc {loi}")


@ca
def t22_ca_du_lieu_thay_bo_lease_publish_selftest():
    """Bo `lease-publish selftest` lam mat t23/t26/t27 (doc CAY that). kiem-re giu ba ca do; chay that tren kho that."""
    m = nap_module()
    bang(tuple(m.CA_DU_LIEU) == CA_DU_LIEU_CHUAN, f"danh sach ca du lieu sai: {m.CA_DU_LIEU}")
    bang(m.kiem_ca_du_lieu(ROOT_THAT, chay_that) == [], "ba ca du lieu phai DAT tren kho that")
    log = []
    bang(m.kiem_ca_du_lieu(ROOT_THAT, chay_gia(log=log)) == [], "chay gia rc=0 khong loi")
    bang(len(log) == 1 and log[0][-3:] == list(m.CA_DU_LIEU) and "ops/lease_publish_test.py" in log[0],
         f"lenh phai truyen du ba ten ca cua ops/lease_publish_test.py: {log}")
    loi = m.kiem_ca_du_lieu(ROOT_THAT, chay_gia(b"CA DO", rc=1))
    bang(len(loi) == 1 and "rc=1" in loi[0], f"ca du lieu do phai thanh loi: {loi}")
    loi = m.kiem_ca_du_lieu(ROOT_THAT, chay_gia(nem=SuDoGia("no")))
    bang(len(loi) == 1 and "KHONG DO DUOC" in loi[0], f"ngoai le khi chay ca du lieu phai thanh loi KHONG DO DUOC: {loi}")


@ca
def t21_kiem_lease_phan_biet_con_han_het_han_va_duoi_tep():
    """Lease CON HAN (hoac han khong doc duoc) => `lease_publish.py check`; HET HAN => kiem(bo_qua_han=True) qua `-c`.
    Ca hai duoi `.yaml`/`.yml`; tep da xoa va tep khong phai yaml bi bo qua. KHONG co nhanh nao la 'khong kiem'."""
    m = nap_module()
    tam = Path(tempfile.mkdtemp(prefix="cdn_lease_"))
    try:
        viet(tam, "ops/leases/het.yaml", LEASE_HET_HAN)
        viet(tam, "ops/leases/het2.yml", LEASE_HET_HAN)
        viet(tam, "ops/leases/con.yaml", LEASE_CON_HAN_THIEU)
        viet(tam, "ops/leases/con2.yml", LEASE_CON_HAN_THIEU)
        viet(tam, "ops/leases/hong-han.yaml", "lease_id: x\nlease_expires_at_utc: 'khong-phai-ngay'\n")
        viet(tam, "ops/leases/khong-han.yaml", "lease_id: y\n")
        doi = {"ops/leases/het.yaml", "ops/leases/het2.yml", "ops/leases/con.yaml", "ops/leases/con2.yml",
               "ops/leases/hong-han.yaml", "ops/leases/khong-han.yaml", "ops/leases/da-xoa.yaml", "ops/leases/ghi-chu.md"}
        log = []
        bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
        loi = m.kiem_lease(doi, tam, chay_gia(log=log), None, bo_dem)
        het = sorted(a[-1] for a in log if a[1:3] == ["-B", "-c"])
        con = sorted(a[3] for a in log if a[1:3] == ["ops/lease_publish.py", "check"])
        bang(het == ["ops/leases/het.yaml", "ops/leases/het2.yml"], f"lease HET HAN phai qua kiem(bo_qua_han): {het}")
        bang(con == ["ops/leases/con.yaml", "ops/leases/con2.yml", "ops/leases/hong-han.yaml", "ops/leases/khong-han.yaml"],
             f"lease CON HAN hoac han khong doc duoc phai qua `check`: {con}")
        bang(len(log) == len(het) + len(con), f"moi lenh phai thuoc mot trong hai dang: {log}")
        bang(loi == [], f"rc=0 thi khong co loi: {loi}")
        loi2 = m.kiem_lease({"ops/leases/con.yaml"}, tam, chay_gia(rc=8), None, bo_dem)
        loi3 = m.kiem_lease({"ops/leases/het.yaml"}, tam, chay_gia(rc=8), None, bo_dem)
        bang(len(loi2) == 1 and "rc=8" in loi2[0], f"check rc!=0 phai thanh loi: {loi2}")
        bang(len(loi3) == 1 and "rc=8" in loi3[0] and "het han" in loi3[0], f"kiem het han rc!=0 phai thanh loi: {loi3}")
    finally:
        shutil.rmtree(tam, ignore_errors=True)


# LUAT (cross-review luot 16, lop `khang-dinh-dinh-tinh-rong-hon-phep-do`): pham vi bia mo ma docstring D2 cua san pham KHAI.
# Vi tri cua lease CU mang `da_bi_thay_the` -> bia mo cua `lease_publish` THAY no hay khong. Doc lai bang HANH VI, khong doc ma.
PHAM_VI_BIA_MO = {"refs/heads": True, "refs/remotes": True, "refs/tags": False, "cay lam viec": False}
CAU_PHAM_VI_BIA_MO = ("mọi ref dưới `refs/heads` và `refs/remotes`", "KHÔNG đọc tag và KHÔNG đọc cây làm việc")


def _nap_lease_publish_cua_cay():
    """`ops/lease_publish.py` cua CAY duoi do (ban sao tam cua dot bien co ban rieng), KHONG phai ban cua kho that."""
    spec = importlib.util.spec_from_file_location("lease_publish_cua_cay_duoi_do", CAY / "ops" / "lease_publish.py")
    lp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lp)
    return lp


@ca
def t21b_bia_mo_D2_doc_dung_pham_vi_ref_ma_docstring_khai():
    """Cross-review luot 16 (`khang-dinh-dinh-tinh-rong-hon-phep-do`): docstring D2 tung khai bia mo doc "moi REF cuc bo" trong
    khi `_cac_ref_cuc_bo` chi doc `refs/heads` + `refs/remotes`. Ca nay DO pham vi tren `lease_publish` THAT: lease cu mang
    `da_bi_thay_the` dat lan luot o nhanh, ref remote, tag, va chi tren dia (khong commit) — bia mo thay hai cho dau, khong
    thay hai cho sau — roi doi docstring san pham noi DUNG pham vi ay. Lech mot trong hai chieu (ma doi pham vi, hoac docstring
    noi rong ra) => DO. Khong noi gi ve checkout cua runner: cau ay o docstring mang nhan KHONG DO DUOC."""
    lp = _nap_lease_publish_cua_cay()
    moi = {"lease_id": "moi-t21b", "thay_the_cho": ["cu-t21b"]}
    cu = "lease_id: cu-t21b\nda_bi_thay_the: moi-t21b\n"
    thay = {}
    for vi_tri in PHAM_VI_BIA_MO:
        with tempfile.TemporaryDirectory(prefix="cdn_bia_mo_") as d:
            kho = Path(d)
            git(kho, "init", "-q", "-b", "main")
            viet(kho, "README.md", "x\n")
            git(kho, "add", "-A")
            git(kho, "commit", "-q", "-m", "nen")
            git(kho, "checkout", "-q", "-b", "tam")
            viet(kho, "ops/leases/cu-t21b.yaml", cu)
            git(kho, "add", "-A")
            git(kho, "commit", "-q", "-m", "lease cu")
            x = git(kho, "rev-parse", "HEAD").stdout.decode().strip()
            git(kho, "checkout", "-q", "main")
            git(kho, "branch", "-q", "-D", "tam")
            bang(not (kho / "ops" / "leases" / "cu-t21b.yaml").exists(), f"fixture vo hieu ({vi_tri}): main khong duoc co lease cu")
            if vi_tri == "cay lam viec":
                viet(kho, "ops/leases/cu-t21b.yaml", cu)
            else:
                git(kho, "update-ref", {"refs/heads": "refs/heads/ops/x", "refs/remotes": "refs/remotes/origin/ops/x",
                                        "refs/tags": "refs/tags/t-bia-mo"}[vi_tri], x)
            with mock.patch.dict(os.environ, _env_git(), clear=True):
                try:
                    lp._kiem_bia_mo(moi, str(kho / "ops" / "leases" / "moi-t21b.yaml"), str(kho))
                    thay[vi_tri] = True
                except lp.Chan as e:
                    thay[vi_tri] = False if e.ma == lp.RC_NOI_DUNG and "da_bi_thay_the" in e.thong_diep else f"Chan la: {e}"
    bang(thay == PHAM_VI_BIA_MO, f"pham vi bia mo cua lease_publish lech LUAT ma docstring D2 khai: do {thay}, luat {PHAM_VI_BIA_MO}")
    doc = " ".join((ast.get_docstring(ast.parse((CAY / "ops" / "ci_duong_nhanh.py").read_text(encoding="utf-8"))) or "").split())
    thieu = [c for c in CAU_PHAM_VI_BIA_MO if c not in doc]
    bang(not thieu, f"docstring D2 phai noi DUNG pham vi bia mo da do, thieu: {thieu}")


# Cross-review luot 7 (lop kiem-re-cua-fail-close-chua-co-ca): moi CUA cua ba helper kiem-re mot chot rieng,
# do tren HANH VI (dau vao that/do gia), khong do chuoi. Moi ca co dot bien dich rieng trong DOT_BIEN.
@contextlib.contextmanager
def _cay_tam(tep):
    tam = Path(tempfile.mkdtemp(prefix="cdn_cua_"))
    try:
        for d, nd in tep.items():
            viet(tam, d, nd)
        yield tam
    finally:
        shutil.rmtree(tam, ignore_errors=True)


@ca
def t20h_kiem_yaml_duoi_yml_ngoai_lease_do():
    m = nap_module()
    with _cay_tam({"ops/land/hong.yml": "a: [1, 2\n"}) as tam:
        loi = m.kiem_yaml({"ops/land/hong.yml"}, tam)
        bang(len(loi) == 1 and "hong.yml" in loi[0], f"`.yml` ngoai lease hong phai thanh loi YAML, duoc {loi}")


@ca
def t20i_tep_da_xoa_khong_cat_vong_kiem_yaml():
    m = nap_module()
    with _cay_tam({"ops/land/b-hong.yaml": "a: [1, 2\n"}) as tam:
        loi = m.kiem_yaml({"ops/land/a-da-xoa.yaml", "ops/land/b-hong.yaml"}, tam)
        bang(len(loi) == 1 and "b-hong.yaml" in loi[0],
             f"tep da xoa xep TRUOC khong duoc cat vong: tep hong xep sau van phai thanh loi, duoc {loi}")


@ca
def t20j_thieu_pyyaml_la_khong_do_duoc():
    m = nap_module()
    with _cay_tam({"ops/land/x.yaml": "a: 1\n", "ops/leases/l.yaml": "lease_id: l\n"}) as tam:
        log = []
        with mock.patch.dict(sys.modules, {"yaml": None}):
            loi_y = m.kiem_yaml({"ops/land/x.yaml"}, tam)
            loi_l = m.kiem_lease({"ops/leases/l.yaml"}, tam, chay_gia(log=log), None, tempfile.TemporaryFile("w+"))
        bang(len(loi_y) == 1 and "KHONG DO DUOC" in loi_y[0], f"kiem_yaml thieu PyYAML phai DO, duoc {loi_y}")
        bang(len(loi_l) == 1 and "KHONG DO DUOC" in loi_l[0] and not log,
             f"kiem_lease thieu PyYAML phai DO va khong goi validator, duoc {loi_l} / {log}")


@ca
def t20k_kiem_lease_nem_va_nhieu_tai_lieu_do():
    m = nap_module()
    with _cay_tam({"ops/leases/con.yaml": LEASE_CON_HAN_THIEU, "ops/leases/hai.yaml": "lease_id: a\n---\nlease_id: b\n"}) as tam:
        bo_dem = tempfile.TemporaryFile("w+")
        loi = m.kiem_lease({"ops/leases/con.yaml"}, tam, chay_gia(nem=SuDoGia("spawn no")), None, bo_dem)
        bang(len(loi) == 1 and "KHONG DO DUOC" in loi[0], f"validator lease NEM phai thanh loi, duoc {loi}")
        bang(m.kiem_yaml({"ops/leases/hai.yaml"}, tam) == [], "fixture vo hieu: kiem_yaml (safe_load_all) phai CHO QUA tep nhieu tai lieu")
        log = []
        loi = m.kiem_lease({"ops/leases/hai.yaml"}, tam, chay_gia(log=log), None, bo_dem)
        bang(len(loi) == 1 and "khong parse duoc" in loi[0] and not log,
             f"lease NHIEU tai lieu: chi nhanh parse cua kiem_lease bat duoc, phai DO, duoc {loi} / {log}")


@ca
def t20l_han_lease_timestamp_yaml_khong_nhay_ngoac():
    """Lease that `quy-trinh-lap-review-r15-g16-claude.yaml` ghi han KHONG nhay ngoac => PyYAML tra datetime, khong phai str."""
    m = nap_module()
    with _cay_tam({"ops/leases/tran.yaml": "lease_id: t\nlease_expires_at_utc: 2020-01-01T00:00:00Z\n"}) as tam:
        log = []
        m.kiem_lease({"ops/leases/tran.yaml"}, tam, chay_gia(log=log), None, tempfile.TemporaryFile("w+"))
        bang(len(log) == 1 and log[0][1:3] == ["-B", "-c"],
             f"han datetime da qua phai di nhanh HET HAN (kiem bo_qua_han), khong phai `check`: {log}")


@ca
def t20m_diff_check_nem_hoac_git_loi_do():
    m = nap_module()
    loi = m.kiem_diff_check(env_pr(), chay_gia(nem=SuDoGia("git no")))
    bang(len(loi) == 1 and "KHONG DO DUOC" in loi[0], f"git diff --check NEM phai thanh loi, duoc {loi}")
    loi = m.kiem_diff_check(env_pr(), chay_gia(b"fatal: bad object", rc=128))
    bang(len(loi) == 1 and "rc=128" in loi[0], f"git diff --check rc=128 phai thanh loi, duoc {loi}")


# ---------------------------------------------------------------- tầng 2: cấu trúc ci.yml
class YamlKhacGitHub(ValueError):
    """Cau truc PyYAML CO THE doc KHAC GitHub (chua do tren GitHub — loader nghiem tu choi ca hai dang cho chac): khoa trung
    (PyYAML lay ban CUOI, im lang) hoac khoa gop `<<`."""


class _LoaderNghiem(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        for k, _ in node.value:
            if k.tag == "tag:yaml.org,2002:merge" or getattr(k, "value", None) == "<<":
                raise YamlKhacGitHub(f"khoa gop `<<` o dong {k.start_mark.line + 1}")
        thay = set()
        for k, _ in node.value:
            if k.tag == "tag:yaml.org,2002:merge":
                continue   # chi den day khi chot tren bi go (dot bien): de PyYAML gop im lang nhu ban goc cua no
            khoa = self.construct_object(k, deep=deep)
            if khoa in thay:
                raise YamlKhacGitHub(f"khoa trung {khoa!r} o dong {k.start_mark.line + 1}")
            thay.add(khoa)
        return super().construct_mapping(node, deep=deep)


def doc_wf_tu(van_ban):
    """Luot 5 (lop chot-yaml, cua 'bo phan tich cua test khac GitHub' — chua do tren GitHub): moi ca `y*` doc qua loader NGHIEM
    nay."""
    try:
        return yaml.load(van_ban, Loader=_LoaderNghiem)
    except YamlKhacGitHub as e:
        bang(False, f"ci.yml: {e} — ca `y*` co the do mot cau truc KHAC cai GitHub chay")


def doc_wf():
    return doc_wf_tu((CAY / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))


def chuan_hoa_if(gia_tri):
    if isinstance(gia_tri, bool):
        return str(gia_tri).lower()
    s = str(gia_tri).strip()
    m = re.fullmatch(r"\$\{\{(.*)\}\}", s, re.S)
    return re.sub(r"\s+", " ", (m.group(1) if m else s).strip())


def buoc(wf, job):
    return (wf["jobs"][job].get("steps") or [])


def bo_qua(wf=None):
    """{job: {buoc bi bo o duong nhanh: if chuan hoa}} SUY tu `ci.yml` theo TAP_CHO_PHEP (luat o y03, khong o day)."""
    wf = wf or doc_wf()
    return {job: {ten_buoc(b): chuan_hoa_if(b["if"]) if "if" in b else None for b in buoc(wf, job)
                  if ten_buoc(b) not in TAP_CHO_PHEP
                  and not (ten_buoc(b).startswith("DUONG_NHANH - ") and "if" in b and chuan_hoa_if(b["if"]) == NHANH)}
            for job in JOB_LAN_LUU_TRU}


def ten_buoc(b):
    return b.get("name") or b.get("uses") or ""


def tim_buoc(wf, job, ten):
    r = [b for b in buoc(wf, job) if ten_buoc(b) == ten]
    bang(len(r) == 1, f"{job}: phai co DUNG MOT buoc ten {ten!r}, thay {len(r)}")
    return r[0]


# ---------------------------------------------------------------- wp1113 (CI-LAN-LUU-TRU r1): lan luu tru
def raw3(*ban_ghi):
    """Dau ra `--raw -z` gia: moi phan tu (mode_cu, mode_moi, trang_thai, duong)."""
    return b"".join(f":{cu} {moi} {'0' * 40} {'1' * 40} {tt}".encode() + b"\0" + d.encode() + b"\0" for cu, moi, tt, d in ban_ghi)


@ca
def t50_ma_cap_nong_ve_day_du():
    """A1: ma dat THANG duoi mot tien to ve DAY_DU; ban sao sau hon va ho so `.yaml` cap nong van duong nhanh."""
    m = nap_module()
    for tep, mong in (("ops/land/x.py", "day_du"), ("ops/reviews/x.SH", "day_du"), ("ops/specs/x.ps1", "day_du"),
                      ("ops/reviews/a/run/x.py", "duong_nhanh"), ("ops/land/x.yaml", "duong_nhanh"), ("ops/land/py", "duong_nhanh")):
        che_do, ly_do = phan_loai_gia(m, [tep])
        bang(che_do == mong, f"{tep}: phai {mong}, duoc {che_do!r}: {ly_do}")


@ca
def t51_luat_mode_va_dac_ta_da_co():
    """A1b + A2: mode phia moi 100755/120000/160000, doi mode (ca hai chieu), sua/xoa spec DA CO ve DAY_DU; them spec moi,
    sua/xoa ho so khac, them tep 100644 van duong nhanh. Moi o mot ban ghi raw rieng tren ca ba cap."""
    m = nap_module()
    for cu, moi, tt, d, mong in (
            ("000000", "100755", "A", "ops/land/a.md", "day_du"), ("000000", "120000", "A", "ops/land/a.md", "day_du"),
            ("000000", "160000", "A", "ops/land/a.md", "day_du"), ("100644", "100755", "M", "ops/land/a.md", "day_du"),
            ("100755", "100644", "M", "ops/land/a.md", "day_du"), ("100755", "100755", "M", "ops/land/a.md", "day_du"),
            ("100644", "100644", "M", "ops/specs/a.md", "day_du"), ("100644", "000000", "D", "ops/specs/a.md", "day_du"),
            ("000000", "100644", "A", "ops/specs/moi.md", "duong_nhanh"), ("100644", "100644", "M", "ops/land/a.md", "duong_nhanh"),
            ("100644", "000000", "D", "ops/land/a.md", "duong_nhanh"), ("100755", "000000", "D", "ops/land/a.md", "duong_nhanh")):
        r = raw3((cu, moi, tt, d))
        che_do, ly_do = phan_loai_gia(m, [d], raw={"ba_cham": r, "cay": r, "hop": r})
        bang(che_do == mong, f"{cu}->{moi} {tt} {d}: phai {mong}, duoc {che_do!r}: {ly_do}")


@ca
def t57_xoa_tep_tai_lieu_con_trich_kiem_re_do():
    """DO6 cua dac ta: diff xoa ho so VAN o duong nhanh (khong ne loi sang DAY_DU); `kiem_xoa_bi_trich` (buoc kiem-re) DO khi
    tai lieu trong TAI_LIEU_TRICH con trich; khong ai trich ⇒ khong loi; git grep loi/rong voi rc=0/nem ⇒ loi KHONG DO DUOC."""
    m = nap_module()
    r = raw3(("100644", "000000", "D", "ops/land/a.md"))
    gia = {"ba_cham": r, "cay": r, "hop": r}
    bang(phan_loai_gia(m, ["ops/land/a.md"], raw=gia, trich=(0, b"GOC_B:docs/x.md\0"))[0] == "duong_nhanh",
         "xoa tep bi trich phai VAN duong nhanh de kiem-re chay")
    for trich, dau in (((0, b"GOC_B:docs/x.md\0"), "xoa tep tai lieu con trich ['ops/land/a.md']"), ((1, b""), None),
                       ((2, b""), "KHONG DO DUOC: git grep"), ((0, b""), "KHONG DO DUOC: git grep"),
                       (OSError("x"), "KHONG DO DUOC: git grep")):
        loi = m.kiem_xoa_bi_trich(env_pr(), chay_gia(nul("ops/land/a.md"), raw=gia, trich=trich))
        bang(loi == [] if dau is None else (len(loi) == 1 and dau in loi[0]), f"trich={trich!r}: phai {dau}, duoc {loi}")
    log = []
    bang(m.kiem_xoa_bi_trich(env_pr(), chay_gia(nul("ops/land/moi.md"), log=log, trich=(0, b"GOC_B:docs/x.md\0"))) == []
         and not any(a[:2] == ["git", "grep"] for a in map(bo_attr_source, log)), "khong co D thi khong loi, khong goi git grep")
    log = []
    m.xoa_bi_trich(env_pr(), {"ops/land/a.md": [("100644", "000000", "D")]}, chay_gia(log=log))
    lenh = next((a for a in map(bo_attr_source, log) if a[:2] == ["git", "grep"]), None)
    bang(lenh is not None and "-F" in lenh and lenh[-8:] == [HOP_GIA, "--", "docs", "references", "CHANGELOG.md", "SKILL.md",
         "CLAUDE.md", "CONTEXT.md"], f"git grep phai tim chuoi co dinh tren cay MERGE, dung pham vi: {lenh}")


def _env_su_kien(su_kien, goc, hop, **them):
    e = {"CI_DUONG_NHANH_SU_KIEN": su_kien, "CI_DUONG_NHANH_GOC": goc, "CI_DUONG_NHANH_MERGE": hop}
    e.update(them)
    return e


@ca
def t52_push_phan_loai_fail_close():
    """A4: push ⇒ diff `before..sha` tren git that; before vang, toan so khong, sai mau, khong la to tien, diff rong, git loi ⇒ DAY_DU."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, goc, dau):
        def pl(e, chay=chay_that):
            return m.phan_loai(e, chay, kho)
        bang(pl(_env_su_kien("push", goc, dau))[0] == "duong_nhanh", "push thuan ho so phai duong nhanh")
        for ten, e in (("before vang", _env_su_kien("push", "", dau)), ("before toan 0", _env_su_kien("push", "0" * 40, dau)),
                       ("before sai mau", _env_su_kien("push", goc[:7], dau)), ("khong la to tien", _env_su_kien("push", dau, goc)),
                       ("diff rong", _env_su_kien("push", dau, dau))):
            che_do, ly_do = pl(e)
            bang(che_do == "day_du", f"push {ten}: phai day_du, duoc {che_do!r}: {ly_do}")
        bang(pl(_env_su_kien("push", goc, dau), chay_gia(nul("ops/land/x.yaml"), rc=128))[0] == "day_du", "push git loi phai day_du")
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n", "scripts/y.py": "x\n"}) as (kho, goc, dau):
        bang(m.phan_loai(_env_su_kien("push", goc, dau), chay_that, kho)[0] == "day_du", "push co ma phai day_du")


@ca
def t53_dispatch_input_che_do():
    """A5: dispatch ⇒ diff merge-base(origin/<mac dinh>, sha)..sha; `day_du` ⇒ day du; vang ⇒ nhu `tu_dong`; la ⇒ day du;
    diff rong (dispatch tren chinh nhanh mac dinh) ⇒ day du; thieu ref / ten nhanh hong ⇒ day du."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, goc, dau):
        git(kho, "update-ref", "refs/remotes/origin/main", goc)
        def pl(vao, hop=dau, nhanh="main"):
            return m.phan_loai(_env_su_kien("workflow_dispatch", "", hop, CI_DUONG_NHANH_CHE_DO_VAO=vao,
                                            CI_DUONG_NHANH_NHANH_MAC_DINH=nhanh), chay_that, kho)
        for vao in ("tu_dong", ""):
            bang(pl(vao)[0] == "duong_nhanh", f"dispatch che_do={vao!r} tren ho so phai duong nhanh: {pl(vao)}")
        for ten, kq in (("day_du", pl("day_du")), ("la TU_DONG", pl("TU_DONG")), ("la x", pl("x")), ("diff rong", pl("tu_dong", goc)),
                        ("thieu ref", pl("tu_dong", nhanh="khong-co")), ("ten nhanh hong", pl("tu_dong", nhanh="../main"))):
            bang(kq[0] == "day_du", f"dispatch {ten}: phai day_du, duoc {kq}")
        bang(m.phan_loai(_env_su_kien("workflow_dispatch", "", dau, CI_DUONG_NHANH_CHE_DO_VAO=1,
                                      CI_DUONG_NHANH_NHANH_MAC_DINH="main"), chay_that, kho)[0] == "day_du", "input khong phai str phai day_du")


@ca
def t55_kiem_re_chay_validator_land_toan_cay():
    """Uy nhiem DO4: `kiem-re` goi `ops/land_evidence_nguon.py --root .` DUNG mot lan; validator DO ⇒ kiem-re DO."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, goc, dau):
        LAND_GOI.clear()
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0 and len(LAND_GOI) == 1 and LAND_GOI[0][-3:] == ["ops/land_evidence_nguon.py", "--root", "."],
             f"kiem-re phai goi validator land DUNG mot lan tren toan cay: rc={rc} goi={LAND_GOI}: {log}")
    def hong(argv, **kw):
        return KQ(3, b"L6 CHO_DIEN\n") if "ops/land_evidence_nguon.py" in argv else KQ(0, b"")
    bang(m.kiem_land_evidence(ROOT_THAT, hong) and not m.kiem_land_evidence(ROOT_THAT, lambda a, **k: KQ(0, b"")),
         "validator land DO phai thanh loi; DAT thi khong loi")


@ca
def t1535_kiem_re_chay_luat_l6_toan_cay():
    """wp1535, uy nhiem DO7: `kiem-re` goi `ops/kiem_ho_so_land.py --root .` DUNG mot lan; ma thoat khac khong hay ngoai le
    thi ra dung mot loi neu ten ho so truot; ma khong thi khong loi."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, goc, dau):
        L6_GOI.clear()
        rc, log = kiem_re(m, kho, goc, dau)
        bang(rc == 0 and len(L6_GOI) == 1 and L6_GOI[0][-3:] == ["ops/kiem_ho_so_land.py", "--root", "."],
             f"kiem-re phai goi luat L-6 DUNG mot lan tren toan cay: rc={rc} goi={L6_GOI}: {log}")
    dong = "DAT ops/land/a-land-evidence.yaml — du\nTRUOT ops/land/b-land-evidence.yaml — trượt\nDAT ops/land/c-land-evidence.yaml — du\nTỔNG: x\n"
    for rc in (1, 2, 3, None):
        loi = m.kiem_ho_so_land(ROOT_THAT, lambda a, rc=rc, **k: KQ(rc, dong.encode()))
        bang(len(loi) == 1 and f"kiem_ho_so_land rc={rc}:" in loi[0] and "TRUOT ops/land/b-land-evidence.yaml" in loi[0], f"rc={rc}: {loi}")

    def nem(*a, **k):
        raise OSError("x")
    bang(m.kiem_ho_so_land(ROOT_THAT, nem) == ["KHONG DO DUOC: kiem_ho_so_land nem OSError"], "ngoai le phai thanh KHONG DO DUOC")
    bang(m.kiem_ho_so_land(ROOT_THAT, lambda a, **k: KQ(0, b"")) == [], "rc 0 thi khong loi")


# A7c (dac ta CI-LAN-LUU-TRU r1, muc tap cho phep): bo dau do CO DINH tren bon tien to; moi dau do phai bi DUNG validator da uy
# nhiem bat, bang DAU RIENG cua no. Validator du lieu = tap cho phep tru buoc setup va tru `ci-duong-nhanh selftest` (buoc
# chua chinh harness nay — chay no la de quy). Lenh lay tu CHINH ci.yml; buoc mang `che_do` thi khong con o duong nhanh.
BUOC_SETUP = frozenset({"Force LF checkout (hash parity với manifest)", "actions/checkout@v4", "actions/setup-python@v5",
                        "cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)", "NGHI - in nhom selftest duoc nghi"})
BUOC_HARNESS = "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)"
KIEM_RE = "DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)"
DAU_DO = {   # ten: (thay doi tren cay, buoc phai bat, dau rieng trong dau ra)
    "DO1": ({"ops/leases/zz-dau-do-do1.yaml": b"schema_version: 2\nlease_id: zz-dau-do-do1\n"}, KIEM_RE, "kiem lease rc="),
    "DO2": ("sai_bam_bien_nhan", KIEM_RE, "ca du lieu cua lease_publish_test"),
    "DO3": ({"ops/reviews/zz-dau-do-do3-verdict.md": b"# verdict mo coi\n"}, KIEM_RE, "ca du lieu cua lease_publish_test"),
    "DO4": ({"ops/land/zz-dau-do-do4-land-evidence.yaml": b"packet_id: zz\ntrang_thai_packet:\n  landed: true\n"
             b"post_merge_checks: CHO_DIEN\nbookkeeping: CHO_DIEN\n"}, KIEM_RE, "land_evidence_nguon rc="),
    "DO5": ({"ops/specs/zz-dau-do-do5.md": b"first\rsecond\n"}, "eol-policy survey", "LONE_CR_IN_INDEX"),
    # DO6: xoa (gia tri None) tep ma mot ADR trong `docs/adr/` trich. doc-claims-check coi tep da xoa trong lich su la PATH_DELETED
    # (advisory, rc=0) tren CA HAI duong; nen diff van duong nhanh va kiem-re (`kiem_xoa_bi_trich`) DO.
    "DO6": ({"ops/land/pr909-wp748-r25-land-evidence.yaml": None}, KIEM_RE, "xoa tep tai lieu con trich ['ops/land/pr909-wp748-r25-land-evidence.yaml']"),
    # DO7 (wp1535): them mot dong chu thich vao ho so ma `MIEN_TRU` da ghim bam; `land_evidence_nguon` van DAT, chi luat L-6 DO. Sua ho so
    # ay cho dung thi bam lech, nen PR do phai go muc mien tru va doi mau nay cung luc.
    "DO7": ("doi_ho_so_mien_tru", KIEM_RE, "kiem_ho_so_land rc=3: LOI ops/land/pr1614-wp1604-land-evidence.yaml"),
}


# Bang uy nhiem (dac ta CI-LAN-LUU-TRU r1, phep do dau do): moi buoc bi bo o duong nhanh dung mot dong. Do tren 591cc9d (= 3bdd987
# + commit CI cua packet, khong doi du lieu ho so): `khong_doi_mau` = nen va nen+DO1..DO6 cung rc; `uy_nhiem` = doi mau va buoc con chay bat; `cai_dat` = cai/tai cong cu,
# khong kiem cay (buoc chay test/kiem-tra KHONG duoc gan loai nay); `chua_do` = CHUA do. t58 khoa: thieu/thua dong, gia tri la ⇒ DO.
UY_NHIEM_GOC = "591cc9d"
CAI_DAT_HOP_LE = ("cài actionlint", "cài shellcheck", "cài rg", "cài Ruff", "cài Python 3.11", "tai len gate-evidence", "actions/upload-artifact@",
                  "actions/download-artifact@")   # danh sach CHO PHEP, khong do tu khoa trong `run:`
UY_NHIEM = {
    ('gate', 'cài actionlint cho G5'): 'cai_dat',
    ('gate', 'cài shellcheck cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate', 'cài rg cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate', 'cài Ruff 0.17.8 và in probe dương'): 'cai_dat',
    ('gate', 'G5 kiem ban ke cong cu + T1..T8 (packet'): 'khong_doi_mau',
    ('gate', 'PR head contains required EOL base'): 'khong_doi_mau',
    ('gate', 'py_compile'): 'khong_doi_mau',
    ('gate', 'cài Python 3.11 cho bước biên dịch'): 'cai_dat',
    ('gate', 'bien dich Python 3.11 (.claude/dev, ops)'): 'khong_doi_mau',
    ('gate', 'codex credential selftest (packet #300)'): 'khong_doi_mau',
    ('gate', 'idiom-ba-ten selftest'): 'khong_doi_mau',
    ('gate', 'eol-policy selftest'): 'khong_doi_mau',
    ('gate', 'pre-push selftest'): 'khong_doi_mau',
    ('gate', 'bundled-fragment check (topology gói)'): 'khong_doi_mau',
    ('gate', 'gen_instructions selftest'): 'khong_doi_mau',
    ('gate', 'command-registry unit test (AG-T0-03)'): 'khong_doi_mau',
    ('gate', 'tl selftest (luot PR — khong sinh bang chung)'): 'khong_doi_mau',
    ('gate', 'tl selftest (co bang chung exact-identity)'): 'khong_doi_mau',
    ('gate', 'tai len gate-evidence'): 'cai_dat',
    ('gate', 'workflow-audit strict'): 'khong_doi_mau',
    ('gate', 'golden-test'): 'khong_doi_mau',
    ('gate', 'determinism-audit strict'): 'khong_doi_mau',
    ('gate', 'ci-phamvi guard (bang phu thuoc khop ma)'): 'khong_doi_mau',
    ('gate', 'ci-phamvi selftest (phan chung — cong co rang)'): 'khong_doi_mau',
    ('gate', 'release-check full'): 'khong_doi_mau',
    ('gate', 'release-verify strict (lane LAND — manifest committed)'): 'khong_doi_mau',
    ('gate', 'release-verify strict (lane WORKER — manifest TẠM ngoài repo)'): 'khong_doi_mau',
    ('gate', 'release-bundle x2 cùng SHA-256'): 'khong_doi_mau',
    ('gate', 'tl_boot smoke'): 'khong_doi_mau',
    ('gate', 'cài Python 3.11 cho launcher_test'): 'cai_dat',
    ('gate', 'launcher_test tron bo (Python 3.11, PR cham launcher)'): 'khong_doi_mau',
    ('gate-ops', 'cài shellcheck cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate-ops', 'cài rg cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate-ops', 'cài actionlint cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate-ops', 'lease-publish selftest (đo lại setup sau G5)'): 'uy_nhiem: DO1/DO2/DO3 -> kiem-re (CA_DU_LIEU t23, t26, t27)',
    ('gate-ops', 'don-ref selftest (chốt xoá ref)'): 'khong_doi_mau',
    ('gate-ops', 'don-nhanh selftest (chốt xoá nhánh)'): 'khong_doi_mau',
    ('gate-ops', 'bo ca gate chay TRONG cgroup duoc uy quyen (Linux)'): 'chua_do',   # container o cgroup goc: buoc exit 1
    ('gate-ops', 'gate lifecycle selftest (nen khong co cgroup)'): 'khong_doi_mau',
    ('gate-registry', 'cài actionlint cho G5'): 'cai_dat',
    ('gate-registry', 'cài shellcheck cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate-registry', 'cài rg cho G5 (cài xong đo lại)'): 'cai_dat',
    ('gate-registry', 'cài Ruff 0.17.8 và in probe dương'): 'cai_dat',
    ('gate-registry', 'G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6'): 'khong_doi_mau',
    ('gate-registry', 'test registry (phạm vi + các bộ chưa được nối)'): 'uy_nhiem: DO4, DO7 -> kiem-re (kiem_land_evidence, kiem_ho_so_land); bo con lai khong_doi_mau',
    ('gate-nhanh-manh', 'chạy mảnh nhanh_don_duoc (targeted_mutant_gate)'): 'khong_doi_mau',
    ('gate-nhanh-manh', 'actions/upload-artifact@v4'): 'cai_dat',
    ('gate-nhanh-gop', 'actions/download-artifact@v4'): 'cai_dat',
    ('gate-nhanh-gop', 'gộp mảnh nhanh_don_duoc (targeted_mutant_gate)'): 'khong_doi_mau',
}


# Validator du lieu KHONG chay trong harness, kem phep do tay. Phep so tap trong t56 bat validator lang le bien mat.
VALIDATOR_DO_TAY = {"bien-nhan v2 selftest": "429s > han 120s cua tien trinh con dot bien; do tay 01-11 tren 3bdd987: nen rc=0, "
                                             "DO2 rc=1 (DO2 con do kiem-re bat trong harness)"}


def _lenh_validator(ten):
    """Lenh `run:` cua buoc `ten` (gate hoac gate-ops) trong ci.yml dang do; None neu buoc vang hoac mang che_do."""
    for job in ("gate", "gate-ops"):
        for b in buoc(doc_wf(), job):
            if ten_buoc(b) == ten:
                return None if "che_do" in str(b.get("if", "")) and ten != KIEM_RE else str(b.get("run", ""))
    return None


@ca
def t58_bang_uy_nhiem_phu_dung_buoc_bi_bo():
    """A7: UY_NHIEM co DUNG mot dong cho moi buoc bi bo (suy tu ci.yml qua bo_qua), gia tri thuoc bon loai, uy nhiem tro kiem-re."""
    can = {(job, ten) for job, ds in bo_qua().items() for ten in ds}
    bang(set(UY_NHIEM) == can, f"UY_NHIEM lech buoc bi bo: thieu {sorted(can - set(UY_NHIEM))[:3]}, thua {sorted(set(UY_NHIEM) - can)[:3]}")
    la = {k: v for k, v in UY_NHIEM.items() if v not in ("khong_doi_mau", "cai_dat", "chua_do")
          and not (v.startswith("uy_nhiem: DO") and "-> kiem-re (" in v)}
    bang(not la, f"gia tri uy nhiem la: {la}")
    dk = next(v for (job, ten), v in UY_NHIEM.items() if job == "gate-registry" and ten.startswith("test registry"))
    bang(re.findall(r"DO\d+", dk) == ["DO4", "DO7"] and "kiem_land_evidence, kiem_ho_so_land" in dk, f"dong `test registry` phai tro DO4 va DO7: {dk}")
    gia = [k for k, v in UY_NHIEM.items() if v == "cai_dat" and not k[1].startswith(CAI_DAT_HOP_LE)]
    bang(not gia, f"chi buoc cai cong cu / tai artifact duoc gan cai_dat (cross-review offline luot 2-3): {gia}")


def lenh_bash_cho_python(lenh, exe):
    """wp1554 (lop `du-lieu-runtime-chen-vao-chuoi-dien-giai-khong-thoat`): thay `^python ` cua lenh `run:` bang `exe` cho
    `bash -c`. Hai trinh dien giai doc chuoi nay, moi cai mot cach thoat: (D1a) khuon thay the cua `re` dien giai `\\` va
    `\\g<..>` nen `repl` phai la HAM; (D1b) bash tach o dau cach va nuot `\\` nen `exe` phai qua `shlex.quote`. Do tren
    Windows tai 4f954fe (#1554 comment 7197754641): thieu D1a ra `bad escape \\P`, thieu D1b ra `C:Program: command not found`."""
    tien_to = shlex.quote(exe) + " "
    return re.sub(r"(?m)^python ", lambda _m: tien_to, lenh)


@ca
def t56b_lenh_bash_cho_python_doc_lap_nen():
    """wp1554 D1a+D1b, DOC LAP NEN: exe dung san co dau gach nguoc, tham chieu nhom cua `re`, dau cach, dau nhay don. Moi dong `python ...`
    sau khi thay phai `shlex.split` ra DUNG exe tung byte roi DUNG phan con lai; dong khac giu nguyen. Ca nay khong can Windows."""
    lenh = "python ops/a.py --x 1\necho python khong_doi\npython -c \"print('ok')\"\n  python thut_dau_khong_doi"
    for exe in (r"C:\Program Files\Py\python.exe", r"C:\Users\U\1\g<0>\python.exe", "/tmp/a b/py thon", "/tmp/o'k/python"):
        try:
            ra = lenh_bash_cho_python(lenh, exe)
        except re.error as e:
            bang(False, f"exe {exe!r}: khuon thay the cua re dien giai exe ({e}) => repl phai la ham (D1a)")
        dong_vao, dong_ra = lenh.split("\n"), ra.split("\n")
        bang(len(dong_ra) == len(dong_vao), f"exe {exe!r}: so dong doi {len(dong_vao)} -> {len(dong_ra)}")
        for vao, ra_ in zip(dong_vao, dong_ra):
            if not vao.startswith("python "):
                bang(ra_ == vao, f"exe {exe!r}: dong khong bat dau bang `python ` phai giu nguyen: {vao!r} -> {ra_!r}")
                continue
            tach = shlex.split(ra_)
            bang(tach[:1] == [exe] and tach[1:] == shlex.split(vao)[1:],
                 f"exe {exe!r}: bash phai thay DUNG exe roi DUNG phan con lai (D1b: shlex.quote): {vao!r} -> {tach!r}")


@ca
def t56c_chinh_sach_han_tien_trinh_con():
    """wp1599 (lop `thoi-han-ca-hieu-chinh-theo-runner-linux`, quyet dinh goc moi): MOT chinh sach han ap KHI CHAY tai
    `Popen.communicate`/`Popen.wait`, khong phu thuoc cu phap loi goi. Moi duong vao mot chot: he so theo nen · han tu khoa ·
    han theo vi tri · loi goi long khong nhan hai lan · het han ghi dau ke ca khi ca tu bat · ngoai le van di len · cai dat
    dung mot lan · `main` da cai."""
    bang(he_so_nen("Linux") == 1, "Linux giu nguyen han")
    for nen in ("Windows", "Darwin"):
        bang(he_so_nen(nen) == HE_SO_THOI_HAN_NEN_KHAC > 1, f"{nen}: phai nhan he so > 1")
    bat, dau = [], []

    def goc_gia(self, *a, **kw):
        bat.append((a, dict(kw)))
        if kw.get("long"):
            return boc(self, timeout=7)
        if kw.get("het_han"):
            raise subprocess.TimeoutExpired(["lenh-gia"], kw.get("timeout"))
        return "ok"
    boc = _boc_han(goc_gia, 1)
    with mock.patch.object(platform, "system", lambda: "Windows"), \
         mock.patch.dict(globals(), {"ghi_dau_het_han": lambda e: dau.append(e)}):
        bat.clear(); boc(None, timeout=10)
        bang(bat[-1][1]["timeout"] == 10 * HE_SO_THOI_HAN_NEN_KHAC, f"han tu khoa phai nhan he so: {bat}")
        bat.clear(); boc(None, "dau-vao", 10)
        bang(bat[-1][0] == ("dau-vao", 10 * HE_SO_THOI_HAN_NEN_KHAC), f"han theo vi tri phai nhan he so: {bat}")
        bat.clear(); boc(None)
        bang(bat[-1] == ((), {}), f"khong co han thi khong them han: {bat}")
        bat.clear(); boc(None, timeout=10, long=True)
        bang([kw.get("timeout") for _, kw in bat] == [10 * HE_SO_THOI_HAN_NEN_KHAC, 7],
             f"loi goi LONG ben trong khong duoc nhan lan hai: {bat}")
        try:
            boc(None, timeout=5, het_han=True)
            di_len = False
        except subprocess.TimeoutExpired:
            di_len = True
        bang(di_len, "het han phai tiep tuc di len cho ca xu")
        bang(len(dau) == 1 and dau[0].timeout == 5 * HE_SO_THOI_HAN_NEN_KHAC, f"het han phai ghi dau dung mot lan: {dau}")
    with mock.patch.object(platform, "system", lambda: "Linux"):
        bat.clear(); boc(None, timeout=10)
        bang(bat[-1][1]["timeout"] == 10, f"Linux giu nguyen han: {bat}")
    for ten in ("communicate", "wait"):
        f = getattr(subprocess.Popen, ten)
        bang(getattr(f, "_wp1599_goc", None) is getattr(_GOC_POPEN, ten),
             f"Popen.{ten} phai duoc main boc DUNG MOT lan quanh ham goc: {f!r}")
    cai_chinh_sach_han()
    bang(all(getattr(getattr(subprocess.Popen, t), "_wp1599_goc", None) is getattr(_GOC_POPEN, t) for t in ("communicate", "wait")),
         "cai lai khong duoc boc chong")
    tren_that = []
    with mock.patch.dict(globals(), {"ghi_dau_het_han": lambda e: tren_that.append(e)}):
        try:
            subprocess.run([sys.executable, "-c", "import time; time.sleep(30)"], capture_output=True, timeout=0.3)
        except subprocess.TimeoutExpired:
            pass
    bang(len(tren_that) == 1, f"het han that qua subprocess.run phai ghi dau dung mot lan: {tren_that}")


@ca_tu_kiem
def t56d_phan_hang_het_han_khong_thanh_giet():
    """wp1599: het han => hang `HET_HAN`, KHONG phai `GIET` (ke ca khi ma thoat la ca DO dung ten, nhu ca tu bat ngoai le roi
    `bang`). r2: dau CHI den tu kenh rieng (van ban gia trong dau ra khong tinh — F14; doi/dong stderr khong mat dau — F13); han
    ngoai cua `chay_con` het la `HET_HAN` (F12); hang tong uu tien `HET_HAN` o bat ky ca dich nao (F12)."""
    dau = f"{DAU_HET_HAN} bash.exe 330"
    for rc in (0, 3, 4, None):
        bang(phan_hang(rc, "DO:t20zm_vong:x\n", "t20zm_vong", [dau]) == "HET_HAN", f"ma thoat {rc} co dau tu kenh phai la HET_HAN")
    gia = f"DO:t20zm_vong:loi\n{dau}\nx\x0b{dau}\n"
    bang(phan_hang(3, gia, "t20zm_vong") == "GIET", "van ban gia dau trong dau ra (ca vertical tab) khong phai dau het han")
    bang(tom_tat_dau_ra("y" * 400 + "\nDO:x:y\n", [dau]) == [dau], "tom tat phai giu dau het han tu kenh")
    bang(tom_tat_dau_ra("a\nb\nDO:x:y\n") == ["DO:x:y"], "khong co dau thi giu dong cuoi")
    # kenh: ghi_dau ghi vao tep kenh ke ca khi stderr hong, va khong nuot ngoai le goc
    fd, kenh = tempfile.mkstemp(prefix="cdn_t56d_")
    os.close(fd)
    try:
        def hong(*a):
            raise OSError(9, "fd dong")
        with mock.patch.dict(os.environ, {BIEN_KENH_HET_HAN: kenh}), mock.patch.object(os, "write", hong):
            try:
                ghi_dau_het_han(subprocess.TimeoutExpired(["/x/lenh-gia"], 7))
                loi = None
            except Exception as ex:
                loi = type(ex).__name__
        bang(loi is None, f"stderr hong khong duoc lam ghi_dau nem ({loi}) — phai nhuong cho ngoai le het han goc")
        bang(Path(kenh).read_text(encoding="utf-8").splitlines() == [f"{DAU_HET_HAN} lenh-gia 7"],
             f"dau phai vao kenh du stderr hong: {Path(kenh).read_text(encoding='utf-8')!r}")
        Path(kenh).write_text("", encoding="utf-8")
        with mock.patch.dict(os.environ, {BIEN_KENH_HET_HAN: kenh}), \
                mock.patch.object(os, "write", lambda *a: 0):   # r3 (surrogateescape); W1: khong ro dau ra stderr pha CA
            try:
                ghi_dau_het_han(subprocess.TimeoutExpired(["/x/l\udcffenh"], 7))
                loi = None
            except Exception as ex:
                loi = type(ex).__name__
        bang(loi is None and Path(kenh).read_text(encoding="utf-8").startswith(f"{DAU_HET_HAN} l"),
             f"ten lenh co surrogate van phai ghi dau, khong nem ({loi}): {Path(kenh).read_text(encoding='utf-8')!r}")
    finally:
        os.unlink(kenh)
    # chay_con: doc kenh do tien trinh con ghi; han ngoai het => dong `ngoai`
    kenh_da_cap = []

    def run_con_ghi(argv, **kw):
        kenh_da_cap.append(kw["env"][BIEN_KENH_HET_HAN])
        Path(kw["env"][BIEN_KENH_HET_HAN]).write_text(dau + "\n", encoding="utf-8")
        return subprocess.CompletedProcess(argv, 3, b"DO:x:y\n", b"")
    def run_het_han(argv, **kw):
        raise subprocess.TimeoutExpired(argv, kw["timeout"], output=b"dang do", stderr=b"")
    with mock.patch.object(subprocess, "run", run_con_ghi):
        kq = chay_con("t56_dau_do_bi_bat_tren_duong_nhanh", ROOT_THAT)
    bang(kq[0] == 3 and kq[2] == [dau], f"chay_con phai tra dau doc tu kenh: {kq!r}")
    bang(len(kenh_da_cap) == 1 and not Path(kenh_da_cap[0]).exists(), f"chay_con phai xoa tep kenh sau khi doc: {kenh_da_cap}")
    with mock.patch.object(subprocess, "run", run_het_han):
        try:
            kq = chay_con("t56_dau_do_bi_bat_tren_duong_nhanh", ROOT_THAT)
        except Exception as ex:
            kq = ("chay_con nem", type(ex).__name__, [])
    bang(kq[0] is None and len(kq[2]) == 1 and kq[2][0].startswith(f"{DAU_HET_HAN} ngoai "),
         f"han ngoai het phai thanh dau `ngoai`: {kq!r}")
    # harness that voi chay gia
    ten = next(iter(CA))
    for luot, mong in (([(0, "", [dau]), (3, f"DO:{ten}:x\n", [])], "HONG"),
                       ([(0, "ok", []), (3, f"DO:{ten}:x\n", [dau])], "HET_HAN"),
                       ([(0, "ok", []), (3, f"DO:{ten}:x\n{dau}\n", [])], "GIET"),
                       ([(0, "ok"), (3, f"DO:{ten}:x\n")], "GIET")):
        it = iter(luot)
        hang, ly_do = chay_mot_dot_bien("gia", (TEST, lambda vb: vb), (ten,), chay=lambda t, c, it=it: next(it))
        bang(hang == mong, f"harness: {luot!r} phai ra {mong}, duoc {hang} {ly_do}")
    ca2 = list(CA)[:2]
    it = iter([(0, "ok", []), (0, "ok", []), (0, "ok", []), (3, f"DO:{ca2[1]}:x\n", [dau])])
    hang, _ = chay_mot_dot_bien("gia", (TEST, lambda vb: vb), tuple(ca2), chay=lambda t, c: next(it))
    bang(hang == "HET_HAN", f"hang tong phai uu tien HET_HAN du ca dau SONG_SOT, duoc {hang}")


@ca_tu_kiem
def t146_han_t56_theo_so_canh():
    """wp2054 A1: han t56 tinh theo so canh trong DAU_DO luc goi, khong lay han co dinh, khong nhan he so nen trong chay_con."""
    t56, t102, t103, t01 = ("t56_dau_do_bi_bat_tren_duong_nhanh", "t102_packet_loop_gom_so_tap_ca",
                            "t103_packet_loop_bo_boc_giu_chot_main_goc", "t01_toan_ho_so_duong_nhanh")
    bang(all(ten in CA for ten in (t56, t102, t103, t01)), "thieu ten ca trong CA")
    bang(t56 not in THOI_HAN_CA, "t56 khong duoc nam trong THOI_HAN_CA")
    han = []
    def run_ghi(argv, **kw):
        if kw.get("text") or kw.get("encoding"):
            return subprocess.CompletedProcess(argv, 0, "", "")
        han.append(kw.get("timeout"))
        return subprocess.CompletedProcess(argv, 0, b"", b"")
    def goi(*a, **kw):
        truoc = len(han)
        chay_con(*a, **kw)
        bang(len(han) == truoc + 1, f"chay_con khong goi subprocess.run: {a}")
        return han[-1]
    with mock.patch.object(subprocess, "run", run_ghi):
        for so, mong in ((0, 125), (1, 250), (7, 1000), (8, 1125), (20, 2625)):
            with mock.patch.dict(globals(), {"DAU_DO": {f"D{i}": None for i in range(so)}}):
                thuc = goi(t56, ROOT_THAT)
            bang(thuc == mong, f"t56 voi {so} dau do phai nhan han {mong}, duoc {thuc}")
        mong_that = 125 * (1 + len(DAU_DO))
        for cay, kw in ((ROOT_THAT, {}), (Path(tempfile.gettempdir()) / "cay_khac", {}), (ROOT_THAT, {"thoi_han": 37})):
            thuc = goi(t56, cay, **kw)
            bang(thuc == mong_that, f"t56 ({cay}, {kw}) phai nhan {mong_that}, duoc {thuc}")
        with mock.patch.object(platform, "system", lambda: "Windows"):
            thuc = goi(t56, ROOT_THAT)
        bang(thuc == mong_that, f"t56 tren Windows van trao {mong_that} o chay_con, duoc {thuc}")
        for ten, kw, mong in ((t102, {}, 400), (t103, {}, 400), (t01, {}, 120), (t01, {"thoi_han": 37}, 37)):
            thuc = goi(ten, ROOT_THAT, **kw)
            bang(thuc == mong, f"{ten} ({kw}) phai nhan han {mong}, duoc {thuc}")


@ca
def t56_dau_do_bi_bat_tren_duong_nhanh():
    """A7c: tren worktree tam cua kho THAT (du ref cho bia mo lease), doi chung (them mot tep ho so lanh) phai ra duong nhanh va
    DAT o moi validator cua harness; moi dau do DO1-DO7 phai ra duong nhanh roi lam DO dung buoc uy nhiem voi dau rieng. Ma `ci_duong_nhanh.py` lay tu cay dang do."""
    bang(os.environ.get("CI_DUONG_NHANH_DAU_DO") is None, "harness dau do bi goi long nhau (de quy)")
    bang(TAP_CHO_PHEP - BUOC_SETUP - {BUOC_HARNESS} == {"bien-nhan v2 selftest", "eol-policy survey", "doc-claims-check strict"},
         "tap validator du lieu lech tap cho phep")
    VALIDATOR_HARNESS = sorted(TAP_CHO_PHEP - BUOC_SETUP - {BUOC_HARNESS} - set(VALIDATOR_DO_TAY)) + [KIEM_RE]
    bang(set(VALIDATOR_HARNESS) | set(VALIDATOR_DO_TAY) == TAP_CHO_PHEP - BUOC_SETUP - {BUOC_HARNESS} | {KIEM_RE},
         "harness + validator do tay phai DUNG bang tap validator da khai")
    if not (ROOT_THAT / ".git").exists():
        bang(False, "KHONG DO DUOC: kho that khong co .git")
    sys.path.insert(0, str(ROOT_THAT / "ops"))
    from bash_nen import tim_bash
    bash, chan_doan = tim_bash()
    bang(bash is not None, f"KHONG DO DUOC: khong co bash dung duoc ({chan_doan})")
    tam = Path(tempfile.mkdtemp(prefix="cdn_daudo_"))
    wt = tam / "w"
    try:
        git(ROOT_THAT, "worktree", "add", "-q", "--detach", str(wt), "HEAD")
        goc = git(wt, "rev-parse", "HEAD").stdout.decode().strip()
        for ten, (thay, can, dau) in [("NEN", ({"ops/land/zz-nen.md": b"# x\n"}, None, None))] + list(DAU_DO.items()):
            git(wt, "reset", "-q", "--hard", goc)
            if thay == "sai_bam_bien_nhan":
                p = wt / "ops/reviews/wp461-review-1-codex-verdict.receipt.yaml"
                p.write_text(re.sub(r"(verdict_sha256: )[0-9a-f]{64}", r"\g<1>" + "0" * 64, p.read_text(encoding="utf-8"), count=1),
                             encoding="utf-8")
            elif thay == "doi_ho_so_mien_tru":
                with (wt / "ops/land/pr1614-wp1604-land-evidence.yaml").open("ab") as f:
                    f.write(b"# DO7\n")
            else:
                for d, nd in thay.items():
                    (wt / d).unlink() if nd is None else (wt / d).write_bytes(nd)
            git(wt, "add", "-A")
            git(wt, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", ten)
            dau_sha = git(wt, "rev-parse", "HEAD").stdout.decode().strip()
            hop = git(wt, "-c", "user.name=t", "-c", "user.email=t@t", "commit-tree", dau_sha + "^{tree}", "-p", goc, "-p", dau_sha, "-m", "merge").stdout.decode().strip()
            git(wt, "checkout", "-q", "--detach", hop)
            shutil.copyfile(CAY / "ops" / "ci_duong_nhanh.py", wt / "ops" / "ci_duong_nhanh.py")
            env = dict(os.environ, CI_DUONG_NHANH_DAU_DO="1", CI_DUONG_NHANH_SU_KIEN="pull_request", CI_DUONG_NHANH_GOC=goc,
                       CI_DUONG_NHANH_DAU=dau_sha, CI_DUONG_NHANH_MERGE=hop)
            # CI ghim core.abbrev=7 (r241); khong ghim thi L2 cua doc-claims-check do do dai SHA theo co kho => do gia.
            env["GIT_CONFIG_PARAMETERS"] = (env.get("GIT_CONFIG_PARAMETERS", "") + " 'core.abbrev=7'").strip()
            kq = {}
            pl = subprocess.run([sys.executable, "-B", "ops/ci_duong_nhanh.py"], cwd=wt, env=env, capture_output=True, timeout=110)
            bang("che_do=duong_nhanh" in pl.stdout.decode("utf-8", "replace"),
                 f"{ten}: phan loai phai ra duong nhanh (khong thi validator duong nhanh khong chay): {pl.stdout[-200:]!r}")
            for buoc_ten in (VALIDATOR_HARNESS if can is None else [can]):
                lenh = _lenh_validator(buoc_ten)
                if lenh is None:
                    kq[buoc_ten] = (None, "vang o duong nhanh")
                    continue
                r = subprocess.run([bash, "-c", "set -e\n" + lenh_bash_cho_python(lenh, sys.executable)], cwd=wt, env=env,
                                   capture_output=True, timeout=110)
                kq[buoc_ten] = (r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace"))
            if can is None:
                bang(all(rc == 0 for rc, _ in kq.values()), f"doi chung phai DAT: { {k: v[0] for k, v in kq.items()} }")
            else:
                rc, ra = kq[can]
                bang(rc not in (None, 0) and dau in ra, f"{ten}: buoc {can!r} phai DO voi dau {dau!r}, duoc rc={rc}: {ra[-300:]}")
                bang(ten != "DO7" or ", 1 loi)" in ra, f"DO7: chi luat L-6 duoc DO, `land_evidence_nguon` phai DAT: {ra[-300:]}")
    finally:
        subprocess.run(["git", "-C", str(ROOT_THAT), "worktree", "remove", "--force", str(wt)], capture_output=True)
        shutil.rmtree(tam, ignore_errors=True)


@ca
def t54_kiem_re_doc_cap_cua_chuan_bi():
    """A7b: `kiem-re` voi cap goc/dau/hop do `main` (chuan-bi) xuat ⇒ DAT; cap vang hoac sai ⇒ DO — rieng push va dispatch."""
    m = nap_module()
    with kho_that(nhanh_pr={"ops/land/x.yaml": "a: 1\n"}) as (kho, goc, dau):
        git(kho, "update-ref", "refs/remotes/origin/main", goc)
        for e in (_env_su_kien("push", goc, dau),
                  _env_su_kien("workflow_dispatch", "", dau, CI_DUONG_NHANH_NHANH_MAC_DINH="main")):
            ten = e["CI_DUONG_NHANH_SU_KIEN"]
            ra = Path(kho) / f"out-{ten}.txt"
            bo_dem = tempfile.TemporaryFile("w+", encoding="utf-8")
            bang(m.main([], dict(e, GITHUB_OUTPUT=str(ra)), chay_that_bo_ca_du_lieu, kho, bo_dem) == 0, f"{ten}: main phai thoat 0")
            out = dict(x.split("=", 1) for x in ra.read_text(encoding="utf-8").splitlines())
            ra.unlink()
            bang(out["che_do"] == "duong_nhanh" and out["dau"] == dau, f"{ten}: chuan-bi phai xuat duong nhanh + cap: {out}")
            for nhan, goc2 in (("hop le", out["goc"]), ("vang", ""), ("sai mau", "x" * 40)):
                env = {"CI_DUONG_NHANH_SU_KIEN": ten, "CI_DUONG_NHANH_GOC": goc2, "CI_DUONG_NHANH_DAU": out["dau"],
                       "CI_DUONG_NHANH_MERGE": out["hop"]}
                CA_DU_LIEU_GOI.clear()
                rc = m.lenh_kiem_re(env, chay_that_bo_ca_du_lieu, kho, tempfile.TemporaryFile("w+", encoding="utf-8"))
                bang((rc == 0) == (nhan == "hop le"), f"{ten} cap {nhan}: kiem-re rc={rc}")


@ca
def y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job():
    wf = doc_wf()
    pl = [b for b in buoc(wf, "chuan-bi") if b.get("id") == "phan-loai"]
    bang(len(pl) == 1, f"chuan-bi phai co dung mot buoc id phan-loai, thay {len(pl)}")
    b = pl[0]
    bang("if" not in b, f"wp1113: buoc phan loai chay o MOI su kien (khong `if:`), if={b.get('if')!r}")
    bang(str(b.get("run", "")).strip() == "python3 ops/ci_duong_nhanh.py", f"buoc phan loai goi sai lenh: {b.get('run')!r}")
    env = b.get("env") or {}
    bang(env.get("CI_DUONG_NHANH_SU_KIEN") == "${{ github.event_name }}"
         and env.get("CI_DUONG_NHANH_GOC") == "${{ github.event.pull_request.base.sha || github.event.before }}"
         and env.get("CI_DUONG_NHANH_DAU") == "${{ github.event.pull_request.head.sha }}"
         and env.get("CI_DUONG_NHANH_MERGE") == "${{ github.sha }}"
         and env.get("CI_DUONG_NHANH_CHE_DO_VAO") == "${{ inputs.che_do }}"
         and env.get("CI_DUONG_NHANH_NHANH_MAC_DINH") == "${{ github.event.repository.default_branch }}", f"env buoc phan loai sai: {env}")
    bang(b.get("continue-on-error") is True,
         "buoc phan loai phai co `continue-on-error: true`: phan loai loi phai roi ve day_du; chuan-bi DO thi context bat buoc "
         "`(ubuntu-latest)` KHONG duoc tao va PR bi CHAN (da do tren luot that: Issue #674 comment 5889459132)")
    co = [x for x in buoc(wf, "chuan-bi") if str(x.get("uses", "")).startswith("actions/checkout")]
    bang(len(co) == 1 and (co[0].get("with") or {}).get("fetch-depth") == 0, f"chuan-bi phai checkout fetch-depth 0: {co}")
    bang("if" not in co[0] and co[0].get("continue-on-error") is True,
         "wp1113: checkout cua chuan-bi chay o moi su kien va co continue-on-error: true")


@ca
def y02_output_che_do_fail_close():
    wf = doc_wf()
    ra = wf["jobs"]["chuan-bi"].get("outputs") or {}
    bang(chuan_hoa_if(ra.get("che_do")) == "steps.phan-loai.outputs.che_do || 'day_du'",
         f"output che_do phai ve day_du khi buoc phan loai vang hoac rong: {ra.get('che_do')!r}")
    bang(all(chuan_hoa_if(ra.get(k)) == f"steps.phan-loai.outputs.{k}" for k in ("goc", "dau", "hop")), f"wp1113: output cap sai: {ra}")
    bang(chuan_hoa_if(ra.get("os")).startswith("(steps.phan-loai.outputs.che_do == 'duong_nhanh') && '[\"ubuntu-latest\"]' || "),
         f"wp1113: duong nhanh phai ep os chi Ubuntu o ve DAU: {ra.get('os')!r}")
    bang("os" in ra and "fromjson" not in str(ra.get("che_do")).lower(), "output os phai con, che_do khong boc fromJson")


@ca
def y03_buoc_nang_mang_if_bo_theo_che_do():
    """A7: moi buoc ngoai TAP_CHO_PHEP cua sau job lan luu tru mang `if:` = FAST, hoac `<dieu kien cu> && FAST` ma dieu kien cu
    khong co `||` tran o muc ngoai (phai boc ngoac) va khong cham che_do. Buoc thuoc tap cho phep KHONG mang che_do."""
    wf = doc_wf()
    for job, ten_ds in bo_qua(wf).items():
        for ten, nd in ten_ds.items():
            dk = (nd or "")[:-len(" && " + FAST)] if (nd or "").endswith(" && " + FAST) else None
            hop_le = nd == FAST or (dk is not None and "che_do" not in dk
                                    and ("||" not in dk or (dk.startswith("(") and dk.endswith(")"))))
            bang(hop_le, f"{job}/{ten}: buoc ngoai tap cho phep phai mang `if:` FAST noi && muc ngoai, duoc {nd!r}")
        for b in buoc(wf, job):
            if ten_buoc(b) in TAP_CHO_PHEP:
                bang("che_do" not in str(b.get("if", "")), f"{job}/{ten_buoc(b)}: buoc cho phep khong duoc bi bo theo che_do")
    bang("tl selftest (co bang chung exact-identity)" not in TAP_CHO_PHEP
         and {"eol-policy survey", "doc-claims-check strict"} <= TAP_CHO_PHEP, "A7: ghim tl selftest NGOAI, eol/doc-claims TRONG")


# wp892 (#892, spec r2 — chu kho chon "Nới y04 hẹp, spec r2"): DUNG hai ngoai le, so NGUYEN VAN. Luat goc giu nguyen
# cho moi cho khac: bo CA job theo che_do thi check VANG MAT. `gate-cong-cu` (cac job manh) KHONG la context bat buoc; context
# bat buoc `gate-cong-cu-gop` van chay va doc che_do qua DUNG mot bien env de noi KHONG DO thay vi `skipped`.
# wp1113: input `che_do` cua dispatch DI VAO buoc phan loai (bien rieng, khong phai output che_do cua chuan-bi).
KHUNG_BUOC_ENV_PHAN_LOAI = {
    "CI_DUONG_NHANH_SU_KIEN": "${{ github.event_name }}",
    "CI_DUONG_NHANH_GOC": "${{ github.event.pull_request.base.sha || github.event.before }}",
    "CI_DUONG_NHANH_DAU": "${{ github.event.pull_request.head.sha }}", "CI_DUONG_NHANH_MERGE": "${{ github.sha }}",
    "CI_DUONG_NHANH_CHE_DO_VAO": "${{ inputs.che_do }}",
    "CI_DUONG_NHANH_NHANH_MAC_DINH": "${{ github.event.repository.default_branch }}", "CI_DUONG_NHANH_NHANH_DICH": "${{ github.event.pull_request.base.ref }}"}
Y04_IF_JOB_CHE_DO = {"gate-cong-cu": "needs.chuan-bi.outputs.che_do != 'duong_nhanh'"}
Y04_ENV_BUOC_CHE_DO = {("chuan-bi", "phan loai diff (duong nhanh ho so)"): KHUNG_BUOC_ENV_PHAN_LOAI,
                       ("gate-ops", "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)"):
                       {"CI_DUONG_NHANH_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"},
                       ("gate-cong-cu-gop", "G5 gom manh ban kinh dot bien (#668)"):
                       {"CONG_CU_TEST_GOP_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"}}


@ca
def y04_tap_buoc_mang_if_che_do_khop_dung():
    wf = doc_wf()
    for job, cau_hinh in wf["jobs"].items():
        if_job = str(cau_hinh.get("if", ""))
        bang(("che_do" not in if_job or (job in Y04_IF_JOB_CHE_DO and chuan_hoa_if(cau_hinh["if"]) == Y04_IF_JOB_CHE_DO[job]))
             and "che_do" not in str(cau_hinh.get("strategy", "")),
             f"{job}: `che_do` khong duoc xuat hien o `if:`/strategy cap JOB (bo ca job = check VANG MAT) — ngoai le "
             f"duy nhat {Y04_IF_JOB_CHE_DO}")
        thay = set()
        for b in cau_hinh.get("steps") or []:
            if "che_do" in str(b.get("if", "")):
                nd = chuan_hoa_if(b["if"])
                if " != 'duong_nhanh'" in nd:
                    thay.add(ten_buoc(b))
                    bang(bo_qua(wf).get(job, {}).get(ten_buoc(b)) == nd, f"{job}/{ten_buoc(b)}: dang `if:` khong thuoc danh sach cho phep: {nd!r}")
                else:
                    bang(nd == NHANH, f"{job}/{ten_buoc(b)}: dang `if:` theo che_do khong thuoc danh sach cho phep: {nd!r}")
            env_ok = "che_do" not in str(b.get("env", "")) or b.get("env") == Y04_ENV_BUOC_CHE_DO.get((job, ten_buoc(b)))
            bang(env_ok and "che_do" not in str(b.get("with", "")),
                 f"{job}/{ten_buoc(b)}: che_do khong duoc chay vao env/with cua buoc — ngoai le duy nhat {Y04_ENV_BUOC_CHE_DO}")
        mong = set(bo_qua(wf).get(job, {}))
        bang(thay == mong, f"{job}: tap buoc bi bo theo che_do phai KHOP DUNG danh sach: thua {sorted(thay - mong)}, thieu {sorted(mong - thay)}")


@ca
def y05_khong_paths_khong_paths_ignore():
    wf = doc_wf()
    thay = []

    def di(nut, vet):
        if isinstance(nut, dict):
            for k, v in nut.items():
                if k in ("paths", "paths-ignore"):
                    thay.append("/".join(map(str, vet + [k])))
                di(v, vet + [k])
        elif isinstance(nut, list):
            for i, v in enumerate(nut):
                di(v, vet + [i])
    di(wf, [])
    bang(not thay, f"ci.yml KHONG duoc dung paths:/paths-ignore: (workflow khong chay => required check VANG MAT): {thay}")
    bang(any(k in wf for k in (True, "on")), "ci.yml phai con khoi `on:` (kiem hop le cua chinh ca nay)")


@ca
def y06_job_bat_buoc_khong_bi_bo_ca_job():
    wf = doc_wf()
    for job in ("chuan-bi", *BAT_BUOC):
        bang(job in wf["jobs"], f"thieu job bat buoc {job}")
        bang("if" not in wf["jobs"][job] or job == "gate-packet-loop",   # wp1343: job gom, `if:` khoa DUNG `!cancelled()` o y11
             f"{job}: KHONG duoc co `if:` cap job — check se VANG MAT thay vi bao ket qua")
        bang(wf["jobs"][job].get("continue-on-error", False) is False, f"{job}: job bat buoc khong duoc nuot loi")


@ca
def y07_buoc_bi_bo_tu_noi_ly_do():
    wf = doc_wf()
    for job in JOB_LAN_LUU_TRU:
        an = [b for b in buoc(wf, job) if ten_buoc(b).startswith("DUONG_NHANH - liet ke buoc bo qua")]
        bang(len(an) == 1, f"{job}: phai co dung mot buoc liet ke buoc bo qua, thay {len(an)}")
        bang(chuan_hoa_if(an[0].get("if")) == NHANH, f"{job}: buoc liet ke chi chay khi duong nhanh, if={an[0].get('if')!r}")
        dong = [d.strip() for d in str(an[0].get("run", "")).splitlines() if d.strip()]
        ten = set()
        for d in dong:
            m = re.fullmatch(r'echo "DUONG_NHANH: bo qua (.+?) ' + re.escape(DUOI_LOG) + r'"', d)
            bang(m is not None, f"{job}: dong liet ke sai dang: {d!r}")
            ten.add(m.group(1))
        mong = set(bo_qua(wf)[job])
        bang(len(dong) == len(ten) and ten == mong,
             f"{job}: cac buoc duoc noi 'bo qua' phai KHOP DUNG cac buoc bi bo: thua {sorted(ten - mong)}, thieu {sorted(mong - ten)}")


@ca
def y08_buoc_kiem_re_o_gate_ops():
    wf = doc_wf()
    kr = [b for b in buoc(wf, "gate-ops") if "ci_duong_nhanh.py kiem-re" in str(b.get("run", ""))]
    bang(len(kr) == 1, f"gate-ops phai co dung mot buoc kiem re, thay {len(kr)}")
    b = kr[0]
    bang(chuan_hoa_if(b.get("if")) == NHANH, f"buoc kiem re chi chay khi duong nhanh, if={b.get('if')!r}")
    run = str(b.get("run", ""))
    bang(b.get("continue-on-error", False) is False, "buoc kiem re khong duoc nuot loi (continue-on-error)")
    bang(b.get("shell") == "bash", f"buoc kiem re phai dung shell bash, duoc {b.get('shell')!r}")
    bang([d.strip() for d in run.splitlines() if d.strip()] == [
        "set -euo pipefail", "python .claude/dev/packet_loop.py doctrine-scan --root .", "python ops/ci_duong_nhanh.py kiem-re"],
        f"buoc kiem re phai chay DUNG ba dong nay (khong chap nhan comment / them bot lenh): {run!r}")
    env = b.get("env") or {}
    bang(env.get("CI_DUONG_NHANH_GOC") == "${{ needs.chuan-bi.outputs.goc }}"
         and env.get("CI_DUONG_NHANH_DAU") == "${{ needs.chuan-bi.outputs.dau }}"
         and env.get("CI_DUONG_NHANH_SU_KIEN") == "${{ github.event_name }}"
         and env.get("CI_DUONG_NHANH_MERGE") == "${{ needs.chuan-bi.outputs.hop }}", f"env buoc kiem re sai: {env}")


@ca
def y09_buoc_goi_test_cua_packet_khong_bi_bo():
    wf = doc_wf()
    goi = [(j, b) for j, cau in wf["jobs"].items() for b in (cau.get("steps") or [])
           if DONG_GOI_TEST in [x.strip() for x in str(b.get("run", "")).splitlines()]]
    bang(len(goi) == 1 and goi[0][0] == "gate-ops", f"phai co dung mot buoc `{DONG_GOI_TEST}` o gate-ops, thay {[(j, ten_buoc(b)) for j, b in goi]}")
    b = goi[0][1]
    bang("che_do" not in str(b.get("if", "")) and chuan_hoa_if(b.get("if", "")) == IF_BUOC_CHUAN["gate-ops"][ten_buoc(b)],
         f"buoc goi test CUA CHINH PACKET khong duoc bi bo theo che_do (no la cong duy nhat canh cac `if:`): if={b.get('if')!r}")
    bang(b.get("continue-on-error", False) is False, "buoc goi test khong duoc co continue-on-error")


# LUAT: MOI `if:` cap buoc cua ci.yml (ten buoc -> bieu thuc chuan hoa) theo tung job. Buoc nao them/bo/doi `if:` deu do.
# Chi cac buoc mang che_do la do packet nay; con lai la `if:` co san tu truoc (khong duoc tu y them `if: false` vao buoc giu).
IF_BUOC_CHUAN = {
    'chuan-bi': {
        'nguon thu hai cua output nghi (shell, khong doc ma cua PR)': "github.event_name == 'pull_request'",
    },
    'gate': {
        'cài actionlint cho G5': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài shellcheck cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài rg cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'G5 kiem ban ke cong cu + T1..T8 (packet': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài Ruff 0.17.8 và in probe dương': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'DUONG_NHANH - liet ke buoc bo qua (job gate)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'PR head contains required EOL base': "github.event_name == 'pull_request' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'py_compile': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài Python 3.11 cho bước biên dịch': "runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'bien dich Python 3.11 (.claude/dev, ops)': "runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'codex credential selftest (packet #300)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'idiom-ba-ten selftest': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'eol-policy selftest': "!contains(needs.chuan-bi.outputs.nghi, ',eol,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'pre-push selftest': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'bundled-fragment check (topology gói)': "!contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'gen_instructions selftest': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'command-registry unit test (AG-T0-03)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'tl selftest (luot PR — khong sinh bang chung)': "github.event_name == 'pull_request' && !contains(needs.chuan-bi.outputs.nghi, ',tl,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'tl selftest (co bang chung exact-identity)': "github.event_name != 'pull_request' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'tai len gate-evidence': "always() && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'workflow-audit strict': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'golden-test': "!contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'determinism-audit strict': "!contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'ci-phamvi guard (bang phu thuoc khop ma)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'ci-phamvi selftest (phan chung — cong co rang)': "runner.os != 'Windows' && !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'release-check full': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'release-verify strict (lane LAND — manifest committed)': "github.ref == 'refs/heads/master' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'release-verify strict (lane WORKER — manifest TẠM ngoài repo)': "github.ref != 'refs/heads/master' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'release-bundle x2 cùng SHA-256': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'tl_boot smoke': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài Python 3.11 cho launcher_test': "runner.os == 'Linux' && needs.chuan-bi.outputs.launcher != 'bo_qua' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'launcher_test tron bo (Python 3.11, PR cham launcher)': "runner.os == 'Linux' && needs.chuan-bi.outputs.launcher != 'bo_qua' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
    },
    'gate-cong-cu': {
        'actions/upload-artifact@v4': "runner.os != 'Windows'",
    },
    'gate-cong-cu-gop': {
    },
    'gate-ops': {
        'cài shellcheck cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài rg cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài actionlint cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'DUONG_NHANH - liet ke buoc bo qua (job gate-ops)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)': "runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',phan_loai,')",
        'bien-nhan v2 selftest': "!contains(needs.chuan-bi.outputs.nghi, ',bien_nhan,')",
        'lease-publish selftest (đo lại setup sau G5)': "!contains(needs.chuan-bi.outputs.nghi, ',lease,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'don-ref selftest (chốt xoá ref)': "runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'don-nhanh selftest (chốt xoá nhánh)': "runner.os != 'Windows' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'bo ca gate chay TRONG cgroup duoc uy quyen (Linux)': "runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',vong_doi_gate,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'gate lifecycle selftest (nen khong co cgroup)': "runner.os != 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
    },
    'gate-nhanh-manh': {
        'DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-manh)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'chạy mảnh nhanh_don_duoc (targeted_mutant_gate)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'actions/upload-artifact@v4': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
    },
    'gate-nhanh-gop': {
        'DUONG_NHANH - gom KHONG DO (job gate-nhanh-gop)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-gop)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'actions/download-artifact@v4': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'gộp mảnh nhanh_don_duoc (targeted_mutant_gate)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
    },
    'gate-registry': {
        'DUONG_NHANH - liet ke buoc bo qua (job gate-registry)': "needs.chuan-bi.outputs.che_do == 'duong_nhanh'",
        'cài actionlint cho G5': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài shellcheck cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài rg cho G5 (cài xong đo lại)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'cài Ruff 0.17.8 và in probe dương': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
        'test registry (phạm vi + các bộ chưa được nối)': "needs.chuan-bi.outputs.che_do != 'duong_nhanh'",
    },
    'gate-packet-loop-manh': {},   # wp1343: job manh nghi theo `packet_loop` cap JOB, khong buoc nao mang `if:`
    'gate-packet-loop': {'actions/download-artifact@v4': "needs.chuan-bi.outputs.packet_loop != 'bo_qua'"},
}


# LUAT (khoa topology): moi thu KHAC thân `run:` cua ci.yml. `run:` cua buoc co san ngoai pham vi packet nay (do cong khac + review canh);
# `run:` cua buoc do packet them thi duoc khoa nguyen van o y08/y09. Doi bat ky muc nao duoi day => y13 do => cap nhat CUNG review.
# #1132 (spec CI-CONCURRENCY-MASTER r1): moi commit master mot group concurrency rieng theo SHA, ly do o chu thich ci.yml.
GROUP_CU = "${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}"
GROUP_MOI = ("${{ github.workflow }}-${{ github.event.pull_request.number || "
             "(github.ref == 'refs/heads/master' && github.sha) || github.ref }}")
HUY_CHUAN = "${{ github.ref != 'refs/heads/master' }}"
KHUNG_TOP = {'name': 'gate', True: {'push': {'branches': ['master']}, 'pull_request': None, 'workflow_dispatch': {'inputs': {'runner_set': {'description': 'windows-and-ubuntu (mặc định) hoặc windows-only (bỏ các job ma trận Ubuntu)', 'required': False, 'default': 'windows-and-ubuntu', 'type': 'choice', 'options': ['windows-and-ubuntu', 'windows-only']}, 'che_do': {'description': 'tu_dong (mac dinh: diff thuan ho so thi duong nhanh) hoac day_du (chay du, ke ca Windows)', 'required': False, 'default': 'tu_dong', 'type': 'choice', 'options': ['tu_dong', 'day_du']}}}}, 'concurrency': {'group': GROUP_MOI, 'cancel-in-progress': "${{ github.ref != 'refs/heads/master' }}"}}
KHUNG_JOB = {
    'chuan-bi': {'runs-on': 'ubuntu-latest', 'timeout-minutes': 20, 'outputs': {'os': '${{ (steps.phan-loai.outputs.che_do == \'duong_nhanh\') && \'["ubuntu-latest"]\' || (github.event_name == \'workflow_dispatch\' && inputs.runner_set == \'windows-only\') && \'["windows-latest"]\' || (github.event_name == \'workflow_dispatch\' || contains(github.event.pull_request.labels.*.name, \'windows\')) && \'["ubuntu-latest","windows-latest"]\' || \'["ubuntu-latest"]\' }}', 'che_do': "${{ steps.phan-loai.outputs.che_do || 'day_du' }}", 'goc': '${{ steps.phan-loai.outputs.goc }}', 'dau': '${{ steps.phan-loai.outputs.dau }}', 'hop': '${{ steps.phan-loai.outputs.hop }}', 'packet_loop': '${{ steps.phan-loai.outputs.packet_loop }}', 'launcher': '${{ steps.phan-loai.outputs.launcher }}', 'nghi': "${{ steps.nguon-hai.outputs.cho_nghi == 'co' && steps.phan-loai.outputs.nghi || '' }}"}},
    'gate': {'needs': 'chuan-bi', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}'}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 150, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-cong-cu': {'needs': 'chuan-bi', 'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}', 'manh': [0, 1, 2, 3, 4, 5, 6, 7], 'exclude': [{'os': 'windows-latest', 'manh': 1}, {'os': 'windows-latest', 'manh': 2}, {'os': 'windows-latest', 'manh': 3}, {'os': 'windows-latest', 'manh': 4}, {'os': 'windows-latest', 'manh': 5}, {'os': 'windows-latest', 'manh': 6}, {'os': 'windows-latest', 'manh': 7}]}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 150, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-cong-cu-gop': {'needs': ['chuan-bi', 'gate-cong-cu'], 'if': "${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}", 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}', 'exclude': [{'os': 'windows-latest'}]}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 10, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-ops': {'needs': 'chuan-bi', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}'}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 150, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-nhanh-manh': {'needs': 'chuan-bi', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}', 'manh': [0, 1, 2, 3, 4, 5, 6, 7]}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 150, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-nhanh-gop': {'needs': ['chuan-bi', 'gate-nhanh-manh'], 'if': '${{ !cancelled() }}', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}'}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 10, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-registry': {'needs': ['chuan-bi', 'gate-nhanh-gop'], 'if': '${{ !cancelled() }}', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}'}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 150, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-packet-loop-manh': {'needs': 'chuan-bi', 'if': "${{ needs.chuan-bi.outputs.packet_loop != 'bo_qua' }}", 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}', 'manh': list(range(N_MANH_PACKET_LOOP))}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': "${{ matrix.os == 'windows-latest' && 240 || 150 }}", 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
    'gate-packet-loop': {'needs': ['chuan-bi', 'gate-packet-loop-manh'], 'if': '${{ !cancelled() }}', 'strategy': {'fail-fast': False, 'matrix': {'os': '${{ fromJson(needs.chuan-bi.outputs.os) }}'}}, 'runs-on': '${{ matrix.os }}', 'timeout-minutes': 10, 'env': {'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'PYTHONDONTWRITEBYTECODE': '1'}},
}
KHUNG_BUOC = {
    'chuan-bi': [
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'continue-on-error': True, 'timeout-minutes': 10, 'with': {'fetch-depth': 0}}),
        ('phan loai diff (duong nhanh ho so)', {'id': 'phan-loai', 'continue-on-error': True, 'timeout-minutes': 5, 'env': {'CI_DUONG_NHANH_SU_KIEN': '${{ github.event_name }}', 'CI_DUONG_NHANH_GOC': '${{ github.event.pull_request.base.sha || github.event.before }}', 'CI_DUONG_NHANH_DAU': '${{ github.event.pull_request.head.sha }}', 'CI_DUONG_NHANH_MERGE': '${{ github.sha }}', 'CI_DUONG_NHANH_CHE_DO_VAO': '${{ inputs.che_do }}', 'CI_DUONG_NHANH_NHANH_MAC_DINH': '${{ github.event.repository.default_branch }}', 'CI_DUONG_NHANH_NHANH_DICH': '${{ github.event.pull_request.base.ref }}'}}),
        ('nguon thu hai cua output nghi (shell, khong doc ma cua PR)', {'id': 'nguon-hai', 'if': "${{ github.event_name == 'pull_request' }}", 'continue-on-error': True, 'timeout-minutes': 2, 'shell': 'bash',
         'env': {'DAU': '${{ github.event.pull_request.head.sha }}'}}),
    ],
    'gate': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('cài actionlint cho G5', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'AL_VER': '1.7.7'}}),
        ('cài shellcheck cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('cài rg cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('G5 kiem ban ke cong cu + T1..T8 (packet', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'CONG_CU_TEST_BAN_KINH': 'manh'}}),
        ('cài Ruff 0.17.8 và in probe dương', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('DUONG_NHANH - liet ke buoc bo qua (job gate)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('NGHI - in nhom selftest duoc nghi', {'shell': 'bash', 'env': {'NGHI': '${{ needs.chuan-bi.outputs.nghi }}'}}),
        ('PR head contains required EOL base', {'if': "${{ github.event_name == 'pull_request' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'PR_HEAD_SHA': '${{ github.event.pull_request.head.sha }}', 'EOL_BASE_SHA': '1880346d2be3c0be9a93de7624ee108d99b6c88c'}}),
        ('py_compile', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('cài Python 3.11 cho bước biên dịch', {'id': 'py311', 'if': "${{ runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.11', 'update-environment': False}}),
        ('bien dich Python 3.11 (.claude/dev, ops)', {'if': "${{ runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'env': {'PY311': '${{ steps.py311.outputs.python-path }}'}}),
        ('codex credential selftest (packet #300)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('idiom-ba-ten selftest', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('eol-policy selftest', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',eol,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('pre-push selftest', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('eol-policy survey', {}),
        ('bundled-fragment check (topology gói)', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('gen_instructions selftest', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('command-registry unit test (AG-T0-03)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('tl selftest (luot PR — khong sinh bang chung)', {'if': "${{ github.event_name == 'pull_request' && !contains(needs.chuan-bi.outputs.nghi, ',tl,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('tl selftest (co bang chung exact-identity)', {'if': "${{ github.event_name != 'pull_request' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('tai len gate-evidence', {'if': "${{ always() && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'uses': 'actions/upload-artifact@v4', 'with': {'name': 'gate-evidence-${{ matrix.os }}-${{ github.run_attempt }}', 'path': 'scripts/.tl_state/gate/', 'if-no-files-found': 'warn'}}),
        ('workflow-audit strict', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('golden-test', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('doc-claims-check strict', {}),
        ('determinism-audit strict', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('ci-phamvi guard (bang phu thuoc khop ma)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('ci-phamvi selftest (phan chung — cong co rang)', {'if': "${{ runner.os != 'Windows' && !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('release-check full', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('release-verify strict (lane LAND — manifest committed)', {'if': "${{ github.ref == 'refs/heads/master' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('release-verify strict (lane WORKER — manifest TẠM ngoài repo)', {'if': "${{ github.ref != 'refs/heads/master' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('release-bundle x2 cùng SHA-256', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('tl_boot smoke', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('cài Python 3.11 cho launcher_test', {'if': "${{ runner.os == 'Linux' && needs.chuan-bi.outputs.launcher != 'bo_qua' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.11'}}),
        ('launcher_test tron bo (Python 3.11, PR cham launcher)', {'if': "${{ runner.os == 'Linux' && needs.chuan-bi.outputs.launcher != 'bo_qua' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'PYTHONUTF8': '', 'PYTHONIOENCODING': '', 'PYTHONDONTWRITEBYTECODE': ''}}),
    ],
    'gate-cong-cu': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('cài actionlint cho G5', {'shell': 'bash', 'env': {'AL_VER': '1.7.7'}}),
        ('cài shellcheck cho G5 (cài xong đo lại)', {'shell': 'bash'}),
        ('cài rg cho G5 (cài xong đo lại)', {'shell': 'bash'}),
        ('G5 manh ban kinh dot bien (#668)', {'shell': 'bash', 'env': {'CONG_CU_TEST_MANH': '${{ matrix.manh }}/8', 'CONG_CU_TEST_MANH_RA': 'manh/manh-${{ matrix.manh }}.txt'}}),
        ('actions/upload-artifact@v4', {'if': "runner.os != 'Windows'", 'uses': 'actions/upload-artifact@v4', 'with': {'name': 'gate-cong-cu-manh-${{ matrix.os }}-${{ matrix.manh }}', 'path': 'manh/manh-${{ matrix.manh }}.txt', 'if-no-files-found': 'error'}}),
    ],
    'gate-cong-cu-gop': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4'}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('actions/download-artifact@v4', {'uses': 'actions/download-artifact@v4', 'with': {'pattern': 'gate-cong-cu-manh-${{ matrix.os }}-*', 'path': 'manh', 'merge-multiple': True}}),
        ('G5 gom manh ban kinh dot bien (#668)', {'shell': 'bash', 'env': {'CONG_CU_TEST_GOP_CHE_DO': '${{ needs.chuan-bi.outputs.che_do }}'}}),
    ],
    'gate-ops': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('cài shellcheck cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('cài rg cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('cài actionlint cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('DUONG_NHANH - liet ke buoc bo qua (job gate-ops)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}", 'shell': 'bash', 'env': {'CI_DUONG_NHANH_SU_KIEN': '${{ github.event_name }}', 'CI_DUONG_NHANH_GOC': '${{ needs.chuan-bi.outputs.goc }}', 'CI_DUONG_NHANH_DAU': '${{ needs.chuan-bi.outputs.dau }}', 'CI_DUONG_NHANH_MERGE': '${{ needs.chuan-bi.outputs.hop }}'}}),
        ('NGHI - in nhom selftest duoc nghi', {'shell': 'bash', 'env': {'NGHI': '${{ needs.chuan-bi.outputs.nghi }}'}}),
        ('ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)', {'if': "${{ runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',phan_loai,') }}", 'env': {'CI_DUONG_NHANH_CHE_DO': '${{ needs.chuan-bi.outputs.che_do }}'}}),
        ('bien-nhan v2 selftest', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',bien_nhan,') }}"}),
        ('lease-publish selftest (đo lại setup sau G5)', {'if': "${{ !contains(needs.chuan-bi.outputs.nghi, ',lease,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'AL_VER': '1.7.7'}}),
        ('don-ref selftest (chốt xoá ref)', {'if': "${{ runner.os == 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('don-nhanh selftest (chốt xoá nhánh)', {'if': "${{ runner.os != 'Windows' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'pwsh'}),
        ('bo ca gate chay TRONG cgroup duoc uy quyen (Linux)', {'if': "${{ runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',vong_doi_gate,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('gate lifecycle selftest (nen khong co cgroup)', {'if': "${{ runner.os != 'Linux' && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
    ],
    'gate-nhanh-manh': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-manh)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('chạy mảnh nhanh_don_duoc (targeted_mutant_gate)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'env': {'NHANH_DON_DUOC_DICH': '${{ matrix.manh }}/8', 'NHANH_DON_DUOC_DICH_RA': 'manh/manh-${{ matrix.manh }}.json'}}),
        ('actions/upload-artifact@v4', {'uses': 'actions/upload-artifact@v4', 'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'with': {'name': 'gate-nhanh-${{ matrix.os }}-${{ matrix.manh }}', 'path': 'manh/manh-${{ matrix.manh }}.json', 'if-no-files-found': 'error'}}),
    ],
    'gate-nhanh-gop': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('DUONG_NHANH - gom KHONG DO (job gate-nhanh-gop)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-gop)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('actions/download-artifact@v4', {'uses': 'actions/download-artifact@v4', 'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'with': {'pattern': 'gate-nhanh-${{ matrix.os }}-*', 'path': 'manh', 'merge-multiple': True}}),
        ('gộp mảnh nhanh_don_duoc (targeted_mutant_gate)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
    ],
    'gate-registry': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('DUONG_NHANH - liet ke buoc bo qua (job gate-registry)', {'if': "${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}"}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('cài actionlint cho G5', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash', 'env': {'AL_VER': '1.7.7'}}),
        ('cài shellcheck cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('cài rg cho G5 (cài xong đo lại)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'shell': 'bash'}),
        ('cài Ruff 0.17.8 và in probe dương', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}"}),
        ('test registry (phạm vi + các bộ chưa được nối)', {'if': "${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}", 'env': {'CI_DANG_KY_WORKERS': '2', 'CI_DANG_KY_SU_KIEN': '${{ github.event_name }}', 'CI_DANG_KY_GOC': '${{ github.event.pull_request.base.sha || github.event.before }}', 'CI_DANG_KY_DAU': '${{ github.event.pull_request.head.sha || github.sha }}', 'CI_DANG_KY_DOT_BIEN_MANH': 'ops/nhanh_don_duoc_test.py', 'CI_DANG_KY_GOP_KQ': '${{ needs.gate-nhanh-gop.result }}'}}),
    ],
    'gate-packet-loop-manh': [
        ('Force LF checkout (hash parity với manifest)', {}),
        ('actions/checkout@v4', {'uses': 'actions/checkout@v4', 'with': {'fetch-depth': 0}}),
        ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('cài PyYAML + jsonschema (cổng đăng lease + validator verdict cần)', {}),
        ('cài actionlint cho G5', {'shell': 'bash', 'env': {'AL_VER': '1.7.7'}}),
        ('cài shellcheck cho G5 (cài xong đo lại)', {'shell': 'bash'}),
        ('cài rg cho G5 (cài xong đo lại)', {'shell': 'bash'}),
        ('G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6', {'shell': 'bash'}),
        ('packet-loop selftest', {'shell': 'bash', 'env': {'PACKET_LOOP_MANH': '${{ matrix.manh }}/%d' % N_MANH_PACKET_LOOP, 'PACKET_LOOP_RA': 'manh/manh-${{ matrix.manh }}.json'}}),
        ('actions/upload-artifact@v4', {'uses': 'actions/upload-artifact@v4', 'with': {'name': 'gate-packet-loop-manh-${{ matrix.os }}-${{ matrix.manh }}', 'path': 'manh/manh-${{ matrix.manh }}.json', 'if-no-files-found': 'error'}}),
    ],
    'gate-packet-loop': [
        ('Force LF checkout (hash parity với manifest)', {}), ('actions/checkout@v4', {'uses': 'actions/checkout@v4'}), ('actions/setup-python@v5', {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}),
        ('actions/download-artifact@v4', {'uses': 'actions/download-artifact@v4', 'if': "${{ needs.chuan-bi.outputs.packet_loop != 'bo_qua' }}", 'with': {'pattern': 'gate-packet-loop-manh-${{ matrix.os }}-*', 'path': 'manh', 'merge-multiple': True}}), ('gom manh packet-loop (so TAP ca; wp1343)', {'shell': 'bash', 'env': {'PACKET_LOOP': '${{ needs.chuan-bi.outputs.packet_loop }}', 'KQ_MANH': '${{ needs.gate-packet-loop-manh.result }}'}}),
    ],
}


# LUAT: job -> bieu thuc `if:` cap job CHUAN HOA, khop DUNG (khong phai chi "job co trong danh sach"). #668 land truoc #674
# (tich hop g4, master 20ec8d5): `gate-cong-cu-gop` can `!cancelled()` de manh DO thi gom van chay va DO vi thieu manh —
# `needs` mac dinh se cho no `skipped`, ma `skipped` doc nhu xanh (ngu nghia GitHub Actions theo tai lieu, chua tu do).
# wp879 (#879): gom them `contains(... 'ubuntu-latest')` — luot `windows-only` khong con manh nao de gom.
# Doi bieu thuc (vd `always()`), bo no, hay them `if:` cap job vao job KHAC (ke ca cung bieu thuc) deu phai DO. `ci_dang_ky_test.loi_g5_workflow` canh cung khoa ay tu phia #668.
JOB_CO_IF_CHO_PHEP = {"gate-cong-cu": "needs.chuan-bi.outputs.che_do != 'duong_nhanh'", "gate-cong-cu-gop": "!cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest')", "gate-nhanh-gop": "!cancelled()", "gate-registry": "!cancelled()",
                      "gate-packet-loop-manh": "needs.chuan-bi.outputs.packet_loop != 'bo_qua'", "gate-packet-loop": "!cancelled()"}   # wp1343


@ca
def y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep():
    """Cross-review luot 3 (P2): y06 chi nhin ba job bat buoc + chuan-bi; job phu khac (gate-registry...) cung khong duoc bi bo
    hoac sua ket qua bang `if:` cap job. Quet MOI job; anh xa {job: `if:` chuan hoa} phai BANG DUNG `JOB_CO_IF_CHO_PHEP`."""
    thuc = {job: chuan_hoa_if(cau["if"]) for job, cau in doc_wf()["jobs"].items() if "if" in cau}
    bang(thuc == JOB_CO_IF_CHO_PHEP,
         f"`if:` cap job lech danh sach cho phep: thua/doi {sorted((j, v) for j, v in thuc.items() if JOB_CO_IF_CHO_PHEP.get(j) != v)}, "
         f"thieu {sorted(j for j in JOB_CO_IF_CHO_PHEP if j not in thuc)}")


@ca
def y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep():
    """Cross-review luot 3 (lop chot-yaml): danh sach CHO PHEP toan bo `if:` cap buoc, khong chi cac buoc mang `che_do`.
    Them `if: false` vao mot buoc GIU (py_compile, eol survey...) hay doi mot `if:` co san deu phai do."""
    wf = doc_wf()
    thuc = {}
    for job, cau in wf["jobs"].items():
        thuc[job] = {}
        for b in cau.get("steps") or []:
            if "if" in b:
                khoa = b.get("name") or b.get("uses")
                bang(khoa not in thuc[job], f"{job}: hai buoc trung ten {khoa!r}")
                thuc[job][khoa] = chuan_hoa_if(b["if"])
    bang(set(thuc) == set(IF_BUOC_CHUAN), f"tap job lech: thua {sorted(set(thuc) - set(IF_BUOC_CHUAN))}, thieu {sorted(set(IF_BUOC_CHUAN) - set(thuc))}")
    for job, mong in IF_BUOC_CHUAN.items():
        bang(thuc[job] == mong, f"{job}: tap `if:` cap buoc lech danh sach cho phep: "
             f"thua/doi {sorted((k, v) for k, v in thuc[job].items() if mong.get(k) != v)}, "
             f"thieu {sorted(k for k in mong if k not in thuc[job])}")


@ca
def y13_khoa_topology_cua_ci_yml_ngoai_than_run():
    """Cross-review luot 4 (P2): doi `gate-ops.runs-on` sang windows-latest van qua suite. Goc: khoa DINH TUYEN va MOI khoa
    khac ngoai than `run:` — cap workflow, cap job (runs-on, needs, strategy/matrix gom include/exclude, timeout, env, outputs,
    permissions...), cap buoc (tap khoa, uses/with/env/shell/working-directory/timeout/id/if/continue-on-error), THU TU buoc."""
    wf = doc_wf()
    top = {k: v for k, v in wf.items() if k != "jobs"}
    bang(top == KHUNG_TOP, f"cap workflow lech khung: {top} != {KHUNG_TOP}")
    bang(list(wf["jobs"]) == list(KHUNG_JOB), f"tap/thu tu job lech: {list(wf['jobs'])} != {list(KHUNG_JOB)}")
    for j, cau in wf["jobs"].items():
        khung = {k: v for k, v in cau.items() if k != "steps"}
        bang(khung == KHUNG_JOB[j], f"{j}: cau hinh cap job lech khung (runs-on/needs/strategy/timeout/env/...): "
             f"khac {sorted(k for k in set(khung) | set(KHUNG_JOB[j]) if khung.get(k) != KHUNG_JOB[j].get(k))}")
        thuc = [(b.get("name") or b.get("uses"), {k: v for k, v in b.items() if k not in ("run", "name")}) for b in cau.get("steps") or []]
        bang(thuc == KHUNG_BUOC[j], f"{j}: danh sach/thu tu/khoa cua buoc lech khung; buoc dau tien lech: "
             f"{next((i for i, (a, b2) in enumerate(zip(thuc, KHUNG_BUOC[j])) if a != b2), min(len(thuc), len(KHUNG_BUOC[j])))}")


# LUAT (luot 5, lop chot-yaml): THAN `run:` cua MOI buoc DO PACKET NAY THEM duoc khoa NGUYEN VAN. Truoc do y09 chi doi dong goi test
# CO MAT trong than ⇒ `exit 0` dat TRUOC no van qua; buoc `che do` cua `chuan-bi` them `exit 1` ⇒ chuan-bi do ⇒ ba job bat buoc
# `skipped`, context bat buoc khong duoc tao ⇒ PR bi CHAN (da do tren luot that: Issue #674 comment 5889459132). Than `run:` cua buoc CO SAN ngoai pham vi packet (bien gioi khai o y13).
RUN_BUOC_PACKET = {
    ('chuan-bi', 'phan loai diff (duong nhanh ho so)'): 'python3 ops/ci_duong_nhanh.py',
    ('chuan-bi', 'nguon thu hai cua output nghi (shell, khong doc ma cua PR)'): 'set -euo pipefail\ntest "$(git rev-parse HEAD^2)" = "$DAU"\ntest -n "$(git diff --name-only HEAD^1 HEAD)"\nif git diff --quiet HEAD^1 HEAD -- .github/workflows/ci.yml \'ops/ci_duong_nhanh*\'; then echo "cho_nghi=co" >> "$GITHUB_OUTPUT"; else echo "NGHI: khong nhom nao vi PR sua bo phan loai hoac ci.yml"; fi\n',
    ('gate', 'DUONG_NHANH - liet ke buoc bo qua (job gate)'): 'echo "DUONG_NHANH: bo qua cài actionlint cho G5 vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài shellcheck cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài rg cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua G5 kiem ban ke cong cu + T1..T8 (packet vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài Ruff 0.17.8 và in probe dương vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua PR head contains required EOL base vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua py_compile vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài Python 3.11 cho bước biên dịch vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua bien dich Python 3.11 (.claude/dev, ops) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua codex credential selftest (packet #300) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua idiom-ba-ten selftest vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua eol-policy selftest vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua pre-push selftest vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua bundled-fragment check (topology gói) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua gen_instructions selftest vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua command-registry unit test (AG-T0-03) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua tl selftest (luot PR — khong sinh bang chung) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua tl selftest (co bang chung exact-identity) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua tai len gate-evidence vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua workflow-audit strict vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua golden-test vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua determinism-audit strict vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua ci-phamvi guard (bang phu thuoc khop ma) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua ci-phamvi selftest (phan chung — cong co rang) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua release-check full vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua release-verify strict (lane LAND — manifest committed) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua release-verify strict (lane WORKER — manifest TẠM ngoài repo) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua release-bundle x2 cùng SHA-256 vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua tl_boot smoke vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài Python 3.11 cho launcher_test vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua launcher_test tron bo (Python 3.11, PR cham launcher) vi diff chi gom ops/{land,leases,reviews,specs}/**"\n',
    ('gate-ops', 'DUONG_NHANH - liet ke buoc bo qua (job gate-ops)'): 'echo "DUONG_NHANH: bo qua cài shellcheck cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài rg cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài actionlint cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua lease-publish selftest (đo lại setup sau G5) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua don-ref selftest (chốt xoá ref) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua don-nhanh selftest (chốt xoá nhánh) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua bo ca gate chay TRONG cgroup duoc uy quyen (Linux) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua gate lifecycle selftest (nen khong co cgroup) vi diff chi gom ops/{land,leases,reviews,specs}/**"\n',
    ('gate-ops', 'DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)'): 'set -euo pipefail\npython .claude/dev/packet_loop.py doctrine-scan --root .\npython ops/ci_duong_nhanh.py kiem-re\n',
    ('gate-ops', 'ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)'): 'python ops/ci_duong_nhanh_test.py',
    ('gate-nhanh-manh', 'DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-manh)'): 'echo "DUONG_NHANH: bo qua chạy mảnh nhanh_don_duoc (targeted_mutant_gate) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua actions/upload-artifact@v4 vi diff chi gom ops/{land,leases,reviews,specs}/**"\n',
    ('gate-nhanh-gop', 'DUONG_NHANH - gom KHONG DO (job gate-nhanh-gop)'): 'echo "GOM: KHONG DO — duong_nhanh, 0 manh (khong manh nao chay)"\n',
    ('gate-nhanh-gop', 'DUONG_NHANH - liet ke buoc bo qua (job gate-nhanh-gop)'): 'echo "DUONG_NHANH: bo qua actions/download-artifact@v4 vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua gộp mảnh nhanh_don_duoc (targeted_mutant_gate) vi diff chi gom ops/{land,leases,reviews,specs}/**"\n',
    ('gate-registry', 'DUONG_NHANH - liet ke buoc bo qua (job gate-registry)'): 'echo "DUONG_NHANH: bo qua cài actionlint cho G5 vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài shellcheck cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài rg cho G5 (cài xong đo lại) vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6 vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua cài Ruff 0.17.8 và in probe dương vi diff chi gom ops/{land,leases,reviews,specs}/**"\necho "DUONG_NHANH: bo qua test registry (phạm vi + các bộ chưa được nối) vi diff chi gom ops/{land,leases,reviews,specs}/**"\n',
}



@ca
def y13b_concurrency_master_theo_sha():
    """#1132 (spec CI-CONCURRENCY-MASTER r1): CA HAI workflow gac master (`ci.yml`, `launcher-windows.yml`) phai co
    `concurrency.group` BANG DUNG chuoi GROUP_MOI (so nguyen chuoi, khong chuoi con) va giu `cancel-in-progress` = HUY_CHUAN
    (chan 'va' bang cach tat huy tren PR)."""
    for ten in ("ci.yml", "launcher-windows.yml"):
        wf = doc_wf_tu((CAY / ".github" / "workflows" / ten).read_text(encoding="utf-8"))
        cc = wf.get("concurrency") or {}
        bang(cc.get("group") == GROUP_MOI, f"{ten}: concurrency.group = {cc.get('group')!r}, phai = {GROUP_MOI!r}")
        bang(cc.get("cancel-in-progress") == HUY_CHUAN,
             f"{ten}: cancel-in-progress = {cc.get('cancel-in-progress')!r}, phai = {HUY_CHUAN!r}")

@ca
def y14_than_run_cua_buoc_packet_them_khop_nguyen_van():
    wf = doc_wf()
    for (job, ten), mong in RUN_BUOC_PACKET.items():
        bang(tim_buoc(wf, job, ten).get("run") == mong, f"{job}/{ten}: than `run:` lech nguyen van da khoa")
    them = {(j, b.get("name")) for j, c in wf["jobs"].items() for b in c.get("steps") or []
            if "run" in b and any(d in f"{b.get('name')}\n{b.get('run')}" for d in ("DUONG_NHANH", "ci_duong_nhanh"))}
    bang(them == set(RUN_BUOC_PACKET), f"buoc cham duong nhanh ngoai bang khoa: thua {sorted(them - set(RUN_BUOC_PACKET))}, "
         f"thieu {sorted(set(RUN_BUOC_PACKET) - them)}")


@ca
def y15_loader_nghiem_tu_choi_khoa_trung_va_khoa_gop():
    """PyYAML lay ban CUOI cua khoa trung, im lang: `runs-on: windows-latest` roi `runs-on: ${{ matrix.os }}` qua het y13 (thay
    ban cuoi) trong khi GitHub co the doc KHAC (chua do tren GitHub). Loader nghiem phai do ca hai dang tren chinh van ban ci.yml, va ban that phai sach."""
    goc = (CAY / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    doc_wf_tu(goc)
    neo = "    runs-on: ${{ matrix.os }}\n"
    bang(neo in goc, "ha tang y15: khong thay neo runs-on matrix")
    for ten, vb in (("khoa trung", goc.replace(neo, "    runs-on: windows-latest\n" + neo, 1)),
                    ("khoa gop", goc.replace("jobs:\n", "x-mau: &mau\n  a: 1\njobs:\n  <<: *mau\n", 1))):
        bat = False
        # Di qua reader THAT cua moi ca y*, ke ca khi helper nghiem van con.
        with tempfile.TemporaryDirectory(prefix="cdn_yaml_reader_") as d:
            cay_tam = Path(d)
            tep = cay_tam / ".github" / "workflows" / "ci.yml"
            tep.parent.mkdir(parents=True)
            tep.write_text(vb, encoding="utf-8")
            with mock.patch.dict(globals(), {"CAY": cay_tam}, clear=False):
                with contextlib.suppress(TinHieuChotCa):
                    doc_wf()
                    bat = True
        bang(not bat, f"loader phai DO khi ci.yml co {ten}")


@ca
def y16_chuan_bi_co_tran_thoi_gian_buoc_va_job():
    """Chu kho (Issue #674 comment 5889513175): buoc checkout / phan-loai cua `chuan-bi` treo thi PR bi chan toi 360 phut.
    Hai buoc phai co `timeout-minutes` nho (<= 10) VA `continue-on-error: true` (het gio => roi `day_du`, khong lam job do);
    tran cap job phai lon hon tong hai tran buoc (khong thi job het gio TRUOC buoc, tuc do thay vi roi `day_du`). Ngu nghia
    het gio + `continue-on-error` o day la cua GitHub Actions theo tai lieu, chua tu do; ca nay chi khoa CAU HINH."""
    wf = doc_wf()
    cb = wf["jobs"]["chuan-bi"]
    tong = 0
    for b in buoc(wf, "chuan-bi"):
        if b.get("id") == "phan-loai" or str(b.get("uses", "")).startswith("actions/checkout"):
            tm = b.get("timeout-minutes")
            bang(isinstance(tm, int) and not isinstance(tm, bool) and 1 <= tm <= 10,
                 f"chuan-bi/{b.get('name') or b.get('uses')}: timeout-minutes phai la so nguyen 1..10, duoc {tm!r}")
            bang(b.get("continue-on-error") is True, f"chuan-bi/{b.get('name') or b.get('uses')}: het gio phai roi day_du")
            tong += tm
    bang(tong > 0, "chuan-bi: khong thay buoc phan loai nao")
    tj = cb.get("timeout-minutes")
    bang(isinstance(tj, int) and not isinstance(tj, bool) and tong < tj <= 30,
         f"chuan-bi: timeout-minutes cap job phai > {tong} (tong tran buoc) va <= 30, duoc {tj!r}")


CHO_PHEP_NUOT_LOI = {("chuan-bi", x) for x in ("actions/checkout@v4", "phan loai diff (duong nhanh ho so)", "nguon thu hai cua output nghi (shell, khong doc ma cua PR)")}


@ca
def y10_khong_continue_on_error_ngoai_danh_sach_cho_phep():
    """Cross-review luot 2 (P2): moi cua nuot loi phai dong bang MOT ca — o TOAN ci.yml, moi job va moi buoc, moi dang
    (literal, `${{ true }}`, chuoi, bieu thuc dieu kien). Chi hai buoc phan loai cua `chuan-bi` PHAI la literal True."""
    wf = doc_wf()
    for job, cau in wf["jobs"].items():
        bang(cau.get("continue-on-error", False) is False, f"{job}: continue-on-error cap job phai vang hoac false, duoc {cau.get('continue-on-error')!r}")
        for b in cau.get("steps") or []:
            khoa = (job, b.get("name") or b.get("uses"))
            gia_tri = b.get("continue-on-error", False)
            if khoa in CHO_PHEP_NUOT_LOI:
                bang(gia_tri is True, f"{khoa}: phai la literal true (fail-close ve day_du), duoc {gia_tri!r}")
            else:
                bang(gia_tri is False, f"{khoa}: continue-on-error phai vang hoac literal false, duoc {gia_tri!r}")


# ---------------------------------------------------------------- tầng 3: nối vào sổ test sống
def nap_so_dang_ky():
    import runpy
    return runpy.run_path(str(CAY / ".claude" / "dev" / "ci_dang_ky_test.py"))


@ca
def k01_so_dang_ky_nhan_muc_da_noi():
    m = nap_so_dang_ky()
    bang(DA_NOI_MUC in m["DANG_KY"], f"ci_dang_ky_test.DA_NOI phai co {DA_NOI_MUC!r}")
    loi, song, dang_ky = m["kiem"]()
    bang(not loi, f"so dang ky phai sach, duoc {loi}")
    bang(song == dang_ky and song > 0, f"so test song ({song}) phai BANG so dang ky ({dang_ky}) va > 0")


@ca
def k02_da_noi_dung_mot_lan_va_test_song_khop_tep():
    m = nap_so_dang_ky()
    song, _, _ = m["tim"](CAY)
    bang(DA_NOI_MUC in song, f"tep {DA_NOI_MUC} phai ton tai o muc dinh ops/ (vi tri chuan cua test song)")
    src = (CAY / ".claude" / "dev" / "ci_dang_ky_test.py").read_text(encoding="utf-8")
    bang(src.count(f'"{DA_NOI_MUC}"') == 1, f"muc {DA_NOI_MUC!r} phai xuat hien dung mot lan trong ci_dang_ky_test.py")


@ca
def k03_ci_goi_that_muc_da_noi():
    m = nap_so_dang_ky()
    loi, _, _ = m["kiem"]()
    bang(f"CI không gọi mục đăng ký: {DA_NOI_MUC}" not in loi, f"CI phai goi that {DA_NOI_MUC}: {loi}")


@ca_tu_kiem
def t91_ma_thoat_that_khi_ca_dat_do_va_hong():
    """Exec chính stanza __main__ trong tiến trình con; giữ main/runner thật, cô lập công việc nặng."""
    chuong_trinh = """
import ast, runpy, sys
tep, ket_qua = sys.argv[1:]
g = runpy.run_path(tep)["main"].__globals__
def sentinel():
    print("REVIEW_SENTINEL_CALLED")
    if ket_qua == "DO":
        raise g["TinHieuChotCa"]("review sentinel")
    if ket_qua == "HONG":
        raise RuntimeError("review sentinel")
g.update(CA={"t_fixture": sentinel}, CAY=g["ROOT_THAT"],
         chay_tap_dot_bien=lambda _: (len(g["DOT_BIEN"]), []),
         tu_kiem_phan_hang=lambda: [], dong_kiem_ke=lambda: "KIEM KE: fixture")
with open(tep, encoding="utf-8") as f:
    tree = ast.parse(f.read())
entry = tree.body[-1]
assert isinstance(entry, ast.If) and "__name__" in ast.unparse(entry.test)
g["__name__"] = "__main__"
sys.argv = [tep]
exec(compile(ast.Module(body=[entry], type_ignores=[]), tep, "exec"), g)
"""
    for ket_qua, rc_mong in (("DAT", 0), ("DO", 1), ("HONG", 1)):
        r = subprocess.run([sys.executable, "-B", "-c", chuong_trinh,
                            str(CAY / "ops" / "ci_duong_nhanh_test.py"), ket_qua],
                           capture_output=True, text=True, timeout=60)
        bang(r.returncode == rc_mong and r.stdout.count("REVIEW_SENTINEL_CALLED") == 1
             and r.stdout.rstrip().endswith("TONG: DAT" if rc_mong == 0 else "TONG: DO"),
             f"entry/{ket_qua}: rc={r.returncode}, stdout={r.stdout[-700:]!r}, stderr={r.stderr[-300:]!r}")


@ca_tu_kiem
def t92_runner_thuc_su_goi_ca_va_phan_biet_loi():
    goi = []
    for ket_qua in ("DAT", "DO", "HONG"):
        def sentinel():
            goi.append(ket_qua)
            if ket_qua == "DO":
                raise TinHieuChotCa("review sentinel DO")
            if ket_qua == "HONG":
                raise RuntimeError("review sentinel HONG")
        with mock.patch.dict(CA, {"t_fixture": sentinel}, clear=True):
            hang, chi_tiet = chay_ca_trong_tien_trinh("t_fixture")
        bang(hang == ket_qua and goi.count(ket_qua) == 1,
             f"runner/{ket_qua}: phai goi dung mot lan va giu phan hang, duoc {hang}/{chi_tiet}, calls={goi}")
        bang(ket_qua == "DAT" or "review sentinel" in chi_tiet,
             f"runner/{ket_qua}: mat ly do goc {chi_tiet!r}")


@ca_tu_kiem
def t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that():
    """Luot 6 (lop chot-yaml, tang 'duong goi that' tiep theo — executor tu liet ke): CI chi doc MA THOAT cua tien trinh (buoc `run` cua GitHub Actions theo tai lieu).
    (1) `main` phai tra rc=1 + `TONG: DO` khi BAT KY dieu kien nao hong (ca do, dot bien khong giet, xau, tu kiem, ten trung),
    va dong `CA:`/`DOT BIEN:` in dung tu so/mau. (2) `__main__` phai chuyen ma cua `main` ra ma thoat that (tien trinh con)."""
    import io
    n, m = len(CA), len(DOT_BIEN)
    ds_trung = list(DOT_BIEN) + list(DOT_BIEN[:1])
    kich_ban = (
        ("sach", {}, 0),
        ("mot ca do", {"chay_ca_trong_tien_trinh": lambda t: ("DO", "gia") if t == next(iter(CA)) else ("DAT", "")}, 1),
        ("dot bien thieu giet", {"chay_tap_dot_bien": lambda _: (m - 1, [])}, 1),
        ("co xau", {"chay_tap_dot_bien": lambda _: (m, ["x: HONG"])}, 1),
        ("tu kiem hong", {"tu_kiem_phan_hang": lambda: ["gia"]}, 1),
        ("ten dot bien trung", {"DOT_BIEN": ds_trung, "TEN_DOT_BIEN": [d[0] for d in ds_trung],
                                "chay_tap_dot_bien": lambda _: (len(ds_trung), [])}, 1),
    )
    for ten, va, mong in kich_ban:
        ra = io.StringIO()
        goc = {"CAY": ROOT_THAT, "chay_ca_trong_tien_trinh": lambda _: ("DAT", ""),
               "chay_tap_dot_bien": lambda _: (m, []), "tu_kiem_phan_hang": lambda: [], "dong_kiem_ke": lambda: "KIEM KE: gia"}
        with mock.patch.dict(globals(), {**goc, **va}, clear=False), contextlib.redirect_stdout(ra):
            rc = main([])
        dong = ra.getvalue().splitlines()
        bang(rc == mong and dong[-1] == ("TONG: DAT" if mong == 0 else "TONG: DO"), f"main/{ten}: rc={rc} mong {mong}, dong cuoi {dong[-1:]}")
        dong_ca = {"sach": f"CA: {n}/{n} dat · 0 do · 0 hong", "mot ca do": f"CA: {n - 1}/{n} dat · 1 do · 0 hong"}.get(ten)
        dong_db = {"sach": f"DOT BIEN: {m}/{m} bi giet dung ly do", "dot bien thieu giet": f"DOT BIEN: {m - 1}/{m} bi giet dung ly do"}.get(ten)
        for mong_dong in (dong_ca, dong_db):
            bang(mong_dong is None or mong_dong in dong,
                 f"main/{ten}: thieu dong {mong_dong!r} (tu so phai la so dem THAT, khong phai mau): "
                 f"{[d for d in dong if d.startswith(('CA:', 'DOT BIEN:'))]}")
        tk = "TU KIEM PHAN HANG: " + ("DO" if ten == "tu kiem hong" else "DAT") + \
            f" ({len(MAU_RC)} mau rc, {len(TU_KIEM_DOT_BIEN)} dot bien that)"
        bang([d for d in dong if d.startswith("TU KIEM PHAN HANG:")] == [tk], f"main/{ten}: dong tu kiem phai DUNG {tk!r}")
        if ten == "sach":
            nhan = ("CA:", "DOT BIEN:", "KIEM KE:", "TU KIEM PHAN HANG:", "TONG:")
            bang([d for d in dong if d.startswith(nhan)] == [dong_ca, dong_db, "KIEM KE: gia", tk, "TONG: DAT"],
                 f"main/{ten}: tap dong tong ket phai khop DUNG: {[d for d in dong if d.startswith(nhan)]}")
    r = subprocess.run([sys.executable, "-B", str(CAY / "ops" / "ci_duong_nhanh_test.py"), "doi-so-la"],
                       capture_output=True, timeout=60, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    bang(r.returncode == 2, f"__main__ phai chuyen ma cua main (2 voi doi so la) ra ma thoat that, duoc rc={r.returncode}")


@ca_tu_kiem
def t94_main_in_dong_kiem_ke_that():
    """Do output cua main voi runner con gia de tranh de quy; so dem van tu CA/DOT_BIEN that."""
    import io
    ra = io.StringIO()
    with mock.patch.dict(globals(), {
        "CAY": ROOT_THAT,
        "chay_ca_trong_tien_trinh": lambda _: ("DAT", ""),
        "chay_tap_dot_bien": lambda _: (len(DOT_BIEN), []),
        "tu_kiem_phan_hang": lambda: [],
    }, clear=False), contextlib.redirect_stdout(ra):
        rc = main([])
    dong = [d for d in ra.getvalue().splitlines() if d.startswith("KIEM KE:")]
    bang(rc == 0 and dong == [dong_kiem_ke()],
         "main phai in dung mot dong KIEM KE duoc doi chieu doc lap boi t96")


@ca_tu_kiem
def t94a_che_do_harness_chi_nhan_chuoi_chinh_xac():
    for value in (None, "", "day_du", "Duong_nhanh", "duong_nhanh ", " duong_nhanh",
                  "duong_nhanh\n", "tu_dong", 1, True, b"duong_nhanh"):
        with mock.patch.object(os.environ, "get", return_value=value):
            bang(che_do_harness() == "day_du", f"che_do_harness nhan sai {value!r}")
    with mock.patch.object(os.environ, "get", return_value="duong_nhanh"):
        bang(che_do_harness() == "chi_ca", "duong_nhanh chinh xac phai chi chay ca")
    bang({"wp1143_m1_strip", "wp1143_m2_missing_fast"} <= {x[0] for x in DOT_BIEN},
         "c1 phai co dot bien kiem dung chuoi")


@ca_tu_kiem
def t94b_main_chi_bo_dot_bien_khi_nhan_duong_nhanh():
    import io
    for value, quick in ((None, False), ("day_du", False), ("duong_nhanh", True)):
        calls = []
        def fake_mutants(tap):
            calls.append(len(tap))
            return len(tap), []
        patch_env = {"CI_DUONG_NHANH_CHE_DO": value} if value is not None else {}
        with mock.patch.dict(os.environ, patch_env, clear=False), \
             mock.patch.dict(globals(), {"CAY": ROOT_THAT, "CA": {"fixture": lambda: None},
                 "chay_tap_dot_bien": fake_mutants, "tu_kiem_phan_hang": lambda: [],
                 "dong_kiem_ke": lambda: "KIEM KE: fixture"}, clear=False), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            if value is None:
                os.environ.pop("CI_DUONG_NHANH_CHE_DO", None)
            rc = main([])
        lines = out.getvalue().splitlines()
        bang(rc == 0 and calls == ([] if quick else [len(DOT_BIEN)]),
             f"mode {value!r}: rc={rc}, calls={calls}")
        marker = f"DOT BIEN: BO QUA {len(DOT_BIEN)} (che_do=duong_nhanh)" if quick else \
                 f"DOT BIEN: {len(DOT_BIEN)}/{len(DOT_BIEN)} bi giet dung ly do"
        bang(marker in lines and lines[-1] == "TONG: DAT", f"mode {value!r}: {lines[-5:]}")
    with mock.patch.dict(os.environ, {"CI_DUONG_NHANH_CHE_DO": "duong_nhanh"}), \
         mock.patch.dict(globals(), {"CAY": ROOT_THAT, "CA": {"fixture": lambda: None},
             "chay_ca_trong_tien_trinh": lambda _: ("DO", "fixture"),
             "chay_tap_dot_bien": lambda _: (_ for _ in ()).throw(AssertionError("mutants ran")),
             "tu_kiem_phan_hang": lambda: [], "dong_kiem_ke": lambda: "KIEM KE: fixture"}, clear=False), \
         contextlib.redirect_stdout(io.StringIO()) as out:
        rc = main([])
    bang(rc == 1 and out.getvalue().splitlines()[-1] == "TONG: DO", "ca do tren duong nhanh van phai do")


@ca_tu_kiem
def t94c_main_go_env_o_ca_va_con_va_khoi_phuc_ca_ngoai_le():
    import io
    key, seen = "CI_DUONG_NHANH_CHE_DO", []
    def fake_run(*args, **kwargs):
        seen.append(("child", kwargs["env"].get(key)))
        return type("Result", (), {"returncode": 0, "stdout": b"", "stderr": b""})()
    def fixture():
        seen.append(("case", os.environ.get(key)))
        chay_con("fixture", ROOT_THAT)
    common = {"CAY": ROOT_THAT, "CA": {"fixture": fixture},
              "chay_tap_dot_bien": lambda _: (_ for _ in ()).throw(AssertionError("mutants ran")),
              "tu_kiem_phan_hang": lambda: [], "dong_kiem_ke": lambda: "KIEM KE: fixture"}
    with mock.patch.dict(os.environ, {key: "duong_nhanh"}), \
         mock.patch.dict(globals(), common, clear=False), mock.patch.object(subprocess, "run", side_effect=fake_run), \
         contextlib.redirect_stdout(io.StringIO()):
        bang(main([]) == 0, "duong nhanh phai dat")
        bang(os.environ.get(key) == "duong_nhanh", "phai khoi phuc env sau main")
    bang(seen == [("case", None), ("child", None)], f"env loc vao ca/con: {seen}")
    class Probe(Exception):
        pass
    calls = []
    def explode():
        calls.append("called")
        raise Probe()
    with mock.patch.dict(os.environ, {key: "duong_nhanh"}), \
         mock.patch.dict(globals(), {**common, "tu_kiem_phan_hang": explode}, clear=False), \
         mock.patch.object(subprocess, "run", side_effect=fake_run), contextlib.redirect_stdout(io.StringIO()):
        try:
            main([])
        except Probe:
            pass
        else:
            bang(False, "ngoai le phai thoat khoi main")
        bang(calls == ["called"] and os.environ.get(key) == "duong_nhanh", "finally phai khoi phuc env")


@ca_tu_kiem
def t94d_harness_step_doc_dung_env_che_do():
    name = "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)"
    expected = {"CI_DUONG_NHANH_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"}
    step = next(b for b in doc_wf()["jobs"]["gate-ops"]["steps"] if b.get("name") == name)
    bang(step.get("env") == expected and step.get("run") == "python ops/ci_duong_nhanh_test.py"
         and chuan_hoa_if(step.get("if")) == IF_BUOC_CHUAN["gate-ops"][name], f"harness step drift: {step}")
    bang(Y04_ENV_BUOC_CHE_DO[("gate-ops", name)] == expected, "Y04 allowlist phai ghi dung env")
    bang({"wp1143_m6_constant_yaml", "wp1143_m7_missing_yaml"} <= {x[0] for x in DOT_BIEN},
         "c4 phai co dot bien cau truc YAML")


@ca_tu_kiem
def t95_lan_chay_day_du_chi_do_kho_chua_test():
    bang(loi_cay_duoi_do(ROOT_THAT, ROOT_THAT) == "", "kho that phai duoc nhan")
    bang(loi_cay_duoi_do(Path(tempfile.gettempdir()), ROOT_THAT) != "", "cay khac kho chua test phai bi tu choi o lan chay day du")
    # Kiem DUONG GOI main, khong chi helper; vo hieu hoa bo ca de khong de quy.
    import io
    with tempfile.TemporaryDirectory(prefix="cdn_main_scope_") as d:
        ra, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(globals(), {"CAY": Path(d), "CA": {}}, clear=False), \
             mock.patch.dict(globals(), {"chay_tap_dot_bien": lambda _: (0, []),
                                         "tu_kiem_phan_hang": lambda: []}, clear=False), \
             contextlib.redirect_stdout(ra), contextlib.redirect_stderr(err):
            rc = main([])
        bang(rc == 2 and "CAY DUOI DO KHAC KHO CHUA TEST" in err.getvalue()
             and "CA:" not in ra.getvalue() and "TONG:" not in ra.getvalue(),
             "main phai tu choi cay ngoai TRUOC khi chay/in ket qua suite")


# ---------------------------------------------------------------- tự kiểm của chính bộ test
@ca_tu_kiem
def t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin():
    """Lop bang-do (P3 luot 4, va luot 5 tu do): phan nhom theo TIEN TO da tu lech hai lan (tai 7b8c856 kiem ke theo tien to
    khai 38/12/3, do that 35/12/3/3; roi t96 — mot ca tu kiem — bi dem la "hanh vi"). Nay nhom `tu_kiem` KHAI tai cho
    (`@ca_tu_kiem`) va duoc doi chieu voi DAU HIEU AST DOC LAP: ca nao cham noi tang cua chinh bo test (`CA`, `DOT_BIEN`, phan
    hang, docstring, tep test) la tu kiem, va nguoc lai. Dong `KIEM KE:` in ra (neo cua moi bang so) phai khop so dem doc lap."""
    nhom = phan_hoach_ca()
    moi = [ten for ds in nhom.values() for ten in ds]
    bang(len(moi) == len(set(moi)) == len(CA) and set(moi) == set(CA), "phan hoach phai phu kin va khong giao nhau")
    cay = ast.parse((HERE / "ci_duong_nhanh_test.py").read_text(encoding="utf-8"))
    cham_noi_tang = set()
    for nut in cay.body:
        if isinstance(nut, ast.FunctionDef) and nut.name in CA:
            for x in ast.walk(nut):
                ten_x = x.id if isinstance(x, ast.Name) else (x.value if isinstance(x, ast.Constant) else None)
                if ten_x in DAU_HIEU_TU_KIEM:
                    cham_noi_tang.add(nut.name)
    bang(set(nhom["tu_kiem"]) == cham_noi_tang,
         f"nhom tu_kiem lech dau hieu AST: khai ma khong cham noi tang {sorted(set(nhom['tu_kiem']) - cham_noi_tang)}, "
         f"cham noi tang ma khong khai {sorted(cham_noi_tang - set(nhom['tu_kiem']))}")
    con_lai = [n for n in CA if n not in cham_noi_tang]
    doc_lap = {"hanh_vi": [n for n in con_lai if n.startswith("t")], "cau_truc_yaml": [n for n in con_lai if n.startswith("y")],
               "so_dang_ky": [n for n in con_lai if n.startswith("k")], "tu_kiem": [n for n in CA if n in cham_noi_tang]}
    bang(nhom == doc_lap, f"phan hoach lech quy tac doc lap: {[(k, len(v), len(doc_lap[k])) for k, v in nhom.items()]}")
    dem_tep = {}
    for d in DOT_BIEN:
        dem_tep[d[1][0]] = dem_tep.get(d[1][0], 0) + 1
    so = dict(re.findall(r"([\w./-]+)=(\d+)", dong_kiem_ke()))
    mong = {**{k: str(len(v)) for k, v in doc_lap.items()}, **{t: str(n) for t, n in dem_tep.items()}}
    bang(so == mong and dong_kiem_ke().count(f"= {len(CA)} ·") == 1 and dong_kiem_ke().endswith(f"= {len(DOT_BIEN)}"),
         f"dong KIEM KE lech so dem doc lap: {dong_kiem_ke()!r} != {mong}")


@ca_tu_kiem
def t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong():
    """Cross-review luot 3 (P2): `dich=()` va iterator bi tieu thu deu ra GIET gia (`all([])`). Kiem o BA cua: callee
    (`chay_mot_dot_bien`), caller (`chay_tap_dot_bien`), va ten ca khong ton tai."""
    vo_hai = (MA, lambda vb: thay_mot(vb, "TOI_DA_TEN_IN = 5\n", "TOI_DA_TEN_IN = 5  # vo hai\n"))
    that = (MA, lambda vb: thay_mot(vb, '"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", "scripts/")\nMAU_SHA'))
    t01, t02 = "t01_toan_ho_so_duong_nhanh", "t02_co_tep_ma_day_du"
    for ten, dich in (("rong", ()), ("ten la", ("ca_khong_ton_tai",)), ("iterator rong", iter(()))):
        hang, _ = chay_mot_dot_bien("vo_hai_" + ten, vo_hai, dich)
        bang(hang == "HONG", f"callee: dich {ten} phai la HONG (khong co bang chung duong), duoc {hang}")
    for ten, dich in (("tuple", (t01,)), ("iterator", iter((t01,))), ("generator", (x for x in (t01,)))):
        hang, _ = chay_mot_dot_bien("vo_hai_" + ten, vo_hai, dich)
        bang(hang == "SONG_SOT", f"callee: dot bien VO HAI voi dich {ten} phai SONG_SOT (khong bao gio GIET), duoc {hang}")
        hang, _ = chay_mot_dot_bien("that_" + ten, that, (x for x in (t02,)) if ten == "generator" else (iter((t02,)) if ten == "iterator" else (t02,)))
        bang(hang == "GIET", f"callee: dot bien THAT voi dich {ten} phai GIET, duoc {hang}")
    # ca dich DO san tren ban goc thi lượt giet khong quy duoc cho dot bien => HONG, khong duoc GIET
    do_san = lambda ten_ca, cay: (3, f"DO:{ten_ca}:do san")   # noqa: E731
    hang, _ = chay_mot_dot_bien("do_san", that, (t02,), chay=do_san)
    bang(hang == "HONG", f"ca dich do san tren ban goc phai la HONG (kiem chung ban goc), duoc {hang}")
    giet, xau = chay_tap_dot_bien([("a_rong", vo_hai, ()), ("b_iter_vo_hai", vo_hai, iter((t01,))), ("c_ten_la", vo_hai, ("khong_co",))])
    bang(giet == 0 and all(any(x.startswith(t) for x in xau) for t in ("a_rong", "b_iter_vo_hai", "c_ten_la")),
         f"caller: ba muc khong co bang chung phai deu KHONG bi giet va deu vao danh sach xau: giet={giet} xau={xau}")
    giet, xau = chay_tap_dot_bien([("d_iter_that", that, iter((t02,)))])
    bang(giet == 1 and not xau, f"caller: iterator hop le + dot bien that phai GIET dung 1: giet={giet} xau={xau}")


@ca_tu_kiem
def t1967_nen_chay_mot_lan_va_van_chan_giet():
    """wp1967: chay moi ca dich tren ban goc mot lan trong cay rieng; nen hong, thieu, loi dung cay hay future deu ra HONG."""
    a, a2, b_, c, d = list(CA)[:5]
    sua = lambda ten: (MA, lambda vb, ten=ten: vb + f"# wp1967:{ten}\n")   # noqa: E731
    goi, khoa = [], threading.Lock()

    def gia(ten_ca, cay):
        cuoi = (Path(cay) / MA).read_text(encoding="utf-8").splitlines()[-1]
        ten_db = cuoi.removeprefix("# wp1967:") if cuoi.startswith("# wp1967:") else None
        with khoa:
            goi.append((ten_ca, ten_db, str(cay)))
        if ten_db is not None:
            if ten_db == "a_song":
                return 0, "", []
            if ten_db == "a_het":
                return (0, "", []) if ten_ca == a else (3, f"DO:{ten_ca}:x\n", [f"{DAU_HET_HAN} x 1"])
            return 3, f"DO:{ten_ca}:x\n", []
        if ten_ca == d:
            raise OSError("nen hong")
        return {a: (0, "", []), a2: (0, "", []), b_: (3, f"DO:{b_}:do san\n", []),
                c: (0, "", [f"{DAU_HET_HAN} x 1"])}[ten_ca]

    tap = [
        ("a1", sua("a1"), (a,)), ("a2", sua("a2"), (a,)), ("a3", sua("a3"), (a, a)),
        ("a_song", sua("a_song"), (a,)), ("a_het", sua("a_het"), (a, a2)),
        ("ab", sua("ab"), (a, b_)), ("b", sua("b"), (b_,)), ("c", sua("c"), (c,)), ("d", sua("d"), (d,)),
    ]
    with mock.patch.dict(globals(), {"chay_con": gia}):
        giet, xau = chay_tap_dot_bien(tap)
    bang_xau = {x.split(":", 1)[0]: x for x in xau}
    bang(giet == 3 and set(bang_xau) == {"a_song", "a_het", "ab", "b", "c", "d"},
         f"ket qua tap lech: giet={giet} xau={xau}")
    bang(": SONG_SOT " in bang_xau["a_song"] and ": HET_HAN " in bang_xau["a_het"],
         f"hang tong ban sua lech: {bang_xau}")
    bang(all(": HONG " in bang_xau[k] for k in ("ab", "b", "c", "d"))
         and b_ in bang_xau["ab"] and DAU_HET_HAN in bang_xau["c"] and "OSError" in bang_xau["d"],
         f"ly do nen hong lech: {bang_xau}")
    nen = [g for g in goi if g[1] is None]
    bang(sorted(g[0] for g in nen) == sorted((a, a2, b_, c, d)), f"moi ca dich chay nen dung mot lan: {nen}")
    cay_nen = {g[2] for g in nen}
    cay_sua = {g[2] for g in goi if g[1] is not None}
    bang(len(cay_nen) == 5 and not (cay_nen & cay_sua), "nen phai co cay rieng khong chung voi cay dot bien")
    theo_db = {}
    for ten_ca, ten_db, cay in goi:
        if ten_db is not None:
            theo_db.setdefault(ten_db, []).append((ten_ca, cay))
    mong_chuoi = {"a1": [a], "a2": [a], "a3": [a, a], "a_song": [a], "a_het": [a, a2],
                  "ab": [a, b_], "b": [b_], "c": [c], "d": [d]}
    bang({k: [x[0] for x in v] for k, v in theo_db.items()} == mong_chuoi,
         f"chuoi dich va boi so tren ban sua lech: {theo_db}")
    bang(all(len({x[1] for x in v}) == 1 for v in theo_db.values()) and len(cay_sua) == len(mong_chuoi),
         "moi dot bien phai chay tren cay rieng cua no")
    bang(not any(Path(g[2]).exists() for g in goi), "cay tam phai duoc xoa")

    # Duong goi that: thieu ket qua nen (None) va ngoai le Future o chay_tap_dot_bien
    def nen_gia(ten_ca):
        if ten_ca == b_:
            return None
        if ten_ca == c:
            raise SuDoGia("future hong")
        return 0, "", []
    with mock.patch.dict(globals(), {"chay_nen": nen_gia, "chay_con": lambda t, g: (3, f"DO:{t}:x\n", [])}):
        try:
            g2, x2 = chay_tap_dot_bien([("ok", sua("ok"), (a,)), ("thieu", sua("thieu"), (b_,)), ("fut", sua("fut"), (c,))])
        except SuDoGia as e:
            bang(False, f"ngoai le Future thoat khoi chay_tap_dot_bien: {e}")
    bx2 = {x.split(":", 1)[0]: x for x in x2}
    bang(g2 == 1 and set(bx2) == {"thieu", "fut"} and ": HONG " in bx2["thieu"] and "khong co ket qua" in bx2["thieu"]
         and ": HONG " in bx2["fut"] and "SuDoGia" in bx2["fut"],
         f"thieu ket qua nen hoac loi Future qua caller phai HONG va khong dung tap: giet={g2} xau={x2}")
    bang(ly_do_nen_hong(a, None) != "", "thieu ket qua nen phai la hong")

    # Loi dung cay mot phan: dung_cay_tam phai don cay da tao va chay_tap_dot_bien tra HONG cho dot bien lien quan
    tl = threading.local()
    cay_do = []
    goc_mkdtemp, goc_copy, goc_chay_nen = tempfile.mkdtemp, shutil.copyfile, chay_nen

    def mkdtemp_theo(*ar, **kw):
        p = goc_mkdtemp(*ar, **kw)
        if getattr(tl, "hong", False):
            cay_do.append(Path(p))
        return p

    def copy_hong(*ar, **kw):
        if getattr(tl, "hong", False):
            raise SuDoGia("dung cay hong")
        return goc_copy(*ar, **kw)

    def chay_nen_boc(ten_ca):
        if ten_ca == b_:
            tl.hong = True
            try:
                return goc_chay_nen(ten_ca)
            finally:
                tl.hong = False
        return goc_chay_nen(ten_ca)

    try:
        with mock.patch.object(tempfile, "mkdtemp", mkdtemp_theo), mock.patch.object(shutil, "copyfile", copy_hong), \
                mock.patch.dict(globals(), {"chay_nen": chay_nen_boc, "chay_con": lambda t, g: (3, f"DO:{t}:x\n", []) if (Path(g) / MA).read_text(encoding="utf-8").endswith("# wp1967:ok\n") else (0, "", [])}):
            try:
                g3, x3 = chay_tap_dot_bien([("ok", sua("ok"), (a,)), ("cay_loi", sua("cay_loi"), (b_,))])
            except SuDoGia as e:
                bang(False, f"loi dung cay nen thoat khoi chay_tap_dot_bien: {e}")
        bang(g3 == 1 and len(x3) == 1 and x3[0].startswith("cay_loi: HONG ") and "SuDoGia" in x3[0],
             f"loi dung cay nen phai HONG dot bien lien quan, dot bien doc lap van GIET: giet={g3} xau={x3}")
        bang(len(cay_do) == 1 and not cay_do[0].exists(), f"cay dung do khi dung_cay_tam loi phai duoc don: {cay_do}")
    finally:
        for p in cay_do:
            shutil.rmtree(p, ignore_errors=True)

    # Callee goi truc tiep mac dinh van chay nen tren ban goc (phan biet voi test_go_kiem_chung_ban_goc)
    luot_tt = []

    def gia_tt(ten_ca, cay):
        da_sua = (Path(cay) / MA).read_text(encoding="utf-8").endswith("# wp1967:tt\n")
        luot_tt.append(da_sua)
        return (3, f"DO:{ten_ca}:do san\n", []) if not da_sua else (3, f"DO:{ten_ca}:x\n", [])
    hang_tt, _ = chay_mot_dot_bien("tt", sua("tt"), (a,), chay=gia_tt)
    bang(hang_tt == "HONG" and luot_tt == [False],
         f"callee goi truc tiep mac dinh phai tu chay nen tren ban goc truoc khi sua: hang={hang_tt} luot={luot_tt}")


@ca_tu_kiem
def t98_docstring_khong_ghim_so_ca_va_khoang_ten():
    """Bang giao/docstring troi so HAI luot lien (P3 luot 1 va luot 2): so ca, so dot bien va khoang `tNN..tMM` chi nguon
    duy nhat la `CA`/`DOT_BIEN`. Docstring cua module va cua `ops/ci_duong_nhanh.py` khong duoc ghim chung."""
    mau = re.compile(r"\b\d+\s*/\s*\d+\s*(?:ca|dot bien|đột biến)|`?t\d\d`?\s*(?:\.\.|–|-)\s*`?t\d\d"
                     r"|\b(?:\d+|NĂM|BA|BỐN|SÁU|BẢY|TÁM|năm|ba|bốn|sáu|bảy|tám)\s+(?:mẫu rc|đột biến (?:thật|thực))")
    ma_sp = ast.get_docstring(ast.parse((CAY / "ops" / "ci_duong_nhanh.py").read_text(encoding="utf-8"))) or ""
    for ten, doc in (("ci_duong_nhanh_test.py (module dang chay)", globals().get("__doc__") or ""), ("ci_duong_nhanh.py", ma_sp)):
        thay = mau.findall(doc)
        bang(not thay, f"{ten}: docstring ghim so ca/khoang ten (se troi): {thay}")


# ---- lop `bang-do-thieu-neo-va-thieu-kiem-ke` (cross-review luot 15): con so trong van xuoi la PHEP DO tai MOT thoi diem; khong
# neo thi no troi khi merge master ma khong ai thay. Don vi neo la CAU, trong MOI doan docstring va MOI khoi chu thich, o CA hai tep.
MAU_TACH_DOAN = re.compile(r"\n[ \t]*\n|\n[ \t]*(?=·\s)")
MAU_TACH_CAU = re.compile(r"(?<=[.;!?])\s+")
MAU_SO_TRONG_VAN = re.compile(r"\d+(?:[.,/]\d+)*")
MAU_NGAY = re.compile(r"(?<!\d)(?:\d{1,2}-\d{1,2}-\d{4}|\d{4}-\d{1,2}-\d{1,2})(?!\d)")
MODE_GIT_HOP_LE = frozenset({"000000", "100644", "100755", "120000", "160000"})
# Danh sach CHO PHEP (khong phai danh sach CAM): ngu canh NGAY TRUOC con so lam no thanh DINH DANH hay MA, khong phai so do.
# Con so khong khop dang nao o day la SO DO, va CHINH cau chua no phai co neo.
TRUOC_KHONG_PHAI_SO_DO = re.compile(
    r"(?:[^\W\d]-?"                                                            # dinh danh: t20zh, r2, F821, UTF-8
    r"|#|\bissues/|\bpull/|\brun |\bcomment "                                   # so hieu Issue/PR/run/comment
    r"|(?i:\b(?:lượt|luot|lần thứ|lan thu|lan|tầng|nghiệm thu|nghiem thu)) "     # so thu tu luot/tang/nghiem thu
    r"|[^\W\d]=-?"                                                             # khoa=gia tri: rc=8, rc=-9, size=40
    r"|(?:==|!=|<=|>=|<|>) ?"                                                  # phep so sanh
    r"|(?i:\b(?:exit|thoát|thoat)) )$")                                         # ma thoat
# Neo: SHA (bay toi bon muoi ky tu hex, co CA chu a-f LAN chu so) hoac dinh danh BEN cua nguon ngoai (run CI, comment).
MAU_NEO_SO_DO = re.compile(r"(?<![0-9A-Za-z_])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}(?![0-9A-Za-z_])"
                           r"|\brun \d{6,}|\bcomment \d{6,}|\bissuecomment-\d{6,}")
# So do ve KHO viet bang CHU (cross-review luot 16): tu-so dung NGAY truoc danh tu thuc the kho van la so do va phai co neo;
# `ca`/`cả` dung truoc (`CA hai tep` = ca hai, dem cau truc) thi khong. Quy uoc khong doi: so do ve kho viet bang chu so.
MAU_SO_CHU_KHO = re.compile(r"(?i)(?<!\bca )(?<!\bcả )(?<![\w-])(?:hai|ba|bốn|bon|năm|sáu|bảy|tám|chín|mười|mươi|muoi|trăm|tram)"
                            r"\s+(?:tệp|tep|lease|merge|PR|ref|nhánh|nhanh)(?![\w-])")
# So do trong THONG BAO `bang(...)` (cross-review luot 16): chi so dung NGAY sau dau hieu do viet thuong (`do `/`đo `); so cau
# truc trong thong bao (gia tri `fetch-depth`, ma `rc`, kich thuoc bang) khong phai so do.
MAU_SO_DO_THONG_BAO = re.compile(r"(?<![\w])(?:do|đo) (\d+(?:[.,/]\d+)*)(?![\w/])")
# LUAT cua bo test (doc lap voi MAU_SO_CHU_KHO, KHONG sinh bieu thuc tu day): moi tu-so va moi danh tu kho bieu thuc phai bat —
# mau tu kiem cua t98b sinh tu hai bo nay, nen go mot nhanh khoi bieu thuc thi mau cua nhanh ay lech.
SO_CHU_LUAT = ("hai", "ba", "bốn", "bon", "năm", "sáu", "bảy", "tám", "chín", "mười", "mươi", "muoi", "trăm", "tram")
DANH_TU_KHO_LUAT = ("tệp", "tep", "lease", "merge", "PR", "ref", "nhánh", "nhanh")


def cau_tai_lieu(nguon):
    """(dong, loai, cau) cho MOI cau cua MOI doan docstring (module/class/def; doan tach theo dong trong va gach `·`) va cua
    MOI khoi chu thich (cac dong `#` lien tiep)."""
    import io
    import tokenize
    doan = []
    for nut in ast.walk(ast.parse(nguon)):
        if isinstance(nut, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            d = ast.get_docstring(nut, clean=False)
            if d:
                doan += [(nut.body[0].lineno, "docstring", p) for p in MAU_TACH_DOAN.split(d)]
    khoi = []
    for tok in tokenize.generate_tokens(io.StringIO(nguon).readline):
        if tok.type == tokenize.COMMENT:
            if khoi and khoi[-1][3] == tok.start[0] - 1:
                khoi[-1] = (khoi[-1][0], "chu thich", khoi[-1][2] + "\n" + tok.string, tok.start[0])
            else:
                khoi.append((tok.start[0], "chu thich", tok.string, tok.start[0]))
    doan += [k[:3] for k in khoi]
    return [(dong, loai, cau) for dong, loai, p in doan for cau in MAU_TACH_CAU.split(p) if cau.strip()]


def cau_thong_bao(nguon):
    """(dong, loai, cau) cho MOI cau cua phan TINH cua doi so thu hai cua MOI loi goi `bang(...)` (chuoi hoac f-string)."""
    ra = []
    for nut in ast.walk(ast.parse(nguon)):
        if isinstance(nut, ast.Call) and isinstance(nut.func, ast.Name) and nut.func.id == "bang" and len(nut.args) >= 2:
            a = nut.args[1]
            phan = [a] if isinstance(a, ast.Constant) else list(a.values) if isinstance(a, ast.JoinedStr) else []
            txt = " ".join(p.value for p in phan if isinstance(p, ast.Constant) and isinstance(p.value, str))
            ra += [(nut.lineno, "thong bao", cau) for cau in MAU_TACH_CAU.split(txt) if cau.strip()]
    return ra


def so_do_trong_cau(cau):
    """Con so trong `cau` KHONG thuoc dang cho phep (dinh danh, ngay, so hieu, ma, mode git, danh so `(N)`/`[N]`)."""
    ngay = [k.span() for k in MAU_NGAY.finditer(cau)]
    so = []
    for k in MAU_SO_TRONG_VAN.finditer(cau):
        a, b = k.span()
        truoc, sau = cau[:a], cau[b:]
        if (any(x <= a and b <= y for x, y in ngay) or sau[:1].isalpha() or sau[:1] == "_"
                or TRUOC_KHONG_PHAI_SO_DO.search(truoc[-30:])
                or (truoc[-1:], sau[:1]) in (("(", ")"), ("[", "]"))
                or set(re.split(r"[/,]", k.group())) <= MODE_GIT_HOP_LE):
            continue
        so.append(k.group())
    so += [k.group() for k in MAU_SO_CHU_KHO.finditer(cau)]
    return so


def so_do_khong_neo(nguon):
    """(so con so do tim thay, [(dong, loai, cac so, cau)] cua moi cau co so do ma KHONG co neo trong CHINH cau ay)."""
    tong, thieu = 0, []
    for dong, loai, cau in cau_tai_lieu(nguon) + cau_thong_bao(nguon):
        so = MAU_SO_DO_THONG_BAO.findall(cau) if loai == "thong bao" else so_do_trong_cau(cau)
        tong += len(so)
        if so and not MAU_NEO_SO_DO.search(cau):
            thieu.append((dong, loai, so, " ".join(cau.split())[:120]))
    return tong, thieu


@ca_tu_kiem
def t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo():
    """Cross-review luot 15 (`bang-do-thieu-neo-va-thieu-kiem-ke`): con so trong van xuoi la PHEP DO tai MOT commit. Khong neo
    thi no troi khi merge master: ti le lease cua D2 giu mau so cu sau merge 20ec8d5 trong khi tu so dung NGAU NHIEN (cung
    sau tep cu). Cau nao co so do thi CHINH cau ay phai co neo: SHA (co ca chu a-f lan chu so) hoac dinh danh ben cua nguon
    ngoai (`run <id>`, `comment <id>`).

    Duong vao, moi duong mot mau tu kiem va mot dot bien rieng: docstring MODULE · docstring HAM/CLASS · CHU THICH · neo o
    CAU KHAC · so tran khong phai ti le (thoi gian, phan tram, so dem) · so thuan bi nham la neo · tep TEST (khong chi san
    pham) · so viet bang CHU dung truoc danh tu thuc the kho (MOI tu-so va MOI danh tu cua mau mot mau tu kiem, sinh tu
    `SO_CHU_LUAT`/`DANH_TU_KHO_LUAT` doc lap voi bieu thuc) · so dung sau dau hieu do (`do`/`đo`) trong THONG BAO `bang(...)` ·
    neo phai co CHU SO (tu hex toan chu khong phai neo) · `;` la ranh gioi CAU, gach dau dong la ranh gioi DOAN. Dang KHONG
    phai so do (dinh danh, ngay, so hieu, ma thoat, mode git, danh so) la danh sach CHO PHEP `TRUOC_KHONG_PHAI_SO_DO`, khong
    phai danh sach don vi doan truoc.

    Gioi han, noi thang: (a) so viet bang CHU ngoai mau tu-so + danh tu kho (vd dem ca, buoc, lop; tu-so khong dau `nam`
    `sau` `bay` `tam` `chin` vi trung tu thuong) ca nay KHONG thay — quy uoc: so do ve KHO viet bang chu so, so dem CAU TRUC
    viet bang chu thi do o ca so huu no (vd `t20zh`); (b) chot do su CO MAT cua neo, khong kiem SHA ton tai (clone nong se
    do oan), cung KHONG kiem so hang, luong tu hay NGUON (ai do) cua cau co neo — neo chi de do lai duoc; (c) mot neo phu moi
    so trong cung cau; (d) trong thong bao `bang(...)` chi so dung NGAY sau `do `/`đo ` moi bi bat, so do viet kieu khac
    (khong dau hieu) thi khong."""
    # (1) Tu kiem bo quet: moi DUONG VAO mot mau phai bi bao; mau co neo hoac toan dang cho phep thi khong.
    mau = (
        ('"""Kho co 6/119 lease."""\n', True),                                      # ti le, docstring MODULE
        ('def f():\n    """Ba ca chay mat 7 giay."""\n', True),                     # docstring HAM, so tran (thoi gian)
        ('class K:\n    """Chiem 13% so PR."""\n', True),                            # docstring CLASS, phan tram
        ('x = 1  # 3 tep .gitattributes duoi ops/reviews\n', True),                 # CHU THICH
        ('"""Do tai 20ec8d5c. Kho co 119 lease."""\n', True),                       # neo o CAU KHAC
        ('"""HEAD 6803012: chay 5 nhanh."""\n', True),                              # so thuan KHONG phai neo
        ('"""Kho co 6/119 lease tai 3569472cb9, run 36518707072 mat 52 phut."""\n', False),
        ('"""Luot 15, LAN THU 4, rc=3, rc=-9, N>0, mode 100644, #674, 01-10-2026, (1), CHAN [8], UTF-8, t20zh."""\n', False),
        # cross-review luot 16: moi nhanh moi cua bo quet mot mau (go nhanh ay thi mau ay lech)
        ('"""Kho co 119 lease (xem effaced)."""\n', True),                     # neo phai co CHU SO
        ('"""Do tai 3569472cb9; kho co 119 lease."""\n', True),                # `;` la ranh gioi CAU
        ('"""Do tai 3569472cb9:\n  · kho co 119 lease\n"""\n', True),          # gach dau dong la ranh gioi DOAN
        ('"""Master co ba tep lease."""\n', True),                             # so do ve KHO viet bang CHU
        ('"""Quet CA hai tep."""\n', False),                                   # `ca hai` la dem cau truc
        ('bang(x, f"loi (do 8/63 lan merge): {y}")\n', True),                  # so do trong THONG BAO
        ('bang(x, f"chuan-bi DO thi fetch-depth 0, rc={y}, 20 o")\n', False),  # so cau truc trong thong bao
        ('bang(x, "loi (đo 8/63 lan merge)")\n', True),                      # dau hieu `đo` (co dau), chuoi THUONG
    ) + tuple((f'"""Kho co {so} tep."""\n', True) for so in SO_CHU_LUAT) \
      + tuple((f'"""Kho co ba {dt}."""\n', True) for dt in DANH_TU_KHO_LUAT)
    bang(len(SO_CHU_LUAT) > 1 and len(DANH_TU_KHO_LUAT) > 1, "ha tang: luat tu-so/danh tu kho rong")
    lech = [(nguon, mong) for nguon, mong in mau if bool(so_do_khong_neo(nguon)[1]) is not mong]
    bang(not lech, f"bo quet so do lech mau tu kiem (nguon, mong bi bao): {lech}")
    # (2) Cay duoi do: CA hai tep; moi tep phai CON so do (ca co MAT phai co DO) va moi so do phai co neo trong cung cau.
    dem, thieu = {}, []
    for tep in (CAY / "ops" / "ci_duong_nhanh.py", CAY / "ops" / "ci_duong_nhanh_test.py"):
        dem[tep.name], th = so_do_khong_neo(tep.read_text(encoding="utf-8"))
        thieu += [(tep.name, *x) for x in th]
    bang(set(dem) == {"ci_duong_nhanh.py", "ci_duong_nhanh_test.py"} and all(dem.values()),
         f"ha tang: phai quet DUNG hai tep va moi tep phai con so do (khong thi ca khong do gi): {dem}")
    bang(not thieu, f"so do trong docstring/chu thich KHONG co neo trong cung cau (se troi khi merge master): {thieu}")


# ---- lop `khang-dinh-dinh-tinh-rong-hon-phep-do` (cross-review luot 16): cau nhac nen CI (GitHub, Actions, actions/checkout,
# ruleset) noi ve mot he thong ma ca offline khong chay duoc, nen chinh cau ay phai mang nhan muc bao dam (KHONG DO DUOC, chua
# tu do, theo tai lieu, khong ngoai suy) hoac neo mot phep do that. Don vi la CAU, nhu t98b.
MAU_NHAC_NEN = re.compile(r"\bGitHub\b|\bActions\b|actions/checkout|\b[Rr]uleset\b")
MAU_NHAN_BAO_DAM = re.compile(r"(?i:không đo được|chưa (?:tự )?đo|theo tài liệu|không ngoại suy)"
                              r"|KHONG DO DUOC|CHUA DO\b|chua tu do|chua do tren|theo tai lieu|khong ngoai suy")


def nhac_nen_khong_nhan(nguon):
    """(so cau nhac nen CI, [(dong, loai, cau)] cua moi cau nhac nen ma KHONG co nhan muc bao dam hay neo trong CHINH cau ay)."""
    tong, thieu = 0, []
    for dong, loai, cau in cau_tai_lieu(nguon):
        if MAU_NHAC_NEN.search(cau):
            tong += 1
            if not (MAU_NHAN_BAO_DAM.search(cau) or MAU_NEO_SO_DO.search(cau)):
                thieu.append((dong, loai, " ".join(cau.split())[:140]))
    return tong, thieu


@ca_tu_kiem
def t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam():
    """Cross-review luot 16 (`khang-dinh-dinh-tinh-rong-hon-phep-do`): docstring D2 khai nhu SU THAT mot dieu CHUA DO ve
    checkout cua runner, trong khi cac cau khac ve GitHub cung tep da mang nhan. Lop nay khong co phep do offline,
    nen chot la NHAN: cau nao nhac nen CI thi CHINH cau ay phai noi muc bao dam (KHONG DO DUOC, chua tu do, theo tai lieu,
    khong ngoai suy) hoac neo phep do that (SHA, run, comment) — o CA hai tep.

    Duong vao, moi duong mot mau tu kiem va mot dot bien rieng: tung nhanh cua `MAU_NHAC_NEN` · nhan o CAU KHAC · docstring HAM · CHU THICH. Doc docstring/chu thich bang CHINH `cau_tai_lieu` cua t98b, nen dot bien
    bo quet chung (chi docstring module, bo chu thich, khong tach cau) phai lam CA HAI ca do.

    Gioi han, noi thang: (a) cau noi ve hanh vi nen CI ma KHONG goi ten nen (vd chi noi `merge ref`, `skipped`, `context`) ca
    nay khong thay — quy uoc: khang dinh ve hanh vi nen thi goi ten nen; (b) chot do su CO MAT cua nhan, khong do khang dinh
    dung hay sai, theo tai lieu GitHub hay khong (khong mang thi KHONG DO DUOC); (c) `github.sha`, `.github/` chu thuong la
    dinh danh, khong tinh la nhac nen."""
    mau = (
        ('"""GitHub khong dung merge ref cho PR xung dot."""\n', True),           # MAU_NHAC_NEN (1)
        ('"""Checkout cua Actions chi co ref cua PR."""\n', True),                 # MAU_NHAC_NEN (2)
        ('x = 1  # actions/checkout lay moi nhanh\n', True),                       # MAU_NHAC_NEN (3), CHU THICH
        ('def f():\n    """Ruleset doi ba check."""\n', True),                     # MAU_NHAC_NEN (4), docstring HAM
        ('"""GitHub lam vay. Dieu nay theo tai lieu."""\n', True),                # nhan o CAU KHAC
        ('"""GitHub khong chay workflow khi PR xung dot (theo tai lieu, chua tu do)."""\n', False),
        ('"""Checkout cua Actions: KHÔNG ĐO ĐƯỢC offline."""\n', False),
        ('"""Do tren GitHub: run 36518707072."""\n', False),                      # neo phep do that
        ('"""Lay `github.sha` tu `.github/workflows/ci.yml`."""\n', False),        # chu thuong: dinh danh
    )
    lech = [(nguon, mong) for nguon, mong in mau if bool(nhac_nen_khong_nhan(nguon)[1]) is not mong]
    bang(not lech, f"bo quet khang dinh nen CI lech mau tu kiem (nguon, mong bi bao): {lech}")
    dem, thieu = {}, []
    for tep in (CAY / "ops" / "ci_duong_nhanh_test.py", CAY / "ops" / "ci_duong_nhanh.py"):
        dem[tep.name], th = nhac_nen_khong_nhan(tep.read_text(encoding="utf-8"))
        thieu += [(tep.name, *x) for x in th]
    bang(set(dem) == {"ci_duong_nhanh.py", "ci_duong_nhanh_test.py"} and all(dem.values()),
         f"ha tang: phai quet DUNG hai tep va moi tep phai con cau nhac nen CI (khong thi ca khong do gi): {dem}")
    bang(not thieu, f"cau nhac nen CI KHONG mang nhan muc bao dam hay neo trong cung cau: {thieu}")


@ca_tu_kiem
def t99_khong_doi_kieu_ngoai_le_thanh_tin_hieu():
    """Bộ phân hạng tin `TinHieuChotCa`; nên KHÔNG có `except` nào bắt ngoại lệ RỘNG mà lại ném/gọi tín hiệu ấy —
    làm vậy thì lỗi vô can của bản đột biến (TypeError...) hoá thành 'giết thật' (đã trả giá ở #355/#359)."""
    cay = ast.parse((HERE / "ci_duong_nhanh_test.py").read_text(encoding="utf-8"))
    xau = []
    for nut in ast.walk(cay):
        if isinstance(nut, ast.ExceptHandler):
            ten = nut.type
            ten_ds = [ten] if not isinstance(ten, ast.Tuple) else list(ten.elts)
            rong = ten is None or any(isinstance(t, ast.Name) and t.id in ("Exception", "BaseException", "AssertionError")
                                      for t in ten_ds)
            dung_tin_hieu = any(
                (isinstance(n, ast.Raise) and n.exc is not None and "TinHieuChotCa" in ast.unparse(n.exc))
                or (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "bang")
                for n in ast.walk(nut))
            if rong and dung_tin_hieu:
                xau.append(nut.lineno)
    bang(not xau, f"except RONG ma ném/goi TinHieuChotCa o dong {xau}")


# ---------------------------------------------------------------- wp1343 (CI-PACKET-LOOP-NHANH r3): manh + gom + packet_loop
PL_PHU_THUOC = (".agents/skills/", ".claude/dev/fixtures/", ".claude/dev/launcher.py", ".claude/dev/packet_loop", ".claude/hooks/session-start.sh", ".claude/settings.json", ".claude/skills/", ".github/workflows/ci.yml", ".gitignore", ".mcp.json", "AGENTS.md", "CLAUDE.md", "CONTEXT.md", "docs/PROTOCOL_DA_PHIEN.md", "docs/adr/", "ops/KE_HOACH_THI_CONG_CLAUDE_CODEX.md", "ops/bien_nhan_v2.py", "ops/land/pr1270-wp1179-provenance/", "ops/lease_publish.py")   # LUAT: tap DO DUOC (cach do: chu thich PHU_THUOC_PACKET_LOOP)
PL_CA_DAI, PL_CA_RE = ("wp1303_target_human_chain", "wp1303_target_supported_pairs"), "kg_t_crlf_ly_do"   # M7: hai ca dai ghim theo TEN

def _pl(bo={}):
    """(bo boc nap tu CAY, mo-dun bo ca THAT cua kho, so ca `main()` goc se chay) — nap mot lan moi tien trinh."""
    if not bo:
        spec = importlib.util.spec_from_file_location("pl_manh_duoi_test", CAY / DUONG_MANH)
        bo["M"] = importlib.util.module_from_spec(spec); spec.loader.exec_module(bo["M"])
        with contextlib.redirect_stdout(io.StringIO()):
            bo["T"] = bo["M"].nap(ROOT_THAT / ".claude/dev"); bo["ten"] = bo["M"].ca_dang_ky(bo["T"])
    return bo["M"], bo["T"], bo["ten"]

@ca
def t100_packet_loop_chay_chi_khi_diff_cham_phu_thuoc():
    f = nap_module().phan_loai_packet_loop
    bang(f("pull_request", {"scripts/tl.py", "ops/land/x.yaml"})[0] == "bo_qua", "PR khong cham tap phu thuoc phai bo_qua")
    for p in PL_PHU_THUOC:
        bang(f("pull_request", {"scripts/tl.py", p + "x" * p.endswith("/")})[0] == "chay", f"PR cham {p!r} phai chay")
    for doi in ({".claude/dev/packet_loop.py"}, {"scripts/tl.py", "ops/land/x.yaml"}, set(), None):   # wp1353 M3: push => chay, moi diff
        kq, ly_do = f("push", doi)
        bang(kq == "chay", f"push nhanh mac dinh diff={doi!r}: phai chay (wp1353 go M2 cua wp1343), duoc {kq!r}")
        bang("push nhanh mac dinh: chay bo ca packet-loop hau merge" in ly_do, f"push diff={doi!r}: ly do phai noi ro hau merge: {ly_do!r}")
    for sk, doi in (("pull_request", None), ("pull_request", set()), ("pull_request", {"scripts/../x"}), ("pull_request", {b"x"}),
                    ("workflow_dispatch", {"scripts/tl.py"}), ("schedule", {"scripts/tl.py"}), ("", {"scripts/tl.py"})):
        bang(f(sk, doi)[0] == "chay", f"su_kien={sk!r} diff={doi!r}: phai chay (fail-closed)")

@ca
def t101_packet_loop_manh_phan_hoach_dung_tap_bat_buoc():
    """N2 + M7: voi moi N duoi day, hop cac manh = (so ca - CA_DAI), khong trung, khong manh rong; nhom carrier o manh dau."""
    M, _T, ten = _pl()
    bat_buoc = [t for t in ten if t not in PL_CA_DAI]
    bang(M.CA_DAI == PL_CA_DAI and len(ten) == len(set(ten)) > 1000, f"CA_DAI phai ghim DUNG hai ten, so ca khong trung: {M.CA_DAI}")
    # wp1554 D2: CUNG luat nen cua `packet_loop_test.main()` (loai `_WP1303_LINUX_CASES`, chua ca hai ten CA_DAI, khi nen != Linux).
    linux = platform.system() == "Linux"   # wp1554 t101
    if linux:
        bang(len(bat_buoc) == len(ten) - 2, f"Linux: hai ten CA_DAI phai CO trong so ca: {M.CA_DAI}")
    else:
        bang(bat_buoc == ten, f"nen {platform.system()!r}: main() loai _WP1303_LINUX_CASES nen so ca KHONG duoc co CA_DAI: {M.CA_DAI}")
    # wp1554 D3: `chia` do tren so ca CO CA_DAI o MOI nen (Windows khong co thi them vao), de chot loai CA_DAI co rang ca o day.
    tong_hop = ten + [t for t in PL_CA_DAI if t not in ten]
    for n in (1, 4, 16):
        manh = M.chia(tong_hop, n)
        bang(len(manh) == n and all(manh) and sorted(t for x in manh for t in x) == sorted(bat_buoc),
             f"N={n}: hop cac manh khac (so ca - CA_DAI), hoac co manh rong")
        bang(n == 1 or [set(x) for x in manh[:2]] == [{t for t in bat_buoc if t.startswith(p)} for p in ("wp1174_", "r813_")], f"N={n}: ho wp1174_* / r813_* phai nam tron manh 0 / 1")
    wf = doc_wf()
    bang(tim_buoc(wf, "gate-packet-loop", "gom manh packet-loop (so TAP ca; wp1343)")["run"].strip() == f"python {DUONG_MANH} --gom manh --n {N_MANH_PACKET_LOOP}"
         and tim_buoc(wf, "gate-packet-loop-manh", "packet-loop selftest")["run"].strip() == f"python {DUONG_MANH}", "lenh manh/gom trong ci.yml lech N hoac lech bo boc")

@ca
def t102_packet_loop_gom_so_tap_ca():
    """N3: gom DO khi manh do, thieu manh, tap ca lech (thieu / trung / CA_DAI lot vao), so manh chay carrier khac MOT, hay job manh bi bo/huy."""
    M, T, ten = _pl()
    def tot():
        return {i: {"manh": i, "n": 4, "rc": 0, "ca": list(x), "carrier": i == 0} for i, x in enumerate(M.chia(ten, 4))}
    bang(M.gom(ten, 4, tot()) == [], f"ban ghi dung phai dat: {M.gom(ten, 4, tot())}")
    for nhan, doi in (("manh do", lambda b: b[1].update(rc=1)), ("thieu manh", lambda b: b.pop(2)), ("tap thieu", lambda b: b[3]["ca"].pop()),
                      ("ca trung", lambda b: b[3]["ca"].append(b[3]["ca"][0])), ("CA_DAI lot vao cong", lambda b: b[2]["ca"].append(PL_CA_DAI[0])),
                      ("khong manh nao chay carrier", lambda b: b[0].update(carrier=False)),
                      ("hai manh chay carrier", lambda b: b[1].update(carrier=True)), ("ban ghi khai sai N", lambda b: b[1].update(n=16))):
        b = tot()
        bang((doi(b), M.gom(ten, 4, b))[1], f"gom phai DO khi {nhan}")
    # wp1554 (review luot 1, F2): `lenh_gom` doi carrier THEO NEN (`sys.platform`); do CA HAI hop dong o moi nen that bang cach dat
    # `sys.platform` trong luc goi. Linux: dung mot manh chay carrier, khong manh nao thi DO. Nen khac: moi manh carrier=False van DAT.
    def gom_cua(nen, carrier_o, quyet="chay", kq="success"):
        tam = Path(tempfile.mkdtemp(prefix="cdn_pl_"))
        try:
            for i, b in tot().items():
                (tam / f"manh-{i}.json").write_text(json.dumps(dict(b, carrier=i in carrier_o)), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(sys, "platform", nen):
                return M.lenh_gom(T, tam, 4, {"PACKET_LOOP": quyet, "KQ_MANH": kq})
        finally:
            shutil.rmtree(tam, ignore_errors=True)
    for quyet, kq, mong in (("chay", "success", 0), ("", "success", 0), ("chay", "skipped", 1), ("chay", "failure", 1),
                            ("bo_qua", "skipped", 0), ("bo_qua", "success", 1)):
        rc = gom_cua("linux", {0}, quyet, kq)
        bang(rc == mong, f"lenh_gom (linux) packet_loop={quyet!r}, job manh={kq!r}: rc {rc} != {mong}")
    bang(gom_cua("linux", set()) == 1, "lenh_gom (linux): khong manh nao chay carrier phai DO")
    bang(gom_cua("win32", set()) == 0, "lenh_gom (win32): carrier chi chay tren Linux, moi manh carrier=False phai DAT")

@ca
def t103_packet_loop_bo_boc_giu_chot_main_goc():
    """M6 tren `main()` THAT theo hop dong CUA NEN (wp1554 D4): carrier khong DO gia, khong im lang tat; `missing` tinh tren toan
    bo so ca; ca vang => DO. Ngoai Linux `main()` that KHONG goi carrier, nen hai dot bien `pl_carrier_*` chi giet duoc tren Linux:
    gioi han nen da khai trong dac ta wp1554-r3 (muc A9), do bo boc tren Windows la packet ke nhiem."""
    M, T, _ten = _pl()
    def chay(manh, bo=None):
        ra = io.StringIO()
        with contextlib.redirect_stdout(ra), mock.patch.object(T, "CASES", [x for x in T.CASES if x[0] != bo]):
            return M.chay(T, manh), ra.getvalue()
    linux = platform.system() == "Linux"   # wp1554 t103: CUNG luat nen cua `packet_loop_test.main()`
    if linux:
        (rc, da, carrier, _), log = chay([PL_CA_RE])
        bang(rc == 0 and da == [PL_CA_RE] and not carrier and "KHÔNG chạy ở mảnh này" in log and "TỔNG: ĐẠT" in log,
             f"manh khong co wp1174 phai XANH va NOI RO khong chay carrier: rc={rc} {log[-300:]!r}")
        (rc, _, carrier, _), log = chay(["wp1174_status_closed"])
        bang(rc == 1 and not carrier and "bị XẺ" in log and "required outcomes incomplete" not in log,
             f"nhom carrier bi xe phai DO o carrier (khong im lang tat), con phan `required` cua manh van dat: rc={rc} {log[-300:]!r}")
        thieu = "wp1174_source_backup"
    else:
        (rc, da, carrier, _), log = chay([PL_CA_RE])
        bang(rc == 0 and da == [PL_CA_RE] and not carrier and "WP1174_PLATFORM_REPORT_V1" in log and "WP1174 carrier" not in log
             and "TỔNG: ĐẠT" in log, f"nen {platform.system()!r}: main() that KHONG goi carrier, phai in bao cao nen va XANH: rc={rc} {log[-300:]!r}")
        thieu = sorted(T.WP1174_BOTH)[0]
    (rc, _, _, _), log = chay([PL_CA_RE], bo=thieu)
    bang(rc == 1 and "WP1174 required IDs missing/duplicate" in log, f"chot missing phai tinh tren TOAN BO so ca ({thieu}): rc={rc}")
    bang(chay([PL_CA_RE, "pl_khong_co_ca_nay"])[0][0] == 1, "ca cua manh khong chay (vd CA_DAI vang o workflow dem) phai DO")

# ---------------------------------------------------------------- chạy ca và đột biến
# ---------------------------------------------------------------- wp1448 (QUAN-SAT-G5): hai dong bong
P1_GIA = "d" * 40   # cha THU NHAT gia cua merge ref gia
TEP_BAO_DONG_CHUAN = "ops/specs/wp1448-r2/do/BAO_DONG.json"   # LUAT cua bo test: noi ghi van tay luc dung bao dong
TEP_THU_THAP = "ops/specs/wp1448-r2/do/thu_thap.py"
KHOA_OUTPUT = ("che_do", "goc", "dau", "hop", "packet_loop", "launcher", "nghi")   # LUAT: dung bay khoa job khac doc, dung thu tu nay


def chay_gia_bong(cha=None, to_tien=0, dong_gop=(0, b""), ls_tree=(0, b""), log=None, **kw):
    """Do gia cho MA BONG: `rev-list --parents` (mac dinh: hai cha P1_GIA + GOC_B), `merge-base --is-ancestor`, diff
    cha mot -> cay/merge ref va `ls-tree`; moi lenh khac giao `chay_gia`. `log` ghi argv cua CA hai lop."""
    trong = chay_gia(log=log, **kw)

    def chay(argv, **k2):
        a = bo_attr_source(argv)
        rieng = None
        if a[:3] == ["git", "rev-list", "--parents"]:
            rieng = cha if cha is not None else (0, f"{HOP_GIA} {P1_GIA} {GOC_B}\n".encode())
        elif a[:3] == ["git", "merge-base", "--is-ancestor"]:
            rieng = to_tien if isinstance(to_tien, BaseException) else (to_tien, b"")
        elif a[:2] == ["git", "ls-tree"]:
            rieng = ls_tree
        elif a[:4] == ["git", "diff", "--no-renames", "--name-only"] and a[-2] == P1_GIA:
            rieng = dong_gop
        elif a[:3] == ["git", "diff", "--raw"] and a[-2] == P1_GIA:   # review F3: `--raw` cua ngu canh moi CUNG nguon voi diff ten
            if log is not None:
                log.append(list(argv))
            return _raw_tu_ten(_tra_gia(dong_gop))
        if rieng is None:
            return trong(argv, **k2)
        if log is not None:
            log.append(list(argv))
        return _tra_gia(rieng)
    return chay


def tach_bong(log):
    """{ten dong: {khoa: gia tri}} cua hai dong bong trong stdout; moi dong phai co DUNG MOT lan."""
    kq = {}
    for dong in log.splitlines():
        for ten in ("BONG_CONG_CU", "BONG_PHAN_LOAI"):
            if dong.startswith(ten + ": "):
                bang(ten not in kq, f"dong {ten} in hai lan: {log!r}")
                tp = dong[len(ten) + 2:].split(" ")
                kq[ten] = dict(x.split("=", 1) for x in tp if "=" in x)
                if ten == "BONG_CONG_CU":
                    kq[ten]["quyet_dinh"] = tp[0]
    bang(set(kq) == {"BONG_CONG_CU", "BONG_PHAN_LOAI"}, f"stdout phai co du hai dong bong, thay {sorted(kq)}: {log!r}")
    return kq


def main_bong(m, env, chay, kho=None, co_output=True):
    """(rc, byte cua GITHUB_OUTPUT | None, stdout, hai dong bong da tach) cua MOT lan goi `main` that."""
    tam = Path(tempfile.mkdtemp(prefix="cdn_bong_"))
    try:
        ra = tam / "out.txt"
        if co_output:
            env = dict(env, GITHUB_OUTPUT=str(ra))
        bo_dem = io.StringIO()
        rc = m.main([], env, chay, kho or ROOT_THAT, bo_dem)
        return rc, (ra.read_bytes() if ra.exists() else None), bo_dem.getvalue(), tach_bong(bo_dem.getvalue())
    finally:
        shutil.rmtree(tam, ignore_errors=True)


def output_mong(che_do, pl, cap=None, la=None, nghi=None):
    """`nghi` mac dinh theo `pl`: PR do duoc (`bo_qua`) va diff khong cham nhom nao => moi nhom nghi; con lai rong."""
    nghi = (NGHI_CHAM_HO_SO if pl == "bo_qua" else "") if nghi is None else nghi
    goc, dau, hop = cap or ("", "", "")
    return f"che_do={che_do}\ngoc={goc}\ndau={dau}\nhop={hop}\npacket_loop={pl}\nlauncher={la or pl}\nnghi={nghi}\n".encode()


@ca
def t110_dong_bong_khong_bao_gio_vao_output():
    """wp1448: `GITHUB_OUTPUT` giu NGUYEN tung byte (dung bay khoa job khac doc), hai dong bong chi ra stdout. Luoi su kien x
    loai diff: pull_request / push / workflow_dispatch / su kien la, toan ho so, ngoai allowlist, diff khong do duoc, diff rong."""
    m = nap_module()
    cap_pr, cap_push = (P1_GIA, GOC_B, HOP_GIA), (GOC_A, HOP_GIA, HOP_GIA)
    ho_so, ma, tai_lieu = nul("ops/land/x.yaml"), nul("scripts/tl.py"), nul("docs/a.md")
    push = lambda **kw: env_pr("push", dau="", **kw)
    luoi = {
        "pr_ho_so": (env_pr(), chay_gia_bong(out=ho_so), output_mong("duong_nhanh", "bo_qua", cap_pr)),
        "pr_ma": (env_pr(), chay_gia_bong(out=ma, dong_gop=ma), output_mong("day_du", "bo_qua", nghi=NGHI_CHAM_SCRIPTS)),
        "pr_tai_lieu_bo_moi": (env_pr(), chay_gia_bong(out=tai_lieu, dong_gop=tai_lieu), output_mong("day_du", "bo_qua", nghi=NGHI_CHAM_DOCS)),
        "pr_cham_packet_loop": (env_pr(), chay_gia_bong(out=nul("CLAUDE.md"), dong_gop=nul("CLAUDE.md")), output_mong("day_du", "chay", la="bo_qua", nghi=NGHI_CHAM_DOCS)),
        "pr_khong_do_duoc": (env_pr(), chay_gia_bong(out=ho_so, rc=128), output_mong("day_du", "chay")),
        "pr_git_nem": (env_pr(), chay_gia_bong(out=ho_so, nem=SuDoGia("git no")), output_mong("day_du", "chay")),
        "pr_diff_rong": (env_pr(), chay_gia_bong(out=b""), output_mong("duong_nhanh", "chay", cap_pr)),
        "pr_thieu_sha": (env_pr(goc=""), chay_gia_bong(out=ho_so), output_mong("day_du", "chay")),
        "pr_goc_cu_ho_so": (env_pr(), chay_gia_bong(out=ho_so, merge_ref=nul("ops/land/x.yaml", "scripts/y.py"), dong_gop=ho_so),
                            output_mong("duong_nhanh", "bo_qua", cap_pr)),
        "push_ho_so": (push(), chay_gia_bong(out=ho_so, merge_ref=ho_so), output_mong("duong_nhanh", "chay", cap_push, "bo_qua")),
        "push_ma": (push(), chay_gia_bong(out=ma, merge_ref=ma), output_mong("day_du", "chay", la="bo_qua")),
        "push_khong_do_duoc": (push(goc="0" * 40), chay_gia_bong(out=ho_so), output_mong("day_du", "chay", la="bo_qua")),
        "dispatch_day_du": (env_pr("workflow_dispatch", CI_DUONG_NHANH_CHE_DO_VAO="day_du"), chay_gia_bong(out=ho_so),
                            output_mong("day_du", "chay")),
        "dispatch_tu_dong_ho_so": (env_pr("workflow_dispatch", dau="", CI_DUONG_NHANH_NHANH_MAC_DINH="master"),
                                   chay_gia_bong(out=ho_so, merge_ref=ho_so), output_mong("duong_nhanh", "chay", cap_push)),
        "su_kien_la": (env_pr("schedule"), chay_gia_bong(out=ho_so), output_mong("day_du", "chay")),
    }
    bang(len(luoi) >= 12 and {e[0]["CI_DUONG_NHANH_SU_KIEN"] for e in luoi.values()} >= {"pull_request", "push", "workflow_dispatch"},
         "luoi phai co it nhat 12 o va phu ca ba su kien duoc phan loai")
    for ten, (env, chay, mong) in luoi.items():
        env = dict(env, GITHUB_RUN_ID="4412", GITHUB_RUN_ATTEMPT="3")
        rc, out, log, bong = main_bong(m, env, chay)
        bang(rc == 0, f"{ten}: main phai thoat 0, duoc {rc}")
        bang(out == mong, f"{ten}: GITHUB_OUTPUT phai dung tung byte {mong!r}, duoc {out!r}")
        bang(b"BONG" not in out and [x.split(b"=")[0].decode() for x in out.splitlines()] == list(KHOA_OUTPUT),
             f"{ten}: GITHUB_OUTPUT chi duoc mang bay khoa {KHOA_OUTPUT}: {out!r}")
        bang(bong["BONG_CONG_CU"]["quyet_dinh"] in ("chay", "bo_qua", "khong_do_duoc") and bong["BONG_CONG_CU"].get("run") == "4412/3",
             f"{ten}: dong BONG_CONG_CU phai mang quyet dinh ba trang thai va danh tinh luot: {bong['BONG_CONG_CU']}")
        cu_mong = "day_du" if ten == "pr_goc_cu_ho_so" else mong.split(b"\n")[0].split(b"=")[1].decode()   # goc cu: luat cu khac luat dang chay
        bang(bong["BONG_PHAN_LOAI"].get("cu") == cu_mong, f"{ten}: `cu` cua BONG_PHAN_LOAI phai la {cu_mong}: {bong['BONG_PHAN_LOAI']}")
        # khong co GITHUB_OUTPUT: van hai dong bong, khong tep nao duoc tao
        rc2, out2, _log2, _b2 = main_bong(m, env, chay, co_output=False)
        bang(rc2 == 0 and out2 is None, f"{ten}: khong co GITHUB_OUTPUT thi khong duoc tao tep nao (rc={rc2}, {out2!r})")
    bang(main_bong(m, env_pr(), chay_gia_bong(out=tai_lieu, dong_gop=tai_lieu, ls_tree=SuDoGia("x")))[3]["BONG_CONG_CU"]["duong_dan"]
         == "bo_qua", "doi chung: o `pr_tai_lieu_bo_moi` phai di toi nhanh bo moi (khong thi luoi khong do nhanh ay)")


def _cong_cu_gia(m, duong, che_do="day_du", su_kien="pull_request", doi="nhu_dong_gop", **kw):
    """`bong_cong_cu` tren do gia: diff cua bo phan loai va dong gop merge deu la `duong` (tru khi `doi` ghi de)."""
    env = env_pr(su_kien)
    doi = set(duong) if doi == "nhu_dong_gop" else doi
    kw.setdefault("ls_tree", (0, b"100644 blob " + b"1" * 40 + b"\tops/a.py\0"))
    kw.setdefault("dong_gop", nul(*duong))
    return m.bong_cong_cu(su_kien, che_do, doi, env, chay_gia_bong(**kw), _cay_van_tay_gia(m))


_CAY_VAN_TAY: dict = {}


def _cay_van_tay_gia(m):
    """Thu muc tam mang `BAO_DONG.json` KHOP dau van tay cua `ls_tree` gia mac dinh (dung chung trong mot tien trinh)."""
    if "kho" not in _CAY_VAN_TAY:
        kho = Path(tempfile.mkdtemp(prefix="cdn_vt_"))
        vt, ly = m.van_tay_bao_dong(HOP_GIA, chay_gia_bong(ls_tree=(0, b"100644 blob " + b"1" * 40 + b"\tops/a.py\0")), kho)
        if vt is None:
            raise RuntimeError(f"ha tang: khong tinh duoc van tay gia: {ly}")
        (kho / TEP_BAO_DONG_CHUAN).parent.mkdir(parents=True)
        (kho / TEP_BAO_DONG_CHUAN).write_text(json.dumps({"phien_ban": 1, "van_tay": vt}), encoding="utf-8")
        _CAY_VAN_TAY["kho"] = kho
    return _CAY_VAN_TAY["kho"]


THANH_PHAN_BAO_DONG = {   # LUAT (dac ta wp1448, muc bong tap phu thuoc): duong dan -> the thanh phan; "" = NGOAI bao dong
    "ops/cong_cu.yaml": "ops", "ops/moi/x.txt": "ops", "ops/cong_cu_test.py": "ops",
    ".claude/dev/fixtures/a.json": "claude_dev", ".claude/dev/launcher.py": "claude_dev",
    "scripts/tl.py": "scripts_ten", "scripts/moi.py": "scripts_ten",
    ".github/workflows/x.yml": "github", ".github/CODEOWNERS": "github",
    "pyproject.toml": "cau_hinh_goc", "setup.cfg": "cau_hinh_goc", "requirements.txt": "cau_hinh_goc",
    "requirements-dev.txt": "cau_hinh_goc", ".gitattributes": "cau_hinh_goc", ".gitignore": "cau_hinh_goc",
    "docs/x.py": "git_quet_py", "ops/specs/a/b.PY": "git_quet_py", "ops/land/c.pyw": "git_quet_py", "scripts/con/d.py": "git_quet_py",
    "docs/a.md": "", "data/d.txt": "", "ops/land/x.yaml": "", "ops/specs/a/SPEC.md": "", "references/x.json": "",
    "scripts/tl.sh": "", "docs/pyproject.toml": "", ".claude/hooks/h.sh": "", ".claude/skills/a/SKILL.md": "", "CLAUDE.md": "",
    "opsx/a.txt": "", "requirements.md": "", "x.pyc": "",
}


@ca
def t111_bong_cong_cu_hai_chieu_va_ba_trang_thai():
    """wp1448: `bo_qua` (bo MOI) CHI khi moi dieu kien dat; tung dieu kien sai => `chay`; khong do duoc => `khong_do_duoc`.
    Tung thanh phan cua bao dong bao thu mang THE rieng."""
    m = nap_module()
    sai = {d: m.thanh_phan_bao_dong(d) for d, the in THANH_PHAN_BAO_DONG.items() if m.thanh_phan_bao_dong(d) != the}
    bang(not sai, f"thanh phan bao dong lech luat (duong dan: the thay): {sai}")
    bang(_cong_cu_gia(m, ["docs/a.md", "data/d.txt"]) == ("bo_qua", "ngoai_bao_dong", "bo_qua", "khop"),
         f"diff ngoai bao dong va ngoai allowlist, van tay khop: phai bo_qua, duoc {_cong_cu_gia(m, ['docs/a.md', 'data/d.txt'])}")
    for duong, the in THANH_PHAN_BAO_DONG.items():
        kq = _cong_cu_gia(m, ["docs/a.md", duong])
        if the:
            bang(kq == ("chay", f"cham_bao_dong:{the}=1", "chay", "-"), f"{duong!r} thuoc bao dong ({the}): phai chay, duoc {kq}")
        else:
            bang(kq[0] == "bo_qua", f"{duong!r} ngoai bao dong: phai bo_qua, duoc {kq}")
    cac = {
        "push": (dict(su_kien="push"), ("chay", "push")),
        "dispatch": (dict(su_kien="workflow_dispatch"), ("chay", "su_kien_khong_phai_pull_request")),
        "che do duong_nhanh (nhan bo san co, khong phai bo moi)": (dict(che_do="duong_nhanh"), ("chay", "che_do_dang_chay_khong_phai_day_du")),
        "che do la": (dict(che_do=""), ("chay", "che_do_dang_chay_khong_phai_day_du")),
        "diff khong do duoc": (dict(doi=None), ("khong_do_duoc", "diff_khong_do_duoc")),
        "diff rong": (dict(doi=set()), ("chay", "diff_rong")),
        "merge ref mot cha": (dict(cha=(0, f"{HOP_GIA} {P1_GIA}\n".encode())), ("khong_do_duoc", "ngu_canh_merge:so_cha_1")),
        "dong gop nem": (dict(dong_gop=SuDoGia("x")), ("khong_do_duoc", "dong_gop_merge_khong_do_duoc")),
        "dong gop rc": (dict(dong_gop=(128, b"")), ("khong_do_duoc", "dong_gop_merge_khong_do_duoc")),
        "van tay lech": (dict(ls_tree=(0, b"100644 blob " + b"2" * 40 + b"\tops/a.py\0")), ("chay", "van_tay_lech", "bo_qua", "lech")),
        "van tay them tep": (dict(ls_tree=(0, b"100644 blob " + b"1" * 40 + b"\tops/a.py\0100644 blob " + b"1" * 40 + b"\tops/b.py\0")),
                             ("chay", "van_tay_lech", "bo_qua", "lech")),
        "ls-tree nem": (dict(ls_tree=SuDoGia("x")), ("khong_do_duoc", "van_tay:ls_tree_nem_SuDoGia", "bo_qua", "khong_do_duoc")),
        "ls-tree rc": (dict(ls_tree=(128, b"")), ("khong_do_duoc",)),
        "ls-tree rc khac 0 ma dau ra day du": (dict(ls_tree=(128, b"100644 blob " + b"1" * 40 + b"\tops/a.py\0")), ("khong_do_duoc",)),
        "ls-tree cut": (dict(ls_tree=(0, b"100644 blob " + b"1" * 40 + b"\tops/a.py")), ("khong_do_duoc",)),
        "ls-tree la": (dict(ls_tree=(0, b"rac\0")), ("khong_do_duoc", "van_tay:ls_tree_ban_ghi_la", "bo_qua", "khong_do_duoc")),
    }
    for ten, (kw, mong) in cac.items():
        try:
            kq = _cong_cu_gia(m, ["docs/a.md"], **kw)
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: git nem ma bong_cong_cu KHONG bat: {e}") from e
        bang(kq[:len(mong)] == mong, f"{ten}: mong {mong}, duoc {kq}")
    # dong gop merge CHI ho so (goc cu: nhanh dich them tep ngoai allowlist) va duong dan la => chay, khong bao gio bo_qua
    kq = m.bong_cong_cu("pull_request", "day_du", {"ops/land/x.yaml", "docs/khac.md"}, env_pr(),
                        chay_gia_bong(dong_gop=nul("ops/land/x.yaml")), _cay_van_tay_gia(m))
    bang(kq[:2] == ("chay", "dong_gop_merge_chi_ho_so"), f"dong gop merge chi ho so: phai chay, duoc {kq}")
    for la in ("docs/a\tb.md", "docs/../x.md", "docs//x.md", "/docs/x.md", "docs\\x.md"):
        kq = _cong_cu_gia(m, ["docs/a.md", la])
        bang(kq[:2] == ("chay", "duong_dan_la"), f"duong dan la {la!r}: phai chay, duoc {kq}")
    # tep van tay vang / hong / sai dang => khong_do_duoc (khong bao gio bo_qua)
    tam = Path(tempfile.mkdtemp(prefix="cdn_vt2_"))
    try:
        for ten, nd in (("vang", None), ("khong phai JSON", "{"), ("thieu khoa", "{}"), ("van tay la", '{"van_tay": "abc"}'),
                        ("van tay khong phai chuoi", '{"van_tay": 5}')):
            tep = tam / TEP_BAO_DONG_CHUAN
            tep.parent.mkdir(parents=True, exist_ok=True)
            if nd is None:
                tep.unlink(missing_ok=True)
            else:
                tep.write_text(nd, encoding="utf-8")
            kq = m.bong_cong_cu("pull_request", "day_du", {"docs/a.md"}, env_pr(), chay_gia_bong(dong_gop=nul("docs/a.md")), tam)
            bang(kq[0] == "khong_do_duoc" and kq[2:] == ("bo_qua", "khong_do_duoc"), f"tep van tay {ten}: mong khong_do_duoc, duoc {kq}")
    finally:
        shutil.rmtree(tam, ignore_errors=True)


NEN_BONG = {"README.md": "x\n", "ops/cong_cu_test.py": "# ca\n", "ops/cong_cu.yaml": "a: 1\n", ".claude/dev/launcher.py": "print(1)\n",
            ".claude/hooks/h.sh": "echo 1\n", "scripts/tl.py": "print(1)\n", ".github/workflows/ci.yml": "name: x\n",
            "pyproject.toml": "[x]\n", "docs/a.md": "a\n", "data/d.txt": "1\n", "ops/land/x.yaml": "a: 1\n"}


def _ghi_van_tay(m, kho):
    """DUNG (lai) bao dong tren HEAD cua kho that: ghi `BAO_DONG.json` bang CHINH ham duoi do roi commit. Tra commit moi."""
    vt, ly = m.van_tay_bao_dong("HEAD", chay_that, kho)
    if vt is None:
        raise RuntimeError(f"ha tang: khong tinh duoc van tay tren kho that: {ly}")
    viet(kho, TEP_BAO_DONG_CHUAN, json.dumps({"phien_ban": 1, "van_tay": vt}) + "\n")
    git(kho, "add", "-A")
    git(kho, "commit", "-q", "-m", "dung bao dong")
    return git(kho, "rev-parse", "HEAD").stdout.decode().strip()


def _nhanh(kho, ten, tu, sua):
    """Nhanh `ten` re tu `tu`, ap `sua(kho)` roi commit moi thay doi. Tra commit dau nhanh."""
    git(kho, "checkout", "-q", "-B", ten, tu)
    sua(kho)
    git(kho, "add", "-A")
    git(kho, "commit", "-q", "--allow-empty", "-m", ten)
    return git(kho, "rev-parse", "HEAD").stdout.decode().strip()


def _bong_that(m, kho, goc, dau, hop, su_kien="pull_request"):
    """Hai dong bong + che_do cua `main` THAT tren kho that, cay lam viec = merge ref (nhu buoc phan loai tren CI)."""
    git(kho, "checkout", "-q", "--detach", hop)
    env = env_pr(su_kien, goc=goc, dau=dau if su_kien == "pull_request" else "", CI_DUONG_NHANH_MERGE=hop)
    rc, out, _log, bong = main_bong(m, env, chay_that, kho)
    bang(rc == 0 and out is not None, f"main tren kho that phai thoat 0 va ghi output (rc={rc})")
    return out.split(b"\n")[0].decode().split("=")[1], bong["BONG_CONG_CU"], bong["BONG_PHAN_LOAI"]


def _sua(tep):
    return lambda kho: [viet(kho, d, nd) for d, nd in tep.items()]


@contextlib.contextmanager
def kho_bong(m):
    """Kho that: `main` = nen `NEN_BONG` + bao dong DA DUNG (van tay ghi tren chinh commit ay). Tra (kho, commit nen)."""
    with kho_that(nen=NEN_BONG) as (kho, _goc, _dau):
        git(kho, "checkout", "-q", "main")
        yield kho, _ghi_van_tay(m, kho)


@ca
def t112_bong_cong_cu_ca_doi_khang_tren_kho_that():
    """wp1448 (dieu kien (3) cua PR3 trong ke hoach nguon): moi KIEU muc cua diff trong bao dong => `chay`; diff CHI ho so => khong
    phai bo moi; goc cu => `chay`; diff ngoai bao dong va ngoai allowlist => `bo_qua`, va luot push cua chinh merge ay la `day_du`."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        def pr(ten, sua, goc_su_kien=nen, dich=nen):
            dau = _nhanh(kho, ten, nen, sua)
            hop = merge_ref_that(kho, dich, dau)
            return (hop,) + _bong_that(m, kho, goc_su_kien, dau, hop)

        hop, che_do, cc, _pl = pr("duong", _sua({"docs/a.md": "b\n", "data/d.txt": "2\n"}))
        bang((che_do, cc["quyet_dinh"], cc["ly_do"], cc["duong_dan"], cc["van_tay"]) == ("day_du", "bo_qua", "ngoai_bao_dong", "bo_qua", "khop"),
             f"diff ngoai bao dong + ngoai allowlist, van tay khop: phai bo_qua (bo MOI), duoc {che_do} {cc}")
        che_do_push, cc_push, _ = _bong_that(m, kho, nen, hop, hop, su_kien="push")
        bang((che_do_push, cc_push["quyet_dinh"], cc_push["ly_do"]) == ("day_du", "chay", "push"),
             f"luot push cua merge mang bong bo_qua phai la day_du va bong `chay`: {che_do_push} {cc_push}")

        def doi_mode(kho):
            os.chmod(kho / ".github" / "workflows" / "ci.yml", 0o755)

        def lien_ket(kho):
            _symlink(kho / "ops" / "lk", "../docs/a.md")

        doi_khang = {
            "tep moi trong ops": (_sua({"ops/moi.yaml": "a: 1\n", "docs/a.md": "b\n"}), "ops=1"),
            "tep moi .py ngoai moi thu muc bao dong": (_sua({"docs/moi.py": "print(1)\n"}), "git_quet_py=1"),
            "doi ten ra khoi bao dong": (lambda kho: git(kho, "mv", ".claude/dev/launcher.py", "docs/launcher.txt"), "claude_dev=1"),
            "xoa tep trong bao dong": (lambda kho: git(kho, "rm", "-q", "ops/cong_cu.yaml"), "ops=1"),
            "sua cau hinh goc": (_sua({"pyproject.toml": "[y]\n", "docs/a.md": "b\n"}), "cau_hinh_goc=1"),
            "sua scripts": (_sua({"scripts/tl.py": "print(2)\n"}), "scripts_ten=1"),
        }
        if os.name != "nt":   # mode thuc thi va symlink: nen nay khong dung duoc tren Windows khong dac quyen
            doi_khang.update({"doi mode tep trong bao dong": (doi_mode, "github=1"), "symlink moi trong ops": (lien_ket, "ops=1")})
        for i, (ten, (sua, the)) in enumerate(doi_khang.items()):
            _hop, che_do, cc, _pl = pr(f"dk{i}", sua)
            bang(che_do == "day_du" and cc["quyet_dinh"] == "chay" and cc["ly_do"] == "cham_bao_dong:" + the,
                 f"{ten}: phai chay vi cham_bao_dong:{the}, duoc {che_do} {cc}")
        if os.name != "nt":   # ten tep co ky tu dieu khien: nen nay khong tao duoc tren Windows
            _hop, che_do, cc, _pl = pr("la", lambda kho: viet(kho, "docs/a\tb.md", "x\n"))
            bang(che_do == "day_du" and (cc["quyet_dinh"], cc["ly_do"]) == ("chay", "duong_dan_la"),
                 f"duong dan co ky tu la: phai chay, duoc {che_do} {cc}")
        _hop, che_do, cc, _pl = pr("hoso", _sua({"ops/land/y.yaml": "a: 2\n"}))
        bang(che_do == "duong_nhanh" and (cc["quyet_dinh"], cc["ly_do"]) == ("chay", "che_do_dang_chay_khong_phai_day_du"),
             f"diff CHI ho so: duong_nhanh (nhan bo san co), bong KHONG duoc la bo moi: {che_do} {cc}")
        # goc cu: tep rieng cua nhanh dich KHONG con tinh cho PR
        tien = _nhanh(kho, "main", nen, _sua({"ops/them.yaml": "a: 1\n"}))
        _hop, che_do, cc, _pl = pr("goccu", _sua({"docs/a.md": "c\n"}), goc_su_kien=nen, dich=tien)
        bang(che_do == "day_du" and (cc["quyet_dinh"], cc["ly_do"], cc["duong_dan"]) == ("chay", "van_tay_lech", "bo_qua") and cc["van_tay"] == "lech",
             f"goc cu: tep rieng cua nhanh dich khong tinh vao duong dan, chi lam van tay lech; duoc {che_do} {cc}")
        # hai ben cung them MOT tep giong het: diff ba cham co no, dong gop merge khong co no => van phai xet ca `doi`
        _hop, che_do, cc, _pl = pr("chung1", _sua({"docs/a.md": "d\n", "ops/them.yaml": "a: 1\n"}), goc_su_kien=nen, dich=tien)
        bang(che_do == "day_du" and cc["quyet_dinh"] == "chay" and cc["ly_do"] == "cham_bao_dong:ops=1" and cc["van_tay"] == "-",
             f"hai ben cung them tep trong bao dong: phai chay, duoc {che_do} {cc}")
        tien2 = _nhanh(kho, "main", nen, _sua({"docs/khac.md": "k\n"}))
        _hop, che_do, cc, _pl = pr("chung2", _sua({"ops/land/z.yaml": "a: 3\n", "docs/khac.md": "k\n"}), goc_su_kien=nen, dich=tien2)
        bang(che_do == "day_du" and (cc["quyet_dinh"], cc["ly_do"]) == ("chay", "dong_gop_merge_chi_ho_so"),
             f"hai ben cung them tep ngoai bao dong, dong gop merge chi ho so: phai chay, duoc {che_do} {cc}")


@ca
def t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay():
    """wp1448 (ca HAI THAY DOI LIEN TIEP cua dac ta): lan mot sua `.claude/dev/launcher.py` cho no doc mot tep du lieu ngoai bao
    dong; lan hai CHI sua tep du lieu ay => van `chay` vi dau van tay lech. Dung lai bao dong thi `bo_qua` tro lai."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        dau1 = _nhanh(kho, "pr1", nen, _sua({".claude/dev/launcher.py": "print(open('data/d.txt').read())\n"}))
        hop1 = merge_ref_that(kho, nen, dau1)
        _cd, cc1, _pl = _bong_that(m, kho, nen, dau1, hop1)
        bang((cc1["quyet_dinh"], cc1["ly_do"]) == ("chay", "cham_bao_dong:claude_dev=1"), f"lan mot (sua bo doc): phai chay, duoc {cc1}")
        git(kho, "branch", "-f", "main", hop1)
        dau2 = _nhanh(kho, "pr2", hop1, _sua({"data/d.txt": "2\n"}))
        hop2 = merge_ref_that(kho, hop1, dau2)
        _cd, cc2, _pl = _bong_that(m, kho, hop1, dau2, hop2)
        bang((cc2["quyet_dinh"], cc2["ly_do"], cc2["duong_dan"], cc2["van_tay"]) == ("chay", "van_tay_lech", "bo_qua", "lech"),
             f"lan hai (chi sua tep du lieu): theo duong dan la bo_qua nhung van tay LECH => phai chay, duoc {cc2}")
        git(kho, "checkout", "-q", "-B", "main", hop1)
        dung_lai = _ghi_van_tay(m, kho)
        dau3 = _nhanh(kho, "pr3", dung_lai, _sua({"data/d.txt": "3\n"}))
        hop3 = merge_ref_that(kho, dung_lai, dau3)
        _cd, cc3, _pl = _bong_that(m, kho, dung_lai, dau3, hop3)
        bang((cc3["quyet_dinh"], cc3["van_tay"]) == ("bo_qua", "khop"), f"sau khi DUNG LAI bao dong: phai bo_qua, duoc {cc3}")
        # thanh vien cua van tay: them tep duoi `.claude/hooks/`, them TEN duoi `scripts/` (khong phai .py), sua noi dung duoi ops/
        goc_vt = m.van_tay_bao_dong(dung_lai, chay_that, kho)[0]
        for ten, sua, doi in (("them hook", _sua({".claude/hooks/moi.sh": "echo 2\n"}), True),
                              ("them ten duoi scripts", _sua({"scripts/moi.sh": "echo 2\n"}), True),
                              ("sua noi dung duoi ops", _sua({"ops/cong_cu.yaml": "a: 2\n"}), True),
                              ("sua noi dung scripts (chi TEN duoc bam)", _sua({"scripts/tl.py": "print(3)\n"}), False),
                              ("sua ho so duoi ops/land", _sua({"ops/land/x.yaml": "a: 9\n"}), False),
                              ("sua tai lieu", _sua({"docs/a.md": "z\n"}), False)):
            c = _nhanh(kho, "vt", dung_lai, sua)
            vt = m.van_tay_bao_dong(c, chay_that, kho)[0]
            bang(vt is not None and (vt != goc_vt) == doi, f"van tay sau khi {ten}: mong {'DOI' if doi else 'GIU'}, duoc {vt} so voi {goc_vt}")


@ca
def t114_bong_phan_loai_ngu_canh_moi():
    """wp1448: `moi` chi dung cha thu nhat cua merge ref khi merge ref co DUNG hai cha, cha hai = dau va goc su kien la to tien cua
    cha mot; sai mot dieu kien hay git loi => `khong_do_duoc`. Ca duong cua PR4: nhanh dich chi them tep ma khong lien quan sau
    base.sha, PR chi ho so => cu `day_du`, moi `duong_nhanh`."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        dau = _nhanh(kho, "pr", nen, _sua({"ops/land/y.yaml": "a: 2\n"}))
        tien = _nhanh(kho, "main", nen, _sua({"scripts/y.py": "print(1)\n"}))
        hop = merge_ref_that(kho, tien, dau)
        che_do, _cc, pl = _bong_that(m, kho, nen, dau, hop)
        bang(che_do == "duong_nhanh" and (pl["cu"], pl["moi"], pl["kiem_moi"]) == ("day_du", "duong_nhanh", "dat")
             and (pl["goc_su_kien"], pl["goc_so"], pl["dau"], pl["hop"]) == (nen, tien, dau, hop),
             f"ca duong PR4: cu=day_du, moi=duong_nhanh, bon OID dung; duoc che_do={che_do} {pl}")
        # doi chung: nhanh dich khong tien => hai ngu canh trung nhau
        hop0 = merge_ref_that(kho, nen, dau)
        _cd, _cc, pl0 = _bong_that(m, kho, nen, dau, hop0)
        bang((pl0["cu"], pl0["moi"], pl0["goc_so"]) == ("duong_nhanh", "duong_nhanh", nen), f"goc khong cu: cu = moi = duong_nhanh, duoc {pl0}")
        # PR ma: ca hai ngu canh deu day_du
        dau_ma = _nhanh(kho, "prma", nen, _sua({"scripts/z.py": "print(2)\n"}))
        _cd, _cc, pl_ma = _bong_that(m, kho, nen, dau_ma, merge_ref_that(kho, tien, dau_ma))
        bang((pl_ma["cu"], pl_ma["moi"]) == ("day_du", "day_du"), f"PR ma: cu = moi = day_du, duoc {pl_ma}")
        # cha di dang
        cay = git(kho, "rev-parse", hop + "^{tree}").stdout.decode().strip()
        ba_cha = git(kho, "commit-tree", cay, "-p", tien, "-p", dau, "-p", dau_ma, "-m", "ba cha").stdout.decode().strip()
        khac = merge_ref_that(kho, tien, dau_ma)
        le = _nhanh(kho, "le", nen, _sua({"docs/a.md": "le\n"}))
        di_dang = {"mot cha": (nen, dau, dau, "ngu_canh_merge:so_cha_1"), "ba cha": (nen, dau, ba_cha, "ngu_canh_merge:so_cha_3"),
                   "cha hai khac dau": (nen, dau, khac, "ngu_canh_merge:cha_hai_khac_dau"),
                   "goc su kien khong la to tien cua cha mot": (le, dau, hop, "ngu_canh_merge:goc_su_kien_khong_la_to_tien_cha_mot"),
                   "merge ref khong ton tai": (nen, dau, "f" * 40, "ngu_canh_merge:rev_list_rc_128")}
        for ten, (g, d, h, ly) in di_dang.items():
            git(kho, "checkout", "-q", "--detach", hop)
            rc, _out, _log, bong = main_bong(m, env_pr(goc=g, dau=d, CI_DUONG_NHANH_MERGE=h), chay_that, kho)
            pl = bong["BONG_PHAN_LOAI"]
            bang(rc == 0 and (pl["moi"], pl["goc_so"], pl["ly_do"]) == ("khong_do_duoc", "-", ly), f"{ten}: mong khong_do_duoc vi {ly}, duoc {pl}")
            bang(bong["BONG_CONG_CU"]["quyet_dinh"] != "bo_qua", f"{ten}: BONG_CONG_CU khong duoc bo_qua: {bong['BONG_CONG_CU']}")
    # git loi o TUNG lenh cua ngu canh (do gia) => khong_do_duoc, khong nem
    ho_so = nul("ops/land/x.yaml")
    loi = {
        "rev-list nem": (dict(cha=SuDoGia("x")), "ngu_canh_merge:rev_list_nem_SuDoGia"),
        "rev-list rc": (dict(cha=(128, b"")), "ngu_canh_merge:rev_list_rc_128"),
        "rev-list rac": (dict(cha=(0, b"rac\n")), "ngu_canh_merge:rev_list_dau_ra_la"),
        "rev-list commit khac": (dict(cha=(0, f"{GOC_A} {P1_GIA} {GOC_B}\n".encode())), "ngu_canh_merge:rev_list_dau_ra_la"),
        "rev-list cut": (dict(cha=(0, f"{HOP_GIA} {P1_GIA} {GOC_B}".encode())), "ngu_canh_merge:rev_list_dau_ra_la"),
        "khong cha": (dict(cha=(0, f"{HOP_GIA}\n".encode())), "ngu_canh_merge:so_cha_0"),
        "is-ancestor nem": (dict(to_tien=SuDoGia("x")), "ngu_canh_merge:is_ancestor_nem_SuDoGia"),
        "is-ancestor rc 128": (dict(to_tien=128), "ngu_canh_merge:is_ancestor_rc_128"),
        "is-ancestor rc 1": (dict(to_tien=1), "ngu_canh_merge:goc_su_kien_khong_la_to_tien_cha_mot"),
        "diff ngu canh moi rc": (dict(dong_gop=(128, b"")), "diff_ngu_canh_moi_khong_do_duoc"),
        "diff ngu canh moi nem": (dict(dong_gop=SuDoGia("x")), "diff_ngu_canh_moi_khong_do_duoc"),
    }
    for ten, (kw, ly) in loi.items():
        kw.setdefault("dong_gop", ho_so)
        try:
            kq = m.bong_phan_loai("pull_request", "day_du", env_pr(), chay_gia_bong(out=ho_so, **kw), ROOT_THAT)
        except SuDoGia as e:
            raise TinHieuChotCa(f"{ten}: git nem ma bong_phan_loai KHONG bat: {e}") from e
        bang(kq[1] == "khong_do_duoc" and kq[3] == ly, f"{ten}: mong khong_do_duoc vi {ly}, duoc {kq}")
    kq = m.bong_phan_loai("pull_request", "day_du", env_pr(), chay_gia_bong(out=ho_so, dong_gop=ho_so, merge_ref=nul("scripts/y.py")), ROOT_THAT)
    bang(kq[:4] == ("day_du", "duong_nhanh", P1_GIA, "-"), f"doi chung do gia: ngu canh dung duoc thi `moi` phai do duoc, duoc {kq}")
    for su_kien in ("push", "workflow_dispatch"):
        kq = m.bong_phan_loai(su_kien, "day_du", env_pr(su_kien), chay_gia_bong(out=ho_so), ROOT_THAT)
        bang(kq[1:4] == ("khong_do_duoc", None, "su_kien_khong_phai_pull_request"), f"{su_kien}: `moi` khong ap dung, duoc {kq}")


def nap_thu_thap():
    """Bo thu v2 cua CAY duoi do (ban dot bien neu co), nap bang duong dan."""
    spec = importlib.util.spec_from_file_location("thu_thap_v2_duoi_test", CAY / TEP_THU_THAP)
    tt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tt)
    return tt


@ca
def t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that():
    """wp1448: dong bong THAT cua `main` di qua bo thu v2 (`trich_bong`, oracle tinh lai DOC LAP tu OID, `dem_bong`). Ca duong cua
    PR4 (wp1980: phan loai dang chay theo cha thu nhat): loi ich bat, ton du tat. MO PHONG luat cu (dang chay = cu) => ca hai bat.
    Cac bo dem khong duoc tron vao nhau."""
    m, tt = nap_module(), nap_thu_thap()
    with kho_bong(m) as (kho, nen):
        dau = _nhanh(kho, "pr", nen, _sua({"ops/land/y.yaml": "a: 2\n"}))
        tien = _nhanh(kho, "main", nen, _sua({"scripts/y.py": "print(1)\n"}))

        def do(goc, dich):
            hop = merge_ref_that(kho, dich, dau)
            git(kho, "checkout", "-q", "--detach", hop)
            rc, _out, log, _bong = main_bong(m, dict(env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=hop), GITHUB_RUN_ID="9", GITHUB_RUN_ATTEMPT="1"),
                                             chay_that, kho)
            bang(rc == 0, f"main phai thoat 0, duoc {rc}")
            tb = tt.trich_bong("".join("2026-11-20T00:00:00.0000000Z " + x + "\n" for x in log.splitlines()))
            pl = tb["bong_phan_loai"] or {}
            oracle = tt.oracle_moi(kho, pl.get("goc_su_kien"), pl.get("goc_so"), pl.get("dau"), pl.get("hop"), chay_that)
            return tb, oracle

        tb, oracle = do(nen, tien)
        bang((tb["che_do_chay"], tb["bong_phan_loai"]["cu"], tb["bong_phan_loai"]["moi"], oracle) == ("duong_nhanh", "day_du", "duong_nhanh", "duong_nhanh"),
             f"ca duong PR4: cu = day_du, dang chay = moi = oracle = duong_nhanh; duoc {tb} oracle={oracle}")
        d = tt.dem_bong(tb["che_do_chay"], tb["bong_phan_loai"], oracle)
        bang(d == {"loi_ich": 1, "ton_du": 0}, f"ca duong PR4 (tich hop bong that): loi ich = 1 va ton du = 0, duoc {d}")
        bang(tb["bong_phan_loai"]["goc_su_kien"] == nen != tb["bong_phan_loai"]["goc_so"] == tien, f"goc_su_kien phai la base.sha, khac goc_so: {tb}")
        d_mo_phong = tt.dem_bong(tb["bong_phan_loai"]["cu"], tb["bong_phan_loai"], oracle)
        bang(d_mo_phong == {"loi_ich": 1, "ton_du": 1}, f"MO PHONG luat cu (dang chay = cu): loi ich = 1, ton du = 1, duoc {d_mo_phong}")
        tb0, oracle0 = do(nen, nen)
        d0 = tt.dem_bong(tb0["che_do_chay"], tb0["bong_phan_loai"], oracle0)
        bang(oracle0 == "duong_nhanh" and d0 == {"loi_ich": 0, "ton_du": 0}, f"goc khong cu: ca hai bo dem = 0, duoc {d0} oracle={oracle0}")
        dau_ma = _nhanh(kho, "prma", nen, _sua({"scripts/z.py": "print(2)\n"}))
        hop_ma = merge_ref_that(kho, tien, dau_ma)
        bang(tt.oracle_moi(kho, nen, tien, dau_ma, hop_ma, chay_that) == "day_du"
             and tt.oracle_moi(kho, nen, tien, "f" * 40, hop_ma, chay_that) == "khong_do_duoc"
             and tt.oracle_moi(kho, dau_ma, tien, dau_ma, hop_ma, chay_that) == "khong_do_duoc",
             "oracle: PR ma => day_du; thieu object hay goc su kien khong la to tien => khong_do_duoc")
    bang(tt.dem_bong("day_du", {"cu": "day_du", "moi": "khong_do_duoc"}, "khong_do_duoc") == {"loi_ich": None, "ton_du": None},
         "khong du du lieu thi khong dem (None), khong ep ve 0")


class LoiBongGia(RuntimeError):
    """Loi do CHINH ca tiem vao ma bong; ca chi bat dung lop nay."""


@ca
def t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat():
    """wp1448 (fail-safe cua bong): moi loi trong ma bong — ham bong nem, git treo qua han, luong ra tu choi dong bong — chi
    thanh `khong_do_duoc` kem ly do; `GITHUB_OUTPUT` va ma thoat giu NGUYEN nhu khi khong co loi."""
    m = nap_module()
    tai_lieu = nul("docs/a.md")
    chay = chay_gia_bong(out=tai_lieu, dong_gop=tai_lieu)
    rc0, out0, _log, bong0 = main_bong(m, env_pr(), chay)
    bang(rc0 == 0 and out0 == output_mong("day_du", "bo_qua", nghi=NGHI_CHAM_DOCS), f"nen: output sai {out0!r}")

    def nem(*a, **k):
        raise LoiBongGia("loi gia trong ma bong")

    for ten_ham, dong, khoa in (("bong_cong_cu", "BONG_CONG_CU", "quyet_dinh"), ("bong_phan_loai", "BONG_PHAN_LOAI", "moi"),
                                ("ngu_canh_merge", "BONG_PHAN_LOAI", "moi"), ("_chay_co_han", "BONG_CONG_CU", "quyet_dinh"),
                                ("dong_bong", "BONG_CONG_CU", "quyet_dinh")):
        cu = getattr(m, ten_ham)
        setattr(m, ten_ham, nem)
        try:
            tam = Path(tempfile.mkdtemp(prefix="cdn_loi_"))
            bo_dem = io.StringIO()
            try:
                rc = m.main([], dict(env_pr(), GITHUB_OUTPUT=str(tam / "o.txt")), chay, ROOT_THAT, bo_dem)
            except LoiBongGia as e:
                raise TinHieuChotCa(f"{ten_ham} nem ma loi lot ra ngoai main: {e}") from e
            out = (tam / "o.txt").read_bytes()
            shutil.rmtree(tam, ignore_errors=True)
        finally:
            setattr(m, ten_ham, cu)
        mong_out = output_mong("day_du", "chay") if ten_ham == "ngu_canh_merge" else out0   # phan loai THAT dung no: fail-close
        bang(rc == 0 and out == mong_out, f"{ten_ham} nem: ma thoat va GITHUB_OUTPUT phai giu nguyen (rc={rc}, {out!r})")
        dong_in = [x for x in bo_dem.getvalue().splitlines() if x.startswith(dong + ": ")]
        if ten_ham != "dong_bong":   # loi cua MOT dong khong duoc lam mat dong kia
            bang(sorted(x.split(": ")[0] for x in bo_dem.getvalue().splitlines() if x.startswith("BONG_")) == ["BONG_CONG_CU", "BONG_PHAN_LOAI"],
                 f"{ten_ham} nem: van phai in DU hai dong bong, duoc {bo_dem.getvalue()!r}")
        bang(len(dong_in) == 1 and "khong_do_duoc" in dong_in[0] and "LoiBongGia" in dong_in[0],
             f"{ten_ham} nem: dong {dong} phai in khong_do_duoc kem ten lop loi, duoc {bo_dem.getvalue()!r}")
    # het ngan sach thoi gian: moi lenh git cua ma bong bi tu choi => khong_do_duoc, khong goi git nao
    goi = []
    gia_dong_ho = iter([0.0] + [10 ** 6] * 50)
    chay_han = m._chay_co_han(lambda argv, **kw: goi.append(argv) or KQ(0, b""), han=5, dong_ho=lambda: next(gia_dong_ho))
    kq = m.bong_cong_cu("pull_request", "day_du", {"docs/a.md"}, env_pr(), chay_han, ROOT_THAT)
    bang(kq[0] == "khong_do_duoc" and "HetHanBong" in kq[1] and not goi, f"het han: mong khong_do_duoc vi HetHanBong, khong goi git; duoc {kq} {goi}")
    han = []
    m._chay_co_han(lambda argv, **kw: han.append(kw.get("timeout")) or KQ(0, b""))(["git", "x"])
    bang(len(han) == 1 and isinstance(han[0], (int, float)) and 0 < han[0] <= 30, f"moi lenh git cua ma bong phai mang han rieng, duoc {han}")

    class RaTuChoiBong(io.StringIO):
        def write(self, s):
            if "BONG" in s:
                raise LoiBongGia("luong ra tu choi dong bong")
            return super().write(s)

    tam = Path(tempfile.mkdtemp(prefix="cdn_loi_"))
    try:
        try:
            rc = m.main([], dict(env_pr(), GITHUB_OUTPUT=str(tam / "o.txt")), chay, ROOT_THAT, RaTuChoiBong())
        except LoiBongGia as e:
            raise TinHieuChotCa(f"luong ra tu choi dong bong ma loi lot ra ngoai main: {e}") from e
        bang(rc == 0 and (tam / "o.txt").read_bytes() == out0, "luong ra tu choi dong bong: ma thoat va output phai giu nguyen")
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    bang(bong0["BONG_CONG_CU"]["quyet_dinh"] == "khong_do_duoc" or bong0["BONG_CONG_CU"]["duong_dan"] == "bo_qua",
         f"nen cua ca phai di toi nhanh bo moi theo duong dan: {bong0['BONG_CONG_CU']}")


class LoiGitGia(OSError):
    """Loi git do CHINH ca tiem vao mot lenh cua ngu canh moi (review F3)."""


@ca
def t143_luat_cu_giu_ket_qua_khi_buoc_bong_khac_loi():
    """Goc cu: dang chay `duong_nhanh`, luat cu `day_du`. Loi o MOT buoc bong khong duoc thay ket qua luat cu bang phan loai dang chay:
    bo thu v2 that phai con xep luot vao mau so (`lan_cu` = day_du)."""
    m, tt = nap_module(), nap_thu_thap()
    fx = json.loads((ROOT_THAT / "ops/specs/wp1448-r2/do/fixtures/g4b/b03_ca_duong_pr4_mo_phong.json").read_text(encoding="utf-8"))

    def nem(*a, **k):
        raise LoiBongGia("loi gia trong ma bong")
    gio, co_han, cong_cu = [0.0], m._chay_co_han, m.bong_cong_cu

    def an_het_han(*a, **k):   # buoc cong cu an het han CHUNG roi moi goi git
        gio[0] = 10.0 ** 6
        return cong_cu(*a, **k)

    with kho_bong(m) as (kho, nen):
        dau = _nhanh(kho, "pr", nen, _sua({"ops/land/y.yaml": "a: 2\n"}))
        tien = _nhanh(kho, "main", nen, _sua({"scripts/y.py": "print(1)\n"}))
        hop = merge_ref_that(kho, tien, dau)
        git(kho, "checkout", "-q", "--detach", hop)
        env = dict(env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop), GITHUB_RUN_ID="9003", GITHUB_RUN_ATTEMPT="1")
        out0 = None
        for ham, cu_do, moi in ((None, "do_duoc", "duong_nhanh"), ("bong_cong_cu", "do_duoc", "duong_nhanh"), ("bong_phan_loai", "do_duoc", "khong_do_duoc"),
                                ("phan_loai_bong", "khong_do_duoc", "khong_do_duoc"), ("_chay_co_han", "khong_do_duoc", "khong_do_duoc"),
                                ("het_han", "do_duoc", "khong_do_duoc")):
            gio[0] = 0.0
            thay = {} if ham is None else {ham: nem} if ham != "het_han" else {
                "bong_cong_cu": an_het_han, "_chay_co_han": lambda chay: co_han(chay, dong_ho=lambda: gio[0])}
            goc_ham = {k: getattr(m, k) for k in thay}
            for k, f in thay.items():
                setattr(m, k, f)
            try:
                rc, out, log, bong = main_bong(m, env, chay_that, kho)
            finally:
                for k, f in goc_ham.items():
                    setattr(m, k, f)
            out0 = out0 or out
            pl = bong["BONG_PHAN_LOAI"]
            bang(rc == 0 and out == out0 == output_mong("duong_nhanh", "bo_qua", (tien, dau, hop)), f"{ham}: ma thoat va output phai giu nguyen: {rc} {out!r}")
            bang((pl["cu"], pl["cu_do"], pl["moi"]) == ("day_du", cu_do, moi), f"{ham}: mong cu=day_du cu_do={cu_do} moi={moi}, duoc {pl}")
            bang((pl["goc_su_kien"], pl["dau"], pl["hop"], pl["run"], pl["su_kien"]) == (nen, dau, hop, "9003/1", "pull_request"),
                 f"{ham}: danh tinh luot da doc duoc thi phai con, duoc {pl}")
            chuan_bi = "".join("2026-11-01T00:00:00.0Z " + x + "\n" for x in log.splitlines())
            l = tt.luot_fixture({**fx, "log": {**fx["log"], "chuan_bi": chuan_bi}}, ROOT_THAT / "ops/specs/wp1448-r2/do/fixtures")
            bang(l["lan_cu"] == "day_du" and tt.quy_g4b(l) == ("duong_nhanh_co_bang_chung", 3), f"{ham}: bo thu phai giu luot trong mau so, duoc {l['lan_cu']} {tt.quy_g4b(l)}")


def _goc_cu(kho, nen, ten, sua, sua_dich):
    """PR re tu `nen` (= base.sha cua su kien), `main` tien them `sua_dich` SAU do; cay lam viec = merge ref. Tra (dau, cha mot, hop, env)."""
    dau = _nhanh(kho, ten, nen, _sua(sua))
    tien = _nhanh(kho, "main", nen, _sua(sua_dich))
    hop = merge_ref_that(kho, tien, dau)
    git(kho, "checkout", "-q", "--detach", hop)
    return dau, tien, hop, env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop)


def _env_kiem_re(goc, dau, hop):
    return env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=hop)


_HO_SO_MOI, _MA_DICH = {"ops/specs/moi.md": "a\n"}, {"scripts/y.py": "print(1)\n"}


@ca
def t140_pr_goc_cu_ho_so_duong_nhanh_dau_cuoi():
    """wp1980 A2: `main` tien them ma SAU base.sha; PR chi them ho so => duong nhanh voi goc = cha thu nhat, va `kiem-re` nhan dung ba
    gia tri ay thi DAT. PR ma van day_du. `packet_loop` chi xet tep cua PR, khong xet phu thuoc ma `main` vua doi."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        dau, tien, hop, env = _goc_cu(kho, nen, "hoso", _HO_SO_MOI, _MA_DICH)
        rc, out, log, _b = main_bong(m, env, chay_that, kho)
        bang(rc == 0 and out == output_mong("duong_nhanh", "bo_qua", (tien, dau, hop), nghi=NGHI_CHAM_SPECS), f"PR ho so, goc cu: rc={rc} {out!r} {log}")
        cap = dict(x.split("=", 1) for x in out.decode().splitlines())
        ra = io.StringIO()
        rc = m.lenh_kiem_re(_env_kiem_re(cap["goc"], cap["dau"], cap["hop"]), chay_that_bo_ca_du_lieu, kho, ra)
        bang(rc == 0, f"kiem-re nhan ba gia tri cua main phai DAT, rc={rc}: {ra.getvalue()}")
        _d, _t, _h, env = _goc_cu(kho, nen, "ma", {"scripts/z.py": "print(2)\n"}, _MA_DICH)
        rc, out, log, _b = main_bong(m, env, chay_that, kho)
        bang(rc == 0 and out == output_mong("day_du", "bo_qua", nghi=NGHI_CHAM_SCRIPTS), f"PR ma, goc cu: day_du, ba gia tri rong; rc={rc} {out!r} {log}")
        phu_thuoc = {"docs/adr/9999-moi.md": "a\n"}
        bang(all(x.startswith(m.PHU_THUOC_PACKET_LOOP) for x in (*phu_thuoc, ".claude/dev/launcher.py")), "fixture vo hieu: tep phai thuoc PHU_THUOC_PACKET_LOOP")
        for ten, sua, che_do, pl, ng in (("plhoso", _HO_SO_MOI, "duong_nhanh", "bo_qua", NGHI_CHAM_SPECS), ("pltailieu", {"docs/a.md": "b\n"}, "day_du", "bo_qua", NGHI_CHAM_DOCS),
                                     ("plphuthuoc", {".claude/dev/launcher.py": "print(2)\n"}, "day_du", "chay", ",vong_doi_gate,eol,phat_hanh,")):
            dau, tien, hop, env = _goc_cu(kho, nen, ten, sua, phu_thuoc)
            rc, out, log, _b = main_bong(m, env, chay_that, kho)
            mong = output_mong(che_do, pl, (tien, dau, hop), nghi=ng) if che_do == "duong_nhanh" else output_mong(che_do, pl, nghi=ng)
            bang(rc == 0 and out == mong, f"{ten}: `main` vua doi phu thuoc packet-loop, mong {che_do}/{pl}; rc={rc} {out!r} {log}")


@ca
def t141_pr_ngu_canh_merge_hong_ve_day_du():
    """wp1980 A3: khong dung duoc ngu canh merge => day_du, ba gia tri rong, packet_loop=chay, ly do KHONG DO DUOC, rc=0. Moi dau vao deu
    co diff toan ho so va goc KHONG cu, nen quay ve goc cua su kien se ra duong nhanh."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        dau, _tien, _hop, _env = _goc_cu(kho, nen, "hoso", _HO_SO_MOI, {})
        hop = merge_ref_that(kho, nen, dau)
        le = _nhanh(kho, "le", nen, _sua({"ops/land/le.md": "a\n"}))
        khac = _nhanh(kho, "khac", nen, _sua({"ops/specs/khac.md": "a\n"}))
        git(kho, "checkout", "-q", "--detach", hop)

        def commit(*cha):
            return git(kho, "commit-tree", hop + "^{tree}", *(x for c in cha for x in ("-p", c)), "-m", "di dang").stdout.decode().strip()

        def gia(lenh, kq):
            def chay(argv, **kw):
                if bo_attr_source(argv)[1:3] == lenh:
                    if isinstance(kq, Exception):
                        raise kq
                    return kq
                return chay_that(argv, **kw)
            return chay
        rc, out, _log, _b = main_bong(m, env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop), chay_that, kho)
        bang(rc == 0 and out == output_mong("duong_nhanh", "bo_qua", (nen, dau, hop), nghi=NGHI_CHAM_SPECS), f"fixture vo hieu: doi chung phai duong_nhanh, duoc {out!r}")
        cac = {
            "mot cha": (nen, commit(nen), chay_that), "ba cha": (nen, commit(nen, dau, khac), chay_that),
            "cha hai khac head.sha": (nen, commit(nen, khac), chay_that), "base.sha khong la to tien cua cha mot": (le, hop, chay_that),
            "base.sha rong": ("", hop, chay_that), "merge ref khong ton tai": (nen, "f" * 40, chay_that),
            "rev-list nem": (nen, hop, gia(["rev-list", "--parents"], LoiGitGia("gia"))),
            "is-ancestor rc 128": (nen, hop, gia(["merge-base", "--is-ancestor"], KQ(128, b""))),
        }
        for ten, (goc, h, chay) in cac.items():
            try:
                rc, out, log, _b = main_bong(m, env_pr(goc=goc, dau=dau, CI_DUONG_NHANH_MERGE=h), chay, kho)
            except LoiGitGia as e:
                raise TinHieuChotCa(f"{ten}: loi git lot ra khoi main: {e}") from e
            bang(rc == 0 and out == output_mong("day_du", "chay"), f"{ten}: mong day_du, ba gia tri rong, packet_loop=chay; rc={rc} {out!r}")
            ly_do = [x for x in log.splitlines() if x.startswith("DUONG_NHANH: ")]
            bang(len(ly_do) == 1 and "KHONG DO DUOC" in ly_do[0], f"{ten}: ly do phai noi KHONG DO DUOC, duoc {ly_do}")


_KIEM_RE_GOI = ("kiem_yaml", "kiem_loai_tep", "kiem_diff_check", "kiem_nhi_phan", "kiem_mode_git", "kiem_symlink_treo_ca_cay", "kiem_lease",
                "kiem_ca_du_lieu", "kiem_land_evidence", "kiem_ho_so_land", "kiem_xoa_bi_trich")


@ca
def t142_kiem_re_tu_choi_goc_khong_phai_cha_mot():
    """wp1980 A4: `kiem-re` tu kiem lai goc nhan duoc. Goc khac cha thu nhat, hay merge ref mot cha => rc=1 TRUOC moi phep kiem (dem loi
    goi, khong doc stdout); goc dung => moi phep kiem chay dung mot lan."""
    m = nap_module()
    cay = ast.parse((CAY / "ops" / "ci_duong_nhanh.py").read_text(encoding="utf-8"))
    than = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == "lenh_kiem_re")
    goi = {n.func.id for n in ast.walk(than) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id.startswith("kiem_")}
    bang(goi == set(_KIEM_RE_GOI), f"tap ham kiem_* trong lenh_kiem_re lech danh sach dem: {sorted(goi ^ set(_KIEM_RE_GOI))}")
    dem = {}

    def boc(ten, ham):
        def f(*a, **k):
            dem[ten] += 1
            return ham(*a, **k)
        return f
    for ten in ("phan_loai_day_du", *_KIEM_RE_GOI):
        dem[ten] = 0
        setattr(m, ten, boc(ten, getattr(m, ten)))
    with kho_bong(m) as (kho, nen):
        dau, tien, hop, _env = _goc_cu(kho, nen, "hoso", _HO_SO_MOI, _MA_DICH)
        mot_cha = git(kho, "commit-tree", hop + "^{tree}", "-p", tien, "-m", "mot cha").stdout.decode().strip()
        for ten, goc, h, rc_mong, lan in (("base.sha cu", nen, hop, 1, 0), ("cha thu nhat", tien, hop, 0, 1), ("merge ref mot cha", tien, mot_cha, 1, 0)):
            dem.update(dict.fromkeys(dem, 0))
            ra = io.StringIO()
            rc = m.lenh_kiem_re(_env_kiem_re(goc, dau, h), chay_that_bo_ca_du_lieu, kho, ra)
            bang(rc == rc_mong and ("cha thu nhat" in ra.getvalue()) == (rc_mong == 1), f"{ten}: mong rc {rc_mong}, duoc {rc}: {ra.getvalue()}")
            bang(set(dem.values()) == {lan}, f"{ten}: ca {len(dem)} bo dem phai bang {lan}, duoc {dem}")


def _loai_lenh_git(a):
    """Loai cua mot argv git (da bo `--attr-source`) — de tiem loi theo TUNG loai lenh."""
    for loai, dau in (("is-ancestor", "--is-ancestor"), ("merge-base-all", "--all"), ("merge-tree", "merge-tree"), ("raw", "--raw"),
                      ("check", "--check"), ("numstat", "--numstat"), ("ten", "--name-only")):
        if dau in a:
            return loai
    return None


def _chay_tiem(oid, loai, lan, cach):
    """`chay_that` nhung lenh git thu `lan` cua loai `loai` CO MANG `oid` (ngu canh moi) loi: rc=128 hoac nem `LoiGitGia`."""
    dem = [0]

    def chay(argv, **kw):
        a = bo_attr_source(argv)
        if _loai_lenh_git(a) == loai and any(oid in str(x) for x in a):
            dem[0] += 1
            if dem[0] == lan:
                if cach == "nem":
                    raise LoiGitGia(f"loi gia {loai}#{lan}")
                return KQ(128, b"")
        return chay_that(argv, **kw)
    return chay


@ca
def t118_bong_phan_loai_loi_doc_ngu_canh_moi_la_khong_do_duoc():
    """wp1448 r2 lan 2 (review F3): MOI lan doc cua ngu canh moi — merge-base, diff ten, merge-tree, `--raw` (ca ba cap, ca o bo
    phan loai lan o kiem mode), `diff --check`, `--numstat` — tra rc=128 hay NEM => `moi=khong_do_duoc` kem ly do DUNG buoc, KHONG
    BAO GIO thanh `day_du`/`duong_nhanh`; `GITHUB_OUTPUT` va ma thoat giu nguyen tung byte. Phan loai DANG CHAY la fail-close =>
    `cu_do=khong_do_duoc` va BONG_CONG_CU `khong_do_duoc`. Doi chung: khong tiem loi => `moi` do duoc va BANG `phan_loai_day_du`."""
    m = nap_module()
    with kho_bong(m) as (kho, nen):
        dau = _nhanh(kho, "pr", nen, _sua({"ops/land/y.yaml": "a: 2\n"}))
        tien = _nhanh(kho, "main", nen, _sua({"scripts/y.py": "print(1)\n"}))
        hop = merge_ref_that(kho, tien, dau)
        git(kho, "checkout", "-q", "--detach", hop)
        env = dict(env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop), GITHUB_RUN_ID="7", GITHUB_RUN_ATTEMPT="1")
        kq0 = m.bong_phan_loai("pull_request", "day_du", env, chay_that, kho)
        bang(kq0 == ("day_du", "duong_nhanh", tien, "-", "dat"), f"doi chung: ngu canh moi do duoc, duoc {kq0}")
        rc0, out0, _log0, b0 = main_bong(m, env, chay_that, kho)
        bang(rc0 == 0 and out0 == output_mong("duong_nhanh", "bo_qua", (tien, dau, hop)) and b0["BONG_PHAN_LOAI"]["cu_do"] == "do_duoc",
             f"doi chung main: {rc0} {out0!r} {b0}")
        mong = {("merge-base-all", 1): "diff_ngu_canh_moi_khong_do_duoc", ("ten", 1): "diff_ngu_canh_moi_khong_do_duoc",
                ("merge-tree", 1): "diff_ngu_canh_moi_khong_do_duoc", ("ten", 2): "diff_ngu_canh_moi_khong_do_duoc",
                ("ten", 3): "diff_ngu_canh_moi_khong_do_duoc", ("merge-tree", 2): "raw_ngu_canh_moi_khong_do_duoc",
                ("raw", 1): "raw_ngu_canh_moi_khong_do_duoc", ("raw", 2): "raw_ngu_canh_moi_khong_do_duoc",
                ("raw", 3): "raw_ngu_canh_moi_khong_do_duoc", ("merge-tree", 3): "kiem_mode_khong_do_duoc",
                ("raw", 4): "kiem_mode_khong_do_duoc", ("raw", 5): "kiem_mode_khong_do_duoc", ("raw", 6): "kiem_mode_khong_do_duoc",
                ("check", 1): "kiem_diff_check_khong_do_duoc", ("numstat", 1): "kiem_nhi_phan_khong_do_duoc"}
        # phan loai DANG CHAY nay cung doc ngu canh ay truoc bong: dem so lan no doc de tiem dung vao lan doc cua BONG
        truoc = []
        m.phan_loai(env, lambda a, **kw: truoc.append(_loai_lenh_git(bo_attr_source(a)) if any(tien in str(x) for x in a) else None) or chay_that(a, **kw), kho)
        for (loai, lan), ly in mong.items():
            for cach in ("rc", "nem"):
                try:
                    kq = m.bong_phan_loai("pull_request", "day_du", env, _chay_tiem(tien, loai, lan, cach), kho)
                except LoiGitGia as e:
                    raise TinHieuChotCa(f"{loai}#{lan} {cach}: loi git lot ra khoi bong_phan_loai: {e}") from e
                bang(kq[1] == "khong_do_duoc" and kq[3] == ly, f"{loai}#{lan} {cach}: mong moi=khong_do_duoc vi {ly}, duoc {kq}")
            if loai != "ten":   # bong_cong_cu cung doc diff ten cua cha mot => dem lan cua `main` lech; da do truc tiep o tren
                rc, out, _log, b = main_bong(m, env, _chay_tiem(tien, loai, lan + truoc.count(loai), "rc"), kho)
                pl = b["BONG_PHAN_LOAI"]
                bang(rc == 0 and out == out0 and (pl["moi"], pl["ly_do"], pl["cu_do"]) == ("khong_do_duoc", ly, "do_duoc"),
                     f"main {loai}#{lan}: output/ma thoat giu nguyen, moi=khong_do_duoc vi {ly}; duoc rc={rc} {out!r} {pl}")
        # phan loai DANG CHAY la fail-close (raw cua ngu canh CU loi) => cu_do khong do duoc, BONG_CONG_CU khong do duoc
        hop0 = merge_ref_that(kho, nen, dau)
        git(kho, "checkout", "-q", "--detach", hop0)
        env0 = env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop0)
        _rc, out_dc, _l, b_dc = main_bong(m, env0, chay_that, kho)
        bang(out_dc == output_mong("duong_nhanh", "bo_qua", (nen, dau, hop0)) and b_dc["BONG_PHAN_LOAI"]["cu_do"] == "do_duoc",
             f"doi chung fail-close: luat cu do duoc => duong_nhanh, cu_do=do_duoc; duoc {out_dc!r} {b_dc}")
        rc, out, _log, b = main_bong(m, env0, _chay_tiem(nen, "raw", 1, "rc"), kho)
        # chi lan doc DAU (cua phan loai dang chay) loi: luat cu va ngu canh moi doc lai cung OID deu do duoc => cu=moi=duong_nhanh, nhung
        # `cu_do=khong_do_duoc` de bo dem khong tinh luot nay.
        bang(rc == 0 and out == output_mong("day_du", "bo_qua") and b["BONG_PHAN_LOAI"]["cu_do"] == "khong_do_duoc"
             and (b["BONG_PHAN_LOAI"]["cu"], b["BONG_PHAN_LOAI"]["moi"]) == ("duong_nhanh", "duong_nhanh")
             and (b["BONG_CONG_CU"]["quyet_dinh"], b["BONG_CONG_CU"]["ly_do"]) == ("khong_do_duoc", "che_do_dang_chay_la_fail_close"),
             f"phan loai DANG CHAY fail-close (luat cu van do duoc): output that day_du, bong khong dem no la do duoc; duoc rc={rc} {out!r} {b}")
        # wp1980: bon dong cua bang (dang chay do duoc?, luat cu do duoc?) qua bo thu THAT; chi dong mot moi dem duoc `ton_du`
        tt = nap_thu_thap()

        def ca_hai(argv, **kw):   # luat dang chay doc merge-base cua (tien, dau), luat cu cua (nen, dau)
            return KQ(128, b"") if _loai_lenh_git(bo_attr_source(argv)) == "merge-base-all" else chay_that(argv, **kw)
        for so, e, chay, dang_chay, cu_mong, cu_do, dem in (
                (1, env, chay_that, "duong_nhanh", "day_du", "do_duoc", (1, 0)),
                (2, env0, _chay_tiem(nen, "raw", 1, "rc"), "day_du", "duong_nhanh", "khong_do_duoc", (None, None)),
                (3, env, _chay_tiem(nen, "merge-base-all", 1, "rc"), "duong_nhanh", "day_du", "khong_do_duoc", (None, None)),
                (4, env, ca_hai, "day_du", "day_du", "khong_do_duoc", (None, None))):
            git(kho, "checkout", "-q", "--detach", e["CI_DUONG_NHANH_MERGE"])
            _rc, _out, log, _b = main_bong(m, dict(e, GITHUB_RUN_ID="7", GITHUB_RUN_ATTEMPT="1"), chay, kho)
            tb = tt.trich_bong("".join("2026-11-20T00:00:00.0000000Z " + x + "\n" for x in log.splitlines()))
            pl = tb["bong_phan_loai"]
            bang((tb["che_do_chay"], pl["cu"], pl["cu_do"]) == (dang_chay, cu_mong, cu_do), f"dong {so}: mong {dang_chay}/{cu_mong}/{cu_do}, duoc {tb}")
            oracle = tt.oracle_moi(kho, pl["goc_su_kien"], tien if e is env else nen, dau, e["CI_DUONG_NHANH_MERGE"], chay_that)
            d = tt.dem_bong(tb["che_do_chay"], pl, oracle)
            bang(oracle == "duong_nhanh" and (d["loi_ich"], d["ton_du"]) == dem, f"dong {so}: mong (loi_ich, ton_du)={dem}, duoc {d} oracle={oracle}")
        # bong KHONG troi khoi bo phan loai that: tren moi dau vao do duoc, `phan_loai_bong` = `phan_loai_day_du`
        nen2 = _nhanh(kho, "nen2", nen, _sua({"ops/specs/s.md": "a\n"}))

        def thuc_thi(k):
            viet(k, "ops/land/chay.sh", "echo 1\n")
            os.chmod(Path(k) / "ops/land/chay.sh", 0o755)
        for ten, goc, sua in (("ho so thuong", nen, _sua({"ops/land/z.yaml": "b: 1\n"})), ("tep thuc thi trong ho so", nen, thuc_thi),
                              ("sua dac ta da co", nen2, _sua({"ops/specs/s.md": "b\n"})), ("ma", nen, _sua({"scripts/q.py": "1\n"}))):
            d = _nhanh(kho, "dong_" + str(abs(hash(ten)) % 997), goc, sua)
            h = merge_ref_that(kho, goc, d)
            git(kho, "checkout", "-q", "--detach", h)
            e = env_pr(goc=goc, dau=d, CI_DUONG_NHANH_MERGE=h)
            bong, that = m.phan_loai_bong(e, chay_that, kho), m.phan_loai_day_du(e, chay_that, kho)
            bang(bong[1] == that[1] and bong[0] == that[0] and bong[2] is None, f"{ten}: bong {bong[1:]} phai bang luat that {that[1:]}")
    # kiem_bong: danh sach CHO PHEP cua phat hien
    for loi, dau_ph, mong_k in (([], None, "dat"), (["tep ho so nhi phan: 'x'"], None, "do"), (["KHONG DO DUOC: x"], None, "khong_do_duoc"),
                                (["tep ho so khong phai tep thuong", "KHONG DO DUOC: lech"], None, "khong_do_duoc"),
                                (["git diff --check rc=2: a.md:1: trailing whitespace."], m.DAU_PHAT_HIEN_DIFF_CHECK, "do"),
                                (["git diff --check rc=128: fatal: bad revision"], m.DAU_PHAT_HIEN_DIFF_CHECK, "khong_do_duoc")):
        bang(m.kiem_bong(loi, dau_ph) == mong_k, f"kiem_bong({loi}, {dau_ph}) mong {mong_k}, duoc {m.kiem_bong(loi, dau_ph)}")
    # cu_do: CHI tien to cua phan loai do duoc; fail-close/loi noi bo/vang => khong do duoc (ten tep khong gia mao duoc)
    for ly_do, che_do, mong_c in (("DUONG_NHANH: toan bo 1 tep doi khop allowlist ops/x", "duong_nhanh", "do_duoc"),
                                  ("DUONG_NHANH: DAY_DU vi diff co 1 tep ngoai allowlist: 'a'", "day_du", "do_duoc"),
                                  ("DUONG_NHANH: diff RONG (khong tep nao doi) - x", "duong_nhanh", "do_duoc"),
                                  ("DUONG_NHANH: KHONG DO DUOC: git diff --raw x rc=128 - fail-close ve DAY_DU", "day_du", "khong_do_duoc"),
                                  ("DUONG_NHANH: KHONG DO DUOC diff (x) - fail-close ve DAY_DU", "day_du", "khong_do_duoc"),
                                  ("DUONG_NHANH: LOI NOI BO (KeyError) - fail-close ve DAY_DU", "day_du", "khong_do_duoc"),
                                  (None, "day_du", "khong_do_duoc")):
        b = m.dong_bong(env_pr(), che_do, env_pr(), {"ops/land/x.yaml"}, chay_gia_bong(out=nul("ops/land/x.yaml")), ROOT_THAT, ly_do)
        bang(f" cu_do={mong_c} " in b[1], f"ly do {ly_do!r}: mong cu_do={mong_c}, duoc {b[1]}")


@ca
def t119_oracle_bon_oid_doc_lap_voi_dong_bong():
    """wp1448 r2 lan 2 (review F2): oracle ngu canh moi tinh lai tu BON OID va tu dan xuat cha cua merge ref: DUNG hai cha, cha hai =
    head, `goc_so` cua dong bong phai bang cha mot (sai => khong_do_duoc; vang => tu dan xuat), goc su kien la to tien cua cha mot;
    tap ban ghi gom ca diff cha mot -> merge ref THAT (merge that mang them tep ma => `day_du`, nhu dong bong). Git loi => khong_do_duoc."""
    m, tt = nap_module(), nap_thu_thap()
    with kho_bong(m) as (kho, nen):
        dau = _nhanh(kho, "pr", nen, _sua({"ops/land/y.yaml": "a: 2\n"}))
        tien = _nhanh(kho, "main", nen, _sua({"scripts/y.py": "print(1)\n"}))
        dau_ma = _nhanh(kho, "prma", nen, _sua({"scripts/z.py": "print(2)\n"}))
        le = _nhanh(kho, "le", nen, _sua({"docs/a.md": "le\n"}))
        hop = merge_ref_that(kho, tien, dau)
        cay = git(kho, "rev-parse", hop + "^{tree}").stdout.decode().strip()
        ba_cha = git(kho, "commit-tree", cay, "-p", tien, "-p", dau, "-p", dau_ma, "-m", "ba cha").stdout.decode().strip()
        git(kho, "checkout", "-q", "--detach", hop)
        viet(kho, "scripts/merge-only.py", "print(3)\n")
        git(kho, "add", "-A")
        cay_x = git(kho, "write-tree").stdout.decode().strip()
        hop_x = git(kho, "commit-tree", cay_x, "-p", tien, "-p", dau, "-m", "merge that lech merge mo phong").stdout.decode().strip()
        git(kho, "reset", "-q", "--hard", hop)
        def o(gs, g, d, h, c=chay_that):
            try:
                return tt.oracle_moi(kho, gs, g, d, h, c)
            except LoiGitGia as e:   # CHI lop loi ma ca tiem: oracle phai tra khong_do_duoc, khong duoc nem (t99: khong bat rong)
                raise TinHieuChotCa(f"oracle nem loi git thay vi tra khong_do_duoc: {e}") from e
        bang(o(nen, tien, dau, hop) == "duong_nhanh" and o(nen, "-", dau, hop) == "duong_nhanh" and o(nen, None, dau, hop) == "duong_nhanh",
             "doi chung: bon OID nhat quan => duong_nhanh (goc_so vang thi tu dan xuat)")
        for ten, kq in (("goc_so sai (khong phai cha mot)", o(nen, nen, dau, hop)), ("mot cha", o(nen, None, dau, dau)),
                        ("ba cha", o(nen, tien, dau, ba_cha)), ("cha hai khac head", o(nen, tien, dau, merge_ref_that(kho, tien, dau_ma))),
                        ("goc su kien khong la to tien cha mot", o(le, tien, dau, hop)), ("merge ref khong ton tai", o(nen, tien, dau, "f" * 40)),
                        ("goc_so khong phai OID", o(nen, "xyz", dau, hop)),
                        ("git nem", o(nen, tien, dau, hop, lambda *a, **k: (_ for _ in ()).throw(LoiGitGia("git vang")))),
                        ("git rc 128", o(nen, tien, dau, hop, lambda *a, **k: KQ(128, b"")))):
            bang(kq == "khong_do_duoc", f"oracle {ten}: mong khong_do_duoc, duoc {kq}")
        bang(o(nen, tien, dau, hop_x) == "day_du", "merge THAT mang them scripts/merge-only.py => oracle phai thay (day_du)")
        git(kho, "checkout", "-q", "--detach", hop_x)
        _rc, _out, _log, b = main_bong(m, env_pr(goc=nen, dau=dau, CI_DUONG_NHANH_MERGE=hop_x), chay_that, kho)
        bang(b["BONG_PHAN_LOAI"]["moi"] == "day_du", f"dong bong cung thay merge that: moi=day_du, duoc {b['BONG_PHAN_LOAI']}")


def _lenh_git_trong_nguon(nguon):
    """Tap lenh con `git` xuat hien trong cac list MO DAU bang hang `"git"` cua mot tep nguon: phan tu hang chuoi dau tien
    khong phai co (`-…`) va khong phai gia tri cua `-C`/`-c`."""
    kq = set()
    for nut in ast.walk(ast.parse(nguon)):
        if isinstance(nut, ast.List) and nut.elts and isinstance(nut.elts[0], ast.Constant) and nut.elts[0].value == "git":
            bo = False
            for pt in nut.elts[1:]:
                if bo:
                    bo = False
                    continue
                if not isinstance(pt, ast.Constant) or not isinstance(pt.value, str):
                    continue
                if pt.value in ("-C", "-c"):
                    bo = True
                elif not pt.value.startswith("-"):
                    kq.add(pt.value)
                    break
    return kq


@ca
def t116_ra_tinh_loi_goi_git_cua_bo_ca_cong_cu():
    """wp1448: hang `GIT_CONG_CU_DA_RA` (ra tinh cac loi goi git cua bo ca cong cu) phai khop phep quet AST tren CHINH cac tep
    nguon ay; lenh con moi xuat hien => DO cho toi khi ra lai va cap nhat bao dong. Lenh doc INDEX (`ls-files`) keo theo duoi tep
    ma bo quet doc noi dung: moi duong dan mang duoi ay thuoc bao dong, o moi thu muc."""
    m = nap_module()
    thay = {tep: tuple(sorted(_lenh_git_trong_nguon((ROOT_THAT / tep).read_text(encoding="utf-8")))) for tep in m.GIT_CONG_CU_DA_RA}
    bang(thay == m.GIT_CONG_CU_DA_RA and set(thay) == {"ops/cong_cu_test.py", "ops/bash_nen.py"},
         f"lenh con git trong nguon lech hang da ra (phai ra lai roi cap nhat bao dong): {thay} != {m.GIT_CONG_CU_DA_RA}")
    bash_nen = (ROOT_THAT / "ops" / "bash_nen.py").read_text(encoding="utf-8")
    duoi = re.search(r"^_DUOI_PY = (\(.*\))$", bash_nen, re.M)
    bang(duoi is not None and tuple(ast.literal_eval(duoi.group(1))) == m.BAO_DONG_DUOI_GIT_QUET,
         f"duoi tep ma bo quet INDEX doc phai khop `BAO_DONG_DUOI_GIT_QUET`: {duoi and duoi.group(1)} != {m.BAO_DONG_DUOI_GIT_QUET}")
    for duong in ("docs/x.py", "a/b/c/D.PYW", "ops/reviews/r/x.py"):
        bang(m.thanh_phan_bao_dong(duong) != "", f"{duong!r} mang duoi bo quet doc: phai thuoc bao dong")


def phan_hoach_ca():
    """Phan hoach `CA` thanh cac nhom KHONG GIAO NHAU (nguon duy nhat cho moi bang kiem ke; `goi/kiem_ke.py` goi ham nay)."""
    nhom = {"hanh_vi": [], "cau_truc_yaml": [], "so_dang_ky": [], "tu_kiem": []}
    for ten in CA:
        if ten in TU_KIEM_KHAI:
            nhom["tu_kiem"].append(ten)
        elif ten[0] == "t":
            nhom["hanh_vi"].append(ten)
        elif ten[0] == "y":
            nhom["cau_truc_yaml"].append(ten)
        elif ten[0] == "k":
            nhom["so_dang_ky"].append(ten)
        else:
            raise RuntimeError(f"ha tang: ca {ten!r} khong thuoc nhom nao")
    return nhom


def dong_kiem_ke(nhom=None):
    """Dong KIEM KE in ra cung ket qua suite: moi bang/lo khai so nhom phai trich TU dong nay (neo = output suite)."""
    nhom = phan_hoach_ca() if nhom is None else nhom
    theo_tep = {}
    for _, (tep, _), _ in DOT_BIEN:
        theo_tep[tep] = theo_tep.get(tep, 0) + 1
    return ("KIEM KE: ca " + " + ".join(f"{k}={len(v)}" for k, v in nhom.items()) + f" = {sum(len(v) for v in nhom.values())}"
            + " · dot bien " + " + ".join(f"{t}={n}" for t, n in sorted(theo_tep.items())) + f" = {sum(theo_tep.values())}")


def chay_ca_trong_tien_trinh(ten):
    try:
        CA[ten]()
    except TinHieuChotCa as e:
        return "DO", str(e)
    except Exception as e:
        return "HONG", f"{type(e).__name__}: {e}"
    return "DAT", ""


def phan_hang(rc, dau_ra, ten_dich, het_han=()):
    """rc của tiến trình con chạy ca đích trên bản đột biến → HET_HAN · GIET · TIN_DUNG_GIA · SONG_SOT · HONG. `het_han` CHỈ đến từ
    kênh riêng của harness, không đọc từ văn bản đầu ra (wp1599 r2, F14)."""
    if het_han:
        return "HET_HAN"
    if rc == 0:
        return "SONG_SOT"
    if rc == 3:
        return "GIET" if f"DO:{ten_dich}:" in dau_ra else "TIN_DUNG_GIA"
    if rc == 4:
        return "TIN_DUNG_GIA"
    return "HONG"


HAN_MOI_CANH_T56 = 125   # giay moi canh tren Linux (nguon so do: dac ta wp2054), nhan so canh de du han tren runner cham va khi them dau do
THOI_HAN_CA = {"t102_packet_loop_gom_so_tap_ca": 400, "t103_packet_loop_bo_boc_giu_chot_main_goc": 400}   # worktree/goi nhieu ca: >120s tren runner CI


def han_ca(ten_ca, mac_dinh):
    """Han Linux (khong gom he so nen): t56 tinh theo so canh trong DAU_DO luc goi, ca khac tra THOI_HAN_CA."""
    if ten_ca == "t56_dau_do_bi_bat_tren_duong_nhanh":
        return HAN_MOI_CANH_T56 * (1 + len(DAU_DO))
    return THOI_HAN_CA.get(ten_ca, mac_dinh)


HE_SO_THOI_HAN_NEN_KHAC = 3


DAU_HET_HAN = "HET_HAN_TIEN_TRINH_CON"
_GOC_POPEN = type("GocPopen", (), {"communicate": subprocess.Popen.communicate, "wait": subprocess.Popen.wait})
_TRONG_BOC = threading.local()


def he_so_nen(nen):
    """wp1599: moi han trong tep nay (va moi han ma ma san pham dua vao `subprocess` trong CUNG tien trinh) hieu chinh tren
    runner Linux; nen khac nhan `HE_SO_THOI_HAN_NEN_KHAC`. Ap tai MOT cho, khi chay (`cai_chinh_sach_han`), khong tai diem goi:
    nam luot quet tinh cu phap goi cua wp1554 deu lo duong lot moi (#1554 comment 7372156466)."""
    return 1 if nen == "Linux" else HE_SO_THOI_HAN_NEN_KHAC


BIEN_KENH_HET_HAN = "CI_DUONG_NHANH_KENH_HET_HAN"


def ghi_dau_het_han(e):
    """Ghi dau het han `DAU_HET_HAN <lenh> <giay>` vao KENH RIENG ma tien trinh cha cap qua `BIEN_KENH_HET_HAN` (tep chi
    harness doc; wp1599 r2: van ban dau ra cua ca khong gia duoc dau — F14 — va ca doi/dong stderr khong lam mat dau — F13), roi
    in them ra stderr cua he dieu hanh de nguoi doc log thay. Ghi stderr hong thi bo qua: ngoai le het han goc van di len."""
    lenh = e.cmd[0] if isinstance(e.cmd, (list, tuple)) and e.cmd else e.cmd
    dong = f"{DAU_HET_HAN} {Path(str(lenh)).name} {e.timeout}"
    kenh = os.environ.get(BIEN_KENH_HET_HAN)
    if kenh:
        with open(kenh, "a", encoding="utf-8", errors="replace") as f:   # r3: ten lenh co surrogate khong duoc nem thay het han
            f.write(dong + "\n")
            f.flush()
            os.fsync(f.fileno())
    try:
        os.write(2, f"\n{dong}\n".encode("utf-8", "replace"))
    except OSError:
        pass


def _boc_han(goc, vi_tri):
    """Boc `goc` (`Popen.communicate`: han dung sau `input`; `Popen.wait`: han dung dau; `vi_tri` la chi so ay): nhan he so cho han tu khoa hoac theo vi
    tri; loi goi LONG trong cung luong (vd `communicate` goi `wait`) khong nhan lan hai; het han ghi dau roi di len."""
    def boc(self, *a, **kw):
        if getattr(_TRONG_BOC, "sau", 0):
            return goc(self, *a, **kw)
        he = he_so_nen(platform.system())
        a = list(a)
        if kw.get("timeout") is not None:
            kw["timeout"] = kw["timeout"] * he
        elif len(a) > vi_tri and a[vi_tri] is not None:
            a[vi_tri] = a[vi_tri] * he
        _TRONG_BOC.sau = 1
        try:
            return goc(self, *a, **kw)
        except subprocess.TimeoutExpired as e:
            ghi_dau_het_han(e)
            raise
        finally:
            _TRONG_BOC.sau = 0
    boc._wp1599_goc = goc
    return boc


def cai_chinh_sach_han():
    """Cai chinh sach han cho tien trinh nay, DUNG MOT lan (cai lai thi bo qua — boc chong la nhan he so hai lan)."""
    for ten, vi_tri in (("communicate", 1), ("wait", 0)):
        if getattr(getattr(subprocess.Popen, ten), "_wp1599_goc", None) is None:
            setattr(subprocess.Popen, ten, _boc_han(getattr(_GOC_POPEN, ten), vi_tri))


def tom_tat_dau_ra(ra, het_han=()):
    """Dong tom tat cua mot luot dot bien: dau het han tu KENH (neu co) dung DAU, khong bi cat; khong co thi dong cuoi cua duoi."""
    return list(het_han)[:1] or ra[-200:].strip().splitlines()[-1:] or [""]


def chay_con(ten_ca, cay, thoi_han=120):
    """(rc, dau ra, cac dong dau het han doc tu KENH). Han ngoai het thi rc la None va kenh co them dong `ngoai` (wp1599 r2, F12)."""
    thoi_han = han_ca(ten_ca, thoi_han)   # han Linux; nen khac do chinh sach `cai_chinh_sach_han` nhan
    fd, kenh = tempfile.mkstemp(prefix="cdn_het_han_")
    os.close(fd)
    env = dict(os.environ, CI_DUONG_NHANH_CAY=str(cay), PYTHONDONTWRITEBYTECODE="1", **{BIEN_KENH_HET_HAN: kenh})
    try:
        try:
            r = subprocess.run([sys.executable, "-B", str(HERE / "ci_duong_nhanh_test.py"),
                                "--nguon-test", str(Path(cay) / "ops" / "ci_duong_nhanh_test.py"), "--mot-ca", ten_ca],
                               capture_output=True, env=env, timeout=thoi_han)
            rc, ra, ngoai = r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace"), []
        except subprocess.TimeoutExpired as e:
            rc, ra = None, ((e.stdout or b"") + (e.stderr or b"")).decode("utf-8", "replace")
            ngoai = [f"{DAU_HET_HAN} ngoai {ten_ca} {e.timeout}"]
        het = ngoai + [d for d in Path(kenh).read_text(encoding="utf-8", errors="replace").splitlines() if d.strip()]
    finally:
        os.unlink(kenh)
    return rc, ra, het


# ---------------------------------------------------------------- wp1975: cong cu bien_dich_py311
def _nap_bd():
    spec = importlib.util.spec_from_file_location("bien_dich_py311_duoi_do", CAY / "ops" / "bien_dich_py311.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _chay_bd(ham, *a, **k):
    ra = io.StringIO()
    with contextlib.redirect_stdout(ra):
        rc = ham(*a, **k)
    return rc, ra.getvalue()


def _kho_bd(goc, tep):
    subprocess.run(["git", "init", "-q", str(goc)], check=True, capture_output=True)
    for duong, noi_dung in tep.items():
        (goc / duong).parent.mkdir(parents=True, exist_ok=True)
        (goc / duong).write_bytes(noi_dung if isinstance(noi_dung, bytes) else noi_dung.encode("utf-8"))
    subprocess.run(["git", "-C", str(goc), "add", "-f", "."], check=True, capture_output=True)


_KD = "KHÔNG ĐO ĐƯỢC: "


@ca
def t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua():
    """B2, B3: moi `.py` duoi hai vung tru ho so luu; hong thi neu ten; khong do duoc thi rc rieng, khong bao gio xanh.
    Thong bao so NGUYEN VAN (tru phan loi cua trinh bien dich): so mot phan thi dot bien cat chuoi van song."""
    m, hong, tot = _nap_bd(), "x = (\n", "x = 1\n"
    nen = {".claude/dev/a.py": tot, "ops/b.py": tot}
    kho_luu = ("acceptance", "evidence", "land", "reviews", "specs")
    with tempfile.TemporaryDirectory(prefix="bd311_") as tam:
        def do(ten, tep, phien_ban=(3, 11, 9, "final", 0)):
            goc = Path(tam) / ten
            _kho_bd(goc, tep)
            return _chay_bd(m.main, str(goc), phien_ban)

        def tong_ket(ra, dat, tat, ds_hong):
            dong = ra.splitlines()
            return dong[-1:] == [f"bien_dich_py311: {dat}/{tat}"] and len(dong) == 1 + len(ds_hong) and all(
                x.startswith(f"HỎNG {d}: {loai}: ") and len(x) > len(f"HỎNG {d}: {loai}: ") for x, (d, loai) in zip(dong, ds_hong))
        ngoai = {**{f"ops/{x}/h.py": hong for x in kho_luu}, "scripts/n.py": hong, "ops/ghi.md": hong, "ops/copy": hong, "ops/a.pyi": hong,
                 "ops/hoa.PY": hong, "ops/reviews/sau/h.py": hong, "opsx/n.py": hong, ".claude/n.py": hong, "goc.py": hong}
        trong = {**{f"ops/{x}_moi/t.py": tot for x in kho_luu}, "ops/sâu/đỏ.py": tot, "ops/hai\ndong.py": tot,
                 "ops/bom.py": b"\xef\xbb\xbfx = 1\n", "ops/latin.py": b"# -*- coding: latin-1 -*-\nx = '\xe9'\n",
                 "ops/crlf.py": b"x = 1\r\ny = 2\r\n", "ops/rong.py": b"", "ops/co dau cach.py": tot, "ops/nem.py": "raise RuntimeError('da chay')\n"}
        if os.name == "nt":
            trong.pop("ops/hai\ndong.py")
        rc, ra = do("sach", {**nen, **ngoai, **trong})
        n = len(nen) + len(trong)
        bang(rc == 0 and tong_ket(ra, n, n, []), f"cay sach: rc={rc} {ra!r}")
        thay = {str(x.relative_to(Path(tam) / "sach")).replace(os.sep, "/") for x in (Path(tam) / "sach").rglob("*")
                if x.is_file() and ".git" not in x.relative_to(Path(tam) / "sach").parts}
        bang(thay == set(nen) | set(ngoai) | set(trong), f"cong cu khong duoc ghi tep nao (ke ca .pyc): {sorted(thay)}")
        # Ma tran DUONG DAN x KIEU HONG: moi duong dan phai duoc do, moi kieu hong phai bi bat.
        kieu = {"dong_dau": hong, "dong_sau": tot * 40 + hong + tot, "dong_cuoi": tot * 40 + "y = (", "chi_khi_bien_dich_du": tot + "return 1\n",
                "thut_le": tot + "  y = 2\n", "ky_tu_rong": b"x = 1\n\0", "ma_hoa_sai": b"x = '\xff'\n"}
        duong_dan = [".claude/dev/c.py", ".claude/dev/sau/c.py", ".claude/dev/ops/reviews/c.py", "ops/c.py", "ops/thu_muc_moi/c.py", "ops/sâu/đỏ.py",
                     "ops/.an.py", "ops/.an/c.py", "ops/sub/ops/reviews/c.py", "ops/sub/specs/c.py", "ops/reviews.py", "ops/co dau cach.py",
                     "ops/__init__.py", "ops/c_test.py", "ops/x.y.py"]
        ds = [(d, f"d{i}", {**nen, d: hong}) for i, d in enumerate(duong_dan)] + [("ops/k.py", k, {**nen, "ops/k.py": v}) for k, v in kieu.items()]
        for duong, ten, tep in ds:
            rc, ra = do("hong_" + ten, tep)
            loai = "IndentationError" if ten == "thut_le" else "SyntaxError"
            bang(rc == 1 and any(tong_ket(ra, 2, 3, [(duong, x)]) for x in {loai, "ValueError" if ten == "ky_tu_rong" else loai}),
                 f"{ten} {duong}: rc={rc} {ra!r}")
        that = compile

        def tran(nguon, ten, *a, **k):
            if ten == "ops/c.py":
                raise RecursionError("qua sau")
            return that(nguon, ten, *a, **k)
        with mock.patch.object(m, "compile", tran, create=True):
            try:
                rc, ra = do("nhieu", {**nen, "ops/c.py": tot, "ops/d.py": hong, "ops/e.py": tot})
            except RecursionError:
                rc, ra = None, "nem ra ngoai"
        bang(rc == 1 and tong_ket(ra, 3, 5, [("ops/c.py", "RecursionError"), ("ops/d.py", "SyntaxError")])
             and "HỎNG ops/c.py: RecursionError: qua sau" in ra.splitlines(),
             f"mot tep hong khong duoc lam mat ket qua tep sau: rc={rc} {ra!r}")
        goc = Path(tam) / "chua_theo_doi"
        _kho_bd(goc, nen)
        (goc / "ops/nhap.py").write_text(hong, encoding="utf-8")
        cu = os.getcwd()
        try:
            os.chdir(goc)
            rc, ra = _chay_bd(m.main, phien_ban=(3, 11))
        finally:
            os.chdir(cu)
        bang(rc == 0 and tong_ket(ra, 2, 2, []), f"goc mac dinh la thu muc dang dung, tep chua theo doi khong thuoc tap do: rc={rc} {ra!r}")
        (goc / "ops/b.py").unlink()
        rc, ra = _chay_bd(m.main, str(goc), (3, 11))
        bang(rc == 1 and tong_ket(ra, 1, 2, [("ops/b.py", "FileNotFoundError")]), f"tep trong index ma mat khoi cay: rc={rc} {ra!r}")
        for ban in ((3, 10), (3, 12), (3, 13), (3, 14), (4, 11), (2, 11)):
            rc, ra = do("sai_ban%d_%d" % ban, nen, (*ban, 9, "final", 0))
            bang(rc == 2 and ra == f"{_KD}cần Python 3.11, đang chạy {ban[0]}.{ban[1]}\n", f"sai phien ban {ban}: rc={rc} {ra!r}")
        for i, (duong, thieu) in enumerate(zip((".claude/dev/ops/a.py", "ops/b.py"), ("ops/", ".claude/dev/"))):
            rc, ra = do(f"thieu{i}", {duong: tot})
            bang(rc == 2 and ra == f"{_KD}không có tệp .py nào dưới ['{thieu}']\n", f"thieu mot vung: rc={rc} {ra!r}")
        goi = []
        for loi in (subprocess.CalledProcessError(128, "git"), subprocess.TimeoutExpired("git", 60), FileNotFoundError("git"), UnicodeDecodeError):
            def git_hong(lenh, **k):
                goi.append((lenh, k))
                if loi is UnicodeDecodeError:
                    return types.SimpleNamespace(returncode=0, stdout=b"ops/\xff.py\0")
                raise loi
            with mock.patch.object(m.subprocess, "run", git_hong):
                try:
                    rc, ra = _chay_bd(m.main, "/goc", (3, 11))
                except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
                    rc, ra = None, "nem ra ngoai"
            ten = loi.__name__ if isinstance(loi, type) else type(loi).__name__
            bang(rc == 2 and ra == f"{_KD}git ls-files lỗi: {ten}\n", f"git loi {ten}: rc={rc} {ra!r}")
        bang(goi[0] == (["git", "-C", "/goc", "ls-files", "-z", "--", ".claude/dev/", "ops/"], {"capture_output": True, "check": True, "timeout": 60}),
             f"lenh git sai: {goi[0]}")


@ca
def t1975b_goi_dung_python_311_va_khong_nuot_loi():
    """B1, B3: tien trinh con chay bang chinh `PY311`; thieu bien, khong chay duoc, qua han hay ma la deu la khong do duoc."""
    m, goi = _nap_bd(), []

    def gia(ket, ra=b""):
        def chay(lenh, **k):
            goi.append((lenh, k))
            if isinstance(ket, Exception):
                raise ket
            return types.SimpleNamespace(returncode=ket, stdout=ra)
        return chay
    with mock.patch.object(m.subprocess, "run", gia(0)):
        rc, ra = _chay_bd(m.goi_311, {})
    bang(rc == 2 and ra == f"{_KD}thiếu biến PY311\n" and not goi, f"thieu PY311: rc={rc} {ra!r} {goi}")
    du, thieu = b"bien_dich_py311: 5/5\n", "HỎNG a\nbien_dich_py311: 4/5\n".encode()
    vang, lech = ", dòng tổng kết vắng mặt\n", ", dòng tổng kết không khớp\n"
    for ket, dong, muon, duoi in (
            (0, du, 0, ""), (1, thieu, 1, ""), (0, b"bien_dich_py311: 1/1\n", 0, ""), (0, b"\xff\n" + du, 0, ""),
            (1, b"bien_dich_py311: 0/5\n", 1, ""),
            (2, b"", 2, vang), (0, b"", 2, vang), (1, b"", 2, vang), (0, b"--con\n", 2, vang), (0, du + b"them\n", 2, vang),
            (0, b"x" + du, 2, vang), (0, thieu, 2, lech), (1, du, 2, lech), (5, du, 2, lech), (-9, du, 2, lech),
            (0, b"bien_dich_py311: 0/0\n", 2, lech)):
        with mock.patch.object(m.subprocess, "run", gia(ket, dong)):
            rc, ra = _chay_bd(m.goi_311, {"PY311": "/py311"})
        muon_ra = dong.decode("utf-8", "replace") + (f"{_KD}tiến trình con rc={ket}{duoi}" if duoi else "")
        bang(rc == muon and ra == muon_ra, f"con tra {ket!r} {dong!r}: muon {muon} {muon_ra!r}, duoc {rc} {ra!r}")
    for loi in (FileNotFoundError("x"), PermissionError("x"), subprocess.TimeoutExpired("x", 1)):
        with mock.patch.object(m.subprocess, "run", gia(loi)):
            try:
                rc, ra = _chay_bd(m.goi_311, {"PY311": "/py311"})
            except (OSError, subprocess.TimeoutExpired):
                rc, ra = None, "nem ra ngoai"
        bang(rc == 2 and ra == f"{_KD}không chạy được PY311: {type(loi).__name__}\n", f"khong chay duoc: rc={rc} {ra!r}")
    lenh, k = goi[0]
    bang(lenh == ["/py311", "-I", "-B", os.path.abspath(m.__file__), "--con"] and k == {"stdout": subprocess.PIPE, "timeout": 300},
         f"lenh con sai: {lenh} {k}")


@ca
def t1975d_diem_vao_that_va_khong_nap_tep_trong_ops():
    """B1, B3: chay tep THAT qua diem vao, trong kho co `ops/re.py`, `ops/subprocess.py` tu thoat rc xanh: khong tep nao duoc nap."""
    import runpy
    doc_hai, tot, cong_cu = "print('DA_NAP')\nraise SystemExit(0)\n", "x = 1\n", CAY / "ops" / "bien_dich_py311.py"
    with tempfile.TemporaryDirectory(prefix="bd311v_") as tam:
        goc = Path(tam)
        _kho_bd(goc, {".claude/dev/a.py": tot, "ops/re.py": doc_hai, "ops/subprocess.py": doc_hai, "ops/hong.py": "x = (\n",
                      "ops/bien_dich_py311.py": cong_cu.read_text(encoding="utf-8")})

        def chay(them, py311):
            env = {k: v for k, v in os.environ.items() if k != "PY311"} | ({"PY311": py311} if py311 else {})
            p = subprocess.run([sys.executable, "-I", "-B", "ops/bien_dich_py311.py", *them], cwd=goc, env=env, capture_output=True, timeout=60)
            return p.returncode, p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")
        do_that = (1, "bien_dich_py311: 4/5") if sys.version_info[:2] == (3, 11) else (2, "cần Python 3.11")
        for them, py311, (muon, dau) in (([], None, (2, "thiếu biến PY311")), ([], sys.executable, do_that), (["--con"], None, do_that)):
            rc, ra = chay(them, py311)
            bang(rc == muon and dau in ra and "DA_NAP" not in ra, f"diem vao {them} PY311={bool(py311)}: rc={rc} {ra!r}")
    # Console khong phai UTF-8 (Windows cp1258): diem vao phai ep ca hai luong truoc khi in.
    kho, luong = io.BytesIO(), []
    for noi in (kho, io.BytesIO()):
        luong.append(io.TextIOWrapper(noi, encoding="ascii", errors="strict"))
    env = {k: v for k, v in os.environ.items() if k != "PY311"}
    with mock.patch.object(sys, "stdout", luong[0]), mock.patch.object(sys, "stderr", luong[1]), \
            mock.patch.object(sys, "argv", ["x"]), mock.patch.dict(os.environ, env, clear=True):
        try:
            runpy.run_path(str(cong_cu), run_name="__main__")
            ma = None
        except SystemExit as e:
            ma = e.code
        except UnicodeEncodeError:
            ma = "UnicodeEncodeError"
    luong[0].flush()
    bang(ma == 2 and kho.getvalue().decode("utf-8").splitlines() == [f"{_KD}thiếu biến PY311"], f"console ascii: {ma} {kho.getvalue()!r}")
    bang(all(x.encoding.lower() == "utf-8" and x.errors == "backslashreplace" for x in luong), "hai luong phai la utf-8 + backslashreplace")


@ca
def t1975c_ci_co_hai_buoc_python_311():
    """B4: hai buoc lien nhau truoc codex credential selftest, chi Linux, khong doi Python cua cac buoc sau."""
    ds = buoc(doc_wf(), "gate")
    ten = [ten_buoc(b) for b in ds]
    cai, do, sau = "cài Python 3.11 cho bước biên dịch", "bien dich Python 3.11 (.claude/dev, ops)", "codex credential selftest (packet #300)"
    bang(ten.count(cai) == 1 and ten.count(do) == 1 and ten[ten.index(cai):ten.index(cai) + 3] == [cai, do, sau], f"thu tu buoc sai: {ten}")
    a, b = ds[ten.index(cai)], ds[ten.index(do)]
    dk = "runner.os == 'Linux' && " + FAST
    bang(chuan_hoa_if(a.get("if")) == dk and chuan_hoa_if(b.get("if")) == dk, f"`if:` sai: {a.get('if')!r} {b.get('if')!r}")
    bang(a.get("uses") == "actions/setup-python@v5" and a.get("id") == "py311", f"buoc cai sai: {a}")
    bang(a.get("with") == {"python-version": "3.11", "update-environment": False}, f"with sai: {a.get('with')}")
    bang(b.get("env") == {"PY311": "${{ steps.py311.outputs.python-path }}"} and b.get("run") == "python -I ops/bien_dich_py311.py", f"buoc do sai: {b}")
    bang(not any("continue-on-error" in x for x in (a, b)), "buoc 3.11 khong duoc nuot loi")


LA_PHU_THUOC = (".claude/dev/launcher.py", ".claude/dev/launcher_test.py", ".github/workflows/ci.yml")

@ca
def t2151a_launcher_chay_khi_pr_cham_launcher():
    f = nap_module().phan_loai_launcher
    pr = lambda doi, dich="master", mac_dinh="master": f("pull_request", doi, dich, mac_dinh)
    for doi in ({"scripts/tl.py", "ops/land/x.yaml"}, {".claude/dev/launcher_test.py.bak"}, {"x/.claude/dev/launcher.py"}):
        bang(pr(doi)[0] == "bo_qua", f"PR vao nhanh mac dinh khong cham launcher phai bo_qua: {doi}")
    for p in LA_PHU_THUOC:
        kq, ly = pr({"scripts/tl.py", p})
        bang(kq == "chay" and p in ly, f"PR cham {p!r} phai chay va neu ten tep: {kq!r} {ly!r}")
    for doi in ({LA_PHU_THUOC[0]}, set(), None):
        bang(f("push", doi)[0] == "bo_qua", f"push: launcher-windows.yml da do, phai bo_qua (diff={doi!r})")
    for doi in (None, set(), {"scripts/../x"}, {b"x"}):
        bang(pr(doi)[0] == "chay", f"PR diff={doi!r}: phai chay (fail-closed)")
    for dich, mac_dinh in (("mission/1/x", "master"), ("", "master"), (None, "master"), ("master", None), (None, None), ("", "")):
        bang(pr({"scripts/tl.py"}, dich, mac_dinh)[0] == "chay", f"nhanh dich {dich!r}, mac dinh {mac_dinh!r}: khong do voi nhanh mac dinh, phai chay")
    for sk in ("workflow_dispatch", "schedule", ""):
        bang(f(sk, {"scripts/tl.py"}, "master", "master")[0] == "chay", f"su_kien={sk!r}: khong phai run PR, phai chay")


@ca
def t2151c_launcher_xuyen_suot_main_output_if():
    """Diff that qua `main` toi `GITHUB_OUTPUT` toi dieu kien cua buoc (chuoi `if:` do y12 khoa). Ky vong viet tay, doc lap voi `packet_loop`."""
    m = nap_module()
    def buoc_chay(env, chay):
        rc, out, _log, _bong = main_bong(m, env, chay)
        kv = dict(x.split("=", 1) for x in out.decode().splitlines())
        bang(rc == 0 and "launcher" in kv, f"main phai ghi output launcher: rc={rc} {out!r}")
        return kv["launcher"] != "bo_qua" and kv["che_do"] != "duong_nhanh"
    pr = lambda *ten, **kw: (env_pr(), chay_gia_bong(out=nul(*ten), dong_gop=nul(*ten), **kw))
    tay = lambda *ten, **kw: (env_pr("workflow_dispatch", dau="", CI_DUONG_NHANH_NHANH_MAC_DINH="master", **kw), chay_gia_bong(out=nul(*ten), merge_ref=nul(*ten)))
    luoi = [(f"{sk} {them} {p}", f(*them, p), True) for p in LA_PHU_THUOC for them in ((), ("ops/land/x.yaml",), ("CLAUDE.md", "scripts/tl.py")) for sk, f in (("pr", pr), ("dispatch", tay))]
    luoi += [("pr ngoai tap", pr("scripts/tl.py", "CLAUDE.md"), False), ("pr toan ho so", pr("ops/land/x.yaml"), False),
             ("pr vao nhanh khac", (env_pr(CI_DUONG_NHANH_NHANH_DICH="mission/1/x"), pr("scripts/tl.py")[1]), True), ("dispatch ngoai tap", tay("scripts/tl.py"), True),
             ("dispatch toan ho so", tay("ops/land/x.yaml"), False),   # run lan nhanh khong co G5: K2b chan neu PR khong toan ho so
             ("pr khong do duoc", pr(LA_PHU_THUOC[0], rc=128), True), ("dispatch day_du", tay("scripts/tl.py", CI_DUONG_NHANH_CHE_DO_VAO="day_du"), True),
             ("push", (env_pr("push", dau=""), chay_gia_bong(out=nul(LA_PHU_THUOC[0]), merge_ref=nul(LA_PHU_THUOC[0]))), False)]
    for ten, (env, chay), mong in luoi:
        bang(buoc_chay(env, chay) is mong, f"{ten}: buoc launcher phai {'chay' if mong else 'nghi'}")


@ca
def t2151b_hai_buoc_launcher_cuoi_job_gate():
    """Khoa DUNG hai buoc cua packet trong `gate`: hai buoc cuoi, lien nhau, cai Python roi chay tron bo. Khong doi chieu voi `launcher-windows.yml`."""
    wf = doc_wf()
    cai, b = buoc(wf, "gate")[-2:]
    bang("if" not in wf["jobs"]["gate"], "job `gate` khong duoc mang `if:`")
    bang([ten_buoc(cai), ten_buoc(b)] == ["cài Python 3.11 cho launcher_test", "launcher_test tron bo (Python 3.11, PR cham launcher)"], "hai buoc launcher phai dung CUOI, cai truoc chay sau")
    bang(cai["uses"] == "actions/setup-python@v5" and cai["with"] == {"python-version": "3.11"}, f"buoc ap cuoi phai cai Python 3.11: {cai}")
    bang(b["run"].splitlines() == ["python -m pip install --quiet PyYAML==6.0.5 jsonschema==4.26.0", "python .claude/dev/launcher_test.py"],
         f"buoc cuoi phai chay tron launcher_test: {b['run']!r}")
    bang(cai["if"] == b["if"] and set(cai) == {"name", "if", "uses", "with"} and set(b) == {"name", "if", "shell", "env", "run"}, "hai buoc phai cung `if:` va khong co khoa la")
    bang(b["env"] == dict.fromkeys(wf["jobs"]["gate"]["env"], ""), "moi bien env cua job phai dat RONG o buoc launcher")


# wp-ci-nghi-buoc. HAI BANG VIET TAY cua bo test (khong doc tu ma duoi do): the -> buoc cua ci.yml mang the ay; the -> moi tien to tep ma selftest ay doc.
NGHI_BUOC = {
    "phan_loai": {("gate-ops", "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)")}, "bien_nhan": {("gate-ops", "bien-nhan v2 selftest")},
    "lease": {("gate-ops", "lease-publish selftest (đo lại setup sau G5)")}, "vong_doi_gate": {("gate-ops", "bo ca gate chay TRONG cgroup duoc uy quyen (Linux)")},
    "eol": {("gate", "eol-policy selftest")}, "tl": {("gate", "tl selftest (luot PR — khong sinh bang chung)")},
    "phat_hanh": {("gate", "bundled-fragment check (topology gói)"), ("gate", "golden-test"), ("gate", "determinism-audit strict"),
                  ("gate", "ci-phamvi selftest (phan chung — cong co rang)")}}
NGHI_THU_TU = ("phan_loai", "bien_nhan", "lease", "vong_doi_gate", "eol", "phat_hanh", "tl")
NGHI_HET, NGHI_CHAM_SCRIPTS = f",{','.join(NGHI_THU_TU)},", ",phan_loai,bien_nhan,lease,vong_doi_gate,"
NGHI_CHAM_HO_SO = NGHI_HET.replace(",phan_loai,", ",")
NGHI_CHAM_DOCS, NGHI_CHAM_SPECS = NGHI_CHAM_HO_SO.replace(",tl,", ","), NGHI_CHAM_HO_SO.replace(",lease,", ",")
NGHI_T16 = {"hoso": NGHI_CHAM_HO_SO, "ma": NGHI_CHAM_SCRIPTS, "schedule": ""}
NGHI_TEP_CHUNG = (".github/workflows/ci.yml", "ops/cai_", "ops/ci_duong_nhanh.py", "ops/cong_cu.", ".gitattributes", ".gitignore")
_NG_GOI = """scripts/ references/ templates/ agents/ .github/checks/ VERSION SKILL.md CHANGELOG.md requirements tl-setup tra_luat_config RELEASE_MANIFEST.json
    .gitattributes .editorconfig .gitignore AGENTS.md CONTEXT.md INSTALL.md README.md""".split()
NGHI_TEP = {
    "phan_loai": """ops/ci_duong_nhanh ops/lease_publish .github/workflows/ .claude/dev/packet_loop .claude/dev/ci_dang_ky_test.py ops/kiem_ho_so_land
        ops/land_evidence_nguon ops/cong_cu_test.py ops/bash_nen.py .claude/dev/launcher.py ops/bien_dich_py311.py .githooks/eol_policy.py
        docs/ references/ CHANGELOG.md SKILL.md CLAUDE.md CONTEXT.md ops/land/ ops/leases/ ops/reviews/ ops/specs/""".split(),
    "bien_nhan": """ops/bien_nhan_v2 docs/PROTOCOL_DA_PHIEN.md AGENTS.md ops/KE_HOACH_THI_CONG_DA_PROVIDER.md .claude/dev/launcher.py ops/reviews/
        ops/land/pr933-wp929-provenance/""".split(),
    "lease": """ops/lease_publish ops/chay_lease_publish_test.sh ops/environment/ .github/workflows/ .claude/dev/launcher.py .claude/dev/launcher_test.py
        .claude/dev/packet_loop.py ops/bien_nhan_v2.py ops/bash_nen.py ops/NO_KY_THUAT.md AGENTS.md docs/PROTOCOL_DA_PHIEN.md
        ops/leases/ ops/reviews/ ops/prompts/ ops/specs/ ops/acceptance/wp1160-perf/""".split(),
    "vong_doi_gate": [".claude/dev/gate_lifecycle"], "eol": _NG_GOI + [".githooks/"], "phat_hanh": _NG_GOI,
    "tl": _NG_GOI + """docs/ rasoat/ CLAUDE.md .claude/agents/ .github/workflows/ .claude/dev/launcher.py .claude/dev/packet_loop.py ops/bash_nen.py ops/bien_nhan_v2.py
        ops/lease_publish""".split()}


def _ng_the(gia_tri):
    """Tap the doc ra bang dung phep `contains(nghi, ',the,')` ma dieu kien buoc dung, khong phan biet hoa thuong."""
    return {k for k in NGHI_THU_TU if f",{k}," in gia_tri.lower()}


@ca
def y17_buoc_nghi_khop_bang_hai_chieu():
    wf, thay, nhom = doc_wf(), {}, nap_module().NHOM_NGHI
    for job, cau in wf["jobs"].items():
        bang("nghi" not in str({k: v for k, v in cau.items() if k not in ("steps", "outputs")}), f"{job}: output `nghi` chi duoc dung o `if:` cap BUOC")
        for i, b in enumerate(cau.get("steps") or []):
            if ten_buoc(b) == "NGHI - in nhom selftest duoc nghi":   # noi dung khoa o y13; than chi in bien
                bang(b["run"] == 'echo "nhom selftest nghi vi PR khong cham (rong = chay het) = ${NGHI}"', f"{job}: than buoc in nhom nghi lech: {b['run']!r}")
                continue
            the = re.findall(r"!contains\(needs\.chuan-bi\.outputs\.nghi, ',([a-z_]+),'\)", str(b.get("if", "")))
            bang(len(the) == str({k: v for k, v in b.items() if k != "name"}).count("outputs.nghi") <= 1, f"{job}/{ten_buoc(b)}: `nghi` dung sai dang")
            for t in the:
                thay.setdefault(t, set()).add((job, ten_buoc(b)))
                goi = {x for x in re.findall(r"[\w./-]+\.(?:py|sh|ps1)", str(b.get("run", ""))) if (CAY / x).is_file() or (ROOT_THAT / x).is_file()}
                goi |= {x for m in re.findall(r"(?:\bimport|\s-m)\s+(\w+)", str(b.get("run", ""))) for x in (f"{g}/{m}.py" for g in ("ops", ".claude/dev", "scripts")) if (ROOT_THAT / x).is_file()}
                bang(goi and all(x.startswith(tuple(nhom.get(t, ())) + NGHI_TEP_CHUNG) for x in goi), f"{job}/{ten_buoc(b)}: tep buoc nay goi phai nam trong nhom {t!r}: {goi}")
                if any("cai_actionlint.sh" in (ROOT_THAT / x).read_text(encoding="utf-8") for x in goi if x.endswith(".sh")):   # no ghi GITHUB_PATH: buoc sau khong duoc an theo buoc co the nghi
                    bang(any(x.get("run") == "bash ops/cai_cong_cu.sh actionlint" and "nghi" not in str(x.get("if", "")) for x in cau["steps"][:i]),
                         f"{job}/{ten_buoc(b)}: buoc nay cai actionlint ma co the nghi, nen job phai tu cai truoc do, khong theo `nghi`")
    bang(thay == NGHI_BUOC and tuple(nhom) == NGHI_THU_TU, f"the <-> buoc lech bang: {thay} / {tuple(nhom)}")


@ca
def tng1_nhom_nghi_chi_khi_khong_cham():
    f = nap_module().phan_loai_nghi
    pr = lambda doi, dich="master", mac_dinh="master": f("pull_request", doi, dich, mac_dinh)
    that = {"requirements": "requirements.txt", "tl-setup": "tl-setup.cmd", "tra_luat_config": "tra_luat_config.example.json"}   # ten that: muc cap mot so BANG
    dai_dien = lambda p: that.get(p, p + "x" * p.endswith(("/", "_", ".")))
    for doi in ({"changelog.d/x.md", "ops/handoff/x.yaml"}, {"ops/handoff/" + p for t in NGHI_TEP.values() for p in map(dai_dien, t) if p not in NGHI_TEP_CHUNG}, {".claude/dev/agy_route.py", "ops/cong_cu_khac.py"}):
        bang(pr(doi)[0] == NGHI_HET, f"khong cham nhom nao thi moi nhom nghi, dung thu tu va dau phay: {pr(doi)}")
    for p in sorted({p for t in NGHI_TEP.values() for p in t}):
        gt, ly = pr({"changelog.d/x.md", dai_dien(p)})
        mong = set() if dai_dien(p).startswith(NGHI_TEP_CHUNG) else {t for t in NGHI_THU_TU if not dai_dien(p).startswith(tuple(NGHI_TEP[t]))}
        bang(_ng_the(gt) == mong and repr(dai_dien(p)) in ly, f"cham {p!r}: phai nghi dung {sorted(mong)} va neu ten tep, duoc {gt!r} {ly!r}")
    for p in map(dai_dien, NGHI_TEP_CHUNG):
        bang(pr({"changelog.d/x.md", p}) [0] == "" and p in pr({p})[1], f"cham {p!r} thi khong nhom nao duoc nghi")
    m = nap_module()
    for p in {"ops/land/zz-nen.md", *(d for thay, _, _ in DAU_DO.values() if isinstance(thay, dict) for d in thay), *(x + "x" for x in m.ALLOWLIST_TIEN_TO),
              *(x if "." in x else x + "/x.md" for x in m.TAI_LIEU_TRICH)}:   # cho `t56` dat dau do va cho no tim trich dan
        bang("phan_loai" not in _ng_the(pr({"changelog.d/x.md", p})[0]), f"cham {p!r}: selftest cua bo phan loai phai chay")
    for thu_muc in ("ops/", "ops/specs/", "ops/land/", "ops/reviews/", "ops/leases/", "docs/", ".claude/dev/"):   # luat Git cua thu muc con: dau do DO5 cua t56 mat rang
        for x in (".gitattributes", ".gitignore"):
            bang(pr({"changelog.d/x.md", thu_muc + x})[0] == "" and thu_muc + x in pr({thu_muc + x})[1], f"cham {thu_muc + x!r}: phai chay het")
        bang(pr({thu_muc + "x.gitattributes", thu_muc + ".gitignore.md"})[0] != "", f"ten chi gan giong o {thu_muc!r}: khong keo het")
    for la in ("LICENSE", "tools/x.py", "x/ops/lease_publish.py", ".mcp.json.txt", ".mcp.json_extra/a.py", "CLAUDE.md_x/a.py", "VERSION_extra/a.py", "requirements-dev.txt", "docs", "VERSION/a.py"):   # goi phat hanh nhan theo danh sach loai tru: muc cap mot la thi chay het
        bang(pr({"changelog.d/x.md", la})[0] == "" and la in pr({la})[1], f"muc cap mot la {la!r}: phai chay het")
    for doi in (None, set(), {"scripts/../x"}, {b"x"}, {"changelog.d/x.md", ""}):
        bang(pr(doi)[0] == "", f"PR diff={doi!r}: phai chay het (fail-closed)")
    for dich, mac_dinh in (("mission/1/x", "master"), ("", "master"), (None, "master"), ("master", None), (None, None), ("", "")):
        bang(pr({"changelog.d/x.md"}, dich, mac_dinh)[0] == "", f"nhanh dich {dich!r}, mac dinh {mac_dinh!r}: phai chay het")
    for sk in ("push", "workflow_dispatch", "schedule", ""):
        bang(f(sk, {"changelog.d/x.md"}, "master", "master")[0] == "", f"su_kien={sk!r}: phai chay het")


@ca
def tng2_nghi_xuyen_suot_main_toi_if():
    """Diff that qua `main` -> `GITHUB_OUTPUT` -> the cua buoc. Ky vong viet tay: tap nhom CHAY."""
    m, het = nap_module(), set(NGHI_THU_TU)
    pr = lambda *ten, **kw: (env_pr(), chay_gia_bong(out=nul(*ten), dong_gop=nul(*ten), **kw))
    for ten, (env, chay), mong in (
            ("tai lieu", pr("changelog.d/x.md"), set()), ("ho so land", pr("ops/land/x.yaml"), {"phan_loai"}), ("ho so review", pr("ops/reviews/x.yaml"), {"phan_loai", "bien_nhan", "lease"}),
            ("lease_publish", pr("ops/lease_publish.py"), {"phan_loai", "lease", "tl"}), ("scripts", pr("scripts/tl.py"), {"eol", "phat_hanh", "tl"}),
            ("protocol", pr("docs/PROTOCOL_DA_PHIEN.md"), {"phan_loai", "bien_nhan", "lease", "tl"}), ("ci.yml", pr(".github/workflows/ci.yml", "changelog.d/x.md"), het), ("bien_dich", pr("ops/bien_dich_py311.py"), {"phan_loai"}),
            ("don rasoat", pr("rasoat/x.md"), {"tl"}), ("nhanh khac", (env_pr(CI_DUONG_NHANH_NHANH_DICH="mission/1/x"), pr("changelog.d/x.md")[1]), het), ("khong do duoc", pr("changelog.d/x.md", rc=128), het),
            ("push", (env_pr("push", dau=""), chay_gia_bong(out=nul("changelog.d/x.md"), merge_ref=nul("changelog.d/x.md"))), het)):
        rc, out, _log, _bong = main_bong(m, env, chay)
        kv = dict(x.split("=", 1) for x in out.decode().splitlines())
        bang(rc == 0 and het - _ng_the(kv["nghi"]) == mong, f"{ten}: nhom phai chay {sorted(mong)}, output {kv.get('nghi')!r}")
    env, chay = pr("changelog.d/x.md")
    with mock.patch.object(m, "kiem_symlink_treo_ca_cay", lambda kho: ["treo"]):
        out = main_bong(m, env, chay)[1]
    bang(out.endswith(b"\nnghi=\n"), f"cay co symlink treo (t82 se do) thi khong nhom nao duoc nghi: {out!r}")


@ca
def tng3_nguon_hai_khong_tin_ma_cua_pr():
    """Chay THAT than shell cua buoc `nguon-hai` tren kho git tam: `cho_nghi=co` chi khi HEAD la merge cua dung head PR va diff khac rong, khong cham bo phan loai."""
    than = tim_buoc(doc_wf(), "chuan-bi", "nguon thu hai cua output nghi (shell, khong doc ma cua PR)")["run"]
    sys.path.insert(0, str(ROOT_THAT / "ops"))
    from bash_nen import tim_bash
    bash, chan_doan = tim_bash()
    bang(bash is not None, f"KHONG DO DUOC: khong co bash dung duoc ({chan_doan})")
    for ten, tep, dung_dau, mong in (("thuong", ["scripts/a.py"], True, True), ("ten gan giong", [".github/workflows/ci.yml.bak", "x/ops/ci_duong_nhanh.py"], True, True),
                                     ("bo phan loai", ["scripts/a.py", "ops/ci_duong_nhanh.py"], True, False), ("bo test", ["ops/ci_duong_nhanh_test.py"], True, False),
                                     ("ci.yml", [".github/workflows/ci.yml"], True, False), ("head la", ["scripts/a.py"], False, False), ("diff rong", [], True, False)):
        with tempfile.TemporaryDirectory(prefix="cdn_ng3_") as d:
            kho, ra = Path(d) / "kho", Path(d) / "out"
            kho.mkdir()
            ra.write_bytes(b"")
            g = lambda *a: subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@b", *a], cwd=kho, check=True, capture_output=True, text=True).stdout.strip()
            g("init", "-q", "-b", "master"); g("commit", "-q", "--allow-empty", "-m", "goc"); g("checkout", "-q", "-b", "pr")
            for t in tep:
                (kho / t).parent.mkdir(parents=True, exist_ok=True)
                (kho / t).write_text("x\n", encoding="utf-8")
            g("add", "-A"); g("commit", "-q", "--allow-empty", "-m", "pr"); dau = g("rev-parse", "HEAD")
            g("checkout", "-q", "master"); g("merge", "-q", "--no-ff", "-m", "gop", "pr")
            r = subprocess.run([bash, "-c", than], cwd=kho, capture_output=True, text=True,
                               env={**os.environ, "DAU": dau if dung_dau else "0" * 40, "GITHUB_OUTPUT": str(ra)})
            bang((ra.read_text() == "cho_nghi=co\n") is mong and (mong or ra.read_text() == ""), f"{ten}: mong cho_nghi={mong}, duoc {ra.read_text()!r} rc={r.returncode} {r.stderr[-200:]}")


def dung_cay_tam(thay):
    """Bản sao TỐI THIỂU của cây: chỉ những tệp mà các ca đọc. `thay` = {đường dẫn: văn bản mới}."""
    goc = Path(tempfile.mkdtemp(prefix="cdn_cay_"))
    try:
        for dp in ("ops/ci_duong_nhanh.py", "ops/ci_duong_nhanh_test.py", ".claude/dev/ci_dang_ky_test.py", "ops/lease_publish.py", DUONG_MANH,
                   TEP_THU_THAP, BD):
            (goc / dp).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT_THAT / dp, goc / dp)
        (goc / ".github/workflows").mkdir(parents=True, exist_ok=True)
        for tep in (ROOT_THAT / ".github/workflows").glob("*.yml"):
            shutil.copyfile(tep, goc / ".github/workflows" / tep.name)
        m = nap_so_dang_ky_tu(ROOT_THAT)
        song, _, _ = m["tim"](ROOT_THAT)
        for dp in song | {DA_NOI_MUC}:
            if not (goc / dp).exists():
                (goc / dp).parent.mkdir(parents=True, exist_ok=True)
                (goc / dp).write_text("# cho\n", encoding="utf-8")
        for dp, vb in thay.items():
            (goc / dp).write_text(vb, encoding="utf-8")
        return goc
    except Exception:
        shutil.rmtree(goc, ignore_errors=True)
        raise


def nap_so_dang_ky_tu(goc):
    import runpy
    return runpy.run_path(str(goc / ".claude" / "dev" / "ci_dang_ky_test.py"))


def doc(dp):
    return (ROOT_THAT / dp).read_text(encoding="utf-8")


def thay_mot(vb, cu, moi):
    n = vb.count(cu)
    if n != 1:
        raise RuntimeError(f"ha tang: neo dot bien phai xuat hien DUNG MOT lan, thay {n}: {cu[:70]!r}")
    kq = vb.replace(cu, moi)
    if kq == vb:
        raise RuntimeError("ha tang: dot bien khong doi gi")
    return kq


def thay_regex(vb, mau, moi, co=re.S):
    kq, n = re.subn(mau, moi, vb, count=0, flags=co)
    if n != 1:
        raise RuntimeError(f"ha tang: neo regex phai khop DUNG MOT lan, thay {n}: {mau[:70]!r}")
    return kq


MA, YML, DK = "ops/ci_duong_nhanh.py", ".github/workflows/ci.yml", ".claude/dev/ci_dang_ky_test.py"
TEST = "ops/ci_duong_nhanh_test.py"
LW = ".github/workflows/launcher-windows.yml"   # #1132: chi dot bien khoi concurrency
LP = "ops/lease_publish.py"   # chi dot bien PHAM VI bia mo ma docstring D2 khai (t21b), tren ban sao tam
BD = "ops/bien_dich_py311.py"   # wp1975: cong cu bien_dich_py311
TT_V2 = "ops/specs/wp1448-r2/do/thu_thap.py"   # wp1448: bo thu v2 — chi dot bien hai bo dem cua dong bong (t115)


def _test(cu, moi):
    return (TEST, lambda vb: thay_mot(vb, cu, moi))


def _ma(cu, moi):
    return (MA, lambda vb: thay_mot(vb, cu, moi))


def _lp(cu, moi):
    return (LP, lambda vb: thay_mot(vb, cu, moi))


def _bd(cu, moi):
    return (BD, lambda vb: thay_mot(vb, cu, moi))


def _tt(cu, moi):
    return (TT_V2, lambda vb: thay_mot(vb, cu, moi))


_T118, _T119 = ("t118_bong_phan_loai_loi_doc_ngu_canh_moi_la_khong_do_duoc",), ("t119_oracle_bon_oid_doc_lap_voi_dong_bong",)


def _yml(cu, moi):
    return (YML, lambda vb: thay_mot(vb, cu, moi))


def _lw(cu, moi):
    return (LW, lambda vb: thay_mot(vb, cu, moi))


_NEO_TREN = "        tren = frozenset({danh_tinh(goc)}) if goc == goc_cay else to_tien.pop(goc)\n"
IF_XOA = "        if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"
IF_GOI = "        if: ${{ !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"
IF_BO_TEST = "        if: ${{ runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',phan_loai,') }}\n"
TAT_CA_BUOC_GOLDEN = "      - name: golden-test\n" + IF_GOI
_T1967 = ("t1967_nen_chay_mot_lan_va_van_chan_giet",)
DOT_BIEN = [
    # (tên, (tệp, hàm biến đổi), (ca đích phải ĐỎ ...))
    ("noi_allowlist_them_scripts", _ma('"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", "scripts/")\nMAU_SHA'), ("t02_co_tep_ma_day_du",)),
    ("noi_allowlist_them_github", _ma('"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", ".github/")\nMAU_SHA'), ("t08_doi_workflow_hoac_bo_phan_loai_day_du",)),
    ("noi_allowlist_them_ops_tran", _ma('"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", "ops/")\nMAU_SHA'), ("t08_doi_workflow_hoac_bo_phan_loai_day_du",)),
    ("tien_to_khong_dau_gach", _ma('ALLOWLIST_TIEN_TO = ("ops/land/",', 'ALLOWLIST_TIEN_TO = ("ops/land",'), ("t09_ranh_gioi_tien_to",)),
    ("fail_open_khong_do_duoc", _ma("    if doi is None:\n        return DAY_DU,", "    if doi is None:\n        return DUONG_NHANH,"), ("t05_thieu_hoac_hong_sha_day_du",)),
    ("fail_open_rc_khong_kiem", _ma('    if getattr(r, "returncode", None) != 0:\n        return None\n    ra = ',
                                     '    if False:\n        return None\n    ra = '), ("t06_git_loi_hoac_dau_ra_hong_day_du",)),
    ("fail_open_bat_ngoai_le_bi_go", _ma("    except Exception:\n        return None\n    if getattr(r,",
                                          "    except ZeroDivisionError:\n        return None\n    if getattr(r,"), ("t06_git_loi_hoac_dau_ra_hong_day_du",)),
    ("fail_open_dau_ra_cut", _ma('    if ra and not bytes(ra).endswith(b"\\0"):\n        return None\n', ""), ("t06_git_loi_hoac_dau_ra_hong_day_du",)),
    ("fail_open_dau_ra_khong_phai_bytes", _ma("    if not isinstance(ra, (bytes, bytearray)):\n        return None\n", ""), ("t06_git_loi_hoac_dau_ra_hong_day_du",)),
    ("git_cho_su_kien_la_doc_diff", _ma('    if su_kien not in SU_KIEN_PHAN_LOAI:\n        return None\n', ''), ("t03_push_va_dispatch_khong_goi_git",)),
    ("git_cho_su_kien_la_phan_loai", _ma('    if su_kien not in SU_KIEN_PHAN_LOAI:\n        return None, f"su_kien=', '    if False:\n        return None, f"su_kien='), ("t03_push_va_dispatch_khong_goi_git",)),
    ("diff_rong_thanh_day_du", _ma("    if not doi:\n        return DUONG_NHANH,", "    if not doi:\n        return DAY_DU,"), ("t07_diff_rong_duong_nhanh_co_dong_log_rieng",)),
    ("hai_cham_thay_ba_cham", _ma('"-z", f"{goc}...{dau}"]', '"-z", f"{goc}..{dau}"]'), ("t11_ba_cham_khong_tinh_nhanh_dich_da_tien",)),
    ("bo_no_renames", _ma('"--name-only", "--no-renames", "-z"', '"--name-only", "-z"'), ("t12_doi_ten_ra_khoi_vung_ma_day_du",)),
    ("bo_z", _ma('"--no-renames", "-z", f"{goc}...{dau}"]', '"--no-renames", f"{goc}...{dau}"]'), ("t13_ten_tep_co_dau_van_duong_nhanh",)),
    ("bo_kiem_sha_toan_0", _ma("MAU_SHA.fullmatch(x) and x.strip(\"0\")", "MAU_SHA.fullmatch(x)"), ("t05_thieu_hoac_hong_sha_day_du",)),
    ("noi_kiem_sha_khong_du_40", _ma('MAU_SHA = re.compile(r"[0-9a-f]{40}")', 'MAU_SHA = re.compile(r"[0-9a-fA-F]{4,64}")'), ("t05_thieu_hoac_hong_sha_day_du",)),
    ("bo_kiem_len_ngoai_duong_dan", _ma('("", ".", "..")', '("", ".")'), ("t10a_duong_dan_len_ngoai_day_du",)),
    ("bo_kiem_thanh_phan_rong", _ma('("", ".", "..")', '(".", "..")'), ("t10b_thanh_phan_rong_day_du",)),
    ("bo_kiem_thanh_phan_cham", _ma('("", ".", "..")', '("", "..")'), ("t10c_thanh_phan_cham_day_du",)),
    ("bo_kiem_cheo_nguoc", _ma('or "\\\\" in duong:', ":"), ("t10d_dau_cheo_nguoc_day_du",)),
    ("bo_kiem_ky_tu_dieu_khien", _ma("    if any(ord(c) < 32 or ord(c) == 127 for c in duong):\n        return False\n", ""), ("t10e_ky_tu_dieu_khien_day_du",)),
    ("main_ghi_cung_duong_nhanh", _ma('f.write(f"che_do={che_do}\\n" + ', 'f.write("che_do=duong_nhanh\\n" + '), ("t16_main_ghi_output_dung_che_do",)),
    ("main_nuot_loi_thanh_duong_nhanh", _ma('che_do, ly_do = DAY_DU, f"DUONG_NHANH: LOI NOI BO', 'che_do, ly_do = DUONG_NHANH, f"DUONG_NHANH: LOI NOI BO'), ("t17_main_loi_noi_bo_fail_close",)),
    ("main_nuot_loi_ghi_output", _ma('        except OSError as e:\n            print(f"DUONG_NHANH: khong ghi duoc GITHUB_OUTPUT ({type(e).__name__}) - DO", file=sys.stderr)\n            return 1',
                                    '        except OSError:\n            return 0'), ("t18_main_khong_ghi_duoc_output_thi_do",)),
    ("kiem_re_khong_doi_khop", _ma("    if che_do != DUONG_NHANH:\n        lech = True\n", "    if False:\n        lech = True\n"), ("t19a_kiem_re_co_tep_ma_thi_do",)),
    ("kiem_re_bo_yaml", _ma("loi = (kiem_yaml(doi, kho) +", "loi = ([] +"), ("t20b_kiem_re_yaml_hong_do",)),
    ("kiem_re_bo_diff_check", _ma("kiem_diff_check(env, chay, kho) + kiem_nhi_phan(", "[] + kiem_nhi_phan("), ("t20c_kiem_re_dau_xung_dot_do",)),
    ("kiem_re_bo_lease", _ma("+ kiem_lease(doi, kho, chay, bay_gio, ra)", "+ []"), ("t20e_kiem_re_lease_con_han_loi_do",)),
    ("diff_check_bo_tinh_chinh_whitespace", _ma('"-c", CAU_HINH_WHITESPACE, "diff", "--check"', '"diff", "--check"'), ("t20d_kiem_re_khoang_trang_cuoi_dong_khong_do",)),
    ("diff_check_bo_check", _ma('"diff", "--check", "--no-renames"', '"diff", "--no-renames"'), ("t20c_kiem_re_dau_xung_dot_do",)),
    ("lease_het_han_coi_nhu_con_han", _ma("        het_han = han is not None and han <= bay_gio\n", "        het_han = False\n"), ("t21_kiem_lease_phan_biet_con_han_het_han_va_duoi_tep",)),
    ("lease_het_han_duoc_mien_kiem", _ma("        if het_han:\n            print(", "        if het_han:\n            continue\n            print("), ("t20f_kiem_re_lease_het_han_sai_schema_van_do",)),
    ("lease_bo_duoi_yml", _ma('x.startswith("ops/leases/") and x.endswith((".yaml", ".yml"))', 'x.startswith("ops/leases/") and x.endswith(".yaml")'), ("t20g_kiem_re_lease_duoi_yml_van_duoc_kiem",)),
    ("kiem_re_bo_ca_du_lieu", _ma("\n           + kiem_ca_du_lieu(kho, chay)\n", "\n"), ("t20a_kiem_re_ho_so_sach_dat",)),
    ("ca_du_lieu_bo_t27", _ma(',\n              "t27_canh_bao_trong_bien_nhan_phai_duoc_NANG_len_muc_luc")', ")"), ("t22_ca_du_lieu_thay_bo_lease_publish_selftest",)),
    ("ca_du_lieu_bo_qua_rc", _ma("    if getattr(r, \"returncode\", None) != 0:\n        cuoi = _dau_ra(r).strip().splitlines()[-3:]", "    if False:\n        cuoi = _dau_ra(r).strip().splitlines()[-3:]"), ("t22_ca_du_lieu_thay_bo_lease_publish_selftest",)),
    ("lease_han_hong_coi_la_het_han", _ma('        except ValueError:\n            return None\n        return han if', '        except ValueError:\n            return datetime(1970, 1, 1, tzinfo=timezone.utc)\n        return han if'), ("t21_kiem_lease_phan_biet_con_han_het_han_va_duoi_tep",)),
    ("lease_check_rc_khong_kiem", _ma('        if getattr(r, "returncode", None) != 0:\n            cuoi', '        if False:\n            cuoi'), ("t21_kiem_lease_phan_biet_con_han_het_han_va_duoi_tep",)),
    # ---- lop fixture-lease-phu-thuoc-actor-ci (luot 2): hai duong vao, moi duong mot chot
    ("test_bo_loc_actor_o_env_git", _test('if not k.startswith("GIT_") and k != "GITHUB_ACTOR"}\n', 'if not k.startswith("GIT_")}\n'), ("t23_fixture_sach_khong_phu_thuoc_actor_ci",)),
    ("test_bo_patch_dict_o_helper_fixture", _test('            with mock.patch.dict(os.environ, {k: v for k, v in os.environ.items() if k != "GITHUB_ACTOR"}, clear=True):\n', '            with contextlib.nullcontext():\n'), ("t23_fixture_sach_khong_phu_thuoc_actor_ci",)),
    # ---- lop chot-yaml-chi-do-su-hien-dien (luot 2): moi dang nuot loi o MOI buoc/job
    ("yml_nuot_loi_selftest_literal", _yml(IF_BO_TEST + "        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n", IF_BO_TEST + "        continue-on-error: true\n        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n"), ("y09_buoc_goi_test_cua_packet_khong_bi_bo",)),
    ("yml_nuot_loi_selftest_bieu_thuc_true", _yml(IF_BO_TEST + "        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n", IF_BO_TEST + "        continue-on-error: ${{ true }}\n        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n"), ("y09_buoc_goi_test_cua_packet_khong_bi_bo",)),
    ("yml_nuot_loi_selftest_bieu_thuc_dieu_kien", _yml(IF_BO_TEST + "        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n", IF_BO_TEST + "        continue-on-error: ${{ github.event_name == 'pull_request' }}\n        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n"), ("y09_buoc_goi_test_cua_packet_khong_bi_bo",)),
    ("yml_nuot_loi_buoc_nang_literal", _yml("      - name: golden-test\n" + IF_GOI, "      - name: golden-test\n" + IF_GOI + "        continue-on-error: true\n"), ("y10_khong_continue_on_error_ngoai_danh_sach_cho_phep",)),
    ("yml_nuot_loi_buoc_nang_chuoi", _yml("      - name: release-check full\n" + IF_XOA, "      - name: release-check full\n" + IF_XOA + "        continue-on-error: 'true'\n"), ("y10_khong_continue_on_error_ngoai_danh_sach_cho_phep",)),
    ("yml_nuot_loi_job_gate_registry", _yml("  gate-registry:\n    # packet #463", "  gate-registry:\n    continue-on-error: true\n    # packet #463"), ("y10_khong_continue_on_error_ngoai_danh_sach_cho_phep",)),
    ("yml_buoc_phan_loai_bieu_thuc", _yml("        id: phan-loai\n        continue-on-error: true\n", "        id: phan-loai\n        continue-on-error: ${{ true }}\n"), ("y10_khong_continue_on_error_ngoai_danh_sach_cho_phep",)),
    ("test_docstring_ghim_so_ca", _test("(đã trôi hai lượt " + "liền): nguồn", "(đã trôi hai lượt " + "liền; hien 43/55 ca): nguồn"), ("t98_docstring_khong_ghim_so_ca_va_khoang_ten",)),
    # ---- cross-review luot 15 (`bang-do-thieu-neo-va-thieu-kiem-ke`): MOI duong vao mot dot bien — tai lieu mat neo / chen so
    # khong neo (D1, D2 la hai dot bien cua HINT), roi go TUNG chot cua bo quet (moi chot do mot mau tu kiem cua ca dich)
    ("docstring_ti_le_D1_mat_neo", _ma("first-parent tính tới 1741e0a (lệnh", "first-parent tính tới HEAD (lệnh"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("docstring_ti_le_D2_mat_neo", _ma("không phải của kho: tại " + "3569472cb9 (119", "không phải của kho: tại HEAD (119"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("docstring_ham_mat_neo_nhi_phan", _ma("Hồ sơ không cần nhị phân (tại 3569472cb9: 0/1991", "Hồ sơ không cần nhị phân (master: 0/1991"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("docstring_ham_mat_neo_thoi_gian", _ma("~7 giay (do tai 3569472cb9,", "~7 giay (do tren may dev,"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("chu_thich_san_pham_so_khong_neo", _ma("TOI_DA_TEN_IN = 5\n", "TOI_DA_TEN_IN = 5\n# Kho co 119 tep lease.\n"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("docstring_test_mat_neo_kiem_ke", _test("(tai 7b8c856 kiem ke " + "theo tien to", "(tai luot 4 kiem ke " + "theo tien to"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("chu_thich_test_so_khong_neo", _test("\nclass SuDoGia(Exception):\n", "\n# Kho co 6/119 lease truot.\nclass SuDoGia(Exception):\n"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_chi_docstring_module", _test("(ast.Module, ast.ClassDef, " + "ast.FunctionDef, ast.AsyncFunctionDef)", "(ast.Module,)"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo", "t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam")),
    ("bo_quet_so_bo_chu_thich", _test("if tok.type == tokenize." + "COMMENT:", "if False:"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo", "t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam")),
    ("bo_quet_so_khong_tach_cau", _test("for cau in MAU_TACH_CAU." + "split(p)", "for cau in [p]"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo", "t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam")),
    ("bo_quet_so_chi_ti_le", _test("MAU_SO_TRONG_VAN = " + "re.compile(", 'MAU_SO_TRONG_VAN = ' + 're.compile(r"\\d{1,4}/\\d{1,4}") or re.compile('), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_neo_nhan_so_thuan", _test("(?=[0-9a-f]*[a-f])" + "(?=[0-9a-f]*[0-9])", "(?=[0-9a-f]*[0-9])"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    # ---- cross-review luot 16 (`bang-do-thieu-neo-va-thieu-kiem-ke`): moi duong vao/nhanh moi cua bo quet mot dot bien
    ("bo_quet_so_neo_khong_doi_chu_so", _test("(?=[0-9a-f]*[a-f])" + "(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}", "(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_tach_cau_bo_cham_phay", _test('MAU_TACH_CAU = re.compile(r"(?<=[.' + ';!?])', 'MAU_TACH_CAU = re.compile(r"(?<=[.!?])'), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_tach_doan_bo_gach", _test('|\\n[ \\t]*(?=' + '·\\s)")', '")'), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_bo_so_chu", _test("    so += [k.group() for k in MAU_SO_CHU_KHO" + ".finditer(cau)]\n", ""), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_chu_bo_mien_ca", _test("(?i)(?<!\\bca )" + "(?<!\\bcả )", "(?i)"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_thong_diep_bang", _test("cau_tai_lieu(nguon) + " + "cau_thong_bao(nguon)", "cau_tai_lieu(nguon)"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("docstring_test_so_chu_khong_neo", _test("    `.gitattributes` — PR ho so co them tep " + "nhu the duoi `ops/reviews/`", "    `.gitattributes` — master co ba tep nhu the; PR ho so co them tep nhu the duoi `ops/reviews/`"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("thong_diep_bang_mat_neo", _test("khong duoc chan oan (lop PR " + "ma D1", "khong duoc chan oan (do 8/63 lan merge; lop PR ma D1"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_so_bo_tep_test", _test('CAY / "ops" / "ci_duong_nhanh.py", CAY / "ops" / ' + '"ci_duong_nhanh_test.py")', 'CAY / "ops" / "ci_duong_nhanh.py",)'), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    # ---- luot 17 (executor, lop `bang-do-thieu-neo-va-thieu-kiem-ke`): duong vao A1 (dem/luong tu ve kho phai co neo de do lai)
    # va moi nhanh con lai cua bo quet thong bao (`do`/`đo`, chuoi thuong/f-string); nhanh tu-so/danh tu sinh o duoi `_lat_o`
    ("docstring_D1_gitattributes_dem_khong_neo", _ma("KHÔNG chặn `.gitattributes`: PR " + "hồ sơ có thêm", "KHÔNG chặn `.gitattributes`: master có 3 tệp như thế, do chính PR hồ sơ thêm vào. PR hồ sơ có thêm"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_thong_bao_bo_dau_do_co_dau", _test("(?:do|" + "đo) (", "(?:do) ("), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_thong_bao_bo_dau_do_khong_dau", _test("(?:do" + "|đo) (", "(?:đo) ("), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_thong_bao_bo_chuoi_thuong", _test("phan = [a] if isinstance(a, " + "ast.Constant) else", "phan = [] if isinstance(a, ast.Constant) else"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    ("bo_quet_thong_bao_bo_f_string", _test("list(a.values) if isinstance(a, " + "ast.JoinedStr) else []", "[] if isinstance(a, ast.JoinedStr) else []"), ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)),
    # ---- cross-review luot 16, lop `khang-dinh-dinh-tinh-rong-hon-phep-do`: (i) cau nhac nen CI khong nhan — moi nhanh mot dot bien
    ("docstring_D2_checkout_khang_dinh_tran", _ma("Trên CI, job `gate-ops` checkout " + "TOÀN BỘ lịch sử", "Checkout của Actions chỉ có ref của PR, không có các nhánh `ops/**`. Trên CI, job `gate-ops` checkout TOÀN BỘ lịch sử"), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_bo_github", _test('r"\\bGitHub\\b|' + '\\bActions\\b|', 'r"\\bActions\\b|'), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_bo_actions", _test('|\\bActions' + '\\b|actions/checkout|', '|actions/checkout|'), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_bo_checkout", _test('|actions/checkout' + '|\\b[Rr]uleset', '|\\b[Rr]uleset'), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_bo_ruleset", _test('actions/checkout|' + '\\b[Rr]uleset\\b")', 'actions/checkout")'), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_nhan_o_cau_khac", _test("if not (MAU_NHAN_BAO_DAM.search(" + "cau) or", "if not (MAU_NHAN_BAO_DAM.search(nguon) or"), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    ("bo_quet_nen_bo_tep_test", _test('for tep in (CAY / "ops" / "ci_duong_nhanh_test.py", ' + 'CAY / "ops" / "ci_duong_nhanh.py"):', 'for tep in (CAY / "ops" / "ci_duong_nhanh.py",):'), ("t98c_khang_dinh_ve_nen_ci_phai_mang_nhan_bao_dam",)),
    # (ii) pham vi quet khai rong hon ma: bia mo D2 — docstring noi rong ra, hoac `lease_publish` doi pham vi (ban sao tam)
    ("docstring_D2_pham_vi_ref_rong", _ma("trên mọi ref dưới `refs/heads` " + "và `refs/remotes`", "trên mọi REF cục bộ"), ("t21b_bia_mo_D2_doc_dung_pham_vi_ref_ma_docstring_khai",)),
    ("lease_publish_quet_ca_tag", _lp('"refs/heads", ' + '"refs/remotes")', '"refs/heads", "refs/remotes", "refs/tags")'), ("t21b_bia_mo_D2_doc_dung_pham_vi_ref_ma_docstring_khai",)),
    ("lease_publish_bo_refs_remotes", _lp('"refs/heads", ' + '"refs/remotes")', '"refs/heads")'), ("t21b_bia_mo_D2_doc_dung_pham_vi_ref_ma_docstring_khai",)),
    ("lease_publish_doc_ca_cay_lam_viec", _lp("cac_lease = _quet_lease_toan_kho(" + "root, doi_chieu_ref=False)", "cac_lease = _quet_lease_toan_kho(root, doi_chieu_ref=False) + [{\"lease\": __import__(\"yaml\").safe_load(x.read_text(encoding=\"utf-8\"))} for x in (root / \"ops\" / \"leases\").glob(\"*.yaml\")]"), ("t21b_bia_mo_D2_doc_dung_pham_vi_ref_ma_docstring_khai",)),
    # ---- lop dac-ta-bo-mat-kiem-du-lieu-ho-so (luot 2): thao tac GOI ca that
    ("ca_du_lieu_khong_goi_ham", _ma("m[ten]()", "m[ten]"), ("t22b_ca_du_lieu_phai_thuc_thi_tung_ca",)),
    ("ca_du_lieu_bo_t23", _ma('CA_DU_LIEU = ("t23_MOI_lease_THAT_trong_kho_phai_QUA", ', "CA_DU_LIEU = ("), ("t22b_ca_du_lieu_phai_thuc_thi_tung_ca",)),
    ("ca_du_lieu_bo_t26", _ma('"t26_moi_bien_nhan_review_phai_khop_BAM_tep_no_tro_toi",\n              ', ""), ("t22b_ca_du_lieu_phai_thuc_thi_tung_ca",)),
    ("ca_du_lieu_cwd_sai", _ma('"ops/lease_publish_test.py", *CA_DU_LIEU],\n                 cwd=kho,', '"ops/lease_publish_test.py", *CA_DU_LIEU],\n                 cwd=ROOT,'), ("t22b_ca_du_lieu_phai_thuc_thi_tung_ca",)),
    ("ca_du_lieu_nuot_ngoai_le_trong_con", _ma("m[ten]()", r"try:\n        m[ten]()\n    except AssertionError:\n        pass"), ("t22b_ca_du_lieu_phai_thuc_thi_tung_ca",)),
    # ---- lop chot-yaml-chi-do-su-hien-dien (luot 3): job tien nhiem va moi job
    ("yml_chuan_bi_if_false_literal", _yml("    timeout-minutes: 20\n    outputs:\n      os:", "    if: false\n    timeout-minutes: 20\n    outputs:\n      os:"), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_chuan_bi_if_false_bieu_thuc", _yml("    timeout-minutes: 20\n    outputs:\n      os:", "    if: ${{ false }}\n    timeout-minutes: 20\n    outputs:\n      os:"), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_chuan_bi_if_dieu_kien_su_kien", _yml("    timeout-minutes: 20\n    outputs:\n      os:", "    if: ${{ github.event_name == 'push' }}\n    timeout-minutes: 20\n    outputs:\n      os:"), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_chuan_bi_nuot_loi_cap_job", _yml("    timeout-minutes: 20\n    outputs:\n      os:", "    continue-on-error: true\n    timeout-minutes: 20\n    outputs:\n      os:"), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_gate_registry_if_false", _yml("  gate-registry:\n    # packet #463", "  gate-registry:\n    if: false\n    # packet #463"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    # ---- g4, tich hop #668: y11 so DUNG bieu thuc theo job (khong chi membership); khoa job moi o y12/y13
    ("yml_gop_if_doi_always", _yml("    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}\n", "    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ always() }}\n"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    ("yml_gop_bo_if", _yml("    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}\n", "    needs: [chuan-bi, gate-cong-cu]\n"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    # wp879: bo dieu kien ubuntu khoi `if` cua gom ⇒ luot windows-only gom DO oan vi thieu manh.
    ("yml_gop_if_bo_ubuntu", _yml("    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}\n", "    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() }}\n"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    ("yml_them_if_cung_bieu_thuc_vao_job_manh", _yml("  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n", "  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ !cancelled() }}\n"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    # wp892: bo `if:` duong nhanh cua job manh ⇒ PR ho so van dot du cac manh.
    # wp892 r2: nhung dang nam NGOAI hai ngoai le cua y04 — moi cai phai DO dung y04.
    ("y04_if_che_do_vao_job_gate", _yml("  gate:\n    needs: chuan-bi\n", "  gate:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("y04_if_che_do_vao_job_gom", _yml("    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() && contains(fromJson(needs.chuan-bi.outputs.os), 'ubuntu-latest') }}\n", "    needs: [chuan-bi, gate-cong-cu]\n    if: ${{ !cancelled() && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("y04_if_manh_doi_dang", _yml("  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n", "  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do == 'day_du' }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("y04_env_ten_khac", _yml("        env:\n          CONG_CU_TEST_GOP_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n", "        env:\n          CONG_CU_TEST_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("y04_env_them_khoa", _yml("        env:\n          CONG_CU_TEST_GOP_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n", "        env:\n          CONG_CU_TEST_GOP_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n          PHU: ${{ needs.chuan-bi.outputs.che_do }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    # Codex luot 1 P2: them KHOA vao map env SAN CO cua buoc manh (YAML hop le) — ban truoc tao khoa `env` trung, bi parser
    # tu choi truoc khi y04 kip do. Va `with:` mang che_do (YAML hop le) o buoc tai ve cua gom.
    ("y04_env_vao_buoc_khac", _yml("          CONG_CU_TEST_MANH_RA: manh/manh-${{ matrix.manh }}.txt\n", "          CONG_CU_TEST_MANH_RA: manh/manh-${{ matrix.manh }}.txt\n          CONG_CU_TEST_GOP_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("y04_with_che_do_buoc_tai_ve", _yml("          pattern: gate-cong-cu-manh-${{ matrix.os }}-*\n", "          pattern: gate-cong-cu-manh-${{ matrix.os }}-*\n          che-do: ${{ needs.chuan-bi.outputs.che_do }}\n"), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("yml_manh_bo_if_duong_nhanh", _yml("  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n", "  gate-cong-cu:\n    needs: chuan-bi\n"), ("y11_khong_job_nao_co_if_cap_job_ngoai_danh_sach_cho_phep",)),
    ("yml_them_if_false_vao_buoc_gom", _yml("      - name: G5 gom manh ban kinh dot bien (#668)\n", "      - name: G5 gom manh ban kinh dot bien (#668)\n        if: false\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_bot_manh_g5", _yml("  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n    strategy:\n      fail-fast: false\n      matrix:\n        os: ${{ fromJson(needs.chuan-bi.outputs.os) }}\n        manh: [0, 1, 2, 3, 4, 5, 6, 7]\n", "  gate-cong-cu:\n    needs: chuan-bi\n    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n    strategy:\n      fail-fast: false\n      matrix:\n        os: ${{ fromJson(needs.chuan-bi.outputs.os) }}\n        manh: [0, 1, 2, 3]\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_g5_gate_bo_env_ban_kinh", _yml("        env:\n          CONG_CU_TEST_BAN_KINH: manh\n", ""), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    # ---- lop tin-dung-dot-bien-khong-co-ca-dich (luot 3): moi cua mot chot
    ("test_go_kiem_rong_o_callee", _test('    if not dich:\n        return "HONG", "tap ca dich rong: khong co bang chung duong thi khong duoc cap GIET"\n', ""), ("t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong",)),
    ("test_go_vat_hoa_o_callee", _test("    dich = tuple(dich)   # vat hoa " + "TRUOC lan doc dau", "    dich = dich   # vat hoa " + "TRUOC lan doc dau"), ("t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong",)),
    ("test_go_vat_hoa_o_caller", _test("    for ten, tv, dich in tap:\n        dich = tuple(dich)\n", "    for ten, tv, dich in tap:\n"), ("t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong",)),
    # ---- y12: moi `if:` cap buoc; kiem chung ban goc
    ("yml_them_if_false_vao_buoc_giu", _yml("      - name: py_compile\n", "      - name: py_compile\n        if: false\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_doi_if_co_san_thanh_always", _yml("        if: ${{ runner.os != 'Windows' && !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n        run: python .github/checks/ci_phamvi_test.py\n", "        if: always()\n        run: python .github/checks/ci_phamvi_test.py\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_bo_if_co_san", _yml("        if: ${{ runner.os != 'Windows' && !contains(needs.chuan-bi.outputs.nghi, ',phat_hanh,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n        run: python .github/checks/ci_phamvi_test.py\n", "        run: python .github/checks/ci_phamvi_test.py\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_them_if_false_vao_buoc_gate_registry", _yml("      - name: test registry (phạm vi + các bộ chưa được nối)\n", "      - name: test registry (phạm vi + các bộ chưa được nối)\n        if: false\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("test_go_kiem_chung_ban_goc", _test("    if rc != 0 or " + "het:   # wp1599: ban goc", "    if False:   # wp1599: ban goc"), ("t97_harness_khong_cap_giet_khi_khong_co_bang_chung_duong",)),
    ("test_nen_het_han_van_coi_la_xanh", _test("    if rc != 0 or " + "het:   # wp1599: ban goc", "    if rc != 0:   # wp1599: ban goc"), _T1967),
    ("test_nen_thieu_ket_qua_coi_la_xanh", _test('        return f"ca dich {ten_ca} khong co ket qua ' + 'tren ban goc"\n', '        return ""\n'), _T1967),
    ("test_nen_ngoai_le_coi_la_xanh", _test('        return None, f"nen:{type(e).' + '__name__}: {e}", []\n', '        return 0, "", []\n'), _T1967),
    ("test_dung_cay_nen_loi_khong_don", _test("    except Exception:\n        shutil.rmtree(goc, ignore_errors=True)\n        " + "raise\n", "    except ZeroDivisionError:\n        raise\n"), _T1967),
    ("test_lay_nen_bo_bat_ngoai_le_future", _test('        except Exception as e:\n            return None, f"future:{type(e).' + '__name__}: {e}", []\n', '        except ZeroDivisionError as e:\n            return None, str(e), []\n'), _T1967),
    ("test_caller_bo_doi_chieu_nen", _test("        if nen_" + "hong:\n", "        if False:\n"), _T1967),
    ("test_caller_van_lap_nen", _test("m[2], nen_o_" + "ngoai=True)", "m[2])"), _T1967),
    ("test_callee_mac_dinh_bo_nen", _test("chay=None, nen_o_" + "ngoai=False):", "chay=None, nen_o_ngoai=True):"), _T1967),
    # ---- y13: topology/dinh tuyen — moi khoa khac ngoai than run
    ("yml_gate_ops_runs_on_windows", (YML, lambda vb: thay_regex(vb, r"(\n  gate-ops:\n.*?\n    runs-on: )\$\{\{ matrix\.os \}\}", r"\1windows-latest")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_gate_ops_matrix_chi_windows", (YML, lambda vb: thay_regex(vb, r"(\n  gate-ops:\n.*?\n        os: )\$\{\{ fromJson\(needs\.chuan-bi\.outputs\.os\) \}\}", r"\1[windows-latest]")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_packet_loop_matrix_exclude_linux", (YML, lambda vb: thay_regex(vb, r"(\n  gate-packet-loop:\n.*?\n        os: \$\{\{ fromJson\(needs\.chuan-bi\.outputs\.os\) \}\}\n)", r"\1        exclude:\n          - os: ubuntu-latest\n")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_gate_needs_doi_dang", (YML, lambda vb: thay_regex(vb, r"(\n  gate:\n)    needs: chuan-bi\n", r"\1    needs: [chuan-bi]\n")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_gate_timeout_1_phut", (YML, lambda vb: thay_regex(vb, r"(\n  gate:\n.*?\n    timeout-minutes: )150\n", r"\g<1>1\n")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_gate_ops_env_doi", (YML, lambda vb: thay_regex(vb, r"(\n  gate-ops:\n.*?\n      PYTHONDONTWRITEBYTECODE: )\"1\"\n", r'\g<1>"0"\n')), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_buoc_giu_them_working_directory", _yml("      - name: py_compile\n", "      - name: py_compile\n        working-directory: /tmp\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_buoc_giu_doi_shell_pwsh", _yml("      - name: py_compile\n", "      - name: py_compile\n        shell: pwsh\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_buoc_nang_them_timeout_1", _yml("      - name: golden-test\n" + IF_GOI, "      - name: golden-test\n" + IF_GOI + "        timeout-minutes: 1\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_gate_checkout_nong", (YML, lambda vb: thay_regex(vb, r"(\n  gate:\n.*?\n          fetch-depth: )0\n", r"\g<1>1\n")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_go_buoc_giu_py_compile", (YML, lambda vb: thay_regex(vb, r"      - name: py_compile\n        if: [^\n]*\n        run: [^\n]*\n", "")), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_concurrency_luon_huy", _yml("  cancel-in-progress: ${{ github.ref != 'refs/heads/master' }}\n", "  cancel-in-progress: true\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_concurrency_group_ve_ref", _yml("  group: " + GROUP_MOI + "\n", "  group: " + GROUP_CU + "\n"),
     ("y13_khoa_topology_cua_ci_yml_ngoai_than_run", "y13b_concurrency_master_theo_sha")),
    ("launcher_concurrency_group_ve_ref", _lw("  group: " + GROUP_MOI + "\n", "  group: " + GROUP_CU + "\n"),
     ("y13b_concurrency_master_theo_sha",)),
    ("yml_them_permissions_cap_workflow", _yml("\njobs:\n  chuan-bi:", "\npermissions: {}\njobs:\n  chuan-bi:"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("yml_doi_thu_tu_job", (YML, lambda vb: thay_regex(vb, r"(\n  gate-packet-loop:\n.*)$", "") + "\n  zz-job-them:\n    runs-on: ubuntu-latest\n    steps:\n      - run: 'true'\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    # ---- t96: phan hoach ca cho bang kiem ke
    ("test_phan_hoach_bo_qua_khai_tu_kiem", _test("        if ten in TU_KIEM_KHAI:\n", "        if False:\n"), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    ("test_t96_khong_khai_tu_kiem", _test("@ca_tu_kiem\ndef t96_", "@ca\ndef t96_"), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    ("test_khai_nham_hanh_vi_la_tu_kiem", _test("@ca\ndef t01_", "@ca_tu_kiem\ndef t01_"), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    ("test_dong_kiem_ke_lech_so", _test('" + ".join(f"{k}={len(v)' + '}" for k, v in nhom.items())', '" + ".join(f"{k}={len(v) + (k == \'tu_kiem\')}" for k, v in nhom.items())'), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    ("test_dong_kiem_ke_bo_dot_bien_mot_tep", _test("        theo_tep[tep] = theo_tep.get(tep, 0) + 1\n", "        theo_tep[tep] = theo_tep.get(tep, 0) + (tep != TEST)\n"), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    ("test_phan_hoach_nhanh_else_tra_lai_nhom_cu", _test('        elif ten[0] == "y":\n            nhom["cau_truc_yaml"].append(ten)\n', '        elif ten[0] == "y":\n            nhom["hanh_vi"].append(ten)\n'), ("t96_phan_hoach_ca_khong_giao_nhau_va_phu_kin",)),
    # ---- tầng YAML (đặc tả nghiệm thu 6 và nghiệm thu 7)
    ("yml_go_dieu_kien_pull_request_khoi_buoc_phan_loai", _yml("        id: phan-loai\n", "        id: phan-loai\n        if: ${{ github.event_name == 'pull_request' }}\n"), ("y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job",)),
    ("yml_go_continue_on_error_buoc_phan_loai", _yml("        id: phan-loai\n        continue-on-error: true\n        timeout-minutes: 5\n", "        id: phan-loai\n        timeout-minutes: 5\n"), ("y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job",)),
    ("yml_output_che_do_fail_open", _yml("steps.phan-loai.outputs.che_do || 'day_du' }}", "steps.phan-loai.outputs.che_do || 'duong_nhanh' }}"), ("y02_output_che_do_fail_close",)),
    ("yml_buoc_nang_luon_bo", _yml(TAT_CA_BUOC_GOLDEN, "      - name: golden-test\n        if: false\n"), ("y03_buoc_nang_mang_if_bo_theo_che_do",)),
    ("yml_buoc_nang_dao_dau_so_sanh", _yml("      - name: release-check full\n" + IF_XOA, "      - name: release-check full\n        if: ${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}\n"), ("y03_buoc_nang_mang_if_bo_theo_che_do",)),
    ("yml_go_if_buoc_nang", _yml("      - name: determinism-audit strict\n" + IF_GOI, "      - name: determinism-audit strict\n"), ("y03_buoc_nang_mang_if_bo_theo_che_do",)),
    ("yml_buoc_nang_doi_sang_day_du", _yml("      - name: release-check full\n" + IF_XOA, "      - name: release-check full\n        if: ${{ needs.chuan-bi.outputs.che_do != 'day_du' }}\n"), ("y03_buoc_nang_mang_if_bo_theo_che_do",)),
    # Neo kem DONG `name:` cua buoc cgroup: tu #1618 buoc `don-ref selftest` mang DUNG cung bieu thuc `if:`, nen neo chi
    # bang dong `if:` xuat hien hai lan va dot bien thanh HONG (ha tang), khong do gi.
    ("yml_buoc_cgroup_mat_dieu_kien_nen", _yml("      - name: bo ca gate chay TRONG cgroup duoc uy quyen (Linux)\n        if: ${{ runner.os == 'Linux' && !contains(needs.chuan-bi.outputs.nghi, ',vong_doi_gate,') && needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n", "      - name: bo ca gate chay TRONG cgroup duoc uy quyen (Linux)\n        if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_buoc_packet_loop_luon_bo", _yml("      - name: packet-loop selftest\n", "      - name: packet-loop selftest\n        if: false\n"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("yml_them_if_che_do_vao_g5", (YML, lambda vb: thay_mot(vb, "      - name: G5 kiem ban ke cong cu + T1..T8 (packet #290)\n", "      - name: G5 kiem ban ke cong cu + T1..T8 (packet #290)\n" + IF_XOA)), ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
    ("yml_them_paths_ignore_pull_request", _yml("  pull_request:\n  # r226", "  pull_request:\n    paths-ignore: ['ops/**']\n  # r226"), ("y05_khong_paths_khong_paths_ignore",)),
    ("yml_them_paths_push", _yml("  push:\n    branches: [master]\n", "  push:\n    branches: [master]\n    paths: ['scripts/**']\n"), ("y05_khong_paths_khong_paths_ignore",)),
    ("yml_if_cap_job_gate_ops", (YML, lambda vb: thay_regex(vb, r"(\n  gate-ops:\n(?:    #[^\n]*\n)+)(    needs: chuan-bi\n)", r"\1    if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n\2")), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_liet_ke_thieu_mot_buoc", _yml("          echo \"DUONG_NHANH: bo qua golden-test " + DUOI_LOG + "\"\n", ""), ("y07_buoc_bi_bo_tu_noi_ly_do",)),
    ("yml_kiem_re_nuot_loi", _yml("        shell: bash\n        env:\n          CI_DUONG_NHANH_SU_KIEN: ${{ github.event_name }}\n", "        continue-on-error: true\n        shell: bash\n        env:\n          CI_DUONG_NHANH_SU_KIEN: ${{ github.event_name }}\n"), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_phan_loai_bo_bien_merge", _yml("          CI_DUONG_NHANH_MERGE: ${{ github.sha }}\n          CI_DUONG_NHANH_CHE_DO_VAO", "          CI_DUONG_NHANH_CHE_DO_VAO"), ("y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_phan_loai_merge_la_head", _yml("          CI_DUONG_NHANH_MERGE: ${{ github.sha }}\n          CI_DUONG_NHANH_CHE_DO_VAO", "          CI_DUONG_NHANH_MERGE: ${{ github.event.pull_request.head.sha }}\n          CI_DUONG_NHANH_CHE_DO_VAO"), ("y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_kiem_re_bo_bien_merge", _yml("          CI_DUONG_NHANH_MERGE: ${{ needs.chuan-bi.outputs.hop }}\n        run: |\n          set -euo pipefail\n", "        run: |\n          set -euo pipefail\n"), ("y08_buoc_kiem_re_o_gate_ops", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_kiem_re_shell_pwsh", _yml("        shell: bash\n        env:\n          CI_DUONG_NHANH_SU_KIEN: ${{ github.event_name }}\n", "        shell: pwsh\n        env:\n          CI_DUONG_NHANH_SU_KIEN: ${{ github.event_name }}\n"), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_kiem_re_comment_doctrine", _yml("          python .claude/dev/packet_loop.py doctrine-scan --root .\n", "          # python .claude/dev/packet_loop.py doctrine-scan --root .\n"), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_kiem_re_comment_kiem_re", _yml("          python ops/ci_duong_nhanh.py kiem-re\n", "          # python ops/ci_duong_nhanh.py kiem-re\n"), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_gate_nuot_loi", _yml("  gate:\n    needs: chuan-bi\n", "  gate:\n    needs: chuan-bi\n    continue-on-error: true\n"), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_gate_ops_nuot_loi", (YML, lambda vb: thay_regex(vb, r"(\n  gate-ops:\n(?:    #[^\n]*\n)+)(    needs: chuan-bi\n)", r"\1\2    continue-on-error: true\n")), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_gate_packet_loop_nuot_loi", (YML, lambda vb: thay_regex(vb, r"(\n  gate-packet-loop:\n)(    needs: \[chuan-bi, gate-packet-loop-manh\]\n)", r"\1\2    continue-on-error: true\n")), ("y06_job_bat_buoc_khong_bi_bo_ca_job",)),
    ("yml_go_buoc_kiem_re", (YML, lambda vb: thay_regex(vb, r"      - name: DUONG_NHANH - kiem re thay cho buoc bi bo.*?(?=      # Phản chứng của bộ phân loại)", ""),), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_buoc_kiem_re_luon_chay", _yml("      - name: DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)\n        if: ${{ needs.chuan-bi.outputs.che_do == 'duong_nhanh' }}\n", "      - name: DUONG_NHANH - kiem re thay cho buoc bi bo (doctrine-scan, YAML, diff --check, lease check)\n"), ("y08_buoc_kiem_re_o_gate_ops",)),
    ("yml_buoc_test_bi_bo_theo_che_do", _yml(IF_BO_TEST + "        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n", "        if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n"), ("y09_buoc_goi_test_cua_packet_khong_bi_bo",)),
    # ---- luot 5, lop chot-yaml: than `run:` cua buoc packet, loader nghiem, cay duoi do
    ("yml_goi_test_exit0_truoc", _yml("        run: python ops/ci_duong_nhanh_test.py\n", "        run: |\n          exit 0\n          python ops/ci_duong_nhanh_test.py\n"), ("y14_than_run_cua_buoc_packet_them_khop_nguyen_van",)),
    ("yml_che_do_exit1", _yml('        run: python3 ops/ci_duong_nhanh.py\n', '        run: python3 ops/ci_duong_nhanh.py; exit 1\n'), ("y14_than_run_cua_buoc_packet_them_khop_nguyen_van",)),
    ("yml_phan_loai_nuot_loi_trong_run", _yml("        run: python3 ops/ci_duong_nhanh.py\n", "        run: python3 ops/ci_duong_nhanh.py || true\n"), ("y14_than_run_cua_buoc_packet_them_khop_nguyen_van", "y01_chuan_bi_phan_loai_chi_pull_request_va_khong_lam_do_job")),
    ("yml_them_buoc_duong_nhanh_ngoai_bang", _yml("      - name: packet-loop selftest\n", "      - name: DUONG_NHANH - buoc moi ngoai bang\n        run: echo x\n      - name: packet-loop selftest\n"), ("y14_than_run_cua_buoc_packet_them_khop_nguyen_van",)),
    ("test_loader_bo_kiem_khoa_trung", _test("            if khoa in thay:\n", "            if False:\n"), ("y15_loader_nghiem_tu_choi_khoa_trung_va_khoa_gop",)),
    ("test_loader_bo_kiem_khoa_gop", _test('            if k.tag == "tag:yaml.org,2002:merge" or getattr(k, "value", None) == "<<":\n', "            if False:\n"), ("y15_loader_nghiem_tu_choi_khoa_trung_va_khoa_gop",)),
    ("test_doc_wf_dung_safe_load", _test("        return yaml.load(van_ban, Loader=_LoaderNghiem)\n", "        return yaml.safe_load(van_ban)\n"), ("y15_loader_nghiem_tu_choi_khoa_trung_va_khoa_gop",)),
    ("test_bo_chot_cay_duoi_do", _test("    if Path(cay).resolve() != Path(goc).resolve():\n", "    if False:\n"), ("t95_lan_chay_day_du_chi_do_kho_chua_test",)),
    # ---- luot 5 (Codex P2/P3): chot phai do DUONG GOI THAT (main / doc_wf / dong in), khong chi helper
    ("test_main_khong_goi_chot_cay", _test("    loi_cay = loi_cay_duoi_do(CAY, ROOT_THAT)\n", "    loi_cay = ''\n"), ("t95_lan_chay_day_du_chi_do_kho_chua_test",)),
    ("test_main_chot_cay_sai_toan_hang", _test("    loi_cay = loi_cay_duoi_do(CAY, ROOT_THAT)\n", "    loi_cay = loi_cay_duoi_do(ROOT_THAT, ROOT_THAT)\n"), ("t95_lan_chay_day_du_chi_do_kho_chua_test",)),
    ("test_main_chot_cay_bo_return", _test("        print(loi_cay, file=sys.stderr)\n        return 2\n    che_do = che_do_harness()\n", "        print(loi_cay, file=sys.stderr)\n    che_do = che_do_harness()\n"), ("t95_lan_chay_day_du_chi_do_kho_chua_test",)),
    ("test_doc_wf_that_dung_safe_load", _test('    return doc_wf_tu((CAY / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))\n', '    return yaml.safe_load((CAY / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))\n'), ("y15_loader_nghiem_tu_choi_khoa_trung_va_khoa_gop",)),
    ("test_main_khong_in_kiem_ke", _test("        print(dong_kiem_ke())\n", ""), ("t94_main_in_dong_kiem_ke_that",)),
    ("test_main_in_kiem_ke_hai_lan", _test("        print(dong_kiem_ke())\n", "        print(dong_kiem_ke())\n        print(dong_kiem_ke())\n"), ("t94_main_in_dong_kiem_ke_that",)),
    ("test_main_in_kiem_ke_bi_doi", _test("    print(dong_kiem_ke())\n", "    print(dong_kiem_ke().replace('tu_kiem', 'tu kiem'))\n"), ("t94_main_in_dong_kiem_ke_that",)),
    # ---- chu kho (comment 5889513175): tran thoi gian cua chuan-bi
    ("yml_go_timeout_checkout_chuan_bi", _yml("        continue-on-error: true\n        timeout-minutes: 10\n", "        continue-on-error: true\n"), ("y16_chuan_bi_co_tran_thoi_gian_buoc_va_job", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_go_timeout_phan_loai", _yml("        continue-on-error: true\n        timeout-minutes: 5\n", "        continue-on-error: true\n"), ("y16_chuan_bi_co_tran_thoi_gian_buoc_va_job", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_go_timeout_job_chuan_bi", _yml("    timeout-minutes: 20\n    outputs:\n", "    outputs:\n"), ("y16_chuan_bi_co_tran_thoi_gian_buoc_va_job", "y13_khoa_topology_cua_ci_yml_ngoai_than_run")),
    ("yml_timeout_job_nho_hon_buoc", _yml("    timeout-minutes: 20\n    outputs:\n", "    timeout-minutes: 12\n    outputs:\n"), ("y16_chuan_bi_co_tran_thoi_gian_buoc_va_job",)),
    ("yml_timeout_checkout_qua_lon", _yml("        continue-on-error: true\n        timeout-minutes: 10\n", "        continue-on-error: true\n        timeout-minutes: 60\n"), ("y16_chuan_bi_co_tran_thoi_gian_buoc_va_job",)),
    # ---- luot 6 (executor tu liet ke): ket luan va ma thoat cua main / __main__
    ("test_main_ok_luon_dung", _test("        for x in loi_tu_kiem:\n            print(f\"[TU KIEM] {x}\")\n        ok = (dat == len(CA) " + "> 0 and (che_do", "        for x in loi_tu_kiem:\n            print(f\"[TU KIEM] {x}\")\n        ok = True or (dat == len(CA) " + "> 0 and (che_do"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_bo_kiem_ca_dat", _test("        for x in loi_tu_kiem:\n            print(f\"[TU KIEM] {x}\")\n        ok = (dat == len(CA) " + "> 0 and (che_do", "        for x in loi_tu_kiem:\n            print(f\"[TU KIEM] {x}\")\n        ok = (len(CA) " + "> 0 and (che_do"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_bo_kiem_so_giet", _test("and (che_do == \"chi_ca\" or giet == len(DOT_BIEN) " + "> 0) and not xau", "and (che_do == \"chi_ca\" or len(DOT_BIEN) " + "> 0) and not xau"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_bo_kiem_xau", _test("> 0) and not xau " + "and not loi_tu_kiem", "> 0) " + "and not loi_tu_kiem"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_bo_kiem_tu_kiem", _test("and not loi_tu_kiem " + "and trung == 0)", "and trung == 0)"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_bo_kiem_ten_trung", _test("and not loi_tu_kiem and trung " + "== 0)", "and not loi_tu_kiem)"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_in_ca_sai_tu_so", _test('    print(f"CA: {dat}' + '/{len(CA)} dat', '    print(f"CA: {len(CA)}' + '/{len(CA)} dat'), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_in_dot_bien_sai_tu_so", _test('    print(f"DOT BIEN: {giet}' + '/{len(DOT_BIEN)}', '    print(f"DOT BIEN: {len(DOT_BIEN)}' + '/{len(DOT_BIEN)}'), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_dunder_main_nuot_ma_thoat", _test("    raise SystemExit(main(sys.argv" + "[1:]))\n", "    main(sys.argv" + "[1:])\n    raise SystemExit(0)\n"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    # ---- luot 6 (Codex P2/P3): runner that goi ca, entrypoint that, tap neo KIEM KE
    ("test_runner_khong_goi_ca", _test("    try:\n        CA[ten]" + "()\n    except TinHieuChotCa", "    try:\n        pass\n    except TinHieuChotCa"), ("t92_runner_thuc_su_goi_ca_va_phan_biet_loi", "t91_ma_thoat_that_khi_ca_dat_do_va_hong")),
    ("test_runner_goi_ca_hai_lan", _test("    try:\n        CA[ten]" + "()\n    except TinHieuChotCa", "    try:\n        CA[ten]()\n        CA[ten]()\n    except TinHieuChotCa"), ("t92_runner_thuc_su_goi_ca_va_phan_biet_loi",)),
    ("test_runner_hong_thanh_do", _test('    except Exception as e:\n        return "HONG", f"{type(e).__name__}' + ': {e}"', '    except Exception as e:\n        return "DO", f"{type(e).__name__}: {e}"'), ("t92_runner_thuc_su_goi_ca_va_phan_biet_loi",)),
    ("test_runner_nuot_tin_hieu_do", _test('    except TinHieuChotCa as e:\n        return "DO", str(e)' + '\n    except Exception', '    except TinHieuChotCa as e:\n        return "DAT", ""\n    except Exception'), ("t92_runner_thuc_su_goi_ca_va_phan_biet_loi", "t91_ma_thoat_that_khi_ca_dat_do_va_hong")),
    ("test_entrypoint_rc1_thanh_0", _test("    raise SystemExit(main(sys.argv" + "[1:]))\n", "    _rc = main(sys.argv[1:])\n    raise SystemExit(0 if _rc == 1 else _rc)\n"), ("t91_ma_thoat_that_khi_ca_dat_do_va_hong",)),
    ("test_main_in_them_dong_kiem_ke_sai", _test("        print(dong_kiem_ke())" + "\n        for x in xau", "        print(dong_kiem_ke())\n        print('KIEM KE: ca hanh_vi=999 = 999')\n        for x in xau"), ("t94_main_in_dong_kiem_ke_that",)),
    ("test_main_in_dong_kiem_ke_sai_truoc", _test("        print(dong_kiem_ke())" + "\n        for x in xau", "        print('KIEM KE: sai')\n        print(dong_kiem_ke())\n        for x in xau"), ("t94_main_in_dong_kiem_ke_that",)),
    # ---- luot 7 (Claude, lop kiem-re-cua-fail-close-chua-co-ca): moi cua mot mutant, moi mutant mot ca dich
    ("kiem_yaml_bo_duoi_yml", _ma('for duong in sorted(x for x in doi if x.endswith((".yaml", ".yml"))):', 'for duong in sorted(x for x in doi if x.endswith(".yaml")):'), ("t20h_kiem_yaml_duoi_yml_ngoai_lease_do",)),
    ("kiem_yaml_tep_xoa_cat_vong", _ma("        if not tep.is_file():\n            continue\n        try:\n            with tep.open(encoding=\"utf-8\") as f:\n                list(", "        if not tep.is_file():\n            break\n        try:\n            with tep.open(encoding=\"utf-8\") as f:\n                list("), ("t20i_tep_da_xoa_khong_cat_vong_kiem_yaml",)),
    ("kiem_yaml_thieu_pyyaml_cho_qua", _ma('return ["KHONG DO DUOC: thieu PyYAML - khong parse duoc YAML nen khong cho qua"]', "return []"), ("t20j_thieu_pyyaml_la_khong_do_duoc",)),
    ("kiem_lease_thieu_pyyaml_cho_qua", _ma('return ["KHONG DO DUOC: thieu PyYAML - khong doc duoc lease"]', "return []"), ("t20j_thieu_pyyaml_la_khong_do_duoc",)),
    ("kiem_lease_nem_bo_qua", _ma('            loi.append(f"KHONG DO DUOC: kiem lease nem {type(e).__name__} cho {duong!r}")\n', ""), ("t20k_kiem_lease_nem_va_nhieu_tai_lieu_do",)),
    ("kiem_lease_parse_loi_bo_qua", _ma('            loi.append(f"lease khong parse duoc: {duong!r}: {type(e).__name__}")\n', ""), ("t20k_kiem_lease_nem_va_nhieu_tai_lieu_do",)),
    ("han_lease_bo_nhanh_datetime", _ma("        return gia_tri if gia_tri.tzinfo else gia_tri.replace(tzinfo=timezone.utc)\n    if isinstance(gia_tri, str):", "        return None\n    if isinstance(gia_tri, str):"), ("t20l_han_lease_timestamp_yaml_khong_nhay_ngoac",)),
    ("diff_check_nem_thanh_dat", _ma('        return [f"KHONG DO DUOC: git diff --check nem {type(e).__name__}"]', "        return []"), ("t20m_diff_check_nem_hoac_git_loi_do",)),
    ("diff_check_rc128_cho_qua", _ma('    if getattr(r, "returncode", None) == 0:\n        return []\n    dong', '    if getattr(r, "returncode", None) in (0, 128):\n        return []\n    dong'), ("t20m_diff_check_nem_hoac_git_loi_do",)),
    # ---- luot 7 (g3 Opus, P3): D1 thu hep tung loai; dong TU KIEM PHAN HANG co neo
    ("diff_check_bo_mien_space_before_tab", _ma('CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab"', 'CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-blank-at-eof"'), ("t20d_kiem_re_khoang_trang_cuoi_dong_khong_do",)),
    ("diff_check_bo_mien_blank_at_eof", _ma('CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab"', 'CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-space-before-tab"'), ("t20d_kiem_re_khoang_trang_cuoi_dong_khong_do",)),
    ("diff_check_bo_mien_blank_at_eol", _ma('CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab"', 'CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eof,-space-before-tab"'), ("t20d_kiem_re_khoang_trang_cuoi_dong_khong_do",)),
    ("test_main_tu_kiem_in_so_sai", _test("({len(MAU_RC)}" + " mau rc, {len(TU_KIEM_DOT_BIEN)} dot bien that)\")", "({len(MAU_RC) + 1} mau rc, {len(TU_KIEM_DOT_BIEN)} dot bien that)\")"), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    ("test_main_tu_kiem_luon_in_dat", _test("{'DAT' if not loi_tu_kiem" + " else 'DO'} (", "{'DAT'} ("), ("t93_main_ket_luan_va_ma_thoat_theo_duong_goi_that",)),
    # ---- nghiệm thu 9: nối vào sổ test sống
    ("yml_go_buoc_goi_test_khoi_ci", _yml("      - name: ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)\n" + IF_BO_TEST + "        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n        run: python ops/ci_duong_nhanh_test.py\n", ""), ("y09_buoc_goi_test_cua_packet_khong_bi_bo", "k03_ci_goi_that_muc_da_noi")),
    ("dk_go_muc_da_noi", (DK, lambda vb: thay_mot(vb, f'    "{DA_NOI_MUC}",\n', "")), ("k01_so_dang_ky_nhan_muc_da_noi",)),
    ("dk_go_muc_da_noi_kiem_dem_so", (DK, lambda vb: thay_mot(vb, f'    "{DA_NOI_MUC}",\n', "")), ("k02_da_noi_dung_mot_lan_va_test_song_khop_tep",)),
    # ---- cross-review luot 7: loai tep ho so (symlink)
    ("kiem_re_bo_loai_tep", _ma("kiem_yaml(doi, kho) + kiem_loai_tep(doi, kho) + ", "kiem_yaml(doi, kho) + "), ("t20n_kiem_re_symlink_ho_so_do",)),
    ("mot_merge_base_bo_chot_dang", _ma('            or not re.fullmatch(rb"[0-9a-f]{40}\\n", bytes(ra_mb)):', '            or False:'), ("t11b_nhieu_merge_base_la_khong_do_duoc",)),
    ("mot_merge_base_bo_goi", _ma('        mb = chay(["git", "merge-base", "--all", goc, dau], cwd=kho, capture_output=True)', '        mb = type("K", (), {"returncode": 0, "stdout": (goc + "\\n").encode()})()'), ("t11b_nhieu_merge_base_la_khong_do_duoc",)),
    ("mot_merge_base_bo_kiem_rc", _ma('    if getattr(mb, "returncode", None) != 0 or not isinstance(ra_mb,', '    if not isinstance(ra_mb,'), ("t11b_nhieu_merge_base_la_khong_do_duoc",)),
    ("mot_merge_base_nem_lot", _ma("    except Exception:\n        return None\n    ra_mb", "    except ZeroDivisionError:\n        return None\n    ra_mb"), ("t11b_nhieu_merge_base_la_khong_do_duoc",)),
    # ---- luot 9: duong vao thu hai cua lop ba-cham (goc doi ten ho so ra vung ma) — moi cua mot dot bien
    ("merge_that_bo_hop", _ma("    return ba_cham | khi_merge | khi_merge_that\n", "    return ba_cham | khi_merge_that\n"), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    # ---- cross-review luot 9, lop `phan-loai-khong-neo-merge-ref-that`: moi cua mot dot bien
    ("merge_ref_bo_hop", _ma("    return ba_cham | khi_merge | khi_merge_that\n", "    return ba_cham | khi_merge\n"), ("t11d_merge_ref_that_dung_base_moi_hon_day_du",)),
    ("merge_ref_bo_kiem_dang", _ma('    if not (MAU_SHA.fullmatch(hop) and hop.strip("0")):\n        return None\n', ""), ("t05_thieu_hoac_hong_sha_day_du",)),
    ("merge_ref_chi_kiem_hex", _ma('    if not (MAU_SHA.fullmatch(hop) and hop.strip("0")):', "    if not MAU_SHA.fullmatch(hop):"), ("t05_thieu_hoac_hong_sha_day_du",)),
    ("merge_ref_loi_thanh_rong", _ma("    khi_merge_that = doc_diff_cay(goc, hop, chay, kho)\n", "    khi_merge_that = doc_diff_cay(goc, hop, chay, kho) or set()\n"), ("t11d_merge_ref_that_dung_base_moi_hon_day_du",)),
    ("merge_ref_doc_nham_dau", _ma("    khi_merge_that = doc_diff_cay(goc, hop, chay, kho)\n", "    khi_merge_that = doc_diff_cay(goc, dau, chay, kho)\n"), ("t11d_merge_ref_that_dung_base_moi_hon_day_du",)),
    ("merge_ref_doc_sai_bien", _ma('BIEN_MERGE = "CI_DUONG_NHANH_MERGE"', 'BIEN_MERGE = "CI_DUONG_NHANH_DAU"'), ("t11d_merge_ref_that_dung_base_moi_hon_day_du",)),
    ("merge_tree_bo_kiem_rc", _ma('    if getattr(mt, "returncode", None) != 0 or not isinstance(ra_mt,', '    if not isinstance(ra_mt,'), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    ("merge_tree_bo_kiem_dang", _ma('            or not re.fullmatch(rb"[0-9a-f]{40}\\n", bytes(ra_mt)):', "            or False:"), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    ("merge_tree_nem_thanh_rong", _ma("    except Exception:\n        return None\n    ra_mt", "    except Exception:\n        return set()\n    ra_mt"), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    ("diff_cay_bo_kiem_rc", _ma('    if getattr(dt, "returncode", None) != 0 or not isinstance(ra_dt,', '    if not isinstance(ra_dt,'), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    ("diff_cay_nem_thanh_rong", _ma("    except Exception:\n        return None\n    ra_dt", "    except Exception:\n        return set()\n    ra_dt"), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    ("diff_cay_bo_kiem_cut", _ma('    if ra_dt and not bytes(ra_dt).endswith(b"\\0"):\n        return None\n', ""), ("t11c_goc_doi_ten_ho_so_ra_vung_ma_day_du",)),
    # ---- luot 9: lop kiem-re-bi-cau-hinh-boi-du-lieu-ho-so — thuoc tinh doc tu cay GOC; va phan chung: khong chan .gitattributes
    ("diff_check_bo_attr_source", _ma('["git", "--attr-source=" + goc, "-c", CAU_HINH_WHITESPACE', '["git", "-c", CAU_HINH_WHITESPACE'), ("t20p_kiem_re_gitattributes_trong_ho_so_khong_cau_hinh_duoc_diff_check", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc")),
    # ---- cross-review luot 9, lop `kiem-re-bi-cau-hinh-boi-du-lieu-ho-so`: MOI duong vao doc thuoc tinh mot dot bien
    ("nhi_phan_bo_attr_source", _ma('ns = chay(["git", "--attr-source=" + goc, "diff", "--numstat"', 'ns = chay(["git", "diff", "--numstat"'), ("t20t_kiem_re_thuoc_tinh_diff_cua_pr_khong_bien_nhi_phan_thanh_van_ban", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc")),
    ("merge_tree_bo_attr_source", _ma('mt = chay(["git", "--attr-source=" + goc, "merge-tree"', 'mt = chay(["git", "merge-tree"'), ("t11e_thuoc_tinh_cua_pr_khong_cau_hinh_duoc_merge_tree", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc")),
    ("ba_cham_bo_attr_source", _ma('r = chay(["git", "--attr-source=" + goc, "diff", "--name-only"', 'r = chay(["git", "diff", "--name-only"'), ("t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc",)),
    ("diff_cay_bo_attr_source", _ma('dt = chay(["git", "--attr-source=" + goc, "diff", "--no-renames"', 'dt = chay(["git", "diff", "--no-renames"'), ("t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc",)),
    ("nhi_phan_attr_source_la_dau", _ma('ns = chay(["git", "--attr-source=" + goc, "diff", "--numstat"', 'ns = chay(["git", "--attr-source=" + dau, "diff", "--numstat"'), ("t20t_kiem_re_thuoc_tinh_diff_cua_pr_khong_bien_nhi_phan_thanh_van_ban", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc")),
    ("merge_tree_attr_source_la_dau", _ma('mt = chay(["git", "--attr-source=" + goc, "merge-tree"', 'mt = chay(["git", "--attr-source=" + dau, "merge-tree"'), ("t11e_thuoc_tinh_cua_pr_khong_cau_hinh_duoc_merge_tree", "t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc")),
    ("loai_tep_chan_gitattributes", _ma("            for duong in sorted(doi) if (Path(kho) / duong).is_symlink()]", "            for duong in sorted(doi) if (Path(kho) / duong).is_symlink() or duong.endswith('.gitattributes')]"), ("t20p_kiem_re_gitattributes_trong_ho_so_khong_cau_hinh_duoc_diff_check",)),
    # ---- luot 9: pham vi diff --check — tep nhi phan
    ("kiem_re_bo_nhi_phan", _ma(" + kiem_nhi_phan(env, chay, kho)\n", "\n"), ("t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc",)),
    ("nhi_phan_bo_nhan_dien", _ma('if ban_ghi.startswith("-\\t-\\t")]', "if False]"), ("t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc",)),
    ("nhi_phan_nem_thanh_dat", _ma('        return [f"KHONG DO DUOC: git diff --numstat nem {type(e).__name__}"]', "        return []"), ("t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc",)),
    ("nhi_phan_rc_cho_qua", _ma('    if getattr(ns, "returncode", None) != 0 or not isinstance(ra_ns,', '    if not isinstance(ra_ns,'), ("t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc",)),
    ("nhi_phan_cut_cho_qua", _ma('        return ["KHONG DO DUOC: git diff --numstat dau ra cut"]', "        return []"), ("t20s_kiem_re_tep_nhi_phan_la_khong_do_duoc",)),
    ("loai_tep_chi_chan_treo", _ma("for duong in sorted(doi) if (Path(kho) / duong).is_symlink()]", "for duong in sorted(doi) if (Path(kho) / duong).is_symlink() and not (Path(kho) / duong).exists()]"), ("t20q_kiem_re_symlink_hop_le_moi_duoi_do",)),
    ("loai_tep_chi_md", _ma("for duong in sorted(doi) if (Path(kho) / duong).is_symlink()]", "for duong in sorted(doi) if (Path(kho) / duong).is_symlink() and duong.endswith('.md')]"), ("t20q_kiem_re_symlink_hop_le_moi_duoi_do",)),
    ("diff_check_chi_md", _ma('diff", "--check", "--no-renames", f"{goc}...{dau}"]', 'diff", "--check", "--no-renames", f"{goc}...{dau}", "--", "*.md"]'), ("t20r_kiem_re_dau_xung_dot_moi_duoi_tep_do",)),
    ("kiem_yaml_chi_tai_lieu_dau", _ma("list(yaml.safe_load_all(f))", "next(yaml.safe_load_all(f), None)"), ("t20o_kiem_re_yaml_nhieu_tai_lieu_hong_o_sau_do",)),
    ("loai_tep_cho_symlink_qua", _ma("for duong in sorted(doi) if (Path(kho) / duong).is_symlink()]", "for duong in sorted(doi) if False]"), ("t20n_kiem_re_symlink_ho_so_do",)),
    # ---- cross-review luot 10, lop `kiem-re-cua-fail-close-chua-co-ca`: loai tep theo MODE TRONG GIT — moi cua mot dot bien
    ('kiem_re_bo_mode_git', _ma('           + kiem_mode_git(env, chay, kho, doi)\n', ''), ('t20v_kiem_re_gitlink_ho_so_do',)),
    ('mode_git_nhan_gitlink', _ma('MODE_THUONG = {"100644", "100755"}', 'MODE_THUONG = {"100644", "100755", "160000"}'), ('t20v_kiem_re_gitlink_ho_so_do',)),
    ('mode_git_chi_kiem_them_moi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "A" and mode not in MODE_THUONG:'), ('t20w_kiem_re_tep_ho_so_doi_thanh_gitlink_do',)),
    ('mode_git_nhan_symlink', _ma('MODE_THUONG = {"100644", "100755"}', 'MODE_THUONG = {"100644", "100755", "120000"}'), ('t20x_kiem_re_symlink_tren_nen_khong_symlink_do',)),
    ('mode_git_chan_755', _ma('MODE_THUONG = {"100644", "100755"}', 'MODE_THUONG = {"100644"}'), ('t20y_kiem_re_mode_755_va_tep_thanh_thu_muc_dat',)),
    ('mode_git_xoa_la_loi', _ma('            if trang_thai == "D" and mode == "000000":\n                continue\n', ''), ('t20y_kiem_re_mode_755_va_tep_thanh_thu_muc_dat',)),
    ('mode_git_bo_kiem_dia', _ma('            elif ten_cap == "goc -> merge ref" and (', '            elif False and ('), ('t20z_kiem_re_git_co_tep_ma_dia_khong_co_do',)),
    ('mode_git_bo_cap_ba_cham', _ma('    for ten_cap, cap in (("ba cham", (f"{goc}...{dau}",)), ', '    for ten_cap, cap in ('), ('t20za_kiem_mode_git_doc_du_ba_cap',)),
    ('mode_git_bo_cap_cay', _ma('("goc -> cay merge-tree", (goc, cay)),\n', '\n'), ('t20za_kiem_mode_git_doc_du_ba_cap',)),
    ('mode_git_bo_cap_hop', _ma(',\n                         ("goc -> merge ref", (goc, hop))):', ',):'), ('t20za_kiem_mode_git_doc_du_ba_cap',)),
    ('mode_git_cap_hop_doc_dau', _ma('("goc -> merge ref", (goc, hop))', '("goc -> merge ref", (goc, dau))'), ('t20za_kiem_mode_git_doc_du_ba_cap',)),
    ('mode_git_raw_bo_attr_source', _ma('r = chay(["git", "--attr-source=" + goc, "diff", "--raw"', 'r = chay(["git", "diff", "--raw"'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_merge_tree_bo_attr_source', _ma('mt_mode = chay(["git", "--attr-source=" + goc, "merge-tree"', 'mt_mode = chay(["git", "merge-tree"'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_raw_rc_cho_qua', _ma('    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)):\n        return f"KHONG DO DUOC: git diff --raw', '    if not isinstance(ra, (bytes, bytearray)):\n        return f"KHONG DO DUOC: git diff --raw'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_nem_lot', _ma('    except Exception as e:\n        return f"KHONG DO DUOC: git diff --raw', '    except ZeroDivisionError as e:\n        return f"KHONG DO DUOC: git diff --raw'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_cut_cho_qua', _ma('    if ra and not bytes(ra).endswith(b"\\0"):\n        return f"KHONG DO DUOC: git diff --raw {\' \'.join(cap)} dau ra cut"\n', ''), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_bo_kiem_le', _ma('    if len(muc) % 2:\n', '    if False:\n'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_dau_ghi_long', _ma('r":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([AMDT])"', 'r":([0-7]{6}) ([0-7]{6}) (\\S+) (\\S+) ([A-Z])"'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_bo_kiem_trung', _ma(' or not duong or duong in kq:', ' or not duong:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_xoa_bo_kiem_mode', _ma('            if trang_thai == "D" and mode == "000000":', '            if trang_thai == "D":'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_bo_kiem_tap', _ma('    if thay != set(doi):', '    if False:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    # ---- cross-review luot 11, lop `kiem-mode-git-chot-khong-rang`
    ('mode_git_raw_bo_no_renames', _ma('"diff", "--raw", "-z", "--no-renames", "--no-abbrev"', '"diff", "--raw", "-z", "--no-abbrev"'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_tap_chi_bat_thua', _ma('    if thay != set(doi):', '    if not thay <= set(doi):'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_xoa_chi_theo_mode', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if mode not in MODE_THUONG:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    # ---- luot 12: liet ke het chot/doi so cua `_doc_raw` + `kiem_mode_git`, MOI chot mot dot bien rieng
    ('mode_git_raw_bo_z', _ma('"diff", "--raw", "-z", "--no-renames", "--no-abbrev"', '"diff", "--raw", "--no-renames", "--no-abbrev"'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_raw_bo_no_abbrev', _ma('"diff", "--raw", "-z", "--no-renames", "--no-abbrev"', '"diff", "--raw", "-z", "--no-renames"'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_raw_bo_co_raw', _ma('"diff", "--raw", "-z", "--no-renames", "--no-abbrev"', '"diff", "-z", "--no-renames", "--no-abbrev"'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_raw_attr_la_dau', _ma('r = chay(["git", "--attr-source=" + goc, "diff", "--raw"', 'r = chay(["git", "--attr-source=" + cap[-1], "diff", "--raw"'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_merge_tree_attr_la_dau', _ma('mt_mode = chay(["git", "--attr-source=" + goc, "merge-tree"', 'mt_mode = chay(["git", "--attr-source=" + dau, "merge-tree"'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_raw_bo_kiem_kieu', _ma('    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)):', '    if getattr(r, "returncode", None) != 0:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_merge_tree_bo_kiem_kieu', _ma('    if getattr(mt_mode, "returncode", None) != 0 or not isinstance(ra_cay, (bytes, bytearray)) \\', '    if getattr(mt_mode, "returncode", None) != 0 \\'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_rong_la_cut', _ma('    if ra and not bytes(ra).endswith(b"\\0"):\n        return f"KHONG DO DUOC: git diff --raw', '    if not bytes(ra).endswith(b"\\0"):\n        return f"KHONG DO DUOC: git diff --raw'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_trang_thai_long', _ma('r":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([AMDT])"', 'r":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([A-Z])"'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_sha_long', _ma('r":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([AMDT])"', 'r":([0-7]{6}) ([0-7]{6}) (\\S+) (\\S+) ([AMDT])"'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_nhan_duong_rong', _ma(' or not duong or duong in kq:', ' or duong in kq:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_doc_mode_cu', _ma('kq[duong] = (k.group(2), k.group(5), k.group(1))', 'kq[duong] = (k.group(1), k.group(5), k.group(1))'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_loi_cap_bo_qua', _ma('        if isinstance(ban_ghi, str):\n            return [ban_ghi]', '        if isinstance(ban_ghi, str):\n            continue'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_thay_gan_de', _ma('        thay |= set(ban_ghi)', '        thay = set(ban_ghi)'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_tap_chi_bat_thieu', _ma('    if thay != set(doi):', '    if not thay >= set(doi):'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_dia_bo_is_file', _ma('((Path(kho) / duong).is_symlink() or not (Path(kho) / duong).is_file())', '((Path(kho) / duong).is_symlink())'), ('t20z_kiem_re_git_co_tep_ma_dia_khong_co_do',)),
    ('mode_git_dia_bo_is_symlink', _ma('((Path(kho) / duong).is_symlink() or not (Path(kho) / duong).is_file())', '(not (Path(kho) / duong).is_file())'), ('t20zd_kiem_mode_git_dia_la_symlink_do',)),
    ('mode_git_dia_moi_cap', _ma('            elif ten_cap == "goc -> merge ref" and (', '            elif ('), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    # ---- cross-review luot 12: doi so commit cua merge-tree (kiem mode), fullmatch, ve D cua nhanh xoa, giai ma surrogateescape
    ('mode_git_merge_tree_goc_goc', _ma('"--no-messages", goc, dau],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)', '"--no-messages", goc, goc],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_merge_tree_dau_dau', _ma('"--no-messages", goc, dau],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)', '"--no-messages", dau, dau],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_raw_match_khong_full', _ma('k = MAU_BAN_GHI_RAW.fullmatch(dau_ghi)', 'k = MAU_BAN_GHI_RAW.match(dau_ghi)'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_xoa_bo_ve_D', _ma('            if trang_thai == "D" and mode == "000000":', '            if mode == "000000":'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_raw_giai_ma_chat', _ma('muc = bytes(ra).decode("utf-8", "surrogateescape")', 'muc = bytes(ra).decode("utf-8")'), ('t20ze_kiem_re_ten_tep_khong_utf8_dat',)),
    # ---- luot 12, luot ra soat he thong cuoi (executor): moi doi so / chuoi / phep giai ma con lai cua kiem_mode_git va _doc_raw
    ('mode_git_merge_tree_bo_write_tree', _ma('"merge-tree", "--write-tree", "--no-messages", goc, dau],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)', '"merge-tree", "--no-messages", goc, dau],\n                       cwd=kho, capture_output=True)\n    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode)'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_cay_bo_strip', _ma('    cay = bytes(ra_cay).decode("ascii").strip()', '    cay = bytes(ra_cay).decode("ascii")'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_merge_tree_dang_bo_xuong_dong', _ma('re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?\\n", bytes(ra_cay))', 're.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?", bytes(ra_cay))'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_cap_cay_doc_dau', _ma('("goc -> cay merge-tree", (goc, cay))', '("goc -> cay merge-tree", (goc, dau))'), ('t20za_kiem_mode_git_doc_du_ba_cap',)),
    ('mode_git_ba_cham_thanh_hai_cham', _ma('("ba cham", (f"{goc}...{dau}",))', '("ba cham", (f"{goc}..{dau}",))'), ('t20u_moi_loi_goi_git_doc_thuoc_tinh_tu_goc',)),
    ('mode_git_raw_split_khong_cat', _ma('decode("utf-8", "surrogateescape").split("\\0")[:-1]', 'decode("utf-8", "surrogateescape").split("\\0")'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_raw_zip_dao', _ma('zip(muc[0::2], muc[1::2])', 'zip(muc[1::2], muc[0::2])'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    ('mode_git_bo_644', _ma('MODE_THUONG = {"100644", "100755"}', 'MODE_THUONG = {"100755"}'), ('t20zc_kiem_re_doi_ten_tep_ho_so_dat',)),
    # ---- cross-review luot 13: nhanh CHAP NHAN cua trang thai `T` voi mode tep thuong
    ('mode_git_doi_kieu_thanh_tep_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai in ("D", "T") or mode not in MODE_THUONG:'), ('t20zf_kiem_re_symlink_doi_thanh_tep_thuong_dat',)),
    # ---- luot 14: moi o CHAP NHAN (trang thai x mode moi) mot dot bien rieng coi dung o do la loi
    ('mode_git_o_A_644_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "A" and mode == "100644"):'), ('t20a_kiem_re_ho_so_sach_dat',)),
    ('mode_git_o_A_755_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "A" and mode == "100755"):'), ('t20zg_kiem_re_o_chap_nhan_con_lai_dat',)),
    ('mode_git_o_M_644_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "M" and mode == "100644"):'), ('t20zg_kiem_re_o_chap_nhan_con_lai_dat',)),
    ('mode_git_o_M_755_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "M" and mode == "100755"):'), ('t20y_kiem_re_mode_755_va_tep_thanh_thu_muc_dat',)),
    ('mode_git_o_T_644_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "T" and mode == "100644"):'), ('t20zf_kiem_re_symlink_doi_thanh_tep_thuong_dat',)),
    ('mode_git_o_T_755_la_loi', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or mode not in MODE_THUONG or (trang_thai == "T" and mode == "100755"):'), ('t20zg_kiem_re_o_chap_nhan_con_lai_dat',)),
    # ---- cross-review luot 14 (lop `kiem-mode-git-chot-khong-rang`, LAN 4): dot bien X1 cua reviewer — mien tru trang thai `M`
    # khoi chot mode (FAIL-OPEN: doi dich symlink / nang con tro gitlink da co tren nen). Cac o lat rieng: `mode_git_lat_o_*`.
    ('mode_git_mien_tru_M', _ma('            if trang_thai == "D" or mode not in MODE_THUONG:', '            if trang_thai == "D" or (mode not in MODE_THUONG and trang_thai != "M"):'), ('t20zh_kiem_mode_git_bang_quyet_dinh_day_du',)),
    ('mode_git_merge_tree_rc_cho_qua', _ma('    if getattr(mt_mode, "returncode", None) != 0 or not isinstance(ra_cay,', '    if not isinstance(ra_cay,'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_merge_tree_nem_lot', _ma('    except Exception as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode) nem', '    except ZeroDivisionError as e:\n        return [f"KHONG DO DUOC: merge-tree (kiem mode) nem'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    ('mode_git_merge_tree_bo_kiem_dang', _ma('            or not re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?\\n", bytes(ra_cay)):', '            or False:'), ('t20zb_kiem_mode_git_khong_do_duoc_thi_do',)),
    # ---- cross-review luot 8b (P2 `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca`): symlink TREO ngoai diff — moi duong vao mot dot bien
    ("kiem_re_bo_symlink_treo_ca_cay", _ma("           + kiem_symlink_treo_ca_cay(kho)\n", ""), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_vi_tu_luon_sai", _ma("            if loai == \"treo\":\n", "            if False:\n"), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_chi_cap_goc", _ma("    for goc, thu_muc, tep in os.walk(kho, onerror=khong_doc_duoc, followlinks=True):\n", "    for goc, thu_muc, tep in [next(os.walk(kho, onerror=khong_doc_duoc, followlinks=True), (str(kho), [], []))]:\n"), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_bo_qua_allowlist", _ma("        thu_muc[:] = sorted(d for d in thu_muc if d not in bo)\n", "        thu_muc[:] = sorted(d for d in thu_muc if d not in bo and not (os.path.relpath(os.path.join(goc, d), kho).replace(os.sep, '/') + '/').startswith(ALLOWLIST_TIEN_TO))\n"), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_doc_tu_vung", _ma("            if loai == \"treo\":\n", "            if os.path.islink(p) and not os.path.exists(os.path.normpath(os.path.join(goc, os.readlink(p)))):\n"), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_bo_qua_thu_muc_cham", _ma("        bo = bo_qua(goc, thu_muc + tep)\n", "        bo = bo_qua(goc, thu_muc + tep) | {x for x in thu_muc if x.startswith('.')}\n"), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_khong_bo_git", _ma('BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc")', 'BO_QUA_NHU_T82 = ("__pycache__", "*.pyc")'), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_khong_bo_pycache", _ma('BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc")', 'BO_QUA_NHU_T82 = (".git", "*.pyc")'), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_khong_bo_pyc", _ma('BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc")', 'BO_QUA_NHU_T82 = (".git", "__pycache__")'), ("t20zi_kiem_re_symlink_treo_ngoai_diff_do",)),
    ("symlink_treo_nuot_loi_duyet", _ma("os.walk(kho, onerror=khong_doc_duoc, followlinks=True)", "os.walk(kho, followlinks=True)"), ("t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82",)),
    ("symlink_treo_bo_qua_rong_hon_t82", _ma('BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc")', 'BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc", "*.md")'), ("t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82",)),
    # ---- lop `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca` (cross-review luot 17 mo lai, luot 18 dong THEO LOP): bo duyet phai di DUNG
    # duong `t82` di. Moi duong vao mot chot, moi chot mot dot bien chi ca cua duong vao ay bat (xem khoi chu thich truoc `t20zk`).
    # (1) bi danh thu muc: thoi theo symlink thu muc; ap mau bo qua len TEN DICH cua bi danh (moi ten dich mot dot bien)
    ("symlink_treo_khong_theo_bi_danh", _ma("onerror=khong_doc_duoc, followlinks=True)", "onerror=khong_doc_duoc)"), ("t20zk_kiem_re_symlink_treo_qua_bi_danh_thu_muc_do", "t20zo_la_khong_phai_tep_thuong_do")),
    ("symlink_treo_ap_mau_len_ten_dich_pycache", _ma("            di_tiep.append(d)\n", "            if not (os.path.islink(p) and os.path.basename(os.path.realpath(p)) == '__pycache__'):\n                di_tiep.append(d)\n"), ("t20zk_kiem_re_symlink_treo_qua_bi_danh_thu_muc_do",)),
    ("symlink_treo_ap_mau_len_ten_dich_pyc", _ma("            di_tiep.append(d)\n", "            if not (os.path.islink(p) and os.path.realpath(p).endswith('.pyc')):\n                di_tiep.append(d)\n"), ("t20zk_kiem_re_symlink_treo_qua_bi_danh_thu_muc_do",)),
    # (2) thu tu ap mau bo qua: khong ap o cap sau bi danh; theo bi danh mang ten bi bo qua
    ("symlink_treo_bo_qua_khong_ap_sau_bi_danh", _ma("        bo = bo_qua(goc, thu_muc + tep)\n", "        bo = bo_qua(goc, thu_muc + tep) if os.path.realpath(goc) == os.path.abspath(goc) else set()\n"), ("t20zl_mau_bo_qua_ap_theo_ten_muc_o_moi_cap_nhu_t82",)),
    ("symlink_treo_theo_bi_danh_ten_bi_bo_qua", _ma("        thu_muc[:] = sorted(d for d in thu_muc if d not in bo)\n", "        thu_muc[:] = sorted(d for d in thu_muc if d not in bo or os.path.islink(os.path.join(goc, d)))\n"), ("t20zl_mau_bo_qua_ap_theo_ten_muc_o_moi_cap_nhu_t82",)),
    # (3) vong: khong phat hien; chi so thu muc cha (sot vong ve to tien); bao ca lan tham lai KHONG vong; nuot loi lay danh tinh
    ("vong_khong_phat_hien", _ma("            if dd in tren:\n", "            if False:\n"), ("t20zm_vong_symlink_thu_muc_do_va_khong_bung_no",)),
    ("vong_chi_so_thu_muc_cha", _ma("            if dd in tren:\n", "            if dd == danh_tinh(goc):\n"), ("t20zm_vong_symlink_thu_muc_do_va_khong_bung_no",)),
    ("vong_bao_ca_tham_lai_khong_vong", _ma("            if dd in tren:\n", "            da = to_tien.setdefault('', set())\n            moi = dd not in da\n            da.add(dd)\n            if dd in tren or not moi:\n"), ("t20zm_vong_symlink_thu_muc_do_va_khong_bung_no",)),
    ("vong_danh_tinh_nuot_loi", _ma("            khong_doc_duoc(e, \"os.stat\")\n            return None\n", "            return None\n"), ("t20zm_vong_symlink_thu_muc_do_va_khong_bung_no",)),
    # #2015: dong KHONG DO DUOC thieu ten errno, thieu so, thieu hay sai noi goi
    ("loi_duyet_bo_errno", _ma("{type(e).__name__}[{ma}] tai", "{type(e).__name__} tai"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_bo_ten_errno", _ma("{errno.errorcode.get(e.errno, 'khong_ro')}/{e.errno}", "{e.errno}"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_bo_so_errno", _ma("'khong_ro')}/{e.errno}\"", "'khong_ro')}\""), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_bo_noi_goi", _ma("[{ma}] tai {noi}: ", "[{ma}]: "), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_stat_ghi_nham_walk", _ma('khong_doc_duoc(e, "os.stat")', "khong_doc_duoc(e)"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_walk_ghi_nham_stat", _ma('noi="os.walk"', 'noi="os.stat"'), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_bo_qua_khi_errno_la", _ma("        ma = f\"{errno.errorcode", "        if e.errno not in errno.errorcode:\n            return\n        ma = f\"{errno.errorcode"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_chi_ghi_loi_dau", _ma("        ma = f\"{errno.errorcode", "        if loi:\n            return\n        ma = f\"{errno.errorcode"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_gop_theo_errno", _ma("        loi.append(\"KHONG DO DUOC: khong duyet", "        if any(f\"[{ma}]\" in x for x in loi):\n            return\n        loi.append(\"KHONG DO DUOC: khong duyet"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_gop_dong_y_het", _ma("        loi.append(\"KHONG DO DUOC: khong duyet", "        if any(x.endswith(f\"[{ma}] tai {noi}: {e.filename!r}\") for x in loi):\n            return\n        loi.append(\"KHONG DO DUOC: khong duyet"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_gop_theo_ten_cuoi", _ma("        loi.append(\"KHONG DO DUOC: khong duyet", "        if e.filename and any(f\"[{ma}] tai {noi}: \" in x and x.endswith(os.path.basename(e.filename) + \"'\") for x in loi):\n            return\n        loi.append(\"KHONG DO DUOC: khong duyet"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    ("loi_duyet_mat_errno_khi_thieu_duong", _ma("        ma = f\"{errno.errorcode", "        if e.filename is None:\n            e.errno = None\n        ma = f\"{errno.errorcode"), ("t144_loi_duyet_cay_in_errno_va_noi_goi",)),
    # (4) khu trung thu muc DA VAO (toan cuc, im lang): lot chuoi khong vong khi thu tu ten dua duong ngan toi truoc
    ("chuoi_khu_trung_da_vao_toan_cuc", (MA, lambda vb: thay_mot(thay_mot(vb, _NEO_TREN, _NEO_TREN + "        to_tien.setdefault('', set()).update(tren)\n"), "            if dd in tren:\n", "            if dd in to_tien[''] and dd not in tren:\n                continue\n            if dd in tren:\n")), ("t20zn_chuoi_symlink_khong_vong_qua_gioi_han_phan_giai_do",)),
    # (5) la: bo chot tep thuong; noi danh sach cho phep them FIFO / socket; doc la KHONG theo symlink
    ("la_bo_chot_tep_thuong", _ma("            elif loai == \"la\":\n", "            elif False:\n"), ("t20zo_la_khong_phai_tep_thuong_do",)),
    ("la_cho_phep_fifo", _ma("            elif loai == \"la\":\n", "            elif not (os.path.isfile(p) or __import__('stat').S_ISFIFO(os.stat(p).st_mode)):\n"), ("t20zo_la_khong_phai_tep_thuong_do",)),
    ("la_cho_phep_socket", _ma("            elif loai == \"la\":\n", "            elif not (os.path.isfile(p) or __import__('stat').S_ISSOCK(os.stat(p).st_mode)):\n"), ("t20zo_la_khong_phai_tep_thuong_do",)),
    ("la_khong_theo_symlink", _ma("            elif loai == \"la\":\n", "            elif not os.path.islink(p) and not os.path.isfile(p):\n"), ("t20zo_la_khong_phai_tep_thuong_do",)),
    # #2030: la khong stat duoc phai la KHONG DO DUOC, khong doi ten TREO / LA, khong im lang
    ("la_loi_vi_tu_cu", _ma("            loai = loai_la(p)\n", "            loai = \"treo\" if os.path.islink(p) and not os.path.exists(p) else \"thuong\" if os.path.isfile(p) else \"la\"\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_stat_im_lang", _ma("        khong_doc_duoc(loi_stat, \"os.stat (la)\")\n        return None\n", "        return None\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_stat_thanh_la", _ma("        khong_doc_duoc(loi_stat, \"os.stat (la)\")\n        return None\n", "        return \"la\"\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_moi_errno_la_treo", _ma("        if loi_stat.errno in ERRNO_DICH_TREO if win is None else win in WINERROR_DICH_TREO:", "        if True:"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_treo_khong_can_symlink", _ma("                if stat.S_ISLNK(os.lstat(p).st_mode):\n", "                if os.lstat(p):\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_lstat_im_lang", _ma("                khong_doc_duoc(e, \"os.lstat (la)\")\n                return None\n", "                return None\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_lstat_thanh_treo", _ma("                khong_doc_duoc(e, \"os.lstat (la)\")\n                return None\n", "                return \"treo\"\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_stat_sai_noi_goi", _ma("loi_stat, \"os.stat (la)\"", "loi_stat, \"os.stat\""), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_lstat_sai_noi_goi", _ma("\"os.lstat (la)\"", "\"os.stat (la)\""), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_thu_muc_thanh_la", _ma("            if stat.S_ISDIR(mode):\n", "            if False:\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_thu_muc_im_lang", _ma("                khong_doc_duoc(e, \"DirEntry.is_dir (la)\")\n", ""), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_enoent", _ma("(errno.ENOENT, errno.ENOTDIR, errno.ELOOP)", "(errno.ENOTDIR, errno.ELOOP)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_enotdir", _ma("(errno.ENOENT, errno.ENOTDIR, errno.ELOOP)", "(errno.ENOENT, errno.ELOOP)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_eloop", _ma("(errno.ENOENT, errno.ENOTDIR, errno.ELOOP)", "(errno.ENOENT, errno.ENOTDIR)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_them_eacces", _ma("(errno.ENOENT, errno.ENOTDIR, errno.ELOOP)", "(errno.ENOENT, errno.ENOTDIR, errno.ELOOP, errno.EACCES)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_winerror", _ma(" if win is None else win in WINERROR_DICH_TREO:", ":"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_moi_winerror", _ma("win is None else win in WINERROR_DICH_TREO:", "win is None else True:"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_errno_che_winerror", _ma("DICH_TREO if win is None else win in WINERROR_DICH_TREO:", "DICH_TREO or win in WINERROR_DICH_TREO:"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_winerror_khong_co_tep", _ma("(2, 3, 1921)", "(3, 1921)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_winerror_khong_co_duong", _ma("(2, 3, 1921)", "(2, 1921)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_bo_winerror_khong_theo_duoc", _ma("(2, 3, 1921)", "(2, 3)"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_dong_treo_sai_noi_dung", _ma("symlink TREO trong cay (t82", "symlink TREO trong cay SAI (t82"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    ("la_loi_don_khong_do_duoc_xuong_cuoi", _ma("f\"se DO): {tuong_doi(p)!r}\")\n    return loi\n", "f\"se DO): {tuong_doi(p)!r}\")\n    return sorted(loi, key=lambda x: x.startswith(\"KHONG DO\"))\n"), ("t145_la_khong_stat_duoc_la_khong_do_duoc",)),
    # (6) cach goi copytree cua t82 (danh sach cho phep, tren CHINH tep test): noi tu khoa; bo chot doi so vi tri thu ba; bo chot sao
    ("dong_bo_t82_cho_tu_khoa_la", _test('    if set(kw) != {"ignore"}:\n', '    if "symlinks" in kw:\n'), ("t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82",)),
    ("dong_bo_t82_cho_vi_tri_thu_ba", _test("    if len(goi.args) != 2 or any(isinstance(a, ast.Starred) for a in goi.args):\n", "    if any(isinstance(a, ast.Starred) for a in goi.args):\n"), ("t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82",)),
    ("dong_bo_t82_cho_doi_so_sao", _test("    if len(goi.args) != 2 or any(isinstance(a, ast.Starred) for a in goi.args):\n", "    if len(goi.args) != 2:\n"), ("t20zj_symlink_treo_khong_duyet_duoc_va_dong_bo_t82",)),
]
# Lop `kiem-mode-git-chot-khong-rang` (luot 14, dong theo CAU TRUC): moi o cua bang quyet dinh mot dot bien LAT dung o ay — o
# CHAP NHAN thanh TU CHOI, o TU CHOI thanh CHAP NHAN — chen ngay dau vong quyet dinh nen KHONG o nao khac doi. Dich: t20zh.
# Bo sot mot o trong vong lap cua ca, hay ky vong sai mot o, thi dot bien cua o ay SONG.
_NEO_O_BANG = "        for duong, (mode, trang_thai, _cu) in sorted(ban_ghi.items()):\n"


def _lat_o(tt, mode):
    than = ('                loi.append("dot bien: o chap nhan bi lat thanh tu choi")\n                continue\n'
            if (tt, mode) in O_CHAP_NHAN else "                continue\n")
    return _ma(_NEO_O_BANG, _NEO_O_BANG + f'            if (trang_thai, mode) == ("{tt}", "{mode}"):\n' + than)


# wp2030-eloop
_T2030a = ("t2030a_boc_os_goi_lai_dung_tren_ca_luoi",)
_T2030b = ("t2030b_boc_os_khong_doi_loi_goi_cua_chot",)
_T2030c = ("t2030c_t20zn_goi_chot_mot_lan_va_giu_dieu_kien",)
DOT_BIEN += [
    ("eloop_mot_lan_goi", _test('reversed(range(' + '5))', 'reversed(range(' + '1))'), _T2030a),
    ("eloop_bon_lan_goi", _test('reversed(range(' + '5))', 'reversed(range(' + '4))'), _T2030a),
    ("eloop_sau_lan_goi", _test('reversed(range(' + '5))', 'reversed(range(' + '6))'), _T2030a),
    ("eloop_moi_errno", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if not con or s' + 'o_mat < 21:'), _T2030a),
    ("eloop_loi_khac_o_lan_ba", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if con != 2 and e.errno != err' + 'no.ELOOP or not con or so_mat ' + '< 21:'), _T2030a),
    ("eloop_loi_khac_o_mat_sau", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP and ' + 'so_mat < 22 or not con or so_m' + 'at < 21:'), _T2030a),
    ("eloop_nhan_ca_eacces", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno not in (errno.ELOOP' + ', errno.EACCES) or not con or ' + 'so_mat < 21:'), _T2030a),
    ("eloop_khong_xet_duong", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con:'), _T2030a),
    ("eloop_nguong_20", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 20:'), _T2030a),
    ("eloop_nguong_22", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 22:'), _T2030a),
    ("eloop_chan_tren_40", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con or not 20 < so_mat < 41' + ':'), _T2030a),
    ("eloop_hai_lan_o_mat_39", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con or con < 4 and so_mat =' + '= 39 or so_mat < 21:'), _T2030a),
    ("eloop_chi_hai_thu_muc", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21 or not r' + 'e.search("/d(02|39)/", str(duo' + 'ng)):'), _T2030a),
    ("eloop_khop_giua_duong", _test('re.search(r"(?:' + '/l)*\\Z"', 're.search(r"(?:' + '/l){2,}|\\Z"'), _T2030a),
    ("eloop_nuot_khi_het_lan", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:\n       ' + '         raise', 'if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:\n       ' + '         if con or e.errno != ' + 'errno.ELOOP:\n                 ' + '   raise'), _T2030a),
    ("eloop_doi_ngoai_le", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:\n       ' + '         raise', 'if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:\n       ' + '         raise OSError(e.errno' + ', e.strerror, e.filename)'), _T2030a),
    ("eloop_bo_stat", _test('stat=lambda p: goi_lai_khi_elo' + 'op_oan(p, lambda: that["stat"]' + '(p))', 'stat=that["stat' + '"]'), _T2030a),
    ("eloop_bo_lstat", _test('lstat=lambda p: goi_lai_khi_el' + 'oop_oan(p, lambda: that["lstat' + '"](p))', 'lstat=that["lst' + 'at"]'), _T2030a),
    ("eloop_lstat_sai_duong", _test('lstat=lambda p: goi_lai_khi_el' + 'oop_oan(p, lambda: that["lstat' + '"](p))', 'lstat=lambda p: goi_lai_khi_el' + 'oop_oan(p, lambda: that["lstat' + '"](os.path.dirname(p)))'), _T2030a),
    ("eloop_bo_scandir", _test('_LuotQuet(goi_lai_khi_eloop_oa' + 'n(p, lambda: that["scandir"](p' + ')))', '_LuotQuet(that[' + '"scandir"](p))'), _T2030a),
    ("eloop_boc_scandir_hai_lan", _test('_LuotQuet(goi_lai_khi_eloop_oa' + 'n(p, lambda: that["scandir"](p' + ')))', '_LuotQuet(goi_lai_khi_eloop_oa' + 'n(p, lambda: goi_lai_khi_eloop' + '_oan(p, lambda: that["scandir"' + '](p))))'), _T2030a),
    ("eloop_bo_is_dir", _test('return goi_lai_khi_eloop_oan(s' + 'elf._muc.path, lambda: self._m' + 'uc.is_dir())', 'return self._mu' + 'c.is_dir()'), _T2030a),
    ("eloop_is_dir_duong_cha", _test('goi_lai_khi_eloop_oan(self._mu' + 'c.path', 'goi_lai_khi_eloop_oan(os.path.' + 'dirname(self._muc.path)'), _T2030a),
    ("eloop_khong_dong", _test('        self._l' + 'uot.close()\n', '        pass\n'), _T2030b),
    ("eloop_goi_lai_khi_doc", _test('return _Muc(nex' + 't(self._luot))', 'return _Muc(goi_lai_khi_eloop_' + 'oan("/l" * 21, lambda: next(se' + 'lf._luot)))'), _T2030a),
    ("eloop_nuot_loi_doc_sau_muc_dau", _test('        return _Muc(next(self.' + '_luot))', '        try:\n            self.' + '_da = _Muc(next(self._luot))\n ' + '           return self._da\n   ' + '     except OSError:\n         ' + '   if not hasattr(self, "_da")' + ':\n                raise\n      ' + '      raise StopIteration from' + ' None'), _T2030a),
    ("eloop_nuot_loi_dong", _test('        self._l' + 'uot.close()\n', '        with contextlib.suppre' + 'ss(OSError):\n            self.' + '_luot.close()\n'), _T2030a),
    ("eloop_loi_khac_co_filename", _test('if e.errno != errno.ELOOP or n' + 'ot con or so_mat < 21:', 'if con == 4 and e.errno != err' + 'no.ELOOP or e.errno != errno.E' + 'LOOP and not e.filename or not' + ' con or so_mat < 21:'), _T2030a),
    ("eloop_is_dir_tra_ve_loi", _test('return goi_lai_khi_eloop_oan(s' + 'elf._muc.path, lambda: self._m' + 'uc.is_dir())', 'try:\n            return goi_la' + 'i_khi_eloop_oan(self._muc.path' + ', lambda: self._muc.is_dir())\n' + '        except PermissionError' + ' as e:\n            return e'), _T2030a),
    ("eloop_dong_mat_filename", _test('        self._l' + 'uot.close()\n', '        try:\n            self.' + '_luot.close()\n        except O' + 'SError as e:\n            e.fil' + 'ename = None\n            raise' + '\n'), _T2030a),
    ("eloop_t20zn_chay_lai_khi_loi", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n                if any("EL' + 'OOP/40] tai os.walk" in str(x)' + ' for x in pd):\n               ' + '     pd = phan_dong(m.kiem_sym' + 'link_treo_ca_cay(kho))\n       ' + '     bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_chay_lai_khi_loi_o_thu_muc", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n                if any(re.' + 'search(r"tai os.walk: .*(?<!/l' + ')\'$", x) for _, x in pd):\n    ' + '                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1'), _T2030c),
    ("eloop_t20zn_chay_lai_khi_stat_loi", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n                if any(re.' + 'search(r"tai os.stat: .*(?<!/l' + ')\'$", x) for _, x in pd):\n    ' + '                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1'), _T2030c),
    ("eloop_t20zn_do_thong_diep_rong", _test('                 f"{nhan}: chu' + 'oi khong vong qua gioi han pha' + 'n giai phai DO, dung mot dong ' + 'TREO tu dau chuoi: {pd}")\n', '                 f"{nhan}: chu' + 'oi khong vong qua gioi han pha' + 'n giai phai DO, dung mot dong ' + 'TREO tu dau chuoi: {pd}")\n    ' + '        bang(not nguoc or pd[0' + '][1].count("/l") > 20, "")\n'), _T2030c),
    ("eloop_t20zn_goi_chot_ngoai_boc", _test('            with boc_os():\n   ' + '             pd = phan_dong(m.' + 'kiem_symlink_treo_ca_cay(kho))' + '\n            bang(len(pd) == 1', '            with contextlib.su' + 'ppress(OSError), boc_os():\n   ' + '             raise OSError\n   ' + '         pd = phan_dong(m.kiem' + '_symlink_treo_ca_cay(kho))\n   ' + '         bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_nuot_loi_chot", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                try:\n         ' + '           pd = phan_dong(m.ki' + 'em_symlink_treo_ca_cay(kho))\n ' + '               except OSError:' + '\n                    continue\n' + '            bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_hai_nhanh_cung_xuoi", _test('            if nguoc:\n        ' + '        ten.reverse()\n', '            if nguoc:\n        ' + '        pass\n'), _T2030c),
    ("eloop_t20zn_dung_sai_cay", _test('for a, b in zip(ten, ten[1:]):' + '\n                _symlink(c / ' + 'a / "l"', 'for a, b in zip(sorted(ten), s' + 'orted(ten)[1:]):\n             ' + '   _symlink(c / a / "l"'), _T2030c),
    ("eloop_t20zn_nhan_dau_bat_ky", _test('re.fullmatch(rf"ops/specs/c/{t' + 'en[0]}(?:/l)+", pd[0][1])', 're.fullmatch(r"ops/specs/c/d\\d' + '\\d(?:/l)+", pd[0][1])'), _T2030c),
    ("eloop_t20zn_bo_kiem_fixture", _test('bang(chep_nhu_t82(kho) == "VAP' + '", f"fixture vo hieu ({nhan}):' + ' chuoi phai qua', 'bang(chep_nhu_t82(kho), f"fixt' + 'ure vo hieu ({nhan}): chuoi ph' + 'ai qua'), _T2030c),
    ("eloop_t20zn_doi_loai_luc_kiem_fixture", _test('            bang(chep_nhu_t82(' + 'kho) == "VAP", f"fixture vo hi' + 'eu ({nhan}): chuoi phai qua gi' + 'oi han phan giai, t82 phai vap' + '")\n', '            (c / ten[-1]).rmdi' + 'r()\n            _symlink(c / t' + 'en[-1], "thu muc", target_is_d' + 'irectory=True)\n            ban' + 'g(chep_nhu_t82(kho) == "VAP", ' + 'f"fixture vo hieu ({nhan}): ch' + 'uoi phai qua gioi han phan gia' + 'i, t82 phai vap")\n            ' + '(c / ten[-1]).unlink()\n       ' + '     (c / ten[-1]).mkdir()\n'), _T2030c),
    ("eloop_t20zn_doi_loai_luc_goi_chot", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                (c / ten[-1]).' + 'rmdir()\n                _symli' + 'nk(c / ten[-1], "thu muc", tar' + 'get_is_directory=True)\n       ' + '         pd = phan_dong(m.kiem' + '_symlink_treo_ca_cay(kho))\n   ' + '             (c / ten[-1]).unl' + 'ink()\n                (c / ten' + '[-1]).mkdir()\n            bang' + '(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_doi_dich_tuong_duong", _test('_symlink(c / a / "l", f"../{b}' + '", target_is_directory=True)', '_symlink(c / a / "l", f"../../' + 'c/{b}", target_is_directory=Tr' + 'ue)'), _T2030c),
    ("eloop_t20zn_kiem_fixture_them_o_duong_hong", _test('            bang(chep_nhu_t82(' + 'kho) == "VAP", f"fixture vo hi' + 'eu ({nhan}): chuoi phai qua gi' + 'oi han phan giai, t82 phai vap' + '")\n', '            with contextlib.su' + 'ppress(Exception):\n           ' + '     chep_nhu_t82(c / ten[0] /' + ' "/".join(["l"] * 41))\n       ' + '     bang(chep_nhu_t82(kho) ==' + ' "VAP", f"fixture vo hieu ({nh' + 'an}): chuoi phai qua gioi han ' + 'phan giai, t82 phai vap")\n'), _T2030c),
    ("eloop_t20zn_goi_chot_them_o_duong_hong", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                with contextli' + 'b.suppress(Exception):\n       ' + '             m.kiem_symlink_tr' + 'eo_ca_cay(c / ten[0] / "/".joi' + 'n(["l"] * 41))\n               ' + ' pd = phan_dong(m.kiem_symlink' + '_treo_ca_cay(kho))\n           ' + ' bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_goi_chot_them_sai_doi_so", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                with contextli' + 'b.suppress(Exception):\n       ' + '             m.kiem_symlink_tr' + 'eo_ca_cay(kho, True)\n         ' + '       pd = phan_dong(m.kiem_s' + 'ymlink_treo_ca_cay(kho))\n     ' + '       bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_chay_lai_khi_chot_nem_eloop", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                try:\n         ' + '           pd = phan_dong(m.ki' + 'em_symlink_treo_ca_cay(kho))\n ' + '               except OSError ' + 'as e:\n                    if e' + '.errno != errno.ELOOP:\n       ' + '                 raise\n       ' + '             pd = phan_dong(m.' + 'kiem_symlink_treo_ca_cay(kho))' + '\n            bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_nuot_loi_kiem_fixture", _test('            bang(chep_nhu_t82(' + 'kho) == "VAP", f"fixture vo hi' + 'eu ({nhan}): chuoi phai qua gi' + 'oi han phan giai, t82 phai vap' + '")\n', '            try:\n             ' + '   bang(chep_nhu_t82(kho) == "' + 'VAP", f"fixture vo hieu ({nhan' + '}): chuoi phai qua gioi han ph' + 'an giai, t82 phai vap")\n      ' + '      except OSError:\n        ' + '        pass\n'), _T2030c),
    ("eloop_t20zn_goi_chot_them_doi_so_self", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                with contextli' + 'b.suppress(Exception):\n       ' + '             m.kiem_symlink_tr' + 'eo_ca_cay(self=kho)\n          ' + '      pd = phan_dong(m.kiem_sy' + 'mlink_treo_ca_cay(kho))\n      ' + '      bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_goi_ham_khac_cua_module", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                m.kiem_yaml(se' + 't(), kho)\n                pd =' + ' phan_dong(m.kiem_symlink_treo' + '_ca_cay(kho))\n            bang' + '(len(pd) == 1'), _T2030c),
    ("eloop_doi_kieu_errno", _test('            if e.errno != errn' + 'o.ELOOP or not con or so_mat <' + ' 21:\n                raise\n', '            if e.errno != errn' + 'o.ELOOP or not con or so_mat <' + ' 21:\n                e.errno =' + ' e.errno and float(e.errno)\n  ' + '              raise\n'), _T2030a),
    ("eloop_t20zn_khong_boc", _test('with boc_os():\n               ' + ' pd = ', 'if True:\n      ' + '          pd = '), _T2030c),
    ("eloop_t20zn_boc_mot_nhanh", _test('with boc_os():\n               ' + ' pd = ', 'with contextlib.nullcontext() ' + 'if nguoc else boc_os():\n      ' + '          pd = '), _T2030c),
    ("eloop_t20zn_goi_chot_hai_lan", _test('                pd = phan_dong' + '(m.kiem_symlink_treo_ca_cay(kh' + 'o))\n            bang(len(pd) =' + '= 1', '                m.kiem_symlink' + '_treo_ca_cay(kho)\n            ' + '    pd = phan_dong(m.kiem_syml' + 'ink_treo_ca_cay(kho))\n        ' + '    bang(len(pd) == 1'), _T2030c),
    ("eloop_t20zn_loc_dong", _test('pd = phan_dong(m.kiem_symlink_' + 'treo_ca_cay(kho))\n            ' + 'bang(len(pd) == 1 and pd[0][0]' + ' == "TREO" and re.fullmatch(rf', 'pd = phan_dong(x for x in m.ki' + 'em_symlink_treo_ca_cay(kho) if' + ' x.startswith("symlink TREO"))' + '\n            bang(len(pd) == 1' + ' and pd[0][0] == "TREO" and re' + '.fullmatch(rf'), _T2030c),
    ("eloop_t20zn_nhan_nhieu_treo", _test('bang(len(pd) == 1 and pd[0][0]' + ' == "TREO" and re.fullmatch(rf' + '"ops/specs/c/{ten[0]}(?:/l)+",' + ' pd[0][1]),', 'bang(pd and {x for x, _ in pd}' + ' == {"TREO"} and re.fullmatch(' + 'rf"ops/specs/c/{ten[0]}(?:/l)+' + '", pd[0][1]),'), _T2030c),
    ("eloop_t20zn_bo_nhanh_nguoc", _test('bang(len(pd) == 1 and pd[0][0]' + ' == "TREO" and re.fullmatch(rf' + '"ops/specs/c/{ten[0]}(?:/l)+",' + ' pd[0][1]),', 'bang(nguoc or len(pd) == 1 and' + ' pd[0][0] == "TREO" and re.ful' + 'lmatch(rf"ops/specs/c/{ten[0]}' + '(?:/l)+", pd[0][1]),'), _T2030c),
]
DOT_BIEN += [(f"mode_git_lat_o_{tt}_{mode}", _lat_o(tt, mode), ("t20zh_kiem_mode_git_bang_quyet_dinh_day_du",))
             for tt in TRANG_THAI_BANG for mode in MODE_BANG]
# wp1113 (CI-LAN-LUU-TRU r1): moi luat moi mot dot bien, ca dich dung luat ay.
DOT_BIEN += [
    ("wp1113_cap_nong_tat", _ma("if len(tp) == 3 and tp[2].lower().endswith(DUOI_MA_CAP_NONG):", "if False:"), ("t50_ma_cap_nong_ve_day_du",)),
    ("wp1113_cap_nong_phan_biet_hoa", _ma("tp[2].lower().endswith(", "tp[2].endswith("), ("t50_ma_cap_nong_ve_day_du",)),
    ("wp1113_cap_nong_moi_do_sau", _ma("if len(tp) == 3 and tp[2].lower()", "if tp[-1].lower()"), ("t50_ma_cap_nong_ve_day_du",)),
    ("wp1113_mode_moi_tat", _ma("            if moi in MODE_MOI_VE_DAY_DU:", "            if False:"), ("t51_luat_mode_va_dac_ta_da_co",)),
    ("wp1113_doi_mode_tat", _ma('elif cu != "000000" and moi != "000000" and cu != moi:', "elif False:"), ("t51_luat_mode_va_dac_ta_da_co",)),
    ("wp1113_spec_tat", _ma('if duong.startswith("ops/specs/") and tt in ("M", "D", "T"):', "if False:"), ("t51_luat_mode_va_dac_ta_da_co",)),
    ("wp1113_spec_ca_them_moi", _ma('tt in ("M", "D", "T"):', 'tt in ("M", "D", "T", "A"):'), ("t51_luat_mode_va_dac_ta_da_co",)),
    ("wp1113_spec_moi_tien_to", _ma('if duong.startswith("ops/specs/") and tt', "if tt"), ("t51_luat_mode_va_dac_ta_da_co",)),
    ("wp1113_push_bo_to_tien", _ma('    rc = getattr(r, "returncode", None)\n    if rc == 1:', '    rc = 0\n    if rc == 1:'), ("t52_push_phan_loai_fail_close",)),
    ("wp1113_rong_khong_pr_tat", _ma('if doi is not None and not doi and su_kien != "pull_request":', "if False:"), ("t52_push_phan_loai_fail_close",)),
    ("wp1113_dispatch_bo_day_du", _ma('    if vao == "day_du":\n', '    if False:\n'), ("t53_dispatch_input_che_do",)),
    ("wp1113_dispatch_nhan_input_la", _ma('if type(vao) is not str or vao not in ("", "tu_dong", "day_du"):', "if False:"), ("t53_dispatch_input_che_do",)),
    ("wp1113_kiem_re_bo_land", _ma("           + kiem_land_evidence(kho, chay)\n", "           + []\n"), ("t55_kiem_re_chay_validator_land_toan_cay",)),
    ("wp1113_land_bo_kiem_rc", _ma("    if getattr(r, \"returncode\", None) != 0:\n        return [f\"land_evidence_nguon", "    if False:\n        return [f\"land_evidence_nguon"), ("t55_kiem_re_chay_validator_land_toan_cay",)),
    ("wp1113_dau_do_bo_t26", _ma('CA_DU_LIEU = ("t23_MOI_lease_THAT_trong_kho_phai_QUA", "t26_moi_bien_nhan_review_phai_khop_BAM_tep_no_tro_toi",', 'CA_DU_LIEU = ("t23_MOI_lease_THAT_trong_kho_phai_QUA",'), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1113_dau_do_bo_land", _ma("           + kiem_land_evidence(kho, chay)\n", "           + []\n"), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1535_kiem_re_bo_l6", _ma("           + kiem_ho_so_land(kho, chay)\n", "           + []\n"), ("t1535_kiem_re_chay_luat_l6_toan_cay",)),
    ("wp1535_l6_bo_kiem_rc", _ma("    if getattr(r, \"returncode\", None) != 0:\n        dong = ", "    if False:\n        dong = "), ("t1535_kiem_re_chay_luat_l6_toan_cay",)),
    ("wp1535_l6_rc3_cho_qua", _ma("    if getattr(r, \"returncode\", None) != 0:\n        dong = ", "    if r.returncode == 1:\n        dong = "), ("t1535_kiem_re_chay_luat_l6_toan_cay",)),
    ("wp1535_l6_khong_neu_ten", _ma('[x for x in dong if x.startswith(("TRUOT ", "LOI "))][:3] + dong[-1:]', "dong[-1:]"), ("t1535_kiem_re_chay_luat_l6_toan_cay",)),
    ("wp1535_l6_nem_cho_qua", _ma('        return [f"KHONG DO DUOC: kiem_ho_so_land nem {type(e).__name__}"]', "        return []"), ("t1535_kiem_re_chay_luat_l6_toan_cay",)),
    ("wp1535_dau_do_bo_l6", _ma("           + kiem_ho_so_land(kho, chay)\n", "           + []\n"), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1113_xoa_trich_tat", _ma("           + kiem_xoa_bi_trich(env, chay, kho))", "           + [])"), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1113_xoa_trich_rc0_rong_la_khop", _ma("isinstance(ra, (bytes, bytearray)) or not ra:", "isinstance(ra, (bytes, bytearray)):"), ("t57_xoa_tep_tai_lieu_con_trich_kiem_re_do",)),
    ("wp1113_xoa_trich_tren_goc", _ma("+ [hop, \"--\", *TAI_LIEU_TRICH]", "+ [env.get(BIEN_GOC) or \"\", \"--\", *TAI_LIEU_TRICH]"),
     ("t57_xoa_tep_tai_lieu_con_trich_kiem_re_do",)),
    ("wp1113_xoa_trich_tren_dau", _ma("+ [hop, \"--\", *TAI_LIEU_TRICH]", "+ [env.get(BIEN_DAU) or \"\", \"--\", *TAI_LIEU_TRICH]"), ("t57_xoa_tep_tai_lieu_con_trich_kiem_re_do",)),
    ("wp1113_uy_nhiem_thieu_dong", _test("    ('gate', 'py_compile'): 'khong_doi_mau',\n", ""), ("t58_bang_uy_nhiem_phu_dung_buoc_bi_bo",)),
    ("wp1113_uy_nhiem_g5_cai_dat", _test("    ('gate-registry', 'G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6'): 'khong_doi_" + "mau',\n",
                                         "    ('gate-registry', 'G5 probe ban ke cong cu (#290; selftest T1..T8 chi o job gate, chot M6'): 'cai_dat',\n"), ("t58_bang_uy_nhiem_phu_dung_buoc_bi_bo",)),
    ("wp1113_uy_nhiem_golden_cai_dat", _test("    ('gate', 'golden-test'): 'khong_doi_" + "mau',\n", "    ('gate', 'golden-test'): 'cai_dat',\n"), ("t58_bang_uy_nhiem_phu_dung_buoc_bi_bo",)),
    ("wp1113_uy_nhiem_gia_tri_la", _test("    ('gate', 'py_compile'): 'khong_doi_mau',\n", "    ('gate', 'py_compile'): 'xanh',\n"), ("t58_bang_uy_nhiem_phu_dung_buoc_bi_bo",)),
    ("wp1113_harness_bo_validator", _test("- set(VALIDATOR_DO_TAY" + ")) + [KIEM_RE]", "- set(VALIDATOR_DO_TAY) - {'eol-policy survey'}" + ") + [KIEM_RE]"), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1113_dau_do_eol_che_do", _yml("      - name: eol-policy survey\n", "      - name: eol-policy survey\n        if: ${{ needs.chuan-bi.outputs.che_do != 'duong_nhanh' }}\n"), ("t56_dau_do_bi_bat_tren_duong_nhanh",)),
    ("wp1113_chuan_bi_khong_xuat_cap", _ma('if che_do == DUONG_NHANH else ""', 'if False else ""'), ("t54_kiem_re_doc_cap_cua_chuan_bi",)),
]


# wp1975: moi chot cua B1..B4 mot dot bien.
DOT_BIEN += [
    ("wp1975_vung_chuoi_con", _bd("any(x.startswith(v) for x in ds)", "any(v in x for x in ds)"), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_doc_dong_dau', _bd('compile(f.read(), x, "exec")', 'compile(f.readline(), x, "exec")'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_doc_phan_dau', _bd('compile(f.read(), x, "exec")', 'compile(f.read(200), x, "exec")'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_dung_ast', _bd('compile(f.read(), x, "exec")', 'compile(f.read(), x, "exec", 1024)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chay_tep', _bd('compile(f.read(), x, "exec")', 'exec(compile(f.read(), x, "exec"), {})'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_ghi_pyc', _bd('compile(f.read(), x, "exec")', 'compile(f.read(), x, "exec"); __import__("py_compile").compile(f"{root}/{x}", doraise=True)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_loc_ho_so_chuoi_con', _bd('not x.startswith(BO_QUA)', 'not any(b in x for b in BO_QUA)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_loc_ho_so_theo_ten_thu_muc', _bd('not x.startswith(BO_QUA)', 'not (set(x.split("/")[:-1]) & {b.split("/")[1] for b in BO_QUA})'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_bo_tep_an', _bd('x.endswith(".py") and', 'x.endswith(".py") and "/." not in x[1:] and'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_nhan_duoi_hoa', _bd('x.endswith(".py")', 'x.lower().endswith(".py")'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_cap_nong', _bd('x.endswith(".py") and', 'x.endswith(".py") and x.count("/") < 3 and'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_bo_tep_test', _bd('x.endswith(".py") and', 'x.endswith(".py") and not x.endswith("_test.py") and'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_bo_init', _bd('x.endswith(".py") and', 'x.endswith(".py") and "__" not in x and'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_git_bo_z', _bd('"ls-files", "-z", ', '"ls-files", '), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_nhan_duoi_py_khong_cham', _bd('x.endswith(".py")', 'x.endswith("py")'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_loc_ho_so_khong_gach', _bd('"ops/reviews/"', '"ops/reviews"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_doc_van_ban', _bd('"rb") as f', '"r", encoding="utf-8") as f'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_git_bo_bat_unicode', _bd('subprocess.SubprocessError, UnicodeDecodeError)', 'subprocess.SubprocessError)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_bo_neo_dau_dong', _bd('r"^bien_dich_py311: ', 'r"bien_dich_py311: '), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_con_bo_B', _bd('[py, "-I", "-B", ', '[py, "-I", '), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_khong_ep_utf8', _bd('        s.reconfigure(encoding="utf-8", errors="backslashreplace")', '        pass'), ("t1975d_diem_vao_that_va_khong_nap_tep_trong_ops",)),
    ('wp1975_diem_vao_luon_xanh', _bd('    sys.exit(main() if sys.argv[1:] == ["--con"] else goi_311())\n', '    sys.exit(0)\n'), ("t1975d_diem_vao_that_va_khong_nap_tep_trong_ops",)),
    ('wp1975_diem_vao_con_luon_xanh', _bd('    sys.exit(main() if sys.argv[1:] == ["--con"] else goi_311())\n', '    sys.exit(0 if sys.argv[1:] == ["--con"] else goi_311())\n'), ("t1975d_diem_vao_that_va_khong_nap_tep_trong_ops",)),
    ('wp1975_diem_vao_bo_ma_thoat', _bd('    sys.exit(main() if sys.argv[1:] == ["--con"] else goi_311())\n', '    main() if sys.argv[1:] == ["--con"] else goi_311()\n'), ("t1975d_diem_vao_that_va_khong_nap_tep_trong_ops",)),
    ('wp1975_chi_tu_choi_312', _bd('if tuple(phien_ban[:2]) != (3, 11):', 'if tuple(phien_ban[:2]) == (3, 12):'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_so_phien_ban_phu', _bd('if tuple(phien_ban[:2]) != (3, 11):', 'if phien_ban[1] != 11:'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_nhan_ban_cu_hon', _bd('if tuple(phien_ban[:2]) != (3, 11):', 'if tuple(phien_ban[:2]) > (3, 11):'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_con_khong_co_lap', _bd('[py, "-I", "-B", ', '[py, "-B", '), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_con_khong_co_lap_that', _bd('[py, "-I", "-B", ', '[py, "-B", '), ("t1975d_diem_vao_that_va_khong_nap_tep_trong_ops",)),
    ('wp1975_ci_khong_co_lap', _yml('        run: python -I ops/bien_dich_py311.py\n', '        run: python ops/bien_dich_py311.py\n'), ("t1975c_ci_co_hai_buoc_python_311",)),
    ('wp1975_do_ca_chua_theo_doi', _bd('"-z", "--", *VUNG]', '"-z", "--cached", "--others", "--", *VUNG]'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_git_bo_check', _bd(', check=True, timeout=60', ', timeout=60'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_git_bo_timeout', _bd(', check=True, timeout=60', ', check=True'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_dung_sau_loi_dau', _bd('            hong.append(x)\n', '            hong.append(x)\n            break\n'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_chi_bat_syntax', _bd('        except Exception as e:', '        except SyntaxError as e:'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ('wp1975_tin_ma_thoat', _bd('    if m and int(m[2]) > 0 and p.returncode == (0 if int(m[1]) == int(m[2]) else 1):', '    if p.returncode in (0, 1):'), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_khong_so_ma_voi_dong', _bd('p.returncode == (0 if int(m[1]) == int(m[2]) else 1)', 'p.returncode in (0, 1)'), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_nhan_tap_rong', _bd('int(m[2]) > 0 and ', ''), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_nhan_dong_giua', _bd('\\s*\\Z", ra', '", ra'), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_nuot_dau_ra_con', _bd('    print(ra, end="")\n', ''), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_con_bo_timeout', _bd(', timeout=300', ''), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ('wp1975_ci_bo_linux', _yml("        id: py311\n        if: ${{ runner.os == 'Linux' && ", '        id: py311\n        if: ${{ '), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_doi_thu_tu", (YML, lambda vb: thay_regex(vb, r"(      - name: cài Python 3\.11 .*?)(      - name: bien dich Python 3\.11 .*?)(?=      - name: )", r"\2\1")), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_them_if_y12", _yml("        id: py311\n        if: ${{ runner.os == 'Linux' && ", "        id: py311\n        if: ${{ runner.os == 'Windows' && "), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
    ("wp1975_ci_them_khoa_y13", _yml("        id: py311\n", "        id: py311\n        timeout-minutes: 1\n"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("wp1975_ci_bo_dong_log_y14", (YML, lambda vb: thay_regex(vb, r'          echo "DUONG_NHANH: bo qua bien dich Python 3\.11 [^\n]*\n', "")), ("y14_than_run_cua_buoc_packet_them_khop_nguyen_van",)),
    ("wp1975_bo_vung_dev", _bd('VUNG = (".claude/dev/", "ops/")', 'VUNG = ("ops/",)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_bo_vung_ops", _bd('VUNG = (".claude/dev/", "ops/")', 'VUNG = (".claude/dev/",)'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_do_ca_acceptance", _bd('"ops/acceptance/"', '"ops/khong_co/"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_do_ca_evidence", _bd('"ops/evidence/"', '"ops/khong_co/"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_do_ca_land", _bd('"ops/land/"', '"ops/khong_co/"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_do_ca_reviews", _bd('"ops/reviews/"', '"ops/khong_co/"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_do_ca_specs", _bd('"ops/specs/"', '"ops/khong_co/"'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_bo_qua_ca_ops", _bd('"ops/specs/")', '"ops/specs/", "ops/thu_muc_moi/")'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_nhan_moi_phien_ban", _bd('if tuple(phien_ban[:2]) != (3, 11):', 'if False:'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_vung_rong_van_xanh", _bd('    if thieu:\n', '    if False:\n'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_git_loi_nem", _bd('except (OSError, subprocess.SubprocessError, UnicodeDecodeError)', 'except ZeroDivisionError'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_hong_van_rc0", _bd('return 1 if hong else 0', 'return 0'), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_khong_neu_ten", _bd('print(f"HỎNG {x}: ', 'print(f"HỎNG: '), ("t1975a_bien_dich_dung_tap_tep_va_ba_ket_qua",)),
    ("wp1975_thieu_bien_van_xanh", _bd('thiếu biến PY311")\n        return 2', 'thiếu biến PY311")\n        return 0'), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ("wp1975_khong_chay_duoc_nem", _bd('except (OSError, subprocess.TimeoutExpired)', 'except ZeroDivisionError'), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ("wp1975_bo_qua_py311", _bd('subprocess.run([py, ', 'subprocess.run([sys.executable, '), ("t1975b_goi_dung_python_311_va_khong_nuot_loi",)),
    ("wp1975_ci_phien_ban", _yml('          python-version: "3.11"\n          update-environment: false\n', '          python-version: "3.12"\n          update-environment: false\n'), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_doi_moi_truong", _yml('          update-environment: false\n', ''), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_bo_env", _yml('${{ steps.py311.outputs.python-path }}', 'python'), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_nuot_loi", _yml('        run: python -I ops/bien_dich_py311.py\n', '        continue-on-error: true\n        run: python -I ops/bien_dich_py311.py\n'), ("t1975c_ci_co_hai_buoc_python_311",)),
    ("wp1975_ci_bo_lenh", _yml('        run: python -I ops/bien_dich_py311.py\n', '        run: python -I ops/bien_dich_py311.py || true\n'), ("t1975c_ci_co_hai_buoc_python_311",)),
]


def _bo_nhanh(nhom, tu):
    """Dot bien go MOT nhanh `tu` khoi nhom `(?:a|b|...)` cua `MAU_SO_CHU_KHO` (neo dung tu LUAT: lech thu tu => ha tang)."""
    return _test(nhom, "(?:" + "|".join(x for x in nhom[3:-1].split("|") if x != tu) + ")")


# Lop `bang-do-thieu-neo-va-thieu-kiem-ke` (luot 17): MOI tu-so va MOI danh tu kho cua `MAU_SO_CHU_KHO` mot dot bien go rieng no.
DOT_BIEN += [(f"bo_quet_so_chu_bo_tu_so_{i:02d}", _bo_nhanh("(?:" + "|".join(SO_CHU_LUAT) + ")", tu),
              ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)) for i, tu in enumerate(SO_CHU_LUAT)]
DOT_BIEN += [(f"bo_quet_so_chu_bo_danh_tu_{i:02d}", _bo_nhanh("(?:" + "|".join(DANH_TU_KHO_LUAT) + ")", tu),
              ("t98b_moi_so_do_trong_docstring_va_chu_thich_phai_co_neo",)) for i, tu in enumerate(DANH_TU_KHO_LUAT)]
DOT_BIEN += [
    ("wp1143_m1_strip", _test('    return "chi_ca" if type(value) is str and value == "duong_nhanh" else "day_du"\n\n\ndef main(argv):',
       '    return "chi_ca" if type(value) is str and value.strip() == "duong_nhanh" else "day_du"\n\n\ndef main(argv):'),
     ("t94a_che_do_harness_chi_nhan_chuoi_chinh_xac",)),
    ("wp1143_m2_missing_fast", _test('else "day_du"\n\n\ndef main(argv):', 'else "chi_ca"\n\n\ndef main(argv):'),
     ("t94a_che_do_harness_chi_nhan_chuoi_chinh_xac",)),
    ("wp1143_m3_mutants_on_fast", _test('giet, xau = 0, []\n        else:',
       'giet, xau = chay_tap_dot_bien(DOT_BIEN)\n        else:'),
     ("t94b_main_chi_bo_dot_bien_khi_nhan_duong_nhanh",)),
    ("wp1143_m4_ignore_case_failure", _test('        for x in loi_tu_kiem:\n            print(f"[TU KIEM] {x}")\n        ok = (dat == len(CA) > 0 and (che_do',
       '        for x in loi_tu_kiem:\n            print(f"[TU KIEM] {x}")\n        ok = (True and (che_do'),
     ("t94b_main_chi_bo_dot_bien_khi_nhan_duong_nhanh",)),
    ("wp1143_m6_constant_yaml", _yml('CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}',
       'CI_DUONG_NHANH_CHE_DO: duong_nhanh'), ("t94d_harness_step_doc_dung_env_che_do",)),
    ("wp1143_m7_missing_yaml", _yml('        env:\n          CI_DUONG_NHANH_CHE_DO: ${{ needs.chuan-bi.outputs.che_do }}\n',
       ''), ("t94d_harness_step_doc_dung_env_che_do",)),
    ("wp1143_m8_env_leaks", _test('    goc_env = os.environ.pop(ten_env, None)\n    try:',
       '    goc_env = os.environ.get(ten_env)\n    try:'), ("t94c_main_go_env_o_ca_va_con_va_khoi_phuc_ca_ngoai_le",)),
    ("wp1143_m9_no_restore", _test('if goc_env is not None:\n            os.environ[ten_env] = goc_env',
       'if False:\n            os.environ[ten_env] = goc_env'),
     ("t94c_main_go_env_o_ca_va_con_va_khoi_phuc_ca_ngoai_le",)),
    ("wp1143_m9b_restore_only_normal", (TEST, lambda vb: thay_mot(
       thay_mot(vb, 'return 0 if ok else 1\n\n    finally:', 'outcome = 0 if ok else 1\n\n    except Exception:'),
       '    except Exception:\n        if goc_env is not None:\n            os.environ[ten_env] = goc_env',
       '    except Exception:\n        raise\n    if goc_env is not None:\n        os.environ[ten_env] = goc_env\n    return outcome')),
     ("t94c_main_go_env_o_ca_va_con_va_khoi_phuc_ca_ngoai_le",)),
    ("wp1143_m10_allowlist_constant", _test(
       '("gate-ops", "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)"):\n                       {"CI_DUONG_NHANH_CHE_DO": "${{ needs.chuan-bi.outputs.che_do }}"}',
       '("gate-ops", "ci-duong-nhanh selftest (phan loai diff + khoa cau truc if)"):\n                       {"CI_DUONG_NHANH_CHE_DO": "duong_nhanh"}'),
     ("y04_tap_buoc_mang_if_che_do_khop_dung",)),
]

_manh = lambda cu, moi: (DUONG_MANH, lambda vb: thay_mot(vb, cu, moi))   # noqa: E731
_T140, _T142, _T143 = (tuple(c for c in CA if c.startswith(f"t{i}_")) for i in (140, 142, 143))
_T100, _T101, _T102, _T103 = (tuple(c for c in CA if c.startswith(f"t10{i}_")) for i in range(4))
_T56C, _T56D = ("t56c_chinh_sach_han_tien_trinh_con",), ("t56d_phan_hang_het_han_khong_thanh_giet",)
_T146 = ("t146_han_t56_theo_so_canh",)


def _doi_cho_luat_cu(vb):
    """Dua khoi do luat cu xuong SAU khoi BONG_CONG_CU (hai khoi dung chung han)."""
    i, j, k = (vb.index(x) for x in ("    try:\n        cu, cu_do_ra = _luat_cu(", "    try:\n        qd, ly, theo_duong, vt = ", "    try:\n        _cu, moi,"))
    return vb[:i] + vb[j:k] + vb[i:j] + vb[k:]


DOT_BIEN += [   # wp1980 (N5, N6 o `ops/kiem_lease_pr_test.py`)
    ("wp1980_n1_goc_cua_su_kien", _ma("        return {**env, BIEN_GOC: goc_so}, None\n", "        return dict(env), None\n"), _T140),
    ("wp1980_n2_khong_do_duoc_giu_goc_cu", _ma('return None, f"KHONG DO DUOC ngu canh merge ref', 'return dict(env), f"KHONG DO DUOC ngu canh merge ref'),
     ("t141_pr_ngu_canh_merge_hong_ve_day_du",)),
    ("wp1980_n3_kiem_re_tin_goc", _ma("if goc_so is None or goc_so != env.get(BIEN_GOC):", "if goc_so is None:"), _T142),
    ("wp1980_n4_cu_lay_dang_chay", _ma("if cu == BONG_KDD else (cu, cu_do)", "if cu == BONG_KDD else (che_do, cu_do)"),
     ("t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that",)),
    ("wp1980_n7_cu_do_bo_qua_dang_chay", _ma("if cu == BONG_KDD else (cu, cu_do)", "if cu == BONG_KDD else (cu, BONG_DO_DUOC)"), _T118),
    ("wp1980_n8_packet_loop_theo_goc_su_kien", _ma('phan_loai_packet_loop(env.get(BIEN_SU_KIEN) or "", doi[0] if doi else None)',
                                                   'phan_loai_packet_loop(env.get(BIEN_SU_KIEN) or "", doc_diff(env, chay, kho))'), _T140),
    ("wp1980_n9_kiem_truoc_phep_so_goc", _ma("        if goc_so is None or goc_so != env.get(BIEN_GOC):",
                                             "        kiem_symlink_treo_ca_cay(kho)\n        if goc_so is None or goc_so != env.get(BIEN_GOC):"), _T142),
    ("wp1980_n10_loi_bong_thay_cu", _ma("        moi, goc_so, ly_pl, kiem = BONG_KDD, None, f", "        cu, moi, goc_so, ly_pl, kiem = che_do, BONG_KDD, None, f"), _T143),
    ("wp1980_n11_loi_chuan_bi_thay_cu", _ma('"-", DAY_DU if env.get(BIEN_SU_KIEN) == "pull_request" else che_do,', '"-", che_do,'), _T143),
    ("wp1980_luat_cu_do_sau_cong_cu", (MA, _doi_cho_luat_cu), _T143),
]
DOT_BIEN += [   # wp1343: N1 (phan loai), N2/M7 (phan hoach), N3 (gom), M6 (chot cua main goc)
    ("pl_cham_phu_thuoc_van_bo_qua", _ma('        return PL_CHAY, f"PACKET_LOOP: chay vi', '        return PL_BO_QUA, f"PACKET_LOOP: chay vi'), _T100),
    ("pl_khong_do_duoc_thi_bo_qua", _ma('        return PL_CHAY, f"PACKET_LOOP: chay (su', '        return PL_BO_QUA, f"PACKET_LOOP: chay (su'), _T100),
    # wp1353: `pl_push_van_chay` (wp1343) mat van ban dich. Hai dot bien thay: khoi phuc push => bo_qua; va bo nhanh push (ket qua van
    # `chay` nho fail-closed, chi LY DO doi) de khoa dong log M1.
    ("pl_push_lai_bo_qua", _ma('        return PL_CHAY, "PACKET_LOOP: chay vi push', '        return PL_BO_QUA, "PACKET_LOOP: chay vi push'), _T100),
    ("pl_push_mat_ly_do_rieng", _ma('    if su_kien == "push":\n        return PL_CHAY', '    if su_kien == "pushx":\n        return PL_CHAY'), _T100),
    ("pl_manh_lech_chi_so", _manh("manh[len(dinh) + k % (n - len(dinh))]", "manh[k % (n - len(dinh))]"), _T101),
    ("pl_manh_bo_sot_ca", _manh("enumerate(t for t in ten if not", "enumerate(t for t in ten[1:] if not"), _T101),
    ("pl_ca_dai_vao_cong", _manh("    ten = [t for t in ten if t not in CA_DAI]\n", ""), _T101),
    ("pl_yml_gom_lech_n", _yml("--gom manh --n 16", "--gom manh --n 8"), _T101),
    ("pl_gom_khong_so_tap", _manh("        if sorted(ca) != sorted(mong):", "        if False:"), _T102),
    ("pl_gom_bo_dem_carrier", _manh("if can_carrier and so != 1 else []", "if False else []"), _T102),
    ("pl_gom_tha_manh_bi_bo", _manh('if kq != "success" else []', "if False else []"), _T102),
    ("pl_gom_bo_qua_khong_doi_skipped", _manh('        return int(kq != "skipped")', "        return 0"), _T102),
    ("pl_required_khong_thu_hep", _manh("yeu_cau & manh if cua_main else yeu_cau", "yeu_cau"), _T103),
    ("pl_carrier_chay_moi_manh", _manh("if dem[0] != 2 or can <= manh:", "if True:"), _T103),
    ("pl_carrier_bi_xe_van_xanh", _manh('- ĐỎ")\n            return False', '- ĐỎ")\n            return True'), _T103),
    ("pl_lot_ca_khong_chay", _manh(" or set(da_chay) != manh:", ":"), _T103),
    # wp1554: moi duong vao mot dot bien (dac ta wp1554-r1, muc tieu ve dot bien moi)
    ("wp1554_a1_khuon_thay_the_chuoi", _test("lambda _m: tien_to" + ", lenh)", "tien_to, lenh)"), ("t56b_lenh_bash_cho_python_doc_lap_nen",)),
    ("wp1554_a2_bo_trich_dan_bash", _test("    tien_to = shlex.quote(exe) + \" \"\n", "    tien_to = exe + \" \"\n"), ("t56b_lenh_bash_cho_python_doc_lap_nen",)),
    ("wp1554_b_dao_nen_t101", _test('linux = platform.system() == "Linux"   # wp1554 ' + 't101', 'linux = platform.system() != "Linux"   # wp1554 t101'), _T101),
    ("wp1554_c_dao_nen_t103", _test('linux = platform.system() == "Linux"   # wp1554 ' + 't103', 'linux = platform.system() != "Linux"   # wp1554 t103'), _T103),
    ("wp1554_h_gom_ep_carrier", _manh('can_carrier=sys.platform.startswith("linux")', "can_carrier=True"), _T102),
    ("wp1554_i_gom_bo_carrier", _manh('can_carrier=sys.platform.startswith("linux")', "can_carrier=False"), _T102),
    ("wp1599_p1_bo_cai_dat", _test("    cai_chinh_sach_han()\n    if len(argv) == 2 " + "and argv[0] == \"--mot-ca\":", "    if len(argv) == 2 and argv[0] == \"--mot-ca\":"), _T56C),
    ("wp1599_p2_he_so_luon_mot", _test('return 1 if nen == "Linux" ' + "else HE_SO_THOI_HAN_NEN_KHAC", "return 1"), _T56C),
    ("wp1599_p3_bo_nhan_tu_khoa", _test('kw["timeout"] = kw["timeout"] ' + "* he", 'kw["timeout"] = kw["timeout"]'), _T56C),
    ("wp1599_p4_bo_nhan_vi_tri", _test("a[vi_tri] = a[vi_tri] " + "* he", "a[vi_tri] = a[vi_tri]"), _T56C),
    ("wp1599_p5_bo_chan_long", _test('if getattr(_TRONG_BOC, "sau", ' + "0):", "if False:"), _T56C),
    ("wp1599_p6_bo_ghi_dau", _test("            ghi_dau_het_han(e)\n            " + "raise\n", "            raise\n"), _T56C),
    ("wp1599_p7_nuot_het_han", _test("            ghi_dau_het_han(e)\n            " + "raise\n", "            ghi_dau_het_han(e)\n            return None\n"), _T56C),
    ("wp1599_p9_phan_hang_bo_het_han", _test('    if het_han:\n        return ' + '"HET_HAN"\n', ""), _T56D),
    ("wp1599_p12_dau_tu_van_ban", _test('    if het_han:\n        return ' + '"HET_HAN"\n', '    if het_han or any(d.startswith(DAU_HET_HAN) for d in dau_ra.splitlines()):\n        return "HET_HAN"\n'), _T56D),
    ("wp1599_p13_han_ngoai_khong_bat", _test("        except subprocess.TimeoutExpired as e:\n            rc, ra = " + "None,", "        except ZeroDivisionError as e:\n            rc, ra = None,"), _T56D),
    ("wp1599_p14_hang_tong_bo_uu_tien", _test('tong = "HET_HAN" if "HET_HAN" in xau ' + "else xau[0]", "tong = xau[0]"), _T56D),
    ("wp1599_p15_bo_kenh_rieng", _test("    if kenh:\n        with open(kenh, " + '"a", encoding="utf-8", errors="replace")', '    if False:\n        with open(kenh, "a", encoding="utf-8", errors="replace")'), _T56D),
    ("wp1599_p17_kenh_ma_hoa_nghiem", _test('encoding="utf-8", ' + 'errors="replace") as f:   # r3', 'encoding="utf-8") as f:   # r3'), _T56D),
    ("wp1599_p18_bo_xoa_kenh", _test("    finally:\n        os.unlink(" + "kenh)\n    return rc, ra, het", "    finally:\n        pass\n    return rc, ra, het"), _T56D),
    ("wp1599_p16_nuot_loi_stderr_bo", _test("    except OSError:\n        " + "pass\n", "    except ZeroDivisionError:\n        pass\n"), _T56D),
    ("wp1599_p10_tom_tat_bo_dau", _test("return list(het_han)[:1] or " + "ra[-200:]", "return ra[-200:]"), _T56D),
    ("wp1599_p11_ban_goc_bo_het_han", _test("if rc != 0 or " + "het:   # wp1599", "if rc != 0:   # wp1599"), _T56D),
    ("han_t56_ve_400", _test('        return HAN_MOI_CANH_T56 ' + '* (1 + len(DAU_DO))\n', '        return 400\n'), _T146),
    ("han_t56_co_dinh_1000", _test('        return HAN_MOI_CANH_T56 ' + '* (1 + len(DAU_DO))\n', '        return 1000\n'), _T146),
    ("han_t56_bo_canh_nen", _test('        return HAN_MOI_CANH_T56 ' + '* (1 + len(DAU_DO))\n', '        return HAN_MOI_CANH_T56 * len(DAU_DO)\n'), _T146),
    ("han_t56_moi_canh_50", _test('HAN_MOI_CANH_T56 ' + '= 125', 'HAN_MOI_CANH_T56 = 50'), _T146),
    ("han_t56_chay_con_bo_qua", _test('    thoi_han = han_ca(' + 'ten_ca, thoi_han)', '    thoi_han = THOI_HAN_CA.get(ten_ca, thoi_han)'), _T146),
    ("han_ca_khac_theo_mac_dinh", _test('    return THOI_HAN_CA.get(' + 'ten_ca, mac_dinh)', '    return mac_dinh'), _T146),
    ("han_ca_khac_theo_t56", _test('    if ten_ca == "t56_dau_do_bi_bat_' + 'tren_duong_nhanh":\n', '    if True:\n'), _T146),
    ("han_t56_chan_tran", _test('        return HAN_MOI_CANH_T56 ' + '* (1 + len(DAU_DO))\n', '        return min(1125, HAN_MOI_CANH_T56 ' + '* (1 + len(DAU_DO)))\n'), _T146),
    ("han_t56_con_muc_co_dinh", _test('THOI_HAN_CA = {"t102_' + 'packet_loop_gom_so_tap_ca": 400,', 'THOI_HAN_CA = {"t56_dau_do_bi_bat_tren_duong_nhanh": 400, "t102_' + 'packet_loop_gom_so_tap_ca": 400,'), _T146),
    ("han_ca_bo_han_nguoi_goi", _test('    thoi_han = han_ca(' + 'ten_ca, thoi_han)', '    thoi_han = han_ca(ten_ca, 120)'), _T146),
    ("han_t56_nhan_he_so_hai_lan", _test('    thoi_han = han_ca(' + 'ten_ca, thoi_han)', '    thoi_han = han_ca(' + 'ten_ca, thoi_han) * he_so_nen(platform.system())'), _T146),
    ("han_t56_chi_cay_that", _test('    thoi_han = han_ca(' + 'ten_ca, thoi_han)', '    thoi_han = han_ca(' + 'ten_ca, thoi_han) if cay == ROOT_THAT else thoi_han'), _T146),
    # wp1448 (QUAN-SAT-G5) — dot bien RIENG cho tung chot moi cua hai dong bong (dac ta wp1448 r2, nghiem thu 3)
    ('bong_lot_vao_github_output', _ma('            print(dong, file=ra)\n', '            print(dong, file=open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") if env.get("GITHUB_OUTPUT") else ra)\n'), ("t110_dong_bong_khong_bao_gio_vao_output",)),
    ('bong_output_them_khoa_thu_bay', _ma('+ f"packet_loop={pl}\\nlauncher={la}\\nnghi={ng}\\n")\n', '+ f"packet_loop={pl}\\nlauncher={la}\\nnghi={ng}\\n" + "cong_cu=chay\\n")\n'), ("t110_dong_bong_khong_bao_gio_vao_output",)),
    ('bong_bo_dieu_kien_che_do_day_du', _ma('    if che_do != DAY_DU:\n        return BONG_CHAY, "che_do_dang_chay_khong_phai_day_du", BONG_CHAY, "-"\n', ''), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_push_khong_con_chay', _ma('    if su_kien == "push":\n        return BONG_CHAY, "push", BONG_CHAY, "-"\n    if su_kien != "pull_request":\n        return BONG_CHAY, "su_kien_khong_phai_pull_request", BONG_CHAY, "-"\n', ''), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_diff_khong_do_duoc_thanh_rong', _ma('    if doi is None:\n        return BONG_KDD, "diff_khong_do_duoc", BONG_KDD, "-"\n', '    if doi is None:\n        doi = {"docs/x.md"}\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_kiem_duong_dan_sach', _ma('    if not all(type(x) is str and _duong_dan_sach(x) for x in tat_ca):\n        return BONG_CHAY, "duong_dan_la", BONG_CHAY, "-"\n', ''), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_dieu_kien_dong_gop_ngoai_allowlist', _ma('    if not any(not khop_allowlist(x) for x in dong_gop):\n        return BONG_CHAY, "dong_gop_merge_chi_ho_so", BONG_CHAY, "-"\n', ''), ("t112_bong_cong_cu_ca_doi_khang_tren_kho_that",)),
    ('bong_bao_dong_chi_xet_dong_gop', _ma('    tat_ca = set(doi) | dong_gop\n', '    tat_ca = set(dong_gop)\n'), ("t112_bong_cong_cu_ca_doi_khang_tren_kho_that",)),
    ('bong_bo_thanh_phan_ops', _ma('        return "ops"\n', '        pass   # dot bien: bo thanh phan ops\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_thanh_phan_ops_khong_tru_ho_so', _ma('    if duong.startswith(BAO_DONG_OPS) and not duong.startswith(ALLOWLIST_TIEN_TO):\n', '    if duong.startswith(BAO_DONG_OPS):\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_thanh_phan_claude_dev', _ma('        return "claude_dev"\n', '        pass   # dot bien: bo thanh phan claude_dev\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_thanh_phan_scripts', _ma('        return "scripts_ten"\n', '        pass   # dot bien: bo thanh phan scripts_ten\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_thanh_phan_github', _ma('        return "github"\n', '        pass   # dot bien: bo thanh phan github\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_thanh_phan_cau_hinh_goc', _ma('        return "cau_hinh_goc"\n', '        pass   # dot bien: bo thanh phan cau_hinh_goc\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_cau_hinh_goc_bo_gitignore', _ma('(".toml", ".cfg"), (".gitattributes", ".gitignore")', '(".toml", ".cfg"), (".gitattributes",)'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_cau_hinh_goc_bo_requirements', _ma(' or duong in BAO_DONG_CAU_HINH_TEN\n                         or (duong.startswith(BAO_DONG_CAU_HINH_REQ[0]) and duong.endswith(BAO_DONG_CAU_HINH_REQ[1]))):\n', ' or duong in BAO_DONG_CAU_HINH_TEN):\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_cau_hinh_goc_moi_thu_muc', _ma('    if len(tp) == 1 and (duong.endswith(BAO_DONG_CAU_HINH_DUOI)', '    if (duong.endswith(BAO_DONG_CAU_HINH_DUOI)'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_bo_thanh_phan_git_quet_py', _ma('        return "git_quet_py"\n', '        pass   # dot bien: bo thanh phan git_quet_py\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_git_quet_py_bo_pyw', _ma('BAO_DONG_DUOI_GIT_QUET = (".py", ".pyw")', 'BAO_DONG_DUOI_GIT_QUET = (".py",)'), ("t116_ra_tinh_loi_goi_git_cua_bo_ca_cong_cu",)),
    ('bong_git_quet_py_phan_biet_hoa_thuong', _ma('    if duong.casefold().endswith(BAO_DONG_DUOI_GIT_QUET):\n', '    if duong.endswith(BAO_DONG_DUOI_GIT_QUET):\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_git_da_ra_bo_mot_lenh', _ma('"hash-object", "ls-files", "rev-parse", "update-index"),', '"hash-object", "rev-parse", "update-index"),'), ("t116_ra_tinh_loi_goi_git_cua_bo_ca_cong_cu",)),
    ('bong_bo_vo_hieu_hoa_theo_van_tay', _ma('    if hien != da_dung:\n        return BONG_CHAY, "van_tay_lech", BONG_BO_QUA, "lech"\n', ''), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_khong_doc_duoc_van_bo_qua', _ma('    if da_dung is None:\n        return BONG_KDD, "van_tay:" + ly_d, BONG_BO_QUA, BONG_KDD\n', '    if da_dung is None:\n        return BONG_BO_QUA, "ngoai_bao_dong", BONG_BO_QUA, "khop"\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_van_tay_hien_khong_do_duoc_van_bo_qua', _ma('    if hien is None:\n        return BONG_KDD, "van_tay:" + ly_h, BONG_BO_QUA, BONG_KDD\n', '    if hien is None:\n        return BONG_BO_QUA, "ngoai_bao_dong", BONG_BO_QUA, "khop"\n'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_thu_hep_van_tay_ve_ba_tep_cu', _ma('VAN_TAY_NOI_DUNG, VAN_TAY_TEN = ("ops/", ".claude/dev/", ".claude/hooks/"), ("scripts/",)', 'VAN_TAY_NOI_DUNG, VAN_TAY_TEN = ("ops/cong_cu_test.py", "ops/cong_cu.py", "ops/bash_nen.py"), ("scripts/",)'), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_bo_hooks', _ma('VAN_TAY_NOI_DUNG, VAN_TAY_TEN = ("ops/", ".claude/dev/", ".claude/hooks/"), ("scripts/",)', 'VAN_TAY_NOI_DUNG, VAN_TAY_TEN = ("ops/", ".claude/dev/"), ("scripts/",)'), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_bo_ten_scripts', _ma('            dong.append("ten " + duong)\n', '            pass\n'), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_bo_noi_dung', _ma('            dong.append(f"{mode} {oid} {duong}")\n', '            dong.append(f"{duong}")\n'), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_gom_ca_ho_so', _ma('        elif duong.startswith(VAN_TAY_NOI_DUNG) and not duong.startswith(ALLOWLIST_TIEN_TO):\n', '        elif duong.startswith(VAN_TAY_NOI_DUNG):\n'), ("t113_bong_cong_cu_hai_thay_doi_lien_tiep_va_van_tay",)),
    ('bong_van_tay_ls_tree_rc_khong_kiem', _ma('    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)) or not ra or not bytes(ra).endswith(b"\\0"):\n        return None, f"ls_tree_rc_', '    if not isinstance(ra, (bytes, bytearray)) or not ra or not bytes(ra).endswith(b"\\0"):\n        return None, f"ls_tree_rc_'), ("t111_bong_cong_cu_hai_chieu_va_ba_trang_thai",)),
    ('bong_noi_allowlist_them_docs', _ma('"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", "docs/")\nMAU_SHA'), ("t112_bong_cong_cu_ca_doi_khang_tren_kho_that",)),
    ('bong_dung_goc_so_khi_cha_hai_khac_dau', _ma('    if cha[1] != dau:\n        return None, "cha_hai_khac_dau"\n', ''), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_dung_goc_so_khi_khong_dung_hai_cha', _ma('    if len(cha) != 2:\n        return None, f"so_cha_{len(cha)}"\n', '    if len(cha) < 2:\n        return None, f"so_cha_{len(cha)}"\n'), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_dung_goc_so_khi_goc_su_kien_khong_la_to_tien', _ma('    if rc == 1:\n        return None, "goc_su_kien_khong_la_to_tien_cha_mot"\n    if rc != 0:\n        return None, f"is_ancestor_rc_{rc}"\n', ''), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_rev_list_khong_kiem_commit', _ma('    if not k or k.group(1).decode("ascii") != hop:\n', '    if not k:\n'), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_rev_list_nem_lot_ra', _ma('    except Exception as e:\n        return None, f"rev_list_nem_{type(e).__name__}"\n', '    except ZeroDivisionError as e:\n        return None, f"rev_list_nem_{type(e).__name__}"\n'), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_moi_dung_goc_su_kien', _ma('    env_moi = {**env2, BIEN_GOC: goc_so}\n', '    env_moi = {**env2}\n'), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_moi_khong_do_duoc_thanh_day_du', _ma('        return None, BONG_KDD, "diff_ngu_canh_moi_khong_do_duoc"\n', '        return None, DAY_DU, None\n'), ("t114_bong_phan_loai_ngu_canh_moi",)),
    ('bong_loi_noi_bo_lot_ra_cong_cu', _ma('    except Exception as e:\n        qd, ly, theo_duong, vt = BONG_KDD, f"loi_noi_bo:{type(e).__name__}", BONG_KDD, "-"\n', '    except ZeroDivisionError as e:\n        qd, ly, theo_duong, vt = BONG_KDD, f"loi_noi_bo:{type(e).__name__}", BONG_KDD, "-"\n'), ("t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat",)),
    ('bong_loi_in_lot_ra_main', _ma('    except Exception as e:\n        try:\n            print(f"BONG_CONG_CU: {BONG_KDD} ly_do=loi_in:', '    except ZeroDivisionError as e:\n        try:\n            print(f"BONG_CONG_CU: {BONG_KDD} ly_do=loi_in:'), ("t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat",)),
    ('bong_bo_han_thoi_gian', _ma('        if con <= 0:\n            raise HetHanBong("het ngan sach thoi gian cua ma bong")\n', ''), ("t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat",)),
    ('bong_bo_han_moi_lenh', _ma('        return chay(argv, timeout=min(con, HAN_BONG_MOT_LENH), **kw)\n', '        return chay(argv, **kw)\n'), ("t117_loi_trong_ma_bong_khong_doi_output_va_ma_thoat",)),
    ('bong_dem_loi_ich_bang_ton_du', _tt('    return {"loi_ich": loi_ich, "ton_du": ton_du}\n', '    return {"loi_ich": ton_du, "ton_du": ton_du}\n'), ("t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that",)),
    ('bong_dem_ton_du_bang_loi_ich', _tt('    return {"loi_ich": loi_ich, "ton_du": ton_du}\n', '    return {"loi_ich": loi_ich, "ton_du": loi_ich}\n'), ("t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that",)),
    # wp1448 r2 lan 2 — review F3: moi lan doc loi cua ngu canh moi / phan loai dang chay fail-close KHONG thanh phan loai do duoc
    ('bong_raw_loi_thanh_day_du', _ma('        return doi, BONG_KDD, "raw_ngu_canh_moi_khong_do_duoc"\n', '        return doi, DAY_DU, None\n'), _T118),
    ('bong_kiem_khong_do_duoc_van_giu_moi', _ma('                return che_do, BONG_KDD, goc_so, ten + "_khong_do_duoc", BONG_KDD\n', '                kiem = BONG_KDD\n'), _T118),
    ('bong_kiem_bong_bo_tien_to_khong_do_duoc', _ma('    if any(x.startswith("KHONG DO DUOC") for x in loi):\n        return BONG_KDD\n', ''), _T118),
    ('bong_kiem_bong_bo_danh_sach_phat_hien', _ma('    if dau_phat_hien is not None and not all(x.startswith(dau_phat_hien) for x in loi):\n        return BONG_KDD\n', ''), _T118),
    ('bong_diff_check_moi_rc_la_phat_hien', _ma('DAU_PHAT_HIEN_DIFF_CHECK = "git diff --check rc=2:"', 'DAU_PHAT_HIEN_DIFF_CHECK = "git diff --check rc="'), _T118),
    ('bong_cu_do_luon_do_duoc', _ma('        cu_do = BONG_DO_DUOC if che_do in (DAY_DU, DUONG_NHANH) and type(ly_do) is str and ly_do.startswith(LY_DO_CU_DO_DUOC) else BONG_KDD\n',
                                    '        cu_do = BONG_DO_DUOC\n'), _T118),
    ('bong_cu_do_tien_to_mo_rong', _ma('LY_DO_CU_DO_DUOC = ("DUONG_NHANH: DAY_DU vi ", ', 'LY_DO_CU_DO_DUOC = ("DUONG_NHANH: ", "DUONG_NHANH: DAY_DU vi ", '), _T118),
    ('bong_cong_cu_nhan_fail_close_la_day_du', _ma('    if cu_do != BONG_DO_DUOC:\n        return BONG_KDD, "che_do_dang_chay_la_fail_close", BONG_KDD, "-"\n', ''), _T118),
    ('bong_main_khong_truyen_ly_do', _ma('    in_bong(env, che_do, env2, doi[0] if doi else None, chay, kho, ra, ly_do)\n',
                                         '    in_bong(env, che_do, env2, doi[0] if doi else None, chay, kho, ra)\n'), _T118),
    ('bong_phan_loai_bong_bo_buoc_raw', _ma('    raw = doc_raw_ba_cap(env, chay, kho)\n    if isinstance(raw, str):\n        return doi, BONG_KDD, "raw_ngu_canh_moi_khong_do_duoc"\n'
                                            '    return doi, (DAY_DU if ly_do_ve_day_du(doi, raw) else DUONG_NHANH), None\n', '    return doi, DUONG_NHANH, None\n'), _T118),
    # review F2: oracle bon OID doc lap voi dong bong
    ('oracle_bo_kiem_dung_hai_cha', _tt('        if len(cha) != 2:\n            return KHONG_DO_DUOC\n', ''), _T119),
    ('oracle_bo_kiem_cha_hai_la_head', _tt('        if cha[1] != dau:\n            return KHONG_DO_DUOC\n', ''), _T119),
    ('oracle_tin_goc_so_cua_dong_bong', _tt('        if goc_so not in (None, "-") and goc_so != cha[0]:\n            return KHONG_DO_DUOC\n', ''), _T119),
    ('oracle_bo_kiem_goc_su_kien_to_tien', _tt('        if _git(kho, "merge-base", "--is-ancestor", goc_su_kien, p1, chay=chay)[0] != 0:\n            return KHONG_DO_DUOC\n', ''), _T119),
    ('oracle_bo_diff_merge_that', _tt(', (p1, cay.decode().strip()), (p1, hop)):', ', (p1, cay.decode().strip())):'), _T119),
    ('oracle_git_nem_lot_ra', _tt('    except Exception:  # noqa: BLE001 — git vang/loi/dau ra la', '    except RuntimeError:  # noqa: BLE001 — git vang/loi/dau ra la'), _T119),
    ('oracle_bo_allowlist', _tt('        if not duong.startswith(ALLOWLIST) or any(', '        if any('), _T119),   # r8 (WP1448-R6-F12): chot allowlist rieng
    ('bong_ton_du_so_voi_luat_cu', _tt('    ton_du = int(che_do_chay != oracle) if che_do_chay', '    ton_du = int(pl.get("cu") != oracle) if che_do_chay'), ("t115_bo_dem_loi_ich_va_ton_du_tu_dong_bong_that",)),
] + [(f"pl_bo_phu_thuoc_{i:02d}", (MA, lambda vb, p=p: thay_regex(vb, r'(PHU_THUOC_PACKET_LOOP = \([^)]*)"' + re.escape(p) + '"', r'\1"-"')), _T100)
     for i, p in enumerate(PL_PHU_THUOC)]
def _la_chen(dk):
    """Dot bien: chen MOT nhanh bo_qua cho dung mot lop dau vao, de moi tinh chat fail-closed co bang chung rieng."""
    return _ma('        return PL_BO_QUA, "LAUNCHER: bo_qua vi push: launcher-windows.yml do launcher sau merge"\n',
               '        return PL_BO_QUA, "LAUNCHER: bo_qua vi push: launcher-windows.yml do launcher sau merge"\n    if ' + dk + ':\n        return PL_BO_QUA, "x"\n')
def _la_dao(vb):
    """Dot bien: dao buoc cai Python xuong SAU buoc chay bo test."""
    a, b = "      - name: cài Python 3.11 cho launcher_test\n", "      - name: launcher_test tron bo (Python 3.11, PR cham launcher)\n"
    i, j = vb.index(a), vb.index(b)
    k = vb.index("\n\n", j) + 1
    return vb[:i] + vb[j:k] + vb[i:j] + vb[k:]
_NG_1, _NG_2 = ("tng1_nhom_nghi_chi_khi_khong_cham",), ("tng2_nghi_xuyen_suot_main_toi_if",)
_NG_3 = ("tng3_nguon_hai_khong_tin_ma_cua_pr",)
_NG_CM = ' or x[:x.find("/") + 1] + x * ("/" not in x) not in CAP_MOT_DA_BIET)'
_NG_DK = '    if su_kien != "pull_request" or not (mac_dinh and nhanh_dich == mac_dinh):\n        return "", f"NGHI'
DOT_BIEN += [
    ("ng_moi_nhanh", _ma(_NG_DK, _NG_DK.replace(" or not (mac_dinh and nhanh_dich == mac_dinh)", "")), _NG_1 + _NG_2),
    ("ng_push_theo_diff", _ma(_NG_DK, _NG_DK.replace('su_kien != "pull_request"', 'su_kien not in ("pull_request", "push")')), _NG_1),
    ("ng_khong_do_duoc_thi_nghi", _ma('        return "", "NGHI: khong nhom nao (diff rong', '        return ("," + ",".join(NHOM_NGHI) + ",") if doi is None else "", "NGHI: khong nhom nao (diff rong'), _NG_1 + _NG_2),
    ("ng_diff_rong_thi_nghi", _ma('        return "", "NGHI: khong nhom nao (diff rong', '        return ("," + ",".join(NHOM_NGHI) + ",") if doi == set() else "", "NGHI: khong nhom nao (diff rong'), _NG_1),
    ("ng_bo_chot_chung", _ma(" if x.startswith(NGHI_CHUNG) or x.r", " if x.r"), _NG_1 + _NG_2),
    ("ng_bo_luat_git", _ma(' or x.rsplit("/", 1)[-1] in TEP_LUAT_GIT', ""), _NG_1),
    ("ng_luat_git_chi_o_goc", _ma('x.rsplit("/", 1)[-1] in TEP_LUAT_GIT', "x in TEP_LUAT_GIT"), _NG_1),
    ("ng_luat_git_so_duoi", _ma('x.rsplit("/", 1)[-1] in TEP_LUAT_GIT', "x.endswith(TEP_LUAT_GIT)"), _NG_1),
    ("ng_bo_cap_mot_la", _ma(_NG_CM, ")"), _NG_1),
    ("ng_cap_mot_so_tien_to", _ma(_NG_CM, " or not x.startswith(tuple(CAP_MOT_DA_BIET)))"), _NG_1),
    ("ng_yml_import_ngoai_nhom", _yml("          import gate_lifecycle as gl\n", "          import packet_loop as gl\n"), ("y17_buoc_nghi_khop_bang_hai_chieu",)),
    ("ng_bo_symlink_treo", _ma("        if ng and kiem_symlink_treo_ca_cay(kho):", "        if False:"), _NG_2),
    ("ng_yml_bo_nguon_hai", _yml("nghi: ${{ steps.nguon-hai.outputs.cho_nghi == 'co' && steps.phan-loai.outputs.nghi || '' }}", "nghi: ${{ steps.phan-loai.outputs.nghi }}"), ("y13_khoa_topology_cua_ci_yml_ngoai_than_run",)),
    ("ng_yml_nguon_hai_bo_bo_phan_loai", _yml(" 'ops/ci_duong_nhanh*'; then", "; then"), _NG_3),
    ("ng_yml_nguon_hai_khong_so_dau", _yml("          test \"$(git rev-parse HEAD^2)\" = \"$DAU\"\n", ""), _NG_3),
    ("ng_yml_nguon_hai_bo_diff_rong", _yml('          test -n "$(git diff --name-only HEAD^1 HEAD)"\n', ""), _NG_3),
    ("ng_yml_nguon_hai_loi_thanh_nghi", _yml("if git diff --quiet HEAD^1 HEAD -- .github/workflows/ci.yml 'ops/ci_duong_nhanh*'; then", "if true; then"), _NG_3),
    ("ng_so_bang_thay_tien_to", _ma("(x for x in doi if x.startswith(p))", "(x for x in doi if x in p)"), _NG_1 + _NG_2),
    ("ng_bo_dau_phay_cuoi", _ma("""return f",{','.join(nghi)}," if nghi""", """return f",{','.join(nghi)}" if nghi"""), _NG_1),
    ("ng_main_khong_ghi", _ma("nghi={ng}\\n\")", "nghi=\\n\")"), _NG_2),
    ("ng_loi_noi_bo_van_nghi", _ma('        ng, ly_do_ng = "", "NGHI: khong nhom nao (loi', '        ng, ly_do_ng = ",lease,", "NGHI: khong nhom nao (loi'), ("t17_main_loi_noi_bo_fail_close",)),
    ("ng_yml_doi_the", _yml("nghi, ',lease,')", "nghi, ',eol,')"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep", "y17_buoc_nghi_khop_bang_hai_chieu")),
    ("ng_yml_bo_phu_dinh", _yml("!contains(needs.chuan-bi.outputs.nghi, ',bien_nhan,')", "contains(needs.chuan-bi.outputs.nghi, ',bien_nhan,')"), ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep", "y17_buoc_nghi_khop_bang_hai_chieu")),
    ("ng_yml_don_ref_chi_in_lenh_cai", _yml("        run: bash ops/cai_cong_cu.sh actionlint\n", "        run: echo bash ops/cai_cong_cu.sh actionlint\n"), ("y17_buoc_nghi_khop_bang_hai_chieu",)),
    ("ng_yml_don_ref_thieu_actionlint", _yml("        run: bash ops/cai_cong_cu.sh actionlint\n", "        run: bash ops/cai_cong_cu.sh rg\n"), ("y17_buoc_nghi_khop_bang_hai_chieu",)),
    ("ng_bang_bo_chinh_test", _ma('"vong_doi_gate": (".claude/dev/gate_lifecycle",)', '"vong_doi_gate": ("khong/co",)'), ("y17_buoc_nghi_khop_bang_hai_chieu",) + _NG_1),
] + [(f"ng_bo_tep_{i}", _ma(a, ""), _NG_1) for i, a in enumerate(('"ops/NO_KY_THUAT.md", ', '"ops/prompts/", ', '"INSTALL.md", ', '".githooks/eol_policy.py", ', ' + (".githooks/",)', '"docs/", "rasoat/", ', '"docs/", "references/", ', ', *ALLOWLIST_TIEN_TO', '"ops/cai_", '))]
_LA_A, _LA_B, _LA_C = (tuple(c for c in CA if c.startswith(f"t2151{x}_")) for x in "abc")
DOT_BIEN += [
    ("la_cham_van_bo_qua", _ma('        return PL_CHAY, "LAUNCHER: chay vi', '        return PL_BO_QUA, "LAUNCHER: chay vi'), _LA_A),
    ("la_khong_do_duoc_thi_bo_qua", _la_chen("doi is None"), _LA_A + _LA_C),
    ("la_diff_rong_thi_bo_qua", _la_chen('su_kien == "pull_request" and doi is not None and not doi'), _LA_A),
    ("la_duong_dan_la_thi_bo_qua", _la_chen('su_kien == "pull_request" and doi and not all(type(x) is str and _duong_dan_sach(x) for x in doi)'), _LA_A),
    ("la_su_kien_la_thi_bo_qua", _la_chen('su_kien not in ("pull_request", "workflow_dispatch")'), _LA_A),
    ("la_push_chay_lai", _ma('        return PL_BO_QUA, "LAUNCHER: bo_qua vi push', '        return PL_CHAY, "LAUNCHER: bo_qua vi push'), _LA_A),
    ("la_so_tien_to", _ma("if x in PHU_THUOC_LAUNCHER)", "if x.startswith(PHU_THUOC_LAUNCHER))"), _LA_A),
    ("la_yml_rut_lenh_test", _yml("          python .claude/dev/launcher_test.py\n", "          python .claude/dev/launcher_test.py --lap-ca t01_workspace_khong_phai_repo --lan 1\n"), _LA_B),
    ("la_dispatch_nghi", _la_chen('su_kien == "workflow_dispatch"'), _LA_A + _LA_C),
    ("la_nhanh_khac_theo_diff", _ma('    if su_kien != "pull_request" or not mac_dinh or nhanh_dich != mac_dinh:', '    if su_kien != "pull_request":'), _LA_A + _LA_C),
    ("la_dispatch_theo_diff", _ma('    if su_kien != "pull_request" or not mac_dinh or nhanh_dich != mac_dinh:', '    if su_kien == "pull_request" and (not mac_dinh or nhanh_dich != mac_dinh):'), _LA_A + _LA_C),
    ("la_nhanh_rong_khop_rong", _ma(" or not mac_dinh or nhanh_dich != mac_dinh:", " or nhanh_dich != mac_dinh:"), _LA_A),
    ("la_yml_python_sai", _yml('          python-version: "3.11"\n      - name: launcher_test tron bo', '          python-version: "3.12"\n      - name: launcher_test tron bo'), _LA_B),
    ("la_yml_dao_thu_tu", (YML, lambda vb: _la_dao(vb)), _LA_B),
    ("la_main_rot_mot_duong", _ma('phan_loai_launcher(env.get(BIEN_SU_KIEN) or "", doi[0] if doi else None,', 'phan_loai_launcher(env.get(BIEN_SU_KIEN) or "", {x for x in doi[0] if x != ".claude/dev/launcher_test.py"} if doi and doi[0] and len(doi[0]) > 1 else doi[0] if doi else None,'), _LA_C),
    ("la_yml_giu_utf8", _yml('          PYTHONUTF8: ""\n', ""), _LA_B),
    ("la_yml_loi_thi_bo_qua", (YML, lambda vb: vb.replace("needs.chuan-bi.outputs.launcher != 'bo_qua'", "needs.chuan-bi.outputs.launcher == 'chay'")),
     ("y12_moi_if_cap_buoc_khop_dung_danh_sach_cho_phep",)),
] + [(f"la_bo_phu_thuoc_{i}", (MA, lambda vb, p=p: thay_regex(vb, r'(PHU_THUOC_LAUNCHER = \([^)]*)"' + re.escape(p) + '"', r'\1"-"')), _LA_A)
     for i, p in enumerate(LA_PHU_THUOC)]
TEN_DOT_BIEN = [d[0] for d in DOT_BIEN]


def ly_do_nen_hong(ten_ca, kq):
    """Chuoi rong khi ca dich XANH tren ban goc; nguoc lai la ly do. `kq` la ket qua cua `chay_con`; thieu (None) cung la hong."""
    if kq is None:
        return f"ca dich {ten_ca} khong co ket qua tren ban goc"
    rc, ra, het = kq[0], kq[1], list(kq[2]) if len(kq) > 2 else []
    if rc != 0 or het:   # wp1599: ban goc co het han thi luot do khong quy duoc cho dot bien
        return f"ca dich {ten_ca} khong xanh tren ban goc (rc={rc}): {tom_tat_dau_ra(ra, het)[0]} {ra[-300:]}"
    return ""


def chay_nen(ten_ca):
    """Ca dich tren ban goc, trong cay tam RIENG va moi (wp1967): bao toan bo vong doi dung cay, chay va don."""
    goc = None
    try:
        goc = dung_cay_tam({})
        return chay_con(ten_ca, goc)
    except Exception as e:
        return None, f"nen:{type(e).__name__}: {e}", []
    finally:
        if goc is not None:
            shutil.rmtree(goc, ignore_errors=True)


def chay_mot_dot_bien(ten, tep_va_ham, dich, chay=None, nen_o_ngoai=False):
    """`nen_o_ngoai`: CHI `chay_tap_dot_bien` dat, vi no tu doi chieu nen cua tung ca dich truoc khi cap GIET."""
    chay = chay or chay_con
    dich = tuple(dich)   # vat hoa TRUOC lan doc dau: iterator/generator bi vong baseline tieu thu thi `all([])` ra GIET gia
    if not dich:
        return "HONG", "tap ca dich rong: khong co bang chung duong thi khong duoc cap GIET"
    tep, ham = tep_va_ham
    goc = dung_cay_tam({})
    try:
        # điều kiện tiên quyết: ca đích XANH trên bản gốc (không thì lượt giết không quy được cho đột biến)
        for ten_ca in () if nen_o_ngoai else dich:
            ly_do = ly_do_nen_hong(ten_ca, chay(ten_ca, goc))
            if ly_do:
                return "HONG", ly_do
        vb = (goc / tep).read_text(encoding="utf-8")
        moi = ham(vb)
        (goc / tep).write_text(moi, encoding="utf-8")
        hang = []
        for ten_ca in dich:
            kq = chay(ten_ca, goc)
            rc, ra, het = kq[0], kq[1], list(kq[2]) if len(kq) > 2 else []
            hang.append((ten_ca, phan_hang(rc, ra, ten_ca, het), tom_tat_dau_ra(ra, het)))
        if all(h[1] == "GIET" for h in hang):
            return "GIET", ""
        xau = [h[1] for h in hang if h[1] != "GIET"]
        tong = "HET_HAN" if "HET_HAN" in xau else xau[0]   # wp1599 r2 (F12): het han o BAT KY ca dich nao thang hang tong
        return tong, "; ".join(f"{a}={b} {c}" for a, b, c in hang)
    finally:
        shutil.rmtree(goc, ignore_errors=True)


def chay_tap_dot_bien(tap):
    """(so bi giet, danh sach xau) cho mot tap (ten, tep_va_ham, dich). `dich` co the la iterator: vat hoa MOT LAN o day."""
    giet, xau = 0, []
    muc = []
    for ten, tv, dich in tap:
        dich = tuple(dich)
        for d in dich:
            if d not in CA:
                xau.append(f"{ten}: ca dich {d!r} khong ton tai")
        muc.append((ten, tv, dich))

    def mot(m):
        try:
            return chay_mot_dot_bien(m[0], m[1], m[2], nen_o_ngoai=True)
        except Exception as e:
            return "HONG", f"{type(e).__name__}: {e}"

    def lay_nen(fut):
        try:
            return fut.result()
        except Exception as e:
            return None, f"future:{type(e).__name__}: {e}", []
    # Moi dot bien dung cay tam RIENG + tien trinh con RIENG => song song an toan; ket qua doc theo THU TU khai bao.
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as pool:
        # wp1967: moi ca dich chay tren ban goc DUNG MOT lan; doi chieu o duoi, truoc khi cap GIET.
        nen_fut = {d: pool.submit(chay_nen, d) for d in dict.fromkeys(d for m in muc for d in m[2]) if d in CA}
        kq = list(pool.map(mot, muc))
    nen = {d: lay_nen(f) for d, f in nen_fut.items()}
    for (ten, _, dich), (hang, chi_tiet) in zip(muc, kq):
        nen_hong = [x for x in (ly_do_nen_hong(d, nen.get(d)) for d in dich) if x]
        if nen_hong:
            hang, chi_tiet = "HONG", "; ".join(nen_hong)
        if hang == "GIET":
            giet += 1
        else:
            xau.append(f"{ten}: {hang} {chi_tiet}")
    return giet, xau


MAU_RC = ((3, "DO:t01:vi sao", "t01", "GIET"), (3, "DO:t02:vi sao", "t01", "TIN_DUNG_GIA"),
          (4, "Traceback", "t01", "TIN_DUNG_GIA"), (0, "", "t01", "SONG_SOT"), (-9, "", "t01", "HONG"))
TU_KIEM_DOT_BIEN = [
    ("sinh_ngoai_le_vo_can_KeyError",
     (MA, lambda vb: thay_mot(vb, "def phan_loai_tu_diff(doi):\n", "def phan_loai_tu_diff(doi):\n    raise KeyError('vo can')\n")),
     ("t01_toan_ho_so_duong_nhanh",), "TIN_DUNG_GIA"),
    ("tuong_duong_chi_them_chu_thich",
     (MA, lambda vb: thay_mot(vb, "TOI_DA_TEN_IN = 5\n", "TOI_DA_TEN_IN = 5  # vo hai\n")),
     ("t01_toan_ho_so_duong_nhanh",), "SONG_SOT"),
    ("dot_bien_that_de_doi_chieu",
     (MA, lambda vb: thay_mot(vb, '"ops/reviews/", "ops/specs/")\nMAU_SHA', '"ops/reviews/", "ops/specs/", "scripts/")\nMAU_SHA')),
     ("t02_co_tep_ma_day_du",), "GIET"),
]


def tu_kiem_phan_hang():
    """Bo phan hang tu kiem: cac mau rc (`MAU_RC`) va cac dot bien that (`TU_KIEM_DOT_BIEN`); so luong doc tu hai hang so."""
    loi = []
    for rc, ra, ten, mong in MAU_RC:
        thuc = phan_hang(rc, ra, ten)
        if thuc != mong:
            loi.append(f"phan_hang({rc}, {ra!r}, {ten!r}) = {thuc}, mong {mong}")
    for ten, tv, dich, mong in TU_KIEM_DOT_BIEN:
        hang, chi_tiet = chay_mot_dot_bien(ten, tv, dich)
        if hang != mong:
            loi.append(f"tu kiem {ten}: mong {mong}, duoc {hang} {chi_tiet}")
    return loi


def loi_cay_duoi_do(cay, goc):
    """Luot 5 (lop chot-yaml, cua 'test co MAT nhung do CAY KHAC'): lan chay DAY DU (buoc CI) chi duoc do chinh kho chua tep
    test. `CI_DUONG_NHANH_CAY` chi danh cho tien trinh con `--mot-ca` cua mot dot bien; dat no cho lan chay day du (vd qua
    `GITHUB_ENV` o mot buoc truoc) la tro bo test sang cay gia ma van in TONG: DAT."""
    if Path(cay).resolve() != Path(goc).resolve():
        return f"CAY DUOI DO KHAC KHO CHUA TEST: {cay} != {goc} — lan chay day du khong nhan CI_DUONG_NHANH_CAY"
    return ""


def che_do_harness():
    """Only the exact classifier output permits skipping harness mutations."""
    value = os.environ.get("CI_DUONG_NHANH_CHE_DO")
    return "chi_ca" if type(value) is str and value == "duong_nhanh" else "day_du"


def main(argv):
    if len(argv) == 4 and argv[0] == "--nguon-test":
        # Chay CA tu BAN SAO (co the bi dot bien) cua chinh tep test; `__file__` giu la tep that de HERE/ROOT_THAT khong doi.
        g = {"__name__": "cdn_test_dot_bien", "__file__": str(HERE / "ci_duong_nhanh_test.py")}
        exec(compile(Path(argv[1]).read_text(encoding="utf-8"), str(HERE / "ci_duong_nhanh_test.py"), "exec"), g)
        return g["main"](argv[2:])
    cai_chinh_sach_han()
    if len(argv) == 2 and argv[0] == "--mot-ca":
        if argv[1] not in CA:
            print(f"khong co ca {argv[1]!r}", file=sys.stderr)
            return 2
        try:
            CA[argv[1]]()
        except TinHieuChotCa as e:
            print(f"DO:{argv[1]}:{e}")
            return 3
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"HONG:{argv[1]}:{type(e).__name__}: {e}")
            return 4
        return 0
    if argv:
        print("dung: ci_duong_nhanh_test.py [--mot-ca TEN]", file=sys.stderr)
        return 2
    loi_cay = loi_cay_duoi_do(CAY, ROOT_THAT)
    if loi_cay:
        print(loi_cay, file=sys.stderr)
        return 2
    che_do = che_do_harness()
    ten_env = "CI_DUONG_NHANH_CHE_DO"
    goc_env = os.environ.pop(ten_env, None)
    try:
        dat = do = hong = 0
        for ten in CA:
            kq, ly_do = chay_ca_trong_tien_trinh(ten)
            if kq == "DAT":
                dat += 1
            else:
                do += kq == "DO"
                hong += kq == "HONG"
                print(f"[{kq}] {ten}: {ly_do}")
        print(f"CA: {dat}/{len(CA)} dat · {do} do · {hong} hong")

        if che_do == "chi_ca":
            giet, xau = 0, []
        else:
            giet, xau = chay_tap_dot_bien(DOT_BIEN)
        trung = len(TEN_DOT_BIEN) - len(set(TEN_DOT_BIEN))
        if che_do == "chi_ca":
            print(f"DOT BIEN: BO QUA {len(DOT_BIEN)} (che_do=duong_nhanh)")
        else:
            print(f"DOT BIEN: {giet}/{len(DOT_BIEN)} bi giet dung ly do")
        print(dong_kiem_ke())
        for x in xau:
            print(f"[DOT BIEN KHONG BI GIET DUNG] {x}")
        loi_tu_kiem = tu_kiem_phan_hang()
        print(f"TU KIEM PHAN HANG: {'DAT' if not loi_tu_kiem else 'DO'} ({len(MAU_RC)} mau rc, {len(TU_KIEM_DOT_BIEN)} dot bien that)")
        for x in loi_tu_kiem:
            print(f"[TU KIEM] {x}")
        ok = (dat == len(CA) > 0 and (che_do == "chi_ca" or giet == len(DOT_BIEN) > 0) and not xau and not loi_tu_kiem and trung == 0)
        print(f"TONG: {'DAT' if ok else 'DO'}")
        return 0 if ok else 1

    finally:
        if goc_env is not None:
            os.environ[ten_env] = goc_env

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

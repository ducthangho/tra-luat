#!/usr/bin/env python3
"""Test cho `ops/kiem_lease_pr.py` + `.github/workflows/lease-pr.yml` — packet #1445 r1 (đặc tả `ops/specs/lease-pr-r1.md` §3).

Ca CHẠY THẬT `kiem_lease` trên cây thật (lease hết hạn ⇒ tiến trình con `kiem(bo_qua_han=True)`), ca đồ giả cho nhánh
lease còn hạn (`lease_publish.py check`), và khoá cấu trúc workflow. Sau đó chạy lại toàn bộ ca trên từng ĐỘT BIẾN (bản sao tạm,
không đụng tệp thật): mỗi đột biến phải làm ĐÚNG ca có tên đỏ, nếu không bộ test không có răng.

In: `CA: n/n dat`, `DOT BIEN: k/k bi giet dung ca`, `TONG: DAT|DO`. Thoát 0 chỉ khi mọi ca đạt và mọi đột biến bị giết đúng ca.
"""
from __future__ import annotations

import base64
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MA = HERE / "kiem_lease_pr.py"
CDN = HERE / "ci_duong_nhanh.py"
WF = ROOT / ".github" / "workflows" / "lease-pr.yml"
# Fixture CÂY THẬT. Tiền đề được kiểm lại trong ca (đổi nội dung ⇒ `fixture vo hieu`, không xanh giả).
LEASE_HONG = "ops/leases/wp1319-r1-g1-operator.yaml"     # hết hạn, thiếu `reviewed_sha_required`
LEASE_TOT = "ops/leases/px-ask-r5-g1-operator.yaml"      # hết hạn (thu hồi), đủ trường
SHA_A, SHA_B, SHA_C, SHA_D = "a" * 40, "b" * 40, "c" * 40, "d" * 40


class TinHieuCa(AssertionError):
    """Chỉ `bang()` ném lớp này: lỗi vô can không giả được tín hiệu 'ca đỏ'."""


def bang(dk, msg):
    if not dk:
        raise TinHieuCa(msg)


def nap(duong: Path, ten: str):
    spec = importlib.util.spec_from_file_location(ten, duong)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@contextlib.contextmanager
def diff_gia(m, tap):
    """Thay `doc_diff` của module ci_duong_nhanh mà `m` đã import bằng một tập cố định; trả lại bản gốc khi ra."""
    goc, goi = (m.cdn.doc_diff, m.cdn.ngu_canh_merge), []

    def doc_diff(env, chay_lenh=None, kho=None):
        goi.append(env.get("CI_DUONG_NHANH_GOC"))
        return set(tap) if tap is not None else None
    m.cdn.doc_diff = doc_diff
    m.cdn.ngu_canh_merge = lambda env, chay_lenh=None, kho=None: (SHA_D, None)   # merge ref hai cha, goc = cha thu nhat
    try:
        yield goi
    finally:
        m.cdn.doc_diff, m.cdn.ngu_canh_merge = goc


@contextlib.contextmanager
def actor(gia_tri):
    """Review r1 F1: `kiem`/`check` đọc `GITHUB_ACTOR` của TIẾN TRÌNH (tiến trình con thừa kế). Trong Actions biến này luôn có
    (người đẩy PR), nên ca cây thật phải tự đặt nó, không được ăn theo ai đang chạy selftest. None = gỡ biến."""
    cu = os.environ.get("GITHUB_ACTOR")
    if gia_tri is None:
        os.environ.pop("GITHUB_ACTOR", None)
    else:
        os.environ["GITHUB_ACTOR"] = gia_tri
    try:
        yield
    finally:
        if cu is None:
            os.environ.pop("GITHUB_ACTOR", None)
        else:
            os.environ["GITHUB_ACTOR"] = cu


def chay_m(m, env, **kw):
    ra = io.StringIO()
    rc = m.chay(env=env, ra=ra, **kw)
    return rc, ra.getvalue()


PR_KHONG_BASE = {"CI_DUONG_NHANH_SU_KIEN": "pull_request", "CI_DUONG_NHANH_GOC": SHA_A, "CI_DUONG_NHANH_DAU": SHA_B,
                 "CI_DUONG_NHANH_MERGE": SHA_C}
# wp1852 r3 F-04 + H-01: fixture chung nhắm nhánh KHÁC `master`, để cổng LEASE_VAO_MAC_DINH không chặn nhầm các ca cũ
# (`ca_lease_con_han_goi_check` thêm lease còn hạn). Ca mới nhắm `master` ghi đè tường minh (`MASTER`).
PR = {**PR_KHONG_BASE, "GITHUB_BASE_REF": "ops/wp1852-khong-phai-master"}


def ca_push_khong_goi_git(m, wf):
    goi = []
    rc, out = chay_m(m, {"CI_DUONG_NHANH_SU_KIEN": "push"}, chay_lenh=lambda *a, **k: goi.append(a))
    bang(rc == 0 and not goi, f"push phai rc 0 va khong goi git: rc={rc} goi={len(goi)}")
    bang("bo qua" in out, f"push phai noi ro bo qua: {out!r}")


def ca_sha_hong_thi_do(m, wf):
    for env in ({"CI_DUONG_NHANH_SU_KIEN": "pull_request"}, {**PR, "CI_DUONG_NHANH_GOC": "xyz"}, {**PR, "CI_DUONG_NHANH_MERGE": ""}):
        rc, out = chay_m(m, env, chay_lenh=lambda *a, **k: (_ for _ in ()).throw(AssertionError("khong duoc goi git")))
        bang(rc == 1 and "KHONG DO DUOC" in out, f"SHA vang/hong phai rc 1 KHONG DO DUOC: rc={rc} {out!r}")
    with diff_gia(m, None) as goi:   # ngu canh merge dung duoc, `doc_diff` khong do duoc
        rc, out = chay_m(m, PR)
    bang(rc == 1 and "KHONG DO DUOC" in out, f"diff khong do duoc phai rc 1: rc={rc} {out!r}")
    bang(goi == [SHA_D], f"phai toi `doc_diff` dung mot lan, voi goc da chuan hoa: {goi}")


def _tien_de(duong, can_hong):
    bang((ROOT / duong).is_file(), f"fixture vo hieu: {duong} khong con tren cay")
    d = yaml.safe_load((ROOT / duong).read_text(encoding="utf-8"))
    het = datetime.fromisoformat(str(d["lease_expires_at_utc"]).replace("Z", "+00:00")) <= datetime.now(timezone.utc)
    thieu = d.get("reviewed_sha_required") in (None, "")
    bang(het and (thieu if can_hong else not thieu), f"fixture vo hieu: {duong} (het_han={het}, thieu_reviewed_sha={thieu})")


def ca_lease_hong_that_thi_do(m, wf):
    _tien_de(LEASE_HONG, True)
    with diff_gia(m, {LEASE_HONG, "README.md"}), actor(None):
        rc, out = chay_m(m, PR, kho=ROOT)
    bang(rc == 1, f"lease hong phai rc 1, duoc {rc}: {out[-400:]!r}")
    bang("LOI" in out and LEASE_HONG in out and "reviewed_sha_required" in out, f"loi phai neu dung tep va truong: {out[-400:]!r}")


def ca_lease_tot_that_thi_dat(m, wf):
    _tien_de(LEASE_TOT, False)
    with diff_gia(m, {LEASE_TOT, "scripts/tl.py"}), actor(None):
        rc, out = chay_m(m, PR, kho=ROOT)
    bang(rc == 0 and "DAT (1 lease doi" in out, f"lease tot phai rc 0, 1 lease: rc={rc} {out[-400:]!r}")


def ca_actor_la(m, wf):
    """Review r1 F1: người ngoài danh sách cấp lease mở PR KHÔNG đụng lease ⇒ xanh; đụng lease (kể cả hết hạn) ⇒ đỏ `CHAN [4]`,
    đúng chốt thẩm quyền của `kiem` (đặc tả §2 ghi thiếu vế lease hết hạn — sửa ở VERDICT r1)."""
    with actor("nguoi-ngoai-1445"):
        with diff_gia(m, {"README.md", "scripts/tl.py"}):
            rc, out = chay_m(m, PR, kho=ROOT)
        bang(rc == 0, f"actor la + khong lease phai rc 0, duoc {rc}: {out!r}")
        _tien_de(LEASE_TOT, False)
        with diff_gia(m, {LEASE_TOT}):
            rc, out = chay_m(m, PR, kho=ROOT)
        bang(rc == 1 and "CHAN [4]" in out, f"actor la + sua lease phai rc 1 CHAN [4]: rc={rc} {out[-300:]!r}")


def ca_muc_khong_phai_tep_thuong(m, wf):
    """Review r1 F2: symlink treo / symlink tới tệp / thư mục đặt đúng tên lease ⇒ ĐỎ, không được coi là 'đã xoá'."""
    with tempfile.TemporaryDirectory() as t:
        kho = Path(t)
        d = kho / "ops" / "leases"
        d.mkdir(parents=True)
        (kho / "that.yaml").write_text("lease_id: x\n", encoding="utf-8")
        os.symlink("khong-co", d / "treo.yaml")
        os.symlink(kho / "that.yaml", d / "tro.yml")
        (d / "thu-muc.yaml").mkdir()
        for ten in ("treo.yaml", "tro.yml", "thu-muc.yaml"):
            with diff_gia(m, {f"ops/leases/{ten}"}):
                rc, out = chay_m(m, PR, kho=kho, chay_lenh=lambda *a, **k: type("R", (), {"returncode": 0, "stdout": b"", "stderr": b""})())
            bang(rc == 1 and "khong phai tep thuong" in out, f"{ten}: muc khong phai tep thuong phai rc 1: rc={rc} {out!r}")


def ca_xoa_lease_thi_dat(m, wf):
    with diff_gia(m, {"ops/leases/khong-ton-tai-1445.yaml"}):
        rc, out = chay_m(m, PR, kho=ROOT)
    bang(rc == 0 and "da xoa" in out, f"lease da xoa phai bo qua, rc 0: rc={rc} {out!r}")


def ca_khong_lease_thi_dat(m, wf):
    # Review r1 luot 2 P3: `ops/leases-extra/…` KHONG la lease (tien to phai co `/`).
    with diff_gia(m, {"scripts/tl.py", "ops/leases/README.md", "ops/leases-extra/a.yaml"}):
        rc, out = chay_m(m, PR, kho=ROOT)
    bang(rc == 0 and "DAT (0 lease doi trong 3 tep doi" in out, f"khong lease phai rc 0, 0 lease: rc={rc} {out!r}")


def ca_cli_that(m, wf):
    """Review r1 luot 2 P3: chay DUNG diem vao CLI (`python <tep>`), khong chi ham import: push => rc 0, PR thieu SHA => rc 1."""
    tep = Path(m.__file__)
    env = {k: v for k, v in os.environ.items() if not k.startswith("CI_DUONG_NHANH_")}
    r1 = subprocess.run([sys.executable, "-B", str(tep)], env={**env, "CI_DUONG_NHANH_SU_KIEN": "push"}, capture_output=True, text=True)
    r2 = subprocess.run([sys.executable, "-B", str(tep)], env={**env, "CI_DUONG_NHANH_SU_KIEN": "pull_request"}, capture_output=True, text=True)
    bang(r1.returncode == 0 and "bo qua" in r1.stdout, f"CLI push phai rc 0: rc={r1.returncode} {r1.stdout!r} {r1.stderr[-200:]!r}")
    bang(r2.returncode == 1 and "KHONG DO DUOC" in r2.stdout, f"CLI PR thieu SHA phai rc 1: rc={r2.returncode} {r2.stdout!r}")


def ca_lease_con_han_goi_check(m, wf):
    """Nhánh lease CÒN HẠN đi `lease_publish.py check` (đồ giả ghi lệnh); rc khác 0 của check ⇒ PR đỏ."""
    with tempfile.TemporaryDirectory() as t:
        kho = Path(t)
        (kho / "ops" / "leases").mkdir(parents=True)
        han = (datetime.now(timezone.utc) + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        (kho / "ops" / "leases" / "x.yml").write_text(f"lease_id: x\nlease_expires_at_utc: '{han}'\n", encoding="utf-8")
        (kho / "ops" / "leases" / "sub").mkdir()
        (kho / "ops" / "leases" / "sub" / "y.yaml").write_text(f"lease_id: y\nlease_expires_at_utc: '{han}'\n", encoding="utf-8")
        for rc_gia, rc_mong in ((0, 0), (8, 1)):
            lenh = []

            class R:
                returncode = rc_gia
                stdout = b"CHAN [8]: gia\n"
                stderr = b""

            def gia(cmd, **k):
                lenh.append(list(cmd))
                return R()
            with diff_gia(m, {"ops/leases/x.yml", "ops/leases/sub/y.yaml"}):
                rc, out = chay_m(m, PR, kho=kho, chay_lenh=gia)
            bang(sorted(c[3] for c in lenh) == ["ops/leases/sub/y.yaml", "ops/leases/x.yml"]
                 and all(c[1:3] == ["ops/lease_publish.py", "check"] for c in lenh),
                 f"lease con han (ca .yml va thu muc con) phai goi dung `lease_publish.py check <tep>`: {lenh}")
            bang("lease doi: 'ops/leases/x.yml'" in out and "lease doi: 'ops/leases/sub/y.yaml'" in out and "2 lease doi" in out,
                 f"phai liet ke ca hai lease doi: {out!r}")
            bang(rc == rc_mong, f"check rc={rc_gia} => PR rc phai {rc_mong}, duoc {rc}: {out!r}")


def ca_cau_truc_workflow(m, wf):
    d = yaml.safe_load(wf)
    on = d.get("on", d.get(True))
    bang(isinstance(on, dict) and set(on) == {"pull_request"}, f"workflow chi `on: pull_request`, duoc {on!r}")
    # Review r1 luot 2 P3: KHONG bo loc (paths/branches/types) — gate phai chay tren MOI PR mac dinh.
    bang(on["pull_request"] in (None, {}), f"`pull_request` khong duoc co bo loc, duoc {on['pull_request']!r}")
    bang(d.get("permissions") == {"contents": "read"}, f"permissions phai dung contents: read, duoc {d.get('permissions')!r}")
    jobs = d.get("jobs") or {}
    bang(list(jobs) == ["kiem-lease-pr"], f"dung mot job kiem-lease-pr, duoc {list(jobs)}")
    j = jobs["kiem-lease-pr"]
    bang("if" not in j and "continue-on-error" not in j, "job khong duoc co if/continue-on-error (check se vang mat/nuot loi)")
    st = j.get("steps") or []
    co = [s for s in st if str(s.get("uses", "")).startswith("actions/checkout@")]
    bang(len(co) == 1 and (co[0].get("with") or {}).get("fetch-depth") == 0, "checkout phai fetch-depth: 0 (merge-base + bia mo)")
    runs = [s.get("run", "").strip() for s in st if "run" in s]
    bang(runs[-2:] == ["python ops/kiem_lease_pr_test.py", "python ops/kiem_lease_pr.py"],
         f"hai lenh cuoi phai la selftest roi kiem: {runs[-2:]!r}")
    cuoi = st[-1]
    # Review r1 F3: `if: false` là `False` trong Python — kiểm SỰ CÓ MẶT của khoá, không kiểm truthiness. Áp cho MỌI bước.
    for s_ in st:
        bang("if" not in s_ and "continue-on-error" not in s_, f"buoc {s_.get('name') or s_.get('uses')!r} khong duoc co if/continue-on-error")
    bang(cuoi.get("env") == {
        "CI_DUONG_NHANH_SU_KIEN": "${{ github.event_name }}",
        "CI_DUONG_NHANH_GOC": "${{ github.event.pull_request.base.sha }}",
        "CI_DUONG_NHANH_DAU": "${{ github.event.pull_request.head.sha }}",
        "CI_DUONG_NHANH_MERGE": "${{ github.sha }}"}, f"env buoc kiem sai: {cuoi.get('env')!r}")


# ---- wp1852 r3 (đặc tả `ops/specs/wp1852-r3.md` §4): cổng LEASE_VAO_MAC_DINH. Mọi ca: `bay_gio` cố định, `doc_diff` giả
# (`diff_gia`), `chay_lenh` giả rc 0 ghi lệnh. Phán theo DÒNG MANG TIỀN TỐ kèm rc — không theo rc trần, không theo `CHAN`/
# `KHONG DO DUOC` đứng một mình (hai chữ ấy cũng do `kiem_lease()` / `lease_publish.py` in ra).
TT = "KIEM_LEASE_PR: LEASE_VAO_MAC_DINH: "
MOC = datetime(2026, 12, 23, 12, 0, 0, tzinfo=timezone.utc)
MASTER = {**PR, "GITHUB_BASE_REF": "master"}


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def _cong(m, tep, env=MASTER, bay_gio=MOC, xoa=()):
    """`tep`: {ten: noi dung (str|bytes)} ghi vào `ops/leases/`; `xoa`: tên có trong diff mà không còn trên cây."""
    lenh = []

    def gia(cmd, **k):
        lenh.append(list(cmd))
        return type("R", (), {"returncode": 0, "stdout": b"", "stderr": b""})()
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "ops" / "leases").mkdir(parents=True)
        for ten, nd in tep.items():
            (Path(t) / "ops" / "leases" / ten).write_bytes(nd if isinstance(nd, bytes) else nd.encode("utf-8"))
        with diff_gia(m, {f"ops/leases/{x}" for x in (*tep, *xoa)}):
            rc, out = chay_m(m, env, kho=Path(t), chay_lenh=gia, bay_gio=bay_gio)
    bang(all(c[1:3] == ["ops/lease_publish.py", "check"] or c[2] == "-c" for c in lenh), f"do gia nhan lenh la: {lenh}")
    return rc, out, [x for x in out.splitlines() if x.startswith(TT)]


def _chan(m, ten, nd, **kw):
    rc, out, dong = _cong(m, {ten: nd}, **kw)
    bang(rc == 1 and any(x.startswith(f"{TT}CHAN ops/leases/{ten} ") for x in dong), f"{ten} phai bi chan (rc 1 + dong CHAN): rc={rc} {out!r}")


def _khong_chan(m, tep, **kw):
    rc, out, dong = _cong(m, tep, **kw)
    bang(rc == 0 and not dong, f"{sorted(tep)} khong duoc chan: rc={rc} dong={dong!r}")


def ca_chan_1a_con_han(m, wf):
    _chan(m, "a.yaml", f"lease_id: a\nlease_until: '{_iso(MOC + timedelta(hours=1))}'\n")


def ca_chan_1b_withdrawn_con_han(m, wf):
    _chan(m, "b.yaml", f"lease_id: b\nlease_until: '{_iso(MOC + timedelta(hours=1))}'\nwithdrawn_at_utc: '{_iso(MOC)}'\n")


def ca_chan_1c_chi_expires(m, wf):
    _chan(m, "c.yml", f"lease_id: c\nlease_expires_at_utc: '{_iso(MOC + timedelta(hours=1))}'\n")


def ca_khong_chan_2a_het_han(m, wf):
    qua = _iso(MOC - timedelta(minutes=1))
    _khong_chan(m, {"a.yaml": f"lease_id: a\nlease_until: '{qua}'\n", "b.yaml": f"lease_id: b\nlease_expires_at_utc: '{qua}'\n",
                    "c.yaml": f"lease_id: c\nlease_until: '{qua}'\nlease_expires_at_utc: '{_iso(MOC)}'\n"})


def ca_khong_chan_2b_withdrawn_trong_10_phut(m, wf):
    for phut in (1, 10):
        _khong_chan(m, {"w.yaml": f"lease_id: w\nlease_until: '{_iso(MOC + timedelta(minutes=phut))}'\nwithdrawn_at_utc: '{_iso(MOC)}'\n"})


def ca_khong_chan_2c_da_bi_thay_the(m, wf):
    _khong_chan(m, {"t.yaml": f"lease_id: t\nlease_until: '{_iso(MOC + timedelta(hours=5))}'\nda_bi_thay_the: {{boi: x}}\n"})


def ca_khong_chan_2d_nhanh_dich_khac(m, wf):
    nd = f"lease_id: d\nlease_until: '{_iso(MOC + timedelta(hours=1))}'\n"
    for nhanh in ("ops/wp1852-lease", "main"):
        _khong_chan(m, {"d.yaml": nd}, env={**PR, "GITHUB_BASE_REF": nhanh})
    _chan(m, "d.yaml", nd, env={**PR, "GITHUB_BASE_REF": "main", "CI_DUONG_NHANH_NHANH_MAC_DINH": "main"})


def ca_khong_chan_2e_xoa_lease(m, wf):
    _khong_chan(m, {}, xoa=("da-xoa.yaml",))


def _khong_do_duoc(m, tep, env=MASTER):
    rc, out, dong = _cong(m, tep, env=env)
    bang(rc == 1 and any(x.startswith(f"{TT}KHONG DO DUOC ") for x in dong), f"phai rc 1 + dong `{TT}KHONG DO DUOC`: rc={rc} {out!r}")


def ca_fail_close_3_thieu_han(m, wf):
    _khong_do_duoc(m, {"h.yaml": "lease_id: h\n"})
    _khong_do_duoc(m, {"h.yaml": "lease_id: h\nlease_until: khong-phai-gio\nlease_expires_at_utc: 2026-13-99\n"})


def ca_fail_close_3_base_ref(m, wf):
    nd = f"lease_id: e\nlease_until: '{_iso(MOC - timedelta(hours=1))}'\n"
    _khong_do_duoc(m, {"e.yaml": nd}, env=PR_KHONG_BASE)
    _khong_do_duoc(m, {"e.yaml": nd}, env={**PR_KHONG_BASE, "GITHUB_BASE_REF": ""})


def ca_lech_truong_3_lay_muon_hon(m, wf):
    qua, chua = _iso(MOC - timedelta(hours=2)), _iso(MOC + timedelta(hours=2))
    _chan(m, "l.yaml", f"lease_id: l\nlease_until: '{qua}'\nlease_expires_at_utc: '{chua}'\n")
    _chan(m, "l.yaml", f"lease_id: l\nlease_until: '{chua}'\nlease_expires_at_utc: '{qua}'\n")


# Ca 4: fixture = bytes NGUYÊN VĂN `git show <merge>:<tệp>` (đo 23-12-2026 trên 57c9873c), JSON {merge: {tệp: nội dung}} nén zlib,
# base64 (nén vì trần ADR-0053: 11 tệp ~1000 dòng). Mỗi tệp tự kiểm bằng OID blob git; đối chiếu: `git rev-parse <merge>:<tệp>`.
LICH_SU_NEN = (
    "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"
)
LICH_SU_OID = {
    ("119bb69b", "ops/leases/agy-hai-che-do-a-r5-g1-claude.yaml"): "9b8a2839c12ae345e2cac76cfd7e571842523ad5",
    ("119bb69b", "ops/leases/agy-hai-che-do-a-r6-g1-claude.yaml"): "8282385dfb0ef9e205eced91e90cdc081fca4f70",
    ("119bb69b", "ops/leases/agy-hai-che-do-a-r8-g1-claude.yaml"): "784335d05e494b618690893902e00fbec406c732",
    ("1d6cf71f", "ops/leases/wp1507-r2-g2-claude.yaml"): "fc8e094b79ad1a89642437bed141216a03683319",
    ("1d6cf71f", "ops/leases/wp1509-r2-g2-claude.yaml"): "dca4a276e301d27c0c32962e23accffec5d6b07c",
    ("1d6cf71f", "ops/leases/wp1509-r3-g3-claude.yaml"): "e97e4bcf8142bf4f44426ebd7a6477a0eed87453",
    ("92e97dcb", "ops/leases/wp1509-r3-g3-claude.yaml"): "f3a61d3a15567d9a30cb401df2e78a32f834412e",
    ("6a9fea09", "ops/leases/wp1507-r2-g2-claude.yaml"): "92158b15d75aede1c54d2074da618b65ceae282f",
    ("2253fd24", "ops/leases/wp1622-r12-g1-claude.yaml"): "3b264d07fa307c5769ba7d52b0f4e41970b853d4",
    ("2253fd24", "ops/leases/wp1622-r8-g1-claude.yaml"): "0cfca968c62f0a13e9e247beaa035941516805ec",
    ("276ce99c", "ops/leases/wp1547-r2-g2-claude.yaml"): "9ad253b14a7405d230886b2735b110ac84864b7d",
}
# (PR, merge, giờ merge UTC = %cI của merge, tệp phải bị chặn — tập rỗng = không chặn). Bảng đặc tả §4 mục 4.
LICH_SU = [("#1801", "119bb69b", "2026-12-20T05:26:31Z", {"agy-hai-che-do-a-r8-g1-claude.yaml"}),
           ("#1787", "1d6cf71f", "2026-12-19T05:35:47Z", set()),
           ("#1783", "92e97dcb", "2026-12-19T04:19:15Z", {"wp1509-r3-g3-claude.yaml"}),
           ("#1778", "6a9fea09", "2026-12-18T19:32:27Z", {"wp1507-r2-g2-claude.yaml"}),
           ("#1701", "2253fd24", "2026-12-13T14:33:08Z", set()),
           ("#1611", "276ce99c", "2026-12-04T09:52:52Z", set())]


def ca_doi_chung_lich_su(m, wf):
    du = json.loads(zlib.decompress(base64.b64decode("".join(LICH_SU_NEN))).decode("utf-8"))
    bang({(g, t) for g in du for t in du[g]} == set(LICH_SU_OID), "fixture vo hieu: tap tep khac bang OID")
    sai = []
    for pr, merge, gio, chan in LICH_SU:
        tep = {}
        for duong, nd in du[merge].items():
            b = nd.encode("utf-8")
            bang(hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == LICH_SU_OID[(merge, duong)], f"fixture vo hieu: {merge}:{duong}")
            tep[duong.removeprefix("ops/leases/")] = b
        rc, out, dong = _cong(m, tep, bay_gio=datetime.fromisoformat(gio.replace("Z", "+00:00")))
        bi_chan = {x[len(TT) + 5:].split(" ")[0].removeprefix("ops/leases/") for x in dong if x.startswith(TT + "CHAN ")}
        if (rc, bi_chan, len(dong)) != (1 if chan else 0, chan, len(chan)):
            sai.append(f"{pr}: rc={rc} chan={sorted(bi_chan)} can={sorted(chan)} dong={dong!r}")
    bang(not sai, "hang sai: " + "; ".join(sai))


def _git(kho, *a):
    mt = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=kho, env=mt, check=True, capture_output=True).stdout.decode().strip()


def ca_goc_cu_khong_tinh_lease_nguoi_khac(m, wf):
    """wp1980 A5: `master` them lease con han SAU base.sha => khong tinh cho PR. Kho git that, merge ref hai cha that; chi lenh
    `lease_publish.py check` la do gia (ghi lai, rc 0)."""
    han = f"lease_id: x\nlease_until: '{_iso(MOC + timedelta(hours=1))}'\nlease_expires_at_utc: '{_iso(MOC + timedelta(hours=1))}'\n"
    nguoi_khac, cua_pr = "ops/leases/nguoi-khac.yaml", "ops/leases/cua-pr.yaml"
    with tempfile.TemporaryDirectory() as t:
        kho = Path(t)
        _git(kho, "init", "-q", "-b", "master")
        _git(kho, "commit", "-q", "--allow-empty", "-m", "nen")
        nen = _git(kho, "rev-parse", "HEAD")

        def them(ten):
            _git(kho, "checkout", "-q", "--detach", nen)
            (kho / ten).parent.mkdir(parents=True, exist_ok=True)
            (kho / ten).write_text(han if ten.endswith(".yaml") else "a\n", encoding="utf-8")
            _git(kho, "add", ten)
            _git(kho, "commit", "-q", "-m", ten)
            return _git(kho, "rev-parse", "HEAD")
        dich = them(nguoi_khac)

        def do(ten, nhanh_dich="master", mot_cha=False):
            dau, da_kiem = them(ten), []
            cay = _git(kho, "merge-tree", "--write-tree", dich, dau)
            hop = _git(kho, "commit-tree", cay, "-p", dich, *([] if mot_cha else ["-p", dau]), "-m", "merge ref")
            _git(kho, "checkout", "-q", "--detach", hop)
            bang((kho / nguoi_khac).is_file() and (kho / ten).is_file(), "fixture vo hieu: merge ref phai co tep cua ca hai ben")

            def chay_lenh(cmd, **k):
                if cmd[0] == "git":
                    return subprocess.run(cmd, **k)
                da_kiem.append(cmd[1:4])
                return type("R", (), {"returncode": 0, "stdout": b"", "stderr": b""})()
            env = {"CI_DUONG_NHANH_SU_KIEN": "pull_request", "CI_DUONG_NHANH_GOC": nen, "CI_DUONG_NHANH_DAU": dau, "CI_DUONG_NHANH_MERGE": hop,
                   "GITHUB_BASE_REF": nhanh_dich}
            rc, out = chay_m(m, env, kho=kho, chay_lenh=chay_lenh, bay_gio=MOC)
            return rc, out, da_kiem
        rc, out, da_kiem = do("docs/a.md")
        bang(rc == 0 and "(0 lease doi trong 1 tep doi, 0 loi, " in out and not da_kiem, f"lease nguoi khac khong duoc tinh: rc={rc} {out!r} {da_kiem}")
        for nhanh, rc_mong in (("master", 1), ("ops/khac", 0)):
            rc, out, da_kiem = do(cua_pr, nhanh)
            chan = [x for x in out.splitlines() if x.startswith(TT + "CHAN ")]
            bang(rc == rc_mong and [cua_pr in x for x in chan] == [True] * rc_mong and nguoi_khac not in out and "(1 lease doi trong 1 tep doi, 0 loi, " in out
                 and da_kiem == [["ops/lease_publish.py", "check", cua_pr]], f"lease cua PR vao {nhanh}: mong rc {rc_mong}, duoc {rc} {out!r} {da_kiem}")
        rc, out, da_kiem = do("docs/a.md", mot_cha=True)
        bang(rc == 1 and "KHONG DO DUOC" in out and not da_kiem, f"merge ref mot cha phai rc 1 KHONG DO DUOC: rc={rc} {out!r}")


CA = [ca_push_khong_goi_git, ca_sha_hong_thi_do, ca_lease_hong_that_thi_do, ca_lease_tot_that_thi_dat, ca_actor_la,
      ca_muc_khong_phai_tep_thuong, ca_xoa_lease_thi_dat, ca_khong_lease_thi_dat, ca_cli_that, ca_lease_con_han_goi_check,
      ca_cau_truc_workflow, ca_chan_1a_con_han, ca_chan_1b_withdrawn_con_han, ca_chan_1c_chi_expires, ca_khong_chan_2a_het_han,
      ca_khong_chan_2b_withdrawn_trong_10_phut, ca_khong_chan_2c_da_bi_thay_the, ca_khong_chan_2d_nhanh_dich_khac,
      ca_khong_chan_2e_xoa_lease, ca_fail_close_3_thieu_han, ca_fail_close_3_base_ref, ca_lech_truong_3_lay_muon_hon,
      ca_doi_chung_lich_su, ca_goc_cu_khong_tinh_lease_nguoi_khac]

# (ten, tep, chuoi goc, chuoi thay, ca phai do). wp1852 r3: ca phai do co the la TUPLE (moi ca deu phai do); `ten[#a,#b]` =
# ca `ten` do VA thong diep neu dung cac hang `#a:`, `#b:` (ca doi chung lich su).
DOT_BIEN = [
    ("bo_chot_su_kien", "ma", 'if su_kien != "pull_request":', "if False:", "ca_push_khong_goi_git"),
    ("none_thanh_dat", "ma", "        return 1\n    lease = sorted(", "        return 0\n    lease = sorted(", "ca_sha_hong_thi_do"),
    ("nuot_loi_lease", "ma", "return 1 if loi or cong else 0", "return 0", "ca_lease_hong_that_thi_do"),
    ("bo_fetch_depth", "wf", "          fetch-depth: 0\n", "          fetch-depth: 1\n", "ca_cau_truc_workflow"),
    ("symlink_coi_la_xoa", "ma", "elif p.is_symlink() or not p.is_file():", "elif False:", "ca_muc_khong_phai_tep_thuong"),
    ("loc_hai_gach", "ma", "loi += cdn.kiem_lease(doi,", "loi += cdn.kiem_lease({x for x in doi if x.count('/') == 2},",
     "ca_lease_con_han_goi_check"),
    ("if_false_buoc_kiem", "wf", "        run: python ops/kiem_lease_pr.py\n", "        if: false\n        run: python ops/kiem_lease_pr.py\n",
     "ca_cau_truc_workflow"),
    ("tien_to_thieu_gach", "ma", 'duong.startswith("ops/leases/")', 'duong.startswith("ops/leases")', "ca_khong_lease_thi_dat"),
    ("loc_paths", "wf", "  pull_request:\n", "  pull_request:\n    paths: [\"ops/leases/**\"]\n", "ca_cau_truc_workflow"),
    ("cli_luon_0", "ma", "raise SystemExit(chay())", "raise SystemExit(0)", "ca_cli_that"),
    ("coe_selftest", "wf", "        run: python ops/kiem_lease_pr_test.py\n",
     "        continue-on-error: true\n        run: python ops/kiem_lease_pr_test.py\n", "ca_cau_truc_workflow"),
    # wp1852 r3 §4 mục 5.
    ("tat_cong_moi", "ma", "    dong = []\n", "    return []\n",
     ("ca_chan_1a_con_han", "ca_chan_1b_withdrawn_con_han", "ca_chan_1c_chi_expires", "ca_doi_chung_lich_su[#1801,#1783,#1778]")),
    ("bo_so_han", "ma", "        if han <= bay_gio:\n", "        if False:\n", ("ca_khong_chan_2a_het_han", "ca_doi_chung_lich_su[#1611]")),
    ("bo_nhanh_dich", "ma", "if nhanh_dich != mac_dinh:", "if False:", "ca_khong_chan_2d_nhanh_dich_khac"),
    ("withdrawn_la_du", "ma", ' and han <= bay_gio + CHO_RUT:', ":", "ca_chan_1b_withdrawn_con_han"),
    ("chi_lease_until", "ma", 'TRUONG_HAN = ("lease_until", "lease_expires_at_utc")', 'TRUONG_HAN = ("lease_until",)', "ca_chan_1c_chi_expires"),
    ("lay_som_hon", "ma", "return max(gia), None", "return min(gia), None", "ca_lech_truong_3_lay_muon_hon"),
    ("bo_kiem_base_ref_vang", "ma", "if not nhanh_dich:", "if False:", "ca_fail_close_3_base_ref"),
    ("sai_tien_to", "ma", 'TIEN_TO_CONG = TIEN_TO + "LEASE_VAO_MAC_DINH: "', "TIEN_TO_CONG = TIEN_TO",
     ("ca_fail_close_3_thieu_han", "ca_fail_close_3_base_ref")),
    # wp1980: N5, N6.
    ("goc_chua_chuan_hoa", "ma", "doi = cdn.doc_diff(env2,", "doi = cdn.doc_diff(env,", "ca_goc_cu_khong_tinh_lease_nguoi_khac"),
    ("khong_chuan_hoa_thi_dat", "ma", 'print(f"{TIEN_TO}{ly} - DO", file=ra)\n        return 1', 'print(f"{TIEN_TO}{ly} - DO", file=ra)\n        return 0',
     "ca_goc_cu_khong_tinh_lease_nguoi_khac"),
]


def giet_dung(kq2, ca_dich) -> bool:
    for c in (ca_dich if isinstance(ca_dich, tuple) else (ca_dich,)):
        ten, _, hang = c.partition("[")
        loi = kq2.get(ten)
        if loi is None or not all(f"{h}:" in loi for h in hang.rstrip("]").split(",") if h):
            return False
    return True


def chay_ca(m, wf):
    kq = {}
    for f in CA:
        try:
            f(m, wf)
            kq[f.__name__] = None
        except TinHieuCa as e:
            kq[f.__name__] = str(e)
    return kq


def main() -> int:
    wf = WF.read_text(encoding="utf-8")
    kq = chay_ca(nap(MA, "kiem_lease_pr_that"), wf)
    for ten, loi in kq.items():
        print(("DAT " if loi is None else "DO  ") + ten + ("" if loi is None else f" :: {loi}"))
    dat = sum(1 for x in kq.values() if x is None)
    print(f"CA: {dat}/{len(kq)} dat")
    giet = 0
    for ten, tep, goc, thay, ca_dich in DOT_BIEN:
        with tempfile.TemporaryDirectory() as t:
            nguon = MA.read_text(encoding="utf-8") if tep == "ma" else wf
            bang_ok = nguon.count(goc) == 1
            if not bang_ok:
                print(f"DOT BIEN {ten}: KHONG AP DUOC (moc xuat hien {nguon.count(goc)} lan) - tinh la song")
                continue
            moi = nguon.replace(goc, thay)
            if tep == "ma":
                shutil.copy(CDN, Path(t) / "ci_duong_nhanh.py")
                (Path(t) / "kiem_lease_pr.py").write_text(moi, encoding="utf-8")
                m2, wf2 = nap(Path(t) / "kiem_lease_pr.py", f"kiem_lease_pr_dot_bien_{ten}"), wf
            else:
                m2, wf2 = nap(MA, f"kiem_lease_pr_wf_{ten}"), moi
            kq2 = chay_ca(m2, wf2)
            do = sorted(k for k, v in kq2.items() if v is not None)
            ok = giet_dung(kq2, ca_dich)
            giet += ok
            print(f"DOT BIEN {ten}: {'GIET' if ok else 'SONG'} (ca do: {do}, can: {ca_dich})")
    print(f"DOT BIEN: {giet}/{len(DOT_BIEN)} bi giet dung ca")
    tong = dat == len(kq) and giet == len(DOT_BIEN)
    print(f"TONG: {'DAT' if tong else 'DO'}")
    return 0 if tong else 1


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="backslashreplace")
    raise SystemExit(main())

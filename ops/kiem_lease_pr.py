#!/usr/bin/env python3
"""Kiểm lease THÊM/SỬA trong một PR ở MỌI đường — packet #1445 r1 (đặc tả `ops/specs/lease-pr-r1.md`).

VÌ SAO CÓ. Bộ kiểm lease nghiêm (`lease_publish.kiem` / `lease_publish.py check`) chỉ chạy ở hai chỗ:
`ci_duong_nhanh.py kiem-re` (PR chỉ đổi `ops/{land,leases,reviews,specs}/**`) và `ops-publish-lease.yml` (nhánh `ops/**`).
Lease đi kèm một PR đường thường vì thế vào master mà không ai kiểm. Đo trên `6774181` (Issue #1445): 48/209 lease không qua
kiểm nghiêm. PR đầu tiên sửa riêng một lease như vậy mới đỏ (PR #1442 phải làm lại thành #1443).

CÁCH LÀM. Tệp này KHÔNG có luật riêng. Nó chỉ import ba hàm của `ci_duong_nhanh.py` để cùng một định nghĩa được dùng ở mọi đường:
  · `chuan_hoa_cap(env)` (wp1980): gốc so sánh = cha thứ nhất đã kiểm của merge ref, để lease người khác vừa land không tính cho PR.
  · `doc_diff(env)`: tập tệp đổi của PR, cùng định nghĩa với bộ phân loại `chuan-bi`. `None` = KHÔNG ĐO ĐƯỢC.
  · `kiem_lease(doi)`: lease còn hạn chạy `lease_publish.py check`; lease hết hạn chạy `kiem(bo_qua_han=True)`. Tệp đã xoá bỏ qua.
`ci.yml` và `ci_duong_nhanh.py` cố ý KHÔNG bị sửa: lease `wp1448-r2-g1-claude` giữ chúng tới 2026-11-23T08:00Z.

LUẬT THOÁT:
  · sự kiện khác `pull_request` ⇒ rc 0, không gọi git (cổng là PR; push/dispatch không có gì để chặn);
  · `chuan_hoa_cap` hoặc `doc_diff` = None ⇒ rc 1 (fail-close: không biết PR đổi gì thì không được nói "không có lease hỏng");
  · có lỗi lease ⇒ rc 1; còn lại rc 0.

GIỚI HẠN (đặc tả §2): check mới chưa chặn merge cho tới khi chủ kho thêm context `kiem-lease-pr` vào ruleset. Chốt `GITHUB_ACTOR`
của `check` áp cho lease còn hạn, y như đường nhanh.

CỔNG LEASE-VÀO-MẶC-ĐỊNH — packet wp1852 r3 (đặc tả `ops/specs/wp1852-r3.md` §2, Issue #1852). Luật `land-packets` cấm tệp lease
vào nhánh mã, nhưng không cổng nào cưỡng chế: #1778, #1783, #1801 đưa lease CÒN HẠN vào master, lease ấy tiếp tục giữ write set
sau lần merge (#1801: thêm ~3,4 giờ). Phép kiểm RIÊNG `kiem_vao_mac_dinh`, chạy trên chính tập lease đổi của PR:
  · nhánh đích = `GITHUB_BASE_REF` (Actions tự đặt cho `pull_request`); vắng/rỗng ⇒ KHÔNG ĐO ĐƯỢC, rc 1. Nhánh mặc định
    `master`, đổi được qua `CI_DUONG_NHANH_NHANH_MAC_DINH`. Đích khác nhánh mặc định ⇒ cổng im lặng;
  · hạn = giá trị MUỘN HƠN của `lease_until` / `lease_expires_at_utc` (chiều fail-close); thiếu cả hai, hay một trường có mặt
    mà không parse được ⇒ KHÔNG ĐO ĐƯỢC, rc 1;
  · đã rút = có `da_bi_thay_the`, hoặc có `withdrawn_at_utc` VÀ hạn ≤ thời điểm check + 10 phút (Q3). Chỉ có
    `withdrawn_at_utc` mà hạn còn xa thì CHƯA rút (F-01);
  · còn hạn (hạn > thời điểm check) và chưa rút ⇒ CHẶN, rc 1. Thời điểm check tính MỘT lần cho cả lượt (`bay_gio`).
Phán quyết KHÔNG phụ thuộc rc của `kiem_lease()` (tiến trình con của nó so hạn bằng đồng hồ thật). Mọi dòng cổng in mở đầu
bằng `KIEM_LEASE_PR: LEASE_VAO_MAC_DINH:` — tiền tố không trùng chữ nào của `kiem_lease()` / `lease_publish.py`.

Dùng: python ops/kiem_lease_pr.py   (đọc CI_DUONG_NHANH_SU_KIEN / _GOC / _DAU / _MERGE từ môi trường)
"""
from __future__ import annotations

import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_duong_nhanh as cdn  # noqa: E402  (đường import phải có trước)

TIEN_TO = "KIEM_LEASE_PR: "
# wp1852 r3 (§2): cổng lease-vào-mặc-định.
TIEN_TO_CONG = TIEN_TO + "LEASE_VAO_MAC_DINH: "
BIEN_NHANH_DICH = "GITHUB_BASE_REF"
NHANH_MAC_DINH = "master"
TRUONG_HAN = ("lease_until", "lease_expires_at_utc")
CHO_RUT = timedelta(minutes=10)


def la_lease(duong: str) -> bool:
    return duong.startswith("ops/leases/") and duong.endswith((".yaml", ".yml"))


def han_lease(lease):
    """(hạn, None) với hạn = giá trị MUỘN HƠN của các trường hạn có mặt; (None, lý do) nếu thiếu cả hai hoặc một trường không parse."""
    gia = []
    for k in TRUONG_HAN:
        if k in lease:
            han = cdn._han_lease(lease[k])
            if han is None:
                return None, f"truong {k}={lease[k]!r} khong parse duoc"
            gia.append(han)
    if not gia:
        return None, "thieu ca hai truong han (lease_until, lease_expires_at_utc)"
    return max(gia), None


def _co(lease, khoa) -> bool:
    return lease.get(khoa) not in (None, "", [], {})


def kiem_vao_mac_dinh(env, lease_doi, kho, bay_gio, ra) -> list[str]:
    """wp1852 r3 §2: lease CÒN HẠN mà CHƯA RÚT đi vào nhánh mặc định ⇒ dòng CHAN. Trả các dòng đã in (rỗng = không chặn)."""
    dong = []

    def bao(s):
        dong.append(TIEN_TO_CONG + s)
        print(dong[-1], file=ra)
    nhanh_dich = env.get(BIEN_NHANH_DICH) or ""
    if not nhanh_dich:
        bao(f"KHONG DO DUOC nhanh dich: {BIEN_NHANH_DICH} vang/rong voi su kien pull_request - DO")
        return dong
    mac_dinh = env.get(cdn.BIEN_NHANH_MAC_DINH) or NHANH_MAC_DINH
    if nhanh_dich != mac_dinh:
        return dong
    try:
        import yaml
    except ImportError:
        bao("KHONG DO DUOC thieu PyYAML - khong doc duoc lease")
        return dong
    for x in lease_doi:
        p = Path(kho) / x
        if p.is_symlink() or not p.is_file():
            continue  # đã xoá ⇒ bỏ qua; mục lạ ⇒ `chay()` đã báo lỗi
        try:
            lease = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception as e:
            bao(f"KHONG DO DUOC {x}: lease khong parse duoc ({type(e).__name__})")
            continue
        if not isinstance(lease, dict):
            bao(f"KHONG DO DUOC {x}: lease khong phai mapping")
            continue
        han, ly_do = han_lease(lease)
        if han is None:
            bao(f"KHONG DO DUOC {x}: {ly_do}")
            continue
        if han <= bay_gio:
            continue
        if _co(lease, "da_bi_thay_the"):
            continue
        if _co(lease, "withdrawn_at_utc") and han <= bay_gio + CHO_RUT:
            continue
        bao(f"CHAN {x} lease_id={lease.get('lease_id')} han={han.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ} con han, chua rut, "
            f"PR nham nhanh mac dinh {mac_dinh!r}. Sua: (1) tach lease ra nhanh `ops/**` rieng, khong dua vao nhanh ma; "
            f"hoac (2) them commit rut han (`withdrawn_at_utc` va han <= luc check + 10 phut) vao PR")
    return dong


def chay(env=os.environ, chay_lenh=subprocess.run, kho=cdn.ROOT, ra=None, bay_gio=None) -> int:
    ra = ra if ra is not None else sys.stdout
    su_kien = env.get(cdn.BIEN_SU_KIEN) or ""
    if su_kien != "pull_request":
        print(f"{TIEN_TO}su_kien={su_kien!r} khong phai pull_request - cong la PR, bo qua (rc 0)", file=ra)
        return 0
    env2, ly = cdn.chuan_hoa_cap(env, chay_lenh, kho)
    if env2 is None:
        print(f"{TIEN_TO}{ly} - DO", file=ra)
        return 1
    doi = cdn.doc_diff(env2, chay_lenh, kho)
    if doi is None:
        print(f"{TIEN_TO}KHONG DO DUOC tap tep doi cua PR (SHA vang/hong, git loi, nhieu merge-base hoac dau ra cut) - DO", file=ra)
        return 1
    lease = sorted(x for x in doi if la_lease(x))
    bay_gio = bay_gio or datetime.now(timezone.utc)  # wp1852 r3: thoi diem check tinh MOT lan cho ca luot
    loi = []
    for x in lease:
        p = Path(kho) / x
        # Review r1 F2: `kiem_lease` bỏ qua mọi thứ không phải `is_file()` như thể đã xoá — một symlink TREO (hay thư mục) đặt
        # đúng tên lease sẽ lọt xanh. Chỉ "không còn gì ở đường dẫn" (lexists sai) mới là xoá; symlink/thư mục/mục lạ là LỖI.
        if not os.path.lexists(p):
            print(f"{TIEN_TO}lease doi: {x!r} (da xoa - bo qua)", file=ra)
        elif p.is_symlink() or not p.is_file():
            loi.append(f"lease khong phai tep thuong (symlink/thu muc/muc la): {x!r}")
        else:
            print(f"{TIEN_TO}lease doi: {x!r}", file=ra)
    loi += cdn.kiem_lease(doi, kho, chay_lenh, bay_gio, ra)
    cong = kiem_vao_mac_dinh(env, lease, kho, bay_gio, ra)  # wp1852 r3: phan quyet RIENG, khong doc rc cua kiem_lease
    for x in loi:
        print(f"{TIEN_TO}LOI - {x}", file=ra)
    print(f"{TIEN_TO}{'DO' if loi or cong else 'DAT'} ({len(lease)} lease doi trong {len(doi)} tep doi, {len(loi)} loi, "
          f"{len(cong)} dong cong vao mac dinh)", file=ra)
    return 1 if loi or cong else 0


if __name__ == "__main__":
    cdn._ep_utf8()
    raise SystemExit(chay())

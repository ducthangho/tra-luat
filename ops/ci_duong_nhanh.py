#!/usr/bin/env python3
"""ci_duong_nhanh — phân loại PR theo DIFF để `ci.yml` chọn đường nhanh cho PR chỉ đổi hồ sơ.

Packet #674 `CI-DUONG-NHANH-HO-SO` (đặc tả r2, ops/specs/CI-DUONG-NHANH-HO-SO-r2.md).

VÌ SAO CÓ TỆP NÀY, VÀ VÌ SAO LOGIC KHÔNG NẰM TRONG YAML
Ruleset `bao-ve-cong-dang-lease` đòi ba check (`gate`, `gate-ops`, `gate-packet-loop`) xanh trên ĐÚNG head (theo đặc tả
r2 — cấu hình ruleset thật trên GitHub KHÔNG ĐO ĐƯỢC offline), nên PR bookkeeping chỉ thêm `ops/land/*.yaml` vẫn phải
chạy trọn gate (đo 29-09-2026: run 36518707072, job `gate (ubuntu-latest)` 52 phút). Không được dùng `paths:` /
`paths-ignore:`: workflow không chạy thì check bắt buộc VẮNG MẶT và PR kẹt chờ (hành vi GitHub theo tài liệu, chưa tự đo
trên kho này), mà "vắng mặt" nhìn giống hệt "xanh". Nên ba job vẫn KHỞI ĐỘNG và báo kết quả; chỉ các bước nặng có `if:`
mức bước theo output `che_do` của job `chuan-bi` (`y03`, `y06` khoá). Quyết định `che_do` sống ở ĐÂY (Python, có phản
chứng chạy được — ops/ci_duong_nhanh_test.py), không sống trong biểu thức YAML.

BA TRẠNG THÁI, FAIL-CLOSE (danh sách CHO PHÉP, không phải danh sách CẤM)
  · đo được diff VÀ mọi tệp đổi khớp `ALLOWLIST_TIEN_TO`  ⇒ `duong_nhanh`
  · đo được diff VÀ có ít nhất một tệp ngoài allowlist     ⇒ `day_du`
  · KHÔNG ĐO ĐƯỢC (không phải pull_request, thiếu/hỏng SHA — kể cả `github.sha` —, git lỗi/ném, đầu ra cụt) ⇒ `day_du`
Chỉ MỘT giá trị (`duong_nhanh`) mở đường bỏ bước; mọi giá trị lạ, rỗng hay vắng đều thành đầy đủ ở phía
`ci.yml` (`!= 'duong_nhanh'`; `y02`, `y03` khoá dạng biểu thức, còn output VẮNG đọc thành chuỗi rỗng là ngữ nghĩa biểu
thức GitHub Actions theo tài liệu, chưa tự đo). Diff rỗng ⇒ `duong_nhanh` (Q3 chủ kho), có dòng log riêng để phân biệt.

Diff là `base...head` (BA chấm = từ merge-base tới head), KHÔNG phải `base..head`: hai chấm tính cả việc
nhánh đích đã tiến thêm sau khi PR rẽ ra, biến PR hồ sơ thành "có tệp mã" (đo ở test t11). Ba chấm có (ít nhất)
hai chỗ mù do LỊCH SỬ, đã đo 30-09-2026 và đều đóng theo M4: (1) nhiều merge-base (criss-cross) ⇒ ba chấm dùng MỘT base,
giấu thay đổi mã mà merge thật mang vào ⇒ đòi `merge-base --all` ra ĐÚNG một SHA, không thì KHÔNG ĐO ĐƯỢC;
(2) base ĐỔI TÊN tệp/thư mục hồ sơ ra vùng mã ⇒ merge thật (ort, dò đổi tên) mang sửa đổi của PR sang đường dẫn
MỚI trong vùng mã, ba chấm vẫn chỉ thấy đường dẫn cũ ⇒ phân loại trên HỢP của ba chấm và diff `goc -> cây merge`
(`git merge-tree --write-tree`, cùng thuật toán merge với GitHub — tương đương đó theo tài liệu, chưa tự đo trên
GitHub). Mô phỏng ấy xuất phát từ `goc`, còn commit mà các job checkout và test là
`github.sha` (merge ref: không bước `actions/checkout` nào của `ci.yml` khai `ref:` — `y13` khoá `with:` của mọi bước — và
khi ấy checkout lấy `github.sha` theo tài liệu GitHub, chưa tự đo trên runner) — hai thứ trùng nhau hay không là KHÔNG ĐO
ĐƯỢC offline. Nên hợp thêm diff `goc -> github.sha` (cross-review lượt 9): base.sha cũ hơn đầu nhánh đích mà nhánh đích
đã đổi tên hồ sơ ra vùng mã thì merge THẬT sửa mã ⇒ `day_du`. Thiếu/hỏng `github.sha` hoặc git không đọc được nó ⇒
KHÔNG ĐO ĐƯỢC ⇒ `day_du`. wp1980: ở `pull_request`, `goc` là CHA THỨ NHẤT đã kiểm của merge ref (`ngu_canh_merge`), không phải
`base.sha` của sự kiện — `base.sha` cũ làm mã người khác đã land tính vào PR; không dựng được ngữ cảnh ⇒ `day_du`. `--no-renames` để đổi tên KHỎI vùng cũng tính là chạm tệp cũ; nếu không,
`git mv scripts/tl.py ops/land/tl.py` chỉ hiện đường dẫn ĐÍCH và PR mã lọt vào đường nhanh (test t12). `-z` để tên tệp
có dấu/xuống dòng không bị git bọc dấu nháy.

GIỚI HẠN, NÓI THẲNG (không phải ranh giới an ninh):
  · Bộ phân loại chạy từ CÂY MERGE của PR và `ci.yml` cũng do PR mang theo (sự kiện `pull_request` chạy workflow của
    merge ref — theo tài liệu GitHub, chưa tự đo). PR sửa CHÍNH tệp này hoặc `ci.yml` tự quyết đường của mình; chốt
    cho việc đó là review (`sensitive`), không phải mã. Allowlist chặn NHẦM LẪN, không chặn tác giả cố ý.
  · Allowlist theo TIỀN TỐ, không theo phần mở rộng: một `.py` đặt dưới `ops/land/**` vẫn là đường nhanh
    (Q2 chủ kho giữ đúng bốn tiền tố).
  · `pull_request.base.sha`/`head.sha` luôn là SHA đầy đủ (khớp `MAU_SHA`) ở mọi sự kiện con: theo tài liệu GitHub,
    chưa tự đo.

LỆNH `kiem-re` (bước bù cho các bước bị bỏ, chỉ chạy khi `che_do == duong_nhanh`):
  YAML parse được · `git diff --check` · lease đổi phải qua `lease_publish` · ba ca kiểm DỮ LIỆU của lease_publish_test ·
  mọi đường dẫn đổi là TỆP THƯỜNG theo MODE TRONG GIT (`kiem_mode_git`: 100644/100755 hoặc xoá; gitlink, symlink ⇒ ĐỎ) ·
  cây ĐĨA chép được như `t82` của bước bị bỏ, kể cả ngoài diff (`kiem_symlink_treo_ca_cay`: duyệt ĐÚNG đường `t82` đi — CẢ
  cây, THEO symlink thư mục; ĐỎ khi có symlink treo, vòng symlink thư mục hay lá không phải tệp thường; bất biến, từng chốt
  và giới hạn ở docstring hàm).
Hai chỗ khác chữ trần của đặc tả r2, ĐO ngày 29-09-2026. CHỦ KHO ĐÃ DUYỆT CẢ HAI (lựa chọn (a)) — erratum của đặc tả r2,
không sửa r2: https://github.com/ducthangho/tra-luat/issues/674#issuecomment-5887720007 . Với reviewer: đây là HÀNH VI ĐƯỢC
DUYỆT, không phải finding về chính sách; vẫn tìm lỗi TRONG cách hiện thực (ví dụ `bo_qua_han` bỏ thêm chốt nào khác không,
ba loại khoảng trắng có bị tắt rộng hơn ba loại đó không).
  · D1 — `git diff --check` chạy với `core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab`. Trên TOÀN
    BỘ 345 merge first-parent tính tới 1741e0a (lệnh lấy tối đa 400, không chạm trần — đo lại 01-10-2026: khớp), 63 lần chỉ
    đổi hồ sơ và 8/63 trượt `--check` nguyên bản (dấu cách cuối dòng trong verdict `.md`/`.patch`, dòng trống cuối tệp
    yaml). Chốt cứng sẽ chặn oan ~13% (8/63 tại 1741e0a) đúng lớp PR mà đường nhanh sinh ra để giải. Bản tinh chỉnh
    vẫn bắt dấu xung đột còn sót (`<<<<<<<`, `=======`, `>>>>>>>`): `--check` báo chúng ngoài `core.whitespace` (`t20c`,
    `t20r` đo dưới đúng cấu hình trên). Thuộc tính thì KHÁC: một `.gitattributes` do PR mang vào (ở mọi độ sâu theo tài
    liệu git; `t20p` đo ở nhiều độ sâu) được git đọc từ CÂY LÀM VIỆC và cấu hình được chính các chốt. Đo được:
    `conflict-marker-size` (cross-review lượt 8), `binary`, `-diff` (`t20p`, 01-10-2026) tắt báo dấu xung đột của
    `--check`; `diff` (set) ép tệp có NUL thành "văn bản" cho `--numstat` (cross-review lượt 9, `t20t`); `-diff` trên tệp
    CRLF làm `merge-tree` mất dò đổi tên thư mục, biến merge XUNG ĐỘT thành merge sạch (tự đo khi vá lượt 9, `t11e`).
    Nên MỌI lệnh git chạy bộ máy diff/merge của tệp này đọc thuộc tính từ cây GỐC (`--attr-source=<goc>`; git không
    có cờ này ⇒ lệnh lỗi ⇒ `day_du` / kiem-re ĐỎ, tức fail-close — phiên bản git của runner chưa đo): ba chấm
    `--name-only`, `merge-tree`, diff `goc -> cây` (cây merge-tree và `github.sha`), `--check`, `--numstat`, và
    `merge-tree` + ba `--raw` của `kiem_mode_git`. Các lệnh `--name-only --no-renames` so OID giữa hai cây và không dò
    đổi tên; chúng có đọc thuộc tính hay không là CHƯA ĐO — `--attr-source` ở đó là chốt thống nhất (`t20u` khoá đối số
    từng lời gọi), không phải vá một đường đã đo được.
    `merge-base --all` chỉ đọc đồ thị commit: không cần chốt.
    Ngoài phạm vi của câu này (không phải lệnh git của tệp này): byte trong cây làm việc do `actions/checkout` dựng
    đã chịu thuộc tính của PR (`eol`/`text`/`working-tree-encoding`/`ident`) — `kiem_yaml`/`kiem_loai_tep`/`kiem_lease`
    đọc đúng các byte ấy, cũng là byte mà các bước bị bỏ và checkout của master đọc (chưa đo riêng, kể cả trên runner).
    KHÔNG chặn `.gitattributes`: PR hồ sơ có thêm tệp như thế dưới `ops/reviews/` (`-whitespace` cho verdict chép nguyên
    byte — PR #667 merge 3fee59e, PR #670 merge dcd5fe0). Tệp NHỊ PHÂN (git đoán theo nội dung + thuộc tính GỐC) thì
    `--check` bỏ qua hẳn ⇒ `kiem_nhi_phan` coi là KHÔNG ĐO ĐƯỢC, ĐỎ (tại 3569472cb9: 0/1991 tệp dưới allowlist là nhị phân).
  · D2 — `lease_publish.py check` là cổng ĐĂNG lease: lease đã hết hạn thì nó trả rc=8 "hết hạn" theo thiết kế,
    mà bookkeeping thu hồi/đóng lease có thể chính là sửa một lease đã hết hạn. Lease CÒN HẠN đổi trong PR chạy đúng
    `check`; lease HẾT HẠN chạy `kiem(bo_qua_han=True)` — mọi chốt như `check` không `--du-bao` (đúng lời gọi của
    kiem-re), chỉ bỏ chốt hạn (`t191` của `ops/lease_publish_test.py` đòi đúng một chốt được miễn) — nên KHÔNG được
    miễn kiểm chỉ vì hết hạn. Cả hai đuôi `.yaml` và `.yml`. Giới hạn: bia mộ hai chiều của `kiem` đọc các lease khác
    trên mọi ref dưới `refs/heads` và `refs/remotes` (`_quet_lease_toan_kho` qua `_cac_ref_cuc_bo`: `for-each-ref` rồi
    `ls-tree` từng ref), KHÔNG đọc tag và KHÔNG đọc cây làm việc (`t21b` đo cả bốn vị trí trên `lease_publish` thật).
    Nên số tệp lease trượt là số CỦA PHẠM VI ref, không phải của kho: tại 3569472cb9 (119 tệp lease) một kho chỉ có
    nhánh đang checkout cho 6/119 trượt (cả 6 `CHAN [8]` bia mộ), một bản sao có 529 ref cục bộ cho 0/119 (529 chưa đối
    chiếu `ls-remote`, nên không khẳng định là đủ). Trên CI, job `gate-ops` checkout TOÀN BỘ lịch sử (`fetch-depth`
    không giới hạn); nó có nạp `refs/remotes/origin/*` của các nhánh `ops/**` hay không là KHÔNG ĐO ĐƯỢC offline — tài
    liệu `actions/checkout` nói chế độ ấy lấy mọi nhánh và tag. Nếu có, bia mộ thấy các nhánh ấy như ở bản sao nhiều
    ref; nếu không, PR hồ sơ sửa một lease hết hạn mà bia mộ chỉ nằm trên nhánh khác sẽ ĐỎ (`CHAN [8]`, fail-close).
    Hệ quả CÓ CHỦ ĐÍCH về actor (chủ kho chọn khai, không đổi chốt — Issue #674, 2026-09-30): `kiem`/`check`
    giữ chốt thẩm quyền theo `GITHUB_ACTOR`, nên PR hồ sơ THÊM/SỬA lease dưới `ops/leases/` do bot (actor khác chủ
    kho) đẩy sẽ ĐỎ ở đường nhanh (`CHAN [4]`; `GITHUB_ACTOR` là tài khoản kích hoạt lượt chạy theo tài liệu GitHub,
    chưa tự đo với bot) trong khi đường đầy đủ không chạy chốt này. XOÁ lease thì KHÔNG đỏ:
    `kiem_lease` bỏ qua tệp đã xoá (không còn gì để kiểm). Đỏ ở đây là fail-close đúng
    hướng; muốn đường nhanh cho PR lease do bot đẩy thì phải là quyết định mới về thẩm quyền, không phải nới tại chỗ.
"""
from __future__ import annotations

import errno
import os
import re
import shutil
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAY_DU, DUONG_NHANH = "day_du", "duong_nhanh"
BIEN_SU_KIEN, BIEN_GOC, BIEN_DAU = "CI_DUONG_NHANH_SU_KIEN", "CI_DUONG_NHANH_GOC", "CI_DUONG_NHANH_DAU"
BIEN_MERGE = "CI_DUONG_NHANH_MERGE"   # `github.sha`: commit merge cac job checkout va test (theo tai lieu GitHub, xem docstring)
ALLOWLIST_TIEN_TO = ("ops/land/", "ops/leases/", "ops/reviews/", "ops/specs/")
MAU_SHA = re.compile(r"[0-9a-f]{40}")
CAU_HINH_WHITESPACE = "core.whitespace=-blank-at-eol,-blank-at-eof,-space-before-tab"
TOI_DA_TEN_IN = 5
# wp1113 (dac ta CI-LAN-LUU-TRU r1): push master va workflow_dispatch cung duoc phan loai, fail-close.
SU_KIEN_PHAN_LOAI = ("pull_request", "push", "workflow_dispatch")
BIEN_CHE_DO_VAO = "CI_DUONG_NHANH_CHE_DO_VAO"           # input `che_do` cua workflow_dispatch: tu_dong | day_du
BIEN_NHANH_MAC_DINH = "CI_DUONG_NHANH_NHANH_MAC_DINH"   # github.event.repository.default_branch
BIEN_NHANH_DICH = "CI_DUONG_NHANH_NHANH_DICH"           # github.event.pull_request.base.ref (#2151; rong o su kien khac)
MAU_TEN_NHANH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}")
# Ma CAP NONG: tep dat THANG duoi mot tien to (duong dan chi gom ops/<tien to>/<ten>). `.yaml`/`.yml` KHONG o day: ops/land/*.yaml la ho so land.
DUOI_MA_CAP_NONG = (".py", ".sh", ".bash", ".ps1", ".psm1", ".bat", ".cmd", ".js", ".mjs")
MODE_MOI_VE_DAY_DU = {"100755": "tep thuc thi", "120000": "symlink", "160000": "gitlink"}
CA_DU_LIEU = ("t23_MOI_lease_THAT_trong_kho_phai_QUA", "t26_moi_bien_nhan_review_phai_khop_BAM_tep_no_tro_toi",
              "t27_canh_bao_trong_bien_nhan_phai_duoc_NANG_len_muc_luc")
MA_KIEM_HET_HAN = (
    "import sys\nsys.path.insert(0, 'ops')\nimport lease_publish as lp\n"
    "try:\n    lp.kiem(lp._doc_yaml(sys.argv[1]), sys.argv[1], '.', bo_qua_han=True)\n"
    "except lp.Chan as e:\n    print('CHAN [%s]: %s' % (e.ma, e.thong_diep))\n    raise SystemExit(8)\n")
# wp1343 (CI-PACKET-LOOP-NHANH r3, M1/M2): output THU HAI `packet_loop`, doc lap voi `che_do`; chi DUNG chuoi `bo_qua` moi cho job
# manh nghi. Tap TIEN TO duoi day DO 16-11-2026 tren base 9c1661f: inotify (IN_OPEN/IN_ACCESS, moi tien trinh con) tren cay lam viec
# khi chay 1491 ca bat buoc, tru cac khoang `_snapshot1174` (bam ca cay, khong phu thuoc noi dung); cong ci.yml, CONTEXT.md va
# ops/KE_HOACH… (duong dan tinh trong tep ca). KHONG do: doc qua object git (lich su), va hai ca `CA_DAI` (doc gan ca cay ops/).
PL_CHAY, PL_BO_QUA = "chay", "bo_qua"
PHU_THUOC_PACKET_LOOP = (".agents/skills/", ".claude/dev/fixtures/", ".claude/dev/launcher.py", ".claude/dev/packet_loop", ".claude/hooks/session-start.sh", ".claude/settings.json", ".claude/skills/", ".github/workflows/ci.yml", ".gitignore", ".mcp.json",
                         "AGENTS.md", "CLAUDE.md", "CONTEXT.md", "docs/PROTOCOL_DA_PHIEN.md", "docs/adr/", "ops/KE_HOACH_THI_CONG_CLAUDE_CODEX.md", "ops/bien_nhan_v2.py", "ops/land/pr1270-wp1179-provenance/", "ops/lease_publish.py")
# #2151: tap kich hoat cua output `launcher`; dieu kien day du nam o `phan_loai_launcher`. So BANG, khong tien to.
PHU_THUOC_LAUNCHER = (".claude/dev/launcher.py", ".claude/dev/launcher_test.py", ".github/workflows/ci.yml")
# wp-ci-nghi-buoc: bang NHOM SELFTEST duoc nghi khi PR khong dung vao phan no kiem. Khoa = the trong output `nghi` (buoc nao mang the nao: xem
# `ci.yml`, ca y17 khoa hai chieu); gia tri = TIEN TO cua moi tep ma selftest ay THUC SU doc (cach do o dac ta). Bo sung tep phu thuoc
# moi cua mot selftest = them vao day, CUNG PR. Lop bu: luat nay khong ap cho push vao master.
NGHI_CHUNG = (".github/workflows/ci.yml", "ops/cai_", "ops/ci_duong_nhanh.py", "ops/cong_cu.")   # cham mot tep nay => khong nhom nao nghi
# Luat Git o BAT KY thu muc nao doi cach Git (va `eol_policy.py`) doc tep ma selftest tu tao, vd dau do DO5 cua `t56` => khong nhom nao nghi.
TEP_LUAT_GIT = (".gitattributes", ".gitignore")
_GOI = ("scripts/", "references/", "templates/", "agents/", ".github/checks/", "VERSION", "SKILL.md", "CHANGELOG.md", "requirements", "tl-setup", "tra_luat_config",
        "RELEASE_MANIFEST.json", ".gitattributes", ".editorconfig", ".gitignore", "AGENTS.md", "CONTEXT.md", "INSTALL.md", "README.md")
# Muc cap mot da biet cua kho, so BANG ca ten (khong tien to; thu muc mang `/` cuoi). Tep doi o muc LA (goi phat hanh nhan theo danh sach LOAI TRU
# nen no co the vao goi) => khong nhom nao nghi.
CAP_MOT_DA_BIET = frozenset((".agents/", ".claude/", ".githooks/", ".github/", "agents/", "changelog.d/", "docs/", "ops/", "rasoat/", "references/", "scripts/", "templates/",
                             ".editorconfig", ".gitattributes", ".gitignore", ".mcp.json", "AGENTS.md", "CHANGELOG.md", "CLAUDE.md", "CONTEXT.md", "README.md", "INSTALL.md",
                             "RELEASE_MANIFEST.json", "SKILL.md", "VERSION", "requirements.txt", "tl-setup.cmd", "tl-setup.ps1", "tra_luat_config.example.json"))
NHOM_NGHI = {
    "phan_loai": ("ops/ci_duong_nhanh", "ops/lease_publish", ".github/workflows/", ".claude/dev/packet_loop", ".claude/dev/ci_dang_ky_test.py",
                  "ops/kiem_ho_so_land", "ops/land_evidence_nguon", "ops/cong_cu_test.py", "ops/bash_nen.py", ".claude/dev/launcher.py", "ops/bien_dich_py311.py",
                  ".githooks/eol_policy.py", "docs/", "references/", "CHANGELOG.md", "SKILL.md", "CLAUDE.md", "CONTEXT.md", *ALLOWLIST_TIEN_TO),   # `t56` dat dau do vao cay ho so THAT va tim trich dan trong tai lieu
    "bien_nhan": ("ops/bien_nhan_v2", "docs/PROTOCOL_DA_PHIEN.md", "AGENTS.md", "ops/KE_HOACH_THI_CONG_DA_PROVIDER.md", ".claude/dev/launcher.py", "ops/reviews/",
                  "ops/land/pr933-wp929-provenance/"),
    "lease": ("ops/lease_publish", "ops/chay_lease_publish_test.sh", "ops/environment/", ".github/workflows/", ".claude/dev/launcher.py",
              ".claude/dev/launcher_test.py", ".claude/dev/packet_loop.py", "ops/bien_nhan_v2.py", "ops/bash_nen.py", "ops/NO_KY_THUAT.md", "AGENTS.md",
              "docs/PROTOCOL_DA_PHIEN.md", "ops/leases/", "ops/reviews/", "ops/prompts/", "ops/specs/", "ops/acceptance/wp1160-perf/"),
    "vong_doi_gate": (".claude/dev/gate_lifecycle",),
    "eol": _GOI + (".githooks/",),
    "phat_hanh": _GOI,
    "tl": _GOI + ("docs/", "rasoat/", "CLAUDE.md", ".claude/agents/", ".github/workflows/", ".claude/dev/launcher.py", ".claude/dev/packet_loop.py", "ops/bash_nen.py",
                  "ops/bien_nhan_v2.py", "ops/lease_publish"),
}
MA_CHAY_CA = (
    "import runpy, sys\nm = runpy.run_path(sys.argv[1])\n"
    "for ten in sys.argv[2:]:\n    m[ten]()\n    print('DAT', ten)\n")


def _ep_utf8():
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8", errors="backslashreplace")


def _duong_dan_sach(duong: str) -> bool:
    """Đường dẫn repo-relative dạng chuẩn: khác rỗng, không `/` đầu, không `\\`, không ký tự điều khiển
    (chặn giả dòng log), không thành phần rỗng / `.` / `..`. Dù git có sinh `..` trong cây hay không, bộ phân
    loại không dựa vào điều đó: khớp tiền tố trần cho `ops/land/../../scripts/tl.py` là fail-OPEN."""
    if not duong or duong.startswith("/") or "\\" in duong:
        return False
    if any(ord(c) < 32 or ord(c) == 127 for c in duong):
        return False
    return all(t not in ("", ".", "..") for t in duong.split("/"))


def khop_allowlist(duong: str) -> bool:
    return _duong_dan_sach(duong) and duong.startswith(ALLOWLIST_TIEN_TO)


def doc_diff(env=os.environ, chay=subprocess.run, kho=ROOT):
    """Tập đường dẫn đổi: HỢP của `base...head`, diff `goc -> cây merge-tree` và diff `goc -> github.sha`; hoặc None =
    KHÔNG ĐO ĐƯỢC (⇒ đầy đủ). Ba trạng thái: tập khác rỗng · tập rỗng · None. Không gọi git khi sự kiện không phải
    pull_request hoặc một trong ba SHA (goc, dau, merge ref) vắng/hỏng."""
    su_kien, goc, dau, hop = (env.get(k) or "" for k in (BIEN_SU_KIEN, BIEN_GOC, BIEN_DAU, BIEN_MERGE))
    if su_kien not in SU_KIEN_PHAN_LOAI:
        return None
    if su_kien != "pull_request" and kiem_cap_khong_pr(env, chay, kho) is not None:
        return None
    if not all(MAU_SHA.fullmatch(x) and x.strip("0") for x in (goc, dau)):
        return None
    # merge ref THAT (`github.sha`) la BAT BUOC: vang/hong thi KHONG DO DUOC, khong lui ve mo phong (cross-review luot 9).
    if not (MAU_SHA.fullmatch(hop) and hop.strip("0")):
        return None
    # Ba cham chi dung MOT merge-base. Lich su criss-cross (>1 merge-base) thi `base...head` co the GIAU thay doi
    # ma merge that mang vao base (reviewer luot 8: PR dao scripts/tl.py van ra duong_nhanh) => KHONG DO DUOC.
    try:
        mb = chay(["git", "merge-base", "--all", goc, dau], cwd=kho, capture_output=True)
    except Exception:
        return None
    ra_mb = getattr(mb, "stdout", None)
    if getattr(mb, "returncode", None) != 0 or not isinstance(ra_mb, (bytes, bytearray)) \
            or not re.fullmatch(rb"[0-9a-f]{40}\n", bytes(ra_mb)):
        return None
    try:
        r = chay(["git", "--attr-source=" + goc, "diff", "--name-only", "--no-renames", "-z", f"{goc}...{dau}"],
                 cwd=kho, capture_output=True)
    except Exception:
        return None
    if getattr(r, "returncode", None) != 0:
        return None
    ra = getattr(r, "stdout", None)
    if not isinstance(ra, (bytes, bytearray)):
        return None
    # `-z` kết thúc MỖI mục bằng NUL; đầu ra khác rỗng mà không kết thúc bằng NUL là bị cắt cụt giữa chừng.
    if ra and not bytes(ra).endswith(b"\0"):
        return None
    ba_cham = {x for x in bytes(ra).decode("utf-8", "surrogateescape").split("\0") if x}
    khi_merge = doc_diff_merge(goc, dau, chay, kho)
    if khi_merge is None:
        return None
    # merge-tree mo phong tu `goc`; commit GitHub THAT SU test (github.sha) co the dung tren dau nhanh dich
    # MOI hon — chua tu do tren GitHub, nen hop them diff goc -> merge ref that. Git khong doc duoc no =>
    # KHONG DO DUOC.
    khi_merge_that = doc_diff_cay(goc, hop, chay, kho)
    if khi_merge_that is None:
        return None
    return ba_cham | khi_merge | khi_merge_that


def doc_diff_merge(goc, dau, chay=subprocess.run, kho=ROOT):
    """Tập đường dẫn mà MERGE THẬT đổi so với `goc`, hoặc None = KHÔNG ĐO ĐƯỢC. Ba chấm chỉ đo phía head; merge còn
    đọc phía base (merge-base -> goc) và phép dò ĐỔI TÊN của nó mang sửa đổi của head sang đường dẫn khác: base đổi tên
    `ops/land/f.md` -> `scripts/f.py` (hoặc cả thư mục) mà PR sửa `ops/land/f.md` thì ba chấm chỉ thấy `ops/land/f.md`
    còn merge thật SỬA `scripts/f.py`. Merge xung đột (rc=1) cũng là None: PR xung đột thì workflow `pull_request` không
    chạy (theo tài liệu GitHub, chưa tự đo)."""
    try:
        # Thuoc tinh tu cay GOC: `-diff` cua PR tren tep CRLF lam merge-tree mat do doi ten thu muc => XUNG DOT thanh merge
        # sach (do 30-09-2026, t11e). Merge driver/conflict-marker-size/renormalize cung la thuoc tinh.
        mt = chay(["git", "--attr-source=" + goc, "merge-tree", "--write-tree", "--no-messages", goc, dau],
                  cwd=kho, capture_output=True)
    except Exception:
        return None
    ra_mt = getattr(mt, "stdout", None)
    if getattr(mt, "returncode", None) != 0 or not isinstance(ra_mt, (bytes, bytearray)) \
            or not re.fullmatch(rb"[0-9a-f]{40}\n", bytes(ra_mt)):
        return None
    return doc_diff_cay(goc, bytes(ra_mt).decode("ascii").strip(), chay, kho)


def doc_diff_cay(goc, cay, chay=subprocess.run, kho=ROOT):
    """Tập đường dẫn đổi `goc -> cay` (cây merge-tree, hoặc commit merge ref), `--no-renames`; None = KHÔNG ĐO ĐƯỢC."""
    try:
        dt = chay(["git", "--attr-source=" + goc, "diff", "--no-renames", "--name-only", "-z", goc, cay],
                  cwd=kho, capture_output=True)
    except Exception:
        return None
    ra_dt = getattr(dt, "stdout", None)
    if getattr(dt, "returncode", None) != 0 or not isinstance(ra_dt, (bytes, bytearray)):
        return None
    if ra_dt and not bytes(ra_dt).endswith(b"\0"):
        return None
    return {x for x in bytes(ra_dt).decode("utf-8", "surrogateescape").split("\0") if x}


def kiem_cap_khong_pr(env, chay=subprocess.run, kho=ROOT):
    """push / workflow_dispatch: cap (goc, dau) da chuan hoa phai hop le, hoac chuoi ly do = KHONG DO DUOC. Doi `dau` BANG
    merge ref (`github.sha`) va `goc` la TO TIEN cua `dau` (force push / lich su viet lai => khong do duoc). Kiem bang OID,
    khong bang ten ref."""
    goc, dau, hop = (env.get(k) or "" for k in (BIEN_GOC, BIEN_DAU, BIEN_MERGE))
    if not all(type(x) is str and MAU_SHA.fullmatch(x) and set(x) != {"0"} for x in (goc, dau, hop)):
        return "goc/dau/merge vang, sai mau SHA hoac toan so 0"
    if dau != hop:
        return "dau khac merge ref"
    try:
        r = chay(["git", "merge-base", "--is-ancestor", goc, dau], cwd=kho, capture_output=True)
    except Exception as e:
        return f"git merge-base --is-ancestor nem {type(e).__name__}"
    rc = getattr(r, "returncode", None)
    if rc == 1:
        return "goc KHONG phai to tien cua dau (force push / lich su viet lai)"
    if rc != 0:
        return f"git merge-base --is-ancestor rc={rc}"
    return None


def chuan_hoa_cap(env, chay=subprocess.run, kho=ROOT):
    """(env da chuan hoa, None) hoac (None, ly do DAY_DU). PR (wp1980): goc = cha thu nhat da kiem cua
    merge ref (`ngu_canh_merge`), khong dung duoc thi khong do duoc. push: goc = `github.event.before` (BIEN_GOC),
    dau = merge ref. workflow_dispatch: input `che_do` (vang/`tu_dong` => phan loai; `day_du` => day du; la => day du),
    goc = merge-base(origin/<nhanh mac dinh>, merge ref) — DUNG MOT merge-base, khong thi khong do duoc."""
    su_kien = env.get(BIEN_SU_KIEN) or ""
    if su_kien == "pull_request":
        goc_so, ly = ngu_canh_merge(env, chay, kho)
        if goc_so is None:
            return None, f"KHONG DO DUOC ngu canh merge ref cua PR ({ly}), DAY_DU"
        return {**env, BIEN_GOC: goc_so}, None
    if su_kien not in SU_KIEN_PHAN_LOAI:
        return None, f"su_kien={su_kien!r} khong thuoc {SU_KIEN_PHAN_LOAI}, luon DAY_DU"
    hop = env.get(BIEN_MERGE) or ""
    if su_kien == "push":
        return {**env, BIEN_DAU: hop}, None
    vao = env.get(BIEN_CHE_DO_VAO, "")
    if type(vao) is not str or vao not in ("", "tu_dong", "day_du"):
        return None, f"input che_do={vao!r} la (chi nhan tu_dong|day_du), DAY_DU"
    if vao == "day_du":
        return None, "input che_do=day_du (chu kho yeu cau chay du), DAY_DU"
    nhanh = env.get(BIEN_NHANH_MAC_DINH) or ""
    if not (type(nhanh) is str and MAU_TEN_NHANH.fullmatch(nhanh)):
        return None, f"KHONG DO DUOC nhanh mac dinh {nhanh!r}, DAY_DU"
    if not (type(hop) is str and MAU_SHA.fullmatch(hop) and set(hop) != {"0"}):
        return None, "KHONG DO DUOC merge ref cua dispatch, DAY_DU"
    try:
        mb = chay(["git", "merge-base", "--all", "refs/remotes/origin/" + nhanh, hop], cwd=kho, capture_output=True)
    except Exception as e:
        return None, f"KHONG DO DUOC merge-base dispatch (nem {type(e).__name__}), DAY_DU"
    ra = getattr(mb, "stdout", None)
    if getattr(mb, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)) \
            or not re.fullmatch(rb"[0-9a-f]{40}\n", bytes(ra)):
        return None, "KHONG DO DUOC merge-base dispatch (rc khac 0, khong co hoac nhieu merge-base), DAY_DU"
    return {**env, BIEN_GOC: bytes(ra).decode("ascii").strip(), BIEN_DAU: hop}, None


def doc_raw_ba_cap(env, chay=subprocess.run, kho=ROOT):
    """{duong dan: [(mode cu, mode moi, trang thai), ...]} tren DUNG ba cap cua bo phan loai, hoac chuoi loi."""
    goc, dau, hop = (env.get(k) or "" for k in (BIEN_GOC, BIEN_DAU, BIEN_MERGE))
    try:
        kq_cay_raw = chay(["git", "--attr-source=" + goc, "merge-tree", "--write-tree", "--no-messages", goc, dau],
                     cwd=kho, capture_output=True)
    except Exception as e:
        return f"KHONG DO DUOC: merge-tree (raw) nem {type(e).__name__}"
    dong_cay = getattr(kq_cay_raw, "stdout", None)
    if getattr(kq_cay_raw, "returncode", None) != 0 or not isinstance(dong_cay, (bytes, bytearray)) \
            or not re.fullmatch(rb"(?:[0-9a-f]{40}|[0-9a-f]{64})\n", bytes(dong_cay)):
        return f"KHONG DO DUOC: merge-tree (raw) rc={getattr(kq_cay_raw, 'returncode', None)}"
    cay_raw = bytes(dong_cay)[:-1].decode("ascii")
    kq = {}
    for cap in ((f"{goc}...{dau}",), (goc, cay_raw), (goc, hop)):
        ban_ghi = _doc_raw(goc, cap, chay, kho)
        if isinstance(ban_ghi, str):
            return ban_ghi
        for duong, (moi, tt, cu) in ban_ghi.items():
            kq.setdefault(duong, []).append((cu, moi, tt))
    return kq


def ly_do_ve_day_du(doi, raw):
    """Danh sach ly do dua mot diff TOAN allowlist ve DAY_DU (dac ta CI-LAN-LUU-TRU, muc luat bo phan loai); rong = khong co."""
    ly = []
    for duong in sorted(doi):
        tp = duong.split("/")
        if len(tp) == 3 and tp[2].lower().endswith(DUOI_MA_CAP_NONG):
            ly.append(f"ma cap nong {duong!r}")
    for duong, cac in sorted(raw.items()):
        for cu, moi, tt in cac:
            if moi in MODE_MOI_VE_DAY_DU:
                ly.append(f"{MODE_MOI_VE_DAY_DU[moi]} (mode {moi}) {duong!r}")
            elif cu != "000000" and moi != "000000" and cu != moi:
                ly.append(f"doi mode {cu}->{moi} {duong!r}")
            if duong.startswith("ops/specs/") and tt in ("M", "D", "T"):
                ly.append(f"sua/xoa dac ta da co ({tt}) {duong!r}")
    return sorted(set(ly))


# wp1113 (dau do DO6) — doc-claims-check coi tep DA XOA trong lich su la PATH_DELETED (advisory, rc=0), nen xoa mot tep ho so
# ma tai lieu con trich thi KHONG buoc nao bat, tren CA HAI duong. Dua no ve DAY_DU chi ne loi (cross-review offline F2), nen
# diff van o duong nhanh va `kiem-re` DO. Xoa ho so khong bi trich van DAT (luat cua dac ta).
TAI_LIEU_TRICH = ("docs", "references", "CHANGELOG.md", "SKILL.md", "CLAUDE.md", "CONTEXT.md")


def xoa_bi_trich(env, raw, chay=subprocess.run, kho=ROOT):
    """Ly do (chuoi) neu mot tep bi XOA ma tai lieu tren cay MERGE (cay CI kiem; PR chua cap nhat tu nhanh dich van thay trich
    dan moi cua nhanh dich — connector P2 #1128) con trich; '' neu khong; chuoi `KHONG DO DUOC` khi git grep loi."""
    xoa = sorted(d for d, cac in raw.items() if any(tt == "D" for _, _, tt in cac))
    if not xoa:
        return ""
    hop = env.get(BIEN_MERGE) or ""
    lenh = ["git", "grep", "-F", "-l", "-z"] + [x for d in xoa for x in ("-e", d)] + [hop, "--", *TAI_LIEU_TRICH]
    try:
        r = chay(lenh, cwd=kho, capture_output=True)
    except Exception as e:
        return f"KHONG DO DUOC: git grep trich dan nem {type(e).__name__}"
    if getattr(r, "returncode", None) == 1:
        return ""
    ra = getattr(r, "stdout", None)
    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)) or not ra:
        return f"KHONG DO DUOC: git grep trich dan rc={getattr(r, 'returncode', None)}"
    tl = sorted({x.decode("utf-8", "replace").split(":", 1)[-1] for x in bytes(ra).split(b"\0") if x})
    return f"xoa tep tai lieu con trich {xoa[:TOI_DA_TEN_IN]} (trich o {tl[:TOI_DA_TEN_IN]})"


def phan_loai_day_du(env, chay=subprocess.run, kho=ROOT):
    """(doi, che_do, ly_do) tren env DA chuan hoa (chuan_hoa_cap). Dung chung cho `chuan-bi` va `kiem-re`."""
    su_kien = env.get(BIEN_SU_KIEN) or ""
    doi = doc_diff(env, chay, kho)
    if doi is not None and not doi and su_kien != "pull_request":
        return doi, DAY_DU, f"DUONG_NHANH: diff RONG tren su_kien={su_kien} - coi la yeu cau chay du, DAY_DU"
    che_do, ly_do = phan_loai_tu_diff(doi)
    if che_do != DUONG_NHANH or not doi:
        return doi, che_do, ly_do
    raw = doc_raw_ba_cap(env, chay, kho)
    if isinstance(raw, str):
        return doi, DAY_DU, f"DUONG_NHANH: {raw} - fail-close ve DAY_DU"
    ly = ly_do_ve_day_du(doi, raw)
    if ly:
        them = f" (+{len(ly) - TOI_DA_TEN_IN} ly do nua)" if len(ly) > TOI_DA_TEN_IN else ""
        return doi, DAY_DU, "DUONG_NHANH: DAY_DU vi " + "; ".join(ly[:TOI_DA_TEN_IN]) + them
    return doi, che_do, ly_do


def phan_loai_tu_diff(doi):
    if doi is None:
        return DAY_DU, "DUONG_NHANH: KHONG DO DUOC diff (thieu SHA hop le, git loi hoac dau ra cut) - fail-close ve DAY_DU"
    if not doi:
        return DUONG_NHANH, "DUONG_NHANH: diff RONG (khong tep nao doi) - coi la khop allowlist rong (Q3), dung duong nhanh"
    ngoai = sorted(x for x in doi if not khop_allowlist(x))
    if ngoai:
        ten = ", ".join(repr(x) for x in ngoai[:TOI_DA_TEN_IN])
        them = f" (+{len(ngoai) - TOI_DA_TEN_IN} tep nua)" if len(ngoai) > TOI_DA_TEN_IN else ""
        return DAY_DU, f"DUONG_NHANH: DAY_DU vi diff co {len(ngoai)} tep ngoai allowlist: {ten}{them}"
    return DUONG_NHANH, (f"DUONG_NHANH: toan bo {len(doi)} tep doi khop allowlist "
                         "ops/{land,leases,reviews,specs}/** - dung duong nhanh")


def phan_loai_packet_loop(su_kien, doi):
    """(`chay` | `bo_qua`, ly do). push (chi nhanh mac dinh) => chay, MOI diff ke ca rong. pull_request: bo_qua CHI KHI do duoc diff
    khac rong, moi duong dan sach va khong duong dan nao khop `PHU_THUOC_PACKET_LOOP`. Con lai => chay (fail-closed).
    wp1353 (#1353, chu kho chon "sua M2" 17-11-2026) go M2 cua wp1343 (push => bo_qua): job gom hau merge in `KHONG DO`, nen moc
    gate_output (ho so land) cua moi merge commit thieu dau hieu duong. Nhanh push dung RIENG de log noi ro ly do, khong lan vao fail-closed."""
    if su_kien == "push":
        return PL_CHAY, "PACKET_LOOP: chay vi push nhanh mac dinh: chay bo ca packet-loop hau merge"
    if su_kien != "pull_request" or not doi or not all(type(x) is str and _duong_dan_sach(x) for x in doi):
        return PL_CHAY, f"PACKET_LOOP: chay (su_kien={su_kien!r}, diff rong / KHONG DO DUOC / duong dan la => fail-closed)"
    cham = sorted(x for x in doi if x.startswith(PHU_THUOC_PACKET_LOOP))
    if cham:
        return PL_CHAY, f"PACKET_LOOP: chay vi diff cham {len(cham)} tep phu thuoc cua bo ca: " + ", ".join(map(repr, cham[:TOI_DA_TEN_IN]))
    return PL_BO_QUA, f"PACKET_LOOP: bo_qua vi {len(doi)} tep doi khong cham tap phu thuoc cua bo ca"


def phan_loai_launcher(su_kien, doi, nhanh_dich=None, mac_dinh=None):
    """(`chay` | `bo_qua`, ly do) cho buoc `launcher_test` cuoi job `gate`. push => bo_qua. pull_request VAO NHANH MAC DINH: bo_qua
    CHI KHI do duoc diff khac rong, moi duong dan sach va khong tep nao thuoc `PHU_THUOC_LAUNCHER`. Con lai => chay (fail-closed), ke ca dispatch va
    PR vao nhanh khac: K2 cua `kiem-merge` lay run moi nhat tren head, khong loc su kien hay PR, nen run nao KHONG do cay merge voi nhanh mac dinh
    thi khong duoc nghi, keo no thay run do cua PR vao nhanh mac dinh."""
    if su_kien == "push":
        return PL_BO_QUA, "LAUNCHER: bo_qua vi push: launcher-windows.yml do launcher sau merge"
    if su_kien != "pull_request" or not mac_dinh or nhanh_dich != mac_dinh:
        return PL_CHAY, f"LAUNCHER: chay vi run khong do cay merge voi nhanh mac dinh (su_kien={su_kien!r}, nhanh_dich={nhanh_dich!r})"
    if not doi or not all(type(x) is str and _duong_dan_sach(x) for x in doi):
        return PL_CHAY, "LAUNCHER: chay (diff rong / KHONG DO DUOC / duong dan la => fail-closed)"
    cham = sorted(x for x in doi if x in PHU_THUOC_LAUNCHER)
    if cham:
        return PL_CHAY, "LAUNCHER: chay vi diff cham " + ", ".join(map(repr, cham))
    return PL_BO_QUA, f"LAUNCHER: bo_qua vi {len(doi)} tep doi khong cham launcher"


def phan_loai_nghi(su_kien, doi, nhanh_dich=None, mac_dinh=None):
    """(gia tri output `nghi`, ly do). Gia tri = `,the,the,` cac nhom cua `NHOM_NGHI` ma khong tep doi nao dung vao, hoac rong. Rong (chay HET) khi: khong
    phai pull_request VAO NHANH MAC DINH (cung ly do voi `phan_loai_launcher`), diff rong / khong do duoc / co duong dan la, cham `NGHI_CHUNG`, hoac cham
    mot muc cap mot chua biet."""
    if su_kien != "pull_request" or not (mac_dinh and nhanh_dich == mac_dinh):
        return "", f"NGHI: khong nhom nao vi khong phai PR vao nhanh mac dinh (su_kien={su_kien!r}, nhanh_dich={nhanh_dich!r})"
    if not doi or not all(type(x) is str and _duong_dan_sach(x) for x in doi):
        return "", "NGHI: khong nhom nao (diff rong / KHONG DO DUOC / duong dan la => fail-closed)"
    chung = sorted(x for x in doi if x.startswith(NGHI_CHUNG) or x.rsplit("/", 1)[-1] in TEP_LUAT_GIT or x[:x.find("/") + 1] + x * ("/" not in x) not in CAP_MOT_DA_BIET)
    if chung:
        return "", f"NGHI: khong nhom nao vi diff cham {chung[0]!r}"
    cham = {k: min((x for x in doi if x.startswith(p)), default=None) for k, p in NHOM_NGHI.items()}
    nghi = [k for k, x in cham.items() if x is None]
    ly_do = f"NGHI: {len(nghi)}/{len(cham)} nhom nghi vi {len(doi)} tep doi khong cham: {' '.join(nghi) or '-'}"
    return f",{','.join(nghi)}," if nghi else "", ly_do + "".join(f"; {k} chay vi {x!r}" for k, x in cham.items() if x is not None)


def phan_loai(env=os.environ, chay=subprocess.run, kho=ROOT, tra_env=False, ra_doi=None):
    """(che_do, ly_do) — hoac (che_do, ly_do, env chuan hoa | None) khi `tra_env`. Su kien ngoai SU_KIEN_PHAN_LOAI, hay
    dispatch voi input `day_du`/la ⇒ `day_du` ma KHONG goi git."""
    env2, ly = chuan_hoa_cap(env, chay, kho)
    if env2 is None:
        kq = (DAY_DU, "DUONG_NHANH: khong phan loai - " + ly)
    else:
        _doi, che_do, ly_do = phan_loai_day_du(env2, chay, kho)
        kq = (che_do, ly_do)
        if ra_doi is not None:
            ra_doi.append(_doi)
    return (*kq, env2) if tra_env else kq


# wp1448 (QUAN-SAT-G5): HAI DONG BONG, chi de QUAN SAT. Khong job nao doc chung: chung chi ra stdout cua buoc phan loai,
# KHONG BAO GIO vao `GITHUB_OUTPUT` (ca `t110` do tung byte), va moi loi trong ma bong chi thanh `khong_do_duoc` kem ly do
# (ca `t117`). Dinh nghia cua bao dong va cua ngu canh so sanh moi o dac ta `ops/specs/wp1448-r2/SPEC.md`.
BONG_CHAY, BONG_BO_QUA, BONG_KDD = "chay", "bo_qua", "khong_do_duoc"
BONG_DO_DUOC = "do_duoc"
# review F3: phan loai DANG CHAY co DO DUOC khong (khong phai fail-close). Danh sach CHO PHEP cac tien to ly do ma CHINH bo phan loai
# viet khi da do xong (`phan_loai_tu_diff`, `phan_loai_day_du`); moi ly do khac — `KHONG DO DUOC`, `LOI NOI BO`, `khong phan loai` —
# la khong do duoc. Ten tep chi xuat hien SAU cac tien to nay, nen tien to khong bi noi dung diff gia mao.
LY_DO_CU_DO_DUOC = ("DUONG_NHANH: DAY_DU vi ", "DUONG_NHANH: toan bo ", "DUONG_NHANH: diff RONG (khong tep nao doi)")
# Phat hien DO DUOC cua `kiem_diff_check`: git tra rc=2 khi thay loi khoang trang / dau xung dot (do 20-11-2026: loi khoang trang
# rc=2, dau xung dot rc=2, revision hong rc=128, sach rc=0). Moi rc khac la git LOI, khong phai phat hien.
DAU_PHAT_HIEN_DIFF_CHECK = "git diff --check rc=2:"
BIEN_RUN, BIEN_ATTEMPT = "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT"
HAN_BONG_GIAY, HAN_BONG_MOT_LENH = 90, 30
# BAO DONG BAO THU cua bo ca cong cu (`ops/cong_cu_test.py`), tung THANH PHAN mot the rieng de dot bien bo mot thanh phan lo ra.
BAO_DONG_OPS, BAO_DONG_CLAUDE_DEV, BAO_DONG_GITHUB = "ops/", ".claude/dev/", ".github/"
BAO_DONG_SCRIPTS = ("scripts", ".py")                       # `scripts/*.py`, muc TEN: mot cap, moi muc cua diff
BAO_DONG_CAU_HINH_DUOI, BAO_DONG_CAU_HINH_TEN = (".toml", ".cfg"), (".gitattributes", ".gitignore")
BAO_DONG_CAU_HINH_REQ = ("requirements", ".txt")
# Ra tinh cac loi goi `git` ma bo ca cong cu chay tren CAY THAT (ca `t116` quet lai va doi khop): `rev-parse HEAD` chi lay danh
# tinh; `ls-files --cached -s -z` (`ops/bash_nen.py`) liet ke INDEX va bo quet doc NOI DUNG moi muc co duoi duoi day, o MOI
# thu muc. Nen moi duong dan mang duoi ay thuoc bao dong, ke ca duoi bon tien to ho so.
GIT_CONG_CU_DA_RA = {"ops/cong_cu_test.py": ("add", "checkout", "config", "hash-object", "ls-files", "rev-parse", "update-index"),
                     "ops/bash_nen.py": ("ls-files",)}
BAO_DONG_DUOI_GIT_QUET = (".py", ".pyw")
# DAU VAN TAY bao thu: ten va noi dung (OID blob) cua moi tep duoi cac thu muc chua bo doc thuc thi cua bo ca; `scripts/` chi TEN.
VAN_TAY_NOI_DUNG, VAN_TAY_TEN = ("ops/", ".claude/dev/", ".claude/hooks/"), ("scripts/",)
TEP_BAO_DONG = "ops/specs/wp1448-r2/do/BAO_DONG.json"       # van tay DO LUC DUNG bao dong; nam duoi tien to ho so nen khong tu bam chinh no
MAU_DONG_CHA = re.compile(rb"([0-9a-f]{40})((?: [0-9a-f]{40})*)\n")
MAU_MUC_CAY = re.compile(r"([0-7]{6}) (blob|commit) ([0-9a-f]{40})\t(.+)", re.S)
MAU_SO = re.compile(r"[0-9]{1,20}")


class HetHanBong(Exception):
    """Ma bong da dung het ngan sach thoi gian cua no; chi ma bong nem va bat."""


def thanh_phan_bao_dong(duong):
    """The cua thanh phan bao dong bao thu ma `duong` thuoc, hoac chuoi rong (ngoai bao dong). Ham THUAN."""
    if duong.startswith(BAO_DONG_OPS) and not duong.startswith(ALLOWLIST_TIEN_TO):
        return "ops"
    if duong.startswith(BAO_DONG_CLAUDE_DEV):
        return "claude_dev"
    tp = duong.split("/")
    if len(tp) == 2 and tp[0] == BAO_DONG_SCRIPTS[0] and tp[1].endswith(BAO_DONG_SCRIPTS[1]):
        return "scripts_ten"
    if duong.startswith(BAO_DONG_GITHUB):
        return "github"
    if len(tp) == 1 and (duong.endswith(BAO_DONG_CAU_HINH_DUOI) or duong in BAO_DONG_CAU_HINH_TEN
                         or (duong.startswith(BAO_DONG_CAU_HINH_REQ[0]) and duong.endswith(BAO_DONG_CAU_HINH_REQ[1]))):
        return "cau_hinh_goc"
    if duong.casefold().endswith(BAO_DONG_DUOI_GIT_QUET):
        return "git_quet_py"
    return ""


def _oid(x):
    return x if type(x) is str and x.strip("0") and MAU_SHA.fullmatch(x) else None


def _chay_co_han(chay, han=None, dong_ho=None):
    """Boc `chay` cho ma bong: moi lenh co han rieng, ca khoi co han chung; het han => `HetHanBong`."""
    import time
    dong_ho = dong_ho or time.monotonic
    het = dong_ho() + (HAN_BONG_GIAY if han is None else han)

    def chay_bong(argv, **kw):
        con = het - dong_ho()
        if con <= 0:
            raise HetHanBong("het ngan sach thoi gian cua ma bong")
        return chay(argv, timeout=min(con, HAN_BONG_MOT_LENH), **kw)
    return chay_bong


def ngu_canh_merge(env, chay=subprocess.run, kho=ROOT):
    """(goc_so, None) khi merge ref co DUNG hai cha, cha hai = `dau` va goc su kien la to tien cua cha mot; con lai (None, ly do).
    `goc_so` = cha THU NHAT cua merge ref. Sai mot dieu kien hay git loi => khong dung duoc ngu canh moi."""
    goc, dau, hop = (_oid(env.get(k)) for k in (BIEN_GOC, BIEN_DAU, BIEN_MERGE))
    if not (goc and dau and hop):
        return None, "thieu_hoac_hong_oid"
    try:
        r = chay(["git", "rev-list", "--parents", "-n", "1", hop], cwd=kho, capture_output=True)
    except Exception as e:
        return None, f"rev_list_nem_{type(e).__name__}"
    ra_cha = getattr(r, "stdout", None)
    if not isinstance(ra_cha, (bytes, bytearray)) or getattr(r, "returncode", None) != 0:
        return None, f"rev_list_rc_{getattr(r, 'returncode', None)}"
    k = MAU_DONG_CHA.fullmatch(bytes(ra_cha))
    if not k or k.group(1).decode("ascii") != hop:
        return None, "rev_list_dau_ra_la"
    cha = k.group(2).decode("ascii").split()
    if len(cha) != 2:
        return None, f"so_cha_{len(cha)}"
    if cha[1] != dau:
        return None, "cha_hai_khac_dau"
    try:
        t = chay(["git", "merge-base", "--is-ancestor", goc, cha[0]], cwd=kho, capture_output=True)
    except Exception as e:
        return None, f"is_ancestor_nem_{type(e).__name__}"
    rc = getattr(t, "returncode", None)
    if rc == 1:
        return None, "goc_su_kien_khong_la_to_tien_cha_mot"
    if rc != 0:
        return None, f"is_ancestor_rc_{rc}"
    return cha[0], None


def van_tay_bao_dong(cay, chay=subprocess.run, kho=ROOT):
    """(sha256 hex, None) cua dau van tay bao thu tren cay git `cay`, hoac (None, ly do). Mot dong moi tep: `mode oid duong` duoi
    `VAN_TAY_NOI_DUNG` (tru bon tien to ho so), `ten duong` duoi `VAN_TAY_TEN`; sap xep roi bam."""
    import hashlib
    try:
        r = chay(["git", "ls-tree", "-r", "-z", "--full-tree", cay, "--", *(x.rstrip("/") for x in VAN_TAY_NOI_DUNG + VAN_TAY_TEN)],
                 cwd=kho, capture_output=True)
    except Exception as e:
        return None, f"ls_tree_nem_{type(e).__name__}"
    ra = getattr(r, "stdout", None)
    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)) or not ra or not bytes(ra).endswith(b"\0"):
        return None, f"ls_tree_rc_{getattr(r, 'returncode', None)}_hoac_dau_ra_rong_cut"
    dong = []
    for muc in bytes(ra).decode("utf-8", "surrogateescape").rstrip("\0").split("\0"):
        k = MAU_MUC_CAY.fullmatch(muc)
        if not k:
            return None, "ls_tree_ban_ghi_la"
        mode, _loai, oid, duong = k.groups()
        if duong.startswith(VAN_TAY_TEN):
            dong.append("ten " + duong)
        elif duong.startswith(VAN_TAY_NOI_DUNG) and not duong.startswith(ALLOWLIST_TIEN_TO):
            dong.append(f"{mode} {oid} {duong}")
    if not dong:
        return None, "khong_tep_nao_duoi_cac_thu_muc_bo_doc"
    return hashlib.sha256(("\n".join(sorted(dong)) + "\n").encode("utf-8", "surrogateescape")).hexdigest(), None


def doc_van_tay_da_dung(kho=ROOT):
    """(sha256 hex da ghi luc dung bao dong, None) tu `TEP_BAO_DONG` tren cay dang chay, hoac (None, ly do)."""
    import json
    try:
        d = json.loads((Path(kho) / TEP_BAO_DONG).read_text(encoding="utf-8"))
        vt = d["van_tay"]
    except Exception as e:
        return None, f"tep_bao_dong_{type(e).__name__}"
    if type(vt) is not str or not re.fullmatch(r"[0-9a-f]{64}", vt):
        return None, "tep_bao_dong_van_tay_la"
    return vt, None


def bong_cong_cu(su_kien, che_do, doi, env2, chay=subprocess.run, kho=ROOT, cu_do=BONG_DO_DUOC):
    """(quyet dinh, ly do, quyet dinh THEO DUONG DAN, trang thai van tay) cua output `cong_cu` DU KIEN. `bo_qua` (bo MOI) chi khi
    MOI dieu kien cua dac ta dat; push va moi truong hop do duoc khac => `chay`; khong do duoc => `khong_do_duoc`. Khong bao gio
    `bo_qua` theo mac dinh. `cu_do`: phan loai dang chay `day_du` ma la FAIL-CLOSE (do loi) thi khong phai `day_du` do duoc."""
    if su_kien == "push":
        return BONG_CHAY, "push", BONG_CHAY, "-"
    if su_kien != "pull_request":
        return BONG_CHAY, "su_kien_khong_phai_pull_request", BONG_CHAY, "-"
    if che_do != DAY_DU:
        return BONG_CHAY, "che_do_dang_chay_khong_phai_day_du", BONG_CHAY, "-"
    if cu_do != BONG_DO_DUOC:
        return BONG_KDD, "che_do_dang_chay_la_fail_close", BONG_KDD, "-"
    if doi is None:
        return BONG_KDD, "diff_khong_do_duoc", BONG_KDD, "-"
    if not doi:
        return BONG_CHAY, "diff_rong", BONG_CHAY, "-"
    goc_so, ly = ngu_canh_merge(env2 or {}, chay, kho)
    if goc_so is None:
        return BONG_KDD, "ngu_canh_merge:" + ly, BONG_KDD, "-"
    dong_gop = doc_diff_cay(goc_so, env2.get(BIEN_MERGE), chay, kho)
    if dong_gop is None:
        return BONG_KDD, "dong_gop_merge_khong_do_duoc", BONG_KDD, "-"
    tat_ca = set(doi) | dong_gop
    if not all(type(x) is str and _duong_dan_sach(x) for x in tat_ca):
        return BONG_CHAY, "duong_dan_la", BONG_CHAY, "-"
    if not any(not khop_allowlist(x) for x in dong_gop):
        return BONG_CHAY, "dong_gop_merge_chi_ho_so", BONG_CHAY, "-"
    cham = {}
    for x in tat_ca:
        the = thanh_phan_bao_dong(x)
        if the:
            cham[the] = cham.get(the, 0) + 1
    if cham:
        return BONG_CHAY, "cham_bao_dong:" + "+".join(f"{t}={n}" for t, n in sorted(cham.items())), BONG_CHAY, "-"
    da_dung, ly_d = doc_van_tay_da_dung(kho)
    if da_dung is None:
        return BONG_KDD, "van_tay:" + ly_d, BONG_BO_QUA, BONG_KDD
    hien, ly_h = van_tay_bao_dong(env2.get(BIEN_MERGE), chay, kho)
    if hien is None:
        return BONG_KDD, "van_tay:" + ly_h, BONG_BO_QUA, BONG_KDD
    if hien != da_dung:
        return BONG_CHAY, "van_tay_lech", BONG_BO_QUA, "lech"
    return BONG_BO_QUA, "ngoai_bao_dong", BONG_BO_QUA, "khop"


def phan_loai_bong(env, chay=subprocess.run, kho=ROOT):
    """(doi, moi, ly do khong do duoc | None) — CUNG cac buoc cua `phan_loai_day_du` (`doc_diff` -> `phan_loai_tu_diff` ->
    `doc_raw_ba_cap` -> `ly_do_ve_day_du`) tren env da chuan hoa cua su kien `pull_request`, nhung GIU trang thai khong do duoc thay
    vi fail-close ve `day_du` (review F3): bo phan loai that PHAI fail-close, con bong phai biet no KHONG do duoc. `t118` doi khop
    voi `phan_loai_day_du` tren moi dau vao do duoc."""
    doi = doc_diff(env, chay, kho)
    if doi is None:
        return None, BONG_KDD, "diff_ngu_canh_moi_khong_do_duoc"
    che_do, _ly = phan_loai_tu_diff(doi)
    if che_do != DUONG_NHANH or not doi:
        return doi, che_do, None
    raw = doc_raw_ba_cap(env, chay, kho)
    if isinstance(raw, str):
        return doi, BONG_KDD, "raw_ngu_canh_moi_khong_do_duoc"
    return doi, (DAY_DU if ly_do_ve_day_du(doi, raw) else DUONG_NHANH), None


def kiem_bong(loi, dau_phat_hien=None):
    """`dat` | `do` | `khong_do_duoc` cua MOT phep kiem tren ngu canh moi. Rong => dat. Moi dong la PHAT HIEN do duoc (khong mo dau
    `KHONG DO DUOC`; khi `dau_phat_hien` co mat thi phai mo dau bang dung dau ay — danh sach CHO PHEP) => do. Con lai => khong do duoc."""
    if not loi:
        return "dat"
    if any(x.startswith("KHONG DO DUOC") for x in loi):
        return BONG_KDD
    if dau_phat_hien is not None and not all(x.startswith(dau_phat_hien) for x in loi):
        return BONG_KDD
    return "do"


def bong_phan_loai(su_kien, che_do, env2, chay=subprocess.run, kho=ROOT):
    """(cu, moi, goc_so | None, ly do, kiem) — `cu` la chinh `che_do` nguoi goi dua vao (wp1980: `dong_bong` dua ket qua LUAT CU cho
    PR); `moi` la CUNG bo phan loai (diff, raw, mode) tren ngu canh so sanh moi (goc = cha thu nhat cua merge ref), cong ba phep
    kiem mode / diff-check / nhi phan khi `moi` ra duong nhanh. Ngu canh khong dung duoc, hay MOT lan doc nao (diff, raw, mode, noi dung) khong do duoc => `moi` = `khong_do_duoc`
    kem ly do — khong bao gio thanh mot phan loai do duoc (review F3)."""
    if su_kien != "pull_request":
        return che_do, BONG_KDD, None, "su_kien_khong_phai_pull_request", "-"
    goc_so, ly = ngu_canh_merge(env2 or {}, chay, kho)
    if goc_so is None:
        return che_do, BONG_KDD, None, "ngu_canh_merge:" + ly, "-"
    env_moi = {**env2, BIEN_GOC: goc_so}
    doi_m, moi, ly_kdd = phan_loai_bong(env_moi, chay, kho)
    if moi == BONG_KDD:
        return che_do, BONG_KDD, goc_so, ly_kdd, "-"
    kiem = "-"
    if moi == DUONG_NHANH and doi_m:
        kiem = "dat"
        for ten, phep, dau in (("kiem_mode", lambda: kiem_mode_git(env_moi, chay, kho, doi_m), None),
                               ("kiem_diff_check", lambda: kiem_diff_check(env_moi, chay, kho), DAU_PHAT_HIEN_DIFF_CHECK),
                               ("kiem_nhi_phan", lambda: kiem_nhi_phan(env_moi, chay, kho), None)):
            kq = kiem_bong(phep(), dau)
            if kq == BONG_KDD:
                return che_do, BONG_KDD, goc_so, ten + "_khong_do_duoc", BONG_KDD
            if kq == "do":
                kiem = "do"
    return che_do, moi, goc_so, "-", kiem


def _luat_cu(env, che_do, cu_do, chay, kho):
    """(cu, cu_do) theo LUAT CU cua `pull_request`: goc = base.sha cua su kien. Su kien khac: giu phan loai dang chay."""
    if env.get(BIEN_SU_KIEN) != "pull_request":
        return che_do, cu_do
    _doi, cu, _ly = phan_loai_bong(env, chay, kho)
    return (DAY_DU, BONG_KDD) if cu == BONG_KDD else (cu, cu_do)


def dong_bong(env, che_do, env2, doi, chay=subprocess.run, kho=ROOT, ly_do=None):
    """Hai dong bong (danh sach chuoi). Moi loi cua TUNG dong thanh `khong_do_duoc` kem ten lop loi; khong nem ra ngoai. `ly_do`: ly
    do cua phan loai DANG CHAY — chi tien to trong `LY_DO_CU_DO_DUOC` moi la phan loai do duoc (`cu_do`); vang => khong do duoc."""
    run = att = goc_su_kien = su_kien_in = "-"
    o = dict.fromkeys(("goc", "dau", "hop"), "-")

    def hai_dong(qd, ly, theo_duong, vt, cu, cu_do, moi, goc_so, ly_pl, kiem):
        return [f"BONG_CONG_CU: {qd} ly_do={ly} run={run}/{att} head={o['dau']} duong_dan={theo_duong} van_tay={vt} su_kien={su_kien_in} che_do={che_do}",
                f"BONG_PHAN_LOAI: cu={cu} moi={moi} goc_su_kien={goc_su_kien} goc_so={goc_so or '-'} dau={o['dau']} hop={o['hop']} "
                f"ly_do={ly_pl} cu_do={cu_do} kiem_moi={kiem} run={run}/{att} su_kien={su_kien_in}"]
    try:
        cu_do = BONG_DO_DUOC if che_do in (DAY_DU, DUONG_NHANH) and type(ly_do) is str and ly_do.startswith(LY_DO_CU_DO_DUOC) else BONG_KDD
        su_kien = env.get(BIEN_SU_KIEN) or ""
        su_kien_in = su_kien if su_kien in SU_KIEN_PHAN_LOAI else "khac"
        run, att = (x if type(x) is str and MAU_SO.fullmatch(x) else "-" for x in (env.get(BIEN_RUN), env.get(BIEN_ATTEMPT)))
        o = {k: _oid((env2 or env).get(b)) or "-" for k, b in (("goc", BIEN_GOC), ("dau", BIEN_DAU), ("hop", BIEN_MERGE))}
        goc_su_kien = _oid(env.get(BIEN_GOC)) or "-"
        chay_bong = _chay_co_han(chay)
    except Exception as e:   # danh tinh luot da doc duoc van in; `cu` cua PR khong muon phan loai dang chay (wp1980)
        ly = f"loi_noi_bo:{type(e).__name__}"
        return hai_dong(BONG_KDD, ly, BONG_KDD, "-", DAY_DU if env.get(BIEN_SU_KIEN) == "pull_request" else che_do, BONG_KDD, BONG_KDD, None, ly, "-")
    # wp1980: CHOT luat cu truoc. Ba khoi duoi dung CHUNG mot han: khoi sau het han hay nem khong duoc doi `cu`, `cu_do_ra`
    try:
        cu, cu_do_ra = _luat_cu(env, che_do, cu_do, chay_bong, kho)
    except Exception:
        cu, cu_do_ra = DAY_DU, BONG_KDD
    try:
        qd, ly, theo_duong, vt = bong_cong_cu(su_kien, che_do, doi, env2, chay_bong, kho, cu_do)
    except Exception as e:
        qd, ly, theo_duong, vt = BONG_KDD, f"loi_noi_bo:{type(e).__name__}", BONG_KDD, "-"
    try:
        _cu, moi, goc_so, ly_pl, kiem = bong_phan_loai(su_kien, cu, env if su_kien == "pull_request" else env2, chay_bong, kho)
    except Exception as e:
        moi, goc_so, ly_pl, kiem = BONG_KDD, None, f"loi_noi_bo:{type(e).__name__}", "-"
    return hai_dong(qd, ly, theo_duong, vt, cu, cu_do_ra, moi, goc_so, ly_pl, kiem)


def in_bong(env, che_do, env2, doi, chay, kho, ra, ly_do=None):
    """In hai dong bong ra `ra`. KHONG tra gi, KHONG nem: ma thoat va output that cua `main` khong phu thuoc ham nay."""
    try:
        for dong in dong_bong(env, che_do, env2, doi, chay, kho, ly_do):
            print(dong, file=ra)
    except Exception as e:
        try:
            print(f"BONG_CONG_CU: {BONG_KDD} ly_do=loi_in:{type(e).__name__} run=-/- head=-", file=ra)
        except Exception:
            pass


def lenh_van_tay(argv, chay=subprocess.run, kho=ROOT, ra=None) -> int:
    """`van-tay [<commit>]`: in dau van tay bao thu cua `<commit>` (mac dinh HEAD) — de DUNG LAI bao dong (`TEP_BAO_DONG`)."""
    ra = ra if ra is not None else sys.stdout
    vt, ly = van_tay_bao_dong(argv[0] if argv else "HEAD", chay, kho)
    if vt is None:
        print(f"BAO_DONG: KHONG DO DUOC van tay ({ly})", file=sys.stderr)
        return 1
    print(f'{{"phien_ban": 1, "van_tay": "{vt}"}}', file=ra)
    return 0


def _dau_ra(r) -> str:
    """stdout rồi stderr của một tiến trình con, đã giải mã; đối tượng lạ ⇒ chuỗi rỗng (không ném)."""
    ra = b""
    for ten in ("stdout", "stderr"):
        gia_tri = getattr(r, ten, None)
        if isinstance(gia_tri, (bytes, bytearray)):
            ra += bytes(gia_tri)
    return ra.decode("utf-8", "replace")


def kiem_yaml(doi, kho=ROOT) -> list[str]:
    """Mọi tệp .yaml/.yml đổi (còn trong cây) phải parse được. Thiếu PyYAML ⇒ ĐỎ, không phải 'bỏ qua'."""
    try:
        import yaml
    except ImportError:
        return ["KHONG DO DUOC: thieu PyYAML - khong parse duoc YAML nen khong cho qua"]
    loi = []
    for duong in sorted(x for x in doi if x.endswith((".yaml", ".yml"))):
        tep = Path(kho) / duong
        if not tep.is_file():
            continue
        try:
            with tep.open(encoding="utf-8") as f:
                list(yaml.safe_load_all(f))
        except Exception as e:
            loi.append(f"YAML khong parse duoc: {duong!r}: {type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}")
    return loi


def kiem_loai_tep(doi, kho=ROOT) -> list[str]:
    """Mọi tệp hồ sơ đổi (còn trong cây) phải là tệp THƯỜNG, không phải symlink. Bước bị bỏ `lease-publish selftest`
    có `t82` `copytree` CẢ cây (kể cả ops/{land,leases,reviews,specs}/**): symlink treo dưới allowlist làm nó ĐỎ trên
    master trong khi mọi kiểm khác của `kiem-re` vẫn DAT. Hồ sơ không cần symlink ⇒ chặn mọi symlink, treo hay không,
    mọi đuôi tệp. (`.gitattributes` KHÔNG bị chặn ở đây — xem D1 và `kiem_diff_check`.) Chốt này đọc ĐĨA; nó không thấy
    gitlink (thư mục rỗng) hay symlink trên nền `core.symlinks=false` — `kiem_mode_git` đọc mode trong GIT và phủ cả hai."""
    return [f"tep ho so la symlink (duong nhanh chi nhan tep thuong): {duong!r}"
            for duong in sorted(doi) if (Path(kho) / duong).is_symlink()]


# Bỏ qua ĐÚNG những gì `t82` của ops/lease_publish_test.py bỏ khi `shutil.copytree` cả cây — cùng hàm `ignore_patterns`, cùng
# mẫu (ca `t20zj` đọc lại mẫu từ chính t82 và đòi khớp, để hai bên không trôi lệch).
BO_QUA_NHU_T82 = (".git", "__pycache__", "*.pyc")

# Mã lỗi nói ĐÍCH của symlink không tới được (symlink TREO); mọi mã khác là không đo được. Có `winerror` thì CHỈ xét `winerror`:
# Windows gộp nhiều lỗi khác nhau (kể cả lỗi đường mạng) vào một errno ENOENT. Ba mã, theo thứ tự: ERROR_FILE_NOT_FOUND,
# ERROR_PATH_NOT_FOUND, ERROR_CANT_RESOLVE_FILENAME (chuỗi hay vòng symlink quá giới hạn, thay cho ELOOP).
ERRNO_DICH_TREO = (errno.ENOENT, errno.ENOTDIR, errno.ELOOP)
WINERROR_DICH_TREO = (2, 3, 1921)


def kiem_symlink_treo_ca_cay(kho=ROOT) -> list[str]:
    """Cây ĐĨA mà `t82` sẽ chép phải chép được: ở mọi chỗ bộ duyệt dưới đây tới được (không chỉ tệp trong diff), symlink
    TREO, VÒNG symlink thư mục hay một lá KHÔNG phải tệp thường ⇒ ĐỎ. Cross-review lượt 8 (P2
    `buoc-bi-bo-doc-ca-cay-khong-chi-ba-ca`): bước bị bỏ `lease-publish selftest` có `t82` `copytree` CẢ cây, theo symlink;
    `kiem_loai_tep`/`kiem_mode_git` chỉ nhìn đường dẫn ĐỔI. PR hồ sơ XOÁ/đổi tên đích của một symlink HỢP LỆ có sẵn (vào
    qua PR đầy đủ, ở `docs/`, dưới allowlist hay trong thư mục chấm) — hoặc xoá hết một thư mục hồ sơ mà đường dẫn symlink
    đi XUYÊN qua — làm symlink ấy treo trong khi nó KHÔNG nằm trong diff ⇒ PR xanh, `t82` ĐỎ trên master (đo 01-10-2026).
    Treo đo bằng `os.stat` (stat của nhân, theo từng thành phần), KHÔNG bằng ghép đường dẫn từ vựng: `a/b/../c` cần
    `a/b` có thật; `os.walk` xếp symlink treo vào danh sách TỆP (kể cả symlink từng trỏ thư mục).

    BẤT BIẾN (cross-review lượt 17 mở lại lớp; lượt 18 đóng theo lớp): bộ duyệt đi ĐÚNG những đường `t82` đi — `copytree`
    không `symlinks=True`, mẫu bỏ qua `BO_QUA_NHU_T82`; `t20zj` khoá cả CÁCH GỌI `copytree` của `t82` (chỉ nguồn, đích và
    `ignore=`), vì mọi tham số khác đổi ngữ nghĩa mà chốt này mô phỏng. Mỗi chỗ hai bên có thể lệch là một chốt riêng:
    · THEO symlink thư mục (`followlinks=True`): bí danh thư mục trỏ vào thư mục tên bị bỏ qua (`*.pyc`, `__pycache__`) hay
      ra ngoài cây thì `t82` chép QUA nó, nên symlink treo chỉ với tới được qua bí danh cũng làm `t82` vấp (`t20zk`).
    · Mẫu bỏ qua áp THEO TÊN MỤC ở MỌI cấp, kể cả sau khi đi qua bí danh, và KHÔNG áp lên tên ĐÍCH của bí danh — `t82` cũng
      vậy; áp rộng hơn là ĐỎ oan, hẹp hơn là lọt (`t20zl`, `t20zk`).
    · VÒNG: thư mục sắp vào trùng `(st_dev, st_ino)` với một TỔ TIÊN trên chính đường đang duyệt ⇒ ĐỎ, không đi vào. `t82`
      theo vòng tới khi nhân từ chối phân giải đường dẫn, rồi vấp; hai vòng về gốc thì số đường bùng nổ và `t82` không
      kết thúc (đo trên 41508cd cộng bản vá gợi ý lượt 17: quá hạn 15 s, bộ duyệt chỉ theo symlink cũng quá hạn).
      Chỉ so TỔ TIÊN, không so "đã thăm" toàn cục: bí danh KHÔNG vòng tới thư mục anh em vẫn được duyệt như `t82` (`t20zm`).
    · KHÔNG khử trùng thư mục đã thăm: chuỗi symlink lồng sâu (không vòng) làm nhân từ chối phân giải tuỳ ĐƯỜNG đi chứ
      không tuỳ thư mục; `t82` theo đúng đường ấy và vấp, còn tập "đã thăm" bỏ sót nó khi thứ tự tên đưa đường ngắn tới
      trước (`t20zn`). Phần tử nhân từ chối phân giải hiện ra như symlink TREO.
    · LÁ phải là TỆP THƯỜNG sau khi theo symlink (danh sách CHO PHÉP, không liệt kê loại cấm): `copytree` MỞ và ĐỌC từng
      tệp — FIFO ném `SpecialFileError`, socket ném `OSError` (đo trên 41508cd, kho tạm). Tệp thiết bị: theo mã `copyfile`
      (đọc, chưa đo) `t82` có khi chép được, nên ở đây CHẶT hơn `t82` — chấp nhận vì fail-close và git không lưu được loại
      tệp ấy (`t20zo`).
    Không đọc được một thư mục, không lấy được danh tính của nó, hay không stat được một lá vì lý do khác với đích treo
    ⇒ KHÔNG ĐO ĐƯỢC ⇒ ĐỎ.
    Giới hạn, nói thẳng: (a) bí danh KHÔNG vòng mà số đường bùng nổ (mỗi tầng nhiều bí danh xuống cùng tầng dưới) thì bộ
    duyệt bùng nổ y như `t82` (suy từ cách duyệt, chưa đo riêng) — không khử trùng là giá của bất biến trên; PR hồ sơ không
    thêm được symlink (`kiem_mode_git`), nên cấu trúc ấy phải có sẵn trên master, nơi `t82` đã treo trước. (b) tệp thường
    KHÔNG ĐỌC ĐƯỢC, hay đường dẫn ĐÍCH của `copytree` vượt giới hạn độ dài (tiền tố thư mục tạm của `t82` khác gốc kho), làm
    `t82` vấp mà chốt này không thấy: KHÔNG ĐO ĐƯỢC ở đây (máy đo chạy quyền root; tiền tố tạm của máy chạy chưa đo). (c)
    `os.walk` nuốt lỗi của `DirEntry.is_dir`: lá mà ngay sau đó stat ra tệp thường thì lần lỗi ấy mất dấu, không dòng nào. Không
    lệnh git nào: đây là cây ĐĨA mà `t82` sẽ chép."""
    bo_qua = shutil.ignore_patterns(*BO_QUA_NHU_T82)
    loi = []

    def khong_doc_duoc(e, noi="os.walk"):
        # in errno và nơi gọi: `OSError` trần gom ELOOP, EMFILE, ENOMEM..., thiếu mã thì một lần đỏ chập chờn không truy được (#2015)
        ma = f"{errno.errorcode.get(e.errno, 'khong_ro')}/{e.errno}"
        loi.append("KHONG DO DUOC: khong duyet duoc cay de tim symlink treo: "
                   f"{type(e).__name__}[{ma}] tai {noi}: {getattr(e, 'filename', '')!r}")

    def tuong_doi(p):
        return os.path.relpath(p, kho).replace(os.sep, "/")

    def danh_tinh(p):
        """`(st_dev, st_ino)` của thư mục mà `p` trỏ tới (THEO symlink); không stat được ⇒ None và một dòng KHÔNG ĐO ĐƯỢC."""
        try:
            st = os.stat(p)
        except OSError as e:
            khong_doc_duoc(e, "os.stat")
            return None
        return st.st_dev, st.st_ino

    def loai_la(p):
        """`thuong`, `la` hay `treo`; không đo được ⇒ None và một dòng KHÔNG ĐO ĐƯỢC. Không dùng `os.path.islink/exists/isfile`:
        chúng đổi MỌI `OSError` thành False, nên lỗi đọc đội tên TREO hay LA và mất errno (#2030). Lá mà stat ra THƯ MỤC là
        `os.walk` đã nuốt lỗi của `DirEntry.is_dir` rồi bỏ qua thư mục ấy: errno đã mất, vẫn là không đo được."""
        try:
            mode = os.stat(p).st_mode
        except OSError as e:
            loi_stat = e
        else:
            if stat.S_ISDIR(mode):
                e = OSError("os.walk nuot loi is_dir")
                e.filename = p
                khong_doc_duoc(e, "DirEntry.is_dir (la)")
                return None
            return "thuong" if stat.S_ISREG(mode) else "la"
        win = getattr(loi_stat, "winerror", None)
        if loi_stat.errno in ERRNO_DICH_TREO if win is None else win in WINERROR_DICH_TREO:
            try:
                if stat.S_ISLNK(os.lstat(p).st_mode):
                    return "treo"
            except OSError as e:
                khong_doc_duoc(e, "os.lstat (la)")
                return None
        khong_doc_duoc(loi_stat, "os.stat (la)")
        return None

    goc_cay = os.fspath(kho)
    to_tien = {}   # thư mục sẽ vào -> danh tính MỌI thư mục trên đường từ gốc cây tới nó, kể cả chính nó
    for goc, thu_muc, tep in os.walk(kho, onerror=khong_doc_duoc, followlinks=True):
        tren = frozenset({danh_tinh(goc)}) if goc == goc_cay else to_tien.pop(goc)
        bo = bo_qua(goc, thu_muc + tep)
        thu_muc[:] = sorted(d for d in thu_muc if d not in bo)
        di_tiep = []
        for d in thu_muc:
            p = os.path.join(goc, d)
            dd = danh_tinh(p)
            if dd is None:
                continue
            if dd in tren:
                loi.append("VONG symlink thu muc (t82 cua lease-publish selftest theo vong toi khi nhan tu choi phan giai, se DO): "
                           f"{tuong_doi(p)!r}")
                continue
            to_tien[p] = tren | {dd}
            di_tiep.append(d)
        thu_muc[:] = di_tiep
        for ten in sorted(t for t in tep if t not in bo):
            p = os.path.join(goc, ten)
            loai = loai_la(p)
            if loai == "treo":
                loi.append("symlink TREO trong cay (t82 cua lease-publish selftest chep CA cay se DO): "
                           f"{tuong_doi(p)!r}")
            elif loai == "la":
                loi.append("khong phai tep thuong (FIFO/socket/thiet bi; copytree cua t82 mo va doc tung tep, "
                           f"se DO): {tuong_doi(p)!r}")
    return loi


MODE_THUONG = {"100644", "100755"}
MAU_BAN_GHI_RAW = re.compile(r":([0-7]{6}) ([0-7]{6}) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([0-9a-f]{40}(?:[0-9a-f]{24})?) ([AMDT])")


def _doc_raw(goc, cap, chay, kho):
    """{đường dẫn: (mode mới, trạng thái)} của `git diff --raw` trên MỘT cặp; hoặc một chuỗi lỗi (KHÔNG ĐO ĐƯỢC)."""
    try:
        r = chay(["git", "--attr-source=" + goc, "diff", "--raw", "-z", "--no-renames", "--no-abbrev", *cap],
                 cwd=kho, capture_output=True)
    except Exception as e:
        return f"KHONG DO DUOC: git diff --raw {' '.join(cap)} nem {type(e).__name__}"
    ra = getattr(r, "stdout", None)
    if getattr(r, "returncode", None) != 0 or not isinstance(ra, (bytes, bytearray)):
        return f"KHONG DO DUOC: git diff --raw {' '.join(cap)} rc={getattr(r, 'returncode', None)}"
    if ra and not bytes(ra).endswith(b"\0"):
        return f"KHONG DO DUOC: git diff --raw {' '.join(cap)} dau ra cut"
    muc = bytes(ra).decode("utf-8", "surrogateescape").split("\0")[:-1]
    if len(muc) % 2:
        return f"KHONG DO DUOC: git diff --raw {' '.join(cap)} so muc le (dau ra hong)"
    kq = {}
    for dau_ghi, duong in zip(muc[0::2], muc[1::2]):
        k = MAU_BAN_GHI_RAW.fullmatch(dau_ghi)
        if not k or not duong or duong in kq:
            return f"KHONG DO DUOC: git diff --raw {' '.join(cap)} ban ghi la: {dau_ghi!r} {duong!r}"
        kq[duong] = (k.group(2), k.group(5), k.group(1))
    return kq


def kiem_mode_git(env, chay=subprocess.run, kho=ROOT, doi=frozenset()) -> list[str]:
    """Loại tệp theo MODE TRONG GIT, không theo cây làm việc (cross-review lượt 10, lớp `kiem-re-cua-fail-close-chua-co-ca`).
    Các chốt nội dung khác của kiem-re đọc ĐĨA (vd `kiem_yaml`, `kiem_loai_tep`, `kiem_lease`) hoặc đọc NỘI DUNG diff
    (`--check`, `--numstat`), và cả hai mù theo nhiều cách: gitlink (mode 160000) checkout thành THƯ MỤC rỗng (git cục bộ đo 01-10-2026:
    clone để lại thư mục rỗng — trên runner chưa đo) nên `kiem_yaml`/`kiem_lease` coi `not is_file()` là ĐÃ XOÁ và bỏ qua
    (kể cả tên `.yaml`), `--check` không có nội dung để đọc, numstat đếm được dòng (không ra `-`) nên không bị coi là nhị
    phân; symlink trên nền `core.symlinks=false` (mặc định của Git for Windows theo tài liệu) checkout thành tệp THƯỜNG
    chứa đường đích (`t20x` đo bằng git thật) nên `kiem_loai_tep` không thấy. Mode trong git thì không phụ thuộc cách
    checkout: `git diff --raw` trên ĐÚNG ba cặp mà bộ phân loại dùng
    (`goc...dau`, `goc -> cây merge-tree`, `goc -> github.sha`), thuộc tính từ cây GỐC như mọi lệnh diff khác. Chỉ nhận mode
    mới 100644/100755, hoặc XOÁ (`D`, mode mới 000000); mọi thứ khác (gitlink, symlink, trạng thái lạ) ⇒ ĐỎ. Git lỗi/ném,
    đầu ra cụt/lẻ/bản ghi lạ, hoặc tập đường dẫn của ba cặp KHÁC tập `doi` mà bộ phân loại đã đo ⇒ KHÔNG ĐO ĐƯỢC ⇒ ĐỎ.
    Thêm một chốt ĐĨA cho cặp `goc -> github.sha` (commit mà Actions checkout theo tài liệu, chưa tự đo — xem docstring
    module): đường dẫn git nói là tệp thường thì trên đĩa
    phải LÀ tệp thường — git có mà đĩa không có (va chạm tên không phân biệt hoa thường, checkout thưa…) thì các chốt đọc
    đĩa sẽ bỏ qua nó như tệp đã xoá. Tệp đổi thành thư mục cùng tên là HỢP LỆ: git báo `D` cho tệp và `A` 100644 cho tệp con."""
    goc, dau, hop = (env.get(k) or "" for k in (BIEN_GOC, BIEN_DAU, BIEN_MERGE))
    try:
        mt_mode = chay(["git", "--attr-source=" + goc, "merge-tree", "--write-tree", "--no-messages", goc, dau],
                       cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: merge-tree (kiem mode) nem {type(e).__name__}"]
    ra_cay = getattr(mt_mode, "stdout", None)
    if getattr(mt_mode, "returncode", None) != 0 or not isinstance(ra_cay, (bytes, bytearray)) \
            or not re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?\n", bytes(ra_cay)):
        return [f"KHONG DO DUOC: merge-tree (kiem mode) rc={getattr(mt_mode, 'returncode', None)}"]
    cay = bytes(ra_cay).decode("ascii").strip()
    loi, thay = [], set()
    for ten_cap, cap in (("ba cham", (f"{goc}...{dau}",)), ("goc -> cay merge-tree", (goc, cay)),
                         ("goc -> merge ref", (goc, hop))):
        ban_ghi = _doc_raw(goc, cap, chay, kho)
        if isinstance(ban_ghi, str):
            return [ban_ghi]
        thay |= set(ban_ghi)
        for duong, (mode, trang_thai, _cu) in sorted(ban_ghi.items()):
            if trang_thai == "D" and mode == "000000":
                continue
            if trang_thai == "D" or mode not in MODE_THUONG:
                loi.append(f"tep ho so khong phai tep thuong theo git (mode {mode}, {trang_thai}, cap {ten_cap}) - "
                           f"kiem-re khong kiem duoc noi dung: {duong!r}")
            elif ten_cap == "goc -> merge ref" and ((Path(kho) / duong).is_symlink() or not (Path(kho) / duong).is_file()):
                loi.append(f"git (merge ref) noi {duong!r} la tep thuong nhung tren dia KHONG phai tep thuong - "
                           "cac chot doc dia se bo qua no")
    if thay != set(doi):
        lech = sorted(thay ^ set(doi))
        return loi + [f"KHONG DO DUOC: tap duong dan cua git diff --raw lech tap da phan loai: {lech[:TOI_DA_TEN_IN]!r}"]
    return loi


def kiem_diff_check(env=os.environ, chay=subprocess.run, kho=ROOT) -> list[str]:
    """`git diff --check` trên ba chấm, mọi đuôi tệp. Thuộc tính đọc từ cây GỐC (`--attr-source`), không từ cây làm
    việc: `.gitattributes` do PR thêm (vd `conflict-marker-size=40`, `binary`, `-diff` — `t20p` đo cả ba) KHÔNG tắt được báo
    dấu xung đột."""
    goc, dau = env.get(BIEN_GOC) or "", env.get(BIEN_DAU) or ""
    try:
        r = chay(["git", "--attr-source=" + goc, "-c", CAU_HINH_WHITESPACE, "diff", "--check", "--no-renames", f"{goc}...{dau}"],
                 cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: git diff --check nem {type(e).__name__}"]
    if getattr(r, "returncode", None) == 0:
        return []
    dong = _dau_ra(r).splitlines()[:3]
    return [f"git diff --check rc={getattr(r, 'returncode', None)}: " + " | ".join(dong)]


def kiem_nhi_phan(env=os.environ, chay=subprocess.run, kho=ROOT) -> list[str]:
    """`git diff --check` BỎ QUA tệp git coi là nhị phân (NUL trong nội dung) — dấu xung đột trong đó lọt êm (đo
    30-09-2026). Hồ sơ không cần nhị phân (tại 3569472cb9: 0/1991 tệp dưới allowlist là nhị phân) ⇒ tệp nhị phân đổi
    = KHÔNG ĐO ĐƯỢC ⇒ ĐỎ.
    Thuộc tính đọc từ cây GỐC như `kiem_diff_check`: hai chốt phải phân loại nhị phân theo CÙNG một cây, không thì
    `diff` (set) do PR mang vào ép tệp có NUL thành "văn bản" cho numstat trong khi `--check` vẫn bỏ qua nó (lượt 9)."""
    goc, dau = env.get(BIEN_GOC) or "", env.get(BIEN_DAU) or ""
    try:
        ns = chay(["git", "--attr-source=" + goc, "diff", "--numstat", "-z", "--no-renames", f"{goc}...{dau}"],
                  cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: git diff --numstat nem {type(e).__name__}"]
    ra_ns = getattr(ns, "stdout", None)
    if getattr(ns, "returncode", None) != 0 or not isinstance(ra_ns, (bytes, bytearray)):
        return [f"KHONG DO DUOC: git diff --numstat rc={getattr(ns, 'returncode', None)}"]
    if ra_ns and not bytes(ra_ns).endswith(b"\0"):
        return ["KHONG DO DUOC: git diff --numstat dau ra cut"]
    return [f"tep ho so nhi phan (diff --check khong kiem duoc): {ban_ghi[4:]!r}"
            for ban_ghi in bytes(ra_ns).decode("utf-8", "surrogateescape").split("\0") if ban_ghi.startswith("-\t-\t")]


def _han_lease(gia_tri):
    """datetime UTC, hoặc None nếu không đọc được (⇒ coi là CÒN HẠN và để `check` phán)."""
    if isinstance(gia_tri, datetime):
        return gia_tri if gia_tri.tzinfo else gia_tri.replace(tzinfo=timezone.utc)
    if isinstance(gia_tri, str):
        try:
            han = datetime.fromisoformat(gia_tri.strip().replace("Z", "+00:00"))
        except ValueError:
            return None
        return han if han.tzinfo else han.replace(tzinfo=timezone.utc)
    return None


def kiem_lease(doi, kho=ROOT, chay=subprocess.run, bay_gio=None, ra=None) -> list[str]:
    """Lease CÒN HẠN (hoặc hạn không đọc được) qua `lease_publish.py check`; lease HẾT HẠN qua `kiem(bo_qua_han=True)` — vẫn kiểm mọi
    chốt khác, chỉ bỏ chốt hạn. Cả `.yaml` và `.yml`. D2 là hành vi chủ kho ĐÃ DUYỆT (issuecomment-5887720007): xem
    docstring module."""
    ra = ra if ra is not None else sys.stdout
    try:
        import yaml
    except ImportError:
        return ["KHONG DO DUOC: thieu PyYAML - khong doc duoc lease"]
    bay_gio = bay_gio or datetime.now(timezone.utc)
    loi = []
    for duong in sorted(x for x in doi if x.startswith("ops/leases/") and x.endswith((".yaml", ".yml"))):
        tep = Path(kho) / duong
        if not tep.is_file():
            continue
        try:
            with tep.open(encoding="utf-8") as f:
                lease = yaml.safe_load(f)
        except Exception as e:
            loi.append(f"lease khong parse duoc: {duong!r}: {type(e).__name__}")
            continue
        if not isinstance(lease, dict):
            loi.append(f"lease khong phai mapping: {duong!r}")
            continue
        han = _han_lease(lease.get("lease_expires_at_utc"))
        het_han = han is not None and han <= bay_gio
        if het_han:
            print(f"DUONG_NHANH: lease {duong!r} da het han - chay kiem(bo_qua_han=True): moi chot nhu `check`, "
                  "chi bo chot han", file=ra)
            lenh = [sys.executable, "-B", "-c", MA_KIEM_HET_HAN, duong]
        else:
            lenh = [sys.executable, "ops/lease_publish.py", "check", duong, "--root", "."]
        try:
            r = chay(lenh, cwd=kho, capture_output=True)
        except Exception as e:
            loi.append(f"KHONG DO DUOC: kiem lease nem {type(e).__name__} cho {duong!r}")
            continue
        if getattr(r, "returncode", None) != 0:
            cuoi = _dau_ra(r).strip().splitlines()[-1:]
            loi.append(f"kiem lease {'(het han) ' if het_han else ''}rc={getattr(r, 'returncode', None)} "
                       f"cho {duong!r}: {' '.join(cuoi)}")
    return loi


def kiem_ca_du_lieu(kho=ROOT, chay=subprocess.run) -> list[str]:
    """Ba ca kiem DU LIEU that cua bo lease-publish (t23 neo prompt cua moi lease · t26 bam bien nhan review · t27
    muc luc `ops/reviews`) thay cho ca bo `lease-publish selftest`: ba ca nay doc CAY that nen la thu ma PR ho so
    co the lam hong; bo ca suite di la mat chung. Chay nguyen ca trong tep test that, ~7 giay (do tai 3569472cb9,
    container Linux, Python 3.11; phu thuoc may, khong ngoai suy sang runner Actions)."""
    try:
        r = chay([sys.executable, "-B", "-c", MA_CHAY_CA, "ops/lease_publish_test.py", *CA_DU_LIEU],
                 cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: chay ca du lieu nem {type(e).__name__}"]
    if getattr(r, "returncode", None) != 0:
        cuoi = _dau_ra(r).strip().splitlines()[-3:]
        return [f"ca du lieu cua lease_publish_test rc={getattr(r, 'returncode', None)}: " + " | ".join(cuoi)]
    return []


def kiem_land_evidence(kho=ROOT, chay=subprocess.run) -> list[str]:
    """wp1113 (uy nhiem DO4 cua dac ta CI-LAN-LUU-TRU r1): validator ho so land tren TOAN cay `ops/land`, thay cho ca c11 cua
    `ops/land_evidence_nguon_test.py` (chi chay trong `test registry`, bi bo o duong nhanh)."""
    try:
        r = chay([sys.executable, "-B", "ops/land_evidence_nguon.py", "--root", "."], cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: land_evidence_nguon nem {type(e).__name__}"]
    if getattr(r, "returncode", None) != 0:
        return [f"land_evidence_nguon rc={getattr(r, 'returncode', None)}: " + " | ".join(_dau_ra(r).strip().splitlines()[-3:])]
    return []


def kiem_ho_so_land(kho=ROOT, chay=subprocess.run) -> list[str]:
    """wp1535 (uy nhiem DO7): luat L-6 (`authorization_url`, `authorized_head_sha`) tren TOAN cay `ops/land`. Duong day du co ca
    `ca_wp1535_cay_that` cua `ops/kiem_ho_so_land_test.py` (chi chay trong `test registry`, bi bo o duong nhanh)."""
    try:
        r = chay([sys.executable, "-B", "ops/kiem_ho_so_land.py", "--root", "."], cwd=kho, capture_output=True)
    except Exception as e:
        return [f"KHONG DO DUOC: kiem_ho_so_land nem {type(e).__name__}"]
    if getattr(r, "returncode", None) != 0:
        dong = _dau_ra(r).strip().splitlines()
        return [f"kiem_ho_so_land rc={getattr(r, 'returncode', None)}: "
                + " | ".join([x for x in dong if x.startswith(("TRUOT ", "LOI "))][:3] + dong[-1:])]
    return []


def kiem_xoa_bi_trich(env, chay=subprocess.run, kho=ROOT):
    """Loi (DAU RIENG `xoa tep tai lieu con trich`) khi diff xoa tep ma tai lieu o `dau` con trich; `KHONG DO DUOC` cung la loi."""
    raw = doc_raw_ba_cap(env, chay, kho)
    trich = raw if isinstance(raw, str) else xoa_bi_trich(env, raw, chay, kho)
    return [trich] if trich else []


def lenh_kiem_re(env=os.environ, chay=subprocess.run, kho=ROOT, ra=None, bay_gio=None) -> int:
    ra = ra if ra is not None else sys.stdout
    if env.get(BIEN_SU_KIEN) == "pull_request":   # wp1980: khong tin goc nhan duoc, tu kiem lai TRUOC moi phep kiem
        goc_so, ly = ngu_canh_merge(env, chay, kho)
        if goc_so is None or goc_so != env.get(BIEN_GOC):
            print(f"DUONG_NHANH: kiem-re nhan goc khong phai cha thu nhat da kiem cua merge ref ({ly or 'goc khac'}) - DO", file=ra)
            return 1
    doi, che_do, ly_do = phan_loai_day_du(env, chay, kho)
    print(ly_do, file=ra)
    lech = False
    if che_do != DUONG_NHANH:
        lech = True
        print("DUONG_NHANH: kiem-re CHI chay khi diff toan ho so; phan loai lai khong ra DUONG_NHANH - DO "
              "(khong khop voi job chuan-bi)", file=ra)
        if not doi or not all(khop_allowlist(x) for x in doi):
            return 1
        # wp1113: luat mode/spec cua bo phan loai dua symlink, gitlink, 100755... ve DAY_DU TRUOC khi toi cac chot duoi.
        # Van chay cac chot ay de bao loi rieng cua chung (phong thu hai lop, A3 dac ta CI-LAN-LUU-TRU r1); kiem-re van DO.
    loi = (kiem_yaml(doi, kho) + kiem_loai_tep(doi, kho) + kiem_diff_check(env, chay, kho) + kiem_nhi_phan(env, chay, kho)
           + kiem_mode_git(env, chay, kho, doi)
           + kiem_symlink_treo_ca_cay(kho)
           + kiem_lease(doi, kho, chay, bay_gio, ra)
           + kiem_ca_du_lieu(kho, chay)
           + kiem_land_evidence(kho, chay)
           + kiem_ho_so_land(kho, chay)
           + kiem_xoa_bi_trich(env, chay, kho))
    for x in loi:
        print("DUONG_NHANH: LOI - " + x, file=ra)
    print(f"DUONG_NHANH: kiem-re {'DO' if loi or lech else 'DAT'} ({len(doi)} tep doi, {len(loi)} loi)", file=ra)
    return 1 if loi or lech else 0


def main(argv=None, env=os.environ, chay=subprocess.run, kho=ROOT, ra=None) -> int:
    ra = ra if ra is not None else sys.stdout
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv == ["kiem-re"]:
        return lenh_kiem_re(env, chay, kho, ra)
    if argv[:1] == ["van-tay"] and len(argv) <= 2:
        return lenh_van_tay(argv[1:], chay, kho, ra)
    if argv:
        print("dung: ci_duong_nhanh.py [kiem-re]", file=sys.stderr)
        return 2
    env2, doi = None, []
    try:
        che_do, ly_do, env2 = phan_loai(env, chay, kho, tra_env=True, ra_doi=doi)
        pl, ly_do_pl = phan_loai_packet_loop(env.get(BIEN_SU_KIEN) or "", doi[0] if doi else None)
        la, ly_do_la = phan_loai_launcher(env.get(BIEN_SU_KIEN) or "", doi[0] if doi else None, env.get(BIEN_NHANH_DICH), env.get(BIEN_NHANH_MAC_DINH))
        ng, ly_do_ng = phan_loai_nghi(env.get(BIEN_SU_KIEN) or "", doi[0] if doi else None, env.get(BIEN_NHANH_DICH), env.get(BIEN_NHANH_MAC_DINH))
        if ng and kiem_symlink_treo_ca_cay(kho):   # t82 cua lease-publish selftest chep CA cay: symlink treo o bat ky dau lam no do
            ng, ly_do_ng = "", "NGHI: khong nhom nao vi cay co symlink treo"
    except Exception as e:
        # Lỗi nội bộ KHÔNG được làm PR kẹt đỏ oan, cũng không được mở đường nhanh: fail-close ⇒ đầy đủ.
        che_do, ly_do = DAY_DU, f"DUONG_NHANH: LOI NOI BO ({type(e).__name__}) - fail-close ve DAY_DU"
        pl, ly_do_pl = PL_CHAY, "PACKET_LOOP: chay (loi noi bo => fail-closed)"
        la, ly_do_la = PL_CHAY, "LAUNCHER: chay (loi noi bo => fail-closed)"
        ng, ly_do_ng = "", "NGHI: khong nhom nao (loi noi bo => fail-closed)"
    print(ly_do, file=ra)
    print(f"che_do={che_do}", file=ra)
    print(f"{ly_do_pl}\npacket_loop={pl}", file=ra)
    print(f"{ly_do_la}\nlauncher={la}", file=ra)
    print(f"{ly_do_ng}\nnghi={ng}", file=ra)
    # wp1113: cap (goc, dau, merge) DA DUNG de phan loai, de `kiem-re` doc lai DUNG cap ay o moi su kien. Chi xuat khi
    # duong nhanh; day du thi rong (kiem-re khong chay).
    cap = {k: (env2 or {}).get(b, "") if che_do == DUONG_NHANH else ""
           for k, b in (("goc", BIEN_GOC), ("dau", BIEN_DAU), ("hop", BIEN_MERGE))}
    tep_ra = env.get("GITHUB_OUTPUT")
    if tep_ra:
        try:
            with open(tep_ra, "a", encoding="utf-8", newline="\n") as f:
                f.write(f"che_do={che_do}\n" + "".join(f"{k}={v}\n" for k, v in cap.items()) + f"packet_loop={pl}\nlauncher={la}\nnghi={ng}\n")
        except OSError as e:
            print(f"DUONG_NHANH: khong ghi duoc GITHUB_OUTPUT ({type(e).__name__}) - DO", file=sys.stderr)
            return 1
    # wp1448: hai dong bong in SAU khi output that da ghi xong; chung khong doi ma thoat, khong cham `GITHUB_OUTPUT`.
    in_bong(env, che_do, env2, doi[0] if doi else None, chay, kho, ra, ly_do)
    return 0


if __name__ == "__main__":
    _ep_utf8()
    raise SystemExit(main())

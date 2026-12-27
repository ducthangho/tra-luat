# Báo cáo thẩm định mã `ma-1` — `wp2017` r3 (`g1`)

- **KET_LUAN:** `approve` (`0` finding P0, `0` P1, `0` P2, `0` P3 mở)
- **Packet / ngữ cảnh:** `wp2017`, revision `3`, generation `g1`, Issue `#2017`, Draft PR `#2041`, lease `wp2017-r3-g1-claude`, Mission `#1814` Pha B2b-2b (nâng đồng bộ phiên bản ghim `PyYAML 6.0.3 -> 6.0.5`)
- **Thời điểm chốt (UTC):** `2026-12-27T08:51:30Z`
- **Review Class / Risk:** `sensitive` (chạm `12` tệp `.github/workflows/*.yml`, `.claude/dev/**`, `ops/**/*.py`)

## 1. Danh tính Reviewer, mỏ neo Git và tính chỉ-đọc của checkout

| Trường | Giá trị đo độc lập |
|---|---|
| `provider` | `google_antigravity` |
| `model_family` | `gemini` (phiên phục vụ Gemini 4 Neon XHigh; độc lập, không tái dùng ngữ cảnh Executor Claude) |
| `execution_surface` | `antigravity` |
| `transport` | `machine/local` |
| Quan hệ assurance | Cặp Executor `claude` × Reviewer `google_antigravity` (`gemini`) trên exact SHA cục bộ đủ điều kiện đầu vào cho `cross_approved`; danh tính Reviewer tách biệt với tài khoản đăng GitHub (§8.1) |
| Kho chỉ đọc (`workspace`) | `C:\Users\ThangHD\tl-work\wp1897-review` (detached `HEAD`, `is-shallow-repository == true`) |
| `HEAD` (`reviewed_sha`) | `cc72d7de75ff8012328c220827b64adc5213c318` |
| `HEAD^{tree}` | `879cbb77cc1e5503f8ae3916af720c0dc2050b2b` |
| Parent / `base_sha` / `immutable_acceptance_baseline` | `783301a63ec75118dccb5dd2b19c37eb9e4cf173` |
| Đặc tả đóng băng (`wp2017-r3.md`) | `C:\Users\ThangHD\tl-work\wp2017-bundle-m1\wp2017-r3.md` — SHA-256 đo trực tiếp `15158507c2eb5825b40c8c82daf9f3f955ab996130e0b959fc4afa28e8b107b4` (khớp chính xác) |
| Môi trường đo | Windows (Desktop), Python `3.12.10` (`PyYAML 6.0.3` đang cài trên máy), PowerShell `7.6.11`, `actionlint 1.7.7`, `shellcheck` có trên `PATH` |
| Ảnh chụp sạch đầu/cuối kho | `git status --porcelain=v1 --ignored` rỗng, `git diff --stat` và `git diff --cached --stat` rỗng, `0` tệp `.pyc`, `0` thư mục `__pycache__` tại cả mốc mở phiên và sau toàn bộ phép đo (lưu ý theo §8.2: ảnh chụp đầu/cuối chứng minh delta quan sát được bằng `0`, không tự chứng minh vắng mặt mọi ghi tạm rồi hoàn nguyên; mọi script phụ trợ đặt trong thư mục scratch ngoài kho và mọi lệnh Python dùng `-B` + `PYTHONDONTWRITEBYTECODE=1`) |

## 2. Kết luận theo lớp (`ADR-0068` Q1, `PROTOCOL_DA_PHIEN.md` §8.3, `ADR-0069` Q5)

- **Tổng hợp finding:** `0` P0 · `0` P1 · `0` P2 · `0` P3 (`0` lớp mở, `0` biểu hiện).
- **Đối chiếu lượt trước (`doi_chieu`):** Không áp dụng (`[]`) vì đây là lượt review mã đầu tiên (`ma-1`).
- **Bảng lớp (`bang_lop`):**

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Nguồn lượt/SHA | Cách vá chung / phép kiểm đóng lớp |
|---|---|---|---|---|---|
| *(không có lớp nào phát sinh)* | `[]` | — | — | `ma-1` / `cc72d7de75ff8012328c220827b64adc5213c318` | Không có finding mở |

## 3. Phân loại cổng `ADR-0060` (M3 Windows, M9 đột biến, lưu ý M6/M7)

- **Phân loại Windows (`ADR-0060` M3, xét đúng thứ tự và dừng ở bước đầu tiên khớp):**
  1. Làn lưu trữ M8: không khớp.
  2. Diff chạm `*.ps1`, `*.sh`, `.claude/dev/**`, `.github/workflows/**`: **khớp ⇒ `windows: required`** (dừng tại bước 2).
  - **Lưu ý `M3(c)` / `K6`:** Đo ghép cặp trực tiếp `Tim-ThieuGuong` (`t32`) trên `base` (`783301a6`) và `HEAD` (`cc72d7de`) chứng minh `0` hồi quy mới (đúng `4` mục lệch trước và sau, không sinh `<PIN>` hay dấu vân mới). Tuy nhiên `t32` vẫn báo đỏ `2` khóa nợ nền đã lệch từ trước (`gate`, `gate-ops`) nằm trong tệp thuộc `write_set` là `.claude/dev/chay-cong-windows_test.ps1`. Theo `ADR-0060` M3(c) và đặc tả `wp2017-r3.md` A3.2, tại `M7` vẫn cần chủ kho `@ducthangho` quyết/cấp dòng miễn `E2` neo exact head `cc72d7de75ff8012328c220827b64adc5213c318`.
- **Phân loại `M9` / `K7` (`full_mutant_audit`):** **`required`** vì diff chạm `.github/workflows/**`, `.claude/dev/**` và `ops/**/*.py`; trước `M7` cần lượt `ci-dot-bien-du.yml` xanh trên exact head `cc72d7de75ff8012328c220827b64adc5213c318` hoặc dòng miễn `E2` của chủ kho neo đúng SHA.
- **Ranh giới thẩm quyền:** Verdict `approve` này chỉ là bằng chứng review mã cục bộ (`ma-1`); chưa tự đủ điều kiện bỏ draft hay merge (`ADR-0060` M6–M7 còn yêu cầu PR CI xanh trên exact `H`, connector review trên exact `H`, xử lý K6/K7 và phê duyệt `E5`/`E2` của chủ kho).

## 4. Kết quả thẩm định `A1` (Phạm vi, kích thước, mã hóa, thuần diff, M1–M3, vế âm L6)

### 4.1 Phạm vi, kích thước (`ADR-0053`), mã hóa và thông điệp commit (§10.2.1)
- `git diff --name-only 783301a63ec75118dccb5dd2b19c37eb9e4cf173..cc72d7de75ff8012328c220827b64adc5213c318`: khớp **chính xác `27` tệp** của `write_set` (`0` tệp thừa, `0` tệp thiếu; `<= 27` tệp theo khối `nang_tran` đã duyệt tại `#2017#issuecomment-8112289854`).
- `git diff --numstat`: đúng **`+49/-49` dòng** (`49 <= 450` dòng thêm).
- Tệp lease `wp2017` trên nhánh mã: **`0`** (trong cả diff và cây `git ls-files`).
- `git diff --check`: **`rc=0`**.
- Mã hóa `27/27` tệp trong `write_set`: UTF-8 hợp lệ, LF thuần (`0` byte `\r`, `0` UTF-8 BOM).
- Thông điệp commit `cc72d7de`: không chứa bất kỳ marker bỏ qua CI nào (`0` khớp với nhóm `skip ci` / `ci skip` / `no ci` / `skip actions` / `actions skip` / `skip-checks:`).
- Các tệp ngoài phạm vi (`ops/tool_manager/test_dong_bo_ghim.py`, `ops/vm/cap-nhat-cong-cu.ps1`, `ops/vm/cap-nhat-cong-cu_test.ps1`, `ops/tool_manager/theo_doi_nguon.json`, `ops/tool_manager/test_danh_muc_khoa.py`, `.claude/dev/launcher_test.py`, `requirements.txt`, `CHANGELOG.md`, `.github/workflows/ops-don-ref.yml`): giữ nguyên `0` thay đổi.

### 4.2 M1 — `12` workflow `.github/workflows/*.yml`
- Kiểm thuần diff `git diff -U0 783301a6..cc72d7de -- .github/workflows/`: đúng **`19` cặp dòng `-`/`+`** (`ci.yml` 6 tại `L168,623,686,739,1104,1185`; `ci-dot-bien-du.yml` 3 tại `L67,161,201`; `10` workflow còn lại mỗi tệp `1`: `canh-tuoi-audit.yml:24`, `launcher-windows.yml:87`, `lease-pr.yml:28`, `ops-danh-gia-gate.yml:29`, `ops-do-workflow-definition.yml:29`, `ops-don-rac-lich.yml:38`, `ops-kiem-dong-wp.yml:48`, `ops-publish-lease.yml:88`, `ops-thu-hoi-admission.yml:66`, `packet-loop-dot-bien.yml:39`).
- Cả `19/19` cặp chỉ khác nhau **duy nhất** chuỗi `PyYAML==6.0.3` → `PyYAML==6.0.5`; **`0` dòng khác** bị đụng (không đổi `permissions:`, `if:`, `uses:`, `jsonschema==4.26.0`, `ruff==0.17.8`, `AL_VER: 1.7.7`).
- Quét toàn bộ `.github/workflows/*.yml` theo chuỗi `pyyaml` (không phân biệt hoa/thường): không còn workflow nào khác cài hoặc ghim `PyYAML` (chỉ có dòng chú thích giải thích ở `ops-don-ref.yml:102`).

### 4.3 M2 — `1` sổ khóa + `6` cấu hình/script
- `ops/tool_manager/khoa_cong_cu.json`: đổi đúng duy nhất `L11` (`PyYAML`), `10` mục công cụ còn lại byte-y-hệt `base`. Tại `L11`: `pin == "6.0.5"`, `approved_version == "6.0.5"`, `verified is True`, `evidence_ref == "wp2017-pyyaml-6.0.5-sync"`, `rationale` nêu `12 workflow CI`, `PyYAML==6.0.5` và Pha B2b-2b (`#2017`), giữ nguyên 1 object/dòng và đúng thứ tự khóa lược đồ gốc `['key', 'owner_source', 'pin', 'approved_version', 'verified', 'evidence_ref', 'transitive_of', 'rationale']`.
- `ops/cong_cu.yaml`: đổi đúng `L40` chú thích `(6.0.3) -> (6.0.5)` và `L49` `cai.lenh` `PyYAML==6.0.3 -> PyYAML==6.0.5`; giữ nguyên `ban_ghim: null`, `actionlint` (`1.7.7`), `jsonschema` (`4.26.0`).
- `ops/cai_cong_cu.sh`: đổi đúng `L114` `PyYAML==6.0.3 -> PyYAML==6.0.5`.
- `ops/environment/update-linux.sh`: đổi đúng `2` dòng sau mốc `# END updater developer selftest` (`L246`) tại `L491` và `L505`; `0` dòng đổi trước `L246`.
- `ops/environment/update-windows.ps1`: đổi đúng `L280` `'PyYAML==6.0.3' -> 'PyYAML==6.0.5'`.
- `.claude/dev/chay-cong-windows.ps1`: đổi đúng `L382` `PyYAML==6.0.3 -> PyYAML==6.0.5`, giữ nguyên `jsonschema==4.26.0 ruff==0.17.8`.
- `.claude/dev/launcher.py`: đổi đủ cả `3` dòng `L4084`, `L4089`, `L7148` từ `PyYAML==6.0.3 -> PyYAML==6.0.5`.

### 4.4 M3 — `8` tệp test
- `ops/tool_manager/test_khoa_thuc_te.py`: `L20` đổi `"PyYAML": (OK, "6.0.5")` (khớp `theo_doi_nguon.json` có `latest_released: "6.0.5"`) và `L287` đổi đột biến `"9 PyYAML"` sang `approved_version="6.0.4"` tạo lệch thật `pin != approved_version`, đã xác minh sống trong `A4` (`rc=1 do=['khong_goi_ngoai', 'qua_han', 'tap_khoa', 'trong_han']`).
- `ops/cong_cu_test.py`: đổi đúng `L352` (`PyYAML==6.0.5`) và `L2870` (`pins == {"6.0.5"}`).
- `ops/ci_provenance_test.py`: đổi đúng `L1386` (`ops-do-workflow-definition.yml`) và `L4130` (`DG_CAI` của `ops-danh-gia-gate.yml`).
- `ops/canh_tuoi_audit_test.py`: đổi đúng `L82` (`MONG_BUOC`) và `L144` (`B3`).
- `ops/kiem_dong_wp_mo_lai_test.py`: đổi đúng `L249`, `L723` (`PIP`) và `L746` (`Y_pyyaml_troi`).
- `.claude/dev/ci_dang_ky_test.py`: đổi đúng `L871` (`LENH_REGISTRY`), `L876` (`BAM_GATE_REGISTRY == 78ba5698e1b00d15a657bf050c0e14b67e431636bb3c7b241987bdca59bfe928`), `L1526` (`G5_THIET_LAP`), `L4784` (`troi-ghim-pip` `replace("6.0.5", "6.0.2")` tác động vào `steps[6]` của job đầu trong `ci-dot-bien-du.yml`); giữ nguyên `L880` (`BAM_GATE_NHANH`) và fixture tổng hợp `L4197`.
- `.claude/dev/chay-cong-windows_test.ps1`: đổi đúng `4` khóa sạch `$DauVanCi` tại `L1343–1346` (`gate-cong-cu=7c1b68681435`, `gate-cong-cu-gop=823855bc2aad`, `gate-packet-loop-manh=07420745211b`, `gate-registry=aef3ea4debc3`); giữ nguyên `4` khóa không đổi (`<workflow>`, `gate-nhanh-gop`, `gate-nhanh-manh`, `gate-packet-loop`), `2` khóa nợ nền (`gate`, `gate-ops`) và `4` dòng fixture tổng hợp `t34` (`L1435,1470,1525,1562`).
- `ops/lease_publish_test.py`: đổi đúng `L7101` (`PyYAML==6\.0\.5` và `"PyYAML phải ghim exact 6.0.5 (t31)"`), giữ nguyên chú thích lịch sử `L2488`.

### 4.5 Vế âm (`L6`) và quét mở rộng toàn kho
- Quét biểu thức `6\\?\.0\\?\.3` trên trọn `27` tệp của `write_set`: khớp **đúng `6` dòng ngoại lệ đóng** (`.claude/dev/ci_dang_ky_test.py:4197`, `.claude/dev/chay-cong-windows_test.ps1:1435,1470,1525,1562`, `ops/lease_publish_test.py:2488`), **`0` dòng ngoài danh sách**.
- Quét mở rộng toàn bộ `git ls-files -z` (ngoài `write_set` và các thư mục lịch sử `ops/specs/`, `ops/reviews/`, `ops/leases/`, `ops/land/`, `ops/acceptance/`, `docs/`) theo cả `6\\?\.0\\?\.3` và `pyyaml==` không phân biệt hoa/thường: không phát hiện vị trí ghim hoạt động nào bị bỏ sót; chỉ còn đúng `5` tệp lịch sử/chú thích/fixture tổng hợp đã ghi ngoài phạm vi (`CHANGELOG.md`, `.claude/dev/launcher_test.py:8193`, `requirements.txt`, `ops/tool_manager/test_danh_muc_khoa.py:228`, `ops/vm/cap-nhat-cong-cu_test.ps1`) cùng các mẫu regex/biến động.

## 5. Bằng chứng kiểm chứng độc lập trên Desktop (tách trạng thái rõ ràng)

### 5.1 `passed`

| # | Lệnh / phép đo | Mã thoát | Bằng chứng dương | Ghi chú môi trường |
|---|---|---|---|---|
| 1 | Kiểm `A1` toàn bộ diff, phạm vi, `numstat`, UTF-8/LF/BOM, `git diff --check`, thuần diff M1, lược đồ `khoa_cong_cu.json`, vế âm `L6` & quét toàn kho (`python -B`) | `0` | `27/27` tệp khớp `write_set`, `+49/-49`, `0` lỗi mã hóa, `git diff --check rc=0`, `19/19` cặp M1 thuần `6.0.3 -> 6.0.5`, `6/6` dòng ngoại lệ `L6`, `0` sót toàn kho | Sandboxed, read-only |
| 2 | `python -B -m unittest discover -s ops/tool_manager -v` | `0` | `Ran 53 tests in 223.298s — OK` (`53/53 OK`, `0` failed, `0` skipped; gồm `test_dong_bo_ghim` `4/4` nguyên bản và `test_khoa_thuc_te` `A4` 60 đột biến với `A4 9 PyYAML: rc=1 do=['khong_goi_ngoai', 'qua_han', 'tap_khoa', 'trong_han']`) | Sandboxed, read-only |
| 3 | PowerShell AST `Parser::ParseFile` cho cả `3` tệp `.ps1` trong `write_set` | `0` | `AST ops/environment/update-windows.ps1 errors=0`; `AST .claude/dev/chay-cong-windows.ps1 errors=0`; `AST .claude/dev/chay-cong-windows_test.ps1 errors=0` | Sandboxed, read-only |
| 4 | `pwsh -NoProfile -File ops/vm/cap-nhat-cong-cu_test.ps1` | `0` | `cap-nhat-cong-cu tests: 81/81 ca QUA` (39s) | Chạy ngoài sandbox trên Desktop vì sandbox Windows chặn tạo Junction và autoload module của tiến trình con `pwsh` |
| 5 | `python -B ops/canh_tuoi_audit_test.py` | `0` | `HOP_DONG_B1A: hinh 120/120 · ngu nghia 118/118 · ghim 2/2`, `CA: 514/514 dat`, `DOT BIEN: 352/352 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (5 dot bien)`, `TONG: DAT` (5m9s) | Sandboxed, read-only |
| 6 | `python -B ops/kiem_dong_wp_mo_lai_test.py` | `0` | `CA: 19/19 dat`, `DOT BIEN: 199/199 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT` (5m13s) | Chạy ngoài sandbox trên Desktop vì sandbox chặn `git clone` kho tạm trong `AppData\Local\Temp` |
| 7 | `PYTHONUTF8=1 python -B ops/kiem_lease_pr_test.py` | `0` | `CA: 24/24 dat`, `DOT BIEN: 21/21 bi giet dung ca`, `TONG: DAT` (5m56s) | Sandboxed, read-only |
| 8 | Probe trực tiếp `.claude/dev/ci_dang_ky_test.py` (`python -B` từ scratch) | `0` | `bam_gate_registry == 78ba5698e1b00d15a657bf050c0e14b67e431636bb3c7b241987bdca59bfe928` (`True`), `bam_gate_nhanh == 00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (`True`), `loi_g5_workflow == []`, `loi_workflow_dot_bien_du == []`, đột biến `troi-ghim-pip` trên `ci-dot-bien-du.yml` `steps[6]` (`6.0.5 -> 6.0.2`) làm `loi_workflow_dot_bien_du` báo lỗi lệch `gate-registry` | Sandboxed, read-only |
| 9 | Probe trực tiếp `Doc-DauVanCi` và ghép cặp `Tim-ThieuGuong` (`t32`) `base` vs `HEAD` (`pwsh -NoProfile` từ scratch) | `0` | `4` khóa sạch khớp mới (`7c1b68681435`, `823855bc2aad`, `07420745211b`, `aef3ea4debc3`), `4` khóa không đổi khớp, `2` khóa nợ nền `gate`/`gate-ops` giữ nguyên (`a3713eb39800 -> 94eb767f58db`, `23ab765cb2b8 -> 9c12fe3b3308`); `BASE_FULL_T32_COUNT=4` vs `HEAD_FULL_T32_COUNT=4` (`0` hồi quy, `0` lỗi `<PIN>`) | Sandboxed, read-only |
| 10 | Probe đích `ops/cong_cu_test.py`, `ops/ci_provenance_test.py`, `ops/lease_publish_test.py` và `actionlint 1.7.7 -shellcheck=` trên 12 workflow (`python -B` từ scratch) | `0` | `t6`: PASS; `t20`: PASS; `c59_workflow_tinh`: PASS; `c91_ma_tran_danh_gia`: PASS (`WAVE_B: required=57 supplemental=2 cases=59 mutants_killed=59 controls=6`); `t137`: PASS (có `actionlint 1.7.7` và `shellcheck` thật); `t159`: PASS; `actionlint 1.7.7 -shellcheck=` trên đủ `12` workflow: `rc=0`, `0` cảnh báo | Sandboxed, read-only |

### 5.2 `failed`
- **`0` phép đo thất bại** trên ứng viên `cc72d7de75ff8012328c220827b64adc5213c318` (hai lần thử đầu trong sandbox cho `cap-nhat-cong-cu_test.ps1` và `kiem_dong_wp_mo_lai_test.py` lỗi quyền sandbox cục bộ, không phải lỗi mã, và đã chạy lại sạch ngoài sandbox đạt `rc=0` như bảng trên).

### 5.3 `skipped`
- **`0`** ca bị bỏ qua trong tất cả các bộ đã chạy (`ops/tool_manager` `53/53`, `cap-nhat-cong-cu_test.ps1` `81/81`, `canh_tuoi_audit_test.py` `514/514`, `kiem_dong_wp_mo_lai_test.py` `19/19`, `kiem_lease_pr_test.py` `24/24`).

### 5.4 `not_run`
- Trọn tệp các bộ đột biến lớn ngoài những ca đích đã đo trực tiếp trên phiên Windows này: `CONG_CU_TEST_BAN_KINH=manh python -B ops/cong_cu_test.py` toàn bộ, toàn tệp `ops/ci_provenance_test.py`, toàn tệp `.claude/dev/ci_dang_ky_test.py`, toàn tệp `ops/lease_publish_test.py`, và toàn tệp `.claude/dev/chay-cong-windows_test.ps1` (`t1..t36`).
- `scripts/tl.py --selftest`: cố ý không chạy (chỉ đọc và nằm ngoài phạm vi thay đổi của packet).

### 5.5 `not_measured`
- `bash -n ops/cai_cong_cu.sh ops/environment/update-linux.sh` và `bash ops/environment/update-linux.sh --selftest` (`48/48`) trên Linux (phiên review này chạy trên Windows Desktop).
- `actionlint 1.7.7` tích hợp `shellcheck` trên Linux cho đủ `12` workflow sửa đổi (trên Windows đã đo `actionlint -shellcheck=` cho cả `12` workflow `rc=0` và đo cả `actionlint` lẫn `shellcheck` riêng trong `t137` cho `ops-thu-hoi-admission.yml`; `11` workflow còn lại chưa đo `shellcheck` trên Linux).
- Runtime thực với `PyYAML 6.0.5` thật (máy Windows Desktop hiện đang cài `PyYAML 6.0.3`).
- CI GitHub PR `#2041` (`ci.yml`, `lease-pr.yml`, `ops-thu-hoi-admission.yml`, `ci-dot-bien-du.yml`) và connector review trên exact head `cc72d7de75ff8012328c220827b64adc5213c318`.
- Phép kiểm lịch sử first-parent đầy đủ cho OID land của `ADR-0053` / `ADR-0055` (checkout review tại `C:\Users\ThangHD\tl-work\wp1897-review` là shallow clone).

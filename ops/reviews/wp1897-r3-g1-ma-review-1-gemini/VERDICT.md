# Báo cáo Review Mã Độc Lập — Packet `wp1897` r3 — Lượt `ma-1`

> Áp `docs/PROTOCOL_DA_PHIEN.md` (§7, §8, §8.1–§8.3), `ADR-0060` (M1, M2, M3, M9), `ADR-0068` (Q1) và đặc tả đóng băng `wp1897-r3.md`.
> Phiên Reviewer mới, độc lập, chỉ đọc tuyệt đối trên bản clone riêng; không sửa bất kỳ byte nào trong repository.

## 1. Định danh lượt review và đối tượng kiểm chứng

| Trường | Giá trị |
|---|---|
| `packet_id` / `revision` / `generation` | `wp1897` / `r3` / `g1` (Draft PR `#1921`, Mission `#1814` Pha `B2b-1`) |
| `loai` / `luot` | `ma` / `1` (`ma-1`) |
| `reviewed_sha` (`HEAD`) | `155af4fcb4ff33205b87318b7bfe276897d3a947` |
| `tree` (`HEAD^{tree}`) | `c3ac3eee2b6b9dcd93de1033f82953514ba60276` |
| `base_sha` (parent trực tiếp của `HEAD`) | `e9f0d38190faeabe34ce207937b002adebd1af89` |
| Số commit `base..head` | `1` (`chore(tools): upgrade pinned Ruff 0.15.15 -> 0.17.8 across CI, scripts, and lock (#1897)`, không có `[skip ci]` hay trailer skip) |
| Nguồn đặc tả đóng băng | `C:\Users\ThangHD\tl-work\wp1897-bundle-ma1\wp1897-r3.md` (`spec_sha256` theo khai báo/lease: `8f98ebb733f8c9a07b5de99613a7a19763b12b7a67a290771d00f4ff0d1dab29`; đối chiếu hash byte từ shell bị sandbox chặn — xem mục `chua_do_duoc`) |
| Nguồn lease công bố | `C:\Users\ThangHD\tl-work\wp1897-bundle-ma1\wp1897-r3-g1-claude.yaml` (`lease_id: wp1897-r3-g1-claude`, `granted_by: ducthangho`, `status: active`) |
| `write_set_hash` đo lại từ 10 đường dẫn | `0cfee119d2e4f77f8250f588f2af0099a462938889a95c7be68b4aaaca2e0609` (khớp 100% lease) |
| `review_class` / `effective_review_class` | `sensitive` (`10/10` tệp đều trả `'sensitive'` qua `ops/lease_publish.py::_tinh_lop_tu_write_set`) |
| Executor (theo lease) | `claude` / `claude-opus-5-6` (`model_family: claude`, `execution_surface: claude_code`, `transport: machine/local`) |
| Reviewer (phiên này) | `provider: google_antigravity` · `model_family: gemini` · `execution_surface: antigravity` · `transport: machine/local` · `independent_from_executor_session: true` |
| `model_served` (ADR-0065) | `KHONG_DO_DUOC` (không có biên nhận máy kiểm chứng model ID phục vụ ở tầng API; họ model khai báo `gemini`, độc lập với họ `claude` của Executor) |
| `assurance_target` | `cross_approved` (cặp họ model `claude` vs `gemini`) |
| `github_submitter_identity` | `null` (lượt review offline cục bộ, chưa đăng lên GitHub) |
| Thời điểm UTC (`luc`) | `2026-12-25T07:16:30Z` |
| Kết luận (`ket_luan`) | **`approve`** (`0` finding P0–P3 mở) |
| Phân loại Windows (`ADR-0060` M3) | **`required`** — dừng ngay ở **bước 2** của M3 vì diff chạm `*.ps1`, `*.sh`, `.claude/dev/**`, `.github/workflows/**` và đặc tả khai `windows: required`. |

### Kiểm tra môi trường & trạng thái workspace read-only (`PROTOCOL_DA_PHIEN.md` §8.2)

- **Repository chỉ đọc:** `C:\Users\ThangHD\tl-work\wp1897-review`.
- **Sandbox thực thi thực tế:** Windows terminal sandbox (`BypassSandbox: false`), không có mạng, không truy cập đọc/chạy nhị phân ngoài thư mục workspace và `<appDataDir>/brain/`; mọi lệnh Python đều chạy với `PYTHONDONTWRITEBYTECODE=1` và `python -B`, mọi tệp script/shim tạm đều đặt trong `<appDataDir>/brain/bc9ac1de-ee02-4687-a1ef-1e85ac36a629/scratch/`.
- **Môi trường công cụ đo được trong sandbox:**
  - Python: `3.12.10` (`MSC v.1943 64 bit (AMD64)` trên Windows)
  - PowerShell: `pwsh 7.6.11` (`C:\Program Files\PowerShell\7\pwsh.EXE`)
  - `actionlint`: `1.7.7` (`C:\tl-win\cong-cu\actionlint\actionlint.EXE`)
  - `shellcheck`: `0.11.0` (`C:\Users\ThangHD\AppData\Local\Microsoft\WinGet\Links\shellcheck.EXE` — có mặt trên `PATH` khi chạy `actionlint`, nên lượt `actionlint` có kiểm tra kèm ShellCheck)
  - `ruff`: **vắng trên `PATH`** trong sandbox; đường dẫn ngoài workspace `C:\Users\ThangHD\tl-work\wp1897-exec1\venv-ruff\Scripts\ruff.exe` tồn tại nhưng bị sandbox chặn thực thi (`PermissionError: [WinError 5] Access is denied`).
- **Ảnh chụp workspace (`git status --porcelain --ignored`):**
  - Trước, giữa và sau toàn bộ quá trình review: **`0` dòng** (`0` tracked modified, `0` untracked, `0` ignored, `0` `__pycache__`/`.pyc`/`.ruff_cache`).
  - `HEAD` (`155af4fcb4ff33205b87318b7bfe276897d3a947`) và `HEAD^{tree}` (`c3ac3eee2b6b9dcd93de1033f82953514ba60276`) giữ nguyên tuyệt đối.
  - **Giới hạn bằng chứng (§8.2):** ảnh chụp sạch đầu/cuối chứng minh không có delta quan sát được ở hai mốc trong `wp1897-review`, không tự chứng minh lịch sử ghi-rồi-hoàn-nguyên trong suốt run.

---

## 2. Preflight, Write Set, Vệ sinh Diff và Đối chiếu 10 Mục tiêu (A1)

### 2.1 Write set, trần kích thước và drift nền

- `git diff --numstat e9f0d38190faeabe34ce207937b002adebd1af89..155af4fcb4ff33205b87318b7bfe276897d3a947`: đúng **`10` tệp**, tổng **`+71 / -71` dòng** (`71 <= 150` theo khối `nang_tran` `ADR-0053` đã được `@ducthangho` duyệt tại `wp1897-r3-g1-claude.yaml` và Issue `#1897` comment `8051471242`), **`0` tệp ngoài `write_set`**, **`0` tệp lease** trong nhánh mã (`git ls-tree -r --name-only HEAD ops/leases` không chứa tệp `wp1897*`).
- Đối chiếu độ trôi từ nền khảo sát trong đặc tả (`679d621a0f2a48bc47a15afc313e052aace76070`) tới `base_sha` của lease (`e9f0d38190faeabe34ce207937b002adebd1af89`): `git diff --name-only 679d621a0f2a48bc47a15afc313e052aace76070..e9f0d38190faeabe34ce207937b002adebd1af89` chỉ gồm 2 tệp `[.claude/dev/launcher.py, .claude/dev/launcher_test.py]`, **giao với 10 tệp `write_set` = rỗng** ⇒ mọi vị trí dòng và băm nền trong `wp1897-r3.md` hoàn toàn bất biến trên `base_sha`.
- `git diff --check base..head`: **`rc=0`** (`0` lỗi khoảng trắng/xung đột).
- Toàn bộ `10/10` tệp: UTF-8 hợp lệ, `bom=False`, `crlf=False` (LF thuần), `single_eof_nl=True` (đúng 1 `\n` cuối tệp).
- `git diff base..head`: `44969` byte, `472` dòng (`sha256: fc6b2858bbbdf5e99c4e0c164d566e7240b8e78221ab2ee3fb8cd4d11ebb69b9`), khớp số dòng (`472` dòng) và từng hunk đã đọc trong `diff_base_to_h1.patch`.

### 2.2 Vế âm và quét toàn kho cho `0.15.15|01515`

- **Trên 10 tệp `write_set`:** `git grep -n -E '0\.15\.15|01515' -- <10 tệp>` → **`rc=1` (`0` dòng)**.
- **Quét toàn bộ kho ngoài thư mục lịch sử (`ops/acceptance/`, `ops/reviews/`, `ops/specs/`, `ops/land/`, `ops/issues/`):** chỉ còn đúng **`8` dòng** tại đúng **2 tệp fixture mock tự dựng** không đọc `ci.yml` thật đã được khai rõ trong mục *Ngoài phạm vi* của `wp1897-r3.md`:
  - `.claude/dev/launcher_test.py` (`6` dòng: `11007, 11098, 11186, 11187, 11199, 11216`; bộ kiểm đọc `ci.yml` thật ở `L11319` dùng regex động `ruff==[0-9]+\.[0-9]+\.[0-9]+`).
  - `ops/cloud_agent_creds_test.py` (`2` dòng: `918, 919`; dựng `ci.yml` và `pygia` giả trong thư mục tạm).
- Các bộ tiêu thụ động khác (`.claude/hooks/session-start.sh:588`) trích `ruff==X.Y.Z` trực tiếp từ `.github/workflows/ci.yml` và `sort -u`, tự động hội tụ duy nhất về `0.17.8`.

### 2.3 Bảng đối chiếu 10 mục tiêu (`muc_tieu` 1–10) và vế dương A1

| # | Tệp trong `write_set` | Diff (`+/-`) | Đếm dương đo được trên `HEAD` | Khớp `wp1897-r3.md` |
|---|---|---|---|---|
| 1 | `.github/workflows/ci.yml` | `+6 / -6` | Đúng `6` dòng `0.17.8` tại `L193, 196, 207, 1085, 1108, 1111`; giữ nguyên probe `ruff --version` ở `L197, 1112` | Đạt |
| 2 | `.github/workflows/ci-dot-bien-du.yml` | `+2 / -2` | Đúng `2` dòng `0.17.8` tại `L82, 84`; giữ nguyên probe `ruff --version` ở `L85` | Đạt |
| 3 | `ops/codex_cloud_setup.sh` | `+1 / -1` | Đúng `1` dòng `ruff==0.17.8` tại `L75`; giữ nguyên `jsonschema==4.26.0` và `shellcheck-py` | Đạt |
| 4 | `.claude/dev/chay-cong-windows.ps1` | `+1 / -1` | Đúng `1` dòng `ruff==0.17.8` tại `L382`; giữ nguyên `PyYAML==6.0.3` và `jsonschema==4.26.0` | Đạt |
| 5 | `.claude/dev/chay-cong-windows_test.ps1` | `+3 / -3` | `L1207` (`$NepCaiDat`) `'cài Ruff 0.17.8 và in probe dương'`; `L1343` `'gate' = '2ac14592d704'`; `L1346` `'gate-registry' = 'ee363521ea67'`; giữ nguyên nợ nền `L1345` `'gate-ops' = '3382603e4cb1'` | Đạt |
| 6 | `ops/ci_duong_nhanh_test.py` | `+8 / -8` | Đúng `8` dòng `0.17.8` tại `L2289, 2323, 2629, 2688, 2730, 2820, 2904, 2911` (`UY_NHIEM`, `IF_BUOC_CHUAN`, `KHUNG_BUOC`, `RUN_BUOC_PACKET`) | Đạt |
| 7 | `.claude/hooks/pretooluse_guard_test.py` | `+9 / -9` | Đúng `9` dòng `0.17.8`/`0178` tại `L102, 110, 118, 121, 123, 366, 608, 613, 959`; đổi sạch `_ruff_01515_that` → `_ruff_0178_that` và `t44_thieu_Ruff_01515_lam_cong_do` → `t44_thieu_Ruff_0178_lam_cong_do` | Đạt |
| 8 | `.claude/dev/ci_dang_ky_test.py` | `+39 / -39` | Đúng `38` dòng `0.17.8` (`L455, 655, 871, 4037–4288`) + `L874` `BAM_GATE_REGISTRY = "04baa0e310ff9682467d727b89b0a7d9f599130c997aea57f9905d71edae7889"`; giữ nguyên `BAM_GATE_NHANH` (`L878`) | Đạt |
| 9 | `ops/tool_manager/khoa_cong_cu.json` | `+1 / -1` | `L13` mục `ruff`: `"pin": "0.17.8"`, `"approved_version": "0.17.8"`, `"verified": true`, `"evidence_ref": "wp1897-ruff-0.17.8-lint-and-guard"`, `"rationale"` khớp nguyên văn spec; 10 mục khác giữ nguyên | Đạt |
| 10 | `ops/tool_manager/test_khoa_thuc_te.py` | `+1 / -1` | `L20` `"ruff": (OK, "0.17.8")` | Đạt |

---

## 3. Nhật ký phép đo độc lập (Tách riêng `passed` / `failed` / `skipped` / `not_run` / `not_measured`)

> Tuân thủ `PROTOCOL_DA_PHIEN.md` §8.2: tách rõ **Ruff pin/probe contract** (đã đo đạt) khỏi **bare Ruff lint** (`not_measured` trong sandbox này vì không thực thi được `ruff 0.17.8`).

### 3.1 Các phép kiểm **`passed`** (có mã thoát thật và bằng chứng dương)

| # | Hạng mục & Phạm vi | Lệnh thực thi | `rc` | Bằng chứng dương |
|---|---|---|---|---|
| 1 | Git identity & diff hygiene | `git rev-parse HEAD`, `HEAD^{tree}`, `git diff --numstat base..head`, `git diff --check base..head`, `git status --porcelain --ignored` | `0` | `HEAD=155af4fcb4...`, `tree=c3ac3eee2b...`, `10` tệp `+71/-71`, `diff --check` rỗng, `status --porcelain --ignored` = `0` dòng |
| 2 | Vế âm A1 trên 10 tệp | `git grep -n -E '0\.15\.15\|01515' -- <10 tệp>` | `1` *(đạt vế âm)* | `0` dòng khớp |
| 3 | Phân loại lớp & băm write set | `ops/lease_publish.py::_tinh_lop_tu_write_set` + công thức `write_set_hash` | `0` | `write_set_hash=0cfee119d2e4...` khớp lease; `10/10` tệp = `sensitive` |
| 4 | **`actionlint` workflow (A4.1)** *(với `actionlint 1.7.7` + `shellcheck 0.11.0` trên `PATH`)* | `actionlint .github/workflows/ci.yml .github/workflows/ci-dot-bien-du.yml` | `0` | `0` lỗi, `0` cảnh báo. Phép làm ĐỎ trên bản sao tạm tại `scratch/mut_ci.yml` thêm khóa `invalid_top_level_key: true` → **`rc=1`** (`unexpected key "invalid_top_level_key" for "workflow" section`) |
| 5 | **Ruff pin/probe contract & cổng `ci_dang_ky_test`** *(KHÔNG phải bare Ruff lint)* | Gọi trực tiếp `bam_gate_registry(ci)`, `bam_gate_nhanh(ci)`, `loi_ruff_ci(ci_txt)`, `loi_vung_thiet_lap(ci)`, `loi_gate_nhanh(ci)`, `loi_env_registry(ci)`, `loi_workflow_dot_bien_du(dbd, ci)`, `loi_actionlint(WF_DOT_BIEN_DU)` + `21` ca `_phan_loai_cai_ruff` | `0` | `bam_gate_registry=04baa0e310ff9682467d727b89b0a7d9f599130c997aea57f9905d71edae7889` (MATCH); `bam_gate_nhanh=00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (MATCH); `loi_ruff_ci=([], 3)`; tất cả `loi_*` = `[]`; `_phan_loai_cai_ruff` **`21/21` OK**. 4 đột biến làm ĐỎ trong bộ nhớ (`ruff` trần, `ruff==0.15.15`, `ruff --help`, `ci-dot-bien-du` giữ `0.15.15`) đều bị bắt `True` |
| 6 | **`ops/ci_duong_nhanh_test.py` (cấu trúc không symlink)** | Gọi trực tiếp `t58_bang_uy_nhiem_phu_dung_buoc_bi_bo` và `y01..y16` | `0` | **`17/17` PASSED**, `0` failed. Phép làm ĐỎ đổi 1 khóa `UY_NHIEM` về `0.15.15` trong bộ nhớ → bị `t58` bắt `AssertionError` |
| 7 | **Bộ unittest `ops.tool_manager.*` (A2.1 / A3.1)** | `$env:PYTHONDONTWRITEBYTECODE='1'; python -B -m unittest ops.tool_manager.test_doi_chieu ops.tool_manager.test_danh_muc_khoa ops.tool_manager.test_khoa_thuc_te -v` | `0` | **`Ran 49 tests in 221.724s — OK`**, `0` failed, `0` skipped (`20 + 18 + 11 = 49` ca; toàn bộ **`60/60`** đột biến trong `test_khoa_thuc_te.A4.test_dot_bien` gồm `59` đột biến cấu trúc/cách ly + `1` đột biến `A3` đều bị `KILLED`) |
| 8 | Probe trực tiếp `danh_muc_khoa.py` | `python -B ops/tool_manager/danh_muc_khoa.py --catalog ops/cong_cu.yaml --lock ops/tool_manager/khoa_cong_cu.json --watch ops/tool_manager/theo_doi_nguon.json --now-utc 2026-12-25T07:00:00Z` | `0` | `watch_file_stale=False`, `11` hàng; mục `ruff`: `status="ok"`, `lock_pin="0.17.8"`, `approved_version="0.17.8"`, `latest_released="0.17.8"`, `verified=True` |
| 9 | **AST PowerShell (`pwsh 7.6.11`)** | `[System.Management.Automation.Language.Parser]::ParseFile(...)` trên `.claude/dev/chay-cong-windows.ps1` và `.claude/dev/chay-cong-windows_test.ps1` | `0` | `chay-cong-windows.ps1`: `0` lỗi (`4014` token); `chay-cong-windows_test.ps1`: `0` lỗi (`12571` token) |
| 10 | **Đối chiếu ghép cặp `Doc-DauVanCi` & `Doc-DichCi` (`base` vs `HEAD`)** | Chạy đúng thuật toán Python của `Doc-DauVanCi` và `Doc-DichCi` từ `chay-cong-windows_test.ps1` trên `git show base:.github/workflows/ci.yml` và `HEAD:.github/workflows/ci.yml` | `0` | Chỉ `gate` (`63dc12af15ef → 2ac14592d704`) và `gate-registry` (`25db60055731 → ee363521ea67`) đổi dấu vân và đã khớp 100% `$DauVanCi`; `gate-ops` giữ nguyên nợ nền (`pinned=3382603e4cb1` vs `actual=23ab765cb2b8` trên cả `base` lẫn `HEAD`, tập lệch `head == base == ['gate-ops']`, `0` hồi quy mới); `Doc-DichCi` xác nhận đủ 3 ghim `PyYAML==6.0.3`, `jsonschema==4.26.0`, `ruff==0.17.8` trong `chay-cong-windows.ps1` và tên bước `cài Ruff 0.17.8 và in probe dương` trong `$NepCaiDat` |
| 11 | **Kiểm `pretooluse_guard_test.py` (phần không cần nhị phân `ruff` thật)** | Gọi `t44_thieu_Ruff_0178_lam_cong_do(GUARD)` + thử shim `ruff.cmd` giả (`0.15.15` vs `0.17.8`) trong thư mục tạm `scratch/` | `0` | `t44` đạt `(True, 'PATH khong Ruff -> rc=4 · fail-closed=True')`; `_ruff_0178_that` từ chối `ruff 0.15.15` (`None`) và chấp nhận `ruff 0.17.8`; `0` tham chiếu sót tới `_ruff_01515_that` |
| 12 | Cú pháp Python trong bộ nhớ & `doctrine-scan` | `compile()` trên 4 tệp `.py` sửa đổi + `python -B .claude/dev/packet_loop.py doctrine-scan --root .` | `0` | `4/4` tệp `.py` hợp lệ cú pháp (không sinh `.pyc`); `doctrine-scan: sạch — đã quét 20 tệp, 0 chỗ chép doctrine` |
| 13 | **`shellcheck 0.11.0` đối chiếu ghép cặp `ops/codex_cloud_setup.sh`** | `shellcheck -s bash -` trên stdin của `base:ops/codex_cloud_setup.sh` vs `HEAD:ops/codex_cloud_setup.sh` | `1` *(cả 2 vế, delta=0)* | Đầu ra `base` và `HEAD` trùng nhau từng byte (`SC2143`/`SC2010` có sẵn ở `L28`; dòng sửa `L75` `ruff==0.17.8` sinh `0` cảnh báo mới) |
| 14 | Tự kiểm schema `verdict_lop.v1` | `python -B .claude/dev/packet_loop.py kiem-verdict <bản sao trùng byte trong scratch/ket-qua.json>` | `0` | `kiem-verdict HỢP LỆ: wp1897 ma-1 ket_luan=approve` (chạy ngay sau khi ghi tệp; xem ghi chú sandbox ở mục 5) |

### 3.2 `failed` / `skipped`

- **`failed`:** `0` phép kiểm thất bại do thay đổi của candidate. (Ghi chú minh bạch: `Doc-DauVanCi` ghi nhận nợ nền có sẵn ở `gate-ops`: `pinned=3382603e4cb1` vs `actual=23ab765cb2b8` trên cả `base` và `HEAD`, giữ nguyên theo mục tiêu 5 của `wp1897-r3.md`; `shellcheck` trên `ops/codex_cloud_setup.sh` trả `rc=1` giống hệt `base` tại `L28`, delta = `0`.)
- **`skipped`:** `0` ca bị `skipped` trong tất cả các bộ đã chạy (`49/49` `ops.tool_manager.*`, `17/17` `ops/ci_duong_nhanh_test.py` mục tiêu, `21/21` `_phan_loai_cai_ruff`).

### 3.3 `not_run` và `not_measured` (`chua_do_duoc`)

1. **Bare Ruff lint với `ruff 0.17.8` (`A2.5`) — `not_measured`:** trong Windows terminal sandbox, `ruff` không có trên `PATH`, còn nhị phân `C:\Users\ThangHD\tl-work\wp1897-exec1\venv-ruff\Scripts\ruff.exe` ngoài workspace bị sandbox từ chối thực thi (`PermissionError: [WinError 5] Access is denied`). Do đó chưa đo trực tiếp `ruff --version == "ruff 0.17.8"` và `ruff check --no-cache --select F,W` (delta so `base_sha` trên 4 tệp `.py` sửa đổi và `scripts/tl.py`) trong phiên này.
2. **Trọn bộ `.claude/hooks/pretooluse_guard_test.py` với `ruff 0.17.8` thật (`A2.4` / `A3.3`) — `not_measured`:** cùng nguyên nhân sandbox chặn truy cập `venv-ruff\Scripts\ruff.exe`; chỉ đo được `t44_thieu_Ruff_0178_lam_cong_do` và kiểm shim `_ruff_0178_that` (`0.15.15` bị chặn, `0.17.8` được nhận). Phần gọi `pretooluse_guard.py --kiem-bang .` với `ruff 0.17.8` thật cần lấy bằng chứng từ lượt chạy trên môi trường có `ruff 0.17.8` (Linux A2.4 / Windows A3.3).
3. **Bộ đột biến đầy đủ dài nhiều phút (`scripts/tl.py --selftest` và `ci_dang_ky_test.py phan_chung()`) — `not_run`:** không chạy theo đúng chỉ thị giới hạn thời gian và `--chup-workspace` của lượt `ma-1`; đã thay bằng kiểm chứng mục tiêu trực tiếp mọi hàm cổng và đột biến liên quan đến Ruff/workflow/registry.
4. **Các ca tạo symlink trong `ops/ci_duong_nhanh_test.py` — `not_run`:** phạm vi Linux-only trên CI (`.github/workflows/ci.yml:762`, `wp1897-r3.md` A3.4); trên Windows đã chạy trọn `17/17` ca cấu trúc không symlink (`t58`, `y01..y16`).
5. **Chạy trọn runner `.claude/dev/chay-cong-windows_test.ps1` ghép cặp trên Desktop (Py 3.12) & ASUS (Py 3.13) (`A3.5`) — `not_run`:** phiên này chỉ chạy AST `pwsh 7.6.11` và đối chiếu ghép cặp logic `Doc-DauVanCi`/`Doc-DichCi` (bản `pwsh` trong sandbox không nạp được module cmdlet chuẩn do chặn profile/path); phép đo ghép cặp M3(a)–(c) trên hai máy Windows và xin quyết định `E2` của chủ kho cho `K6` (nợ nền `t32` `gate-ops`) là nghĩa vụ riêng của A3 trước merge.
6. **`bash -n ops/codex_cloud_setup.sh` — `not_measured`:** trong Windows terminal sandbox, `C:\WINDOWS\system32\bash.exe` (WSL) trả `E_ACCESSDENIED` còn Git Bash trả `rc=3221225794` (`ops/bash_nen.py::tim_bash()` trả `None`). Đã bù bằng đối chiếu ghép cặp `shellcheck 0.11.0 -s bash -` trên `base` vs `HEAD` (đầu ra giống hệt từng byte, delta = `0`).
7. **PR CI trực tiếp trên GitHub (`ci.yml`, `lease-pr.yml`, `launcher-windows.yml`, `ci-dot-bien-du.yml` `full_mutant_audit`) (`A4.2` / `A4.3`) — `not_run`:** ngoài phạm vi review mã cục bộ offline; bắt buộc xác minh đủ trên exact head SHA `155af4fcb4ff33205b87318b7bfe276897d3a947` trước bỏ draft/merge (`ADR-0060` M6, M9).
8. **Tính trực tiếp SHA-256 trên đĩa của `wp1897-r3.md` và chạy `kiem-verdict` trực tiếp lên đường dẫn `wp1897-runs-ma1\5206b512\ket-qua.json` từ tiến trình Python trong sandbox — `not_measured` trong sandbox:** tiến trình shell bị sandbox trả `PermissionError` khi mở tệp ngoài workspace (`wp1897-bundle-ma1`, `wp1897-runs-ma1`); nội dung `wp1897-r3.md`, `wp1897-r3-g1-claude.yaml`, `diff_base_to_h1.patch` đã được đọc toàn văn qua công cụ `read_file`, và `ket-qua.json` đã được xác thực `rc=0` bằng `packet_loop.py kiem-verdict` trên bản sao trùng byte đặt trong `scratch/ket-qua.json` rồi đọc lại xác nhận khớp nguyên văn.

---

## 4. Bảng lớp (`ADR-0068` Q1 & `PROTOCOL_DA_PHIEN.md` §8.3)

Lượt `ma-1` là **lượt đầu tiên** (`luot: 1`, `doi_chieu: []`), ghi nhận **`0` finding P0–P3 mở** (`0` lớp mở, `0` biểu hiện). Do đó, theo luật nội tại của `verdict_lop.v1` (`.claude/dev/packet_loop.py:7703`), `findings: []` và `bang_lop: []` trong tệp JSON `ket-qua.json`.

Bảng tổng hợp các miền/lớp rủi ro đã quét trên toàn ứng viên `155af4fcb4ff33205b87318b7bfe276897d3a947`:

| Lớp đã quét (`audit_area`) | Finding IDs | Mức cao nhất còn mở | Trạng thái quét | Tóm tắt bằng chứng & giới hạn |
|---|---|---|---|---|
| `write-set-va-ve-sinh-diff` | `[]` | `None` | Sạch (`0` finding) | Đúng `10/10` tệp write set, `+71/-71 <= 150` (`nang_tran`), `0` tệp lease trên nhánh mã, UTF-8 không BOM, LF, `git diff --check rc=0`, `write_set_hash` khớp lease |
| `dong-bo-phien-ban-ruff-a1` | `[]` | `None` | Sạch (`0` finding) | `0` dòng `0.15.15\|01515` trên `10/10` tệp; đếm dương khớp đủ `10/10` mục tiêu; toàn kho chỉ còn `8` dòng ở 2 mock fixture ngoài phạm vi đã khai |
| `hop-dong-workflow-ci-va-ruff-pin-probe` | `[]` | `None` | Sạch (`0` finding) | `actionlint 1.7.7` (+ `shellcheck 0.11.0`) `rc=0`; `bam_gate_registry`/`bam_gate_nhanh`/`loi_ruff_ci`/`loi_vung_thiet_lap`/`loi_workflow_dot_bien_du` sạch; `ci_duong_nhanh_test` `17/17` OK; 5 đột biến làm ĐỎ đều bị bắt |
| `guong-windows-ps1-va-ast` | `[]` | `None` | Sạch (`0` finding) | `pwsh 7.6.11` AST `0` lỗi cả 2 `.ps1`; ghép cặp `Doc-DauVanCi` `gate`/`gate-registry` khớp 100% và giữ nguyên nợ nền `gate-ops` (`0` hồi quy mới); `Doc-DichCi` đủ 3 ghim & `$NepCaiDat` |
| `so-khoa-tool-manager-va-dot-bien` | `[]` | `None` | Sạch (`0` finding) | `49/49` ca unittest `ops.tool_manager.*` OK (`0` skipped, `60/60` đột biến A4 killed); `danh_muc_khoa.py` trả `ruff: ok` tại `0.17.8` |
| `cong-guard-hook-va-chua-do-duoc` | `[]` | `None` | Sạch phần đo được (`0` finding) | `t44_thieu_Ruff_0178_lam_cong_do` đạt; shim `_ruff_0178_that` chặn `0.15.15` / nhận `0.17.8`; bare Ruff lint & `pretooluse_guard_test` trọn bộ với `ruff 0.17.8` thật ghi `not_measured` ở mục 3.3 |

---

## 5. Lưu ý bắt buộc trước khi bỏ draft / merge (`ADR-0060`)

Verdict `approve` của lượt review mã cục bộ `ma-1` xác nhận **nội dung diff trên `155af4fcb4ff33205b87318b7bfe276897d3a947` sạch và khớp đặc tả `wp1897-r3.md`**, nhưng **không** tự tạo điều kiện merge hay quyền merge. Trước khi bỏ draft/merge vẫn cần hoàn tất các cổng ngoài phiên review cục bộ này:

1. **A2.4 / A2.5 trên môi trường có `ruff 0.17.8` thật:** bằng chứng bare Ruff lint (`delta=0`) và `pretooluse_guard_test.py` với `ruff 0.17.8` thật trên `PATH` + `ci_dang_ky_test.py` trọn bộ.
2. **A3 (`windows: required`, `ADR-0060` M3(a)–(c)):** chạy ghép cặp trên Desktop (Py 3.12) & ASUS (Py 3.13) và xin quyết định **`E2`** của chủ kho `@ducthangho` cho cổng **`K6`** (nợ nền `t32` `gate-ops` thuộc tệp `chay-cong-windows_test.ps1` trong `write_set`).
3. **A4 (`ADR-0060` M6, M9 / `K7`):** CI PR xanh đủ trên exact head SHA `155af4fcb4ff33205b87318b7bfe276897d3a947` + `full_mutant_audit` (`ci-dot-bien-du.yml`) xanh trên cùng SHA (hoặc dòng miễn `E2` hợp lệ của chủ kho).
4. **Thẩm quyền `E5` (`ADR-0060` M7 / `ADR-0067`):** chủ kho `@ducthangho` duyệt merge neo exact SHA `155af4fcb4ff33205b87318b7bfe276897d3a947`.
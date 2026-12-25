# Báo cáo Review Đặc tả Độc lập — `wp1897` r1 (Lượt 1 — `dac_ta-1`)

## 1. Thông tin định danh, preflight và môi trường đo

| Trường | Giá trị đo trực tiếp |
|---|---|
| Packet / Issue / Pha | `wp1897` · `revision: 1` · Issue `#1897` · Pha `B2b-1` của Mission `#1814` (`ruff 0.15.15 → 0.17.8`) |
| Loại / Lượt review | `dac_ta-1` (lượt 1 — `doi_chieu: []`) |
| Tệp đặc tả được review | `C:\Users\ThangHD\tl-work\wp1897-bundle-d1b\wp1897-r1.md` |
| `spec_sha256` (đo trực tiếp) | `c46f4bc93f4ebf08066d581ccaa859158940751c43c887eb0739c233ccb16ac5` (UTF-8, LF, không BOM — khớp chỉ thị) |
| Repo clone chỉ-đọc | `C:\Users\ThangHD\tl-work\wp1897-review` |
| Exact `base_sha` (`HEAD`) | `9e72107b9b027d2e367b0bed6ae0238a442b4428` (khớp đặc tả và chỉ thị) |
| Exact `HEAD^{tree}` | `d6a3adec2952c433057740ef03a90397a1e0418d` (khớp đặc tả và chỉ thị) |
| `immutable_acceptance_baseline` (`B0`) | `30866b0807c382ffc6df4141e51f3938b1680bb0` (`git cat-file -t` = `commit`, `rc=0`) |
| Trạng thái worktree đầu/cuối | `git -C C:\Users\ThangHD\tl-work\wp1897-review status --porcelain --ignored` = `0` dòng (chỉ đọc; mọi bản sao tạm đặt trong `wp1897-bundle-d1b` và đã dọn) |
| Thời điểm UTC | `2026-12-24T20:18:29Z` |
| Reviewer identity | `provider: google_antigravity` · `model_family: gemini` · `execution_surface: antigravity` · `transport: machine/local` |
| Môi trường đo | Windows (`C:\Program Files\Python312\python.exe -B`, `PYTHONDONTWRITEBYTECODE=1`, sandbox không mạng LIVE); `actionlint 1.7.7` có mặt; `pwsh 7` có mặt (AST parser khả dụng; module cmdlet bị hạn chế trong sandbox); `ruff` không cài trên `PATH` của máy đo |
| Kết luận (`ket_luan`) | **`changes_requested`** (`2` P1, `4` P2, `1` P3 — tổng `7` finding thuộc `4` lớp mở; `0` P0) |

---

## 2. Chốt phân loại Review Class và Windows (`ADR-0060` M3)

- **Review Class:** `sensitive` — xác minh trực tiếp bằng `ops/lease_publish.py::_tinh_lop_tu_write_set(ws10)` trên `master@9e72107b9b02`: trả `'sensitive'` (cả 10/10 tệp khi phân loại đơn lẻ đều trả `'sensitive'`). Đặc tả khai `review_class: sensitive` — **ĐẠT**.
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
  1. Bước 1 (làn lưu trữ M8): không khớp.
  2. Bước 2 (`*.ps1`, `*.sh`, `.claude/dev/**`, `.github/workflows/**`, và đặc tả khai `windows: required`): **KHỚP → dừng tại bước 2 ⇒ `windows: required`**. Đặc tả khai `windows: required` — **ĐẠT** (tuy nhiên A3 chưa đáp ứng hợp đồng đo ghép cặp M3(a)–(c), xem `wp1897-r1-d1-f05`).

---

## 3. Kết quả kiểm tra chi tiết từng hạng mục bắt buộc

### 3.1. Tuân thủ `ADR-0053`, `ADR-0055`, `ADR-0069`, `ADR-0067` và `soan-spec/SKILL.md`

| Hạng mục | Kết quả đo | Trạng thái |
|---|---|---|
| Dòng khai `ADR-0055` | Đúng 1 dòng khớp `^tran_loi_goi_codex: ADR-0055@([0-9a-f]{40})$` với OID `d2e3052d479d140b7e7b91df41ec4914fab7d544` (`Merge pull request #926`); `0` dòng `ADR-0052`. Phép đo 1 (`L:path`): `rc=0`; phép đo 2 (`L^1:path`): `rc=128`; phép đo 3 (`rev-list --first-parent origin/master` trên clone không shallow): `CHƯA ĐO ĐƯỢC` vì clone kiểm chứng là shallow (`shallow=true`, 27 commit first-parent). | ĐẠT (phép đo 1–2; phép đo 3 `CHƯA ĐO ĐƯỢC` do shallow clone) |
| Dòng khai `ADR-0053` | Đúng 1 dòng khớp `^tran_kich_thuoc_sensitive: ADR-0053@([0-9a-f]{40})$` với OID `8ab100793df9831505f495543a74044b91c2c9ab` (`Merge pull request #791`). Phép đo 1 (`L:path`): `rc=0`; phép đo 2 (`L^1:path`): `rc=128`; phép đo 3: `CHƯA ĐO ĐƯỢC` (shallow clone). | ĐẠT (phép đo 1–2; phép đo 3 `CHƯA ĐO ĐƯỢC`) |
| Dòng khai `ADR-0069` | Đúng 1 dòng `tran_dung_som: ADR-0069` đứng riêng dưới hai dòng khai trần. Mục `## Chặn` dẫn đúng mốc 3, 4 (`xet_lai_cach_lam`), mốc 5 và hai chuyển tiếp `< 50%` dừng cứng tách theo Q3 mục 2 ghi sổ `khac`. `ADR-0069` Q3 cấm `nang_tran` *"trên bốn trục của Q2"*, không thay trục kích thước `ADR-0053`. | ĐẠT hình thức |
| Khối `nang_tran` (`ADR-0053`) | Đủ 4 khóa `ai_nang` (`ducthangho`), `can_cu`, `tran_cu`, `tran_moi`. **NHƯNG nội dung `can_cu` SAI thực tế cơ chế khóa chéo CI** (chỉ 5 tệp thực sự khóa chéo bởi CI GitHub `<= 6` tệp trần `ADR-0053`; 5 tệp còn lại không bị CI khóa chéo nguyên tử với `ci.yml` — xem `wp1897-r1-d1-f02`), và số dòng `+69/-69` chưa tính 2 dòng `$DauVanCi` bị bỏ sót (`+71/-71`). | **KHÔNG ĐẠT (`P1` — `f02`)** |
| Mã thẩm quyền `ADR-0067` & mục bắt buộc `soan-spec/SKILL.md` | Gộp xin duyệt `nang_tran` vào `E5` (thực tế bảng chuyển tiếp `ADR-0067` xếp *Nâng trần* là **`E2`**); thiếu mục `pham_vi_e` (L7) và `chua_do_duoc` (`soan-spec` mục 4). | **KHÔNG ĐẠT (`P2` — `f03`)** |

### 3.2. Quét toàn kho `master@9e72107b9b02` cho `0.15.15`, `01515`, `cài Ruff`, `BAM_GATE_*` và mọi tệp nhắc `ruff`

- **Quét `git grep -n -E '0\.15\.15|01515'` toàn kho (tổng `2.538` dòng, gồm `1.142` tệp lịch sử dưới `ops/{reviews,land,specs,acceptance,issues,evidence}/`):**
  - Ngoài vùng lịch sử, chỉ tồn tại đúng **`12` tệp**: đúng `10` tệp trong write set + đúng `2` tệp loại trừ (`.claude/dev/launcher_test.py` và `ops/cloud_agent_creds_test.py`).
  - Không có bất kỳ tệp sống/thực thi/test/CI/doc nào khác (`CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, `SKILL.md`, `README.md`, `docs/`, `references/`, `.claude/skills/`, `.agents/skills/`, `.githooks/`, `scripts/`, `.github/checks/`) chứa `0.15.15` hoặc `01515`.
- **Xác minh 2 tệp loại trừ và cơ chế đọc động:**
  - `.claude/dev/launcher_test.py`: 6 dòng chứa `0.15.15` nằm tại đúng đoạn trích dẫn `10919–11128` (`10919, 11010, 11098, 11099, 11111, 11128`), thuộc hàm mock `_r1474_chay_khoi` tự dựng `ci.yml` giả trong thư mục tạm. Riêng ca đọc `ci.yml` thật `r1474_cau_truc_hook_ban_ke_ci_that` (`L11231`) kiểm `len(set(re.findall(r"ruff==[0-9]+\.[0-9]+\.[0-9]+", ci))) == 1` — tự tương thích khi `ci.yml` đồng bộ lên `0.17.8`.
  - `ops/cloud_agent_creds_test.py`: 2 dòng (`918, 919`), tự dựng `ci.yml` giả và `pygia` giả trong thư mục tạm — không đọc `ci.yml` thật.
  - `.claude/hooks/session-start.sh:588`: trích động `ruff==[0-9]+\.[0-9]+\.[0-9]+` từ `.github/workflows/ci.yml` — tự tương thích.
  - `t44_thieu_Ruff_01515_lam_cong_do` và `_ruff_01515_that`: chỉ xuất hiện nội bộ `.claude/hooks/pretooluse_guard_test.py` (`5` dòng).
  - **Kết luận độ phủ tệp ngoài write set:** **KHÔNG bỏ sót tệp sống nào ngoài 10 tệp write set.** Tuy nhiên **BỎ SÓT 2 dòng dấu vân job `$DauVanCi` ngay bên trong tệp số 5 (`.claude/dev/chay-cong-windows_test.ps1:1343, 1346`)** — xem `wp1897-r1-d1-f01`.

### 3.3. Kiểm chứng trực tiếp `bam_gate_registry()`, `bam_gate_nhanh()`, `Doc-DauVanCi`, `loi_ruff_ci()`, `actionlint`, `ci_duong_nhanh_test` và `tool_manager`

Chạy kiểm chứng trên bản sao trong bộ nhớ / thư mục tạm thuộc `wp1897-bundle-d1b` (không sửa bất kỳ byte nào trong `wp1897-review`):

| Phép kiểm | Kết quả nền (`master@9e72107b9b02`) | Kết quả bản vá mô phỏng (`0.15.15 → 0.17.8`) | Đối chiếu đặc tả |
|---|---|---|---|
| `ci_dang_ky_test.bam_gate_registry(ci)` | `3a7d54b26d667dab3d3dbc10cb98eb6697d42e12e903b65252736b55ab90abe2` (khớp hằng) | `04baa0e310ff9682467d727b89b0a7d9f599130c997aea57f9905d71edae7889` | **KHỚP 100%** với `wp1897-r1.md:48` |
| `ci_dang_ky_test.bam_gate_nhanh(ci)` | `00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (khớp hằng) | `00fcbf572255b6279934b41cc7982054a318873277133c0f6fe927225937a912` (giữ nguyên) | **KHỚP 100%** với `wp1897-r1.md:48` |
| `ci_dang_ky_test.loi_ruff_ci(ci)` | `([], 3)` | Với mã chưa đổi pin: đỏ đúng 3 chốt trên `['gate', 'gate-registry']` | Xác nhận ràng buộc khóa chặt |
| `ci_dang_ky_test.loi_workflow_dot_bien_du(dbd, ci)` | `[]` | Cả hai cùng `0.17.8` ⇒ `[]`; chỉ `ci.yml` đổi còn `dbd` giữ `0.15.15` ⇒ ĐỎ (`bước lệch gate-registry của ci.yml`) | Xác nhận khóa chéo `ci.yml ↔ ci-dot-bien-du.yml` |
| `loi_g5_workflow`, `loi_env_registry`, `loi_vung_thiet_lap`, `loi_gate_nhanh`, `loi_ci_dispatch_windows` | Đạt | Đều đạt (`[]` / `([], 3)`) khi cập nhật `LENH_REGISTRY` + `BAM_GATE_REGISTRY` | Khớp |
| `ops/ci_duong_nhanh_test.py` (`t58`, `y01..y16`, 18 ca) | — | **18/18 ca `rc=0`** sau thay 8 dòng `0.15.15 → 0.17.8` | Khớp 8 dòng trích dẫn |
| `actionlint 1.7.7` trên `ci.yml` và `ci-dot-bien-du.yml` bản vá | — | Cả hai **`rc=0`**, `0` cảnh báo/lỗi | Khớp |
| `ops.tool_manager.test_khoa_thuc_te` (`A1`, `A2`, `A3`) | — | **10/10 test `OK`, `rc=0`** với dòng 13 `khoa_cong_cu.json` và dòng 20 `test_khoa_thuc_te.py` của đặc tả | Khớp |
| **`Doc-DauVanCi` trong `chay-cong-windows_test.ps1`** | `gate=63dc12af15ef`, `gate-registry=25db60055731`, **`gate-ops=23ab765cb2b8` (LỆCH sẵn với `3382603e4cb1` trên `master`)** | **`gate=2ac14592d704` (ĐỔI!)**, **`gate-registry=ee363521ea67` (ĐỔI!)**, `gate-ops=23ab765cb2b8` (lệch nền) | **SAI SÓT NGHIÊM TRỌNG (`P1` — `f01`)** |

### 3.4. Đối chiếu từng số dòng trích dẫn trong 10 tệp write set

| # | Tệp | Dòng đặc tả ghi | Khớp `0.15.15`/`01515`/`BAM` | EOL / BOM | Ghi chú |
|---|---|---|---|---|---|
| 1 | `.github/workflows/ci.yml` | `6` (`193, 196, 207, 1085, 1108, 1111`) | 6/6 khớp chính xác | LF / không BOM | Đủ |
| 2 | `.github/workflows/ci-dot-bien-du.yml` | `2` (`82, 84`) | 2/2 khớp chính xác | LF / không BOM | Đủ |
| 3 | `ops/codex_cloud_setup.sh` | `1` (`75`) | 1/1 khớp chính xác | LF / không BOM | Đủ (không bị CI khóa chéo) |
| 4 | `.claude/dev/chay-cong-windows.ps1` | `1` (`382`) | 1/1 khớp chính xác | LF / không BOM | Đủ |
| 5 | `.claude/dev/chay-cong-windows_test.ps1` | `1` (`1207`) | 1/1 khớp `$NepCaiDat`, **THIẾU `L1343` và `L1346` (`$DauVanCi`)** | LF / không BOM | **Thiếu 2 dòng (`f01`); nền sẵn lệch `gate-ops` `L1345`** |
| 6 | `ops/ci_duong_nhanh_test.py` | `8` (`2289, 2323, 2629, 2688, 2730, 2820, 2904, 2911`) | 8/8 khớp chính xác | LF / không BOM | Đủ (`18/18` ca `t58` + `y01..y16` đạt `rc=0`) |
| 7 | `.claude/hooks/pretooluse_guard_test.py` | `9` (`102, 110, 118, 121, 123, 366, 608, 613, 959`) | 9/9 khớp chính xác | LF / không BOM | Đủ |
| 8 | `.claude/dev/ci_dang_ky_test.py` | `39` (`454, 654, 870, 873, 4036, 4039, 4040, 4045, 4062, 4063, 4064, 4066, 4069, 4083, 4087-4093, 4095-4099, 4116-4118, 4124, 4136, 4137, 4139, 4140, 4146, 4151, 4200, 4284, 4287`) | 39/39 khớp chính xác (`38` dòng `0.15.15` + `L873` `BAM_GATE_REGISTRY`) | LF / không BOM | Đủ (các mẫu âm `0.15.14`/`>=0.16` vẫn hợp lệ) |
| 9 | `ops/tool_manager/khoa_cong_cu.json` | `1` (`13`) | 1/1 khớp chính xác (giữ nguyên `10` mục còn lại) | LF / không BOM | Đủ (không bị CI khóa chéo) |
| 10 | `ops/tool_manager/test_khoa_thuc_te.py` | `1` (`20`) | 1/1 khớp chính xác | LF / không BOM | Đủ (không bị CI khóa chéo) |

---

## 4. Danh sách chi tiết các Finding (`wp1897-r1-d1-f01` → `wp1897-r1-d1-f07`)

### `wp1897-r1-d1-f01` — **P1** · Lớp: `thieu-cap-nhat-dau-van-chay-cong-windows`
- **Vị trí đặc tả:** `wp1897-r1.md:27, 40, 45, 66`.
- **Mô tả:** Đặc tả khai `.claude/dev/chay-cong-windows_test.ps1` chỉ cần sửa `1` dòng (`L1207` `$NepCaiDat`) và tổng diff toàn packet là `69` dòng, nhưng **bỏ sót hoàn toàn bảng dấu vân job `$DauVanCi` tại `L1343` và `L1346`** (do ca `t32` / `Tim-ThieuGuong` / `Doc-DauVanCi` kiểm tra toàn bộ cấu trúc và thân `run:` của từng job `ci.yml`). Đồng thời đặc tả chưa phát hiện nợ nền có sẵn của chính ca `t32` trên `master@9e72107b9b02` ở job `gate-ops`.
- **Bằng chứng tự đo trên `master@9e72107b9b02`:**
  - Trích nguyên văn mã Python của `Doc-DauVanCi` (`.claude/dev/chay-cong-windows_test.ps1:1302-1317`) chạy trên `.github/workflows/ci.yml`:
    - Trước vá (`master@9e72107b9b02`): `'gate' = '63dc12af15ef'` (khớp `L1343`), `'gate-registry' = '25db60055731'` (khớp `L1346`), **`'gate-ops' = '23ab765cb2b8'`** (ĐÃ LỆCH sẵn với `L1345` `'3382603e4cb1'`).
    - Sau vá `0.15.15 → 0.17.8` trên `ci.yml`: `'gate'` đổi sang **`'2ac14592d704'`**, `'gate-registry'` đổi sang **`'ee363521ea67'`**.
  - Trích nguyên văn mã Python của `Doc-DichCi` (`L1211-1255`) trên `master@9e72107b9b02`: phát bước `'don-ref selftest (chốt xoá ref)\tops/don_ref_chot_test.sh\t'` (thêm vào `ci.yml:822-825` từ PR #1597), trong khi `.claude/dev/chay-cong-windows.ps1` có `0` tham chiếu `don_ref_chot_test` và `0` dòng `KHÔNG CHẠY` cho bước này.
- **Tác động:**
  1. Nếu Executor làm đúng đặc tả (chỉ sửa `L1207`), ca `t32` sinh **2 hồi quy mới** (`gate` và `gate-registry`).
  2. Dù có bổ sung cập nhật `L1343` và `L1346`, chạy trọn `chay-cong-windows_test.ps1` vẫn trả `rc≠0` vì nợ nền `gate-ops` (`don-ref selftest`), khiến tiêu chí A3 (`chay-cong-windows_test.ps1` `rc=0`) **không thể đạt**.
- **Hướng khắc phục:**
  1. Trong mục Yêu cầu 1.5 (`.claude/dev/chay-cong-windows_test.ps1`), bổ sung cập nhật `$DauVanCi` tại `L1343` (`'gate' = '2ac14592d704'`) và `L1346` (`'gate-registry' = 'ee363521ea67'`), cập nhật số dòng sửa của tệp này thành `3` dòng (`1207, 1343, 1346`) và tổng dòng sửa thành `71` dòng (nếu giữ gói 10 tệp).
  2. Khai tường minh nợ nền `gate-ops` (`don-ref selftest`) của `t32` trên `master@9e72107b9b02` và nêu rõ cách xử lý trong A3 theo `ADR-0060` M3(b)/(c) (đo ghép cặp `base` vs `candidate`, xác nhận `gate`/`gate-registry` hết lệch và chỉ còn đúng nợ nền `gate-ops` — không tự sửa `gate-ops` ngoài phạm vi `ruff`, hoặc nếu muốn đóng nợ nền `gate-ops` thì mở packet riêng / xin quyết định rõ ràng).

---

### `wp1897-r1-d1-f02` — **P1** · Lớp: `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te`
- **Vị trí đặc tả:** `wp1897-r1.md:23-30` (khối `nang_tran`).
- **Mô tả:** Khối `nang_tran.can_cu` (`ADR-0053`) khẳng định sai cơ chế kỹ thuật khi gom cả 10 tệp dưới lý do *"các cổng CI khóa chéo nguyên tử nhau trong cùng một lượt PR: ... .claude/dev/chay-cong-windows_test.ps1 (...), cùng ops/tool_manager/khoa_cong_cu.json và test_khoa_thuc_te.py. Tách nhỏ dưới 6 tệp sẽ làm đỏ CI ngay ở lát cắt đầu."*
- **Bằng chứng tự đo trên `master@9e72107b9b02`:**
  - **Tập lõi thực sự khóa chéo nguyên tử bởi CI GitHub chỉ gồm đúng `5` tệp (`<= 6` tệp trần `ADR-0053`):**
    1. `.github/workflows/ci.yml`
    2. `.github/workflows/ci-dot-bien-du.yml` (`ci_dang_ky_test.py::loi_workflow_dot_bien_du`)
    3. `.claude/dev/ci_dang_ky_test.py` (`loi_ruff_ci`, `LENH_REGISTRY`, `BAM_GATE_REGISTRY`)
    4. `ops/ci_duong_nhanh_test.py` (`UY_NHIEM`, `IF_BUOC_CHUAN`, `KHUNG_BUOC`, `RUN_BUOC_PACKET`)
    5. `.claude/hooks/pretooluse_guard_test.py` (chạy dưới `gate-registry` với `ruff==0.17.8`)
  - **Năm tệp còn lại KHÔNG bị bất kỳ cổng CI GitHub nào khóa chéo với `ci.yml`:**
    - `ops/codex_cloud_setup.sh`: `ops/codex_cloud_setup_test.py` không đọc/kiểm bản ghim `ruff` (`0` dòng nhắc `ruff`/`0.15.15`).
    - `ops/tool_manager/khoa_cong_cu.json` và `ops/tool_manager/test_khoa_thuc_te.py`: `test_khoa_thuc_te.py:3-4` khai rõ *"KHÔNG phân tích chuỗi `run:`, `cai.lenh` hay tệp .sh/.ps1"*, và bộ `ops/tool_manager/*` hiện không có trong `ci.yml` hay `ci_dang_ky_test.py::DANG_KY` (`0` tham chiếu). Hai tệp này chỉ khóa chéo **lẫn nhau** (`2` tệp).
    - `.claude/dev/chay-cong-windows.ps1` và `.claude/dev/chay-cong-windows_test.ps1`: có `0` lời gọi từ mọi workflow `.github/workflows/*.yml` và `ci_dang_ky_test.py` (chỉ chạy tay cục bộ trên Windows).
  - Do đó, **hoàn toàn có thể tách thành 2 packet sạch `<= 6` tệp** không cần `nang_tran` (Lát 1: `5` tệp lõi CI; Lát 2: `5` tệp script/lock/test đồng bộ; hoặc Lát 1 gồm `5` tệp lõi CI + `chay-cong-windows.ps1` = `6` tệp `<= 6`).
- **Hướng khắc phục (chọn 1 trong 2 đường minh bạch theo `ADR-0053`):**
  - **Đường A (khuyến nghị tuân trần gốc `ADR-0053`):** Tách thành 2 packet `<= 6` tệp (`wp1897` giữ 5 tệp lõi CI, hoặc 6 tệp gồm `chay-cong-windows.ps1`; packet kế nhiệm cập nhật 4–5 tệp còn lại), bỏ khối `nang_tran`.
  - **Đường B (nếu chủ kho vẫn muốn gom nguyên tử 10 tệp trong 1 PR):** Sửa `nang_tran.can_cu` nêu đúng sự thật cơ chế (lõi CI bắt buộc là 5 tệp; 5 tệp còn lại gom cùng để tránh cửa sổ drift tạm giữa `ci.yml` với runner Windows local `chay-cong-windows*.ps1`, Codex Cloud `codex_cloud_setup.sh` và sổ khóa `khoa_cong_cu.json`), đồng thời sửa số dòng dự kiến thành `~71` dòng (`+71/-71`, ghi rõ đây là ước lượng theo vị trí dòng trên `base_sha`).

---

### `wp1897-r1-d1-f03` — **P2** · Lớp: `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te`
- **Vị trí đặc tả:** `wp1897-r1.md:17, 75` và cấu trúc tổng thể đặc tả.
- **Mô tả:**
  1. Gán sai mã danh sách đóng `ADR-0067`: đặc tả viết *"xin quyết định `E5` (gồm duyệt `nang_tran` `ADR-0053`) + cấp lease"*. Theo `ADR-0067` (bảng E1–E5 và bảng chuyển tiếp), xin **nâng trần** mang mã **`E2`** (chạm trần cứng / thiếu quyền), còn **`E5`** là *đổi chính thẩm quyền* (sửa danh sách E1–E5, `NGUOI_CO_THAM_QUYEN`, mã cổng cấp lease/merge, hoặc ADR-0067).
  2. Thiếu hai mục bắt buộc của `.claude/skills/soan-spec/SKILL.md` (L7 và mục 4): **`pham_vi_e`** (khai tường minh có chạm `E4`/`E5` hay không; nếu fail-closed coi sửa `.github/workflows/ci.yml` là chạm/không rõ `E5` thì nêu rõ lý do tách riêng khỏi `E2` của `nang_tran` và `E2` của cấp lease khi cổng chưa đổi theo bảng chuyển tiếp `ADR-0067`) và **`chua_do_duoc`**.
- **Hướng khắc phục:** Bổ sung mục `pham_vi_e` và `chua_do_duoc` theo `soan-spec/SKILL.md` mục 4; tách đúng mã `E2` cho `nang_tran` (nếu giữ đường B) và lý do fail-closed cho `E5` (nếu áp cho `.github/workflows/ci.yml`).

---

### `wp1897-r1-d1-f04` — **P2** · Lớp: `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc`
- **Vị trí đặc tả:** `wp1897-r1.md:67` (A4).
- **Mô tả:** Tiêu chí A4 có 3 lỗi/thiếu sót đối với cổng CI bắt buộc của kho:
  1. **Bỏ sót `full_mutant_audit` (`.github/workflows/ci-dot-bien-du.yml`) bắt buộc theo `ADR-0060` M9 và `packet_loop.py kiem-merge` K7:** Write set chạm cả ba vùng kích hoạt M9 (`.claude/dev/**`, `ops/**/*.py`, `.github/workflows/**`) và chính `.github/workflows/ci-dot-bien-du.yml` nằm trong write set — không chạy `ci-dot-bien-du.yml` (hoặc không có miễn `full_mutant_audit: <head> mien` từ chủ kho) thì K7 chặn merge, và tệp workflow thứ hai trong write set không có lượt chạy thật.
  2. **Sai số đếm job và bỏ sót `launcher-windows.yml`:** A4 nêu `"đủ toàn bộ 39 job cổng của kho"` cho `.github/workflows/ci.yml` + `lease-pr.yml`. Đo trực tiếp trên `ci.yml` + `lease-pr.yml` + `launcher-windows.yml`:
     - `39 job` chỉ là số job của `ci.yml` khi chạy **thuần `ubuntu-latest`** (`1+1+8+1+1+8+1+1+16+1 = 39`, do diff chạm `ci.yml` nên `packet_loop != bo_qua`); cộng `lease-pr.yml` (`1`) là `40`.
     - Với `windows: required` (gắn nhãn `windows` hoặc `workflow_dispatch` 2 nền): `ci.yml` mở rộng thành **`69 job`** (`1+2+9+1+2+16+2+2+32+2 = 69`), **cộng thêm `launcher-windows.yml`** (`paths: ['.claude/dev/**']`, bắn khi có nhãn `windows`: `2 job`), cộng `lease-pr.yml` (`1 job`) = **`72 job`**.
  3. **Ghi `"kiểm actionlint (nếu có sẵn)"` không fail-close:** trái nguyên tắc kho (`CLAUDE.md`, `ci_dang_ky_test.py::loi_actionlint`) — thiếu công cụ phải ghi `KHÔNG ĐO ĐƯỢC` và chặn, không bỏ qua êm.
- **Hướng khắc phục:** Sửa A4 yêu cầu tường minh: (a) `actionlint` bắt buộc trên `ci.yml` và `ci-dot-bien-du.yml` (thiếu công cụ ⇒ `KHÔNG ĐO ĐƯỢC`, không pass); (b) ghi rõ số job theo từng chế độ nền của `ci.yml` (`39` Ubuntu-only / `69` hai nền), `lease-pr.yml` (`1`) và `launcher-windows.yml` (`2` khi có nhãn `windows`); (c) bắt buộc `ci-dot-bien-du.yml` (`full_mutant_audit`, `ADR-0060` M9 / `kiem-merge` K7) trên exact head SHA hoặc dòng miễn hợp lệ của chủ kho.

---

### `wp1897-r1-d1-f05` — **P2** · Lớp: `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc`
- **Vị trí đặc tả:** `wp1897-r1.md:66` (A3).
- **Mô tả:** Tiêu chí A3 cho kiểm thử Windows (`windows: required`) thiếu tính tương thích hợp đồng `ADR-0060` M3 và có rủi ro bất khả thi trên nền Windows:
  1. Không yêu cầu đo **ghép cặp SHA nền (`base`) và ứng viên (`candidate`) trong cùng một lệnh trên cùng máy Windows** kèm danh sách test ID theo `ADR-0060` M3(a)–(c).
  2. **Bỏ sót `.claude/hooks/pretooluse_guard_test.py`** khỏi A3 dù tệp nằm trong write set và có đường kiểm Windows riêng (`os.name == "nt"`, `MOI_WINDOWS`).
  3. Yêu cầu chạy trọn **`ops/ci_duong_nhanh_test.py` (`rc=0`, `0` skipped)** trên cả `Desktop` lẫn `ASUS`, trong khi `ci.yml:765` chạy bước này với **`if: runner.os == 'Linux'`** (`chay-cong-windows.ps1:692` khai `KHÔNG CHẠY` trên Windows) và bộ test tạo `17` symlink (`symlink_to`) — sẽ lỗi `WinError 1314` trên máy Windows không có quyền tạo symlink.
  4. Chưa nêu điều kiện tiên quyết runtime trên hai máy Windows: `actionlint` trên `PATH` (bắt buộc cho `ci_dang_ky_test.py:5285`), `ruff 0.17.8` trên `PATH` (cho `pretooluse_guard_test.py`), và `pwsh 7.1+` (`#Requires -Version 7.1` ở đầu `chay-cong-windows_test.ps1`).
- **Hướng khắc phục:** Viết lại A3 theo đúng `ADR-0060` M3(a)–(c): nêu rõ bộ lệnh chạy ghép cặp B/T cùng lệnh trên Windows, bổ sung `.claude/hooks/pretooluse_guard_test.py` (với `ruff 0.17.8` trên `PATH`), nêu điều kiện tiên quyết (`actionlint`, `ruff 0.17.8`, `pwsh 7.1+`), tách rõ `ops/ci_duong_nhanh_test.py` là bộ Linux-only trên CI (hoặc chỉ chạy các ca cấu trúc `y*`/`t58` không cần symlink trên Windows nếu máy không có quyền symlink), và định rõ cách xử lý nợ nền `gate-ops` của `chay-cong-windows_test.ps1` `t32`.

---

### `wp1897-r1-d1-f06` — **P2** · Lớp: `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc`
- **Vị trí đặc tả:** `wp1897-r1.md:59, 62, 65` (A1, A2.2, A2.5).
- **Mô tả:**
  1. **A2.2 gán sai hàm kiểm chứng:** viết *"xác nhận `loi_ruff_ci` đối chiếu `ci.yml` và `ci-dot-bien-du.yml` đạt `==0.17.8`"*. Thực tế đo trên `.claude/dev/ci_dang_ky_test.py:5272, 5282-5285`: `loi_ruff_ci()` chỉ kiểm `ci.yml` (chạy trực tiếp `loi_ruff_ci` lên `ci-dot-bien-du.yml` trả 3 lỗi ngoài miền cú pháp), còn hàm đối chiếu `ci-dot-bien-du.yml` khớp `gate-registry` của `ci.yml` là **`loi_workflow_dot_bien_du(data, ci)`**. Ngoài ra `ci_dang_ky_test.py` gọi `loi_actionlint(WF_DOT_BIEN_DU)` fail-closed nên cần ghi rõ điều kiện có `actionlint` trên `PATH`.
  2. **A1 thiếu vế dương theo `soan-spec/SKILL.md` L6(a) và L3:** chỉ kiểm vế âm `git grep -n -E '0\.15\.15|01515' -- <10 tệp>` = `0` dòng + `numstat`; thiếu vế dương đòi `0.17.8` có mặt đúng tại các vị trí đích của 10 tệp, thiếu `git diff --check` (`rc=0`) và chưa nêu rõ phép kiểm làm tiêu chí ĐỎ.
  3. **A2.5 cần tách rõ *bare Ruff lint* theo `PROTOCOL_DA_PHIEN.md` §8.2:** chốt phiên bản `ruff --version == "ruff 0.17.8"` (hoặc `python3 -m ruff --version`) và tách kết quả bare lint với kết quả *Ruff pin/probe contract* ở A2.2.
- **Hướng khắc phục:** Sửa A2.2 nêu đúng cặp hàm `loi_ruff_ci` (`ci.yml`) + `loi_workflow_dot_bien_du` (`ci-dot-bien-du.yml`) + `loi_vung_thiet_lap` (`BAM_GATE_REGISTRY`) và yêu cầu `actionlint` trên `PATH`; bổ sung vế dương và `git diff --check` vào A1; ghi rõ ràng buộc §8.2 ở A2.5.

---

### `wp1897-r1-d1-f07` — **P3** · Lớp: `so-lieu-nen-trong-dac-ta-lech-kho-that`
- **Vị trí đặc tả:** `wp1897-r1.md:31-37, 52, 61`.
- **Mô tả:** Một số số liệu/mốc thời gian trích dẫn từ kho không khớp byte thật trên `master@9e72107b9b02` hoặc thiếu mốc thời điểm đo theo `soan-spec/SKILL.md` L5:
  1. Dòng 52 ghi `ops/tool_manager/theo_doi_nguon.json` *"còn hiệu lực 7 ngày từ `2026-12-24T11:00:00Z`"*, thực tế tệp trên `master@9e72107b9b02` (`L3` và toàn bộ `11` mục `sources`) ghi **`"checked_at_utc": "2026-12-24T08:37:00Z"`** (lệch `2` giờ `23` phút; mốc hết hạn 7 ngày thực là `2026-12-31T08:37:00Z`).
  2. Dòng 61 (A2.1) ghi *"đủ `60` đột biến `bang_dot_bien()` + `1` đột biến A3 KILLED"* (ngụ ý `61`), thực tế đo trực tiếp `len(bang_dot_bien()) == 60` đã **bao gồm** `("A3", ...)` ở `ops/tool_manager/test_khoa_thuc_te.py:326` (`59` đột biến cấu trúc/cách ly + `1` đột biến `A3` = `60` tổng).
  3. Mục *"Bằng chứng tương thích thực nghiệm trước đặc tả"* (`L31-37`) chưa ghi thời điểm đo UTC (`soan-spec/SKILL.md` L5).
- **Hướng khắc phục:** Sửa `2026-12-24T11:00:00Z` → `2026-12-24T08:37:00Z` (hết hạn `2026-12-31T08:37:00Z`); sửa mô tả A2.1 thành *"đủ `60` đột biến trong `bang_dot_bien()` (gồm `59` đột biến cấu trúc/cách ly + `1` đột biến `A3`) KILLED"*; bổ sung mốc thời điểm đo UTC cho mục bằng chứng thực nghiệm.

---

## 5. Bảng lớp (`ADR-0068` / `PROTOCOL_DA_PHIEN.md` §8.3)

Tổng quan: **`4` lớp mở · `7` biểu hiện/finding** (`2` P1, `4` P2, `1` P3; `0` P0).

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Nguồn lượt / đối tượng | Cách vá chung cho cả lớp | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `thieu-cap-nhat-dau-van-chay-cong-windows` | `wp1897-r1-d1-f01` | `mo` | `P1` | `dac_ta-1` / `c46f4bc9…` | Rà đủ mọi chốt băm/dấu vân job (`$DauVanCi` `L1343`, `L1346`) và nợ nền `gate-ops` (`L1345`) trong `.claude/dev/chay-cong-windows_test.ps1` khi sửa `ci.yml` | Chạy `Doc-DauVanCi` trên `ci.yml` sau vá xác nhận `gate=2ac14592d704`, `gate-registry=ee363521ea67` có trong đặc tả; đặc tả nêu rõ cách xử lý nợ nền `gate-ops` ở A3 |
| `can-cu-nang-tran-va-tham-quyen-khong-khop-thuc-te` | `wp1897-r1-d1-f02`, `wp1897-r1-d1-f03` | `mo` | `P1` | `dac_ta-1` / `c46f4bc9…` | Neo quyết định tách/nâng trần (`ADR-0053`) và mã thẩm quyền (`ADR-0067` `E2` vs `E5`) vào đồ thị phụ thuộc CI thật đo trên kho; bổ sung đủ mục `pham_vi_e` và `chua_do_duoc` (`soan-spec` mục 4) | Hoặc tách sạch `<= 6` tệp bỏ `nang_tran`, hoặc viết lại `can_cu` đúng cơ chế (5 lõi CI + 5 đồng bộ, `+71/-71`) và phân tách đúng mã `E2`/`E5` + `pham_vi_e` + `chua_do_duoc` |
| `nghiem-thu-thieu-rang-va-bo-sot-cong-bat-buoc` | `wp1897-r1-d1-f04`, `wp1897-r1-d1-f05`, `wp1897-r1-d1-f06` | `mo` | `P2` | `dac_ta-1` / `c46f4bc9…` | Đồng bộ A1–A4 với hợp đồng cổng thật của kho: L6(a) vế dương ở A1, đúng hàm kiểm (`loi_ruff_ci` + `loi_workflow_dot_bien_du`) + §8.2 ở A2, đo ghép cặp `ADR-0060` M3 + `pretooluse_guard_test.py` + giới hạn Linux của `ci_duong_nhanh_test.py` ở A3, và `ci-dot-bien-du.yml` (M9/K7) + `launcher-windows.yml` + đếm job chuẩn + fail-close `actionlint` ở A4 | Đối chiếu từng tiêu chí A1–A4 với `ci.yml`, `ci-dot-bien-du.yml`, `launcher-windows.yml`, `ci_dang_ky_test.py`, `ADR-0060` M3/M9 và `soan-spec` L3/L6 |
| `so-lieu-nen-trong-dac-ta-lech-kho-that` | `wp1897-r1-d1-f07` | `mo` | `P3` | `dac_ta-1` / `c46f4bc9…` | Đo lại và trích đúng từng con số/mốc giờ từ tệp thật trên `base_sha` kèm mốc thời điểm đo (`soan-spec` L5) | Đối chiếu trực tiếp `theo_doi_nguon.json:3` (`2026-12-24T08:37:00Z`), `len(bang_dot_bien()) == 60` (gồm `A3`), và kiểm có thời điểm UTC cho số đo thực nghiệm |

---

## 6. Đối chiếu lượt trước (`doi_chieu`)

- Lượt 1 (`luot: 1`): `doi_chieu = []` (không có lượt tiền nhiệm).

---

## 7. Phần chưa đo được và giới hạn kiểm chứng (`chua_do_duoc`)

1. **Phép đo 3 của `ADR-0053` và `ADR-0055` (`git rev-list --first-parent origin/master | grep -qx <L>` trên clone không shallow):** `CHƯA ĐO ĐƯỢC` vì repo chỉ-đọc `C:\Users\ThangHD\tl-work\wp1897-review` là shallow clone (`git rev-parse --is-shallow-repository` = `true`, `first-parent` dài `27` commit). Hai phép đo 1 và 2 (`cat-file -e L:path` `rc=0`, `cat-file -e L^1:path` `rc=128`) đã đo và đạt; cả hai OID khớp `.claude/skills/soan-spec/SKILL.md:174, 182`.
2. **Thực thi `ruff==0.17.8` (bare lint `scripts/tl.py`, `ops/tool_manager/`, `pretooluse_guard.py --kiem-bang`):** `CHƯA ĐO ĐƯỢC` trên máy đo hiện tại vì `ruff` không có trên `PATH` và sandbox cấm gọi mạng LIVE. Các con số đối chứng tĩnh trong kho (`12` F821 nền ở `CLAUDE.md`, `26` chương trình có bảng cờ không rỗng trong `_CO_CHO_PHEP` của `pretooluse_guard.py`, `49 = 20 + 18 + 11` ca unittest `ops.tool_manager`) đã xác minh khớp.
3. **Chạy trọn bộ đột biến dài (`scripts/tl.py --selftest`, `ci_dang_ky_test.py phan_chung()`, `ops/ci_duong_nhanh_test.py` toàn bộ, `test_khoa_thuc_te.py A4` 60 đột biến):** `NOT_RUN` theo ràng buộc ngân sách thời gian của chỉ thị `dac_ta-1`.
4. **Chạy trọn `chay-cong-windows_test.ps1` bằng `pwsh`:** `CHƯA ĐO ĐƯỢC` trọn bộ trong sandbox do module cmdlet `Microsoft.PowerShell.Utility` (`Sort-Object`, `Write-Output`) không khả dụng trong phiên sandbox; đã kiểm AST `Parser::ParseFile` (`PARSE_ERR=0` cho cả 2 tệp `.ps1`) và chạy trực tiếp đoạn Python nhúng nguyên văn của `Doc-DichCi` và `Doc-DauVanCi` trên `ci.yml` gốc và bản vá.
5. **Trạng thái GitHub Issue/PR/comment bên ngoài kho (`#1814`, `#1894`, `#1897`, `plan_hash` trên Issue):** `CHƯA ĐO ĐƯỢC` do ràng buộc không gọi mạng LIVE.
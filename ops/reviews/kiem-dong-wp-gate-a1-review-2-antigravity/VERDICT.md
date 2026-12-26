Đã hoàn tất kiểm tra tĩnh (`ruff F`: `All checks passed!`, `numstat`: `1 + 654 + 894 = 1.549 / 1.550`, `spec_hash`: `2bbfde35…`, `write_set_hash` khớp lease `d0136c1`, `M3: required`, `M9: True`, quét AST `TEN_WIN` và kiểm regex `BI_MAT`). Đang chờ hai tác vụ nền hoàn tất: bộ test gốc `python ops/kiem_dong_wp_gate_test.py` và bộ đột biến độc lập ngoài repo (`RV_M17`, `RV_M4b`, `RV_M22`, `os.rmdir(dich)`, `ENV_PROBE`).
Đã kiểm tra xong `spec_blob` (`7c8b64bc…`, khớp lease `d0136c1`), phạm vi diff (chỉ sửa [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py), giữ nguyên từng byte [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate.py) và [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/.claude/dev/ci_dang_ky_test.py)). Ở lần chạy trong sandbox, MSYS `sh.exe` chặn `git clone` cục bộ như lượt 1 (riêng `RV_LAY_no_rmdir` không cần `git clone` đã cho `GIET` với `FileExistsError`). Đang chờ hai lượt chạy thật trên Windows ngoài sandbox hoàn tất (`kiem_dong_wp_gate_test.py` và `mut_r2.py`).
Hai tác vụ nền (`kiem_dong_wp_gate_test.py` và `mut_r2.py`) vẫn đang chạy (stdout của Python được đệm cho tới khi kết thúc). Chờ hệ thống báo khi hoàn tất.
Bộ đột biến độc lập ngoài repo (`mut_r2.py`, `rc=0`) đã xong: `RV_M17`, `RV_M4b` (cả 3 biến thể), `RV_M22` (cả hai vế) và `RV_M20` đều `GIET`; 3 đối chứng bỏ vế vá mới đều `SONG`; `RV_LAY_no_rmdir` (bỏ `os.rmdir(dich)` trong `lay()`) bị `rkdw_lay` `GIET` trên Windows thật với `FileExistsError`; `ENV_PROBE` xác nhận sạch ngay lúc nạp mô-đun và `^GIT_CONFIG_` cần thiết khi lọc `KEY`. Đang chờ bộ test gốc `python ops/kiem_dong_wp_gate_test.py` hoàn tất.
Bộ test gốc `python ops/kiem_dong_wp_gate_test.py` vẫn đang chạy sau 600 giây (trước đó chạy song song cùng `mut_r2.py` trong 8m24s; stdout đệm tới lúc thoát, stderr chưa có lỗi). Chờ tác vụ hoàn tất.
## Biên bản Review MÃ — Lượt 2 (`kiem-dong-wp-gate-a1`, Issue `#1878`)

### 0. Preflight, định danh, phân loại Windows M3 và kết quả kiểm

- **Exact `reviewed_sha`:** `5eadd3ce4b37974f235009a1b8b1246609b060c5` (cha `a5874c0bc474094fd73e64d260d1b761eea943a9`, `base_sha` `c423bf06d88f3fbf4b915995f9545c6619d6cdbd`; đã đo `merge-base --is-ancestor` đều `rc=0` cho `c423bf0→H`, `a5874c0→H`, `77408e25→c423bf0`)
- **Exact `HEAD^{tree}`:** `944452a470be2a864d481004eb5af0565b05f7db`
- **Worktree đầu/cuối:** sạch (`git status --short` rỗng; không ghi/sửa tệp trong kho; mọi script và bản sao đột biến nằm ở `C:\Users\admin\.gemini\antigravity-cli\brain\9e898597-3f6b-421e-a916-138cc18ef652\scratch\`)
- **Phạm vi diff:** so `a5874c0` chỉ sửa [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py) (`+18/-11`). [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate.py) giữ nguyên từng byte (`sha256: cef2c0dbf48dfd3ea0a7f0c229880b14f20567d7ed7b3b80dc9fefdca8bd7df6`); [ci_dang_ky_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/.claude/dev/ci_dang_ky_test.py) giữ nguyên so `a5874c0`.
- **Khai báo reviewer:** `provider: google_antigravity`, `model_family: gemini`, lựa chọn phiên: `Gemini Helium (XHigh)` (`serving_model`/`serving_effort`: `KHONG_DO_DUOC` theo `ADR-0065`), `execution_surface: antigravity`, `transport: machine/local`, chỉ đọc, môi trường Windows (`Python 3.13.1`, `os.name='nt'`).
- **Phân loại Windows (`ADR-0060` M3, đúng thứ tự, dừng ở bước đầu khớp):**
  1. Không phải PR làn lưu trữ M8 → xét tiếp.
  2. Diff chạm `.claude/dev/ci_dang_ky_test.py` (`.claude/dev/**`), thêm mã Python chứa `os.name`, `subprocess`, `encoding=`, `os.sep`, `pathlib`, và đặc tả/lease khai `windows: required` ⇒ **`required`** (khớp `packet_loop._phan_loai_windows` = `required`; M9 `packet_loop._cham_m9` = `True`).

**Kết quả kiểm (`passed` / `failed` / `skipped` / `not_run` / `KHONG_DO_DUOC`):**

| nhóm | lệnh / phép kiểm | rc | bằng chứng dương / kết quả |
|---|---|---:|---|
| `passed` | `git diff --numstat c423bf0 5eadd3ce4b37974f235009a1b8b1246609b060c5` | `0` | `.claude/dev/ci_dang_ky_test.py` `1/0`, [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate.py) `654/0`, [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py) `894/0` ⇒ tổng **1.549 / 1.550** (dư **1 dòng**; cả hai tệp mới LF thuần, `CR: False`, `ends_LF: True`) |
| `passed` | `python -m ruff check --select F ops/kiem_dong_wp_gate.py ops/kiem_dong_wp_gate_test.py` | `0` | `All checks passed!` |
| `passed` | Kiểm đặc tả `e6971a85:ops/specs/kiem-dong-wp-gate-a1-r2.md` & lease `d0136c1` | `0` | `79.634` byte, `sha256: 2bbfde35f8fbde7b5b6b59734c2b5511dee0729516efb6ff3552b1ef0c1dcd19`, blob `7c8b64bc1b08e863cba2dfe3e789e0d7373fa526`, `write_set_hash` khớp `538c0821b676c1d4672b0504a062f0043f05b941c16d693a090171c8532130fe`; `CA=28`, `DOT_BIEN=205` (205 tên duy nhất, khớp `SO_DOT_BIEN=205`), `TU_KIEM=9` |
| `passed` | `python ops/kiem_dong_wp_gate_test.py` (Windows thật, ngoài sandbox, `11m11s`) | `0` | `CA: 28/28 dat`, `DOT BIEN: 205/205 bi giet dung ly do`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT`; `bang_chung_xanh` trên mục `MOI` trả `True` |
| `passed` | `python .../scratch/verify_r2.py` (quét AST `TEN_WIN`, kiểm regex `BI_MAT` & `TEN_WIN`) | `0` | Không còn hằng đường dẫn thật nào trong cả hai tệp khớp `TEN_WIN` (mọi kết quả là regex/URL/docstring/ca âm hoặc chuỗi thay thế đột biến); `BI_MAT` giữ `PATH`, `PATHEXT`, `HOMEPATH`, `PSMODULEPATH`, `PYTHONPATH` và lọc `ANTIGRAVITY_CSRF_TOKEN`, `GIT_CONFIG_PARAMETERS`, `SERVER_AUTHORIZATION_ENABLED_ASK_TO_USE` |
| `passed` | `python .../scratch/mut_r2.py` (Windows thật, ngoài sandbox, `8m24s`) | `0` | 5/5 đối chứng `SONG`; `RV_M17`, `RV_M4b` (3 biến thể), `RV_M22` (2 vế), `RV_M20`, `RV_LAY_no_rmdir` đều `GIET`; 3 đối chứng bỏ vế vá mới đều `SONG`; `RV_F01_con_back` bị `nap()` chặn `HONG`; `ENV_PROBE` đạt |
| `passed` | Dọn tệp tạm sau chạy | `0` | `leftover_kdwg_TEMP: []`, `leftover_kdwg_WinTemp: []` |
| `failed` | — | — | `0` |
| `skipped` | — | — | `0` |
| `not_run` | `python .claude/dev/ci_dang_ky_test.py` trọn bộ; `N29` (cặp lượt ASUS M3(a) nền `c423bf0` + ứng viên `5eadd3ce` trong một lệnh) | — | Ngoài phạm vi lượt review mã đơn ứng viên này |
| `KHONG_DO_DUOC` | GitHub (`#1878 issuecomment-8042354813`, `issuecomment-8025909735`, `N28`, `N30` / K7 `ci-dot-bien-du.yml`), `serving_model`/`serving_effort` (`ADR-0065`) | — | Sandbox không truy cập mạng GitHub |

*(Ghi chú môi trường: lần chạy đầu trong sandbox bị MSYS `sh.exe` chặn `git clone` cục bộ như lượt 1, nên đã chạy lại cả `kiem_dong_wp_gate_test.py` lẫn `mut_r2.py` ngoài sandbox để đo thật trên Windows; riêng `RV_LAY_no_rmdir` không cần `git clone` đã `GIET` ngay ở cả hai môi trường.)*

---

### 1. `ĐỐI CHIẾU LƯỢT TRƯỚC` (verdict `a9b54294`, SHA `a5874c0b`)

| finding cũ | `class_slug` | mức cũ | xếp loại | bằng chứng tự đo trên `5eadd3ce` |
|---|---|---|---|---|
| `F01` | `duong-dan-khong-tuong-thich-windows` | P1 | **ĐÃ VÁ THẬT** | [kiem_dong_wp_gate_test.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L244) đổi `ops/leases/con/wp1.yml` → `ops/leases/nhanh_con/wp1.yml`; `nap()` ([L72-L73](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L72-L73)) kiểm `TEN_WIN` ([L19](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L19)). Bộ test gốc đạt `CA: 28/28`, `DOT BIEN: 205/205`; `RV_M20_doc_blob_no_100755` ⇒ `GIET`; `RV_F01_con_back` ⇒ `HONG` (`giàn: đường dẫn không dựng được trên Windows: ops/leases/con/wp1.yml`). Quét AST cả lớp: 0 đường dẫn thật nào còn khớp `TEN_WIN`. |
| `F02` | `ro-token-env-tien-trinh-con-test` | P3 | **ĐÃ VÁ THẬT** | `chay_con()` ([L862-L863](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L862-L863)) lọc `env=` bằng `BI_MAT` ([L18](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L18): `(?i)TOKEN|PAT(?!H)|SECRET|KEY|AUTH|^GIT_CONFIG_`); `main()` ([L876](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L876)) cấy 5 biến mồi; `chay_mot_ca()` ([L836-L837](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L836-L837)) chạy `ENV_PROBE`. Tự đo qua `chay_con()`: `ENV_PROBE_normal_chay_con` ⇒ `SONG` (sạch cả ngay lúc import `kiem_dong_wp_gate.py`); `ENV_PROBE_keep_path_vars` ⇒ `SONG`; `ENV_PROBE_git_cfg_count_stripped` ⇒ `SONG`; `ENV_PROBE_no_filter_mut` & `ENV_PROBE_no_filter_at_import` ⇒ `HONG`; `ENV_PROBE_seed_non_matching` ⇒ `HONG`; `ENV_PROBE_drop_git_cfg_filter` ⇒ `HONG` (`error: missing config key GIT_CONFIG_KEY_0`, xác nhận phải lọc cả `^GIT_CONFIG_`). |
| `F03` | `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | P3 | **ĐÃ VÁ THẬT** | Cả ba đột biến lượt 1 đều chuyển sang `GIET`, và bỏ từng vế vá mới đều quay về `SONG`: (1) `RV_M17_sai_khuon_ignore_order` ⇒ `GIET` (bỏ dòng [L360](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L360) ⇒ `SONG`); (2) `RV_M4b_mien_html_u2028_line_idx`, `RV_M4b_zip`, `RV_M4b_goc_from_0` ⇒ đều `GIET` (bỏ `"<!-- a\u2028b -->\r\n   " + D5` ở [L375](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L375) ⇒ `SONG`); (3) `RV_M22_xoa_before_close` & `RV_M22_canh_on_timeout` ⇒ đều `GIET` nhờ `not j["canh_bao"]` ở [L169](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L169) và [L535](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L535) (bỏ chốt ở `s.di` ⇒ `SONG`). |

---

### 2. Kiểm lời khai executor về đột biến và kết quả `mut_r2.py`

| phép thử | kết quả tự đo | ghi chú |
|---|---|---|
| `RV_M17_sai_khuon_ignore_order` (`rkdw_don_rac_duong_rong`) | **GIET** | `KHONG_DO_DUOC` / `khoi_hong` (`biên nhận sai khuôn mới hơn bản…`) |
| `RV_M17_without_new_clause` *(đối chứng)* | **SONG** | Xác nhận chính vế thêm mới giết `RV_M17` |
| `RV_M4b_mien_html_u2028_line_idx` / `RV_M4b_zip` / `RV_M4b_goc_from_0` (`rkdw_mien`) | **GIET** (3/3) | Sai miễn |
| `RV_M4b_without_ws_case` *(đối chứng)* | **SONG** | Xác nhận chính vế thụt đầu sau `<!-- a\u2028b -->\r\n` giết `RV_M4b` |
| `RV_M22_xoa_before_close` (`rkdw_goi_cong`) | **GIET** | `canh_bao: ['không xoá được thư…']` bị `not j["canh_bao"]` bắt |
| `RV_M22_canh_on_timeout` (`rkdw_goi_cong`) | **GIET** | `cong_qua_gio` kèm `canh_bao` khác rỗng bị bắt ở [L535](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L535) |
| `RV_M22_without_canh_check` *(đối chứng)* | **SONG** | Xác nhận chính kiểm `canh_bao` rỗng giết `RV_M22` |
| `RV_LAY_no_rmdir` (bỏ `os.rmdir(dich)` trong `lay()`, `rkdw_lay`) | **GIET** | **Đính chính lời khai executor:** *"chưa có ca"* là **không chính xác**. Ca `rkdw_lay` ([L461-L463](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L461-L463)) đã gọi `lay(0, Web(cs), str(rong) + os.sep)` và trên Windows thật đột biến này bị `rkdw_lay` `GIET` (`rc=10`, stderr `--lay hỏng: FileExistsError`). Đúng là nó chưa có mục trong bảng `DOT_BIEN` (vì trên Linux `os.rename` ghi đè được thư mục rỗng nên sẽ `SONG` nếu chạy trên Ubuntu CI). |
| `RV_M20_doc_blob_no_100755` (`rkdw_lease_blob`) | **GIET** | `lease_hong` |
| `RV_F01_con_back` (`rkdw_lease_blob`) | **HONG** | `TEN_WIN` trong `nap()` chặn ngay trước `git fast-import` |

**Ghi chú nhỏ không mở finding:**
- `TEN_WIN` chưa chặn ký tự điều khiển `\x00–\x1f` (không hằng đường dẫn thật nào trong AST chứa chúng).
- `BI_MAT` không khớp `PASSWORD`/`CREDENTIALS` (đo bằng `ENV_PROBE_unfiltered_pass_var` ⇒ `HONG`; [kiem_dong_wp_gate.py](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate.py) chỉ đọc `BIEN_TOKEN = ("GITHUB_PAT", "GH_TOKEN", "GITHUB_TOKEN")`), và `PAT(?!H)` có thể lọc biến không liên quan như `DISPATCH`/`PATTERN` (không ảnh hưởng bộ test).
- `lbn=("FileNotFoundError",)` tại [L518](file:///D:/tl-win/session_015Gtxrcf3umP9p6Gtbm8ooN/a1-code-2/w/ops/kiem_dong_wp_gate_test.py#L518) chỉ đổi `FileNotFoundError` ở lượt `s.di()` của `rkdw_goi_cong` từ `HONG` sang `TIN_HIEU` (`GIET`) để `RV_M22` chết trên Linux lẫn Windows — vẫn không lọt qua `s.ra("DAT", ...)`.
- Các ghi chú ngoài diff ứng viên từ lượt 1 giữ nguyên (`nang_tran.can_cu` trong lease `d0136c1` dẫn chiếu §7 thay vì chép nguyên văn; `_diet_cay()` và `lay()` chưa đổi vì tệp 1 giữ nguyên byte).

---

### 3. Bảng lớp (`ADR-0068` Q1 / `PROTOCOL §8.3`)

- **Findings mới:** **0**
- **Tổng số lớp mở:** **0 lớp** (**0 P0 · 0 P1 · 0 P2 · 0 P3**).
- **Lịch sử `ADR-0068` Q1 mục 7:** `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` giữ tổng `3` lần (đã đóng ở lượt 2 với bằng chứng tự đo); nội dung mục sổ `#1878 issuecomment-8042354813` là `KHONG_DO_DUOC` trong sandbox.

| `class_slug` | `finding_ids` / biểu hiện | mức cao nhất còn mở | lượt / SHA | lần xuất hiện | trạng thái | hướng vá chung | phép kiểm đóng lớp |
|---|---|---:|---:|---:|---|---|---|
| `duong-dan-khong-tuong-thich-windows` | `F01` (đã vá: `nhanh_con`, `TEN_WIN` trong `nap()`) | `null` | `code-2` @ `5eadd3ce` | `1` | `dong` | Đổi tên thiết bị Windows và chặn trong `nap()`; AST sạch | `kiem_dong_wp_gate_test.py` Windows: `CA: 28/28`, `DOT BIEN: 205/205`, `TU KIEM: DAT (9)`, `TONG: DAT` |
| `ro-token-env-tien-trinh-con-test` | `F02` (đã vá: `BI_MAT` trong `chay_con()`, `ENV_PROBE`) | `null` | `code-2` @ `5eadd3ce` | `1` | `dong` | Lọc env trước `subprocess.run`, giữ `PATH`, lọc `^GIT_CONFIG_` | `ENV_PROBE` qua `chay_con()` sạch ngay lúc import (`SONG`); các đột biến bỏ lọc đều `HONG` |
| `tieu-chi-nghiem-thu-thieu-rang-va-thieu-ve-l3-l6` | `F03` (`RV_M17`, `RV_M4b`, `RV_M22` đều đã đóng) | `null` | `code-2` @ `5eadd3ce` | `3` *(kế thừa)* | `dong` | Thêm biên nhận YAML cũ hơn `C[d]`, vế thụt đầu sau `U+2028`, kiểm `canh_bao == []` | `mut_r2.py`: `RV_M17`, `RV_M4b` (3/3), `RV_M22` (2/2) đều `GIET`; đối chứng bỏ vế đều `SONG` |
| `trich-m8-don-rac-va-mien-cong-khong-kha-thi` | *(0 finding mở; tệp 1 không đổi byte so `a5874c0`)* | `null` | `code-1` @ `a5874c0b` | `3` *(kế thừa)* | `dong` | Khớp `Q4.0–Q4.6`, parity `doc_yaml`/`thu_mien` | Bộ test gốc `28/28`, `205/205` trên Windows |
| `sai-luat-hieu-luc-adr0062` | *(0 finding mở; tệp 1 không đổi byte)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | Khớp `Q2.1–Q2.6` | Bộ test gốc `28/28`, `205/205` |
| `write-set-tran-adr0053-va-tham-quyen-e5` | *(0 finding mở trên SHA ứng viên; numstat `1.549 / 1.550`)* | `null` | `code-2` @ `5eadd3ce` | `2` *(kế thừa)* | `dong` | Nằm dưới trần `1.550` (dư `1` dòng); `issuecomment-8025909735` là `KHONG_DO_DUOC` | `git diff --numstat c423bf0 5eadd3ce` = `1.549` |
| `so-do-nen-troi-va-sai-so-l1-l5` | *(0 finding mở)* | `null` | `code-2` @ `5eadd3ce` | `2` *(kế thừa)* | `dong` | SHA, tree, `spec_hash`, `spec_blob`, `write_set_hash`, ancestry khớp | Preflight + `verify_r2.py` |
| `tim-lease-va-ref-mu-sau-don-rac-d4` | *(0 finding mở ở A1; phần quét chuyển A2)* | `null` | `code-1` @ `a5874c0b` | `2` *(kế thừa)* | `dong` | Giữ nguyên `QR.1–QR.4`, `QL.1–QL.4` | Bộ test gốc `28/28`, `205/205` |
| `hop-dong-cli-readback-va-goi-cong-chua-khep` | *(0 finding mở; tệp 1 không đổi byte)* | `null` | `code-1` @ `a5874c0b` | `0` *(kế thừa)* | `dong` | Khớp `Q1`, `Q5`, `2.1` | Bộ test gốc `28/28`, `205/205` |

---

`ADR-0060` M1 đạt trên `5eadd3ce4b37974f235009a1b8b1246609b060c5` (0 P0, 0 P1, 0 P2, 0 P3 mở; đủ `CA: 28/28`, `DOT BIEN: 205/205`, `TU KIEM PHAN HANG: DAT (9 dot bien)`, `TONG: DAT` trên Windows thật, `ruff F` sạch, numstat `1.549 / 1.550`). Đây là review offline trước push (`M12`): `CHƯA ĐỦ ĐIỀU KIỆN MERGE: thiếu push/PR, CI PR (gồm K7 full_mutant_audit theo M9), connector đúng SHA, lượt N29 cặp nền+ứng viên theo M3(a), xác minh trên GitHub các bản ghi issuecomment-8042354813 / issuecomment-8025909735 / N28, và duyệt merge M7`.

VERDICT: APPROVE

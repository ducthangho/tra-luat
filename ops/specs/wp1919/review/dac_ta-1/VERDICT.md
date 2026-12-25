Reviewed spec: 7faa07ebeafcdc2cdefb0dc8942735b2546cd8a1c3dee6159557b53fe256fcc7

## Đã đọc
- Đặc tả [wp1919-r1.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/ops/specs/wp1919-r1.md) (mục 1–8) và bản nháp [ban-nhap-wp1919.patch](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/goi/ban-nhap-wp1919.patch) (không phải ứng viên).
- Mã nền: [packet_loop_test.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/.claude/dev/packet_loop_test.py) (`_GIT_BIEN_CO_LAP`/`_ep_git_co_lap`, `run_json_that`, `_moc_khop_sai`, `case_fixture_git_KHONG_an_config_toan_cuc`, nhóm ca `void_*`, `CASES`, 8 đột biến `void_*`, `MUTANTS_NHAM_TEST`, `_phan_loai_dot_bien`, `_la_ho_doctrine`, `DOI_CHUNG_DOCTRINE`, `_legacy_main`, `main`), [launcher.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/.claude/dev/launcher.py) (bảng mã thoát, `_probe_workspace`, `_probe_ghi`, `chay_cac_probe`, `chot_kho`, `chot_head`, `lenh_run`), [launcher_test.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/.claude/dev/launcher_test.py#L1-L200), [packet_loop_test_manh.py](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/.claude/dev/packet_loop_test_manh.py), [ci-dot-bien-du.yml](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/.github/workflows/ci-dot-bien-du.yml).
- Luật: [0060-dieu-kien-merge-va-moc-ready.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/docs/adr/0060-dieu-kien-merge-va-moc-ready.md), [0067-danh-sach-dong-va-uy-quyen-thuong-truc.md](file:///F:/tl-win/session_015Gtxrc7eYECxRBWkysdj3j/rv-1919/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md), và phần luật đã đọc trước khi nén ngữ cảnh (`PROTOCOL_DA_PHIEN.md` §20, `THE_VONG_VA_REVIEW.md`, `soan-spec/SKILL.md`, `lease_publish.py`, ADR-0053/0055/0069).

## Phân loại
- **`windows`**: **`required`** theo đúng thứ tự ADR-0060 M3: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp (chạm `.claude/dev/**`, đặc tả khai `windows: required`, bản nháp thêm `subprocess` trong `*.py`) ⇒ dừng tại bước 2.
- **`review_class`**: `sensitive` (khớp `_tinh_lop_tu_write_set` của `ops/lease_publish.py` đã đọc trước đó; `.claude/dev/packet_loop_test.py` không nằm trong allowlist).
- **`full_mutant_audit`**: `required` (ADR-0060 M9, diff chạm `.claude/dev/**`).
- **`pham_vi_e`**: không chạm E4, không chạm E5 (một tệp test, không đổi `NGUOI_CO_THAM_QUYEN`, không đụng cổng lease/merge hay tác động ngoài kho).

## Đánh giá A1–A8
| # | Phân biệt ĐẠT/ĐỎ bằng máy | Xanh giả / đỏ vô can | Nhận xét |
|---|---|---|---|
| A1 | Có (15/15 so với 8/14 trên nền worktree) | Không thấy | 14 ca `void_*` cũ + 1 ca M3 = 15; yêu cầu "xanh" loại trừ bỏ qua |
| A2 | **Không đo được theo nguyên văn** | Bỏ qua kiểm 8 đột biến cũ nếu chỉ chạy M3 | Xem **F02** |
| A3 | Có (`rc=14` duy nhất là `MA_WORKTREE` khi con là `python -c pass`) | Không thấy | Chỉ nên xác nhận không chạm `launcher.py` như đã viết |
| A4 | Có | `void_reason` vắng ở `except Chan` (`launcher.py`), nên assert 2 đỏ sạch (`AssertionError`, không phải `CliSapDo`) | Nên đòi thêm `rc=14` và `giai_doan=probe` (**F04**) |
| A5 | Có (rải 15 ca `void_*` qua các mảnh 2..15 của 16 mảnh) | Không kiểm đột biến (`--manh` bỏ qua `MUTANTS`) nhưng vẫn chạy `moc_dot_bien_phai_khop_DUNG_MOT_CHO` | Nên ghi rõ chạy kèm `--gom` (**F04**) |
| A6 | Có | Không thấy | Lược `--root .` ở `doctrine-scan`/`adr-song` (**F04**) |
| A7 | **Trái M3(a) ADR-0060** | Bỏ sót toàn bộ phần còn lại của suite bắt buộc trên Windows | Xem **F01** |
| A8 | Có (cổng K7 bắt buộc theo M9) | Chưa thấy mối liên hệ trực tiếp giữa `ci-dot-bien-du.yml` và M4 | Mô tả "đột biến sống" dễ gây hiểu nhầm (**F04**) |

## Findings

### F01 — P2 — `tieu-chi-windows-hep-hon-m3`
- **Chỗ:** `ops/specs/wp1919-r1.md`, mục 4 A7.
- **Cơ chế hỏng:** A7 chỉ đòi *"chạy trọn các ca `void_*`"* nhưng kết luận *"theo M3 của ADR-0060"*. M3(a) của ADR-0060 yêu cầu cả hai lượt (nền và ứng viên, cùng máy, cùng lệnh) *"chạy trọn tập test bắt buộc và có danh sách test ID kèm kết quả"*, và *"test bắt buộc bị `skipped`/`not_run` ⇒ không xanh"*. Thu hẹp về riêng `void_*` bỏ sót các ca bắt buộc khác của `packet_loop_test.py` trên Windows (ví dụ `moc_dot_bien_phai_khop_DUNG_MOT_CHO`, `WP1174_BOTH`, `luong_canonical_chay_that`, và hành vi dọn `.git`/đường dẫn Windows).
- **Bằng chứng:** `ops/specs/wp1919-r1.md` (mục 4 A7); `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (M3(a)); `packet_loop_test.py:15901-16300` (`main()` lọc `WP1174_BOTH` và ca legacy trên Windows).
- **Cách vá cả lớp:** Rà toàn bộ bảng mục 4 với ADR được trích dẫn; sửa A7 thành chạy trọn tập ca bắt buộc áp dụng trên Windows của `packet_loop_test.py` (kèm danh sách test ID và kết quả), trừ khi chủ kho cấp `mien_buoc:` hợp lệ theo ADR-0060.

### F02 — P2 — `tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc`
- **Chỗ:** `ops/specs/wp1919-r1.md`, mục 4 A2.
- **Cơ chế hỏng:** A2 viết *"chạy ca M3 kèm mọi đột biến tên `void_*` (chín đột biến: tám có sẵn, một mới) | mỗi đột biến giết đúng các ca nó khai"*. Thực tế tám đột biến `void_*` có sẵn KHÔNG khai M3 trong `phai_chet`: chúng nhắm các ca `void_*` khác và cả `anh_doctor_nen_chung_tuoi_chi_begin`. Đọc nguyên văn "chạy ca M3 kèm..." thì không đo được tám đột biến cũ.
- **Bằng chứng:** `ops/specs/wp1919-r1.md` (mục 4 A2); `packet_loop_test.py:4220-4265` (8 đột biến `void_*`, trong đó `void_khoi_phuc_kiem_tuoi` nhắm `anh_doctor_nen_chung_tuoi_chi_begin`); `packet_loop_test.py:12640-12800` (`_legacy_main` chạy từng đột biến với `chi_chay=set(phai_chet) | set(doi_chung)`).
- **Cách vá cả lớp:** Viết lại A2 nêu rõ chạy từng đột biến `void_*` (9 đột biến) trên đúng tập `phai_chet` và `doi_chung` mà nó khai (bao gồm `anh_doctor_nen_chung_tuoi_chi_begin`); rà lại mọi dòng nghiệm thu để tập ca khớp lệnh thực thi.

### F03 — P3 — `neo-dot-bien-tu-khop-ban-nhap`
- **Chỗ:** `ops/specs/wp1919-r1.md`, mục 3 M4 và mục 8.
- **Cơ chế hỏng:** `ban-nhap-wp1919.patch` dùng mỏ neo nguyên văn `'"run", "--workspace", str(ws),'` cho `void_phong_tren_cay_dang_test` (thuộc `MUTANTS_NHAM_TEST`). Chuỗi này xuất hiện 2 lần trong tệp test (ở `run_json_that` và ngay trong bảng `MUTANTS`), nên `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO` (`_moc_khop_sai`) sẽ ĐỎ — các mục `MUTANTS_NHAM_TEST` khác đều tách chuỗi bằng `+`. Điều này cũng cho thấy lời khai mục 8 chưa chạy chốt mỏ neo. Không xếp P2 vì bản nháp không phải ứng viên và A5 bắt được lỗi này.
- **Bằng chứng:** `goi/ban-nhap-wp1919.patch` (diff tại `run_json_that` và `MUTANTS["void_phong_tren_cay_dang_test"]`); `packet_loop_test.py:451-900` (`_moc_khop_sai`, `case_moc_dot_bien_phai_khop_DUNG_MOT_CHO`).
- **Cách vá cả lớp:** Nhắc người thi công tách chuỗi mỏ neo trong `MUTANTS_NHAM_TEST` bằng `+` để `count == 1`, và chạy kèm `moc_dot_bien_phai_khop_DUNG_MOT_CHO` khi thử đột biến.

### F04 — P3 — `chi-tiet-do-luong-va-co-lap-nho`
- **Chỗ:** `ops/specs/wp1919-r1.md`, mục 3 M1/M3, mục 4 A4–A6/A8, mục 7.
- **Cơ chế hỏng (gom các điểm nhỏ):** A4 chỉ kiểm chuỗi con `ly_do_dung=workspace la git worktree` thay vì thêm `rc=14` và `giai_doan=probe` như M2 đòi; A5 chưa nêu bước `--gom` của `packet_loop_test_manh.py`; A6 lược `--root .` ở `doctrine-scan`/`adr-song`; A8 nêu *"đột biến sống"* trong khi `ci-dot-bien-du.yml` trực tiếp chạy `ci_dang_ky_test.py --chay` và `ops/nhanh_don_duoc_test.py`, không trực tiếp chạy M4; mục 7 xếp vô điều kiện *"cấp lease; duyệt merge neo SHA"* vào E2 (cần đối chiếu trạng thái uỷ quyền thường trực/audit uỷ quyền ADR-0067); ở bản nháp, `_kho_mot_commit` ghi chú nhầm `chot_kho` (nơi đọc `HEAD` trả mã 3 là `chot_head`), chưa truyền `env=_ep_git_co_lap(os.environ.copy())` tường minh, `if not ws.is_dir()` để lại thư mục dở nếu `commit` lỗi sau `init`, và lượt gọi `launcher.py` thứ hai trong M3 thiếu `PYTHONDONTWRITEBYTECODE=1`.
- **Bằng chứng:** `launcher.py:133-152, 1730-1765, 2100-2130, 3115-3165`; `ci-dot-bien-du.yml:1-232`; `packet_loop_test_manh.py:1-179`; `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md` (quyết định 4–5); `goi/ban-nhap-wp1919.patch`.
- **Cách vá cả lớp:** Chỉnh câu chữ mục 4/mục 7 khớp đúng mã nền và ADR-0067; khi thi công truyền `env` cô lập tường minh và dựng kho tạm theo cách không giữ thư mục dở khi lỗi.

## BẢNG LỚP
| `class_slug` | Trạng thái | Mức cao nhất | Finding | Ghi chú |
|---|---|---|---|---|
| `tieu-chi-windows-hep-hon-m3` | mở | P2 | F01 | A7 trái M3(a) ADR-0060 |
| `tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc` | mở | P2 | F02 | A2 chỉ nêu ca M3 cho 8 đột biến cũ |
| `neo-dot-bien-tu-khop-ban-nhap` | mở | P3 | F03 | Neo tự khớp trong bản nháp |
| `chi-tiet-do-luong-va-co-lap-nho` | mở | P3 | F04 | Chi tiết A4/A5/A6/A8, §7, bản nháp |
| `pham-vi-ca-void-va-run-json-that` | sạch | — | — | Khớp đúng 6/14 ca `void_*` gọi `run_json_that` |
| `tai-su-dung-ws-va-git-co-lap` | sạch | — | — | `launcher.py` không ghi giữ lại trong `ws`; `_GIT_BIEN_CO_LAP` cắt đủ 3 nguồn |
| `nap-lai-module-m3-va-doi-chung-khac-ho` | sạch | — | — | `_legacy_main` gán lại `suite.HERE`/`ROOT`; `DOI_CHUNG_DOCTRINE` không gọi `run_json_that` |
| `phan-loai-windows-m9-pham-vi-e` | sạch | — | — | `windows: required` (M3 bước 2), `sensitive`, M9 bắt buộc, không chạm E4/E5 |

## Phần không kiểm được
- Chưa đọc trực tiếp thân hàm `chay_suite` trong `packet_loop_test.py` (không có công cụ tìm/grep) ⇒ chưa tự xác nhận việc cô lập `c.tmp` theo từng ca và việc dọn `.git/objects` chỉ-đọc trên Windows (`WinError 5`).
- Chưa định vị được ca kiểm tra worktree trong 21.162 dòng `launcher_test.py` ⇒ chưa kết luận có trùng phủ trực tiếp hay không (suy luận: vế `rc=14` trong M3 chỉ tự kiểm fixture worktree, không xung đột với `launcher.py`).
- Chưa quét toàn văn 21.383 dòng `packet_loop_test.py` để loại trừ 100% lời gọi `run_json_that` ngoài mục `CASES` dòng 3131–3147.
- Chưa đọc `ci_dang_ky_test.py` và các tệp `ADR-0057`, `0058`, `0059`, `0068` (không biết tên tệp đầy đủ, không có công cụ liệt kê/shell).
- Chưa chạy phép đo nào vì chỉ đọc và chưa có ứng viên.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1919",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "7faa07ebeafcdc2cdefb0dc8942735b2546cd8a1c3dee6159557b53fe256fcc7",
  "luc": "2026-12-25T13:16:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/1",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "tieu-chi-windows-hep-hon-m3",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "neo-dot-bien-tu-khop-ban-nhap",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "chi-tiet-do-luong-va-co-lap-nho",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-windows-hep-hon-m3",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "neo-dot-bien-tu-khop-ban-nhap",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "chi-tiet-do-luong-va-co-lap-nho",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```
KET_LUAN: changes_requested

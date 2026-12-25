Reviewed spec: 7852da7b97bfa1edf3a8c229d6480c81edfc7ecbd079c326260a4dfa3f45217e

## ĐỐI CHIẾU LƯỢT TRƯỚC (`dac_ta/1` → `dac_ta/2`)

- **F01 (`tieu-chi-windows-hep-hon-m3`, P2): ĐÃ VÁ THẬT.** `ops/specs/wp1919-r2.md:48` (A7) nay đòi chạy trên cả base và ứng viên (cùng máy, một lệnh) *trọn mọi ca của `packet_loop_test.py` mà `main()` áp dụng trên Windows*, xuất test ID kèm kết quả, dẫn đúng M3(a) và M3(b) của `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`, đòi 15 ca `void_*` `passed` trên ứng viên, và đưa ca đỏ sẵn thuộc write set về M3(c). Đối chiếu mã nền: `main()` (`packet_loop_test.py:15880-16350`) lọc `WP1174_BOTH` + ca legacy trừ `_WP1303_LINUX_CASES` rồi in `WP1174_PLATFORM_REPORT_V1` (`applicable_legacy_ids`, `applicable_ids`, `outcomes`). Lưu ý diễn đạt nhỏ về M3(c) và `BoQua` gộp vào F04 (P3).
- **F02 (`tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc`, P2): ĐÃ VÁ THẬT.** `ops/specs/wp1919-r2.md:43` (A2) nay nêu chạy từng đột biến `void_*` (9 đột biến) qua vòng đột biến của `_legacy_main` trên đúng `phai_chet` đã khai cộng đối chứng khác họ, kèm `moc_dot_bien_phai_khop_DUNG_MOT_CHO`. Khớp đúng 8 đột biến `void_*` tại `packet_loop_test.py:4210-4360` (kể cả `void_khoi_phuc_kiem_tuoi` nhắm `anh_doctor_nen_chung_tuoi_chi_begin`), vòng chạy `_legacy_main` (`packet_loop_test.py:12600-12820`), và `_doi_chung_khac_ho` (`packet_loop_test.py:4360-4500`, trả `DOI_CHUNG_DOCTRINE`).
- **F03 (`neo-dot-bien-tu-khop-ban-nhap`, P3): ĐÃ VÁ THẬT.** `ops/specs/wp1919-r2.md:36` (M4) buộc mốc khớp đúng 1 chỗ bằng tách chuỗi `+`; A2 (`wp1919-r2.md:43`) chạy kèm `moc_dot_bien_phai_khop_DUNG_MOT_CHO`; mục 8 (`wp1919-r2.md:72`) ghi nhận lời khai kiểm mốc của người soạn (không thay nghiệm thu). Bản nháp `goi/ban-nhap-wp1919.patch:78-81` đã đổi sang `'"--workspace", ' + 'str(ws),', '"--workspace", ' + 'str(ROOT),'`, không còn tự khớp trong bảng `MUTANTS`.
- **F04 (`chi-tiet-do-luong-va-co-lap-nho`, P3): VÁ HỜ.** Đã vá đúng A4 (`rc=14`, `giai_doan=probe`, `ly_do_dung=workspace la git worktree`, khớp `launcher.py:120-170,1895-1980,3100-3180`), A6 (`--root .`, khớp `packet_loop.py:7800-8114` và `ops/bash_nen.py:3000-3129`), A8 (ghi rõ `ci-dot-bien-du.yml` không chạy M4), và mục 7 (chú thích đúng `ops/lease_publish.py` đang chặn `granted_by`; mục 8 khai packet ngoài Mission chờ chủ kho duyệt băm theo `ADR-0067` QĐ2). Còn sót chi tiết A5, câu chữ M4/A7 và vệ sinh bản nháp — giữ F04 (P3).

## Phân loại
- **`windows`:** **`required`** theo đúng thứ tự `ADR-0060` M3: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp (`.claude/dev/**`, `windows: required`, bản nháp thêm `subprocess` trong `*.py`) ⇒ dừng ở bước 2.
- **`review_class`:** `sensitive` (`.claude/dev/packet_loop_test.py` không thuộc `_BANG_LOP` tại `ops/lease_publish.py:1-120`, mặc định fail-closed `sensitive`).
- **`full_mutant_audit`:** `required` (`ADR-0060` M9, chạm `.claude/dev/**`).
- **`pham_vi_e`:** không chạm E4, không chạm E5 (một tệp test, không đổi `NGUOI_CO_THAM_QUYEN`, cổng lease/merge hay tác động ngoài kho).

## Bảng A1–A8
| # | Đo được bằng máy | Đánh giá | Ghi chú |
|---|---|---|---|
| A1 | Có | Đạt | 14 ca `void_*` cũ + M3 = 15 trên worktree và clone |
| A2 | Có | Đạt | Khớp `_legacy_main`, `DOI_CHUNG_DOCTRINE` và ca kiểm mốc |
| A3 | Có | Đạt | `MA_WORKTREE=14` (`launcher.py:120-170,1895-1980`), diff chỉ 1 tệp |
| A4 | Có | Đạt | Khớp cả `rc=14`, `giai_doan=probe`, `ly_do_dung` |
| A5 | Có | Đạt (ghi chú F04) | Thiếu cờ `--ra`, `THU_MUC`, `--n 16`, `KQ_MANH=success`; `--gom` đỏ nếu nền đỏ |
| A6 | Có | Đạt | Đủ tham số cho `doctrine-scan`, `adr-song`, `bash_nen.py quet` |
| A7 | Có | Đạt (ghi chú F04) | Đúng M3(a)/(b)/(c); đọc kèm `BỎ QUA` trên stdout |
| A8 | Có | Đạt | Phù hợp K7 và `ci-dot-bien-du.yml:1-232` |

## Findings

### F04 — P3 — `chi-tiet-do-luong-va-co-lap-nho`
- **Chỗ:** `ops/specs/wp1919-r2.md:36,46,48,66` (M4, A5, A7, §7) và `goi/ban-nhap-wp1919.patch` (hunk `@@ -188,13 +188,24 @@` và `@@ -1342,6 +1354,21 @@`).
- **Cơ chế hỏng (gộp cùng cơ chế chi tiết đo/diễn đạt/bản nháp, không chặn hành vi hay phép đo):**
  1. A5 (`wp1919-r2.md:46`) viết `packet_loop_test_manh.py --manh i/16 ... rồi --gom` nhưng không nêu cờ `--ra`, `--gom THU_MUC --n 16`, biến `KQ_MANH=success`; đồng thời `gom()` (`packet_loop_test_manh.py:1-179`) báo lỗi khi `b.get("rc") != 0`, nên nếu nền trên clone có ca đỏ sẵn thì `--gom` không thể đạt dù tập đỏ ứng viên ⊆ nền. (Cũng không ghi chú `--manh` loại `CA_DAI`.)
  2. M4 (`wp1919-r2.md:36`) ghi *"như các đột biến khác trong `MUTANTS_NHAM_TEST`"* — trong 17 mục `MUTANTS_NHAM_TEST` đã đọc (`packet_loop_test.py:3950-4210,4210-4360,12400-12820`), không mục nào tách mốc bằng `+` (tách `+` vẫn hợp lệ và chống tự khớp).
  3. A7 (`wp1919-r2.md:48`) ghi *"Ca đỏ sẵn trên base thuộc M3(c)"* — chính xác hơn là ca đỏ còn trên ứng viên trong `write_set` (ca nền đỏ mà ứng viên đã sửa xanh không cần trình); và `WP1174_PLATFORM_REPORT_V1` (`packet_loop_test.py:15880-16350`) ghi `BoQua` thành `"failed: ..."`, nên khi soi `skipped` phải đọc thêm dòng `BỎ QUA` của `_legacy_main` (`packet_loop_test.py:12600-12820`).
  4. Bản nháp `goi/ban-nhap-wp1919.patch`: docstring `_kho_mot_commit` còn ghi nhầm `chot_kho` (hàm đọc `HEAD` trả mã 3 là `chot_head`, `launcher.py:1980-2090`); chưa truyền tường minh `env=_ep_git_co_lap(os.environ.copy())`; `if not ws.is_dir():` sẽ giữ thư mục dở nếu `commit` lỗi và có bên gọi lại cùng `c.tmp` (mâu thuẫn phòng thủ của M1); lượt gọi `launcher.py` thứ hai thiếu `PYTHONDONTWRITEBYTECODE=1`.
  5. Mục 7 (`wp1919-r2.md:66`) chưa ghi rõ `duyệt merge neo SHA` chỉ còn là E2 trước khi packet đổi cổng của `ADR-0067` land.
- **Cách vá cả lớp:** Khi thi công, chạy A5 kèm `--ra`/`--gom THU_MUC --n 16`/`KQ_MANH=success` (lưu `manh-*.json` để đối chiếu nếu nền đỏ), đọc cả `BỎ QUA` trên stdout ở A7, sửa docstring/`env`/cách dựng kho tạm nguyên tử và thêm `PYTHONDONTWRITEBYTECODE=1` ở ứng viên; chỉnh câu chữ M4/A5/A7/§7 nếu có revision sau.

## BẢNG LỚP
| `class_slug` | Trạng thái | Mức cao nhất | Finding | Ghi chú |
|---|---|---|---|---|
| `tieu-chi-windows-hep-hon-m3` | đóng | — | — | A7 đã phủ trọn `main()` Windows theo M3 |
| `tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc` | đóng | — | — | A2 đã khớp `_legacy_main` và đối chứng |
| `neo-dot-bien-tu-khop-ban-nhap` | đóng | — | — | M4/A2/§8 và bản nháp đã tách `+` |
| `chi-tiet-do-luong-va-co-lap-nho` | mở | P3 | F04 | Chi tiết A5, M4, A7, §7 và bản nháp |
| `pham-vi-ca-void-va-run-json-that` | sạch | — | — | 6/14 ca `void_*` gọi `run_json_that` |
| `tai-su-dung-ws-va-git-co-lap` | sạch | — | — | Cô lập `ws` và `_GIT_BIEN_CO_LAP` hợp lệ |
| `nap-lai-module-m3-va-doi-chung-khac-ho` | sạch | — | — | `_legacy_main` gán lại `suite.ROOT`; đối chứng sạch |
| `phan-loai-windows-m9-pham-vi-e` | sạch | — | — | `windows: required`, `sensitive`, M9 bắt buộc, 0 E4/E5 |

## Phần không kiểm được
- Không có công cụ tìm/grep/shell: chưa quét toàn văn 21.383 dòng `packet_loop_test.py` để loại trừ đột biến `void_*` hay chuỗi `"--workspace", str(ws),` khác ngoài các đoạn đã đọc, và chưa đọc `chay_suite`, `_phan_loai_giet`, `_controls1187`, `_WP1303_LINUX_CASES`.
- Chưa đọc `ADR-0057`–`0059`, `ADR-0068` (đã đọc `ADR-0060`, `0067`, `0069`) — dùng `ADR-0068` qua `docs/PROTOCOL_DA_PHIEN.md` và `docs/THE_VONG_VA_REVIEW.md`.
- Chưa tự tính SHA-256 đặc tả và chưa chạy phép đo vì chỉ đọc và chưa có ứng viên.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1919",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "7852da7b97bfa1edf3a8c229d6480c81edfc7ecbd079c326260a4dfa3f45217e",
  "luc": "2026-12-25T14:52:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout của lượt dac_ta/2",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F04",
      "class_slug": "chi-tiet-do-luong-va-co-lap-nho",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-windows-hep-hon-m3",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "neo-dot-bien-tu-khop-ban-nhap",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "chi-tiet-do-luong-va-co-lap-nho",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "tieu-chi-windows-hep-hon-m3",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/wp1919-r2.md:48 (A7) đòi trọn mọi ca main() áp dụng trên Windows cho cả base và ứng viên, kèm test ID và kết quả theo ADR-0060 M3(a)/(b), 15 ca void_* passed trên ứng viên, ca đỏ sẵn thuộc write set về M3(c); khớp main() tại packet_loop_test.py:15880-16350."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "tieu-chi-a2-tap-ca-dot-bien-khong-do-duoc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/wp1919-r2.md:43 (A2) đòi chạy từng đột biến void_* (9 đột biến) qua _legacy_main trên đúng phai_chet đã khai cộng đối chứng khác họ, kèm moc_dot_bien_phai_khop_DUNG_MOT_CHO; khớp packet_loop_test.py:4210-4500 và 12600-12820."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "neo-dot-bien-tu-khop-ban-nhap",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/wp1919-r2.md:36,43,72 buộc mốc khớp đúng 1 chỗ bằng tách + và kiểm mốc trong A2; goi/ban-nhap-wp1919.patch:78-81 đã tách '\"--workspace\", ' + 'str(ws),' nên không còn tự khớp trong MUTANTS."
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "chi-tiet-do-luong-va-co-lap-nho",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã vá A4/A6/A8 và ghi nhận duyệt băm ở mục 8 (ops/specs/wp1919-r2.md:45,47,49,8); còn sót cờ --ra/--gom THU_MUC --n 16/KQ_MANH=success và xung đột '--gom đạt' khi nền đỏ ở A5 (packet_loop_test_manh.py:1-179), câu chữ M4/A7/§7, và chi tiết bản nháp (_kho_mot_commit gọi nhầm chot_kho thay vì chot_head, thiếu env cô lập tường minh, ws.is_dir(), thiếu PYTHONDONTWRITEBYTECODE=1)."
    }
  ]
}
```
KET_LUAN: approve

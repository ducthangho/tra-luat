Tôi đã review lượt 3 của đặc tả `wp2184-r1.md` theo `prompt3.md`, chỉ đọc. Không sửa hay tạo tệp nào trong repo. Phần đo chạy ngoài repo, trong `%TEMP%\wp2184r3`: tôi dựng M1 đúng như đặc tả mô tả, gồm cả 9 đột biến, trên Python 3.13.1, PyYAML 6.0.3, `CSafeLoader=True`.

## 1. Xác minh đối tượng

| Mục | Kỳ vọng | Đo được |
|---|---|---|
| `HEAD` | `51206e497c83a8082489569c73fff634745b3dca` | khớp |
| `HEAD^{tree}` | `91c13a5d3721448246f395fdae5ecbcde0de07f3` | khớp |
| sha256 `ops/specs/wp2184-r1.md` | `93f24d59…c7a4f9` | khớp |
| Diff so `f99f9a6` | đúng 1 tệp | `A ops/specs/wp2184-r1.md`, cây làm việc sạch |
| Diff so lượt 2 (`dfd4522`) | | 1 tệp, +8/−7 dòng, chỉ ở các dòng 47, 86, 93, 140, 143–144, 151, 160 |

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | class_slug | Mức | Nhãn | Bằng chứng tự đo |
|---|---|---|---|---|
| F1 | `nghiem_thu_khong_phan_biet_chot` | P2 | **ĐÃ VÁ THẬT** | Fixture ở dòng 140, `base: &b [\n  muc # ghi chu\n]\nland_obligations: *b`: `safe_load` ra `dict` (`{'base': ['muc'], 'land_obligations': ['muc']}`), M1 chặn tại `land_obligations.[0]:2:# ghi chu`. Đột biến 8 trả `ok`, tức bị giết, và fixture này là ca duy nhất giết nó. |
| F4 | `am_tinh_gia_cu_phap_bien` | P3 | **VÁ HỜ** | **Đã đóng:** cả 4 ca lượt 2 nêu nay bị chặn (`- &a M8 tren #2172` · `- !!str M8 tren #2172` · `ghi_chu: &x xong PR #2172` · `ghi_chu: !!str xong #2172`). Đột biến 9 bị giết bởi đúng 4 ca này.<br>**Còn lỗ cùng lớp (âm tính giả):** có dấu chỉ báo (`-`, `:`, anchor) rồi một chú thích cùng dòng, và nội dung thật nằm ở dòng nối tiếp phía dưới. Ba ca đo được, cả ba M1 đều trả `ok`:<br>• `ghi_chu: #2172 da xong,\n  con lai cho sau` → `{'ghi_chu': 'con lai cho sau'}`<br>• `land_obligations:\n  - #2172 ban ghi M8\n    tiep theo` → `['tiep theo']`<br>• `  - &a #2172 ban ghi\n    tiep theo` → `['tiep theo']`<br>**Cơ chế:** nhánh (ii) ở dòng 94 chỉ xét nút **rỗng** nằm cùng dòng với dấu chỉ báo. Nhánh (i) chỉ xét chú thích nằm **sau** `ScalarToken`. Ở các ca trên, nút là scalar plain không rỗng và nằm ở dòng sau, nên lọt cả hai nhánh. Điều này mâu thuẫn với lời khai ở dòng 87 ("bắt cả giá trị … bị cắt ngay sau `-`, `:`") và dòng 96 ("**mọi** chú thích cùng dòng … trên nút giá trị scalar không nháy").<br>**Mức độ thực tế:** trong 315 lease lịch sử có 39 scalar plain nhiều dòng, nên việc gói dòng là phổ biến. Chưa lease nào có đúng mẫu này (0/315). |
| F5 | `can_cu_khong_khop_do` | P3 | **ĐÃ VÁ THẬT** | `git ls-remote` cho `refs/tags/luu-tru/ops/wp2172-r2-g1-lease` = `5251d6ec5cb72d5cc4aa535bb3dcaed5cbb335e0`, khớp neo ở dòng 47. Đây là tag nhẹ, không có dòng `^{}`. Riêng nội dung dòng 89 và 94 tại commit ấy thì **KHÔNG ĐO ĐƯỢC**: lệnh fetch vào kho tạm ngoài repo bị từ chối quyền. |
| F2 | `phan_loai_windows_sai_can_cu_m3` | P2 | ĐÃ VÁ THẬT, không hồi quy | §4 dòng 168 dừng ở bước 2 nhờ dòng khai `windows: required` (dòng 28), khớp ADR-0060 M3. |
| F3 | `mien_cong_dat_truoc_khong_neo` | P2 | ĐÃ VÁ THẬT, không hồi quy | Dòng 175 vẫn ghi không đặt sẵn miễn cổng nào. |
| F6 | `hanh_vi_bien_chua_khai` | P3 | ĐÃ VÁ THẬT, không hồi quy | Dòng 78 (bọc ngoại lệ) và dòng 114 (`rc 8` trước `rc 9`) còn nguyên. Trên master, `lenh_kiem_github` vẫn gọi `_doc_yaml(a.tep)` trước `kiem_github` (`ops/lease_publish.py:2829`). |

**Các phép đo khác:**
- **Ca âm:** 19/19 ca A1/A2 bị chặn, đường dẫn và số dòng đúng. Ca `[5]` vẫn bị bắt sau khi sửa `[0]`.
- **Ca dương:** 15/15 trả `ok`, không ca nào bị báo oan. Gồm 14 ca đặc tả nêu, cộng một ca CRLF tôi tự thêm.
- **Đột biến:** cả 9 bị giết, 0 sống. Mỗi đột biến chết bởi đúng fixture đặc tả đã nêu.
- **Đo nền §1:** lặp lại được trên 315 lease. Có 2 vết cắt trong `land_obligations` (`wp1509-r2-g2`, `wp1509-r3-g3`) và 23 vết `#<số>` ở trường khác, khớp với đặc tả.

## 3. Finding mới hoặc còn mở

1. **[P3] `am_tinh_gia_cu_phap_bien`, F4, `ops/specs/wp2184-r1.md:87`, `:94`, `:96`.** Chú thích nằm sau dấu chỉ báo, còn nội dung scalar nằm ở dòng nối tiếp. Ba ca ở bảng trên đều lọt. Hai hướng sửa:
   - Khoá bảng dấu chỉ báo theo `toks[i+1].start_mark.index`, rồi khớp với scalar plain bắt đầu đúng ở vị trí đó. Thêm ca A1/A2 và một đột biến nhắm đúng nhánh này.
   - Hoặc khai rõ đây là ranh giới cố ý không phủ ở M1 mục 4, và nới chữ "mọi" ở dòng 96 cho khớp.

   **Lớp này nay đã xuất hiện ở ba lượt review (1, 2, 3).** Theo ADR-0068 Q1 mục 7, phiên giữ việc phải dừng vá, xét lại cách làm và ghi một mục sổ `loai: xet_lai_cach_lam`. Việc này không phải điểm hỏi chủ kho, trừ khi rơi vào E1 hoặc E3.

2. **[P3] `so_dem_lech_noi_bo` (mới, F7), `ops/specs/wp2184-r1.md:184`.** §5 vẫn ghi "Bảo đảm toàn bộ **8** đột biến A4", trong khi A4 (dòng 151) nay đòi "Tối thiểu **9**" và liệt kê 9. Lệch này do chính bản vá F4 sinh ra: tăng số ở A4 mà quên cập nhật §5. Sửa thành "9".

## 4. Bảng lớp lỗi

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| F1 | `nghiem_thu_khong_phan_biet_chot` | P2 | Đóng |
| F2 | `phan_loai_windows_sai_can_cu_m3` | P2 | Đóng |
| F3 | `mien_cong_dat_truoc_khong_neo` | P2 | Đóng |
| F4 | `am_tinh_gia_cu_phap_bien` | P3 | **Mở** (vá hờ; lượt thứ ba ⇒ checkpoint Q1.7) |
| F5 | `can_cu_khong_khop_do` | P3 | Đóng |
| F6 | `hanh_vi_bien_chua_khai` | P3 | Đóng |
| F7 | `so_dem_lech_noi_bo` | P3 | **Mở** (mới) |

Tổng: 0 P0 · 0 P1 · 0 P2 mở · 2 P3 mở. Theo ADR-0060 M1, mỗi P3 còn mở phải được đóng có bằng chứng, hoặc chủ kho miễn neo SHA, trước khi merge.

## 5. Phân loại Windows theo đúng thứ tự ADR-0060 M3, kèm M9

**Diff hiện tại (chỉ có `ops/specs/wp2184-r1.md`):**
1. **Bước 1:** không áp. Đây không phải làn lưu trữ M8, và làn ấy cũng không nhận `ops/specs/**`.
2. **Bước 2:** không có đường dẫn nào trong danh sách. Token không xét vì tệp là `*.md`. Nhưng đặc tả khai `windows: required` ở dòng 28, nên kết quả là **`required`** và dừng ở đây.
3. **Bước 3 và 4:** không xét.

**Packet mã (`ops/lease_publish.py`, `ops/lease_publish_test.py`):** bước 1 không áp. Bước 2 khớp nhờ dòng khai `windows: required`, nên **`required`**. Kết luận ở §4 của đặc tả là đúng.

**M9:**
- Diff đặc tả hiện tại không chạm `ops/**/*.py`, nên `full_mutant_audit` là `not_required`.
- Packet mã chạm `ops/**/*.py`, nên **`required`**. Kết luận ở §4 của đặc tả là đúng.

KET_LUAN: approve

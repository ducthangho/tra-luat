Reviewed commit: de035ded62388536dc151b0f2db540db72914805

**Review độc lập đặc tả wp2019 r1, lượt 1.** Có 3 P1 và 1 P2 còn mở. Đã ghi `ket-qua.json` đúng đường dẫn yêu cầu. `kiem-verdict` trả rc 0.

### Kết quả kiểm tra 1–7

1. **Danh tính đạt.** SHA-256 đặc tả là `7b0d13f3402efb059051098f0260d127cb944413d438d2f31cbfee7d876e7f63`. H chỉ thêm `ops/specs/wp2019-r1.md` so với cha `2d9dfb9`. Kho sạch.

2. **Lỗi có thật.** Tại H, `nhanh_packet` dòng 238–246 nhận nhánh thừa hưởng lease. Đo trên `claude/wp8` sau squash lease 7 vào master, cả tạo tag, xoá nhánh, đóng PR và dọn clone đều ghi `se_lam` khi gọi `--packet 7`.

3. **B1–B8 chưa đủ.** Chạy lại các đường tách, merge, squash, đổi tên, sửa bia mộ, bàn giao nhánh và hai replay cuối #1977. Khi không nêu tên, bản nháp không tự nhận các nhánh ấy. Tên chứa `@` đạt, SHA hoa hoặc trộn hoa thường trả 2, nhánh mặc định và SHA cũ trả 3, fork còn mở, `--land-pr` nhận nhánh lease đã xoá. Quyết định giao người chạy xác nhận chủ nhánh không tự nó trái ADR. Lời bảo đảm dòng 43–44 vượt quá các chốt được đặc tả.

4. **Nghiệm thu chưa đủ.** Đo đúng 22/22 ca, 25/25 đột biến bị giết, không neo hỏng. Bốn đột biến bổ sung sống sót. Gương dựng lại có 445 nhánh, 155 packet, tự nhận 0. wp1488 gợi ý 7 so với 41 theo luật cũ, wp219 là 0 so với 443. Ruff F sạch cả hai phía, doctrine-scan ở H kèm skill nháp rc 0.

5. **Phạm vi.** Ba tệp đúng write_set. Hai patch cộng gộp +284 dòng, trừ wp2020 +130 còn +154, trong trần. `depends_on` phù hợp giao tệp. Năm verdict #1977 xác nhận đúng một lớp kế thừa theo Q3. D3–D5 giữ chốt hiện tại. D7, D8 còn khoảng hở dưới đây. `_d5_don_rac` nhận hai biên nhận có `chuyen_lich` khi giả lập hai điều kiện áp cổng và nhả lease đạt. D10 không tự kiểm đủ danh sách đối tượng bị bỏ qua.

6. **Windows `not_required`.** Diff H khớp M3 bước 3. Riêng phạm vi thi công dự kiến, bước 1 không thuộc M8, bước 2 không khớp đường dẫn hay từ khoá thêm sửa, bước 3 không khớp vì có Python, bước 4 chốt `not_required` do xử lý đối số và dữ liệu sẵn có. M9 bắt buộc `full_mutant_audit` cho mã thi công.

7. **Săn thêm**
   - SHA cục bộ khác máy chủ, đọc `xu_ly_git`, `xu_ly_nhanh_cuc_bo` — LỖI.
   - PR đổi đầu sau liệt kê, đọc `lenh_pr`, `dong_pr` — LỖI.
   - Clone lồng trong scratch, đọc `lenh_may`, `xu_ly_thuong` — LỖI.
   - PR fork trùng tên và SHA, đọc `pr_cua_packet` — KHÔNG PHẢI LỖI.

### Findings và bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| S-01 | `khong-neo-sha-cuc-bo` | P1 | mở |
| S-02 | `dong-pr-theo-anh-chup-cu` | P1 | mở |
| S-03 | `xoa-de-quy-vuot-pham-vi-packet` | P1 | mở |
| S-04 | `thieu-phan-chung-dieu-kien-doc-lap` | P2 | mở |

**S-01 — dòng 43–44, 58, 64.** Nêu `claude/wp7@b2b39f2…`, đặt HEAD clone và nhánh cục bộ cùng tên tại `b53f456…` đã gộp. `may --ap-dung` xoá cả hai. Bổ sung đối chiếu SHA cho mọi đối tượng Git cục bộ, giữ khi lệch hoặc không đo được. Điều chỉnh giao diện phụ thuộc wp2020 nếu cần.

**S-02 — dòng 43–44, 56–57, 75.** Tiêm đổi `head.sha` PR #12 ngay trước POST comment từ `84ebff2…` sang `df2d37f…`. PR vẫn đóng, biên nhận ghi SHA cũ. Quy định đo lại trước tác động, xử lý thay đổi và giới hạn bảo đảm khi thao tác đóng không có CAS. Thêm ca cạnh tranh.

**S-03 — dòng 58, 70–72.** Đặt clone `claude/wp8` trong scratch có `.don-rac.json` khai packet 7 đã đóng, làm cũ cây. Không `--nhanh`, `may --ap-dung` vẫn xoá cả cây và clone. Kiểm tra thư mục Git lồng trước mọi phép gỡ đệ quy, giữ cây nếu có đối tượng ngoài phạm vi.

**S-04 — dòng 48–57, 70–77.** Các đột biến chỉ lấy nhánh đầu, bỏ nhánh nêu khỏi chứng minh land, luôn ghi `giu` cho PR gợi ý, bỏ riêng lọc `ops/` của gợi ý đợt 1 đều sống. Bổ sung ca phân biệt từng vế và đột biến tương ứng.

**Chưa đo được:** trạng thái lease/PR trực tuyến, CI, Windows thật và cổng đóng WP đầu cuối. Chỉ chạy test tập trung theo yêu cầu.

KET_LUAN: changes_requested

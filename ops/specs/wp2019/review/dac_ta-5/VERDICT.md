Reviewed commit: a01dfcf499460fea12c4c8d8696cb89ae962f2a8

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **S-04 — ĐÃ VÁ THẬT.** Dòng 97–107. Sinh 108 đột biến khác nhau. Ép đúng/sai hai bộ lọc dòng nháp 250 và 393 đều bị giết. Bỏ riêng phép gán 466 hoặc 467 vẫn đóng PR trước khi sập, nhưng N5 đã loại rõ phép bỏ gán và không công nhận sập sau ghi. Đột biến bỏ loại PR land bị n15 giết.
- **S-05 — ĐÃ VÁ THẬT.** Dòng 64–66, 93–95. Chạy lại n14, tag giữ `3c41186b`, nhánh ở `ba20202a`. Không PR mở thì CAS báo `loi`, rc 4. Có PR #30 mở thì `giu/D5.3`, rc 0. Cả hai khớp B4 và N2.

## Kết quả kiểm tra

1. **Danh tính.** H và SHA-256 đặc tả khớp. Checkout sạch. Diff trực tiếp từ `783301a` còn sáu tệp Python khác biệt do H thiếu hai merge #2013, #2014. Merge-base là `2d9dfb9`. Diff ba chấm chỉ thêm 11 tệp dưới `ops/specs`.

2. **Lỗi có thật.** Tại H, `nhanh_packet` dòng 238–246 nhận nhánh thừa hưởng lease. Sau squash lease 7 vào master, `claude/wp8` được dự kiến tạo tag, xoá nhánh, đóng PR và gỡ clone tại ba nơi gọi dòng 379, 457, 620.

3. **B1–B8.** Chạy lại sáu đường mang lease, hai replay cuối #1977 và các ca worktree. Không nêu tên thì không tự nhận đối tượng tương ứng. Tên chứa `@` đạt. SHA hoa hoặc trộn hoa thường trả 2, SHA cũ và nhánh mặc định trả 3. Fork còn mở. Quyết định giao người chạy xác nhận chủ nhánh phù hợp phạm vi ADR.

4. **Nghiệm thu.** 36/36 ca đạt, 52/52 đột biến trong bảng bị giết đúng ca đích, không neo hỏng. Gương 445 nhánh, 155 packet, tự nhận 0. wp1488 gợi ý 7 so với 41 cũ, wp219 gợi ý 0 so với 443 cũ. Ruff F sạch hai phía, `doctrine-scan` gồm skill nháp rc 0.

5. **Phạm vi.** Ba tệp, +325 dòng, đúng write_set và trần. Phụ thuộc wp2020 hợp lý. Năm verdict #1977 xác nhận đúng một lớp kế thừa. Không thấy xung đột D3–D5, D7, D8, D10 hay Q3. Cổng nhận hai biên nhận có `chuyen_lich` khi giả lập điều kiện áp cổng và nhả lease đạt.

6. **Windows `not_required`.** Diff đặc tả khớp M3 bước 3. Thi công dự kiến không khớp bước 1, 2, 3. Chốt bước 4 vì thay đổi xử lý đối số, dữ liệu và lời gọi có sẵn. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - PR land vừa merge, đọc `lenh_pr` — **LỖI BẢN NHÁP**. Không nêu tên vẫn ghi gợi ý, nêu SHA mới ghi `khong_do_duoc`. N4 dòng 99 đã yêu cầu không ghi mục. Khi thi công cần loại PR land trước cả hai đường.
   - Fork trùng tên và SHA, đọc `pr_cua_packet` — **KHÔNG PHẢI LỖI**.
   - D5 giữ trước CAS, đọc `xet_xoa` — **KHÔNG PHẢI LỖI**.
   - Kho lồng trong scratch hoặc sao lưu cũ, đọc `lenh_may` — **KHÔNG PHẢI LỖI** trong phạm vi đã khai của đặc tả.

## Bảng lớp

| ID trước | class_slug | Trạng thái |
|---|---|---|
| S-04 | `thieu-phan-chung-dieu-kien-doc-lap` | Đóng |
| S-05 | `bao-dam-sha-vuot-qua-cas-xoa` | Đóng |

Không có finding mới trên đặc tả. Hội tụ lượt 4→5 đạt 2/2.

**Chưa đo được** toàn bộ 108 đột biến tự động, CI, Windows thật và cổng đóng WP đầu cuối.

Đã ghi `ket-qua.json`. `kiem-verdict --truoc` rc 0. Bỏ `--truoc` trả 12 vì cổng bắt buộc tiền nhiệm từ lượt hai.

KET_LUAN: approve

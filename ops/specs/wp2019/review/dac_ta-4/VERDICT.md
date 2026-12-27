Reviewed commit: 4d66494a521910037a6bc658250aae0c34544d59

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **S-04 — VÁ HỜ.** `n06` đã giết đột biến `dot1_bo_ops`. Bốn ca đổi trạng thái hoặc SHA của PR đều đạt, không comment. Tuy nhiên, phép sinh và phân hạng đột biến mới vẫn bỏ sót điều kiện và chấp nhận hai trường hợp đã đóng PR trước khi sập.
- **S-05 — VÁ HỜ.** Chạy lại phản chứng cũ, tag giữ SHA `1078d1d1`, nhánh đổi sang `f7295ffe`, CAS chặn xoá, rc 4. Khi thêm PR đang mở trên cùng nhánh, D5.3 giữ nhánh trước CAS và trả rc 0, trái bảo đảm B4.

## Kết quả kiểm tra

1. **Danh tính.** H và SHA-256 đặc tả khớp. Checkout sạch. Diff trực tiếp từ `783301a` còn sáu tệp Python khác biệt do H thiếu hai merge #2013, #2014. Merge-base là `2d9dfb9`. Diff ba chấm chỉ thêm tám tệp dưới `ops/specs`.

2. **Lỗi có thật.** Tại H, `nhanh_packet` dòng 238–246 nhận nhánh thừa hưởng lease. Sau squash lease 7 vào master, `claude/wp8` được dự kiến tạo tag, xoá nhánh, đóng PR và gỡ clone tại ba nơi gọi dòng 379, 457, 620.

3. **B1–B8.** Chạy lại sáu đường mang lease, hai replay cuối #1977 và ca worktree. Không nêu tên thì không tự nhận nhánh, PR hay clone tương ứng. Tên chứa `@` đạt. SHA hoa hoặc trộn hoa thường trả 2, SHA cũ và nhánh mặc định trả 3. Fork còn mở. Người chạy xác nhận chủ nhánh phù hợp ADR. B4 còn bảo đảm quá rộng.

4. **Nghiệm thu.** Đo 34/34 ca đạt, 49/49 đột biến trong bảng bị giết, không neo hỏng. Gương 445 nhánh, 155 packet, tự nhận 0. wp1488 gợi ý 7 so với 41 cũ, wp219 gợi ý 0 so với 443 cũ. Ruff F sạch hai phía, doctrine-scan gồm skill nháp rc 0. N5 chưa đủ bằng chứng.

5. **Phạm vi.** Ba tệp, +286 dòng, đúng write_set và trần. Phụ thuộc wp2020 hợp lý. Năm verdict #1977 xác nhận đúng một lớp kế thừa. D3–D5 giữ cơ chế hiện tại, D7 bổ sung đo lại, D8 được giới hạn rõ. Cổng D10 nhận hai biên nhận có `chuyen_lich` khi giả lập điều kiện áp cổng và nhả lease đạt. S-04 xuất hiện lần bốn, cần mục sổ mới theo Q4. Revision 2 hết lượt review.

6. **Windows `not_required`.** Diff đặc tả khớp M3 bước 3. Thi công dự kiến không khớp bước 1, 2, 3. Chốt bước 4 vì thay đổi xử lý đối số, dữ liệu và lời gọi có sẵn. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - Sập sau PATCH, đọc `dong_pr` và `sinh19.py` — LỖI.
   - D5 giữ trước CAS, đọc `lenh_nhanh` và `xet_xoa` — LỖI.
   - PR land đổi giữa liệt kê và chứng minh, đọc `lenh_pr` — LỖI trong lời khai tương đương.
   - Fork trùng tên và SHA, đọc `pr_cua_packet` — KHÔNG PHẢI LỖI.

## Findings và bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| S-04 | `thieu-phan-chung-dieu-kien-doc-lap` | P2 | mở |
| S-05 | `bao-dam-sha-vuot-qua-cas-xoa` | P2 | mở |

**S-04 — dòng 99–107.** Sinh được 111 đột biến riêng biệt nhưng không có `loc T` cho hai bộ lọc dòng nháp 250, 393. Thay riêng dòng 466 hoặc 467 bằng `pass` đều khiến PR #12 đã đóng rồi mới `NameError`, rc 1, mất biên nhận. Hai SAP này không đạt N5. Bỏ loại `--land-pr` cũng làm đổi biên nhận khi PR vừa merge. Cần kiểm đủ bộ lọc, đo tác dụng trước khi sập và xét tương đương cả biên nhận.

**S-05 — dòng 48–50, 64–65, 93–94.** Thêm PR #30 đang mở vào phản chứng tạo tag. Tag ở `a777115f`, nhánh ở `c05846d1`, kết quả `giu/D5.3`, rc 0. Giới hạn lời hứa rc 4 vào lần thử xoá có CAS phát hiện lệch và thêm ca nghiệm thu cho đường giữ trước CAS.

**Chưa đo được** toàn bộ đột biến tự động, CI, Windows thật và cổng đóng WP đầu cuối. Hội tụ lượt 3→4 là 0/2, không có lớp mới hoặc tái mở.

Đã ghi `ket-qua.json`. `kiem-verdict --truoc` rc 0. Bỏ `--truoc` trả 12 vì cổng bắt buộc tiền nhiệm từ lượt hai.

KET_LUAN: changes_requested

Reviewed commit: df4276b54168e70a46667e46b88c41268d53d91d

**Review độc lập đặc tả wp2019 r1, lượt 2.** Còn 2 P1 và 1 P2 mở. Đã ghi `ket-qua.json` đúng đường dẫn yêu cầu. `kiem-verdict --truoc` trả rc 0.

### ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S-01 | VÁ HỜ | Clone và nhánh kho chính lệch SHA được giữ. Nhánh phụ lệch SHA trong clone vẫn bị xoá theo cây. |
| S-02 | ĐÃ VÁ THẬT | Đổi SHA trước PATCH thì PR còn mở. Đổi khi PATCH thì ghi `loi`, không comment. Đổi ngay trước POST như lượt 1 xảy ra sau lần đo cuối, ngoài bảo đảm đã thu hẹp. |
| S-03 | VÁ HỜ | Scratch chứa clone khác được giữ. Kho bare lồng và clone trong cây sao lưu hết hạn vẫn bị xoá. |
| S-04 | VÁ HỜ | Bốn đột biến cũ đều bị giết. Ba đột biến độc lập bổ sung sống sót. |

### Kết quả kiểm tra 1–7

1. **Danh tính đạt.** SHA-256 đặc tả khớp `a28b64bed9a3c7f39794e052b0bb11822e54b80206f78877f470d0b42325b91d`. Diff từ `base_sha` chỉ thêm ba tệp dưới `ops/specs`. Kho sạch.

2. **Lỗi có thật.** Tại H, `nhanh_packet` dòng 238–246 nhận nhánh thừa hưởng lease. Sau squash lease 7 vào master, cả tag, xoá nhánh `claude/wp8`, đóng PR và gỡ clone đều ghi `se_lam`.

3. **B1–B8 chưa đủ.** Chạy lại sáu đường mang lease và hai replay cuối #1977 khi không nêu tên, không có tác động dự kiến lên nhánh khác. Tên chứa `@` đạt. SHA hoa hoặc trộn hoa thường trả 2, nhánh mặc định và SHA cũ trả 3. Fork còn mở. Giao người chạy xác nhận chủ nhánh không tự nó trái ADR. B6 còn hai lớp lỗi.

4. **Nghiệm thu chưa đủ.** Đo 30/30 ca đạt, 47/47 đột biến bị giết, không neo hỏng. Ba đột biến bổ sung sống sót. Gương dựng lại có 445 nhánh, 155 packet, tự nhận 0. wp1488 gợi ý 7 so với 41 theo luật cũ, wp219 là 0 so với 443. Ruff F sạch, doctrine-scan kèm skill nháp rc 0.

5. **Phạm vi.** Ba tệp đúng write_set, hai patch cộng gộp +433 dòng, trừ wp2020 +130 còn khoảng +303, trong trần. Phụ thuộc phù hợp giao tệp. Năm verdict #1977 xác nhận đúng một lớp kế thừa theo Q3. D3–D5 giữ chốt hiện tại, D7 đã bổ sung đo lại, D8 còn lỗi. `_d5_don_rac` nhận hai biên nhận có `chuyen_lich` khi giả lập điều kiện áp cổng và nhả lease đạt. D10 không kiểm đủ đối tượng bị bỏ sót.

6. **Windows `not_required`.** Diff H khớp M3 bước 3. Phạm vi thi công dự kiến không thuộc M8 ở bước 1, không khớp đường dẫn hay từ khoá bước 2, có Python nên qua bước 3. Chốt bước 4 `not_required` vì xử lý đối số, dữ liệu Git và duyệt cây bằng API sẵn có. M9 bắt buộc `full_mutant_audit` cho mã thi công.

7. **Săn thêm**
   - Nhánh phụ lệch SHA, đọc `xu_ly_git` và `neo_may_chu` — LỖI.
   - Kho bare lồng, đọc `co_git_long` — LỖI.
   - Xoá sao lưu vượt phạm vi, đọc `xu_ly_sao_luu_cu` — LỖI.
   - Fork trùng tên và SHA, đọc `pr_cua_packet` — KHÔNG PHẢI LỖI.

### Findings và bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| S-01 | `khong-neo-sha-cuc-bo` | P1 | mở |
| S-02 | `dong-pr-theo-anh-chup-cu` | — | đóng |
| S-03 | `xoa-de-quy-vuot-pham-vi-packet` | P1 | mở |
| S-04 | `thieu-phan-chung-dieu-kien-doc-lap` | P2 | mở |

**S-01 — dòng 62–66, 87.** Nêu đúng hai nhánh. Clone checkout `claude/wp7` đúng SHA, nhánh phụ `ops/wp7-lease` tại `ae6f42c8` thay vì `bd9cd251`. Chạy thật xoá clone. Phải kiểm SHA mọi nhánh được nêu sẽ mất khi gỡ cây.

**S-03 — dòng 62–66, 87–88.** `git clone --bare` vào `c/child.git` chứa ref wp8. Làm cũ clone 7 rồi chạy thật, cả cây biến mất. Cây sao lưu hết hạn chứa clone 8 cũng bị xoá khi không nêu tên. Bảo vệ mọi đường gỡ đệ quy, nhận cả kho bare, giữ khi không đo được.

**S-04 — dòng 78–90.** Bỏ riêng kiểm trạng thái trước đóng hoặc trước comment đều sống ở n12. Bỏ SHA gợi ý vẫn sống ở n08. Thêm ca đổi riêng trạng thái, kiểm SHA từng gợi ý và đột biến tương ứng.

**Chưa đo được** trạng thái trực tuyến, CI, Windows thật và cổng đóng WP đầu cuối. Chỉ chạy test tập trung.

KET_LUAN: changes_requested

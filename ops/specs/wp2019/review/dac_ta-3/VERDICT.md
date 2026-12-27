Reviewed commit: b5876e18512a0f06e808b16fc09d45d0cd87b6f0

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **S-01 — ĐÃ VÁ THẬT về phạm vi đặc tả.** Trên cả nền `f3f9ccf` và nháp r2, clone có HEAD lệch SHA, nhánh cục bộ lệch SHA và clone có nhánh phụ lệch SHA đều bị gỡ khi commit đã có trên máy chủ. Dòng 49–51, 68–69, 75–76 đã giới hạn rõ bảo đảm. Rủi ro D8 vẫn còn.
- **S-03 — ĐÃ VÁ THẬT về phạm vi đặc tả.** Cả hai bản đều xoá clone chứa kho bare wp8, scratch có dấu 7 chứa clone 8 và sao lưu hết hạn chứa clone 8. R2 công khai loại các kiểm tra này khỏi phạm vi. Không thấy hồi quy trong các ca đã đo.
- **S-04 — VÁ HỜ.** Bốn ca đổi trạng thái hoặc SHA trên nền đều có comment. R2 không comment cả bốn, ghi đúng `khong_do_duoc` hoặc `loi`. Các đột biến cũ đã bị giết. Một đột biến độc lập khác vẫn sống.

## Kết quả kiểm tra

1. **Danh tính.** H và SHA-256 đặc tả khớp. Diff trực tiếp `783301a..H` còn sáu tệp Python khác biệt do H thiếu hai merge #2013, #2014. Merge-base là `2d9dfb9`. Diff ba chấm chỉ thêm sáu tệp dưới `ops/specs`. Checkout sạch.

2. **Lỗi có thật.** Tại H, `nhanh_packet` dòng 238–246 nhận nhánh thừa hưởng lease. Sau squash lease 7 vào master, `claude/wp8` được dự kiến tạo tag, xoá nhánh, đóng PR và gỡ clone ở ba nơi gọi dòng 379, 457, 620.

3. **B1–B8 chưa đủ.** Chạy lại sáu đường mang lease, hai replay cuối #1977 và các ca worktree. Không nêu tên thì không tự nhận nhánh, PR hay clone tương ứng. Tên chứa `@` đạt. SHA hoa, trộn hoa thường trả 2, SHA cũ và nhánh mặc định trả 3. Fork còn mở. Giao người chạy xác nhận chủ nhánh phù hợp ADR. Bảo đảm tạo tag còn quá rộng.

4. **Nghiệm thu.** Đo 30/30 ca đạt, 47/47 đột biến bị giết, không neo hỏng. Gương 445 nhánh, 155 packet, tự nhận 0. wp1488 gợi ý 7 so với 41 cũ, wp219 gợi ý 0 so với 443 cũ. Ruff F sạch hai phía, doctrine-scan gồm skill nháp rc 0. N5 còn thiếu phản chứng.

5. **Phạm vi.** Ba tệp, +255 dòng, đúng write_set và trần. Phụ thuộc wp2020 hợp lý. Năm verdict #1977 xác nhận đúng một lớp kế thừa. D3–D5 giữ cơ chế hiện tại, D7 bổ sung đo lại, D8 được cắt rõ. Cổng D10 nhận hai biên nhận có `chuyen_lich` khi giả lập điều kiện áp cổng và nhả lease đạt. S-04 xuất hiện lần ba, cần checkpoint Q4.

6. **Windows `not_required`.** Diff đặc tả theo merge-base khớp M3 bước 3. Thi công dự kiến qua bước 1, không khớp bước 2, có Python nên qua bước 3. Chốt bước 4 vì chỉ xử lý đối số, dữ liệu và lời gọi có sẵn. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - Đổi nhánh trước push tag, đọc `lenh_nhanh` — LỖI.
   - Bỏ lọc `ops/` trên ứng viên đợt 1, đọc `n06`, `n08` — LỖI.
   - Fork trùng tên và SHA, đọc `pr_cua_packet` — KHÔNG PHẢI LỖI.

## Findings và bảng lớp

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| S-01 | `khong-neo-sha-cuc-bo` | — | đóng |
| S-03 | `xoa-de-quy-vuot-pham-vi-packet` | — | đóng |
| S-04 | `thieu-phan-chung-dieu-kien-doc-lap` | P2 | mở |
| S-05 | `bao-dam-sha-vuot-qua-cas-xoa` | P2 | mở |

**S-04 — dòng 62, 83–98.** Bỏ riêng lọc `ops/` của `ung_vien` vẫn `SONG_SOT` ở n06. Tạo `ops/wp7-spec` chỉ chứa đặc tả, gộp master, nêu đúng SHA ở đợt 1. Bản đột biến xoá nhánh, bản gốc giữ. Thêm ca và đột biến riêng cho từng vế lọc ứng viên lẫn gợi ý.

**S-05 — dòng 48, 62, 89.** Đổi `ops/wp7-lease` sang master ngay trước push tag. Tag vẫn được tạo tại `091e816a`, trong khi nhánh đã sang `317fe7f9`. CAS chặn xoá, rc 4. Cả nền và nháp đều vậy. Thu hẹp bảo đảm theo từng thao tác, khai khe tạo tag và thêm nghiệm thu đổi SHA giữa chừng.

**Chưa đo được** CI, Windows thật và cổng đóng WP đầu cuối. Đã ghi `ket-qua.json`, kiểm `kiem-verdict --truoc` rc 0. Không truyền `--truoc` trả 12 vì cổng bắt buộc tiền nhiệm từ lượt hai.

KET_LUAN: changes_requested

Reviewed commit: 4a285ea600b12318811f4e7e0de01772533afcc8

**Yêu cầu sửa đặc tả r2.** Còn một lớp P1 mở. Đã ghi [ket-qua.json](../runs/5177906f/ket-qua.json) và kiểm `kiem-verdict --truoc` đạt rc 0.

### ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S-01 | VÁ HỜ | Các phản chứng tách, merge, squash, đổi tên và sửa bia mộ trên nhánh wp8 đều đạt. Hai nhánh thật chuyển quyền sang packet khác vẫn bị nhận nhầm theo B2. |
| S-03 | ĐÃ VÁ THẬT | Worktree ngoài tại SHA 8 có index trong clone 7, nội dung staged khác tệp làm việc. Cả hai chế độ đều giữ clone với `D8.worktree`. |
| S-04 | ĐÃ VÁ THẬT | Đúng một khai báo tại dòng 4. Ngân sách và đường dừng khớp ADR-0069 Q2–Q3. |

S-02 không tái phát. `m12c` đạt, đo thêm worktree 8 khác SHA trong kho chung cũng được bỏ qua.

### Kết quả kiểm tra

1. **Danh tính đạt.** SHA-256 `dec9cb48ee87198d08de793c29ba4a6fe6eb8c5a68b952ebd97add00c7f376a2`. H chỉ thêm đặc tả r2. Cha `4871f6c5` chỉ thêm r1, ông `fa8ba864` trùng master trên gương.

2. **Lỗi gốc có thật.** Luật cũ nhận 436/438 nhánh cho packet 219. Fixture xác nhận cả ba nơi gọi `don_rac.py:379,457,620` xử lý nhầm nhánh, PR và clone 8.

3. **B1–B6 chưa đủ.** B1, B3–B5 đạt các ca tập trung. B6 trả mã 3 khi thiếu lease. Tiền đề B2 có phản chứng thật, dẫn đến S-01.

4. **Nghiệm thu.** 34/34 ca đạt, 22/22 đột biến bị giết, không neo hỏng, Ruff F sạch. Gương dựng lại xác nhận 1488 từ 41 xuống đúng bảy tên và SHA, 1547 từ 337 xuống 1, 219 từ 443 xuống 0, 1923 và 1579 giữ nguyên 4 và 5. Cần bổ sung ca chuyển quyền.

5. **Phạm vi.** Lease wp2003 giữ đúng hai tệp. Bản nháp áp sạch lên `d32c7f8f`, thêm 174 dòng, dưới trần 6 tệp/450 dòng. Ba OID ADR đạt kiểm tra lịch sử. Đây là lượt 1/2 của revision 2/3. S-01 còn nguy cơ trái ADR-0070 D7–D8.

6. **Windows `not_required`.** Diff H dừng M3 bước 3 vì chỉ Markdown. Diff thi công dự kiến không khớp bước 1–3, chốt bước 4 vì dùng Git qua hàm sẵn có, không thêm phụ thuộc nền tảng. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - Fast-forward, gộp master, trùng master, nhánh đã gộp — B2 và fixture Git — **KHÔNG PHẢI LỖI**.
   - Xoá hẳn lease — B2 và ba lệnh — **KHÔNG PHẢI LỖI**, bỏ qua an toàn.
   - Bàn giao packet nhưng giữ tên nhánh cũ — lịch sử và cây Git trên gương — **LỖI**, S-01.
   - Index riêng của worktree liên kết — B5 và fixture — **KHÔNG PHẢI LỖI**, clone được giữ.

### Finding

**S-01 · P1 · `suy-chu-so-huu-tu-tep-thua-huong` · dòng 54–58, 66.**

Quét toàn bộ 78 nhánh được nhận qua B2 trên gương thật, phát hiện hai phản chứng.

- `ops/wp1663-r4-g1-lease` tại `5d35974` đã chuyển quyền sang wp1685 từ `819e25e`. Nhánh giữ ba blob lease wp1685 không có trên nhánh nào khác.
- `ops/wp1674-r3-g2-lease` tại `92ce268` chuyển quyền sang wp1729 và giữ bản lease wp1729 duy nhất trên các nhánh.

Luật mới vẫn gán riêng hai nhánh cho packet cũ. Dựng lại chuyển quyền 7 sang 8 trên `ops/wp7-lease-cu`, chạy khô từng lệnh cho `se_lam` với tag, xoá nhánh, đóng PR #30 và dọn clone.

**Cách chữa theo lớp** là giữ nhánh khi có bằng chứng chuyển quyền hoặc lease riêng của packet khác, áp dụng chung cho ba lệnh và thêm phản chứng cùng đột biến tương ứng.

### Bảng lớp

| Lớp | ID | Trạng thái |
|---|---|---|
| suy-chu-so-huu-tu-tep-thua-huong | S-01 | Mở P1 |
| suy-chu-thu-muc-tu-ref-dung-chung | S-02 | Đóng |
| go-clone-con-worktree-lien-ket | S-03 | Đóng |
| thieu-khai-bao-tran-dung-som | S-04 | Đóng |

S-01 xuất hiện lần thứ ba, cần checkpoint theo ADR-0069 Q4.

**Chưa đo được** trạng thái PR trực tiếp trên GitHub. Đã dùng gương và fixture chạy khô, chỉ chạy test tập trung. Kho review vẫn sạch.

KET_LUAN: changes_requested

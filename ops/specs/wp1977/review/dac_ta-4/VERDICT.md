Reviewed commit: 696dcde336a4954b007de728566a81fc421bb9b8

**Yêu cầu sửa đặc tả r2.** Còn một lớp P1 mở. Đã ghi [ket-qua.json](../runs/4055f966/ket-qua.json) và kiểm `kiem-verdict --truoc` đạt rc 0.

### ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S-01 | VÁ HỜ | Năm đồ thị phản chứng cũ đều đạt. B3 giữ đúng hai nhánh bàn giao thật. Tuy nhiên, khi lease kế nhiệm vào master, cả ba lệnh lại nhận nhầm nhánh bàn giao dù HEAD không đổi. |

S-02, S-03, S-04 không tái phát. Worktree 8 khác SHA được bỏ qua. Clone 7 chứa index riêng của worktree ngoài được giữ với `D8.worktree` ở cả hai chế độ. Dòng 4 khai đúng ADR-0069.

### Kết quả kiểm tra

1. **Danh tính đạt.** SHA-256 `332f4a11080d7eeedfbebdff5b5cecae75a8ca698a19e4ed9f6ad29cee6c404e`. H chỉ sửa đặc tả r2 so với cha. So với `origin/master` tại `fa8ba864`, chỉ thêm tám tệp dưới `ops/specs/`.

2. **Lỗi gốc có thật.** Luật cũ nhận 436/438 nhánh cho packet 219. Fixture xác nhận ba nơi gọi `don_rac.py:379,457,620` đều lên kế hoạch xử lý nhầm nhánh, PR và clone 8.

3. **B1–B6 chưa đủ.** Quét 155 packet trên gương, luật mới nhận 94 nhánh, gồm 18 qua B1 và 76 qua B2. Ba nhánh bị giữ do B3. B4–B6 đạt các ca đã đo. B3 còn phản chứng S-01.

4. **Nghiệm thu.** 36/36 ca đạt, 25/25 đột biến bị giết, không neo hỏng, Ruff F sạch. Gương dựng lại xác nhận 1488 từ 41 xuống đúng bảy tên và SHA, 1547 từ 337 xuống 1, 219 từ 443 xuống 0, 1923 và 1579 giữ nguyên 4 và 5.

   Dòng 100 sai một số đo. `agent/wp1176-r3-g2-codex` cũng bị giữ vì hai lease riêng của 1173. Tắt riêng chốt lease riêng thì nhánh được nhận lại. Đây là bỏ sót an toàn theo B6.

5. **Phạm vi.** Lease wp2003 giữ đúng hai tệp. Bản nháp áp sạch lên `d32c7f8f`, thêm 230 dòng, dưới trần 6 tệp/450 dòng. Ba OID ADR đạt kiểm tra lịch sử. Đây là lượt 2/2 của revision 2/3. S-01 còn nguy cơ trái ADR-0070 D7 và phạm vi D3–D4.

6. **Windows `not_required`.** Diff H dừng M3 bước 3. Diff thi công dự kiến không khớp bước 1, không chạm đường dẫn hay từ khóa bước 2, có Python nên không khớp bước 3. Chốt bước 4 vì dùng Git qua hàm sẵn có. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - Gộp master, fast-forward, trùng master, nhánh đã gộp — B2 và fixture Git — **KHÔNG PHẢI LỖI**.
   - Xoá hết lease — B2 và ba lệnh — **KHÔNG PHẢI LỖI**, bỏ qua an toàn.
   - Lease kế nhiệm vào master sau bàn giao — B3 và fixture Git — **LỖI**, S-01.
   - Worktree ngoài có index riêng — B5 và fixture — **KHÔNG PHẢI LỖI**.

### Finding

**S-01 · P1 · `suy-chu-so-huu-tu-tep-thua-huong` · dòng 54–62, 70–71, 88–89.**

Hai nhánh thật `ops/wp1663-r4-g1-lease` và `ops/wp1674-r3-g2-lease` đã được giữ đúng, lần lượt có ba lease riêng của 1685 và một của 1729.

Phản chứng mới trong [replay4.py](replay4.py) dựng `ops/wp7-lease-cu` có đặc tả 8, bia mộ riêng 7 trỏ sang 8 và lease 8 trỏ ngược về 7.

- Trước khi gộp `ops/wp8-lease` vào master, kết quả là `giu H4.nhieu_packet`.
- Sau khi gộp, HEAD nhánh bàn giao vẫn là `6196f5a`. Bia mộ 7 vẫn khác master. Lease 8 nay trùng blob và đường dẫn trên master.
- Chạy khô cho `se_lam` với tag và xoá nhánh khi chưa mở PR, đóng PR #30 khi mở, và dọn clone 8.

Trường hợp này còn bằng chứng bàn giao hai chiều, nên không thuộc ngoại lệ dòng 71.

**Cách chữa theo lớp** là giữ nhánh có bằng chứng bàn giao chéo packet ngay cả khi lease kế nhiệm đã vào master. Áp dụng cho cả B1 và B2, bổ sung N4b và đột biến tương ứng.

### Bảng lớp

| Lớp | ID | Trạng thái |
|---|---|---|
| suy-chu-so-huu-tu-tep-thua-huong | S-01 | Mở P1 |
| suy-chu-thu-muc-tu-ref-dung-chung | S-02 | Đóng |
| go-clone-con-worktree-lien-ket | S-03 | Đóng |
| thieu-khai-bao-tran-dung-som | S-04 | Đóng |

S-01 xuất hiện lần thứ tư, cần mục `xet_lai_cach_lam` mới theo ADR-0069 Q4.

**Chưa đo được** trạng thái PR trực tiếp trên GitHub. Đã dùng gương và fixture chạy khô, chỉ chạy test tập trung. Kho review vẫn sạch.

KET_LUAN: changes_requested

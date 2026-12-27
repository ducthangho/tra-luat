Reviewed commit: 46fbf45639340ec2c49b6794ab81c07aab0fdcbb

**Yêu cầu sửa đặc tả r3.** Còn một lớp P1 mở. Đã ghi [ket-qua.json](../runs/5e1c89ff/ket-qua.json), kiểm `kiem-verdict --truoc` đạt rc 0.

### ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S-01 | VÁ HỜ | Năm cách mang lease 7 sang nhánh 8 đều được bỏ qua. Hai nhánh thật chuyển sang wp1685 và wp1729 được giữ kể cả khi nêu tên. `replay4.py` chỉ gợi ý khi không nêu tên, giữ `H4.nhieu_packet` khi nêu tên. Hai phản chứng mới bên dưới vẫn nhận nhầm. |

S-02 không tái phát qua `m12c` và worktree khác SHA. S-03 giữ clone có index của worktree ngoài ở cả hai chế độ. S-04 có đúng khai báo dòng 4 và ngân sách theo Q2–Q3.

### Kết quả kiểm tra

1. **Danh tính đạt.** SHA-256 `3e69598f3e44ad68acfb84118420aa20216a90a05fef1ebaa7f672f819116c38`. H chỉ thêm đặc tả r3 so với cha. So với `fa8ba864`, cả 11 tệp thêm đều dưới `ops/specs/`.

2. **Lỗi gốc có thật.** Luật cũ nhận 436/438 nhánh cho packet 219. Fixture xác nhận ba nơi gọi `don_rac.py:379,457,620` lên kế hoạch xoá nhánh, đóng PR và dọn clone 8.

3. **B1–B9 chưa đủ.** B1–B3 còn S-01. B4–B8 đạt các ca tập trung đã đo. B9 nằm trong write set và giữ nguyên lệnh mẫu.

4. **Nghiệm thu.** 35/35 ca đạt, 33/33 đột biến bị giết, không neo hỏng. Ruff F sạch, `doctrine-scan` rc 0. Gương thật có 155 packet, 16 lượt nhận tự động, đều qua khai báo. Gương dựng lại xác nhận 1488 từ 41 xuống ba nhánh và bốn gợi ý đúng SHA, 219 từ 443 xuống 0. N1/N3 cần thêm phản chứng bên dưới.

5. **Phạm vi.** Lớp `sensitive`, ba tệp thêm 271 dòng, dưới trần 6/450. Lease wp2003 giữ đúng hai tệp Python, bản nháp áp sạch lên `d32c7f8f`. Ba OID ADR đạt kiểm tra lịch sử cục bộ. Đây là lượt 1/2 của revision 3/3. S-01 còn nguy cơ trái ADR-0070 D3, D4 và D7.

6. **Windows `not_required`.** Diff H dừng M3 bước 3. Diff thi công dự kiến không thuộc M8, không khớp đường dẫn hay từ khóa bước 2, có Python nên không khớp bước 3. Chốt bước 4 vì dùng Git qua hàm sẵn có. M9 bắt buộc `full_mutant_audit` khi thi công.

7. **Săn thêm**
   - Fast-forward, gộp master, trùng master, nhánh đã gộp — B1 và fixture Git — **KHÔNG PHẢI LỖI**.
   - Xoá hết lease trên nhánh không được khai — B1–B2 và ba lệnh — **KHÔNG PHẢI LỖI**.
   - Dùng tiếp nhánh từng được khai sau land — B1–B3 — **LỖI**, S-01.
   - Bia mộ nằm trên bản lease khác — B3 và fixture Git — **LỖI**, S-01.

### Finding

**S-01 · P1 · `suy-chu-so-huu-tu-tep-thua-huong` · dòng 54–64, 85–89.**

[replay5.py](replay5.py) dựng hai phản chứng chạy khô.

- Không `--nhanh`, dùng tiếp `claude/wp7` sau land cho đặc tả 8 và lease 8 khai `claude/wp8`. Khi lease 8 vào master qua nhánh khác, HEAD `468ce03f` không đổi, chỉ còn khác master ở `ops/specs/wp8-r2.md`.
- Nêu `ops/wp7-lease-cu`, HEAD `53a4458a` chứa lease 8 trỏ về 7 và bản 7 cũ. Bia mộ 7 trỏ sang 8 nằm trên master.

Cả hai chuyển từ `giu H4.nhieu_packet` sang `se_lam` cho tag và xoá nhánh khi chưa mở PR, đóng PR #30 khi mở, dọn clone 8.

**Cách chữa theo lớp** là ràng buộc khai báo với đời nhánh, đối chiếu liên kết hai chiều giữa các bản lease, giữ khi chưa chứng minh được chủ và thử cả ba lệnh trước/sau gộp.

### Bảng lớp

| Lớp | ID | Trạng thái |
|---|---|---|
| suy-chu-so-huu-tu-tep-thua-huong | S-01 | Mở P1 |
| suy-chu-thu-muc-tu-ref-dung-chung | S-02 | Đóng |
| go-clone-con-worktree-lien-ket | S-03 | Đóng |
| thieu-khai-bao-tran-dung-som | S-04 | Đóng |

S-01 xuất hiện lần thứ năm. ADR-0069 Q4 yêu cầu dừng cứng và tách packet theo Q3 mục 2.

**Chưa đo được** trạng thái GitHub trực tiếp. Đã dùng gương và fixture, chỉ chạy test tập trung. Kho review vẫn sạch.

KET_LUAN: changes_requested

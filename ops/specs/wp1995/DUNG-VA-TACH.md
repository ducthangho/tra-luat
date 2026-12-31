# wp1995 dừng ở r3, việc còn lại sang wp2002

Ngày 26-12-2026 (UTC). Đặc tả r3 sha256 `3dceda74f9530e6b5f714afab2fe25b3c9503f6e213f34975ad83cb85a06148d`, chưa đóng băng, không cấp lease, không có nhánh mã.

**Vì sao dừng.** ADR-0069 Q4 mục 3: lớp `nghiem-thu-khong-phu-tung-chot` xuất hiện lần thứ năm (hai lần kế thừa từ wp1901, cộng ba lượt review). Verdict lượt 3: 2 P2, 1 P3.

**Phần giữ lại.** Mã `ops/don_rac.py` của r2 và r3 (blob `d9227af2f4515cf577c3d3460a8b0667c038b1ca`) chạy đúng ở mọi đối chứng của reviewer trong lượt 2 và 3. wp2002 dùng đúng blob ấy.

**Phần làm lại ở wp2002.** Ca kiểm, đặc tả phần phạm vi, và phân loại Windows. Không thêm việc mới.

**Lịch sử lớp phải mang sang**, mỗi lớp tính là đã có đúng hai lần: `nghiem-thu-khong-phu-tung-chot`, `phan-loai-loi-va-trang-thai-tung-ung-vien`, `pham-vi-tham-quyen-xoa`, `kho-muon-doi-tuong-khong-duoc-giu`, `xoa-tac-dong-dich-lien-ket`, `ban-sao-luu-khong-phuc-hoi-du`, `chay-kho-khong-co-bien-ghi-ro`, `neo-commit-bi-xoa-cung-clone`, `pham-vi-chot-giu-thu-muc`.

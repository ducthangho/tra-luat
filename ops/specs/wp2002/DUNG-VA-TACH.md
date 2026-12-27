# wp2002 dừng ở r3, việc còn lại sang wp2003

Ngày 27-12-2026. Đặc tả r3 sha256 `bfadb47fb97e51b2ce3ed1e0a1cd3b187eee10ced4c2def5a230c9b3452da093`, chưa đóng băng, không cấp lease, không có nhánh mã.

**Vì sao dừng.** ADR-0069 Q4 mục 3: lớp `nghiem-thu-khong-phu-tung-chot` xuất hiện lần thứ năm (hai lần kế thừa, cộng ba lượt review).

**Chủ kho đã quyết.** Câu hỏi E1 và câu trả lời được phiên chép lại ở [comment trên #2002](https://github.com/ducthangho/tra-luat/issues/2002#issuecomment-8108167626).

**Phần giữ lại.** Mã `ops/don_rac.py`, blob `d9227af2f4515cf577c3d3460a8b0667c038b1ca`. wp2003 dùng đúng blob ấy, rút gọn ca kiểm và lời hứa về ca kiểm.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho MÃ của packet #1802 (commit 75925a3ce28ffde659fee6217dcab1a23589cd7e, thư mục hiện tại). KHÔNG sửa tệp trong cây, KHÔNG commit.
Đặc tả đóng băng: ops/specs/agy-hai-che-do-a-r8.md (sha256 e48431d0…). Diff cần review: git diff a47f405 75925a3ce28ffde659fee6217dcab1a23589cd7e -- .claude/dev/agy_route.py .claude/dev/agy_route_test.py .claude/dev/ci_dang_ky_test.py docs/GOI_AGENT_DA_NEN.md
Việc:
1. Đối chiếu từng quyết định D1–D10 và mục tiêu 1–8 của đặc tả với mã; báo chỗ lệch.
2. Chạy "timeout 600 python3 .claude/dev/agy_route_test.py" và xác nhận dòng tổng. Tự nghĩ thêm ĐỘT BIẾN (sửa trên BẢN SAO TẠM ngoài cây, cp -r sang /tmp) cho những nhánh mã chưa có đột biến trong bảng DB, và báo đột biến nào SỐNG.
3. An ninh khoá: có đường nào làm lộ giá trị khoá ra stdout/stderr/tệp, hay để biến khoá lọt vào env con sai đường không (kể cả qua tl agent-creds-exec).
4. Chuyển đường: có đường nào chuyển sub→api SAU khi agy đã chạy không; có đường nào treo không (stdin, timeout).
5. Windows: mã có dùng API chỉ có trên POSIX không; agy giả trong test có chạy được trên Windows không (.cmd).
RÀNG BUỘC: không tác vụ nền; mọi lệnh bọc timeout; không chạy "ci_dang_ky_test.py --chay"; kết luận trong tối đa 30 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí (tệp:dòng), bằng chứng (lệnh + kết quả), đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

Đây là LƯỢT 4. ĐỐI CHIẾU LƯỢT TRƯỚC bắt buộc — lượt 3 (commit 00e177b) APPROVE kèm ba P3: `thieu_test_doc_thu_tu_khoang_trang`, `thieu_test_lenh_order_reset_co_gia_tri`, `thieu_test_xoa_thu_tu_khi_khong_co_tep`. Xếp TỪNG cái vào CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT kèm bằng chứng tự đo.
Lớp "thiếu độ phủ" xuất hiện ở ba lượt liền nên executor đã đổi cách (ADR-0068): tự quét đột biến TOÀN BỘ bằng script ../quet_dot_bien.py (sinh đột biến cho mọi if/elif → True/False, mọi `return <số>`, mọi phép so sánh <= != == not in; chạy CẢ bộ ca). Kết quả executor đo ở ../quet2.txt: 105 đột biến, 7 sống, executor xếp cả 7 là TƯƠNG ĐƯƠNG:
  L17 và L221: phép so sánh nằm trong docstring / chuỗi thông báo, không phải mã;
  L39 (hai đột biến): khối reconfigure UTF-8 (bạn đã chấp nhận ở lượt 3);
  L178 `if model:` → True: model None thì vòng lặp so `cot[0].strip() == None` không bao giờ khớp ⇒ ten None ⇒ rơi về nhóm mặc định, y hệt bản gốc;
  L228 `if tho:` → True: chỉ khác ở đường KHÔNG đặt TL_AGY_ROUTE_TL (gọi tl thật), mà ca test buộc phải đặt biến này để không gọi tl thật;
  L330 `if __name__ == "__main__":` → True.
Việc: (a) tự chạy lại script quét (timeout 2400, chạy tiền cảnh) và xác nhận con số; (b) kiểm TỪNG lập luận tương đương, bác cái nào sai; (c) nghĩ thêm lớp đột biến script KHÔNG sinh (đổi chuỗi, đổi tham số, xoá câu lệnh) cho các nhánh liên quan an ninh khoá và chuyển đường, báo cái nào sống.

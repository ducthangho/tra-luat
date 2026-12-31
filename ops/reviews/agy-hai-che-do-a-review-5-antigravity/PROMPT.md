Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho MÃ của packet #1802 (commit 3a731d9f6587eeb3f539e072d9c01b36c42944de, thư mục hiện tại). KHÔNG sửa tệp trong cây, KHÔNG commit.
Đặc tả đóng băng: ops/specs/agy-hai-che-do-a-r8.md (sha256 e48431d0…). Diff cần review: git diff a47f405 3a731d9f6587eeb3f539e072d9c01b36c42944de -- .claude/dev/agy_route.py .claude/dev/agy_route_test.py .claude/dev/ci_dang_ky_test.py docs/GOI_AGENT_DA_NEN.md
Việc:
1. Đối chiếu từng quyết định D1–D10 và mục tiêu 1–8 của đặc tả với mã; báo chỗ lệch.
2. Chạy "timeout 600 python3 .claude/dev/agy_route_test.py" và xác nhận dòng tổng. Tự nghĩ thêm ĐỘT BIẾN (sửa trên BẢN SAO TẠM ngoài cây, cp -r sang /tmp) cho những nhánh mã chưa có đột biến trong bảng DB, và báo đột biến nào SỐNG.
3. An ninh khoá: có đường nào làm lộ giá trị khoá ra stdout/stderr/tệp, hay để biến khoá lọt vào env con sai đường không (kể cả qua tl agent-creds-exec).
4. Chuyển đường: có đường nào chuyển sub→api SAU khi agy đã chạy không; có đường nào treo không (stdin, timeout).
5. Windows: mã có dùng API chỉ có trên POSIX không; agy giả trong test có chạy được trên Windows không (.cmd).
RÀNG BUỘC: không tác vụ nền; mọi lệnh bọc timeout; không chạy "ci_dang_ky_test.py --chay"; kết luận trong tối đa 30 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí (tệp:dòng), bằng chứng (lệnh + kết quả), đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

Đây là LƯỢT 5 (lời gọi cuối theo lease). ĐỐI CHIẾU LƯỢT TRƯỚC bắt buộc — lượt 4 (commit 75925a3) APPROVE kèm hai P3:
- `thieu_test_truong_hop_khong_dat_bien_tl`: nay ca ragy_do_kenh_dong_stdin_va_tl_mac_dinh gọi thẳng _lenh_tl({}) (ngoại lệ của lời gọi được ghi lại làm đại lượng đo rồi `bang` phán), đột biến R5_tl_mac_dinh.
- `thieu_test_dong_stdin`: cùng ca, chạy agy_route với stdin CÓ dữ liệu, agy giả đọc stdin ở models//usage và ghi vào nhật ký, đòi rỗng; đột biến R5_do_khong_dong_stdin.
Xếp TỪNG cái vào CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT kèm bằng chứng tự đo. Chạy lại ../quet_dot_bien.py (tiền cảnh, timeout 2400) và xác nhận số sống chỉ còn các đột biến tương đương đã chấp nhận ở lượt 4 (L17, L221-ish chuỗi, L39 ×2, L178, L330 — số dòng có thể dịch). Kiểm thêm: cách bắt ngoại lệ trong ca mới có biến lỗi giàn thành tín hiệu giả không (CLAUDE.md, bài học "TÍN HIỆU GIẾT BỊ MÃ TEST GIẢ MẠO").

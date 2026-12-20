Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho MÃ của packet #1802 (commit 9bdf1d4c4be82cbea15d4fb1c511a970fa560ad4, thư mục hiện tại). KHÔNG sửa tệp trong cây, KHÔNG commit.
Đặc tả đóng băng: ops/specs/agy-hai-che-do-a-r8.md (sha256 e48431d0…). Diff cần review: git diff a47f405 9bdf1d4c4be82cbea15d4fb1c511a970fa560ad4 -- .claude/dev/agy_route.py .claude/dev/agy_route_test.py .claude/dev/ci_dang_ky_test.py docs/GOI_AGENT_DA_NEN.md
Việc:
1. Đối chiếu từng quyết định D1–D10 và mục tiêu 1–8 của đặc tả với mã; báo chỗ lệch.
2. Chạy "timeout 600 python3 .claude/dev/agy_route_test.py" và xác nhận dòng tổng. Tự nghĩ thêm ĐỘT BIẾN (sửa trên BẢN SAO TẠM ngoài cây, cp -r sang /tmp) cho những nhánh mã chưa có đột biến trong bảng DB, và báo đột biến nào SỐNG.
3. An ninh khoá: có đường nào làm lộ giá trị khoá ra stdout/stderr/tệp, hay để biến khoá lọt vào env con sai đường không (kể cả qua tl agent-creds-exec).
4. Chuyển đường: có đường nào chuyển sub→api SAU khi agy đã chạy không; có đường nào treo không (stdin, timeout).
5. Windows: mã có dùng API chỉ có trên POSIX không; agy giả trong test có chạy được trên Windows không (.cmd).
RÀNG BUỘC: không tác vụ nền; mọi lệnh bọc timeout; không chạy "ci_dang_ky_test.py --chay"; kết luận trong tối đa 30 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí (tệp:dòng), bằng chứng (lệnh + kết quả), đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

Đây là LƯỢT 2. Mục "ĐỐI CHIẾU LƯỢT TRƯỚC" bắt buộc: lượt 1 (commit 2d4566c) APPROVE kèm hai P3 — `thieu_test_khong_thay_agy` (đột biến `if not agy:` → `if False:` sống) và `thieu_test_oserror_chay` (đột biến `return 4` → `return 0` ở nhánh OSError sống). Xếp TỪNG cái vào CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT, kèm bằng chứng tự đo (chạy lại chính hai đột biến ấy trên bản sao tạm). Rồi quét tiếp tìm đột biến sống khác.

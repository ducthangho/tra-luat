# #1823 · Đặc tả r3, lượt 3

[Đặc tả r3](../../specs/wp1823-r3.md) trên 400001107a6e3dc50b553eb4ef603cc3585265c4 · [Kế hoạch #1824](../../missions/gh-1824-integration-r1.md) · [Verdict gốc](reviewruns/9b405086/stdout.log) · [Biên nhận](reviewruns/9b405086/run.json) · [Bảng lớp](../../specs/wp1823/review/verdict_lop/dac_ta-3.json).

Review tĩnh trên ASUS-LAPTOP bằng Antigravity, phiên độc lập. Yêu cầu gemini-4-neon-high, thực phục vụ và chi phí chưa đo được. Lần đầu tải GitHub hết hạn trước khi gọi reviewer. Đã dùng clone riêng và bundle từ r2. Phiên eea184aa gián đoạn, run.json còn dang_chay, stdout và stderr 0 byte, kiểm tra Git sau lượt lỗi 3221226091. LastBootUpTime của máy quy UTC là 2026-12-22T02:06:08.500Z, sau khi khóa được nhả lúc 02:05:30Z. Không suy verdict và không xóa log. [Dữ liệu bị ngắt](interrupted/). Tiến trình không còn sau khi máy khởi động lại.

Lượt phục hồi cùng SHA trong thư mục và phiên mới. Chỉ ghi một verdict hợp lệ cho r3. Kiểm lại đầu và cuối Git, SHA-256 đặc tả và tài liệu kèm theo. Launcher rc=0, snapshot sạch, băm stdout khớp 43ea513b945e0bc59f1a47d6c9bab0343692b8c10b5ad896d78b0b62ead20020. Đã đọc lại khóa rỗng. Kết luận changes_requested. F-06 đã vá thật, F-10 P1 mới mở. Không dùng trạng thái runner thay kết luận review.

## Đối chứng bổ sung

[check.json](check.json) ghi 7 tên đột biến một đích, không có trường chỉ nền trên B0. [verify_scope.py](verify_scope.py) trích AST của B0 và thử chính hàm ket_luan_mutant trên dữ liệu mô phỏng. Khi cả hai phía đều skip thì KHONG_DO. Khi cả hai qua mà không có chốt nào phát hiện thay đổi thì SAI. Chỉ đúng tín hiệu giết mới OK. Đây không phải bảy lần chạy Windows thật. Nhánh POSIX, đường Windows A10, vòng đời sandbox và điều kiện dùng chung cần được chứng minh riêng trên từng nền.

## Quyết định đề xuất

Không đóng băng r3. Không tạo r4 cùng phạm vi. Tách phần nối sang packet kế nhiệm theo Q3 thay vì xóa mục tiêu. Bảo toàn cả 14 ca, toàn bộ ca shell đủ điều kiện, 4 ca lai, từng ID đột biến và K6/M9. Hướng ưu tiên là thử cơ chế kiểm chứng bổ sung trong chính ca cũ, quan sát lời gọi thật trên Windows, thử nhánh thay đổi danh tính có kiểm soát ngoài đường A10, dùng chung phần dựng fixture shell để đột biến có tác dụng. Không tự gắn cờ bỏ nền. Nếu một đột biến không thể có tác dụng trên Windows thì dừng để trình chủ kho, không tự chuyển thành KHONG_DO hoặc qua. Kế hoạch r1 chưa được kích hoạt, phải thay tham chiếu và băm trước khi xin duyệt.

# Proxy và profile trên Windows

| Máy | Chế độ vận hành | Điểm cần xác minh |
|---|---|---|
| Desktop | Proxy khai báo riêng cho Proxima | Cửa sổ đăng nhập và gateway phải dùng cùng chế độ; đo kết nối theo đúng tài khoản chạy từng tiến trình. |
| ASUS | Kết nối trực tiếp | Kiểm tra Chrome/Electron và gateway từ tài khoản thực tế trên ASUS. Lỗi timeout cần chẩn đoán trước khi quy cho phiên hết hạn. |

- Giữ HTTP nội bộ giữa `px` và gateway trên loopback, đi trực tiếp. Kiểm riêng kết nối Internet của tab nhà cung cấp.
- Dùng cấu hình proxy theo máy và theo tiến trình. Khi chuẩn bị profile hoặc thử runtime, tránh đổi proxy toàn hệ thống.
- Khi có proxy khai báo, thử cả lúc proxy hoạt động và lúc không kết nối được. Lượt thử proxy lỗi phải báo lỗi rõ để phát hiện trường hợp tiến trình âm thầm đi trực tiếp.
- Ghi chế độ, nơi đo, kết quả và thời điểm. Biểu mẫu kiểm tra dùng địa chỉ giả; nhật ký vận hành tránh lưu thông tin xác thực hoặc URL proxy có userinfo.

Đây là hướng dẫn vận hành. Lệnh `px setup` và quản lý proxy bằng CLI vẫn là phần
triển khai riêng theo đặc tả đã review. Trước khi nghiệm thu service trên ASUS, cần đóng gói và kiểm thử runtime Windows
có xác thực. Hai bước đó vẫn đang chờ trong [Packet #1593](https://github.com/ducthangho/tra-luat/issues/1593).


## Kiểm tra profile trên ASUS

1. Mở Proxima trong phiên Windows tương tác. Trong từng tab ChatGPT, Claude, Gemini và Perplexity, mở menu tài khoản của chính nhà cung cấp để xác nhận đúng tài khoản. Nếu tab yêu cầu đăng nhập, xử lý riêng tab đó.
2. Ghi nhận riêng trạng thái tài khoản và khả năng gọi model. Đèn xanh hoặc HTTP 200 chưa xác định được tài khoản.
3. Khi gateway ASUS đã được cài và kiểm tra, lấy mã model từ `px models <provider>` rồi thử một câu qua `px ask`. Chọn rõ target ASUS cho cả hai lệnh.

Các bước trên là tiêu chí nghiệm thu. Tình trạng profile và gateway ASUS phải được ghi theo phép đo thực tế.

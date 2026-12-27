# Proxy và profile trên Windows

| Máy | Chế độ vận hành | Điểm cần xác minh |
|---|---|---|
| Desktop | Proxy khai báo riêng cho Proxima | Kiểm tra kết nối nhà cung cấp từ cả cửa sổ đăng nhập và gateway, theo đúng tài khoản chạy mỗi tiến trình. |
| ASUS | Kết nối trực tiếp | Kiểm tra WinINet/PAC, WinHTTP và các biến `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` trong tài khoản và tiến trình thực tế. |

Phạm vi máy và chế độ ở bảng trên do chủ kho xác nhận ngày 27-12-2026; đây là cấu hình mong muốn,
chưa phải kết quả đo trên máy. VM `tra-luat-win` tạm ngưng dùng cho Proxima. Ở điểm này, tài liệu này
thay hai dòng giao VM giữ gateway (§3 và §4) trong [kế hoạch 05-11-2026](../../../ops/plans/PROXIMA-PLAYWRIGHT-v1.md).
Kế hoạch được giữ nguyên văn làm hồ sơ.

Giữ listener REST của gateway ở 127.0.0.1. Client `px` gửi HTTP trực tiếp tới loopback.
Khi kiểm tra bằng công cụ khác, cấu hình bypass localhost, 127.0.0.1 và ::1.
Ở Desktop, thử cả proxy hoạt động lẫn proxy mất kết nối trong môi trường kiểm thử.
Cả cửa sổ đăng nhập và gateway phải báo lỗi khi không qua được proxy. Kiểm riêng kết nối loopback.
Giữ cấu hình proxy theo tiến trình. Cấm đưa thông tin xác thực hoặc URL proxy có userinfo
vào đối số tiến trình, tệp cấu hình thường, log, báo cáo hay Git. Ghi chế độ, nơi đo và kết quả.

## Điều kiện nghiệm thu service trên ASUS

CLI hiện có các hợp đồng ở mục Mục tiêu, Giới hạn và Kích hoạt của SKILL.md.
Làm theo chốt thử trên Desktop trước ASUS trong [kế hoạch triển khai](../../../ops/plans/PROXIMA-PLAYWRIGHT-v1.md).
Kiểm tài khoản dịch vụ, quyền đọc danh tính tiến trình Windows, runtime Session 0,
REST metadata trong profile và PID sở hữu listener loopback. Chỉ dùng lệnh điều khiển dịch vụ
khi cấu hình dịch vụ khớp hợp đồng module.

Trước khi nghiệm thu, cần đóng gói và kiểm thử runtime Windows có xác thực theo
[Packet #1593](https://github.com/ducthangho/tra-luat/issues/1593), rồi kiểm kết nối có xác thực
giữa caller và gateway. Bản `px` hiện tại gửi Bearer cho models và ask khi tiến trình trực tiếp gửi HTTP
tới gateway có `PROXIMA_API_KEY`, còn status chưa gửi Bearer. Đích Local thì đó là tiến trình chạy `px`.
Đích Remote thì đó là tiến trình trên máy đích; `px` không chuyển khóa từ máy gọi sang. Cách cấp khóa chỉ trong tiến trình và tích hợp
status với runtime có xác thực cần kiểm thử trước khi rollout. Lệnh `px setup` và quản lý proxy
bằng CLI là phần triển khai riêng.

## Kiểm tra profile trên ASUS

1. Với app tương tác, mở đúng profile của tài khoản đang dùng. Khi bảo trì profile gateway,
   dừng dịch vụ trước, chờ runtime thoát hẳn và mở đúng thư mục profile gateway dưới đúng
   tài khoản dịch vụ. Mở lần lượt từng tab ChatGPT, Claude, Gemini và Perplexity, kiểm menu
   của chính nhà cung cấp để xác nhận đúng tài khoản. Nếu cần đăng nhập, xử lý riêng tab đó.
2. Ghi riêng trạng thái tài khoản và khả năng gọi model. Đèn xanh hoặc HTTP 200 chưa xác
   định được tài khoản. Thoát hẳn Proxima tương tác trước khi bật lại gateway và thử `px`.
3. Dùng `ConfigPath` nằm ngoài repo, `RepositoryRoot` đúng checkout và `TargetId` của ASUS.
   Với đích Remote, chạy `px connect` trước. Lấy mã từ `px models` theo đúng nhà cung cấp,
   truyền mã qua -Model khi gọi `px ask` và chạy -WhatIf trước lượt gọi thật.

Đây là tiêu chí nghiệm thu. Ghi trạng thái profile và gateway ASUS theo phép đo thực tế.

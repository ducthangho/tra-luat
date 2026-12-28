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

Gói 5.5.0 đòi khoá đã dựng và thử dạng dịch vụ Windows trên runner GitHub theo
[Packet #1593](https://github.com/ducthangho/tra-luat/issues/1593) (PR #2069, mã ở `ops/proxima/`,
**đã đo** 28-12-2026 trên runner; không cài lên máy của chủ kho). Trước rollout kiểm kết nối có xác thực
giữa caller và gateway. Bản `px` hiện tại gửi Bearer cho status, models và ask khi tiến trình trực tiếp
gửi HTTP tới gateway có `PROXIMA_API_KEY` (**chưa thử** trên dịch vụ thật; status kiểm với máy chủ giả
loopback và mock). Đích Local thì đó là tiến trình chạy `px`. Đích Remote thì đó là tiến trình trên máy
đích; `px` không chuyển khóa từ máy gọi sang. Cách cấp khóa chỉ trong tiến trình, tích hợp `status` với
runtime có xác thực trên máy thật và lượt cài chủ kho duyệt còn thiếu (**chưa thử**). Lệnh `px setup` và
quản lý proxy bằng CLI là phần triển khai riêng.

## Kiểm tra profile trên ASUS

1. Với app tương tác, mở đúng profile của tài khoản đang dùng. Bảo trì `<ProfileDir>` (**chưa thử**): chỉ làm
   khi đã thử thành công cách mở cửa sổ dưới `<ServiceAccount>` (hiện chưa có; thiếu thì dừng, không dừng
   dịch vụ, hỏi chủ kho). Ghi trạng thái (chạy/dừng) của gateway và dịch vụ trung gian nếu có trước khi
   dừng; chỉ dừng dịch vụ đang chạy theo thứ tự mục *Dịch vụ có chương trình bọc*, chờ thoát hẳn rồi mở
   `<ProfileDir>` dưới `<ServiceAccount>` (không xoá, đổi tên, đổi quyền). Mở lần lượt tab ChatGPT, Claude,
   Gemini, Perplexity, kiểm menu của chính nhà cung cấp để xác nhận đúng tài khoản; cần đăng nhập xử lý riêng.
2. Ghi riêng trạng thái tài khoản và khả năng gọi model. Đèn xanh hoặc HTTP 200 chưa xác định tài khoản.
   Quy tắc kết thúc cho mọi lối ra (thành công, không mở được cửa sổ, hỏng giữa chừng): đóng Proxima nếu
   đã mở, chờ thoát hẳn; bật lại theo thứ tự mục *Dịch vụ có chương trình bọc* đúng dịch vụ đã dừng (không
   bật dịch vụ vốn dừng trước đó); so trạng thái hai bên với bản ghi. Không thoát, không lên hay lệch thì
   dừng và báo chủ kho; lối ra hỏng cũng dừng và báo sau khôi phục. Chỉ thử `px` khi xong và gateway vốn chạy.
3. Dùng `ConfigPath` nằm ngoài repo, `RepositoryRoot` đúng checkout và `TargetId` của ASUS.
   Với đích Remote, chạy `px connect` trước. Lấy mã từ `px models` theo đúng nhà cung cấp,
   truyền mã qua -Model khi gọi `px ask` và chạy -WhatIf trước lượt gọi thật.

Đây là tiêu chí nghiệm thu. Ghi trạng thái profile và gateway ASUS theo phép đo thực tế.

## Dịch vụ có chương trình bọc

Gateway bọc bởi WinSW 2.12.0 (**đã đo** 27–28-12-2026 một máy): `PathName` trỏ bộ bọc ở `<BasePath>`; XML
chứa `--headless`, proxy, `PROXIMA_DATA_DIR`, `PROXIMA_REST_PORT`; có thể kèm dịch vụ trung gian named pipe
cùng `<ServiceAccount>` gọi `px` riêng (**đã đo**). `Assert-PxcService` ở [module](scripts/ProximaControl.psm1)
nhận `ProximaGateway` ở hai kiểu `PathName` không tham số: trực tiếp (`<BasePath>\runtime\Proxima.exe`)
hoặc do WinSW bọc (`<BasePath>\ProximaGateway.exe` kèm `<BasePath>\ProximaGateway.xml` qua kiểm tra hợp đồng
XML chặt); kiểu bọc khác hoặc XML ngoài danh sách cho phép bị từ chối với `ServiceIdentityUnverified`.
`px start|stop|restart` (cần quyền quản trị trên máy đích) trên dịch vụ WinSW thật là **chưa thử**
(chỉ mới kiểm bằng giả lập trong test). Dịch vụ trung gian nếu có vẫn do người vận hành dừng trước gateway,
bật nó sau gateway, và chỉ bật lại dịch vụ vốn đang chạy trước khi dừng; `px` không đụng tới nó. Nếu cần
điều khiển tay bằng `Stop-Service`, `Start-Service` trong PowerShell có quyền quản trị (**chưa thử**), chỉ
làm khi không còn ai đang gọi model, vì hai lệnh này không kiểm yêu cầu đang chờ như `px stop`. Lệnh nhận
biết, chỉ đọc:

```powershell
Get-CimInstance Win32_Service -Filter "Name='<ServiceName>'" | Select-Object Name, State, StartName, PathName
```

## Duyệt UAC từ xa

Duyệt UAC từ xa (**chưa thử**): chủ máy tự bấm, AI không bấm hộ hay gõ mật khẩu/PIN; kiểm tên chương trình,
nhà phát hành, đường dẫn đúng việc nêu, lạ chọn No. Hộp UAC có thể hiện trên màn hình bảo mật.
Khả năng nhìn thấy hộp này từ xa tuỳ sản phẩm và chế độ chạy, nên thử trước bằng một việc vô hại. Nếu
màn hình đen hoặc đứng thì thao tác tại máy. **Cấm** hạ `EnableLUA`, `PromptOnSecureDesktop`,
`ConsentPromptBehaviorAdmin`; gom việc quản trị vào một lượt, nêu trước danh sách lệnh. Đọc không cần
quyền quản trị (**đã đo** 28-12-2026 một máy; máy kia **chưa thử**):

```powershell
Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System' |
    Select-Object EnableLUA, PromptOnSecureDesktop, ConsentPromptBehaviorAdmin
```

## Kiểm tra khoá gateway

Kiểm endpoint (**chưa thử** trên gateway thật) bằng `GET /v1/models` ở loopback không khoá: `401` là đòi khoá
trong điều kiện đã thử, `200` là nhận không khoá; mỗi endpoint tự thử riêng, không gửi câu hỏi thật để thử.
Khi có endpoint không đòi khoá hoặc chưa thử: không mở cổng ra ngoài loopback, không proxy ngược hay tunnel.
Lệnh PowerShell 7 và 5.1 (bỏ proxy hệ thống, không chuyển hướng, chờ 10s, không in thân phản hồi):

```powershell
$r = [Net.WebRequest]::CreateHttp('http://127.0.0.1:<Port>/v1/models')
$r.Proxy = $null; $r.AllowAutoRedirect = $false; $r.Timeout = 10000
try { $p = $r.GetResponse(); try { [int]$p.StatusCode } finally { $p.Dispose() } }
catch [Net.WebException] { if ($null -eq $_.Exception.Response) { throw }
    try { [int]$_.Exception.Response.StatusCode } finally { $_.Exception.Response.Dispose() } }
```

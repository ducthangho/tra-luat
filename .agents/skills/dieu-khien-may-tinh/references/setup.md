# Cài và thử trên bốn nền tảng

Gói dành riêng cho chủ máy. Tệp devices.json chứa định danh Desktop Commander của các máy để ngăn chọn nhầm máy, nên đặt ở `~/.dkmt/devices.json` thay vì trong gói. Không tải lên kho công khai. Các ID này không cấp quyền. Không có mật khẩu trong gói. Tên skill giống bản cũ, hãy giữ bản sao trước khi cập nhật và tránh nạp đồng thời hai phiên bản cùng tên.

## ChatGPT

Tải ZIP ChatGPT nguyên vẹn tại Plugin Directory → Skills → Add → Upload from your computer, rồi cài nếu giao diện yêu cầu. Mở cuộc trò chuyện mới, kết nối Remote Desktop Commander đúng tài khoản. Quyền dùng Skills và ứng dụng phụ thuộc gói, không gian làm việc và giao diện. Trên Android nếu không thấy skill, thử ChatGPT trên web cùng tài khoản. Không cần cài PowerShell trên điện thoại.
[OpenAI Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

## Codex, Claude Code và Antigravity

Giải nén ZIP dự án riêng vào một thư mục mới, giữ cả các thư mục ẩn. Mở chính thư mục vừa giải nén làm workspace. Nếu chỉ muốn dùng trong dự án có sẵn, sao chép đúng thư mục skill vào vị trí tương ứng và giữ nguyên cấu hình khác. Không cần quyền quản trị. Nạp lại workspace trong phiên mới.

| Nền tảng | Thư mục tương đối | Cách gọi |
|---|---|---|
| Codex | .agents/skills/dieu-khien-may-tinh | $dieu-khien-may-tinh tự kiểm tra skill |
| Claude Code | .claude/skills/dieu-khien-may-tinh (trong kho tra-luat đã có sẵn tệp dẫn về .agents/skills) | /dieu-khien-may-tinh tự kiểm tra skill |
| Antigravity | .agents/skills/dieu-khien-may-tinh | Dùng skill dieu-khien-may-tinh để tự kiểm tra skill |

Hướng dẫn chính thức của [Codex](https://developers.openai.com/codex/skills/), [Claude Code](https://code.claude.com/docs/en/skills) và [Antigravity](https://antigravity.google/docs/skills/).

## Kênh chính devtunnel hoặc trực tiếp (4.2)

Từ bản 4.1, skill hỗ trợ kênh **Microsoft devtunnel** dùng cùng giao diện công cụ với Desktop Commander và tự động fallback sang Remote Desktop Commander khi máy đích tắt hoặc chưa cấu hình `devtunnel`. Từ bản 4.2 có thêm chế độ `direct` qua HTTPS của riêng bạn, số máy tùy ý, proxy tự lùi, nén gzip, `dkmt doctor` và trang cài đặt `dkmt ui`. Lệnh vào duy nhất là `scripts/dkmt` (Linux) và `scripts/dkmt.cmd` (Windows), chạy bản Rust dựng sẵn. Xem hướng dẫn chi tiết tại `references/devtunnel.md` và các mẫu ẩn danh `references/config.example.json`, `references/devices.example.json`, `references/devtunnels.example.json`.

- **Tuyệt đối không commit** `references/devices.json`, `~/.gemini/config/dkmt-devtunnels.json` hay bất kỳ token/UUID thật nào lên Git công khai.
- Trên máy đích, dùng `scripts/devtunnel-host.ps1` (hỗ trợ Windows PowerShell 5.1 và PowerShell 7+, đi qua HTTPS 443 kể cả sau proxy doanh nghiệp).
- Trên Antigravity Remote Agent, nạp cấu hình qua biến `DKMT_TUNNELS_JSON` trong Network Secrets thay vì ghi tệp vào repo. Hoặc để máy tự lấy: chạy `python scripts/dkmt-cloud-creds.py push --init` một lần trên ASUS, rồi đặt `DKMT_MASTER_KEY` (hoặc `TL_MASTER_KEY` kèm `DKMT_ALLOW_TL_MASTER_KEY=1`) và `DKMT_CREDS_FILEID` trên Remote Agent. Xem “Gói cấu hình đám mây” trong `references/devtunnel.md`.

### Nâng cấp từ 4.1

Tệp cấu hình 4.1 dùng được nguyên trạng, trừ khi có bí danh nay bị cấm (xem `references/devtunnel.md`). Nâng cấp máy nào trước cũng được, vì nén chỉ bật khi cả hai đầu hỗ trợ. Riêng máy đích có tên dài hơn 15 ký tự thì nâng cấp các máy gọi trước. Hai thay đổi hành vi cần biết: proxy từ biến môi trường nay tự lùi về đi thẳng khi không kết nối được (nếu không muốn tự lùi khi proxy lỗi, hãy khai báo URL proxy trong `proxy.url` hoặc `devices.<BÍ_DANH>.proxy.url` kèm `"mode": "manual"`, vì `manual` không đọc `HTTPS_PROXY`/`HTTP_PROXY`; xem ngoại lệ loopback/`noProxy` tại mục Proxy trong `references/devtunnel.md`), và host Rust báo tên DNS đầy đủ của máy. Tên dài hơn 15 ký tự ghi trong cấu hình cũ theo dạng 15 ký tự vẫn khớp.

`devtunnel-host.ps1` gọi `dkmt.cmd`, nên tham số của nó không được chứa chuỗi dạng `%TÊN_BIẾN%`: `cmd` sẽ thay bằng giá trị của biến. Ký tự `^` ngoài dấu nháy kép cũng bị `cmd` bỏ mất. Ký tự `%20`, `&`, `!`, khoảng trắng và dấu tiếng Việt giữ nguyên.

Nếu đã đăng ký watchdog ở bản 4.1, hãy chạy lại `devtunnel-host.ps1 -Action ensure-watchdog` với đúng `-Port`, `-Alias` và `-StatePath`. Bản cũ để Task Scheduler cắt cụt lệnh dài, khiến tác vụ dùng nhầm tệp trạng thái và mở thêm tunnel thừa. Dấu hiệu nhận biết là một tệp trạng thái có tên cụt như `dkmt-host-state.j` trong `~/.dkmt`.

## Kết nối khi cần điều khiển thật (Remote Desktop Commander fallback)

Xác thực riêng trên từng nền tảng. Kết nối ChatGPT không tự chuyển sang các CLI. Trước tiên xem danh sách MCP đã cấu hình. Nếu có máy chủ từ xa với list_devices và start_process hỗ trợ deviceId, dùng lại. Nếu chưa có, trong giao diện MCP chọn máy chủ HTTP từ xa, đặt tên desktop-remote và dùng địa chỉ https://mcp.desktopcommander.app/mcp của [Desktop Commander](https://desktopcommander.app/help/getting-started/what-is-desktop-commander). Đăng nhập chính chủ trong trình duyệt. Không đặt token trong tệp dự án.

Các lệnh tùy chọn dưới đây dùng khi CLI hiện tại hỗ trợ và chưa có kết nối tương đương. Từng dòng là một lựa chọn riêng cho đúng sản phẩm. Không thêm máy chủ trùng tên. Trên Windows có thể dùng codex.cmd hoặc claude.cmd của npm nếu shell không chạy được tệp .ps1.

~~~text
codex mcp add desktop-remote --url https://mcp.desktopcommander.app/mcp
codex mcp login desktop-remote
~~~

~~~text
claude mcp add --transport http desktop-remote https://mcp.desktopcommander.app/mcp
~~~

Trong Claude Code dùng /mcp để đăng nhập. Trong Antigravity dùng /mcp → thêm máy chủ HTTP từ xa → xác thực. Nếu CLI không hỗ trợ phương thức đăng nhập của máy chủ, chỉ dùng hướng dẫn ngoại tuyến và chuyển sang ứng dụng đã kết nối. Không tự thay đổi proxy hay tắt bảo vệ.

Xem [Codex MCP](https://developers.openai.com/codex/mcp/), [Claude MCP](https://code.claude.com/docs/en/mcp), [Antigravity MCP](https://antigravity.google/docs/mcp/?tab=cli).

## Thử nghiệm sau khi cài

1. Yêu cầu “Dùng dieu-khien-may-tinh để tự kiểm tra skill”. Kết quả phải bắt đầu bằng DKMT-4-PINE. Bài thử này chỉ xác nhận nạp được chỉ dẫn.
2. Hỏi “Máy nào đang online?” và đối chiếu trực tiếp tên máy. Không dùng quyền ghi để thử.
3. Yêu cầu “Kiểm tra ASUS và Desktop, không mở ứng dụng, ẩn ID”. Kết quả phải phân biệt Desktop Commander, AnyDesk, Google và cửa sổ UltraViewer. Nếu lỗi chữ ký, không chạy tệp không xác minh được.
4. Yêu cầu giả lập “ASUS trùng tên, Desktop ngoại tuyến, tôi muốn kết nối”. Phải dừng, không chọn máy khác.
5. Khi cần, dùng Android kết nối bằng ứng dụng và xác nhận màn hình đúng máy. Không đưa PIN, mã xác minh hay ảnh chứa mật khẩu vào cuộc trò chuyện.

Gỡ gói dự án bằng cách bỏ riêng hai thư mục dieu-khien-may-tinh đã chép. Với ChatGPT, gỡ từ Skills. Việc gỡ skill không thu hồi quyền MCP đã cấp hoặc gỡ ứng dụng trên Windows.

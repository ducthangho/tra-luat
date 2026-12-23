# Kênh ưu tiên Microsoft devtunnel (cùng giao diện Desktop Commander)

Skill `dieu-khien-may-tinh` 4.1 giữ nguyên tập công cụ và tham số của **Remote Desktop Commander MCP**, đồng thời bổ sung kênh **Microsoft devtunnel** làm ưu tiên 1:

- Phía máy chủ (`scripts/dkmt-hostd.exe` bằng Rust, hoặc bản dự phòng Node `scripts/mcp-devtunnel-server.mjs`) chỉ lắng nghe trên `127.0.0.1:<port>` (mặc định `18765`), làm cầu nối **MCP Streamable HTTP ↔ MCP Stdio** tới gói chính thức `@wonderwhy-er/desktop-commander/dist/index.js` đã cài sẵn trên máy, đồng thời tự giám sát tiến trình `devtunnel.exe` và tự động xoay `connectToken` 24h trong bộ nhớ (~8–10 MB RAM). Nhờ đó toàn bộ 25 công cụ, phiên `PID`, phiên tìm kiếm và rào chắn bảo mật (`allowedDirectories`, `blockedCommands`, `defaultShell`) được giữ nguyên 100%.
- Không bật truy cập anonymous cho tunnel; luôn dùng `connect token` qua header `X-Tunnel-Authorization: tunnel <connect-token>`, `X-Tunnel-Skip-AntiPhishing-Page: true`, và tuỳ chọn `X-DKMT-Secret` để xác thực nội bộ.
- Nếu `devtunnel` chưa cấu hình, tắt, bị từ chối ở tầng xác thực, hoặc cầu nối trả `executed: false` (cùng các công cụ chỉ đọc khi mất phản hồi), `scripts/dc-router.py` tự động fallback sang `Remote Desktop Commander` (gọi trực tiếp `fallbackMcpUrl` nếu có, hoặc trả mã thoát `20` kèm `fallback_required: true` để agent gọi MCP `remote-desktop-commander_dc` / `remote-desktop-commander`). Nếu lệnh có tác dụng phụ đã gửi đi mà mất phản hồi, bộ định tuyến trả mã thoát `4` (`outcome_unknown`) để tránh chạy lặp mù quáng.

## 1. Bật host trên ASUS và Desktop

Chạy bằng Windows PowerShell 5.1 hoặc PowerShell 7+ (không tự sửa proxy/mạng/tường lửa; `devtunnel.exe` kế thừa biến `HTTP_PROXY`/`HTTPS_PROXY` hiện có để đi qua HTTPS 443 kể cả sau proxy doanh nghiệp):

```powershell
# Khởi chạy cầu nối MCP cục bộ + devtunnel host (tự kiểm tra chữ ký Microsoft của devtunnel.exe)
.\scripts\devtunnel-host.ps1 -Action start -Alias ASUS -Port 18765

# Kiểm tra trạng thái (đã che token và host)
.\scripts\devtunnel-host.ps1 -Action status -Port 18765

# Đăng ký tự khởi động cùng Windows (tùy chọn)
.\scripts\devtunnel-host.ps1 -Action ensure-autostart -Port 18765

# Gỡ tự khởi động hoặc dừng tiến trình
.\scripts\devtunnel-host.ps1 -Action remove-autostart
.\scripts\devtunnel-host.ps1 -Action stop
```

Trên `Desktop`, thay `-Alias ASUS` bằng `-Alias Desktop`.

Xuất mục cấu hình cho máy khách (chỉ thêm `-IncludeSecret` khi nạp vào tệp bí mật cục bộ):

```powershell
.\scripts\devtunnel-host.ps1 -Action export-client-entry -Alias ASUS -IncludeSecret
```

Tệp trạng thái `$HOME\.gemini\config\dkmt-host-state.json` được khóa ACL chỉ cho người dùng hiện tại, SYSTEM và Administrators.

## 2. Cấu hình máy khách (`~/.dkmt/dkmt-devtunnels.json` hoặc `~/.gemini/config/dkmt-devtunnels.json`)

Sao chép mẫu từ `references/devtunnels.example.json` sang `~/.dkmt/dkmt-devtunnels.json` (khuyến nghị trên Antigravity Local để tách riêng khỏi thư mục cấu hình nội bộ `.gemini/config`, hoặc `~/.gemini/config/dkmt-devtunnels.json`) và điền `url`, `token` (và `localSecret` nếu bật) lấy từ `export-client-entry`:

```powershell
New-Item -ItemType Directory -Force "$HOME\.dkmt" | Out-Null
Copy-Item ".\references\devtunnels.example.json" "$HOME\.dkmt\dkmt-devtunnels.json"
```

Với **Antigravity Remote Agent** (hoặc môi trường đám mây không lưu tệp cục bộ), lưu toàn bộ nội dung JSON của `dkmt-devtunnels.json` vào **Network Secrets** dưới biến `DKMT_TUNNELS_JSON` và JSON định danh thiết bị vào `DKMT_DEVICES_JSON` (cần `deviceId` nếu muốn fallback sang `Remote Desktop Commander`). Hoặc có thể đặt các bộ biến riêng `DKMT_ASUS_URL`, `DKMT_ASUS_TOKEN`, `DKMT_ASUS_SECRET`, `DKMT_ASUS_NAME`, `DKMT_DESKTOP_URL`, `DKMT_DESKTOP_TOKEN`, `DKMT_DESKTOP_SECRET`, `DKMT_DESKTOP_NAME` (`DKMT_<ALIAS>_NAME` dùng để xác minh tên máy khi chỉ chạy thuần `devtunnel` không có `devices.json`/`DKMT_DEVICES_JSON`; lưu ý không thể fallback sang `fallbackMcpUrl` nếu thiếu `deviceId`).

## 3. Sử dụng bộ định tuyến (`dkmt-router` Rust trên Windows & Linux/Ubuntu, hoặc `dc-router.py` Python)

Mã nguồn Rust chuẩn đa nền tảng (**Windows SChannel** + **Linux/Ubuntu OpenSSL `libssl.so.3` dynamic `dlopen`** — không cần cài `libssl-dev`, `pkg-config` hay `cmake`) nằm sẵn trong `rust/dkmt-router` và `rust/dkmt-hostd`:

```bash
# Trên Linux / Ubuntu (Antigravity Remote Agent, Codex Cloud, WSL Ubuntu):
# Biên dịch một lần ra ~/.dkmt/bin/dkmt-router + khởi chạy Keep-Alive Multiplexer Daemon:
bash ./scripts/build-rust.sh            # thêm --install-rust nếu container chưa có cargo
~/.dkmt/bin/dkmt-router list_devices
~/.dkmt/bin/dkmt-router call get_config --device Desktop --json
```

```powershell
# Trên Windows (biên dịch lại từ mã nguồn khi cần bằng .\scripts\build-rust.ps1):
.\scripts\dkmt-router.exe list_devices
.\scripts\dkmt-router.exe call get_config --device ASUS --json
.\scripts\dkmt-router.exe daemon status

# Quản lý Host Supervisor bằng Rust trên máy đích (dkmt-hostd.exe, hoặc qua devtunnel-host.ps1 tự gọi):
.\scripts\dkmt-hostd.exe status --port 18765

# Hoặc gọi ngay qua Python stdlib không cần biên dịch trên mọi HĐH:
python .\scripts\dc-router.py list_devices

# Gọi cùng giao diện Desktop Commander (ưu tiên devtunnel, tự fallback mã 20 khi an toàn)
python .\scripts\dc-router.py call get_config --device ASUS --json

# Khuyến nghị dùng --args-file để tương thích an toàn trên cả Windows PowerShell 5.1 và PowerShell 7+
@'
{"path":"C:\\Users"}
'@ | Set-Content -Encoding UTF8 .\args.json
python .\scripts\dc-router.py call list_directory --args-file .\args.json --device Desktop
Remove-Item .\args.json -Force

# Khi cần lấy deviceId chuẩn trong clean_arguments để gọi MCP fallback
python .\scripts\dc-router.py call get_config --device Desktop --json --emit-mcp-fallback

# Đo độ trễ thực tế qua devtunnel
python .\scripts\dc-router.py benchmark --device ASUS --iterations 5
```

- **Mã thoát của `dc-router.py`:** `0` thành công (kiểm tra thêm `ok` và `pc_verified` ở chế độ `--json`), `1` lỗi công cụ (`[MCP isError]`, chế độ văn bản), `2` lỗi danh tính/cấu hình (dừng; kể cả trường hợp thiếu `deviceId` khi cần fallback), `3` `Wrong PC` (dừng ngay, cấm fallback), `4` `outcome_unknown` (lệnh có tác dụng phụ đã gửi đi — kiểm tra trạng thái trước, cấm chạy lặp, kể cả khi dùng `--force-transport devtunnel`), `10` lỗi vận chuyển/yêu cầu (`--force-transport devtunnel`, `benchmark`, lỗi `400`/`413`/`415` có `executed: false`, hoặc lỗi RPC không có `executed: false` — với lệnh chỉ đọc có thể kiểm tra cấu hình/chuyển kênh, còn với lệnh có tác dụng phụ chưa rõ trạng thái phải **dừng và kiểm tra trạng thái thực tế trên máy đích, cấm chạy lặp**), `20` `fallback_required` (chuyển sang `Remote Desktop Commander MCP`).

Nếu muốn đăng ký thành máy chủ MCP stdio cục bộ để đạt độ trễ thấp nhất (~125–180 ms nhờ HTTP/HTTPS & Proxy Keep-Alive connection pooling và giữ đủ lược đồ 25 công cụ tương đồng Desktop Commander), trỏ cấu hình MCP tới `node <đường dẫn skill>/scripts/dc-mcp-server.mjs`.

> **Lưu ý vận hành production & tự động gia hạn token 24h:**
> 1. **Tự gia hạn tức thời ở phía gọi (On-Demand Auto-Refresh):** Khi `connectToken` (thời hạn cố định 24 giờ của CLI Microsoft `devtunnel`) sắp/đã hết hạn hoặc bị relay trả HTTP `401`, cả `dc-router.py` lẫn `dc-mcp-server.mjs` tự động trích `tunnelId` từ URL `*.devtunnels.ms`, gọi `devtunnel token <tunnelId> --scopes connect --json` (nếu máy gọi đã đăng nhập cùng tài khoản Microsoft sở hữu tunnel), ghi đè nguyên tử token mới vào `dkmt-devtunnels.json` và thực thi tiếp lệnh trong ~0,8 giây mà không gián đoạn.
> 2. **Watchdog & làm mới định kỳ phía host:** Có thể đăng ký tác vụ nền không cần quyền Admin bằng `.\scripts\devtunnel-host.ps1 -Action ensure-watchdog -Port 18765` (chạy `-Action refresh-token` mỗi 6 giờ để tự hồi phục tiến trình nếu dừng và làm mới token khi còn dưới 12 giờ). `devtunnel-host.ps1` cũng tái sử dụng token còn hạn `> 12 giờ` khi khởi động lại máy và nâng ngưỡng chờ khởi tạo lạnh MCP lên 60–65 giây.
> 3. **Dự phòng mượt mà (Seamless Fallback):** Trên môi trường đám mây không cài `devtunnel` CLI (hoặc khi đặt `DKMT_DISABLE_TOKEN_AUTOREFRESH=1`), nếu token hết hạn, bộ định tuyến lập tức trả mã thoát `20` (`fallback_required: true`) trong ~1,2–1,7 giây để chuyển mượt sang `Remote Desktop Commander MCP`.

## 4. Quy tắc bảo mật bắt buộc

- **Tuyệt đối không commit** `references/devices.json`, `~/.gemini/config/dkmt-devtunnels.json`, `~/.gemini/config/dkmt-host-state.json` hay bất kỳ `connect token` / `localSecret` / UUID thật nào lên Git công khai.
- Không bật `--allow-anonymous` trên `devtunnel`.
- Không in token, UUID hay URL tunnel đầy đủ vào log chia sẻ hoặc hội thoại.
- Không chỉnh sửa proxy hệ thống, tường lửa hay tắt rào chắn bảo mật của `@wonderwhy-er/desktop-commander`.

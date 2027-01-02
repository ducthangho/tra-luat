# Kênh chính: Microsoft devtunnel hoặc HTTPS trực tiếp (cùng giao diện Desktop Commander)

Skill `dieu-khien-may-tinh` 4.2 giữ nguyên tập công cụ và tham số của **Remote Desktop Commander MCP**, đồng thời bổ sung kênh **Microsoft devtunnel** làm ưu tiên 1:

- Phía máy chủ (`dkmt host` bằng Rust, hoặc bản dự phòng Node `scripts/mcp-devtunnel-server.mjs`, bản này không có khóa tệp và không lưu bản cũ) chỉ lắng nghe trên `127.0.0.1:<port>` (mặc định `18765`), làm cầu nối **MCP Streamable HTTP ↔ MCP Stdio** tới gói chính thức `@wonderwhy-er/desktop-commander/dist/index.js` đã cài sẵn trên máy, đồng thời tự giám sát tiến trình `devtunnel.exe` và tự động xoay `connectToken` 24h trong bộ nhớ (~8–10 MB RAM). Nhờ đó toàn bộ 25 công cụ, phiên `PID`, phiên tìm kiếm và rào chắn bảo mật (`allowedDirectories`, `blockedCommands`, `defaultShell`) được giữ nguyên 100%.
- Không bật truy cập anonymous cho tunnel; luôn dùng `connect token` qua header `X-Tunnel-Authorization: tunnel <connect-token>`, `X-Tunnel-Skip-AntiPhishing-Page: true`, và tuỳ chọn `X-DKMT-Secret` để xác thực nội bộ.
- Nếu `devtunnel` chưa cấu hình, tắt, bị từ chối ở tầng xác thực, hoặc cầu nối trả `executed: false` (cùng các công cụ chỉ đọc khi mất phản hồi), `dkmt` tự động fallback sang `Remote Desktop Commander` (gọi trực tiếp `fallbackMcpUrl` nếu có, hoặc trả mã thoát `20` kèm `fallback_required: true` để agent gọi MCP `remote-desktop-commander_dc` / `remote-desktop-commander`). Nếu lệnh có tác dụng phụ đã gửi đi mà mất phản hồi, bộ định tuyến trả mã thoát `4` (`outcome_unknown`) để tránh chạy lặp mù quáng.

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

Tệp trạng thái `dkmt-host-state.json` (trong `~/.dkmt`, hoặc `~/.gemini/config` với bản cài cũ) được khóa ACL chỉ cho người dùng hiện tại, SYSTEM và Administrators.

## 1b. Host trực tiếp, không cần devtunnel hay tài khoản Microsoft

Chế độ `direct` chỉ chạy cầu nối trên `127.0.0.1:<port>`. TLS do lớp đứng trước lo, ví dụ `tailscale serve`, Cloudflare Tunnel, Caddy hoặc Nginx:

```powershell
.\scripts\dkmt.cmd host start --transport-mode direct --alias NAS --port 18765 --public-url https://nas.example.com
.\scripts\dkmt.cmd host export-client-entry --include-secret
```

- `--public-url` được lưu vào mục ghép đôi, và tên máy chủ của nó được chấp nhận trong header `Host`. Tên khác thêm bằng `--allowed-host HOST` hoặc `host.allowedHosts` trong `config.json`. Chỉ nhận tên chính xác, không có ký tự đại diện.
- Máy gọi khai báo `"transportMode": "direct"`, `url` bắt đầu bằng `https://` và `localSecret` từ 32 ký tự. HTTP thuần (`http://`) chỉ được phép với địa chỉ của chính máy này: `localhost`, `127.0.0.0/8` và `::1`, vì secret này cho quyền chạy lệnh trên máy đích. Thiếu `localSecret`, hoặc dùng HTTP thuần tới địa chỉ khác, thì dòng lệnh trả mã `2`, MCP trả lỗi.
- Chế độ `direct` không bao giờ gửi `X-Tunnel-Authorization`.
- Chế độ được ghi trong tệp trạng thái, nên `status`, `refresh-token` và `stop` về sau không cần thêm tùy chọn. `devtunnel-host.ps1` nhận `-TransportMode direct -PublicUrl ...`.
- `stop`, và `start` khi phải thay host đang chạy, chờ lệnh đang chạy xong (tối đa 30 giây) rồi mới dừng. Còn lệnh hoặc cửa sổ lệnh đang mở thì host chạy tiếp và lệnh báo lỗi; `dkmt host stop --force` ngắt tất cả. `start` mở thử một Desktop Commander trước (lâu thêm 10 đến 60 giây); không mở được thì host cũ chạy tiếp, kể cả khi có `--force`. Desktop Commander im khoảng 45 giây thì `/health` báo `mcpReady: false` và lệnh mới bị từ chối; im khoảng 10 phút thì host tự thay nó, và mọi cửa sổ lệnh đang mở trong đó mất đầu ra.
- **Đổi khóa của host** (nếu dùng tệp trạng thái riêng ngoài `~/.dkmt/dkmt-host-state.json`, truyền cùng một `--state-path <TỆP>` ở cả bốn bước): (1) `dkmt host stop --state-path <TỆP>` (hoặc bỏ `--state-path` khi dùng tệp mặc định); (2) mở đúng `<TỆP>`, sửa giá trị `"localSecret"` thành `""` và giữ nguyên các trường còn lại; (3) chạy lại `dkmt host start --state-path <TỆP>` kèm đầy đủ tùy chọn chế độ và cổng của lần trước (như `--transport-mode direct --public-url ... --port <CỔNG>` hoặc `--transport-mode devtunnel --port <CỔNG>`, vì `start` không tự nhớ cổng và chỉ tạo khóa mới khi khóa trống); (4) xuất mục ghép đôi mới bằng `dkmt host export-client-entry --state-path <TỆP> --alias <BÍ_DANH> --include-secret` rồi cập nhật đúng nguồn đang có hiệu lực trên từng máy gọi theo thứ tự ưu tiên: biến môi trường `DKMT_<BÍ_DANH>_SECRET` (luôn thắng mọi tệp JSON — phải cập nhật hoặc gỡ bỏ nếu đang đặt), tệp/chuỗi chỉ định qua `--tunnels-file` hay `DKMT_TUNNELS_JSON`, tệp mặc định `~/.dkmt/dkmt-devtunnels.json` (hoặc `~/.gemini/config/dkmt-devtunnels.json`), và gói đám mây (`dkmt-cloud-creds.py push` rồi `pull`).

## 2. Cấu hình máy khách (`~/.dkmt/dkmt-devtunnels.json` hoặc `~/.gemini/config/dkmt-devtunnels.json`)

Sao chép mẫu từ `references/devtunnels.example.json` sang `~/.dkmt/dkmt-devtunnels.json` (khuyến nghị trên Antigravity Local để tách riêng khỏi thư mục cấu hình nội bộ `.gemini/config`, hoặc `~/.gemini/config/dkmt-devtunnels.json`) và điền `url`, `token` (và `localSecret` nếu bật) lấy từ `export-client-entry`:

```powershell
New-Item -ItemType Directory -Force "$HOME\.dkmt" | Out-Null
Copy-Item ".\references\devtunnels.example.json" "$HOME\.dkmt\dkmt-devtunnels.json"
```

Với **Antigravity Remote Agent** (hoặc môi trường đám mây không lưu tệp cục bộ), lưu toàn bộ nội dung JSON của `dkmt-devtunnels.json` vào **Network Secrets** dưới biến `DKMT_TUNNELS_JSON` và JSON định danh thiết bị vào `DKMT_DEVICES_JSON` (cần `deviceId` nếu muốn fallback sang `Remote Desktop Commander`). Hoặc có thể đặt các bộ biến riêng `DKMT_ASUS_URL`, `DKMT_ASUS_TOKEN`, `DKMT_ASUS_SECRET`, `DKMT_ASUS_NAME`, `DKMT_DESKTOP_URL`, `DKMT_DESKTOP_TOKEN`, `DKMT_DESKTOP_SECRET`, `DKMT_DESKTOP_NAME` (`DKMT_<ALIAS>_NAME` dùng để xác minh tên máy khi chỉ chạy thuần `devtunnel` không có `devices.json`/`DKMT_DEVICES_JSON`; lưu ý không thể fallback sang `fallbackMcpUrl` nếu thiếu `deviceId`).

### Thứ tự tìm cấu hình

| Tệp | Thứ tự |
|---|---|
| `devices.json` | `--devices-file`, `DKMT_DEVICES_JSON`, `~/.dkmt/devices.json`, `references/devices.json`, `~/.gemini/config/dkmt-devices.json` |
| `dkmt-devtunnels.json` | `--tunnels-file`, `DKMT_TUNNELS_JSON`, `~/.dkmt/`, `~/.gemini/config/` |
| `config.json` | `--config-file`, `DKMT_CONFIG_JSON`, `~/.dkmt/config.json` |

`DKMT_CONFIG_DIR` thay cho `~/.dkmt` khi tìm cấu hình, `DKMT_STATE_DIR` thay cho `~/.dkmt` khi ghi trạng thái của daemon và host.

`devices.json` có hai dạng. Dạng mảng cũ bắt buộc `deviceId` ở mọi mục. Dạng `{"version": 2, "devices": [...]}` cho phép bỏ `deviceId` với máy chỉ dùng kênh chính, và nhận thêm `preferredGui` (`anydesk`, `crd`, `ultraviewer`). Các bí danh `local`, `mcp`, `devices`, `tunnels`, `fallback_mcp`, `config`, `state`, `creds` bị cấm vì trùng biến môi trường của công cụ.

### Gói cấu hình đám mây (tùy chọn, cho Remote Agent)

Máy chủ có thể đăng một tệp mã hóa `dkmt_creds.enc` chứa `devices.json` và `dkmt-devtunnels.json`. Máy gọi có khóa và địa chỉ tệp sẽ tự tạo cấu hình khi `~/.dkmt` còn trống, và tự lấy connect token mới khi token cũ hết hạn mà không cần `devtunnel` CLI. Không đặt khóa hoặc địa chỉ thì tính năng này tắt hẳn, không có lượt gọi mạng nào.

```powershell
# Trên máy có cấu hình đầy đủ (ví dụ ASUS), sau khi đặt khóa riêng DKMT_MASTER_KEY (từ 32 ký tự, có ít nhất 10 ký tự khác nhau, không lặp lại một đoạn; tạo bằng `python -c "import secrets; print(secrets.token_hex(32))"`):
python .\scripts\dkmt-cloud-creds.py push --init                  # tạo tệp trên Google Drive bằng gws, in ra fileId
python .\scripts\dkmt-cloud-creds.py push                         # cập nhật tệp đã tạo
python .\scripts\dkmt-cloud-creds.py push --out-enc .\creds.enc   # chỉ ghi tệp, để tự đặt lên HTTPS của riêng bạn
python .\scripts\dkmt-cloud-creds.py status

# Trên máy khác, khi muốn tải thủ công (ghi đè cấu hình hiện có):
python3 ./scripts/dkmt-cloud-creds.py pull
```

- **Khóa riêng biệt:** Mặc định **chỉ nhận `DKMT_MASTER_KEY`** (tách biệt hẳn với `TL_MASTER_KEY` để việc lộ hoặc cấp quyền khóa khác không cho phép điều khiển máy tính; chỉ khi đặt tường minh `DKMT_ALLOW_TL_MASTER_KEY=1` mới chấp nhận `TL_MASTER_KEY`). Hãy dùng khóa ngẫu nhiên dài (256-bit), vì ai giải mã được gói này sẽ chạy được lệnh trên các máy.
- **Địa chỉ gói**, lấy mục đầu tiên có giá trị: `DKMT_CREDS_FILE` (tệp cục bộ), `DKMT_CREDS_URL` (`https://`, hoặc `http://` tới loopback `localhost`, `127.0.0.0/8`, `[::1]`), `DKMT_CREDS_FILEID` (Google Drive), `cloudBundle` trong `~/.dkmt/config.json`, hoặc `references/cloud-bundle.json` (chỉ dùng cho gói Personal Skill riêng tư; **không bao giờ commit `references/cloud-bundle.json` chứa `fileId` thật lên kho GitHub công khai**).
- **Khi nào tự tạo cấu hình:** chỉ khi chưa có `--tunnels-file`, `DKMT_TUNNELS_JSON`, `DKMT_<BÍ_DANH>_URL` hay tệp `dkmt-devtunnels.json` nào. Không tải được gói thì coi như chưa cấu hình (`list_devices` báo `Unconfigured`, `call` trả `20`). Gói tải về nhưng sai khóa, bị sửa hoặc sai cấu trúc thì trả mã `2`.
- **Không nhận gói cũ hơn:** mỗi máy ghi số phiên bản của gói đã dùng vào `dkmt-cloud-state.json` trong thư mục cấu hình (`~/.dkmt` hoặc `DKMT_CONFIG_DIR`, miễn là nằm ngoài kho Git và đọc/ghi được; nếu thư mục này chỉ đọc hoặc nằm trong Git thì máy gọi không lưu được mốc nên không áp dụng gói tự động). Gói có số nhỏ hơn mốc đang lưu thì không dùng: tự tạo cấu hình và `pull` trả mã `2`, tự lấy token mới thì coi như không có gói. Muốn quay về gói cũ có chủ ý thì chạy `pull --allow-older` (lệnh này đặt lại mốc trong `dkmt-cloud-state.json` thành số của gói ấy cho các lần gọi sau). Máy chưa có mốc nguyên hợp lệ thì chưa có số để so.
- **Không bao giờ ghi bản giải mã vào kho Git.** Nếu `DKMT_CONFIG_DIR` nằm trong một kho Git, công cụ từ chối với mã `2`.
- **Tự đăng lại:** sau lần `push` đầu tiên lên Drive, `~/.dkmt/dkmt-cloud-sync.json` có `"enabled": true` và host tự chạy `push` mỗi khi xoay token. Đặt `false` để tắt. Lỗi đăng không ảnh hưởng tới host (lưu ý khi nâng cấp: nếu host đang dùng khóa cũ chưa đạt ngưỡng 32 ký tự / 10 ký tự khác nhau / không lặp đoạn của `push`, việc tự đăng sẽ dừng và ghi lỗi ở nhật ký host cho tới khi đổi khóa mạnh hơn, dù phía đọc vẫn giải mã được gói cũ).
- `DKMT_DISABLE_CLOUD_CREDS=1` tắt toàn bộ ở phía gọi. `doctor --json` báo trạng thái ở `config.cloud_bundle`.

### Proxy (`config.json`, mẫu ở `references/config.example.json`)

Proxy phụ thuộc máy đang gọi, nên mỗi máy có `config.json` riêng. Không có tệp thì dùng mặc định. Tệp sai cú pháp hoặc sai kiểu thì trả mã `2`.

- `auto` (mặc định): lấy proxy theo thứ tự `devices.<BÍ_DANH>.proxy`, `proxy.url`, `HTTPS_PROXY`/`HTTP_PROXY`, proxy hệ thống của Windows. Không nối được tới proxy trong `connectTimeoutMs` thì đi thẳng ngay trong lượt gọi đó, và bỏ qua proxy trong `cooldownSec` giây (nhân đôi mỗi lần hỏng, tối đa 5 phút, xóa khi đổi mạng).
- Proxy trả `403` hoặc `407` là chính sách của cơ quan, công cụ không đi vòng.
- `manual`: địa chỉ loopback và đích khớp `noProxy` đi thẳng; mọi đích khác đi qua URL hiệu lực của `devices.<BÍ_DANH>.proxy.url` hoặc `proxy.url` (chế độ này không đọc `HTTPS_PROXY`/`HTTP_PROXY` hay `NO_PROXY`; thiếu URL hiệu lực khi cần qua proxy thì trả mã `2`), và proxy hỏng thì lệnh báo lỗi chứ không đi thẳng. `direct`: không dùng proxy.
- Một tên trong `noProxy` khớp cả tên con: `example.com` khớp `nas.example.com`, không khớp `myexample.com`. Ghi kèm cổng, như `example.com:8443`, thì chỉ khớp cổng ấy. Mục `*` đứng riêng khớp mọi đích; ngoài `*`, đừng dùng ký tự mẫu khác vì các bản máy gọi hiểu chúng khác nhau.
- `devices.<BÍ_DANH>.proxy` kế thừa từng trường đơn còn thiếu (`mode`, `url`) từ `proxy`, còn nếu khai `noProxy` riêng (kể cả mảng rỗng `[]`) thì thay thế toàn bộ danh sách `noProxy` chung.
- Proxy hỏng cú pháp trả mã `2`. Địa chỉ loopback luôn bỏ qua proxy (IPv6 viết đúng `[::1]`; dạng viết dài chỉ được bản Python/Node chuẩn hóa, còn địa chỉ ánh xạ `::ffff:127.0.0.1` không được bản nào coi là loopback). PAC chưa được hỗ trợ, `doctor` sẽ báo nếu Windows đang dùng PAC.
- `dc-mcp-server.mjs` không đọc proxy hệ thống của Windows. Nếu dùng nó, hãy đặt `proxy.url` (hoặc `HTTPS_PROXY` khi dùng chế độ `auto`).

### Gọi chính máy này (loopback)

Khi máy đích chính là máy đang gọi, `dkmt` (kể cả `dkmt mcp-stdio`) nối thẳng tới host trên `127.0.0.1` thay vì đi vòng qua relay của Microsoft. `call --json` ghi `transport: "loopback"`, `list_devices --json` ghi `preferred_transport: "loopback"`; `mcp-stdio` trả nguyên kết quả của host nên không có trường này.

- Điều kiện: tên máy khớp hoàn toàn (không áp dụng quy tắc 15 ký tự), tệp trạng thái host do chính máy này ghi, cổng đó tự xưng đúng tên máy này và chứng minh nó biết khóa. Thiếu một điều kiện thì đi kênh đã cấu hình như cũ.
- Bộ định tuyến hỏi tên cổng bằng `GET /health` không kèm khóa, rồi mới gửi khóa và tham số, vì tệp trạng thái của host đã tắt vẫn còn đó và cổng có thể đã thuộc về chương trình khác. Chỉ chấp nhận câu trả lời HTTP đúng dạng, mang đúng một tên trong header `X-DKMT-Actual-Computer`, và phần header đến đủ trong 0,75 giây tính cả lúc kết nối. Mã HTTP nào cũng được, vì host từ chối yêu cầu thiếu khóa vẫn xưng tên.
- Tên thì chương trình nào cũng xưng được, nên câu hỏi mang một chuỗi ngẫu nhiên trong `X-DKMT-Challenge` và cổng phải trả `X-DKMT-Proof`: HMAC-SHA256 của chuỗi ấy cùng số cổng và tên máy, với khóa là `localSecret`. Host chỉ trả lời khi `Host` là `127.0.0.1:<cổng>`. Khóa phải là chuỗi từ 32 ký tự ASCII nhìn thấy được, không có khoảng trắng, xét đúng như ghi trong tệp trạng thái. Khóa như thế thì `start` và `refresh-token` giữ nguyên. Chưa có khóa (trường vắng, rỗng hay chỉ có khoảng trắng) và không có host nào đang chạy thì hai lệnh ấy tạo khóa mới. Giá trị khác thì chúng báo lỗi trước khi dừng hay ghi gì.
- Host đang chạy mà không chứng minh được (bản cũ, bị treo, hay tệp trạng thái không giữ đúng khóa của nó): `dkmt` tự đi kênh đã cấu hình; `status` báo chưa sẵn sàng; `start`, `stop`, `refresh-token` không kèm `--force` từ chối và để nguyên nó.
- `call` chỉ gửi lại qua kênh đã cấu hình khi host chắc chắn chưa chạy lệnh. Mất phản hồi của lệnh có tác dụng phụ vẫn trả mã `4`. `list_devices` hỏi tiếp kênh đã cấu hình khi host cục bộ chưa sẵn sàng.
- Sau bước hỏi tên, câu trả lời mang tên máy khác thì dừng như ở mọi kênh: `call` trả mã `3`, `list_devices` báo `blocked-wrong-pc`, `mcp-stdio` trả lỗi `-32003`. Không gửi lại qua relay.
- `--force-transport devtunnel` và `benchmark` luôn đo kênh đã cấu hình. `DKMT_DISABLE_LOOPBACK=1` tắt đường tắt. `dc-mcp-server.mjs` chưa có đường tắt này.
- Đo ngày 23-12-2026 bằng PowerShell trên từng máy, 5 lượt sau lượt đầu, cùng một lời gọi `get_file_info`: ASUS 51–138 ms so với 233–786 ms qua relay; Desktop 4–19 ms so với 113–523 ms. Đó là thời gian HTTP tới host, chưa gồm khởi động bộ định tuyến.

### Nén gzip

Hai đầu tự thương lượng qua HTTP header, không cần bật. Host nén phản hồi từ 1 KB khi kết quả nhỏ hơn 90% bản gốc. `dkmt` chỉ nén yêu cầu sau khi host đã báo hỗ trợ, nên daemon hưởng lợi nhiều nhất. Giới hạn 16 MiB áp cho cả dữ liệu trên dây lẫn dữ liệu sau giải nén. Tắt bằng `"compression": {"mode": "off"}`. Đo thực tế bằng `benchmark --json`, trường `compression_probe` và `payload`.

## 3. Sử dụng bộ định tuyến (`dkmt`)

```bash
./scripts/dkmt list_devices                              # Linux; trên Windows: .\scripts\dkmt.cmd list_devices
./scripts/dkmt call list_directory --args-file args.json --device Desktop
./scripts/dkmt call get_config --device Desktop --json --emit-mcp-fallback   # deviceId cho MCP fallback
./scripts/dkmt benchmark --device ASUS --iterations 5
```

- Lần đầu, `dkmt` chép bản dựng sẵn của nền này từ `bin/` sang `~/.dkmt/bin/<mã bản dựng>`, kiểm băm theo `bin/SHA256SUMS` rồi chạy. Nó không bao giờ biên dịch.
- Trên Windows luôn truyền tham số JSON bằng `--args-file`, vì `cmd` sửa dấu `%` và dấu nháy.
- Bản dựng sẵn có cho Windows x64 và Linux x64. Linux chưa có host dựng sẵn.
- Muốn chạy bản tự dựng: `scripts/build-rust.sh` hoặc `scripts/build-rust.ps1`, rồi đặt `DKMT_FROM_SOURCE=1`. Không dùng đích musl, vì bộ định tuyến nạp `libssl.so.3` của hệ thống lúc chạy. Bản trong `bin/` do `scripts/build-release.sh` dựng, và CI dựng lại để so từng byte.

### Dự phòng bằng Python

Khi máy không phải x64 hoặc bản dựng sẵn không chạy được, `dkmt` tự dùng `scripts/dc-router.py` với cùng tham số, kết quả và mã thoát, và báo một dòng ra `stderr`. Lệnh đã giao cho bản Rust thì không chạy lại bằng Python.

### Chẩn đoán và trang cài đặt

```powershell
.\scripts\dkmt.cmd doctor            # 7 mục, đã che token, UUID và địa chỉ
.\scripts\dkmt.cmd doctor --json --device NAS
.\scripts\dkmt.cmd ui                # mở trang cài đặt trong trình duyệt
```

`ui` chỉ nghe trên `127.0.0.1` với cổng ngẫu nhiên, mở bằng mã dùng một lần trong 60 giây, không dùng cookie và không có API chạy lệnh. Token và secret đã lưu không bao giờ hiện lại. Riêng nút xuất mục ghép đôi của chính máy này có hỏi xác nhận. Tiến trình tự tắt khi đóng tab, sau 5 phút không thao tác (`ui.idleTimeoutSec`) hoặc khi không có phiên nào mở trong 90 giây. Trên Linux không có màn hình, `ui` từ chối chạy, hãy dùng `doctor`.

- **Mã thoát của `dkmt`:** `0` thành công (kiểm tra thêm `ok` và `pc_verified` ở chế độ `--json`), `1` lỗi công cụ (`[MCP isError]`, chế độ văn bản), `2` lỗi danh tính/cấu hình (dừng; kể cả trường hợp thiếu `deviceId` khi cần fallback), `3` `Wrong PC` (câu trả lời mang tên máy khác, dù mã HTTP là gì: dừng ngay, cấm fallback), `4` `outcome_unknown` (lệnh có tác dụng phụ đã gửi đi — kiểm tra trạng thái trước, cấm chạy lặp, kể cả khi dùng `--force-transport devtunnel`), `10` lỗi vận chuyển/yêu cầu (`--force-transport devtunnel`, `benchmark`, lỗi `400`/`413`/`415` có `executed: false`, hoặc lỗi RPC không có `executed: false` — với lệnh chỉ đọc có thể kiểm tra cấu hình/chuyển kênh, còn với lệnh có tác dụng phụ chưa rõ trạng thái phải **dừng và kiểm tra trạng thái thực tế trên máy đích, cấm chạy lặp**), `20` `fallback_required` (chuyển sang `Remote Desktop Commander MCP`; lý do có `host_unreachable` thì máy có thể đã tắt, ngủ hoặc mất mạng: kiểm tra máy trước khi thử kênh ấy).

Nếu muốn đăng ký thành máy chủ MCP stdio cục bộ để đạt độ trễ thấp nhất (~125–180 ms nhờ HTTP/HTTPS & Proxy Keep-Alive connection pooling và giữ đủ lược đồ 25 công cụ tương đồng Desktop Commander), trỏ cấu hình MCP tới `node <đường dẫn skill>/scripts/dc-mcp-server.mjs`.

> **Lưu ý vận hành production & tự động gia hạn token 24h:**
> 1. **Tự gia hạn tức thời ở phía gọi (On-Demand Auto-Refresh):** Khi `connectToken` (thời hạn cố định 24 giờ của CLI Microsoft `devtunnel`) sắp/đã hết hạn hoặc bị relay trả HTTP `401`, cả `dkmt` lẫn `dc-mcp-server.mjs` tự động trích `tunnelId` từ URL `*.devtunnels.ms`, gọi `devtunnel token <tunnelId> --scopes connect --json` (nếu máy gọi đã đăng nhập cùng tài khoản Microsoft sở hữu tunnel), ghi đè nguyên tử token mới vào `dkmt-devtunnels.json` và thực thi tiếp lệnh mà không gián đoạn (~0,8 giây qua API trực tiếp; trên Windows bản Python và Node mở thêm PowerShell với trần 20 giây cho mỗi lần kiểm — tối đa hai lần cho một lượt thăm dò hoặc lời gọi đơn lẻ tới một thiết bị khi vừa làm mới sớm vừa gặp `401`; lệnh nhiều máy như `list_devices` chạy song song theo từng thiết bị, còn `benchmark` lặp theo từng bước đo và số vòng). Trên Windows, mọi máy gọi kiểm chữ ký Microsoft của `devtunnel.exe` trước khi chạy, như host; không đạt hay không kiểm được thì coi như không có CLI. Lý do ghi ở `stderr` của máy gọi; qua daemon thì không hiện, chạy lại với `--no-daemon` để xem.
> 2. **Watchdog & làm mới định kỳ phía host:** Có thể đăng ký tác vụ nền không cần quyền Admin bằng `.\scripts\devtunnel-host.ps1 -Action ensure-watchdog -Port 18765` (chạy `-Action refresh-token` mỗi 30 phút để tự hồi phục tiến trình nếu dừng và làm mới token khi còn dưới 12 giờ). `devtunnel-host.ps1` cũng tái sử dụng token còn hạn `> 12 giờ` khi khởi động lại máy và nâng ngưỡng chờ khởi tạo lạnh MCP lên 60–65 giây.
> 3. **Dự phòng mượt mà (Seamless Fallback):** Trên môi trường đám mây không cài `devtunnel` CLI và không có gói cấu hình đám mây (hoặc khi đặt `DKMT_DISABLE_TOKEN_AUTOREFRESH=1`), nếu token hết hạn, bộ định tuyến lập tức trả mã thoát `20` (`fallback_required: true`) trong ~1,2–1,7 giây để chuyển mượt sang `Remote Desktop Commander MCP`.

## 4. Quy tắc bảo mật bắt buộc

- **Tuyệt đối không commit** `references/devices.json`, `~/.dkmt/*`, `~/.gemini/config/dkmt-devtunnels.json`, `~/.gemini/config/dkmt-host-state.json` hay bất kỳ `connect token` / `localSecret` / UUID thật nào lên Git công khai.
- Không bật `--allow-anonymous` trên `devtunnel`.
- Không in token, UUID hay URL tunnel đầy đủ vào log chia sẻ hoặc hội thoại.
- Không chỉnh sửa proxy hệ thống, tường lửa hay tắt rào chắn bảo mật của `@wonderwhy-er/desktop-commander`.

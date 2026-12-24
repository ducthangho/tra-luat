VERDICT: changes_requested

## Thông tin phiên review

- **Đối tượng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md` (Issue `#1871`, `packet_id`: `dkmt-hostd-ghi-trang-thai`, review đặc tả lượt 1).
- **SHA-256 đặc tả (như được giao; reviewer không chạy lệnh để tự tính băm):** `aa56721e194a0009b074c46dce25d4924cf73353e85d64256e388c4165432d7b`.
- **Commit kho làm việc (như được giao; reviewer không chạy git để tự kiểm):** `4fc52a33d7709212f9c194eabe5fdaa9b187c746`.
- **Bề mặt thực thi:** `google_antigravity` (`gemini`), chế độ chỉ đọc trong thư mục kho, không chạy lệnh terminal, không ghi tệp.

## Bảng lớp

| `class_slug` | Mức cao nhất còn mở | Số biểu hiện | `finding_ids` | Trạng thái |
|---|---:|---:|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | P1 | 2 | `F01`, `F02` | `mo` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | P1 | 2 | `F03`, `F04` | `mo` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | P1 | 2 | `F05`, `F06` | `mo` |
| `tuan-thu-trinh-bay-dac-ta` | P3 | 1 | `F07` | `mo` |

## Kiểm kê toàn bộ nơi ghi tệp trạng thái và phần đặc tả bỏ sót trên mã nền

1. **Trong Rust (`.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`):**
   - Đúng là có **9** chỗ khớp `save_host_state(`: 1 định nghĩa (`supervisor.rs:91`) và 8 lời gọi tại `cmd_start` (`supervisor.rs:864`, `supervisor.rs:896`), `ensure_tunnel` (`supervisor.rs:919`), `cmd_stop` (`supervisor.rs:943`), `cmd_refresh_token` (`supervisor.rs:974`), `supervise_tunnel` (`supervisor.rs:1119`), `rotate_token` (`supervisor.rs:1148`), `run_supervise_daemon` (`supervisor.rs:1167`).
   - **Đặc tả bỏ sót một lệnh ghi trực tiếp không nguyên tử bên trong `save_host_state`:** `fs::write(path, b"")` tại `supervisor.rs:98` tạo tệp 0 byte ngay trên `path` trước khi gọi `lock_private_acl` và `atomic_write_private` (`supervisor.rs:100-106`) — xem `F03`.
2. **Trong PowerShell (`.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1`):**
   - `Save-HostState` định nghĩa tại `devtunnel-host.ps1:179-196` (cũng ghi 0 byte tại `devtunnel-host.ps1:184` rồi `WriteAllText` không nguyên tử tại `devtunnel-host.ps1:195`), được gọi tại `stop` (`devtunnel-host.ps1:671`), `refresh-token` (`devtunnel-host.ps1:803`), `start` sau `devtunnel create` (`devtunnel-host.ps1:1023`), và qua `$persistState` (`devtunnel-host.ps1:1091`, gọi tại `1142`, `1172`, `1199`, `1219`).
3. **Nơi chỉ đọc đã đối chiếu trong phạm vi tệp đọc được:** `rust/dkmt-hostd/src/main.rs:146-149` (`status`), `supervisor.rs:992-1017` (`cmd_export_client_entry`), `rust/dkmt-router/src/doctor.rs:312,344-347`, `rust/dkmt-router/src/ui.rs:437,456`, `scripts/dkmt-cloud-creds.py:70-75,117`.
4. **Những điểm sai/thiếu khác của đặc tả khi mô tả mã nền:**
   - §2.1 (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:35`) viết *"trừ hai lệnh đặt quyền tệp `whoami` và `icacls` đã có. Mỗi lệnh ấy có hạn 5 giây"*, dễ hiểu lầm hạn 5 giây đã có sẵn: trên mã nền `supervisor.rs:126-158`, `lock_private_acl` gọi `Command::output()` (`132`) và `Command::status()` (`151`) **không có timeout** (`F04`).
   - Trên mã nền, `cmd_start` (`supervisor.rs:854-869`) chỉ gọi `save_host_state` bên trong `if !reusable` (`864`) và khi `latest.url.is_empty()` (`896`): nếu cầu nối `reusable == true` và `url` đã có, token mới xin ở `ensure_tunnel` (`929-931`) và các thay đổi từ `prepare_state` bị bỏ rơi hoàn toàn; `reusable` (`854-857`) cũng không kiểm việc đổi `tunnelId` (`F02`).
   - `supervise_tunnel` (`supervisor.rs:1108-1119`) gọi `resolve_port_url` (tối đa `DEVTUNNEL_TIMEOUT = 30s`, `supervisor.rs:27`) **trước** khi lưu `tunnelPid` (`F01`).
   - §2.3 (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:58`) chỉ nhắc lỗi lưu bị bỏ qua ở luồng tunnel (`supervisor.rs:1119`), nhưng `rotate_token` (`supervisor.rs:1148`) cũng bỏ qua lỗi lưu (`let _ = save_host_state(...)`) rồi vẫn đồng bộ client config và đẩy cloud bundle (`1149-1152`) (`F01`).

---

## Chi tiết findings

### F01 · P1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:47-58` (bảng §2.3 và các gạch đầu dòng về tiến trình nền).
- **Cơ chế hỏng cụ thể:** Làm đúng bảng §2.3 vẫn làm mất `mcpPid`, ghi giá trị cũ/lẫn chế độ, hoặc làm máy mất đường điều khiển từ xa trong bốn tình huống:
  1. **Đổi `--tunnel-id` hoặc đổi `--port` ở chế độ `devtunnel` để lại `url` và `connectToken` cũ:** Hàng 1 (`:47`) chỉ xoá `url` khi *"đổi chế độ hoặc có `--public-url`"*, không xoá `url` và `connectToken` khi người dùng truyền `--tunnel-id` khác giá trị trên đĩa (trái với `devtunnel-host.ps1:972-985` xoá `url` khi đổi `port` hoặc `tunnelId`), và không xoá `url` khi đổi `--port` ở chế độ `devtunnel`. Hệ quả trực tiếp từ chính bảng §2.3: hàng 5–6 (`:51-52`) chỉ ghi `url` khi *trên đĩa còn trống* nên `url` vĩnh viễn kẹt ở tunnel/cổng cũ; `ensure_tunnel` (`supervisor.rs:929`) bỏ qua bước xin token nếu token cũ còn >12h; kể cả khi xin token mới cho tunnel mới, hàng 7 (`:53`) so hạn token mới với token cũ của tunnel cũ và có thể bỏ qua. Ngoài ra, hàng 1 liệt kê `alias`, `allowedHosts`, `tunnelId` nhưng không nêu rõ giữ giá trị đĩa khi tham số dòng lệnh trống / gộp không trùng `allowedHosts` như `prepare_state` (`supervisor.rs:794-808`).
  2. **Đổi từ `devtunnel` sang `direct` bị tiến trình nền / `start` cũ ghi ngược trở lại:** Hàng 1 giữ nguyên `tunnelId` cũ trên đĩa và xoá `url` khi chuyển sang `direct`. Hàng 5 (`:51`) **không đặt điều kiện nào lên `tunnelPid`**, còn hàng 5, hàng 6 (`:52`) và hàng 7 (`:53`) đều **không kiểm `!disk.is_direct()`** (và hàng 5–6 không kiểm `disk.port == port`). Một `supervise_tunnel` đang chạy dở (chưa tắt xong) hoặc một lệnh `start` `devtunnel` xen ngang thấy `url` trống và `tunnelId` vẫn khớp sẽ ghi ngược `tunnelPid`, `url` devtunnel và `connectToken` vào trạng thái đang ở chế độ `direct` — làm hỏng đường điều khiển `direct` và để lại `tunnelPid` ma.
  3. **Hàng 4 (`:50`, `mcpPid`, điều kiện `không`) ghi đè `mcpPid` đang sống:** `run_supervise_daemon` (`supervisor.rs:1167`) lưu `mcpPid = std::process::id()` **trước** khi gọi `find_desktop_commander_entry` (`1183`) và `run_bridge_http_server` / `TcpListener::bind` (`1186`, `http_server.rs:604`). Nếu có một phiên `supervise` thứ hai khởi chạy khi cầu nối hiện tại đang nghe trên cổng, phiên thứ hai ghi đè `mcpPid` của cầu nối đang sống bằng PID của chính nó rồi thoát lỗi `EADDRINUSE` — làm mất `mcpPid` sống, khiến `stop` về sau không tắt được cầu nối thật.
  4. **Cửa sổ 30 giây không có `tunnelPid` và thiếu luật lỗi cho luồng nền:**
     - `supervise_tunnel` (`supervisor.rs:1108-1119`) chờ `resolve_port_url` (hạn 30 giây, `supervisor.rs:27`) trước khi ghi `tunnelPid`; nếu `stop` hoặc `start` chạy trong cửa sổ này sẽ không thấy `tunnelPid` để tắt.
     - Mục `:56-58` quy định luồng tunnel đọc *lỗi* thì chờ thử lại, nhưng bỏ sót trường hợp tệp bị xoá (`chưa có tệp` — nếu coi là `tunnelPid == 0` rồi sinh `devtunnel host`, bước ghi sau đó thất bại vì luồng tunnel không được tạo tệp mới theo §2.2 `:41`).
     - Mục `:56-58` bỏ sót hoàn toàn xử lý lỗi đọc/thiếu tệp và lỗi ghi của `rotate_token`: trên mã nền `supervisor.rs:1140,1148`, đọc lỗi rơi về chuỗi rỗng (ép xin token mỗi 30 phút) và lỗi ghi bị nuốt (`let _ = save_host_state(...)`) rồi vẫn đồng bộ cấu hình máy khách và đẩy cloud bundle với token chưa lưu được.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:47-58`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:27,785-830,929-931,1108-1119,1137-1153,1167-1186`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:604`; `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1:972-985`.
- **Đề xuất sửa:**
  - Bổ sung vào hàng 1: giữ `alias`/`tunnelId` đĩa khi CLI trống và gộp `allowedHosts` như `prepare_state`; khi đổi `tunnelId` (khác giá trị trên đĩa) thì xoá cả `url` và `connectToken` (đồng thời đánh dấu không `reusable` trong `cmd_start`); khi đổi `port` ở chế độ `devtunnel` thì xoá `url`.
  - Bổ sung điều kiện `!disk.is_direct()` cho hàng 5, 6, 7; bổ sung điều kiện `disk.tunnel_id == tid` (và `disk.mcp_pid == self_pid` cho tiến trình nền) vào phép ghi `tunnelPid` ở hàng 5; bổ sung `disk.port == port` vào phép ghi `url` ở hàng 5–6.
  - Sửa trình tự hàng 4: ghi `mcpPid` sau khi `TcpListener::bind` thành công (hoặc ghi kèm hoàn tác có điều kiện nếu `bind`/khởi động thất bại, với điều kiện `disk.mcp_pid == self_pid`).
  - Trong `supervise_tunnel`, ghi `tunnelPid` ngay sau khi `spawn` thành công, tách khỏi bước `resolve_port_url` và ghi `url` ở lần cập nhật riêng sau đó; nêu rõ khi đọc gặp `chưa có tệp` hoặc lỗi đọc ở cả `supervise_tunnel` và `rotate_token` thì báo stderr, chờ rồi thử lại, không sinh `devtunnel`/không xin token; nếu `rotate_token` ghi lỗi thì báo stderr và không đồng bộ client config / không đẩy cloud bundle.

### F02 · P1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:53,59` (hàng 7 bảng §2.3 và câu đồng bộ cấu hình máy khách).
- **Cơ chế hỏng cụ thể:**
  1. **`refresh-token --force-refresh` bị phá vỡ bởi quy tắc so hạn tuyệt đối:** Hàng 7 (`:53`) quy định chung cho cả `refresh-token`: chỉ ghi `connectToken` khi *"token mới hết hạn muộn hơn token trên đĩa"*. Khi người dùng chạy `refresh-token --force-refresh` (`main.rs:152`, `supervisor.rs:972`) để thay token bị thu hồi/rò rỉ, hoặc trong cùng một giây (`new_exp == disk_exp`), hoặc trên máy trước đó chạy `devtunnel-host.ps1` vốn xin token hạn `30d` (`devtunnel-host.ps1:7`) còn `dkmt-hostd` xin token 24h (`supervisor.rs:29`), token mới có `exp <= disk_exp` sẽ bị từ chối ghi — lệnh cưỡng bức đổi token im lặng thất bại.
  2. **Thiếu định nghĩa khi `jwt_exp` trả về `None`:** Hàm `jwt_exp` (`basics.rs:582-586`) trả về `Option<f64>`. Nếu token mới do `devtunnel token` trả về không ở dạng JWT đọc được `exp` (`None`), phép so `new_exp > disk_exp` sẽ sai ngay cả khi trên đĩa đang trống (`None > None` là `false`) hoặc token đĩa đã hết hạn (`None > Some(expired)` là `false`) — làm `connectToken` không bao giờ được lưu và máy mất đường điều khiển từ xa.
  3. **Đồng bộ sai/xoá rỗng token cục bộ và bỏ rơi token khi `reusable == true`:**
     - Nếu hàng 7 bỏ qua việc ghi `connectToken` (vì `tunnelId` đổi hoặc đĩa có token mới hơn), đặc tả không nêu kết quả `cmd_refresh_token` phải đặt `Refreshed: false` và **không** gọi `push_cloud_bundle`.
     - `sync_token_to_local_client_config` (`supervisor.rs:561-589`) chỉ kiểm `url.is_empty()` (`564`), **không kiểm `token.is_empty()`**. Khi `update_host_state` trả về trạng thái đã đổi `tunnelId` (hoặc có `connectToken` rỗng) mà vẫn còn `url` khớp, dòng `:59` sẽ ghi `"token": ""` đè vào `~/.dkmt/dkmt-devtunnels.json`.
     - Trên mã nền `cmd_start` (`supervisor.rs:859-869`), `save_host_state` chỉ chạy khi `!reusable`. Đặc tả không bắt buộc `cmd_start` phải ghi kết quả bước chuẩn bị (hàng 1) và token vừa xin ở `ensure_tunnel` (`supervisor.rs:929-931`, hàng 7) ngay cả khi `reusable == true`.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:53,59`; `.agents/skills/dieu-khien-may-tinh/rust/common/basics.rs:582-586`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:29,561-589,854-869,929-931,972-989`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs:152`; `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1:7`.
- **Đề xuất sửa:**
  - Nêu tường minh ma trận quyết định ghi cho hàng 7: (a) buộc `!disk.is_direct() && disk.tunnel_id == tid && !fresh.is_empty()`; (b) với `force == true`: ghi đè nếu `disk.connect_token == token_before_mint` (CAS — chưa có nơi khác thay token xen giữa), chỉ rơi về so hạn nếu đĩa đã bị đổi thành token khác; (c) với `force == false`: nếu `disk.connect_token` trống thì ghi; nếu cả hai đọc được `jwt_exp` thì ghi khi `fresh_exp > disk_exp`; nếu chỉ `fresh` đọc được `jwt_exp` thì ghi; nếu `fresh` không đọc được `jwt_exp` thì ghi khi `disk.connect_token == token_before_mint` (tránh ghi đè token mới hơn do nơi khác lưu xen giữa).
  - Ghi rõ hàm cập nhật trả thêm cờ `updated` (hoặc đối chiếu thay đổi thực tế): `cmd_refresh_token` chỉ đặt `Refreshed: true` và gọi `push_cloud_bundle` khi token thực sự được thay đổi; `sync_token_to_local_client_config` phải bỏ qua khi `token.is_empty()`.
  - Ghi rõ trong `cmd_start`: lưu hàng 1 và token mới xin ở `ensure_tunnel` độc lập với nhánh `reusable`, và `reusable` phải sai khi `tunnelId` thay đổi.

### F03 · P1 · `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:34-37,41,62` (§2.1, §2.2 và yêu cầu giấu bí mật trong lỗi).
- **Cơ chế hỏng cụ thể:** Có bốn khe hở ở tầng đọc/khoá/ghi tệp khiến đúng đặc tả vẫn tự làm hỏng tệp hoặc rò rỉ bí mật:
  1. **Tạo tệp rỗng 0 byte tự làm liệt §2.2:** Mã nền `save_host_state` (`supervisor.rs:95-106`) tạo tệp 0 byte trực tiếp tại `path` (`fs::write(path, b"")` ở `98`) trước `lock_private_acl` và `atomic_write_private` (`106`), và **không xoá tệp 0 byte** nếu `atomic_write_private` thất bại hoặc tiến trình bị giết giữa dòng 98 và 106. Kết hợp với §2.2 (`:41`, tệp rỗng là lỗi cứng), một lần khởi tạo lỗi duy nhất để lại tệp 0 byte làm liệt vĩnh viễn mọi lệnh `start`/`stop`/`refresh-token`/`supervise`, đồng thời làm người đọc không giữ khoá (`status`, `dkmt-router doctor`) đọc phải tệp rỗng giữa chừng.
  2. **Thiếu tạo thư mục cha trước `FileLock::acquire`:** `FileLock::acquire` (`osutil.rs:27-56`) mở `<path>.lock` trực tiếp mà không gọi `create_dir_all(parent)`. Trên máy mới chưa có `~/.dkmt` (hoặc thư mục cha của `--state-path`), lệnh `start` đầu tiên gọi `update_host_state` sẽ chết ngay tại bước lấy khoá với `NotFound`. Ngược lại, các lệnh không được tạo tệp mới (`stop`, `refresh-token`, `supervise` devtunnel) không được tạo thư mục cha hay tệp `.lock` rác khi thư mục cha chưa tồn tại.
  3. **Tranh chấp đọc không giữ khoá với `ReplaceFileW` trên Windows và symlink gãy:** Trên Windows, `atomic_write_private` dùng `ReplaceFileW` (`osutil.rs:116-156`). Các điểm đọc sơ bộ không giữ khoá (`start` kiểm tệp đầu lệnh, `stop`, `refresh-token`, `supervise_tunnel`, `rotate_token`) nếu chạy trùng lúc tiến trình khác thay tệp có thể gặp lỗi tạm `ERROR_SHARING_VIOLATION` / `ERROR_ACCESS_DENIED`, và §2.2 sẽ coi đó là tệp hỏng rồi báo lỗi cứng. Ngoài ra, một symlink gãy trỏ tới tệp đích làm `fs::read_to_string` trả `ErrorKind::NotFound`: nếu chỉ dựa vào `NotFound` sẽ nhầm là `chưa có tệp` thay vì lỗi tệp không đọc được.
  4. **Rò rỉ bí mật qua `serde_json::Error`:** Mục `:62` đòi *"Thông báo lỗi không chứa token, `localSecret` hay địa chỉ tunnel"*, nhưng đặc tả không cấm định dạng nguyên chuỗi lỗi của `serde_json::Error`. Khi JSON hỏng kiểu dữ liệu (ví dụ `localSecret` hoặc `connectToken` nằm sai chỗ kiểu số), `serde_json::Error::to_string()` trích nguyên văn giá trị chuỗi gây lỗi (`invalid type: string "<giá trị bí mật>", expected ...`), vi phạm trực tiếp `:62`.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:34-37,41,62`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:91-107`; `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs:26-57,68-160`.
- **Đề xuất sửa:**
  - Nêu rõ trong §2.1: bỏ hoàn toàn bước `fs::write(path, b"")` trên `path`; ghi nội dung JSON vào tệp tạm, đặt ACL riêng tư trên tệp tạm (hoặc chỉ đặt trên tệp mới tạo trước khi đổi tên), rồi mới đổi tên nguyên tử sang `path` để `path` không bao giờ tồn tại ở trạng thái 0 byte.
  - Quy định rõ: chỉ nhánh được phép tạo tệp mới (`create_if_missing = true`) mới gọi `create_dir_all(parent)` trước `FileLock::acquire`; nhánh `create_if_missing = false` nếu thư mục cha không tồn tại thì trả `chưa có tệp` ngay, không tạo thư mục hay tệp khoá.
  - Mọi phép đọc thuộc đường ghi và tiến trình nền phải đi qua `FileLock` (hoặc đọc có thử lại ngắn khi gặp `PermissionDenied`/sharing violation trên Windows); kiểm `symlink_metadata` khi `read` trả `NotFound` để không coi symlink gãy là `chưa có tệp`.
  - Quy định rõ ở §2.2: lỗi phân tích JSON trả thông báo cố định kèm đường dẫn tệp (và tối đa dòng/cột `line()/column()`), tuyệt đối không chèn `serde_json::Error::to_string()` hay nội dung tệp.

### F04 · P2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:35-36,133` (§2.1 về hạn 5 giây `whoami`/`icacls`, hạn chờ khoá 10 giây, ngưỡng khoá bỏ quên 15 giây; §11 về ASUS).
- **Cơ chế hỏng cụ thể:**
  1. **Mô tả sai mã nền về hạn 5 giây:** §2.1 (`:35`) viết *"trừ hai lệnh đặt quyền tệp `whoami` và `icacls` đã có. Mỗi lệnh ấy có hạn 5 giây"*, nhưng `lock_private_acl` trên mã nền (`supervisor.rs:126-158`) dùng `Command::output()` (`132`) và `Command::status()` (`151`) **không hề có timeout** — nếu người thi công đọc câu này như mô tả hiện trạng mà không chuyển sang `run_with_timeout`, một lệnh `icacls`/`whoami` treo sẽ giữ khoá vĩnh viễn (đến khi bị cướp sau 15 giây).
  2. **Ngân sách thời gian giữ khoá vượt cả hạn chờ 10 giây lẫn ngưỡng khoá bỏ quên 15 giây:** Nếu chạy cả `whoami` (hạn 5 giây) và `icacls` (hạn 5 giây) bên trong `FileLock`, cộng thêm `run_with_timeout` chờ hút 2 ống `stdout`/`stderr` tối đa 2 giây × 2 = 4 giây cho mỗi lệnh (`osutil.rs:197-205`), cộng `ReplaceFileW` thử lại 15 × 30 ms = 450 ms (`osutil.rs:115-124`) và `sync_all`, tổng thời gian giữ khoá xấu nhất (đặc biệt trên ASUS hay chậm, nêu tại `:133`) có thể vượt **10 giây** (làm tiến trình ghi khác đang khoẻ bị timeout oan) và vượt **15 giây `LOCK_STALE_AFTER`** (`osutil.rs:17`), khiến tiến trình B cướp khoá khi A vẫn đang ghi, rồi `Drop` của A (`osutil.rs:60-64`) xoá mất tệp `.lock` của B!
  3. **Hạn chờ 10 giây < ngưỡng khoá bỏ quên 15 giây:** Khi một tiến trình chết đột ngột lúc đang giữ khoá, mọi lệnh `start`/`stop`/`refresh-token` chạy trong 5 giây đầu sau sự cố sẽ chờ đủ 10 giây (`:36`), chưa chạm 15 giây (`osutil.rs:17`) để `FileLock::acquire` thu hồi khoá bỏ quên, nên trả lỗi thất bại thay vì tự phục hồi.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:35-36,133`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:126-158`; `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs:17,26-64,115-124,197-205`.
- **Đề xuất sửa:**
  - Nêu rõ là **yêu cầu thay đổi mã**: chuyển `lock_private_acl` sang `run_with_timeout` (hoặc nêu rõ không dùng `.output()`/`.status()` trần).
  - Tách tra cứu SID người dùng (`whoami`) ra ngoài `FileLock` và lưu cache trong tiến trình (`OnceLock`), vì SID của tiến trình không đổi; chỉ chạy `icacls` khi tạo tệp mới (vì `ReplaceFileW` giữ nguyên ACL của tệp đã có, `osutil.rs:66-67,116`), giúp thời gian giữ khoá thông thường chỉ còn vài ms và trường hợp xấu nhất khi tạo mới vẫn dưới 10 giây rõ rệt.
  - Chọn dứt khoát một trong hai: tăng hạn chờ khoá lên trên ngưỡng 15 giây (ví dụ 17–18 giây để một lệnh đơn lẻ luôn tự thu hồi được khoá bỏ quên) hoặc ghi rõ trong §2.1 rằng lệnh gọi trong 5 giây đầu sau khi tiến trình giữ khoá chết sẽ timeout và yêu cầu chạy lại.

### F05 · P1 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:91,97,100,110` (§6 câu mở đầu, G3, G6 và cách chạy trên Windows DESKTOP).
- **Cơ chế hỏng cụ thể:** Thực thi đúng §6 trên máy thật DESKTOP (theo `:110`) **làm hỏng môi trường sống và có thể kích hoạt tác động E4 lên Google Drive**, đồng thời không chứng minh được G6 một cách tất định:
  1. **G3 và `prepare_state` đọc/ghi trực tiếp `~/.dkmt` thật của máy chạy test:** §6 (`:91`) cấm đổi biến môi trường (*"không đổi biến môi trường"*), nhưng `sync_token_to_local_client_config` (`supervisor.rs:562`), `push_cloud_bundle` (`supervisor.rs:595-596`) và `load_config` (`supervisor.rs:123`) đều đọc `EnvCtx::current().config_dir()` — trên DESKTOP đó là `~/.dkmt` thật. Chạy G3 trên DESKTOP nếu không có đường bơm (seam) tách rời `sync_token_to_local_client_config` và `push_cloud_bundle` sẽ sửa `~/.dkmt/dkmt-devtunnels.json` thật và **gọi `dkmt-cloud-creds.py push` đẩy trạng thái giả lên Google Drive thật** nếu `dkmt-cloud-sync.json` đang bật (`enabled: true`) — tác động E4 ngoài ý muốn! Thêm nữa, bài test nền `cloud_push_runs_only_when_enabled` (`supervisor.rs:1206-1228`) đang gọi `env::set_var("DKMT_CONFIG_DIR", ...)` song song với các ca khác trong cùng tiến trình test: bất kỳ ca mới nào gọi `load_config()` hoặc `EnvCtx::current()` đều sẽ race không tất định với bài test nền này.
  2. **Đột biến của G6 kích hoạt `devtunnel create` thật trên đám mây Microsoft và chạy tiến trình nền thật trên DESKTOP:** G6 (`:100`) gọi `start`, `stop`, `refresh-token` với đột biến *"Coi đọc lỗi như chưa có tệp"*. Khi đột biến được lắp vào và chạy trên DESKTOP (nơi `~/.local/bin/devtunnel.exe` có thật và đã đăng nhập), `cmd_start` / `cmd_refresh_token` sẽ gọi **`devtunnel create` thật**, tạo tunnel rác trên tài khoản Microsoft và spawn một tiến trình `dkmt-hostd supervise` thật trên cổng mặc định. Ngược lại, trên máy Linux không cài `devtunnel`, ngay cả khi đột biến bỏ chốt đọc lỗi, `cmd_start` vẫn trả `Err("devtunnel executable not found")` — nên nếu ca G6 chỉ kiểm `is_err()` mà không kiểm nội dung lỗi + bộ đếm/hook cấm gọi `devtunnel`, đột biến trên Linux vẫn giữ ca **XANH** giả!
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:91,97,100,110`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:122-124,561-618,832-907,947-990,1202-1229`.
- **Đề xuất sửa:**
  - Nêu bất biến cô lập bắt buộc ở đầu §6: toàn bộ ca mới không đọc/ghi `~/.dkmt`, `~/.gemini`, không gọi `devtunnel` thật, không spawn tiến trình cầu nối thật và không gọi `dkmt-cloud-creds.py` thật; không phụ thuộc `EnvCtx::current()` khi chạy song song với `cloud_push_runs_only_when_enabled`.
  - Định rõ các đường bơm (dependency injection / hàm nội bộ dùng chung với đường thật) cho: `AppConfig`, hàm đồng bộ client config & cloud push (cho G3), và hook chạy `devtunnel`/spawn tiến trình (cho G6 — trong G6 hook phải `panic!` hoặc tăng bộ đếm để chứng minh tuyệt đối không đi tới `devtunnel`, đồng thời kiểm thông báo lỗi chứa đúng đường dẫn tệp trạng thái).

### F06 · P1 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:91-108` (§6 bảng G1–G10 và ghi chú L6).
- **Cơ chế hỏng cụ thể:** Nhiều tiêu chí trong G1–G10 có đột biến giữ ca xanh dù đã bỏ chốt, có ca tự bẫy timeout, và nhiều hành vi bắt buộc của §2 chưa có ca kiểm:
  1. **G9 có bẫy thời gian khiến đột biến *"Bỏ thử lại"* vẫn XANH:** G9 (`:103`) giữ khoá để bước tunnel ghi lỗi lần đầu rồi nhả khoá. Nhưng nếu bước tunnel dùng hạn chờ khoá cứng 10 giây của §2.1 (`:36`) mà ca test nhả khoá trước 10 giây, chính lần ghi đầu tiên tự chờ rồi thành công luôn — vòng thử lại chưa bao giờ chạy, nên đột biến *"Bỏ thử lại"* vẫn **XANH**! G9 chưa tham số hoá hạn chờ khoá và chu kỳ thử lại (cũng như trừu tượng kiểm tra tiến trình con còn sống), và chưa đòi xác nhận lần ghi #1 thực sự thất bại (hoặc xuất cảnh báo stderr) trước khi nhả khoá.
  2. **G1 và G8 bị đột biến thay `FileLock` bằng `Mutex` nội tiến trình lọt qua:** Cả G1 (`:95`) lẫn G8 (`:102`) chỉ mô tả đa luồng trong cùng tiến trình. Nếu người thi công bỏ `FileLock` và dùng `static Mutex` trong tiến trình (làm hỏng hoàn toàn loại trừ giữa hai tiến trình `start` và `supervise`), G1 vẫn XANH, và G8 cũng XANH trừ khi G8 bắt buộc giữ trực tiếp tệp `<path>.lock` trên đĩa bằng `FileLock::acquire`.
  3. **G3 và G4 không phủ hết các nơi ghi và các vế điều kiện trong bảng §2.3:**
     - G3 (`:97`) chỉ kiểm bước token của `rotate_token`, không kiểm `cmd_refresh_token` (kể cả `--force-refresh`) và `cmd_start`/`ensure_tunnel`, không kiểm trường hợp `jwt_exp == None`, không kiểm nhánh `!direct`, không kiểm đường dùng bản trả về của `update_host_state` cho bước đồng bộ client config (`:59`).
     - G4 (`:98`) và G2 (`:96`) đều để lọt đột biến bỏ điều kiện *"trên đĩa còn trống"*, bỏ kiểm `tunnelId` khớp, hoặc bỏ kiểm `!direct` / `port` khớp ở hàng 5–6 (`:51-52`).
  4. **G5 và G7 dễ bị làm xanh giả bằng hàm đóng cục bộ trong test:** G5 (`:99`) và G7 (`:101`) không buộc ca phải gọi đúng hàm sản xuất được `cmd_start`, `cmd_stop`, `run_supervise_daemon` dùng; G7 cũng bỏ sót kiểm cảnh báo stderr khi tạo phải tunnel thừa ở hàng 2 (`:48`).
  5. **Hành vi §2 chưa có tiêu chí nào trong §6:**
     - `run_supervise_daemon` gặp tệp hỏng (nhất là chế độ `direct` được phép tạo tệp mới khi thiếu nhưng phải báo lỗi khi hỏng, `:41`).
     - Nhóm không được tạo tệp mới (`stop`, `supervise` devtunnel, `supervise_tunnel`, `rotate_token`) khi tệp chưa tồn tại: phải chứng minh không tạo tệp mới hay thư mục (`:41`).
     - Lỗi đọc ở `supervise_tunnel` (`:57`: không mở tunnel mới) và lỗi đọc/ghi ở `rotate_token`.
     - Che bí mật trong thông báo lỗi (`:62`, gồm cả JSON có chuỗi bí mật đặt sai kiểu để bắt lỗi rò rỉ từ `serde_json::Error`).
     - Hạn 5 giây trên `whoami`/`icacls` (`:35`) chưa có phép đo tĩnh hay kiểm thử nào.
  6. **G10 chưa đủ chặt theo L6 (`soan-spec/SKILL.md:52-75`):**
     - Không nêu lệnh cụ thể để loại trừ `mod tests` (chạy `rg -c 'save_host_state\('` trực tiếp lên `supervisor.rs` sẽ đếm cả các dòng trong `mod tests`).
     - Chỉ đếm `save_host_state(` nên một đột biến gọi thẳng `atomic_write_private(` (đã được import sẵn tại `supervisor.rs:13`) hoặc `fs::write(` vẫn giữ G10 **XANH**!
     - `rg -c` chỉ trả con số `2`, không chứng minh 2 dòng đó đúng là định nghĩa và lời gọi trong `update_host_state` (1 định nghĩa + 1 comment cũng ra 2); cần lệnh in số dòng/ngữ cảnh (`rg -n`) hoặc kiểm cụ thể.
     - Thiếu phép quét tĩnh tương tự trên `read_host_state(` (ngoài `mod tests`) để bảo đảm không còn nơi ghi nào dùng hàm đọc `Option` nuốt lỗi tệp hỏng.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:35,41,47-62,91-108`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:13,86-107`; `.claude/skills/soan-spec/SKILL.md:52-75`.
- **Đề xuất sửa:**
  - G8: buộc giữ khoá bằng `FileLock::acquire(&state_path, ...)` bên ngoài `update_host_state` để đột biến dùng `Mutex` nội tiến trình bị đỏ tất định.
  - G9: tham số hoá hạn chờ khoá và khoảng thử lại (ví dụ 50 ms) ở hàm một bước, đồng bộ bằng channel/barrier chứng minh lần ghi #1 đã trả lỗi trước khi nhả khoá, rồi xác nhận lần thử lại ghi thành công `tunnelPid` khi tiến trình con giả vẫn đang chạy.
  - Mở rộng G2–G7 và/hoặc thêm tiêu chí để phủ đủ: hàm sản xuất thật cho G5/G7; cảnh báo tunnel thừa (hàng 2); `--force-refresh`, `jwt_exp == None`, `!direct`, đồng bộ từ bản trả về (G3); `url` không ghi đè khi không trống / sai `tunnelId` / đổi sang `direct` (G4/G2); `run_supervise_daemon` tệp hỏng + nhóm không tạo tệp mới + ẩn bí mật trong lỗi (`:62`) + lỗi đọc/ghi của `supervise_tunnel`/`rotate_token`; kiểm tĩnh `lock_private_acl` dùng `run_with_timeout` thay vì `.output()`/`.status()`.
  - Siết G10: nêu rõ lệnh tách phần trước `#[cfg(test)]`, kiểm bằng `rg -n` (không chỉ `-c`) cho cả `save_host_state(`, `atomic_write_private(`, `fs::write(` (0 lần trên tệp trạng thái ngoài đường ghi chuẩn), và `read_host_state(` (chỉ còn đường chỉ đọc `status`/`export-client-entry`).

### F07 · P3 · `tuan-thu-trinh-bay-dac-ta`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:16,69,105,134` (§1, §3, G11, §11).
- **Cơ chế hỏng cụ thể:** Các điểm trình bày/hồ sơ chưa thật tròn theo `soan-spec`:
  1. §11 (`:134`) liệt kê đủ 6 tệp cổng của `PROTOCOL_DA_PHIEN.md` §20 kèm thời điểm đo, nhưng chưa ghi nguyên văn câu lệnh tìm kiếm đã chạy như `soan-spec/SKILL.md:71-75` L6(e) yêu cầu (*"Ghi lệnh và kết quả cho TỪNG vị trí cổng"*).
  2. §3 (`:69`) ước lượng 220–280 dòng chưa dẫn đối chiếu `git diff --numstat` gần nhất (`soan-spec/SKILL.md:99`); sau khi bổ sung sửa lỗi và ca kiểm cho `F01`–`F06`, cần ước lượng lại cẩn thận để biết có sát hay vượt trần 450 dòng của `ADR-0053` không.
  3. §1 (`:16`) dẫn *"finding S01 của review đặc tả #1867 lượt 1"* mà chưa ghi rõ đường dẫn tệp biên nhận (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`, `soan-spec/SKILL.md:135`).
  4. G11 (`:105`) mô tả hướng dẫn xử lý tệp hỏng (*"xoá rồi ghép đôi lại"*): nên nhắc người vận hành dừng tiến trình cầu nối/tunnel cũ (nếu còn chạy) trước khi xoá tệp, tránh để cầu nối cũ chiếm cổng `18765` hoặc tunnel cũ chạy mồ côi.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:16,69,105,134`; `.claude/skills/soan-spec/SKILL.md:71-75,99,135`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`.
- **Đề xuất sửa:** Ghi nguyên văn lệnh đo 6 vị trí cổng vào §11; cập nhật lại ước lượng dòng §3 kèm `git diff --numstat` tham chiếu sau khi sửa `F01`–`F06`; bổ sung đường dẫn tệp biên nhận vào §1; bổ sung lưu ý tắt tiến trình cũ trước khi xoá tệp hỏng ở G11.

---

## Đã kiểm và sạch

- **Dòng khai trần đầu tệp (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:1-3`):** Đủ ba dòng `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`, đúng cú pháp `soan-spec/SKILL.md:107-122`, không khai trùng `ADR-0052`.
- **`review_class: sensitive` (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:9`):** Khớp logic fail-closed của `_tinh_lop_tu_write_set` trong `ops/lease_publish.py:55-64,383-408` (các đường dẫn ngoài `_BANG_LOP` mặc định là `sensitive`), có kèm thời điểm đo (L5).
- **`windows: required` (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:10`):** Đúng quy định của `ADR-0060` mục M3 bước 2 (`docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53`) cho mã chạy trên Windows.
- **`write_set` (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:66-67`) và ánh xạ `muc_tieu` (`:84-87`):** Đủ phạm vi kỹ thuật cho cả các sửa đổi của `F01`–`F06` (không cần mở rộng sang `osutil.rs`, `main.rs` hay `Cargo.toml`; lưu ý chỉ cần kiểm tra lại tổng số dòng sau sửa theo `ADR-0053`). Cả 4 mục tiêu ở §5 đều chiếu rõ về đúng 1 tệp trong `write_set` (đạt L2).
- **`luat_dung` (`:116-120`), `pham_vi_e` (`:122-124`), `nang_tran` (`:112-114`):** Đúng `soan-spec` L7, `ADR-0067` và `ADR-0069` Q2–Q4 — không đặt ngân sách mềm, không tự thêm điểm hỏi chủ kho ngoài danh sách đóng, ghi rõ chạm E4 và không chạm E5, ghi đúng đường ra thu hẹp/tách trên các trục `ADR-0069` và E2 kèm dữ kiện cho trần kích thước `ADR-0053`.
- **`hinh_dang_ke_thua` (`:126-128`):** Hợp lệ theo `soan-spec` L4 và `ADR-0069` Q3 (lớp `dong-bo-tep-trang-thai-va-thu-tu-tat` mới xuất hiện 1 lần ở `#1867 r1`, chưa đến ngưỡng ≥2 lần để kế thừa số đếm, nhưng vẫn được nhắc rõ để soi).
- **Chủ đích bỏ trường lạ (`:60`):** Rõ ràng và nhất quán với định hướng không giữ dữ liệu nửa cũ nửa mới trong `#1867 r2`.
- **Các dữ kiện mã nền khớp thực tế:** Đúng 9 khớp `save_host_state(` trong `supervisor.rs`; đúng 17 `#[test]` nền trong crate `dkmt-hostd` (`appconfig.rs` 2, `basics.rs` 3, `bridge.rs` 0, `gzip.rs` 3, `http_server.rs` 1, `netroute.rs` 5, `osutil.rs` 1, `sha256.rs` 1, `supervisor.rs` 1); `.github/workflows/ci.yml` và `.github/workflows/ops-publish-lease.yml` đều có 0 dòng khớp `cargo|dkmt`; các tệp đọc được trong `dkmt-router` và `dkmt-cloud-creds.py` chỉ đọc `dkmt-host-state.json`.
- **G12 (`:106,110`):** Yêu cầu chạy đủ 17 ca cũ + mọi ca mới trên Linux và Windows thật kèm dựng phát hành không cảnh báo mới là khả thi và hợp lệ.

---

## Không đo được

1. **SHA-256 của đặc tả và trạng thái Git:** Do ràng buộc chỉ đọc không chạy lệnh terminal, reviewer không tự tính `sha256sum` của `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md`, không xác minh `HEAD == 4fc52a33d7709212f9c194eabe5fdaa9b187c746`, không kiểm quan hệ tổ tiên của `bbe8290`/`0536f52`, và không chạy 3 phép kiểm OID land `first-parent origin/master` cho `ADR-0055` và `ADR-0053`.
2. **Liệt kê toàn cây thư mục `.agents/skills/dieu-khien-may-tinh/`:** Không có công cụ chạy shell nên chỉ đối chiếu trực tiếp toàn bộ các tệp Rust, PowerShell, Python, Node và tài liệu đã biết đường dẫn; không thể khẳng định tuyệt đối không tồn tại tệp lạ ngoài danh sách đã đọc.
3. **Đếm đầy đủ `cargo|dkmt` trên 4 tệp cổng Python trong §11:** Đã đọc trọn `.github/workflows/ci.yml` và `.github/workflows/ops-publish-lease.yml` (xác nhận 0 khớp) và phần đầu `ops/lease_publish.py` (dòng 1–480); chưa đọc phần còn lại của `ops/lease_publish.py` và 3 tệp `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py` để xác minh độc lập con số 0 ở §11.
4. **Chạy thử `cargo test`, dựng chéo Windows và số đo thực địa:** Không chạy biên dịch/test trong phiên này; các số đo thực địa trong đặc tả (`29 ms`, `26 ms`, 17/17 trên DESKTOP `756e0da3…`, trạng thái PR `#1863`, Issue `#1871` và trích dẫn trả lời của chủ kho) được ghi nhận theo nguyên văn đặc tả, chưa kiểm chứng độc lập.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "aa56721e194a0009b074c46dce25d4924cf73353e85d64256e388c4165432d7b",
  "luc": "2026-12-24T03:14:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "muc": "P1"
    },
    {
      "id": "F02",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "muc": "P1"
    },
    {
      "id": "F03",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "muc": "P1"
    },
    {
      "id": "F04",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "muc": "P2"
    },
    {
      "id": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P1"
    },
    {
      "id": "F06",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P1"
    },
    {
      "id": "F07",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [
        "F01",
        "F02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "finding_ids": [
        "F03",
        "F04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": [
        "F05",
        "F06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": [
        "F07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

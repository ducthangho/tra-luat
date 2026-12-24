Dưới đây là báo cáo review độc lập lượt 3 (phần **DESIGN**) cho đặc tả **`dkmt-may-tat` r3** (Issue #1895, `spec3.md` sha256 `74ca5d5a0490462f1fe9a9d4bc4a700c9caab5e6f85e518fa270784e80bf3fc4`) trên nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`, áp dụng `ADR-0060` và `ADR-0068`. Phiên review chỉ đọc: không sửa tệp nào trong kho, không chạy agent, không liên lạc máy khác.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F3** (`router-parity-and-transport-boundary-gaps`, P2 ở r2) — **ĐÃ VÁ THẬT**
  - Biểu hiện 1 (thiếu `mcp_stdio.rs` cho `DKMT_CALL_TIMEOUT_MS` của `D4`): `spec3.md` đổi `D4` thành *"Hạn đọc router đang áp cho chính lệnh ấy (đã tính `timeout_ms`) mà nhỏ hơn 5 s thì dùng số nhỏ hơn"*. Đã đối chiếu cả ba router: Rust `call_primary` / `call_nearest` (`router.rs:885,935`) đều nhận sẵn `read = secs(effective_timeout(base_sec, raw_args))` từ `mcp_stdio.rs:288` và `main.rs:277` nên không cần sửa `mcp_stdio.rs`; `dc-router.py:2421,2429` truyền sẵn `effective_timeout`; `dc-mcp-server.mjs:2407-2410` tính sẵn `effectiveTimeoutMs`. Không còn mâu thuẫn giữa `D4` và `write_set`.
  - Biểu hiện 2 (`relay_refused_token` chỉ kiểm header, lệch **Có tên**): `D8` ghi rõ *"401 của relay ở lần hỏi là mã 401 **không có tên** theo định nghĩa trên, tức xét cả header lẫn thân; các hàm nhận biết hiện có chỉ xét header"* (khớp `router.rs:233`, `dc-router.py:2052-2054`, `dc-mcp-server.mjs:2442`), và `A9b` bổ sung vế phản chứng *"Đổi `/health` thành 401 chỉ có `pc` đúng trong thân, không có header: host nhận đúng một `POST`"* kèm đột biến *"chỉ xét header khi nhận biết 401 của relay"*.

- **N1** (`force-fresh-closes-socket-breaks-a14-budget`, P2 ở r2) — **ĐÃ VÁ THẬT**
  - `D4` bỏ câu *"luôn mở kết nối mới"* gây `Connection: close`, thay bằng: *"Lần hỏi không lấy kết nối cũ trong bộ giữ kết nối, nên không có lượt gửi lại do kết nối cũ hỏng. Kết nối vừa mở vẫn **được giữ lại** (`keep-alive`) để lệnh ngay sau đó dùng tiếp ở Rust và Node; không dùng nguyên cờ `force_fresh`/`forceFresh` hiện có vì cờ ấy gửi `Connection: close`. Python không giữ kết nối nên mở hai kết nối, chấp nhận."*
  - `M1` và `M4` đã ghi rõ phạm vi (`http_pool.rs`, `dc-mcp-server.mjs`), và `A6` siết thêm khẳng định *"cả ba trên **một** kết nối (host giả nói HTTP/1.1 và đếm kết nối)"* kèm đột biến *"đóng kết nối sau lần hỏi"*.
  - Đã kiểm trên `http_pool.rs:514-561,685,727`: tách `skip_pool` khỏi `Connection: close` cho phép `GET /health` mở kết nối mới (`reused = false`, không stale-retry) rồi gọi `put_idle`, để `POST /mcp` kế tiếp tái dùng đúng kết nối đó. Ở Node (`dc-mcp-server.mjs:1265-1295,1380,1572-1588`), làm được trọn trong `dc-mcp-server.mjs` (đã có trong `write_set`). *(Về hành vi gộp timeout của Node xem phát hiện P3 `DA2`.)*

- **N2** (`daemon-timeout-budget-wording-and-source-drift`, P3 ở r2) — **VÁ HỜ**
  - Ba biểu hiện đã vá thật: (1) `D9` yêu cầu sửa chú thích sai `15 s` ở `daemon.rs:71` theo hằng số `10 s` ở `cloud.rs:19`; (2) `D9` đã đưa *"tìm chủ cổng loopback"* (`PORT_OWNER_LIMIT = 0.75 s`, `config.rs:190`) vào tổng; (3) `A16` đã sửa câu chữ lặp (*"lớn hơn tổng hạn các bước kê ở D9"*).
  - Biểu hiện **chưa vá** (đã nêu ở `v2.md` mục `N2`): nhánh proxy cooldown ở `http_pool.rs:826-841` có thể thử cả `direct` lẫn `proxy` trong một lần `open_route` (tốn tới `2 × connect_timeout`), và `D9` còn âm thầm bỏ mục *"dead proxy"* vốn có ở `daemon.rs:71`. Ngoài ra, khi kiểm lại `http_pool.rs:495-507,584,1025`, `reused_socket = true, got_response = false` vẫn bật stale-retry sau `devtunnel_timeout` cho công cụ chỉ đọc trên cả loopback lẫn `fallbackMcpUrl`. Giữ mở dưới mã `N2` (nâng lên **P2** — xem chi tiết ở mục phát hiện). *(Việc `cloud.rs` và `config.rs` thiếu trong `write_set` để đọc hai hằng số private tách riêng thành `DA1`.)*

- **N3** (`freshness-race-clock-granularity`, P3 ở r2) — **ĐÃ VÁ THẬT**
  - `D2` đổi sang bộ đếm đơn điệu theo khóa: *"Mỗi lần xóa dấu (D6) tăng một bộ đếm của khóa ấy; yêu cầu nhớ số đếm lúc bắt đầu, và câu trả lời chỉ được ghi dấu khi số đếm chưa đổi. Không so thứ tự bằng đồng hồ."*
  - `A7` kiểm đúng trường hợp mọi mốc giờ bằng nhau kèm đột biến *"thay bộ đếm bằng so đồng hồ"*. Không tạo mâu thuẫn mới với `A15`. *(Lưu ý khi triển khai: không được xoá hẳn phần tử giữ bộ đếm khỏi bảng khi hết hạn/xoá dấu, kẻo bộ đếm về 0 khi còn yêu cầu chậm đang chạy.)*

- **N4** (`spec-list-omits-a9b-a9c`, P3 ở r2) — **ĐÃ VÁ THẬT**
  - Câu mở đầu mục 8 (`spec3.md:136`) đã sửa thành *"A1–A13 (gồm A9b, A9c), A15 và A16 chạy trên Linux và Windows trong workflow `dkmt (bin và test)`, trừ chỗ ghi khác; A14 đo tay."*

**Kiểm mâu thuẫn mới từ thay đổi r3:** không phát hiện mâu thuẫn trực tiếp giữa các quyết định `D1–D9` với nhau. Tuy nhiên, câu chữ mới ở `D9` (*"Số giây lấy từ các hằng số trong mã"*) và `A16` (*"tính từ hằng số trong mã"*) va chạm trực tiếp với `write_set` hiện hành — ghi ở `DA1` bên dưới.

---

## Các phát hiện (Findings)

### DA1 — `write-set-missing-constant-visibility` — **P2**

- **Câu chữ trong đặc tả:**
  - `spec3.md` `D9`: *"Số giây lấy từ các hằng số trong mã, và sửa chú thích đang ghi sai hạn tải gói (15 s, hằng số là 10 s)."*
  - `spec3.md` `A16`: *"`reply_timeout()` lớn hơn tổng hạn các bước kê ở D9, tính từ hằng số trong mã"*
  - `spec3.md` mục 4 (`write_set`): liệt kê `daemon.rs`, `http_pool.rs`, `router.rs`; **không** có `cloud.rs` và `config.rs`.
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/main.rs:7-8,13`: `cloud`, `config`, `daemon` là các module anh em riêng biệt.
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/cloud.rs:19`: `const TOTAL_TIMEOUT: Duration = Duration::from_secs(10);` (module-private).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs:190`: `const PORT_OWNER_LIMIT: Duration = Duration::from_millis(750);` (module-private).
  - Chỉ `TOKEN_CMD_TIMEOUT` (`.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs:36`) là `pub const`. (`MAX_IDLE_AGE` ở `http_pool.rs:20` cũng private nhưng `http_pool.rs` đã có trong `write_set`.)
- **Hệ quả:** Executor làm đúng chữ `D9`/`A16` buộc phải đổi `const` thành `pub(crate) const` trong `cloud.rs` và `config.rs` (ngoài `write_set`, vi phạm `soan-spec` L2 và điều kiện dừng ở `AGENTS.md` §6), hoặc phải tự chép số cứng `10.0` và `0.75` vào `daemon.rs` (làm sai cam kết *"tính từ hằng số trong mã"*).
- **Đề xuất sửa:** Chọn một trong hai:
  1. *(Khuyến nghị nếu muốn dùng chung hằng số thật)* Thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/cloud.rs` và `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs` vào `write_set` (chỉ đổi `const` → `pub(crate) const` cho `TOTAL_TIMEOUT` và `PORT_OWNER_LIMIT`), nâng `tran_moi` ở mục 5 lên `14 tệp / 450 dòng thêm`.
  2. *(Giữ nguyên 12 tệp)* Đổi `D9` và `A16` thành ghi rõ: `daemon.rs` nhập `config::TOKEN_CMD_TIMEOUT`, và sao chép cục bộ hai giá trị `10 s` (`cloud.rs:19`) và `0,75 s` (`config.rs:190`) kèm chú thích trỏ tệp:dòng vì hai tệp ấy nằm ngoài `write_set`.

---

### N2 — `daemon-timeout-budget-wording-and-source-drift` — **P2** *(còn mở từ r2, `VÁ HỜ`)*

- **Câu chữ trong đặc tả:**
  - `spec3.md` `D9`: *"`reply_timeout()` của daemon phải lớn hơn tổng hạn của các bước sau cho một lệnh `call`, với "một lượt" là hạn kết nối cộng hạn đọc của lệnh: tìm chủ cổng loopback và một lượt loopback; hai lần hỏi (mỗi lần theo D4); một lượt gửi và tối đa hai lượt gửi lại (kết nối cũ hỏng, rồi 401); một lượt `fallbackMcpUrl`; hai lần lấy token (lệnh CLI rồi gói đám mây). Lần gửi lại không nén chỉ đến ngay sau một câu trả lời từ chối nên nằm trong phần dư 15 s sẵn có. Số giây lấy từ các hằng số trong mã, và sửa chú thích đang ghi sai hạn tải gói (15 s, hằng số là 10 s)."*
- **Bằng chứng:**
  1. **Proxy cooldown nhân đôi hạn kết nối trong một lần mở kết nối (đã nêu ở `v2.md`):** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:826-841` — khi `in_cooldown(p)` đúng (chế độ `auto`), `open_route` thử `direct` hết `connect_timeout` rồi vẫn thử `proxied` thêm tối đa `connect_timeout` (`2 × connect_timeout`). Ngoài cooldown (`http_pool.rs:843-857`), `proxied` tốn tối đa `p.connect_timeout` (mặc định `800 ms`, cấu hình được qua `config.json`) rồi `direct` lại nhận trọn `connect_timeout`. Trong khi đó `D9` định nghĩa *"một lượt"* chỉ có `1 × connect` và đã bỏ mục *"dead proxy"* của `daemon.rs:71`. Với cặp `(5, 30)` của `A16` (`connect = 30 s`), riêng một lần mở kết nối ở trạng thái cooldown đã vượt phần dư `15 s` sẵn có.
  2. **Stale-retry sau `devtunnel_timeout` cho công cụ chỉ đọc trên loopback và `fallbackMcpUrl`:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:495-507,584,1025` — khi socket cũ trong pool treo im lặng đến hết `read_timeout`, `map_io_err` gắn `reused_socket: true, got_response: false`, nên `HttpPool::request` tự gửi lại trên socket mới khi `allow_stale_retry = true` (mọi công cụ chỉ đọc). Do đó cả loopback lẫn `fallbackMcpUrl` có thể tốn gần `2 × one` thay vì `1 × one`.
  3. **Sửa `REFRESH_AND_PROXY` toàn cục ảnh hưởng `list_devices` / `benchmark`:** `daemon.rs:73,83,85` dùng chung hằng `REFRESH_AND_PROXY = 45.0` cho cả `call`, `benchmark` và `list_devices`; nếu hạ thẳng xuống `36.0` theo `D9` thì `list_devices` và `benchmark` mất 9 s dự phòng proxy chết.
  4. **Độ trễ `persist_refreshed_token` (phụ):** `config.rs:755` giữ `FileLock::acquire(p, 3 s)` mỗi lần lưu token (tối đa `6 s` cho 2 lần, còn lọt trong `MARGIN = 15 s` nếu không có mục 1/2).
- **Hệ quả:** Làm đúng công thức `D9` (`sum + 15 s`), ở cặp `(5, 30)` khi `auto` proxy đang cooldown (hoặc với công cụ chỉ đọc treo socket cũ), `reply_timeout()` vẫn nhỏ hơn thời gian daemon có thể chạy. Với lệnh có tác dụng phụ, `main.rs:300-303` (`lost_in_daemon`) sẽ biến trường hợp mất phản hồi daemon thành **mã 4 (`OUTCOME_UNKNOWN`)** giả.
- **Đề xuất sửa:** Cập nhật `D9` và `A16` để: (a) tính trường hợp `open_route` thử cả proxy lẫn direct (tối thiểu nêu rõ giả định: tính thêm `connect` cho `in_cooldown` ở chế độ `auto`, hoặc giới hạn rõ `open_route` không vượt `connect_timeout`), (b) tính đủ stale-retry cho loopback/`fallbackMcpUrl` (hoặc ghi rõ giới hạn cho công cụ chỉ đọc), và (c) nói rõ chỉ đổi công thức nhánh `"call"` hoặc giữ phần dự phòng proxy chết cho `list_devices`/`benchmark`.

---

### DA2 — `node-probe-timer-not-split-by-phase` — **P3**

- **Câu chữ trong đặc tả:**
  - `spec3.md` `D4`: *"Hạn của một lần hỏi: mở kết nối theo hạn kết nối hiện có, **rồi** chờ trả lời tối đa 5 s. Hai phần cộng nhau ở cả ba router; Node đang gộp hai hạn nên phải truyền tổng. Hạn đọc router đang áp cho chính lệnh ấy (đã tính `timeout_ms`) mà nhỏ hơn 5 s thì dùng số nhỏ hơn."*
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1335-1339,1511-1515,1525-1540`: `deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare;` và `totalTimer` được đặt một lần từ đầu, **không** đặt lại khi `connect` / `secureConnect` hoàn tất.
  - Khác với Rust (`http_pool.rs:536`) và Python (`dc-router.py:1609`) đều đặt lại `deadline = now + read_timeout` sau khi mở kết nối xong.
- **Hệ quả:** Khi host/relay chấp nhận TCP tức thì (vài ms) rồi im lặng, truyền tổng `connectTimeoutMs + healthReadMs` khiến Node chờ **`9 s`** thay vì `5 s` (với `CONNECT_TIMEOUT_MS = 4000` mặc định — vẫn đạt `< 12 s` của `A1`), chờ **`5 s`** thay vì `1 s` khi `DKMT_CALL_TIMEOUT_MS = 1000`, và vượt `12 s` nếu người dùng đặt `DKMT_CONNECT_TIMEOUT_MS = 10000`.
- **Đề xuất sửa:** Ghi rõ trong `D4` rằng với cách *"truyền tổng"* trên Node, tổng hạn (kết nối + đọc) là `connect + min(5 s, read)` chứ không ép pha đọc dừng ở 5 s sau khi TCP mở sớm (hoặc nếu muốn đúng nghĩa từng pha trên Node thì đặt lại `totalTimer` khi `connect`/`secureConnect` xong).

---

### DA3 — `a10-counts-raw-health-instead-of-authenticated` — **P3**

- **Câu chữ trong đặc tả:**
  - `spec3.md` `A10`: *"Gọi chính máy này qua loopback: mã 0, 0 `GET /health` và một `POST` ở cổng loopback"*
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/common/netroute.rs:475` và `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:435`: bước `port_owner` / `_port_owner` luôn gửi **một** `GET /health` không kèm header xác thực trước khi dùng loopback.
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:110-115,303`: `Host.seen` ghi nhận cả yêu cầu không xác thực này, còn `Host.asked` chỉ đếm yêu cầu mang `x-dkmt-secret`, `x-tunnel-authorization` hoặc `authorization`.
- **Hệ quả:** Nếu viết `A10` bằng cách đếm `here.seen`, ca kiểm sẽ đỏ giả trên mã đúng (1 `GET /health` của `port_owner`).
- **Đề xuất sửa:** Đổi `A10` thành: *"mã 0, 0 `GET /health` **có xác thực** (`asked`) và một `POST` ở cổng loopback"*.

---

## Bảng lớp (Class table)

| `class_slug` | Mức cao nhất còn mở | Finding IDs / biểu hiện | Trạng thái | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `freshness-cache-missing-identity-and-race-contract` | — | F1 (5 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Ghi dấu sau `check_identity`/`askHost`, không gắn `put_idle`, khóa `(base_url, pc)`, chặn phản hồi cũ, xóa dấu khi lỗi relay | Đã kiểm `D2`, `D6`, `M1`, `A7`, `A8`, `A15` |
| `daemon-reply-timeout-out-of-sync` | — | F2 (`daemon.rs`, `tran_moi`, `reply_timeout()`) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Đưa `daemon.rs` vào `write_set`, nâng `tran_moi`, thêm `D9`/`M8`/`A16` | Đã kiểm §4, §5, §7, §8 và phép tính biên `(5, 30)` |
| `router-parity-and-transport-boundary-gaps` | — | F3 (mọi biểu hiện r1–r2) | dong | lượt 1–2 / `9e72107b` → xác nhận đóng lượt 3 | Đổi `D4` dùng hạn đọc đã tính `timeout_ms`; làm rõ `D8` dùng định nghĩa **Có tên** (header + thân); thêm ca `A9b` | Đối chiếu `D4`/`D8`/`A9b` với `mcp_stdio.rs:288`, `router.rs:233`, `dc-router.py:2052`, `dc-mcp-server.mjs:2442` |
| `acceptance-criteria-unfalsifiable-or-unrunnable` | — | F4 (7 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Tách `A14` khỏi CI, thu hẹp `A10`, thêm `A9b`/`A9c`, siết `A11`/`A13`/`A8` và ánh xạ JSON-RPC | Đã rà đủ `A1`–`A16` |
| `baseline-and-doc-precision` | — | F5 (6 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Ghi rõ lượt lạnh, đánh dấu không lưu log, sửa nhãn L7/E2, dẫn `actualPc`, nối dòng `A13`, thêm `devtunnel.md` | Đã đối chiếu §1, §3, §6, §8, §10 với `do-nen.txt` |
| `force-fresh-closes-socket-breaks-a14-budget` | — | N1 (`D4` `force_fresh`/`forceFresh` đóng socket vs `A14` ô 30 s) | dong | lượt 2 / `9e72107b` → xác nhận đóng lượt 3 | Tách `skip_pool` khỏi `Connection: close` ở Rust/Node; kiểm 1 kết nối HTTP/1.1 ở `A6` | Đã kiểm `D4`, `M1`, `M4`, `A6` với `http_pool.rs:514-561,685,727` và `dc-mcp-server.mjs:1380,1572-1588` |
| `daemon-timeout-budget-wording-and-source-drift` | P2 | N2 (còn mở: `in_cooldown` `2×connect` ở `http_pool.rs:826-841`; bỏ *"dead proxy"*; stale-timeout retry trên loopback/fallback ở `http_pool.rs:495-507,584,1025`; phạm vi nhánh `"call"` của `REFRESH_AND_PROXY`) | mo | lượt 2–3 / `9e72107b` | Tính đủ proxy cooldown/fallback và stale-retry công cụ chỉ đọc trong `D9`/`A16`, tách ngân sách nhánh `"call"` khỏi `list_devices`/`benchmark` | Đối chiếu `D9`/`A16` với `http_pool.rs:495-507,584,826-857,1025`, `daemon.rs:71-85` |
| `freshness-race-clock-granularity` | — | N3 (`D2` đồng hồ tường vs bộ đếm đơn điệu) | dong | lượt 2 / `9e72107b` → xác nhận đóng lượt 3 | Dùng bộ đếm đơn điệu theo khóa, không so bằng đồng hồ; `A7` test mốc giờ bằng nhau | Đã kiểm `D2`, `A7` |
| `spec-list-omits-a9b-a9c` | — | N4 (câu đầu mục 8 sót `A9b`, `A9c`) | dong | lượt 2 / `9e72107b` → xác nhận đóng lượt 3 | Ghi rõ `A1–A13 (gồm A9b, A9c)` | Đã kiểm `spec3.md:136` |
| `write-set-missing-constant-visibility` | P2 | DA1 (`D9`/`A16` đòi lấy hằng số `TOTAL_TIMEOUT` và `PORT_OWNER_LIMIT` nhưng `cloud.rs` và `config.rs` ngoài `write_set` và hai hằng số là private) | mo | lượt 3 / `9e72107b` | Thêm `cloud.rs` và `config.rs` vào `write_set` (nâng `tran_moi` lên 14 tệp) hoặc cho phép sao chép cục bộ kèm trỏ tệp:dòng | Đối chiếu `write_set` với `cloud.rs:19`, `config.rs:36,190`, `main.rs:7-8,13` |
| `node-probe-timer-not-split-by-phase` | P3 | DA2 (`dc-mcp-server.mjs` dùng `totalTimer` gộp từ lúc bắt đầu, không reset sau `connect`/`secureConnect`) | mo | lượt 3 / `9e72107b` | Ghi rõ tổng hạn của Node trong `D4` hoặc reset timer sau khi mở kết nối | Đối chiếu `D4` với `dc-mcp-server.mjs:1335-1339,1511-1540` |
| `a10-counts-raw-health-instead-of-authenticated` | P3 | DA3 (`A10` ghi `0 GET /health` nhưng `port_owner` luôn gửi 1 `GET /health` không xác thực) | mo | lượt 3 / `9e72107b` | Ghi rõ `0 GET /health` có xác thực (`asked`) | Đối chiếu `A10` với `netroute.rs:475`, `dc-router.py:435`, `test_dkmt.py:110-115,303` |

*(Tổng: 12 lớp — 8 đã đóng, 4 còn mở: 2 P2 [`N2`, `DA1`], 2 P3 [`DA2`, `DA3`]; 0 P0, 0 P1.)*

---

## Những gì đã kiểm và thấy đúng

- **Số liệu mục 1 và băm nền:**
  - Mọi dòng có log trong mục 1 khớp từng số với `do-nen.txt` và `treo.py` (`rust start_process` không/có daemon `rc=4 66.3s`, `read_file` `rc=20 66.3s`, `--timeout 100` `rc=4 101.1s`, `python` `rc=4 65.2s`, `node mcp` `65.1s OUTCOME_UNKNOWN`, `--force-transport devtunnel --timeout 3` `rc=4 3.2s/3.1s`, `list_devices` `3.1s Offline`, nghỉ 1 s ấm `533–553 ms` bỏ lượt lạnh `1436 ms`, nghỉ 30 s `1326–1538 ms`).
  - `sha256` của `spec2.md` khớp `c7045125…` (`c70451255fe0d2d95f11169db4fd5120a5b6c7079a3070137a0f2d4b54d59fff`).
  - `bin/SHA256SUMS:1` là `# build src-87ee111ffc2c`.
  - `MAX_IDLE_AGE = 25 s` (`http_pool.rs:20`), `HEALTH_RECOVERY_WAIT_MS = 1_500 ms` (`rust/dkmt-hostd/src/bridge.rs:18`), `cloud::TOTAL_TIMEOUT = 10 s` (`cloud.rs:19`), `TOKEN_CMD_TIMEOUT = 8 s` (`config.rs:36`), `PORT_OWNER_LIMIT = 750 ms` (`config.rs:190`).
  - `git grep -n "host_unreachable" .agents/skills/dieu-khien-may-tinh/` trả về 0 dòng (đúng nền `A13`).
- **Nguyên nhân gốc mục 2 ở cả ba router:** `router.rs:885-924`, `dc-router.py:2243-2270,2405-2428`, `dc-mcp-server.mjs:2412-2462` đều gửi thẳng `POST /mcp` mà không hỏi `GET /health` trước.
- **Bảo đảm mã 20 nghĩa là chưa gửi lệnh:**
  - `call` không daemon, `call` qua daemon (mất reply daemon cho lệnh có tác dụng phụ vẫn trả mã 4 qua `lost_in_daemon`, `main.rs:300-303`), `mcp-stdio` (`mcp_stdio.rs:299-319`), `dc-router.py`, `dc-mcp-server.mjs`: khi `/health` lỗi, hết hạn, không có tên hoặc 401 sau làm mới đều trả `PreExec` / `FALLBACK_REQUIRED`, 0 `POST /mcp`.
  - Làm mới token (`D8`): cờ dùng chung cho một lần làm mới do 401 giữa `/health` và `POST /mcp` ngăn lặp token refresh (`A9c`). `tunnel.direct == true` không gọi refresh (`router.rs:896`).
  - Gửi lại không nén (`gzip`): chỉ xảy ra trên `POST /mcp` sau khi host trả `400`/`415` kèm `executed: false` (`router.rs:372`).
  - Stale-socket retry: `/health` bỏ qua pool (`reused = false`) nên không retry; `POST /mcp` chỉ bật `allow_stale_retry` cho công cụ chỉ đọc.
  - `--force-transport devtunnel`: vẫn hỏi `/health` và trả mã 10 khi `PreExec`; `--force-transport fallback` bỏ qua kênh chính. `fallbackMcpUrl` bỏ qua `/health` đúng `D7`.
- **Chuẩn hóa khóa dấu "còn mới" (`D2`):** cả ba router đều cắt dấu `/` cuối khi kiểm URL (`rust/common/basics.rs:315`, `scripts/dc-router.py:162`, `scripts/dc-mcp-server.mjs:437`).
- **Bộ tệp ngoài `write_set` không cần sửa (ngoài `cloud.rs`, `config.rs` ở `DA1`):** `mcp_stdio.rs`, `main.rs`, `doctor.rs`, `.claude/skills/dieu-khien-may-tinh/SKILL.md` (chỉ trỏ về `.agents/`), `.github/workflows/dkmt-bin.yml` đều tương thích mà không cần sửa.
- **Tính toán `A16` trên công thức cũ:** cặp `(5, 30)` cho `3 * 35 + 45 + 15 = 165 s` (nhỏ hơn `281.75 s` của D9); cặp `(1, 5)` cho `3 * 6 + 45 + 15 = 78 s` (nhỏ hơn `78.75 s`). Đủ phân biệt với mã nền.
- **Tương thích test cũ và `soan-spec`:** `docs_name_one_entry_point` và `loopback_is_described_once_and_matches_the_code` (`test_dkmt.py:947-974`) không bị ảnh hưởng bởi `M6`/`A13`. `tran_loi_goi_codex`, `tran_kich_thuoc_sensitive`, `tran_dung_som: ADR-0069`, `windows: required`, `pham_vi_e`, `luat_dung`, `hinh_dang_ke_thua` đều đúng mẫu `soan-spec` và không tự nhận thẩm quyền chưa cấp.
- **Lưu ý trần `ADR-0069` Q2/Q3 (không tính finding):** `spec3.md` đang ở `revision: 3`, đúng trần 3 revision đặc tả đã qua review của `ADR-0069` Q2. Khi sang `revision: 4`, theo `ADR-0069` Q3 mục 1, phiên phải **thu hẹp** (bỏ ít nhất một `muc_tieu` so với r3 và không thêm mục nào) hoặc **tách** thành packet kế nhiệm.

---

## Những gì chưa đo được

- **Hai dòng đo tay đánh dấu `(không lưu log)` trong mục 1:** `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật, từ cloud, kết nối mới` — không có log thô đi kèm và phiên review không được liên lạc máy khác.
- **OID land lịch sử của `ADR-0053` (`8ab10079…`) và `ADR-0055` (`d2e3052d…`):** chỉ đối chiếu khớp với `.claude/skills/soan-spec/SKILL.md` §3; chưa chạy `git cat-file`/`rev-list` trên ref remote không shallow.
- **Issue #1895, `ai-dang-giu` trên đủ 12 đường dẫn và kết quả `_tinh_lop_tu_write_set`:** không truy cập mạng và không chạy script ngoài phạm vi.
- **Hành vi thực tế của relay Microsoft devtunnel khi máy tắt/ngủ/mất mạng:** chưa bắt gói tin; chỉ kiểm trên mã nguồn và `do-nen.txt`.
- **Chưa chạy `test_dkmt.py`, `cargo test`, `build-release.sh`:** chưa có mã triển khai và phiên review chỉ đọc.

KET_LUAN: request_changes

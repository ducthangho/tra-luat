Dưới đây là báo cáo review độc lập lượt 3 cho đặc tả **`dkmt-may-tat` r3** (Issue #1895) trên commit nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`, phần **NGHIỆM THU VÀ THỦ TỤC** (`A1–A16`, mục 1, 4–7, 9–12, đối chiếu `soan-spec` và các ADR liên quan), áp dụng `ADR-0060` và `ADR-0068`. Không tệp nào trong kho bị sửa; không chạy agent hay liên lạc máy khác.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F3** (`router-parity-and-transport-boundary-gaps`, P2 ở r2) — **ĐÃ VÁ THẬT**
  - Biểu hiện 1 (`mcp_stdio.rs` thiếu trong `write_set` do `D4` dùng `base_sec` không gồm `timeout_ms`): r3 đổi `D4` (`spec3.md:69`) sang *"Hạn đọc router đang áp cho chính lệnh ấy (đã tính `timeout_ms`) mà nhỏ hơn 5 s thì dùng số nhỏ hơn."* Đã đo trên mã nguồn: `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs:277` đã truyền sẵn `secs(effective_timeout(base_sec, raw_args))` vào `call_nearest` (`router.rs:935`); `dc-router.py:2405-2409` và `dc-mcp-server.mjs:2417-2421` đều dùng cùng công thức `effective_timeout`. Không còn cần sửa `mcp_stdio.rs`. Không sinh mâu thuẫn với `A1`, `A2`, `A5`, `A8`, `D9` hay `A16` (`timeout_ms: 120000` ⇒ `min(5 s, 135 s) = 5 s`; `A8` bỏ `timeout_ms` ⇒ rút ngắn `effective_timeout` xuống dưới `5 s`).
  - Biểu hiện 2 (`relay_refused_token` chỉ kiểm header `X-DKMT-Actual-Computer`, lệch định nghĩa **Có tên**): r3 sửa `D8` (`spec3.md:73`) nêu rõ *"mã 401 **không có tên** theo định nghĩa trên, tức xét cả header lẫn thân; các hàm nhận biết hiện có chỉ xét header"*, đồng thời bổ sung vế kiểm và đột biến tương ứng vào `A9b` (`spec3.md:152`: 401 chỉ có `pc` đúng trong thân, không header ⇒ host nhận đúng 1 `POST`). Cả ba điểm gọi `/health` (`router.rs:514`, `dc-router.py:2082`, `dc-mcp-server.mjs:2239`) đều có sẵn cả `headers` lẫn kết quả thân (`pc`/`body`).

- **N1** (`force-fresh-closes-socket-breaks-a14-budget`, P2 ở r2) — **ĐÃ VÁ THẬT**
  - `D4` (`spec3.md:69`) tách rõ: không lấy kết nối cũ trong bộ giữ kết nối (không có stale-socket retry), nhưng vẫn gửi `Connection: keep-alive` để `POST /mcp` ngay sau đó tái dùng chính kết nối vừa mở ở Rust và Node; nêu rõ không dùng nguyên cờ `force_fresh`/`forceFresh` hiện có (`http_pool.rs:524,561,685,727`; `dc-mcp-server.mjs:1380,1585`); Python không giữ kết nối nên chấp nhận mở hai kết nối.
  - Đã cập nhật đồng bộ `M1`, `M4` (`spec3.md:124,127`) và `A6` (`spec3.md:148`: đếm cả số kết nối trên host HTTP/1.1, đòi cả 3 yêu cầu trên **một** kết nối, thêm đột biến `đóng kết nối sau lần hỏi`). Nhờ vậy `A14` ô nghỉ 30 s (`≤ 0,8 s`) không còn mâu thuẫn với `D4`. *(Khoảng trống chưa kiểm vế "không lấy kết nối cũ từ pool" ở `A6`/`A8` tách riêng thành P3 `NB2`.)*

- **N2** (`daemon-timeout-budget-wording-and-source-drift`, P3 ở r2) — **VÁ SINH LỖI MỚI**
  - Phần đã sửa đúng: `D9` (`spec3.md:74`) kê rõ từng bước (tìm chủ cổng loopback, một lượt loopback, hai lần hỏi `/health`, một lượt gửi + tối đa hai lượt gửi lại, một lượt `fallbackMcpUrl`, hai lần lấy token), sửa dẫn chiếu chú thích sai `15 s` (`daemon.rs:70`, hằng số thật `TOTAL_TIMEOUT = 10 s` ở `cloud.rs:19`), và `A16` (`spec3.md:160`) đã bỏ cách viết dễ hiểu nhầm *"cộng hạn thật của từng bước"*. Đối chiếu biên `(5, 30)`: công thức cũ `daemon.rs:77` cho `3×35 + 45 + 15 = 165 s`, đúng như `A16` ghi, nhỏ hơn tổng mới `0.75 + 35 + 70 + 105 + 35 + 36 = 281.75 s`.
  - **Sinh lỗi mới (`NB1`, P2):** r3 thêm yêu cầu *"Số giây lấy từ các hằng số trong mã"* (`D9`) và *"tính từ hằng số trong mã"* (`A16`), nhưng `PORT_OWNER_LIMIT` (`config.rs:191`) và `TOTAL_TIMEOUT` (`cloud.rs:19`) đều là hằng số **private**, và cả hai tệp `config.rs`, `cloud.rs` đều **không** nằm trong `write_set` (mục 4). Làm đúng nguyên văn sẽ không biên dịch được nếu không sửa ngoài `write_set`.

- **N3** (`freshness-race-clock-granularity`, P3 ở r2) — **ĐÃ VÁ THẬT**
  - `D2` (`spec3.md:67`) bỏ hoàn toàn phép so đồng hồ, chuyển sang bộ đếm thế hệ đơn điệu theo khóa: mỗi lần xóa dấu (D6) tăng bộ đếm, yêu cầu nhớ số đếm lúc bắt đầu và chỉ ghi dấu khi số đếm chưa đổi.
  - `A7` (`spec3.md:149`) thêm trường hợp *"kể cả khi mọi mốc giờ bằng nhau"* và đột biến *"thay bộ đếm bằng so đồng hồ"*.

- **N4** (`spec-list-omits-a9b-a9c`, P3 ở r2) — **ĐÃ VÁ THẬT**
  - Câu đầu mục 8 (`spec3.md:137`) đã đổi thành *"A1–A13 (gồm A9b, A9c), A15 và A16 chạy trên Linux và Windows trong workflow `dkmt (bin và test)`, trừ chỗ ghi khác; A14 đo tay."* Khớp trọn mọi dòng trong bảng nghiệm thu (`A1`–`A16`, gồm `A9b`, `A9c`).

---

## Các phát hiện (Findings)

### NB1 — `write-set-missing-timeout-constant-modules` — **P2**

- **Bằng chứng (trích nguyên văn đặc tả):**
  - `spec3.md:74` (`D9`): *"Số giây lấy từ các hằng số trong mã, và sửa chú thích đang ghi sai hạn tải gói (15 s, hằng số là 10 s)."*
  - `spec3.md:160` (`A16`): *"`reply_timeout()` lớn hơn tổng hạn các bước kê ở D9, tính từ hằng số trong mã (nền: cặp (5, 30) cho 165 s, nhỏ hơn tổng)"*
- **Bằng chứng (đo trên kho `9e72107b`):**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs:37`: `pub const TOKEN_CMD_TIMEOUT: Duration = Duration::from_secs(8);` (dùng được từ `daemon.rs`).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs:191`: `const PORT_OWNER_LIMIT: Duration = Duration::from_millis(750);` (**private**).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/cloud.rs:19`: `const TOTAL_TIMEOUT: Duration = Duration::from_secs(10);` (**private**).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:5`: chỉ import `crate::config::{ConfigFiles, EXIT_OK}`; chưa import `crate::cloud`.
  - Mục 4 (`write_set`, `spec3.md:79-92`) **không** chứa `config.rs` hay `cloud.rs`.
- **Tác động:** Nếu executor làm đúng nguyên văn `D9` và `A16` (import hằng số từ `config.rs` và `cloud.rs` để tính trong `daemon.rs`), Rust sẽ không biên dịch được hoặc buộc phải sửa ngoài `write_set` (vi phạm `soan-spec` L2 và kích hoạt điểm dừng `AGENTS.md` §6 *"cần ghi ngoài write set"*). Ngược lại nếu executor tự chép số `0.75` và `10.0` vào `daemon.rs` thì làm trái câu chữ `D9`/`A16` và giữ nguyên đúng nguy cơ trôi số đã gây lỗi chú thích `15 s` ở `daemon.rs:70`.
- **Đề xuất sửa câu chữ:**
  - *Cách 1 (khuyến nghị):* thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/config.rs` và `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/cloud.rs` vào `write_set` (mỗi tệp chỉ đổi `const` → `pub(crate) const` cho `PORT_OWNER_LIMIT` và `TOTAL_TIMEOUT`), thêm hai tệp vào `M8`, và nâng `tran_moi` lên `14 tệp / 450 dòng thêm`.
  - *Cách 2 (giữ 12 tệp):* đổi câu cuối `D9` thành *"Số giây lấy từ `config::TOKEN_CMD_TIMEOUT` trong mã; `PORT_OWNER_LIMIT` (0,75 s) và `cloud::TOTAL_TIMEOUT` (10 s) tạm chép vào `daemon.rs` kèm chú thích trỏ `config.rs:191` và `cloud.rs:19` vì hai tệp ấy ngoài `write_set`."* và đổi `A16` cho khớp.

---

### NB2 — `no-pool-take-not-tested-for-health` — **P3**

- **Bằng chứng:**
  - `spec3.md:69` (`D4`) đặt **hai** yêu cầu cho `GET /health`: (1) *"không lấy kết nối cũ trong bộ giữ kết nối, nên không có lượt gửi lại do kết nối cũ hỏng"*, và (2) *"Kết nối vừa mở vẫn **được giữ lại** (`keep-alive`) để lệnh ngay sau đó dùng tiếp ở Rust và Node"*.
  - `spec3.md:148` (`A6`) chạy trên tiến trình mới (pool rỗng khi bắt đầu), nên chỉ kiểm được (2), không thể đỏ nếu `/health` vẫn lấy kết nối cũ trong pool.
  - `spec3.md:150` (`A8`) sau lệnh 2 chỉ ghi *"Host im lặng từ đó"* (không chủ động đóng kết nối nhàn rỗi sau trả lời 502 HTTP/1.1), nên nếu `/health` tái dùng socket cũ thay vì mở socket mới, `A8` vẫn xanh trong trường hợp socket còn sống im lặng.
- **Đề xuất sửa câu chữ:** Ở `A8` (biến thể 502 có `Content-Length`, pool còn giữ kết nối cũ), bổ sung: *"đóng kết nối nhàn rỗi trước lệnh 3; host vẫn nhận đúng một `GET /health` trên kết nối mới"* và thêm đột biến *"cho lần hỏi lấy kết nối cũ trong pool (kích hoạt lượt gửi lại stale-socket)"*.

---

### NB3 — `node-d4-read-timeout-includes-unused-connect-budget` — **P3**

- **Bằng chứng:**
  - `spec3.md:69` (`D4`): *"mở kết nối theo hạn kết nối hiện có, **rồi** chờ trả lời tối đa 5 s. Hai phần cộng nhau ở cả ba router; Node đang gộp hai hạn nên phải truyền tổng."*
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1337-1338`: `const deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare;` và `totalTimer` (`line 1532`) không được đặt lại sau sự kiện `connect`/`secureConnect`.
  - Khi truyền tổng `connectTimeoutMs + 5000` (mặc định `4000 + 5000 = 9000 ms`, `dc-mcp-server.mjs:44`) tới host kết nối gần như tức thì (như `127.0.0.1` trong `A1`), Node chờ trả lời tới **~9 s** thay vì 5 s (vẫn dưới trần `12 s` của `A1` nhưng dư địa hẹp hơn trên Windows CI); nếu cấu hình `DKMT_CONNECT_TIMEOUT_MS=10000`, Node chờ tới **~15 s**.
- **Đề xuất sửa câu chữ:** Ghi rõ trong `D4` rằng trên Node khi truyền tổng, hạn chờ trả lời thực tế có thể lên tới `connect + 5 s` nếu kết nối nhanh — hoặc yêu cầu đặt lại `totalTimer` sau `connect`/`secureConnect` trong `dc-mcp-server.mjs` (tệp đã nằm trong `write_set`).

---

### NB4 — `d9-misses-proactive-refresh-and-read-only-stale-retry` — **P3**

- **Bằng chứng:**
  - `spec3.md:74` (`D9`): *"một lượt gửi và tối đa hai lượt gửi lại (kết nối cũ hỏng, rồi 401); một lượt `fallbackMcpUrl`; hai lần lấy token (lệnh CLI rồi gói đám mây)."*
  - `spec3.md:73` (`D8`) chỉ giới hạn một lần làm mới token **do 401**, không giới hạn làm mới chủ động (`jwt_is_expiring`). Trong mã hiện hành:
    1. Nếu token sắp hết hạn và việc làm mới luôn thất bại nhưng `/health` vẫn trả 200 có tên, `try_auto_refresh_tunnel_token` có thể chạy **3 lần** (`router.rs:477` chủ động ở `/health`, `router.rs:897` chủ động ở `POST /mcp`, `router.rs:925` phản ứng khi `POST` trả 401 không tên) = `3 × (8 + 10) = 54 s` (vượt `2 × 18 = 36 s` trong `D9`, chạm nhẹ quá `MARGIN = 15 s` nếu gói không được giữ lại).
    2. Với công cụ **chỉ đọc** (`allow_stale_retry: is_read_only_tool(tool_name)` ở `router.rs:365`), cả `loopback` (`router.rs:952`) lẫn `fallbackMcpUrl` (`router.rs:1110`) đều có thể tự gửi lại một lần khi socket cũ hỏng (mỗi kênh thêm `1 * one` so với `D9`). Với công cụ có tác dụng phụ, `allow_stale_retry = false` nên `D9` dư `1 * one`, và `main.rs:297` chỉ trả `lost_in_daemon` (mã 4) khi `!is_read_only_tool(tool)`.
- **Đề xuất sửa câu chữ:** Nêu rõ ở `D9` rằng tổng bước tính chặt cho lệnh có tác dụng phụ (lệnh chỉ đọc không kích hoạt `lost_in_daemon` ở `main.rs:297`), hoặc thêm ghi chú rằng làm mới chủ động ở `call_primary` bỏ qua nếu `request_health` vừa thử làm mới trong cùng một lệnh.

---

## Bảng lớp (Class table)

| `class_slug` | Mức cao nhất còn mở | Finding IDs / biểu hiện | Trạng thái | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `freshness-cache-missing-identity-and-race-contract` | — | F1 (5 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Ghi dấu sau kiểm danh tính, tách khỏi `put_idle`, khóa chuẩn hóa `(base_url, pc)`, xóa dấu khi lỗi relay | `D2`, `D6`, `M1`, `A7`, `A8`, `A15` |
| `daemon-reply-timeout-out-of-sync` | — | F2 (`daemon.rs`, `tran_moi`, `reply_timeout()`) | dong | lượt 1–2 / `9e72107b` | Thêm `daemon.rs` vào `write_set`, thêm `D9`, `M8`, `A16` | Kiểm biên `(5, 30)`: `165 s < 281.75 s` |
| `router-parity-and-transport-boundary-gaps` | — | F3 (`mcp_stdio.rs` + `relay_refused_token`) | dong | lượt 1–3 / `9e72107b` | `D4` dùng `effective_timeout` (không cần sửa `mcp_stdio.rs`); `D8` dùng định nghĩa **Có tên** gồm cả thân; thêm vế 401 chỉ có `pc` trong thân vào `A9b` | Đối chiếu `D4`/`D8`/`A9b` với `mcp_stdio.rs:277`, `router.rs:514`, `dc-router.py:2082`, `dc-mcp-server.mjs:2239` |
| `acceptance-criteria-unfalsifiable-or-unrunnable` | — | F4 (7 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Tách `A14`, thu hẹp `A10`, bổ sung `A9b`/`A9c`, siết `A1`/`A8`/`A11`/`A13` | Rà `A1`–`A16` |
| `baseline-and-doc-precision` | — | F5 (6 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Đánh dấu không lưu log, ghi lượt lạnh, sửa nhãn L7/E2, nối dòng `A13`, thêm `devtunnel.md` | Đối chiếu §1, §3, §8, §10 với `do-nen.txt` |
| `force-fresh-closes-socket-breaks-a14-budget` | — | N1 (`force_fresh` gửi `Connection: close` va `A14`) | dong | lượt 2–3 / `9e72107b` | Tách "không lấy socket cũ" khỏi `Connection: close` trong `D4`, `M1`, `M4`; đếm kết nối ở `A6` | Rà `D4`, `M1`, `M4`, `A6`, `A14` với `http_pool.rs:524,561,685,727` và `dc-mcp-server.mjs:1380,1585` |
| `daemon-timeout-budget-wording-and-source-drift` | — | N2 (chú thích `daemon.rs:70`, `PORT_OWNER_LIMIT`, câu chữ `A16`) | dong *(phần chữ gốc; lỗi mới tách sang `NB1`)* | lượt 2–3 / `9e72107b` | Cập nhật `D9` dẫn `10 s`, liệt kê bước và làm rõ `A16` | So `D9`/`A16` với `daemon.rs:70`, `cloud.rs:19` |
| `freshness-race-clock-granularity` | — | N3 (trùng mốc ms của `Date.now()`) | dong | lượt 2–3 / `9e72107b` | Bộ đếm thế hệ đơn điệu ở `D2`, kiểm mọi mốc giờ bằng nhau ở `A7` | Rà `D2`, `A7` |
| `spec-list-omits-a9b-a9c` | — | N4 (thiếu `A9b`, `A9c` ở đầu mục 8) | dong | lượt 2–3 / `9e72107b` | Ghi `A1–A13 (gồm A9b, A9c)` | Rà đầu mục 8 |
| `write-set-missing-timeout-constant-modules` | P2 | NB1 (`D9`/`A16` đòi lấy hằng số từ mã nhưng `PORT_OWNER_LIMIT` ở `config.rs:191` và `TOTAL_TIMEOUT` ở `cloud.rs:19` là private, ngoài `write_set`) | mo | lượt 3 / `9e72107b` | Thêm `config.rs`, `cloud.rs` (`pub(crate) const`) vào `write_set` + `tran_moi` 14 tệp, hoặc đổi câu chữ `D9`/`A16` | `Select-String` xác nhận `config.rs:191`, `cloud.rs:19` private; kiểm mục 4 & `daemon.rs:5` |
| `no-pool-take-not-tested-for-health` | P3 | NB2 (`A6`/`A8` không kiểm vế `/health` từ chối kết nối cũ trong pool) | mo | lượt 3 / `9e72107b` | Đóng kết nối nhàn rỗi trước lệnh 3 ở `A8` + thêm đột biến | Rà `D4`, `A6`, `A8` |
| `node-d4-read-timeout-includes-unused-connect-budget` | P3 | NB3 (Node không reset `totalTimer` sau connect, chờ tới `connect + 5 s`) | mo | lượt 3 / `9e72107b` | Ghi rõ trong `D4` hoặc đặt lại `totalTimer` sau `connect`/`secureConnect` | Kiểm `dc-mcp-server.mjs:44,1337-1338,1532` |
| `d9-misses-proactive-refresh-and-read-only-stale-retry` | P3 | NB4 (tối đa 3 lần `try_auto_refresh_tunnel_token` khi chủ động thất bại + stale-socket retry của công cụ chỉ đọc ở loopback/fallback) | mo | lượt 3 / `9e72107b` | Ghi phạm vi `D9` cho lệnh có tác dụng phụ hoặc gộp cờ làm mới chủ động theo lệnh | Kiểm `router.rs:365,477,897,925,952,1110` và `main.rs:297` |

*(Tổng: 13 lớp — 9 đóng, 4 mở gồm 1 P2 [`NB1`] và 3 P3 [`NB2`, `NB3`, `NB4`]; 0 P0, 0 P1.)*

---

## Những gì đã kiểm và thấy đúng

- **Rà đủ từng tiêu chí `A1`–`A16` trên test harness `test_dkmt.py` và `cargo test`:**
  - `A1`–`A5`: dựng được bằng host giả HTTP/TCP trên `127.0.0.1` (để trống `fallbackMcpUrl` cho ca không yêu cầu; `A4` cấu hình `third` để kiểm *"không hỏi dự phòng"*). `A1` truyền `timeout_ms: 120000` (`min(5 s, 135 s) = 5 s`), cả 5 đường chạy đều xong dưới `12 s` (Rust không/có daemon, `mcp-stdio`, Python ~5 s; Node ~9 s vì `connect + 5 s` — xem `NB3`). `A2` ép `--force-transport devtunnel` cho mã 10. `A3` phủ 200/404/502 không tên và nhánh `fallbackMcpUrl`. `A4` phủ toàn bộ `FORMS` ở `test_dkmt.py:47-57`. `A5` bắt đột biến áp hạn 5 s cho cả `POST`.
  - `A6`: dựng được bằng host giả đặt `protocol_version = "HTTP/1.1"`, trả `Content-Length` và đếm số kết nối TCP (`Host` hiện tại mặc định `HTTP/1.0` nên ghi chú *"host giả nói HTTP/1.1"* là chính xác). Cả hai đột biến `luôn hỏi trước` và `đóng kết nối sau lần hỏi` đều làm đỏ.
  - `A7`: test đơn vị Rust với đồng hồ truyền vào, chạy trong `cargo test` trên Linux và Windows (`dkmt-bin.yml:48`). Đột biến thay bộ đếm bằng so đồng hồ bị bắt khi mọi mốc giờ bằng nhau.
  - `A8`: hạn đọc rút ngắn (không `timeout_ms`), hai biến thể (im lặng → mã 4; 502 không tên → mã 4 như nền theo `router.rs:416` và `dc-mcp-server.mjs:2500`), tổng thời gian < 10 s << 25 s nên không hết hạn do đồng hồ. Đột biến bỏ xóa dấu ở từng kiểu đều làm đỏ.
  - `A9`, `A9b`, `A9c`: `A9`/`A9c` đúng giới hạn `Chỉ Linux` (khớp `test_dkmt.py:216-220`). Ở `A9c`, đã xác minh `mint_token` (`config.rs:790-803`) và `_mint_connect_token` (`dc-router.py:2002-2003`) chạy CLI `devtunnel` **trước** khi so `token != tun.token`, nên bộ giả luôn trả `"new-token"` vẫn đẩy `mints` lên 2 nếu bỏ giới hạn D8 (đột biến đỏ thật). `A9b` chạy được cả Windows với `DKMT_DISABLE_TOKEN_AUTOREFRESH=1`, và `Host.answer` (`test_dkmt.py:86`) hỗ trợ trả 401 chỉ có `pc` trong thân với `names=[]`.
  - `A10`–`A12`: `A10` (loopback, `M2 M3`) dùng `name=PC` sẵn có; `A11` (`mcpReady: false` và 401 có tên) kiểm `host nhận đúng một POST` nên đột biến *"đòi `/health` phải là 200"* làm đỏ thật; `A12` khớp `.github/workflows/dkmt-bin.yml:36` (`bash scripts/build-release.sh --check`) và `bin_matches_its_sums()` (`test_dkmt.py:916-928`).
  - `A13`: kiểm nền trên `SKILL.md` và `references/devtunnel.md` cho **0** cụm của `host_unreachable`, `máy có thể đã tắt`, `kiểm tra máy trước khi thử`, và **1** cụm `chắc chắn chưa thực thi trên máy đích` tại `SKILL.md:27`. Đạt đủ vế `soan-spec` L6(a)–(c); không va `docs_name_one_entry_point` (`test_dkmt.py:949`) hay `loopback_is_described_once_and_matches_the_code` (`test_dkmt.py:964`).
  - `A14`: tách khỏi CI, nêu rõ ai đo, thời điểm, nơi lưu số thô, trạng thái `chưa đo`, khớp số đo nền `do-nen.txt:10-16` và `D4` mới.
  - `A15`: dựng được trên `mcp-stdio` (`WORKERS = 8`, `mcp_stdio.rs:20`) và router Node (vòng lặp bất đồng bộ không chặn ở `dc-mcp-server.mjs:2722`).
  - `A16`: kiểm lại công thức số cho cả 4 cặp — `(65,4)`: cũ `267 s` < mới `399.75 s`; `(5,4)`: `87 s` < `99.75 s`; `(5,30)`: `165 s` < `281.75 s`; `(1,5)`: `78 s` < `78.75 s`. Hai đột biến (*bỏ phần của lần hỏi* giảm ≥ 18 s trên `(65,4)`/`(5,4)`/`(5,30)` > margin `15 s`; *bỏ phần của loopback* giảm `35.75 s` trên `(5,30)` > margin `15 s`) đều làm đỏ. Test cũ `daemon.rs:662` vẫn xanh.
- **Đảm bảo mã 20 nghĩa là chưa gửi lệnh (câu hỏi #2):** Đã kiểm đủ các đường (`call` không/có daemon, `mcp-stdio`, `dc-router.py`, `dc-mcp-server.mjs`, làm mới token, gzip resend với `executed: false`, stale-socket retry chỉ cho GET/read-only, `--force-transport devtunnel` trả mã 10, `fallbackMcpUrl` đi qua `judge_fallback` ở `router.rs:1173`). Với công cụ có tác dụng phụ, không có đường nào theo `D1–D9` trả mã 20 sau khi đã gửi `POST /mcp`, và không gửi lặp khi chưa rõ kết quả.
- **Số liệu mục 1 và nguyên nhân mục 2 (câu hỏi #1):** Mọi dòng có log khớp byte với `do-nen.txt` và `treo.py`; hai dòng không lưu log được ghi chú rõ. Nguyên nhân gốc ở mục 2 đúng cho cả ba router.
- **Tương thích `test_dkmt.py` cũ:** `relay_401_renews_the_token_once` (`test_dkmt.py:345-351`) vẫn giữ nguyên kỳ vọng (`mints == 1`, `len(relay.asked) == 2`, `not relay.ran`, đi `fallback`); `wrong_pc_cases` nhánh `relay` sẽ qua `GET /health` trước rồi mới nhận sai máy ở `POST /mcp` nhưng vẫn trả mã 3 đúng.
- **Thủ tục `soan-spec` và các ADR (`ADR-0053`, `0055`, `0060`, `0067`, `0068`, `0069`):** Đủ các mục bắt buộc của `soan-spec` §4; dòng khai `tran_loi_goi_codex`, `tran_kich_thuoc_sensitive`, `tran_dung_som: ADR-0069`, `windows: required` đúng dạng; `nang_tran` chỉ xin trần kích thước `ADR-0053` (đủ 4 trường, `ai_nang: CHUA_CO`, không chạm 4 trục `ADR-0069` Q2); `luat_dung`, `pham_vi_e` tuân thủ `soan-spec` L7 và không tự nhận thẩm quyền chưa cấp.
- **Lưu ý vận hành `ADR-0069` Q2/Q3 (không phải lỗi của `spec3.md`):** `spec3.md` đang ở `revision: 3` (chạm trần 3 revision đặc tả của `ADR-0069` Q2). Vì lượt này trả `request_changes` do `NB1` (P2), việc chuyển sang revision tiếp theo phải đi theo một trong hai đường của `ADR-0069` Q3: **thu hẹp** (revision 4 bỏ ít nhất 1 `muc_tieu` so với r3, không thêm mục nào) hoặc **tách** sang `packet_id` mới kèm `hinh_dang_ke_thua`.

---

## Những gì chưa đo được

- **Hai phép đo thật đánh dấu `(không lưu log)` trong mục 1:** `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật, từ cloud, kết nối mới` — phiên review chỉ đọc, không được liên lạc máy khác.
- **Ba phép đo first-parent của OID land `ADR-0053` (`8ab10079…`) và `ADR-0055` (`d2e3052d…`):** kho hiện hành là shallow clone (`git rev-parse --is-shallow-repository` ⇒ `true`), `git cat-file -e` trả `rc=128`. Chuỗi khai khớp nguyên văn `.claude/skills/soan-spec/SKILL.md` §3.
- **Trạng thái trực tiếp của Issue #1895 và `ai-dang-giu` trên đủ các đường dẫn `write_set`:** không truy cập mạng.
- **Hành vi thực tế của relay Microsoft devtunnel khi máy tắt/ngủ/mất mạng:** chưa bắt gói tin; chỉ kiểm trên mã nguồn và kết quả giả lập `do-nen.txt`.
- **Chưa chạy `test_dkmt.py`, `cargo test`, `build-release.sh`:** chưa có mã triển khai và phiên review chỉ đọc.

KET_LUAN: request_changes
Bốn lệnh tra cứu nền chỉ đọc (`task-80`–`task-83`) đã hoàn tất với `exit code 0` và khớp hoàn toàn số liệu đã đưa vào báo cáo trên:

- `task-80`: `git rev-parse --is-shallow-repository` ⇒ `true`.
- `task-81`: `relay_refused_token` trong `router.rs` tại các dòng `233`, `295`, `417`, `514`, `925`.
- `task-82`: `_validate_endpoint_url` (`147`) và `_relay_refused_token` (`2052`, `2082`, `2270`) trong `dc-router.py`.
- `task-83`: `validateEndpointUrl` (`422`) trong `dc-mcp-server.mjs`.

Không có dữ kiện mới; toàn bộ đối chiếu, phát hiện (`NB1` P2, `NB2`–`NB4` P3), bảng lớp và kết luận giữ nguyên như báo cáo lượt trước.

KET_LUAN: request_changes

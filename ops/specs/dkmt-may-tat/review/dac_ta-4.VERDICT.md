Dưới đây là báo cáo review độc lập lượt 4 cho đặc tả **`dkmt-may-tat` r4** (Issue #1895, `spec4.md` sha256 `456e76f756cb45bc4e6fa20fac48d218501e449fdb67b0dcbdb8eee189c18b90`) trên commit nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`, áp dụng `ADR-0060`, `ADR-0068` và `ADR-0069`. Phiên review chỉ đọc: không sửa tệp nào trong kho, không chạy agent, không liên lạc máy khác.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **DA1 (cùng NB1)** (`write-set-missing-constant-visibility` / `write-set-missing-timeout-constant-modules`, P2 ở r3) — **ĐÃ VÁ THẬT**
  - `spec4.md` thu hẹp theo `ADR-0069` Q3 mục 1: bỏ trọn mục tiêu `M8`, quyết định `D9`, tiêu chí `A16` và tệp `daemon.rs` khỏi `write_set` (mục 4 còn 11 tệp, `tran_moi: 11 tệp / 450 dòng thêm`).
  - Không còn dòng nào trong đặc tả yêu cầu nhập hai hằng số private `TOTAL_TIMEOUT` (`cloud.rs:19`) và `PORT_OWNER_LIMIT` (`config.rs:191`) vào `daemon.rs`, cũng không còn mâu thuẫn với `write_set`.

- **N2** (`daemon-timeout-budget-wording-and-source-drift`, P2 ở r3a; đóng phần chữ gốc ở r3b) — **VÁ HỜ**
  - Biểu hiện đã đóng: bỏ `D9`/`M8`/`A16`/`daemon.rs` nên không còn nguy cơ hạ nhầm `REFRESH_AND_PROXY` dùng chung cho `list_devices`/`benchmark` (`daemon.rs:71-85`).
  - Biểu hiện còn sót trong mô tả phần còn lại ở mục 6 (`ngoai_pham_vi`): (1) viết *"mỗi lần nhiều nhất là hạn kết nối cộng 5 s"* và *"máy tắt thì lần hỏi hỏng sau tối đa 9 s"*, nhưng `open_route` (`http_pool.rs:826-857`) khi proxy ở chế độ `auto` đang cooldown (`in_cooldown(p)`) thử cả `direct` lẫn `proxied`, có thể tốn tới `2 × connect` (8 s + 5 s = 13 s ở mặc định 4 s); ngoài cooldown còn tốn `p.connect_timeout` + `connect`; (2) viết *"Khi vượt, bên gọi báo mã 4 dù lệnh có thể đã xong hoặc chưa gửi: báo thiếu chắc chắn, không chạy lệnh hai lần"*, nhưng thực tế `main.rs:297-303` chỉ trả mã 4 (`lost_in_daemon`) khi `!is_read_only_tool(tool)` — với 11 công cụ chỉ đọc (`router.rs:58-72`), `IpcOutcome::Lost` rơi xuống `execute_call` và chạy lại. Giữ mở dưới mã `N2`, hạ xuống **P3** vì `daemon.rs` không bị sửa và lệnh có tác dụng phụ vẫn an toàn tuyệt đối.

- **DA2 (cùng NB3)** (`node-probe-timer-not-split-by-phase` / `node-d4-read-timeout-includes-unused-connect-budget`, P3 ở r3) — **VÁ HỜ**
  - Biểu hiện đã đóng (đường `http`/`https` trực tiếp): `D4` yêu cầu tách hai hạn và đặt lại bộ hẹn giờ khi kết nối xong (`connect` với `http`, `secureConnect` với `https`); `A1` thêm lượt hạn kết nối 10 s kèm đột biến *"ở Node, truyền tổng hai hạn (15 s)"*. Với kết nối trực tiếp, `sock.connecting` là `true` (`dc-mcp-server.mjs:1538-1565`) nên hai sự kiện này phát đúng.
  - Biểu hiện còn sót (đường `useProxy`): trong `dc-mcp-server.mjs:1572-1580`, khi mở mới qua `openViaRoute` rồi mới gọi `attachRequest`, socket `tlsSock` trả về đã kết nối xong (`sock.connecting === false`), nên nhánh `if (sock.connecting)` bị bỏ qua hoàn toàn — cả `connect` lẫn `secureConnect` đều **không** phát. `totalTimer` (`dc-mcp-server.mjs:1532`) giữ nguyên `deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare` (`dc-mcp-server.mjs:1337`), không được đặt lại về `min(5 s, read)` khi `connectTimeoutMs > read` (ví dụ `connectTimeoutMs = 10 s`, proxy nhanh → chờ ~10,8 s; `read = 1 s`, mặc định `4 s` → chờ ~4,8 s). Giữ mở ở mức **P3**.

- **DA3** (`a10-counts-raw-health-instead-of-authenticated`, P3 ở r3a) — **ĐÃ VÁ THẬT**
  - `A10` sửa thành *"mã 0, 0 `GET /health` **có xác thực** và một `POST` ở cổng loopback. Bước tìm chủ cổng sẵn có gửi một `GET /health` không xác thực; không đếm nó"*. Khớp `rust/common/netroute.rs:475`, `scripts/dc-router.py:435` và phân biệt `Host.asked` / `Host.seen` tại `scripts/test_dkmt.py:110-115`.

- **NB2** (`no-pool-take-not-tested-for-health`, P3 ở r3b) — **ĐÃ VÁ THẬT**
  - `A8` bổ sung biến thể 502 có `Content-Length` (xác minh cả `http_pool.rs:716-727` lẫn `dc-mcp-server.mjs:1490-1509` đều giữ socket nhàn rỗi sau 502 có `Content-Length`), yêu cầu host đóng kết nối cũ đúng lúc nhận yêu cầu kế tiếp, đòi *"`GET /health` của lệnh 3 phải đến trên một kết nối mới"* (cùng *"host nhận thêm **một** `GET /health`"*), và thêm đột biến *"cho lần hỏi lấy kết nối cũ"*. Nếu đột biến chạy, cả Rust (`http_pool.rs:495-507`) lẫn Node (`dc-mcp-server.mjs:1615-1622`) đều gửi `GET /health` lên kết nối cũ bị đóng rồi kích hoạt stale-socket retry gửi lần thứ hai trên kết nối mới — đỏ cả hai điều kiện.

- **NB4** (`d9-misses-proactive-refresh-and-read-only-stale-retry`, P3 ở r3b) — **VÁ HỜ**
  - `D9`/`M8`/`A16` đã bỏ nên không còn sai công thức `D9`. Tuy nhiên mô tả phần còn lại ở mục 6 vẫn chưa ghi nhận hai giới hạn sẵn có: tối đa 3 lần `try_auto_refresh_tunnel_token` (`router.rs:478,897,925` = `3 × (8 + 10) = 54 s > REFRESH_AND_PROXY = 45 s` nếu làm mới chủ động thất bại mà `/health` trả 200 có tên), và stale-socket retry cho công cụ chỉ đọc trên loopback và `fallbackMcpUrl` (`http_pool.rs:495-507,584,1025`). Giữ mở ở mức **P3**.

**Kiểm mâu thuẫn mới từ thay đổi r4:** không phát hiện mâu thuẫn nội tại mới giữa `D1–D8`, `write_set`, `nang_tran`, `M1–M7` và `A1–A15`. Lưu ý nhỏ về diễn đạt của `A1` (`mcp-stdio`) và mục 6 (`ADR-0069` Q3 mục 1) được tách thành `DB1` và `DB2` (đều **P3**).

---

## Các phát hiện (Findings)

### N2 — `daemon-timeout-budget-wording-and-source-drift` — **P3** *(còn mở từ r2–r3, `VÁ HỜ`)*

- **Câu chữ trong đặc tả (`spec4.md`, mục 6 `ngoai_pham_vi`):**
  > *"packet này thêm tối đa hai lần hỏi, mỗi lần nhiều nhất là hạn kết nối cộng 5 s. Hạn mặc định (65 s và 4 s) cho 267 s, còn máy tắt thì lần hỏi hỏng sau tối đa 9 s. … Khi vượt, bên gọi báo mã 4 dù lệnh có thể đã xong hoặc chưa gửi: báo thiếu chắc chắn, không chạy lệnh hai lần."*
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:826-857`: trong chế độ proxy `auto` khi `in_cooldown(p)` đúng, `open_route` thử `direct` (tối đa `connect_timeout`) rồi thử `proxied` (tối đa `connect_timeout`) → một lần hỏi có thể tốn tới `2 × connect_timeout + 5 s` (13 s với mặc định 4 s); ngoài cooldown còn tốn `p.connect_timeout` + `connect_timeout`.
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/main.rs:297-303`: chỉ nhánh `IpcOutcome::Lost(why) if !is_read_only_tool(tool)` trả mã 4 (`lost_in_daemon`). Với 11 công cụ chỉ đọc (`router.rs:58-72`), `IpcOutcome::Lost(_)` rơi xuống `execute_call(...)` và chạy lại lệnh lần thứ hai (an toàn vì chỉ đọc).
- **Hệ quả:** `daemon.rs` không bị sửa trong r4; lệnh có tác dụng phụ vẫn không bao giờ chạy hai lần hay bị giấu kết quả. Chỉ sai độ chính xác câu chữ ở mục 6.
- **Đề xuất sửa:** Sửa câu chữ mục 6 thành: *"mỗi lần nhiều nhất là hạn kết nối cộng 5 s (chưa tính trường hợp proxy `auto` thử cả hai đường, tới `2 ×` hạn kết nối)"* và *"với lệnh có tác dụng phụ, bên gọi báo mã 4 dù lệnh có thể đã xong hoặc chưa gửi (không chạy lệnh hai lần); lệnh chỉ đọc được `main.rs` gọi lại ngoài daemon"*.

---

### DA2 — `node-probe-timer-not-split-by-phase` — **P3** *(cùng `NB3`, còn mở từ r3, `VÁ HỜ`)*

- **Câu chữ trong đặc tả (`spec4.md`, `D4`):**
  > *"Hai phần tách nhau ở cả ba router: 5 s tính từ lúc kết nối xong. Node đang dùng một bộ hẹn giờ chung cho cả hai phần, nên lần hỏi phải đặt lại bộ hẹn giờ khi kết nối xong (`connect` với `http`, `secureConnect` với `https`), không truyền tổng."*
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1337-1339,1532-1565,1572-1580`: trên đường `useProxy` khi mở kết nối mới qua `openViaRoute`, `attachRequest` chỉ được gọi sau khi `tlsSock` đã kết nối xong (`sock.connecting === false`), nên khối `if (sock.connecting)` bị bỏ qua hoàn toàn; `connect` và `secureConnect` không phát. `totalTimer` vẫn dùng `deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare` trừ đi thời gian kết nối đã dùng, thay vì đặt lại về `timeoutMs` (`min(5 s, read)`).
- **Hệ quả:** Không ảnh hưởng đường trực tiếp `http`/`https` (kể cả `A1` trên `127.0.0.1`), không ảnh hưởng bất biến "mã 20 nghĩa là chưa gửi lệnh", nhưng qua proxy khi `connectTimeoutMs > read`, pha đọc của lần hỏi trên Node vẫn chờ quá 5 s (dưới mặc định `CONNECT_TIMEOUT_MS = 4000`, `spare = 800`, tối đa `5,8 s`).
- **Đề xuất sửa:** Bổ sung nửa câu vào `D4`: *"(riêng nhánh `useProxy` gọi `openViaRoute` trước thì đặt lại bộ hẹn giờ ngay khi vào `attachRequest`, vì `sock.connecting` đã bằng `false`)"*.

---

### NB4 — `d9-misses-proactive-refresh-and-read-only-stale-retry` — **P3** *(còn mở từ r3b, `VÁ HỜ`)*

- **Câu chữ trong đặc tả (`spec4.md`, mục 6 `ngoai_pham_vi`):** chỉ liệt kê *"không tính loopback; packet này thêm tối đa hai lần hỏi"*.
- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs:478,897,925`: `try_auto_refresh_tunnel_token` có thể chạy tới 3 lần trong một lệnh (chủ động ở `request_health`, chủ động ở `call_primary`, phản ứng 401 ở `call_primary`) nếu làm mới chủ động thất bại mà `/health` trả 200 có tên — tổng tối đa `3 × (8 + 10) = 54 s`, vượt `REFRESH_AND_PROXY = 45 s` (`daemon.rs:72`, `config.rs:37`, `cloud.rs:19`).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:495-507,584,1025`: với công cụ chỉ đọc, cả `loopback` lẫn `fallbackMcpUrl` đều tự gửi lại một lần khi socket cũ hỏng (`reused_socket && !got_response`), tốn gần `2 × one` thay vì `1 × one`.
- **Hệ quả:** Không ảnh hưởng mã của r4 (`daemon.rs` không đổi); chỉ thiếu hai trường hợp nền khi mô tả rủi ro còn lại ở mục 6.
- **Đề xuất sửa:** Ghi thêm một câu ngắn ở mục 6 về hai trường hợp trên (ba lần làm mới chủ động/phản ứng ở `router.rs`, và stale-socket retry của công cụ chỉ đọc trên loopback/`fallbackMcpUrl`).

---

### DB1 — `a1-connect-timeout-ambiguous-for-mcp-stdio` — **P3**

- **Câu chữ trong đặc tả (`spec4.md`, `A1`):**
  > *"chạy Rust không daemon, Rust qua daemon, `mcp-stdio`, Python, Node: mã 20, lý do có `host_unreachable`, dưới 12 s; host nhận đúng một `GET /health` và 0 `POST`. Chạy thêm một lượt mỗi router với hạn kết nối 10 s (host vẫn nhận kết nối ngay): cũng dưới 12 s"*
- **Bằng chứng:**
  - Rust CLI (`main.rs:143`) và `dc-router.py:2886` hỗ trợ `--connect-timeout 10`; Node hỗ trợ `DKMT_CONNECT_TIMEOUT_MS=10000` (`dc-mcp-server.mjs:44`).
  - Riêng `mcp-stdio` của Rust cố định `const CONNECT_TIMEOUT: Duration = Duration::from_secs(4);` (`mcp_stdio.rs:18`), không nhận cờ hay biến môi trường nào để đặt 10 s, và `mcp_stdio.rs` không nằm trong `write_set`.
- **Hệ quả:** Theo định nghĩa đầu mục 8 (*"`Ba router` là Rust, Python và Node"*), câu này chạy được cho 3 router (Rust CLI, Python CLI, Node); nhưng nếu người thi hành hiểu nhầm gồm cả `mcp-stdio` thì sẽ vướng tệp ngoài `write_set`.
- **Đề xuất sửa:** Ghi rõ trong `A1`: *"Chạy thêm một lượt mỗi router (Rust CLI, Python, Node; `mcp-stdio` cố định 4 s) với hạn kết nối 10 s"*.

---

### DB2 — `r4-narrowed-dropped-goal-not-successor-packet` — **P3**

- **Câu chữ trong đặc tả (`spec4.md`, mục 6 `ngoai_pham_vi`):**
  > *"Tính lại hạn này cho đủ mọi bước là việc riêng, làm sau nếu gặp."*
- **Bằng chứng:** `docs/adr/0069-dung-som-vong-va.md` Q3 mục 1: *"Phần bỏ ra thành packet kế nhiệm."*
- **Hệ quả:** Không ảnh hưởng an toàn hay thi hành của r4 (`dkmt-may-tat`), chỉ lệch nhẹ cách gọi phần bị cắt khi thu hẹp revision 4.
- **Đề xuất sửa:** Đổi thành *"Tính lại hạn này cho đủ mọi bước tách thành packet kế nhiệm (theo `ADR-0069` Q3 mục 1)"*.

---

## Bảng lớp (Class table)

| `class_slug` | Mức cao nhất còn mở | Finding IDs / biểu hiện | Trạng thái | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `freshness-cache-missing-identity-and-race-contract` | — | F1 (5 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Ghi dấu sau kiểm danh tính, tách khỏi `put_idle`, khóa chuẩn hóa `(base_url, pc)`, chặn phản hồi cũ, xóa dấu khi lỗi relay | `D2`, `D6`, `M1`, `A7`, `A8`, `A15` |
| `daemon-reply-timeout-out-of-sync` | — | F2 (`daemon.rs`, `tran_moi`, `reply_timeout()`) | dong | lượt 1–2 / `9e72107b` → bỏ `M8` ở r4 | Bỏ `M8`, `D9`, `A16`, `daemon.rs` theo thu hẹp `ADR-0069` Q3 mục 1 | Đối chiếu §3, §4, §6, §7, §8 |
| `router-parity-and-transport-boundary-gaps` | — | F3 (`mcp_stdio.rs`, `relay_refused_token`) | dong | lượt 1–3 / `9e72107b` | `D4` dùng `effective_timeout`; `D8` dùng định nghĩa **Có tên** (header + thân); `A9b` kiểm 401 chỉ có `pc` trong thân | `mcp_stdio.rs:288`, `router.rs:176-233`, `dc-router.py:2052-2084`, `dc-mcp-server.mjs:1737-1738` |
| `acceptance-criteria-unfalsifiable-or-unrunnable` | — | F4 (7 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Tách `A14`, thu hẹp `A10`, thêm `A9b`/`A9c`, siết `A1`/`A8`/`A11`/`A13` | Rà `A1`–`A15` |
| `baseline-and-doc-precision` | — | F5 (6 biểu hiện ở r1) | dong | lượt 1–2 / `9e72107b` | Ghi rõ lượt lạnh, đánh dấu không lưu log, tách L7/E2, dẫn `actualPc`, nối dòng `A13`, thêm `devtunnel.md` | Đối chiếu §1, §3, §8, §10 với `do-nen.txt` |
| `force-fresh-closes-socket-breaks-a14-budget` | — | N1 (`force_fresh`/`forceFresh` gửi `Connection: close`) | dong | lượt 2–3 / `9e72107b` | Tách bỏ lấy socket cũ khỏi `Connection: close`; `A6` đếm 1 kết nối HTTP/1.1 | `http_pool.rs:514-561,685,727`, `dc-mcp-server.mjs:1380,1572-1589` |
| `daemon-timeout-budget-wording-and-source-drift` | P3 | N2 (mục 6 thiếu `in_cooldown` `2 × connect` và viết sai công cụ chỉ đọc không chạy lại ở `main.rs:297-303`) | mo | lượt 2–4 / `9e72107b` | Ghi rõ `2 × connect` của proxy `auto` và phân biệt lệnh có tác dụng phụ vs chỉ đọc ở mục 6 | Đối chiếu mục 6 với `http_pool.rs:826-857`, `main.rs:297-303`, `router.rs:58-72` |
| `freshness-race-clock-granularity` | — | N3 (trùng mốc ms của `Date.now()`) | dong | lượt 2–3 / `9e72107b` | Bộ đếm thế hệ đơn điệu theo khóa ở `D2`, kiểm mọi mốc giờ bằng nhau ở `A7` | Rà `D2`, `A7` |
| `spec-list-omits-a9b-a9c` | — | N4 (câu đầu mục 8 sót `A9b`, `A9c`) | dong | lượt 2–3 / `9e72107b` | Ghi rõ `A1–A13 (gồm A9b, A9c)` | Rà đầu mục 8 `spec4.md` |
| `write-set-missing-constant-visibility` | — | DA1 / NB1 (`cloud.rs`, `config.rs` ngoài `write_set` cho `D9`/`A16`) | dong | lượt 3–4 / `9e72107b` | Bỏ `M8`, `D9`, `A16`, `daemon.rs` theo thu hẹp r4 | Kiểm §4, §7, §8 không còn tham chiếu hai hằng số private |
| `node-probe-timer-not-split-by-phase` | P3 | DA2 / NB3 (nhánh `useProxy` qua `openViaRoute` có `sock.connecting === false` nên không phát `connect`/`secureConnect`) | mo | lượt 3–4 / `9e72107b` | Nêu thêm đặt lại bộ hẹn giờ khi vào `attachRequest` ở nhánh `useProxy` | Kiểm `dc-mcp-server.mjs:1337-1339,1532-1580` |
| `a10-counts-raw-health-instead-of-authenticated` | — | DA3 (`A10` đếm cả `GET /health` của `port_owner`) | dong | lượt 3–4 / `9e72107b` | Ghi rõ `0 GET /health có xác thực`, loại trừ `port_owner` | Kiểm `A10`, `netroute.rs:475`, `dc-router.py:435`, `test_dkmt.py:110-115` |
| `no-pool-take-not-tested-for-health` | — | NB2 (`A6`/`A8` chưa bắt được `/health` lấy socket cũ) | dong | lượt 3–4 / `9e72107b` | `A8` biến thể 502 có `Content-Length`, đóng socket cũ đúng lúc nhận yêu cầu kế tiếp, đòi 1 `GET /health` trên kết nối mới | Kiểm `A8`, `http_pool.rs:495-507,716-727`, `dc-mcp-server.mjs:1490-1509,1615-1622` |
| `d9-misses-proactive-refresh-and-read-only-stale-retry` | P3 | NB4 (mục 6 chưa ghi 3× `try_auto_refresh_tunnel_token` và stale-socket retry công cụ chỉ đọc) | mo | lượt 3–4 / `9e72107b` | Ghi bổ sung vào tóm tắt rủi ro còn lại ở mục 6 | Kiểm `router.rs:478,897,925`, `http_pool.rs:495-507,584,1025` |
| `a1-connect-timeout-ambiguous-for-mcp-stdio` | P3 | DB1 (`A1` *"mỗi router với hạn kết nối 10 s"* trong khi `mcp-stdio` cố định 4 s) | mo | lượt 4 / `9e72107b` | Nêu rõ 3 router (Rust CLI, Python, Node) | Kiểm `mcp_stdio.rs:18,287`, `main.rs:143`, `dc-router.py:2886`, `dc-mcp-server.mjs:44` |
| `r4-narrowed-dropped-goal-not-successor-packet` | P3 | DB2 (mục 6 ghi *"làm sau nếu gặp"* thay vì packet kế nhiệm theo `ADR-0069` Q3 mục 1) | mo | lượt 4 / `9e72107b` | Đổi câu chữ sang packet kế nhiệm | So mục 6 với `ADR-0069` Q3 mục 1 |

*(Tổng: 16 lớp — 11 đã đóng, 5 còn mở đều ở mức P3 [`N2`, `DA2`, `NB4`, `DB1`, `DB2`]; 0 P0, 0 P1, 0 P2.)*

---

## Những gì đã kiểm và thấy đúng

- **Số liệu mục 1 và băm:** khớp từng số với `do-nen.txt` và `treo.py` (Rust `start_process` không/có daemon `rc=4 66.3s`; `read_file` `rc=20 66.3s`; `--timeout 100` `rc=4 101.1s`; Python `start_process` `rc=4 65.2s`; Node `start_process` `65.1s OUTCOME_UNKNOWN`; `--force-transport devtunnel --timeout 3` `rc=4 3.2s/3.1s`; `list_devices` `rc=0 3.1s Offline`; nghỉ 1 s ấm `533–553 ms` bỏ lượt lạnh `1436 ms`; nghỉ 30 s `1326–1538 ms`). `bin/SHA256SUMS:1` là `# build src-87ee111ffc2c`. `sha256` của `spec3.md` là `74ca5d5a0490462f1fe9a9d4bc4a700c9caab5e6f85e518fa270784e80bf3fc4` (khớp `74ca5d5a…` trong `spec4.md`); `spec2.md` là `c70451255fe0d2d95f11169db4fd5120a5b6c7079a3070137a0f2d4b54d59fff`.
- **Nguyên nhân gốc mục 2 ở cả ba router:** `router.rs:885-924`, `dc-router.py:2243-2270,2405-2429`, `dc-mcp-server.mjs:2412-2462` đều gửi thẳng `POST /mcp` không hỏi `GET /health` trước; hằng số nền `MAX_IDLE_AGE = 25 s` (`http_pool.rs:20`), `HEALTH_RECOVERY_WAIT_MS = 1_500 ms` (`bridge.rs:18`), hạn mặc định `daemon.rs:72-80` = `3 × (65 + 4) + 60 = 267 s`.
- **Bảo đảm mã 20 nghĩa là chưa gửi lệnh trên mọi đường:** `call` không daemon, `call` qua daemon (`400..=499` ở `daemon.rs:155,564-579` mới là `NotSent`; sau khi vào `dispatch`, mất phản hồi lệnh có tác dụng phụ trả mã 4 qua `main.rs:299-301` — không giấu lệnh đã chạy và không chạy lặp lệnh có tác dụng phụ), `mcp-stdio` (`mcp_stdio.rs:299-319`), `dc-router.py`, `dc-mcp-server.mjs`, làm mới token (`D8`, giới hạn 1 lần do 401 dùng chung), gzip resend (chỉ trên `POST /mcp` khi host trả `400/415` kèm `executed: false`, `router.rs:369-382`), stale-socket retry (`/health` bỏ qua pool nên `reused = false`), `--force-transport devtunnel` (mã 10), `fallbackMcpUrl` (`D7`, bỏ qua hỏi trước). Không có đường nào theo `D1–D8` trả mã 20 sau khi đã gửi `POST /mcp` hoặc gửi lặp lệnh có tác dụng phụ.
- **Quy tắc 25 s (`D2`) và xóa dấu (`D6`) với lời gọi song song:** cả ba router cắt dấu `/` cuối URL (`basics.rs:315`, `dc-router.py:162`, `dc-mcp-server.mjs:437`). Bộ đếm thế hệ đơn điệu theo khóa chặn đúng race trong `A7` (kể cả mọi mốc giờ bằng nhau) và `A15` (`mcp-stdio` có `WORKERS = 8` ở `mcp_stdio.rs:20`; Node xử lý bất đồng bộ không chặn ở `dc-mcp-server.mjs:2722`).
- **Tập tệp `write_set` (11 tệp):** không thiếu `main.rs`, `mcp_stdio.rs`, `daemon.rs`, `cloud.rs`, `config.rs`, hay `.claude/skills/dieu-khien-may-tinh/SKILL.md` (chỉ là tệp trỏ về `.agents/`). Cả `dc-router.py:1609` lẫn `http_pool.rs:536` đã tách pha kết nối và pha đọc sẵn; `dc-mcp-server.mjs` làm được giữ kết nối không lấy socket cũ ngay trong tệp đã khai.
- **Hàm kiểm danh tính và nền `A13`:** tên `check_identity` (`router.rs:188`), `_answer_names` (`dc-router.py:1767`), `askHost` (`dc-mcp-server.mjs:1714`) đúng cả ba router; `git grep` trên `.agents/skills/dieu-khien-may-tinh/` xác nhận 0 dòng cho `host_unreachable`, `máy có thể đã tắt`, `kiểm tra máy trước khi thử`, và 1 dòng cho `chắc chắn chưa thực thi trên máy đích` (`SKILL.md:27`). `docs_name_one_entry_point` (`test_dkmt.py:949-961`) và `loopback_is_described_once_and_matches_the_code` (`test_dkmt.py:964-974`) không bị ảnh hưởng.
- **Khả năng thi hành & đột biến của `A1`–`A15`:** các ca đều dựng được trong `test_dkmt.py` / `cargo test` / `build-release.sh --check` (`dkmt-bin.yml:36,48`); `A14` tách đo tay đúng quy định; đột biến của từng ca (kể cả `A8` mới và `A1` hạn kết nối 10 s trên Node trực tiếp) đều làm ca tương ứng đỏ.
- **Tuân thủ `soan-spec` và các ADR (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`):** đủ dòng khai `tran_loi_goi_codex`, `tran_kich_thuoc_sensitive`, `tran_dung_som: ADR-0069`, `windows: required`; đủ mục bắt buộc `soan-spec` §4; `nang_tran` chỉ xin trần kích thước tệp (`ADR-0053`, ngoài bốn trục của `ADR-0069` Q2), đủ 4 trường với `ai_nang: CHUA_CO`; `spec4.md` đã bỏ `M8` và không thêm `muc_tieu` nào (đạt điều kiện thu hẹp `ADR-0069` Q3 mục 1); không tự nhận thẩm quyền chưa cấp.
- **Lưu ý điều phối:** theo `ADR-0060` M1, 5 finding P3 còn mở (`N2`, `DA2`, `NB4`, `DB1`, `DB2`) không chặn `approve` nhưng cần chủ kho miễn theo đúng mẫu trước khi merge (hoặc phiên xử lý rõ khi ghi bàn giao). Vì lượt này `approve`, `N2` không tính là lần xuất hiện thứ 3 theo `ADR-0069` Q4 mục 1.

---

## Những gì chưa đo được

- **Hai phép đo tay đánh dấu `(không lưu log)` trong mục 1:** `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật, từ cloud, kết nối mới` — không có log thô đi kèm và phiên review không được liên lạc máy khác.
- **OID land lịch sử của `ADR-0053` (`8ab10079…`) và `ADR-0055` (`d2e3052d…`):** chỉ đối chiếu khớp với `.claude/skills/soan-spec/SKILL.md` §3; chưa chạy phép đo non-shallow.
- **Issue #1895, `ai-dang-giu` trên đủ 11 đường dẫn và `_tinh_lop_tu_write_set`:** không truy cập mạng và không chạy script ngoài phạm vi.
- **Hành vi thực tế của relay Microsoft devtunnel khi máy tắt/ngủ/mất mạng:** chưa bắt gói tin; chỉ kiểm trên mã nguồn và `do-nen.txt`.
- **Chưa chạy `test_dkmt.py`, `cargo test`, `build-release.sh`:** chưa có mã triển khai và phiên review chỉ đọc.

KET_LUAN: approve

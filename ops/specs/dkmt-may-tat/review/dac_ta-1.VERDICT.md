Dưới đây là kết quả review độc lập đặc tả **`dkmt-may-tat` r1** (Issue #1895) trên commit `9e72107b9b027d2e367b0bed6ae0238a442b4428`, áp dụng `ADR-0060` và `ADR-0068`. Không có tệp nào trong kho bị sửa.

---

## 1. Các phát hiện (Findings)

### F1 — `freshness-cache-missing-identity-and-race-contract` — **P1**

- **Bằng chứng:**
  - `spec.md` mục 3 (`D2`, `D6`) và mục 7 (`M1`): đặt dấu "còn mới" ở `http_pool.rs` ("Dấu 'còn mới' của từng máy trong bộ giữ kết nối (D2, D6)"), định nghĩa còn mới là "đã nhận trọn một câu trả lời của hostd cho cùng địa chỉ và cùng tên máy, chưa quá 25 s", và D6 là "Lệnh đã gửi mà không nhận trọn câu trả lời thì xóa dấu 'còn mới' của máy ấy".
  - **Không có `expected_pc` trong `http_pool.rs`:** `HttpReq` (`.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:42-52`) và `HttpPool::request` (`http_pool.rs:493`) **không** nhận `expected_pc`; hàm duy nhất kiểm tra tên máy (`X-DKMT-Actual-Computer`, `pc`, `actualPc`) và phát hiện `WrongPc` hay câu trả lời không tên là `ask()` / `check_identity()` ở `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs:155-217`. Nếu ghi dấu trong `http_pool.rs` trước `check_identity()`, một câu trả lời không mang tên máy từ relay/proxy (HTTP 200 HTML, 401 relay, 502) hoặc câu trả lời **sai máy (`WrongPc`)** sẽ đầu độc cache thành "còn mới" trong 25 s, khiến lệnh sau bỏ qua `/health` và gửi thẳng `POST /mcp`.
  - **Không được buộc vào `put_idle`:** `read_sse_early` (`http_pool.rs:647`) và `read_to_eof` (`http_pool.rs:656`) đều không gọi `put_idle`, và các phản hồi `Connection: close` (gồm cả lượt retry socket mới `force_fresh = true`) cũng không vào pool. Nếu ghi dấu theo `put_idle`, các ca này sẽ không bao giờ được đánh dấu còn mới.
  - **Thiếu quy tắc đồng thời (race):** `daemon.rs:522` (một thread mỗi kết nối) và `mcp_stdio.rs:19,127-136` (`WORKERS = 8`) — tương tự các request `async` song song trong `dc-mcp-server.mjs` — cho phép hai lệnh cùng máy chạy đồng thời. Nếu lệnh C1 hoàn tất trễ (hoặc được lịch trình chạy sau) sau khi lệnh C2 vừa gặp lỗi và xóa dấu theo D6, C1 ghi đè `fresh = now` làm hồi sinh dấu còn mới giả cho máy đã chết, khiến lệnh kế tiếp bỏ `/health` và treo 65 s ra mã 4.
  - **Lỗ hổng D6 với lỗi HTTP từ relay:** D6 chỉ nói xóa dấu khi "không nhận trọn câu trả lời". Một phản hồi HTTP hoàn chỉnh nhưng **không mang tên máy** (ví dụ HTTP 502/503/504/401 của relay khi host vừa tắt) không bị xóa theo nghĩa đen D6, giữ nguyên dấu còn mới tới hết 25 s.
  - **Thiếu chuẩn hóa khóa địa chỉ & tên máy:** Chưa quy định chuẩn hóa URL gốc (bỏ `/mcp` và `/health`, viết thường host, bỏ dấu `/` cuối; tránh gộp hai đường dẫn khác nhau cùng host:port sau reverse proxy) và chuẩn hóa tên máy theo `computer_names_match` (`router.rs:197`, `dc-mcp-server.mjs:674` — không phân biệt hoa thường / quy tắc 15 ký tự NetBIOS).

- **Đề xuất sửa câu chữ (`D2`, `D6`, `M1`):**
  - `D2`: "**Còn mới**: tiến trình router này (kể cả daemon và `dc-mcp-server.mjs`) đã nhận trọn một câu trả lời HTTP **đã qua kiểm tra danh tính** (`ask`/`askHost` xác nhận mang tên máy khớp `expected_pc`, không `WrongPc`) cho cùng gốc địa chỉ kênh (chuẩn hóa scheme/host/port/base-path, không kèm `/health` hay `/mcp`) và cùng tên máy (khớp theo `computer_names_match`), chưa quá 25 s kể từ thời điểm hoàn tất, và **không bị vô hiệu hóa** bởi một lần thất bại hoặc lỗi không tên máy bắt đầu/kết thúc sau đó (dùng bộ đếm thế hệ hoặc `cleared_at` để phản hồi đến trễ của request cũ không ghi đè lần xóa mới). Không gắn việc ghi dấu vào `put_idle` để phản hồi SSE hoặc `Connection: close` vẫn được ghi nhận."
  - `D6`: "Khi một lệnh đã gửi qua kênh chính không nhận được câu trả lời trọn vẹn **từ hostd** (timeout, lỗi mạng/đọc, body cắt/lỗi gzip/quá cỡ, `WrongPc`, hoặc phản hồi HTTP không mang tên máy như 401/502/503/504 của relay), xóa dấu 'còn mới' của cặp `(gốc địa chỉ, tên máy)` ấy. Riêng lỗi do đã gửi `POST` vẫn giữ mã 4 như nay (lệnh chỉ đọc: 20); lệnh kế tiếp sẽ hỏi `/health` trước."
  - `M1`: "Lưu trữ bảng dấu 'còn mới' có thể truyền đồng hồ (hỗ trợ test đơn vị) cùng API `is_fresh` / `mark_fresh` / `invalidate` theo `(base_url, pc)` trong `http_pool.rs`, nhưng việc gọi `mark_fresh` chỉ thực hiện tại `ask()` ở `router.rs` sau khi `check_identity()` đạt (tương đương ở `dc-mcp-server.mjs` sau `askHost()` đạt)."

---

### F2 — `daemon-reply-timeout-out-of-sync` — **P1**

- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:68-87`: `IpcRequest::reply_timeout()` giữ bất biến ghi thẳng trong mã: *"It must exceed the daemon's own limits, or a slow success would look lost"*, hiện tính `total = 3.0 * one + REFRESH_AND_PROXY + MARGIN` với `one = effective_timeout + connect`, `REFRESH_AND_PROXY = 45.0`, `MARGIN = 15.0`.
  - D1/D4 thêm bước `GET /health` vào trong `call_primary`, cộng thêm tối thiểu `connect + min(5, timeout)` — và trường hợp xấu nhất còn có retry socket cũ của `GET` (`http_pool.rs:495`) + 401 refresh + retry `/health` + retry `POST` (stale/gzip/401) + fallback `POST`.
  - Ví dụ số cụ thể:
    - Với `--connect-timeout 4 --timeout 5`: `one = 9 s`, `reply_timeout = 87 s`. Luồng xấu nhất: loopback (9 s) + `/health` (9 s) + stale retry `/health` (9 s) + 401 refresh CLI+bundle (23 s) + retry `/health` (9 s) + `POST /mcp` (9 s) + retry `POST` (9 s) + fallback `POST` (9 s) = **86 s** (chưa tính độ trễ proxy chết / cloud refresh lần 2 nếu có -> vượt **87 s**).
    - Với `--connect-timeout 30 --timeout 5`: `one = 35 s`, `reply_timeout = 165 s`, trong khi chỉ riêng loopback (35 s) + `/health` (35 s) + stale retry `/health` (35 s) + 401 retry `/health` (35 s) + `POST` (35 s) = **175 s > 165 s**.
  - Khi `reply_timeout()` hết hạn, `main.rs:290-292` trả **`IpcOutcome::Lost` → mã 4 (`OUTCOME_UNKNOWN`)** ngay cả khi daemon chưa gửi `POST` hoặc lệnh đang hoàn tất bình thường.
  - `spec.md` mục 4 (`write_set`) **thiếu** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs`, nên executor không thể cập nhật `reply_timeout()` và test đơn vị `reply_timeout_exceeds_the_daemon_side_limits` (`daemon.rs:662`). Vi phạm luật **L2** của `soan-spec`.

- **Đề xuất sửa câu chữ (mục 4, mục 5, mục 7):**
  - Thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs` vào `write_set` (mục 4, tổng 11 tệp).
  - Trong khối `nang_tran` (mục 5): đổi `tran_moi: 10 tệp / 450 dòng thêm` thành `tran_moi: 11 tệp / 450 dòng thêm`, cập nhật `can_cu` ("Mười một tệp, trong đó bốn tệp là bản dựng sẵn và băm của chúng...").
  - Trong mục 7 (`M2`) hoặc thêm mục `M8`: cập nhật `IpcRequest::reply_timeout()` trong `daemon.rs` tính thêm ngân sách cho bước hỏi `GET /health` (kể cả retry socket cũ và retry 401) và cập nhật/thêm ca test đơn vị `daemon.rs` cho trường hợp `timeout_sec` nhỏ hơn `connect_timeout_sec`.

---

### F3 — `router-parity-and-transport-boundary-gaps` — **P2**

- **Bằng chứng (quét đủ 3 router: `router.rs`, `dc-router.py`, `dc-mcp-server.mjs`):**
  1. **Nhập nhằng khái niệm "loopback" trong D7:** `spec.md` D7 viết *"Không hỏi trước khi đi loopback hay `fallbackMcpUrl`"*, không nói rõ "loopback" là cờ `tunnel.loopback == true` (từ `same_pc_tunnel`), không phải `is_loopback_host(url)`. Trong `test_dkmt.py:224` và `treo.py:20`, relay giả cũng chạy trên `http://127.0.0.1:{port}`! Nếu executor kiểm tra địa chỉ IP thay vì cờ `tunnel.loopback`, toàn bộ ca kiểm nội bộ và `treo.py` sẽ bỏ qua `/health`.
  2. **Node (`dc-mcp-server.mjs`) không có loopback routing và không gọi `fallbackMcpUrl`:** Kiểm tra bằng `git grep` trên `dc-mcp-server.mjs`: không đọc `dkmt-host-state.json`, không có `same_pc_tunnel`; `test_dkmt.py:242-254` cũng loại ca `loopback` khỏi Node. Tương tự, `dc-mcp-server.mjs` không bao giờ gọi `fallbackMcpUrl` mà luôn trả `FALLBACK_REQUIRED` cho client MCP.
  3. **Mô hình timeout khác nhau ở Node (`dc-mcp-server.mjs:1426`):** Rust (`http_pool.rs:532-533`) và Python (`dc-router.py:1609-1611`) tách riêng `connect_timeout` (4 s / 2,5 s) và `read_timeout` (5 s cho `/health`). Ngược lại, Node gộp cả connect + read thành `deadlineMs = Date.now() + Math.max(timeoutMs, connectTimeoutMs) + spare` (`spare` là proxy `connectTimeoutMs`). Nếu truyền `timeoutMs = 5000, connectTimeoutMs = 4000` cho `GET /health` ở Node, tổng thời gian chỉ là **5 s** (không phải 4 s + 5 s = 9 s); máy đang bật mất 3,2 s mở kết nối và 2,0 s trả `/health` sẽ bị Node báo nhầm `host_unreachable` trong khi Rust/Python vẫn đạt. Ngoài ra Node và `mcp-stdio` không có cờ `--timeout` mà dùng `DKMT_CALL_TIMEOUT_MS`.
  4. **Retry socket cũ trên `GET /health`:** Rust (`http_pool.rs:495`) và Node (`dc-mcp-server.mjs:1609`) **luôn** retry một lần khi `method == "GET" && reused_socket && !got_response`, kể cả khi caller đặt `allow_stale_retry = false`. Với socket giữ sống đã chết, lần hỏi `/health` có thể gửi **2** `GET /health` và tốn tới `5 s + (4 s connect + 5 s read) = 14 s > 12 s` (vượt ngưỡng A1).
  5. **Chưa rõ trần làm mới token khi cả `/health` và `POST /mcp` cùng gặp 401:** Nếu `/health` gặp relay 401 và làm mới token (D5), `call_primary` vẫn giữ nhánh tự làm mới 401 (`router.rs:918-922`, `dc-router.py:2268-2270`, `dc-mcp-server.mjs:2443-2462`), có thể gọi `devtunnel token` / tải cloud bundle lần thứ hai trong cùng một `call`.
  6. **Tương tác `D5` với `fallbackMcpUrl`:** D5 viết *"Mã 20 với mọi công cụ"*, bỏ sót thực tế ở `execute_call` (`router.rs:1032-1087`) và `run_call` (`dc-router.py:2548-2664`): khi `--force-transport auto` và có `fallbackMcpUrl`, lỗi `PreExec` (`host_unreachable`) **gọi `fallbackMcpUrl` trước** — thành công trả mã 0 (`desktop-commander-fallback`), lỗi `PreExec` ở fallback trả mã 20 kèm `host_unreachable: ...; fallback_failed: ...`, còn timeout sau khi đã gửi `POST` tới fallback trả mã 4.

- **Đề xuất sửa câu chữ (`D4`, `D5`, `D7`):**
  - `D4`: "Hạn của lần hỏi: mở kết nối theo hạn kết nối hiện có, chờ trả lời tối đa 5 s (trên Node, tách riêng hoặc cộng `connect_timeout + min(5 s, call_timeout)` vì `httpRequestOnce` hiện dùng `Math.max(timeoutMs, connectTimeoutMs)` làm hạn tổng). Không theo `timeout_ms`; khi `--timeout` (hoặc `DKMT_CALL_TIMEOUT_MS` với `mcp-stdio`/Node) nhỏ hơn 5 s thì dùng số nhỏ hơn. Với `GET /health` trên kênh chính, tắt retry tự động trên socket cũ nếu muốn giữ đúng 1 lần hỏi và hạn dưới 12 s (hoặc ghi rõ trường hợp socket cũ được phép retry 1 lần)."
  - `D5`: Thêm câu: "Khi `--force-transport auto` và có cấu hình `fallbackMcpUrl` (Rust/Python), `PreExec` tiếp tục thử `fallbackMcpUrl` như hiện hành (thành công trả mã 0, thất bại `PreExec` trả mã 20 với lý do bắt đầu bằng `host_unreachable`, thất bại `PostSend` tại fallback trả mã 4). Nếu bước hỏi `/health` đã làm mới token một lần mà vẫn 401 hoặc bước `POST /mcp` ngay sau đó tiếp tục nhận 401 relay, không làm mới token lần thứ hai trong cùng một `call`."
  - `D7`: "Không hỏi trước khi đi kênh loopback (`tunnel.loopback == true` do `same_pc_tunnel` tạo; **không** nhận diện bằng địa chỉ `127.0.0.1`/`localhost`) hay `fallbackMcpUrl`. Ghi rõ `dc-mcp-server.mjs` hiện không hỗ trợ loopback và `fallbackMcpUrl`. `benchmark` đã hỏi `/health` nên không đổi."

---

### F4 — `acceptance-criteria-unfalsifiable-or-unrunnable` — **P1**

- **Bằng chứng (vi phạm `soan-spec` L3 và tuyên bố ở đầu mục 8):**
  1. **A10 xanh giả trên Node (`M4`):** A10 ghi *"M2 M3 M4 | Gọi chính máy này qua loopback: 0 `GET /health` ở cổng loopback | hỏi cả loopback"*. Vì `dc-mcp-server.mjs` không có `same_pc_tunnel` / loopback routing (xem F3.2), cổng loopback `here` trong `test_dkmt.py` nhận 0 `GET /health` (và 0 `POST /mcp`) **kể cả khi bật đột biến "hỏi cả loopback"**.
  2. **A9 không chạy được trên Windows với harness hiện tại:** Đầu mục 8 khẳng định *"Mỗi ca chạy trên Linux và Windows trong workflow `dkmt (bin và test)`"*. Nhưng `test_dkmt.py:216-220` chỉ tạo mock CLI `devtunnel` khi `os.name == "posix"`, và `test_dkmt.py:372-373` bỏ qua `relay_401_renews_the_token_once` trên Windows. A9 không thể chạy trên Windows nếu đặc tả không yêu cầu bổ sung mock Windows (`devtunnel.cmd` hoặc cloud-bundle server cục bộ) trong `test_dkmt.py`.
  3. **Nửa sau của A11 không đổi màu dưới đột biến:** A11 ghi *"Host báo `mcpReady: false`, và host trả 401 có tên máy: mã thoát như nền"* với đột biến *"đòi `/health` phải là 200 và `mcpReady: true`"*. Khi `/health` trả 401 có tên máy, **bản nền** gửi `POST /mcp`, nhận 401 → trả mã 20 (hoặc 10 khi ép kênh); **bản đột biến** dừng ở `/health` → **cũng trả mã 20** (hoặc 10)! Nửa 401 của A11 phải khẳng định **`host` nhận đúng 1 `POST /mcp`** (hoặc lý do là `http_401` thay vì `host_unreachable`), nếu không đột biến vẫn xanh.
  4. **A13 có thể xanh khi M6 vẫn hỏng:** M6 đòi *"Mô tả mã 20 nói thêm: gặp `host_unreachable` thì máy có thể đã tắt, kiểm tra máy trước khi thử RDC"*. A13 chỉ kiểm dòng mã `20` chứa `host_unreachable` và `chắc chắn chưa thực thi trên máy đích` — bỏ mất nội dung hướng dẫn "máy có thể đã tắt" và "kiểm tra máy trước khi thử RDC" thì A13 vẫn đạt.
  5. **A14 không chạy được trong CI dù đặt chung bảng mục 8:** Đầu mục 8 tuyên bố *"Mỗi ca chạy trên Linux và Windows trong workflow `dkmt (bin và test)`"*, nhưng A14 đo thật `cloud → Desktop` (cần thông tin đăng nhập/máy thật, không tồn tại trong GitHub Actions). Theo `soan-spec` L6, tiêu chí chỉ đo được ngoài CI phải khai rõ trạng thái `chưa đo được` cho tới khi đo thật, ai đo, lúc nào, và bằng chứng đọc lại. (Thêm: 10% của ~540 ms chỉ là ~54 ms, dễ đỏ oan do nhiễu mạng nếu không nêu cách xử lý khi dao động.)
  6. **Thiếu tiêu chí cho nhánh `vẫn 401 → http_401` của D5 & tiền điều kiện `fallbackMcpUrl` của A1:** D5 quy định riêng nhánh *"vẫn 401 thì lý do là `http_401`"*, nhưng không ca nào trong A1–A14 kiểm nhánh này (A9 chỉ kiểm khi refresh thành công). Trong `test_dkmt.py:223`, `run_case` mặc định đặt `fallbackMcpUrl` trỏ tới `third`; A1 không ghi rõ tắt `fallbackMcpUrl` (hoặc kiểm riêng trường hợp có `fallbackMcpUrl`). Ngoài ra, A1 không nêu rõ `daemon` và `mcp-stdio`, và A8 chưa khẳng định lệnh 3 có gửi `GET /health` (chỉ kiểm 0 `POST` thêm).
  7. **Lệch câu chữ mã thoát cho Node:** A3, A4, A8, A9, A11 gộp chung "mã 20" / "mã 3" / "mã 4" / "mã 0", trong khi `dc-mcp-server.mjs` (và `mcp-stdio`) luôn thoát tiến trình với mã 0 và báo qua JSON-RPC (`FALLBACK_REQUIRED`, `WRONG_PC` / `-32003`, `OUTCOME_UNKNOWN`, `result`).

- **Đề xuất sửa câu chữ (mục 8):**
  - Tách ghi chú đầu mục 8: A1–A13 chạy trên Linux và Windows trong `dkmt (bin và test)` (với ghi chú riêng cho A9 trên Windows cần mock CLI/bundle trong `test_dkmt.py`); A14 tách rõ là phép đo thủ công/sau dựng bản trên môi trường cloud → Desktop (ghi rõ người đo, thời điểm, cách lưu bằng chứng).
  - A1: thêm biến thể hoặc tiền điều kiện `fallbackMcpUrl` rỗng (và ghi chú rõ trường hợp có `fallbackMcpUrl` nếu kiểm), phủ cả `daemon` và `mcp-stdio`, ghi rõ cách đọc kết quả với router MCP (`FALLBACK_REQUIRED` / `OUTCOME_UNKNOWN` / `WRONG_PC`).
  - A8: thêm kiểm tra lệnh 3 có gửi `GET /health` (và không gửi thêm `POST`).
  - A9: nêu rõ cách mock `devtunnel` trên Windows (ví dụ `devtunnel.cmd` hoặc server cloud-bundle nội bộ) trong `test_dkmt.py`, **và** thêm nhánh kiểm 401 vẫn không đổi sau khi refresh (hoặc không refresh được): mã 20 / `FALLBACK_REQUIRED`, 0 `POST`, lý do `http_401` (không phải `host_unreachable`).
  - A10: thu hẹp về `M2 M3` (vì Node không có loopback routing), hoặc bổ sung yêu cầu kiểm tra trường hợp `direct` không bị nhầm là loopback.
  - A11: với cả `mcpReady: false` lẫn `401` có tên máy, khẳng định rõ `host` nhận **đúng 1 `POST /mcp`** (ngoài việc mã thoát giống nền).
  - A13: đòi đoạn mô tả mã `20` (đã nối dòng) chứa đủ ba vế: `host_unreachable`, `chắc chắn chưa thực thi trên máy đích`, và hướng dẫn máy có thể đã tắt / kiểm tra máy trước khi thử RDC.

---

### F5 — `baseline-and-doc-precision` — **P3**

- **Bằng chứng:**
  1. **`spec.md` mục 1 (`nghi 1s`):** `do-nen.txt:10-13` có **4** dòng (`1436 ms`, `543 ms`, `533 ms`, `553 ms`). Đặc tả viết `533–553 ms (n=3)` mà không ghi rõ đã loại lượt đầu kết nối lạnh (`1436 ms`).
  2. **`spec.md` mục 1 (nguồn chứng cứ thô):** hai dòng `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật` không có dữ liệu thô trong `do-nen.txt` hay `treo.py`; hai dòng `node mcp` và `--force-transport devtunnel --timeout 3` có trong `do-nen.txt` nhưng không do `treo.py` sinh ra. Nên ghi rõ nguồn tệp log hoặc nói ngắn gọn là đo bằng lệnh riêng.
  3. **`spec.md` mục 10 (`pham_vi_e`) và mục 6 (`ngoai_pham_vi`):** dòng *"Packet không thuộc Mission đã được duyệt hướng, nên chủ kho duyệt băm (E2)"* gắn nhầm nhãn E2 ("thiếu tài nguyên: chạm trần cứng, máy, quota, quyền") cho quy tắc chờ duyệt băm ngoài Mission của `soan-spec` L7; dòng *"việc riêng sau merge, chủ kho quyết"* ở mục 6 chưa gắn mã E (dù nằm ngoài phạm vi).
  4. **`spec.md` mục 3 (`D3`):** viết `header X-DKMT-Actual-Computer hoặc pc trong thân`, hẹp hơn `check_identity` / `_answer_names` / `askHost` hiện hành (chấp nhận cả `actualPc` tại `""`, `/error`, `/error/data`, `/result/_dkmt`).
  5. **`spec.md` mục 8 (`A13`) vs `soan-spec` L6(b):** nên ghi rõ phép đo `A13` nối dòng trong phạm vi gạch đầu dòng mã `20` (thay vì khớp một dòng thô) để tránh đỏ oan nếu Markdown bị ngắt cột.
  6. **`references/devtunnel.md:151`:** tệp này lặp lại bảng mô tả mã thoát `20` của `dkmt` (hiện ngoài `write_set`). Không bắt buộc chặn merge nhưng nên ghi nhận ở `ngoai_pham_vi` hoặc thêm con trỏ để không lệch dần với `SKILL.md`.

- **Đề xuất sửa câu chữ:** Chỉnh trực tiếp theo 6 điểm nhỏ trên (ghi rõ "bỏ lượt lạnh đầu 1436 ms" ở mục 1; dẫn đúng nguồn cho 2 hàng chưa có trong `do-nen.txt`; đổi nhãn `pham_vi_e` thành "theo `soan-spec` L7 (khối `nang_tran` chờ chủ kho theo E2)"; dẫn `check_identity` / `pc`/`actualPc` ở `D3`; nối dòng trong đoạn ở `A13`; ghi nhận `references/devtunnel.md` ở `ngoai_pham_vi`).

---

## 2. Bảng lớp (Class table)

| `class_slug` | Mức cao nhất còn mở | Finding IDs / biểu hiện | Trạng thái | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `freshness-cache-missing-identity-and-race-contract` | P1 | F1 (5 biểu hiện: thiếu `expected_pc`, `put_idle` bỏ sót SSE/`Connection: close`, race giữa các request song song, lỗi HTTP relay không tên không xóa dấu, chuẩn hóa khóa) | mo | lượt 1 / `9e72107b` | Xác định rõ API & điểm gọi `mark_fresh`/`invalidate` sau `check_identity`/`askHost`, không gắn `put_idle`, khóa chuẩn hóa `(base_url, pc)` và thứ tự thế hệ chống race ở cả Rust và Node | Đối chiếu câu chữ D2/D6/M1/M4 + ca test race/non-`put_idle`/relay-error/`WrongPc` |
| `daemon-reply-timeout-out-of-sync` | P1 | F2 (`daemon.rs` thiếu trong `write_set`, `reply_timeout()` thiếu ngân sách `/health`, `tran_moi` đang là 10 tệp) | mo | lượt 1 / `9e72107b` | Thêm `daemon.rs` vào `write_set`, nâng `tran_moi` lên 11 tệp, bổ sung mục cập nhật `reply_timeout()` kèm unit test | Đối chiếu §4/§5/§7 và phép tính biên `reply_timeout()` trên `timeout_sec` nhỏ |
| `router-parity-and-transport-boundary-gaps` | P2 | F3 (6 biểu hiện: nghĩa `tunnel.loopback`, Node thiếu loopback/`fallbackMcpUrl`, Node gộp hạn connect+read, retry socket cũ `GET /health`, refresh 401 kép, `fallbackMcpUrl` trong D5) | mo | lượt 1 / `9e72107b` | Làm rõ ranh giới từng router trong D4/D5/D7 khớp đúng code hiện hành | Đối chiếu D4/D5/D7 với `router.rs`, `dc-router.py`, `dc-mcp-server.mjs` |
| `acceptance-criteria-unfalsifiable-or-unrunnable` | P1 | F4 (7 biểu hiện: A10 Node xanh giả, A9 thiếu mock Windows, A11 nửa 401 không đổi màu, A13 thiếu ý M6, A14 không chạy CI, thiếu ca `http_401` & tiền điều kiện A1, cách gọi mã thoát MCP) | mo | lượt 1 / `9e72107b` | Sửa §8 để mỗi tiêu chí chạy được đúng nền tảng, có đột biến làm đỏ đúng chính nó, phủ đủ D5/M6 và tách A14 khỏi CI | Rà từng hàng A1–A14 theo L3/L6 và đối chiếu `test_dkmt.py` |
| `baseline-and-doc-precision` | P3 | F5 (6 biểu hiện nhỏ về trình bày số đo, nguồn chứng cứ thô, nhãn L7/E2, câu chữ D3, nối dòng L6(b), `references/devtunnel.md`) | mo | lượt 1 / `9e72107b` | Chuẩn hóa câu chữ và chú thích nguồn | Đọc soát lại mục 1, 3, 6, 8, 10 |

*(Tổng: 5 lớp — 3 P1, 1 P2, 1 P3; 0 P0. Lượt review đầu tiên, không có bảng đối chiếu lượt trước.)*

---

## 3. Những gì đã kiểm và thấy đúng

- **Mốc nền Git:** `git rev-parse HEAD` khớp đúng `9e72107b9b027d2e367b0bed6ae0238a442b4428`.
- **Nguyên nhân gốc ở mục 2 (cả ba router):** Đã xác nhận trong `router.rs:885-924` / `call_mcp_http`, `dc-router.py:2243-2270` / `2405-2428`, `dc-mcp-server.mjs:2412-2462`: cả ba đều gửi thẳng `POST /mcp` mà không hỏi `GET /health` trước, và đều tính hạn đọc `max(base, timeout_ms / 1000 + 15)` với mặc định `65 s` (`main.rs:268`, `mcp_stdio.rs:17`, `dc-router.py:56`, `dc-mcp-server.mjs:43`).
- **Số liệu khớp `do-nen.txt` và `treo.py`:**
  - `rust start_process` (không và có daemon): `rc=4`, `66.3s`, `['POST /mcp HTTP/1.1']` — khớp.
  - `rust read_file`: `rc=20`, `66.3s`, `['POST /mcp HTTP/1.1']` — khớp.
  - `rust --timeout 100`: `rc=4`, `101.1s`, `['POST /mcp HTTP/1.1']` — khớp.
  - `python start_process`: `rc=4`, `65.2s`, `['POST /mcp HTTP/1.1']` — khớp.
  - `node mcp start_process`: `65.1s`, `OUTCOME_UNKNOWN`, `['POST /mcp HTTP/1.1']` — khớp.
  - `rust` / `python` `--force-transport devtunnel --timeout 3`: `rc=4`, `3.2s` / `3.1s`, `['POST /mcp HTTP/1.1']` — khớp.
  - `rust list_devices`: `rc=0`, `3.1s`, `Offline`, `['GET /health HTTP/1.1']` — khớp.
  - `nghi 1s`: 3 lượt ấm là `543 ms`, `533 ms`, `553 ms` (`533–553 ms`, `n=3`) — đúng về giá trị (lưu ý lượt lạnh đầu `1436 ms` nêu ở F5.1).
  - `nghi 30s`: `1520 ms`, `1326 ms`, `1538 ms` (`1326–1538 ms`, `n=3`) — khớp.
- **Hằng số mã nguồn:**
  - `MAX_IDLE_AGE`: `http_pool.rs:20` = `Duration::from_secs(25)` — khớp D2.
  - `HEALTH_RECOVERY_WAIT_MS`: `rust/dkmt-hostd/src/bridge.rs:18` = `1_500` ms — khớp D4.
  - Bản dựng nền: `bin/SHA256SUMS:1` = `# build src-87ee111ffc2c` — khớp mục 1.
  - Lý do phải dựng lại `dkmt-hostd.exe` (mục 4 #4): `scripts/build-rust.sh:17-27` tính `source_sha` trên mọi `.rs`, `.toml`, `.lock`, `.html` dưới `rust/` và truyền `DKMT_BUILD_ID` vào khi dựng cả 3 binary (`scripts/build-release.sh:34-43`) — khớp.
- **Phân lớp review và dòng khai governance:**
  - `review_class: sensitive`: xác nhận qua `ops/lease_publish.py:59-67, 386-409` — các đường dẫn `.agents/skills/dieu-khien-may-tinh/**` không nằm trong `_BANG_LOP`, nên `_tinh_lop_tu_write_set` trả về `sensitive` (fail-closed).
  - Dòng khai đầu tệp (`tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`, `windows: required`) khớp nguyên văn với `.claude/skills/soan-spec/SKILL.md` §3 và `ADR-0069` Q1.
  - Khối `nang_tran` (mục 5) có đủ 4 trường theo `ADR-0053` (`ai_nang: CHUA_CO`, `can_cu`, `tran_cu`, `tran_moi`), không tự nhận thẩm quyền chưa có.
  - `.claude/skills/dieu-khien-may-tinh/SKILL.md:30` chỉ trỏ về bảng mã thoát ở `.agents/skills/dieu-khien-may-tinh/SKILL.md`, nên không cần nằm trong `write_set`.
  - `.github/workflows/dkmt-bin.yml:9-14` đã có path filter `.agents/skills/dieu-khien-may-tinh/**`, nên không cần sửa.
  - `SKILL.md:27` hiện đúng là một dòng mã `20` chứa `chắc chắn chưa thực thi trên máy đích` và 0 lần xuất hiện `host_unreachable` (khớp nền A13).
  - `main.rs` và `mcp_stdio.rs` đều đi qua `execute_call` / `call_nearest` → `call_primary` (và `mcp_stdio.rs:312` đã định dạng `PreExec` thành `FALLBACK_REQUIRED`), nên không nhất thiết phải sửa hai tệp này.
  - `ADR-0069` Q3 chỉ thay `nang_tran` trên bốn trục của Q2, không thay trần kích thước `ADR-0053`, nên `luat_dung` dòng 2 (vượt `tran_moi` dừng hỏi chủ kho theo E2) không mâu thuẫn `ADR-0069`.
  - `hinh_dang_ke_thua: khong_ap_dung` đúng (không phải packet khắc phục).
  - Đường `gzip` resend trong `call_mcp_http` (`router.rs:347-370`) chỉ gửi lại sau khi chính hostd trả `400/415` kèm `executed: false` — an toàn, không phá bảo đảm mã 20.
  - `A4` (`WRONG_PC` với mọi dạng trong `FORMS`) được `ask` / `_ask` / `askHost` xử lý nhất quán khi áp vào `GET /health`.
  - `A12` khớp cơ chế `scripts/build-release.sh --check` trong `.github/workflows/dkmt-bin.yml:32`.

---

## 4. Những gì chưa đo được

- **Ba phép đo git OID land của `ADR-0053` (`8ab10079...`) và `ADR-0055` (`d2e3052d...`):** clone trong môi trường review là shallow (952 commit, gốc ở `9ecf0323...`), không chứa hai OID lịch sử này nên `git cat-file` báo không tìm thấy đối tượng (nội dung chuỗi khớp với `.claude/skills/soan-spec/SKILL.md` §3).
- **Hai dòng đo thật trong mục 1:** `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật, từ cloud, kết nối mới` không có log thô đi kèm trong `do-nen.txt` hoặc `treo.py`, và môi trường review không được liên lạc máy khác.
- **Nội dung Issue #1895 và lệnh `ai-dang-giu`:** không truy cập mạng để đọc `nguon_cap_viec` trên GitHub Issue #1895 hay xác minh `NGƯỜI_GIỮ 0` trên cả 10 đường dẫn tại thời điểm hiện tại.
- **Hành vi thực tế của relay Microsoft devtunnel khi máy tắt / ngủ / mất mạng:** chưa bắt gói tin và chưa đo thực tế; chỉ kiểm trên mã nguồn và script giả lập `treo.py`.
- **Chưa chạy `test_dkmt.py`, `cargo test`, `build-release.sh`:** phiên chỉ đọc và chỉ review đặc tả (chưa có mã thay đổi).

KET_LUAN: request_changes

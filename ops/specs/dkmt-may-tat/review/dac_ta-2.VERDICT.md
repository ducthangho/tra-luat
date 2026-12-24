Dưới đây là kết quả review độc lập lượt 2 cho đặc tả **`dkmt-may-tat` r2** (Issue #1895) trên commit nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`, áp dụng `ADR-0060` và `ADR-0068`. Không tệp nào trong kho bị sửa; không chạy agent hay liên lạc máy khác.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F1** (`freshness-cache-missing-identity-and-race-contract`, P1 ở r1) — **ĐÃ VÁ THẬT**
  - Thiếu `expected_pc` / ghi dấu trước `check_identity`: r2 định nghĩa rõ **Có tên** ở đầu mục 3 (`spec2.md:60-62`), quy định dấu ghi **sau** phép kiểm danh tính trong `D2` (`spec2.md:67`), và gán `M1` cho cả `router.rs`, `http_pool.rs`.
  - Gắn với `put_idle`: `D2` ghi rõ *"không gắn với việc giữ lại kết nối"*.
  - Race giữa các yêu cầu song song: `D2` bổ sung quy tắc *"Câu trả lời của một yêu cầu **bắt đầu trước** lần xóa dấu gần nhất (D6) thì không được ghi dấu lại"*, có unit test `A7` và test tích hợp `A15` trên cả `mcp-stdio` (`WORKERS = 8` ở `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs:20`) và router Node. *(Lưu ý về độ phân giải đồng hồ `Date.now()` được tách thành P3 `N3`.)*
  - Lỗi HTTP không có tên từ relay không xóa dấu: `D6` (`spec2.md:71`) mở rộng thành *"hết hạn, đứt kết nối, thân hỏng, sai máy, hoặc trang lỗi của relay"*; `A8` kiểm cả hết hạn lẫn 502 không có tên.
  - Chuẩn hóa khóa URL: đã xác minh cả ba router đều cắt dấu `/` cuối khi nạp URL (`rust/common/basics.rs:315`, `scripts/dc-router.py:162`, `scripts/dc-mcp-server.mjs:437`); `D2` chốt khóa là địa chỉ gốc (không kèm `/health`, `/mcp`) cộng tên máy trong cấu hình. Lệch chữ hoa/thường tên máy nếu có chỉ dẫn tới hỏi `/health` thêm một lần (fail-safe).

- **F2** (`daemon-reply-timeout-out-of-sync`, P1 ở r1) — **ĐÃ VÁ THẬT**
  - `daemon.rs` đã được thêm vào `write_set` (mục 4 #7); `tran_moi` nâng lên `12 tệp / 450 dòng thêm` (mục 5); bổ sung `D9` (`spec2.md:74`), `M8` (mục 7) và unit test `A16` (`spec2.md:159`).
  - Đối chiếu số đo trên cặp `(5, 30)` của `A16`: công thức cũ ở `daemon.rs:70-87` cho `3 * 35 + 45 + 15 = 165 s`, nhỏ hơn tổng thực tế (`0.75 + 35` loopback + `2 * 35` `/health` + `2 * 35` primary + `35` fallback + `36` token refresh = `246.75 s`), nên `A16` bắt được lỗi cũ và hai đột biến nêu trong bảng. *(Sai lệch chú thích `15 s` của `daemon.rs:71` so với `cloud.rs:19` = `10 s` và cách diễn đạt `A16` tách thành P3 `N2`.)*

- **F3** (`router-parity-and-transport-boundary-gaps`, P2 ở r1) — **VÁ SINH LỖI MỚI**
  - Bốn biểu hiện đã vá thật: (1) `D7` phân biệt loopback bằng cờ `tunnel.loopback` (`config.rs:61`, `dc-router.py:413`), không bằng `127.0.0.1`; (2) `D7` ghi rõ Node không có loopback và `fallbackMcpUrl`; (5) `D8` và `A9c` giới hạn tối đa một lần làm mới token **do 401** trên cả hai bước; (6) `D5` mô tả đúng đường `PreExec` đi qua `fallbackMcpUrl` trước khi trả mã 20.
  - Một biểu hiện vá dở + một khe hở ranh giới mới (giữ mở dưới `F3`): `D4` (`spec2.md:69`) nói dùng `min(5 s, hạn gọi)` với `--timeout`, `DKMT_CALL_TIMEOUT_MS` và không theo `timeout_ms`, nhưng `mcp_stdio.rs` vẫn **không** nằm trong `write_set` (vi phạm `soan-spec` L2 — xem `F3` dưới đây); đồng thời cả ba hàm `relay_refused_token` hiện tại chỉ kiểm thiếu header `X-DKMT-Actual-Computer` thay vì kiểm **Có tên** cả ở thân JSON.
  - **Sinh lỗi mới (`N1`):** r2 thêm câu *"Lần hỏi luôn mở kết nối mới nên không có lượt gửi lại do kết nối cũ hỏng"* vào `D4` (`spec2.md:69`), khiến `force_fresh = true` hiện hành đóng luôn socket (`Connection: close`, không trả vào pool) và mâu thuẫn trực tiếp với ngưỡng `≤ 0,8 s` ở ô nghỉ 30 s của `A14` (`spec2.md:157`).

- **F4** (`acceptance-criteria-unfalsifiable-or-unrunnable`, P1 ở r1) — **ĐÃ VÁ THẬT**
  - `A10` thu hẹp về `M2 M3`, kiểm `mã 0, 0 GET /health và một POST ở cổng loopback`.
  - `A9` ghi rõ `Chỉ Linux` (khớp `test_dkmt.py:216-220`) và bổ sung `A9b` (chạy cả Windows với `DKMT_DISABLE_TOKEN_AUTOREFRESH=1`) kiểm nhánh `http_401`.
  - `A11` khẳng định `host nhận đúng một POST` cho cả `mcpReady: false` và 401 có tên, nên đột biến *"đòi `/health` phải là 200"* làm đỏ thật.
  - `A13` nối dòng trong đoạn mô tả mã `20` ở cả `SKILL.md` và `references/devtunnel.md`, kiểm đủ `host_unreachable`, `máy có thể đã tắt`, `kiểm tra máy trước khi thử` và giữ `chắc chắn chưa thực thi trên máy đích` trong `SKILL.md`.
  - `A14` tách rõ khỏi CI (đo tay, nêu người đo, thời điểm, nơi lưu số thô, trạng thái `chưa đo`), đổi `10%` thành `100 ms` với `n ≥ 20`. *(Mâu thuẫn ngưỡng ô 30 s với `D4` được theo dõi ở `N1`.)*
  - Phần đầu mục 8 ghi rõ *"Ca nào không nói tới `fallbackMcpUrl` thì để trống nó"*, ánh xạ kết quả JSON-RPC của router MCP (`FALLBACK_REQUIRED`/`WRONG_PC`/`OUTCOME_UNKNOWN`), và `A1` phủ đủ `Rust không daemon, Rust qua daemon, mcp-stdio, Python, Node`; `A8` khẳng định lệnh 3 gửi thêm một `GET /health` và 0 `POST`.

- **F5** (`baseline-and-doc-precision`, P3 ở r1) — **ĐÃ VÁ THẬT**
  - Mục 1 ghi rõ `(n=3, bỏ lượt đầu 1436 ms vì phải mở kết nối)` khớp `do-nen.txt:10-13`.
  - Hai dòng chưa có log thô được đánh dấu `(không lưu log)` và giải thích ở đầu mục 1.
  - Mục 10 tách rõ chờ duyệt băm theo `soan-spec` L7 và khối `nang_tran` chờ chủ kho theo E2; mục 6 bỏ câu *"chủ kho quyết"* không gắn mã.
  - Định nghĩa **Có tên** (đầu mục 3) bao quát `check_identity`, `_answer_names`, `askHost` (`X-DKMT-Actual-Computer`, `pc`, `actualPc`).
  - `A13` áp đúng `soan-spec` L6(b) (nối dòng theo đoạn).
  - `references/devtunnel.md` đã đưa vào `write_set` (#6), `M6` và `A13`.

---

## Các phát hiện (Findings)

### F3 — `router-parity-and-transport-boundary-gaps` — **P2** *(còn mở từ r1)*

- **Bằng chứng:**
  1. **Thiếu `mcp_stdio.rs` trong `write_set` (vi phạm `soan-spec` L2 và làm sai `D4` ở `mcp-stdio`):**
     - `spec2.md:69` (`D4`): *"Không theo `timeout_ms`; hạn gọi (`--timeout`, `DKMT_CALL_TIMEOUT_MS`) nhỏ hơn 5 s thì dùng số nhỏ hơn."*
     - Trong mã Rust, `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs:274-291` là nơi **duy nhất** đọc `DKMT_CALL_TIMEOUT_MS`, và nó chỉ truyền giá trị đã gộp `secs(effective_timeout(base_sec, raw_args))` vào `call_nearest` (`router.rs:935`). Hàm `call_primary` (`router.rs:885`) và `call_nearest` (`router.rs:935`) không nhận `base_sec` riêng; `main.rs` và `router.rs` cũng không đọc `DKMT_CALL_TIMEOUT_MS`.
     - Khi `DKMT_CALL_TIMEOUT_MS=1000` và gọi `start_process` kèm `timeout_ms: 120000` trên `mcp-stdio`, `read` truyền vào `call_nearest` là `135 s` nên `router.rs` không thể biết `base_sec = 1 s` để cắt `/health` xuống `1 s` (sẽ chờ `5 s`). Nếu sửa chữ ký `call_nearest` / `call_primary` thì bắt buộc phải sửa `mcp_stdio.rs`, hiện **không** có trong mục 4 (`write_set`).
  2. **`relay_refused_token` hiện chỉ kiểm header, lệch định nghĩa "Có tên" của `D3`/`D8`:**
     - `spec2.md:60-62` định nghĩa **Có tên** gồm header `X-DKMT-Actual-Computer`, `pc` hoặc `actualPc` trong thân; `D3` nói `/health` có tên mã HTTP nào cũng gửi lệnh; `D8` nói *"401 của relay (không có tên)"*.
     - Thực tế cả ba router đều chỉ kiểm thiếu header: `router.rs:233` (`status == 401 && !headers.contains_key("x-dkmt-actual-computer")`), `scripts/dc-router.py:2052-2054` (`status == 401 and PC_HEADER not in resp_headers`), và `scripts/dc-mcp-server.mjs:2443` (`res.status === 401 && !res.headers['x-dkmt-actual-computer']`). Nếu executor gọi lại hàm này trước khi kiểm `!pc.is_empty()`, một câu trả lời 401 chỉ mang `pc`/`actualPc` trong thân JSON sẽ bị coi nhầm là 401 của relay (gây làm mới token hoặc dừng `http_401` thay vì gửi `POST /mcp` theo `D3`).

- **Đề xuất sửa câu chữ:**
  - Thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs` vào `write_set` (mục 4), nâng `tran_moi` lên `13 tệp / 450 dòng thêm` (mục 5), và ghi rõ ở `M2` truyền `base_sec` (hoặc `health_read = min(5 s, base_sec)`) từ `mcp_stdio.rs` vào `call_nearest` / `call_primary` (bổ sung ca kiểm `DKMT_CALL_TIMEOUT_MS < 5000` kèm `timeout_ms: 120000` cho `mcp-stdio` và Node nếu cần).
  - Trong `D8`, ghi rõ: *"401 của relay ở lần hỏi được nhận biết bằng `status == 401` **và không có tên** (cả header `X-DKMT-Actual-Computer` lẫn `pc`/`actualPc` trong thân đều rỗng); không chỉ kiểm thiếu header."*

---

### N1 — `force-fresh-closes-socket-breaks-a14-budget` — **P2**

- **Bằng chứng:**
  - `spec2.md:69` (`D4`): *"Lần hỏi luôn mở kết nối mới nên không có lượt gửi lại do kết nối cũ hỏng."*
  - `spec2.md:157` (`A14`): *"nghỉ 30 s, không chậm hơn quá 0,8 s."*
  - `spec2.md` mục 1 (số đo nền của chính đặc tả): *"`GET /health` tới máy đang bật, từ cloud, kết nối mới (không lưu log): Desktop 1,4 s"*; `do-nen.txt:10-16`: `get_file_info` ấm = `533–553 ms`, lượt lạnh đầu = `1436 ms`, sau nghỉ 30 s = `1326–1538 ms` (tức riêng bước mở kết nối TCP+TLS từ cloud tới Desktop đã tốn khoảng **0,8–1,0 s**).
  - Trong mã nguồn hiện hành:
    - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:524,561,685,727`: bật `force_fresh` không chỉ bỏ qua socket nhàn rỗi (`line 524`), mà còn gửi **`Connection: close`** (`line 561`), đặt `conn_close = force_fresh || ...` (`line 685`), nên **không** gọi `self.put_idle(...)` (`line 727`).
    - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1380,1585`: bật `forceFresh` gửi `Connection: close` và truyền `attachRequest(false)` (tắt keep-alive).
  - Hệ quả: nếu làm đúng câu chữ `D4` bằng cơ chế `force_fresh` hiện có, sau khi nghỉ 30 s router phải mở **hai** kết nối TCP+TLS lạnh liên tiếp (một cho `GET /health` rồi đóng, một mới tinh cho `POST /mcp`), tốn thêm ~0,9–1,4 s so với nền (vượt ngưỡng `0,8 s` của `A14`). Điều này cũng đi ngược nhận định trong `D2` (*"chỉ lệnh đằng nào cũng phải mở kết nối mới mới tốn thêm vòng hỏi"*).

- **Đề xuất sửa câu chữ (`D4`, `M1`, `A14`):**
  - Đổi `D4` thành: *"Lần hỏi không lấy kết nối cũ trong pool và không tự gửi lại do kết nối cũ hỏng, nhưng vẫn giữ `Connection: keep-alive` để khi `/health` thành công, lệnh `POST /mcp` ngay sau đó dùng lại chính kết nối vừa mở (chỉ mở một kết nối TCP+TLS thay vì hai)."* (Tách cờ `no_pool_take` / `no_stale_retry` khỏi `Connection: close` ở `http_pool.rs` và `dc-mcp-server.mjs`.)
  - Nếu cố ý muốn đóng kết nối sau `/health`, phải nâng ngưỡng ô nghỉ 30 s của `A14` cho khớp hai lần bắt tay TCP+TLS và ghi rõ chi phí này ở `D4` / `ngoai_pham_vi`.

---

### N2 — `daemon-timeout-budget-wording-and-source-drift` — **P3**

- **Bằng chứng:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/daemon.rs:71` chú thích *"CLI token (8 s) twice, one bundle download (15 s) and a dead proxy"* (`REFRESH_AND_PROXY = 45.0`), trong khi thực tế `rust/dkmt-router/src/cloud.rs:19` đặt `TOTAL_TIMEOUT: Duration = Duration::from_secs(10)` (và `config.rs:36` đặt `TOKEN_CMD_TIMEOUT = 8 s`). Hai lần gọi `try_auto_refresh_tunnel_token` thật sự có trần `2 × (8 + 10) = 36 s` (không phải `2 × (8 + 15) = 46 s` như chú thích cũ).
  - Ngoài ra `call_nearest` có thêm `PORT_OWNER_LIMIT = 0.75 s` (`config.rs:190`), và nhánh proxy cooldown trong `http_pool.rs:826-841` có thể thử cả `direct` lẫn `proxy` trong một lần mở kết nối.
  - `spec2.md:159` (`A16`) viết *"lớn hơn tổng các bước kê ở D9, cộng hạn thật của từng bước"*, dễ đọc thành cộng hai lần.

- **Đề xuất sửa câu chữ (`D9`, `A16`):**
  - Ghi rõ trong `D9` tính `PORT_OWNER_LIMIT` (0,75 s) cho bước loopback, `2 × (8 s + 10 s) = 36 s` cho hai lần lấy token theo `config.rs:36` và `cloud.rs:19`, và cập nhật chú thích cũ ở `daemon.rs:71`.
  - Đổi `A16` thành: *"`reply_timeout()` lớn hơn tổng hạn thật của các bước kê ở D9"*.

---

### N3 — `freshness-race-clock-granularity` — **P3**

- **Bằng chứng:**
  - `spec2.md:67` (`D2`): *"Câu trả lời của một yêu cầu **bắt đầu trước** lần xóa dấu gần nhất (D6) thì không được ghi dấu lại."*
  - Nếu cài đặt ở `dc-mcp-server.mjs` dùng `Date.now()` (độ phân giải 1 ms, đồng hồ tường không đơn điệu) và so nghiêm ngặt `started < cleared_at`, hai sự kiện trong cùng một millisecond trên loopback (hoặc khi đồng hồ lùi nhẹ) sẽ cho phép câu trả lời cũ ghi đè lại dấu vừa xóa.

- **Đề xuất sửa câu chữ (`D2`):**
  - Thêm một câu ngắn: *"So thứ tự bằng bộ đếm thế hệ đơn điệu (tăng mỗi lần xóa dấu theo D6) thay vì chỉ so đồng hồ tường để tránh trùng mốc millisecond."*

---

### N4 — `spec-list-omits-a9b-a9c` — **P3**

- **Bằng chứng:**
  - `spec2.md:136` viết: *"A1–A13, A15 và A16 chạy trên Linux và Windows trong workflow `dkmt (bin và test)`, trừ chỗ ghi khác; A14 đo tay."* Danh sách này bỏ sót `A9b` và `A9c` dù cả hai đều có dòng trong bảng ngay bên dưới (và từng dòng đều ghi rõ phạm vi hệ điều hành).

- **Đề xuất sửa câu chữ:**
  - Đổi thành *"A1–A13 (gồm A9b, A9c), A15 và A16 chạy trên Linux và Windows trong workflow `dkmt (bin và test)`, trừ chỗ ghi khác; A14 đo tay."*

---

## Bảng lớp (Class table)

| `class_slug` | Mức cao nhất còn mở | Finding IDs / biểu hiện | Trạng thái | Nguồn lượt / SHA | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `freshness-cache-missing-identity-and-race-contract` | — | F1 (5 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Ghi dấu sau `check_identity`/`askHost`, không gắn `put_idle`, khóa chuẩn hóa `(base_url, pc)`, chặn phản hồi cũ, xóa dấu khi lỗi relay | Đã kiểm câu chữ `D2`, `D6`, `M1`, `A7`, `A8`, `A15` |
| `daemon-reply-timeout-out-of-sync` | — | F2 (`daemon.rs`, `tran_moi`, `reply_timeout()`) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Đưa `daemon.rs` vào `write_set`, nâng `tran_moi`, thêm `D9`/`M8`/`A16` | Đã kiểm §4, §5, §7, §8 và phép tính biên `(5, 30)` |
| `router-parity-and-transport-boundary-gaps` | P2 | F3 (2 biểu hiện còn mở: thiếu `mcp_stdio.rs` cho `DKMT_CALL_TIMEOUT_MS` của `D4`; `relay_refused_token` chỉ kiểm header lệch **Có tên**) | mo | lượt 1–2 / `9e72107b` | Thêm `mcp_stdio.rs` vào `write_set` + `tran_moi` 13 tệp; làm rõ `D8` dùng định nghĩa **Có tên** | Đối chiếu `D4`/`D8`/`M2`/`write_set` với `mcp_stdio.rs:274-291`, `router.rs:233`, `dc-router.py:2052`, `dc-mcp-server.mjs:2443` |
| `acceptance-criteria-unfalsifiable-or-unrunnable` | — | F4 (7 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Tách `A14` khỏi CI, thu hẹp `A10`, bổ sung `A9b`/`A9c`, siết `A11`/`A13`/`A8` và định nghĩa JSON-RPC | Đã rà đủ `A1`–`A16` theo L3/L6 và đối chiếu `test_dkmt.py` |
| `baseline-and-doc-precision` | — | F5 (6 biểu hiện ở r1) | dong | lượt 1 / `9e72107b` → xác nhận đóng lượt 2 | Ghi rõ lượt lạnh, đánh dấu không lưu log, sửa nhãn L7/E2, dẫn `actualPc`, nối dòng `A13`, thêm `devtunnel.md` | Đã đối chiếu §1, §3, §6, §8, §10 với `do-nen.txt` |
| `force-fresh-closes-socket-breaks-a14-budget` | P2 | N1 (`D4` mở kết nối mới đóng socket vs ô nghỉ 30 s `≤ 0,8 s` của `A14` và số đo `1,4 s` ở mục 1) | mo | lượt 2 / `9e72107b` | Tách "không lấy socket cũ / không retry" khỏi `Connection: close` để `POST /mcp` tái dùng socket `/health` (hoặc nâng ngưỡng `A14`) | Kiểm `D4`/`M1`/`A14` khớp `http_pool.rs:524,561,685,727` và `dc-mcp-server.mjs:1380,1585` |
| `daemon-timeout-budget-wording-and-source-drift` | P3 | N2 (chú thích `daemon.rs:71` `15 s` vs `cloud.rs:19` `10 s`, thiếu `PORT_OWNER_LIMIT` `0.75 s`, câu chữ `A16`) | mo | lượt 2 / `9e72107b` | Neo số giây theo hằng số thật và sửa câu chữ `A16` | So `D9`/`A16` với `config.rs:36,190` và `cloud.rs:19` |
| `freshness-race-clock-granularity` | P3 | N3 (`D2` chưa nêu bộ đếm thế hệ đơn điệu tránh trùng mốc ms trên `Date.now()`) | mo | lượt 2 / `9e72107b` | Dùng bộ đếm thế hệ đơn điệu thay vì chỉ so đồng hồ tường | Rà `D2` |
| `spec-list-omits-a9b-a9c` | P3 | N4 (câu mở đầu mục 8 bỏ sót `A9b`, `A9c`) | mo | lượt 2 / `9e72107b` | Ghi rõ `A1–A13 (gồm A9b, A9c)` | Rà đầu mục 8 |

*(Tổng: 9 lớp — 5 đóng từ lượt 1, 4 còn mở: 2 P2 [`F3`, `N1`], 2 P3 mới + 1 P3 [`N2`, `N3`, `N4`]; 0 P0, 0 P1.)*

---

## Những gì đã kiểm và thấy đúng

- **Số liệu mục 1 khớp `do-nen.txt` và `treo.py`:** mọi hàng có log (`rust start_process` không/có daemon `rc=4 66.3s`, `read_file` `rc=20 66.3s`, `--timeout 100` `rc=4 101.1s`, `python` `rc=4 65.2s`, `node mcp` `65.1s OUTCOME_UNKNOWN`, `--force-transport devtunnel --timeout 3` `rc=4 3.2s/3.1s`, `list_devices` `3.1s Offline`, `nghi 1s` 3 lượt ấm `533–553 ms` bỏ lượt lạnh `1436 ms`, `nghi 30s` `1326–1538 ms`) đều khớp byte.
- **Nguyên nhân gốc ở mục 2 (cả ba router):** `router.rs:885-924`, `dc-router.py:2243-2270` / `2405-2428`, `dc-mcp-server.mjs:2412-2462` đều gửi thẳng `POST /mcp` mà không hỏi `GET /health` trước; mặc định hạn đọc `65 s` hoặc `timeout_ms/1000 + 15 s`.
- **Hằng số mã nguồn:** `MAX_IDLE_AGE = 25 s` (`http_pool.rs:20`); `HEALTH_RECOVERY_WAIT_MS = 1_500 ms` (`rust/dkmt-hostd/src/bridge.rs:18`); `bin/SHA256SUMS:1` là `# build src-87ee111ffc2c`; `build-release.sh` dựng cả `dkmt-hostd.exe` vì `source_sha` tính trên cả `rust/`.
- **Đảm bảo mã 20 nghĩa là chưa gửi lệnh:** với các đường `call` không daemon, `call` qua daemon, `mcp-stdio`, `dc-router.py`, `dc-mcp-server.mjs`, `gzip` resend (`400/415` kèm `executed: false`), `stale-socket retry`, `--force-transport devtunnel` (mã 10) và `fallbackMcpUrl` (`PreExec` → fallback, `PostSend` → mã 4 cho lệnh có tác dụng phụ), không có đường nào theo `D1–D9` gửi `POST /mcp` khi bước kiểm `/health` thất bại hoặc gửi lặp lệnh có tác dụng phụ.
- **Tập tệp không cần sửa thêm (ngoài `mcp_stdio.rs` nêu ở `F3`):** `.claude/skills/dieu-khien-may-tinh/SKILL.md` chỉ trỏ về tệp chính ở `.agents/`; `main.rs` gọi `execute_call` / `try_execute_via_daemon` không đổi chữ ký; `.github/workflows/dkmt-bin.yml` đã theo dõi `.agents/skills/dieu-khien-may-tinh/**`; `config.rs` đã có sẵn `loopback: bool`.
- **Tương thích test cũ trong `test_dkmt.py`:** thêm mô tả mã `20` ở `SKILL.md:27` và `references/devtunnel.md:151` không vi phạm `docs_name_one_entry_point` (`test_dkmt.py:947-961`) hay `loopback_is_described_once_and_matches_the_code` (`test_dkmt.py:964-974`).
- **Hiệu lực ADR & thẩm quyền:** `tran_loi_goi_codex`, `tran_kich_thuoc_sensitive`, `tran_dung_som: ADR-0069`, `windows: required`, `review_class: sensitive`, khối `nang_tran` (`ai_nang: CHUA_CO`, `tran_cu: 6 tệp / 450 dòng thêm`), `pham_vi_e` (tách L7 và E2) và `hinh_dang_ke_thua: khong_ap_dung` đều nhất quán, không tự nhận thẩm quyền chưa cấp. `nang_tran` ở mục 5 chỉ xin trần kích thước `ADR-0053`, không chạm bốn trục của `ADR-0069` Q2.

---

## Những gì chưa đo được

- **Hai dòng đo thật đánh dấu `(không lưu log)` trong mục 1:** `ASUS đã tắt thật, gọi từ Desktop` và `GET /health tới máy đang bật, từ cloud, kết nối mới` không có log thô đi kèm và phiên review không được liên lạc máy khác.
- **OID land lịch sử của `ADR-0053` (`8ab10079...`) và `ADR-0055` (`d2e3052d...`):** không chạy lại phép đo non-shallow từ môi trường chỉ đọc này (chuỗi khai khớp `.claude/skills/soan-spec/SKILL.md` §3).
- **Nội dung Issue #1895 và `ai-dang-giu` trên đủ 12 đường dẫn:** không truy cập mạng để xác minh hiện trạng kho GitHub và lease.
- **Hành vi thực tế của relay Microsoft devtunnel khi máy tắt/ngủ/mất mạng:** chưa bắt gói tin; chỉ kiểm trên mã nguồn và kết quả giả lập `do-nen.txt`.
- **Chưa chạy `test_dkmt.py`, `cargo test`, `build-release.sh`:** chưa có mã triển khai và phiên review chỉ đọc.

KET_LUAN: request_changes

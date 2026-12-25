VERDICT: approve

- **Commit đã review:** `44d6cbdba9b1de2c67c0f1b44c0138206df2b9e6` (nền: `a6d0703c9f6c1a91d37314a58c23de15d9cdfa58`)
- **Đối tượng:** `dkmt-hostd-tu-phuc-hoi` r2 (Issue #1907), review mã lượt 1 theo `IN/r2.md`, `IN/ma-diff.patch`, `IN/verdict-dac-ta-2.md`, `IN/dot-bien.py`, `IN/dot-bien-py.py` và mã trong clone tại `.agents/skills/dieu-khien-may-tinh/`.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc; không chạy lệnh terminal, không ghi/sửa tệp).

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dung-ban-cu-truoc-khi-co-ban-moi` | `start` và `refresh-token` không dừng host đang chạy khi chưa thấy một DC mới bắt tay được với đúng gói `supervise` sẽ dùng; mọi nhánh lỗi, `--force` và khe đua giữa mở thử và lần đọc lại giữ nguyên host cũ | 11 | — | `dong` | null |
| `bao-khoe-gia` | `mcpReady` chỉ `true` khi DC trả lời gần đây; khi im, lệnh mới bị từ chối trước khi gửi (`executed: false`, `stage: "bridge_init"`) và không giết DC sớm; tới mức hỏng thì thay đúng một lần; không đua/bế tắc giữa luồng nhịp, luồng đọc, `retire`, `close`, `drain`, `FileGuard`; đếm nhịp theo `gen_id` | 14 | — | `dong` | null |
| `ro-ri-tien-trinh-luong-va-bi-mat` | DC mở thử luôn được đóng trên mọi nhánh kể cả khi luồng khởi động còn chạy; luồng nhịp thoát; luồng gửi `ping` không chất đống; thông báo lỗi không lộ secret | 7 | F01 | `mo` | P3 |
| `canh-qua-thua` | Tác vụ canh chạy 30 phút một lần (`/SC MINUTE /MO 30`), JSON xuất `IntervalMin: 30`, tài liệu khớp mã và không còn `HOURLY`/`IntervalH`/`6 giờ`/`sáu giờ` ở chỗ đổi | 4 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Các ca T1–T19 của §6 đo đúng vế đặc tả đòi, đỏ đúng lý do, không chập chờn trên máy chậm, không rò tiến trình; công cụ đột biến không báo đạt oan; sửa `g21` và 3 P3 `#1913` không làm yếu bất biến | 24 | F02 | `mo` | P3 |
| `pham-vi-va-trinh-bay` | Phạm vi nằm trong 10 tệp `write_set`, không vượt trần 450 dòng thêm, chú thích và tài liệu khớp mã | 8 | — | `dong` | null |

Không mở thêm lớp mới vì cả hai finding đều nằm đúng cơ chế của hai lớp trên.

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đây là lượt review **mã** đầu tiên (`doi_chieu: []` trong bản ghi JSON).

Riêng **F07 (P3)** của verdict đặc tả lượt 2 (`IN/verdict-dac-ta-2.md:62-75`) — **đã xử lý đủ cả 3 ý**:
1. **Kiểm `last_error` trực tiếp trong T9:** `bridge.rs:1427` kiểm `(br.health_snapshot().3.as_str(), br.current_gen()) == ("", Some(1))`. Khi DC đã trả lời lại (`silence()` là `None`), `health_snapshot().3` chính là `lock(&self.last_error).clone()` (`bridge.rs:499-505,602`), nên đột biến ghi câu im vào `self.last_error` chắc chắn làm đỏ T9.
2. **Chế độ lỗi `tools/list` ở DC giả cho T4b:** `bridge.rs:1189` bổ sung `if (m.method === mode) return m.method === 'initialize' || console.log(JSON.stringify({ jsonrpc: '2.0', id: m.id, error: 'broken, key hush-hush' }));`, được `a_try_leaves_no_process` dùng ở `supervisor.rs:2455`.
3. **Đọc kết quả trước `close()` và `join` luồng khởi động trong `try_desktop_commander` (T4c):** `bridge.rs:1144-1156` nhận `let done = rx.recv_timeout(limit);` **trước** khi gọi `bridge.close();`, rồi `let _ = starting.join();` trước khi trả `done`. Nhờ đó `last_error` không bị ghi đè thành `"Bridge shutting down"` và luồng khởi động luôn kết thúc (kể cả khi `close()` chạy lúc `child` chưa lưu vào `state`) trước khi hàm trả về.

## Chi tiết finding

### F01 — P3 — `ro-ri-tien-trinh-luong-va-bi-mat`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:517-527` (phối hợp với `bridge.rs:365-375` và `bridge.rs:845-847`).
- **Cơ chế hỏng:** `DesktopCommanderBridge::beat` sinh một luồng OS mới (`thread::spawn`) mỗi khi `ask == true` (`!self.waiting`) để ghi `ping` vào `link.stdin`, nhưng **không** có cờ giới hạn "đang có một luồng gửi `ping` cho đời `link` này". Khi ống `stdin` đầy/bị chặn và đồng thời `stdout` vẫn nhả ít nhất 1 byte trong mỗi nhịp 15 giây, `heard(gen_id)` xoá `waiting = false, missed = 0`, khiến nhịp sau tiếp tục sinh thêm luồng mới bị kẹt trên `lock(&stdin)` hoặc `write_all` mà không bao giờ đạt `DEAD_BEATS` (40).
  - *Trạng thái đầu:* DC đời `gen_id` đang chạy; một lệnh ghi lớn (hoặc `ping` trước đó) đang kẹt trong `write_all` giữ `lock(&link.stdin)` vì DC ngừng/chưa kịp đọc `stdin`, trong khi `stdout` vẫn đẩy dữ liệu đều đặn (ví dụ đầu ra luồng từ tiến trình con đang chạy).
  - *Thứ tự việc:* (1) luồng đọc nhận ≥1 byte ở `bridge.rs:845-847` → `Pulse::heard` đặt `(waiting, missed) = (false, 0)`; (2) nhịp kế tiếp ở `bridge.rs:516` trả `ask = true`; (3) `bridge.rs:521-525` gọi `thread::spawn` → luồng mới kẹt ở `lock(&stdin)`; (4) lặp lại vô hạn mỗi 15 giây (240 luồng/giờ, mỗi luồng giữ `Arc<Mutex<Option<ChildStdin>>>` và `line`).
  - *Mức độ P3:* Trên DC Node.js thực tế, tình huống đồng thời `stdin` bị chặn cứng nhưng `stdout` vẫn chảy suốt nhiều giờ là hiếm gặp; khi DC treo vòng lặp sự kiện thì `stdout` cũng im và `DEAD_BEATS` thay DC sau ~10 phút. Dù vậy đây vẫn là rò rỉ luồng không giới hạn trong đúng bất biến của lớp.
- **Bằng chứng:**
  - `bridge.rs:517-527` (`if ask { ... thread::spawn(move || { if let Some(ref mut sin) = *lock(&stdin) { let _ = sin.write_all(...); } }); }`, không có cờ `pinging`).
  - `bridge.rs:365-375` (`Pulse::beat` cho phép `ask = true` ngay khi `!self.waiting`; `Pulse::heard` đặt `(self.waiting, self.missed) = (false, 0)`).
  - `bridge.rs:845-847` (mọi lần `rdr.read` được byte đều gọi `heard(gen_id)`).
- **Đề xuất vá cả lớp (kèm ca + đột biến khoá cả lớp):**
  - Thêm `pinging: Arc<AtomicBool>` vào `ChildLink` (hoặc trạng thái `ping_in_flight: bool` theo `gen_id`). Trong `beat()`, chỉ `thread::spawn` khi `link.pinging.compare_exchange(false, true, Ordering::SeqCst, Ordering::SeqCst).is_ok()`, và hạ cờ bằng một RAII `Drop` guard khi luồng gửi thoát. Như vậy mỗi đời DC có **tối đa 1** luồng gửi `ping` đang tồn tại dù `stdin` kẹt và `stdout` vẫn chảy liên tục.
  - *Ca khoá cả lớp:* DC giả vừa tạm dừng `stdin` vừa nhả byte `stdout` định kỳ; chặn `lock(&stdin)` bằng một luồng ghi đầy ống, gọi `beat()` 20 lần xen kẽ `heard(gen_id)`, kiểm bộ đếm `#[cfg(test)]` số luồng gửi `ping` đồng thời luôn `<= 1` (*đột biến:* bỏ `compare_exchange` → bộ đếm vọt lên 20).

### F02 — P3 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`
- **Vị trí:**
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:1495-1500` (T13);
  - `IN/dot-bien.py:13,19,48-55`;
  - `IN/dot-bien-py.py:1-13`.
- **Cơ chế hỏng (gộp các lỗ hổng cùng cơ chế "kiểm tra hoặc đột biến có thể xanh/đạt oan"):**
  1. **Phép quét tĩnh T13 hẹp hơn phần mã bộ đếm nhịp:** `bridge.rs:1496` cắt chuỗi từ `struct Pulse {` tới `struct ChildProcessState {`, nên chỉ quét `Pulse` (`beat`, `heard`, `silence`) mà **không** quét `DesktopCommanderBridge::beat` (`bridge.rs:508-535`), `watch` (`bridge.rs:537-555`) hay `health_snapshot` (`bridge.rs:499-505`). Nếu ai thêm nhánh đọc `Instant::now()` / `elapsed()` ở `DesktopCommanderBridge::beat` hoặc `health_snapshot`, T13 vẫn xanh.
  2. **`IN/dot-bien.py` không chạy baseline chưa đột biến trước:** `lam()` (`IN/dot-bien.py:42-57`) chạy thẳng các đột biến trên bản sao. Nếu môi trường lỗi (thiếu `node`, sai toolchain `cargo +1.83.0`) hoặc ca vốn đỏ sẵn, mọi đột biến trỏ tới ca đó đều bị tính là `GIET` (báo đạt oan).
  3. **`IN/dot-bien.py` chỉ soi regex `test \S*<ca>\S* \.\.\. FAILED`, không kiểm đúng vế đo / dòng panic:** ở dòng 54, `loi` chỉ được in ra để người đọc tự nhìn, không đối chiếu lý do đỏ. Với các hàm gộp nhiều ca (`a_new_bridge_is_tried` gộp T1/T1b/T1c/T3/T5/T5b/T5c; `a_silent_child` gộp T6–T9; `a_child_that_stays_silent` gộp T10/T16), một lỗi tình cờ ở assertion khác hoặc timeout/panic ngoài dự kiến vẫn được đếm `GIET`.
  4. **Đột biến lệch ý ở `IN/dot-bien.py`:**
     - `T1c-supervise-tu-tim` (`IN/dot-bien.py:13`) không chỉ mô phỏng `supervise` tự tìm lại mà còn để nguyên lời gọi `io.try_dc` thứ hai ở dòng sau, nên gọi `try_dc` hai lần (lần hai với `dc_entry` rỗng, lần đầu với `secret` rỗng) và gọi `spawn_bridge` với `""`.
     - `T4-khong-dong` (`IN/dot-bien.py:19`) dùng `std::mem::forget(Arc::clone(&bridge))`, làm rò tiến trình `node` thật (`setInterval` giữ sống) trong lượt chạy đột biến (và chỉ có 1 đột biến vì `bridge.close()` là một lối thoát chung cho cả T4a/T4b/T4c).
  5. **`IN/dot-bien-py.py` không tự khẳng định kết quả:** đã chạy bản gốc `goc` trước và cô lập `--only docs:watchdog` (tốt), nhưng chỉ in `returncode` và dòng đầu `stdout`, không `assert` rằng đột biến phải khác 0 vì đúng assertion (còn `T18-ngat-dong(xanh)` phải bằng 0).
  6. *(Ghi chú nhỏ cùng lớp, không tự đứng thành finding):* `bridge.rs:1485` (T12) dùng `lock(&stdin).as_mut().unwrap()` có thể panic nếu luồng ghi bị lập lịch trễ sau khi `retire` đã `take()` `stdin` (biên an toàn ~820 ms nên rất khó xảy ra); `supervisor.rs:2462-2464` (T4c) chủ đích bỏ qua kiểm PID nếu máy chậm chưa kịp ghi `dc.js.pid` trong 1 giây.
- **Đề xuất vá cả lớp (kèm ca + đột biến khoá cả lớp):**
  - Mở rộng phép quét tĩnh của T13 bao phủ cả `health_snapshot`, `DesktopCommanderBridge::beat` và `watch` (chỉ trừ `#[cfg(test)]` nếu cần), kèm một đột biến đặt `Instant::now().elapsed()` trong `DesktopCommanderBridge::beat`.
  - Trong bộ đột biến (`dot-bien.py`, `dot-bien-py.py`): chạy **bắt buộc** 1 lượt baseline chưa đột biến (đỏ là dừng toàn bộ, không chấm `GIET`); đối chiếu chuỗi panic/dòng assertion mong đợi của từng đột biến; sửa `T1c-supervise-tu-tim` chỉ đổi đối số `dc_entry` truyền vào `spawn_bridge` (không gọi `try_dc` hai lần); dọn tiến trình `node` con sau `T4-khong-dong` (ví dụ ghi PID ra tệp và `kill` ở `finally`); thêm `assert` mã thoát và thông điệp lỗi trong `dot-bien-py.py`.

## Đã kiểm và sạch

- **`dung-ban-cu-truoc-khi-co-ban-moi` (cả lớp):**
  - `main.rs:137-139` nạp `DKMT_DC_ENTRY` vào `o.host.dc_entry`; `refresh_token` (`supervisor.rs:1459`) chuyển tiếp `dc_entry: opts.dc_entry.clone()`; `start` (`supervisor.rs:1252-1263`) chốt gói một lần qua `io.dc_entry`, ghi lại `opts.dc_entry = p.to_string_lossy().into_owned()` rồi dùng chính chuỗi đó cho cả `io.try_dc` và `io.spawn_bridge` (`supervisor.rs:281-287` truyền qua `DKMT_DC_ENTRY`).
  - Mở thử đứng **trước** lần đọc lại `read_state`, `setup.check(&now)?` và `stop_bridge` (`supervisor.rs:1264-1269`), giữ nguyên số phép so `#1902`.
  - `opts.force` không bỏ bước chốt gói hay mở thử (`supervisor.rs:1255-1263`). Khi không có cầu nối cũ còn sống (`!tried`), bỏ mở thử; nếu bản đọc lại bất ngờ thấy cầu nối mới sống (`!tried && bridge_runs(io, now.mcp_pid)`), trả lỗi và không dừng nó (`supervisor.rs:1266-1268`).
  - Khi gói thiếu hoặc mở thử lỗi, trả lỗi kèm `"{why}; the host (PID {}) keeps running"` trước mọi thao tác ghi trạng thái, `/shutdown`, `kill` tunnel hay `spawn_bridge`.
  - `try_desktop_commander` (`bridge.rs:1144-1156`) dùng `INIT_TIMEOUT_MS = 60_000` (không bị ảnh hưởng bởi `call_timeout_ms = 0`), truyền `vec![secret.to_string()]` để `sanitize` che secret (`T2b`), bắt `done` trước `bridge.close()` và `join()` luồng khởi động trên mọi nhánh. *(Ghi chú nhỏ: nếu luồng khởi động panic thì `RecvTimeoutError::Disconnected` sẽ hiện thông báo hết hạn `"did not start within ..."` — thực tế khó xảy ra vì `lock()` chịu poison.)*
  - Khi `reusable == false` do DC im, `cmd_start` và `refresh-token` vẫn mở thử trước; nếu đạt thì `/shutdown` vẫn trả 409 khi không có `--force`.

- **`bao-khoe-gia` (cả lớp):**
  - Đếm nhịp khớp §2.2: sau bắt tay `(gen_id, waiting, missed) = (link.gen_id, false, 0)` (`bridge.rs:929`); 3 nhịp hụt (`missed = 3`, ~45–60 s) trả `silence = Some("Desktop Commander has not answered for 45 s")`; 39 nhịp hụt vẫn giữ đời cũ; nhịp hụt 40 (`missed = 40`, ~10 phút) gọi `retire` đúng `link.gen_id` rồi `ensure_ready()` (`bridge.rs:531-533`).
  - `waiting` và `missed` cùng nằm dưới `pulse: Mutex<Pulse>` gắn với `gen_id`; byte đến muộn của đời cũ bị bỏ qua (`bridge.rs:373-375`). Thứ tự khoá nhất quán: `state` trước `pulse` ở `beat()` và `handshake()`; `health_snapshot()` và `call_tool()` không giữ `state` khi khoá `pulse`; `retire`/`ensure_ready` gọi sau khi đã nhả cả `state` và `pulse`.
  - Luồng nhịp giữ `Weak<DesktopCommanderBridge>` (`bridge.rs:544`) và thoát khi `bridge.upgrade()` là `None` hoặc `state` không còn mang `link.gen_id` (gồm cả `close()`).
  - `health_payload` (`http_server.rs:409-429`) và `list_devices` (`http_server.rs:367-370`, `bridge.rs:620-629`) tách hai câu hỏi: `wait_for_ready_with_timeout` vẫn hỏi `status_snapshot().0` nên trả ngay khi DC còn sống (không chờ 1,5 s, không giết DC sớm); `health_snapshot()` trả `mcpReady: false`, `ok: true`, `lastError` tính động từ `pulse.silence()` (không ghi vào `self.last_error`), `list_devices` báo `Degraded (MCP not ready)`.
  - `call_tool` (`bridge.rs:1081-1086`) từ chối trước khi gửi với `executed: false, stage: "bridge_init"`. Trong `FileGuard::run` (`fileguard.rs:793-813`), lỗi `ExecutedFlag::False` xoá tệp tạm (nếu có), nhả khoá và không đánh dấu `late`.
  - `list_sessions` (`bridge.rs:1109`) không bỏ qua vì im, nên `shut_down` (`http_server.rs:495-512`) trả 409 và mở lại cổng khi DC treo.
  - `ping` lấy `id` từ `next_id` và không chèn vào `pending.waiting`/`pending.late`, nên câu trả lời bị bỏ qua êm ở `handle_child_line` (`bridge.rs:1012-1025`).

- **`canh-qua-thua` (cả lớp):**
  - `scripts/devtunnel-host.ps1:894` đổi sang `'/SC', 'MINUTE', '/MO', '30'`; dòng 913 đổi sang `IntervalMin = 30`. Thiết lập pin, tên tác vụ và cơ chế rút gọn lệnh dài (`:876-907`) giữ nguyên.
  - `references/devtunnel.md:157` đổi thành `mỗi 30 phút`; toàn tệp (165 dòng) không còn `6 giờ` hay `sáu giờ`.
  - `references/devtunnel.md:51` mô tả đúng thời gian mở thử (10–60 giây), hành vi `--force`, ngưỡng im 45 giây và thay sau 10 phút.

- **Đánh giá phép so mới của `g21_waits_for_the_end_of_the_host` (`supervisor.rs:3188-3189`):**
  - Cũ: `EXIT_WAIT >= 2 * (close + LEAVE_LIMIT)`. Với `CLOSE_GRACE = 5 s`, `LEAVE_LIMIT = 2 s`, `EXIT_WAIT = 21 s`, khi Desktop bận khiến `close = 11,1 s`, vế phải là `26,2 s > 21 s` dù thực tế `close + LEAVE_LIMIT = 13,1 s` vẫn nằm gọn trong `21 s` (nhân đôi hệ số dự phòng hai lần).
  - Mới: `EXIT_WAIT >= 2 * (CLOSE_GRACE + LEAVE_LIMIT) && EXIT_WAIT >= close + LEAVE_LIMIT`. Vế đầu giữ nguyên biên an toàn `2x` trên hằng số cấu hình (`21 >= 14`); vế sau khoá đúng bất biến *"hạn chờ host thoát phải phủ lần đóng dài nhất đo được"* (`21 >= close + 2`). Không làm yếu bất biến chính; chỉ có duy nhất một khe hẹp lý thuyết là nếu có một `sleep` cứng ẩn ngoài `CLOSE_GRACE` đẩy `close` lên khoảng `12–19 s` trên máy rảnh thì vế sau vẫn xanh thay vì đỏ như phép nhân đôi cũ.

- **Đánh giá ba P3 của packet #1913 trong `scripts/test_dkmt.py`:**
  - `run_within` (`scripts/test_dkmt.py:244-254`): dùng luồng đọc `daemon=True` + `reader.join(limit)` + `p.kill()`, tránh treo vô hạn trên Windows khi tiến trình nền giữ ống `stdout`. Mọi chỗ gọi (`test_dkmt.py:624,636,889`) không truyền `stderr=subprocess.PIPE`, nên không có bế tắc ống `stderr`. (Ghi chú nhỏ: không `p.wait()` sau `p.kill()` trên nhánh timeout — vô hại trong script kiểm thử.)
  - `hidden_console` (`test_dkmt.py:643-647`): dùng lại `seen` từ một câu trả lời `far.status()` (`seen.update(far.status()) or seen["running"]`), hết gọi lặp và hết đua giữa hai lần hỏi `status`.
  - `far_cases` (`test_dkmt.py:634-639`): chuyển `daemon start` vào trong `try:` và khẳng định `p.returncode == 0`, nên `finally:` luôn đóng `far` và chạy `daemon stop` kể cả khi khởi động lỗi.

- **`pham-vi-va-trinh-bay`:**
  - Trong `IN/ma-diff.patch` (không gồm `bin/`), đúng 6 tệp thuộc `write_set` §4 (`references/devtunnel.md`, `bridge.rs`, `http_server.rs`, `supervisor.rs`, `devtunnel-host.ps1`, `test_dkmt.py`), tổng **445 dòng thêm** (`2 + 285 + 23 + 99 + 2 + 34 = 445`, sát và nằm trong trần **450**).
  - Chú thích khớp mã (chỉ lưu ý nhỏ: doc comment `supervisor.rs:2405` ghi `T1 to T3, T5 and T5b`, thực tế hàm còn kiểm luôn `T1b`, `T1c` và `T5c`).

## Không đo được

- Phiên review chỉ đọc, không chạy lệnh terminal nên không tự xác minh:
  - SHA-256 thực tế của `IN/r2.md` (`758e583bdd0c303628cc1c779920817050af99eab6921fcf1f4445bf0ebbfb39`).
  - Danh sách đầy đủ tệp thay đổi giữa `a6d0703c9f6c1a91d37314a58c23de15d9cdfa58` và `44d6cbdba9b1de2c67c0f1b44c0138206df2b9e6`, nội dung và băm của 4 tệp `bin/` (`SHA256SUMS`, `dkmt-router`, `dkmt-router.exe`, `dkmt-hostd.exe`) và `T19` (`dkmt-bin.yml` / `bin:matches_its_sums`).
  - Mọi kết quả chạy test và cổng chung: `python scripts/tl.py --selftest`, `test_dkmt.py` (Linux/Windows), `cargo test --locked` (kể cả 10 lượt liên tiếp trên ASUS và 10 lượt trên Desktop), `git diff --check`, `python .claude/dev/packet_loop.py doctrine-scan --root .`.
  - Kết quả chạy thực tế của `IN/dot-bien.py` và `IN/dot-bien-py.py` (chỉ soát mã công cụ).
  - Đo tay (a) và (b) của §6 trên ASUS/Desktop.
  - Các mục đã xếp ngoài phạm vi (§5) hoặc chưa đo được (§11) trong `IN/r2.md`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-tu-phuc-hoi",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "44d6cbdba9b1de2c67c0f1b44c0138206df2b9e6",
  "luc": "2026-12-25T11:02:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "ro-ri-tien-trinh-luong-va-bi-mat",
      "muc": "P3"
    },
    {
      "id": "F02",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "bao-khoe-gia",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ro-ri-tien-trinh-luong-va-bi-mat",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "canh-qua-thua",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "pham-vi-va-trinh-bay",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: approve

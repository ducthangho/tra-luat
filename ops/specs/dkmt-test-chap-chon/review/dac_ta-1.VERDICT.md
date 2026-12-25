VERDICT: changes_requested

- **Đối tượng:** `IN/r1.md` (`dkmt-test-chap-chon` r1, Issue #1912)
- **Băm đặc tả như được giao:** `396a3956d71a56f5073ab29ee0aad61513de39ba342aaf55bedf7e014568963f` *(lưu ý: phiên review chỉ đọc, không chạy lệnh terminal nên tôi không tự tính lại băm này)*
- **Nền đối chiếu:** clone tại `e4e626012c7ea4af1cd2e88fef5d88cfe78e646c`; `IN/ban-thu.patch`, `IN/dot-bien.py`, `IN/va-cham.py`, `IN/may-cham.sh`, `IN/ma-1895-luot-4.md`

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào trong `test_dkmt.py` (nền lẫn sau bản vá thử) đỏ chỉ vì máy chậm (sleep cố định, hạn thời gian ngắn không phải điều cần đo, đua thứ tự, đồng hồ không đơn điệu) | 18 (mọi `sleep`/`time.time`/`time.monotonic`/hạn/chờ luồng trong `test_dkmt.py` và `IN/ban-thu.patch`) | `F02` | `mo` | `P2` |
| `dung-cong-da-nha` | Không ca nào lấy cổng rồi nhả cho máy chủ hoặc router khác dùng, hay gọi vào cổng đã đóng có thể bị ca/lượt khác chiếm (cùng lượt, nhiều lượt song song, Linux lẫn Windows) | 7 (`Host`, `RawPort`, `Far`, `dead=True`, `Rig.start`, `shutdown_needs_the_secret`, `unsure_means_no` + `IN/va-cham.py`) | `F01` | `mo` | `P2` |
| `loi-cau-hinh-bao-sai` | Mọi lỗi cấu hình đi qua `sayHello`/`_say_hello` mang kiểu/cờ cấu trúc và việc đổi kiểu không làm đổi hành vi ngoài câu báo (đường gửi lệnh, dự phòng, khởi động, `list_devices`/`doctor`) | 10 (5 hàm kiểm cấu hình + `sayHello` + `handleRequest` + `handleListDevices` Node; `_say_hello` + `_call_primary` + `_call_mcp_http` + `main` Python) | `F03` | `mo` | `P2` |
| `ca-test-mat-rang` | Mọi ca sau sửa vẫn bắt được lỗi cũ, `PRELOAD` không thay quá tay làm mù lỗi, và đủ 13 đột biến trong `IN/dot-bien.py` đỏ đúng lý do đặc thù | 17 (`PRELOAD` TLS + đồng hồ, `stray`, chọn `.mjs`, `py:wrong_setting`, đủ 13 đột biến trong `IN/dot-bien.py`) | `F04` | `mo` | `P3` |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai trần (`ADR-0053`, `ADR-0055`, `ADR-0069`), đủ L1–L7 của `soan-spec`, `write_set` chính xác, thứ tự #1900/#1902/#1907 và số liệu nhất quán | 12 (4 dòng khai, YAML đầu, L1–L7, `write_set`, `ngoai_pham_vi`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`) | `F05` | `mo` | `P3` |

*(0 P0, 0 P1, 3 P2 mở: `F01`, `F02`, `F03`; 2 P3 mở: `F04`, `F05`. Không cần mở lớp mới vì mọi cơ chế hỏng đều nằm gọn trong năm lớp đã giao.)*

---

## Chi tiết finding

### F01 — `P2` — `dung-cong-da-nha`
- **Chỗ trong đặc tả:** `IN/r1.md:70` (M2), `IN/r1.md:86-87` (S4), `IN/r1.md:115` (A4).
- **Cơ chế hỏng:** `closed_port()` trong `IN/ban-thu.patch` vẫn **bind rồi đóng socket ngay** và chỉ giữ danh sách `TAKEN` **trong bộ nhớ của một tiến trình**, trong khi A4 chạy **ba lượt trọn bộ `test_dkmt.py` cùng lúc** trên Linux. Ba tiến trình không chia sẻ `TAKEN`, nên cổng trong `20000..31999` vừa bị lượt A nhả hoàn toàn có thể được lượt B chọn lại qua `closed_port()`. Ngoài ra `Rig.start` và `shutdown_needs_the_secret` vẫn chịu cửa sổ TOCTOU giữa lúc `closed_port()` nhả cổng và lúc `dkmt-hostd` gọi `TcpListener::bind`.
- **Kịch bản hỏng cụ thể:**
  1. **Trạng thái đầu:** ba lượt `test_dkmt.py` chạy song song theo A4 trên Linux; mỗi lượt có tập `TAKEN` rỗng riêng.
  2. **Thứ tự việc:**
     - (a) Lượt A chạy `py:dead_port`: `closed_port()` bind cổng `P` trong `20000..31999`, đóng socket, ghi `P` vào `TAKEN` cục bộ và `dkmt-host-state.json`. Lượt B chạy `hostd:shutdown_needs_the_secret` (`--allow-no-secret`): `closed_port()` chọn trúng `P`, đóng socket rồi mở `dkmt-hostd bridge --allow-no-secret --port P`. Router của lượt A hỏi `_port_owner(P)` thấy đúng tên máy hiện tại (`PC`), gọi `POST /mcp` và nhận `200 OK` vì `--allow-no-secret`.
     - (b) Hoặc lượt A và lượt B cùng gọi `Rig.start()` / `shutdown_needs_the_secret` và nhận cùng cổng `P` trước khi `dkmt-hostd` kịp bind.
  3. **Kết quả sai:** ở (a), `dead_port` đi qua `loopback` thay vì `devtunnel` (`AssertionError`); ở (b), tiến trình `dkmt-hostd` thứ hai thoát `rc=1` với `Failed binding 127.0.0.1:<P>` (`Address already in use`). `IN/va-cham.py:32` không phát hiện được lỗi này vì nó chỉ dựng va chạm khi `low <= port <= high`.
- **Bằng chứng:**
  - `IN/ban-thu.patch` hunk `@@ -59,6 +60,35 @@` (`TAKEN, TAKEN_LOCK = set(), threading.Lock()`, `with socket.socket() as s: ... s.bind(("127.0.0.1", port))`, trả `port` sau khi đóng `s`).
  - `IN/ban-thu.patch` hunk `@@ -209,11 +239,9 @@` (`dead=True` dùng `closed_port()`), hunk `@@ -765,10 +838,8 @@` (`Rig.start`), hunk `@@ -918,8 +1004,7 @@` (`shutdown_needs_the_secret`).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:703` (`TcpListener::bind(("127.0.0.1", cfg.port))`).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs:133-135` (`start` từ chối `--port 0`, chỉ nhận `1..=65535`) và `main.rs:188` (`bridge` nhận `--port 0`).
- **Đề xuất vá cả lớp:**
  - Với `dead=True`: giữ mở một socket TCP đã `bind(("127.0.0.1", 0))` **nhưng không gọi `listen()`** trong suốt vòng đời `run_case` (đóng trong `finally`). Cổng này không thể bị tiến trình khác hay bộ cấp cổng tự động chiếm trên cả Linux lẫn Windows, và kết nối vào bị từ chối ngay (`ECONNREFUSED`/`WSAECONNREFUSED`).
  - Với `shutdown_needs_the_secret`: truyền `--port 0` cho `dkmt-hostd bridge` (`main.rs:188`) và đọc cổng thật từ dòng JSON `listening` (`http_server.rs:716-727`) thay vì đóng socket trước khi chạy.
  - Với `Rig.start` (vì `main.rs:133-135` chưa cho `--port 0` và `rust/` ngoài phạm vi): dùng tệp khoá theo cổng liên tiến trình (ví dụ dưới `tempfile.gettempdir()`) hoặc vòng thử lại khi `dkmt-hostd start` báo `Failed binding 127.0.0.1:<port>` do đụng cổng.
  - **Ca + đột biến khoá cả lớp:** thêm ca/công cụ chạy song song hai tiến trình kiểm tra `dead=True` không bị `bridge --allow-no-secret` hay `Rig.start` chiếm cùng cổng (và cập nhật `IN/va-cham.py` không bỏ qua khi `port < low`); đột biến quay lại bind-rồi-đóng với `TAKEN` trong RAM phải đỏ.

### F02 — `P2` — `test-phu-thuoc-toc-do-may`
- **Chỗ trong đặc tả:** `IN/r1.md:69` (M1), `IN/r1.md:84-85` (S3), `IN/r1.md:88` (S5), `IN/r1.md:90-91` (S7), `IN/r1.md:99-105` (bảng "Chỗ còn đo theo giờ, giữ có chủ ý").
- **Cơ chế hỏng:** đặc tả nói đã chuyển sang chờ theo điều kiện và đã kê hết các chỗ đo theo giờ giữ có chủ ý, nhưng vẫn còn **chỗ đua giờ mới do chính bản vá sinh ra** và **chỗ chờ ngắn cũ bị bỏ sót**, không nằm trong bảng giữ có chủ ý:
  1. **`hostd:only_one_drain_and_reading_is_refused` (mới sinh ở S3):** sau `held.unlink()`, lệnh kiểm mới `wait_until(lambda: "DKMT_REFUSED DRAINING" in r.call("read_process_output", pid=1), ...)` phải lọt vào cửa sổ **1,5 giây** cố định của `SLOW` trong `fake_dc`.
  2. **`hostd:shutdown_needs_the_secret` (bỏ sót):** vòng `for _ in range(100): ... time.sleep(0.05)` chỉ chờ tối đa **5 giây** để `dkmt-hostd bridge` lên cổng; quá 5 giây biến `status` chưa gán nên nổ `UnboundLocalError`.
  3. **`Rig.children_gone()` (bỏ sót):** dùng đồng hồ tường `time.time() + 5` (không đơn điệu, chỉ 5 giây) thay vì `wait_until`.
  4. **Ba biên giờ mỏng trên tải nặng (A4 chạy 3 lượt song song):**
     - `node-mcp:far:limit`: `say(wait=0.5)` rồi đòi `2 < len({port}) <= 8`; nếu Node/OS khựng > 0,5 s giữa chừng khi đẩy lô 10 request, các socket keep-alive `lifo` đầu tiên kịp tái dùng nên `len <= 2` (đỏ oan) hoặc dưới đột biến `khong_tra_gioi_han` không vượt 8 (lọt lỗi).
     - `node-mcp:far:heard_for_25_s`: cộng `at = 22000` vào đồng hồ thật đang chạy `now()`, chỉ còn biên **3 giây** cho trọn lượt `at = 0` + ghi tệp `clock` + gửi lượt kế; chậm > 3 s sẽ gửi thêm `health` và đỏ oan.
     - `far_cases.lost_answer`: đặt `timeout=2` s cho cả lượt đầu tiên (`ok`), nên nếu lượt 1 chậm > 2 s sẽ trả 20/4 thay vì 0.
- **Kịch bản hỏng cụ thể:**
  1. **Trạng thái đầu:** chạy `hostd:only_one_drain_and_reading_is_refused` dưới tải cao (3 lượt song song theo A4), `fake_dc` dùng `SLOW` cố định 1500 ms (`bridge.rs:1066`).
  2. **Thứ tự việc:** ca gọi `held.unlink()` → lệnh `echo` kết thúc → `drain.seal()` chuyển sang `GateMode::Sealed` và gọi `list_sessions` (ngủ 1,5 s) → tiến trình Python/mạng cục bộ bị khựng > 1,5 s trước khi `r.call("read_process_output", pid=1)` tới host → `list_sessions` trả xong, `shut_down()` trả 200 và `slot.0.leave()` thoát `dkmt-hostd`.
  3. **Kết quả sai:** `r.call("read_process_output", pid=1)` ném `URLError`/`ConnectionRefusedError` (lỗi `OSError` không được `wait_until` bắt) làm đỏ ca. Tương tự, `shutdown_needs_the_secret` quá 5 s ném `UnboundLocalError`; `heard_for_25_s` trễ > 3 s đỏ tại `(22000, ...)`. *(Đáng chú ý: `IN/dot-bien.py:31` đã vô tình dựa vào chính cú văng `URLError` này qua chuỗi con `"Error"`.)*
- **Bằng chứng:**
  - `IN/ban-thu.patch` hunk `@@ -865,20 +941,23 @@` (`held.unlink()` rồi `wait_until(... read_process_output ...)`), `@@ -563,7 +628,7 @@` (`2 < len({port}) <= 8` với `say(wait=0.5)`), `@@ -517,8 +568,21 @@` (`performance.now = () => now() + ...` và `(22000, "tool")`).
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:1066` (`if (t === 'SLOW') return setTimeout(() => say(m.id, 'No active sessions'), 1500);`).
  - `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:924-931` (`range(100)` × `0.05` s và `assert status == 403`), `test_dkmt.py:790-795` (`time.time() + 5`), `test_dkmt.py:551-554` (`timeout=2`), `test_dkmt.py:563-566` (`say(wait=0.5)`).
  - `IN/r1.md:99-105` (không liệt kê `SLOW`, `shutdown_needs_the_secret`, `children_gone`, `heard_for_25_s` biên 3 s, `lost_answer` `timeout=2`).
- **Đề xuất vá cả lớp:**
  - Thay `range(100)`/`time.sleep(0.05)` ở `shutdown_needs_the_secret` và `time.time() + 5` ở `Rig.children_gone()` bằng `wait_until` (đơn điệu, hạn 60 s).
  - Với `only_one_drain_and_reading_is_refused`: không cần chạm `rust/`; trong `test_dkmt.py` (khi chép `fake_dc` ra `dc.js` ở `Rig.__init__`), thay chuỗi `SLOW` 1500 ms thành chờ `until_gone` một tệp cờ (ví dụ `dc.js.sessions.hold`) rồi mới trả `No active sessions`, để ca kiểm `read_process_output` bị từ chối ở `GateMode::Sealed` rồi tự nhả cờ.
  - Với `heard_for_25_s`: để `PRELOAD` trả thẳng mốc `clock` (hoặc trừ mốc thời gian lúc hoàn tất lượt 1) thay vì cộng vào `now()` đang chạy, xoá hẳn độ trôi 3 s.
  - Với `far:limit`: dùng rào đồng bộ trong `Far` (giữ kết nối tới khi đủ số kết nối đồng thời hoặc quá hạn an toàn) thay vì `say(wait=0.5)`.
  - Với `lost_answer`: tăng `timeout` (hoặc tách kiểm lượt 1) và ghi rõ trong bảng §4 nếu vẫn giữ.
  - **Ca + đột biến khoá cả lớp:** mở rộng `IN/may-cham.sh` để làm chậm cả lúc khởi động `bridge`, ngay sau `held.unlink()`, và giữa hai bước của `heard_for_25_s`; cả bộ `hostd:`/`far:` phải xanh, còn đột biến `van_doc_khi_da_dong` phải đỏ đúng thông điệp `"reading is not refused"` (thay vì `URLError`).

### F03 — `P2` — `loi-cau-hinh-bao-sai`
- **Chỗ trong đặc tả:** `IN/r1.md:89` (S6), `IN/r1.md:93-94` (đoạn *"Hành vi đổi ở hai router..."*).
- **Cơ chế hỏng:** `IN/r1.md:93-94` khẳng định:
  > *"Hành vi đổi ở hai router chỉ có câu báo lỗi khi cấu hình sai. Lệnh vẫn chưa được gửi, vẫn đi đường dự phòng như trước (`pre_exec`); câu báo nói thẳng cấu hình sai thay vì đoán máy đích tắt."*
  **Khẳng định này sai với router Python (`dc-router.py`).** Khi `_say_hello` cho `IdentityConfigError` đi qua (`raise`), lỗi không trở về `_call_primary` dưới dạng `(why, "pre_exec")` mà bay thẳng lên `main()` và thoát mã `2` (`EXIT_IDENTITY_ERROR`), **không** đi đường dự phòng (`fallbackMcpUrl` hay thoát mã `20` `FALLBACK_REQUIRED`) như trước. Hành vi này cũng lệch với Node (Node gắn `dkmtStage: 'pre_exec'` nên vẫn trả `FALLBACK_REQUIRED`) và lệch với chính `_call_mcp_http` của Python (`dc-router.py:2236-2239` bắt `IdentityConfigError` và trả `stage="pre_exec"`).
  *(Ghi chú thêm ở Node: trước bản vá, nếu `validateEndpointUrl`/`chooseProxy` ném `Error('Invalid ...')` trực tiếp bên ngoài `new Promise` trong `httpRequestOnce`, `dkmtStage` không được gắn nên `handleRequest` ở `dc-mcp-server.mjs:2739` rơi về `'post_send'` (`OUTCOME_UNKNOWN`), không phải `'pre_exec'`; `ConfigError` đổi nó sang `'pre_exec'` — tốt hơn nhưng khác lời mô tả "như trước (`pre_exec`)".)*
- **Kịch bản hỏng cụ thể:**
  1. **Trạng thái đầu:** gọi `dc-router.py call start_process ... --device ME` ở chế độ `auto`, thiết bị ở xa (`loopback` rỗng), có cấu hình `fallbackMcpUrl` (hoặc bên gọi mong mã `20` `FALLBACK_REQUIRED`).
  2. **Thứ tự việc:** `_request_health` bên trong `_say_hello` (`dc-router.py:2092-2105`) ném `IdentityConfigError` (ví dụ cấu hình đổi hoặc lỗi proxy/URL trên nhánh `/health`).
  3. **Kết quả sai (trái đặc tả `r1.md:93-94`):** trước bản vá, `_say_hello` bắt ở `except Exception`, trả `("host_unreachable: ...", renewed)` → `_call_primary` trả `stage="pre_exec"` → `run_call` gọi dự phòng hoặc thoát `20`. Theo S6 và `IN/ban-thu.patch`, `except IdentityConfigError: raise` thoát khỏi `_say_hello` → `_call_primary` (`dc-router.py:2279`) → `run_call` → `main()` (`dc-router.py:3009-3012`), in `Identity/argument error: ...` ra `stderr` và thoát **`2`**, **không gọi dự phòng**.
- **Bằng chứng:**
  - `IN/r1.md:89,93-94`.
  - `IN/ban-thu.patch` hunk `@@ -2099,6 +2099,8 @@` (`except IdentityConfigError: raise`).
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2236-2239` (`_call_mcp_http` trả `stage="pre_exec"`), `dc-router.py:2276-2281` (`_call_primary` gọi `_validate_proxy_for_url` rồi `_say_hello`), `dc-router.py:3009-3012` (`main` trả `EXIT_IDENTITY_ERROR`).
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:403-405` (mới), `dc-mcp-server.mjs:1755`, `dc-mcp-server.mjs:2739`.
- **Đề xuất vá cả lớp:** chốt **một** hợp đồng thống nhất cho lỗi cấu hình ở S6 và đoạn `r1.md:93-94`:
  - **Phương án A (giữ `raise` theo #1895 F03 và `_validate_proxy_for_url`):** sửa đặc tả nói thẳng Python `_say_hello` đổi từ `pre_exec` (mã `20`/dự phòng) sang thoát mã `2` (`EXIT_IDENTITY_ERROR`), không đi dự phòng; và quyết định rõ Node có giữ `pre_exec` (`FALLBACK_REQUIRED`) hay thống nhất trả `Configuration error`.
  - **Phương án B (giữ nguyên hành vi đi dự phòng `pre_exec` như `r1.md:93-94` viết):** ở Python `_say_hello`, bắt `IdentityConfigError` và trả `(str(exc), renewed)` (không bọc `host_unreachable`), đồng nhất với `_call_mcp_http:2236-2239` và Node `ConfigError`.
  - **Ca + đột biến khoá cả lớp:** ca `py:wrong_setting` phải đi qua `run_call`/CLI (không chỉ gọi riêng `_say_hello` bằng `runpy`) để khoá đồng thời câu báo (không có `host_unreachable`) lẫn mã thoát/hành vi dự phòng đã chốt (`2` hoặc `20`).

### F04 — `P3` — `ca-test-mat-rang`
- **Chỗ trong đặc tả:** `IN/r1.md:114` (A3), `IN/dot-bien.py:24,31-33`, `IN/ban-thu.patch` hunk `@@ -1122,6 +1207,18 @@`.
- **Cơ chế hỏng:** một số mẫu kiểm lý do đỏ trong `IN/dot-bien.py` quá rộng nên có thể chấp nhận sai lý do, và còn một khe hở đột biến nhỏ:
  1. `van_doc_khi_da_dong` (`IN/dot-bien.py:31`) và `hai_lan_dong` (`IN/dot-bien.py:32`) chỉ khớp chuỗi `"Error"` (khớp hầu hết ngoại lệ Python: `URLError`, `KeyError`, `TypeError`, `PermissionError`, `AssertionError`).
  2. `ep_dung_van_cho` (`IN/dot-bien.py:33`) chỉ khớp `"stop"`, chuỗi luôn có mặt trong tuple lệnh `('stop', '--force')` do `Rig.run` in ra kể cả khi lỗi vì lý do khác.
  3. `khong_tra_gioi_han` (`IN/dot-bien.py:24`) chỉ khớp `"AssertionError"`, chưa xác nhận thông điệp liên quan tới số cổng vượt `8`.
  4. Chưa có đột biến bỏ `dkmtStage = 'pre_exec'` khỏi `ConfigError` trong `dc-mcp-server.mjs`.
  5. `py:wrong_setting` chỉ gọi thẳng `_say_hello`, chưa khoá đường `run_call` (nối với `F03`).
- **Bằng chứng:** `IN/dot-bien.py:24,31-33`; `IN/ban-thu.patch` hunk `@@ -1122,6 +1207,18 @@`.
- **Đề xuất vá cả lớp:** siết mẫu khớp trong `IN/dot-bien.py` về dấu hiệu đặc thù (`"Commands still running"` cho `ep_dung_van_cho`, `"Already draining"` cho `hai_lan_dong`, `"reading is not refused"` cho `van_doc_khi_da_dong` sau khi vá `F02`, và đối chiếu số kết nối > 8 cho `khong_tra_gioi_han`); bổ sung đột biến bỏ `dkmtStage = 'pre_exec'`.

### F05 — `P3` — `tuan-thu-trinh-bay-dac-ta`
- **Chỗ trong đặc tả:** `IN/r1.md:60-61,78,116,121-123,131`.
- **Cơ chế hỏng:** một vài chi tiết truy vết và luật L5 chưa chặt (không làm hỏng mã hay vượt trần):
  1. `IN/r1.md:122-123` nói đã nới hai số giờ ở S5/S7 và đo lại, nhưng thiếu mốc giờ UTC của lần đo lại (L5 `soan-spec`).
  2. `IN/r1.md:78` chỉ ghi tiền tố băm `3a7e7eb1…` cho `ban-thu.patch` thay vì SHA-256 đủ 64 ký tự hex.
  3. `IN/r1.md:60-61` dẫn `proxy.mode is manual but proxy.url is empty` làm ví dụ lỗi đi qua `sayHello`, nhưng thực tế ở `dc-mcp-server.mjs:2465`, `chooseProxy` chạy **trước** `sayHello` và trả thẳng `Configuration error: ...` (ví dụ thật sự đi qua `sayHello` là `Invalid proxy credentials encoding` tại `dc-mcp-server.mjs:1180`).
  4. `IN/r1.md:116` (A5) chưa ghi lệnh/cách trích tập tên ca vì `test_dkmt.py` không có cờ `--list`.
  5. `IN/r1.md:131` ghi `149 dòng thêm, 44 dòng bớt` mà thiếu mốc thời điểm đo/lệnh `git diff --numstat`.
- **Bằng chứng:** `IN/r1.md:60-61,78,116,121-123,131`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1180,2463-2476`.
- **Đề xuất vá cả lớp:** ghi đủ SHA-256 64 hex cho `ban-thu.patch`, bổ sung mốc UTC cho lần đo lại và numstat, nêu lệnh Python kiểm A5, và chỉnh ví dụ ở F03 về `Invalid proxy credentials encoding`.

---

## Đã kiểm và sạch

- **Dòng khai và luật dừng (`IN/r1.md:1-4,139-146`):** đủ `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (không kèm `ADR-0052`), `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`, `windows: required`. Không có ngân sách mềm, không tự đặt điểm hỏi ngoài E1–E5 (L7); `pham_vi_e` khai đúng việc chủ kho duyệt băm vì không thuộc Mission.
- **`write_set` và thứ tự (`IN/r1.md:126-138`):** 3 đường dẫn chính xác, không wildcard; mọi mục M1–M4 chiếu vào đúng tệp trong `write_set` (L2); `hinh_dang_ke_thua` chép đúng `F03` (`lan-hoi-khac-dac-ta`), `F05` (`ca-test-mat-rang`) từ `IN/ma-1895-luot-4.md` và `test-phu-thuoc-toc-do-may` từ #1900 (L4); nền `e4e6260` có sẵn `until_gone` ở `bridge.rs:1071`, `rust/` và `bin/` không đổi.
- **Đủ 5 lời gọi `new ConfigError` ở Node (`IN/ban-thu.patch`):** `assertHeaderSafeAscii` (`dc-mcp-server.mjs:408`), `validateEndpointUrl` (`:429,432,435`), `parseProxyUrl` (`:1084,1094`), `chooseProxy` (`:1110`), `openHttpsViaConnectProxy` (`:1180`) đều thay đúng và kế thừa `Error` nên `handleRequest` (`:2399,2464`), `handleListDevices` (`:2316`), `mintConnectToken` (`:1951`) và `openViaRoute` (`:1161`, không bypass proxy vì thiếu `dkmtProxyUnreachable`) giữ nguyên hành vi; `finishErr` (`:1363`) giữ `dkmtStage: 'pre_exec'`.
- **Kiểm tra `PRELOAD` (`IN/ban-thu.patch`):** nhánh `https` trực tiếp (`s.connecting === true`, phát `secureConnect` qua `setImmediate`) và nhánh `proxy` (`o.socket` có sẵn, `sock.connecting === false` sau khi `openHttpsViaConnectProxy` nhận `secureConnect`, rơi đúng vào `else if (hello)`) đều khớp luồng thật của `dc-mcp-server.mjs:1565-1582`. Chọn ca theo `router[-1].endswith(".mjs")` đúng cho `node-mcp` và loại `py`/`rust`/`daemon`/`rust-mcp`.
- **Ẩn bí mật ở thông báo `stray` (`IN/ban-thu.patch`):** lọc đủ ba header `authorization`, `x-tunnel-authorization`, `x-dkmt-secret` (đều đã lowercase trong `Host.handled` ở `test_dkmt.py:106`).
- **Số ca và vị trí đột biến:** `2064 + 7 = 2071` khớp đúng 7 ca thêm ở S7; toàn bộ 13 chuỗi thay trong `IN/dot-bien.py` (tính trên cây đã áp `IN/ban-thu.patch`) khớp đúng 1 chỗ trong `dc-mcp-server.mjs`, `dc-router.py`, `fileguard.rs`, `supervisor.rs`.
- **Ca `hostd:late_command_reopens_the_gate`, `hostd:waits_for_the_command`, `hostd:answers_outlive_the_host`:** `Rig.running` đợi `"name":"echo"` trong `dc.js.log` (chỉ được `appendFileSync` khi có `tools/call`, sau `guard.gate.enter`), giải quyết đúng nguyên nhân 1 mà `IN/may-cham.sh` dựng ra.

## Không đo được

- Không chạy `test_dkmt.py`, `IN/may-cham.sh`, `IN/va-cham.py`, `IN/dot-bien.py`, `cargo build` hay bất kỳ lệnh shell nào (phiên chỉ đọc, cấm chạy terminal); mọi kết quả chạy do người soạn ghi trong `IN/r1.md` là lời khai chưa tái lập độc lập.
- Không tự tính SHA-256 của `IN/r1.md` và `IN/ban-thu.patch`; không kiểm `git diff --numstat` (chỉ đếm sơ lược từ `IN/ban-thu.patch`, thấy xấp xỉ mức `149`/`44` và nằm xa dưới trần `ADR-0053`); không chạy ba phép kiểm OID land của `ADR-0053` / `ADR-0055`.
- Hành vi Windows thực tế (chưa đo, đặc tả đã ghi rõ ở mục 5 và mục 11) và kiểm chứng thực nghiệm hành vi socket TCP đã `bind` nhưng chưa `listen` trên Linux/Windows.
- Nguyên nhân gốc thật của lần đỏ `py:port_taken_by_other_bridge` trên CI job `159847576008` (đặc tả đã ghi ở mục 11).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-test-chap-chon",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "396a3956d71a56f5073ab29ee0aad61513de39ba342aaf55bedf7e014568963f",
  "luc": "2026-12-25T03:18:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "dung-cong-da-nha",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "loi-cau-hinh-bao-sai",
      "muc": "P2"
    },
    {
      "id": "F04",
      "class_slug": "ca-test-mat-rang",
      "muc": "P3"
    },
    {
      "id": "F05",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "dung-cong-da-nha",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "loi-cau-hinh-bao-sai",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F05"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested

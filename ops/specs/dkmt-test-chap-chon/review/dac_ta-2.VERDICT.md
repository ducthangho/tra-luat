VERDICT: approve

- **Đối tượng:** `IN/r2.md` (`dkmt-test-chap-chon` r2, Issue #1912)
- **Băm đặc tả như được giao:** `b6caa23360d801b25dcd8dcf580e831fa6b269a7382ef3863c74c0dcfe3547b8` *(phiên review chỉ đọc, không chạy lệnh terminal nên tôi không tự tính lại băm này)*
- **Nền đối chiếu:** clone tại `e4e626012c7ea4af1cd2e88fef5d88cfe78e646c`; `IN/ban-thu.patch`, `IN/dot-bien.py`, `IN/va-cham.py`, `IN/may-cham.sh`, `IN/ten-ca.py`, `IN/verdict-1.md`, `IN/r1.md`, `IN/ma-1895-luot-4.md`

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01** (`dung-cong-da-nha`, P2 ở lượt 1) — **ĐÃ VÁ THẬT**
  - `IN/ban-thu.patch` (hunk `@@ -59,6 +60,37 @@`) không còn chỉ giữ `TAKEN` trong RAM: `closed_port()` chọn cổng trong `range(20000, 32000)` (thấp hơn dải tự cấp mặc định Linux `32768` và Windows `49152`), bind giữ một socket UDP `("127.0.0.1", port)` trong `HELD_PORTS` tới hết lượt chạy sau khi kiểm TCP `("127.0.0.1", port)` rảnh. Hai tiến trình `test_dkmt.py` chạy song song cùng bị nhân OS từ chối (`EADDRINUSE`/`WSAEADDRINUSE`) khi thử cùng số cổng UDP, nên không va chạm chéo trên `dead_port`, `Rig.start` hay `shutdown_needs_the_secret` (`IN/ban-thu.patch` hunk `@@ -209,11 +241,9 @@`, `@@ -765,10 +855,8 @@`, `@@ -918,20 +1027,22 @@`).
  - `IN/va-cham.py:48-51` dựng thêm đúng ca lượt chạy khác chỉ còn cổng `port` để chọn và đòi `"no free port" in p.stderr`. Cửa sổ vi mô giữa `s.close()` và `dkmt-hostd` bind chỉ còn thể bị tiến trình ngoài tự bind đúng số cổng cố định `20000..31999`; khả năng dải cổng tự cấp bị hạ dưới `32000` đã khai thẳng ở `IN/r2.md:178-180`.
- **F02** (`test-phu-thuoc-toc-do-may`, P2 ở lượt 1) — **ĐÃ VÁ THẬT**
  - `hostd:only_one_drain_and_reading_is_refused`: `IN/ban-thu.patch` hunk `@@ -732,6 +817,11 @@` thay `SLOW` 1500 ms của `bridge.rs:1066` bằng vòng chờ tệp cờ `dc.js.hold`; hunk `@@ -865,22 +956,33 @@` cho luồng nền `shut_down()` lặp `r.post("/shutdown")` cho tới khi nhận `200` (nên lỡ hạn 5 s của `bridge.list_sessions` ở `http_server.rs:509` sẽ tự mở và đóng lại cổng ngay, `bridge.rs:995-1017` không giữ khoá hay hỏng sau timeout), rồi dùng `wait_until` kiểm `read_process_output` bị từ chối trước khi xoá `hold`.
  - `hostd:shutdown_needs_the_secret` (`IN/ban-thu.patch` hunk `@@ -918,20 +1027,22 @@`) và `Rig.children_gone()` (`IN/ban-thu.patch` hunk `@@ -784,15 +872,21 @@`) đều đổi sang `wait_until` (đơn điệu, 60 s).
  - `node-mcp:far:limit` (`IN/ban-thu.patch` hunk `@@ -629,7 +629,21 @@`) dùng rào `threading.Event` (`go.wait(60)`), chờ đủ `2 + 8` kết nối rồi mới kiểm không vượt 8.
  - `node-mcp:far:heard_for_25_s` (`IN/ban-thu.patch` hunk `@@ -496,6 +532,20 @@`, `@@ -517,8 +570,21 @@`) trả thẳng mốc số trong tệp `clock`, bỏ hoàn toàn độ trôi theo đồng hồ thật.
  - `far_cases.lost_answer` tăng hạn lên 6 s (`IN/ban-thu.patch` hunk `@@ -548,22 +614,33 @@`) và mọi chỗ còn đo theo giờ giữ có chủ ý đã kê đủ ở `IN/r2.md:101-110`. `IN/may-cham.sh:7-10` kiểm thêm cả độ trễ sau `held.unlink()` và lúc mở `bridge` chậm 7 s.
- **F03** (`loi-cau-hinh-bao-sai`, P2 ở lượt 1) — **ĐÃ VÁ THẬT**
  - `IN/ban-thu.patch` hunk `@@ -2099,6 +2099,8 @@` đổi `dc-router.py` `_say_hello` sang `except IdentityConfigError as exc: return str(exc), renewed`, giữ nguyên `stage="pre_exec"`, mã thoát `20` và đường dự phòng như `_call_mcp_http` (`dc-router.py:2236-2239`) và Node `ConfigError` (`dc-mcp-server.mjs:403-405`, `:1757`).
  - `IN/r2.md:91-95` mô tả đúng hành vi cả hai router, gồm cả lý do trường `dkmtStage` của `ConfigError` là lớp chặn thứ hai (không đổi hành vi đường gửi lệnh, dự phòng, `list_devices` hay `benchmark`).
  - `py:wrong_setting` (`IN/ban-thu.patch` hunk `@@ -1122,6 +1233,20 @@`) chạy trọn lệnh `main()` qua `run_case(..., rc=20, name="FAR-PC", fallback=False)` và kiểm `"Invalid setting" in r.out and "host_unreachable" not in r.out and not r.relay.seen`.
- **F04** (`ca-test-mat-rang`, P3 ở lượt 1) — **ĐÃ VÁ THẬT**
  - `IN/dot-bien.py:24,31-33` siết đủ cả bốn mẫu lý do đỏ: `khong_tra_gioi_han` → `"more than 8 at a time"`, `van_doc_khi_da_dong` → `"reading is not refused"`, `hai_lan_dong` → `"Commands still running"`, `ep_dung_van_cho` → `"Commands still running"`.
  - `py:wrong_setting` đã đi qua trọn `main()` (`IN/ban-thu.patch` hunk `@@ -1122,6 +1233,20 @@`).
  - `IN/r2.md:94-95` khai rõ đột biến bỏ `dkmtStage` khỏi `ConfigError` không ca nào bắt được vì `handleRequest` (`dc-mcp-server.mjs:2464`) chặn sớm lỗi đồng bộ và `finishErr` (`dc-mcp-server.mjs:1363`) tự gắn `phase = 'pre_exec'` cho lỗi bất đồng bộ từ `openHttpsViaConnectProxy`.
- **F05** (`tuan-thu-trinh-bay-dac-ta`, P3 ở lượt 1) — **ĐÃ VÁ THẬT**
  - `IN/r2.md:72-73` ghi đủ SHA-256 64 hex cho `ban-thu.patch`.
  - `IN/r2.md:129-130` ghi mốc UTC cho các phép đo (`03:24Z`, `03:26Z` tới `03:28Z`, `03:30Z`) và `IN/r2.md:145` ghi lệnh `git diff --numstat` kèm mốc `03:26Z 25-12-2026`.
  - `IN/r2.md:125` nêu công cụ `ten-ca.py` (tồn tại ở `IN/ten-ca.py:1-15`) cho A5.
  - `IN/r2.md:49` sửa ví dụ ở F03 của #1895 sang `Invalid proxy credentials encoding`.

---

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào trong `test_dkmt.py` (nền lẫn sau bản vá thử) đỏ chỉ vì máy chậm (sleep cố định, hạn thời gian ngắn không phải điều cần đo, đua thứ tự, đồng hồ không đơn điệu) | 20 (mọi `sleep`/`time.`/`timeout`/`wait_until`/rào luồng trong `test_dkmt.py`, `IN/ban-thu.patch`, `IN/may-cham.sh`, cộng `http_server.rs:25,509` và `bridge.rs:800-1076`) | — | `dong` | — |
| `dung-cong-da-nha` | Không ca nào lấy cổng rồi nhả cho máy chủ hoặc router khác dùng, hay gọi vào cổng đã đóng có thể bị ca/lượt khác chiếm (cùng lượt, nhiều lượt song song, Linux lẫn Windows) | 8 (`Host`, `RawPort`, `Far`, `dead=True`, `Rig.start`, `shutdown_needs_the_secret`, `unsure_means_no`, `IN/va-cham.py`) | — | `dong` | — |
| `loi-cau-hinh-bao-sai` | Mọi lỗi cấu hình đi qua `sayHello`/`_say_hello` mang kiểu/cờ cấu trúc và việc đổi kiểu không làm đổi hành vi ngoài câu báo (đường gửi lệnh, dự phòng, khởi động, `list_devices`, `benchmark`, `doctor`) | 12 (`ConfigError` ở 5 chỗ gọi Node + `sayHello` + `handleRequest` + `handleListDevices` + `mintConnectToken` + `openViaRoute`; `_say_hello` + `_call_primary` + `_call_mcp_http` + `run_call` + `run_benchmark` + `main` Python) | — | `dong` | — |
| `ca-test-mat-rang` | Mọi ca sau sửa vẫn bắt được lỗi cũ, `PRELOAD` không thay quá tay làm mù lỗi, và đủ 13 đột biến trong `IN/dot-bien.py` đỏ đúng lý do đặc thù | 18 (`PRELOAD` TLS + đồng hồ, `stray`, chọn `.mjs`, `py:wrong_setting`, đủ 13 đột biến trong `IN/dot-bien.py`) | — | `dong` | — |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai trần (`ADR-0053`, `ADR-0055`, `ADR-0069`), đủ L1–L7 của `soan-spec`, `write_set` chính xác, thứ tự #1900/#1902/#1907 và số liệu nhất quán | 12 (4 dòng khai, YAML đầu, L1–L7, `write_set`, `ngoai_pham_vi`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`, `chua_do_duoc`) | — | `dong` | — |

*(0 P0, 0 P1, 0 P2, 0 P3 mở. Không cần mở lớp mới vì không phát hiện cơ chế hỏng ngoài năm lớp đã giao.)*

---

## Finding

Không có finding mở ở lượt 2.

---

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may`:**
  - `Rig.running` (`IN/ban-thu.patch` hunk `@@ -784,15 +872,21 @@`) chờ `"name":"echo"` trong `dc.js.log`, chỉ được `fs.appendFileSync` khi `tools/call` đã qua `guard.gate.enter(&tool)` (`bridge.rs:1052`, `http_server.rs:365`). `in_background` (`test_dkmt.py:806-816` sau vá) không còn `time.sleep(0.5)`.
  - `answers_outlive_the_host` (`IN/ban-thu.patch` hunk `@@ -892,15 +994,18 @@`) giữ lệnh đầu bằng `held`, chờ `big` (1 MB ASCII) xuất hiện trong `dc.js.log`, chờ `"DKMT_REFUSED DRAINING"` trước khi gửi `echo` bị từ chối, rồi xoá `held` và chờ `not alive(r.old["mcpPid"])`.
  - `late_command_reopens_the_gate` (`IN/ban-thu.patch` hunk `@@ -908,9 +1013,13 @@`) giữ lệnh bằng `held` tới sau khi kiểm 409 và `r.works()`.
  - `only_one_drain_and_reading_is_refused` (`IN/ban-thu.patch` hunk `@@ -865,22 +956,33 @@`): `bridge.list_sessions` (`bridge.rs:995-1017`) không giữ khoá khi quá 5 s và `handle_child_line` (`bridge.rs:856`) bỏ qua câu trả lời muộn của `list_sessions` cũ; vòng lặp `shut_down()` tự đóng lại cổng ngay sau mỗi lần quá 5 s. Nếu `read_process_output` rơi vào khe hở vi mô giữa hai lần `/shutdown`, `wait_until` tự thử lại sau 20 ms.
  - `force_stops_at_once` (`IN/ban-thu.patch` hunk `@@ -865,22 +956,33 @@`) chỉ bắt đầu bấm giờ sau `r.running(text="x", hang=True)`; mốc `< 25` s phân biệt với `DRAIN_LIMIT = 30 s` (`http_server.rs:25`).
  - `late_answer_does_not_hide_a_loss` (`IN/ban-thu.patch` hunk `@@ -548,22 +614,33 @@`) chờ `len(far.seen) == 3` rồi mới gửi lệnh thứ ba; `wait=10` dư 9 s so với `CUT` (1 s ở `test_dkmt.py:471`).
  - `empty_lock_is_taken_again` (`test_dkmt.py:678,706`) đặt `age=20.0 > 15.0` (`dc-router.py:1872`, `dc-mcp-server.mjs:1857`), nên không phụ thuộc tốc độ máy.
  - Bảng giữ có chủ ý (`IN/r2.md:101-110`) khớp đủ các phép đo thời gian còn lại trong `test_dkmt.py` và `IN/ban-thu.patch` (gồm `lost_answer` 6 s, `force_stops` 25 s, `late_answer` 10 s, `limit` 0,5 s, `tunnel_survives` 0,2 s, `waits_for` 2,5 s, `port_service` 5 s, `one_call` 12 s, các hạn ≥ 30 s).
- **`dung-cong-da-nha`:**
  - `closed_port()` giữ socket UDP `127.0.0.1:port` trong `HELD_PORTS` tới hết lượt chạy và không tạo `TIME_WAIT` trên TCP `s` (chỉ `bind`, không `listen`/`connect`). Trên CPython, `mine.bind` nguyên tử theo nhân OS nên an toàn đa luồng (`ThreadPoolExecutor` ở `test_dkmt.py:1168`) lẫn đa tiến trình (trên cả Linux và Windows vì không bật `SO_REUSEADDR`).
  - `run_case` (`IN/ban-thu.patch` hunk `@@ -232,11 +262,12 @@`) đóng đủ `(relay, third, here)` trong `finally` vì `here` không còn bị đóng sớm khi `dead=True`.
  - Thông báo `stray` (`IN/ban-thu.patch` hunk `@@ -232,11 +262,12 @@`) lọc đủ ba header khoá `authorization`, `x-tunnel-authorization`, `x-dkmt-secret` (đã viết thường ở `test_dkmt.py:106`).
- **`loi-cau-hinh-bao-sai`:**
  - Node: `ConfigError` kế thừa `Error` và gắn `dkmtStage = 'pre_exec'`, thay đúng 5 hàm (`assertHeaderSafeAscii`, `validateEndpointUrl`, `parseProxyUrl`, `chooseProxy`, `openHttpsViaConnectProxy`). `handleRequest` (`dc-mcp-server.mjs:2402,2464`), `handleListDevices` (`:2316`), `mintConnectToken` (`:1951`), `openViaRoute` (`:1161`, không bypass proxy vì không có `dkmtProxyUnreachable`) và `finishErr` (`:1363`) đều giữ nguyên hành vi; `sayHello` (`:1757`) nhận bằng `instanceof ConfigError`.
  - Python: `_say_hello` (`IN/ban-thu.patch` hunk `@@ -2099,6 +2099,8 @@`) trả `(str(exc), renewed)` khi gặp `IdentityConfigError`, đi qua `_call_primary` (`dc-router.py:2276-2285`) với `stage="pre_exec"`. `run_list_devices`/`_probe_channel` (`dc-router.py:2112`) và `run_benchmark` (`dc-router.py:2796,2810`) không gọi `_say_hello` nên không đổi hành vi.
- **`ca-test-mat-rang`:**
  - Đủ 13 đột biến trong `IN/dot-bien.py:16-33`: chuỗi `cu` khớp đúng 1 chỗ trên cây đã áp `IN/ban-thu.patch`; với `proxy_khong_tinh_lai_han`, `DEFAULT_PROXY.connectTimeoutMs = 800` (`dc-mcp-server.mjs:619`) nên `30000 + 800 = 30,8 s` khớp `"AssertionError: 3"`.
  - Lưu ý nhẹ không thành finding: `khong_mo_lai_cong` (`IN/dot-bien.py:28`) kiểm chuỗi `"running"`, khớp qua cả khoá `'running'` lẫn `'Commands still running'` trong `body` được in ở `assert ..., body` (vẫn đủ tách biệt khỏi `URLError` hay lỗi khác).
  - `PRELOAD` (`IN/ban-thu.patch` hunk `@@ -496,6 +532,20 @@`) khớp hai nhánh `sock.connecting` / `else if (hello)` của `dc-mcp-server.mjs:1565-1582`; chọn ca `router[-1].endswith(".mjs")` chỉ khớp `node-mcp`.
  - `2064 + 7 = 2071` ca khớp đúng 7 ca thêm ở S7 (`heard_for_25_s`, `https`, `https:silent`, `proxy`, `proxy:silent`, `proxy:bad_credentials`, `py:wrong_setting`).
- **`tuan-thu-trinh-bay-dac-ta`:**
  - Đủ 4 dòng khai đầu tệp (`IN/r2.md:1-4`): `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (không kèm `ADR-0052`), `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`, `windows: required`.
  - `write_set` đúng 3 tệp, không ký tự đại diện, mọi mục M1–M4 chiếu vào đúng tệp (L2); `luat_dung` dẫn `ADR-0069` Q2–Q4 và ranh giới phạm vi Rust, không có ngân sách mềm hay điểm hỏi tự đặt (L7); `pham_vi_e` khai đúng việc chủ kho duyệt băm vì không thuộc Mission (L7); `hinh_dang_ke_thua` chép đúng F03/F05 từ `IN/ma-1895-luot-4.md` và `test-phu-thuoc-toc-do-may` từ #1900 (L4); thứ tự sau #1900, trước #1902 rồi #1907 (`IN/r2.md:150`).
  - Lưu ý nhẹ không thành finding: `IN/ten-ca.py:6-15` in tên ca ra `stderr` và `test_dkmt.py` trả mã thoát `1` (`0/2071`) do không chạy ca nào; chỉ là đặc tính của công cụ liệt kê.

---

## Không đo được

- Không chạy `test_dkmt.py`, `IN/may-cham.sh`, `IN/va-cham.py`, `IN/dot-bien.py`, `IN/ten-ca.py`, `cargo build` hay bất kỳ lệnh terminal nào (phiên chỉ đọc); mọi số đo (`A1` 12/12, `A2` `XANH`, `A3` 13/13, 3 lượt 2071/2071, `A5` 2064 → 2071, `git diff --numstat` 193/60) trong `IN/r2.md:39-40,129-130,145` là lời khai của người soạn, chưa tái lập độc lập.
- Không tự tính SHA-256 của `IN/r2.md` và `IN/ban-thu.patch`; không chạy ba phép kiểm OID land của `ADR-0053` / `ADR-0055`.
- Hành vi Windows thực tế (đã được `IN/r2.md:131,181` ghi rõ là chưa đo) và kiểm chứng thực nghiệm `mine.bind` UDP trên Windows/Linux.
- Nguyên nhân gốc thật của lần đỏ `py:port_taken_by_other_bridge` trên CI job `159847576008` (đã ghi ở `IN/r2.md:177`).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-test-chap-chon",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "b6caa23360d801b25dcd8dcf580e831fa6b269a7382ef3863c74c0dcfe3547b8",
  "luc": "2026-12-25T03:31:03Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "dung-cong-da-nha",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "loi-cau-hinh-bao-sai",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "dung-cong-da-nha",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/ban-thu.patch @@ -59,6 +60,37 @@ (closed_port giu UDP trong HELD_PORTS, dai 20000..31999); IN/va-cham.py:48-51; IN/r2.md:83-85,178-180"
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/ban-thu.patch @@ -732,6 +817,11 @@, @@ -865,22 +956,33 @@, @@ -918,20 +1027,22 @@, @@ -784,15 +872,21 @@, @@ -629,7 +629,21 @@, @@ -496,6 +532,20 @@, @@ -548,22 +614,33 @@; IN/may-cham.sh:7-10; IN/r2.md:101-110"
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "loi-cau-hinh-bao-sai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/ban-thu.patch @@ -2099,6 +2099,8 @@ (dc-router.py _say_hello tra str(exc), renewed); IN/ban-thu.patch @@ -1122,6 +1233,20 @@ (py:wrong_setting rc=20); dc-router.py:2236-2239; IN/r2.md:88-95"
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "ca-test-mat-rang",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/dot-bien.py:24,31-33; IN/ban-thu.patch @@ -1122,6 +1233,20 @@; dc-mcp-server.mjs:1363,2464; IN/r2.md:94-95"
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:49,72-73,125,129-130,145; IN/ten-ca.py:1-15"
    }
  ]
}
```

KET_LUAN: approve

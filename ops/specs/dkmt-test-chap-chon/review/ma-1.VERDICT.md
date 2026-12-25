VERDICT: approve

- **Commit đã review:** `5108b0c3e02c90577005a20ce1973542beb861ba` (nền: `d5bc664effc7ea9dac2bb3e038cb137fec124498`)
- **Đối chiếu đặc tả:** `IN/r2.md` (`dkmt-test-chap-chon` r2, Issue #1912), diff `IN/ban-thu.patch`, công cụ `IN/dot-bien.py`, `IN/va-cham.py`, `IN/may-cham.sh`, `IN/ten-ca.py`

---

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào đỏ chỉ vì máy chậm; mọi `wait_until` chờ đúng điều kiện chưa đúng sẵn; vòng gửi lại `/shutdown` không nuốt hay che lỗi thật của host | 16 (`wait_until`, `in_background`, `Rig.running`, `Rig.children_gone`, `waits_for_the_command`, `force_stops_at_once`, `only_one_drain_and_reading_is_refused`, `answers_outlive_the_host`, `late_command_reopens_the_gate`, `shutdown_needs_the_secret`, `lost_answer`, `late_answer_does_not_hide_a_loss`, `the_limit_of_connections_comes_back`, `heard_for_25_s`, `empty_lock_is_taken_again`, `IN/may-cham.sh`) | F01 | `mo` | P3 |
| `dung-cong-da-nha` | Không ca nào lấy cổng rồi nhả cho ca hoặc tiến trình khác dùng; `closed_port()` an toàn trên Linux và Windows cùng lượt lẫn khác lượt | 9 (`closed_port`, `Host`, `RawPort`, `Far`, `run_case` với `dead=True`, `Rig.start`, `shutdown_needs_the_secret`, `unsure_means_no`, `stray` + `IN/va-cham.py`) | — | `dong` | — |
| `loi-cau-hinh-bao-sai` | Mọi lỗi cấu hình đi qua `sayHello`/`_say_hello` mang kiểu lỗi riêng và không làm đổi hành vi ngoài câu báo trên mọi đường gọi | 12 (`ConfigError`, `assertHeaderSafeAscii`, `validateEndpointUrl`, `parseProxyUrl`, `chooseProxy`, `openViaRoute`, `openHttpsViaConnectProxy`, `sayHello`, `handleRequest`, `handleListDevices`, `mintConnectToken`; `_say_hello`, `_call_primary`, `_call_mcp_http`, `run_call`, `run_list_devices`, `run_benchmark`, `main`) | — | `dong` | — |
| `ca-test-mat-rang` | Không ca nào mất răng so với nền; `PRELOAD` không làm mù phép đo; đủ 13 đột biến trong `IN/dot-bien.py` đỏ đúng lý do | 17 (`PRELOAD` TLS + đồng hồ, `router[-1].endswith(".mjs")`, 7 ca mới ở S7, `answers_outlive_the_host`, `only_one_drain_and_reading_is_refused`, `late_command_reopens_the_gate`, `waits_for_the_command`, `py:wrong_setting`, đủ 13 đột biến) | — | `dong` | — |
| `test-treo-hoac-ro-ri` | Khi ca đỏ giữa chừng, luồng, tiến trình, tệp giữ lệnh và cổng đều được dọn; không treo vô hạn | 10 (`run_case` `finally`, `session` `finally`, `the_limit_of_connections_comes_back`, `late_answer_does_not_hide_a_loss`, `answers_outlive_the_host`, `only_one_drain_and_reading_is_refused`, `late_command_reopens_the_gate`, `shutdown_needs_the_secret`, `preloaded`, `fake_dc`) | — | `dong` | — |
| `pham-vi-va-trinh-bay` | Đúng 3 tệp trong `write_set`, trong trần kích thước, chú thích khớp mã | 11 (3 tệp trong `IN/ban-thu.patch` so với `IN/r2.md:139-143`, kích thước ước lượng, các chú thích/docstring mới thêm) | — | `dong` | — |

*(0 P0, 0 P1, 0 P2, 1 P3 mở. Không cần mở thêm lớp mới.)*

---

## Finding

### F01 — P3 — `test-phu-thuoc-toc-do-may`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:971-975`, `test_dkmt.py:985`
- **Cơ chế hỏng:** Vòng gửi lại `POST /shutdown` trong `only_one_drain_and_reading_is_refused` kiểm tra quá rộng (`answer[0] != 200`), không giới hạn vào lỗi quá hạn hỏi phiên (`409` với `"Cannot tell whether terminal sessions are open"`). Khi host gặp lỗi khác (ví dụ `403`, `500`, `409 "Already draining"`, `409 "Terminal sessions still open"`):
  1. Nếu lỗi xảy ra nhất thời một lần rồi lần sau trả `200`, vòng lặp nuốt lỗi và ca vẫn xanh.
  2. Nếu lỗi xảy ra liên tục và trả về ngay (không chờ 5 giây của `list_sessions`), luồng nền bắn `POST /shutdown` liên tục không nghỉ cho tới khi `done()` (`t.join(60)`) hết hạn, trả `None`, và dòng `test_dkmt.py:985` vỡ với `TypeError: 'NoneType' object is not subscriptable`, làm mất mã HTTP và nội dung `body` thực tế.
- **Bằng chứng:** `test_dkmt.py:971-975`:
  ```python
  def shut_down():
      """With `hold`, the host gives up asking for its sessions after 5 s, and opens again."""
      while (answer := r.post("/shutdown"))[0] != 200:
          pass
      return answer
  ```
  và `test_dkmt.py:985`: `assert done()[0] == 200`.
  *(Xếp P3 vì trên `hostd` đúng hiện hành không gây chập chờn và với lỗi vĩnh viễn ca vẫn đỏ sau 60 giây chứ không xanh giả; chỉ che lỗi nhất thời và làm xấu chẩn đoán khi lỗi không phải timeout.)*
- **Đề xuất vá cả lớp:** Ràng buộc điều kiện thử lại theo đúng lý do timeout được phép trong `shut_down()`:
  ```python
  def shut_down():
      """With `hold`, the host gives up asking for its sessions after 5 s, and opens again."""
      while True:
          answer = r.post("/shutdown")
          status, body = answer
          if status == 409 and body.get("error") in (
              "Cannot tell whether terminal sessions are open",
              "Commands still running",
          ):
              continue
          return answer
  ```
  và ở dòng `985`: `answer = done(); assert answer and answer[0] == 200, answer`. (Lưu ý: chỉ giữ `"Commands still running"` khi thực sự muốn chịu được máy chậm >30 giây trước lúc `held.unlink()`; tốt hơn là chỉ chấp nhận nó khi `held.exists()`.)
  - **Ca/đột biến khoá cả lớp:** Đột biến cho `shut_down` ở `http_server.rs` trả `409 "Terminal sessions still open"` ngay cả khi `dc.js` đang ở `hold` — ca phải dừng ngay với `AssertionError` mang đúng chuỗi `"Terminal sessions still open"`, không quay 60 giây rồi báo `TypeError`.

---

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may`:**
  - `wait_until` (`test_dkmt.py:86-91`) dùng `time.monotonic()` với hạn 60 giây, ngủ 20 ms.
  - `Rig.running` (`test_dkmt.py:875-881`) chờ `"name":"echo"` trong `dc.js.log`; ở cả 5 nơi gọi (`waits_for_the_command`, `force_stops_at_once`, `only_one_drain_and_reading_is_refused`, `answers_outlive_the_host`, `late_command_reopens_the_gate`) đều là lệnh đầu trên `Rig` mới nên điều kiện không đúng sẵn. `dc.js.log` chỉ được ghi sau khi yêu cầu đã qua `guard.gate.enter(&tool)` (`http_server.rs:365`, `bridge.rs:1052`).
  - `answers_outlive_the_host` (`test_dkmt.py:987-1011`): `wait_until` dòng `1002` chờ chuỗi ASCII `big` (`"x" * 1000000`), không trùng dòng lệnh đầu (`"x"`); chờ `DKMT_REFUSED DRAINING` trước khi chụp phản hồi thứ tư; chờ `not alive(r.old["mcpPid"])` thay cho ngủ 3 giây.
  - `late_answer_does_not_hide_a_loss` (`test_dkmt.py:622-628`): sau `far.call()` thì `len(far.seen) == 2`, nên `wait_until(lambda: len(far.seen) == 3, far.seen)` chờ đúng yêu cầu thứ ba (`tool` n=2) trước khi gửi `tool` n=3 (`CUT`); `wait=10` dư 9 giây so với `CUT` (1 giây).
  - `the_limit_of_connections_comes_back` (`test_dkmt.py:630-644`): dùng `threading.Event` (`go.wait(60)`), chờ đủ `2 + 8` kết nối rồi mới ngủ 0,5 giây để bắt trường hợp thừa kết nối; `finally: go.set()` luôn mở rào.
  - `heard_for_25_s` (`test_dkmt.py:579-585`): dùng mốc thời gian ghi vào tệp `clock`, không trôi theo đồng hồ thật; `dc-mcp-server.mjs` chỉ dùng `performance.now()` cho `HEARD` (`:1753`, `:1783`), không ảnh hưởng `Date.now()`/`setTimeout`.
  - `shutdown_needs_the_secret` (`test_dkmt.py:1024-1052`) và `Rig.children_gone` (`test_dkmt.py:886-889`) đều dùng `wait_until` 60 giây. `force_stops_at_once` (`test_dkmt.py:956-962`) bấm giờ sau khi `r.running(...)` trả về; ngưỡng `< 25` giây phân tách rõ với `DRAIN_LIMIT = 30s` (`http_server.rs:25`).
  - `bridge.list_sessions` (`bridge.rs:995-1017`) không giữ khoá khi quá hạn 5 giây và bỏ qua câu trả lời muộn của lần hỏi cũ (`bridge.rs:856`).
- **`dung-cong-da-nha`:**
  - `closed_port()` (`test_dkmt.py:66-83`) chọn ngẫu nhiên trong `range(20000, 32000)` (thấp hơn dải tự cấp mặc định Linux 32768 và Windows 49152), không bật `SO_REUSEADDR`, bind giữ socket UDP `("127.0.0.1", port)` trong `HELD_PORTS` tới hết lượt chạy sau khi thử bind TCP rảnh (đóng `mine` ngay nếu `OSError`). Khả năng cùng số cổng bị cấp chéo giữa các lượt chạy cùng lúc bị chặn ở mức nhân OS trên cả Linux lẫn Windows; TCP vẫn trống cho `dkmt-hostd`.
  - Mọi chỗ còn lại tạo server đều dùng cổng `0` và giữ tới lúc `close()` (`Host`, `RawPort`, `Far`). `dead_port` (`test_dkmt.py:246`), `Rig.start` (`test_dkmt.py:859`) và `shutdown_needs_the_secret` (`test_dkmt.py:1030`) đều dùng `closed_port()`.
  - Thông báo `stray` (`test_dkmt.py:265-266`) lọc đúng ba header khoá viết thường (`authorization`, `x-tunnel-authorization`, `x-dkmt-secret`; khớp `Host.handled` ở `test_dkmt.py:141`).
- **`loi-cau-hinh-bao-sai`:**
  - Node: `ConfigError` (`dc-mcp-server.mjs:403-405`) kế thừa `Error` và gắn `dkmtStage = 'pre_exec'`, thay đúng các chỗ trong `assertHeaderSafeAscii` (`:413`), `validateEndpointUrl` (`:434`, `:437`, `:440`), `parseProxyUrl` (`:1089`, `:1099`), `chooseProxy` (`:1115`), `openHttpsViaConnectProxy` (`:1185`); `sayHello` (`:1760`) nhận bằng `instanceof ConfigError` trên cả lần hỏi đầu lẫn lần hỏi lại sau refresh token. `openViaRoute` (`:1161-1170`) không bypass proxy khi gặp `ConfigError` (thiếu `dkmtProxyUnreachable`). `handleListDevices` (`:2316`), `handleRequest` (`:2402-2416`, `:2464-2478`) và `mintConnectToken` (`:1961`) giữ nguyên hành vi; riêng trường hợp `validateEndpointUrl` ném ra ngoài lần hỏi POST trước đây thiếu `dkmtStage` (dễ thành `OUTCOME_UNKNOWN`), nay mang `pre_exec` (đã ghi rõ trong `IN/r2.md:92-95`).
  - Python: `_say_hello` (`dc-router.py:2102-2103`) bắt `IdentityConfigError` và trả `(str(exc), renewed)`, đi qua `_call_primary` (`dc-router.py:2276-2285`) với `stage="pre_exec"`, giữ nguyên mã thoát `20` và đường dự phòng. `run_list_devices`/`_probe_channel` và `run_benchmark` (`hello=False`) không đi qua `_say_hello`. Mọi `raise IdentityConfigError` đã đọc trong `dc-router.py` đều mang chuỗi thông báo không rỗng.
  - Ghi chú nhỏ (giống nền, không phải finding): `dc-router.py:2274` gọi `_validate_proxy_for_url` trước `_say_hello` (mã thoát 2), tương tự `dc-mcp-server.mjs:2464`.
- **`ca-test-mat-rang`:**
  - `PRELOAD` (`test_dkmt.py:537-546`) chỉ thay `tls.connect` (vẫn mở kết nối TCP thật và phát `secureConnect` qua `setImmediate`, khớp cả hai nhánh `sock.connecting` và `else if (hello)` ở `dc-mcp-server.mjs:1555-1582`) và `performance.now` (chỉ đọc tệp `clock` nếu tồn tại). `far:proxy` đòi `far.kinds() == "connect health tool"`, `far:https` đòi `"health tool"` (không có `connect`), cả hai `:silent` đòi `host_unreachable`, `devtunnel_timeout`, mã `20` và `< 12s`.
  - Chọn ca Node bằng `router[-1].endswith(".mjs")` (`test_dkmt.py:658`) chỉ khớp `node-mcp` trên cả Linux lẫn Windows.
  - `py:wrong_setting` (`test_dkmt.py:1236-1247`, `:1286`) chạy trọn `main()`, đòi `rc=20`, có `"Invalid setting"`, không có `"host_unreachable"` và `not r.relay.seen`.
  - `answers_outlive_the_host`, `only_one_drain_and_reading_is_refused` (nay kiểm thêm cả `409 Already draining` và việc vẫn đọc được khi đang drain), `late_command_reopens_the_gate` (nay kiểm thêm `answer() == "x"`) và `waits_for_the_command` đều chặt hơn nền.
  - Chuỗi khớp của đủ 13 đột biến trong `IN/dot-bien.py` đúng với mã ứng viên. (Ghi chú nhỏ ngoài `write_set`: `khong_mo_lai_cong` kiểm chuỗi `"running"`, khớp cả khoá JSON `'running'` lẫn `'Commands still running'`.)
- **`test-treo-hoac-ro-ri`:**
  - `run_case` (`test_dkmt.py:268-270`) luôn đóng cả `(relay, third, here)` trong `finally`.
  - `the_limit_of_connections_comes_back` (`test_dkmt.py:637-644`) dùng `try ... finally: go.set()`, nên `session.__exit__` không bị kẹt.
  - `shutdown_needs_the_secret` (`test_dkmt.py:1049-1052`) luôn `p.kill(); p.wait()`.
  - `answers_outlive_the_host` (`test_dkmt.py:999-1011`) không giữ tham chiếu luồng `r.running(...)` và chưa bọc `read_late` trong `ExitStack`; tuy nhiên `Rig.__exit__` luôn `stop --force` khiến luồng nền thoát qua `OSError` và socket được đóng khi frame `fn()` giải phóng lúc `attempt()` bắt ngoại lệ. `s.makefile("rb").read()` có `timeout=30`. (Lưu ý nhẹ, cùng mẫu nền, không tạo finding.)
  - `alive(pid)` (`test_dkmt.py:891-893`) trên Windows dùng `str(pid) in out` trên `tasklist` — hành vi cũ của nền, ngoài phạm vi packet.
- **`pham-vi-va-trinh-bay`:**
  - `IN/ban-thu.patch` chỉ chạm đúng 3 tệp khai trong `write_set` (`IN/r2.md:139-143`): `dc-mcp-server.mjs`, `dc-router.py`, `test_dkmt.py`; không chạm `rust/` hay `bin/`. Chú thích và docstring mới thêm khớp với hành vi mã.

---

## Không đo được

- Phiên review chỉ đọc, không chạy lệnh terminal nên không tự chạy `test_dkmt.py`, `IN/may-cham.sh`, `IN/va-cham.py`, `IN/dot-bien.py`, `IN/ten-ca.py`, hay `git diff --numstat`; mọi số liệu kết quả chạy trong `IN/r2.md:39-40,129-130,145` (A1 12/12, A2 `XANH`, A3 13/13, 3 lượt 2071/2071, A5 2064 → 2071, 193/60 dòng) là lời khai của người viết mã.
- Không tự kiểm lại SHA-256 của `IN/r2.md` và `IN/ban-thu.patch`, cũng không kiểm bằng git rằng clone trùng từng byte với `5108b0c3e02c90577005a20ce1973542beb861ba` / `IN/ban-thu.patch`.
- Hành vi thực tế trên Windows (chưa chạy `test_dkmt.py`, chưa đo dải cổng tự cấp thực tế hay hành vi giữ UDP của `closed_port()` trên hai máy Windows và CI).
- Nguyên nhân gốc thật của lần đỏ `py:port_taken_by_other_bridge` trên CI job `159847576008`.
- Không đọc được tệp định nghĩa ADR-0069 (đường dẫn `docs/adr/0069-tran-dung-som-va-verdict-theo-lop.md` không tồn tại); cấu trúc JSON bên dưới bám theo mô tả tường minh trong `prompt.snapshot` và mẫu đã qua trong `IN/verdict-dac-ta-2.md`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-test-chap-chon",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "5108b0c3e02c90577005a20ce1973542beb861ba",
  "luc": "2026-12-25T04:01:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": [
        "F01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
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
      "class_slug": "test-treo-hoac-ro-ri",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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

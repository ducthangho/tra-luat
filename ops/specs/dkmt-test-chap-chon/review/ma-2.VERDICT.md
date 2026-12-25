VERDICT: approve

- **Commit đã review:** `4646da79b9d5c237b530b7775c81a7268c7a5f09` (nền: `d5bc664effc7ea9dac2bb3e038cb137fec124498`)
- **Đối chiếu đặc tả:** `IN/r2.md` (`dkmt-test-chap-chon` r2, Issue #1912), `IN/ma-diff.patch`, `IN/sua-luot-1.patch`, công cụ `IN/dot-bien.py`, `IN/va-cham.py`, `IN/may-cham.sh`, `IN/ten-ca.py`

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01** (`test-phu-thuoc-toc-do-may`, P3 ở lượt 1) — **VÁ HỜ**
  - Phần đã vá thật (`IN/sua-luot-1.patch`, `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:973-974`, `:986-987`): đã thu hẹp điều kiện gửi lại `POST /shutdown` từ `answer[0] != 200` xuống chỉ `status == 409` kèm chuỗi trong `late` (chặn được `403`, `500`, `409 "Already draining"`, `409 "Terminal sessions still open"`), và đã đổi khẳng định cuối sang `answer = done(); assert answer and answer[0] == 200, answer` (tránh `TypeError: 'NoneType' object is not subscriptable`).
  - Phần còn hở:
    1. `late = "Cannot tell whether terminal sessions are open", "Commands still running"` (`.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:973`) cho phép gửi lại vô điều kiện bất kể `held` hay `hold` còn tồn tại hay không (lưu ý từ lượt 1 đã dặn chỉ nên giữ `"Commands still running"` khi `held.exists()`). Sau `held.unlink()` (dòng `:982`) và `assert command() == "x"` (dòng `:983`), hoặc sau `hold.unlink()` (dòng `:985`), hai lỗi này là lỗi thật của host (rò `Ticket`, lỗi `list_sessions`), nhưng `shut_down()` vẫn nuốt nếu nhất thời và quay vòng 60 giây nếu kéo dài, trả `None` làm mất mã HTTP cùng `body`.
    2. `answer[1]["error"]` (`.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:974`) không kiểm `isinstance(answer[1], dict)` hay `.get("error")`. Vì `in_background` (`.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:906`) chỉ bắt `OSError`, nếu host trả `409 {}` hoặc body không phải object thì luồng nền chết với `KeyError`/`TypeError`, `done()` trả `None`, và dòng `:987` báo `AssertionError: None` thay vì in body lỗi.
    3. Docstring của `shut_down()` (`test_dkmt.py:972`) chưa nêu trường hợp thử lại `"Commands still running"`.
  - Giữ nguyên id `F01`, mức **P3** (không gây đỏ chập chờn trên `hostd` đúng và không xanh giả trước lỗi vĩnh viễn).

---

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào đỏ chỉ vì máy chậm; mọi `wait_until` chờ đúng điều kiện chưa đúng sẵn; vòng gửi lại `/shutdown` không che lỗi thật của host | 16 (`wait_until`, `in_background`, `Rig.running`, `Rig.children_gone`, `waits_for_the_command`, `force_stops_at_once`, `only_one_drain_and_reading_is_refused`, `answers_outlive_the_host`, `late_command_reopens_the_gate`, `shutdown_needs_the_secret`, `lost_answer`, `late_answer_does_not_hide_a_loss`, `the_limit_of_connections_comes_back`, `heard_for_25_s`, `empty_lock_is_taken_again`, `IN/may-cham.sh`) | F01 | `mo` | P3 |
| `dung-cong-da-nha` | `closed_port` và cổng UDP giữ chỗ an toàn trên Linux lẫn Windows; không ca nào còn lấy cổng rồi nhả cho ca hay tiến trình khác dùng | 9 (`closed_port`, `Host`, `RawPort`, `Far`, `run_case` với `dead=True`, `Rig.start`, `shutdown_needs_the_secret`, `answers_outlive_the_host`, `stray` + `IN/va-cham.py`) | — | `dong` | — |
| `loi-cau-hinh-bao-sai` | `ConfigError` ở Node và `IdentityConfigError` ở Python được nhận đúng theo kiểu trên mọi đường gọi (`call`, dự phòng, `list_devices`, `benchmark`, xin mã kết nối, ngắt kết nối) mà không đổi hành vi ngoài câu báo | 15 (`ConfigError`, `assertHeaderSafeAscii`, `validateEndpointUrl`, `parseProxyUrl`, `chooseProxy`, `openViaRoute`, `openHttpsViaConnectProxy`, `sayHello`, `handleRequest`, `handleListDevices`, `mintConnectToken`; `_say_hello`, `_call_primary`, `_call_mcp_http`, `run_call`, `run_list_devices`, `run_benchmark`, `_mint_connect_token`, `main`) | — | `dong` | — |
| `ca-test-mat-rang` | Không ca nào mất răng so với nền; `PRELOAD` thay `tls.connect` và `performance.now` không làm ca xanh giả; đủ 13 đột biến trong `IN/dot-bien.py` khớp nguồn và đỏ đúng lý do | 18 (`PRELOAD`, `router[-1].endswith(".mjs")`, 7 ca mới ở S7, `only_one_drain_and_reading_is_refused`, `late_command_reopens_the_gate`, `answers_outlive_the_host`, `py:wrong_setting`, đủ 13 đột biến) | — | `dong` | — |
| `test-treo-hoac-ro-ri` | Khi ca đỏ giữa chừng, luồng, tiến trình, tệp giữ lệnh và cổng đều được dọn; không treo vô hạn | 10 (`run_case` `finally`, `the_limit_of_connections_comes_back`, `late_answer_does_not_hide_a_loss`, `only_one_drain_and_reading_is_refused`, `answers_outlive_the_host`, `late_command_reopens_the_gate`, `shutdown_needs_the_secret`, `preloaded`, `closed_port`, `Rig.__exit__`) | — | `dong` | — |
| `pham-vi-va-trinh-bay` | Đúng ba tệp của `write_set`, trong trần kích thước, chú thích khớp mã | 10 (3 tệp trong `IN/ma-diff.patch` so với `IN/r2.md:139-143`, các docstring/chú thích mới thêm) | — | `dong` | — |

*(0 P0, 0 P1, 0 P2, 1 P3 mở. Không mở thêm lớp mới vì không phát hiện cơ chế hỏng nào khác.)*

---

## Finding

### F01 — P3 — `test-phu-thuoc-toc-do-may`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:971-975`, `:986-987` (liên quan `in_background` ở `:900-909`)
- **Cơ chế hỏng:** Vòng lặp gửi lại `POST /shutdown` trong `only_one_drain_and_reading_is_refused` còn hai khe hở nhỏ cùng cơ chế che lỗi/mất chẩn đoán:
  1. Hai chuỗi trong `late` (`"Cannot tell whether terminal sessions are open"` và `"Commands still running"`) được chấp nhận vô điều kiện cả sau khi `held`/`hold` đã bị xoá. Nếu host trả `409 "Commands still running"` sau `held.unlink()` (ví dụ rò `Ticket` trong `Gate`) hoặc trả `409 "Cannot tell whether terminal sessions are open"` sau `hold.unlink()` (ví dụ `list_sessions` lỗi ngay), vòng lặp nuốt lỗi nhất thời hoặc bắn lại liên tục suốt 60 giây rồi `done()` trả `None`, làm mất mã HTTP và nội dung `body`.
  2. `answer[1]["error"]` không an toàn khi `body` không phải `dict` hoặc thiếu khoá `"error"`. Do `in_background` chỉ bắt `OSError` (`test_dkmt.py:906`), `KeyError`/`TypeError` thoát khỏi luồng nền và `done()` trả `None`, dòng `:987` chỉ in `AssertionError: None`.
- **Bằng chứng:** `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:971-975`:
  ```python
            def shut_down():
                """With `hold`, the host gives up asking for its sessions after 5 s, and opens again."""
                late = "Cannot tell whether terminal sessions are open", "Commands still running"
                while (answer := r.post("/shutdown"))[0] == 409 and answer[1]["error"] in late:
                    pass
                return answer
  ```
  và `test_dkmt.py:906`: `except OSError as e:`; `test_dkmt.py:986-987`: `answer = done(); assert answer and answer[0] == 200, answer`.
- **Đề xuất vá cả lớp:** Ghi nhận trạng thái cờ `had_hold = hold.exists()` và `had_held = held.exists()` *trước* mỗi lần gọi `r.post("/shutdown")` (để không đỏ giả nếu cờ vừa bị xoá đúng sát lúc request đang chờ), kiểm `isinstance(body, dict)` và dùng `body.get("error")`:
  ```python
            def shut_down():
                """Retry only the 409s caused by `hold` (5 s list_sessions timeout) or `held` (>30 s drain)."""
                while True:
                    had_held, had_hold = held.exists(), hold.exists()
                    answer = r.post("/shutdown")
                    status, body = answer
                    err = body.get("error") if isinstance(body, dict) else None
                    if status == 409 and (
                        (had_hold and err == "Cannot tell whether terminal sessions are open")
                        or (had_held and err == "Commands still running")
                    ):
                        continue
                    return answer
  ```
  *(Đồng thời cân nhắc cho `in_background` bắt `Exception` thay vì chỉ `OSError`, để mọi ngoại lệ bất ngờ trong luồng nền hiện rõ qua `assert` ở luồng chính.)*
- **Ca/đột biến khoá cả lớp:** Đột biến `shut_down` trong `http_server.rs` trả `409 "Commands still running"` khi `dc.js` không còn `held`, hoặc trả `409 {}` — `only_one_drain_and_reading_is_refused` phải dừng ngay với `AssertionError` mang nguyên cặp `(409, body)`, không quay 60 giây và không in `None`.

---

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may`:**
  - `wait_until` (`test_dkmt.py:86-91`) dùng `time.monotonic()`, hạn 60 giây, nghỉ 20 ms.
  - `Rig.running` (`test_dkmt.py:875-881`) chờ `"name":"echo"` trong `dc.js.log`; cả 5 nơi gọi (`waits_for_the_command`, `force_stops_at_once`, `only_one_drain_and_reading_is_refused`, `answers_outlive_the_host`, `late_command_reopens_the_gate`) đều là lệnh đầu trên `Rig` mới nên điều kiện không đúng sẵn. `dc.js.log` chỉ được ghi sau `guard.gate.enter(&tool)` (`http_server.rs:365`, `bridge.rs:1052`).
  - `answers_outlive_the_host` (`test_dkmt.py:990-1015`): `wait_until` ở `:1004` chờ `big` (1 MB `"x"`), không trùng lệnh đầu `"x"`; chờ `"DKMT_REFUSED DRAINING"` ở `:1007`; chờ `not alive(r.old["mcpPid"])` ở `:1010`.
  - `late_command_reopens_the_gate` (`test_dkmt.py:1017-1024`): giữ lệnh bằng `held` tới sau `status == 409 and body["running"] == ["echo"] and r.works()`, rồi mới xoá `held` và kiểm `answer() == "x"`.
  - `force_stops_at_once` (`test_dkmt.py:957-961`): chỉ bấm giờ sau `r.running(...)`; `< 25` s tách với `DRAIN_LIMIT = 30s` (`http_server.rs:25`).
  - `shutdown_needs_the_secret` (`test_dkmt.py:1026-1052`) và `Rig.children_gone` (`test_dkmt.py:886-889`) dùng `wait_until` 60 giây. Trong `answered()`, `URLError` là lớp con của `OSError` nên vòng thử lại chỉ nuốt lỗi kết nối trong lúc bridge chưa mở (và kiểm `p.poll() is None`), sau đó khẳng định `got == [403]`.
  - `late_answer_does_not_hide_a_loss` (`test_dkmt.py:621-627`): chờ `len(far.seen) == 3` rồi mới gửi lệnh thứ ba; `wait=10` dư 9 giây so với `CUT` (1 giây).
  - `the_limit_of_connections_comes_back` (`test_dkmt.py:629-643`): dùng `threading.Event` (`go.wait(60)`), chờ đủ `2 + 8` lệnh `tool` rồi mới ngủ 0,5 giây để phát hiện lệnh thừa; `finally: go.set()`.
  - `heard_for_25_s` (`test_dkmt.py:578-584`): cố định `performance.now()` theo tệp `clock`, kiểm đúng biên `0` (`health tool`), `24000` (`tool`), `50000` (`health tool`).
- **`dung-cong-da-nha`:**
  - `closed_port()` (`test_dkmt.py:66-83`) chọn ngẫu nhiên 500 cổng trong `range(20000, 32000)` (thấp hơn dải tự cấp mặc định Linux `32768` và Windows `49152`), không bật `SO_REUSEADDR`, giữ socket UDP `("127.0.0.1", port)` trong `HELD_PORTS` tới hết lượt chạy và chỉ thử `bind` TCP (không `listen`/`connect`, không sinh `TIME_WAIT`). Hai tiến trình `test_dkmt.py` cùng máy (Linux lẫn Windows) cùng bị từ chối khi bind UDP trùng cổng; nếu `s.bind` lỗi thì `mine.close()` chạy trước `continue`.
  - Mọi chỗ còn lại tạo server đều dùng cổng `0` và giữ tới lúc `close()` (`Host` `:173`, `RawPort` `:189`, `Far` `:522`); cả ba chỗ cần cổng đóng/chưa mở (`dead_port` `:246`, `Rig.start` `:859`, `shutdown_needs_the_secret` `:1032`) đều dùng `closed_port()`.
  - `stray` (`test_dkmt.py:265-266`) bỏ đủ ba header khoá viết thường (`authorization`, `x-tunnel-authorization`, `x-dkmt-secret`; khớp `Host.handled` ở `:141`).
- **`loi-cau-hinh-bao-sai`:**
  - Node (`dc-mcp-server.mjs`): `ConfigError` (`:403-405`) kế thừa `Error` và gắn `dkmtStage = 'pre_exec'`, được dùng tại `assertHeaderSafeAscii` (`:413`), `validateEndpointUrl` (`:434`, `:437`, `:440`), `parseProxyUrl` (`:1089`, `:1099`), `chooseProxy` (`:1115`), `openHttpsViaConnectProxy` (`:1185`). `openViaRoute` (`:1164`) không bỏ qua proxy khi gặp `ConfigError` (không có `dkmtProxyUnreachable`); `finishErr` (`:1363`) giữ nguyên prototype và `dkmtStage`; `sayHello` (`:1760`) nhận bằng `instanceof ConfigError` trên cả lần đầu và lần thử lại sau làm mới token. `handleRequest` (`:2402`, `:2464`), `handleListDevices` (`:2316`) và `mintConnectToken` (`:1961`) giữ nguyên hành vi (Node không có lệnh ngắt kết nối hay `benchmark`).
  - Python (`dc-router.py`): `_say_hello` (`:2102-2103`) bắt `IdentityConfigError` và trả `(str(exc), renewed)`, đi qua `_call_primary` (`:2277-2279`) với `stage="pre_exec"`. Đã rà mọi `raise IdentityConfigError` trong `dc-router.py` (`:100-1200`, `:2340-3023`) đều mang chuỗi thông báo không rỗng. Đường dự phòng (`:2559-2561`), `run_list_devices`/`_probe_channel` (`:2109`), `run_benchmark` (`hello=False` ở `:2799`, `:2813`) và `_mint_connect_token` (`:1994`) giữ nguyên hành vi (Python không có lệnh ngắt kết nối).
  - `py:wrong_setting` (`test_dkmt.py:1238-1249`) chạy trọn `main()`, kiểm `rc=20`, `"Invalid setting" in r.out`, `"host_unreachable" not in r.out`, `not r.relay.seen`.
- **`ca-test-mat-rang`:**
  - `PRELOAD` (`test_dkmt.py:537-546`) chỉ thay `tls.connect` (vẫn mở TCP thật và phát `secureConnect` qua `setImmediate`, khớp cả hai nhánh `sock.connecting` và `else if (hello)` ở `dc-mcp-server.mjs:1557-1580`) và `performance.now` (chỉ đọc tệp `clock` khi tồn tại — chỉ `heard_for_25_s` tạo). Không ca nền nào nạp `PRELOAD`.
  - Chọn ca Node bằng `router[-1].endswith(".mjs")` (`test_dkmt.py:658`) chỉ khớp `node-mcp`. Đủ 7 ca mới khớp S7 (`heard_for_25_s`, `https`, `https:silent`, `proxy`, `proxy:silent`, `proxy:bad_credentials`, `py:wrong_setting`).
  - `far:https` đặt cả `HTTPS_PROXY` nên nếu `chooseProxy` quên bỏ qua loopback thì `far.kinds()` sẽ có `connect` và đỏ ngay.
  - Chuỗi khớp `cu` của cả 13 đột biến trong `IN/dot-bien.py:16-33` đều khớp đúng dòng trong mã nguồn đã đọc (`dc-mcp-server.mjs:1399,1570-1572,1578-1579,1740,1760`, `dc-router.py:2102-2105`, `fileguard.rs:64,82,101,116`, `supervisor.rs:481`).
- **`test-treo-hoac-ro-ri`:**
  - `run_case` (`test_dkmt.py:268-270`) luôn đóng `(relay, third, here)` kể cả khi `dead=True`.
  - `the_limit_of_connections_comes_back` (`test_dkmt.py:637-642`) luôn gọi `go.set()` trong `finally`.
  - `shutdown_needs_the_secret` (`test_dkmt.py:1049-1052`) luôn `p.kill(); p.wait()`.
  - Các ca `hostd` dùng `with Rig(...) as r:` sẽ `stop --force` khi đỏ giữa chừng, ngắt kết nối làm luồng nền `in_background` nhận `OSError` và thoát; `held`/`hold` nằm trong `r.home` thuộc `TemporaryDirectory` của `main()`.
  - `preloaded` (`test_dkmt.py:573-576`) tạo thư mục dưới `tmp`. `closed_port` đóng `mine` ngay khi `OSError`.
- **`pham-vi-va-trinh-bay`:**
  - `IN/ma-diff.patch` chỉ chạm đúng 3 tệp trong `write_set` (`IN/r2.md:139-143`): `dc-mcp-server.mjs`, `dc-router.py`, `test_dkmt.py`; không chạm `rust/` hay `bin/`. Các chú thích/docstring mới khớp mã (ngoại trừ điểm docstring nhỏ của `shut_down()` đã gộp vào F01).

---

## Không đo được

- Phiên review chỉ đọc, không chạy lệnh terminal nên không tự chạy `test_dkmt.py`, `IN/may-cham.sh`, `IN/va-cham.py`, `IN/dot-bien.py`, `IN/ten-ca.py`, `git diff --numstat` hay kiểm SHA-256 của `IN/r2.md` / `IN/ban-thu.patch` / kiểm đối chiếu byte của clone với commit `4646da79b9d5c237b530b7775c81a7268c7a5f09`. Mọi kết quả chạy nêu trong `IN/r2.md` (A1–A5, số dòng `193/60` của bản vá thử) là lời khai của người viết mã.
- Hành vi thực tế trên Windows (chưa đo dải cổng tự cấp thực tế, hành vi giữ UDP của `closed_port()`, và chưa kiểm nghiệm bộ `test_dkmt.py` trên Windows/CI).
- Nguyên nhân gốc thật của lần đỏ `py:port_taken_by_other_bridge` trên CI job `159847576008` (đã ghi ở `IN/r2.md:177`).
- Chưa đọc trực tiếp tệp định nghĩa ADR-0069; cấu trúc JSON tuân theo mô tả tường minh trong `prompt.snapshot` và mẫu đã qua trong `IN/verdict-dac-ta-2.md` / `IN/ma-1.VERDICT.md`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-test-chap-chon",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "4646da79b9d5c237b530b7775c81a7268c7a5f09",
  "luc": "2026-12-25T04:20:00Z",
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
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "nhan": "VÁ HỜ",
      "bang_chung": "IN/sua-luot-1.patch; test_dkmt.py:971-975,986-987 (da thu hep 409 va sua assert None, nhung 'Commands still running' va 'Cannot tell whether terminal sessions are open' khong rang theo held/hold va answer[1]['error'] thieu kiem tra kieu dict/khoa error trong khi in_background o :906 chi bat OSError)"
    }
  ]
}
```

KET_LUAN: approve

VERDICT: changes_requested

- **Commit đã review:** `b12e0e23c7eec47b6c7abff35d69d5902bc4cd6a` (nền: `679d621a0f2a48bc47a15afc313e052aace76070`)
- **Đặc tả đối chiếu:** `IN/dac-ta.md` (r4, sha256 `456e76f756cb45bc4e6fa20fac48d218501e449fdb67b0dcbdb8eee189c18b90`), kèm `IN/dac_ta-4.VERDICT.md` (DA2 đã được mã xử lý tại `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1574-1575`).
- **Phiên review:** chỉ đọc, không chạy lệnh terminal, không ghi/sửa tệp; kết quả test, đột biến và số đo độ trễ xếp vào mục "Không đo được".

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `ma-20-khi-lenh-da-gui` | Không đường nào trả mã `20`, `10` hay `FALLBACK_REQUIRED` sau khi `POST /mcp` có thể đã tới máy đích, và không gửi lại lệnh có tác dụng phụ | 15 (3 router ×: thăm dò, socket `/health` tái dùng, gzip resend, làm mới token, daemon/IPC, ép kênh, `fallbackMcpUrl`) | — | `dong` | — |
| `dau-con-moi-sai` | Dấu 25 s chỉ ghi sau khi nhận trọn câu trả lời hợp lệ có tên, đúng khóa `(base_url, pc)`, xóa đúng khi lỗi/mất trả lời và không bị phản hồi cũ ghi đè | 9 (`Heard`/`HEARD` Rust & Node, `ask`/`askHost`, `list_devices`, `benchmark`, `call_nearest`, `fallbackMcpUrl`) | `F02` | `mo` | `P3` |
| `lan-hoi-khac-dac-ta` | D1, D3, D4, D5, D7, D8 khớp đặc tả trên cả ba router (kể cả tách hạn trên đường proxy của Node, `401` không tên xét header+thân, giới hạn một lần làm mới do 401, loopback theo cờ) | 18 (6 quyết định × 3 router) | `F03` | `mo` | `P3` |
| `hoi-quy-duong-cu` | Hành vi cũ ngoài đặc tả (`list_devices`, `doctor`, `benchmark`, `cloud.rs`, `relay_refused_token`, `maxSockets`, `HTTP/1.0`, thông báo lỗi) không bị hỏng hay đổi sai | 8 | `F01`, `F04` | `mo` | `P2` |
| `ca-test-mat-rang` | Mỗi tiêu chí A1–A15 (trừ A12 CI, A14 đo tay) và nhánh vá mới đều có ca kiểm + đột biến buộc đỏ đúng lý do, ít nguy cơ đỏ oan | 16 (A1–A15 gồm A9b/A9c + `IN/dot-bien.py`) | `F05` | `mo` | `P3` |
| `pham-vi-va-trinh-bay` | Đúng 11 tệp `write_set`, ≤ 450 dòng thêm, chú thích và tài liệu khớp hành vi | 11 | — | `dong` | — |

---

## Chi tiết finding

### F01 — `P2` — `hoi-quy-duong-cu`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs:975-977`, `router.rs:1362-1363`, `router.rs:1382-1384`, `router.rs:1402-1406`, `router.rs:1409-1419` (đối chiếu `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2273`, `dc-router.py:2283`, `dc-router.py:2800-2802` và D7 trong `IN/dac-ta.md`).
- **Cơ chế hỏng:** Đặc tả D7 chốt *"`benchmark` đã hỏi `/health` nên không đổi"*. Bản Python đã thêm cờ `hello: bool = True` cho `_call_primary` và truyền `hello=False` trong `run_benchmark`. Bản Rust không có cờ tương ứng trong `call_primary`, nên mọi lệnh công cụ trong `benchmark` (4 bước trong vòng lặp + `list_processes` sau vòng lặp) vẫn chạy `ask_health(..., fresh = true, limits = (connect, read.min(5s)))` bất cứ khi nào `pool.heard()` chưa có dấu hoặc dấu vừa bị xóa bởi một bước hỏng.
- **Kịch bản hỏng cụ thể:**
  1. **Trạng thái đầu:** máy đích trả `GET /health` không có tên (hoặc chậm > 5 s), còn `POST /mcp` trả kết quả bình thường; chạy `dkmt-router benchmark --device ME --timeout 20 --iterations 1`. (Hoặc máy đích tắt hoàn toàn, chạy `--iterations 5`.)
  2. **Thứ tự việc:** `benchmark` gọi `request_health` (`router.rs:1362-1363`); câu trả lời không có tên/hết hạn nên `pool.heard()` không ghi dấu (hoặc tăng `losses`, xóa dấu). Tiếp đó vòng lặp gọi `call_primary` cho `get_config`, `list_directory`, `start_process` (`router.rs:1382-1384`) rồi `list_processes` (`router.rs:1409-1419`). Ở mỗi lần gọi, `router.rs:975-977` mở kết nối mới gửi lại `GET /health` với trần 5 s.
  3. **Kết quả sai:** (a) so với nền Rust và Python hiện tại (đều bỏ qua mẫu `health` và chạy xong các công cụ với mã `0`), Rust ứng viên chặn mọi lệnh công cụ bằng `host_unreachable`, thu 0 mẫu và thoát mã **`10`** (`router.rs:1402-1406`); (b) với máy tắt và `--iterations 5`, Rust gửi `5 + 3×5 + 1 = 21` yêu cầu `GET /health` (mỗi lần mở kết nối mới, chờ tới `connect + 5 s`) thay vì `5`, và làm gãy việc tái dùng kết nối nếu giữa `benchmark` có một bước công cụ lỗi.
- **Đề xuất vá cả lớp:** thêm tham số `hello: bool` cho `call_primary` (hoặc tách hàm nội bộ không hỏi trước) trong `router.rs` giống `dc-router.py:2273`, truyền `false` ở cả hai điểm gọi trong `benchmark` (`router.rs:1382-1384` và `router.rs:1409-1419`). Thêm ca `benchmark` trong `test_dkmt.py` với `/health` không tên (hoặc chậm 6 s) và `/mcp` sống (đòi mã `0`, đúng `iterations` lần `GET /health`), kèm đột biến bật lại `hello = true` ở `benchmark` của Rust và Python.

### F02 — `P3` — `dau-con-moi-sai`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs:165-169`, `router.rs:196-198`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1770-1781`.
- **Cơ chế hỏng:** Khi server trả trọn vẹn HTTP (ví dụ `200` hoặc `502` có đủ `Content-Length`) kèm header `X-DKMT-Actual-Computer` khớp tên máy đích nhưng thân JSON hỏng (không phải JSON/SSE hợp lệ), `parse_body_object` / `parseBodyObject` trả `None` / `null` nhưng `check` vẫn trả `pc = "FAR-PC"`. Vì `ask` (`router.rs:167`) và `askHost` (`dc-mcp-server.mjs:1779-1780`) chỉ xét `!a.pc.is_empty()` / `pc`, dấu 25 s vẫn được ghi/giữ thay vì xóa như câu chữ *"thân hỏng"* trong D6 (khác với thân bị cắt EOF hoặc gzip lỗi vốn đi nhánh `Err`/throw).
- **Bằng chứng:** `router.rs:167` (`let named = matches!(&asked, Ok(Ok(a)) if !a.pc.is_empty());`) và `dc-mcp-server.mjs:1780` (`else if (heard.losses === began) heard.at = performance.now();`).
- **Đề xuất vá cả lớp:** tách khái niệm "có tên" cho D3 (chấp nhận cả non-JSON như `401` văn bản) với "nhận trọn thân hợp lệ có tên" cho việc ghi dấu D2/D6 (hoặc khi làm rõ đặc tả D6 thì chỉ định rõ "thân hỏng" là lỗi tầng truyền/giải mã).

### F03 — `P3` — `lan-hoi-khac-dac-ta`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2104`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1754` (so với `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs:563`).
- **Cơ chế hỏng:** Khi có lỗi cấu hình/danh tính xảy ra bên trong bước hỏi `/health` (ví dụ `IdentityConfigError` hoặc lỗi mã hóa proxy credentials ở `dc-mcp-server.mjs:1180`), Rust giữ nguyên `e.is_identity` (`router.rs:563`) để thoát mã `2`, còn Python (`except Exception as exc:`) và Node (`err instanceof WrongPcError ? err : off(err.message)`) bọc thành `host_unreachable` (`pre_exec` → mã `20` / `FALLBACK_REQUIRED`). Trong đa số trường hợp `_validate_proxy_for_url` / `chooseProxy` đã chặn sớm trước đó, nên chỉ là khe hở biên.
- **Đề xuất vá cả lớp:** ở `dc-router.py:2104` thêm `except IdentityConfigError: raise`; ở `dc-mcp-server.mjs:1754` gắn cờ lỗi cấu hình (`isIdentity`) và không đổi sang `host_unreachable` để cả ba router thống nhất.

### F04 — `P3` — `hoi-quy-duong-cu`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1391-1398`, `dc-mcp-server.mjs:1531`.
- **Cơ chế hỏng:** Với `hello = true`, code lưu `maxSockets` rồi gán tạm `agentVal.maxSockets = Infinity` trên agent dùng chung (`SHARED_HTTP_KEEPALIVE_AGENT`, `SHARED_HTTPS_KEEPALIVE_AGENT`, hoặc proxy agent) trước `transport.request(reqOpts, ...)`, sau đó mới gán lại ở dòng `1531` mà không bọc `try ... finally`. Nếu `transport.request` ném lỗi đồng bộ (ví dụ header không hợp lệ), `agentVal.maxSockets` bị giữ ở `Infinity` vĩnh viễn trong tiến trình.
- **Đề xuất vá cả lớp:** bọc lời gọi `transport.request(...)` bằng `try { ... } finally { if (hello) agentVal.maxSockets = maxSockets; }` và kèm một ca đơn vị ép `transport.request` ném lỗi đồng bộ nếu muốn khóa.

### F05 — `P3` — `ca-test-mat-rang`
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:469-470`, `test_dkmt.py:527`, `test_dkmt.py:585`, `test_dkmt.py:1121-1126`; `IN/dot-bien.py:63`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs:1304-1320`.
- **Cơ chế hỏng (gom chung các lỗ hổng răng ca kiểm / đột biến của gói test):**
  1. **Nhánh vá `DA2` qua proxy ở Node chưa được khóa:** `dc-mcp-server.mjs:1574-1575` (`else if (hello) { limitTotal(timeoutMs); }`) không có ca `far:` nào đi qua proxy trong `test_dkmt.py`, cũng không có đột biến tương ứng trong `IN/dot-bien.py`.
  2. **Phần sửa `POST /mcp` trả 401 có tên trong thân chưa được khóa:** `test_dkmt.py:585` (`named_401_in_body`) chỉ đặt 401 trên `/health` và tắt auto-refresh (`DKMT_DISABLE_TOKEN_AUTOREFRESH=1`). Hoàn tác `dc-router.py:2256` (`rpc_obj` → `None`) hoặc hoàn tác `relay_refused_token` ở `POST /mcp` của Rust/Node về chỉ xét header sẽ không làm ca nào đỏ.
  3. **`docs:exit_20` thiếu một nửa ràng buộc của A13:** `test_dkmt.py:1121-1126` không khẳng định `SKILL.md` còn chứa `"chắc chắn chưa thực thi trên máy đích"`.
  4. **Đua luồng nhỏ trong máy chủ giả `Far`:** `test_dkmt.py:469-470` gọi `outer.seen.append(...)` rồi mới `outer.kinds().split().count(kind)` không dưới `threading.Lock`; hai yêu cầu đến sát nhau có thể nhận cùng số thứ tự.
  5. **Đột biến yếu và biên thời gian:** `IN/dot-bien.py:63` (`rs_giu_ket_noi_http10`) để `dich = None` (chấp nhận mọi ca đỏ bất kỳ ở `wrong_pc:relay:`); `test_dkmt.py:527` (`< 12`) trên `far:slow_tool` (`wait=7`) chỉ dư ~4–5 s cho cả khởi động tiến trình/daemon trên runner Windows chậm; `HEARD` của Node không có unit test mốc 24 s / 26 s và cách ly khóa như `who_was_heard_recently` (`http_pool.rs:1304-1320`).
- **Đề xuất vá cả lớp:** thêm ca `far:` qua CONNECT proxy giả cho Node (hạn kết nối 10 s + đột biến xóa `dc-mcp-server.mjs:1574-1575`), ca `401` mang `pc` trong thân ở `POST /mcp` khi auto-refresh bật (POSIX), bổ sung assertion câu A13 trong `SKILL.md`, bọc `threading.Lock` quanh đếm của `FarHandler`, và gán `dich` rõ cho `rs_giu_ket_noi_http10` (hoặc tách đột biến nếu giữ thay đổi `HTTP/1.0`).

---

## Đã kiểm và sạch

- **`ma-20-khi-lenh-da-gui`:**
  - Rust (`router.rs:975-982`, `http_pool.rs:529-546`, `http_pool.rs:563-566`): `/health` gọi `request_fresh` (`fresh = true, keep = true`) nên không lấy kết nối cũ và không có vòng retry; `not_there` trả `PreExec` trước khi gửi `POST /mcp`. Nếu kết nối mở bởi `/health` bị đóng khi `POST /mcp` dùng lại, công cụ có tác dụng phụ (`allow_stale_retry == false`) trả `Stage::PostSend` (mã `4`), không gửi lại và không trả `20`/`10`. Gzip resend (`router.rs:394-404`) chỉ chạy khi `400/415` kèm `executed: false`. Daemon/IPC không đổi. `--force-transport devtunnel` và `fallbackMcpUrl` đúng đường `PreExec`.
  - Python (`dc-router.py:2256`, `dc-router.py:2283-2305`): không giữ kết nối; `_say_hello` chỉ trả `pre_exec` khi chưa gửi `POST`; `WrongPc` kế thừa `BaseException` nên không bị `except Exception:` nuốt; `POST /mcp` giữ `rpc_obj` ở nhánh 401 `pre_exec` nên không làm mới token sai khi 401 có tên trong thân.
  - Node (`dc-mcp-server.mjs:1391-1398`, `dc-mcp-server.mjs:1558-1578`, `dc-mcp-server.mjs:2497`, `dc-mcp-server.mjs:2513`): `sayHello` phá `freeSockets` khớp `${targetHost}:${port}:` và đặt `allowStaleSocketRetry = false`; sau khi sang `POST`, `phase = 'post_send'` và công cụ có tác dụng phụ không retry.
- **D2/D6 khóa, bộ đếm mất và song song:**
  - Rust `Heard` (`http_pool.rs:450-475`) và Node `HEARD` (`dc-mcp-server.mjs:1731-1782`) dùng đồng hồ đơn điệu (`Instant`, `performance.now()`), ngưỡng 25 s (`MAX_IDLE_AGE`, `HEARD_FOR_MS`), khóa `base_url + pc.to_lower`, cắt `/health` và `/mcp` (URL gốc đã bỏ `/` cuối tại `basics.rs:315`, `dc-router.py:162`, `dc-mcp-server.mjs:437`), tăng bộ đếm `losses` khi mất câu trả lời và chỉ ghi lại khi `entry.0 == began` (`losses === began`). Rust nhả mutex `pool.heard()` trước khi thực hiện I/O mạng nên không deadlock.
  - `list_devices` dùng `ask` / `askHost` đúng hợp đồng D2/D6; `handleListDevices` (`dc-mcp-server.mjs:2309`) dùng `relayRefusedToken(res)` xét cả header lẫn thân.
- **D1, D3, D4 (gồm DA2), D5, D7 (trừ Rust `benchmark` ở F01), D8:**
  - Cả ba router chấp nhận mọi mã HTTP có tên ở `/health` (`router.rs:559`, `dc-router.py:2097`, `dc-mcp-server.mjs:1758`), trả mã `3` khi sai máy (0 `POST`), tách hạn kết nối và hạn `min(5 s, read)` tính sau khi kết nối xong (kể cả nhánh `useProxy` của Node tại `dc-mcp-server.mjs:1574-1575` đã khắc phục DA2 vì `openViaRoute` trả `tlsSock` sau `secureConnect` với `sock.connecting === false`).
  - Thông điệp lỗi D5 khớp (`host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng; ...`).
  - D8: giới hạn một lần làm mới token do 401 tính chung lần hỏi và lần gửi lệnh (`!renewed` tại `router.rs:984`, `dc-router.py:2303`, `dc-mcp-server.mjs:2513`); 401 không tên trả `http_401`.
  - Loopback nhận biết bằng cờ `tunnel.loopback` / `tunnel.get("loopback")`, không theo `127.0.0.1`.
- **`pham-vi-va-trinh-bay`:**
  - Đúng **11/11** tệp của `write_set` trong `IN/diff.patch`.
  - Đếm tay số dòng `+` từ `IN/diff.patch`: `SKILL.md` 1 + `bin/SHA256SUMS` 5 + `references/devtunnel.md` 1 + `http_pool.rs` 71 + `router.rs` 72 + `dc-mcp-server.mjs` 82 + `dc-router.py` 47 + `test_dkmt.py` 171 = **450 dòng thêm** (vừa chạm trần 450; khi vá F01 cần kiểm lại bằng `git diff --numstat`).
  - `SKILL.md:27` và `references/devtunnel.md:151` chứa đủ cụm mô tả A13 và giữ `"chắc chắn chưa thực thi trên máy đích"` ở `SKILL.md`. Chú thích mới khớp mã.
  - Lưu ý nhỏ ngoài đặc tả: `http_pool.rs:685-687` thêm `connection: close` cho phản hồi `HTTP/1.0` chưa khai `connection` (thay đổi phòng thủ hợp lý để không đưa socket đóng vào pool, dù không ghi trong đặc tả; cạnh RFC 7230 nếu server gửi `Connection` giá trị lạ khác `keep-alive` vẫn không bị chèn `close`).

---

## Không đo được

- Không chạy `test_dkmt.py`, `cargo test`, `IN/dot-bien.py` và không chạy `build-release.sh --check` (A12 do CI kiểm) vì phiên review chỉ đọc và cấm chạy lệnh terminal.
- Không kiểm nội dung nhị phân và mã băm của 3 tệp trong `bin/` (chỉ thấy `bin/SHA256SUMS` đổi từ `src-87ee111ffc2c` sang `src-dae89df76cec`).
- Không kiểm chính xác tổng dòng thêm bằng `git diff --numstat` (chỉ đếm tay từ `IN/diff.patch`: 450 dòng).
- Không xác minh độc lập hành vi nội bộ của `http.Agent.addRequest` trong phiên bản Node thực tế sau khi gọi `idle.forEach((sock) => sock.destroy())` (`dc-mcp-server.mjs:1395`).
- Không đo tay A14 (cloud → Desktop, nghỉ 1 s và 30 s) và chưa kiểm hành vi relay devtunnel thật khi máy đích tắt/ngủ/mất mạng.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-may-tat",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "b12e0e23c7eec47b6c7abff35d69d5902bc4cd6a",
  "luc": "2026-12-24T21:42:37Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "hoi-quy-duong-cu",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "dau-con-moi-sai",
      "muc": "P3"
    },
    {
      "id": "F03",
      "class_slug": "lan-hoi-khac-dac-ta",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "hoi-quy-duong-cu",
      "muc": "P3"
    },
    {
      "id": "F05",
      "class_slug": "ca-test-mat-rang",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "ma-20-khi-lenh-da-gui",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "dau-con-moi-sai",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "lan-hoi-khac-dac-ta",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "hoi-quy-duong-cu",
      "finding_ids": ["F01", "F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": ["F05"],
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

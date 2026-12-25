VERDICT: approve

- **Commit đã review:** `32dd730ce957edceb8675696352fa5f084f0809b` (nền: `679d621a0f2a48bc47a15afc313e052aace76070`)
- **Đặc tả đối chiếu:** `IN/dac-ta.md` (r4, sha256 `456e76f756cb45bc4e6fa20fac48d218501e449fdb67b0dcbdb8eee189c18b90`), kèm `IN/dac_ta-4.VERDICT.md` (DA2 đã được mã xử lý tại `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1579-1580`).
- **Lượt trước:** `IN/ma-3.VERDICT.md` (`approve`) trên `be3575385d76c9dd87df9c90da526bf2fe7ea896`; phần sửa từ lượt 3 tới lượt 4 qua `IN/sua-luot-3.patch` chỉ chạm `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`.
- **Phiên review:** chỉ đọc (không chạy lệnh terminal, không ghi/sửa tệp); chỉ đọc tệp trong clone và `IN`. Kết quả chạy test, đột biến và số đo độ trễ xếp vào mục "Không đo được".

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F03** (`lan-hoi-khac-dac-ta`, P3 ở lượt 3) — **CHƯA VÁ**
  - `IN/sua-luot-3.patch` không chạm `dc-mcp-server.mjs` hay `dc-router.py`. Tình trạng giữ nguyên như lượt 3 (đã khai trong PR): lỗi `Invalid proxy credentials encoding` tại `dc-mcp-server.mjs:1180` không còn bị bọc `host_unreachable` nhưng `notThere` vẫn dùng regex `/^Invalid /.test(err.message)` tại `dc-mcp-server.mjs:1755` thay vì cờ cấu trúc như `e.is_identity` (`router.rs:563`); nhánh fallback mặc định ở `dc-mcp-server.mjs:2739` là `'post_send'`. Python `dc-router.py:2102-2104` vẫn bắt rộng `except Exception` (không có `except IdentityConfigError: raise` phòng thủ). Giữ mở **F03** ở mức **P3**.
- **F05** (`ca-test-mat-rang`, P3 ở lượt 3) — **CHƯA VÁ**
  - `IN/sua-luot-3.patch` không bổ sung ca kiểm hay sửa `IN/dot-bien.py`. Tình trạng giữ nguyên như lượt 3 (đã khai trong PR): `IN/dot-bien.py:58` (`js_tong_hai_han`) chỉ đột biến nhánh `http` `connect` (`dc-mcp-server.mjs:1565`), chưa phủ `secureConnect` (`:1573`) hay `useProxy` (`:1579-1580`); chưa có ca TLS + CONNECT proxy cho nhánh `useProxy` của Node, unit test riêng cho `HEARD` của Node, hay ca `Invalid proxy credentials encoding` qua `sayHello` (vướng trần 450/450 dòng); `the_limit_of_connections_comes_back` (`test_dkmt.py:562-566`) vẫn dùng `== 8` (hơi chặt trên máy chậm) và lọc `"node" in router[0]` (`test_dkmt.py:580`, dời từ dòng 584 do gọn 4 dòng phía trên). Giữ mở **F05** ở mức **P3**.

*(Bản ghi `IN/ma-3.VERDICT.md` chỉ còn 2 finding mở là `F03` và `F05`; `F04` và `F06` đã đóng ở lượt 3.)*

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `ma-20-khi-lenh-da-gui` | Không đường nào trả mã `20`, `10` hay `FALLBACK_REQUIRED` sau khi `POST /mcp` có thể đã tới máy đích, và không đường nào gửi lệnh hai lần | 15 (3 router ×: thăm dò, socket `/health` tái dùng, gzip resend, làm mới token, daemon/IPC, ép kênh, `fallbackMcpUrl`) | — | `dong` | — |
| `dau-con-moi-sai` | Dấu 25 s chỉ ghi sau khi nhận trọn câu trả lời hợp lệ có tên, đúng khóa `(base_url, pc)`, xóa đúng khi lỗi/mất trả lời/thân hỏng và không bị phản hồi cũ ghi đè | 9 (`Heard`/`HEARD` Rust & Node, `ask`/`askHost`, `list_devices`, `benchmark`, `call_nearest`, `fallbackMcpUrl`) | — | `dong` | — |
| `lan-hoi-khac-dac-ta` | D1, D3, D4, D5, D7, D8 ở từng router khớp đặc tả (tách hạn 5 s kể cả proxy Node, 401 không tên xét header+thân, 1 lần làm mới do 401, lý do lỗi, loopback theo cờ) | 18 (6 quyết định × 3 router) | `F03` | `mo` | `P3` |
| `hoi-quy-duong-cu` | Hành vi cũ ngoài đặc tả (`list_devices`, `doctor`, `benchmark`, `cloud.rs`, `relay_refused_token`, `maxSockets`, `HTTP/1.0`, thông báo lỗi) không bị hỏng hay đổi sai | 8 | — | `dong` | — |
| `ca-test-mat-rang` | Mỗi tiêu chí A1–A15 (trừ A12 CI, A14 đo tay) và nhánh vá mới đều có ca kiểm + đột biến buộc đỏ đúng lý do, ít nguy cơ đỏ oan | 17 (A1–A15 gồm A9b/A9c + `IN/dot-bien.py` + `hostd:waits_for_the_command` + 4 chỗ gọn dòng ở `IN/sua-luot-3.patch`) | `F05` | `mo` | `P3` |
| `pham-vi-va-trinh-bay` | Đúng 11 tệp `write_set`, ≤ 450 dòng thêm, chú thích và tài liệu khớp hành vi | 11 | — | `dong` | — |

*(0 P0, 0 P1, 0 P2 mở; 2 P3 mở: `F03`, `F05`; không có finding mới `F07+`.)*

## Chi tiết finding

### F03 — `P3` — `lan-hoi-khac-dac-ta` *(giữ từ lượt 1–3, `CHƯA VÁ`)*
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1180`, `dc-mcp-server.mjs:1755`, `dc-mcp-server.mjs:2739`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2102-2104` (đối chiếu `router.rs:563`).
- **Cơ chế hỏng:** `notThere` ở Node nhận diện lỗi cấu hình bằng regex `/^Invalid /.test(err.message)` thay vì cờ/lớp lỗi có cấu trúc. Nếu sau này phát sinh lỗi đồng bộ bắt đầu bằng `Invalid ` không mang `dkmtStage: 'pre_exec'`, `handleRequest` rơi về `'post_send'` (`OUTCOME_UNKNOWN`); ngược lại, lỗi mạng bắt đầu bằng `Invalid ` sẽ mất tiền tố `host_unreachable`. Trong luồng hiện tại, lỗi cấu hình bình thường đều bị chặn sớm nên chưa gây hỏng thực tế. Python `dc-router.py:2102` vẫn chưa có nhánh `except IdentityConfigError: raise` phòng thủ.
- **Bằng chứng:** `dc-mcp-server.mjs:1755` (`const notThere = (err) => Promise.reject(err instanceof WrongPcError || /^Invalid /.test(err.message) ? err : off(err.message));`), `dc-mcp-server.mjs:1180`, `dc-mcp-server.mjs:2739`, `dc-router.py:2102-2104`.
- **Đề xuất vá cả lớp:** gắn cờ có cấu trúc (ví dụ `isIdentity: true`, kèm `dkmtStage: 'pre_exec'`) cho lỗi cấu hình trong `dc-mcp-server.mjs` và kiểm `err.isIdentity` trong `notThere` giống `router.rs:563`; thêm `except IdentityConfigError: raise` phòng thủ tại `dc-router.py:2102`. Khóa bằng một ca lỗi `Invalid proxy credentials encoding` đi qua `sayHello` kèm đột biến bỏ kiểm cờ.

### F05 — `P3` — `ca-test-mat-rang` *(giữ từ lượt 1–3, `CHƯA VÁ`)*
- **Vị trí:** `IN/dot-bien.py:58`, `IN/dot-bien.py:69-70`; `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:562-566`, `test_dkmt.py:580`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1573`, `dc-mcp-server.mjs:1579-1580`.
- **Cơ chế hỏng:** Không đổi so với lượt 3:
  1. Chưa có ca TLS + CONNECT proxy cho nhánh `useProxy` (`dc-mcp-server.mjs:1579-1580`, DA2) và chưa có unit test riêng cho `HEARD` của Node (vướng trần 450/450 dòng hiện tại).
  2. `js_tong_hai_han` (`IN/dot-bien.py:58`) chỉ đột biến nhánh `http` `connect` (`dc-mcp-server.mjs:1565`), chưa phủ `secureConnect` (`:1573`) hay `useProxy` (`:1579-1580`).
  3. `the_limit_of_connections_comes_back` (`test_dkmt.py:562-566`) kiểm `len(...) == 8` (có nguy cơ đỏ oan trên runner chậm nếu request đầu kết thúc trước khi gửi request thứ 10) và `test_dkmt.py:580` lọc bằng `"node" in router[0]` thay vì kiểm phần tử tên tệp `.mjs`.
  4. Chưa có ca `Invalid proxy credentials encoding` qua `sayHello` (`F03`).
- **Đề xuất vá cả lớp:** ở packet kiểm thử kế tiếp (hoặc khi nâng trần dòng), thêm ca TLS + CONNECT proxy cho Node kèm đột biến `secureConnect`/`useProxy`, unit test cho `HEARD` của Node, ca `Invalid proxy credentials encoding`, nới `far:limit` thành `<= 8` và lọc theo `router[-1].endswith(".mjs")`.

## Đã kiểm và sạch

- **Bản sửa lượt 3 → lượt 4 (`IN/sua-luot-3.patch`, chỉ chạm `scripts/test_dkmt.py`):**
  - **`hostd:waits_for_the_command` (`test_dkmt.py:819-830`):**
    - *`dc.js.log` không thể tồn tại từ trước:* `Rig.__init__` (`test_dkmt.py:739`) tạo thư mục tạm mới cho mỗi ca; `fake_dc` (`bridge.rs:1049-1052`) trả sớm với `initialize`, `tools/list` và mọi `method !== 'tools/call'`, chỉ gọi `fs.appendFileSync(__filename + '.log', line + '\n')` khi có `tools/call`. Không có `tools/call` nào trước `in_background(r.call, "echo", text="done", late_ms=2500)`.
    - *Bất biến đồng bộ đúng:* `fs.appendFileSync` ghi đồng bộ ngay trước `setTimeout(..., a.late_ms || 0)` (`bridge.rs:1052,1070-1076`), sau khi yêu cầu đã qua `guard.gate.enter(&tool)` (`http_server.rs:365`). Khi `(r.home / "dc.js.log").exists()` trả `True`, lệnh `"echo"` chắc chắn đã tới Desktop Commander giả và đang nằm trong cổng drain.
    - *Vẫn bắt được host cắt ngang lệnh:* ngay sau khi `dc.js.log` xuất hiện, ca gọi `r.start()` hoặc `r.run("stop")`; nếu host giết Desktop Commander sớm thì `assert text == "done"` (`test_dkmt.py:828`) đỏ, và với `stop` vẫn kiểm `assert r.children_gone()` (`:830`). Nếu vòng chờ hết 30 s mà `dc.js.log` chưa xuất hiện (ví dụ lỗi gửi/treo), `answer()` vẫn trả lỗi hoặc `DRAINING`, không thể xanh oan.
    - *Lưu ý nhẹ không thành finding:* rủi ro `r.run("stop")` / `r.start()` mất hơn 2,5 s để chạm `/shutdown` trên máy cực chậm là thuộc tính sẵn có của `late_ms=2500` ở nền (thực tế cải thiện so với nền ngủ cố định 0,5 s khi gửi chậm).
  - **Bốn chỗ gọn dòng không đổi nghĩa:**
    1. `test_dkmt.py:471`: `self.close_connection = outer.over.wait(60 if a == SILENT else 1) or True` — vẫn gọi `wait(...)` cùng thời hạn rồi luôn gán `True`.
    2. `test_dkmt.py:557`: `assert far.call() == 0 and far.ask() is time.sleep(0.5)` — cùng thứ tự tác dụng phụ (`far.call()`, sau đó `far.ask()`, sau đó `time.sleep(0.5)`) và `None is None` luôn `True`.
    3. `test_dkmt.py:565`: `assert not far.ask(n) and [far.answer() for _ in range(n)] == n * [0], far.seen` — `far.ask(n)` trả `None` (`not None` là `True`), sau đó vẫn kiểm toàn bộ kết quả.
    4. `test_dkmt.py:568`: gộp gán bộ ba `no, keep, off = ...` không phụ thuộc lẫn nhau, nghĩa y hệt.
  - **`test_dkmt.py:1144`:** `sys.stdout.reconfigure(errors="backslashreplace")` trong `main()` hợp lệ trên Python 3.7+ (repo dùng 3.10+), tránh lỗi `UnicodeEncodeError` khi in lý do tiếng Việt trên console Windows không hỗ trợ UTF-8.
- **`ma-20-khi-lenh-da-gui`:**
  - Rust: `ask_health(..., fresh = true)` đi qua `pool.request_fresh` (`router.rs:187`, `http_pool.rs:544-546`) không lấy kết nối cũ và không retry; `not_there` (`router.rs:558-567`) trả `HttpError::pre(...)` trước `send(tunnel)` (`router.rs:978-981`). Kết nối giữ từ `/health` bị đóng khi `POST` dùng lại thì lệnh có tác dụng phụ không retry (`Stage::PostSend`). Gzip resend (`router.rs:397-405`), `!renewed` (`router.rs:984`), `--force-transport devtunnel` (`router.rs:1056`), `fallbackMcpUrl` (`router.rs:1107`) và `mcp_stdio.rs:288-319` giữ đúng bất biến.
  - Python: không giữ kết nối; `_say_hello` (`dc-router.py:2089-2105`) chỉ trả `pre_exec` trước `POST`; `_call_mcp_http` giữ `rpc_obj` ở `pre_exec` (`dc-router.py:2255`); `!renewed` tại `dc-router.py:2299`.
  - Node: `sayHello` phá `freeSockets` khớp `${targetHost}:${port}:` (`dc-mcp-server.mjs:1391-1395`) và truyền `allowStaleSocketRetry = false` (`:1753`); `POST` đặt `phase = 'post_send'` và lỗi không gắn `dkmtStage` rơi về `'post_send'` (`:2739`), không trả `FALLBACK_REQUIRED` và không gửi lại.
- **`dau-con-moi-sai`:** `Heard` (`http_pool.rs:450-476`, `router.rs:167`) và `HEARD` (`dc-mcp-server.mjs:1735-1786`) đều chỉ ghi/giữ dấu khi có thân JSON object hợp lệ kèm tên máy (`a.body.is_some() && !a.pc.is_empty()`, `res.body && res.pc`), dùng đồng hồ đơn điệu, khóa `(base_url, pc.to_lower)`, ngưỡng 25 s và bộ đếm `losses` chống ghi đè muộn.
- **`lan-hoi-khac-dac-ta` (trừ `F03`):** D1, D3, D4 (gồm tách hạn ở `connect`, `secureConnect` và `else if (hello)` tại `dc-mcp-server.mjs:1565,1573,1579-1580`), D5, D7 (loopback theo cờ `tunnel.loopback`, `benchmark` truyền `hello = false` ở Rust `router.rs:1376,1412` và Python `dc-router.py:2796`) và D8 (401 xét header + thân, 1 lần làm mới do 401 cho cả lệnh) khớp đặc tả.
- **`hoi-quy-duong-cu`:** `maxSockets` khôi phục đồng bộ trong `try ... finally` (`dc-mcp-server.mjs:1396-1404`), `devtunnel_timeout` trên Python (`dc-router.py:2103`), `relay_refused_token` trong `handleListDevices` (`dc-mcp-server.mjs:2310`), chốt `HTTP/1.0` (`http_pool.rs:685-687`), `doctor.rs`, `benchmark` và `list_devices` giữ đúng hành vi.
- **`pham-vi-va-trinh-bay`:** `IN/diff.patch` chạm đúng 8 tệp văn bản (kèm 3 tệp nhị phân trong `bin/`, tổng đúng 11/11 tệp của `write_set` ở `IN/dac-ta.md` §4). Đếm tay số dòng `+` (không tính `+++ `) trong `IN/diff.patch`: `SKILL.md` 1 + `bin/SHA256SUMS` 5 + `references/devtunnel.md` 1 + `http_pool.rs` 68 + `router.rs` 81 + `dc-mcp-server.mjs` 84 + `dc-router.py` 41 + `test_dkmt.py` 169 = **450 dòng thêm** (vừa chạm trần 450; `IN/sua-luot-3.patch` thay đổi ròng `-4 + 3 + 1 = 0` dòng `+`). `SKILL.md:27` và `references/devtunnel.md:151` chứa đủ cụm A13 và giữ `"chắc chắn chưa thực thi trên máy đích"` ở `SKILL.md`. `IN/dot-bien.py` không bị lệch chuỗi hay tên ca nào sau `IN/sua-luot-3.patch`.

## Không đo được

- Không chạy `test_dkmt.py` (kể cả `hostd:waits_for_the_command` và thử nghiệm làm chậm 4 giây do người viết mã khai), `cargo test`, `IN/dot-bien.py` và `build-release.sh --check` (A12 do CI kiểm) vì phiên review chỉ đọc và cấm chạy lệnh terminal.
- Không kiểm nội dung nhị phân và mã băm SHA-256 của 3 tệp trong `bin/` (chỉ xác nhận `bin/SHA256SUMS:1-6` ghi `# build src-f083459c2718`).
- Không đo tổng dòng thêm bằng `git diff --numstat` (chỉ đếm tay từ `IN/diff.patch`: 450 dòng thêm).
- Không xác minh độc lập số đo độ trễ A14 do người viết mã khai, hành vi `http.Agent.addRequest` trong Node thực tế sau `idle.forEach((sock) => sock.destroy())`, và hành vi relay Microsoft devtunnel thật khi máy đích tắt/ngủ/mất mạng.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-may-tat",
  "loai": "ma",
  "luot": 4,
  "doi_tuong": "32dd730ce957edceb8675696352fa5f084f0809b",
  "luc": "2026-12-25T00:50:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F03",
      "class_slug": "lan-hoi-khac-dac-ta",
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
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "lan-hoi-khac-dac-ta",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "hoi-quy-duong-cu",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
  "doi_chieu": [
    {
      "finding_id_truoc": "F03",
      "class_slug": "lan-hoi-khac-dac-ta",
      "nhan": "CHƯA VÁ",
      "bang_chung": "dc-mcp-server.mjs:1180,1755,2739; dc-router.py:2102-2104; router.rs:563"
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "ca-test-mat-rang",
      "nhan": "CHƯA VÁ",
      "bang_chung": "IN/dot-bien.py:58,69-70; test_dkmt.py:562-566,580; dc-mcp-server.mjs:1565,1573,1579-1580"
    }
  ]
}
```

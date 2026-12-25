VERDICT: approve

- **Commit đã review:** `be3575385d76c9dd87df9c90da526bf2fe7ea896` (nền: `679d621a0f2a48bc47a15afc313e052aace76070`)
- **Đặc tả đối chiếu:** `IN/dac-ta.md` (r4, sha256 `456e76f756cb45bc4e6fa20fac48d218501e449fdb67b0dcbdb8eee189c18b90`), kèm `IN/dac_ta-4.VERDICT.md` (DA2 đã được mã xử lý tại `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1579-1580`).
- **Lượt trước:** `IN/ma-2.VERDICT.md` trên `b47a1e22716a0f0e9879984671c81430de371613`, đối chiếu phần sửa qua `IN/sua-luot-2.patch`.
- **Phiên review:** chỉ đọc (không chạy lệnh terminal, không ghi/sửa tệp); chỉ đọc tệp trong clone và `IN`. Kết quả test, đột biến và số đo độ trễ xếp vào mục "Không đo được".

## ĐỐI CHIẾU LƯỢT TRƯỚC

- **F03** (`lan-hoi-khac-dac-ta`, P3 ở lượt 2) — **VÁ HỜ**
  - Biểu hiện chính ở lượt 2 đã hết: `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1755` đổi sang `err instanceof WrongPcError || /^Invalid /.test(err.message) ? err : off(err.message)`. Lỗi `preExecError('Invalid proxy credentials encoding')` (`dc-mcp-server.mjs:1180`) mang sẵn `dkmtStage: 'pre_exec'`, nên không còn bị bọc tiền tố `host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng;`.
  - Còn hở nhỏ: dùng regex `/^Invalid /` trên thông báo lỗi thay vì cờ/lớp lỗi có cấu trúc (so với `e.is_identity` ở `router.rs:563`); nếu có lỗi đồng bộ khác bắt đầu bằng `Invalid ` không mang `dkmtStage` (ví dụ `validateEndpointUrl` ở `dc-mcp-server.mjs:425-434` hoặc `chooseProxy` ở `dc-mcp-server.mjs:1110-1122`, dù bình thường đã được chặn trước ở `parseTunnels` và `handleRequest:2461`), `handleRequest:2738` mặc định `stage = 'post_send'` và sẽ báo `OUTCOME_UNKNOWN`. Python `dc-router.py:2102-2104` vẫn chưa có `except IdentityConfigError: raise` phòng thủ (giữ nhận định lượt 2 rằng khó tới được). Giữ mở **F03** ở mức **P3**.
- **F04** (`hoi-quy-duong-cu`, P2 ở lượt 2) — **ĐÃ VÁ THẬT**
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1396-1405` bỏ hẳn `queueMicrotask`, bọc đồng bộ `transport.request(reqOpts, onAnswer)` trong `send` với `try { ... } finally { if (hello) agentVal.maxSockets = maxSockets; }`. Vì không có `await` bên trong `send` và Node đọc `agent.maxSockets` đồng bộ trong `addRequest`, cả trường hợp ném lỗi đồng bộ lẫn hai lời gọi `tools/call` tới cùng một chunk `stdin` đều khôi phục đúng `maxSockets` (`8` trực tiếp, `4` proxy).
  - Đã khoá bằng ca `far:limit` (`test_dkmt.py:564-569`) và hai đột biến `js_gioi_han_tra_ve_muon`, `js_gioi_han_khong_tra_ve` (`IN/dot-bien.py:62-63`).
- **F05** (`ca-test-mat-rang`, P3 ở lượt 2) — **VÁ HỜ**
  - *Đã sửa:* `IN/dot-bien.py:34-35` đã khớp đúng chuỗi mới của `router.rs:167` và `dc-mcp-server.mjs:1777-1778` (và `IN/dot-bien.py:22` đã khớp `dc-mcp-server.mjs:1755`). Đã thêm `far:lost:broken` (`test_dkmt.py:598`) kèm `rs_dau_khi_than_hong`, `js_dau_khi_than_hong` (`IN/dot-bien.py:64-65`), đổi `far:named_401` sang `say(401, body=CUT)` (`test_dkmt.py:580`) kèm `rs_can_than_moi_nhan_ten`, `js_can_than_moi_nhan_ten` (`IN/dot-bien.py:66-67`), thêm `py_mat_ly_do_het_han` (`IN/dot-bien.py:68`) và kiểm `"devtunnel_timeout"` khi `health == SILENT` (`test_dkmt.py:516`).
  - *Tự kiểm hai lý do ý 3 không sửa:*
    - `rs_giu_ket_noi_http10` để `None` (`IN/dot-bien.py:69-70,92,98`) — **lý do hợp lý**: `BaseHTTPRequestHandler` mặc định trả `HTTP/1.0` rồi đóng kết nối, nên khi bỏ chốt `http_pool.rs:685-687`, các ca `wrong_pc:relay:` đua TCP FIN/RST theo thời điểm, tập ca đỏ thay đổi giữa các lượt chạy; kiểm `any(":wrong_pc:relay:" in x for x in do)` là đúng hướng.
    - Ca CONNECT proxy cho nhánh `useProxy` của Node (`dc-mcp-server.mjs:1579-1580`) và unit test riêng cho `HEARD` của Node — **lý do hợp lý**: diff hiện đúng **450/450** dòng thêm (không còn dư dòng nào trong trần `tran_moi`), `useProxy` đòi máy chủ TLS giả + CONNECT proxy nên chắc chắn vượt trần; `HEARD` đã có `far:asked_once`, `far:lost:*`, `far:late_answer` đo hành vi chạy thật (A7 trong `IN/dac-ta.md` chỉ đòi unit test Rust).
  - *Còn sót nhỏ:* `js_tong_hai_han` (`IN/dot-bien.py:58`) chỉ đột biến nhánh `http` `connect` (`dc-mcp-server.mjs:1565`), chưa phủ `secureConnect` (`:1573`) và `useProxy` (`:1580`); chưa có ca cho `Invalid proxy credentials encoding` ở `sayHello` (`F03`); `far:limit` dùng `== 8` (hơi chặt nếu máy chậm làm xong request đầu trước khi gửi đủ 10 request) và `"node" in router[0]` (`test_dkmt.py:584`). Giữ mở **F05** ở mức **P3**.
- **F06** (`hoi-quy-duong-cu`, P3 ở lượt 2) — **ĐÃ VÁ THẬT**
  - `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2103-2104` khôi phục `why = "devtunnel_timeout" if isinstance(exc, TimeoutError) else f"connection_error: {type(exc).__name__}"` rồi mới giữ `str(exc)` cho `ProxyUnreachable` (kế thừa `ConnectionError` tại `dc-router.py:1283`). Header tệp `dc-router.py:9` yêu cầu Python 3.10+, nơi `socket.timeout` là bí danh của `TimeoutError`.
  - Đã khoá bằng `test_dkmt.py:516` (`health != SILENT or "devtunnel_timeout" in text`) và `py_mat_ly_do_het_han` (`IN/dot-bien.py:68`).

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `ma-20-khi-lenh-da-gui` | Không đường nào trả mã `20`, `10` hay `FALLBACK_REQUIRED` sau khi `POST /mcp` có thể đã tới máy đích, và không đường nào gửi lệnh hai lần | 15 (3 router ×: thăm dò, socket `/health` tái dùng, gzip resend, làm mới token, daemon/IPC, ép kênh, `fallbackMcpUrl`) | — | `dong` | — |
| `dau-con-moi-sai` | Dấu 25 s chỉ ghi sau khi nhận trọn câu trả lời hợp lệ có tên, đúng khóa `(base_url, pc)`, xóa đúng khi lỗi/mất trả lời/thân hỏng và không bị phản hồi cũ ghi đè | 9 (`Heard`/`HEARD` Rust & Node, `ask`/`askHost`, `list_devices`, `benchmark`, `call_nearest`, `fallbackMcpUrl`) | — | `dong` | — |
| `lan-hoi-khac-dac-ta` | D1, D3, D4, D5, D7, D8 ở từng router khớp đặc tả (tách hạn 5 s kể cả proxy Node, 401 không tên xét header+thân, 1 lần làm mới do 401, lý do lỗi, loopback theo cờ) | 18 (6 quyết định × 3 router) | `F03` | `mo` | `P3` |
| `hoi-quy-duong-cu` | Hành vi cũ ngoài đặc tả (`list_devices`, `doctor`, `benchmark`, `cloud.rs`, `relay_refused_token`, `maxSockets`, `HTTP/1.0`, thông báo lỗi) không bị hỏng hay đổi sai | 8 | — | `dong` | — |
| `ca-test-mat-rang` | Mỗi tiêu chí A1–A15 (trừ A12 CI, A14 đo tay) và nhánh vá mới đều có ca kiểm + đột biến buộc đỏ đúng lý do, ít nguy cơ đỏ oan | 16 (A1–A15 gồm A9b/A9c + `IN/dot-bien.py`) | `F05` | `mo` | `P3` |
| `pham-vi-va-trinh-bay` | Đúng 11 tệp `write_set`, ≤ 450 dòng thêm, chú thích và tài liệu khớp hành vi | 11 | — | `dong` | — |

*(0 P0, 0 P1, 0 P2 mở; 2 P3 mở: `F03`, `F05`.)*

## Chi tiết finding

### F03 — `P3` — `lan-hoi-khac-dac-ta` *(từ lượt 1, `VÁ HỜ`)*
- **Vị trí:** `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1180`, `dc-mcp-server.mjs:1755`, `dc-mcp-server.mjs:2738`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py:2102-2104` (so với `router.rs:563`).
- **Cơ chế hỏng:** `sayHello` ở Node đã không còn bọc `Invalid proxy credentials encoding` thành `host_unreachable`, nhưng phân biệt lỗi cấu hình bằng regex `/^Invalid /.test(err.message)` thay vì một cờ/lớp lỗi có cấu trúc. Nếu về sau phát sinh lỗi đồng bộ khác bắt đầu bằng `Invalid ` mà không gắn `dkmtStage: 'pre_exec'` (ví dụ từ `validateEndpointUrl` hoặc `chooseProxy` khi gọi lại trong `httpRequestOnce`), `handleRequest:2738` rơi về `stage = 'post_send'` và trả `OUTCOME_UNKNOWN`; ngược lại nếu thư viện HTTP/TLS phát lỗi mạng bắt đầu bằng `Invalid `, câu thông báo mất tiền tố `host_unreachable`. Trong luồng bình thường, `parseTunnels` và `handleRequest:2461` đã kiểm tra sớm nên chưa xảy ra lỗi thực tế. Ở Python, `dc-router.py:2102` vẫn bắt rộng `except Exception` (không có nhánh phòng thủ `except IdentityConfigError: raise`).
- **Bằng chứng:** `dc-mcp-server.mjs:1755` (`const notThere = (err) => Promise.reject(err instanceof WrongPcError || /^Invalid /.test(err.message) ? err : off(err.message));`), `dc-mcp-server.mjs:1180`, `dc-mcp-server.mjs:2738`, `dc-router.py:2102-2104`.
- **Đề xuất vá cả lớp:** gắn cờ cấu hình rõ ràng (ví dụ `isIdentity: true`, giữ `dkmtStage: 'pre_exec'`) tại các chỗ ném lỗi cấu hình trong `dc-mcp-server.mjs` (và kiểm `err.isIdentity` trong `notThere` như `router.rs:563`), kèm `except IdentityConfigError: raise` phòng thủ tại `dc-router.py:2102`. Khoá bằng một ca lỗi `Invalid proxy credentials encoding` đi qua `sayHello` (kiểm không có `host_unreachable`, kèm đột biến bỏ kiểm cờ).

### F05 — `P3` — `ca-test-mat-rang` *(từ lượt 1, `VÁ HỜ`)*
- **Vị trí:** `IN/dot-bien.py:58`, `IN/dot-bien.py:69-70`; `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py:564-569`, `test_dkmt.py:584`; `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs:1573`, `dc-mcp-server.mjs:1579-1580`.
- **Cơ chế hỏng:** Các lỗ hổng lớn của lượt 2 đã đóng (`dot-bien.py:34-35` khớp mã; thêm `far:lost:broken`, đổi `far:named_401` sang `body=CUT`, thêm đột biến `rs_dau_khi_than_hong`/`js_dau_khi_than_hong`/`rs_can_than_moi_nhan_ten`/`js_can_than_moi_nhan_ten`/`py_mat_ly_do_het_han`, thêm `far:limit`). Phần còn sót đều nhỏ hoặc vướng trần 450 dòng:
  1. Chưa có ca CONNECT proxy + TLS giả khoá nhánh `useProxy` (`dc-mcp-server.mjs:1579-1580`, DA2) và chưa có unit test riêng cho `HEARD` của Node (mốc 24 s / 26 s / cách ly khóa) — xác nhận vượt trần 450/450 dòng hiện tại.
  2. `js_tong_hai_han` (`IN/dot-bien.py:58`) chỉ đột biến nhánh `http` `connect` (`dc-mcp-server.mjs:1565`), chưa phủ `secureConnect` (`:1573`) hay `useProxy` (`:1580`).
  3. `far:limit` (`test_dkmt.py:564-569`) kiểm `len(...) == 8` (trên runner Windows/CI quá tải, nếu request đầu của lượt `n=10` xong sau 0,5 s trước khi request thứ 10 được gửi đi, số cổng có thể `< 8` và đỏ oan; dùng `<= 8` vẫn bắt cả hai đột biến `10 > 8`), và chỉ phủ `SHARED_HTTP_KEEPALIVE_AGENT` (cùng hàm `send` với HTTPS và proxy). Dòng `test_dkmt.py:584` lọc `"node" in router[0]` thay vì kiểm `kind` / tên tệp `.mjs`.
  4. Chưa có ca kiểm `Invalid proxy credentials encoding` ở `sayHello` (`F03`).
- **Đề xuất vá cả lớp:** ở packet kiểm thử kế tiếp (hoặc khi nâng trần dòng), bổ sung ca TLS + CONNECT proxy cho Node kèm đột biến `secureConnect`/`useProxy`, unit test cho `HEARD` của Node, ca `Invalid proxy credentials encoding`, và nới `far:limit` sang `<= 8` kèm lọc theo `router[-1].endswith(".mjs")`.

## Đã kiểm và sạch

- **`ma-20-khi-lenh-da-gui`:**
  - Rust: `ask_health(..., fresh = true)` gọi `pool.request_fresh` (`router.rs:187`, `http_pool.rs:544-546`) không lấy kết nối cũ và không retry; `not_there` (`router.rs:558-567`) trả `HttpError::pre(...)` trước `send(tunnel)` (`router.rs:978-981`). Kết nối giữ từ `/health` mà bị đóng khi `POST` dùng lại thì lệnh có tác dụng phụ trả `Stage::PostSend` (`http_pool.rs:795-801`, mã `4`). Gzip resend (`router.rs:397-405`), `!renewed` (`router.rs:984`), `--force-transport devtunnel` (`router.rs:1056`), `fallbackMcpUrl` (`router.rs:1107`) và `daemon.rs` đều giữ đúng bất biến.
  - Python: không giữ kết nối; `_say_hello` (`dc-router.py:2089-2105`) chỉ trả `pre_exec` trước `POST`; `WrongPc` kế thừa `BaseException` (`dc-router.py:86`); `_call_mcp_http` giữ `rpc_obj` ở `401` (`dc-router.py:2255`); `!renewed` tại `dc-router.py:2299`.
  - Node: `sayHello` phá `freeSockets` khớp `${targetHost}:${port}:` (`dc-mcp-server.mjs:1392-1394`) và đặt `allowStaleSocketRetry = false` (`:1753`); với `POST`, `hello` là `false` nên vào nhánh `phase = 'post_send'` (`:1581-1583`). Kể cả nhánh `notThere` mới (`:1755`) nếu gặp `Invalid ...` không mang `dkmtStage` thì rơi vào `OUTCOME_UNKNOWN` (`:2738`), không trả `FALLBACK_REQUIRED` và không gửi lại.
- **`dau-con-moi-sai`:** Rust `Heard` (`http_pool.rs:453-475`, `router.rs:167`) và Node `HEARD` (`dc-mcp-server.mjs:1739-1745,1772-1784`) đều chỉ ghi/giữ dấu khi thân là JSON object hợp lệ kèm tên máy (`a.body.is_some() && !a.pc.is_empty()`, `res.body && res.pc`), dùng đồng hồ đơn điệu, khóa `(base_url, pc.to_lower)`, ngưỡng 25 s và bộ đếm `losses` chống ghi đè muộn; `far:lost:broken` (`test_dkmt.py:598`) khoá trực tiếp đường xoá dấu khi header đúng nhưng thân JSON hỏng.
- **`lan-hoi-khac-dac-ta` (trừ `F03`):** D1, D3 (`named_401` kiểm header có tên + thân hỏng vẫn gửi `POST`), D4 (tách hạn kết nối và `min(5 s, read)` cả ở `http`, `https` và `useProxy` Node tại `dc-mcp-server.mjs:1565,1573,1579-1580`), D5 (`host_unreachable: máy có thể đã tắt, ngủ hoặc mất mạng; ...`), D7 (loopback theo cờ `tunnel.loopback`, `benchmark` truyền `hello = false` ở cả Rust và Python) và D8 (401 xét cả header lẫn thân, một lần làm mới do 401 cho cả lệnh) đều khớp đặc tả.
- **`hoi-quy-duong-cu`:** `F04` (`maxSockets` khôi phục đồng bộ trong `try ... finally` tại `dc-mcp-server.mjs:1396-1405`) và `F06` (`devtunnel_timeout` tại `dc-router.py:2103-2104`) đã đóng thật. `list_devices`, `doctor.rs`, `benchmark`, `cloud.rs`, `relay_refused_token` ở `handleListDevices` (`dc-mcp-server.mjs:2307`), và chốt `HTTP/1.0` (`http_pool.rs:685-687`) giữ đúng hành vi.
- **`pham-vi-va-trinh-bay`:** `IN/diff.patch` chạm đúng **11/11** tệp của `write_set` trong `IN/dac-ta.md` §4. Đếm tay số dòng `+` (không tính `+++ `) trong `IN/diff.patch`: `SKILL.md` 1 + `bin/SHA256SUMS` 5 + `references/devtunnel.md` 1 + `http_pool.rs` 68 + `router.rs` 81 + `dc-mcp-server.mjs` 84 + `dc-router.py` 41 + `test_dkmt.py` 169 = **450 dòng thêm** (đúng trần 450). `SKILL.md:27` và `references/devtunnel.md:151` chứa đủ cụm A13 và giữ `"chắc chắn chưa thực thi trên máy đích"` ở `SKILL.md`. Chú thích mã và docstring khớp hành vi.

## Không đo được

- Không chạy `test_dkmt.py`, `cargo test`, `IN/dot-bien.py` và `build-release.sh --check` (A12 do CI kiểm) vì phiên review chỉ đọc và cấm chạy lệnh terminal.
- Không kiểm nội dung nhị phân và mã băm SHA-256 của 3 tệp trong `bin/` (chỉ xác nhận `bin/SHA256SUMS` mang `# build src-f083459c2718`).
- Không đo tổng dòng thêm bằng `git diff --numstat` (chỉ đếm tay từ `IN/diff.patch`: 450 dòng).
- Không xác minh độc lập số đo độ trễ A14 do người viết mã khai, hành vi `http.Agent.addRequest` trong bản Node thực tế sau `idle.forEach((sock) => sock.destroy())`, và hành vi relay Microsoft devtunnel thật khi máy đích tắt/ngủ/mất mạng.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-may-tat",
  "loai": "ma",
  "luot": 3,
  "doi_tuong": "be3575385d76c9dd87df9c90da526bf2fe7ea896",
  "luc": "2026-12-24T23:45:00Z",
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
      "nhan": "VÁ HỜ",
      "bang_chung": "dc-mcp-server.mjs:1180,1755,2738; dc-router.py:2102-2104; router.rs:563"
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "hoi-quy-duong-cu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "dc-mcp-server.mjs:1396-1405; test_dkmt.py:564-569; IN/dot-bien.py:62-63"
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "ca-test-mat-rang",
      "nhan": "VÁ HỜ",
      "bang_chung": "IN/dot-bien.py:22,34-35,58,62-70,92,98; test_dkmt.py:516,564-569,580,584,598"
    },
    {
      "finding_id_truoc": "F06",
      "class_slug": "hoi-quy-duong-cu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "dc-router.py:1283,2102-2105; test_dkmt.py:516; IN/dot-bien.py:68"
    }
  ]
}
```

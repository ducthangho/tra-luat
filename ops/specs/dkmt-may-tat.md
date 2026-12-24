tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required
---
kieu: dac_ta_packet
packet_id: dkmt-may-tat
revision: 4
packet_issue: 1895
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm kèm khối nang_tran ở mục 5
---

# dkmt-may-tat r4 — máy đích đã tắt thì báo trong vài giây và chắc chắn chưa gửi lệnh

- `executor`: `claude`, chính phiên Claude Code đang soạn đặc tả này.
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local`; model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: lời chủ kho trong phiên Claude Code ngày 25-12-2026 (giờ Việt Nam), "Mở Issue và soạn đặc tả lỗi dkmt treo
  khi máy tắt", chép ở Issue #1895. Không có dòng kế hoạch, không thuộc Mission nào.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `origin/master` `9e72107b` trên 11 đường dẫn ở mục 4).
- `immutable_baseline`: `9e72107b9b027d2e367b0bed6ae0238a442b4428`.
- `environment`: viết trên Linux (cloud); test chạy trên Linux và Windows.

Đường dẫn trong đặc tả tính từ `.agents/skills/dieu-khien-may-tinh/`. **hostd** là chương trình trên máy đích. **Router** là bên gọi,
có ba bản: `dkmt-router` (Rust, dùng mặc định), `dc-router.py`, `dc-mcp-server.mjs`. **Kênh chính** là devtunnel hoặc địa chỉ
`direct`; loopback và kênh dự phòng Remote Desktop Commander (**RDC**) không phải kênh chính.

**Đổi so với r3** (review lượt 3, hai reviewer, `changes_requested`, đặc tả sha256 `74ca5d5a…`): đây là revision thu hẹp theo `ADR-0069` Q3 mục 1.
Bỏ mục tiêu M8 cùng D9, A16 và `daemon.rs`; DA1/NB1, N2, NB4 đều nằm trong phần bỏ, phần còn lại của việc ấy ở mục 6. DA2/NB3 vào D4, A1; DA3 vào A10; NB2 vào
D4, A8. Không thêm mục tiêu nào. Verdict và bản ghi theo lớp của từng lượt ở `ops/specs/dkmt-may-tat/review/`.

## 1. Phép đo nền

Đo ngày 24-12-2026, từ 17:12Z đến 18:17Z, skill 4.2 (`src-87ee111ffc2c`). "Host im lặng" là máy chủ giả trên cloud nhận kết nối, đọc
yêu cầu rồi không trả lời. Các dòng ghi "(không lưu log)" chép từ màn hình phiên soạn.

| đo gì | kết quả |
|---|---|
| Rust `start_process`, host im lặng (có và không có daemon) | mã 4 sau 66,3 s; host nhận một `POST /mcp`, không có `GET /health` |
| Rust `read_file`, host im lặng | mã 20 sau 66,3 s |
| Rust `start_process --timeout 100`, host im lặng | mã 4 sau 101,1 s |
| `dc-router.py` `start_process`, host im lặng | mã 4 sau 65,2 s |
| `dc-mcp-server.mjs` `start_process`, host im lặng | `OUTCOME_UNKNOWN` sau 65,1 s |
| Rust và Python, `--force-transport devtunnel --timeout 3`, host im lặng | mã 4 sau 3,2 s và 3,1 s |
| Rust `list_devices`, host im lặng | báo `Offline` sau 3,1 s |
| ASUS đã tắt thật, gọi từ Desktop (không lưu log) | `start_process` trả mã 4 (thời gian riêng của lệnh không ghi lại; cả kịch bản 88,8 s); `list_devices` báo `Offline`, cả lệnh 3,2–3,9 s |
| `GET /health` tới máy đang bật, từ cloud, kết nối mới (không lưu log) | Desktop 1,4 s; ASUS 3,2 s (khoảng 13 phút sau khi hostd khởi động) |
| Rust `get_file_info` cloud → Desktop, nghỉ 1 s giữa hai lệnh | 533–553 ms (n=3, bỏ lượt đầu 1436 ms vì phải mở kết nối) |
| Như trên, nghỉ 30 s (kết nối cũ đã bị bỏ sau 25 s) | 1326–1538 ms (n=3) |

## 2. Lỗi

1. Relay nhận kết nối dù máy đích đã tắt. Router gửi luôn `POST /mcp`, chờ hết hạn đọc, rồi vì lệnh đã gửi nên phải trả mã 4. Hạn
   đọc là 65 s, hoặc `timeout_ms` cộng 15 s khi số ấy lớn hơn.
2. Cả ba router đều như vậy.

Rằng relay nhận kết nối khi máy tắt là suy ra: mã 4 chỉ có khi lỗi xảy ra sau lúc gửi, còn lỗi kết nối cho mã 20. Chưa bắt gói tin.

## 3. Quyết định

Tất cả là **đề xuất** của phiên, có hiệu lực khi chủ kho duyệt băm này. **Có tên** nghĩa là câu trả lời đi qua phép kiểm danh tính hiện có của
router (`check_identity`, `_answer_names`, `askHost`: header `X-DKMT-Actual-Computer`, `pc` hoặc `actualPc` trong thân) và cho ra một tên khớp
máy đích.

| mã | quyết định |
|---|---|
| D1 | Trước khi gửi lệnh công cụ qua kênh chính, nếu máy đích không **còn mới**, router gửi `GET /health` và chỉ gửi lệnh khi nhận được câu trả lời có tên. |
| D2 | **Còn mới**: trong 25 s qua, chính tiến trình router này (kể cả daemon) đã nhận trọn một câu trả lời có tên. Dấu ghi **sau** phép kiểm danh tính, không gắn với việc giữ lại kết nối. Khóa của dấu là địa chỉ gốc của kênh (không kèm `/health`, `/mcp`) cộng tên máy trong cấu hình. Mỗi lần xóa dấu (D6) tăng một bộ đếm của khóa ấy; yêu cầu nhớ số đếm lúc bắt đầu, và câu trả lời chỉ được ghi dấu khi số đếm chưa đổi. Không so thứ tự bằng đồng hồ. 25 s bằng `MAX_IDLE_AGE`. |
| D3 | `/health` có tên, mã HTTP nào cũng được: gửi lệnh như hiện nay. Vì vậy 401 do sai khóa hay `mcpReady: false` giữ nguyên cách xử lý. Tên khác máy đích: mã 3, không gửi lệnh. |
| D4 | Hạn của một lần hỏi: mở kết nối theo hạn kết nối hiện có, **rồi** chờ trả lời tối đa 5 s. Hai phần tách nhau ở cả ba router: 5 s tính từ lúc kết nối xong. Node đang dùng một bộ hẹn giờ chung cho cả hai phần, nên lần hỏi phải đặt lại bộ hẹn giờ khi kết nối xong (`connect` với `http`, `secureConnect` với `https`), không truyền tổng. Hạn đọc router đang áp cho chính lệnh ấy (đã tính `timeout_ms`) mà nhỏ hơn 5 s thì dùng số nhỏ hơn. Lần hỏi không lấy kết nối cũ trong bộ giữ kết nối, nên không có lượt gửi lại do kết nối cũ hỏng. Kết nối vừa mở vẫn **được giữ lại** (`keep-alive`) để lệnh ngay sau đó dùng tiếp ở Rust và Node; không dùng nguyên cờ `force_fresh`/`forceFresh` hiện có vì cờ ấy gửi `Connection: close`. Python không giữ kết nối nên mở hai kết nối, chấp nhận. 5 s lớn hơn lần chậm nhất đã đo (3,2 s, tính cả mở kết nối) và lớn hơn 1,5 s hostd có thể giữ `/health`. |
| D5 | Hết hạn, lỗi kết nối, hoặc câu trả lời không có tên: **chưa gửi lệnh**, xếp vào nhóm "chắc chắn chưa chạy" (`PreExec`) và đi tiếp đúng đường `PreExec` hiện có: có `fallbackMcpUrl` thì thử nó trước, không thì mã 20; `--force-transport devtunnel` thì mã 10; hai router MCP trả `FALLBACK_REQUIRED`. Lý do bắt đầu bằng `host_unreachable` và nói máy có thể đã tắt, ngủ hoặc mất mạng. |
| D6 | Xóa dấu "còn mới" khi một yêu cầu tới máy ấy không nhận trọn câu trả lời **có tên**: hết hạn, đứt kết nối, thân hỏng, sai máy, hoặc trang lỗi của relay. Mã thoát của chính lệnh ấy không đổi; lệnh kế tiếp hỏi trước. |
| D7 | Không hỏi trước khi đi kênh loopback hay `fallbackMcpUrl`. Loopback nhận biết bằng cờ của kênh (`tunnel.loopback`), **không** bằng địa chỉ `127.0.0.1`. Router Node không có hai kênh này. `benchmark` đã hỏi `/health` nên không đổi. |
| D8 | 401 của relay ở lần hỏi là mã 401 **không có tên** theo định nghĩa trên, tức xét cả header lẫn thân; các hàm nhận biết hiện có chỉ xét header. Gặp nó thì làm mới token một lần rồi hỏi lại, như `list_devices` đang làm. Vẫn 401, hoặc không làm mới được: `PreExec` với lý do `http_401`. Mỗi lệnh chỉ làm mới token **do 401** một lần, tính chung lần hỏi và lần gửi lệnh. |

Không chọn: hỏi trước **mọi** lệnh (thêm một vòng mạng, khoảng 0,3 s từ cloud, cho cả lệnh liền nhau); hạ hạn chờ của lệnh (lệnh chạy lâu
trên máy đang bật sẽ bị báo sai); hỏi song song sau khi đã gửi (vẫn không biết lệnh đã chạy chưa, nên không đổi được mã 4).

## 4. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/SKILL.md`
2. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
3. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe` (mã không đổi; dựng lại vì mã bản dựng tính trên cả `rust/`)
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
6. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md` (chỉ câu mô tả mã 20)
7. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/http_pool.rs`
8. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs`
9. `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs`
10. `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py`
11. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`

`ai-dang-giu` lúc 18:12Z 24-12-2026 cho `router.rs`, `dc-router.py` và `bin/SHA256SUMS`: `NGƯỜI_GIỮ 0`. Đo lại trên cả mười một đường dẫn trước
khi cấp lease. Đặc tả, lease và bằng chứng ở nhánh riêng, không nằm trong PR mã.

## 5. `nang_tran`

Khối dưới là **đề nghị**, chưa có hiệu lực cho tới khi chủ kho duyệt.

```yaml
nang_tran:
  ai_nang: CHUA_CO   # chờ chủ kho ducthangho duyệt
  can_cu: >
    Mười một tệp: bốn tệp ở bin/ là bản dựng sẵn và băm của chúng, phải đổi cùng mã Rust; hai tệp tài liệu đổi mỗi tệp một câu. Số dòng
    là ước tính của phiên, chưa có mã: khoảng 350 dòng thêm, hơn một nửa là test; vẫn dưới trần dòng cũ.
  tran_cu: 6 tệp / 450 dòng thêm
  tran_moi: 11 tệp / 450 dòng thêm
```

## 6. `ngoai_pham_vi`

- **Máy tắt khi lệnh đang chạy, hoặc trong 25 s sau câu trả lời cuối:** vẫn chờ hết hạn và trả mã 4. Lệnh đã gửi thì router không thể biết
  nó đã chạy chưa.
- **Hạn chờ daemon (`reply_timeout()` ở `daemon.rs`):** giữ nguyên. Với lệnh `call` nó là ba lượt (mỗi lượt là hạn đọc cộng hạn kết nối) cộng 60 s, tính cho
  kênh chính, một lần gửi lại và kênh dự phòng. Nền đã không tính loopback; packet này thêm tối đa hai lần hỏi, mỗi lần nhiều nhất là hạn kết nối cộng 5 s. Hạn mặc định
  (65 s và 4 s) cho 267 s, còn máy tắt thì lần hỏi hỏng sau tối đa 9 s. Chỉ vượt khi nhiều bước cùng hết hạn trong một lệnh, dễ gặp nhất khi đặt hạn lệnh nhỏ và hạn
  kết nối lớn. Khi vượt, bên gọi báo mã 4 dù lệnh có thể đã xong hoặc chưa gửi: báo thiếu chắc chắn, không chạy lệnh hai lần. Tính lại hạn này cho đủ mọi bước là
  việc riêng, làm sau nếu gặp.
- **Kênh dự phòng:** RDC tới máy đã tắt cũng không trả lời; packet này không đổi RDC.
- **Mã của hostd và `mcp-devtunnel-server.mjs`:** `/health` hiện có là đủ, không đổi. Hostd đang chạy trên hai máy không cần thay.
- **Cài router mới lên ASUS và Desktop:** không thuộc packet này; chỉ làm khi chủ kho yêu cầu.
- **#1874, #1875:** cũng dựng lại bốn tệp ở `bin/`. Packet nào land sau phải dựng lại từ `master` mới.

## 7. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Dấu "còn mới" (D2, D6) và yêu cầu trên kết nối mới mà vẫn giữ lại kết nối (D4) trong router Rust | `router.rs`, `http_pool.rs` |
| M2 | Router Rust hỏi trước khi gửi, dùng chung cho `call`, daemon và `mcp-stdio` (D1, D3–D8) | `router.rs` |
| M3 | Cùng hành vi ở `dc-router.py`; mỗi lần chạy là một tiến trình nên luôn hỏi trước | `dc-router.py` |
| M4 | Cùng hành vi ở router Node, kể cả D2, D4 và D6 | `dc-mcp-server.mjs` |
| M5 | Ca kiểm cho ba router | `test_dkmt.py` |
| M6 | Mô tả mã 20 nói thêm: gặp `host_unreachable` thì máy có thể đã tắt, kiểm tra máy trước khi thử RDC | `SKILL.md`, `devtunnel.md` |
| M7 | Bản dựng sẵn khớp mã nguồn | bốn tệp ở `bin/` |

## 8. `nghiem_thu`

"Ba router" là Rust, Python và Node. "Router MCP" là `mcp-stdio` của Rust và router Node: chúng không trả mã thoát theo lệnh, nên đọc kết quả qua câu
trả lời JSON-RPC, với `FALLBACK_REQUIRED` ứng mã 20, `WRONG_PC` ứng mã 3, `OUTCOME_UNKNOWN` ứng mã 4, kết quả thường ứng mã 0. A1–A13 (gồm A9b, A9c) và A15 chạy
trên Linux và Windows trong workflow `dkmt (bin và test)`, trừ chỗ ghi khác; A14 đo tay. Ca nào không nói tới `fallbackMcpUrl` thì để trống nó. Cột
cuối là đột biến phải làm **ca ấy** đỏ.

| mã | mục tiêu | phép đo | đột biến làm đỏ |
|---|---|---|---|
| A1 | M2 M3 M4 M5 | Host im lặng, `start_process` khai `timeout_ms: 120000`; chạy Rust không daemon, Rust qua daemon, `mcp-stdio`, Python, Node: mã 20, lý do có `host_unreachable`, dưới 12 s; host nhận đúng một `GET /health` và 0 `POST`. Chạy thêm một lượt mỗi router với hạn kết nối 10 s (host vẫn nhận kết nối ngay): cũng dưới 12 s | bỏ bước hỏi; ở Node, truyền tổng hai hạn (15 s); nhận biết loopback bằng địa chỉ (host giả nằm ở `127.0.0.1`) |
| A2 | M2 M3 | Như A1 với `--force-transport devtunnel`: mã 10, 0 `POST` | bỏ bước hỏi khi ép kênh |
| A3 | M2 M3 M4 | Cổng trả 200, 404 và 502 không có tên: mã 20, 0 `POST`. Thêm một ca Rust và Python có `fallbackMcpUrl` sống: kênh dự phòng nhận đúng một lệnh, mã 0 | chấp nhận mọi câu trả lời HTTP; bỏ qua kênh dự phòng khi lần hỏi hỏng |
| A4 | M2 M3 M4 | `/health` mang tên máy khác, mọi dạng trong `FORMS`: mã 3, 0 `POST`, không hỏi dự phòng | xếp sai máy vào nhóm "chưa chạy" |
| A5 | M2 M3 M4 | Máy sống, công cụ mất 7 s mới xong: mã 0, đúng một `POST` | áp hạn 5 s của lần hỏi cho cả lệnh |
| A6 | M1 M2 M4 | Hai lệnh liền nhau trong một daemon, một `mcp-stdio`, một router Node: tổng một `GET /health`, hai `POST`, cả ba trên **một** kết nối (host giả nói HTTP/1.1 và đếm kết nối) | luôn hỏi trước; đóng kết nối sau lần hỏi |
| A7 | M1 | Test đơn vị Rust, giờ truyền vào: dấu 24 s còn mới, 26 s thì hết; khác địa chỉ gốc hoặc khác tên máy không dùng chung dấu; câu trả lời của yêu cầu bắt đầu trước lần xóa không ghi dấu lại, kể cả khi mọi mốc giờ bằng nhau | bỏ so giờ; bỏ địa chỉ hoặc tên khỏi khóa; thay bộ đếm bằng so đồng hồ |
| A8 | M1 M2 M4 | Trong một daemon, một `mcp-stdio`, một router Node, hạn đọc rút ngắn: lệnh 1 mã 0. Lệnh 2 hỏng theo hai kiểu, mỗi kiểu một lượt: host im lặng (mã 4), hoặc trang 502 không có tên (mã như nền). Host im lặng từ đó; lệnh 3 mã 20, host nhận thêm một `GET /health` và 0 `POST`. Ở kiểu 502, câu trả lời có `Content-Length` nên kết nối cũ còn được giữ; host đóng nó đúng lúc nhận yêu cầu kế tiếp trên nó. `GET /health` của lệnh 3 phải đến trên một kết nối mới | không xóa dấu khi hết hạn; không xóa dấu khi câu trả lời không có tên; cho lần hỏi lấy kết nối cũ |
| A9 | M2 M3 | Chỉ Linux, vì bộ giả lệnh `devtunnel` hiện chỉ có ở đó. Relay trả 401 cho `/health` rồi nhận token mới: mã 0, một `POST`, một lần lấy token. Relay luôn trả 401: mã 20, lý do `http_401`, hai `GET /health`, 0 `POST`, một lần lấy token | bỏ đường làm mới ở lần hỏi; ghi lý do `host_unreachable` cho 401 |
| A9b | M2 M3 M4 | Như vế hai của A9 nhưng tắt làm mới token (`DKMT_DISABLE_TOKEN_AUTOREFRESH=1`), chạy cả Windows: mã 20, `http_401`, một `GET /health`, 0 `POST`. Đổi `/health` thành 401 chỉ có `pc` đúng trong thân, không có header: host nhận đúng một `POST` | coi 401 không có tên là máy sống; chỉ xét header khi nhận biết 401 của relay |
| A9c | M2 M3 | Chỉ Linux. `/health` trả 401 rồi nhận token mới, nhưng `POST /mcp` vẫn bị relay trả 401: đúng một lần lấy token | bỏ giới hạn một lần của D8 |
| A10 | M2 M3 | Gọi chính máy này qua loopback: mã 0, 0 `GET /health` **có xác thực** và một `POST` ở cổng loopback. Bước tìm chủ cổng sẵn có gửi một `GET /health` không xác thực; không đếm nó | hỏi cả loopback |
| A11 | M2 M3 M4 | `/health` có tên với `mcpReady: false`, và `/health` có tên với mã 401: host nhận đúng một `POST`, mã thoát như nền | đòi `/health` phải là 200; đòi `mcpReady: true` |
| A12 | M7 | `build-release.sh --check` khớp trong CI; `SHA256SUMS` khác nền | sửa một byte trong `bin/` |
| A13 | M6 | Nối dòng trong đoạn mô tả mã `20` của `SKILL.md` và của `devtunnel.md`: đoạn nào cũng có đủ `host_unreachable`, `máy có thể đã tắt`, `kiểm tra máy trước khi thử` (nền: 0 cụm). Đoạn trong `SKILL.md` vẫn có `chắc chắn chưa thực thi trên máy đích` | xóa từng cụm ở từng tệp |
| A14 | M2 | Phiên executor đo tay từ cloud tới Desktop trên head ứng viên, sau khi dựng bản Rust và trước review mã; lưu số thô vào bằng chứng của packet. Xen kẽ bản cũ và bản mới, n ≥ 20 mỗi ô, so trung vị: nghỉ 1 s, bản mới không chậm hơn quá 100 ms; nghỉ 30 s, không chậm hơn quá 0,8 s. Vượt thì đo lại đúng một lần; vẫn vượt là không đạt. Trạng thái: chưa đo | luôn hỏi trước làm ô 1 s đỏ (một vòng mạng khoảng 0,3 s) |
| A15 | M1 M2 M4 | Trong một `mcp-stdio` và một router Node, sau một lệnh thành công, hai lệnh chạy song song: C1 host trả lời sau 3 s, C2 bị đứt kết nối sau 1 s. C1 xong rồi mới gửi C3: host nhận thêm một `GET /health` trước `POST` của C3 | cho câu trả lời đến muộn ghi dấu lại |

Ca cũ của `test_dkmt.py` và `cargo test` vẫn đạt. Chỉ được sửa ca cũ ở chỗ đếm số yêu cầu mà bước hỏi làm thay đổi; mỗi chỗ sửa phải kê trong
bàn giao. Không ca cũ nào được đổi mã thoát mong đợi, trừ khi nó đo chính lỗi ở mục 2 và được kê riêng.

A1 và A2 đã chạy trên nền và ra đúng màu "chưa làm" ở những router nêu trong mục 1; riêng `mcp-stdio` của Rust chưa chạy. A13 trên nền cho 0 cụm mới. Các ca còn lại
cần máy chủ giả mới nên chưa chạy trên nền; A5, A10, A11 canh hành vi sẵn có, răng của chúng đến từ đột biến.

## 9. `luat_dung`

- Trần và luật lớp lặp: `ADR-0069` Q2, Q3, Q4.
- Vượt `tran_moi` ở mục 5: dừng, hỏi chủ kho (E2), kèm số đo và phương án.
- Cần đổi mã hostd, hoặc cần đổi nghĩa của một mã thoát: dừng, vì ra ngoài write set; soạn revision mới.

## 10. `pham_vi_e`

Không chạm E4: không đọc hay ghi bí mật, không đẩy gì ra ngoài kho, không cài lên máy nào. Không chạm E5. Packet không thuộc Mission đã được duyệt
hướng nên không tự đóng băng: chủ kho duyệt băm theo luật L7 của skill `soan-spec`. Khối `nang_tran` ở mục 5 cũng chờ chủ kho (E2).

## 11. `hinh_dang_ke_thua`

`khong_ap_dung`: không phải packet khắc phục của một packet đã dừng.

## 12. `chua_do_duoc`

- **Relay thật khi máy tắt:** cần tắt thật một máy. Sau merge và sau khi cài router mới, khi chủ kho tắt ASUS, chạy `start_process` từ cloud và Desktop: phải
  ra mã 20 và `host_unreachable` dưới 12 s. Chưa chạy thì ghi là chưa đo, không ghi là đạt.
- **Làm mới token ở lần hỏi trên Windows và ở router Node:** A9 và A9c chỉ chạy trên Linux cho Rust và Python; A9b phủ phần không cần lấy token.
- **Máy ngủ (Modern Standby) hoặc mất mạng giữa chừng:** relay có thể xử sự khác. Chưa đo.
- **Mạng quá chậm:** nếu `/health` mất hơn 5 s dù máy đang bật, router báo nhầm là không liên lạc được. Khi ấy lệnh chưa gửi nên không chạy hai lần. Chưa có số đo tần suất.

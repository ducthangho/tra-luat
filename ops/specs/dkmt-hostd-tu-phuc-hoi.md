tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-tu-phuc-hoi r2 — Host không tự chết, không báo khoẻ giả, và được mở lại sớm

- `packet_id`: `dkmt-hostd-tu-phuc-hoi`
- `packet_issue`: 1907
- `revision`: 2
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 00:58Z 25-12-2026 trên sáu tệp không phải `bin/` ở §4)
- `windows`: `required`
- Nền đọc mã: master `e9f0d38190faeabe34ce207937b002adebd1af89`. Base thật là master sau khi #1900 và #1902 đã merge (§4).

Mọi đường dẫn không ghi đủ tính từ `.agents/skills/dieu-khien-may-tinh/`. Viết tắt: **supervisor**, **bridge**, **http_server** = ba tệp cùng tên trong `rust/dkmt-hostd/src/`. **DC** = tiến trình con Desktop Commander. **Host** = `dkmt-hostd supervise`. **Tác vụ canh** = `DKMTDevTunnelWatchdog`.

**Đổi so với r1** (review lượt 1, `changes_requested`, đặc tả sha256 `badefd73…`):

| Finding | Sửa ở r2 |
|---|---|
| F01 (P2) | §2.1 mục 1: `refresh-token` chuyển tiếp `dc_entry`; gói đã mở thử được truyền nguyên cho `supervise`. Ca T1b |
| F02 (P2) | §2.1: mở thử đứng **trước** lần đọc lại và phép so nơi 2 của #1902, nên không nới khe nào. Ca T5b, T5c |
| F03 (P3) | §2.1 mục 3: hết hạn thì có lý do riêng. Ca T4c |
| F04 (P3) | §2.2: một khoá, một nguồn cho `lastError`, `Weak` |
| F05 (P2) | §6 viết lại: mỗi hàng một quy tắc, một vế đo, một đột biến |
| F06 (P3) | §4, §6, §8 |

## 0. Tóm tắt

| Lớp lỗi | Bất biến | Cách đóng |
|---|---|---|
| `dung-ban-cu-truoc-khi-co-ban-moi` | `start` và `refresh-token` không dừng host đang chạy khi chưa thấy một DC mới bắt tay được trên chính máy ấy | §2.1 |
| `bao-khoe-gia` | `mcpReady` là `true` chỉ khi DC đã trả lời trong khoảng gần đây; DC treo thì lệnh mới bị từ chối trước khi gửi, và host tự thay DC | §2.2, §2.3 |
| `canh-qua-thua` | host chết thì được thử mở lại trong 30 phút, khi máy thức và người dùng đã đăng nhập | §2.4 |

### 0.1. Người dùng sẽ thấy gì

Chủ kho duyệt danh sách này cùng với băm.

1. `start` mà phải thay host đang chạy: lâu thêm bằng thời gian mở một DC, vì phải mở thử trước (§1.2: 10,6 và 20,7 giây ở lần đo trên hai máy). Không mở được thì lệnh báo lỗi, host cũ chạy tiếp, kể cả khi có `--force`.
2. DC im khoảng 45 giây: `/health` trả `mcpReady: false` kèm lý do. Router coi máy là chưa sẵn sàng và dùng kênh dự phòng nếu có, thay vì treo rồi trả "không rõ kết quả".
3. DC im khoảng 10 phút: host tự bỏ DC ấy và mở DC mới. **Các cửa sổ lệnh mở trong DC cũ không đọc tiếp được nữa.** Chương trình đang chạy trong đó không bị host tắt, nhưng đầu ra của nó mất, và nó có thể tự dừng khi ghi ra.
4. Tác vụ canh chạy 30 phút một lần thay cho 6 giờ. Mỗi lần có thể loé một cửa sổ rất ngắn, như hiện nay. Máy đã đăng ký phải chạy lại `ensure-watchdog` một lần mới có lịch mới.

## 1. nguon_cap_viec

Issue #1907, theo lời chủ kho ngày 25-12-2026: *"Mở Issue và soạn đặc tả cho lỗi dkmt-hostd: dừng bản cũ khi thiếu gói để mở bản mới, báo khoẻ khi Desktop Commander đã treo, tác vụ canh chạy quá thưa."* Đặc tả không phải lease. Diễn biến sự cố 24-12-2026 ở Issue.

### 1.1. Hiện trạng (đọc mã)

| Nơi | Hỏng thế nào |
|---|---|
| `cmd_start` | gọi `stop_bridge` trước; việc tìm gói DC nằm trong `run_supervise_daemon`, tức sau khi host cũ đã mất |
| `cmd_refresh_token` | host không khoẻ thì gọi `cmd_start`, nên tác vụ canh đi đúng đường trên |
| `status_snapshot` | `ready` chỉ hỏi `try_wait` và cờ bắt tay; không biết DC còn trả lời không |
| `call_tool` | gửi vào DC treo, chờ hết hạn, rồi trả "không rõ" |
| `/shutdown` khi DC treo | `list_sessions` hết hạn nên từ chối. Đúng, nhưng vì vậy không `start` nào gỡ được, trừ `--force` |
| `ensure-watchdog` | `/SC HOURLY /MO 6` |

### 1.2. Số đo (25-12-2026, UTC)

DC 0.3.9, Linux, Node 22, đo khoảng 01:10Z; một lượt, chỉ để biết có hay không:

| Phép đo | Kết quả |
|---|---|
| mở tới lúc có `tools/list` | 1,01 s |
| `ping` khi rảnh | trả `{}` sau 6 ms |
| `ping` khi một lệnh `start_process` đang chờ | trả `{}` sau 1 ms |
| `ping` khi DC bị dừng (`SIGSTOP`) | không trả lời trong 3 s; tiến trình vẫn "còn sống" |
| `ping` sau khi cho chạy lại | 7 ms |
| còn `dist/index.js` nhưng thiếu một thư viện | DC thoát ngay với `ERR_MODULE_NOT_FOUND` |

Trên Windows, một lượt mỗi máy, đo khoảng 01:30Z, DC riêng tự tắt sau khi đo:

| Phép đo | ASUS (Node 24) | Desktop (Node 26) |
|---|---|---|
| mở tới lúc có `tools/list` | 20,7 s | 10,6 s |
| `ping` khi rảnh | 1032 ms | 213 ms |
| `ping` khi một lệnh đang chạy | 4079 ms | 1978 ms |

Chỗ chậm nhất là 4 giây, còn cách mức im 45 giây hơn mười lần. Mở thử 20,7 giây còn dưới hạn 60 giây.

Dòng cuối của bảng Linux là lý do §2.1 mở thử chứ không chỉ kiểm tệp có mặt.

Trên hai máy Windows (bản dựng 26300), đo khoảng 01:20Z: `devtunnel-host.ps1 -Action status` mất 1507, 1521, 2176 ms ở ASUS và 1597, 3554, 11251 ms ở Desktop. Tác vụ đang có: `Interactive`, `IgnoreNew` (lần trước chưa xong thì bỏ lần này). Chạy qua `conhost.exe --headless` thì `exit 7` thành mã 0, nên không dùng cách ấy để giấu cửa sổ: tác vụ canh sẽ luôn báo thành công.

## 2. Hợp đồng hành vi

### 2.1. Mở thử trước khi dừng

Việc này nằm trong `cmd_start`, ở bước 4 của §2.5 đặc tả #1902, khi cầu nối **không** dùng lại được. Trình tự mới của bước ấy:

1. **Chốt gói.** Tìm gói DC một lần, theo đúng thứ tự `supervise` dùng: `--dc-entry`, `DKMT_DC_ENTRY`, các chỗ mặc định. Đường dẫn tìm được dùng cho cả mở thử lẫn `supervise` (qua `DKMT_DC_ENTRY` như hiện nay), nên hai nơi không thể chọn khác nhau. `cmd_refresh_token` phải chuyển tiếp `dc_entry` khi gọi `cmd_start`; hiện nay nó làm rơi trường ấy.
2. **Mở thử**, chỉ khi PID cầu nối trong bản đọc đầu lệnh còn là tiến trình của ta. Mở một DC riêng qua `DesktopCommanderBridge` bằng gói ấy, chờ bắt tay xong (`initialize` và `tools/list`) tối đa 60 giây, rồi đóng nó. Đóng xong mới đi tiếp, trên mọi nhánh: đạt, lỗi, hết hạn.
3. Không tìm được gói khi có cầu nối cũ còn sống, hoặc mở thử không đạt: lệnh lỗi. Không ghi tệp trạng thái, không gọi `/shutdown`, không tắt tunnel, không sinh `supervise`. Thông báo gồm lý do thật và câu "host (PID …) keeps running". Lý do là lỗi của DC đã qua `sanitize`; hết hạn mà chưa có lỗi nào thì là `Desktop Commander did not start within 60s`.
4. **Sau đó** mới đọc lại tệp, so danh tính (nơi 2) rồi gọi `stop_bridge` ngay, y như #1902. Không thêm phép so nào, nên bảng quét G18 của #1902 giữ nguyên 12 dòng `.check(`.
5. Bản vừa đọc lại có một cầu nối còn sống mà lệnh này **chưa** mở thử (đầu lệnh không có cầu nối nào, giờ có): lệnh lỗi, không dừng cầu nối ấy, và khuyên chạy lại. Nơi khác vừa mở nó.

Vì sao mở thử đứng trước lần đọc lại: nó mất tới 60 giây. Đặt sau thì `stop_bridge` dùng bản đọc đã cũ chừng ấy. Đặt trước thì tệ nhất là mở thừa một DC riêng rồi đóng, không hại ai.

Không có cầu nối cũ còn sống thì không mở thử, vì không có gì để mất; `supervise` tự báo lỗi như hiện nay. `--force` **không** bỏ bước này: `--force` nghĩa là được ngắt lệnh, không phải được bỏ máy không có host. `stop` không đổi.

Khe còn lại: gói mất trong khoảng từ lúc mở thử tới lúc `supervise` mở thật. Khe ấy hẹp lại còn vài giây cộng thời gian dừng êm, không đóng hẳn. Tác vụ canh là lớp sau.

### 2.2. Nhịp của DC

Mỗi đời DC (`gen_id`) đã bắt tay xong có một luồng nhịp, thoát khi đời ấy không còn là đời hiện tại hoặc khi host đang đóng. Mỗi **nhịp** dài 15 giây:

1. Không có `ping` nào đang chờ: đặt "đang chờ", số nhịp hụt về 0, rồi gửi `ping` qua một luồng khác. Luồng nhịp không bao giờ tự ghi vào stdin của DC: ống đầy thì nó cũng kẹt theo.
2. Còn đang chờ: tăng số nhịp hụt thêm 1. Không gửi thêm `ping`.
3. **Bất cứ byte nào** đọc được từ stdout của đời ấy đều xoá "đang chờ" và đưa số nhịp hụt về 0. Vì thế một câu trả lời rất dài đang chảy về không bị tính là treo.

**Đếm nhịp, không đếm giờ.** ASUS hay ngủ (Modern Standby); trên Windows đồng hồ của `Instant` chạy cả lúc ngủ. Đếm giờ thì vừa thức dậy là "đã im 8 tiếng" và host thay một DC đang tốt. Lúc máy ngủ không có nhịp nào, nên không có nhịp hụt nào.

Hai ngưỡng:

| Tên | Số nhịp hụt | Khoảng | Hệ quả |
|---|---|---|---|
| **im** | 3 | 45 đến 60 s | §2.3 mục 1 tới 3 |
| **hỏng** | 40 | khoảng 10 phút | §2.3 mục 4 |

Hai giá trị "đang chờ" và "số nhịp hụt" nằm dưới **cùng một khoá**, gắn với `gen_id`; phép tăng và phép xoá đều đọc rồi ghi trong khoá ấy. Để rời thì luồng nhịp có thể ghi đè một lần xoá vừa xong và thay nhầm một DC vừa trả lời. Đời đã đổi thì byte đến muộn của đời cũ không chạm được giá trị của đời mới. Luồng nhịp giữ `Weak` tới cầu nối, như `ReaderEnd`. Câu `lastError` của trạng thái im được tính từ số nhịp hụt mỗi lần hỏi, không ghi vào `last_error`, nên không còn sót sau khi DC trả lời lại.

`ping` là yêu cầu mang số hiệu riêng lấy từ cùng bộ đếm, không nằm trong bảng chờ: câu trả lời đến thì `handle_child_line` bỏ qua như một số hiệu lạ. Ghi `ping` lỗi thì không làm gì; đường DC thoát hiện có lo việc ấy.

### 2.3. Khi DC im

1. `/health` trả `mcpReady: false`, `lastError` nêu DC không trả lời và số nhịp hụt đổi ra giây. `ok` vẫn `true`. Trả ngay, không chờ 1,5 giây và **không** khởi động lại DC. `list_devices` ghi `Degraded` theo cùng nguồn.
2. Lệnh mới bị từ chối trước khi gửi: `executed: false`, `stage: "bridge_init"`, để router được phép dùng kênh khác. Lệnh đã gửi thì chờ như cũ.
3. `/shutdown` vẫn từ chối vì không biết còn cửa sổ lệnh nào không, như hiện nay. Nên `refresh-token` của tác vụ canh báo lỗi và host chạy tiếp; việc gỡ là của mục 4.
4. Tới mức hỏng: bỏ đời ấy bằng `retire`, đúng đường mà DC tự chết đang đi (lệnh đang chờ nhận "không rõ", lần ghi tệp còn treo được báo xong), rồi mở DC mới bằng `ensure_ready`. Mở lỗi thì như DC chết hiện nay: lần hỏi `/health` hoặc lệnh kế tiếp mở lại.
5. DC trả lời lại trước mức hỏng: trở lại bình thường ngay, không khởi động lại gì.

"Sẵn sàng để nhận lệnh" và "không cần khởi động lại" nay là **hai câu hỏi**. `ensure_ready` và `wait_for_ready_with_timeout` tiếp tục hỏi câu cũ: còn sống và đã bắt tay. Dùng chung một câu thì mỗi lần hỏi `/health` lúc DC im sẽ giết DC, tức ngắt lệnh của mọi phiên sau 45 giây thay vì 10 phút.

Khi DC im, `FileGuard` vẫn giữ một bản lưu trước khi lệnh ghi bị từ chối. Tệp đích không đổi; chấp nhận phần đọc ghi thừa ấy.

Bên gọi phân biệt được gì: router không phải sửa, vì đã đọc `mcpReady` và `executed`.

### 2.4. Tác vụ canh

`ensure-watchdog` đăng ký `/SC MINUTE /MO 30`; JSON in ra có `IntervalMin: 30` thay cho `IntervalH: 6`. Tên tác vụ, lệnh chạy, cách rút gọn lệnh dài và các thiết lập pin giữ nguyên. Chạy lại `ensure-watchdog` là đổi được lịch (`/F` đã có).

Không chọn 5 hay 10 phút: mỗi lần tốn 1,5 đến 11 giây và có thể loé cửa sổ; DC treo đã do host tự lo, nên tác vụ canh chỉ còn việc mở lại host đã chết. Lúc host khoẻ, tác vụ không gọi mạng trừ khi token sắp hết hạn, như hiện nay.

### 2.5. Hằng số

Nhịp 15 s, mức im 3, mức hỏng 40, hạn mở thử 60 s, lịch 30 phút: hằng trong mã, không thêm mục cấu hình. Ca kiểm thử thu ngắn nhịp qua một trường chỉ có trong `cfg(test)`, và hạn mở thử là một tham số của hàm mở thử; hai ngưỡng thì không thu.

## 3. Phương án đã loại

- Hỏi `ping` ngay trong `/health`: router chờ `/health` mỗi lần mở kết nối, nên DC bận là mọi lệnh chậm theo.
- Khởi động lại DC ngay ở mức im: DC có thể chỉ đang nghẽn một lúc, còn cửa sổ lệnh mất là mất hẳn.
- Để tác vụ canh dùng `--force` khi DC treo: một tác vụ nền ngắt lệnh của mọi phiên.
- Host tự cài lại gói DC: tải mã từ mạng lúc không ai xem.

## 4. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs`
3. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
4. `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1`
5. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`
6. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
7. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
8. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
9. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
10. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Bốn tệp `bin/` do `scripts/build-release.sh` sinh, vì số bản dựng tính từ toàn bộ `rust/`. Dựng một lần, sau cùng.

**Thứ tự.** Cấp lease khi #1900 và #1902 đã merge. #1902 đổi trình tự của `cmd_start`; §2.1 đặt đúng vào bước 4 của nó. Base khác hai bản đã duyệt ấy ở `cmd_start`, `stop_bridge` hay các hàm của bridge nêu ở §2 thì soạn revision mới. #1875 làm sau #1902; packet này và #1875 cùng sửa supervisor nên không giữ lease cùng lúc. Packet tài liệu kế nhiệm của #1902 (`dkmt-hostd-ghi-trang-thai-tai-lieu`) cũng sửa `references/devtunnel.md`: cũng không giữ lease cùng lúc.

## 5. ngoai_pham_vi

- Máy ngủ nên mất mạng: là thiết lập nguồn của máy.
- Nhật ký lý do host thoát: cần chốt chỗ ghi, xoay vòng và che dữ liệu riêng. Để Issue khác.
- Bản host Node và PowerShell dự phòng (`mcp-devtunnel-server.mjs`): không phải bản mặc định.
- Chạy lại `ensure-watchdog` và cài bản mới lên hai máy: việc sau merge, chủ kho cho phép riêng.
- Tìm vì sao DC treo lúc 21:28Z 24-12: không còn dữ liệu.

## 6. muc_tieu và nghiem_thu

| Mã | Mục tiêu | Tệp |
|---|---|---|
| M1 | §2.1 | supervisor |
| M2 | §2.2, §2.3 | bridge, http_server |
| M3 | §2.4 | `devtunnel-host.ps1`, `test_dkmt.py`, `devtunnel.md` |
| M4 | bản dựng khớp nguồn | `bin/` |

**Đồ giả và cô lập.** Theo §6.1 của #1902: mọi việc ra ngoài qua chỗ thay được, cổng 0, thư mục tạm riêng, không đổi biến môi trường của tiến trình chạy ca. Mở thử là một việc nữa trong chỗ ấy, ghi lại gói và hạn được truyền vào. DC giả của `bridge.rs` có thêm: trả lời `ping`; một tệp cờ làm nó ngừng trả lời **mọi thứ** mà vẫn sống, bỏ cờ thì trả lời lại; một chế độ chỉ nhả byte không xuống dòng; một chế độ không bao giờ trả lời `initialize`. Chờ theo điều kiện, theo nếp của #1900.

**Đếm nhịp.** Một nhịp là một hàm; luồng nhịp chỉ ngủ rồi gọi hàm ấy. Trừ khi ghi "luồng thật", ca tắt luồng nhịp và tự gọi hàm, nên số nhịp chính xác và không phải chờ.

M1, ở `start` nếu không ghi khác. "Không động gì" = tệp trạng thái y nguyên từng byte, đồ giả không nhận lệnh dừng cầu nối, tắt tunnel hay sinh `supervise`:

| Ca | Phép đo | Đột biến làm nó đỏ |
|---|---|---|
| T1 | gói không có, cầu nối cũ sống: lỗi có `keeps running` và PID; không động gì | bỏ mở thử và phép chốt gói |
| T1b | `refresh-token`, host không khoẻ, `dc_entry` khác gói mặc định: gói mở thử và gói truyền cho `supervise` cùng là `dc_entry` | bỏ `dc_entry` ở `cmd_refresh_token`; `supervise` tự tìm lại |
| T2 | gói có thật nhưng DC thoát ngay: lỗi mang lời của DC; không động gì | thay mở thử bằng phép kiểm tệp có mặt |
| T2b | lỗi của DC chứa secret: thông báo không còn secret | bỏ `sanitize` |
| T3 | như T2, có `--force` | bỏ mở thử khi có `--force` |
| T4a, T4b, T4c | hàm mở thử thật, DC giả: đạt; DC lỗi ở `tools/list`; DC không trả lời với hạn 1 s. Cả ba: khi hàm trả về, tiến trình DC thử đã hết. T4c: đúng câu `did not start within` | không đóng ở từng nhánh, ba đột biến; bỏ câu hết hạn |
| T5 | không có cầu nối cũ: không mở thử, vẫn sinh `supervise` | luôn mở thử |
| T5b | nơi khác đổi danh tính trong lúc mở thử: lỗi danh tính của #1902, không dừng cầu nối | đưa lần đọc lại và phép so lên trước mở thử |
| T5c | đầu lệnh không có cầu nối, bản đọc lại có một cầu nối sống: lỗi, không dừng nó | bỏ mục 5 của §2.1 |

M2:

| Ca | Phép đo | Đột biến làm nó đỏ |
|---|---|---|
| T6 | DC im: sau 2 nhịp hụt `/health` có `mcpReady: true`; sau 3 thì `false`, `ok: true`, `lastError` có `45 s` | đổi 3 thành 2; đổi 3 thành 4; `/health` hỏi câu cũ; đổi `ok` theo |
| T7 | đang im: `/health` trả trong dưới 1 s, `list_devices` ghi `Degraded`; hỏi mười lần thì `gen_id` vẫn cũ | cho `ensure_ready` hỏi câu mới; để `/health` chờ 1,5 s; `list_devices` hỏi câu cũ |
| T8 | đang im: lệnh mới trả `executed: false`, `bridge_init`; nhật ký DC giả không có dòng nào của nó | bỏ phép hỏi ở `call_tool` |
| T9 | 3 nhịp hụt, DC trả lời lại: `mcpReady: true`, không còn `lastError`, `gen_id` cũ. Rồi DC im lại: sau 2 nhịp hụt vẫn `true` | byte đến chỉ xoá "đang chờ" mà không đưa số về 0, và mục 1 của §2.2 cũng không đưa về 0; ghi câu im vào `last_error` |
| T10 | sau 39 nhịp hụt `gen_id` vẫn cũ; sau 40 thì mới, lệnh chạy được; lệnh đang chờ nhận "không rõ"; token của một lần ghi treo được báo xong đúng một lần | đổi 40 thành 39; đổi 40 thành 41; bỏ bước thay; thay bằng cách chỉ mở DC mới mà không `retire` |
| T11 | DC chỉ nhả byte, không xuống dòng: 50 nhịp vẫn không im | chỉ tính dòng trọn vẹn |
| T12 | luồng thật, nhịp 20 ms; stdin của DC đầy nên luồng gửi `ping` kẹt: `gen_id` vẫn đổi | gửi `ping` ngay trong luồng nhịp |
| T13 | một nhịp gửi `ping`, rồi lùi mọi mốc giờ của bộ đếm 24 giờ nếu có; nhịp kế tiếp: không im. Kèm phép quét: phần mã của bộ đếm nhịp không có `Instant`, `SystemTime` hay `elapsed` | thêm một nhánh so `elapsed` |
| T14 | đang im: `/shutdown` trả 409, host chạy tiếp | coi `list_sessions` lỗi là không còn cửa sổ |
| T15 | luồng thật: thay DC ba lần thì còn đúng một luồng nhịp; sau `close()` thì không còn luồng nào | bỏ điều kiện thoát theo `gen_id`; bỏ điều kiện thoát khi đóng |
| T16 | byte của đời cũ đến sau khi đời mới đã có 2 nhịp hụt: số vẫn là 2 | bỏ phép so `gen_id` khi xoá |

T9: hai chỗ đưa số về 0 che nhau, nên đột biến phải gỡ cả hai cùng lúc; ghi ra để không ai đọc nó thành ca yếu. T13: thời gian máy ngủ không dựng được trong CI, nên phép đo là "bộ đếm không đọc đồng hồ".

M3 và M4:

| Ca | Phép đo | Đột biến làm nó đỏ |
|---|---|---|
| T17 | `test_dkmt.py`: trong khối `ensure-watchdog` có đúng một `'/SC', 'MINUTE', '/MO', '30'` và một `IntervalMin = 30`; không còn `HOURLY`, `IntervalH` | trả từng giá trị về bản cũ |
| T18 | `test_dkmt.py`, trên từng đoạn đã nối dòng của `devtunnel.md`: đoạn nói về `ensure-watchdog` có `mỗi 30 phút`; không đoạn nào của tệp có `ensure-watchdog` hoặc `watchdog` mà khớp `(6\|sáu) giờ` | ghi lại `6 giờ`; ghi `sáu giờ`; ngắt dòng giữa `30` và `phút` thì vẫn xanh |
| T19 | CI hiện có so số bản dựng của `bin/` với nguồn | sửa `rust/` mà không dựng lại |

Cổng chung, đều `rc=0`: `python scripts/tl.py --selftest` N/N; `test_dkmt.py` trên Linux (sau khi dựng `dkmt-hostd` như `.github/workflows/dkmt-bin.yml`) và Windows; `cargo test --locked` crate `dkmt-hostd` trên hai nền, mười lượt liền trên ASUS và mười lượt trên Desktop, mọi lượt mọi ca đều xanh; `git diff --check`; `python .claude/dev/packet_loop.py doctrine-scan --root .`. Mỗi đột biến chạy riêng trên bản sao và phải làm đỏ đúng ca của hàng ấy, vì đúng vế đo của hàng ấy.

Đo tay trên ASUS hoặc Desktop, bằng host thử ở cổng và thư mục trạng thái riêng, chế độ `direct`, không đụng host thật: (a) đổi tên gói DC thử rồi `start` lại: host thử cũ còn trả lời; (b) treo DC thử bằng cách dừng mọi luồng của nó: `/health` chuyển `false`, bỏ treo thì về `true`. Không đủ công cụ để treo tiến trình thì ghi `KHÔNG ĐO ĐƯỢC`, không ghi đạt.

## 7. nang_tran

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bốn trong mười tệp là `bin/`, do máy sinh. Tệp thứ 4 tới 6 đổi vài dòng.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 10 tệp; dòng thêm **giữ 450**.
- Ước lượng, chưa có bản thử: khoảng 140 dòng mã, 300 dòng ca và tài liệu. Quá 450 thì dừng, tách M3 thành packet riêng trước khi xin thêm.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §4: dừng, soạn revision và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số tệp và số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.

## 9. pham_vi_e

Chạm E4: bản dựng sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: packet mới, không khắc phục packet nào. Hai lớp dễ gặp lại từ #1874 và #1902 là `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` và `tuan-thu-trinh-bay-dac-ta`; ghi ra để người review quét, không tính vào số đếm.

## 11. chua_do_duoc

- Vì sao DC treo lúc 21:28Z 24-12, và nó tự thoát hay bị tắt.
- Tác vụ canh đã dừng host lúc 23:32Z: suy từ mã và thời điểm.
- Mỗi số ở §1.2 trên Windows chỉ một lượt; chưa đo lúc máy thiếu bộ nhớ như tối 24-12.
- Có việc nào của DC giữ luồng chính quá 45 giây không (tệp rất lớn). Nếu có, lệnh mới bị từ chối tạm thời rồi tự hết.
- Cửa sổ loé khi tác vụ canh chạy: không nhìn thấy được từ xa.

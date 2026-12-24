tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai-2 r3 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

> **NHÁP.** Đo trên commit `14bbded4e918983f167390b9f61692d8d66e227f`, tức mã của PR #1883 (packet #1873), **chưa merge**. Trong lúc soạn, PR có thêm commit `3732199`; so với `14bbded` nó chỉ đổi ba dòng của một ca trong `scripts/test_dkmt.py`, còn `rust/` và `bin/` y nguyên, nên các con số dưới đây vẫn đúng ở đó. Chưa được review và chưa đóng băng. #1883 merge xong thì đo lại các mục ở §12, sửa nếu lệch, rồi mới đưa đi review.

- `packet_id`: `dkmt-hostd-ghi-trang-thai-2`
- `packet_issue`: 1874
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 05:28Z 24-12-2026 với `write_set` của r2; r3 chỉ thêm tệp).
- `windows`: `required`.

Mọi đường dẫn không ghi đủ đều tính từ `.agents/skills/dieu-khien-may-tinh/`. Viết tắt: **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`; **http_server** = `http_server.rs` cùng thư mục; **osutil** = `rust/common/osutil.rs`. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối. **Danh tính** = đã có tệp hay chưa, chế độ, `tunnelId`, cổng. **Dừng êm** = gọi `POST /shutdown` của #1873: cầu nối chờ lệnh đang chạy xong rồi tự thoát, hoặc từ chối và chạy tiếp.

## 0. Khác bản cũ ở đâu

Packet này kế nhiệm `dkmt-hostd-ghi-trang-thai` (Issue #1871), đã dừng theo `ADR-0069` sau lượt review 3. Đặc tả này tự đứng được; không cần mở bản cũ.

Hai bất biến của packet, giữ từ r1:

| Lớp lỗi | Bất biến | Cách đóng |
|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối | §2.3: một danh tính, một hàm so, so trọn vẹn ở mười hai nơi |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc, ở mỗi nơi áp dụng, có một ca và một đột biến | §6.2, §6.3: hai bảng "quy tắc × nơi áp dụng"; §6.4: bảng ca |

r2 đã `approve` ở lượt review 2, kèm hai P3. r3 tồn tại vì #1873 đổi chính các hàm mà r2 dựa vào.

### 0.1. r2 sai ở đâu trên mã của #1883

| r2 viết | Trên `14bbded` | r3 |
|---|---|---|
| Host còn chạy mà danh tính sẽ đổi thì `start` **từ chối**, đòi `stop` trước | `start` dừng êm host cũ rồi thay. `test_dkmt.py` có ca đòi đúng điều ấy (`hostd:waits_for_the_command:start`: cổng mới, host cũ còn lệnh, `start` phải thành công) | §2.4, §2.5: `start` dừng êm trước, ghi sau; luật từ chối chỉ còn cho hai ca |
| Ghi cấu hình mới (bước 4) **rồi** tắt cầu nối (bước 5) | Việc dừng có thể bị từ chối. Ghi trước thì host cũ chạy tiếp trong khi tệp đã nói về host mới | §2.5: dừng xong mới ghi. Bị từ chối thì tệp nguyên từng byte |
| `start` không bao giờ tắt tunnel; đích `direct` mà tunnel còn chạy thì từ chối | `start` sang `direct` tắt tunnel, sau khi cầu nối đã dừng | §2.5 bước 5 |
| Tắt cầu nối là một lời gọi không có kết quả | `stop_bridge` cần cổng, secret, cờ `--force`, và có thể trả lỗi | §2.3 nơi 2; §2.7; §6.1 |
| Khi điều khiển từ xa thì đặt `stop` rồi `start` trong **một** script | Script ấy là một cửa sổ lệnh của chính host, nên cả hai lệnh đều bị từ chối. Đã thử thật, §1 | §2.9: một lệnh `start`, chạy bằng tiến trình tách rời |
| Cách ghi riêng, chỉ dựa vào việc đang giữ khoá | `FileLock` nay có mã chủ, và `atomic_write_private` không ghi khi khoá đã về tay nơi khác. Cách ghi của r2 bỏ sót bước này | §2.1: kiểm ngay trước mỗi lần `rename` |
| Lỗi khoá chỉ nêu loại lỗi | `FileLock` có lỗi mới "leftover lock guard" kèm tên tệp phải xoá tay; r2 làm rơi mất câu ấy | §2.1: chép nguyên câu |
| Hai luồng nền đọc dưới khoá | Đọc như thế mỗi 5 giây là vô ích, và cầu nối có thể thoát đúng lúc đang nhả khoá, để lại tệp phải xoá tay | §2.8: hai luồng đọc không khoá; ghi vẫn khoá và so lại |
| `write_set` 3 tệp | `bin/` phải khớp từng byte với `rust/`; CI kiểm | §3: 8 tệp |
| Không cổng nào của kho chạy test Rust | Có `.github/workflows/dkmt-bin.yml`, trên Ubuntu và Windows | §6.6, §11 |
| #1873 không trùng tệp nào | Trùng cả tám tệp | §3: làm sau khi #1873 land |

### 0.2. Người dùng sẽ thấy gì khác so với r2

Danh sách này để chủ kho duyệt cùng lúc với băm.

1. `start` đổi tunnel, cổng hoặc chế độ khi host còn chạy: **tự dừng êm host cũ rồi thay**. r2 báo lỗi và bắt chạy `stop` trước.
2. Hệ quả của mục 1: `start` không có `--port` khi host đang ở cổng khác mặc định sẽ chuyển host về cổng mặc định, và máy gọi phải nhận lại mục ghép đôi. Mã hiện nay cũng làm thế. r2 chặn ca này.
3. Host cũ còn lệnh, còn cửa sổ lệnh, là bản cũ không có `/shutdown`, hoặc không trả lời: `start` và `stop` báo lỗi, host chạy tiếp, **tệp trạng thái và tunnel còn nguyên**. `--force` thì ngắt ngay.
4. `start --transport-mode direct` khi tunnel còn chạy: tắt tunnel. r2 từ chối.
5. `refresh-token` và lịch 6 giờ không bao giờ ngắt lệnh của ai, kể cả khi người dùng thêm `--force`.
6. Điều khiển từ xa: chạy **một** lệnh `start` bằng tiến trình tách rời, thay cho `stop` rồi `start` trong một script.
7. Câu báo lỗi khi việc dừng bị từ chối nói thêm hai điều: chính cửa sổ đang gọi cũng tính là còn mở, và `--force` ngắt lệnh của mọi phiên.
8. Tiến trình cũ không chịu thoát sau 5 giây thì `start` báo lỗi và không ghi gì, thay vì mở thêm cầu nối mới.
9. Khoá bị kẹt thì thông báo nêu đúng tệp phải xoá.
10. `supervise` gọi tay không còn xét "host còn chạy hay không"; nó vẫn không được đổi danh tính và vẫn phải giữ được cổng.

### 0.3. Hai P3 của lượt review 2

| Finding | Xử lý |
|---|---|
| F03 | §2.4: câu về hai cột PID nay loại trừ `supervise`, vì cổng quyết định ai là cầu nối; hàng đầu của bảng ghi rõ `url` "trống thì hỏi" chỉ ở devtunnel. §2.6: nói rõ phép so token sau khi vừa tạo tunnel. G10 có ca và đột biến |
| F04 | G8: thêm hai hàng `--public-url` và ba đột biến; ghi rõ lúc nào nơi khác xoay token. G7 nhóm (c) chạy cả hai nhánh, host khoẻ và host đã dừng |

### 0.4. Tự tấn công theo hai lớp trước khi trả

Rà mọi ô của hai bảng ở §6.2 và §6.3 trên bản thử r3 tìm ra thêm các chỗ sau, đều đã đóng:

- cùng danh tính, `--force`, mà tiến trình cũ không chết: bản thử đầu vẫn xoá PID khỏi tệp, thành một cầu nối không ai theo dõi. Nay §2.5 bước 6;
- vừa tạo tunnel mới mà `tunnelPid` cũ còn nằm trong tệp: nay mọi phép đổi danh tính đều đưa nó về 0;
- luật "`direct` mà tunnel còn chạy thì từ chối", và việc `supervise` xét "còn chạy": xoá đi thì không ca nào đỏ, vì `start` đã tắt tunnel và cổng đã chặn cầu nối thứ hai. **Bỏ hẳn**, thay vì viết ca cho luật thừa;
- `refresh-token` khi chưa có tệp: không cần bỏ `--force` riêng, vì tệp nào xuất hiện sau đó cũng là lệch danh tính (G7 nhóm b);
- hai ca so byte với bản chụp của một đồ giả khác, lệch nhau khi qua ranh giới giây: đã sửa.

## 1. nguon_cap_viec

Issue #1874. Gốc là câu trả lời của chủ kho ngày 24-12-2026 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`, tách việc ghi tệp trạng thái khỏi #1867. Đặc tả không phải lease.

### Hiện trạng (đọc mã `14bbded`, 24-12-2026)

| Nơi | Hỏng thế nào |
|---|---|
| `supervise_tunnel`, `rotate_token` | ghi từ bản trong bộ nhớ, nạp một lần lúc khởi động: token cũ đè token mới; lỗi ghi bị bỏ qua |
| `cmd_start` sau khi cầu nối sẵn sàng | ghi bản đọc trước vòng chờ: xoá mất `tunnelPid` mà tiến trình nền vừa ghi |
| `cmd_start` khi dùng lại cầu nối và đã có `url` | không ghi gì: token vừa xin bị rơi mất |
| `cmd_refresh_token`, `cmd_stop`, `ensure_tunnel`, `run_supervise_daemon` | ghi bản đọc đầu lệnh: đè thay đổi xen giữa |
| `save_host_state` | tạo tệp 0 byte rồi mới ghi: người đọc khác thấy tệp rỗng |
| `read_host_state` | tệp hỏng trả về như chưa có tệp: `start` sinh `localSecret` và tunnel mới, máy đã ghép đôi mất kết nối |
| `pick_mode` | khi đĩa ghi chế độ devtunnel (chuỗi rỗng), `config.json` có thể đổi chế độ, kể cả lúc lệnh nền chạy lại `start` |
| `run_bridge_http_server` | tự giữ cổng sau khi `mcpPid` đã được ghi: tiến trình nền thứ hai đè PID của cầu nối đang chạy rồi mới lỗi |

Người ghi khác duy nhất trong skill là `scripts/devtunnel-host.ps1`, khi máy không có bản Rust hoặc khi đặt `DKMT_FORCE_PS_HOST=1`. Các tệp Rust khác và `dkmt-cloud-creds.py` chỉ đọc. `supervise` chỉ do `start` sinh ra.

### Bản thử (24-12-2026, UTC)

Người soạn đã viết thử toàn bộ §2 và §6 trên bản sao của `14bbded`, ngoài kho, bằng Rust 1.83.0 như CI:

- **Nền** `14bbded` trên cùng máy Linux: 34/34 ca `dkmt-hostd`, 29/29 ca `dkmt-router`, `test_dkmt.py` 1680/1680, `build-release.sh --check` khớp. Không ca nào đỏ sẵn trên máy này.
- **Bản thử** (11:26Z tới 11:34Z): 51/51 ca `dkmt-hostd`, 10 lần liền, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ; thêm 60 lượt với 16 luồng, đạt hết; `test_dkmt.py` 1680/1680, **không sửa tệp test ấy** (chạy lại với tệp test của `3732199` lúc 11:38Z: cũng 1680/1680); `bin/` dựng lại hai lần ra cùng byte; không cảnh báo mới.
- **241 đột biến** chạy được trên Linux đều làm đúng ca đích đỏ, ở phép so của ca ấy.
- **Điều khiển từ xa, thử với Desktop Commander thật** (0.3.9, Linux, mạng chỉ có loopback, 11:14Z tới 11:17Z). Chạy `stop` rồi `start` trong một script từ cửa sổ lệnh của host: cả hai bị từ chối (HTTP 409), tệp nguyên byte. Chạy `start` tách rời rồi đóng cửa sổ: thành công, sang cổng mới. Có cửa sổ khác đang mở: `start` tách rời bị từ chối, tệp nguyên byte.
- **Windows thật: chưa chạy bản r3.** Tệp test đã dựng sẵn: `d3b51bdf11bdf86504298e5619108f59ca669f174781eed43e510c7d19e60439`, và hai đột biến của G16. Bản thử của r2 đã đạt 36/36 trên DESKTOP, 3 lần liền (08:09Z tới 08:13Z).
- G2 từng đỏ một lần trên DESKTOP ở bản thử r1, chưa biết vì sao; xem §11.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó là căn cứ cho số dòng ở §3 và các bảng ở §6.

## 2. Hợp đồng hành vi

### 2.1. Một đường ghi

Mọi thay đổi tệp trạng thái trong Rust đi qua một hàm `update_host_state`: giữ khoá → đọc lại từ đĩa → sửa → ghi → nhả khoá → trả về bản đang có trên đĩa.

- Khoá là `FileLock` của `osutil.rs`, chờ tối đa **20 giây**. `FileLock` coi khoá cũ hơn 15 giây là bỏ quên; chờ lâu hơn mức ấy thì lệnh chạy ngay sau khi tiến trình giữ khoá chết vẫn tự qua được. Quá hạn là lỗi, không ghi. Thông báo chép **nguyên câu** lỗi của `FileLock`, vì có một lỗi (tệp `.lock.gd` còn sót) người dùng phải tự xoá đúng tệp được nêu.
- Phần sửa trả lỗi, hoặc báo không có gì để sửa, thì không ghi. Phần sửa không gọi mạng, không chạy chương trình, không chờ. Nó được xem một PID còn chạy hay không.
- **Ai được tạo tệp:** `start`, và `supervise` ở chế độ `direct`. Nơi khác mà gọi `update_host_state` khi chưa có tệp thì nhận lỗi "chưa có tệp". Không nơi nào trong số ấy để lại thư mục hay tệp khoá.
- **Cách ghi, như nhau cho tệp mới và tệp cũ:** tạo tệp tạm rỗng cùng thư mục (Linux: quyền 0600) → đặt quyền trên tệp tạm → ghi nội dung và `sync_all` → `fs::rename` đè lên tệp thật. Tệp thật là liên kết thì đè lên tệp mà nó trỏ tới. Windows: `rename` lỗi thì thử lại, tổng cộng 15 lần, cách nhau 30 ms. Có lỗi thì xoá tệp tạm, tệp thật giữ nguyên.
- **Ngay trước mỗi lần `rename`** kiểm khoá còn là của mình, bằng `locks_intact` của osutil (nay `pub`). Không còn thì lỗi, không ghi. Bước này thu hẹp khe chứ không đóng hẳn: giữa lần kiểm và `rename` vẫn còn một khoảng rất ngắn. Không dùng thẳng `atomic_write_private`, vì hàm ấy ghi nội dung trước khi khoá quyền, và trên Windows giữ nguyên quyền của tệp cũ kể cả khi quyền ấy sai.
- Vì quyền luôn đi theo tệp tạm, mỗi lần ghi cũng chữa luôn tệp có quyền sai. Không còn bước đặt quyền nào khác cho tệp trạng thái.
- Windows: `whoami` chạy **trước** khi lấy khoá, một lần mỗi tiến trình. `icacls` chạy trong khoá, một lần mỗi lần ghi. Cả hai đi qua `run_with_timeout` với hạn 5 giây. Hàm ấy có thể tốn thêm tối đa 4 giây để dọn, nên khoá bị giữ lâu nhất khoảng 9,5 giây, dưới mức 15 giây. Nhả khoá tốn thêm tối đa 1 giây.

### 2.2. Ba kết quả đọc

Lệnh nào có thể ghi thì đọc dưới khoá (riêng hai luồng nền thì không, §2.8), và phân biệt:

- **chưa có tệp**: hệ thống báo không tồn tại, và đường dẫn ấy cũng không phải liên kết trỏ hỏng. Thư mục cha chưa có thì cũng là chưa có tệp, và không tạo gì;
- **đọc được**;
- **lỗi**: tệp rỗng, JSON hỏng, sai kiểu, hoặc không đọc được.

Gặp lỗi thì dừng: không ghi, không gọi `devtunnel`, không tắt hay mở tiến trình nào. `status` và `export-client-entry` giữ `read_host_state` cũ vì chỉ đọc.

Thông báo lỗi nêu đường dẫn tệp; JSON hỏng thì thêm dòng và cột. **Không** chép thông báo của `serde_json`, vì nó có thể trích giá trị gây lỗi, kể cả token. Không thông báo nào của packet này chứa token, `localSecret` hay địa chỉ tunnel.

### 2.3. Danh tính

Danh tính gồm **đủ bốn phần**: đã có tệp hay chưa, chế độ, `tunnelId`, cổng. Chưa có tệp là một danh tính riêng, khác mọi tệp, kể cả tệp `{}`.

- Mỗi lệnh chốt danh tính lúc đọc tệp lần đầu. `start` là nơi duy nhất được đổi danh tính; sau mỗi lần chính nó ghi thành công, nó lấy danh tính vừa ghi làm mốc mới.
- `refresh-token` phải chạy lại `start` thì sau đó lấy danh tính mà `start` **trả về** làm mốc cho nơi 7 và 8. Không đọc lại tệp để lấy mốc, vì như thế sẽ bỏ lọt thay đổi xảy ra ngay sau `start`.
- Có **một** hàm so, luôn so đủ bốn phần. Lệch thì trả lỗi: nơi khác vừa đổi tunnel, cổng hoặc chế độ, hãy chạy lại lệnh. Không có luật nhận giá trị của nơi khác, và không nơi nào so một phần.
- Hàm ấy được gọi ở mọi nơi trong bảng dưới. Lệch thì **không ghi, không tắt, không sinh, không đồng bộ, không đẩy**.

| # | Nơi so | Khi nào |
|---|---|---|
| 1 | `start` | trong khoá, trước khi ghi `tunnelId` của tunnel vừa tạo. Bước này lỗi vì bất cứ lý do gì thì báo ra stderr tên tunnel bị thừa |
| 2 | `start` | đọc lại tệp, ngay trước khi dừng cầu nối cũ |
| 3 | `start` | đọc lại tệp, ngay trước khi tắt tunnel cũ |
| 4 | `start` | trong khoá, lần ghi chính, tức ngay trước khi sinh tiến trình nền |
| 5 | `start` | khi cầu nối đã sẵn sàng, trước khi hỏi địa chỉ và đồng bộ |
| 6 | `start` và luồng tunnel | trong khoá, mỗi lần ghi `url` |
| 7 | `refresh-token` và luồng token | trong khoá, lúc ghi token |
| 8 | `refresh-token` không cần token mới | đọc lại tệp, trước khi đồng bộ |
| 9 | `refresh-token` phải chạy lại `start` | `start` nhận danh tính mà `refresh-token` đã đọc, kể cả "chưa có tệp", và so ngay sau lần đọc đầu |
| 10 | `supervise` | trong khoá, trước khi ghi `mcpPid` |
| 11 | hai luồng nền | đầu mỗi vòng, trước khi mở tunnel hay xin token |
| 12 | luồng tunnel | trong khoá, lúc ghi `tunnelPid`. Lệch thì tắt đúng tiến trình con vừa mở |

Giữa một lần so và việc ngay sau nó vẫn có khe:

- Sau nơi 2: `start` dừng đúng PID, đúng cổng, đúng secret của **bản vừa đọc lại**, không dùng bản đọc đầu lệnh. Việc dừng êm có thể kéo dài gần một phút; trong lúc ấy nơi khác đổi tệp thì nơi 3 hoặc nơi 4 thấy và lệnh lỗi. Host cũ khi ấy đã dừng, còn tệp là của nơi kia.
- Sau nơi 4: `supervise` tự đọc tệp, và từ chối khi cổng được truyền khác cổng trên đĩa (§2.8).

### 2.4. Bước chuẩn bị và luật từ chối

`start` và `supervise` dùng chung một hàm `prepare_state`, luôn tính trên bản vừa đọc từ đĩa. Hàm gộp cờ dòng lệnh như hiện nay: cờ không truyền thì giữ giá trị trên đĩa, `--allowed-host` thì thêm vào danh sách.

**Từ chối.** Chỉ `start` có luật này. Cầu nối hoặc tunnel ghi trên đĩa còn chạy thì trả lỗi và không ghi gì, khi:

- sắp phải tạo tunnel mới, tức đích là devtunnel mà chưa có `tunnelId`. Xét **trước** khi tạo tunnel, và xét lại lúc ghi tunnel ấy; hoặc
- ở lần ghi chính mà danh tính sẽ khác trên đĩa. Bình thường `start` vừa dừng xong host cũ nên không gặp; luật này chặn ca một lệnh khác vừa mở lại host.

*Còn chạy* nghĩa là PID trên đĩa khác 0, không phải chính tiến trình này, và `is_ours` như hiện nay trả đúng. Đi từ `tunnelId` trống hoặc cổng 0 sang một giá trị cũng là đổi. Thông báo nêu cổng cũ, hai PID, và bảo chạy `stop` trước.

**Trường nào giữ, xoá.** Khi danh tính đổi, chỉ có hai luật xoá:

- `tunnelId` đổi, ở chế độ nào cũng vậy ⇒ xoá `connectToken`. Token đi theo tunnel đã cấp nó;
- danh tính đổi ở bất cứ phần nào, trừ khi trước và sau đều là `direct` ⇒ xoá `url`. Ở `direct`, `url` là địa chỉ người dùng tự đặt. Xoá xong mới đặt `--public-url` nếu có.

Bảng đủ các phép chuyển. "Token mới" là token vừa xin, ghi theo §2.6. Đổi nhiều phần cùng lúc thì áp mọi hàng khớp, và xoá thắng giữ. Ở các hàng của `start` mà chế độ đích là `direct`, có `--public-url` thì `url` là giá trị ấy, thay cả `url` cũ, và tên máy chủ của nó được thêm vào `allowedHosts`; ở devtunnel cờ này là lỗi, như hiện nay. Hai cột PID là giá trị ngay trước khi sinh tiến trình nền, vì sau đó tiến trình nền tự ghi PID.

| Phép chuyển | `connectToken` | `url` | `localSecret` | `mcpPid` | `tunnelPid` |
|---|---|---|---|---|---|
| `start`, danh tính không đổi | giữ; devtunnel có thể là token mới | giữ; ở devtunnel mà trống thì hỏi | giữ; trống thì sinh | giữ nếu dùng lại cầu nối, không thì về 0 | giữ ở devtunnel; về 0 ở `direct` |
| `start`, `tunnelId` đổi ở devtunnel, kể cả từ trống | luôn là token mới | xoá rồi hỏi | như trên | về 0 | về 0 |
| `start`, `tunnelId` đổi ở `direct` | xoá, không xin | giữ | như trên | về 0 | về 0 |
| `start`, cổng đổi ở devtunnel, kể cả từ 0 | giữ, hoặc token mới | xoá rồi hỏi | như trên | về 0 | về 0 |
| `start`, cổng đổi ở `direct` | giữ | giữ | như trên | về 0 | về 0 |
| `start`, chế độ đổi, chiều nào cũng vậy | sang `direct` thì giữ; sang devtunnel thì giữ, hoặc token mới | xoá; devtunnel thì hỏi | như trên | về 0 | về 0 |
| `start`, chưa có tệp | devtunnel: token mới | devtunnel: hỏi | sinh | 0 | 0 |
| `start` hoặc `stop` mà việc dừng bị từ chối | giữ | giữ | giữ | giữ | giữ |
| `refresh-token` khi host khoẻ | giữ, hoặc token mới | giữ | giữ | giữ | giữ |
| `refresh-token` khi phải chạy lại `start` | theo hàng của `start` | như trái | như trái | như trái | như trái |
| `stop` | giữ | giữ | giữ | về 0 | về 0 |
| `supervise` lúc khởi động | giữ | giữ | giữ; trống thì sinh | PID của chính nó | giữ |
| Luồng tunnel | giữ | trống thì hỏi | giữ | giữ | PID con vừa mở |
| Luồng token | giữ, hoặc token mới | giữ | giữ | giữ | giữ |

Hai cột PID chỉ đổi khi trên đĩa vẫn là PID mà lệnh vừa xử lý. Ngoại lệ duy nhất là `supervise` lúc khởi động: nó đang giữ cổng nên nó **là** cầu nối, và luôn ghi PID của mình khi danh tính còn khớp. Hàng nào gặp danh tính lệch theo §2.3 thì không trường nào được ghi.

**Chế độ.** `start` chọn như hiện nay: cờ, rồi đĩa, rồi `config.json`. Khi đã có tệp trạng thái, `refresh-token` và `supervise` luôn dùng chế độ trên đĩa, không theo `config.json`; được truyền `--transport-mode` khác chế độ ấy thì lỗi, nói rõ chỉ `start` được đổi. `refresh-token` báo lỗi này ngay sau khi đọc tệp, trước cả `/health`. `refresh-token` gọi lại `start` thì truyền rõ chế độ và cổng đang có, và không bao giờ truyền `--force`.

Luật ấy không chạm đường chạy thường (đọc mã `14bbded`): `main.rs` để cờ trống khi người dùng không truyền; `devtunnel-host.ps1` chỉ truyền khi có `-TransportMode`; lịch 6 giờ không truyền. Lịch ấy **có** truyền cổng, nên `refresh-token` chỉ dùng cổng dòng lệnh khi cổng trên đĩa bằng 0, như hiện nay, và không coi cổng khác là lỗi. Chưa có tệp thì `refresh-token` chọn như `start`.

### 2.5. `start`

Nguyên tắc: **việc có thể bị từ chối làm trước, việc ghi làm sau.**

1. Đọc tệp, chốt danh tính. Lỗi đọc thì dừng. Có danh tính do `refresh-token` truyền vào thì so.
2. Chạy `prepare_state` trên bản vừa đọc để bắt lỗi sớm. Chưa ghi gì, chưa dừng gì.
3. Chế độ devtunnel: tìm `devtunnel`. Chưa có `tunnelId` thì xét luật từ chối, tạo tunnel; từ đây lệnh chạy tiếp y như người dùng đã truyền `--tunnel-id` ấy. Trong khoá: so danh tính, chạy lại `prepare_state` và luật từ chối, ghi. Sau đó bảo đảm cổng, và xin token nếu token hiện có còn không quá 12 giờ như hiện nay. Lỗi mạng ở bước này không làm mất cấu hình cũ, và host cũ vẫn chạy.
4. Dùng lại cầu nối khi `/health` báo sẵn sàng, đúng cầu nối Rust, đúng chế độ, **và** danh tính lúc đầu lệnh bằng danh tính đích. Không thì: đọc lại tệp, so (nơi 2), rồi gọi `stop_bridge` với PID, cổng và `localSecret` **của bản vừa đọc lại** (cổng trên đĩa bằng 0 thì dùng cổng dòng lệnh), và cờ `--force` của người dùng. Bị từ chối thì lệnh lỗi ngay: không ghi, không tắt tunnel, không sinh; token vừa xin bị bỏ.
5. Danh tính đổi, hoặc đích là `direct`: đọc lại tệp, so (nơi 3), tắt tunnel có trong bản vừa đọc lại. Danh tính không đổi ở devtunnel thì **không** đụng tới tunnel; cầu nối mới sẽ nhận lại nó.
6. Chờ hai tiến trình vừa dừng biến mất, tối đa 5 giây. Còn sống thì lỗi, không ghi. Cần bước này vì `--force` và lệnh tắt tunnel không cho biết kết quả.
7. Ghi một lần, trong khoá: so danh tính (nơi 4), chạy lại `prepare_state` trên bản đọc lại và luật từ chối, ghi token vừa xin theo §2.6, đưa PID vừa dừng về 0. Rồi sinh tiến trình nền, trừ khi dùng lại cầu nối.
8. Chờ cầu nối sẵn sàng, tối đa 65 giây như hiện nay.
9. Đọc lại tệp và so danh tính. Ở devtunnel: `url` trống thì hỏi địa chỉ và ghi theo §2.6; đồng bộ cấu hình máy khách từ bản mới nhất; chỉ đẩy gói lên đám mây khi token do chính lệnh này ghi.

Lệnh in trạng thái đang có trên đĩa ở cuối lệnh. Từ sau bước 4 tới hết bước 7, một lỗi (khoá kẹt, đĩa đầy, nơi khác đổi tệp) để lại host đã dừng và tệp nói về cấu hình cũ hoặc của nơi kia; chạy lại `start` là đủ.

### 2.6. Ghi kết quả của việc chậm

Token, địa chỉ tunnel và PID tunnel đều có sau một việc chậm. Mọi lần ghi loại này so danh tính trong khoá theo §2.3, cộng thêm:

| Trường | Điều kiện thêm; không đạt thì giữ giá trị trên đĩa, không phải lỗi |
|---|---|
| `connectToken` | token trên đĩa đúng bằng token thấy trước khi xin. Không so hạn |
| `url` | trên đĩa còn trống, và địa chỉ mới không rỗng |
| `tunnelPid` | `tunnelPid` trên đĩa vẫn đúng bằng giá trị thấy trước khi mở. Không đạt thì tắt con vừa mở |

- **Một luật cho cả ba nơi xin token** (`start`, `refresh-token`, luồng token), trong một hàm chung. Token trên đĩa đã khác nghĩa là nơi khác vừa xoay xong **cho cùng tunnel ấy**, nên giữ token ấy, kể cả khi lệnh này có `--force-refresh`.
- Ở `start`, cả hai vế của phép so đều lấy **sau** `prepare_state`: "token thấy trước khi xin" là token còn lại sau `prepare_state` ở bước 2; "token trên đĩa" là token còn lại sau `prepare_state` ở bước 7. Hệ quả: người dùng truyền `--tunnel-id` khác thì cả hai vế đều trống, nên token vừa xin cho tunnel mới **luôn** được ghi, và token mà nơi khác vừa xoay cho tunnel cũ bị bỏ. Không cần luật riêng.
- Lệnh vừa tạo tunnel thì mốc là bản vừa ghi ở bước 3, khi tệp đã mang `tunnelId` mới và token trống. Từ đó tới bước 7 mà nơi khác ghi token, thì đó là token của **chính tunnel mới**, nên được giữ như mọi ca khác.
- Không ghi token thì `Refreshed` là `false` và không đẩy lên đám mây. Ghi lỗi hoặc danh tính lệch thì lệnh lỗi; luồng token thì báo ra stderr và thử lại vòng sau. Không đồng bộ, không đẩy token chưa lưu.
- Đồng bộ sang cấu hình máy khách luôn dùng bản mới nhất trên đĩa, và bỏ qua khi chế độ là `direct`, hoặc `url` trống, hoặc token trống. `refresh-token` vẫn đồng bộ khi không cần xoay token, như hiện nay, từ một lần đọc mới.

### 2.7. `stop`

- **Chưa có tệp:** giữ như hiện nay. Trả thành công cùng JSON trạng thái với cổng của dòng lệnh; không tắt gì, không tạo thư mục, tệp hay tệp khoá.
- Có tệp, theo đúng thứ tự:
  1. gọi `stop_bridge` với PID, cổng và `localSecret` trên đĩa (cổng bằng 0 thì dùng cổng dòng lệnh) và cờ `--force`. Cầu nối đi trước vì nó có thể mở lại tunnel. **Bị từ chối thì lệnh lỗi ngay: chưa ghi gì, tunnel còn sống;**
  2. trong khoá, đặt `mcpPid` về 0, và lấy `tunnelPid` từ bản **vừa đọc lại** ấy;
  3. tắt tunnel, rồi trong khoá đặt `tunnelPid` về 0.
- Chỉ đặt 0 khi trên đĩa vẫn là PID vừa xử lý.
- `stop` không so danh tính, vì nó phải dừng được host dù danh tính là gì.

### 2.8. `supervise` và hai luồng nền

**Lúc khởi động**, theo đúng thứ tự:

1. Đọc tệp, chốt danh tính, chọn chế độ.
2. Tìm `devtunnel` (chỉ ở devtunnel) và Desktop Commander.
3. Chạy thử `prepare_state`. Đã có tệp mà danh tính sẽ đổi, ở bất cứ phần nào, thì lỗi: chỉ `start` được đổi.
4. **Giữ cổng** `127.0.0.1:<port>`, thử tối đa 5 giây.
5. Trong khoá: so danh tính, chạy `prepare_state`, ghi `mcpPid`. Tệp xuất hiện sau bước 1, kể cả `{}`, là danh tính khác, nên lỗi ở đây; tệp có từ bước 1 mà còn khớp thì đã qua luật ở bước 3.
6. Phục vụ trên chính cổng đang giữ.

Lỗi ở bước nào trước lần ghi thì tệp không đổi và không được tạo. http_server thêm hàm nhận sẵn `TcpListener`; `run_bridge_http_server` giữ nguyên chữ ký và gọi hàm ấy, nên `main.rs` không đổi.

**Hai luồng** không giữ bản trạng thái nào trong bộ nhớ để ghi, chỉ giữ danh tính để so. Lần đọc đầu mỗi vòng **không** lấy khoá: việc ghi là nguyên tử nên đọc không gặp tệp dở; luồng tunnel đọc mỗi 5 giây; và `/shutdown` kết thúc tiến trình ngay, nên càng ít lúc giữ khoá càng ít khả năng để sót tệp khoá. Mọi lần ghi của chúng vẫn khoá, đọc lại và so lại.

**Luồng tunnel**, mỗi vòng:

1. Đọc tệp và so danh tính. Lỗi, chưa có tệp, hoặc lệch thì báo ra stderr, chờ 5 giây, không mở tunnel.
2. `tunnelPid` còn chạy thì nhận lại, không mở thêm, như hiện nay.
3. Mở tunnel rồi ghi `tunnelPid` **ngay**, trước khi hỏi địa chỉ. Lỗi khi ghi thì báo ra stderr và thử lại mỗi giây trong lúc con còn chạy.
4. `url` còn trống thì hỏi địa chỉ và ghi riêng.

**Luồng token**, mỗi 30 phút như hiện nay: đọc tệp và kiểm như bước 1 trước khi xin token; không đạt thì bỏ qua vòng ấy.

Tên trường, kiểu trường và đầu ra các lệnh khi thành công không đổi. "Đã có tệp hay chưa" chỉ nằm trong bộ nhớ, không ghi ra tệp.

### 2.9. Khi điều khiển từ xa qua chính host ấy

Cửa sổ lệnh mở qua host là một phiên của host, nên `start` hay `stop` gọi từ đó luôn gặp HTTP 409: hoặc "còn lệnh đang chạy", hoặc "còn cửa sổ lệnh". Đặt hai lệnh vào một script chạy trong cửa sổ ấy cũng vậy.

Cách đúng, ghi trong tài liệu:

1. viết một script: chờ vài giây, chạy **một** lệnh `start` với cờ mới, ghi kết quả ra tệp;
2. chạy script bằng tiến trình tách rời (`Start-Process … -WindowStyle Hidden` trên Windows, `setsid nohup … &` trên Linux), rồi để cửa sổ lệnh kết thúc;
3. bị từ chối thì host và kênh vẫn còn, đọc tệp kết quả để biết ai đang giữ;
4. đổi tunnel hoặc cổng thì địa chỉ cũ hết hiệu lực, máy gọi phải nhận mục ghép đôi mới.

Thông báo từ chối của `stop_bridge` (có từ #1873) nói thêm hai điều này: cửa sổ đang gọi cũng tính là còn mở, hãy chạy tách rời; và `--force` ngắt lệnh của **mọi** phiên. Không câu nào khuyên `--force` mà bỏ vế sau.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
3. `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs`
4. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
5. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
6. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
7. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
8. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Vì sao có từng nhóm:

- **osutil**: đổi đúng một từ, cho `locks_intact` thành `pub`. Mã chủ khoá là dữ liệu riêng của osutil, nên supervisor không tự kiểm được. Cách khác là thêm một hàm mới hoặc dùng `atomic_write_private`; cách đầu dài hơn, cách sau làm sai §2.1.
- **bin/**: chỉ do `scripts/build-release.sh` sinh ra. Số bản dựng tính từ toàn bộ nguồn, nên sửa một ca kiểm thử cũng đổi cả ba tệp chạy. Dựng lại **một lần, sau cùng**, trước khi review mã; sửa `rust/` sau đó thì dựng lại.
- `scripts/test_dkmt.py` và `main.rs` **không** đổi: bản thử qua trọn bộ ấy mà không sửa.

Không thêm thư viện. Số dòng theo `git diff --numstat` giữa `14bbded` và bản thử (11:32Z 24-12-2026):

| Tệp | Thêm | Xoá |
|---|---|---|
| supervisor | 1960 | 272 |
| — trong đó mã | khoảng 690 | khoảng 270 |
| — trong đó ca kiểm thử | khoảng 1265 | 0 |
| http_server | 11 | 2 |
| osutil | 1 | 1 |
| devtunnel.md | 12 | 0 |
| **Tổng, không kể `bin/`** | **1984** | **275** |
| `bin/SHA256SUMS` | 5 | 5 |
| ba tệp chạy trong `bin/` | nhị phân, `numstat` không đếm dòng | |

**Thứ tự:** làm **sau khi** PR #1883 (#1873) merge, vì cả tám tệp đều do #1873 sửa hoặc tạo. Base lấy từ master lúc cấp lease. Packet `dkmt-hostd-danh-tinh-tien-trinh-2` (#1875) làm sau packet này. r3 của #1875 viết trên r2 của packet này, nên trước khi review phải đối chiếu lại: nơi tắt cầu nối nay là `stop_bridge`, `start` nay có tắt tunnel, và thứ tự ghi đã đổi.

## 4. ngoai_pham_vi

- Nhận diện tiến trình chặt hơn `is_ours`, và xử lý khi tắt tiến trình bị lỗi: #1875.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`; tài liệu ghi rõ.
- Hai lệnh `start` cùng danh tính chạy cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Chỉ một tiến trình nền giữ được cổng; tiến trình kia thoát lỗi và không ghi gì.
- Khoá tính theo chuỗi đường dẫn. Hai đường dẫn khác nhau tới cùng một tệp không chung khoá. Các lệnh trong skill luôn dùng một đường dẫn.
- Sửa cách hoạt động của `FileLock` và `stop_bridge`. Packet chỉ gọi chúng và thêm chữ vào một câu thông báo. Điểm yếu đã biết của `.lock.gd` ở §11.
- Cầu nối thoát đúng lúc nó giữ khoá thì lệnh có thể phải chờ khoảng 15 giây để khoá thành bỏ quên. Chấp nhận.
- `start` bị từ chối sau khi đã bảo đảm cổng trên tunnel thì để lại một mục cổng thừa ở phía Microsoft. Vô hại: không có gì nghe ở cổng ấy.
- Bắt `start` phải có `--port` khi host đang ở cổng khác mặc định (§0.2 mục 2).
- Trường lạ trong tệp vẫn bị bỏ khi ghi, như hiện nay.
- Tự xoá tunnel thừa trên máy chủ Microsoft.
- Cài bản mới lên ASUS và DESKTOP: E4, làm sau, từng máy một.

## 5. muc_tieu

1. Hai nơi ghi xen nhau không làm mất trường của nhau (tệp 1).
2. Token mới không bao giờ bị thay bằng token cũ, token không bao giờ sang tunnel khác, và ở devtunnel lệnh ép xoay luôn có tác dụng: lệnh thành công thì token trên đĩa khác token lúc bắt đầu. Ở `direct` không có token để xoay (tệp 1).
3. Tệp hỏng không làm mất `localSecret` hay `tunnelId`, và chương trình không tự tạo ra tệp hỏng (tệp 1, 3).
4. Lệnh chuẩn bị cho một danh tính không ghi, tắt hay mở gì khi danh tính trên đĩa đã khác (tệp 1, 2). Việc dừng host bị từ chối thì tệp trạng thái, tunnel và host còn nguyên (tệp 1).
5. Tài liệu nói đúng hành vi khi tệp hỏng, khi đổi tunnel, cổng hoặc chế độ, khi điều khiển từ xa, và giới hạn của bản PowerShell (tệp 4).

Mỗi mục tiêu có đột biến phá thẳng nó:

| Mục tiêu | Đột biến | Ca |
|---|---|---|
| 1 | bỏ khoá khi ghi; `start` hoặc luồng tunnel ghi bản đọc cũ | G1; G13 |
| 2 | bỏ `--force-refresh` khi token còn hạn hơn 12 giờ; bỏ phép so token; giữ token của tunnel cũ | G15; G15; G8 |
| 3 | coi tệp hỏng như chưa có tệp; làm rỗng tệp thật trước khi ghi | G5; G3 |
| 4 | bỏ phép so danh tính, ở từng nơi; ghi hoặc tắt tunnel trước khi cầu nối chịu dừng | G7; G6, G11 |
| 5 | xoá từng câu tài liệu | G19 |

Tệp 5 tới 8 là bản dựng của tệp 1 tới 3, phục vụ mọi mục tiêu.

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor, và chạy trong `.github/workflows/dkmt-bin.yml`.

### 6.1. Cô lập, bắt buộc

Mọi việc ra ngoài gom vào một chỗ thay được (trait hoặc cấu trúc các hàm), và mọi hàm ở §2 nhận chỗ ấy làm tham số. Danh sách đủ:

- nạp `config.json`; tên máy; tìm và chạy `devtunnel` (`create`, `port`, `show`, `token`); chọn đường mạng (`relay_route`, vì nó đọc `~/.dkmt/config.json` và mở kết nối thật); tìm Desktop Commander;
- mở tunnel, trả về tay cầm có ba việc: lấy PID, hỏi còn chạy, tắt;
- giữ cổng `127.0.0.1:<port>`;
- xem PID còn chạy (`is_ours`); tắt tunnel; **dừng cầu nối** (nhận PID, cổng, secret, cờ `--force`, và có thể trả lỗi); hỏi `/health`; sinh tiến trình nền, trong đó có `env::set_var`;
- đồng bộ cấu hình máy khách; đẩy gói lên đám mây;
- `whoami`; đặt quyền tệp; ghi cảnh báo; ngủ; ba hạn chờ (khoá, cổng, sẵn sàng).

`cmd_start`, `cmd_stop`, `cmd_refresh_token`, `format_status_output` và `run_supervise_daemon` thật chỉ truyền bản thật rồi gọi đúng các hàm mà ca gọi. Mỗi vòng của hai luồng nền là một hàm; phần `supervise` tới hết lần ghi `mcpPid` là một hàm.

**Ca mới** không gọi `EnvCtx::current()`, không đổi biến môi trường, không chạm `~/.dkmt` hay `~/.gemini`, không gọi mạng, không giữ và không thử một cổng cố định nào. Máy chạy ca có thể đang có cầu nối thật ở 18765. Đồ giả nhận số cổng được yêu cầu, ghi lại số ấy, rồi trả listener trên cổng trống do hệ thống cấp (cổng 0). "Cổng bị chiếm" cũng do đồ giả trả lỗi. Bản giữ cổng thật chỉ được gọi với cổng 0, hoặc với cổng hệ thống vừa cấp mà ca đang giữ. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ.

**Ca có sẵn của base** giữ nguyên, kể cả ba ca có chạm ra ngoài: `health_probe_sends_the_secret_only_to_a_bridge` gọi listener riêng trên `127.0.0.1`; một ca của `netroute.rs` mở UDP tới địa chỉ tài liệu `192.0.2.1`; `cloud_push_runs_only_when_enabled` đổi hai biến môi trường. Ca mới không đọc hai biến ấy.

Token thử là JWT giả dựng trong ca. Trước lệnh được đo, mọi trường mà ca sẽ kiểm đều khác trống và khác giá trị mới, trừ đúng trường mà ca muốn trống. Ca so giá trị thô trên đĩa. Đồ giả của cầu nối **giữ trạng thái**: nó chỉ chịu dừng khi được hỏi đúng cổng và đúng secret của cầu nối đang chạy, và từ chối khi ca đặt "còn phiên mở"; có `--force` thì luôn chết, trừ PID mà ca đặt là không chết được. "Lời gọi" trong các bảng là lời gọi có tác dụng ra ngoài: `devtunnel`, mở tunnel, tắt, dừng, sinh, đồng bộ, đẩy. Giữ cổng, xem PID, hỏi `/health`, đọc tên máy và nạp cấu hình không tính.

**Không đỏ vì lý do ngoài mã.** Trên Windows, một tên vừa xoá có thể chưa dùng lại được ngay, và chương trình khác có thể mở tệp trong chốc lát. Vì thế:

- mỗi đồ giả có thư mục tạm riêng, tên không bao giờ dùng lại trong một lần chạy;
- không ca nào tạo lại một tên vừa xoá, trừ qua chính `FileLock`. Tệp khoá cũ ở G2 được tạo trong một thư mục chưa từng có khoá;
- hạn chờ khoá trong ca là hạn thật; chỉ rút ngắn ở đúng đoạn mà ca cố ý giữ khoá (G2, G14);
- ca đòi "lỗi" thì đòi đúng lỗi ấy, không nhận bừa lỗi khoá;
- ca đòi "không còn tệp nào" thì chờ tối đa 2 giây rồi mới kết luận;
- ca so byte thì so với bản chụp của chính đồ giả ấy, vì token giả mang giờ hiện tại;
- **G2 đỏ thì dòng lỗi phải đủ để tìm nguyên nhân**: bước nào, lỗi gốc của khoá, và tên, tuổi, kích thước của mọi tệp cạnh tệp trạng thái. Người chạy trên máy thật lưu toàn bộ đầu ra vào tệp.

Không điều nào nới phép đo: mọi đột biến khoá vẫn bị bắt.

### 6.2. Bảng so danh tính × nơi áp dụng

Mỗi nơi chạy với ba thay đổi riêng (sang `direct`, đổi `tunnelId`, đổi cổng). Với mỗi thay đổi, thử cả lúc host do nơi kia mở còn sống và lúc đã dừng; riêng hàng "7, `refresh-token`" và hàng 8 chỉ thử lúc còn sống. Kết quả bắt buộc ở mọi ô: byte trên đĩa đúng như nơi kia vừa ghi, và không có lời gọi nào ngoài cột "Đã gọi".

Mỗi nơi trong mười hai nơi có **bốn** đột biến, chạy riêng (hai hàng cùng số dùng chung một phép so, nên chung bộ bốn; ca vẫn chạy qua từng hàng): bỏ cả phép so; bỏ vế chế độ; bỏ vế `tunnelId`; bỏ vế cổng. Nơi 1, 2, 3, 4, 8, 9, 10 có thêm đột biến thứ năm: bỏ vế "đã có tệp". Năm nơi kia không cần: tới đó lệnh đã đọc hoặc ghi một tệp có thật, và mất tệp thì đã có vế khác hoặc lỗi "chưa có tệp" bắt. Tất cả đều phải làm G7 đỏ.

| Nơi ở §2.3 | Đĩa đổi vào lúc | Đã gọi | Kết quả thêm |
|---|---|---|---|
| 1 | `devtunnel create` | `create` | lệnh lỗi; cảnh báo tên tunnel thừa đúng một lần |
| 2 | `devtunnel token`, host đã dừng | `port`, `token` | lệnh lỗi |
| 2 | hỏi `/health` | `port` | lệnh lỗi; không dừng, không sinh |
| 3 | dừng cầu nối cũ, lệnh có đổi cổng | `port`, dừng cầu nối | lệnh lỗi; không tắt tunnel, không sinh |
| 4 | dừng cầu nối cũ, danh tính giữ nguyên | `port`, dừng cầu nối | lệnh lỗi; không sinh |
| 4 | tắt tunnel cũ, lệnh có đổi cổng | `port`, dừng cầu nối, tắt tunnel | lệnh lỗi; không sinh |
| 4 | `devtunnel token`, cầu nối khoẻ nên được dùng lại | `port`, `token` | lệnh lỗi; không dừng gì |
| 5 | sinh tiến trình nền | `port`, dừng cầu nối, sinh | lệnh lỗi; không hỏi địa chỉ, không đồng bộ |
| 6, `start` | `devtunnel show` | như nơi 5, `show` | lệnh lỗi; `url` không bị ghi |
| 6, luồng tunnel | `devtunnel show` | mở tunnel, `show` | một cảnh báo; `url` không bị ghi |
| 7, `refresh-token` | `devtunnel token` | `token` | lệnh lỗi |
| 7, luồng token | `devtunnel token` | `token` | một cảnh báo |
| 8 | hỏi `/health`, token còn hạn | không có | lệnh lỗi; không đồng bộ |
| 9 | hỏi `/health` | không có | lệnh lỗi; không chạy `start` |
| 10 | giữ cổng | không có | lệnh lỗi; `mcpPid` không bị ghi |
| 11, cả hai luồng | trước vòng | không có | mỗi luồng một cảnh báo |
| 12 | mở tunnel | mở tunnel | con vừa mở bị tắt đúng một lần |

G7 còn sáu nhóm ca, cùng quy tắc:

- (a) lúc đầu chưa có tệp, nơi khác tạo tệp chế độ khác trong lúc `create`, `token` hoặc giữ cổng ⇒ lỗi, tệp của nơi kia nguyên byte, không dừng, không sinh;
- (b) như (a) nhưng tệp mới là `{}`; thêm lúc `refresh-token` thấy chưa có tệp rồi `start` đọc lại ⇒ như (a). Tệp mới chỉ có `mcpPid` hoặc `tunnelPid` của một tiến trình đang chạy, xuất hiện ngay trước nơi 2, nơi 3 hoặc nơi 4 ⇒ như (a), và tiến trình ấy không bị đụng tới;
- (c) tệp bị xoá lúc `refresh-token` hỏi `/health`, khi `tunnelId` trống và cổng 0. Chạy **cả hai** nhánh: host đã dừng (nơi 9) và host khoẻ, token còn hạn (nơi 8) ⇒ lỗi, không tạo tệp, 0 lời gọi, 0 lần đồng bộ;
- (d) `supervise` được truyền chế độ, `tunnelId` hoặc cổng khác trên đĩa ⇒ lỗi trước khi giữ cổng, byte không đổi;
- (e) `refresh-token` được truyền chế độ khác trên đĩa, cả hai chiều, host đang chạy rồi đã dừng ⇒ lỗi, byte không đổi; sau lần đọc tệp không có việc nào nữa, kể cả hỏi `/health` và nạp `config.json`;
- (f) `refresh-token` phải chạy lại `start` với `tunnelId` trống, với cổng 0, với cả hai, có và không `--force-refresh` ⇒ thành công, đĩa có đủ `tunnelId` và cổng, đồng bộ đủ. Nơi khác đổi `tunnelId` ngay sau khi `start` xong ⇒ lỗi, thay đổi ấy còn nguyên.

Đột biến của G7, tổng 71:

- 55 ở mười hai nơi trên; 4 trên chính hàm so, bỏ từng phần;
- bỏ cảnh báo tunnel thừa; không tắt con khi lệch; cho `supervise` đổi danh tính; dừng cầu nối trước lời gọi mạng;
- nhận cờ chế độ khác đĩa, ở hàm chung rồi ở từng lệnh trong hai lệnh; hỏi `/health` trước khi xét cờ;
- `refresh-token` không giao mốc "chưa có tệp" cho `start`;
- sau `start`: giữ mốc cũ lúc ghi token; giữ mốc cũ trước khi đồng bộ; đọc lại tệp làm mốc.

### 6.3. Bảng quy tắc khác × nơi áp dụng

Mỗi ô nêu ca kiểm. Ô "—" là không áp dụng, kèm chữ chỉ lý do dưới bảng. Đột biến ghi ở §6.4. Nơi nào có dòng mã riêng thì có đột biến riêng ở đúng dòng ấy. Các nơi gọi chung một hàm (hàm đọc; phép so token) thì đột biến nằm ở hàm chung, và ca vẫn chạy qua từng nơi.

| Quy tắc | `start` | `refresh-token` | `stop` | `supervise` | luồng tunnel | luồng token |
|---|---|---|---|---|---|---|
| Tệp hỏng thì dừng | G5 | G5 | G5 | G5 | G5 | G5 |
| Chưa có tệp | tạo được: G4, G9 | chạy `start`: G4 | thành công, không tạo gì: G4 | `direct` tạo được, devtunnel lỗi: G4 | không làm gì: G4 | không làm gì: G4 |
| Tệp xuất hiện sau lần đọc đầu, kể cả `{}` | G7 | G7 | — a | G7 | — b | — b |
| Từ chối ghi khi host còn chạy | G6, trước khi tạo tunnel và ở cả hai lần ghi | cờ khác đĩa là lỗi: G7; chạy lại `start` thì theo `start` | — c | không được đổi: G7 | — d | — d |
| Dừng cầu nối trước mọi lần ghi; bị từ chối thì mọi thứ còn nguyên | G6 | G9 | G11 | — n | — n | — n |
| Cổng, secret, PID dùng để dừng lấy từ bản đọc lại | G6 | — g | G11 | — n | — n | — n |
| Chỉ ngắt ngay khi người dùng có `--force` | G6 | không bao giờ: G9 | G11 | — n | — n | — n |
| Tiến trình cũ chưa hết thì không ghi | G6 | — g | — o | — n | — n | — n |
| Tắt tunnel đúng lúc, sau cầu nối | G6, G8 | — g | G11 | — n | con vừa mở: G12 | — n |
| Ghi chỉ khi khoá còn là của mình | G2 | G2 | G2 | G2 | G2 | G2 |
| Lần đọc đầu có lấy khoá không | có: G2 | có: G2 | có: G2 | có: G2 | không: G12 | không: G15 |
| `supervise` ghi PID của mình dù `mcpPid` đã đổi | — i | — i | — i | G10 | — i | — i |
| `--public-url` thay `url` cũ và vào `allowedHosts` | G8 | — p | — p | — p | — p | — p |
| Đổi danh tính thì xoá đúng trường cũ | G8 | qua `start`: G7 | — d | — d | — d | — d |
| Mốc sau khi chạy lại `start` | — e | G7 | — e | — e | — e | — e |
| Có theo `config.json` không | có: G9 | không: G9 | — f | không: G9 | — f | — f |
| Đặt `mcpPid` về 0 có điều kiện | G11 | — g | G11 | — h | — i | — i |
| Đặt `tunnelPid` về 0 có điều kiện | G11 | — g | G11 | — i | — k | — i |
| Ghi `tunnelPid` chỉ khi PID đã thấy còn nguyên | — i | — i | — i | — i | G12 | — i |
| Không đè `url` đã có, không ghi bản cũ | G13 | — g | — i | — i | G13 | — i |
| Không đè token nơi khác vừa ghi cho cùng tunnel | G15 | G15 | — i | — i | — i | G15 |
| Token của tunnel cũ không sang tunnel mới | G8 | — d | — d | — d | — d | — d |
| `--force-refresh` có tác dụng khi token còn hạn | — l | G15 | — l | — l | — l | — l |
| Chỉ đẩy khi chính mình ghi token | G15 | G15 | — i | — i | — i | G15 |
| Đồng bộ từ bản mới nhất, kể cả khi không xin token | G15, G17 | G15, G17 | — m | — m | — m | chỉ khi vừa ghi: G15 |

Lý do của ô "—":

- a: chưa có tệp thì `stop` xong ngay, không còn bước nào sau đó.
- b: mỗi vòng đọc lại tệp từ đầu; danh tính để so được `supervise` giao, nên tệp lạ là lệch, thuộc nơi 11.
- c: `stop` không nhận danh tính nào để đổi, và phải dừng được host dù danh tính là gì (§2.7).
- d: nơi này không đổi danh tính.
- e: nơi này không gọi `start`.
- f: nơi này không chọn chế độ.
- g: `refresh-token` không tự làm; cần thì đi qua `start`, thuộc cột `start`.
- h: `supervise` ghi PID của chính nó, không xoá.
- i: nơi này không ghi trường ấy, hoặc không xin token.
- k: con chết thì vòng sau mở con mới và ghi PID mới, không đặt 0.
- l: chỉ `refresh-token` có cờ này.
- m: nơi này không đồng bộ cấu hình máy khách.
- n: nơi này không dừng cầu nối, không tắt tunnel của ai.
- o: `stop` chưa kiểm tiến trình đã hết sau `--force`; thuộc #1875.
- p: chỉ `start` nhận cờ này.

Các câu còn lại của §2: chờ khoá, thu hồi khoá cũ, câu lỗi của khoá ở G2; cách ghi và quyền ở G3, G16; `refresh-token` dùng cổng trên đĩa ở G9; hạn giữ cổng 5 giây, hạn sẵn sàng 65 giây ở G10; PID của chính tiến trình không tính là còn chạy ở G6; chờ tối đa 5 giây cho tiến trình cũ hết ở G6; không sẵn sàng thì `start` lỗi ở G8; `stop` không so danh tính ở G11; `start` trả về trạng thái trên đĩa ở G13; luồng token báo lỗi ghi ở G15.

### 6.4. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, báo hiệu, rồi đợi 300 ms; luồng B cập nhật trường khác. Phần sửa của B thấy thay đổi của A; tệp cuối có cả hai; trong lúc A sửa có tệp `<đường dẫn>.lock` | Bỏ khoá khi ghi; khoá sai tên |
| G2 · 1,3 | Ca giữ khoá thật ⇒ cả đọc lẫn cập nhật đều lỗi, byte không đổi. Nhả khoá rồi, phần sửa trả lỗi ⇒ nhận đúng lỗi ấy, byte không đổi. Tệp khoá cũ 16 giây ⇒ thành công. Tệp khoá cũ kèm `.lock.gd` cũ ⇒ lỗi nêu đúng đường dẫn `.lock.gd`, byte không đổi. Nơi khác giành khoá trong lúc đặt quyền tệp tạm ⇒ lỗi, byte không đổi, không còn tệp tạm, tệp khoá của nơi kia còn nguyên. Hạn chờ thật lớn hơn 15 giây | Bỏ khoá khi đọc; hạ hằng số xuống 10; ghi khi phần sửa lỗi; bỏ kiểm khoá; kiểm khoá trước khi đặt quyền thay vì ngay trước `rename`; câu lỗi chỉ còn loại lỗi |
| G3 · 3 | Lúc gọi `whoami` giả chưa có tệp khoá. Lúc gọi hàm đặt quyền giả: đích là tệp tạm 0 byte, và tệp thật không rỗng. Đặt quyền lỗi ⇒ thư mục không còn tệp nào. Linux: tệp quyền 0644 thành 0600 sau một lần ghi; ghi qua liên kết ⇒ liên kết còn, tệp đích đổi | Ghi nội dung trước khi đặt quyền; bỏ đặt quyền; không dọn tệp tạm; `rename` đè lên liên kết; `whoami` trong khoá; làm rỗng tệp thật trước khi ghi |
| G4 · 3 | Chưa có tệp, thử cả khi thư mục cha chưa có và khi đã có. `stop` ⇒ thành công, JSON có cổng của dòng lệnh và `McpPid` 0; `supervise` ở devtunnel ⇒ lỗi; hai luồng nền ⇒ không làm gì. Sau cả bốn: 0 lời gọi, không có tệp, thư mục hay tệp khoá nào. `start` ⇒ tạo được tệp có `tunnelId`. `refresh-token` ⇒ chạy `start`, tạo một tunnel, sinh một. `supervise` ở `direct` ⇒ tạo được tệp, có `mcpPid` | Hàm đọc tạo thư mục; `stop` lỗi khi chưa có tệp; `stop` trả cổng 0; `refresh-token` lỗi khi chưa có tệp; `supervise` devtunnel được tạo; `supervise` `direct` không được tạo; `start` không được tạo lúc ghi tunnel; luồng coi chưa có tệp là hợp lệ; ghi xong không nhớ là đã có tệp; không sinh `localSecret` |
| G5 · 3 | Bốn nội dung hỏng: rỗng, `{`, JSON cụt ngay sau token, token nằm ở trường số; thêm đường dẫn là thư mục và liên kết trỏ hỏng (Linux). `start` hai chế độ, `stop`, `refresh-token`, `supervise` ⇒ lỗi có đường dẫn, đúng dòng và đúng cột, không có ba chuỗi đánh dấu của token, secret, `url`. Hai luồng nền ⇒ mỗi luồng một cảnh báo có dòng và cột. Byte không đổi, 0 lời gọi | Coi lỗi như chưa có tệp; chép thông báo `serde_json`; bỏ cột; coi liên kết hỏng như chưa có; luồng nền im lặng |
| G6 · 4 | Bốn lệnh `start`: đổi `tunnelId`, đổi cổng, sang `direct`, và không đổi gì nhưng cầu nối không khoẻ; mỗi lệnh với chỉ cầu nối, chỉ tunnel, rồi cả hai còn chạy; mỗi tổ hợp với: chịu dừng, còn phiên mở, còn phiên mở kèm `--force`. **Còn phiên mở, không `--force`** ⇒ lỗi có chữ `--force`, byte không đổi, cả hai tiến trình còn sống, không lời gọi nào sau lần hỏi. **Còn lại** ⇒ thành công, thứ tự là cầu nối, tunnel, sinh; tunnel chỉ bị tắt khi danh tính đổi; lúc sinh, tệp có danh tính mới và PID về 0. Cổng và secret để dừng là của tệp; cổng 0 thì lấy cổng dòng lệnh; nơi khác thay cầu nối, secret hay tunnel ngay trước đó ⇒ dùng giá trị mới. Đổi chế độ qua `config.json` ⇒ như cờ. Đang `direct`, cầu nối khoẻ mà tunnel còn chạy ⇒ chỉ tắt tunnel. Thiếu `tunnelId` ở devtunnel mà từng PID còn chạy, kể cả có `--force` ⇒ từ chối, có chữ `stop`, số cổng, hai PID, không có địa chỉ tunnel; 0 lời gọi, không tạo tunnel. Cầu nối sống lại lúc `create`, hoặc lúc tắt tunnel, với từng loại đổi và với cổng cũ bằng 0 ⇒ từ chối ở đúng lần ghi ấy, byte không đổi. Tiến trình không chết, từng vai, kể cả khi danh tính không đổi ⇒ lỗi nêu PID, byte không đổi, không sinh; chết muộn trong 5 giây ⇒ thành công. `mcpPid` bằng PID của chính lệnh ⇒ không tính là còn chạy. Câu từ chối nêu cách chạy tách rời và nói `--force` ngắt lệnh của mọi phiên | Luật từ chối: bỏ từng vế; bỏ vế "sắp phải tạo tunnel"; coi đi từ cổng 0 là không đổi; coi PID của chính mình là còn chạy; chỉ xét cầu nối; chỉ xét tunnel; không xét trước khi tạo tunnel, và ở từng lần ghi; thông báo sai cổng, thiếu từng PID. Việc dừng: ghi trước khi dừng; xoá `mcpPid` trước khi dừng; tắt tunnel trước cầu nối, hai cách; bỏ qua lời từ chối; không dừng; luôn ngắt; bỏ `--force`; dùng cổng mới; dùng cổng 0; dùng secret, PID cầu nối, PID tunnel đọc đầu lệnh; không tắt tunnel khi đổi danh tính, khi ở `direct`; luôn tắt tunnel; không xoá `tunnelPid`; không chờ; hết hạn chờ vẫn ghi; chờ quá ngắn; chỉ chờ từng vai. Câu từ chối thiếu từng ý |
| G7 · 4 | Bảng §6.2 | Theo §6.2, tổng 71 |
| G8 · 2,4 | Không gì còn chạy. Bảng mười một phép chuyển: không đổi; `tunnelId` cũ sang mới; trống sang có sẵn; trống sang vừa tạo; cổng đổi; cổng từ 0; devtunnel sang `direct`; `direct` sang devtunnel; ở `direct` đổi cả `tunnelId` và cổng; từ devtunnel, rồi từ `direct`, với `--public-url` khác `url` cũ (⇒ `url` là giá trị mới, `allowedHosts` có tên máy chủ ấy). Mỗi phép chạy hai lần, lần sau có nơi khác xoay token cũ **khi lệnh đang bận**: lúc `create` ở hàng vừa tạo tunnel, lúc bảo đảm cổng ở các hàng devtunnel khác, lúc hỏi `/health` ở các hàng `direct`. Lúc sinh cầu nối, so **toàn bộ** tệp với bảng ở §2.4; đếm số lần xin và đẩy token. Sáu hàng còn lại của bảng ấy, trừ hàng `refresh-token` chạy lại `start` (G7): sau mỗi lệnh hay mỗi vòng, cũng so toàn bộ tệp; `start` khi chưa có tệp ⇒ `localSecret` mới, đủ dài. Xin token lỗi ⇒ byte không đổi. Cầu nối không sẵn sàng ⇒ lỗi, không hỏi địa chỉ, không đồng bộ, không đẩy. Không truyền `alias`, `tunnelId` ⇒ giữ; `--allowed-host` ⇒ thêm vào danh sách. Dùng lại cầu nối chỉ khi khoẻ, là bản Rust, đúng chế độ, và danh tính không đổi trong lệnh; năm hàng, tunnel không bị tắt | Token: không xoá; không xoá khi `tunnelId` cũ trống; xoá khi chỉ đổi cổng; xoá khi chỉ đổi chế độ; `tunnelId` vừa tạo không qua `prepare_state`; so với token đọc lúc đầu trước `prepare_state`; lấy vế đĩa trước `prepare_state`; giữ token của tunnel cũ. `url`: không xoá khi đổi `tunnelId`, cổng, chế độ, khi cổng cũ là 0, khi `tunnelId` cũ trống, khi sang `direct`; xoá ở `direct`; xoá **sau** khi đặt `--public-url`; `--public-url` không thay `url` cũ; `--public-url` không vào `allowedHosts`. `tunnelPid`: vừa tạo tunnel mà không tính là đổi. Xoá nhầm trường khác: `stop`, `supervise` (từng trường `connectToken`, `url`), luồng tunnel, lúc ghi token, lúc ghi `url`. Còn lại: ghi trước lời gọi mạng; không sẵn sàng mà vẫn chạy tiếp; đè `localSecret`; xoá từng trường khi không truyền; thay danh sách thay vì thêm; bỏ từng điều kiện dùng lại |
| G9 · 4 | `config.json` và đĩa ghi hai chế độ ngược nhau, thử cả hai chiều. `refresh-token` khi cầu nối chết và tunnel sống ⇒ sinh lại, giữ chế độ và cổng trên đĩa dù dòng lệnh truyền cổng khác, tunnel còn nguyên; `refresh-token` có `--force` khi cầu nối không khoẻ và còn phiên mở ⇒ lỗi, byte không đổi, cả hai tiến trình còn sống; `supervise` ⇒ giữ chế độ trên đĩa; `start` có cờ ⇒ đổi được. Chưa có tệp ⇒ `start` theo `config.json` | `refresh-token` hoặc `supervise` theo `config.json`; `refresh-token` dùng cổng của dòng lệnh; `refresh-token` chuyển tiếp `--force`, và tự thêm `--force`; `start` bỏ `config.json`; `start` ở `direct` không tạo được tệp |
| G10 · 4 | `supervise` giữ cổng trước khi ghi `mcpPid`, đúng số cổng được yêu cầu, và trả về chính listener ấy, chưa bị đóng. `mcpPid` đổi trong lúc chờ cổng, danh tính giữ nguyên ⇒ vẫn ghi PID của chính nó. Cổng bị chiếm, thiếu `devtunnel`, hoặc thiếu Desktop Commander ⇒ lỗi, `mcpPid` không đổi. Cổng bị chiếm mà chưa có tệp ⇒ không tạo tệp. Bản giữ cổng thật chỉ nghe trên `127.0.0.1`. Hai hạn chờ thật là 5 giây và 65 giây | Chỉ ghi khi `mcpPid` còn là giá trị đọc lúc đầu; hạn giữ cổng 50 giây; hạn sẵn sàng 6 giây; ghi trước khi giữ cổng; thả cổng sau khi ghi; giữ nhầm số cổng; nghe trên mọi địa chỉ; tìm Desktop Commander sau khi ghi; tìm `devtunnel` sau khi ghi |
| G11 · 1,4 | `stop`: hàm dừng cầu nối giả ghi `tunnelPid` mới ⇒ thứ tự là cầu nối rồi đúng tunnel mới, cả hai về 0. **Còn phiên mở** ⇒ lỗi có chữ `--force`, byte không đổi, cả hai tiến trình còn sống, không lời gọi nào sau lần hỏi; thêm `--force` ⇒ dừng được cả hai. Cổng và secret để dừng là của tệp; cổng 0 thì lấy cổng dòng lệnh. Hàm dừng, hàm tắt giả ghi PID khác vào chính vai ấy ⇒ PID khác được giữ, cả hai vai, ở `stop` và ở `start`. Danh tính đổi trong lúc `stop` chạy ⇒ vẫn dừng được cả hai. `start` thay cầu nối ⇒ `mcpPid` về 0 | Dùng `tunnelPid` đọc đầu lệnh; tắt tunnel, hoặc xoá `mcpPid`, trước khi hỏi cầu nối; bỏ qua lời từ chối; luôn ngắt; bỏ `--force`; cổng dòng lệnh thắng đĩa; dùng cổng 0; không đưa secret; đặt 0 vô điều kiện, từng vai, ở `stop` và ở `start`; không xoá, từng nơi; `stop` so danh tính |
| G12 · 1 | `tunnelPid` đổi trong lúc mở ⇒ con vừa mở bị tắt, PID kia giữ. `tunnelPid` còn chạy ⇒ không mở, và 0 lần lấy khoá | Bỏ so `tunnelPid`; không tắt con; mở khi đang có; đọc có khoá |
| G13 · 1,2 | Luồng tunnel: lúc hỏi địa chỉ, `tunnelPid` đã có trên đĩa; cuối vòng có PID, `url`, và token do nơi khác vừa lưu. Cả `start` lẫn luồng tunnel: trong lúc hỏi địa chỉ, nơi khác ghi `url` ⇒ giữ `url` ấy; nơi khác ghi trường khác ⇒ còn nguyên, và `url` được ghi. `start` trả về đúng bản trên đĩa | Hỏi địa chỉ trước khi ghi PID; đè `url`, từng nơi; ghi bản cũ, từng nơi; `start` trả về bản trước khi có `url` |
| G14 · 1 | Khoá bị giữ lúc mở tunnel, nhả sau lần ghi đầu lỗi ⇒ đúng một cảnh báo, PID vẫn được ghi | Bỏ thử lại |
| G15 · 2 | Chạy qua cả ba nơi xin token, với token mới hạn ngắn hơn và token không đọc được hạn. `refresh-token` chạy với `--force-refresh` trên token **còn hạn hơn 12 giờ**; hai nơi kia với token sắp hết hạn. Đĩa không đổi ⇒ xin, ghi, đồng bộ đúng token ấy, đẩy một lần, kể cả khi `start` dùng lại cầu nối. Nơi khác vừa lưu token ⇒ giữ token kia, không đẩy, `Refreshed` sai; `start` và `refresh-token` đồng bộ token kia. Ghi lỗi ⇒ không đồng bộ, không đẩy, lệnh lỗi; luồng token báo một cảnh báo. Token còn hạn, không ép ⇒ không xin, không đẩy, luồng token 0 lần lấy khoá; `start` và `refresh-token` vẫn đồng bộ một lần | Bỏ `--force-refresh`; ở hàm chung: bỏ phép so, so hạn, không bao giờ ghi; bỏ phép so ở từng nơi trong ba nơi; đẩy vô điều kiện, từng nơi; `Refreshed` luôn đúng; chỉ đồng bộ khi có token mới, từng lệnh; đẩy khi ghi lỗi; luồng token không đồng bộ; luồng token im khi ghi lỗi; xin token dù còn hạn; luồng token đọc có khoá |
| G16 · 3 | Windows thật, hàm đặt quyền thật: tạo tệp rồi ghi lần hai ⇒ sau mỗi lần `icacls /save` ra một tệp riêng cho đúng ba mục toàn quyền, có SYSTEM và Administrators, không thừa kế. Một tay cầm khác mở tệp không cho xoá: giữ suốt ⇒ lần ghi lỗi, tệp cũ nguyên, không còn tệp tạm; nhả sau khoảng 150 ms ⇒ lần ghi thành công | Bỏ đặt quyền; bỏ thử lại `rename` |
| G17 · 2 | Đồng bộ với `direct`, `url` trống, token trống ⇒ bỏ qua. Token do nơi khác ghi trong lúc `refresh-token` hỏi `/health` ⇒ đồng bộ token ấy. `url` do nơi khác ghi lúc sinh cầu nối ⇒ đồng bộ dùng `url` ấy | Bỏ từng điều kiện bỏ qua; đồng bộ từ bản đọc đầu lệnh, từng lệnh |
| G18 · 1,3,4 | Quét tĩnh theo bảng §6.5 | Thêm một lời gọi `fs::write(`; dùng `read_host_state` ở lệnh ghi; gọi `icacls` không có hạn chờ; xoá một lời gọi so danh tính; thêm một lời gọi `stop_tracked` ngoài hai chỗ cho phép |
| G19 · 5 | `references/devtunnel.md` nêu: đổi tunnel, cổng hoặc chế độ thì `start` dừng êm host cũ trước, bị từ chối thì mọi thứ còn nguyên; `refresh-token` không tự thêm `--force`; điều khiển từ xa thì chạy một lệnh `start` tách rời, kèm mẫu cho hai nền, và `--force` ngắt lệnh của mọi phiên; đổi tunnel hoặc cổng thì phải ghép đôi lại; gặp lỗi "nơi khác vừa đổi" thì chạy lại lệnh; thiếu `tunnelId` mà host còn chạy thì `stop` trước; tệp hỏng thì lệnh dừng, khôi phục từ bản lưu, hoặc tắt tiến trình cũ, xoá tệp và ghép đôi lại; lỗi "leftover lock guard" thì xoá đúng tệp được nêu; `refresh-token` không theo `config.json`; không chạy song song với `DKMT_FORCE_PS_HOST=1`. Reviewer đọc từng câu đối chiếu mã. `test_dkmt.py --only docs:` đạt; bộ ấy cấm vài chuỗi trong tài liệu, trong đó có tên tệp chạy của host | Xoá từng câu |
| G20 · 1–4 | 34 ca có sẵn của crate và mọi ca mới đạt trên Linux **và** Windows; `test_dkmt.py` đạt trọn, không sửa tệp ấy; `build-release.sh --check` khớp; không cảnh báo mới. Đo bằng `dkmt-bin.yml` xanh trên đúng SHA, cộng một lượt trên DESKTOP | Không áp dụng: lần chạy trọn bộ |

G1–G15 và G17 chạy trên cả hai nền, trừ nhánh ghi rõ Linux ở G3 và G5. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Hai đột biến của G16 chạy trên Windows.

### 6.5. Quét tĩnh của G18

Lệnh, chỉ xét phần mã trước ca: `sed '/^mod tests {/,$d' <supervisor> | rg -n '<mẫu>'`. Cột nền đo trên `14bbded`, cột sau đo trên bản thử, cùng lúc 11:31Z 24-12-2026. Đơn vị là dòng khớp.

| Mẫu | Nền | Sau | Dòng được phép |
|---|---|---|---|
| `save_host_state` | 9 | 0 | không có |
| `atomic_write_private\(` | 2 | 1 | đồng bộ cấu hình máy khách |
| `read_host_state\(` | 8 | 2 | định nghĩa; `cmd_export_client_entry`. Lệnh `status` gọi hàm này từ `main.rs`, không đổi |
| `\bwrite_state\(` | 0 | 2 | định nghĩa; lời gọi trong `update_host_state` |
| `fs::rename\(` | 0 | 1 | trong `write_state`, cùng chỗ với lần kiểm khoá |
| `locks_intact\(` | 0 | 1 | ngay trước `rename` ấy |
| `fs::write\(` | 1 | 0 | không có |
| `\.output\(\)` | 1 | 0 | không có |
| `\.status\(\)` | 1 | 0 | không có |
| `run_with_timeout\(` | 4 | 5 | `devtunnel`; `whoami`; `icacls`; tắt tiến trình; đẩy đám mây |
| `\bstop_tracked\(` | 4 | 3 | định nghĩa; bản thật của "tắt tunnel"; nhánh `--force` của `stop_bridge` |
| `\bstop_bridge\(` | 3 | 5 | định nghĩa; khai báo và lời gọi trong bản thật; `start`; `stop` |
| `\.check\(` | 0 | 12 | mỗi nơi ở bảng §2.3 một dòng |

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương là `\bwrite_state\(`, `fs::rename\(` và `run_with_timeout\(`; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

### 6.6. Cách chạy

- **CI:** `dkmt-bin.yml` chạy `build-release.sh --check` trên Ubuntu; `cargo +1.83.0 test --locked` cho hai crate và `test_dkmt.py` trên Ubuntu và Windows. Runner Windows không có `devtunnel` và không có host nào; ca mới không cần cả hai (§6.1). CI không chạy đột biến.
- **Dựng `bin/`:** `scripts/build-release.sh`, cần docker và mạng. Máy đi qua proxy thì truyền qua `DKMT_DOCKER_ARGS`.
- **Windows thật:** dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy; lưu toàn bộ đầu ra.

## 7. nang_tran

Vượt cả hai trần của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: **số tệp**: bốn trong tám tệp là `bin/`, do máy sinh, và CI bắt phải đổi cùng nguồn. **Số dòng**: bản thử thêm 1984 dòng, cộng 5 dòng băm; chừa khoảng 110 dòng cho phần sửa khi chạy thật và lúc review mã. Khoảng 64% là ca kiểm thử. r2 xin 3 tệp, 1820 dòng. Phần tăng so với bản thử r2 là khoảng 60 dòng mã và 210 dòng ca, đều cho việc dừng có thể bị từ chối và cho hai P3. Khó tách: các nơi ghi cùng một tệp, và khi một nơi còn ghi kiểu cũ thì nơi ấy vẫn đè mất dữ liệu của những nơi đã sửa.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 8 tệp, 2100 dòng thêm. Tệp nhị phân không có số dòng.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4, tính cả §10. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.
- r3 là revision đầy đủ cuối cùng được review theo `ADR-0069` Q2. Sau nó chỉ còn thu hẹp hoặc tách.

## 9. pham_vi_e

Chạm E4: kết quả của packet sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

Từ packet `dkmt-hostd-ghi-trang-thai` (#1871), đếm theo `ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/`. Theo `ADR-0069` Q3 mục 2, mỗi lớp dưới đây được tính là đã xuất hiện **đúng hai lần** trong packet này.

| `class_slug` | Số lượt ở packet cũ | Tính ở đây | Số lượt ở packet này |
|---|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | 3 | 2 | 1 (r1, lượt 1) |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | 3 | 2 | 1 (r1, lượt 1) |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | 2 | 2 | 0 |
| `tuan-thu-trinh-bay-dac-ta` | 2 | 2 | 0 |

Lượt 2 (r2) có F03 và F04 thuộc hai lớp đầu, nhưng kết luận là `approve` nên không tính là một lần xuất hiện (`ADR-0069` Q4 mục 1).

Vì thế mỗi lần một lớp ấy xuất hiện lại đều cần mục sổ `xet_lai_cach_lam` mới, và lần thứ ba ở packet này là dừng cứng.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Trên ASUS chưa chạy gì. Kết quả trên DESKTOP: xem §1.
- **G2 đỏ một lần trên DESKTOP, chưa rõ nguyên nhân** (§1). Hai khả năng, đều chưa chứng minh: ca cũ dùng lại một tên vừa xoá mà không thử lại; hoặc tệp khoá còn lại vì chương trình khác đang mở nó đúng lúc nhả khoá, trong khi ca cũ chỉ chờ 100 mili giây. Hai tệp chạy riêng `ep-g2-r1.exe` và `ep-g2-r2.exe`, dựng từ ca cũ và ca mới, ép cả hai tình huống. Trên DESKTOP (08:11Z tới 08:13Z), **cả hai bản đều không đỏ**: mỗi bản 0/50 khi không ai mở tệp khoá, 0/50 khi có chương trình mở mà cho phép xoá, 0/4 khi mở mà không cho phép xoá, 0/50 khi máy bận. Nên hai khả năng ấy chưa được xác nhận, và nguyên nhân vẫn mở. Đo kèm: tạo lại tên vừa xoá chỉ lỗi khi tệp bị xoá theo kiểu cũ của Windows (30/30 lần từ chối quyền), không lỗi khi xoá bằng `remove_file` (0/30); ở cả hai trường hợp `FileLock` đều lấy được khoá, lâu nhất 64 ms.
- **Tệp khoá còn lại sau khi nhả.** Suy từ đọc mã osutil ở `14bbded`, chưa thấy trên máy thật. Lỗi xoá tệp vẫn bị bỏ qua, và nay có hai tệp:
  - `.lock` còn lại ⇒ lệnh kế tiếp chờ tới khi nó quá 15 giây rồi chạy bình thường, vì hạn chờ là 20 giây. Chậm, không mất dữ liệu;
  - `.lock.gd` còn lại (chương trình khác đang mở nó, hoặc tiến trình thoát đúng lúc nhả khoá) ⇒ lệnh kế tiếp vẫn chạy nhưng không nhả được khoá, và **mọi lệnh ghi sau đó lỗi** cho tới khi có người xoá tệp ấy. Lỗi nêu tên tệp. Cách hoạt động này đến từ #1873; packet này chỉ làm thông báo lộ ra và giảm số lần lấy khoá. Có nên cho nó tự lành hay không là câu hỏi cho #1873, không sửa ở đây (§4).
- Thời gian `whoami` và `icacls` trên DESKTOP là 29 ms và 26 ms (02:56Z 24-12-2026). ASUS chưa đo; máy này hay chậm. Quá 5 giây thì lệnh ghi trả lỗi.
- **Điều khiển từ xa trên Windows chưa thử.** §1 mới thử trên Linux. Trên Windows, suy từ mã #1873 rằng tiến trình mở qua Desktop Commander không bị giết khi cầu nối thoát; chưa ai chạy `Start-Process` theo §2.9 trên máy thật.
- Runner Windows của GitHub chưa chạy ca mới nào, kể cả G16.
- `cargo test` không bật tối ưu; tốc độ trên runner chậm chưa đo.
- Ca `hostd:tunnel_survives_a_refused_switch` từng đỏ trên CI của #1883 ở `14bbded`, vì chính ca ấy: nó chép `sleep` thành `devtunnel`, mà vài bản Ubuntu gộp `sleep` vào một chương trình chỉ chạy theo tên gốc. `3732199` đã sửa ca, không sửa mã. Chưa đọc kết quả CI của commit ấy.

## 12. Phải đo lại sau khi #1883 merge

Chạy theo thứ tự; mục nào lệch thì sửa đặc tả rồi băm lại.

1. `git diff 14bbded..<master> -- .agents/skills/dieu-khien-may-tinh .github/workflows/dkmt-bin.yml`. Chỉ khác ba dòng của `3732199` thì mọi con số giữ nguyên, chỉ còn mục 7, 8, 9.
2. Hiện trạng ở §1, và chữ ký, câu trả lời, hạn chờ của `stop_bridge`, `/shutdown`, `FileLock`, `locks_intact`.
3. Nền: số ca có sẵn của hai crate (34, 29), số ca của `test_dkmt.py` (1680). Con số 34 nằm ở G20.
4. Áp bản thử lên master: số dòng ở §3, §7; các ca; 241 đột biến.
5. Bảng quét tĩnh §6.5, cả hai cột.
6. `bin/`: dựng lại, `--check`; băm tệp test Windows ở §1 và băm trong `bin/SHA256SUMS`.
7. CI trên đúng commit merge: `dkmt-bin.yml` xanh cả hai nền trước khi có bản vá này.
8. Windows thật (DESKTOP): bộ ca ba lần liền, hai đột biến của G16, và một lần thử §2.9.
9. Lớp review theo classifier với `write_set` mới; bỏ khối NHÁP ở đầu tệp; đối chiếu lại #1875 r3 với bản này.

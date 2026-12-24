tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai-2 r2 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

- `packet_id`: `dkmt-hostd-ghi-trang-thai-2`
- `packet_issue`: 1874
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 05:28Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **http_server** = `http_server.rs` cùng thư mục. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối. **Danh tính** = đã có tệp hay chưa, chế độ, `tunnelId`, cổng.

## 0. Khác bản cũ ở đâu

Packet này kế nhiệm `dkmt-hostd-ghi-trang-thai` (Issue #1871), đã dừng theo `ADR-0069` sau lượt review 3. Đặc tả này tự đứng được; không cần mở bản cũ.

| Finding lượt cuối | Bất biến mới | Cách đóng |
|---|---|---|
| F01, `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối | §2.3: một danh tính, một hàm so, so trọn vẹn ở mười hai nơi. Lệch là lỗi, không nhận giá trị của nơi khác nữa. `supervise` không được đổi danh tính. `stop` khi chưa có tệp: giữ hành vi hiện nay (§2.7) |
| F06, `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc, ở mỗi nơi áp dụng, có một ca và một đột biến | §6.2, §6.3: hai bảng "quy tắc × nơi áp dụng"; §6.4: bảng ca |

**r2 khác r1** vì lượt review 1 thấy hai lớp ấy (F01 và F02, đều P2). Người soạn đã chạy từng kịch bản và đột biến reviewer nêu trên bản thử r1 (06:51Z 24-12-2026), để tách lỗi mã khỏi chỗ viết thiếu:

| Ý của reviewer | Trên bản thử r1 | Đổi ở r2 |
|---|---|---|
| `start` đổi `tunnelId` trong lúc nơi khác xoay token cũ | mã đúng, đặc tả viết thiếu; đột biến sống | §2.6: một luật token, nói rõ so lúc nào. G8 có ca |
| `refresh-token` báo lệch giả sau `start` do chính nó gọi | mã đúng, đặc tả viết thiếu; đột biến sống | §2.3: mốc là danh tính `start` trả về. G7 có ca |
| `refresh-token --transport-mode` khác đĩa | lỗi mã thật | §2.4: báo lỗi, như `supervise` |
| `{}` xuất hiện giữa lúc `supervise` khởi động | lỗi mã thật: tệp của nơi khác bị đổi sang `direct` | §2.3: "đã có tệp" là một phần của danh tính |
| Bỏ `--force-refresh` mà không ca nào đỏ | bản thử đã bắt được; bảng ca thiếu câu và thiếu đột biến | G15 ghi rõ |

Rà lại cả lớp còn thấy ba lỗi mã cùng gốc, reviewer chưa nêu: giữ token cũ khi `tunnelId` trên đĩa trống mà nay có giá trị; giữ `url` cũ khi `tunnelId` trống hoặc cổng bằng 0; `start` tạo tunnel mới trong khi tunnel cũ còn chạy mà tệp thiếu `tunnelId`. r2 đóng cả lớp bằng cách **bớt** quy tắc:

- bỏ ngoại lệ "`tunnelId` trống hoặc cổng 0 thì không tính là đổi"; §2.4 nay dùng đúng phép so ở §2.3;
- bỏ luật riêng cho `supervise` ở bước 5 và cho `start` lúc ghi tunnel vừa tạo;
- ba nơi xin token dùng chung một hàm.

§2.4 có thêm bảng "trường × phép chuyển". §6.3 nêu lý do cho từng ô "—". Đặc tả #1875 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md`) xây trên bản này.

Nền đo là master `d6177c9`; nhánh đặc tả đã gộp master ấy (HEAD `7610975`), và crate `dkmt-hostd` ở hai chỗ giống hệt nhau.

## 1. nguon_cap_viec

Issue #1874. Gốc là câu trả lời của chủ kho ngày 24-12-2026 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`, tách việc ghi tệp trạng thái khỏi #1867. Đặc tả không phải lease.

### Hiện trạng (đọc mã master `d6177c9`, 24-12-2026)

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

Người ghi khác duy nhất trong skill là `scripts/devtunnel-host.ps1`, khi không có `dkmt-hostd.exe` hoặc khi đặt `DKMT_FORCE_PS_HOST=1`. Các tệp Rust khác và `dkmt-cloud-creds.py` chỉ đọc. `supervise` chỉ do `start` sinh ra.

### Bản thử (24-12-2026, UTC)

Người soạn đã viết thử toàn bộ §2 và §6 trên bản sao của `d6177c9`, ngoài kho:

- Linux: 35/35 ca đạt, 10 lần liền, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (07:51Z). Chạy thêm 60 lượt với 16 luồng: đạt hết.
- 194 đột biến chạy được trên Linux đều làm đúng ca đích đỏ, ở đúng phép so (07:47Z). Chạy lại trên bản thử của #1875: 177 cái vẫn bị bắt (07:50Z). 17 cái còn lại nhắm vào dòng mà #1875 thay: 16 cái có đột biến tương ứng ở đó, một cái không còn đổi kết quả; §1 của đặc tả #1875 nói rõ.
- Bản phát hành dựng được cho cả hai nền, không cảnh báo mới (07:51Z).
- **Windows thật (DESKTOP): đạt (08:09Z tới 08:13Z).** 36/36 ca, gồm G16, 3 lần liền; hai đột biến riêng của Windows đều làm G16 đỏ; cầu nối đang phục vụ giữ nguyên PID. SHA-256 tệp test, sau khi bỏ ký hiệu gỡ lỗi: `6001d1deba9b2fa172eb1f6ec19f025c7932b4736356d6ca4f528c21f93ead3a`.
- Bản thử r1 đã đạt 35/35 trên DESKTOP, 3 lần liền (05:55Z). Sau đó, khi chạy bộ ca trên một đột biến của #1875 không đụng tới khoá, G2 đỏ kèm một lần. Chạy lại bản đúng: riêng G2 đỏ 0/47, cả bộ đỏ 0/16. Dòng lỗi không giữ được, nên **chưa biết nguyên nhân**. r2 đã bỏ các chỗ trong ca có thể đỏ vì lý do ngoài mã (§6.1); phần còn lại ở §11.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó là căn cứ cho số dòng ở §3 và các bảng ở §6.

## 2. Hợp đồng hành vi

### 2.1. Một đường ghi

Mọi thay đổi tệp trạng thái trong Rust đi qua một hàm `update_host_state`: giữ khoá → đọc lại từ đĩa → sửa → ghi → nhả khoá → trả về bản đang có trên đĩa.

- Khoá là `FileLock` của `osutil.rs`, chờ tối đa **20 giây**. `FileLock` coi khoá cũ hơn 15 giây là bỏ quên; chờ lâu hơn mức ấy thì lệnh chạy ngay sau khi tiến trình giữ khoá chết vẫn tự qua được. Quá hạn là lỗi, không ghi.
- Phần sửa trả lỗi, hoặc báo không có gì để sửa, thì không ghi. Phần sửa không gọi mạng, không chạy chương trình, không chờ. Nó được xem một PID còn chạy hay không.
- **Ai được tạo tệp:** `start`, và `supervise` ở chế độ `direct`. Nơi khác mà gọi `update_host_state` khi chưa có tệp thì nhận lỗi "chưa có tệp". Không nơi nào trong số ấy để lại thư mục hay tệp khoá.
- **Cách ghi, như nhau cho tệp mới và tệp cũ:** tạo tệp tạm rỗng cùng thư mục (Linux: quyền 0600) → đặt quyền trên tệp tạm → ghi nội dung và `sync_all` → `fs::rename` đè lên tệp thật. Tệp thật là liên kết thì đè lên tệp mà nó trỏ tới. Windows: `rename` lỗi thì thử lại, tổng cộng 15 lần, cách nhau 30 ms. Có lỗi thì xoá tệp tạm, tệp thật giữ nguyên.
- Vì quyền luôn đi theo tệp tạm, mỗi lần ghi cũng chữa luôn tệp có quyền sai. Không còn bước đặt quyền nào khác cho tệp trạng thái.
- Windows: `whoami` chạy **trước** khi lấy khoá, một lần mỗi tiến trình. `icacls` chạy trong khoá, một lần mỗi lần ghi. Cả hai đi qua `run_with_timeout` với hạn 5 giây. Hàm ấy có thể tốn thêm tối đa 4 giây để dọn, nên khoá bị giữ lâu nhất khoảng 9,5 giây, dưới mức 15 giây.

### 2.2. Ba kết quả đọc

Lệnh nào có thể ghi thì đọc dưới khoá, và phân biệt:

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
| 2 | `start` | trong khoá, trước lần ghi chính |
| 3 | `start` | đọc lại tệp, ngay trước khi tắt cầu nối cũ |
| 4 | `start` | trong khoá, lúc xoá `mcpPid`, tức ngay trước khi sinh tiến trình nền |
| 5 | `start` | khi cầu nối đã sẵn sàng, trước khi hỏi địa chỉ và đồng bộ |
| 6 | `start` và luồng tunnel | trong khoá, mỗi lần ghi `url` |
| 7 | `refresh-token` và luồng token | trong khoá, lúc ghi token |
| 8 | `refresh-token` không cần token mới | đọc lại tệp, trước khi đồng bộ |
| 9 | `refresh-token` phải chạy lại `start` | `start` nhận danh tính mà `refresh-token` đã đọc, kể cả "chưa có tệp", và so ngay sau lần đọc đầu |
| 10 | `supervise` | trong khoá, trước khi ghi `mcpPid` |
| 11 | hai luồng nền | đầu mỗi vòng, trước khi mở tunnel hay xin token |
| 12 | luồng tunnel | trong khoá, lúc ghi `tunnelPid`. Lệch thì tắt đúng tiến trình con vừa mở |

Giữa một lần so và việc ngay sau nó vẫn có khe rất ngắn. Khe ấy vô hại:

- Giữa nơi 3 và lúc tắt: `start` chỉ tắt PID có trong lần ghi của chính nó. PID ấy còn sống thì lệnh khác bị §2.4 từ chối, nên không đổi được danh tính.
- Giữa nơi 4 và lúc sinh: `supervise` tự đọc tệp, và từ chối khi cổng được truyền khác cổng trên đĩa (§2.8).

### 2.4. Bước chuẩn bị và luật từ chối

`start` và `supervise` dùng chung một hàm `prepare_state`, luôn tính trên bản vừa đọc từ đĩa. Hàm gộp cờ dòng lệnh như hiện nay: cờ không truyền thì giữ giá trị trên đĩa, `--allowed-host` thì thêm vào danh sách. Cộng các luật sau.

**Từ chối.** Trả lỗi và không đổi gì, khi:

- cầu nối hoặc tunnel còn chạy, **và** danh tính sẽ khác trên đĩa; hoặc
- cầu nối hoặc tunnel còn chạy, **và** chế độ đích là devtunnel mà vẫn chưa có `tunnelId`, tức sắp phải tạo tunnel mới; hoặc
- chế độ đích là `direct` mà tunnel còn chạy.

*Còn chạy* nghĩa là PID trên đĩa khác 0, không phải chính tiến trình này, và `is_ours` như hiện nay trả đúng. Đi từ `tunnelId` trống hoặc cổng 0 sang một giá trị cũng là đổi: tệp không cho biết tiến trình đang chạy dùng giá trị nào. Thông báo nêu cổng, hai PID và cách làm: chạy `stop` rồi `start`; nếu đang điều khiển từ xa thì đặt hai lệnh trong **một** script, vì `stop` cắt chính kênh ấy.

**Trường nào giữ, xoá.** Khi danh tính được phép đổi, chỉ có hai luật xoá:

- `tunnelId` đổi, ở chế độ nào cũng vậy ⇒ xoá `connectToken`. Token đi theo tunnel đã cấp nó;
- danh tính đổi ở bất cứ phần nào, trừ khi trước và sau đều là `direct` ⇒ xoá `url`. Ở `direct`, `url` là địa chỉ người dùng tự đặt. Xoá xong mới đặt `--public-url` nếu có.

Bảng đủ các phép chuyển. "Token mới" là token vừa xin, ghi theo §2.6. Đổi nhiều phần cùng lúc thì áp mọi hàng khớp, và xoá thắng giữ. Ở các hàng của `start` mà chế độ đích là `direct`, có `--public-url` thì `url` là giá trị ấy; ở devtunnel cờ này là lỗi, như hiện nay. Hai cột PID là giá trị ngay trước khi sinh tiến trình nền, vì sau đó tiến trình nền tự ghi PID.

| Phép chuyển | `connectToken` | `url` | `localSecret` | `mcpPid` | `tunnelPid` |
|---|---|---|---|---|---|
| `start`, danh tính không đổi | giữ, hoặc token mới | giữ; trống thì hỏi | giữ; trống thì sinh | giữ nếu dùng lại cầu nối, không thì về 0 | giữ |
| `start`, `tunnelId` đổi ở devtunnel, kể cả từ trống | luôn là token mới | xoá rồi hỏi | như trên | về 0 | giữ |
| `start`, `tunnelId` đổi ở `direct` | xoá, không xin | giữ | như trên | về 0 | giữ |
| `start`, cổng đổi ở devtunnel, kể cả từ 0 | giữ, hoặc token mới | xoá rồi hỏi | như trên | về 0 | giữ |
| `start`, cổng đổi ở `direct` | giữ | giữ | như trên | về 0 | giữ |
| `start`, chế độ đổi, chiều nào cũng vậy | sang `direct` thì giữ; sang devtunnel thì giữ, hoặc token mới | xoá; devtunnel thì hỏi | như trên | về 0 | giữ |
| `start`, chưa có tệp | devtunnel: token mới | devtunnel: hỏi | sinh | 0 | 0 |
| `refresh-token` khi host khoẻ | giữ, hoặc token mới | giữ | giữ | giữ | giữ |
| `refresh-token` khi phải chạy lại `start` | theo hàng của `start` | như trái | như trái | như trái | như trái |
| `stop` | giữ | giữ | giữ | về 0 | về 0 |
| `supervise` lúc khởi động | giữ | giữ | giữ; trống thì sinh | PID của chính nó | giữ |
| Luồng tunnel | giữ | trống thì hỏi | giữ | giữ | PID con vừa mở |
| Luồng token | giữ, hoặc token mới | giữ | giữ | giữ | giữ |

Hai cột PID chỉ đổi khi trên đĩa vẫn là PID mà lệnh đã thấy. `tunnelPid` ở các hàng đổi danh tính là PID đã chết, vì còn sống thì đã bị từ chối; luồng tunnel sẽ thay nó. Hàng nào gặp danh tính lệch theo §2.3 thì không trường nào được ghi.

**Chế độ.** `start` chọn như hiện nay: cờ, rồi đĩa, rồi `config.json`. Khi đã có tệp trạng thái, `refresh-token` và `supervise` luôn dùng chế độ trên đĩa, không theo `config.json`; được truyền `--transport-mode` khác chế độ ấy thì lỗi, nói rõ chỉ `start` được đổi. `refresh-token` báo lỗi này ngay sau khi đọc tệp, trước cả `/health`. `refresh-token` gọi lại `start` thì truyền rõ chế độ và cổng đang có.

Luật ấy không chạm đường chạy thường (đọc mã `d6177c9`): `main.rs` để cờ trống khi người dùng không truyền; `devtunnel-host.ps1` chỉ truyền khi có `-TransportMode`; lịch 6 giờ không truyền. Lịch ấy **có** truyền cổng, nên `refresh-token` chỉ dùng cổng dòng lệnh khi cổng trên đĩa bằng 0, như hiện nay, và không coi cổng khác là lỗi. Chưa có tệp thì `refresh-token` chọn như `start`.

### 2.5. `start`

1. Đọc tệp, chốt danh tính. Lỗi đọc thì dừng. Có danh tính do `refresh-token` truyền vào thì so.
2. Chạy `prepare_state` trên bản vừa đọc để bắt lỗi sớm. Chưa ghi gì.
3. Chế độ devtunnel: tìm `devtunnel`. Chưa có `tunnelId` thì tạo tunnel; từ đây lệnh chạy tiếp y như người dùng đã truyền `--tunnel-id` ấy. Trong khoá: so danh tính, chạy lại `prepare_state`, ghi. Sau đó bảo đảm cổng, và xin token nếu token hiện có còn không quá 12 giờ như hiện nay.
4. Ghi một lần: trong khoá, so danh tính, chạy lại `prepare_state` trên bản đọc lại, kể cả luật từ chối, và ghi token vừa xin theo §2.6. Vì chỉ ghi ở đây, lỗi mạng ở bước 3 không làm mất cấu hình cũ. Ngoại lệ duy nhất là lần tạo tunnel đầu tiên.
5. Dùng lại cầu nối khi `/health` báo sẵn sàng, đúng cầu nối Rust, đúng chế độ, **và** danh tính lúc đầu lệnh bằng danh tính sau bước 4. Không thì: so danh tính, tắt cầu nối, trong khoá so lại và đặt `mcpPid` về 0 nếu trên đĩa vẫn là PID vừa xử lý, rồi sinh tiến trình nền. `start` không bao giờ tắt tunnel.
6. Chờ cầu nối sẵn sàng, tối đa 65 giây như hiện nay.
7. Đọc lại tệp và so danh tính. Ở devtunnel: `url` trống thì hỏi địa chỉ và ghi theo §2.6; đồng bộ cấu hình máy khách từ bản mới nhất; chỉ đẩy gói lên đám mây khi token do chính lệnh này ghi.

Lệnh in trạng thái đang có trên đĩa ở cuối lệnh.

### 2.6. Ghi kết quả của việc chậm

Token, địa chỉ tunnel và PID tunnel đều có sau một việc chậm. Mọi lần ghi loại này so danh tính trong khoá theo §2.3, cộng thêm:

| Trường | Điều kiện thêm; không đạt thì giữ giá trị trên đĩa, không phải lỗi |
|---|---|
| `connectToken` | token trên đĩa đúng bằng token thấy trước khi xin. Không so hạn |
| `url` | trên đĩa còn trống, và địa chỉ mới không rỗng |
| `tunnelPid` | `tunnelPid` trên đĩa vẫn đúng bằng giá trị thấy trước khi mở. Không đạt thì tắt con vừa mở |

- **Một luật cho cả ba nơi xin token** (`start`, `refresh-token`, luồng token), trong một hàm chung. Token trên đĩa đã khác nghĩa là nơi khác vừa xoay xong **cho cùng tunnel ấy**, nên giữ token ấy, kể cả khi lệnh này có `--force-refresh`.
- Ở `start`, cả hai vế của phép so đều lấy **sau** `prepare_state`: "token thấy trước khi xin" là token còn lại sau `prepare_state` ở bước 2 (hoặc sau lần ghi tunnel vừa tạo); "token trên đĩa" là token còn lại sau `prepare_state` ở bước 4. Hệ quả: `tunnelId` đổi thì cả hai vế đều trống, nên token vừa xin cho tunnel mới **luôn** được ghi, và token mà nơi khác vừa xoay cho tunnel cũ bị bỏ. Không cần luật riêng.
- Không ghi token thì `Refreshed` là `false` và không đẩy lên đám mây. Ghi lỗi hoặc danh tính lệch thì lệnh lỗi; luồng token thì báo ra stderr và thử lại vòng sau. Không đồng bộ, không đẩy token chưa lưu.
- Đồng bộ sang cấu hình máy khách luôn dùng bản mới nhất trên đĩa, và bỏ qua khi chế độ là `direct`, hoặc `url` trống, hoặc token trống. `refresh-token` vẫn đồng bộ khi không cần xoay token, như hiện nay, từ một lần đọc mới.

### 2.7. `stop`

- **Chưa có tệp:** giữ như hiện nay. Trả thành công cùng JSON trạng thái với cổng của dòng lệnh; không tắt gì, không tạo thư mục, tệp hay tệp khoá.
- Có tệp: tắt cầu nối trước, vì cầu nối có thể mở lại tunnel; đặt `mcpPid` về 0; lấy `tunnelPid` từ bản **vừa đọc lại**; tắt tunnel; đặt `tunnelPid` về 0. Chỉ đặt 0 khi trên đĩa vẫn là PID vừa xử lý.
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

**Hai luồng** không giữ bản trạng thái nào trong bộ nhớ để ghi, chỉ giữ danh tính để so.

**Luồng tunnel**, mỗi vòng:

1. Đọc tệp và so danh tính. Lỗi, chưa có tệp, hoặc lệch thì báo ra stderr, chờ 5 giây, không mở tunnel.
2. `tunnelPid` còn chạy thì nhận lại, không mở thêm, như hiện nay.
3. Mở tunnel rồi ghi `tunnelPid` **ngay**, trước khi hỏi địa chỉ. Lỗi khi ghi thì báo ra stderr và thử lại mỗi giây trong lúc con còn chạy.
4. `url` còn trống thì hỏi địa chỉ và ghi riêng.

**Luồng token**, mỗi 30 phút như hiện nay: đọc tệp và kiểm như bước 1 trước khi xin token; không đạt thì bỏ qua vòng ấy.

Tên trường, kiểu trường và đầu ra các lệnh khi thành công không đổi. "Đã có tệp hay chưa" chỉ nằm trong bộ nhớ, không ghi ra tệp.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
3. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Không thêm thư viện. Dòng thêm theo `git diff --numstat` giữa `d6177c9` và bản thử (07:56Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| supervisor, cả tệp | 1688 (và xoá 269) |
| — trong đó mã | khoảng 630 |
| — trong đó ca chạy trên cả hai nền | khoảng 1005 |
| — trong đó ca chỉ chạy trên Windows (G16) | khoảng 50 |
| http_server | 11 (và xoá 2) |
| Tài liệu, ước lượng | 25 |
| Tổng | khoảng 1725 |

Ba dòng "trong đó" đo riêng từng phần nên cộng lại lệch vài dòng so với cả tệp.

**Thứ tự:** PR #1863 đã merge ở `d6177c9`. Base lấy từ master lúc cấp lease. Packet `dkmt-hostd-danh-tinh-tien-trinh-2` (#1875) làm sau packet này. Issue #1873 dự định sửa `bridge.rs`, không trùng tệp nào ở trên.

## 4. ngoai_pham_vi

- Nhận diện tiến trình chặt hơn `is_ours`, và xử lý khi tắt tiến trình bị lỗi: #1875.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`; tài liệu ghi rõ.
- Hai lệnh `start` cùng danh tính chạy cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Chỉ một tiến trình nền giữ được cổng; tiến trình kia thoát lỗi và không ghi gì.
- Khoá tính theo chuỗi đường dẫn. Hai đường dẫn khác nhau tới cùng một tệp không chung khoá. Các lệnh trong skill luôn dùng một đường dẫn.
- Sửa `FileLock`. Khe khi hai tiến trình cùng thu hồi một khoá bỏ quên có sẵn. `FileLock` bỏ qua lỗi khi xoá tệp khoá lúc nhả: hậu quả ở §11.
- `stop` tắt cầu nối đúng lúc nó giữ khoá thì lệnh có thể phải chờ khoảng 15 giây để khoá thành bỏ quên. Chấp nhận.
- Trường lạ trong tệp vẫn bị bỏ khi ghi, như hiện nay.
- Tự xoá tunnel thừa trên máy chủ Microsoft.
- Cài bản mới lên ASUS và DESKTOP: E4, làm sau, từng máy một.

## 5. muc_tieu

1. Hai nơi ghi xen nhau không làm mất trường của nhau (tệp 1).
2. Token mới không bao giờ bị thay bằng token cũ, token không bao giờ sang tunnel khác, và ở devtunnel lệnh ép xoay luôn có tác dụng: lệnh thành công thì token trên đĩa khác token lúc bắt đầu. Ở `direct` không có token để xoay (tệp 1).
3. Tệp hỏng không làm mất `localSecret` hay `tunnelId`, và chương trình không tự tạo ra tệp hỏng (tệp 1).
4. Lệnh chuẩn bị cho một danh tính không ghi, tắt hay mở gì khi danh tính trên đĩa đã khác (tệp 1, 2).
5. Tài liệu nói đúng hành vi khi tệp hỏng, khi đổi tunnel, cổng hoặc chế độ, và giới hạn của bản PowerShell (tệp 3).

Mỗi mục tiêu có đột biến phá thẳng nó:

| Mục tiêu | Đột biến | Ca |
|---|---|---|
| 1 | bỏ khoá khi ghi; `start` hoặc luồng tunnel ghi bản đọc cũ | G1; G13 |
| 2 | bỏ `--force-refresh` khi token còn hạn hơn 12 giờ; bỏ phép so token; giữ token của tunnel cũ | G15; G15; G8 |
| 3 | coi tệp hỏng như chưa có tệp; làm rỗng tệp thật trước khi ghi | G5; G3 |
| 4 | bỏ phép so danh tính, ở từng nơi | G7 |
| 5 | xoá từng câu tài liệu | G19 |

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor.

### 6.1. Cô lập, bắt buộc

Mọi việc ra ngoài gom vào một chỗ thay được (trait hoặc cấu trúc các hàm), và mọi hàm ở §2 nhận chỗ ấy làm tham số. Danh sách đủ:

- nạp `config.json`; tên máy; tìm và chạy `devtunnel` (`create`, `port`, `show`, `token`); chọn đường mạng (`relay_route`, vì nó đọc `~/.dkmt/config.json` và mở kết nối thật); tìm Desktop Commander;
- mở tunnel, trả về tay cầm có ba việc: lấy PID, hỏi còn chạy, tắt;
- giữ cổng `127.0.0.1:<port>`;
- xem PID còn chạy (`is_ours`); tắt tiến trình; hỏi `/health`; sinh tiến trình nền, trong đó có `env::set_var`;
- đồng bộ cấu hình máy khách; đẩy gói lên đám mây;
- `whoami`; đặt quyền tệp; ghi cảnh báo; ngủ; ba hạn chờ (khoá, cổng, sẵn sàng).

`cmd_start`, `cmd_stop`, `cmd_refresh_token`, `format_status_output` và `run_supervise_daemon` thật chỉ truyền bản thật rồi gọi đúng các hàm mà ca gọi. Mỗi vòng của hai luồng nền là một hàm; phần `supervise` tới hết lần ghi `mcpPid` là một hàm.

**Ca mới** không gọi `EnvCtx::current()`, không đổi biến môi trường, không chạm `~/.dkmt` hay `~/.gemini`, không gọi mạng, không giữ và không thử một cổng cố định nào. Máy chạy ca có thể đang có cầu nối thật ở 18765. Đồ giả nhận số cổng được yêu cầu, ghi lại số ấy, rồi trả listener trên cổng trống do hệ thống cấp (cổng 0). "Cổng bị chiếm" cũng do đồ giả trả lỗi. Bản giữ cổng thật chỉ được gọi với cổng 0, hoặc với cổng hệ thống vừa cấp mà ca đang giữ. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ.

**Ca có sẵn của base** giữ nguyên, kể cả ba ca có chạm ra ngoài: `health_probe_sends_the_secret_only_to_a_bridge` gọi listener riêng trên `127.0.0.1`; một ca của `netroute.rs` mở UDP tới địa chỉ tài liệu `192.0.2.1`; `cloud_push_runs_only_when_enabled` đổi hai biến môi trường. Ca mới không đọc hai biến ấy.

Token thử là JWT giả dựng trong ca. Trước lệnh được đo, mọi trường mà ca sẽ kiểm đều khác trống và khác giá trị mới, trừ đúng trường mà ca muốn trống. Ca so giá trị thô trên đĩa. "Lời gọi" trong các bảng là lời gọi có tác dụng ra ngoài: `devtunnel`, mở tunnel, tắt, sinh, đồng bộ, đẩy. Giữ cổng, xem PID, hỏi `/health`, đọc tên máy và nạp cấu hình không tính.

**Không đỏ vì lý do ngoài mã.** Trên Windows, một tên vừa xoá có thể chưa dùng lại được ngay, và chương trình khác có thể mở tệp trong chốc lát. Vì thế:

- mỗi đồ giả có thư mục tạm riêng, tên không bao giờ dùng lại trong một lần chạy;
- không ca nào tạo lại một tên vừa xoá, trừ qua chính `FileLock`. Tệp khoá cũ ở G2 được tạo trong một thư mục chưa từng có khoá;
- hạn chờ khoá trong ca là hạn thật; chỉ rút ngắn ở đúng đoạn mà ca cố ý giữ khoá (G2, G14);
- ca đòi "lỗi" thì đòi đúng lỗi ấy, không nhận bừa lỗi khoá;
- ca đòi "không còn tệp nào" thì chờ tối đa 2 giây rồi mới kết luận.

Không điều nào nới phép đo: mọi đột biến khoá vẫn bị bắt.

### 6.2. Bảng so danh tính × nơi áp dụng

Mỗi nơi chạy với ba thay đổi riêng (sang `direct`, đổi `tunnelId`, đổi cổng). Với mỗi thay đổi, thử cả lúc host do nơi kia mở còn sống và lúc đã dừng; riêng hàng "7, `refresh-token`" và hàng 8 chỉ thử lúc còn sống. Kết quả bắt buộc ở mọi ô: byte trên đĩa đúng như nơi kia vừa ghi, và không có lời gọi nào ngoài cột "Đã gọi".

Mỗi nơi trong mười hai nơi có **bốn** đột biến, chạy riêng (hai hàng cùng số dùng chung một phép so, nên chung bộ bốn; ca vẫn chạy qua từng hàng): bỏ cả phép so; bỏ vế chế độ; bỏ vế `tunnelId`; bỏ vế cổng. Nơi 1, 2, 8, 9, 10 có thêm đột biến thứ năm: bỏ vế "đã có tệp". Bảy nơi kia không cần: tới đó lệnh đã đọc hoặc ghi một tệp có thật, và mất tệp thì đã có vế khác hoặc lỗi "chưa có tệp" bắt. Tất cả đều phải làm G7 đỏ.

| Nơi ở §2.3 | Đĩa đổi vào lúc | Đã gọi | Kết quả thêm |
|---|---|---|---|
| 1 | `devtunnel create` | `create` | lệnh lỗi; cảnh báo tên tunnel thừa đúng một lần |
| 2 | `devtunnel token` | `port`, `token` | lệnh lỗi |
| 3 | hỏi `/health` | `port` | lệnh lỗi; không tắt, không sinh |
| 4 | tắt cầu nối cũ | `port`, tắt cầu nối | lệnh lỗi; không sinh |
| 5 | sinh tiến trình nền | như nơi 4, sinh | lệnh lỗi; không hỏi địa chỉ, không đồng bộ |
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

- (a) lúc đầu chưa có tệp, nơi khác tạo tệp chế độ khác trong lúc `create`, `token` hoặc giữ cổng ⇒ lỗi, tệp của nơi kia nguyên byte, không tắt, không sinh;
- (b) như (a) nhưng tệp mới là `{}`; thêm lúc `refresh-token` thấy chưa có tệp rồi `start` đọc lại ⇒ như (a);
- (c) tệp bị xoá lúc `refresh-token` hỏi `/health`, khi `tunnelId` trống và cổng 0 ⇒ lỗi, không tạo tệp;
- (d) `supervise` được truyền chế độ, `tunnelId` hoặc cổng khác trên đĩa ⇒ lỗi trước khi giữ cổng, byte không đổi;
- (e) `refresh-token` được truyền chế độ khác trên đĩa, cả hai chiều, host đang chạy rồi đã dừng ⇒ lỗi, byte không đổi; sau lần đọc tệp không có việc nào nữa, kể cả hỏi `/health` và nạp `config.json`;
- (f) `refresh-token` phải chạy lại `start` với `tunnelId` trống, với cổng 0, với cả hai, có và không `--force-refresh` ⇒ thành công, đĩa có đủ `tunnelId` và cổng, đồng bộ đủ. Nơi khác đổi `tunnelId` ngay sau khi `start` xong ⇒ lỗi, thay đổi ấy còn nguyên.

Đột biến của G7, tổng 68:

- 53 ở mười hai nơi trên; 4 trên chính hàm so, bỏ từng phần;
- bỏ cảnh báo tunnel thừa; không tắt con khi lệch; cho `supervise` đổi danh tính;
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
| Từ chối đổi khi còn chạy | G6, cả hai lần ghi | cờ khác đĩa là lỗi: G7; chạy lại `start` thì theo `start` | — c | không được đổi: G7 | — d | — d |
| Đổi danh tính thì xoá đúng trường cũ | G8 | qua `start`: G7 | — d | — d | — d | — d |
| Mốc sau khi chạy lại `start` | — e | G7 | — e | — e | — e | — e |
| Có theo `config.json` không | có: G9 | không: G9 | — f | không: G9 | — f | — f |
| Đặt `mcpPid` về 0 có điều kiện | G11 | — g | G11 | — h | — i | — i |
| Đặt `tunnelPid` về 0 có điều kiện | — j | — g | G11 | — i | — k | — i |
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
- j: `start` không bao giờ tắt tunnel (G8).
- k: con chết thì vòng sau mở con mới và ghi PID mới, không đặt 0.
- l: chỉ `refresh-token` có cờ này.
- m: nơi này không đồng bộ cấu hình máy khách.

Các câu còn lại của §2: chờ khoá, thu hồi khoá cũ ở G2; cách ghi và quyền ở G3, G16; `refresh-token` dùng cổng trên đĩa ở G9; hạn giữ cổng 5 giây, hạn sẵn sàng 65 giây ở G10; PID của chính tiến trình không tính là còn chạy ở G6; không sẵn sàng thì `start` lỗi ở G8; `stop` không so danh tính ở G11; `start` trả về trạng thái trên đĩa ở G13; luồng token báo lỗi ghi ở G15.

### 6.4. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, báo hiệu, rồi đợi 300 ms; luồng B cập nhật trường khác. Phần sửa của B thấy thay đổi của A; tệp cuối có cả hai; trong lúc A sửa có tệp `<đường dẫn>.lock` | Bỏ khoá khi ghi; khoá sai tên |
| G2 · 1 | Ca giữ khoá thật ⇒ cả đọc lẫn cập nhật đều lỗi, byte không đổi. Nhả khoá rồi, phần sửa trả lỗi ⇒ nhận đúng lỗi ấy, byte không đổi. Tệp khoá cũ 16 giây ⇒ thành công. Hạn chờ thật lớn hơn 15 giây | Bỏ khoá khi đọc; hạ hằng số xuống 10; ghi khi phần sửa lỗi |
| G3 · 3 | Lúc gọi `whoami` giả chưa có tệp khoá. Lúc gọi hàm đặt quyền giả: đích là tệp tạm 0 byte, và tệp thật không rỗng. Đặt quyền lỗi ⇒ thư mục không còn tệp nào. Linux: tệp quyền 0644 thành 0600 sau một lần ghi; ghi qua liên kết ⇒ liên kết còn, tệp đích đổi | Ghi nội dung trước khi đặt quyền; bỏ đặt quyền; không dọn tệp tạm; `rename` đè lên liên kết; `whoami` trong khoá; làm rỗng tệp thật trước khi ghi |
| G4 · 3 | Chưa có tệp, thử cả khi thư mục cha chưa có và khi đã có. `stop` ⇒ thành công, JSON có cổng của dòng lệnh và `McpPid` 0; `supervise` ở devtunnel ⇒ lỗi; hai luồng nền ⇒ không làm gì. Sau cả bốn: 0 lời gọi, không có tệp, thư mục hay tệp khoá nào. `start` ⇒ tạo được tệp có `tunnelId`. `refresh-token` ⇒ chạy `start`, tạo một tunnel, sinh một. `supervise` ở `direct` ⇒ tạo được tệp, có `mcpPid` | Hàm đọc tạo thư mục; `stop` lỗi khi chưa có tệp; `stop` trả cổng 0; `refresh-token` lỗi khi chưa có tệp; `supervise` devtunnel được tạo; `supervise` `direct` không được tạo; `start` không được tạo lúc ghi tunnel; luồng coi chưa có tệp là hợp lệ; ghi xong không nhớ là đã có tệp; không sinh `localSecret` |
| G5 · 3 | Bốn nội dung hỏng: rỗng, `{`, JSON cụt ngay sau token, token nằm ở trường số; thêm đường dẫn là thư mục và liên kết trỏ hỏng (Linux). `start` hai chế độ, `stop`, `refresh-token`, `supervise` ⇒ lỗi có đường dẫn, đúng dòng và đúng cột, không có ba chuỗi đánh dấu của token, secret, `url`. Hai luồng nền ⇒ mỗi luồng một cảnh báo có dòng và cột. Byte không đổi, 0 lời gọi | Coi lỗi như chưa có tệp; chép thông báo `serde_json`; bỏ cột; coi liên kết hỏng như chưa có; luồng nền im lặng |
| G6 · 4 | Đổi `tunnelId`, cổng, chế độ, mỗi thứ với chỉ cầu nối còn chạy rồi chỉ tunnel còn chạy ⇒ lỗi có chữ `stop`, số cổng và cả hai PID; không có địa chỉ tunnel; byte không đổi, 0 lời gọi. Không gì còn chạy ⇒ sinh cầu nối. Đổi chế độ qua `config.json` ⇒ cũng từ chối. Cầu nối sống lại trong lúc `token` hoặc `create` ⇒ từ chối ở đúng lần ghi ấy, byte không đổi. Đang `direct` mà tunnel còn chạy ⇒ từ chối. Còn chạy mà `tunnelId` trên đĩa trống, hoặc cổng bằng 0, với từng PID ⇒ từ chối, 0 lời gọi, không tạo tunnel. `mcpPid` bằng PID của chính lệnh ⇒ không tính là còn chạy | Bỏ từng vế; bỏ vế "sắp phải tạo tunnel"; coi đi từ cổng 0 là không đổi; coi PID của chính mình là còn chạy; chỉ xét cầu nối; chỉ xét tunnel; bỏ vế `direct`; không xét lại, ở từng lần ghi; thông báo sai cổng, thiếu từng PID |
| G7 · 4 | Bảng §6.2 | Theo §6.2, tổng 68 |
| G8 · 2,4 | Không gì còn chạy. Bảng chín phép chuyển: không đổi; `tunnelId` cũ sang mới; trống sang có sẵn; trống sang vừa tạo; cổng đổi; cổng từ 0; devtunnel sang `direct`; `direct` sang devtunnel; ở `direct` đổi cả `tunnelId` và cổng. Mỗi phép chạy hai lần, lần sau có nơi khác xoay token cũ trong lúc lệnh gọi mạng. Lúc sinh cầu nối, so **toàn bộ** tệp với bảng ở §2.4; đếm số lần xin và đẩy token. Sáu hàng còn lại của bảng ấy, trừ hàng `refresh-token` chạy lại `start` (G7): sau mỗi lệnh hay mỗi vòng, cũng so toàn bộ tệp; `start` khi chưa có tệp ⇒ `localSecret` mới, đủ dài. Xin token lỗi ⇒ byte không đổi. Cầu nối không sẵn sàng ⇒ lỗi, không hỏi địa chỉ, không đồng bộ, không đẩy. Không truyền `alias`, `tunnelId` ⇒ giữ; `--allowed-host` ⇒ thêm vào danh sách. Dùng lại cầu nối chỉ khi khoẻ, là bản Rust, đúng chế độ, và danh tính không đổi trong lệnh; năm hàng, tunnel không bao giờ bị tắt | Token: không xoá; không xoá khi `tunnelId` cũ trống; xoá khi chỉ đổi cổng; xoá khi chỉ đổi chế độ; `tunnelId` vừa tạo không qua `prepare_state`; so với token đọc lúc đầu trước `prepare_state`; lấy vế đĩa trước `prepare_state`; giữ token của tunnel cũ. `url`: không xoá khi đổi `tunnelId`, cổng, chế độ, khi cổng cũ là 0, khi `tunnelId` cũ trống, khi sang `direct`; xoá ở `direct`. Xoá nhầm trường khác: `stop`, `supervise` (từng trường `connectToken`, `url`), luồng tunnel, lúc ghi token, lúc ghi `url`. Còn lại: ghi trước lời gọi mạng; không sẵn sàng mà vẫn chạy tiếp; đè `localSecret`; xoá từng trường khi không truyền; thay danh sách thay vì thêm; bỏ từng điều kiện dùng lại; `start` tắt tunnel |
| G9 · 4 | `config.json` và đĩa ghi hai chế độ ngược nhau, thử cả hai chiều. `refresh-token` khi cầu nối chết và tunnel sống ⇒ sinh lại, giữ chế độ và cổng trên đĩa dù dòng lệnh truyền cổng khác, tunnel còn nguyên; `supervise` ⇒ giữ chế độ trên đĩa; `start` có cờ ⇒ đổi được. Chưa có tệp ⇒ `start` theo `config.json` | `refresh-token` hoặc `supervise` theo `config.json`; `refresh-token` dùng cổng của dòng lệnh; `start` bỏ `config.json`; `start` ở `direct` không tạo được tệp |
| G10 · 4 | `supervise` giữ cổng trước khi ghi `mcpPid`, đúng số cổng được yêu cầu, và trả về chính listener ấy, chưa bị đóng. Cổng bị chiếm, thiếu `devtunnel`, hoặc thiếu Desktop Commander ⇒ lỗi, `mcpPid` không đổi. Cổng bị chiếm mà chưa có tệp ⇒ không tạo tệp. Bản giữ cổng thật chỉ nghe trên `127.0.0.1`. Hai hạn chờ thật là 5 giây và 65 giây | Hạn giữ cổng 50 giây; hạn sẵn sàng 6 giây; ghi trước khi giữ cổng; thả cổng sau khi ghi; giữ nhầm số cổng; nghe trên mọi địa chỉ; tìm Desktop Commander sau khi ghi; tìm `devtunnel` sau khi ghi |
| G11 · 1 | `stop`: hàm tắt cầu nối giả ghi `tunnelPid` mới ⇒ thứ tự là cầu nối rồi đúng tunnel mới, cả hai về 0. Hàm tắt giả ghi PID khác vào chính vai ấy ⇒ PID khác được giữ, cả hai vai. Danh tính đổi trong lúc `stop` chạy ⇒ vẫn dừng được cả hai. `start` thay cầu nối: `mcpPid` về 0; hàm tắt giả ghi PID khác ⇒ PID khác được giữ | Dùng `tunnelPid` đọc đầu lệnh; tắt tunnel trước; đặt 0 vô điều kiện ở `stop` từng vai, và ở `start`; không xoá, từng nơi; `stop` so danh tính |
| G12 · 1 | `tunnelPid` đổi trong lúc mở ⇒ con vừa mở bị tắt, PID kia giữ. `tunnelPid` còn chạy ⇒ không mở | Bỏ so `tunnelPid`; không tắt con; mở khi đang có |
| G13 · 1,2 | Luồng tunnel: lúc hỏi địa chỉ, `tunnelPid` đã có trên đĩa; cuối vòng có PID, `url`, và token do nơi khác vừa lưu. Cả `start` lẫn luồng tunnel: trong lúc hỏi địa chỉ, nơi khác ghi `url` ⇒ giữ `url` ấy; nơi khác ghi trường khác ⇒ còn nguyên, và `url` được ghi. `start` trả về đúng bản trên đĩa | Hỏi địa chỉ trước khi ghi PID; đè `url`, từng nơi; ghi bản cũ, từng nơi; `start` trả về bản trước khi có `url` |
| G14 · 1 | Khoá bị giữ lúc mở tunnel, nhả sau lần ghi đầu lỗi ⇒ đúng một cảnh báo, PID vẫn được ghi | Bỏ thử lại |
| G15 · 2 | Chạy qua cả ba nơi xin token, với token mới hạn ngắn hơn và token không đọc được hạn. `refresh-token` chạy với `--force-refresh` trên token **còn hạn hơn 12 giờ**; hai nơi kia với token sắp hết hạn. Đĩa không đổi ⇒ xin, ghi, đồng bộ đúng token ấy, đẩy một lần, kể cả khi `start` dùng lại cầu nối. Nơi khác vừa lưu token ⇒ giữ token kia, không đẩy, `Refreshed` sai; `start` và `refresh-token` đồng bộ token kia. Ghi lỗi ⇒ không đồng bộ, không đẩy, lệnh lỗi; luồng token báo một cảnh báo. Token còn hạn, không ép ⇒ không xin, không đẩy; `start` và `refresh-token` vẫn đồng bộ một lần | Bỏ `--force-refresh`; ở hàm chung: bỏ phép so, so hạn, không bao giờ ghi; bỏ phép so ở từng nơi trong ba nơi; đẩy vô điều kiện, từng nơi; `Refreshed` luôn đúng; chỉ đồng bộ khi có token mới, từng lệnh; đẩy khi ghi lỗi; luồng token không đồng bộ; luồng token im khi ghi lỗi; xin token dù còn hạn |
| G16 · 3 | Windows thật, hàm đặt quyền thật: tạo tệp rồi ghi lần hai ⇒ sau mỗi lần `icacls /save` ra một tệp riêng cho đúng ba mục toàn quyền, có SYSTEM và Administrators, không thừa kế. Một tay cầm khác mở tệp không cho xoá: giữ suốt ⇒ lần ghi lỗi, tệp cũ nguyên, không còn tệp tạm; nhả sau khoảng 150 ms ⇒ lần ghi thành công | Bỏ đặt quyền; bỏ thử lại `rename` |
| G17 · 2 | Đồng bộ với `direct`, `url` trống, token trống ⇒ bỏ qua. Token do nơi khác ghi trong lúc `refresh-token` hỏi `/health` ⇒ đồng bộ token ấy. `url` do nơi khác ghi lúc sinh cầu nối ⇒ đồng bộ dùng `url` ấy | Bỏ từng điều kiện bỏ qua; đồng bộ từ bản đọc đầu lệnh, từng lệnh |
| G18 · 1,3,4 | Quét tĩnh theo bảng §6.5 | Thêm một lời gọi `fs::write(`; dùng `read_host_state` ở lệnh ghi; gọi `icacls` không có hạn chờ; xoá một lời gọi so danh tính |
| G19 · 5 | `references/devtunnel.md` nêu: tệp trạng thái hỏng thì lệnh dừng, cách xử lý là khôi phục từ bản lưu, hoặc tắt cầu nối và tunnel cũ rồi xoá tệp và ghép đôi lại; đổi tunnel, cổng hoặc chế độ phải `stop` rồi `start`, từ xa thì trong một script; gặp lỗi "nơi khác vừa đổi" thì chạy lại lệnh; `refresh-token` không theo `config.json`, và báo lỗi khi `--transport-mode` khác đĩa; host còn chạy mà tệp thiếu `tunnelId` hoặc cổng thì `start` đòi `stop` trước; không chạy song song với `DKMT_FORCE_PS_HOST=1`. Reviewer đọc từng câu đối chiếu mã | Xoá từng câu |
| G20 · 1–4 | 18 ca cũ của crate và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

G1–G15 và G17 chạy trên cả hai nền, trừ nhánh ghi rõ Linux ở G3 và G5. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Hai đột biến của G16 chạy trên Windows.

### 6.5. Quét tĩnh của G18

Lệnh, chỉ xét phần mã trước ca: `sed '/^mod tests {/,$d' <supervisor> | rg -n '<mẫu>'`. Cột nền đo trên cây của nhánh đặc tả ở HEAD `7610975`, có crate giống hệt master `d6177c9`; cột sau đo trên bản thử. Cùng lúc 07:59Z 24-12-2026. Đơn vị là dòng khớp.

| Mẫu | Nền | Sau | Dòng được phép |
|---|---|---|---|
| `save_host_state` | 9 | 0 | không có |
| `atomic_write_private\(` | 2 | 1 | đồng bộ cấu hình máy khách |
| `read_host_state\(` | 8 | 2 | định nghĩa; `cmd_export_client_entry`. Lệnh `status` gọi hàm này từ `main.rs`, không đổi |
| `\bwrite_state\(` | 0 | 2 | định nghĩa; lời gọi trong `update_host_state` |
| `fs::rename\(` | 0 | 2 | cả hai trong `write_state` |
| `fs::write\(` | 1 | 0 | không có |
| `\.output\(\)` | 1 | 0 | không có |
| `\.status\(\)` | 1 | 0 | không có |
| `run_with_timeout\(` | 4 | 5 | `devtunnel`; `whoami`; `icacls`; tắt tiến trình; đẩy đám mây |
| `\.check\(` | 0 | 12 | mỗi nơi ở bảng §2.3 một dòng |

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương là `\bwrite_state\(`, `fs::rename\(` và `run_with_timeout\(`; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

### 6.6. Cách chạy trên Windows

Dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Cách này đã dùng được cho các bản thử trước của cùng bộ ca. Bản cài thật vẫn dựng bằng `build-rust.ps1`.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 1699 dòng mã và ca theo `git diff --numstat`, cộng khoảng 25 dòng tài liệu; chừa khoảng 100 dòng cho phần sửa khi chạy thật và lúc review mã. Hơn sáu phần mười là ca kiểm thử. r1 xin 1600. Bản thử nay dài hơn bản thử r1 225 dòng: 16 dòng mã, còn lại là ca cho các phép chuyển mà lượt review 1 chỉ ra. Khó tách: các nơi ghi cùng một tệp, và khi một nơi còn ghi kiểu cũ thì nơi ấy vẫn đè mất dữ liệu của những nơi đã sửa.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 3 tệp, 1820 dòng thêm.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4, tính cả §10. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.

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

Vì thế mỗi lần một lớp ấy xuất hiện lại đều cần mục sổ `xet_lai_cach_lam` mới, và lần thứ ba ở packet này là dừng cứng.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Trên ASUS chưa chạy gì. Kết quả trên DESKTOP: xem §1.
- **G2 đỏ một lần trên DESKTOP, chưa rõ nguyên nhân** (§1). Hai khả năng, đều chưa chứng minh: ca cũ dùng lại một tên vừa xoá mà không thử lại; hoặc tệp khoá còn lại vì chương trình khác đang mở nó đúng lúc nhả khoá, trong khi ca cũ chỉ chờ 100 mili giây. Hai tệp chạy riêng `ep-g2-r1.exe` và `ep-g2-r2.exe`, dựng từ ca cũ và ca mới, ép cả hai tình huống. Trên DESKTOP (08:11Z tới 08:13Z), **cả hai bản đều không đỏ**: mỗi bản 0/50 khi không ai mở tệp khoá, 0/50 khi có chương trình mở mà cho phép xoá, 0/4 khi mở mà không cho phép xoá, 0/50 khi máy bận. Nên hai khả năng ấy chưa được xác nhận, và nguyên nhân vẫn mở. Đo kèm: tạo lại tên vừa xoá chỉ lỗi khi tệp bị xoá theo kiểu cũ của Windows (30/30 lần từ chối quyền), không lỗi khi xoá bằng `remove_file` (0/30); ở cả hai trường hợp `FileLock` đều lấy được khoá, lâu nhất 64 ms.
- **Tệp khoá còn lại sau khi nhả.** Suy từ đọc mã `osutil.rs`, chưa thấy trên máy thật: chương trình khác (phần mềm diệt vi-rút, sao lưu) mở tệp khoá mà không cho xoá đúng lúc nhả khoá, thì `FileLock` bỏ qua lỗi xoá và tệp khoá ở lại. Lệnh kế tiếp chờ tới khi khoá quá 15 giây rồi chạy bình thường, vì hạn chờ là 20 giây. Hậu quả là chậm, không mất dữ liệu. Không sửa ở packet này (§4).
- Thời gian `whoami` và `icacls` trên DESKTOP là 29 ms và 26 ms (02:56Z 24-12-2026). ASUS chưa đo; máy này hay chậm. Quá 5 giây thì lệnh ghi trả lỗi.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'`, lúc 05:28Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

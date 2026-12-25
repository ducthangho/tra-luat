tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai-3 r3 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

- `packet_id`: `dkmt-hostd-ghi-trang-thai-3`
- `packet_issue`: 1902
- `revision`: 3
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 19:45Z 24-12-2026 với đủ bảy tệp ở §3)
- `windows`: `required`
- Nền đo: master `c423bf06d88f3fbf4b915995f9545c6619d6cdbd`. Từ đó tới `679d621a0f2a48bc47a15afc313e052aace76070` (đo 21:18Z 24-12-2026) skill và `dkmt-bin.yml` không đổi.

Mọi đường dẫn không ghi đủ đều tính từ `.agents/skills/dieu-khien-may-tinh/`. Viết tắt: **supervisor** = `rust/dkmt-hostd/src/supervisor.rs`; **http_server** = `http_server.rs` cùng thư mục; **osutil** = `rust/common/osutil.rs`. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối. **Danh tính** = đã có tệp hay chưa, chế độ, `tunnelId`, cổng. **Dừng êm** = gọi `POST /shutdown` của #1873: cầu nối chờ lệnh đang chạy xong rồi tự thoát, hoặc từ chối và chạy tiếp.

## 0. Tóm tắt

Hai bất biến của packet:

| Lớp lỗi | Bất biến | Cách đóng |
|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối | §2.3: một danh tính, một hàm so, so trọn vẹn ở mười hai nơi |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc, ở mỗi nơi áp dụng, có một ca và một đột biến; ca nào đỏ cũng là lỗi | §6.2, §6.3: hai bảng "quy tắc × nơi áp dụng"; §6.4: bảng ca; §6.7: không có luật miễn |

### 0.1. Kế nhiệm packet nào, và khác gì

Packet này kế nhiệm `dkmt-hostd-ghi-trang-thai-2` (Issue #1874), đã dừng theo `ADR-0069` sau lượt review 4. Đặc tả này tự đứng được; không cần mở bản cũ.

| | #1874 r4 | bản này |
|---|---|---|
| Hành vi (§2) | hai người review lượt 4 xếp lớp hành vi là sạch | giữ nguyên |
| Nghiệm thu trên Windows | chương trình `so-do.py` so ứng viên với nền, và một danh sách ca không được miễn. Danh sách ấy sót bảy ca (F15) | bỏ cả hai. Mọi lượt, mọi ca đều phải xanh: §6.7 |
| Ca chập chờn có sẵn của #1873 | tìm cách bỏ qua | #1900 sửa xong trên `master` thì packet này mới bắt đầu: §3 |
| Số đo Windows cũ | bảng nhiều đợt, cộng sai mẫu số (F27) | bỏ. Chỉ giữ số đo của đúng bản thử hiện tại |

### 0.2. Người dùng sẽ thấy gì

Danh sách này để chủ kho duyệt cùng lúc với băm. So với bản đang cài trên hai máy.

1. `start` đổi tunnel, cổng hoặc chế độ khi host còn chạy: tự dừng êm host cũ rồi thay, như bản đang cài. Khác ở chỗ dừng xong mới ghi tệp.
2. Hệ quả của mục 1: `start` không có `--port` khi host đang ở cổng khác mặc định sẽ chuyển host về cổng mặc định, và máy gọi phải nhận lại mục ghép đôi. Bản đang cài cũng làm thế.
3. Host cũ còn lệnh, còn cửa sổ lệnh, là bản cũ không có `/shutdown`, hoặc không trả lời: `start` và `stop` báo lỗi, host chạy tiếp, **tệp trạng thái và tunnel còn nguyên**. `--force` thì ngắt ngay.
4. `start --transport-mode direct` khi tunnel còn chạy: tắt tunnel, sau khi host đã dừng.
5. `refresh-token` và lịch 6 giờ không bao giờ ngắt lệnh của ai, kể cả khi người dùng thêm `--force`.
6. Điều khiển từ xa: chạy **một** lệnh `start` bằng tiến trình tách rời, thay cho `stop` rồi `start` trong một script. Câu báo lỗi của lệnh nêu cách này (mục 7); tài liệu thì do packet kế nhiệm thêm.
7. Câu báo lỗi khi việc dừng bị từ chối nói thêm hai điều: chính cửa sổ đang gọi cũng tính là còn mở, và `--force` ngắt lệnh của mọi phiên. Câu ấy nói "lệnh này chưa dừng host", thay cho "host vẫn chạy", vì có lúc host đang tự thoát theo lời của một lệnh khác.
8. Tiến trình cũ không chịu thoát sau 5 giây thì `start` báo lỗi và không ghi gì, thay vì mở thêm cầu nối mới.
9. Khoá bị kẹt thì thông báo nêu đúng tệp phải xoá.
10. Host đã nhận lời dừng mà thoát chậm: `start` và `stop` chờ tới 21 giây, thay cho 10. Quá hạn thì báo đúng tình trạng ấy: host đã nhận lời, không còn chạy lệnh nào, hãy chạy lại lệnh hoặc thêm `--force`. Câu cũ nói host không dừng, và khuyên đóng cửa sổ lệnh, là sai trong ca này. Trên Linux, host đã thoát mà tiến trình cha chưa thu dọn (zombie) được tính là đã thoát; trước đây lệnh chờ hết hạn rồi lỗi.
11. `supervise` gọi tay không còn xét "host còn chạy hay không"; nó vẫn không được đổi danh tính và vẫn phải giữ được cổng.

## 1. nguon_cap_viec

Issue #1902, theo lời chủ kho ngày 24-12-2026: *"Mở Issue packet kế nhiệm của #1874 và soạn đặc tả."* Đặc tả không phải lease.

### Hiện trạng (đọc mã `c423bf06`, 24-12-2026)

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

Người soạn đã viết thử toàn bộ §2 và §6 ngoài kho, bằng Rust 1.83.0 như CI. Bản thử hiện tại là mã r4 của #1874 ghép với bản vá thử của #1900; hai phần không chạm chung tệp. So với mã r4 chỉ khác hai chỗ ở supervisor: ca G16 đòi thêm SID của người dùng, và `start` so danh tính trước khi chọn chế độ (22:10Z). Mã, số đo và băm ở `ops/specs/dkmt-hostd-ghi-trang-thai-3/ban-thu/`. Nó không thay cho nghiệm thu; nó là căn cứ cho số dòng ở §3 và các bảng ở §6.

| Phép đo | Kết quả | Lúc |
|---|---|---|
| Bản thử hiện tại, Linux, trọn bộ ca `dkmt-hostd` | 52/52, 0 `ignored` | 22:10Z |
| Số cảnh báo của `cargo +1.83.0 test --locked --no-run`, dựng lại từ đầu, nền rồi bản thử | `dkmt-hostd`: 0 và 0 trên hai nền; `dkmt-router`: 0 và 0 trên Linux, 2 và 2 khi dựng chéo cho Windows | 22:12Z |
| Bản thử hiện tại, ASUS, đúng cách chấm ở §6.7: `chay.py`, mười lượt, hai crate | **ĐẠT**: `dkmt-hostd` 53/53 cả mười lượt, `dkmt-router` 29/29 cả mười lượt | 00:02Z tới 00:05Z 25-12-2026 |
| Mã r4, Linux: 10 lần liền trong lúc cổng 18765 và 18766 bị chương trình khác giữ | 52/52 cả mười lần | 18:23Z tới 18:40Z |
| Mã r4, `test_dkmt.py`, không sửa tệp ấy, 5 lượt | 1681/1681 | 18:23Z tới 18:40Z |
| 257 đột biến chạy được trên Linux | đều làm đúng ca đích đỏ, ở phép so của ca ấy | 18:23Z tới 18:40Z, trước khi thêm phần "host đang thoát" trên Windows (§2.10) |
| Bốn đột biến trên hàm thuần `image_unless_ended`, Linux | `g21` đỏ cả bốn | 19:44Z |
| Đột biến trên Windows: G16 bỏ đặt quyền; G16 bỏ thử lại `rename` | chỉ `g16` đỏ | DESKTOP, 24-12-2026, trước 19:00Z |
| Đột biến trên Windows: G16 cấp quyền cho mọi người thay cho người dùng | chỉ `g16` đỏ, 3/3 lần, ở phép so SID | ASUS, 00:09Z 25-12-2026 |
| Đột biến trên Windows: G21 `is_ours` không nhận tên rỗng | `g21` đỏ 3/3 trên từng máy | 19:44Z |

Thử với tiến trình thật, trên bản dựng trước khi thêm phần "host đang thoát":

- **Điều khiển từ xa, Desktop Commander thật** (0.3.9, Linux, mạng chỉ có loopback, 18:30Z). Chạy `stop` rồi `start` trong một script từ cửa sổ lệnh của host: cả hai bị từ chối (HTTP 409), tệp nguyên byte. Chạy `start` tách rời rồi đóng cửa sổ: thành công, sang cổng mới, host cũ hết. Có cửa sổ khác đang mở: `start` tách rời bị từ chối, tệp nguyên byte.
- **DESKTOP, host thật** (`dkmt-hostd.exe` `850bf511…`, 18:26Z tới 18:29Z): `start` tách rời qua `Start-Process` đạt, lâu nhất 4,9 giây. Dừng rồi mở lại ngay trên cùng cổng, ba loại kết nối, mỗi loại ba lần: đạt cả chín; từ câu trả lời của `/shutdown` tới lúc PID hết lâu nhất 7,0 giây, `stop` lâu nhất 8,1 giây.
- **Dừng rồi mở lại trên Linux:** 9/9 lần. Host thoát sau khoảng 0,4 giây; 2,4 giây khi có kết nối gửi dở, tức thêm đúng 2 giây chờ của #1873.
- **Hai lệnh `start` cùng lúc**, chưa có tệp trạng thái, hai cổng khác nhau (Linux, 18:40Z, 12 vòng mỗi bản). Nền: cả 12 vòng để lại một host không ai theo dõi. Bản thử: 0/12; vòng nào cũng còn đúng một host, đúng PID trong tệp, một lệnh thành công và một lệnh lỗi. Lệnh lỗi trả lời sau 0,2 giây ở 10 vòng, sau 65 giây ở 2 vòng.
- **Host là zombie** (Linux, 18:31Z): `stop` ở nền lỗi sau 10 giây, ở bản thử thành công sau 0,1 giây.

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

Luật ấy không chạm đường chạy thường (đọc mã `c423bf06`): `main.rs` để cờ trống khi người dùng không truyền; `devtunnel-host.ps1` chỉ truyền khi có `-TransportMode`; lịch 6 giờ không truyền. Lịch ấy **có** truyền cổng, nên `refresh-token` chỉ dùng cổng dòng lệnh khi cổng trên đĩa bằng 0, như hiện nay, và không coi cổng khác là lỗi. Chưa có tệp thì `refresh-token` chọn như `start`.

### 2.5. `start`

Nguyên tắc: **việc có thể bị từ chối làm trước, việc ghi làm sau.**

1. Đọc tệp, chốt danh tính. Lỗi đọc thì dừng. Có danh tính do `refresh-token` truyền vào thì so.
2. Chạy `prepare_state` trên bản vừa đọc để bắt lỗi sớm. Chưa ghi gì, chưa dừng gì.
3. Chế độ devtunnel: tìm `devtunnel`. Chưa có `tunnelId` thì xét luật từ chối, tạo tunnel; từ đây lệnh chạy tiếp y như người dùng đã truyền `--tunnel-id` ấy. Trong khoá: so danh tính, chạy lại `prepare_state` và luật từ chối, ghi. Sau đó bảo đảm cổng, và xin token nếu token hiện có còn không quá 12 giờ như hiện nay. Lỗi mạng ở bước này không làm mất cấu hình cũ, và host cũ vẫn chạy.
4. Dùng lại cầu nối khi `/health` báo sẵn sàng, đúng cầu nối Rust, đúng chế độ, **và** danh tính lúc đầu lệnh bằng danh tính đích. Không thì: đọc lại tệp, so (nơi 2), rồi gọi `stop_bridge` với PID, cổng và `localSecret` **của bản vừa đọc lại** (cổng trên đĩa bằng 0 thì dùng cổng dòng lệnh), và cờ `--force` của người dùng. Bị từ chối thì lệnh lỗi ngay: không ghi, không tắt tunnel, không sinh; token vừa xin bị bỏ.
5. Danh tính đổi, hoặc đích là `direct`: đọc lại tệp, so (nơi 3), tắt tunnel có trong bản vừa đọc lại. Danh tính không đổi ở devtunnel thì **không** đụng tới tunnel; cầu nối mới sẽ nhận lại nó.
6. Chờ hai tiến trình vừa dừng biến mất, tối đa 5 giây. Còn sống thì lỗi, không ghi. Cần bước này vì `--force` và lệnh tắt tunnel không cho biết kết quả; dừng êm thì tự nó đã chờ.
7. Ghi một lần, trong khoá: so danh tính (nơi 4), chạy lại `prepare_state` trên bản đọc lại và luật từ chối, ghi token vừa xin theo §2.6, đưa PID vừa dừng về 0. Rồi sinh tiến trình nền, trừ khi dùng lại cầu nối.
8. Chờ cầu nối sẵn sàng, tối đa 65 giây như hiện nay.
9. Đọc lại tệp và so danh tính. Ở devtunnel: `url` trống thì hỏi địa chỉ và ghi theo §2.6; đồng bộ cấu hình máy khách từ bản mới nhất; chỉ đẩy gói lên đám mây khi token do chính lệnh này ghi.

**Dừng êm mất bao lâu.** Cầu nối trả lời `/shutdown` trước, rồi đóng Desktop Commander, rồi chờ các kết nối khác đóng, rồi mới thoát. `stop_bridge` chờ PID hết, tối đa 21 giây (§2.10). Khi nó báo thành công thì không luồng nào của host cũ còn ghi được tệp, nên mọi lần đọc lại ở bước 4 tới 7 nằm **sau** lần ghi cuối của host cũ. Cổng cũng đã nhả; `supervise` vẫn thử giữ cổng tới 5 giây, phòng khi hệ điều hành đóng chậm.

Quá 21 giây thì lệnh lỗi và không ghi gì. Thông báo nói đúng tình trạng: host (số PID) đã nhận lời dừng nhưng vẫn đang thoát, không còn chạy lệnh nào; hãy chạy lại lệnh, hoặc thêm `--force`. Nó không dùng câu "lệnh này chưa dừng host" của lời từ chối. Ở đây `--force` không ngắt lệnh của ai, vì cầu nối chỉ nhận lời khi không còn lệnh nào và không còn cửa sổ nào.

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

**Hai luồng** không giữ bản trạng thái nào trong bộ nhớ để ghi, chỉ giữ danh tính để so. Lần đọc đầu mỗi vòng **không** lấy khoá: việc ghi là nguyên tử nên đọc không gặp tệp dở; luồng tunnel đọc mỗi 5 giây; và cầu nối thoát theo `/shutdown` mà không chờ hai luồng này (nó chỉ chờ kết nối HTTP), nên càng ít lúc giữ khoá càng ít khả năng để sót tệp khoá. Mọi lần ghi của chúng vẫn khoá, đọc lại và so lại.

**Luồng tunnel**, mỗi vòng:

1. Đọc tệp và so danh tính. Lỗi, chưa có tệp, hoặc lệch thì báo ra stderr, chờ 5 giây, không mở tunnel.
2. `tunnelPid` còn chạy thì nhận lại, không mở thêm, như hiện nay.
3. Mở tunnel rồi ghi `tunnelPid` **ngay**, trước khi hỏi địa chỉ. Lỗi khi ghi thì báo ra stderr và thử lại mỗi giây trong lúc con còn chạy.
4. `url` còn trống thì hỏi địa chỉ và ghi riêng.

**Luồng token**, mỗi 30 phút như hiện nay: đọc tệp và kiểm như bước 1 trước khi xin token; không đạt thì bỏ qua vòng ấy.

Tên trường, kiểu trường và đầu ra các lệnh khi thành công không đổi. "Đã có tệp hay chưa" chỉ nằm trong bộ nhớ, không ghi ra tệp.

### 2.9. Khi điều khiển từ xa qua chính host ấy

Cửa sổ lệnh mở qua host là một phiên của host, nên `start` hay `stop` gọi từ đó luôn gặp HTTP 409: hoặc "còn lệnh đang chạy", hoặc "còn cửa sổ lệnh". Đặt hai lệnh vào một script chạy trong cửa sổ ấy cũng vậy.

Cách đúng (packet kế nhiệm chép vào tài liệu, §4):

1. viết một script: chờ vài giây, chạy **một** lệnh `start` với cờ mới, ghi kết quả ra tệp;
2. chạy script bằng tiến trình tách rời (`Start-Process powershell -WindowStyle Hidden` với `-ExecutionPolicy Bypass -File` trên Windows, `setsid nohup … &` trên Linux), rồi để cửa sổ lệnh kết thúc;
3. bị từ chối thì host và kênh vẫn còn, đọc tệp kết quả để biết ai đang giữ;
4. đổi tunnel hoặc cổng thì địa chỉ cũ hết hiệu lực, máy gọi phải nhận mục ghép đôi mới.

Thông báo từ chối của `stop_bridge` (có từ #1873) đổi câu "host vẫn chạy" thành "lệnh này chưa dừng host", và nói thêm: cửa sổ đang gọi cũng tính là còn mở, hãy chạy tách rời; và `--force` ngắt lệnh của **mọi** phiên. Không câu nào khuyên `--force` mà bỏ vế sau.

### 2.10. Các hạn chờ

Mỗi hạn phải dài hơn phần chờ đã biết trước, và khi quá hạn thì không ghi gì. "Biết trước" là các khoảng chờ nằm trong mã. Thời gian hệ điều hành kết thúc một tiến trình hay đóng một cổng thì không có cận trên, nên phần dư là dành cho nó.

| Hạn | Phần biết trước, xấu nhất | Hạn dùng | Quá hạn |
|---|---|---|---|
| Host thoát, sau khi nhận lời dừng | 7 giây: Desktop Commander tự thoát ≤ 5 (`close` trong `bridge.rs`), các kết nối đóng ≤ 2 (`LEAVE_LIMIT`) | **21 giây**, tức ba lần; #1873 đặt 10 | lỗi như trên, không ghi |
| Câu trả lời của `/shutdown` | 36 giây: chờ lệnh đang chạy ≤ 30 (`DRAIN_LIMIT`), hỏi danh sách cửa sổ ≤ 6 | 45 giây, như #1873 | lỗi, không ghi |
| Tiến trình cũ hết, bước 6 của `start` | 0: dừng êm thì đã hết; `--force` và tắt tunnel là lệnh giết | 5 giây | lỗi, không ghi |
| `supervise` giữ cổng | 0: host cũ đã hết | 5 giây | lỗi, không ghi |
| Khoá tệp trạng thái | khoảng 9,5 giây: `icacls` ≤ 5, đọc đầu ra của nó ≤ 4, thử lại `rename` ≤ 0,42 | bỏ quên sau 15 giây, chờ 20 giây | lỗi, không ghi |
| `whoami`, `icacls` | 0 | 5 giây mỗi lệnh | lỗi, không ghi |
| `taskkill`, `kill` | 0 | 10 giây, như hiện nay | bỏ qua; `start` thấy ở bước 6, `stop` chưa kiểm (#1875) |
| Cầu nối sẵn sàng, bước 8 của `start` | 65 giây khi chỉ một lần hỏi Desktop Commander bị chậm: giữ cổng ≤ 5, hỏi ≤ 60. Hai lần cùng chậm thì hơn | 65 giây, như hiện nay | lỗi; host vẫn đang khởi động, chạy lại `start` là dùng lại nó |

Hạn 21 giây tính trong mã từ hai khoảng đã biết: `3 × (CLOSE_GRACE + LEAVE_LIMIT)`. `LEAVE_LIMIT` lấy thẳng từ http_server. `CLOSE_GRACE` là bản chép của số 5 giây trong `bridge.rs`, tệp ngoài `write_set`; G21 đo thời gian đóng thật, nên số kia tăng nhiều mà quên sửa ở đây thì ca đỏ.

Trên DESKTOP, lần nào Desktop Commander cũng dùng hết 5 giây rồi mới bị tắt; trên Linux nó tự thoát sau khoảng 0,4 giây. Đo 24-12-2026, từ câu trả lời của `/shutdown` tới khi host thoát, DESKTOP 17:45Z, bản dựng `377c3bc8…` cùng phần đóng: 5,03 giây khi không có kết nối, 5,03 giây khi kết nối rảnh, 7,06 giây khi kết nối gửi dở. Chưa rõ vì sao khác nhau. Số đo dài nhất, khoảng 7 giây, khớp với phần tính từ mã, nên hạn 10 giây cũ chỉ dư khoảng 3 giây.

**Host đã thoát mà chưa được thu dọn (chỉ Linux).** Tiến trình cha, thường là một lệnh `start` khác còn đang chờ, chưa thu dọn thì PID của host vẫn còn trong `/proc` ở trạng thái `Z`. Khi mọi luồng đã hết, nó không còn chạy mã nào, không ghi được tệp và không giữ cổng. `process_image` coi PID ấy là đã hết, nên mọi phép kiểm "còn chạy" đều đúng. Chữ `Z` thôi thì chưa đủ: nó chỉ nói về luồng chính, luồng khác có thể còn chạy nốt. Nên phải kèm số luồng, trường 20 của `/proc/PID/stat`, không quá 1. Thử với một tiến trình thật mà luồng chính thoát trước: `Z` kèm 2 luồng khi còn chạy, `Z` kèm 1 luồng khi đã hết (18:13Z 24-12-2026). PID chưa được cấp lại cho ai khi chưa thu dọn, nên không thể nhầm với tiến trình khác. Windows không có trạng thái này.

**Host đang thoát (chỉ Windows).** Một tiến trình kết thúc qua ba bước: có mã thoát, rồi không đọc được tên nữa (lỗi 5), rồi Windows báo nó đã kết thúc; tệp và cổng chỉ chắc chắn đã nhả ở bước cuối. Đo trên ASUS (19:16Z 24-12-2026, 30 lần, cả tự thoát lẫn bị `taskkill`): hai khoảng giữa dài nhất 19 ms và 29 ms, và lần nào cũng có. Nền coi có mã thoát là đã hết, nên "PID đã hết" ở §2.5 bước 4 và 6 là nói sớm. `process_image` nay hỏi theo đúng thứ tự **tên, mã thoát, đã kết thúc chưa** (`WaitForSingleObject` với hạn 0), rồi một hàm thuần `image_unless_ended` quyết định:

- Windows báo đã kết thúc ⇒ đã hết;
- chưa kết thúc ⇒ còn chạy, dù đã có mã thoát. Có tên thì trả tên. Không có tên mà **đọc được** mã thoát khác `STILL_ACTIVE` ⇒ đang thoát, trả tên rỗng, và `is_ours` nhận tên rỗng trên Windows. Không có tên và cũng không có bằng chứng đang thoát ⇒ như nền: không phải của ta;
- không được phép chờ (`SYNCHRONIZE`) ⇒ mở như cũ và chỉ dùng mã thoát như nền; không đọc được mã thoát ⇒ đã hết. Trên ASUS chỉ `audiodg` và hai tiến trình của Chrome Remote Desktop rơi vào ca này, trong 259 tiến trình mở được (19:16Z 24-12-2026).

Hỏi tên trước vì tên mất **sau** khi có mã thoát: đã không đọc được tên thì lần hỏi mã thoát tiếp theo chắc chắn thấy. Hỏi ngược lại thì có khe, và một host đang thoát bị coi là đã hết.

PID có tên rỗng có thể là của chương trình khác, nhưng chỉ trong lúc nó đang thoát, vài chục mili giây. Hậu quả nặng nhất: chờ thêm chừng ấy; hoặc một lệnh báo lỗi và chạy lại được; hoặc `stop_tracked` gọi `taskkill /F` vào một tiến trình vốn đã có mã thoát.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
3. `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs`
4. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
5. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
7. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`

Vì sao có từng nhóm:

- **osutil**: đổi đúng một từ, cho `locks_intact` thành `pub`. Mã chủ khoá là dữ liệu riêng của osutil, nên supervisor không tự kiểm được. Cách khác là thêm một hàm mới hoặc dùng `atomic_write_private`; cách đầu dài hơn, cách sau làm sai §2.1.
- **http_server**: nhận sẵn `TcpListener` (§2.8), và cho hai hằng `DRAIN_LIMIT`, `LEAVE_LIMIT` thành `pub` (§2.10).
- **bin/**: chỉ do `scripts/build-release.sh` sinh ra. Số bản dựng tính từ toàn bộ nguồn, nên sửa một ca kiểm thử cũng đổi cả ba tệp chạy. Dựng lại **một lần, sau cùng**, trước khi review mã; sửa `rust/` sau đó thì dựng lại.
- `scripts/test_dkmt.py`, `main.rs`, `fileguard.rs` và `bridge.rs` **không** đổi: bản thử qua trọn bộ ca mà không sửa chúng.

Không thêm thư viện. Số dòng theo `git diff --numstat` giữa `c423bf06` và mã của bản thử (22:12Z 24-12-2026). "Mã" là phần trước dòng `mod tests {`. Đếm cùng cách, mã r4 của #1874 là 752 dòng mã và 1352 dòng ca, nên bốn dòng thêm so với r4 đều là ca; con số 748 và 1356 ở các bản trước là đếm sai chỗ chia, tổng 2104 vẫn đúng:

| Tệp | Thêm | Xoá |
|---|---|---|
| supervisor | 2108 | 289 |
| — trong đó mã | 752 | 285 |
| — trong đó ca kiểm thử | 1356 | 4 |
| http_server | 13 | 4 |
| osutil | 1 | 1 |
| **Tổng, không kể `bin/`** | **2122** | **294** |
| `bin/SHA256SUMS` | 5 | 5 |
| ba tệp chạy trong `bin/` | nhị phân, `numstat` không đếm dòng | |

**Thứ tự.** Cấp lease khi và chỉ khi #1900 đã merge và hai điều sau đúng trên base:

1. `fileguard.rs` và `bridge.rs` trên base là bản của #1900. Thiếu nó thì bộ ca của base chưa ổn định, và §6.7 không có đường nào khác để đạt.
2. Từ `c423bf06` tới base, ba tệp nguồn ở trên không đổi. Có đổi thì đo lại số dòng ở mục này và bảng §6.5, và đặc tả lên revision mới.

Mọi packet đổi `rust/` đều đổi bốn tệp `bin/`: #1900 và #1895 cũng vậy. Packet nào land sau thì dựng lại `bin/` trên base mới; đó là việc máy móc, không đổi đặc tả. #1875 làm sau packet này, và phải đối chiếu lại đặc tả của nó với §2: nơi tắt cầu nối nay là `stop_bridge`, `start` nay có tắt tunnel, "zombie tính là đã thoát" nay nằm ở đây.

## 4. ngoai_pham_vi

- **Tài liệu `references/devtunnel.md`**: packet kế nhiệm `dkmt-hostd-ghi-trang-thai-tai-lieu`, một tệp, làm ngay sau packet này. Trong lúc chưa có, tài liệu hiện tại không sai: §1b của nó đã nói `start` và `stop` chờ lệnh đang chạy, và báo lỗi khi còn cửa sổ lệnh. Nó chỉ thiếu các lỗi mới và cách gọi tách rời, mà câu báo lỗi của lệnh đã nêu.
- **Sửa ca test nào của #1873, và mã nào của `fileguard.rs`, `bridge.rs`:** #1900.
- `--public-url` truyền tay cho `supervise`: `main.rs` nhận cờ ấy ở mọi lệnh, và `supervise` áp nó vào `url`, như nền. Chỉ `start` sinh `supervise`, và không truyền cờ ấy.
- Nhận diện tiến trình chặt hơn `is_ours`, và xử lý khi tắt tiến trình bị lỗi: #1875.
- **Host chạy từ tệp đã đổi tên.** `is_ours` chỉ nhận tên `dkmt-hostd` và `node`. Host chạy từ tệp tên khác, ví dụ `dkmt-hostd-moi.exe`, thì `stop` và `start` coi như không có host: báo thành công, đưa `mcpPid` về 0, và host cũ chạy tiếp mà không ai theo dõi. Nền `c423bf06` đã như vậy; thử trên cả nền và bản thử cho kết quả giống nhau (Linux, 17:32Z), và đã gặp thật trên DESKTOP. #1875 sửa: nó nhận diện bằng giờ khởi động, không cần tên. Từ đây tới lúc ấy, tệp chạy phải giữ đúng tên.
- Làm host thoát nhanh hơn. Hai khoảng 5 giây và 2 giây thuộc #1873.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`; packet tài liệu ghi điều này.
- Hai lệnh `start` cùng danh tính chạy cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Chỉ một tiến trình nền giữ được cổng; tiến trình kia thoát lỗi và không ghi gì.
- **`start` bỏ cuộc sớm khi host nó vừa mở đã chết.** Nay nó vẫn chờ đủ 65 giây rồi mới lỗi, như nền. Nên sửa, nhưng không ở packet này: nó chỉ làm chậm một lệnh vốn sẽ lỗi, không ghi sai và không để lại host nào. Khi hai lệnh `start` tranh nhau thì gặp ca này thật: xem §1.
- `start` chạy đúng lúc host đang thoát theo lời của lệnh khác thì lỗi ("Already draining" hoặc "No answer on port"), không ghi gì. Không tự chờ rồi thử lại. Thử thật với một kết nối gửi dở: lỗi khi gọi trong khoảng 3,4 giây đầu của lệnh `stop` kia, sau đó thành công. Trên Windows khoảng ấy dài hơn, theo thời gian thoát của host. Nền `c423bf06` cũng thế. Chạy lại lệnh là đủ.
- Bắt cầu nối đang thoát chờ hai luồng nền ghi xong. Tệp trạng thái không hỏng, vì ghi bằng `rename`; có thể sót tệp tạm hoặc tệp khoá, xem §11.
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

Mỗi mục tiêu có đột biến phá thẳng nó:

| Mục tiêu | Đột biến | Ca |
|---|---|---|
| 1 | bỏ khoá khi ghi; `start` hoặc luồng tunnel ghi bản đọc cũ | G1; G13 |
| 2 | bỏ `--force-refresh` khi token còn hạn hơn 12 giờ; bỏ phép so token; giữ token của tunnel cũ | G15; G15; G8 |
| 3 | coi tệp hỏng như chưa có tệp; làm rỗng tệp thật trước khi ghi | G5; G3 |
| 4 | bỏ phép so danh tính, ở từng nơi; ghi hoặc tắt tunnel trước khi cầu nối chịu dừng | G7; G6, G11 |

Tệp 4 tới 7 là bản dựng của tệp 1 tới 3, phục vụ mọi mục tiêu.

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor, và chạy trong `.github/workflows/dkmt-bin.yml`. Ngoại lệ là G18 và G20: đó là lệnh, chạy theo §6.5 tới §6.7.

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

**Ngoại lệ: G21** đo chính `stop_bridge` thật, nên nó mở tiến trình `node` thật (chương trình mà bộ ca của #1873 đã cần), nghe trên cổng 0 của `127.0.0.1`. Nó chỉ dừng và tắt đúng các PID nó vừa mở, và không để lại tiến trình nào khi đạt.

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
- p: `USAGE` chỉ cho `start` cờ này, và `start` không truyền nó cho `supervise`. Gọi tay thì xem §4.

Các câu còn lại của §2: hạn host thoát, hạn câu trả lời của `/shutdown`, và câu báo khi quá hạn ở G21; chờ khoá, thu hồi khoá cũ, câu lỗi của khoá ở G2; cách ghi và quyền ở G3, G16; `refresh-token` dùng cổng trên đĩa ở G9; hạn giữ cổng 5 giây, hạn sẵn sàng 65 giây ở G10; PID của chính tiến trình không tính là còn chạy ở G6; chờ tối đa 5 giây cho tiến trình cũ hết ở G6; không sẵn sàng thì `start` lỗi ở G8; `stop` không so danh tính ở G11; `start` trả về trạng thái trên đĩa ở G13; luồng token báo lỗi ghi ở G15.

### 6.4. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, báo hiệu, rồi đợi 300 ms; luồng B cập nhật trường khác. Phần sửa của B thấy thay đổi của A; tệp cuối có cả hai; trong lúc A sửa có tệp `<đường dẫn>.lock` | Bỏ khoá khi ghi; khoá sai tên |
| G2 · 1,3 | Ca giữ khoá thật ⇒ cả đọc lẫn cập nhật đều lỗi, byte không đổi. Nhả khoá rồi, phần sửa trả lỗi ⇒ nhận đúng lỗi ấy, byte không đổi. Tệp khoá cũ 16 giây ⇒ thành công. Tệp khoá cũ kèm `.lock.gd` cũ ⇒ lỗi nêu đúng đường dẫn `.lock.gd`, byte không đổi. Nơi khác giành khoá trong lúc đặt quyền tệp tạm ⇒ lỗi, byte không đổi, không còn tệp tạm, tệp khoá của nơi kia còn nguyên. Hạn chờ thật lớn hơn 15 giây | Bỏ khoá khi đọc; hạ hằng số xuống 10; ghi khi phần sửa lỗi; bỏ kiểm khoá; kiểm khoá trước khi đặt quyền thay vì ngay trước `rename`; câu lỗi chỉ còn loại lỗi |
| G3 · 3 | Lúc gọi `whoami` giả chưa có tệp khoá. Lúc gọi hàm đặt quyền giả: đích là tệp tạm 0 byte, và tệp thật không rỗng. Đặt quyền lỗi ⇒ thư mục không còn tệp nào. Linux: tệp quyền 0644 thành 0600 sau một lần ghi; ghi qua liên kết ⇒ liên kết còn, tệp đích đổi | Ghi nội dung trước khi đặt quyền; bỏ đặt quyền; không dọn tệp tạm; `rename` đè lên liên kết; `whoami` trong khoá; làm rỗng tệp thật trước khi ghi |
| G4 · 3 | Chưa có tệp, thử cả khi thư mục cha chưa có và khi đã có. `stop` ⇒ thành công, JSON có cổng của dòng lệnh và `McpPid` 0; `supervise` ở devtunnel ⇒ lỗi; hai luồng nền ⇒ không làm gì. Sau cả bốn: 0 lời gọi, không có tệp, thư mục hay tệp khoá nào. `start` ⇒ tạo được tệp có `tunnelId`. `refresh-token` ⇒ chạy `start`, tạo một tunnel, sinh một. `supervise` ở `direct` ⇒ tạo được tệp, có `mcpPid` | Hàm đọc tạo thư mục; `stop` lỗi khi chưa có tệp; `stop` trả cổng 0; `refresh-token` lỗi khi chưa có tệp; `supervise` devtunnel được tạo; `supervise` `direct` không được tạo; `start` không được tạo lúc ghi tunnel; luồng coi chưa có tệp là hợp lệ; ghi xong không nhớ là đã có tệp; không sinh `localSecret` |
| G5 · 3 | Bốn nội dung hỏng: rỗng, `{`, JSON cụt ngay sau token, token nằm ở trường số; thêm đường dẫn là thư mục và liên kết trỏ hỏng (Linux). `start` hai chế độ, `stop`, `refresh-token`, `supervise` ⇒ lỗi có đường dẫn, đúng dòng và đúng cột, không có ba chuỗi đánh dấu của token, secret, `url`. Hai luồng nền ⇒ mỗi luồng một cảnh báo có dòng và cột. Byte không đổi, 0 lời gọi | Coi lỗi như chưa có tệp; chép thông báo `serde_json`; bỏ cột; coi liên kết hỏng như chưa có; luồng nền im lặng |
| G6 · 4 | Bốn lệnh `start`: đổi `tunnelId`, đổi cổng, sang `direct`, và không đổi gì nhưng cầu nối không khoẻ; mỗi lệnh với chỉ cầu nối, chỉ tunnel, rồi cả hai còn chạy; mỗi tổ hợp với: chịu dừng, còn phiên mở, còn phiên mở kèm `--force`. **Còn phiên mở, không `--force`** ⇒ lỗi có chữ `--force`, byte không đổi, cả hai tiến trình còn sống, không lời gọi nào sau lần hỏi. **Còn lại** ⇒ thành công, thứ tự là cầu nối, tunnel, sinh; tunnel chỉ bị tắt khi danh tính đổi; lúc sinh, tệp có danh tính mới và PID về 0. Cổng và secret để dừng là của tệp; cổng 0 thì lấy cổng dòng lệnh; nơi khác thay cầu nối, secret hay tunnel ngay trước đó ⇒ dùng giá trị mới. Đổi chế độ qua `config.json` ⇒ như cờ. Đang `direct`, cầu nối khoẻ mà tunnel còn chạy ⇒ chỉ tắt tunnel. Thiếu `tunnelId` ở devtunnel mà từng PID còn chạy, kể cả có `--force` ⇒ từ chối, có chữ `stop`, số cổng, hai PID, không có địa chỉ tunnel; 0 lời gọi, không tạo tunnel. Cầu nối sống lại lúc `create`, hoặc lúc tắt tunnel, với từng loại đổi và với cổng cũ bằng 0 ⇒ từ chối ở đúng lần ghi ấy, byte không đổi. Tiến trình không chết, từng vai, kể cả khi danh tính không đổi ⇒ lỗi nêu PID, byte không đổi, không sinh; chết muộn trong 5 giây ⇒ thành công. `mcpPid` bằng PID của chính lệnh ⇒ không tính là còn chạy. Câu từ chối nói lệnh này chưa dừng host, nêu cách chạy tách rời và nói `--force` ngắt lệnh của mọi phiên | Luật từ chối: bỏ từng vế; bỏ vế "sắp phải tạo tunnel"; coi đi từ cổng 0 là không đổi; coi PID của chính mình là còn chạy; chỉ xét cầu nối; chỉ xét tunnel; không xét trước khi tạo tunnel, và ở từng lần ghi; thông báo sai cổng, thiếu từng PID. Việc dừng: ghi trước khi dừng; xoá `mcpPid` trước khi dừng; tắt tunnel trước cầu nối, hai cách; bỏ qua lời từ chối; không dừng; luôn ngắt; bỏ `--force`; dùng cổng mới; dùng cổng 0; dùng secret, PID cầu nối, PID tunnel đọc đầu lệnh; không tắt tunnel khi đổi danh tính, khi ở `direct`; luôn tắt tunnel; không xoá `tunnelPid`; không chờ; hết hạn chờ vẫn ghi; chờ quá ngắn; chỉ chờ từng vai. Câu từ chối thiếu từng ý; nói "host vẫn chạy" |
| G7 · 4 | Bảng §6.2 | Theo §6.2, tổng 71 |
| G8 · 2,4 | Không gì còn chạy. Bảng mười một phép chuyển: không đổi; `tunnelId` cũ sang mới; trống sang có sẵn; trống sang vừa tạo; cổng đổi; cổng từ 0; devtunnel sang `direct`; `direct` sang devtunnel; ở `direct` đổi cả `tunnelId` và cổng; từ devtunnel, rồi từ `direct`, với `--public-url` khác `url` cũ (⇒ `url` là giá trị mới, `allowedHosts` có tên máy chủ ấy). Mỗi phép chạy hai lần, lần sau có nơi khác xoay token cũ **khi lệnh đang bận**: lúc `create` ở hàng vừa tạo tunnel, lúc bảo đảm cổng ở các hàng devtunnel khác, lúc hỏi `/health` ở các hàng `direct`. Lúc sinh cầu nối, so **toàn bộ** tệp với bảng ở §2.4; đếm số lần xin và đẩy token. Sáu hàng còn lại của bảng ấy, trừ hàng `refresh-token` chạy lại `start` (G7): sau mỗi lệnh hay mỗi vòng, cũng so toàn bộ tệp; `start` khi chưa có tệp ⇒ `localSecret` mới, đủ dài. Xin token lỗi ⇒ byte không đổi. Cầu nối không sẵn sàng ⇒ lỗi, không hỏi địa chỉ, không đồng bộ, không đẩy. Không truyền `alias`, `tunnelId` ⇒ giữ; `--allowed-host` ⇒ thêm vào danh sách. Dùng lại cầu nối chỉ khi khoẻ, là bản Rust, đúng chế độ, và danh tính không đổi trong lệnh; năm hàng, tunnel không bị tắt. Ở `direct` mà `url` trống ⇒ không hỏi địa chỉ. | Token: không xoá; không xoá khi `tunnelId` cũ trống; xoá khi chỉ đổi cổng; xoá khi chỉ đổi chế độ; `tunnelId` vừa tạo không qua `prepare_state`; so với token đọc lúc đầu trước `prepare_state`; lấy vế đĩa trước `prepare_state`; giữ token của tunnel cũ. `url`: không xoá khi đổi `tunnelId`, cổng, chế độ, khi cổng cũ là 0, khi `tunnelId` cũ trống, khi sang `direct`; xoá ở `direct`; xoá **sau** khi đặt `--public-url`; `--public-url` không thay `url` cũ; `--public-url` không vào `allowedHosts`. `tunnelPid`: vừa tạo tunnel mà không tính là đổi. Xoá nhầm trường khác: `stop`, `supervise` (từng trường `connectToken`, `url`), luồng tunnel, lúc ghi token, lúc ghi `url`. Còn lại: ghi trước lời gọi mạng; không sẵn sàng mà vẫn chạy tiếp; đè `localSecret`; xoá từng trường khi không truyền; thay danh sách thay vì thêm; bỏ từng điều kiện dùng lại; hỏi địa chỉ cả ở `direct` |
| G9 · 4 | `config.json` và đĩa ghi hai chế độ ngược nhau, thử cả hai chiều. `refresh-token` khi cầu nối chết và tunnel sống ⇒ sinh lại, giữ chế độ và cổng trên đĩa dù dòng lệnh truyền cổng khác, tunnel còn nguyên; `refresh-token` có `--force` khi cầu nối không khoẻ và còn phiên mở ⇒ lỗi, byte không đổi, cả hai tiến trình còn sống; `supervise` ⇒ giữ chế độ trên đĩa; `start` có cờ ⇒ đổi được. Chưa có tệp ⇒ `start` theo `config.json` | `refresh-token` hoặc `supervise` theo `config.json`; `refresh-token` dùng cổng của dòng lệnh; `refresh-token` chuyển tiếp `--force`, và tự thêm `--force`; `start` bỏ `config.json`; `start` ở `direct` không tạo được tệp |
| G10 · 4 | `supervise` giữ cổng trước khi ghi `mcpPid`, đúng số cổng được yêu cầu, và trả về chính listener ấy, chưa bị đóng. `mcpPid` đổi trong lúc chờ cổng, danh tính giữ nguyên ⇒ vẫn ghi PID của chính nó. Cổng bị chiếm, thiếu `devtunnel`, hoặc thiếu Desktop Commander ⇒ lỗi, `mcpPid` không đổi. Cổng bị chiếm mà chưa có tệp ⇒ không tạo tệp. Bản giữ cổng thật chỉ nghe trên `127.0.0.1`. Hai hạn chờ thật là 5 giây và 65 giây | Chỉ ghi khi `mcpPid` còn là giá trị đọc lúc đầu; hạn giữ cổng 50 giây; hạn sẵn sàng 6 giây; ghi trước khi giữ cổng; thả cổng sau khi ghi; giữ nhầm số cổng; nghe trên mọi địa chỉ; tìm Desktop Commander sau khi ghi; tìm `devtunnel` sau khi ghi |
| G11 · 1,4 | `stop`: hàm dừng cầu nối giả ghi `tunnelPid` mới ⇒ thứ tự là cầu nối rồi đúng tunnel mới, cả hai về 0. **Còn phiên mở** ⇒ lỗi có chữ `--force`, byte không đổi, cả hai tiến trình còn sống, không lời gọi nào sau lần hỏi; thêm `--force` ⇒ dừng được cả hai. Cổng và secret để dừng là của tệp; cổng 0 thì lấy cổng dòng lệnh. Hàm dừng, hàm tắt giả ghi PID khác vào chính vai ấy ⇒ PID khác được giữ, cả hai vai, ở `stop` và ở `start`. Danh tính đổi trong lúc `stop` chạy ⇒ vẫn dừng được cả hai. `start` thay cầu nối ⇒ `mcpPid` về 0 | Dùng `tunnelPid` đọc đầu lệnh; tắt tunnel, hoặc xoá `mcpPid`, trước khi hỏi cầu nối; bỏ qua lời từ chối; luôn ngắt; bỏ `--force`; cổng dòng lệnh thắng đĩa; dùng cổng 0; không đưa secret; đặt 0 vô điều kiện, từng vai, ở `stop` và ở `start`; không xoá, từng nơi; `stop` so danh tính |
| G12 · 1 | `tunnelPid` đổi trong lúc mở ⇒ con vừa mở bị tắt, PID kia giữ. `tunnelPid` còn chạy ⇒ không mở, và 0 lần lấy khoá | Bỏ so `tunnelPid`; không tắt con; mở khi đang có; đọc có khoá |
| G13 · 1,2 | Luồng tunnel: lúc hỏi địa chỉ, `tunnelPid` đã có trên đĩa; cuối vòng có PID, `url`, và token do nơi khác vừa lưu. Cả `start` lẫn luồng tunnel: trong lúc hỏi địa chỉ, nơi khác ghi `url` ⇒ giữ `url` ấy; nơi khác ghi trường khác ⇒ còn nguyên, và `url` được ghi. `start` trả về đúng bản trên đĩa | Hỏi địa chỉ trước khi ghi PID; đè `url`, từng nơi; ghi bản cũ, từng nơi; `start` trả về bản trước khi có `url` |
| G14 · 1 | Khoá bị giữ lúc mở tunnel, nhả sau lần ghi đầu lỗi ⇒ đúng một cảnh báo, PID vẫn được ghi | Bỏ thử lại |
| G15 · 2 | Chạy qua cả ba nơi xin token, với token mới hạn ngắn hơn và token không đọc được hạn. `refresh-token` chạy với `--force-refresh` trên token **còn hạn hơn 12 giờ**; hai nơi kia với token sắp hết hạn. Đĩa không đổi ⇒ xin, ghi, đồng bộ đúng token ấy, đẩy một lần, kể cả khi `start` dùng lại cầu nối. Nơi khác vừa lưu token ⇒ giữ token kia, không đẩy, `Refreshed` sai; `start` và `refresh-token` đồng bộ token kia. Ghi lỗi ⇒ không đồng bộ, không đẩy, lệnh lỗi; luồng token báo một cảnh báo. Token còn hạn, không ép ⇒ không xin, không đẩy, luồng token 0 lần lấy khoá; `start` và `refresh-token` vẫn đồng bộ một lần. Nơi khác ghi token cho tunnel mà `start` vừa tạo ⇒ giữ token ấy, không đẩy. | Bỏ `--force-refresh`; ở hàm chung: bỏ phép so, so hạn, không bao giờ ghi; bỏ phép so ở từng nơi trong ba nơi; đẩy vô điều kiện, từng nơi; `Refreshed` luôn đúng; chỉ đồng bộ khi có token mới, từng lệnh; đẩy khi ghi lỗi; luồng token không đồng bộ; luồng token im khi ghi lỗi; xin token dù còn hạn; luồng token đọc có khoá; với tunnel vừa tạo thì luôn ghi token của mình |
| G16 · 3 | Windows thật, hàm đặt quyền thật: tạo tệp rồi ghi lần hai ⇒ sau mỗi lần `icacls /save` ra một tệp riêng cho đúng ba mục toàn quyền là SYSTEM, Administrators và **chính người dùng đang chạy** (SID của `user_sid()`; tài khoản quản trị dựng sẵn, SID tận cùng `-500`, được Windows viết là `LA`), không thừa kế. Một tay cầm khác mở tệp không cho xoá: giữ suốt ⇒ lần ghi lỗi, tệp cũ nguyên, không còn tệp tạm; nhả sau khoảng 150 ms ⇒ lần ghi thành công | Bỏ đặt quyền; cấp quyền cho mọi người (`S-1-1-0`) thay cho người dùng; bỏ thử lại `rename` |
| G17 · 2 | Đồng bộ với `direct`, `url` trống, token trống ⇒ bỏ qua. Token do nơi khác ghi trong lúc `refresh-token` hỏi `/health` ⇒ đồng bộ token ấy. `url` do nơi khác ghi lúc sinh cầu nối ⇒ đồng bộ dùng `url` ấy | Bỏ từng điều kiện bỏ qua; đồng bộ từ bản đọc đầu lệnh, từng lệnh |
| G18 · 1,3,4 | Quét tĩnh theo bảng §6.5 | Thêm một lời gọi `fs::write(`; dùng `read_host_state` ở lệnh ghi; gọi `icacls` không có hạn chờ; xoá một lời gọi so danh tính; thêm một lời gọi `stop_tracked` ngoài hai chỗ cho phép; đảo thứ tự hỏi trong `process_image`; truyền cho `stop_bridge` một hạn khác `EXIT_WAIT` |
| G20 · 1–4 | Mọi ca của crate `dkmt-hostd`, có sẵn và mới, đạt trên Linux, và mọi ca của `dkmt-router` cũng vậy; trên ASUS và DESKTOP thì cả hai crate theo §6.7; `test_dkmt.py` đạt trọn, không sửa tệp ấy; `build-release.sh --check` khớp; số dòng `^warning` không nhiều hơn nền, đo như ở §1 cho từng crate, từng nền; `dkmt-bin.yml` xanh trên đúng SHA | Không áp dụng: đây là lần chạy trọn bộ. Răng của nó là đột biến của từng ca ở trên |
| G21 · 4 | `stop_bridge` thật với tiến trình `node` đóng vai host. Nhận lời rồi thoát sau 900 ms ⇒ thành công, và lúc trả về thì PID đã hết. Tiến trình ấy là con của ca và chưa được thu dọn, nên trên Linux nó là zombie. Hàm đọc `/proc`: `Z` với 2 luồng là còn chạy; `Z` với 1 hoặc 0 luồng là đã hết. Trên Windows, năm lần: host nhận lời rồi thoát ngay, ca hỏi `is_ours` liên tục không nghỉ; đúng lúc nó trả "không" thì tiến trình phải đã kết thúc theo Windows. Hàm thuần `image_unless_ended`, trên **cả hai** nền, đúng chín hàng: chưa kết thúc và có tên, còn chạy hay đã có mã thoát ⇒ tên; chưa kết thúc, không tên, có mã thoát ⇒ rỗng; chưa kết thúc, không tên, còn chạy hoặc không đọc được mã thoát ⇒ đã hết; đã kết thúc ⇒ đã hết; không được chờ ⇒ tên khi còn chạy, đã hết khi có mã thoát hoặc không đọc được. Nhận lời mà không thoát, hạn 200 ms ⇒ lỗi đúng hạn, tiến trình còn sống, câu lỗi có "agreed to stop", số PID, `--force`, và không nói "did not stop". Trả 409 ⇒ câu từ chối, không nói "agreed to stop". Đóng một Desktop Commander giả không chịu thoát ⇒ mất ít nhất `CLOSE_GRACE`, và hạn thoát ít nhất gấp đôi tổng thời gian đóng **đo được** với `LEAVE_LIMIT`. Hạn chờ câu trả lời dài hơn `DRAIN_LIMIT` ít nhất 10 giây | Hạn thoát là 10 giây; hạn quên phần đóng Desktop Commander; không chờ, ở hàm và ở bản thật; bỏ qua hạn được truyền; hết hạn coi như xong; hết hạn mà nói là bị từ chối; không nêu cách làm tiếp; bị từ chối mà nói là đang thoát; hạn câu trả lời bằng 30 giây; trên Linux, tính zombie là còn chạy; tính `Z` là đã hết mà không xét số luồng; đòi số luồng bằng 0; ở hàm thuần: coi có mã thoát là đã hết; coi không đọc được tên là đã hết; coi không đọc được mã thoát là đang thoát; không được chờ mà vẫn coi là còn chạy; trên Windows, `is_ours` không nhận tên rỗng |

G1–G15 và G17 chạy trên cả hai nền, trừ nhánh ghi rõ Linux ở G3 và G5. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Ba đột biến của G16, và đột biến `is_ours` của G21, chạy trên Windows.

### 6.5. Quét tĩnh của G18

Lệnh, chỉ xét phần mã trước ca: `sed '/^mod tests {/,$d' <supervisor> | rg -n '<mẫu>'`. Cột nền đo trên `c423bf06`, cột sau đo trên bản thử, cùng lúc 18:53Z 24-12-2026; cột sau đếm lại lúc 19:45Z, không đổi. Đơn vị là dòng khớp.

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
| `\bEXIT_WAIT\b` | 0 | 2 | định nghĩa; lời gọi `stop_bridge` trong bản thật |

Thêm một phép quét về **thứ tự**, vì khe ở §2.10 chỉ dài vài chục mili giây nên ca chạy thật không bắt chắc chắn được khi thứ tự bị đảo. Mẫu `(QueryFullProcessImageName|GetExitCodeProcess|WaitForSingleObject)W?\(h, ` phải ra đúng ba dòng, đúng thứ tự: tên, mã thoát, đã kết thúc chưa. Nền có hai dòng, mã thoát đứng trước tên. Bản thử đạt (22:10Z 24-12-2026).

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương là `\bwrite_state\(`, `fs::rename\(` và `run_with_timeout\(`; (b) mẫu là tên hàm, không bị ngắt dòng; ở phép quét thứ tự, một lời gọi bị ngắt dòng làm thiếu dòng khớp và phép quét đỏ, tức sai về phía an toàn; (c) một tệp; (d), (e) không áp dụng.

### 6.6. Cách chạy

- **CI:** `dkmt-bin.yml` chạy `build-release.sh --check` trên Ubuntu; `cargo +1.83.0 test --locked` cho hai crate và `test_dkmt.py` trên Ubuntu và Windows. Runner Windows không có `devtunnel` và không có host nào; ca mới không cần cả hai (§6.1). CI không chạy đột biến.
- **Đột biến:** một chương trình trong `ops/specs/dkmt-hostd-ghi-trang-thai-3/` áp từng đột biến của §6.2 tới §6.5 lên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Dòng cuối in số đột biến đạt trên tổng số. Nó nằm ngoài skill nên không thuộc `write_set` của mã.
- **Tệp test cho Windows:** một lệnh dựng trên Linux cho cả SHA nền lẫn SHA ứng viên, mỗi SHA một thư mục, mỗi SHA hai crate: `cargo +1.83.0 test --locked --no-run --target x86_64-pc-windows-gnu`, rồi `x86_64-w64-mingw32-strip`. Ghi `sha256` ngay sau khi dựng.
- **Dựng `bin/`:** `scripts/build-release.sh`, cần docker và mạng. Máy đi qua proxy thì truyền qua `DKMT_DOCKER_ARGS`.

### 6.7. Trên ASUS và DESKTOP

1. **Trọn bộ ca.** Trên từng máy chạy `ops/specs/dkmt-hostd-ghi-trang-thai-3/chay.py` một lần: kiểm băm hai tệp test, lấy danh sách ca, rồi chạy xen kẽ hai crate, mỗi crate mười lượt, mỗi lượt trọn bộ ca. **Chính chương trình ấy chấm, ngay trong lúc chạy**; không có bước đọc lại nhật ký. Một lượt sạch khi mã thoát là 0, dòng cuối của stdout là đúng một dòng tổng của libtest với `0 failed; 0 ignored; 0 measured; 0 filtered out`, và số ca đạt bằng số ca trong danh sách. stderr ghi ra tệp riêng, không dùng để chấm, vì có ca cố ý làm luồng phụ hoảng loạn.
2. **Một ca đỏ bất kỳ, ở tệp nào cũng vậy, là không đạt.** Không so với nền, không có ca được miễn, không chạy thêm cho tới khi xanh. Tìm nguyên nhân rồi sửa: lỗi trong ba tệp nguồn của packet thì sửa ở đây; lỗi ở tệp ngoài `write_set` thì sửa ở một packet riêng trên `master` trước. Sửa xong là SHA mới, và lượt đo mới từ đầu.
3. **Bị ngắt giữa chừng** (mất khoá máy, máy ngủ): đọc câu đầu của `KET-QUA.txt`. Tệp ấy ghi CHƯA ĐO từ trước lượt đầu, đổi thành KHÔNG ĐẠT ngay khi libtest in một ca đỏ hoặc khi một lượt sai ở mục 1, và chỉ thành ĐẠT khi mọi lượt đã xong. CHƯA ĐO thì chạy lại trọn lệnh trong thư mục mới, giữ thư mục cũ. KHÔNG ĐẠT thì theo mục 2.
4. **Host thật.** Host riêng, có tệp trạng thái, thư mục người dùng và cổng khác host đang dùng. Thử §2.9 một lần. Rồi dừng và mở lại trên cùng cổng chín lần: không kết nối, kết nối rảnh, kết nối gửi dở, mỗi loại ba lần. Đo từ câu trả lời của `/shutdown` tới lúc PID hết. Lần nào quá 10,5 giây, tức nửa hạn chờ 21 giây ở §2.10, là không đạt và phải xét lại hạn ấy.
5. Đột biến của G16 và đột biến `is_ours` của G21 chạy trên một trong hai máy.

Phép đo làm mục 1 đỏ: bất kỳ đột biến nào ở §6.4 có ca chạy trên Windows; ở bản thử là các đột biến "trên Windows" ở bảng §1. Phép đo làm `chay.py` sai: `chay.py --tu-kiem` dựng 14 chương trình test giả, đặt lần lượt vào từng crate trong hai crate. Một cái sạch; mười ba cái kia: không ca nào chạy, danh sách rỗng, danh sách thoát lỗi, mã thoát khác 0 dù dòng tổng xanh, chết giữa chừng, thiếu dòng tổng, lọc bớt ca, bỏ qua ca, có ca đo tốc độ, đỏ, đỏ rồi cùng tên ca ấy lại xanh, đỏ rồi treo, treo; hai loại sau thì chính `chay.py` bị tắt giữa chừng (28/28, 23:58Z 24-12-2026). Mười đột biến của phần chấm: tám cái làm `--tu-kiem` đỏ; hai cái không đổi hành vi, vì số ca đạt đã phải bằng danh sách.

**Quan hệ với `ADR-0060` M3.** M3 (a) đòi thêm một lượt trên SHA nền; lượt ấy chỉ dùng để tính "tập ca đỏ trên ứng viên nằm trong tập đỏ trên nền" ở M3 (b). Ở đây ứng viên phải có tập đỏ **rỗng**, và tập rỗng nằm trong mọi tập. Vẫn chạy đủ lượt nền cho đúng chữ của M3 (a): cùng `chay.py`, số lượt là 1, trên cùng máy, tệp test dựng trong cùng lệnh dựng (§6.6), kết quả ở một thư mục riêng. Kết quả của lượt nền không được dùng để miễn ca nào.

## 7. nang_tran

Vượt cả hai trần của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: **số tệp**: bốn trong bảy tệp là `bin/`, do máy sinh, và CI bắt phải đổi cùng nguồn. **Số dòng**: bản thử thêm 2122 dòng, cộng 5 dòng băm, là 2127; chừa 73 dòng cho phần sửa khi chạy thật và lúc review mã. Khoảng 64% là ca kiểm thử. Khó tách: các nơi ghi cùng một tệp, và khi một nơi còn ghi kiểu cũ thì nơi ấy vẫn đè mất dữ liệu của những nơi đã sửa.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 7 tệp, 2200 dòng thêm. Tệp nhị phân không có số dòng.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4, tính cả §10. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.

## 9. pham_vi_e

Chạm E4: kết quả của packet sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

Từ packet `dkmt-hostd-ghi-trang-thai-2` (#1874), đếm theo `ops/specs/dkmt-hostd-ghi-trang-thai-2/review/verdict_lop/`, tính cả hai lần mỗi lớp mà packet ấy thừa kế từ #1871. Theo `ADR-0069` Q3 mục 2, lớp nào đã có từ hai lần trở lên thì ở packet này được tính là đã xuất hiện **đúng hai lần**.

| `class_slug` | Số lần ở packet cũ, tính cả thừa kế | Tính ở đây |
|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | 4 | 2 |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | 5 (F15 ở lượt 4), dừng cứng | 2 |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | 2 | 2 |
| `tuan-thu-trinh-bay-dac-ta` | 3 (F27 ở lượt 4) | 2 |

Mỗi lần một lớp ở bảng này xuất hiện trong một lượt `changes_requested` của packet này đều cần một mục sổ `xet_lai_cach_lam`; lần thứ năm là dừng cứng (`ADR-0069` Q4). Tới nay lượt 1 và lượt 2 đều `changes_requested`, và cả `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` lẫn `tuan-thu-trinh-bay-dac-ta` đều có mặt ở cả hai, nên mỗi lớp đã có bốn lần. r3 là bản cuối: lượt 3 còn `changes_requested` thì packet này dừng.

Xét lại cách làm sau lượt 2: `so-do.py` của #1874 rồi `cham.py` của r2 đều là chương trình đọc lại nhật ký chữ, và lần nào cũng còn một dạng nhật ký đọc sai. r3 bỏ hẳn bước đọc lại: chương trình chạy giữ mã thoát và dòng tổng của chính tiến trình nó vừa chờ xong.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Bản thử hiện tại chưa chạy trên DESKTOP, vì host ở đó đang hỏng (từ 18:49Z 24-12-2026, Desktop Commander mất tệp). Trên ASUS chưa thử với host thật. Mã r4 của #1874, chưa có phần sửa của #1900, chạy mười lượt ở đó lúc 19:44Z tới 19:50Z 24-12-2026: không ca nào của `supervisor.rs` đỏ; ba lượt đỏ đều ở `a_stuck_direct_write_blocks_only_its_file`, ca mà #1900 sửa.
- **G2 đỏ một lần trên DESKTOP, chưa rõ nguyên nhân**, ở bản thử đầu tiên của #1871. Hai khả năng, đều chưa chứng minh: ca cũ dùng lại một tên vừa xoá mà không thử lại; hoặc tệp khoá còn lại vì chương trình khác đang mở nó đúng lúc nhả khoá, trong khi ca cũ chỉ chờ 100 mili giây. Hai tệp chạy riêng `ep-g2-r1.exe` và `ep-g2-r2.exe`, dựng từ ca cũ và ca mới, ép cả hai tình huống. Trên DESKTOP (08:11Z tới 08:13Z 24-12-2026), **cả hai bản đều không đỏ**: mỗi bản 0/50 khi không ai mở tệp khoá, 0/50 khi có chương trình mở mà cho phép xoá, 0/4 khi mở mà không cho phép xoá, 0/50 khi máy bận. Nên hai khả năng ấy chưa được xác nhận, và nguyên nhân vẫn mở. Đo kèm: tạo lại tên vừa xoá chỉ lỗi khi tệp bị xoá theo kiểu cũ của Windows (30/30 lần từ chối quyền), không lỗi khi xoá bằng `remove_file` (0/30); ở cả hai trường hợp `FileLock` đều lấy được khoá, lâu nhất 64 ms.
- **Tệp khoá còn lại sau khi nhả.** Suy từ đọc mã osutil ở `c423bf06`, chưa thấy trên máy thật. Lỗi xoá tệp vẫn bị bỏ qua, và nay có hai tệp:
  - `.lock` còn lại ⇒ lệnh kế tiếp chờ tới khi nó quá 15 giây rồi chạy bình thường, vì hạn chờ là 20 giây. Chậm, không mất dữ liệu;
  - `.lock.gd` còn lại (chương trình khác đang mở nó, hoặc tiến trình thoát đúng lúc nhả khoá) ⇒ lệnh kế tiếp vẫn chạy nhưng không nhả được khoá, và **mọi lệnh ghi sau đó lỗi** cho tới khi có người xoá tệp ấy. Lỗi nêu tên tệp. Cách hoạt động này đến từ #1873; packet này chỉ làm thông báo lộ ra và giảm số lần lấy khoá. Có nên cho nó tự lành hay không là câu hỏi cho #1873, không sửa ở đây (§4).
- Thời gian `whoami` và `icacls` trên DESKTOP là 29 ms và 26 ms (02:56Z 24-12-2026). ASUS chưa đo; máy này hay chậm. Quá 5 giây thì lệnh ghi trả lỗi.
- Runner Windows của GitHub chưa chạy ca mới nào, kể cả G16.
- `cargo test` không bật tối ưu; tốc độ trên runner chậm chưa đo.
- Nhánh không có quyền `SYNCHRONIZE` ở §2.10 chỉ có ca ở hàm thuần: chưa dựng được một `node` như thế.
- **Một ca của `test_dkmt.py` có thể đỏ do tranh cổng.** `py:dead_port` đỏ một lần (1680/1681, 18:03Z 24-12-2026) rồi đạt ở các lượt sau. Ca ấy đóng một cổng rồi coi cổng là trống, trong khi các ca khác đang chạy song song; lượt đỏ nhận đúng câu trả lời của một host giả khác. Tệp test ấy không đổi so với nền, và ca này thử bản Python, không chạy `dkmt-hostd`. Đây là suy luận từ mã và từ nội dung lượt đỏ; chưa dựng lại được trên nền.
- Hạn 21 giây với host thật mới đo trên DESKTOP. ASUS đo lúc nghiệm thu (§6.7 mục 4).

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

packet_id: dkmt-tu-choi-doc-than
revision: 2

# dkmt-tu-choi-doc-than r2 — host đọc nốt thân yêu cầu bị từ chối, có giới hạn, rồi mới đóng

- `packet_issue`: #2249.
- `nguon_cap_viec`: chủ kho nhắn ngày 01-01-2027: "Soạn đặc tả cho #2249: dkmt-hostd đọc nốt thân yêu cầu có giới hạn trước khi đóng, ở mọi nhánh từ chối sớm. Codex review tới khi approve trong trần ADR-0069, rồi trình tôi duyệt băm. Chưa cấp lease, chưa thi công." Không thuộc Mission nào, nên chủ kho duyệt băm (E2).
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py`).
- `nen_do`: `af10b8cc5de743a3cf2b470a6de3b00ddf4a711d` (`origin/master`, đo 04:52Z 01-01-2027, sau khi PR #2212 merge). `http_server.rs` ở đây giống hệt ở `260a1af`, nền của các lượt review trước.
- `executor` đề xuất: `google_antigravity`. `reviewer`: Codex. Chủ kho chốt khi cấp lease (E2).

r2 thay r1; cả hai chưa từng đóng băng hay đẩy. Sau lượt review 3, r2 đổi cách làm vì hai lớp lỗi về số byte và thời hạn đã gặp ở ba lượt (mục sổ `xet_lai_cach_lam` trên #2249):
- Trước đây bản sửa có năm chỗ gọi, hàm đọc bỏ tự tính độ dài bên trong, và executor được viết khác. Ca kiểm qua mạng vì vậy phải chặn vô số cách viết sai.
- Nay cả năm nhánh đi qua một chỗ gọi, độ dài do một hàm thuần tính, và **bản vá kèm theo là bản phải dùng**. Ca kiểm giữ hành vi của đúng bản ấy về sau.

Verdict các lượt ở `ops/specs/dkmt-tu-choi-doc-than/review/`.

Đường dẫn tính từ `.agents/skills/dieu-khien-may-tinh/`. "Host" là `dkmt-hostd`. Trừ khi ghi khác, mọi số đo là trên Linux, Rust 1.83.0, máy 4 nhân, qua loopback.

## 1. Lỗi

`handle_http_connection` có năm chỗ từ chối ngay sau phần đầu, trả lời rồi đóng mà chưa đọc thân:

| chỗ | mã | khi nào |
|---|---|---|
| C1 | 403 | header `Host` không được phép |
| C2 | 403 | có header `Origin` |
| C3 | 401 | sai khoá |
| C4 | 415 | `POST /mcp` không phải JSON |
| C5 | 404 | đường dẫn khác |

Ba chỗ khác đã xử lý bằng `drain_briefly`: thân `/mcp` không đọc được (400, 413, 415), thân `/shutdown` hỏng, và `refuse_busy`.

**Đo được** ở C3, 04:12Z 01-01-2027, mỗi ô 40 yêu cầu `POST /mcp` sai khoá. Con số là số kết nối mà `SO_ERROR` phía máy gọi khác 0 sau khi gửi thân (giá trị gặp phải luôn là `Broken pipe`); bản gốc và bản vá ở mục 3:

| thân gửi sau phần đầu | bản gốc | bản vá (04:50Z) |
|---|---|---|
| 5 ms | 40/40 | 0/40 |
| 50 ms | 40/40 | 0/40 |

Trong phép đo này máy gọi vẫn đọc được mã 401 ở mọi yêu cầu.

**Đã thấy trên CI**: ca `hostd:an_emptied_secret_is_replaced` đỏ một lần trên Windows với `WinError 10053` (run 53083558723); cùng nội dung `.agents/` đạt ở run 53075765840.

**Suy luận, chưa đo**: thân tới sau lúc host đóng làm hệ điều hành của host huỷ kết nối, và trên Windows việc ấy có thể xoá câu trả lời máy gọi chưa kịp đọc. Đây là cách giải thích khớp nhất với lần đỏ trên.

## 2. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Ở cả năm chỗ C1 tới C5, host gửi trọn câu trả lời trước, rồi đọc bỏ thân, rồi mới đóng. Câu trả lời giữ nguyên dòng trạng thái, header và thân. | `rust/dkmt-hostd/src/http_server.rs` |
| M2 | Khi thân chưa đủ và máy gọi chưa hết gửi, host đóng sau 1 giây kể từ lúc trả lời xong, dù phần đầu đã tới nhanh hay chậm. Số byte phải lấy theo bảng ở mục 3. Đo trên loopback, mốc đóng nằm trong khoảng 1,0 tới dưới 1,2 giây. | như trên |
| M3 | Không chờ thừa: đủ byte, hoặc máy gọi đã hết gửi, thì đóng ngay. Đo trên loopback là dưới 0,2 giây. | như trên |
| M4 | Ba ca Rust khoá M1, M2, M3 và bảng ở mục 3, chạy được trên Linux và Windows. | như trên |
| M5 | `bin/` dựng lại khớp nguồn. | bốn tệp `bin/` ở mục 6 |

## 3. Cách làm

Số byte thân phải đọc bỏ. Xét từ trên xuống, dừng ở dòng đầu tiên khớp; `max` là `max_body_bytes`:

| thứ tự | phần đầu của yêu cầu | đóng khi đã lấy | hoặc khi |
|---|---|---|---|
| 1 | có `Transfer-Encoding` với bất kỳ giá trị nào, dù có `Content-Length` hay không | `max` byte | máy gọi hết gửi (EOF) |
| 2 | `Content-Length` là số `n` | `min(n, max)` byte | EOF |
| 3 | `Content-Length` không phải số | `max` byte | EOF |
| 4 | không có cả hai | 0 byte, tức đóng ngay | |

- Đếm byte thô sau phần đầu, không giải mã chunked. Byte đã nằm sẵn trong bộ đệm đọc cùng phần đầu cũng được tính.
- Ngoài `max` và độ dài khai, không có giới hạn byte nào khác, và không header nào khác làm đổi số byte. `Connection: close` cũng vậy.
- Không lấy quá số byte ấy khỏi bộ đọc. Byte mà `BufReader` tự đọc trước từ socket thì không tính là đã lấy.
- Mọi dòng đều dừng khi hết 1 giây. Đó là một mốc chung cho cả yêu cầu: nhận thêm byte không làm mốc lùi lại.

**Cái giá của 1 giây.** Máy gọi không gửi nốt thân sẽ giữ chỗ kết nối lâu hơn hôm nay tối đa 1 giây, kể cả khi chưa có khoá (C1, C2, C3). Khoảng này cộng thêm vào các khoảng chờ đã có, vốn nối tiếp nhau: tối đa 10 giây tới byte đầu tiên, rồi tối đa 10 giây cho phần đầu (`HEADER_TIMEOUT` tính hai lần trong `read_head`), rồi thời gian gửi câu trả lời. Chấp nhận mức tăng vì nó có trần và nhỏ so với hai khoảng chờ trước nó. Hạn phải dưới `LEAVE_LIMIT` (2 giây), là thời gian host chờ các kết nối đang mở khi tắt. Yêu cầu hợp lệ không đi qua đường này.

Không dùng thẳng `drain_briefly`: hàm ấy luôn đợi EOF hoặc hết 400 ms, kể cả khi yêu cầu không có thân, nên trái M3.

**Bản vá phải dùng**: `ops/specs/dkmt-tu-choi-doc-than/ban-va-r2.patch`, SHA-256 `7577d42cbb469e5a2e2175574715a28287e88eb3a265204bcb501088ad8f33aa`, áp bằng `git apply --unidiff-zero`. Ba phần của nó:
- `early_refusal(head, cfg)`: trả mã và thông báo nếu yêu cầu rơi vào C1 tới C5, theo đúng thứ tự xét hiện nay. `handle_http_connection` gọi nó một lần, trả lời, rồi gọi hàm đọc bỏ ở một chỗ duy nhất.
- `refused_body_len(transfer_encoding, content_length, max)`: hàm thuần, là bảng trên.
- `drain_refused(reader, left)`: đặt mốc 1 giây lúc được gọi, tức sau khi trả lời xong, rồi lấy tối đa `left` byte.

Executor áp nguyên bản vá rồi dựng `bin/`. Không áp được, hoặc thấy phải sửa khác đi, thì dừng và báo; đó là một revision mới, không phải chỗ để tự sửa.

## 4. `nghiem_thu`

Ba ca nằm sẵn trong bản vá, ở `mod tests` của `http_server.rs`.

**Ca A6** gọi thẳng hai hàm mới. Với `refused_body_len`, nó so cả bốn dòng của bảng mục 3, gồm độ dài bằng và quá `max` một đơn vị, số quá lớn, số âm, chuỗi rỗng. Với `drain_refused`, nó gửi `left` byte kèm ngay sau đó chữ `next`, với `left` là 0, 9, 16 384 và 70 000, rồi đòi bộ đọc còn đúng `next`. Lấy thừa hay thiếu một byte đều đỏ.

**Ca A1 và A2** gọi thẳng `handle_http_connection` qua kết nối loopback thật, chạy tích của bốn chiều: **chỗ từ chối × kiểu khai độ dài × có hay không có `Connection: close` × cách máy gọi cư xử**.

Chiều 1 là C1 tới C5. Chiều 2, mười kiểu; `L` là số byte host phải lấy:

| mã | header độ dài | `max_body_bytes` | `L` |
|---|---|---|---|
| T1 | không có | 100 000 | 0 |
| T2 | `Content-Length: 0` | 100 000 | 0 |
| T3 | `Content-Length: 9` | 100 000 | 9 |
| T4 | `Content-Length: 70000` (lớn hơn bộ đệm đọc 64 KiB) | 100 000 | 70 000 |
| T5 | `Content-Length: 100001` | 100 000 | 100 000 |
| T6 | `Content-Length: 16777217` | 16 777 216 (mặc định) | 16 777 216 |
| T7 | `Content-Length: ?` | 100 000 | 100 000 |
| T8 | `Transfer-Encoding: chunked` | 100 000 | 100 000 |
| T9 | `Transfer-Encoding: chunked` và `Content-Length: 0` | 100 000 | 100 000 |
| T10 | `Transfer-Encoding: gzip` và `Content-Length: 9` | 100 000 | 100 000 |

Chiều 3 là có hay không có `Connection: close`. Chiều 4, năm cách cư xử. Với T1 và T2, cách nào cũng thành không gửi thân và host phải đóng ngay:

| ca | cách | các bước | host phải đóng |
|---|---|---|---|
| A1 | gửi liền | cả `L` byte đi cùng phần đầu | ngay |
| A1 | chia đợt | 4 byte cùng phần đầu; nhận câu trả lời; còn mở; gửi tới `L - 1`; còn mở; gửi 1 | ngay |
| A1 | hết sớm | 4 byte cùng phần đầu; nhận câu trả lời; còn mở; gửi 1; còn mở; đóng chiều gửi | ngay |
| A2 | im lặng | gửi phần đầu trừ dòng trống cuối; đợi 300 ms; gửi dòng trống | sau hạn |
| A2 | nhỏ giọt, trừ T3 | phần đầu tới chậm như trên, 4 byte đi cùng dòng trống; rồi 1 byte mỗi 50 ms | sau hạn |

- **Còn mở**: đợi 100 ms rồi đọc không chặn phải ra `WouldBlock`.
- **Ngay**: dưới 200 ms kể từ bước cuối. **Sau hạn**: từ 1000 ms kể từ ngay trước lúc gửi dòng trống cuối, và dưới 1200 ms kể từ lúc nhận xong câu trả lời. Cận dưới không lấy mốc ở lúc nhận câu trả lời, vì máy gọi có thể nhận muộn hơn lúc host trả lời xong và ca sẽ đỏ oan; trước dòng trống ấy host chưa thể trả lời, nên hạn đặt sớm hơn phần đầu vẫn bị bắt nhờ 300 ms. Các ngưỡng viết thẳng trong ca, không lấy từ hằng của mã, và không tính thời gian dựng kết nối.
- **Đóng**: máy gọi đọc ra EOF, không có thêm byte nào sau câu trả lời, `take_error` rỗng. Riêng nhỏ giọt được phép gặp kết nối bị huỷ, vì byte cuối có thể tới sau hạn.
- **Câu trả lời**: ở mọi tổ hợp, dòng trạng thái và toàn bộ header khớp từng chữ, thân khớp giá trị JSON, với giá trị của `nen_do` viết sẵn trong ca. Một nửa số tổ hợp chạy với `compression` bật và có `X-DKMT-Challenge`, nửa kia thì không, nên ca thấy cả hai dạng của `Accept-Encoding`, `Vary` và `X-DKMT-Proof`. C1 không có `X-DKMT-Proof` vì `Host` sai. Tên máy lấy từ bridge giả, cổng lấy từ kết nối, proof tính bằng `port_proof`.

Ở A1 và A2, mỗi tổ hợp được thử tối đa ba lần và đạt nếu một lần đạt trọn, để máy bận không làm đỏ oan. Cái giá: lỗi chỉ thỉnh thoảng mới xảy ra có thể lọt. Sai lệch nhỏ hơn các ngưỡng trên không tính là lỗi.

| mã | mục tiêu | kết quả phải có | thứ làm nó đỏ | lúc chạy (`ADR-0072`) |
|---|---|---|---|---|
| A1 | M1, M3, M4 | `a_refusal_takes_the_late_body_before_closing` đạt | mọi đột biến nhóm D1, D4, D5, và nhóm D2 trừ cái lấy quá ở khối cuối | Q1 bước 1, tại máy, mỗi vòng vá |
| A2 | M1, M2, M4 | `a_refusal_waits_no_longer_than_it_must` đạt | mọi đột biến nhóm D3 | như A1 |
| A6 | M1, M4 | `a_refusal_reads_what_the_head_allows_and_no_more` đạt | đột biến lấy quá ở khối cuối, và phần lớn nhóm D2 | như A1 |
| A7 | M1, M2, M3 | sau khi áp bản vá lên `nen_do`, SHA-256 của `http_server.rs` là `fadd82dcf3c4dea1124f09fff32a07dbb7097a06004f77e6b39443762f9c1cc6`. Nếu `master` đã đổi tệp này thì thay bằng: `git diff` của tệp so với nền mới có đúng các dòng thêm và bớt của bản vá | sửa bất kỳ dòng nào khác bản vá | trước khi xin review |
| A3 | M4 | `python3 ops/specs/dkmt-tu-choi-doc-than/dot_bien.py <thư mục rust> <thư mục trống>`: từng đột biến dưới đây làm một ca trong A1, A2, A6 đỏ bằng `panicked` trong chính ca đó (lỗi biên dịch không tính); bản gốc đạt trước và sau | một đột biến sống, hoặc chết vì lý do khác | Q1 bước 1, trước khi xin review; đổi `http_server.rs` thì chạy lại |
| A4 | M1, M4 | `cargo +1.83.0 test --locked` của hai crate đạt; rồi `cargo +1.83.0 build --locked --manifest-path rust/dkmt-hostd/Cargo.toml`, không đặt `CARGO_TARGET_DIR`; rồi `python scripts/test_dkmt.py` đạt; `scripts/test_dkmt.py` không có trong diff | một ca đỏ; nới ca `hostd:an_emptied_secret_is_replaced`; hoặc bỏ bước `build`, vì trên Linux bộ ca lấy `rust/dkmt-hostd/target/debug/dkmt-hostd`, mà `cargo test` không dựng lại tệp ấy | tại máy ở Q1 bước 3, sau approve, trước khi đẩy; rồi workflow `dkmt (bin và test)` chạy lại trên Linux và Windows khi có PR, là điều kiện merge chứ không phải điều kiện đẩy |
| A5 | M5 | `bash scripts/build-release.sh --check` in `bin/ matches its sources` | sửa nguồn mà không dựng lại | commit có `bin/` mới nằm trong SHA đưa review; chạy lại ở Q1 bước 3 |

Mã nền chỉ chạy cho ca đỏ, theo Q3 của `ADR-0072`. Riêng nghĩa vụ Windows của `ADR-0060` M3 đòi hai lượt, nền và ứng viên, trên máy Windows của chủ kho; nó tách khỏi CI Windows ở A4 và chạy trước merge.

Đột biến của A3, 42 cái trong năm nhóm, đều có trong `dot_bien.py`:
- **D1, chỗ gọi (7):** bỏ đọc ở từng chỗ C1 tới C5; bỏ đọc khi có `Connection: close`; bỏ đọc khi không có.
- **D2, số byte (16):** chỉ đọc một lần; bỏ qua byte trong bộ đệm; đọc thiếu một byte; lấy quá giới hạn ở khối cuối; bỏ `max` khi biết độ dài; bỏ `max` khi không rõ độ dài; coi `Content-Length` hỏng là 0; bỏ xét `Transfer-Encoding`; chỉ xét `Transfer-Encoding` khi là `chunked`; ưu tiên `Content-Length` hơn `Transfer-Encoding`; có cả hai header thì bỏ `max`; có cả hai header thì dừng ở 16 byte; không khai độ dài mà vẫn chờ; `Content-Length: 0` mà vẫn chờ; thêm trần 64 KiB; thêm trần 8 MiB.
- **D3, thời gian (9):** hạn 200 ms; 900 ms; 1200 ms; 1500 ms; 10 giây; hạn 400 ms riêng khi `Content-Length` hỏng; tính lại hạn ở mỗi lần đọc; đặt hạn trước khi đọc phần đầu; gửi thêm một byte sau câu trả lời khi đang đọc bỏ thân nhỏ giọt.
- **D4, chờ thừa (5):** đủ byte vẫn đợi EOF; EOF mà không dừng; chờ thêm 250 ms khi không khai độ dài; giữ kết nối thêm 300 ms ở riêng C5; dùng thẳng `drain_briefly`.
- **D5, câu trả lời (5):** ở riêng C5: đổi thông báo; đổi `Connection: close` thành `keep-alive`; bỏ `Accept-Encoding` và `Vary`; bỏ `X-DKMT-Proof`. Ở riêng C4: trả lời theo dạng của các chỗ khác.

Đã đo trên bản vá, 04:49Z tới 04:54Z 01-01-2027:
- Ba ca đạt, mất khoảng 3 giây.
- Cả 42 đột biến trên, và một cái thêm (đọc thân trước rồi mới trả lời ở C5), đều làm ít nhất một ca đỏ bằng `panicked`. Bản vá gốc đạt.
- Chạy lặp 64 lần với 8 tiến trình song song và 4 tiến trình chiếm CPU: 64/64 đạt.
- Trọn bộ ca Rust của `dkmt-hostd`: 83 đạt, 1 đỏ là `a_move_replaces_what_was_compared`, ca đỏ sẵn nêu ở mục 5.
- Hạn đọc của socket trên máy ASUS (Windows NT 10.0.26300, 04:35Z): đặt 300 ms hết sau 311 ms, đặt 1000 ms hết sau 1011 ms ở cả hai lần. Ngưỡng 1200 ms vì vậy còn chỗ trên Windows.

## 5. `chua_do_duoc`

- Chưa tái hiện `WinError 10053` trên Windows, và log của run đỏ không cho biết ca hỏng ở dòng nào. Việc bản sửa chấm dứt lần đỏ ấy là suy luận. CI Windows xanh một lần không chứng minh hết chập chờn.
- Chưa bắt gói tin, nên mục 1 chỉ nói về `SO_ERROR`.
- Ba ca mới chưa chạy trên Windows. Người đo: CI của PR (A4) và lượt M3.
- Chưa dựng `bin/` với bản vá (A5).
- Trọn `test_dkmt.py` trong container soạn đặc tả, 04:56Z 01-01-2027, host dựng từ nguồn: nền và bản vá đều 2165/2167. `docs:one_entry_point` đỏ ở cả hai vì cây thử chỉ chép thư mục skill, thiếu `.claude/`. `bin:matches_its_sums` đỏ ở nền vì thiếu `.github/`, ở bản vá vì `bin/` chưa dựng lại. Vậy A4 và A5 chưa đạt trọn ở đâu cả; executor đo trên checkout đủ.
- Ca `hostd:an_emptied_secret_is_replaced`, `hostd:one_life:start:marks` và `hostd:one_life:start:empty` từng đỏ trong container này lúc 04:05Z tới 04:12Z trên nền `260a1af`, hai ca đầu đỏ cả ở bản gốc; lúc 04:55Z trên `nen_do` thì cả 49 ca `hostd:` đạt ở nền lẫn bản vá. Chưa tìm nguyên nhân khác nhau. Ca Rust `a_move_replaces_what_was_compared` vẫn đỏ ở cả hai bên trong container này.
- Thân lớn hơn `max`, hoặc tới muộn hơn 1 giây, vẫn có thể gặp đóng đột ngột. Đó là hệ quả chủ ý của giới hạn.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
2. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
3. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`

Hai tệp `dkmt-router` đổi theo vì mã bản dựng lấy từ băm của toàn bộ nguồn Rust. Bản vá thêm 248 dòng, bỏ 17 dòng ở tệp 1 (đo 04:53Z 01-01-2027); cùng `SHA256SUMS` vẫn dưới trần của `ADR-0053`.

Không lease nào còn hạn trên năm tệp này (quét 04:52Z 01-01-2027). PR #2214 đang mở cũng đổi `bin/`, không đổi `http_server.rs`: PR nào merge sau thì hoà `master` rồi dựng lại `bin/`. Quét lại lease ngay trước khi cấp.

## 7. `ngoai_pham_vi`

- `drain_briefly` và ba chỗ đang dùng nó.
- Phần đầu sai dạng hay quá hạn: host đóng mà không trả lời, như hôm nay.
- Yêu cầu hợp lệ kèm thân mà nhánh không đọc, ví dụ `GET /health` có `Content-Length`.
- Host bản Node (`scripts/mcp-devtunnel-server.mjs`) và cách máy gọi xử lý khi mất kết nối.
- Cài lên máy thật: hỏi chủ kho sau khi merge (E4).

## 8. `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua`

- Trần và luật lớp lặp: `ADR-0069` Q2, Q3, Q4, Q6. Trần kích thước: `ADR-0053`.
- `pham_vi_e`: không chạm E4 (không cài, không chạm host đang chạy; ca chỉ dùng loopback và thư mục tạm), không chạm E5.
- `hinh_dang_ke_thua`: `khong_ap_dung`, không phải packet khắc phục.

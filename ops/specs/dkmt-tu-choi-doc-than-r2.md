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
- `nen_do`: `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` (`origin/master`, đo 04:00Z 01-01-2027).
- `executor` đề xuất: `google_antigravity`. `reviewer`: Codex. Chủ kho chốt khi cấp lease (E2).

r2 thay r1 (chưa từng đóng băng hay đẩy). Khác r1: hai ca kiểm chạy theo ma trận đủ tổ hợp thay cho danh sách viết tay; ngưỡng thời gian ghi ngay ở mục tiêu; sửa phần thời gian giữ chỗ; thêm bước dựng host ở A4. Verdict hai lượt của r1 ở `ops/specs/dkmt-tu-choi-doc-than/review/`.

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

**Đo được** ở C3, 04:12Z 01-01-2027, mỗi ô 40 yêu cầu `POST /mcp` sai khoá. Con số là số kết nối mà `SO_ERROR` phía máy gọi khác 0 sau khi gửi thân (giá trị gặp phải luôn là `Broken pipe`); bản gốc và bản thử ở mục 3:

| thân gửi sau phần đầu | bản gốc | bản thử |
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
| M2 | Khi thân chưa đủ và máy gọi chưa hết gửi, host đóng sau 1 giây kể từ lúc trả lời xong. Số byte phải lấy theo bảng ở mục 3. Đo trên loopback, mốc đóng nằm trong khoảng 1,0 tới dưới 1,2 giây. | như trên |
| M3 | Không chờ thừa: đủ byte, hoặc máy gọi đã hết gửi, thì đóng ngay. Đo trên loopback là dưới 0,2 giây. | như trên |
| M4 | Hai ca Rust khoá M1, M2 và M3 ở mọi tổ hợp nêu tại mục 4, chạy được trên Linux và Windows. | như trên |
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
- Ngoài `max` và độ dài khai, không có giới hạn byte nào khác.
- Mọi dòng đều dừng khi hết 1 giây. Đó là một mốc chung cho cả yêu cầu: nhận thêm byte không làm mốc lùi lại.

**Cái giá của 1 giây.** Máy gọi không gửi nốt thân sẽ giữ chỗ kết nối lâu hơn hôm nay tối đa 1 giây, kể cả khi chưa có khoá (C1, C2, C3). Khoảng này cộng thêm vào các khoảng chờ đã có, vốn nối tiếp nhau: tối đa 10 giây tới byte đầu tiên, rồi tối đa 10 giây cho phần đầu (`HEADER_TIMEOUT` tính hai lần trong `read_head`), rồi thời gian gửi câu trả lời. Chấp nhận mức tăng vì nó có trần và nhỏ so với hai khoảng chờ trước nó. Hạn phải dưới `LEAVE_LIMIT` (2 giây), là thời gian host chờ các kết nối đang mở khi tắt. Yêu cầu hợp lệ không đi qua đường này.

Không dùng thẳng `drain_briefly`: hàm ấy luôn đợi EOF hoặc hết 400 ms, kể cả khi yêu cầu không có thân, nên trái M3.

Bản thử: `ops/specs/dkmt-tu-choi-doc-than/ban-thu-r2.patch`, SHA-256 `ca71e7b765a47c80f8b67ad1ef112206c6e3732d0be5e9b4b13d25f4bcd4ce10`, áp bằng `git apply --unidiff-zero`. Đây là tài liệu tham khảo; executor dùng lại hoặc viết khác. Thứ ràng buộc là mục 2, bảng trên và mục 4.

## 4. `nghiem_thu`

Hai ca nằm trong `mod tests` của `http_server.rs`, gọi thẳng `handle_http_connection` qua kết nối loopback thật. Chúng chạy tích của ba chiều: **chỗ từ chối × kiểu khai độ dài × cách máy gọi cư xử**.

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

Chiều 3, năm cách cư xử. Với T1 và T2, cách nào cũng thành không gửi thân và host phải đóng ngay:

| ca | cách | các bước | host phải đóng |
|---|---|---|---|
| A1 | gửi liền | cả `L` byte đi cùng phần đầu | ngay |
| A1 | chia đợt | 4 byte cùng phần đầu; nhận câu trả lời; còn mở; gửi tới `L - 1`; còn mở; gửi 1 | ngay |
| A1 | hết sớm | 4 byte cùng phần đầu; nhận câu trả lời; còn mở; gửi 1; còn mở; đóng chiều gửi | ngay |
| A2 | im lặng | chỉ gửi phần đầu | sau hạn |
| A2 | nhỏ giọt, trừ T3 | 4 byte cùng phần đầu, rồi 1 byte mỗi 50 ms | sau hạn |

- **Còn mở**: đợi 100 ms rồi đọc không chặn phải ra `WouldBlock`.
- **Ngay**: dưới 200 ms kể từ bước cuối. **Sau hạn**: từ 1000 ms kể từ lúc bắt đầu gửi yêu cầu, và dưới 1200 ms kể từ lúc nhận xong câu trả lời. Các ngưỡng viết thẳng trong ca, không lấy từ hằng của mã, và không tính thời gian dựng kết nối.
- **Đóng**: máy gọi đọc ra EOF, không có thêm byte nào sau câu trả lời, `take_error` rỗng. Riêng nhỏ giọt được phép gặp kết nối bị huỷ, vì byte cuối có thể tới sau hạn.
- **Câu trả lời**: ở mọi tổ hợp, dòng trạng thái và toàn bộ header khớp từng chữ, thân khớp giá trị JSON, với giá trị của `nen_do` viết sẵn trong ca. Một nửa số kiểu khai độ dài chạy với `compression` bật và có `X-DKMT-Challenge`, nửa kia thì không, nên ca thấy cả hai dạng của `Accept-Encoding`, `Vary` và `X-DKMT-Proof`. C1 không có `X-DKMT-Proof` vì `Host` sai. Tên máy lấy từ bridge giả, cổng lấy từ kết nối, proof tính bằng `port_proof`.

Mỗi tổ hợp được thử tối đa ba lần và đạt nếu một lần đạt trọn, để máy bận không làm đỏ oan. Cái giá: lỗi chỉ thỉnh thoảng mới xảy ra có thể lọt. Sai lệch nhỏ hơn các ngưỡng trên không tính là lỗi.

| mã | mục tiêu | kết quả phải có | thứ làm nó đỏ | lúc chạy (`ADR-0072`) |
|---|---|---|---|---|
| A1 | M1, M3, M4 | `a_refusal_takes_the_late_body_before_closing` đạt | mọi đột biến nhóm D1, D2, D4, D5 dưới đây | Q1 bước 1, tại máy, mỗi vòng vá |
| A2 | M1, M2, M4 | `a_refusal_waits_no_longer_than_it_must` đạt | mọi đột biến nhóm D3 | như A1 |
| A3 | M4 | từng đột biến dưới đây làm A1 hoặc A2 đỏ bằng `panicked` trong chính ca đó (lỗi biên dịch không tính); bản gốc đạt trước và sau | một đột biến sống, hoặc chết vì lý do khác | Q1 bước 1, trước khi xin review; đổi hàm đọc bỏ hay hai ca thì chạy lại |
| A4 | M1, M4 | `cargo +1.83.0 test --locked` của hai crate đạt; rồi `cargo +1.83.0 build --locked --manifest-path rust/dkmt-hostd/Cargo.toml`, không đặt `CARGO_TARGET_DIR`; rồi `python scripts/test_dkmt.py` đạt; `scripts/test_dkmt.py` không có trong diff | một ca đỏ; nới ca `hostd:an_emptied_secret_is_replaced`; hoặc bỏ bước `build`, vì trên Linux bộ ca lấy `rust/dkmt-hostd/target/debug/dkmt-hostd`, mà `cargo test` không dựng lại tệp ấy | tại máy ở Q1 bước 3, sau approve, trước khi đẩy; rồi workflow `dkmt (bin và test)` chạy lại trên Linux và Windows khi có PR, là điều kiện merge chứ không phải điều kiện đẩy |
| A5 | M5 | `bash scripts/build-release.sh --check` in `bin/ matches its sources` | sửa nguồn mà không dựng lại | commit có `bin/` mới nằm trong SHA đưa review; chạy lại ở Q1 bước 3 |

Mã nền chỉ chạy cho ca đỏ, theo Q3 của `ADR-0072`. Riêng nghĩa vụ Windows của `ADR-0060` M3 đòi hai lượt, nền và ứng viên, trên máy Windows của chủ kho; nó tách khỏi CI Windows ở A4 và chạy trước merge.

Đột biến bắt buộc của A3, 38 cái:
- **D1, chỗ gọi (5):** bỏ đọc ở từng chỗ C1 tới C5.
- **D2, số byte (15):** chỉ đọc một lần; bỏ qua byte trong bộ đệm; đọc thiếu một byte; bỏ `max` khi biết độ dài; bỏ `max` khi không rõ độ dài; coi `Content-Length` hỏng là 0; bỏ xét `Transfer-Encoding`; chỉ xét `Transfer-Encoding` khi là `chunked`; ưu tiên `Content-Length` hơn `Transfer-Encoding`; có cả hai header thì bỏ `max`; có cả hai header thì dừng ở 16 byte; không khai độ dài mà vẫn chờ; `Content-Length: 0` mà vẫn chờ; thêm trần 64 KiB; thêm trần 8 MiB.
- **D3, thời gian (9):** hạn 200 ms; 900 ms; 1200 ms; 1500 ms; 10 giây; hằng vẫn là 1 giây nhưng dùng thành 10 giây; hạn 400 ms riêng khi `Content-Length` hỏng; tính lại hạn ở mỗi lần đọc; gửi thêm một byte sau câu trả lời khi đang đọc bỏ thân nhỏ giọt.
- **D4, chờ thừa (5):** đủ byte vẫn đợi EOF; EOF mà không dừng; chờ thêm 250 ms khi không khai độ dài; giữ kết nối thêm 300 ms ở riêng C5; dùng thẳng `drain_briefly`.
- **D5, câu trả lời (4):** ở riêng C5: đổi thông báo; đổi `Connection: close` thành `keep-alive`; bỏ `Accept-Encoding` và `Vary`; bỏ `X-DKMT-Proof`.

Đã đo trên bản thử, 04:36Z tới 04:39Z 01-01-2027:
- Hai ca đạt, mất khoảng 2 giây.
- Cả 38 đột biến trên đều làm ít nhất một ca đỏ bằng `panicked`. Hai đột biến thêm ngoài danh sách cũng bị bắt: chờ 600 ms trước khi đọc ở C5, và đọc thân trước rồi mới trả lời.
- Chạy lặp 64 lần với 8 tiến trình song song và 4 tiến trình chiếm CPU: 64/64 đạt.
- Hạn đọc của socket trên máy ASUS (Windows NT 10.0.26300, 04:35Z): đặt 300 ms hết sau 311 ms, đặt 1000 ms hết sau 1011 ms ở cả hai lần. Ngưỡng 1200 ms vì vậy còn chỗ trên Windows.

## 5. `chua_do_duoc`

- Chưa tái hiện `WinError 10053` trên Windows, và log của run đỏ không cho biết ca hỏng ở dòng nào. Việc bản sửa chấm dứt lần đỏ ấy là suy luận. CI Windows xanh một lần không chứng minh hết chập chờn.
- Chưa bắt gói tin, nên mục 1 chỉ nói về `SO_ERROR`.
- Hai ca mới chưa chạy trên Windows. Người đo: CI của PR (A4) và lượt M3.
- Bản thử chưa dựng `bin/` (A5).
- `test_dkmt.py` chưa đạt trọn trong container soạn đặc tả (đo 04:05Z tới 04:12Z 01-01-2027). Hai ca `hostd:an_emptied_secret_is_replaced` và `hostd:one_life:start:marks` đỏ ở cả bản gốc lẫn bản thử, ít nhất một lần mỗi bên. Ca `hostd:one_life:start:empty` đỏ ở bản thử, chưa chạy trên bản gốc. Ca Rust `a_move_replaces_what_was_compared` đỏ ở cả hai bên, với cả hai thư mục tạm đã thử. Executor cần môi trường chạy được các ca này cho A4.
- Thân lớn hơn `max`, hoặc tới muộn hơn 1 giây, vẫn có thể gặp đóng đột ngột. Đó là hệ quả chủ ý của giới hạn.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
2. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
3. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`

Hai tệp `dkmt-router` đổi theo vì mã bản dựng lấy từ băm của toàn bộ nguồn Rust. Bản thử thêm 202 dòng, bỏ 6 dòng ở tệp 1 (đo 04:37Z 01-01-2027), nên dự kiến dưới trần của `ADR-0053`.

Không lease nào còn hạn trên năm tệp này (quét 04:00Z 01-01-2027). PR #2212 và #2214 cũng đổi `bin/`: PR nào merge sau thì hoà `master` rồi dựng lại `bin/`. Quét lại lease ngay trước khi cấp.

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

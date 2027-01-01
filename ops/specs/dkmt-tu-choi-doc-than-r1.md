tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required

packet_id: dkmt-tu-choi-doc-than
revision: 1

# dkmt-tu-choi-doc-than r1 — host đọc nốt thân yêu cầu bị từ chối, có giới hạn, rồi mới đóng

- `packet_issue`: #2249.
- `nguon_cap_viec`: chủ kho nhắn ngày 01-01-2027: "Soạn đặc tả cho #2249: dkmt-hostd đọc nốt thân yêu cầu có giới hạn trước khi đóng, ở mọi nhánh từ chối sớm. Codex review tới khi approve trong trần ADR-0069, rồi trình tôi duyệt băm. Chưa cấp lease, chưa thi công." Không thuộc Mission nào, nên chủ kho duyệt băm (E2).
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py`).
- `nen_do`: `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` (`origin/master`, đo 04:00Z 01-01-2027).
- `executor` đề xuất: `google_antigravity`. `reviewer`: Codex. Chủ kho chốt khi cấp lease (E2).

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
| M2 | Việc đọc bỏ kéo dài tối đa 1 giây cho mỗi yêu cầu, tính từ lúc trả lời xong, và lấy đúng số byte theo bảng ở mục 3. | như trên |
| M3 | Không chờ thừa: đủ byte, hoặc máy gọi đã hết gửi, thì đóng ngay. | như trên |
| M4 | Hai ca Rust khoá M1, M2 và M3 ở cả năm chỗ, chạy được trên Linux và Windows. | như trên |
| M5 | `bin/` dựng lại khớp nguồn. | bốn tệp `bin/` ở mục 6 |

## 3. Cách làm

Số byte thân phải đọc bỏ. Xét từ trên xuống, dừng ở dòng đầu tiên khớp; `max` là `max_body_bytes`:

| thứ tự | phần đầu của yêu cầu | đóng khi đã lấy | hoặc khi |
|---|---|---|---|
| 1 | có `Transfer-Encoding`, dù có `Content-Length` hay không | `max` byte | máy gọi hết gửi (EOF) |
| 2 | `Content-Length` là số `n` | `min(n, max)` byte | EOF |
| 3 | `Content-Length` không phải số | `max` byte | EOF |
| 4 | không có cả hai | 0 byte, tức đóng ngay | |

- Đếm byte thô sau phần đầu, không giải mã chunked. Byte đã nằm sẵn trong bộ đệm đọc cùng phần đầu cũng được tính.
- Mọi dòng đều dừng khi hết 1 giây. Đó là một mốc chung cho cả yêu cầu: nhận thêm byte không làm mốc lùi lại.

**Cái giá của 1 giây.** Một máy gọi không gửi nốt thân sẽ giữ chỗ kết nối lâu hơn hôm nay tối đa 1 giây. Hai khoảng chờ cộng vào nhau: phần đầu chậm vốn được phép tới 10 giây (`HEADER_TIMEOUT`), nay tổng tối đa khoảng 11 giây. C1, C2 và C3 chạm được khi chưa có khoá. Chấp nhận mức tăng này vì nó có trần và nhỏ so với 10 giây đã có sẵn. Hạn phải dưới `LEAVE_LIMIT` (2 giây), là thời gian host chờ các kết nối đang mở khi tắt. Yêu cầu hợp lệ không đi qua đường này.

Không dùng thẳng `drain_briefly`: hàm ấy luôn đợi EOF hoặc hết 400 ms, kể cả khi yêu cầu không có thân, nên trái M3.

Bản thử: `ops/specs/dkmt-tu-choi-doc-than/ban-thu-r1.patch`, SHA-256 `c95fc920e62327df11a668a04aed2f21519751d4c2fa5df290f2b7a2e5742a28`, áp bằng `git apply --unidiff-zero`. Đây là tài liệu tham khảo; executor dùng lại hoặc viết khác. Thứ ràng buộc là mục 2, bảng trên và mục 4.

## 4. `nghiem_thu`

Hai ca nằm trong `mod tests` của `http_server.rs`, gọi thẳng `handle_http_connection` qua kết nối loopback thật, với `max_body_bytes` là 100. Mỗi dòng ở hai bảng dưới chạy ở **cả năm chỗ** C1 tới C5, và lần nào cũng:
- nhận trọn câu trả lời trước khi gửi phần thân còn lại;
- so dòng trạng thái và toàn bộ header theo từng chữ, so thân theo giá trị JSON, với giá trị của `nen_do` viết sẵn trong ca (tên máy lấy từ bridge giả);
- "còn mở" nghĩa là đọc 100 ms chỉ gặp hết giờ; lỗi khác hay EOF đều là hỏng.

Máy bận có thể làm trễ một lần đo, nên mỗi dòng được thử tối đa ba lần và đạt nếu một lần đạt trọn. Cái giá: lỗi chỉ thỉnh thoảng mới xảy ra có thể lọt.

**A1**, `a_refusal_takes_the_late_body_before_closing`. Sau bước cuối, máy gọi thấy EOF, `take_error` rỗng, trong 400 ms:

| phần đầu | các bước, số là byte thân |
|---|---|
| không khai độ dài | (không gửi gì) |
| `Content-Length: 0` | (không gửi gì) |
| `Content-Length: 9` | 9 gửi liền phần đầu |
| `Content-Length: 9` | 4 gửi liền phần đầu, còn mở, 4, còn mở, 1 |
| `Content-Length: 9` | 4, còn mở, đóng chiều gửi |
| `Content-Length: 1000` | 99, còn mở, 1 |
| `Content-Length: ?` | 4 gửi liền phần đầu, 95, còn mở, 1 |
| `Content-Length: ?` | 9, còn mở, đóng chiều gửi |
| `Transfer-Encoding: chunked` | 4 gửi liền phần đầu, 95, còn mở, 1 |
| chunked và `Content-Length: 0` | còn mở, 9, còn mở, đóng chiều gửi |
| chunked và `Content-Length: 9` | 9, còn mở, đóng chiều gửi |

**A2**, `a_refusal_waits_no_longer_than_it_must`. Thời gian từ trước khi kết nối tới lúc host đóng nằm trong [1000 ms, 1400 ms), các con số viết thẳng trong ca, không lấy từ hằng của mã; và hạn đọc bỏ nhỏ hơn `LEAVE_LIMIT`:

| phần đầu | máy gọi |
|---|---|
| `Content-Length: 9` | im lặng |
| `Transfer-Encoding: chunked` | im lặng |
| `Content-Length: 99` | mỗi 50 ms gửi một byte (không xét lỗi lúc đóng) |

| mã | mục tiêu | kết quả phải có | thứ làm nó đỏ | lúc chạy (`ADR-0072`) |
|---|---|---|---|---|
| A1 | M1 tới M4 | ca đạt | mọi đột biến nhóm D1, D2, D4, D5 dưới đây | Q1 bước 1, tại máy, mỗi vòng vá |
| A2 | M1, M2, M4 | ca đạt | mọi đột biến nhóm D3 | như A1 |
| A3 | M4 | từng đột biến ở danh sách dưới làm A1 hoặc A2 đỏ bằng `panicked` trong chính ca đó (lỗi biên dịch không tính); bản gốc đạt trước và sau | một đột biến sống, hoặc chết vì lý do khác | Q1 bước 1, trước khi xin review; đổi hàm đọc bỏ hay hai ca thì chạy lại |
| A4 | M1, M4 | `cargo +1.83.0 test --locked` của hai crate đạt; `python scripts/test_dkmt.py` đạt; `scripts/test_dkmt.py` không có trong diff | một ca đỏ, hoặc nới ca `hostd:an_emptied_secret_is_replaced` | tại máy ở Q1 bước 3, sau approve, trước khi đẩy; rồi workflow `dkmt (bin và test)` chạy lại trên Linux và Windows khi có PR, là điều kiện merge chứ không phải điều kiện đẩy |
| A5 | M5 | `bash scripts/build-release.sh --check` in `bin/ matches its sources` | sửa nguồn mà không dựng lại | commit có `bin/` mới nằm trong SHA đưa review; chạy lại ở Q1 bước 3 |

Mã nền chỉ chạy cho ca đỏ, theo Q3 của `ADR-0072`. Riêng nghĩa vụ Windows của `ADR-0060` M3 đòi hai lượt, nền và ứng viên, trên máy Windows của chủ kho; nó tách khỏi CI Windows ở A4 và chạy trước merge.

Đột biến bắt buộc của A3, 27 cái:
- **D1, chỗ gọi (5):** bỏ đọc ở từng chỗ C1 tới C5.
- **D2, số byte (10):** chỉ đọc một lần; bỏ qua byte trong bộ đệm; đọc thiếu một byte; bỏ `max` khi biết độ dài; bỏ `max` khi không rõ độ dài; coi `Content-Length` hỏng là 0; bỏ xét `Transfer-Encoding`; ưu tiên `Content-Length` hơn `Transfer-Encoding`; không khai độ dài mà vẫn chờ; `Content-Length: 0` mà vẫn chờ.
- **D3, thời gian (6):** hạn 200 ms; 900 ms; 1500 ms; 10 giây; hằng vẫn là 1 giây nhưng dùng thành 10 giây; tính lại hạn ở mỗi lần đọc.
- **D4, chờ thừa (4):** đủ byte vẫn đợi EOF; EOF mà không dừng; chờ thêm 600 ms ở riêng C5; dùng thẳng `drain_briefly`.
- **D5, câu trả lời (2):** đổi thông báo ở riêng C5; đổi `Connection: close` thành `keep-alive` ở riêng C5.

Đã đo trên bản thử, 04:23Z tới 04:27Z 01-01-2027: hai ca đạt; 27 đột biến trên, cộng "đọc thân trước rồi mới trả lời", tất cả đều làm ít nhất một ca đỏ bằng `panicked`; chạy lặp 64 lần với 8 tiến trình song song và 4 tiến trình chiếm CPU: 64/64 đạt.

## 5. `chua_do_duoc`

- Chưa tái hiện `WinError 10053` trên Windows, và log của run đỏ không cho biết ca hỏng ở dòng nào. Việc bản sửa chấm dứt lần đỏ ấy là suy luận. CI Windows xanh một lần không chứng minh hết chập chờn.
- Chưa bắt gói tin, nên mục 1 chỉ nói về `SO_ERROR`.
- Hai ca mới chưa chạy trên Windows. Người đo: CI của PR (A4) và lượt M3.
- Bản thử chưa dựng `bin/` (A5).
- `test_dkmt.py` chưa đạt trọn trong container soạn đặc tả. Hai ca `hostd:an_emptied_secret_is_replaced` và `hostd:one_life:start:marks` đỏ ở cả bản gốc lẫn bản thử, ít nhất một lần mỗi bên. Ca `hostd:one_life:start:empty` đỏ ở bản thử, chưa chạy trên bản gốc. Ca Rust `a_move_replaces_what_was_compared` đỏ ở cả hai bên, với cả hai thư mục tạm đã thử. Executor cần môi trường chạy được các ca này cho A4.
- Thân lớn hơn `max`, hoặc tới muộn hơn 1 giây, vẫn có thể gặp đóng đột ngột. Đó là hệ quả chủ ý của giới hạn.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
2. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
3. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`

Hai tệp `dkmt-router` đổi theo vì mã bản dựng lấy từ băm của toàn bộ nguồn Rust. Bản thử thêm 182 dòng, bỏ 6 dòng ở tệp 1, nên dự kiến dưới trần của `ADR-0053`.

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

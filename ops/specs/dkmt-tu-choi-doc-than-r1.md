tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

packet_id: dkmt-tu-choi-doc-than
revision: 1

# dkmt-tu-choi-doc-than r1 — host đọc nốt thân yêu cầu bị từ chối, có giới hạn, rồi mới đóng

- `packet_issue`: #2249.
- `nguon_cap_viec`: chủ kho nhắn ngày 01-01-2027: "Soạn đặc tả cho #2249: dkmt-hostd đọc nốt thân yêu cầu có giới hạn trước khi đóng, ở mọi nhánh từ chối sớm. Codex review tới khi approve trong trần ADR-0069, rồi trình tôi duyệt băm. Chưa cấp lease, chưa thi công." Không thuộc Mission nào, nên chủ kho duyệt băm.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `ops/lease_publish.py`).
- `nen_do`: `260a1affbd1b7ebf631ed6cd26ee55b7b07c5e74` (`origin/master`, đo 04:00Z 01-01-2027).
- `executor` đề xuất: `google_antigravity`. `reviewer`: Codex. Chủ kho chốt khi cấp lease.

Đường dẫn tính từ `.agents/skills/dieu-khien-may-tinh/`. "Host" là `dkmt-hostd`; số dòng là của `rust/dkmt-hostd/src/http_server.rs` ở `nen_do`.

## 1. Lỗi

`handle_http_connection` có năm chỗ từ chối ngay sau phần đầu, trả lời rồi đóng mà chưa đọc thân. Thân tới sau lúc đóng thì hệ điều hành gửi RST, và trên Windows RST có thể xoá câu trả lời máy gọi chưa kịp đọc.

| chỗ | mã | khi nào |
|---|---|---|
| C1 | 403 | header `Host` không được phép |
| C2 | 403 | có header `Origin` |
| C3 | 401 | sai khoá |
| C4 | 415 | `POST /mcp` không phải JSON |
| C5 | 404 | đường dẫn khác |

Ba chỗ khác đã xử lý bằng `drain_briefly`: thân `/mcp` không đọc được (400, 413, 415), thân `/shutdown` hỏng, và `refuse_busy`.

Số đo ở C3 trên Linux, mỗi ô 40 yêu cầu `POST /mcp` sai khoá, đếm kết nối có lỗi RST ở socket máy gọi:

| thân gửi sau phần đầu | nền | bản thử ở mục 3 |
|---|---|---|
| 5 ms | 40/40 | 0/40 |
| 50 ms | 40/40 | 0/40 |

Triệu chứng đã thấy: ca `hostd:an_emptied_secret_is_replaced` đỏ một lần trên Windows với `WinError 10053` (run 53083558723), trong khi cùng nội dung `.agents/` đã đạt ở run 53075765840.

## 2. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Ở cả năm chỗ C1 tới C5, host gửi trọn câu trả lời trước, rồi đọc bỏ thân, rồi mới đóng. Mã trạng thái, thân và header của câu trả lời không đổi. | `rust/dkmt-hostd/src/http_server.rs` |
| M2 | Việc đọc bỏ có giới hạn: tổng cộng không quá 1 giây cho một yêu cầu, tính từ sau câu trả lời; không quá `max_body_bytes` byte; không giữ lại byte nào. | như trên |
| M3 | Không chờ thừa: yêu cầu không khai thân thì đóng ngay; đã nhận đủ số byte khai ở `Content-Length` thì đóng ngay, không đợi máy gọi đóng. | như trên |
| M4 | Hai ca Rust khoá M1, M2 và M3, chạy được trên cả Linux lẫn Windows. | như trên |
| M5 | `bin/` dựng lại khớp nguồn. | bốn tệp `bin/` ở mục 6 |

## 3. Cách làm

Quy tắc số byte phải đọc bỏ:

| phần đầu của yêu cầu | đọc bỏ tới khi |
|---|---|
| không có `Content-Length`, không có `Transfer-Encoding` | không đọc |
| `Content-Length` là số `n` | đủ `min(n, max_body_bytes)` byte |
| có `Transfer-Encoding`, hoặc `Content-Length` không phải số | máy gọi hết gửi (EOF), hoặc đủ `max_body_bytes` byte |

Mọi dòng đều dừng sớm khi hết 1 giây, gặp EOF hay lỗi đọc. Hạn 1 giây là một mốc chung cho cả yêu cầu: nhận thêm byte không làm hạn lùi lại.

Vì sao là 1 giây:
- Phải dưới `LEAVE_LIMIT` (2 giây), là thời gian host chờ các kết nối đang mở khi tắt.
- Người chưa xác thực chạm được C1, C2 và C3. Hôm nay họ đã giữ được một chỗ kết nối tới 10 giây bằng cách gửi phần đầu chậm (`HEADER_TIMEOUT`), nên 1 giây không mở thêm đường giữ chỗ lâu hơn.
- Dài hơn 400 ms của `drain_briefly`, vì mạng chậm có thể tách phần đầu và thân xa nhau hơn.

Không dùng thẳng `drain_briefly`: hàm ấy luôn đợi máy gọi đóng hoặc hết 400 ms, kể cả khi yêu cầu không có thân, nên trái M3.

Bản thử đã chạy: `ops/specs/dkmt-tu-choi-doc-than/ban-thu-r1.patch`, SHA-256 `a0e1f51ba64b04283163b018b13c470292cdb80ffaaeef946dc6b165e377d769`. Đây là tài liệu tham khảo. Executor được dùng lại hoặc viết khác; thứ ràng buộc là mục 2, bảng trên và mục 4.

## 4. `nghiem_thu`

Hai ca Rust nằm trong `mod tests` của `http_server.rs`, gọi thẳng `handle_http_connection` qua một kết nối loopback thật, và có đúng tên dưới đây.

| mã | mục tiêu | phép đo và kết quả phải có | thứ làm nó đỏ |
|---|---|---|---|
| A1 | M1, M4 | `a_refusal_takes_the_late_body_before_closing`. Với mỗi chỗ C1 tới C5 và mỗi kiểu thân (`Content-Length` đúng, `Content-Length` không phải số, chunked): máy gọi chỉ gửi phần đầu; nhận đủ câu trả lời đúng mã, có `executed: false`; sau đó trong 100 ms kết nối vẫn mở; gửi thân (hai kiểu sau thì đóng chiều gửi); máy gọi thấy host đóng bình thường, không lỗi đọc, `take_error` rỗng. | bỏ đọc ở bất kỳ chỗ nào trong năm chỗ; bỏ nhánh `Transfer-Encoding`; coi `Content-Length` hỏng là 0 |
| A2 | M2, M3, M4 | `a_refusal_waits_no_longer_than_it_must`, ở C3. Host đóng bình thường trong nửa giây (ít nhất một trong ba lần thử) khi: không có thân; đã gửi đủ thân; khai 1000 byte với `max_body_bytes` là 100 và đã gửi 100 byte. Máy gọi im lặng thì host đóng sau 0,9 tới 2 giây. Máy gọi nhỏ giọt mỗi 50 ms một byte thì host vẫn đóng trước 2 giây. Hạn đọc bỏ nhỏ hơn `LEAVE_LIMIT`. | bỏ trần byte; không xét độ dài; luôn đợi EOF; hạn 200 ms; hạn 10 giây; tính lại hạn mỗi lần đọc |
| A3 | M1 tới M4 | Chạy lại các đột biến ở cột cuối của A1 và A2 trên bản sao của head ứng viên. Mỗi đột biến làm ít nhất một trong hai ca đỏ bằng `panicked` trong chính ca đó; lỗi biên dịch không tính. Bản gốc xanh ngay trước và sau. | một đột biến sống, hoặc chết vì lý do khác |
| A4 | M1 | `cargo +1.83.0 test --locked` của cả hai crate và `python scripts/test_dkmt.py` xanh trên Linux và trên Windows, ở workflow `dkmt (bin và test)` của PR. Ca `hostd:an_emptied_secret_is_replaced` giữ nguyên, không thêm bước thử lại. | một ca đỏ, hoặc diff chạm `scripts/test_dkmt.py` |
| A5 | M5 | `bash scripts/build-release.sh --check` in `bin/ matches its sources` | sửa nguồn mà không dựng lại |

Đã đo trên bản thử (Linux, Rust 1.83.0, 04:12Z 01-01-2027):
- Hai ca đạt. Chạy lặp 80 lần với 8 luồng song song trên máy 4 nhân: 80/80 đạt.
- 14 đột biến: 5 chỗ từ chối, 2 cách xét độ dài ở A1, 7 cách ở A2 (hạn 10 giây thử hai cách). Cả 14 đều bị bắt bằng `panicked` trong ca.

## 5. `chua_do_duoc`

- Chưa tái hiện `WinError 10053` trên Windows, và log của run đỏ không cho biết ca hỏng ở dòng nào. Vậy M1 sửa một lỗi đo được, còn việc nó chấm dứt lần đỏ ấy là suy luận. CI Windows xanh một lần không chứng minh hết chập chờn.
- Hai ca mới chưa chạy trên Windows. Người đo: workflow của PR (A4).
- Bản thử chưa dựng `bin/` (A5).
- Trong container này, các ca `hostd:` của `test_dkmt.py` không đo được: hai ca thử lại đỏ y hệt trên nền và trên bản thử. Một ca `fileguard` của crate cũng đỏ y hệt ở hai bên. Trọn bộ do CI đo (A4).
- Thân lớn hơn `max_body_bytes`, hoặc tới muộn hơn 1 giây, vẫn có thể gặp RST. Đó là hệ quả chủ ý của giới hạn.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
2. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
3. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`
5. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`

Hai tệp `dkmt-router` đổi theo vì mã bản dựng lấy từ băm của toàn bộ nguồn Rust. Bản thử thêm 118 dòng, bỏ 6 dòng ở tệp 1, nên dự kiến dưới trần của `ADR-0053`.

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
- Windows: theo thứ tự của `ADR-0060` M3, diff dự kiến rơi vào bước 4; reviewer mã chốt trong verdict.

VERDICT: changes_requested

# Review đặc tả lượt 1 — Issue #1935, r1

**SHA-256 đặc tả tự tính:** `e55107034806079c2e56036f79a1119ff41a828ce448cd50a245b1f68a12d20a`

**Kết quả: 0 P0, 3 P1, 3 P2, 0 P3.** Sáu finding thuộc năm lớp còn mở.

Bản thử đạt 65/65 ca Rust và bắt đủ 72/72 đột biến đi kèm. Tuy nhiên, tôi tái hiện được ba hành vi nghiêm trọng và tìm được 13 đột biến bổ sung qua toàn bộ 65 ca.

## 1. Phạm vi và nhận dạng

| Thuộc tính | Kết quả tự kiểm |
|---|---|
| Packet | `dkmt-hostd-danh-tinh-tien-trinh-3` |
| Revision | 1 |
| Loại | `dac_ta`, lượt 1 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `1115dd57a77d457a5454ae2228970f284f9d2116` |
| Tree | `eae0892c9085a532a05e353f601c44b851b70a3a` |
| Nền nghiệm thu | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Blob đặc tả | `73656e81e0b4fcc44cbf502810b36a73d11e846f` |
| SHA-256 bản thử | `4b5d7365cf75b4b684bda713987b63ed3ab9d029a9b07e2ae4da6b731e75f3e2` |
| Review Class | `sensitive`, khớp classifier |
| Windows | `required` |
| Provider | `openai_codex` |
| Model family | `gpt` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run | `553c443e0712430c95ce083b1eae7e61` |
| Môi trường | Linux x86_64, Cargo 1.83.0, Node v22.24.0, Python 3.13.18 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Nguồn đặc tả là `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-3-r1.md` tại `reviewed_sha`. Băm blob Git và bản checkout đều khớp chỉ thị.

Đây là review đặc tả trước khi cấp lease thi công. Không suy ra generation hoặc quyền thi công từ lượt này.

Số dòng `supervisor.rs` bên dưới tính trên bản sao đã áp `ban-thu.patch`, trừ nơi ghi rõ mã nền. Các đường dẫn Rust, script và tài liệu của DKMT tính từ `.agents/skills/dieu-khien-may-tinh/`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu là #1875 r3, lượt 3, SHA `65c669c5bf2f0e8e49f003db9f4965f709767b1e`. SHA-256 đặc tả cũ tự tính là `a5b58c21e2d1c1c0c9ed5d9bdd3d2d68e3192a87965d9db472c97a86bfcfc416`, khớp biên nhận.

| Finding | Phân loại | Bằng chứng tự kiểm |
|---|---|---|
| S11 | **VÁ SINH LỖI MỚI** | Đủ 13 đột biến `cx_*` cũ đều bị bắt. `g24` đã gọi `f.end(stuck)`. Phép đo tay khôi phục cả PID và giờ thành công trên Linux. Tuy nhiên hợp đồng mới có 13 đột biến bổ sung lọt, gồm cả bốn trường hợp dòng 160 tuyên bố tương đương. |
| S15 | **ĐÃ VÁ THẬT** | Dòng 85–90 phân biệt thời hạn. Host thử tự thoát sau 6,2 giây vẫn được chờ, `stop` thành công sau 6,24 giây. Tài liệu ghi đúng 21 giây sau khi đồng ý dừng. Lỗi thứ tự riêng được ghi ở S20. |
| S16 | **VÁ HỜ** | Lỗi hệ thống khi đọc `boot_id` đã trả lỗi và giữ PID ở hai vai. Dữ liệu đọc thành công nhưng rỗng hoặc cụt vẫn bị diễn giải thành đã hết. Tôi tái hiện hai host cùng sống và tunnel bị quên. |
| S17 | **CHƯA VÁ** | Đã tách theo chỉ thị chủ kho. Phần `ask_bridge` của nền và bản thử có cùng SHA-256 `3838d68613e9603dd1df382ece3865d7083c3b3600201ba192f6275dd3c99dbf`. Không mở lại finding cho đường POST cũ. S21 ghi nhận hồi quy riêng của đường `--force` có đối chứng nền. |
| S18 | **ĐÃ VÁ THẬT** | §0.2 ghi lại quyết định ngày 24-12 và nhận diện E3 cho thay đổi quy tắc nơi cài. Khi nguồn giờ trả lỗi I/O, cả host lẫn tunnel được giữ. Phạm vi thông tin xin duyệt còn thiếu được ghi ở S23. |
| S19 | **ĐÃ VÁ THẬT** | Đếm lại bốn JSON của #1867 tại `11d657e` và ba JSON của #1875. Bảng §9 đã phân biệt số lượt, số quy đổi và thời điểm. PowerShell dòng 667–670, 1009–1020, 1086–1097 khớp mô tả mới. |

Đây là lượt đầu của packet mới nên `doi_chieu` trong JSON rỗng theo Q5. Việc tách S17 không được tính là đã vá.

## 3. Bảng lớp

Đo trên `1115dd57a77d457a5454ae2228970f284f9d2116` và bản thử có băm ghi ở §1.

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất |
|---|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi nghĩa vụ hành vi có phép kiểm phân biệt được kết quả đúng và sai hoặc khai rõ giới hạn. | 5 tiểu mục §2, 6 hàng T1–T6, 72 đột biến Linux, 9 Windows đọc mã, 14 đột biến bổ sung | S11 | mo | P2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | PID và giờ luôn đi cùng nhau, chỉ chuyển sang bước kế tiếp khi bước dừng trước đã hoàn tất. | 2 nơi ghi, 4 nơi xoá, 3 lời gọi chờ chung, 1 vòng chờ dừng êm | S20 | mo | P1 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Thiếu dữ liệu nhận diện không được biến thành kết luận tiến trình đã hết hoặc cho phép thay đổi trạng thái trái hợp đồng. | 6 bước phân loại ở §2.2, 7 nhóm hành vi ở §2.5, hai vai và hai hệ điều hành | S16, S22 | mo | P1 |
| `tat-nham-tien-trinh` | Lệnh dừng chỉ được tác động lên tiến trình thuộc phiên host mà nó đang xử lý. | 2 đường dừng host, 2 đường tắt tunnel, 2 đường tắt child, 3 cơ chế kết thúc | S21 | mo | P1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Phạm vi, số đo, lịch sử và quyết định xin duyệt phải đầy đủ, đúng thẩm quyền. | L1–L7, 6 ADR được giao, 6 đường dẫn, 7 biên nhận lịch sử | S23 | mo | P2 |

Không mở thêm slug. Cả năm lớp được giao đều có biểu hiện còn mở. Các phần đã kiểm và sạch được liệt kê riêng ở §6.

## 4. Chi tiết finding

### S16 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**Dữ liệu giờ khởi động rỗng hoặc dữ liệu `stat` cụt vẫn làm mất tiến trình đang sống.**

**Chỗ:** đặc tả dòng 54–58, 64–69, 141–144, 153–156, 197–203. `supervisor.rs` dòng 874–925, 1384–1385, 1441–1472, 1577–1594, 1773–1788.

Dòng 889 chỉ nhận biết lỗi đọc `boot_id` qua `Result`. Nếu nguồn trả chuỗi rỗng thành công, mã tạo `linux::<ticks>`. Dòng 924 so chuỗi này với giờ đã ghi và kết luận khác tiến trình.

Dòng 890 còn chuyển mọi `None` của `image_from_stat` thành không có tiến trình. Dòng 897–900 có thể trả `None` vì thiếu dữ liệu trước cả khi xét zombie.

**Bằng chứng tự đo**

Dùng cùng mẫu `stat` của một tiến trình thật và thay duy nhất kết quả đọc nguồn dữ liệu.

| Dữ liệu quan sát | Kết quả nhận diện |
|---|---|
| `stat` và `boot_id` đầy đủ | `Ok(true)` |
| Đọc `boot_id` trả lỗi 13 | `Err`, không rõ |
| Đọc `boot_id` thành công nhưng rỗng | `Ok(false)` |
| `stat` chỉ có 21 trường | `Ok(false)` |

Sau đó chạy trên host `direct` thật với Desktop Commander giả, cổng và thư mục trạng thái riêng.

| Phép thử | Kết quả |
|---|---|
| `boot_id` rỗng, `stop --force` | `rc=0`, PID 1104 bị xoá, host cũ vẫn phục vụ |
| Khôi phục cặp, `start` đổi cổng | `rc=0`, PID mới 1126, cả hai host sống |
| `stat` cụt, `stop --force` | `rc=0`, PID 1156 bị xoá, host cũ vẫn phục vụ |
| Khôi phục cặp, `start` đổi cổng | `rc=0`, PID mới 1178, cả hai host sống |

Với tunnel thử, cả hai dạng thiếu dữ liệu đều cho `TunnelReady=false` và `stop rc=0`, xoá cặp trong khi tiến trình vẫn sống. Đối chứng lỗi I/O trả `TunnelReady=null`, `stop rc=1` và giữ cặp.

Các tiến trình thử đã được dọn. Đây là phép gây lỗi có kiểm soát. Chưa đo tần suất tự nhiên trên máy chủ kho.

Cùng cơ chế ở Windows cần lưu ý. Hàm thuần `unopened(5, Some(""), …)` trả kết quả loại trừ, trong khi `None` trả không rõ. Dòng 795–796 có thể biểu diễn tên không đọc được bằng chuỗi rỗng.

**Vá cả lớp.** Nghĩa vụ §2.2 phải bao gồm tính hợp lệ của dữ liệu đọc được. Tách kết quả phân tích thất bại khỏi kết quả đã hết. Chỉ kết luận khác tiến trình khi đủ dữ liệu hợp lệ để so, và chỉ dùng tên Windows làm bằng chứng loại trừ khi tên thực sự đọc được.

**Đột biến khoá lớp.** Cho `boot_id` rỗng, chỉ chứa khoảng trắng, `stat` thiếu trường 22, thiếu trường số luồng và tên Windows rỗng. Kiểm cả hai vai qua `start`, `stop`, `status`, nhận lại tunnel. Giữ đối chứng PID không tồn tại và zombie đã hết để tránh làm máy mắc kẹt vì phân loại quá bảo thủ.

### S20 · P1 · `dong-bo-tep-trang-thai-va-thu-tu-tat`

**`start --force` có thể tắt tunnel khi host cũ vẫn còn chạy.**

**Chỗ:** đặc tả dòng 87–94, 99, 106, 155–157. `supervisor.rs` dòng 1444–1455, 1575–1588, 2567–2576, 3468–3487.

`start` gọi `stop_bridge`, sau đó tắt tunnel rồi mới gọi `wait_for_end` cho cả hai. `stop` đã tách hai lần chờ theo đúng thứ tự.

Quy tắc dòng 92 yêu cầu host chưa hết thì tunnel không bị đụng. Dòng 106 lại giữ trình tự nền vốn không bảo đảm điều này.

**Bằng chứng tự đo**

Dựng host PID 100, tunnel PID 200, cả hai có giờ đúng. Host không chịu hết sau yêu cầu tắt cứng.

| Cách gọi `start --force` | Host | Tunnel | Tệp |
|---|---|---|---|
| Đổi cổng | Còn sống | Bị tắt | Nguyên byte |
| Đổi tunnel ID | Còn sống | Bị tắt | Nguyên byte |
| Chuyển sang `direct` | Còn sống | Bị tắt | Nguyên byte |
| Giữ cấu hình | Còn sống | Còn sống | Nguyên byte |

Lặp lại với tệp không có giờ cho cùng kết quả.

```text
calls=["port", "force 100", "kill 200"]
same=true tunnel_live=false pause=50 spawn=0
```

Trong ca host chỉ thoát ở lần nghỉ thứ 10, tunnel cũng đã bị tắt ngay từ lần nghỉ thứ 0. Khi host chuyển sang không rõ giữa chừng, lệnh báo lỗi sau khi đã tắt tunnel.

**Vá cả lớp.** Quy định chung cho `start` và `stop` rằng phải xác nhận host đã hết trước khi xử lý tunnel thuộc host đó. Đọc lại trạng thái sau lần chờ, rồi mới xác định tunnel cần xử lý. Giữ việc kiểm cấu hình và bảo toàn cặp mới.

**Đột biến khoá lớp.** Đưa thao tác tắt tunnel lên trước lần chờ host. Các ca host mắc kẹt, host thoát chậm và host chuyển sang không rõ phải đỏ ở khẳng định về sự sống của tunnel. Kiểm thêm thời hạn riêng để việc tách vòng chờ không âm thầm đổi hợp đồng.

### S21 · P1 · `tat-nham-tien-trinh`

**Lần chờ mới của `stop --force` mở thêm khoảng thời gian để lệnh cũ tắt tunnel của host mới.**

**Chỗ:** đặc tả dòng 57, 90–94, 131. `supervisor.rs` dòng 1575–1594. Mã nền dòng 1404–1427.

Đây là hồi quy độc lập với đường `POST /shutdown` đã được chủ kho cho tách.

Lệnh dừng đọc host A, yêu cầu tắt A và chờ. Trong lúc chờ, A hết và một `start` khác ghi host B cùng tunnel mới. Khi tiếp tục, lệnh cũ nhận ra cặp host đã đổi nên giữ host B, nhưng lấy vô điều kiện `forgotten.tunnel()` của bản ghi B để tắt.

Việc so đúng PID và giờ ở dòng 1590 không ngăn được vì cặp bị chọn làm mục tiêu ngay từ đầu đã thuộc B.

**Bằng chứng A/B tự đo**

Dùng `Fake` của từng phiên bản, cùng lịch sự kiện. Host A mang PID 100, chưa có tunnel sống. Tới nhịp chờ kế tiếp, A hết và `start` ghi B mang PID 101, tunnel 201.

```text
Nền   rc=0 waited=0 spawn=1 ended_201=0 B=101/201 alive=true/true
R1    rc=0 waited=1 spawn=1 ended_201=1 B=101/0   alive=true/false
```

Trên nền, lệnh cũ kết thúc trước nhịp thay host. Trên bản thử, lần chờ mới giữ lệnh cũ hoạt động qua nhịp ấy. Nó tắt PID 201 và xoá cặp mới.

Đối chứng này chứng minh một lịch thực thi xấu hơn nền. Chưa đo xác suất xuất hiện lịch đó trên Windows.

**Vá cả lớp.** Ràng buộc quyền tiếp tục xử lý tunnel với phiên host đã được lệnh dừng quan sát. Khi đọc lại gặp host thay thế, phải giữ cả bản ghi và tunnel của host thay thế. Vẫn phải xử lý được tunnel cuối cùng mà chính host A ghi trước lúc thoát.

**Đột biến khoá lớp.** Giữ ca A/B trên, thêm trường hợp PID host được dùng lại với giờ mới và trường hợp A thay tunnel ngay trước khi hết. Bỏ điều kiện phân biệt phiên host phải làm đỏ ca bảo toàn B. So PID đơn thuần cũng phải đỏ.

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**Bộ nghiệm thu chưa phân biệt được nhiều vi phạm hợp đồng mới, đặc biệt khi lỗi chỉ xảy ra một lần.**

**Chỗ:** đặc tả dòng 54–104, 145–164, 197–203. `supervisor.rs` dòng 293–304, 738–748, 910–964, 1441–1455, 1586–1588, 1622–1624, 1774–1778, 3317–3561.

Tôi chạy độc lập 14 đột biến bổ sung trên toàn bộ 65 ca Rust. Một đối chứng bị `g25` bắt. Mười ba đột biến còn lại đều trả `rc=0`, 65/65.

Sau đó tôi bổ sung 12 ca trên cây riêng. Bản thử đạt 12/12. Từng đột biến dưới đây đều làm đúng ca bổ sung đỏ, `rc=101`.

| Đột biến lọt bộ gốc | Ca bổ sung bắt được |
|---|---|
| Bỏ lỗi lần đọc lại host sau khi mở thử | `rv_late` |
| Bỏ lỗi lúc `start` tắt tunnel | `rv_kill` |
| Bỏ lỗi lúc `stop` tắt tunnel | `rv_kill` |
| `refresh-token` coi lỗi đọc tunnel là `false` | `rv_refresh` |
| Thử nhận lại tunnel sau 1 giây thay vì 5 | `rv_adopt` |
| Chờ 25 lần × 200 ms thay cho 50 lần × 100 ms | `rv_wait` |
| Truyền 15 giây cho thao tác thoát sau dừng êm | `rv_exit` |
| Loại tên `dkmt-hostd` khỏi nhận diện tệp cũ | `rv_names` |
| Loại tên `devtunnel` khỏi nhận diện tệp cũ | `rv_names` |
| Bỏ hướng dẫn xử lý PID khi không rõ | `rv_guidance` |
| Ghi chuỗi `unknown` thay cho giờ rỗng khi không đọc được | `rv_empty` |
| `stop_tracked` Linux nuốt lỗi nhận diện | `rv_real_err` |
| Truyền 10 giây thay cho `SHUTDOWN_ANSWER` | `rv_http` |

Đối chứng thay phép OR đánh giá đủ hai vai trong `refuse_running` thành OR ngắn mạch bị `g25` bắt ngay trong bộ gốc.

**Bốn trường hợp dòng 160 thực sự làm đổi hành vi.**

`Fake::running` dòng 2163–2167 giữ lỗi liên tục. Do đó các phép hỏi kế tiếp luôn gặp lại cùng một lỗi. Khi cho lỗi chỉ xảy ra một lần, kết quả thay đổi.

| Điểm bỏ lỗi | Kết quả của đột biến |
|---|---|
| Đọc lại host mới ghi PID 101 | Lệnh thành công, tắt 101, sinh host mới |
| `start` tắt tunnel | Lệnh thành công, quên cặp và sinh host |
| `stop` tắt tunnel | Lệnh thành công, quên cặp |
| `refresh-token` hỏi tunnel | Lệnh thành công, có 1 lần gọi xử lý cổng và 2 lần đồng bộ |

Bản thử chưa đột biến trả đúng lỗi ở cả bốn ca bổ sung. Vì vậy dòng 160 không đủ căn cứ để miễn phép kiểm.

**Các khoảng trống khác.**

- `g24` chỉ so tổng thời gian. Hai thông số số lần và khoảng cách có thể cùng đổi mà tổng vẫn đúng.
- `g21` kiểm giới hạn bằng hằng và lời gọi truyền thời hạn riêng. Nó chưa bảo đảm đường sản xuất truyền đúng hằng.
- `g25` thiếu trạng thái host khỏe nhưng chỉ riêng danh tính host không rõ.
- Mục tiêu 5 dòng 145 gộp tài liệu và bốn tệp dựng vào một mục. T6 ghi không có đột biến, trong khi L2 và L3 yêu cầu ánh xạ đường dẫn và phép đo làm đỏ. Bốn ca tài liệu hiện tại đều xanh trên cả nền và bản thử.

**Vá cả lớp.** Lập bảng nghĩa vụ theo vai, thời điểm, thời lượng lỗi, dữ liệu đọc được và hiệu ứng phụ. Bổ sung nguồn quan sát tuần tự cho máy giả. Kiểm riêng số lần nghỉ, từng thời lượng, tham số truyền tới đường thật, tên hợp lệ của từng vai và kết quả trên đĩa.

Tách tiêu chí tài liệu khỏi tiêu chí bản dựng. Với tài liệu, chỉ rõ lời khẳng định nào phải có và phản chứng đổi nghĩa nào reviewer phải bác.

**Đột biến khoá lớp.** Giữ 13 đột biến trên, 72 đột biến Linux hiện có, đối chứng âm và chín đột biến Windows. Phép kiểm phải nhận đúng ca đỏ, loại lỗi biên dịch và kiểm tra cả trạng thái còn lại sau lỗi.

### S22 · P2 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**`refresh-token` và `status` bỏ qua trạng thái không rõ của host khi `/health` trả tốt.**

**Chỗ:** đặc tả dòng 34, 41, 73, 96–106, 156. `supervisor.rs` dòng 1118–1141, 1614–1652, 3497–3522, 3553–3560.

`refresh_token` xác định `healthy` bằng sức khỏe HTTP và danh tính tunnel khi cần. Nó không hỏi danh tính host ở nhánh khỏe. Với `direct`, phép OR còn bỏ qua cả kiểm tra tunnel.

`status_json` chỉ hỏi danh tính tunnel khi chế độ là devtunnel.

**Bằng chứng tự đo**

| Chế độ | Vai không rõ | `TunnelReady` | `refresh-token` | Hiệu ứng phụ |
|---|---|---|---|---|
| devtunnel | Host 100 | `true` | Thành công | Làm mới 1 lần, đồng bộ 1 lần, gọi push giả 1 lần, tệp đổi |
| devtunnel | Tunnel 200 | `null` | Lỗi | Tệp nguyên |
| direct | Host 100 | `null` | Thành công | Tệp nguyên |
| direct | Tunnel 200 | `null` | Thành công | Tệp nguyên |

Trên host `direct` thật, cùng một bản gây lỗi đọc `boot_id` khiến `stop`, `stop --force` và `start` đổi cổng trả `rc=1`, nhưng `refresh-token` trả `rc=0`.

`g25` dòng 3504–3512 làm host mất sức khỏe trước khi gọi `refresh-token` trong vòng kiểm hai vai. Ca dành cho host khỏe cuối hàm chỉ gây lỗi PID tunnel.

**Vá cả lớp.** Chốt một bảng quyết định cho từng lệnh, hai vai, hai chế độ và trạng thái sức khỏe. Nếu giữ lời hứa §0.1 và §2.5, kiểm đủ vai trước khi làm mới hoặc ghi trạng thái. Nếu `TunnelReady` chỉ phản ánh tunnel, phải thu hẹp rõ lời hứa về trường này và ghi cách biểu diễn host không rõ.

**Đột biến khoá lớp.** Giữ host khỏe, chỉ làm lỗi quan sát từng vai. Bỏ kiểm host, chuyển sang OR ngắn mạch hoặc tiếp tục làm mới sau lỗi phải làm đỏ các khẳng định về kết quả, số lần gọi ra ngoài và byte tệp. Kiểm để không làm hỏng nhánh `direct` hợp lệ không có tunnel.

### S23 · P2 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Hồ sơ xin duyệt băm thiếu mã E2 cho nâng trần kích thước và chưa nói hết phạm vi rủi ro của tệp thiếu giờ.**

**Chỗ:** đặc tả dòng 31–42, 58, 119–126, 133, 175–183. `soan-spec` L7 dòng 137–145. ADR-0067 dòng 27, 220–221, 292. ADR-0053 mục vượt trần. ADR-0069 Q2–Q3.

Khối `nang_tran` có đủ bốn trường. Tuy nhiên, việc chủ kho nâng trần được đặt điều kiện tại dòng 123 và thiếu mã E2 trong hồ sơ quyết định.

Kích thước tự đo được là 586 dòng Rust và 1 dòng tài liệu. Đối chứng PR #1924 có thêm 5 dòng `SHA256SUMS`. Ước lượng 592 dòng thêm, vượt 142 dòng so với trần 450, xin trần 620.

Q3 của ADR-0069 cấm nâng bốn trục ở Q2. Kích thước không thuộc bốn trục đó. Vì thế khối nâng trần kích thước vẫn có căn cứ, nhưng phải nhận diện đúng quyết định E2 và quyền đang chờ.

Ngoài ra, dòng 42 và tài liệu giới hạn rủi ro xét tên tới lần mở lại đầu tiên bằng bản mới. Dòng 58 cho phép chính bản mới ghi PID thiếu giờ.

Tôi gây lỗi đọc `boot_id` ngay lúc mở host mới. Host PID 29 phục vụ bình thường, tệp không có `mcpStartId`. Gọi lại `start` khi host khỏe vẫn không bổ sung trường này.

Rủi ro xét tên vì thế còn tồn tại sau khi cập nhật thành công trong trường hợp ấy.

**Vá cả lớp.** Gắn E2 với quyết định nâng trần, ghi số đã đo, phần vượt và phạm vi xin nâng. Đồng bộ §0.1, §0.2, §2.1, §4 và tài liệu về mọi bản ghi thiếu giờ, kể cả bản mới ghi khi quan sát thất bại. Giữ E3 cho thay đổi đã khai, E4 cho quyền liên quan máy thật và E5 theo phạm vi thực tế.

**Đột biến khoá lớp.** Loại mã E2 khỏi quyết định vượt trần hoặc thay mô tả rủi ro bằng cam kết hết rủi ro ngay sau lần khởi động mới. Phép đối chiếu với ADR và ca khởi động thiếu giờ phải bác cả hai. Không suy ra quyền nâng trần từ kết quả review.

## 5. Lệnh đã chạy và kết quả

Mọi bản sao, script phản chứng, log và Cargo target nằm dưới `../nhap4`. Các lệnh Rust sử dụng toolchain 1.83.0 và `--offline`.

### Passed

| Lệnh hoặc phép đo | rc | Bằng chứng |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp cả đầu và cuối lượt |
| `git diff --exit-code` và `git diff --cached --exit-code` | 0 | Checkout và index không đổi |
| `sha256sum` đặc tả, đối chiếu `git show HEAD:<path>` | 0 | Cùng băm `e5510703…d20a` |
| `git diff --exit-code 93ada13 HEAD -- .agents/skills/dieu-khien-may-tinh` | 0 | Mã sản phẩm không đổi |
| `_tinh_lop_tu_write_set` trên sáu đường dẫn | 0 | `sensitive` |
| `git archive 93ada13`, `git apply --check`, `git apply` | 0 | Bản thử áp được lên nền |
| `git diff --numstat` trên bản sao | 0 | Rust +586/−128, tài liệu +1/−0 |
| `git diff --check` trên bản sao đã áp | 0 | Không lỗi khoảng trắng của hai tệp sản phẩm |
| `cargo +1.83.0 test --locked --offline` | 0 | 65 passed, 0 failed, 0 ignored |
| `cargo +1.83.0 build --locked --offline` | 0 | Dựng được host thử |
| `python3 -B dot-bien.py <rust> <nhap4>` | 0 | 72/72 đúng ca đích, từng tiến trình con trả 101 |
| Đối chiếu SHA-256 từng nguồn đột biến với log con | 0 | 72 bản khác nhau, mỗi bản đúng một lần |
| `python3 -B extra.py` | 0 | 14 phép thử độc lập, 13 lọt và 1 đối chứng bị bắt |
| `python3 -B retest.py` | 0 | Bản đối chứng 12/12, từng đột biến làm đỏ đúng một ca |
| `python3 -B real.py`, `tun.py`, `wrongclock.py` | 0 | Quan sát hai vai, lỗi I/O, mất giờ lúc ghi |
| `python3 -B incomplete.py` | 0 | Tái hiện S16, xác minh dọn tiến trình |
| `python3 -B order.py` | 0 | Tái hiện S20, S22 trên máy giả |
| `python3 -B race.py` | 0 | Đối chứng nền và bản thử cho S21 |
| `python3 -B delay.py` | 0 | Dừng êm sau 6,24 giây |
| `python3 -B health.py` dùng GET | 0 | `/health` trả 200 trước và sau lần dừng sai giờ, hết phục vụ sau khôi phục đúng cặp |
| `test_dkmt.py --only hostd:` với host đã dựng | 0 | 12/12 |
| `test_dkmt.py --only docs:` | 0 | 4/4 trên nền và bản thử |
| `test_dkmt.py --only bin:` trên nền | 0 | 1/1 |
| Áp `dot-bien-windows.py` vào bản sao, đối chiếu log Windows | 0 | 9 tên đột biến khớp 9 lần `g22` đỏ |
| `python3 -B .claude/dev/packet_loop.py kiem-verdict <ket-qua.json>` | 0 | `HỢP LỆ`, kiểm cả trước và sau khi ghi |

Các phép đo phản chứng trả `rc=0` khi script thu được kết quả mong đợi của thí nghiệm. Kết quả hành vi sai đã ghi riêng trong từng finding.

### Failed

| Lệnh | rc | Kết quả |
|---|---:|---|
| `test_dkmt.py --only bin:` trên bản thử | 1 | 0/1, `rust/ changed: run build-release.sh`. Bản thử chưa dựng lại `bin/` |
| `git diff --check HEAD^ HEAD` | 2 | 16 dòng khoảng trắng trong chính tệp `ban-thu.patch`, đều là dòng ngữ cảnh của bản vá |
| `git rev-parse origin/master` | 128 | Clone không có ref này |
| Lần đầu chạy phép đo `/health` bằng helper POST | 1 | HTTP 404. Đã sửa phương pháp đo trong scratch thành GET và chạy lại thành công |

Các lần `rc=101` của Rust trên đột biến là kết quả âm có chủ đích, đã kiểm tên ca cụ thể.

### Skipped

- Bộ 65 ca Rust Linux có 0 ca `ignored`.
- Không chuyển các ca riêng Windows hoặc phần ngoài phạm vi lọc thành `passed`.

### Not run

- Windows native, Windows CI và mười lượt bắt buộc trên máy chủ kho.
- Toàn bộ `test_dkmt.py` ngoài các nhóm đã nêu.
- Dựng release, `scripts/tl.py --selftest`, `doctrine-scan`, Ruff và `full_mutant_audit`.
- GitHub, push, commit, merge, deploy, LIVE.

Đây là verdict đặc tả. Các gate thi công chưa chạy không được tính đạt.

## 6. Đã kiểm và sạch

### Ghi, xoá và nhận diện

- Dòng 97–102 cập nhật PID và giờ cùng nhau.
- Hai nơi ghi chính nằm tại dòng 1795 và 1882.
- Bốn nơi xoá tại 1462–1467, 1580–1584 và 1590–1594 so cả cặp.
- Các đường cập nhật URL và token giữ lại cặp không thuộc phạm vi chỉnh sửa.
- Hai trường PowerShell được giữ lại. Các đột biến xoá hoặc dùng giờ PowerShell đều bị bắt.
- `g24` đã dựng đúng trạng thái tiến trình tự hết trước lần chạy lại.
- `image_from_stat` đọc đúng trường 22 với dữ liệu đầy đủ và giữ luật zombie kèm số luồng.
- Đường tắt Windows dòng 933–942 dùng cùng giá trị `Process` để kiểm lại và gọi `end`.
- Cả hai nhánh `stop_tracked` chặn chính tiến trình gọi.
- Khe kiểm rồi `kill -9` trên Linux đã khai ở §4.
- Không có bằng chứng đường POST cũ của S17 bị mở rộng bởi thay đổi trong `ask_bridge`.

### Độ phủ đã xác nhận

| Ca | Số đột biến Linux | Bị đúng ca bắt |
|---|---:|---:|
| `g22` | 21 | 21 |
| `g23` | 31 | 31 |
| `g24` | 7 | 7 |
| `g25` | 10 | 10 |
| `g21` | 2 | 2 |
| `g6` | 1 | 1 |
| **Tổng** | **72** | **72** |

### Quản trị và lịch sử

- Ba dòng khai đầu tệp đúng mẫu, không có dòng ADR-0052 cạnh ADR-0055.
- Với cả ADR-0053 và ADR-0055, `git cat-file -e` tại OID khai trả 0, tại cha thứ nhất trả 128 đúng điều kiện. Cả hai OID nằm trên chuỗi first-parent của nền.
- Đếm hunk trên diff đầy đủ được 282 dòng thêm trước `mod tests` và 304 dòng thêm trong phần test.
- PR #1924 có `SHA256SUMS` +5/−5. Bốn đường dẫn `bin/` khớp sản phẩm của `build-release.sh`.
- Khối `nang_tran` có đủ bốn trường quy định. Hiệu lực nâng trần vẫn chờ quyết định có thẩm quyền.
- Đếm lại các lượt từ bảy JSON lịch sử xác nhận ba lớp cần mang vào ở mức 2.

### Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`. Hồ sơ bản thử cũng có script Python chứa `subprocess`.

Dừng tại bước 2. **Windows `required`.**

`windows-desktop.txt` ghi ba lượt 27/27, một lượt đối chứng đột biến xanh và chín đột biến làm `g22` đỏ. Đây là bằng chứng được cung cấp. Chưa đủ để công nhận gate M3 cho ứng viên thi công.

## 7. Không đo được

1. Hành vi native Windows, gồm đổi tên `.exe`, tiến trình khác quyền, lỗi `GetProcessTimes`, thời điểm kết thúc thật và việc cấp lại PID.
2. Tần suất thực tế của nguồn `boot_id` rỗng, `stat` cụt hoặc tên Windows rỗng. S16 sử dụng lỗi có kiểm soát.
3. Tần suất của lịch xen kẽ S21 trên máy thật.
4. Tình trạng hiện tại của hai máy chủ kho và các tệp trạng thái trên đó.
5. Ref `origin/master` vừa fetch theo đúng phép thứ ba của ADR-0053 và ADR-0055. Kiểm cục bộ trên nền được giao chưa thay thế được nghĩa vụ đó.
6. Lease, sổ quyết định, ngân sách và authority hiện hành trên GitHub.
7. Model và effort thực sự phục vụ từng request, mã thoát cuối launcher và băm stdout sau khi tiến trình kết thúc.
8. Bản dựng phát hành cuối cùng và đối chiếu byte với nguồn.

Checkout đầu và cuối có cùng HEAD, tree và index. Không có tệp untracked hoặc ignored dạng tệp phát sinh quan sát được. Thư mục `.codex/` được báo ignored ở cả hai mốc. Phép đo này chỉ chứng minh không có delta tại hai mốc quan sát.

## 8. Quyết định và bàn giao

**Chưa đủ điều kiện đóng băng đặc tả r1.**

Theo ADR-0069 Q3–Q4, ba lớp dưới đây đạt lần xuất hiện thứ ba sau khi tính kế thừa.

```text
lop=tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang loai=dac_ta luot=1
lop=dong-bo-tep-trang-thai-va-thu-tu-tat loai=dac_ta luot=1
lop=mac-ket-khong-ro-va-tu-dong-hoi-phuc loai=dac_ta luot=1
```

Phiên điều phối cần dừng vá, xét lại cách làm và ghi mục sổ mới `xet_lai_cach_lam` neo đúng lượt này theo Q6 trước khi tiếp tục. Chưa chạm lần xuất hiện thứ năm trong packet kế nhiệm. Tỷ lệ hội tụ của chuỗi mới là `N/A`.

Đã ghi và đọc lại đúng tệp `/tmp/claude-0/s/862171019894/scratchpad/w75/runs/553c443e/ket-qua.json`.

SHA-256 bản ghi là `0af78024f55d5f8e01bdc126db8093bf7934b9fdfd011d5e26c1d97a7a7131dd`. Validator Q5 trả `rc=0`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-3",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "e55107034806079c2e56036f79a1119ff41a828ce448cd50a245b1f68a12d20a",
  "luc": "2026-12-26T06:27:09Z",
  "reviewer": {
    "provider": "openai_codex",
    "model_family": "gpt"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "S11", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "S16", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P1"},
    {"id": "S20", "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "muc": "P1"},
    {"id": "S21", "class_slug": "tat-nham-tien-trinh", "muc": "P1"},
    {"id": "S22", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P2"},
    {"id": "S23", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "muc": "P2"}
  ],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "finding_ids": ["S11"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "finding_ids": ["S20"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "finding_ids": ["S16", "S22"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tat-nham-tien-trinh",
      "finding_ids": ["S21"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "finding_ids": ["S23"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested

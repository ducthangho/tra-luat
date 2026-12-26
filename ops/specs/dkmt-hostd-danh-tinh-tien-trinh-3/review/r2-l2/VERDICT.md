VERDICT: changes_requested

# Review đặc tả #1935 r2 — lượt 2

**SHA-256 đặc tả tự tính:** `82b87dfbdab11bec26958264015b62307f5564f94fc8b4941b18d6ec2305c2d2`

**Kết quả: 0 P0, 2 P1, 2 P2, 1 P3.** Năm finding thuộc bốn lớp còn mở.

Bản thử đạt 66/66 ca Rust và bắt đủ 93/93 đột biến đi kèm. Tuy nhiên, tôi tái hiện được hai trường hợp làm mất danh tính tiến trình hoặc tắt nhầm tunnel, cùng chín đột biến bổ sung ngoài §10 lọt toàn bộ 66 ca.

## 1. Phạm vi và nhận dạng

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-hostd-danh-tinh-tien-trinh-3` |
| Revision | 2 |
| Loại | `dac_ta`, lượt 2 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `de20f6d850ac402c5e281207eef424d471bccb4b` |
| Tree | `3bf2ec7df66b166a22ad434eff896ead1b773a92` |
| Nền nghiệm thu | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Blob đặc tả | `da86d3994bdcd04811735624355c319efbdc0427` |
| SHA-256 bản thử | `4ed35f4bfa8f5ae7ac6b8fae761a558a92656242e292ed75bd0ed90e904af76a` |
| Review Class | `sensitive`, khớp classifier |
| Windows | `required` |
| Provider | `openai_codex` |
| Model family | `gpt` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run | `4fa9f7b8f7e94206b4f233e63db08356` |
| Môi trường | Linux x86_64, Cargo 1.83.0, Python 3.13.18, Node v22.24.0 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob Git và tệp checkout đều khớp chỉ thị. Diff từ nền tới HEAD chỉ chứa hồ sơ trong `ops/specs/`. Mã sản phẩm chưa đổi.

Đây là review đặc tả trước khi cấp lease thi công. Không suy ra generation hoặc quyền thi công từ lượt này.

Số dòng Rust bên dưới tính trên `rust/dkmt-hostd/src/supervisor.rs` của bản sao đã áp bản thử, trừ nơi ghi rõ mã nền. Đường dẫn DKMT tính từ `.agents/skills/dieu-khien-may-tinh/`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict r1 lượt 1 trên `1115dd57a77d457a5454ae2228970f284f9d2116`. SHA-256 đặc tả r1 tự tính là `e55107034806079c2e56036f79a1119ff41a828ce448cd50a245b1f68a12d20a`, khớp biên nhận.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S11 | **VÁ HỜ** | 93/93 đột biến bị đúng ca bắt. Đột biến 25 × 200 ms cũng bị `g24`, `g26` bắt. Hai thời hạn cũ đã khai ở §10. Tuy nhiên, chín đột biến bổ sung ngoài §10 qua 66/66. T7 vẫn xanh khi đảo nghĩa ba câu. |
| S16 | **VÁ HỜ** | `boot_id` rỗng và `stat` chỉ có 21 trường đã bị chặn đúng. Trường 22 bị cắt giữa số hoặc tên Linux rỗng vẫn cho kết luận khác tiến trình. Tái hiện hai host cùng sống và tunnel bị quên. |
| S20 | **ĐÃ VÁ THẬT** | `g26` và `rv_host_ends_late` xác nhận host kẹt 50 nhịp hoặc không rõ ở nhịp 10 đều giữ tunnel 200, giữ nguyên tệp và không sinh host. Host hết ở nhịp 10 thì tunnel mới được xử lý. |
| S21 | **VÁ SINH LỖI MỚI** | Chạy lại `race.py` của lượt 1, `stop` đã giữ B và tunnel 201. Tuy nhiên, `start` thêm một lần đọc tách rời việc kiểm host và chọn tunnel. Cùng lịch thay B ở lần lấy khoá thứ tư, nền giữ 201, r2 tắt 201. |
| S22 | **ĐÃ VÁ THẬT** | Tám tổ hợp `refresh-token` theo hai vai, hai chế độ, hai trạng thái sức khỏe đều dừng trước `/health`, không đồng bộ, không push, giữ nguyên tệp. Bốn tổ hợp `status` cho đúng giá trị theo vai và chế độ. |
| S23 | **VÁ HỜ** | Đã có E2, E3 và mô tả rủi ro bản mới ghi thiếu giờ. Tuy nhiên danh sách xin duyệt ở dòng 35 vẫn hứa quá rộng. Thử với `node` do reviewer mở, sai giờ thì sống, thiếu giờ thì bị tắt. Chỉ host lệch giờ vẫn cho `TunnelReady=true`. |

S24 là biểu hiện mới của lớp xử lý trạng thái không rõ, ở bước xuất kết quả sau khi đã xử lý lệnh.

## 3. Bảng lớp

Nguồn đo chung là `reviewed_sha` và bản thử có băm ghi ở §1.

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất |
|---|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi nghĩa vụ hành vi có phép kiểm phân biệt được kết quả đúng và sai hoặc khai rõ giới hạn. | 5 tiểu mục §2, 8 hàng T1–T8, 93 đột biến Linux, 9 Windows đọc mã, 18 đột biến Rust bổ sung, 4 cụm T7 | S11 | mo | P2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | PID và giờ đổi cùng nhau, host phải hết trước khi xử lý tunnel thuộc host ấy. | 2 nơi ghi, 4 nơi xoá, 4 lời gọi chờ chung, 1 vòng chờ dừng êm | — | dong | — |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Thiếu bằng chứng nhận diện không được biến thành đã hết hoặc thành công trái hợp đồng. | 6 bước phân loại, 5 nhóm hành vi §2.5, 2 vai, 2 nền tảng, 5 đường gọi `status_json` từ lệnh thay đổi trạng thái hoặc nhánh liên quan | S16, S24 | mo | P1 |
| `tat-nham-tien-trinh` | Lệnh cũ chỉ xử lý tiến trình của phiên đã xác nhận. | 2 đường dừng host, 2 đường tắt tunnel, 2 đường tắt child, 3 thời điểm thay host trên cả nền và bản thử | S21 | mo | P1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Phạm vi, số đo, lịch sử và danh sách xin duyệt phải đúng và nhất quán. | L1–L7, 6 ADR, 6 đường dẫn, 8 biên nhận lịch sử | S23 | mo | P3 |

Không mở slug mới. S16 và S24 cùng thuộc lớp xử lý trạng thái không rõ, nhưng cần ca kiểm riêng vì một lỗi nằm ở nguồn dữ liệu, lỗi kia nằm ở bước chuyển kết quả thành JSON.

## 4. Chi tiết finding

### S16 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**Dữ liệu `stat` bị cắt giữa trường 22 hoặc thiếu tên vẫn có thể làm hệ thống quên tiến trình đang sống.**

**Chỗ.** Đặc tả dòng 68–73, 98–110, 161, 206–213. Rust dòng 882–903, 916–933, 1397–1402, 1597–1619, 1797–1806 và 3388–3404.

`image_from_stat` ở dòng 899 chấp nhận tên rỗng giữa hai dấu ngoặc. Dòng 902 chỉ yêu cầu phần còn lại của trường 22 phân tích được thành số.

Vì vậy, một số bị cắt mất chữ số cuối vẫn được dùng làm giờ khởi động. `judge` dòng 932 so giờ chưa đầy đủ với giờ đã ghi và trả `Ok(false)`.

#### Bằng chứng tự đo

Với cùng một mẫu `stat` và giờ đã ghi có ticks `9876`:

| Trường 22 đọc được | Kết quả |
|---|---|
| `9876` đầy đủ | `Ok(true)` |
| `987` | `Ok(false)` |
| `98` | `Ok(false)` |
| Rỗng | `Err`, không rõ |

Sau đó tôi dựng host `direct` thật với Desktop Commander giả, cổng và thư mục riêng. Chỉ thay kết quả đọc dữ liệu hệ điều hành trong bản sao thử.

| Nguồn dữ liệu | `stop --force` | `start` đổi cổng sau khi khôi phục tệp |
|---|---|---|
| `boot_id` rỗng | rc=1, giữ 279, nguyên byte | rc=1, giữ 279 |
| `stat` 21 trường | rc=1, giữ 579, nguyên byte | rc=1, giữ 579 |
| Trường 22 mất chữ số cuối | rc=0, xoá 879 dù host còn phục vụ | rc=0, host 879 và 901 cùng sống |
| Tên rỗng, tệp cũ thiếu giờ | rc=0, xoá 1203 dù host còn phục vụ | rc=0, host 1203 và 1226 cùng sống |

Với tiến trình thử đóng vai tunnel, hai dạng dữ liệu cuối cho `TunnelReady=false`, `stop rc=0`, PID trên đĩa về 0 trong khi tiến trình vẫn sống. Hai dạng đầu cho `TunnelReady=null`, `stop rc=1` và giữ PID.

Đã kiểm các tiến trình host thử đều hết sau khi dọn.

Còn một điểm cần chốt cho Windows. `image_unless_ended(258, Some(0), None)` trả `Some("")` trong phép đo hàm thuần. Dòng 928 trên Windows coi tên rỗng này là của mình với tệp thiếu giờ. Cần ghi rõ ngoại lệ tiến trình đang kết thúc so với câu “không đọc được tên thì không rõ” của §2.2 bước 4. Chưa đo native Windows cho nhánh này.

**Vá cả lớp.** Quy định điều kiện dữ liệu đầy đủ trước khi được phép kết luận khác tiến trình. Với Linux, kiểm tên và biên kết thúc trường 22 trên cấu trúc `stat` thực tế. Giữ riêng trường hợp PID không tồn tại và zombie đã hết. Với Windows, phân biệt tên không đọc được và trạng thái đang kết thúc mà nền cố ý duy trì.

**Đột biến khoá lớp.** Cắt lần lượt từng chữ số cuối của ticks, bỏ tên trong ngoặc, làm thiếu số luồng, cắt `boot_id` ở các độ dài 0–35. Kiểm cả hai vai, cả tệp mới và cũ, trạng thái còn lại trên đĩa và số lần mở tiến trình.

**Rủi ro khi vá.** Quy tắc quá chặt có thể làm kẹt trạng thái sau khi tiến trình đã hết. Cần đối chứng `ENOENT`, `ESRCH`, zombie một luồng và nhiều luồng.

### S21 · P1 · `tat-nham-tien-trinh`

**`start` kiểm host trên một bản ghi rồi chọn tunnel từ bản ghi khác.**

**Chỗ.** Đặc tả dòng 39, 96–100, 137, 151, 165. Rust dòng 1455–1475, 1478–1493, 3583–3594. Nền dòng 1264–1292.

Sau khi chờ host cũ hết, dòng 1464 đọc lại tệp và dòng 1465 kiểm host thay thế. Dòng 1471 lại đọc tệp lần nữa. Lần này chỉ kiểm `Setup`, sau đó lấy tunnel và tắt nó.

Host mới có thể cùng `Setup` với host cũ và sở hữu một tunnel hoàn toàn mới.

#### Bằng chứng A/B tự đo

Trạng thái đầu là host A PID 100, chưa có tunnel sống. Lệnh ngoài yêu cầu đổi cổng. Sau khi A hết, một `start` khác ghi B PID 101 và tunnel mới PID 201 với cấu hình cũ.

Dùng hook ở lần lấy khoá thứ tư, chạy cùng kịch bản trên nền và bản thử.

| Bản | `--force` | Lần tắt 201 | B còn sống | Tunnel 201 còn sống |
|---|---|---:|---|---|
| Nền | Có | 0 | Có | Có |
| Nền | Không | 0 | Có | Có |
| R2 | Có | 1 | Có | **Không** |
| R2 | Không | 1 | Có | **Không** |

Ở r2, lệnh ngoài cuối cùng báo lỗi do host B đang chạy. Tệp còn `101/201`, nhưng tunnel 201 đã bị tắt.

Đối chứng cho B xuất hiện ở lần lấy khoá thứ ba cho thấy r2 đã nhường đúng. `race.py` của lượt 1 cũng xác nhận `stop` đã giữ B.

Đây là trường hợp §4 chưa mô tả đúng. B mở tunnel 201 mới sau lần xác nhận host. B không nhận lại chính tunnel cũ đang bị tắt. Lịch này có kết quả xấu hơn nền.

Tôi cũng kiểm thời điểm thay host trong `try_dc`. Cả nền và r2 đều chọn host mới làm mục tiêu ở lịch đó. Không dùng kết quả này để mở lại S17.

**Vá cả lớp.** Quy định rõ việc xác nhận phiên host và lựa chọn tunnel sau lần chờ phải dựa trên cùng trạng thái đã kiểm. Nếu đọc lại để chọn mục tiêu mới, phải xác nhận lại host cùng bản ghi ấy. Giữ điều kiện so cả PID và giờ khi xoá.

**Đột biến khoá lớp.** Thay B trước và sau lần xác nhận host, với PID mới và PID được dùng lại. Tách lần kiểm host khỏi lần chọn tunnel phải làm đỏ khẳng định về sự sống của tunnel B.

**Rủi ro khi vá.** Dùng lại tunnel quá cũ sẽ bỏ sót tunnel cuối cùng do chính A tạo trước khi thoát. Giữ ca `g26e` và đối chứng `g6j`.

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**Bộ nghiệm thu vẫn bỏ lọt các vi phạm §2.2–§2.5 và phép đo tài liệu không đạt L6.**

**Chỗ.** Đặc tả dòng 68–110, 157–174, 206–213. Rust dòng 890–902, 962–969, 992, 1401, 1465, 1607, 1647–1648, 3386–3405, 3527–3536, 3583–3615 và 3619–3710. Tài liệu `references/devtunnel.md` dòng 52.

Tôi chạy 18 đột biến bổ sung trên toàn bộ 66 ca Rust. Bảy bản bị bắt. Mười một bản qua 66/66, trong đó hai bản thay thời hạn đã được khai ở §10.

Chín bản còn lại đều làm đỏ đúng ca bổ sung do tôi dựng trong scratch. Bản đối chứng chưa đột biến đạt 9/9. Mỗi bản đột biến trả `rc=101`, 8 đạt và 1 đỏ.

| Đột biến lọt 66/66 | Ca bổ sung bắt được |
|---|---|
| `start` coi lỗi nhận diện B sau lần chờ là `false` | `rv_new_host_unreadable` |
| `stop` coi lỗi nhận diện B sau lần chờ là `false` | `rv_new_host_unreadable` |
| `stop` coi lỗi ấy là `true` rồi báo thành công | `rv_new_host_unreadable` |
| Chấp nhận số luồng thiếu hoặc hỏng bằng giá trị mặc định | `rv_threads` |
| Chấp nhận `boot_id` từ 9 ký tự | `rv_boot` |
| Hỏi `/health` trước khi `refresh-token` kiểm danh tính | `rv_refresh_direct` |
| Xen kẽ 50 và 150 ms, vẫn đủ 50 lần và 5 giây | `rv_spacing` |
| Bỏ kiểm ban đầu của `start` khi tệp đang ở chế độ `direct` | `rv_start_direct` |
| Bỏ chốt chính tiến trình gọi trên đường dừng êm | `rv_self` |

Ba đột biến đầu cho thấy hậu quả cụ thể khi B vừa thay A và lỗi quan sát PID 101 chỉ xảy ra một lần.

| Đột biến | Kết quả |
|---|---|
| `start` nuốt lỗi thành `false` | Tắt 201, sau đó báo lỗi vì B vẫn chạy |
| `stop` nuốt lỗi thành `false` | Tắt 201, xoá cặp, báo thành công |
| `stop` nuốt lỗi thành `true` | Giữ 201, báo thành công dù danh tính không rõ |

Bản đối chứng giữ tunnel và trả lỗi ở cả hai lệnh.

Đột biến bỏ kiểm ban đầu khi `direct` cũng đáng lưu ý. Lỗi PID host 100 vẫn được phát hiện về sau, nhưng tunnel 200 đã bị tắt. Chỉ kiểm mã thoát cuối không phát hiện được hành vi sai này.

#### T7 không đạt L6

Tự chạy `rg -cF` cho từng cụm trong đặc tả.

| Nội dung | Số khớp a/b/c/d |
|---|---|
| Nền | 0/0/0/0 |
| Bản thử | 1/1/1/1 |
| Xoá trắng | 0/0/0/0 |
| Ngắt dòng giữa “cũ là” và “đã hết” | 0/1/1/1 |
| Đổi “Không đọc được giờ” thành “Đọc được giờ” | **1/1/1/1** |
| Đổi “Lệch giờ nghĩa” thành “Trùng giờ nghĩa” | **1/1/1/1** |
| Đổi “báo lỗi và giữ PID” thành “báo thành công và quên PID” | **1/1/1/1** |

Mỗi phép đổi hậu tố bên trong chính cụm được chọn đều làm cụm đó về 0. Tuy nhiên, ba phép đảo nghĩa toàn câu bên ngoài cụm vẫn qua đủ bốn phép đếm.

L6(b) yêu cầu kiểm toàn bộ lời khẳng định và xử lý việc ngắt dòng. T7 chưa khai điều kiện miễn tương ứng.

**Vá cả lớp.** Đưa vào tiêu chí nghiệm thu bảng nghĩa vụ theo nguồn quan sát, vai, chế độ, thời điểm quan sát, lỗi thoáng qua và hiệu ứng phụ. Kiểm từng khoảng nghỉ, thứ tự gọi và trạng thái tiến trình thật hoặc giả. Với T7, nối khoảng trắng trong từng đoạn và kiểm trọn lời khẳng định, bao gồm điều kiện và kết quả.

**Đột biến khoá lớp.** Giữ chín trường hợp trên, ba phép đảo nghĩa tài liệu, đối chứng ngắt dòng giữ nghĩa và các ca của S16, S21, S24.

**Rủi ro khi vá.** Thêm quá nhiều ca riêng có thể vượt trần kích thước. Có thể dùng bảng dữ liệu chung cho các tổ hợp cùng cơ chế. Không bỏ các đối chứng âm đã có.

### S24 · P2 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**Kết quả `start` và `stop` có thể thành công khi lần hỏi danh tính cuối cùng trả không rõ.**

**Chỗ.** Đặc tả dòng 36, 99, 106–108. Rust dòng 1130–1145, 1391–1393, 1508–1526, 1607–1609 và 1621.

`status_json` chuyển lỗi nhận diện tunnel thành `null` bằng `.ok()`. Đây là hành vi được yêu cầu cho lệnh `status`.

Tuy nhiên, `cmd_start` cũng gọi hàm này sau khi `start` trả thành công. `stop` dùng cùng hàm khi nhường host thay thế và khi xuất kết quả cuối.

§2.5 lại yêu cầu `start` và `stop` dừng với lỗi ở các lần hỏi sau, kể cả lỗi chỉ xảy ra một lần.

#### Bằng chứng tự đo

Dùng `Fake`, đặt lỗi một lần tại bước xuất trạng thái, sau các lần hỏi phục vụ quyết định.

| Kịch bản | Kết quả quan sát |
|---|---|
| `start` dùng lại host khỏe | `Ok`, `TunnelReady=null`, tệp đã đổi, đồng bộ 1 lần |
| `start` phải mở host | `Ok`, `TunnelReady=null`, sinh host 1 lần, đồng bộ 1 lần |
| `stop` nhường B, tunnel B không rõ | `Ok`, `TunnelReady=null`, tunnel B còn sống |

Cả ba trường hợp đều tiêu thụ đúng lỗi một lần. Lệnh `status` độc lập vẫn cần được phép trả `null`.

Hợp đồng hiện chưa phân biệt lần hỏi dùng để quyết định hành động và lần hỏi chỉ để trình bày kết quả. Đặc biệt, khi lỗi xảy ra lần đầu sau khi đã sinh host thì yêu cầu “không sinh host” không thể áp hồi tố.

**Vá cả lớp.** Chốt trong §2.5 phạm vi của lời hứa dừng trước hành động. Quy định riêng cách xuất kết quả sau khi hành động đã hoàn tất, kể cả nhánh nhường host B của §2.4. Nếu mọi lần hỏi của lệnh thay đổi trạng thái đều phải trả lỗi, đường xuất kết quả phải giữ được lỗi đó.

**Đột biến khoá lớp.** Gây lỗi đúng lần hỏi cuối cho nhánh dùng lại host, sinh host và nhường B. Kiểm mã trả về, `TunnelReady`, số lần sinh, đồng bộ và dữ liệu đã ghi theo hợp đồng đã chốt.

**Rủi ro khi vá.** Báo lỗi sau khi đã sinh host có thể khiến người dùng chạy lại lệnh. Ca chạy lại phải xác nhận không mở thêm host hoặc tunnel.

### S23 · P3 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Danh sách hành vi xin chủ kho duyệt vẫn rộng hơn các điều kiện đã khai ở E3 và §2.2.**

**Chỗ.** Đặc tả dòng 33–36, 45–46, 62, 71, 139 và 187–192. Rust dòng 926–932, 936–937 và 1144–1146.

Đã xác nhận khối nâng trần có mã E2, đủ bốn trường. E3 và tài liệu đã nói tới cả bản mới ghi thiếu giờ.

Tuy nhiên, dòng 35 vẫn khẳng định chung rằng PID cũ rơi vào chương trình khác thì không lệnh nào tắt chương trình ấy và `TunnelReady=false`.

Tự đo bằng hai tiến trình `node` thử do tôi mở:

| Bản ghi | `stop --force` | Tiến trình |
|---|---|---|
| Có giờ khác giờ thực | rc=0 | Còn sống |
| Thiếu giờ | rc=0 | Bị tắt, `poll=-9` |

Tôi cũng gây lỗi đọc `boot_id` lúc mở host mới. PID 282 phục vụ bình thường, thiếu `mcpStartId`. Chạy lại `start` khi khỏe vẫn giữ PID 282 và thiếu trường này.

Trong `rv_oldname`, chỉ cặp host lệch giờ còn tunnel 200 đúng cặp thì `TunnelReady=true`.

Đây là P3 vì quy tắc vận hành và rủi ro đã được khai ở E3. Phần còn lại là đồng bộ danh sách xin duyệt với quy tắc ấy.

**Vá cả lớp.** Giới hạn lời hứa không tắt nhầm ở dòng 35 theo điều kiện có giờ và đủ dữ liệu nhận diện. Chỉ nói `TunnelReady=false` khi PID bị thay thuộc vai tunnel trong chế độ có tunnel.

**Đột biến khoá lớp.** Bỏ điều kiện có giờ hoặc đổi vai host thành tunnel trong danh sách hành vi. Đối chiếu với hai ca nêu trên phải bác lời khai sai.

**Rủi ro khi vá.** Không để việc sửa câu chữ làm mất cảnh báo E3 về bản mới ghi thiếu giờ.

## 5. Lệnh đã chạy và kết quả

Các bản sao, script, Cargo target và log nằm dưới `../nhap5`. Các lệnh Cargo dùng `+1.83.0` và `--offline`.

### Passed

| Lệnh hoặc phép đo | rc | Bằng chứng |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối lượt |
| `git diff --exit-code`, `git diff --exit-code --cached` | 0 | Checkout và index sạch |
| `git status --porcelain --untracked-files=all --ignored` | 0 | Không có dòng kết quả |
| `sha256sum` và `git show HEAD:<spec>` | 0 | Cùng băm `82b87dfb…c2d2` |
| `git diff --exit-code 93ada13 HEAD -- .agents/skills/dieu-khien-may-tinh` | 0 | Mã sản phẩm không đổi |
| `_tinh_lop_tu_write_set` | 0 | Sáu đường dẫn, `sensitive` |
| `git archive 93ada13`, `git apply --check`, `git apply` | 0 | Áp được bản thử |
| `git apply --check --whitespace=error-all` trên bản sao nền | 0 | Không lỗi khoảng trắng của dòng sản phẩm thêm |
| `cargo +1.83.0 test --locked --offline` | 0 | 66 passed, 0 failed, 0 ignored |
| `cargo +1.83.0 build --locked --offline` | 0 | Dựng được host thử |
| `python3 -B dot-bien.py <rust> <nhap5>` | 0 | 93/93 đúng ca đích |
| `python3 -B audit.py` | 0 | 93 băm nguồn khác nhau, đủ 93 mã con 101 và đúng tên ca đỏ |
| `python3 -B more.py` | 0 | 18 đột biến, 7 bị bắt, 11 lọt |
| `python3 -B guard.py` | 0 | Đối chứng 9/9 và chín bản đột biến đều đỏ đúng ca mục tiêu |
| `python3 -B race.py` | 0 | Đường `stop` cũ của S21 đã giữ B |
| `python3 -B compare.py` | 0 | Đối chứng nền và r2 tại ba thời điểm thay B |
| `python3 -B data.py` | 0 | Tái hiện S16 trên host thử và xác nhận dọn tiến trình |
| `python3 -B replay.py` | 0 | Đối chiếu vai tunnel và lúc ghi thiếu giờ |
| `python3 -B tailcase.py` | 0 | Ba ca quan sát cho S16, S23, S24 |
| `python3 -B legacy.py` | 0 | Đối chứng hai tiến trình `node` thử |
| `test_dkmt.py --only hostd:` | 0 | 12/12 |
| `test_dkmt.py --only docs:` | 0 | 4/4 trên nền và bản thử |
| `test_dkmt.py --only bin:` trên nền | 0 | 1/1 |
| Áp `dot-bien-windows.py` trên bản sao | 0 | Chín tên khớp chín lần `g22` đỏ trong log Windows |
| `packet_loop.py kiem-verdict <ket-qua.json> --truoc <dac_ta-1.json>` | 0 | `HỢP LỆ`, kiểm trước và sau khi ghi |

Các script phản chứng trả 0 khi thực hiện thành công phép đo. Hành vi sai quan sát được đã ghi trong từng finding.

### Failed

| Lệnh | rc | Kết quả |
|---|---:|---|
| `python3 -B scripts/test_dkmt.py --hostd <host-thử>` | 1 | 2071/2072, chỉ đỏ `bin:matches_its_sums` |
| `test_dkmt.py --only bin:` trên bản thử | 1 | `rust/ changed: run build-release.sh`, đúng đối chứng T8 |
| `git diff --check HEAD^ HEAD` | 2 | 17 dòng khoảng trắng trong chính `ban-thu.patch`, đều là dòng ngữ cảnh |
| `git rev-parse --verify origin/master` | 128 | Clone không có ref này |
| Lần đầu `data.py` | 1 | Lỗi kiểu `bytes`/`str` trong script đo, đã sửa trong scratch và chạy lại thành công |
| Lần đầu kiểm nhóm tài liệu và bin | 1 | Bản sao thiếu adapter Claude và workflow, đã bổ sung từ đúng nền rồi đo lại |

`git diff --no-index --numstat` trả 1 do hai cây khác nhau, cho đúng Rust +739/−131 và tài liệu +1/−0. `git diff --no-index --check` trả 1, không in lỗi khoảng trắng. Các mã 101 của Rust trên đột biến là kết quả âm có chủ đích.

### Skipped

- Bộ 66 ca Rust Linux có 0 ca `ignored`.
- Các ca lọc ngoài phạm vi chạy của từng đột biến không được tính là đã kiểm.

### Not run

- Windows native, Windows CI và mười lượt bắt buộc trên máy chủ kho.
- `build-release.sh --check`, dựng release, `scripts/tl.py --selftest`, `doctrine-scan`, Ruff và `full_mutant_audit`.
- GitHub, commit, push, merge, deploy và LIVE.

Các gate thi công chưa chạy không được tính đạt.

## 6. Đã kiểm và sạch

### Đồng bộ PID và giờ

- Dòng 97–102 gán PID và giờ cùng nhau.
- Hai nơi ghi ở dòng 1820 và 1907 dùng cặp danh tính.
- Bốn nơi xoá ở dòng 1483–1487, 1601–1605 và 1615–1619 so cả cặp.
- Hai trường giờ PowerShell vẫn được giữ và không tham gia so danh tính.
- Các nơi ghi URL và token giữ cặp ngoài phạm vi chỉnh sửa.
- Các dòng PowerShell 667–670, 1009–1020 và 1086–1097 phù hợp mô tả §4.

### Thứ tự dừng và nhận diện

- `start` đã chờ host trước khi xử lý tunnel.
- `stop` đã chờ từng vai và ghi phần host hoàn tất khi tunnel chưa hết.
- `g24` kiểm số lần nghỉ, tổng thời gian và chạy lại sau khi tiến trình tự hết.
- `refresh-token` hỏi cả hai vai ở cả hai chế độ.
- `status` trả `null` khi tunnel không rõ.
- Windows dòng 945–946 kiểm lại trên chính giá trị `Process` dùng để gọi `end`.
- Chốt không tắt chính tiến trình gọi tồn tại trên cả hai nền tảng.
- Hàm `ask_bridge` trên nền và r2 cùng SHA-256 `3838d68613e9603dd1df382ece3865d7083c3b3600201ba192f6275dd3c99dbf`. Không mở lại S17 cho đường POST đã tách.

### Độ phủ đột biến được cung cấp

| Ca | Đột biến | Đúng ca bắt |
|---|---:|---:|
| `g22` | 32 | 32 |
| `g23` | 28 | 28 |
| `g24` | 7 | 7 |
| `g25` | 15 | 15 |
| `g26` | 9 | 9 |
| `g21` | 2 | 2 |
| **Tổng** | **93** | **93** |

### Quản trị và kích thước

- Ba dòng khai đầu tệp đúng mẫu. Không có dòng ADR-0052 cạnh ADR-0055.
- Với cả ADR-0053 và ADR-0055, kiểm tệp ở OID khai trả 0, ở cha thứ nhất trả 128. Hai OID đều thuộc chuỗi first-parent của nền được giao.
- Tự đếm được 310 dòng sản xuất và 429 dòng test thêm trong Rust.
- PR #1924 tại `c404dd5` có `SHA256SUMS` +5/−5.
- Ước lượng 739 + 1 + 5 = 745 dòng thêm, vượt 295 dòng so với trần 450 đang được viện dẫn. Khối `nang_tran` đề nghị 6 tệp/800 dòng và có đủ bốn trường.
- Kích thước không thuộc bốn trục bị cấm nâng của ADR-0069 Q2–Q3.
- Đếm lại bốn JSON của #1867 tại `11d657e`, ba JSON của #1875 và JSON lượt 1 của #1935. Ba lớp chính được quy đổi về hai lần xuất hiện khi kế thừa, phù hợp §9.

Việc kiểm OID trên nền cục bộ chưa thay thế phép kiểm `origin/master` vừa fetch. Theo quy tắc fail-closed của ADR-0053 và ADR-0055, chưa được dùng lượt này để xác nhận hiệu lực trần nâng hoặc quyền nâng trần.

### Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`. Hồ sơ cũng có mã Python sử dụng `subprocess`.

Dừng tại bước 2. **Windows `required`.**

`windows-desktop.txt` ghi ba lượt 28/28, một lượt đối chứng đột biến xanh và chín đột biến làm `g22` đỏ. Tôi đã đối chiếu tên đột biến và mã Windows. Bằng chứng được cung cấp chưa đủ để công nhận gate M3 cho ứng viên thi công.

## 7. Không đo được

1. Ba mục sổ `xet_lai_cach_lam` của lượt 1 trên Issue #1935. Không gọi GitHub theo chỉ thị.
2. Windows native, đặc biệt trạng thái tiến trình đang thoát nhưng mất tên, tiến trình khác quyền, lỗi `GetProcessTimes`, đổi tên chương trình và cấp lại PID thật.
3. Tần suất tự nhiên của các dạng dữ liệu `stat` bị cắt. S16 dùng lỗi có kiểm soát.
4. Xác suất xuất hiện lịch xen kẽ của S21 trên máy thật.
5. Trạng thái hai máy chủ kho và các tệp đang phục vụ trên đó.
6. Ref `origin/master` vừa fetch, lease, ngân sách và authority hiện hành.
7. Model và effort thực sự phục vụ từng request, mã thoát cuối launcher và băm stdout khi writer kết thúc.
8. Bản dựng phát hành cuối cùng và độ khớp byte với nguồn.

Checkout đầu và cuối có cùng HEAD, tree và index, không phát sinh tệp untracked hay ignored quan sát được. Kết quả này chỉ chứng minh không có delta tại hai mốc kiểm.

## 8. Quyết định và bàn giao

**Chưa đủ điều kiện đóng băng đặc tả r2.**

Theo ADR-0069 Q4 và lịch sử §9:

| Lớp | Số lần sau lượt này |
|---|---:|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 4 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 4 |
| `tat-nham-tien-trinh` | 3 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 3 |

Tỷ lệ hội tụ của chuyển tiếp lượt 1 → 2 là **1/5 = 20%**. Có một chuyển tiếp dưới 50%. Chưa đủ hai chuyển tiếp liên tiếp để kích hoạt dừng cứng theo tỷ lệ.

Bốn lớp có finding lượt này cần mục sổ mới theo Q4–Q6.

```text
lop=tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang loai=dac_ta luot=2
lop=mac-ket-khong-ro-va-tu-dong-hoi-phuc loai=dac_ta luot=2
lop=tat-nham-tien-trinh loai=dac_ta luot=2
lop=tuan-thu-luat-dac-ta-va-quan-tri loai=dac_ta luot=2
```

Phiên điều phối cần dừng vá và xét lại cách làm theo ADR-0068, ADR-0069. Hai lớp đã đạt lần thứ tư sẽ chạm dừng cứng nếu xuất hiện thêm lần nữa.

Đã ghi và đọc lại tệp `/tmp/claude-0/s/862171019894/scratchpad/w75/runs/4fa9f7b8/ket-qua.json`.

- Kích thước 3216 byte.
- SHA-256 `d4f9232597aec973886784dc0c9883594ced545554ef82e2ae3c1da39c96d789`.
- Validator Q5 với `--truoc` trả `rc=0`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-3",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "82b87dfbdab11bec26958264015b62307f5564f94fc8b4941b18d6ec2305c2d2",
  "luc": "2026-12-26T06:50:50Z",
  "reviewer": {"provider": "openai_codex", "model_family": "gpt"},
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "S11", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "S16", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P1"},
    {"id": "S21", "class_slug": "tat-nham-tien-trinh", "muc": "P1"},
    {"id": "S23", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "muc": "P3"},
    {"id": "S24", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P2"}
  ],
  "bang_lop": [
    {"class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "finding_ids": ["S11"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "finding_ids": ["S16", "S24"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tat-nham-tien-trinh", "finding_ids": ["S21"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "finding_ids": ["S23"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "S11", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "nhan": "VÁ HỜ", "bang_chung": "93/93 đúng ca đỏ. Chín đột biến ngoài §10 qua 66/66, từng bản đỏ với ca riêng. T7 vẫn xanh khi đảo nghĩa ba câu."},
    {"finding_id_truoc": "S16", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "nhan": "VÁ HỜ", "bang_chung": "boot_id rỗng và stat 21 trường đã bị chặn. Cắt 9876 còn 987 cho Ok(false). Với giờ cụt hoặc tên rỗng, stop xoá PID và start mở host thứ hai."},
    {"finding_id_truoc": "S20", "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "g26 và rv_host_ends_late giữ tunnel 200, tệp nguyên và spawn=0 khi host kẹt 50 nhịp hoặc không rõ ở nhịp 10."},
    {"finding_id_truoc": "S21", "class_slug": "tat-nham-tien-trinh", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "stop giữ B ở lịch cũ. Khi B ghi 101/201 giữa hai lần đọc của start, nền không tắt 201, r2 tắt 201 cả khi có và không có force."},
    {"finding_id_truoc": "S22", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Tám tổ hợp refresh-token đều báo lỗi trước health, không sync hay push, tệp nguyên. Bốn ca status cho đúng giá trị theo vai và chế độ."},
    {"finding_id_truoc": "S23", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "nhan": "VÁ HỜ", "bang_chung": "E2 và E3 đã rõ. Dòng 35 vẫn hứa quá rộng. Với node thử, lệch giờ thì sống, thiếu giờ thì bị tắt. Chỉ host lệch giờ vẫn cho TunnelReady=true."}
  ]
}
```

KET_LUAN: changes_requested

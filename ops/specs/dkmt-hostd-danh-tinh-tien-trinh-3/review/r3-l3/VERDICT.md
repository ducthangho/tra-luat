VERDICT: changes_requested

**SHA-256 đặc tả tự tính:** `a17dd399b8ba30f93ba61d2131b3ef325bd4f98aec8b414c15ebc26964f0b738`

# Review đặc tả #1935 r3 — lượt 3

**Kết quả: 0 P0, 2 P1, 1 P2, 1 P3.** Bốn lớp còn mở.

Bản thử đạt 66/66 ca Rust và bắt đủ 108/108 đột biến được cung cấp. Tôi vẫn tái hiện được một hồi quy tắt nhầm host bằng tiến trình Linux thật, một trường hợp quên host khi mô phỏng kết quả nhận diện Windows và chín đột biến bổ sung lọt bộ nghiệm thu.

**Hai lớp đã chạm lần xuất hiện thứ năm. ADR-0069 Q4 yêu cầu dừng cứng và tách packet.**

## 1. Phạm vi và nhận dạng

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-hostd-danh-tinh-tien-trinh-3` |
| Revision | 3 |
| Loại | `dac_ta`, lượt 3 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `18f495abdadf0f5d6a2ee5a2a56193c04edb08ad` |
| Tree | `3fa7d132e3f4b66d79a3ec75953bb5c40c6dee5d` |
| Nền nghiệm thu | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Blob đặc tả | `13b5ffff4ce08dd16834f3f87698568bf7220017` |
| SHA-256 bản thử | `a63c3d0a033e7b7bd4c55a7b6ad7a3e7239aeb7e46be4f157222b55cb2261acf` |
| Review Class | `sensitive`, khớp classifier |
| Windows | `required` |
| Provider | `openai_codex` |
| Model family | `gpt` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run | `bb50ff2b9cfa46ad85752ea3472a4a7c` |
| Môi trường | Linux x86_64, Cargo 1.83.0, Python 3.13.18, Node v22.24.0 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob Git và băm tệp checkout khớp chỉ thị. Mã sản phẩm không đổi so với nền.

Đây là review đặc tả trước lease thi công. Không suy ra generation hoặc quyền thi công từ lượt này.

Dòng Rust dưới đây tính trên `rust/dkmt-hostd/src/supervisor.rs` của bản sao đã áp bản thử, trừ nơi ghi rõ mã nền. Các đường dẫn DKMT tính từ `.agents/skills/dieu-khien-may-tinh/`.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn là verdict r2 lượt 2 trên `de20f6d850ac402c5e281207eef424d471bccb4b`. SHA-256 đặc tả r2 tự tính là `82b87dfbdab11bec26958264015b62307f5564f94fc8b4941b18d6ec2305c2d2`, khớp biên nhận.

| Finding | Phân loại | Bằng chứng tự đo |
|---|---|---|
| S11 | **VÁ HỜ** | 108/108 đột biến bị đúng ca bắt, gồm đủ chín đột biến lượt 2. Tuy nhiên 9/16 đột biến bổ sung qua cả 66 ca Rust và 12 ca `hostd:`. T7 còn nối qua dòng chỉ chứa dấu cách. |
| S16 | **ĐÃ VÁ THẬT** | Dựng lại bốn dạng dữ liệu thiếu trên host Linux thử. Cả tám lần `stop` hoặc `start` đều trả 1, giữ nguyên từng byte và host cũ vẫn phục vụ. Ngoại lệ Windows khi tiến trình đang kết thúc đã được khai rõ. |
| S21 | **VÁ HỜ** | Lịch thay B ở lần lấy khoá thứ ba và thứ tư đã giữ tunnel 201. Tuy nhiên, khi A hết trước `dc_entry` và B được mở tại đó, nền giữ B còn r3 dừng B. Tái hiện được bằng cả máy giả và tiến trình thật, có và không có `--force`. |
| S23 | **VÁ HỜ** | Đã giới hạn lời hứa theo bản ghi có giờ và đúng vai. Vẫn còn khác biệt giữa danh sách xin duyệt, đoạn tài liệu bắt buộc và hành vi thực tế khi `direct` hoặc khi thiếu cả giờ ghi lẫn giờ đọc. |
| S24 | **ĐÃ VÁ THẬT** | Dùng lại host, sinh host và nhường B đều thành công với `TunnelReady=null` khi lỗi chỉ xảy ra ở bước trình bày. Hai nhánh `start` sinh lần lượt 0 và 1 host, đồng bộ đúng một lần. |

S25 là biểu hiện mới của lớp `mac-ket-khong-ro-va-tu-dong-hoi-phuc`. Nó phát sinh từ quy tắc loại trừ theo tên khi Windows không mở được tiến trình. S16 liên quan dữ liệu quan sát bị thiếu hoặc bị cắt.

## 3. Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất |
|---|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi nghĩa vụ hành vi phải có phép đo phân biệt đúng và sai hoặc khai giới hạn. | 5 tiểu mục §2, 8 hàng T1–T8, 108 đột biến Linux, 16 đột biến bổ sung, 9 đột biến Windows đọc mã, 11 biến thể T7 | S11 | mo | P2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | PID và giờ đổi cùng nhau, xử lý xong host trước tunnel và chỉ quên đúng cặp đã xử lý. | 2 nơi ghi, 4 nơi xoá, 4 lời gọi chờ chung, 1 vòng chờ dừng êm | — | dong | — |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Thiếu bằng chứng nhận diện không được biến thành kết luận đã hết gây mất host hoặc mở trùng. | 6 bước §2.2, 5 nhóm §2.5, 2 vai, 2 nền tảng, 4 dạng dữ liệu Linux, 2 tên chương trình mô phỏng Windows | S25 | mo | P1 |
| `tat-nham-tien-trinh` | Lệnh cũ chỉ được dừng tiến trình thuộc phiên đã xác nhận. | 2 đường dừng host, 2 đường dừng tunnel, 2 đường dừng child, 6 lịch thay host và đối chứng | S21 | mo | P1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Số đo, phạm vi, lời khai xin duyệt và lịch sử kế thừa phải đúng với hợp đồng. | L1–L7, 6 ADR được giao, 6 đường dẫn, 9 JSON lịch sử, 3 dòng khai | S23 | mo | P3 |

Không mở slug mới. Bảng JSON cuối chỉ chứa bốn lớp theo tập khoá bắt buộc của ADR-0069 Q5. Lớp đồng bộ đã đóng ở lượt trước và không có finding lượt này nên chỉ xuất hiện trong bảng người đọc ở trên.

## 4. Chi tiết finding

### S21 · P1 · `tat-nham-tien-trinh`

**`start` có thể dừng host mới vì giữ kết quả nhận diện host cũ quá lâu.**

**Chỗ.** Đặc tả dòng 38, 76, 95–106, 111, 136, 150 và 164. Rust dòng 1402, 1436–1464, 1467–1476. Nền dòng 1243–1271.

R3 chuyển việc xác định `tried` lên trước bước chuẩn bị và kiểm tra sức khoẻ. Sau đó, khi đọc lại tệp, điều kiện bảo vệ host mới vẫn phụ thuộc vào `!tried`.

Nếu `tried` của A là `true`, lệnh có thể chọn B vừa được ghi làm mục tiêu dừng. Việc kiểm PID và giờ của B vẫn thành công vì B đúng là tiến trình mang cặp vừa đọc.

#### Bằng chứng A/B

Trạng thái đầu có host A đang chạy. Lệnh ngoài yêu cầu đổi cổng.

1. Lệnh ngoài đọc tệp và xác định A đang chạy.
2. A hết trước khi lệnh ngoài hoàn tất bước kiểm tra sức khoẻ.
3. Một lệnh khác mở B trên cổng cũ trước khi lệnh ngoài đọc lại tệp.
4. Lệnh ngoài tiếp tục.

Trên nền, phép xác định `tried` diễn ra sau bước kiểm tra sức khoẻ, nên lệnh nhận ra B là host vừa xuất hiện. R3 giữ kết quả cũ của A.

Máy giả trong `early.py` cho kết quả sau.

| Bản | `--force` | Số lần dừng B | Số lần tắt 201 | B và 201 còn sống |
|---|---|---:|---:|---|
| Nền | Không | 0 | 0 | Có |
| Nền | Có | 0 | 0 | Có |
| R2 | Không | 1 | 1 | Không |
| R2 | Có | 1 | 1 | Không |
| R3 | Không | 1 | 1 | Không |
| R3 | Có | 1 | 1 | Không |

Sau đó tôi dựng lại bằng `real_ab.py`, dùng host Linux thật, Desktop Commander giả, cổng và tệp riêng. Chỉ thêm hai điểm chờ để điều khiển thứ tự các lệnh trong bản sao.

| Bản | `--force` | PID B | Kết quả lệnh ngoài | PID cuối | B còn sống |
|---|---|---:|---|---:|---|
| Nền | Không | 582 | rc=1 | 582 | Có |
| Nền | Có | 633 | rc=1 | 633 | Có |
| R3 | Không | 956 | rc=0 | 987 | Không |
| R3 | Có | 1039 | rc=0 | 1071 | Không |

Đã kiểm tất cả tiến trình thử đều thoát sau khi dọn.

Đây là hồi quy có đối chứng nền, xảy ra trước cả khe `POST /shutdown` đã tách ở S17. Vì vậy nó thuộc phạm vi phải báo của lượt này.

**Vá cả lớp.** Trong đặc tả kế nhiệm, tách việc kiểm sớm để phát hiện trạng thái không rõ khỏi quyền chọn tiến trình cần dừng. Trước mỗi thao tác gây tác dụng phụ, đối chiếu phiên host hiện hành với phiên đã được phép xử lý. Khi phiên khác đã nhận quyền phục vụ, giữ cả host và tunnel của phiên ấy.

**Đột biến khoá lớp.** Giữ lịch A hết trước `dc_entry`, B xuất hiện trong `dc_entry`, trên cả hai chế độ dừng. Khôi phục điều kiện chỉ dựa trên `tried` cũ phải làm đỏ khẳng định B và 201 còn sống, không sinh C.

**Rủi ro khi vá.** Cần đối chiếu lại `g6j`, vốn chủ động kỳ vọng dừng host vừa được thay trong một lịch khác. Phải chốt rõ ranh giới giữa thay thế hợp lệ và nhường phiên mới. Giữ các ca A tự đổi tunnel ngay trước khi hết.

### S25 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**Windows không mở được tiến trình có tên ngoài danh sách có thể khiến lệnh quên chính host đang phục vụ.**

**Chỗ.** Đặc tả dòng 37, 67–74, 105–109, 146–149 và 220–223. Rust dòng 313–314, 731–747, 809–821, 924–933, 1209–1250, 1402, 1493–1495 và 1598–1608.

`spawn_bridge` dùng đường dẫn chương trình đang chạy. Một bản dựng được gọi dưới tên khác vẫn có thể tạo host và ghi đúng `mcpStartId`.

Khi Windows không mở được tiến trình, `unopened` dùng tên trong danh sách tiến trình. Tên khác `dkmt-hostd` hoặc `node` được coi là đủ để loại trừ. Kết quả này đi thành `Ok(None)` rồi `Ok(false)`, trước khi có cơ hội so giờ.

#### Bằng chứng tự đo

Tôi kiểm hàm quyết định bằng máy giả, sau đó dùng `open_fail.py` với host Linux thật và hai tên tệp. Trong bản sao, biên quan sát hệ điều hành của PID được chỉ định trả kết quả `unopened(5, tên, names)` theo đúng nhánh Windows của bản thử.

| Tên chương trình | Lệnh | rc | Tệp giữ nguyên | Host cũ còn phục vụ |
|---|---|---:|---|---|
| `dkmt-hostd.exe` | `stop --force` | 1 | Có | Có |
| `dkmt-hostd.exe` | `start` đổi cổng | 1 | Có | Có |
| `dkmt-hostd-test.exe` | `stop --force` | 0 | Không, PID về 0 | Có |
| `dkmt-hostd-test.exe` | `start` đổi cổng | 0 | Không, ghi PID 331 | Có |

Ở hàng cuối, PID 308 trên cổng 26378 và PID 331 trên cổng 27180 cùng trả lời yêu cầu thử. Cả hai đều được dọn.

Phép đo chứng minh hậu quả của quy tắc khi nhận đầu vào đó. Tôi chưa đo xác suất hoặc điều kiện xuất hiện mã lỗi 5 trên Windows thật với cách khởi chạy này.

**Vá cả lớp.** Chốt điều kiện để tên chương trình đủ sức loại trừ một bản ghi có giờ. Phải xét cả tên thực sự có thể dùng khi tạo host. Khi chưa đủ dữ liệu loại trừ, giữ trạng thái không rõ. Nếu chọn giới hạn tên chương trình được phép khởi chạy thì phải công bố và kiểm giới hạn ấy ngay tại nơi mở host.

**Đột biến khoá lớp.** Dùng tên chuẩn, tên thay thế, tên hệ thống, tên rỗng và không tra được tên. Với mỗi trường hợp, kiểm cả `stop`, `start` đổi cổng, tệp và số host còn phục vụ. Bỏ điều kiện bảo vệ tên thay thế phải làm đỏ ca hai host.

**Rủi ro khi vá.** Coi mọi lỗi mở tiến trình là không rõ có thể làm mất khả năng tự phục hồi sau khởi động lại khi PID đã rơi vào tiến trình hệ thống. Cần giữ đối chứng cho trường hợp ấy.

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**Chín vi phạm hợp đồng vẫn lọt bộ ca Rust và nhóm kiểm tra tích hợp host.**

**Chỗ.** Đặc tả dòng 18, 57–76, 95–111, 156–175 và 217–224. Rust dòng 738–747, 963–970, 1392–1394, 1602–1622, 1648, 1814–1826 và 1904–1909. `tu-dong.py` dòng 20–31. `kiem-tai-lieu.py` dòng 3–7.

Tôi chạy riêng 16 đột biến mới trên toàn bộ bộ ca Rust. Bảy bản bị bắt, chín bản qua 66/66. Dựng tiếp từng bản lọt và chạy `test_dkmt.py --only hostd:` thì cả chín đều qua 12/12.

| Đột biến lọt | Nghĩa vụ bị vi phạm | Kết quả phản chứng bổ sung |
|---|---|---|
| `wait_retry` | §2.5, lỗi thoáng qua khi chờ phải dừng ngay | Lệnh tiếp tục, tắt 200, sinh host và xoá hai cặp |
| `win_role` | §2.2, tra tên theo đúng vai | `devtunnel.exe` không mở được bị coi là tiến trình khác |
| `unknown_child` | §2.1, ghi PID với giờ rỗng | Giữ PID cũ 200 và tắt child 777 |
| `pid_name` | §2.2, danh sách tên hợp lệ | Chấp nhận thêm `node-helper` |
| `late_host` | §2.5, `supervise` không hỏi PID cũ | Từ chối nhận cổng vì PID cũ không rõ |
| `log_only` | §2.5, bước xuất kết quả không đổi kết luận | `cmd_start` trả 1 dù đã ghi alias và host vẫn phục vụ |
| `late_refresh` | §2.5, kiểm hai vai ở mọi chế độ | `refresh-token` không ép làm mới vẫn hỏi sức khoẻ và đồng bộ khi host không rõ |
| `late_status` | §2.5, xuất kết quả sau khi xong | `stop` trả lỗi khi chỉ lần trình bày cuối không rõ |
| `lose_reused` | §2.1, xoá phải so cả cặp | Tệp cũ thiếu giờ làm mất bản ghi PID vừa được dùng lại và tắt tunnel 201 |

Tám trường hợp trong bảng được kiểm bằng bộ ca bổ sung trong `guards.rs`. Bản đối chứng đạt 9/9. Mỗi đột biến tương ứng trả `rc=101` và làm đỏ đúng một ca. `log_only` được kiểm bằng host thật trong `manual.py`.

Ví dụ có thể tái lập cho `wait_retry` là thay phép hỏi một lần tại dòng 965 bằng phép hỏi lại khi gặp lỗi. Với `unknown_once` ngay sau `stopped`, kết quả đo được như sau.

| Bản | Kết quả `start` | Sinh host | Tắt 200 | PID trên đĩa |
|---|---|---:|---:|---|
| R3 | Lỗi | 0 | 0 | 100/200 |
| Đột biến | Thành công | 1 | 1 | 0/0 |

#### T7 và phạm vi đột biến tự động

T7 đã bắt được ba phép đảo nghĩa của lượt 2, cũng như đổi hậu tố và xoá trắng. Ngắt dòng giữ nghĩa đi qua đúng dự kiến.

Tuy nhiên, chèn một dòng chỉ chứa ba dấu cách vào giữa đoạn vẫn cho `DOAN_TAI_LIEU 1`, `rc=0`. Dòng trống hoàn toàn tại cùng vị trí cho `rc=1`. Phép phân đoạn chưa đạt đầy đủ L6(b).

Tôi cũng tái tạo được 194 đột biến của `tu-dong.py`. Chúng tác động lên 79 dòng riêng biệt. Trong 115 dòng còn lại sau bộ lọc sơ bộ của chính script, 36 dòng không sinh đột biến. Câu “trên mọi dòng mã sản xuất mới” ở dòng 18 rộng hơn phép đo.

**Vá cả lớp.** Xây bảng nghiệm thu theo nguồn quan sát, vai, trạng thái tệp, thời điểm lỗi, chế độ lệnh và hiệu ứng phụ. Đưa vào bảng các nhánh không thể sinh ra từ phép thay toán tử đơn giản. Kiểm cả đường CLI thực tế và ranh giới đoạn Markdown.

**Đột biến khoá lớp.** Giữ chín phép trên, các đối chứng S21 và S25, ba phép đảo nghĩa T7 và hai dạng dòng trống.

**Rủi ro khi vá.** Thêm từng ca riêng có thể làm tăng kích thước vượt dự toán. Nên dùng dữ liệu tham số hoá và tách theo nghĩa vụ độc lập trong packet kế nhiệm.

### S23 · P3 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Một số lời hứa xin duyệt và tài liệu bắt buộc vẫn thiếu điều kiện áp dụng.**

**Chỗ.** Đặc tả dòng 34–35, 44, 61, 70–72, 107 và 172. Rust dòng 927–933 và 1141–1146. `references/devtunnel.md` dòng 52.

Tôi đo lại bốn tổ hợp trạng thái.

| Chế độ | Vai lệch giờ | `TunnelReady` |
|---|---|---|
| `devtunnel` | Host | `true` |
| `devtunnel` | Tunnel | `false` |
| `direct` | Host | `null` |
| `direct` | Tunnel | `null` |

Dòng 34 đã giới hạn đúng vai, nhưng chưa giới hạn chế độ của kết quả `false`.

Đoạn văn bắt buộc T7 còn khẳng định không đọc được giờ tiến trình thì lệnh báo lỗi và giữ PID. Điều này cần điều kiện bản ghi đã có giờ để so.

Tôi gây lỗi đọc `boot_id` trên hai tiến trình `node` thử.

| Tệp | `stop --force` | Tiến trình | PID lưu |
|---|---:|---|---:|
| Có giờ | 1 | Còn sống | 1187 |
| Không giờ | 0 | Bị tắt, `poll=-9` | 0 |

Kết quả thứ hai phù hợp với E3 và §2.2 bước 4. Đoạn tài liệu bắt buộc chưa diễn đạt đủ ngoại lệ này.

Phân loại P3 vì hợp đồng vận hành đã có quyết định rõ về hai trường hợp trên. S25 xử lý riêng vấn đề hành vi khi không mở được tiến trình có tên khác.

**Vá cả lớp.** Đồng bộ danh sách xin duyệt, T7 và phần giới hạn với từng nhánh nhận diện. Nêu rõ phạm vi `direct`, bản ghi thiếu giờ và bước chỉ xuất kết quả.

**Đột biến khoá lớp.** Bỏ điều kiện chế độ hoặc điều kiện có giờ trong lời khai phải bị bác khi đối chiếu bảng kết quả trên.

**Rủi ro khi vá.** Không làm mất cảnh báo E3 cho trường hợp bản mới tự ghi thiếu giờ.

## 5. Lệnh đã chạy và kết quả

Bản sao, Cargo target, script và log phản chứng nằm dưới `../nhap6`. Các lệnh Cargo dùng `+1.83.0` và `--offline`.

### Passed

| Lệnh hoặc phép đo | rc | Bằng chứng |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối lượt |
| `git diff --exit-code` và `git diff --cached --exit-code` | 0 | Checkout và index không có thay đổi |
| `git diff --exit-code 93ada13 HEAD -- .agents/skills/dieu-khien-may-tinh` | 0 | Mã sản phẩm không đổi |
| `sha256sum` và `git cat-file blob HEAD:<spec>` | 0 | Khớp băm đặc tả |
| `_tinh_lop_tu_write_set` | 0 | Sáu đường dẫn, `sensitive` |
| `git clone --local --no-hardlinks`, checkout nền trong scratch | 0 | Đúng OID nền |
| `git apply --check`, `git apply` | 0 | Áp được bản thử |
| `git apply --check --whitespace=error-all` | 0 | Không lỗi khoảng trắng khi áp |
| `git diff --check` trên bản thử | 0 | Diff sản phẩm sạch |
| `cargo +1.83.0 test --locked --offline` | 0 | 66 passed, 0 failed, 0 ignored |
| `cargo +1.83.0 build --locked --offline` | 0 | Dựng được host thử |
| `python -B dot-bien.py <rust> <scratch>` | 0 | 108/108 đúng ca đỏ |
| `python -B prior/data.py` | 0 | Tám phép kiểm S16 và dọn tiến trình |
| `python -B prior/legacy.py` | 0 | Hai đối chứng có giờ và thiếu giờ |
| `python -B prior/tailcase.py` | 0 | Ba ca đối chiếu S16, S23, S24 |
| `python -B prior/compare.py` và `prior/tick.py` | 0 | Lịch cũ S21 đã giữ B |
| `python -B early.py` | 0 | Đối chiếu nền, r2 và r3 tại ba thời điểm |
| `python -B real_ab.py` | 0 | Bốn lượt A/B host thật, xác nhận hồi quy và dọn tiến trình |
| `python -B model.py` | 0 | Hai ca mô phỏng quyết định Windows và xuất trạng thái |
| `python -B open_fail.py` | 0 | Hai tên chương trình, bốn lệnh, tái hiện hai host cùng sống với đầu vào mô phỏng |
| `python -B extra.py` | 0 | 16 đột biến, 7 bị bắt, 9 lọt |
| `PROBE=1 python -B probe.py ...` | 0 | Đối chứng 9/9, từng phản chứng nhắm đích đỏ |
| `python -B confirm.py` | 0 | R3 và chín bản lọt đều qua 12/12 ca `hostd:` |
| `python -B manual.py` và `get.py` | 0 | Kiểm trực tiếp CLI, lỗi đọc giờ và quy trình khôi phục cặp |
| `python -B measure.py` sau sửa bộ đọc log | 0 | Đếm lịch sử, dòng thêm, danh sách đột biến, kiểm T7 |
| `test_dkmt.py --only docs:` | 0 | 4/4 |
| `test_dkmt.py --only bin:` trên nền đủ tệp | 0 | 1/1 |
| `packet_loop.py doctrine-scan --root <copy>` | 0 | Quét 20 tệp, 0 chỗ chép doctrine |
| `packet_loop.py kiem-verdict ... --truoc .../dac_ta-2.json` | 0 | `HỢP LỆ`, kiểm trước và sau khi ghi |
| `cmp` bản ghi và snapshot đầu/cuối | 0 | Khớp byte |

Các script phản chứng trả 0 khi hoàn tất phép đo. Các kết quả hành vi sai đã được ghi riêng theo finding.

### Failed

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `test_dkmt.py --hostd <host-thử>` | 1 | 2071/2072, chỉ đỏ `bin:matches_its_sums` |
| `test_dkmt.py --only bin:` trên bản thử | 1 | `rust/ changed: run build-release.sh`, đúng đối chứng T8 |
| `git diff --check HEAD^ HEAD` | 2 | 17 dòng khoảng trắng trong `ban-thu.patch`, 3 dòng trong `tu-dong.txt` |
| `git rev-parse --verify origin/master` | 128 | Clone không có ref này |
| `measure.py` lần đầu | 1 | Bộ đọc log của reviewer tách nhầm dấu `=>`, đã sửa và chạy lại |
| Kiểm bin nền lần đầu | 1 | Bản sao nền thiếu workflow, đã bổ sung đúng tệp và chạy lại đạt 1/1 |

Phép thử `/health` đầu tiên dùng nhầm POST nhận HTTP 404. Tôi đã chạy lại bằng GET đúng phương thức, nhận HTTP 200 và `mcpReady=true` ở cả trước và sau khi sửa giờ rồi `stop --force`.

Các mã 101 của Rust trên đột biến là kết quả âm có chủ đích.

### Skipped

- Bộ 66 ca Rust Linux có 0 ca `ignored`.
- Các ca bị lọc khỏi từng phép đo nhắm đích không được tính là đã kiểm.

### Not run

- Windows native, Windows CI và mười lượt trên Desktop.
- Chạy lại toàn bộ 194 đột biến tự động. Tôi tái tạo danh sách và đối chiếu log được cung cấp.
- `build-release.sh --check`, dựng release, `scripts/tl.py --selftest`, Ruff và `full_mutant_audit`.
- GitHub, commit, push, merge, deploy và LIVE.

Các gate chưa chạy không được tính đạt.

## 6. Đã kiểm và sạch

### Đồng bộ PID và giờ

- Dòng 97–102 gán cặp PID và giờ cùng nhau.
- Hai nơi ghi ở dòng 1821 và 1908 dùng cặp danh tính.
- Bốn nơi xoá ở dòng 1484–1488, 1602–1606 và 1616–1620 so cả cặp.
- Hai trường giờ PowerShell được giữ và không tham gia quyết định nhận diện của Rust.
- Các đường ghi URL và token giữ thông tin tiến trình ngoài phạm vi chỉnh sửa.
- Các vị trí PowerShell 667–670, 1009–1020, 1086–1097 phù hợp mô tả §4.

### Thứ tự dừng và trạng thái không rõ

- `start` đã dùng cùng một bản ghi cho lần kiểm host sau chờ và lựa chọn tunnel ở dòng 1467–1475.
- `stop` xử lý phần host hoàn tất trước khi chuyển sang tunnel.
- `g24` kiểm từng khoảng nghỉ 100 ms, đủ 50 lần và chạy lại sau khi tiến trình hết.
- `g26` bảo vệ tunnel của host thay thế trong lịch đã được mô tả ở lượt 2.
- `g21` kiểm lỗi nhận diện trong vòng chờ dừng êm.
- `status_json` phân biệt `false` và `null`.
- Windows dòng 946–947 kiểm lại trên chính giá trị `Process` dùng để gọi `end`.
- Hàm `ask_bridge` của nền và r3 có cùng SHA-256 `3838d68613e9603dd1df382ece3865d7083c3b3600201ba192f6275dd3c99dbf`. Không mở lại đường POST cũ của S17.

### Đột biến được cung cấp

| Ca | Số đột biến | Đúng ca bắt |
|---|---:|---:|
| `g22` | 37 | 37 |
| `g23` | 29 | 29 |
| `g24` | 8 | 8 |
| `g25` | 17 | 17 |
| `g26` | 13 | 13 |
| `g21` | 4 | 4 |
| **Tổng** | **108** | **108** |

### Quản trị và kích thước

- Ba dòng khai đầu tệp đúng mẫu. Không có dòng ADR-0052 cạnh ADR-0055.
- Hai OID khai cho ADR-0053 và ADR-0055 đều có tệp tại commit khai, không có ở cha thứ nhất và thuộc chuỗi first-parent của nền được giao. Mã thoát kiểm tệp lần lượt là 0 và 128 đúng dự kiến.
- Rust thêm 829, xoá 138 dòng. Trong đó có 316 dòng sản xuất và 513 dòng test thêm.
- Tài liệu thêm một dòng. PR #1924 tại `c404dd5` đổi `SHA256SUMS` +5/−5.
- Dự toán 835 dòng thêm, vượt 385 dòng so với trần 450 đang viện dẫn. Khối `nang_tran` đề nghị 6 tệp/900 dòng có đủ bốn trường.
- Trục kích thước nằm ngoài bốn trục bị cấm nâng của ADR-0069 Q2–Q3.
- Đếm lại bốn JSON của #1867 tại `11d657e`, ba JSON của #1875 và hai JSON trước của #1935. Các số kế thừa ở §9 khớp.
- E2, E3, E4 và việc không chạm E5 đã được khai.

Chưa có phép kiểm `origin/master` vừa fetch. Theo ADR-0053 và ADR-0055, không dùng kết quả first-parent cục bộ để xác nhận hiệu lực trần nâng hoặc quyền nâng trần.

### Windows theo ADR-0060 M3

1. Không thuộc làn lưu trữ M8.
2. Đặc tả khai `windows: required`. Hồ sơ còn có mã Python sử dụng `subprocess`.

Dừng tại bước 2. **Windows `required`.**

`windows-desktop.txt` ghi ba lượt 28/28, một đối chứng đột biến xanh và chín đột biến làm `g22` đỏ. Tôi đã áp script đột biến Windows trong bản sao để đối chiếu đúng chín tên với log.

`windows-asus.txt` ghi `g16` đỏ trên cả nền và bản thử, cùng sai khác 4 so với 3 ở danh sách quyền.

Các số đo này chưa đủ công nhận gate M3 của ứng viên thi công.

## 7. Không đo được

1. Bốn mục sổ `xet_lai_cach_lam` của lượt 2 trên Issue #1935. Không gọi GitHub theo chỉ thị.
2. Tần suất và điều kiện Windows thật trả lỗi mở tiến trình với chương trình mang tên thay thế trong S25.
3. Windows native cho `GetProcessTimes` thất bại, cấp lại PID thật, tiến trình khác quyền và đổi tên khi đang chạy.
4. Xác suất tự nhiên của lịch xen kẽ S21. Phản chứng dùng điểm chờ điều khiển thứ tự.
5. Tình trạng hiện hành của hai máy chủ kho, ref vừa fetch, lease, ngân sách và authority bền.
6. Model và effort thực sự phục vụ từng request, mã thoát cuối launcher và băm stdout sau khi writer kết thúc.
7. Bản dựng phát hành cuối cùng và độ khớp byte với nguồn.

Snapshot đầu và cuối có cùng HEAD, tree, băm nội dung checkout, băm index và băm tệp ignored. Tệp `.claude/dev/__pycache__/launcher.cpython-313.pyc` đã tồn tại từ đầu và không đổi. Kết quả chứng minh không có delta quan sát được ở hai mốc.

## 8. Quyết định và bàn giao

**Chưa đủ điều kiện đóng băng r3. Dừng cứng theo ADR-0069 Q4.**

| Lớp | Trước lượt 3 | Sau lượt 3 |
|---|---:|---:|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 4 | **5** |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 | 3 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 4 | **5** |
| `tat-nham-tien-trinh` | 3 | 4 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 3 | 4 |

Tỷ lệ hội tụ theo §12 và ADR-0069 Q4:

- Lượt 1 → 2 đạt 1/5 = 20%.
- Lượt 2 → 3 đạt 0/4 = 0%. S16 và S24 đã đóng riêng, nhưng lớp tương ứng còn S25.

Có hai chuyển tiếp liên tiếp dưới 50% và hai lớp đạt lần thứ năm. Cả hai điều kiện đều dẫn tới Q3 mục 2.

Packet hiện tại phải dừng, không review mới hoặc merge. Phần còn lại sang packet kế nhiệm, giữ lịch sử lớp theo Q3. Không dùng revision thứ tư để tiếp tục vòng vá này.

Đã ghi và đọc lại `/tmp/claude-0/s/862171019894/scratchpad/w75/runs/bb50ff2b/ket-qua.json`.

- Kích thước 2707 byte.
- SHA-256 `3884edec5d033ef784035e246090dde89ae0a11f91d6b9c816f346a26a4767af`.
- Validator Q5 với `--truoc` trả `rc=0` trước và sau khi ghi.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-3",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "a17dd399b8ba30f93ba61d2131b3ef325bd4f98aec8b414c15ebc26964f0b738",
  "luc": "2026-12-26T08:25:09Z",
  "reviewer": {"provider": "openai_codex", "model_family": "gpt"},
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "S11", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "S21", "class_slug": "tat-nham-tien-trinh", "muc": "P1"},
    {"id": "S23", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "muc": "P3"},
    {"id": "S25", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P1"}
  ],
  "bang_lop": [
    {"class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "finding_ids": ["S11"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "tat-nham-tien-trinh", "finding_ids": ["S21"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "finding_ids": ["S23"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"},
    {"class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "finding_ids": ["S25"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "S11", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "nhan": "VÁ HỜ", "bang_chung": "108/108 đúng ca đỏ. Cả 9 đột biến cũ bị bắt, nhưng 9/16 đột biến mới qua 66/66. T7 vẫn nối qua dòng chỉ chứa dấu cách."},
    {"finding_id_truoc": "S16", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Cả 8 lần stop hoặc start với boot_id rỗng, stat 21 trường, ticks cụt hoặc tên rỗng đều trả 1, giữ nguyên tệp và host cũ."},
    {"finding_id_truoc": "S21", "class_slug": "tat-nham-tien-trinh", "nhan": "VÁ HỜ", "bang_chung": "B ở lần khoá 3 hoặc 4 giữ được 201. Khi A hết trước dc_entry và B thay A tại đó, nền giữ B, r3 dừng B cả hai chế độ."},
    {"finding_id_truoc": "S23", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "nhan": "VÁ HỜ", "bang_chung": "Đã phân biệt có giờ và đúng vai. Direct vẫn trả null khi giờ tunnel lệch. Thiếu cả giờ lưu lẫn giờ đọc, stop vẫn tắt node thử."},
    {"finding_id_truoc": "S24", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Dùng lại host, mở host và nhường B đều thành công với TunnelReady=null khi chỉ lần in gặp lỗi. Số lần mở ở hai nhánh start là 0 và 1."}
  ]
}
```

KET_LUAN: changes_requested

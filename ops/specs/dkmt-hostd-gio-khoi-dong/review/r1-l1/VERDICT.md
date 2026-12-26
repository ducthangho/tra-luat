VERDICT: changes_requested

**SHA-256 đặc tả tự tính:** `ff242522998699ae73fad1027659ba0da7083c05c116054895d2f5a56f3ee972`

# Review đặc tả #1940 r1 — lượt 1

**Kết quả gồm 0 P0, 3 P1, 2 P2 và 2 P3.** Cả năm lớp đều còn mở.

Lập luận ở §2.3 không đúng trong mọi lịch thực thi. Tôi đã tái hiện việc bản thử giữ lại PID mà nền đã xoá, giết tunnel con vừa mở và bỏ quên tunnel của chính mình. Ngoài ra, 9/10 đột biến bổ sung vượt qua toàn bộ 62 ca Rust và 12 ca `hostd:`.

## 1. Phạm vi và nhận dạng

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-hostd-gio-khoi-dong` |
| Revision | 1 |
| Loại | `dac_ta`, lượt 1 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `b2cdac4a1b47ecc841cf47de1a313aedd65eb7af` |
| Tree | `fce4a2421386671dbb128df48a43d710d17cb290` |
| Nền đặc tả | `6ec7a668c2a098c23e52c28b4259efe579f83f30` |
| Nền của checkout trước hồ sơ | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Tree thư mục skill ở cả ba mốc | `4c9f99bc9e4a5842d64a0a03c62a700e8fb23492` |
| Blob đặc tả | `d18acf1472a532d754aebff739bb612157a76274` |
| SHA-256 bản thử | `c579992f8941b55af2c15471aa59e8ee629ee1ed188c3ee6cf5393b92faf2744` |
| Review Class | `sensitive`, khớp classifier |
| Windows | `required` |
| Provider | `openai_codex` |
| Model family | `gpt` |
| Execution surface | `codex_cli` |
| Transport | `machine` |
| Run | `e52e6d7165214fb9b91bff4cad843ec8` |
| Môi trường | Linux x86_64, Cargo 1.83.0, Python 3.13.18, Node v22.24.0 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob Git và băm tệp checkout khớp nhau, khớp chỉ thị. Đây là review đặc tả trước lease thi công. Không suy ra generation hoặc quyền thi công từ lượt này.

Các dòng Rust dưới đây thuộc `rust/dkmt-hostd/src/supervisor.rs` của bản sao đã áp bản thử, trừ nơi ghi rõ nền. Các đường dẫn sản phẩm tính từ `.agents/skills/dieu-khien-may-tinh/`.

## 2. Bảng lớp

Nguồn của cả năm dòng là lượt 1 trên `reviewed_sha` ở mục 1.

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Cao nhất |
|---|---|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi nghĩa vụ của §2 có phép đo phân biệt đúng và sai, hoặc khai giới hạn. | 3 tiểu mục §2, 5 tiêu chí, 26 đột biến tay, 12 tự động, 10 bổ sung, 7 Windows đọc mã, 23 thân hàm, 8 biến thể T4 | G04, G05, G06 | mo | P2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | Việc lọc không làm sai phép so bản ghi giữa hai lần đọc hoặc làm mất hiệu lực của thao tác dừng. | 2 nơi đọc, 2 nơi ghi PID, 4 nơi xoá, 8 lời gọi cập nhật, 31 lịch mô phỏng trên mỗi bản | G01 | mo | P1 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Host và tunnel của mình còn sống phải được nhận diện đúng sau khi ghi và khi đọc lại. | 2 vai, 2 nền tảng đọc mã, 3 lịch nhận lại PID cho child, các đường `start`, `refresh_token`, `tunnel_round`, `claim_host` | G02 | mo | P1 |
| `tat-nham-tien-trinh` | Mọi thao tác tắt chỉ nhắm tiến trình thuộc phạm vi được phép, kể cả trong ca thử. | 2 đường dừng bridge, 2 đường dừng tunnel, 2 đường dừng child, các lời gọi thật trong g21/g22, 19 ca tiến trình thật | G03 | mo | P1 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Lời khai về hành vi, phạm vi, số đo, quyền và lịch sử lớp phải khớp bằng chứng. | L1–L7, 6 ADR được giao, 6 đường dẫn, 3 dòng khai, 3 JSON tiền nhiệm và 2 báo cáo Windows | G07 | mo | P3 |

Không mở slug mới. G01 bao gồm cả hệ quả tắt nhầm phát sinh từ việc giữ PID cũ. G03 có cơ chế riêng ở dữ liệu dựng ca thử.

## 3. Chi tiết finding

### G01 · P1 · `dong-bo-tep-trang-thai-va-thu-tu-tat`

**PID đã lọc không còn là khoá ổn định để xác định bản ghi có bị thay hay không.**

**Chỗ.** Đặc tả dòng 42–48, 65–70, 77–79. Rust dòng 93–100, 138, 179–188, 1317–1353, 1456–1479 và 1651–1682.

Cùng một tệp không đổi có thể cho hai kết quả đọc khác nhau. Khi PID `p` thuộc tiến trình khác có giờ đọc được, kết quả là 0. Khi tiến trình đó vừa hết, kết quả trở lại `p` vì không còn đọc được giờ.

Các phép so `st.mcp_pid == bridge`, `st.tunnel_pid == tunnel` và `st.tunnel_pid == seen` vì thế có thể sai dù không có người ghi khác. Chiều ngược lại, hai bản ghi khác nhau có thể cùng bị lọc thành 0.

#### Bằng chứng A/B

Tôi thêm ca trong mô-đun test của hai bản sao, giữ nguyên mã sản xuất. Dùng tiến trình `sleep` thật giữ PID cũ với giờ ghi khác, rồi cho nó thoát và thu hồi trước lần đọc lại.

| Lịch | Nền | Bản thử |
|---|---|---|
| Tiến trình hết trong `open_tunnel` | Ghi child 777, không giết child | Giữ PID cũ 1116, giết child |
| Tiến trình hết trước lần cập nhật của `stop` | PID 0, hai lần ghi | Giữ 1118, một lần ghi |
| Như trên với `--force` | PID 0 | Giữ 1120 |
| `start` đổi cổng, tiến trình hết trước khi ghi | PID cũ được xoá | Giữ 1122 trước khi bridge mới nhận tệp |

Đối chứng khi tiến trình đã hết ngay từ đầu cho kết quả giống nhau trên cả hai bản.

Ma trận 31 lịch mỗi bản còn xác nhận cả chiều PID xuất hiện và biến mất giữa hai lần đọc. Khi một lệnh khác thực sự ghi PID 60002, cả hai bản đều giữ 60002.

**Hệ quả tắt nhầm.** Tôi chạy thêm hai lệnh nối tiếp bằng `Fake`. Lệnh đầu gặp PID 60001 đã đổi chủ rồi tiến trình đó hết trước lúc ghi. Sau đó một tiến trình khác cùng tên được phép nhận 60001 và không đọc được giờ.

| Bản | PID sau lệnh đầu | Số lần lệnh `stop --force` sau tắt 60001 | Tiến trình mới còn sống |
|---|---:|---:|---|
| Nền | 0 | 0 | Có |
| Bản thử | 60001 | 1 | Không |

Kết quả giống nhau khi lệnh đầu có hoặc không có `--force`. Khi giờ lần sau đọc được và khác, cả hai bản đều giữ tiến trình mới.

Đây là hồi quy do bản thử giữ lại PID. Quyết định của chủ kho về xử lý khi thiếu giờ vẫn được giữ nguyên trong phép đo.

Tôi còn dựng lịch `stop --force` xen vào `open_tunnel`, bridge chưa hết ngay sau lệnh tắt. Nền giết child vừa mở và để hai PID bằng 0. Bản thử ghi lại 777 sau khi `stop` đã xoá cả hai PID. Đối chứng thiếu giờ từ đầu cho kết quả giống nền.

**Vá cả lớp.** Giữ riêng cặp PID–giờ đọc từ tệp để so trước khi ghi và PID có thể dùng cho xử lý tiến trình. Giữ nguyên trình tự của chủ kho. Điều chỉnh §2.3 và T2 để cho phép thay đúng những phép so cần thiết. Không thể đồng thời buộc mọi thân hàm hiện tại giống từng byte và coi phép so PID đã lọc là bằng chứng tệp không đổi.

**Đột biến khoá lớp.** Thay khoá so bản ghi bằng PID đã lọc phải làm đỏ cả hai chiều chuyển trạng thái, ca hai lệnh `stop`, ca đổi chủ thật và ca `stop` xen vào thời điểm mở tunnel.

Bằng chứng trong scratch gồm `ab.rs`, `matrix.rs`, `follow.rs`, `race.rs`, `base.isolated`, `patch.isolated` và các log đối chứng.

### G02 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**`tunnel_round` có thể công nhận đã ghi child dù không ghi cặp PID–giờ nào.**

**Chỗ.** Đặc tả dòng 37–38, 42–48. Rust dòng 184–188, 1656–1682.

`update_host_state` trả `Ok(st)` cả khi closure trả `false` và bỏ qua `write_state`. Sau đó `tunnel_round` chỉ so PID với `child.id()` để đặt `recorded = true`.

Lịch phản chứng có bridge 100 đang chạy.

1. Tệp giữ tunnel 777 với giờ 100. PID này đã thuộc tiến trình khác có giờ 200. Lần đọc đầu cho `seen = 0`.
2. Tiến trình đó hết. Child mới của mình nhận PID 777.
3. Lần đọc dưới khoá không lấy được giờ. Kết quả giữ PID 777 cùng giờ cũ 100.
4. Điều kiện `777 == 0` sai, nên không ghi. Nhưng PID trả về bằng PID child, nên mã đặt `recorded = true`.
5. Đọc được giờ 300 của child. Bước lọc coi child là đã hết.

Tôi đo bằng đồng hồ mô phỏng trong bản sao, cùng `FakeChild` và cùng lịch trên nền.

| Bản và điều kiện | Số lần ghi cặp | Giờ lưu | PID đọc sau đó | Child còn sống sau `stop` |
|---|---:|---|---:|---|
| Nền, thiếu giờ ở lần cập nhật | 1 | Không có | 777 | Không |
| Bản thử, thiếu giờ ở lần cập nhật | 0 | Giờ cũ 100 | 0 | Có |
| Bản thử, hai lần đều thiếu giờ | 1 | Không có | 777 | Không |
| Bản thử, đọc được giờ child | 1 | Giờ mới 300 | 777 | Không |

Trong cả ba lịch bản thử, bridge 100 được dừng. Chỉ lịch lỗi để lại tunnel của chính mình.

**Vá cả lớp.** Ngoài việc sửa khoá so ở G01, chỉ công nhận `recorded` khi biết lần cập nhật đã thực sự ghi cặp của child hoặc đã xác nhận đúng cặp ấy trên tệp. Khi mất quyền ghi do cấu hình hoặc chủ sở hữu thay đổi, giữ hành vi nhường của nền.

**Đột biến khoá lớp.** Cho closure trả `false` nhưng trả về PID trùng child và giờ cũ. Ca phải phát hiện việc công nhận ghi thành công và phải kiểm lại tệp thô, tình trạng child cùng kết quả `stop`.

Bằng chứng ở `own.rs`, `tracked.py`, `all-matrix-base.log` và `all-matrix-patch.log`.

### G03 · P1 · `tat-nham-tien-trinh`

**Ca mới `g22c` đưa PID giả 200 vào đường tắt tiến trình thật.**

**Chỗ.** T1 dòng 89. Rust dòng 830–844, 1470–1471, 2087–2107 và 3240–3243.

`running("g22c")` tạo bản ghi có `tunnelPid = 200`, không có giờ tunnel. Ca chỉ thay cặp bridge rồi gọi `stop(&RealIo, ...)`.

Nếu PID 200 trên máy chạy test thuộc một `devtunnel` thật, quy tắc thiếu giờ cho phép tắt theo tên. Lệnh này có thể tắt tunnel ngoài ca thử.

**Bằng chứng.** Trên Linux, tôi ghi nhận đường gọi thật nhận `pid=200`, `names=["devtunnel"]`. Trong bản sao phản chứng, tôi mô phỏng ảnh tiến trình 200 đúng tên và chặn trước lúc thực thi lệnh hệ điều hành.

- Nền chạy 22 ca supervisor, không tạo lệnh tắt 200.
- Bản thử tạo `MOCK_KILL "kill" "-9" "200"`.

Không có lệnh tắt PID 200 nào được thực thi trong phép mô phỏng này. Trên Windows, cùng đường mã chọn `taskkill.exe /F /PID`.

**Vá cả lớp.** Mọi ca dùng `RealIo` phải dựng trạng thái riêng chỉ chứa PID do ca sở hữu. Đặt PID vai còn lại bằng 0, dùng cổng riêng và bảo đảm thu hồi child khi assertion thất bại. Bổ sung điều kiện cô lập này vào T1 trước khi giao chạy trên máy chủ kho.

**Đột biến khoá lớp.** Đưa một PID giả có ảnh `devtunnel` vào vai không được thử. Bộ canh phải đỏ trước khi phát sinh thao tác tắt ngoài tập PID được ca mở.

Bằng chứng ở `observe.py`, `observe.log`, `checkprobes.py` và `check.log`.

### G04 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**T1 lọt các triển khai vi phạm trực tiếp §2.1 và §2.2.**

**Chỗ.** Đặc tả dòng 36–44, 85–89, 138–143. Rust dòng 93–100, 806–817, 1675, 1762 và 3173–3252.

Ca dùng `"x"` làm giờ lệch. Phép so đó không kiểm được hai giờ hợp lệ có cùng tiền tố, cùng boot hoặc cùng số tick. Phần kiểm người ghi dùng chính `process_start` để tính giá trị mong đợi và chưa ép lỗi đọc giờ tại hai nơi ghi.

Tôi chạy riêng từng đột biến, mỗi đột biến có bản dựng tương ứng.

| Đột biến bổ sung | Nghĩa vụ bị vi phạm | Rust | `hostd:` |
|---|---|---:|---:|
| `same_platform` | Chỉ so tiền tố hệ điều hành | 62/62 | 12/12 |
| `same_ticks` | Bỏ qua boot ID khi so | 62/62 | 12/12 |
| `constant_boot` | Dùng boot ID cố định | 62/62 | 12/12 |
| `host_empty_keeps_old` | Host giữ giờ cũ khi đọc lỗi | 62/62 | 12/12 |
| `tunnel_empty_keeps_old` | Tunnel giữ giờ cũ khi đọc lỗi | 62/62 | 12/12 |
| `zero_forget` | Tự xoá giờ cạnh PID 0 khi đọc | 62/62 | 12/12 |
| `one_role_only` | Gặp PID 0 thì bỏ qua vai sau | 62/62 | 12/12 |
| `double_status` | `status` chỉ lọc một trong hai vai cùng lệch | 62/62 | 12/12 |
| `retained_stale` | Giữ PID khi hai chuỗi giờ cùng độ dài | 62/62 | 12/12 |
| `time_while_unreadable` | Xoá giờ khi không đọc được tiến trình | 61/62 | Không chạy tiếp |

Đột biến cuối bị đúng `g22` bắt, rc 101.

Với `retained_stale`, tôi còn chạy tiến trình thật. Cả `node` và chương trình thử mang tên `devtunnel` đều bị `stop --force` tắt khi giờ chỉ lệch một tick cùng độ dài. Bản thử nguyên trạng giữ cả hai sống và `status` trả PID 0.

**Vá cả lớp.** Bổ sung phép đo độc lập cho giá trị giờ thực, giờ lệch đúng định dạng, khác boot nhưng cùng tick, hai vai cùng lệch, vai kia có PID 0, giờ còn cạnh PID 0 và lỗi đọc tại từng nơi ghi. Kiểm JSON thô trước khi gọi lại hàm đọc có lọc.

**Đột biến khoá lớp.** Hai ca phản chứng mới `rv_typed` và `rv_no_time` đạt 2/2 trên đối chứng. Cả 10 đột biến đều làm một trong hai ca đỏ, rc 101. Cần đưa các tính chất này vào T1.

Bằng chứng ở `extra.py`, `extra.log`, `guards.rs`, `guardprobes.py`, `guards.log` và `live_case.log`.

### G05 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**Ca nghiệm thu phụ thuộc thời điểm khởi động và PID tình cờ có trên máy.**

**Chỗ.** Đặc tả dòng 89–91. Rust dòng 1945–1961, 2815–2849 và 3173–3179.

Linux ghi giờ theo tick. Hai tiến trình khác nhau có thể được tạo trong cùng tick. `g22` lại bắt buộc `real != process_start(me)`.

Tôi chạy riêng `g22` 16 lần trên bản thử nguyên trạng. **14/16 lượt đỏ**, đều ở dòng 3179.

Đo thêm bằng bản sao có in trường 22 cho thấy các lượt đỏ đều có tick trùng. Ví dụ PID 286 và 288 cùng tick 96650. Máy có `CLK_TCK=100`. Sau khi tách thời điểm sinh child thêm 40 ms, đối chứng đạt 4/4.

Biểu hiện thứ hai là `g8_other_commands_keep_the_rest`. `FakeChild` trả PID 777 nhưng bên ghi lại đọc giờ từ hệ điều hành thật. Khi mô phỏng PID 777 có giờ hợp lệ, nền đạt còn bản thử đỏ ở phép so nguyên tệp.

**Vá cả lớp.** Dựng hai tiến trình ở hai tick phân biệt được bằng phép đo có hạn chờ. Tách dữ liệu quan sát tiến trình của `Fake` khỏi bảng tiến trình thực. Mỗi đột biến phải có đối chứng nguyên trạng chạy cùng điều kiện.

**Đột biến khoá lớp.** Ép hai lần sinh cùng tick và cho PID giả 777 có giờ đọc được. Ca nguyên trạng vẫn phải cho kết quả đúng. Đổi người ghi sang lấy giờ của PID khác vẫn phải làm ca đỏ.

### G06 · P3 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**T2 chưa so từng byte như lời khai.**

**Chỗ.** Đặc tả dòng 48 và 90. `kiem-giu-nguyen.py` dòng 3–9.

Danh sách có 22 tên, tương ứng 23 định nghĩa vì `process_image` có hai phiên bản. Tôi sửa một dấu cách trong từng định nghĩa và đo được 23/23 lần rc 1.

Tuy nhiên, đổi một LF trong `stop_bridge` thành CRLF hoặc CR đều trả `22/22`, rc 0. `open(...).read()` đã chuẩn hoá xuống dòng trước khi so.

**Vá cả lớp.** So byte gốc hoặc đọc với chế độ không chuẩn hoá xuống dòng. Ghi rõ đơn vị là 22 tên và 23 định nghĩa. Nêu các vế L6 không áp dụng cho phép so nguyên thân hàm và cho đoạn T4.

**Đột biến khoá lớp.** Giữ ba biến thể đổi khoảng trắng, CRLF và CR. Cả ba phải đỏ nếu tiếp tục khai giống từng byte.

### G07 · P3 · `tuan-thu-luat-dac-ta-va-quan-tri`

**Một số lời khai về giới hạn bảo vệ và thời gian chờ rộng hơn phép đo.**

**Chỗ.** Đặc tả dòng 18–24, 69, 78, 98, 105 và 124. Rust dòng 37–42, 675–703 và 855–884.

- §0 mục 1 và §5 mục 2 cần ghi đủ điều kiện hai giờ đều đọc được và khác nhau. §0 dòng 24 đã thừa nhận trường hợp thiếu giờ vẫn có thể tắt nhầm.
- §4 ghi khe dài nhất tối đa `EXIT_WAIT`. Trong mã, `EXIT_WAIT` bằng 21 giây và chỉ bắt đầu sau khi nhận trả lời `/shutdown`. Trước đó còn `SHUTDOWN_ANSWER` bằng 45 giây và các bước kiểm cổng.
- Tôi dựng hai host `node` thử trả lời `/shutdown` sau 22 giây rồi thoát. Nền hoàn tất sau 22,471 giây, bản thử 22,472 giây. Cả hai rc 0. Đây là giới hạn có sẵn mà §4 mô tả chưa chính xác.
- Theo L7, các câu nói tới duyệt băm và duyệt merge nên gắn trực tiếp E3/E4 tương ứng. Kết quả ASUS có ca đỏ thuộc write set cần giữ nghĩa vụ E2 của M3(c) nếu được dùng trong hồ sơ gate Windows.

**Vá cả lớp.** Đồng bộ điều kiện của danh sách xin duyệt, mục tiêu, đoạn tài liệu và giới hạn §4. Phân biệt thời gian chờ phản hồi với thời gian chờ tiến trình hết. Giữ nguyên quyết định xử lý thiếu giờ của chủ kho.

**Đột biến khoá lớp.** Bỏ điều kiện giờ thực đọc được, thay tổng thời gian chờ bằng riêng `EXIT_WAIT`, hoặc coi ca đỏ Windows thuộc write set là tự được miễn đều phải bị bác khi đối chiếu bằng chứng.

## 4. Lệnh đã chạy và kết quả

Đo ngày 26-12-2026, từ khoảng 09:32Z đến 09:45Z. Scratch tại `/tmp/claude-0/s/862171019894/scratchpad/w75/nhap8/luot1`.

Các lệnh Cargo đều dùng toolchain `+1.83.0`, `--offline` và `CARGO_TARGET_DIR` trong scratch. Các phép A/B dùng thư mục dựng riêng cho nền và bản thử.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối |
| `git show HEAD:ops/specs/dkmt-hostd-gio-khoi-dong-r1.md` và `sha256sum` | 0 | Khớp băm được giao |
| `git archive 6ec7a66` trên thư mục skill, `git apply --check`, `git apply` trong bản sao | 0 | Áp được |
| `git diff --numstat` trên bản sao | 0 | Rust +155/−14, tài liệu +1 |
| `git diff --check` | 0 | Sạch |
| `_tinh_lop_tu_write_set` | 0 | 6 đường dẫn, `sensitive` |
| `cargo +1.83.0 test --locked --offline` nền | 0 | 61/61 |
| Cùng lệnh trên bản thử | 0 | 62/62 |
| `cargo +1.83.0 build --locked --offline` | 0 | Dựng được cả hai bản Linux |
| `python3 dot-bien.py <rust> <scratch>` | 0 | 26/26 có `g22` đỏ |
| `python3 tu-dong.py <bản-sao> <scratch>` | 0 | 12 đột biến, 9 bị bắt, 3 không dịch được |
| `python3 kiem-giu-nguyen.py <nền> <mới>` | 0 | 22/22 tên |
| `python3 kiem-tai-lieu.py <đặc-tả> <tài-liệu>` | 1 / 0 | Nền 0 đoạn, bản thử 1 đoạn |
| `python3 scripts/test_dkmt.py --only hostd:` | 0 | 12/12 |
| `python3 scripts/test_dkmt.py --only docs:` | 0 | 4/4 |
| `python3 scripts/test_dkmt.py --hostd <binary-nền>` | 0 | 2072/2072 |
| Cùng lệnh trên bản thử | 1 | 2071/2072, chỉ đỏ `bin:matches_its_sums` |
| `cargo +1.83.0 test --locked --offline -- g22` ×16 | 0 ×2, 101 ×14 | G05 |
| `python3 extra.py <skill>` | 0 | 9 đột biến sống, 1 bị bắt |
| `python3 guardprobes.py <skill>` | 0 | Đối chứng 2/2, bắt 10/10 đột biến |
| `cargo +1.83.0 test --locked --offline -- rv_ --nocapture` trên hai cây mô phỏng | 0 | G01, G02, có log từng lịch |
| `python3 checkprobes.py <nền> <mới>` | 0 | G03 và G05, giữ rc con trong log |
| `python3 interval.py <binary-nền> <binary-mới>` | 0 | G07 |
| `python3 trial-direct.py <skill>` | 0 | Host thử Linux đạt cả ba bước |
| `python3 -B .claude/dev/packet_loop.py kiem-verdict <ket-qua.json>` | 0 | `HỢP LỆ` |

Các lần chạy ban đầu thiếu hai tệp phụ trợ ngoài thư mục skill trong bản sao, làm một ca tài liệu và ca kiểm binary nền lỗi thiết lập. Đã bổ sung đúng hai tệp từ Git vào scratch và chạy lại. Một phép A/B ban đầu dùng chung cache Cargo cũng đã được loại khỏi bằng chứng và chạy lại với hai thư mục dựng riêng.

## 5. Đã kiểm và sạch

- Đầu và cuối lượt review, HEAD, tree, index, diff, danh sách tệp và băm tệp ignored có sẵn đều khớp. Không có delta quan sát được trong checkout.
- Hai nơi ghi PID của Rust đều ghi cả cặp khi nhánh ghi thực sự chạy. Bốn nơi xoá PID giữ nguyên thân mã nền.
- Trên tiến trình Linux thật trong điều kiện ổn định, lệch tick hoặc khác boot cho PID 0 và giữ tiến trình sống. Đúng giờ hoặc thiếu giờ ghi vẫn xử lý theo nền.
- Ca `direct` Linux dùng cổng riêng, Desktop Commander giả và tệp riêng. Trước khi sửa giờ, `/health` trả 200. Sau sửa giờ và `stop --force`, tệp có PID 0 và `/health` vẫn trả 200. Sau khôi phục tệp và `stop`, cổng hết trả lời và PID biến mất.
- T4 xử lý đúng cả tám biến thể đã thử, gồm ngắt dòng giữ nghĩa, đổi hậu tố, xoá đoạn, lặp đoạn, dòng trắng, dòng chỉ có dấu cách, dòng chỉ có tab và thêm hậu tố.
- Hai đường tạo trạng thái mới của PowerShell không chép hai trường StartId mới. Đường dừng đặt PID về 0. Các trường FileTimeUtc cũ không tham gia phép nhận diện mới của Rust.
- Đo được 57 dòng sản xuất thêm. PR #1924 đổi `SHA256SUMS` +5/−5. Dự kiến 161 dòng thêm trên sáu tệp, nằm trong cặp ngưỡng của ADR-0053 nếu đủ điều kiện hiệu lực.
- Ba dòng khai ADR-0055, ADR-0053 và ADR-0069 đúng mẫu. Hai OID land qua phép kiểm blob, cha thứ nhất và lịch sử first-parent tại hai mốc master được giao.
- Ba JSON tiền nhiệm có số lần xuất hiện tương ứng 3, 3, 3, 3 và 1 cho các lớp theo thứ tự bảng §9 của đặc tả. Cộng phần mang sang khớp các số 5, 5, 4, 4 và 3.
- E3 đã có chỉ thị đảo quyết định trong phạm vi packet. E4 và việc không chạm E5 được khai. Không yêu cầu khôi phục chính sách ngày 24-12.

**Windows theo ADR-0060 M3:** bước 1 không khớp vì đây không phải PR lưu trữ M8. Bước 2 khớp do đặc tả khai `windows: required`. Dừng tại bước 2.

## 6. Không đo được

- **`not_run`** — Windows native, mười lượt Desktop, nghiệm thu thủ công Windows, `build-release.sh --check`, CI, `scripts/tl.py --selftest`, `doctrine-scan`, Ruff và các gate thi công ngoài phạm vi lượt review đặc tả.
- **`failed`** — T5 trên bản thử chưa dựng lại binary. Đây là đối chứng đỏ đúng dự kiến. Các lỗi G04–G06 được giữ riêng theo phép đo.
- **`skipped`** — Không có ca Rust bị bỏ qua trong hai lượt đầy đủ đã chạy.
- **`not_measured`** — PID thực sự được hệ điều hành cấp lại theo đúng các lịch phản chứng, lỗi `GetProcessTimes` sau khi mở handle, thay đồng hồ Windows và tình trạng máy chủ kho hiện tại. Các lịch tái cấp PID được mô phỏng có đối chứng.
- Đã đọc mã Windows và hai báo cáo. Desktop 24/24 ba lượt, ASUS 23/24 ba lượt, mỗi máy 7/7 đột biến làm `g22` đỏ. ASUS có `g16` đỏ trên cả nền lẫn bản thử. Các báo cáo này chưa đủ chứng minh M3(a)–(c) trên ứng viên thi công.
- Clone không shallow nhưng thiếu ref `origin/master`. Không gọi GitHub theo chỉ thị. Vì vậy chưa xác nhận điều kiện ref vừa fetch của ADR-0053 và ADR-0055. Cần đo lại trước khi sử dụng các trần tương ứng.
- Model phục vụ từng request và effort thực tế chưa có bằng chứng máy đo trong lúc phát verdict. Không tự cấp mức assurance hoặc quyền merge.

## 7. Điểm dừng và bản ghi

Năm lớp đều mang vào packet hai lần xuất hiện. Lượt `changes_requested` này đưa **cả năm lớp lên lần thứ ba**. Theo ADR-0069 Q4 và Q6, phiên điều phối phải xét lại cách làm và ghi sổ mới neo đúng lượt này trước khi tiếp tục. Chưa chạm lần thứ năm. Tỷ lệ hội tụ chưa xác định vì đây là lượt 1 của packet mới.

Đã ghi và đọc lại `/tmp/claude-0/s/862171019894/scratchpad/w75/runs/e52e6d71/ket-qua.json`. Bộ kiểm `kiem-verdict` trả rc 0.

SHA-256 bản ghi là `19f7033db3dfa8306f3e2e572ddde4787152f6d56909aae4e02ca1b1cfaa280a`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-gio-khoi-dong",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "ff242522998699ae73fad1027659ba0da7083c05c116054895d2f5a56f3ee972",
  "luc": "2026-12-26T09:45:12Z",
  "reviewer": {"provider": "openai_codex", "model_family": "gpt"},
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "G01", "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "muc": "P1"},
    {"id": "G02", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P1"},
    {"id": "G03", "class_slug": "tat-nham-tien-trinh", "muc": "P1"},
    {"id": "G04", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "G05", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "G06", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P3"},
    {"id": "G07", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "finding_ids": ["G01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "finding_ids": ["G02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tat-nham-tien-trinh", "finding_ids": ["G03"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "finding_ids": ["G04", "G05", "G06"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "finding_ids": ["G07"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": []
}
```

KET_LUAN: changes_requested

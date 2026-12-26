VERDICT: changes_requested

**SHA-256 đặc tả tự tính:** `0972f652d8c62dd954b8f47659f2a1a03814cde2e24384a38833f18f05a2b5a5`

# Review đặc tả #1940 r2 — lượt 2

## 1. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn lượt 1 là `review/r1-l1/VERDICT.md`, neo SHA `b2cdac4a1b47ecc841cf47de1a313aedd65eb7af`. Tôi đã kiểm lại băm đặc tả r1 và chạy phản chứng trên các bản sao độc lập.

| ID | Phân loại | Bằng chứng tự đo |
|---|---|---|
| G01 | **VÁ SINH LỖI MỚI** | 31 lịch cũ khớp nền. Khi host mới ghi lại PID 100 với giờ 300, nền và r1 giữ PID 100, r2 ghi 0, gọi mở host một lần và lệnh `stop` sau bỏ sót host mới. |
| G02 | **VÁ HỜ** | Ba lịch cũ đều ghi được cặp. Khi đổi cổng trong lúc mở lại PID 777 và tạm thiếu giờ, r2 ghi 0 lần, giữ giờ cũ 100. Khi đọc được giờ 300, `stop` bỏ sót child mà nền dừng được. |
| G03 | **ĐÃ VÁ THẬT** | Ghi vết `g24` chỉ thấy PID 0 và PID 281 do ca mở. Chèn PID 200 vào vai tunnel làm chốt phản chứng đỏ trước khi thực thi lệnh hệ điều hành, rc 101. |
| G04 | **VÁ HỜ** | 46/46 đột biến tay bị bắt. Bốn đột biến bổ sung vẫn qua T2, Rust 64/64 và `hostd:` 12/12. Ba ca độc lập bắt được cả bốn. |
| G05 | **ĐÃ VÁ THẬT** | `g24` đạt 16/16 lần chạy riêng. `g8` và `g24` đạt khi cấm đọc PID giả 777 từ hệ điều hành. Đột biến đưa phép đọc thật trở lại làm `g8` đỏ, rc 101. |
| G06 | **ĐÃ VÁ THẬT** | T2 đạt 1749/1749 dòng. Thêm dấu cách, đổi LF thành CRLF hoặc CR đều còn 1748/1749, rc 1. |
| G07 | **VÁ HỜ** | Đã tách hai khoảng chờ. Mô phỏng trên cả hai bản cho thấy sau `/shutdown` chỉ hết hạn với `node` còn sống, tên khác trả thành công. Dòng 18 vẫn thiếu mã E trực tiếp. |

## 2. Kết luận và phạm vi

**Còn mở 0 P0, 2 P1, 1 P2 và 1 P3.** Chưa đủ điều kiện đóng băng r2.

Ba ca phản chứng mới có cùng điều kiện đạt trên cả ba bản cho kết quả sau.

| Bản | Số ca đạt | rc |
|---|---:|---:|
| Nền | 3/3 | 0 |
| r1 | 2/3 | 101 |
| r2 | 0/3 | 101 |

G01 và G02 bác bỏ lập luận tương đương với nền ở §2.3 trong hai lịch thực thi cụ thể.

| Thuộc tính | Kết quả |
|---|---|
| Packet | `dkmt-hostd-gio-khoi-dong` |
| Revision | 2 |
| Branch | `ops/dkmt-hostd-danh-tinh` |
| `reviewed_sha` | `b00f17827d199461e1a6895ffde83b19cdb20c1a` |
| Tree | `a2e6f99c6dd11cc928bd3eb02e6058f59041e42d` |
| Nền đặc tả | `6ec7a668c2a098c23e52c28b4259efe579f83f30` |
| Nền checkout trước hồ sơ | `93ada135f6b702c21e6f30efd1395b044def4b2a` |
| Tree thư mục skill tại cả ba mốc | `4c9f99bc9e4a5842d64a0a03c62a700e8fb23492` |
| Blob đặc tả | `23be3894505f48f5e15bec187d8ba8190abda7e1` |
| SHA-256 bản thử | `74fcf88e46d43305c0b1dd7a3baa063154f51973accf5b25e85844c9a1fcecc8` |
| Review Class | `sensitive` |
| Windows | `required` |
| Provider / model family | `openai_codex` / `gpt` |
| Execution surface / transport | `codex_cli` / `machine` |
| Run | `a180c27be0c54c92bf8dd4494f8308ba` |
| Môi trường | Linux x86_64, Cargo 1.83.0, Python 3.13.18, Node v22.24.0 |
| Sandbox | `workspace-write`, checkout được đối xử chỉ đọc |

Băm blob Git và băm tệp checkout đều khớp chỉ thị. Đây là review đặc tả trước lease thi công. Không suy ra generation hoặc quyền thi công từ lượt này.

Các dòng Rust dưới đây thuộc `rust/dkmt-hostd/src/supervisor.rs` của bản sao đã áp bản thử, trừ nơi ghi rõ nền.

## 3. Bảng lớp

| class_slug | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Cao nhất |
|---|---|---|---|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | Chỉ quên đúng tiến trình đã xử lý, bảo toàn bản ghi mới của người ghi khác. | 2 nơi ghi, 4 nơi xoá, 8 lời gọi cập nhật, 31 lịch cũ và 18 lịch bổ sung | G01 | mo | P1 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Child còn sống được nhận diện và thu hồi đúng sau khi ghi hoặc mất quyền ghi. | 2 nơi ghi, 2 đường đọc, 3 lịch child cũ và 8 tổ hợp bổ sung | G02 | mo | P1 |
| `tat-nham-tien-trinh` | Mọi thao tác dừng chỉ nhắm tiến trình được phép theo thông tin tại thời điểm kiểm tra. | 14 vị trí xét giờ, 2 đường dừng bridge, 2 đường dừng tunnel, 2 đường dừng child, ca thật và mô phỏng | — | dong | — |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi nghĩa vụ §2 có phép đo phân biệt được đúng và sai hoặc khai giới hạn. | 3 tiểu mục, 5 nhóm tiêu chí, 46 đột biến tay, 43 tự động, 4 bổ sung, 7 Windows đọc mã, T2 và T4 | G04 | mo | P2 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | Lời khai về hành vi, phạm vi, số đo và thẩm quyền khớp bằng chứng. | L1–L7, 6 ADR, 6 đường dẫn, 3 dòng khai, 11 JSON lịch sử và báo cáo Windows | G07 | mo | P3 |

Không mở slug mới. Mọi finding còn mở đều giữ ID và slug lượt trước.

## 4. Chi tiết finding

### G01 · P1 · `dong-bo-tep-trang-thai-va-thu-tu-tat`

**`start` xoá bản ghi mới khi PID được cấp lại cho một supervisor khác.**

**Chỗ.** Đặc tả dòng 45–52, 69–72 và 94. Rust dòng 1313–1367, đặc biệt 1344, 1357–1362.

**Cơ chế.** r2 giữ PID gốc để so tệp, nhưng lại dùng giờ của bản ghi cũ để quyết định kết thúc vòng chờ. Hai phép này có thể nói về hai tiến trình khác nhau đang lần lượt mang cùng một PID.

Lịch đã chạy bằng `Fake` trên nền, r1 và r2:

1. Host cũ mang PID 100, giờ `windows:100`. `start` cần thay host.
2. Host cũ dừng.
3. Một supervisor khác nhận PID 100, giữ cùng cấu hình, nhận cổng và ghi giờ `windows:300`.
4. Vòng chờ của lệnh đầu dùng bản ghi giờ 100 nên coi PID 100 đã hết.
5. `prepare_write` thấy host đang chạy nhưng cấu hình không đổi, nên cho ghi.
6. `st.mcp_pid == bridge.mcp_pid` đúng. Lệnh xoá PID của supervisor mới và gọi `spawn_bridge`.
7. `stop --force` tiếp theo không tìm được supervisor còn sống.

| Bản | Số lần chờ | PID cuối | Số lần gọi mở host | Host mới còn sống sau `stop` |
|---|---:|---:|---:|---|
| Nền | 50 | 100 | 0 | Không |
| r1 | 50 | 100 | 0 | Không |
| r2 | 0 | 0 | 1 | Có |

Kết quả lặp lại khi có và không có `--force`. Khi thiếu giờ cũ hoặc khi supervisor mới nhận PID 300, đối chứng không phát sinh việc xoá nhầm PID như trên.

Tôi cũng quét nhánh tunnel. Với cấu hình `direct` giữ nguyên và bản ghi tunnel được thay bằng cùng PID 200, giờ mới khác, nền và r1 giữ 200. r2 ghi 0 trong lúc tiến trình vẫn còn sống.

Hai đường xoá của `stop` khi gặp cùng PID và người ghi mới cũng có giới hạn trên nền. Tôi giữ chúng ở phạm vi #1941. Hồi quy nêu trên thuộc `start`, nơi r2 đã đổi kết quả vòng chờ.

**Vá cả lớp.** Bổ sung vào §2.2–§2.3 quy tắc kiểm tra lại dưới khoá trước khi quên PID. Khi PID trùng nhưng hai giờ được ghi đều có và khác nhau, phải bảo toàn bản ghi mới và nhường thao tác. Giữ cách xử lý của nền khi thiếu giờ. Cập nhật T2 để cho phép đúng thay đổi cần thiết.

**Đột biến khoá lớp.** Bỏ phép phân biệt hai giờ của cùng PID tại từng nơi quên tiến trình. Ca phải đỏ nếu PID mới bị xoá hoặc nếu lệnh mở thêm host sau khi người khác đã nhận cổng.

**Rủi ro khi vá.** Dùng toàn bộ `HostState` làm khoá so sẽ từ chối cả thay đổi token hoặc URL hợp lệ. Chỉ so danh tính của vai đang xử lý.

Bằng chứng trong scratch gồm `new-cases.rs`, `cases-plus.rs`, `plus.py`, `oracle.py` và `oracle-r2/out.log`.

### G02 · P1 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`

**`tunnel_round` vẫn có thể công nhận đã ghi child sau khi closure từ chối ghi.**

**Chỗ.** Đặc tả dòng 39, 44–48, 52 và 95. Rust dòng 181–186, 1682–1699, 3315–3329.

r2 đã sửa trường hợp G02 cũ khi cấu hình không đổi. Tổ hợp đổi cấu hình và tạm thiếu giờ vẫn còn lỗi.

1. Tệp giữ PID tunnel 777, giờ `linux:b-1:100`. Tiến trình cũ đã hết.
2. Child mới nhận lại PID 777.
3. Trong `open_tunnel`, cấu hình đổi sang cổng 9, giống tình huống `g23b`.
4. Giờ child tạm thời không đọc được.
5. `setup.check(st)` thất bại. Closure trả `false`, không ghi cặp mới.
6. `update_host_state` vẫn trả `Ok(st)`. Vì thiếu giờ, `st.live_tunnel(io)` trả 777, nên mã đặt `recorded = true`.
7. Đọc được giờ child `linux:b-1:300`. Tệp vẫn mang giờ 100. `status` báo tunnel đã hết và `stop` bỏ qua child.

| Bản | Số lần ghi trước `stop` | `TunnelReady` | Số lần dừng 777 | Child còn sống |
|---|---:|---|---:|---|
| Nền | 0 | true | 1 | Không |
| r1 | 0 | false | 0 | Có |
| r2 | 0 | false | 0 | Có |

Đối chứng không đổi cấu hình ghi đúng cặp. Đối chứng đọc được giờ ngay khi đổi cấu hình khiến r2 thu hồi child. Đối chứng PID khác cũng thu hồi child.

**Vá cả lớp.** Phân biệt kết quả ghi thực sự với kết quả đọc lại sau khi từ chối ghi. Khi xác nhận đã mất quyền quản lý cấu hình, xử lý child vừa mở bằng handle thuộc chính supervisor. Đặc tả cần giải quyết tường minh xung đột giữa yêu cầu thu hồi child ở T1b và yêu cầu giữ nguyên hành vi khi thiếu giờ.

Tôi thử riêng hai điều kiện trong scratch. Chỉ thêm phép bảo toàn bản ghi mới của G01 cho kết quả 5/6 ca đạt. Thêm kiểm tra mất cấu hình trước khi công nhận child cho kết quả 6/6. Phép thử thứ hai làm thay đổi hành vi ở trường hợp thiếu giờ, nên chưa thể nhận làm phương án thi công theo phạm vi hiện tại.

**Đột biến khoá lớp.** Cho closure từ chối ghi, PID trùng child và giờ child tạm thiếu. Khôi phục khả năng đọc giờ trước `status` và `stop`. Ca phải kiểm toàn bộ vòng đời child và số lần ghi thực tế.

**Rủi ro khi vá.** Vô điều kiện thu hồi mọi child sau một lần ghi thất bại có thể phá cơ chế thử ghi lại của nền. Phải tách lỗi I/O tạm thời khỏi việc cấu hình đã bị thay.

### G04 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

**T1 chưa kiểm đủ hai danh tính khác nhau và đường đọc giờ thật.**

**Chỗ.** Đặc tả dòng 38–48, 90–100 và 148–153. Rust dòng 93–98, 281–283, 3207–3246, 3261–3314 và 3345–3381.

`g22` thường dùng cùng một giờ ghi cho cả hai vai. `g23` cấp cùng giờ cho hai PID trong ca kiểm người ghi. `g24` kiểm tiến trình `node`, chưa kiểm đường đọc giờ của chính supervisor và tiến trình mang tên `devtunnel`.

Tôi bổ sung bốn đột biến.

| Đột biến | Nghĩa vụ bị vi phạm | T2 | Rust | `hostd:` |
|---|---|---:|---:|---:|
| `no_real_tunnel` | `RealIo.started` chỉ đọc giờ ảnh bridge | 1749/1749 | 64/64 | 12/12 |
| `no_self` | Không đọc giờ PID của chính supervisor | 1749/1749 | 64/64 | 12/12 |
| `mix_bridge` | Bridge lấy nhầm giờ tunnel khi trường ấy có giá trị | 1749/1749 | 64/64 | 12/12 |
| `mix_tunnel` | Tunnel lấy nhầm giờ bridge khi trường ấy có giá trị | 1749/1749 | 64/64 | 12/12 |

Cả bốn đều dịch được, T2 và các bộ kiểm trên đều rc 0.

**Phản chứng tiến trình Linux thật.** Tôi tạo tiến trình riêng từ bản sao `sleep` mang tên `devtunnel`, giữ PID 549 và thay giờ ghi lệch đúng một tick.

| Điều kiện | Nền | r2 | `no_real_tunnel` |
|---|---|---|---|
| Đúng giờ | true | true | true |
| Lệch một tick | true | false | true |
| Thiếu giờ ghi | true | true | true |

Bảng ghi giá trị `TunnelReady`. Cả chín lần gọi đều rc 0 và tiến trình thử còn sống.

Ngoài ra, dòng 94 khai so nguyên câu trả lời và tiến trình còn sống. Bốn đường `start` của `FLOWS` chỉ lấy lỗi, bỏ kết quả thành công. Dòng 3245 bỏ toàn bộ danh sách tiến trình còn sống khi `looks` có giá trị.

**Vá cả lớp.** Bổ sung ba phép kiểm độc lập:

- Kiểm `RealIo.started` của chính tiến trình và đối chiếu nguồn giờ thực.
- Kiểm một tiến trình thử mang tên `devtunnel`, gồm giờ đúng, khác và thiếu.
- Dùng hai giờ ghi khác nhau, thay độc lập giờ thật của từng vai và kiểm kết quả `stop`, `status`, tệp cuối.

Bổ sung các lịch G01 và G02 vào ma trận. Đo đúng kết quả thành công của `start` và trạng thái sống trong lịch tiến trình thoát xen kẽ.

**Đột biến khoá lớp.** Ba ca `rv_check_real_self`, `rv_check_real_tunnel`, `rv_check_two_records` đạt 3/3 trên bản thử nguyên trạng. Mỗi đột biến trên làm ít nhất một ca đỏ, rc 101.

**Rủi ro khi vá.** Dùng chính hàm cần kiểm làm nguồn duy nhất tính kết quả mong đợi sẽ lặp lại điểm mù. Tiến trình thật phải do ca mở và thu hồi.

Bằng chứng ở `extras.py`, `named.py`, `guard-extra.rs`, `guard.py`, `guard.log`, `status.py` và `status.log`.

### G07 · P3 · `tuan-thu-luat-dac-ta-va-quan-tri`

**§4 vẫn mô tả tuyệt đối một kết quả phụ thuộc vào tên tiến trình thay thế.**

**Chỗ.** Đặc tả dòng 18, 69–78, 90, 128 và 132. Rust dòng 840–853, 865–894.

r2 đã bổ sung `SHUTDOWN_ANSWER` và điều kiện cả hai giờ đọc được. Tôi đo lại hai host thử trả lời `/shutdown` sau 22 giây. Nền hoàn tất trong 22,485 giây và r2 trong 22,489 giây, đều rc 0.

Tuy nhiên dòng 73 khẳng định PID được cấp lại trong khe chờ thì lệnh chờ hết hạn và báo lỗi. Mô phỏng trên hai bản cho kết quả sau.

| Ảnh tiến trình thay thế sau `/shutdown` | Nền | r2 |
|---|---|---|
| `node` còn sống | Hết hạn | Hết hạn |
| Tên khác | Thành công | Thành công |

Với đường `--force` và tunnel, tôi còn mô phỏng PID đổi chủ sau phép kiểm tên, trước lúc chuyển lệnh dừng cho hệ điều hành. Cả hai bản đều đi tới điểm chuyển lệnh. Mọi lệnh hệ điều hành trong phản chứng này đều bị thay bằng ghi vết. Khi PID đã đổi chủ trước lúc xét giờ, r2 chặn được cả hai vai.

Đây là giới hạn có sẵn trên nền. §4 cần mô tả đúng phạm vi của nó.

Dòng 18 vẫn nói về duyệt băm mà chưa mang mã E trực tiếp theo L7. Điều kiện E3, E4 ở §7–§8 và E2 cho ASUS đã được bổ sung.

**Vá cả lớp.** Sửa §4 theo kết quả kiểm tên thực tế, nêu rõ giới hạn giữa phép kiểm và lúc thực hiện lệnh dừng. Gắn E3/E4 tương ứng tại câu duyệt băm. Ghi rõ từng vế L6 không áp dụng cho T4 và lý do.

**Đột biến khoá lớp.** Đổi lời khai thành luôn hết hạn khi PID được cấp lại hoặc luôn tránh được việc đổi chủ sau phép kiểm. Cả hai phải bị bác bằng đối chứng trên nền.

**Rủi ro khi vá.** Mở rộng phần mô tả thành nghĩa vụ thay đổi trình tự dừng sẽ vượt phạm vi chủ kho đã chốt.

## 5. Lệnh đã chạy và kết quả

Đo ngày 26-12-2026, khoảng 10:18–10:32 UTC. Scratch ở `/tmp/claude-0/s/862171019894/scratchpad/w75/nhap9`.

Các lệnh Cargo dùng `+1.83.0`, `--offline` và thư mục dựng trong scratch. Hai bộ đột biến chạy nối tiếp.

| Lệnh hoặc phép đo | rc | Kết quả |
|---|---:|---|
| `git rev-parse HEAD HEAD^{tree}` | 0 | Khớp đầu và cuối |
| `git show HEAD:ops/specs/dkmt-hostd-gio-khoi-dong-r2.md` và `sha256sum` | 0 | Khớp băm được giao |
| `git archive 6ec7a66`, `git apply --check`, `git apply` trong bản sao | 0 | Áp được |
| `git diff --numstat`, `git diff --check` | 0 | Rust +296/−28, tài liệu +1, sạch |
| `_tinh_lop_tu_write_set` | 0 | 6 đường dẫn, `sensitive` |
| `cargo +1.83.0 test --locked --offline` nền | 0 | 61/61 |
| Cùng lệnh trên r2 | 0 | 64/64 |
| `cargo +1.83.0 build --locked --offline` | 0 | Dựng được cả hai bản Linux |
| `cargo +1.83.0 test --locked --offline -- supervisor::tests::g2` ×20 | 0 ×20 | Mỗi lượt 5/5 |
| Cùng lệnh lọc `g24` ×16 | 0 ×16 | Mỗi lượt 1/1 |
| `python -B dot-bien.py <rust> <scratch>` | 0 | 46/46 có ca mục tiêu đỏ |
| `python -B tu-dong.py <bản-sao> <scratch>` | 0 | 43 đột biến, 32 bị bắt, 11 không dịch được |
| `python -B kiem-giu-nguyen.py <nền> <r2>` | 0 | 18 chỗ đổi, 1749/1749 dòng, 63 dòng thêm sau biến đổi |
| `python -B kiem-tai-lieu.py <đặc-tả> <tài-liệu>` | 1 / 0 | Nền 0 đoạn, r2 1 đoạn |
| `python -B phan-chung.py` với 5 tệp Rust lượt 1 | 0 | Chạy lại trực tiếp 5/5 ca trên mỗi bản |
| `python -B plus.py` | 0 | Đo các lịch bổ sung trên nền, r1, r2 |
| `python -B oracle.py` | 0 | Cargo con lần lượt rc 0, 101, 101 |
| `python -B probe35.py` | 0 | Đối chứng đạt, hai đột biến rc 101 |
| `python -B guard.py` | 0 | Bản nguyên trạng 3/3, cả bốn đột biến rc 101 |
| `python -B named.py` | 0 | Bốn đột biến đều qua `hostd:` 12/12 |
| `python -B status.py` | 0 | 9 phép thử trạng thái trên tiến trình thật |
| `python -B interval.py` và `interval2.py` | 0 | Đối chứng thời gian và các lịch §4 |
| `python -B modelcheck.py` | 0 | Hai phương án thử cho Cargo con rc 101 và 0 |
| `python -B scripts/test_dkmt.py --only hostd:` | 0 | 12/12 |
| `python -B scripts/test_dkmt.py --only docs:` | 0 | 4/4 |
| `python -B scripts/test_dkmt.py --hostd <binary-nền>` | 0 | 2072/2072 |
| Cùng lệnh trên r2 | 1 | 2071/2072, chỉ đỏ `bin:matches_its_sums` như dự kiến trước khi dựng `bin/` |
| `python -B .claude/dev/packet_loop.py kiem-verdict <ket-qua.json> --truoc <dac_ta-1.json>` | 0 | `HỢP LỆ` |

**Các lần chạy loại khỏi bằng chứng.** Bản sao ban đầu thiếu hai tệp phụ trợ của bộ kiểm tài liệu và binary. Một lượt Cargo dùng lại hiện vật của cây phản chứng. Một lượt kiểm đột biến dùng sai tên binary `program`, làm sai phép kiểm ảnh tiến trình và đã dừng với rc 130. Tôi đã bổ sung đúng tệp từ Git, dựng lại các cây nguyên trạng bằng thư mục riêng và chạy lại với tên `dkmt-hostd`.

## 6. Đã kiểm và sạch

- HEAD, tree, index, diff và băm nội dung checkout đầu/cuối trùng nhau. Tệp ignored `launcher.cpython-313.pyc` đã có từ đầu, không đổi. Không có delta quan sát được.
- Hai nơi ghi PID ghi cả cặp khi closure được phép ghi. Bốn nơi xoá PID giữ trình tự của nền.
- Đã kiểm đủ 18 thay đổi trong `thay.py` và 14 vị trí gọi `live_bridge` hoặc `live_tunnel`. Không tìm thấy vị trí hỏi hay dừng trực tiếp theo PID trong sáu hàm thuộc §2.2 bị bỏ sót.
- Khi PID lạ đã mang giờ khác ngay tại phép kiểm, bản thử giữ tiến trình thử còn sống và `TunnelReady` phản ánh đúng điều kiện.
- G03, G05 và G06 đã đóng bằng phản chứng độc lập.
- T4 đạt khi xuống dòng giữ nghĩa, đỏ khi đổi chữ, đổi hậu tố, chèn dòng trống, lặp đoạn, xoá đoạn hoặc xoá nội dung.
- Rust sản xuất +83/−20 dòng, phần test +213/−8 dòng. PR #1924 đổi `SHA256SUMS` +5/−5. Dự toán tương ứng 302 dòng thêm trên sáu tệp nếu bản dựng có cùng dạng thay đổi.
- Ba dòng khai đúng mẫu và xuất hiện đúng một lần. Hai OID ADR-0053 và ADR-0055 vượt phép kiểm blob, cha thứ nhất và lịch sử first-parent tại các mốc master được giao.
- Đã đếm lại 11 JSON của #1867, #1875, #1935 và lượt 1 của #1940. Tính cả phần kế thừa, cả năm lớp đều mang vào #1940 hai lần xuất hiện, sau lượt 1 thành ba lần.
- Hai đường tạo trạng thái PowerShell không chép trường `StartId` mới. Đường dừng đặt PID về 0.
- Quyết định bỏ chính sách ngày 24-12 cho gói này được giữ nguyên trong đánh giá.

**Windows theo ADR-0060 M3.** Bước 1 không khớp vì đây không phải PR lưu trữ M8. Bước 2 khớp do đặc tả khai `windows: required`. Dừng tại bước 2.

## 7. Không đo được

- `not_run` — Windows thật, CI, `build-release.sh --check`, mười lượt Desktop, phép đo thủ công Windows và các gate thi công chung.
- `passed` theo báo cáo được cung cấp — Desktop 26/26 ba lượt, đối chứng 5/5, bảy đột biến Windows đều có ca mục tiêu đỏ. Tôi đã đọc mã và kiểm lại bảy neo đột biến. Chưa tự chạy trên Windows, chưa có đủ cặp bằng chứng M3.
- `failed` — `bin:matches_its_sums` trên bản thử chưa dựng lại, đúng đối chứng âm T5. Ba ca phản chứng mới đỏ trên r2.
- `skipped` — không có ca bị bỏ qua trong các bộ Rust nguyên trạng đã chạy.
- Không có ref `origin/master` trong clone được giao. Không gọi GitHub hoặc fetch theo chỉ thị. Vì vậy chưa xác minh được điều kiện ref vừa fetch của ADR-0053/0055, chưa chứng nhận hiệu lực nâng trần tại thời điểm đóng băng.
- Chưa xác minh trực tuyến mục sổ #1940, thẩm quyền E3/E4, tình trạng lease khác và closure động của dispatcher.
- PID được hệ điều hành cấp lại thật sự, lỗi `GetProcessTimes` trên handle đã mở và thay đổi đồng hồ Windows chưa được đo. Các lịch cấp lại PID dùng mô phỏng kiểm soát được.
- Model phục vụ cụ thể, effort phục vụ, rc cuối và băm stdout hoàn chỉnh của chính run này là `KHONG_DO_DUOC` tại thời điểm xuất verdict.

## 8. Hội tụ và điều kiện dừng

Theo PROTOCOL §12 và ADR-0069 Q4, tỷ lệ đóng lớp từ lượt 1 sang lượt 2 là **1/5 = 20%**.

| Lớp | Sau lượt 1 | Sau lượt 2 |
|---|---:|---:|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 | 4 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 3 | 4 |
| `tat-nham-tien-trinh` | 3 | 3 |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 3 | 4 |
| `tuan-thu-luat-dac-ta-va-quan-tri` | 3 | 4 |

Bốn lớp còn mở cần mục sổ `xet_lai_cach_lam` mới neo `loai=dac_ta luot=2` theo Q6. Đây là chuyển tiếp đầu tiên dưới 50% của packet này. Chưa chạm lần xuất hiện thứ năm. Nếu một trong bốn lớp ấy tiếp tục xuất hiện ở lượt tiếp theo, Q4 yêu cầu dừng cứng và tách.

Phương án sửa phải giữ phạm vi chủ kho đã giao. G02 cần được xử lý rõ trong đặc tả vì phương án thu hồi child khi mất cấu hình có thể thay đổi hành vi lúc thiếu giờ.

## 9. Bản ghi JSON

Đã ghi và đọc lại `/tmp/claude-0/s/862171019894/scratchpad/w75/runs/a180c27b/ket-qua.json`, 3539 byte.

SHA-256 `6a419c8daeb3b76a94b31b75810296e5cf68fcbf47e322eef78533cec15a5635`. `kiem-verdict` cùng bản ghi lượt 1 trả rc 0.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-gio-khoi-dong",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "0972f652d8c62dd954b8f47659f2a1a03814cde2e24384a38833f18f05a2b5a5",
  "luc": "2026-12-26T10:32:38Z",
  "reviewer": {"provider": "openai_codex", "model_family": "gpt"},
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {"id": "G01", "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "muc": "P1"},
    {"id": "G02", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "muc": "P1"},
    {"id": "G04", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "muc": "P2"},
    {"id": "G07", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "muc": "P3"}
  ],
  "bang_lop": [
    {"class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "finding_ids": ["G01"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "finding_ids": ["G02"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P1"},
    {"class_slug": "tat-nham-tien-trinh", "finding_ids": [], "trang_thai": "dong", "muc_cao_nhat_con_mo": null},
    {"class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "finding_ids": ["G04"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P2"},
    {"class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "finding_ids": ["G07"], "trang_thai": "mo", "muc_cao_nhat_con_mo": "P3"}
  ],
  "doi_chieu": [
    {"finding_id_truoc": "G01", "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat", "nhan": "VÁ SINH LỖI MỚI", "bang_chung": "31 lịch cũ khớp nền. Khi host mới ghi lại PID 100 với giờ 300, nền và r1 giữ 100, r2 ghi 0, gọi spawn một lần và stop sau không dừng được host."},
    {"finding_id_truoc": "G02", "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc", "nhan": "VÁ HỜ", "bang_chung": "Ca cũ ghi được cặp. Đổi cổng khi mở lại PID 777 và tạm thiếu giờ khiến r2 ghi 0 lần, giữ giờ 100. Khi đọc được 300, stop bỏ sót child mà nền dừng được."},
    {"finding_id_truoc": "G03", "class_slug": "tat-nham-tien-trinh", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "Ghi vết g24 chỉ thấy PID 0 và PID 281 do ca mở. Chèn PID 200 vào vai tunnel bị chốt thử chặn trước lệnh hệ điều hành, rc 101."},
    {"finding_id_truoc": "G04", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "nhan": "VÁ HỜ", "bang_chung": "46/46 đột biến tay bị bắt. Bốn đột biến mới vẫn qua T2, Rust 64/64 và hostd 12/12. Ba ca độc lập đạt trên r2 và bắt cả bốn, rc 101."},
    {"finding_id_truoc": "G05", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "g24 đạt 16/16 lần chạy riêng. g8 và g24 qua chốt thử cấm đọc PID giả 777. Đổi người ghi sang đọc PID 777 từ hệ điều hành làm g8 đỏ, rc 101."},
    {"finding_id_truoc": "G06", "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang", "nhan": "ĐÃ VÁ THẬT", "bang_chung": "T2 đạt 1749/1749 dòng, rc 0. Thêm dấu cách, đổi LF thành CRLF hoặc CR đều còn 1748/1749, rc 1."},
    {"finding_id_truoc": "G07", "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri", "nhan": "VÁ HỜ", "bang_chung": "Đã tách hai khoảng chờ. Mô phỏng sau /shutdown trên cả hai bản chỉ hết hạn với node còn sống, tên khác trả thành công. Dòng 18 vẫn thiếu mã E trực tiếp."}
  ]
}
```

KET_LUAN: changes_requested

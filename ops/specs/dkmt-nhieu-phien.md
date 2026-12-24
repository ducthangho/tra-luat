tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required
---
kieu: dac_ta_packet
packet_id: dkmt-nhieu-phien
revision: 3
packet_issue: 1873
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm kèm khối nang_tran ở mục 5
---

# dkmt-nhieu-phien r3 — nhiều phiên dùng chung một máy, và skill chạy bằng Rust ngay từ lệnh đầu

- `executor`: `claude`, chính phiên Claude Code đang soạn đặc tả này; không gọi thêm CLI `claude`.
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local`; model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: lời chủ kho ngày 24-12-2026, chép ở Issue #1873; chủ kho gỡ tạm giữ bằng câu "Soạn đặc tả #1873".
  Không có dòng kế hoạch.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `origin/master` `d6177c91` trên 28 đường dẫn ở mục 4).
- `immutable_baseline`: `d6177c913f37a143812fdd10368befe4bae08caa`.
- `environment`: viết trên Linux (cloud); đo trên Linux và Windows.

Đường dẫn trong đặc tả tính từ `.agents/skills/dieu-khien-may-tinh/`, trừ khi ghi khác. **hostd** là `dkmt-hostd` chạy trên máy
đích. **DC** là Desktop Commander, tiến trình con của hostd; mỗi máy có một DC dùng chung cho mọi phiên, mỗi lần mở là một
**đời** (`gen_id`). **Router** là bên gọi: `dkmt-router` (Rust), `dc-router.py`, `dc-mcp-server.mjs`. **RDC** là kênh dự phòng
Remote Desktop Commander, không đi qua hostd.

## 1. Phép đo nền

Đo ngày 24-12-2026, từ 04:20Z đến 06:15Z, DC 0.3.9, bằng bản chép tạm; không đụng hostd đang chạy.

| đo gì | kết quả |
|---|---|
| Phiên đến muộn vào `ensure_ready` (Linux, chèn 1,5 s chờ) | DC đang tốt bị khởi động lại; lệnh của phiên kia nhận `executed: unknown`. Kiểm lại trong khóa thì hết |
| Nhận ra cùng một tệp (ASUS, Desktop) | so mã tệp đúng với mọi tên đã thử mở được; so đường dẫn chuẩn hóa sót liên kết cứng và UNC |
| Lệnh ghi treo ở tệp tạm (Linux, FIFO) | tệp gốc nguyên vẹn; lệnh cũ tỉnh lại chỉ ghi vào tệp tạm. Đủ 16 lệnh treo thì DC không ghi được tệp nào |
| `ReplaceFile` (ASUS, Desktop) | giữ quyền, luồng dữ liệu phụ và bản cũ. Lỗi 32 khi chương trình khác mở tệp mà không cho xóa, dù ghi thẳng khi ấy có thể vẫn được |
| `list_sessions` (Linux, Desktop) | chỉ thấy tiến trình còn gắn với cửa sổ lệnh. Dừng riêng DC thì các chương trình nó mở vẫn chạy |
| DC khi stdin đóng (Linux) | tự thoát sau 0,5 s lúc rảnh; vẫn sống sau 8 s khi vừa có chương trình chạy vừa có lệnh ghi treo |
| Băm và chép 100 MB | băm 0,14–0,94 s; chép trong cùng ổ 0,07–1,1 s; `ReplaceFile` kèm bản cũ 32–114 ms |
| Khởi động | Rust 2 ms (Linux), 9 ms (Desktop, lần đầu 173 ms); Python 100–150 ms (Linux) |
| Biên dịch router từ đầu | 27 s (cloud, 4 nhân) |
| Dựng chéo từ Linux, Rust 1.83.0, mingw GCC 13 | hai lượt ở cùng đường dẫn cho ba tệp giống hệt từng byte; bản Windows chạy được trên Desktop. Khác đường dẫn thì tệp khác |
| Bản Linux dựng trên glibc 2.39 | ký hiệu bắt buộc cao nhất là glibc 2.34 |
| DC nhận tham số (đọc mã 0.3.9) | bỏ qua tham số lạ; `mode` vắng là `rewrite`, giá trị khác thì báo lỗi; `write_pdf` ghi vào `outputPath` nếu có; `~` là thư mục người dùng, đường dẫn tương đối theo thư mục chạy của DC; `move_file` không tự chuyển vào trong một thư mục có sẵn; không công cụ ghi nào tự tạo thư mục cha |
| Khóa quyền thư mục bằng `icacls` có `(OI)(CI)` (Desktop) | tệp nằm sâu hai cấp thừa hưởng đúng ba mục quyền |
| Băm một tệp nhỏ bằng `certutil` (Desktop) | 91 ms lần đầu, 44 ms lần sau |
| `cargo test --locked` | `dkmt-hostd` 18 ca, `dkmt-router` 29 ca; `test_dkmt.py` 1608 ca Linux, 1596 ca Windows |

## 2. Lỗi

1. `ensure_ready` kiểm `ready` ngoài `init_lock`; luồng tới muộn khởi động lại DC đang tốt. Nếu `start_and_handshake` panic thì
   `in_prog` kẹt ở `true` và mọi lệnh sau chờ mãi.
2. `on_child_eof`, `on_handshake_failed` so đời, nhả khóa rồi mới gọi `terminate_current_child`; hàm này không biết đời nào cần
   giết và báo lỗi cho **mọi** yêu cầu đang chờ, kể cả của đời mới.
3. Hai phiên cùng ghi một tệp thì bản sau đè bản trước, không ai biết.
4. Mọi lỗi JSON-RPC trong trả lời HTTP 200 có `error.data.executed: false` làm cả ba router lùi sang RDC. Một lần từ chối ghi viết theo dạng ấy sẽ bị
   vượt qua.
5. `cmd_stop` và nhánh thay hostd trong `cmd_start` dừng tiến trình ngay, không hỏi có lệnh nào đang chạy. Khi đổi sang
   `direct`, `cmd_start` dừng cả tunnel trước đó. `/health` quá hạn cũng bị coi như hostd đã chết.
6. Tệp `.lock` quá 15 s bị xóa mà không kiểm chủ, ở `osutil.rs`, `dc-router.py`, `dc-mcp-server.mjs`; bên cũ khi xong lại xóa
   khóa của bên mới.
7. Kho không có bản Rust dựng sẵn. `SKILL.md` chỉ sang `dc-router.py` ở nhiều bước, nên lệnh đầu thường chạy bằng Python.

Lỗi 1 (phần khởi động lại) đã dựng lại được; phần còn lại đọc từ mã.

## 3. Quyết định

Cột "ai": **chủ kho** là đã chốt; **đề xuất** là phiên chọn, có hiệu lực khi chủ kho duyệt băm này.

### 3.1 Lõi đồng bộ (`bridge.rs`)

| mã | quyết định | ai |
|---|---|---|
| A1 | Kiểm lại `shutting_down` và `ready` khi đang giữ `init_lock`, ngay trước `in_prog = true`; kiểm lại `shutting_down` khi giữ `state`, ngay trước khi lưu DC mới, đang đóng thì dừng DC ấy luôn. Phần sau lần kiểm ngoài khóa là một hàm riêng để test gọi thẳng | đề xuất |
| A2 | `in_prog` được trả về `false` và đánh thức luồng chờ bằng `Drop`, kể cả khi panic | đề xuất |
| A3 | Dọn DC mang số đời, so và lấy ra trong cùng một lần giữ `state`; đời lệch thì không làm gì. Đóng stdin của đời ấy trước, báo lỗi cho yêu cầu của nó sau. Dừng và chờ tiến trình sau khi đã nhả `state`. `start_and_handshake` và `close` dọn đời đang có | đề xuất |
| A4 | `PendingEntry` ghi `gen_id`; dọn một đời chỉ báo lỗi cho yêu cầu của đời ấy. `call_tool` lấy `gen_id` và stdin trong cùng một lần giữ `state` | đề xuất |
| A5 | Luồng đọc luôn báo "đời này đã hết" khi thoát, kể cả khi panic (`Drop`). `status_snapshot` thấy DC đã thoát thì dọn đúng đời ấy, sau khi nhả `state` | đề xuất |
| A6 | Thứ tự khóa toàn hostd: cổng xả, khóa tệp của `fileguard`, `init_lock`, `state`, `pending`. Không lấy ngược. Cổng xả chỉ giữ trong lúc đổi bộ đếm, không giữ khi chờ. Mã trong `bridge.rs` không gọi vào `fileguard`: nó chỉ đẩy "đời này đã hết" và "yêu cầu này đã trả lời muộn" vào một hàng đợi; một luồng riêng, không giữ khóa nào, đọc hàng đợi để gỡ khóa và xóa tệp tạm | đề xuất |

### 3.2 Bảo vệ ghi tệp (`fileguard.rs`, gọi từ `http_server.rs`)

| mã | quyết định | ai |
|---|---|---|
| B1 | Khóa nằm trong bộ nhớ hostd, chỉ giữ trong một lệnh ghi. Một lệnh giữ mọi khóa của tệp đích: khóa tên (thư mục cha đã chuẩn hóa cộng tên, bỏ phân biệt hoa thường trên Windows) và, nếu tệp đã có, khóa mã tệp (ổ và số tệp). Lấy theo thứ tự cố định, khóa trùng chỉ lấy một lần; lấy xong tính lại, khác thì nhả và làm lại. Chờ tối đa 10 s rồi từ chối `BUSY` | đề xuất |
| B1b | Tệp đích: `path` của `write_file`; `file_path` của `edit_block`; `outputPath` của `write_pdf` nếu là chuỗi khác rỗng, không thì `path`; `destination` của `move_file`, còn `source` chỉ cần khóa. hostd đặt sẵn thư mục chạy cho DC và giải `~`, đường dẫn tương đối giống mục 1, rồi gửi đường dẫn tuyệt đối cho DC; `~` theo `USERPROFILE` trên Windows, `HOME` trên Linux. `read_file` (B11) giải đường dẫn cùng cách. Đường dẫn qua symlink trỏ tới tệp thật được theo tới tệp thật, trừ `move_file`. Thư mục cha chưa có thì chuyển nguyên cho DC báo lỗi. Đích là thư mục, symlink hỏng hay không giải được thì từ chối `BAD_PATH` | đề xuất |
| B2 | Tham số mới `expected_sha256` cho `write_file`, `edit_block`, `write_pdf`, `move_file` (băm của tệp đích), và `want_sha256` ở B11. hostd gỡ cả hai trước khi chuyển cho DC. `expected_sha256` mà tệp đích không có thì là băm lệch | đề xuất |
| B3 | Khi lệnh sẽ đè một tệp đã có: băm khớp thì ghi, không lưu bản cũ; không kèm băm thì lưu bản cũ, ghi và cảnh báo; băm lệch thì từ chối | chủ kho |
| B4 | Cần lưu bản cũ mà không lưu được thì dừng, không ghi, báo lý do | chủ kho |
| B5 | "Đè" là `write_file` có `mode` khác `append` (kể cả vắng), `write_pdf` lên đích đã có, `move_file` lên đích đã có. `edit_block` và `append` chỉ cần khóa; có kèm băm thì vẫn so | đề xuất |
| B6 | Từ chối là một kết quả công cụ bình thường có `isError: true` và dòng đầu `DKMT_REFUSED <mã>: chưa ghi gì`. Không dùng lỗi JSON-RPC, nên cả router đang cài cũng không lùi sang RDC. Mã: `HASH_MISMATCH`, `BUSY`, `BACKUP_FAILED`, `STUCK_WRITE`, `DRAINING`, `BAD_PATH`. Lệnh ghi qua tệp tạm bị quá hạn cũng trả theo dạng này với mã `WRITE_TIMEOUT`, vì tệp gốc chưa đổi | đề xuất |
| B7 | `write_file` kiểu đè và `write_pdf`: DC ghi vào tệp tạm cạnh tệp đích, giữ phần mở rộng; DC báo xong thì hostd xem lại mã tệp, cỡ và giờ sửa của tệp đích, khác lúc đo băm thì từ chối `HASH_MISMATCH`, không khác thì đổi tên thành tệp đích, giữ quyền tệp. Lúc đầu chưa có mà lúc xong đã có tệp đích cũng là `HASH_MISMATCH`; tệp mới được đặt bằng cách không đè. Mọi nhánh từ chối đều xóa tệp tạm. DC quá hạn thì nhả khóa ngay; tệp tạm trễ bị xóa khi DC trả lời hoặc khi đời ấy kết thúc. Trong nội dung DC trả về, đường dẫn tạm được thay bằng đường dẫn thật | đề xuất |
| B8 | Ghi thẳng, không qua tệp tạm, khi: ổ không phải NTFS hay ReFS trên Windows (gồm ổ ảo Google Drive và ổ mạng); tệp đích có liên kết cứng; hoặc như B8b. Bản cũ lưu theo B3 | đề xuất |
| B8b | Tệp đích đang bị chương trình khác mở nên không đổi tên được: xóa tệp tạm; có kèm băm thì so lại, lệch thì từ chối; rồi luôn lưu bản cũ, kể cả khi băm khớp, và ghi thẳng; không báo lỗi, chỉ kèm cảnh báo có đường dẫn bản cũ. Không lưu được thì theo B4. Ghi thẳng cũng bị chặn thì trả lỗi của DC | chủ kho |
| B9 | Lệnh ghi thẳng, `append`, `edit_block`, `move_file` quá hạn thì trả "không rõ kết quả" như hiện nay, và chỉ các tệp của lệnh ấy bị khóa với mã `STUCK_WRITE`. hostd giữ sổ chờ trả lời muộn theo số yêu cầu và đời; DC trả lời muộn hoặc đời ấy kết thúc thì gỡ khóa. Để gỡ, hostd thử khởi động lại DC một lần sau khi có lệnh quá hạn, sau đó cách nhau ít nhất 60 s: chỉ khi bộ đếm lệnh bằng 0 và không giữ khóa tệp nào, đóng cổng hoàn toàn như D1, hỏi `list_sessions`; rỗng thì khởi động lại. Lệnh hỏi ấy lỗi, quá 5 s hoặc không rỗng thì mở cổng lại và không khởi động lại | đề xuất |
| B10 | Có 4 lệnh ghi quá hạn chưa trả lời, **kể cả lệnh ghi tệp tạm**, thì mọi lệnh ghi mới bị từ chối `STUCK_WRITE`, kèm PID trong `list_sessions` nếu lấy được. B9 tự khởi động lại cũng áp cho lệnh ghi tệp tạm | đề xuất |
| B11 | `read_file` một tệp cục bộ tới 10 MB trả `_dkmt.sha256`, tính **trước** khi DC đọc. Lệnh ghi thành công trả băm mới. Tệp lớn hơn thì chỉ tính khi lệnh có `want_sha256: true` | đề xuất |
| B12 | hostd chỉ đặt băm và cảnh báo vào `_dkmt` của kết quả, không thêm khối nội dung; riêng câu từ chối nằm trong nội dung. Router dòng lệnh in băm và cảnh báo ra stderr; với `--json` thì chúng nằm trong JSON. Bản MCP thêm một khối nội dung riêng. Khi lệnh đi RDC, router gỡ hai tham số mới và báo "không có khóa" | đề xuất |

### 3.3 Bản cũ của tệp

| mã | quyết định | ai |
|---|---|---|
| C1 | Đặt ở `~/.dkmt/backup/<ngày UTC>/`, tên phẳng: giờ tới mili giây, 4 ký tự ngẫu nhiên, 8 ký tự băm của đường dẫn, tên tệp bỏ ký tự cấm và cắt còn 40 ký tự; chỉ tạo mới, không đè. Linux: thư mục 0700, tệp 0600. Tên bỏ dấu chấm và dấu cách ở cuối. Windows: khóa quyền thư mục `backup` cho người dùng, `SYSTEM` và `Administrators`, có cờ thừa hưởng `(OI)(CI)`; hàm `lock_private_acl` cho tệp giữ nguyên | đề xuất |
| C2 | Giữ 7 ngày, tối đa 500 MB mỗi máy, xóa cũ trước, tính theo giờ lưu của từng tệp. Dọn khi hostd khởi động, sau mỗi lần lưu và mỗi giờ | đề xuất |
| C3 | Tệp bí mật chỉ giữ 24 giờ. Xét ngay lúc lưu theo đường dẫn gốc đầy đủ và theo đường dẫn thật, rồi đặt vào `~/.dkmt/backup/secret/`; bước dọn chỉ nhìn thư mục, không đoán lại theo tên. So không phân biệt hoa thường: `.env*`, `.npmrc`, `.netrc`, `.pypirc`, `*.pem`, `*.key`, `*.pfx`, `*.p12`, `*.ppk`, `*.jks`, `*.keystore`, `*.kdbx`, `id_*`, tên chứa `credential`, `secret`, `token`, `cookie`, và `~/.dkmt/*.json` | đề xuất |
| C4 | Một bản cũ tối đa 200 MB; ổ chứa `~/.dkmt/backup` phải còn trống ít nhất cỡ tệp cộng 100 MB; không đủ thì theo B4 | đề xuất |
| C5 | Cảnh báo chỉ nêu đường dẫn bản cũ và băm, không nêu nội dung | đề xuất |

### 3.4 Dừng và cài lại hostd

| mã | quyết định | ai |
|---|---|---|
| D1 | Thêm `POST /shutdown`: hostd tự xả rồi **tự thoát**. Nó đóng cổng (lệnh mới bị từ chối `DRAINING`, kể cả lệnh đọc), chờ mọi lệnh đang xử lý xong tối đa 30 s. Khi bộ đếm về 0, trong cùng một lần giữ cổng nó chuyển sang chặn **mọi** lệnh, kể cả nhóm ở D2, rồi mới tự hỏi `list_sessions`. Đạt thì trả lời "sẽ thoát", đóng DC, thoát. Không đạt thì mở cổng lại rồi mới trả lỗi. Cổng do chính hostd giữ nên bên gọi có chết cũng không kẹt | đề xuất |
| D2 | Lệnh `read_process_output`, `interact_with_process`, `force_terminate`, `list_sessions` vẫn được nhận trong lúc chờ bộ đếm về 0 và cũng được đếm. Hai lần gọi `/shutdown` cùng lúc: lần sau nhận lỗi "đang xả". Bắt buộc có secret khác rỗng và khớp; hostd chạy `--allow-no-secret` từ chối đường này. Không chặn thêm theo địa chỉ: ai có secret vốn đã chạy được mọi lệnh trên máy ấy | đề xuất |
| D3 | Còn cửa sổ lệnh trong `list_sessions`, hoặc lệnh hỏi lỗi hay quá 5 s, thì không thoát; trả danh sách PID và tên lệnh đang chạy. Chỉ `--force` mới bỏ qua | đề xuất |
| D4 | `stop` và nhánh thay hostd trong `start` gọi `/shutdown` với hạn đọc 45 s, chờ PID biến mất tối đa 10 s, rồi mới dừng tunnel. Không giết tiến trình khi thiếu `--force`: gồm hostd cũ chưa có `/shutdown`, `/health` quá hạn mà PID còn sống, và hostd chưa thoát. Lần cài đầu phải dùng `--force`, hỏi chủ kho trước (E4) | đề xuất |
| D5 | hostd đóng DC trước khi thoát và chờ nó tối đa 5 s, quá thì dừng đúng tiến trình con mà nó đang giữ. `--force` giữ cách dừng hiện nay. `devtunnel-host.ps1` không có `--force`; tài liệu chỉ dùng `dkmt host stop --force` | đề xuất |

### 3.5 Khóa `.lock` của tệp cấu hình

E1 (đề xuất): khóa được tạo kèm một mã ngẫu nhiên của chủ. **Mọi** thao tác xóa `.lock`, kể cả của chủ, chỉ làm khi đang giữ
`.lock.gd` (tạo độc quyền, xóa ngay sau đó). Vì `.lock` còn đó thì không ai tạo mới được, nên khi giữ `.lock.gd` tệp vừa kiểm chính
là tệp sẽ xóa. Chủ chỉ xóa khi mã là của mình. Bên khác chỉ xóa khi khóa quá 15 s, kể cả khóa rỗng. Chủ kiểm mã ngay trước khi thay
tệp cấu hình; mất khóa thì không ghi. `.lock.gd` còn sót vì tiến trình chết đúng lúc ấy thì báo lỗi nêu tên tệp cần xóa, không tự
xóa. Bản cũ của skill chưa biết `.lock.gd`; chỉ đủ an toàn khi mọi bên trên máy đã cập nhật.

### 3.6 Bản Rust dựng sẵn

| mã | quyết định | ai |
|---|---|---|
| F1 | Bản dựng sẵn nằm thẳng trong kho | chủ kho |
| F2 | Ba tệp ở `bin/`: router và hostd cho Windows x64, router cho Linux x64. `bin/SHA256SUMS` ghi băm từng tệp, băm nguồn `rust/`, phiên bản công cụ và mã bản dựng 12 ký tự. Băm nguồn dùng một thuật toán, là thuật toán đang có trong `build-rust.sh` | đề xuất |
| F3 | `scripts/build-release.sh` dựng cả ba bằng một ảnh container Linux ghim theo digest đã có sẵn Rust 1.83.0; gói mingw và đích Windows ghim phiên bản, kiểm băm khi tải. Đường dẫn cố định, `--locked`, `DKMT_BUILD_ID` lấy từ băm nguồn, không ghi giờ vào tệp | đề xuất |
| F4 | Workflow `.github/workflows/dkmt-bin.yml` chạy khi bất kỳ đường dẫn nào trong `write_set` đổi (mọi tệp của hai thư mục skill và chính workflow): dựng lại, đòi ba tệp và `SHA256SUMS` giống từng byte với `bin/`, rồi chạy `cargo test` và `test_dkmt.py` trên Linux và Windows. Quyền `contents: read`, không dùng secret; mọi action ghim bằng SHA đủ 40 ký tự | đề xuất |
| F5 | Một lệnh vào: `scripts/dkmt` (Linux), `scripts/dkmt.cmd` (Windows). Lần đầu chép mọi tệp của nền ấy sang `~/.dkmt/bin/<mã bản dựng>/`: chép ra một thư mục tạm riêng, kiểm băm từng tệp ở đó (`sha256sum`, `certutil`), đặt quyền chạy, rồi đổi tên cả thư mục; bên khác đã đặt xong thì dùng luôn. Các lần sau chạy thẳng, không băm lại. Lệnh vào đặt `DKMT_SKILL_DIR` nếu chưa có, để bản chép tìm đúng thư mục skill; `devtunnel-host.ps1` gọi hostd qua `dkmt.cmd host`. `dkmt host …` chạy hostd; trên Linux nó báo chưa có bản dựng sẵn. Tài liệu chỉ dùng `--args-file` cho tham số JSON trên Windows, vì `cmd` sửa dấu `%` và dấu nháy | đề xuất |
| F6 | Không bao giờ biên dịch khi đang phục vụ lệnh. Máy không phải x64, `SHA256SUMS` thiếu hay hỏng, băm lệch, hoặc bản chép không chạy nổi `--version` lúc cài thì dùng `dc-router.py` và báo một dòng ra stderr. Đã giao lệnh cho bản Rust thì không bao giờ chạy lại lệnh ấy bằng Python, dù mã thoát là gì. Nguồn `rust/` bị sửa tại chỗ không đổi bản đang chạy; muốn dùng bản tự dựng bằng `build-rust.*` thì đặt `DKMT_FROM_SOURCE=1` | đề xuất |
| F7 | Hai `SKILL.md` và hai tài liệu chỉ nêu lệnh vào ở F5. `dc-router.py` chỉ xuất hiện ở một mục "dự phòng" của mỗi tệp | đề xuất |

Lớp an toàn không thêm lượt gọi mạng nào. Khóa giữa các phiên tra-luat đã có lease; packet không làm thêm hàng đợi hay khóa
đọc giữa các phiên (chủ kho).

## 4. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/.gitattributes` (mới)
2. `.agents/skills/dieu-khien-may-tinh/.gitignore`
3. `.agents/skills/dieu-khien-may-tinh/SKILL.md`
4. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS` (mới)
5. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router` (mới)
6. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe` (mới)
7. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe` (mới)
8. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`
9. `.agents/skills/dieu-khien-may-tinh/references/setup.md`
10. `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs`
11. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs`
12. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/fileguard.rs` (mới)
13. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
14. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs`
15. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
16. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/mcp_stdio.rs`
17. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-router/src/router.rs`
18. `.agents/skills/dieu-khien-may-tinh/scripts/build-release.sh` (mới)
19. `.agents/skills/dieu-khien-may-tinh/scripts/build-rust.ps1`
20. `.agents/skills/dieu-khien-may-tinh/scripts/build-rust.sh`
21. `.agents/skills/dieu-khien-may-tinh/scripts/dc-mcp-server.mjs`
22. `.agents/skills/dieu-khien-may-tinh/scripts/dc-router.py`
23. `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1` (chỉ chỗ tìm và gọi hostd)
24. `.agents/skills/dieu-khien-may-tinh/scripts/dkmt`
25. `.agents/skills/dieu-khien-may-tinh/scripts/dkmt.cmd` (mới)
26. `.agents/skills/dieu-khien-may-tinh/scripts/test_dkmt.py`
27. `.github/workflows/dkmt-bin.yml` (mới)
28. `.claude/skills/dieu-khien-may-tinh/SKILL.md`

Đặc tả, lease và bằng chứng ở nhánh `ops/` riêng, không nằm trong PR mã.

## 5. `nang_tran`

Khối dưới là **đề nghị**, chưa có hiệu lực cho tới khi chủ kho duyệt.

```yaml
nang_tran:
  ai_nang: CHUA_CO   # chờ chủ kho ducthangho duyệt
  can_cu: >
    Chủ kho yêu cầu làm chung một packet, không tách. 28 tệp gồm 3 tệp chạy (khoảng 4,8 MB, numstat không đếm dòng). Số dòng
    là ước tính của phiên, chưa có mã; khoảng 900 dòng là test.
  tran_cu: 6 tệp / 450 dòng thêm
  tran_moi: 28 tệp / 2700 dòng thêm
```

Vượt trần mới thì dừng và hỏi lại (E2), không tự nâng. Thứ tự làm: 3.1 và 3.5, rồi 3.2 và 3.3, rồi 3.4, cuối cùng 3.6 vì bản dựng
sẵn phải dựng từ mã đã xong.

## 6. `ngoai_pham_vi`

- Google Drive: không viết khóa hay mã (chủ kho). `SKILL.md` chỉ có một dòng: ưu tiên tạo tệp mới, mỗi tệp chỉ một máy ghi.
- Hai máy khác nhau cùng ghi một nơi chung; khóa chỉ có tác dụng trong một máy.
- Ghi không qua `write_file`, `edit_block`, `write_pdf`, `move_file` của hostd: `git`, `start_process`, trình soạn thảo, RDC.
- Host Node dự phòng `scripts/mcp-devtunnel-server.mjs`: không có khóa và bản cũ; tài liệu phải nói rõ.
- Liên kết cứng và symlink vẫn được giữ (B1b, B8), nhưng ghi thẳng thì không nguyên tử; bản cũ là đường lấy lại.
- Tách một DC cho mỗi phiên. Bản dựng sẵn cho ARM và cho hostd Linux.
- Cài lại hostd trên ASUS, Desktop sau merge: hỏi chủ kho riêng (E4).

## 7. `muc_tieu`

1. Phiên này không ngắt lệnh của phiên khác vì khởi động hay dọn DC (tệp 11).
2. Không ghi đè mất bản của phiên khác mà không ai biết hoặc không lấy lại được (tệp 10, 12, 13, 14).
3. Lần từ chối không bị vượt qua bằng RDC, và phiên thấy được băm để gửi kèm (tệp 12, 16, 17, 21, 22).
4. Khóa không treo: mọi lệnh ghi hoặc xong, hoặc có câu trả lời, và tệp khác vẫn ghi được (tệp 12, 13).
5. Dừng hay cài lại hostd không ngắt lệnh của phiên khác khi chưa được phép rõ ràng (tệp 13, 14, 15).
6. Khóa `.lock` không bị xóa nhầm (tệp 10, 21, 22).
7. Lệnh đầu tiên sau khi có skill chạy bằng Rust, không chờ biên dịch, trên Windows và Linux x64 (tệp 1, 2, 4–7, 18–20, 23–25, 27).
8. Tài liệu chỉ một lệnh vào và nêu quy tắc dùng chung máy (tệp 3, 8, 9, 28).

Tệp 26 là test của các mục tiêu 2–7.

## 8. `nghiem_thu`

N1–N12 và N15 là unit test Rust hoặc ca trong `test_dkmt.py`; DC giả viết bằng `node`. Thiếu `node` thì ca **đỏ**, không bỏ qua.

| # | mục tiêu | tiêu chí | đỏ khi |
|---|---|---|---|
| N1 | 1 | phiên B có lệnh đang chạy, phiên A vào thẳng hàm ở A1: B nhận kết quả đúng, đời không đổi | bỏ lần kiểm lại |
| N2 | 1 | dọn đời cũ khi đời mới đang chạy lệnh: đời mới sống, chỉ yêu cầu của đời cũ nhận lỗi. Đóng hostd đúng lúc DC đang khởi động: không còn DC nào sống | bỏ so đời ở A3; bỏ lọc ở A4; bỏ kiểm `shutting_down` lần hai |
| N3 | 1 | DC tự thoát, 8 luồng cùng gọi: cả 8 đúng, đời tăng đúng 1. DC thoát mà tiến trình cháu còn giữ stdout: lệnh đang chờ nhận lỗi trong 5 s sau lần hỏi `/health`. Panic khi khởi động: lệnh kế tiếp có câu trả lời trong 5 s | bỏ đoạn chờ; bỏ dọn ở `status_snapshot`; bỏ `Drop` ở A2 |
| N4 | 2 | các ca của B3, B4, B8b trên `write_file` (có và không có `mode`), `write_pdf` (có và không có `outputPath`), `move_file`, và B5 trên `edit_block`, `append` có kèm băm: nội dung tệp, bản cũ và cảnh báo đúng từng ca. Bên ngoài hostd tạo hay sửa tệp đích trong lúc DC ghi tệp tạm: từ chối, tệp ấy còn nguyên, tệp tạm hết. Nguồn trùng đích không tự chờ mình | bỏ so băm; bỏ lưu bản cũ; bỏ dừng khi lưu lỗi; lấy `path` thay `outputPath`; bỏ lần xem lại ở B7 |
| N5 | 2 | hai phiên cùng đọc rồi cùng ghi kèm băm: đúng một phiên ghi được. Lặp lại qua hai tên của cùng một tệp (liên kết cứng), và khi hai phiên cùng tạo một tệp chưa có: phiên sau lưu bản của phiên trước | bỏ khóa quanh so băm và ghi; bỏ khóa mã tệp; bỏ khóa tên |
| N6 | 2 | dọn bản cũ theo C2, C3 với đồng hồ giả; hai lần lưu cùng lúc ra hai tệp; vượt 200 MB hay ổ thiếu chỗ (số giả) thì theo B4; quyền theo C1 đo trên chính tệp bản cũ. `~/.dkmt/dkmt-devtunnels.json` và tên dài hơn 40 ký tự có đuôi `.pem` nằm trong `secret`. Ghi đè giữ quyền tệp, symlink và liên kết cứng | bỏ một giới hạn; bỏ phần ngẫu nhiên; bỏ cờ thừa hưởng; xét tên sau khi cắt; đổi tên lên tệp có liên kết cứng |
| N7 | 3 | mỗi mã `DKMT_REFUSED`: RDC giả nhận 0 lệnh; mã thoát 1 ở chế độ văn bản, 0 kèm `ok: false` với `--json`, `isError: true` ở hai bản MCP. Băm có trong `--json`, ở stderr và ở khối riêng của MCP, không có trong stdout văn bản; tệp trên 10 MB chỉ có băm khi xin. DC giả không nhận hai tham số mới. Lệnh đi RDC (cả gọi thẳng lẫn mã `20`) không còn hai tham số ấy và có câu "không có khóa" | trả từ chối bằng lỗi JSON-RPC `executed: false`; in băm ra stdout; bỏ gỡ tham số ở một nơi |
| N8 | 4 | lệnh ghi tệp tạm treo rồi tỉnh lại: bản mới không bị đè, tệp tạm bị xóa. Ghi thẳng treo: chỉ tệp ấy bị khóa, tệp khác ghi được, tự gỡ theo B9. Có 4 lệnh treo (thử cả bằng tệp tạm) thì chặn theo B10. `list_sessions` lỗi thì không khởi động lại DC | nhả khóa khi ghi thẳng quá hạn; không đếm lệnh tệp tạm; coi lỗi là rỗng |
| N9 | 5 | `stop` và `start` thay hostd khi có lệnh 3 s đang chạy: lệnh xong rồi mới dừng. Lệnh quá hạn chờ, còn cửa sổ lệnh, hostd cũ không có `/shutdown`, hoặc `/health` quá hạn: không dừng gì, nhận lệnh lại bình thường. Đổi sang `direct` mà xả không xong thì tunnel còn sống. Gọi `/shutdown` hai lần: lần sau báo "đang xả". Lệnh đọc kết quả đến đúng lúc hostd hỏi `list_sessions`: bị từ chối `DRAINING`, không bị ngắt giữa chừng. Sai hay thiếu secret: 401 hoặc 403. Thoát rồi thì DC cũng hết. `--force` thì dừng | bỏ bước xả; bỏ chặn nhóm D2 khi hỏi; bỏ mở lại cổng; giết khi `/health` quá hạn; bỏ đóng DC |
| N10 | 6 | bên cướp thấy khóa quá 15 s rồi dừng trước khi lấy `.lock.gd`, chủ cũ nhả và bên thứ ba lấy khóa: bên cướp chạy tiếp thì khóa mới còn nguyên, ở cả ba nơi. Khóa rỗng quá 15 s được lấy lại. Chủ mất khóa thì không ghi cấu hình. `.lock.gd` còn sót thì báo lỗi nêu tên tệp, không tự xóa | bỏ `.lock.gd` ở một nơi; không xem lại tuổi khi đã giữ `.lock.gd`; bỏ kiểm mã |
| N11 | 7 | thư mục người dùng trống (cả `HOME` và `USERPROFILE`), `PATH` không có `cargo`: lệnh đầu qua `dkmt` và `dkmt.cmd` chạy bản Rust, không có tiến trình biên dịch, đọc được `references/devices.json`. Hai lệnh đầu chạy cùng lúc đều đúng. Băm lệch hay `SHA256SUMS` hỏng thì dùng Python và báo stderr. Bản Rust nhận lệnh rồi thoát mã khác 0: Python không chạy | gọi biên dịch; bỏ kiểm băm; bỏ `DKMT_SKILL_DIR`; lùi sang Python theo mã thoát |
| N12 | 7 | workflow ở F4 xanh trên đúng head. Bước so chạy tại chỗ: sửa một byte của `bin/`, một dòng `SHA256SUMS` hoặc một dòng của `rust/` mà không dựng lại thì đỏ. `paths` phủ đủ `write_set` | bỏ bước so byte; bỏ một mục `paths` |
| N13 | 1–7 | `cargo test --locked` hai gói rc 0; `test_dkmt.py` `N/N`, không `SKIP` | một ca đỏ |
| N14 | 2, 7 | đo tay: ghi tệp 1 MB qua hostd kèm băm chậm hơn baseline không quá 20 ms (trung vị 30 lần, cùng máy); lệnh đầu của `dkmt --version` với thư mục người dùng trống dưới 1 s, các lần sau dưới 150 ms | vượt số ấy |
| N15 | 8 | ca trong `test_dkmt.py`, nối dòng trong từng đoạn, không nối qua dòng trống hay sang mục khác: bốn tài liệu 3, 8, 9, 28 đều có `scripts/dkmt` và `dkmt.cmd`; `dc-router.py` chỉ nằm trong mục "dự phòng"; không còn câu nói tự biên dịch; `SKILL.md` có đủ năm quy tắc dưới đây | thêm lại một câu cũ; xóa một quy tắc |
| N16 | 1–7 | Windows theo `ADR-0060` M3, chạy trên máy, cộng thêm chứ không thay CI: trọn hai bộ `cargo test --locked` và `test_dkmt.py` có `node`. Baseline và ứng viên cùng máy, cùng một lệnh, có danh sách ID kèm kết quả; ứng viên không ca đỏ, không ca bị bỏ | thiếu một điều kiện ấy |

Mỗi mục "đỏ khi" của N1–N12 và N15 là một đột biến phải chạy thật; nó làm đúng ca của nó đỏ bằng `assert`, không phải lỗi biên dịch. Ca có
nhiều luồng chạy lặp 20 lần không đỏ.

Năm quy tắc của N15: mỗi phiên dùng thư mục hoặc worktree riêng; tệp dùng chung thì đọc lại và gửi kèm băm, hoặc dùng
`edit_block`; chỉ đọc, gửi lệnh vào hay dừng PID do mình mở; không gọi `set_config_value` khi phiên khác đang dùng máy; gặp mã `4`
thì kiểm trạng thái, không chạy lặp.

## 9. `luat_dung`

- Điểm dừng của `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` Q2–Q4.
- E2: chủ kho duyệt khối `nang_tran` ở mục 5. Mang theo: trần cũ 6 tệp, 450 dòng; trần xin 28 tệp, 2700 dòng; lý do ở `can_cu`.
  Lúc viết mã mà vượt trần đã duyệt thì hỏi lại kèm số đã dùng.
- E4: chủ kho duyệt băm đặc tả này; sau đó duyệt merge, neo đúng SHA; sau đó duyệt từng lần cài lại hostd trên từng máy, kèm
  lệnh chính xác, danh sách lệnh và cửa sổ đang chạy trên máy ấy, và cách quay lại bản cũ.

## 10. `pham_vi_e`

E5: không chạm; diff không sửa danh sách thẩm quyền, cổng lease hay cổng merge. E4: khai là **chạm** theo hướng chặt, vì packet đổi
chương trình chạy lệnh trên máy khác và đưa tệp chạy vào kho. Phiên không tự đóng băng và không tự merge.

## 11. `hinh_dang_ke_thua`

`khong_ap_dung`: không phải packet khắc phục finding của packet trước. Review r1 và r2 của chính đặc tả này không approve; các
lớp của chúng ghi ở biên bản review, và r2, r3 vá theo từng lớp.

## 12. `chua_do_duoc`

- Lệnh ghi treo thật trên Windows; ổ mạng của máy khác; chép từ ổ D sang ổ C.
- Google Drive đồng bộ kiểu mirror nằm trên ổ NTFS thường, hostd không nhận ra: tệp tạm có thể bị tải lên trong chốc lát.
- Phần mềm diệt virus có chặn tệp `.exe` không ký hay không, ngoài một lần chạy được trên Desktop.
- Container ở F3 chưa dựng; phiên cloud này chưa thử chạy container. Bản dựng ở đó có giống bản dựng thử trên máy cloud hay không; N12 đòi giống giữa hai lượt của cùng container.
- hostd bị giết đột ngột trên Linux khi DC có lệnh treo: DC có thể còn sống; D5 chỉ lo trường hợp thoát bình thường.
- Chương trình tách khỏi cửa sổ lệnh không hiện trong `list_sessions`; chúng vẫn chạy khi hostd thoát, chỉ mất đường xem kết quả.
- Tần suất va chạm khi dùng thật. N1–N16: chưa có mã.

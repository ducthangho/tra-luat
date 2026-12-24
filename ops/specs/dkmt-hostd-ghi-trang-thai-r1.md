tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai r1 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

- `packet_id`: `dkmt-hostd-ghi-trang-thai`
- `packet_issue`: 1871
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 02:58Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`.

## 1. nguon_cap_viec

Issue #1871, tách từ #1867 theo câu trả lời của chủ kho ngày 24-12-2026 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`: "Q1-Q2 theo khuyến nghị". Căn cứ: finding S01 của review đặc tả #1867 lượt 1. Đặc tả không phải lease.

### Hiện trạng (đọc mã master `bbe8290`, 02:54Z 24-12-2026)

| Nơi ghi | Bản được ghi | Hỏng thế nào |
|---|---|---|
| `supervise_tunnel`, `rotate_token` | bản trong bộ nhớ, nạp một lần khi tiến trình nền khởi động | ghi token cũ đè token mới do `refresh-token` vừa lưu |
| `cmd_start` sau khi cầu nối sẵn sàng | bản đọc trước vòng chờ địa chỉ tunnel | xoá `tunnelPid` mà tiến trình nền ghi trong lúc chờ |
| `cmd_refresh_token` | bản đọc trước lời gọi mạng lấy token | như trên |
| `cmd_start`, `ensure_tunnel`, `cmd_stop`, `run_supervise_daemon` | bản đọc đầu lệnh | đè thay đổi xen giữa |
| `read_host_state` | tệp hỏng hoặc không đọc được trả về như tệp chưa có | `start` sinh `localSecret` mới và tunnel mới, máy đã ghép đôi mất kết nối |

Người ghi khác duy nhất trong skill là `scripts/devtunnel-host.ps1`, khi không có `dkmt-hostd.exe` hoặc khi đặt `DKMT_FORCE_PS_HOST=1`. Các tệp Rust khác và `dkmt-cloud-creds.py` chỉ đọc.

## 2. Hợp đồng hành vi

### 2.1. Một đường ghi

- Mọi thay đổi tệp trạng thái trong Rust đi qua một hàm `update_host_state`: giữ `FileLock` của `osutil.rs` → đọc lại từ đĩa → sửa đúng các trường của mình → ghi nguyên tử → nhả khoá → trả về bản vừa ghi.
- Trong lúc giữ khoá không gọi mạng, không gọi `devtunnel`, không chờ tiến trình nào, trừ hai lệnh đặt quyền tệp `whoami` và `icacls` đã có. Mỗi lệnh ấy có hạn 5 giây, để tổng thời gian giữ khoá dưới ngưỡng 15 giây mà `FileLock` coi là khoá bỏ quên. Đo trên DESKTOP 02:56Z 24-12-2026: 29 ms và 26 ms, một lần mỗi lệnh.
- Chờ khoá tối đa 10 giây. Quá hạn thì trả lỗi và không ghi.
- Phần sửa trả lỗi thì không ghi gì và khoá được nhả.

### 2.2. Ba kết quả đọc

Đường ghi phân biệt: **chưa có tệp**, **đọc được**, **có tệp nhưng rỗng, hỏng hoặc không đọc được**. Trường hợp thứ ba là lỗi: không ghi, không sinh `localSecret` hay tunnel mới, thông báo nêu đường dẫn tệp. `start` kiểm điều này trước mọi việc khác. `stop`, `refresh-token` và tiến trình nền cũng báo lỗi thay vì coi là chưa có. Chỉ `start`, và `supervise` ở chế độ `direct` như hiện nay, được tạo tệp mới. Đường chỉ đọc của `status` và `export-client-entry` giữ nguyên.

### 2.3. Mỗi nơi chỉ sửa trường của mình

| Nơi ghi | Trường được sửa | Điều kiện |
|---|---|---|
| `start` và khởi động tiến trình nền, bước chuẩn bị | `pc`, `alias`, `port`, `transportMode`, `allowedHosts`, `tunnelId` do người dùng truyền, `url` khi đổi chế độ hoặc có `--public-url`; `localSecret` | `localSecret` chỉ điền khi trên đĩa còn trống |
| `start`, tạo tunnel mới | `tunnelId` | chỉ điền khi trên đĩa còn trống. Nơi khác đã điền thì dùng giá trị trên đĩa và báo ra stderr rằng có một tunnel thừa vừa tạo |
| `start`, sau khi tắt cầu nối hoặc tunnel cũ | `mcpPid`, `tunnelPid` về 0 | chỉ khi giá trị trên đĩa vẫn bằng PID vừa xử lý |
| tiến trình nền lúc khởi động | `mcpPid` | không |
| luồng tunnel | `tunnelPid`; `url` | `url` chỉ điền khi trên đĩa còn trống và `tunnelId` trên đĩa vẫn là tunnel đang chạy |
| `start`, chờ địa chỉ | `url` | như dòng trên |
| `rotate_token`, `refresh-token`, `start` khi xin token | `connectToken` | `tunnelId` trên đĩa vẫn là tunnel đã xin token, và token mới hết hạn muộn hơn token trên đĩa |
| `stop` | `mcpPid`, `tunnelPid` về 0 | chỉ khi giá trị trên đĩa vẫn bằng PID vừa xử lý |

- Tiến trình nền không giữ bản trạng thái nào trong bộ nhớ làm nguồn để ghi. Luồng tunnel đọc `tunnelPid` và luồng token đọc `connectToken` từ đĩa ở mỗi vòng.
- Luồng tunnel đọc lỗi thì chờ rồi thử lại, không mở tunnel mới.
- Luồng tunnel ghi `tunnelPid` lỗi thì báo ra stderr và thử lại mỗi giây khi tunnel còn chạy. Hiện nay lỗi này bị bỏ qua.
- Bước đồng bộ token sang cấu hình máy khách dùng bản do `update_host_state` trả về.
- Trường lạ trong tệp vẫn bị bỏ khi ghi, như hiện nay. Đây là chủ ý: giữ lại trường không hiểu trong khi đổi PID sẽ tạo dữ liệu nửa cũ nửa mới.

Tên trường, kiểu trường và đầu ra các lệnh không đổi. Thông báo lỗi không chứa token, `localSecret` hay địa chỉ tunnel.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Ước lượng dòng thêm: mã 90–120, test 120–150, tài liệu khoảng 10; tổng 220–280, trong trần `ADR-0053`. Đo `git diff --numstat` trước review mã.

**Thứ tự:** PR #1863 đang mở và sửa cả hai tệp trên (head `0536f52`, đo 02:54Z 24-12-2026). Chỉ cấp lease khi PR ấy đã merge hoặc đóng, base lấy từ master sau đó. #1867 làm sau packet này.

## 4. ngoai_pham_vi

- Nhận diện tiến trình trước khi tắt, thứ tự tắt, dùng lại cầu nối: #1867.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Giới hạn đã biết: không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`. Tài liệu ghi rõ.
- Hai lệnh `start` chạy cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Packet này chỉ bảo đảm tệp trạng thái không bị ghi đè mất dữ liệu.
- Tự xoá tunnel thừa trên máy chủ Microsoft.
- Sửa `FileLock`. Khe khi hai tiến trình cùng thu hồi một khoá bỏ quên có sẵn, và chỉ xảy ra sau khi một tiến trình chết trong lúc giữ khoá.
- Cài bản mới lên ASUS và DESKTOP: E4, làm sau, từng máy một.

## 5. muc_tieu

1. Hai nơi ghi xen nhau không làm mất trường của nhau (tệp 1).
2. Token mới không bao giờ bị thay bằng token cũ (tệp 1).
3. Tệp hỏng không làm mất `localSecret` hay `tunnelId` (tệp 1).
4. Tài liệu nói đúng hành vi khi tệp hỏng và giới hạn của bản PowerShell (tệp 2).

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor, dùng thư mục tạm riêng, truyền đường dẫn bằng tham số và không đổi biến môi trường. Token thử là JWT giả dựng trong ca. Để thử không cần mạng, tách phần thân mỗi vòng của luồng tunnel và luồng token thành hàm một bước; vòng lặp thật gọi chính các hàm ấy, và việc sinh tiến trình, xin token được truyền vào dưới dạng hàm.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, đã báo hiệu và đợi 300 ms; luồng B gọi cập nhật trường khác. B chỉ hoàn tất sau A, và tệp cuối có cả hai thay đổi | Bỏ khoá |
| G2 · 1,2 | Tiến trình nền khởi động với token T1; bên ngoài lưu T2 hạn dài hơn; chạy một bước luồng tunnel sinh tiến trình mới ⇒ tệp có `tunnelPid` mới **và** T2 | Ghi từ bản giữ trong bộ nhớ |
| G3 · 2 | Bước token: trong lúc hàm xin token giả đang chạy, bên ngoài lưu T3 hạn dài hơn ⇒ tệp giữ T3. Trường hợp token mới dài hạn hơn ⇒ tệp có token mới. Trường hợp `tunnelId` đã đổi ⇒ không ghi token | Bỏ phép so hạn; bỏ phép so `tunnelId` |
| G4 · 1 | Bước chờ địa chỉ của `start`: hàm lấy địa chỉ giả ghi `tunnelPid` vào tệp rồi mới trả về ⇒ tệp có cả `url` và `tunnelPid` | Ghi lại bản đọc trước vòng chờ |
| G5 · 1 | Đặt PID về 0 có điều kiện: đĩa vẫn là PID đã xử lý ⇒ về 0; đĩa đã có PID mới ⇒ giữ PID mới. Thử cả hai vai | Đặt 0 vô điều kiện |
| G6 · 3 | Tệp rỗng, tệp JSON cụt, đường dẫn là thư mục: cập nhật trả lỗi có nêu đường dẫn, byte trên đĩa không đổi. `start`, `stop`, `refresh-token` cũng trả lỗi, không chạy tới `devtunnel` | Coi đọc lỗi như chưa có tệp |
| G7 · 3 | Đĩa đã có `localSecret` và `tunnelId`; phần sửa mang giá trị sinh mới ⇒ giữ giá trị trên đĩa | Gán không kiểm trống |
| G8 · 1 | Khoá đang bị giữ quá hạn chờ (hạn chờ là tham số) ⇒ lỗi, byte không đổi. Phần sửa trả lỗi ⇒ byte không đổi và lần cập nhật kế tiếp lấy được khoá ngay | Hết hạn vẫn ghi; ghi khi phần sửa lỗi |
| G9 · 1 | Bước tunnel ghi lỗi ở lần đầu (khoá bị giữ), sau đó khoá được nhả ⇒ `tunnelPid` có trong tệp khi tunnel vẫn chạy | Bỏ thử lại |
| G10 · 1 | Phép quét tĩnh trên supervisor, trừ `mod tests`: `rg -c 'save_host_state\('` ra đúng 2, là định nghĩa và một lời gọi trong `update_host_state`. Nền: 9, đo 02:59Z 24-12-2026 | Thêm một lời gọi ghi thẳng |
| G11 · 4 | `references/devtunnel.md` nêu: thông báo khi tệp trạng thái hỏng và cách xử lý (khôi phục từ bản lưu, hoặc xoá rồi ghép đôi lại); không chạy song song với `DKMT_FORCE_PS_HOST=1`. Reviewer đọc từng câu đối chiếu mã | Xoá một trong hai câu |
| G12 · 1–3 | 17 ca cũ và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

G1–G9 chạy trên cả hai nền. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. G10: năm vế L6 của `soan-spec` — (a) vế dương là con số 2, không phải 0; (b) mẫu nằm trọn một dòng vì `rustfmt` không ngắt trước dấu ngoặc; (c) một tệp; (d) và (e) không áp dụng vì mẫu là tên hàm.

**Cách chạy trên Windows, đã thử được:** dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Bộ ca của `bbe8290` đạt 17/17 trên DESKTOP (02:56Z 24-12-2026, SHA-256 `756e0da3…`). Bản cài thật vẫn dựng bằng `build-rust.ps1`.

## 7. nang_tran

RỖNG: dự kiến nằm trong trần.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt trần kích thước của `ADR-0053`; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.

## 9. pham_vi_e

Chạm E4: kết quả của packet sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: không phải packet khắc phục và không tách do chạm trần `ADR-0069`. Lớp cần soi: `dong-bo-tep-trang-thai-va-thu-tu-tat`, đã xuất hiện một lần ở review đặc tả #1867 lượt 1.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Thời gian `whoami` và `icacls` trên ASUS chưa đo; máy này hay chậm. Quá 5 giây thì cập nhật trả lỗi và nơi gọi thử lại hoặc báo.
- Không cổng nào của kho chạy test Rust. Đếm dòng khớp `cargo|dkmt` không phân biệt hoa thường trên master `bbe8290` lúc 02:54Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

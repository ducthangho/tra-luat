tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai r2 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

- `packet_id`: `dkmt-hostd-ghi-trang-thai`
- `packet_issue`: 1871
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 02:58Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối.

## 0. Thay đổi so với r1

| Finding lượt 1 | Cách xử lý ở r2 |
|---|---|
| F01 | §2.4: xoá `url` và token khi đổi tunnel, xoá `url` khi đổi cổng; điều kiện cho `tunnelPid`; kiểm cổng trước khi ghi `mcpPid`; ghi `tunnelPid` ngay sau khi mở; luật lỗi cho cả hai luồng |
| F02 | §2.3: luật ghi token mới, đúng cả khi ép xoay và khi không đọc được hạn; chỉ đồng bộ và đẩy khi token đã được ghi |
| F03 | §2.1, §2.2: không còn tệp 0 byte; thư mục cha; đọc có thử lại; thông báo lỗi JSON cố định |
| F04 | §2.1: `whoami` ra ngoài khoá, `icacls` chỉ khi tạo tệp và có hạn; chờ khoá lâu hơn ngưỡng khoá bỏ quên |
| F05 | §6: danh sách việc ra ngoài được truyền vào; ca và đột biến không thể chạm dịch vụ thật |
| F06 | §6 viết lại: thêm G11–G15, siết G1, G2, G3, G4, G8, G9, G10 |
| F07 | §1, §3, §11 và tiêu chí tài liệu |

## 1. nguon_cap_viec

Issue #1871, tách từ #1867 theo câu trả lời của chủ kho ngày 24-12-2026 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`: "Q1-Q2 theo khuyến nghị". Căn cứ: finding S01 trong `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`. Đặc tả không phải lease.

### Hiện trạng (đọc mã master `bbe8290`, 03:19Z 24-12-2026)

| Nơi | Bản được ghi | Hỏng thế nào |
|---|---|---|
| `supervise_tunnel`, `rotate_token` | bản trong bộ nhớ, nạp một lần khi khởi động | ghi token cũ đè token mới do `refresh-token` vừa lưu; lỗi ghi bị bỏ qua |
| `cmd_start` sau khi cầu nối sẵn sàng | bản đọc trước vòng chờ địa chỉ tunnel | xoá `tunnelPid` mà tiến trình nền ghi trong lúc chờ |
| `cmd_start` khi dùng lại cầu nối và đã có `url` | không ghi gì | token vừa xin và thay đổi từ dòng lệnh bị rơi mất |
| `cmd_refresh_token` | bản đọc trước lời gọi mạng lấy token | như dòng thứ hai |
| `cmd_start`, `ensure_tunnel`, `cmd_stop`, `run_supervise_daemon` | bản đọc đầu lệnh | đè thay đổi xen giữa |
| `save_host_state` | tạo tệp 0 byte rồi mới ghi | người đọc khác thấy tệp rỗng; tiến trình chết giữa chừng để lại tệp rỗng |
| `read_host_state` | tệp hỏng hoặc không đọc được trả về như chưa có tệp | `start` sinh `localSecret` và tunnel mới, máy đã ghép đôi mất kết nối |

Người ghi khác duy nhất trong skill là `scripts/devtunnel-host.ps1`, khi không có `dkmt-hostd.exe` hoặc khi đặt `DKMT_FORCE_PS_HOST=1`. Các tệp Rust khác và `dkmt-cloud-creds.py` chỉ đọc.

## 2. Hợp đồng hành vi

### 2.1. Một đường ghi

Mọi thay đổi tệp trạng thái trong Rust đi qua `update_host_state`: giữ `FileLock` của `osutil.rs` → đọc lại từ đĩa → sửa đúng các trường của mình → ghi nguyên tử → nhả khoá → trả về bản vừa ghi.

- Phần sửa trả lỗi thì không ghi gì, và khoá được nhả. Phần sửa không gọi mạng, không chạy chương trình, không chờ.
- **Tạo tệp mới**: chỉ nơi được phép tạo mới tạo thư mục cha, và tạo trước khi lấy khoá. Nội dung ghi vào tệp tạm cùng thư mục, đặt quyền trên tệp tạm, rồi đổi tên. Đường dẫn thật không bao giờ có tệp 0 byte. Nơi không được phép tạo thì trả kết quả "chưa có tệp" mà không để lại thư mục hay tệp khoá nào.
- **Tệp đã có**: `atomic_write_private` giữ nguyên quyền, nên trong khoá không chạy `icacls`. `start` đặt lại quyền cho tệp đã có một lần mỗi lệnh, ngoài khoá, để vẫn chữa được tệp có quyền sai như hiện nay.
- `whoami` chạy trước khi lấy khoá và nhớ kết quả trong tiến trình. Cả `whoami` và `icacls` **chuyển sang** `run_with_timeout` với hạn 5 giây; hiện nay chúng không có hạn. Khi giữ khoá, việc chậm nhất là một lần `icacls` lúc tạo tệp, dưới ngưỡng 15 giây mà `FileLock` coi là khoá bỏ quên. Đo trên DESKTOP 02:56Z 24-12-2026: `whoami` 29 ms, `icacls` 26 ms, một lần mỗi lệnh.
- Chờ khoá tối đa 20 giây, dài hơn ngưỡng 15 giây, để một lệnh chạy ngay sau khi tiến trình giữ khoá chết vẫn tự qua được. Quá hạn thì trả lỗi và không ghi.

### 2.2. Ba kết quả đọc

Một hàm đọc cho mọi lệnh có thể ghi, phân biệt:

- **chưa có tệp**: hệ thống báo không tồn tại, và chính đường dẫn đó cũng không phải liên kết trỏ hỏng;
- **đọc được**;
- **lỗi**: tệp rỗng, JSON hỏng, sai kiểu, hoặc không đọc được. Trên Windows, lỗi do tệp đang được thay thì thử lại như `replace_file` (15 lần, cách 30 ms) trước khi kết luận.

Gặp lỗi thì không ghi, không sinh `localSecret` hay tunnel mới. `start` kiểm trước mọi việc khác. Chỉ `start`, và `supervise` ở chế độ `direct` như hiện nay, được tạo tệp mới. `status` và `export-client-entry` giữ `read_host_state` cũ vì chỉ đọc.

Thông báo lỗi nêu đường dẫn tệp và với JSON hỏng thì thêm dòng, cột. **Không** chép thông báo của `serde_json`, vì nó có thể trích nguyên giá trị gây lỗi, kể cả token. Không thông báo nào chứa token, `localSecret` hay địa chỉ tunnel.

### 2.3. Luật ghi token

Áp cho mọi nơi xin token: `start`, `refresh-token` (có hoặc không ép), `rotate_token`. Khi ghi, đọc lại đĩa và chỉ ghi khi:

1. chế độ trên đĩa không phải `direct`, và `tunnelId` trên đĩa là tunnel đã xin token; **và**
2. token trên đĩa vẫn đúng bằng token đã thấy trước khi xin, hoặc token mới có hạn muộn hơn hẳn token trên đĩa.

Vế đầu của điều kiện 2 làm cho lệnh ép xoay luôn thay được token cũ, kể cả khi không đọc được hạn. Vế sau xử lý trường hợp có nơi khác vừa lưu token.

- Không ghi thì không báo `Refreshed: true` và không đẩy gói lên đám mây.
- Ghi lỗi thì là lỗi của lệnh; với `rotate_token` thì báo ra stderr và thử lại ở vòng sau. Không đồng bộ, không đẩy token chưa lưu.
- Đồng bộ sang cấu hình máy khách dùng bản do `update_host_state` trả về, và bỏ qua khi token rỗng.
- `start` ghi token vừa xin kể cả khi dùng lại cầu nối.

### 2.4. Mỗi nơi chỉ sửa trường của mình

| Nơi ghi | Trường được sửa | Điều kiện |
|---|---|---|
| `start` và `supervise`, bước chuẩn bị | các trường mà `prepare_state` đang sửa, cộng `port`, theo đúng luật gộp hiện nay, tính trên bản vừa đọc lại từ đĩa | `localSecret` chỉ điền khi trên đĩa còn trống. `tunnelId` truyền vào khác trên đĩa ⇒ xoá `url` và `connectToken`. Cổng khác ở chế độ `devtunnel` ⇒ xoá `url` |
| `start`, tạo tunnel mới | `tunnelId` | chỉ điền khi trên đĩa còn trống. Nơi khác đã điền thì dùng giá trị trên đĩa và báo ra stderr rằng có một tunnel thừa vừa tạo |
| `start`, `stop`, sau khi tắt | `mcpPid`, `tunnelPid` về 0 | chỉ khi giá trị trên đĩa vẫn bằng PID vừa xử lý |
| `supervise` lúc khởi động | `mcpPid` | chỉ sau khi thử giữ được cổng, chờ tối đa 5 giây. Cổng bị chiếm thì thoát lỗi, không ghi |
| luồng tunnel, ngay sau khi mở tiến trình | `tunnelPid` | trên đĩa: chế độ không phải `direct`, cùng `tunnelId`, `mcpPid` là chính tiến trình nền này |
| luồng tunnel và `start`, khi có địa chỉ | `url`, trong một lần cập nhật riêng | trên đĩa `url` còn trống, chế độ không phải `direct`, cùng `tunnelId`, cùng cổng |

- `start` không dùng lại cầu nối khi `tunnelId` vừa đổi. Cầu nối cũ phục vụ tunnel cũ, nên `start` thay cầu nối rồi tắt tunnel cũ.
- Tiến trình nền không giữ bản trạng thái nào trong bộ nhớ làm nguồn để ghi. Hai luồng đọc đĩa ở mỗi vòng. Gặp lỗi đọc hoặc chưa có tệp thì báo ra stderr, chờ rồi thử lại; không mở tunnel, không xin token.
- Luồng tunnel mở tiến trình xong mà điều kiện ở bảng không đạt: tắt đúng tiến trình con vừa mở, không ghi. Nếu là lỗi ghi: báo ra stderr và thử lại mỗi giây khi con còn chạy.
- Trường lạ trong tệp vẫn bị bỏ khi ghi, như hiện nay. Đây là chủ ý: giữ trường không hiểu trong khi đổi PID sẽ tạo dữ liệu nửa cũ nửa mới.

Tên trường, kiểu trường và đầu ra các lệnh không đổi.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Ước lượng dòng thêm: mã 170, test 230, tài liệu 15; tổng khoảng 415, trong trần `ADR-0053` nhưng sát. Hai commit trước của tệp 1 là viết mới 1009 dòng và viết lại 766 dòng (`git log --numstat`, 03:19Z 24-12-2026), nên không dùng để đối chiếu được. Đo `git diff --numstat` trước review mã.

**Thứ tự:** PR #1863 đang mở và sửa cả hai tệp trên (head `0536f52`, đo 02:54Z 24-12-2026). Chỉ cấp lease khi PR ấy đã merge hoặc đóng, base lấy từ master sau đó. #1867 làm sau packet này.

## 4. ngoai_pham_vi

- Nhận diện tiến trình trước khi tắt, và thứ tự tắt khi chuyển sang `direct`: #1867.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Giới hạn đã biết: không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`. Tài liệu ghi rõ.
- Hai lệnh `start` chạy cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Packet này chỉ bảo đảm tệp trạng thái không bị ghi đè mất dữ liệu.
- Tự xoá tunnel thừa trên máy chủ Microsoft.
- Sửa `FileLock`. Khe khi hai tiến trình cùng thu hồi một khoá bỏ quên có sẵn, và chỉ xảy ra sau khi một tiến trình chết trong lúc giữ khoá.
- Cài bản mới lên ASUS và DESKTOP: E4, làm sau, từng máy một.

## 5. muc_tieu

1. Hai nơi ghi xen nhau không làm mất trường của nhau (tệp 1).
2. Token mới không bao giờ bị thay bằng token cũ, và lệnh ép xoay luôn có tác dụng (tệp 1).
3. Tệp hỏng không làm mất `localSecret` hay `tunnelId`, và chương trình không tự tạo ra tệp hỏng (tệp 1).
4. Trạng thái của tunnel, cổng hoặc chế độ cũ không bị ghi vào trạng thái mới (tệp 1).
5. Tài liệu nói đúng hành vi khi tệp hỏng và giới hạn của bản PowerShell (tệp 2).

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor.

**Cô lập, bắt buộc.** Mọi việc ra ngoài gom vào một cấu trúc các hàm truyền vào: chạy `devtunnel` (tạo, hỏi cổng, xin token), mở và tắt tiến trình, hỏi `/health`, đồng bộ cấu hình máy khách, đẩy gói lên đám mây, nạp cấu hình. Lệnh thật truyền bản thật; ca truyền bản giả có đếm số lần gọi. Ca gọi đúng các hàm mà `cmd_start`, `cmd_stop`, `cmd_refresh_token`, `run_supervise_daemon` và hai vòng lặp thật gọi, không chép lại phần sửa trong ca. Ca không đọc hay ghi `~/.dkmt`, `~/.gemini`, không gọi `EnvCtx::current()`, và không đổi biến môi trường. Hạn chờ khoá và nhịp thử lại là tham số. Token thử là JWT giả dựng trong ca. Vì thế đột biến chạy trên máy thật cũng không tạo được tunnel, tiến trình hay bản đẩy thật.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, báo hiệu, rồi đợi 300 ms. Luồng B gọi cập nhật trường khác. B chỉ xong sau A, tệp cuối có cả hai thay đổi. Trong lúc A sửa, tệp `<đường dẫn>.lock` tồn tại | Bỏ khoá; thay `FileLock` bằng `Mutex` trong tiến trình |
| G2 · 1,2 | Tiến trình nền khởi động với T1; bên ngoài lưu T2; một bước luồng tunnel mở tiến trình mới ⇒ tệp có `tunnelPid` mới **và** T2. Tại lúc hàm lấy địa chỉ giả được gọi, `tunnelPid` đã có trên đĩa | Ghi từ bản trong bộ nhớ; ghi `tunnelPid` sau khi lấy địa chỉ |
| G3 · 2 | Luật §2.3, chạy qua cả ba nơi xin token. (a) Đĩa không đổi, token mới hạn ngắn hơn, bằng, hoặc không đọc được hạn ⇒ vẫn ghi. (b) Trong lúc xin, bên ngoài lưu T3 hạn dài hơn ⇒ giữ T3, không báo đã làm mới, không đẩy. (c) Như (b) nhưng T3 hạn ngắn hơn ⇒ ghi token mới. (d) `tunnelId` đã đổi hoặc đã sang `direct` ⇒ không ghi. (e) Ghi lỗi ⇒ không đồng bộ, không đẩy. (f) `start` dùng lại cầu nối ⇒ token mới có trên đĩa | Bỏ từng vế của luật; bỏ điều kiện đẩy; chỉ ghi khi thay cầu nối |
| G4 · 1,4 | Bước chờ địa chỉ của `start`: hàm giả ghi `tunnelPid` vào tệp rồi mới trả về ⇒ có cả `url` và `tunnelPid`. Lặp lại với đĩa đã có `url` khác, `tunnelId` khác, cổng khác, chế độ `direct` ⇒ `url` không bị ghi. Làm cả với luồng tunnel | Ghi lại bản đọc trước vòng chờ; bỏ từng điều kiện |
| G5 · 1 | `stop` và `start` với hàm tắt giả: đĩa vẫn là PID đã xử lý ⇒ về 0; hàm tắt giả ghi PID mới vào đĩa ⇒ giữ PID mới. Cả hai vai | Đặt 0 vô điều kiện |
| G6 · 3 | Tệp rỗng, JSON cụt, đường dẫn là thư mục, liên kết trỏ hỏng (Linux): `start`, `stop`, `refresh-token`, `supervise` ở cả hai chế độ đều trả lỗi nêu đường dẫn; byte trên đĩa không đổi; số lần gọi mọi hàm ra ngoài bằng 0, trừ nạp cấu hình | Coi lỗi đọc như chưa có tệp |
| G7 · 3 | Hàm chạy `devtunnel create` giả ghi `localSecret` và `tunnelId` khác vào đĩa trước khi trả về ⇒ giữ giá trị trên đĩa, stderr có cảnh báo tunnel thừa. Cảnh báo kiểm qua giá trị trả về của hàm, không bắt stderr | Gán không kiểm trống; bỏ cảnh báo |
| G8 · 1 | Ca giữ khoá thật bằng `FileLock::acquire` trên cùng đường dẫn, hạn chờ 100 ms ⇒ lỗi, byte không đổi. Phần sửa trả lỗi ⇒ byte không đổi và lần cập nhật kế tiếp lấy được khoá ngay. Tệp khoá có giờ sửa cũ hơn 15 giây ⇒ cập nhật thành công. Hằng số chờ mặc định lớn hơn 15 giây | Hết hạn vẫn ghi; ghi khi phần sửa lỗi; hạ hằng số xuống 10 |
| G9 · 1 | Bước tunnel với khoá do ca giữ, hạn chờ 50 ms: ca đợi tín hiệu "lần ghi đầu đã lỗi" rồi mới nhả khoá ⇒ `tunnelPid` có trong tệp, con vẫn chạy | Bỏ thử lại |
| G10 · 1,3 | Quét tĩnh trên phần supervisor trước dòng `#[cfg(test)]`, đọc từng dòng khớp bằng `rg -n`: `save_host_state\(` đúng hai dòng, là định nghĩa và lời gọi trong `update_host_state` (nền: 9); `read_host_state\(` đúng hai dòng, là định nghĩa và `cmd_export_client_entry` (nền: 8); `fs::write\(` không dòng nào; `\.output\(\)` và `\.status\(\)` không dòng nào trong `lock_private_acl` | Thêm lời gọi ghi thẳng; dùng `read_host_state` ở một lệnh ghi; bỏ hạn chờ |
| G11 · 4 | Bước chuẩn bị: `tunnelId` truyền vào khác đĩa ⇒ `url` và token trống, cầu nối không được dùng lại, tunnel cũ bị tắt sau cầu nối; trùng đĩa ⇒ giữ nguyên. Đổi cổng ở `devtunnel` ⇒ `url` trống, token giữ. Không truyền gì ⇒ `alias`, `tunnelId`, `allowedHosts` trên đĩa giữ nguyên | Bỏ từng phép xoá; vẫn dùng lại cầu nối; xoá khi không truyền |
| G12 · 1,4 | `supervise` khi cổng do ca giữ ⇒ lỗi, `mcpPid` trên đĩa không đổi, không tạo tệp. Bước tunnel khi `mcpPid` trên đĩa là PID khác, khi đã sang `direct`, khi `tunnelId` đổi ⇒ không ghi `tunnelPid` và con vừa mở bị tắt | Ghi `mcpPid` trước khi thử cổng; bỏ từng điều kiện; không tắt con |
| G13 · 3 | Chưa có tệp và chưa có thư mục cha: `start` tạo được cả hai; `stop`, `refresh-token` khi bị thay hàm `start` bằng bản giả, `supervise` ở `devtunnel`, luồng tunnel, luồng token ⇒ không tạo thư mục, tệp trạng thái hay tệp khoá; hai luồng không mở tunnel, không xin token | Cho mọi nơi tạo tệp; luồng coi chưa có tệp là PID 0 |
| G14 · 3 | Lần tạo đầu tiên với hàm đặt quyền giả: khi hàm được gọi, đường dẫn thật chưa tồn tại; hàm trả lỗi ⇒ đường dẫn thật vẫn không tồn tại, không còn tệp tạm. Trên Windows, tạo bằng hàm thật ⇒ `icacls` liệt kê đúng ba chủ thể và không thừa kế, còn đúng như thế sau lần ghi thứ hai | Tạo tệp rỗng trước; đặt quyền sau khi đổi tên; bỏ đặt quyền |
| G15 · 3 | JSON có token và `localSecret` đánh dấu nằm sai kiểu; JSON cụt ngay sau token ⇒ thông báo của mọi lệnh có đường dẫn, không có chuỗi đánh dấu | Chép thông báo của `serde_json` |
| G16 · 5 | `references/devtunnel.md` nêu: thông báo khi tệp trạng thái hỏng; cách xử lý là khôi phục từ bản lưu, hoặc tắt cầu nối và tunnel cũ của máy này rồi xoá tệp và ghép đôi lại; không chạy song song với `DKMT_FORCE_PS_HOST=1`. Reviewer đọc từng câu đối chiếu mã | Xoá từng câu |
| G17 · 1–4 | 17 ca cũ và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

G1–G15 chạy trên cả hai nền, trừ nhánh ghi rõ một nền ở G6 và G14. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. G10 theo năm vế L6 của `soan-spec`: (a) hai mẫu đầu có vế dương; vế dương của hai mẫu sau là G14 và G17; (b) mẫu là tên hàm kèm dấu ngoặc, không bị ngắt dòng; (c) một tệp; (d) và (e) không áp dụng.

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

`khong_ap_dung`: không phải packet khắc phục và không tách do chạm trần `ADR-0069`. Lớp của chính packet này, đếm qua các lượt, nằm ở `ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/`.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Thời gian `whoami` và `icacls` trên ASUS chưa đo; máy này hay chậm. Quá 5 giây thì `start` trả lỗi.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show origin/master:<tệp> | rg -ci 'cargo|dkmt'`, trên master `bbe8290`, 03:19Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

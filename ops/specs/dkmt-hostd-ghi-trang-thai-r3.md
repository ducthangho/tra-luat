tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-ghi-trang-thai r3 — Không nơi nào ghi đè mất dữ liệu của nơi khác trong tệp trạng thái

- `packet_id`: `dkmt-hostd-ghi-trang-thai`
- `packet_issue`: 1871
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 04:06Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **http_server** = `http_server.rs` cùng thư mục. **Tệp trạng thái** = `dkmt-host-state.json`. **Tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối.

## 0. Thay đổi so với r2

Bản này vá theo lớp. Mỗi lớp có một câu bất biến; phần lớn cách đóng là bỏ bớt cơ chế.

| Lớp (finding lượt 2) | Bất biến | Cách đóng |
|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` (F01, F02) | Khi host còn chạy, tunnel, cổng và chế độ trên đĩa không đổi | §2.3: `start` từ chối thay vì tự chuyển, nên không còn chuỗi "ghi mới, tắt cũ, lỗi giữa chừng". §2.4: ghi sau khi mọi lời gọi mạng xong. §2.5: một điều kiện chung cho mọi lần ghi nền; bỏ điều kiện `mcpPid` và bỏ phép so hạn token. §2.7: tiến trình nền giữ cổng thật |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` (F03, F04) | Đọc để ghi và ghi đều nằm trong khoá, và chỉ có một cách ghi | §2.1, §2.2: đọc dưới khoá, bỏ thử lại khi đọc; tệp mới và tệp cũ ghi như nhau; quyền đặt trên tệp tạm còn rỗng; bỏ bước đặt lại quyền ngoài khoá |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` (F05, F06) | Mọi việc ra ngoài đi qua một chỗ thay được; mỗi quy tắc ở §2 có đột biến làm đỏ | §6: danh sách đủ các việc ra ngoài; bảng ca đã chạy trên bản thử |
| `tuan-thu-trinh-bay-dac-ta` (F07) | Số trong đặc tả là số đo | §3, §7: số dòng lấy từ bản thử; thêm http_server vào write_set |

## 1. nguon_cap_viec

Issue #1871, tách từ #1867 theo câu trả lời của chủ kho ngày 24-12-2026 trong phiên `session_015GtxraFkPSaDHtQF83oYdM`: "Q1-Q2 theo khuyến nghị". Căn cứ: finding S01 trong `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`. Đặc tả không phải lease.

### Hiện trạng (đọc mã master `bbe8290`, 24-12-2026)

| Nơi | Hỏng thế nào |
|---|---|
| `supervise_tunnel`, `rotate_token` | ghi từ bản trong bộ nhớ, nạp một lần lúc khởi động: token cũ đè token mới; lỗi ghi bị bỏ qua |
| `cmd_start` sau khi cầu nối sẵn sàng | ghi bản đọc trước vòng chờ: xoá mất `tunnelPid` mà tiến trình nền vừa ghi |
| `cmd_start` khi dùng lại cầu nối và đã có `url` | không ghi gì: token vừa xin bị rơi mất |
| `cmd_refresh_token`, `cmd_stop`, `ensure_tunnel`, `run_supervise_daemon` | ghi bản đọc đầu lệnh: đè thay đổi xen giữa |
| `save_host_state` | tạo tệp 0 byte rồi mới ghi: người đọc khác thấy tệp rỗng |
| `read_host_state` | tệp hỏng trả về như chưa có tệp: `start` sinh `localSecret` và tunnel mới, máy đã ghép đôi mất kết nối |
| `pick_mode` | khi đĩa ghi chế độ devtunnel (chuỗi rỗng), `config.json` có thể đổi chế độ, kể cả lúc lệnh nền chạy lại `start` |
| `run_bridge_http_server` | tự giữ cổng sau khi `mcpPid` đã được ghi: tiến trình nền thứ hai đè PID của cầu nối đang chạy rồi mới lỗi |

Người ghi khác duy nhất trong skill là `scripts/devtunnel-host.ps1`, khi không có `dkmt-hostd.exe` hoặc khi đặt `DKMT_FORCE_PS_HOST=1`. Các tệp Rust khác và `dkmt-cloud-creds.py` chỉ đọc.

### Bản thử (24-12-2026, UTC)

Người soạn đã viết thử toàn bộ §2 trên bản sao của `bbe8290` ngoài kho. Kết quả:

- Linux: 31/31 ca đạt, chạy 10 lần liền trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (04:31Z). 66 đột biến đều làm đúng ca đích đỏ (04:28Z).
- Windows thật (DESKTOP): 32/32 ca đạt, gồm G16, chạy 3 lần liền (04:34Z, SHA-256 tệp test `3fe648920e30060348bc4c5be9d57e47676302cdb94e46b1535fd750b2a04004`). Hai đột biến riêng của Windows, bỏ đặt quyền và bỏ thử lại `rename`, đều làm G16 đỏ. Cầu nối đang phục vụ giữ nguyên PID trước và sau.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó chỉ là căn cứ cho số dòng ở §3 và cho bảng ca ở §6.

## 2. Hợp đồng hành vi

### 2.1. Một đường ghi

Mọi thay đổi tệp trạng thái trong Rust đi qua một hàm `update_host_state`: giữ khoá → đọc lại từ đĩa → sửa → ghi → nhả khoá → trả về bản đang có trên đĩa.

- Khoá là `FileLock` của `osutil.rs`, chờ tối đa **20 giây**. `FileLock` coi khoá cũ hơn 15 giây là bỏ quên; chờ lâu hơn mức ấy thì lệnh chạy ngay sau khi tiến trình giữ khoá chết vẫn tự qua được. Quá hạn là lỗi, không ghi.
- Phần sửa trả lỗi, hoặc báo không có gì để sửa, thì không ghi. Phần sửa không gọi mạng, không chạy chương trình, không chờ. Nó được xem một PID còn chạy hay không.
- Tệp chưa có thì chỉ `start`, và `supervise` ở chế độ `direct`, được tạo. Nơi khác trả lỗi "chưa có tệp" và không để lại thư mục hay tệp khoá nào.
- **Cách ghi, như nhau cho tệp mới và tệp cũ:** tạo tệp tạm rỗng cùng thư mục (Linux: quyền 0600) → đặt quyền trên tệp tạm → ghi nội dung và `sync_all` → `fs::rename` đè lên tệp thật. Tệp thật là liên kết thì đè lên tệp mà nó trỏ tới. Windows: `rename` lỗi thì thử lại, tổng cộng 15 lần, cách nhau 30 ms. Có lỗi thì xoá tệp tạm, tệp thật giữ nguyên.
- Vì quyền luôn đi theo tệp tạm, mỗi lần ghi cũng chữa luôn tệp có quyền sai. Không còn bước đặt quyền nào khác cho tệp trạng thái.
- Windows: `whoami` chạy **trước** khi lấy khoá, một lần mỗi tiến trình. `icacls` chạy trong khoá, một lần mỗi lần ghi. Cả hai đi qua `run_with_timeout` với hạn 5 giây. Hàm ấy có thể tốn thêm tối đa 4 giây để dọn, nên khoá bị giữ lâu nhất khoảng 9,5 giây, dưới mức 15 giây.

### 2.2. Ba kết quả đọc

Lệnh nào có thể ghi thì đọc dưới khoá, và phân biệt:

- **chưa có tệp**: hệ thống báo không tồn tại, và đường dẫn ấy cũng không phải liên kết trỏ hỏng. Thư mục cha chưa có thì cũng là chưa có tệp, và không tạo gì;
- **đọc được**;
- **lỗi**: tệp rỗng, JSON hỏng, sai kiểu, hoặc không đọc được.

Gặp lỗi thì dừng: không ghi, không gọi `devtunnel`, không tắt hay mở tiến trình nào. `status` và `export-client-entry` giữ `read_host_state` cũ vì chỉ đọc.

Thông báo lỗi nêu đường dẫn tệp; JSON hỏng thì thêm dòng và cột. **Không** chép thông báo của `serde_json`, vì nó có thể trích giá trị gây lỗi, kể cả token. Không thông báo nào của packet này chứa token, `localSecret` hay địa chỉ tunnel.

### 2.3. Bước chuẩn bị và luật từ chối

`start` và `supervise` dùng chung một hàm `prepare_state`, luôn tính trên bản vừa đọc từ đĩa. Hàm gộp cờ dòng lệnh như hiện nay, cộng các luật sau.

**Từ chối.** Trả lỗi và không đổi gì, khi:

- cầu nối hoặc tunnel còn chạy, **và** `tunnelId`, cổng hoặc chế độ sẽ khác trên đĩa; hoặc
- chế độ đích là `direct` mà tunnel còn chạy.

*Còn chạy* nghĩa là PID trên đĩa khác 0, không phải chính tiến trình này, và `is_ours` như hiện nay trả đúng. `tunnelId` trên đĩa trống hoặc cổng trên đĩa bằng 0 thì không tính là đổi. Thông báo nêu cổng, hai PID và cách làm: chạy `stop` rồi `start`; nếu đang điều khiển từ xa thì đặt hai lệnh trong **một** script, vì `stop` cắt chính kênh ấy.

**Xoá trường cũ** khi được phép đổi:

- `tunnelId` đổi ⇒ xoá `connectToken`; ở chế độ devtunnel xoá thêm `url`;
- cổng đổi ở chế độ devtunnel ⇒ xoá `url`;
- chế độ đổi ⇒ xoá `url`, rồi mới đặt `--public-url` nếu có.

`localSecret` chỉ điền khi trên đĩa còn trống.

**Chế độ.** `start` chọn như hiện nay: cờ, rồi đĩa, rồi `config.json`. Khi đã có tệp trạng thái, `refresh-token` và `supervise` chỉ dùng cờ rồi đĩa, không theo `config.json`. `refresh-token` gọi lại `start` thì truyền rõ chế độ và cổng đang có. Vì thế lịch 6 giờ một lần không bao giờ tự đổi chế độ hay tự gặp luật từ chối do `config.json`.

### 2.4. `start`

1. Đọc tệp. Lỗi thì dừng.
2. Chạy `prepare_state` trên bản vừa đọc để bắt lỗi sớm. Chưa ghi gì.
3. Chế độ devtunnel: tìm `devtunnel`. Chưa có `tunnelId` thì tạo tunnel và ghi `tunnelId` ngay, cùng phần chuẩn bị; nơi khác đã điền trước thì dùng giá trị trên đĩa và báo ra stderr rằng tunnel vừa tạo bị thừa. Sau đó bảo đảm cổng, và xin token nếu token hiện có còn không quá 12 giờ như hiện nay.
4. Ghi một lần: chạy lại `prepare_state` trên bản đọc lại từ đĩa, kể cả luật từ chối, và ghi token vừa xin theo §2.5. `tunnelId` khác với tunnel vừa chuẩn bị thì lỗi, yêu cầu chạy lại. Vì chỉ ghi ở đây, lỗi mạng ở bước 3 không làm mất cấu hình cũ. Ngoại lệ duy nhất là lần tạo tunnel đầu tiên, khi phần chuẩn bị đã được ghi cùng `tunnelId`.
5. Dùng lại cầu nối khi đạt các điều kiện hiện có **và** `tunnelId` đọc ở bước 1 bằng `tunnelId` sau bước 4. Không thì tắt cầu nối, đặt `mcpPid` về 0 nếu trên đĩa vẫn là PID vừa xử lý, rồi sinh tiến trình nền. `start` không bao giờ tắt tunnel.
6. Chờ cầu nối sẵn sàng, tối đa 65 giây như hiện nay.
7. Đọc lại tệp. `url` trống thì hỏi địa chỉ và ghi theo §2.5. Đồng bộ cấu hình máy khách từ bản mới nhất. Chỉ đẩy gói lên đám mây khi token do chính lệnh này ghi.

### 2.5. Ghi kết quả của việc chậm

Token, địa chỉ tunnel và PID tunnel đều có sau một việc chậm. Trong lúc ấy tệp có thể đã đổi. Vì thế mọi lần ghi loại này phải thoả **cùng một điều kiện**, xét trên bản đọc lại trong khoá: chế độ không phải `direct`, `tunnelId` và cổng bằng đúng giá trị lúc bắt đầu việc. Cộng thêm:

| Trường | Điều kiện thêm |
|---|---|
| `connectToken` | token trên đĩa vẫn đúng bằng token thấy trước khi xin. Không so hạn |
| `url` | trên đĩa còn trống, và địa chỉ mới không rỗng |
| `tunnelPid` | `tunnelPid` trên đĩa vẫn đúng bằng giá trị thấy trước khi mở |

- Áp cho cả ba nơi xin token: `start`, `refresh-token`, `rotate_token`. Token trên đĩa đã khác nghĩa là nơi khác vừa xoay xong, nên giữ token ấy, kể cả khi lệnh này có `--force`.
- Không ghi token thì `Refreshed` là `false` và không đẩy lên đám mây. Ghi lỗi thì lệnh lỗi; `rotate_token` thì báo ra stderr và thử lại vòng sau. Không đồng bộ, không đẩy token chưa lưu.
- Đồng bộ sang cấu hình máy khách luôn dùng bản mới nhất trên đĩa, và bỏ qua khi chế độ là `direct`, hoặc `url` trống, hoặc token trống. `refresh-token` vẫn đồng bộ khi không cần xoay token, như hiện nay.

### 2.6. Hai luồng nền

Không giữ bản trạng thái nào trong bộ nhớ để ghi. Chỉ giữ `tunnelId` và cổng lúc khởi động để so.

**Luồng tunnel**, mỗi vòng:

1. Đọc tệp. Lỗi, chưa có tệp, hoặc điều kiện chung ở §2.5 không đạt thì báo ra stderr, chờ 5 giây, không mở tunnel.
2. `tunnelPid` còn chạy thì nhận lại, không mở thêm, như hiện nay.
3. Mở tunnel rồi ghi `tunnelPid` **ngay**, trước khi hỏi địa chỉ. Điều kiện không đạt thì tắt đúng tiến trình con vừa mở và không ghi. Lỗi khi ghi thì báo ra stderr và thử lại mỗi giây trong lúc con còn chạy.
4. `url` còn trống thì hỏi địa chỉ và ghi riêng.

**Luồng token**, mỗi 30 phút như hiện nay: đọc tệp và kiểm như bước 1 trước khi xin token; không đạt thì bỏ qua vòng ấy.

### 2.7. `supervise` và `stop`

**`supervise`**: đọc tệp; tìm `devtunnel` (chế độ devtunnel) và Desktop Commander; **giữ cổng** `127.0.0.1:<port>`, thử tối đa 5 giây; chạy `prepare_state` và ghi `mcpPid`; rồi phục vụ trên chính cổng đang giữ. Lỗi ở bước nào trước lần ghi thì tệp không đổi và không được tạo. http_server thêm hàm nhận sẵn `TcpListener`; `run_bridge_http_server` giữ nguyên chữ ký và gọi hàm ấy, nên `main.rs` không đổi.

**`stop`**: tắt cầu nối trước, vì cầu nối có thể mở lại tunnel; đặt `mcpPid` về 0; lấy `tunnelPid` từ bản **vừa đọc lại**; tắt tunnel; đặt `tunnelPid` về 0. Chỉ đặt 0 khi trên đĩa vẫn là PID vừa xử lý.

Tên trường, kiểu trường và đầu ra các lệnh không đổi.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs`
3. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Dòng thêm theo `git diff --numstat` của bản thử ở §1 (04:21Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| supervisor, mã | 597 (và xoá 263) |
| supervisor, ca chạy trên cả hai nền | 640 |
| http_server | 11 |
| Tài liệu, ước lượng | 20 |
| supervisor, ca chỉ chạy trên Windows (G16) | 52 |
| Tổng | khoảng 1320 |

**Thứ tự:** PR #1863 đang mở và sửa supervisor cùng tài liệu trên (head `0536f52`, đo 02:54Z 24-12-2026). Chỉ cấp lease khi PR ấy đã merge hoặc đóng, base lấy từ master sau đó. #1867 làm sau packet này.

## 4. ngoai_pham_vi

- Nhận diện tiến trình chặt hơn `is_ours`: #1867.
- `scripts/devtunnel-host.ps1` không giữ khoá và ghi không nguyên tử. Không chạy bản PowerShell cưỡng bức song song với `dkmt-hostd`; tài liệu ghi rõ.
- Hai lệnh `start` cùng lúc vẫn có thể cùng tắt, cùng mở cầu nối. Chỉ một tiến trình nền giữ được cổng; tiến trình kia thoát lỗi và không ghi gì.
- Khoá tính theo chuỗi đường dẫn. Hai đường dẫn khác nhau tới cùng một tệp không chung khoá. Các lệnh trong skill luôn dùng một đường dẫn.
- Sửa `FileLock`. Khe khi hai tiến trình cùng thu hồi một khoá bỏ quên có sẵn.
- `stop` tắt cầu nối đúng lúc nó giữ khoá thì lệnh có thể phải chờ khoảng 15 giây để khoá thành bỏ quên. Chấp nhận.
- Trường lạ trong tệp vẫn bị bỏ khi ghi, như hiện nay.
- Tự xoá tunnel thừa trên máy chủ Microsoft.
- Cài bản mới lên ASUS và DESKTOP: E4, làm sau, từng máy một.

## 5. muc_tieu

1. Hai nơi ghi xen nhau không làm mất trường của nhau (tệp 1).
2. Token mới không bao giờ bị thay bằng token cũ, và lệnh ép xoay luôn có tác dụng: sau lệnh, token trên đĩa khác token lúc bắt đầu (tệp 1).
3. Tệp hỏng không làm mất `localSecret` hay `tunnelId`, và chương trình không tự tạo ra tệp hỏng (tệp 1).
4. Trạng thái của tunnel, cổng hoặc chế độ cũ không bị ghi vào trạng thái mới (tệp 1, 2).
5. Tài liệu nói đúng hành vi khi tệp hỏng, khi đổi tunnel, cổng hoặc chế độ, và giới hạn của bản PowerShell (tệp 3).

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor.

**Cô lập, bắt buộc.** Mọi việc ra ngoài gom vào một chỗ thay được (trait hoặc cấu trúc các hàm), và mọi hàm ở §2 nhận chỗ ấy làm tham số. Danh sách đủ:

- nạp `config.json`; tên máy; tìm và chạy `devtunnel` (`create`, `port`, `show`, `token`); chọn đường mạng (`relay_route`, vì nó đọc `~/.dkmt/config.json` và mở kết nối thật); tìm Desktop Commander;
- mở tunnel, trả về tay cầm có ba việc: lấy PID, hỏi còn chạy, tắt;
- giữ cổng `127.0.0.1:<port>`;
- xem PID còn chạy (`is_ours`); tắt tiến trình; hỏi `/health`; sinh tiến trình nền, trong đó có `env::set_var`;
- đồng bộ cấu hình máy khách; đẩy gói lên đám mây;
- `whoami`; đặt quyền tệp; ghi cảnh báo; ngủ; ba hạn chờ (khoá, cổng, sẵn sàng).

`cmd_start`, `cmd_stop`, `cmd_refresh_token`, `format_status_output` và `run_supervise_daemon` thật chỉ truyền bản thật rồi gọi đúng các hàm mà ca gọi. Mỗi vòng của hai luồng nền là một hàm; phần `supervise` tới hết lần ghi `mcpPid` là một hàm. Ca không gọi `EnvCtx::current()`, không đổi biến môi trường, không chạm `~/.dkmt` hay `~/.gemini`, không gọi mạng.

**Ca không giữ, không thử một cổng cố định nào.** Máy chạy ca có thể đang có cầu nối thật ở 18765. Đồ giả nhận số cổng được yêu cầu, ghi lại số ấy, rồi trả listener trên cổng trống do hệ thống cấp (cổng 0). "Cổng bị chiếm" cũng do đồ giả trả lỗi. Bản giữ cổng thật chỉ được gọi với cổng 0, hoặc với cổng hệ thống vừa cấp mà ca đang giữ. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ.

 Token thử là JWT giả dựng trong ca. Tệp thử nằm trong thư mục tạm riêng từng ca.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| G1 · 1 | Luồng A đang ở trong phần sửa, báo hiệu, rồi đợi 300 ms; luồng B cập nhật trường khác. Phần sửa của B thấy thay đổi của A; tệp cuối có cả hai; trong lúc A sửa có tệp `<đường dẫn>.lock` | Bỏ khoá khi ghi |
| G2 · 1 | Ca giữ khoá thật ⇒ cả đọc lẫn cập nhật đều lỗi, byte không đổi. Phần sửa lỗi ⇒ byte không đổi và lần sau lấy được khoá. Tệp khoá cũ 16 giây ⇒ thành công. Hằng số chờ lớn hơn 15 giây | Bỏ khoá khi đọc; hạ hằng số xuống 10; ghi khi phần sửa lỗi |
| G3 · 3 | Lúc gọi `whoami` giả chưa có tệp khoá. Lúc gọi hàm đặt quyền giả: đích là tệp tạm 0 byte, và tệp thật không rỗng. Đặt quyền lỗi ⇒ thư mục không còn tệp nào. Linux: tệp quyền 0644 thành 0600 sau một lần ghi; ghi qua liên kết ⇒ liên kết còn, tệp đích đổi | Ghi nội dung trước khi đặt quyền; bỏ đặt quyền; không dọn tệp tạm; `rename` đè lên liên kết; `whoami` trong khoá |
| G4 · 3 | Chưa có tệp và thư mục cha: `stop`, `supervise` ở devtunnel, hai luồng nền ⇒ không tạo thư mục, không gọi gì ra ngoài. `start` thì tạo được tệp có `tunnelId` | Hàm đọc tạo thư mục; `supervise` devtunnel được tạo tệp |
| G5 · 3 | Bốn nội dung hỏng: rỗng, `{`, JSON cụt ngay sau token, token nằm ở trường số; thêm đường dẫn là thư mục và liên kết trỏ hỏng (Linux). `start` hai chế độ, `stop`, `refresh-token`, `supervise` ⇒ lỗi có đường dẫn và dòng, không có ba chuỗi đánh dấu của token, secret, `url`. Hai luồng nền ⇒ mỗi luồng một cảnh báo có dòng. Byte không đổi, 0 lời gọi ra ngoài | Coi lỗi như chưa có tệp; chép thông báo `serde_json`; coi liên kết hỏng như chưa có; luồng nền im lặng |
| G6 · 4 | Đổi `tunnelId`, cổng, chế độ, mỗi thứ với chỉ cầu nối còn chạy rồi chỉ tunnel còn chạy ⇒ lỗi có chữ `stop`, không có địa chỉ tunnel, byte không đổi, 0 lời gọi. Không gì còn chạy ⇒ sinh cầu nối. Đổi chế độ qua `config.json` ⇒ cũng từ chối. Cầu nối sống lại trong lúc xin token ⇒ từ chối ở lần ghi, byte không đổi. Đang `direct` mà tunnel còn chạy ⇒ từ chối | Bỏ từng vế; chỉ xét cầu nối; bỏ vế `direct`; không kiểm lại khi ghi |
| G7 · 1,4 | `config.json` ghi `direct`, đĩa là devtunnel: `refresh-token` khi cầu nối chết và tunnel sống ⇒ sinh lại, vẫn devtunnel, tunnel không bị tắt; `supervise` ⇒ vẫn devtunnel. `supervise` trả về listener đang giữ cổng, không bên nào giữ thêm được. Cổng bị chiếm, thiếu `devtunnel`, hoặc thiếu Desktop Commander ⇒ lỗi, `mcpPid` không đổi | `refresh-token` hoặc `supervise` theo `config.json`; `start` tắt tunnel; thả cổng sau khi ghi; giữ nhầm số cổng; nghe trên mọi địa chỉ; ghi trước khi giữ cổng; ghi trước khi tìm Desktop Commander |
| G8 · 4 | Không gì còn chạy. Đổi `tunnelId` ⇒ lúc sinh cầu nối, đĩa có `tunnelId` mới, `url` trống, token mới; `alias` và `localSecret` giữ. Đổi cổng ⇒ `url` trống, token giữ. Xin token lỗi ⇒ byte không đổi. Ở `direct` đổi `tunnelId` ⇒ `url` giữ, token trống | Bỏ từng phép xoá; xoá `url` ở `direct`; ghi trước lời gọi mạng |
| G9 · 3,4 | `create` giả ghi `tunnelId` và `localSecret` khác vào đĩa ⇒ giữ cả hai, có cảnh báo tunnel thừa. `tunnelId` trên đĩa đổi trong lúc gọi mạng ⇒ lỗi, không sinh. Cầu nối đang khoẻ nhưng lúc đầu chưa có `tunnelId` ⇒ được thay | Đè từng trường; bỏ cảnh báo; bỏ phép so khi ghi; vẫn dùng lại |
| G10 · 1 | `stop`: hàm tắt cầu nối giả ghi `tunnelPid` mới ⇒ thứ tự là cầu nối rồi đúng tunnel mới, cả hai về 0. Hàm tắt giả ghi PID khác vào chính vai ấy ⇒ PID khác được giữ, cả hai vai | Dùng `tunnelPid` đọc đầu lệnh; tắt tunnel trước; đặt 0 vô điều kiện, từng vai |
| G11 · 4 | Với từng thay đổi (`direct`, `tunnelId`, cổng) có **trước** vòng ⇒ hai luồng không gọi gì. Có **trong** lúc mở tunnel ⇒ con bị tắt, `tunnelPid` không đổi. Có trong lúc xin token ⇒ token không đổi, không đồng bộ, không đẩy. `tunnelPid` đổi trong lúc mở ⇒ con bị tắt, PID kia giữ. `tunnelPid` còn chạy ⇒ không mở | Bỏ từng vế của điều kiện chung; bỏ kiểm trước; bỏ kiểm khi ghi; bỏ so `tunnelPid`; không tắt con; mở khi đang có |
| G12 · 1,2 | Luồng tunnel: lúc hỏi địa chỉ, `tunnelPid` đã có trên đĩa; cuối vòng có PID, `url`, và token do nơi khác vừa lưu. `start`: trong lúc hỏi địa chỉ, đĩa đổi chế độ, `tunnelId`, cổng hoặc đã có `url` khác ⇒ `url` không bị đè; đĩa có `tunnelPid` mới ⇒ còn nguyên | Hỏi địa chỉ trước khi ghi PID; đè `url`; bỏ điều kiện chung |
| G13 · 1 | Khoá bị giữ lúc mở tunnel, nhả sau lần ghi đầu lỗi ⇒ PID vẫn được ghi | Bỏ thử lại |
| G14 · 2 | Chạy qua cả ba nơi xin token, với token mới hạn ngắn hơn và token không đọc được hạn. Đĩa không đổi ⇒ ghi, đồng bộ đúng token ấy, đẩy một lần, kể cả khi `start` dùng lại cầu nối. Nơi khác vừa lưu token ⇒ giữ token kia, không đẩy, `Refreshed` sai. Ghi lỗi ⇒ không đồng bộ, không đẩy, lệnh lỗi. Đồng bộ với `direct`, `url` trống, token trống ⇒ bỏ qua. `url` do nơi khác ghi lúc sinh cầu nối ⇒ đồng bộ dùng `url` ấy | Bỏ phép so token, từng nơi; so hạn; đẩy vô điều kiện, từng nơi; `Refreshed` luôn đúng; đồng bộ từ bản đọc đầu lệnh; bỏ từng điều kiện bỏ qua; đẩy khi ghi lỗi |
| G15 · 1,3 | Quét tĩnh theo lệnh dưới bảng. `save_host_state` 0 dòng (nền 9); `atomic_write_private\(` 1 dòng, là đồng bộ máy khách (nền 2); `read_host_state\(` 2 dòng, là định nghĩa và `cmd_export_client_entry` (nền 8); `write_state\(` 2 dòng, là định nghĩa và lời gọi trong `update_host_state`; `fs::rename\(` chỉ nằm trong `write_state`; `fs::write\(` 0 dòng (nền 1); `\.output\(\)` và `\.status\(\)` 0 dòng (nền 1 và 1); hai lời gọi `whoami` và `icacls` đều qua `run_with_timeout\(` | Thêm lời gọi ghi thẳng; dùng `read_host_state` ở lệnh ghi; bỏ hạn chờ |
| G16 · 3 | Windows thật, hàm đặt quyền thật: tạo tệp rồi ghi lần hai ⇒ sau mỗi lần `icacls /save` cho đúng ba mục toàn quyền, có SYSTEM và Administrators, không thừa kế. Một tay cầm khác mở tệp không cho xoá: giữ suốt ⇒ lần ghi lỗi, tệp cũ nguyên, không còn tệp tạm; nhả sau khoảng 150 ms ⇒ lần ghi thành công | Bỏ đặt quyền; bỏ thử lại `rename` |
| G17 · 5 | `references/devtunnel.md` nêu: tệp trạng thái hỏng thì lệnh dừng, cách xử lý là khôi phục từ bản lưu, hoặc tắt cầu nối và tunnel cũ rồi xoá tệp và ghép đôi lại; đổi tunnel, cổng hoặc chế độ phải `stop` rồi `start`, từ xa thì trong một script; `refresh-token` không theo `config.json`; không chạy song song với `DKMT_FORCE_PS_HOST=1`. Reviewer đọc từng câu đối chiếu mã | Xoá từng câu |
| G18 · 1–4 | 17 ca cũ và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

Lệnh quét của G15, chỉ xét phần mã trước ca: `sed '/^mod tests {/,$d' <supervisor> | rg -n '<mẫu>'`.

G1–G14 chạy trên cả hai nền, trừ nhánh ghi rõ một nền ở G3 và G5. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. G15 theo năm vế L6 của `soan-spec`: (a) mẫu nào đòi 0 dòng thì có vế dương là `write_state\(` và `run_with_timeout\(`; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng. Số nền đo 04:06Z 24-12-2026 trên `bbe8290`.

**Cách chạy trên Windows, đã thử được:** dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Bộ ca của `bbe8290` đạt 17/17 trên DESKTOP (02:56Z 24-12-2026, SHA-256 `756e0da3…`). Bản cài thật vẫn dựng bằng `build-rust.ps1`.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 1300 dòng mã và ca theo `git diff --numstat`, cộng khoảng 20 dòng tài liệu; hơn nửa là ca kiểm thử. Khó tách: các nơi ghi cùng một tệp, và khi một nơi còn ghi kiểu cũ thì nơi ấy vẫn đè mất dữ liệu của những nơi đã sửa.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 3 tệp, 1400 dòng thêm.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.

## 9. pham_vi_e

Chạm E4: kết quả của packet sẽ được cài lên máy thật giữ đường điều khiển. Không chạm E5. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: không phải packet khắc phục và không tách do chạm trần `ADR-0069`. Lớp của chính packet này, đếm qua các lượt, nằm ở `ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/`.

## 11. chua_do_duoc

- Chưa dựng lại việc mất token hay mất `tunnelPid` trên máy thật; suy từ đọc mã.
- Trên ASUS chưa chạy gì. DESKTOP đã đo hai điều riêng của Windows (§1, G16): ghi đè được tệp đang bị tay cầm khác mở trong 200 ms, và quyền đi theo tệp tạm.
- Thời gian `whoami` và `icacls` trên DESKTOP là 29 ms và 26 ms (02:56Z 24-12-2026). ASUS chưa đo; máy này hay chậm. Quá 5 giây thì lệnh ghi trả lỗi.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show origin/master:<tệp> | rg -ci 'cargo|dkmt'`, trên master `f3dd70f`, 04:06Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

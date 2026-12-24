tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-2 r2 — Chỉ tắt tiến trình khi chứng minh được là của mình

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-2`
- `packet_issue`: 1875
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 05:28Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **bản PowerShell** = `scripts/devtunnel-host.ps1` cùng skill; **tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối; **tệp cũ** = tệp trạng thái chưa có mã khởi động; **#1874** = packet `dkmt-hostd-ghi-trang-thai-2`, đặc tả `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md`.

## 0. Khác bản cũ ở đâu

Packet này kế nhiệm `dkmt-hostd-danh-tinh-tien-trinh` (phần A của Issue #1867), đã dừng theo `ADR-0069` sau lượt review 4. Đặc tả này tự đứng được, trừ phần xây trên #1874; không cần mở bản cũ.

| Finding lượt cuối của packet cũ | Bất biến mới | Cách đóng |
|---|---|---|
| S11, `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi quy tắc, ở mỗi nơi áp dụng, có một ca và một đột biến; ca chạy được trên máy Windows thường | T1, T2: đuôi ` (deleted)`. T3: hai tên của một tệp trên Windows không cần quyền quản trị. T5: tắt tunnel lỗi. T6: tắt cầu nối lỗi ở `start`. T6, T7: xoá đủ ba trường. T10: quét tĩnh có vế dương cho từng nền |

**r2 khác r1** ở phần nghiệm thu, vì lượt review 1 vẫn thấy S11 (P2). Hợp đồng §2, mục tiêu và phạm vi không đổi. Người soạn đã chạy các đột biến reviewer nêu trên bản thử r1: bản thử thật sự thiếu ca, không phải chỉ đặc tả viết thiếu.

- **Dữ liệu ca:** cả ba trường của mỗi vai khác trống trước lệnh, giờ khác 0 cả trên Linux. Vì thế trường nào không được xoá hay ghi đều lộ ra.
- **T3** thành bảng 26 dòng đánh số, có `node.exe` và dòng giờ khớp cho `node`, `node.exe`.
- **T5, T6** thành bảng trạng thái × vai. **T7** đo năm nơi ghi hoặc xoá, từng trường. **T8** có vế cầu nối.
- **§6.3** nêu ca cho từng câu còn lại của §2. **§6.5** thêm hai mẫu quét.
- **Nền** là r2 của #1874; mọi số đo dưới đây chạy lại trên bản thử của r2 ấy.

## 1. nguon_cap_viec

Issue #1875, gốc là phần A của #1867. Chủ kho chốt trong phiên `session_015GtxraFkPSaDHtQF83oYdM` ngày 24-12-2026: "Q1-Q6 theo khuyến nghị", rồi "Q1-Q2 theo khuyến nghị": làm phần ghi tệp trước, và khi tunnel không rõ thì giữ nguyên, báo lỗi. Đặc tả không phải lease.

### Phép đo nền (24-12-2026, UTC)

| Điều đo | Kết quả | Lúc |
|---|---|---|
| `is_ours` trên master `d6177c9` | chỉ so PID còn sống và tên tệp; cầu nối chấp nhận `dkmt-hostd` và `node` | 05:38Z |
| Hai trường `*StartFileTimeUtc` trong mã Rust | không nơi nào gán hay so | 05:38Z |
| Tệp trạng thái đang dùng của ASUS và DESKTOP | PID cầu nối và tunnel đều sống, đúng tên; giờ lưu khác 0 nhưng **không khớp** giờ thật ở cả 4 tiến trình | 02:19Z |
| Đường dẫn trên DESKTOP | `scripts\dkmt-hostd.exe` của skill, `~\.local\bin\devtunnel.exe` | 02:21Z |
| Đổi tên `.exe` đang chạy trên DESKTOP | `QueryFullProcessImageNameW` trả tên **mới** (`….exe.old`) | 02:56Z |
| Mở `lsass`, `csrss`, `MsMpEng`, `services` với quyền chỉ đọc trên DESKTOP | cả bốn đều không mở được | 02:56Z |
| Tiến trình đã chết nhưng tiến trình cha còn giữ handle, trên DESKTOP | vẫn mở được, đọc đường dẫn thì lỗi | 02:56Z |

### Bản thử (24-12-2026, UTC)

Người soạn đã viết thử toàn bộ §2 và §6 trên bản thử của #1874, nền master `d6177c9`, ngoài kho:

- Linux: 43/43 ca đạt, 10 lần liền, có tắt tiến trình thật do ca mở, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (07:51Z). Chạy thêm 60 lượt với 16 luồng: đạt hết.
- 145 đột biến chạy được trên Linux đều làm đúng ca đích đỏ, ở đúng phép so (08:04Z).
- 194 đột biến của #1874 chạy lại trên bản thử này: 177 cái vẫn bị bắt (07:50Z). 17 cái còn lại nhắm vào dòng mà packet này thay: 16 cái có đột biến tương ứng trong 145 cái trên. Cái thứ 17, "dùng lại cầu nối dù danh tính vừa đổi", nay không đổi kết quả: danh tính chỉ đổi được khi cầu nối là `KhongCon`, còn dùng lại đòi `CuaMinh`. Điều kiện ấy của #1874 vẫn giữ trong mã.
- Bản phát hành dựng được cho cả hai nền, không cảnh báo mới (07:51Z).
- **Windows thật (DESKTOP): đạt (08:10Z tới 08:11Z).** 45/45 ca, gồm T9 và G16 của #1874, 3 lần liền; một ca `#[ignore]` là tiến trình thử; mười hai đột biến riêng của Windows làm đúng ca đích đỏ; cầu nối đang phục vụ giữ nguyên PID. SHA-256 tệp test, sau khi bỏ ký hiệu gỡ lỗi: `874c23d1e786245efd297f4a35a57c2d8f29c6012585ff69ba86ecd6f755fe6d`.
- Bản thử trước đó, trên nền r1 của #1874, đã đạt 44/44 trên DESKTOP, 3 lần liền, và cả mười hai đột biến đều làm ca đích đỏ. Ở một đột biến, "tin giá trị trả về của `TerminateProcess`", ca G2 của #1874 đỏ kèm một lần dù đột biến không đụng tới khoá: xem §11.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó là căn cứ cho số dòng ở §3 và các bảng ở §6.

## 2. Hợp đồng hành vi

Mọi lần đọc và ghi tệp trạng thái dùng hàm của #1874, kể cả phép so danh tính của host ở §2.3 của đặc tả ấy. Bước nào của `start`, `stop`, `supervise` không nhắc ở đây thì giữ như §2 của #1874. Hai cột PID trong bảng "trường × phép chuyển" ở §2.4 của #1874 nay áp cho cả ba trường của vai ấy (§2.1).

### 2.1. Mã khởi động

- Tệp trạng thái thêm hai trường chuỗi `mcpStartId`, `tunnelStartId`. Windows: `windows:<pid>:<giờ tạo tiến trình, FILETIME>`. Linux: `linux:<boot_id>:<pid>:<trường 22 của /proc/<pid>/stat>`, tách trường sau dấu `)` cuối cùng. Tệp thiếu hai trường này vẫn đọc được.
- Mã chỉ có giá trị khi đúng tiền tố của nền đang chạy và PID trong mã bằng PID lưu cùng vai. Không thì coi như không có mã.
- PID, mã và `*StartFileTimeUtc` của một vai luôn đổi cùng nhau trong một lần cập nhật. Gán: Windows ghi giờ thật, Linux ghi 0. Xoá: cả ba về trống hoặc 0.
- Hai nơi gán: `supervise` cho chính nó, luồng tunnel cho tunnel vừa mở. Không đọc được giờ thì vẫn ghi PID, mã để rỗng, giờ 0, và báo ra stderr.
- Hai nơi xoá: `start` cho cầu nối nó vừa tắt, `stop` cho cả hai vai.

### 2.2. Ba kết luận

Một hàm phân loại dùng cho `start`, `stop` và luật từ chối của #1874. Xét theo thứ tự, dừng ở dòng đầu tiên khớp:

| # | Điều kiện | Kết luận |
|---|---|---|
| 1 | PID bằng 0, hoặc bằng chính tiến trình đang hỏi | `KhongCon` |
| 2 | Không có tiến trình. Windows: `ERROR_INVALID_PARAMETER`; Linux: `ENOENT` hoặc `ESRCH` | `KhongCon` |
| 3 | Đã thoát. Windows: `WaitForSingleObject(h, 0)` trả `WAIT_OBJECT_0`; Linux: trạng thái `Z` hoặc `X` | `KhongCon` |
| 4 | Windows, không mở được: tra PID trong bảng tiến trình (`CreateToolhelp32Snapshot`). Không có PID, hoặc tên chắc chắn khác | `KhongCon` |
| 5 | Không mở được mà dòng 4 không loại được, hoặc không đọc được giờ, `stat` hay `boot_id` | `KhongRo` |
| 6 | Có mã, và mã bằng mã thật | `CuaMinh` |
| 7 | Có mã, nhưng khác mã thật | `KhongCon` |
| 8 | Không có mã | theo §2.3 |

- Dòng 6 không xét tên: PID cùng giờ khởi động đã chỉ đúng một tiến trình, kể cả khi tệp `.exe` đã đổi tên.
- **Tên chắc chắn khác**: đọc được tên, không phân biệt hoa thường, và tên không bắt đầu bằng `devtunnel` (vai tunnel), hoặc không bắt đầu bằng `dkmt-hostd` và không phải `node`, `node.exe` (vai cầu nối). Tên chỉ dùng để loại trừ, không bao giờ để kết luận `CuaMinh`.
- Chỉ xin quyền đọc và chờ: `PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`.

### 2.3. Tệp cũ

Xét theo thứ tự:

1. `*StartFileTimeUtc` lớn hơn 0 và bằng đúng giờ thật ⇒ `CuaMinh`, kể cả `node`. Đây là tệp do bản PowerShell ghi. Trên Linux giờ thật luôn là 0 nên dòng này không bao giờ khớp.
2. Không đọc được đường dẫn chương trình ⇒ `KhongRo`.
3. Tên chắc chắn khác ⇒ `KhongCon`.
4. Đường dẫn là một nơi cài đã biết ⇒ `CuaMinh`. Vai cầu nối: `current_exe()`, `<skill>/scripts/dkmt-hostd` và `~/.dkmt/bin/dkmt-hostd` (thêm `.exe` trên Windows); không bao giờ có `node`. Vai tunnel: kết quả của `find_executable`.
5. Còn lại ⇒ `KhongRo`.

So đường dẫn: `canonicalize` cả hai vế rồi so bằng; vế nào lỗi thì coi là khác. Trên Windows `canonicalize` trả đường dẫn thật của hệ thống tệp, nên không tự xử lý chữ hoa, dấu gạch chéo hay tiền tố `\\?\`.

**Linux cắt đuôi ` (deleted)`** khỏi đường dẫn trước khi xét. `build-rust.sh` thay tệp chương trình bằng `mv -f`, nên cầu nối cũ còn chạy sẽ có đuôi ấy.

Dòng 4 yếu hơn mã khởi động. Rủi ro còn lại, chấp nhận: PID cũ bị cấp lại đúng cho một `dkmt-hostd` hay `devtunnel` khác chạy từ cùng bản cài. Chỉ xảy ra khi PID ấy chưa có mã; cầu nối hay tunnel do bản mới mở thì luôn có mã.

### 2.4. Tắt tiến trình

- Chỉ tắt khi `CuaMinh`. `KhongCon` là đã xong. `KhongRo` là lỗi với thông báo ở §2.6.
- Windows: mở một handle có thêm `PROCESS_TERMINATE`, phân loại lại trên chính handle ấy, `TerminateProcess`, rồi chờ trên cùng handle. Không dùng `taskkill`.
- Linux: phân loại lại ngay trước khi gửi `SIGKILL` bằng lời gọi hệ thống `kill`, không chạy chương trình nào để tắt. Khe giữa hai bước ấy còn lại; tài liệu ghi rõ.
- Kết quả tính theo việc chờ, không theo giá trị mà `TerminateProcess` hay `kill` trả về. Chờ tối đa 10 giây tới khi tiến trình thoát; zombie tính là đã thoát.
- Quá hạn, không đủ quyền, hoặc phân loại lại ra khác, là **lỗi** có số PID. Khi ấy PID, mã và giờ của vai ấy giữ nguyên, và lệnh gọi nó dừng theo §2.5.

### 2.5. Các lệnh

**Luật từ chối của #1874** (§2.4 ở đó): *còn chạy* đổi thành "kết luận khác `KhongCon`", cho cả hai vai và ở mọi vế của luật ấy.

**`start`**, thêm vào trình tự của #1874:

- Ngay sau khi đọc tệp, ở cả hai chế độ: phân loại cầu nối và tunnel. Vai nào `KhongRo` thì dừng với thông báo ở §2.6. Lúc này chưa gọi `devtunnel`, chưa tắt gì, chưa ghi gì.
- Chỉ dùng lại cầu nối khi đạt mọi điều kiện của #1874 **và** cầu nối là `CuaMinh` với mã khởi động có giá trị. Cầu nối từ tệp cũ vì thế được thay một lần; các lần sau dùng lại bình thường.
- Phải thay cầu nối thì theo đúng thứ tự:
  1. so danh tính host theo #1874;
  2. tắt theo §2.4. Lỗi thì dừng: không thử cổng, không sinh, không xoá gì;
  3. thử giữ cổng `127.0.0.1:<port>` tối đa 5 giây rồi thả. Cổng vẫn bị chiếm thì lỗi nêu số cổng, không sinh, và PID cũ còn trong tệp; người dùng tìm chương trình đang giữ cổng rồi xử lý;
  4. trong khoá: so danh tính host, xoá **cả ba** trường của cầu nối cũ nếu trên đĩa vẫn là PID ấy;
  5. sinh tiến trình nền.
- Không đụng tới tunnel. Tunnel đang chạy được tiến trình nền mới nhận lại như hiện nay.

**`stop`**: cầu nối trước, tunnel sau.

- Tắt cầu nối lỗi, kể cả vì `KhongRo`, thì dừng ngay: không đụng tunnel, tệp giữ nguyên, thoát mã khác 0.
- Xong cầu nối thì xoá cả ba trường của nó, lấy tunnel từ bản **vừa đọc lại**, rồi tắt theo §2.4.
- Tắt tunnel lỗi, kể cả vì `KhongRo`, thì giữ cả ba trường của tunnel, thoát mã khác 0; phần cầu nối đã xong vẫn được ghi.
- Chưa có tệp thì như #1874: thành công, không làm gì.

**`refresh-token`, `status`, và cách luồng tunnel nhận lại tunnel** giữ `is_ours` như hiện nay. `refresh-token` khi phải chạy lại `start` thì trả đúng lỗi của `start`.

`start` không sinh tiến trình nền khi thấy tunnel `KhongRo`, nên **`start` không tạo ra** một tunnel thứ hai cạnh tunnel không rõ. Những đường khác có thể tạo ra thì khai ở §4.

### 2.6. Thông báo khi không rõ

Nêu: vai, PID, tên chương trình nếu đọc được, đường dẫn tệp trạng thái, và hai cách xử lý:

- PID đúng là cầu nối hay tunnel cũ của máy này: tắt nó rồi chạy lại lệnh.
- PID là chương trình khác: **không tắt**; đặt `mcpPid` hoặc `tunnelPid` trong tệp ấy về 0 rồi chạy lại lệnh.

Không chứa token, `localSecret` hay địa chỉ tunnel.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Không thêm thư viện, nên `Cargo.toml` và `Cargo.lock` không đổi.

Dòng thêm theo `git diff --numstat` giữa bản thử của #1874 và bản thử của packet này (07:56Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| Mã: phân loại và lưu mã khởi động khoảng 150, Windows 150, Linux 75, thân các lệnh 59 | 434 |
| Ca, gồm sửa đồ giả và dữ liệu ca của #1874 | 517 |
| Tài liệu, ước lượng | 25 |
| Tổng (và xoá 55) | khoảng 975 |

**Thứ tự:** sau #1874. Chỉ cấp lease khi #1874 đã merge, base lấy từ master sau đó. Issue #1873 dự định sửa `bridge.rs`, không trùng tệp; nếu nó đổi Job Object ở tệp ấy thì đối chiếu lại dòng "Desktop Commander con" ở §4.

## 4. ngoai_pham_vi

**Để cho một packet khác.** Mở Issue cho nó: E2, chờ chủ kho. Nội dung: luồng tunnel, `status` và `refresh-token` dùng hàm phân loại ở §2.2 thay cho `is_ours`; ghi mã khởi động khi nhận lại tunnel từ tệp cũ; xử lý tunnel `KhongRo` khi tiến trình nền đang chạy. Tới lúc ấy còn các giới hạn có sẵn từ trước:

- PID tunnel cũ rơi đúng vào một `devtunnel` khác thì tiến trình nền tưởng tunnel của mình còn chạy và không mở tunnel; `status` vẫn báo `TunnelReady: true`. Cách xử lý: `stop` rồi `start`. `stop` không tắt `devtunnel` kia vì mã lệch.
- Tệp chương trình `devtunnel` bị đổi tên trong lúc tunnel đang chạy thì `is_ours` không nhận ra tunnel ấy nữa. Khi tiến trình nền khởi động lại, nó có thể mở thêm một tunnel.
- Tunnel nhận lại từ tệp cũ không có mã, nên `stop` nhận ra nó theo §2.3.

**Giới hạn khai thẳng:**

- **Tunnel vừa mở, chưa ghi PID.** Tiến trình nền mở `devtunnel` rồi mới ghi PID. `stop` hay `start` tắt tiến trình nền đúng khoảng ấy, bình thường rất ngắn, thì một `devtunnel` còn sống mà tệp không có PID của nó. `stop` không thấy nó; tiến trình nền mới có thể mở thêm một tunnel nữa. Cách kiểm sau `stop`: Windows `Get-Process devtunnel -ErrorAction SilentlyContinue | Select-Object Id,Path,StartTime`; Linux `pgrep -af 'devtunnel host'`. Còn dòng nào là tunnel của máy này thì tắt bằng tay. Tài liệu ghi cách này.
- **Desktop Commander con.** Trên Windows, cầu nối Rust chết thì Job Object có sẵn trong `bridge.rs` dọn con. Khi tắt cầu nối `node` cũ, hoặc tắt cầu nối trên Linux, tiến trình con có thể còn lại. Tài liệu ghi cách kiểm.
- Linux, tệp cũ, PID rơi vào tiến trình của người dùng khác: không đọc được đường dẫn nên là `KhongRo`, xử lý theo §2.6.

**Không làm:**

- Ghi tệp trạng thái đồng thời: #1874.
- Bản PowerShell: không sửa. Khi có `dkmt-hostd.exe` nó chỉ gọi chương trình này. Khi bị ép chạy bằng `DKMT_FORCE_PS_HOST=1`, `stop` của nó không nhận ra cầu nối Rust nhưng vẫn đặt PID về 0. Tài liệu ghi: không trộn hai bản.
- Dọn tệp trạng thái thứ hai đã cũ trên ASUS.
- Cài bản mới lên ASUS và DESKTOP: E4, bước riêng, từng máy một. Thứ tự lúc cài: `stop` bằng bản cũ, thay tệp, rồi `start`, trong một script. Đổi tên `.exe` khi cầu nối cũ còn chạy với tệp cũ thì `start` báo `KhongRo`.
- Khe giữa lúc kiểm chữ ký và lúc chạy `devtunnel.exe`: phần B của #1867.
- Đưa test Rust vào CI: đề xuất packet riêng.

## 5. muc_tieu

1. Không tắt tiến trình không phải của mình (tệp 1).
2. Vẫn tắt và thay được cầu nối, tunnel của mình, kể cả từ tệp trạng thái cũ (tệp 1).
3. Không chứng minh được, hoặc không tắt được, thì báo rõ, không mất PID; và máy vẫn khởi động lại được sau khi PID cũ rơi vào tiến trình hệ thống (tệp 1).
4. Tài liệu nói đúng hành vi, cách xử lý bằng tay và các giới hạn (tệp 2).

## 6. nghiem_thu

### 6.1. Cách dựng ca

Ca nằm trong `mod tests` của supervisor, dùng chỗ thay được của #1874. Chỗ ấy thêm ba việc: nhìn một PID, liệt kê nơi cài đã biết, tắt một tiến trình (trả thành công hoặc lỗi; phép kiểm lại nằm trong một hàm mà cả bản thật lẫn ca tiến trình thật cùng gọi); và bỏ việc tắt theo tên cũ. Bước kiểm cổng của `start` giữ cổng qua chính chỗ giữ cổng của #1874.

Phần đo được mà không cần tiến trình thật thì tách thành hàm nhận tham số: phép kết luận nhận điều đã nhìn thấy và danh sách nơi cài; hàm lập danh sách nơi cài nhận thư mục skill và thư mục nhà; hàm đọc `/proc` của Linux nhận thư mục gốc; hai hàm nhỏ của Windows nhận mã lỗi khi mở, và kết quả nhìn khi không mở được để tắt.

**Cô lập của ca mới**, như §6.1 của đặc tả #1874: không gọi mạng, không đổi biến môi trường, không chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ, không giữ và không thử cổng cố định nào. "Cổng bị chiếm" do đồ giả trả lỗi. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ. Ca có sẵn của base giữ nguyên. Các điều "không đỏ vì lý do ngoài mã" ở đó cũng áp cho ca của packet này.

**Trạng thái đầu vào.** Trước lệnh được đo, cả ba trường của mỗi vai khác trống: PID thật của đồ giả, mã hợp lệ, giờ khác 0 và khác giờ thật, kể cả trên Linux. Ca nào cần một trường trống (tệp cũ) thì chỉ trống đúng trường ấy. Ca so **giá trị thô** của ba trường trên đĩa; không so qua hàm đọc danh tính, vì hàm ấy coi mã không khớp PID là không có mã và sẽ che một mã bị bỏ sót.

**Tiến trình thử:** chép chính tệp test sang thư mục tạm với tên `dkmt-hostd`, `devtunnel` hoặc `node`, rồi chạy nó với một ca `#[ignore]` chỉ ngủ. Hai điều phải làm, vì bản thử đã đỏ chập chờn khi thiếu:

- đợi tới khi đọc đúng đường dẫn mới đo; Linux báo "tệp đang bận" lúc chạy thì thử lại;
- khi kiểm một tiến trình đã chết, chờ tối đa 2 giây. Linux có thể báo luồng chính đã thoát trước khi cả tiến trình thoát xong.

Mỗi ca tự tắt tiến trình mình mở, kể cả khi ca đỏ. Ngoài các tiến trình ấy, ca chỉ được **nhìn** PID của chính tiến trình test; ca không gửi lệnh tắt tới một PID có thể đã thuộc về tiến trình khác.

### 6.2. Bảng quy tắc × nơi áp dụng

Mỗi ô nêu ca kiểm; đột biến ghi ở §6.4. Ô "—" là không áp dụng. Nơi nào có dòng mã riêng thì có đột biến riêng ở đúng dòng ấy, cho từng trường và từng vai. Các ô gọi chung một hàm phân loại hoặc hàm tắt thì đột biến nằm ở hàm chung, và ca vẫn chạy qua từng ô.

| Quy tắc | `start`, cầu nối | `start`, tunnel | `stop`, cầu nối | `stop`, tunnel |
|---|---|---|---|---|
| `KhongRo` thì dừng, không đổi gì của vai ấy | T4 lúc đầu, T6 lúc tắt | T4 | T5 | T5 |
| Tắt lỗi thì dừng, giữ cả ba trường | T6 | — | T5 | T5 |
| Mã lệch thì không tắt, coi như đã xong | T6 | T8 | T1, T5 | T1, T5 |
| Mã khớp thì tắt được | T6 | không bao giờ tắt: T6 | T1, T5 | T1, T5 |
| Xoá cả ba trường sau khi tắt, trong một lần ghi | T6, T7 | — | T5, T7 | T5, T7 |
| Nơi khác vừa ghi tiến trình mới thì giữ cả ba trường của nó | T7 | — | T7 | T7 |
| Luật từ chối dùng kết luận mới | T8 | T8 | — | — |

| Quy tắc | `supervise` ghi chính nó | Luồng tunnel ghi con |
|---|---|---|
| Ghi cả ba trường, trong một lần ghi | T7 | T7 |
| Không đọc được giờ: PID có, mã rỗng, giờ 0, có cảnh báo | T7 | T7 |

| Quy tắc | Windows | Linux |
|---|---|---|
| Không có tiến trình ⇒ `KhongCon` | mã lỗi 87: T9 | `ENOENT`, `ESRCH`: T2 |
| Đã thoát mà cha chưa thu hồi ⇒ `KhongCon` | T2 | trạng thái `Z`, `X`: T2 |
| Không mở được | tra bảng tiến trình: T3, T9 | — |
| Không đọc được giờ ⇒ `KhongRo` | T9 | `stat` hỏng hay không đọc được, thiếu `boot_id`: T2 |
| Đọc đúng mã thật | T7 | T2, T7 |
| Hai tên của một tệp ⇒ bằng nhau | chữ hoa và `/`; `..`; tiền tố `\\?\`: T3 | liên kết; `..`: T3 |
| Đuôi ` (deleted)` | — | T1, T2 |
| Kiểm lại ngay trước khi tắt | T1, T2 | T1, T2 |
| Tắt bằng lời gọi hệ thống, theo việc chờ | tiến trình tự thoát trước khi bị tắt ⇒ thành công: T2 | chờ thật, tín hiệu 9: T2 |
| Quá hạn ⇒ lỗi | T2 | T2 |
| Không đủ quyền tắt ⇒ lỗi | T9 | như quá hạn: T2 |

### 6.3. Các câu còn lại của §2

| Câu | Ca |
|---|---|
| §2.1: dạng của mã, `)` cuối cùng; PID hay tiền tố không khớp là không có mã | T2, T7; T3 dòng 24, 25 |
| §2.1: tên hai trường, tệp thiếu hai trường vẫn đọc được | T7 |
| §2.2: từng dòng của bảng; dòng 6 không xét tên và không xét giờ; tên loại trừ không phân biệt hoa thường | T1, T3; dòng 2 tới 4 thêm T2, T9 |
| §2.2: chỉ xin quyền đọc và chờ khi nhìn; §2.4: một handle từ lúc kiểm lại tới lúc chờ | T10 |
| §2.3: từng dòng, đúng thứ tự; từng nơi cài đã biết; so đường dẫn | T3 |
| §2.4: hạn 10 giây; lỗi có số PID | T2; T5, T6 |
| §2.5 `start`: kiểm hai vai ở hai chế độ trước mọi việc khác | T4 |
| §2.5 `start`: chỉ dùng lại cầu nối `CuaMinh` có mã; năm bước đúng thứ tự; hạn giữ cổng 5 giây rồi thả; không đụng tunnel | T6; bước 1 và 4 thêm G7 |
| §2.5 `stop`: cầu nối trước, đọc lại rồi mới lấy tunnel; phần đã xong vẫn được ghi; chưa có tệp | T5 và G11; T5; G4 |
| §2.5: `refresh-token` trả đúng lỗi của `start` | T4 |
| §2.5: `refresh-token`, `status`, luồng tunnel giữ `is_ours` | không sửa mã; ca có sẵn của #1874 |
| §2.6: từng thành phần của thông báo, và ba thứ không được có | T4 |

### 6.4. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1,2 | Tiến trình thật, cả hai vai. Mã cùng PID nhưng lệch giờ ⇒ `stop` thành công, tiến trình **vẫn sống**, PID về 0. Tệp cũ, đúng tên, nơi lạ ⇒ `stop` lỗi, tiến trình sống, PID còn. Ở cả hai trạng thái ấy, gọi thẳng hàm tắt ⇒ lỗi, tiến trình sống. Tệp cũ, nơi đã biết ⇒ `CuaMinh`. Mã khớp, tệp chương trình đã đổi tên thành tên khác hẳn ⇒ `stop` tắt được, cả ba trường trống. Linux, tệp cũ: xoá tệp chương trình đang chạy ⇒ `KhongRo`; đặt tệp mới vào đúng chỗ ấy ⇒ `CuaMinh` | Xét tên khi mã khớp; không tắt; kiểm lại mà nhận cả `KhongRo`; kiểm lại mà nhận cả `KhongCon`; bỏ cắt đuôi ` (deleted)` |
| T2 · 1,2,3 | Hàm tắt thật; hạn là đúng 10 giây. Tắt xong trả về sớm hơn hạn dù cha chưa thu hồi, và nhìn lại là đã thoát. Tắt lần hai, khi cha chưa thu hồi ⇒ thành công. Linux: tiến trình thoát vì tín hiệu 9. Windows: tiến trình tự thoát sau bước kiểm lại, nên `TerminateProcess` lỗi ⇒ vẫn thành công. Phép kiểm trả "không phải của mình" ⇒ lỗi, tiến trình sống. Phần chờ là hàm riêng: hết hạn mà tiến trình còn sống ⇒ lỗi. Linux, trên một thư mục `/proc` dựng sẵn: thiếu `boot_id` ⇒ không rõ; không có PID ⇒ không còn; `stat` không đọc được hay cụt ⇒ không rõ; tên `a) b) c` ⇒ đúng trường 22 và đúng cả chuỗi mã; `Z`, `X` ⇒ không còn; đường dẫn có đuôi ` (deleted)` ⇒ đã cắt. Mã lỗi 2 và 3 ⇒ không còn, 13 ⇒ không | Hạn 3 giây; `SIGTERM`; tin giá trị trả về của `TerminateProcess`; bỏ xét zombie; bỏ `WAIT_OBJECT_0`; bỏ `X`; tìm dấu `)` đầu tiên; bỏ kiểm lại; không chờ; quá hạn vẫn báo xong; coi là đã chết khi thiếu `boot_id`, khi không đọc được `stat`, khi `stat` cụt (ba đột biến); bỏ `ENOENT`; bỏ `ESRCH`; mã thiếu `boot_id`; bỏ cắt đuôi |
| T3 · 1,2,3 | Bảng phân loại dưới đây, 26 dòng, mỗi dòng xét cho **cả hai** vai. Thêm, cho cả hai vai: PID 0 và PID của chính mình ⇒ `KhongCon`. Nơi cài của vai cầu nối là đúng ba nơi ở §2.3, kiểm từng nơi; của vai tunnel là `devtunnel` trong thư mục nhà thử. So đường dẫn trong thư mục tên `Quốc hội`: đường vòng `..`, và dạng `canonicalize` trả về ⇒ bằng nhau trên cả hai nền; Windows thêm chữ hoa toàn bộ với dấu `/`; Linux thêm liên kết. Hai tệp khác nhau, hoặc hai đường dẫn không tồn tại ⇒ khác. Không ca nào tạo liên kết trên Windows, nên không cần quyền quản trị hay Developer Mode | Xem dưới bảng phân loại |
| T4 · 3 | `start` với một vai `KhongRo`, vai kia `CuaMinh`, ở cả hai chế độ. Mỗi vai ba kiểu không rõ: tên đúng ở nơi lạ; không đọc được đường dẫn; Windows không mở được nhưng bảng tiến trình có tên đúng. Kết quả ⇒ lỗi, byte không đổi, 0 lời gọi ra ngoài. Thông báo có vai, PID, tên chương trình (hoặc "không biết" khi không đọc được), đường dẫn tệp, đúng tên trường của vai, đủ hai cách xử lý; không có token, `localSecret`, địa chỉ. `refresh-token` khi cầu nối không khoẻ ⇒ đúng thông báo ấy | Bỏ kiểm; chỉ kiểm cầu nối; chỉ kiểm tunnel; chỉ kiểm ở devtunnel; chỉ kiểm ở `direct`; kiểm sau khi đã ghi; bỏ từng thành phần: vai, PID, tên, đường dẫn, tên trường, cách 1, cách 2; không dùng tên từ bảng tiến trình; `refresh-token` nuốt lỗi |
| T5 · 3 | `stop`, mỗi vai lần lượt ở bốn trạng thái, vai kia là `CuaMinh`. Tắt được, hoặc mã lệch ⇒ thành công, cả ba trường của hai vai trống; mã lệch thì không tắt. Tắt lỗi, hoặc `KhongRo` ⇒ lỗi có số PID, cả ba trường của vai ấy còn nguyên. Vai lỗi là cầu nối ⇒ tunnel không bị tắt, cả ba trường của nó còn. Vai lỗi là tunnel ⇒ cầu nối đã tắt, cả ba trường của nó trống | Bỏ qua `KhongRo`, từng vai; bỏ qua lỗi tắt, từng vai; mã lệch vẫn tắt; lỗi thiếu PID; tắt tunnel trước; chưa ghi phần cầu nối đã xong. G11 của #1874 bắt thêm: không đọc lại tunnel |
| T6 · 2,3 | `start`, bảy trạng thái của cầu nối theo bảng dưới. Ở mọi dòng: tunnel không bị tắt và còn nguyên cả ba trường. Lúc sinh: trên đĩa cả ba trường của cầu nối đã trống, và cổng vừa thử đã thả. Hạn giữ cổng thật là 5 giây | Xem dưới bảng `start` |
| T7 · 2 | Năm nơi: `supervise` ghi, luồng tunnel ghi, `start` xoá, `stop` xoá cầu nối, `stop` xoá tunnel. Hai nơi ghi: đọc được giờ ⇒ cả ba trường là giá trị mới; không đọc được ⇒ PID mới, mã rỗng, giờ 0, một cảnh báo có số PID. Ba nơi xoá ⇒ cả ba trường trống; nơi khác ghi bộ ba mới trong lúc tắt ⇒ bộ ba ấy còn nguyên. Ở mọi lần ghi, đĩa chỉ có bộ ba cũ, bộ ba mới, hoặc bộ ba của nơi khác, không bao giờ lẫn. Mã thật của chính tiến trình test: Linux khớp `/proc/self/stat` và `boot_id`, giờ 0; Windows là `windows:<pid>:<giờ>`, giờ trong vòng một ngày trước lúc đo. Tệp có đúng hai tên trường; tệp thiếu hai trường ấy vẫn đọc được | Ở **từng** nơi trong năm nơi: sót PID, sót mã, sót giờ, tách thành hai lần ghi (20). Ở từng nơi xoá: xoá vô điều kiện PID, mã, giờ (9). Bỏ cảnh báo; sai tên từng trường; lấy sai mốc giờ trên Windows |
| T8 · 1,3 | Đổi `tunnelId`. Từng vai thành `KhongRo` trong lúc xin token ⇒ từ chối, `tunnelId` cũ còn, không sinh. Cả hai PID đã sang chương trình khác (mã lệch) dù đúng tên ⇒ cho đổi, sinh một, không tắt gì | Cho **từng** vai: không xét vai ấy; chỉ từ chối khi `CuaMinh`; xét theo tên |
| T9 · 1,2,3 | Chỉ Windows. Tra bảng tiến trình theo PID của tiến trình thử ⇒ đúng `devtunnel.exe`; nó thoát và mọi handle đã đóng ⇒ bảng không có PID. Mã lỗi khi mở: 87 ⇒ không còn; 5 ⇒ dùng kết quả tra bảng. Handle không đọc được giờ ⇒ không rõ. Không mở được để tắt: không còn ⇒ thành công, bị từ chối ⇒ lỗi | Mã lỗi 87 không được coi là không còn; đọc sai trường của bảng; bỏ qua bảng; coi không đọc được giờ là đã chết; coi bị từ chối là đã tắt xong |
| T10 · 1,4 | Quét tĩnh theo §6.5. `references/devtunnel.md` nêu đủ: ba kết luận; hai cách xử lý ở §2.6; khe trên Linux; cửa sổ tunnel chưa ghi PID và lệnh kiểm; Desktop Commander con; thứ tự `stop`, thay tệp, `start` khi cập nhật; không trộn với bản PowerShell. Reviewer đọc từng câu đối chiếu mã | Trả lại `TASKKILL.EXE`; thay lời gọi `kill` bằng chạy `/bin/kill`, hoặc bằng `sh -c`; xin quyền tắt khi chỉ nhìn; mở lại handle trước khi chờ; xoá từng câu tài liệu |
| T11 · 1,2,3 | Mọi ca của base, trong đó có ca của #1874, và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

**Bảng phân loại của T3.** Cột "mã" và "giờ" là giá trị lưu trong tệp. Tên không ghi nơi cài thì ở nơi lạ.

| # | Mã | Giờ | Nhìn thấy | Vai cầu nối | Vai tunnel |
|---|---|---|---|---|---|
| 1 | đúng PID | có | không có tiến trình | `KhongCon` | `KhongCon` |
| 2 | không | có | không rõ | `KhongRo` | `KhongRo` |
| 3 | đúng PID | có | không rõ | `KhongRo` | `KhongRo` |
| 4 | đúng PID | có | không mở được, bảng tiến trình lỗi | `KhongRo` | `KhongRo` |
| 5 | đúng PID | có | không mở được, bảng không có PID | `KhongCon` | `KhongCon` |
| 6 | đúng PID | có | không mở được, bảng ghi `svchost.exe` | `KhongCon` | `KhongCon` |
| 7 | không | có | không mở được, bảng ghi `DKMT-hostd.exe` | `KhongRo` | `KhongCon` |
| 8 | không | có | không mở được, bảng ghi `Node.exe` | `KhongRo` | `KhongCon` |
| 9 | không | có | không mở được, bảng ghi `DevTunnel.exe` | `KhongCon` | `KhongRo` |
| 10 | đúng PID | lệch | mã khớp, không đọc được đường dẫn | `CuaMinh` | `CuaMinh` |
| 11 | đúng PID | khớp | mã lệch giờ khởi động, đường dẫn là nơi cài cầu nối | `KhongCon` | `KhongCon` |
| 12 | đúng PID | khớp | Linux: chỉ lệch `boot_id`; Windows: lệch giờ. Đường dẫn là nơi cài tunnel | `KhongCon` | `KhongCon` |
| 13 | không | khớp | không đọc được đường dẫn | `CuaMinh` | `CuaMinh` |
| 14 | không | khớp | `node` | `CuaMinh` | `CuaMinh` |
| 15 | không | khớp | `node.exe` | `CuaMinh` | `CuaMinh` |
| 16 | không | lệch | nơi cài cầu nối đã biết | `CuaMinh` | `KhongCon` |
| 17 | không | lệch | nơi cài tunnel đã biết | `KhongCon` | `CuaMinh` |
| 18 | không | 0, giờ thật 0 | `node` | `KhongRo` | `KhongCon` |
| 19 | không | -1, giờ thật -1 | `node.exe` | `KhongRo` | `KhongCon` |
| 20 | không | lệch | `node-helper.exe` | `KhongCon` | `KhongCon` |
| 21 | không | lệch | `dkmt-hostd.exe.old`, nơi lạ | `KhongRo` | `KhongCon` |
| 22 | không | lệch | `devtunnel.exe.old`, nơi lạ | `KhongCon` | `KhongRo` |
| 23 | không | lệch | không đọc được đường dẫn | `KhongRo` | `KhongRo` |
| 24 | đúng nền, mang PID khác | lệch | mã thật trùng chuỗi ấy, không đọc được đường dẫn | `KhongRo` | `KhongRo` |
| 25 | sai tiền tố nền | lệch | mã thật trùng chuỗi ấy, không đọc được đường dẫn | `KhongRo` | `KhongRo` |
| 26 | không | lệch | `svchost.exe` | `KhongCon` | `KhongCon` |

Đột biến của T3, mỗi cái chạy riêng:

- **Bảng §2.2:** bỏ PID 0; bỏ chính mình; bảng không có PID mà không loại; bỏ tra tên trong bảng; không mở được coi là đã chết; bỏ so mã; so mã mà bỏ `boot_id`; mã khớp mà vẫn đòi giờ khớp; bỏ so PID trong mã; bỏ so tiền tố; đọc nhầm mã của vai kia, giờ của vai kia, từng vai.
- **Tên loại trừ:** bỏ `node`; bỏ `node.exe`; coi `node` là tiền tố; đòi tên cầu nối bằng đúng; đòi tên tunnel bằng đúng; phân biệt hoa thường, từng vai; tên khác coi là `KhongRo`.
- **§2.3:** bỏ dòng 1; loại `node` khỏi dòng 1; nhận giờ 0; nhận giờ âm; xét tên trước giờ; không đọc được đường dẫn coi là tên khác; so tên thay cho đường dẫn; bỏ nơi cài đã biết; bỏ từng nơi trong bốn nơi; thêm `node` vào nơi cài; so chuỗi thay cho `canonicalize` (chạy trên cả hai nền).

**Bảng `start` của T6.**

| Cầu nối | `/health` | Lệnh | Tắt | Thử cổng | Sinh | Ba trường của cầu nối |
|---|---|---|---|---|---|---|
| mã khớp | khoẻ | thành công | 0 | không | 0 | giữ nguyên |
| mã khớp, giờ khác 0 | không khoẻ | thành công | 1 | có | 1 | cả ba trống |
| tệp cũ, `CuaMinh` theo giờ | khoẻ | thành công | 1 | có | 1 | cả ba trống |
| mã lệch, giờ khác 0 | khoẻ | thành công | 0 | có | 1 | cả ba trống |
| mã khớp, tắt lỗi | không khoẻ | lỗi có số PID | 1 | không | 0 | giữ nguyên |
| thành `KhongRo` sau bước kiểm đầu | không khoẻ | lỗi có số PID | 0 | không | 0 | giữ nguyên |
| mã lệch, cổng bị chiếm | khoẻ | lỗi có số cổng | 0 | có | 0 | giữ nguyên |

Đột biến của T6, mỗi cái chạy riêng: bước 4 sót mã; bước 4 sót giờ; hàm xoá chung sót mã; dùng lại khi chưa có mã; dùng lại khi không phải của mình; bỏ qua lỗi tắt; `KhongRo` lúc tắt coi là xong; bỏ thử cổng; hạn giữ cổng 1 giây; giữ cổng tới khi sinh; xoá PID trước khi thử cổng; sinh trước khi xoá; `start` tắt tunnel.

T1–T8 chạy trên cả hai nền, trừ nhánh ghi rõ một nền. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Đột biến của phần riêng một nền chạy trên nền ấy. Ca của #1874 giữ nguyên phép so; chỉ dữ liệu và đồ giả được bổ sung mã khởi động. Hai nơi so danh tính host nằm sát việc tắt và sinh cầu nối (nơi 3 và 4 ở §2.3 của #1874) bị sửa mã ở packet này, nên tám đột biến của hai nơi ấy chạy lại; G7 phải bắt đủ. Packet này cũng thay dòng gán và xoá PID, nên thêm sáu đột biến mà ca của #1874 phải bắt. G8: lúc xoá danh tính thì xoá luôn `connectToken`, hoặc luôn `url`; `supervise` xoá luôn `connectToken`, hoặc luôn `url`; luồng tunnel xoá luôn `connectToken`. G11: `stop` so danh tính host.

### 6.5. Quét tĩnh của T10

Lệnh, chỉ xét phần mã trước ca, và luôn không phân biệt hoa thường: `sed '/^mod tests {/,$d' <supervisor> | rg -ni '<mẫu>'`. Đơn vị là dòng khớp. Cả ba cột đo 07:59Z 24-12-2026.

| Mẫu | Master `d6177c9` | Bản thử của #1874 | Sau packet này | Dòng được phép |
|---|---|---|---|---|
| `taskkill` | 1 | 1 | 0 | không có |
| `Command::new\(` | 9 | 8 | 6 | `devtunnel` qua `run_with_timeout`; `whoami`; `icacls.exe`; Python đẩy đám mây; `supervise`; `devtunnel host`. Danh sách này đóng |
| `fn kill\(pid: i32` | 0 | 0 | 1 | khai báo lời gọi hệ thống |
| `unsafe \{ kill\(pid` | 0 | 0 | 1 | lời gọi trong hàm tắt của Linux |
| `TerminateProcess\(` | 0 | 0 | 2 | khai báo; lời gọi trong hàm tắt của Windows |
| `WaitForSingleObject\(` | 0 | 0 | 3 | khai báo; hỏi đã thoát chưa; chờ sau khi tắt |
| `\bPROCESS_TERMINATE\b` | 0 | 0 | 2 | hằng số; lời mở trong hàm tắt |
| `\bopen\(pid, ` | 0 | 0 | 3 | hàm nhìn; hàm tắt, đúng một lần; hàm chờ chỉ dành cho ca |

Không dùng mẫu `fn kill\(` trần, vì #1874 có hàm cùng tên trên tay cầm của tunnel. Danh sách đóng của `Command::new\(` chặn mọi cách tắt bằng chương trình ngoài, dù viết tên nào: người soạn đã thử cả năm đột biến mã trong cột đột biến của T10, cả năm đều làm phép đếm lệch (06:26Z 24-12-2026).

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương cho **từng** nền, là sáu mẫu cuối (hai mẫu `kill` cho Linux, bốn mẫu sau cho Windows); (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

### 6.6. Chạy trên Windows và nghiệm thu cuối

Dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Cách này đã dùng được cho các bản thử trước của cùng bộ ca.

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang phục vụ:** bản `dkmt-hostd.exe`, thư mục cấu hình, tệp trạng thái và cổng riêng, chế độ `direct`. (1) `start` ⇒ khoẻ, tệp có mã. (2) Sửa tệp thành dạng cũ: bỏ mã, giờ lệch ⇒ `start` thay cầu nối, PID mới, tệp có mã. (3) `start` lần nữa ⇒ PID không đổi. (4) `stop` ⇒ cổng trống. (5) Trong tệp ấy đặt `mcpPid` bằng PID của `csrss.exe`, không mã ⇒ `start` khoẻ; rồi `stop`. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 951 dòng theo `git diff --numstat`, cộng khoảng 25 dòng tài liệu; chừa thêm cho phần sửa khi chạy thật trên Windows. Hơn nửa là ca kiểm thử. r1 xin 930; tăng vì S11 đòi ca cho từng trường, từng vai; phần mã chỉ thêm 2 dòng. Tách tiếp thì `start` và `stop` dùng hai phép nhận diện khác nhau trên cùng một tệp.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 2 tệp, 1030 dòng thêm.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4, tính cả §10. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.
- E4: phép thử buộc phải dừng cầu nối đang phục vụ của ASUS hay DESKTOP; kèm lệnh chính xác, máy đích, cách hoàn tác.

## 9. pham_vi_e

Chạm E4: chương trình giữ đường điều khiển máy thật. Không chạm E5: không sửa cổng hay thẩm quyền nào. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

Từ packet `dkmt-hostd-danh-tinh-tien-trinh` (#1867), đếm theo `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/`. Theo `ADR-0069` Q3 mục 2, mỗi lớp dưới đây được tính là đã xuất hiện **đúng hai lần** trong packet này.

| `class_slug` | Số lượt ở packet cũ | Tính ở đây | Số lượt ở packet này |
|---|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 4 | 2 | 1 (r1, lượt 1) |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 | 2 | 0 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 | 2 | 0 |

Vì thế mỗi lần một lớp ấy xuất hiện lại đều cần mục sổ `xet_lai_cach_lam` mới, và lần thứ ba ở packet này là dừng cứng.

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; suy từ đọc mã và từ giờ lưu sai.
- Trên ASUS chưa chạy gì. Kết quả trên DESKTOP: xem §1. Nghiệm thu cuối ở §6.6 chưa chạy.
- Lần G2 đỏ kèm ở §1 chưa rõ nguyên nhân. Chạy lại bản đúng: riêng G2 đỏ 0/47, cả bộ đỏ 0/16. Phân tích, phần đã sửa trong ca và kết quả ép tình huống trên DESKTOP (không lặp lại được): §11 của đặc tả #1874.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm (02:21Z 24-12-2026). Đo trước khi cài. Nếu ngoài các nơi cài đã biết thì `start` báo `KhongRo` và cần dừng cầu nối cũ bằng tay.
- Độ dài cửa sổ "tunnel vừa mở, chưa ghi PID" trên máy thật.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'`, lúc 05:28Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

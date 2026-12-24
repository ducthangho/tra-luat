tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-2 r3 — Chỉ tắt tiến trình khi chứng minh được là của mình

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

**r3 khác r2** chỉ ở phần nghiệm thu, vì lượt review 2 vẫn thấy S11 (P2). Hợp đồng §2, mục tiêu và write_set không đổi: người soạn đã thử viết sai từng câu §2 trên bản thử mà không tìm ra lỗi nào ở hợp đồng.

- **T3** có 35 dòng. Trở lại là tệp đúng tên cài đặt nhưng nằm ở thư mục khác (dòng 20, 21). Tám dòng đầu xét cả khi có mã lẫn khi không có mã.
- **T6** có 11 dòng, mỗi dòng chạy ở hai chế độ, có dòng "cổng bận lúc đầu rồi trống trước hạn".
- **T12 mới** giữ lời hứa `status`, `refresh-token` và luồng tunnel còn dùng `is_ours`, bằng dữ liệu mà `is_ours` và phép phân loại mới cho kết quả khác nhau.
- T1, T2, T4, T5, T8, T9 thêm vế; §6.5 thêm bốn mẫu quét.
- Đột biến nay gồm cả dạng khó thấy: chỉ sai ở một vai, một chế độ, một nền, hay chỉ khi có mã.
- Mỗi câu của §2 ở §6.3 nêu tên ca. Câu nào chưa có ca chạy được thì ghi ở §11.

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

- Linux: 44/44 ca đạt, 10 lần liền, có tắt tiến trình thật do ca mở, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (09:43Z). Chạy thêm 60 lượt với 16 luồng: đạt hết.
- 246 đột biến chạy được trên Linux đều làm đúng ca đích đỏ, ở đúng phép so (09:42Z). Trong đó 101 cái mới ở r3; thử trên bản thử của r2 thì 74 cái không bị ca đích nào bắt, tức bộ ca của r2 thật sự thiếu.
- 194 đột biến của #1874 chạy lại trên bản thử này: 177 cái vẫn bị bắt (09:44Z). 17 cái còn lại nhắm vào dòng mà packet này thay: 16 cái có đột biến tương ứng ở trên. Cái thứ 17, "dùng lại cầu nối dù danh tính vừa đổi", nay không đổi kết quả: danh tính chỉ đổi được khi cầu nối là `KhongCon`, còn dùng lại đòi `CuaMinh`. Điều kiện ấy của #1874 vẫn giữ trong mã.
- Bản phát hành dựng được cho cả hai nền, không cảnh báo mới (09:43Z).
- **Windows thật (DESKTOP): ĐANG CHỜ.** Tệp test của r3 đã dựng, SHA-256 sau khi bỏ ký hiệu gỡ lỗi: `721e8fec884e7ba9c803ca95550e520267ed3e1e61697579fcc9563901330d02`. Phải đạt 46/46 ca, 3 lần liền; 24 đột biến riêng của Windows phải làm đúng ca đích đỏ; cầu nối đang phục vụ giữ nguyên PID.
- Bản thử của r2 đã đạt trên DESKTOP (08:10Z tới 08:11Z): 45/45 ca, 3 lần liền; mười hai đột biến riêng của Windows làm đúng ca đích đỏ. Ở một bản thử trước nữa, ca G2 của #1874 đỏ kèm một lần dưới một đột biến không đụng tới khoá: xem §11.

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

Dòng thêm theo `git diff --numstat` giữa bản thử của #1874 và bản thử của packet này (09:44Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| Mã: phân loại và lưu mã khởi động khoảng 150, Windows 162, Linux 85, thân các lệnh 60 | 457 |
| Ca, gồm sửa đồ giả và dữ liệu ca của #1874 | 693 |
| Tài liệu, ước lượng | 25 |
| Tổng (và xoá 57) | khoảng 1175 |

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

Phần đo được mà không cần tiến trình thật thì tách thành hàm nhận tham số: phép kết luận nhận điều đã nhìn thấy và danh sách nơi cài; hàm lập danh sách nơi cài nhận thư mục skill và thư mục nhà; hàm đọc `/proc` của Linux nhận thư mục gốc; phép chờ của Linux nhận hàm nhìn; hàm tắt nhận phép gửi lệnh tắt; ba hàm nhỏ của Windows nhận mã lỗi khi mở, mã lỗi khi duyệt bảng tiến trình, và kết quả nhìn khi không mở được để tắt.

**Đồ giả** trả nơi cài theo đúng vai được hỏi, ghi lại mỗi lần hỏi hạn chung của #1874 để giữ cổng, và ở ca có tiến trình thật thì gọi `is_ours` thật. Ca T1, T3, T6 và T12 gọi thẳng cả phần chạm máy thật, để một chỗ nối sai không nấp sau đồ giả. Lệnh tắt thật chỉ nhắm tiến trình ca vừa mở. Một ca có sẵn của base đổi `DKMT_SKILL_DIR` trong chốc lát, nên phép so nơi cài ở T3 phải nhìn lại tới khi khớp, tối đa 200 lần: thiếu chỗ này, bản thử đã đỏ 1 lần trong 60 lượt.

**Cô lập của ca mới**, như §6.1 của đặc tả #1874: không gọi mạng, không đổi biến môi trường, không chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ, không giữ và không thử cổng cố định nào. "Cổng bị chiếm" do đồ giả trả lỗi; đồ giả không ngủ giữa hai lần thử. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ. Ca có sẵn của base giữ nguyên. Các điều "không đỏ vì lý do ngoài mã" ở đó cũng áp cho ca của packet này.

**Trạng thái đầu vào.** Trước lệnh được đo, cả ba trường của mỗi vai khác trống: PID thật của đồ giả, mã hợp lệ, giờ khác 0 và khác giờ thật, kể cả trên Linux. Ca nào cần một trường trống (tệp cũ) thì chỉ trống đúng trường ấy. Ca so **giá trị thô** của ba trường trên đĩa; không so qua hàm đọc danh tính, vì hàm ấy coi mã không khớp PID là không có mã và sẽ che một mã bị bỏ sót.

**Tiến trình thử:** chép chính tệp test sang thư mục tạm với tên `dkmt-hostd`, `devtunnel` hoặc `node`, rồi chạy nó với một ca `#[ignore]` chỉ ngủ. Hai điều phải làm, vì bản thử đã đỏ chập chờn khi thiếu:

- đợi tới khi đọc đúng đường dẫn mới đo; Linux báo "tệp đang bận" lúc chạy thì thử lại;
- khi kiểm một tiến trình đã chết, chờ tối đa 2 giây. Linux có thể báo luồng chính đã thoát trước khi cả tiến trình thoát xong.

Mỗi ca tự tắt tiến trình mình mở, kể cả khi ca đỏ. Ngoài các tiến trình ấy, ca chỉ được **nhìn** PID của chính tiến trình test, và một số PID không bao giờ được cấp; ca không gửi lệnh tắt tới một PID có thể đã thuộc về tiến trình khác.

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
| Luật từ chối dùng kết luận mới, ở cả ba vế | T8 | T8 | — | — |

| Quy tắc | `supervise` ghi chính nó | Luồng tunnel ghi con |
|---|---|---|
| Ghi cả ba trường, trong một lần ghi | T7 | T7 |
| Không đọc được giờ: PID có, mã rỗng, giờ 0, có cảnh báo | T7 | T7 |

| Quy tắc | Windows | Linux |
|---|---|---|
| Không có tiến trình ⇒ `KhongCon` | mã lỗi 87: T9 | `ENOENT`, `ESRCH`: T2 |
| Đã thoát mà cha chưa thu hồi ⇒ `KhongCon` | T2 | trạng thái `Z`, `X`: T2 |
| Không mở được | mã lỗi 5 và 8, tra bảng tiến trình: T3, T9 | — |
| Không đọc được giờ ⇒ `KhongRo` | T9 | `stat` hỏng hay không đọc được, thiếu `boot_id`: T2 |
| Đọc đúng mã thật | T7 | T2, T7 |
| Hai tên của một tệp ⇒ bằng nhau | chữ hoa và `/`; `..`; tiền tố `\\?\`: T3 | liên kết; `..`: T3 |
| Đuôi ` (deleted)` | — | T1, T2 |
| Kiểm lại ngay trước khi tắt | T1, T2 | T1, T2 |
| Tắt bằng lời gọi hệ thống, theo việc chờ | tiến trình tự thoát trước khi bị tắt ⇒ thành công: T2 | chờ thật, tín hiệu 9: T2 |
| Quá hạn ⇒ lỗi | T2; lời gọi chờ lỗi: T9 | T2 |
| Không đủ quyền tắt ⇒ lỗi | T9; gửi mà không có tác dụng: T2 | gửi mà không có tác dụng: T2 |

### 6.3. Các câu còn lại của §2

Cột đột biến nêu cái tiêu biểu; danh sách đủ ở §6.4.

| Câu | Ca | Đột biến làm ca đỏ |
|---|---|---|
| §2.1: dạng của mã, `)` cuối cùng | T2, T7 | tìm dấu `)` đầu tiên; mã thiếu `boot_id` |
| §2.1: PID hay tiền tố không khớp là không có mã | T3 dòng 31 tới 35; T6 dòng 4 | bỏ so PID; so PID bằng "chứa"; nhận tiền tố của nền kia |
| §2.1: tên hai trường, tệp thiếu hai trường vẫn đọc được | T7 | sai tên từng trường; thiếu trường thì lỗi |
| §2.2: từng dòng của bảng | T3; dòng 2 tới 4 thêm T2, T9 | §6.4, dưới bảng phân loại |
| §2.2: dòng 6 không xét tên, không xét giờ | T1; T3 dòng 9, 10 | xét tên khi mã khớp; đòi giờ khớp |
| §2.2: tên loại trừ không phân biệt hoa thường | T3 dòng 6 tới 8, 27, 28 | phân biệt hoa thường, từng vai, từng nguồn của tên |
| §2.2: chỉ xin quyền đọc và chờ khi nhìn | T9, T10 | hằng quyền có thêm quyền tắt; hàm nhìn xin quyền tắt |
| §2.3: từng dòng, đúng thứ tự | T3 dòng 15 tới 30 | §6.4, dưới bảng phân loại |
| §2.3: từng nơi cài, đúng vai; `node` không phải nơi cài | T3; đúng vai: T1 | bỏ từng nơi; hỏi nhầm vai; thêm `node` |
| §2.3: so đường dẫn thật, không so tên | T3 dòng 20, 21 và phần so đường dẫn | so tên tệp; so gốc tên như `is_ours`; so nội dung; so chuỗi |
| §2.4: phân loại lại ngay trước khi tắt | T1, T2 | bỏ kiểm lại, trong hàm tắt và ở chỗ nối máy thật |
| §2.4: một handle từ lúc kiểm lại tới lúc chờ | T10 | kiểm lại bằng lần mở khác; mở lại trước khi chờ |
| §2.4: hạn 10 giây | T2 (hằng số), T10 (nơi dùng) | hạn 3 giây; nơi gọi dùng hạn khác |
| §2.4: lỗi có số PID | T5, T6 | lỗi thiếu PID |
| §2.5 `start`: kiểm hai vai ở hai chế độ trước mọi việc khác | T4 | chỉ kiểm một vai, một chế độ; kiểm sau luật từ chối; kiểm sau khi tìm `devtunnel` |
| §2.5 `start`: chỉ dùng lại cầu nối `CuaMinh` có mã | T6 dòng 1, 3, 4, 5, 8 | dùng lại khi chưa có mã; khi mã mang PID khác; khi không phải của mình |
| §2.5 `start`: năm bước đúng thứ tự | T6; bước 1 và 4 thêm G7 | §6.4, dưới bảng `start` |
| §2.5 `start`: giữ cổng tối đa 5 giây rồi thả | T6 dòng 9 tới 11 | thử một lần, ba lần; hạn ngắn hơn; giữ tới lúc sinh |
| §2.5 `start`: không đụng tunnel | T6, T8 | `start` tắt tunnel; xoá trường của tunnel đã `KhongCon` |
| §2.5 `stop`: cầu nối trước; đọc lại rồi mới lấy tunnel; phần đã xong vẫn được ghi | T5, G11 | tắt tunnel trước; phân loại tunnel theo bản đọc đầu; chưa ghi phần đã xong |
| §2.5 `stop`: chưa có tệp | G4 của #1874 | `stop` lỗi khi chưa có tệp; `stop` trả cổng 0 |
| §2.5: `refresh-token` trả đúng lỗi của `start` | T4 | nuốt lỗi; bọc lại lỗi |
| §2.5: `status` giữ `is_ours` | T12 | thay bằng phân loại mới, theo ba cách; luôn đúng; luôn sai |
| §2.5: `refresh-token` giữ `is_ours` | T12 | như trên |
| §2.5: luồng tunnel nhận lại giữ `is_ours`, không ghi mã | T12 | như trên; ghi mã khi nhận lại |
| §2.6: từng thành phần của thông báo, và ba thứ không được có; `stop` in cùng thông báo | T4; T5 | bỏ từng thành phần; `stop` in thông báo ngắn |

### 6.4. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1,2 | Tiến trình thật, cả hai vai. Mã cùng PID nhưng lệch giờ ⇒ `stop` thành công, tiến trình **vẫn sống**, PID về 0. Tệp cũ, đúng tên, nơi lạ ⇒ `stop` lỗi, tiến trình sống, PID còn. Ở cả hai trạng thái ấy, gọi hàm tắt của phần chạm máy thật ⇒ lỗi, tiến trình sống. Tệp cũ, nơi đã biết ⇒ `CuaMinh`. Mã khớp, tệp chương trình đã đổi tên thành tên khác hẳn ⇒ `stop` tắt được, cả ba trường trống. Tiến trình thứ hai, mã đọc và lệnh tắt đều qua phần chạm máy thật ⇒ tắt được. Linux, tệp cũ: xoá tệp chương trình đang chạy ⇒ `KhongRo`; đặt tệp mới vào đúng chỗ ấy ⇒ `CuaMinh`, với đồ giả chỉ trả nơi cài cho đúng vai ấy | Xét tên khi mã khớp; không tắt; kiểm lại mà nhận cả `KhongRo`; kiểm lại mà nhận cả `KhongCon`; bỏ cắt đuôi ` (deleted)`; hỏi nơi cài của vai kia, từng vai. Ở phần chạm máy thật: tắt mà không kiểm lại; không tắt; nhìn luôn trả không rõ |
| T2 · 1,2,3 | Hàm tắt thật; hạn là đúng 10 giây. Tắt xong trả về sớm hơn hạn dù cha chưa thu hồi, và nhìn lại là đã thoát. Tắt lần hai, khi cha chưa thu hồi, và tắt một PID đã hết hẳn ⇒ thành công. Linux: tiến trình thoát vì tín hiệu 9. Windows: tiến trình tự thoát sau bước kiểm lại, nên `TerminateProcess` lỗi ⇒ vẫn thành công. Phép kiểm trả "không phải của mình" ⇒ lỗi, tiến trình sống. Lệnh tắt gửi đi mà không có tác dụng ⇒ lỗi khi hết hạn, tiến trình sống. Phần chờ là hàm riêng: hết hạn mà tiến trình còn sống ⇒ lỗi; tiến trình thoát sau 200 ms ⇒ thành công; Linux: nhìn không rõ suốt hạn ⇒ lỗi. Linux, trên một thư mục `/proc` dựng sẵn: thiếu `boot_id` ⇒ không rõ; không có PID ⇒ không còn; `stat` không đọc được hay cụt ⇒ không rõ; tên `a) b) c` ⇒ đúng trường 22 và đúng cả chuỗi mã; `Z`, `X` ⇒ không còn; đường dẫn `/x (deleted)/dkmt-hostd (deleted)` ⇒ chỉ cắt đuôi cuối; không đọc được `exe` ⇒ còn sống, không có đường dẫn. Mã lỗi 2 và 3 ⇒ không còn, 13 ⇒ không | Hạn 3 giây; `SIGTERM`; tin giá trị trả về của `TerminateProcess`; bỏ xét zombie; bỏ `WAIT_OBJECT_0`; bỏ `X`; tìm dấu `)` đầu tiên; bỏ kiểm lại; không chờ; báo lỗi mà không chờ hết hạn; quá hạn vẫn báo xong; bỏ qua kết quả chờ; coi tiến trình đã hết là lỗi; nhìn không rõ coi là đã thoát; coi là đã chết khi thiếu `boot_id`, khi không đọc được `stat`, khi `stat` cụt, khi không đọc được `exe` (bốn đột biến); không đọc được `exe` coi là không rõ; bỏ `ENOENT`; bỏ `ESRCH`; mã thiếu `boot_id`; bỏ cắt đuôi; cắt mọi chỗ có ` (deleted)` |
| T3 · 1,2,3 | Bảng phân loại dưới đây, 35 dòng, mỗi dòng xét cho **cả hai** vai. Thêm, cho cả hai vai, có mã và không có mã: PID 0 và PID của chính mình ⇒ `KhongCon`. Nơi cài của vai cầu nối là đúng ba nơi ở §2.3, kiểm từng nơi; của vai tunnel là `devtunnel` trong thư mục nhà thử. Phần chạm máy thật trả đúng danh sách ấy cho đúng vai, từ thư mục skill và thư mục nhà. So đường dẫn trong thư mục tên `Quốc hội`: đường vòng `..`, và dạng `canonicalize` trả về ⇒ bằng nhau trên cả hai nền; Windows thêm chữ hoa toàn bộ với dấu `/`; Linux thêm liên kết. Hai tệp cùng tên, cùng nội dung ở hai thư mục, hoặc hai đường dẫn không tồn tại ⇒ khác. Không ca nào tạo liên kết trên Windows, nên không cần quyền quản trị hay Developer Mode | Xem dưới bảng phân loại |
| T4 · 3 | `start` với một vai `KhongRo`, vai kia `CuaMinh`, ở cả hai chế độ. Mỗi vai ba kiểu không rõ: tên đúng ở nơi lạ; không đọc được đường dẫn; Windows không mở được nhưng bảng tiến trình có tên đúng. Kết quả ⇒ lỗi, byte không đổi, 0 lời gọi ra ngoài, chưa tìm chương trình `devtunnel`. Lệnh xin đổi cả `tunnelId` ⇒ vẫn đúng thông báo ấy, không phải thông báo của luật từ chối. Thông báo có vai, PID, tên chương trình (hoặc "không biết" khi không đọc được), đường dẫn tệp, đúng tên trường của vai, đủ hai cách xử lý; không có token, `localSecret`, địa chỉ. `refresh-token` khi cầu nối không khoẻ ⇒ đúng nguyên văn thông báo ấy | Bỏ kiểm; chỉ kiểm cầu nối; chỉ kiểm tunnel; chỉ kiểm ở devtunnel; chỉ kiểm ở `direct`; kiểm sau khi đã ghi; kiểm sau luật từ chối; kiểm sau khi tìm `devtunnel`; bỏ từng thành phần: vai, PID, tên, đường dẫn, tên trường, cách 1, cách 2; không dùng tên từ bảng tiến trình; `refresh-token` nuốt lỗi, hoặc bọc thêm chữ vào lỗi |
| T5 · 3 | `stop`, mỗi vai lần lượt ở bốn trạng thái, vai kia là `CuaMinh`, ở cả hai chế độ. Tắt được, hoặc mã lệch ⇒ thành công, cả ba trường của hai vai trống; mã lệch thì không tắt. Tắt lỗi ⇒ lỗi có số PID; `KhongRo` ⇒ đúng nguyên văn thông báo §2.6 như `start`. Cả hai ⇒ cả ba trường của vai ấy còn nguyên. Vai lỗi là cầu nối ⇒ tunnel không bị tắt, cả ba trường của nó còn. Vai lỗi là tunnel ⇒ cầu nối đã tắt, cả ba trường của nó trống. Lệnh khác ghi một tunnel `KhongRo` trong lúc `stop` tắt cầu nối ⇒ lỗi nêu PID **mới**, không tắt, ba trường mới còn nguyên | Bỏ qua `KhongRo`, từng vai; bỏ qua lỗi tắt, từng vai; ở `direct` thì bỏ qua tunnel, hoặc bỏ qua lỗi của tunnel; mã lệch vẫn tắt; lỗi thiếu PID; thông báo thiếu cách xử lý, thiếu đường dẫn tệp; tắt tunnel trước; chưa ghi phần cầu nối đã xong; phân loại tunnel theo bản đọc đầu. G11 của #1874 bắt thêm: không đọc lại tunnel |
| T6 · 2,3 | `start`, 11 trạng thái của cầu nối theo bảng dưới, mỗi trạng thái ở **cả hai** chế độ. Ở mọi dòng: tunnel không bị tắt và còn nguyên cả ba trường. Lúc sinh: trên đĩa cả ba trường của cầu nối đã trống, và cổng vừa thử đã thả. Hạn giữ cổng thật là 5 giây; dòng nào có thử cổng thì hỏi đúng hạn chung ấy, một lần | Xem dưới bảng `start` |
| T7 · 2 | Năm nơi: `supervise` ghi, luồng tunnel ghi, `start` xoá, `stop` xoá cầu nối, `stop` xoá tunnel. Hai nơi ghi: đọc được giờ ⇒ cả ba trường là giá trị mới; không đọc được ⇒ PID mới, mã rỗng, giờ 0, một cảnh báo có số PID. Ba nơi xoá ⇒ cả ba trường trống; nơi khác ghi bộ ba mới trong lúc tắt ⇒ bộ ba ấy còn nguyên. Ở mọi lần ghi, đĩa chỉ có bộ ba cũ, bộ ba mới, hoặc bộ ba của nơi khác, không bao giờ lẫn. Mã thật của chính tiến trình test: Linux khớp `/proc/self/stat` và `boot_id`, giờ 0; Windows là `windows:<pid>:<giờ>`, giờ trong vòng một ngày trước lúc đo. Tệp có đúng hai tên trường; tệp thiếu hai trường ấy vẫn đọc được | Ở **từng** nơi trong năm nơi: sót PID, sót mã, sót giờ, tách thành hai lần ghi (20). Ở từng nơi xoá: xoá vô điều kiện PID, mã, giờ (9). Bỏ cảnh báo; không đọc được giờ thì không ghi PID; sai tên từng trường; thiếu trường thì lỗi; lấy sai mốc giờ trên Windows, hoặc làm tròn giờ |
| T8 · 1,3 | Đổi `tunnelId`. Từng vai thành `KhongRo` trong lúc xin token ⇒ từ chối, `tunnelId` cũ còn, không sinh. Cả hai PID đã sang chương trình khác (mã lệch) dù đúng tên ⇒ cho đổi, sinh một, không tắt gì, ba trường của tunnel còn nguyên. Hai vế kia của luật: chưa có `tunnelId`, và chế độ `direct` có PID tunnel. Mã lệch ⇒ cho làm; ở `direct`, tunnel thành `KhongRo` sau lần kiểm đầu ⇒ từ chối, không sinh, không tắt | Cho **từng** vai: không xét vai ấy; chỉ từ chối khi `CuaMinh`; xét theo tên. Cho vế chưa có `tunnelId` và vế `direct`: xét theo tên. Vế `direct`: chỉ từ chối khi `CuaMinh`. `start` xoá trường của tunnel đã `KhongCon` |
| T9 · 1,2,3 | Chỉ Windows. Tra bảng tiến trình theo PID của tiến trình thử ⇒ đúng `devtunnel.exe`; nó thoát và mọi handle đã đóng ⇒ bảng không có PID. Nhìn PID `0xFFFFFFFC`, số không bao giờ được cấp ⇒ không còn. Mã lỗi khi mở: 87 ⇒ không còn; 5 và 8 ⇒ dùng kết quả tra bảng. Duyệt bảng dừng với mã 18 ⇒ không có PID; mã khác ⇒ bảng lỗi. Handle không đọc được giờ ⇒ không rõ. Chờ trên handle hỏng ⇒ lỗi. Không mở được để tắt: không còn ⇒ thành công, bị từ chối ⇒ lỗi. Quyền xin khi nhìn là đúng `0x00101000` | Mã lỗi 87 không được coi là không còn; hàm nhìn bỏ mã lỗi khi mở; chỉ tra bảng khi mã là 5; đọc sai trường của bảng; bỏ qua bảng; bảng lỗi coi là không có PID; coi không đọc được giờ là đã chết; mọi kết quả hỏi khác "hết hạn" coi là đã thoát; lời gọi chờ lỗi coi là xong; coi bị từ chối là đã tắt xong; quyền nhìn có thêm quyền tắt |
| T10 · 1,4 | Quét tĩnh theo §6.5. `references/devtunnel.md` nêu đủ: ba kết luận; hai cách xử lý ở §2.6; khe trên Linux; cửa sổ tunnel chưa ghi PID và lệnh kiểm; Desktop Commander con; thứ tự `stop`, thay tệp, `start` khi cập nhật; không trộn với bản PowerShell. Reviewer đọc từng câu đối chiếu mã | Trả lại `TASKKILL.EXE`; thay lời gọi `kill` bằng chạy `/bin/kill`, hoặc bằng `sh -c`; xin quyền tắt khi chỉ nhìn; kiểm lại bằng một lần mở khác; mở lại handle trước khi chờ; nơi gọi hàm tắt dùng hạn 1 giây; `is_ours` bị bỏ ở hàm bọc hay ở từng nơi trong ba nơi; xoá từng câu tài liệu |
| T11 · 1,2,3 | Mọi ca của base, trong đó có ca của #1874, và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |
| T12 · 1,4 | `status`, `refresh-token`, luồng tunnel còn dùng `is_ours`. Ba tiến trình thật làm tunnel, mỗi cái cho hai phép kết quả **ngược nhau**: `devtunnel` với mã lệch (`KhongCon`, `is_ours` đúng); `devtunnel` tệp cũ ở nơi lạ (`KhongRo`, `is_ours` đúng); `node` với mã khớp (`CuaMinh`, `is_ours` sai). `is_ours` đúng ⇒ `TunnelReady` là `true`, `refresh-token` không chạy lại `start`, luồng tunnel không mở tunnel. `is_ours` sai ⇒ ngược lại cả ba. Luồng tunnel nhận lại thì không ghi gì vào ba trường. Ở `direct`, không có tunnel ⇒ `TunnelReady` là `null`, `refresh-token` không chạy lại `start` | Ở **từng** nơi trong ba nơi, và ở hàm bọc quanh `is_ours`: dùng phân loại mới; coi `KhongRo` cũng là đang chạy; đòi cả hai phép; nhận một trong hai phép; luôn đúng; luôn sai. `status` và `refresh-token` quên vế `direct`; `refresh-token` đòi thêm cầu nối `CuaMinh`; luồng tunnel ghi mã khi nhận lại |

**Bảng phân loại của T3.** Cột "mã" và "giờ" là giá trị lưu trong tệp, PID lưu là 50. "Cả hai" là chạy một lần có mã đúng và một lần không có mã. Tên không ghi nơi cài thì ở nơi lạ.

| # | Mã | Giờ | Nhìn thấy | Vai cầu nối | Vai tunnel |
|---|---|---|---|---|---|
| 1 | cả hai | có | không có tiến trình | `KhongCon` | `KhongCon` |
| 2 | cả hai | có | không rõ | `KhongRo` | `KhongRo` |
| 3 | cả hai | có | không mở được, bảng tiến trình lỗi | `KhongRo` | `KhongRo` |
| 4 | cả hai | có | không mở được, bảng không có PID | `KhongCon` | `KhongCon` |
| 5 | cả hai | có | không mở được, bảng ghi `svchost.exe` | `KhongCon` | `KhongCon` |
| 6 | cả hai | có | không mở được, bảng ghi `DKMT-hostd.exe` | `KhongRo` | `KhongCon` |
| 7 | cả hai | có | không mở được, bảng ghi `Node.exe` | `KhongRo` | `KhongCon` |
| 8 | cả hai | có | không mở được, bảng ghi `DevTunnel.exe` | `KhongCon` | `KhongRo` |
| 9 | đúng PID | lệch | mã khớp, không đọc được đường dẫn | `CuaMinh` | `CuaMinh` |
| 10 | đúng PID | lệch | mã khớp, tệp tên `other.old` | `CuaMinh` | `CuaMinh` |
| 11 | đúng PID | khớp | mã lệch giờ khởi động, đường dẫn là nơi cài cầu nối | `KhongCon` | `KhongCon` |
| 12 | đúng PID | khớp | Linux: chỉ lệch `boot_id`; Windows: lệch giờ. Đường dẫn là nơi cài tunnel | `KhongCon` | `KhongCon` |
| 13 | đúng PID | khớp | mã lệch, không đọc được đường dẫn | `KhongCon` | `KhongCon` |
| 14 | đúng PID | khớp | mã lưu là mã thật thêm một chữ số ở cuối | `KhongCon` | `KhongCon` |
| 15 | không | khớp | không đọc được đường dẫn | `CuaMinh` | `CuaMinh` |
| 16 | không | khớp | `node` | `CuaMinh` | `CuaMinh` |
| 17 | không | khớp | `node.exe` | `CuaMinh` | `CuaMinh` |
| 18 | không | lệch | nơi cài cầu nối đã biết | `CuaMinh` | `KhongCon` |
| 19 | không | 0 | nơi cài tunnel đã biết | `KhongCon` | `CuaMinh` |
| 20 | không | lệch | đúng tên, đúng nội dung của tệp cài cầu nối, ở thư mục khác | `KhongRo` | `KhongCon` |
| 21 | không | lệch | đúng tên, đúng nội dung của tệp cài tunnel, ở thư mục khác | `KhongCon` | `KhongRo` |
| 22 | không | 0, giờ thật 0 | `node` | `KhongRo` | `KhongCon` |
| 23 | không | -1, giờ thật -1 | `node.exe` | `KhongRo` | `KhongCon` |
| 24 | không | lệch | `node-helper.exe` | `KhongCon` | `KhongCon` |
| 25 | không | lệch | `my-dkmt-hostd` | `KhongCon` | `KhongCon` |
| 26 | không | lệch | `my-devtunnel` | `KhongCon` | `KhongCon` |
| 27 | không | lệch | `DKMT-hostd.exe.old`, cùng thư mục với nơi cài | `KhongRo` | `KhongCon` |
| 28 | không | lệch | `DevTunnel.exe.old`, cùng thư mục với nơi cài | `KhongCon` | `KhongRo` |
| 29 | không | lệch | không đọc được đường dẫn | `KhongRo` | `KhongRo` |
| 30 | không | lệch | `svchost.exe` | `KhongCon` | `KhongCon` |
| 31 | mang PID 51 | lệch | mã thật trùng chuỗi ấy, không đọc được đường dẫn | `KhongRo` | `KhongRo` |
| 32 | mang PID 500 | lệch | như trên | `KhongRo` | `KhongRo` |
| 33 | mang PID 51, trường giờ là 50 | lệch | như trên | `KhongRo` | `KhongRo` |
| 34 | mang PID 50, tiền tố của nền kia | lệch | như trên | `KhongRo` | `KhongRo` |
| 35 | mang PID 50, tiền tố lạ | lệch | như trên | `KhongRo` | `KhongRo` |

Đột biến của T3, mỗi cái chạy riêng:

- **Bảng §2.2:** bỏ PID 0; bỏ chính mình; loại chính mình chỉ khi không có mã; không còn, hoặc không mở được, mà chỉ xét khi có mã hoặc chỉ khi không có mã; bảng không có PID mà không loại; bỏ tra tên trong bảng; không mở được coi là đã chết; bỏ so mã; so mã mà bỏ `boot_id`; so mã bằng tiền tố, từng chiều; mã khớp mà vẫn đòi giờ khớp; xét đường dẫn trước mã lệch; bỏ so PID trong mã; so PID bằng "chứa", bằng tiền tố, hay ở bất kỳ trường nào; bỏ so tiền tố nền; nhận tiền tố của cả hai nền; đọc nhầm mã của vai kia, giờ của vai kia, từng vai.
- **Tên loại trừ:** bỏ `node`; bỏ `node.exe`; coi `node` là tiền tố; đòi tên cầu nối bằng đúng; đòi tên tunnel bằng đúng; so bằng "chứa" thay cho tiền tố, từng vai; phân biệt hoa thường, từng vai, riêng cho tên lấy từ đường dẫn và tên lấy từ bảng tiến trình; tên khác coi là `KhongRo`.
- **§2.3:** bỏ dòng 1; loại `node` khỏi dòng 1; nhận giờ 0; nhận giờ âm; xét tên trước giờ; không đọc được đường dẫn coi là tên khác; tệp cũ có giờ 0 thì luôn `KhongRo`; so tên tệp thay cho đường dẫn; so gốc tên như `is_ours`; so với hai tên cố định; so nội dung hai tệp; bỏ nơi cài đã biết; bỏ từng nơi trong bốn nơi; đảo thư mục skill và thư mục nhà ở phần chạm máy thật; tên nơi cài thiếu `.exe` (Windows); thêm `node` vào nơi cài; so chuỗi thay cho `canonicalize` (chạy trên cả hai nền).

**Bảng `start` của T6.**

| # | Cầu nối | `/health` | Lệnh | Tắt | Thử cổng | Sinh | Ba trường của cầu nối |
|---|---|---|---|---|---|---|---|
| 1 | mã khớp | khoẻ | thành công | 0 | không | 0 | giữ nguyên |
| 2 | mã khớp | không khoẻ | thành công | 1 | có | 1 | cả ba trống |
| 3 | tệp cũ, `CuaMinh` theo giờ | khoẻ | thành công | 1 | có | 1 | cả ba trống |
| 4 | mã mang PID khác, `CuaMinh` theo giờ | khoẻ | thành công | 1 | có | 1 | cả ba trống |
| 5 | mã lệch | khoẻ | thành công | 0 | có | 1 | cả ba trống |
| 6 | mã khớp, tắt lỗi | không khoẻ | lỗi có số PID | 1 | không | 0 | giữ nguyên |
| 7 | thành `KhongRo` sau bước kiểm đầu | không khoẻ | lỗi có số PID | 0 | không | 0 | giữ nguyên |
| 8 | như dòng 7, nhưng có mã | khoẻ | lỗi có số PID | 0 | không | 0 | giữ nguyên |
| 9 | mã lệch, cổng bị chiếm suốt hạn | khoẻ | lỗi có số cổng, không sớm hơn hạn | 0 | có | 0 | giữ nguyên |
| 10 | không có PID cũ, cổng bị chiếm suốt hạn | khoẻ | lỗi có số cổng | 0 | có | 0 | vẫn trống |
| 11 | mã khớp; cổng bị chiếm trong 40 lần thử đầu, rồi trống | không khoẻ | thành công | 1 | có | 1 | cả ba trống |

Sau dòng 9 và dòng 10, cổng trống rồi chạy lại `start` ⇒ sinh đúng một, ba trường trống. Dòng 11 dùng hạn thật 5 giây; 40 lần, mỗi lần cách 100 ms, ứng với 4 giây trên máy thật.

Đột biến của T6, mỗi cái chạy riêng: bước 4 sót mã; bước 4 sót giờ; hàm xoá chung sót mã; dùng lại khi chưa có mã; dùng lại khi mã mang PID khác; dùng lại khi không phải của mình, khi `KhongRo`, và hai lỗi ấy chỉ ở `direct`; bỏ qua lỗi tắt; `KhongRo` lúc tắt coi là xong; bỏ thử cổng; chỉ thử cổng khi có PID cũ; chỉ thử ở devtunnel; thử cổng một lần, ba lần, ba mươi lần rồi thôi; hạn giữ cổng 250 ms, 1 giây, hay một phần năm hạn chung; cổng bị chiếm mà vẫn sinh; giữ cổng tới khi sinh; xoá PID trước khi thử cổng; sinh trước khi xoá; `start` tắt tunnel.

T1 tới T8 và T12 chạy trên cả hai nền, trừ nhánh ghi rõ một nền. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Đột biến của phần riêng một nền chạy trên nền ấy. Ca của #1874 giữ nguyên phép so; chỉ dữ liệu và đồ giả được bổ sung mã khởi động. Hai nơi so danh tính host nằm sát việc tắt và sinh cầu nối (nơi 3 và 4 ở §2.3 của #1874) bị sửa mã ở packet này, nên tám đột biến của hai nơi ấy chạy lại; G7 phải bắt đủ. Packet này cũng thay dòng gán và xoá PID, nên thêm sáu đột biến mà ca của #1874 phải bắt. G8: lúc xoá danh tính thì xoá luôn `connectToken`, hoặc luôn `url`; `supervise` xoá luôn `connectToken`, hoặc luôn `url`; luồng tunnel xoá luôn `connectToken`. G11: `stop` so danh tính host.

### 6.5. Quét tĩnh của T10

Lệnh, chỉ xét phần mã trước ca, và luôn không phân biệt hoa thường: `sed '/^mod tests {/,$d' <supervisor> | rg -ni '<mẫu>'`. Đơn vị là dòng khớp. Cả ba cột đo 09:44Z 24-12-2026.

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
| `look_at\(&h, pid\)` | 0 | 0 | 2 | hàm nhìn; bước kiểm lại trong hàm tắt, trên chính handle ấy |
| `\bEND_WAIT\b` | 0 | 0 | 2 | hằng số; nơi gọi hàm tắt |
| `\bis_ours\(` | 5 | 3 | 2 | định nghĩa; hàm bọc của phần chạm máy thật |
| `&TUNNEL_IMAGES\b` | 5 | 5 | 3 | `status`; `refresh-token`; luồng tunnel. Cả ba đi qua hàm bọc |

Hai mẫu cuối chỉ là lớp thêm cho T12: ca T12 mới đo hành vi. Bản thử của #1874 đã bọc `is_ours` trong một hàm, nên số dòng `is_ours` không bằng số nơi dùng.

Không dùng mẫu `fn kill\(` trần, vì #1874 có hàm cùng tên trên tay cầm của tunnel. Danh sách đóng của `Command::new\(` chặn mọi cách tắt bằng chương trình ngoài, dù viết tên nào: người soạn đã thử mười một đột biến mã trong cột đột biến của T10, cái nào cũng làm phép đếm lệch (09:44Z 24-12-2026).

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương cho **từng** nền, là hai mẫu `kill` cho Linux và bốn mẫu tiếp theo cho Windows; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

### 6.6. Chạy trên Windows và nghiệm thu cuối

Dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Cách này đã dùng được cho các bản thử trước của cùng bộ ca.

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang phục vụ:** bản `dkmt-hostd.exe`, thư mục cấu hình, tệp trạng thái và cổng riêng, chế độ `direct`. (1) `start` ⇒ khoẻ, tệp có mã. (2) Sửa tệp thành dạng cũ: bỏ mã, giờ lệch ⇒ `start` thay cầu nối, PID mới, tệp có mã. (3) `start` lần nữa ⇒ PID không đổi. (4) `stop` ⇒ cổng trống. (5) Trong tệp ấy đặt `mcpPid` bằng PID của `csrss.exe`, không mã ⇒ `start` khoẻ; rồi `stop`. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 1150 dòng theo `git diff --numstat`, cộng khoảng 25 dòng tài liệu; chừa thêm cho phần sửa khi chạy thật trên Windows. Ba phần năm là ca kiểm thử. r2 xin 1030; tăng 176 dòng ca vì S11 đòi ca cho các dạng viết sai khó thấy, và 23 dòng mã để ca gọi được các nhánh lỗi. Tách tiếp thì `start` và `stop` dùng hai phép nhận diện khác nhau trên cùng một tệp.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 2 tệp, 1240 dòng thêm.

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
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 4 | 2 | 2 (r1, lượt 1; r2, lượt 2) |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 | 2 | 0 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 | 2 | 0 |

Vì thế mỗi lần một lớp ấy xuất hiện lại đều cần mục sổ `xet_lai_cach_lam` mới, và lần thứ ba ở packet này là dừng cứng. Lớp đầu đã tới hai lần: thấy nó thêm **một** lần nữa thì dừng và tách, không soạn r4 để vá tiếp.

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; suy từ đọc mã và từ giờ lưu sai.
- Trên ASUS chưa chạy gì. Kết quả trên DESKTOP: xem §1. Nghiệm thu cuối ở §6.6 chưa chạy.
- Lần G2 đỏ kèm ở §1 chưa rõ nguyên nhân. Chạy lại bản đúng: riêng G2 đỏ 0/47, cả bộ đỏ 0/16. Phân tích, phần đã sửa trong ca và kết quả ép tình huống trên DESKTOP (không lặp lại được): §11 của đặc tả #1874.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm (02:21Z 24-12-2026). Đo trước khi cài. Nếu ngoài các nơi cài đã biết thì `start` báo `KhongRo` và cần dừng cầu nối cũ bằng tay.
- Độ dài cửa sổ "tunnel vừa mở, chưa ghi PID" trên máy thật.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'`, lúc 05:28Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.
- **Câu của §2 chưa có ca chạy được**, chỉ có quét tĩnh ở T10 hoặc người đọc mã:
  - Windows: bước kiểm lại nằm trên chính handle sẽ dùng để tắt, và chờ trên handle ấy (§2.4). Ca chỉ chứng minh có kiểm lại và có chờ.
  - Hạn 10 giây ở nơi gọi thật: T2 kiểm hằng số, T10 kiểm nơi dùng; không ca nào chờ đủ 10 giây.
  - Windows: `CreateToolhelp32Snapshot` lỗi ngay từ đầu, hoặc duyệt bảng lỗi giữa chừng. T9 chỉ kiểm hàm nhận mã lỗi, và T3 dòng 3 kiểm kết luận.
  - Windows: tiến trình hệ thống không mở được. Bước 5 của §6.6 mới đo bằng `csrss.exe` thật.
  - Khe trên Linux giữa lúc kiểm lại và lúc gửi `SIGKILL`: không đóng được, chỉ khai.
  - Hai chỗ nối ở mức lệnh, `supervise` chạy nền và các lệnh con gọi phần chạm máy thật: bước 1 tới 5 của §6.6.

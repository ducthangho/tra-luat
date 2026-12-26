tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh-2 r1 — Chỉ tắt tiến trình khi chứng minh được là của mình

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-2`
- `packet_issue`: 1875
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 05:28Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **bản PowerShell** = `scripts/devtunnel-host.ps1` cùng skill; **tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối; **tệp cũ** = tệp trạng thái chưa có mã khởi động; **#1874** = packet `dkmt-hostd-ghi-trang-thai-2`, đặc tả `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md`.

## 0. Khác bản cũ ở đâu

Packet này kế nhiệm `dkmt-hostd-danh-tinh-tien-trinh` (phần A của Issue #1867), đã dừng theo `ADR-0069` sau lượt review 4. Đặc tả này tự đứng được, trừ phần xây trên #1874; không cần mở bản cũ.

| Finding lượt cuối | Bất biến mới | Cách đóng |
|---|---|---|
| S11, `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mỗi quy tắc, ở mỗi nơi áp dụng, có một ca và một đột biến; ca chạy được trên máy Windows thường | T1, T2, T3: đuôi ` (deleted)`. T5: tắt tunnel lỗi. T6: tắt cầu nối lỗi ở `start`, và xoá đủ ba trường. T3: hai tên của một tệp trên Windows không cần quyền quản trị. T10: vế dương cho lời gọi `kill`, danh sách đóng mọi nơi chạy chương trình, `taskkill` không phân biệt hoa thường, mốc đo và commit. §6.2: bảng "quy tắc × nơi áp dụng" |

Ngoài ra: §2.5 không còn nói rằng không bao giờ có tunnel thứ hai; câu ấy mạnh hơn các giới hạn ở §4. Các mục tiêu đánh số lại từ 1 tới 4. Việc luồng tunnel, `status` và `refresh-token` nhận diện tunnel vẫn ngoài phạm vi.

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

- Linux: 42/42 ca đạt, 10 lần liền, có tắt tiến trình thật do ca mở, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (05:47Z). Chạy thêm 60 lượt với 16 luồng: đạt hết.
- 72 đột biến chạy được trên Linux đều làm đúng ca đích đỏ, ở đúng phép so (05:44Z).
- Bản phát hành dựng được cho cả hai nền, không cảnh báo mới (05:48Z).
- Windows thật (DESKTOP): 44/44 ca đạt, gồm T9 và G16 của #1874, 3 lần liền; một ca `#[ignore]` là tiến trình thử; mười một đột biến riêng của Windows đều làm đúng ca đích đỏ (05:55Z tới 05:56Z). Cầu nối đang phục vụ giữ nguyên PID trước và sau. SHA-256 tệp test, sau khi bỏ ký hiệu gỡ lỗi: `07af9a7daf11cf8d64576848ce767dd68e013a6973e8d1205625deed996dc8fc`.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó là căn cứ cho số dòng ở §3 và các bảng ở §6.

## 2. Hợp đồng hành vi

Mọi lần đọc và ghi tệp trạng thái dùng hàm của #1874, kể cả phép so danh tính của host ở §2.3 của đặc tả ấy. Bước nào của `start`, `stop`, `supervise` không nhắc ở đây thì giữ như §2 của #1874.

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

**Luật từ chối của #1874** (§2.4 ở đó): *còn chạy* đổi thành "kết luận khác `KhongCon`", cho cả hai vai.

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

Dòng thêm theo `git diff --numstat` giữa bản thử của #1874 và bản thử của packet này (05:47Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| Mã: phân loại và lưu mã khởi động khoảng 150, Windows 150, Linux 75, thân các lệnh 57 | 432 |
| Ca, gồm sửa đồ giả và dữ liệu ca của #1874 | 413 |
| Tài liệu, ước lượng | 25 |
| Tổng (và xoá 52) | khoảng 870 |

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

Ca nằm trong `mod tests` của supervisor, dùng chỗ thay được của #1874. Chỗ ấy thêm ba việc: nhìn một PID, liệt kê nơi cài đã biết, tắt một tiến trình (trả thành công hoặc lỗi); và bỏ việc tắt theo tên cũ. Bước kiểm cổng của `start` giữ cổng qua chính chỗ giữ cổng của #1874.

Phần đo được mà không cần tiến trình thật thì tách thành hàm nhận tham số: phép kết luận nhận điều đã nhìn thấy và danh sách nơi cài; hàm lập danh sách nơi cài nhận thư mục skill và thư mục nhà; hàm đọc `/proc` của Linux nhận thư mục gốc; hai hàm nhỏ của Windows nhận mã lỗi khi mở, và kết quả nhìn khi không mở được để tắt.

**Cô lập của ca mới**, như §6.1 của đặc tả #1874: không gọi mạng, không đổi biến môi trường, không chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ, không giữ và không thử cổng cố định nào. "Cổng bị chiếm" do đồ giả trả lỗi. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ. Ca có sẵn của base giữ nguyên.

**Tiến trình thử:** chép chính tệp test sang thư mục tạm với tên `dkmt-hostd`, `devtunnel` hoặc `node`, rồi chạy nó với một ca `#[ignore]` chỉ ngủ. Hai điều phải làm, vì bản thử đã đỏ chập chờn khi thiếu:

- đợi tới khi đọc đúng đường dẫn mới đo; Linux báo "tệp đang bận" lúc chạy thì thử lại;
- khi kiểm một tiến trình đã chết, chờ tối đa 2 giây. Linux có thể báo luồng chính đã thoát trước khi cả tiến trình thoát xong.

Mỗi ca tự tắt tiến trình mình mở, kể cả khi ca đỏ. Ngoài các tiến trình ấy, ca chỉ được **nhìn** PID của chính tiến trình test; ca không gửi lệnh tắt tới một PID có thể đã thuộc về tiến trình khác.

### 6.2. Bảng quy tắc × nơi áp dụng

Mỗi ô nêu ca kiểm; đột biến ghi ở §6.3. Ô "—" là không áp dụng. Nơi nào có dòng mã riêng thì có đột biến riêng ở đúng dòng ấy. Các ô gọi chung một hàm (hàm phân loại, hàm tắt, hàm xoá ba trường) thì đột biến nằm ở hàm chung, và ca vẫn chạy qua từng ô.

| Quy tắc | `start`, cầu nối | `start`, tunnel | `stop`, cầu nối | `stop`, tunnel |
|---|---|---|---|---|
| `KhongRo` thì dừng, không đổi gì của vai ấy | T4 | T4 | T5 | T5 |
| Tắt lỗi thì dừng, giữ cả ba trường | T6 | — | T5 | T5 |
| Mã lệch thì không tắt, coi như đã xong | T6, T8 | T8 | T1 | T1 |
| Mã khớp thì tắt được | T6 | không bao giờ tắt: T6 | T1 | T1 |
| Xoá cả ba trường sau khi tắt | T6 | — | T5, T7 | T7 |
| Luật từ chối dùng kết luận mới | T8 | T8 | — | — |

| Quy tắc | Windows | Linux |
|---|---|---|
| Không có tiến trình ⇒ `KhongCon` | mã lỗi 87: T9 | `ENOENT`, `ESRCH`: T2 |
| Đã thoát mà cha chưa thu hồi ⇒ `KhongCon` | T2 | trạng thái `Z`, `X`: T2 |
| Không mở được | tra bảng tiến trình: T3, T9 | — |
| Không đọc được giờ ⇒ `KhongRo` | T9 | `stat` hỏng hay không đọc được, thiếu `boot_id`: T2 |
| Đọc đúng mã thật | T7 | T2, T7 |
| Hai tên của một tệp ⇒ bằng nhau | chữ hoa và `/`; `..`; tiền tố `\\?\`: T3 | liên kết; `..`: T3 |
| Đuôi ` (deleted)` | — | T1, T2 |
| Kiểm lại ngay trước khi tắt | T2 | T2 |
| Quá hạn ⇒ lỗi | T2 | T2 |
| Không đủ quyền tắt ⇒ lỗi | T9 | như quá hạn: T2 |

### 6.3. Bảng ca

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1,2 | Tiến trình thật, cả hai vai. Mã cùng PID nhưng lệch giờ ⇒ `stop` thành công, tiến trình **vẫn sống**, PID về 0. Tệp cũ, đúng tên, nơi lạ ⇒ `stop` lỗi, tiến trình sống. Tệp cũ, nơi đã biết ⇒ `CuaMinh`. Mã khớp, tệp chương trình đã đổi tên thành tên khác hẳn ⇒ `stop` tắt được, PID về 0. Linux, tệp cũ: xoá tệp chương trình đang chạy ⇒ `KhongRo`; đặt tệp mới vào đúng chỗ ấy ⇒ `CuaMinh` | Bỏ so mã; xét tên khi mã khớp; không tắt; bỏ cắt đuôi ` (deleted)` |
| T2 · 1,2,3 | Hàm tắt thật. Tắt xong trả về sớm hơn hạn dù cha chưa thu hồi, và nhìn lại là đã thoát. Tắt lần hai, khi cha chưa thu hồi ⇒ thành công. Phép kiểm trả "không phải của mình" ⇒ lỗi, tiến trình sống. Phần chờ là hàm riêng: hết hạn mà tiến trình còn sống ⇒ lỗi. Linux, trên một thư mục `/proc` dựng sẵn: thiếu `boot_id` ⇒ không rõ; không có PID ⇒ không còn; `stat` không đọc được hay cụt ⇒ không rõ; tên `a) b) c` ⇒ đúng trường 22 và đúng cả chuỗi mã; `Z`, `X` ⇒ không còn; đường dẫn có đuôi ` (deleted)` ⇒ đã cắt. Mã lỗi 2 và 3 ⇒ không còn, 13 ⇒ không | Bỏ xét zombie hoặc `WAIT_OBJECT_0`; bỏ `X`; tìm dấu `)` đầu tiên; bỏ kiểm lại; không chờ; quá hạn vẫn báo xong; coi từng lỗi đọc là đã chết; bỏ `ENOENT`; bỏ `ESRCH`; mã thiếu `boot_id`; bỏ cắt đuôi |
| T3 · 1,2,3 | Bảng phân loại 20 dòng, mỗi dòng xét cho **cả hai** vai: không còn; không rõ, có và không có mã; không mở được với bảng tiến trình lỗi, không có PID, trả `svchost.exe`, `DKMT-hostd.exe`, `devtunnel.exe`; mã khớp nhưng không đọc được đường dẫn; mã lệch dù đúng nơi cài và đúng giờ; tệp cũ có giờ khớp; giờ lệch ở nơi đã biết (trạng thái của hai máy thật); `node` với giờ 0 và giờ âm; `dkmt-hostd.exe.old` nơi lạ; `devtunnel` nơi lạ; không đọc được đường dẫn; mã mang PID khác; mã sai tiền tố. Thêm: PID 0 và PID của chính mình ⇒ `KhongCon`; danh sách nơi cài của vai cầu nối có ba nơi, không có `node`. So đường dẫn trong thư mục tên `Quốc hội`: đường vòng `..`, và dạng `canonicalize` trả về ⇒ bằng nhau trên cả hai nền; Windows thêm chữ hoa toàn bộ với dấu `/`; Linux thêm liên kết. Hai tệp khác nhau, hoặc hai đường dẫn không tồn tại ⇒ khác. Không ca nào tạo liên kết trên Windows, nên không cần quyền quản trị hay Developer Mode | Bỏ hoặc đổi từng dòng của §2.2 và §2.3; nhận giờ âm; đòi tên bằng đúng; phân biệt hoa thường; thêm `node` vào nơi cài; so chuỗi thay cho `canonicalize` (chạy trên cả hai nền); bỏ so PID hoặc tiền tố của mã |
| T4 · 3 | `start` với một vai `KhongRo`, vai kia `CuaMinh`, ở cả hai chế độ ⇒ lỗi, byte không đổi, 0 lời gọi ra ngoài. Thông báo có PID, tên chương trình, đường dẫn tệp, đúng tên trường của vai, câu không tắt chương trình khác; không có token, `localSecret`, địa chỉ. `refresh-token` khi cầu nối không khoẻ ⇒ đúng thông báo ấy | Bỏ kiểm; chỉ kiểm cầu nối; bỏ tên trường; `refresh-token` nuốt lỗi |
| T5 · 3 | `stop`: cầu nối `KhongRo` ⇒ lỗi, byte không đổi, tunnel không bị đụng. Tunnel `KhongRo` ⇒ lỗi, cầu nối đã tắt và đã xoá, PID tunnel còn. Tắt cầu nối lỗi ⇒ byte không đổi, tunnel không bị đụng. Tắt tunnel lỗi khi tunnel là `CuaMinh` ⇒ lỗi có số PID, cả ba trường của cầu nối đã xoá, cả ba trường của tunnel còn nguyên | Bỏ qua `KhongRo`; bỏ qua lỗi tắt, từng vai; tắt tunnel trước; chưa ghi phần cầu nối đã xong. Ca G11 của #1874 bắt thêm: không đọc lại tunnel |
| T6 · 2,3 | `/health` khoẻ. Mã khớp ⇒ dùng lại, không sinh. Tệp cũ `CuaMinh` ⇒ tắt một, sinh một, tunnel còn nguyên PID, cả ba trường của cầu nối cũ về trống hoặc 0. Mã lệch ⇒ không tắt gì, sinh một. Đồ giả báo cổng bị chiếm ⇒ lỗi có số cổng, không sinh, PID cũ còn trong tệp; cổng trống lại ⇒ sinh một. Cầu nối `CuaMinh` không khoẻ mà tắt lỗi ⇒ lệnh lỗi có số PID, 0 lần thử cổng, 0 lần sinh, cả ba trường còn nguyên | Dùng lại khi chưa có mã; dùng lại khi không phải của mình; bỏ kiểm cổng; xoá PID trước khi kiểm cổng; `start` tắt tunnel; bỏ qua lỗi tắt cầu nối; chỉ xoá PID mà sót mã và giờ; không xoá gì |
| T7 · 2 | `supervise` ghi mã bằng mã thật của tiến trình test; giờ khác 0 đúng khi là Windows; ở đó mã phải là `windows:<pid>:<giờ>` với giờ trong vòng một ngày trước lúc đo. Luồng tunnel ghi mã và giờ của con; không đọc được ⇒ PID có, mã rỗng, giờ 0, có cảnh báo. `stop` xong ⇒ cả ba trường của hai vai trống. Tệp có đúng tên trường `mcpStartId`, `tunnelStartId`; tệp thiếu hai trường ấy vẫn đọc được | Lấy sai mốc giờ trên Windows; sót mã ở từng nơi gán; sót khi xoá; chỉ xoá PID ở `stop`; bỏ cảnh báo; sai tên từng trường |
| T8 · 1,3 | Đổi `tunnelId`. Tunnel thành `KhongRo` trong lúc xin token ⇒ từ chối, `tunnelId` cũ còn, không sinh. Cả hai PID đã sang chương trình khác (mã lệch) dù đúng tên ⇒ cho đổi, sinh một, không tắt gì | Chỉ từ chối khi `CuaMinh`; từ chối theo tên; chỉ xét cầu nối |
| T9 · 1,2,3 | Chỉ Windows. Tra bảng tiến trình theo PID của tiến trình thử ⇒ đúng `devtunnel.exe`; nó thoát và mọi handle đã đóng ⇒ bảng không có PID. Mã lỗi khi mở: 87 ⇒ không còn; 5 ⇒ dùng kết quả tra bảng. Handle không đọc được giờ ⇒ không rõ. Không mở được để tắt: không còn ⇒ thành công, bị từ chối ⇒ lỗi | Mã lỗi 87 không được coi là không còn; đọc sai trường của bảng; bỏ qua bảng; coi không đọc được giờ là đã chết; coi bị từ chối là đã tắt xong |
| T10 · 1,4 | Quét tĩnh theo §6.4. `references/devtunnel.md` nêu đủ: ba kết luận; hai cách xử lý ở §2.6; khe trên Linux; cửa sổ tunnel chưa ghi PID và lệnh kiểm; Desktop Commander con; thứ tự `stop`, thay tệp, `start` khi cập nhật; không trộn với bản PowerShell. Reviewer đọc từng câu đối chiếu mã | Trả lại `TASKKILL.EXE`; thay lời gọi `kill` bằng chạy `/bin/kill`, hoặc bằng `sh -c`; xoá từng câu tài liệu |
| T11 · 1,2,3 | Mọi ca của base, trong đó có ca của #1874, và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

T1–T8 chạy trên cả hai nền, trừ nhánh ghi rõ một nền. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Đột biến của phần riêng một nền chạy trên nền ấy. Ca của #1874 giữ nguyên phép so; chỉ dữ liệu và đồ giả được bổ sung mã khởi động. Hai nơi so danh tính host nằm sát việc tắt và sinh cầu nối (nơi 3 và 4 ở §2.3 của #1874) bị sửa mã ở packet này, nên tám đột biến của hai nơi ấy chạy lại; G7 phải bắt đủ.

### 6.4. Quét tĩnh của T10

Lệnh, chỉ xét phần mã trước ca, và luôn không phân biệt hoa thường: `sed '/^mod tests {/,$d' <supervisor> | rg -ni '<mẫu>'`. Đơn vị là dòng khớp. Cả ba cột đo 05:38Z 24-12-2026.

| Mẫu | Master `d6177c9` | Bản thử của #1874 | Sau packet này | Dòng được phép |
|---|---|---|---|---|
| `taskkill` | 1 | 1 | 0 | không có |
| `Command::new\(` | 9 | 8 | 6 | `devtunnel` qua `run_with_timeout`; `whoami`; `icacls.exe`; Python đẩy đám mây; `supervise`; `devtunnel host`. Danh sách này đóng |
| `fn kill\(pid: i32` | 0 | 0 | 1 | khai báo lời gọi hệ thống |
| `unsafe \{ kill\(pid` | 0 | 0 | 1 | lời gọi trong hàm tắt của Linux |
| `TerminateProcess\(` | 0 | 0 | 2 | khai báo; lời gọi trong hàm tắt của Windows |
| `WaitForSingleObject\(` | 0 | 0 | 3 | khai báo; hỏi đã thoát chưa; chờ sau khi tắt |

Không dùng mẫu `fn kill\(` trần, vì #1874 có hàm cùng tên trên tay cầm của tunnel. Danh sách đóng của `Command::new\(` chặn mọi cách tắt bằng chương trình ngoài, dù viết tên nào: người soạn đã thử ba cách trong cột đột biến của T10, cả ba đều làm phép đếm lệch (05:41Z 24-12-2026).

Theo năm vế L6 của `soan-spec`: (a) mẫu đòi 0 dòng có vế dương cho **từng** nền, là bốn mẫu cuối; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

### 6.5. Chạy trên Windows và nghiệm thu cuối

Dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Cách này đã dùng được cho các bản thử trước của cùng bộ ca.

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang phục vụ:** bản `dkmt-hostd.exe`, thư mục cấu hình, tệp trạng thái và cổng riêng, chế độ `direct`. (1) `start` ⇒ khoẻ, tệp có mã. (2) Sửa tệp thành dạng cũ: bỏ mã, giờ lệch ⇒ `start` thay cầu nối, PID mới, tệp có mã. (3) `start` lần nữa ⇒ PID không đổi. (4) `stop` ⇒ cổng trống. (5) Trong tệp ấy đặt `mcpPid` bằng PID của `csrss.exe`, không mã ⇒ `start` khoẻ; rồi `stop`. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 845 dòng theo `git diff --numstat`, cộng khoảng 25 dòng tài liệu; chừa thêm cho phần sửa khi chạy thật trên Windows. Bản cũ xin 850; tăng vì thêm ca cho các nhánh S11 nêu. Tách tiếp thì `start` và `stop` dùng hai phép nhận diện khác nhau trên cùng một tệp.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 2 tệp, 930 dòng thêm.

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

| `class_slug` | Số lượt ở packet cũ | Tính ở đây |
|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | 4 | 2 |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | 3 | 2 |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | 2 | 2 |

Vì thế mỗi lần một lớp ấy xuất hiện lại đều cần mục sổ `xet_lai_cach_lam` mới, và lần thứ ba ở packet này là dừng cứng.

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; suy từ đọc mã và từ giờ lưu sai.
- Trên ASUS chưa chạy gì. Kết quả trên DESKTOP: xem §1. Nghiệm thu cuối ở §6.5 chưa chạy.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm (02:21Z 24-12-2026). Đo trước khi cài. Nếu ngoài các nơi cài đã biết thì `start` báo `KhongRo` và cần dừng cầu nối cũ bằng tay.
- Độ dài cửa sổ "tunnel vừa mở, chưa ghi PID" trên máy thật.
- Không cổng nào của kho chạy test Rust. Lệnh đo cho từng tệp: `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'`, lúc 05:28Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

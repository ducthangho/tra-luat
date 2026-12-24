tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh r4 — Chỉ tắt tiến trình khi chứng minh được là của mình

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh`
- `packet_issue`: 1867, phần A. Phần B (review an ninh #1844) không thuộc đặc tả này.
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 02:58Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **bản PowerShell** = `scripts/devtunnel-host.ps1` cùng skill; **tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối; **tệp cũ** = tệp trạng thái chưa có mã khởi động.

## 0. Thay đổi so với r3

Đây là revision thu hẹp theo `ADR-0069` Q3 mục 1. Không có r5.

**Bỏ mục tiêu 3 của r3**: *"Không nhận nhầm `devtunnel` khác, không để hai tunnel của mình chạy cùng lúc"*. Phần ấy gồm cách luồng tunnel nhận lại tunnel, cách `status` và `refresh-token` nhìn tunnel. Nó sang packet kế nhiệm; xem §4. Không thêm mục tiêu nào.

| Lớp còn mở ở lượt 3 | Bất biến | Cách đóng |
|---|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` (S02) | `start` không bao giờ tắt tunnel, và không đổi tunnel, cổng hay chế độ khi còn thứ gì chạy | r3 của #1871 cho `start` từ chối thay vì tự chuyển. Vì thế bỏ hẳn bước 5 của r3, nơi ba hở của S02 nằm. Chỉ `stop` tắt tunnel, sau khi cầu nối đã thoát và đã đọc lại tệp. Cửa sổ "tunnel vừa mở, chưa ghi PID" được khai ở §4 kèm cách kiểm |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` (S11) | Mỗi quy tắc ở §2 có một ca và một đột biến đã chạy thử | Bớt quy tắc ở §2: bỏ so `boot_id` riêng, bỏ luật riêng cho `node` lệch giờ, bỏ tự chuẩn hoá chuỗi đường dẫn. Phân loại là một hàm thuần, thử bằng bảng ở T3. Hai nhánh S11 nêu (mã khớp nhưng tên đã đổi; tệp cũ có tên khác) nằm ở T1 và T3; nhánh `refresh-token` đi theo mục tiêu 3 |

## 1. nguon_cap_viec

Issue #1867. Chủ kho chốt trong phiên `session_015GtxraFkPSaDHtQF83oYdM` ngày 24-12-2026: "Q1-Q6 theo khuyến nghị", rồi "Q1-Q2 theo khuyến nghị" sau review r1: tách #1871 làm trước, và khi tunnel không rõ thì giữ nguyên, báo lỗi, không mở tunnel thứ hai. Đặc tả không phải lease.

### Phép đo nền (24-12-2026, UTC)

| Điều đo | Kết quả | Lúc |
|---|---|---|
| `is_ours` trên master `bbe8290` | chỉ so PID còn sống và tên tệp; cầu nối chấp nhận `dkmt-hostd` và `node` | 02:18Z |
| Hai trường `*StartFileTimeUtc` trong mã Rust | không nơi nào gán hay so | 02:18Z |
| Tệp trạng thái đang dùng của ASUS và DESKTOP | PID cầu nối và tunnel đều sống, đúng tên; giờ lưu khác 0 nhưng **không khớp** giờ thật ở cả 4 tiến trình | 02:19Z |
| Đường dẫn trên DESKTOP | `scripts\dkmt-hostd.exe` của skill, `~\.local\bin\devtunnel.exe` | 02:21Z |
| Đổi tên `.exe` đang chạy trên DESKTOP | `QueryFullProcessImageNameW` trả tên **mới** (`….exe.old`) | 02:56Z |
| Mở `lsass`, `csrss`, `MsMpEng`, `services` với quyền chỉ đọc trên DESKTOP | cả bốn đều không mở được | 02:56Z |
| Tiến trình đã chết nhưng tiến trình cha còn giữ handle, trên DESKTOP | vẫn mở được, đọc đường dẫn thì lỗi | 02:56Z |

### Bản thử (24-12-2026, UTC)

Người soạn đã viết thử toàn bộ §2 trên bản thử của #1871, ngoài kho. Kết quả:

- Linux: 39/39 ca đạt, chạy 10 lần liền, có tắt tiến trình thật do ca mở, trong lúc cổng 18765 và 18766 bị một tiến trình khác giữ (04:31Z). 45 đột biến đều làm đúng ca đích đỏ (04:25Z).
- Windows thật (DESKTOP): 41/41 ca đạt, gồm T9 và G16 của #1871, chạy 3 lần liền, một ca `#[ignore]` là tiến trình thử (04:34Z, SHA-256 tệp test `3246f98e4360d15e84e5e1b75d2764aa11a6acb5126c7fe2304e62ae2d032bfc`). Năm đột biến riêng của Windows đều làm đúng ca T1, T2, T9 đỏ. Cầu nối đang phục vụ giữ nguyên PID trước và sau. Lượt trước đó (04:17Z) đỏ 8 ca vì ca giữ cổng thật 18765; §6 nay cấm ca dùng cổng cố định.

Bản thử không nằm trong kho và không thay cho nghiệm thu; nó chỉ là căn cứ cho số dòng ở §3 và bảng ca ở §6.

## 2. Hợp đồng hành vi

Mọi lần đọc và ghi tệp trạng thái dùng hàm của #1871. Bước nào của `start`, `stop`, `supervise` không nhắc ở đây thì giữ như §2 của `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md`.

### 2.1. Mã khởi động

- Tệp trạng thái thêm hai trường chuỗi `mcpStartId`, `tunnelStartId`. Windows: `windows:<pid>:<giờ tạo tiến trình, FILETIME>`. Linux: `linux:<boot_id>:<pid>:<trường 22 của /proc/<pid>/stat>`, tách trường sau dấu `)` cuối cùng.
- Mã chỉ có giá trị khi đúng tiền tố của nền đang chạy và PID trong mã bằng PID lưu cùng vai. Không thì coi như không có mã.
- PID, mã và `*StartFileTimeUtc` của một vai luôn đổi cùng nhau trong một lần cập nhật. Gán: Windows ghi giờ thật, Linux ghi 0. Xoá: cả ba về trống hoặc 0.
- Hai nơi gán: `supervise` cho chính nó, luồng tunnel cho tunnel vừa mở. Không đọc được giờ thì vẫn ghi PID, mã để rỗng, giờ 0, và báo ra stderr.

### 2.2. Ba kết luận

Một hàm phân loại dùng cho `start`, `stop` và luật từ chối của #1871. Xét theo thứ tự, dừng ở dòng đầu tiên khớp:

| # | Điều kiện | Kết luận |
|---|---|---|
| 1 | PID bằng 0, hoặc bằng chính tiến trình đang hỏi | `KhongCon` |
| 2 | Không có tiến trình. Windows: `ERROR_INVALID_PARAMETER`; Linux: `ENOENT` hoặc `ESRCH` | `KhongCon` |
| 3 | Đã thoát. Windows: `WaitForSingleObject(h, 0)` trả `WAIT_OBJECT_0`; Linux: trạng thái `Z` hoặc `X` | `KhongCon` |
| 4 | Windows, không mở được: tra PID trong bảng tiến trình (`CreateToolhelp32Snapshot`). Không có PID, hoặc tên chắc chắn khác | `KhongCon` |
| 5 | Không mở được mà dòng 4 không loại được, hoặc không đọc được giờ hay `boot_id` | `KhongRo` |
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

So đường dẫn: `canonicalize` cả hai vế rồi so bằng; vế nào lỗi thì coi là khác. Linux cắt đuôi ` (deleted)` trước. Trên Windows `canonicalize` trả đường dẫn thật của hệ thống tệp, nên không tự xử lý chữ hoa hay tiền tố `\\?\`.

Dòng 4 yếu hơn mã khởi động. Rủi ro còn lại, chấp nhận: PID cũ bị cấp lại đúng cho một `dkmt-hostd` hay `devtunnel` khác chạy từ cùng bản cài. Chỉ xảy ra khi PID ấy chưa có mã; cầu nối hay tunnel do bản mới mở thì luôn có mã.

### 2.4. Tắt tiến trình

- Chỉ tắt khi `CuaMinh`. `KhongCon` là đã xong. `KhongRo` là lỗi với thông báo ở §2.6.
- Windows: mở một handle có thêm `PROCESS_TERMINATE`, phân loại lại trên chính handle ấy, `TerminateProcess`, rồi chờ trên cùng handle. Không dùng `taskkill`. Kết quả tính theo việc chờ, không theo giá trị `TerminateProcess` trả về.
- Linux: phân loại lại ngay trước khi gửi `SIGKILL` bằng lời gọi hệ thống `kill`, không sinh lệnh `kill`. Khe giữa hai bước ấy còn lại; tài liệu ghi rõ.
- Chờ tối đa 10 giây tới khi tiến trình thoát; zombie tính là đã thoát. Quá hạn, hoặc không đủ quyền, là lỗi; PID và mã giữ nguyên.

### 2.5. Các lệnh

**Luật từ chối của #1871** (§2.3 ở đó): *còn chạy* đổi thành "kết luận khác `KhongCon`", cho cả hai vai.

**`start`**, thêm vào trình tự của #1871:

- Ngay sau khi đọc tệp, ở cả hai chế độ: phân loại cầu nối và tunnel. Vai nào `KhongRo` thì dừng với thông báo ở §2.6. Lúc này chưa gọi `devtunnel`, chưa tắt gì, chưa ghi gì.
- Chỉ dùng lại cầu nối khi đạt mọi điều kiện của #1871 **và** cầu nối là `CuaMinh` với mã khởi động có giá trị. Cầu nối từ tệp cũ vì thế được thay một lần; các lần sau dùng lại bình thường.
- Phải thay cầu nối thì theo đúng thứ tự: tắt theo §2.4; thử giữ cổng `127.0.0.1:<port>` tối đa 5 giây rồi thả; xoá PID và mã của cầu nối cũ; sinh tiến trình nền. Cổng vẫn bị chiếm thì lỗi nêu số cổng, không sinh, và PID cũ còn trong tệp; người dùng tìm chương trình đang giữ cổng rồi xử lý.
- Không đụng tới tunnel. Tunnel đang chạy được tiến trình nền mới nhận lại như hiện nay.

**`stop`**: cầu nối trước, tunnel sau.

- Tắt cầu nối lỗi thì dừng ngay: không đụng tunnel, tệp giữ nguyên, thoát mã khác 0.
- Xong cầu nối thì xoá PID và mã của nó, lấy tunnel từ bản **vừa đọc lại**, rồi tắt theo §2.4.
- Tắt tunnel lỗi thì giữ PID tunnel, thoát mã khác 0; phần cầu nối đã xong vẫn được ghi.

**`refresh-token`, `status`, và cách luồng tunnel nhận lại tunnel** giữ `is_ours` như hiện nay. `refresh-token` khi phải chạy lại `start` thì trả đúng lỗi của `start`.

Vì `start` là nơi duy nhất sinh tiến trình nền và nó dừng khi tunnel `KhongRo`, không có tunnel thứ hai nào được mở cạnh một tunnel không rõ.

### 2.6. Thông báo khi không rõ

Nêu: vai, PID, tên chương trình nếu đọc được, đường dẫn tệp trạng thái, và hai cách xử lý:

- PID đúng là cầu nối hay tunnel cũ của máy này: tắt nó rồi chạy lại lệnh.
- PID là chương trình khác: **không tắt**; đặt `mcpPid` hoặc `tunnelPid` trong tệp ấy về 0 rồi chạy lại lệnh.

Không chứa token, `localSecret` hay địa chỉ tunnel.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Không thêm thư viện, nên `Cargo.toml` và `Cargo.lock` không đổi.

Dòng thêm theo `git diff --numstat` giữa bản thử của #1871 và bản thử của packet này (04:25Z 24-12-2026):

| Khối | Dòng thêm |
|---|---|
| Mã: phân loại và lưu mã khởi động 169, Windows 141, Linux 68, thân các lệnh 38 | 416 |
| Ca, gồm sửa đồ giả và dữ liệu ca của #1871 | 323 |
| Tài liệu, ước lượng | 25 |
| Tổng | khoảng 765 |

**Thứ tự:** sau #1871, mà #1871 sau PR #1863. Chỉ cấp lease khi #1871 đã merge, base lấy từ master sau đó.

## 4. ngoai_pham_vi

**Sang packet kế nhiệm** (mục tiêu 3 của r3). Mở Issue cho nó: E2, chờ chủ kho. Nội dung: luồng tunnel, `status` và `refresh-token` dùng hàm phân loại ở §2.2 thay cho `is_ours`; ghi mã khởi động khi nhận lại tunnel từ tệp cũ; xử lý tunnel `KhongRo` khi tiến trình nền đang chạy. Tới lúc ấy còn các giới hạn có sẵn từ trước:

- PID tunnel cũ rơi đúng vào một `devtunnel` khác thì tiến trình nền tưởng tunnel của mình còn chạy và không mở tunnel; `status` vẫn báo `TunnelReady: true`. Cách xử lý: `stop` rồi `start`. `stop` không tắt `devtunnel` kia vì mã lệch.
- Tunnel nhận lại từ tệp cũ không có mã, nên `stop` nhận ra nó theo §2.3.

**Giới hạn khai thẳng:**

- **Tunnel vừa mở, chưa ghi PID.** Tiến trình nền mở `devtunnel` rồi mới ghi PID. `stop` hay `start` tắt tiến trình nền đúng khoảng ấy, bình thường rất ngắn, thì một `devtunnel` còn sống mà tệp không có PID của nó. `stop` không thấy nó; tiến trình nền mới có thể mở thêm một tunnel nữa. Cách kiểm sau `stop`: Windows `Get-Process devtunnel -ErrorAction SilentlyContinue | Select-Object Id,Path,StartTime`; Linux `pgrep -af 'devtunnel host'`. Còn dòng nào là tunnel của máy này thì tắt bằng tay. Tài liệu ghi cách này.
- Desktop Commander con. Trên Windows, cầu nối Rust chết thì Job Object có sẵn trong `bridge.rs` dọn con. Khi tắt cầu nối `node` cũ, hoặc tắt cầu nối trên Linux, tiến trình con có thể còn lại. Tài liệu ghi cách kiểm.
- Linux, tệp cũ, PID rơi vào tiến trình của người dùng khác: không đọc được đường dẫn nên là `KhongRo`, xử lý theo §2.6.

**Không làm:**

- Ghi tệp trạng thái đồng thời: #1871.
- Bản PowerShell: không sửa. Khi có `dkmt-hostd.exe` nó chỉ gọi chương trình này. Khi bị ép chạy bằng `DKMT_FORCE_PS_HOST=1`, `stop` của nó không nhận ra cầu nối Rust nhưng vẫn đặt PID về 0. Tài liệu ghi: không trộn hai bản.
- Dọn tệp trạng thái thứ hai đã cũ trên ASUS.
- Cài bản mới lên ASUS và DESKTOP: E4, bước riêng, từng máy một. Thứ tự lúc cài: `stop` bằng bản cũ, thay tệp, rồi `start`, trong một script. Đổi tên `.exe` khi cầu nối cũ còn chạy với tệp cũ thì `start` báo `KhongRo`.
- Khe giữa lúc kiểm chữ ký và lúc chạy `devtunnel.exe`: phần B của #1867.
- Đưa test Rust vào CI: đề xuất packet riêng.

## 5. muc_tieu

Giữ số thứ tự của r3 để đối chiếu; mục 3 đã bỏ.

- 1: Không tắt tiến trình không phải của mình (tệp 1).
- 2: Vẫn tắt và thay được cầu nối, tunnel của mình, kể cả từ tệp trạng thái cũ (tệp 1).
- 4: Không chứng minh được thì báo rõ, không mất PID, và máy vẫn khởi động lại được sau khi PID cũ rơi vào tiến trình hệ thống (tệp 1).
- 5: Tài liệu nói đúng hành vi, cách xử lý bằng tay và các giới hạn (tệp 2).

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor, dùng chỗ thay được của #1871. Chỗ ấy thêm ba việc: nhìn một PID, liệt kê nơi cài đã biết, tắt một tiến trình; và bỏ việc tắt theo tên cũ. Bước kiểm cổng của `start` giữ cổng qua chính chỗ giữ cổng của #1871. Phép kết luận là hàm thuần nhận điều đã nhìn thấy và danh sách nơi cài; hàm lập danh sách ấy nhận thư mục skill và thư mục nhà qua tham số. Ca không đổi biến môi trường, không chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ.

**Ca không giữ, không thử một cổng cố định nào**, theo đúng luật ở §6 của đặc tả #1871: đồ giả trả listener trên cổng do hệ thống cấp, và "cổng bị chiếm" do đồ giả trả lỗi. Bộ ca phải đạt cả khi 18765 đang bị chương trình khác giữ.

**Tiến trình thử:** chép chính tệp test sang thư mục tạm với tên `dkmt-hostd`, `devtunnel` hoặc `node`, rồi chạy nó với một ca `#[ignore]` chỉ ngủ. Đợi tới khi đọc đúng đường dẫn mới đo. Mỗi ca tự tắt tiến trình mình mở, kể cả khi ca đỏ. Ngoài các tiến trình ấy, ca chỉ được **nhìn** PID của chính tiến trình test.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1,2 | Tiến trình thật, cả hai vai. Mã cùng PID nhưng lệch giờ ⇒ `stop` thành công, tiến trình **vẫn sống**, PID về 0. Tệp cũ, đúng tên, nơi lạ ⇒ `stop` lỗi, tiến trình sống. Tệp cũ, nơi đã biết ⇒ `CuaMinh`. Mã khớp, tệp chương trình đã đổi tên thành tên khác hẳn ⇒ `stop` tắt được, PID về 0 | Bỏ so mã; xét tên khi mã khớp; không tắt |
| T2 · 1,2 | Hàm tắt thật. Tắt xong trả về sớm hơn hạn dù cha chưa thu hồi, và nhìn lại là đã thoát. Tắt lần hai ⇒ thành công. Phép kiểm trả "không phải của mình" ⇒ lỗi, tiến trình sống. Phần chờ là hàm riêng: hết hạn mà tiến trình còn sống ⇒ lỗi. Linux: dòng `stat` có tên `a) b) c` ⇒ đọc đúng trường 22 | Bỏ xét zombie hoặc `WAIT_OBJECT_0`; tìm dấu `)` đầu tiên; bỏ kiểm lại; không chờ; quá hạn vẫn báo xong |
| T3 · 1,2,4 | Bảng phân loại, mỗi dòng xét cho **cả hai** vai: không còn; không rõ, có và không có mã; không mở được với bảng tiến trình lỗi, không có PID, trả `svchost.exe`, `DKMT-hostd.exe`, `devtunnel.exe`; mã khớp nhưng không đọc được đường dẫn; mã lệch dù đúng nơi cài và đúng giờ; tệp cũ có giờ khớp; giờ lệch ở nơi đã biết (trạng thái của hai máy thật); `node` với giờ 0 và giờ âm; `dkmt-hostd.exe.old` nơi lạ; tên khác; không đọc được đường dẫn; mã mang PID khác; mã sai tiền tố. Thêm: PID 0 và PID của chính mình ⇒ `KhongCon`; danh sách nơi cài thật của vai cầu nối không có `node`; liên kết tới cùng tệp ⇒ bằng nhau; hai đường dẫn không tồn tại ⇒ khác | Bỏ hoặc đổi từng dòng của §2.2 và §2.3; nhận giờ âm; đòi tên bằng đúng; phân biệt hoa thường; thêm `node` vào nơi cài; so chuỗi thay cho `canonicalize`; bỏ so PID hoặc tiền tố của mã |
| T4 · 4 | `start` với một vai `KhongRo`, vai kia `CuaMinh`, ở cả hai chế độ ⇒ lỗi, byte không đổi, 0 lời gọi ra ngoài. Thông báo có PID, tên chương trình, đường dẫn tệp, đúng tên trường của vai, câu không tắt chương trình khác; không có token, `localSecret`, địa chỉ | Bỏ kiểm; chỉ kiểm cầu nối; bỏ tên trường |
| T5 · 4 | `stop`: cầu nối `KhongRo` ⇒ lỗi, byte không đổi, tunnel không bị đụng. Tunnel `KhongRo` ⇒ lỗi, cầu nối đã tắt và đã xoá PID cùng mã, PID tunnel còn. Tắt cầu nối lỗi ⇒ byte không đổi, tunnel không bị đụng | Bỏ qua `KhongRo`; bỏ qua lỗi tắt; tắt tunnel trước; chưa ghi phần cầu nối đã xong. Ca `stop` của #1871 bắt thêm: không đọc lại tunnel |
| T6 · 2,4 | `/health` luôn khoẻ. Mã khớp ⇒ dùng lại, không sinh. Tệp cũ `CuaMinh` ⇒ tắt một, sinh một, tunnel còn nguyên PID. Mã lệch ⇒ không tắt gì, sinh một. Đồ giả báo cổng bị chiếm ⇒ lỗi có số cổng, không sinh, PID cũ còn trong tệp; cổng trống lại ⇒ sinh một | Dùng lại khi chưa có mã; dùng lại khi không phải của mình; bỏ kiểm cổng; xoá PID trước khi kiểm cổng; `start` tắt tunnel |
| T7 · 2 | `supervise` ghi mã bằng mã thật của tiến trình test; giờ khác 0 đúng khi là Windows. Luồng tunnel ghi mã và giờ của con; không đọc được ⇒ PID có, mã rỗng, giờ 0, có cảnh báo. `stop` xong ⇒ cả ba trường của hai vai trống | Sót mã ở từng nơi gán; sót khi xoá; bỏ cảnh báo |
| T8 · 1,4 | Đổi `tunnelId`. Tunnel thành `KhongRo` trong lúc xin token ⇒ từ chối, `tunnelId` cũ còn, không sinh. Cả hai PID đã sang chương trình khác (mã lệch) dù đúng tên ⇒ cho đổi, sinh một, không tắt gì | Chỉ từ chối khi `CuaMinh`; từ chối theo tên |
| T9 · 1,2,4 | Chỉ Windows, với tiến trình thử. Tra bảng tiến trình theo PID của nó ⇒ đúng `devtunnel.exe`; nó thoát và mọi handle đã đóng ⇒ bảng không có PID. Mã lỗi khi mở: 87 ⇒ không còn; 5 ⇒ dùng kết quả tra bảng | Đọc sai trường của bảng; bỏ qua bảng; coi mọi mã lỗi là không còn |
| T10 · 1,5 | Quét tĩnh theo lệnh dưới bảng: `taskkill` không phân biệt hoa thường 0 dòng (nền 1); `Command::new\("kill"\)` 0 dòng (nền 1); `TerminateProcess\(` và `WaitForSingleObject\(` mỗi mẫu ít nhất 2 dòng, là khai báo và lời gọi (nền 0). `references/devtunnel.md` nêu đủ: ba kết luận; hai cách xử lý ở §2.6; khe trên Linux; cửa sổ tunnel chưa ghi PID và lệnh kiểm; Desktop Commander con; thứ tự `stop`, thay tệp, `start` khi cập nhật; không trộn với bản PowerShell. Reviewer đọc từng câu đối chiếu mã | Trả lại `taskkill`; trả lại lệnh `kill`; xoá từng câu tài liệu |
| T11 · 1,2,4 | Mọi ca của base và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

Lệnh quét của T10, chỉ xét phần mã trước ca: `sed '/^mod tests {/,$d' <supervisor> | rg -n '<mẫu>'`. Theo L6 của `soan-spec`: (a) có vế dương; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

T1–T8 chạy trên cả hai nền. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. Đột biến của phần riêng một nền chạy trên nền ấy. Ca của #1871 giữ nguyên phép so; chỉ dữ liệu và đồ giả được bổ sung mã khởi động.

**Cách chạy trên Windows, đã thử được:** dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Bộ ca của `bbe8290` đạt 17/17 trên DESKTOP (02:56Z 24-12-2026, SHA-256 `756e0da3…`).

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang phục vụ:** bản `dkmt-hostd.exe`, thư mục cấu hình, tệp trạng thái và cổng riêng, chế độ `direct`. (1) `start` ⇒ khoẻ, tệp có mã. (2) Sửa tệp thành dạng cũ: bỏ mã, giờ lệch ⇒ `start` thay cầu nối, PID mới, tệp có mã. (3) `start` lần nữa ⇒ PID không đổi. (4) `stop` ⇒ cổng trống. (5) Trong tệp ấy đặt `mcpPid` bằng PID của `csrss.exe`, không mã ⇒ `start` khoẻ; rồi `stop`. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

Vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, chưa duyệt (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: bản thử thêm 739 dòng theo `git diff --numstat`, cộng khoảng 25 dòng tài liệu; chừa thêm cho phần sửa khi chạy thật trên Windows. Đã bỏ mục tiêu 3 và tách #1871. Tách tiếp thì `start` và `stop` dùng hai phép nhận diện khác nhau trên cùng một tệp.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 2 tệp, 850 dòng thêm.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được, và việc phải tách theo `ADR-0069` Q3 mục 2.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4. Không có r5: review còn finding phải vá thì tách theo `ADR-0069` Q3 mục 2, không hỏi.
- Cần thêm tệp ngoài §3: dừng và tách như trên.
- E2: vượt mức ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.
- E4: phép thử buộc phải dừng cầu nối đang phục vụ của ASUS hay DESKTOP; kèm lệnh chính xác, máy đích, cách hoàn tác.

## 9. pham_vi_e

Chạm E4: chương trình giữ đường điều khiển máy thật. Không chạm E5: không sửa cổng hay thẩm quyền nào. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: #1844 không có review nào để kế thừa. Lớp của chính packet này, đếm qua các lượt, nằm ở `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/`.

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; suy từ đọc mã và từ giờ lưu sai.
- Trên ASUS chưa chạy gì. Nghiệm thu cuối trên DESKTOP ở §6 (cầu nối thử thật) chưa chạy.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm (02:21Z 24-12-2026). Đo trước khi cài. Nếu ngoài các nơi cài đã biết thì `start` báo `KhongRo` và cần dừng cầu nối cũ bằng tay.
- Độ dài cửa sổ "tunnel vừa mở, chưa ghi PID" trên máy thật.
- Không cổng nào của kho chạy test Rust. Đếm dòng khớp `cargo|dkmt` không phân biệt hoa thường trên master `f3dd70f` lúc 04:06Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

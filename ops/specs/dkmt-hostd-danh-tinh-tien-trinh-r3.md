tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh r3 — Chỉ tắt hoặc nhận lại tiến trình khi chứng minh được là của mình

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh`
- `packet_issue`: 1867, phần A. Phần B (review an ninh #1844) không thuộc đặc tả này.
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 02:58Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **bản PowerShell** = `scripts/devtunnel-host.ps1` cùng skill; **tiến trình nền** = `dkmt-hostd supervise`, tức cầu nối.

## 0. Thay đổi so với r2

Lượt 2 xếp 11 trong 14 finding là đã vá thật. Ba finding còn lại:

| Finding | Cách xử lý ở r3 |
|---|---|
| S02 | §2.5: sau khi cầu nối đã thoát thì đọc lại tunnel từ đĩa rồi mới xử lý, ở cả `start` và `stop`; nói rõ bước nào xoá PID nào |
| S04 | §2.5, T15: `refresh-token` tách riêng chế độ `direct` |
| S11 | §6: thêm nhánh cho T3, T9, T10, T12, T16 |

Kèm theo: §7 xin mức 750 thay cho 650 vì có thêm ca; các bước khớp với r2 của #1871.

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

## 2. Hợp đồng hành vi

Mọi lần ghi tệp trạng thái dùng `update_host_state` của #1871.

### 2.1. Mã khởi động

- Tệp trạng thái thêm hai trường chuỗi `mcpStartId`, `tunnelStartId`. Windows: `windows:<pid>:<giờ tạo tiến trình, FILETIME>`. Linux: `linux:<boot_id>:<pid>:<trường 22 của /proc/<pid>/stat>`, tách trường sau dấu `)` cuối cùng.
- Mã chỉ có giá trị khi đúng dạng của nền đang chạy và PID trong mã bằng PID lưu cùng vai. Không thì coi như không có mã. Nhờ vậy, khi bản cũ hoặc bản PowerShell đổi PID mà để sót mã, mã sót không được dùng.
- Gán PID thì gán mã trong cùng một lần cập nhật; xoá PID thì xoá mã và `*StartFileTimeUtc`. Trên Windows ghi luôn `*StartFileTimeUtc` bằng giờ thật; trên Linux ghi 0.
- Không đọc được giờ của tiến trình vừa sinh thì để mã rỗng, `*StartFileTimeUtc` bằng 0, và báo ra stderr.

### 2.2. Ba kết luận

Một hàm phân loại dùng chung cho tắt, nhận lại tunnel, `start`, `status`, `refresh-token`. Xét theo thứ tự, dừng ở dòng đầu tiên khớp:

| # | Điều kiện | Kết luận |
|---|---|---|
| 1 | PID bằng 0, hoặc bằng chính tiến trình đang hỏi | `KhongCon` |
| 2 | Linux, mã có giá trị, `boot_id` khác hiện tại (so trước khi mở `/proc/<pid>`) | `KhongCon` |
| 3 | Không có tiến trình: Windows `ERROR_INVALID_PARAMETER`; Linux `ENOENT` hoặc `ESRCH` | `KhongCon` |
| 4 | Đã thoát: Windows `WaitForSingleObject(h, 0)` trả `WAIT_OBJECT_0`; Linux trạng thái `Z` hoặc `X` | `KhongCon` |
| 5 | Windows, không mở được do quyền: tra PID trong bảng tiến trình (`CreateToolhelp32Snapshot`). PID không có, hoặc tên chắc chắn khác | `KhongCon` |
| 6 | Không mở được mà dòng 5 không loại được, hoặc không đọc được giờ | `KhongRo` |
| 7 | Mã có giá trị và bằng mã thật | `CuaMinh` |
| 8 | Mã có giá trị nhưng khác mã thật | `KhongCon` |
| 9 | Không có mã | theo §2.3 |

- Dòng 7 không xét tên: PID cùng giờ khởi động đã xác định đúng một tiến trình, kể cả khi tệp `.exe` đã bị đổi tên.
- **Tên chắc chắn khác**: đọc được tên, và tên sau khi bỏ đuôi `.exe`, không phải `node` (với vai cầu nối) và không bắt đầu bằng `dkmt-hostd` (vai cầu nối) hay `devtunnel` (vai tunnel), không phân biệt hoa thường. `dkmt-hostd.exe.old` vì thế không bị loại. Bảng tiến trình chỉ dùng để loại trừ, không bao giờ để kết luận `CuaMinh`.
- Đọc đường dẫn phải nới bộ đệm khi thiếu chỗ. Lỗi đọc không được đổi thành chuỗi rỗng.
- Hàm phân loại chỉ xin quyền đọc và chờ (`PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`).

### 2.3. Tệp chưa có mã khởi động

Xét theo thứ tự:

1. Windows, `*StartFileTimeUtc` lớn hơn 0 và bằng đúng giờ thật ⇒ `CuaMinh`, kể cả `node`. Đây là tệp do bản PowerShell ghi. Giờ tạo tiến trình chính xác tới 100 ns nên chặt ngang mã khởi động.
2. Tên chắc chắn khác ⇒ `KhongCon`.
3. Windows, tên là `node`, `*StartFileTimeUtc` lớn hơn 0 nhưng lệch ⇒ `KhongCon`. Lý do: chỉ bản PowerShell ghi PID của `node`, và nó ghi PID cùng giờ; bản Rust chỉ ghi PID của `dkmt-hostd`. Giờ lệch nghĩa là PID đã sang tiến trình khác. Không có tiến trình nào bị tắt ở nhánh này; nếu suy luận sai, cầu nối cũ còn giữ cổng và `start` dừng ở bước kiểm cổng.
4. Tên không phải `node` và đường dẫn bằng một nơi cài đã biết ⇒ `CuaMinh`. Với vai cầu nối: `current_exe()`, `<skill>/scripts/dkmt-hostd` và `~/.dkmt/bin/dkmt-hostd` (thêm `.exe` trên Windows). Với vai tunnel: kết quả `find_executable`.
5. Còn lại ⇒ `KhongRo`.

So đường dẫn: Linux cắt đuôi ` (deleted)` trước; rồi `canonicalize` từng vế, vế nào lỗi thì giữ nguyên; Windows bỏ tiền tố `\\?\` (dạng `\\?\UNC\` thành `\\`), đổi `/` thành `\`, so sau `to_lowercase()` để đúng với tên thư mục tiếng Việt.

Dòng 4 yếu hơn mã khởi động. Rủi ro còn lại, chấp nhận: hai cầu nối cùng bản cài mà PID bị cấp lại đúng cho nhau.

### 2.4. Tắt tiến trình

- Chỉ tắt khi `CuaMinh`.
- Windows: mở một handle có thêm `PROCESS_TERMINATE`, phân loại lại trên chính handle ấy, `TerminateProcess`, rồi chờ trên cùng handle. Không dùng `taskkill`. `TerminateProcess` báo lỗi nhưng tiến trình đã thoát thì tính là xong. Mở handle mà hệ thống báo tiến trình không còn cũng là xong. Không xin được quyền tắt thì là lỗi.
- Linux: phân loại lại ngay trước khi gửi `SIGKILL` bằng lời gọi hệ thống `kill`, không sinh lệnh `kill`. `ESRCH` là đã chết. Khe giữa hai bước còn lại, tài liệu ghi rõ.
- Chờ tối đa 10 giây tới khi hàm phân loại thấy tiến trình đã thoát; zombie tính là đã thoát. Quá hạn mà còn sống thì là lỗi, và PID cùng mã được giữ nguyên.

### 2.5. Các lệnh

**`start`**, theo đúng thứ tự:

1. Phân loại cầu nối; phân loại tunnel ở cả hai chế độ. Vai nào `KhongRo` thì dừng với lỗi: chưa tắt gì, chưa gọi `devtunnel`, chưa sửa tệp trạng thái.
2. Chế độ `devtunnel`: chuẩn bị tunnel và token như hiện nay.
3. Dùng lại cầu nối khi đạt mọi điều kiện hiện có của #1871 **và** cầu nối là `CuaMinh` với mã khởi động có giá trị. Tệp cũ chưa có mã vì thế luôn được thay một lần; các lần sau dùng lại bình thường.
4. Không dùng lại thì tắt cầu nối `CuaMinh`, xoá PID và mã của **cầu nối**.
5. Chuyển sang `direct`, hoặc `tunnelId` vừa đổi: **đọc lại** PID và mã tunnel từ đĩa, phân loại lại, rồi mới xử lý. Lý do: trước khi thoát, tiến trình nền có thể vừa mở và ghi một tunnel mới. `CuaMinh` thì tắt rồi xoá PID và mã của **tunnel**; `KhongCon` thì chỉ xoá; `KhongRo` thì dừng với lỗi, giữ PID, không sinh cầu nối. Bước này chạy cả khi cầu nối được dùng lại.
6. Nếu phải thay cầu nối: thử giữ cổng `127.0.0.1:<port>` tối đa 5 giây. Vẫn bị chiếm thì dừng với lỗi, không sinh tiến trình; cầu nối cũ `KhongCon` thì PID của nó vẫn còn trong tệp. Cổng trống thì xoá PID và mã của cầu nối cũ nếu còn, không đụng tới tunnel, rồi sinh tiến trình nền.

**`stop`**: cầu nối trước, tunnel sau. Cầu nối `KhongRo` hoặc tắt không được thì dừng ngay, không đụng tunnel, giữ mọi PID, thoát mã khác 0. Cầu nối đã thoát thì xoá PID và mã của nó, **đọc lại** tunnel từ đĩa, phân loại lại, rồi xử lý như bước 5. Tunnel `KhongRo` thì giữ PID tunnel, thoát mã khác 0. `KhongCon` không phải lỗi.

**Luồng tunnel** của tiến trình nền, mỗi vòng:

- `CuaMinh`: nhận lại. Kết luận nhờ §2.3 thì ghi mã khởi động ngay.
- `KhongCon`: mở tunnel mới, ghi PID và mã.
- `KhongRo`: không mở, không đổi PID, báo ra stderr tối đa mỗi phút một lần, 5 giây sau xét lại. Tiến trình lạ kết thúc thì tự về nhánh `KhongCon`.

**`status`**: `TunnelReady` chỉ đúng khi `CuaMinh`. Tên và kiểu trường đầu ra không đổi.

**`refresh-token`**, xét chế độ trước:

- `direct`: không xét tunnel, không xử lý token. Cầu nối khoẻ thì không gọi `start`; không khoẻ thì gọi.
- `devtunnel`: cầu nối khoẻ và tunnel `CuaMinh` thì chỉ xử lý token. Cầu nối khoẻ và tunnel `KhongRo` cũng vậy, kèm thông báo ở §2.6 ra stderr; nhờ đó token vẫn được xoay. Còn lại gọi `start`.

### 2.6. Thông báo khi không rõ

Nêu: vai, PID, tên chương trình nếu đọc được, đường dẫn tệp trạng thái, và hai cách xử lý:

- PID đúng là cầu nối hay tunnel cũ của máy này: tắt nó rồi chạy lại.
- PID là chương trình khác: **không tắt**; đặt `mcpPid` hoặc `tunnelPid` trong tệp trạng thái về 0 rồi chạy lại.

Không chứa token, `localSecret` hay địa chỉ tunnel.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Không thêm thư viện, nên `Cargo.toml` và `Cargo.lock` không đổi.

Ước lượng dòng thêm: Windows 85, Linux 45, phân loại và tệp cũ 60, so đường dẫn và nơi cài 35, các lệnh 105, test 300, tài liệu 30; tổng khoảng 660. Đây là ước lượng của người soạn, chưa có thay đổi tương đương để đối chiếu.

**Thứ tự:** sau #1871, mà #1871 sau PR #1863. Chỉ cấp lease khi #1871 đã merge, base lấy từ master sau đó.

## 4. ngoai_pham_vi

- Ghi tệp trạng thái đồng thời: #1871.
- Bản PowerShell: không sửa. Khi có `dkmt-hostd.exe` nó chỉ gọi chương trình này. Khi bị ép chạy bằng `DKMT_FORCE_PS_HOST=1` nó có giới hạn: `stop` không nhận ra cầu nối Rust nhưng vẫn đặt PID về 0; giờ lưu bằng 0 thì nó chỉ so tên. Tài liệu ghi: không trộn hai bản.
- Desktop Commander con. Trên Windows, cầu nối Rust chết thì Job Object có sẵn trong `bridge.rs` dọn con. Khi tắt cầu nối `node` cũ, hoặc tắt cầu nối trên Linux, tiến trình con có thể còn lại. Tài liệu ghi cách kiểm.
- Dọn tệp trạng thái thứ hai đã cũ trên ASUS.
- Cài bản mới lên ASUS và DESKTOP: E4, bước riêng, từng máy một.
- Khe giữa lúc kiểm chữ ký và lúc chạy `devtunnel.exe`: phần B của #1867.
- Đưa test Rust vào CI: đề xuất packet riêng.

## 5. muc_tieu

1. Không tắt tiến trình không phải của mình (tệp 1).
2. Vẫn tắt và thay được cầu nối, tunnel của mình, kể cả từ tệp trạng thái cũ (tệp 1).
3. Không nhận nhầm `devtunnel` khác, không để hai tunnel của mình chạy cùng lúc (tệp 1).
4. Không chứng minh được thì báo rõ, không mất PID, và máy vẫn khởi động lại được sau khi PID cũ rơi vào tiến trình hệ thống (tệp 1).
5. Tài liệu nói đúng hành vi, cách xử lý bằng tay và các giới hạn (tệp 2).

## 6. nghiem_thu

Ca nằm trong `mod tests` của supervisor. Dùng cấu trúc các hàm truyền vào của #1871, nên ca và đột biến không gọi được `devtunnel`, cầu nối hay dịch vụ thật. Đường dẫn, nơi cài đã biết, hạn chờ và hàm đọc hệ thống cũng truyền qua tham số; không đổi biến môi trường. Ca không chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ.

**Tiến trình thử:** chép chính tệp test sang thư mục tạm với tên `dkmt-hostd`, `devtunnel` hoặc `node`, rồi chạy nó với một ca `#[ignore]` chỉ ngủ. Kỹ thuật này đã chạy được với cả ba tên trên Linux (02:57Z 24-12-2026). Mỗi ca tự dọn.

**Khớp nối:** các bước 1–6 của `start` nằm trong một hàm nhận hàm chuẩn bị tunnel, hàm đọc `/health` và hàm sinh tiến trình nền; `cmd_start` thật gọi hàm ấy. Mỗi vòng của luồng tunnel là một hàm một bước; vòng lặp thật gọi chính hàm ấy.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1 | Cả hai vai: tiến trình đúng tên, mã cùng nền, cùng boot, cùng PID nhưng lệch giờ ⇒ `KhongCon`; `stop` xong tiến trình **vẫn sống**, PID về 0, mã thoát 0 | Bỏ so giờ; chỉ so tiền tố; bỏ so cho vai tunnel |
| T2 · 2 | Cả hai vai, mã khớp ⇒ `CuaMinh`; sau `stop` tiến trình đã chết. Hàm chờ giả báo còn sống tới hết hạn ⇒ `stop` lỗi, PID và mã còn nguyên | Không tắt; báo xong khi chưa thoát; xoá PID khi quá hạn |
| T3 · 1,4 | Tệp cũ, `node`, giờ 0, và đường dẫn `node` được đưa vào danh sách nơi cài ⇒ vẫn `KhongRo`; `stop` lỗi, tiến trình sống, PID giữ nguyên. Vai tunnel còn sống cũng không bị tắt. `stop` với cầu nối `CuaMinh` và tunnel `KhongRo` ⇒ cầu nối chết, PID và mã cầu nối đã xoá, PID tunnel còn nguyên, mã thoát khác 0 | Cho `node` qua dòng 4 của §2.3; tắt tunnel khi cầu nối `KhongRo`; không lưu phần cầu nối đã xong; xoá luôn PID tunnel |
| T4 · 2 | Tệp cũ, giờ lệch, `dkmt-hostd` ở nơi cài đã biết ⇒ `CuaMinh`, tắt được. Tương tự với `devtunnel`. Đây là trạng thái của hai máy thật | Bỏ dòng 4 của §2.3 |
| T5 · 1 | Tệp cũ, tên đúng nhưng ở nơi khác ⇒ `KhongRo`, không bị tắt. Tên `dkmt-hostd.exe.old` ở nơi khác ⇒ `KhongRo`, không phải `KhongCon`. Không tìm thấy `devtunnel` ⇒ `KhongRo` | So tên thay cho đường dẫn; đòi tên bằng đúng |
| T6 · 1,2 | Windows, tệp cũ, `node`: giờ khớp ⇒ `CuaMinh`; giờ lệch ⇒ `KhongCon` và tiến trình vẫn sống; giờ âm ⇒ như giờ 0 | Bỏ dòng 1; bỏ dòng 3; nhận giờ âm |
| T7 · 3 | Một bước luồng tunnel: mã khớp ⇒ không sinh; tệp cũ đúng đường dẫn ⇒ không sinh và mã được ghi; mã lệch ⇒ sinh một, PID mới được ghi, tiến trình lạ vẫn sống; `KhongRo` ⇒ không sinh, PID giữ nguyên | Gộp `KhongRo` vào `KhongCon`; không ghi mã khi nhận lại; nhận lại theo tên |
| T8 · 4 | `start` chế độ `direct`, PID cũ `KhongCon`, cổng do ca giữ ⇒ lỗi, không sinh, PID cũ còn trong tệp. Nhả cổng ⇒ sinh đúng một | Bỏ kiểm cổng; xoá PID trước khi kiểm cổng |
| T9 · 2,3 | `start` với `/health` giả báo khoẻ: chưa có mã ⇒ cầu nối bị thay; có mã khớp ⇒ dùng lại, không sinh; có mã nhưng lệch, tức `KhongCon`, ⇒ không dùng lại | Giữ điều kiện dùng lại cũ; chỉ kiểm mã khác rỗng |
| T10 · 3,4 | (a) `start` ở **cả hai** chế độ, một vai `KhongRo`, vai kia `CuaMinh` ⇒ lỗi, cả hai còn sống, tệp không đổi byte nào, hàm chuẩn bị tunnel gọi 0 lần. (b) Chuyển sang `direct`, cả hai `CuaMinh` ⇒ nhật ký tắt ghi cầu nối trước tunnel. (c) `start` và `stop`: hàm tắt cầu nối giả ghi PID và mã của một tunnel mới vào đĩa trước khi trả về ⇒ tunnel mới bị tắt, PID về 0. (d) Như (c) nhưng tunnel mới là `KhongRo` ⇒ lỗi, PID giữ, không sinh cầu nối. (e) `direct`, cầu nối dùng lại, tunnel `CuaMinh` ⇒ cầu nối giữ PID, tunnel bị tắt, PID tunnel về 0. (f) `devtunnel`, thay cầu nối, tunnel `CuaMinh`, `tunnelId` không đổi ⇒ tunnel còn sống, PID tunnel còn nguyên | Chuẩn bị tunnel trước khi kiểm; tắt tunnel trước; kiểm từng vai rồi tắt ngay; dùng PID tunnel đọc từ đầu lệnh; đặt bước 5 trong nhánh thay cầu nối; xoá cả PID tunnel ở bước 4 hoặc 6 |
| T11 · 2 | Qua bốn đường thật (khởi động tiến trình nền, bước tunnel, `stop`, `start`): gán PID thì mã đúng và Windows có giờ thật; xoá PID thì mã trống và giờ 0. Hàm đọc giờ giả báo lỗi ⇒ mã rỗng, giờ 0. Mã mang PID khác PID lưu ⇒ coi như không có mã | Sót gán hoặc xoá ở từng đường; bỏ so PID trong mã |
| T12 · 4 | Phân loại với hàm hệ thống giả. Windows: từ chối quyền và bảng tiến trình trả `svchost.exe` hoặc không có PID ⇒ `KhongCon`; trả `dkmt-hostd.exe` hoặc bảng lỗi ⇒ `KhongRo`. Linux: `boot_id` khác và `/proc` không đọc được ⇒ `KhongCon`; `boot_id` bằng và `EACCES` ⇒ `KhongRo`. Cả hai nền: mở được nhưng hàm đọc giờ báo lỗi ⇒ `KhongRo`; Linux không đọc được `boot_id` ⇒ `KhongRo` | Coi từ chối quyền là đã chết; coi là `KhongRo` mà không tra tên; biến lỗi đọc giờ hoặc `boot_id` thành `KhongCon`; mở `/proc` trước khi so `boot_id` |
| T13 · 1,4 | Đã thoát mà cha chưa thu hồi ⇒ `KhongCon`, và chờ sau khi tắt kết thúc trong hạn, trên cả hai nền. Linux, dòng `stat` có tên `a) b) c` ⇒ đọc đúng trường 22. PID của chính tiến trình đang hỏi ⇒ `KhongCon` | Bỏ xét zombie hoặc `WAIT_OBJECT_0`; tìm dấu `)` đầu tiên; bỏ dòng 1 của §2.2 |
| T14 · 2 | So đường dẫn: tiền tố `\\?\`, `\\?\UNC\`, `/` và `\`, chữ hoa có dấu (`QUỐC HỘI` và `Quốc hội`) trên Windows; liên kết tượng trưng và đuôi ` (deleted)` trên Linux; hai tệp khác nhau ⇒ khác | Bỏ từng bước chuẩn hoá; dùng `to_ascii_lowercase` |
| T15 · 4 | `status`: tunnel mã lệch hoặc `KhongRo` ⇒ `TunnelReady` sai. Quyết định của `refresh-token` là một hàm thuần, thử đủ bảng: `devtunnel`, khoẻ, `CuaMinh` hoặc `KhongRo` ⇒ chỉ xử lý token; `devtunnel`, `KhongCon` hoặc không khoẻ ⇒ `start`; `direct`, khoẻ, tunnel bất kỳ ⇒ không làm gì; `direct`, không khoẻ ⇒ `start`. Mọi thông báo `KhongRo` có đủ mục ở §2.6 và không chứa token, `localSecret`, địa chỉ của tệp thử | `status` so tên; `KhongRo` gọi `start`; bỏ tham số chế độ; in cả tệp trạng thái |
| T16 · 1,5 | `rg -ci 'taskkill'` trên supervisor ra 0 dòng (nền: 1), `rg -c 'TerminateProcess\('` và `rg -c 'WaitForSingleObject\('` mỗi phép ít nhất 2 dòng, là khai báo và lời gọi (nền: 0). `rg -c 'Command::new\("kill"\)'` ra 0 dòng (nền: 1), `rg -c 'fn kill\('` ra 1 dòng (nền: 0); T2 trên Linux chứng minh lời gọi ấy có tác dụng. `references/devtunnel.md` có đoạn nêu đủ: ba kết luận, hai cách xử lý ở §2.6, khe trên Linux, Desktop Commander con, không trộn với bản PowerShell. Reviewer đọc từng câu đối chiếu mã. Nền đo 03:19Z 24-12-2026 | Trả lại `TASKKILL.EXE`; trả lại lệnh `kill`; xoá từng câu tài liệu |
| T17 · 1–4 | Mọi ca có sẵn của base và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được cho cả hai nền, không cảnh báo mới | Không áp dụng: lần chạy trọn bộ |

Mọi ca chạy trên cả hai nền, trừ T6 (chỉ Windows) và các nhánh ghi rõ một nền ở T12, T13, T14. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó. T16 theo L6 của `soan-spec`: (a) có vế dương; (b) mẫu là tên hàm, không bị ngắt dòng; (c) một tệp; (d), (e) không áp dụng.

**Cách chạy trên Windows, đã thử được:** dựng chéo từ Linux với đích `x86_64-pc-windows-gnu`, gửi tệp test qua `dkmt-router`, kiểm SHA-256 rồi chạy. Bộ ca của `bbe8290` đạt 17/17 trên DESKTOP (02:56Z 24-12-2026, SHA-256 `756e0da3…`).

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang phục vụ:** bản `dkmt-hostd.exe`, thư mục cấu hình, tệp trạng thái và cổng riêng, chế độ `direct`. (1) `start` ⇒ khoẻ, tệp có mã. (2) Sửa tệp thành dạng cũ: bỏ mã, giờ lệch ⇒ `start` thay cầu nối, PID mới, tệp có mã. (3) `start` lần nữa ⇒ PID không đổi. (4) `stop` ⇒ cổng trống. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

Dự kiến vượt trần 450 dòng thêm của `ADR-0053`, nên xin trước:

- `ai_nang`: chủ kho, **chưa duyệt** (E2). Lời duyệt đi cùng lời duyệt băm.
- `can_cu`: ước lượng 660 dòng ở §3, trong đó khoảng 300 là test. Đã tách phần ghi tệp trạng thái ra #1871. Tách tiếp thì phần làm trước để `start`, `stop` và luồng tunnel dùng hai phép nhận diện khác nhau trên cùng một tệp.
- `tran_cu`: 6 tệp, 450 dòng thêm.
- `tran_moi`: 2 tệp, 750 dòng thêm.

Chủ kho không duyệt thì đặc tả này chưa đóng băng được và phải thu hẹp ở revision sau.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0068` Q1 mục 7 và `ADR-0069` Q2–Q4. Trên các trục của `ADR-0069`, chạm trần thì thu hẹp hoặc tách, không hỏi.
- Cần thêm tệp ngoài §3: dừng, soạn revision mới và lease mới theo PROTOCOL §3.2.
- E2: vượt trần kích thước ở §7; kèm số dòng đã dùng, còn thiếu bao nhiêu, để làm gì.
- E4: phép thử buộc phải dừng cầu nối đang phục vụ của ASUS hay DESKTOP; kèm lệnh chính xác, máy đích, cách hoàn tác.

## 9. pham_vi_e

Chạm E4: chương trình giữ đường điều khiển máy thật. Không chạm E5: không sửa cổng hay thẩm quyền nào. Chủ kho duyệt băm và duyệt merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: #1844 không có review nào để kế thừa. Lớp của chính packet này, đếm qua các lượt, nằm ở `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/`.

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; suy từ đọc mã và từ giờ lưu sai.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm (02:21Z 24-12-2026). Đo trước khi cài. Nếu ngoài các nơi cài đã biết thì `start` báo `KhongRo` và cần dừng cầu nối cũ bằng tay.
- Kỹ thuật tiến trình thử mới chạy trên Linux, chưa chạy trên Windows.
- Không cổng nào của kho chạy test Rust. Đếm dòng khớp `cargo|dkmt` không phân biệt hoa thường trên master `bbe8290` lúc 03:19Z 24-12-2026: `ops/lease_publish.py` 0, `.claude/dev/packet_loop.py` 0, `.claude/dev/launcher.py` 0, `.claude/dev/gate_lifecycle.py` 0, `.github/workflows/ci.yml` 0, `.github/workflows/ops-publish-lease.yml` 0. CI xanh không chứng minh gì cho mã của packet này.

tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069

# dkmt-hostd-danh-tinh-tien-trinh r1 — Chỉ tắt hoặc nhận lại tiến trình khi chứng minh được là của mình

- `packet_id`: `dkmt-hostd-danh-tinh-tien-trinh`
- `packet_issue`: 1867, phần A. Phần B (review an ninh #1844) không thuộc đặc tả này.
- `review_class`: `sensitive`, theo `_tinh_lop_tu_write_set` của `ops/lease_publish.py` (đo 02:19Z 24-12-2026).
- `windows`: `required`.

Viết tắt: **supervisor** = `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`; **bản PowerShell** = `scripts/devtunnel-host.ps1` cùng skill.

## 1. nguon_cap_viec

Issue #1867. Chủ kho chốt Q1–Q6 trong phiên `session_015GtxraFkPSaDHtQF83oYdM` ngày 24-12-2026: "Q1-Q6 theo khuyến nghị". Đặc tả không phải lease.

### Phép đo nền

| Điều đo | Kết quả | Lúc đo (UTC, 24-12-2026) |
|---|---|---|
| `is_ours` trên master `bbe8290` | chỉ so PID còn sống và tên tệp; cầu nối chấp nhận `dkmt-hostd` và `node` | 02:18Z |
| Hai trường `*StartFileTimeUtc` trong mã Rust | có trong struct, không nơi nào gán hay so | 02:18Z |
| Tệp trạng thái đang dùng của ASUS và DESKTOP | PID cầu nối và tunnel đều sống, đúng tên; giờ lưu khác 0 nhưng **không khớp** giờ thật, ở cả 4 tiến trình | 02:19Z |
| Đường dẫn chương trình trên DESKTOP | `scripts\dkmt-hostd.exe` của skill và `~\.local\bin\devtunnel.exe` | 02:21Z |
| `cargo test --locked` của `dkmt-hostd` trên Linux | 17/17; `supervisor` có 1 ca, không ca nào về PID | 02:21Z |

Vì giờ lưu đang sai trên máy thật, luật "giờ lệch thì không tắt" nếu áp thẳng sẽ khiến lần nâng cấp đầu tiên không tắt được cầu nối cũ và cổng bị giữ. §2.3 sinh ra để chặn ca này.

## 2. Hợp đồng hành vi

### 2.1. Danh tính tiến trình

- Danh tính gồm PID và **mã khởi động** đọc từ hệ điều hành. Windows: `windows:<giờ tạo tiến trình, FILETIME>`. Linux: `linux:<boot_id>:<trường 22 của /proc/<pid>/stat>`; tách trường sau dấu `)` cuối cùng vì tên tiến trình có thể chứa khoảng trắng và ngoặc.
- Tệp trạng thái thêm hai trường chuỗi `mcpStartId` và `tunnelStartId`. Trường có mặt và khác rỗng là dấu cho biết bản mới đã ghi.
- Mọi nơi gán PID phải gán mã khởi động cùng lúc; mọi nơi xoá PID phải xoá cả mã khởi động và `*StartFileTimeUtc`.
- Trên Windows, ghi luôn `*StartFileTimeUtc` bằng giờ thật để bản PowerShell đọc đúng. Trên Linux ghi 0.
- Không đọc được mã khởi động của tiến trình vừa sinh thì ghi rỗng cả hai trường, không ghi giá trị đoán.

### 2.2. Ba kết luận

Một hàm duy nhất trả lời cho cả ba nơi dùng (tắt, nhận lại tunnel, `status`):

| Kết luận | Khi nào |
|---|---|
| `KhongCon` | PID bằng 0, tiến trình đã chết (kể cả zombie trên Linux), hoặc PID đã thuộc tiến trình khác một cách chứng minh được: mã khởi động đã ghi khác mã thật, hoặc tên chương trình không thuộc danh sách cho phép |
| `CuaMinh` | Tên hợp lệ và mã khởi động đã ghi bằng mã thật; hoặc đạt §2.3 |
| `KhongRo` | Còn sống nhưng không đủ dữ kiện: không mở được tiến trình, không đọc được giờ, hoặc tệp cũ không đạt §2.3 |

`KhongRo` không bao giờ được gộp vào hai giá trị kia. Chỉ `ERROR_INVALID_PARAMETER` (Windows) hoặc `ENOENT` (Linux) mới được đọc thành "đã chết"; lỗi quyền truy cập là `KhongRo`.

### 2.3. Tệp trạng thái cũ (không có `*StartId`)

Xét theo thứ tự, dừng ở dòng đầu tiên khớp:

1. Windows, `*StartFileTimeUtc` khác 0 và **bằng đúng** giờ thật, tên hợp lệ ⇒ `CuaMinh`. Đây là tệp do bản PowerShell ghi đúng, kể cả cầu nối `node`.
2. Tên là `dkmt-hostd` hoặc `devtunnel`, và đường dẫn đầy đủ sau khi chuẩn hoá bằng đường dẫn chương trình của mình ⇒ `CuaMinh`. Đường dẫn của mình là `current_exe()` cho cầu nối, và kết quả `find_executable` cho `devtunnel`. Trên Linux đọc `/proc/<pid>/exe`; đuôi ` (deleted)` sau khi thay tệp vẫn tính là cùng đường dẫn.
3. Còn lại, gồm mọi `node` không đạt dòng 1 ⇒ `KhongRo`.

Dòng 2 là đường chuyển tiếp và yếu hơn mã khởi động. Rủi ro còn lại, chấp nhận: hai cầu nối cùng bản cài, khác cổng, mà PID bị cấp lại đúng cho nhau.

### 2.4. Tắt tiến trình

- Chỉ tắt khi `CuaMinh`. Không bao giờ tắt chính mình.
- Windows: mở **một** handle, kiểm tên, đường dẫn, giờ trên handle ấy, gọi `TerminateProcess` rồi chờ chết có hạn trên cùng handle. Không dùng `taskkill`.
- Linux: đọc lại mã khởi động ngay trước khi gửi tín hiệu, rồi chờ chết có hạn. Khe giữa lần đọc cuối và tín hiệu vẫn còn; tài liệu ghi rõ.
- "Đã gọi lệnh tắt" không phải "đã chết": hết hạn mà còn sống thì là lỗi.

### 2.5. Các lệnh

- **`stop`**: `CuaMinh` thì tắt và xoá PID; `KhongCon` thì xoá PID, không lỗi; `KhongRo` thì giữ nguyên PID và mã, thoát mã khác 0, nêu rõ vai (cầu nối hay tunnel), PID, tên chương trình và cách xử lý bằng tay. Một vai `KhongRo` không ngăn xử lý vai kia. Phần đã xử lý vẫn được lưu.
- **`start`**: chỉ khi phải thay cầu nối. `KhongRo`, hoặc cổng `127.0.0.1:<port>` vẫn bị giữ sau khi tắt ⇒ dừng với lỗi rõ **trước** khi sinh tiến trình mới, không mất PID đã lưu. Khi chuyển sang chế độ `direct`, tunnel cũ `KhongRo` cũng dừng, vì cổng có thể còn công khai.
- **Nhận lại tunnel** (`supervise_tunnel`): chỉ `CuaMinh` mới được nhận lại. `KhongCon` hoặc `KhongRo` thì mở tunnel mới, không tắt tiến trình lạ. Kết luận `CuaMinh` nhờ §2.3 thì ghi ngay mã khởi động vào tệp trạng thái.
- **`status` và `refresh-token`**: `TunnelReady` và phép kiểm khoẻ dùng cùng hàm; chỉ `CuaMinh` là đúng. Tên và kiểu các trường đầu ra không đổi.
- Lỗi không chứa token, mã bí mật hay địa chỉ tunnel.

## 3. write_set

1. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs`
2. `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md`

Không thêm thư viện ngoài, nên `Cargo.toml` và `Cargo.lock` không đổi. Dự kiến 2 tệp và khoảng 300–400 dòng thêm, tính cả ca test (ước lượng). Trần theo `ADR-0053`; dự kiến vượt thì dừng trước review.

**Thứ tự:** PR #1863 đang mở và sửa cùng tệp supervisor (`0536f52`, đo 02:21Z). Chỉ cấp lease khi #1863 đã merge hoặc đóng, và lấy base từ master sau đó.

## 4. ngoai_pham_vi

- Bản PowerShell: không sửa. Nó tự đúng lại khi Rust ghi giờ thật.
- Dọn tệp trạng thái thứ hai đã cũ trên ASUS.
- Cài bản mới lên ASUS và DESKTOP: bước riêng, chủ kho duyệt, từng máy một.
- Khe giữa lúc kiểm chữ ký và lúc chạy `devtunnel.exe`, `localSecret` không tự xoay, quyền gói Drive: thuộc phần B.
- Đưa test Rust vào CI: chưa có, đề xuất packet riêng.

## 5. muc_tieu

1. Không tắt tiến trình không phải của mình (tệp 1).
2. Vẫn tắt và thay được cầu nối, tunnel của mình, kể cả từ tệp trạng thái cũ (tệp 1).
3. Không nhận nhầm `devtunnel` khác là tunnel của mình (tệp 1).
4. Không chứng minh được thì báo rõ và không mất dữ liệu (tệp 1).
5. Tài liệu nói đúng hành vi, cách xử lý bằng tay và khe còn lại trên Linux (tệp 2).

## 6. nghiem_thu

Ca test nằm trong `mod tests` của supervisor, chạy bằng `cargo test --locked`. Mọi tiến trình thử do ca tự sinh, tự dọn; tệp trạng thái và cổng riêng trong thư mục tạm. Ca không được chạm `~/.dkmt`, `~/.gemini` hay cầu nối đang phục vụ.

| ID · mục tiêu | Phép đo và kết quả bắt buộc | Đột biến phải làm ca đỏ |
|---|---|---|
| T1 · 1 | Tiến trình thử còn sống, đúng tên cho phép, `*StartId` đã ghi khác mã thật ⇒ `KhongCon`; sau `stop` tiến trình **vẫn sống**, PID trong tệp về 0, mã thoát 0 | Bỏ phép so mã khởi động |
| T2 · 2 | Cùng tiến trình, mã khớp ⇒ `CuaMinh`; sau khi tắt, tiến trình **đã chết** trong hạn | Không gọi lệnh tắt; hoặc báo xong mà không chờ |
| T3 · 1,4 | Tệp cũ, tên `node`, giờ 0 hoặc lệch ⇒ `KhongRo`: không tắt, giữ PID, `stop` thoát khác 0 và nêu PID | Cho `node` đi theo dòng 2 của §2.3 |
| T4 · 2 | Tệp cũ, giờ lệch, đúng tên và đúng đường dẫn ⇒ `CuaMinh` và tắt được. Đây là trạng thái đang có trên hai máy thật | Bỏ dòng 2 của §2.3 |
| T5 · 1 | Tệp cũ, đúng tên nhưng khác đường dẫn ⇒ `KhongRo`, không tắt | So tên thay cho đường dẫn |
| T6 · 2 | Windows: tệp cũ, giờ khớp đúng, tên `node` ⇒ `CuaMinh` | Bỏ dòng 1 của §2.3 |
| T7 · 3 | `supervise_tunnel` với PID `devtunnel` lạ (mã lệch) ⇒ sinh tunnel mới bằng chương trình giả, tiến trình lạ vẫn sống; với mã khớp ⇒ không sinh thêm | Nhận lại mọi tiến trình trùng tên |
| T8 · 4 | `start` khi cổng bị tiến trình khác giữ ⇒ lỗi rõ, không sinh supervisor, tệp trạng thái giữ PID cũ | Bỏ phép kiểm cổng |
| T9 · 2 | Sau khi gán PID: tệp có `*StartId` bằng mã thật; Windows thì `*StartFileTimeUtc` cũng bằng giờ thật. Sau khi xoá PID: cả hai trường trống hoặc 0 | Gán PID mà không gán mã; xoá PID mà giữ mã |
| T10 · 4 | Tiêm lỗi: không có quyền mở, không đọc được giờ ⇒ `KhongRo`, không tắt | Gộp mọi lỗi mở thành "đã chết" |
| T11 · 1 | Linux: tên tiến trình chứa `) ` ⇒ vẫn đọc đúng trường 22; `boot_id` khác ⇒ `KhongCon`; zombie ⇒ `KhongCon` | Tách theo khoảng trắng đầu tiên |
| T12 · 4 | Tệp trạng thái cũ và mới đọc được qua lại: thiếu trường mới không lỗi; lưu rồi đọc lại không mất trường nào khác | Bỏ giá trị mặc định của trường mới |
| T13 · 5 | `references/devtunnel.md` có đoạn nêu đủ: ba kết luận, thông báo khi `KhongRo` và cách xử lý bằng tay, khe trên Linux; reviewer đọc từng câu đối chiếu mã. `rg -n taskkill` trên supervisor ra 0 dòng (nền: 1 dòng) | Xoá đoạn tài liệu; trả lại `taskkill` |
| T14 · 1–4 | 17 ca cũ và mọi ca mới đạt trên Linux **và** Windows thật; bản phát hành dựng được trên cả hai nền, không cảnh báo mới | Không áp dụng: đây là lần chạy trọn bộ |

T1, T2, T4, T5, T7, T8, T9 phải chạy trên cả hai nền. T6 chỉ có trên Windows, T11 chỉ có trên Linux; ca không chạy trên một nền phải in rõ lý do và không tính là đạt trên nền đó. Mỗi đột biến chạy trên bản sao tạm, và chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó.

**Nghiệm thu cuối trên DESKTOP, tách biệt với cầu nối đang chạy:** thư mục trạng thái, cổng và bản `dkmt-hostd.exe` riêng, chế độ `direct`. `start` ⇒ khoẻ; sửa tệp thành dạng cũ có giờ lệch ⇒ `start` lại thay được cầu nối; `stop` ⇒ cổng trống. Trước và sau phép thử, PID của cầu nối và tunnel đang phục vụ phải không đổi.

## 7. nang_tran

RỖNG: dự kiến nằm trong trần của `ADR-0053`.

## 8. luat_dung

- Điểm dừng theo PROTOCOL §12, `ADR-0055`, `ADR-0068` Q1 mục 7 và `ADR-0069`.
- E2: cần thêm tệp ngoài §3 (kể cả thư viện ngoài), hoặc vượt trần kích thước.
- E2: phép thử buộc phải dừng cầu nối đang phục vụ của ASUS hay DESKTOP.

## 9. pham_vi_e

Khai là **chạm**: chương trình này giữ đường điều khiển máy của chủ kho. Đặc tả chờ chủ kho duyệt băm; không tự đóng băng, không tự merge.

## 10. hinh_dang_ke_thua

`khong_ap_dung`: #1844 không có review nào để kế thừa số đếm lớp lỗi. Các lớp đã biết mà review nên soi: "tên trùng thay cho danh tính", "không đo được bị đọc thành không có", "đã gọi lệnh thay cho đã xảy ra".

## 11. chua_do_duoc

- Chưa dựng lại ca tắt nhầm trên máy thật; lỗi suy từ đọc mã và từ giờ lưu sai.
- Đường dẫn chương trình trên ASUS: lệnh đo bị từ chối vì máy chậm. Đo trước khi cài; nếu khác đường dẫn của bản mới thì §2.3 cho `KhongRo` và phải dừng cầu nối cũ bằng tay.
- `cargo` không có trong PATH của DESKTOP (đo 02:21Z). Executor chọn cách dựng test cho Windows (công cụ có sẵn ngoài PATH hoặc dựng chéo từ Linux) và ghi SHA-256 của tệp test đã chạy. Chưa có cách nào được thử.
- Không cổng nào của kho chạy test Rust (quét `cargo`, `dkmt` trong `.github/workflows`, `ops/*.py`: không có), nên CI xanh không chứng minh gì cho packet này.

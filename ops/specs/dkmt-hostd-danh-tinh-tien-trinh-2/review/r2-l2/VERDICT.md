VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md` (`packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-2`, Issue `#1875`, review đặc tả lượt 2).
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491`.
- **Commit kho làm việc (như được giao — không tự chạy `git rev-parse`):** `1cc904f2c9353b75ed10ed2e8684f14322f46804` (mã nền master `d6177c9`).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc tệp trong thư mục làm việc, không chạy lệnh terminal, không ghi/sửa tệp, không mở tệp ngoài thư mục này).
- **Tổng hợp:** Hai lớp kế thừa đã đóng từ lượt 1 (`dong-bo-tep-trang-thai-va-thu-tu-tat`, `mac-ket-khong-ro-va-tu-dong-hoi-phuc`) và ba lớp đã đóng từ packet tiền nhiệm tiếp tục **sạch** sau khi quét lại trên bản `r2` dựng lại theo `#1874 r2`; `0` lớp mới. Lớp `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` mang sang `S11` ở mức `P2` (nhãn đối chiếu: `VÁ SINH LỖI MỚI`). Tổng: `0` P0, `0` P1, `1` P2, `0` P3.
- **Lưu ý trung lập theo `ADR-0069` Q2–Q4 và §10 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:383-393`):** Lớp `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` kế thừa 2 lần từ `#1867`, thêm `r1-l1` là 3 và lượt này là 4 (lần thứ 2 trong packet này — chưa chạm dừng cứng lần thứ 5, và `r3` còn trong trần 3 revision của `ADR-0069` Q2). Lượt này cần một mục sổ `xet_lai_cach_lam` mới neo `(loai=dac_ta, luot=2)` trước khi sang `r3`; việc ghi sổ thuộc phiên điều phối.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 1 finding mở ở lượt 1 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2/review/r1-l1/VERDICT.md:54-71` và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2/review/verdict_lop/dac_ta-1.json`) trên `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md`, đối chiếu `r1` (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md`) và `#1874 r2` (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md`):

| Finding trước | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `S11` | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | `VÁ SINH LỖI MỚI` | Cả 3 vế cụ thể nêu ở `r1-l1/VERDICT.md:57-60` (và 2 ghi chú nhỏ ở `:61`) đều đã được đóng thật: (1) §6.1 (`2-r2.md:208`) chốt trạng thái đầu vào cả 3 trường khác trống và giờ khác 0 kể cả trên Linux, so giá trị thô trên đĩa; bảng `start` của T6 (`2-r2.md:322-332`) đã thêm hàng 2 (`mã khớp, giờ khác 0 \| không khoẻ ⇒ tắt 1, sinh 1, cả ba trống`) và khẳng định xoá cả ba trường ở hàng 4 (`mã lệch`), kèm 3 đột biến xoá mã/giờ riêng và 20+9 đột biến 5 nơi ở T7 (`2-r2.md:277`); (2) T3 (`2-r2.md:283-318`) thành bảng đánh số đủ 26 dòng (đóng lỗi đếm L1), thêm `Node.exe` (dòng 8), `node`/`node.exe` giờ khớp (dòng 14–15) và `node.exe` giờ -1 (dòng 19), `node-helper.exe` (dòng 20); (3) T8 (`2-r2.md:278`) đã phủ đối xứng cả hai vai (`Từng vai thành KhongRo trong lúc xin token`, đột biến `Cho từng vai`); (4) lỗi gõ ở §0 đã sửa thành `T1, T2: đuôi (deleted)` (`2-r2.md:20`). **Tuy nhiên**, việc viết lại §6 để vá `S11` lại đánh rơi hai nhánh từng có ở `r1` và thêm một lời khai nghiệm thu sai sự thật, sinh ra **3 lỗ hở mới cùng cơ chế** (chi tiết tại `S11` bên dưới): **(a)** T3 (`2-r2.md:307-308, 318`) thay `devtunnel nơi lạ` của `r1` (`2-r1.md:239`) bằng `devtunnel.exe.old, nơi lạ` (cạnh `dkmt-hostd.exe.old, nơi lạ`), làm toàn bộ 26 dòng T3 không còn dòng nào có đúng tên tệp `dkmt-hostd(.exe)`/`devtunnel(.exe)` ở nơi lạ — đột biến `so tên thay cho đường dẫn` (`obs.file_name() == known.file_name()` hoặc so gốc tên kiểu `is_ours` ở §2.3 dòng 4) để nguyên T3 xanh, trái `2-r2.md:334` và `soan-spec` L3; **(b)** bảng 7 dòng của T6 (`2-r2.md:276, 322-332`) đánh rơi vế `cổng trống lại ⇒ sinh một` của `r1` (`2-r1.md:242`) và không có ca nào trong cả `#1875` (T1–T11) lẫn `#1874 r2` (G1–G20) để cổng bận ở lần thử đầu rồi trống lại trong hạn 5 giây — đột biến bỏ vòng thử lại 5 giây ở bước 3 của `start` (`2-r2.md:125`, chỉ thử giữ cổng đúng 1 lần) đi lọt toàn bộ bộ ca; **(c)** §6.3 dòng 11 (`2-r2.md:264`) khai `refresh-token, status, luồng tunnel giữ is_ours` được kiểm bởi `không sửa mã; ca có sẵn của #1874`, trong khi đọc `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:77, 355-417` và `supervisor.rs:1203-1259` cho thấy `#1874` **không có ca nào kiểm `status` (`format_status_output` / `TunnelReady`)**, còn `G7`/`G9`/`G12`/`G15` dùng dữ liệu có mã khớp (`2-r2.md:334`) nên không phân biệt được `is_ours` với hàm phân loại mới (trái `soan-spec` L3 *"ghi thẳng là chưa có cách đo, đừng làm tròn thành đã có"*). Mang sang `S11` (`P2`). |

### Rà soát các quy tắc và ca của `r1` so với `r2`

- **Mục §2 (`2-r1.md:52-142` đối chiếu `2-r2.md:59-148`):** Khớp đúng lời khai của người soạn — toàn văn §2.1, §2.2, §2.3, §2.4, §2.6 và thân lệnh §2.5 giữ nguyên chữ so với `r1`; chỉ thêm đúng hai vế nối sang bản `#1874 r2`: câu mở §2 (`2-r2.md:61`: hai cột PID trong bảng "trường × phép chuyển" ở §2.4 của `#1874` áp cho cả ba trường của vai ấy) và vế `"và ở mọi vế của luật ấy"` ở luật từ chối §2.5 (`2-r2.md:116`, khớp việc `#1874 r2` thêm vế devtunnel chưa có `tunnelId`). Không có quy tắc nào của §2 bị đánh rơi.
- **Mục §6 (`2-r1.md:190-272` đối chiếu `2-r2.md:198-359`):** T1, T2, T4, T5, T7, T8, T9, T10, T11 và §6.6 đều giữ đủ hoặc mở rộng mạnh hơn `r1` (riêng T10 tăng thêm hai mẫu dương `\bPROCESS_TERMINATE\b` và `\bopen\(pid, ` ở `2-r2.md:348-349`). Hai nhánh của `r1` bị đánh rơi không có lý do đều nằm trong `S11`: `devtunnel nơi lạ` trong T3 (`2-r1.md:239` → `2-r2.md:308`) và `cổng trống lại ⇒ sinh một` trong T6 (`2-r1.md:242` → `2-r2.md:322-330`).

---

## Bảng lớp

*(Bảng Markdown dưới đây gồm trọn 3 lớp kế thừa từ `#1867` và 3 lớp đã đóng trước đó để xác nhận kết quả quét lại toàn bộ các lớp trên `r2`. Mảng `bang_lop` trong khối JSON `verdict_lop.v1` cuối câu trả lời tuân đúng `ADR-0069` Q5 ràng buộc chéo #3: chỉ chứa lớp đang mở ở lượt 1 hoặc có finding ở lượt 2.)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` *(kế thừa: 2; mở từ lượt 1)* | Mọi tiêu chí ở §6 phải chạy được ngoại tuyến, cô lập, đúng phạm vi nền không đòi quyền đặc biệt, bắt đầu từ trạng thái khác trạng thái cuối ở từng trường/vai, lời khai vùng phủ trung thực (L3), và mọi quy tắc ở §2 cùng từng đột biến khai báo phải làm đúng ca đích đỏ tất định (`2-r2.md:334`, L1, L3, L6). | 22 chỗ (§0, §6.1, 3 bảng §6.2, 12 dòng §6.3, T1–T11, bảng 26 dòng T3, bảng 7 dòng T6, 8 mẫu §6.5, §6.6, đối chiếu trọn §2.1–§2.6 và `#1874 r2` G1–G20) | `S11` | `mo` | `P2` |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` *(kế thừa: 2; quét lại sạch)* | Mọi thao tác đọc/cập nhật tệp trạng thái và tắt/thay cầu nối hoặc tunnel phải bảo toàn thứ tự nhân quả: không mất dữ liệu vai kia, không để cầu nối sống hồi sinh tunnel, không lệch danh tính 4 phần hay bộ ba `(PID, *StartId, *StartFileTimeUtc)` trên đĩa khi lỗi giữa chừng, không mâu thuẫn với `#1874 r2`, và mọi cửa sổ tồn dư phải được khép hoặc khai rõ. | 12 chỗ (§2 mở đầu, §2.1, §2.5 `start`/`stop`/`refresh-token`, §4, tương tác `#1874 r2` §2.1–§2.8 gồm bảng 13 hàng "trường × phép chuyển" & danh tính 4 phần & G1–G20, `supervisor.rs`, `devtunnel-host.ps1`, §11 mục G2) | — | `dong` | `null` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` *(kế thừa: 2; quét lại sạch)* | Không tiến trình hợp lệ nào kẹt vĩnh viễn ở `KhongRo` sau khởi động lại khi PID cũ rơi vào tiến trình hệ thống trên nền chuẩn, `start` không sinh tunnel thứ hai cạnh tunnel `KhongRo`, và máy vẫn thoát được khi gặp `KhongRo` từ xa mà không tắt nhầm tiến trình lạ. | 7 chỗ (§2.2 bảng 8 dòng, §2.3 bảng 5 dòng, §2.5 `start`/`stop`/`refresh-token`, §2.6, §4, §6.6 bước 5 `csrss.exe`, §11) | — | `dong` | `null` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` *(lớp cũ đã đóng, quét lại sạch)* | Tệp cũ chuyển tiếp an toàn qua một lần thay cầu nối duy nhất; so đường dẫn bằng `canonicalize` hai nền (Linux cắt ` (deleted)` trước) không nhận nhầm bản ngoài nơi cài và không tắt nhầm. | 6 chỗ (§2.2 dòng 6 & tên loại trừ, §2.3 dòng 1–5 & `canonicalize` & ` (deleted)`, §2.5 dùng lại, §4 `.exe.old`/thứ tự cài, `build-rust.sh`/`build-rust.ps1`, §6.6) | — | `dong` | `null` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` *(lớp cũ đã đóng, quét lại sạch)* | Tắt tiến trình chống đua cấp lại PID, nhận đúng đã thoát/zombie, giữ đủ 3 trường khi quá hạn 10 giây / không đủ quyền / phân loại lại ra khác, khai trung thực giới hạn Desktop Commander con. | 6 chỗ (§2.4 Windows/Linux/10s, §4 Desktop Commander con, `bridge.rs:212-261`, `supervisor.rs:501-515`, §6.5 T10 gồm `\bPROCESS_TERMINATE\b` và `\bopen\(pid, `) | — | `dong` | `null` |
| `tuan-thu-luat-dac-ta-va-quan-tri` *(lớp cũ đã đóng, quét lại sạch)* | Đặc tả tuân thủ đủ L1–L7 của `soan-spec` và các ADR (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`), cộng kích thước đúng, đếm kế thừa đúng §10, gắn mã E đầy đủ và không còn con trỏ chết sau khi đổi số mục. | 10 chỗ (`2-r2.md:1-3, 7-12`, §0, §1 L5, §3 phép cộng 434/951/975, §5 L2, §7 `nang_tran`, §8–§9 L7, §10 L4 & `dac_ta-{1..4}.json` + `2/dac_ta-1.json`, §11 L6(e), mọi con trỏ `§` nội bộ) | — | `dong` | `null` |

---

## Chi tiết từng finding

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:264, 273, 276, 307-308, 318, 322-332, 334` (§6.3 dòng 11, §6.4 T3 bảng 26 dòng & đột biến §2.3, §6.4 T6 bảng `start` & đột biến), đối chiếu `2-r2.md:97, 125, 137`, `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:239, 242` và `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:77, 295, 355-417`.
- **Cơ chế hỏng cụ thể (ba lỗ hở/hồi quy mới sinh ra khi viết lại §6, trái `soan-spec` L3 và quy tắc `2-r2.md:334`):**
  1. **T3 (`2-r2.md:273, 307-308, 318`) đánh rơi nhánh `devtunnel nơi lạ` của `r1` (`2-r1.md:239`), khiến đột biến `so tên thay cho đường dẫn` không làm ca đích T3 đỏ:**
     - Để khoá thêm đột biến `đòi tên tunnel bằng đúng`, `r2` đổi `devtunnel nơi lạ` của `r1` thành dòng 22 `devtunnel.exe.old, nơi lạ`, đặt cạnh dòng 21 `dkmt-hostd.exe.old, nơi lạ` (`2-r2.md:307-308`).
     - Soát đủ 26 dòng của bảng T3 (`2-r2.md:287-312`): **không còn một dòng nào** thử tệp cũ (`Mã = không`, `Giờ = lệch`) gặp tiến trình mang đúng tên tệp cài đặt (`dkmt-hostd` / `dkmt-hostd.exe` hoặc `devtunnel` / `devtunnel.exe`) nằm ở **nơi lạ** (dòng 16–17 ở nơi đã biết nên vốn trả `CuaMinh`; dòng 18–19 là `node`/`node.exe` không có trong danh sách nơi cài; dòng 21–22 có đuôi `.exe.old`).
     - Hệ quả: nếu đột biến `so tên thay cho đường dẫn` ở §2.3 dòng 4 (`2-r2.md:97`) so `file_name()` của đường dẫn quan sát với `file_name()` của từng nơi cài đã biết — hoặc so gốc tên `dkmt-hostd`/`devtunnel` y như hàm `is_ours` gốc tại `supervisor.rs:491-496` — thì **cả 26 dòng của T3 đều cho ra kết quả giống hệt bảng chuẩn**, còn phần `So đường dẫn` của T3 (`2-r2.md:273`) chỉ nói `Hai tệp khác nhau` (không đòi hai tệp cùng tên ở hai thư mục khác nhau) và không gọi hàm phân loại. Đột biến khai cho T3 vì thế không làm T3 đỏ (dù T1 và T4 bắt được), trái quy tắc tự đặt tại `2-r2.md:334` (*"chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó"*) và `soan-spec` L3.
  2. **T6 (`2-r2.md:276, 322-332`) đánh rơi vế `cổng trống lại ⇒ sinh một` của `r1` (`2-r1.md:242`) và không có ca kiểm vòng lặp thử giữ cổng tối đa 5 giây ở bước 3 của `start` (`2-r2.md:125`):**
     - §2.5 `start` bước 3 (`2-r2.md:125`) thay thế `thread::sleep(Duration::from_millis(250))` của `supervisor.rs:867` bằng luật *"thử giữ cổng `127.0.0.1:<port>` **tối đa 5 giây** rồi thả"* để chờ HĐH thu hồi socket ngay sau `TerminateProcess`/`SIGKILL`.
     - Trong bảng 7 dòng của T6 (`2-r2.md:322-330`), mọi dòng thành công (hàng 2, 3, 4) đều có cổng trống ngay lần gọi đầu, còn hàng 7 (`mã lệch, cổng bị chiếm`) có cổng luôn bận tới hết hạn; không có nhánh nào cổng bận ở lần thử đầu rồi trống lại trong hạn 5 giây. Trong `#1874 r2` (`dkmt-hostd-ghi-trang-thai-2-r2.md:386`, G10), phép giữ cổng cũng chỉ thử hai cực "trống ngay" và "luôn bận".
     - Hệ quả: đột biến *"ở bước 3 của `start`, chỉ gọi giữ cổng đúng một lần (bỏ vòng thử lại trong 5 giây)"* — vẫn giữ nguyên hằng số hạn 5 giây để qua phép so `Hạn giữ cổng thật là 5 giây` (`2-r2.md:276`) — đi lọt **100% T1–T11 và G1–G20** trên cả hai nền, trong khi chạy thật sau `TerminateProcess`/`SIGKILL` sẽ dễ báo lỗi giả "cổng bị chiếm".
  3. **§6.3 dòng 11 (`2-r2.md:264`) khai sai sự thật về `ca có sẵn của #1874` cho `status`, `refresh-token`, luồng tunnel (trái `soan-spec` L3):**
     - `2-r2.md:264` ghi: `| §2.5: refresh-token, status, luồng tunnel giữ is_ours | không sửa mã; ca có sẵn của #1874 |`.
     - Đối chiếu trực tiếp `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md` và mã nền `supervisor.rs:624-647, 949-960, 1076-1084, 1203-1259`:
       - Vế `không sửa mã` đúng cho các dòng gọi `is_ours` ở `format_status_output` (`supervisor.rs:640`), `cmd_refresh_token` (`supervisor.rs:960`) và nhánh nhận lại tunnel của `supervise_tunnel` (`supervisor.rs:1080`), dù phần ghi PID/mã trong chính `supervise_tunnel` vẫn được sửa ở packet này.
       - Tuy nhiên vế `ca có sẵn của #1874` **sai đối với `status`**: `#1874 r2` không có cột `status` trong bảng §6.3 (`dkmt-hostd-ghi-trang-thai-2-r2.md:355-373`) và không có ca nào trong G1–G20 kiểm `TunnelReady`/`is_ours` của `format_status_output` (G4 chỉ kiểm `stop` khi chưa có tệp với `tunnelPid = 0` ở `:380`; G13 chỉ kiểm `start` trả bản có `url` mới ở `:389`; G18 chỉ chú thích `status` ở `main.rs` không đổi ở `:408`; hai ca gốc của `supervisor.rs:1203-1259` cũng không gọi `format_status_output`). Đồng thời, với `refresh-token` (G7/G9/G15) và luồng tunnel (G12), do `#1875` bổ sung mã khởi động khớp vào dữ liệu ca của `#1874` (`2-r2.md:334`), các ca này không phân biệt được `is_ours` với hàm phân loại mới nếu người thi công lỡ thay nhầm khi sửa `supervisor.rs`. Khai `ca có sẵn của #1874` cho cả ba nơi là làm tròn phần chưa có ca kiểm thành đã có, trái `soan-spec` L3 (`.claude/skills/soan-spec/SKILL.md:38`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:97, 125, 137, 264, 273, 276, 307-308, 318, 322-332, 334`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:239, 242`; `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:77, 295, 355-399, 405-417`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:491-496, 624-647, 865-867, 949-960, 1076-1084, 1203-1259`; `.claude/skills/soan-spec/SKILL.md:36-38` (L3).
- **Đề xuất vá cho cả lớp (ở một chỗ):**
  - *Vá ở đâu:* §6.3, §6.4 (T3, T6) và §6.5 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:264, 273, 276, 307-318, 322-332, 340-353`).
  - *Vá thế nào:*
    1. **T3 (`2-r2.md:273, 307-318`):** Thêm 2 dòng vào bảng T3 (thành bảng 28 dòng, cập nhật đúng số đếm L1) cho tệp cũ (`Mã = không`, `Giờ = lệch`) với **đúng tên cài đặt ở nơi lạ**: một dòng `dkmt-hostd` / `dkmt-hostd.exe` ở nơi lạ (`Vai cầu nối = KhongRo`, `Vai tunnel = KhongCon`) và một dòng `devtunnel` / `devtunnel.exe` ở nơi lạ (`Vai cầu nối = KhongCon`, `Vai tunnel = KhongRo`); đồng thời ở mục `So đường dẫn` của T3 nêu rõ `Hai tệp cùng tên ở hai thư mục khác nhau ⇒ khác`. Nhờ đó cả đột biến so `file_name()`/`stem` ở §2.3 dòng 4 lẫn ở hàm so đường dẫn đều làm đúng T3 đỏ trên cả hai vai.
    2. **T6 (`2-r2.md:276, 322-332`):** Thêm nhánh trong T6 (hoặc thêm một dòng vào bảng `start` của T6): cầu nối phải thay, đồ giả báo **cổng bận ở 1–2 lần thử đầu rồi trống trước hạn 5 giây ⇒ thành công, xoá cả ba trường, sinh 1**, kèm đột biến `chỉ thử giữ cổng một lần, không lặp trong hạn 5 giây` (và khôi phục kiểm `cổng trống lại` sau hàng 7 nếu muốn).
    3. **§6.3 dòng 11 & §6.5 (`2-r2.md:264, 340-353`):** Sửa ô `Ca` của §6.3 dòng 11 cho trung thực — bỏ lời khai `ca có sẵn của #1874` đối với `status`, và khoá luôn việc giữ nguyên 3 chỗ gọi `is_ours` bằng một mẫu quét tĩnh trong §6.5 (`\bis_ours\(`: nền `d6177c9` là 5 dòng — định nghĩa `:491`, `stop_tracked` `:502`, `format_status_output` `:640`, `cmd_refresh_token` `:960`, `supervise_tunnel` `:1080`; sau packet này còn đúng 4 dòng: định nghĩa + đúng ba chỗ giữ nguyên, kèm đột biến thay `is_ours` ở từng nơi trong ba nơi; hoặc nếu không thêm mẫu tĩnh thì ghi thẳng trong §6.3 và §11 rằng `status` chưa có ca và ba chỗ gọi `is_ours` chỉ đối chiếu bằng diff không sửa mã).
  - *Ca test kèm đột biến khoá cả lớp:* Ba bổ sung trên — khi chạy riêng từng đột biến: (1) so `file_name()` thay cho `canonicalize` ở §2.3 dòng 4 ⇒ T3 đỏ ở hai dòng đúng tên nơi lạ; (2) bỏ vòng lặp thử giữ cổng 5 giây ở bước 3 của `start` ⇒ T6 đỏ ở nhánh cổng bận lần đầu rồi trống; (3) bỏ hoặc đổi một lời gọi `is_ours` ở `format_status_output`/`cmd_refresh_token`/`supervise_tunnel` ⇒ T10 lệch đếm (hoặc ghi minh bạch chưa có ca cho `status` theo L3).

---

## Đánh giá các điểm cần soi, tương thích `#1874 r2` và §7 `nang_tran`

1. **Mục §6.2 — kiểm trạng thái đầu vào khác trạng thái cuối ở mọi ô (`2-r2.md:208, 217-248`):**
   - Nhờ đoạn **Trạng thái đầu vào** ở §6.1 (`2-r2.md:208`: cả ba trường khác trống, giờ khác 0 kể cả trên Linux, so giá trị thô trên đĩa), toàn bộ các ô xoá ở bảng 1 (T5, T6, T7) và các ô ghi ở bảng 2 (T7: `supervise` ghi, luồng tunnel ghi, cả khi đọc được lẫn không đọc được giờ) đều bắt đầu từ trạng thái khác trạng thái phải có ở cuối trên **từng trường** và **từng vai**, kể cả trên Linux (nơi giờ phải chuyển từ khác 0 về 0).
   - Các ô bảng 3 (Windows × Linux) đều có ca và đột biến khớp từng nền (chú ý T1/T2 khoá đủ ` (deleted)`, `WAIT_OBJECT_0`, `Z`/`X`, `SIGKILL`, `TerminateProcess` trả lỗi khi tiến trình tự thoát, và hạn 10 giây; T9 khoá mã lỗi 87/5, snapshot, handle không đọc được giờ và không mở được để tắt; T10 khoá `\bPROCESS_TERMINATE\b` và `\bopen\(pid, `).
2. **Bảng 26 dòng của T3 so với §2.2 và §2.3 (`2-r2.md:71-104, 283-318`):**
   - Đã kiểm tay từng dòng 1→26 cho **cả hai vai** (`Vai cầu nối`, `Vai tunnel`): **26/26 dòng khớp hoàn toàn** thứ tự ưu tiên của §2.1, §2.2 (8 dòng) và §2.3 (5 dòng), kể cả dòng 14–15 (`node`/`node.exe` giờ khớp ⇒ `CuaMinh` cho cả vai tunnel vì §2.3 dòng 1 đứng trước dòng 3, bắt được đột biến `xét tên trước giờ`), dòng 18–19 (giờ 0 và -1 không khớp dòng 1), dòng 20 (`node-helper.exe` bị loại vì `node` không phải tiền tố), và dòng 24–25 (mã sai PID hoặc sai tiền tố nền bị coi là không có mã).
   - Duy nhất phần thiếu là không có dòng nào thử **đúng tên tệp cài đặt ở nơi lạ** để bắt đột biến `so tên thay cho đường dẫn` ngay trong T3 (đã báo ở `S11`).
3. **Tương thích với `#1874 r2` (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md`):**
   - **Không có mâu thuẫn hay con trỏ sót từ `#1874 r1`:**
     - Con trỏ ở `2-r2.md:12` đã trỏ sang `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md`; §11 (`2-r2.md:397`) trỏ đúng `§11 của đặc tả #1874` về ca G2 đỏ một lần.
     - Luật từ chối (`2-r2.md:116`) mở rộng sang *"mọi vế của luật ấy"*, ăn khớp với 3 vế mới của `#1874 r2` §2.4 (gồm vế devtunnel chưa có `tunnelId`, và bỏ ngoại lệ `tunnelId` trống/cổng 0).
     - §2 mở đầu (`2-r2.md:61`) nối 2 cột PID của bảng 13 hàng "trường × phép chuyển" ở `#1874 r2` §2.4 sang đủ 3 trường mỗi vai; khi `start` thay cầu nối (kể cả khi đổi danh tính) bước 4 xoá cả 3 trường cầu nối, còn 3 trường tunnel giữ nguyên.
     - Nơi 3 và nơi 4 của `#1874 r2` §2.3 không nằm trong nhóm 5 nơi có đột biến thứ năm (`1, 2, 8, 9, 10` tại `dkmt-hostd-ghi-trang-thai-2-r2.md:315`), nên số `tám đột biến của hai nơi ấy` (`2-r2.md:334`) và 6 đột biến chạy lại trên G8/G11 (`2-r2.md:334`) khớp chính xác `#1874 r2`.
     - Lập luận ở §1 (`2-r2.md:51`) về đột biến thứ 17 của `#1874` (`dùng lại cầu nối dù danh tính vừa đổi`) hợp lý về mặt toán học: danh tính chỉ đổi được khi cầu nối là `KhongCon`, còn dùng lại cầu nối đòi `CuaMinh` có mã khởi động.
4. **Tính trung thực của lời khai phạm vi `is_ours` ở §4 (`2-r2.md:167-189`):**
   - Khớp chính xác mã nền `supervisor.rs:491-496, 640, 960, 1080-1135`, `bridge.rs:212-261`, `devtunnel-host.ps1:615-672`: cả ba giới hạn tồn dư của `is_ours`, cửa sổ "tunnel vừa mở, chưa ghi PID", Desktop Commander con, Linux tệp cũ gặp tiến trình người dùng khác, `DKMT_FORCE_PS_HOST=1` và thứ tự cập nhật `stop → thay tệp → start` đều khai thẳng và đúng mã.
   - *(Riêng câu ở §6.3 dòng 11 khai `ca có sẵn của #1874` cho `status` là chỗ không trung thực về độ phủ ca, đã tách vào `S11`.)*
5. **Đánh giá §7 `nang_tran` (`2-r2.md:361-370`, chờ chủ kho duyệt — không xếp là lỗi):**
   - **Lý do thuyết phục:** Giữ đúng lập luận không thể tách `start` khỏi `stop` trên cùng một tệp trạng thái; mức tăng từ `930` (`r1`) lên `1030` (`r2`) đến từ việc mở rộng ca test theo từng trường, từng vai (phần mã chỉ tăng 2 dòng từ `432 → 434`, phần ca tăng `413 → 517` theo lời khai bản thử). Đủ 4 trường theo `ADR-0053:33-37`, gắn mã `(E2)` đúng L7.
   - **Mức `2 tệp, 1030 dòng thêm` hợp lý** (biên đệm ~54 dòng so với ước lượng `951 + 25 = 976` dòng của bản thử), đủ chứa các bổ sung rất gọn ở T3, T6 và §6.5 từ `S11` (ước ~15–25 dòng) nếu con số lời khai `951` dòng của bản thử chính xác.

---

## Đã kiểm và sạch

- **Ba dòng khai đầu tệp (`2-r2.md:1-3`):** Khớp nguyên văn `.claude/skills/soan-spec/SKILL.md:107, 116, 122`, không kèm `ADR-0052`.
- **`review_class: sensitive` và `windows: required` (`2-r2.md:9-10`):** Khớp `_BANG_LOP` / `_tinh_lop_tu_write_set` của `ops/lease_publish.py:55-64, 381-401` (fail-closed) và `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53` (M3 bước 2).
- **Không đổi `Cargo.toml`/`Cargo.lock` (`2-r2.md:155`):** Khớp `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/Cargo.toml:1-22`, `main.rs`, `osutil.rs`, `basics.rs`, `bridge.rs`.
- **Phép cộng số dòng ở §3 và §7 (`2-r2.md:157-164, 366`):** `150 + 150 + 75 + 59 = 434`; `434 + 517 = 951` (khớp `951` ở §7); `951 + 25 = 976` (`khoảng 975`).
- **Số đo nền tĩnh trên `supervisor.rs:1-1202` (trước `mod tests {` tại dòng 1203) cho §6.5 (`2-r2.md:340-350`):** Tự đọc trọn tệp xác nhận đúng cả 8 số nền: `taskkill` = 1 (`:506`), `Command::new\(` = 9 (`:128, 142, 506, 510, 524, 614, 774, 927, 1086`), `fn kill\(pid: i32` = 0, `unsafe \{ kill\(pid` = 0, `TerminateProcess\(` = 0, `WaitForSingleObject\(` = 0, `\bPROCESS_TERMINATE\b` = 0, `\bopen\(pid, ` = 0; danh sách đóng 6 dòng `Command::new\(` sau packet khớp cấu trúc `#1874` + `#1875`; đủ 5 vế L6 (`2-r2.md:353`).
- **Đối chiếu từng mục tài liệu bắt buộc ở T10 (`2-r2.md:280`) với mọi lời hứa "tài liệu ghi" trong §2.4 và §4 (`2-r2.md:110, 175-176, 182`):** Đủ 7/7 mục, không sót câu nào.
- **§5 `muc_tieu` (L2), §8 `luat_dung` & §9 `pham_vi_e` (L7), §11 `chua_do_duoc` (L6(e)) và toàn bộ con trỏ mục `§` nội bộ:** Khớp hết (`§6.4`, `§6.5`, `§6.6` đã cập nhật đúng sau khi chèn §6.3; 6 vị trí cổng §20 đủ tại `2-r2.md:402`).
- **§10 `hinh_dang_ke_thua` (L4 & `ADR-0069` Q3 mục 2, `2-r2.md:383-393`):** Tự đọc trọn 4 tệp `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-{1,2,3,4}.json` và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2/review/verdict_lop/dac_ta-1.json` xác nhận chính xác cả 3 dòng và cả 3 cột số đếm (`4 → 2 · 1 (r1, lượt 1)`, `3 → 2 · 0`, `2 → 2 · 0`).

---

## Không đo được

Phiên này chỉ đọc tệp trong thư mục kho được giao (không chạy lệnh terminal, không truy cập git CLI, mạng, tệp ngoài kho hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md`:** Dùng đúng chuỗi `e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491` như được giao, không tự tính.
2. **Xác minh Git (OID, quan hệ tổ tiên và 3 phép đo OID land):** Không tự kiểm `HEAD == 1cc904f2c9353b75ed10ed2e8684f14322f46804`, quan hệ với `d6177c9`, hay 3 phép đo `git cat-file` / `git rev-list --first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Bản thử ngoài kho ở §1 (`2-r2.md:46-57`), cột "Bản thử của #1874" và "Sau packet này" ở §6.5 (`2-r2.md:340-351`) và số dòng `git diff --numstat` ở §3/§7 (`2-r2.md:157-164, 366`):** Nằm ngoài kho nên không đọc được; các số `43/43` Linux, `145` đột biến, `177/194` đột biến `#1874`, `45/45` DESKTOP (`SHA-256 874c23d1…`), kết quả G2 ở bản thử trước, `434 + 517 = 951` dòng thêm và 5 đột biến T10 lúc `06:26Z` là lời khai của người soạn — không coi là bằng chứng độc lập và không báo việc không đọc được là lỗi.
4. **Đếm toàn văn `cargo|dkmt` trên 6 tệp cổng §20 ở §11 (`2-r2.md:402`):** Không chạy lệnh grep/shell nên không tự đếm lại trên `ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml` tại `d6177c9`.
5. **Các phép đo máy thật ASUS/DESKTOP ở §1 và §11 (`2-r2.md:36-44, 396-401`):** Trạng thái tệp đang dùng của ASUS/DESKTOP, hành vi Win32 đo trực tiếp trên DESKTOP, nguyên nhân G2 đỏ một lần trên DESKTOP và đường dẫn cài đặt trên ASUS.
6. **Dữ liệu GitHub ngoài kho:** Nội dung Issue `#1875`, `#1874`, `#1873`, `#1867`, mục sổ `xet_lai_cach_lam` và các câu chốt của chủ kho trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-2",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491",
  "luc": "2026-12-24T08:25:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "finding_ids": [
        "S11"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Cả 3 vế lượt 1 (T6 xoá 3 trường ở mã khớp/mã lệch, T3 thêm node.exe/node giờ khớp và sửa đếm 26 dòng, T8 thêm cầu nối KhongRo) đã vá ở ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:208,278,283-318,322-332, nhưng bản vá sinh 3 lỗ mới cùng lớp: (1) bảng 26 dòng T3 (:307-308) thay devtunnel nơi lạ của r1 (2-r1.md:239) thành devtunnel.exe.old nên không còn dòng nào đúng tên cài đặt ở nơi lạ, khiến đột biến so tên thay cho đường dẫn (:318) để T3 xanh (trái :334 và L3); (2) bảng 7 dòng T6 (:276,322-332) rơi mất cổng trống lại của r1 (2-r1.md:242) và không thử cổng bận lần đầu rồi trống trong 5 giây (:125), để lọt đột biến bỏ vòng thử lại 5 giây qua cả T1-T11 lẫn G1-G20; (3) §6.3 dòng 11 (:264) khai ca có sẵn của #1874 cho refresh-token, status, luồng tunnel trong khi dkmt-hostd-ghi-trang-thai-2-r2.md:77,355-417 và supervisor.rs:1203-1259 không có ca nào kiểm status/TunnelReady còn G7/G9/G12/G15 không phân biệt được is_ours với hàm phân loại mới (trái L3)."
    }
  ]
}
```

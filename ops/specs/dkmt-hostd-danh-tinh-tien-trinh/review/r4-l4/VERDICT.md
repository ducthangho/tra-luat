VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md`
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `44fca7e7e3dc2fd2ae1d44c9028c93536886ea603ce011be922000dde648b578`
- **Commit kho (như được giao — không tự chạy `git rev-parse`):** `619e7c20a98d08468a0129e8d7bfa22d07c6628e`
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc, không chạy lệnh terminal, không ghi/sửa tệp, không mở tệp ngoài thư mục làm việc).
- **Tổng hợp:** Đóng thêm 1/2 lớp mở của lượt 3 (`|F|/|U| = 1/2 = 50%`; 0 lớp mới; 0 trong 4 lớp đã đóng ở các lượt trước bị mở lại). Còn **1** lớp mở ở mức `P2`: `S11` (`P2`); tổng `0` P0, `0` P1, `1` P2, `0` P3.
- **Lưu ý trung lập theo `ADR-0069` Q3 & Q4:** `r4` là revision thu hẹp thứ tư (`luot: 4`, không có `r5` theo `docs/adr/0069-dung-som-vong-va.md:53-57` và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md:16, 223`); lớp `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` đã xuất hiện ở 4 lượt khác nhau. Việc dừng `packet_id` hiện hành, ghi sổ và tách theo `ADR-0069` Q3 mục 2 thuộc phiên điều phối.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 2 finding mở của lượt 3 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-3.json` và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r3-l3/VERDICT.md`) trên `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md`, `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md` và mã nền hiện hành:

| Finding trước | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `S02` | `dong-bo-tep-trang-thai-va-thu-tu-tat` | `ĐÃ VÁ THẬT` | Cả 3 hở của lượt 3 đã đóng triệt để và không sinh hở P2 mới cùng cơ chế: (1) `r4.md:52, 103, 107-110` bám theo `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:83-108`, nơi `start` **từ chối** khi `tunnelId`/cổng/chế độ đổi mà cầu nối hoặc tunnel còn chạy (`!= KhongCon`), chỉ ghi cấu hình mới sau khi mọi lời gọi mạng ở bước 3 xong, và bỏ hẳn bước 5 của `r3` (`start` không bao giờ tắt tunnel) — triệt tiêu hoàn toàn lỗi ghi sớm `tunnelId` làm hỏng đường thử lại; (2) mâu thuẫn `Chuyển sang direct` với T10(e) bị xoá cùng bước 5 và thay bằng luật từ chối `chế độ đích là direct mà tunnel còn chạy` ở `dkmt-hostd-ghi-trang-thai-r3.md:84` nối với `r4.md:103`; (3) cửa sổ `supervise_tunnel` vừa `spawn` `devtunnel` chưa kịp ghi PID được khai thẳng tại `r4.md:158` kèm lệnh kiểm cụ thể trên Windows/Linux, bị khoá vào danh mục tài liệu bắt buộc tại T10 (`r4.md:199`) và ghi nhận độ dài chưa đo tại §11 (`r4.md:241`). Thứ tự `stop` (`r4.md:112-116`) giữ chặt cầu nối trước, đọc lại tunnel từ đĩa sau khi cầu nối thoát rồi mới tắt tunnel. Đóng lớp `dong-bo-tep-trang-thai-va-thu-tu-tat`. |
| `S11` | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | `VÁ SINH LỖI MỚI` | Các điểm hở cụ thể nêu ở lượt 3 đã được đóng hoặc bỏ cùng phạm vi thu hẹp: nhánh `tunnelId vừa đổi` và `KhongCon thì chỉ xoá` của bước 5 bị bỏ theo bước 5; §2.2 dòng 6 không xét tên khi mã khớp đã vào T1 (`r4.md:190`); §2.3 dòng 3 tên khác trên tệp cũ và dòng 2 không đọc được đường dẫn trên tệp cũ đã vào T3 (`r4.md:192`); nhánh `refresh-token` rời sang packet kế nhiệm (`r4.md:18, 151`). Tuy nhiên, việc viết lại bảng §6 (`T1–T11`) tự tạo ra 4 hở/hồi quy mới cùng cơ chế: (1) xoá bài kiểm và đột biến cho quy tắc `Linux cắt đuôi " (deleted)" trước` (`r4.md:90`) từng có ở T14 của `r3.md:184`; (2) xoá vế dương `fn kill\(` cho Linux tại T10 (`r4.md:199, 202`) từng có ở T16 của `r3.md:186` (trái `soan-spec` L6(a), để lọt đột biến `Command::new("/bin/kill")`), đồng thời làm mất mốc thời điểm đo nền của T10 (L5); (3) tách chờ quá hạn ra hàm riêng ở T2 (`r4.md:191`) và dùng khớp nối 3 việc (`nhìn một PID`, `liệt kê nơi cài`, `tắt một tiến trình`, `r4.md:182`) mà T5/T6/T7 (`r4.md:194-196`) không kiểm lỗi `tắt một tiến trình` ở `start` (`r4.md:109`) lẫn ở vai tunnel của `stop` (`r4.md:116`), và không kiểm `start` xoá đủ cả `mcpStartId` và `mcpStartFileTimeUtc` (`r4.md:58, 109`); (4) T3 (`r4.md:192`) yêu cầu `liên kết tới cùng tệp ⇒ bằng nhau` trên **cả hai nền** (`r4.md:204`), hồi quy so với phạm vi Linux của T14 `r3.md:184` và G3 `#1871 r3`, gây lỗi thiếu quyền `ERROR_PRIVILEGE_NOT_HELD` (1314) nếu dùng `symlink_file` trên máy Windows thường không bật Developer Mode. Mang sang `S11` (`P2`). |

---

## Bảng lớp

*(Bảng Markdown dưới đây gồm trọn 6 lớp theo dõi từ lượt 1 để xác nhận cả 4 lớp đã đóng ở các lượt trước không bị `r4` mở lại; mảng `bang_lop` trong khối JSON `verdict_lop.v1` cuối câu trả lời tuân đúng `ADR-0069` Q5 ràng buộc chéo #3: chỉ chứa đúng 2 lớp còn mở ở lượt 3.)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | Mọi thao tác đọc/cập nhật tệp trạng thái và tắt/thay cầu nối hoặc tunnel phải bảo toàn thứ tự nhân quả: không mất dữ liệu vai kia, không để cầu nối sống hồi sinh tunnel, không để lệch `tunnelId`/chế độ trên đĩa với tiến trình thật khi bước giữa chừng lỗi, và mọi cửa sổ tồn dư phải được khép hoặc khai rõ. | 9 chỗ (§2.1, §2.5 `start`/`stop`/`supervise`/`refresh-token`, §4, T5–T8, T10, tương tác `#1871 r3` §2.1–§2.7, `supervisor.rs`) | — | `dong` | `null` |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mọi tiêu chí §6 phải chạy được ngoại tuyến, cô lập, đúng phạm vi nền không đòi quyền đặc biệt, đỏ tất định, và mọi quy tắc bắt buộc ở §2 đều có đột biến làm đúng ca đích đỏ (đạt `soan-spec` L3 và L6). | 17 chỗ (lời dẫn §6, T1–T11, lệnh quét T10, phạm vi nền `r4.md:204`, nghiệm thu DESKTOP `r4.md:208`, đối chiếu từng quy tắc §2.1–§2.6) | `S11` | `mo` | `P2` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` *(đã đóng ở lượt 2, kiểm lại không tái mở)* | Tệp trạng thái cũ chuyển tiếp an toàn qua một lần thay cầu nối duy nhất; so đường dẫn bằng `canonicalize` (cắt ` (deleted)` trên Linux) đúng hai nền kể cả `\\?\`, chữ hoa tiếng Việt và nơi cài; không nhận nhầm bản ngoài nơi cài. | 5 chỗ (§2.2 dòng 6 & tên loại trừ, §2.3 dòng 1–5 & phép `canonicalize`, §2.5 dùng lại cầu nối, §4 `.exe.old`, nghiệm thu DESKTOP) | — | `dong` | `null` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` *(đã đóng ở lượt 2, kiểm lại không tái mở)* | Tắt tiến trình chống đua tái dùng PID, nhận đúng đã thoát/zombie và lỗi mở handle đã mất, giữ PID khi quá hạn 10 giây hoặc không đủ quyền, khai trung thực giới hạn dọn Desktop Commander con. | 4 chỗ (§2.4 Windows/Linux/10s, §4 Desktop Commander con, `bridge.rs:212-261`, T2/T10) | — | `dong` | `null` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` *(đã đóng ở lượt 3, kiểm lại không tái mở)* | Không tiến trình hợp lệ nào kẹt vĩnh viễn ở `KhongRo` khi PID cũ rơi vào tiến trình hệ thống sau khởi động lại trên nền chuẩn, và khi `KhongRo` thật luôn có đường thoát rõ ràng không tắt nhầm tiến trình lạ. | 6 chỗ (§2.2 dòng 1–8, §2.3 dòng 1–5, §2.5 `start`/`stop`/`refresh-token`, §2.6, §4, `supervisor.rs:944-990`) | — | `dong` | `null` |
| `tuan-thu-luat-dac-ta-va-quan-tri` *(đã đóng ở lượt 2, kiểm lại không tái mở)* | Đặc tả tuân thủ đủ L1–L7 của `soan-spec` và các ADR (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`), cộng số đo đúng, thu hẹp đúng Q3 mục 1 và gắn mã E đầy đủ. | 9 chỗ (`r4.md:1-3`, `r4.md:7-10`, §0 Q3 mục 1, §3 phép cộng 416/739/764, §5 L2, §7 `nang_tran`, §8–§9 L7, §10 L4, §11 L6(e)) | — | `dong` | `null` |

---

## Chi tiết từng finding còn mở

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md:182, 191-192, 194-196, 199, 202, 204` (§6: lời dẫn khớp nối, T2, T3, T5, T6, T7, T10 và dòng phạm vi nền), đối chiếu với `r4.md:58, 90, 98-99, 109, 116` (§2.1, §2.3, §2.4, §2.5).
- **Cơ chế hỏng cụ thể (các hồi quy và khe đột biến do viết lại §6 sinh ra, trái `soan-spec` L3, L6(a) và phá bất biến tự khai ở `r4.md:23`):**
  1. **Quy tắc `Linux cắt đuôi " (deleted)" trước` ở §2.3 (`r4.md:90`) mất hoàn toàn ca kiểm và đột biến trong T1–T11:** Khi gộp T14 của `r3.md:184` vào T3 (`r4.md:192`), `r4` giữ nguyên quy tắc cắt đuôi ` (deleted)` trên Linux ở §2.3 nhưng bỏ mất nhánh thử đuôi ` (deleted)` trong T3 (`r4.md:192` chỉ còn `liên kết tới cùng tệp ⇒ bằng nhau; hai đường dẫn không tồn tại ⇒ khác` với đột biến `so chuỗi thay cho canonicalize`). Mọi ca tiến trình thật (T1, T2) đều không xoá/thay tệp đang chạy trên đĩa. Vì vậy đột biến bỏ `strip_suffix(" (deleted)")` trên Linux — làm hỏng nhận diện cầu nối Linux cũ đang chạy sau khi `scripts/build-rust.sh:68` thay tệp bằng `mv -f` — vẫn để trọn bộ T1–T11 xanh (vi phạm `soan-spec` L3).
  2. **T10 (`r4.md:199, 202`) mất vế dương `fn kill\(` cho Linux (vi phạm `soan-spec` L6(a) và L3):** §2.4 (`r4.md:98`) yêu cầu trên Linux *"gửi `SIGKILL` bằng lời gọi hệ thống `kill`, không sinh lệnh `kill`"*. T16 của `r3.md:186` đã khoá bằng cả vế âm `Command::new\("kill"\)` (0 dòng) lẫn vế dương `fn kill\(` (≥ 1 dòng). `r4.md:199` bỏ mất `fn kill\(` nhưng ở `r4.md:202` vẫn khai `(a) có vế dương` dựa vào hai mẫu riêng của Windows (`TerminateProcess\(`, `WaitForSingleObject\(`). Do đó, một đột biến trên Linux thay lời gọi hệ thống `kill` bằng `Command::new("/bin/kill")` hoặc `Command::new("sh").args(["-c", "kill -9 ..."])` vẫn qua sạch cả T10 (`Command::new\("kill"\)` = 0, các mẫu Windows ≥ 2) lẫn T2 (tiến trình thử vẫn chết). *(Kèm thiếu sót L5 cùng dòng `r4.md:199`: các số `nền 1`, `nền 1`, `nền 0` bị rơi mất thời điểm đo vốn có ở `r3.md:186`, và `r4.md:202` ghi `rg -n '<mẫu>'` thiếu `-i` cho mẫu `taskkill` không phân biệt hoa thường.)*
  3. **Ba nhánh xử lý lỗi tắt và xoá mã ở `start`/`stop` (`r4.md:58, 99, 109, 116`) bị đột biến đi lọt T5, T6, T7:**
     - *Lỗi tắt cầu nối trong `start` (`r4.md:99, 109`):* `r4.md:109` bắt buộc thay cầu nối phải tắt theo §2.4 (quá hạn hoặc không đủ quyền ⇒ lỗi, giữ nguyên PID và mã). Nhưng T6 (`r4.md:195`) không có ca nào để hàm tắt giả trả lỗi trong `start`. Đột biến bỏ qua kết quả lỗi tắt cầu nối trong `start` (giống đúng mã nền `supervisor.rs:863` `stop_tracked(...)` không trả `Result`) vẫn qua sạch T4 (`KhongRo` đã bị chặn từ đầu lệnh), T5 (chỉ đo `stop`) và trọn T6; khi chạy thật mà tắt cầu nối không khoẻ bị quá hạn/không đủ quyền, `start` có thể xoá PID cũ và sinh cầu nối thứ hai.
     - *Lỗi tắt tunnel trong `stop` (`r4.md:99, 116`):* `r4.md:182` tách khớp nối thành 3 việc riêng (`nhìn một PID`, `liệt kê nơi cài`, `tắt một tiến trình`), và `r4.md:191` (T2) đã tách phép thử chờ quá hạn khỏi `stop` sang hàm chờ riêng (khác `r3.md:172` từng thử quá hạn qua `stop`). T5 (`r4.md:194`) kiểm `Tắt cầu nối lỗi` và `Tunnel KhongRo`, nhưng không kiểm `Tắt tunnel lỗi` (tunnel là `CuaMinh` mà `tắt một tiến trình` trả lỗi). Đột biến trong `stop` kiểm riêng `KhongRo` cho tunnel nhưng nuốt lỗi trả về của `tắt một tiến trình` rồi xoá `tunnelPid` về 0 (như mã nền `supervisor.rs:939`) vẫn qua sạch T1–T11.
     - *Xoá đủ 3 trường khi `start` thay cầu nối (`r4.md:58, 109`):* §2.1 đòi xoá PID phải xoá cùng lúc cả 3 trường (`*Pid`, `*StartId`, `*StartFileTimeUtc`), nhưng T7 (`r4.md:196`) chỉ kiểm điều này sau `stop`, còn T6 (`r4.md:195`) không khẳng định `mcpStartId` và `mcpStartFileTimeUtc` về rỗng/0 trước khi sinh tiến trình nền. Đột biến giữ nguyên dòng `mcp_pid = 0` của `#1871` trong `start` mà quên xoá `mcpStartId`/`mcpStartFileTimeUtc` vẫn qua sạch T1–T11.
  4. **T3 (`r4.md:192`) đòi `liên kết tới cùng tệp ⇒ bằng nhau` trên cả hai nền (`r4.md:204`), có nguy cơ không chạy được trên máy Windows thường không bật Developer Mode:** Khác với `r3.md:184` (T14 tách rõ symlink sang Linux, Windows thử chữ hoa/`\\?\`/`/`/`\`) và `dkmt-hostd-ghi-trang-thai-r3.md:202, 204` (G3, G5 giới hạn liên kết ở Linux), `r4.md:204` quy định `T1–T8 chạy trên cả hai nền` mà không ghi ngoại lệ nền hay cách dựng liên kết không cần quyền nâng cao cho nhánh `liên kết tới cùng tệp` của T3. Trên Windows không bật Developer Mode và không chạy bằng quyền Administrator, `std::os::windows::fs::symlink_file` thất bại với `ERROR_PRIVILEGE_NOT_HELD` (1314) làm tiêu chí đỏ vì hạ tầng thay vì đo `canonicalize`.
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md:23, 58, 90, 98-99, 109, 116, 182, 191-192, 194-196, 199, 202, 204`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:172, 184, 186`; `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:202, 204`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:503-509, 863, 939`; `.agents/skills/dieu-khien-may-tinh/scripts/build-rust.sh:68`; `.claude/skills/soan-spec/SKILL.md:34-36, 40-75` (L3, L5, L6(a)).
- **Đề xuất vá cho cả lớp (ở một chỗ):**
  - *Vá ở đâu:* §6 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md:192, 194-196, 199, 202, 204`) — *(khi tách theo `ADR-0069` Q3 mục 2 sang đặc tả packet kế nhiệm, chốt ngay bảng §6 của đặc tả mới trước khi review)*.
  - *Vá thế nào:*
    1. **T3 (`r4.md:192, 204`):** Bổ sung nhánh Linux `đường dẫn có đuôi " (deleted)" trỏ tới tệp đang tồn tại ở nơi cài ⇒ bằng nhau` (đột biến: `bỏ cắt đuôi " (deleted)" trên Linux`); đồng thời ghi rõ nhánh `liên kết tới cùng tệp` là `Linux: symlink tới cùng tệp; Windows: khác hoa thường / dấu gạch chéo / đoạn .. (hoặc junction không cần quyền Admin) tới cùng tệp ⇒ bằng nhau` để T3 chạy tất định trên mọi máy Windows không phụ thuộc Developer Mode.
    2. **T5, T6, T7 (`r4.md:194-196`):** Thêm vào **T5** nhánh `Tắt tunnel lỗi (CuaMinh, hàm tắt trả lỗi) ⇒ lỗi, cầu nối đã tắt và xoá PID cùng mã, PID và mã tunnel còn nguyên` (đột biến: `bỏ qua lỗi tắt ở vai tunnel`); thêm vào **T6** nhánh `Tệp cũ CuaMinh mà hàm tắt cầu nối trả lỗi ⇒ lỗi, không kiểm cổng, không sinh, PID và mã cũ còn nguyên` và khẳng định sau khi `start` xoá cầu nối cũ thì cả `mcpPid`, `mcpStartId`, `mcpStartFileTimeUtc` đều về 0/rỗng (đột biến: `bỏ qua lỗi tắt cầu nối ở start`; `sót xoá mcpStartId/mcpStartFileTimeUtc ở start`).
    3. **T10 (`r4.md:199, 202`):** Khôi phục vế dương cho Linux `fn kill\(` ít nhất 1 dòng (nền 0) và lời gọi trong thân nhánh Linux; bổ sung thời điểm đo nền + commit (L5) cho mọi số nền của T10, và nêu rõ dùng `rg -ni` (hoặc `(?i)taskkill`) trong lệnh quét ở `r4.md:202`.
  - *Ca test kèm đột biến khoá cả lớp:* Bộ bốn bổ sung trên (T3 ` (deleted)` + phạm vi nền Windows không cần quyền symlink; T5 `tắt tunnel lỗi`; T6 `tắt cầu nối lỗi` + kiểm xoá đủ 3 trường; T10 vế dương `fn kill\(`) — khi áp đủ, mọi quy tắc bắt buộc của §2.1–§2.6 và L6(a) đều có đột biến làm đúng ca đích đỏ tất định trên cả Linux và Windows thường.

---

## Đánh giá riêng các điểm cần soi, phạm vi thu hẹp và §7 `nang_tran`

1. **Bảng §2.2 và §2.3 (`r4.md:61-93`):**
   - **Không có đường tắt nhầm:** Ba đường duy nhất dẫn tới `CuaMinh` là (i) §2.2 dòng 6 (trùng `startId` đúng nền, đúng PID và đúng giờ tạo/mốc boot), (ii) §2.3 dòng 1 (Windows `*StartFileTimeUtc > 0` khớp tuyệt đối `FILETIME` 100 ns; trên Linux giờ thật luôn 0 nên không bao giờ khớp), và (iii) §2.3 dòng 4 (tệp cũ, đọc được đường dẫn, không thuộc tên loại trừ, và `canonicalize` khớp đúng một nơi cài đã biết; không bao giờ có `node`). Rủi ro còn lại của dòng 4 khi PID cũ tái dùng cho cùng bản cài trước khi nâng cấp đã được khai rõ và chấp nhận ở `r4.md:92`.
   - **Không coi là đã hết (`KhongCon`) khi tiến trình của mình còn sống:** Mọi nhánh `KhongCon` (PID 0/chính mình; `ERROR_INVALID_PARAMETER`/`ENOENT`/`ESRCH`; `WAIT_OBJECT_0`/`Z`/`X`; bảng tiến trình Windows không có PID hoặc tên chắc chắn khác; `startId` hợp lệ nhưng lệch; tệp cũ có đường dẫn đọc được và tên chắc chắn khác) đều không loại nhầm `dkmt-hostd*`, `node`/`node.exe` hay `devtunnel*` đang sống.
   - **Độ phủ đầu vào và hai quy tắc đã bỏ ở `r4`:** Bảng 8 dòng §2.2 + 5 dòng §2.3 phủ trọn đầu vào (dòng cuối đều có chốt `KhongRo` an toàn). Bỏ luật riêng `node` lệch giờ trên Windows chỉ chuyển ca tệp PowerShell+Node cũ bị cấp lại PID cho một `node.exe` khác sang `KhongRo` có lối thoát §2.6 (an toàn, không phải tiến trình hệ thống). Bỏ bước so `boot_id` trước khi mở `/proc/<pid>` trên Linux giữ nguyên phục hồi sau khởi động lại trên Linux mặc định (`hidepid=0`, `/proc/<pid>/stat` đọc được ⇒ dòng 7 `KhongCon`) và `hidepid=2` (`ENOENT` ⇒ dòng 2 `KhongCon`); chỉ cấu hình ít gặp `hidepid=1` (nơi `/proc/<pid>/stat` trả `EACCES`) rơi sang `KhongRo` có lối thoát §2.6 — không mở lại lớp ở mức P2. Dùng `fs::canonicalize` hai vế trên Windows (dựa trên `GetFinalPathNameByHandleW`) giải quyết gọn `\\?\`, `\\?\UNC\`, `/`/`\`, hoa thường tiếng Việt, junction và 8.3 mà không phải tự chuẩn hoá chuỗi.
2. **Mục §2.5, tương tác với `is_ours` cũ, thoát `KhongRo` từ xa và tính tự đứng của bản thu hẹp (`r4.md:101-120, 149-170`):**
   - **Không sinh lỗi mới so với hiện nay (`master` + `#1871 r3`):** `start`, `stop` và luật từ chối của `#1871` chặt hơn rõ rệt; `supervise` và `supervise_tunnel` ghi sẵn `*StartId`/`*StartFileTimeUtc` để tương thích ngay với packet kế nhiệm; `supervise_tunnel`, `status` và `refresh-token` giữ `is_ours` nên hành vi của chúng không lùi so với hiện nay. Phần còn lại sau khi bỏ mục tiêu 3 (theo `ADR-0069` Q3 mục 1) đứng được một mình và không mâu thuẫn với `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md`.
   - **Thoát khi gặp `KhongRo` từ xa:** Khi `start` gặp `KhongRo` (ở cầu nối hay tunnel), lệnh dừng ngay ở bước đầu mà không tắt cầu nối hay tunnel đang phục vụ, nên kết nối từ xa vẫn còn sống để người dùng kiểm PID và xử lý theo §2.6 (nếu là chương trình khác thì chỉ cần đặt `mcpPid` hoặc `tunnelPid` về 0 — §2.2 dòng 1 và §2.1 dòng 57 tự vô hiệu mã cũ nên không sợ kẹt; nếu đúng là cầu nối/tunnel cũ thì tắt nó và chạy lại `start` trong cùng một script). Khi cầu nối khoẻ và tunnel là `devtunnel` ở đường dẫn lạ trên tệp cũ, `refresh-token` giữ `is_ours` vẫn xoay token bình thường nên không tự cắt kết nối sau 24 giờ. *(Lưu ý trình bày mức P3, không chặn: câu ở `r4.md:120` "không có tunnel thứ hai nào được mở cạnh một tunnel không rõ" hơi mạnh hơn phần giới hạn khai trung thực ở §4 `r4.md:151, 158`, vì nếu tunnel chuyển sang `KhongRo` trong lúc tiến trình nền đã chạy — như đổi tên `devtunnel.exe.old` trên tệp cũ — hoặc trong cửa sổ tunnel vừa mở chưa ghi PID, luồng tunnel dùng `is_ours` vẫn có thể mở thêm tunnel; tuy nhiên §4 đã khai rõ cả hai giới hạn này.)*
   - **Tính trung thực của §4 (`r4.md:149-170`):** Trung thực và đầy đủ: tách rõ nội dung sang packet kế nhiệm (mục tiêu 3 của `r3`), khai thẳng hai giới hạn đang có của `is_ours`, cửa sổ "tunnel vừa mở, chưa ghi PID" kèm lệnh kiểm Windows/Linux, giới hạn Desktop Commander con, Linux tệp cũ gặp tiến trình người dùng khác, `DKMT_FORCE_PS_HOST=1` và thứ tự cập nhật `stop` → thay tệp → `start`.
3. **Mục §2.4 (`r4.md:94-100`):**
   - Windows: mở handle có `PROCESS_TERMINATE`, phân loại lại trên chính handle ấy rồi `TerminateProcess` và chờ trên cùng handle (tính theo kết quả chờ, không theo giá trị trả về của `TerminateProcess`) đóng chặt đua tái dùng PID và đua tự thoát trước `TerminateProcess`; `WaitForSingleObject` nhận đúng tiến trình đã chết còn cha giữ handle.
   - Linux: phân loại lại ngay trước lời gọi hệ thống `kill(pid, SIGKILL)` (không sinh lệnh `kill`), coi `Z`/`X` là đã thoát, hạn chờ 10 giây, giữ nguyên PID và mã khi quá hạn hoặc không đủ quyền, khai rõ khe đua còn lại. (Với `mcpPid: u32 > i32::MAX`, `/proc/<pid>/stat` trả `ENOENT` ⇒ `KhongCon` ở §2.2 dòng 2 nên không thể lọt tới `kill(-1, SIGKILL)`.)
4. **Mục §6 (`r4.md:180-209`):**
   - Thiết kế cô lập tốt (tái dùng chỗ thay được của `#1871`, cấm mọi cổng cố định, tiến trình thử tự sao tệp test + `#[ignore]`, nghiệm thu DESKTOP bổ sung bước 5 thử `csrss.exe` rất sát mục tiêu 4). Tuy nhiên vẫn còn 4 lỗ hở/hồi quy thực tế ở T3, T5, T6, T7, T10 như phân tích tại `S11`.
5. **Đánh giá §7 `nang_tran` (`r4.md:210-220` — đang chờ chủ kho duyệt, không xếp là lỗi):**
   - **Lý do thuyết phục (kèm điều kiện):** Đã tách trọn phần ghi tệp trạng thái đồng thời sang `#1871` và đã thu hẹp bỏ mục tiêu 3 của `r3`; tách tiếp thì `start` và `stop` sẽ dùng hai cơ chế nhận diện khác nhau trên cùng một tệp trạng thái. Khối khai đủ 4 trường `ADR-0053:33-37` và gắn `(E2)` đúng L7.
   - **Mức `2 tệp, 850 dòng thêm` hợp lý nếu số đo bản thử chính xác:** So với lời khai `739` dòng mã+ca cộng `~25` dòng tài liệu (`~764` dòng), biên dư `~86` dòng đủ để hấp thụ các bổ sung ca test từ `S11` và chỉnh sửa khi chạy Windows thật. *(Lưu ý: bản thử nằm ngoài kho nên reviewer không tự xác minh được con số `739`.)*

---

## Đã kiểm và sạch

- **Tương thích `r4` với `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md`:** Đối chiếu toàn bộ §2.1–§2.7 và G1–G18 của `#1871 r3`: không có mâu thuẫn; hàm phân loại §2.2 không gọi mạng, không chạy chương trình con và không chờ nên gọi trong `prepare_state` dưới `FileLock` vẫn giữ bất biến `dkmt-hostd-ghi-trang-thai-r3.md:72`; thứ tự phụ thuộc (`#1863` → `#1871` → `#1867`) nhất quán (`r4.md:147`, `dkmt-hostd-ghi-trang-thai-r3.md:162`).
- **Ba dòng khai đầu tệp (`r4.md:1-3`):** Khớp nguyên văn `.claude/skills/soan-spec/SKILL.md:107, 116, 122`, không kèm `ADR-0052`.
- **Phân loại `review_class: sensitive` và `windows: required` (`r4.md:9-10`):** Khớp `_BANG_LOP` / `_tinh_lop_tu_write_set` tại `ops/lease_publish.py:55-64, 381-401` (fail-closed) và `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53` (M3 bước 2).
- **Thu hẹp theo `ADR-0069` Q3 mục 1 (`r4.md:16-18, 171-179, 223`):** Bỏ đúng 1 mục tiêu (mục tiêu 3 của `r3.md:155`), không thêm mục tiêu mới, đưa phần bỏ sang packet kế nhiệm ở §4 (`r4.md:151`) và tuyên bố không có `r5`.
- **Phép cộng kích thước ở §3 và §7 (`r4.md:142-145, 215`):** `169 + 141 + 68 + 38 = 416`; `416 + 323 = 739` (khớp `739` ở §7); `739 + 25 = 764` (`khoảng 765`).
- **Số đo nền tĩnh trên `supervisor.rs:1-1202` (trước `mod tests {` ở dòng 1203) cho T10:** Tự đọc trọn tệp xác nhận `taskkill` = 1 dòng (`supervisor.rs:503`), `Command::new("kill")` = 1 dòng (`supervisor.rs:506`), `TerminateProcess(` = 0, `WaitForSingleObject(` = 0, `fn kill(` = 0.
- **Không đổi `Cargo.toml`/`Cargo.lock` (`r4.md:136`):** Khớp `Cargo.toml:1-22`, `main.rs:1-238`, `osutil.rs:1-257`, `basics.rs:1-764`.
- **Chiếu mục tiêu sang `write_set` (L2), `hinh_dang_ke_thua` (L4), `luat_dung` & `pham_vi_e` (L7), và 6 vị trí cổng §20 (L6(e)):** Mọi mục §5 chiếu về `(tệp 1)` hoặc `(tệp 2)`; §10 giữ `khong_ap_dung`; mọi chỗ nhắc chờ/hỏi chủ kho đều gắn mã `E2`/`E4`; §9 tách rõ `Chạm E4` và `Không chạm E5`; §11 liệt kê đủ 6 vị trí cổng §20 (`docs/PROTOCOL_DA_PHIEN.md:1775`) với mốc `04:06Z 24-12-2026` trên `f3dd70f`.

---

## Không đo được

Phiên này chỉ đọc tệp trong thư mục kho được giao (không chạy lệnh terminal, không truy cập git CLI, mạng, tệp ngoài kho hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md`:** Dùng đúng chuỗi `44fca7e7e3dc2fd2ae1d44c9028c93536886ea603ce011be922000dde648b578` như được giao, không tự tính.
2. **Xác minh Git (OID, quan hệ tổ tiên và 3 phép đo OID land):** Không tự kiểm `HEAD == 619e7c20a98d08468a0129e8d7bfa22d07c6628e`, quan hệ với `bbe8290`/`f3dd70f`, hay 3 phép đo `git cat-file` / `git rev-list --first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Bản thử ngoài kho ở §1 (`r4.md:41-48`) và số liệu `git diff --numstat` rút từ bản thử ở §3/§7 (`r4.md:138-145, 215`):** Nằm ngoài kho nên không đọc được; kết quả `39/39` Linux, `45` đột biến, `41/41` DESKTOP (`SHA-256 3246f98e…`) và `416 + 323 = 739` dòng thêm là lời khai của người soạn, không được tính là bằng chứng độc lập và không bị báo lỗi.
4. **Đếm toàn văn `cargo|dkmt` trên 6 tệp cổng §20 ở §11 (`r4.md:242`):** Không chạy công cụ grep/shell nên không tự đếm lại trên `ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml` tại `f3dd70f`.
5. **Các phép đo máy thật ASUS/DESKTOP ở §1, §6, §11 (`r4.md:29-39, 206, 238-241`):** Trạng thái tiến trình thực tế trên ASUS/DESKTOP, hành vi Win32 đo trực tiếp trên DESKTOP và kết quả 17/17 trên `bbe8290` (`SHA-256 756e0da3…`).
6. **Dữ liệu GitHub ngoài kho:** Nội dung Issue `#1867` (gồm hai mục sổ đăng lúc `04:34:40Z 24-12-2026`), `#1871`, `#1844`, trạng thái PR `#1863` và chỉ đạo chủ kho trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh",
  "loai": "dac_ta",
  "luot": 4,
  "doi_tuong": "44fca7e7e3dc2fd2ae1d44c9028c93536886ea603ce011be922000dde648b578",
  "luc": "2026-12-24T04:42:00Z",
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
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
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
      "finding_id_truoc": "S02",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r4.md:52, 103, 107-116 kế thừa dkmt-hostd-ghi-trang-thai-r3.md:83-108 (start từ chối khi tunnelId/cổng/chế độ đổi hoặc chế độ đích direct mà còn tiến trình khác KhongCon, chỉ ghi cấu hình mới sau khi lời gọi mạng xong, bỏ hẳn bước 5 của r3 nên start không bao giờ tắt tunnel); r4.md:158, 199, 241 khai thẳng cửa sổ tunnel vừa mở chưa ghi PID kèm lệnh kiểm và đưa vào danh mục tài liệu bắt buộc T10; stop giữ thứ tự cầu nối trước, đọc lại tunnel sau khi cầu nối thoát rồi mới tắt tunnel."
    },
    {
      "finding_id_truoc": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Các khe lượt 3 đã được đóng hoặc bỏ theo thu hẹp (T1 kiểm mã khớp đổi tên ở r4.md:190; T3 kiểm tên khác và không đọc được đường dẫn trên tệp cũ ở r4.md:192), nhưng viết lại bảng §6 sinh 4 hở/hồi quy mới: (1) bỏ ca và đột biến cho quy tắc Linux cắt đuôi ' (deleted)' trước ở r4.md:90 (từng có ở r3.md:184 T14); (2) T10 (r4.md:199, 202) bỏ vế dương fn kill( cho Linux (từng có ở r3.md:186 T16), vi phạm L6(a) để lọt Command::new(\"/bin/kill\"), và bỏ mất thời điểm đo nền (L5); (3) T5/T6/T7 (r4.md:194-196) không kiểm lỗi tắt cầu nối ở start (r4.md:109, supervisor.rs:863), không kiểm lỗi tắt tunnel ở stop (r4.md:116, supervisor.rs:939) sau khi T2 tách chờ quá hạn ra hàm riêng, và không kiểm start xoá đủ mcpStartId/mcpStartFileTimeUtc (r4.md:58, 109); (4) T3 (r4.md:192, 204) đòi liên kết tới cùng tệp trên cả hai nền (bỏ phạm vi Linux của r3.md:184), dễ lỗi quyền ERROR_PRIVILEGE_NOT_HELD trên máy Windows thường không bật Developer Mode."
    }
  ]
}
```

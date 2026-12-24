VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md`
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `ee8c6dde2a84de1eda97f7adf079de93ea632b48086552e30d077a21228329bb`
- **Commit kho (như được giao — không tự chạy `git rev-parse`):** `d4b7700d0e66aa9fd31a9f246084926e403d73a6`
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc, không chạy lệnh terminal, không ghi tệp, không mở tệp ngoài thư mục làm việc).
- **Tổng hợp:** Đóng thêm 1/3 lớp còn mở của lượt 2 (`|F|/|U| = 1/3 = 33,3%`; 0 lớp mới; 0 lớp đã đóng ở lượt 2 bị mở lại). Còn **2** lớp mở ở mức `P2`: `S02` (`P2`) và `S11` (`P2`); tổng `0` P0, `0` P1, `2` P2, `0` P3.
- **Lưu ý trung lập theo `ADR-0069` Q2 & Q4:** Đây là revision đặc tả thứ 3 đã qua review (`r3`, `luot: 3`), và hai lớp `dong-bo-tep-trang-thai-va-thu-tu-tat`, `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` xuất hiện ở 3 lượt khác nhau; việc ghi sổ `xet_lai_cach_lam` và chọn đường đi (thu hẹp theo Q3 mục 1 hay tách theo Q3 mục 2) thuộc phiên điều phối.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 3 finding mở của lượt 2 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-2.json`) trên `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md`, `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md` và mã nền hiện hành:

| Finding trước | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `S02` | `dong-bo-tep-trang-thai-va-thu-tu-tat` | `VÁ HỜ` | `r3.md:102-106` đã thêm bước đọc lại PID và mã tunnel từ đĩa sau khi cầu nối đã thoát ở cả `start` bước 5 lẫn `stop`, và ghi rõ bước nào xoá PID vai nào (đóng phần ghi rõ PID ở bước 4/5/6). Tuy nhiên lớp vẫn hở theo 3 biểu hiện cùng cơ chế: (1) `r3.md:100, 103` thêm `hoặc tunnelId vừa đổi` vào bước 5 nhưng giữ bước 2 (`chuẩn bị tunnel và token như hiện nay`, nơi `dkmt-hostd-ghi-trang-thai-r2.md:71, 85` ghi `tunnelId` mới xuống đĩa trước bước 4–5), nên nếu bước 2 (lỗi mạng), bước 4 hoặc bước 5 (quá hạn/`KhongRo`) lỗi, đĩa đã mang `tunnelId` mới trong khi cầu nối/tunnel cũ vẫn mang `tunnelId` cũ — lần `start` kế tiếp thấy `tunnelId` không đổi, bỏ qua bước 4–5 và dùng lại cầu nối cũ hoặc nhận lại tunnel cũ của `tunnelId` cũ như `CuaMinh`; (2) `r3.md:103` viết `Chuyển sang direct` thay vì `Ở chế độ direct`, mâu thuẫn với T10(e) (`r3.md:180`, nơi cầu nối đã ở `direct` và được dùng lại) và bỏ sót tunnel khi thử lại sau lần lỗi đã ghi `direct`; (3) cửa sổ `supervise_tunnel` vừa gọi `spawn` mở `devtunnel` nhưng cầu nối bị `TerminateProcess`/`SIGKILL` trước khi `update_host_state` ghi `tunnelPid` (bị kéo dài vô hạn bởi vòng thử lại mỗi giây ở `dkmt-hostd-ghi-trang-thai-r2.md:94`) không bị khép cũng không được khai ở §2.5/§4/`references/devtunnel.md`. Mang sang `S02` (`P2`). |
| `S04` | `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | `ĐÃ VÁ THẬT` | `r3.md:116-119` (§2.5 `refresh-token`) tách hẳn chế độ trước: `direct` không xét tunnel, không xử lý token, chỉ gọi `start` khi cầu nối không khoẻ (khớp `supervisor.rs:948-962`); `devtunnel` giữ xử lý token khi cầu nối khoẻ và tunnel `CuaMinh` hoặc `KhongRo` (kèm cảnh báo §2.6 ra stderr khi `KhongRo`), còn lại gọi `start`. T15 (`r3.md:185`) kiểm nhánh `direct` và đột biến bỏ tham số chế độ (phần còn thiếu kiểm riêng cờ cảnh báo §2.6 khi `KhongRo` thuộc lớp tiêu chí `S11`). Toàn lớp `mac-ket-khong-ro-va-tu-dong-hoi-phuc` sạch, đóng lớp. |
| `S11` | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | `VÁ HỜ` | `r3.md:173, 179-180, 182, 186` đã đóng đủ 6 khe nêu ở lượt 2 (T10(a) chạy cả hai chế độ, T12 thêm lỗi đọc giờ và `boot_id`, T3 thêm `stop` khi cầu nối `CuaMinh` + tunnel `KhongRo`, T10(e) thêm `direct` dùng lại, T16 thêm quét `Command::new("kill")` và `fn kill(`, T9 thêm nhánh mã lệch `KhongCon`). Tuy nhiên quét trọn §2 đối chiếu T1–T17 cho thấy 4 quy tắc bắt buộc vẫn không có đột biến nào làm ca đỏ: (1) nhánh mới `tunnelId vừa đổi` và nhánh `KhongCon thì chỉ xoá` của bước 5 (`r3.md:103`) vắng hoàn toàn ở T10 (`r3.md:180`); (2) §2.2 dòng 7 (`r3.md:65, 69`: có mã khớp thì `CuaMinh` không xét tên, kể cả `.exe.old`) và §2.3 dòng 2 (`r3.md:79`: tệp cũ mở được mà tên chắc chắn khác ⇒ `KhongCon`) không có ca nào kiểm; (3) §2.2 gạch 3 (`r3.md:71`: lỗi đọc đường dẫn không đổi thành chuỗi rỗng) không được kiểm trên tệp cũ ở T12 (`r3.md:182` chỉ giả lập lỗi đọc giờ); (4) T15 (`r3.md:185`) gộp `(devtunnel, khoẻ, CuaMinh)` và `(devtunnel, khoẻ, KhongRo)` vào cùng một kết quả `chỉ xử lý token`, không phân biệt phát cảnh báo §2.6 (`r3.md:119`). Mang sang `S11` (`P2`). |

---

## Bảng lớp

*(Bảng Markdown dưới đây gồm trọn 6 lớp đã theo dõi từ lượt 1 để hiển thị cả 3 lớp đã đóng từ lượt 2 và xác nhận không tái mở; mảng `bang_lop` trong JSON `verdict_lop.v1` cuối câu trả lời tuân đúng `ADR-0069` Q5 ràng buộc chéo #3: chỉ chứa đúng 3 lớp mở ở lượt liền trước.)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | Mọi thao tác đọc/cập nhật tệp trạng thái và tắt/thay cầu nối hoặc tunnel phải bảo toàn thứ tự nhân quả: không mất dữ liệu vai kia, không để cầu nối sống hồi sinh tunnel, không để lệch `tunnelId`/chế độ trên đĩa với tiến trình thật khi bước giữa chừng lỗi, và mọi cửa sổ tồn dư phải được khép hoặc khai rõ. | 8 chỗ (§2.1, §2.5 `start` bước 1–6, `stop`, luồng tunnel, §4, T10, T16, tương tác `#1871 r2` §2.3–§2.4) | `S02` | `mo` | `P2` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | Không tiến trình hợp lệ nào kẹt vĩnh viễn ở `KhongRo` sau khởi động lại hoặc ở chế độ `direct`/`devtunnel`, không mở tunnel thứ hai khi `KhongRo`, và khi `KhongRo` thật luôn có đường thoát rõ ràng không tắt nhầm tiến trình lạ hay gián đoạn xoay token. | 7 chỗ (§2.2 bảng 9 dòng, §2.3 dòng 1–5, §2.5 `start`/`stop`/luồng tunnel/`status`/`refresh-token`, §2.6) | — | `dong` | `null` |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | Mọi tiêu chí §6 phải chạy được ngoại tuyến, cô lập, đúng phạm vi nền, đỏ tất định, và mọi quy tắc bắt buộc ở §2 đều có đột biến làm đúng ca đích đỏ. | 20 chỗ (lời dẫn §6, T1–T17, phạm vi nền, nghiệm thu cuối DESKTOP, đối chiếu từng quy tắc §2.1–§2.6) | `S11` | `mo` | `P2` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` *(đã đóng ở lượt 2, kiểm nhanh không tái mở)* | Tệp trạng thái cũ chuyển tiếp an toàn qua một lần thay cầu nối duy nhất, chuẩn hoá đường dẫn đúng hai nền kể cả `\\?\`, tiếng Việt, symlink, `(deleted)`, `.exe.old`, không nhận nhầm bản ngoài nơi cài. | 4 chỗ (§2.2 bỏ đuôi `.exe`, §2.3, §2.5 bước 3, T9 & nghiệm thu DESKTOP) | — | `dong` | `null` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` *(đã đóng ở lượt 2, kiểm nhanh không tái mở)* | Tắt tiến trình chống đua tái dùng PID, nhận đúng đã thoát/zombie và lỗi mở handle đã mất, giữ PID khi quá hạn 10 giây, khai trung thực giới hạn dọn Desktop Commander con. | 4 chỗ (§2.4 Windows/Linux/10s, §4 Desktop Commander con, T2/T13/T16) | — | `dong` | `null` |
| `tuan-thu-luat-dac-ta-va-quan-tri` *(đã đóng ở lượt 2, kiểm nhanh không tái mở)* | Đặc tả tuân thủ đủ L1–L7 của `soan-spec`, các ADR định tuyến (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`), cộng ước lượng đúng và gắn mã E đầy đủ. | 8 chỗ (3 dòng khai đầu, §0, §3 phép cộng 660, §5 L2, §6 T16 L5–L6, §7 `nang_tran`, §8–§10 L4/L7, §11 L5/L6(e)) | — | `dong` | `null` |

---

## Chi tiết từng finding còn mở

### S02 · P2 · `dong-bo-tep-trang-thai-va-thu-tu-tat`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:99-106` (§2.5 `start` bước 1–6 và `stop`), `r3.md:141-149` (§4 `ngoai_pham_vi`), `r3.md:186` (T16); điểm tiếp giáp với `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:70-73, 85-94`.
- **Cơ chế hỏng cụ thể:**
  1. **Ghi sớm `tunnelId` mới (và `transportMode`/`port`) trước bước 4–5 làm hỏng đường thử lại khi đổi `tunnelId` (mất điều khiển từ xa trong im lặng, `status` báo xanh giả):**
     - `r3.md:100` đặt bước 2 (`Chế độ devtunnel: chuẩn bị tunnel và token như hiện nay`) trước bước 3–5, kế thừa đường ghi của `#1871 r2`, nơi `prepare_state` ghi `tunnelId` mới (xoá `url`, `connectToken`) xuống đĩa rồi mới ghi token theo điều kiện `tunnelId trên đĩa là tunnel đã xin token` (`dkmt-hostd-ghi-trang-thai-r2.md:71, 85`).
     - Xét máy đang chạy trên `TID_A` (`mcpPid = 100` `CuaMinh`, `tunnelPid = 200` `CuaMinh` chạy `devtunnel host TID_A`). Khi chạy `dkmt-hostd start --tunnel-id TID_B`:
       - *Nhánh A (lỗi mạng bình thường ở bước 2):* `prepare_state` ghi `tunnelId = TID_B` (xoá `url` và `connectToken` của `TID_A`), sau đó `devtunnel token TID_B` hoặc `port show/create` lỗi ⇒ `start` thoát lỗi trước bước 3–5. Khi chạy lại `start --tunnel-id TID_B`, trên đĩa `tunnelId` **đã là `TID_B`** nên không còn là `tunnelId vừa đổi` ⇒ bước 3 thấy `/health` khoẻ + `mcpPid = 100` là `CuaMinh` có mã hợp lệ ⇒ **dùng lại cầu nối `100` (vốn giữ `TID_A` trong hai luồng `supervise_tunnel`/`rotate_token`, `supervisor.rs:1158-1161`)**, bỏ qua bước 4–5, giữ `tunnelPid = 200` (`devtunnel host TID_A`). `start` và `status` báo `TunnelReady: true, McpReady: true`, trong khi `TID_B` không hề được host!
       - *Nhánh B (bước 4 tắt xong cầu nối `100`, bước 5 gặp lỗi quá hạn 10 giây, bị ngắt, hoặc `KhongRo` tạm thời rồi trở lại `CuaMinh`):* trên đĩa đã có `tunnelId = TID_B`, `mcpPid = 0`, `tunnelPid = 200` (`devtunnel host TID_A`). Lần chạy lại `start --tunnel-id TID_B` thấy `tunnelId` không đổi ⇒ **bỏ qua bước 5** ⇒ bước 6 sinh cầu nối mới cho `TID_B` ⇒ `supervise_tunnel` của `TID_B` phân loại `tunnelPid = 200` ra `CuaMinh` và **nhận lại `devtunnel host TID_A` làm tunnel của `TID_B`**!
  2. **Diễn đạt bước 5 `Chuyển sang direct` (`r3.md:103`) mâu thuẫn nội tại với T10(e) (`r3.md:180`) và sai khi thử lại:**
     - Bước 5 ghi `Chuyển sang direct, hoặc tunnelId vừa đổi` và `Bước này chạy cả khi cầu nối được dùng lại`. Nhưng cầu nối chỉ được dùng lại ở `direct` khi `/health` đã báo `transport: "direct"` (`supervisor.rs:857`), tức máy **đang ở chế độ `direct`**, không phải đang chuyển từ `devtunnel` sang `direct` (khớp T10(e)). Nếu thi công đúng chữ `Chuyển sang direct` (`!prev_direct && direct`), T10(e) đỏ và lần thử lại sau một lượt chuyển sang `direct` đã ghi `transportMode = "direct"` nhưng lỗi ở bước 4/5 sẽ bỏ sót `devtunnel` đang mở cổng (trong khi `http_server.rs:64` vẫn chấp nhận mọi header `Host: *.devtunnels.ms` kể cả ở chế độ `direct`).
  3. **Cửa sổ tunnel vừa mở nhưng chưa kịp ghi PID không bị khép và không được khai:**
     - `r3.md:103` chỉ xử lý trường hợp cầu nối *"vừa mở **và ghi** một tunnel mới"* trước khi bị tắt. Thực tế, `supervise_tunnel` sinh tiến trình `devtunnel host <tid>` (không nằm trong Job Object của `bridge.rs:215-261` trên Windows vì cần sống sót qua lần thay cầu nối ở T10(f), và cũng không chết theo cha trên Linux), rồi mới đọc giờ khởi động và gọi `update_host_state` (chờ `FileLock` tối đa 20 giây; nếu lỗi ghi thì `dkmt-hostd-ghi-trang-thai-r2.md:94` thử lại mỗi giây chừng nào con còn sống).
     - Nếu `start` bước 4 hoặc `stop` gửi `TerminateProcess`/`SIGKILL` vào `mcpPid` đúng trong cửa sổ từ sau `Command::spawn()` tới trước khi `update_host_state` ghi xong `tunnelPid`, tiến trình nền chết tức khắc, `devtunnel` mới sống vô chủ không có PID trên đĩa; bước 5 / `stop` đọc lại đĩa chỉ thấy `KhongCon`, trả mã 0 trong khi `devtunnel` vẫn công khai cổng (ở `stop` và `direct`), hoặc bước 6 sinh cầu nối mới mở **tunnel thứ hai** (trái mục tiêu 3, `r3.md:155`). Khác với khe Linux `kill(2)` (`r3.md:92`), Desktop Commander con (`r3.md:145`) và va chạm đường dẫn cũ (`r3.md:86`), cửa sổ này hoàn toàn vắng mặt trong §2.5, §4 và danh mục tài liệu T16 (`r3.md:186`, trái mục tiêu 5 `r3.md:157`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:99-106, 141-149, 155, 157, 180, 186`; `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:70-73, 85-94`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:843-873, 1075-1135, 1158-1161`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:60-68`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:212-261`.
- **Đề xuất vá cho cả lớp (ở một chỗ):**
  - *Vá ở đâu:* `r3.md:100-106` (§2.5 `start` bước 2–6 và `stop`), `r3.md:141-149` (§4) và `r3.md:180, 186` (T10, T16).
  - *Vá thế nào:*
    1. Chốt rõ **thời điểm ghi `prepare_state` và token trong `start`**: khi `tunnelId` đổi (từ giá trị khác rỗng sang giá trị khác) hoặc đổi chế độ/cổng, bước 2 chỉ chuẩn bị cổng và xin token trong bộ nhớ, **chưa ghi đè `tunnelId`/`transportMode`/`port` lên đĩa** (chỉ giữ ngoại lệ của `#1871 r2` §2.4 dòng 2 khi `tunnelId` trên đĩa vốn rỗng và vừa chạy `devtunnel create` để khỏi rò tunnel mới tạo); chỉ ghi cấu hình mới và token xuống đĩa **sau khi** bước 4–5 đã xong (nếu thay cầu nối thì sau khi bước 6 kiểm cổng trống, ngay trước khi sinh `supervise`; nếu dùng lại cầu nối thì ngay sau bước 5). Nhờ đó mọi lỗi ở bước 2, 4, 5 hoặc 6 không làm mất dấu `tunnelId` cũ trên đĩa, và lần chạy lại luôn thực thi lại bước 4–5 trọn vẹn (vẫn bảo toàn luật §2.3 của `#1871 r2` vì `tunnelId` mới được ghi cùng/ngay trước khi lưu token).
    2. Đổi đầu câu bước 5 (`r3.md:103`) từ `Chuyển sang direct, hoặc tunnelId vừa đổi` thành **`Ở chế độ direct, hoặc tunnelId vừa đổi`** (khớp T10(e) và mọi lần thử lại).
    3. Với cửa sổ `supervise_tunnel` vừa `spawn` `devtunnel` nhưng chưa kịp ghi `tunnelPid` trước khi cầu nối bị `TerminateProcess`/`SIGKILL`: ghi rõ ở §2.5/§4 là rủi ro tồn dư chấp nhận (tương tự khe Linux `kill(2)` ở §2.4 và Desktop Commander con ở §4), nêu rõ tương tác với vòng thử lại ghi của `#1871 r2`, và đưa vào danh mục bắt buộc của `references/devtunnel.md` ở T16 (cách kiểm và dọn `devtunnel` mồ côi nếu `stop`/`start` ngắt cầu nối giữa lúc mở tunnel). *(Lưu ý thêm cho `start` bước 5 gặp `KhongRo` sau bước 4: giữ nguyên quyết định dừng lỗi, giữ `tunnelPid`, không sinh cầu nối — đúng chỉ đạo chủ kho và an toàn vì `http_server.rs:64` vẫn nhận `*.devtunnels.ms` — và ghi rõ cầu nối cũ đã tắt nên cần xử lý `tunnelPid` rồi chạy lại `start`.)*
  - *Ca test kèm đột biến khoá cả lớp:* Thêm vào T10 nhánh `(g)`: `start` ở chế độ `devtunnel` truyền `--tunnel-id TID_B` khi đĩa đang có `TID_A` cùng cầu nối và tunnel `CuaMinh`: (i) hàm chuẩn bị tunnel (hoặc hàm tắt tunnel ở bước 5) trả lỗi ⇒ trên đĩa `tunnelId` **vẫn là `TID_A`**, lần gọi lại `start --tunnel-id TID_B` vẫn không dùng lại cầu nối cũ và vẫn tắt tunnel `TID_A` trước khi sinh cầu nối mới cho `TID_B`; (ii) khi thành công, nhật ký tắt ghi cầu nối trước tunnel, `tunnelPid` cũ về 0, rồi đĩa mới có `TID_B`. Đột biến ghi `tunnelId = TID_B` lên đĩa ở bước 2 trước bước 4–5, hoặc chỉ chạy bước 5 khi `!prev_direct && direct`, làm T10 đỏ tất định.

---

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:172, 175, 180, 182, 185-186` (§6: T2/T5, T10, T12, T15, T16 đối chiếu với §2.2 dòng 7 & gạch 3 `r3.md:65, 69, 71`, §2.3 dòng 2 `r3.md:79`, §2.5 bước 5 & `refresh-token` `r3.md:103, 119`).
- **Cơ chế hỏng cụ thể (nhiều quy tắc bắt buộc của §2 có đột biến đi lọt toàn bộ T1–T17, trái `soan-spec` L3):**
  1. **Nhánh mới `tunnelId vừa đổi` và nhánh `KhongCon thì chỉ xoá` ở bước 5 (`r3.md:103`) có 0 độ phủ trong T10 (`r3.md:180`):** Toàn bộ T10(a)–(f) chỉ thử `direct` và `devtunnel` với `tunnelId` **không đổi** (`T10(f)`). Đột biến viết bước 5 thành `if direct { ... }` (bỏ hoàn toàn vế `|| tunnel_id_changed`), hoặc quên xoá `tunnelPid` khi bước 5 gặp `KhongCon`, vẫn qua sạch T1–T17.
  2. **Hai quy tắc phân loại tường minh của §2.2 và §2.3 có 0 độ phủ trong T1–T17:**
     - *§2.2 dòng 7 (`r3.md:65, 69`):* *"Dòng 7 không xét tên: PID cùng giờ khởi động đã xác định đúng một tiến trình, kể cả khi tệp `.exe` đã bị đổi tên"* (được chống đỡ bởi phép đo nền riêng trên DESKTOP ở `r3.md:40`). T2 chỉ thử tiến trình đúng tên; T5 chỉ thử `dkmt-hostd.exe.old` trên **tệp cũ chưa có mã** (§2.3). Đột biến thêm phép so tên vào dòng 7 của §2.2 (làm tệp đang chạy bị đổi sang `.exe.old` dù có mã hợp lệ vẫn bị loại sang `KhongCon`) vẫn qua sạch T1–T17.
     - *§2.3 dòng 2 (`r3.md:79`):* *"2. Tên chắc chắn khác ⇒ `KhongCon`"* (tệp cũ chưa có mã, mở được tiến trình bình thường và tên là chương trình khác). T1 có mã nên đi dòng 8 §2.2; T3–T6 đều dùng `node`/`dkmt-hostd`/`devtunnel`; T12 chỉ thử nhánh Windows **từ chối quyền** (§2.2 dòng 5). Đột biến xoá dòng 2 của §2.3 (làm mọi PID tái dùng trên tệp cũ rơi vào `KhongRo` và kẹt máy) vẫn qua sạch T1–T17.
  3. **§2.2 gạch 3 (`r3.md:71`: *"Lỗi đọc không được đổi thành chuỗi rỗng"*) chưa bị khoá trên tệp cũ ở T12 (`r3.md:182`):** Lỗi nền `supervisor.rs:468` đặt `len = 0` khi `QueryFullProcessImageNameW` lỗi. Trên tệp cũ chưa có mã, nếu lỗi đọc đường dẫn bị biến thành chuỗi rỗng `""`, §2.3 dòng 2 coi `""` là tên khác ⇒ trả nhầm `KhongCon` thay vì `KhongRo`. T12 hiện chỉ giả lập `hàm đọc giờ báo lỗi`, không giả lập `hàm đọc đường dẫn báo lỗi` trên tệp cũ; đột biến đổi lỗi đọc đường dẫn thành chuỗi rỗng vẫn qua sạch T1–T17.
  4. **T15 (`r3.md:185`) không khoá yêu cầu phát cảnh báo §2.6 của `refresh-token` khi `KhongRo` (`r3.md:119`):** T15 gộp cả hai trường hợp `` `devtunnel`, khoẻ, `CuaMinh` hoặc `KhongRo` ⇒ chỉ xử lý token `` thành cùng một đầu ra; đột biến bỏ cảnh báo §2.6 ở `refresh-token` khi tunnel `KhongRo` vẫn để T15 xanh.
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:40, 65, 69, 71, 79, 103, 119, 172, 175, 180, 182, 185-186`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:468`; `.claude/skills/soan-spec/SKILL.md:34-36` (L3).
- **Đề xuất vá cho cả lớp (ở một chỗ):**
  - *Vá ở đâu:* `r3.md:172, 175, 180, 182, 185-186` (§6 bảng T2, T5, T10, T12, T15, T16).
  - *Vá thế nào:* Bổ sung đúng một nhịp trong bảng §6 để khép trọn mọi quy tắc §2 chưa có đột biến bắt:
    1. **T10:** bổ sung nhánh `(g)` như ở `S02` (đổi `tunnelId` + lỗi giữa chừng + nhánh `KhongCon` ở bước 5 xoá `tunnelPid`/`tunnelStartId`), kèm đột biến `bỏ vế tunnelId đổi ở bước 5`, `ghi tunnelId mới trước bước 4–5`, `bỏ xoá PID khi bước 5 thấy KhongCon`.
    2. **T2 (hoặc T5):** thêm nhánh tiến trình có tên `dkmt-hostd.exe.old` (hoặc tên khác) nhưng **có mã khởi động khớp** ⇒ vẫn `CuaMinh` (đột biến `xét tên ở dòng 7 của §2.2` làm ca đỏ); thêm vào **T5** nhánh tệp cũ chưa có mã, mở được tiến trình mang tên chương trình khác (vd. `other-app`) ⇒ `KhongCon` (đột biến `bỏ dòng 2 của §2.3` làm ca đỏ).
    3. **T12:** thêm nhánh tệp cũ chưa có mã, mở được và đọc được giờ, nhưng **hàm đọc đường dẫn báo lỗi** ⇒ `KhongRo` (đột biến `đổi lỗi đọc đường dẫn thành chuỗi rỗng` làm ca đỏ).
    4. **T15:** tách bảng hàm thuần của `refresh-token` thành `(devtunnel, khoẻ, CuaMinh) ⇒ chỉ xử lý token` và `(devtunnel, khoẻ, KhongRo) ⇒ chỉ xử lý token kèm cảnh báo §2.6`, kèm đột biến `bỏ cảnh báo KhongRo ở refresh-token`.
    5. **T16:** bổ sung mục cửa sổ tunnel vừa mở chưa kịp ghi PID (nối với `S02`) vào danh sách câu bắt buộc của `references/devtunnel.md`.
  - *Ca test kèm đột biến khoá cả lớp:* Chính 5 bổ sung trên — khi áp xong, mọi quy tắc đánh số và gạch đầu dòng của §2.1–§2.6 đều có ít nhất một đột biến làm đúng ca đích đỏ tất định.

---

## Đánh giá riêng các điểm cần soi và §7 `nang_tran`

1. **Sáu bước `start` và thứ tự `stop`:**
   - **Tắt nhầm:** Không có đường nào làm đúng `r3` mà tắt nhầm tiến trình lạ (chỉ tắt khi `CuaMinh`, Windows kiểm lại trên cùng handle `PROCESS_TERMINATE`, Linux kiểm lại ngay trước syscall `kill(2)`).
   - **Bước 5 gặp `KhongRo` sau khi cầu nối đã tắt (`r3.md:102-103`, T10(d)):** Đúng là máy sẽ tạm mất cầu nối (vì bước 4 buộc phải tắt cầu nối trước để `supervise_tunnel` không hồi sinh tunnel, còn bước 5 buộc không được tắt `KhongRo` và không được mở cầu nối mới vì `http_server.rs:64` vẫn nhận `Host: *.devtunnels.ms` kể cả ở `direct`, còn ở `devtunnel` cầu nối mới cũng không mở được tunnel thứ hai). Đây là hệ quả tất yếu của nguyên tắc chủ kho đã chọn — **nhưng** nó sẽ biến thành **hỏng đường phục hồi khi thử lại** nếu bước 2 đã ghi đè `tunnelId` mới xuống đĩa trước bước 4–5 (đã gom vào `S02`).
   - **Tunnel vừa mở chưa kịp ghi PID:** Cửa sổ giữa `Command::spawn()` trong `supervise_tunnel` và lúc `update_host_state` ghi `tunnelPid` xuống đĩa (kéo dài thêm bởi vòng thử lại mỗi giây ở `dkmt-hostd-ghi-trang-thai-r2.md:94`) vẫn để lại `devtunnel` sống vô chủ nếu `start` bước 4 hoặc `stop` cắt cầu nối bằng `TerminateProcess`/`SIGKILL`, có thể dẫn tới cổng còn lộ hoặc sinh tunnel thứ hai ở bước 6 (đã gom vào `S02`).
   - **Chế độ `direct` với cầu nối dùng lại:** `r3.md:103` viết `Chuyển sang direct` cần đổi thành `Ở chế độ direct` để khớp T10(e) và đường thử lại (đã gom vào `S02`).
2. **`refresh-token` ở hai chế độ (`r3.md:116-119`, `supervisor.rs:944-990`):**
   - Hợp đồng hành vi ở §2.5 đã đúng trọn cả hai chế độ (`direct`: không xét tunnel, không xoay token, khoẻ thì không làm gì, không khoẻ thì gọi `start`; `devtunnel`: khoẻ + `CuaMinh` ⇒ xoay token; khoẻ + `KhongRo` ⇒ xoay token + cảnh báo §2.6 ra stderr; `KhongCon` hoặc không khoẻ ⇒ gọi `start`). Chỉ còn lỗ kiểm thử ở T15 chưa phân biệt đầu ra có/không có cảnh báo §2.6 (`S11`).
3. **Mục 6 (T1–T17):**
   - Các ca hiện có đều thiết kế khả thi, cô lập ngoại tuyến (kế thừa cấu trúc hàm truyền vào của `#1871 r2`, kỹ thuật tự sao tệp test + `#[ignore]` không đổi biến môi trường), phạm vi nền ở `r3.md:189` nhất quán với T17, và T16 đáp ứng đủ L6. Chỉ còn 4 lỗ độ phủ đột biến cho các quy tắc của §2 (`S11`).
4. **Đánh giá §7 `nang_tran` (`r3.md:195-204` — đang chờ chủ kho duyệt, không xếp là lỗi):**
   - **Lý do thuyết phục:** Đã tách phần đồng bộ ghi tệp trạng thái (`~415` dòng) sang `#1871`; phần còn lại có mã sản phẩm + tài liệu ước lượng `360` dòng (`85 + 45 + 60 + 35 + 105 + 30`), phần vượt trần `450` dòng của `ADR-0053` đến từ `~300` dòng test T1–T15; tách tiếp logic nhận diện giữa `start`/`stop`/luồng tunnel sẽ để hai cơ chế nhận diện lệch nhau trên cùng một tệp trạng thái.
   - **Mức `750` dòng hợp lý:** Dư `90` dòng so với ước lượng `660` (tốt hơn mức `650` sát nút ở `r2`), đủ biên cho các nhánh test bổ sung từ `S02` và `S11`. Đủ 4 trường `ADR-0053:33-37` và đã gắn mã `(E2)` đúng L7.

---

## Đã kiểm và sạch

- **Ba lớp đã đóng ở lượt 2 không bị `r3` mở lại:**
  - `chuyen-tiep-va-chuan-hoa-duong-dan`: `r3.md:70` bổ sung `sau khi bỏ đuôi .exe` (khắc phục điểm lưu ý ở lượt 2 cho `node.exe` trên Windows); `r3.md:101` nối chặt điều kiện dùng lại với `#1871` + `CuaMinh` có mã hợp lệ; T9 (`r3.md:179`) và nghiệm thu DESKTOP (`r3.md:193`) nhất quán.
  - `vong-doi-tat-tien-trinh-va-tien-trinh-con`: `r3.md:91` bổ sung `Mở handle mà hệ thống báo tiến trình không còn cũng là xong` (khắc phục điểm lưu ý ở lượt 2 cho `OpenProcess` trả `ERROR_INVALID_PARAMETER`); T16 (`r3.md:186`) khoá đủ cả Windows (`taskkill`/`TerminateProcess`/`WaitForSingleObject`) lẫn Linux (`Command::new("kill")`/`fn kill(`).
  - `tuan-thu-luat-dac-ta-va-quan-tri`: ba dòng khai đầu tệp (`r3.md:1-3`) khớp nguyên văn `.claude/skills/soan-spec/SKILL.md:107, 116, 122`; `review_class: sensitive` khớp `ops/lease_publish.py:55-64, 381-401`; `windows: required` khớp `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53`; phép cộng ước lượng ở §3 (`r3.md:137`) khớp chính xác `85 + 45 + 60 + 35 + 105 + 300 + 30 = 660`; mọi mục §5 chiếu rõ về `(tệp 1)`/`(tệp 2)` (L2); §7 có đủ 4 trường + `(E2)`; §8–§9 phân rõ `E2`, `E4`, `không chạm E5` (L7); §10 giữ đúng `khong_ap_dung` (L4); §11 cập nhật mốc `03:19Z 24-12-2026` cho đủ 6 vị trí cổng §20 (L5, L6(e)).
- **Số đo nền tĩnh trên `supervisor.rs` cho T16 (`r3.md:186`):** Đọc trọn `supervisor.rs:1-1229`: `taskkill` = 1 dòng (`supervisor.rs:503`), `TerminateProcess(` = 0, `WaitForSingleObject(` = 0, `Command::new("kill")` = 1 dòng (`supervisor.rs:506`), `fn kill(` = 0.
- **Không đổi `Cargo.toml`/`Cargo.lock` (`r3.md:135`):** Đọc `Cargo.toml:1-22`, `main.rs:1-238`, `osutil.rs:1-257`, `basics.rs:1-764`: đủ FFI `kernel32.dll` và `libc` sẵn trong `std`.
- **§0 `r3.md:20`:** Khớp số liệu `dac_ta-2.json` (`11/14` đã vá thật, 3 finding còn lại `S02`, `S04`, `S11`).
- **Tương thích đầu ra `status` (`r3.md:114`) và `refresh-token` (`r3.md:116-119`) với mã nền (`supervisor.rs:622-644, 944-990`):** Không đổi tên hay kiểu trường JSON.

---

## Không đo được

Phiên này chỉ đọc tệp trong clone được giao (không chạy lệnh terminal, không truy cập git CLI, mạng hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md`:** Dùng đúng chuỗi `ee8c6dde2a84de1eda97f7adf079de93ea632b48086552e30d077a21228329bb` như được giao, không tự tính.
2. **Xác minh Git (OID, quan hệ tổ tiên và 3 phép đo OID land):** Không tự kiểm `HEAD == d4b7700d0e66aa9fd31a9f246084926e403d73a6`, quan hệ với `bbe8290`, hay 3 phép đo `git cat-file` / `git rev-list --first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Đếm toàn văn `cargo|dkmt` trên 6 tệp cổng của §11 (`r3.md:224`):** Không có công cụ grep/shell nên không tự đếm lại trên `ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml` và `.github/workflows/ops-publish-lease.yml` ở commit này.
4. **Các phép đo máy thật và thực thi trong `r3.md:34-43, 164, 191, 222-223`:** Trạng thái sống của ASUS và DESKTOP, hành vi Win32 thực tế trên DESKTOP, kỹ thuật tiến trình thử trên Linux/Windows và kết quả 17/17 trên DESKTOP (`SHA-256 756e0da3…`).
5. **Dữ liệu GitHub ngoài kho:** Nội dung Issue `#1867`, `#1871`, `#1844`, trạng thái PR `#1863` và lời chốt của chủ kho trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "ee8c6dde2a84de1eda97f7adf079de93ea632b48086552e30d077a21228329bb",
  "luc": "2026-12-24T03:23:43Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S02",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "muc": "P2"
    },
    {
      "id": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "finding_ids": [
        "S02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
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
      "nhan": "VÁ HỜ",
      "bang_chung": "r3.md:102-106 đã thêm đọc lại tunnel từ đĩa sau khi cầu nối thoát và chỉ rõ bước xoá PID từng vai, nhưng còn 3 hở cùng cơ chế: (1) bước 2 ghi sớm tunnelId mới theo dkmt-hostd-ghi-trang-thai-r2.md:71, 85 trước bước 4-5 nên lỗi ở bước 2/4/5 khiến lần start sau thấy tunnelId không đổi và dùng lại cầu nối cũ hoặc nhận lại tunnel của tunnelId cũ (r3.md:100-103, supervisor.rs:1158-1161); (2) r3.md:103 viết 'Chuyển sang direct' mâu thuẫn T10(e) (r3.md:180) và bỏ sót tunnel khi thử lại sau lần lỗi đã ghi direct (http_server.rs:64 vẫn nhận *.devtunnels.ms); (3) cửa sổ supervise_tunnel vừa spawn devtunnel chưa kịp ghi PID trước TerminateProcess/SIGKILL (kéo dài bởi vòng thử lại ghi ở dkmt-hostd-ghi-trang-thai-r2.md:94) chưa bị khép và chưa khai ở §2.5/§4/T16."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r3.md:116-119 tách chế độ trước trong refresh-token: direct bỏ qua tunnel, không xử lý token, chỉ gọi start khi cầu nối không khoẻ (khớp supervisor.rs:948-962); devtunnel giữ xoay token khi cầu nối khoẻ và tunnel CuaMinh hoặc KhongRo (kèm cảnh báo §2.6 khi KhongRo); T15 (r3.md:185) đã phủ nhánh direct và đột biến bỏ tham số chế độ."
    },
    {
      "finding_id_truoc": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "VÁ HỜ",
      "bang_chung": "r3.md:173, 179-180, 182, 186 đã vá đủ 6 khe nêu ở lượt 2, nhưng 4 quy tắc bắt buộc ở §2 vẫn không có đột biến làm ca đỏ: (1) nhánh mới tunnelId vừa đổi và nhánh KhongCon thì chỉ xoá ở bước 5 (r3.md:103) vắng ở T10 (r3.md:180); (2) §2.2 dòng 7 không xét tên khi mã khớp (r3.md:65, 69) và §2.3 dòng 2 tệp cũ tên khác => KhongCon (r3.md:79) không có ca nào kiểm; (3) §2.2 gạch 3 lỗi đọc đường dẫn không đổi thành chuỗi rỗng (r3.md:71, supervisor.rs:468) không được kiểm trên tệp cũ ở T12 (r3.md:182); (4) T15 (r3.md:185) gộp CuaMinh và KhongRo ở refresh-token, bỏ sót kiểm phát cảnh báo §2.6 (r3.md:119)."
    }
  ]
}
```

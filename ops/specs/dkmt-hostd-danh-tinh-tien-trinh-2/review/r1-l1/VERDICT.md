VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md` (`packet_id`: `dkmt-hostd-danh-tinh-tien-trinh-2`, Issue `#1875`, lượt 1).
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `e69ea7d7cec68dda8560ffaca9c8682cae9fd4cb7ffee7c03d43051d2f9e7a64`.
- **Commit kho (như được giao — không tự chạy `git rev-parse`):** `5a97aa6642a4a335711571ab3410029517c5798b` (mã nền master `d6177c9`).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc tệp trong thư mục làm việc, không chạy lệnh terminal, không ghi/sửa tệp, không mở tệp ngoài thư mục này).
- **Tổng hợp:** 2/3 lớp kế thừa (`dong-bo-tep-trang-thai-va-thu-tu-tat`, `mac-ket-khong-ro-va-tu-dong-hoi-phuc`) và cả 3 lớp đã đóng trước đó đều **sạch**; 0 lớp mới. Còn **1** lớp mở ở mức `P2`: `S11` (`P2`, `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`). Tổng: `0` P0, `0` P1, `1` P2, `0` P3.
- **Lưu ý trung lập theo `ADR-0069` Q3–Q4 và §10:** Lớp `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` kế thừa 2 lần từ `#1867` (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:290-302`), nên lần xuất hiện này là lần thứ 3 tính cộng dồn — cần mục sổ `xet_lai_cach_lam` mới trước khi đi tiếp (lần thứ 3 trong packet này mới là dừng cứng). Việc ghi sổ thuộc phiên điều phối.

---

## ĐỐI CHIẾU PACKET CŨ

### 1. Đối chiếu từng ý của `S11` (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r4-l4/VERDICT.md:54-62`)

| Ý của `S11` ở `r4-l4` | Trạng thái | Bằng chứng tự đọc |
|---|---|---|
| **(1) Quy tắc Linux cắt đuôi ` (deleted)` mất ca và đột biến** | **Đóng thật** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:94, 228, 237-238` đã khoá bằng cả tiến trình thật trên Linux ở T1 (`xoá tệp chương trình đang chạy ⇒ KhongRo; đặt tệp mới vào đúng chỗ ấy ⇒ CuaMinh`, đột biến `bỏ cắt đuôi  (deleted)`) lẫn thư mục `/proc` dựng sẵn ở T2 (`đường dẫn có đuôi  (deleted) ⇒ đã cắt`, đột biến `bỏ cắt đuôi`). *(Chỉ có lỗi gõ nhỏ ở bảng §0 `2-r1.md:20` ghi `T1, T2, T3: đuôi  (deleted)` trong khi `T3` không kiểm đuôi này; §6.2 dòng 228 ghi đúng `T1, T2`.)* |
| **(2) T10 mất vế dương Linux (`fn kill(`), để lọt `/bin/kill` và `sh -c`, thiếu `-i` và mốc L5** | **Đóng thật** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:246, 253-266` khôi phục đủ cả vế dương Linux (`fn kill\(pid: i32` = 1, `unsafe \{ kill\(pid` = 1), khoá danh sách đóng 6 dòng cho `Command::new\(` (tự đếm trên `supervisor.rs:1-1202` khớp nền 9 dòng ở `supervisor.rs:124, 138, 503, 506, 521, 612, 772, 922, 1084`), thêm `-i` (`rg -ni`), ghi đủ mốc `05:38Z 24-12-2026` + commit `d6177c9` (L5) và đủ năm vế L6(a)–(e). |
| **(3a) Tắt cầu nối lỗi ở `start`** | **Đóng thật** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:116, 214, 242` (T6): thêm nhánh `Cầu nối CuaMinh không khoẻ mà tắt lỗi ⇒ lệnh lỗi có số PID, 0 lần thử cổng, 0 lần sinh, cả ba trường còn nguyên` kèm đột biến `bỏ qua lỗi tắt cầu nối`. |
| **(3b) Tắt tunnel lỗi ở `stop`** | **Đóng thật** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:126, 214, 241` (T5): thêm nhánh `Tắt tunnel lỗi khi tunnel là CuaMinh ⇒ lỗi có số PID, cả ba trường của cầu nối đã xoá, cả ba trường của tunnel còn nguyên` kèm đột biến `bỏ qua lỗi tắt, từng vai`. |
| **(3c) Xoá đủ 3 trường (`*Pid`, `*StartId`, `*StartFileTimeUtc`) khi `start` thay cầu nối** | **Đóng hờ** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:216-217, 242` đặt phép kiểm `cả ba trường của cầu nối cũ về trống hoặc 0` vào duy nhất nhánh `Tệp cũ CuaMinh` của T6. Theo định nghĩa tại `2-r1.md:12` (`tệp cũ = tệp trạng thái chưa có mã khởi động`), `mcpStartId` vốn đã rỗng trước khi `start` chạy; nhánh `Mã lệch` (có `mcpStartId` khác rỗng) không khẳng định xoá 3 trường; không có nhánh nào trong T6 để `start` tắt thành công một cầu nối `Mã khớp` không khoẻ rồi xoá 3 trường (lệch luôn cả §6.2 dòng 216 `Mã khớp thì tắt được` × `start, cầu nối: T6`). Đột biến *"ở `start` bước 4, xoá `mcpPid` và `mcpStartFileTimeUtc` nhưng quên xoá `mcpStartId`"* đi lọt toàn bộ T1–T11 và G1–G20 trên cả hai nền. Mang sang `S11` (`P2`). |
| **(4) T3 đòi tạo liên kết trên cả Windows thường không bật Developer Mode** | **Đóng thật** | `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:227, 239` tách rõ phạm vi nền cho thư mục `Quốc hội`: cả hai nền thử `..` và dạng `canonicalize` trả về; Windows thử chữ hoa toàn bộ với `/` (không tạo liên kết nên không cần quyền Admin/Developer Mode); Linux thử liên kết. |

### 2. Rà soát ca và quy tắc của các bản cũ (`r1`–`r4`) bị đánh rơi

- **Các phần bỏ có lý do rõ và đã chốt phạm vi:** mục tiêu 3 của `r3` (`supervise_tunnel`, `status`, `refresh-token` dùng hàm phân loại mới; ghi mã khi nhận lại tunnel cũ) đã chuyển sang packet kế nhiệm ở §4 (`2-r1.md:155-161`); bước 5 của `r3` (`start` tắt tunnel) thay bằng luật từ chối của `#1874` (`2-r1.md:108`); giản lược `boot_id` trước `/proc`, luật riêng `node` lệch giờ Windows và thay chuẩn hoá chuỗi bằng `canonicalize` hai vế đã được duyệt là an toàn từ `r4` (lỗi đọc đường dẫn vẫn về `KhongRo` theo `2-r1.md:87`).
- **Phần bị đánh rơi không có lý do ở §6 (gom vào `S11`):**
  1. `r3.md:176` (T6 cũ) từng kiểm rõ `node: giờ khớp ⇒ CuaMinh` (khoá vế `kể cả node` của §2.3 dòng 1 tại `2-r1.md:86`) và `node.exe` trên Windows (khoá vế `không phải node, node.exe` của §2.2 tại `2-r1.md:79`). Khi gộp sang bảng T3 của `2-r1.md:239`, `tệp cũ có giờ khớp` không chỉ rõ `node`/`node.exe`, toàn bộ T3 không có dòng nào dùng `node.exe` (chỉ viết `node` trong khi mọi tên Windows khác đều viết rõ `.exe`), và dòng `Bảng phân loại 20 dòng` chỉ liệt kê đúng 19 dòng (thiếu 1 dòng — trái `soan-spec` L1).
  2. Quy tắc luật từ chối dùng kết luận mới cho **cả hai vai** (`2-r1.md:108, 218`) chỉ kiểm `KhongRo` trong lúc xin token cho vai **tunnel** ở T8 (`2-r1.md:244`), không có nhánh đối xứng cho vai **cầu nối** thành `KhongRo` trong lúc xin token.

---

## Bảng lớp

*(Bảng Markdown dưới đây gồm trọn 3 lớp kế thừa từ `#1867` và 3 lớp đã đóng trước đó để xác nhận không có hồi quy hay lớp mới. Mảng `bang_lop` trong khối JSON `verdict_lop.v1` cuối câu trả lời tuân đúng `ADR-0069` Q5 ràng buộc chéo #3 cho `luot: 1`: chỉ chứa lớp có finding ở lượt này.)*

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` *(kế thừa: 2)* | Mọi tiêu chí ở §6 phải chạy được ngoại tuyến, cô lập, đúng phạm vi nền không đòi quyền đặc biệt, đỏ tất định, khớp bảng ánh xạ §6.2 và số đếm khai báo (L1), và mọi quy tắc bắt buộc ở §2 đều có đột biến làm đúng ca đích đỏ (L3, L6). | 17 chỗ (§0, §6.1, hai bảng §6.2, T1–T11, §6.4 quét tĩnh, §6.5 DESKTOP, đối chiếu từng quy tắc §2.1–§2.6 và #1874 G1–G20) | `S11` | `mo` | `P2` |
| `dong-bo-tep-trang-thai-va-thu-tu-tat` *(kế thừa: 2)* | Mọi thao tác đọc/cập nhật tệp trạng thái và tắt/thay cầu nối hoặc tunnel phải bảo toàn thứ tự nhân quả: không mất dữ liệu vai kia, không để cầu nối sống hồi sinh tunnel, không lệch danh tính trên đĩa khi lỗi giữa chừng, không mâu thuẫn với #1874, và mọi cửa sổ tồn dư phải được khép hoặc khai rõ. | 10 chỗ (§2, §2.1, §2.5 `start`/`stop`/`refresh-token`, §4, tương tác `#1874` §2.1–§2.8 & G1–G20, `supervisor.rs`, `devtunnel-host.ps1`) | — | `dong` | `null` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` *(kế thừa: 2)* | Không tiến trình hợp lệ nào kẹt vĩnh viễn ở `KhongRo` sau khởi động lại khi PID cũ rơi vào tiến trình hệ thống trên nền chuẩn, `start` không sinh tunnel thứ hai cạnh tunnel `KhongRo`, và máy vẫn thoát được khi gặp `KhongRo` từ xa mà không tắt nhầm tiến trình lạ. | 7 chỗ (§2.2 bảng 8 dòng, §2.3 bảng 5 dòng, §2.5 `start`/`stop`/`refresh-token`, §2.6, §4, §6.5 bước 5 `csrss.exe`, §11) | — | `dong` | `null` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` *(lớp cũ đã đóng, kiểm lại sạch)* | Tệp cũ chuyển tiếp an toàn qua một lần thay cầu nối duy nhất; so đường dẫn bằng `canonicalize` hai nền (Linux cắt ` (deleted)` trước) không nhận nhầm bản ngoài nơi cài và không tắt nhầm. | 6 chỗ (§2.2 dòng 6 & tên loại trừ, §2.3 dòng 1–5 & `canonicalize` & ` (deleted)`, §2.5 dùng lại, §4 `.exe.old`/thứ tự cài, `build-rust.sh`/`build-rust.ps1`, §6.5) | — | `dong` | `null` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` *(lớp cũ đã đóng, kiểm lại sạch)* | Tắt tiến trình chống đua cấp lại PID, nhận đúng đã thoát/zombie, giữ đủ 3 trường khi quá hạn 10 giây / không đủ quyền / phân loại lại ra khác, khai trung thực giới hạn Desktop Commander con. | 5 chỗ (§2.4 Windows/Linux/10s, §4 Desktop Commander con, `bridge.rs:212-261`, `supervisor.rs:444-511`, §6.4 T10) | — | `dong` | `null` |
| `tuan-thu-luat-dac-ta-va-quan-tri` *(lớp cũ đã đóng, kiểm lại sạch)* | Đặc tả tuân thủ đủ L1–L7 của `soan-spec`, các ADR `0053`/`0055`/`0060`/`0067`/`0068`/`0069`, cộng kích thước đúng, đếm kế thừa đúng §10 và gắn mã E đầy đủ. | 9 chỗ (`2-r1.md:1-3`, `2-r1.md:7-10`, §1 L5, §3 phép cộng 432/845/870, §5 L2, §7 `nang_tran`, §8–§9 L7, §10 L4 & `dac_ta-{1..4}.json`, §11 L6(e)) | — | `dong` | `null` |

---

## Chi tiết từng finding

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:20, 216-218, 239, 242, 244` (§0, §6.2 bảng 1 hàng 4–6, §6.3 T3, T6, T8), đối chiếu với `2-r1.md:12, 59, 61, 79, 86, 108, 118, 249` (§2.1, §2.2, §2.3, §2.5 và quy tắc chạy đột biến).
- **Cơ chế hỏng cụ thể (các khe đột biến đi lọt toàn bộ bộ ca và lệch ánh xạ §6.2 / số đếm L1, trái `soan-spec` L1, L3 và `2-r1.md:249`):**
  1. **T6 (`2-r1.md:242`) không thể bắt đột biến quên xoá `mcpStartId` ở `start` bước 4 (`2-r1.md:59, 61, 118`), và lệch hai ô của §6.2 (`2-r1.md:216-217`):**
     - Nhánh duy nhất của T6 khẳng định `cả ba trường của cầu nối cũ về trống hoặc 0` là `Tệp cũ CuaMinh`. Nhưng định nghĩa tại `2-r1.md:12` nêu rõ `tệp cũ = tệp trạng thái chưa có mã khởi động`, tức `mcpStartId` đã rỗng sẵn trước khi `start` chạy.
     - Các nhánh còn lại của T6 không lấp được khe này: `Mã khớp` có `/health` khoẻ nên dùng lại (không tắt, không vào bước 4); `Mã lệch` có `mcpStartId` khác rỗng nhưng chỉ khẳng định `không tắt gì, sinh một` (không kiểm xoá 3 trường); `Cầu nối CuaMinh không khoẻ mà tắt lỗi` dừng ở bước 2 (không vào bước 4). Các ca kế thừa của `#1874` (`G8`, `G11`) giữ nguyên phép so cũ (`2-r1.md:249`) nên không kiểm `mcpStartId`.
     - Hệ quả: đột biến *"ở `start` bước 4 (`2-r1.md:118`), đặt `mcpPid = 0` và `mcpStartFileTimeUtc = 0` nhưng bỏ sót xoá `mcpStartId`"* qua sạch 100% T1–T11 và G1–G20 trên cả Linux lẫn Windows (trái `soan-spec` L3). Ngay cả khi `start` và `stop` gọi chung hàm xoá ba trường (`2-r1.md:209`), đột biến bỏ xoá `mcpStartId` trong hàm chung vẫn để **ca đích `T6` xanh**, trái `2-r1.md:249` (*"chỉ tính là bị bắt khi đúng ca đích đỏ ở đúng phép so của nó"*). Đồng thời, ô §6.2 dòng 216 (`Mã khớp thì tắt được` × `start, cầu nối: T6`) không có nhánh nào trong T6 thật sự tắt thành công một cầu nối `Mã khớp`.
  2. **T3 (`2-r1.md:239`) có hai khe đột biến cho quy tắc `node`/`node.exe` ở §2.2–§2.3 (`2-r1.md:79, 86`) và đếm sai số dòng (L1):**
     - §2.2 dòng 79 quy định vai cầu nối loại trừ tên *"không phải `node`, `node.exe`"*, nhưng toàn bộ T3 chỉ ghi `node` (`node với giờ 0 và giờ âm`), không có dòng nào dùng `node.exe` dù mọi tệp Windows khác trong cùng ô đều viết rõ `.exe` (`svchost.exe`, `DKMT-hostd.exe`, `devtunnel.exe`, `dkmt-hostd.exe.old`); không ca tiến trình thật nào sinh `node.exe`. Đột biến bỏ `"node.exe"` khỏi `Tên chắc chắn khác` đi lọt T1–T11 trên cả hai nền, nhưng trên Windows thật sẽ phân loại nhầm cầu nối `node.exe` cũ (giờ 0/lệch hoặc từ chối quyền) thành `KhongCon` thay vì `KhongRo` (làm `stop` xoá `mcpPid = 0` và trả thành công trong khi cầu nối `node.exe` vẫn chạy).
     - §2.3 dòng 1 (`2-r1.md:86`) quy định `*StartFileTimeUtc > 0` khớp giờ thật ⇒ `CuaMinh`, **kể cả `node`** (từng có ca riêng T6 ở `r3.md:176`). T3 chỉ ghi `tệp cũ có giờ khớp` mà không nêu thử với `node`/`node.exe`; nếu người thi công dùng `dkmt-hostd`, đột biến loại `node` khỏi dòng 1 của §2.3 sẽ đi lọt toàn bộ bộ ca.
     - Ngoài ra, T3 khai `Bảng phân loại 20 dòng` nhưng chỉ liệt kê đúng **19** dòng (`không còn` [1]; `không rõ, có/không mã` [2–3]; `không mở được`: bảng lỗi / không có PID / `svchost.exe` / `DKMT-hostd.exe` / `devtunnel.exe` [4–8]; `mã khớp không đọc được đường dẫn` [9]; `mã lệch đúng nơi cài và giờ` [10]; `tệp cũ có giờ khớp` [11]; `giờ lệch nơi đã biết` [12]; `node` giờ 0 / giờ âm [13–14]; `dkmt-hostd.exe.old` nơi lạ [15]; `devtunnel` nơi lạ [16]; `không đọc được đường dẫn` [17]; `mã mang PID khác` [18]; `mã sai tiền tố` [19]), vi phạm `soan-spec` L1.
  3. **T8 (`2-r1.md:244`) chưa phủ đối xứng vai cầu nối cho nhánh `KhongRo` trong luật từ chối (`2-r1.md:108, 218`):**
     - §6.2 dòng 218 ánh xạ `Luật từ chối dùng kết luận mới` cho cả `start, cầu nối` lẫn `start, tunnel` về T8, nhưng T8 chỉ thử **tunnel** thành `KhongRo` trong lúc xin token. Nếu `prepare_state` viết hai phép kiểm tách cho hai vai và đặt nhầm `cầu nối == CuaMinh` (chỉ `tunnel != KhongCon`), thì T8, T4 (`KhongRo` bị chặn ở bước 1 trước `prepare_state`) và G6 đều xanh.
  *(Ghi chú trình bày cùng chỗ khi sửa: bảng §0 `2-r1.md:20` sửa `T1, T2, T3: đuôi (deleted)` thành `T1, T2: đuôi (deleted)` cho khớp §6.2 dòng 228; ở T7 `2-r1.md:243`, nếu nhánh `stop` của T7 chạy trên dữ liệu Linux có giờ 0 sẵn thì đặt thêm giờ khác 0 trước khi gọi `stop` để đột biến sót xoá giờ cũng đỏ ngay trên Linux chứ không chỉ chờ Windows.)*
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:12, 20, 59, 61, 79, 86, 108, 118, 209, 216-218, 228, 239, 242-244, 249`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r4-l4/VERDICT.md:60`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:176`; `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:293, 296`; `.claude/skills/soan-spec/SKILL.md:26-36` (L1, L3).
- **Đề xuất vá cho cả lớp (ở một chỗ):**
  - *Vá ở đâu:* §6.3 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md:239, 242, 244`) — kèm chỉnh một chữ ở §0 (`2-r1.md:20`).
  - *Vá thế nào:*
    1. **T6 (`2-r1.md:242`):** Bổ sung một nhánh `Cầu nối CuaMinh có mã khớp và giờ khác 0 nhưng /health không khoẻ ⇒ tắt một, sinh một, cả ba trường của cầu nối cũ về trống hoặc 0` (và khẳng định tương tự ở nhánh `Mã lệch` rằng cả ba trường đều về trống/0 trước khi sinh), đồng thời tách đột biến thành `chỉ xoá PID mà sót mã; chỉ xoá PID mà sót giờ; không xoá gì`. Một sửa này đóng gọn cả hai ô §6.2 dòng 216–217 (`Mã khớp thì tắt được` và `Xoá cả ba trường sau khi tắt` ở `start, cầu nối`).
    2. **T3 (`2-r1.md:239`):** Ghi rõ nhánh `tệp cũ có giờ khớp` thử với `node.exe` (vai cầu nối) và `devtunnel.exe` (vai tunnel), dùng cả `node` lẫn `node.exe` (vd. `node` giờ 0, `node.exe` giờ âm, và/hoặc thêm `node.exe` vào nhóm `không mở được`), khớp lại đúng số dòng liệt kê với con số tiêu đề bảng (`20 dòng` = đúng 20 dòng liệt kê, không thừa không thiếu) và thêm đột biến `bỏ node.exe ở tên loại trừ; loại node khỏi dòng 1 của §2.3`.
    3. **T8 (`2-r1.md:244`):** Thêm nhánh đối xứng `Cầu nối thành KhongRo trong lúc xin token ⇒ từ chối, tunnelId cũ còn, không sinh` kèm đột biến `chỉ từ chối cầu nối khi CuaMinh` (cạnh `chỉ xét cầu nối`).
  - *Ca test kèm đột biến khoá cả lớp:* Ba bổ sung nêu trên cho T3, T6, T8 — khi áp đủ, mọi quy tắc bắt buộc của §2.1–§2.6, mọi ô của §6.2 và số đếm ở T3 đều có đột biến tách biệt làm đúng ca đích đỏ tất định trên cả hai nền.

---

## Đánh giá các điểm cần soi, tương thích `#1874` và §7 `nang_tran`

1. **Bảng §2.2 và §2.3 (`2-r1.md:63-96`):**
   - **Không tắt nhầm:** Ba đường duy nhất ra `CuaMinh` là §2.2 dòng 6 (trùng `startId` đúng tiền tố nền, đúng PID, đúng giờ tạo/`boot_id`+`starttime`), §2.3 dòng 1 (`*StartFileTimeUtc > 0` khớp tuyệt đối `FILETIME` 100 ns trên Windows; Linux giờ thật luôn 0 nên không khớp), và §2.3 dòng 4 (tệp cũ đọc được đường dẫn, không thuộc tên loại trừ, và `canonicalize` khớp đúng một nơi cài đã biết — không bao giờ có `node`). Rủi ro còn lại của dòng 4 trên tệp cũ đã được khai và chấp nhận rõ ở `2-r1.md:96`.
   - **Không coi là `KhongCon` khi tiến trình của mình còn sống rồi để lại hai cầu nối:** Mọi nhánh `KhongCon` (PID 0/chính mình; `ERROR_INVALID_PARAMETER`/`ENOENT`/`ESRCH`; `WAIT_OBJECT_0`/`Z`/`X`; bảng tiến trình Windows không có PID hoặc tên chắc chắn khác; `startId` hợp lệ nhưng lệch; tệp cũ đọc được đường dẫn và tên chắc chắn khác) đều không loại nhầm `dkmt-hostd*`, `node`/`node.exe` hay `devtunnel*` đang sống (trên Linux cắt ` (deleted)` trước khi xét). Ngay cả khi tệp bị sửa tay làm lệch `startId`, bước 3 của `start` (`2-r1.md:117`, thử giữ cổng 5 giây) vẫn chặn không sinh cầu nối thứ hai.
   - **Phủ trọn đầu vào:** Bảng 8 dòng §2.2 + 5 dòng §2.3 phủ hết không gian đầu vào và fail-closed về `KhongRo` ở mọi lỗi không loại trừ được (kể cả khi đường dẫn không có tên tệp).
2. **Mục §2.5, tương tác với `is_ours` cũ, thoát `KhongRo` từ xa và tính trung thực của §4 (`2-r1.md:106-132, 155-174`):**
   - **Không sinh lỗi mới so với hiện nay (`master d6177c9` + `#1874`):** `start`, `stop` và luật từ chối chặt hơn hiện nay; `supervise` và luồng tunnel ghi sẵn `mcpStartId`/`tunnelStartId`/`*StartFileTimeUtc` cho packet kế nhiệm; `supervise_tunnel`, `status` và `refresh-token` giữ `is_ours` nên hành vi của chúng không lùi. Câu ở `2-r1.md:131` đã sửa chuẩn so với `r4`: chỉ khẳng định **`start` không tạo ra** tunnel thứ hai cạnh tunnel không rõ, còn mọi đường khác khai thẳng ở §4.
   - **Thoát được khi gặp `KhongRo` từ xa:** Khi `start` gặp `KhongRo` ở cầu nối hay tunnel (`2-r1.md:112`), lệnh dừng ngay trước khi gọi `devtunnel`, tắt gì hay ghi gì — kênh điều khiển từ xa giữ sống để kiểm PID và xử lý theo §2.6. Nếu PID là chương trình khác, chỉ cần đặt `mcpPid` hoặc `tunnelPid` về `0` là thoát (dòng 1 §2.2 và dòng 58 §2.1 tự vô hiệu mã cũ nên không cần xoá tay `*StartId`). Khi cầu nối khoẻ và tunnel tệp cũ nằm ở đường dẫn lạ, `refresh-token` giữ `is_ours` vẫn xoay token bình thường nên không tự đứt kênh sau 24 giờ.
   - **Lời khai ở §4 trung thực:** Khai đủ và sát mã nguồn `supervisor.rs:638, 948-950, 1078-1135` và `devtunnel-host.ps1:471-478, 656-672` cho cả ba giới hạn tồn dư của `is_ours` (PID rơi vào `devtunnel` khác kèm lối thoát `stop` rồi `start` hoạt động đúng nhờ `stop` thấy mã lệch không tắt `devtunnel` kia; đổi tên `devtunnel` đang chạy; tunnel nhận lại từ tệp cũ không có mã), cửa sổ "tunnel vừa mở, chưa ghi PID" kèm lệnh kiểm Windows/Linux, Desktop Commander con (`bridge.rs:212-261`), Linux tệp cũ gặp tiến trình người dùng khác, `DKMT_FORCE_PS_HOST=1` và thứ tự cập nhật `stop` → thay tệp → `start`.
3. **Mục §2.4 (`2-r1.md:98-105`):**
   - **Windows:** Mở một handle có thêm `PROCESS_TERMINATE`, phân loại lại trên chính handle ấy, `TerminateProcess` rồi `WaitForSingleObject` tối đa 10 giây trên cùng handle (tính kết quả theo việc chờ, không theo giá trị `TerminateProcess` trả về; không dùng `taskkill`) — đóng triệt để đua tái dùng PID, tiến trình tự thoát trước `TerminateProcess`, và tiến trình đã chết nhưng cha còn giữ handle.
   - **Linux:** Phân loại lại ngay trước syscall `kill(pid, SIGKILL)` (không chạy chương trình ngoài; PID `> i32::MAX` bị dòng 2 §2.2 chặn thành `KhongCon` nên không thể lọt sang `kill(-1, SIGKILL)`), coi `Z`/`X` là đã thoát, chờ tối đa 10 giây (nếu `EPERM` thì chờ quá hạn trả lỗi có số PID), giữ đủ 3 trường khi quá hạn/không đủ quyền/phân loại lại ra khác, và khai rõ khe đua còn lại ở §2.4 và tài liệu T10.
4. **Tương thích với `#1874` (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md`):**
   - Không có mâu thuẫn giữa hai đặc tả: `start` đặt kiểm `KhongRo` trước mọi bước ghi/mạng, đặt bước kiểm cổng 5 giây giữa nơi so danh tính #3 và #4 của `#1874`, chạy lại 8 đột biến của hai nơi ấy ở G7 (`2-r1.md:249`); `stop` khi chưa có tệp giữ nguyên hành vi `#1874` (`2-r1.md:127`); `supervise` và luồng tunnel ghi cả 3 trường trong cùng `update_host_state`; `G18` của `#1874` là quét tĩnh khi land `#1874` (không phải ca `mod tests` trong `T11`), còn danh sách đóng 6 dòng `Command::new\(` của T10 (`2-r1.md:258`) khớp việc `#1874` gộp `devtunnel` qua 1 lời gọi `run_with_timeout` (`dkmt-hostd-ghi-trang-thai-2-r1.md:325`) rồi `#1875` bỏ `taskkill.exe` và `kill`.
5. **Đánh giá §7 `nang_tran` (`2-r1.md:274-283`, đang chờ chủ kho duyệt — không xếp là lỗi):**
   - **Lý do thuyết phục:** Ghi tệp đồng thời đã tách sang `#1874`, luồng tunnel/`status`/`refresh-token` đã tách sang packet kế nhiệm; phần còn lại có gần nửa diff là ca kiểm thử (`413/870` dòng theo lời khai bản thử), và tách tiếp giữa `start` với `stop` sẽ để hai lệnh dùng hai cơ chế nhận diện lệch nhau trên cùng một tệp trạng thái. Khối khai đủ 4 trường theo `ADR-0053:33-37` và gắn `(E2)` đúng L7.
   - **Mức `2 tệp, 930 dòng thêm` hợp lý (có biên ~60 dòng so với ước lượng `870` dòng của lời khai bản thử):** Đủ hấp thụ các bổ sung ca test gọn từ `S11` (ước thêm khoảng 15–30 dòng) và chỉnh sửa nhỏ khi chạy trên Windows thật, miễn con số lời khai `845` dòng của bản thử chính xác.

---

## Đã kiểm và sạch

- **Ba dòng khai đầu tệp (`2-r1.md:1-3`):** Khớp nguyên văn `.claude/skills/soan-spec/SKILL.md:107, 116, 122`, không kèm `ADR-0052`.
- **`review_class: sensitive` và `windows: required` (`2-r1.md:9-10`):** Khớp `_BANG_LOP` / `_tinh_lop_tu_write_set` của `ops/lease_publish.py:55-64, 381-401` (fail-closed) và `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53` (M3 bước 2).
- **Không đổi `Cargo.toml`/`Cargo.lock` (`2-r1.md:146`):** Khớp `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/Cargo.toml:1-22`, `supervisor.rs`, `basics.rs`, `osutil.rs`, `bridge.rs` (dùng thẳng FFI `kernel32.dll` và `libc` sẵn trong `std`).
- **Phép cộng số dòng ở §3 và §7 (`2-r1.md:150-156, 279`):** `150 + 150 + 75 + 57 = 432`; `432 + 413 = 845` (khớp `845` ở §7); `845 + 25 = 870`.
- **Số đo nền tĩnh trên `supervisor.rs:1-1202` (trước `mod tests {` ở dòng 1203) cho §6.4 (`2-r1.md:255-262`):** Tự đọc trọn tệp xác nhận `taskkill` = 1 dòng (`supervisor.rs:503`), `Command::new\(` = 9 dòng (`supervisor.rs:124, 138, 503, 506, 521, 612, 772, 922, 1084`), `fn kill\(pid: i32` = 0, `unsafe \{ kill\(pid` = 0, `TerminateProcess\(` = 0, `WaitForSingleObject\(` = 0.
- **Hiện trạng `is_ours` và `*StartFileTimeUtc` trên master `d6177c9` (`2-r1.md:31-32`):** Tự đọc trọn `supervisor.rs:1-1229`, `main.rs:1-238`, `http_server.rs:1-687`, `bridge.rs:1-955` xác nhận chính xác.
- **§5 `muc_tieu` (L2), §8 `luat_dung` & §9 `pham_vi_e` (L7), §11 `chua_do_duoc` (L6(e)):** Cả 4 mục tiêu chiếu rõ về `(tệp 1)` hoặc `(tệp 2)`; mọi chỗ chờ/hỏi chủ kho đều gắn `E2`/`E4`; §9 tách rõ `Chạm E4`, `Không chạm E5`; §11 liệt kê đủ 6 vị trí cổng §20 (`docs/PROTOCOL_DA_PHIEN.md:1775`) kèm lệnh và mốc `05:28Z 24-12-2026`.
- **§10 `hinh_dang_ke_thua` (L4 & `ADR-0069` Q3 mục 2, `2-r1.md:290-302`):** Tự đọc đủ 4 tệp `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-{1,2,3,4}.json` xác nhận chính xác số lượt xuất hiện: `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` = 4 (→ 2), `dong-bo-tep-trang-thai-va-thu-tu-tat` = 3 (→ 2), `mac-ket-khong-ro-va-tu-dong-hoi-phuc` = 2 (→ 2); 3 lớp còn lại đều 1 lượt (< 2, không kế thừa).

---

## Không đo được

Phiên này chỉ đọc tệp trong thư mục kho được giao (không chạy lệnh terminal, không truy cập git CLI, mạng, tệp ngoài kho hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md`:** Dùng đúng chuỗi `e69ea7d7cec68dda8560ffaca9c8682cae9fd4cb7ffee7c03d43051d2f9e7a64` như được giao, không tự tính.
2. **Xác minh Git (OID, quan hệ tổ tiên và 3 phép đo OID land):** Không tự kiểm `HEAD == 5a97aa6642a4a335711571ab3410029517c5798b`, quan hệ với `d6177c9`, hay 3 phép đo `git cat-file` / `git rev-list --first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Bản thử ngoài kho ở §1 (`2-r1.md:39-49`), cột "Bản thử của #1874" ở §6.4 (`2-r1.md:255-262`) và số dòng `git diff --numstat` rút từ bản thử ở §3/§7 (`2-r1.md:148-156, 279`):** Nằm ngoài kho nên không đọc được; các số `42/42` Linux, `72` đột biến, `44/44` DESKTOP (`SHA-256 07af9a7d…`), `432 + 413 = 845` dòng thêm và việc thử 3 đột biến T10 lúc `05:41Z` là lời khai của người soạn, không được tính là bằng chứng độc lập và không bị báo lỗi.
4. **Đếm toàn văn `cargo|dkmt` trên 6 tệp cổng §20 ở §11 (`2-r1.md:314`):** Không chạy grep/shell nên không tự đếm lại trên `ops/lease_publish.py`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py`, `.claude/dev/gate_lifecycle.py`, `.github/workflows/ci.yml`, `.github/workflows/ops-publish-lease.yml` tại `d6177c9`.
5. **Các phép đo máy thật ASUS/DESKTOP ở §1 và §11 (`2-r1.md:33-37, 308-313`):** Trạng thái tệp đang dùng của ASUS/DESKTOP, hành vi Win32 thực tế đo trên DESKTOP và đường dẫn cài đặt trên ASUS.
6. **Dữ liệu GitHub ngoài kho:** Nội dung Issue `#1875`, `#1874`, `#1873`, `#1867` và các câu chốt của chủ kho trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh-2",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "e69ea7d7cec68dda8560ffaca9c8682cae9fd4cb7ffee7c03d43051d2f9e7a64",
  "luc": "2026-12-24T06:04:00Z",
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
  "doi_chieu": []
}
```

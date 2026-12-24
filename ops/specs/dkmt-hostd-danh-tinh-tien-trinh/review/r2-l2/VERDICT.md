VERDICT: changes_requested

## Thông tin lượt review

- **Đối tượng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md`
- **Băm SHA-256 đặc tả (như được giao — phiên chỉ đọc không chạy lệnh terminal nên KHÔNG tự tính băm):** `d9fba67d849f142eaeb7aad54d814c3ecfdbe442c52c82055a6c435bd949a60b`
- **Commit kho (như được giao — không tự chạy `git rev-parse`):** `4fc52a33d7709212f9c194eabe5fdaa9b187c746`
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (độc lập, chỉ đọc, không chạy lệnh terminal, không ghi tệp, không mở tệp ngoài thư mục làm việc).
- **Tổng hợp:** 3/6 lớp đã đóng (`|F|/|U| = 3/6 = 50%`), 3 lớp còn mở ở mức `P2`, 0 lớp mới; tổng 3 finding còn mở (`S02`, `S04`, `S11` — đều `P2`; `0` P0, `0` P1, `3` P2, `0` P3).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 14 finding (`S01`–`S14`) từ `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md` và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-1.json` trên `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md` và mã nền hiện hành:

| Finding trước | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `S01` | `dong-bo-tep-trang-thai-va-thu-tu-tat` | `ĐÃ VÁ THẬT` | Đã tách ghi đồng thời tệp trạng thái sang packet làm trước `#1871` (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:33-60`), buộc `r2` đi qua `update_host_state` và chỉ cấp lease sau khi `#1871` merge (`r2.md:50, 142`). `r2.md:55` nhúng PID vào mã khởi động và đòi khớp PID lưu để vô hiệu mã sót nửa cũ nửa mới. `r2.md:147` sửa đúng lời khai về `scripts/devtunnel-host.ps1` (khớp `devtunnel-host.ps1:471-478, 615-672`). |
| `S02` | `dong-bo-tep-trang-thai-va-thu-tu-tat` | `VÁ HỜ` | `r2.md:105-109, 112` đã đưa tiền kiểm lên bước 1 và đảo thứ tự tắt cầu nối trước, tunnel sau. Tuy nhiên cả `start` bước 5 (`r2.md:109`) lẫn `stop` (`r2.md:112`) đều phân loại `tunnelPid` từ bản đọc trước khi cầu nối chết mà không đọc lại từ đĩa sau khi cầu nối đã thoát; nếu `supervise_tunnel` kịp sinh `devtunnel` mới trước khi cầu nối tắt (`supervisor.rs:1075-1135`), tunnel mới vẫn sống sót. Ngoài ra bước 5 khi `reusable` ở chế độ `direct` không nêu xoá PID/mã tunnel, còn bước 6 (`r2.md:110`) ghi chung "xoá PID cũ". Mang sang `S02` (`P2`). |
| `S03` | `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | `ĐÃ VÁ THẬT` | `r2.md:66` (dòng 2 §2.2) so `boot_id` trên Linux trước khi mở `/proc/<pid>`; `r2.md:69` (dòng 5 §2.2) tra `CreateToolhelp32Snapshot` khi Windows bị từ chối quyền để loại PID không tồn tại hoặc tên chắc chắn khác; `r2.md:78, 97` tách hẳn quyền chỉ đọc/chờ (`PROCESS_QUERY_LIMITED_INFORMATION \| SYNCHRONIZE`) khỏi quyền tắt (`+ PROCESS_TERMINATE`, phân loại lại trên cùng handle); khoá bởi T12 (`r2.md:183`). |
| `S04` | `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | `VÁ SINH LỖI MỚI` | Bản thân lỗi cũ (`supervise_tunnel` mở tunnel thứ hai và ghi đè `tunnelPid` khi `KhongRo`) đã đóng theo Q4 mới tại `r2.md:105, 118` và T7 (`r2.md:178`). Nhưng đoạn viết lại `refresh-token` đi kèm (`r2.md:122` và T15 `r2.md:186`) bỏ sót nhánh chế độ `direct` của `supervisor.rs:948-949` (`direct \|\| ...`): ở chế độ `direct`, `tunnelPid == 0` là `KhongCon` nên làm đúng `r2` sẽ khiến `refresh-token` gọi `start` mọi lần dù cầu nối đang khoẻ (và xử lý sai nếu còn `tunnelPid` cũ `KhongRo`). Mang sang `S04` (`P2`). |
| `S05` | `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | `ĐÃ VÁ THẬT` | `r2.md:124-131` (§2.6) nêu đủ vai, PID, tên chương trình, đường dẫn tệp trạng thái, tách rõ hai cách xử lý (tắt nếu của mình; không tắt mà đặt PID về 0 nếu là chương trình khác), cấm lộ bí mật; `r2.md:86` (§2.3 dòng 3) xử lý được `node` lệch giờ trên Windows sau khởi động lại; khoá bởi T6, T15, T16 (`r2.md:177, 186-187`). |
| `S06` | `chuyen-tiep-va-chuan-hoa-duong-dan` | `ĐÃ VÁ THẬT` | `r2.md:105, 107` (bước 1 và bước 3 `start`) chặn `KhongRo` trước khi xét tái dùng và đòi thêm điều kiện cầu nối là `CuaMinh` có mã khởi động có giá trị; kịch bản nghiệm thu cuối trên DESKTOP (`r2.md:194`) và T9 (`r2.md:180`) đã khớp (phần đột biến còn lọt của T9 gom về `S11`). |
| `S07` | `chuyen-tiep-va-chuan-hoa-duong-dan` | `ĐÃ VÁ THẬT` | `r2.md:90` quy định tường minh quy tắc chuẩn hoá đường dẫn hai nền (cắt ` (deleted)` trước `canonicalize` trên Linux; bỏ `\\?\`, đổi `\\?\UNC\` thành `\\`, `/` thành `\`, `to_lowercase()` cho tiếng Việt trên Windows); `r2.md:75-76, 87` xử lý `.exe.old` và cả ba nơi cài (`current_exe()`, `<skill>/scripts/dkmt-hostd`, `~/.dkmt/bin/dkmt-hostd`, khớp `build-rust.sh:66-76` và `build-rust.ps1:45-59`); `r2.md:84` đổi thành `lớn hơn 0`; khoá bởi T4, T5, T6, T14 (`r2.md:175-177, 185`). |
| `S08` | `vong-doi-tat-tien-trinh-va-tien-trinh-con` | `ĐÃ VÁ THẬT` | `r2.md:67-68, 77, 96-99` đủ mọi vế: Windows `WaitForSingleObject(h, 0) == WAIT_OBJECT_0`, nới bộ đệm động khi đọc đường dẫn và không biến lỗi thành chuỗi rỗng, `TerminateProcess` lỗi khi tiến trình đã thoát tính là xong; Linux kiểm lại ngay trước syscall `kill` (`SIGKILL`, không sinh lệnh `kill`), coi `ESRCH` và `Z`/`X` là đã thoát; chốt hạn chờ 10 giây và giữ nguyên PID + mã khi quá hạn; khoá bởi T2, T13, T16 (`r2.md:173, 184, 187`, riêng phần thiếu chốt quét `Command::new("kill")` ở T16 thuộc `S11`). |
| `S09` | `vong-doi-tat-tien-trinh-va-tien-trinh-con` | `ĐÃ VÁ THẬT` | `r2.md:148` (§4) khai rõ Job Object của `bridge.rs` (`bridge.rs:212-261`) chỉ dọn Desktop Commander con của cầu nối Rust trên Windows, còn cầu nối `node` cũ và cầu nối Linux có thể để lại tiến trình con; T16 (`r2.md:187`) bắt buộc `references/devtunnel.md` ghi mục này kèm đột biến xoá từng câu. |
| `S10` | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | `ĐÃ VÁ THẬT` | `r2.md:164-168` truyền đường dẫn, nơi cài, hạn chờ, hàm sinh và hàm đọc hệ thống qua tham số (không sửa env); chốt kỹ thuật tiến trình thử tự sao tệp test + `#[ignore]` đã thử được trên Linux (02:57Z 24-12-2026); tách khớp nối hàm bước 1–6 của `start` và hàm một bước của `supervise_tunnel`; T8 chạy ở chế độ `direct` với `KhongCon` (`r2.md:179`). |
| `S11` | `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | `VÁ HỜ` | Đã vá được các đột biến chết của T1, T2, T3, T13 và mâu thuẫn phạm vi nền (`r2.md:172-174, 184, 190`). Tuy nhiên T10 (`r2.md:181`) kiểm "hàm chuẩn bị tunnel không được gọi" trong ca chế độ `direct` (rỗng, đột biến đưa bước 2 lên trước bước 1 vẫn xanh); T12 (`r2.md:183`) bỏ mất nhánh "không đọc được giờ ⇒ `KhongRo`" của §2.2 dòng 6; chưa có ca phủ `stop` khi cầu nối xong nhưng tunnel `KhongRo` (`r2.md:112`), `start` `direct` khi `reusable` (`r2.md:109`), `Command::new("kill")` trên Linux (`r2.md:98`, `supervisor.rs:506`) và đột biến bỏ kiểm `CuaMinh` ở T9 (`r2.md:180`). Mang sang `S11` (`P2`). |
| `S12` | `tuan-thu-luat-dac-ta-va-quan-tri` | `ĐÃ VÁ THẬT` | `r2.md:150` gắn `E4` cho việc cài máy thật; `r2.md:209-212` (§8) làm rõ cơ chế thu hẹp/tách của `ADR-0069` Q2–Q4, tách việc thêm tệp ngoài §3 sang PROTOCOL §3.2, đổi dừng cầu nối ASUS/DESKTOP thành `E4` kèm đủ dữ kiện bắt buộc và `E2` cho trần kích thước §7 kèm đủ dữ kiện (`ADR-0067:20-35`, `soan-spec/SKILL.md:77-96`); `r2.md:216` (§9) tách rõ `Chạm E4` và `Không chạm E5`. |
| `S13` | `tuan-thu-luat-dac-ta-va-quan-tri` | `ĐÃ VÁ THẬT` | `r2.md:227` (§11) đo đủ cả 6 vị trí cổng §20 của `docs/PROTOCOL_DA_PHIEN.md:1775` với mẫu `cargo\|dkmt` không phân biệt hoa thường kèm commit và mốc UTC đầy đủ (02:54Z 24-12-2026); T16 (`r2.md:187, 190`) dùng `rg -ci 'taskkill'` kèm vế dương `TerminateProcess\(` và `WaitForSingleObject\(`, nêu đủ năm vế L6 và mốc đo nền (02:59Z 24-12-2026); mọi con số đo đều có giờ + ngày UTC theo L5. |
| `S14` | `tuan-thu-luat-dac-ta-va-quan-tri` | `ĐÃ VÁ THẬT` | Đã tách `#1871`, phân rã ước lượng theo 7 khối cộng đúng 590 dòng (`r2.md:140`: 85+45+60+35+95+240+30 = 590, khai thẳng chưa có diff tương đương để đối chiếu) và lập khối §7 `nang_tran` đủ 4 trường theo `ADR-0053:33-37` (`r2.md:196-205`). |

---

## Bảng lớp

| `class_slug` | Mức cao nhất còn mở | Số biểu hiện | `finding_ids` | Trạng thái |
|---|---:|---:|---|---|
| `dong-bo-tep-trang-thai-va-thu-tu-tat` | P2 | 1 | `S02` | `mo` |
| `mac-ket-khong-ro-va-tu-dong-hoi-phuc` | P2 | 1 | `S04` | `mo` |
| `chuyen-tiep-va-chuan-hoa-duong-dan` | `null` | 0 | `[]` | `dong` |
| `vong-doi-tat-tien-trinh-va-tien-trinh-con` | `null` | 0 | `[]` | `dong` |
| `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang` | P2 | 1 | `S11` | `mo` |
| `tuan-thu-luat-dac-ta-va-quan-tri` | `null` | 0 | `[]` | `dong` |

---

## Chi tiết từng finding còn mở

### S02 · P2 · `dong-bo-tep-trang-thai-va-thu-tu-tat`
- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:105-112` (§2.5 `start` bước 1, 4, 5, 6 và `stop`).
- **Cơ chế hỏng cụ thể (gây hậu quả c — để lại `devtunnel` sống khi chuyển `direct` hoặc sau `stop`):**
  1. **Dùng bản chụp `tunnelPid` cũ trước khi cầu nối chết:** Bước 1 của `start` phân loại cả cầu nối lẫn tunnel khi tiến trình nền `dkmt-hostd supervise` vẫn đang sống, và trong mã nền cả `cmd_start` (`supervisor.rs:836`) lẫn `cmd_stop` (`supervisor.rs:934`) đều chỉ đọc tệp trạng thái một lần ở đầu lệnh. Chính bước 5 (`r2.md:109`) đã nêu cơ chế luồng `supervise_tunnel` tự sinh lại `devtunnel` sau 3 giây (và cũng tự khởi động lại `devtunnel` khi đổi tuyến proxy ở `supervisor.rs:1126`). Nếu giữa thời điểm đọc đầu lệnh và lúc cầu nối chết hẳn ở bước 4 (hoặc pha tắt cầu nối của `stop`, tối đa 10 giây), `supervise_tunnel` kịp sinh một `devtunnel` mới (`PID_moi`) và ghi `tunnelPid`/`tunnelStartId` lên đĩa qua `update_host_state` của `#1871`:
     - bước 5 của `start` (chuyển sang `direct`) hoặc pha tunnel của `stop` nếu dùng lại `tunnelPid` cũ đã đọc lúc đầu (`PID_cu`, giờ đã chết ⇒ `KhongCon`) sẽ **bỏ sót `PID_moi`**;
     - `devtunnel` mới tiếp tục chạy công khai cổng `127.0.0.1:<port>` dù máy vừa chuyển sang `direct` hoặc dù `stop` trả mã thoát 0; đồng thời vì `#1871` chỉ xoá `tunnelPid` khi giá trị trên đĩa bằng PID vừa xử lý (`dkmt-hostd-ghi-trang-thai-r1.md:48, 53`), `PID_moi` thậm chí còn nguyên trong tệp trạng thái.
  2. **Mơ hồ chỗ xoá PID ở bước 5 và bước 6 của `start`:** Bước 5 nói *"Không phải thay cầu nối thì bước này vẫn chạy"* (`r2.md:109`), khi đó bước 6 không chạy (`"Nếu phải thay"`, `r2.md:110`), nên bước 5 chưa quy định việc xoá `tunnelPid`/`tunnelStartId`/`tunnelStartFileTimeUtc` sau khi tắt (hoặc thấy `KhongCon`) tunnel ở chế độ `direct`. Đồng thời bước 6 viết *"Cổng trống thì xoá PID cũ rồi mới sinh tiến trình nền"* mà không chỉ rõ là **PID cầu nối cũ** — nếu xoá cả `tunnelPid` ở chế độ `devtunnel` thì tiến trình nền mới sẽ mở tunnel thứ hai.
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:105, 108-110, 112`; `ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:48, 53`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:836, 934, 1075-1135`.
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* `r2.md:109-110, 112` (§2.5 `start` bước 5–6 và `stop`) và `r2.md:181` (T10).
  - *Vá thế nào:* Quy định tường minh: (i) ở bước 5 của `start` (khi `direct`) và ở pha tunnel của `stop`, **sau khi cầu nối đã xác nhận thoát**, đọc lại `tunnelPid`/`tunnelStartId`/`tunnelStartFileTimeUtc` từ đĩa rồi phân loại lại; nếu `CuaMinh` thì tắt và xoá PID/mã tunnel, nếu `KhongCon` thì xoá PID/mã tunnel, nếu mới trở thành `KhongRo` thì dừng lỗi và giữ `tunnelPid` (không mở cầu nối `direct` mới); (ii) ở bước 6 của `start`, ghi rõ *"xoá PID và mã của cầu nối cũ"* (không đụng `tunnelPid` khi ở chế độ `devtunnel`).
  - *Ca test / đột biến khoá nó:* Bổ sung vào T10 (và nhánh `stop`) ca trong đó hàm tắt cầu nối giả ghi một `tunnelPid` + `tunnelStartId` mới (`CuaMinh`) lên tệp trạng thái trước khi trả về ⇒ xác nhận bước 5 / `stop` đọc lại và tắt đúng `tunnelPid` mới; đột biến dùng lại bản chụp `tunnelPid` trước bước 4 làm ca đỏ.
  - *Bản vá có thể đẻ ra gì:* Nếu tệp trạng thái bị hỏng đúng giữa pha tắt cầu nối và pha đọc lại, lệnh trả lỗi an toàn theo `#1871` §2.2 và không mở cầu nối `direct` khi chưa kiểm được tunnel.

---

### S04 · P2 · `mac-ket-khong-ro-va-tu-dong-hoi-phuc`
- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:122` (§2.5 `refresh-token`) và `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:186` (§6 T15).
- **Cơ chế hỏng cụ thể (bản vá S04 làm hỏng nhánh `direct` của `refresh-token`, có thể làm gián đoạn hoặc lỗi cầu nối `direct` đang khoẻ):**
  Trong mã nền `supervisor.rs:948-950`, `cmd_refresh_token` hỗ trợ cả chế độ `direct` bằng phép kiểm:
  `healthy = mcp_ready(...) && (direct || is_ours(st.tunnel_pid, &TUNNEL_IMAGES))`
  (khi `direct == true` thì không xét tunnel và không xoay token ở `supervisor.rs:962`).
  Khi sửa `r2` để xử lý `KhongRo` theo Q4 mới, `r2.md:122` và T15 (`r2.md:186`) lại viết:
  - `r2.md:122`: *"cầu nối khoẻ và tunnel là `CuaMinh` hoặc `KhongRo` thì chỉ xử lý token, không gọi `start`; nếu `KhongRo` thì báo thêm ra stderr. ... Còn lại gọi `start` như hiện nay."*
  - `r2.md:186` (T15): *"Quyết định của `refresh-token` là một hàm thuần: khoẻ và `CuaMinh` hoặc `KhongRo` ⇒ chỉ xử lý token; `KhongCon` hoặc không khoẻ ⇒ `start`."*
  Làm đúng nguyên văn hai chỗ này, ở chế độ `direct` (nơi `tunnelPid == 0` nên phân loại tunnel luôn ra `KhongCon`), tác vụ nền 6 giờ (`ensure-watchdog`, `devtunnel-host.ps1:835`) hoặc người dùng gọi `refresh-token` sẽ:
  1. **luôn rơi vào nhánh `KhongCon ⇒ start`** dù cầu nối `direct` đang khoẻ — nếu tệp trạng thái thiếu `mcpStartId` (chưa nâng cấp hoặc lỗi đọc giờ ở `r2.md:57`) thì `start` sẽ giết và khởi động lại cầu nối đang phục vụ, hoặc nếu `mcpPid` là `KhongRo` thì báo lỗi oan;
  2. nếu ở chế độ `direct` còn sót `tunnelPid` ở trạng thái `KhongRo`, lại đi vào nhánh *"chỉ xử lý token + báo stderr"* thay vì giữ ngữ nghĩa của `direct` (không dùng tunnel, không xoay token).
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:122, 186`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:944-977`; `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1:835`.
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* `r2.md:122` (§2.5 `refresh-token`) và `r2.md:186` (T15).
  - *Vá thế nào:* Bổ sung điều kiện chế độ vào cả hợp đồng lẫn hàm thuần của T15: (i) chế độ `direct`: cầu nối khoẻ ⇒ không gọi `start` và không xử lý token; cầu nối không khoẻ ⇒ gọi `start`; (ii) chế độ `devtunnel`: cầu nối khoẻ và tunnel `CuaMinh` ⇒ chỉ xử lý token; cầu nối khoẻ và tunnel `KhongRo` ⇒ báo theo §2.6 ra stderr và chỉ xử lý token, không gọi `start`; còn lại (`KhongCon` hoặc cầu nối không khoẻ) ⇒ gọi `start`.
  - *Ca test / đột biến khoá nó:* Bổ sung nhánh `direct = true` (cầu nối khoẻ + tunnel `KhongCon` ⇒ không gọi `start`; cầu nối không khoẻ ⇒ gọi `start`) vào T15; đột biến bỏ tham số/nhánh `direct` trong hàm thuần làm T15 đỏ.
  - *Bản vá có thể đẻ ra gì:* Không mở rủi ro mới; giữ nguyên tương thích với `supervisor.rs:948-962` và tác vụ watchdog khi máy chuyển sang `direct`.

---

### S11 · P2 · `tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang`
- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:180-183, 187` (§6: T9, T10, T12, T16 và các hành vi §2 chưa có ca).
- **Cơ chế hỏng cụ thể (tiêu chí rỗng ở T10 vi phạm `soan-spec` L3 + nhiều quy tắc bắt buộc của §2 còn đột biến sống sót qua toàn bộ T1–T17):**
  1. **Vế *"hàm chuẩn bị tunnel không được gọi"* của T10 (`r2.md:181`) không thể đỏ:** T10 chỉ chạy `start` ở chế độ `direct`, mà theo bước 2 (`r2.md:106`) hàm chuẩn bị tunnel chỉ chạy ở chế độ `devtunnel`. Một đột biến đảo bước 2 (`if !direct { prepare_tunnel() }`) lên **trước** bước 1 (chính lỗi cũ của `supervisor.rs:848-853`) vẫn để T10 xanh hoàn toàn.
  2. **T12 (`r2.md:183`) bỏ sót nhánh *"không đọc được giờ ⇒ `KhongRo`"* (§2.2 dòng 6, `r2.md:70`):** Lượt 1 có T10 kiểm lỗi đọc giờ khi phân loại; ở `r2`, T11 (`r2.md:182`) chỉ kiểm lỗi đọc giờ lúc **ghi** (§2.1), còn T12 chỉ kiểm từ chối quyền (`ERROR_ACCESS_DENIED` / `EACCES`). Đột biến trong hàm phân loại biến lỗi đọc giờ (Windows `GetProcessTimes` lỗi, hoặc Linux không đọc được `/proc/<pid>/stat` / `/proc/sys/kernel/random/boot_id`) thành `KhongCon` vẫn để T1–T17 xanh.
  3. **Thiếu ca phủ nhánh `stop` lưu phần đã xong khi cầu nối xong mà tunnel `KhongRo` (`r2.md:112`):** T3 (`r2.md:174`) chỉ thử cầu nối `KhongRo`, còn T10 (`r2.md:181`) thử tunnel `KhongRo` cho `start` (không xoá gì). Không ca nào chạy `stop` với cầu nối `CuaMinh` (hoặc `KhongCon`) và tunnel `KhongRo` để xác nhận `mcpPid` được xoá, `tunnelPid` giữ nguyên và mã thoát khác 0; đột biến không lưu `mcpPid = 0` hoặc xoá luôn `tunnelPid` vẫn qua T1–T17.
  4. **Thiếu ca phủ bước 5 của `start` khi `direct` và `reusable` (`r2.md:109`: *"Không phải thay cầu nối thì bước này vẫn chạy"*):** Không ca nào chạy `start` chế độ `direct` với `/health` khoẻ + cầu nối `CuaMinh` có mã khớp + tunnel `CuaMinh`; đột biến đặt bước 5 vào trong nhánh `if !reusable` vẫn qua T1–T17, để sót tunnel đang chạy ở chế độ `direct`.
  5. **T16 (`r2.md:187`) chưa khoá lệnh cấm sinh `Command::new("kill")` trên Linux (`r2.md:98`, `supervisor.rs:506`):** T16 chỉ quét `taskkill`, `TerminateProcess\(` và `WaitForSingleObject\(` của Windows; đột biến giữ nguyên `Command::new("kill")` ở `supervisor.rs:506` thay vì gọi syscall `kill` vẫn qua T1–T17.
  6. **T9 (`r2.md:180`) còn khe cho đột biến bỏ vế `CuaMinh` ở bước 3 (`r2.md:107`):** T9 chỉ thử hai ca (cầu nối `CuaMinh` chưa có mã vs `CuaMinh` có mã khớp). Nếu đột biến chỉ kiểm `!mcp_start_id.is_empty()` mà bỏ kiểm `CuaMinh`, ca `mcpPid` là `KhongCon` (mã lệch nhưng khác rỗng) trong khi một tiến trình không được theo dõi đang trả `/health` khoẻ vẫn bị tái dùng mà T9 vẫn xanh.
- **Bằng chứng:** `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md:70, 98, 106-109, 112, 180-183, 187`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:506, 848-853`; `.claude/skills/soan-spec/SKILL.md:34-36` (L3).
- **Đề xuất sửa cho cả lớp:**
  - *Vá ở đâu:* `r2.md:180-183, 187` (§6 bảng T9, T10, T12, T16, và bổ sung nhánh `stop` vào T3 hoặc T10).
  - *Vá thế nào:*
    1. T10: thêm ca `start` chế độ **`devtunnel`** với cầu nối hoặc tunnel `KhongRo` ⇒ xác nhận hàm chuẩn bị tunnel không được gọi và tệp không đổi byte nào (đột biến đưa bước 2 lên trước bước 1 phải làm T10 đỏ); thêm ca `start` chế độ `direct` khi `reusable == true` và tunnel `CuaMinh` ⇒ cầu nối không bị thay nhưng tunnel bị tắt và xoá PID (đột biến nhét bước 5 vào nhánh `!reusable` làm T10 đỏ).
    2. T3 (hoặc T10): thêm ca `stop` với cầu nối `CuaMinh` + tunnel `KhongRo` ⇒ cầu nối chết, `mcpPid` về 0, `tunnelPid` giữ nguyên, mã thoát khác 0 (đột biến bỏ lưu `mcpPid = 0` hoặc xoá `tunnelPid` làm ca đỏ).
    3. T12: bổ sung nhánh hàm đọc giờ giả báo lỗi (cả hai nền, và trên Linux thêm `boot_id` không đọc được) ⇒ `KhongRo` (đột biến biến lỗi đọc giờ/boot_id thành `KhongCon` làm T12 đỏ).
    4. T16: bổ sung phép quét Linux `rg -c 'Command::new\("kill"\)'` trên supervisor ra 0 dòng (nền: 1, đo tại `supervisor.rs:506`) kèm vế dương gọi syscall `kill` (`fn kill\(` và lời gọi), cùng đột biến trả lại `Command::new("kill")`.
    5. T9: bổ sung nhánh `/health` khoẻ nhưng `mcpPid` là `KhongCon` (mã khác rỗng nhưng lệch giờ) ⇒ không tái dùng (đột biến chỉ kiểm mã khác rỗng bỏ kiểm `CuaMinh` làm T9 đỏ).
  - *Ca test / đột biến khoá nó:* Chính 5 nhóm bổ sung và đột biến nêu trên — mọi chốt trong §2 đều có đột biến làm ca đích đỏ tất định.
  - *Bản vá có thể đẻ ra gì:* Tăng thêm ~40–60 dòng test trong `supervisor.rs` (cần cân nhắc lại biên trên 650 dòng của §7 `nang_tran` như ghi ở mục đánh giá bên dưới).

---

## Đánh giá riêng các điểm trọng tâm theo yêu cầu

1. **§2.3 dòng 3 (`node` lệch giờ trên Windows ⇒ `KhongCon`, `r2.md:86`):**
   - **Hợp lý và an toàn về tiền đề lẫn hậu quả.** Kiểm tra trực tiếp mã nền xác nhận tiền đề của dòng 3 là đúng: `devtunnel-host.ps1:1093-1094` luôn ghi `$mcpPid` và `$mcpStart = Get-ProcessStartFileTimeUtc` cùng nhau khi sinh `node`, còn mã Rust `supervisor.rs` không bao giờ sinh `node` (chỉ sinh `dkmt-hostd supervise`). Nhánh này trả `KhongCon` nên không bao giờ tắt nhầm tiến trình `node` của người khác (**a**), giải được kẹt sau khởi động lại khi Windows cấp lại PID cho `node.exe` của ứng dụng khác (**d**), và nếu hiếm gặp một cầu nối `node` thật bị lệch giờ (ví dụ đổi giờ mùa hè ngoài múi UTC+7 hoặc sửa tay tệp) thì bước kiểm cổng 5 giây ở `start` bước 6 chặn không cho sinh cầu nối thứ hai (**c**). Ca `mcpStartFileTimeUtc <= 0` hoặc trên Linux vẫn rơi về `KhongRo` (T3, T6).
2. **Bảng 9 dòng §2.2 và §2.4:**
   - Logic tách quyền chỉ đọc (`PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`), kiểm `boot_id` trước `/proc`, kiểm `WaitForSingleObject(h, 0)` / zombie `Z`/`X`, và dùng `CreateToolhelp32Snapshot` chỉ để loại trừ khi gặp `ERROR_ACCESS_DENIED` đều nhất quán và đóng tốt các đường (a)–(d).
   - Hai chi tiết diễn đạt nhỏ mức tham khảo (không mở finding chặn vì người thi công và bộ ca Windows tự khép): (i) ở `r2.md:76`, *"tên không phải `node`"* trên Windows cần hiểu sau khi bỏ đuôi `.exe` như `supervisor.rs:489` (nếu so nguyên chuỗi `"node.exe" != "node"` thì T3 trên Windows sẽ bắt ngay); (ii) ở `r2.md:97`, `OpenProcess(... | PROCESS_TERMINATE)` trả `ERROR_INVALID_PARAMETER` là tiến trình vừa tự thoát (xong), khác với `ERROR_ACCESS_DENIED` ("không xin được quyền tắt thì là lỗi"); và ở `r2.md:92`, rủi ro chấp nhận của dòng 4 áp dụng cho cả hai tiến trình `devtunnel` cùng bản cài trước khi có `tunnelStartId`.
3. **Đánh giá §7 `nang_tran` (`r2.md:196-205` — đang chờ chủ kho duyệt, không tính là lỗi):**
   - **Lý do kỹ thuật thuyết phục:** Packet đã tách phần đồng bộ ghi tệp trạng thái (`~220–280` dòng) sang `#1871`. Trong phần còn lại, ước lượng mã sản phẩm + tài liệu chỉ khoảng `350` dòng (`85 + 45 + 60 + 35 + 95 + 30`), phần vượt trần `450` dòng của `ADR-0053` đến từ `~240` dòng test T1–T15. Nếu tách tiếp nửa lệnh qua mô hình 3 trạng thái và để nửa lệnh còn lại dùng `is_ours` cũ trên cùng tệp trạng thái sẽ tạo trạng thái trung gian không nhất quán giữa `start`/`stop`/`supervise_tunnel`. Khối `nang_tran` có đủ 4 trường theo `ADR-0053:33-37` (`ADR-0069` Q3 chỉ bỏ `nang_tran` trên bốn trục của Q2, không bỏ trần kích thước của `ADR-0053`).
   - **Lưu ý thực tế cho chủ kho và người soạn trước khi đóng băng:** Mức `tran_moi: 650` dòng chỉ dư `60` dòng so với ước lượng `590`, khá sát khi cộng thêm FFI Win32 (`CreateToolhelp32Snapshot`/`PROCESSENTRY32W`/`GetProcessTimes`/`QueryFullProcessImageNameW` nới đệm) và các nhánh test bổ sung từ `S02`, `S04`, `S11` (có thể lên khoảng `650–750` dòng). Nên cân nhắc đặt `tran_moi` khoảng `700–750` dòng (và tiện tay gắn nhãn `(E2)`/`(E4)` ngay cạnh câu chờ chủ kho ở `r2.md:200, 205` cho gọn với L7, dù §8 và §9 đã gắn đủ).

---

## Đã kiểm và sạch

- **Dòng khai đầu tệp (`r2.md:1-3`):** Khớp nguyên văn `.claude/skills/soan-spec/SKILL.md:107, 116, 122` (`ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `ADR-0069`), không kèm `ADR-0052`.
- **`review_class: sensitive` và `windows: required` (`r2.md:9-10`):** Khớp `_BANG_LOP` / `_tinh_lop_tu_write_set` của `ops/lease_publish.py:55-64, 381-401` (fail-closed) và `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:45-53` (M3 bước 2).
- **`write_set` 2 tệp và không đổi `Cargo.toml`/`Cargo.lock` (`r2.md:133-138`):** Khớp `Cargo.toml:1-22`, `main.rs:137-154`, `osutil.rs:14-60` và `basics.rs:116-143`; mọi FFI Windows nằm trong `kernel32.dll` và Linux `kill(2)` nằm trong `libc` liên kết sẵn với `std`.
- **Chiếu mục tiêu sang `write_set` (L2) và `hinh_dang_ke_thua` (L4) (`r2.md:154-160, 218-220`):** Cả 5 mục tiêu đều chiếu về `(tệp 1)` hoặc `(tệp 2)`; §10 ghi đúng `khong_ap_dung` và chỉ đúng thư mục `verdict_lop/`.
- **Số cộng ước lượng ở §3 (`r2.md:140`):** `85 + 45 + 60 + 35 + 95 + 240 + 30 = 590`, khớp tổng khai.
- **Số đo nền tĩnh trên `supervisor.rs` cho T16 (`r2.md:187`):** Đọc toàn bộ `supervisor.rs:1-1229`: `taskkill` xuất hiện đúng 1 dòng (`supervisor.rs:503`), `TerminateProcess(` và `WaitForSingleObject(` đều 0 dòng; `Command::new("kill")` xuất hiện 1 dòng (`supervisor.rs:506`).
- **Tương thích `r2` với `#1871` (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md:33-60`):** Dùng chung `update_host_state` (giữ `FileLock`, sửa theo trường sở hữu, xoá PID có điều kiện theo PID vừa xử lý) và không mâu thuẫn với chính sách bỏ trường lạ.
- **Phân loại nền trong §6 (`r2.md:190`):** T6 chỉ Windows; các nhánh một nền ở T12, T13, T14 được nêu rõ; phần còn lại chạy cả hai nền, không mâu thuẫn với T17.
- **Tương thích đầu ra `status` (`r2.md:120`):** Giữ nguyên tên và kiểu trường của `supervisor.rs:622-644`.
- **§8 `luat_dung`, §9 `pham_vi_e`, §11 `chua_do_duoc` (`r2.md:207-227`):** Đúng quy tắc `ADR-0067`, `ADR-0069`, L5 và L6(e) trên mặt cấu trúc; đã tự đọc trọn `.github/workflows/ci.yml:1-1234` và `.github/workflows/ops-publish-lease.yml:1-277` xác nhận cả hai có 0 dòng khớp `cargo|dkmt`.

---

## Không đo được

Phiên này chỉ đọc tệp trong clone được giao (không chạy lệnh terminal, không truy cập git CLI, mạng hay máy thật), nên các mục sau ở trạng thái **không đo được**:

1. **SHA-256 thực tế của `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r2.md`:** Dùng đúng chuỗi `d9fba67d849f142eaeb7aad54d814c3ecfdbe442c52c82055a6c435bd949a60b` như được giao, không tự tính.
2. **Xác minh Git (OID, quan hệ tổ tiên và 3 phép đo OID land):** Không tự kiểm `HEAD == 4fc52a33d7709212f9c194eabe5fdaa9b187c746`, quan hệ với `bbe8290`, cũng như 3 phép đo `git cat-file` / `git rev-list --first-parent origin/master` cho `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`.
3. **Đếm toàn văn `cargo|dkmt` trên 4 tệp cổng Python của §11 (`r2.md:227`):** Đã đọc trọn `.github/workflows/ci.yml` và `.github/workflows/ops-publish-lease.yml` (0 dòng khớp), nhưng chưa đọc trọn bộ `ops/lease_publish.py` (3.834 dòng), `.claude/dev/packet_loop.py` (8.081 dòng), `.claude/dev/launcher.py` và `.claude/dev/gate_lifecycle.py` do phiên không có công cụ grep/shell.
4. **Lịch sử `git diff --numstat` của `rust/dkmt-hostd`:** Không kiểm tra được có commit lịch sử tương đương nào trong kho hay không để đối chiếu câu ở `r2.md:140`.
5. **Các phép đo thực thi và máy thật trong `r2.md:37-46, 166, 192, 225`:** Tệp trạng thái đang dùng của ASUS và DESKTOP, hành vi thực tế của `QueryFullProcessImageNameW` / `OpenProcess` / handle giữ lại trên DESKTOP, kỹ thuật tiến trình thử trên Linux và kết quả 17/17 trên DESKTOP (`SHA-256 756e0da3…`).
6. **Dữ liệu GitHub ngoài kho:** Nội dung Issue `#1867`, `#1871`, `#1844`, trạng thái PR `#1863` và lời chốt của chủ kho trong phiên `session_015GtxraFkPSaDHtQF83oYdM`.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-danh-tinh-tien-trinh",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "d9fba67d849f142eaeb7aad54d814c3ecfdbe442c52c82055a6c435bd949a60b",
  "luc": "2026-12-24T03:03:19Z",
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
      "id": "S04",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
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
      "finding_ids": [
        "S04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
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
    },
    {
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Tách ghi đồng thời sang #1871 (dkmt-hostd-ghi-trang-thai-r1.md:33-60, r2.md:50, 142); nhúng PID vào mã khởi động ở r2.md:55; sửa lời khai PowerShell ở r2.md:147 khớp devtunnel-host.ps1:471-478, 615-672."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "dong-bo-tep-trang-thai-va-thu-tu-tat",
      "nhan": "VÁ HỜ",
      "bang_chung": "r2.md:105-112 đã kiểm trước khi tắt và tắt cầu nối trước tunnel, nhưng bước 5 của start và pha tunnel của stop không đọc lại tunnelPid/tunnelStartId từ đĩa sau khi cầu nối chết (bỏ sót tunnel mới do supervise_tunnel sinh trong cửa sổ tắt, supervisor.rs:836, 934, 1075-1135); bước 5 khi reusable chưa nêu xoá PID tunnel và bước 6 ghi chung xoá PID cũ."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:66 so boot_id Linux trước khi mở /proc; r2.md:69 tra CreateToolhelp32Snapshot khi Windows từ chối quyền; r2.md:78, 97 tách quyền chỉ đọc/chờ khỏi PROCESS_TERMINATE; khoá bởi T12 (r2.md:183)."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Đã đóng lỗi mở tunnel thứ hai ở r2.md:105, 118 và T7 (r2.md:178), nhưng đoạn viết lại refresh-token ở r2.md:122 và T15 (r2.md:186) bỏ mất nhánh chế độ direct của supervisor.rs:948-949 khiến chế độ direct (tunnelPid == 0 => KhongCon) luôn gọi start."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "mac-ket-khong-ro-va-tu-dong-hoi-phuc",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:124-131 (§2.6) tách rõ hai hướng xử lý KhongRo không tắt nhầm tiến trình lạ và không lộ bí mật; r2.md:86 (§2.3 dòng 3) xử lý node lệch giờ trên Windows; khoá bởi T6, T15, T16 (r2.md:177, 186-187)."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:105, 107 chặn KhongRo trước và đòi cầu nối CuaMinh có mã khởi động có giá trị mới tái dùng; khớp nghiệm thu DESKTOP (r2.md:194) và T9 (r2.md:180)."
    },
    {
      "finding_id_truoc": "S07",
      "class_slug": "chuyen-tiep-va-chuan-hoa-duong-dan",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:75-76, 84, 87, 90 quy định đủ chuẩn hoá đường dẫn hai nền, tiền tố .exe.old, ba vị trí cài đặt (khớp build-rust.sh:66-76, build-rust.ps1:45-59) và điều kiện > 0; khoá bởi T4, T5, T6, T14 (r2.md:175-177, 185)."
    },
    {
      "finding_id_truoc": "S08",
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:67-68, 77, 96-99 chốt đủ WaitForSingleObject(h, 0), nới bộ đệm đường dẫn, TerminateProcess khi tiến trình đã thoát, Linux syscall kill (SIGKILL) + ESRCH + Z/X, hạn chờ 10 giây và giữ PID khi quá hạn; khoá bởi T2, T13, T16 (r2.md:173, 184, 187)."
    },
    {
      "finding_id_truoc": "S09",
      "class_slug": "vong-doi-tat-tien-trinh-va-tien-trinh-con",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:148 khai trung thực phạm vi Job Object của bridge.rs:212-261 và giới hạn Desktop Commander con cho cầu nối node cũ và Linux; T16 (r2.md:187) bắt buộc ghi vào references/devtunnel.md."
    },
    {
      "finding_id_truoc": "S10",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:164-168 truyền tham số không đổi env, dùng kỹ thuật tự sao tệp test + #[ignore] đã chạy trên Linux, tách hàm bước 1-6 của start và hàm một bước của supervise_tunnel; T8 dùng chế độ direct với KhongCon (r2.md:179)."
    },
    {
      "finding_id_truoc": "S11",
      "class_slug": "tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang",
      "nhan": "VÁ HỜ",
      "bang_chung": "T10 (r2.md:181) kiểm hàm chuẩn bị tunnel không được gọi trong ca direct (rỗng, đột biến đổi bước 2 lên trước bước 1 vẫn xanh); T12 (r2.md:183) bỏ nhánh lỗi đọc giờ khi phân loại (§2.2 dòng 6); thiếu ca stop khi cầu nối xong và tunnel KhongRo (r2.md:112), ca start direct khi reusable (r2.md:109), quét Command::new(\"kill\") ở T16 (r2.md:98, 187, supervisor.rs:506) và nhánh bỏ CuaMinh ở T9 (r2.md:180)."
    },
    {
      "finding_id_truoc": "S12",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:150 gắn E4; r2.md:209-212 (§8) chốt đúng ADR-0069 Q2-Q4, PROTOCOL §3.2, E2 và E4 kèm đủ dữ kiện theo ADR-0067:20-35; r2.md:216 (§9) tách rõ chạm E4 và không chạm E5."
    },
    {
      "finding_id_truoc": "S13",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:227 đo đủ 6 vị trí cổng §20 (PROTOCOL_DA_PHIEN.md:1775) kèm commit và mốc UTC; T16 (r2.md:187, 190) dùng rg -ci 'taskkill' kèm vế dương TerminateProcess/WaitForSingleObject, đủ năm vế L6 và mốc đo nền; mọi số đo đều có giờ + ngày UTC theo L5."
    },
    {
      "finding_id_truoc": "S14",
      "class_slug": "tuan-thu-luat-dac-ta-va-quan-tri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "r2.md:140 phân rã ước lượng 7 khối tổng đúng 590 dòng sau khi tách #1871; r2.md:196-205 (§7) khai đủ bốn trường nang_tran theo ADR-0053:33-37 chờ chủ kho duyệt."
    }
  ]
}
```

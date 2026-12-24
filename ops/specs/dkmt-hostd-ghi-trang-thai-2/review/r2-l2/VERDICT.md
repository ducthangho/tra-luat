VERDICT: approve

## Thông tin phiên review

- **Đối tượng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md` (Issue `#1874`, `packet_id`: `dkmt-hostd-ghi-trang-thai-2`, review đặc tả lượt 2).
- **Băm SHA-256 đặc tả (như được giao; reviewer chỉ đọc, không chạy lệnh terminal nên không tự tính băm):** `5c0206d94c073454971f8914eb18ac263c02db18104b8e2b916541d44e016679`.
- **Commit kho làm việc (như được giao; reviewer không chạy git để tự kiểm):** `1cc904f2c9353b75ed10ed2e8684f14322f46804` (mã nền crate `dkmt-hostd` khớp master `d6177c9`).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc trong cây kho được giao, không chạy lệnh terminal, không ghi hay sửa tệp).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu hai finding mở của lượt 1 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md`, `ops/specs/dkmt-hostd-ghi-trang-thai-2/review/r1-l1/VERDICT.md`, `ops/specs/dkmt-hostd-ghi-trang-thai-2/review/verdict_lop/dac_ta-1.json`), đồng thời rà toàn bộ quy tắc và ca kiểm G1–G20 của r1 xem có mục nào bị đánh rơi:

| `finding_id_truoc` | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | `ĐÃ VÁ THẬT` | Cả ba lỗi của `F01` lượt 1 đều đã đóng triệt để bằng cùng một cơ chế đơn giản hoá hơn: (1) §2.4 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:142`) bỏ ngoại lệ `tunnelId` trống và xoá `connectToken` mọi khi `tunnelId` đổi; §2.5 bước 3–4 (`:173-174`) + §2.6 (`:191-192`) thống nhất một hàm token cho ba nơi, ở `start` lấy cả hai vế của phép so **sau `prepare_state`** (vế trước sau `prepare_state` bước 2 hoặc sau lần ghi tunnel vừa tạo, vế đĩa sau `prepare_state` bước 4), nên khi `T1 -> T2` hoặc `"" -> T2` token xoay xen cho tunnel cũ bị `prepare_state` xoá sạch và token mới luôn được ghi mà không rơi hay dính sang tunnel khác; (2) §2.3 (`:103`) chốt khi `refresh-token` phải chạy lại `start`, nó lấy danh tính `start` **trả về** làm mốc cho nơi 7 và 8 (không giữ mốc cũ và không đọc lại đĩa), dứt hẳn lỗi giả khi `tunnelId` trống hoặc `port == 0`; §2.4 (`:165-167`) cấm `refresh-token` nhận `--transport-mode` khác đĩa ngay sau khi đọc tệp (trước cả `/health` và `config.json`), đồng thời đối chiếu trực tiếp mã nền `main.rs:89,152` và `devtunnel-host.ps1:635-636,853-890` xác nhận lịch 6 giờ không truyền `-TransportMode` mà chỉ truyền `-Port` (giữ hành vi dùng `st.port` khi `> 0`); (3) §2.3 (`:100,118`) + §2.8 bước 5 (`:210`) đưa "đã có tệp hay chưa" thành phần thứ tư của danh tính (khác mọi tệp kể cả `{}`), đóng luôn góc biên `{}` xuất hiện xen giữa ở `supervise` bước 5 lẫn ở `start` và `refresh-token -> start`. |
| `F02` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | `ĐÃ VÁ THẬT` | Cả hai lỗ đột biến của `F02` lượt 1 đều đã đóng đầy đủ: (1) G15 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:412`) nay bắt buộc chạy `refresh-token --force-refresh` trên token **còn hạn hơn 12 giờ**, kiểm cả nhánh đĩa không đổi lẫn nhánh nơi khác vừa lưu token xen giữa, và có đột biến riêng `Bỏ --force-refresh` (nối thẳng §5 mục tiêu 2 `:268,277` và §6.3 `:372`); (2) G8 (`:405`) kiểm ma trận đủ 9 phép chuyển × 2 lượt (có nơi khác xoay token cũ trong lúc lệnh gọi mạng), so toàn bộ tệp với bảng §2.4 và đếm lần xin/đẩy kèm đủ 8 đột biến token (`so với token đọc lúc đầu trước prepare_state`, `lấy vế đĩa trước prepare_state`, `giữ token của tunnel cũ`, `tunnelId vừa tạo không qua prepare_state`...); §6.2 (`:317,338-351`) mở rộng G7 từ 54 lên 68 đột biến, bổ sung nhóm (b) tệp `{}`, (c) xoá tệp khi `tunnelId` trống & cổng 0, (e) `refresh-token --transport-mode` khác đĩa hai chiều trước `/health` và `config.json`, và (f) `refresh-token` chạy lại `start` khi `tunnelId` trống / cổng 0 (cả có và không `--force-refresh`) + đổi `tunnelId` ngay sau `start`. |

**Rà quy tắc và ca kiểm của r1:** Không có quy tắc hay ca kiểm hợp lệ nào của r1 bị đánh rơi. Mọi ca G1–G20 đều giữ nguyên hoặc siết chặt hơn (G2 siết nhận đúng lỗi của phần sửa và dùng thư mục chưa từng có khoá cho tệp khoá cũ; G3 thêm đột biến `làm rỗng tệp thật trước khi ghi`; G4 thêm 2 đột biến; G6 thêm `tunnelId` trống/`port == 0` khi còn chạy và `mcpPid == self_pid`; G7 tăng 54 → 68 đột biến; G8 mở rộng ma trận 9 phép chuyển + 6 hàng còn lại; G9 thêm giữ cổng đĩa; G10 thêm hạn thật 5s/65s; G11 thêm `stop` không so danh tính; G13 thêm `start` trả bản trên đĩa; G14 thêm đếm cảnh báo; G15 thêm `--force-refresh` > 12h và cảnh báo luồng token; G19 thêm hai câu tài liệu mới).

---

## Bảng lớp

Không mở `class_slug` mới. Hai lớp `khoa-va-ghi-nguyen-tu-tep-trang-thai` và `tuan-thu-trinh-bay-dac-ta` tiếp tục sạch sau khi quét lại toàn bộ. Hai lớp còn lại đã đóng trọn các lỗi P2 của lượt trước và chỉ còn hai ghi chú hoàn thiện mức **P3** (`F03`, `F04`) không làm sinh hành vi sai hay trái luật, đủ điều kiện `approve`.

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi lệnh, phép chuyển trạng thái và lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán danh tính bốn phần `(đã có tệp hay chưa, chế độ, tunnelId, cổng)` xuyên luồng/tiến trình: không đổi danh tính khi cầu nối hoặc tunnel còn chạy, không hành động (ghi, tắt, sinh, đồng bộ, đẩy) khi danh tính đĩa đã lệch, không đánh rơi token mới/PID hay ghi nhầm trạng thái cũ sang trạng thái mới, và không sinh lỗi giả hay bẫy kẹt lúc vận hành thường. | 20 | `F03` | `mo` | P3 |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`. | 9 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, không đỏ vì lý do ngoài mã, và mỗi quy tắc bắt buộc ở §2 tại từng nơi áp dụng (cùng mọi mục tiêu §5) đều có ca kèm đột biến làm đúng ca đích đỏ tất định. | 26 | `F04` | `mo` | P3 |
| `tuan-thu-trinh-bay-dac-ta` | Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): đơn vị đếm rõ ràng (L1), `write_set` kham đủ hành vi (L2), tiêu chí có phép đo làm đỏ (L3), kế thừa hình dạng đúng biên nhận tiền nhiệm (L4), số đo và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), quét tĩnh đủ năm vế (L6), không tự đặt điểm hỏi ngoài E1–E5 (L7). | 12 | — | `dong` | null |

---

## Chi tiết theo từng lớp và từng finding

### Lớp 1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Bất biến:** Mọi lệnh, phép chuyển trạng thái và lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán danh tính bốn phần `(đã có tệp hay chưa, chế độ, tunnelId, cổng)` xuyên luồng/tiến trình: không đổi danh tính khi cầu nối hoặc tunnel còn chạy, không hành động (ghi, tắt, sinh, đồng bộ, đẩy) khi danh tính đĩa đã lệch, không đánh rơi token mới/PID hay ghi nhầm trạng thái cũ sang trạng thái mới, và không sinh lỗi giả hay bẫy kẹt lúc vận hành thường.
- **Hai mươi chỗ đã quét (đặc tả + mã nền):**
  1. §2.3 định nghĩa danh tính bốn phần (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:100-105`): **SẠCH** — tách hẳn `chưa có tệp` khỏi `{}` và mọi tệp có sẵn, dùng đúng một hàm so, cập nhật mốc của `start` sau mỗi lần ghi và giao mốc `start` trả về cho `refresh-token`.
  2. §2.3 & §2.4 tác động của danh tính bốn phần và việc bỏ ngoại lệ `tunnelId` trống / cổng 0 trong vận hành thường & đường thoát từ xa (`:100,133-138,165-167`, `supervisor.rs:733,774,955,1166`, `main.rs:89,137-141,152`, `devtunnel-host.ps1:635-636,853-890,967-979,1030-1044`, `bridge.rs:234-264`): **SẠCH** — không sinh lỗi giả và không có đường kẹt từ xa:
     - Cài mới (chưa có tệp) ở cả `devtunnel` và `direct`: không có PID chạy, `start` tạo tệp và cập nhật mốc từ `(false, ...)` sang `(true, ...)` sau bước 3/4, `initial != after_step_4` nên không dùng lại cầu nối mà sinh `supervise` đúng cổng.
     - Chạy lại `start` thường ngày (cùng chế độ, `tunnelId`, cổng) hoặc nâng cấp từ bản PowerShell (`devtunnel-host.ps1` luôn ghi đủ `tunnelId != ""` và `port > 0` tại `:967-979,1030-1044`): danh tính không đổi nên không bị từ chối; cầu nối Node cũ có `engine != "rust-dkmt-hostd"` nên được thay mượt mà vẫn nhận lại `tunnelPid`.
     - Lịch 6 giờ `refresh-token`: không truyền `-TransportMode`, truyền `-Port`, luôn dùng chế độ trên đĩa và `st.port` khi `> 0`, nên không bị `config.json` hay cổng mặc định làm hỏng; khi cầu nối chết mà tunnel sống vẫn gọi lại `start` với đúng chế độ và cổng trên đĩa nên không kích hoạt từ chối.
     - Trường hợp bất thường (tệp bị sửa tay mất `tunnelId` hoặc `port == 0` trong khi cầu nối/tunnel còn chạy): bị từ chối rõ kèm cổng, hai PID và hướng dẫn chạy `stop` rồi `start` trong một script; `stop` không so danh tính (§2.7 `:200`), đặt hai PID về 0, tiến trình script từ xa tách job qua `SILENT_BREAKAWAY_OK` (`bridge.rs:260-264`), và khoá bỏ quên (nếu `stop` diệt cầu nối đúng lúc giữ khoá) tự hết hạn sau 15 giây trong hạn chờ 20 giây của `start` (§2.1 `:72`, `osutil.rs:17`).
  3. §2.3 mười hai nơi so (`:108-125`): **SẠCH** — đủ 12 nơi, hai khe ngắn giữa nơi 3→tắt và nơi 4→sinh vẫn vô hại như đã kiểm chứng.
  4. §2.4 luật từ chối ba vế (`:131-138`): **SẠCH** — vế 2 chặn `start` tạo tunnel mới khi cầu nối hoặc tunnel cũ còn chạy mà đĩa thiếu `tunnelId`; `self_pid` không tính là còn chạy.
  5. §2.4 hai luật xoá trường cũ (`:140-143`): **SẠCH** — `tunnelId` đổi ở mọi chế độ xoá `connectToken`; mọi đổi danh tính trừ `direct -> direct` xoá `url` rồi mới đặt `--public-url`.
  6. §2.4 bảng "trường × phép chuyển" 13 hàng × 5 cột (`:145-163`): **SẠCH về cơ chế, còn lưu ý diễn đạt P3 (`F03`)** — không thiếu hàng phép chuyển nào (mọi kết hợp nhiều phần được quy tắc "áp mọi hàng khớp, xoá thắng giữ" phủ đúng); riêng câu chú thích `:163` viết gộp *"Hai cột PID chỉ đổi khi trên đĩa vẫn là PID mà lệnh đã thấy"* trùm sang cả hàng `supervise` lúc khởi động (`:159`), cùng hai chi tiết diễn đạt nhỏ ở hàng 1 (`:149`) và hàng 2 (`:150`).
  7. §2.4 chọn chế độ (`:165-167`): **SẠCH**.
  8. §2.5 `start` bảy bước (`:171-179`): **SẠCH** — bước 3 tạo tunnel chạy `prepare_state` như `--tunnel-id`, bước 4 ghi một lần sau mạng, bước 5 kiểm `initial == after_step_4` trước khi dùng lại, không bao giờ tắt tunnel, bước 7 đọc lại rồi hỏi `url` / đồng bộ / chỉ đẩy khi chính mình ghi, cuối lệnh in trạng thái mới nhất trên đĩa.
  9. §2.6 một luật token cho ba nơi (`:185-194`) — dò toàn bộ thứ tự chạy xen giữa `start`, `refresh-token`, `supervise`, `stop`, luồng tunnel và luồng token: **SẠCH về hành vi chạy** (lưu ý diễn đạt nhỏ trong câu hệ quả `:192` gom vào `F03`):
     - `start` (cùng `tunnelId`) × `refresh-token` / luồng token: bên vào khoá sau thấy `disk.connect_token != token_before_mint` ⇒ giữ token của bên kia, `Refreshed = false`, không đẩy trùng, vẫn đồng bộ bản mới nhất.
     - `start` đổi `tunnelId` (`T1 -> T2` hoặc `"" -> T2`) × `refresh-token` / luồng token xoay `T1`: nếu `refresh-token` ghi `TOK_1_NEW` trước bước 4, `prepare_state` bước 4 xoá `TOK_1_NEW` về `""` (khớp `token_before_mint == ""`) ⇒ ghi `TOK_T2` cho `T2`; nếu `start` ghi bước 4 trước, `refresh-token` trượt danh tính tại nơi 7 ⇒ lỗi, không đè `TOK_T2`.
     - `start` tạo tunnel mới (`"" -> T_NEW` qua `devtunnel create`) × xoay token xen: xoay token cũ trong lúc `create` bị `prepare_state` bước 3 xoá sạch trước khi ghi `T_NEW` với `connectToken = ""`; sau bước 3, mọi bên có danh tính cũ đều bị chặn ở nơi 7, chỉ bên đọc `T_NEW` mới xoay được token cho `T_NEW`, và nếu bên ấy ghi trước bước 4 thì bước 4 giữ token hợp lệ của `T_NEW` đó mà không đẩy trùng.
     - `start` đổi cổng ở `devtunnel` (giữ `T1`) × xoay token `T1`: token đi theo tunnel không theo cổng, nên giữ token nơi khác vừa xoay là đúng.
     - `start` đổi sang `direct` (giữ `T1`) × xoay token `T1`: `prepare_state` giữ nguyên token mới nhất trên đĩa, không xin, không đẩy, không đồng bộ.
     - `refresh-token --force-refresh` (cả khoẻ lẫn không khoẻ gọi lại `start`) × luồng token: nếu không bị xen thì ghi token mới; nếu bị xen thì giữ token mới của bên kia, token cuối trên đĩa vẫn khác token đầu lệnh (đạt mục tiêu 2).
     - `stop` × `start` / `supervise` / hai luồng nền: `stop` tắt cầu nối trước, đặt `mcpPid = 0` có điều kiện, đọc lại `tunnelPid`, tắt tunnel, đặt `tunnelPid = 0` có điều kiện, không so danh tính nên luôn dừng được; hai luồng nền bị chặn ở nơi 11/12/6/7 khi danh tính đổi và tắt con vừa mở nếu `tunnelPid` hoặc danh tính đổi.
     - `supervise` khởi động × `start` / `stop`: giữ `TcpListener` thật trên `127.0.0.1:<port>` xuyên qua lần ghi `mcpPid`, chặn mọi tệp xuất hiện xen giữa (kể cả `{}`) ở nơi 10.
  10. §2.7 `stop` (`:198-200`) & §2.8 `supervise` + hai luồng nền (`:206-226`) & tương thích `#1875` (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md:62-64,119-143`): **SẠCH** (11 chỗ còn lại trong 20 chỗ gồm từng bước của §2.5, §2.6, §2.7, §2.8 và giao diện sang `#1875` đều nhất quán).

#### F03 · P3 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:149-150,159,163,192`.
- **Cơ chế hỏng cụ thể (gợi ý chỉnh diễn đạt, không làm sai hợp đồng cốt lõi):**
  1. Câu chú thích dưới bảng §2.4 (`:163`) viết *"Hai cột PID chỉ đổi khi trên đĩa vẫn là PID mà lệnh đã thấy"*, bao trùm cả hàng `supervise` lúc khởi động (`:159`, ghi `mcpPid = PID của chính nó`). Thực tế theo §2.8 bước 5 (`:210`), §2.6 (`:185-189`) và §6.3 mục `— h` (`:366,385`), `supervise` đang giữ độc quyền cổng TCP nên **luôn** ghi PID của chính nó khi danh tính khớp (nếu thi công đọc máy móc `:163` và gắn thêm điều kiện `disk.mcp_pid == seen_mcp_pid` cho `supervise`, khi `supervise` cũ ghi PID rồi thoát trong lúc `supervise` này đang chờ giữ cổng 5 giây, `supervise` thắng cổng sẽ phục vụ nhưng để lại `mcpPid` cũ đã chết trên đĩa).
  2. Hàng 1 bảng §2.4 (`:149`, `start`, danh tính không đổi) ghi cột `url` là *"giữ; trống thì hỏi"* (không ghi tiền tố `devtunnel:` như hàng 6 `:154` và hàng 7 `:155`), dù §2.5 bước 7 (`:177`) đã giới hạn việc hỏi địa chỉ ở chế độ `devtunnel`.
  3. Hàng 2 (`:150`, `luôn là token mới`) và câu hệ quả ở §2.6 (`:192`, *"Hệ quả: `tunnelId` đổi thì cả hai vế đều trống, nên token vừa xin cho tunnel mới luôn được ghi..."*) hoàn toàn chính xác với đổi qua `--tunnel-id` và với việc xoay token cũ trong lúc `devtunnel create`, nhưng ở nhánh `trống sang vừa tạo` thì bước 3 đã ghi `T_NEW` lên đĩa trước khi gọi `devtunnel token`; nếu một tiến trình khác xoay token cho chính `T_NEW` trong lúc gọi `devtunnel token`, vế đĩa ở bước 4 không còn trống và bước 4 giữ token của `T_NEW` ấy (vẫn đúng nguyên tắc §2.6 và đúng định nghĩa `"Token mới"` ở `:145`, chỉ cần ghi rõ *"xoay cho tunnel cũ"* để tránh hiểu nhầm thành bắt buộc ghi đè cả token xoay cùng `T_NEW`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:145,149-150,154-155,159,163,173-174,177,185-189,191-192,210,366,385`.
- **Đề xuất vá cả lớp (gom vào một chỗ ở §2.4 và một vế ở §2.6):**
  - Sửa `:163` thành *"Hai cột PID chỉ đổi khi trên đĩa vẫn là PID mà lệnh đã thấy, trừ `supervise` lúc khởi động (đang giữ cổng, luôn ghi PID của chính nó khi danh tính khớp)"*; thêm chữ `devtunnel:` vào ô `url` của hàng 1 (`:149`); và làm rõ ở `:192` rằng hệ quả *"cả hai vế đều trống"* áp cho các lượt đổi ở bước 4 (còn nhánh tạo tunnel ở bước 3 đã xoá token cũ ngay lúc ghi tunnel ở bước 3, sau đó bước 4 vẫn bảo vệ token do nơi khác vừa xoay cho chính tunnel mới).
- **Một ca kèm đột biến khoá cả lớp (bổ sung cho G10 nếu cần khoá thêm):**
  - *Ca:* `supervise` đọc tệp ở bước 1 thấy `mcpPid = 100` (đã chết), trong lúc giữ cổng một nơi khác đổi `mcpPid` thành `101` (cùng danh tính bốn phần) ⇒ `supervise` giữ được cổng và vẫn ghi `mcpPid = self_pid` lên đĩa.
  - *Đột biến:* thêm điều kiện `disk.mcp_pid == seen_mcp_pid` khi `supervise` ghi `mcpPid` ở bước 5 ⇒ làm ca trên đỏ tất định.

---

### Lớp 2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai` (ĐÃ SẠCH)

- **Bất biến:** Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`.
- **Chín chỗ đã quét — toàn bộ SẠCH:**
  1. §2.1 đường ghi duy nhất `update_host_state`, `FileLock` chờ 20 giây > `LOCK_STALE_AFTER` 15 giây (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:70-72`, `osutil.rs:17,26-55`): **SẠCH**.
  2. §2.1 phần sửa trả lỗi hoặc không có gì để sửa không ghi, không gọi mạng/tiến trình/chờ (`:73`): **SẠCH**.
  3. §2.1 quyền tạo tệp (`start` và `supervise` chế độ `direct`), nơi khác báo "chưa có tệp", không để lại thư mục hay tệp khoá (`:74`): **SẠCH**.
  4. §2.1 cách ghi `write_state` thống nhất cho tệp mới và cũ: tệp tạm rỗng cùng thư mục (Linux 0600) → đặt quyền trên tệp tạm → ghi & `sync_all` → `fs::rename` đè tệp thật (giữ liên kết, Windows thử lại 15 × 30 ms, lỗi xoá tệp tạm) (`:75-76`): **SẠCH**.
  5. §2.1 Windows `whoami` trước khoá một lần mỗi tiến trình, `icacls` trong khoá qua `run_with_timeout` 5 giây (`:77`, `osutil.rs:163-195`: tối đa `5s + 2s + 2s + 14×30ms ≈ 9,42s < 15s`): **SẠCH**.
  6. §2.2 đọc dưới khoá phân biệt ba kết quả (thư mục cha chưa có không tạo gì, nhận diện liên kết trỏ hỏng), dừng khi lỗi, giữ `read_host_state` cho `status` và `export-client-entry` (`:81-94`, `main.rs:146`, `supervisor.rs:996`): **SẠCH**.
  7. §2.2 thông báo lỗi có đường dẫn, dòng và cột; cấm chép thông báo `serde_json`; không chứa token, `localSecret` hay địa chỉ tunnel (`:96`): **SẠCH**.
  8. §4 & §11 xử lý `FileLock::drop` (`osutil.rs:58-62`): ghi nhận trung thực việc `FileLock` bỏ qua lỗi `remove_file` khi nhả và hậu quả chỉ là trễ ~15 giây (dưới hạn chờ 20 giây), không mất dữ liệu (`:257,483`): **SẠCH**.
  9. §6.1 vệ sinh chống đỏ oan trên Windows (`:304-311`): không nới phép đo khoá — giữ hạn chờ khoá thật trừ đúng đoạn cố ý giữ khoá (G2, G14), mỗi đồ giả một thư mục tạm duy nhất, tệp khoá cũ G2 ở thư mục chưa từng có khoá, đòi đúng lỗi thay vì nhận bừa lỗi khoá, chờ tối đa 2 giây cho khẳng định "không còn tệp nào": **SẠCH**.

---

### Lớp 3 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Bất biến:** Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, không đỏ vì lý do ngoài mã, và mỗi quy tắc bắt buộc ở §2 tại từng nơi áp dụng (cùng mọi mục tiêu §5) đều có ca kèm đột biến làm đúng ca đích đỏ tất định.
- **Hai mươi sáu chỗ đã quét (§5 bảng đột biến phá thẳng, §6.1 cô lập + chống đỏ oan, §6.2 bảng 12 nơi & 68 đột biến, §6.3 bảng 16 quy tắc & 13 lý do `a`–`m`, §6.4 G1–G20, §6.5 quét tĩnh):**
  - §5 bảng đột biến phá thẳng 5 mục tiêu (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:273-281`): **SẠCH** — cả 5 mục tiêu đều có đột biến phá thẳng và từng đột biến ấy đều xuất hiện nguyên văn trong ca đích (G1, G3, G5, G7, G8, G13, G15, G19).
  - §6.1 cô lập & không đỏ vì lý do ngoài mã (`:287-311`): **SẠCH** — phủ đủ mọi phụ thuộc ngoài của `supervisor.rs`, giữ nguyên 18 ca nền (đã tự đếm đủ **18** `#[test]` trên trọn 10 tệp Rust của crate `dkmt-hostd` tại checkout này: `supervisor.rs` 2, `http_server.rs` 1, `appconfig.rs` 2, `basics.rs` 3, `gzip.rs` 3, `netroute.rs` 5, `osutil.rs` 1, `sha256.rs` 1, `main.rs` 0, `bridge.rs` 0).
  - §6.2 bảng 12 nơi + nhóm (a)–(f) + tổng 68 đột biến (`:313-351`): **SẠCH** — đếm chính xác `12×4 + 5 (nơi 1,2,8,9,10) + 4 + 1 + 1 + 1 + 3 + 1 + 1 + 3 = 68`, lý do 7 nơi còn lại không cần đột biến thứ 5 hợp lý (đều đã có tệp thật với `port > 0` hoặc đi qua lỗi "chưa có tệp"). Góp ý nhỏ P3 ở nhóm G7(c) (`F04`).
  - §6.3 bảng 16 quy tắc × 6 nơi và 13 lý do `a`–`m` cho mọi ô "—" (`:353-392`): **SẠCH** — mọi ô "—" đều mang chữ chỉ lý do và toàn bộ 13 lý do `a`–`m` đều chính xác theo §2; dòng `:392` ánh xạ đủ các câu còn lại của §2 sang G2, G3, G6, G8, G9, G10, G11, G13, G15, G16.
  - `G1`–`G7`, `G9`–`G20` (`:398-404,406-417`): **SẠCH** — toàn bộ 10 mẫu và 10 con số nền của G18 ở §6.5 (`:421-438`) đã đối chiếu trực tiếp trên `supervisor.rs:1-1201` (trước `mod tests {` ở dòng 1202) và khớp 10/10 (`save_host_state` 9, `atomic_write_private(` 2, `read_host_state(` 8, `\bwrite_state\(` 0, `fs::rename\(` 0, `fs::write\(` 1, `\.output\(\)` 1, `\.status\(\)` 1, `run_with_timeout\(` 4, `\.check\(` 0); G19 phủ đủ từng câu tài liệu gồm cả 2 câu mới của r2.
  - `G8` (`:405`) & `G7(c)` (`:340`): **SẠCH cho mọi mục tiêu §5, còn góp ý siết phủ mức P3 (`F04`)**.

#### F04 · P3 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:143,340,405`.
- **Cơ chế hỏng cụ thể (gợi ý tăng độ chặt bộ ca, không làm lọt mục tiêu §5 hay trái L3):**
  1. §2.4 (`:143`) nêu rõ *"Xoá xong mới đặt `--public-url` nếu có"* (hành vi có sẵn của `prepare_state` tại `supervisor.rs:791-826`). Vì packet này sửa lại `prepare_state` để tính đủ bốn phần danh tính rồi mới quyết định xoá `url`, nếu người thi công đặt đoạn xoá `url` sau nhánh xử lý `--public-url`, chuyển `devtunnel -> direct --public-url https://...` sẽ bị xoá nhầm `--public-url` mà G8 (`:405`) hiện chưa truyền `--public-url` và chưa có đột biến tương ứng để bắt.
  2. Trong G8 (`:405`), cụm *"lần sau có nơi khác xoay token cũ trong lúc lệnh gọi mạng"* với nhánh `trống sang vừa tạo` nên ghi rõ điểm tiêm là lúc `devtunnel create` (vì sau bước 3, `T_NEW` đã lên đĩa và `connectToken` cũ đã bị xoá; tiêm ở `devtunnel token` là xoay token cho `T_NEW`, không phải token cũ), và với hai nhánh đích `direct` (`devtunnel sang direct`, `ở direct đổi cả tunnelId và cổng`) `start` không có lời gọi mạng `devtunnel` (tiêm trước bước 4 hoặc không áp nhánh mạng).
  3. Trong G7(c) (`:340`), ghi *"tệp bị xoá lúc `refresh-token` hỏi `/health`, khi `tunnelId` trống và cổng 0 ⇒ lỗi, không tạo tệp"*: nên nêu tường minh chạy cả hai nhánh — host không khoẻ (nơi 9, không tạo tệp) và host khoẻ với token còn hạn (nơi 8, không đồng bộ) — để khớp hiển minh với đột biến thứ 5 bắt buộc của nơi 8 tại `:317`.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:143,145,317,340,405`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:791-828`.
- **Đề xuất vá cả lớp (gom vào một chỗ trong §6.2 và §6.4):**
  - Thêm vào G8 (`:405`): truyền `--public-url` trong phép chuyển `devtunnel -> direct` (kiểm `url` bằng `--public-url` sau lệnh, kèm đột biến xoá `url` sau khi đặt `--public-url`), và ghi rõ điểm tiêm xoay token cũ cho `trống sang vừa tạo` ở bước `create`. Thêm một vế vào G7(c) (`:340`) cho nhánh host khoẻ (nơi 8, không đồng bộ).
- **Một ca kèm đột biến khoá cả lớp:**
  - *Ca:* `start --transport-mode direct --public-url https://nas.example.com` trên tệp `devtunnel` đang dừng có `url = https://old.devtunnels.ms` ⇒ đĩa cuối có `url = "https://nas.example.com"` và `allowedHosts` chứa `"nas.example.com"`; kèm nhánh G7(c) với host khoẻ và token còn hạn (nơi 8) trả lỗi và 0 lần đồng bộ.
  - *Đột biến:* chuyển `st.url.clear()` xuống sau nhánh `opts.public_url` trong `prepare_state`, và bỏ vế "đã có tệp" ở nơi 8 ⇒ cả hai đều làm ca đích đỏ tất định.

---

### Lớp 4 · `tuan-thu-trinh-bay-dac-ta` (ĐÃ SẠCH)

- **Bất biến:** Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): đơn vị đếm rõ ràng (L1), `write_set` kham đủ hành vi (L2), tiêu chí có phép đo làm đỏ (L3), kế thừa hình dạng đúng biên nhận tiền nhiệm (L4), số đo và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), quét tĩnh đủ năm vế (L6), không tự đặt điểm hỏi ngoài E1–E5 (L7).
- **Mười hai chỗ đã quét — toàn bộ SẠCH:**
  1. Ba dòng khai trần đầu tệp (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:1-3`: `ADR-0055`, `ADR-0053`, `ADR-0069`, không khai trùng `ADR-0052`): **SẠCH**.
  2. `packet_id`, `packet_issue`, `review_class: sensitive` (khớp `_tinh_lop_tu_write_set` tại `ops/lease_publish.py:55-64,383-414`, mốc đo `05:28Z 24-12-2026`), `windows: required` (`ADR-0060` M3 bước 2) (`:7-10`): **SẠCH**.
  3. §0 & §1 `nguon_cap_viec`, bảng Hiện trạng (đối chiếu khớp `supervisor.rs` và `http_server.rs`) và phần Bản thử (`:14-66`): **SẠCH**.
  4. §3 `write_set` (`:230-232`: 3 tệp chính xác, 3/6 tệp theo `ADR-0053`, kham đủ §2 và §5 mà không sửa `main.rs`, `osutil.rs`, `Cargo.toml` — đạt L2): **SẠCH**.
  5. §3 bảng dòng thêm (`:235-247`: mốc đo `07:56Z 24-12-2026`, `1688 + 11 = 1699` khớp §7, giải thích thẳng độ lệch cộng ba dòng con `630 + 1005 + 50 = 1685` so với tổng tệp `1688`): **SẠCH**.
  6. §4 `ngoai_pham_vi` (`:251-263`) & §5 `muc_tieu` (`:265-281`: 5 mục tiêu chiếu rõ vào tệp §3, kèm bảng đột biến phá thẳng từng mục tiêu): **SẠCH**.
  7. §6.5 quét tĩnh đủ năm vế L6 và đơn vị đếm L1 (`:421-438`, mốc đo `07:59Z 24-12-2026`): **SẠCH**.
  8. §7 `nang_tran` (`:444-453`): **SẠCH** về cấu trúc đủ 4 trường `ADR-0053` (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`), gắn mã E2 chờ chủ kho duyệt cùng băm (lưu ý `ADR-0069` Q3 chỉ bỏ `nang_tran` trên bốn trục của Q2, không cấm `nang_tran` cho trần kích thước `ADR-0053`). **Đánh giá lý do và mức xin nâng trần:**
     - *Lý do (`can_cu`):* hợp lý và vững về kỹ thuật. Mọi điểm ghi trong `supervisor.rs` cùng thao tác lên một tệp `dkmt-host-state.json`; tách theo nhóm lệnh sẽ để lại điểm ghi cũ không khoá đè mất dữ liệu của điểm đã sửa. Hơn sáu phần mười khối lượng thêm (`~1055/1699 ≈ 62,1%`) là bộ ca kiểm thử cô lập, đồ giả và ma trận đột biến; phần mã sản xuất chỉ khoảng `630 + 11 = 641` dòng thêm (xoá `271`, tăng ròng `~370` dòng trên 2 tệp Rust) cộng `~25` dòng tài liệu. Phần tăng `+225` dòng so với r1 (`1699 - 1474`) gần như toàn bộ là ca kiểm thử (`209` dòng ca, chỉ `16` dòng mã).
     - *Mức xin (`tran_moi`: 3 tệp, 1820 dòng thêm):* bám sát số đo bản thử (`1699 + 25 = 1724`) với khoảng đệm gọn `~96` dòng (`~5,6%`) cho sửa lúc review mã/Windows, đồng thời giữ số tệp chặt ở `3/6`. Đánh đổi chủ kho cần cân nhắc khi duyệt E2: `1820` dòng thêm gấp `~4,04` lần trần 450 dòng của `ADR-0053` cho packet `sensitive`, nên phiên review mã sẽ dài hơn đáng kể (dù quá nửa là mã test cô lập).
  9. §8 `luat_dung` (`:455-459`) & §9 `pham_vi_e` (`:461-463`): **SẠCH** (đạt `soan-spec` L7, `ADR-0067`, `ADR-0069`).
  10. §10 `hinh_dang_ke_thua` (`:465-476`): **SẠCH** — đối chiếu trực tiếp 3 biên nhận `ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/dac_ta-{1,2,3}.json` và biên nhận lượt 1 `ops/specs/dkmt-hostd-ghi-trang-thai-2/review/verdict_lop/dac_ta-1.json`: số lượt packet cũ (`3, 3, 2, 2`), số tính ở đây (`2, 2, 2, 2`) và số lượt ở packet này (`1, 1, 0, 0`) khớp chính xác `ADR-0069` Q3 mục 2 (`docs/adr/0069-dung-som-vong-va.md:62-66`) và `soan-spec` L4.
  11. §11 lời khai về ca G2 (`:482-483` cùng `:63,257,304-311`): **SẠCH — trung thực và đủ để người thi công xử lý.**
      - *Trung thực:* khai thẳng một lần G2 đỏ kèm trên DESKTOP không rõ nguyên nhân vì dòng lỗi không giữ được; tách rõ hai giả thuyết chưa được chứng minh; báo thẳng kết quả ép lại `ep-g2-r1.exe` và `ep-g2-r2.exe` đều `0/50`, `0/50`, `0/4`, `0/50` (không tái hiện được) và kết luận trung thực *"nguyên nhân vẫn mở"* thay vì khẳng định đã triệt tiêu; đồng thời phân tích đúng hành vi `FileLock::drop` tại `osutil.rs:58-62` (bỏ qua lỗi `remove_file`, hậu quả là chậm ~15 giây chứ không mất dữ liệu vì hạn chờ 20 giây).
      - *Đủ để người thi công xử lý:* §6.1 (`:304-311`) đặt năm quy tắc cụ thể cho bộ ca Windows (thư mục tạm duy nhất không tái dùng, không tạo lại tên vừa xoá ngoài `FileLock`, tệp khoá cũ G2 trong thư mục chưa từng có khoá, dùng hạn chờ khoá thật 20 giây cho mọi chỗ không cố ý giữ khoá, đòi đúng lỗi cụ thể, chờ tối đa 2 giây khi kiểm sạch thư mục), nên người thi công biết chính xác cách viết G2 và nếu G2 đỏ lần nào trên Windows thì lệnh khẳng định lỗi cụ thể sẽ in nguyên mã lỗi OS để chẩn đoán theo PROTOCOL §10.2.3.
  12. §11 đo 6 vị trí cổng §20 (`:485`): **SẠCH** — ghi nguyên văn lệnh, ref `d6177c9`, mốc đo `05:28Z 24-12-2026` và đủ 6 vị trí cổng (đạt L5, L6(e)).

---

## Đã kiểm và sạch

- **Đóng thật cả hai finding P2 của lượt 1 (`F01`, `F02`)** và xác nhận không đánh rơi quy tắc hay ca kiểm nào của r1.
- **Hai lớp `khoa-va-ghi-nguyen-tu-tep-trang-thai` và `tuan-thu-trinh-bay-dac-ta` giữ sạch trọn vẹn** sau khi rà lại toàn bộ thay đổi của r2.
- **Danh tính bốn phần và việc bỏ ngoại lệ `tunnelId` trống / cổng 0 (§2.3, §2.4):** không gây lỗi giả trong vận hành thường (cài mới, khởi động lại, nâng cấp từ PowerShell, lịch 6 giờ `refresh-token`) và không tạo bẫy kẹt cho người dùng từ xa (`stop` không so danh tính, script một lệnh `stop; start` tách job qua `SILENT_BREAKAWAY_OK` ở `bridge.rs:260-264`, khoá bỏ quên tự vượt sau 15 giây trong hạn chờ 20 giây).
- **Một luật token chung cho ba nơi (§2.6):** đã dò toàn bộ thứ tự chạy xen của `start`, `refresh-token`, `supervise`, `stop`, luồng tunnel và luồng token; không có đường nào ghi đè mất token mới, đưa token tunnel cũ sang tunnel mới, làm rơi `tunnelPid` hay đè `url`.
- **Độ phủ nghiệm thu §5–§6:** 5/5 mục tiêu §5 có đột biến phá thẳng; 68/68 đột biến G7 cộng khớp; 13/13 lý do ô "—" ở §6.3 chính xác; 10/10 mẫu và số nền G18 ở §6.5 khớp chính xác `supervisor.rs:1-1201`; 18/18 ca nền của crate `dkmt-hostd` ở G20 khớp đếm trực tiếp trên cả 10 tệp Rust của checkout này.
- **Tương thích hoàn toàn với packet kế tiếp `#1875`** (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md`) cùng đánh giá đầy đủ §7 `nang_tran` và §11 ca G2.

---

## Không đo được

1. **Bản thử nêu ở §1 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:53-64`), số liệu rút từ bản thử ở §3 (`:235-247`), cột "Sau" ở §6.5 (`:425-436`), §7 (`:449`) và hai tệp ép G2 `ep-g2-r1.exe` / `ep-g2-r2.exe` ở §11 (`:482`):** nằm ngoài kho, reviewer không đọc được nên chỉ ghi nhận là lời khai của người soạn (`35/35` ca Linux, `194` đột biến, `36/36` ca DESKTOP gồm G16, `git diff --numstat` 1699 dòng, SHA-256 `6001d1de…`, các tỷ lệ `0/47`, `0/16`, `0/50`, `0/4`, `30/30`, `0/30`, `64 ms`), không coi là bằng chứng xác minh độc lập.
2. **Băm SHA-256 đặc tả và các phép kiểm Git:** do ràng buộc chỉ đọc không chạy lệnh terminal, reviewer không tự tính `sha256sum` của `ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md`, không tự xác minh `HEAD == 1cc904f2c9353b75ed10ed2e8684f14322f46804`, không chạy ba phép kiểm OID land `first-parent origin/master` cho `ADR-0055` và `ADR-0053`, không xác minh quan hệ tổ tiên của `d6177c9`/`7610975` hay trạng thái PR `#1863` và Issue `#1874`.
3. **Đếm `cargo|dkmt` trên sáu tệp cổng ở §11 (`:485`):** không chạy lệnh `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'` và chưa đọc trọn cả 6 tệp cổng (chỉ đọc 450 dòng đầu `ops/lease_publish.py`).
4. **Liệt kê toàn cây `.agents/skills/dieu-khien-may-tinh/` và chạy kiểm thử thực tế:** chỉ đọc trực tiếp các tệp mã nguồn và tài liệu trong phạm vi review, không chạy `cargo test` và không đo thực địa trên DESKTOP (`whoami` 29 ms, `icacls` 26 ms) hay ASUS.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-2",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "5c0206d94c073454971f8914eb18ac263c02db18104b8e2b916541d44e016679",
  "luc": "2026-12-24T08:18:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F03",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [
        "F03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": [
        "F04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:100-105,118,131-167,173-174,191-192,210; supervisor.rs:955; main.rs:89,152; devtunnel-host.ps1:635-636,853-890: một luật token lấy cả hai vế sau prepare_state ở start bước 4 đóng lỗi dính/rơi token khi đổi tunnelId; refresh-token lấy danh tính start trả về làm mốc cho nơi 7/8 và báo lỗi ngay khi --transport-mode khác đĩa trước /health và config.json; danh tính bốn phần gồm đã có tệp hay chưa đóng luôn góc biên tệp {} xuất hiện xen giữa ở supervise, start và refresh-token."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md:268,277,317,338-351,372,405,412: G15 bổ sung bắt buộc chạy refresh-token --force-refresh trên token còn hạn > 12 giờ kèm đột biến bỏ --force-refresh; G8 kiểm đủ ma trận 9 phép chuyển × 2 lượt (có nơi khác xoay token cũ trong lúc gọi mạng) cùng 8 đột biến token; G7 mở rộng từ 54 lên 68 đột biến phủ đủ nhóm (b) tệp {}, (c) xoá tệp khi tunnelId trống/cổng 0, (e) refresh-token --transport-mode khác đĩa trước /health và config.json, và (f) refresh-token chạy lại start kèm đổi tunnelId ngay sau start."
    }
  ]
}
```

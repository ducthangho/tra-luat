VERDICT: changes_requested

## Thông tin phiên review

- **Đối tượng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md` (Issue `#1874`, `packet_id`: `dkmt-hostd-ghi-trang-thai-2`, review đặc tả lượt 1).
- **Băm SHA-256 đặc tả (như được giao; reviewer chỉ đọc, không chạy lệnh terminal nên không tự tính băm):** `014f174952e3a9333dd0157f91e2e0f230accc90db1dca07d78526683f5fa7c0`.
- **Commit kho làm việc (như được giao; reviewer không chạy git để tự kiểm):** `5a97aa6642a4a335711571ab3410029517c5798b`.
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc trong cây kho được giao, không chạy lệnh terminal, không ghi hay sửa tệp).

---

## ĐỐI CHIẾU PACKET CŨ

Đối chiếu hai finding mở ở lượt cuối của packet tiền nhiệm `dkmt-hostd-ghi-trang-thai` (`ops/specs/dkmt-hostd-ghi-trang-thai-r3.md` và `ops/specs/dkmt-hostd-ghi-trang-thai/review/r3-l3/VERDICT.md`), đồng thời rà các bản cũ (`ops/specs/dkmt-hostd-ghi-trang-thai-r1.md`, `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md`) xem có quy tắc hay ca kiểm nào bị đánh rơi:

| Finding cũ (`#1871` r3-l3) | `class_slug` | Trạng thái | Bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | **Đóng 3 vế cũ, nhưng sinh lỗi mới** | Cả ba vế hỏng của r3 đã đóng thật: (1) §2.3 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:82-101`) định nghĩa danh tính gồm cả ba `(chế độ, tunnelId, cổng)` với một hàm so tại 12 nơi, chặn trượt `devtunnel` ↔ `direct` ở `start` bước 3 (nơi 1) và bước 4 (nơi 2) cùng bước 5/7; (2) §2.8 (`:164-169`) cấm `supervise` đổi danh tính khi đã có tệp và so danh tính ở nơi 10, đóng trường hợp tệp thật (`port > 0` hoặc `direct`) xuất hiện xen giữa; (3) §2.1 (`:62`) và §2.7 (`:156`) chốt nhất quán `stop` khi chưa có tệp giữ nguyên hành vi trả thành công JSON với cổng dòng lệnh mà không tạo thư mục/tệp/khoá. Tuy nhiên thiết kế mới lại mở ra hai lỗi trong cùng lớp (`F01` của packet này): (a) §2.5 bước 4 + §2.6 (`:133,146,150`) áp nguyên CAS *"token trên đĩa vẫn đúng bằng token thấy trước khi xin ... giữ token ấy"* cho `start` ngay cả khi `start` đổi `tunnelId` (`T1` → `T2`), khiến một lượt `refresh-token` của `T1` xen vào giữa bước 1 và bước 4 làm `start` giữ nhầm token của `T1` hoặc để `connectToken` rỗng cho `T2`; (b) §2.3 (`:84,96-98`) + §2.4 (`:126`) để `refresh-token` giữ mốc danh tính đầu lệnh mà không cập nhật sau khi gọi `start` (gây lỗi giả "nơi khác vừa đổi" ở nơi 7/8 khi tệp có `tunnelId` trống hoặc `port == 0`), đồng thời vẫn cho `refresh-token` nhận cờ `--transport-mode` ưu tiên hơn đĩa mà không cấm đổi chế độ như `supervise`. |
| `F06` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | **Đóng 4 vế cũ, nhưng đóng hờ / còn lỗ mới** | Cả bốn lỗ của r3 đã được vá: (1) điều kiện danh tính của `refresh-token` ghi token nay nằm ở §6.2 hàng "7, `refresh-token`" (`:267`) và 4 đột biến nơi 7; (2) đặt `mcpPid = 0` có điều kiện ở `start` bước 5 nay nằm ở G11 (`:309`); (3) điều kiện ghi `url` ở luồng tunnel bước 4 nay nằm ở §6.2 hàng "6, luồng tunnel" (`:266`) và G13 (`:311`); (4) mâu thuẫn G4 với `stop` đã gỡ bằng định nghĩa "Lời gọi" ở §6.1 (`:250`) loại trừ `probe_local_health`/`local_hostname`/`is_ours`, G4 (`:302`) kiểm đủ cả `supervise` `direct` tạo tệp lẫn thư mục cha đã có/chưa có, G5 (`:303`) thêm cột, G6 (`:304`) thêm cổng + 2 PID, G15/G17 (`:313,315`) kiểm đồng bộ khi không xoay. Tuy nhiên vẫn còn hai lỗ đột biến (`F02` của packet này): (a) **đánh rơi ca `--force-refresh` trên token còn hạn (`> 12h`)** (từng có ở mục đích `r2` G3(a) và được §5 mục tiêu 2 `:226` cam kết): G15 (`:313`) không bắt buộc chạy `refresh-token --force-refresh` với token còn hạn `> 12h` và không có đột biến bỏ cờ `--force-refresh`, nên đột biến xoá `force ||` tại `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:972` vẫn giữ trọn G1–G20 xanh; (b) thiếu ca và đột biến khoá hai nhánh của `F01` (`start` đổi `tunnelId` gặp xoay token tunnel cũ xen giữa; `refresh-token` gọi `start` với `tunnelId` trống/`port == 0` và `refresh-token` nhận `--transport-mode` khác đĩa). |

Các quy tắc và ca kiểm còn lại của `r1`–`r3` (G1–G3, G5–G6, G8–G14, G16–G20) đều đã được giữ nguyên hoặc siết chặt hơn; không có quy tắc hợp lệ nào khác bị đánh rơi.

---

## Bảng lớp

Không mở `class_slug` mới: cả hai finding còn mở đều thuộc đúng hai lớp kế thừa tương ứng (`dieu-kien-ghi-truong-va-chuyen-trang-thai` và `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`). Hai lớp còn lại (`khoa-va-ghi-nguyen-tu-tep-trang-thai` và `tuan-thu-trinh-bay-dac-ta`) sạch ở lượt này.

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi lệnh, phép chuyển trạng thái và lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán danh tính host `(chế độ, tunnelId, cổng)` xuyên luồng/tiến trình: không đổi danh tính khi cầu nối hoặc tunnel còn chạy, không hành động (ghi, tắt, sinh, đồng bộ, đẩy) khi danh tính đĩa đã lệch, không đánh rơi token mới/PID hay ghi nhầm trạng thái cũ sang trạng thái mới, và không sinh lỗi giả lúc vận hành thường. | 16 | `F01` | `mo` | P2 |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`. | 8 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, và mỗi quy tắc bắt buộc ở §2 tại từng nơi áp dụng đều có ca kèm đột biến làm đúng ca đích đỏ tất định. | 24 | `F02` | `mo` | P2 |
| `tuan-thu-trinh-bay-dac-ta` | Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): đơn vị đếm rõ ràng (L1), `write_set` kham đủ hành vi (L2), kế thừa hình dạng đúng biên nhận tiền nhiệm (L4), số đo và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), quét tĩnh đủ năm vế (L6), không tự đặt điểm hỏi ngoài E1–E5 (L7). | 11 | — | `dong` | null |

---

## Chi tiết theo từng lớp và từng finding

### Lớp 1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Bất biến:** Mọi lệnh, phép chuyển trạng thái và lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán danh tính host `(chế độ, tunnelId, cổng)` xuyên luồng/tiến trình: không đổi danh tính khi cầu nối hoặc tunnel còn chạy, không hành động (ghi, tắt, sinh, đồng bộ, đẩy) khi danh tính đĩa đã lệch, không đánh rơi token mới/PID hay ghi nhầm trạng thái cũ sang trạng thái mới, và không sinh lỗi giả lúc vận hành thường.
- **Mười sáu chỗ đã quét (đặc tả + mã nền):**
  1. §2.3 định nghĩa danh tính & mặc định chưa có tệp (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:82-86`): **VỠ một phần** — `refresh-token` không cập nhật mốc sau khi gọi `start`, và mặc định `None == (devtunnel, "", 0)` mở góc biên nhỏ ở `supervise` bước 5 nếu tệp `{}` xuất hiện xen giữa (`F01`).
  2. §2.3 nơi 1 (`start` ghi `tunnelId` mới, `:90,132`): **SẠCH** — so trọn bộ ba trong khoá, chạy lại `prepare_state`, lỗi vì bất kỳ lý do nào cũng cảnh báo tên tunnel thừa ra stderr.
  3. §2.3 nơi 2 (`start` bước 4 ghi chính, `:91,133`) + §2.6 (`:146,150`): **VỠ** — CAS `connectToken` so `token trên đĩa` với `token thấy trước khi xin` xung đột với việc `prepare_state` xoá `connectToken` khi `start` đổi `tunnelId` (`F01`).
  4. §2.3 nơi 3 & 4 (`start` bước 5 trước tắt & xoá `mcpPid` trước sinh, `:92-93,103-106,134`) + `supervisor.rs:850-872`: **SẠCH** — `reusable` đòi `initial == after_step_4`, tắt đúng PID của lần ghi bước 4, hai khe giữa 3→tắt và 4→sinh được che bởi §2.4 và §2.8; `start` không bao giờ tắt tunnel.
  5. §2.3 nơi 5 & 6 (`start` bước 7 & luồng tunnel ghi `url`, `:94-95,136,147,181`): **SẠCH** — điều kiện `url` rỗng và địa chỉ mới không rỗng nằm trong khoá cùng phép so nơi 6, nên kể cả khi `resolve_port_url` trả rỗng vẫn qua nơi 6 và lấy bản mới nhất để đồng bộ/đẩy.
  6. §2.3 nơi 7 & 8 (`refresh-token` và luồng token ghi token / đồng bộ không xoay, `:96-97,146,150-152,183`): **VỠ một phần** ở nhánh `refresh-token` đi qua `start` (`F01`); sạch ở nhánh `refresh-token` khoẻ và luồng token.
  7. §2.3 nơi 9 (`refresh-token` gọi `start`, `:98,130`): **SẠCH** cho phát hiện lệch giữa lúc đọc của `refresh-token` và lúc đọc của `start`; phần hậu điều sau khi `start` trả về **VỠ** (`F01`).
  8. §2.3 nơi 10 (`supervise` ghi `mcpPid`, `:99,164-169`): **SẠCH** cho mọi tệp do lệnh tạo ra (`port > 0` hoặc `direct`); ghi chú củng cố bước 5 chạy lại kiểm bước 3 để đóng cả tệp `{}` `port == 0` xuất hiện xen giữa (`F01`).
  9. §2.3 nơi 11 & 12 (hai luồng nền đầu vòng và ghi `tunnelPid`, `:100-101,148,175-183`): **SẠCH** — không giữ bản trạng thái trong bộ nhớ, kiểm trước mở và trong khoá sau mở, lệch danh tính hoặc lệch `tunnelPid` đều tắt đúng con vừa mở và không gọi `show`, lỗi ghi thử lại mỗi giây khi con còn sống.
  10. §2.4 luật từ chối (`:112-116`) + đường thoát từ xa (`bridge.rs:260-264` `SILENT_BREAKAWAY_OK`, `devtunnel-host.ps1:853-890`): **SẠCH** — không chặn nhầm `start` vận hành thường (cùng danh tính), không chặn `refresh-token`/lịch 6 giờ (dùng `st.port` và chế độ đĩa), đường script một lệnh `stop; start` sống sót qua `stop` trên Windows nhờ `SILENT_BREAKAWAY_OK` và tự vượt khoá bỏ quên nhờ hạn chờ khoá 20s > 15s.
  11. §2.4 xoá trường cũ & `localSecret` (`:118-124`): **SẠCH** — cả ba luật xoá hợp nhau không mâu thuẫn (`tunnelId` đổi ở `direct` giữ `url`, xoá `connectToken`; đổi chế độ xoá `url` trước `--public-url`; `localSecret` chỉ điền khi trống).
  12. §2.4 chọn chế độ (`:126`) + `main.rs:36,89,152` + `devtunnel-host.ps1:636` + `supervisor.rs:951-967`: **VỠ** — giữ *"chỉ dùng cờ rồi đĩa"* cho `refresh-token` mà không cấm đổi chế độ như `supervise`, vừa tự mâu thuẫn với câu kế tiếp (*"truyền rõ chế độ và cổng đang có"*) vừa phá luật *"chỉ `start` được đổi"* (`F01`).
  13. §2.5 `start` tổng thể (`:130-138`): **SẠCH** ngoài phần CAS bước 4 ở mục 3.
  14. §2.6 đồng bộ cấu hình máy khách & đẩy đám mây (`:151-152`, `supervisor.rs:561-615`, `dkmt-cloud-creds.py:117-125`): **SẠCH** — đồng bộ luôn dùng bản mới nhất và bỏ qua `direct`/`url` trống/token trống; chỉ đẩy khi chính lệnh/luồng này ghi token thành công.
  15. §2.7 `stop` (`:156-158`, `supervisor.rs:936-945`): **SẠCH** — chưa có tệp trả thành công JSON với cổng dòng lệnh, không tạo gì; có tệp tắt cầu nối → đặt `mcpPid = 0` có điều kiện → lấy `tunnelPid` từ bản vừa đọc lại → tắt tunnel → đặt `tunnelPid = 0` có điều kiện; không so danh tính để luôn dừng được host.
  16. §2.8 `supervise` giữ cổng thật (`:164-171`, `http_server.rs:593-605`, `main.rs:144,233`): **SẠCH** — giữ `TcpListener` thật trên `127.0.0.1:<port>` xuyên qua lần ghi `mcpPid` và truyền thẳng vào `http_server`, loại hẳn khe TOCTOU đè `mcpPid`; giữ chữ ký `run_bridge_http_server` nên `main.rs` không đổi.

#### F01 · P2 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:84,96-98,126,133,146,150,168`.
- **Cơ chế hỏng cụ thể:**
  1. **CAS `connectToken` ở `start` bước 4 (§2.5 + §2.6) làm rơi token mới hoặc ghi token tunnel cũ vào tunnel mới khi `start` đổi `tunnelId` (`T1` → `T2`):**
     - Xét đúng quy trình được khuyến nghị tại §2.4 (`:116`) chạy xen với một lượt `refresh-token` đang gọi mạng:
       1. Host đang chạy `(devtunnel, "T1", 18765)` với `mcpPid = 100`, `tunnelPid = 101`, `connectToken = "TOK_1"`. Lệnh `refresh-token` (hoặc lịch 6 giờ) đã qua `/health`, khoá danh tính `(devtunnel, "T1", 18765)` và đang chạy `devtunnel token T1` chậm.
       2. Người dùng chạy script `stop` rồi `start --tunnel-id T2 --port 18765`. `stop` tắt `100` và `101`, đặt hai PID về 0; đĩa vẫn có danh tính `(devtunnel, "T1", 18765)` và `connectToken = "TOK_1"`.
       3. `start --tunnel-id T2` đọc đĩa ở bước 1 (`TOK_1`), qua `prepare_state` bước 2 (đổi `tunnelId = "T2"`, xoá `connectToken = ""`, `url = ""`), vào bước 3 xin `TOK_T2` cho `T2`.
       4. Trong lúc bước 3 chạy, `refresh-token` từ bước 1 xong `devtunnel token T1` → nhận `TOK_1_NEW`, vào khoá nơi 7: danh tính trên đĩa vẫn là `(devtunnel, "T1", 18765)` và `connectToken` vẫn là `TOK_1` ⇒ ghi thành công `TOK_1_NEW` lên đĩa.
       5. `start --tunnel-id T2` vào khoá bước 4 (`:133`): nơi 2 khớp `(devtunnel, "T1", 18765)`; `prepare_state` đặt `tunnelId = "T2"` và xoá `connectToken = ""`. Lúc này xét đúng chữ §2.6 (`:146,150`): *"token trên đĩa vẫn đúng bằng token thấy trước khi xin ... không đạt thì giữ giá trị trên đĩa, không phải lỗi ... Token trên đĩa đã khác nghĩa là nơi khác vừa xoay xong, nên giữ token ấy"*. Token trên đĩa trước `prepare_state` là `TOK_1_NEW` ≠ `TOK_1` (và cũng ≠ `""` nếu so với kết quả sau `prepare_state` bước 2). Làm đúng chữ §2.6 sẽ dẫn tới một trong hai lỗi:
          - giữ nguyên `TOK_1_NEW` trên đĩa ⇒ **ghi token của tunnel cũ `T1` vào trạng thái của tunnel mới `T2`** (phá mục tiêu 4);
          - không ghi `TOK_T2` (để nguyên `connectToken = ""` do `prepare_state` xoá) ⇒ **mất token vừa xin cho `T2`**, khởi động host với `connectToken` rỗng, bỏ qua đồng bộ và đẩy cloud (phá mục tiêu 2).
     - Ngay cả khi không có tranh chấp, diễn đạt *"token trên đĩa vẫn đúng bằng token thấy trước khi xin"* ở `:146` còn nhập nhằng tại bước 4 khi đổi `tunnelId` (so `disk.connect_token` `"TOK_1"` với `planned.connect_token` `""` sẽ luôn sai và không ghi `TOK_T2`).
  2. **`refresh-token` tự sinh lỗi danh tính giả sau khi gọi `start`, và mâu thuẫn về cờ `--transport-mode` (§2.3, §2.4):**
     - **Lỗi giả sau khi gọi `start`:** §2.3 (`:84`) chỉ cho `start` cập nhật mốc danh tính sau mỗi lần ghi thành công. Khi tệp trạng thái đã tồn tại nhưng `tunnelId` còn trống hoặc `port == 0` (JSON hợp lệ nhờ `#[serde(default)]` ở `supervisor.rs:36`, và chính `supervisor.rs:951` hỗ trợ `if st.port > 0 { st.port } else { opts.port }`), host chưa khoẻ nên `refresh-token` chốt mốc `(devtunnel, "", 18765)` (hoặc `(devtunnel, "T1", 0)`), gọi `start` qua nơi 9 (`:98`). `start` qua nơi 9, tạo `tunnelId = "T1"` (hoặc gán `port = 18765`), ghi `(devtunnel, "T1", 18765)` và trả `Ok`. Khi quay lại `refresh-token`, lệnh vẫn giữ mốc ban đầu chưa cập nhật ⇒ nơi 8 (đọc lại trước đồng bộ, `:97`) hoặc nơi 7 (khi `--force-refresh`, `:96`) **luôn trả lỗi giả** *"nơi khác vừa đổi tunnel, cổng hoặc chế độ"* dù chính `start` do nó gọi vừa hoàn tất.
     - **Mâu thuẫn cờ `--transport-mode` trên `refresh-token`:** §2.4 (`:126`) viết *"Khi đã có tệp trạng thái, `refresh-token` và `supervise` chỉ dùng cờ rồi đĩa, không theo `config.json`"*, trong khi `main.rs:89,152` và `devtunnel-host.ps1:636` truyền `--transport-mode` vào `cmd_refresh_token` mà không có luật nào cấm đổi chế độ (khác với `supervise` có bước 3 ở §2.8 `:166`). Nếu đĩa là `devtunnel` đang khoẻ mà truyền `--transport-mode direct`, `refresh-token` đặt `direct = true`, bỏ qua xoay token lẫn nơi 7/8 và in `"TransportMode": "direct"` sai với trạng thái chạy; nếu đĩa là `direct` đang dừng mà truyền `--transport-mode devtunnel`, truyền cờ sang `start` sẽ làm `refresh-token` đổi chế độ (trái `:84`) rồi lập tức lỗi giả ở nơi 7/8 vì lệch mốc ban đầu, còn truyền chế độ đĩa (`direct`) sang `start` theo câu *"truyền rõ chế độ và cổng đang có"* thì `start` bật `direct` trong khi `refresh-token` chạy nhánh devtunnel!
  3. *(Góc biên cùng cơ chế ở `supervise` bước 5, `:168`):* khi lúc đầu chưa có tệp (mốc mặc định `(devtunnel, "", 0)` theo `:82`) với `config.json = direct` (`exe = None`), nếu một tệp `{}` có đúng danh tính mặc định `(devtunnel, "", 0)` xuất hiện trên đĩa trước bước 5 thì nơi 10 (`:99`) khớp; bước 5 chỉ ghi *"so danh tính, chạy `prepare_state`, ghi `mcpPid`"* mà chưa nêu lại luật cấm đổi danh tính của bước 3 (`:166`) nên có thể ghi `mcpPid` vào tệp `devtunnel` mà không sinh hai luồng nền.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:82,84,96-99,120-121,126,130-133,146,150,166,168`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:36-57,947-989`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/main.rs:36,89,152`; `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1:636`.
- **Đề xuất vá cả lớp (gom vào một chỗ ở §2.3–§2.6 và một vế ở §2.8):**
  1. Ở §2.5 bước 4 (`:133`) và §2.6 (`:146,150`): chốt rõ điều kiện `connectToken` ở `start` bước 4 xét **sau `prepare_state`** so với token sau `prepare_state` bước 2 (tức: khi `tunnelId` giữ nguyên thì giữ đúng CAS như hiện viết; khi `start` đổi `tunnelId` thì `prepare_state` đã xoá token của tunnel cũ nên luôn ghi token vừa xin cho `tunnelId` mới, không giữ token xoay xen của tunnel cũ).
  2. Ở §2.3 (`:84,98`) và §2.4 (`:126`): chốt hai quy tắc cho `refresh-token`: (a) khi đã có tệp trạng thái mà cờ `--transport-mode` được truyền khác với chế độ trên đĩa thì báo lỗi ngay như `supervise` (*"chỉ `start` được đổi chế độ"*); (b) khi `refresh-token` phải gọi lại `start` và `start` thành công, `refresh-token` lấy danh tính cuối cùng mà `start` vừa hoàn tất làm mốc mới cho nơi 7 và nơi 8 (không làm mất khả năng phát hiện thay đổi xảy ra *sau* khi `start` kết thúc).
  3. Ở §2.8 bước 5 (`:168`): nêu rõ chạy lại đúng luật cấm đổi danh tính trên tệp đã có của bước 3 trong khoá (tức chỉ tạo mới khi tệp vẫn chưa tồn tại).
- **Một ca kèm đột biến khoá cả lớp 1:**
  - *Ca chuyển trạng thái xen kẽ (`start` đổi `tunnelId` + `refresh-token` + `supervise`):* (a) Đĩa dừng ở `(devtunnel, T1, 18765)` với `TOK_1`; gọi `start --tunnel-id T2`, trong hàm `devtunnel token` giả cho `T2`, ghi xen `TOK_1_NEW` lên đĩa (giữ nguyên `(devtunnel, T1, 18765)`) ⇒ `start` thành công, đĩa có `tunnelId = T2` và `connectToken = TOK_T2` (không phải `TOK_1_NEW`, không rỗng), đồng bộ `TOK_T2`, đẩy đám mây 1 lần; (b) tệp tồn tại với `tunnelId = ""` (và trường hợp riêng `port = 0`), host chưa khoẻ ⇒ `refresh-token` (cả có và không `--force-refresh`) thành công, đĩa có `tunnelId`/`port` đầy đủ, không trả lỗi giả; lặp lại nhưng nơi khác đổi danh tính đĩa *sau* khi `start` xong ⇒ bị bắt ở nơi 7/8; (c) tệp tồn tại ở `devtunnel` (đang khoẻ) và ở `direct` (đã dừng), gọi `refresh-token --transport-mode <chế độ ngược>` ⇒ lỗi ngay, byte không đổi, 0 lời gọi; (d) `supervise` không truyền cờ với `config.json = direct`, ban đầu chưa có tệp, lúc giữ cổng có tệp `{}` xuất hiện trên đĩa ⇒ lỗi, không ghi `mcpPid`.
  - *Đột biến khoá cả lớp:* so CAS trên `disk.connect_token` trước `prepare_state` tại `start` bước 4; không cập nhật mốc danh tính của `refresh-token` sau `start`; cho `refresh-token` nhận cờ `--transport-mode` khác đĩa; bỏ kiểm bước 3 ở `supervise` bước 5 — mọi đột biến đều làm đúng phép so đích của ca này đỏ tất định.

---

### Lớp 2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai` (ĐÃ SẠCH)

- **Bất biến:** Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`.
- **Tám chỗ đã quét — toàn bộ SẠCH:**
  1. §2.1 đường ghi duy nhất `update_host_state` và `FileLock` chờ 20 giây > `LOCK_STALE_AFTER` 15 giây (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:59-60`, `osutil.rs:17,26-55`): **SẠCH**.
  2. §2.1 phần sửa trả lỗi hoặc không đổi không ghi, chỉ được xem PID (`:61`, `supervisor.rs:451-492`): **SẠCH**.
  3. §2.1 quyền tạo tệp (`start` và `supervise` ở `direct`), nơi khác trả lỗi "chưa có tệp" và không để lại thư mục hay tệp khoá (`:62`, `osutil.rs:60-64`): **SẠCH**.
  4. §2.1 một cách ghi `write_state` cho tệp mới và tệp cũ: tệp tạm rỗng cùng thư mục (Linux 0600) → đặt quyền trên tệp tạm 0 byte → ghi và `sync_all` → `fs::rename` đè lên đích (giữ liên kết, Windows thử lại 15 × 30 ms, lỗi thì xoá tệp tạm); tự chữa quyền sai trên mọi lần ghi (`:63-64`): **SẠCH**.
  5. §2.1 Windows `whoami` chạy trước khoá một lần mỗi tiến trình, `icacls` chạy trong khoá qua `run_with_timeout` 5 giây (`:65`, `osutil.rs:163-195`: 5s + 2s + 2s + ~0,42s ≈ 9,5s < 15s): **SẠCH**.
  6. §2.2 đọc dưới khoá phân biệt ba kết quả (thư mục cha chưa có không tạo gì; kiểm liên kết trỏ hỏng), dừng khi lỗi, giữ `read_host_state` cũ cho `status` và `export-client-entry` (`:69-76`, `main.rs:146`, `supervisor.rs:995`): **SẠCH**.
  7. §2.2 thông báo lỗi có đường dẫn, dòng và cột; cấm chép `serde_json::Error`; không chứa token, `localSecret`, địa chỉ tunnel (`:78`): **SẠCH**.
  8. §4 các giới hạn khoá khai thẳng (khoá theo chuỗi đường dẫn, không sửa `FileLock`, chấp nhận chờ ~15 giây nếu `stop` tắt cầu nối lúc đang giữ khoá, `:215-217`): **SẠCH**.

---

### Lớp 3 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Bất biến:** Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, và mỗi quy tắc bắt buộc ở §2 tại từng nơi áp dụng đều có ca kèm đột biến làm đúng ca đích đỏ tất định.
- **Hai mươi bốn chỗ đã quét (§6.1 cô lập, §6.2 bảng 12 nơi, §6.3 bảng quy tắc, §6.4 G1–G20, §6.5 quét tĩnh):**
  - §6.1 danh sách cô lập và quy tắc cổng (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:235-250`): **SẠCH** — phủ đủ mọi lời gọi ra ngoài của `supervisor.rs` (`load_config`, `local_hostname`, `devtunnel_exe` + 4 lệnh `devtunnel`, `relay_route`, `find_desktop_commander_entry`, tay cầm tunnel `id`/`try_wait`/`kill`, giữ cổng `127.0.0.1:<port>` qua cổng 0, `is_ours`, `stop_tracked`, `probe_local_health`, `spawn_supervise` gồm `env::set_var`, đồng bộ, đẩy cloud, `whoami`, đặt quyền, cảnh báo, `sleep`, 3 hạn chờ), định nghĩa rõ "Lời gọi" loại trừ phép dò chỉ đọc.
  - §6.2 bảng 12 nơi × 3 thay đổi và đếm 54 đột biến (`:252-275`): **SẠCH** cho 12 nơi hiện khai (`12 × 4 + 3 + 3 = 54` khớp chính xác, từng hàng có khẳng định làm đỏ tất định cả 4 đột biến tại đúng nơi đó); cần bổ sung nhánh `refresh-token` theo `F01` (`F02`).
  - §6.3 bảng quy tắc × nơi áp dụng (`:277-293`): **VỠ một phần** — hàng 3 để "—" cho `refresh-token` tương ứng lỗ cờ `--transport-mode` của `F01`, và chưa tách nhánh đổi `tunnelId` ở hàng 9 (`F02`).
  - `G1`–`G6`, `G10`–`G14`, `G16`–`G19` (`:299-304,308-312,314-317,322-339`): **SẠCH** — toàn bộ phép đo và đột biến đỏ tất định; 10 mẫu và toàn bộ 10 số nền trong §6.5 đã đối chiếu trực tiếp trên `supervisor.rs:1-1199` của bản checkout (`save_host_state` = 9, `atomic_write_private(` = 2, `read_host_state(` = 8, `write_state(` = 0, `fs::rename(` = 0, `fs::write(` = 1, `.output()` = 1, `.status()` = 1, `run_with_timeout(` = 4, `.check(` = 0; cắt tại `^mod tests {` dòng 1200) đều khớp; G19 phủ đủ từng yêu cầu tài liệu.
  - `G20` (`:318`) & §6.1 (`:248`, `18 ca cũ` và `health_probe_sends_the_secret_only_to_a_bridge`): **KHÔNG ĐO ĐƯỢC ĐỘC LẬP** trên bản checkout này (xem mục *Không đo được*).
  - `G7` (`:305`), `G8` (`:306`), `G9` (`:307`), `G15` (`:313`): **VỠ** — G15 để lọt đột biến bỏ `--force-refresh`, còn G7/G8/G9/G15 thiếu ca + đột biến cho hai cơ chế mới của `F01` (`F02`).

#### F02 · P2 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:226,275,283-293,305-307,313`.
- **Cơ chế hỏng cụ thể:** Hai lỗ đột biến trực tiếp trái `soan-spec` L3 (các đột biến phá trực tiếp mục tiêu §5 hoặc quy tắc §2 nhưng vẫn giữ toàn bộ G1–G20 **XANH**):
  1. **Lọt đột biến bỏ cờ `--force-refresh` ở G15 (`:313`):** §5 mục tiêu 2 (`:226`) đòi *"lệnh ép xoay luôn có tác dụng: lệnh thành công thì token trên đĩa khác token lúc bắt đầu"*, và §2.6 (`:150`) quy định hành vi `--force-refresh` (`supervisor.rs:972`: `if force || jwt_remaining_secs(&st.connect_token) <= REFRESH_BELOW_SEC`). Tuy nhiên G15 (`:313`) chỉ mô tả *"Chạy qua cả ba nơi xin token, với token mới hạn ngắn hơn và token không đọc được hạn"* (vốn dùng được chung đầu vào token sắp hết hạn `<= 12h` cho cả ba nơi, vì `start` và luồng token không có cờ ép) rồi nhánh *"Token còn hạn ⇒ không xin, không đẩy"* (`force = false`). Không có yêu cầu chạy `refresh-token --force-refresh` trên **token còn hạn > 12 giờ** và không có đột biến *"bỏ cờ `--force-refresh`"*. Vì vậy đột biến xoá `force ||` tại `supervisor.rs:972` phá thẳng mục tiêu 2 mà toàn bộ G1–G20 vẫn xanh.
  2. **Thiếu ca và đột biến khoá các nhánh của `F01`:**
     - **G8/G15 (`:306,313`):** không có ca nào chạy `start` đổi `tunnelId` (`T1` → `T2`) có nơi khác ghi token xoay mới (`TOK_1_NEW`) cho `T1` trong lúc `start` xin token cho `T2`. Vì vậy cài đặt so CAS trực tiếp trên `disk.connect_token` trước `prepare_state` vẫn qua trọn G1–G20 dù rơi token `T2` hoặc chép nhầm `TOK_1_NEW` sang `T2`.
     - **G7/G9/§6.3 (`:275,283-293,305,307`):** không có ca kiểm `refresh-token` gọi `start` trên tệp có `tunnelId` trống hoặc `port == 0` (không lỗi giả sau `start`, vẫn bắt được lệch sau `start`), không có ca kiểm `refresh-token --transport-mode <chế độ khác>` bị từ chối như G7(b) của `supervise`, và không có ca kiểm tệp `{}` xuất hiện xen giữa ở `supervise` bước 5.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:126,133,146,150,226,275,283-293,305-307,313`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:947-989`; `.claude/skills/soan-spec/SKILL.md:36-38`.
- **Đề xuất vá cả lớp (gom vào một chỗ trong §6.2–§6.4):**
  1. **G15 (`:313`):** bổ sung nhánh bắt buộc chạy `refresh-token --force-refresh` trên token **còn hạn > 12 giờ** (với đĩa không đổi ⇒ xin và ghi token mới; với nơi khác vừa lưu token xen giữa ⇒ giữ token kia, `Refreshed: false`, không đẩy, nhưng token cuối trên đĩa vẫn khác token lúc bắt đầu), kèm đột biến *"bỏ `--force-refresh`"*.
  2. **G8 hoặc G15 (`:306,313`):** bổ sung nhánh `start` đổi `tunnelId` (`T1` → `T2`) có nơi khác xoay `connectToken` của `T1` trong lúc xin token cho `T2` ⇒ đĩa cuối có `T2` và `TOK_T2` (không giữ `TOK_1_NEW`, không rỗng), đẩy đám mây 1 lần; kèm đột biến so CAS token trên bản trước `prepare_state`.
  3. **§6.2 G7(b) & §6.3 & G9 (`:275,283,307`):** mở rộng G7(b) sang `refresh-token` nhận `--transport-mode` khác đĩa (lỗi trước khi gọi mạng/sinh, byte không đổi; kèm đột biến cho `refresh-token` đổi chế độ); thêm ca `refresh-token` gọi `start` khi đĩa có `tunnelId` trống/`port == 0` (thành công và vẫn bắt lệch sau `start`, kèm đột biến không cập nhật mốc sau `start`); thêm nhánh tệp `{}` xuất hiện lúc giữ cổng trong G7(a) của `supervise`.
- **Một ca kèm đột biến khoá cả lớp 3:**
  - *Kiểm tra phủ đột biến 1-1 cho bốn chỗ vừa hở:* chạy riêng từng đột biến trên bản sao tạm — (1) bỏ `force ||` ở `cmd_refresh_token` (`supervisor.rs:972`); (2) so CAS `connectToken` trên bản đĩa trước `prepare_state` tại `start` bước 4; (3) không cập nhật mốc danh tính của `refresh-token` sau `cmd_start`; (4) cho `refresh-token` chấp nhận `--transport-mode` khác đĩa — mỗi đột biến phải làm đúng ca đích (G15, G8/G15, G9/G7, G7) đỏ tất định ở đúng phép so của nó.

---

### Lớp 4 · `tuan-thu-trinh-bay-dac-ta` (ĐÃ SẠCH)

- **Bất biến:** Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): đơn vị đếm rõ ràng (L1), `write_set` kham đủ hành vi (L2), kế thừa hình dạng đúng biên nhận tiền nhiệm (L4), số đo và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), quét tĩnh đủ năm vế (L6), không tự đặt điểm hỏi ngoài E1–E5 (L7).
- **Mười một chỗ đã quét — toàn bộ SẠCH:**
  1. Ba dòng khai trần đầu tệp (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:1-3`: `ADR-0055`, `ADR-0053`, `ADR-0069`, không khai trùng `ADR-0052`): **SẠCH**.
  2. `packet_id` (`dkmt-hostd-ghi-trang-thai-2`), `packet_issue` (`1874`), `review_class: sensitive` (khớp `_tinh_lop_tu_write_set` ở `ops/lease_publish.py:55-64,383-414`, có mốc đo `05:28Z 24-12-2026`), `windows: required` (`ADR-0060` M3 bước 2) (`:7-10`): **SẠCH**.
  3. §0 & §1 `nguon_cap_viec` và bảng Hiện trạng (`:14-42`): **SẠCH**.
  4. §3 `write_set` (`:189-191`: 3 tệp exact, 3/6 tệp theo `ADR-0053`, kham đủ §2 mà không chạm `main.rs`, `osutil.rs`, `Cargo.toml` — đạt L2): **SẠCH**.
  5. §3 bảng dòng thêm (`:195-205`: có mốc đo `05:37Z 24-12-2026`, `1463 + 11 = 1474` khớp §7, chênh nhỏ giữa tổng tệp và 3 dòng con được giải thích thẳng ở `:205`): **SẠCH**.
  6. §4 `ngoai_pham_vi` (`:209-221`) & §5 `muc_tieu` (`:223-229`: đủ 5 mục, mỗi mục chiếu rõ sang tệp trong §3 — đạt L2): **SẠCH**.
  7. §6.5 quét tĩnh đủ năm vế L6 và đơn vị đếm L1 (`:322-339`): **SẠCH**.
  8. §7 `nang_tran` (`:345-355`): **SẠCH** về cấu trúc 4 trường `ADR-0053` (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`), gắn mã E2, chờ chủ kho duyệt cùng băm. **Đánh giá lý do và mức xin nâng trần:**
     - *Lý do (`can_cu`):* hợp lý và có căn cứ kỹ thuật. Tám điểm ghi trong `supervisor.rs` cùng thao tác trên `dkmt-host-state.json`; tách theo từng nhóm lệnh sẽ để các lệnh chưa sửa tiếp tục gọi `save_host_state` không khoá và ghi đè dữ liệu của các lệnh đã sửa. Hơn nữa, hơn nửa số dòng thêm (`~845/1474 ≈ 57%`) là bộ ca kiểm thử cô lập, đồ giả và ma trận đột biến 12 nơi so danh tính, trong khi mã sản xuất chỉ khoảng `615 + 11 = 626` dòng thêm (xoá `270`, tăng ròng `~356` dòng trên 2 tệp Rust) cộng `~25` dòng tài liệu.
     - *Mức xin (`tran_moi`: 3 tệp, 1600 dòng thêm):* khớp với bảng tách khối (`1474 + 25 ≈ 1499`) kèm khoảng đệm ~100 dòng (~6,7%) đủ chứa phần sửa từ `F01`/`F02` và chỉnh sửa lúc review mã/Windows, đồng thời giữ số tệp chặt ở 3/6. Lưu ý đánh đổi để chủ kho cân nhắc khi duyệt E2: 1600 dòng thêm gấp ~3,56 lần trần 450 dòng của `ADR-0053` cho packet `sensitive`, khiến khối lượng review mã lớn hơn bình thường (dù quá nửa là mã test).
  9. §8 `luat_dung` (`:357-361`) & §9 `pham_vi_e` (`:363-365`): **SẠCH** (đạt `soan-spec` L7, `ADR-0067`, `ADR-0069`).
  10. §10 `hinh_dang_ke_thua` (`:367-377`): **SẠCH** — đối chiếu trực tiếp ba biên nhận `ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/dac_ta-1.json`, `dac_ta-2.json`, `dac_ta-3.json`: bốn lớp có số lượt xuất hiện lần lượt `3, 3, 2, 2` (tất cả `≥ 2`), nên tính là đúng `2` trong packet này, khớp chính xác `ADR-0069` Q3 mục 2 (`docs/adr/0069-dung-som-vong-va.md:62-66`) và `soan-spec` L4.
  11. §11 `chua_do_duoc` (`:379-384`): **SẠCH** — ghi nguyên văn lệnh đo và kết quả cho đủ 6 vị trí cổng §20 protocol kèm ref `d6177c9` và mốc đo `05:28Z 24-12-2026` (đạt L5, L6(e)).

---

## Đã kiểm và sạch

- **Đóng sạch hai lớp của packet cũ:** `khoa-va-ghi-nguyen-tu-tep-trang-thai` (đọc dưới khoá, một đường `write_state` tệp tạm 0 byte → đặt quyền → ghi & `sync_all` → `fs::rename` kèm thử lại 15 × 30 ms trên Windows, đè đích liên kết, `whoami` ngoài khoá, `icacls` trong khoá qua `run_with_timeout` 5 giây giữ tổng thời gian giữ khoá ~9,5 giây < 15 giây `osutil.rs:17`) và `tuan-thu-trinh-bay-dac-ta` (đủ `soan-spec` L1–L7, `ADR-0053`/`0055`/`0060`/`0067`/`0068`/`0069`, §10 `hinh_dang_ke_thua` khớp từng tệp `verdict_lop` của `#1871`).
- **Đóng toàn bộ vế cũ của `F01` và `F06` từ `#1871` r3:**
  - Một danh tính bộ ba `(chế độ, tunnelId, cổng)` và một hàm so tại đủ 12 nơi chặn dứt điểm lỗi trượt chế độ `devtunnel` ↔ `direct` ở `start` bước 3/4 và `supervise`, đồng thời chốt nhất quán hành vi `stop` khi chưa có tệp (§2.1, §2.7).
  - Luật từ chối §2.4 không chặn nhầm `start` vận hành thường hay `refresh-token`/lịch 6 giờ; đường thoát từ xa "đặt `stop` và `start` trong một script" khả thi trên Windows nhờ `SILENT_BREAKAWAY_OK` (`bridge.rs:260-264`) và hạn chờ khoá 20 giây > 15 giây.
  - Danh sách cô lập §6.1 bao phủ đầy đủ mọi lời gọi ra ngoài của `supervisor.rs` và cấm giữ cổng cố định `18765`; định nghĩa "Lời gọi" gỡ hẳn mâu thuẫn G4 với `stop`.
  - G4, G5, G6, G7 (đủ 54 = 12×4 + 3 + 3 đột biến), G10, G11 (`start` + `stop` đặt PID về 0 có điều kiện), G12, G13 (`start` + luồng tunnel ghi `url`), G14, G16, G17, G18 (§6.5 khớp 10/10 số nền trên `supervisor.rs:1-1199`), G19 được tổ chức chặt chẽ theo hai bảng "quy tắc × nơi áp dụng".
- **Tương thích với packet kế tiếp (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md`, `#1875`):** Hợp đồng đọc/ghi, 12 nơi so danh tính (đặc biệt nơi 3–4 quanh việc tắt và sinh cầu nối) và các điểm vá đề xuất ở `F01`/`F02` tương thích hoàn toàn với `#1875`.

---

## Không đo được

1. **Bản thử nêu ở §1 (`ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md:45-53`) và số liệu rút từ bản thử ở §3 (`:193-205`), §6.5 cột "Sau" (`:326-337`), §7 (`:350`):** nằm ngoài kho, reviewer không đọc được nên chỉ ghi nhận là lời khai của người soạn (`34/34` ca Linux, `146` đột biến, `35/35` ca DESKTOP gồm G16, `git diff --numstat` 1474 dòng, SHA-256 `f2e75a97…`), không coi là bằng chứng xác minh độc lập.
2. **Phần thay đổi của PR `#1863` trên master `d6177c9` (`health_probe_sends_the_secret_only_to_a_bridge`, con số `18 ca cũ` ở G20 `:318` và ảnh hưởng lên §6.5 / `devtunnel.md`):** trên cây checkout được giao tại `5a97aa6642a4a335711571ab3410029517c5798b`, reviewer tự đọc trọn cả 10 tệp Rust của crate `dkmt-hostd` (`main.rs`, `supervisor.rs`, `http_server.rs`, `bridge.rs`, `common/appconfig.rs`, `basics.rs`, `gzip.rs`, `netroute.rs`, `osutil.rs`, `sha256.rs`) thấy `supervisor.rs` có 1229 dòng (`mod tests {` ở dòng 1200, `probe_local_health` tại `379-407` vẫn gửi `X-DKMT-Secret` ngay yêu cầu đầu, chỉ có 1 ca `cloud_push_runs_only_when_enabled`), tổng số `#[test]` là **17** (không có `health_probe_sends_the_secret_only_to_a_bridge`), trùng khớp từng dòng với nền `bbe8290` trong `r3-l3/VERDICT.md`. Do không được chạy `git`, reviewer không kiểm chứng được commit `d6177c9` thật sự có 18 ca nền hay diff PR `#1863` có tác động gì tới bảng nền §6.5 hoặc §6.1 hay không.
3. **Băm SHA-256 đặc tả và các phép kiểm Git:** do ràng buộc chỉ đọc không chạy lệnh terminal, reviewer không tự tính `sha256sum` của `ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md`, không tự xác minh `HEAD == 5a97aa6642a4a335711571ab3410029517c5798b`, không chạy ba phép kiểm OID land `first-parent origin/master` cho `ADR-0055` và `ADR-0053`, không xác minh quan hệ tổ tiên của `d6177c9` hay trạng thái PR `#1863` và Issue `#1874`.
4. **Đếm `cargo|dkmt` trên sáu tệp cổng ở §11 (`:384`):** không chạy `git show d6177c9:<tệp> | rg -ci 'cargo|dkmt'` và chưa đọc trọn sáu tệp cổng (chỉ đọc 440 dòng đầu `ops/lease_publish.py`).
5. **Liệt kê toàn cây `.agents/skills/dieu-khien-may-tinh/` và thực nghiệm Windows/ASUS:** chỉ đọc trực tiếp các tệp mã nguồn và tài liệu nêu trong phạm vi, không liệt kê thư mục để loại trừ tệp ghi trạng thái lạ khác, và không chạy `cargo test` hay đo thực địa trên DESKTOP (`whoami` 29 ms, `icacls` 26 ms) và ASUS.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-2",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "014f174952e3a9333dd0157f91e2e0f230accc90db1dca07d78526683f5fa7c0",
  "luc": "2026-12-24T06:25:49Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [
        "F01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": [
        "F02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

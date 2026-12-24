VERDICT: changes_requested

## Thông tin phiên review

- **Đối tượng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md` (Issue `#1871`, `packet_id`: `dkmt-hostd-ghi-trang-thai`, review đặc tả lượt 3).
- **SHA-256 đặc tả (như được giao; reviewer chỉ đọc, không chạy lệnh terminal nên không tự tính băm):** `c59e4f5ed2d847ae61a57f511995ed4b4a53687f8f5604bbb0495957f3f34018`.
- **Commit kho làm việc (như được giao; reviewer không chạy git để tự kiểm):** `619e7c20a98d08468a0129e8d7bfa22d07c6628e`.
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc trong cây kho được giao, không chạy lệnh terminal, không ghi hay sửa tệp).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

| `finding_id_truoc` | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | `VÁ SINH LỖI MỚI` | Ba cơ chế hỏng của lượt 2 đã được gỡ (`ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:82-87,103-105,111-117,129-134,138,147`): `http_server.rs` vào `write_set` và `supervise` giữ `TcpListener` thật qua lần ghi `mcpPid`; `start` từ chối đổi `tunnelId`/cổng/chế độ khi cầu nối hay tunnel còn chạy và dời ghi sang bước 4 sau mạng; bỏ điều kiện `mcpPid` và kiểm điều kiện chung §2.5 cả trước lẫn trong khoá. Nhưng bản thiết kế lại của r3 sinh lỗi mới trong cùng lớp: (1) ở `start` bước 3 và bước 4 (`r3:103-105`) chỉ đối chiếu `tunnelId` mà không đối chiếu `chế độ` (`devtunnel` ↔ `direct`), nên khi `start` không truyền `--transport-mode` đang chạy bước 3 mà đĩa đổi sang `direct` (với `tunnelId` cũ còn nguyên) và đã có cầu nối `direct` sống, `prepare_state` tự nhận `direct` từ đĩa ⇒ không bị §2.3 từ chối, không bị bước 4 báo lỗi, ghi đè `alias`/`allowedHosts` (hoặc `tunnelId` ở bước 3) vào trạng thái `direct`, và ở bước 5 (`supervisor.rs:839,854-857`) tắt nhầm cầu nối `direct` đang sống (cùng cơ chế theo chiều ngược `direct` → `devtunnel`); (2) ở `supervise` (`r3:97,138`), nếu tệp ban đầu chưa có và `config.json` là `direct` (`exe = None`) rồi `start --transport-mode devtunnel` tạo tệp trước lần ghi `mcpPid`, `prepare_state` bỏ qua `config.json` theo `r3:97`, ghi `mcpPid` vào trạng thái `devtunnel` nhưng chạy HTTP server với `exe = None` nên không sinh hai luồng nền; (3) `stop` khi tệp chưa có mâu thuẫn giữa `r3:61` ("Nơi khác trả lỗi 'chưa có tệp'") và `r3:140,142` + `supervisor.rs:937-938` (trả `Ok(format_status_output(None, fallback_port))`). Mang sang thành `F01` (P2). |
| `F02` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | `ĐÃ VÁ THẬT` | `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:107,115,119-121,217` đã đóng trọn cả ba vế: (1) `r3:121` bỏ qua đồng bộ máy khách khi chế độ là `direct`, `url` trống hoặc token trống (khớp `supervisor.rs:561-589,1012` và `references/devtunnel.md:50`, kiểm ở G14 `r3:217`); (2) `r3:115,119` bỏ hẳn phép so hạn `jwt_exp`, dùng thuần CAS theo token thấy trước khi xin (không còn nhánh mơ hồ `jwt_exp == None`, kiểm ở G14 với token hạn ngắn hơn và không đọc được hạn); (3) `r3:107,121` bắt `start` bước 7 đọc lại bản mới nhất sau khi cầu nối sẵn sàng rồi mới đồng bộ máy khách (kiểm ở G14 khi nơi khác điền `url` lúc sinh cầu nối). |
| `F03` | `khoa-va-ghi-nguyen-tu-tep-trang-thai` | `ĐÃ VÁ THẬT` | `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:62,68-72,205-206,219` đã đóng cả hai khe: (1) mọi lệnh có thể ghi đều đọc dưới `FileLock` (`r3:68`) và đường ghi bỏ `ReplaceFileW` (`osutil.rs:138`), chuyển sang `fs::rename` kèm thử lại 15 × 30 ms trên Windows (`r3:62`), loại hẳn cuộc đua đọc ngoài khoá và cửa sổ `ERROR_FILE_NOT_FOUND`; (2) `r3:62` tạo tệp tạm rỗng (Linux 0600) → đặt quyền trên tệp tạm 0 byte → mới ghi nội dung và `sync_all` → `fs::rename`, đóng hẳn cửa sổ tệp tạm chứa bí mật dưới quyền thừa kế (kiểm ở G3 `r3:206` và G16 `r3:219`). |
| `F04` | `khoa-va-ghi-nguyen-tu-tep-trang-thai` | `ĐÃ VÁ THẬT` | `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:62-64,206,218-219` đã hợp nhất đường ghi tệp mới và tệp cũ vào một hàm `write_state` nằm trọn trong `FileLock`, bỏ hoàn toàn bước đặt lại quyền ngoài khoá vốn gây race với `replace_file` (`osutil.rs:101-104`) và `ReplaceFileW` (`osutil.rs:138`). Quyền đi theo tệp tạm nên mỗi lần ghi tự chữa tệp sai quyền; `whoami` chạy trước khoá một lần mỗi tiến trình, `icacls` chạy trong khoá qua `run_with_timeout` 5 giây (tối đa ~9,5 giây = 5s + 4s dọn pipe ở `osutil.rs:187-190` + ~0,45s thử lại `rename`, dưới ngưỡng bỏ quên 15 giây tại `osutil.rs:17`). |
| `F05` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | `ĐÃ VÁ THẬT` | `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:187-198` đã đưa đủ mọi phụ thuộc ra ngoài của `supervisor.rs` vào chỗ tiêm phụ thuộc: `load_config` (`supervisor.rs:120`), `local_hostname`, `devtunnel_exe` (`367`) + `create`/`port`/`show`/`token` (`536,547,912,924-929`), `relay_route` (`1032-1053,1085,1126`), `find_desktop_commander_entry` (`1183`), tay cầm tiến trình con tunnel (`id`/`try_wait`/`kill`), giữ cổng `127.0.0.1:<port>` (đồ giả dùng cổng 0 của HĐH, cấm giữ cổng cố định `18765`), `is_ours` (`487`), `stop_tracked` (`498`), `probe_local_health` (`379`), `spawn_supervise` gồm `env::set_var` (`867`), đồng bộ máy khách (`561`), đẩy cloud (`593`), `whoami`, đặt quyền (`126-166`), cảnh báo, `sleep`, ba hạn chờ, cùng `format_status_output` và tách `supervise` tới hết ghi `mcpPid`. |
| `F06` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | `VÁ SINH LỖI MỚI` | Bốn lỗ cụ thể của lượt 2 đã đóng (G8 `r3:211` kiểm giữ `localSecret`; G15 `r3:218,223,225` thêm `atomic_write_private(`, vế dương `write_state(` + `run_with_timeout(`, lệnh `sed` cắt trước `mod tests {` và mọi số nền khớp chính xác `supervisor.rs`; G5 `r3:208` thêm hai luồng nền và đủ 3 chuỗi đánh dấu; G14 `r3:217` kiểm đồng bộ từ bản mới nhất và bỏ qua `direct`/rỗng). Nhưng khi viết lại bảng §6 từ r2 sang r3, đặc tả để hở lại ba đột biến theo điểm gọi vốn đã có ở r2 và tạo một mâu thuẫn đo lường mới: (1) G14 (`r3:217`) và G11 (`r3:214`) bỏ sót điều kiện chung `!direct`, `tunnelId`, cổng khi `refresh-token` ghi token (r2 G3(d) có); (2) G10 (`r3:213`) chỉ kiểm đặt `mcpPid = 0` có điều kiện ở `stop`, bỏ sót `start` bước 5 (`r3:105`, r2 G5 có); (3) G12 (`r3:215`) chỉ kiểm điều kiện ghi `url` ở `start`, bỏ sót luồng tunnel bước 4 (`r3:132`, r2 G4 có); (4) G4 (`r3:207`) đòi `stop` khi chưa có tệp "không gọi gì ra ngoài", mâu thuẫn với `supervisor.rs:937-938,617-637` (`format_status_output(None, fallback_port)` gọi `probe_local_health`, `local_hostname`, `is_ours` đều thuộc danh sách `r3:189-192`) và bỏ sót nhánh `supervise` chế độ `direct` được tạo tệp (`r3:61`), cùng ca cho nhánh đổi chế độ xen giữa của `F01`. Mang sang thành `F06` (P2). |
| `F07` | `tuan-thu-trinh-bay-dac-ta` | `ĐÃ VÁ THẬT` | `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:146-159,180,229-238` đã khắc phục đủ hai ý của F07 lượt 2: (1) thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` vào `write_set` (3/6 tệp theo `ADR-0053`, chiếu mục tiêu 4 tại `r3:180`, giữ nguyên chữ ký `run_bridge_http_server` nên `main.rs` không đổi — đạt `soan-spec` L2); (2) tách bảng dòng thêm theo khối (`597 + 640 + 11 + 20 + 52 = 1320`, cộng đủ 1300 dòng mã/ca + 20 dòng tài liệu khớp §7, có mốc đo `04:21Z 24-12-2026`) và khai đủ 4 trường `nang_tran` (`ai_nang`, `can_cu`, `tran_cu`, `tran_moi`) ở §7 theo `ADR-0053` và `soan-spec` L5. |

---

## Bảng lớp

Không mở `class_slug` mới: cả hai finding còn mở đều rơi trực tiếp vào lớp cũ tương ứng (`dieu-kien-ghi-truong-va-chuyen-trang-thai` và `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`). Hai lớp còn lại (`khoa-va-ghi-nguyen-tu-tep-trang-thai` và `tuan-thu-trinh-bay-dac-ta`) đã đóng sạch.

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi phép chuyển trạng thái và mọi lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán xuyên luồng/tiến trình: không đổi tunnel/cổng/chế độ khi host đang chạy, không để lệnh chuẩn bị theo chế độ cũ ghi đè hay tắt cầu nối của chế độ mới, không làm mất token mới/PID và không đồng bộ hay đẩy dữ liệu chưa lưu, rỗng hoặc sai chế độ. | 13 | `F01` | `mo` | P2 |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`. | 9 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, và mỗi quy tắc bắt buộc ở §2 tại từng điểm gọi đều có ca kèm đột biến làm đúng ca đích đỏ tất định. | 20 | `F06` | `mo` | P2 |
| `tuan-thu-trinh-bay-dac-ta` | Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): `write_set` kham đủ cam kết hành vi (L2), ước lượng kích thước và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), số nền và mẫu quét tĩnh đúng (L6). | 10 | — | `dong` | null |

---

## Chi tiết theo từng lớp và từng finding

### Lớp 1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Bất biến:** Mọi phép chuyển trạng thái và mọi lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán xuyên luồng/tiến trình: không đổi tunnel/cổng/chế độ khi host đang chạy, không để lệnh chuẩn bị theo chế độ cũ ghi đè hay tắt cầu nối của chế độ mới, không làm mất token mới/PID và không đồng bộ hay đẩy dữ liệu chưa lưu, rỗng hoặc sai chế độ.
- **Mười ba chỗ đã quét (đặc tả + mã nền):**
  1. §2.3 luật từ chối (`r3:82-87`) + `prepare_state` (`supervisor.rs:785-830`) + đường thoát từ xa (`bridge.rs:260-264` có `SILENT_BREAKAWAY_OK`, script một lệnh từ Desktop Commander sống sót qua `stop`): **SẠCH** — không chặn nhầm `start` vận hành thường (cùng tunnel/cổng/chế độ), không chặn `refresh-token` hay lịch 6 giờ (`devtunnel-host.ps1:853-890`), không để người dùng từ xa kẹt không thoát được.
  2. §2.3 xoá trường cũ & `localSecret` (`r3:89-95`): **SẠCH** — giới hạn rõ xoá `url` ở chế độ `devtunnel` khi đổi `tunnelId`/cổng, và xoá `url` trước `--public-url` khi đổi chế độ; chỉ điền `localSecret` khi trống.
  3. §2.3 chọn chế độ cho `start`, `refresh-token`, `supervise` (`r3:97`) + `pick_mode` (`supervisor.rs:109-118`): **SẠCH** cho trường hợp tệp đã có (`refresh-token` và `supervise` không bị `config.json` làm đổi chế độ); tương tác khi tệp chưa có rồi được tạo xen giữa trong `supervise` **VỠ** (`F01`).
  4. §2.4 `start` bước 1–2 (`r3:101-102`): **SẠCH**.
  5. §2.4 `start` bước 3 tạo tunnel đầu tiên (`r3:103`) + `ensure_tunnel` (`supervisor.rs:911-933`): **VỠ** khi đĩa đổi sang `direct` (với `tunnelId` rỗng) trong lúc `devtunnel create` chạy (`F01`).
  6. §2.4 `start` bước 4–5 ghi một lần và kiểm `reusable` (`r3:104-105`) + `cmd_start` (`supervisor.rs:832-873`): **VỠ** — bước 4 chỉ kiểm `tunnelId` khác bản vừa chuẩn bị, không kiểm `chế độ` khác bản vừa chuẩn bị (`F01`).
  7. §2.4 `start` bước 6–7 (`r3:106-107`) + `cmd_start` (`supervisor.rs:875-907`): **SẠCH** (khi `F01` ở bước 4 được đóng, bước 7 chỉ chạy đúng chế độ đã chuẩn bị; đọc lại bản mới nhất, ghi `url` theo §2.5, đồng bộ bản mới nhất, chỉ đẩy cloud khi token do chính lệnh này ghi).
  8. §2.5 luật ghi token thuần CAS (`r3:111-120`): **SẠCH** — không mất token mới hơn ở mọi thứ tự xen giữa `start`/`refresh-token`/`rotate_token`, giữ đúng mục tiêu 2 (`--force-refresh` luôn cho token khác lúc đầu trên đĩa), không đẩy cloud khi không ghi hoặc ghi lỗi.
  9. §2.5 đồng bộ cấu hình máy khách (`r3:121`) + `sync_token_to_local_client_config` (`supervisor.rs:561-589`): **SẠCH** — luôn dùng bản mới nhất trên đĩa, bỏ qua khi `direct`, `url` trống hoặc token trống.
  10. §2.6 `supervise_tunnel` (`r3:125-132`) + `supervisor.rs:1075-1134`: **SẠCH** — không giữ bản trạng thái trong bộ nhớ, kiểm điều kiện chung §2.5 trước và sau `spawn`, CAS theo `tunnelPid` trước khi mở, ghi `tunnelPid` ngay trước khi hỏi `url`, tắt con nếu điều kiện trượt, thử lại mỗi giây khi lỗi ghi.
  11. §2.6 `rotate_token` (`r3:134`) + `supervisor.rs:1137-1153`: **SẠCH** — kiểm điều kiện chung §2.5 trước khi xin token và khi ghi, không đẩy/đồng bộ khi ghi lỗi hay không đạt điều kiện.
  12. §2.7 `supervise` giữ cổng thật (`r3:138`) + `http_server.rs:593-605` + `main.rs:144,233`: **SẠCH** cho loại trừ theo cổng (cổng bị giữ bằng `TcpListener` thật qua lần ghi `mcpPid` nên hai `supervise` cùng cổng không thể cùng qua bước này, vì thế bỏ `mcpPid == self_pid` ở §2.5 là nhất quán); **VỠ** ở nhánh đổi chế độ từ `None` + `config.json = direct` sang tệp `devtunnel` xen giữa (`F01`).
  13. §2.7 `stop` (`r3:140,142`) + `r3:61` + `cmd_stop` (`supervisor.rs:936-945`): **SẠCH** về thứ tự tắt cầu nối → đặt `mcpPid = 0` → đọc lại `tunnelPid` → tắt tunnel → đặt `tunnelPid = 0` có điều kiện; **MÂU THUẪN** ở nhánh chưa có tệp giữa `r3:61` ("trả lỗi 'chưa có tệp'") và `r3:142` + `supervisor.rs:937-938` (trả `Ok(format_status_output(None, ...))`) (`F01`).

#### F01 · P2 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:61,97,103-105,138,140,142`.
- **Cơ chế hỏng cụ thể:**
  1. **Trượt chế độ (`devtunnel` ↔ `direct`) không bị chặn ở `start` bước 3 và bước 4:**
     - Giả sử tệp trạng thái đang dừng (`mcpPid = 0`, `tunnelPid = 0`) ở chế độ `devtunnel` (`transportMode: ""`, `tunnelId: "T1"`, `port: 18765`, `localSecret` hợp lệ). Lệnh A chạy `dkmt-hostd start --port 18765 --alias OLD` (không truyền `--transport-mode`, là cách gọi chuẩn). Bước 2 tính ra chế độ `devtunnel`, `prepared_tid = "T1"`. Bước 3 chạy các lời gọi mạng `port`/`token` (tốn nhiều giây).
     - Trong lúc A đang ở bước 3, lệnh B chạy `dkmt-hostd start --transport-mode direct --public-url https://nas.example.com --alias NAS --port 18765`. Vì chưa có gì chạy, B thành công: ghi `transportMode = "direct"`, `url = "https://nas.example.com"`, `alias = "NAS"` (và giữ nguyên `tunnelId = "T1"` vì §2.3 không xoá `tunnelId` khi sang `direct`), rồi bật cầu nối `direct` (`mcpPid = 200`, `/health` trả `transport: "direct"`).
     - A vào bước 4 (`r3:104`), đọc lại đĩa và chạy `prepare_state`: vì A không truyền `--transport-mode`, `pick_mode` (`supervisor.rs:110-118`) đọc `disk.transport_mode == "direct"` ⇒ chọn `"direct"`, khớp đĩa (`direct == direct`, `T1 == T1`, `18765 == 18765`, `tunnelPid == 0`), nên **luật từ chối ở §2.3 không kích hoạt**. Chốt ở `r3:104` chỉ so `tunnelId` (`"T1" == "T1"`), nên **bước 4 cũng không báo lỗi**, ghi đè `alias = "OLD"` (hoặc `allowedHosts`) của A lên trạng thái `direct` đang phục vụ, rồi trả `Ok`. Sang bước 5 (`r3:105`, theo cấu trúc `supervisor.rs:839,854-857`), biến `direct = false` tính ở bước 2 khiến `field("transport") == Some("devtunnel")` sai với `"direct"` ⇒ `reusable == false` ⇒ **A tắt nhầm cầu nối `direct` đang sống của B** và vẫn giữ `exe = Some(...)` sang bước 7.
     - Cùng cơ chế xảy ra tại bước 3 khi tạo tunnel đầu tiên (`r3:103`, đĩa được B tạo thành `direct` với `tunnelId: ""` trong lúc `devtunnel create` chạy ⇒ `r3:87` không coi `tunnelId` trống là đổi, A ghi `tunnelId` mới vào tệp `direct` và tắt cầu nối `direct`), và theo chiều ngược `direct` → `devtunnel` (đĩa đang `direct` nhưng còn `tunnelId: "T1"` cũ; A bỏ qua bước 3 rồi bước 4 nhận `devtunnel` từ đĩa mà chưa qua kiểm tra `devtunnel`/cổng/token ở bước 3 và tắt cầu nối `devtunnel` sống ở bước 5).
  2. **Trượt chế độ từ tệp chưa có sang `devtunnel` ở `supervise` (`r3:97,138`):**
     - Khi tệp trạng thái chưa tồn tại và `config.json` đặt `host.transportMode = "direct"`, `supervise` (không truyền `--transport-mode`) đọc thấy `chưa có tệp` ⇒ theo `config.json` chọn `direct`, bỏ qua tìm `devtunnel` (`exe = None`). Nếu `start --transport-mode devtunnel` tạo tệp (`transportMode: ""`, `tunnelId: "T1"`, `mcpPid: 0`) trước khi `supervise` vào `update_host_state`, thì lúc chạy `prepare_state` trên tệp nay đã tồn tại, `r3:97` buộc `supervise` bỏ qua `config.json` ⇒ kết quả là `devtunnel` (`is_direct() == false`). `supervise` ghi `mcpPid = self_pid` vào tệp `devtunnel`, nhưng giữ `exe = None` nên **không bao giờ khởi chạy `supervise_tunnel` và `rotate_token`** (`supervisor.rs:1173`): cầu nối HTTP sống nhưng máy vĩnh viễn mất tunnel.
  3. **Hành vi `stop` khi chưa có tệp chưa chốt nhất quán (`r3:61` đối chiếu `r3:140,142` và `supervisor.rs:937-938`):**
     - `r3:61` viết *"Tệp chưa có thì chỉ `start`, và `supervise` ở chế độ `direct`, được tạo. Nơi khác trả lỗi 'chưa có tệp'"*, còn `r3:140` không nói trường hợp chưa có tệp của `stop` và `r3:142` khẳng định *"đầu ra các lệnh không đổi"*. Trên mã nền (`supervisor.rs:937-938`, và `devtunnel-host.ps1:662-679`), `stop` khi chưa có tệp trả `Ok(format_status_output(None, fallback_port))` (mã thoát 0, lũy đẳng cho script `stop; start` trên máy mới). Làm đúng `r3:61` sẽ làm `stop` thoát lỗi mã 1 trái `r3:142`; giữ `Ok(format_status_output)` lại trái câu chữ `r3:207` (G4 — xem `F06`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:61,87,97,103-105,138,140,142`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:109-118,832-873,936-945,1156-1180`; `.agents/skills/dieu-khien-may-tinh/scripts/devtunnel-host.ps1:662-679`.
- **Đề xuất vá cả lớp (gom vào một chỗ ở §2.4 và §2.7):**
  1. Ở §2.4 bước 3 (`r3:103`) và bước 4 (`r3:104`), và ở §2.7 `supervise` (`r3:138`), đặt chung một bất biến đối chiếu danh tính chuẩn bị trong khoá trước khi ghi: chế độ sau `prepare_state` phải bằng chế độ đã phân nhánh ở bước đọc/chuẩn bị ban đầu (và ở bước 4 của `start`, `tunnelId` cũng phải bằng tunnel đã chuẩn bị); lệch chế độ hoặc `tunnelId` thì trả lỗi yêu cầu chạy lại, không ghi, không tắt hay sinh cầu nối (tại bước 3 của `start`, thêm cảnh báo tunnel vừa tạo bị thừa nếu đĩa đã chuyển sang `direct`).
  2. Ở §2.7 `stop` (`r3:140`), ghi rõ một câu: khi tệp chưa tồn tại, `stop` giữ hành vi hiện nay là trả `Ok(format_status_output(None, fallback_port))` mà không gọi `update_host_state`, không tạo thư mục hay tệp khoá; còn `r3:61` ghi rõ áp cho `update_host_state` (nhánh không có quyền tạo tệp).
- **Một ca kèm đột biến khoá cả lớp 1:**
  - *Ca tổng hợp trượt chế độ trong khoá (`start` bước 3/4 + `supervise`):* (a) Đĩa đang dừng ở `devtunnel` (`T1`, `mcpPid=0`), `start` không truyền `--transport-mode`; hàm `token` giả đổi đĩa sang `direct` (giữ `T1`, đặt `mcpPid=200` sống, `alias="NAS"`, `url="https://nas.example.com"`) ⇒ `start` trả lỗi, đĩa giữ nguyên byte (`alias="NAS"`, `mcpPid=200`), 0 lần gọi `stop_tracked` hay `spawn_supervise`; (b) lặp với `create` giả (đĩa chưa có `tunnelId`) tạo đĩa `direct` ⇒ `start` trả lỗi, có cảnh báo tunnel thừa, đĩa giữ nguyên, 0 lần tắt/sinh; (c) `supervise` (không truyền `--transport-mode`, `config.json` là `direct`, đĩa ban đầu chưa có), hàm giữ cổng giả tạo đĩa `devtunnel` trước lần ghi `mcpPid` ⇒ `supervise` trả lỗi, `mcpPid` trên đĩa vẫn là 0; (d) `stop` khi chưa có tệp và chưa có thư mục cha ⇒ trả `Ok` JSON trạng thái đúng cổng, không tạo thư mục, 0 lần gọi `stop_tracked`/`set_permissions`.
  - *Đột biến khoá cả lớp:* bỏ so `is_direct()` tại bước 4 `start`, bỏ so `is_direct()` tại bước 3 `start`, bỏ so `is_direct()` tại `supervise`, hoặc cho `stop` trả `Err` khi chưa có tệp — mọi đột biến đều làm đúng phép so đích của ca này đỏ tất định.

---

### Lớp 2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai` (ĐÃ ĐÓNG)

- **Bất biến:** Mọi thao tác đọc để ghi, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nằm trong khoá, nguyên tử theo đúng một đường ghi, không tạo tệp 0 byte trên đích hay tệp tạm lộ bí mật, xử lý đúng liên kết/thư mục cha chưa có/JSON hỏng không rò bí mật, và giữ thời gian giữ khoá dưới ngưỡng 15 giây `LOCK_STALE_AFTER`.
- **Chín chỗ đã quét — toàn bộ SẠCH:**
  1. §2.1 đường ghi duy nhất `update_host_state` và hạn chờ khoá 20 giây > `LOCK_STALE_AFTER` 15 giây (`r3:57-59`, `osutil.rs:17,26-55`): **SẠCH**.
  2. §2.1 phần sửa lỗi / không đổi không ghi, chỉ cho xem PID (`r3:60`, `supervisor.rs:451-492`): **SẠCH**.
  3. §2.1 tạo tệp tạm rỗng → đặt quyền trên tệp tạm 0 byte → ghi & `sync_all` → `fs::rename` (đè lên đích liên kết, Windows thử lại 15 × 30 ms, lỗi thì xoá tệp tạm) (`r3:62-63`): **SẠCH** (đóng triệt để `F03` và `F04`).
  4. §2.1 Windows `whoami` trước khoá một lần mỗi tiến trình, `icacls` trong khoá qua `run_with_timeout` 5 giây (`r3:64`, `osutil.rs:163-194`: 5s + 2s + 2s + 0,45s ≈ 9,5s < 15s): **SẠCH**.
  5. §2.2 đọc dưới khoá phân biệt đủ 3 trạng thái, thư mục cha chưa có không tạo gì, nhận diện liên kết trỏ hỏng (`r3:68-72`): **SẠCH**.
  6. §2.2 dừng khi lỗi đọc, giữ `read_host_state` cũ cho `status` và `export-client-entry` (`r3:74`, `main.rs:139`, `supervisor.rs:995`): **SẠCH**.
  7. §2.2 thông báo lỗi đường dẫn + dòng/cột, cấm chép thông báo `serde_json`, không lộ bí mật/token/`url` (`r3:76`): **SẠCH**.
  8. §4 giới hạn khoá theo chuỗi đường dẫn, không sửa `FileLock`, chấp nhận chờ ~15 giây nếu `stop` tắt cầu nối lúc đang giữ khoá (`r3:168-170`): **SẠCH**.
  9. `write_state` trên tệp liên kết Windows/Linux: lưu ý thi công nhỏ là trên Windows chỉ nên `canonicalize` khi là liên kết (hoặc bỏ tiền tố `\\?\` trước khi truyền cho `icacls.exe`, tương tự lưu ý ở `bridge.rs:116`), và G16 trên Windows thật sẽ kiểm trực tiếp việc này — không phải lỗi đặc tả.

---

### Lớp 3 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Bất biến:** Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, cổng cố định, không race biến môi trường), không tự mâu thuẫn với đầu ra lệnh, và mỗi quy tắc bắt buộc ở §2 tại từng điểm gọi đều có ca kèm đột biến làm đúng ca đích đỏ tất định.
- **Hai mươi chỗ đã quét (khối cô lập `r3:187-196`, quy tắc cổng `r3:198`, và 18 tiêu chí `G1`–`G18` ở `r3:204-225`):**
  - Khối cô lập (`r3:187-196`) và cấm cổng cố định (`r3:198`): **SẠCH** (đóng triệt để `F05`).
  - `G1` (`r3:204`), `G2` (`r3:205`), `G3` (`r3:206`), `G6` (`r3:209`), `G7` (`r3:210`), `G8` (`r3:211`), `G11` (`r3:214`), `G13` (`r3:216`), `G15` (`r3:218,223,225` — đã tự đối chiếu từng mẫu và toàn bộ 7 số nền với `supervisor.rs:1-1199`: `save_host_state` = 9, `atomic_write_private(` = 2, `read_host_state(` = 8, `fs::write(` = 1, `.output()` = 1, `.status()` = 1, cắt tại `^mod tests {` dòng 1200 — khớp 100%), `G16` (`r3:219`), `G17` (`r3:220`), `G18` (`r3:221`): **SẠCH**.
  - `G4` (`r3:207`): **VỠ** — mâu thuẫn "không gọi gì ra ngoài" với `stop` trả `format_status_output(None, fallback_port)` (`supervisor.rs:937-938,617-637`), và bỏ sót kiểm nhánh `supervise` chế độ `direct` được tạo tệp mới (`r3:61`) (`F06`).
  - `G5` (`r3:208`): **SẠCH** (lưu ý nhỏ mức P3: `r3:76` yêu cầu JSON hỏng có dòng và cột, G5 hiện kiểm "đường dẫn và dòng", có thể thêm "và cột").
  - `G9` (`r3:212`): **VỠ một phần** — thiếu ca + đột biến cho trượt chế độ (`devtunnel` ↔ `direct`) trong lúc gọi mạng (nối với `F01`) (`F06`).
  - `G10` (`r3:213`): **VỠ** — chỉ kiểm đặt `mcpPid = 0` có điều kiện trong `stop`, bỏ sót `start` bước 5 (`r3:105`, vốn có ở r2 G5) (`F06`).
  - `G12` (`r3:215`): **VỠ** — chỉ kiểm điều kiện §2.5 cho `url` (`direct`, `tunnelId`, cổng, đã có `url`) trong `start`, bỏ sót luồng tunnel bước 4 (`r3:132`, vốn có ở r2 G4) (`F06`).
  - `G14` (`r3:217`): **VỠ** — bỏ sót kiểm điều kiện chung §2.5 (`direct`, `tunnelId`, cổng) khi `refresh-token` ghi `connectToken` (`r3:111,115,119`, vốn có ở r2 G3(d)) (`F06`).

#### F06 · P2 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:207,212-215,217`.
- **Cơ chế hỏng cụ thể:** Khi rút gọn bảng nghiệm thu từ r2 sang r3, §6 để lọt bốn lỗ đo lường/đột biến cụ thể trái `soan-spec` L3 (mỗi đột biến sau đây phá trực tiếp một quy tắc bắt buộc của §2 mà vẫn giữ toàn bộ G1–G18 **XANH**):
  1. **Lọt đột biến bỏ điều kiện chung §2.5 ở `refresh-token` (hồi quy so với r2 G3(d)):** `r3:111,115,119` bắt cả ba nơi xin token (`start`, `refresh-token`, `rotate_token`) đều phải kiểm `!direct && disk.tunnel_id == tid && disk.port == port` trước khi ghi `connectToken`. Nhưng r3 chỉ kiểm điều kiện chung đó cho hai luồng nền ở G11 (`r3:214`), còn G14 (`r3:217`) chạy qua cả ba nơi nhưng chỉ thử trường hợp token trên đĩa đổi hoặc ghi lỗi. Đột biến bỏ riêng `!direct && tunnelId && port` trong `cmd_refresh_token` (chỉ giữ `disk.connect_token == token_before_mint`) làm `refresh-token` ghi đè token vào trạng thái vừa chuyển sang `direct` hoặc đổi cổng (hai phép chuyển đều giữ nguyên `connectToken` theo `r3:91-93`), báo `Refreshed: true` và đẩy cloud — nhưng toàn bộ G1–G18 vẫn xanh.
  2. **Lọt đột biến đặt `mcpPid = 0` vô điều kiện ở `start` bước 5 (hồi quy so với r2 G5):** `r3:105` bắt `start` chỉ đặt `mcpPid` về 0 khi trên đĩa vẫn là PID vừa xử lý. Nhưng G10 (`r3:213`) chỉ kiểm ở `stop`, không ca nào trong G6–G9 tiêm hàm tắt giả ghi PID mới trong `start` bước 5. Đột biến đặt `st.mcp_pid = 0` vô điều kiện trong `cmd_start` giữ toàn bộ G1–G18 xanh.
  3. **Lọt đột biến bỏ điều kiện ghi `url` ở luồng tunnel bước 4 (hồi quy so với r2 G4):** `r3:111,116,132` bắt luồng tunnel ghi `url` theo §2.5 (`!direct`, cùng `tunnelId`, cùng cổng, `url` trên đĩa còn trống). Nhưng G12 (`r3:215`) chỉ thử đĩa đổi chế độ/`tunnelId`/cổng/`url` trong lúc `start` hỏi địa chỉ, bỏ vế *"Làm cả với luồng tunnel"* của r2 G4. Đột biến ghi đè `st.url` vô điều kiện trong luồng tunnel giữ toàn bộ G1–G18 xanh.
  4. **Mâu thuẫn tự thân ở G4 (`r3:207`) với `stop` và thiếu nhánh `supervise` `direct` + nhánh trượt chế độ của `F01`:** G4 đòi `stop` khi chưa có tệp và thư mục cha *"không gọi gì ra ngoài"*, trong khi `supervisor.rs:937-938,617-637` trả `Ok(format_status_output(None, fallback_port))` có gọi `probe_local_health`, `local_hostname` và `is_ours` (cả ba đều nằm trong danh sách việc ra ngoài tại `r3:189-192`). Ngoài ra G4 không kiểm nhánh `supervise` chế độ `direct` được phép tạo tệp (`r3:61`: đột biến cấm `supervise` tạo tệp ở cả `direct` vẫn xanh), và G9/G7 chưa có ca/đột biến cho trượt chế độ (`devtunnel` ↔ `direct`) ở `start` bước 3–4 và `supervise` (`F01`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:61,103-105,111,115-116,119,132,140,142,189-192,207,212-215,217`; `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:136-138`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:617-637,936-938`; `.claude/skills/soan-spec/SKILL.md:36-38`.
- **Đề xuất vá cả lớp (gom vào một chỗ trong bảng §6):**
  1. **G4 (`r3:207`):** tách rõ `stop` trả `Ok` JSON trạng thái với 0 lời gọi có tác dụng phụ (`stop_tracked`, `devtunnel`, `spawn`, đặt quyền, đồng bộ, đẩy cloud) và không tạo thư mục/tệp/khoá (kể cả khi thư mục cha đã có mà tệp chưa có); bổ sung nhánh `supervise` ở `direct` tạo được tệp mới kèm đột biến cấm `supervise` `direct` tạo tệp.
  2. **G10 (`r3:213`):** mở rộng nhánh *"Hàm tắt giả ghi PID khác vào chính vai ấy ⇒ PID khác được giữ"* sang cả `start` bước 5 (vai cầu nối), kèm đột biến đặt `mcpPid = 0` vô điều kiện ở `start`.
  3. **G12 (`r3:215`):** áp lại đủ bốn trường hợp đĩa đổi (`direct`, `tunnelId`, cổng, đã có `url` khác) cho cả **luồng tunnel bước 4** bên cạnh `start`, kèm đột biến bỏ từng vế ở luồng tunnel.
  4. **G14 (`r3:217`):** bổ sung nhánh đĩa chuyển sang `direct`, đổi `tunnelId` hoặc đổi cổng trong lúc `refresh-token` xin token (giữ nguyên `connectToken` cũ trên đĩa) ⇒ không ghi, `Refreshed` sai, không đẩy (và không đồng bộ khi `direct`), kèm đột biến bỏ từng vế điều kiện chung ở `refresh-token`.
  5. **G9 (`r3:212`) & G7 (`r3:210`):** bổ sung nhánh trượt chế độ (`devtunnel` ↔ `direct`) lúc gọi mạng ở `start` bước 3–4 và lúc chuẩn bị của `supervise` theo `F01`. (Nhân tiện có thể thêm cột ở G5, kiểm đồng bộ khi `refresh-token` không xoay ở G14, và cổng/2 PID ở G6 — các ý nhỏ này ở mức hoàn thiện.)
- **Một ca kèm đột biến khoá cả lớp 3:**
  - *Bảng đột biến 1-1 theo từng điểm gọi ở §2:* Chạy riêng bốn đột biến điểm gọi vừa hở trên bản sao tạm — (1) bỏ `!is_direct() && tunnel_id && port` chỉ trong `cmd_refresh_token`; (2) đặt `mcp_pid = 0` vô điều kiện chỉ trong `cmd_start` bước 5; (3) bỏ điều kiện §2.5 khi ghi `url` chỉ trong `supervise_tunnel` bước 4; (4) cấm `supervise` tạo tệp ở chế độ `direct` — và kiểm thêm `cmd_stop` trên tệp chưa có (cả khi thư mục cha chưa có lẫn đã có) trả `Ok` với 0 lời gọi tác dụng phụ và 0 tệp/khoá dư. Mỗi đột biến phải làm đúng ca đích (G14, G10, G12, G4) đỏ tất định ở đúng phép so của nó.

---

### Lớp 4 · `tuan-thu-trinh-bay-dac-ta` (ĐÃ ĐÓNG)

- **Bất biến:** Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): `write_set` kham đủ cam kết hành vi (L2), ước lượng kích thước và `nang_tran` trung thực có thời điểm đo (L5, `ADR-0053`), số nền và mẫu quét tĩnh đúng (L6).
- **Mười chỗ đã quét — toàn bộ SẠCH:**
  1. Ba dòng khai trần ở đầu tệp (`r3:1-3`: `ADR-0055`, `ADR-0053`, `ADR-0069`, không khai trùng `ADR-0052`): **SẠCH**.
  2. `packet_id`, `packet_issue`, `review_class: sensitive` (`ops/lease_publish.py:55-64,390-414`), `windows: required` (`ADR-0060` M3 bước 2) (`r3:7-10`): **SẠCH**.
  3. §1 `nguon_cap_viec` và bảng Hiện trạng (`r3:26-40`, đối chiếu trực tiếp `supervisor.rs` và `http_server.rs`): **SẠCH**.
  4. §3 `write_set` (`r3:146-148`: 3 tệp, không ký tự đại diện, đủ để `supervise` giữ `TcpListener` qua `http_server.rs` mà không chạm `main.rs`, `osutil.rs`, `Cargo.toml` — đạt L2): **SẠCH**.
  5. §3 bảng dòng thêm (`r3:150-159`: `597 + 640 + 11 + 20 + 52 = 1320`, cộng đúng từng hạng mục, có mốc đo `04:21Z 24-12-2026`): **SẠCH**.
  6. §4 `ngoai_pham_vi` (`r3:163-173`) & §5 `muc_tieu` (`r3:175-181`, đủ 5 mục, mỗi mục chiếu rõ sang tệp trong §3): **SẠCH**.
  7. §6 G15 theo đủ năm vế L6 (`r3:218,223,225`): **SẠCH**.
  8. §7 `nang_tran` (`r3:229-238`): **SẠCH** về cấu trúc `ADR-0053` (4 trường đủ, ghi rõ chờ chủ kho duyệt E2 cùng lời duyệt băm). **Đánh giá lý do và mức xin nâng trần:**
     - *Lý do (`can_cu`):* hợp lý và đúng kỹ thuật. Tám điểm ghi trong `supervisor.rs` cùng sửa một tệp `dkmt-host-state.json`; nếu tách theo nhóm lệnh thì các điểm chưa chuyển vẫn gọi `save_host_state` không khoá và tiếp tục ghi đè dữ liệu của các điểm đã chuyển. Ngoài ra, hơn một nửa phần tăng thêm (692/1320 ≈ 52,4%) là bộ ca kiểm thử cô lập và đồ giả, còn phần mã sản xuất là 608 dòng thêm / 263 dòng xoá (tăng ròng ~345 dòng trên 2 tệp Rust) cộng ~20 dòng tài liệu.
     - *Mức xin (`tran_moi`: 3 tệp, 1400 dòng thêm):* phù hợp với bảng tách khối (1320 dòng) kèm khoảng đệm gọn 80 dòng (~6%) cho chỉnh sửa review/Windows, giữ số tệp chặt ở 3/6 tệp theo `ADR-0053`. Tuy nhiên cần lưu ý đây là mức gấp ~3,1 lần trần 450 dòng của `ADR-0053` cho một packet `sensitive`, nên khối lượng review mã sẽ nặng hơn bình thường; chủ kho cân nhắc mức độ đánh đổi này khi duyệt E2.
  9. §8 `luat_dung` (`r3:240-244`), §9 `pham_vi_e` (`r3:246-248`), §10 `hinh_dang_ke_thua` (`r3:250-252`): **SẠCH** (đúng `soan-spec` L4, L7, `ADR-0067`, `ADR-0069`).
  10. §11 `chua_do_duoc` (`r3:254-259`, đủ lệnh đo và kết quả cho 6 vị trí cổng §20 kèm ref `f3dd70f` và mốc đo `04:06Z 24-12-2026` — đạt L5 và L6(e)): **SẠCH**.

---

## Đã kiểm và sạch

- **Đóng trọn hai lớp của lượt 2:**
  - Lớp `khoa-va-ghi-nguyen-tu-tep-trang-thai` (`F03`, `F04`): đọc dưới khoá, bỏ `ReplaceFileW`, hợp nhất `write_state` (tệp tạm rỗng → đặt quyền → ghi & `sync_all` → `fs::rename` với thử lại 15 × 30 ms trên Windows, đè đích liên kết), bỏ đặt quyền ngoài khoá, `whoami` trước khoá 1 lần/tiến trình, `icacls` trong khoá qua `run_with_timeout` 5 giây (tổng giữ khoá xấu nhất ~9,5 giây < 15 giây `osutil.rs:17`).
  - Lớp `tuan-thu-trinh-bay-dac-ta` (`F07`): mở `write_set` thêm `http_server.rs` (giữ nguyên `main.rs`), bảng dòng thêm tách khối nhất quán (`1320 = 597 + 640 + 11 + 20 + 52`), khối `nang_tran` đủ 4 trường `ADR-0053`.
- **Đóng ba finding riêng lẻ của lượt 2 (`F02`, `F05`, phần lớn `F01` và phần lớn `F06`):**
  - Luật từ chối §2.3 (`r3:82-97`) không chặn nhầm `start` vận hành thường, không chặn `refresh-token` hay lịch 6 giờ (do `refresh-token` và `supervise` bỏ qua `config.json` khi đã có tệp trạng thái), và đường thoát từ xa "đặt `stop` và `start` trong một script" khả thi trên Windows nhờ `SILENT_BREAKAWAY_OK` trong `bridge.rs:260-264`.
  - Bỏ điều kiện `mcpPid == self_pid` ở luồng nền (§2.5–§2.6) là nhất quán nhờ `supervise` giữ `TcpListener` thật trên `127.0.0.1:<port>` xuyên qua lần ghi `mcpPid` và cả hai luồng đều kiểm đủ `!direct`, `tunnelId` và `port`.
  - Luật ghi token thuần CAS (§2.5) đóng hẳn nhánh mơ hồ `jwt_exp == None`, không làm mất token mới hơn, đảm bảo `--force-refresh` luôn đổi được token so với lúc đầu, và đồng bộ máy khách luôn đọc bản mới nhất đồng thời bỏ qua `direct`, `url` trống, token trống.
  - Danh sách cô lập phụ thuộc ở §6 (`r3:187-198`) phủ đủ toàn bộ lời gọi ra ngoài của `supervisor.rs` và cấm giữ cổng cố định `18765`.
  - Toàn bộ 7 mẫu và số nền của G15 (`r3:218,223,225`) đã đối chiếu trực tiếp với `supervisor.rs:1-1200`: khớp chính xác từng con số và đạt đủ năm vế L6 của `soan-spec`.

---

## Không đo được

1. **Bản thử nêu ở §1 (`ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:42-49`) và số liệu xuất phát từ bản thử ở §3 (`r3:150-159`), §7 (`r3:234`):** nằm ngoài kho, reviewer không đọc được nên không coi kết quả chạy thử (`31/31` ca Linux, `66` đột biến, `32/32` ca DESKTOP, `git diff --numstat` 1300 dòng, SHA-256 `3fe64892…`) là bằng chứng xác minh độc lập; chỉ ghi nhận là lời khai của người soạn.
2. **Băm SHA-256 đặc tả và phép kiểm Git:** do ràng buộc chỉ đọc không chạy lệnh terminal, reviewer không tự tính `sha256sum` của `ops/specs/dkmt-hostd-ghi-trang-thai-r3.md`, không tự xác minh `HEAD == 619e7c20a98d08468a0129e8d7bfa22d07c6628e`, không kiểm ba phép kiểm OID land `first-parent origin/master` của `ADR-0055` và `ADR-0053`, không kiểm quan hệ tổ tiên của `bbe8290`/`f3dd70f`/`0536f52` hay trạng thái PR `#1863` và Issue `#1871`.
3. **Đếm `cargo|dkmt` trên sáu tệp cổng ở §11 (`r3:259`):** không chạy lệnh `git show origin/master:<tệp> | rg -ci 'cargo|dkmt'` trên `f3dd70f`; chưa đọc trọn 6 tệp cổng đó (chỉ đọc 420 dòng đầu của `ops/lease_publish.py`).
4. **Danh sách toàn bộ tệp trong `.agents/skills/dieu-khien-may-tinh/` và tổng 17 ca cũ (`r3:221,227`):** chỉ đọc trực tiếp các tệp mã nền được nêu (`supervisor.rs`, `main.rs`, `http_server.rs`, `bridge.rs`, `osutil.rs`, `basics.rs`, `appconfig.rs`, `Cargo.toml`, `devtunnel-host.ps1`, `devtunnel.md`), không chạy liệt kê thư mục để loại trừ tệp ghi trạng thái khác và không chạy `cargo test` trên Linux hay Windows thật; các số đo thực địa trên DESKTOP (`whoami` 29 ms, `icacls` 26 ms, `17/17` trên `bbe8290`) và hành vi trên ASUS chưa được kiểm chứng độc lập.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "c59e4f5ed2d847ae61a57f511995ed4b4a53687f8f5604bbb0495957f3f34018",
  "luc": "2026-12-24T04:40:38Z",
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
      "id": "F06",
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
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": [
        "F06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:61,87,97,103-105,138,140,142; supervisor.rs:109-118,832-873,936-945,1156-1180: ba lỗi cũ của F01 đã gỡ, nhưng thiết kế r3 sinh lỗi trượt chế độ (devtunnel <-> direct) không bị chặn ở start bước 3/4 (chỉ so tunnelId, không so chế độ ⇒ ghi đè vào trạng thái direct và tắt cầu nối direct sống ở bước 5) và ở supervise (đọc lúc chưa có tệp theo config.json direct ⇒ exe=None, rồi tệp devtunnel được tạo trước lần ghi mcpPid ⇒ ghi mcpPid mà không sinh hai luồng nền); kèm mâu thuẫn hành vi stop khi chưa có tệp giữa r3:61 và r3:142/supervisor.rs:937-938."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:107,115,119-121,217: bỏ hẳn so hạn jwt_exp sang thuần CAS theo token trước khi xin; bước 7 start đọc lại đĩa mới nhất rồi đồng bộ; bỏ qua đồng bộ máy khách khi direct, url trống hoặc token trống."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:62,68-72,205-206,219: mọi lệnh ghi đọc dưới FileLock, bỏ ReplaceFileW sang fs::rename có thử lại 15x30ms trên Windows, và đặt quyền trên tệp tạm 0 byte trước khi ghi bí mật và sync_all."
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:62-64,206,218-219; osutil.rs:17,187-190: hợp nhất một đường ghi write_state trong FileLock cho cả tệp mới và tệp cũ, bỏ hẳn bước đặt lại quyền ngoài khoá; whoami chạy ngoài khoá một lần mỗi tiến trình, icacls trong khoá qua run_with_timeout 5s (giữ khoá tối đa ~9,5s < 15s)."
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:187-198; supervisor.rs:120,126-166,367,379,487,498,536,547,561,593,867,912,924-929,1032-1053,1183: danh sách cô lập đã bao phủ đủ mọi lời gọi ra ngoài gồm relay_route, is_ours, devtunnel_exe, port show/create, whoami/đặt quyền, env::set_var, tìm Desktop Commander, format_status_output, tách supervise tới hết ghi mcpPid và cấm giữ cổng cố định 18765."
    },
    {
      "finding_id_truoc": "F06",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:61,105,111,115-116,119,132,189-192,207,212-215,217; ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:136-138; supervisor.rs:617-637,937-938: các lỗ lượt 2 ở G5/G8/G15 đã đóng, nhưng bản rút gọn §6 bỏ rơi ba kiểm tra đột biến theo điểm gọi từng có ở r2 (điều kiện chung !direct/tunnelId/cổng khi refresh-token ghi token, đặt mcpPid=0 có điều kiện ở start bước 5, và điều kiện ghi url ở luồng tunnel bước 4), tạo mâu thuẫn ở G4 giữa 'không gọi gì ra ngoài' với stop trả format_status_output(None, ...), đồng thời thiếu nhánh supervise direct tạo tệp và nhánh trượt chế độ của F01."
    },
    {
      "finding_id_truoc": "F07",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r3.md:146-159,180,229-238: đã đưa http_server.rs vào write_set (3/6 tệp, chiếu mục tiêu 4, giữ nguyên main.rs, đạt L2), tách bảng dòng thêm khớp 1320 dòng có mốc đo 04:21Z 24-12-2026 và khai đủ 4 trường nang_tran (1400 dòng thêm) theo ADR-0053 và soan-spec L5."
    }
  ]
}
```

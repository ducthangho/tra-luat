VERDICT: changes_requested

## Thông tin phiên review

- **Đối tượng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md` (Issue `#1871`, `packet_id`: `dkmt-hostd-ghi-trang-thai`, review đặc tả lượt 2).
- **SHA-256 đặc tả (như được giao; reviewer chỉ đọc, không chạy lệnh terminal nên không tự tính băm):** `2ee1acf04445f7d9b7e8fee208b5bc95d8a08f089f7d00ad3624ab0d93f802f1`.
- **Commit kho làm việc (như được giao; reviewer không chạy git để tự kiểm):** `d4b7700d0e66aa9fd31a9f246084926e403d73a6`.
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc trong cây kho, không chạy lệnh terminal, không ghi hay sửa tệp).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

| `finding_id_truoc` | `class_slug` | Nhãn | Bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | `VÁ SINH LỖI MỚI` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:86-95` đã bổ sung `!direct`/cùng cổng/cùng `tunnelId`, ghi `tunnelPid` ngay sau khi mở và luật lỗi hai luồng nền, nhưng bản vá lại sinh cơ chế hỏng mới: (1) `r2:89` đòi `supervise` "thử giữ được cổng" trong khi `http_server.rs` không nằm trong `write_set` (`r2:102-103`) mà `run_bridge_http_server` tự gọi `TcpListener::bind` (`http_server.rs:604`), buộc thử-rồi-thả cổng gây khe TOCTOU đè `mcpPid` sống và kéo luồng tunnel của cầu nối sống vào vòng mở-rồi-tắt vô hạn vì điều kiện `mcpPid == self_pid` (`r2:90`); (2) `r2:93` ghi "thay cầu nối rồi tắt tunnel cũ" khiến cầu nối mới nhận nhầm `tunnelPid` cũ qua `is_ours` (`supervisor.rs:1080`), còn ghi `tunnelId` mới ở Hàng 1 (`r2:86`) trước `ensure_tunnel` làm lỗi mạng giữa chừng khiến lần chạy lại dính `reusable == true` (`supervisor.rs:854-857`) và dùng lại cầu nối của tunnel cũ; (3) `r2:94-95` không kiểm điều kiện Hàng 5 trước khi `spawn` và `reusable` không kiểm `disk.mcp_pid > 0`. Mang sang thành `F01` (P1). |
| `F02` | `dieu-kien-ghi-truong-va-chuyen-trang-thai` | `VÁ HỜ` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:70-80` đã vá `--force-refresh` khi đĩa không đổi, cờ `Refreshed`/đẩy cloud, token rỗng và `start` dùng lại cầu nối; nhưng vẫn hở ba điểm: (1) `r2:77,79` không cấm đồng bộ máy khách khi trạng thái trên đĩa đã chuyển sang `direct` (Hàng 1 `r2:86` giữ nguyên `connectToken` cũ khi sang `direct` kèm `--public-url`, nên `sync_token_to_local_client_config` tại `supervisor.rs:561-589` sẽ ghi token devtunnel cũ vào mục `direct`); (2) vế 2 của điều kiện 2 (`r2:73`) chưa chốt kết quả khi đĩa đã đổi và một trong hai token có `jwt_exp == None` (`basics.rs:582-586`, `supervisor.rs:514`); (3) ở `cmd_start`, nếu `supervise_tunnel` ghi `url` trước khi `cmd_start` kết thúc thì bản trả về từ lần ghi token ở `ensure_tunnel` vẫn có `url` rỗng nên bỏ sót đồng bộ máy khách. Mang sang thành `F02` (P2). |
| `F03` | `khoa-va-ghi-nguyen-tu-tep-trang-thai` | `VÁ HỜ` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:51,60-66` đã bỏ tệp 0 byte trên đường dẫn thật, phân tách tạo thư mục cha, nhận diện symlink gãy và cấm chép lỗi `serde_json`; nhưng còn hai khe: (1) trên Windows, `r2:60,62` đọc ngoài khoá và chỉ thử lại ở nhánh "lỗi" mà không nêu mã OS thô (`32`/`33`/`5`, vì `ERROR_SHARING_VIOLATION=32` là `ErrorKind::Other` trên Rust 1.83) và không bảo vệ trước cửa sổ `ERROR_FILE_NOT_FOUND` tạm thời của `ReplaceFileW` (`osutil.rs:138`), khiến phép đọc ngoài khoá phân loại nhầm tệp đang tồn tại thành `chưa có tệp`; (2) `r2:51` ghi nội dung bí mật vào tệp tạm rồi mới đặt quyền trên tệp tạm, để hở cửa sổ tệp tạm chứa bí mật dưới quyền thừa kế trong lúc `icacls` chạy (tới 5 giây). Mang sang thành `F03` (P2). |
| `F04` | `khoa-va-ghi-nguyen-tu-tep-trang-thai` | `VÁ SINH LỖI MỚI` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:53-54` đã nêu rõ chuyển `whoami`/`icacls` sang `run_with_timeout` 5 giây, đưa `whoami` ra ngoài khoá và nâng hạn chờ khoá lên 20 giây > 15 giây; nhưng `r2:52` đẩy việc đặt lại quyền tệp đã có của `start` ra **ngoài khoá `FileLock`**, tạo cuộc đua mới trên cả hai nền: trên Linux `replace_file` (`osutil.rs:101-104`) sao chép quyền cũ (`0644`) sang `tmp` trước lúc `chmod 600` rồi `rename` đè ngược lại quyền cũ; trên Windows `icacls.exe` (không thử lại) va trực tiếp vào `ReplaceFileW` (`osutil.rs:138`) của `supervise` làm hỏng `start`. Mang sang thành `F04` (P2). |
| `F05` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | `VÁ HỜ` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:130` đã chặn rò `~/.dkmt`/đẩy cloud/chạy `devtunnel create` thật ở phần lớn ca; nhưng cấu trúc hàm truyền vào tại `r2:130` bỏ sót: (1) `relay_route()` (`supervisor.rs:1032-1053`, gọi tại `supervise_tunnel` `supervisor.rs:1085`) vốn gọi `EnvCtx::current()`, đọc `~/.dkmt/config.json`, mở `connect_tcp` thật tới proxy và race với `cloud_push_runs_only_when_enabled` (`supervisor.rs:1206-1228`); (2) `is_ours` (`supervisor.rs:487`, gọi tại `cmd_refresh_token` `955` và `supervise_tunnel` `1080`) vốn dò PID thật của HĐH khiến G3 (`cmd_refresh_token`) hỏng với PID giả; (3) `devtunnel_exe()` (`supervisor.rs:367`, gọi `EnvCtx::current()` + `WinVerifyTrust`), `devtunnel port show/create` (`922-927`), `lock_private_acl` (G14) và `env::set_var("DKMT_DC_ENTRY", ...)` (`867`). Mang sang thành `F05` (P2). |
| `F06` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | `VÁ HỜ` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:134-152` đã sửa bẫy thời gian G9, chốt `FileLock` ở G1/G8, bổ sung G11–G15; nhưng nhiều đột biến trực tiếp phá §2 vẫn giữ toàn bộ G1–G17 XANH: (1) bỏ kiểm trống `localSecret` ở Hàng 1 (`prepare_state`) lọt qua cả G7 (`r2:140`, vì `devtunnel create` giả chạy sau Hàng 1 còn Hàng 2 không đụng `localSecret`) lẫn G11 (`r2:144`, không kiểm `localSecret`); (2) G10 (`r2:143`) vẫn bỏ sót `atomic_write_private(` (`supervisor.rs:13`) đã nêu ở lượt 1, thiếu vế dương L6(a) `run_with_timeout(` trong `lock_private_acl` (đột biến `.spawn()?.wait()` không hạn chờ lọt qua G10, G14, G17) và thiếu lệnh cắt trước `#[cfg(test)]`; (3) G6 và G13 bỏ sót tệp JSON hỏng ở `supervise_tunnel` và `rotate_token` (`r2:94`); (4) không có ca/đột biến nào cho vòng thử lại đọc trên Windows (`r2:62`), cho `start` chữa quyền tệp đã có và 0 lần `icacls` ở lần ghi thường (`r2:52`), cho đồng bộ dùng bản trả về / bỏ qua token rỗng & `direct` (`r2:79`), và cho dòng/cột cùng `url` đánh dấu ở G15 (`r2:66`). Mang sang thành `F06` (P1). |
| `F07` | `tuan-thu-trinh-bay-dac-ta` | `VÁ HỜ` | `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:28,149,178` đã sửa 3/4 ý của F07 (đường dẫn biên nhận S01 ở §1, nhắc tắt cầu nối/tunnel cũ trước khi xoá ở G16, nguyên văn lệnh đo 6 tệp cổng ở §11). Nhưng ý 2 của F07 lượt 1 (ước lượng lại dòng thêm so với trần 450 dòng của `ADR-0053`) vẫn vá hờ: `r2:105` khai "mã 170, test 230, tài liệu 15; tổng khoảng 415" để giữ `§7 nang_tran: RỖNG` (`r2:158` — lời khai thẩm quyền theo `soan-spec` L5), trong khi cấu trúc tiêm phụ thuộc + hàm đọc 3 trạng thái + ghi tạo mới + `whoami`/`icacls` timeout + viết lại 8 điểm ghi/7 điểm đọc/2 luồng nền + 14 nhóm ca (~50+ nhánh) thực tế tối thiểu ~750–1.050 dòng thêm (so sánh cùng kho: `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:127,200-209` đã ước 660 và xin `nang_tran: 750`). Đồng thời, `write_set` (`r2:102-103`) thiếu `http_server.rs` trong khi §2.4 Hàng 4 hứa giữ cổng không khe TOCTOU (trái `soan-spec` L2). Mang sang thành `F07` (P2). |

---

## Bảng lớp

Không mở `class_slug` mới: mọi biểu hiện cũ còn sót và mọi lỗi mới sinh từ bản vá đều rơi đúng vào bốn lớp hiện có.

| `class_slug` | Bất biến của lớp | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Mọi phép chuyển trạng thái và mọi lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán xuyên luồng/tiến trình: không đè dữ liệu mới hơn hay khác chế độ/tunnel/cổng, không tự gây nghịch lý tiền-điều-kiện giữa `start`/`supervise`/luồng nền, và không đồng bộ hay đẩy dữ liệu chưa lưu, rỗng hoặc sai chế độ. | 10 | `F01`, `F02` | `mo` | P1 |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi thao tác đọc, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nguyên tử, không tạo tệp 0 byte hay tệp tạm lộ bí mật, không để lại thư mục/khoá rác, phân biệt đúng ba trạng thái đọc kể cả khi đang thay tệp trên Windows, không rò bí mật và giữ thời gian giữ khoá thấp hơn ngưỡng 15 giây `LOCK_STALE_AFTER`. | 8 | `F03`, `F04` | `mo` | P2 |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, không race biến môi trường), đo tất định trên cả hai nền, và mỗi quy tắc bắt buộc của §2 phải có ca kèm đột biến làm đúng ca đích đỏ tất định. | 18 | `F05`, `F06` | `mo` | P1 |
| `tuan-thu-trinh-bay-dac-ta` | Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): `write_set` kham đủ cam kết hành vi (L2), ước lượng kích thước chống đỡ `nang_tran` trung thực (L5, `ADR-0053`), số đo/dẫn chứng đúng chuẩn. | 9 | `F07` | `mo` | P2 |

---

## Chi tiết theo từng lớp và từng finding

### Lớp 1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Bất biến:** Mọi phép chuyển trạng thái và mọi lần ghi trường vào `dkmt-host-state.json` phải giữ nhất quán xuyên luồng/tiến trình: không đè dữ liệu mới hơn hay khác chế độ/tunnel/cổng, không tự gây nghịch lý tiền-điều-kiện giữa `start`/`supervise`/luồng nền, và không đồng bộ hay đẩy dữ liệu chưa lưu, rỗng hoặc sai chế độ.
- **Mười chỗ đã quét (đặc tả + mã nền):**
  1. §2.4 Hàng 1 (`r2:86`) + `prepare_state` (`supervisor.rs:785-830`) + `cmd_start` (`supervisor.rs:832-858`): **VỠ** — ghi `tunnelId`/`port` mới trước `ensure_tunnel` và trước khi tắt cầu nối cũ làm hỏng `reusable` khi `ensure_tunnel` lỗi; không giới hạn xoá `url` theo chế độ `devtunnel` khi truyền `--tunnel-id` (`F01`).
  2. §2.4 Hàng 2 (`r2:87`) + `ensure_tunnel` (`supervisor.rs:911-920`): **SẠCH** — chỉ ghi `tunnelId` khi đĩa còn trống, dùng giá trị trên đĩa và cảnh báo tunnel thừa.
  3. §2.4 Hàng 3 (`r2:88`) + `cmd_start`/`cmd_stop` (`supervisor.rs:845,861,939-943`): **SẠCH** — đặt `mcpPid`/`tunnelPid` về 0 có điều kiện theo PID vừa xử lý.
  4. §2.4 `r2:93` (đổi `tunnelId`: *"thay cầu nối rồi tắt tunnel cũ"*) + `supervise_tunnel` (`supervisor.rs:1079-1083`): **VỠ** — sinh cầu nối mới trước khi tắt tunnel cũ (và không đọc lại `tunnelPid` sau khi tắt cầu nối cũ) làm cầu nối mới nhận nhầm tunnel của `tunnelId` cũ (`F01`).
  5. §2.4 Hàng 4 (`r2:89`) + `run_supervise_daemon` (`supervisor.rs:1156-1197`) + `run_bridge_http_server` (`http_server.rs:593-605`): **VỠ** — `http_server.rs` ngoài `write_set` buộc thử-rồi-thả cổng gây khe TOCTOU đè `mcpPid` sống; chưa ràng buộc thứ tự kiểm cổng + `dc_entry` + `node` trước Hàng 1 & Hàng 4 và trước khi sinh luồng nền (`F01`).
  6. §2.4 Hàng 5 & `r2:90,94-95` (`supervise_tunnel` điều kiện `mcpPid == self_pid` và lỗi đọc/ghi): **VỠ** — thiếu kiểm điều kiện Hàng 5 trước khi `spawn` (vòng lặp mở-rồi-tắt vô hạn khi cầu nối đã bị thay/đổi chế độ/đổi `tunnelId`); `reusable == true` với `disk.mcp_pid == 0` làm tê liệt `supervise_tunnel` (`F01`).
  7. §2.4 Hàng 6 (`r2:91`) + `cmd_start` (`supervisor.rs:887-898`) + `supervise_tunnel` (`supervisor.rs:1108-1119`): **SẠCH** — `url` ghi riêng, đủ 4 điều kiện (`url` trống, `!direct`, cùng `tunnelId`, cùng cổng).
  8. §2.3 Điều kiện 1–2 (`r2:70-75`) + `jwt_exp` (`basics.rs:582-586`) + `jwt_remaining_secs` (`supervisor.rs:513-515`): **VỠ một phần** — vế 1 (CAS theo `token_before_mint`) và vế 2 (so hạn ngặt) đúng cho trường hợp chuẩn và `--force-refresh`, nhưng vế 2 chưa định nghĩa kết quả khi đĩa đã đổi và một trong hai bên có `jwt_exp == None` (`F02`). (Ghi chú: khi `--force-refresh` chạy xen đúng cùng một giây nguyên `exp` với `rotate_token` vừa lưu `T_rot`, `T_rot` đã là token mới thay `T0` cũ chứ không giữ `T0`, chỉ trả `Refreshed: false`.)
  9. §2.3 `r2:77-79` + `sync_token_to_local_client_config` (`supervisor.rs:561-589`) + `cmd_refresh_token` (`supervisor.rs:970-980`) + `cmd_start` (`supervisor.rs:899-903`): **VỠ** — không bỏ qua đồng bộ khi bản trả về là `direct` (rò token devtunnel cũ vào mục `direct`); `cmd_start` có thể dùng bản `update_host_state` có `url` rỗng nếu `supervise_tunnel` điền `url` trước (`F02`).
  10. §2.3 `r2:80` + `cmd_start` (`supervisor.rs:854-869`): **SẠCH** — `start` ghi token mới kể cả khi dùng lại cầu nối.

#### F01 · P1 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:86,89-90,93-95,102-103`.
- **Cơ chế hỏng cụ thể:**
  1. **Thử-rồi-thả cổng trong `supervise` tạo khe TOCTOU đè `mcpPid` sống và kéo cầu nối sống vào vòng lặp tự giết tunnel:** `http_server.rs` không nằm trong `write_set` (`r2:102-103`), còn `run_bridge_http_server` (`http_server.rs:593-605`) tự gọi `TcpListener::bind(("127.0.0.1", cfg.port))`. Do đó `supervisor.rs` chỉ có thể thử `TcpListener::bind` rồi **thả cổng** trước khi ghi `mcpPid` (Hàng 4, `r2:89`) và gọi `run_bridge_http_server`. Khi hai phiên `supervise` A và B khởi động gần nhau (tình huống chính §4 `r2:113` đã thừa nhận có thể xảy ra): A thử cổng xong rồi thả → B thử cổng xong rồi thả → B ghi `mcpPid = B` và `bind` thật thành công trong `run_bridge_http_server` → A ghi `mcpPid = A` (**đè mất `mcpPid` sống của B**) rồi chết `EADDRINUSE` ở `run_bridge_http_server`. Hậu quả kép: `stop` mất dấu B, và **luồng tunnel của B kiểm Hàng 5 (`r2:90`, `disk.mcp_pid == self_pid`) luôn sai nên liên tục mở rồi tự tắt `devtunnel host`**, cắt đứt đường điều khiển từ xa. Ngoài ra, nếu `supervise` ghi Hàng 1 (`r2:86`) trước khi giữ cổng thì khi cổng bị chiếm vẫn tạo tệp mới (`direct`) hoặc sửa trạng thái của cầu nối đang sống (trái G12 `r2:145`); còn nếu `find_desktop_commander_entry` / `DesktopCommanderBridge::new` (`supervisor.rs:1183-1185`) chạy sau khi đã ghi `mcpPid` và đã sinh luồng tunnel mà gặp lỗi, `supervise` thoát lỗi nhưng để lại `mcpPid` chết và có thể để lại tiến trình con `devtunnel host` mồ côi.
  2. **Nghịch lý ghi `tunnelId` mới ở bước chuẩn bị và sai thứ tự "thay cầu nối rồi tắt tunnel cũ":**
     - Trên mã nền (`supervisor.rs:835-872`), `prepare_state` chạy trước `devtunnel_exe()`/`ensure_tunnel` và trước `!reusable`. Nếu `start` ghi Hàng 1 (`r2:86`: đổi `tunnelId` từ `T1` sang `T2`, xoá `url` và `connectToken`) lên đĩa trước khi dừng cầu nối cũ, mà `devtunnel_exe()` hoặc `ensure_tunnel` lỗi mạng, đĩa đã mang `tunnelId = T2` trong khi cầu nối cũ (giữ `tid = T1` trong bộ nhớ) vẫn chạy trên cùng cổng. Lần chạy lại `start --tunnel-id T2` thấy `disk.tunnel_id == T2` (không còn khác đĩa!) và `/health` vẫn báo `rust-dkmt-hostd` + `devtunnel` + cùng cổng ⇒ **`reusable == true`**, nên `start` **dùng lại cầu nối cũ đang chạy `T1` và không bao giờ chạy `T2`**. (Ngược lại, nếu hoãn ghi Hàng 1 sang sau `ensure_tunnel` mà vẫn bắt `ensure_tunnel` ghi token theo §2.3 điều kiện 1 `disk.tunnel_id == tid`, phép ghi token sẽ bị chính §2.3 từ chối!) Tương tự, ghi `port` mới và xoá `url` ở Hàng 1 trước khi `ensure_tunnel` xong làm `status`/`refresh-token` lệch cổng khi `ensure_tunnel` lỗi. Ngoài ra Hàng 1 (`r2:86`) không giới hạn phép xoá `url` khi đổi `tunnelId` trong chế độ `devtunnel` (sẽ xoá nhầm `publicUrl` nếu đang ở `direct` mà truyền `--tunnel-id`).
     - `r2:93` ghi: *"`start` **thay cầu nối rồi tắt tunnel cũ**"*. "Thay cầu nối" bao gồm cả bước sinh `supervise` mới (`supervisor.rs:871`). Nếu sinh cầu nối mới (`T2`) trước khi tắt tunnel cũ (`T1`) và xoá `tunnelPid` (hoặc không đọc lại `tunnelPid` từ đĩa sau khi cầu nối cũ đã tắt), luồng tunnel của cầu nối mới đọc đĩa thấy `tunnelPid` của `T1` vẫn sống qua `is_ours(tracked, &TUNNEL_IMAGES)` (`supervisor.rs:1080`) nên **nhận nhầm tunnel cũ của `T1`** thay vì mở `devtunnel host T2`.
  3. **Điều kiện `mcpPid` ở luồng tunnel (`r2:90,94-95`) thiếu chốt tiền-điều-kiện:**
     - Đặc tả không quy định bắt buộc `supervise` phải ghi xong `mcpPid` (Hàng 4) **trước** khi sinh luồng `supervise_tunnel` (khi `start` vừa khởi động `supervise`, `disk.mcp_pid` đang bằng `0` sau Hàng 3; nếu luồng tunnel chạy trước lúc `mcpPid` kịp ghi thì nó tự giết chính con vừa mở).
     - `r2:94` chỉ dừng không mở tunnel khi *"lỗi đọc hoặc chưa có tệp"*, không kiểm trước ba điều kiện Hàng 5 (`!direct`, cùng `tunnelId`, `mcpPid == self_pid`) **trước khi `spawn`**. Khi tiến trình nền cũ còn sống sau khi đã đổi chế độ / đổi `tunnelId` / bị cầu nối mới thay `mcpPid`, luồng tunnel cũ sẽ rơi vào vòng lặp vô hạn: `spawn` `devtunnel host` → trượt Hàng 5 → tắt con → ngủ 3 giây → lặp lại.
     - Trên mã nền (`supervisor.rs:854-857`), `reusable` không kiểm `disk.mcp_pid > 0`: nếu cầu nối Rust vẫn khoẻ trên cổng nhưng `disk.mcp_pid == 0` (ví dụ sau `devtunnel-host.ps1 -Action stop` hoặc lỗi trước đó), `start` dùng lại cầu nối mà không ai ghi lại `mcpPid`, khiến `supervise_tunnel` của cầu nối ấy bị tê liệt vĩnh viễn dưới điều kiện Hàng 5.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:86,89-90,93-95,102-103,144-145`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:785-907,1075-1134,1156-1197`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:593-605`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 1 bên dưới.

#### F02 · P2 · `dieu-kien-ghi-truong-va-chuyen-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:72-75,77,79,86`.
- **Cơ chế hỏng cụ thể:**
  1. **Ghi token devtunnel cũ vào cấu hình máy khách chế độ `direct`:** Khi một lệnh `start --transport-mode direct --public-url https://...` chạy xen trong lúc `refresh-token` hoặc `rotate_token` đang gọi `mint_connect_token`, Hàng 1 (`r2:86`) đổi `transportMode = "direct"` và đặt `url = public_url`, nhưng **không xoá `connectToken` cũ**. Bước ghi token của §2.3 thấy điều kiện 1 sai (`direct`) nên không ghi, rồi trả về trạng thái hiện tại trên đĩa (`is_direct() == true`, `url != ""`, `connectToken != ""`). Làm đúng `r2:79` (*"Đồng bộ sang cấu hình máy khách dùng bản do `update_host_state` trả về, và bỏ qua khi token rỗng"*) mà không kiểm `!after.is_direct()` sẽ khiến `sync_token_to_local_client_config` (`supervisor.rs:561-589`, vốn chỉ khớp theo `url`) ghi token devtunnel cũ vào mục `direct` trên `dkmt-devtunnels.json` (trái `references/devtunnel.md:50` và `supervisor.rs:1012`).
  2. **Thiếu quy định rõ vế 2 của §2.3 khi đĩa đã đổi và một trong hai token có `jwt_exp == None`:** `r2:73` chỉ ghi *"token mới có hạn muộn hơn hẳn token trên đĩa"*. Nếu người thi công tái dùng mẫu `jwt_exp(...).unwrap_or(0.0)` có sẵn ở `jwt_remaining_secs` (`supervisor.rs:514`), một token cũ có `Some(exp)` sẽ được coi là `> 0.0` và ghi đè token không đọc được hạn (`None`) vừa được `--force-refresh` lưu xen giữa.
  3. **Bỏ sót đồng bộ máy khách ở `cmd_start` khi `supervise_tunnel` điền `url` trước:** Khi `ensure_tunnel` ghi token ở lúc `url` trên đĩa còn rỗng, nếu `supervise_tunnel` điền `url` trong lúc `cmd_start` chờ `/health` thì cuối `cmd_start` không gọi cập nhật `url` nữa. Nếu đồng bộ dùng bản trả về từ lần ghi token ở `ensure_tunnel` (có `url == ""`), `sync_token_to_local_client_config` (`supervisor.rs:564`) sẽ bỏ qua luôn việc đồng bộ token mới.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:72-75,77,79,86`; `.agents/skills/dieu-khien-may-tinh/rust/common/basics.rs:582-586`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:513-515,561-589,887-903,970-980,1012`; `.agents/skills/dieu-khien-may-tinh/references/devtunnel.md:50`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 1 bên dưới.

- **Đề xuất vá cho CẢ LỚP 1 ở một chỗ (§2.3, §2.4 và §3):**
  1. **Giữ cổng thật trong `supervise` không khe TOCTOU:** Thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` vào `write_set` (3/6 tệp theo `ADR-0053`), thêm `run_bridge_http_server_on(listener: TcpListener, cfg, bridge)` để `run_supervise_daemon` chạy đúng trình tự bất biến: đọc & kiểm hợp lệ trạng thái (chưa ghi) → chuẩn bị `devtunnel_exe`, `find_desktop_commander_entry`, `DesktopCommanderBridge::new` → thử `TcpListener::bind` tối đa 5 giây và **giữ nguyên `listener`** → gọi một lần `update_host_state` ghi Hàng 1 + `mcpPid = self_pid` (nếu ghi lỗi thì thoát ngay, `listener` tự đóng) → **rồi mới** sinh `supervise_tunnel` và `rotate_token` → gọi `run_bridge_http_server_on(listener, ...)`.
  2. **Chuẩn hoá trình tự `cmd_start` khi đổi `tunnelId` hoặc `port`:**
     - Tính sẵn `prepare_state` và kiểm tra đầu vào / `devtunnel_exe()` / `port show|create` / `mint_connect_token` (cho `target_tid`) **trước** khi làm thay đổi đĩa nếu `tunnelId` hoặc `port` đổi; chỉ ghi Hàng 1 (+ token vừa xin) trong một bước cập nhật sau khi các tiền kiểm đã qua và **sau khi đã tắt cầu nối cũ** (nếu `!reusable`); và khi `tunnelId` đổi thì bắt buộc `reusable = false`, thực hiện đúng thứ tự: **tắt cầu nối cũ (xoá `mcpPid`) → đọc lại `tunnelPid` từ đĩa và tắt tunnel cũ (xoá `tunnelPid`) → ghi `tunnelId` mới + xoá `url` + ghi token mới → rồi mới sinh cầu nối mới**. Với trường hợp không đổi `tunnelId` và `reusable == true`, buộc thêm điều kiện `disk.mcp_pid > 0` (để không dùng lại cầu nối khi `mcpPid` đã bị xoá về 0); đồng thời giới hạn phép xoá `url` khi đổi `tunnelId` ở chế độ `devtunnel` và chỉ khi `--tunnel-id` truyền vào khác rỗng sau `trim`.
  3. **Chốt tiền-điều-kiện ở luồng nền và đồng bộ máy khách:**
     - `supervise_tunnel` kiểm `!disk.is_direct() && disk.tunnel_id == tid && disk.mcp_pid == self_pid` **cả trước khi `spawn`** (không đạt thì chờ, không sinh con) **lẫn trong khoá sau khi `spawn`** (không đạt do thay đổi xen giữa thì tắt đúng con vừa mở, không ghi). `rotate_token` tương tự kiểm `!disk.is_direct() && disk.tunnel_id == tid && disk.mcp_pid == self_pid` trước khi gọi `mint_connect_token`.
     - Trong §2.3: chốt vế 2 chỉ đúng khi **cả hai** đọc được `jwt_exp` và `fresh_exp > disk_exp` (hoặc `disk.connect_token` rỗng); `sync_token_to_local_client_config` chỉ chạy khi trạng thái cuối cùng (đọc mới nhất / trả về sau bước `url`) **không phải `direct`** và có cả `url` lẫn `connectToken` khác rỗng.
- **Một ca kèm đột biến khoá cả lớp 1:**
  - *Ca tổng hợp vòng đời chuyển trạng thái (`start` + `supervise` + `supervise_tunnel` + `rotate_token`):* (a) Đang chạy `T1` (`mcpPid=100`, `tunnelPid=101`): gọi `start --tunnel-id T2` với `mint_connect_token` lỗi ⇒ đĩa giữ `T1`; gọi lại thành công với hàm tắt cầu nối giả ghi `tunnelPid=102` trước khi trả về ⇒ nhật ký chứng minh thứ tự: tắt `100` → đọc lại và tắt `102` → cập nhật `T2` + token → **rồi mới** sinh cầu nối mới; (b) `supervise` giữ `TcpListener` thật truyền sang server giả, kiểm tra `mcpPid` đã ghi trước khi luồng tunnel chạy và khi `dc_entry` lỗi thì không ghi `mcpPid`/không tạo tệp; (c) luồng tunnel khi đĩa đã khác `mcpPid`/`direct`/`tunnelId` trước bước chạy ⇒ 0 lần `spawn`, khi đĩa đổi *trong lúc* `spawn` ⇒ không ghi và tắt con; (d) `refresh-token`/`rotate_token` khi đĩa đổi sang `direct` có `publicUrl` và `connectToken` cũ ⇒ 0 lần đồng bộ máy khách; khi đĩa đổi sang token `None` (không đọc được hạn) ⇒ token JWT cũ không ghi đè.
  - *Đột biến khoá cả lớp:* thả `TcpListener` trước khi ghi `mcpPid`; sinh cầu nối mới trước khi tắt tunnel cũ; ghi `tunnelId = T2` trước `ensure_tunnel`; bỏ kiểm trước `spawn` ở luồng tunnel; bỏ `!after.is_direct()` khi đồng bộ; dùng `unwrap_or(0.0)` ở phép so hạn — mọi đột biến đều làm đúng phép so đích của ca này đỏ tất định.

---

### Lớp 2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Bất biến:** Mọi thao tác đọc, khoá, tạo mới, sửa quyền và ghi tệp trạng thái trên Windows và Linux phải nguyên tử, không tạo tệp 0 byte hay tệp tạm lộ bí mật, không để lại thư mục/khoá rác, phân biệt đúng ba trạng thái đọc kể cả khi đang thay tệp trên Windows, không rò bí mật và giữ thời gian giữ khoá thấp hơn ngưỡng 15 giây `LOCK_STALE_AFTER`.
- **Tám chỗ đã quét (đặc tả + mã nền):**
  1. §2.1 `r2:48,50` (`update_host_state`, phần sửa lỗi không ghi và nhả khoá): **SẠCH**.
  2. §2.1 `r2:51` (tạo tệp mới, thư mục cha, ghi tạm rồi đặt quyền rồi đổi tên): **VỠ nhẹ (bảo mật cửa sổ tệp tạm)** — ghi nội dung bí mật vào `tmp` trước khi khoá quyền trên `tmp` (`F03`).
  3. §2.1 `r2:52` (tệp đã có: `start` đặt lại quyền **ngoài khoá**): **VỠ** — race với `replace_file` trên Linux (`osutil.rs:101-104`, lật ngược quyền về `0644`) và với `ReplaceFileW` trên Windows (`osutil.rs:138`, làm `icacls` lỗi) (`F04`).
  4. §2.1 `r2:53` (`whoami` ngoài khoá + nhớ trong tiến trình, `whoami`/`icacls` chuyển sang `run_with_timeout` 5 giây): **SẠCH** (tối đa 1 `icacls` trong khoá: `5s + 4s + 0,45s = 9,45s < 15s`; lưu ý chỉ chạy `whoami` khi lệnh thực sự cần đặt quyền).
  5. §2.1 `r2:54` (chờ khoá 20 giây > ngưỡng bỏ quên 15 giây `osutil.rs:17`): **SẠCH**.
  6. §2.2 `r2:60-62` (ba kết quả đọc, symlink gãy, Windows thử lại 15 × 30 ms): **VỠ** — phép đọc ngoài khoá trên Windows gặp `ERROR_FILE_NOT_FOUND` tạm thời của `ReplaceFileW` sẽ bị `r2:60` kết luận nhầm là `chưa có tệp`, và `r2:62` không nêu rõ mã OS thô `32`/`33`/`5` (`F03`).
  7. §2.2 `r2:64` (gặp lỗi không ghi, `start` kiểm trước mọi việc, `status`/`export-client-entry` giữ `read_host_state` cũ): **SẠCH**.
  8. §2.2 `r2:66` (thông báo lỗi đường dẫn + dòng/cột, cấm chép `serde_json::Error::to_string()`, không lộ bí mật): **SẠCH**.

#### F03 · P2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:51,60,62`.
- **Cơ chế hỏng cụ thể:**
  1. **Đọc ngoài khoá trên Windows phân loại nhầm tệp đang thay (`ReplaceFileW`) thành `chưa có tệp` và thiếu mã lỗi OS thô:** Trên Windows, `atomic_write_private` gọi `ReplaceFileW` (`osutil.rs:138`), vốn đổi tên tệp đích sang tệp dự phòng tạm trước khi đổi tên tệp tạm mới vào đường dẫn đích. Trong cửa sổ đó, một phép đọc không giữ khoá (`stop`, `refresh-token`, `supervise_tunnel`, `rotate_token`, bước kiểm đầu `start`) có thể gặp:
     - `ERROR_FILE_NOT_FOUND` (2): theo đúng `r2:60` (*"hệ thống báo không tồn tại, và chính đường dẫn đó cũng không phải liên kết trỏ hỏng"*), hàm đọc trả ngay **`chưa có tệp`** mà **không thử lại** (vì nhánh thử lại ở `r2:62` chỉ nằm ở nhánh *"lỗi"*). Hậu quả: `stop` kết thúc êm mà không tắt cầu nối/tunnel, `refresh-token` gọi nhầm `start`, luồng nền báo thiếu tệp oan.
     - `ERROR_SHARING_VIOLATION` (32) và `ERROR_LOCK_VIOLATION` (33): trên Rust 1.83 Windows, mã 32/33 không thuộc `ErrorKind::PermissionDenied` mà rơi vào `ErrorKind::Other`/`Uncategorized`; `r2:62` chỉ nói chung *"lỗi do tệp đang được thay"* nên dễ viết sót chỉ kiểm `PermissionDenied`.
  2. **Cửa sổ tệp tạm lộ bí mật khi tạo tệp mới (`r2:51`):** `r2:51` quy định *"Nội dung ghi vào tệp tạm cùng thư mục, đặt quyền trên tệp tạm, rồi đổi tên."* Khi tạo tệp tạm trước rồi ghi `localSecret`/`connectToken` vào tệp tạm trước khi chạy `icacls` (mất 26 ms tới 5 giây trên ASUS) hoặc `chmod 600` trên Linux, tệp tạm chứa bí mật tồn tại trên đĩa dưới quyền thừa kế của thư mục cha trong suốt thời gian đặt quyền.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:51,60,62`; `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs:68-156`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 2 bên dưới.

#### F04 · P2 · `khoa-va-ghi-nguyen-tu-tep-trang-thai`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:52`.
- **Cơ chế hỏng cụ thể:** `r2:52` viết: *"`start` đặt lại quyền cho tệp đã có một lần mỗi lệnh, **ngoài khoá**, để vẫn chữa được tệp có quyền sai như hiện nay."* Đặt `lock_private_acl` ngoài `FileLock` sinh hai cuộc đua mới ngay với đường ghi chuẩn của chính packet này:
  1. **Trên Linux (`osutil.rs:101-104`):** `atomic_write_private` → `replace_file` đọc `fs::metadata(target)` trước rồi gán quyền đó cho `tmp`, sau đó mới `fs::rename(tmp, target)`. Nếu `supervise` (`supervise_tunnel`/`rotate_token`) đọc quyền cũ `0644` của `target`, rồi `start` chạy `chmod 0600` ngoài khoá, rồi `supervise` đổi tên `tmp` (`0644`) đè lên `target` ⇒ **việc chữa quyền của `start` bị lật ngược âm thầm về `0644`**.
  2. **Trên Windows (`osutil.rs:138`):** `icacls.exe` chạy ngoài khoá (không có vòng thử lại) đụng trực tiếp `ReplaceFileW` của `supervise`/`refresh-token`, làm `icacls.exe` thoát lỗi chia sẻ tệp (làm hỏng lệnh `start`) hoặc sửa ACL lên bản cũ ngay trước khi bị thay.
  Trong khi đó, trên tệp đã có, `atomic_write_private` không chạy `icacls`; nên đặt `lock_private_acl` **vào trong `FileLock`** đúng một lần trong bước chuẩn bị của `start` (trước `atomic_write_private`) vẫn chỉ chạy tối đa **1 lần `icacls`** trong khoá (tối đa ~9,45 giây < 15 giây `LOCK_STALE_AFTER`) và loại bỏ hoàn toàn cuộc đua trên cả hai nền.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:52-54`; `.agents/skills/dieu-khien-may-tinh/rust/common/osutil.rs:17,101-104,116-156,197-205`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 2 bên dưới.

- **Đề xuất vá cho CẢ LỚP 2 ở một chỗ (§2.1 và §2.2):**
  1. **Tạo tệp mới không 0 byte trên đích và không lộ bí mật trên tệp tạm:** Tạo tệp tạm rỗng bằng `OpenOptions::create_new(true)` (chế độ `0o600` ngay lúc mở trên Unix) → gọi `lock_private_acl(&tmp)` → ghi JSON + `sync_all()` → `fs::rename(&tmp, path)` (xoá `tmp` khi có bất kỳ lỗi nào). Đường dẫn thật vẫn không bao giờ có tệp 0 byte và tệp tạm không bao giờ chứa bí mật trước khi khoá quyền.
  2. **Sửa quyền tệp đã có của `start` đặt TRONG `FileLock`:** Chạy `whoami` ngoài khoá (và chỉ khi cần đặt quyền), giữ `FileLock` trong bước chuẩn bị của `start`, gọi `lock_private_acl(path)` một lần trước `atomic_write_private` (để `atomic_write_private` giữ nguyên quyền vừa sửa trên cả Linux lẫn Windows). Mọi lệnh khác (`stop`, `refresh-token`, `supervise_tunnel`, `rotate_token`) không chạy `lock_private_acl` trên tệp đã có.
  3. **Đóng kín cuộc đua đọc trên Windows với `ReplaceFileW`:** Trong hàm đọc 3 trạng thái (§2.2): (a) trên Windows, thử lại 15 × 30 ms cho đúng các mã OS tạm thời (`ERROR_ACCESS_DENIED = 5` khi không phải thư mục, `ERROR_SHARING_VIOLATION = 32`, `ERROR_LOCK_VIOLATION = 33`); (b) khi gặp `NotFound`, kiểm `symlink_metadata(path)` (nếu `Ok` ⇒ symlink gãy ⇒ `lỗi`); nếu chưa rõ và `<path>.lock` đang tồn tại thì đợi/thử lại tối đa như trên (hoặc đọc lại một lượt sau khi `.lock` không còn) trước khi kết luận `chưa có tệp` — giữ nguyên tính chất không tạo thư mục hay tệp khoá khi tệp thật sự chưa tồn tại.
- **Một ca kèm đột biến khoá cả lớp 2:**
  - *Ca nguyên tử đọc/khoá/quyền:* (a) Tạo tệp mới với hàm đặt quyền giả kiểm tra: đường dẫn thật chưa tồn tại **và** tệp tạm tại thời điểm đặt quyền có độ dài 0 byte (chưa chứa bí mật); hàm đặt quyền lỗi ⇒ không còn tệp tạm, đường dẫn thật không tồn tại; (b) Tệp đã có mang quyền sai (`0644` trên Linux, ACL thừa kế trên Windows): `start` chạy đồng thời với luồng ghi nền ⇒ sau khi xong, quyền tệp là `0600` / đúng 3 chủ thể không thừa kế và hàm đặt quyền được gọi đúng 1 lần trong `start`, 0 lần ở lần ghi thường (luồng nền); (c) Tiêm lỗi đọc Windows `raw_os_error = 32/33/5` (hoặc `NotFound` trong khi `<path>.lock` đang tồn tại) ở lần đọc đầu rồi thành công ở lần thử lại ⇒ hàm đọc trả `đọc được` thay vì `lỗi` hay `chưa có tệp`.
  - *Đột biến khoá cả lớp:* đặt quyền trên tệp tạm sau khi ghi bí mật; đưa `lock_private_acl` của `start` ra ngoài `FileLock`; gọi `lock_private_acl` ở mọi lần ghi; bỏ mã `32`/`33` hoặc bỏ kiểm `.lock` khi gặp `NotFound` — mọi đột biến làm ca này đỏ tất định.

---

### Lớp 3 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Bất biến:** Toàn bộ tiêu chí ở §6 phải cô lập hoàn toàn khỏi môi trường thật (không chạm `~/.dkmt`, `~/.gemini`, mạng, PID/tiến trình thật, không race biến môi trường), đo tất định trên cả hai nền, và mỗi quy tắc bắt buộc của §2 phải có ca kèm đột biến làm đúng ca đích đỏ tất định.
- **Mười tám chỗ đã quét (đoạn cô lập `r2:130` + từng tiêu chí `G1`–`G17` ở `r2:134-152`):**
  - Đoạn cô lập `r2:130`: **VỠ** — thiếu tiêm `relay_route()`, `is_ours`, `devtunnel_exe()`, `devtunnel port show/create`, `lock_private_acl`, `dc_entry` (thay cho `env::set_var`), `run_bridge_http_server` / hạn chờ cổng (`F05`).
  - `G1` (`r2:134`), `G2` (`r2:135`, sau khi tiêm `relay_route`/`is_ours`), `G4` (`r2:137`), `G5` (`r2:138`), `G8` (`r2:141`, Rust 1.75+ có sẵn `File::set_modified`), `G9` (`r2:142`), `G16` (`r2:149`), `G17` (`r2:150`): **SẠCH** về cấu trúc phép đo và đột biến.
  - `G3` (`r2:136`): **VỠ một phần** — thiếu kiểm đồng bộ dùng bản trả về của `update_host_state`, thiếu kiểm bỏ qua khi token rỗng (`r2:79`) và khi đĩa chuyển `direct`, thiếu ca đĩa đổi sang token `jwt_exp == None` (`F06`); cần tiêm `is_ours` để `cmd_refresh_token` không gọi `cmd_start` (`F05`).
  - `G6` (`r2:139`) & `G13` (`r2:146`): **VỠ một phần** — thiếu tệp JSON hỏng cho `supervise_tunnel` và `rotate_token` (`r2:94`); G13 chưa kiểm nhánh thư mục cha đã có nhưng tệp chưa có (`F06`).
  - `G7` (`r2:140`) & `G11` (`r2:144`): **VỠ** — đột biến *"gán `localSecret` không kiểm trống"* trong `prepare_state` (Hàng 1) lọt qua cả G7 lẫn G11; G11 cần kiểm thứ tự tắt cầu nối cũ → tắt tunnel cũ → rồi mới sinh cầu nối mới (`F06`).
  - `G10` (`r2:143`, `r2:152`): **VỠ** — vẫn bỏ sót `atomic_write_private(`, thiếu vế dương L6(a) `run_with_timeout(` trong `lock_private_acl` (đột biến `.spawn()?.wait()` lọt qua G10, G14, G17), thiếu lệnh cắt phần trước `#[cfg(test)]` (`F06`).
  - `G12` (`r2:145`): **VỠ một phần** — thiếu tham số hoá hạn chờ cổng 5 giây; chưa phân tách kiểm chặn trước `spawn` vs tắt con khi đĩa đổi trong lúc `spawn`; chưa kiểm lỗi trước khi `bind` (như thiếu `dc_entry`) và giữ `TcpListener` thật (`F06`).
  - `G14` (`r2:147`): **VỠ một phần** — thiếu ca chứng minh `start` chữa quyền tệp đã có (`r2:52`) và chứng minh lần ghi thường không chạy `lock_private_acl` (0 lần) (`F06`).
  - `G15` (`r2:148`): **VỠ nhẹ** — chưa kiểm sự có mặt của dòng/cột (`r2:66`) và chuỗi `url` đánh dấu (`r2:66`) (`F06`).
  - Quy tắc §2.2 (`r2:62`) về vòng thử lại đọc trên Windows (15 × 30 ms): **KHÔNG CÓ CA/ĐỘT BIẾN NÀO** trong G1–G17 (`F06`).

#### F05 · P2 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:130,135-137,142,145-147`.
- **Cơ chế hỏng cụ thể:** Danh sách các việc ra ngoài được gom vào cấu trúc truyền vào ở `r2:130` còn thiếu năm phụ thuộc thực tế đang nằm trong các hàm sản xuất của `supervisor.rs`:
  1. **`relay_route()` (`supervisor.rs:1032-1053`, gọi tại `supervise_tunnel` `supervisor.rs:1085`):** Gọi trực tiếp `EnvCtx::current()`, đọc `~/.dkmt/config.json` thật và gọi `connect_tcp` thật tới proxy doanh nghiệp nếu có. Gọi bước của `supervise_tunnel` trong G2, G4, G9, G12 mà không tiêm `relay_route` sẽ vi phạm chính tuyên bố *"không đọc hay ghi `~/.dkmt`, không gọi `EnvCtx::current()`"* ở `r2:130` và race trực tiếp với bài test nền `cloud_push_runs_only_when_enabled` (`supervisor.rs:1206-1228`, gọi `env::set_var("DKMT_CONFIG_DIR", ...)`).
  2. **`is_ours` (`supervisor.rs:487`, gọi tại `cmd_refresh_token` `supervisor.rs:955`, `supervise_tunnel` `1080`, `stop_tracked` `498`):** Không tiêm `is_ours` khiến `cmd_refresh_token` ở G3 tra PID giả trên HĐH thật ⇒ `is_ours` trả `false` ⇒ `healthy == false` ⇒ nhảy sang gọi `cmd_start` thay vì chạy nhánh xoay token trực tiếp; hoặc trùng ngẫu nhiên PID thật trên máy chạy test.
  3. **`devtunnel_exe()` (`supervisor.rs:367`, gọi `EnvCtx::current().home_dir()` + `find_executable` + Win32 `WinVerifyTrust`) và `devtunnel port show`/`port create` (`supervisor.rs:922-927`):** `r2:130` chỉ nêu `(tạo, hỏi cổng, xin token)`; thiếu tiêm kiểm tìm/xác minh `devtunnel` và `ensure_port` làm G6/G7/G11/G12/G13 trên Linux không có `devtunnel` trả lỗi tìm tệp thay vì chạy vào nhánh đích, hoặc chạy `WinVerifyTrust` thật trên Windows.
  4. **`lock_private_acl` (`supervisor.rs:126`, G14 đã dùng "hàm đặt quyền giả" nhưng `r2:130` chưa đưa vào cấu trúc chung)** và **`env::set_var("DKMT_DC_ENTRY", ...)` (`supervisor.rs:867`)** (cần truyền `dc_entry` trực tiếp cho hàm sinh cầu nối thay vì sửa biến môi trường tiến trình).
  5. **Bước khởi động cầu nối của `run_supervise_daemon` (`find_desktop_commander_entry`, `DesktopCommanderBridge::new`, `run_bridge_http_server_on`) và hạn chờ giữ cổng 5 giây:** cần tiêm để G12 kiểm được cả nhánh cổng bận nhanh (không ngủ 5 giây) lẫn nhánh cổng rảnh mà không chạy vòng lặp HTTP thật.
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:130`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:126,367-372,487-492,867,922-927,955,1032-1053,1080,1085,1183-1186,1206-1228`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 3 bên dưới.

#### F06 · P1 · `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:136,139-140,143-148,152`.
- **Cơ chế hỏng cụ thể:** Nhiều quy tắc bắt buộc ở §2 vẫn để lọt đột biến hoặc hoàn toàn chưa có tiêu chí đo trong G1–G17 (trái `soan-spec` L3 và L6):
  1. **Đột biến ghi đè `localSecret` ở Hàng 1 (`prepare_state`) lọt qua cả G7 lẫn G11:** Trong G7 (`r2:140`), `devtunnel create` giả chỉ ghi `localSecret` và `tunnelId` lên đĩa **sau** khi Hàng 1 (`prepare_state`) đã chạy trên tệp trống; còn Hàng 2 (`r2:87`) chỉ cập nhật `tunnelId` và không hề chạm `localSecret`. G11 (`r2:144`) lại chỉ kiểm giữ nguyên `alias`, `tunnelId`, `allowedHosts` mà bỏ quên `localSecret`. Vì vậy, xoá hoàn toàn chốt `if st.local_secret.trim().is_empty()` (`supervisor.rs:802`) trong `prepare_state` vẫn để cả G7 lẫn G11 **XANH**, phá mục tiêu 3!
  2. **G10 (`r2:143,152`) có hai lỗ quét tĩnh (trái L6):**
     - Vẫn thiếu mẫu `atomic_write_private\(` (đã import sẵn tại `supervisor.rs:13` và đã chỉ rõ ở F06 lượt 1; nền: 2 dòng tại `supervisor.rs:106,585`): một đột biến gọi thẳng `atomic_write_private(state_path, ...)` ở `cmd_start`/`cmd_stop`/`rotate_token` vẫn giữ G10 **XANH**.
     - Thiếu vế dương L6(a) cho hạn 5 giây của `whoami` và `icacls`: G10 chỉ cấm `\.output\(\)` và `\.status\(\)` trong `lock_private_acl`, còn `r2:152` viện dẫn vế dương là G14 và G17 — nhưng một đột biến dùng `Command::new("icacls.exe").spawn()?.wait()` (không có timeout!) vẫn qua lọt cả G10, G14 lẫn G17! Cần thêm vế dương `run_with_timeout\(` (≥ 2 dòng cho `whoami` và `icacls`) và ghi rõ lệnh cắt phần tệp trước dòng `#[cfg(test)]`.
  3. **Tệp JSON hỏng ở `supervise_tunnel` và `rotate_token` (`r2:94`) không có ca kiểm:** G6 (`r2:139`) chỉ kiểm `start`, `stop`, `refresh-token`, `supervise`; G13 (`r2:146`) chỉ kiểm `chưa có tệp` cho hai luồng nền. Đột biến để hai luồng coi tệp JSON hỏng là `Default` (mở tunnel/xin token khi tệp hỏng) giữ toàn bộ G1–G17 **XANH**.
  4. **Ba quy tắc của §2.1–§2.3 không có ca hoặc đột biến nào trong §6:**
     - Thử lại đọc trên Windows khi tệp đang bị thay (`r2:62`, 15 × 30 ms): bỏ hẳn vòng thử lại vẫn xanh 100%.
     - Chữa quyền tệp đã có trong `start` và không gọi `lock_private_acl` ở lần ghi thường (`r2:52`): G14 (`r2:147`) chỉ kiểm kết quả ACL sau lần ghi thứ hai (vốn do `ReplaceFileW` giữ sẵn), không kiểm `start` chữa được tệp đang có quyền sai và không kiểm bộ đếm `lock_private_acl == 0` ở lần ghi thường.
     - Đồng bộ cấu hình máy khách dùng bản trả về của `update_host_state` và bỏ qua khi token rỗng hoặc `direct` (`r2:79`): G3 (`r2:136`) chỉ kiểm không đồng bộ khi ghi lỗi (`G3(e)`), không kiểm token được đồng bộ khớp bản trên đĩa (ví dụ `T3` ở `G3(b)`), không kiểm bỏ qua khi token rỗng hoặc khi đĩa đổi sang `direct`, và không kiểm nhánh đĩa đổi sang token không đọc được hạn (`None`).
     - G15 (`r2:148`): chưa khẳng định thông báo lỗi JSON hỏng có dòng, cột (`r2:66`) và không chứa địa chỉ `url` đánh dấu (`r2:66`).
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:52,62,66,79,86,94,136,139-140,143-148,152`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:13,106,585,802`; `.claude/skills/soan-spec/SKILL.md:36-38,52-75`.
- **Đề xuất vá cả lớp:** Xem khối vá chung của Lớp 3 bên dưới.

- **Đề xuất vá cho CẢ LỚP 3 ở một chỗ (§6):**
  1. Bổ sung vào cấu trúc hàm truyền vào ở `r2:130`: `devtunnel_exe` + `ensure_port`, `is_ours`, `relay_route`, `lock_private_acl`, `dc_entry` truyền qua tham số (bỏ `env::set_var`), hook khởi chạy server cho `run_supervise_daemon` (nhận `TcpListener`), và tham số hoá hạn chờ cổng của `supervise` bên cạnh hạn chờ khoá và nhịp thử lại.
  2. Khép mọi lỗ đột biến trên bảng §6:
     - **G3:** thêm kiểm giá trị truyền vào hàm đồng bộ giả khớp bản `update_host_state` trả về (`T3` ở nhánh b), bỏ qua đồng bộ khi token rỗng hoặc `direct` (nhánh d), và nhánh đĩa đổi sang token không đọc được hạn (`None`).
     - **G6:** thêm `luồng tunnel` và `luồng token` trên tệp rỗng/JSON cụt ⇒ báo lỗi, 0 lần mở tunnel/xin token; thêm kiểm vòng thử lại đọc trên lỗi đọc tạm Windows (qua hàm đọc tiêm hoặc lỗi OS `32`/`33`/`5` + kiểm `.lock`).
     - **G7 & G11:** G11 thêm kiểm `localSecret` đã có trên đĩa không bị ghi đè (đột biến bỏ kiểm trống ở `prepare_state` đỏ tất định), và kiểm thứ tự tắt cầu nối cũ → đọc lại/tắt tunnel cũ → rồi mới sinh cầu nối mới.
     - **G10:** ghi rõ lệnh tách phần trước `#[cfg(test)]`; thêm `atomic_write_private\(` đúng 2 dòng (`save_host_state` và `sync_token_to_local_client_config`, nền: 2); thêm vế dương `run_with_timeout\(` ≥ 2 dòng trong phần `whoami`/`icacls` của `lock_private_acl`.
     - **G12:** tách rõ hai ca cho luồng tunnel (đĩa đã sai điều kiện trước bước ⇒ 0 lần `spawn`; đĩa đổi *trong lúc* `spawn` ⇒ không ghi và tắt đúng con vừa mở), thêm ca `supervise` lỗi trước khi `bind` (`dc_entry` lỗi) không ghi `mcpPid`.
     - **G14:** thêm kiểm tệp tạm có 0 byte lúc gọi hàm đặt quyền; thêm kiểm `start` chữa quyền tệp đã có (`lock_private_acl` gọi 1 lần trong khoá) và lần ghi thường gọi `lock_private_acl` 0 lần.
     - **G15:** thêm `url` đánh dấu vào JSON thử và kiểm thông báo lỗi JSON hỏng có số dòng, số cột.
- **Một ca kèm đột biến khoá cả lớp 3:**
  - *Kiểm tra tổng phủ cô lập & ma trận đột biến §6:* Chạy trọn bộ ca mới trong một tiến trình có `DKMT_CONFIG_DIR`/`HOME`/`USERPROFILE` trỏ vào một thư mục bị chặn ghi và có `config.json` trỏ proxy hỏng, không có `devtunnel` trên `PATH`, song song với `cloud_push_runs_only_when_enabled`, xác nhận 100% ca đạt tất định và bộ đếm `EnvCtx::current()` trong các hàm được kiểm bằng 0; kèm bảng đột biến 1-1 cho từng quy tắc ở §2 (đặc biệt 6 đột biến vừa hở: bỏ kiểm trống `localSecret` ở `prepare_state`, gọi thẳng `atomic_write_private`, `.spawn()?.wait()` trong `lock_private_acl`, tệp JSON hỏng ở hai luồng nền, bỏ thử lại đọc Windows, bỏ kiểm `!is_direct()`/`token.is_empty()` ở đồng bộ máy khách) đều làm đúng ca đích đỏ tất định.

---

### Lớp 4 · `tuan-thu-trinh-bay-dac-ta`

- **Bất biến:** Đặc tả phải tuân đủ `soan-spec` L1–L7 và các ADR trần (`0053`, `0055`, `0060`, `0067`, `0068`, `0069`): `write_set` kham đủ cam kết hành vi (L2), ước lượng kích thước chống đỡ `nang_tran` trung thực (L5, `ADR-0053`), số đo/dẫn chứng đúng chuẩn.
- **Chín chỗ đã quét:**
  1. Dòng khai trần `r2:1-3` (`ADR-0055`, `ADR-0053`, `ADR-0069`): **SẠCH**.
  2. `review_class: sensitive` (`r2:9`) & `windows: required` (`r2:10`): **SẠCH** (khớp `ops/lease_publish.py:55-64,383-408` và `ADR-0060` M3).
  3. §1 `nguon_cap_viec` (`r2:28`, đã có đường dẫn `ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`) & bảng Hiện trạng (`r2:32-40`): **SẠCH**.
  4. §3 `write_set` (`r2:102-103`) đối chiếu `soan-spec` L2: **VỠ** — §2.4 Hàng 4 hứa `supervise` giữ được cổng trước khi ghi `mcpPid`, nhưng `http_server.rs` không có trong `write_set` (`F07`).
  5. §3 ước lượng dòng (`r2:105`) + §7 `nang_tran` (`r2:158`) đối chiếu `ADR-0053` và `soan-spec` L5: **VỠ** — ước lượng 415 dòng (mã 170, test 230) thấp hơn thực tế khoảng 2 lần để giữ `§7 nang_tran: RỖNG` (`F07`).
  6. §5 `muc_tieu` (`r2:120-124`): **SẠCH** về cú pháp ánh xạ tệp (cần cập nhật ánh xạ thêm tệp 3 `http_server.rs` khi mở `write_set`).
  7. §8 `luat_dung` (`r2:162-164`) & §9 `pham_vi_e` (`r2:168`): **SẠCH** (đúng `soan-spec` L7, `ADR-0067`, `ADR-0069`).
  8. §10 `hinh_dang_ke_thua` (`r2:172`): **SẠCH** (đúng `soan-spec` L4 và `ADR-0069` Q3).
  9. §11 `chua_do_duoc` (`r2:176-178`): **SẠCH** (đã có nguyên văn lệnh đo đủ 6 vị trí cổng §20 kèm thời điểm đo, đạt L5 và L6(e)).

#### F07 · P2 · `tuan-thu-trinh-bay-dac-ta`

- **Chỗ trong đặc tả:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:102-105,158`.
- **Cơ chế hỏng cụ thể:**
  1. **Ước lượng dòng thêm ở §3 không trung thực và đang chống đỡ lời khai thẩm quyền `nang_tran: RỖNG` (trái `ADR-0053` và `soan-spec` L5):** `r2:105` ước *"mã 170, test 230, tài liệu 15; tổng khoảng 415, trong trần `ADR-0053` nhưng sát"* và `r2:158` để `§7 nang_tran` là `RỖNG`. Tuy nhiên, `ADR-0053` đếm **dòng thêm** (mọi dòng sửa trong `git diff --numstat` đều là `+1`), và cộng dồn tối thiểu ngay trên yêu cầu của chính r2:
     - **Mã sản xuất trong `supervisor.rs`:** cấu trúc tiêm phụ thuộc ~10–13 hàm + bản thật (`~65–85` dòng); hàm đọc 3 trạng thái + symlink gãy + thử lại Windows + lỗi JSON an toàn dòng/cột (`~45–55` dòng); `update_host_state` + tạo mới không 0 byte + dọn tệp tạm (`~50–65` dòng); `lock_private_acl` Windows `OnceLock` + `run_with_timeout` 5 giây (`~35–45` dòng); helper luật token §2.3 + sửa đồng bộ (`~25–35` dòng); viết lại 7 hàm hiện hữu (`prepare_state`, `cmd_start`, `ensure_tunnel`, `cmd_stop`, `cmd_refresh_token`, `supervise_tunnel` + hàm một bước + thử lại lỗi ghi, `rotate_token` + hàm một bước, `run_supervise_daemon` + giữ cổng, vốn đã ~290 dòng nền tại `supervisor.rs:785-1197`: `~150–200` dòng thêm). Riêng mã sản xuất đã khoảng **370–485 dòng thêm** (gấp hơn 2 lần con số `170` khai ở `r2:105`, tự nó đã chạm trần 450 trước khi viết dòng test nào!).
     - **Test trong `mod tests`:** bộ giả lập `HostOps` + bộ đếm + dựng JWT giả + thư mục tạm (`~70–90` dòng) cộng **14 nhóm ca** (`G1`–`G9`, `G11`–`G15`) phủ trên 50 nhánh (riêng `G3` có 6 nhánh × 3 nơi gọi, `G4` có 5 nhánh × 2 nơi, `G6` có 4 loại hỏng × 5–7 lệnh/luồng, `G11`–`G15` mỗi nhóm nhiều nhánh) đòi tối thiểu **450–650 dòng thêm** (gấp 2–3 lần con số `230`).
     - **Tổng thực tế:** khoảng **835–1.150 dòng thêm** (nén chặt nhất cũng khó dưới 700–850), cộng thêm ~15 dòng ở `http_server.rs` và ~15 dòng ở `devtunnel.md`. So sánh trực tiếp trong cùng kho: `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:127,200-209` cho phạm vi test tương đương (15 nhóm ca T1–T15) đã ước 300 dòng test / 660 dòng tổng và xin `nang_tran: 750` ngay trong §7. Giữ `415` và `nang_tran: RỖNG` ở đây gần như chắc chắn làm phiên thi công chạm điểm dừng E2 của `ADR-0053` giữa chừng và phải quay lại sửa đặc tả + xin duyệt lại — trong khi §9 (`r2:168`) vốn đã phải trình chủ kho duyệt băm (E4), nên xin `nang_tran` thẳng ở §7 không làm tăng thêm lần hỏi chủ kho nào.
  2. **Thiếu `http_server.rs` trong `write_set` (trái `soan-spec` L2):** §2.4 Hàng 4 (`r2:89`) cam kết `supervise` giữ được cổng trước khi ghi `mcpPid`, nhưng `run_bridge_http_server` (`http_server.rs:604`) tự `bind` và không nhận `TcpListener`. Thiếu `http_server.rs` ở `r2:102-103` là lỗi L2 (*"Đặc tả hứa thứ mà write set không kham được"*).
- **Bằng chứng:** `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:89,102-105,158,168`; `ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md:127,200-209`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/supervisor.rs:785-1197`; `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:593-605`; `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md:27-41`; `.claude/skills/soan-spec/SKILL.md:31-35,43-50`.
- **Đề xuất vá cho CẢ LỚP 4 ở một chỗ (§3 và §7):**
  1. Mở rộng `write_set` (§3) thêm `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs` (3/6 tệp theo `ADR-0053`) và chiếu mục tiêu tương ứng ở §5.
  2. Tách bảng ước lượng dòng thêm ở §3 theo từng khối (tiêm phụ thuộc, hàm đọc 3 trạng thái, `update_host_state`/tạo mới/`lock_private_acl`, luật token, viết lại các lệnh & 2 luồng nền, `http_server.rs`, test G1–G15, tài liệu) ra tổng trung thực, và điền khối `nang_tran` đầy đủ 4 trường theo `ADR-0053` ở §7 (`ai_nang`: chủ kho, chưa duyệt — E2, duyệt cùng băm; `can_cu`; `tran_cu`: 6 tệp, 450 dòng thêm; `tran_moi`: 3 tệp, mức phù hợp bảng tách khối, ví dụ 950–1.100 dòng thêm) — **hoặc** thu hẹp phạm vi/tách lát cắt thật sự nhỏ hơn 450 dòng nếu không muốn nâng trần.
- **Phép kiểm và đột biến khoá cả lớp 4:** Đối chiếu cơ học 1-1: (a) mỗi yêu cầu hành vi ở §2 chỉ chạm hàm thuộc tệp có tên trong §3 (`write_set`), không phải thả tài nguyên rồi mượn lại vì thiếu tệp gọi; (b) tổng ước lượng §3 bằng tổng từng khối thành phần (mã nền bị chạm + mã mới + số nhóm ca × định mức tối thiểu) và hễ vượt 450 thì §7 có đủ 4 trường `nang_tran`. *Đột biến:* bỏ `http_server.rs` khỏi §3 hoặc đặt `§7 nang_tran: RỖNG` khi tổng khối vượt 450 ⇒ phép đối chiếu L2/L5/`ADR-0053` đỏ ngay.

---

## Đã kiểm và sạch

- **Khai báo trần và phân lớp (`ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:1-3,7-10`):** Đủ ba dòng `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `ADR-0069` không khai trùng `ADR-0052`; `review_class: sensitive` khớp `_tinh_lop_tu_write_set` trong `ops/lease_publish.py:55-64,383-408`; `windows: required` khớp `ADR-0060` M3 bước 2.
- **Ba ý đã vá thật của F07 (`r2:28,149,178`):** §1 đã dẫn đường dẫn tệp biên nhận S01 (`ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1/VERDICT.md`); G16 đã bổ sung bước tắt cầu nối và tunnel cũ trước khi xoá tệp hỏng; §11 đã ghi nguyên văn lệnh đo `git show origin/master:<tệp> | rg -ci 'cargo|dkmt'` cho đủ 6 tệp cổng của §20 kèm ref và thời điểm đo.
- **Các cải thiện lớn đã đạt ở r2:**
  - §1 (`r2:32-40`): bảng hiện trạng khớp chính xác mã nền `supervisor.rs` (kể cả dòng `cmd_start` dùng lại cầu nối, `save_host_state` tạo 0 byte, lỗi ghi bị bỏ qua ở `rotate_token`).
  - §2.1 (`r2:53-54`): nêu rõ `whoami` và `icacls` phải **chuyển sang** `run_with_timeout` 5 giây; `whoami` tách ra ngoài khoá và nhớ trong tiến trình; hạn chờ khoá 20 giây > ngưỡng bỏ quên 15 giây (`osutil.rs:17`).
  - §2.2 (`r2:64,66`): giữ `status` và `export-client-entry` ở `read_host_state` cũ; cấm chép `serde_json::Error::to_string()` và chỉ báo đường dẫn + dòng/cột (đóng triệt để rò bí mật từ `serde_json`).
  - §2.3 (`r2:70-80`): cốt lõi quy tắc CAS (`disk == token_before_mint`) kết hợp so hạn ngặt giữ được token mới hơn khi xen kẽ và cho phép `--force-refresh` thay token cũ khi đĩa chưa đổi; cấm `Refreshed: true` và cấm đẩy cloud khi không ghi hoặc ghi lỗi; `start` ghi token kể cả khi dùng lại cầu nối.
  - §2.4 (`r2:87-88,91,95-96`): điều kiện `url` đủ 4 vế (`url` trống, `!direct`, cùng `tunnelId`, cùng cổng); ghi `tunnelPid` ngay sau mở đóng cửa sổ 30 giây của `resolve_port_url`; thử lại lỗi ghi mỗi giây ở luồng tunnel; giữ nguyên chủ ý bỏ trường lạ.
  - §6 (`r2:134-135,137-138,141-142,149-150`): các ca G1, G4, G5, G8 (`File::set_modified` có sẵn trên Rust 1.83), G9 (khắc phục bẫy thời gian bằng hạn 50 ms + tín hiệu lỗi lần 1), G16, G17 thiết kế chặt; các số nền G10 đã tự kiểm khớp mã nền (`save_host_state(` = 9 dòng, `read_host_state(` = 8 dòng trong `supervisor.rs`).
  - §8, §9, §10 (`r2:160-172`): đúng `soan-spec` L4, L7, `ADR-0067` và `ADR-0069`.

---

## Không đo được

1. **SHA-256 đặc tả và kiểm tra Git:** Do ràng buộc chỉ đọc không chạy lệnh terminal, reviewer không tự tính `sha256sum` của `ops/specs/dkmt-hostd-ghi-trang-thai-r2.md`, không tự xác minh `HEAD == d4b7700d0e66aa9fd31a9f246084926e403d73a6`, không kiểm quan hệ tổ tiên `bbe8290`/`0536f52`, không chạy `git log --numstat` của `supervisor.rs` và không chạy 3 phép kiểm OID land `first-parent origin/master` của `ADR-0055` và `ADR-0053`.
2. **Đếm đầy đủ `cargo|dkmt` trên 6 tệp cổng ở §11:** Đã đọc trọn `.github/workflows/ops-publish-lease.yml` (0 khớp) và 450 dòng đầu `ops/lease_publish.py` (0 khớp); chưa đọc phần còn lại của `ops/lease_publish.py`, `.github/workflows/ci.yml`, `.claude/dev/packet_loop.py`, `.claude/dev/launcher.py` và `.claude/dev/gate_lifecycle.py`.
3. **Liệt kê toàn cây `.agents/skills/dieu-khien-may-tinh/`:** Chỉ đọc trực tiếp các tệp đã nêu (`supervisor.rs`, `main.rs`, `http_server.rs`, `bridge.rs`, `osutil.rs`, `basics.rs`, `appconfig.rs`, `Cargo.toml`, `devtunnel-host.ps1`, `devtunnel.md`), không chạy liệt kê thư mục để khẳng định không tồn tại tệp ghi `dkmt-host-state.json` lạ ngoài danh sách đã đọc.
4. **Biên dịch, chạy test và số đo thực địa:** Không chạy `cargo test` hay dựng chéo Windows; các số đo thực địa trong đặc tả (`whoami` 29 ms, `icacls` 26 ms, 17/17 trên DESKTOP `756e0da3…`, trạng thái PR `#1863`, Issue `#1871` và lời chốt của chủ kho) được ghi nhận theo văn bản đặc tả, chưa kiểm chứng độc lập.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "2ee1acf04445f7d9b7e8fee208b5bc95d8a08f089f7d00ad3624ab0d93f802f1",
  "luc": "2026-12-24T03:24:00Z",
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
      "muc": "P1"
    },
    {
      "id": "F02",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "muc": "P2"
    },
    {
      "id": "F04",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "muc": "P2"
    },
    {
      "id": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P2"
    },
    {
      "id": "F06",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P1"
    },
    {
      "id": "F07",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [
        "F01",
        "F02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "finding_ids": [
        "F03",
        "F04"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": [
        "F05",
        "F06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": [
        "F07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:86,89-90,93-95,102-103; http_server.rs:604 tự bind cổng ngoài write_set gây khe TOCTOU đè mcpPid và kéo luồng tunnel vào vòng tự giết; r2:93 thay cầu nối trước khi tắt tunnel cũ làm cầu nối mới nhận nhầm tunnelPid cũ (supervisor.rs:1080); ghi tunnelId mới trước ensure_tunnel làm lỗi mạng khiến lần chạy lại dính reusable==true (supervisor.rs:854-857); thiếu kiểm điều kiện Hàng 5 trước spawn."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:72-75,77,79,86; supervisor.rs:514,561-589,1012: chưa cấm đồng bộ máy khách khi trạng thái trên đĩa đã chuyển sang direct (rò connectToken cũ vào mục direct); vế 2 của §2.3 chưa chốt phép so khi đĩa đã đổi và một bên có jwt_exp==None; cmd_start có thể dùng bản trả về có url rỗng nếu supervise_tunnel điền url trước."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:51,60,62; osutil.rs:138: đọc ngoài khoá trên Windows chỉ thử lại ở nhánh lỗi (không nêu mã OS 32/33/5) nên gặp ERROR_FILE_NOT_FOUND tạm thời của ReplaceFileW bị xếp nhầm thành chua_co_tep; r2:51 ghi bí mật vào tệp tạm trước khi khoá quyền trên tệp tạm."
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:52; osutil.rs:101-104,138: start đặt lại quyền tệp đã có ngoài FileLock gây race mới — trên Linux replace_file sao quyền cũ đè ngược chmod 0600, trên Windows icacls không thử lại đụng ReplaceFileW làm lỗi start."
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:130; supervisor.rs:367,487,867,922-927,955,1032-1053,1080,1085,1206-1228: danh sách tiêm phụ thuộc ở §6 bỏ sót relay_route() (gọi EnvCtx::current(), đọc ~/.dkmt/config.json, mở connect_tcp thật và race với cloud_push_runs_only_when_enabled), is_ours (dò PID thật làm hỏng G3 cmd_refresh_token), devtunnel_exe(), port show/create, lock_private_acl và env::set_var DKMT_DC_ENTRY."
    },
    {
      "finding_id_truoc": "F06",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:136,139-140,143-148,152; supervisor.rs:13,106,585,802: đột biến bỏ kiểm trống localSecret ở prepare_state lọt qua G7 và G11; G10 sót atomic_write_private( và thiếu vế dương L6(a) run_with_timeout( (lọt .spawn()?.wait()); G6/G13 sót tệp JSON hỏng ở supervise_tunnel/rotate_token; thiếu ca/đột biến cho thử lại đọc Windows, chữa quyền tệp đã có trong start/0 lần icacls khi ghi thường, đồng bộ dùng bản trả về/bỏ qua token rỗng & direct, và dòng/cột + url ở G15."
    },
    {
      "finding_id_truoc": "F07",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "VÁ HỜ",
      "bang_chung": "ops/specs/dkmt-hostd-ghi-trang-thai-r2.md:102-105,158; ADR-0053; soan-spec L2, L5: đã sửa §1, G16, §11 nhưng ước lượng 415 dòng (mã 170, test 230) để giữ §7 nang_tran RỖNG thấp hơn thực tế khoảng 2 lần (tối thiểu ~835-1150 dòng thêm cho mã sản xuất + 14 nhóm ca/tiêm phụ thuộc), và write_set thiếu http_server.rs cho cam kết giữ cổng ở §2.4 Hàng 4."
    }
  ]
}
```

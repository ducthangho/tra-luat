VERDICT: changes_requested

Băm đặc tả `IN/r1.md` như được giao (tôi không tự tính băm vì chỉ đọc, không chạy lệnh): `ef1ca858b06f693841e1348a710ae8aa0debc250c773addb568a22d8a8c07bd2`.
Vai trò: reviewer độc lập, chỉ đọc, lượt 1 (`dkmt-hostd-test-chap-chon` r1, Issue #1900, nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`).

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Sau bản thử, không ca nào trong `fileguard.rs`, `bridge.rs` và `bridge::fake` đỏ chỉ vì máy chậm hoặc lập lịch trễ | 16 ca (10 `fileguard.rs` + 6 `bridge.rs`) và `bridge::fake`, `Rig`, `Timing`, `node-cham.sh` | F04 (và `sleep(300)` ở F02) | `mo` | P3 |
| `ca-test-mat-rang` | Mọi ca vẫn bắt được mọi lỗi mà nền bắt được; đột biến trong `dot-bien.py` đỏ đúng vì cơ chế đang thử; không thiếu đột biến cho cơ chế vừa sửa | 16 ca đã soi + 11 đột biến trong `IN/dot-bien.py` + `IN/ban-thu.patch` | F01, F02, F03 | `mo` | P2 |
| `ma-phat-hanh-doi` | Bản phát hành không đổi hành vi hay byte ngoài `DKMT_BUILD_ID` (kể cả số dòng thông báo panic); A4 bắt được mọi thay đổi đó | 2 hunk ngoài `#[cfg(test)]`, `build-release.sh`, `build-rust.sh`, `dkmt-hostd/Cargo.toml`, `common/basics.rs`, `dkmt-bin.yml`, A4/A6 | F05 | `mo` | P3 |
| `tuan-thu-trinh-bay-dac-ta` | Đúng dòng khai trần/ADR, Review Class, làn quickfix §10.2.3, `write_set`, L1–L7 của `soan-spec`, tiêu chí đo được có thứ làm nó đỏ, số liệu nhất quán | 175 dòng `IN/r1.md`, đối chiếu `ban-thu.patch`, `PROTOCOL_DA_PHIEN.md`, ADR-0053/0055/0060/0067/0068/0069, `soan-spec` | F06 | `mo` | P3 |

---

## Các finding

### F01 — P2 — `ca-test-mat-rang`
- **Chỗ trong đặc tả:** `IN/r1.md:107` (S5); bản thử `IN/fileguard.rs:1394-1396, 1408-1412`.
- **Cơ chế hỏng:** `first` được lấy ở đầu vòng `for answer` (vòng `"PID: 7"`), tức **trước** câu hỏi `list_sessions` của `"PID: 7"` — sớm hơn lần khởi động lại thứ nhất cả một `restart_gap` (1,5 s) cộng `sleep(300ms)`, thời gian dựng gen 2, lệnh ghi `"free"` và `hang` (150 ms). Khẳng định `assert!(first.elapsed() >= r.guard.timing.restart_gap)` vì thế chỉ đòi **tổng của hai chu kỳ** ≥ **1** `restart_gap`. Mâu thuẫn trực tiếp với lời mô tả ở `IN/r1.md:107` (nói `first` lấy *"trước câu hỏi liền trước lần khởi động lại thứ nhất"*) và chú thích `IN/fileguard.rs:1408`.
- **Kịch bản hỏng 1 (lỗi quên mốc sau lần restart 1 — luôn lọt ở mọi tốc độ máy):**
  - *Trạng thái đầu:* mã `fileguard.rs:731-739` bị lỗi đặt `*last = None;` ngay sau `self.bridge.stop_child(...)`.
  - *Thứ tự việc:* (1) Vòng `"PID: 7"` đặt `first = T0` (`IN/fileguard.rs:1396`). (2) `free_stuck_files` đặt `*last = T0 + δ`, hỏi `"PID: 7"` (`fileguard.rs:735-736`). (3) Test ghi `"No active sessions"` (`IN/fileguard.rs:1404`); `free_stuck_files` đợi đủ 1,5 s từ `T0 + δ`, restart gen 1 → gen 2 rồi đặt `*last = None` — lúc này `first.elapsed()` đã ≥ 1,5 s. (4) Test gọi `hang` 150 ms (`IN/fileguard.rs:1409`); `free_stuck_files` thấy `last == None` nên restart gen 2 → gen 3 **ngay lập tức** (khoảng cách thực ≈ 150 ms ≪ 1,5 s).
  - *Kết quả sai:* `IN/fileguard.rs:1411` (`first.elapsed() >= restart_gap`) và `IN/fileguard.rs:1412` (`current_gen() == Some(3)`) đều **đúng**, ca test xanh giả. Bản nền (`fileguard.rs:1396-1397`) bắt được lỗi này vì ngủ 500 ms sau lần `hang` thứ hai rồi đòi `current_gen() == Some(2)`.
- **Kịch bản hỏng 2 (đột biến `khong_giu_khoang` lọt khi Node khởi động ≥ 1,05 s):**
  - *Trạng thái đầu:* áp đột biến `khong_giu_khoang` (`IN/dot-bien.py:14`, bỏ `|| last.is_some_and(...)` ở `fileguard.rs:731`); chạy với Node khởi động mất ~1 s (đúng mức ở `IN/r1.md:64`).
  - *Thứ tự việc:* (1) Vòng `"PID: 7"` đặt `first = T0`, `asked() > before` qua ngay, ngủ 300 ms (`IN/fileguard.rs:1401`). (2) Đổi `"No active sessions"`, restart gen 1 → gen 2 không đợi gap + ghi `"free"` + dừng mất ≥ 1,05 s. (3) `hang` 150 ms; restart gen 2 → gen 3 xảy ra ngay.
  - *Kết quả sai:* `first.elapsed()` ≥ 300 + 1050 + 150 = 1500 ms ⇒ dòng `1411` và `1412` đều **đúng**, `khong_giu_khoang` thoát xanh.
- **Bằng chứng:** `IN/r1.md:107`, `IN/fileguard.rs:1394-1412`, `fileguard.rs:731-739`, `fileguard.rs:1395-1398` (nền), `IN/dot-bien.py:14`.
- **Đề xuất vá cả lớp:** xem mục dưới F03.

### F02 — P2 — `ca-test-mat-rang`
- **Chỗ trong đặc tả:** `IN/r1.md:106` (S4); bản thử `IN/fileguard.rs:1397-1402`.
- **Cơ chế hỏng:** `wait_for(|| asked() > before)` chỉ chứng minh Node đã **ghi yêu cầu vào `dc.js.log`** (`IN/bridge.rs:1051`), chưa chứng minh Node đã đọc `.sessions`, chưa chứng minh đã gửi trả lời qua stdout, và chưa chứng minh `free_stuck_files` đã nhận kết quả và kết thúc nhánh quyết định `stop_child()` (`fileguard.rs:736-745`). Khoảng ngủ cứng `thread::sleep(Duration::from_millis(300))` (`IN/fileguard.rs:1401`) vừa giữ lại giả định thời gian (trái M1), vừa gây hở trước đột biến khi câu trả lời hoặc OS chậm ≥ 300 ms.
- **Kịch bản hỏng 1 (`mo_lai_khi_con_phien` lọt dưới độ trễ trả lời 300 ms của chính A1 `node-cham.sh 0 300`):**
  - *Trạng thái đầu:* áp đột biến `mo_lai_khi_con_phien` (`fileguard.rs:736` đổi `.is_ok_and(|s| s.is_empty())` thành `.is_ok()`, `IN/dot-bien.py:15`); chạy qua `IN/node-cham.sh:9-10` với `TRE=300`.
  - *Thứ tự việc:* (1) Vòng `"PID: 7"` ghi `.sessions` (`IN/fileguard.rs:1397`). (2) `dc.js` ghi `list_sessions` vào `dc.js.log` ngay lập tức (`IN/bridge.rs:1051`), rồi bị chặn 300 ms bởi `Atomics.wait` trong `console.log`. (3) Test thấy `asked() > before`, ngủ 300 ms (`IN/fileguard.rs:1401`), kiểm `current_gen()` (`IN/fileguard.rs:1402`) khi câu trả lời vừa về hoặc `stop_child()` chưa chạy xong ⇒ vẫn thấy `Some(1)`, **qua** dòng `1402`. (4) Test ghi `"No active sessions"` (`IN/fileguard.rs:1404`); lần restart sai từ `"PID: 7"` đẩy lên gen 2 ⇒ `IN/fileguard.rs:1407` (`current_gen() == Some(2)`) vẫn xanh.
  - *Kết quả sai:* ca test không bắt được lỗi restart khi còn phiên.
- **Kịch bản hỏng 2 (`mo_lai_khi_loi` lọt khi Node trễ giữa ghi log và đọc `.sessions`):**
  - *Trạng thái đầu:* áp đột biến `mo_lai_khi_loi` (`IN/dot-bien.py:16`); máy chậm khiến Node ngưng > 300 ms giữa `fs.appendFileSync(__filename + '.log', ...)` (`IN/bridge.rs:1051`) và `fs.readFileSync(__filename + '.sessions', 'utf8')` (`IN/bridge.rs:1065`).
  - *Thứ tự việc:* (1) Vòng `"ERROR"` thấy `asked() > before`, ngủ 300 ms, kiểm `current_gen() == Some(1)` (đúng vì Node chưa kịp trả lời). (2) Vòng `"PID: 7"` ghi đè `.sessions` (`IN/fileguard.rs:1397`) trước khi yêu cầu cũ của vòng `"ERROR"` đọc tệp. (3) Yêu cầu cũ đọc nhầm `"PID: 7..."` thay vì `"ERROR"`.
  - *Kết quả sai:* nhánh `ERROR` không thực sự được kiểm; đột biến `mo_lai_khi_loi` thoát xanh.
- **Bằng chứng:** `IN/r1.md:106`, `IN/fileguard.rs:1397-1402`, `IN/bridge.rs:1051, 1064-1067`, `fileguard.rs:731-745`, `IN/node-cham.sh:9-10`, `IN/dot-bien.py:15-16`.
- **Đề xuất vá cả lớp:** xem mục dưới F03.

### F03 — P3 — `ca-test-mat-rang`
- **Chỗ trong đặc tả:** `IN/r1.md:137` (A2) và `IN/dot-bien.py:50`.
- **Cơ chế hỏng:** `IN/dot-bien.py:50` chỉ khớp regex tên ca `FAILED` mà không kiểm lý do đỏ (vị trí dòng hoặc chuỗi lỗi mong đợi). Theo `docs/PROTOCOL_DA_PHIEN.md` §10.2.3, *"Mutant chết vì setup/import/permission không chứng minh tính chất"*. Với bản thử hiện tại, 8/11 đột biến không bị F01/F02 vẫn đỏ đúng lý do trên máy nhanh (nhưng `dot-bien.py` không tự canh điều đó). Ngoài ra còn thiếu đột biến cho lỗi quên mốc sau restart 1 (`*last = None`).
- **Bằng chứng:** `IN/dot-bien.py:14-27, 48-52`, `docs/PROTOCOL_DA_PHIEN.md` §10.2.3.

#### Đề xuất vá cả lớp `ca-test-mat-rang` (F01 + F02 + F03) và ca khoá cả lớp
1. **Cho F02 (bỏ hẳn `sleep(300)`):** đổi điều kiện chờ trong vòng `for answer` thành chờ **cả** `asked() > before` **lẫn** `r.guard.gate.try_seal().is_some()` (sau đó thả `Drain` ngay). Vì `free_stuck_files` (`fileguard.rs:734-745`) giữ `sealed` xuyên suốt cả `list_sessions` lẫn `stop_child()`, khi hai điều kiện cùng đúng thì chắc chắn Node đã đọc `.sessions`, đã trả lời và `free_stuck_files` đã xong quyết định (không còn race ghi đè `.sessions`, không phụ thuộc độ trễ trả lời).
2. **Cho F01 (đo đúng khoảng cách giữa restart 1 và restart 2):** thay mốc `first` bên ngoài bằng danh sách mốc `Instant` ghi dưới `#[cfg(test)]` ngay trong `free_stuck_files` khi gọi `stop_child(...)` (hoặc ngay tại lúc `*last = Some(...)` đi tới restart), đặt ở cuối/trong phần `#[cfg(test)]` để không xê dịch dòng mã thật (theo S9), rồi khẳng định `restarts.len() == 2 && restarts[1].duration_since(restarts[0]) >= r.guard.timing.restart_gap`. Cách này miễn nhiễm với tốc độ máy và bắt cả `khong_giu_khoang` lẫn `*last = None` sau restart 1. (Tránh dùng `Date.now()` bên `dc.js` vì độ trễ IPC có thể làm sai lệch hiệu hai mốc.)
3. **Cho F03 (`dot-bien.py`):** thêm đột biến `quen_moc_sau_restart` (chèn `*last = None;` sau `self.bridge.stop_child(...)` ở `fileguard.rs:739`); thêm kiểm chuỗi lỗi/dòng khẳng định đặc trưng cho từng đột biến (vd. `khong_giu_tep_ket` phải thấy `"BUSY"`, `khong_tran_ghi_treo` phải thấy `"wrote"`, `khong_giu_khoang` phải đỏ đúng dòng so `restart_gap`). Có thể chạy thêm `khong_giu_khoang`, `mo_lai_khi_con_phien`, `mo_lai_khi_loi` qua `node-cham.sh` ở mức `1 300` để khoá hẳn hai lớp lỗi trên máy chậm.

### F04 — P3 — `test-phu-thuoc-toc-do-may`
- **Chỗ trong đặc tả:** `IN/r1.md:103` (S1); bản thử `IN/bridge.rs:1234, 1241`.
- **Cơ chế hỏng:** Trong `a_panic_while_starting_frees_the_next_caller`, `echo(&br)` chạy `ensure_ready()` (hạn `INIT_TIMEOUT_MS = 60_000` ở `bridge.rs:17`) rồi mới chạy `call_tool("echo", ...)` (hạn `SLOW_MS = 60_000` ở `IN/bridge.rs:1234`), nên tổng thời gian hợp lệ có thể lên tới `2 * SLOW_MS` (120 s). Tuy nhiên `rx.recv_timeout(Duration::from_millis(SLOW_MS))` (`IN/bridge.rs:1241`) chỉ đợi `1 * SLOW_MS` (60 s). Trên máy cực chậm (vd. khởi động 35 s + trả lời 30 s), `echo` sẽ thành công nhưng test vẫn đỏ vì `recv_timeout`. (Chưa xếp P2 vì 60 s rất rộng và `IN/r1.md:173` đã khai giới hạn hữu hạn.)
- **Bằng chứng:** `IN/bridge.rs:17, 1082, 1234, 1241`.
- **Đề xuất vá cả lớp:** đặt `recv_timeout` ở `IN/bridge.rs:1241` tối thiểu `2 * SLOW_MS + 10_000` (hoặc dùng `s.spawn`/`join` không `recv_timeout` ngắn hơn `INIT_TIMEOUT_MS + call_timeout_ms`, giống các ca khác chỉ dựa vào hạn của `bridge`/`wait_for`). Ca khoá: kiểm lại mọi hạn chờ bọc ngoài `ensure_ready() + call_tool()` trong `bridge.rs` và `fileguard.rs` đều ≥ `INIT_TIMEOUT_MS + call_timeout_ms`.

### F05 — P3 — `ma-phat-hanh-doi`
- **Chỗ trong đặc tả:** `IN/r1.md:139` (A4).
- **Cơ chế hỏng:** `scripts/build-release.sh:10, 36` ghim image container `rust@sha256:540c902e...` và cờ `CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS="-Clink-arg=-Wl,--no-insert-timestamp"` để byte PE không đổi theo thời điểm biên dịch. A4 chỉ ghi *"Dựng `dkmt-hostd.exe` bản phát hành từ nền và từ ứng viên trong cùng một thư mục, cùng `DKMT_BUILD_ID`"* mà không nêu cờ `--no-insert-timestamp` / container ghim (người thi công dựng bằng `cargo build --target x86_64-pc-windows-gnu` trần có thể đỏ oan vì timestamp PE). Ngoài ra A4 chỉ dựng `dkmt-hostd.exe` (Windows), không dựng bản Linux (`#[cfg(unix)]`). Với bản thử hiện tại, không dòng `#[cfg(unix)]` nào bị chạm nên rủi ro thấp.
- **Bằng chứng:** `IN/r1.md:139`, `.agents/skills/dieu-khien-may-tinh/scripts/build-release.sh:10, 36`.
- **Đề xuất vá cả lớp:** ghi rõ lệnh dựng chuẩn của A4 (dùng image ghim và cờ `-Clink-arg=-Wl,--no-insert-timestamp` như `build-release.sh:36`), kèm lưu ý nếu có bản vá chạm nhánh `#[cfg(unix)]` thì phải so thêm bản phát hành Linux. Đột biến giữ nguyên: đổi `500` thành `501` ở `LAST_OUTPUT_GRACE` (hoặc đổi `if cfg!(test)` thành `if !cfg!(test)`).

### F06 — P3 — `tuan-thu-trinh-bay-dac-ta`
- **Chỗ trong đặc tả:** `IN/r1.md:54, 138, 142`.
- **Cơ chế hỏng:** ba điểm chính xác nhỏ trong trình bày:
  1. `IN/r1.md:54` gộp `bridge.rs:1213, 1216` dưới chữ ký *"Node chưa kịp thoát sau 400 ms"*; thực tế `bridge.rs:1213` ở nền là `assert!(wait_for(|| f.log().contains("exit_keeping")));` (chờ ghi log trong 8 s), còn kiểm sau `sleep(400ms)` là dòng `1216`.
  2. `IN/r1.md:138` (A3) viết *"trọn bộ test"* không nêu rõ crate `dkmt-hostd` (ngữ cảnh `IN/r1.md:31, 140` đã hàm ý rõ).
  3. `IN/r1.md:142` ghi ngày `24-12-2026` chung cho câu nhưng thiếu giờ `HH:MMZ` riêng cho A4 và A5 (khác với A1 `20:27Z`, A2 `20:27Z đến 20:30Z`, `IN/r1.md:155` `20:06Z` theo `soan-spec` L5).
- **Bằng chứng:** `IN/r1.md:54, 138, 142`, `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:1213-1216`, `.claude/skills/soan-spec/SKILL.md` L5.
- **Đề xuất vá cả lớp:** tách dòng `1213` khỏi chữ ký 400 ms trong bảng mục 1, ghi rõ tên crate `dkmt-hostd` ở A3, và thêm mốc `HH:MMZ` cạnh A4/A5 ở dòng kết quả bản vá thử.

---

## Đã kiểm và sạch

- **Kích thước diff và khớp bản thử:** Đếm tay từng hunk trong `IN/ban-thu.patch` cho `bridge.rs` (+35/−25, tổng dòng 1233 → 1243 khớp `IN/bridge.rs`) và `fileguard.rs` (+34/−20, tổng dòng 1424 → 1438 khớp `IN/fileguard.rs`); tổng cộng **69 dòng thêm, 45 dòng bớt** khớp `IN/r1.md:154`.
- **Mã phát hành và số dòng panic:** Thay đổi duy nhất ngoài `#[cfg(test)]` là `IN/bridge.rs:19-20` (`if cfg!(test) { 3000 } else { 500 }`, 2 dòng thay 2 dòng, doc comment bị lược khi build release, `strip = true` ở `Cargo.toml:22`); `fileguard.rs` không đổi dòng nào trước dòng 1061. Không xê dịch số dòng ở mã thật. `common/basics.rs:16` xác nhận `BUILD_ID` đọc từ `option_env!("DKMT_BUILD_ID")`.
- **Làn quickfix và `write_set`:** `build-rust.sh:14-29` băm toàn bộ `.rs`, `.toml`, `.lock`, `.html` dưới `rust/`, và `.github/workflows/dkmt-bin.yml` chạy `build-release.sh --check` trên 4 tệp ở `bin/`. Do đó cả 6 tệp phải đổi (vượt trần 3 tệp của làn quickfix ở `docs/PROTOCOL_DA_PHIEN.md` §10.2.3), nên đi packet thường là đúng; 6 tệp exact không wildcard, 69 dòng thêm mã (+ vài dòng `SHA256SUMS`) nằm trong trần `ADR-0053` (6 tệp / 450 dòng thêm).
- **Dòng khai và `soan-spec` L1–L7:** Các dòng khai ở `IN/r1.md:1-4` khớp nguyên văn `soan-spec` §3 (`ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069`, `windows: required`); không kèm dòng `ADR-0052`. `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` đúng `soan-spec` L4, L7 và `ADR-0067` (không đặt ngân sách mềm, không tự đặt điểm hỏi chủ kho, đúng yêu cầu chủ kho duyệt băm vì không thuộc Mission).
- **Số dòng lỗi trên nền (`IN/r1.md:48-56`):** Đối chiếu khớp với nền `fileguard.rs` (`1103`, `1221`, `1259`, `1270`, `1371`, `1383`, `1391`, `1392`, `1397`) và `bridge.rs` (`1181`, `1186`, `1201`, `1213`, `1216`, `1231`).
- **Từng ca còn lại của `fileguard.rs` và `bridge.rs`:**
  - `fileguard.rs`: `replaces_refuses_and_keeps_copies`, `a_change_from_outside_during_the_write_wins`, `writes_directly_when_the_file_cannot_be_swapped`, `two_sessions_never_lose_a_version`, `copies_expire_and_stay_private` (dùng `now` tường minh), `keeps_mode_and_links`, `read_reports_the_hash` đều dùng `SLOW_MS` (60 s), không còn sleep hay hạn ngắn. `a_late_temporary_write_is_harmless` (`too_late: true`, `late_ms: 2000`) vẫn trả `WRITE_TIMEOUT` vì bỏ `timeout_ms` ở `Rig::call`, và khi `second` chạy > 2 s thì lệnh trễ vẫn đã bị loại khỏi `pending.waiting` nên không ghi đè `t.txt`. `four_late_writes_stop_all_writes`: `fileguard.rs:897` gọi `list_sessions(2s)` nhưng có `.unwrap_or_default()`, nên máy chậm vẫn trả `STUCK_WRITE`.
  - `bridge.rs`: `a_running_child_is_left_alone` (dùng tệp cờ `until_gone`, không còn hạn 400 ms), `closing_during_a_start_leaves_no_child`, `one_new_child_for_many_callers`, `last_words_of_a_child_arrive` (giới hạn `LAST_OUTPUT_GRACE` 3 s đã khai ở `IN/r1.md:173`), `a_dead_child_with_an_open_stdout_is_noticed` (`wait_for` 60 s < assert 90 s < hạn lệnh 120 s < `HOLD` 180 s, cháu tự thoát khi xoá thư mục test).
- **`Rig::call` và `timeout_ms`:** `Ticket` được giữ tới cuối `Rig::call` như nền; `timeout_ms` được xử lý bởi `bridge.rs:924-929` (`max(call_timeout_ms, timeout_ms + 10_000)`), không chứa chuỗi `_sha256`.
- **`IN/dot-bien.py` (8 đột biến ngoài F01/F02):** Cả 11 chuỗi `cu` xuất hiện đúng 1 lần trong `IN/fileguard.rs` hoặc `IN/bridge.rs`. Tám đột biến `khong_giu_tep_ket` (`BUSY` sau 60 s), `khong_don_tep_tam` (`wait_for` hết 60 s), `khong_tran_ghi_treo` (`wrote` thay `STUCK_WRITE`), `khong_thay_con_chet` (`wait_for` hết 60 s < 120 s < 180 s), `khong_cho_loi_cuoi` (`unknown` thay `bye`), `hoang_loan_khong_nha` (`Timeout` sau 60 s), `dung_nham_doi` (`old generation`), `mo_lai_du_dang_chay` (`Restarting...` / lệch `current_gen`) đều đỏ đúng lý do.
- **`IN/node-cham.sh`:** Chặn đúng khởi động `node` bằng `sleep` và `console.log` bằng `Atomics.wait`; `exit_keeping_stdout` gọi `process.execPath` (đường dẫn node thật) nên cháu không ngủ gấp đôi lúc spawn. `last_words` dùng `process.stdout.write` trực tiếp nên không bị trễ bởi `tre.js` (phù hợp mục đích đo tranh chấp reader thread).

## Không đo được

- Không tự tính sha256 của `IN/r1.md` (chỉ đọc, không chạy terminal).
- Không chạy `git cat-file` / `git rev-list` kiểm ba phép đo OID land của `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (chỉ đối chiếu trùng chữ với `.claude/skills/soan-spec/SKILL.md`).
- Không chạy lại `_tinh_lop_tu_write_set`, `ai-dang-giu` (`NGƯỜI_GIỮ 0` lúc 20:06Z).
- Không chạy lại số đo thực tế trên ASUS/Desktop, `node-cham.sh`, `dot-bien.py`, `A4` (`fd8c9fbc…`), `A5` (tổng 34 ca toàn crate `dkmt-hostd` — chỉ đọc 10 ca `fileguard.rs` và 6 ca `bridge.rs`), và `A6` (`build-release.sh --check` trên CI).
- Không đọc `supervisor.rs`, `http_server.rs`, `osutil.rs` vì ngoài danh sách đối tượng.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-test-chap-chon",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "ef1ca858b06f693841e1348a710ae8aa0debc250c773addb568a22d8a8c07bd2",
  "luc": "2026-12-24T20:38:40Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "ca-test-mat-rang",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "ca-test-mat-rang",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "ca-test-mat-rang",
      "muc": "P3"
    },
    {
      "id": "F04",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "muc": "P3"
    },
    {
      "id": "F05",
      "class_slug": "ma-phat-hanh-doi",
      "muc": "P3"
    },
    {
      "id": "F06",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": ["F04"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": ["F01", "F02", "F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ma-phat-hanh-doi",
      "finding_ids": ["F05"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F06"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

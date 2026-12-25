VERDICT: approve

Commit đã review: `72e866fa68afa18b3c74179dc5851cb5e8f9f0df` (nền thật: `5d0dbd4b31a77c67c81fc594bf74718291fb122d`; đặc tả neo nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`).
Vai trò: reviewer độc lập, chỉ đọc, lượt 1 review mã (`dkmt-hostd-test-chap-chon` r2, Issue #1900).
Không mở thêm lớp mới vì mọi quan sát đều nằm đúng trong năm lớp đã định.

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào của `bridge.rs`, `fileguard.rs` đỏ chỉ vì máy, đĩa hay Node chậm; hai việc nối nhau không dùng chung một hạn quá sát; lệnh phải thành công không mang hạn ngắn (ngoài hạn hữu hạn 60 s / 3 s khai ở §11) | 16 ca (10 `fileguard.rs` + 6 `bridge.rs`), `Rig::call`, `Rig::by_hand`, `Rig::build`, `bridge::fake` (`SCRIPT`, `wait_for`, `SLOW_MS`), `send_raw_request`, `call_tool`, `status_snapshot`, `free_stuck_files` | F01 | `mo` | P3 |
| `ca-test-mat-rang` | Mọi ca vẫn bắt được lỗi mà nền bắt được; `a_stuck_...`, `a_late_...`, `four_late_...` phân biệt đủ mở lại quá sớm, mở lại khi còn phiên, mở lại khi lỗi, quên mốc sau mở lại, quên mốc mỗi vòng, không bao giờ mở lần hai; không ca nào xanh vì không đo gì | 16 ca đối chiếu với nền qua `IN/diff.patch` + đủ 14 đột biến trong `IN/dot-bien.py` khớp chuỗi nguồn và dòng panic | — | `dong` | — |
| `ma-phat-hanh-doi` | Ngoài `#[cfg(test)]` chỉ được đổi `LAST_OUTPUT_GRACE`, chỉ khi `cfg!(test)`, bản phát hành giữ 500 ms, và số dòng của mã chạy thật giữ nguyên | toàn bộ hunk của `IN/diff.patch` trong `bridge.rs` (dòng 19-20 và từ 1032 trở đi) và `fileguard.rs` (từ 1061 trở đi), `scripts/build-release.sh`, `scripts/build-rust.sh` | — | `dong` | — |
| `test-treo-hoac-ro-ri` | Khi ca đỏ hoặc panic, luồng, tiến trình Node, tiến trình cháu, tệp tạm được dọn; hạn 60 s (và bội số) không biến lỗi thật thành treo vô hạn | `Fake::drop`, `HOLD` trong `exit_keeping_stdout`, `hold` trong `a_running_child_is_left_alone`, `thread::scope` và `thread::spawn` trong cả 16 ca, vòng nền của `FileGuard::new`, `Rig::by_hand` | F02 | `mo` | P3 |
| `pham-vi-va-trinh-bay` | Diff đúng 6 tệp của `write_set`, trong trần `ADR-0053`, chú thích khớp mã, `bin/SHA256SUMS` có dòng nguồn hợp lệ và khác nền | 6 tệp trong `IN/diff.patch`, đếm tay dòng thêm/bớt (`+112 / -51`), toàn bộ chú thích mới/sửa, `bin/SHA256SUMS` đối chiếu `scripts/build-release.sh` | F03 | `mo` | P3 |

## Xét góp ý P3 còn mở từ `IN/dac_ta-2.VERDICT.md` (F07)

- **F07.1 (S8 gán nhầm chỗ gọi `ensure_ready()`):** Trong mã ứng viên, `f.bridge.ensure_ready().unwrap()` nằm đúng ở `a_dead_child_with_an_open_stdout_is_noticed` (`bridge.rs:1222`), **không** nằm ở `last_words_of_a_child_arrive` (`bridge.rs:1203-1215`). Hành vi mã đúng; chỉ câu chữ S8 trong đặc tả đóng băng (`IN/dac-ta.md:124`) là lệch nhẹ (không sửa vì đặc tả đã đóng băng).
- **F07.2 (S1 tính thiếu hai lời gọi trong `handshake()`, biên 0 ms ở `a_panic_...`):** Mã ứng viên vẫn giữ `Duration::from_millis(3 * SLOW_MS)` ở `bridge.rs:1242`, chưa cộng biên dự phòng `+ 10_000` ms. Vẫn là P3, ghi thành **F01**.

## Các finding

### F01 — P3 — `test-phu-thuoc-toc-do-may`
- **Tệp:dòng:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:1242` (liên quan `bridge.rs:782-802` và `bridge.rs:907`).
- **Cơ chế hỏng:** `a_panic_while_starting_frees_the_next_caller` dùng `rx.recv_timeout(Duration::from_millis(3 * SLOW_MS))` (= 180 s). Tuy nhiên `echo(&br)` chạy tuần tự `cmd.spawn()`, rồi `handshake()` gồm **hai** lời gọi có hạn `INIT_TIMEOUT_MS` = 60 s (`initialize` và `tools/list`), rồi lời gọi `echo` có hạn `SLOW_MS` = 60 s; thêm vào đó `send_raw_request` (`bridge.rs:907`) còn có cửa sổ `recv_timeout(Duration::from_secs(1))` khi timeout đua với câu trả lời. Tổng hạn các bước con đạt đúng `180 s + spawn` (tối đa `+ 3 s`), để biên dự phòng 0 ms ở sát ngưỡng hữu hạn.
- **Bằng chứng:** `bridge.rs:17` (`INIT_TIMEOUT_MS = 60_000`), `bridge.rs:782-802` (`initialize` rồi `tools/list`), `bridge.rs:907` (1 s khi đua timeout), `bridge.rs:1242` (`3 * SLOW_MS`); đối chiếu F07.2 trong `IN/dac_ta-2.VERDICT.md`. (Xếp P3 vì trên máy bình thường ba RPC chỉ mất ~200 ms, và `IN/dac-ta.md:117, 184` đã khai hạn `3 * SLOW_MS` và giới hạn hữu hạn.)
- **Đề xuất vá cả lớp:** Khi một phép chờ bao gồm nhiều bước tuần tự (`spawn` + N RPC), đặt hạn ngoài bằng `tổng(hạn các bước con) + biên spawn/lập lịch` (ví dụ `3 * SLOW_MS + 10_000` hoặc `4 * SLOW_MS` ở `bridge.rs:1242`). Khoá cả lớp bằng phép kiểm số học/chú thích ghi rõ từng bước cộng lại so với hạn bao ngoài.

### F02 — P3 — `test-treo-hoac-ro-ri`
- **Tệp:dòng:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:1154-1163`.
- **Cơ chế hỏng:** Trong `a_running_child_is_left_alone`, tệp cờ đồng bộ `hold` chỉ được xoá tường minh ở dòng `1162` (`fs::remove_file(&hold).unwrap()`), không có `Drop` guard. Nếu dòng `1159` (`br.ensure_ready_in_turn().unwrap()`) hoặc dòng `1160` panic khi luồng `busy` đang chờ Node phản hồi (`until_gone: hold`), `thread::scope` bắt buộc phải join `busy` trước khi `Fake::drop` chạy để đóng cầu và xoá `f.dir` (cùng `hold`). Node tiếp tục poll `hold` cho tới khi `call_tool` của `busy` hết hạn `SLOW_MS` (60 s).
- **Bằng chứng:** `bridge.rs:1154-1163` và `bridge.rs:1071` (`if (a.until_gone && fs.existsSync(a.until_gone)) return setTimeout(run, 20)`). (Xếp P3 vì vẫn có trần hữu hạn 60 s và dọn sạch sau khi `Fake::drop` chạy, không treo vô hạn và không rò rỉ.)
- **Đề xuất vá cả lớp:** Bọc tệp cờ đồng bộ trong test bằng một `Drop` guard nhỏ (`fs::remove_file`) ngay sau `fs::write` để khi unwind luồng con kết thúc ngay trong ~20 ms thay vì chờ đủ `SLOW_MS`. Khoá cả lớp bằng ca kiểm giả lập panic trước `remove_file` và đòi `thread::scope` thoát dưới 1 s.

### F03 — P3 — `pham-vi-va-trinh-bay`
- **Tệp:dòng:** `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/fileguard.rs:1146` (đối chiếu `fileguard.rs:735-744`).
- **Cơ chế hỏng:** Chú thích ở `Rig::call` viết `// Shut while Desktop Commander is asked, ended and started again: three limits.` Thực tế trong `free_stuck_files` (`fileguard.rs:735-744`), `drop(sealed)` được gọi ở dòng `743` **trước** `self.bridge.ensure_ready()` ở dòng `744`, nên cổng không còn đóng trong lúc Desktop Commander được khởi động lại (chỉ đóng trong lúc `list_sessions`, `stop_child` và hút `settled`).
- **Bằng chứng:** `fileguard.rs:1146-1147` và `fileguard.rs:735-744`. (Xếp P3 vì hành vi thực tế chỉ làm biên `3 * SLOW_MS` dư hơn so với chú thích, không gây sai hay đỏ giả.)
- **Đề xuất vá cả lớp:** Rà các chú thích mô tả phạm vi giữ khoá/cổng cho khớp đúng vị trí `drop(sealed)` (đổi thành hỏi danh sách phiên và dừng tiến trình con trước khi mở cổng). Khoá bằng rà 1–1 các chú thích trong vùng `fileguard.rs:731-745, 1146`.

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may`:**
  - `fileguard.rs`: `Rig::call` (`fileguard.rs:1136-1160`) chèn `timeout_ms: SLOW_MS` (tương đương 70 s qua `bridge.rs:942`) cho mọi lệnh không có `hang` hay `too_late`, và chờ cổng mở tối đa `3 * SLOW_MS` (180 s). Toàn bộ 7 ca thường (`replaces_refuses_and_keeps_copies`, `a_change_from_outside_during_the_write_wins`, `writes_directly_when_the_file_cannot_be_swapped`, `two_sessions_never_lose_a_version`, `copies_expire_and_stay_private`, `keeps_mode_and_links`, `read_reports_the_hash`) đều dùng `SLOW_MS` (60 s), không còn `sleep` hay hạn ngắn.
  - `a_stuck_direct_write_blocks_only_its_file` (`fileguard.rs:1423-1449`): dùng `Rig::by_hand(150)` không chạy luồng nền, gọi `free_stuck_files` đồng bộ; `Arc::get_mut(&mut r.guard)` (`fileguard.rs:1446`) luôn thành công vì không có bản clone `Arc<FileGuard>` nào khác (`bridge` chỉ giữ `mpsc::Sender<u64>`). `stop_child` gửi token vào kênh `mpsc` không giới hạn trước khi trả về, nên `settled.try_recv()` thấy chắc chắn token mà không đua.
  - `a_late_temporary_write_is_harmless` (`fileguard.rs:1409-1420`): `restart_gap = NEVER` (24 giờ), `late_ms: 2000`, `too_late: true`; vì `*last = Some(Instant::now())` gán trước `list_sessions` (`fileguard.rs:735`), số lần hỏi `list_sessions` luôn `<= 1` bất kể tốc độ máy. `write_beside` (`temp.is_some()`) không giữ khoá tệp đích nên lệnh `second` không bị chặn; `wait_for` chờ tối đa 60 s.
  - `four_late_writes_stop_all_writes` (`fileguard.rs:1451-1461`): `list_sessions(2s).unwrap_or_default()` ở `fileguard.rs:897` vẫn trả `STUCK_WRITE` nếu máy chậm; sau khi đổi sang `No active sessions`, `wait_for` chờ tối đa 60 s.
  - `bridge.rs`: `a_running_child_is_left_alone` dùng tệp cờ `until_gone` thay vì `400 ms`; `closing_during_a_start_leaves_no_child` dùng hook `before_store`; `one_new_child_for_many_callers` dùng `SLOW_MS`; `last_words_of_a_child_arrive` không bị `self.state` chặn luồng đọc (`handle_child_line` không khoá `self.state`), chỉ chịu giới hạn `LAST_OUTPUT_GRACE` 3 s đã khai ở §11; `a_dead_child_with_an_open_stdout_is_noticed` gọi `ensure_ready()` trước, tách rõ `wait_for` 60 s < assert 90 s < hạn lệnh 120 s < `HOLD` 180 s.
- **`ca-test-mat-rang`:**
  - `a_stuck_...`, `a_late_...`, `four_late_...` giữ đủ răng và bổ sung kiểm định tất định cho `khong_giu_khoang`, `quen_moc_sau_lan_mo_lai`, `quen_moc_moi_vong`, `khong_bao_gio_mo_lan_hai`, `mo_lai_khi_con_phien`, `mo_lai_khi_loi`, `khong_giu_tep_ket`, `khong_don_tep_tam`, `khong_tran_ghi_treo`.
  - Mọi chuỗi `cu` của cả 14 đột biến trong `IN/dot-bien.py:14-33` khớp duy nhất trong `bridge.rs` (`547`, `441`, `453`, `557`, `542`) và `fileguard.rs` (`731`, `744-745`, `696`, `736`, `774`, `711-713`, `20`), và mọi `chu` khớp đúng dòng panic mục tiêu (`bridge.rs:1242, 1226, 1210, 1163, 1196`; `fileguard.rs:1445, 1419, 1448, 1434, 1417, 1428, 1416, 1460, 1458`).
  - `a_running_child_is_left_alone` (`until_gone`) và `a_dead_child_...` (`ensure_ready()` + `wait_for`) chặt hơn nền. `Rig::call` chờ cổng mở vẫn đỏ với `"gate"` nếu cổng bị khoá chết.
- **`ma-phat-hanh-doi`:**
  - Thay đổi duy nhất ngoài `#[cfg(test)]` là `bridge.rs:19-20` (2 dòng thay 2 dòng, `if cfg!(test) { 3000 } else { 500 }`), không xê dịch số dòng ở mã thật; `fileguard.rs` không đổi dòng nào trước dòng `1061`.
- **`test-treo-hoac-ro-ri` (phần sạch):**
  - Tiến trình cháu `HOLD` (`bridge.rs:1036, 1060`) kiểm `fs.existsSync(process.argv[1])` (`__filename` = `dc.js`) mỗi 500 ms và tự thoát tối đa sau 180 s; `Fake::drop` đóng bridge và gọi `fs::remove_dir_all(&self.dir)`.
  - Vòng nền `FileGuard::new` chỉ giữ `Weak<FileGuard>` và thoát ngay khi `Rig` drop. `Rig::by_hand` không mở luồng nền. Toàn bộ tệp test tạo ra đều nằm trong `f.dir`.
  - Thời gian tối đa khi đỏ thật ở các ca có hạn mới vẫn hữu hạn (`a_dead_child_...` ~120 s do `thread::scope` chờ `call_timeout_ms` 2×`SLOW_MS`; `a_panic_...` 180 s, luồng tách rời chờ `init_cv` giống nền).
- **`pham-vi-va-trinh-bay` (phần sạch):**
  - `IN/diff.patch` chạm đúng 6 tệp của `write_set` (`IN/dac-ta.md:153-158`).
  - Đếm tay diff văn bản: `bridge.rs` `+36 / -25` (1233 → 1244 dòng), `fileguard.rs` `+76 / -26` (1424 → 1474 dòng), tổng `+112 / -51`, khớp `IN/dac-ta.md:160` và nằm trong trần `ADR-0053`.
  - `bin/SHA256SUMS` có đủ `# build src-a3a9015c80d3` (12 ký tự đầu của `# source a3a9015c80d3...`), `# image` khớp `scripts/build-release.sh:10`, cả 3 băm nhị phân và `source` đều khác nền (`src-f083459c2718`).
  - Các chú thích mới khác (`bridge.rs:19, 1035, 1081, 1228`; `fileguard.rs:1067, 1085, 1134-1135, 1418, 1442`) đều khớp mã.

## Không đo được

- Không chạy lệnh terminal (chỉ đọc), nên không tự chạy `cargo test`, `IN/dot-bien.py` (kết quả 14/14 trong đặc tả là lời khai của người viết mã), `node-cham.sh`, `so-ban-phat-hanh.sh`, `build-release.sh --check` hay các lượt đo trên Windows (ASUS/Desktop) và CI.
- Không tự tính SHA-256 của `IN/dac-ta.md`, `source_sha` của `rust/`, hay 3 tệp nhị phân trong `bin/` (chỉ kiểm cấu trúc `bin/SHA256SUMS` và diff).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-test-chap-chon",
  "loai": "ma",
  "luot": 1,
  "doi_tuong": "72e866fa68afa18b3c74179dc5851cb5e8f9f0df",
  "luc": "2026-12-25T02:05:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "muc": "P3"
    },
    {
      "id": "F02",
      "class_slug": "test-treo-hoac-ro-ri",
      "muc": "P3"
    },
    {
      "id": "F03",
      "class_slug": "pham-vi-va-trinh-bay",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "ca-test-mat-rang",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "ma-phat-hanh-doi",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "test-treo-hoac-ro-ri",
      "finding_ids": ["F02"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "pham-vi-va-trinh-bay",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

KET_LUAN: approve

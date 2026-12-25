VERDICT: approve

Commit đã review: `e4e626012c7ea4af1cd2e88fef5d88cfe78e646c` (nền thật: `5d0dbd4b31a77c67c81fc594bf74718291fb122d`; đặc tả neo nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`; lượt trước: `72e866fa68afa18b3c74179dc5851cb5e8f9f0df`).
Vai trò: reviewer độc lập, chỉ đọc, lượt 2 review mã (`dkmt-hostd-test-chap-chon` r2, Issue #1900).
Đường dẫn mã dưới `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/` được rút gọn thành `bridge.rs` và `fileguard.rs` ở chỗ dẫn chứng dòng ngắn.
Không mở thêm lớp mới vì không phát sinh cơ chế hỏng nào ngoài năm lớp đã định.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| finding | class_slug | nhãn | bằng chứng tự đọc |
|---|---|---|---|
| F01 | `test-phu-thuoc-toc-do-may` | ĐÃ VÁ THẬT | `bridge.rs:1251-1252` nâng hạn chờ ở `a_panic_while_starting_frees_the_next_caller` từ `3 * SLOW_MS` lên `4 * SLOW_MS` (240 s), kèm chú thích nêu đủ ba lời gọi tuần tự (`initialize`, `tools/list`, `echo`) và 1 giới hạn dự phòng. Kiểm `bridge.rs:17` (`INIT_TIMEOUT_MS = 60_000`), `bridge.rs:782-802` (`initialize` rồi `tools/list`), `bridge.rs:907` (cửa sổ 1 s khi đua timeout) và `bridge.rs:942` (`echo` dùng `60_000`): tổng hạn các bước con tối đa 183 s, dư 57 s cho `spawn` và lập lịch. Đổi so với chữ "ba lần" ở S1 đặc tả là chủ ý, đã khai theo đề xuất lượt trước và F07.2 của `IN/dac_ta-2.VERDICT.md`. |
| F02 | `test-treo-hoac-ro-ri` | ĐÃ VÁ THẬT | `bridge.rs:1148-1155` thêm `struct Held(PathBuf)` với `impl Drop` gọi `let _ = fs::remove_file(&self.0);`. Trong `a_running_child_is_left_alone` (`bridge.rs:1163-1173`), `held` được khai báo *bên trong* closure của `thread::scope`, trước `busy`, và `args` sở hữu bản sao chuỗi đường dẫn (không mượn `held`). Khi có panic trước `drop(held)` ở `bridge.rs:1171`, `held` tự drop trong lúc closure unwind *trước* khi `thread::scope` join `busy`, nên Node thấy tệp `hold` biến mất ở vòng 20 ms kế tiếp (`bridge.rs:1071`) thay vì chờ đủ `SLOW_MS` (60 s). |
| F03 | `pham-vi-va-trinh-bay` | ĐÃ VÁ THẬT | `fileguard.rs:1146` đã sửa chú thích ở `Rig::call` thành `// Shut while Desktop Commander is asked for its sessions and ended: well under three limits.`, khớp đúng vị trí `drop(sealed)` tại `fileguard.rs:743` (trước `self.bridge.ensure_ready()` tại `fileguard.rs:744`). |

---

## Xét góp ý P3 từ `IN/dac_ta-2.VERDICT.md` (F07)

- **F07.1 (S8 gán nhầm chỗ gọi `ensure_ready()`):** Mã ứng viên đặt `f.bridge.ensure_ready().unwrap()` đúng ở `a_dead_child_with_an_open_stdout_is_noticed` (`bridge.rs:1231`), không phải `last_words_of_a_child_arrive` (`bridge.rs:1212-1225`). Hành vi đúng; đặc tả đã đóng băng nên câu chữ S8 giữ nguyên.
- **F07.2 (biên 0 ms ở `a_panic_while_starting_frees_the_next_caller`):** Đã xử lý triệt để ở F01 (`4 * SLOW_MS` = 240 s tại `bridge.rs:1252`).

---

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Không ca nào của `bridge.rs`, `fileguard.rs` đỏ chỉ vì máy, đĩa hay Node chậm; hai việc nối nhau không dùng chung một hạn quá sát; lệnh phải thành công không mang hạn ngắn (ngoài hạn hữu hạn 60 s / 3 s đã khai ở §11) | 16 ca (10 `fileguard.rs` + 6 `bridge.rs`), `Rig::call`, `Rig::by_hand`, `Rig::build`, `bridge::fake`, `send_raw_request`, `call_tool`, `status_snapshot`, `free_stuck_files` | — | `dong` | — |
| `ca-test-mat-rang` | Mọi ca giữ nguyên khả năng bắt lỗi như nền; `a_stuck_...`, `a_late_...`, `four_late_...` phân biệt được mở lại quá sớm, mở lại khi còn phiên, mở lại khi câu trả lời lỗi, quên mốc sau lần mở lại, quên mốc mỗi vòng, không bao giờ mở lại lần hai; không ca nào xanh vì không đo gì | 16 ca đối chiếu với nền qua `IN/diff.patch` + đủ 14 đột biến trong `IN/dot-bien.py` kiểm chuỗi nguồn và dòng panic | — | `dong` | — |
| `ma-phat-hanh-doi` | Ngoài `#[cfg(test)]` chỉ được đổi `LAST_OUTPUT_GRACE`, chỉ khi `cfg!(test)`, bản phát hành giữ 500 ms, và số dòng của mã chạy thật giữ nguyên | toàn bộ hunk của `IN/diff.patch` trong `bridge.rs` (dòng 19-20 và từ 1032 trở đi) và `fileguard.rs` (từ 1061 trở đi), `scripts/build-release.sh` | — | `dong` | — |
| `test-treo-hoac-ro-ri` | Khi ca đỏ hoặc panic, luồng, tiến trình Node, tiến trình cháu, tệp tạm được dọn; hạn 60 s và bội số không biến lỗi thật thành treo vô hạn hay làm bộ test chạy quá lâu | `Held::drop`, `Fake::drop`, `HOLD` ở `exit_keeping_stdout`, mọi `thread::scope` và `thread::spawn`, vòng nền `FileGuard::new`, `Rig::by_hand` | — | `dong` | — |
| `pham-vi-va-trinh-bay` | Diff đúng 6 tệp của `write_set`, trong trần `ADR-0053`, chú thích khớp mã, `bin/SHA256SUMS` có dòng nguồn hợp lệ và khác nền | 6 tệp trong `IN/diff.patch`, đếm tay diff văn bản (`+123 / -52` cho Rust, `+5 / -5` cho `SHA256SUMS`), toàn bộ chú thích mới/sửa, `bin/SHA256SUMS` đối chiếu `scripts/build-release.sh` và `scripts/build-rust.sh` | — | `dong` | — |

---

## Các finding

Không còn finding nào mở (`0` P0, P1, P2, P3).

---

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may`:**
  - `bridge.rs`: `SLOW_MS = 60_000` (`bridge.rs:1082`), `wait_for` 60 s (`bridge.rs:1120-1129`). `a_running_child_is_left_alone` dùng tệp cờ `until_gone` thay vì 400 ms; `closing_during_a_start_leaves_no_child` dùng hook `before_store`; `one_new_child_for_many_callers` dùng `SLOW_MS` (8 luồng chờ `init_cv` không hạn ngắn); `last_words_of_a_child_arrive` chỉ chịu `LAST_OUTPUT_GRACE` 3 s (S9, §11); `a_dead_child_with_an_open_stdout_is_noticed` gọi `ensure_ready()` trước (`bridge.rs:1231`), chờ `wait_for` 60 s < assert 90 s < `call_timeout_ms` 120 s < `HOLD` 180 s; `a_panic_while_starting_frees_the_next_caller` dùng `4 * SLOW_MS` = 240 s cho ba RPC tuần tự (`initialize`, `tools/list`, `echo`) cộng biên 57 s.
  - `fileguard.rs`: `Rig::call` (`fileguard.rs:1136-1160`) chèn `timeout_ms: SLOW_MS` (thực tế 70 s qua `bridge.rs:942-946`) cho mọi lệnh không có `hang` hay `too_late`, và chờ cổng mở tối đa `3 * SLOW_MS` (180 s) trong khi cổng chỉ đóng qua `list_sessions` (60 s + 1 s), `stop_child` và hút `settled` (`fileguard.rs:735-743`). Mọi lời gọi trong cả 10 ca đều đi qua `r.call`. Các ca thường dùng `SLOW_MS`; `a_late_temporary_write_is_harmless` dùng `restart_gap = NEVER` (24 giờ), `late_ms: 2000`, `too_late: true`; `a_stuck_direct_write_blocks_only_its_file` dùng `Rig::by_hand(150)` không luồng nền và gọi `free_stuck_files` đồng bộ; `four_late_writes_stop_all_writes` an toàn vì `fileguard.rs:897` gọi `list_sessions(2s).unwrap_or_default()`.
- **`ca-test-mat-rang`:**
  - Đối chiếu đủ 14 đột biến trong `IN/dot-bien.py:14-33`: chuỗi `cu` đều hiện diện duy nhất trong mã nguồn (`bridge.rs:441, 453, 542, 547, 557` và `fileguard.rs:20, 696, 711-713, 731, 736, 744-745, 774`) và chuỗi `chu` khớp dòng panic mục tiêu (`bridge.rs:1172, 1205, 1220, 1235, 1252`; `fileguard.rs:1416, 1417, 1419, 1428, 1434, 1445, 1448, 1458, 1460`).
  - `a_stuck_...` phân biệt tất định `mo_lai_khi_loi` (`fileguard.rs:1434`), `mo_lai_khi_con_phien` (`fileguard.rs:1434`), `khong_giu_khoang` và `quen_moc_sau_lan_mo_lai` (`fileguard.rs:1445`), `khong_bao_gio_mo_lan_hai` (`fileguard.rs:1448`); `a_late_...` bắt `mo_lai_khi_con_phien` (`fileguard.rs:1417`), `khong_giu_khoang` và `quen_moc_moi_vong` (`fileguard.rs:1419`), `khong_don_tep_tam` (`fileguard.rs:1416`). `Arc::get_mut(&mut r.guard).unwrap()` (`fileguard.rs:1446`) luôn an toàn vì `Rig::by_hand` không nhân bản `Arc<FileGuard>`.
  - `a_running_child_is_left_alone` (`until_gone`) và `a_dead_child_with_an_open_stdout_is_noticed` (`ensure_ready()` + `wait_for` + `t0.elapsed() < 90 s`) chặt hơn nền. `fileguard.rs:1234` (`!log.contains("_sha256")`) không bị ảnh hưởng bởi `timeout_ms`.
- **`ma-phat-hanh-doi`:**
  - Hunk duy nhất ngoài `#[cfg(test)]` là `bridge.rs:19-20` (2 dòng thay 2 dòng, `if cfg!(test) { 3000 } else { 500 }`), giữ nguyên số dòng mã thật từ dòng 21 trở đi; `fileguard.rs` không đổi dòng nào trước `#[cfg(test)] mod tests` (`fileguard.rs:1061`).
- **`test-treo-hoac-ro-ri`:**
  - `Held::drop` (`bridge.rs:1148-1155`) xoá tệp `hold` trước khi `thread::scope` join `busy` cả khi unwind lẫn bình thường; `HOLD` (`bridge.rs:1036, 1060`) tự thoát sau tối đa 500 ms khi `Fake::drop` xoá `dc.js`, hoặc tự thoát sau 180 s nếu tiến trình test bị giết cưỡng bức; trên Windows `end_with_this_process` gắn Node vào Job Object `KILL_ON_JOB_CLOSE`. Vòng nền `FileGuard::new` chỉ giữ `Weak<FileGuard>`. Mọi tệp test nằm trong `f.dir`. Thời gian tối đa khi đỏ thật ở các ca có hạn mới đều hữu hạn (`a_dead_child_...` ~120 s, `a_panic_...` 240 s; lúc xanh chỉ ~vài trăm ms). Không thêm test mới nên giữ nguyên tập 34 ca của A5.
- **`pham-vi-va-trinh-bay`:**
  - `IN/diff.patch` chạm đúng 6 tệp của `write_set` (`IN/dac-ta.md:153-158`).
  - Đếm tay từng hunk trong `IN/diff.patch`: `bridge.rs` `+47 / -26` (1233 → 1254 dòng), `fileguard.rs` `+76 / -26` (1424 → 1474 dòng), `bin/SHA256SUMS` `+5 / -5`; tổng mã Rust `+123 / -52` (toàn diff văn bản `+128 / -57`), nằm gọn trong trần `ADR-0053`.
  - `bin/SHA256SUMS` có `# build src-f96dc1209dc9` khớp 12 ký tự đầu của `# source f96dc1209dc9c467...`, `# image` khớp `scripts/build-release.sh:10`, cả 3 băm nhị phân và `source` đều khác nền (`src-f083459c2718`) lẫn lượt 1 (`src-a3a9015c80d3`).
  - Toàn bộ chú thích mới/sửa (`bridge.rs:19, 1035, 1081, 1148, 1237, 1251`; `fileguard.rs:1067, 1085, 1134-1135, 1146, 1418, 1430, 1442`) đều khớp mã.

---

## Không đo được

- Không chạy lệnh terminal (chỉ đọc), nên không tự chạy `cargo test`, `IN/dot-bien.py` (kết quả 14/14 của người viết mã không được coi là bằng chứng độc lập), `node-cham.sh`, `so-ban-phat-hanh.sh`, `build-release.sh --check` (A6), `cargo test -- --list` (A5), hay các lượt chạy xen kẽ trên ASUS/Desktop và CI Windows (A3).
- Không tự tính SHA-256 của `IN/dac-ta.md`, `source_sha` của `rust/`, hay 3 tệp nhị phân trong `bin/` (chỉ kiểm cấu trúc `bin/SHA256SUMS` và diff).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-test-chap-chon",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "e4e626012c7ea4af1cd2e88fef5d88cfe78e646c",
  "luc": "2026-12-25T02:15:13Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [],
  "bang_lop": [
    {
      "class_slug": "test-phu-thuoc-toc-do-may",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "pham-vi-va-trinh-bay",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "bridge.rs:1251-1252 (nâng hạn recv_timeout từ 3 * SLOW_MS lên 4 * SLOW_MS = 240 s, dư 57 s so với 3 RPC 60 s + 3×1 s)"
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "test-treo-hoac-ro-ri",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "bridge.rs:1148-1155, 1163-1173 (struct Held có Drop guard xoá tệp hold trong closure của thread::scope trước khi join busy)"
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "pham-vi-va-trinh-bay",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "fileguard.rs:1146 (chú thích khớp drop(sealed) ở fileguard.rs:743 trước ensure_ready() ở fileguard.rs:744)"
    }
  ]
}
```

KET_LUAN: approve

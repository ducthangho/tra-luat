VERDICT: approve

Băm đặc tả `IN/r2.md` như được giao (tôi không tự tính băm vì chỉ đọc, không chạy lệnh): `29c118c12467217b77b09db679baf55487da673276709311d8e8b0b445d8de37`.
Vai trò: reviewer độc lập, chỉ đọc, lượt 2 (`dkmt-hostd-test-chap-chon` r2, Issue #1900, nền `9e72107b9b027d2e367b0bed6ae0238a442b4428`).

## ĐỐI CHIẾU LƯỢT TRƯỚC

| finding | class_slug | nhãn | bằng chứng tự đọc |
|---|---|---|---|
| F01 | `ca-test-mat-rang` | ĐÃ VÁ THẬT | `IN/fileguard.rs:1086-1104` thêm `Rig::by_hand` đặt `restart_gap = NEVER` (24 giờ, `IN/fileguard.rs:1068`) và không chạy luồng nền. `IN/fileguard.rs:1437-1448` tự gọi `free_stuck_files(&mut last, &settled)`: sau lần mở lại 1 (`last` được gán trước `list_sessions` ở `fileguard.rs:735`), lần treo kế gọi ngay khi `restart_gap = NEVER` đòi `(1, Some(2)), "too early"`; đặt `restart_gap = Duration::ZERO` qua `Arc::get_mut` rồi gọi lại đòi `(0, Some(3)), "after the gap"`. Đã bỏ hẳn mốc `first` bên ngoài và mọi `sleep`, nên bắt tất định cả `khong_giu_khoang`, `quen_moc_sau_lan_mo_lai` lẫn `khong_bao_gio_mo_lan_hai` ở mọi tốc độ máy. |
| F02 | `ca-test-mat-rang` | ĐÃ VÁ THẬT | `IN/fileguard.rs:1431-1439` không còn `wait_for(|| asked() > before)` hay `sleep(300ms)`. Gọi thẳng `r.guard.free_stuck_files(...)` đồng bộ: hàm chỉ trả về sau khi `list_sessions` xong, quyết định `stop_child` xong, `settled` được hút cạn (`fileguard.rs:740-742`) và `ensure_ready()` chạy xong. Không còn đua ghi đè `.sessions` hay cửa sổ 300 ms để `mo_lai_khi_con_phien` / `mo_lai_khi_loi` lọt. |
| F03 | `ca-test-mat-rang` | ĐÃ VÁ THẬT | `IN/dot-bien.py:53-57` trích dòng panic tại `src/{tep}:{dong}` và kiểm đồng thời `set(do) == set(ca)` lẫn chuỗi đặc trưng `chu in do[c]` cho từng ca. Đã thêm 3 đột biến (`quen_moc_sau_lan_mo_lai` dòng 18-19, `quen_moc_moi_vong` dòng 20-21, `khong_bao_gio_mo_lan_hai` dòng 22) thành đủ 14 đột biến (`IN/dot-bien.py:14-33`). Cả 14 chuỗi `cu` đều xuất hiện đúng 1 lần trong `IN/fileguard.rs` hoặc `IN/bridge.rs`. |
| F04 | `test-phu-thuoc-toc-do-may` | ĐÃ VÁ THẬT | `IN/bridge.rs:1242` nâng `recv_timeout` ở `a_panic_while_starting_frees_the_next_caller` từ `SLOW_MS` (60 s) lên `3 * SLOW_MS` (180 s), vượt mức đề xuất tối thiểu `2 * SLOW_MS + 10_000` (130 s) của lượt 1. (Lưu ý nhỏ về câu chữ S1 và khoảng dư 0 ms so với hai lời gọi `handshake` + một lời gọi `echo` được ghi vào F07, P3.) |
| F05 | `ma-phat-hanh-doi` | ĐÃ VÁ THẬT | `IN/r2.md:145` (A4) trỏ tới `IN/so-ban-phat-hanh.sh`, script ở dòng 8-16 xuất đúng cờ `CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS="-Clink-arg=-Wl,--no-insert-timestamp"` khớp `.agents/skills/dieu-khien-may-tinh/scripts/build-release.sh:36`, dùng cùng `DKMT_BUILD_ID` và thư mục tạm cho cả bản Linux lẫn bản Windows (`dkmt-hostd` và `dkmt-hostd.exe`). |
| F06 | `tuan-thu-trinh-bay-dac-ta` | ĐÃ VÁ THẬT | (1) `IN/r2.md:70-71` đã tách `bridge.rs:1213` ("Node chưa kịp nhận lệnh trong 8 s") khỏi `bridge.rs:1216` ("Node chưa kịp thoát sau 400 ms"), khớp nền `bridge.rs:1213, 1216`; (2) `IN/r2.md:144` (A3) đã ghi rõ crate `dkmt-hostd`; (3) `IN/r2.md:150-151` đã ghi giờ `HH:MMZ` đầy đủ cho A4 (`20:58Z đến 21:01Z`, đột biến 501 `21:20Z đến 21:21Z`) và A5 (`21:20Z`). |

---

## Bảng lớp

| class_slug | bất biến | số chỗ đã quét | finding | trạng thái | mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `test-phu-thuoc-toc-do-may` | Sau bản thử, không ca nào trong `fileguard.rs`, `bridge.rs` và `bridge::fake` đỏ chỉ vì máy chậm hoặc lập lịch trễ (trừ các hạn hữu hạn khai ở §11) | 16 ca (10 `fileguard.rs` + 6 `bridge.rs`), `Rig::by_hand`, `Rig::call`, `bridge::fake`, `node-cham.sh` | — | `dong` | — |
| `ca-test-mat-rang` | Mọi ca vẫn bắt được mọi lỗi mà nền bắt được; đột biến trong `dot-bien.py` đỏ đúng vì cơ chế đang thử; không thiếu đột biến cho cơ chế vừa sửa | 16 ca đã soi + 14 đột biến trong `IN/dot-bien.py` + `IN/ban-thu.patch` | — | `dong` | — |
| `ma-phat-hanh-doi` | Bản phát hành không đổi hành vi hay byte ngoài `DKMT_BUILD_ID` (kể cả số dòng thông báo panic); A4/A6 bắt được mọi thay đổi đó | 2 hunk ngoài `#[cfg(test)]`, `IN/so-ban-phat-hanh.sh`, `build-release.sh`, `build-rust.sh`, `dkmt-hostd/Cargo.toml`, `common/basics.rs`, `dkmt-bin.yml` | — | `dong` | — |
| `tuan-thu-trinh-bay-dac-ta` | Đúng dòng khai trần/ADR, Review Class, làn quickfix §10.2.3, `write_set`, L1–L7 của `soan-spec`, đặc tả khớp `ban-thu.patch`, số liệu nhất quán | 186 dòng `IN/r2.md`, đối chiếu `IN/ban-thu.patch`, `PROTOCOL_DA_PHIEN.md` §10.2.3, ADR-0053/0055/0060/0067/0068/0069, `soan-spec` | F07 | `mo` | P3 |

Không mở thêm lớp mới vì mọi vấn đề phát hiện đều thuộc bốn lớp đã định.

---

## Các finding

### F07 — P3 — `tuan-thu-trinh-bay-dac-ta`
- **Chỗ trong đặc tả:** `IN/r2.md:117` (S1), `IN/r2.md:123-124` (S7, S8); đối chiếu `IN/bridge.rs:782-802, 1203-1231, 1242` và `IN/ban-thu.patch:157-166`.
- **Cơ chế hỏng:** Hai chỗ mô tả trong bảng S1–S9 lệch nhẹ so với `IN/ban-thu.patch` và mã `bridge.rs`:
  1. **S8 gán nhầm ca có `ensure_ready()`:** `IN/r2.md:124` viết *"`last_words_…`: tiến trình đã sẵn sàng trước khi gọi lệnh, để thời gian khởi động không nằm trong lúc chờ."* Thực tế trong `IN/ban-thu.patch`, dòng `f.bridge.ensure_ready().unwrap();` được thêm vào **`a_dead_child_with_an_open_stdout_is_noticed`** (`IN/bridge.rs:1222`), **không** phải `last_words_of_a_child_arrive` (`IN/bridge.rs:1203-1215`, nơi chỉ đổi `Fake::new(20_000)` thành `Fake::new(SLOW_MS)`). Kiểm chứng mã thật (`bridge.rs:647`): trong `last_words_of_a_child_arrive`, `status_snapshot()` trả về ngay khi `try_wait()` còn `Ok(None)` nên thời gian khởi động vốn không nằm trong `LAST_OUTPUT_GRACE`; ngược lại `a_dead_child_…` mới là ca cần `ensure_ready()` trước `exit_keeping_stdout` để thời gian khởi động không ăn vào `wait_for(|| f.log().contains("exit_keeping"))`.
  2. **S1 tính thiếu số lời gọi trong `handshake`:** `IN/r2.md:117` giải thích `3 * SLOW_MS` ở `a_panic_…` là *"(khởi động 60 s cộng lệnh 60 s)"* (= 120 s). Thực tế `handshake()` (`IN/bridge.rs:782-802`) gửi **hai** yêu cầu tuần tự với `INIT_TIMEOUT_MS` 60 s (`initialize` và `tools/list`), cộng thêm lệnh `echo` 60 s = đúng **180 s (`3 * SLOW_MS`)**, nên biên hiện tại có 0 ms dự phòng cho `spawn` và lập lịch luồng.
- **Bằng chứng:** `IN/r2.md:117, 123, 124`; `IN/ban-thu.patch:157-166`; `IN/bridge.rs:647, 782-802, 1203-1215, 1222, 1242`.
- **Đề xuất vá cả lớp:** Chỉnh một lượt bảng mục 4 cho khớp từng hunk của `ban-thu.patch`: chuyển câu *"gọi `ensure_ready()` trước khi chạy lệnh"* từ S8 sang S7 (`a_dead_child_…`), và sửa chú thích ở S1 thành *"hai bước khởi động 60 s (`initialize`, `tools/list`) cộng lệnh 60 s"*; tuỳ chọn cộng thêm `10_000` ms vào `recv_timeout` ở `IN/bridge.rs:1242` nếu muốn có dư cho `spawn` (không bắt buộc vì §11 đã khai giới hạn hữu hạn). Phép kiểm khoá: đối chiếu 1–1 từng dòng S1–S9 với các hunk của `ban-thu.patch`.

*(Không nâng F07 lên P2 vì `IN/r2.md:113` đã neo rõ mã packet dựng từ `ban-thu.patch`, và hành vi runtime của `ban-thu.patch` không sai.)*

---

## Đã kiểm và sạch

- **`test-phu-thuoc-toc-do-may` (từng ca và helper):**
  - `fileguard.rs`: `Rig::by_hand(150)` (`IN/fileguard.rs:1086-1104`) không chạy luồng nền; `free_stuck_files` trong `a_stuck_direct_write_blocks_only_its_file` (`IN/fileguard.rs:1423-1449`) chạy đồng bộ, `Arc::get_mut(&mut r.guard).unwrap()` an toàn tuyệt đối vì không có bản clone `Arc<FileGuard>` nào khác (`bridge` chỉ giữ `mpsc::Sender<u64>`). `Rig::call` (`IN/fileguard.rs:1136-1148`) gắn `timeout_ms: SLOW_MS` (70 s thực tế) cho mọi lệnh không mang `hang`/`too_late` và đợi cổng tối đa `3 * SLOW_MS`. `a_late_temporary_write_is_harmless` (`IN/fileguard.rs:1409-1420`) dùng `restart_gap = NEVER`, `late_ms = 2000`, `too_late: true`; ở mã đúng, `restarted` được đặt trước `list_sessions` (`fileguard.rs:735`) nên `list_sessions` luôn `<= 1` bất kể tốc độ máy. `four_late_writes_stop_all_writes` (`IN/fileguard.rs:1451-1461`) dùng `list_sessions(2s).unwrap_or_default()` ở `fileguard.rs:897` nên máy chậm vẫn trả `STUCK_WRITE`. Các ca `replaces_refuses_and_keeps_copies`, `a_change_from_outside_during_the_write_wins`, `writes_directly_when_the_file_cannot_be_swapped`, `two_sessions_never_lose_a_version`, `copies_expire_and_stay_private`, `keeps_mode_and_links`, `read_reports_the_hash` đều dùng `SLOW_MS` (60 s), không còn `sleep` hay hạn ngắn.
  - `bridge.rs`: `a_running_child_is_left_alone` dùng tệp cờ `until_gone` (không theo giờ); `closing_during_a_start_leaves_no_child` dùng hook `before_store`; `one_new_child_for_many_callers` dùng `SLOW_MS`; `last_words_of_a_child_arrive` chỉ chịu giới hạn `LAST_OUTPUT_GRACE` 3 s (đã khai ở §11); `a_dead_child_with_an_open_stdout_is_noticed` có `ensure_ready()` trước, `wait_for` 60 s < assert 90 s < hạn lệnh 120 s < `HOLD` 180 s (cháu tự thoát khi thư mục bị xoá); `a_panic_while_starting_frees_the_next_caller` dùng `3 * SLOW_MS` = 180 s.
  - Ghi chú nhỏ: `IN/fileguard.rs:1443` vẫn không kiểm tra kết quả trả về của lệnh `hang` thứ hai (giống nền), nhưng nếu lệnh không treo thì dòng 1445 `(1, Some(2))` sẽ đỏ ngay. `IN/so-ban-phat-hanh.sh:10-11` không `rm -rf "$tam/rust"` giữa hai lần giải nén và không đặt `trap` dọn `$tam` — vô hại với packet này vì danh sách tệp không đổi.
- **`ca-test-mat-rang` (đủ 14 đột biến):** Kiểm tra từng `cu` trong `IN/dot-bien.py:14-33` đều xuất hiện đúng 1 lần trong `IN/fileguard.rs` hoặc `IN/bridge.rs`, và mọi chuỗi `chu` đều có mặt ở đúng dòng panic dự kiến:
  - `hoang_loan_khong_nha` (`bridge.rs:583` -> panic dòng `1242`, chứa `recv_timeout`),
  - `khong_giu_khoang` (`fileguard.rs:731` -> `STUCK` dòng `1445` `"too early"`, `LATE` dòng `1419` `'"list_sessions"'`),
  - `quen_moc_sau_lan_mo_lai` (`fileguard.rs:744-745` -> `STUCK` dòng `1445` `"too early"`),
  - `quen_moc_moi_vong` (`fileguard.rs:696` -> `LATE` dòng `1419` `'"list_sessions"'`),
  - `khong_bao_gio_mo_lan_hai` (`fileguard.rs:731` -> `STUCK` dòng `1448` `"after the gap"`),
  - `mo_lai_khi_con_phien` (`fileguard.rs:736` -> `STUCK` dòng `1434` `"{answer}"`, `LATE` dòng `1417` `"Some(1)"`),
  - `mo_lai_khi_loi` (`fileguard.rs:736` -> `STUCK` dòng `1434` `"{answer}"`),
  - `khong_giu_tep_ket` (`fileguard.rs:774` -> `STUCK` dòng `1428` `'"STUCK_WRITE"'`),
  - `khong_don_tep_tam` (`fileguard.rs:711-713` -> `LATE` dòng `1416`, `FOUR` dòng `1460` `"no_temp_left"`),
  - `khong_tran_ghi_treo` (`fileguard.rs:20` -> `FOUR` dòng `1458` `'"STUCK_WRITE"'`),
  - `khong_thay_con_chet` (`bridge.rs:647` -> `a_dead_child` dòng `1226` `"status_snapshot"`),
  - `khong_cho_loi_cuoi` (`bridge.rs:660` -> `last_words` dòng `1210` `'"bye"'`),
  - `dung_nham_doi` (`bridge.rs:734` -> `ALONE` dòng `1163` `"busy.join"`),
  - `mo_lai_du_dang_chay` (`bridge.rs:579` -> `ALONE` dòng `1163` `"busy.join"`, `one_new_child` dòng `1196` `'"hi"'`).
  - `free_stuck_files` với `NEVER` và `Duration::ZERO` ở `STUCK` còn bắt cả lỗi viết cứng hằng thời gian (`1 ms`…`∞`, vì `hang` ở dòng 1443 tốn ≥ 150 ms) và lỗi đảo dấu `<` thành `>`. (Lưu ý nhỏ: ở `LATE`, nếu một máy quá chậm khiến `list_sessions` chiếm trọn > 2 s thì `quen_moc_moi_vong` có thể không hỏi kịp lần thứ hai, nhưng trong `dot-bien.py` chạy Linux thường thì vẫn hỏi nhiều chục lần.)
- **`ma-phat-hanh-doi`:** Thay đổi duy nhất ngoài `#[cfg(test)]` là `IN/bridge.rs:19-20` (2 dòng thay 2 dòng, `if cfg!(test) { 3000 } else { 500 }`); `fileguard.rs` không đổi dòng nào trước dòng 1061. Không xê dịch số dòng ở mã chạy thật. `dkmt-hostd/Cargo.toml:22` bật `strip = true`; `common/basics.rs:16` đọc `option_env!("DKMT_BUILD_ID")`. `IN/so-ban-phat-hanh.sh` khớp cờ `--no-insert-timestamp` của `build-release.sh:36` và so cả Linux lẫn Windows.
- **Kích thước diff và tuân thủ đặc tả:** Đếm tay từng hunk `IN/ban-thu.patch`: `bridge.rs` **+36 / −25** (1233 → 1244 khớp `IN/bridge.rs`), `fileguard.rs` **+76 / −26** (1424 → 1474 khớp `IN/fileguard.rs`), tổng **+112 / −51** khớp chính xác `IN/r2.md:160`. Nằm trong trần `ADR-0053` (6 tệp / 450 dòng thêm). Lý do không đi làn quickfix khớp `PROTOCOL_DA_PHIEN.md` §10.2.3, `build-rust.sh:14-29` và `.github/workflows/dkmt-bin.yml:36`. Dòng khai `IN/r2.md:1-4`, `luat_dung`, `pham_vi_e`, `hinh_dang_ke_thua` khớp `soan-spec` L1–L7, §3–§4, `ADR-0067` và `ADR-0069` (`revision: 2 ≤ 3`). Toàn bộ số dòng chữ ký lỗi ở `IN/r2.md:62-74` khớp mã nền.

## Không đo được

- Không tự tính sha256 của `IN/r2.md` (chỉ đọc, không chạy lệnh).
- Không chạy `git cat-file` / `git rev-list` để kiểm 3 phép đo OID land của `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (chỉ đối chiếu trùng chữ với `.claude/skills/soan-spec/SKILL.md`).
- Không chạy lại `_tinh_lop_tu_write_set` và `ai-dang-giu` (`NGƯỜI_GIỮ 0` lúc `20:06Z 24-12-2026`).
- Không chạy lại các số đo thực tế trên ASUS/Desktop, `node-cham.sh`, `dot-bien.py` (14/14), `so-ban-phat-hanh.sh` (`fd8c9fbc…`, `5c4ead52…`, đột biến 501), `A5` (tổng 34 ca toàn crate `dkmt-hostd` — chỉ đọc 10 ca `fileguard.rs` và 6 ca `bridge.rs`), và `A6` (`build-release.sh --check` trên CI).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-test-chap-chon",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "29c118c12467217b77b09db679baf55487da673276709311d8e8b0b445d8de37",
  "luc": "2026-12-24T21:50:18Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F07",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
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
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F07"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "ca-test-mat-rang",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/fileguard.rs:1086-1104, 1437-1448 (Rig::by_hand, restart_gap = NEVER rồi Duration::ZERO, gọi free_stuck_files đồng bộ)"
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "ca-test-mat-rang",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/fileguard.rs:1431-1439 (bỏ wait_for asked() và sleep(300ms), gọi thẳng free_stuck_files đồng bộ)"
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "ca-test-mat-rang",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/dot-bien.py:14-33, 53-57 (kiểm cả tập ca lẫn chuỗi đặc trưng dòng panic; thêm 3 đột biến thành 14)"
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "test-phu-thuoc-toc-do-may",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/bridge.rs:1242 (recv_timeout nâng từ SLOW_MS lên 3 * SLOW_MS = 180 s)"
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "ma-phat-hanh-doi",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:145 và IN/so-ban-phat-hanh.sh:8-16 (cờ --no-insert-timestamp khớp build-release.sh:36, so cả Linux và Windows)"
    },
    {
      "finding_id_truoc": "F06",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:70-71 (tách bridge.rs:1213 khỏi 1216), IN/r2.md:144 (nêu crate dkmt-hostd), IN/r2.md:150-151 (ghi giờ HH:MMZ cho A4/A5)"
    }
  ]
}
```

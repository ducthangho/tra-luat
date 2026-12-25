VERDICT: approve

- **Đối tượng:** `IN/r2.md` (`dkmt-hostd-tu-phuc-hoi`, Issue #1907, revision 2)
- **Băm đặc tả như được giao:** `758e583bdd0c303628cc1c779920817050af99eab6921fcf1f4445bf0ebbfb39` (tôi **không** tự tính lại băm vì phiên chỉ đọc tệp, không chạy lệnh terminal)
- **Nền đối chiếu:** clone kho tại `9e72107b9b027d2e367b0bed6ae0238a442b4428`; lượt trước `IN/dac_ta-1.VERDICT.md`; phần đổi `IN/r1-r2.patch`; đặc tả đi trước `IN/r3-1902.md` (#1902), `IN/r2-1900.md` (#1900); sự cố gốc `IN/issue-1907.md`.
- **Reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` (chỉ đọc; không chạy terminal, không ghi hay sửa tệp).

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding lượt 1 | Lớp | Mức lượt 1 | Nhãn | Bằng chứng `tệp:dòng` |
|---|---|---|---|---|
| F01 | `dung-ban-cu-truoc-khi-co-ban-moi` | P2 | ĐÃ VÁ THẬT | `IN/r2.md:92` (§2.1 mục 1: chốt gói một lần, truyền nguyên sang `supervise` qua `DKMT_DC_ENTRY`, sửa `cmd_refresh_token` chuyển tiếp `dc_entry` vốn bị rơi ở `supervisor.rs:1017-1025`); `IN/r2.md:199` (ca `T1b` kiểm cả hai đường với đột biến bỏ chuyển tiếp và cho `supervise` tự tìm lại). |
| F02 | `dung-ban-cu-truoc-khi-co-ban-moi` | P2 | ĐÃ VÁ THẬT | `IN/r2.md:95-98` (§2.1 mục 4–5: mở thử chạy **trước** lần đọc lại và phép so nơi 2 nên không nới khe trước `stop_bridge` trái `IN/r3-1902.md:139,196`, giữ nguyên 12 dòng `.check(` của G18 ở `IN/r3-1902.md:562`, và không dừng cầu nối mới mở khi đầu lệnh chưa mở thử; G7 ở `IN/r3-1902.md:394,451` không bị vỡ vì mở thử không ghi/dừng/sinh/đồng bộ/đẩy); `IN/r2.md:205-206` (ca `T5b`, `T5c`). |
| F03 | `dung-ban-cu-truoc-khi-co-ban-moi` | P3 | ĐÃ VÁ THẬT | `IN/r2.md:94` (§2.1 mục 3: hết hạn mà chưa có lỗi thì ghi `Desktop Commander did not start within 60s`, khắc phục việc `wait_for_ready_with_timeout` chỉ trả `bool` ở `bridge.rs:527-538` và `last_error` rỗng khi `handshake` treo ở `bridge.rs:771-795`); `IN/r2.md:203` (ca `T4c`). |
| F04 | `bao-khoe-gia` | P3 | ĐÃ VÁ THẬT | `IN/r2.md:121` (§2.2: gộp "đang chờ" và "số nhịp hụt" dưới một khoá gắn với `gen_id`, luồng nhịp giữ `Weak` như `ReaderEnd` ở `bridge.rs:400`, câu `lastError` của trạng thái im tính từ số nhịp hụt chứ không ghi vào `last_error`); `IN/r2.md:135` (§2.3: chấp nhận phần I/O bản lưu thừa của `FileGuard` tại `fileguard.rs:885-935`); `IN/r2.md:214,220` (ca `T9`, `T16`). |
| F05 | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | P2 | ĐÃ VÁ THẬT | `IN/r2.md:190-229` (§6 viết lại): đủ `T1b`, `T2b`, `T4a/b/c`, `T5b`, `T5c`; `T10` thêm kiểm ở nhịp 39 và `settled` của `FileGuard`; `T13` đổi sang kiểm không đọc đồng hồ kèm phép quét tĩnh; `T6`/`T7` kiểm `ok: true`, `< 1 s`, `lastError` có `45 s`, `list_devices` `Degraded`; `T9` gỡ cả hai chỗ đưa số về 0; `T15` kiểm khi `close()`; `T18` nối dòng đoạn văn (L6b, khớp `scripts/test_dkmt.py:937-946`) và phủ `(6|sáu) giờ` (L6d); viện dẫn cô lập #1902 §6.1 và bước dựng `dkmt-hostd` trên Linux như `.github/workflows/dkmt-bin.yml:50`. Phần hở nhỏ mới phát hiện ở `T9` và mô tả DC giả được tách thành `F07` (P3). |
| F06 | `tuan-thu-trinh-bay-dac-ta` | P3 | ĐÃ VÁ THẬT | `IN/r2.md:10` (thêm giờ `00:58Z 25-12-2026`); `IN/r2.md:171` (§4 `Thứ tự` nhắc `dkmt-hostd-ghi-trang-thai-tai-lieu` cùng sửa `references/devtunnel.md`); `IN/r2.md:229` (lệnh `python .claude/dev/packet_loop.py doctrine-scan --root .` đầy đủ); `IN/r2.md:250` (§8 `luat_dung` dòng E2 đủ 3 yếu tố của `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:30`). |

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dung-ban-cu-truoc-khi-co-ban-moi` | `start` và `refresh-token` không dừng host đang chạy khi chưa thấy một DC mới bắt tay được đúng gói `supervise` sẽ dùng; trình tự khớp bước 3–7 của #1902; DC thử không làm hại host đang chạy | 9 | — | `dong` | null |
| `bao-khoe-gia` | `mcpReady` chỉ `true` khi DC còn trả lời gần đây; khi im, lệnh mới bị từ chối trước khi gửi (`executed: false`, `stage: "bridge_init"`) và không giết DC sớm; khi hỏng thì tự thay DC; không đua giữa luồng nhịp, luồng đọc, `retire`, `close`, `drain` và `FileGuard` | 15 | — | `dong` | null |
| `canh-qua-thua` | Tác vụ canh chạy 30 phút một lần, báo `IntervalMin: 30`, tài liệu khớp, không còn `HOURLY`/`IntervalH`/`mỗi 6 giờ` ở chỗ đổi | 5 | — | `dong` | null |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mọi quy tắc ở §2 có ca cô lập và đột biến thật sự làm đỏ đúng ca vì đúng vế đo; mô tả đồ giả đủ chế độ cho mọi ca | 21 | F07 | `mo` | P3 |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai trần, đủ mục bắt buộc `soan-spec` §4, `write_set`/L2, `nang_tran`, `pham_vi_e`, `luat_dung`/L7, thứ tự và số liệu nhất quán | 12 | — | `dong` | null |

*(Lưu ý theo `ADR-0069` Q5 ràng buộc chéo 3: trong khối JSON `verdict_lop.v1` cuối báo cáo, `bang_lop` chỉ gồm 4 lớp đang `mo` ở lượt 1 và/hoặc có finding lượt 2 — không đưa `canh-qua-thua` vì lớp này đã `dong` từ lượt 1 và không có finding mới.)*

Không cần mở lớp mới vì finding `F07` nằm đúng cơ chế của lớp `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`.

---

## Chi tiết finding

### F07 — P3 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`
- **Chỗ trong đặc tả:** `IN/r2.md:190` (§6 `Đồ giả và cô lập`), `IN/r2.md:203` (`T4b`/`T4c`), `IN/r2.md:214` (`T9`).
- **Cơ chế hỏng:** Có ba kẽ hở nhỏ ở mức viết ca/mô tả đồ giả (không làm sai hành vi khi thi công đúng §2, nên chỉ ở mức P3):
  1. **Đột biến thứ ba của `T9` (`ghi câu im vào last_error`) không làm `/health` đỏ.** `T9` viết `mcpReady: true, không còn lastError` (đúng tên trường JSON của `/health` ở `http_server.rs:420,428`). Nhưng `http_server.rs:427-429` chỉ gắn `"lastError"` khi `!ready && !last_error.is_empty()`. Sau khi DC trả lời lại (`ready == true`), `/health` tự ẩn `"lastError"` ngay cả khi `self.last_error` vẫn mang chuỗi im. Muốn đột biến `ghi câu im vào last_error` chắc chắn làm `T9` đỏ thì `T9` phải kiểm thêm `bridge.status_snapshot().3.is_empty()`.
  2. **Mô tả DC giả ở `IN/r2.md:190` thiếu chế độ lỗi `tools/list` dùng cho `T4b`.** Đoạn ấy liệt kê `ping`, tệp cờ ngừng trả lời, chỉ nhả byte không xuống dòng, và không trả lời `initialize`, nhưng chưa nhắc chế độ lỗi ở `tools/list` mà `T4b` (`IN/r2.md:203`) đòi.
  3. **Ghi chú kỹ thuật cho `T4c`:** trong `bridge.rs:527-538`, `wait_for_ready_with_timeout` sinh luồng tách rời (`thread::spawn`) không `join`; nếu hàm mở thử dùng thẳng hàm ấy rồi gọi `close()`, có thể xảy ra trường hợp `close()` trả về trước khi luồng kia xong `cmd.spawn()`/`kill()`/`wait()` ở `bridge.rs:699-706`, và nếu đọc `status_snapshot().3` sau `close()` thì `retire` (`bridge.rs:581-625`) sẽ ghi đè `last_error` thành `"Bridge shutting down"`. Hàm mở thử nên giữ tay cầm `join` luồng khởi động và đọc `last_error` trước khi gọi `close()`.
- **Bằng chứng `tệp:dòng`:**
  - `IN/r2.md:190`, `IN/r2.md:203`, `IN/r2.md:214`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/http_server.rs:409-429`
  - `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs:527-538`, `bridge.rs:581-625`, `bridge.rs:699-706`
- **Đề xuất vá cả lớp:** Khi thi công (hoặc nếu mở revision mới), thêm `status_snapshot().3.is_empty()` vào vế đo `T9`, bổ sung chế độ lỗi `tools/list` vào đoạn mô tả DC giả ở `IN/r2.md:190`, và ghi rõ `T4c` đọc `last_error` trước `close()` / `join` luồng khởi động. *(Ghi chú nhỏ không xếp finding: ở `IN/r2.md:96`, phần ngoặc `(đầu lệnh không có cầu nối nào, giờ có)` nên hiểu theo vế chính là đầu lệnh không có cầu nối còn là tiến trình của ta (`is_ours == false`) nhưng bản đọc lại có.)*

---

## Đã kiểm và sạch

- **`dung-ban-cu-truoc-khi-co-ban-moi` (cả lớp):**
  - `main.rs:137-139` đã nạp `DKMT_DC_ENTRY` vào `o.host.dc_entry` trước khi gọi `cmd_start`/`cmd_refresh_token`; `supervisor.rs:924-926` chỉ còn cần ghi đường dẫn đã chốt qua seam thay vì chỉ khi `!opts.dc_entry.is_empty()`; `supervisor.rs:1242` và `bridge.rs:116-127` giữ đúng thứ tự tìm gói.
  - `§2.1` đặt mở thử trước lần đọc lại và phép so nơi 2, không thêm `.check(` (giữ nguyên 12 dòng ở `IN/r3-1902.md:562`), và không dừng cầu nối mới xuất hiện mà lệnh chưa mở thử.
  - Không có cầu nối cũ thì bỏ qua mở thử (`T5`); `--force` không bỏ mở thử (`T3`, khớp `IN/r3-1902.md` §0.2 mục 3); `cmd_stop` không đổi.
  - Khi `reusable == false` do DC im (`mcpReady: false`), `cmd_start` vẫn mở thử trước, thiếu/hỏng gói thì báo lỗi và giữ host cũ kể cả với `--force`.
- **`bao-khoe-gia` (cả lớp):**
  - Đã đối chiếu toàn bộ điểm đọc trạng thái sẵn sàng trong `bridge.rs` (`status_snapshot:449-476`, `build_list_devices_result:495`, `wait_for_ready_with_timeout:527-538`, `ensure_ready:541-565`, `call_tool:942`, `list_sessions:961`), `http_server.rs` (`initialize`/`tools/list:312-322`, `list_devices:367-370`, `health_payload:409-429`, `shut_down:495-512`), và `fileguard.rs` (`free_stuck_files:677-695`, `run:793-813`, `write:885-935`).
  - Tách hai câu hỏi giúp `/health` trả ngay (`mcpReady: false`, `ok: true`) mà không chờ 1,5 s và không giết DC sớm; `call_tool` từ chối trước khi gửi với `executed: false`, `stage: "bridge_init"` và `FileGuard::run` dọn tệp tạm/nhả khoá mà không đánh dấu `late`.
  - Đua giữa luồng nhịp, luồng đọc, `retire`, `close`, `drain` và `FileGuard` đều an toàn: `(waiting, missed)` cùng khoá theo `gen_id`; luồng nhịp giữ `Weak`; gửi `ping` trên luồng riêng; `retire` gọi `st.child.kill()` trước `lock(&st.link.stdin).take()` và `st.child.wait()` trước `report_settled`; `shut_down` trả 409 khi `list_sessions` lỗi/hết hạn và mở lại cổng.
  - Tương thích router (`dkmt-router/src/router.rs:1165` đọc `executed: false` và `stage`, `mcpReady === true`), không phải sửa router.
  - Không mâu thuẫn với `IN/r2-1900.md` (các ca của #1900 không rút ngắn nhịp 15 s).
- **`canh-qua-thua` (cả lớp):**
  - `scripts/devtunnel-host.ps1:887` (`/SC HOURLY /MO 6`), `:906` (`IntervalH = 6`), `:893-899` (thiết lập pin giữ nguyên) và `references/devtunnel.md:155` (`mỗi 6 giờ`) khớp chính xác §2.4, `T17` và `T18`.
  - Việc không dùng `conhost.exe --headless` vì nuốt mã thoát 7 là nhất quán với §1.2.
- **`tuan-thu-trinh-bay-dac-ta` (cả lớp):**
  - Ba dòng khai đầu tệp `IN/r2.md:1-3` đúng `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`, `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, `tran_dung_som: ADR-0069` (không thêm `ADR-0052`).
  - Đủ mọi mục bắt buộc `soan-spec` §4; `write_set` đúng 10 đường dẫn tường minh khớp M1–M4 (L2); `review_class` có giờ đo UTC; `luat_dung` đủ yếu tố E2 (L7) và không có ngân sách mềm; `pham_vi_e` khai E4, không E5; `hinh_dang_ke_thua` là `khong_ap_dung` (L4); `Thứ tự` đủ #1900, #1902, #1875 và `dkmt-hostd-ghi-trang-thai-tai-lieu`; số liệu ngưỡng (15 s, 3 nhịp = 45–60 s, 40 nhịp ≈ 10 phút, mở thử 60 s, lịch 30 phút, ước lượng 140+300 ≤ 450 dòng) nhất quán giữa §0.1, §1.2, §2.2, §2.4, §2.5, §6, §7.
  - Phép kiểm `T17`/`T18` đáp ứng L6 (vế dương + vế âm, nối dòng đoạn văn theo `scripts/test_dkmt.py:937-946`, phủ `(6|sáu) giờ`); `T13` có phép quét tĩnh không bị ngắt dòng kèm ca hành vi và đột biến.

## Không đo được

- Băm SHA-256 thực tế của `IN/r2.md` (phiên chỉ đọc tệp, không chạy lệnh terminal).
- Mọi số đo trên máy thật ở §1.2 (DC 0.3.9 trên Linux; thời gian khởi động và `ping` trên ASUS/Desktop; thời gian `devtunnel-host.ps1 -Action status`; thử nghiệm `conhost.exe --headless`).
- Việc mở một DC riêng thử trên Windows có chạm tệp/trạng thái dùng chung nào bên trong gói npm `@wonderwhy-er/desktop-commander` đang chạy hay không (gói này nằm ngoài kho).
- Khối `nang_tran` (§7) đang chờ chủ kho duyệt và chưa có bản thử (theo đề bài, không xếp là lỗi).
- Nguyên nhân gốc DC treo lúc 21:28Z 24-12-2026 và việc tác vụ canh có dừng host lúc 23:32Z hay không.
- Có tác vụ hợp lệ nào của DC giữ luồng chính quá 45 giây không; cửa sổ loé khi tác vụ canh chạy trên Windows.
- Kết quả chạy `tl.py --selftest`, `test_dkmt.py`, `cargo test --locked`, `dkmt-bin.yml`, `git diff --check`, `doctrine-scan`, các đột biến và đo tay (a)/(b) trên bản ứng viên (chưa có mã).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-tu-phuc-hoi",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "758e583bdd0c303628cc1c779920817050af99eab6921fcf1f4445bf0ebbfb39",
  "luc": "2026-12-25T01:22:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F07",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "bao-khoe-gia",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": ["F07"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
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
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:92,199; supervisor.rs:1017-1025"
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:95-98,205-206; IN/r3-1902.md:139,196,394,451,562"
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "dung-ban-cu-truoc-khi-co-ban-moi",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:94,203; bridge.rs:527-538,771-795"
    },
    {
      "finding_id_truoc": "F04",
      "class_slug": "bao-khoe-gia",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:121,135,214,220; bridge.rs:400; fileguard.rs:885-935"
    },
    {
      "finding_id_truoc": "F05",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:190-229; scripts/test_dkmt.py:937-946; .github/workflows/dkmt-bin.yml:50"
    },
    {
      "finding_id_truoc": "F06",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:10,171,229,250; docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md:30"
    }
  ]
}
```

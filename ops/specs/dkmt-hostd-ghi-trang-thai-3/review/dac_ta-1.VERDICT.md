VERDICT: changes_requested

- Đặc tả được review: `IN/r1.md` (`dkmt-hostd-ghi-trang-thai-3` r1, Issue #1902), băm `sha256` như được giao: `cb55604fdfd9c2dfa5fb8bef8ff7639236c30a7d9d299a2bc5f0c1dd9c27b735` (tôi không chạy lệnh terminal nên không tự tính lại băm; chỉ đọc tệp và không sửa bất kỳ tệp nào).
- Nền đối chiếu: clone kho tại `master` `9e72107b9b027d2e367b0bed6ae0238a442b4428`, bản cũ `IN/r4-1874.md`, bản thử `IN/supervisor.rs`, `IN/http_server.rs`, `IN/osutil.rs`, `IN/bridge.rs`, `IN/fileguard.rs`.

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối; §2 không trôi khác `r4-1874.md` | 12 nơi so danh tính + 14 hàng chuyển trạng thái + 10 mục §2.1–§2.10 | — | `dong` | `null` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc ở mỗi nơi áp dụng có ca và đột biến khoá; cách chấm §6.7 không cho ca đỏ hay lượt dựng sai lọt qua, khớp G20 và luật kho | 18 ca (G1–G21) + 6.1–6.7 + `dkmt-bin.yml` + `ADR-0060` M3 + `PROTOCOL` §10.2.3 | `F01`, `F02` | `mo` | `P2` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi ghi qua `FileLock`, tệp tạm rỗng → đặt quyền → ghi/`sync_all` → kiểm `locks_intact` ngay trước mỗi `rename` → thử lại Windows → dọn tệp tạm khi lỗi | `update_host_state`, `write_state`, `read_state`, `load_host_state`, `osutil.rs:locks_intact`, G1–G3, G16 | — | `dong` | `null` |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai, mục bắt buộc `soan-spec` L1–L7, thứ tự §3, đếm kế thừa §10 theo `ADR-0069` Q3/Q4, không sót tham chiếu cũ, số liệu nhất quán | 3 dòng khai + §0–§11 + bảng `numstat` §3 + bảng G18 §6.5 + §7 + §10 | `F03` | `mo` | `P3` |

## Chi tiết finding

### F01 — P2 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `IN/r1.md:570-576` (§6.7 mục 1, 2, 3), đối chiếu `IN/r1.md:536` (G20) và `IN/r1.md:566-568` (§6.6).
- **Cơ chế hỏng:** Cách chấm Windows mới ở §6.7 bỏ `so-do.py` và bỏ lượt nền, nhưng thiếu các chặn dương/âm và để hở hai đường cho lượt đỏ hoặc lượt dựng sai lọt qua, đồng thời chưa khớp phạm vi crate với G20 và `ADR-0060` M3(a):
  1. **Mục 3 cho phép che ca đỏ bằng cách chạy lại khi bị ngắt sau đó.** Câu *"Lệnh bị ngắt vì lý do ngoài (mất khoá máy, máy ngủ) là chưa đo: giữ kết quả dở, chạy lại trọn lệnh"* không có điều kiện *"chỉ khi chưa lượt nào ghi nhận ca đỏ trước lúc bị ngắt"*.
     - *Kịch bản hỏng:* (i) Trạng thái đầu: chạy lệnh 10 lượt trên SHA ứng viên H trên ASUS hoặc DESKTOP. (ii) Thứ tự việc: lượt 1–3 xanh; lượt 4 đỏ một ca (ví dụ `g2_lock_limits_and_failed_edits` hoặc `a_stuck_direct_write_blocks_only_its_file`); lượt 5 máy ngủ/mất khoá làm lệnh bị ngắt. (iii) Kết quả sai: làm đúng chữ mục 3, người chạy xếp cả lệnh là *chưa đo* rồi chạy lại trọn lệnh; nếu lần sau xanh 10/10, ca đỏ có thật ở lượt 4 bị nuốt mất, trái mục 2 (`IN/r1.md:573`) và `docs/PROTOCOL_DA_PHIEN.md` §10.2.3 (*đỏ rồi xanh chưa rõ nguyên nhân vẫn chặn*).
  2. **Mục 1 chỉ kiểm chuỗi `0 failed; 0 ignored; 0 filtered out`, thiếu chặn 0 test / `rc != 0` / đủ 10 dòng tóm tắt / danh sách test ID, và mơ hồ phạm vi crate.**
     - *Kịch bản hỏng:* (i) Trạng thái đầu: tệp test dựng sai target/feature hoặc bị lọc nhầm, hoặc một lượt thoát `rc != 0` (panic/abort khi teardown), hoặc chỉ dựng `dkmt-hostd` trong khi `osutil.rs` thuộc `write_set` dùng chung với `dkmt-router`. (ii) Thứ tự việc: chạy lệnh theo `IN/r1.md:572` và chỉ kiểm `0 failed; 0 ignored; 0 filtered out`. (iii) Kết quả sai: đầu ra `0 passed; 0 failed; 0 ignored; 0 filtered out` hoặc lượt `rc != 0` vẫn thoả tiêu chí chữ, trái `ADR-0060` M3(a) (*"Ứng viên chạy 0 test ⇒ không xanh"* và *"có danh sách test ID kèm kết quả"*). Ngoài ra, G20 (`IN/r1.md:536`) ghi *"trên ASUS và DESKTOP thì theo §6.7; mọi ca của `dkmt-router` đạt"* còn §6.7 dùng *"tệp test"* số ít, không rõ `dkmt-router` có chạy 10 lượt trên Windows cục bộ hay chỉ CI. `IN/r1.md:566-568` (§6.6) cũng lược mất câu dựng chéo `x86_64-pc-windows-gnu`, chuyển tệp và kiểm SHA-256 từng có ở `IN/r4-1874.md` §6.6.
     - Quan hệ với `ADR-0060` M3(a): M3(a) ghi rõ *"hai lượt (SHA nền và ứng viên), cùng máy, dựng trong cùng một lệnh"*. Chuẩn `0 failed` trên ứng viên chặt hơn M3(b)/(c) nên thực chất không cần so tập đỏ nền, nhưng §6.7 cần nêu tường minh việc bỏ lượt nền này là nâng chuẩn `0 failed` thay thế phép so nền (để không mâu thuẫn mặt chữ với M3(a) khi audit).
  3. **Mục 2 chỉ kể `fileguard.rs` hay `bridge.rs`** là tệp ngoài packet, sót các tệp ngoài `write_set` khác (`basics.rs`, `netroute.rs`, `appconfig.rs`, `gzip.rs`, `sha256.rs`).
- **Bằng chứng:** `IN/r1.md:572-574`, `IN/r1.md:536`, `IN/r1.md:566-568`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:57-67`, `docs/PROTOCOL_DA_PHIEN.md:1174-1175`.
- **Đề xuất vá cả lớp (sửa một chỗ ở §6.7 rồi cho G20 trỏ thẳng về đó):**
  - Ghi rõ lệnh dựng chéo (`x86_64-pc-windows-gnu`) và danh sách crate bắt buộc chạy 10 lượt trên từng máy Windows (nói rõ `dkmt-hostd` và có/không `dkmt-router`);
  - Mỗi lượt bắt buộc: `rc == 0`, in danh sách test ID (không `-q`), có đúng 10 dòng tóm tắt/crate, `passed == N_expected > 0` (chốt số ca mong đợi của Windows), `0 failed; 0 ignored; 0 filtered out`;
  - Mục 3 chỉ xếp *chưa đo* khi **không có lượt nào đã xong hay đang chạy ghi nhận ca đỏ** trước lúc ngắt; đã có ca đỏ thì kết thúc là KHÔNG ĐẠT theo mục 2;
  - Mục 2 đổi *"ở `fileguard.rs` hay `bridge.rs`"* thành *"ở tệp ngoài `write_set`"*;
  - Nêu rõ quan hệ với `ADR-0060` M3(a) khi bỏ lượt nền (thay bằng chuẩn chặt `0 failed` + `passed > 0` + test IDs, hoặc giữ 1 lượt nền nếu muốn bám sát chữ M3(a)).
  - **Ca + đột biến khoá cả lớp:** một phép tự kiểm nhỏ (hoặc script chấm trong `ops/specs/dkmt-hostd-ghi-trang-thai-3/`) trên log giả với các đột biến: `0 passed; 0 failed` phải đỏ; `rc != 0` dù summary xanh phải đỏ; thiếu lượt 10 hoặc thiếu test ID phải đỏ; đỏ lượt 4 + ngắt lượt 5 phải trả KHÔNG ĐẠT (không phải *chưa đo*); thiếu `dkmt-router` (nếu nằm trong phạm vi) phải đỏ.

### F02 — P2 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `IN/r1.md:533` (G16), `IN/r1.md:536` (G20), `IN/r1.md:537` (G21), đối chiếu `IN/r1.md:299-301` (§2.10).
- **Cơ chế hỏng:** Ba lỗ hổng đột biến/phép đo trong bảng §6.4 khiến đặc tả không khoá trọn bất biến nó tuyên bố:
  1. **G16 không kiểm SID người dùng hiện tại (`user_sid()`):** §2.1 đặt quyền riêng cho tệp trạng thái (người dùng hiện tại, `SYSTEM`, `Administrators`), nhưng cả `IN/r1.md:533` lẫn bản thử `IN/supervisor.rs:2972-2975` chỉ kiểm `D:P`, đúng 3 dấu `(`, đúng 3 `(A;;FA;;;`, có `;;;SY)` và `;;;BA)` — không kiểm mục thứ ba đúng là SID người dùng hiện tại.
     - *Kịch bản hỏng:* (i) Trạng thái đầu: Windows thật, chạy `g16_windows_permissions_and_busy_file`. (ii) Thứ tự việc: lỗi hoặc đột biến trong `grant_only_us` (`IN/supervisor.rs:387-395`) thay `user_sid()?` bằng `S-1-1-0` (Everyone, `WD`) hoặc `S-1-5-11` (Authenticated Users, `AU`), tạo tệp rồi ghi lần hai. (iii) Kết quả sai: SDDL vẫn khớp đủ mọi `assert!` của `g16` (đúng 3 ACE `FA`, có `SY`, có `BA`, có `D:P`), nên `g16` **xanh** trong khi `dkmt-host-state.json` (chứa `connectToken` và `localSecret`) mở toàn quyền cho mọi người dùng trên máy.
  2. **G21 thiếu đột biến cho thứ tự hỏi Win32 trên Windows:** §2.10 (`IN/r1.md:301`) khẳng định thứ tự *"tên, mã thoát, đã kết thúc chưa"* là bắt buộc (*"Hỏi ngược lại thì có khe, và một host đang thoát bị coi là đã hết"*), nhưng danh sách đột biến của G21 (`IN/r1.md:537`) không có đột biến đảo `GetExitCodeProcess` trước `QueryFullProcessImageNameW` trong `process_image` (`IN/supervisor.rs:711-714`), và vòng lặp 5 lần trên Windows thật không đảm bảo tất định bắt được khe ~19 ms đó.
  3. **G20 đòi `không cảnh báo mới` nhưng CI không cưỡng chế:** `.github/workflows/dkmt-bin.yml:48-50` chạy `cargo +1.83.0 test --locked` và `build --locked` không có `-D warnings`; G20 (`IN/r1.md:536`) chưa nêu lệnh đếm/so dòng `^warning:` trên stderr so với nền nên tiêu chí không tự động đỏ khi có cảnh báo mới.
- **Bằng chứng:** `IN/r1.md:533`, `IN/r1.md:536-537`, `IN/r1.md:301`, `IN/supervisor.rs:387-395`, `IN/supervisor.rs:711-714`, `IN/supervisor.rs:2972-2975`, `.github/workflows/dkmt-bin.yml:48-50`.
- **Đề xuất vá cả lớp (gom vào §6.4):**
  - G16 đòi kiểm đúng **cả ba** SID: `SY`, `BA`, và SID người dùng hiện tại lấy từ `user_sid()`, kèm đột biến thay `user_sid()?` bằng `S-1-1-0` trên Windows;
  - G21 tách phép lấy `(named, code, wait)` qua trait/closure để thêm ca và đột biến đảo thứ tự `GetExitCodeProcess` ↔ `QueryFullProcessImageNameW` bắt tất định trên cả hai nền (hoặc ghi rõ đây là giới hạn không kiểm đột biến tất định trong §11);
  - G20 nêu phép đo riêng cho `không cảnh báo mới`: so số dòng `^warning:` trong stderr của `cargo +1.83.0 test --locked` và `build --locked` (Ubuntu và Windows) với nền.

### F03 — P3 — `tuan-thu-trinh-bay-dac-ta`

- **Chỗ trong đặc tả:** `IN/r1.md:82`, `IN/r1.md:291`, `IN/r1.md:299`, `IN/r1.md:384`, `IN/r1.md:608`, `IN/r1.md:616-617`, `IN/r1.md:623`, `IN/supervisor.rs:1194-1198`.
- **Cơ chế hỏng:** Một số chỗ tham chiếu cụt, thiếu ngày cạnh giờ UTC (`soan-spec` L5) và diễn đạt lệch nhẹ sau khi rút gọn từ `r4-1874.md`:
  1. `IN/r1.md:291` viết *"Trên DESKTOP, lần nào Desktop Commander cũng dùng hết 5 giây rồi mới bị tắt; trên Linux nó tự thoát sau khoảng 0,4 giây (§1)"*, nhưng `IN/r1.md` §1 (`IN/r1.md:88`) đã bỏ chi tiết ba số đo `5,03 giây / 5,03 giây / 7,06 giây` từng có ở `IN/r4-1874.md` §1 (chỉ còn *"lâu nhất 7,0 giây"*), nên dẫn chiếu `(§1)` không còn chống đỡ vế *"lần nào ... cũng dùng hết 5 giây"*.
  2. `IN/r1.md:384` ghi *"Ca nằm trong `mod tests` của supervisor, và chạy trong `.github/workflows/dkmt-bin.yml`"*, trong khi G18 (§6.5) là lệnh quét vỏ `sed | rg`, không nằm trong `mod tests` hay CI.
  3. `IN/supervisor.rs:1194-1198`: `start` gọi `pick_mode(..., &io.config()?)?` trước `known.check(&before)?` (vô hại vì chưa ghi/tắt/mở, nhưng hơi lệch câu *"so ngay sau lần đọc đầu"* ở §2.3 nơi 9).
  4. Thiếu ngày đi kèm vài mốc giờ UTC (`L5`): `IN/r1.md:82` (`trước 19:00Z`), `IN/r1.md:299` (`259 tiến trình mở được` không lặp ngày/giờ cạnh số), `IN/r1.md:616` (`19:44Z tới 19:50Z`), `IN/r1.md:617` (`08:11Z tới 08:13Z`), `IN/r1.md:623` (`18:03Z`).
  5. `IN/r1.md:608` ghi `5, dừng cứng` cho `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` mà chưa ghi kèm ID finding lượt 4 của #1874 như đã ghi `(F27 ở lượt 4)` ở dòng 610 cho `tuan-thu-trinh-bay-dac-ta`.
- **Đề xuất vá cả lớp:** Rà một lượt đối chiếu các dẫn chiếu `(§1)`, timestamp `L5`, câu mở đầu §6 (ngoại lệ G18), thứ tự `known.check` ở `start`, và chú thích ID finding lượt 4 trong bảng §10 khi lên `r2`.

## Đã kiểm và sạch

- **`dieu-kien-ghi-truong-va-chuyen-trang-thai`:** Đối chiếu toàn bộ §2.1–§2.10 của `IN/r1.md` với `IN/r4-1874.md`: hành vi §2 giữ nguyên, không trôi. Đã kiểm đủ 12 nơi gọi `.check(` trong `IN/supervisor.rs` khớp bảng §2.3; thứ tự `start` dừng êm trước ghi sau, `stop` đọc lại `tunnelPid` sau `stop_bridge` và không so danh tính, `supervise` giữ cổng qua `serve_bridge` (`IN/http_server.rs:646`) trước khi ghi `mcpPid`; `refresh-token` từ chối cờ `--transport-mode` khác đĩa trước `/health` và `config.json`, không truyền `--force`; `EXIT_WAIT = 3 * (5 + 2) = 21s`, `DRAIN_LIMIT = 30s`, `LEAVE_LIMIT = 2s`, `CLOSE_GRACE = 5s` khớp `IN/http_server.rs:25,30` và `IN/bridge.rs:1018`; `image_from_stat` đọc trường 20 (`nth(17)` sau `") "`) và `image_unless_ended` khớp 9 hàng G21.
- **`khoa-va-ghi-nguyen-tu-tep-trang-thai`:** `IN/osutil.rs:111` chỉ thêm `pub` cho `locks_intact`; `write_state` tạo tệp tạm rỗng (`0600` trên Unix) → `lock_acl` → ghi + `sync_all` → kiểm `locks_intact(path)` ngay trước mỗi lần `fs::rename` (15 lần, cách 30 ms trên Windows) → xoá tệp tạm khi lỗi; `whoami` chạy trước khoá, `icacls` trong khoá hạn 5 giây; `LOCK_WAIT = 20s > 15s` bỏ quên; truyền nguyên câu lỗi `FileLock` (kể cả `.lock.gd`).
- **Đếm số liệu và dòng khai (`tuan-thu-trinh-bay-dac-ta`):**
  - Ba dòng khai đầu tệp (`IN/r1.md:1-3`) khớp đúng `soan-spec/SKILL.md` §3 và `ADR-0069` Q1; không có dòng `ADR-0052`.
  - Số dòng §3 cộng khớp: `supervisor` 748+1356 = 2104 thêm / 285+4 = 289 xoá; tổng nguồn 2104+13+1 = 2118 thêm / 289+4+1 = 294 xoá; `1356/2118 ≈ 64,0%`; §7 cộng `2118 + 5 = 2123`, dư `77` = `2200`. Khối `nang_tran` cho trục kích thước `ADR-0053` không trái `ADR-0069` Q3 (vì Q3 chỉ thay `nang_tran` trên bốn trục của Q2).
  - Bảng G7 §6.2 đếm đúng `71` đột biến (`12×4 + 7 = 55`, cộng `4 + 4 + 4 + 1 + 3 = 16`).
  - Bảng G18 §6.5 khớp `IN/supervisor.rs` trước `mod tests {`: `save_host_state` 0, `atomic_write_private(` 1, `read_host_state(` 2, `\bwrite_state(` 2, `fs::rename(` 1, `locks_intact(` 1, `fs::write(` 0, `\.output()` 0, `\.status()` 0, `run_with_timeout(` 5, `\bstop_tracked(` 3, `\bstop_bridge(` 5, `\.check(` 12, `\bEXIT_WAIT` 2.
  - Bảng kế thừa §10 tính đúng quy tắc `ADR-0069` Q3 mục 2: mọi lớp có `≥ 2` lần ở #1874 (tính cả 2 lần kế thừa từ #1871) đều đặt thành đúng `2` ở #1902.
  - Cô lập §6.1: mọi ca mới `g1`–`g17` dùng `Fake`, thư mục tạm riêng không tái dùng tên, không gọi `EnvCtx::current()`, không sửa biến môi trường, không dùng cổng cố định `18765`; `g21` chỉ mở `node` trên cổng `0` của `127.0.0.1`. `g7` nhóm (b) chạy đúng vào nơi 2, 3, 4; `g15e` chạy đúng vào ca nơi khác ghi token cho tunnel vừa tạo.
  - Thứ tự §3: điều kiện chờ #1900 merge trước là rõ ràng và khớp quyết định đã chốt.

## Không đo được

- Không tự tính `sha256` của `IN/r1.md`, không chạy `git` để kiểm ba phép đo OID land của `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`, không tự chạy `git diff --numstat` giữa `c423bf06` và `IN/`, và không kiểm được `679d621a` hay trạng thái PR #1900 (clone chỉ ở `9e72107b9b027d2e367b0bed6ae0238a442b4428`, không chạy terminal).
- Không có các tệp `ops/specs/dkmt-hostd-ghi-trang-thai-2/review/verdict_lop/` trong phạm vi đọc nên không tự đối chiếu độc lập số đếm gốc `4, 5, 2, 3` của #1874 (chỉ đối chiếu nhất quán với `IN/r4-1874.md` §10).
- Không chạy `cargo test`, `test_dkmt.py`, `build-release.sh --check`, chương trình đột biến (`ops/specs/dkmt-hostd-ghi-trang-thai-3/` chưa được cung cấp), hay phép đo trên ASUS/DESKTOP. Toàn bộ số đo trên máy thật và bản thử ở `IN/r1.md` §1 và §11 là lời khai của người soạn.
- Chưa kiểm các tệp không nằm trong `IN/` hay phạm vi đọc nếu có (ví dụ `ops/lease_publish.py` `_tinh_lop_tu_write_set`).

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-3",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "cb55604fdfd9c2dfa5fb8bef8ff7639236c30a7d9d299a2bc5f0c1dd9c27b735",
  "luc": "2026-12-24T21:50:24Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F01",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P2"
    },
    {
      "id": "F02",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "muc": "P2"
    },
    {
      "id": "F03",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "dieu-kien-ghi-truong-va-chuyen-trang-thai",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "finding_ids": ["F01", "F02"],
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
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "finding_ids": ["F03"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": []
}
```

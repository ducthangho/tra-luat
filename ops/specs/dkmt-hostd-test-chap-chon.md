tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_dung_som: ADR-0069
windows: required
---
kieu: dac_ta_packet
packet_id: dkmt-hostd-test-chap-chon
revision: 2
packet_issue: 1900
trang_thai: nhap   # đóng băng khi review độc lập approve VÀ chủ kho duyệt băm
---

# dkmt-hostd-test-chap-chon r2 — test của hostd không còn đỏ chỉ vì máy chậm

- `executor`: `claude`, chính phiên Claude Code đang soạn đặc tả này.
- `reviewer_provider`: `google_antigravity`; `model_family: gemini`; `execution_surface: antigravity`;
  `transport: machine/local`; model yêu cầu `gemini-helium-high`.
- `nguon_cap_viec`: lời chủ kho trong phiên Claude Code ngày 24-12-2026 (UTC), "Mở Issue quickfix cho ca chập chờn
  a_stuck_direct_write_blocks_only_its_file của #1873 và soạn đặc tả", chép ở Issue #1900. Không thuộc Mission nào.
- `review_class`: `sensitive` (`_tinh_lop_tu_write_set` của `origin/master` `9e72107b` trên 6 đường dẫn ở mục 6).
- `immutable_baseline`: `9e72107b9b027d2e367b0bed6ae0238a442b4428`.
- `environment`: viết trên Linux (cloud); test chạy trên Linux và Windows.

Đường dẫn trong đặc tả tính từ `.agents/skills/dieu-khien-may-tinh/`, trừ `ops/`. Số dòng tính theo nền.

**Đổi so với r1** (review lượt 1, `changes_requested`, đặc tả sha256 `ef1ca858…`). Verdict ở `ops/specs/dkmt-hostd-test-chap-chon/review/`.

| finding | sửa ở r2 |
|---|---|
| F01, F02 (P2) `ca-test-mat-rang` | S4, S5: ca `a_stuck_…` tự gọi từng bước của hostd, không còn luồng nền, không ngủ, không đo giờ. Nhờ vậy lần khởi động lại quá sớm, hay do hiểu sai câu trả lời, luôn lộ ra ở đúng bước ấy, máy nhanh hay chậm. S6 giữ phép kiểm cho luồng nền |
| F03 (P3) | A2: công cụ đột biến so cả dòng mã nơi ca đỏ; thêm ba đột biến, thành mười bốn |
| F04 (P3) `test-phu-thuoc-toc-do-may` | S1: chờ kết quả ở `a_panic_…` là ba lần `SLOW_MS` |
| F05 (P3) `ma-phat-hanh-doi` | A4: có script riêng, cùng cờ với `build-release.sh`, so cả bản Linux |
| F06 (P3) | mục 1 tách dòng 1213; A3 nêu tên crate; mục 5 ghi giờ đo của từng tiêu chí |

**Vì sao không đi làn quickfix.** Chủ kho gọi đây là quickfix. Làn ấy ở PROTOCOL §10.2.3 chỉ nhận diff tối đa ba tệp. Ở đây chỉ hai tệp mã phải
sửa, nhưng số bản dựng là băm của mọi tệp `.rs` trong `rust/`, kể cả mã test, và CI đòi `bin/` khớp mã nguồn. Bốn tệp ở `bin/` phải dựng lại, thành sáu
tệp. Theo chính luật ấy, việc này đi như packet thường. Năm mục của làn quickfix vẫn có đủ: mục 1, 2, 6, 5 và 7.

## 1. Lỗi và chữ ký lỗi

Bộ test của `dkmt-hostd` đỏ lúc này lúc khác trên Windows, trên mã `master` không sửa gì. Chưa có run CI nào đỏ vì lỗi này; bằng chứng là phép đo tại
chỗ dưới đây, log ở `ops/specs/dkmt-hostd-test-chap-chon/`.

Mỗi máy chạy xen kẽ nền và bản vá thử trong một lệnh, ngày 24-12-2026: Desktop 20:52Z đến 20:59Z, ASUS 21:36Z đến 21:41Z (`windows-DESKTOP.txt`, `windows-ASUS.txt`). "Chịu tải" là bốn bản
của cùng một chương trình test chạy cùng lúc, chỉ các ca `fileguard::` và `bridge::`. Con số là lượt xanh trên tổng số lượt.

| máy | cách chạy | nền | bản vá thử |
|---|---|---|---|
| ASUS | trọn bộ, từng lượt | 8/10 | 10/10 |
| ASUS | chịu tải | 17/20 | 20/20 |
| Desktop | trọn bộ, từng lượt | 4/10 | 10/10 |
| Desktop | chịu tải | 5/20 | 20/20 |

Bản vá thử của r1 cũng xanh hết trên cả hai máy (20:27Z đến 20:37Z, `windows-ASUS-r1.txt`, `windows-DESKTOP-r1.txt`). Một bản trước nữa, còn giữ hạn 5 s trong test của `bridge.rs`, vẫn đỏ trên Desktop khi chịu tải (`windows-DESKTOP-ban-va-truoc.txt`). Vì thế mọi hạn cố định đều được rà
lại, không chỉ ca nêu trong tên Issue.

Chữ ký, trên Windows nếu không ghi khác:

| ca | chỗ đỏ | chữ ký |
|---|---|---|
| `fileguard::…::a_stuck_direct_write_blocks_only_its_file` | `fileguard.rs:1383`, `1392` | ghi phải xong mà không có `wrote` |
| như trên | `fileguard.rs:1397` | `left: Some(3)` hoặc `None`, `right: Some(2)` |
| như trên | `fileguard.rs:1391` | `wait_for` hết hạn 8 s |
| nhiều ca của `fileguard.rs` | `fileguard.rs:1103` | `gate` |
| `a_late_temporary_write_is_harmless` | `fileguard.rs:1371` | ghi phải xong mà không có `wrote` |
| `writes_directly_when_the_file_cannot_be_swapped` | `fileguard.rs:1221` | như trên |
| `two_sessions_never_lose_a_version` | `fileguard.rs:1259`, `1270` | đếm sai số phiên ghi được, hoặc số bản lưu |
| `bridge::…::a_dead_child_with_an_open_stdout_is_noticed` | `bridge.rs:1213` | Node chưa kịp nhận lệnh trong 8 s |
| như trên | `bridge.rs:1216` | Node chưa kịp thoát sau 400 ms |
| `a_panic_while_starting_frees_the_next_caller` | `bridge.rs:1231` | `Timeout` sau 5 s |
| `last_words_of_a_child_arrive` | `bridge.rs:1201` | `exited unexpectedly` thay cho `bye` |
| `one_new_child_for_many_callers` | `bridge.rs:1181`, `1186` | `Timeout … after 5000ms` hoặc `exited unexpectedly` thay cho `hi` |

Ít gặp hơn: `a_change_from_outside_during_the_write_wins`, `four_late_writes_stop_all_writes`, `replaces_refuses_and_keeps_copies`; cùng nguyên nhân 1, 3 hoặc 4 ở mục 2.

Tái hiện tất định trên Linux bằng `node-cham.sh` (cho Node khởi động chậm, trả lời chậm), đo 21:01Z đến 21:04Z ngày 24-12-2026:

| Node khởi động chậm | mỗi câu trả lời chậm | nền | bản vá thử |
|---|---|---|---|
| 1 s | 0 | đỏ ở `1397` | 16/16 |
| 0 | 300 ms | đỏ ở `1371`, `1383` | 16/16 |
| 2 s | 300 ms | đỏ ở `1371`, `1383` | 16/16 |

## 2. Nguyên nhân

Test đòi máy phải nhanh. Mã chạy thật không sai ở chỗ nào trong bảng trên.

1. `Rig::new(150)` đặt hạn 150 ms cho **mọi** lệnh ghi, cả lệnh phải thành công. Hạn ấy chỉ cần cho lệnh cố ý treo.
2. Ở `1397`, test ngủ 500 ms rồi đòi chưa có lần khởi động lại thứ hai. Khoảng cách 1,5 s tính từ lần **đầu**, nên khi Desktop Commander giả khởi
   động lại chậm khoảng 1 s thì lần thứ hai đến trong lúc ngủ, đúng luật, mà test vẫn đỏ.
3. `gate.enter(..).expect("gate")`: cổng đóng một lúc mỗi khi hostd hỏi danh sách phiên. Bên gọi thật nhận từ chối rồi thử lại; test thì chết ngay.
4. Các hạn cố định khác quá ngắn cho máy bận: 400 ms chờ Node thoát, 5 s và 8 s chờ kết quả, 3 s chờ khoá tệp, 5 s cho lệnh bình thường. Ở
   `one_new_child_…`, lệnh `exit` hết hạn 5 s trước khi Node kịp thoát, nên các lệnh sau rơi vào chính Node sắp chết ấy.
   `a_running_child_…` thì phải bắt được một lệnh trong đúng 400 ms nó đang chạy.
5. `LAST_OUTPUT_GRACE` là 500 ms: hostd chờ chừng ấy để nhận nốt câu trả lời cuối của Desktop Commander vừa thoát. Máy bận thì hết hạn, câu trả lời
   thành "không rõ". Khi chạy thật, "không rõ" là câu trả lời đúng và an toàn. Test thì đòi phải nhận được.

Nguyên nhân 1, 2 tái hiện được bằng bảng ở mục 1. Nguyên nhân 3, 4, 5 suy từ mã và từ chỗ đỏ trên Windows.

## 3. `muc_tieu`

| mã | mục tiêu | tệp |
|---|---|---|
| M1 | Trong test của `fileguard.rs`, chỉ lệnh cố ý treo hay đến muộn mới dùng hạn ngắn; mọi chỗ khác chờ theo điều kiện, không theo giờ | `fileguard.rs` |
| M2 | Như trên cho test của `bridge.rs` và đồ giả dùng chung | `bridge.rs` |
| M3 | Bản dựng sẵn khớp mã nguồn | bốn tệp ở `bin/` |

Bất biến của cả ba: chương trình phát hành không đổi hành vi, và không ca nào mất răng.

## 4. Cách sửa

Bản vá thử `ops/specs/dkmt-hostd-test-chap-chon/ban-thu.patch` đã chạy được; mã của packet dựng từ nó.

| mã | sửa |
|---|---|
| S1 | Một hằng `SLOW_MS` = 60 s ở đồ giả của `bridge.rs`: hạn mà chỉ chương trình hỏng mới chạm tới. Nó thay mọi hạn cố định của việc phải thành công: hạn lệnh của các bộ test thường, `wait_for`, `lock_wait`, `ask_sessions`. Chỗ nào chờ nhiều việc nối nhau thì chờ ba lần `SLOW_MS`: chờ cổng mở ở `Rig::call`, chờ kết quả ở `a_panic_…` (khởi động 60 s cộng lệnh 60 s). |
| S2 | `Rig::call` thêm `timeout_ms: SLOW_MS` cho mọi lệnh, trừ lệnh có `hang` hay `too_late`. `bridge.rs` lấy số lớn hơn giữa hạn của bộ test và `timeout_ms` cộng 10 s, nên trong bộ test hạn 150 ms, lệnh phải thành công có 70 s còn lệnh treo vẫn 150 ms. |
| S3 | `Rig::call` chờ cổng mở thay vì chết ngay. |
| S4 | `a_stuck_…` dựng `FileGuard` không có luồng nền (`Rig::by_hand`) rồi tự gọi `free_stuck_files` từng bước. Gọi xong là hostd đã hỏi danh sách phiên và đã quyết định xong, nên ca so ngay: trả lời lỗi, hoặc còn phiên đang chạy, thì vẫn là tiến trình thứ nhất; không còn phiên thì là tiến trình thứ hai và tệp ghi lại được. |
| S5 | Phần cuối của ca ấy, về khoảng cách giữa hai lần khởi động lại: đặt `restart_gap` là 24 giờ, làm treo lần nữa, gọi một bước, phải **chưa** khởi động lại (`too early`); đặt `restart_gap` về 0, gọi một bước, phải đã khởi động lại (`after the gap`). Mốc của lần trước là chính biến mà mã thật dùng. |
| S6 | `a_late_…`: lệnh muộn trả lời sau 2 s thay vì 500 ms, mang cờ `too_late` để giữ hạn ngắn. Ca này vẫn chạy cả luồng nền, với `restart_gap` 24 giờ, và đòi luồng ấy hỏi danh sách phiên không quá một lần: đó là phép kiểm rằng luồng nền nhớ mốc giữa các vòng. |
| S7 | `a_dead_child_…`: chờ tới khi trạng thái báo đã thoát, trong 1,5 lần `SLOW_MS`; hạn của lệnh là 2 lần, tiến trình cháu giữ stdout 3 lần, nên ba đường kết thúc vẫn phân biệt được. Tiến trình cháu tự thoát khi thư mục của test bị xoá. |
| S8 | `a_running_child_…`: lệnh đang chạy kết thúc khi test xoá một tệp (`until_gone`), không theo giờ. `last_words_…`: tiến trình đã sẵn sàng trước khi gọi lệnh, để thời gian khởi động không nằm trong lúc chờ. |
| S9 | `LAST_OUTPUT_GRACE` là 3 s khi `cfg!(test)`, vẫn 500 ms ở bản phát hành. Đây là dòng duy nhất ngoài khối test bị sửa; không thêm bớt dòng nào phía trên mã thật, để số dòng trong thông báo lỗi giữ nguyên. |

Không chọn: bỏ qua hay chạy lại ca đỏ (giấu lỗi); chạy test một luồng (chậm hơn, và nguyên nhân 2 vẫn còn); chỉ tăng mọi con số (lệnh cố ý treo sẽ
kéo dài cả bộ test, và nguyên nhân 2 vẫn còn).

## 5. `nghiem_thu`

"Ứng viên" là head của PR mã. Công cụ đo ở `ops/specs/dkmt-hostd-test-chap-chon/`.

| mã | mục tiêu | phép đo | thứ làm nó đỏ |
|---|---|---|---|
| A1 | M1 | Linux, `node-cham.sh` ở ba mức của bảng mục 1: cả ba `16 passed; 0 failed` | nền: đỏ ở cả ba mức |
| A2 | M1 M2 | Linux, `dot-bien.py`: mười bốn đột biến của mã chạy thật. Mỗi cái làm đỏ đúng tập ca nêu tên, và mỗi ca đỏ ở đúng dòng mã có chữ nêu trong bảng của công cụ; dòng cuối `ĐẠT 14 đột biến` | sửa test tới mức không còn bắt được lỗi, hoặc bắt được vì lý do khác |
| A3 | M1 M2 | Trên ASUS và Desktop, crate `dkmt-hostd`, một lệnh chạy tuần tự: mười vòng xen kẽ nền và ứng viên, trọn bộ test; rồi năm vòng, mỗi vòng bốn bản chạy cùng lúc, chỉ `fileguard::` và `bridge::`. **Mọi** lượt của ứng viên phải xanh trên cả hai máy. Lượt của nền chỉ để ghi lại | một lượt đỏ bất kỳ của ứng viên, dù nền cũng đỏ |
| A4 | bất biến | `so-ban-phat-hanh.sh <rust/ của nền> <rust/ của ứng viên>`: dựng `dkmt-hostd` bản phát hành cho Linux và Windows từ hai cây trong cùng một thư mục, cùng `DKMT_BUILD_ID`, cùng cờ `--no-insert-timestamp` với `build-release.sh`; dòng cuối `GIỐNG HỆT` | đổi 500 thành 501 ở `LAST_OUTPUT_GRACE` |
| A5 | bất biến | `cargo test -- --list` của nền và ứng viên cho cùng một tập tên (Linux 34 ca, Windows 34 ca), không ca nào `ignored` | xoá hay bỏ qua một ca |
| A6 | M3 | `build-release.sh --check` khớp trong CI; `SHA256SUMS` khác nền | sửa một byte trong `bin/` |

Không có luật miễn riêng nào: một lượt đỏ ở A3 là chưa đạt. Gặp thì tìm nguyên nhân, vá, rồi đo lại từ đầu trên head mới.

Kết quả trên bản vá thử, ngày 24-12-2026: A1 đạt (21:01Z đến 21:04Z); A2 đạt 14/14 (20:53Z đến 20:58Z); A3 ở bảng mục 1; A4 `GIỐNG HỆT` (20:58Z đến 21:01Z,
Windows `fd8c9fbc…`, Linux `5c4ead52…`), đột biến 501 cho tệp khác (21:20Z đến 21:21Z); A5 34 ca, 0 `ignored` (21:20Z). A6 chỉ đo được trên ứng viên.

## 6. `write_set`

1. `.agents/skills/dieu-khien-may-tinh/bin/SHA256SUMS`
2. `.agents/skills/dieu-khien-may-tinh/bin/linux-x64/dkmt-router`
3. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-hostd.exe`
4. `.agents/skills/dieu-khien-may-tinh/bin/windows-x64/dkmt-router.exe`
5. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/bridge.rs`
6. `.agents/skills/dieu-khien-may-tinh/rust/dkmt-hostd/src/fileguard.rs`

Ba chương trình ở `bin/` chỉ đổi số bản dựng. Bản vá thử: 112 dòng thêm, 51 dòng bớt trong hai tệp mã. Nằm trong trần của `ADR-0053`, không cần `nang_tran`.
`ai-dang-giu` lúc 20:06Z 24-12-2026 cho cả sáu đường dẫn: `NGƯỜI_GIỮ 0`. Đo lại trước khi cấp lease. Đặc tả, công cụ đo và lease ở nhánh riêng, không
nằm trong PR mã.

## 7. `ngoai_pham_vi`

- **Mã chạy thật của hostd và router:** không đổi. Hostd đang chạy trên hai máy không cần thay.
- **`LAST_OUTPUT_GRACE` ở bản phát hành:** giữ 500 ms. Nới nó thì lần hỏi trạng thái có thể đứng lâu hơn; đó là việc riêng nếu gặp thật.
- **Test của `supervisor.rs`, `http_server.rs`, `osutil.rs`:** không ca nào đỏ trên nền trong các lượt đã đo.
- **#1874, #1895:** cũng dựng lại bốn tệp ở `bin/`. Nên land packet này trước; packet nào land sau phải dựng lại từ `master` mới.

## 8. `luat_dung`

- Trần và luật lớp lặp: `ADR-0069` Q2, Q3, Q4.
- Một ca đỏ mà nguyên nhân nằm ở mã chạy thật: dừng, vì ra ngoài phạm vi; mở Issue riêng.

## 9. `pham_vi_e`

Không chạm E4: không đọc hay ghi bí mật, không đẩy gì ra ngoài kho, không cài lên máy nào. Không chạm E5. Packet không thuộc Mission đã được duyệt
hướng nên không tự đóng băng: chủ kho duyệt băm theo luật L7 của skill `soan-spec`.

## 10. `hinh_dang_ke_thua`

`khong_ap_dung`: không phải packet khắc phục của một packet đã dừng. Packet #1874 dừng ở lượt review 4 vì đặc tả của nó phải tự đặt luật bỏ qua các
ca chập chờn này; packet này gỡ nguyên nhân ấy, không mang theo phần việc nào của nó.

## 11. `chua_do_duoc`

- **Máy còn chậm hơn nữa:** các hạn mới là hữu hạn (60 s, riêng `LAST_OUTPUT_GRACE` 3 s). Máy chậm hơn mức ấy thì test vẫn đỏ. Nặng nhất đã đo là bảng ở mục 1.
- **CI Windows:** bản vá thử chưa chạy ở đó; đo trên ứng viên.

VERDICT: approve

- Đặc tả được review: `IN/r3.md` (`dkmt-hostd-ghi-trang-thai-3` r3, Issue #1902), băm `sha256` như được giao: `6053332563d1751a5f65a06bf3795ca307d343005c588a3620bd6bb90ed4569e` (tôi không chạy lệnh terminal nên không tự tính băm; chỉ đọc tệp, không sửa hay ghi tệp nào).
- Nền đối chiếu: clone kho tại `master` `9e72107b9b027d2e367b0bed6ae0238a442b4428`, bản cũ `IN/r4-1874.md`, lượt 1 `IN/dac_ta-1.VERDICT.md`, lượt 2 `IN/dac_ta-2.VERDICT.md`, patch `IN/r2-r3.patch`, bản thử `IN/supervisor.rs`, `IN/http_server.rs`, `IN/osutil.rs`, `IN/bridge.rs`, cùng `IN/chay.py` và đầu ra thật trên ASUS `IN/dkmt-hostd-01.log`, `IN/dkmt-hostd-01.err`.
- Lưu ý theo `ADR-0060` M1: verdict `approve` vì không còn finding P0, P1, P2 mở; finding `F01` được hạ xuống P3 để gia cố `chay.py` trước khi đóng/dùng lâu dài.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | `class_slug` | Nhãn | Đối chiếu từng ý con và bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | VÁ HỜ | `r3` đã bỏ hẳn `cham.py` (chương trình đọc lại nhật ký chữ) và chuyển sang chấm trực tiếp trong lúc chạy ở `IN/chay.py:15-50`, đóng **đủ cả 5 cơ chế P2 thực tế** của lượt 2: (1) `FAILED` rồi `ok` cùng tên ca bị bắt ngay khi đọc dòng `test ... FAILED` và giữ vĩnh viễn trong `loi` (`IN/chay.py:42-43`, có `do_roi_ok` ở `IN/chay.py:72`); (2) bỏ đường `rc is None` trên nhật ký chữ bằng cách đọc trực tiếp ống `stdout` và gọi `hong()` ngay khi gặp `test ... FAILED` (`IN/chay.py:38-43`, có `do_roi_treo` ở `IN/chay.py:69`); (3) `--list` có `rc != 0` hoặc `0` ca bị gọi `hong()` → `KHÔNG ĐẠT` thay vì `CHƯA ĐO` (`IN/chay.py:33-34`, có `list_hong` và `rong` ở `IN/chay.py:63,85`); (4) `TONG` bắt `0 failed; 0 ignored; 0 measured; 0 filtered out; finished in [\d.]+s` với `re.fullmatch` và đọc `rc = p.wait()` trực tiếp từ tiến trình con thay vì parse `rc=` (`IN/chay.py:13,44-46`); (5) tách riêng `stderr` ra `<crate>-XX.err` (`IN/chay.py:37-38`), khớp đầu ra thật `IN/dkmt-hostd-01.log:1-58` và `IN/dkmt-hostd-01.err` (rỗng). **Còn hở mức gia cố (hạ xuống P3):** `IN/chay.py:40,45-46` chưa kiểm số dòng `test result:` đúng bằng 1 (lệch nhẹ mặt chữ `IN/r3.md:577`), chưa đối chiếu tập tên ca `ok` với danh sách `--list` (nhân đôi `ok` cùng tên vẫn qua nếu `so_ca` khớp), chưa chặn `luot <= 0` (`IN/chay.py:35,114`), dùng `assert` kiểm băm (`IN/chay.py:113`), ghi `KET-QUA.txt` chưa nguyên tử (`IN/chay.py:19-20`). |
| `F02` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | ĐÃ VÁ THẬT | Xác nhận lại trên `IN/r3.md` và bản thử: (1) G16 kiểm đủ `D:P`, 3 ACE `FA`, `SY`, `BA` và SID người dùng hiện tại (`LA` nếu tận cùng `-500`), kèm đột biến `S-1-1-0` (`IN/r3.md:85,536`, `IN/supervisor.rs:2978-2986`); (2) G18 quét tĩnh thứ tự Win32 khớp đúng 3 dòng theo thứ tự tại `IN/supervisor.rs:714,716,717` (`IN/r3.md:538,565`); (3) G20 chốt phép đếm `^warning` từ `cargo +1.83.0 test --locked --no-run` dựng lại từ đầu, so với nền từng crate và từng nền (`IN/r3.md:78,539`). |
| `F03` | `tuan-thu-trinh-bay-dac-ta` | ĐÃ VÁ THẬT | Đã vá đủ cả 5 ý con: (1) `(18:13Z)` nay kèm ngày `(18:13Z 24-12-2026)` tại `IN/r3.md:296`; (2) `IN/r3.md:325` giải thích rõ `748/1356` cũ là đếm sai chỗ chia, bản thử và r4 thực chất là `752/1352` → `752/1356` (4 dòng thêm là ca, tổng `2108` khớp §3 và §7); (3) ghi chú L6 tại `IN/r3.md:567` bổ sung phép quét thứ tự Win32 (ngắt dòng sẽ thiếu dòng khớp và đỏ — fail-closed); (4) §6.6 (`IN/r3.md:573`) ghi rõ dựng cả SHA nền lẫn ứng viên trong cùng một lệnh, và §6.7 (`IN/r3.md:584`) ghi rõ lưu lượt nền ở thư mục riêng; (5) `IN/chay.py:113` so băm với `bam.lower()`. |

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối; §2 của `r3` không trôi khác `r4-1874.md` | Toàn bộ diff `IN/r2-r3.patch` trên §2 + đối chiếu `IN/r4-1874.md` §2.1–§2.10 + 12 nơi `.check(` trong `IN/supervisor.rs` + `kept_mode`, `claim_host`, `tunnel_round`, `EXIT_WAIT`/`LEAVE_LIMIT`/`CLOSE_GRACE` | — | `dong` | `null` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc ở mỗi nơi áp dụng có ca và đột biến khoá; `IN/chay.py` không cho ca đỏ, thiếu ca hay dựng sai lọt qua, không làm lượt sạch trên Windows rớt oan; G20 và §6.7 khớp nhau và khớp `ADR-0060` M3 | `IN/chay.py` (114 dòng, 14 ca `--tu-kiem`), `IN/dkmt-hostd-01.log` (58 dòng), `IN/dkmt-hostd-01.err` (0 byte), `IN/r3.md` §6.4–§6.7, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md:57-67`, `IN/bridge.rs:1230-1243`, `IN/supervisor.rs:2978-2986,3020,3050` | `F01` | `mo` | `P3` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi ghi qua `FileLock` (chờ 20s > 15s bỏ quên, giữ nguyên câu lỗi `.lock.gd`), tệp tạm rỗng (`0600` trên Unix) → đặt quyền → ghi/`sync_all` → kiểm `locks_intact` ngay trước mỗi `rename` (thử lại 15 lần × 30ms trên Windows) → dọn tệp tạm khi lỗi | `IN/osutil.rs:21,111`, `IN/supervisor.rs:32,118,133-200`, `IN/r2-r3.patch` (không đổi §2.1) | — | `dong` | `null` |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai, trần, write set, thứ tự §3, đếm kế thừa §10 theo `ADR-0069` Q3/Q4, không sót tham chiếu bản cũ, số liệu và mốc giờ L5 nhất quán | `IN/r3.md:1-3,72-95,294-302,306-347,541,565-591,609-636`, `IN/r2-r3.patch`, `docs/adr/0069-dung-som-vong-va.md`, `.claude/skills/soan-spec/SKILL.md` | — | `dong` | `null` |

## Chi tiết finding

### F01 — P3 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `IN/r3.md:577,579,582` (§6.7), thi hành qua `IN/chay.py:19-21,33-50,105,113-114`.
- **Cơ chế hỏng (mức gia cố — không sinh false `ĐẠT` trên bản chạy thật Rust 1.83 `libtest` theo đúng §6.7):**
  1. `IN/chay.py:40,45-46` chỉ lưu dòng không rỗng cuối cùng (`cuoi = chu or cuoi`) mà không đếm tổng số dòng bắt đầu bằng `test result:`. Điều này lệch nhẹ với câu *"dòng cuối của stdout là đúng một dòng tổng của libtest"* ở `IN/r3.md:577` (trường hợp stdout có dòng `test result: FAILED. ...` không kèm dòng `test ... FAILED` đứng trước dòng `test result: ok. ...` sẽ lọt qua).
  2. `IN/chay.py:46` chỉ so **số lượng** `int(dat[1]) == so_ca[ten]`, chưa đối chiếu **tập tên ca `ok`** với danh sách từ `<crate>.list` (để chặn ca trùng tên `test a::x ... ok` kèm thiếu `b::y`). Trên thực tế Rust `libtest` không phát trùng tên ca và mỗi lần chạy nhị phân sinh đúng 1 dòng tổng, nên đây là lỗ hổng phòng thủ với đầu ra giả/bị ghép hơn là đường đỏ thật trên ASUS/DESKTOP.
  3. `IN/chay.py:35,114` không kiểm `int(luot) >= 1`: truyền nhầm `luot = 0` trên dòng lệnh sẽ chạy 0 lượt nhưng vẫn ghi `ĐẠT` và thoát `0`.
  4. `IN/chay.py:113` kiểm `sha256` bằng `assert` (sẽ bị bỏ qua nếu chạy với `python -O` / `PYTHONOPTIMIZE=1`).
  5. Chi tiết nhỏ không gây false `ĐẠT`: `kq.write_text(...)` ở `IN/chay.py:19-20` chưa ghi nguyên tử (cắt rỗng trước khi ghi nếu bị tắt đúng khoảnh khắc đó); `in_ra(ghi("KHÔNG ĐẠT"), vi_sao)` ở `IN/chay.py:25` thiếu `flush=True`; khi `--list` lỗi (`IN/chay.py:33-34`) vẫn chạy hết `luot` vòng rồi mới thoát (tốn thời gian, vẫn `KHÔNG ĐẠT`); `tu_kiem()` ở `IN/chay.py:105` chờ cứng 4 giây rồi giết `chay.py` mà không dọn tiến trình con `GIA` đang `time.sleep(60)`.
- **Bằng chứng:** `IN/r3.md:577,579,582`, `IN/chay.py:13,19-25,30-50,101-106,113-114`, `IN/dkmt-hostd-01.log:1-58`, `IN/dkmt-hostd-01.err` (rỗng).
- **Đề xuất vá cả lớp (nếu gia cố `chay.py` trong cùng/sau packet):**
  - Trong `chay.py`:
    - kiểm `if luot < 1` và thay `assert` kiểm băm bằng `if ...: sys.exit(...)`;
    - trả sớm `KHÔNG ĐẠT` khi `--list` lỗi;
    - đếm `so_tong` các dòng bắt đầu bằng `test result:` và đòi `so_tong == 1`;
    - gom danh sách test ID của các dòng `^test (\S+)(?: - should panic)? \.\.\. ok$`, từ chối trùng tên và đòi `set(passed) == set(listed)`;
    - ghi `KET-QUA.txt` qua tệp tạm + `os.replace`, thêm `flush=True` cho `hong()`.
  - **Ca + đột biến khoá cả lớp:** thêm vào `chay.py --tu-kiem` ba chương trình giả (hai dòng `test result:` trước `FAILED` sau `ok`; trùng `a::x ... ok` bỏ `b::y`; `luot = 0`) cùng đột biến bỏ kiểm tập ID / bỏ kiểm `so_tong == 1`.

## Đã kiểm và sạch

- **`dieu-kien-ghi-truong-va-chuyen-trang-thai`:** Diff `IN/r2-r3.patch` không đổi hành vi §2 (chỉ thêm ngày `24-12-2026` ở dòng `IN/r3.md:296`). Đối chiếu `IN/r3.md` §2.1–§2.10 khớp `IN/r4-1874.md`. Đã kiểm lại đủ 12 lời gọi `.check(` trong `IN/supervisor.rs` (các dòng `1197, 1210, 1236, 1244, 1257, 1283, 1303, 1323, 1441, 1560, 1587, 1673`) khớp bảng §2.3; `known.check` đứng trước `pick_mode` (`IN/supervisor.rs:1197-1198`); `EXIT_WAIT = 3 * (5 + 2) = 21s` khớp `IN/http_server.rs:30` (`LEAVE_LIMIT = 2s`) và `IN/bridge.rs:1024` (`5s`); `DRAIN_LIMIT = 30s` khớp `IN/http_server.rs:25`.
- **`khoa-va-ghi-nguyen-tu-tep-trang-thai`:** `IN/osutil.rs:111` chỉ thêm `pub` cho `locks_intact`. `LOCK_WAIT = 20s > LOCK_STALE_AFTER = 15s` (`IN/supervisor.rs:32`, `IN/osutil.rs:21`). `lock_state` (`IN/supervisor.rs:118`) giữ nguyên chuỗi lỗi `FileLock` (kể cả `.lock.gd`). `write_state` (`IN/supervisor.rs:150-200`) tạo tệp tạm rỗng (`0o600` trên Unix) → `lock_acl(&tmp)` → ghi + `sync_all` → `drop(f)` → kiểm `locks_intact(path)` ngay trước mỗi lần `fs::rename` (15 lần, cách 30 ms trên Windows) → xoá tệp tạm khi lỗi.
- **`chay.py` với đầu ra thật trên ASUS và `libtest`:** `IN/dkmt-hostd-01.log` có đúng 53 dòng `test ... ok` (không whitespace, không ANSI) và dòng cuối `test result: ok. 53 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 13.03s` khớp khít `TONG` (`IN/chay.py:13`) và `rb"(?m)^\S+: test\r?$"` (`IN/chay.py:32`); `IN/dkmt-hostd-01.err` rỗng (0 byte), cho thấy panic chủ động của `IN/bridge.rs:1232` được bắt trong luồng test của Rust 1.83 và việc tách `stderr` sang `.err` không làm rớt oan lượt sạch. `stderr=err` là tệp thường nên không deadlock ống; `reconfigure(encoding="utf-8")` ở `IN/chay.py:111` tránh lỗi mã hoá console Windows.
- **Quan hệ `ADR-0060` M3(a) và §6.6–§6.7:** §6.6 (`IN/r3.md:573`) dựng cả SHA nền và SHA ứng viên trên Linux trong cùng lệnh; §6.7 (`IN/r3.md:584`) chạy nền 1 lượt mỗi crate vào thư mục riêng bằng cùng `chay.py` và không dùng để miễn ca nào. `chay.py` lưu đủ `<crate>.list`, `<crate>-XX.log`, `<crate>-XX.err` và `KET-QUA.txt`.
- **Trình bày, dòng khai, số học và kế thừa (`tuan-thu-trinh-bay-dac-ta`):**
  - Ba dòng khai đầu tệp (`IN/r3.md:1-3`) khớp `soan-spec/SKILL.md` §3 và `ADR-0069` Q1; không có `ADR-0052`.
  - Không còn tham chiếu hoạt động tới `cham.py` hay `so-do.py` (chỉ nhắc trong §0.1 và đoạn xét lại cách làm ở §10).
  - Số học §3 và §7 (`IN/r3.md:325-336,591`): `752 + 1356 = 2108`, `285 + 4 = 289`, `2108 + 13 + 1 = 2122`, `289 + 4 + 1 = 294`, `2122 + 5 = 2127`, dư `73` tới `2200`, `1356 / 2122 ≈ 63,9%` (ghi ~64%).
  - Đếm `tu_kiem` ở `IN/r3.md:582`: 14 kiểu × 2 crate = 28 khớp đúng `IN/chay.py:85`.
  - Đếm lớp kế thừa §10 (`IN/r3.md:609-622`): đúng `ADR-0069` Q3 mục 2 (mọi lớp ≥ 2 ở #1874 đặt bằng 2); sau lượt 1 và lượt 2 (`changes_requested`), `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` và `tuan-thu-trinh-bay-dac-ta` đều ở mốc 4 lần, và đặc tả ghi rõ `r3` là bản cuối cùng.
  - Thứ tự §3 vẫn giữ điều kiện chờ #1900 merge trước, đúng quyết định đã chốt.

## Không đo được

- Không chạy lệnh terminal nên không tự tính `sha256` của `IN/r3.md`, không tự kiểm ba phép đo OID land của `ADR-0055` và `ADR-0053`, và không tự chạy `git diff --numstat` để xác minh trực tiếp phép tách `752/1352` của r4 và `752/1356` của bản thử (`IN/r3.md:325`).
- Không đọc được comment trên GitHub Issue #1902 nên không xác minh được các mục sổ `xet_lai_cach_lam` (theo `ADR-0069` Q6) cho lượt 2 của cả `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` lẫn `tuan-thu-trinh-bay-dac-ta` (chỉ thấy đoạn xét lại cách làm cho `cham.py` trong `IN/r3.md:622`).
- Không chạy `chay.py`, `chay.py --tu-kiem`, `cargo test`, `test_dkmt.py`, `build-release.sh --check` hay đột biến; toàn bộ số đo trên Linux, ASUS, DESKTOP (`IN/r3.md:77-94,582,627-636`) là lời khai của người soạn.
- Chỉ được cấp `IN/dkmt-hostd-01.log` và `IN/dkmt-hostd-01.err` của `dkmt-hostd` lượt 1; chưa đọc đầu ra thật trên ASUS của `dkmt-router` (29 ca).
- Khối `nang_tran` (§7) đang chờ chủ kho duyệt; không tính là lỗi theo phạm vi review.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-3",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "6053332563d1751a5f65a06bf3795ca307d343005c588a3620bd6bb90ed4569e",
  "luc": "2026-12-25T00:14:00Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "stdout",
  "ket_luan": "approve",
  "findings": [
    {
      "id": "F01",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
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
      "finding_ids": ["F01"],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "khoa-va-ghi-nguyen-tu-tep-trang-thai",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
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
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ HỜ",
      "bang_chung": "IN/chay.py:13,33-46 da bo cham.py, tach stderr sang .err (khop IN/dkmt-hostd-01.log va .err rong), bat FAILED ngay tren stdout (do_roi_ok, do_roi_treo), xep --list loi/rong vao KHONG DAT, bat measured=0 va dung rc=p.wait(). Con P3 gia co: chua dem so dong test result: == 1 (IN/chay.py:40,45 lech nhe IN/r3.md:577), chua so tap ten ca ok voi .list, chua chan luot<=0 (IN/chay.py:35,114), dung assert kiem bam (IN/chay.py:113), ghi KET-QUA.txt chua nguyen tu (IN/chay.py:19-20)."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Da va du ca 5 y con: them ngay 24-12-2026 tai IN/r3.md:296; giai thich ro tach ma/ca 752/1352 (r4) va 752/1356 (ban thu) tai IN/r3.md:325; bo sung phep quet thu tu Win32 vao ghi chu L6 tai IN/r3.md:567; chot lenh dung va thu muc rieng cho luot nen tai IN/r3.md:573,584; so bam khong phan biet hoa/thuong bang bam.lower() tai IN/chay.py:113."
    }
  ]
}
```

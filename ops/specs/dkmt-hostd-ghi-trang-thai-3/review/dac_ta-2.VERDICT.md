VERDICT: changes_requested

- Đặc tả được review: `IN/r2.md` (`dkmt-hostd-ghi-trang-thai-3` r2, Issue #1902), băm `sha256` như được giao: `3b9de57e63264a48f73e455e1290efbeb47402dba90d76b96945b984d3a3e08a` (tôi không chạy lệnh terminal nên không tự tính lại băm; chỉ đọc tệp và không sửa bất kỳ tệp nào).
- Nền đối chiếu: clone kho tại `master` `9e72107b9b027d2e367b0bed6ae0238a442b4428`, bản cũ `IN/r4-1874.md`, lượt 1 `IN/dac_ta-1.VERDICT.md`, patch `IN/r1-r2.patch`, bản thử `IN/supervisor.rs`, `IN/http_server.rs`, `IN/osutil.rs`, `IN/fileguard.rs`, `IN/bridge.rs`, cùng `IN/chay.py` và `IN/cham.py`.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| ID lượt 1 | `class_slug` | Nhãn | Đối chiếu từng ý con và bằng chứng tự đọc |
|---|---|---|---|
| `F01` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | VÁ HỜ | Phần chữ của `IN/r2.md` đã vá đủ ba ý con: (1) §6.7 mục 3 thêm điều kiện *"chỉ khi chưa lượt nào thấy ca đỏ"* (`IN/r2.md:578`); (2) §6.6 khôi phục dựng chéo `x86_64-pc-windows-gnu` + `strip` + `sha256` (`IN/r2.md:571`), G20 và §6.7 nêu rõ cả hai crate (`IN/r2.md:537`, `IN/r2.md:576`), thêm đoạn giải thích quan hệ với `ADR-0060` M3(a) (`IN/r2.md:584`); (3) §6.7 mục 2 đổi thành *"tệp ngoài `write_set`"* (`IN/r2.md:577`). **Tuy nhiên**, hai chương trình `IN/chay.py` và `IN/cham.py` được §6.7 giao việc thi hành vẫn còn lỗ hổng thật: `IN/cham.py:15` dùng `dict(...)` nên ghi đè mất `FAILED` khi trùng tên ca; `IN/cham.py:33` bỏ qua `"panicked at"` khi `rc is None` (trả `CHƯA ĐO` thay vì `KHÔNG ĐẠT`); `IN/cham.py:27` xếp `<crate>.list` có `rc != 0` vào `thieu` (`CHƯA ĐO`) thay vì `KHÔNG ĐẠT`; `IN/cham.py:16` không bắt buộc `measured == 0` và thiếu neo cuối dòng ở `IN/cham.py:15-16`; `IN/chay.py:17` gộp `stderr` vào `stdout` trong khi `IN/bridge.rs:1232`, `IN/osutil.rs:86` và `IN/supervisor.rs:3020,3050` có ghi `stderr` từ luồng/tiến trình con chưa bị libtest bắt. Chi tiết ở `F01` bên dưới. |
| `F02` | `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | ĐÃ VÁ THẬT | Đủ cả ba ý con: (1) G16 nay kiểm đúng SID người dùng hiện tại lấy từ `user_sid()` (quy đổi hậu tố `-500` thành `LA`), kèm đột biến `S-1-1-0` (`IN/r2.md:534`, `IN/supervisor.rs:2978-2986`); (2) G18 thêm phép quét tĩnh thứ tự Win32 `(QueryFullProcessImageName|GetExitCodeProcess|WaitForSingleObject)W?\(h, ` khớp đúng 3 dòng theo thứ tự tại `IN/supervisor.rs:714,716,717` (`IN/r2.md:536`, `IN/r2.md:563`); (3) G20 chốt phép đo `không cảnh báo mới` bằng đếm dòng `^warning` từ `cargo +1.83.0 test --locked --no-run` dựng lại từ đầu, so với nền từng crate, từng nền (`IN/r2.md:78`, `IN/r2.md:537`). |
| `F03` | `tuan-thu-trinh-bay-dac-ta` | VÁ HỜ | Đã vá 4/5 ý con: `IN/r2.md:292` chép đủ số đo DESKTOP `5,03 / 5,03 / 7,06` giây thay cho dẫn chiếu `(§1)`; `IN/r2.md:385` ghi rõ ngoại lệ G18, G20; `IN/supervisor.rs:1197` đã dời `known.map_or(Ok(()), |k| k.check(&before))?;` lên trước `pick_mode` (`IN/supervisor.rs:1198`); `IN/r2.md:614` bổ sung `(F15 ở lượt 4)`; năm mốc UTC ở `IN/r2.md:83,300,623,624,632` đã có ngày. **Còn sót** `(18:13Z)` chưa kèm ngày ở `IN/r2.md:295`, và r2 phát sinh thêm vài lệch trình bày nhỏ (`IN/r2.md:73` với `IN/r2.md:327-329`, ghi chú L6 ở `IN/r2.md:565`, dẫn chiếu thư mục lượt nền ở `IN/r2.md:571,584`). Giữ `F03` ở mức P3. |

## Bảng lớp

| `class_slug` | Bất biến | Số chỗ đã quét | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---:|---|---|---|
| `dieu-kien-ghi-truong-va-chuyen-trang-thai` | Một lệnh chỉ ghi, tắt hay mở khi danh tính trên đĩa vẫn đúng như nó thấy lần cuối; §2 không trôi khác `r4-1874.md` | Toàn bộ diff `IN/r1-r2.patch` trên §2 + `start` (`IN/supervisor.rs:1194-1198`) + 12 nơi `.check(` | — | `dong` | `null` |
| `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien` | Mỗi quy tắc ở mỗi nơi áp dụng có ca và đột biến khoá; cách chấm §6.7 (`chay.py` / `cham.py`) không cho ca đỏ, thiếu ca hay dựng sai lọt qua, không làm lượt sạch trên Windows rớt oan | `IN/chay.py` (26 dòng), `IN/cham.py` (95 dòng, 16 ca `--tu-kiem`), §6.4 G16/G18/G20, §6.5–§6.7, `IN/bridge.rs:1227-1237`, `IN/fileguard.rs:1350-1474`, `IN/supervisor.rs:714-717,2978-2986,3020,3050`, `IN/osutil.rs:86` | `F01` | `mo` | `P2` |
| `khoa-va-ghi-nguyen-tu-tep-trang-thai` | Mọi ghi qua `FileLock`, tệp tạm rỗng → đặt quyền → ghi/`sync_all` → kiểm `locks_intact` ngay trước mỗi `rename` → thử lại Windows → dọn tệp tạm khi lỗi | `IN/r1-r2.patch` (không đổi §2.1), `IN/osutil.rs:111`, `IN/supervisor.rs:160-200` | — | `dong` | `null` |
| `tuan-thu-trinh-bay-dac-ta` | Đủ dòng khai, mục bắt buộc `soan-spec` L1–L7, thứ tự §3, đếm kế thừa §10 theo `ADR-0069` Q3/Q4, không sót tham chiếu cũ, số liệu nhất quán | Toàn bộ `IN/r1-r2.patch`, `IN/r2.md` §1, §2.10, §3, §6.5–§6.7, §7, §10, §11 | `F03` | `mo` | `P3` |

## Chi tiết finding

### F01 — P2 — `nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien`

- **Chỗ trong đặc tả:** `IN/r2.md:571`, `IN/r2.md:576-584` (§6.6, §6.7 mục 1–3 và đoạn `ADR-0060` M3), thi hành qua `IN/chay.py:10-26` và `IN/cham.py:14-40,64-81`.
- **Cơ chế hỏng:** `IN/chay.py` và `IN/cham.py` chưa khoá kín các bất biến mà §6.7 tuyên bố; cả bốn đường dưới đây đều chưa có ca trong `cham.py --tu-kiem` (`IN/cham.py:64-81`):
  1. **`dict(...)` ghi đè mất `FAILED` khi trùng tên ca (`IN/cham.py:15`):**
     - *Kịch bản hỏng:* (i) Trạng thái đầu: `<crate>.list` có `a::x`, `b::y`, `rc=0`. (ii) Thứ tự việc: nhật ký `dkmt-hostd-04.log` có `test a::x ... FAILED`, sau đó có `test a::x ... ok`, `test b::y ... ok`, dòng tổng `test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.1s` và `rc=0` (ví dụ nhật ký bị ghép/chồng dòng hoặc chữ in lọt ra stdout). (iii) Kết quả sai: `dict(re.findall(...))` giữ mục cuối (`ok`), `hong` rỗng, `set(ca) == ten_ca`, `tong` khớp → `cham.py` trả `0` (`ĐẠT`).
  2. **Bỏ qua `"panicked at"` khi `rc is None` (`IN/cham.py:33`) — trái trực tiếp §6.7 mục 3 (`IN/r2.md:578`):**
     - *Kịch bản hỏng:* (i) Trạng thái đầu: đang chạy `chay.py` trên Windows. (ii) Thứ tự việc: trong `dkmt-hostd-04.log`, một ca panic và in `thread '...' panicked at ...`, sau đó tiến trình chết đột ngột/treo/bị ngắt trước khi libtest in `test ... FAILED` và trước khi `chay.py:18` ghi `rc=` (`rc is None`). (iii) Kết quả sai: `"panicked at" in doc(ten) and rc not in (0, None)` thành `False`, rơi xuống `elif rc is None: thieu.append(ten)` → `cham.py` trả `2` (`CHƯA ĐO`) thay vì `1` (`KHÔNG ĐẠT`), khiến người chạy xếp *chưa đo* và chạy lại trọn lệnh.
  3. **`<crate>.list` thoát mã khác 0 bị xếp `CHƯA ĐO` thay vì `KHÔNG ĐẠT` (`IN/cham.py:27`):**
     - *Kịch bản hỏng:* (i) Trạng thái đầu: `[tep, "--list"]` chạy trên Windows. (ii) Thứ tự việc: `--list` in đủ danh sách ca rồi panic/thoát `rc=101` (ghi `rc=101` ở cuối `dkmt-hostd.list`); các tệp `.log` chưa chạy kịp hoặc khớp đúng `ten_ca`. (iii) Kết quả sai: `IN/cham.py:27` đẩy `dkmt-hostd.list` vào `thieu` thay vì `do` → `cham.py` trả `2` (`CHƯA ĐO`) thay vì `1` (`KHÔNG ĐẠT`). Tương tự khi `.list` trả `rc=0` với `0` ca và các lượt `.log` chưa có.
  4. **Lỏng regex dòng tổng, dòng ca và dòng `rc=` (`IN/cham.py:14-16`):**
     - *Kịch bản hỏng:* `IN/cham.py:16` để `\d+ measured` không kiểm bằng `0` và thiếu neo cuối dòng (`; finished in ...$`); `IN/cham.py:15` thiếu neo cuối dòng sau `(\w+)` (dòng `test a::x ... ok FAILED` vẫn khớp `ok`); `IN/cham.py:14` (`^rc=(-?\d+)\s*\Z`) chỉ bắt dòng `rc=` cuối cùng nên nhật ký bị nối hai lượt (`rc=101\nrc=0\n`) vẫn khớp `rc=0`.
  5. **Gộp `stderr` vào `stdout` ở `IN/chay.py:17` (`stderr=subprocess.STDOUT`):**
     - *Kịch bản hỏng:* (i) Trạng thái đầu: chạy sạch `dkmt-hostd` trên Windows. (ii) Thứ tự việc: các luồng/tiến trình con chưa chịu bộ bắt stdout của libtest ghi thẳng vào `stderr` — `IN/bridge.rs:1232` (`a_panic_while_starting_frees_the_next_caller` chủ động `panic!` trong `thread::spawn`), `IN/osutil.rs:86` (ca `g2c` với `.lock.gd` cũ), `IN/http_server.rs:730`, và tiến trình `node` kế thừa `stderr` trong `g21` (`IN/supervisor.rs:3020,3050`). (iii) Kết quả sai: hai chiều — (a) chữ in xen giữa từ `stderr` có thể làm hỏng đầu dòng `^test ` / `^test result:` của lượt sạch (trả `KHÔNG ĐẠT` oan), hoặc tay cầm con còn sống ghi sau `\nrc=0\n` làm mất khớp `\Z` (trả `CHƯA ĐO` oan); (b) vì `bridge.rs:1232` luôn in `panicked at` ra `stderr` ngay cả ở lượt xanh, không thể gỡ `rc is None` khỏi `IN/cham.py:33` một cách an toàn nếu chưa tách `stdout`/`stderr`.
- **Bằng chứng:** `IN/r2.md:571`, `IN/r2.md:576-584`, `IN/chay.py:10-26`, `IN/cham.py:14-40`, `IN/cham.py:64-81`, `IN/bridge.rs:1227-1237`, `IN/osutil.rs:86`, `IN/http_server.rs:730`, `IN/supervisor.rs:3020`, `IN/supervisor.rs:3050`.
- **Đề xuất vá cả lớp (sửa một chỗ ở `chay.py`/`cham.py`, rồi dẫn chiếu ở §6.6–§6.7):**
  - Trong `chay.py`: tách riêng `stdout` (`<crate>-XX.log`) và `stderr` (`<crate>-XX.err`); ghi tệp tóm tắt băm hai nhị phân (ví dụ `manifest.json`) để đối chiếu với kết quả.
  - Trong `cham.py`:
    - parse `<crate>.list` tách biệt `rc is None` (`thieu`) khỏi `rc != 0` hoặc `rc == 0` với `0` ca (`do`);
    - parse danh sách kết quả ca thành `list`, từ chối mọi dòng `test ...` bị trùng tên ca hoặc có phần dư sau trạng thái (`$` cuối dòng);
    - bắt buộc đúng một dòng `rc=` trong tệp (`len(rc_all) == 1`), bắt `measured == 0` và neo cuối dòng tổng (`; finished in \d+\.\d+s\s*$`);
    - kiểm `"panicked at"` ở `stdout` (hoặc sau khi đã tách `stderr` thì phân biệt riêng `panicked at` không có `rc=0` với panic dự kiến của `bridge.rs:1232` trên `stderr`).
  - **Ca + đột biến khoá cả lớp:** thêm vào `cham.py --tu-kiem` các nhật ký giả: (i) `FAILED` rồi `ok` cùng tên ca ⇒ `1`; (ii) trùng `ok` hai lần cùng tên ca ⇒ `1`; (iii) `panicked at` ở `stdout` kèm `rc is None` ⇒ `1`; (iv) `.list` có `rc=101` (cả khi thiếu log lẫn khi log đủ) ⇒ `1`; (v) `.list` rỗng với `rc=0` khi thiếu log ⇒ `1`; (vi) `1 measured` và hậu tố lạ sau `filtered out` ⇒ `1`; (vii) hai dòng `rc=101\nrc=0\n` ⇒ `1`; (viii) `stderr` có `panicked at` và `[dkmt] leftover lock guard` ở tệp `.err` riêng trong khi `.log` sạch và `rc=0` ⇒ `0`.

### F03 — P3 — `tuan-thu-trinh-bay-dac-ta`

- **Chỗ trong đặc tả:** `IN/r2.md:73`, `IN/r2.md:295`, `IN/r2.md:327-329`, `IN/r2.md:563-565`, `IN/r2.md:571`, `IN/r2.md:584`, `IN/chay.py:12`.
- **Cơ chế hỏng:** Một số lệch trình bày và thiếu nhất quán nhỏ còn sót hoặc mới phát sinh ở r2:
  1. `IN/r2.md:295` còn `(18:13Z)` chưa ghi ngày `24-12-2026` cạnh mốc giờ (`soan-spec` L5).
  2. Mâu thuẫn nội tại về phần tách mã/ca của `supervisor`: `IN/r2.md:73` viết so với mã r4 chỉ thêm kiểm SID ở **ca** `g16` và dời thứ tự một dòng trong `start`, nhưng bảng `numstat` ở `IN/r2.md:327-329` lại tăng *“— trong đó mã”* từ `748` lên `752` (+4) và giữ nguyên *“— trong đó ca kiểm thử”* ở `1356` (tổng `2108` vẫn khớp nội tại với `2122` và `2127` ở §7).
  3. Ghi chú năm vế L6 ở `IN/r2.md:565` chưa nhắc phép quét thứ tự Win32 mới thêm ở `IN/r2.md:563` (cụ thể vế (b): phụ thuộc việc giữ nguyên lời gọi `QueryFullProcessImageNameW(h, ` trên một dòng, dù khi ngắt dòng sẽ fail-closed vì không đủ 3 dòng).
  4. `IN/r2.md:584` yêu cầu chạy một lượt nền mỗi crate *"dựng trong cùng lệnh dựng, lưu cạnh kết quả của ứng viên"*, trong khi `IN/r2.md:571` (§6.6) chỉ ghi lệnh dựng ứng viên; đồng thời cần ghi rõ lưu ở **thư mục riêng** cạnh thư mục ứng viên vì `IN/cham.py:38` báo `lượt thừa` với mọi `<crate>-*.log` khác `01`–`10` trong cùng thư mục.
  5. Chi tiết nhỏ: `IN/chay.py:12` so băm phân biệt hoa/thường (trong khi `Get-FileHash` trên PowerShell trả chữ hoa); thêm `.lower()` sẽ tránh lỗi thao tác.
- **Bằng chứng:** `IN/r2.md:73`, `IN/r2.md:295`, `IN/r2.md:327-329`, `IN/r2.md:563-565`, `IN/r2.md:571`, `IN/r2.md:584`, `IN/cham.py:38`, `IN/chay.py:12`.
- **Đề xuất vá cả lớp:** Rà một lượt khi lên `r3`: thêm ngày cho `(18:13Z)`, đo/ghi lại đúng phần tách mã và ca của `supervisor`, bổ sung phép quét thứ tự vào mục L6, ghi rõ cách dựng/thư mục của lượt nền ở §6.6–§6.7, và `.lower()` khi so băm ở `chay.py:12`.

## Đã kiểm và sạch

- **`dieu-kien-ghi-truong-va-chuyen-trang-thai`:** Đối chiếu toàn bộ `IN/r1-r2.patch`: hành vi §2 giữ nguyên so với `r4-1874.md`. `IN/supervisor.rs:1197` nay gọi `known.map_or(Ok(()), |k| k.check(&before))?;` ngay sau lần đọc đầu, trước `pick_mode` (`IN/supervisor.rs:1198`), khớp đúng §2.3 nơi 9.
- **`khoa-va-ghi-nguyen-tu-tep-trang-thai`:** Không đổi trong `IN/r1-r2.patch`. `IN/osutil.rs:111` chỉ thêm `pub` cho `locks_intact`; `write_state` (`IN/supervisor.rs:160-200`) tạo tệp tạm rỗng (`0600` trên Unix) → `lock_acl(&tmp)` → ghi + `sync_all` → `drop(f)` → kiểm `locks_intact(path)` ngay trước mỗi `fs::rename` (15 lần, cách 30 ms trên Windows) → xoá tệp tạm khi lỗi.
- **CRLF trên Windows ở `IN/cham.py`:** `Path.read_text("utf-8", "replace")` dùng universal newlines mặc định (`newline=None`) nên `\r\n` được chuẩn hoá thành `\n`; xuống dòng Windows không làm gãy regex của `cham.py`. Các ca `#[should_panic]` được `(?: - should panic)?` xử lý đúng.
- **Các sửa của `F02` trong `IN/r2.md` và bản thử:**
  - `IN/supervisor.rs:2978-2986` (`g16`) kiểm đủ `D:P`, 3 ACE `FA`, `SY`, `BA`, và SID người dùng hiện tại (`LA` nếu tận cùng `-500`).
  - `IN/supervisor.rs:714,716,717` (`process_image`) đúng thứ tự `QueryFullProcessImageNameW(h, `, `GetExitCodeProcess(h, `, `WaitForSingleObject(h, `, khớp regex ở `IN/r2.md:563`.
  - G20 (`IN/r2.md:537`) đã nối về phép đếm `^warning` từ `cargo +1.83.0 test --locked --no-run` dựng lại từ đầu ở `IN/r2.md:78`.
- **Số học tổng ở §3 và §7 (`IN/r2.md:327-333,591`):** `2108 + 13 + 1 = 2122`, `289 + 4 + 1 = 294`, `2122 + 5 = 2127`, dư `73` tới `2200`; `1356 / 2122 ≈ 63,9%` (ghi ~64%). Ba dòng khai đầu tệp và bảng kế thừa §10 không đổi so với lượt 1.
- **Thứ tự §3:** vẫn giữ điều kiện chờ #1900 merge trước, đúng quyết định đã chốt.

## Không đo được

- Không chạy lệnh terminal nên không tự tính `sha256` của `IN/r2.md`, không tự kiểm ba phép đo OID land của `ADR-0055` và `ADR-0053`, và không tự chạy `git diff --numstat` giữa `c423bf06` và `IN/` (nên chưa xác minh được 4 dòng tăng ở `748 → 752` tại `IN/r2.md:328` nằm trước hay sau `mod tests {`).
- Không chạy `cham.py --tu-kiem`, `chay.py`, `cargo test`, `test_dkmt.py`, `build-release.sh --check` hay chương trình đột biến. Toàn bộ số đo trên Linux, ASUS, DESKTOP và bản thử (`IN/r2.md:75-92,563,582,623-633`) là lời khai của người soạn.
- Chưa đọc toàn bộ mã test của crate `dkmt-router` để kiểm có ca nào in `stderr` xen dòng hoặc dùng `#[should_panic]` đặc biệt hay không.
- Khối `nang_tran` (§7) đang chờ chủ kho duyệt, không tính là lỗi theo phạm vi review.

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "dkmt-hostd-ghi-trang-thai-3",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "3b9de57e63264a48f73e455e1290efbeb47402dba90d76b96945b984d3a3e08a",
  "luc": "2026-12-24T23:44:22Z",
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
      "finding_ids": ["F01"],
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
  "doi_chieu": [
    {
      "finding_id_truoc": "F01",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "VÁ HỜ",
      "bang_chung": "IN/r2.md:537,571,576-584 da sua chu, nhung IN/cham.py:14-16,27,33 va IN/chay.py:17 van con lo hong: dict() ghi de FAILED bang ok, bo qua 'panicked at' khi rc is None, xep .list rc!=0 vao CHUA DO, bo sot measured va neo cuoi dong, gop stderr vao stdout trong khi IN/bridge.rs:1232 va IN/osutil.rs:86 ghi stderr ngoai bo bat."
    },
    {
      "finding_id_truoc": "F02",
      "class_slug": "nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "IN/r2.md:534 va IN/supervisor.rs:2978-2986 kiem SID nguoi dung (LA cho -500) kem dot bien S-1-1-0; IN/r2.md:536,563 quet thu tu Win32 khop IN/supervisor.rs:714,716,717; IN/r2.md:78,537 chot phep do so dong ^warning tu cargo +1.83.0 test --locked --no-run."
    },
    {
      "finding_id_truoc": "F03",
      "class_slug": "tuan-thu-trinh-bay-dac-ta",
      "nhan": "VÁ HỜ",
      "bang_chung": "Da va tai IN/r2.md:83,292,300,385,614,623,624,632 va IN/supervisor.rs:1197; con sot (18:13Z) thieu ngay tai IN/r2.md:295 va phat sinh lech tach ma/ca giua IN/r2.md:73 voi IN/r2.md:327-329, ghi chu L6 o IN/r2.md:565, thu muc luot nen o IN/r2.md:571,584."
    }
  ]
}
```

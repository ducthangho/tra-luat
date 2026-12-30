# VERDICT — Review đặc tả wp2178 r1 (E2b, lượt 1, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2178-r1.md` (sha256: `7dd1ff3e32a1bae884ecae74a543a3bd7c92ed5d77e6538175c36f6cf4615e57`, đã kiểm khớp trước khi đọc)
- **Đặc tả phụ thuộc:** `wp2175-r3.md` (`34013eccdfc5ff8d76e66feb3350cec6b861e09ecd22867fa9b46d5ece4af695`), `VERDICT-wp2175-luot3.md` (`e670e6c89b6648327136f3682106603fcb72f139bc0ad6a42ee9da775a7ba830`), `wp2159-r1-frozen.md` (`4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`), `wp2149-r1.md` (`06b1ba8bfb0073e60a7b8852b6ac226d1a77e7a673428f3e6eb12fdcba15a9d2`), `VERDICT-wp2149-luot1.md` (`063426935562b698599ee2cd858707cb97c7e69c7b73859b3212aca4111bcc67`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (tree `eed5ee8f645abe931d1089640d29331792b7bbf1`, worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0052`, `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067` (E1–E5), `ADR-0068` (Q1 / `INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §5, §8, §8.3, §12.
- **Lượt:** 1 (review đặc tả `r1`, chưa có mã `T`)

## Tóm tắt

Thiết kế tổng thể của `wp2178 r1` đúng hướng: vòng chờ cắt lát trong luồng chính loại hẳn race luồng nền và biến môi trường test; M2 fail-safe về `null` trên mọi lỗi đọc/khuôn; M4 xử lý sạch nhánh thiếu `pid` và lần `stop` thứ hai cho `mo_coi` mà không mâu thuẫn với `wp2175 r3` hay `t32`; số đột biến (`18`) và ước lượng kích thước (`397/450`) khớp chính xác; phân loại Windows theo `ADR-0060` M3 đúng thứ tự (`required` trước miễn).

Tuy nhiên, còn **2 lớp P2** và **1 lớp P3** mở (0 P0, 0 P1), nên chưa đủ điều kiện `approve` (theo `ADR-0060` M1, `approve` đòi 0 P0, P1, P2 mở):

1. **P2 — `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`, 2 biểu hiện):**
   - Hợp đồng ghi/đọc `nhip` lệch CRLF trên Windows: M1.3 (`L101`) không đòi `newline="\n"` hay `write_bytes`, trong khi `_ghi_so` (`launcher.py:2491`) dùng `write_text` không `newline="\n"` (đã tự đo trên Windows sinh `\r\n`), còn M2 (`L116-117`) đòi *"đọc tối đa 64 byte, giải mã `ascii`"* và khớp `...\n?` (đã tự đo trả `None` với `\r\n`), trái khẳng định *"Windows: nhịp vẫn được ghi ... không phụ thuộc nền"* ở `ngoai_pham_vi` (`L240`).
   - Vị trí lần `_ghi_nhip` đầu tiên (`L97-98`) chưa khoá rõ có nằm **trong** khối `try:` bọc `except KeyboardInterrupt` hay không; nếu đặt trước `try:`, ngắt ở lần ghi nhịp đầu sẽ rơi ra ngoài `p.wait` (`launcher.py:3797-3800`) vào lưới ngoài E1b (nơi `run.json` chưa có khoá `nhip_loi`).
2. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`, 5 biểu hiện):**
   - `Kiểm chung:255` bảo chạy các đột biến ở bảng neo, trong khi `nghiem_thu:148` đòi `chay_dot_bien()` trả `(0, 0)`; thực tế `124_khi_chau_con_song` (`launcher_test.py:19935-19942`) mang nhãn `("posix", ...)`, nên trên Linux trả `(0, 1)` (`KHONG_DO`) và trên Windows cũng không giết được bằng `t62`.
   - Danh sách test tập trung (`Kiểm chung:254-255`) bỏ sót `t116` (được đòi ở `nghiem_thu:147`), `t63` (trong khi `t62` bỏ qua trên Linux), hai ca đích của hai đột biến kia trong bảng neo (`r1252_status_va_chu_ky_byte_la`, `t52_so_hong_KHONG_duoc_im_lang`), và các ca kiểm toàn sổ/đối chiếu `status` (`r1757_cach_ly`, `r2118_*`).
   - A4 (`L203-204`) thiếu khẳng định `ket_thuc_utc` (M4.1 đòi ghi), không nói rõ/không kiểm cả `nhip` hợp lệ lẫn thiếu `nhip` (`khong_co`) cho nhánh M4.1, và chưa kiểm thông điệp `"so khong co pid"` ở nhánh 3.
   - A1 (`L172`) chỉ tiêm `KeyboardInterrupt` ở lần `_ghi_nhip` thứ **hai** (không canh được lần đầu có nằm trong `try:` hay không), chưa kiểm `type(so["nhip_loi"]) is int` (`False == 0` trong Python), và chưa nói rõ kiểm `OSError` cả trên `os.replace` / thư mục đã bị xoá.
3. **P3 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`, 6 biểu hiện):**
   - M1.4 (`L108-110`) và `chua_do_duoc` (`L286`) khai *"nhánh lưới ngoài của E1b chỉ mang giá trị của lần ghi gần nhất"* và *"luôn có mặt ở lần ghi sổ cuối"*, nhưng do `ban_ghi["nhip_loi"] = 0` đặt sau `_ghi_so` ở `launcher.py:3769` và không có `_ghi_so` nào trước `L3967`, lưới ngoài E1b Nhánh B2 đọc sổ **không hề có khoá `nhip_loi`** (các lối thoát sớm trước vòng lặp cũng không có).
   - Cùng 5 điểm câu chữ nhỏ (`nguon_cap_viec:41`, `ngoai_pham_vi:247`, `hinh_dang_ke_thua:57`, `M2` `is_file()`/lịch hợp lệ, `M4.1` stdout `KET LUAN`).

**Lưu ý đếm `ADR-0069` Q4.2 & Q6:** vì `ket_luan` là `changes_requested`, ba lớp kế thừa **`F05`, `F04`, `F07`** tăng từ đếm **2** lên **3** (không chạm dừng cứng 5). Trước lượt sửa kế tiếp, phiên điều phối phải ghi mục sổ `uy_quyen_quyet_dinh.v1` loại `xet_lai_cach_lam` neo đúng lượt `(dac_ta, 1)` trên Issue #2178 cho cả ba slug theo `ADR-0069` Q6 (không cần hỏi chủ kho vì không rơi vào E1/E3).

## Bảng lớp

| `class_slug` | Mức | Số biểu hiện | Vị trí trong đặc tả | Trạng thái | Đếm `ADR-0069` |
|---|---:|---:|---|---|---:|
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`) | **P2** | 2 | M1.2 (`L97-98`), M1.3 (`L101`), M2 (`L116-117`), `ngoai_pham_vi` (`L240`) | mở | **3** (2 → 3; cần `xet_lai_cach_lam`) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) | **P2** | 5 | `nghiem_thu` (`L147-148`), A1 (`L171-172`), A4 (`L203-207`), `Kiểm chung` (`L254-255`) | mở | **3** (2 → 3; cần `xet_lai_cach_lam`) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) | **P3** | 6 | `nguon_cap_viec` (`L41`), `hinh_dang_ke_thua` (`L57`), M1.4 (`L108-110`), M2 (`L116-117`), M4.1 (`L131-134`), `ngoai_pham_vi` (`L247`), `chua_do_duoc` (`L286`) | mở | **3** (2 → 3; cần `xet_lai_cach_lam`) |
| `bo-sot-ca-va-neo-dot-bien-bi-pha` (`F11`) | — | 0 | *Neo đột biến chạm vùng sửa* (`L155-159`), *Chốt 2* (`L49-52`) | không có finding | **0** (khởi đầu 0 theo Q3) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` (`F02`) | — | 0 | M2 (`L115-120`), A2 (`L181-199`) | không có finding | **2** (giữ nguyên) |

Tổng: **3 lớp mở** (0 P0, 0 P1, 2 P2, 1 P3), **13 biểu hiện**.

## Chi tiết từng finding

### 1. `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` (`F05`) — **P2** (2 biểu hiện)

- **Vị trí:** `wp2178-r1.md:97-98`, `L101`, `L116-117`, `L240`.
- **Bằng chứng tự đo:**
  1. **Lệch xuống dòng CRLF trên Windows giữa M1.3 và M2.** `launcher.py:2491` (`_ghi_so`) gọi `tam.write_text(_json_an_toan(...), encoding="utf-8")` **không** truyền `newline="\n"`. M1.3 (`L101`) chỉ ghi *"kết thúc bằng `\n`"*, M2 (`L116-117`) ghi *"Mở `thu_muc / "nhip"`, đọc tối đa 64 byte, giải mã `ascii`"* và khớp `re.fullmatch(r"([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z)\n?", noi_dung)`. Tự đo bằng Python ngay trên môi trường Windows này:
     - `p.write_text('2026-12-30T09:00:00Z\n', encoding='ascii')` ghi ra **`b'2026-12-30T09:00:00Z\r\n'`**.
     - `re.fullmatch(pat, raw[:64].decode('ascii'))` trả **`False` / `None`** (`null`)!
     - `re.fullmatch(pat, open(p, 'r', encoding='ascii').read(64))` trả **`True`**.
     Do đó nếu executor chép mẫu `write_text` của `_ghi_so` và đọc nhị phân `"rb"` theo M2, mọi tệp `nhip` hợp lệ do `_ghi_nhip` tạo trên Windows sẽ bị `status` đọc thành `null`, trái câu *"macOS và Windows: nhịp vẫn được ghi (vòng lặp và `_ghi_nhip` không phụ thuộc nền)"* ở `ngoai_pham_vi` (`L240`).
  2. **Mơ hồ vị trí lần `_ghi_nhip` đầu tiên so với khối `try:` của `p.wait`.** M1.2 (`L97-98`) viết *"Ngay trước khi vào vòng, gọi `_ghi_nhip` một lần, để tệp `nhip` có mặt sớm. Khối `except KeyboardInterrupt` hiện có ... bọc cả vòng, nên ngắt tới trong `_ghi_nhip` đi đúng đường ngắt hiện có."* Nếu executor đặt lần gọi đầu **ngoài** (phía trên) `try:` của `launcher.py:3778`, `KeyboardInterrupt` tới ở lần ghi nhịp đầu sẽ không vào `except KeyboardInterrupt` tại `L3797-3800` (bỏ qua khối `finally:` `L3801-3809` và thoát sang decorator ngoài `_voi_tin_hieu` Nhánh B2 của E1b, nơi `run.json` trên đĩa thậm chí chưa có `nhip_loi`).
- **Đề xuất sửa:**
  - M1.3 quy định tường minh ghi bằng `write_bytes(...encode("ascii"))` (hoặc `newline="\n"`), và M2 quy định tường minh mở nhị phân `"rb"` đọc đúng `<= 64` byte.
  - M1.2 quy định tường minh đặt **cả** lần `_ghi_nhip` đầu tiên (lẫn `ban_ghi["nhip_loi"] = 0`) **bên trong** `try:` bọc vòng chờ (`launcher.py:3778-3800`).

### 2. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) — **P2** (5 biểu hiện)

- **Vị trí:** `wp2178-r1.md:147-148`, `L171-172`, `L203-207`, `L254-255`.
- **Bằng chứng tự đo:**
  1. **`124_khi_chau_con_song` không thể đạt `(0, 0)` trên `chay_dot_bien()`.** `nghiem_thu:148` đòi *"đạt khi `(0, 0)`"*, `Kiểm chung:255` bảo chạy *"bảng `R2178_DOT_BIEN` cùng các đột biến ở bảng neo"*. Đọc trực tiếp `.claude/dev/launcher_test.py:19935-19942`: `124_khi_chau_con_song` có phần tử thứ tư `("posix", "KHONG DUNG DUOC tren ca hai nen, va da DO chu khong doan: t62 nay dung fixture MO COI ... Job Object van giet duoc chau...")`. Trong `chay_dot_bien()` (`L21737-21740`, `L21904`), nhãn `("posix", ...)` làm `khong_do += 1` và trả **`(0, 1)`** trên Linux (không bao giờ `(0, 0)`), và trên Windows `t62` cũng không giết được nó.
  2. **Danh sách ca tập trung ở `Kiểm chung:254-255` thiếu các ca bắt buộc và ca đích của bảng neo.** Đọc `wp2178-r1.md:254-255`: liệt kê `r2178_*`, `r2175_*`, `t27`, `t28`, `t62`, `t31`, `t32`, `t33`, `t50`, `t69`, `t117`, nhưng thiếu:
     - `t116` (dù `nghiem_thu:147` bắt giữ xanh `t116`);
     - `t63_chau_phot_lo_SIGTERM_ma_bao_da_giet_ca_cay_la_noi_doi` (`launcher_test.py:1392`), trong khi `t62` (`L1321-1334`) bỏ qua trên Linux với lý do *"fixture nay danh cho Windows; ban POSIX la t63"*;
     - `r1252_status_va_chu_ky_byte_la` (`L16912`, ca đích của `r1252_status_khong_an_toan`) và `t52_so_hong_KHONG_duoc_im_lang` (`L1100`, ca đích của `so_hong_im_lang`);
     - `r1757_cach_ly` (`L9706`, so trọn `run.json` trừ `_R1757_BIEN` — an toàn với `nhip_loi` vì cả `nen` và `bay` đều ghi `nhip_loi: 0`, nhưng nên chạy để xác nhận) và `r2118_*` (`_r2118_run` `L18592-18691`, so trọn `run.json` với `status --id` — kiểm hồi quy M2).
  3. **A4 (`L203-204`) bỏ sót `ket_thuc_utc` và không kiểm `nhip` ở nhánh M4.1.** M4.1 (`L131-134`) đòi ghi `ket_thuc_utc` và `ly_do_dung` chứa `nhip cuoi <X>` (tính như M2). A4 chỉ đòi `trang_thai == "mo_coi"`, `ly_do_dung` đúng chuỗi, `giet_tron_ven` là `false`, rc 125, `_giet_cay` không gọi — thiếu khẳng định `ket_thuc_utc` có mặt/hợp lệ, và không kiểm cả hai biến thể có tệp `nhip` hợp lệ lẫn thiếu tệp (`khong_co`) cho M4.1 (nếu M4.1 ghi cứng `khong_co` thay vì gọi M2 thì A4 vẫn có thể lọt).
  4. **A1 (`L171-172`) chưa kiểm `KeyboardInterrupt` ở lần `_ghi_nhip` đầu tiên và kiểu `int` của `nhip_loi`.** A1 chỉ tiêm `KeyboardInterrupt` ở lần ghi nhịp **thứ hai**, nên không phân biệt được lần ghi đầu nằm trong hay ngoài `try:` (xem F05 biểu hiện 2). Ngoài ra `nhip_loi == 0` vẫn đúng với `False` trong Python (nên kiểm `type(so["nhip_loi"]) is int`), và câu *"vá phép ghi nhịp ném `OSError` ở mọi lần"* (`L171`) chưa nói rõ cần phủ `OSError` ở `os.replace` / thư mục lượt bị xoá (M1.3 `L104-105`).
  5. **A4 nhánh 3 (`L206-207`) chỉ ghi `Chan(MA_THAM_SO)`, chưa đòi khớp thông điệp `"so khong co pid"`** như M4.3 (`L138`) và Chốt 1 (`L48`).
- **Đề xuất sửa:**
  - Tách `124_khi_chau_con_song` khỏi kỳ vọng `(0, 0)` (ghi rõ chỉ sửa neo và kiểm bằng `t117`; khi chạy riêng trên Linux `chay_dot_bien()` sẽ trả `(0, 1)` `KHONG_DO` sẵn từ nền).
  - Bổ sung `t116`, `t63`, `r1252_status_va_chu_ky_byte_la`, `t52_so_hong_KHONG_duoc_im_lang`, `r1757_cach_ly`, `r2118_*` vào `Kiểm chung:254-255`.
  - Bổ sung khẳng định `ket_thuc_utc`, hai ca `nhip` hợp lệ / thiếu cho M4.1, và kiểm `"so khong co pid"` cho nhánh 3 vào A4.
  - Bổ sung kiểm `KeyboardInterrupt` ở lần ghi nhịp thứ nhất (hoặc ghi chú rõ nằm trong `try:`), `type(so["nhip_loi"]) is int`, và `OSError` ở `os.replace` / thư mục bị xoá vào A1.

### 3. `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) — **P3** (6 biểu hiện)

- **Vị trí:** `wp2178-r1.md:41`, `L57`, `L108-110`, `L116-117`, `L131-134`, `L247`, `L286`.
- **Bằng chứng tự đo:**
  1. **M1.4 (`L108-110`) và `chua_do_duoc` (`L286`) về `nhip_loi` không khớp mã `launcher.py`.** Đặc tả viết: *"`ban_ghi["nhip_loi"] = 0` được đặt ngay trước lần `_ghi_nhip` đầu tiên. Trường này là `int`, luôn có mặt ở lần ghi sổ cuối, kể cả khi bằng 0. Nó đúng ở lần ghi sổ cuối; các lần ghi sổ trước đó và nhánh lưới ngoài của E1b chỉ mang giá trị của lần ghi gần nhất."* Tự đối chiếu `lenh_run` (`launcher.py:3477-3979`) và `wp2159-r1-frozen.md` M2.2 Nhánh B2:
     - Lần `_ghi_so` trước vòng chờ là **`launcher.py:3769`**, **trước** lúc gán `ban_ghi["nhip_loi"] = 0`.
     - Giữa `L3769` và lần `_ghi_so` cuối (`L3967`) **không có lần `_ghi_so` nào khác**. Do đó khi `KeyboardInterrupt` thoát ra lưới ngoài E1b (Nhánh B2), `_doc_so(thu_muc)` đọc bản `L3769` và `run.json` chốt bởi Nhánh B2 **không có khoá `nhip_loi`** (vắng mặt, không phải *"mang giá trị của lần ghi gần nhất"*).
     - Các lối thoát trước vòng chờ (`probe` lỗi `L3522`, `chup_truoc` ngắt `L3667`, `han_chup` `L3677`, `dfd_kq` `L3692`, `dau_profile` `L3711`, `_phong` lỗi `L3749`) cũng không có `nhip_loi` ở lần ghi sổ của chúng.
     - *(Sửa gọn: hoặc gán `ban_ghi["nhip_loi"] = 0` trước `_ghi_so` `L3769` để Nhánh B2 thực sự có `0`, hoặc viết đúng sự thật là Nhánh B2 và các lối thoát trước vòng chờ không có khoá `nhip_loi`.)*
  2. **`nguon_cap_viec:41`** viết *"E1b (#2159) và E2 (#2175) đều sửa `lenh_run`, `lenh_status`, `lenh_stop`."* Trong `wp2159-r1-frozen.md`, E1b chỉ sửa `lenh_run` (cùng `_voi_tin_hieu`, `_voi_trust_tam`, `tam.chot()`), không sửa `lenh_status` hay `lenh_stop`.
  3. **`ngoai_pham_vi:247`** viết *"Không đổi mã thoát hiện có của `run`, `status`, `stop`, và không thêm mã mới."* M4.1–M4.2 đổi mã thoát của đúng trường hợp con thiếu `pid` (`dang_chay` mất launcher và `mo_coi`) từ `MA_THAM_SO` (2) sang `MA_GIET_HUT` (125). Không phải mã mới, nhưng câu chữ nên nêu rõ ngoại lệ này để khớp M4 (`L140-141`).
  4. **`hinh_dang_ke_thua:57`** viết *"mỗi lớp sau vào packet này ở đếm 2"*, trong khi `F11` trong bảng được giải thích ở `L68` là khởi đầu ở đếm `0`. Nên sửa thành *"bốn lớp (F05, F07, F04, F02) vào ở đếm 2; F11 khởi đầu ở đếm 0"*.
  5. **M2 (`L116-117`)** chưa đòi `is_file()` trước `open()` (khác `_doc_so` tại `launcher.py:2504`; một FIFO tên `nhip` có thể làm treo `status`), và regex chấp nhận cả ngày lịch vô nghĩa như `"2026-99-99T99:99:99Z"` (đã tự đo bằng Python).
  6. **M4.1 (`L131-134`)** không quy định in dòng `KET LUAN  : ...` ra stdout (khác M4.2 và ba lối ra hiện có của `lenh_stop` tại `L4030`, `L4039`, `L4045`).

## Trả lời 6 câu hỏi bắt buộc

1. **M1 vòng chờ cắt lát & lớp F05:** không đổi hành vi nhánh quá hạn (`t27`/`t28`/`t62`/`t63`), mã thoát (`124`/`125`/`MA_DANH_TINH`), hay nhánh ngắt `p.wait` (`launcher.py:3797-3800`) khi toàn bộ vòng chờ nằm trong `try:`; không có luồng nền nên không có khe ghi nhịp sau khi vòng kết thúc; không ghi `run.json`; không gọi `mkdir`/`makedirs`; tệp tạm riêng `nhip.<pid>.<8 hex>.tmp` xoá trong `finally`. Tuy nhiên còn **2 biểu hiện `F05` (P2)**: lệch CRLF `write_text` vs đọc `"rb"` trên Windows, và mơ hồ vị trí lần `_ghi_nhip` đầu tiên so với `try:` (`L97-98`).
2. **M1.4 `nhip_loi`:** đúng cho mọi lối ra **đi qua `launcher.py:3967`** (`xong`, `qua_han`, `bi_ngat` qua `p.wait`/`chup_sau`/`_cho_cay_chet_truoc_bam`, `da_dung`/`mo_coi` giữ nhãn, `ghi_workspace`, `khong_do_duoc_workspace`, `trust_tam_chua_go`). **Không đúng** với mô tả *"nhánh lưới ngoài của E1b chỉ mang giá trị của lần ghi gần nhất"* và các lối thoát `Chan`/`bi_ngat` trước vòng chờ (`L3522`, `L3667`, `L3677`, `L3692`, `L3711`, `L3749`), vì `_ghi_so` trước vòng chờ là `L3769` — trước lúc gán `ban_ghi["nhip_loi"] = 0` — nên ở Nhánh B2 `run.json` không hề có khoá `nhip_loi` (xem **F07 #1**).
3. **M2 đọc nhịp & lớp F02:** không còn đường nào ép *"không đo được"* thành giá trị hợp lệ hay `True`/`False` (thiếu tệp, `OSError`, `UnicodeDecodeError`, rỗng, sai khuôn, quá 64 byte đều về `null`). Hai lưu ý nhỏ: trên Windows, nếu `_ghi_nhip` dùng `write_text` mặc định thì tệp **hợp lệ** lại bị đọc thành `null` (**F05 #1**); và `is_file()` / kiểm ngày lịch hợp lệ (**F07 #5**).
4. **M4 nhánh thiếu `pid` và lần `stop` thứ hai:** thiết kế đúng và nhất quán với `wp2175-r3.md` (M3.1 chuyển nhánh này sang E2b) và với `t32` (`t32` có `pid` khác `null`, vẫn đi vào `if khoa is None:` và trả rc 10). Còn thiếu khẳng định `ket_thuc_utc`, test cả hai nhánh `nhip` hợp lệ/`khong_co` trên M4.1, kiểm `"so khong co pid"` ở nhánh 3 (**F04 #3, #5**), và làm rõ stdout `KET LUAN` của M4.1 cùng câu chữ `ngoai_pham_vi:247` (**F07 #3, #6**).
5. **A1–A5, bảng neo (`F11`), số đột biến (18) và ước lượng (~397/450):**
   - **Đếm đột biến:** `A1 (8) + A2 (4) + A3 (1) + A4 (5) = 18` — **khớp chính xác**.
   - **Cộng ước lượng (`L220-234`):** `launcher.py`: `25 + 20 + 18 + 25 = 88`; `launcher_test.py`: `40 + 90 + 45 + 20 + 55 + 5 + 54 (=18×3) = 309`; tổng `88 + 309 = 397 / 450` (biên dư `53` dòng) — **khớp chính xác**.
   - **Quét AST độc lập bảng neo trên `c2bd2a89`:** quét mọi hằng chuỗi `len >= 6` trong `launcher_test.py` khớp đúng 1 lần trong `launcher.py` tại vòng chờ (`L3775-3800`), `lenh_status` (`L3982-4010`), `lenh_stop` (`L4013-4050`):
     - vòng chờ: chỉ `124_khi_chau_con_song` (`L3792`, `test:19936`) — có trong bảng;
     - `lenh_status`: `r1252_status_khong_an_toan` (`L3991`, `test:19098`) và `so_hong_im_lang` (`L4010`, `test:19975`) — đều có trong bảng;
     - `lenh_stop`: `stop_de_len_luot_da_xong` (`L4037-4038`, `test:20336`) và `bao_da_giet_du_chua_giet` (`L4046-4047`, `test:19931`) — đều có trong bảng của E2 mà `wp2178-r1.md:161` dẫn tới.
     - Ngoài `L3800` (khối `finally:` `L3801-3813` không sửa) có 5 hằng của nhóm `r26*` — không bị chạm nếu chỉ sửa `L3775-3800`.
     → **0 neo đột biến bị sót (`F11` = 0 finding).**
   - **Thiếu sót ở A1–A4 và `Kiểm chung`:** xem chi tiết **F04** (5 biểu hiện, đáng kể nhất là `124_khi_chau_con_song` trả `(0, 1)` chứ không phải `(0, 0)` và `Kiểm chung:254-255` sót `t116`, `t63`, `r1252_status_va_chu_ky_byte_la`, `t52_so_hong_KHONG_duoc_im_lang`, `r1757_cach_ly`, `r2118_*`).
6. **`hinh_dang_ke_thua`, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`, chốt trước lease:**
   - `hinh_dang_ke_thua`: đếm theo `ADR-0069` Q3 đúng (`F05`, `F07`, `F04`, `F02` vào ở đếm 2; `F11` vào ở đếm 0 — chỉ cần chỉnh câu mở đầu `L57`, **F07 #4**).
   - `review_class`: `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả **`sensitive`** — khớp.
   - `ADR-0060` M3 (đúng thứ tự): bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước miễn (`owner_waived`, không ghi `not_required`).
   - Dòng `mien_cong:` (`K6,K7`, `D2`): dùng đúng gạch dài `\u2014` (`—`), khớp `_MIEN_RE` (`packet_loop.py:3677`), mã hợp lệ trong `MIEN_MA_K` / `MIEN_MA_D`; có nhắc kiểm tay `landed: true`, 4 mốc `moc_10_2_2` và `nghiem_thu` của M8 theo `ADR-0073`.
   - `pham_vi_e`: `E4` không, `E5` có (công cụ gọi agent), chủ kho duyệt băm/cấp lease/duyệt merge — đúng `ADR-0067`.
   - `luat_dung`: đủ các ADR chính; cả 3 dòng khai đầu đặc tả đều hợp lệ (`ADR-0053@8ab10079...` và `ADR-0055@d2e3052d...` đều qua `cat-file` tại OID `rc=0`, `^1` `rc=128`, và thuộc `--first-parent HEAD`; `tran_dung_som: ADR-0069` đúng Q1).
   - `chua_do_duoc`: đầy đủ trừ câu về `nhip_loi` ở lưới ngoài E1b (**F07 #1**).
   - *Chốt trước khi cấp lease:* đủ 3 chốt cho E2 và quét AST trên B. (Chốt 2 nên quét thêm các đột biến ghép biến kiểu `_R387_*`, không chỉ `ast.Constant`.)

## Đã kiểm mà không thấy lỗi

- SHA-256 kiểm bằng Python `hashlib` trước khi đọc: `wp2178-r1.md` (`7dd1ff3e...15e57`), `wp2175-r3.md` (`34013ecc...4af695`), `wp2159-r1-frozen.md` (`4f78afa2...94c9e`), `wp2149-r1.md` (`06b1ba8b...15a9d2`), `VERDICT-wp2175-luot3.md` (`e670e6c8...a830`), `VERDICT-wp2149-luot1.md` (`06342693...cc67`).
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, tree `eed5ee8f645abe931d1089640d29331792b7bbf1`, `git status --short` rỗng.
- Classifier `ops/lease_publish.py._tinh_lop_tu_write_set` trả `sensitive`; hai OID `ADR-0053` (`8ab10079...`) và `ADR-0055` (`d2e3052d...`) hợp lệ trên `--first-parent HEAD`; `_MIEN_RE`, `MIEN_MA_K`, `MIEN_MA_D` trong `.claude/dev/packet_loop.py:3674-3677` khớp mẫu dòng miễn.
- Kiểm `lenh_run` (`launcher.py:3477-3979`), `_ghi_so` (`L2479-2499`), `_doc_so` (`L2502-2510`), `_giet_cay` (`L1553-1710`), `_TrustTam`/`_voi_trust_tam` (`L2115-2135`), `lenh_status` (`L3982-4010`), `lenh_stop` (`L4013-4050`), `TRANG_THAI_KET_THUC` (`L378-379`).
- Kiểm `r1757_cach_ly` (`L9706`, `_R1757_BIEN` `L9421`): so `nen` với `bay` trên cùng candidate nên `nhip_loi: 0` có mặt đều ở hai vế. Kiểm `_r2118_run` (`L18592-18678`): chụp `prior` ngay trước `_ghi_ly_do_con` nên không bị ảnh hưởng bởi `nhip_loi`.
- Kiểm `t27`, `t28`, `t31`, `t32`, `t33`, `t50`, `t62`, `t63`, `t69`, `t116`, `t117`, `r1079_chay_dot_bien_noi_neutral_va_cham_theo_loai`, `chay_dot_bien`, `r387_m1_stop_trong_luc_cho_khong_bi_de`, `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat`, `r1252_stop_giu_trang_thai_ket_thuc`, `r1252_status_va_chu_ky_byte_la`.
- Kiểm bằng Python: `re.fullmatch` trên 8 chuỗi biên của M2; `write_text` CRLF trên Windows; cộng dồn `18` đột biến và `88 + 309 = 397/450` dòng.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc kho, chưa có mã `T`: không chạy `launcher_test.py`, `chay_dot_bien()`, `t117`, `ruff`, `doctrine-scan`, hay phép đo `SIGKILL` trên Linux (A5).
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2178, Issue #2175, comment #8218254461, Issue #1967, và chưa fetch `origin/master` (chỉ kiểm `--first-parent HEAD`).
- Mã đã land của `E1b` (`wp2159`) và `E2` (`wp2175`) chưa có trên mốc `c2bd2a89`, nên đối chiếu dựa trên đặc tả đóng băng `wp2159-r1-frozen.md` và `wp2175-r3.md`; Chốt 1 và Chốt 2 vẫn phải chạy lại trên nền `B` trước khi cấp lease.

KET_LUAN: changes_requested

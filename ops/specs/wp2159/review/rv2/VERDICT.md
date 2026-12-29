# VERDICT — Review đặc tả wp2159 r2 (lượt 2, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2159-r2.md` (sha256: `f2029d3586c28afb47ae62c4d9a2cf4708e9cdc802e19163afe7f5b148bc00c0`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `dca610b493d14eb56a55e90ce6ac8d00e0b03112` (worktree sạch, chỉ đọc; `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng)
- **Hồ sơ so sánh:** `wp2159-r1.md` (`e29292c559d51db9a00118e92b577384cf6543949013109323a81b8b38ab6695`), `VERDICT-luot1.md` (`c1947481d87f41b7d7224a12ad3e6781e83925c51710ccc2e30ecf77e0db9154`), `wp2149-r3.md` (`a060a5634519a39a9208afac8566e01f5c56ebaeeee9e1c5d4ae5fc53b4e5f2c`), `VERDICT-wp2149-luot3.md` (`f6b88373681a6895c03aa1bc67718a08cf85962ecece57175c473584dc81f037`). Nhánh `ops/wp2149-r3-spec` (`6123e0f8c386846a5b17e597476eeb0e858784b2`) đối chiếu qua hai tệp bản sao nêu trên.
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1–M3, M9), `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` Q1–Q6, `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 2 (review đặc tả `wp2159` r2; chưa có mã `T`)

## Tóm tắt

`wp2159-r2` là bước sửa đúng hướng và quyết đoán so với r1:

- Phép chia theo `ADR-0053` trước review — giữ trọn trình xử lý, hai pha, ghi tín hiệu, lối thoát và điều kiện cài/trả (kèm A4) ở `wp2159`, tách phần lưới ngoài cùng 5 biểu hiện khoảng hở của F01 sang packet anh em **E1c** — **hợp lệ về kích thước lẫn ranh giới Stable Slice** (§12), không làm rộng khoảng hở nào so với nền.
- **F10** (`hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan`, P1 mới của lượt 1) đã **`ĐÃ VÁ THẬT`**: gom hợp đồng hàm xử lý về một chỗ (M2), bổ sung `da_ghi_cuoi()` và `tin_hieu_sau_chot` cho thông điệp `da hoan` trên stderr, thêm lối thoát ở `tin_hieu_lap == 2` và ghi rõ giới hạn treo `_chup_an_toan`/băm log vào `chua_do_duoc`.
- Phần **F01** còn lại trong phạm vi r2 (hàm xử lý chung, `hoan()` ở đầu cả bốn khối `except KeyboardInterrupt`, `hoan()` trước `so_moi` và trước `tam.chot()`, giữ `khoa_ky` ở mọi `_ghi_so`) đã khép về mặt thiết kế; 5 biểu hiện khoảng hở chuyển sang E1c không chặn r2 nhưng theo §8.3 vẫn phải giữ nhãn **`VÁ HỜ`** (không được ghi `ĐÃ VÁ THẬT`).
- Các thông tin meta tiếp tục khớp mã tại `dca610b4`: `review_class: sensitive`, hai OID `ADR-0053`/`ADR-0055` hợp lệ trên `--first-parent HEAD`, `tran_dung_som: ADR-0069`, phân loại Windows `required` theo đúng thứ tự `ADR-0060` M3, hai dòng `mien_cong:` (`K6,K7`, `D2`) khớp `_MIEN_RE`, `pham_vi_e` (`E5`, không `E4`), số đo lưu trữ (13 tệp `ops/**/*.json`, 3 tệp `ops/**/run.json`), và khuôn `R2159_DOT_BIEN` + `chay_dot_bien() == (0, 0)`.

Tuy nhiên, **`wp2159-r2` chưa đủ điều kiện approve** (`approve` đòi 0 P0, P1, P2 mở trong phạm vi r2). Còn **1 lớp P2 mở trong phạm vi r2 (`F04`, 4 biểu hiện)** và **1 lớp P3 mở (`F07`, 6 biểu hiện)**:

1. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`VÁ HỜ`, F04, 4 biểu hiện mới trong r2):**
   - `A2:164, 166` đòi 4 đột biến riêng *"bỏ `hoan()` ở đầu từng khối `except`, mỗi đột biến một ca đích"* nhưng lại chỉ mô tả một ca **không thể chạy được** (`r1252_ngat_khi_chup` + tiêm SIGTERM trong `_giet_cay` — `r1252_ngat_khi_chup` **không bao giờ** gọi `_giet_cay`), và bỏ ngỏ điểm tiêm của khối 1 (`chup_truoc`, `L3668`), khối 2 (`p.wait`, `L3798`), khối 3 (`chup_sau`, `L3839`), đặc biệt khối 4 (`_cho_cay_chet_truoc_bam`, `L3864–3870`, nơi giữa hai lời gọi `hoan()` không có hàm launcher nào ngoài `time.monotonic()`/`round()`).
   - `A2:166` thiếu đột biến **bỏ ghi `tin_hieu_loi_thoat`**.
   - `A2:163` lẫn số thứ tự tín hiệu (*"tín hiệu thứ ba trong lúc dọn"* thực chất là tín hiệu thứ 4 tổng cộng / lặp thứ 3) và ghi `rc 143` thay vì `Popen.returncode == -15` trên Python.
   - `A3:175` làm yếu ca `chu_ky` bằng mệnh đề *"Nếu chạy trên hạ tầng có khoá ký (`--attempt-state`)"*, trong khi `launcher_test.py:10033` dựng `--attempt-state` giả cục bộ.
2. **P3 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (`VÁ HỜ`, F07, 6 biểu hiện):**
   - `wp2159-r2.md:49, 243` **đọc sai `ADR-0069` Q4 mục 3**: ghi *"Lần xuất hiện kế tiếp [= lần 4] là dừng cứng"*, trong khi Q4 mục 2–3 quy định lần **4** cần mục sổ `xet_lai_cach_lam` mới và lần **5** mới là dừng cứng.
   - Ước lượng `~430/450` vẫn lạc quan (thực tế khoảng ~437–613 dòng khi đủ 4 ca đích `hoan()` của A2 + `chu_ky` + đột biến `tin_hieu_loi_thoat`).
   - Đường chia dự phòng (`wp2159-r2.md:206`) lại đề xuất tách **A4** khỏi **M1**, lặp lại đúng lỗi lượt 1.
   - Ba câu chữ lệch/mã chết nhỏ (`M3:125` *"Bốn trường mới"* cho 5 trường; `chua_do_duoc:247` *"tín hiệu thứ ba"*; `M3:131` nêu `L3743` làm nơi ghi thứ ba dù không thể đạt tới ở r2).

> **Lưu ý điều phối theo `ADR-0069` Q2–Q4 & Q6:** `r2` là revision **2/3** của `wp2159`. Ba lớp kế thừa `F01`, `F04`, `F07` khởi đầu ở **2** (Q3) và đã lên **3** ở lượt 1. Ở lượt 2 này, `F04` và `F07` lên **4** (và `F01` vẫn ở trạng thái `VÁ HỜ` do chuyển 5 biểu hiện sang E1c — để an toàn khi `verdict_lop` giữ `F01` là `mo`, cũng cần ghi sổ `xet_lai_cach_lam` cho `F01`). **Lần 4 CHƯA dừng cứng** (lần **5** mới dừng cứng theo Q4 mục 3), nhưng phiên điều phối **phải ghi mục sổ `xet_lai_cach_lam` MỚI neo `loai=dac_ta luot=2`** cho từng lớp xuất hiện trước khi sang r3. Tỷ lệ hội tụ `|F|/|U|` của `dac_ta-1` → `dac_ta-2` là **1/4 = 25,0%** (nếu chỉ tính 3 lớp không tách: 1/3 = 33,3%) — đây mới là **một** chuyển tiếp `< 50%` trong `wp2159`, nên chú ý chặt chuyển tiếp kế tiếp `dac_ta-2` → `dac_ta-3`.

## ĐỐI CHIẾU LƯỢT TRƯỚC (bắt buộc, trước kết luận)

### 1. Xét phép chia ADR-0053 sang packet anh em E1c (riêng cho F01)

1. **Phép chia có hợp lệ không?** — **CÓ**, cả về `ADR-0053` lẫn `PROTOCOL_DA_PHIEN.md` §12 (*Stable Slice*):
   - **Ước lượng & `ADR-0053`:** Lượt 1 đo r1 thực tế vào khoảng **452–613 dòng thêm** (vượt trần 450 của `sensitive`). Chia **trước review**, không dùng `nang_tran`, là đúng quy trình `ADR-0053` và `ADR-0069` Q3.
   - **Cấu trúc lát cắt:** r2 giữ trọn một đơn vị hữu ích độc lập (trình xử lý chung + hai pha + ghi tín hiệu + lối thoát + điều kiện cài/trả + ca A4 của r2), không làm yếu so với nền (`82cec99` / `dca610b`): trong 4 khối `except KeyboardInterrupt` sẵn có, `SIGTERM` và `SIGHUP` từ chỗ chết ngay (143/129, sổ `dang_chay`, con sống) nay dọn sạch như `SIGINT` (130, `bi_ngat`, con chết); ngoài 4 khối, cả hai vẫn để `dang_chay` như `SIGINT` ở nền (không tệ hơn nền về sổ/con).
   - **Nơi giữ lịch sử lớp:** `wp2159-r2.md:54–62` chuyển đúng 5 biểu hiện khoảng hở sang E1c với **cùng `class_slug` F01** và nói rõ *"chưa được vá"*, không đẩy ra ngoài lịch sử. *(Điểm thiếu nhỏ thuộc F07: `wp2159-r2.md:62` chưa nêu rõ E1c cũng phải khởi đầu `F01` ở đếm **2** theo `ADR-0069` Q3, và Issue E1c chưa mở cho tới sau khi r2 được approve.)*
2. **Phần F01 CÒN trong phạm vi r2 đã đóng thật chưa?** — **ĐÃ ĐÓNG về thiết kế** (0 biểu hiện P1 chặn r2):
   - Hàm xử lý chung cho cả `SIGINT`, `SIGTERM`, `SIGHUP` + `a._ngat.hoan()` ở đầu cả bốn khối `except KeyboardInterrupt` (`L3667`, `L3797`, `L3837`, `L3864`) đã khép nhánh `SIGINT` không được cài / `KeyboardInterrupt` ngoại sinh bị `SIGTERM`/`SIGHUP` cắt ngang dọn dẹp.
   - `a._ngat.hoan()` trước `so_moi` (`L3870`) và trước `tam.chot()` (`L2133`) khép giai đoạn chốt và gỡ trust tạm.
   - `M3:131` đã ghi rõ *"Mọi lần ghi đều truyền `khoa_ky` như hiện có."*
   - *(Hai lưu ý thi công không chặn F01: (a) `cai()` phải đồng thời cập nhật `ban_ghi` trong bộ nhớ với `tin_hieu_bo_qua_san`/`tin_hieu_khong_cai` chứ không chỉ ghi xuống đĩa, vì `L3967`/`L3671` ghi đè từ `ban_ghi` cục bộ; (b) `L3743` là mã chết trong r2 do chưa có `hoan()` trước `_phong`.)*
3. **Chọn nhãn cho F01 theo `PROTOCOL_DA_PHIEN.md` §8.3:** — **`VÁ HỜ`** (tách rõ phần trong r2 và phần chuyển E1c):
   - Nguyên văn §8.3: *"chuyển biểu hiện ra ngoài scope không được tính là vá."* Vì vậy **không được** ghi `ĐÃ VÁ THẬT`.
   - Khác với `F02`/`F05`/`F06` của `wp2149-r3` (toàn bộ biểu hiện chuyển sang E2 nên mang nhãn `CHƯA VÁ`), `F01` ở `wp2159-r2` có **một phần đã vá thật về thiết kế trong r2** và **5 biểu hiện chuyển sang E1c chưa vá**. Do đó nhãn đúng nhất là **`VÁ HỜ`**.
   - **Phân tách rõ biểu hiện:**
     - *Tính trong phạm vi `wp2159` r2 (đã đóng về thiết kế, không chặn r2):* nhánh `SIGINT` không được cài / `KeyboardInterrupt` ngoại sinh cắt ngang dọn dẹp (`hoan()` ở đầu 4 khối `except`), và yêu cầu giữ `khoa_ky` ở mọi lần `_ghi_so`.
     - *Chuyển sang E1c (5 biểu hiện `CHƯA VÁ`, giữ slug `F01`, **không chặn r2**):* (1) khe `L3591`→`cai()`; (2) khe `fork` trong `_phong` (`L3716`); (3) lưới ngoài bắt `KeyboardInterrupt` thoát `lenh_run`; (4) dọn tài nguyên (`f_out`/`f_err`/`dfd_*`/`bo_loc`/`sandbox`) khi thoát qua lưới ngoài; (5) đua TOCTOU `_doc_so`→`_ghi_so` không khoá.

### 2. Bảng đối chiếu 4 lớp của lượt 1 (`VERDICT-luot1.md`)

| ID | `class_slug` | Mức lượt 1 | Nhãn lượt 2 | Bằng chứng tự đo trên `wp2159-r2.md` và mã `dca610b4` |
|---|---|---|---|---|
| F01 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | **VÁ HỜ** | Trong phạm vi r2 đã đóng về thiết kế (`M2:114–118` gọi `a._ngat.hoan()` ở đầu `L3667`, `L3797`, `L3837`, `L3864`; `M3:131` truyền `khoa_ky`). 5 biểu hiện khoảng hở chuyển sang E1c (`wp2159-r2.md:54–62`) với cùng slug F01, ghi rõ *"chưa được vá"*. Theo §8.3, chuyển ra ngoài scope không tính là vá → `VÁ HỜ` (0 P1 chặn trong r2). |
| F10 | `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` | P1 | **ĐÃ VÁ THẬT** | Cả 3 biểu hiện lượt 1 đã đóng: (1) M1 (`L81–102`) bỏ mô tả hàm xử lý và trỏ về M2 (`L106–112`), nên `tin_hieu_nhan` ở mọi pha không còn mâu thuẫn; (2) thêm `a._ngat.da_ghi_cuoi()` sau `L3967` và `L3671` (`M2:120`), thêm `tin_hieu_sau_chot` (`L77`, `L111`) dùng cho stderr `launcher: tin hieu <TÊN,...> toi sau khi chot so, da hoan` (`M3:135`); (3) thêm lối thoát tại `tin_hieu_lap == 2` (`M2:112`) và khai giới hạn treo `_chup_an_toan`/băm log vào `chua_do_duoc` (`L247`). Lỗi đếm *"tín hiệu thứ ba"* / `rc 143` là lỗi câu chữ/test (xem F04/F07), không tạo mâu thuẫn trong hợp đồng M2/M3. |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | **VÁ HỜ** | 3 biểu hiện trong phạm vi r2 đã đóng (`A3:174` ca thoát sớm `MA_PROMPT` cho `hoan()` trước `tam.chot()`; `A3:172` ca tiêm `_doc_so` cho `hoan()` trước `so_moi`; `nghiem_thu:147–151` bọc mọi ca gửi tín hiệu trong tiến trình con); 2 biểu hiện lưới ngoài (`bỏ dọn hậu duệ`, `do_model` cho A4(d)) chuyển E1c. Nhưng quét trọn lớp trên r2 phát sinh/lộ **4 biểu hiện P2 mở** (chi tiết Finding 2). |
| F07 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | **VÁ HỜ** | Đã sửa `ngoai_pham_vi:206` (khớp `M1:97` về khe `L3591→cai()`) và bỏ `A4:196` sang E1c. Nhưng còn **6 biểu hiện mở**: đọc sai `ADR-0069` Q4 mục 3 tại `L49`/`L243`; ước lượng `~430/450` vẫn lạc quan; đường chia dự phòng tách A4 khỏi M1; `M3:125` viết *"Bốn trường mới"* cho 5 trường; `chua_do_duoc:247` viết *"tín hiệu thứ ba"*; `M3:131` nêu `L3743` (mã chết ở r2). *(Kèm ghi chú `E1c` thiếu nhắc đếm 2 của Q3, `ban_ghi` khi `cai()`, `suppress(OSError)` khi in stderr.)* |

### 3. Tín hiệu hội tụ (§12, `ADR-0069` Q4 mục 4)

- `U` (cuối lượt 1 `wp2159`) = **4** (`F01`, `F10`, `F04`, `F07`).
- `F` (`ĐÃ VÁ THẬT` ở lượt 2) = **1** (`F10`).
- `|F|/|U|` = **1/4 = 25,0%** (nếu tách 3 lớp không chuyển E1c: **1/3 = 33,3%**).
- Đây là chuyển tiếp **đầu tiên** của `packet_id` `wp2159` (`dac_ta-1` → `dac_ta-2`), chưa chạm điều kiện dừng cứng *hai chuyển tiếp liên tiếp `< 50%`*. Không phát sinh `class_slug` mới.

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 (kế thừa, chuyển E1c) | 0 trong r2 (5 chuyển E1c) | `L54–62`, `M2:114–118`, `M3:131`, `ngoai_pham_vi:203–206`, `launcher.py:2133, 3591, 3667, 3716, 3797, 3837, 3864` | mở (`VÁ HỜ`, F01 — 5 biểu hiện chuyển E1c, **không chặn r2**) |
| `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` | P1 | 0 | `M1:81–102`, `M2:104–121`, `M3:123–139`, `chua_do_duoc:247` | đóng (`ĐÃ VÁ THẬT`, F10) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 4 | `A2:163–166`, `A3:175` (cùng 2 ghi chú nhỏ ở `A4:180, 184`), `launcher.py:3668, 3798, 3839, 3864–3870`, `launcher_test.py:10033, 16783–16818` | mở (`VÁ HỜ`, F04 — **chặn approve**) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 6 | `L49`, `L62`, `M3:125, 131`, `L194–206`, `luat_dung:243`, `chua_do_duoc:247` | mở (`VÁ HỜ`, F07) |

Tổng **chặn trong phạm vi `r2`**: **1 lớp P2** (`F04`, 4 biểu hiện); **0 P0**, **0 P1 chặn trong r2**. (`F01` giữ `VÁ HỜ` do 5 biểu hiện chuyển E1c; `F10` đã đóng `ĐÃ VÁ THẬT`; `F07` là P3 mở.)

## Chi tiết từng finding

### 1. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — **P1** (`VÁ HỜ`, F01 — 0 biểu hiện chặn r2, 5 biểu hiện chuyển E1c)

- **Phần còn trong r2 (đã đóng về thiết kế):**
  - `M2:114–118` đặt `a._ngat.hoan()` ở dòng đầu cả 4 khối `except KeyboardInterrupt` (`launcher.py:3667, 3797, 3837, 3864`), trước `so_moi` (`L3870`) và ở dòng đầu `finally` của `_voi_trust_tam` trước `tam.chot()` (`L2133`). Nhờ vậy `KeyboardInterrupt` ngoại sinh hoặc khi `SIGINT` không được cài không còn để `SIGTERM`/`SIGHUP` cắt ngang dọn dẹp (cũng như `chup_truoc` + `tam.chot()` đều chạy trong pha hoãn).
  - `M3:131` nêu rõ mọi lần `_ghi_so` đều truyền `khoa_ky` như hiện có.
- **Phần chuyển sang E1c (giữ nguyên slug F01, `CHƯA VÁ`, không chặn r2):**
  1. khe giữa `L3591` (`_ghi_so` `dang_chay`) và `signal.signal` trong `cai()`;
  2. khe `fork` trong `_phong` (`L3716`);
  3. lưới ngoài bắt `KeyboardInterrupt` thoát khỏi `lenh_run`;
  4. dọn tài nguyên (`f_out`/`f_err`/`dfd_*`/`bo_loc`/`sandbox`) khi thoát qua lưới ngoài;
  5. đua TOCTOU `_doc_so`→`_ghi_so` không khoá.
- **Lưu ý không chặn khi thi công:** `cai()` (`M1:97`) cần cập nhật cả `ban_ghi` trong bộ nhớ (ngoài lần `_ghi_so` bổ sung có `khoa_ky`) để các lần ghi sau (`L3671`, `L3967`) không ghi đè mất `tin_hieu_bo_qua_san` hoặc `tin_hieu_khong_cai`.

### 2. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (`VÁ HỜ`, F04, 4 biểu hiện — **chặn approve**)

- **Vị trí:** `wp2159-r2.md:163–166` (A2), `wp2159-r2.md:175` (A3), đối chiếu `.claude/dev/launcher.py:3665–3671, 3797–3800, 3834–3841, 3864–3870` và `.claude/dev/launcher_test.py:10033, 16783–16818`.
- **Biểu hiện:**
  1. **A2 đòi 4 đột biến riêng *"bỏ `hoan()` ở đầu từng khối `except`, mỗi đột biến một ca đích"* nhưng chỉ định sai ca và thiếu ca đích cho 3/4 khối:**
     - `A2:164` viết: *"`KeyboardInterrupt` ném thẳng, không qua tín hiệu, theo giàn `r1252_ngat_khi_chup`, rồi tiêm thêm SIGTERM trong `_giet_cay`."*
     - Đo trên `.claude/dev/launcher_test.py:16783–16818` và `.claude/dev/launcher.py`: trong `r1252_ngat_khi_chup`, `lan_ngat` 1 (`_chup_an_toan` trước → `L3667`), `lan_ngat` 2 (`_chup_an_toan` sau → `L3837`) và `lan_ngat` 3 (`_ghi_tep_0600` → `L3837`) **không bao giờ gọi `_giet_cay`**. Chỉ khối **`L3797` (`p.wait`)** mới gọi `_giet_cay`.
     - Để giết từng đột biến riêng cho 4 khối, đặc tả phải chỉ rõ ca đích và điểm tiêm sau khi vào `except`:
       - **Khối 1 (`L3667`, chụp trước):** ném `KeyboardInterrupt` ở `_chup_an_toan` lần 1, tiêm `SIGTERM` trong `_ket_qua_snapshot` (`L3668`) (hoặc `_ghi_so` trước `da_ghi_cuoi()`).
       - **Khối 2 (`L3797`, `p.wait`):** ném `KeyboardInterrupt` ở `p.wait` (không phải `r1252_ngat_khi_chup`), tiêm `SIGTERM` trong `_giet_cay` (`L3798`).
       - **Khối 3 (`L3837`, chụp sau):** ném `KeyboardInterrupt` ở `_chup_an_toan` lần 2 (hoặc `_ghi_tep_0600`), tiêm `SIGTERM` trong `_ket_qua_snapshot` (`L3839`).
       - **Khối 4 (`L3864`, `_cho_cay_chet_truoc_bam`):** giữa `L3864` (`hoan()` đầu `except`) và `L3870` (`hoan()` mốc 2 trước `so_moi`) chỉ có `log_cay_chet, ngat_khi_cho = False, True` và `ban_ghi.update(..., round(time.monotonic() - moc_cho, 3))` — **không có hàm launcher nào để vá**. Nếu không chỉ định tiêm ở `time.monotonic` đúng lần gọi `L3866` (hoặc bỏ bớt `hoan()` thừa / đổi cách đặt mốc), đột biến bỏ `hoan()` ở đầu khối 4 là **tương đương, không thể giết**.
     - Khi chạy dưới đột biến bỏ `hoan()`, `SIGTERM` sẽ ném `KeyboardInterrupt` thoát khỏi `lenh_run` (vì chưa có E1c), nên cả 4 ca này bắt buộc chạy trong **tiến trình con** theo mục *Giàn tiêm*.
  2. **A2 thiếu đột biến *bỏ ghi `tin_hieu_loi_thoat`*:** 4 trường mới khác đều có đột biến bỏ ghi riêng (`tin_hieu_nhan` ở A1 và A3, `tin_hieu_lap` ở A2, `tin_hieu_bo_qua_san` và `tin_hieu_khong_cai` ở A4), riêng `tin_hieu_loi_thoat` không có. Hai đột biến *"bỏ lối thoát"* và *"lối thoát ở ngưỡng 1"* (`A2:166`) chết nhờ `signal.getsignal` / bị giết, **không** bắt được lỗi quên ghi `tin_hieu_loi_thoat` vào `ban_ghi`.
  3. **A2:163 lẫn số thứ tự tín hiệu và mã thoát `Popen` vs shell:** nguyên văn *"Ca thứ hai gửi tín hiệu thứ ba trong lúc dọn: tiến trình con chết với rc 143 theo hành vi mặc định."* Theo `M2:112`, tín hiệu thứ 1 (`p.wait`) gán `tin_hieu_nhan`, tín hiệu thứ 2 đặt `tin_hieu_lap = 1`, tín hiệu thứ 3 đặt `tin_hieu_lap = 2` (chỉ mới **bật** lối thoát, chưa giết); **tín hiệu thứ 4 tổng cộng** (tức tín hiệu lặp/thêm thứ 3 trong lúc dọn) mới giết tiến trình. Ngoài ra, trong Python `subprocess.Popen`, tiến trình con chết do `SIGTERM` có `returncode == -15` (`-signal.SIGTERM`), **không** phải `143` (chỉ shell mới đổi thành `128 + 15 = 143`).
  4. **A3:175 làm yếu phép kiểm `chu_ky`:** nguyên văn *"Nếu chạy trên hạ tầng có khoá ký (`--attempt-state`), sổ chốt phải có `chu_ky` hợp lệ theo `ky_ban_ghi_luot`."* Thực tế `.claude/dev/launcher_test.py:10033` dựng `--attempt-state` giả cục bộ (`hmac_key = "2"*64`) mà không cần hạ tầng ngoài nào; nên bỏ chữ *"Nếu chạy trên hạ tầng có khoá ký"* để ca bắt buộc kiểm `chu_ky` ở cục bộ.
- **Lưu ý nhỏ cùng lớp (không tăng mức):** `A4:180` nên khẳng định tường minh `"SIGTERM" in tin_hieu_bo_qua_san` khi `getsignal` trả `None`; `A4:184` có thể thêm đột biến bỏ `getattr` cho `SIGHUP`; `A3:174` nên nêu rõ truyền `--prompt-file` và làm tệp prompt đổi giữa `chay_cac_chot` và `L3603` (ví dụ trong `tam.cap` hoặc `chay_cac_probe`).
- **Hướng vá gọn:** viết rõ 4 ca đích và điểm tiêm cho 4 khối `except` (đặc biệt khối 4 qua `time.monotonic` hoặc cân nhắc bỏ bản `hoan()` trùng ngay sát `L3870`); thêm đột biến `bỏ ghi tin_hieu_loi_thoat`; sửa câu `A2:163` thành *tín hiệu thứ 4 tổng cộng / lặp thứ 3, `returncode == -signal.SIGTERM` (hoặc shell 143)*; bỏ điều kiện *"Nếu chạy trên hạ tầng..."* ở `A3:175`.

### 3. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (`VÁ HỜ`, F07, 6 biểu hiện)

- **Vị trí:** `wp2159-r2.md:49, 62, 125, 131, 194–206, 243, 247`.
- **Biểu hiện:**
  1. **`wp2159-r2.md:49` và `luat_dung:243` đọc sai `ADR-0069` Q4 mục 3:** cả hai đều ghi *"`F01, F04, F07` khởi đầu ở đếm 2 và đã lên 3 ở lượt 1... **Lần xuất hiện kế tiếp là dừng cứng (Q4 mục 3)**"*. Đối chiếu `docs/adr/0069-dung-som-vong-va.md:72–74`: lần **4** cần mục sổ `xet_lai_cach_lam` mới; **lần thứ 5** mới là dừng cứng. *(Chính `VERDICT-luot1.md:24` đã ghi đúng: "Lần xuất hiện thứ 3 trong `wp2159` (= lần 5) là dừng cứng".)*
  2. **Ước lượng `~430/450` (`wp2159-r2.md:194–206`) vẫn lạc quan:** đếm tường minh có **30** đột biến (6 A1 + 9 A2 + 5 A3 + 10 A4; cộng 1 thiếu của `tin_hieu_loi_thoat` = **31**, khớp *"khoảng 32"*). `launcher.py` ~92–123 dòng (ước lượng 98 hợp lý); nhưng `launcher_test.py` phần A1–A4 khi thêm đủ 4 ca đích `hoan()` của A2, ca `MA_PROMPT`, `so_moi`, `chu_ky` và 8 ca A4 thực tế vào khoảng **~270–385 dòng** (so với ước lượng `190`), cộng giàn tiêm (~50–75) và 31–32 đột biến (~75–105) → tổng khoảng **~437–613 dòng** (nguy cơ chạm/vượt trần 450 `ADR-0053` khá cao).
  3. **Đường chia dự phòng (`wp2159-r2.md:206`) vẫn tách A4 khỏi M1:** *"tách A4 cùng các đột biến của nó sang E1c"* sẽ để lại các chốt cài/trả của M1 trong `wp2159` mà **không** có ca A4 canh — lặp lại đúng lỗi lượt 1 đã cảnh báo (`VERDICT-luot1.md:107`). Nên tách theo cặp (yêu cầu + ca canh cùng đi, ví dụ tách phần lối thoát hoặc nhánh ít dùng sang E1c, hoặc gom gọn bằng giàn tham số hoá).
  4. **`M3:125` viết *"Bốn trường mới"* cho 5 trường:** danh sách ngay bên dưới có **năm** trường (`tin_hieu_nhan`, `tin_hieu_lap`, `tin_hieu_loi_thoat`, `tin_hieu_bo_qua_san`, `tin_hieu_khong_cai`; `ngoai_pham_vi:208` liệt kê đúng cả 5).
  5. **`chua_do_duoc:247` viết *"tín hiệu thứ ba"* thoát treo:** thực tế tín hiệu thứ 3 mới bật lối thoát (`tin_hieu_lap == 2`); phải tới tín hiệu thứ **4** launcher mới dừng.
  6. **`M3:131` nêu nhánh `hong` khi `_phong` lỗi (`launcher.py:3743`) là *"nơi thứ ba"* ghi `tin_hieu_*` *"nếu có tín hiệu"*:** trong r2 chưa có `hoan()` trước `_phong` (`except (OSError, ValueError, RuntimeError)` không bắt `KeyboardInterrupt`), nên không tín hiệu nào tới được `L3743` mà không ném `KeyboardInterrupt` thoát `lenh_run` (đoạn ghi này là mã chết trong r2 cho tới khi E1c land).
- **Ghi chú nhỏ kèm:** `wp2159-r2.md:62` nên ghi rõ E1c khởi đầu F01 ở đếm **2** theo `ADR-0069` Q3; `M1:99` và `M3:135` nên bọc `print(..., file=sys.stderr)` bằng `contextlib.suppress(OSError)` (đồng nhất với cách `main()` chống `BrokenPipeError`).

## Trả lời 5 câu hỏi bắt buộc cho r2

1. **Hàm xử lý chung + `hoan()` ở đầu 4 khối `except` + mốc `hoan()` trước `so_moi` và trước `tam.chot()` + `da_ghi_cuoi()` + lối thoát ở `tin_hieu_lap == 2`: trong phạm vi r2 còn đường nào tín hiệu thứ hai cắt ngang việc dọn, ghi sai `tin_hieu_nhan`, hay mâu thuẫn giữa M2 và M3 không?**
   - **Không** còn mâu thuẫn giữa M1, M2 và M3: định nghĩa hàm xử lý nằm duy nhất ở M2, luôn gán `tin_hieu_nhan` trước nếu còn `None` ở mọi pha, tăng `tin_hieu_lap` ở các lần sau, và dùng `tin_hieu_sau_chot` riêng cho thông điệp `da hoan` sau `da_ghi_cuoi()`.
   - Tín hiệu thứ hai (`tin_hieu_lap == 1`) **không** cắt ngang việc dọn ở cả 4 khối `except`, cũng không cắt `so_moi`→`L3967` hay `tam.chot()` (kể cả khi `chup_truoc` bật `--tam-trust-claude`). Tín hiệu thứ ba (`tin_hieu_lap == 2`) cố ý bật lối thoát để tín hiệu thứ tư dừng launcher theo thiết kế.
   - Lỗ hở còn lại duy nhất trong phạm vi r2 là **kiểm thử** (A2 không chỉ định được ca cho 3/4 khối `except` và thiếu đột biến `tin_hieu_loi_thoat` — xem Finding 2) cùng ghi chú thi công về giữ `tin_hieu_bo_qua_san`/`tin_hieu_khong_cai` trong `ban_ghi` (`M1:97`).
2. **Lối thoát có an toàn không (trả trình xử lý mặc định từ trong hàm xử lý; `finally` của decorator bỏ qua tín hiệu đã trả)? Có ca nào lối thoát làm hỏng sổ đã chốt hay che kết quả thật?**
   - **An toàn trong CPython:** trên POSIX, hàm xử lý tín hiệu Python chạy trên luồng chính ở ranh giới bytecode (không chạy trong C async-signal handler), nên gọi `signal.signal(sig, SIG_DFL/default_int_handler)` từ trong hàm xử lý là hợp lệ. Vì M1 chỉ cài những tín hiệu vốn đang mang giá trị mặc định, trả mặc định trùng khít với trả giá trị cũ; đánh dấu đã trả để `finally` bỏ qua là sạch (nên bọc mỗi lệnh trả trong `try` riêng như ở `finally`).
   - **Không làm rách sổ đã chốt:** `_ghi_so` (`launcher.py:2492–2496`) ghi tệp tạm tên duy nhất rồi `os.replace` nguyên tử, nên kể cả tín hiệu thứ 4 giết tiến trình đúng lúc ghi, `run.json` luôn là JSON hợp lệ cũ hoặc mới. Riêng khi nhánh `chup_truoc` bật `--tam-trust-claude`, `tam.chot()` chạy sau `da_ghi_cuoi()` và ghi gộp `{**so, **self.so}` (vẫn giữ nguyên `bi_ngat` và `tin_hieu_nhan`); nếu tín hiệu thứ 4 giết trong `tam.chot()`, `don-trust-tam` dọn được trust tạm.
   - **Điểm cần nói rõ:** nếu tín hiệu thứ 4 dừng launcher *trước* `L3967` khi `_chup_an_toan`/băm log treo, sổ vẫn còn `dang_chay` (đã khai ở `chua_do_duoc:247`, nhưng nên sửa *"tín hiệu thứ ba"* thành *"tín hiệu thứ tư"*).
3. **A1–A6: mỗi chốt M1–M3 có ca + đột biến riêng; giàn tiêm tiến trình con có tránh được việc tín hiệu giết `cham_mot_ca` không; các ca có làm được với giàn hiện có (kể cả `chu_ky`, `MA_PROMPT`)?**
   - **Giàn tiêm tiến trình con tránh được việc giết `cham_mot_ca`:** `cham_mot_ca` (`launcher_test.py:242–255`) chỉ bắt `TinHieuChotCa` và `Exception`, nhưng nhờ mọi ca gửi tín hiệu chạy trong tiến trình con rồi cha chuyển rc / tín hiệu chết / JSON thành `bang(...)` (`TinHieuChotCa`), cả `KeyboardInterrupt` lẫn `SIGTERM` mặc định đều bị chuyển sạch thành `giet`.
   - **Độ phủ ca + đột biến:** chưa đủ 100% — còn thiếu cách tiêm cho 3/4 khối `except` ở A2 (và ca `r1252_ngat_khi_chup` + `_giet_cay` không chạy được), thiếu đột biến `bỏ ghi tin_hieu_loi_thoat`, sai số thứ tự tín hiệu / `rc 143` ở `A2:163`, và `A3:175` để điều kiện yếu (Finding 2).
   - **Tính khả thi với giàn hiện có:**
     - `chu_ky`: **làm được cục bộ** — `launcher_test.py:10033` đã dựng `--attempt-state` với `hmac_key` giả.
     - `MA_PROMPT` thoát sớm (`A3:174`): **làm được** — truyền `--prompt-file` kèm `--tam-trust-claude` và sửa nội dung tệp prompt trong `tam.cap` hoặc `chay_cac_probe` (trước `L3603`). Phải chạy trong tiến trình con vì đột biến *"đặt decorator bên trong `_voi_trust_tam`"* sẽ giết tiến trình bằng `SIGTERM`.
     - `_doc_so` (`A3:172`): **làm được sạch** — trong `lenh_run`, `_doc_so` chỉ được gọi **đúng một lần** tại `L3870` (các dòng `L3988`, `L3999` thuộc `lenh_status`).
     - Khối 4 `hoan()` (`L3864`): chỉ tiêm được nếu vá `time.monotonic` (hoặc `round`) đúng lần gọi `L3866`.
4. **Ước lượng kích thước (~430/450) và đường chia dự phòng (A4 sang E1c) có hợp lý?**
   - **Ước lượng `~430` còn lạc quan:** thực tế khi tính đủ 4 ca đích `hoan()` ở A2, ca `chu_ky`, đột biến `tin_hieu_loi_thoat` và giàn tiêm tiến trình con có nguy cơ chạm **~437–613 dòng** (vượt trần 450 `ADR-0053`).
   - **Đường chia dự phòng (tách A4 sang E1c) không hợp lý:** nó tách ca canh khỏi quy tắc M1 mà ca canh bảo vệ. Nên chia theo cặp *(yêu cầu + ca + đột biến)* nếu vượt 450.
5. **Phạm vi, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`, mô tả mã thoát: còn thiếu/sai?**
   - `write_set` (2 tệp exact), `review_class: sensitive`: **đúng** (`_tinh_lop_tu_write_set` trả `'sensitive'`).
   - `ADR-0060` M3 theo đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước bước 3 miễn tài liệu. **Đúng.**
   - Hai dòng `mien_cong:` (`K6,K7`, `D2`): khớp `_MIEN_RE` (`packet_loop.py:3547`). **Đúng.**
   - `pham_vi_e`: `Không E4. Có E5`. **Đúng.**
   - `luat_dung`: **sai** về `ADR-0069` Q4 mục 3 (ghi lần kế tiếp là dừng cứng, thực tế lần 4 cần `xet_lai_cach_lam` và lần 5 mới dừng cứng — Finding 3 mục (1)).
   - `chua_do_duoc`: đầy đủ về rủi ro treo/TOCTOU/E2, chỉ lệch chữ *"tín hiệu thứ ba"* (thực tế tín hiệu thứ **4** dừng launcher).
   - Mô tả mã thoát (`wp2159-r2.md:210`): **chính xác**.

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2159-r2.md` khớp `f2029d3586c28afb47ae62c4d9a2cf4708e9cdc802e19163afe7f5b148bc00c0`; `HEAD` khớp `dca610b493d14eb56a55e90ce6ac8d00e0b03112`; worktree sạch.
- `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng (`rc=0`).
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả `'sensitive'`.
- `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` (`docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`) và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` (`docs/adr/0055-tran-loi-goi-codex-len-muoi.md`) đều thoả `cat-file -e` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu Q1.
- Số đo lưu trữ trên `dca610b`: đúng **13** tệp `ops/**/*.json` và **3** tệp `ops/**/run.json` khớp `"trang_thai": "dang_chay"`.
- `.claude/dev/launcher.py` có **0** lời gọi `signal.signal`; các khối `except KeyboardInterrupt` đúng tại `L2109` (`_TrustTam.go`), `L3667`, `L3797`, `L3837`, `L3864`; `_doc_so` trong `lenh_run` gọi đúng 1 lần tại `L3870`; `_ghi_so` cuối tại `L3967`; `MA_PROMPT` tại `L3605`.
- Cả hai dòng `mien_cong:` (`K6,K7` và `D2`) khớp `_MIEN_RE` (`packet_loop.py:3547`, dùng đúng dấu `\u2014`).
- `_voi_trust_tam` chỉ được gắn trên duy nhất `lenh_run` (`launcher.py:3476`); `r1906_go_moi_duong` (`_R1906San.trong`, `launcher_test.py:10107`) bắt sẵn `(OSError, KeyboardInterrupt)` nên không vỡ khi decorator ngoài không bắt ngoại lệ.
- `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat` (`h2`): khi `SIGTERM` tới trong `_cho_cay_chet_truoc_bam`, thứ tự `if` ở `launcher.py:3881–3896` giữ nguyên `ghi_workspace` và `MA_GHI_WORKSPACE`, đồng thời vẫn ghi `tin_hieu_nhan: "SIGTERM"` khớp `M3:127` và `A3:171`.
- `A1`: đột biến *"bỏ `SIGINT` khỏi tập cài"* vẫn bị giết nhờ khẳng định `tin_hieu_nhan == "SIGINT"`.
- `chay_dot_bien()` (`launcher_test.py:21705–21800`) hỗ trợ tuple 4 phần tử `("posix", "tin hieu POSIX")`, `patch.dict` theo khuôn `r1079` (`L12100–12126`), và trả `(hong, khong_do)` khớp `== (0, 0)`.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc, chưa có mã `T`: không thực nghiệm trực tiếp tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`, `SIG_IGN`, `os.kill`, hành vi `signal.signal` từ trong hàm xử lý trên Linux), không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py`.
- Không có mạng / GitHub API: chưa kiểm được Issue #2159, bình luận chỉ thị chủ kho, hay mục sổ `xet_lai_cach_lam` neo lượt 1 (`issuecomment-8192966068`); nhánh `ops/wp2149-r3-spec` (`6123e0f8c386846a5b17e597476eeb0e858784b2`) không có trong clone cục bộ (đối chiếu qua bản sao `wp2149-r3.md` và `VERDICT-wp2149-luot3.md` trong `e1b-rv2`).
- Chưa fetch `origin/master` để kiểm `--first-parent origin/master` cho OID của `ADR-0053`/`ADR-0055` (mới kiểm `--first-parent HEAD`).

KET_LUAN: changes_requested

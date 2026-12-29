# VERDICT — Review đặc tả wp2159 r1 (lượt 1, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2159-r1.md` (sha256: `e29292c559d51db9a00118e92b577384cf6543949013109323a81b8b38ab6695`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `dca610b493d14eb56a55e90ce6ac8d00e0b03112` (chỉ đọc; `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng)
- **Hồ sơ kế thừa đối chiếu:** `wp2149-r3.md` và `VERDICT-wp2149-luot3.md` (nhánh `ops/wp2149-r3-spec` @ `6123e0f8c386846a5b17e597476eeb0e858784b2` không có trong clone cục bộ)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060` (M1–M3, M9), `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` Q1–Q6, `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 1 (review đặc tả `wp2159` r1; chưa có mã `T`)

## Tóm tắt

Thiết kế lõi của `wp2159-r1` — **một trình xử lý chung cho `SIGINT`/`SIGTERM`/`SIGHUP` + pha hoãn kéo dài qua `tam.chot()` + lưới ngoài `_voi_tin_hieu` đặt ngoài `_voi_trust_tam` chỉ chốt sổ khi còn `dang_chay`** — là bước tiến đúng hướng so với `wp2149-r3`: nó đã kéo được cả `finally` của `p.wait`, `tam.chot()` và bốn khoảng hở của `lenh_run` vào phạm vi bảo vệ, đồng thời đã đóng gọn **4/4 biểu hiện cũ của F04** từ lượt 3 của `wp2149`.

Các thông tin meta đã khớp mã nguồn thực tế tại `dca610b4`: `review_class: sensitive`, hai OID `ADR-0053`/`ADR-0055`, `tran_dung_som: ADR-0069`, phân loại Windows `required` theo đúng thứ tự `ADR-0060` M3, hai dòng `mien_cong:` (`K6,K7`, `D2`), `pham_vi_e` (`E5`, không `E4`), số đo lưu trữ (13 tệp `ops/**/*.json`, 3 tệp `ops/**/run.json`), và khuôn đột biến `R2159_DOT_BIEN` + `chay_dot_bien() == (0, 0)`.

Tuy nhiên, **`wp2159-r1` chưa đủ điều kiện approve** (`approve` đòi 0 P0, P1, P2 mở). Còn **2 lớp P1**, **1 lớp P2** và **1 lớp P3** mở:

1. **P1 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` (F01 kế thừa, 5 biểu hiện):** còn khe `L3591`→`signal.signal` và khe `fork` trong `_phong`→`con(p, job)` (có thể để lại `dang_chay` hoặc con mồ côi); chưa gọi `chot()` ở 4 khối `except KeyboardInterrupt` sẵn có khi `SIGINT` không được cài / `KeyboardInterrupt` sinh ngoài handler; đua TOCTOU `_doc_so`→`_ghi_so` không khoá ở M3 bước 5 và `tam.chot()`; chưa nêu rõ truyền `khoa_ky` ở M3 bước 5; và thoát qua lưới ngoài chưa dọn `f_out`/`f_err`/`dfd_*`/`bo_loc`/`sandbox`.
2. **P1 — `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` (lớp mới, 3 biểu hiện):** M1 (`L93–94`) nói pha hoãn *chỉ tăng `tin_hieu_lap`* nhưng M2 (`L103`) lại đòi tín hiệu đầu ở pha hoãn ghi cả `tin_hieu_nhan`; M3 (`L111–114`) thiếu cờ/lời gọi báo *"lần `_ghi_so` chốt cuối đã xong"* và không khai lưu riêng tên tín hiệu bị hoãn cho thông điệp `da hoan` trên stderr; đồng thời thay `default_int_handler` + nuốt `SIGINT` lặp mở đường treo không Ctrl-C thoát được ở `_chup_an_toan` (`chup_sau`) và vòng băm log (không có timeout), chưa được khai ở `chua_do_duoc`.
3. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (F04 kế thừa, 6 biểu hiện mới):** 4 biểu hiện cũ của `wp2149-r3` đã đóng, nhưng quét cả lớp trên A1–A6 còn sót: đột biến `không vào pha hoãn trước tam.chot()` không bị giết ở lượt `xong` thường; đột biến `không vào pha hoãn ở chot()` thiếu ca đích tiêm giữa `L3871` và `L3967`; `cham_mot_ca` không bắt `KeyboardInterrupt` và chết theo `SIGTERM`/`SIGHUP` nếu A4/A5 chạy trực tiếp trong tiến trình test; đột biến `bỏ dọn hậu duệ khi p đã thoát` thiếu khẳng định hậu duệ; A4(d) vá `bo_loc`/`sandbox` vốn chỉ tồn tại khi `do_model` là `True`; thiếu kiểm `chu_ky` (`khoa_ky`) và vị trí gọi `ma_con(ma)` ngay sau `p.wait()`.
4. **P3 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (F07 kế thừa, 4 biểu hiện):** ước lượng `400` dòng còn lạc quan (thực tế có nguy cơ **vượt trần 450** của `ADR-0053`: ~452–613 dòng); đường chia dự phòng cắt A5 khỏi M1; hai chỗ câu chữ lệch nhỏ (`ngoai_pham_vi:253`, `A4:196`); và `luat_dung:296` chưa ghi hệ quả `ADR-0069` Q3 (ba lớp kế thừa khởi đầu ở **lần 2**).

> **Lưu ý điều phối theo `ADR-0069` Q3 & Q4:** cả ba lớp `F01`, `F04`, `F07` đều đã xuất hiện **3 lần** (≥ 2) ở `wp2149`, nên theo `ADR-0069` Q3 chúng khởi đầu `wp2159` với **số lần xuất hiện = 2**. Vì cả ba lớp đều còn mở ở lượt `dac_ta-1` này (tính là **lần 3**), phiên điều phối phải ghi mục sổ `xet_lai_cach_lam` mới neo `loai=dac_ta luot=1` cho từng lớp (Q4 mục 2, Q6). Lần xuất hiện thứ 3 trong `wp2159` (= lần 5) là dừng cứng theo Q4 mục 3.

## Đối chiếu lớp kế thừa (từ `VERDICT-wp2149-luot3.md`)

Lưu ý theo `PROTOCOL_DA_PHIEN.md` §8.3: *không được coi một biểu hiện là đóng chỉ vì nó bị chuyển ra ngoài phạm vi.*

### F01 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` (P1) — trạng thái: **mở**

| Biểu hiện mở cuối lượt 3 `wp2149` | `wp2159-r1` đã đóng chưa? | Ở đâu / bằng chứng tự đo | Ca & đột biến canh |
|---|---|---|---|
| (a) Ngắt rơi ngoài 4 khối `except KeyboardInterrupt` (từ lần ghi sổ `dang_chay` đầu tiên tới `p.wait`; `finally` của `p.wait`; chốt sổ cuối; `tam.chot()`) | **Đóng phần lớn, CHƯA đóng hết** | M3 đặt `_voi_tin_hieu` ngoài `_voi_trust_tam`, gọi `chot()` trước `L3871` và trước `tam.chot()` (`L2132`). Còn sót: khe giữa `L3591` và `signal.signal` trong `cai()`; khe giữa `fork` trong `_phong` (`L3716`) và `con(p, job)`; đua TOCTOU `_doc_so`→`_ghi_so` không khoá; thiếu nêu `khoa_ky` ở M3 bước 5; không đóng fd/luồng khi thoát qua lưới ngoài. | A4(a)–(f) + 8 đột biến (`L173–206`), nhưng còn lỗ hở test (xem F04 bên dưới). |
| (b) `SIGINT` tới trước, rồi `SIGTERM`/`SIGHUP` tới sau cắt ngang dọn dẹp hoặc ghi sai `tin_hieu_nhan` | **Đóng cho `SIGINT` mặc định, CHƯA đóng nhánh `SIGINT` không được cài / `KeyboardInterrupt` ngoại sinh** | M1 nay cài luôn `SIGINT` thay `default_int_handler`, nên `SIGINT` thật đi qua pha ném → ghi `tin_hieu_nhan="SIGINT"` → chuyển sang pha hoãn. Tuy nhiên 4 khối `except KeyboardInterrupt` sẵn có (`L3667`, `L3797`, `L3837`, `L3864`) không gọi `chot()`, nên nếu `SIGINT` không được cài (callable khác) hoặc test ném trực tiếp `KeyboardInterrupt` (`r1252`/`r387`), `SIGTERM`/`SIGHUP` tới sau vẫn ném `KeyboardInterrupt()` cắt ngang dọn dẹp hoặc ghi sai `tin_hieu_nhan`. | A2 có ca `SIGINT→SIGTERM` (ngoài tiến trình), nhưng chưa có ca cho nhánh `KeyboardInterrupt` ngoại sinh kèm `SIGTERM` tới sau. |
| (c) Danh sách khoảng hở và câu về mã thoát ở `ngoai_pham_vi` của `r3` chưa đúng | **Đã sửa đúng nội dung chính** (còn 1 câu lệch nhỏ ở `L253`) | `wp2159-r1.md` kéo mọi khoảng hở vào phạm vi, ghi rõ SIGTERM/SIGHUP và ngắt ngoài vùng chờ con đều trả `130`. Chỉ còn lệch nhẹ giữa `ngoai_pham_vi:253` (*"Trước lần ghi sổ `dang_chay` đầu tiên"*) và `M1:91` (*"trước lúc cài"* — vốn sau `L3591`). | Không cần ca riêng ngoài A4/A5; sửa câu chữ và xét khe `L3591→cai()`. |

### F04 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (P2) — trạng thái: **mở** (4 biểu hiện cũ **đã đóng**, quét cả lớp phát sinh 6 biểu hiện mới)

| Biểu hiện mở cuối lượt 3 `wp2149` | `wp2159-r1` đã đóng chưa? | Ở đâu |
|---|---|---|
| Thiếu ca chéo `SIGTERM→SIGHUP` | **ĐÃ đóng** | A2 (`wp2159-r1.md:155`): đủ 4 tổ hợp `SIGTERM→SIGTERM`, `SIGTERM→SIGHUP`, `SIGINT→SIGTERM`, `SIGTERM→SIGINT` + 3 đột biến. |
| Thiếu ca cho trình xử lý Python khác (canh `is signal.SIG_DFL`) | **ĐÃ đóng** | A5 (`wp2159-r1.md:210, 220`): ca *"SIGTERM đã mang một hàm Python khác"* + đột biến *"điều kiện cài đổi thành 'khác `SIG_IGN` và `None`'"*. |
| Thiếu khẳng định stderr và rc khi trả trình xử lý lỗi | **ĐÃ đóng** | A5 (`wp2159-r1.md:215, 225`): đòi đúng 1 dòng `khong tra duoc trinh xu ly`, rc không đổi + đột biến *"bỏ dòng stderr khi trả lỗi"*. |
| Chưa chốt nơi ghi `tin_hieu_nhan` ở nhánh chụp trước | **ĐÃ đóng** | M4 (`L137`) + A3 (`L171`): đòi `tin_hieu_nhan` đúng ở cả 3 nhánh + đột biến *"bỏ ghi `tin_hieu_nhan` ở nhánh chụp trước"*. |
| *(Quét cả lớp trên `wp2159-r1`)* | **CHƯA đóng** | 6 biểu hiện mới ở A4/A5 và giàn `cham_mot_ca` — xem Finding 3. |

### F07 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (P3) — trạng thái: **mở**

| Biểu hiện mở cuối lượt 3 `wp2149` | `wp2159-r1` đã đóng chưa? | Ở đâu |
|---|---|---|
| Ước lượng kích thước còn lạc quan | **CHƯA đóng** | `wp2159-r1.md:238–247` ước lượng `400` dòng (90 `launcher.py` + 310 `launcher_test.py`) và ~30 đột biến, nhưng thực tế khi thêm đủ giàn tiến trình con cho A4/A5, ca giữa `L3871–3967`, ca thoát sớm cho A4(f) và hậu duệ cho A4(d)/(e) sẽ khoảng ~452–613 dòng (rủi ro vượt trần 450 `ADR-0053`). |
| Câu chữ lệch (`"Mỗi danh sách"`, `M2` vs `A2 r387(h2)`) | **Hai câu cũ ĐÃ đóng**; còn 2 lệch nhỏ mới + thiếu hệ quả `ADR-0069` Q3 | `M1:77` và `M4:135` đã sửa chuẩn. Mới phát sinh: `ngoai_pham_vi:253` vs `M1:91`; `A4:196` (*"không đổi `trang_thai` và rc 130"*); `luat_dung:296` thiếu hệ quả bộ đếm khởi đầu = 2 theo `ADR-0069` Q3. |
| Mục con `nhip_loi` | Chuyển sang E2 (ngoài phạm vi `wp2159`) | `hinh_dang_ke_thua:49` và `ngoai_pham_vi:251`. Theo §8.3, không tính là đã vá. |

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 5 | M1 (`L91`), M3 (`L111–130`), `ngoai_pham_vi` (`L253`), `launcher.py:2117, 3591, 3667, 3716, 3797, 3837, 3864` | mở (kế thừa F01) |
| `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` | P1 | 3 | M1 (`L93–94`), M2 (`L99–103`), M3 (`L111–114`), `chua_do_duoc` (`L297`) | mở (mới) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 6 | A4 (`L173–206`), A5 (`L207–227`), `launcher_test.py:242–255` | mở (kế thừa F04) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 4 | `L238–247`, `ngoai_pham_vi:253`, `A4:196`, `luat_dung:296` | mở (kế thừa F07) |

Tổng: **4 lớp mở** (**0 P0**, **2 P1**, **1 P2**, **1 P3**), 18 biểu hiện.

## Chi tiết từng finding

### 1. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — **P1** (kế thừa F01, 5 biểu hiện)

- **Vị trí:** `wp2159-r1.md:91, 111–130, 253` đối chiếu `.claude/dev/launcher.py`.
- **Biểu hiện:**
  1. **Khe giữa `L3591` và `signal.signal(...)` trong `cai(thu_muc, khoa_ky)`:** `L3591` (`_ghi_so`) đã `os.replace` tệp `run.json` với `trang_thai: "dang_chay"` xuống đĩa rồi mới gọi `cai`. Tín hiệu rơi vào khe đó vẫn giết launcher theo mặc định (rc 143/129, sổ kẹt `dang_chay`), trái câu `ngoai_pham_vi:253` (*"chưa có sổ để ghi, nên không có trạng thái nào kẹt"*).
  2. **Khe giữa `fork`/`posix_spawn` trong `_phong` (`L3716`) và `con(p, job)`:** `subprocess.Popen.__init__` còn chạy mã Python sau khi tạo tiến trình con; nếu tín hiệu tới trước khi `_ngat.p` được gán, M3 bước 4 bỏ qua giết con và bước 5 ghi `chua sinh con` → **con mồ côi**. (Có thể thu hẹp/đóng bằng cách vào pha hoãn hoặc che tín hiệu tạm quanh `_phong`, hoặc khai rõ trong `chua_do_duoc`.)
  3. **Nhánh `SIGINT` không được cài hoặc `KeyboardInterrupt` sinh ngoài handler:** M1 cài `SIGINT` nên `SIGINT` mặc định đã vào pha hoãn. Nhưng nếu `SIGINT` đang mang callable Python khác (M1 từ chối cài) hoặc có `KeyboardInterrupt` ngoại sinh (`r1252`, `r387`), 4 khối `except KeyboardInterrupt` sẵn có (`L3667`, `L3797`, `L3837`, `L3864`) không gọi `chot()` — nên `SIGTERM`/`SIGHUP` tới sau trong `_giet_cay`, `chup_sau`, `_cho_cay_chet_truoc_bam` hoặc `tam.go()` vẫn ở pha ném, cắt ngang dọn dẹp hoặc ghi sai `tin_hieu_nhan`.
  4. **Đua TOCTOU `_doc_so`→`_ghi_so` không khoá và thiếu nêu `khoa_ky` ở M3 bước 5:** việc đọc lại `so_moi` sau `_giet_cay` đã thu hẹp tốt cửa sổ 2,3s, nhưng không có tệp khoá cho `run.json` nên khe microsecond giữa `_doc_so` và `os.replace` ở M3 bước 5 (cũng như ở `tam.chot()` `L2117` và `L3871→3967`) vẫn có thể ghi đè `da_dung` của `stop` đồng thời. Ngoài ra M3 bước 5 (`L122`) cần ghi rõ truyền `khoa_ky` vào `_ghi_so` để giữ nguyên tính hợp lệ HMAC `chu_ky` khi có `--attempt-state`.
  5. **Rò tài nguyên khi thoát qua lưới ngoài:** khi `KeyboardInterrupt` thoát khỏi `lenh_run` ở A4(a)–(e) vào `_voi_tin_hieu`, đặc tả chưa đóng `f_out`, `f_err`, `dfd_luot`, `dfd_kq` và chưa gọi `ket_thuc` cho `bo_loc`/`sandbox` (ở CLI tiến trình sắp thoát nên nhẹ, nhưng ở ca in-process sẽ rò fd và luồng nền).
- **Hướng vá gọn:** gọi `chot()` ở đầu 4 khối `except KeyboardInterrupt`; nêu rõ truyền `khoa_ky` ở M3 bước 5; cân nhắc tạm vào pha hoãn/mask quanh `_phong` hoặc khai thẳng khe `_phong`/`L3591→cai()` và TOCTOU không khoá ở `chua_do_duoc`; bổ sung `dong_tai_nguyen()` hoặc khai rõ giới hạn rò fd/luồng ở tiến trình test in-process.

### 2. `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` — **P1** (mới, 3 biểu hiện)

- **Vị trí:** `wp2159-r1.md:93–94` (M1), `L99–103` (M2), `L111–114` (M3), `L297` (`chua_do_duoc`).
- **Biểu hiện:**
  1. **M1 mâu thuẫn trực tiếp với M2 về `tin_hieu_nhan` ở pha hoãn:**
     - M1 (`L93–94`): *"Ở pha [ném], hàm xử lý ghi tên tín hiệu vào ngữ cảnh làm `tin_hieu_nhan`, chuyển sang pha hoãn, rồi ném `KeyboardInterrupt()`... **Pha hoãn.** Mọi lần gọi **chỉ tăng `tin_hieu_lap`** và không ném."*
     - M2 (`L103`): *"Tín hiệu tới trong pha hoãn mà trước đó chưa có tín hiệu nào... Nếu lần `_ghi_so` chốt cuối chưa chạy thì nó vào **`tin_hieu_lap` và `tin_hieu_nhan`**."*
     Hai câu không thể cùng đúng. Nếu thi công đúng M1, trường hợp tín hiệu đầu tiên tới sau `chot()` (`L3871`) và trước `L3967` sẽ cho sổ có `tin_hieu_lap: 1` nhưng **thiếu `tin_hieu_nhan`**.
  2. **M3 thiếu hợp đồng để thực hiện nhánh *"đã ghi chốt cuối"* ở M2 (`L103`):**
     - M2 đòi: *"Nếu lần ghi ấy đã xong thì decorator in một dòng `launcher: tin hieu <TÊN> toi luc chot so, da hoan` ra stderr."*
     - Nhưng bốn lời gọi một dòng của M3 (`cai`, `con`, `ma_con`, `chot`, `L111–114`) **không có** lời gọi nào đánh dấu sau `_ghi_so` chốt cuối (`L3967`), cũng không có trường lưu **tên tín hiệu bị hoãn** tách khỏi `tin_hieu_nhan` (nếu một tín hiệu khác đã tới ở `p.wait`, in `tin_hieu_nhan` tại `tam.chot()` sẽ in sai tên tín hiệu).
  3. **Nuốt `SIGINT` lặp mở đường treo không Ctrl-C thoát được (thiếu khai báo ở `chua_do_duoc`):**
     - Các phép chờ sau `p.wait` có hạn hữu hạn: `_giet_cay` (~2,3s trên POSIX; Darwin `ps` `timeout=15`), `sandbox.ket_thuc(5)`, `bo_loc.ket_thuc(10)`, `_cho_cay_chet_truoc_bam(10)`, `_khoa_cau_hinh_claude` (`_CHO_KHOA_TRUST_GIAY=10`, `_GIU_KHOA_TOI_DA_GIAY=5`).
     - Riêng **`_chup_an_toan` (`chup_sau`, `L3821`)** và **vòng băm `stdout.log`/`stderr.log` (`L3945–3961`)** **không có timeout**. Trước `wp2159`, người dùng bấm Ctrl-C lần hai có `default_int_handler` ngắt ngay; nay pha hoãn nuốt mọi `SIGINT` lặp nên treo ở hai bước này chỉ còn `SIGKILL` (hoặc `SIGQUIT`) mới thoát được. Giới hạn này chưa có trong `chua_do_duoc`.
- **Hướng vá gọn:** thống nhất M1 và M2 (pha hoãn vẫn ghi `tin_hieu_nhan` nếu đang `None`, và ghi danh sách/tên tín hiệu tới sau mốc `da_ghi_cuoi`); thêm lời gọi thứ 5 `da_ghi_cuoi()` ngay sau `L3967` (hoặc nêu rõ cách decorator biết lần ghi chốt cuối đã xong); và ghi giới hạn không timeout của `_chup_an_toan`/băm log khi nuốt `SIGINT` lặp vào `chua_do_duoc` (hoặc đặt ngưỡng lặp/lối thoát riêng nếu muốn).

### 3. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (kế thừa F04, 6 biểu hiện mới)

- **Vị trí:** `wp2159-r1.md:173–227` (A4–A5), đối chiếu `.claude/dev/launcher_test.py:242–255` và `.claude/dev/launcher.py:2117, 3722–3726, 3871, 3963`.
- **Biểu hiện:**
  1. **Đột biến `không vào pha hoãn trước tam.chot()` (`L205`) sống sót trên lượt `xong` thường:** ở lượt `xong`, `lenh_run` đã gọi `chot()` tại `L3871` trước khi vào `finally:` của `_voi_trust_tam` (`L2132`), nên bỏ lời gọi `chot()` trước `tam.chot()` vẫn ở pha hoãn! Hơn nữa `tam.go()` đã chạy ở `L3963` nên `tam.chot()` (`L2117`) là no-op, không chứng minh được trust tạm đã được bảo vệ khỏi tín hiệu lúc gỡ trong `tam.chot()`. Cần thêm ca thoát sớm sau `cai()` và trước `L3871` (ví dụ `raise Chan` ở `L3612` hoặc `L3638`) để chỉ `tam.chot()` chịu trách nhiệm vào pha hoãn và gỡ trust.
  2. **Đột biến `không vào pha hoãn ở chot()` (`L204`) không có ca đích:** A4(a)–(e) đều tiêm **trước** `L3871` (đòi `bi_ngat`), còn A4(f) tiêm trong `tam.chot()` (có `chot()` thứ hai trước `tam.chot()`). Chưa có ca nào tiêm tín hiệu **giữa `L3871` và `L3967`** để kiểm nhánh M2 *"Nếu lần `_ghi_so` chốt cuối chưa chạy thì nó vào `tin_hieu_lap` và `tin_hieu_nhan`"*.
  3. **Xung đột với `cham_mot_ca` (`launcher_test.py:242–255`) khi tiêm trong tiến trình:** `cham_mot_ca` chỉ bắt `TinHieuChotCa` và `Exception` (`KeyboardInterrupt` là `BaseException` sẽ làm vỡ `chay_dot_bien()`). Dưới đột biến `bỏ lưới ngoài` (`L199`), `KeyboardInterrupt` thoát `lenh_run` làm sập runner; dưới đột biến `decorator đặt bên trong _voi_trust_tam` (`L206`), `_voi_tin_hieu` trả `SIG_DFL` trước `tam.chot()` nên `os.kill(os.getpid(), signal.SIGTERM)` **giết thẳng tiến trình `chay_dot_bien()` (rc 143)**. Đặc tả cần yêu cầu bọc các ca A4/A5 có thể chết vì tín hiệu hoặc thoát `KeyboardInterrupt` trong tiến trình con (parent chuyển rc/tín hiệu thành `bang(False, ...)`).
  4. **Đột biến `bỏ dọn hậu duệ khi p đã thoát` (`L203`) thiếu khẳng định hậu duệ:** ở A4(d) và A4(e), `p` đã thoát; chỉ khẳng định *"con không còn sống từ (c) trở đi"* (`L184`) không phân biệt được mã bỏ `_giet_cay` khi `p.poll() is not None`. Cần có hậu duệ giữ ống/còn sống (hoặc kiểm lời gọi `_giet_cay`).
  5. **A4(d) (`L176`) giả định `bo_loc`/`sandbox` khác `None`:** hai đối tượng này chỉ được dựng khi `do_model` (`_la_codex(qd)`) là `True` (`launcher.py:3722–3726`). Phải ghi rõ dùng lệnh/shim codex giả (hoặc vá `f_out.close`).
  6. **Chưa nêu vị trí gọi `ma_con(ma)` và chưa kiểm `chu_ky` (`khoa_ky`):** để A4(d) thấy mã thật của con, `ma_con(ma)` phải gọi **ngay sau `p.wait()`** (trong khối `try:`, trước `finally:`). Ngoài ra M3 bước 5 chưa có ca kiểm chữ ký HMAC `chu_ky` khi lưới ngoài ghi gộp dưới `--attempt-state`.

### 4. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (kế thừa F07, 4 biểu hiện)

- **Vị trí:** `wp2159-r1.md:196, 238–247, 253, 296`.
- **Biểu hiện:**
  1. **Ước lượng `400` dòng (`L238–247`) còn lạc quan:** có 27 đột biến liệt kê tường minh (6 A1 + 3 A2 + 1 A3 + 8 A4 + 9 A5; ~75–105 dòng nếu giữ tuple 4 phần tử); `launcher.py` (lớp ngữ cảnh + `da_ghi_cuoi` + tên tín hiệu hoãn + decorator + gọi `chot()` trong 4 `except`) thực tế khoảng **107–143 dòng**; `launcher_test.py` (giàn tiêm **tiến trình con** cho A4/A5 + đủ ca A1–A5 + ca giữa `L3871–3967` + ca thoát sớm A4(f) + hậu duệ A4(d)/(e) + 27–30 đột biến) thực tế khoảng **345–470 dòng** → tổng **~452–613 dòng**, dễ vượt trần **450** của `ADR-0053`. Đồng thời đường chia dự phòng (`L247`: tách A4–A5 khỏi M1/M2/M4+A1–A3) sẽ để điều kiện cài/trả của M1 ở packet 1 mà chưa có ca A5 canh — nên tách riêng cặp **M3 + A4 (lưới ngoài)** và giữ **M1 + M2 + M4 + A1–A3 + A5** cùng nhau (hoặc đo `numstat` thật rồi quyết).
  2. **Câu ở `ngoai_pham_vi:253`** (*"Trước lần ghi sổ `dang_chay` đầu tiên... chưa có sổ để ghi"*) chưa khớp với `M1:91` (*"trước lúc cài"*).
  3. **Câu ở `A4:196`** (*"không đổi `trang_thai` và rc 130"*) dễ hiểu nhầm thành "không đổi rc 130"; nên sửa thành *"không đổi `trang_thai`, và trả rc 130"*.
  4. **`luat_dung:296` thiếu hệ quả đếm `ADR-0069` Q3:** ghi *"lịch sử ba lớp kế thừa giữ theo §8.3"* nhưng chưa nêu rõ theo `ADR-0069` Q3, `F01`/`F04`/`F07` (đều ≥ 2 lần ở `wp2149`) khởi đầu `wp2159` ở **số lần xuất hiện = 2** → mọi lần xuất hiện ở `wp2159` đều phải có mục sổ `xet_lai_cach_lam`, và lần thứ 3 trong `wp2159` là dừng cứng lần 5. *(Mục con `nhip_loi` vẫn chuyển sang E2.)*

## Trả lời 5 câu hỏi bắt buộc

1. **Còn đường nào sau lần ghi sổ `dang_chay` đầu tiên để sổ kẹt `dang_chay`, con mồ côi, hay ghi đè trạng thái kết thúc không?**
   - **Có** ở 4 chỗ hẹp (chi tiết Finding 1): (i) khe `L3591`→`signal.signal` trong `cai()`; (ii) khe `fork` trong `_phong`→`con(p, job)` (để con mồ côi); (iii) nhánh `SIGINT` không được cài / `KeyboardInterrupt` ngoại sinh cắt ngang `_giet_cay`/`chup_sau`/`tam.go()` vì 4 khối `except` sẵn có chưa gọi `chot()`; (iv) đua TOCTOU `_doc_so`→`_ghi_so` không khoá ở M3 bước 5 và `tam.chot()` (`L2117`). Ngoài ra `finally` của `p.wait` (nếu `ma_con` đặt đúng trước `finally`) và `tam.chot()` (khi đặt `_voi_tin_hieu` ngoài `_voi_trust_tam`) đều được phủ tốt về mặt kiến trúc.
2. **Cài `SIGINT` thay `default_int_handler` có phá ca cũ (`t72`, `r1252_*`, `r387_*`) hay người dùng không? Pha hoãn nuốt `SIGINT` lặp có mở đường treo không thoát được không?**
   - **Không phá ca cũ:** `t72` gửi `SIGINT` và chỉ kiểm `trang_thai == "bi_ngat"`; `r1252_*` và `r387_*` ném `KeyboardInterrupt` trực tiếp (không gửi tín hiệu OS); `r1906_go_moi_duong` nhánh `("ngat", _phong)` trước thoát `"KeyboardInterrupt"` nay trả `130` (vẫn thoả `kq[0] != 0 and mong in (None, kq[0])`, thậm chí sạch hơn). Lưu ý `r1906_go_moi_duong` kiểm `"Traceback" not in loi` và vẫn sạch.
   - **Có mở đường treo:** `_chup_an_toan` (`chup_sau`, `L3821`) và vòng băm log (`L3945–3961`) **không có timeout**. Nuốt mọi `SIGINT` lặp làm người dùng không thể Ctrl-C thoát treo ở hai bước đó (chỉ còn `SIGKILL`/`SIGQUIT`) — xem Finding 2 mục (3).
3. **Bốn lời gọi một dòng (`cai`, `con`, `ma_con`, `chot`) có đủ để lưới ngoài biết đúng `thu_muc`, `p`, `job`, mã con ở mọi điểm A4(a)–(f) không?**
   - **(a), (b):** đủ `thu_muc`, `khoa_ky`; `p=None` (trừ khe `L3591→cai()`).
   - **(c):** thiếu `p` trong khe `fork`→`con(p, job)` (kể cả khi đặt `con` ngay sau `_phong`); `job` trên POSIX luôn là `None`.
   - **(d):** đủ `ma` **nếu và chỉ nếu** `ma_con(ma)` đặt ngay sau `p.wait()` trong khối `try:` (trước `finally:`).
   - **(e):** đủ cả bốn.
   - **(f):** **KHÔNG đủ** để biết *"lần `_ghi_so` chốt cuối đã xong chưa"* và `<TÊN>` tín hiệu tới sau mốc chốt cuối cho thông điệp `da hoan` trên stderr (Finding 2 mục (2)).
4. **A1–A7: mỗi chốt có ca + đột biến riêng chưa; mọi ca thực hiện được với giàn hiện có không; ước lượng và đường chia có hợp lý với `ADR-0053` không?**
   - Chưa đủ: còn 6 lỗ hở ở Finding 3 (ca cho `chot()` trước `L3967`, ca thoát sớm cho `tam.chot()`, đột biến `bỏ dọn hậu duệ`, `do_model` cho A4(d), `chu_ky`/`ma_con`).
   - Các ca **đều làm được**, **nhưng** A4/A5 tiêm tín hiệu trong tiến trình không chạy trần trực tiếp dưới `cham_mot_ca` được (vì đột biến làm `KeyboardInterrupt` thoát hoặc `SIGTERM`/`SIGHUP` giết tiến trình test); phải bọc tiến trình con.
   - Ước lượng `400` dòng lạc quan (thực tế ~452–613 dòng, có rủi ro vượt trần `450` `ADR-0053`); đường chia dự phòng nên tách M3+A4 thay vì tách A5 khỏi M1.
5. **Phạm vi, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`:**
   - `review_class`: `sensitive` — **đúng** (`_tinh_lop_tu_write_set` trả `sensitive`).
   - `ADR-0060` M3 theo đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước bước miễn tài liệu. **Đúng.**
   - Hai dòng `mien_cong:` (`K6,K7` và `D2`) khớp `_MIEN_RE` (`.claude/dev/packet_loop.py:3547`). **Đúng.**
   - `pham_vi_e`: `E5`, không `E4`. **Đúng.**
   - `luat_dung`: thiếu ghi rõ hệ quả khởi đầu = 2 của `ADR-0069` Q3 cho 3 lớp kế thừa (Finding 4 mục (4)).
   - `chua_do_duoc`: thiếu giới hạn không timeout của `_chup_an_toan`/băm log khi nuốt `SIGINT` lặp, khe `L3591→cai()` và `_phong→con()`, đua TOCTOU `_doc_so→_ghi_so`, và nhánh `p` đã thoát nhưng không có `khoa` (không gọi `_giet_cay`).

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2159-r1.md` khớp `e29292c559d51db9a00118e92b577384cf6543949013109323a81b8b38ab6695`; `HEAD` khớp `dca610b493d14eb56a55e90ce6ac8d00e0b03112`.
- `git diff 82cec99 dca610b -- .claude/dev/launcher.py` rỗng (`rc=0`).
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả `'sensitive'`.
- `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `cat-file` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` đúng mẫu Q1.
- Số đo lưu trữ trên `dca610b`: đúng **13** tệp `ops/**/*.json` và **3** tệp `ops/**/run.json` khớp `"trang_thai": "dang_chay"`.
- `.claude/dev/launcher.py` có **0** lời gọi `signal.signal`; các chỗ bắt `KeyboardInterrupt` đúng là `L2109` (`tam.go`), `L3667`, `L3797`, `L3837`, `L3864`.
- Cả hai dòng `mien_cong:` (`K6,K7`, `D2`) khớp `_MIEN_RE` (`packet_loop.py:3547`, dùng đúng dấu `\u2014`).
- `R1906_DOT_BIEN` neo `            a.trust_tam.chot()\n` (`launcher_test.py:10235`) vẫn an toàn khi thêm `@_voi_tin_hieu` phía ngoài `@_voi_trust_tam` trên `lenh_run`.
- `chay_dot_bien()` (`launcher_test.py:21705–21910`) nhận tuple 4 phần tử `("posix", "tin hieu POSIX")`, hỗ trợ `patch.dict` theo khuôn `r1079` (`L12100–12126`), và trả `(hong, khong_do)` khớp `== (0, 0)`.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows**, chỉ đọc, chưa có mã `T`: không thực nghiệm trực tiếp tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`, `SIG_IGN`, `os.kill`), không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py`.
- Không có mạng / GitHub API: chưa kiểm được Issue #2159, comment chỉ thị chủ kho, hay các mục sổ `uy_quyen_quyet_dinh.v1` trên remote; nhánh `ops/wp2149-r3-spec` (`6123e0f8c386846a5b17e597476eeb0e858784b2`) không có trong clone cục bộ (đã đối chiếu trực tiếp qua `wp2149-r3.md` và `VERDICT-wp2149-luot3.md` trong `e1b-rv1`).
- Chưa fetch `origin/master` để kiểm `--first-parent origin/master` cho OID của `ADR-0053`/`ADR-0055` (mới kiểm `--first-parent HEAD`).

KET_LUAN: changes_requested

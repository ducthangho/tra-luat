# VERDICT — Review đặc tả wp2175 r3 (E2, lượt 3, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2175-r3.md` (sha256: `34013eccdfc5ff8d76e66feb3350cec6b861e09ecd22867fa9b46d5ece4af695`, 36.791 byte, đã kiểm khớp trước khi đọc)
- **Bản trước & verdict trước:** `wp2175-r2.md` (`0296c1856c655d23f678c5e13d2b7bebe1c8537ce6e9e78564a2704c51271860`, 33.749 byte), `VERDICT-luot2.md` (`33aafd26fe1f7fc85c71573279b5c0573ad0f35b81b2571a17a9bd4ccd217499`), `PHU-LUC-luot2.md` (`21612cddd60e6627aec933155deb137b0e5bbf5074a739e848d318d603b5a717`), `VERDICT-luot1.md` (`ffeec9f5a8cced4bc7f94b85c41342ddca7dbcbbf03f1275c244117ddf1ff407`)
- **Đặc tả phụ thuộc:** `wp2159-r1-frozen.md` (`4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0052`, `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067` (E1–E5), `ADR-0068` (`INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §8, §8.3, §12.
- **Lượt:** 3 (review đặc tả `r3` — revision cuối 3/3 theo `ADR-0069` Q2; chưa có mã `T`)

## Tóm tắt

`wp2175 r3` đủ điều kiện **`approve`** (**0 P0, 0 P1, 0 P2 mở**; **0 lớp P3 nội dung mới hay của `F07` còn mở**; chỉ còn **`F04`** mang nhãn **`VÁ HỜ` ở mức `P3`** do phần `3a` đã tách hợp lệ sang `E2b` theo `ADR-0053`/§12 và không được ghi `ĐÃ VÁ THẬT` theo §8.3):

- **F07 (`mau-thuan-nho-cau-chu-va-bien-du-tran`, P3 ở lượt 2) → `ĐÃ VÁ THẬT` (đóng):** cả ba điểm P3 của lượt 2 (tức bốn gạch đầu dòng sửa trong `r3`) đều đã đóng thật, kiểm độc lập khớp hoàn toàn với `launcher.py`, `launcher_test.py` và Python runtime; không phát sinh lỗi hay mâu thuẫn mới qua trọn diff `r2 → r3`.
- **F04 (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`, P3 ở lượt 2 theo phụ lục) → `VÁ HỜ` ở mức `P3` (0 biểu hiện hành vi mở trong phạm vi `wp2175 r3`; 1 phần `3a` nằm ở `E2b`):** giữ nguyên lập luận của `PHU-LUC-luot2.md`: nửa `3a` (*gọi `stop` lần hai trên lượt `mo_coi` thiếu `pid`*) không được giải quyết trong `wp2175` mà rời phạm vi cùng `M3.1` sang `E2b`, nên theo nguyên văn §8.3 không được ghi `ĐÃ VÁ THẬT`. Mức mang sang do reviewer lượt 3 định theo `ADR-0069` Q5 là **`P3`**. Theo `ADR-0060` M1 (và như `r3` dòng 54–56 đã ghi rõ), P3 này cần chủ kho miễn neo `sha256` của `wp2175-r3.md` khi đóng băng/merge.
- **Số đột biến & ước lượng kích thước:** khớp chính xác — `A1 (5) + A2 (12) + A3 (5) + A4 (1) = 23`, cộng tối đa `5` (vế 1–5 của M2) và `1` có điều kiện cho `B3` = tối đa **`29`**; bảng dòng thêm `74` (`launcher.py`) + `334` (`launcher_test.py`) = **`408/450`**, biên dư **`42` dòng**.
- **Đếm `ADR-0069` Q4:** vì `ket_luan` là `approve`, theo Q4.1 lượt 3 này **không** tăng đếm `F04` hay `F07` lên 4 trong `wp2175` (cả hai giữ đếm **3**; `F04` phần `3a`, `F05`, và mục `nhip_loi` của `F07` vào `hinh_dang_ke_thua` của `E2b` ở đếm **2** theo Q3).

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đọc trọn diff `wp2175-r2.md` → `wp2175-r3.md` (10 hunk): ngoài cập nhật tiêu đề/revision/lịch sử revision, toàn bộ sửa đổi chỉ chạm đúng *Chia packet* (`L114-115`), M2 vế 5 (`L174-175`), mục *Ca cũ và neo đột biến chạm vùng sửa* (`L234-259`), bảng A2 (`L287`), đột biến A2 (`L304`), ca `tu_choi=True` của A3 (`L317-318`), đếm đột biến (`L335-337`) và bảng ước lượng kích thước (`L354-356`). Không có sửa ngầm và không có biểu hiện **`VÁ SINH LỖI MỚI`**.

| ID | `class_slug` | Mức lượt 2 (sau phụ lục) | Nhãn lượt 3 | Mức lượt 3 (`findings`) | Bằng chứng tự đo trên `wp2175-r3.md` và mã `c2bd2a89` |
|---|---|---|---|---:|---|
| `F04` | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P3 | **`VÁ HỜ`** | **`P3`** | Giữ đúng lập luận `PHU-LUC-luot2.md`: 4,5/5 biểu hiện đã vá thật từ `r2` và giữ nguyên ở `r3` (M3.1 `L198-199` giữ `Chan(MA_THAM_SO, "so khong co pid")` cho cả ba giá trị `launcher_song`, khớp `launcher.py:4022-4023`). Riêng phần **3a** (*gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) vẫn nằm ngoài phạm vi `wp2175` vì chuyển sang `E2b` cùng `M3.1`. Theo `PROTOCOL_DA_PHIEN.md` §8.3 (*"chuyển biểu hiện ra ngoài scope không được tính là vá"*), nhãn bắt buộc là **`VÁ HỜ`**, không ghi `ĐÃ VÁ THẬT`; không là `CHƯA VÁ` hay `VÁ SINH LỖI MỚI`. `r3` nay đã ghi rõ ở *Chia packet* (`L114-115`) rằng `E2b` mang `F04` (phần `3a`) ở đếm 2 theo `ADR-0069` Q3 và ghi rõ ở `L54-56` nghĩa vụ đề nghị chủ kho miễn `F04` ở `P3` theo `ADR-0060` M1 (`packet_loop.py:4184` đòi `mien_p3:`). Do không còn lỗi hành vi `P2` nào trong phạm vi `wp2175 r3`, mức do reviewer lượt 3 định theo `ADR-0069` Q5 là **`P3`**. |
| `F07` | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 *(3 biểu hiện)* | **`ĐÃ VÁ THẬT`** | *(đóng, không mang sang)* | Cả 3/3 điểm P3 của lượt 2 đều đóng thật: **(1)** *Chia packet* (`L114-115`) nêu rõ `E2b` mang `F05`, mục `nhip_loi` của `F07`, và `F04` (phần `stop` lần hai trên lượt `mo_coi` thiếu `pid`), mỗi lớp ở đếm 2 theo `ADR-0069` Q3; **(2)** M2 vế 5 (`L174-175`) dùng `re.fullmatch(r"linux:[0-9]+", launcher_khoa_danh_tinh)` (giải thích rõ vì `$` của `re.match` nhận `\n` cuối), bảng A2 (`L287`) thêm `"linux:123\n"` → `None`, đột biến A2 (`L304`) thêm *"dùng `re.match` với `$` thay cho `fullmatch` ở vế 5"* — đã tự đo trên Python; **(3a)** mục *Ca cũ và neo đột biến chạm vùng sửa* (`L234-257`) thêm bảng 2 gồm đủ 15 neo liền kề không vỡ (đã tự kiểm AST từng tên và từng dòng trên `launcher_test.py` và `launcher.py`, khớp 100%); **(3b)** A3 (`L317-318`) thêm khẳng định `giet_tron_ven` là `false` cho ca `tu_choi=True` — khớp mọi nhánh `KetGiet(..., tu_choi=True)` trong `launcher.py` (`L1443`, `L1454`, `L1560`). Không phát sinh biểu hiện mới. |

### Tín hiệu hội tụ (§12, `ADR-0069` Q4)

- `U` (cuối lượt 2 sau phụ lục) = **2** lớp mở (`F04`, `F07`).
- `F` (đóng `ĐÃ VÁ THẬT` ở lượt 3) = **1** lớp (`F07`).
- `|F|/|U|` = **1/2 (50,0%)** — không dưới 50%, và `0` finding P0/P1/P2 mở.

## Bảng lớp

Theo `ADR-0069` Q5 ràng buộc chéo 3 (*"Mọi lớp `mo` ở lượt liền trước cùng `loai` có dòng trong `bang_lop` lượt này. Ngoài các dòng ấy và các lớp có finding, `bang_lop` không có dòng nào khác"*), bản ghi `verdict_lop.v1` cho `dac_ta-3` **chỉ gồm đúng 2 lớp** (hai lớp `mo` ở cuối `dac_ta-2`):

| `class_slug` | Mức ở lượt 3 | Số biểu hiện mở (trong `r3`) | Vị trí trong đặc tả | Trạng thái (`verdict_lop.v1`) | Đếm `ADR-0069` |
|---|---:|---:|---|---|---|
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) | **`P3`** | 0 *(trong r3)*; 1 *(3a ở E2b)* | *Lịch sử revision* (`L53-56`), *Chia packet* (`L114-115`), M3.1 (`L198-199`), A3 (`L312-318`) | **`mo`** (`VÁ HỜ`, `muc_cao_nhat_con_mo: P3`) | **3** (`wp2149`→2, lượt 1→3; lượt 2 và lượt 3 `approve` không tăng theo Q4.1; vào `E2b` đếm **2** theo Q3) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) | *(đóng)* | 0 | *Chia packet* (`L114-115`), M2 vế 5 (`L174-175`), bảng neo (`L234-257`), A2 (`L287, L304`), A3 (`L317-318`), ước lượng (`L335-356`) | **`dong`** (`ĐÃ VÁ THẬT`, `muc_cao_nhat_con_mo: null`) | **3** (`wp2149`→2, lượt 1→3; lượt 2 và lượt 3 `approve` không tăng theo Q4.1; mục `nhip_loi` vào `E2b` đếm **2** theo Q3) |

Kiểm bốn ràng buộc chéo `ADR-0069` Q5 cho `dac_ta-3`:
1. Finding lượt 2 khác `ĐÃ VÁ THẬT` (`F04`) có mặt ở lượt 3 cùng `id`, cùng `class_slug`, mức `P3` do reviewer lượt 3 định — **đạt**.
2. `mo` khi và chỉ khi có ít nhất 1 finding ở lượt 3 (`F04` → `mo`/`P3`; `F07` → `dong`/`null`) — **đạt**.
3. Tập lớp trong `bang_lop` đúng bằng hợp lớp `mo` của `dac_ta-2` và lớp có finding ở `dac_ta-3` (2 lớp) — **đạt**.
4. `ket_luan` là `approve` và không dòng `mo` nào có mức `P0`–`P2` — **đạt**.

*Ngữ cảnh ngoài phạm vi bản ghi máy `dac_ta-3` (không đưa vào `bang_lop` của `verdict_lop.v1`):* `F11` (`bo-sot-ca-va-neo-dot-bien-bi-pha`) đã `dong` ở lượt 2 (đếm 1); `F02` (`ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false`, đếm 2) và `F06` (`dinh-danh-launcher-thieu-ranh-gioi-may`, đếm 2) giữ đóng ở tầng thiết kế, kiểm lại trên mã `T`; `F01` (`m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`, đếm 2) chưa kích hoạt; `F05` (`hop-dong-nhip-chua-khep-dua-luong-va-bien-test`, đếm 2) thuộc `E2b`.

## Chi tiết từng finding

### 1. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`F04`) — **P3** (`VÁ HỜ`, 0 biểu hiện mở trong `r3`, phần `3a` ở `E2b`)

- **Vị trí:** `wp2175-r3.md:53-56`, `L114-115`, `L198-199`, `L312-318`.
- **Bằng chứng tự đo:**
  - `lenh_stop` (`launcher.py:4022-4023`): `if not pid: raise Chan(MA_THAM_SO, "so khong co pid")`. M3.1 (`wp2175-r3.md:198-199`) giữ nguyên hành vi này với cả ba giá trị `launcher_song` (`True`, `False`, `None`), nên `wp2175` không sinh lượt `mo_coi` thiếu `pid`.
  - Phần `3a` (*gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) đã được ghi nhận chuyển sang `E2b` ở *Chia packet* (`L114-115`, kèm đếm 2 theo `ADR-0069` Q3). Theo §8.3, chuyển ra ngoài phạm vi không được tính là `ĐÃ VÁ THẬT` → giữ nhãn **`VÁ HỜ`**.
  - `packet_loop.py:4184`: `mien = [m[1] for x in _dong_chu_kho(a.chu_kho_comment) for m in [re.fullmatch(rf"mien_p3: {h} (\S+)", x)] if m]`, xác nhận nhận định của `r3` (`L54-56`) rằng cổng K5 còn đòi dòng `mien_p3:` của chủ kho và phiên không tự ghi nợ.
  - Định mức tại lượt 3 theo `ADR-0069` Q5: **`P3`** (không chặn `approve`; phải được chủ kho miễn theo `ADR-0060` M1 khi đóng băng/merge `wp2175-r3.md`).

### 2. `mau-thuan-nho-cau-chu-va-bien-du-tran` (`F07`) — **`ĐÃ VÁ THẬT`** (đóng, 0 biểu hiện mở)

- **Vị trí:** `wp2175-r3.md:114-115`, `L174-175`, `L234-257`, `L287`, `L304`, `L317-318`, `L335-356`.
- **Bằng chứng tự đo:** xem câu trả lời chi tiết mục 1–3 ngay bên dưới.

## Trả lời 3 câu hỏi bắt buộc cho r3

### 1. Ba điểm P3 của F07 đã đóng thật chưa?

**Có — cả ba điểm (bốn chỉnh sửa) đều đã đóng thật:**

1. **`E2b` mang `F04` phần `3a`:** `wp2175-r3.md:114-115` ghi nguyên văn *"E2b mang F05, mục `nhip_loi` của F07, và F04 cho phần gọi `stop` lần hai trên lượt `mo_coi` thiếu `pid`, mỗi lớp ở đếm 2 theo ADR-0069 Q3."* Đúng với `ADR-0069` Q3 (`F04`, `F07` đều ≥ 2 ở `wp2175`, `F05` = 2 ở `wp2149` → vào `E2b` ở đếm 2).
2. **M2 vế 5 dùng `re.fullmatch`, dòng `"linux:123\n"` và đột biến `re.match` với `$`:**
   - Tự đo bằng Python trên 10 chuỗi biên:
     - `'linux:123'`: `fullmatch=True`, `match('$')=True`
     - `'linux:123\n'`: `fullmatch=False`, `match('$')=True` *(đột biến bị bắt đúng!)*
     - `'linux:123\r\n'`, `'linux:'`, `'win:123'`, `' linux:123'`, `'linux:123 '`, `'\nlinux:123'`, `'linux:١٢٣'` (chữ số Ả Rập Unicode): đều `fullmatch=False`.
   - Khi đột biến `re.match(r"^linux:[0-9]+$", ...)` chạy trên dòng `"linux:123\n"` (trên Linux, `launcher_may == platform.node()`), chuỗi lọt qua vế 5 xuống vế 6 và trả `False` (dù `pid` có tồn tại thì `f"linux:{starttime}" != "linux:123\n"`, hay không tồn tại thì `ProcessLookupError` → `False`) thay vì `None`, nên đột biến bị giết chắc chắn.
3. **Bảng neo liền kề không vỡ (đối chiếu AST độc lập với `launcher_test.py` và `launcher.py` tại `c2bd2a89`) và `giet_tron_ven` là `false` ở A3:**
   - Bảng 2 (`wp2175-r3.md:250-257`) có 4 dòng = **15 đột biến**, **100% tồn tại đúng tên và đúng vùng mã**:
     - `r387_cho_sau_doc_lai_stop` (`DOT_BIEN:L18950`): list 2 cặp biến `[(_R387_KHOI_CHO, ""), (_R387_DONG_DOC_SO, _R387_DONG_DOC_SO + _R387_KHOI_CHO)]`; `_R387_DONG_DOC_SO` (`L18170`) là `"    so_moi = _doc_so(thu_muc) or {}\n"` neo đúng `launcher.py:3870`, ngay sát trên dòng `3871` của M4.
     - `r1252_bo_dien_san_khoa` (`DOT_BIEN:L19055`) → `launcher.py:3573` (`**_khoa_chup_som(...)`).
     - `r1695_luon_ghi_khoa` (`DOT_BIEN:L18841`) → `launcher.py:3577` (`co_kq = ...`); `r1695_bo_dien_khoa` (`L18842`) → `launcher.py:3578-3579`; `r1695_duong_dan_tuong_doi` (`L18807`), `r1695_thu_muc_khac` (`L18808`), `r1695_tep_trong_workspace` (`L18851`) → `launcher.py:3579`.
     - `r1252_de_trang_thai` (`DOT_BIEN:L19148`) → `launcher.py:3885`; `r387_ngat_khi_doi_bi_nuot` (`L18952`) & `r387_ngat_che_ket_qua_chup` (`L18954`) → `launcher.py:3893`; `r1906_de_ma_da_hong` & `r1906_nuot_ma_18` (`R1906_DOT_BIEN:L10235`) → `launcher.py:3964`, `L3965`; `r2118_them_khoa` (`L18739`), `r2118_ky_gia` (`L18740`), `r2118_stop` (`L18754`, list comprehension trong `DOT_BIEN`) → `launcher.py:3966`.
   - Bảng 1 (`wp2175-r3.md:238-248`) vẫn khớp đủ 9 dòng = 1 ca (`r1757_cach_ly` tại `launcher_test.py:9706`, `_R1757_BIEN` tại `L9421`, so tại `L9748`) + 8 đột biến (`de_len_quyet_dinh_cua_stop` `L19971`/`launcher.py:3871`, `r1252_bo_dang_ky_trang_thai` `L19074`/`L378-379`, `luu_argv_nguyen_van` `L20009`/`L3569`, `ngat_ghi_thanh_xong` `L20363`/`L3878`, `r1252_status_khong_an_toan` `L19098`/`L3991`, `so_hong_im_lang` `L19974`/`L4010`, `stop_de_len_luot_da_xong` `L20335`/`L4037-4038`, `bao_da_giet_du_chua_giet` `L19930`/`L4046-4047`). Khớp câu *"tám đột biến trong bảng thứ nhất"* (`L259`) và *"tám đột biến neo vùng sửa"* (`L377`).
   - A3 ca `tu_choi=True` (`wp2175-r3.md:317-318`) đã thêm khẳng định `giet_tron_ven` là `false`. Kiểm toàn bộ các lời gọi `KetGiet(` trong `launcher.py`: cả ba đường `tu_choi=True` (`L1443`, `L1454`, `L1560`) đều trả `KetGiet(False, False, ..., tu_choi=True)` nên `ket.tron_ven` (`L952-953`) luôn là `False`.

### 2. Số đột biến (23, tối đa 29) và ước lượng ~408/450 có khớp danh sách không?

**Khớp chính xác:**

- **Đếm đột biến:** `A1` = `5` (`L272-273`), `A2` = `12` (`L303-305`, tăng 1 nhờ đột biến `re.match` với `$`), `A3` = `5` (`L324-325`), `A4` = `1` (`L328`) → **`5 + 12 + 5 + 1 = 23`**. Cộng tối đa `5` (canh các vế dừng 1–5 của M2; thực tế vế 3 và vế 5 đã có sẵn nên nhiều nhất cần thêm 3) + `1` có điều kiện cho nhánh `B3` của `E1b` → tối đa **`29`**.
- **Cộng bảng ước lượng (`L340-356`):**
  - `launcher.py`: `33 + 8 + 10 + 18 + 5` = **`74`**.
  - `launcher_test.py`: `50 + 30 + 75 + 60 + 30 + 2 + 87` (`29 × 3 = 87`) = **`334`**.
  - Tổng = `74 + 334` = **`408/450`**, biên dư **`42` dòng**.

### 3. Còn mâu thuẫn nào giữa các phần của r3, hay giữa r3 và mã?

**Không còn mâu thuẫn.** Đã rà chéo:
- `L54-56` (*"F04 sẽ còn mở ở P3 ... đòi dòng `mien_p3:`"*) nhất quán với `L58` (*"r3 đóng ba điểm P3 của F07 thay vì xin miễn"* — bốn gạch đầu dòng ứng với 2 điểm đầu và 2 vế của điểm 3), với `L114-115` (*Chia packet*) và với bảng `hinh_dang_ke_thua` `L96` (ghi mức lịch sử tại `wp2149`, không mâu thuẫn với mức P3 ở lượt 2/3 của `wp2175`).
- Các con số `23`, `29`, `87`, `408`, `42`, `tám đột biến` nhất quán toàn tệp; không sót số cũ (`22`, `28`, `84`, `405`, `45`) ở phần hiện hành.
- M1–M4 khớp đúng `launcher.py` tại `c2bd2a89` (`TRANG_THAI_KET_THUC` `L378-379`, `lenh_run` đầu `L3563-3591` & cuối `L3865-3979`, `lenh_status` `L3982-4010`, `lenh_stop` `L4013-4050`, `KetGiet` `L943-953`).
- `ADR-0060` M3 Windows phân loại đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước miễn (`owner_waived`, không ghi `not_required`); hai dòng `mien_cong:` (`K6,K7`, `D2`) dùng `\u2014` và khớp `_MIEN_RE` (`packet_loop.py`).
- Hai OID `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `cat-file` (`at=0`, `parent=128`) và nằm trên `--first-parent HEAD`.

## Đã kiểm mà không thấy lỗi

- SHA-256 kiểm bằng Python `hashlib` trước khi đọc: `wp2175-r3.md` (`34013eccdfc5ff8d76e66feb3350cec6b861e09ecd22867fa9b46d5ece4af695`), `wp2175-r2.md` (`0296c185…`), `VERDICT-luot2.md` (`33aafd26…`), `PHU-LUC-luot2.md` (`21612cdd…`), `VERDICT-luot1.md` (`ffeec9f5…`), `wp2159-r1-frozen.md` (`4f78afa2…`) đều khớp.
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`; `git status --short` rỗng (kho sạch, chỉ đọc).
- Diff đầy đủ `wp2175-r2.md` → `wp2175-r3.md` đã rà từng dòng; không có thay đổi ngầm ngoài mô tả ở mục *Lịch sử revision*.
- Tự quét AST toàn bộ 8 bảng đột biến trong `launcher_test.py` (`R1757_DOT_BIEN`, `R1884_DOT_BIEN`, `R1885_DOT_BIEN`, `R1906_DOT_BIEN`, `R1737_DOT_BIEN`, `DOT_BIEN` 667 mục kể cả listcomp `r2118_*`, `DOT_BIEN_HOOK`, `DOT_BIEN_HARNESS`): tất cả 9 dòng bảng 1 và 15 đột biến bảng 2 khớp tuyệt đối; không phát hiện neo nào chắc chắn vỡ bị sót. *(Ghi chú thông tin, không phải finding: trong các vùng rộng `3560–3595` và `3865–3979` còn các đột biến ở xa hơn các dòng M1/M4 sửa như `run_root_khong_resolve`, `rid_quay_lai_ten_thu_muc`, `r387_khai_cay_chet_luon_*`, `r387_ngat_ghi_130_vao_so`, `r387_b_windows_xoa_prompt_khi_job_rong`, `r387_a_nen_khac_*`, `ban_chup_de_lai_tren_dia`, `r387_ket_thuc_sau_vong_cho`, `r2118_chuan_hoa`, `g8_xong_rc0_van_giu_failure_class`, `r1695_bam_truoc_cho_cay`/`doi_ma_thoat`/`dung_lai_fd_chup`, `r1806_*`, `r387_moc_bam_truoc_khi_con_thoat`, `bam_output_luon_lay_chuoi_rong`, `r2118_tran`/`bien`/`dung_bam`/`doc_lai`/`trust`/`bo_ghi`/`ma`/`lop`/`ky` — chúng không bị M1–M4 chạm tới và `t117` vẫn canh trước review mã.)*
- Kiểm `re.fullmatch(r"linux:[0-9]+", ...)` vs `re.match(r"^linux:[0-9]+$", ...)` trên 10 chuỗi biên.
- Kiểm mọi lời gọi `KetGiet(` trong `launcher.py`, `TRANG_THAI_KET_THUC`, `lenh_run` (đầu/cuối), `lenh_status`, `lenh_stop`, `packet_loop.py` (`k5` / `mien_p3:` / `_MIEN_RE`), và kiểm toán hai OID `ADR-0053`, `ADR-0055`.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows** (chỉ đọc), nên không tự đo lại kịch bản `SIGKILL` trên Linux (`launcher.py run ... -- sleep 120`, `status`, `stop`).
- Không chạy `launcher_test.py`, `chay_dot_bien()`, `t117`, `ruff`, `doctrine-scan` hay `packet_loop.py` (review đặc tả chỉ đọc, chưa có mã `T`).
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2175, comment #8217579896 (`xet_lai_cach_lam`), Issue #2159, comment #1967, và chưa fetch `origin/master` (chỉ kiểm `--first-parent HEAD`).
- Mã đã land của `E1b` (`wp2159`) chưa có trên mốc `c2bd2a89`, nên đối chiếu `M4` ↔ `B1–B3` dựa trên đặc tả đóng băng `wp2159-r1-frozen.md` và vẫn cần *Chốt trước khi cấp lease* trước khi cấp lease.

KET_LUAN: approve

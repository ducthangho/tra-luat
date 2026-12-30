# VERDICT — Review đặc tả wp2175 r2 (E2, lượt 2, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2175-r2.md` (sha256: `0296c1856c655d23f678c5e13d2b7bebe1c8537ce6e9e78564a2704c51271860`, 33.749 byte, đã kiểm khớp trước khi đọc)
- **Bản trước & verdict trước:** `wp2175-r1.md` (sha256: `35cf8d3314e4dd7eb90ace143781aaa14b2064eda345d3bac2fcc76768ac580d`), `VERDICT-luot1.md` (sha256: `ffeec9f5a8cced4bc7f94b85c41342ddca7dbcbbf03f1275c244117ddf1ff407`)
- **Đặc tả phụ thuộc:** `wp2159-r1-frozen.md` (sha256: `4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`, đã kiểm khớp)
- **Hồ sơ kế thừa đã đối chiếu:** `wp2149-r1.md` (`06b1ba8b…`), `VERDICT-wp2149-luot1.md` (`06342693…`), `VERDICT-wp2149-luot3.md` (`f6b88373…`)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0052`, `ADR-0053`, `ADR-0055`, `ADR-0060` (M1, M3, M9), `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` (Q2–Q6), `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §5, §8, §8.3, §12.
- **Lượt:** 2 (review đặc tả `r2`, chưa có mã `T`)

## Tóm tắt

`wp2175 r2` đủ điều kiện **`approve`** (**0 P0, 0 P1, 0 P2 mở trong phạm vi `wp2175 r2`**; chỉ còn **1 lớp P3** với **3 biểu hiện nhỏ** thuộc `F07`, cần xử lý hoặc miễn theo `ADR-0060` M1 trước khi đóng băng/merge):

- **F11 (`bo-sot-ca-va-neo-dot-bien-bi-pha`, P2) → `ĐÃ VÁ THẬT`:** cả hai điểm chắc chắn vỡ (`r1757_cach_ly`/`_R1757_BIEN` và `de_len_quyet_dinh_cua_stop`) cùng hai lưu ý neo (`luu_argv_nguyen_van`, `stop_de_len_luot_da_xong`) đều được xử lý rõ và thực hiện được trên mã `c2bd2a89`. Tự quét AST độc lập trọn bảng `DOT_BIEN` (667 mục), 5 bảng nối `R*_DOT_BIEN`, list comprehension `r2118_*`, `DOT_BIEN_HOOK` và `DOT_BIEN_HARNESS` không phát hiện thêm neo nào chắc chắn vỡ; ghi nhận bổ sung một số neo liền kề không vỡ (đáng chú ý nhất là `r387_cho_sau_doc_lai_stop` ở `launcher.py:3870`) để executor tránh chạm nhầm.
- **F04 (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`, P2) → `VÁ HỜ` (0 biểu hiện mở trong phạm vi `wp2175 r2`):** 4/5 biểu hiện và phần kiểm `song is True` khi thiếu `pid` đã vá thật. Riêng câu hỏi gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid` (biểu hiện 3a) được chuyển sang `E2b` cùng M3.1 của `r1`. Phép chia này **hợp lệ** theo `ADR-0053` và §12 (*Stable Slice*), nên **không chặn `wp2175 r2`**. Tuy nhiên theo nguyên văn `PROTOCOL_DA_PHIEN.md` §8.3 (*"chuyển biểu hiện ra ngoài scope không được tính là vá"*), F04 phải mang nhãn **`VÁ HỜ`** (không ghi `ĐÃ VÁ THẬT`) và phải được nhắc mang sang `hinh_dang_ke_thua` của `E2b`.
- **F07 (`mau-thuan-nho-cau-chu-va-bien-du-tran`, P3) → `VÁ HỜ` (3 biểu hiện P3 nhỏ):** toàn bộ 5 biểu hiện của lượt 1 đã được sửa, nhưng còn 3 điểm P3 nhỏ mới/tồn dư: (1) *Chia packet* (`wp2175-r2.md:100-103`) chưa nhắc mang `F04 (3a)` sang `E2b`; (2) M2 vế 5 (`wp2175-r2.md:162`) ghi `^linux:[0-9]+$` mà `re.match` trong Python nhận cả `"linux:123\n"` — nên dùng `re.fullmatch(r"linux:[0-9]+", ...)` hoặc `\Z`; (3) bảng neo vùng sửa bỏ sót ghi chú không vỡ cho `r387_cho_sau_doc_lai_stop` (`L3870`, dạng list cặp biến), `r1252_bo_dien_san_khoa` (`L3573`), `r1695_*` (`L3577-3579`), và ca `tu_choi=True` của A3 nên khẳng định thêm `giet_tron_ven is False`.
- **F02** và **F06** tiếp tục giữ đóng ở tầng thiết kế (kiểm lại trên mã `T`); `F01` chưa kích hoạt; `F05` ở `E2b`.
- **Đếm `ADR-0069` Q4:** `F04` và `F07` vào `wp2175` ở đếm 2 và đang ở đếm **3** sau lượt 1 (`xet_lai_cach_lam` đã dẫn comment #8217579896). Vì lượt 2 này kết luận **`approve`**, theo đúng `ADR-0069` Q4.1 (*"Một lớp xuất hiện ở một lượt khi lượt ấy có `ket_luan` khác `approve` và có ít nhất một finding của lớp"*), lượt này **không** tăng đếm `F04` hay `F07` lên **4** ở `wp2175`. (Nếu chủ kho không miễn P3 và mở `r3` sửa 3 điểm P3 của `F07`, `r3` vẫn nằm trong trần 3 revision đặc tả của Q2; lưu ý nếu sau này có lượt không `approve` mang `F04`/`F07` thì đó sẽ là lần **4**, sát dừng cứng lần 5.)

## ĐỐI CHIẾU LƯỢT TRƯỚC

### Đánh giá phép chia nhánh `stop` thiếu `pid` sang E2b (`ADR-0053`, §12 và §8.3)

1. **Có hợp lệ theo `ADR-0053` và §12 (*Stable Slice*) không?** — **CÓ.**
   - `ADR-0053`: sau khi thêm các chốt lượt 1, phạm vi `r1` + chốt mới chạm ~447/450 dòng thêm (rất sát trần `sensitive`). Cắt đúng cặp M3.1 + ca/đột biến (phương án dự phòng đã nêu sẵn ở `wp2175-r1.md:272`) đưa ước lượng về **405/450** (biên dư ~45 dòng), không nén mã, không bớt ca của phần giữ lại.
   - `PROTOCOL_DA_PHIEN.md` §12: `wp2175` vẫn hữu ích độc lập (`status` phân biệt lượt đang chạy với lượt mất launcher; `stop` ghi `mo_coi` cho lượt đã có `pid`, đúng kịch bản `SIGKILL` đã đo ở *Hiện trạng*). Hành vi trên lượt thiếu `pid` không hồi quy: giữ nguyên `Chan(MA_THAM_SO, "so khong co pid")` cho cả ba giá trị `launcher_song` (`True`, `False`, `None`), và A3 kiểm đủ cả ba.
2. **Có biểu hiện F04 nào bị "đóng" chỉ nhờ chuyển ra ngoài phạm vi mà đáng lẽ phải tính `VÁ HỜ` không?** — **CÓ.**
   - Nửa **3a** của F04 lượt 1 (*hành vi và ca gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) **không** được giải quyết trong `r2`; nó biến mất khỏi `wp2175` chỉ vì M3.1 chuyển sang `E2b`.
   - Theo nguyên văn `PROTOCOL_DA_PHIEN.md` §8.3 (*"Thiếu quan sát, cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá"*), và nhất quán với cách `VERDICT-wp2149-luot3.md` xử lý `F01`, nhãn của **F04** bắt buộc là **`VÁ HỜ`** (giữ nguyên trong lịch sử, chuyển sang `E2b`), **không** ghi `ĐÃ VÁ THẬT`. Việc chuyển ra ngoài phạm vi không chặn `wp2175 r2`, nhưng `E2b` phải ghi nhận `F04 (3a)` trong `hinh_dang_ke_thua` (thiếu dòng nhắc này ở *Chia packet* được ghi là P3 ở `F07`).

### Đối chiếu từng finding lượt 1

| ID | `class_slug` | Mức r1 | Nhãn r2 | Đối chiếu từng biểu hiện và bằng chứng tự đo trên `wp2175-r2.md` và mã `c2bd2a89` |
|---|---|---|---|---|
| F11 | `bo-sot-ca-va-neo-dot-bien-bi-pha` | P2 | **ĐÃ VÁ THẬT** | **2/2 biểu hiện + 2/2 lưu ý neo đều đã vá thật:** (1) `r1757_cach_ly` (`launcher_test.py:9421, 9747-9748`): bảng *Ca cũ và neo đột biến* (`wp2175-r2.md:223`) yêu cầu thêm đúng `launcher_pid`, `launcher_khoa_danh_tinh` vào `_R1757_BIEN` (giữ nguyên `launcher_may` và mọi khẳng định cách ly) và chạy trong bộ tập trung; (2) `de_len_quyet_dinh_cua_stop` (`launcher_test.py:19971-19973` / `launcher.py:3871`): M4 (`wp2175-r2.md:203`) yêu cầu sửa neo cùng commit với mã, giữ `t50` và thêm ca giữ `mo_coi` của A4; (3) `luu_argv_nguyen_van` (`launcher_test.py:20009` / `launcher.py:3569`): có dòng bảng + luật giữ nguyên dòng; (4) `stop_de_len_luot_da_xong` (`launcher_test.py:20335-20336` / `launcher.py:4037-4038`): có dòng bảng + luật không chèn dòng giữa `_giet_cay` và `if`. Quét AST độc lập trọn kho không tìm thấy thêm neo nào chắc chắn vỡ. |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | **VÁ HỜ** *(0 mở trong phạm vi r2; 1 chuyển E2b)* | **4,5/5 vá thật; 0,5 chuyển E2b:** (1) M2 vế 3 (`launcher_may` `""`/`123`, `platform.node()` `""`): **đã vá** bằng 2 dòng mới ở bảng A2 (`wp2175-r2.md:261-262`) + đột biến bỏ kiểm khác rỗng (`L278`); (2) M2 vế 6 `IndexError`: **đã vá** bằng dòng `nội dung cụt` `"123 (sh) R"` (`wp2175-r2.md:268`); (3) thiếu `pid`: phần **3b** (`song is True`) **đã vá** (`wp2175-r2.md:290`, kiểm cả `True`, `False`, `None`); phần **3a** (*gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) **chuyển sang E2b** cùng M3.1 → theo §8.3 không tính là đã vá; (4) `tu_choi=True` rc 10 khi `song is False` + đột biến `song is not None`: **đã vá** (`wp2175-r2.md:190, 293, 299`); (5) nhánh B3 của E1b: **đã vá** bằng ca và đột biến có điều kiện ở A4 (`wp2175-r2.md:205, 305-306`). |
| F07 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | **VÁ HỜ** *(còn 3 P3 nhỏ)* | **5/5 biểu hiện r1 đã sửa:** (1) ước lượng lại `74 + 331 = 405/450` (biên dư ~45 dòng, đã tách M3.1); (2) nói rõ Python `3.12` cho test tập trung/đột biến và `python3` container (`3.13.18` lúc soạn) cho A4 (`wp2175-r2.md:209-211`); (3) `chua_do_duoc` về trùng hostname đã thêm `status` báo `true`/`false` thay cho `null` (`wp2175-r2.md:384-385`); (4) `luat_dung` đã thêm `ADR-0052`, `ADR-0069 Q5, Q6` (`wp2175-r2.md:374-375`); (5) M3 đã dùng `so.get("trang_thai")` (`wp2175-r2.md:184`) và M2 đã thêm vế 5 `^linux:[0-9]+$` (`wp2175-r2.md:162`). **Tồn dư / phát sinh 3 điểm P3 nhỏ** chi tiết ở Finding 2 bên dưới (`Chia packet` thiếu nhắc `F04 (3a)`; `re.match` + `$` nhận `\n` cuối; thiếu ghi chú neo không vỡ như `r387_cho_sau_doc_lai_stop` / `r1252_bo_dien_san_khoa` / `r1695_*` và khẳng định `giet_tron_ven is False` ở A3). |

### Tín hiệu hội tụ (§12, `ADR-0069` Q4)

- `U` (cuối lượt 1) = **3** lớp mở (`F11`, `F04`, `F07`).
- `F` (đóng `ĐÃ VÁ THẬT` ở lượt 2) = **1** lớp (`F11`).
- `|F|/|U|` = **1/3 (33,3%)** (chỉ tính chuyển tiếp 1→2; **chưa** phải hai chuyển tiếp liên tiếp `< 50%`, và `r2` đã hết P0/P1/P2 mở nên đạt `approve`).

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái | Đếm `ADR-0069` |
|---|---:|---:|---|---|---|
| `bo-sot-ca-va-neo-dot-bien-bi-pha` | P2 | 0 | `nghiem_thu` (`L219-236`), M1–M4 | đóng (`ĐÃ VÁ THẬT`, F11) | 1 (lượt 1; không tăng vì đã đóng) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 0 *(trong r2)*; 1 *(chuyển E2b)* | *Chia packet* (`L95-103`), M3.1 (`L186-187`), A2–A4 (`L251-306`) | `VÁ HỜ` — không mở trong phạm vi `wp2175 r2` (phần 3a chuyển `E2b`, F04) | **3** (`wp2149`→2, `wp2175` lượt 1→3; lượt 2 `approve` không tăng lên 4 theo Q4.1; nếu xuất hiện ở lượt không `approve` tiếp theo sẽ là lần **4**) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 3 | *Chia packet* (`L100-103`), M2 vế 5 (`L162`), bảng neo (`L219-231`), A3 (`L293`) | mở — chỉ P3 (`VÁ HỜ`, F07; cần đóng/miễn theo `ADR-0060` M1) | **3** (`wp2149`→2, `wp2175` lượt 1→3; lượt 2 `approve` không tăng lên 4 theo Q4.1; nếu xuất hiện ở lượt không `approve` tiếp theo sẽ là lần **4**) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | 0 | M2 (`L154-175`), A2 (`L251-279`) | đóng ở tầng thiết kế (F02 kế thừa; kiểm lại trên mã `T`) | 2 (kế thừa, không tái xuất) |
| `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | 0 | M1 (`L145`), M2 (`L160`), `chua_do_duoc` (`L382-385`) | đóng ở tầng thiết kế (F06 kế thừa; kiểm lại trên mã `T`) | 2 (kế thừa, không tái xuất) |
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 0 | Chốt đối chiếu E1b (`L60-72`) | không kích hoạt (F01) | 2 (kế thừa, chưa kích hoạt) |
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | 0 | *Chia packet* (`L95-103`), `ngoai_pham_vi` (`L333`) | chuyển E2b (F05 kế thừa; ngoài phạm vi `wp2175`) | 2 (kế thừa sang E2b) |

Tổng **trong phạm vi `wp2175 r2`**: **0 P0, 0 P1, 0 P2 mở**, **1 lớp P3 mở** (`F07`, 3 biểu hiện nhỏ); **1 lớp đóng `ĐÃ VÁ THẬT`** (`F11`); **1 lớp `VÁ HỜ` do chuyển `3a` sang `E2b`** (`F04`, 0 biểu hiện mở trong `r2`); `F02`/`F06` giữ đóng ở tầng thiết kế; `F01` chưa kích hoạt; `F05` ở `E2b`.

## Chi tiết từng finding còn mở / cần lưu ý

### 1. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (`VÁ HỜ`, F04, 0 mở trong phạm vi `r2`, 1 chuyển `E2b`)

- **Vị trí:** *Chia packet* (`wp2175-r2.md:95-103`), M3.1 (`wp2175-r2.md:186-187`), A3 (`wp2175-r2.md:290`).
- **Bằng chứng tự đo trên `wp2175-r2.md` và `launcher.py` (`c2bd2a89`):**
  - M3.1 được rút về đúng hành vi cũ: `if not pid: raise Chan(MA_THAM_SO, "so khong co pid")` (`launcher.py:4022-4023`), với cả ba giá trị `launcher_song` (`True`, `False`, `None`). Không còn trường hợp lượt `mo_coi` thiếu `pid` được tạo ra trong `wp2175`.
  - Biểu hiện **3a** của lượt 1 (*gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) đã được ghi nhận chuyển sang `E2b` ở *Chia packet* (`wp2175-r2.md:101-103`: *"(kèm hành vi khi gọi `stop` lần hai trên lượt ấy)"*).
- **Kết luận cho `wp2175 r2`:** không có biểu hiện mở trong phạm vi `wp2175 r2`, không chặn `approve`. Giữ nhãn `VÁ HỜ` theo đúng §8.3 và mang lịch sử `F04` sang `E2b` khi mở Issue `E2b`.

### 2. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (`VÁ HỜ`, F07, 3 biểu hiện P3 nhỏ)

- **Vị trí:** *Chia packet* (`wp2175-r2.md:100-103`), M2 vế 5 (`wp2175-r2.md:162`), bảng neo vùng sửa (`wp2175-r2.md:219-231`), A3 (`wp2175-r2.md:293`).
- **Bằng chứng tự đo:**
  1. **Thiếu nhắc mang `F04 (3a)` sang `E2b` ở *Chia packet* (`wp2175-r2.md:102-103`):** câu *"E2b mang F05 và mục `nhip_loi` của F07 ở đếm 2."* chưa nhắc `F04` (phần biểu hiện 3a — gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid` — vừa chuyển từ `E2` sang `E2b`). Theo `ADR-0069` Q3, khi mở Issue `E2b` cần đưa `F04` vào `hinh_dang_ke_thua` ở đếm 2.
  2. **M2 vế 5 (`wp2175-r2.md:162`) — `$` vs `\Z` trong regex Python:** đặc tả viết `^linux:[0-9]+$`. Trong Python, `re.match(r"^linux:[0-9]+$", "linux:123\n")` trả **khớp**, khiến chuỗi lỗi có `\n` cuối lọt qua vế 5 xuống vế 6 và trả `False` (do `f"linux:{starttime}" != "linux:123\n"`) thay vì `None`. (Cùng mức P3 như mục `"win:123"` của lượt 1.) Cách sửa một dòng: dùng `re.fullmatch(r"linux:[0-9]+", ...)` (hoặc `^linux:[0-9]+\Z`).
  3. **Ghi chú nhỏ về neo không vỡ liền kề và khẳng định `giet_tron_ven` ở A3:**
     - Quét AST độc lập trọn 667 mục `DOT_BIEN` + 5 bảng `R*_DOT_BIEN` + list comprehension `r2118_*` + `DOT_BIEN_HOOK` + `DOT_BIEN_HARNESS` cho thấy bảng *Ca cũ và neo đột biến chạm vùng sửa* (`wp2175-r2.md:221-231`) sót ghi chú các neo **không vỡ** (an toàn nếu chỉ chèn/sửa đúng chỗ M1/M4 chỉ định):
       - **`r387_cho_sau_doc_lai_stop`** (`launcher_test.py:18950`) — viết dạng **list hai cặp biến** `[(_R387_KHOI_CHO, ""), (_R387_DONG_DOC_SO, _R387_DONG_DOC_SO + _R387_KHOI_CHO)]`, trong đó `_R387_DONG_DOC_SO = "    so_moi = _doc_so(thu_muc) or {}\n"` neo đúng **`launcher.py:3870`** (ngay sát trên dòng `3871` của M4). Đây đúng là dạng neo không phải cặp chuỗi trần mà bộ quét của `r2` không bắt được.
       - **`r1252_bo_dien_san_khoa`** (`launcher_test.py:19055`, neo `launcher.py:3573`), **`r1695_luon_ghi_khoa`** (`L18841`, `launcher.py:3577`), **`r1695_bo_dien_khoa`** (`L18842`, `launcher.py:3578-3579`), **`r1695_duong_dan_tuong_doi` / `r1695_thu_muc_khac` / `r1695_tep_trong_workspace`** (`L18807, 18808, 18851`, `launcher.py:3579`) — nằm trong đoạn dựng `ban_ghi` đầu của `lenh_run`.
       - Ngoài ra, ở `lenh_run` sau dòng `3884` (ngoài đoạn M4 sửa) còn `r1252_de_trang_thai` (`L3885`), `r387_ngat_khi_doi_bi_nuot` / `r387_ngat_che_ket_qua_chup` (`L3893`), `r1906_de_ma_da_hong` (`L3964`), `r1906_nuot_ma_18` (`L3965`), `r2118_them_khoa` / `r2118_ky_gia` / `r2118_stop` (`L3966`).
     - A3 (`wp2175-r2.md:293`): ca vá `_giet_cay` trả `tu_choi=True` ghi `mo_coi`, `ly_do_dung` chứa mô tả từ chối, rc 10; nên kiểm thêm `giet_tron_ven is False` cho đồng bộ với dòng `chưa trọn vẹn` ngay phía trên.
- **Lưu ý `ADR-0060` M1:** trước khi đóng băng đặc tả (nếu áp M1 nghiêm ngặt cho đặc tả như PR mã), 3 điểm P3 nhỏ này cần chủ kho miễn neo SHA `wp2175-r2.md` hoặc sửa gọn trong `r3` (vẫn nằm trong trần 3 revision đặc tả của `ADR-0069` Q2).

## Trả lời 5 câu hỏi bắt buộc cho r2

1. **Bảng *Ca cũ và neo đột biến chạm vùng sửa* có đủ và đúng không; luật "không sửa dòng neo" có thực hiện được với M1–M4 không?**
   - **Đúng và đủ cho mọi neo chắc chắn vỡ** (không sót neo nào vỡ trên `c2bd2a89`). Bảng có 9 dòng = 1 ca (`r1757_cach_ly`) + 8 đột biến, khớp câu *"tám đột biến trong bảng trên"* ở `wp2175-r2.md:233`. Quét AST độc lập phát hiện thêm một số neo liền kề **không vỡ** (nhất là `r387_cho_sau_doc_lai_stop` ở `L3870`, `r1252_bo_dien_san_khoa` ở `L3573`, `r1695_*` ở `L3577-3579`), đã ghi ở Finding 2 mục 3.
   - **Cả 3 luật giữ/sửa neo đều thực hiện được:**
     - **M3 nối `| {"mo_coi"}` vào `TRANG_THAI_KET_THUC` (`launcher.py:378-379`):** nối sau `| {"trust_tam_chua_go"}` (trước chú thích `#`) giữ nguyên chuỗi `',\n                       "ghi_workspace", "khong_do_duoc_workspace"}'`. Khi đột biến `r1252_bo_dang_ky_trang_thai` chạy, mã sau đột biến vẫn là Python hợp lệ và bỏ đúng hai trạng thái `ghi_workspace`/`khong_do_duoc_workspace`.
     - **M2 thêm khoá trước dòng in (`launcher.py:3991`):** gán lại `so = {**so, "launcher_song": _launcher_song(so)}` khi `so.get("trang_thai") == "dang_chay"` trước dòng `        _in_an_toan(_json_an_toan(so, indent=2))` giữ nguyên neo `r1252_status_khong_an_toan` và vẫn bảo toàn byte surrogate.
     - **M4 sửa neo `de_len_quyet_dinh_cua_stop` (`launcher.py:3871`):** đổi `    if so_moi.get("trang_thai") == "da_dung":` thành `    if so_moi.get("trang_thai") in ("da_dung", "mo_coi"):`, gán `ban_ghi["trang_thai"] = so_moi["trang_thai"]`, và sửa neo đột biến cùng commit thành `('    if so_moi.get("trang_thai") in ("da_dung", "mo_coi"):', '    if False:')` với ca đích gồm `t50_stop_roi_runner_KHONG_duoc_de_len_so` và ca giữ `mo_coi` của A4. Dòng `3870` (`so_moi = _doc_so(thu_muc) or {}`) không đổi nên `r387_cho_sau_doc_lai_stop` vẫn khớp đúng một chỗ.
     - **M3 `stop_de_len_luot_da_xong` (`launcher.py:4037-4038`):** tính `song` trước dòng `4037` (hoặc ngay trong nhánh `else:` sau dòng `4041`, vì M3.1 và M3.2 không dùng `song`) đều giữ hai dòng `4037–4038` liền nhau.
2. **M2 sau khi thêm vế 5 (`^linux:[0-9]+$`) và các dòng bảng A2 mới: còn đường nào ép KHÔNG ĐO ĐƯỢC thành `True`/`False`?**
   - **Chỉ còn một chi tiết regex nhỏ ở vế 5** (P3, Finding 2 mục 2): trong Python, `re.match(r"^linux:[0-9]+$", "linux:123\n")` khớp vì `$` nhận `\n` cuối, để chuỗi lỗi rơi xuống vế 6 trả `False` thay vì `None`. Dùng `re.fullmatch(r"linux:[0-9]+", ...)` (hoặc `\Z`) là khép kín.
   - Mọi vế khác (1 `type(x) is int and 0 < x < 2**31`; 2 `str` khác rỗng; 3 `launcher_may` khác rỗng, khớp `platform.node()`, `platform.node()` khác rỗng; 4 `Linux`; 6 đọc `/proc/<pid>/stat` đúng 1 lần `latin-1`, `FileNotFoundError`/`ProcessLookupError` hỏi `os.kill(pid, 0)` đúng 1 lần, bắt `ValueError`/`IndexError`, kiểm `Z`, so `f"linux:{starttime}"` cùng lần đọc) đều kín, không ép KHÔNG ĐO ĐƯỢC thành `True`/`False`.
3. **M3 sau khi bỏ nhánh thiếu `pid`: ca từ chối giết (`tu_choi`, rc 10) khi launcher đã chết, đột biến `song is not None` — đúng và đủ chưa? Có mâu thuẫn với mã `lenh_stop` hay ca cũ nào?**
   - **Đúng và đủ, khớp hoàn toàn `lenh_stop` (`launcher.py:4013-4050`) và `KetGiet` (`launcher.py:943-953`).** Khi `ket.tu_choi` là `True`, `KetGiet(False, False, ..., tu_choi=True)` có `tron_ven == False`, nhánh `else:` hiện có vẫn ghi sổ rồi dòng `4050` trả `MA_DANH_TINH` (10) — M3.3 chỉ đổi nhãn thành `mo_coi` và tiền tố `ly_do_dung` khi `song is False`. Đột biến `song is not None` bị bắt bởi ca launcher còn sống (`True`), tách biệt với đột biến `ghi mo_coi khi launcher_song là None` bị bắt bởi ca sổ cũ (`None`). Không có mâu thuẫn với `t31`, `t32`, `t33`, `t50`, `t69`, `r1252_stop_giu_trang_thai_ket_thuc`, `r387_m1_stop_trong_luc_cho_khong_bi_de`, `r1252_status_va_chu_ky_byte_la`, `r1757_cach_ly` hay `r2118_*` (`_r2118_run`). (Lưu ý nhỏ A3 nên kiểm thêm `giet_tron_ven is False` ở ca `tu_choi=True`.)
4. **Số đột biến (22, tối đa 28 kể cả phần có điều kiện) và ước lượng ~405/450: khớp danh sách và hợp lý chưa?**
   - **Khớp chính xác:** A1 = `5`, A2 = `11`, A3 = `5`, A4 = `1` → **`22`**; cộng tối đa `5` (canh các vế dừng 1–5 của M2; thực tế vế 3 và vế 5 đã có sẵn trong 11 mục của A2 nên nhiều nhất chỉ thêm 3–4) + `1` có điều kiện cho B3 → tối đa **`28`**.
   - **Bảng kích thước cộng khớp chính xác:** `launcher.py` = `33 + 8 + 10 + 18 + 5 = 74`; `launcher_test.py` = `50 + 30 + 75 + 60 + 30 + 2 + 84 = 331`; tổng = **`405/450`** (biên dư **~45 dòng**). Hợp lý và khả thi (dù biên khá sát, đã có sẵn phương án chia cặp M4 + A4 sang E2b nếu đo `numstat` vượt trần).
5. **Phần còn lại (Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`, chốt đối chiếu E1b): còn thiếu, sai hay mâu thuẫn?**
   - `review_class: sensitive` — đúng (`_tinh_lop_tu_write_set` xác nhận).
   - `ADR-0060` M3 theo đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước bước miễn tài liệu — đúng.
   - Hai dòng `mien_cong:` (`K6,K7`, `D2`) — khớp `_MIEN_RE` (`packet_loop.py`), dùng `\u2014`, giữ `owner_waived` và kiểm tay M8 theo `ADR-0073` — đúng.
   - `pham_vi_e` (`E4` không, `E5` có), `luat_dung` (đã đủ `ADR-0052`, `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0067 E1–E5`, `ADR-0068 Q1`, `ADR-0069 Q2–Q6`, `ADR-0072`, `ADR-0073`), `chua_do_duoc` (đã đủ trùng hostname cho cả `status` lẫn `stop`), và chốt đối chiếu E1b (3 bước, có ca + đột biến có điều kiện cho B3) — **đều đúng và rõ**. Điểm sót nhỏ duy nhất là *Chia packet* chưa nhắc mang `F04 (3a)` sang `E2b` (đã ghi ở Finding 2 mục 1).

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 kiểm bằng Python `hashlib` trước khi đọc: `wp2175-r2.md` (`0296c1856c655d23f678c5e13d2b7bebe1c8537ce6e9e78564a2704c51271860`), `wp2175-r1.md` (`35cf8d3314e4dd7eb90ace143781aaa14b2064eda345d3bac2fcc76768ac580d`), `wp2159-r1-frozen.md` (`4f78afa22b469f64243bfb8375084833ae12bb9ef6cd4682005ab870cc494c9e`), `wp2149-r1.md`, `VERDICT-wp2149-luot1.md`, `VERDICT-wp2149-luot3.md` đều khớp.
- `git rev-parse HEAD` đúng `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`; worktree sạch (`git status --short` rỗng).
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả đúng `sensitive`.
- Hai OID `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `git cat-file` (`at=0`, `parent=128`) và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` đúng mẫu Q1.
- Cả hai dòng `mien_cong:` (`K6,K7` và `D2`) dùng `\u2014` (`—`) và khớp `_MIEN_RE` (`re.compile(r"mien_cong: ([0-9a-f]{40}) (\S+) \u2014 (.*\S.*)\Z")`) cùng tập mã `MIEN_MA_K`/`MIEN_MA_D` trong `.claude/dev/packet_loop.py`.
- Đã kiểm `KetGiet.tron_ven` (`launcher.py:952-953`), `lenh_status` (`L3982-4010`), `lenh_stop` (`L4013-4050`), `TRANG_THAI_KET_THUC` (`L378-379`), `lenh_run` đầu/cuối (`L3563-3591`, `L3865-3979`), `ky_ban_ghi_luot` (`L108-119`), `t117` (`launcher_test.py:4139-4191`), `r1757_cach_ly` (`L9706-9757`), `r1252_stop_giu_trang_thai_ket_thuc` (`L16761-16779`), `r1252_status_va_chu_ky_byte_la` (`L16912-16934`), `r387_m1_stop_trong_luc_cho_khong_bi_de` (`L18097-18116`), `t31`, `t32`, `t33`, `t50`, `t69`, và quét AST toàn bộ bảng `DOT_BIEN` (667 mục) + 5 bảng `R*_DOT_BIEN` + `r2118_*` + `DOT_BIEN_HOOK` + `DOT_BIEN_HARNESS`.
- Tất cả 9 dòng bảng *Ca cũ và neo đột biến chạm vùng sửa* khớp chính xác với dòng mã/test trong kho; 43 cặp neo nằm trong 7 vùng theo dõi đều được kiểm từng mục.
- Diff đầy đủ `wp2175-r1.md` → `wp2175-r2.md` khớp đúng mô tả ở mục *Lịch sử revision*, không có sửa ngầm ngoài phạm vi.

## Phần chỉ đọc / không chạy được

- Môi trường review chạy trên **Windows** (chỉ đọc), nên không tự đo lại bảng `SIGKILL` trên Linux (`launcher.py run ... -- sleep 120`, `status`, `stop`).
- Không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py` (review đặc tả chỉ đọc, chưa có mã `T`).
- Không có mạng / GitHub API: chưa đọc trực tiếp Issue #2175, comment #8217579896 (`xet_lai_cach_lam`), Issue #2159, comment #1967, và chưa fetch `origin/master` để kiểm `--first-parent origin/master` (mới kiểm `--first-parent HEAD`).
- Chưa có mã `E1b` đã land trên `c2bd2a89`, nên quan hệ M4 ↔ B1–B3 đối chiếu với `wp2159-r1-frozen.md` và vẫn phụ thuộc *Chốt trước khi cấp lease*.

KET_LUAN: approve

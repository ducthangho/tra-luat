# VERDICT — Review đặc tả wp2149 r3 (lượt 3, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2149-r3.md` (sha256: `a060a5634519a39a9208afac8566e01f5c56ebaeeee9e1c5d4ae5fc53b4e5f2c`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `82cec991191d436ff5d2133abd31df8851af2cf5` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0053`, `ADR-0055`, `ADR-0060`, `ADR-0067`, `ADR-0068` (`INV-12`), `ADR-0069` Q2–Q4 & Q6, `ADR-0072`, `ADR-0073`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 3 (review đặc tả `r3`, chưa có mã `T`; so với `wp2149-r2.md` sha256 `061d6837717e2d8b8e98d9864caeb6dcc691a900a12c52c0d7121818606cb922`, `VERDICT-luot2.md` và `VERDICT-luot1.md`)

## Tóm tắt

Hướng *xét lại cách làm* của `wp2149-r3` — bỏ hợp đồng kết quả riêng (`128 + n`, chuỗi `(SIGTERM)`) và bỏ lớp chắn ngoài, đưa `SIGTERM`/`SIGHUP` đi đúng đường `SIGINT` sẵn có — là **quyết định kiến trúc đúng**. Nhờ vậy, hai lớp của lượt 2 đóng hẳn: **F08** (`hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan`, P1) được triệt tiêu tận gốc (`ĐÃ VÁ THẬT`), và **F09** (`bien-cai-dat-tin-hieu-va-ho-so-chua-ghi-ro`, P3) đã vá đủ cả 4 mục con (`ĐÃ VÁ THẬT`). Số đo lưu trữ (**F03**), phân loại Windows `required` theo đúng thứ tự `ADR-0060` M3, hai dòng `mien_cong:`, `review_class: sensitive`, hai OID `ADR-0053`/`ADR-0055`, `pham_vi_e` và cơ chế `chay_dot_bien()` + `patch.dict` theo khuôn `r1079` đều khớp mã.

Tuy nhiên, **`wp2149-r3` chưa đủ điều kiện approve** (`approve` đòi 0 P0, P1, P2 mở trong phạm vi `r3`). Còn **1 lớp P1** và **1 lớp P2** mở trong phạm vi `r3` (cùng 1 lớp P3; 3 lớp M2–M4 đã cắt sang E2 giữ nhãn `CHƯA VÁ`, không chặn `r3`):

1. **P1 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` (`VÁ HỜ`, F01):**
   - Các khoảng hở ngoài bốn khối `except KeyboardInterrupt` và `tam.chot()` thật sự là lỗi sẵn có của `SIGINT` trên `82cec991`, nên tách ra packet riêng là hợp lý về phạm vi, nhưng theo `PROTOCOL_DA_PHIEN.md` §8.3 *"chuyển biểu hiện ra ngoài scope không được tính là vá"*.
   - **Ngay trong cơ chế của r3** vẫn còn đường gãy đối xứng với r2: khi **`SIGINT` tới trước** (vào một trong bốn khối `except KeyboardInterrupt`), vì r3 không cài `SIGINT` và không đặt cờ `da_ngat` trong bốn khối `except`, nên nếu **`SIGTERM`/`SIGHUP` tới sau** trong lúc `_giet_cay`, `chup_sau`, `_cho_cay_chet_truoc_bam`, `tam.go()` hoặc `_ghi_so` cuối, trình xử lý nhầm nó là *lần gọi đầu tiên* và ném `KeyboardInterrupt()` cắt ngang dọn dẹp (con mồ côi / `dang_chay`), hoặc nếu bị `chup_sau`/`_cho_cay_chet_truoc_bam` bắt lại thì **ghi sai `tin_hieu_nhan: "SIGTERM"`** cho lượt bị ngắt bởi `SIGINT` (trái M2).
   - Ngoài ra, `ngoai_pham_vi` liệt kê sót hai khoảng hở có thật (`L3591–3607` và `L3801–3813` — `finally:` của `p.wait`, có thể chờ tới 15s) và câu *"Mã thoát của `run` không đổi. SIGTERM và SIGHUP nay cho 130..."* bỏ sót việc ở các khoảng hở ngoài bốn khối, `KeyboardInterrupt` không được bắt làm đổi mã thoát so với mặc định 143/129.
2. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` (`VÁ HỜ`, F04):** đã sửa hết 5 điểm cụ thể của lượt 2, nhưng quét trọn lớp trên chính các chốt mới của M1/M2 trong `r3` còn sót: (a) A3 chỉ gửi lặp `SIGTERM`→`SIGTERM`, không kiểm tín hiệu chéo `SIGTERM`→`SIGHUP` dù M1 dòng 74 nêu rõ; (b) A4 không kiểm trường hợp `getsignal` trả một callable Python khác (nên cài kiểu danh sách cấm `not in (SIG_IGN, None)` thay vì `is signal.SIG_DFL` sống sót qua mọi ca và đột biến); (c) A4 chưa khẳng định in 1 dòng stderr và giữ nguyên `rc` khi lần trả đầu ném lỗi; (d) A2 chưa chốt `chup_truoc` kiểm/đột biến `tin_hieu_nhan` (nếu ghi ở hai nơi).
3. **P3 — `mau-thuan-nho-cau-chu-va-bien-du-tran` (`VÁ HỜ`, F07):** ước lượng `220` dòng test hơi thấp so với 17 đột biến + đủ ca A1–A4 (~285–380 dòng test, tổng ~320–430/450 — vẫn khả năng dưới trần nhưng biên dư hẹp hơn mức *"một khoảng rộng"* mà r3 nêu); vài câu chữ lệch nhỏ (`"Mỗi danh sách"` cho `tin_hieu_khong_cai` là chuỗi; M2 vs A2 `r387(h2)` về `tin_hieu_nhan`); mục `nhip_loi` vẫn ở E2.

**Cảnh báo điều phối theo `ADR-0069`:** tỷ lệ hội tụ `|F|/|U|` là **1/7 (14,3%)** ở lượt 1→2 và **2/8 (25,0%)** ở lượt 2→3 (chỉ tính phạm vi trong packet: **25,0%** rồi **40,0%**). Cả hai chuyển tiếp liên tiếp đều **< 50%**, đồng thời `r3` là revision **3/3** theo `ADR-0069` Q2 và `F01`/`F04`/`F07` đều xuất hiện lần thứ **3**. Theo `ADR-0069` Q3 và Q4 mục 4 (dừng cứng), **không mở `r4` cùng phạm vi và không `nang_tran`**: phiên điều phối cần **tách** sang `packet_id` mới (`Q3` mục 2) mang `F01`, `F04`, `F07` vào `hinh_dang_ke_thua` (cùng bản ghi `xet_lai_cach_lam` neo lượt 3 theo Q4 mục 2 / Q6).

## ĐỐI CHIẾU LƯỢT TRƯỚC

### Đánh giá tính hợp lệ của việc thu hẹp F01 và loại F08 theo `PROTOCOL_DA_PHIEN.md` §8.3

Nguyên văn `PROTOCOL_DA_PHIEN.md` §8.3:
> *"Từ lượt sau, bảng đối chiếu vẫn phân từng finding trước theo bốn nhãn ở §8; lớp chỉ được ghi **ĐÃ VÁ THẬT** khi mọi biểu hiện thuộc phạm vi được kiểm độc lập đã đóng, không còn biểu hiện cùng cơ chế do bản vá sinh ra và không còn phần phải đo để đóng lớp. **Thiếu quan sát, cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá.**"*

1. **Đối với F08 (`hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan`): HỢP LỆ — là vá tận gốc, không phải đẩy lỗi ra ngoài scope.**
   Cả ba biểu hiện của F08 ở lượt 2 đều chỉ tồn tại vì `r2` dựng hợp đồng `128 + n` riêng và lớp chắn ngoài (ghi đè `da_dung`/`qua_han` trong lớp chắn ngoài; mâu thuẫn với `r387(h2)` `ghi_workspace`; tự mâu thuẫn dòng 101 vs 111 của `r2`). `r3` xoá bỏ hẳn cả hợp đồng riêng lẫn lớp chắn ngoài thông qua `xet_lai_cach_lam`, đưa `SIGTERM`/`SIGHUP` về đúng đường `SIGINT` sẵn có và kiểm lại `r387(h2)` (`ghi_workspace`, `MA_GHI_WORKSPACE`) trong A2. Không biểu hiện nào của F08 bị đẩy sang `ngoai_pham_vi`; cả ba đều bị triệt tiêu hoàn toàn → **`ĐÃ VÁ THẬT`**.

2. **Đối với F01 (`m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`): tách phạm vi là hợp lý về kỹ thuật, NHƯNG không được tính là `ĐÃ VÁ THẬT`.**
   - Đối chiếu `.claude/dev/launcher.py` tại `82cec991`: `lenh_run` chỉ có đúng bốn khối `except KeyboardInterrupt` (`L3667` `chup_truoc`, `L3797` `p.wait`, `L3837` `chup_sau`, `L3864` `_cho_cay_chet_truoc_bam`). Các khoảng hở `L3591–3665`, `L3666–3777` (gồm `_phong` `L3716`), `L3801–3813` (`finally:` của `p.wait`), `L3869–3967` (chốt sổ cuối gồm `tam.go()` `L3963` và `_ghi_so` `L3967`), và `tam.chot()` (`L2132`) **đều là lỗi sẵn có của `SIGINT`**, không do `r3` tạo ra. Xét trạng thái sổ và con mồ côi, `r3` không làm chúng tệ hơn so với hành động mặc định cũ của `SIGTERM`/`SIGHUP` (vốn đã giết tiến trình ngay, để lại `dang_chay` và con sống).
   - **Tuy vậy**, theo đúng câu chữ §8.3, việc chuyển các khoảng hở đã nằm trong F01 (r1/r2) sang `ngoai_pham_vi` **không được tính là vá**, nên lịch sử chúng vẫn phải gắn với F01 cho packet kế nhiệm giải quyết khoảng hở `SIGINT`.
   - **Quan trọng hơn**, kể cả chỉ xét câu hỏi thu hẹp của `r3` (*"SIGTERM và SIGHUP có đi đúng đường SIGINT không"*), cơ chế của `r3` **vẫn còn gãy ở trường hợp `SIGINT` tới trước rồi `SIGTERM`/`SIGHUP` tới sau trong lúc dọn dẹp** (chi tiết ở Finding 1), và mô tả `ngoai_pham_vi` còn sót `L3591–3607`, `L3801–3813` cùng thay đổi mã thoát ở khoảng hở. Do đó F01 phải nhận nhãn **`VÁ HỜ`**.

### Bảng đối chiếu 8 lớp còn mở cuối lượt 2 (kèm F03 đã đóng từ lượt 2)

| ID | `class_slug` | Mức r2 | Nhãn r3 | Bằng chứng tự đo trên `wp2149-r3.md` và mã `82cec991` |
|---|---|---|---|---|
| F01 | `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | **VÁ HỜ** | Đã bỏ lớp chắn ngoài và chặn tái nhập cho `SIGTERM`/`SIGHUP` lặp sau `SIGTERM`/`SIGHUP` đầu, kèm điều kiện cài/trả đầy đủ (`wp2149-r3.md:63-75`). Nhưng: (a) các khoảng hở ngoài 4 khối `except KeyboardInterrupt` và `tam.chot()` bị chuyển sang `ngoai_pham_vi` — dù thật sự sẵn có trên `SIGINT` tại `82cec991`, §8.3 không tính là vá; (b) **`SIGINT` trước → `SIGTERM`/`SIGHUP` sau** không được chặn (trình xử lý không biết `SIGINT` đã kích hoạt nên ném `KeyboardInterrupt()` cắt ngang `_giet_cay`/`tam.go()`/`_ghi_so` cuối, hoặc bị `chup_sau`/`_cho_cay_chet_truoc_bam` bắt rồi ghi sai `tin_hieu_nhan`); (c) `ngoai_pham_vi:130` liệt kê sót `L3591–3607` và `L3801–3813` (`finally:` của `p.wait`), và dòng 137 chưa nói mã thoát khác 143/129 khi rơi ngoài 4 khối. |
| F02 | `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang E2 (`wp2149-r3.md:36,134,182`). Theo §8.3, chuyển sang packet kế nhiệm không phải là vá; giữ slug cho `hinh_dang_ke_thua` của E2. **Không chặn `r3`**. |
| F03 | `hien-trang-so-lieu-luu-tru-khong-khop` | P2 (đóng r2) | *(giữ đóng — `ĐÃ VÁ THẬT`)* | Tự đo lại trên `82cec991`: `git grep -l -E '"trang_thai"[[:space:]]*:[[:space:]]*"dang_chay"' -- 'ops/**/*.json'` ra đúng **13** tệp; `-- 'ops/**/run.json'` ra đúng **3** tệp. |
| F04 | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | **VÁ HỜ** | Đã sửa đủ 5 điểm cụ thể của r2 (bỏ 2 điểm gắn lớp chắn ngoài; sửa cách thay tham chiếu `m.signal` không có `SIGHUP`; thêm bắt lỗi trong luồng phụ rồi `bang(...)` ở luồng chính; thêm ca giữ chuỗi `ly_do_dung` của `SIGINT` ở `p.wait`; thêm đột biến `tin_hieu_bo_qua_san`, `tin_hieu_khong_cai`, trả không độc lập). Nhưng quét trọn lớp trên chính M1/M2 của `r3` còn sót 4 điểm: thiếu ca chéo `SIGTERM`→`SIGHUP` trong A3; thiếu ca/đột biến callable Python khác để canh `is signal.SIG_DFL` trong A4; thiếu khẳng định stderr/rc khi lần trả đầu lỗi trong A4; chưa chốt kiểm/đột biến `tin_hieu_nhan` riêng cho nhánh `chup_truoc` nếu ghi ở hai nơi. |
| F05 | `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang E2 (`wp2149-r3.md:36,134,182`). Theo §8.3 chưa tính là vá. **Không chặn `r3`**. |
| F06 | `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | **CHƯA VÁ** | Thuộc M2–M4 đã cắt sang E2 (`wp2149-r3.md:36,134,182`). Theo §8.3 chưa tính là vá. **Không chặn `r3`**. |
| F07 | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | **VÁ HỜ** | Bỏ lớp chắn ngoài giúp giảm mã thật, nhưng ước lượng `220` dòng cho `launcher_test.py` (`wp2149-r3.md:122`) thấp hơn thực tế của 17 đột biến + A1–A4 (~285–380 dòng; tổng ~320–430/450, biên dư không rộng như nêu). Còn 3 chỗ câu chữ lệch nhỏ (dòng 68 gọi `tin_hieu_khong_cai` là *"danh sách"*; M2 dòng 79 vs A2 dòng 97 về `tin_hieu_nhan` ở nhánh h2; dòng 137 về mã thoát ở khoảng hở). Mục `nhip_loi` vẫn ở E2. |
| F08 | `hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan` | P1 | **ĐÃ VÁ THẬT** | `r3` bỏ hợp đồng `128 + n` riêng và bỏ hẳn lớp chắn ngoài; mọi nhánh, `ma_thoat`, `trang_thai`, `ly_do_dung`, thứ tự ưu tiên giữ y nguyên đường `SIGINT` (`wp2149-r3.md:40,78`). A2 kiểm cả nhánh h2 của `r387` (`ghi_workspace`, `MA_GHI_WORKSPACE`) với `SIGTERM` (`wp2149-r3.md:97`). Không còn biểu hiện nào tồn tại hay bị đẩy ra ngoài. |
| F09 | `bien-cai-dat-tin-hieu-va-ho-so-chua-ghi-ro` | P3 | **ĐÃ VÁ THẬT** | Cả 4 mục con đã vá đủ: (1) chỉ cài khi `getsignal is signal.SIG_DFL`, xử lý cả `None` (`wp2149-r3.md:67,108,114`); (2) ghi `_ghi_so` ngay sau lúc cài và bỏ khi rỗng (`wp2149-r3.md:68`); (3) `chup_truoc` giữ `ma_thoat` cũ và `luat_dung` bổ sung đủ `ADR-0055`, `ADR-0060` (`wp2149-r3.md:176`); (4) `R2149_DOT_BIEN` có phần tử 4 `("posix", "tin hieu POSIX")`, `chay_dot_bien() == (0, 0)`, và nhắc đẩy kèm `verdict_lop/` + verdict từng lượt (`wp2149-r3.md:85,151`). |

### Tín hiệu hội tụ (§12, `ADR-0069` Q2–Q4)

- `U` (cuối lượt 2) = **8** lớp mở (`F01, F02, F04, F05, F06, F07, F08, F09`).
- `F` (đóng `ĐÃ VÁ THẬT` ở lượt 3) = **2** lớp (`F08, F09`).
- `|F|/|U|` = **2/8 (25,0%)** (nếu tách riêng 5 lớp còn trong phạm vi `r3`: **2/5 = 40,0%**).
- So với lượt 1→2 (**1/7 = 14,3%**, trong phạm vi **1/4 = 25,0%**): **hai chuyển tiếp liên tiếp đều < 50%** → chạm điều kiện dừng cứng của `ADR-0069` Q4 mục 4. Đồng thời `r3` là revision **3/3** theo `ADR-0069` Q2 và `F01`, `F04`, `F07` đều xuất hiện lần thứ **3** (cần `xet_lai_cach_lam` mới neo lượt 3 theo Q4 mục 2 / Q6; không mở `r4` cùng phạm vi — đường ra là **tách** sang `packet_id` mới theo Q3 mục 2).

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 3 | M1 (`wp2149-r3.md:63-75`), `ngoai_pham_vi` (`wp2149-r3.md:126-137`) | mở (`VÁ HỜ`, F01) |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 4 | A2–A4 (`wp2149-r3.md:96-115`), M1 (`wp2149-r3.md:67,70,74`) | mở (`VÁ HỜ`, F04) |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 4 | M1 (`L68`), M2 (`L79`), ước lượng (`L122`), `ngoai_pham_vi` (`L137`), E2 | mở (`VÁ HỜ`, F07) |
| `hop-dong-ket-qua-va-lop-chan-ngoai-mau-thuan` | P1 | 0 | M1/M2 (`wp2149-r3.md:40,78,97`) | đóng (`ĐÃ VÁ THẬT`, F08) |
| `bien-cai-dat-tin-hieu-va-ho-so-chua-ghi-ro` | P3 | 0 | M1 (`L67-68`), A4 (`L108,114`), `nghiem_thu` (`L85`), `luat_dung` (`L176`) | đóng (`ĐÃ VÁ THẬT`, F09) |
| `hien-trang-so-lieu-luu-tru-khong-khop` | P2 | 0 | Hiện trạng (`wp2149-r3.md:58`) | đóng (`ĐÃ VÁ THẬT`, F03, lượt 2) |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | 0 (trong r3) | Chuyển sang E2 (`wp2149-r3.md:36,134,182`) | chuyển E2 (`CHƯA VÁ`, F02; không chặn r3) |
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | 0 (trong r3) | Chuyển sang E2 (`wp2149-r3.md:36,134,182`) | chuyển E2 (`CHƯA VÁ`, F05; không chặn r3) |
| `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | 0 (trong r3) | Chuyển sang E2 (`wp2149-r3.md:36,134,182`) | chuyển E2 (`CHƯA VÁ`, F06; không chặn r3) |

Tổng **trong phạm vi `r3`**: **3 lớp mở** (0 P0, **1 P1**, **1 P2**, 1 P3), 11 biểu hiện; **3 lớp đóng** (`F03`, `F08`, `F09`). Ngoài ra **3 lớp chuyển sang E2** (`CHƯA VÁ`, không chặn `r3`). Không phát sinh lớp `class_slug` mới.

## Chi tiết từng finding còn mở

### 1. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — **P1** (`VÁ HỜ`, F01, 3 biểu hiện)

- **Vị trí:** `wp2149-r3.md:63-75` (M1), `wp2149-r3.md:126-137` (`ngoai_pham_vi`).
- **Bằng chứng trích mã** (`.claude/dev/launcher.py` tại `82cec991`):
  1. **Trình xử lý tự ném `KeyboardInterrupt()` khi `SIGINT` đã tới trước (cắt ngang dọn dẹp và ghi sai `tin_hieu_nhan`):**
     - `r3` không cài `SIGINT` (`wp2149-r3.md:66`) và không đánh dấu cờ `da_ngat = True` trong bốn khối `except KeyboardInterrupt` (`L3667`, `L3797`, `L3837`, `L3864`).
     - Kịch bản: `SIGINT` tới trước lúc `p.wait` (trình xử lý mặc định `default_int_handler` chạy, nên biến `tin_hieu_dau` của `r3` vẫn là `None`). `lenh_run` vào `except KeyboardInterrupt` tại `L3797` và gọi `_giet_cay(p.pid, khoa, job)`. Lúc này trình xử lý `SIGTERM`/`SIGHUP` vẫn còn cài; nếu `SIGTERM` (hoặc `SIGHUP`) tới trong lúc `_giet_cay`, `tam.go()` (`L2109`) hay `_ghi_so` cuối (`L3967`), trình xử lý tưởng đó là *lần gọi đầu tiên* và ném `KeyboardInterrupt()` cắt ngang dọn dẹp (để con mồ côi / `dang_chay`, trái mục tiêu không cắt ngang việc dọn dẹp của đường `SIGINT`).
     - Nghiêm trọng hơn với `tin_hieu_nhan`: nếu `SIGINT` tới lúc `p.wait` rồi `SIGTERM` tới lúc `chup_sau` (`L3837`) hoặc `_cho_cay_chet_truoc_bam` (`L3864`), ngoại lệ do `r3` ném được bắt lại, đặt `snapshot_ly_do = "chup_loi"` / `log_bam_cay_da_chet = False`, và **ghi `tin_hieu_nhan: "SIGTERM"` cho một lượt thực chất bị ngắt bởi `SIGINT`** — mâu thuẫn trực tiếp với M2 (*"Ngắt bằng SIGINT thì không có trường này"*).
     - *(Ghi nhận mức độ: xét riêng việc cắt ngang `_giet_cay`, trước `r3` `SIGTERM` mặc định cũng giết tiến trình; nhưng việc ném `KeyboardInterrupt` để ghi sai `tin_hieu_nhan` / `chup_loi` trên lượt `SIGINT` là hệ quả trực tiếp của chính `r3`, và cả hai đều thuộc đúng cơ chế tái nhập của F01 vốn xếp P1 ở r1/r2.)*
  2. **Biểu hiện khoảng hở sẵn có bị chuyển sang `ngoai_pham_vi` và liệt kê sót hai đoạn:**
     - `wp2149-r3.md:130` ghi `"(từ lúc ghi prompt.snapshot tới p.wait, và phần chốt sổ cuối)"`. Đối chiếu `launcher.py` sau lần `_ghi_so` `dang_chay` đầu tiên (`L3591`), thực tế còn sót:
       - `L3592–3607` (trước `prompt.snapshot`: `checkpoint.json`, đọc lại prompt);
       - **`L3801–3813` (`finally:` của `p.wait`: `sandbox.ket_thuc(5)` và `bo_loc.ket_thuc(10)`, có thể chặn tới 15s khi hậu duệ còn giữ ống)**.
     - Theo `PROTOCOL_DA_PHIEN.md` §8.3, việc tách các khoảng hở này sang packet riêng là hợp lý về quản lý phạm vi (chúng là lỗi sẵn có của `SIGINT`), nhưng không được tính là đã vá F01.
  3. **Mô tả mã thoát ở `ngoai_pham_vi` bỏ sót vùng ngoài bốn khối:**
     - `wp2149-r3.md:137`: *"Mã thoát của `run` không đổi. SIGTERM và SIGHUP nay cho 130 như SIGINT, thay cho việc tiến trình chết với 143 hay 129."*
     - Khi `SIGTERM`/`SIGHUP` rơi **ngoài** bốn khối `except KeyboardInterrupt` (ví dụ `L3716–3777` hoặc `L3801–3813`), trình xử lý của `r3` vẫn ném `KeyboardInterrupt` không ai bắt → in traceback và đổi mã thoát so với mặc định 143/129 (cùng trạng thái `dang_chay` / con sống như `SIGINT`, không thành 130 từ nhánh xử lý sạch).
- **Hướng vá gọn cho packet kế nhiệm:** đặt thêm một cờ `da_ngat = False` (gán `True` ngay đầu cả 4 khối `except KeyboardInterrupt` tại `L3667`, `L3797`, `L3837`, `L3864`); trong trình xử lý, nếu `da_ngat` hoặc `tin_hieu_dau` đã có giá trị thì **không ném** và **không ghi đè `tin_hieu_nhan`** (chỉ tăng `tin_hieu_lap` hoặc bỏ qua tuỳ chọn, cần nêu rõ trong spec + thêm 1 ca `SIGINT`→`SIGTERM` trong A3). Cập nhật đủ 5 khoảng hở ở `ngoai_pham_vi` (gồm `L3592–3607` và `L3801–3813`) và lưu ý mã thoát ở khoảng hở.

### 2. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (`VÁ HỜ`, F04, 4 biểu hiện)

- **Vị trí:** A2–A4 (`wp2149-r3.md:96-115`) đối chiếu M1 (`wp2149-r3.md:67,70,74`).
- **Bằng chứng:**
  1. **A3 thiếu ca tín hiệu lặp chéo (`SIGTERM` → `SIGHUP`):** M1 dòng 74 cam kết *"Các lần gọi sau trong cùng lượt, **kể cả tín hiệu khác trong hai tín hiệu đã cài**: chỉ tăng bộ đếm `tin_hieu_lap`, không ném gì."* A3 (`wp2149-r3.md:101-104`) chỉ gửi lại đúng `SIGTERM`. Nếu mã viết nhầm `if ten == tin_hieu_dau:` (bỏ sót `SIGHUP` đến sau `SIGTERM`), mọi ca và đột biến A3 vẫn xanh.
  2. **A4 thiếu ca/đột biến callable Python khác để canh chốt `is signal.SIG_DFL`:** M1 dòng 67 đòi chỉ cài khi `getsignal` trả `signal.SIG_DFL` (từ chối `SIG_IGN`, `None`, **và** trình xử lý Python khác). A4 chỉ thử `SIG_IGN` và `None`, với hai đột biến tương ứng (`wp2149-r3.md:107-108,114`). Mã cài theo danh sách cấm `if cu not in (signal.SIG_IGN, None):` sẽ lọt qua 100% ca và đột biến A4.
  3. **A4 thiếu khẳng định stderr và `rc` khi lần trả đầu ném lỗi:** M1 dòng 70 đòi *"Lỗi trả thì in một dòng ra stderr, không đổi mã thoát."* A4 dòng 112 mới đòi *"lần trả thứ hai vẫn được làm"*, chưa kiểm có đúng 1 dòng cảnh báo ở stderr và `rc` không đổi.
  4. **Thiếu chốt `tin_hieu_nhan` riêng cho nhánh `chup_truoc` (nếu ghi ở hai chỗ):** M2 ghi `tin_hieu_nhan` ở cả `chup_truoc` (`L3671`) lẫn lần `_ghi_so` chốt cuối (`L3967`). A2 dòng 98 chỉ nói *"Thêm một ca tương tự cho nhánh `chup_truoc`"* — nên nêu rõ khẳng định `tin_hieu_nhan == "SIGTERM"` ở ca đó và hoặc dùng helper chung, hoặc có đột biến riêng cho điểm ghi `chup_truoc`.
- **Lưu ý nhỏ kèm cho người thi công:** `_TOAN_CUC_CAN_CO_LAP` (`launcher_test.py:2182-2195`) **không** chứa `signal`, nên các ca A4 vá `signal.signal`/`signal.getsignal` phải tự hoàn nguyên trong `finally:`; các ca POSIX `r2149_*` cũng cần dòng `if LA_WINDOWS: return ...` như `t72`/`t50`.

### 3. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (`VÁ HỜ`, F07, 4 biểu hiện)

- **Vị trí:** `wp2149-r3.md:68, 79, 97, 122, 137`.
- **Bằng chứng:**
  1. **Ước lượng `220` dòng test (`wp2149-r3.md:122`) hơi lạc quan:** riêng `R2149_DOT_BIEN` đã có **17 đột biến** (5 ở A1 + 2 ở A2 + 2 ở A3 + 8 ở A4) ≈ 55–70 dòng; A1 (~45–60 dòng), A2 (~60–80 dòng), A3 (~30–40 dòng), A4 (~95–130 dòng) → `launcher_test.py` thực tế vào khoảng **~285–380 dòng**, cộng `launcher.py` ~35–50 dòng → **~320–430 dòng** (vẫn có khả năng dưới trần 450 của `ADR-0053`, nhưng biên dư hẹp hơn mức *"cách trần 450 dòng một khoảng rộng"*).
  2. **M1 dòng 68:** ghi *"Mỗi **danh sách** chỉ có mặt khi khác rỗng"*, trong khi `tin_hieu_khong_cai` là **chuỗi** (`"khong_phai_main_thread"`), chỉ `tin_hieu_bo_qua_san` là danh sách.
  3. **M2 dòng 79 vs A2 dòng 97:** M2 ghi `tin_hieu_nhan` *"chỉ có mặt khi lượt bị ngắt bởi SIGTERM hay SIGHUP"*, còn A2 đòi ở nhánh h2 của `r387` (`trang_thai == "ghi_workspace"`) vẫn có `tin_hieu_nhan == "SIGTERM"`. Nên viết lại M2 cho khớp: có mặt khi trình xử lý đã bắt được `SIGTERM` hoặc `SIGHUP` trong lượt (kể cả khi `trang_thai` cuối giữ kết quả ưu tiên như `ghi_workspace`, `qua_han`, `da_dung`).
  4. **Mục `nhip_loi`** từ F07 r1 vẫn ở E2 (không tính là đã vá theo §8.3).

## Trả lời 5 câu hỏi bắt buộc cho r3

1. **Còn đường nào `SIGTERM`/`SIGHUP` cho kết quả KHÁC `SIGINT` cùng thời điểm, hay sổ kẹt / con mồ côi không?**
   - Khi `SIGTERM`/`SIGHUP` là **tín hiệu đầu tiên** rơi vào một trong 4 khối `except KeyboardInterrupt` (`chup_truoc`, `p.wait`, `chup_sau`, `_cho_cay_chet_truoc_bam`): **không**, kết quả trùng `SIGINT` (thêm `tin_hieu_nhan`/`tin_hieu_lap`; lặp `SIGTERM`/`SIGHUP` còn an toàn hơn lặp `SIGINT`).
   - Khi **`SIGINT` tới trước rồi `SIGTERM`/`SIGHUP` tới sau trong lúc dọn dẹp**: **CÓ** — chi tiết ở Finding 1 (cắt ngang `_giet_cay`/`tam.go()`/`_ghi_so` cuối, hoặc ghi sai `tin_hieu_nhan: "SIGTERM"` và `chup_loi` nếu rơi vào `chup_sau`/`_cho_cay_chet_truoc_bam`).
   - Khi rơi vào 5 khoảng hở ngoài 4 khối (`L3592–3607`, `L3666–3777`, `L3801–3813`, `L3869–3967`, `L2132`): giống hệt `SIGINT` (sổ `dang_chay`, con sống nếu chưa thoát), không nặng hơn `SIGINT` về sổ/con.
2. **Lần `SIGTERM` thứ hai bị nuốt (đếm) có che mất điều gì cần thiết, hay mở đường treo không thoát được không?**
   - Các phép chờ sau `p.wait` đều có hạn hữu hạn (`_giet_cay` ~2,3s trên POSIX, `sandbox.ket_thuc(5)`, `bo_loc.ket_thuc(10)`, `_cho_cay_chet_truoc_bam(10)` — tổng ~27,3s). Riêng `_chup_an_toan` (`chup_sau`, `L3821`) và vòng băm `stdout.log`/`stderr.log` (`L3945+`) **không có timeout**: nếu chúng treo trên ổ chậm/cây lớn sau lần `SIGTERM` đầu thì lần `SIGTERM` thứ hai sẽ bị nuốt (chỉ `SIGINT` hoặc `SIGKILL` mới cắt được). Tuy nhiên với thu hồi container vốn gửi `SIGTERM` rồi `SIGKILL`, nuốt lần hai vẫn tốt hơn cắt ngang `_giet_cay`/`_ghi_so` — nên ghi giới hạn này vào `chua_do_duoc`.
3. **Điều kiện cài và trả có đủ và đo được bằng A4 không? Có ca nào trong A1–A4 không thực hiện được với giàn hiện có?**
   - **Điều kiện cài/trả ở M1 đủ và chặt** (dùng whitelist `is signal.SIG_DFL`, kiểm main thread & POSIX, đọc `SIGHUP` qua tham chiếu mô-đun `signal`, trả từng cái độc lập trong `finally`, in stderr không đổi rc). **A4 đo gần đủ**, trừ 2 chốt sót ở Finding 2 (`callable` Python khác; kiểm stderr/rc khi trả lỗi).
   - **Tất cả ca A1–A4 đều thực hiện được** với giàn hiện có của `launcher_test.py` (`_tai_launcher_thu()`, `_r1252_run`, `_r387_chay`, `subprocess.Popen`, `chay_dot_bien()` + `patch.dict` theo `r1079`). Lưu ý: `_chup_an_toan` chỉ bắt `Exception` (không nuốt `KeyboardInterrupt`), `_ghi_tep_0600` ném lại `BaseException`, `_cho_cay_chet_truoc_bam` không bắt `KeyboardInterrupt`; `_co_lap_toan_cuc()` không cô lập `signal` nên test A4 phải tự hoàn nguyên trong `finally:`; đối tượng `signal` giả không có `SIGHUP` chỉ cần `SIGTERM`, `SIG_DFL`, `getsignal`, `signal` cho nhánh `xong`.
4. **Mỗi chốt M1/M2 có ca + đột biến riêng chưa; ước lượng kích thước có hợp lý?**
   - Chưa đủ 100%: còn sót 4 điểm ở Finding 2 (lặp chéo `SIGTERM`→`SIGHUP`, `callable` Python khác, stderr/rc khi trả lỗi, `tin_hieu_nhan` ở `chup_truoc`).
   - Ước lượng `launcher.py` (~40 dòng) hợp lý; `launcher_test.py` (~220 dòng) hơi thấp so với 17 đột biến + A1–A4 (~285–380 dòng), tổng ~320–430/450 dòng (biên dư hẹp hơn mức r3 mô tả).
5. **Phạm vi, Review Class, `ADR-0060` M3, dòng miễn, `pham_vi_e`, `luat_dung`, `chua_do_duoc`:**
   - `review_class`: `sensitive` — đúng (`_tinh_lop_tu_write_set` xác nhận).
   - `ADR-0060` M3 theo đúng thứ tự: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → **`required`** trước bước miễn tài liệu. Đúng!
   - Hai dòng `mien_cong:` (`K6,K7`, `D2`) khớp `_MIEN_RE` (`packet_loop.py:3547`). Đúng!
   - `pham_vi_e`: `E5`, không `E4`. Đúng!
   - `luat_dung`: đã đủ `ADR-0053, 0055, 0060, 0067, 0068, 0069, 0072, 0073` và nhận đúng `r3` là revision 3/3.
   - `ngoai_pham_vi` cần bổ sung `L3592–3607`, `L3801–3813` và sửa câu *"Mã thoát của `run` không đổi"*; `chua_do_duoc` nên thêm giới hạn `_chup_an_toan`/băm log không timeout khi nuốt `SIGTERM` lần hai và mã thoát `KeyboardInterrupt` không được bắt ở khoảng hở.

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2149-r3.md` khớp `a060a5634519a39a9208afac8566e01f5c56ebaeeee9e1c5d4ae5fc53b4e5f2c`; `wp2149-r2.md` khớp `061d6837717e2d8b8e98d9864caeb6dcc691a900a12c52c0d7121818606cb922`; `HEAD` khớp `82cec991191d436ff5d2133abd31df8851af2cf5`; worktree sạch.
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả đúng `sensitive`.
- `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `cat-file` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu Q1.
- Số đo lưu trữ trên `82cec991`: đúng **13** tệp `ops/**/*.json` và **3** tệp `ops/**/run.json` có `"trang_thai": "dang_chay"`.
- `.claude/dev/launcher.py` có **0** lời gọi `signal.signal`; các chỗ bắt `KeyboardInterrupt` đúng là `L2109` (`tam.go`), `L3667`, `L3797`, `L3837`, `L3864`.
- Cả hai dòng `mien_cong:` (`K6,K7` và `D2`) khớp `_MIEN_RE` tại `.claude/dev/packet_loop.py:3547` (dùng đúng dấu `\u2014`).
- Thứ tự `if` ở `launcher.py:3881-3896` xác nhận `r387(h2)` giữ `ghi_workspace` và `MA_GHI_WORKSPACE` khi ngắt trong `_cho_cay_chet_truoc_bam` — trùng cả `SIGINT` lẫn `SIGTERM`.
- `_chup_an_toan` (`L1306`), `_ghi_tep_0600` (`L1386`), `_cho_cay_chet_truoc_bam` (`L626`) đều cho `KeyboardInterrupt` truyền lên đúng `L3667`/`L3837`/`L3864`.
- `chay_dot_bien()` (`launcher_test.py:21705-21910`) nhận tuple 4 phần tử `("posix", "tin hieu POSIX")`, hỗ trợ `patch.dict` theo khuôn `r1079` (`L12100-12126`) và trả `(hong, khong_do)` khớp yêu cầu `== (0, 0)`.

## Phần chỉ đọc / không đo được

- Môi trường review chạy trên **Windows**, nên không thực nghiệm trực tiếp tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`, `SIG_IGN`/`nohup`, `os.kill(os.getpid(), signal.SIGTERM)`, mã thoát thực của `KeyboardInterrupt` không được bắt trên Linux); kết luận dựa trên phân tích mã nguồn.
- Không chạy `launcher_test.py`, `chay_dot_bien()` hay `packet_loop.py` trên bản sao ngoài kho (review đặc tả, chưa có mã `T`).
- Không có mạng / GitHub API: chưa đọc Issue #2149, comment #1967, lease `wp2138-r1-g1-google_antigravity` trên remote (không thấy tệp `wp2138` trong `ops/leases/` tại `82cec991`), **chưa xác minh được bình luận sổ `uy_quyen_quyet_dinh.v1` với `loai: xet_lai_cach_lam` trên Issue #2149 theo `ADR-0068` Q1 mục 7 và `ADR-0069` Q6**, và chưa fetch `origin/master` để kiểm `--first-parent origin/master` (mới kiểm `--first-parent HEAD`).
- Thư mục `ops/specs/wp2149/` chưa có trên `82cec991` (chưa đẩy nhánh đặc tả theo `ADR-0072` Q4).

KET_LUAN: changes_requested

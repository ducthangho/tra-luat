# PHỤ LỤC LÀM RÕ — Verdict lượt 3 đặc tả `wp2159` r3 (`dac_ta-3`)

- **Phụ lục cho:** `F:\tl-win\session_015GtxrZLX6kapqVuph5gZeM\wp2149\e1b-rv3b\VERDICT.md` (không sửa tệp gốc)
- **Đối tượng:** `wp2159-r3.md` (sha256: `832d4a28c258d07fd3467e1c953a6f96e1c2d52cededa7f9b70638237ff94904`, đã kiểm khớp)
- **Mốc kho (HEAD):** `dca610b493d14eb56a55e90ce6ac8d00e0b03112` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Căn cứ đã đọc nguyên văn:** `docs/adr/0069-dung-som-vong-va.md` (Q3–Q5), `docs/PROTOCOL_DA_PHIEN.md` (§8, §8.3), `docs/adr/0053-tran-kich-thuoc-sensitive-len-sau-tep.md`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (M1), `.claude/dev/packet_loop.py` (`_vl_noi_tai`, `_vl_chuyen`, `k5`).

## Quyết định cho F01 (`m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`)

- **Lựa chọn:** **`(a)`** — giữ nhãn **`VÁ HỜ`**, mang sang `F01` vào `findings` và `bang_lop` của lượt 3.
- **Nhãn cuối cùng:** **`VÁ HỜ`**
- **Mức cuối cùng ở lượt 3 (`wp2159` `dac_ta-3`):** **`P3`** (đổi từ `P1` kế thừa ở lượt 2 chỉ trong phạm vi `wp2159`/E1b; xem rõ cơ chế và lưu ý `ADR-0060` M1 bên dưới).
- **Số lượng finding mở sau phụ lục (đính chính cho `VERDICT.md` khi dựng `verdict_lop.v1`):** **0 P0, 0 P1, 0 P2, 1 P3 (`F01`)** (thay cho câu *"0 P0, 0 P1, 0 P2, 0 P3 mở"* trong `VERDICT.md`).
- **Kết luận cuối cùng:** **`approve`** (giữ nguyên).

## Lý do cơ chế

### 1. Vì sao không chọn `(b)` (đổi nhãn `F01`)

Trong bốn nhãn của `PROTOCOL_DA_PHIEN.md` §8 và `ADR-0069` Q5 (`VL_NHAN`: `ĐÃ VÁ THẬT`, `VÁ HỜ`, `VÁ SINH LỖI MỚI`, `CHƯA VÁ`), chỉ duy nhất **`ĐÃ VÁ THẬT`** là không buộc mang sang `F01`. Ba nhãn còn lại đều kích hoạt ràng buộc chéo 1 và 2 của `ADR-0069` Q5 (phải có `F01` trong `findings` và dòng `mo` trong `bang_lop`).

- **Cấm đổi sang `ĐÃ VÁ THẬT`:** `docs/PROTOCOL_DA_PHIEN.md` §8.3 quy định rõ: *"lớp chỉ được ghi **ĐÃ VÁ THẬT** khi mọi biểu hiện thuộc phạm vi được kiểm độc lập đã đóng, không còn biểu hiện cùng cơ chế do bản vá sinh ra và không còn phần phải đo để đóng lớp. Thiếu quan sát, cắt acceptance hoặc **chuyển biểu hiện ra ngoài scope không được tính là vá**."* Chính `wp2159-r3.md` (`L71–79`) cũng thừa nhận bất biến này: 5 biểu hiện khoảng hở (khe giữa `_ghi_so` `dang_chay` đầu tiên và `cai()`, khe `fork` trong `_phong`, lưới ngoài bắt `KeyboardInterrupt` thoát `lenh_run`, dọn tài nguyên khi thoát qua lưới, đua đọc/ghi sổ không khoá) cùng khe microsecond trong khối `except` thứ tư (`L3864–3870`) trước mốc `hoan()` ở `so_moi` ***"chưa được vá"*** và đi sang packet anh em **E1c** cùng `class_slug` `F01`. Do đó §8.3 **không cho phép** ghi `F01` là `ĐÃ VÁ THẬT`.
- **Không hợp thực tế nếu đổi sang `CHƯA VÁ` hoặc `VÁ SINH LỖI MỚI`:** phần `F01` nằm trong phạm vi `wp2159-r3` đã khép về thiết kế (`M1:115` gán `tin_hieu_bo_qua_san`/`tin_hieu_khong_cai` vào `ban_ghi` trong bộ nhớ và ghi bổ sung có `khoa_ky`; `M2:131–133` đặt `hoan()` ở đầu k1/k2/k3, trước `so_moi`, trước `tam.chot()`; `M3:146` truyền `khoa_ky` ở mọi `_ghi_so`), và không có lỗi mới cùng cơ chế do bản vá sinh ra. Hơn nữa cả hai nhãn này vẫn buộc mang sang `F01` ở trạng thái `mo`.

Vì vậy, giữ nhãn **`VÁ HỜ`** — phương án **`(a)`** — là lựa chọn duy nhất đúng luật và đúng sự thật.

### 2. Vì sao đặt mức `P3` cho `F01` mang sang ở `dac_ta-3` (giữ `approve`)

1. **Thẩm quyền định mức theo `ADR-0069` Q5 ràng buộc 1:** nguyên văn quy định *"Một finding của lượt trước mang nhãn khác `ĐÃ VÁ THẬT` thì lượt này có finding cùng `id`, cùng `class_slug` (finding mang sang); **mức của nó do reviewer lượt này định.**"* Quy tắc không khoá `F01` ở mức `P1` của lượt 2.
2. **Bản chất thực tế trong phạm vi `wp2159` (E1b):** `wp2159` đã được chia khỏi phần lưới ngoài theo `ADR-0053` trước review để giữ dưới trần 450 dòng thêm của `sensitive` (ước lượng phủ đủ ở r1 là 452–613 dòng). Mọi biểu hiện `F01` nằm trong phạm vi E1b đã khép ở tầng đặc tả. Các biểu hiện còn lại đã chuyển sang E1c **không làm khoảng hở nào rộng hơn nền** `dca610b4` (`82cec99`): khe trước `cai()`, khe `fork`, dọn tài nguyên qua lưới và đua đọc/ghi sổ giống nền; ngoài bốn khối `except`, `SIGTERM`/`SIGHUP` nay hành xử giống `SIGINT` ở nền (cùng để `dang_chay`), còn trong bốn khối chính thì nay bắt được, dọn cây con, ghi `bi_ngat` và trả `rc=130`. Vì vậy, *trong phạm vi riêng của `wp2159`*, `F01` mang sang là khoảng hở tồn dư không chặn (mức **`P3`**), không phải lỗi chặn của đặc tả `r3` — đúng với phán quyết nội dung mà `VERDICT.md` (và cả tóm tắt lượt 2 ở `wp2159-r3.md:55`) đã ghi là *"không chặn"*.
3. **Tránh bế tắc logic giữa `ADR-0053`, §8.3 và `ADR-0069` Q4/Q5:** nếu một lớp `P1` bị tách làm đôi theo `ADR-0053` (nửa trong ở `wp2159`/E1b, nửa ngoài ở E1c) mà vẫn bắt buộc giữ `P1` ở `wp2159` cho tới khi E1c xong, thì §8.3 cấm `ĐÃ VÁ THẬT`, `ADR-0053` cấm gộp E1c vào `wp2159`, `ADR-0069` Q5.4 cấm `approve` với `P1` mở, và `changes_requested` sẽ đẩy `F01` từ đếm 4 lên **5** (dừng cứng theo `ADR-0069` Q4 mục 3) — làm **bất khả thi** về mặt toán học việc hoàn tất bất kỳ phép chia `ADR-0053` nào đối với lớp `P1`. Đặt `P3` cho finding mang sang trong packet đã khép phần phạm vi của mình là cơ chế Q5 ràng buộc 1 cho phép để vừa giữ đúng nhãn `VÁ HỜ`, vừa không bóp nghẹt phép chia `ADR-0053`.
4. **Không phải giảm lớp hay giấu rủi ro (`ADR-0060` M1):** số lớp không bị gộp, `F01` không bị đóng giả, vẫn giữ nguyên `id` `F01`, `class_slug`, nhãn `VÁ HỜ`, trạng thái `mo` và lịch sử đếm **4** ở `wp2159` (cùng yêu cầu E1c kế thừa `F01` ở đếm **2** theo `ADR-0069` Q3). **Lưu ý minh bạch cho chủ kho và điều phối:** việc hạ mức `F01` mang sang từ `P1` (lượt 2) xuống `P3` (lượt 3) chạm sát biên câu *"Cấm giảm số lớp bằng gộp slug hoặc đổi hạng"* của `ADR-0060` M1; do đó điều phối **phải nêu rõ thay đổi `F01: P1 → P3` (chỉ trong phạm vi `wp2159` vì phần còn lại thuộc E1c) khi trình chủ kho duyệt băm / E5**, và lưu ý rằng nếu `F01` còn mở ở mức `P3` sang vòng review mã thì theo `ADR-0060` M1 và `packet_loop.py` `K5`, agent không được tự ghi nợ P3 mà phải có dòng `mien_p3:` tường minh của chủ kho (hoặc đóng có bằng chứng) mới qua cổng merge. Ở phạm vi **E1c**, `F01` không mang mức `P3` này mà được đánh giá lại đúng mức độ nghiêm trọng thật của 5+1 khoảng hở đó.
5. **Hệ quả theo `ADR-0069` Q4:**
   - Vì `ket_luan` là **`approve`**, theo Q4 mục 1 không lớp nào tăng bộ đếm: `F01` giữ nguyên đếm **4** ở `wp2159` (vào E1c ở đếm **2** theo Q3); `F04` và `F07` giữ đếm **4** (đã đóng `ĐÃ VÁ THẬT`). Không chạm dừng cứng Q4 mục 3 (lần 5).
   - Tỷ lệ hội tụ `|F|/|U|` của `dac_ta-2` → `dac_ta-3` giữ nguyên **2/3 = 66,7%** (`U = {F01, F04, F07}`, `F = {F04, F07}`), ≥ 50%, không chạm dừng cứng Q4 mục 4.

## Giữ nguyên đánh giá F04, F07, F10 (kèm lưu ý dựng `verdict_lop.v1`)

Không phát hiện sai sót nào về mặt nội dung trong đánh giá của `VERDICT.md` đối với ba lớp còn lại:
- **F04** (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`): giữ **`ĐÃ VÁ THẬT`**.
- **F07** (`mau-thuan-nho-cau-chu-va-bien-du-tran`): giữ **`ĐÃ VÁ THẬT`**.
- **F10** (`hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan`): giữ **`ĐÃ VÁ THẬT`** (đã đóng từ lượt 2 `dac_ta-2`, r3 không tái phát).

**Lưu ý kỹ thuật khi dựng `dac_ta-3.json` (`ADR-0069` Q5 ràng buộc 3 & `.claude/dev/packet_loop.py` `_vl_chuyen`):** vì `F10` đã đóng (`ĐÃ VÁ THẬT`) ở `dac_ta-2` (không còn trong `findings` và không còn là lớp `mo` của `dac_ta-2`), `bang_lop` và `doi_chieu` của `dac_ta-3.json` **phải chứa đúng 3 lớp** (`F01`, `F04`, `F07`) và **không** được đưa `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` vào `bang_lop` hay `doi_chieu` (nếu đưa vào, `kiem-verdict` sẽ báo lỗi *"bang_lop phải đúng lớp có finding hợp lớp còn mở ở lượt trước"*).

## Bảng lớp đầy đủ sau phụ lục (`verdict_lop.v1` — `dac_ta-3`)

| `class_slug` | `finding_ids` (lượt 3) | `trang_thai` | `muc_cao_nhat_con_mo` | Ghi chú đối chiếu |
|---|---|---|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | `["F01"]` | `mo` | `P3` | `VÁ HỜ`; phần trong phạm vi E1b đã khép thiết kế, 5 biểu hiện khoảng hở + khe nhỏ khối 4 (`L3864–3870`) chuyển sang E1c (F01 vào E1c ở đếm 2 theo Q3). Không chặn `approve` ở `dac_ta-3`; cần báo rõ chủ kho khi duyệt băm và (nếu còn mở ở mã) áp `ADR-0060` M1/`K5`. |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | `[]` | `dong` | `null` | `ĐÃ VÁ THẬT` (`F04`, 4/4 biểu hiện + 3/3 ghi chú nhỏ đã đóng). |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | `[]` | `dong` | `null` | `ĐÃ VÁ THẬT` (`F07`, 6/6 biểu hiện + 2/2 ghi chú nhỏ đã đóng). |

*Ghi chú lịch sử ngoài `bang_lop` máy của `dac_ta-3`:* lớp `hop-dong-pha-hoan-va-ghi-tin-hieu-mau-thuan` (`F10`) đã `dong` (`ĐÃ VÁ THẬT`) từ `dac_ta-2` và r3 không tái phát; không đưa vào `bang_lop`/`doi_chieu` của `dac_ta-3.json` theo `ADR-0069` Q5 ràng buộc 3.

### Đối chiếu nhanh 4 ràng buộc chéo `ADR-0069` Q5

1. `F01` có nhãn `VÁ HỜ` ≠ `ĐÃ VÁ THẬT` ⇒ có trong `findings`: `{"id": "F01", "class_slug": "m1-ngoai-le-khong-bao-phu-du-duong-lenh-run", "muc": "P3"}`. Đạt.
2. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` là `mo` với `muc_cao_nhat_con_mo: "P3"` (có đúng `F01`); hai lớp còn lại có `finding_ids: []`, `trang_thai: "dong"`, `muc_cao_nhat_con_mo: null`. Đạt.
3. Tập `bang_lop` = `{m1-…, tieu-chi-…, mau-thuan-…}` = lớp có finding ở lượt 3 hợp lớp `mo` ở `dac_ta-2` (loại `F10` đã đóng). Đạt.
4. `ket_luan: "approve"` và không dòng `mo` nào ở `P0`–`P2` (chỉ còn `F01` ở `P3`). Đạt.

KET_LUAN: approve

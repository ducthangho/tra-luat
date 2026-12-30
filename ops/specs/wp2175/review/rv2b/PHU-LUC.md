# PHỤ LỤC LÀM RÕ — Verdict lượt 2 đặc tả wp2175 r2 (Agy, chỉ đọc)

- **Phụ lục cho:** `VERDICT.md` (lượt 2, không chỉnh sửa)
- **Đối tượng:** `wp2175-r2.md` (sha256: `0296c1856c655d23f678c5e13d2b7bebe1c8537ce6e9e78564a2704c51271860`, đã kiểm khớp)
- **Mốc kho (HEAD):** `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9` (chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên chỉ đọc) — mô hình Gemini Helium (High)
- **Tài liệu đã đối chiếu lại:** `wp2175-r2.md`, `VERDICT.md`, `docs/adr/0069-dung-som-vong-va.md` (Q3–Q5), `docs/adr/0060-dieu-kien-merge-va-moc-ready.md` (M1), `docs/PROTOCOL_DA_PHIEN.md` (§8, §8.3, §12), `.claude/dev/packet_loop.py` (`_vl_noi_tai`, `_vl_chuyen`, dòng 7929–7983).

## Quyết định cho F04

- **Lựa chọn:** **(a)** — giữ nhãn **`VÁ HỜ`**, mang sang `F04` (`tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`) vào lượt 2 và định lại mức của finding mang sang tại lượt 2.
- **Nhãn cuối cùng của `F04`:** **`VÁ HỜ`** (NFC).
- **Mức cuối cùng của `F04` ở lượt 2:** **`P3`** (đính chính chỗ `VERDICT.md` bảng lớp ghi mức `P2` của lượt 1 cạnh ghi chú *"0 biểu hiện mở trong phạm vi r2"*).
- **Đánh giá `F11` và `F07`:** **không đổi** (`F11` → `ĐÃ VÁ THẬT`, đóng; `F07` → `VÁ HỜ`, mở ở `P3` với 3 biểu hiện nhỏ đã nêu trong `VERDICT.md`).

## Lý do cơ chế

### 1. Vì sao loại (b) — không được đổi nhãn `F04`

Kiểm từng nhãn còn lại trong bốn nhãn của `PROTOCOL_DA_PHIEN.md` §8 và `ADR-0069` Q5:

- **`ĐÃ VÁ THẬT` — §8.3 không cho phép.** Nguyên văn `docs/PROTOCOL_DA_PHIEN.md` §8.3:
  > *"lớp chỉ được ghi **ĐÃ VÁ THẬT** khi mọi biểu hiện thuộc phạm vi được kiểm độc lập đã đóng, không còn biểu hiện cùng cơ chế do bản vá sinh ra và không còn phần phải đo để đóng lớp. **Thiếu quan sát, cắt acceptance hoặc chuyển biểu hiện ra ngoài scope không được tính là vá.**"*

  Nửa **3a** của `F04` lượt 1 (*hành vi và ca gọi `stop` lần hai lên lượt `mo_coi` thiếu `pid`*) không được giải quyết trong `wp2175 r2`; nó rời khỏi phạm vi chỉ vì `M3.1` chuyển sang `E2b` (`wp2175-r2.md:95-103`, `L186-187`). Vì vậy ghi `ĐÃ VÁ THẬT` trái nguyên văn §8.3 (và `ADR-0068` Q1 mục 4 / `INV-12`).
- **`CHƯA VÁ` — sai thực tế.** 4/5 biểu hiện và nửa **3b** (`song is True` khi thiếu `pid`) đều đã vá thật trong `wp2175 r2` (M2 vế 3 ở A2 `L261-262` + đột biến `L278`; M2 vế 6 ở A2 `L268`; thiếu `pid` kiểm cả ba giá trị `launcher_song` ở A3 `L290`; `tu_choi=True` rc 10 + đột biến `song is not None` ở A3 `L293, L299`; nhánh B3 có điều kiện ở A4 `L205, L305-306`).
- **`VÁ SINH LỖI MỚI` — sai cơ chế.** Phép chia `M3.1` sang `E2b` là *Stable Slice* hợp lệ theo `ADR-0053` và §12; hành vi giữ lại cho lượt thiếu `pid` là hành vi cũ an toàn (`Chan(MA_THAM_SO, "so khong co pid")`), không sinh lỗi mới thuộc lớp `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` trong `wp2175 r2`. Thiếu sót nhỏ ở *Chia packet* (`wp2175-r2.md:102-103`, chưa nhắc mang `F04` vào `hinh_dang_ke_thua` của `E2b`) đã được ghi dưới `F07`.

Vì thế chỉ còn **`VÁ HỜ`** là đúng theo §8.3; `F04` bắt buộc mang sang `findings` của lượt 2 với cùng `id` và `class_slug` theo `ADR-0069` Q5 ràng buộc chéo 1.

### 2. Vì sao định mức `F04` mang sang ở lượt 2 là `P3` (giữ `KET_LUAN: approve`)

1. **`ADR-0069` Q5 trao quyền và trách nhiệm định mức lại theo lượt hiện tại.** Ràng buộc chéo 1 viết nguyên văn:
   > *"Một finding của lượt trước mang nhãn khác `ĐÃ VÁ THẬT` thì lượt này có finding cùng `id`, cùng `class_slug` (finding mang sang); **mức của nó do reviewer lượt này định.**"*

   Lỗi trong `VERDICT.md` là giữ lại mức `P2` của lượt 1 ở cột *"Mức cao nhất"* trong khi nội dung review lượt 2 đã xác nhận không còn lỗi hành vi `P2` nào của `F04` trong phạm vi `r2`.
2. **Tác động còn lại thực tế của `F04` *trên `wp2175 r2`* là `P3`, không phải `P2`.** Mọi biểu hiện nằm trong `wp2175 r2` đã đóng. Biểu hiện `3a` **không thể kích hoạt** trong `wp2175 r2` vì `lenh_stop` không tạo ra lượt `mo_coi` thiếu `pid`. Phần còn lại duy nhất của `F04` tại biên `wp2175 r2` là nghĩa vụ chuyển giao hồ sơ sang `E2b` (bảo đảm `E2b` đưa `F04` phần `3a` vào `hinh_dang_ke_thua` ở đếm 2 theo `ADR-0069` Q3).
3. **Giữ `P2` sẽ gây bế tắc cơ chế với `ADR-0053` và §12 (*Stable Slice*).** Do §8.3 cấm ghi `ĐÃ VÁ THẬT` cho biểu hiện chuyển ra ngoài scope, nếu một biểu hiện đã tách hợp lệ sang packet kế nhiệm buộc phải giữ `P2` ở packet gốc thì theo ràng buộc chéo 1, 2 và 4 của `ADR-0069` Q5, `wp2175` không thể đạt `approve` chừng nào `M3.1` còn ở `E2b` — dù có mở `r3` hay không. Việc tách `Stable Slice` (§12) và định mức `P3` tại lượt 2 (thay vì giữ `P2`) là cách giữ cả §8.3 lẫn `ADR-0069` Q5 lẫn §12 cùng nhất quán. Khi `E2b` tiếp nhận `M3.1`, `F04 (3a)` phải được kiểm lại đúng mức kỹ thuật của nó trong `E2b`.
4. **Không giảm số lớp, không lách `ADR-0060` M1.** `F04` không bị gộp slug và không bị đóng giả `ĐÃ VÁ THẬT`; nó vẫn là một dòng `mo` riêng trong `bang_lop` ở mức `P3`. Theo `ADR-0060` M1 (*"Mỗi P3 hoặc đóng có bằng chứng …, hoặc chủ kho miễn bằng một comment nêu slug finding, SHA, lý do và hướng xử lý"*), trước khi đóng băng/merge `wp2175-r2.md`, **cả `F04` (`P3`) lẫn `F07` (`P3`)** đều phải được chủ kho miễn neo đúng `sha256` `0296c1856c655d23f678c5e13d2b7bebe1c8537ce6e9e78564a2704c51271860` (với `F04`: lý do tách `3a` sang `E2b` hợp lệ theo `ADR-0053`/§12; hướng xử lý đưa `F04` vào `hinh_dang_ke_thua` của `E2b` ở đếm 2), hoặc sửa `F07` ở `r3` (lưu ý nếu `M3.1` vẫn ở `E2b` thì tại `r3`, `F04` vẫn mang nhãn `VÁ HỜ` mức `P3` và vẫn cần miễn theo M1).
5. **Nhất quán với `ADR-0069` Q3 và Q4.1:** Vì `ket_luan` là `approve`, theo Q4.1 (*"Một lớp xuất hiện ở một lượt khi lượt ấy có `ket_luan` khác `approve` và có ít nhất một finding của lớp"*), lượt 2 này **không** tăng bộ đếm `F04` hay `F07` lên lần 4 ở `wp2175` (cả hai giữ đếm 3). Khi mở Issue `E2b`, theo Q3, `F04` (phần `3a`), `F05` và mục `nhip_loi` của `F07` đều vào `hinh_dang_ke_thua` của `E2b` ở đếm **2**.

## Đối chiếu `F11` và `F07` (giữ nguyên)

| `finding_id_truoc` | `class_slug` | Mức r1 | Nhãn r2 | Mức r2 (`findings`) | Ghi chú |
|---|---|---:|---|---:|---|
| `F11` | `bo-sot-ca-va-neo-dot-bien-bi-pha` | P2 | `ĐÃ VÁ THẬT` | *(không mang sang)* | Đóng ở lượt 2 |
| `F04` | `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | `VÁ HỜ` | `P3` | Mang sang theo Q5 mục 1; 0 biểu hiện hành vi mở trong `r2`, phần `3a` chuyển `E2b` |
| `F07` | `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | `VÁ HỜ` | `P3` | Mang sang theo Q5 mục 1; còn 3 biểu hiện P3 nhỏ như `VERDICT.md` |

## Bảng lớp đầy đủ sau phụ lục (đúng phạm vi bản ghi `verdict_lop.v1` lượt 2)

Theo `ADR-0069` Q5 ràng buộc chéo 3 (*"Mọi lớp `mo` ở lượt liền trước cùng `loai` có dòng trong `bang_lop` lượt này. Ngoài các dòng ấy và các lớp có finding, `bang_lop` không có dòng nào khác"*) và `.claude/dev/packet_loop.py` (`_vl_noi_tai` dòng 7970, `_vl_chuyen` dòng 7980), bản ghi `verdict_lop.v1` cho `dac_ta-2` **chỉ có đúng 3 lớp** (tập lớp `mo` của `dac_ta-1` hợp tập lớp có finding ở `dac_ta-2`). Bốn lớp kế thừa từ `wp2149` không có finding trong `dac_ta-1` và không có finding mới trong `dac_ta-2` (`ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` / F02, `dinh-danh-launcher-thieu-ranh-gioi-may` / F06, `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` / F01, `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` / F05) **không** được đưa vào `bang_lop` của bản ghi máy `dac_ta-2`.

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` |
|---|---|---|---|
| `bo-sot-ca-va-neo-dot-bien-bi-pha` | `[]` | `dong` | `null` |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | `["F04"]` | `mo` | `P3` |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | `["F07"]` | `mo` | `P3` |

Kiểm tra nhanh bốn ràng buộc chéo của `ADR-0069` Q5:
1. Finding lượt trước khác `ĐÃ VÁ THẬT` (`F04`, `F07`) đều có mặt trong `findings` lượt 2 cùng `id`, cùng `class_slug`, mức `P3` do reviewer lượt này định — **đạt**.
2. Dòng `bang_lop` là `mo` khi và chỉ khi có ít nhất 1 finding ở lượt 2 (`F04`, `F07` → `mo`, `P3`; `F11` → `dong`, `null`) — **đạt**.
3. Tập lớp trong `bang_lop` đúng bằng hợp lớp `mo` của `dac_ta-1` và lớp có finding ở `dac_ta-2` (3 lớp) — **đạt**.
4. `ket_luan` là `approve` và không dòng `mo` nào có mức `P0`–`P2` (cả hai dòng `mo` đều là `P3`) — **đạt**.

KET_LUAN: approve

## 1. Đối tượng đã xác minh

| Mục | Kỳ vọng | Đo được | Khớp |
|---|---|---|---|
| `HEAD` | `dfd45229ff833429bb2c4d9ae21e0aa793c9ab56` | `dfd45229ff833429bb2c4d9ae21e0aa793c9ab56` | ✔ |
| `tree` | `b899453407eb53a0cbdb194883a5c83206e10ab1` | `b899453407eb53a0cbdb194883a5c83206e10ab1` | ✔ |
| `spec_sha256` | `d99d4eda…55ecba0` | `d99d4eda6573ce20d8c88c0ba0cd5b1cfe26859cbf56d5b4bc27f8b9a55ecba0` | ✔ |
| Diff từ `f99f9a6` | 1 tệp | 1 tệp: `ops/specs/wp2184-r1.md` (+184 dòng); cây làm việc sạch | ✔ |

**Cách đo:** Tôi dựng lại nguyên văn thuật toán M1 trong thư mục nháp ngoài repo (`%TEMP%\rv2184\m1.py`), chạy bằng PyYAML 6.0.3 với `SafeLoader`. Có thêm hai biến thể: một biến thể bỏ `tok.plain` (Đột biến 5), một biến thể dùng `da_tham` toàn cục (Đột biến 8). Tôi chạy nó trên mọi fixture mà đặc tả nêu, trên vài ca biên tôi tự soạn, và trên cả 315 lease trong `ops/leases/` tại `HEAD`.

Kết quả quét 315 lease: **25 vết trong 19 tệp**. Hai vết nằm trong `land_obligations` (`wp1509-r2-g2`, `wp1509-r3-g3`), 23 vết ở trường khác. Con số này khớp đúng §1.2.

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

| ID | class_slug | Mức | Xếp loại | Bằng chứng tự đo |
|---|---|---|---|---|
| F1 | `nghiem_thu_khong_phan_biet_chot` | P2 | **VÁ HỜ** | **Đột biến 5 đã vá thật:** khi bỏ `tok.plain`, hai ca dương `ghi_chu: "ok" #2172` và `- "M8 #2172" # ghi chu` chuyển thành BLOCK, nên đột biến này bị giết và không còn tương đương. Các flow nhiều dòng (`[\n  M8 tren #2172\n]`, `- {\n    muc: dong #2172\n  }`, `cam_tuyet_doi: [\n  Khong cham #668\n]`) đều được `safe_load` đọc ra `dict` và bị M1 chặn.<br>**Phần còn hở:** fixture alias ở A1 (dòng 140) `base: [muc # ghi chu]` + `land_obligations: *b` vẫn là flow MỘT dòng. `yaml.safe_load` ném `ParserError`, vì `]` rơi vào phần chú thích. Fixture này còn thiếu anchor `&b`. Chính nó lại là fixture duy nhất giết Đột biến 8: bản nhiều dòng `base: &b [\n  muc # ghi chu\n]` thì M1 chặn còn biến thể `da_tham` trả `ok`. Viết theo dòng 140 thì không có ca nào giết được Đột biến 8. Dòng này cũng mâu thuẫn với luật tự kiểm ở dòng 135. |
| F2 | `phan_loai_windows_sai_can_cu_m3` | P2 | **ĐÃ VÁ THẬT** | Khối YAML có `windows: required` (dòng 28). §4 đi đúng bước 1→2→3→4 và dừng ở bước 2 nhờ vế "đặc tả khai `windows: required`", khớp ADR-0060 dòng 43–53. M9 nêu đúng luật `ops/**/*.py`, khớp ADR-0060 dòng 164–165. |
| F3 | `mien_cong_dat_truoc_khong_neo` | P2 | **ĐÃ VÁ THẬT** | §4 dòng 174 nay ghi đặc tả không tự cấp hay đặt sẵn miễn cổng nào. Miễn cổng chỉ có sau khi đã có `HEAD40`/`MERGE40`, do chủ kho đăng (hoặc ghi hộ theo ADR-0067) với nhãn `owner_waived`. Không còn mẫu `<HEAD40> K6,K7` đặt sẵn. |
| F4 | `am_tinh_gia_cu_phap_bien` | P3 | **VÁ HỜ** | **Đã bắt được:** `- &a #2172 x`, `- !!str #2172 x`, `ghi_chu: &x #2172`, và alias `land_obligations: *b` (dạng nhiều dòng, nhờ `dang_duyet` gỡ trong `finally`). Ranh giới `? k #2172` đã được khai.<br>**Lỗ mới cùng lớp (âm tính giả):** anchor hoặc tag đứng trước một scalar plain **không rỗng** thì lọt hoàn toàn. Bốn ca đo được, cả bốn đều trả M1=`ok`:<br>- `land_obligations:\n  - &a M8 tren #2172`<br>- `- !!str M8 tren #2172`<br>- `ghi_chu: &x xong PR #2172`<br>- `ghi_chu: !!str xong #2172`<br>Cơ chế: parser đặt `ScalarNode.start_mark` bằng mốc đầu của anchor/tag, còn bảng `ScalarToken` lại khoá theo `tok.start_mark` của chính scalar. Vì vậy phép tra ở trường hợp (i), dòng 93, không bao giờ khớp. Điều này mâu thuẫn với lời khai ở Luật 1: "**mọi** chú thích cùng dòng … trên nút giá trị scalar không nháy". |
| F5 | `can_cu_khong_khop_do` | P3 | **VÁ HỜ** | **Đã neo:** `wp2159-r1.md` được neo vào `ops/wp2159-r1-spec@513edb81…`; `ls-remote` cho đầu nhánh đúng `513edb81b978a215c8cee91d48ad9b784fb251fe`. `wp2172.md` được neo vào `0acde9e8…`. Nhánh `ops/wp2172-spec-r1` không còn trên remote nên băm là thứ định danh duy nhất; tôi không xác minh được object này (fetch và MCP đều bị chặn): **KHÔNG ĐO ĐƯỢC**. Phần giải thích `land_obligations: # …` ở dòng 104 nay đúng cơ chế: nút giá trị là `SequenceNode`, đo cho `ok`.<br>**Còn hở:** §1 dòng 47 vẫn trích tag `luu-tru/ops/wp2172-r2-g1-lease` theo TÊN, không kèm SHA. `ls-remote` đo được tag này trỏ `5251d6ec5cb72d5cc4aa535bb3dcaed5cbb335e0`, nhưng con số ấy chưa được ghi vào đặc tả. |
| F6 | `hanh_vi_bien_chua_khai` | P3 | **ĐÃ VÁ THẬT** | Dòng 78 khai việc bọc mọi ngoại lệ của `yaml.scan`/`yaml.compose` thành `Chan(RC_NOI_DUNG, …)`. Dòng 114 khai thứ tự `rc 8` trước `rc 9`, và lời khai này khớp mã: `lenh_kiem_github` gọi `_doc_yaml(a.tep)` trước `kiem_github` (`ops/lease_publish.py:2829`). A3 có ca khoá cả hai. |

## 3. Finding còn mở

1. **[P2] `nghiem_thu_khong_phan_biet_chot`, `ops/specs/wp2184-r1.md:140`.** Fixture alias `base: [muc # ghi chu]` + `land_obligations: *b` không phải YAML hợp lệ (`ParserError`) và thiếu anchor `&b`.
   - **Hậu quả:** Đột biến 8 (dòng 159) mất ca giết duy nhất, đúng hình dạng lỗi F1 của lượt 1.
   - **Sửa:** dùng `base: &b [\n  muc # ghi chu\n]\nland_obligations: *b\n`. Tôi đã đo dạng này: `safe_load` ra `dict`, M1 chặn ở `land_obligations.[0]`, Đột biến 8 trả `ok`, tức bị giết.
2. **[P3] `am_tinh_gia_cu_phap_bien`, `ops/specs/wp2184-r1.md:86–97`.** Anchor/tag đứng trước scalar plain không rỗng làm lọt cả Luật 1 lẫn Luật 2 (bốn ca ở bảng trên).
   - **Sửa:** khoá bảng `ScalarToken` theo `end_mark.index`, hoặc khi tra thì so `node.end_mark.index` cùng với token scalar trong khoảng `[node.start, node.end]`.
   - Thêm ca `- &a M8 tren #2172` và `ghi_chu: !!str xong #2172` vào A1/A2, kèm một đột biến nhắm đúng điều kiện này.
   - Lớp này đã xuất hiện ở lượt 1 và lượt 2. Nếu nó xuất hiện ở lượt thứ ba thì phải dừng vá theo ADR-0068 Q1 mục 7.
3. **[P3] `can_cu_khong_khop_do`, `ops/specs/wp2184-r1.md:47`.** Tag lưu trữ được trích theo tên mà không có SHA. Nên ghi `luu-tru/ops/wp2172-r2-g1-lease@5251d6ec5cb72d5cc4aa535bb3dcaed5cbb335e0`, hoặc ghi SHA của commit đích sau khi đã bóc tag.

Ngoài ba mục trên, tôi đã soát mọi ca dương mà đặc tả nêu: chú thích thường, chuỗi đã nháy, block scalar, chú thích riêng dòng, chú thích sau khoá, `other: # trong`, flow mapping có `'… #7'`, URL `#2172`, anchor/alias hợp lệ. Cả 11 ca đều trả `ok`, không ca nào bị báo oan. Bản vá không làm phát sinh lỗi mới nào khác.

## 4. Bảng lớp lỗi

| ID | class_slug | Mức | Trạng thái |
|---|---|---|---|
| F1 | `nghiem_thu_khong_phan_biet_chot` | P2 | **Mở** (vá hờ: fixture alias) |
| F2 | `phan_loai_windows_sai_can_cu_m3` | P2 | Đóng |
| F3 | `mien_cong_dat_truoc_khong_neo` | P2 | Đóng |
| F4 | `am_tinh_gia_cu_phap_bien` | P3 | **Mở** (vá hờ: anchor/tag + scalar không rỗng) |
| F5 | `can_cu_khong_khop_do` | P3 | **Mở** (vá hờ: tag không có SHA) |
| F6 | `hanh_vi_bien_chua_khai` | P3 | Đóng |

Tổng: 0 P0 · 0 P1 · **1 P2 mở** · 2 P3 mở. Lượt này không có lớp mới.

## 5. Phân loại Windows theo ADR-0060 M3, kèm M9

**Packet mã (write set `ops/lease_publish.py`, `ops/lease_publish_test.py`):**
1. **Bước 1:** không áp. Đây không phải làn lưu trữ M8, và làn ấy cũng không nhận `ops/specs/**`.
2. **Bước 2:** khớp, vì đặc tả khai `windows: required` (dòng 28). Kết quả **`required`**, dừng ở đây. Không cần dựa vào vế token (`encoding=` …), vốn mới chỉ là phỏng đoán.
3. **Bước 3 và 4:** không xét.

**M9:** `full_mutant_audit` là **`required`**, vì diff chạm `ops/**/*.py`.

Ghi chú cho diff hiện tại, vốn chỉ có tệp đặc tả: đọc theo nghĩa đen thì vế "đặc tả khai `windows: required`" của bước 2 cũng khớp trước bước 3. Vì vậy tôi chốt `required` cho cả packet, không hạ xuống `not_required`.

KET_LUAN: changes_requested

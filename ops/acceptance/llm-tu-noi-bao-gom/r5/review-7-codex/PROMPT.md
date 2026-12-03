# Review offline packet #1604 LLM-TU-NOI-BAO-GOM r5 (ducthangho/tra-luat) — lượt 6 (lời gọi 7/10), reviewer Codex

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `3c09bbd89dd53b4c08d4270f4119863eb38a07c0`
- base_sha: `24d624aa0e043119f8998031c6e70a76e8274b28` (master sau merge PR #1517)
- Đặc tả: `ops/specs/llm-tu-noi-bao-gom-r5.md`. Kiểm sha256 của tệp khớp `spec_hash` trong `ops/leases/llm-tu-noi-bao-gom-r5-g1-claude.yaml`
  (lease r5 thay r4; bia mộ trong lease r4).
- Lượt 1 (`dd40fa0`), lượt 2 (`05c6f00`), lượt 3 (`f8f0ad6`), lượt 4 (`b646a56`) và lượt 5 (reviewed
  `8d3c5757202d79f0ac7ac686df7815f8c18465ec`) trả REQUEST_CHANGES; verdict ở
  `ops/acceptance/llm-tu-noi-bao-gom/r{1,2,3}/review-{1,2,3}-codex/VERDICT.md` và `r4/review-{5,6}-codex/VERDICT.md` (lời gọi 4
  — `r4/review-4-codex` — chết vì đĩa đầy, không verdict). Lượt 3 và lượt 5 kích hoạt Review Rescue Checkpoint; chủ kho đã
  quyết cả hai lần (E3). Diff của lượt vá: `git diff 8d3c5757202d79f0ac7ac686df7815f8c18465ec 3c09bbd89dd53b4c08d4270f4119863eb38a07c0`.
- Issue: #1604.

Đọc `CLAUDE.md` ở gốc kho trước. Diff cần chấm: `git diff 24d624aa0e043119f8998031c6e70a76e8274b28 3c09bbd89dd53b4c08d4270f4119863eb38a07c0`.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Trường `tu_noi`, không bắt buộc trong schema; vắng ⇒ `"là"`.
- Tập từ nối CHO PHÉP đúng `là`, `bao gồm`, `gồm`; lấy từ nối xuất hiện SỚM NHẤT ngoài ngoặc ở phần đầu khoản.
- Gộp bốn lớp từ phép quét kho nền: `:`/`,` quanh từ nối và "Là" hoa sau `:`; thuật ngữ trong một cặp ngoặc kép; câu dẫn
  biến thể + chuẩn hoá NFC; nháy lửng U+2019 + chốt rc 2 trước model. Đổi mã thoát rc 5 → rc 2 cho hai chốt trước model là
  có chủ đích (§2.7).
- Mọi mục §3 "Ngoài phạm vi" của đặc tả, và mọi giới hạn đã khai của packet #1525 (đường thô thu hẹp có chủ đích, chặn oan ký
  tự ngoài danh sách cho phép) là quyết định chủ kho.

## Trọng tâm
0. **Kiểm F2 của lượt 5 đã ĐÓNG bằng phép chạy** (đột biến bỏ NFC / bỏ từng bước trước model / đếm token trong trích dẫn
   phải chết bằng `TinHieuChotCa` của `ca_wp1604_luot5`), và việc gom bước trước model về `llm_route.van_ban_truoc_model`
   (CLI `ops_misc.py` gọi một lần; `so_dieu_tu_tieu_de` tự NFC; đường `.txt` không còn NFC riêng) có đổi hành vi nào trên
   ba nguồn `.txt`, `.docx`, `<số hiệu>` so với `8d3c575` ngoài thứ tự thông báo rc 2.
   **Quyết định chủ kho 03-12-2026 sau checkpoint thứ hai (KHÔNG phải finding):** lượt 5 F1 — điểm .docx đánh số TỰ ĐỘNG mà
   chữ điểm mở bằng nhãn GÕ TAY dạng chữ (`a. ?`, `(a) ?`, `B. ?`) và phần còn lại chỉ có dấu câu — là NỢ ĐÃ KHAI (§3 r5).
   **Quyết định chủ kho 03-12-2026 sau checkpoint (KHÔNG phải finding):** (a) `gồm`/`bao gồm` chỉ nhận khi phần đầu khoản,
   ngoài ngoặc và cụm trích dẫn, có ĐÚNG MỘT token từ nối `là`/`gồm` (mọi hoa thường, theo biên từ) — §2.1 r4; khoản `gồm`
   hợp lệ mà có thêm token bị chặn trước model là cái giá đã chọn, không phải finding. (b) Tiêu đề Điều NFD trên đường
   `<số hiệu>` (lượt 3 F2) là nợ CÓ SẴN trên master của bộ chọn Điều dùng chung, chuyển packet riêng — §3 r4; finding về đúng
   đường ấy chỉ tính khi #1604 làm nó TỆ HƠN so với `24d624a`. Trọng tâm: quy tắc token duy nhất có còn đường NHẬN NHẦM nào
   (token bị che khỏi phép đếm: ngoặc, nháy, dấu tổ hợp, chữ hoa/thường, biên từ, xuống dòng, NBSP), và nhãn điểm có còn
   đếm nhầm là nội dung.
1. Từ nối mới có tạo đường **NHẬN NHẦM** không: một khoản mà ranh giới thuật ngữ/định nghĩa bị tách sai vẫn ra `lech == []`
   (rc 0). Đặc biệt: `gồm`/`bao gồm` nằm TRONG thuật ngữ; `:` trước/sau từ nối; `,` trước từ nối; "Là" hoa; tương tác với
   `_mo_dau_nhieu_ve`, `dau_dong_cho_phep`, đường `.docx` (`doc_dieu_cau_truc`) và đường thô (`tach_khoan`).
2. `_thuat_ngu_nhan`: có cách nào để bỏ ngoặc mà nhận một thuật ngữ khác nguồn không.
3. NFC: có ký tự nào qua NFC trở thành ký tự trong danh sách cho phép mà làm đổi nghĩa/ranh giới (ngoặc, dấu câu, chữ số),
   và văn bản đưa model có còn khớp văn bản đem so không (mọi nguồn: `.txt`, `.docx`, `<số hiệu>`).
4. Chốt trước model (§2.7) có gọi model trong ca nào lẽ ra bị chặn, hoặc chặn oan ca lẽ ra đạt.
5. Chất lượng test: mỗi chốt mới có đột biến bị giết đúng lý do (`TinHieuChotCa` của đúng ca đích); ca nào "có mặt" mà không đo.

## Cách làm
- CHẠY, đừng chỉ đọc: `python scripts/tl_core/llm_route_test.py` (khoảng 5 phút), và tự dựng phản chứng nhỏ bằng Python import
  `scripts/tl_core/llm_route.py`. Mỗi finding phải kèm đầu vào tái hiện được và kết quả quan sát.
- Không sửa tệp nào trong kho ngoài `.review/VERDICT.md`. Không gọi mạng, không gọi model.

## Định dạng `.review/VERDICT.md`
Dòng đầu: `VERDICT: APPROVE` hoặc `VERDICT: REQUEST_CHANGES`. Dòng thứ hai: `Reviewed commit: 3c09bbd89dd53b4c08d4270f4119863eb38a07c0`.
Mỗi finding: mã (F1, F2…), mức P0–P3, lớp (slug), tệp:dòng, mô tả, phản chứng tái hiện, đề xuất sửa. Cuối tệp: bảng tóm tắt
số finding theo mức và danh sách các trọng tâm đã kiểm mà không tìm thấy lỗi.

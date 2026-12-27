# Review offline packet #1604 LLM-TU-NOI-BAO-GOM r7 (ducthangho/tra-luat) — lượt 10 (lời gọi 11/11, lời gọi XÁC NHẬN cuối: chủ kho nâng trần thêm đúng một lời gọi), reviewer Codex

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `d679de4fabf7b0b5e10be8a687a09a34128fa953`
- base_sha: `24d624aa0e043119f8998031c6e70a76e8274b28` (master sau merge PR #1517)
- Đặc tả: `ops/specs/llm-tu-noi-bao-gom-r7.md`. Kiểm sha256 của tệp khớp `spec_hash` trong `ops/leases/llm-tu-noi-bao-gom-r7-g1-claude.yaml`
  (lease r7 thay r6; bia mộ trong lease r6, r5 và r4).
- Lượt 1 (`dd40fa0`), lượt 2 (`05c6f00`), lượt 3 (`f8f0ad6`), lượt 4 (`b646a56`), lượt 5 (`8d3c575`), lượt 6 (`3c09bbd`), lượt 7 (`82e49fe`), lượt 8 (`3a8d0ce`) và lượt 9 (reviewed
  `936c94ced0ab1c1d104d345606be639fc5de21ff`) trả REQUEST_CHANGES; verdict ở
  `ops/acceptance/llm-tu-noi-bao-gom/r{1,2,3}/review-{1,2,3}-codex/VERDICT.md`, `r4/review-{5,6}-codex/VERDICT.md`,
  `r5/review-7-codex/VERDICT.md` và `r6/review-{8,9,10}-codex/VERDICT.md` (lời gọi 4 — `r4/review-4-codex` — chết vì đĩa đầy, không verdict). Lượt 3, 5 và 6 kích hoạt
  Review Rescue Checkpoint; chủ kho đã quyết cả ba lần (E3). Diff của lượt vá: `git diff 936c94ced0ab1c1d104d345606be639fc5de21ff d679de4fabf7b0b5e10be8a687a09a34128fa953` (lượt 9 chỉ được lưu hồ sơ ở `27b9564`, không đổi mã).
- Issue: #1604.

Đọc `CLAUDE.md` ở gốc kho trước. Diff cần chấm: `git diff 24d624aa0e043119f8998031c6e70a76e8274b28 d679de4fabf7b0b5e10be8a687a09a34128fa953`.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Trường `tu_noi`, không bắt buộc trong schema; vắng ⇒ `"là"`.
- Tập từ nối CHO PHÉP đúng `là`, `bao gồm`, `gồm`; lấy từ nối xuất hiện SỚM NHẤT ngoài ngoặc ở phần đầu khoản.
- Gộp bốn lớp từ phép quét kho nền: `:`/`,` quanh từ nối và "Là" hoa sau `:`; thuật ngữ trong một cặp ngoặc kép; câu dẫn
  biến thể + chuẩn hoá NFC; nháy lửng U+2019 + chốt rc 2 trước model. Đổi mã thoát rc 5 → rc 2 cho hai chốt trước model là
  có chủ đích (§2.7).
- Mọi mục §3 "Ngoài phạm vi" của đặc tả, và mọi giới hạn đã khai của packet #1525 (đường thô thu hẹp có chủ đích, chặn oan ký
  tự ngoài danh sách cho phép) là quyết định chủ kho.

## Trọng tâm
0. **Kiểm F1–F2 của lượt 9 đã ĐÓNG bằng phép chạy** (chạy lại đúng phản chứng lượt 9 trên head, cả handler TXT/DOCX/đường
   số hiệu với model stub): F1 — vế trái khoản .docx là giá trị số (`-3`, `(1.5)`) qua `_chi_nhan` + `_RE_GIA_TRI_SO`; chính
   sách khi trùng hình dạng ở §2.9 r7 (giá trị thắng cho số có dấu / có phần thập phân / thập phân trong ngoặc; nhãn thắng cho
   mọi dạng khác) — có nhãn trống nào lọt lại nhờ ngoại lệ này không, có giá trị số nào còn bị chặn oan. F2 — `_dem_ung_vien`
   coi U+2019 giữa hai chữ là chữ của từ — `O’Là`, `G’Gồm` có đạt; hai token thật, nháy rời, nháy chỉ kề một chữ có còn bị
   chặn; offset tách có đổi không. Kiểm thêm: hai đột biến bộ đếm cũ đã re-anchor (`wp1604_l3_dem_trong_ngoac`,
   `wp1604_l5_dem_trong_trich`) còn đo đúng chốt cũ.
   **Quyết định chủ kho 03-12-2026 sau ba checkpoint (KHÔNG phải finding):** (a) nhãn GÕ TAY mọi dạng (chữ hoặc số, một hay
   nhiều cấp: `a. ?`, `(a) ?`, `1.1.2. ?`, `(1.1.2) ?`) trong điểm .docx đánh số tự động mà phần còn lại chỉ có dấu câu là nợ
   đã khai (§3 r5/r6). (b) Bộ chọn Điều của `tl extract` chọn nhầm Điều phụ lục NFC khi tiêu đề đích NFD — nợ có sẵn áp cho MỌI
   từ nối, kể cả `gồm`/`bao gồm` (rc 5 → rc 0 so với `24d624a` là cùng mức phơi nhiễm `là` đã có) — §3 r4/r6, sửa ở packet
   riêng. Finding về đúng hai hình dạng này không tính. Chỉ tính finding NGOÀI hai nợ ấy.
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
Dòng đầu: `VERDICT: APPROVE` hoặc `VERDICT: REQUEST_CHANGES`. Dòng thứ hai: `Reviewed commit: d679de4fabf7b0b5e10be8a687a09a34128fa953`.
Mỗi finding: mã (F1, F2…), mức P0–P3, lớp (slug), tệp:dòng, mô tả, phản chứng tái hiện, đề xuất sửa. Cuối tệp: bảng tóm tắt
số finding theo mức và danh sách các trọng tâm đã kiểm mà không tìm thấy lỗi.

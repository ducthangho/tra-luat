# Review offline packet #1604 LLM-TU-NOI-BAO-GOM r3 (ducthangho/tra-luat) — lượt 3 (lời gọi 3/10), reviewer Codex

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `f8f0ad6eea97a2decdfdd1ad662962f447c48846`
- base_sha: `24d624aa0e043119f8998031c6e70a76e8274b28` (master sau merge PR #1517)
- Đặc tả: `ops/specs/llm-tu-noi-bao-gom-r3.md`. Kiểm sha256 của tệp khớp `spec_hash` trong `ops/leases/llm-tu-noi-bao-gom-r3-g1-claude.yaml`.
- Lượt 1 (`dd40fa0`) và lượt 2 (reviewed `05c6f00de860b8d0a7850aa57c0042f3bc6f4620`) trả REQUEST_CHANGES; verdict nguyên văn ở
  `ops/acceptance/llm-tu-noi-bao-gom/r1/review-1-codex/VERDICT.md` và `ops/acceptance/llm-tu-noi-bao-gom/r2/review-2-codex/VERDICT.md`.
  Diff của lượt vá: `git diff 05c6f00de860b8d0a7850aa57c0042f3bc6f4620 f8f0ad6eea97a2decdfdd1ad662962f447c48846`.
- Issue: #1604.

Đọc `CLAUDE.md` ở gốc kho trước. Diff cần chấm: `git diff 24d624aa0e043119f8998031c6e70a76e8274b28 f8f0ad6eea97a2decdfdd1ad662962f447c48846`.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Trường `tu_noi`, không bắt buộc trong schema; vắng ⇒ `"là"`.
- Tập từ nối CHO PHÉP đúng `là`, `bao gồm`, `gồm`; lấy từ nối xuất hiện SỚM NHẤT ngoài ngoặc ở phần đầu khoản.
- Gộp bốn lớp từ phép quét kho nền: `:`/`,` quanh từ nối và "Là" hoa sau `:`; thuật ngữ trong một cặp ngoặc kép; câu dẫn
  biến thể + chuẩn hoá NFC; nháy lửng U+2019 + chốt rc 2 trước model. Đổi mã thoát rc 5 → rc 2 cho hai chốt trước model là
  có chủ đích (§2.7).
- Mọi mục §3 "Ngoài phạm vi" của đặc tả, và mọi giới hạn đã khai của packet #1525 (đường thô thu hẹp có chủ đích, chặn oan ký
  tự ngoài danh sách cho phép) là quyết định chủ kho.

## Trọng tâm
0. **Kiểm từng finding F1–F6 của lượt 2 đã ĐÓNG bằng phép chạy** (chạy lại đúng phản chứng lượt 2 trên head). Bản vá F1
   bỏ danh sách phủ định, thay bằng quy tắc fail-closed "từ nối đầu là `gồm`/`bao gồm` mà cùng câu còn ứng viên khác ngoài
   ngoặc ⇒ mơ hồ, dừng trước model" (§2.1 r3). Đây là cách executor hiện thực hoá quyết định "từ nối sớm nhất" của chủ kho theo
   hướng chặt hơn; chấm xem nó có nhận nhầm/chặn oan ở đâu (ranh giới câu `.`/`;`, ngoặc, dòng, `:`). F2 (NFD trên đường
   `<số hiệu>`) được executor KHAI là giới hạn độ phủ fail-closed ở §3 r3 vì bộ chọn Điều nằm ngoài write set — đây là lời
   khai của executor, CHƯA phải quyết định chủ kho: nếu thấy có ca nhận nhầm (rc 0 sai) trên đường đó thì vẫn là finding.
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
Dòng đầu: `VERDICT: APPROVE` hoặc `VERDICT: REQUEST_CHANGES`. Dòng thứ hai: `Reviewed commit: f8f0ad6eea97a2decdfdd1ad662962f447c48846`.
Mỗi finding: mã (F1, F2…), mức P0–P3, lớp (slug), tệp:dòng, mô tả, phản chứng tái hiện, đề xuất sửa. Cuối tệp: bảng tóm tắt
số finding theo mức và danh sách các trọng tâm đã kiểm mà không tìm thấy lỗi.

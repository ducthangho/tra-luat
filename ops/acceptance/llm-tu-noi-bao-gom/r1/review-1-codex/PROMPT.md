# Review offline packet #1604 LLM-TU-NOI-BAO-GOM r1 (ducthangho/tra-luat) — lượt 1 (lời gọi 1/10), reviewer Codex

Bạn là reviewer độc lập. Thư mục làm việc là bản sao RỜI của kho, checkout detached đúng commit cần review:

- reviewed_sha: `dd40fa04aff7cb59e045c289c06d15746eee4a9a`
- base_sha: `24d624aa0e043119f8998031c6e70a76e8274b28` (master sau merge PR #1517)
- Đặc tả: `ops/specs/llm-tu-noi-bao-gom-r1.md`. Kiểm sha256 của tệp khớp `spec_hash` trong `ops/leases/llm-tu-noi-bao-gom-r1-g1-claude.yaml`.
- Issue: #1604.

Đọc `CLAUDE.md` ở gốc kho trước. Diff cần chấm: `git diff 24d624aa0e043119f8998031c6e70a76e8274b28 dd40fa04aff7cb59e045c289c06d15746eee4a9a`.

## Quyết định chủ kho đã chốt (KHÔNG phải finding)
- Trường `tu_noi`, không bắt buộc trong schema; vắng ⇒ `"là"`.
- Tập từ nối CHO PHÉP đúng `là`, `bao gồm`, `gồm`; lấy từ nối xuất hiện SỚM NHẤT ngoài ngoặc ở phần đầu khoản.
- Gộp bốn lớp từ phép quét kho nền: `:`/`,` quanh từ nối và "Là" hoa sau `:`; thuật ngữ trong một cặp ngoặc kép; câu dẫn
  biến thể + chuẩn hoá NFC; nháy lửng U+2019 + chốt rc 2 trước model. Đổi mã thoát rc 5 → rc 2 cho hai chốt trước model là
  có chủ đích (§2.7).
- Mọi mục §3 "Ngoài phạm vi" của đặc tả, và mọi giới hạn đã khai của packet #1525 (đường thô thu hẹp có chủ đích, chặn oan ký
  tự ngoài danh sách cho phép) là quyết định chủ kho.

## Trọng tâm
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
Dòng đầu: `VERDICT: APPROVE` hoặc `VERDICT: REQUEST_CHANGES`. Dòng thứ hai: `Reviewed commit: dd40fa04aff7cb59e045c289c06d15746eee4a9a`.
Mỗi finding: mã (F1, F2…), mức P0–P3, lớp (slug), tệp:dòng, mô tả, phản chứng tái hiện, đề xuất sửa. Cuối tệp: bảng tóm tắt
số finding theo mức và danh sách các trọng tâm đã kiểm mà không tìm thấy lỗi.

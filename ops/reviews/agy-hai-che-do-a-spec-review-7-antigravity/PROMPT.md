Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho ĐẶC TẢ ops/specs/agy-hai-che-do-a-r6.md (commit cab9085460b27eb63b97dfb0955af439f88c356a, thư mục hiện tại). KHÔNG sửa tệp, KHÔNG tạo tệp trong cây, KHÔNG commit.
Áp ADR-0068: mỗi finding một class_slug ổn định; luôn kèm bảng lớp. Luật soạn: .claude/skills/soan-spec/SKILL.md.
r5 đã được approve (lượt 6). r6 chỉ đổi nơi lưu thứ tự agy sang tệp riêng (mục 16). Việc:
1. Đọc scripts/tl_core/llm_route.py (tep_thu_tu, thu_tu_hieu_luc, luu_thu_tu, xoa_thu_tu) và xác nhận hay bác lý do ở mục 16 bằng phép đo (có thể chạy thử các hàm ấy với TL_LLM_ORDER_FILE trỏ vào thư mục tạm ngoài cây).
2. diff r5 với r6: có chỗ nào còn nhắc tệp chung / khoá agy / TL_LLM_ORDER_FILE như nơi lưu thứ tự agy không; D1, mục tiêu 2, N3 có nhất quán không; N3 có phép đo làm ĐỎ thật không.
RÀNG BUỘC: không tác vụ nền; mọi lệnh tiền cảnh bọc "timeout 300"; kết luận trong tối đa 15 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí, bằng chứng, đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

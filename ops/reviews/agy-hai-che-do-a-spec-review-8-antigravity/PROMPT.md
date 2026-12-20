Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho ĐẶC TẢ ops/specs/agy-hai-che-do-a-r7.md (commit d0ab16bff3ba313b599ce26ca474aa87b610e0b8, thư mục hiện tại). KHÔNG sửa tệp, KHÔNG tạo tệp trong cây, KHÔNG commit.
Áp ADR-0068: mỗi finding một class_slug ổn định; luôn kèm bảng lớp. Luật soạn: .claude/skills/soan-spec/SKILL.md.
r6 đã được approve (lượt 7). r7 đổi thứ tự dò D3 (models trước /usage), thêm trần thời gian /usage, sửa N14, thêm N18–N19 (mục 17). Việc:
1. Tự đo lại các dòng của bảng mục 17 bằng agy thật có trong PATH (HOME tạm sạch: env -i HOME=<thư mục tạm> PATH="$PATH"; mỗi lệnh bọc "timeout 40", stdin </dev/null; KHÔNG đăng nhập, KHÔNG mở URL). Xác nhận hay bác từng dòng.
2. diff r6 với r7: D3, D4, D5, N14, N18, N19 có nhất quán không; N14/N18/N19 có phép đo làm ĐỎ thật không; còn câu nào trong tệp giả định /usage gọi trước models không.
RÀNG BUỘC: không tác vụ nền; mọi lệnh tiền cảnh bọc timeout; kết luận trong tối đa 15 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí, bằng chứng, đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

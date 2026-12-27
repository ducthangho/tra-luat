Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho ĐẶC TẢ ops/specs/agy-hai-che-do-a-r5.md (commit 5f5bb9575eb82ae13800e7a29265a755afa3a80f, thư mục hiện tại). KHÔNG sửa tệp, KHÔNG tạo tệp trong cây, KHÔNG commit.
Luật soạn: .claude/skills/soan-spec/SKILL.md (L1–L7). Áp ADR-0068: mỗi finding một class_slug ổn định; luôn kèm bảng lớp.
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp hai finding lượt 5 (mục 15: mau_thuan_trang_thai_truoc_dong_bang, d10_lan_vao_quyet_dinh_chu_kho) vào CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT, kèm bằng chứng tự đo (so với ops/specs/agy-hai-che-do-a-r4.md bằng diff).
2. Quét lại toàn tệp tìm câu tự mâu thuẫn còn sót do sửa nhiều lần (các mục tham chiếu chéo D10, mục 13–15, write_set, mục tiêu 1–8, N1–N16).
RÀNG BUỘC: không tác vụ nền; mọi lệnh tiền cảnh bọc "timeout 300"; không chạy "ci_dang_ky_test.py --chay"; kết luận trong tối đa 20 phút.
Đầu ra: finding P0–P3 kèm class_slug, vị trí, bằng chứng, đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

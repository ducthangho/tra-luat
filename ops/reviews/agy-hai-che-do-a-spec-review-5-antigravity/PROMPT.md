Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho ĐẶC TẢ ops/specs/agy-hai-che-do-a-r4.md (commit e57ea8a00524871b7b29ba099d41e13cbf6d0611, thư mục hiện tại).
TUYỆT ĐỐI KHÔNG sửa tệp, KHÔNG commit, KHÔNG tự vá rồi tự approve. Lượt trước reviewer đã tự commit bản vá và tự approve — lượt đó bị loại (mục 14). Chỉ được chạy lệnh đọc và test không ghi vào cây.
Luật soạn: .claude/skills/soan-spec/SKILL.md (L1–L7). Protocol: docs/PROTOCOL_DA_PHIEN.md. Áp ADR-0068: mỗi finding một class_slug ổn định; luôn kèm bảng lớp.
Việc:
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp TỪNG finding lượt 3 (mục 14: co_che_dang_ky_test_loi, write_set_thieu_tep, phep_do_do_gia) vào một trong CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT, kèm bằng chứng tự đo.
2. Kiểm cơ chế mới: test chỉ trong MOI của .claude/dev/ci_dang_ky_test.py, chạy qua bước "python .claude/dev/ci_dang_ky_test.py --chay" có sẵn trong .github/workflows/ci.yml. Đọc mã (chay_moi, phép tìm tệp *_test.py, ke_hoach, trần thời gian, mẫu bằng chứng, Windows) để biết có bảng/tệp nào khác phải sửa mà write_set (mục 3) thiếu không. Có thể thử trên BẢN SAO TẠM ngoài cây (cp -r sang /tmp): tạo agy_route_test.py giả in đúng dòng tổng, thêm mục MOI, chạy ci_dang_ky_test.py xem đạt hay đỏ — mọi sửa chỉ trên bản sao tạm.
3. N13–N16 có phép đo làm ĐỎ thật không.
4. Mâu thuẫn nội tại còn sót từ r3 (ci.yml, DA_NOI, DUONG_NHANH).
Đầu ra: finding P0–P3 kèm class_slug, vị trí, bằng chứng (lệnh + kết quả), đề xuất; bảng lớp. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

RÀNG BUỘC CHẠY (lượt 4 trước bị cắt vì chờ tác vụ nền 50 phút):
- KHÔNG mở tác vụ nền, không chạy lệnh nào ở chế độ background. Mọi lệnh chạy tiền cảnh, mỗi lệnh bọc "timeout 300".
- KHÔNG chạy "ci_dang_ky_test.py --chay" (chạy toàn bộ bộ test, quá lâu). Chỉ được chạy "python .claude/dev/ci_dang_ky_test.py" KHÔNG cờ (kiểm sổ) và đọc mã chay_moi để suy cách --chay xử lý một mục MOI.
- Viết kết luận trong tối đa 25 phút.

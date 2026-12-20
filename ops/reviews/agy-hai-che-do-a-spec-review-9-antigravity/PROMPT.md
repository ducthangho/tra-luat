Bạn là REVIEWER độc lập, CHỈ ĐỌC, cho ĐẶC TẢ ops/specs/agy-hai-che-do-a-r8.md (commit 03b1d587e9e5a71cd9859b6786319f8abaf1c21e). KHÔNG sửa tệp, KHÔNG tạo tệp trong cây, KHÔNG commit.
Áp ADR-0068. r8 chỉ sửa một dòng (bảng mục 17, dòng `agy models --settings`) theo finding lượt 8 (mục 18).
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp finding `phep_do_agy_models_settings_sai_rc` vào CHƯA VÁ / VÁ HỜ / VÁ SINH LỖI MỚI / ĐÃ VÁ THẬT, kèm bằng chứng tự đo (agy thật, HOME tạm sạch, "timeout 40", stdin </dev/null, ghi output ra tệp TẠM NGOÀI cây rồi mới đọc rc — đừng đọc rc qua pipe).
2. diff r7 với r8: có thay đổi nào khác ngoài dòng ấy và mục 18 không.
RÀNG BUỘC: không tác vụ nền; kết luận trong tối đa 10 phút.
Đầu ra: bảng lớp; finding nếu có. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

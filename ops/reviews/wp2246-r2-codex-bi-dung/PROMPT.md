Bạn là Reviewer độc lập (provider codex, họ openai) review ĐẶC TẢ lượt 2 cho packet wp2246, Issue #2246, revision 2.

Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Neo
- Workspace: HEAD 0c1fc4c08fd268e58d8be8b9a2b5359d98e0fc5d. Đặc tả ops/specs/wp2246-r2.md, sha256 5a88340c80fc3478022bbad03783f801d961f8757642d161f2ae62ba5a1f867c. Tự kiểm.
- Bản vá mã đóng băng ops/specs/wp2246/noi-dung-r2.patch, áp lên b890a24b26be7a3602904ea2f1eb4107c1aed50e. Cây đã áp sẵn để bạn chạy: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\cay (ghi được, là bản nháp của bạn).
- Lượt trước: ops/reviews/wp2246-r1-spec-review-1-codex/VERDICT.md và ops/specs/wp2246/review/verdict_lop/dac_ta-1.json. Mục ĐỐI CHIẾU phải có đủ 11 finding M01, M02, F01 tới F09.
- Lời miễn của chủ kho cho #2246: CI Windows, full_mutant_audit, CI hậu merge; chỉ chạy test tập trung; ca đỏ vẫn phải xử lý. Việc miễn là quyết định của chủ kho, không phải đối tượng review; cách đặc tả ghi nó thì có.

Việc cần làm
1. Chạy lại từng phản chứng cũ trên cây mới, rồi tự nghĩ biến thể khác cùng lớp.
2. Đọc trọn phần bản vá khác r1 như review mã: _gd_ban_sp, _gd_kep_mgm, _gd_kep_canh, MUTANTS, cham2181_khoa. Tìm đường cấp điểm oan, mất điểm oan, ca canh xanh mà không đo, hỏng riêng trên Windows.
3. Soát đặc tả với hiện vật: số, băm, nghiệm thu A1 tới A8c, bảng kế thừa (ops/specs/wp2246/r2/ke_thua/dem_lop.py), r2/nghiem_thu.py và r2/pha_nghiem_thu.py.
4. Phân biệt lỗi làm packet không đạt objective với gợi ý làm chặt thêm: loại sau xếp P3 hoặc bỏ.
5. Chạy thử trong F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\cay hoặc F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\nhap, đặt TEMP và TMP vào F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\nhap, dùng "C:\Program Files\Python312\python.exe" -B với PYTHONUTF8=1, mỗi lệnh dưới 5 phút, từng lệnh một. Máy ít RAM. Phép nào không đo được thì ghi KHÔNG ĐO ĐƯỢC.
6. Không sửa workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi, đúng 12 khoá như dac_ta-1.json, với loai "dac_ta", luot 2, doi_tuong "5a88340c80fc3478022bbad03783f801d961f8757642d161f2ae62ba5a1f867c", luc là UTC thật, nguon "wp2246-dac-ta-r2", doi_chieu đủ 11 finding cũ. Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp> --truoc ops/specs/wp2246/review/verdict_lop/dac_ta-1.json và sửa tới khi HỢP LỆ.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, bảng ĐỐI CHIẾU LƯỢT TRƯỚC, từng finding (vị trí, vấn đề, cách tái hiện, cách sửa, phép kiểm), bảng lớp, phần tự đo, phần không đo được. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

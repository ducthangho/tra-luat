Bạn là Reviewer độc lập (provider codex, họ openai), lượt mã 2 HẸP cho packet wp2269, Issue #2269, revision 1, generation 1, lease wp2269-r1-g1-claude.

Bối cảnh: lượt mã 1 của codex đã approve commit 01f4f0064c6db7b7f82cffe6edf53444d91ffbef (0 P0 tới P2, năm P3 F01 tới F05 về bộ test). Sau đó chỉ gộp master vào nhánh để lấy bản sửa CI #2274. Lượt này chỉ hỏi: phép gộp có làm mất hiệu lực kết luận ấy không. "Đột biến" ở đây là mutation testing của unit test. Không có nội dung an ninh mạng.

Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Neo
- Workspace là thư mục đang mở: HEAD 499fa5dc8ed2902aaea987155dcd2b838b7469f9, tree 4a3f7683eb8b2983341fdf2f76c8d7bbc6525e48. Hai cha: 01f4f0064c6db7b7f82cffe6edf53444d91ffbef (ứng viên lượt 1) và 00e216565654515ce00e8fbd8f8046323ea84d82 (origin/master). Tự kiểm.
- Diff so với master chỉ gồm .claude/dev/agy_route.py (5 thêm, 2 xoá) và .claude/dev/agy_route_test.py (41 thêm, 1 xoá).
- Đặc tả: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\wp2269-r1.md, sha256 537d2df2beb35fcdb70e2ae7c08ec82aeacba0322b89921227a082aa235b7e0e. Verdict lượt 1: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\VERDICT-1.md và F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\verdict-1.json.
- Trên máy này, agy_route_test đã chạy ngay trước lượt của bạn trên đúng HEAD: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\win2.log.
- Chủ kho đã miễn năm P3 và ghi nợ ở #2272; miễn CI Windows và full_mutant_audit cho #2269. Miễn không đổi mức finding hay phân loại M3.

Việc cần làm
1. Kiểm hai blob của write set ở HEAD trùng hai blob ở 01f4f006; cây gộp bằng phép gộp tự động của hai cha, không có sửa tay (git merge-tree --write-tree).
2. Đọc thay đổi master mang vào (git diff 01f4f006 HEAD: .github/workflows/ci.yml, ops/ci_duong_nhanh_test.py). Xem chúng có tương tác với hai tệp của packet không.
3. Chạy ca ragy_bam_tep_theo_khoi trên HEAD trong F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\rv (ghi được; đặt TEMP và TMP vào đó; "C:\Program Files\Python312\python.exe" -B, PYTHONUTF8=1). Không cần chạy lại trọn bộ hay bảng đột biến.
4. Xếp từng finding F01 tới F05 của lượt 1 vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo (mã liên quan không đổi thì nêu blob trùng).
5. Không sửa workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Tiêu chí mức: P2 trở lên chỉ khi mã HEAD cho kết quả sai trên một đầu vào hợp lệ mà bạn dựng và chạy được, hoặc một test báo xanh khi chính mã HEAD hỏng. Còn lại: P3.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi, đúng 12 khoá như F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\verdict-1.json, với packet_id "wp2269", loai "ma", luot 2, doi_tuong "499fa5dc8ed2902aaea987155dcd2b838b7469f9", luc là UTC thật, reviewer {"provider":"codex","model_family":"openai"}, nguon "wp2269-ma-r2", doi_chieu theo mẫu của ops/specs/wp2246/review/verdict_lop/dac_ta-3.json trong workspace. Finding còn mở giữ đúng id và class_slug cũ. Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp>.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, mục ĐỐI CHIẾU LƯỢT TRƯỚC, finding mới nếu có, bảng lớp, phần tự đo, phần không đo được, chốt Windows. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

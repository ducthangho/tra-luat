Bạn là Reviewer độc lập (provider codex, họ openai) review mã lượt 1 cho packet wp2269, Issue #2269, revision 1, generation 1, lease wp2269-r1-g1-claude.

Bối cảnh: `.claude/dev/agy_route.py` là công cụ dòng lệnh gọi một CLI có tên agy. Trước khi chạy, nó tính SHA-256 của tệp chương trình agy (khoảng 379 MB) bằng cách đọc trọn tệp, nên chết MemoryError trên máy thiếu RAM. Bản vá đọc từng khối 1 MiB và đổi MemoryError thành lỗi cấu hình. "Đột biến" ở đây là mutation testing của unit test. Không có nội dung an ninh mạng.

Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Neo
- Workspace là thư mục đang mở: HEAD 01f4f0064c6db7b7f82cffe6edf53444d91ffbef, tree 0f52b80ff57dcc34d30bc60bbd25e34af8e3fcb4, cha 9fa3d8521efab83263d13ea6df6efa799e5373a3. Tự kiểm.
- Write set: .claude/dev/agy_route.py (5 thêm, 2 xoá), .claude/dev/agy_route_test.py (41 thêm, 1 xoá).
- Đặc tả chủ kho đã duyệt: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\wp2269-r1.md, sha256 537d2df2beb35fcdb70e2ae7c08ec82aeacba0322b89921227a082aa235b7e0e. Chưa có review đặc tả độc lập: nếu chính luật L1 tới L4 sai hay thiếu thì báo luôn.

Phiên Claude viết cả đặc tả lẫn mã; bạn là người ngoài họ ấy đầu tiên đọc. Họ đã đo trên đúng tree này (Linux): agy_route_test 24/24 ca, 99/99 đột biến; ba bộ launcher_agy_test, launcher_agy_api_test, launcher_agy_run_test rc 0; tệp agy thật: đỉnh cấp phát 2.102.554 byte, băm khớp sha256sum; ruff F không thêm lỗi. Trên máy này, bộ agy_route_test đã chạy ngay trước lượt của bạn: đọc F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\win.log và F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\that.log. Chủ kho miễn CI Windows và full_mutant_audit cho #2269; miễn không đổi phân loại M3.

Việc cần làm
1. Đọc trọn diff, hàm _bam_tep và mọi nơi gọi nó (kể cả qua launcher.py). So từng lệnh bị thay với lệnh cũ; điều kiện nào bị bỏ hay đổi thì chạy thử tình huống nó bảo vệ.
2. Kiểm từng luật L1 tới L4 bằng lệnh tự chạy: tệp rỗng, tệp đúng bội số 1 MiB, tệp có phần dư, tệp vắng, thư mục, lỗi đọc giữa chừng, MemoryError ở lúc mở, đọc, băm.
3. Kiểm ca ragy_bam_tep_theo_khoi và bốn đột biến M1 tới M4: ca có đo thật không, có chập chờn vì tracemalloc hay vì nền không, có đỏ đúng lý do không, có để sót tệp tạm không.
4. Tìm lỗi trên Windows: đường dẫn có dấu, tệp đang bị tiến trình khác mở, bảng mã khi in lỗi.
5. Chạy thử trong F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2269\rv (ghi được): đặt TEMP và TMP vào đó, dùng "C:\Program Files\Python312\python.exe" -B với PYTHONUTF8=1, từng lệnh một vì máy ít RAM, mỗi lệnh dưới 5 phút. Không cần chạy lại trọn bảng đột biến. Phép nào không đo được thì ghi KHÔNG ĐO ĐƯỢC.
6. Không sửa workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Tiêu chí mức: P2 trở lên chỉ khi mã HEAD cho kết quả sai trên một đầu vào hợp lệ mà bạn dựng và chạy được, hoặc một test báo xanh khi chính mã HEAD hỏng. Đột biến sống mà mã HEAD vẫn đúng, diễn đạt, gợi ý làm chặt thêm: P3.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi, đúng 12 khoá như tệp ops/specs/wp2246/review/verdict_lop/ma-1.json trong workspace, với packet_id "wp2269", loai "ma", luot 1, doi_tuong "01f4f0064c6db7b7f82cffe6edf53444d91ffbef", luc là UTC thật, reviewer {"provider":"codex","model_family":"openai"}, nguon "wp2269-ma-r1", doi_chieu []. Trường neo đặc tả dùng revision 1 và băm đặc tả ở trên. Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp>.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, từng finding (vị trí, vấn đề, cách tái hiện, cách sửa, phép kiểm), bảng lớp, phần tự đo, phần không đo được, chốt Windows. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

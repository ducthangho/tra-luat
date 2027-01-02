Bạn là Reviewer độc lập (provider codex, họ openai) review mã lượt 1 cho packet wp2246, Issue #2246, revision 4, generation 1, lease wp2246-r4-g1-google_antigravity.

Bối cảnh: đây là bộ kiểm thử (Python, chạy tại máy) của một kho công cụ quản lý tài liệu. Bản vá làm phép đo mutation testing ổn định hơn: khi một test đỏ vì lỗi môi trường tạm thời (hết đĩa, git không chạy được) thì không được tính là test đã phát hiện đột biến. "Tiêm lỗi" ở đây là fault injection trong unit test: giả lập OSError. Không có nội dung an ninh mạng, không có hệ thống ngoài nào.

Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Neo
- Workspace là thư mục đang mở: HEAD 711721be90375a481189d1df3c73f02c9d2927ea, tree 6bdbfe044bcdb68c378f2256c05d44f046dd8690, cha 5e472a8f7c4ad35089665a2bbd9eb07d7e3522ef. Tự kiểm.
- Write set duy nhất: .claude/dev/packet_loop_test.py (379 thêm, 12 xoá), blob 3407cbe02b41a0337756682dd8d98c431e7ba43e.
- Đặc tả chủ kho đã duyệt: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\ws\ops\specs\wp2246-r4.md, sha256 b8a47605d957bccb70de5c0c2ea3ee760b51c0d21245d2a1bb6f8f676e98fe35. Script nghiệm thu: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\ws\ops\specs\wp2246\r4\. Lượt Codex trước trên r1: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\ws\ops\reviews\wp2246-r1-spec-review-1-codex\VERDICT.md (M01, M02, F01 là về mã).
- F10 của đặc tả (điều kiện cấp lease) do chủ kho xử lý bằng lease, ngoài phạm vi lượt này.

Phân vai: phiên Claude soạn mã; Agy (Gemini) chỉ áp bản vá; bạn là người đầu tiên review mã này ngoài hai họ ấy. Đừng coi review đặc tả là bằng chứng mã đúng.
Đã đo trên ĐÚNG tree này (Linux): NT duong 44/44, bien 25/25, dot_bien 30/30, ca 40/40, ruff F không thêm lỗi. Trên bản gộp với master 0ebd9fb cũng đạt như vậy. Chủ kho miễn cho #2246: CI Windows, full_mutant_audit, CI hậu merge. Miễn không đổi phân loại M3.

Việc cần làm
1. Đọc trọn diff và các hàm nó chạm: chay_suite, _chay_mot_luot, _gd_kep, _gd_ban_sp, _GdGiu, _gd_nap_goc, _gd_ban_test, _gd_doi, _gd_tiem, _gd_kep_mgm, _gd_kep_canh, _sr_nap, cham2181_khoa, bảng MUTANTS.
2. Với M01, M02, F01 của lượt Codex trước: chạy lại cách tái hiện đã ghi trong VERDICT ấy trên mã này.
3. Tìm lỗi thật của mã: (a) lỗi môi trường đơn lẻ vẫn được tính là phát hiện; (b) phát hiện thật bị bỏ oan; (c) test xanh mà không đo gì; (d) mỏ neo đột biến không khớp đúng một chỗ; (e) ảnh hưởng ra ngoài nhóm sr1985_ và gd2065_; (f) rò trạng thái hay tệp tạm; (g) hỏng trên Windows.
4. Ưu tiên chạy script có sẵn (r4\nghiem_thu.py, r4\pha_thu.py, r4\pha_nghiem_thu.py) và sửa thử nhỏ trên bản sao. Ý nào cần viết nhiều mã mới thì mô tả bằng lời để phiên điều phối chạy, ghi rõ là chưa chạy.
5. Chạy thử trong F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\rvm46 (ghi được): chép tệp sang đó, đặt TEMP và TMP vào đó, dùng "C:\Program Files\Python312\python.exe" -B với PYTHONUTF8=1, mỗi lệnh dưới 5 phút, từng lệnh một vì máy ít RAM. Phép nào không đo được thì ghi KHÔNG ĐO ĐƯỢC.
6. Không sửa workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Tiêu chí mức: P2 trở lên chỉ khi mã HEAD cho kết quả sai trên một đầu vào hợp lệ mà bạn dựng và chạy được, hoặc một test báo xanh khi chính mã HEAD hỏng. Đột biến sống mà mã HEAD vẫn đúng, diễn đạt, gợi ý làm chặt thêm: P3.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi, đúng 12 khoá như F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\ws\ops\specs\wp2246\review\verdict_lop\dac_ta-1.json, với packet_id "wp2246", loai "ma", luot 1, doi_tuong "711721be90375a481189d1df3c73f02c9d2927ea", luc là UTC thật, reviewer {"provider":"codex","model_family":"openai"}, nguon "wp2246-ma-r1", doi_chieu []. Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp>.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, bảng M01, M02, F01, từng finding (vị trí, vấn đề, cách tái hiện, cách sửa, phép kiểm), bảng lớp, phần tự đo, phần không đo được, chốt Windows. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

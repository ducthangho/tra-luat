Bạn là Reviewer độc lập (provider codex, họ openai) review ĐẶC TẢ lượt 1 cho packet wp2246, Issue #2246, revision 1, kế nhiệm wp2195.

Áp ADR-0060, ADR-0068 và ADR-0069 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Neo
- Workspace: HEAD 091c695a5407b73edc2219ad20b236bd4f96c4f1. Đặc tả ops/specs/wp2246-r1.md, sha256 fff97a6aa3bd9972e2efb03c5f8499e3f83f7624d07abf0ea9caf2c7eb076470. Tự kiểm.
- Bản vá mã đóng băng ops/specs/wp2246/noi-dung-r1.patch, áp lên b890a24b26be7a3602904ea2f1eb4107c1aed50e. Cây đã áp sẵn để bạn chạy: F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\cay (ghi được, là bản nháp của bạn).
- Verdict review mã của packet trước, gồm M01 tới M04: ops/reviews/wp2195-r3-code-review-1-codex/VERDICT.md.

Việc cần làm
1. Với từng M01, M02, M03, M04: bản vá có sửa THẬT không? Chạy lại phản chứng cũ trên cây mới, và tự nghĩ biến thể khác cùng lớp. Ghi kết luận từng mục.
2. Đọc trọn diff như review mã: sự cố đơn lẻ còn đường nào ra GIET; đột biến thật mất điểm oan; ca canh xanh mà không đo; mỏ neo đột biến không khớp đúng một chỗ; rò trạng thái; hỏng trên Windows; ảnh hưởng nhóm ca khác. Chú ý _gd_ban_sp, _GdGiu, _gd_tiem, _gd_kep_mgm, _gd_kep_canh, _sr_nap, cham2181_khoa.
3. Soát đặc tả: mọi số, băm, lời khai so với hiện vật; nghiệm thu A1 tới A8 có phép nào đạt mà không đo; kế thừa lớp theo ADR-0069 Q3; trần, phạm vi E, write set. Lời khai nào không có bằng chứng thì nêu.
4. Chạy thử trong F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\cay hoặc F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\nhap, đặt TEMP và TMP vào F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2246\nhap, dùng "C:\Program Files\Python312\python.exe" -B với PYTHONUTF8=1, mỗi lệnh dưới 5 phút, từng lệnh một. Hộp cát có thể làm git push cục bộ hỏng; phép nào không đo được thì ghi KHÔNG ĐO ĐƯỢC.
5. Không sửa workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi. Đúng 12 khoá: schema "verdict_lop.v1", packet_id "wp2246", loai "dac_ta", luot 1, doi_tuong "fff97a6aa3bd9972e2efb03c5f8499e3f83f7624d07abf0ea9caf2c7eb076470", luc (UTC thật, YYYY-MM-DDTHH:MM:SSZ), reviewer {"provider":"codex","model_family":"openai"}, nguon "wp2246-dac-ta-r1", ket_luan ("approve" hoặc "changes_requested"), findings (mảng {"id","class_slug","muc"}), doi_chieu [], bang_lop (mỗi class_slug của findings một mục {"class_slug","finding_ids","trang_thai":"mo","muc_cao_nhat_con_mo"}). Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp>.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, bảng M01 tới M04, từng finding (vị trí, vấn đề, cách tái hiện, cách sửa, phép kiểm), bảng lớp, phần tự đo, phần không đo được. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

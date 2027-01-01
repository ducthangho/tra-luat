Bạn là Reviewer độc lập (provider codex, họ openai) review mã lượt 1 cho packet wp2195, Issue #2195, revision 3, generation 1, lease wp2195-r3-g1-google_antigravity.

Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Neo
- Workspace là thư mục đang mở: HEAD e56af527e504456cb6edbcb37838bdeec16efe36, tree 7643c690d992ac5b9a2e7b78b7ddc4eefb6ab1bc, cha c1a018839ce381536be8330ded708785b876ce40. Tự kiểm.
- Write set duy nhất: .claude/dev/packet_loop_test.py (282 thêm, 7 xoá). patch-id --stable phải là 6655eca33a3094992c4576f7cea4fdc49a349cd2.
- Đặc tả đóng băng: __G__\vao\wp2195-r3.md, sha256 40726daab4f25819e21cfe6cd3500f850cc32873bdf2c360d44b1aa1ba740d33 (chủ kho duyệt). Script nghiệm thu NT: __G__\vao\nghiem_thu.py, tiem_nen.py cùng thư mục.
- Đặc tả ghi continuation_base f2745ad6; nền thật của lease là c1a01883 (sau khi PR #2221 của wp2208 merge). packet_loop_test.py ở hai nền khác nhau đúng phần của wp2208. Hãy xét xem bản vá còn đúng trên nền mới không.

Phân vai: phiên Claude soạn mã và đặc tả; Agy (Gemini) chỉ áp bản vá; bạn là người đầu tiên review mã này ngoài hai họ ấy. Đừng coi các lượt review đặc tả trước là bằng chứng mã đúng.

Bằng chứng đã đo trên ĐÚNG tree này (Linux, Python 3.13): NT duong 44/44; duong --nen 11/11 trên nền; bien 25/25; dot_bien 17/17 đột biến gd2065_ với nền xanh trọn; ca 40/40; ruff F không thêm lỗi. Trên Windows đang đo song song ở nơi khác, đừng chờ.
Chủ kho miễn cho riêng #2195: CI Windows, full_mutant_audit, CI hậu merge. Miễn không đổi phân loại M3.

Việc cần làm
1. Đọc trọn diff và các hàm nó chạm: chay_suite, _chay_mot_luot, _gd_kep, _gd_ban_sp, _gd_nap_goc, _gd_ban_test, _gd_doi, _gd_tiem, _co_sap_do, _phan_loai_giet, _gd_kep_mgm, _gd_kep_canh, cham2181_khoa, bảng MUTANTS.
2. Tìm lỗi thật: (a) đường nào một sự cố hạ tầng đơn lẻ vẫn được tính GIET; (b) đường nào một đột biến thật bị mất điểm oan; (c) ca canh xanh mà không đo gì; (d) mỏ neo đột biến không khớp đúng một chỗ, kể cả với ba đột biến mới của wp2208; (e) ảnh hưởng ra ngoài nhóm sr1985_ và gd2065_; (f) rò tệp tạm, trạng thái toàn cục, hay đổi thứ tự ca; (g) điểm hỏng trên Windows.
3. Nếu chạy thử: chép tệp sang __G__\rvma (ghi được), đặt TEMP và TMP vào đó, dùng "C:\Program Files\Python312\python.exe" -B với PYTHONUTF8=1, mỗi lệnh dưới 5 phút. Máy ít RAM nên chạy từng lệnh một. Hộp cát có thể làm git push cục bộ hỏng; phép nào không đo được thì ghi KHÔNG ĐO ĐƯỢC.
4. Không sửa gì trong workspace, không commit, không mạng, không gọi agent khác, không dừng tiến trình của người khác.

Đầu ra
A. Ghi JSON verdict_lop.v1 vào tệp có đường dẫn nêu trong lời gọi. Đúng 12 khoá: schema "verdict_lop.v1", packet_id "wp2195", loai "ma", luot 1, doi_tuong "e56af527e504456cb6edbcb37838bdeec16efe36", luc (UTC thật, YYYY-MM-DDTHH:MM:SSZ), reviewer {"provider":"codex","model_family":"openai"}, nguon "wp2195-ma-r1", ket_luan ("approve" hoặc "changes_requested"), findings (mảng {"id","class_slug","muc"}), doi_chieu [], bang_lop (mỗi class_slug của findings một mục {"class_slug","finding_ids","trang_thai":"mo","muc_cao_nhat_con_mo"}). Kiểm bằng: python .claude/dev/packet_loop.py kiem-verdict <tệp>.
B. Câu trả lời cuối bằng tiếng Việt: kết luận, từng finding (vị trí, vấn đề, cách tái hiện, cách sửa, phép kiểm), bảng lớp, phần tự đo, phần không đo được, chốt Windows. Dòng cuối cùng phải đúng nguyên văn một trong hai dòng sau, không có gì phía sau, không đặt trong khối mã:
KET_LUAN: approve
KET_LUAN: changes_requested

Review mã độc lập `wp2278` r1, lượt 1, Issue #2278, lớp sensitive. Phiên mới, chỉ đọc. Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3. Trả lời tiếng Việt.

Không ghi vào checkout, không dùng mạng, không đọc thông tin xác thực, không commit, push hay merge. Đối tượng chỉ là một tệp test Python và một tệp JSON số đếm; không có phần nào về an ninh.

reviewed_sha 3891dceb87335d5bcdd86d36c442a7939c0aa835
reviewed_tree 1d35fdda5d0bee3b9efc1aa1c7320b9413641a7a
base da4f8ec4606b01255bcc675048ddbfcee17a7841 (cha duy nhất)

Thư mục làm việc là checkout đúng SHA ấy. Thư mục cha có:
- `spec.md`: đặc tả đóng băng, sha256 734d14abb7a8116414cfe4cd81955dab0d3845ca107b0014bd83457658be7ca0. Đọc trọn.
- `agy-bao-cao.md`: báo cáo của Executor (Antigravity). `linux.txt`: số đo của Dispatcher trên Linux. `windows.log`: bài test chạy trên Windows thật ở B (win_b) và H (win_h), cùng máy, cùng lệnh. Tất cả là lời khai cần kiểm, không phải bằng chứng của bạn.
- Trong checkout có ref `refs/heads/wp1915-r2-g4-agy-va` = 5122fad9510ebfb83fb7fa8b935e7f1d4f912090, ứng viên của #1915, packet đang chờ gói này.

Việc cần làm:
1. Tự xác minh HEAD, tree, cha, và diff B..H chỉ đổi `scripts/tl_core/command_registry_test.py`.
2. Chạy `python -B scripts/tl_core/command_registry_test.py`. Sandbox chỉ đọc nên không tạo được bản sao đột biến trên đĩa: đo A3, A4, A6 trong bộ nhớ, ví dụ nạp module bằng `python -B -c`, thay hàm đọc golden hay hằng đường dẫn rồi chạy unittest; A6 lấy số của hai bên bằng `git show`. Ghi rõ cái nào bạn tự đo, cái nào chỉ đọc.
3. Đối chiếu từng luật L1 tới L5 với mã, kèm file:dòng. Tìm con số đếm lệnh nào trong tệp này còn chép cứng và sẽ đỏ khi một packet thêm lệnh hợp lệ.
4. Xét rủi ro chính của thiết kế: cây lệnh và golden trôi cùng nhau thì bài test này còn bắt được gì, và chỗ nào khác trong kho (golden-test, workflow-audit --strict, review diff của golden) giữ phần còn lại. Nói rõ đó có phải mất năng lực so với B không.
5. Kết luận phân loại Windows M3.

Định dạng: danh sách finding (id, mức, class_slug, file:dòng, tái hiện, gợi ý sửa), bảng lớp, giới hạn phép đo, rồi một khối JSON `verdict_lop.v1` theo ADR-0069 Q5: packet_id wp2278, loai ma, luot 1, doi_tuong là reviewed_sha, doi_chieu rỗng, reviewer provider codex và model_family openai. Dòng cuối đúng một trong: KET_LUAN=approve, KET_LUAN=changes_requested, KET_LUAN=blocked.

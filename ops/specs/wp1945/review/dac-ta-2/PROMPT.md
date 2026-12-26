Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 2, của packet wp1945 r2.
Đối tượng: `cay-kho/ops/specs/wp1945-r2.md` tại commit 281b33fd7aaf9baa964551ee8c44c2c09d73fba1, sha256 f74e2f0500410c4bd9c42dee7f3c5323bf64853caa5953e4f66aeb547fea0e5d. Kiểm hai giá trị này trước; lệch thì `blocked`.

Lượt 1 trên r1 còn đúng một finding: F18 P2 (câu lệnh A1). Đọc `cay-kho/ops/specs/wp1945/review/dac-ta-1/VERDICT.md` và `git diff --no-index wp1945-r1.md wp1945-r2.md`. r2 chỉ sửa A1, dòng F18 và dòng lịch sử; bản vá `wp1945/noi-dung.patch` giữ nguyên từng byte. Bằng chứng của lượt 1 cho phần không đổi thì dùng lại được, dẫn nguồn, không đo lại. Phiên soạn đã chạy trọn 147 đột biến trên đúng blob của bản vá này: 147 bị giết (lời khai của phiên soạn).

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F18 vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đo.
2. Trích NGUYÊN VĂN khối lệnh A1 từ đặc tả, chạy trong một bản sao rời, với B là origin/master đã lưu và T là commit dựng từ B cộng bản vá. Đo: cây đúng phải đạt; các đối chứng đã nêu trong A1 phải đỏ. Nêu chỗ nào người thi hành phải đoán khi chạy khối này.
3. Quét cả lớp: còn đường nào làm A1 xanh khi cây commit của T khác cây mong đợi, hay đỏ oan khi T đúng? Hướng nào cần dựng dữ liệu lạ thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC, đừng tự soạn dữ liệu hỏng.
4. Kiểm r2 có mâu thuẫn nội tại mới, sai số hay sai lời khai nào không; đọc lại một lượt G1 tới G5 so với bản vá.
5. Chốt Windows theo đúng thứ tự M3 (được dẫn lại lượt 1 nếu không đổi).

Lượt này không có mạng; đừng gọi GitHub. Mục sổ `khac` cho đường tách được đăng cùng lúc đẩy đặc tả. Chỉ ghi trong sandbox này, không sửa `cay-kho/`, không push. Chạy phép đo dài song song (4 nhân).

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (mới đánh số từ F19), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-2.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1945/review/verdict_lop/dac_ta-1.json`: `luot` 2, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1945/review/dac-ta-2/VERDICT.md`, `luc` là giờ UTC thật; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp1945/review/verdict_lop/dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

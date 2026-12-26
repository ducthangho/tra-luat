Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 1, của packet wp1948 r1.
Đối tượng: `cay-kho/ops/specs/wp1948-r1.md` tại commit 4c2822bd4942c5438070821978f413929b3f5a5d, sha256 4b108356f0df4a4fd7f0ed4b91fcf4cdb0c3257b858a7e7e1699600168b59ada. Kiểm hai giá trị này trước; lệch thì `blocked`.

Packet này tách từ wp1945 theo ADR-0069 Q3 mục 2. Lượt 3 của wp1945 còn F20 P2 (A1 có thể biến lỗi hạ tầng thành "sai nội dung") và F21 P3. Đọc `cay-kho/ops/specs/wp1945/review/dac-ta-3/VERDICT.md` và diff `wp1945-r3.md` với `wp1948-r1.md`. Đổi: A1 thay script bằng một khối lệnh chạy trong bản sao mới với môi trường trống, kết luận đọc từ dòng in ra; câu về 147 đột biến; bảng lớp kế thừa; lịch sử. Bản vá chỉ khác wp1945 ở chuỗi tên packet trong `ops/don_rac_test.py`. Bằng chứng của các lượt trước cho phần không đổi thì dùng lại được, dẫn nguồn, không đo lại. Phiên soạn đã chạy lại trên đúng blob này: 147 đột biến bị giết (sáu mảnh, đủ mọi mục), 75/75 ca, 7/7 tự kiểm (lời khai của phiên soạn).

Ngữ cảnh chấm mức cho A1: B và T do Executor dựng theo đặc tả, và nội dung T còn được Codex review mã độc lập trên exact B..T trước push. Hãy chấm mức theo hậu quả thật trong quy trình ấy; khả năng lý thuyết mà kết cục là "không đo được" không phải là đỏ oan.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. ĐỐI CHIẾU LƯỢT TRƯỚC (trong VERDICT.md): F20, F21 của wp1945 đã xử thật chưa, kèm bằng chứng tự đo; ngắn gọn thêm F18, F19 có hồi quy không. JSON có `doi_chieu` rỗng vì đây là lượt đầu của wp1948.
2. Kiểm `a1-1948.sh` ở gốc sandbox đúng là khối A1 của đặc tả (chỉ thay bốn chỗ điền bằng "$@"), rồi chạy bộ đối chứng có sẵn trong một bản sao rời: `bash thu-a1b.sh <bản sao rời> <a1-1948.sh> <OID origin/master> <noi-dung.patch>` (đường dẫn tuyệt đối; dòng cuối phải là `HONG=0`).
3. Quét cả lớp: còn đường nào để in `A1 DAT` khi cây commit của T khác cây mong đợi, hay in `A1 DO` khi T đúng? Hướng nào cần dựng dữ liệu lạ thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC, đừng tự soạn dữ liệu hỏng.
4. Kiểm đặc tả có mâu thuẫn nội tại mới, sai số hay sai lời khai nào không; đọc lại một lượt G1 tới G5 so với bản vá.
5. Chốt Windows theo đúng thứ tự M3 (được dẫn lại lượt trước nếu không đổi).

Lượt này không có mạng; đừng gọi GitHub. Mục sổ `khac` cho đường tách được đăng cùng lúc đẩy đặc tả. Chỉ ghi trong sandbox này, không sửa `cay-kho/`, không push. Chạy phép đo dài song song (4 nhân).

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (mới đánh số từ F22), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1945/review/verdict_lop/dac_ta-3.json`: `packet_id` wp1948, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1948/review/dac-ta-1/VERDICT.md`, `luc` là giờ UTC thật; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

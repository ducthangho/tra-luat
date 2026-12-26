Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp1945 r3.
Đối tượng: `cay-kho/ops/specs/wp1945-r3.md` tại commit 33af84c413d7373093cc2827bc0243c0d94ac107, sha256 4bbc9d9be7ff440d4d37fe9929087064282ecb3b99b6c2276dfd71fc2dc4c187. Kiểm hai giá trị này trước; lệch thì `blocked`.

Lượt 2 trên r2 còn đúng một finding: F19 P2 (khối lệnh A1 phụ thuộc biến pathspec). Đọc `cay-kho/ops/specs/wp1945/review/dac-ta-2/VERDICT.md` và diff `wp1945-r2.md` với `wp1945-r3.md`. r3 chỉ thay A1 bằng script `wp1945/kiem-a1.py` (là một phần của đặc tả), sửa dòng F18, F19 và dòng lịch sử; bản vá `wp1945/noi-dung.patch` giữ nguyên từng byte. Bằng chứng của lượt 1 và 2 cho phần không đổi thì dùng lại được, dẫn nguồn, không đo lại. Phiên soạn đã chạy trọn 147 đột biến trên đúng blob của bản vá này: 147 bị giết (lời khai của phiên soạn).

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, giữ slug cũ nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1: mức P2 trở lên phải nêu hậu quả cụ thể khi thi hành đúng đặc tả; chỗ chỉ là cách diễn đạt thì P3. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F19 vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đo; ngắn gọn thêm F18 có hồi quy không.
2. Review `kiem-a1.py` như review mã. Chạy bộ đối chứng có sẵn của phiên soạn trong một bản sao rời: `bash thu-a1.sh <bản sao rời> <đường dẫn tuyệt đối kiem-a1.py> <OID origin/master>` (dòng cuối phải là `HONG=0`); kiểm các đối chứng ấy có thật sự dựng đúng thứ nó nói không.
3. Quét cả lớp: còn đường nào để mã thoát 0 khi cây commit của T khác cây mong đợi, hay mã 1 khi T đúng? Mã 2 là không đo được, không phải đỏ oan. Hướng nào cần dựng dữ liệu lạ thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC, đừng tự soạn dữ liệu hỏng.
4. Kiểm r3 có mâu thuẫn nội tại mới, sai số hay sai lời khai nào không; đọc lại một lượt G1 tới G5 so với bản vá.
5. Chốt Windows theo đúng thứ tự M3 (được dẫn lại lượt trước nếu không đổi).

Lượt này không có mạng; đừng gọi GitHub. Mục sổ `khac` cho đường tách được đăng cùng lúc đẩy đặc tả. Chỉ ghi trong sandbox này, không sửa `cay-kho/`, không push. Chạy phép đo dài song song (4 nhân).

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (mới đánh số từ F20), BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-3.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1945/review/verdict_lop/dac_ta-2.json`: `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1945/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp1945/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

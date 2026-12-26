Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 1, của packet wp1901 r2.
Đối tượng: `cay-kho/ops/specs/wp1901-r2.md` tại commit dbb254a4e941323a902dc37002fce1bcadf8e5cd, sha256 6c497a62eabc0db45c71819942f7fc5dee5aedb1867a2bda96c9aae09e34edf9. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG mã bằng blob, nên review này xét thẳng bản vá `cay-kho/ops/specs/wp1901/noi-dung.patch`. `cay-kho/ops/don_rac.py` là mã B; `cay-T/` là cây đã áp bản vá (mã T). `boc.py` là bộ bọc đang chạy trên hai máy Windows (comment 8049878417 của Issue #1901). Luật gốc: `cay-kho/docs/adr/0070-*.md`, mục D6, D8, D9.

Rủi ro chính: lệnh `may --ap-dung` xoá thật thư mục trên máy của chủ kho. Lỗi đáng tìm nhất là mã T xoá thứ mà D8 bắt giữ, xoá mà mất thay đổi chưa sao lưu, hay làm hỏng kho khác. Kế đến là đặc tả mâu thuẫn với bản vá, tiêu chí đo sai hay không đỏ được.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định; dùng lại slug ở mục hinh_dang_ke_thua nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện; chỗ chỉ là cách diễn đạt thì P3. Lỗi đã có sẵn ở B mà T không làm xấu đi thì nêu riêng, nói rõ "có sẵn ở B", và chỉ xếp P2 trở lên nếu đặc tả này khai là đã chữa hoặc T làm nó dễ xảy ra hơn. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Đọc từng mục G1 tới G9 và đối chiếu với mã T. Mục nào mã không làm đúng câu chữ thì là finding.
2. Lần từng đường gỡ thư mục trong `lenh_may`: clone, worktree, thư mục thường, phần sót, bản sao lưu cũ. Với mỗi đường nêu: điều kiện giữ nào đứng trước, sao lưu xảy ra lúc nào, hỏng ở từng bước thì còn lại gì, biên nhận ghi gì.
3. Xét riêng: đường sao lưu nhẹ khi diff rỗng có bỏ sót loại thay đổi nào mà đường cũ của B giữ được không; phép hỏi D8.neo theo lô có cho cùng câu trả lời với B không (tag chú thích, ref trỏ thứ không phải commit, HEAD rời, stash); D8.tuoi bỏ qua `.git` có khớp B không; G7 có bỏ sót kho đang mượn đối tượng trong phạm vi đặc tả khai không; G3 sổ và đường dẫn.
4. Chạy: 12 ca `w*` ở `cay-T` với mã T, rồi với `DON_RAC_MA` trỏ `cay-kho/ops/don_rac.py`; đột biến `w_*` bằng `python3 -B manh.py cay-T <i> <n> w` (chia 4 mảnh chạy song song). Bộ đầy đủ phiên soạn khai 87/87 ca, 170/170 đột biến, 7/7 tự kiểm; chạy lại hết nếu còn giờ (`manh.py cay-T <i> 4`, bốn mảnh, vài phút). Tự thêm vài đột biến của bạn vào mã T trong bản sao rời để tìm chốt không có ca canh.
5. A1: khối trong đặc tả phải trùng `a1-1901.sh` (chỉ khác bốn chỗ điền); chạy với cây đúng và với một cây sai trong bản sao rời. A4: chạy `boc.py` với hai mã.
6. Kiểm A2, A3, A5, mục Thứ tự, Kích thước, Chuyển hai máy: số có đúng không, phép đo có đỏ được không, bước nào không thi hành được không. Số đo Windows nằm ở `cay-kho/ops/specs/wp1901/windows-asus-20261227.txt`; bạn không có Windows, phần ấy ghi KHÔNG ĐO ĐƯỢC.
7. Chốt Windows theo đúng thứ tự M3 của ADR-0060.

Cần dữ liệu lạ để thử một hướng thì dựng kho git thông thường bằng lệnh git; hướng nào phải soạn dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Lượt này không có mạng; đừng gọi GitHub. Không sửa `cay-kho/`, `cay-T/`; thử nghiệm trong bản sao rời ở sandbox; không push. Đặt TMPDIR vào một thư mục trong sandbox.

Với mỗi finding P2 trở lên, đề xuất cách vá theo lớp, kèm đoạn mã ngắn nếu được; đã thử vá trong bản sao rời thì nêu kết quả.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, BẢNG LỚP, FINDING (đánh số từ F01), BẢNG SĂN (ít nhất 6 hướng độc lập, mỗi hướng có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1948/review/verdict_lop/dac_ta-1.json`: `packet_id` wp1901, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1901/review/dac-ta-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

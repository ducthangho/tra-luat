Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp1901 r4.
Đối tượng: `cay-kho/ops/specs/wp1901-r4.md` tại commit 727cbfc3d40667104aba30aeb61accb69f9010a3, sha256 c3fdb6bff494f96d720305ad57226741ded56561c5686d376b7e6d7030db885f. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG mã bằng blob, nên review này xét thẳng bản vá `cay-kho/ops/specs/wp1901/noi-dung.patch`. `cay-kho/ops/don_rac.py` là mã B; `cay-T/` là cây đã áp bản vá (mã T). `boc.py` là bộ bọc đang chạy trên hai máy Windows (comment 8049878417 của Issue #1901). Luật gốc: `cay-kho/docs/adr/0070-*.md`, mục D6, D8, D9. Hai lượt trước: `cay-kho/ops/specs/wp1901/review/dac-ta-1/` (r2) và `dac-ta-2/` (r3, có `GHI-CHU.md`). Bộ thử của hai lượt ấy nằm ở `thu/` (chạy từ `thu/`: `python3 -B .review-tmp/hunt_r3.py <tên>`, `.review-tmp/probes_r3.py <tên>`; mã T ở `thu/cay-T`).
r4 thu hẹp r3: bỏ đường sao lưu nhẹ, về phép dựng lại cả cây của B; đọc lại G1, G3, G4, G5, G7 và các tiêu chí A1, A2, A3, A5.

Rủi ro chính: lệnh `may --ap-dung` xoá thật thư mục trên máy của chủ kho. Lỗi đáng tìm nhất là mã T xoá thứ mà D8 bắt giữ, xoá mà mất thay đổi chưa sao lưu, hay làm hỏng kho khác. Kế đến là đặc tả mâu thuẫn với bản vá, tiêu chí đo sai hay không đỏ được.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, dùng lại slug lượt trước nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện; chỗ chỉ là cách diễn đạt thì P3. Lỗi đã có sẵn ở B mà T không làm xấu đi thì nêu riêng, nói rõ "có sẵn ở B", và chỉ xếp P2 trở lên nếu đặc tả này khai là đã chữa hoặc T làm nó dễ xảy ra hơn. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: xếp TỪNG finding còn mở ở lượt 2 (F01, F02, F05, F07, F08, F09, F11, F12, F14 tới F18) vào đúng một trong bốn nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Chỗ nào đặc tả chọn một giới hạn có ghi rõ (liên kết cứng ở G1, dừng cả lượt ở G5, phần sót có dấu ở G3) thì xét giới hạn ấy có an toàn và được nêu đúng không.
2. Đọc từng mục G1 tới G9 và đối chiếu với mã T. Mục nào mã không làm đúng câu chữ thì là finding.
3. Lần từng đường gỡ trong `lenh_may`: clone, worktree, thư mục thường, bản sao lưu cũ, và thư mục `.dang-xoa-*` do lượt trước để lại. Xét kỹ thứ mới ở r4: `go_cay` (thử lại và trả quyền), `xoa_cay`, `hong`, `nguon_chung` (đọc theo byte, symlink, bắc cầu), điều kiện ra biên nhận ở `main`, `git archive` ra tệp tạm.
4. Chạy: 14 ca `w*` ở `cay-T` với mã T, rồi với `DON_RAC_MA` trỏ `cay-kho/ops/don_rac.py`; đột biến `w_*` bằng `python3 -B manh.py cay-T <i> <n> w` (4 mảnh song song). Bộ đầy đủ phiên soạn khai 89/89 ca, 188/188 đột biến, 7/7 tự kiểm; chạy lại hết nếu còn giờ (`manh.py cay-T <i> 4`). Tự thêm vài đột biến của bạn trong bản sao rời để tìm chốt không có ca canh.
5. A1: khối trong đặc tả phải trùng `a1-1901.sh` (chỉ khác bốn chỗ điền); chạy với cây đúng, cây sai, và cây có mode sai trong bản sao rời. A4: chạy `boc.py` với hai mã.
6. Kiểm A2, A3, A5, mục Thứ tự, Kích thước, Chuyển hai máy: số có đúng không, phép đo có đỏ được không, bước nào không thi hành được không. Số đo Windows ở `cay-kho/ops/specs/wp1901/windows-desktop-20261227-r4.txt`; bạn không có Windows, phần ấy ghi KHÔNG ĐO ĐƯỢC.
7. Chốt Windows theo đúng thứ tự M3 của ADR-0060.

Thứ tự làm: xong mục 1 tới 3 thì ghi ngay kết luận tạm vào `VERDICT.md`, rồi mới chạy bộ đầy đủ. Không cần chạy `scripts/tl.py --selftest`: hai lượt trước đã đo, B và T đỏ cùng một danh sách ca trong sandbox.

Cần dữ liệu lạ để thử một hướng thì dựng kho git thông thường bằng lệnh git; hướng nào phải soạn dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Lượt này không có mạng; đừng gọi GitHub. Không sửa `cay-kho/`, `cay-T/`; thử nghiệm trong bản sao rời ở sandbox; không push. Đặt TMPDIR vào một thư mục trong sandbox.

Với mỗi finding P2 trở lên, đề xuất cách vá theo lớp, kèm đoạn mã ngắn nếu được; đã thử vá trong bản sao rời thì nêu kết quả.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (đánh số tiếp từ F19), BẢNG SĂN (ít nhất 6 hướng độc lập, mỗi hướng có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-3.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1901/review/verdict_lop/dac_ta-2.json`: `luot` 3, `doi_tuong` là sha256 đặc tả r4, `nguon` là `ops/specs/wp1901/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đủ 13 finding của lượt 2; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict --truoc cay-kho/ops/specs/wp1901/review/verdict_lop/dac_ta-2.json dac_ta-3.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

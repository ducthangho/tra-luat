Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 2, của packet wp1901 r3.
Đối tượng: `cay-kho/ops/specs/wp1901-r3.md` tại commit 620345de39396ab8d01dd928600413afb8b342c3, sha256 0d925a32c9044bdbcb0d67e6e900e072183c39cfc960e45f6b076f88a15a99b7. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG mã bằng blob, nên review này xét thẳng bản vá `cay-kho/ops/specs/wp1901/noi-dung.patch`. `cay-kho/ops/don_rac.py` là mã B; `cay-T/` là cây đã áp bản vá (mã T). `boc.py` là bộ bọc đang chạy trên hai máy Windows (comment 8049878417 của Issue #1901). Luật gốc: `cay-kho/docs/adr/0070-*.md`, mục D6, D8, D9. Lượt trước: `cay-kho/ops/specs/wp1901/review/dac-ta-1/VERDICT.md` (F01 tới F13, trên r2); bộ phản chứng của lượt ấy: `pc1/probes.py` (nhận mã T qua biến `PATCHED_DON_RAC`; hai hàm `long_name`, `newline_ledger` gọi tới phần sổ đã bỏ, phải sửa probe).

Rủi ro chính: lệnh `may --ap-dung` xoá thật thư mục trên máy của chủ kho. Lỗi đáng tìm nhất là mã T xoá thứ mà D8 bắt giữ, xoá mà mất thay đổi chưa sao lưu, hay làm hỏng kho khác. Kế đến là đặc tả mâu thuẫn với bản vá, tiêu chí đo sai hay không đỏ được.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, dùng lại slug lượt trước nếu cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện; chỗ chỉ là cách diễn đạt thì P3. Lỗi đã có sẵn ở B mà T không làm xấu đi thì nêu riêng, nói rõ "có sẵn ở B", và chỉ xếp P2 trở lên nếu đặc tả này khai là đã chữa hoặc T làm nó dễ xảy ra hơn. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: xếp TỪNG finding F01 tới F13 vào đúng một trong bốn nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo (chạy lại probe và thử biến thể khác trong cùng lớp).
2. Đọc từng mục G1 tới G9 và đối chiếu với mã T. Mục nào mã không làm đúng câu chữ thì là finding.
3. Lần từng đường gỡ trong `lenh_may`: clone, worktree, thư mục thường, bản sao lưu cũ, và thư mục `.dang-xoa-*` do lượt trước để lại. Xét kỹ thứ mới ở r3: điều kiện đi đường sao lưu nhẹ; `khong_thay`; `nguon_chung` (gitdir, commondir, alternates bắc cầu, worktree); `hong` khi lỗi kép; bỏ sổ `dang-xoa.lst`; nhánh bắt lỗi ở `main`; phép thử lại của `go_cay`.
4. Chạy: 14 ca `w*` ở `cay-T` với mã T, rồi với `DON_RAC_MA` trỏ `cay-kho/ops/don_rac.py`; đột biến `w_*` bằng `python3 -B manh.py cay-T <i> <n> w` (4 mảnh song song). Bộ đầy đủ phiên soạn khai 89/89 ca, 184/184 đột biến, 7/7 tự kiểm; chạy lại hết nếu còn giờ (`manh.py cay-T <i> 4`). Tự thêm vài đột biến của bạn trong bản sao rời để tìm chốt không có ca canh.
5. A1: khối trong đặc tả phải trùng `a1-1901.sh` (chỉ khác bốn chỗ điền); chạy với cây đúng, cây sai, và cây có mode sai trong bản sao rời. A4: chạy `boc.py` với hai mã.
6. Kiểm A2, A3, A5, mục Thứ tự, Kích thước, Chuyển hai máy: số có đúng không, phép đo có đỏ được không, bước nào không thi hành được không. Số đo Windows ở `cay-kho/ops/specs/wp1901/windows-asus-20261227-r3.txt`; bạn không có Windows, phần ấy ghi KHÔNG ĐO ĐƯỢC.
7. Chốt Windows theo đúng thứ tự M3 của ADR-0060.

Cần dữ liệu lạ để thử một hướng thì dựng kho git thông thường bằng lệnh git; hướng nào phải soạn dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Lượt này không có mạng; đừng gọi GitHub. Không sửa `cay-kho/`, `cay-T/`; thử nghiệm trong bản sao rời ở sandbox; không push. Đặt TMPDIR vào một thư mục trong sandbox.

Với mỗi finding P2 trở lên, đề xuất cách vá theo lớp, kèm đoạn mã ngắn nếu được; đã thử vá trong bản sao rời thì nêu kết quả.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (đánh số tiếp từ F14), BẢNG SĂN (ít nhất 6 hướng độc lập, mỗi hướng có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-2.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1901/review/verdict_lop/dac_ta-1.json`: `luot` 2, `doi_tuong` là sha256 đặc tả r3, `nguon` là `ops/specs/wp1901/review/dac-ta-2/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đủ F01 tới F13; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

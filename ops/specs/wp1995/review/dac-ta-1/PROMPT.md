Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 1, của packet wp1995 r1.
Đối tượng: `cay-kho/ops/specs/wp1995-r1.md` tại commit 0812dc0f45edffbce6df5bc55763ea04f9ccada3, sha256 058f9333e824e0d6218aaf5afc4b82a18d8e13bfa1488c9d86ddb169cb689a1a. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG mã bằng blob, nên review xét thẳng bản vá `cay-kho/ops/specs/wp1995/noi-dung.patch` (151 dòng thêm). `cay-kho/ops/don_rac.py` là mã B; `cay-T/` là cây đã áp bản vá. `boc.py` là bộ bọc đang chạy trên hai máy Windows. Packet tách từ wp1901; hồ sơ: `cay-kho/ops/specs/wp1901/DUNG-VA-TACH.md` và `cay-kho/ops/specs/wp1901/review/dac-ta-3/VERDICT.md` (F22, F23). Luật: `cay-kho/docs/adr/0070-*.md`, `0060-*.md`, `0068-*.md`, `0069-*.md`.

Rủi ro chính: `don_rac.py` xoá thật nhánh, PR và thư mục. Lỗi đáng tìm nhất là bản vá làm công cụ xoá thứ mà B không xoá (vd dùng gương chưa khớp, hiểu sai phản hồi REST thành "Issue đã đóng"). Kế đến là đặc tả nói khác bản vá, tiêu chí đo sai hay không đỏ được.

Áp ADR-0060 và ADR-0068. Mỗi finding một class_slug ổn định; lớp đã có ở mục hinh_dang_ke_thua thì dùng đúng slug ấy, nhưng chỉ khi đúng là cùng lớp. Quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện; chỗ chỉ là cách diễn đạt thì P3. Lỗi có sẵn ở B mà T không làm xấu đi thì nêu riêng, và chỉ xếp P2 trở lên nếu đặc tả khai là đã chữa. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Đối chiếu G1 tới G4 với mã T, từng câu chữ.
2. Chạy từng ca trong ba ca `w0*` ở `cay-T` với mã T, rồi với `DON_RAC_MA` trỏ `cay-kho/ops/don_rac.py`; đột biến mới bằng `python3 -B manh.py cay-T <i> 4 w` (i = 0 tới 3, chạy song song). Tự thêm vài đột biến trong bản sao rời để tìm chốt không có ca canh.
3. Phân loại lỗi REST: những loại ngoại lệ nào `urlopen` và `read` có thể ném mà vẫn lọt khỏi G3; phản hồi nào làm thư mục bị coi là được phép gỡ sai.
4. A1: khối trong đặc tả trùng `a1-1995.sh` (chỉ khác bốn chỗ điền); chạy với cây đúng, cây sai, mode sai, trong bản sao rời. A4: chạy phần `--help`; phần chạy trên kho thật cần mạng thì KHÔNG ĐO ĐƯỢC, thay bằng kho cục bộ.
5. Kiểm A2, A3, A5, Kích thước, thẩm quyền (`pham_vi_e`, E2): số có đúng không, phép đo có đỏ được không. Chốt Windows theo đúng thứ tự M3. Số đo Windows ở `cay-kho/ops/specs/wp1995/windows-asus-20261227.txt`; bạn không có Windows.
6. Ghi ngay kết luận tạm vào `VERDICT.md`, rồi mới chạy bộ đầy đủ: `python3 -B manh.py cay-T <i> 4`, bốn mảnh song song. Không cần chạy `scripts/tl.py --selftest`.

Hướng nào phải soạn dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Lượt này không có mạng; đừng gọi GitHub. Không sửa `cay-kho/`, `cay-T/`; thử nghiệm trong bản sao rời ở sandbox; không push. Đặt TMPDIR vào một thư mục trong sandbox.

Finding P2 trở lên: đề xuất cách vá theo lớp, kèm đoạn mã ngắn nếu được.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, BẢNG LỚP, FINDING (từ F01), BẢNG SĂN (ít nhất 6 hướng độc lập, mỗi hướng có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-1.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp1901/review/verdict_lop/dac_ta-1.json`: `packet_id` wp1995, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1995/review/dac-ta-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

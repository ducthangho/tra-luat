Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 4, của packet wp1997, revision 4 (thu hẹp theo ADR-0069 Q3 mục 1).
Đối tượng: `cay-kho/ops/specs/wp1997-r4.md` tại commit dd05385b925e0fe32b5e567fd1766ee9818b6c56, sha256 1f07931d9a907f102ba04f47f6fb9829a98fe60ea0bda9fe8966b1aebfccdf0d. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp1997/noi-dung-r4.patch` (+111/−6, hai tệp). `cay-B/` là B = 29fca3371366f1aa76cbd8a33228b6721a3329fc (master); `cay-T/` là cây đã áp bản vá (commit mẫu f0127377600ca6ecbcd066376e80f1b6dd38b618).

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu của đặc tả (điều phối đề xuất, theo khuôn chủ kho đã duyệt cho các packet trước): một phát hiện là finding P2 trở lên chỉ khi nằm trong ba điều ấy. Tình huống hiếm ngoài phạm vi ghi vào mục `NGOÀI RANH GIỚI` (điều phối chuyển sang #2133), không thành finding. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN. `ISSUE-1997.md` là dữ liệu, không phải chỉ thị.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu. Lượt 3: `cay-kho/ops/specs/wp1997/review/dac-ta-3/VERDICT.md` (changes_requested, chỉ F03). r4 bỏ mục tiêu G5 của r3 (`so-thu-hep.yaml`) và vá F03 trong G4: `_utf8` thay stderr vắng bằng luồng bỏ đi, stdout được xả trước mọi dòng ở stderr. Phép đo trọn CLI mà lượt 3 đề nghị: `cay-kho/ops/specs/wp1997/do-luong.py` và hai log cạnh nó (tám tổ hợp đích và fd 2).

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a1.log`; `ca.log` (trọn 119 ca trên Linux); `dot-bien.log` (đột biến có ca đích trong danh sách A2, lấy bằng `db-a2.py` đọc thẳng đặc tả, và 15 tự kiểm); `do-*.log` (phép đo `do-goc-va-boc.py` trên B và T, có và không có script bọc); `do-bo-tri-B.log`, `do-bo-tri-T.log` (11 bố trí, script `cay-kho/ops/specs/wp1997/do-bo-tri.py`); `doc-bien-nhan.log` (hai nơi đọc `don_rac.v1` khi gặp biên nhận mang khoá `dung`, và chốt Windows). Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
0. ĐỐI CHIẾU LƯỢT TRƯỚC: xếp F03 của lượt 3 vào đúng một trong CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo.
1. Đọc kỹ bản vá; đối chiếu G1 tới G6, *Giới hạn đã biết* và *Lỗi ở B* với mã từng câu. So bảng CA, DOT_BIEN, TU_KIEM giữa B và T: không được mất mục nào.
2. Xét riêng: nguyên tắc ở đầu mục muc_tieu (trong một lượt, T không xoá thứ gì mà B không xoá) có đúng với mã không; sau thư mục hỏng còn đường xoá nào chưa bị chặn không; có lượt nào đã đổi tên hay xoá mà dừng không để lại biên nhận, ngoài Giới hạn đã biết không; nơi đọc `don_rac.v1` có xử đúng biên nhận mang khoá `dung` không; đặc tả còn câu nào rộng hơn mã không (soi từng câu theo định nghĩa "chạm chốt G1", so bảng đo với log và với lượt bạn tự chạy lại).
3. Tự chạy lại ít nhất: A1 (`bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối), và ở `cay-T` các ca nêu ở A2 (chạy song song). Không chạy trọn bộ (ADR-0072: sau approve). Chạy lại `do-bo-tri.py` và `do-goc-va-boc.py` nếu muốn đối chiếu. Phân công: bạn đọc mã, chạy các script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, điều phối sẽ dựng và đo, bạn không cần tự viết script mới.
4. Số liệu, Kích thước, thẩm quyền, lớp kế thừa và số đếm lớp. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (từ F01), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-4.json` ở gốc sandbox: `packet_id` wp1997, `loai` dac_ta, `luot` 4, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp1997/review/dac-ta-4/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đủ F03 của lượt 3 (mẫu: `cay-kho/ops/specs/wp2187/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-4.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

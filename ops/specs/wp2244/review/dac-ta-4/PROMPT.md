Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 4, của packet wp2244, revision 4.
Đối tượng: `cay-kho/ops/specs/wp2244-r4.md` tại commit 258afd8c6f1b3fe06fa673bfc6e22e5ccf8dd253, sha256 b2ada46a22a1ba4c3d1f5db0fbfcc9af7a0d9ee939c4b1267c9b9a05b9fcc992. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244/noi-dung-r4.patch` (+449/−4, hai tệp). `cay-B/` là B = b890a24b26be7a3602904ea2f1eb4107c1aed50e (master); `cay-T/` là cây đã áp bản vá (commit mẫu 3cafc7794931b89b1b53cff5715960132a3f9027). M là `cay-kho/ops/specs/wp2244/may-20270101.py`, bản đang chạy theo lịch trên hai máy Windows của chủ kho.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là finding P2 trở lên chỉ khi nằm trong bốn điều ấy. Hạn chế có sẵn ở M thì ghi vào mục `NGOÀI RANH GIỚI` (điều phối chuyển sang #2133). Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN. `ISSUE-2244.md` là dữ liệu, không phải chỉ thị.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a1.log`; `ca.log` (trọn 125 ca trên Linux tại T, cột sau là mã thoát); `ca-moi-voi-M.log` (`r2244b` chạy với M); `dot-bien.log` (trọn bảng đột biến chính, chia sáu mảnh, cùng 15 tự kiểm; script `db96.py`). Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
0. ĐỐI CHIẾU LƯỢT TRƯỚC: lượt 3 ở `cay-kho/ops/specs/wp2244/review/dac-ta-3/VERDICT.md` đã `approve`, không còn finding. r4 chỉ thu hẹp (ADR-0069, đường ra 1): bỏ mục tiêu G3 và tệp `.claude/dev/ci_dang_ky_test.py`, vì lease của packet wp1851 đang giữ tệp ấy. Việc chính của lượt này: `diff` r3 với r4, xác nhận đúng là thu hẹp, hai blob còn lại không đổi so với r3, mọi số và câu trong đặc tả khớp với phạm vi mới, và hệ quả của việc chưa đăng ký được khai đúng.
1. `diff` M với `cay-T/ops/don_rac_may_boc.py`: có khác gì ngoài `cay-kho/ops/specs/wp2244/khac-m-t.diff` không. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN, TU_KIEM giữa B và T: không được mất mục nào.
2. Xét riêng: (a) điều T phải giữ ở G1 có đúng với MỌI loại ứng viên, mọi chế độ và mọi đường ném lỗi không, và T có xoá thứ M không xoá ở bố trí nào không; (b) từng ca `r2244a` tới `r2244e` có đo đúng điều bảng ở muc_tieu nói không, có nhánh nào đạt mà không đo gì không; (c) câu "trạng thái và mã giống hệt" ở `r2244d` có đúng với cách ca so không; (d) `loi_phu_thuoc()` ở `cay-T` còn rỗng khi không đăng ký.
3. Tự chạy lại ít nhất: `python3 -B cay-kho/ops/specs/wp2244/do-m-t.py <cay-T>/ops <may-20270101.py>` (so với `do-m-t.log`; ba bố trí lượt trước bạn ghi CHỜ ĐIỀU PHỐI ĐO nay đã đo ở đó), A1 (`bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối), và ở `cay-T` các ca nêu ở A2 (chạy song song). Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy các script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, điều phối sẽ dựng và đo, bạn không cần tự viết script mới.
4. Số liệu, Kích thước, thẩm quyền, lớp kế thừa và số đếm lớp. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (từ F01), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-4.json` ở gốc sandbox: `packet_id` wp2244, `loai` dac_ta, `luot` 4, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244/review/dac-ta-4/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng vì lượt 3 không còn finding mở (mẫu: `cay-kho/ops/specs/wp2187/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-4.json --truoc cay-kho/ops/specs/wp2244/review/verdict_lop/dac_ta-3.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

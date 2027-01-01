Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 2, của packet wp2244-p2d, revision 2.
Đối tượng: `cay-kho/ops/specs/wp2244-p2d-r2.md` tại commit 653f206409a51b0d0ec150034e0afb7249491b18, sha256 f8422bf7601adf7f2c1a6843638604bb3547fc9ef6d0abc3b4d4c6ced2baa3bd. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244-p2d/noi-dung-r2.patch` (+298/−29, hai tệp). `cay-B/` là B = 0ebd9fb76bb022c948828cd01e5e3484403f527d (`master`); `cay-T/` là cây đã áp bản vá (commit mẫu a16d28c9a2987fadaaf3df345dc0d4af7ed98efb).

Chủ kho đã quyết dừng wp2244-p2c và gộp phần việc của nó vào revision này, nên B lùi về `master` và diff gồm cả phần của gói ấy. Lượt trước của packet này: `cay-kho/ops/specs/wp2244-p2d/review/dac-ta-1/VERDICT.md` (F01, F02, F03), mục sổ `so-xet-lai-1.yaml`. Lượt review mã của p2c: `cay-kho/ops/specs/wp2244-p2c/review/ma-1/VERDICT.md` (F08), mục sổ `so-tach.yaml` cạnh đó. Ba thay đổi so với r1 ngoài phần gộp: bỏ luật giữ theo cờ index; mọi `git diff` của chốt chạy trên index tạm vì lệnh ấy tự ghi lại index; các giới hạn được khai rõ ở muc_tieu. G2, G3, G4 là nợ ở #2133.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là P2 trở lên chỉ khi nằm trong bốn điều ấy. Hạn chế có sẵn ở B thì ghi vào mục `NGOÀI RANH GIỚI`. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a2.log`, `db96.py`, `boc-M.py` (script bọc ở B), `bo-tri-la.log` (mười hai bố trí lạ đo trên T bằng `soi10.py`: index rỗng, `add -N`, `rm --cached`, split index, cây lấy một phần, tên lạ; cột cuối là byte index thật có đổi không). Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
1. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN giữa B và T với mục P3.
2. P1: `ben_trong` và hai chỗ gọi nó. Còn bố trí nào một kho git (nhận qua tên `.git`) hay phần sót nằm trong ứng viên, kể cả ở chính tầng gốc, mà ứng viên vẫn bị xoá không; có clone, worktree hay thư mục thường bình thường nào bị giữ mãi vì P1 không; junction và liên kết; `m.con_moi` được trả lại đúng trên mọi đường ra.
3. P2: `sua_bi_che`. Còn bản đã add nào mất mà không nằm trong gói sao lưu, trong phạm vi các giới hạn đã khai; index tạm thứ hai dựng qua `update-index --index-info` có đúng với mọi stage, kho con, tên tệp lạ, sparse-index, index rỗng không; clone bình thường nào bị giữ nhầm hay làm dừng lượt (đổi tên, tệp mới, intent-to-add, worktree, tên trùng ref hay bắt đầu bằng gạch). Windows đọc mã.
4. P0 (phần sót) và từng ca `r2244b`, `r2244e`, `r2244f`, `r2244g`, `r2244h`, `r2244i` có đo đúng điều bảng nói không, có nhánh nào đạt mà không đo gì không.
5. Tự chạy lại: A1 (`bash cay-kho/ops/specs/wp2244-p2d/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, và đột biến của nó); ở `cay-T` chín ca nêu ở A2 (chạy song song), đột biến `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`. Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, không cần tự viết script mới.
6. Số liệu, Kích thước, thẩm quyền, lớp kế thừa. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC (F01, F02, F03 theo bốn nhãn của PROTOCOL §8, kèm bằng chứng tự đo; nêu thêm F06, F08 của p2c), FINDING (mới thì từ F04), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-2.json` ở gốc sandbox: `packet_id` wp2244-p2d, `loai` dac_ta, `luot` 2, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244-p2d/review/dac-ta-2/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đối chiếu với `cay-kho/ops/specs/wp2244-p2d/review/verdict_lop/dac_ta-1.json` (mẫu: `cay-kho/ops/specs/wp2244-p2c/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp2244-p2d/review/verdict_lop/dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

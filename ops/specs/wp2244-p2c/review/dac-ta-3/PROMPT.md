Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp2244-p2c, revision 3.
Đối tượng: `cay-kho/ops/specs/wp2244-p2c-r3.md` tại commit daf2369f5e04c78956bde1f2dd5491c24d02be56, sha256 936cf63c4f75ae56886f1bdbe19015c89bb2d2fd103b9671bb042a9a0d21c8b3. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244-p2c/noi-dung-r3.patch` (+230/−29, hai tệp). `cay-B/` là B = 404dc4ee2d8ebdb91f35f0262a2e9011d89b7b90; `cay-T/` là cây đã áp bản vá (commit mẫu 61444721db01e1ce3e2a9bc556c52a4178e5729c).

Lượt trước: `cay-kho/ops/specs/wp2244-p2c/review/dac-ta-2/VERDICT.md`, bản ghi `review/verdict_lop/dac_ta-2.json`; mục sổ xét lại cách làm `so-xet-lai-2.yaml` cùng thư mục, đã đăng lên Issue #2244 trước lượt này. Trước khi kết luận, xếp TỪNG finding F03, F05 (và nêu nếu F01, F02, F04 mở lại) vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo hay tự đọc. Chủ kho đã đồng ý thu hẹp còn hai việc; G2, G3, G4 là nợ ở #2133.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là P2 trở lên chỉ khi nằm trong bốn điều ấy. Hạn chế có sẵn ở B thì ghi vào mục `NGOÀI RANH GIỚI`. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a2.log`, `db96.py`, `boc-B.py`. Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
1. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN giữa B và T với mục P4.
2. P2 và P3: hai chốt nay nằm trong `chot_them` và `con_moi` đã thay; chúng đứng trước mỗi lần xoá thật. Còn đường nào một clone có phần sửa bị index che, hay một kho git hoặc phần sót nằm bên trong, mà vẫn bị xoá không, trong phạm vi các giới hạn đã khai; có clone hay thư mục bình thường nào bị giữ mãi vì hai chốt mới không (đổi tên, tệp đã add, cây lấy một phần, sparse-index, worktree có tệp `.git` của chính nó).
3. P1 và `boc`: thứ tự chốt, việc bỏ `a.hong` và hàm `chay`, `Giu` ném qua thân hàm của công cụ, đường lỗi của hai chốt mới ở lượt khô và lượt áp dụng, ở chế độ theo packet; Windows đọc mã (`os.walk` qua đường `\\?\`, junction, `relpath`, Python 3.11 tới 3.13).
4. Từng ca `r2244b`, `r2244e`, `r2244f`, `r2244g`, `r2244h` có đo đúng điều bảng nói không, có nhánh nào đạt mà không đo gì không.
5. Tự chạy lại: A1 (`bash cay-kho/ops/specs/wp2244-p2c/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, và đột biến của nó); ở `cay-T` tám ca nêu ở A2 (chạy song song), đột biến `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`. Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, không cần tự viết script mới.
6. Số liệu, Kích thước, thẩm quyền, lớp kế thừa. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (mới thì từ F06), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-3.json` ở gốc sandbox: `packet_id` wp2244-p2c, `loai` dac_ta, `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244-p2c/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` cho mọi finding của lượt 2 (mẫu: `cay-kho/ops/specs/wp2244-p2a/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp2244-p2c/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

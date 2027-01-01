Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp2244-p2a, revision 3.
Đối tượng: `cay-kho/ops/specs/wp2244-p2a-r3.md` tại commit 4bc0a5e9dc5064219f7cb3b3cb504b39e910e2e9, sha256 1707386274c50e42236a6324ef81f04e9bcc17b944c551e507b6adc06d7f1520. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244-p2a/noi-dung-r3.patch` (+216/−58, hai tệp). `cay-B/` là B = 2e5ea7466308d8ad7d2eed9e034ec473a4ffcf54; `cay-T/` là cây đã áp bản vá (commit mẫu ebc5fc15163826f9fd89fff7771034b2a403f6a1).

Lượt trước: `cay-kho/ops/specs/wp2244-p2a/review/dac-ta-2/VERDICT.md`, bản ghi `review/verdict_lop/dac_ta-2.json`; mục sổ xét lại cách làm `so-xet-lai-2.yaml` cùng thư mục, đã đăng lên Issue #2244 trước lượt này. Trước khi kết luận, xếp TỪNG finding F01 tới F05, F07 (và nêu nếu F06 mở lại), ba góp ý G1–G3, và việc đưa G4 ra ngoài phạm vi vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo hay tự đọc.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là P2 trở lên chỉ khi nằm trong năm điều ấy. Hạn chế có sẵn ở B thì ghi vào mục `NGOÀI RANH GIỚI`. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a2.log`, `db96.py`, `boc-B.py`. Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
1. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN giữa B và T với mục P6.
2. G1: chốt `sua_bi_che` đứng trước mỗi lần xoá thật. Còn đường nào một clone có phần sửa bị index che mà vẫn bị xoá không, trong phạm vi các giới hạn P1 đã khai; có clone bình thường nào bị giữ mãi vì phép so mới không (đổi tên, tệp đã add, cây lấy một phần, sparse-index, submodule sạch).
3. G2, G3 và P5: `xoa_cay`, `goc_that`, `nguon_chung`, `boc`; gốc lồng nhau hai chiều; Windows đọc mã (Python 3.11 tới 3.13, `onexc`/`onerror`, `resolve` với tên ngắn và khác hoa thường).
4. Từng ca `r2244f`, `r2244h`, `r2244i`, `r2244j` có đo đúng điều bảng nói không, có nhánh nào đạt mà không đo gì không.
5. Tự chạy lại: A1 (`bash cay-kho/ops/specs/wp2244-p2a/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, và đột biến của nó); ở `cay-T` chín ca nêu ở A2 (chạy song song), đột biến `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`. Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, không cần tự viết script mới.
6. Số liệu, Kích thước, thẩm quyền, lớp kế thừa. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (mới thì từ F08), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-3.json` ở gốc sandbox: `packet_id` wp2244-p2a, `loai` dac_ta, `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244-p2a/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật `doi_chieu` cho mọi lớp còn mở ở lượt 2 (mẫu: `cay-kho/ops/specs/wp2244-p2/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp2244-p2a/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

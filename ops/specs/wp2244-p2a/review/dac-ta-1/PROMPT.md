Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 1, của packet wp2244-p2a, revision 1.
Đối tượng: `cay-kho/ops/specs/wp2244-p2a-r1.md` tại commit aa9e15eda593bb5dcdd948ac7274b2688426760e, sha256 fc2ee6c30a5f2b8cd851d49dd1fd0ed07186f09d850dae30c4facbc98b9141fb. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244-p2a/noi-dung-r1.patch` (+162/−58, hai tệp). `cay-B/` là B = 2e5ea7466308d8ad7d2eed9e034ec473a4ffcf54; `cay-T/` là cây đã áp bản vá (commit mẫu 553fad6517f166726069a2c9434f27fb96675f66).

Packet kế nhiệm của wp2244-p2 (dừng cứng ở r3): verdict cũ `cay-kho/ops/specs/wp2244-p2/review/dac-ta-3/VERDICT.md`. Nêu F01 và F06 cũ (phần thuộc script bọc và ca r2244f) đã chữa chưa, vào một trong bốn nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng. Làm tương tự với bốn góp ý G1–G4 mô tả ở mục nguon_cap_viec và muc_tieu.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là P2 trở lên chỉ khi nằm trong năm điều ấy. Hạn chế có sẵn ở B thì ghi vào mục `NGOÀI RANH GIỚI`. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a2.log`, `db96.py`, `boc-B.py`. Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
1. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN giữa B và T với mục P6.
2. G1: còn đường nào một tệp theo dõi đã sửa (cờ index, mốc giờ, cấu hình git của clone, bộ lọc, kiểu tệp, quyền thực thi, submodule, tên tệp lạ) lọt qua đường sao lưu nhanh rồi thư mục bị xoá không; có clone bình thường nào bị giữ mãi vì phép so mới không.
3. G2, G3, G4 và P5: từng nhánh của `xoa_cay`, `boc`, `nguon_chung`; gốc lồng nhau hai chiều; Windows đọc mã (Python 3.11 tới 3.13, `onexc`/`onerror`).
4. Từng ca `r2244e`, `r2244f`, `r2244h`, `r2244i` có đo đúng điều bảng nói không, có nhánh nào đạt mà không đo gì không.
5. Tự chạy lại: A1 (`bash cay-kho/ops/specs/wp2244-p2a/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, và đột biến của nó); ở `cay-T` tám ca nêu ở A2 (chạy song song), đột biến `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`. Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, không cần tự viết script mới.
6. Số liệu, Kích thước, thẩm quyền, lớp kế thừa. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (F01…), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-1.json` ở gốc sandbox: `packet_id` wp2244-p2a, `loai` dac_ta, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244-p2a/review/dac-ta-1/VERDICT.md`, `luc` là giờ UTC thật (mẫu: `cay-kho/ops/specs/wp2244-p2/review/verdict_lop/dac_ta-1.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

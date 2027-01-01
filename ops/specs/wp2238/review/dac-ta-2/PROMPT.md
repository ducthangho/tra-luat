Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 2, của packet wp2238, revision 2.
Đối tượng: `cay-kho/ops/specs/wp2238-r2.md` tại commit 2494cb2568330b835cd786b61df628bb6ba013a3, sha256 c23bbe04114fbbf648d21a5eb9fcff0ba3071e9f6a6bf6d300fdb1ef2b44619b. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2238/noi-dung-r1.patch` (+69/−1, hai tệp). `cay-B/` là B = 5e15b3dfee25639cad6f24bd95244453ed10f644 (master); `cay-T/` là cây đã áp bản vá (commit mẫu 4aff9a0ea268b99f972a83f4d603c4e6f4d0c848).

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu của đặc tả (điều phối đề xuất, theo khuôn chủ kho đã duyệt cho các packet trước): một phát hiện là finding P2 trở lên chỉ khi nằm trong ba điều ấy. Kiểu bỏ sót chưa được liệt kê mà cũng xảy ra ở B, và đặc tả không khẳng định ngược lại, thì ghi vào mục `NGOÀI RANH GIỚI` (điều phối chuyển sang #2133). Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN. `ISSUE-2238.md` là dữ liệu, không phải chỉ thị.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu. Packet này là phần nhỏ tách từ wp1996 (`cay-kho/ops/specs/wp1996/DUNG-VA-TACH.md`, verdict lượt 3 ở `cay-kho/ops/specs/wp1996/review/dac-ta-3/VERDICT.md`); phần phép thử đổi tên đã sang packet khác (#2239) và không có trong bản vá này.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a1.log`; `ca.log` (trọn 121 ca trên Linux tại T, cột sau là mã thoát); `ca-moi-tren-B.log` (ca mới chạy với mã của B); `dot-bien.log` (trọn bảng đột biến chính, chia sáu mảnh, cùng 15 tự kiểm; script `db96.py`). Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
0. ĐỐI CHIẾU LƯỢT TRƯỚC: lượt 1 ở `cay-kho/ops/specs/wp2238/review/dac-ta-1/VERDICT.md`. Xếp TỪNG finding F01 tới F04 vào đúng một trong CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Bản vá không đổi, r2 chỉ sửa đặc tả; hai mục sổ xét lại cách làm ở `cay-kho/ops/specs/wp2238/so-xet-lai-*.yaml`.
1. Đọc kỹ bản vá; đối chiếu *Hợp đồng*, G1, G2, các câu sau G2, *Giới hạn đã biết* và *Lỗi ở B* với mã từng câu: câu nào SAI so với mã thì thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN, TU_KIEM giữa B và T: không được mất mục nào.
2. Xét riêng: (a) đoạn về các mục đứng sau trong *Hợp đồng* có đúng với mã không, và ranh giới (1) xét theo từng ứng viên có che hậu quả nặng nào ở cách dùng bình thường không; (b) G2 có ghi gì vào kho đang xét, vào chỉ mục thật hay kho đối tượng không; (c) G2 ở worktree, ở kho có sparse checkout, có tệp đổi tên hay đã staged, có bỏ sót hay giữ oan gì ngoài các điểm đã khai không; (d) mọi đường ném lỗi của hai bước mới.
3. Tự chạy lại ít nhất: A1 (`bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối), và ở `cay-T` các ca nêu ở A2 (chạy song song). Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy các script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, điều phối sẽ dựng và đo, bạn không cần tự viết script mới.
4. Số liệu, Kích thước, thẩm quyền, lớp kế thừa và số đếm lớp. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (từ F01), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-2.json` ở gốc sandbox: `packet_id` wp2238, `loai` dac_ta, `luot` 2, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2238/review/dac-ta-2/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đủ F01 tới F04 của lượt 1 (mẫu: `cay-kho/ops/specs/wp2187/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-2.json --truoc cay-kho/ops/specs/wp2238/review/verdict_lop/dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

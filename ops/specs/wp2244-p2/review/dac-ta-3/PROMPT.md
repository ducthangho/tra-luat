Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 3, của packet wp2244-p2, revision 3.
Đối tượng: `cay-kho/ops/specs/wp2244-p2-r3.md` tại commit fbccdf991a747e5c236d47adccb44e20879835b1, sha256 a6954ef4d35716404e434ff1494b014e3d9c5d491e9ee42d67ab2b0909a24b38. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2244-p2/noi-dung-r3.patch` (+242/−41, ba tệp). `cay-B/` là B mẫu = 35a4aa77c407e0306819f917dacc2b57942fa960 (head PR #2256, phần 1); `cay-T/` là cây đã áp bản vá (commit mẫu 9595f6d5052061ac117f70f0330f3123c79e25a4). M là `cay-kho/ops/specs/wp2244-p2/chay-may-20270101.ps1`, script lịch đang chạy trên hai máy Windows của chủ kho.

Lượt trước: `cay-kho/ops/specs/wp2244-p2/review/dac-ta-2/VERDICT.md`, bản ghi `review/verdict_lop/dac_ta-2.json`; mục sổ xét lại cách làm `so-xet-lai-2.yaml` cùng thư mục. Trước khi kết luận, xếp TỪNG finding F01, F04, F06, F08 (và nêu nếu F02, F03, F05, F07 mở lại) vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo hay tự đọc.

RANH GIỚI NGHIỆM THU ở mục ranh_gioi_nghiem_thu: một phát hiện là P2 trở lên chỉ khi nằm trong bốn điều ấy. Hạn chế có sẵn ở bản trước thì ghi vào mục `NGOÀI RANH GIỚI`. Nếu thấy chính ranh giới ấy che một hậu quả nặng ở cách dùng bình thường thì nói thẳng trong GHI NHẬN.

Bối cảnh: script Python và PowerShell dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0070`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Có sẵn trong `do-san/`: `a2.log` (mọi vế A2 trên T mẫu); script `db96.py`. PowerShell 7.4.6 cho Linux ở `/tmp/claude-0/s/651939731145/scratchpad/pwsh/bin`: thêm vào cuối `PATH` (máy có ICU; nếu pwsh báo thiếu ICU thì đặt `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1`) để ca `r2244g` chạy thật. Chủ kho đã miễn đo Windows, CI Windows và full mutant audit.

Việc phải làm:
1. Đối chiếu từng câu của đặc tả với mã và ca kiểm: câu nào SAI thành finding, nêu câu, dòng mã và câu đúng. So bảng CA, DOT_BIEN, TU_KIEM giữa B và T với mục P3: thêm 2 ca, thêm 14 đột biến, bỏ `r2244_sot_khong_go` và `r2244_sot_xoa_sau_khi_hong`, đổi neo `r2244_go_khong_doi_ten`.
2. P1: còn đường nào T gỡ hay sửa một `.dang-xoa-*` có sẵn không; bỏ phần đặt cờ `hong` ở script bọc có làm mất lý do giữ nào của B không; đường đổi tên rồi xoá còn đúng như B không.
3. P2: so M với T; vòng tải ba lần, khoá KHOA.txt, mã thoát (0, 1, 3, 4, 5) và biên nhận ở từng nhánh có đúng câu ở muc_tieu không; PowerShell 7 trên Windows có chỗ nào xử khác Linux ở phần thay đổi không (đọc mã).
4. Từng ca `r2244e`, `r2244f`, `r2244g` có đo đúng điều bảng ở muc_tieu nói không, có nhánh nào đạt mà không đo gì không.
5. Tự chạy lại: A1 (`bash cay-kho/ops/specs/wp2244-p2/a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối, và đột biến của nó); ở `cay-T` tám ca nêu ở A2 (chạy song song, có `pwsh`), đột biến `python3 -B ../do-san/db96.py '^r2244_(sot|lich|go_)' 'a^' 1 0`. Không chạy trọn bộ (ADR-0072: sau approve). Phân công: bạn đọc mã, chạy script và ca CÓ SẴN; bố trí nào chưa có số đo thì mô tả bằng lời ở BẢNG SĂN với nhãn `CHỜ ĐIỀU PHỐI ĐO`, không cần tự viết script mới.
6. Số liệu, Kích thước, thẩm quyền, lớp kế thừa. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần sau mỗi hướng xét; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (mới thì từ F09), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-3.json` ở gốc sandbox: `packet_id` wp2244-p2, `loai` dac_ta, `luot` 3, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2244-p2/review/dac-ta-3/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` cho mọi lớp còn mở ở lượt 2 (mẫu: `cay-kho/ops/specs/wp2244/review/verdict_lop/dac_ta-2.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-3.json --truoc cay-kho/ops/specs/wp2244-p2/review/verdict_lop/dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

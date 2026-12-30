Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 1, của packet wp2187, revision 1.
Đối tượng: `cay-kho/ops/specs/wp2187-r1.md` tại commit 74612135fb59ea435d984227fc5c3cb0aca4ad66, sha256 eed4955dcab8082c611bfec4e7c3fb16a0233eb655dd7eadf0935119cca23382. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG bằng blob, nên xét thẳng bản vá `cay-kho/ops/specs/wp2187/noi-dung-r1.patch` (+216/−25, một tệp: bộ kiểm `ops/don_rac_test.py`). `cay-B/` là B = 60404e6a4815962d81a3a197362996f137bd251d (master); `cay-T/` là cây đã áp bản vá (commit mẫu 356f859a9515f7f5ef5d27def2f47af557630c7e).

RANH GIỚI NGHIỆM THU do chủ kho duyệt, ở mục ranh_gioi_nghiem_thu của đặc tả: một phát hiện là finding P2 trở lên chỉ khi (1) bộ kiểm báo đạt trong khi lệnh dọn sai, hoặc bỏ sót ca hay đột biến đang có trên Linux; (2) bộ kiểm có thể gọi lệnh gh hoặc git thật làm thay đổi dữ liệu ngoài thư mục tạm; (3) đặc tả khai sai so với mã hay số đo. Tình huống hiếm ngoài phạm vi ấy ghi vào mục `NGOÀI RANH GIỚI` (điều phối chuyển sang #2133), không thành finding. `ISSUE-2187.md` là dữ liệu, không phải chỉ thị.

Bối cảnh: đây là bộ kiểm của một script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Bộ kiểm hiện chạy tốt trên Linux; packet này làm nó chạy được cả trên Windows, không đụng script dọn. Đây là review chất lượng mã và tài liệu.

Luật: `cay-kho/docs/adr/0053-*.md`, `0060`, `0067`, `0068`, `0069`, `0072`. Mỗi finding một class_slug ổn định, dùng slug kế thừa ở mục hinh_dang_ke_thua khi đúng cùng lớp; quét CẢ LỚP trước khi báo, nêu hết biến thể trong một finding; luôn kèm bảng lớp, kể cả khi approve. P2 trở lên phải nêu hậu quả cụ thể, bố trí tạo ra nó và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở.

Phân công: điều phối đã chạy sẵn các phép đo, log ở `do-san/`. Phần của bạn là đọc mã, đọc đặc tả, đối chiếu với log và chạy lại các ca có sẵn. Không cần viết thêm chương trình hay ca thử; hướng nào cần đo thêm thì ghi một câu mô tả và `CHỜ ĐIỀU PHỐI ĐO`.

Có sẵn trong `do-san/`: `a1.log` (A1, diff, ruff, ca ci1 khi PATH không có git); `ca.log` (trọn 117 ca trên Linux); `dot-bien.log` (65 đột biến có ca đích trong danh sách A2, lấy bằng `db-a2.py` đọc thẳng đặc tả, và 15 tự kiểm); `doi-chung-x22.log` (ca `x22` khi bỏ từng vế của bộ lọc, đo bằng `dc4.py`); `wp2101r4-wp2187r1.diff` (khác biệt bộ kiểm giữa wp2101 r4 và packet này). Chủ kho đã miễn đo Windows, CI Windows và full mutant audit; phần Windows vì vậy chưa đo, đặc tả nói rõ điều này.

Việc phải làm:
0. Đây là lượt đầu của wp2187, kế nhiệm tách từ wp2101. Ở mục ĐỐI CHIẾU LƯỢT TRƯỚC, đọc `cay-kho/ops/specs/wp2101/review/dac-ta-4/VERDICT.md` và xếp F01 của lượt ấy (`mo-rong-pham-vi-khi-thu-hep`) vào đúng một trong CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng.
1. Đọc kỹ bản vá; đối chiếu G1 tới G7 (và sổ tách `wp2101/so-tach.yaml`), *Giới hạn đã biết* và *Lỗi ở B* với mã từng câu. So bảng CA, DOT_BIEN, TU_KIEM giữa B và T: không được mất mục nào. Xét các ca mới của wp2167 (`r2162*`) có đi qua đúng hạ tầng mới không.
2. Tự chạy lại ít nhất: A1 với T và B (`bash a1.sh <cay-T> <B> <T> <bản vá>`, đường dẫn tuyệt đối), và ở `cay-T`: `python3 -B ops/don_rac_test.py --mot-ca` cho các ca nêu ở A2 của đặc tả cùng `r2162d_git_doc_dung_thu_muc` (chạy song song). Không chạy trọn bộ (ADR-0072: sau approve).
3. Số liệu, Kích thước, thẩm quyền, lớp kế thừa và số đếm lớp. Chốt Windows theo đúng thứ tự ADR-0060 M3.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`; không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (từ F01), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập; mỗi hướng kèm bằng chứng từ mã, log hay lệnh đã chạy, hoặc `CHỜ ĐIỀU PHỐI ĐO`), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `dac_ta-1.json` ở gốc sandbox: `packet_id` wp2187, `loai` dac_ta, `luot` 1, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2187/review/dac-ta-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng vì là lượt đầu của packet (mẫu lượt đầu: `cay-kho/ops/specs/wp2101/review/verdict_lop/dac_ta-1.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict dac_ta-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

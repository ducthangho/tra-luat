Bạn là reviewer độc lập (Codex), chỉ đọc, review ĐẶC TẢ, lượt 2, của packet wp2003 r2 (kế nhiệm wp2002).
Đối tượng: `cay-kho/ops/specs/wp2003-r2.md` tại commit 2a66334008704cb20908bf7c4ddd0437be1f2f15, sha256 cade521b75a69e557e2411f7e5c2a20619d25de7ed0b7e608b7e574cda74a195. Kiểm hai giá trị này trước; lệch thì `blocked`.

Đặc tả đóng băng NỘI DUNG mã bằng blob, nên review xét thẳng bản vá `cay-kho/ops/specs/wp2003/noi-dung-r2.patch` (142 dòng thêm). `cay-kho/ops/don_rac.py` là mã B; `cay-T/` là cây đã áp bản vá. `boc.py` là bộ bọc đang chạy trên hai máy Windows. Lượt trước: `cay-kho/ops/specs/wp2003/review/dac-ta-1/VERDICT.md` (r1: 1 P2, 2 P3). Mã `ops/don_rac.py` giữ nguyên blob đã qua bốn lượt review, tính cả wp2002; r2 đổi chỗ ca kiểm đọc gương, khối A1 và vài câu chữ.

Quyết định của chủ kho cho riêng packet này, ghi ở https://github.com/ducthangho/tra-luat/issues/2002#issuecomment-8108167626 và ở mục *Phạm vi bảo đảm* của đặc tả: biến thể hỏng do reviewer tự viết, không có trong mã thật và nằm ngoài những gì đặc tả hứa `z01` canh được, thì ghi vào một mục riêng `GHI NHẬN`, không xếp thành finding P2 trở lên. Lỗi trong mã thật, câu nào của đặc tả sai với bản vá hay với phép đo, và ô nào của ma trận hay đột biến nào của bảng không được canh như đã hứa, vẫn là finding bình thường. Bạn vẫn tự quyết mức của mọi finding khác và kết luận cuối. Luật: `cay-kho/docs/adr/0070-*.md`, `0060-*.md`, `0068-*.md`, `0069-*.md`.

Rủi ro chính: `don_rac.py` xoá thật nhánh, PR và thư mục. Lỗi đáng tìm nhất là bản vá làm công cụ xoá thứ mà B không xoá (vd dùng gương chưa khớp), hay đổi hành vi của `may`. Kế đến là đặc tả nói khác bản vá, tiêu chí đo sai hay không đỏ được.

Áp ADR-0060 và ADR-0068. Mỗi finding một class_slug ổn định; lớp đã có ở mục hinh_dang_ke_thua thì dùng đúng slug ấy, nhưng chỉ khi đúng là cùng lớp. Quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện; chỗ chỉ là cách diễn đạt thì P3. Lỗi có sẵn ở B mà T không làm xấu đi thì nêu riêng, và chỉ xếp P2 trở lên nếu đặc tả khai là đã chữa. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: xếp TỪNG finding F01, F02, F03 vào đúng một nhãn: CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đo; chạy lại phản chứng `stale_return`.
2. Đối chiếu G1 tới G3 với mã T, từng câu chữ. So `may` của T với B, có và không có bộ bọc.
3. Chạy ca `z01_guong_lech_thi_do_lai` ở `cay-T` với mã T, rồi với `DON_RAC_MA` trỏ `cay-kho/ops/don_rac.py`; đột biến mới bằng `python3 -B manh.py cay-T <i> 4 z` (i = 0 tới 3, chạy song song). Tự thêm vài đột biến trong bản sao rời để tìm chốt không có ca canh.
4. A1: khối trong đặc tả trùng `a1-03b.sh` (chỉ khác bốn chỗ điền); chạy với cây đúng, cây sai, mode sai, trong bản sao rời. A3: chạy khối `a3.py` trong đặc tả với `boc.py`.
5. Kiểm A2, A4, Kích thước, thẩm quyền (`pham_vi_e`, bảng việc cần chủ kho): số có đúng không, phép đo có đỏ được không. Chốt Windows theo đúng thứ tự M3: chốt rõ `required` hay `not_required` kèm lý do.
6. Ghi ngay kết luận tạm vào `VERDICT.md`, rồi mới chạy bộ đầy đủ: `python3 -B manh.py cay-T <i> 4`, bốn mảnh song song. Không cần chạy `scripts/tl.py --selftest`.

Hướng nào phải soạn dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Lượt này không có mạng; đừng gọi GitHub. Không sửa `cay-kho/`, `cay-T/`; thử nghiệm trong bản sao rời ở sandbox; không push. Đặt TMPDIR vào một thư mục trong sandbox.

Finding P2 trở lên: đề xuất cách vá theo lớp, kèm đoạn mã ngắn nếu được.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần từng mục; cuối cùng đủ: verdict, reviewed_sha, spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, BẢNG LỚP, FINDING (mới thì từ F04; mang sang giữ số cũ), BẢNG SĂN (ít nhất 6 hướng độc lập, mỗi hướng có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS, GHI NHẬN. Ghi thêm bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra `dac_ta-2.json` ở gốc sandbox, cùng khuôn với `cay-kho/ops/specs/wp2003/review/verdict_lop/dac_ta-1.json`: `packet_id` wp2003, `luot` 2, `doi_tuong` là sha256 đặc tả, `nguon` là `ops/specs/wp2003/review/dac-ta-2/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` đủ F01 tới F03; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict --truoc cay-kho/ops/specs/wp2003/review/verdict_lop/dac_ta-1.json dac_ta-2.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

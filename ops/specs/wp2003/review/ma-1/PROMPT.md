Bạn là reviewer độc lập (Codex), chỉ đọc, review MÃ offline trước push, lượt ma/1, của packet wp2003 r2 g1.
Checkout: `cay-kho/` tại T = d32c7f8fcffa9331bf4e3f74b35223f7fc009fea, cha là B = 5ffa0ac99a422550e68fe8f741a25913b918bb5d. Diff cần review: exact `B..T`. Đặc tả đã đóng băng, chủ kho đã duyệt băm: `wp2003-r2.md` (sha256 cade521b75a69e557e2411f7e5c2a20619d25de7ed0b7e608b7e574cda74a195), bản vá đóng băng `noi-dung-r2.patch` (sha256 83d47a0a49fce48a7666501b948b3500adda9bdfa3023b881a8b5d3d2b931e28), verdict đặc tả `VERDICT-DAC-TA.md`. Kiểm các OID và băm trước; lệch thì `blocked`.

Bối cảnh: T phải đúng bằng B cộng bản vá. Câu hỏi chính: T có đúng nội dung đã duyệt không, và mã ấy có đường nào khiến lịch dọn xoá nhánh, đóng PR hay gắn tag dựa trên gương chưa khớp máy chủ, hoặc đổi hành vi của lệnh `may`, hay không. Mã có lỗi thì nêu thẳng, dù đặc tả đã duyệt.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định; lớp đã có ở mục hinh_dang_ke_thua của đặc tả thì dùng đúng slug ấy khi đúng là cùng lớp. Quét cả lớp trước khi báo, luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể và cách tái hiện. approve chỉ khi 0 P0, P1, P2 mở.
Mục *Phạm vi bảo đảm* của đặc tả chép một quyết định của chủ kho cho riêng packet này: biến thể hỏng do reviewer tự viết, không có trong mã thật và nằm ngoài những gì `z01` được hứa canh, thì ghi ở mục GHI NHẬN, không chặn. Lỗi trong mã thật vẫn là finding bình thường.

Việc phải làm:
1. A1: chạy `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung-r2.patch tuyệt đối>`, phải in `A1 DAT`.
2. Review diff như review mã: `dung_guong`, nơi gọi trong `TienDo`, đường lỗi, đường `--packet`, `--ap-dung`, `may`; ca `z01` và các đột biến `z_*`.
3. Trong một bản sao rời: ca `z01_guong_lech_thi_do_lai` với mã T và với mã B (`DON_RAC_MA`); rồi bộ đầy đủ `python3 -B manh.py <bản sao> <i> 4`, bốn mảnh song song. A3: khối `a3.py` trong đặc tả với `boc.py`.
4. ruff F (`--no-cache`), `git diff --check B T`, doctrine-scan. Không chạy `scripts/tl.py --selftest`.
5. Hướng thử nào cần dữ liệu hỏng phức tạp thì MÔ TẢ BẰNG LỜI trong BẢNG SĂN và ghi KHÔNG ĐO ĐƯỢC.
6. Chốt phân loại Windows theo đúng thứ tự của ADR-0060 M3 trên exact `B..T`.
7. Hai P3 còn mở từ lượt đặc tả, F04 và F05: nêu lại nếu vẫn đúng trên T, giữ số và slug cũ.

Không có mạng, đừng gọi GitHub. Chỉ ghi trong sandbox này, không sửa `cay-kho/`, không push. Đặt TMPDIR trong sandbox. Máy 4 nhân.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha (T), base_sha (B), spec_sha256, FINDING (mới thì từ F06), BẢNG LỚP, BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đúng đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `ma-1.json` ở gốc sandbox: `packet_id` wp2003, `loai` ma, `luot` 1, `doi_tuong` là T (OID 40 ký tự), `nguon` là `ops/specs/wp2003/review/ma-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng; xem khuôn ở docs/adr/0069-dung-som-vong-va.md Q5; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

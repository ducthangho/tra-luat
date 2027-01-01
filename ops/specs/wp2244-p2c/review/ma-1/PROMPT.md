Bạn là reviewer độc lập (Codex), chỉ đọc, review MÃ tại máy trước khi đẩy, lượt ma/1, của packet wp2244-p2c r4 g1. Executor là Antigravity; điều phối là Claude.
Đối tượng: T = d6227bdecc341e0bcc495a8cacac2613dc05e0a5 (`cay-kho/`), có đúng một cha B = 0ebd9fb76bb022c948828cd01e5e3484403f527d (`cay-B/`). Cần review `B..T`. Đặc tả đã đóng băng, chủ kho đã duyệt băm: `wp2244-p2c-r4.md` (sha256 cc7495f4b1014714ae4968312318f5e65f681c4447d370c5e398b7df02eacbc4); bản vá đóng băng `noi-dung-r4.patch` (sha256 059ba98dbca62ba7e0cb42801b5148f6d8e474d36ed883a7efb48c8c7a8159aa); lease `LEASE.yaml`; verdict đặc tả và mục sổ ở `ho-so/`. Kiểm các OID và băm trước; lệch thì `blocked`.

Bối cảnh: script Python dọn các bản sao kho git cũ trên máy của chính chủ kho. Đây là review chất lượng mã. Câu hỏi chính: T có đúng bằng B cộng bản vá đã duyệt không; mã và ca kiểm có lỗi nào trong ranh giới dưới đây không.

RANH GIỚI NGHIỆM THU do chủ kho duyệt (mục ranh_gioi_nghiem_thu của đặc tả): một phát hiện là P2 trở lên chỉ khi nằm trong bốn điều ấy. Hạn chế có sẵn ở B ghi ở mục NGOÀI RANH GIỚI. Việc giữ thư mục vì bên trong còn kho git khác, và giữ bản chỉ còn trong index, là packet kế nhiệm `wp2244-p2d`, phải xong trước khi hai máy chuyển sang bản này. Lượt đặc tả 4 đã approve, không còn finding mở; ở ĐỐI CHIẾU LƯỢT TRƯỚC nêu F01 tới F07 có cái nào mở lại trong mã không.

Áp ADR-0053, 0060, 0067, 0068, 0069, 0070, 0072 trong `cay-kho/docs/adr/`. Mỗi finding một class_slug ổn định, dùng slug kế thừa trong đặc tả khi đúng cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp, kể cả khi approve. approve chỉ khi 0 P0, P1, P2 mở.

Phân công: điều phối đã chạy sẵn, log ở `do-san/`: `a1.log`, `a2-T.log` (sáu ca trên T, ba ca với script bọc của B), `dot-bien.log`; `boc-M.py` là script bọc ở B. Phần của bạn là đọc mã, đối chiếu và chạy lại các ca, script có sẵn; không cần viết thêm chương trình hay ca thử. Hướng nào cần đo thêm thì mô tả một câu và ghi `CHỜ ĐIỀU PHỐI ĐO`.
1. A1: `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung-r4.patch tuyệt đối>` phải in `A1 DAT`; thay T bằng B phải in `A1 DO`.
2. Review `B..T` như review mã theo muc_tieu của đặc tả; so bảng CA, DOT_BIEN, TU_KIEM giữa B và T, không được mất mục nào.
3. Ở `cay-kho` (T): `python3 -B ops/don_rac_test.py --mot-ca` cho sáu ca nêu ở A2, chạy song song; đột biến `python3 -B ../do-san/db96.py '^r2244_' 'a^' 1 0`. Không chạy trọn bộ hay `scripts/tl.py --selftest` (ADR-0072: sau approve).
4. ruff F (`--no-cache`), `git diff --check`, write set đúng hai tệp của lease.
5. Chốt phân loại Windows theo đúng thứ tự ADR-0060 M3. Chủ kho đã miễn CI Windows, đo Windows và full mutant audit cho kế hoạch này; ghi phân loại, đừng coi miễn là đã đo.

Không có mạng, đừng gọi GitHub. Không sửa `cay-*`, không push. `export TMPDIR="$PWD/tmp"`, tổng không quá 1 GB.
Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha (T), base_sha (B), spec_sha256, ĐỐI CHIẾU LƯỢT TRƯỚC, FINDING (mới thì từ F08), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, kèm bằng chứng), BẢNG ĐO, CHỐT WINDOWS, NGOÀI RANH GIỚI, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `ma-1.json` ở gốc sandbox: `packet_id` wp2244-p2c, `loai` ma, `luot` 1, `doi_tuong` là T (OID 40 ký tự), `nguon` là `ops/specs/wp2244-p2c/review/ma-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` theo dạng của lượt đầu (mẫu `ho-so/review/verdict_lop/dac_ta-1.json`); kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

Bạn là reviewer độc lập (Codex), chỉ đọc, review MÃ offline trước push, lượt ma/1, của packet wp1948 r1 g1.
Checkout: `cay-kho/` tại T = 5a15c15b0f346983d03da709449f742426e4469a, cha là B = dfe55b83c7556d3698198184fbec92e4e54749e1. Diff cần review: exact `B..T`. Đặc tả đã đóng băng: `wp1948-r1.md` (sha256 4b108356f0df4a4fd7f0ed4b91fcf4cdb0c3257b858a7e7e1699600168b59ada), bản vá đóng băng `noi-dung.patch` (sha256 489ac1e12115b16297aee4da328720c42a82a17140564578555179edf20518ae), verdict đặc tả `VERDICT-DAC-TA.md`. Kiểm các OID và băm trước; lệch thì `blocked`.

Bối cảnh: T phải đúng bằng B cộng bản vá. Câu hỏi chính: T có đúng nội dung đã duyệt không, và mã ấy có đường nào làm mất nhánh hay commit trái ADR-0070, hay bỏ sót nhánh mới dưới 7 ngày không. Nếu mã có lỗi thì nêu thẳng, dù đặc tả đã duyệt.

Áp ADR-0060 và ADR-0068 của repo. Mỗi finding một class_slug ổn định, quét cả lớp trước khi báo, luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể. approve chỉ khi 0 P0, P1, P2 mở.

Việc phải làm:
1. A1: chạy `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung.patch tuyệt đối>`, phải in `A1 DAT`.
2. Review diff như review mã: `ngay_theo_sha`, chỗ gọi trong `lenh_nhanh`, thứ tự so với tạo tag, xoá, trần; đường `--packet`; câu chữ ADR khớp mã.
3. Chạy trong một bản sao rời: `python3 -B ops/don_rac_test.py` nếu kịp, hoặc các ca y01–y07, h4 bằng `--mot-ca`; các đột biến `tuoi_*` và `tran_co_dinh_mot` (hàm `chay_dot_bien`), chia song song. Đo thêm các ca của `--packet` và ca nhánh đã gộp.
4. ruff F, `git diff --check B T`, adr-song, doctrine-scan.
5. Hướng thử nào cần dữ liệu hay mã mới thì MÔ TẢ BẰNG LỜI trong BẢNG SĂN; phiên điều phối sẽ dựng và đo. Đừng tự soạn mã giả lập dữ liệu hỏng hay lỗi tiêm.
6. Chốt phân loại Windows theo đúng thứ tự của ADR-0060 M3 trên exact `B..T`.
7. F22 của lượt đặc tả: xác nhận B có đủ mode 100644 và blob đúng cột B cho ba tệp.

Không có mạng, đừng gọi GitHub. Chỉ ghi trong sandbox này, không sửa `cay-kho/`, không push. Máy 4 nhân.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha (T), base_sha (B), spec_sha256, FINDING (đánh số từ F23), BẢNG LỚP, BẢNG SĂN, BẢNG ĐO, CHỐT WINDOWS. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đúng đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `ma-1.json` ở gốc sandbox: `packet_id` wp1948, `loai` ma, `luot` 1, `doi_tuong` là T (OID 40 ký tự), `nguon` là `ops/specs/wp1948/review/ma-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng; xem khuôn ở docs/adr/0069-dung-som-vong-va.md Q5; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

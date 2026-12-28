Bạn là reviewer độc lập (Codex), chỉ đọc, review MÃ offline trước push, lượt ma/1, của packet wp2100 r5 g1. Executor là Antigravity; điều phối là Claude.
Checkout: `cay-kho/` tại T = 3b7c467ae1b98f3e0abcff59435b0dfdee537f58, cha là B = 0880408e1f24dc91027d0df2446ce6c5e166eb26. Diff cần review: exact `B..T`. Đặc tả đã đóng băng, chủ kho đã duyệt băm: `wp2100-r5.md` (sha256 6edcc7016cad6b7c7ab12dc1185a4c0417ac1f7c59e60cef8a32db03779a4d55), bản vá đóng băng `noi-dung-r5.patch` (sha256 148c49a4ac17f37926081e15a90c8e16d733536381dc8dcdc93fabcf54648108), verdict đặc tả `VERDICT-DAC-TA.md`. Kiểm các OID và băm trước; lệch thì `blocked`.

Mục đích: lệnh `ops/don_rac.py may --ap-dung` dọn các bản sao kho đã xong việc trên máy của chính chủ kho; mỗi bản được sao lưu phần chưa commit trước khi dọn. T phải đúng bằng B cộng bản vá. Câu hỏi chính: T có đúng nội dung đã duyệt không, và mã có đường nào dọn ngoài phạm vi đã khai, làm mất lỗi gốc, không kết thúc, hoặc đổi hành vi trên Linux không. Mã có lỗi thì nêu thẳng, dù đặc tả đã duyệt.

Áp ADR-0060, ADR-0068 và ADR-0072 của repo. Mỗi finding một class_slug ổn định; lớp đã có ở mục hinh_dang_ke_thua của đặc tả thì dùng đúng slug ấy khi đúng là cùng lớp. Quét cả lớp trước khi báo, luôn kèm bảng lớp. Mức P0 tới P3 theo ADR-0060 M1; P2 trở lên phải nêu hậu quả cụ thể trên máy chủ kho, cách tái hiện và cách vá theo lớp. approve chỉ khi 0 P0, P1, P2 mở. Phần đặc tả ghi ở *ngoai_pham_vi* và *Giới hạn đã biết* thì xét lời khai có đúng không, không đòi làm thêm.

Việc phải làm:
1. A1: `bash a1.sh <cay-kho tuyệt đối> <B> <T> <noi-dung-r5.patch tuyệt đối>`, phải in `A1 DAT`.
2. Review diff như review mã: `go_clone`, `dem_tep`, `la_lien_ket`, `xoa_chi_doc`, vòng nhận ứng viên trong `lenh_may`; ca `m12m`, `m14d`, `m14e` và các đột biến mới.
3. Số đo MỚI, chưa có lúc review đặc tả: `so-sanh-windows.jsonl` (chạy bằng `so-sanh-windows.py` trên DESKTOP). Bản mới T gỡ sạch và giữ cờ của liên kết cứng bên ngoài, nhưng thời gian tăng gần bậc hai theo số tệp chỉ đọc (2.000 tệp 19,0 giây; bộ bọc 2,7 giây), vì mỗi lần vướng `rmtree` chạy lại từ đầu. Xếp mức theo hậu quả thật (một bản sao kho thường có vài pack; bản sao nhiều đối tượng rời thì nhiều hơn), không nâng hay hạ vì trần hay vì đã duyệt.
4. Trong bản sao rời: `--mot-ca` cho `m12b*`, `m12m*`, `m14*`; đột biến nhắm đích `python3 -B manh.py <bản sao> ra.jsonl m12m,m14,chi_doc,theo_,quet_` (tự chia 4 luồng). Trọn bộ chạy sau approve (ADR-0072 Q1), đừng chạy trọn bộ hay `scripts/tl.py --selftest`.
5. ruff F (`--no-cache`), `git diff --check B T`.
6. Chốt phân loại Windows theo đúng thứ tự ADR-0060 M3 trên exact `B..T`.
7. P3 còn mở từ lượt đặc tả, F01 (`mo-ta-ngoai-le-bo-boc`): nêu lại nếu vẫn đúng, giữ số và slug cũ.

Chỉ chạy các phép có sẵn, đổi vài chữ trong bản sao rời và đọc mã. Hướng thử cần kịch bản mới về liên kết, quyền tệp hay lệnh hệ thống thì MÔ TẢ BẰNG LỜI và ghi KHÔNG ĐO ĐƯỢC. Không có mạng, đừng gọi GitHub. Không sửa `cay-kho/`, không push. Mọi tệp tạm trong sandbox này (`export TMPDIR="$PWD/tmp"`), không ghi `/tmp`, tổng không quá 1 GB; bản sao dùng `git clone --shared`.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, ghi dần; cuối cùng đủ: verdict, reviewed_sha (T), base_sha (B), spec_sha256, FINDING (mới thì từ F02), BẢNG LỚP, BẢNG SĂN (ít nhất 6 hướng độc lập, có lệnh và output thật), BẢNG ĐO, CHỐT WINDOWS, GHI NHẬN. Ghi bản ghi `verdict_lop.v1` (ADR-0069 Q5) ra đúng đường dẫn KET_QUA nêu trong lời gọi và chép y hệt ra `ma-1.json` ở gốc sandbox: `packet_id` wp2100, `loai` ma, `luot` 1, `doi_tuong` là T (OID 40 ký tự), `nguon` là `ops/specs/wp2100/review/ma-1/VERDICT.md`, `luc` là giờ UTC thật, `doi_chieu` rỗng; kiểm bằng `python3 cay-kho/.claude/dev/packet_loop.py kiem-verdict ma-1.json`.
Câu trả lời cuối tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

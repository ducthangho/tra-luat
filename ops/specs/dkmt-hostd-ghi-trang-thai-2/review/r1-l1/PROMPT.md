# Review đặc tả lượt 1: dkmt-hostd-ghi-trang-thai-2 r1 (Issue #1874)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 5a97aa6642a4a335711571ab3410029517c5798b.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp kế thừa từ packet cũ, giữ nguyên class_slug: dieu-kien-ghi-truong-va-chuyen-trang-thai, nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien, khoa-va-ghi-nguyen-tu-tep-trang-thai, tuan-thu-trinh-bay-dac-ta. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md, sha256 014f174952e3a9333dd0157f91e2e0f230accc90db1dca07d78526683f5fa7c0.
- Packet cũ đã dừng theo ADR-0069: ops/specs/dkmt-hostd-ghi-trang-thai-r3.md, ops/specs/dkmt-hostd-ghi-trang-thai/review/r3-l3/VERDICT.md. Kiểm F01 và F06 đã đóng thật chưa, và có ca hay quy tắc nào của các bản cũ bị đánh rơi mà không có lý do.
- Mã nền là master d6177c9 (commit này không đổi mã), thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs, netroute.rs; scripts/devtunnel-host.ps1, build-rust.sh; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Mục 7 nang_tran chờ chủ kho duyệt: đánh giá lý do và mức, đừng báo việc chưa duyệt là lỗi. Việc tách packet và thứ tự làm đã chốt, không phải đối tượng review.
- Packet làm sau, dùng lại hàm của packet này: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md (review riêng).
## Điểm cần soi
- Mục 2.3: phép so danh tính ở mười hai nơi có đủ chỗ chưa, có chỗ nào so mà vẫn để việc sai xảy ra, có lỗi giả lúc vận hành thường không.
- Mục 2.4: luật từ chối có chặn nhầm start, refresh-token hay lịch nền trong lúc vận hành thường không; có đường nào người dùng từ xa kẹt mà không thoát được không.
- Mục 2.5 tới 2.8: chạy xen start, stop, refresh-token, supervise và hai luồng nền; có thứ tự nào vẫn mất token mới, mất PID, dùng nhầm cầu nối cũ, hay ghi trạng thái cũ vào trạng thái mới không.
- Mục 2.1, 2.2: khoá, đọc dưới khoá, tệp tạm, rename và quyền trên Windows và Linux; thời gian giữ khoá.
- Mục 6: mỗi tiêu chí làm được, đỏ tất định; mỗi quy tắc ở mục 2 có đột biến làm ca đỏ; danh sách việc ra ngoài đã đủ chưa.
## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU PACKET CŨ: từng finding F01 và F06 đã đóng thật, đóng hờ hay sinh lỗi mới, kèm bằng chứng tự đọc;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-ghi-trang-thai-2", loai "dac_ta", luot 1, doi_tuong "014f174952e3a9333dd0157f91e2e0f230accc90db1dca07d78526683f5fa7c0", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu []. bang_lop chỉ chứa lớp có finding ở lượt này; rỗng nếu không có finding. Không thêm khoá nào khác.

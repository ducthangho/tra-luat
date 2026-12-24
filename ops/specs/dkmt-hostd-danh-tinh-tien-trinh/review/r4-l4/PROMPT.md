# Review đặc tả lượt 4: dkmt-hostd-danh-tinh-tien-trinh r4 (Issue #1867)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 619e7c20a98d08468a0129e8d7bfa22d07c6628e.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp còn mở từ lượt trước, giữ nguyên class_slug: dong-bo-tep-trang-thai-va-thu-tu-tat, tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md, sha256 44fca7e7e3dc2fd2ae1d44c9028c93536886ea603ce011be922000dde648b578.
- Lượt trước: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md, ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/r3-l3/VERDICT.md, ops/specs/dkmt-hostd-danh-tinh-tien-trinh/review/verdict_lop/dac_ta-3.json. Mục 0 của r4 khai cách xử lý; đó là lời khai, hãy tự kiểm.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs; scripts/devtunnel-host.ps1; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Các lượt trước nữa: dkmt-hostd-danh-tinh-tien-trinh/review/r1-l1 và r2-l2. Lớp đã đóng (chuyen-tiep-va-chuan-hoa-duong-dan, vong-doi-tat-tien-trinh-va-tien-trinh-con, tuan-thu-luat-dac-ta-va-quan-tri, mac-ket-khong-ro-va-tu-dong-hoi-phuc): kiểm nhanh r4 có làm chúng mở lại không; r4 đã đổi bảng phân loại và bỏ vài quy tắc.
- Packet làm trước mà đặc tả này dựa vào: ops/specs/dkmt-hostd-ghi-trang-thai-r3.md (review riêng); chỉ báo chỗ hai bên mâu thuẫn.
- r4 là bản thu hẹp theo ADR-0069 Q3 mục 1: đã bỏ mục tiêu 3 của r3. Kiểm phần còn lại có đứng được một mình không, và giới hạn khai ở mục 4 có trung thực không; đừng báo việc thiếu mục tiêu 3 là lỗi. Hai mục sổ kèm theo đã đăng ở Issue #1867 lúc 04:34:40Z 24-12-2026.
- Chủ kho đã chọn: chỉ tắt khi chứng minh được là của mình; không rõ thì giữ nguyên, báo lỗi, không mở tunnel thứ hai; tách #1871. Không phải đối tượng review. Mục 7 nang_tran chờ chủ kho duyệt: đánh giá lý do và mức, đừng báo việc chưa duyệt là lỗi.

## Điểm cần soi
- Bảng 2.2 và 2.3: có đầu vào nào dẫn tới tắt nhầm, hoặc coi là đã hết trong khi còn sống rồi để lại hai cầu nối; có phủ hết đầu vào không.
- Mục 2.5: start và stop trong lúc luồng tunnel còn dùng is_ours cũ có sinh lỗi mới so với hiện nay không; máy còn thoát được khi gặp KhongRo từ xa không.
- Mục 2.4: đua cấp lại PID, zombie, quá hạn trên hai nền.
- Mục 6: mỗi tiêu chí làm được, đỏ tất định; mỗi quy tắc ở mục 2 có đột biến làm ca đỏ.
## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU LƯỢT TRƯỚC: từng finding của lượt trước vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đọc. Chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ S15;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-danh-tinh-tien-trinh", loai "dac_ta", luot 4, doi_tuong "44fca7e7e3dc2fd2ae1d44c9028c93536886ea603ce011be922000dde648b578", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 2 finding của lượt trước; finding mang sang phải có trong findings với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong, finding_ids [] và muc_cao_nhat_con_mo null.

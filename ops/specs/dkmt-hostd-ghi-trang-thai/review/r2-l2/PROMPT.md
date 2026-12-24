# Review đặc tả lượt 2: dkmt-hostd-ghi-trang-thai r2 (Issue #1871)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit d4b7700d0e66aa9fd31a9f246084926e403d73a6.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp còn mở từ lượt trước, giữ nguyên class_slug: dieu-kien-ghi-truong-va-chuyen-trang-thai, khoa-va-ghi-nguyen-tu-tep-trang-thai, nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien, tuan-thu-trinh-bay-dac-ta. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-ghi-trang-thai-r2.md, sha256 2ee1acf04445f7d9b7e8fee208b5bc95d8a08f089f7d00ad3624ab0d93f802f1.
- Lượt trước: ops/specs/dkmt-hostd-ghi-trang-thai-r1.md, ops/specs/dkmt-hostd-ghi-trang-thai/review/r1-l1/VERDICT.md, ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/dac_ta-1.json. Mục 0 của r2 khai cách xử lý từng finding; đó là lời khai, hãy tự kiểm.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs; scripts/devtunnel-host.ps1; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Packet làm sau, dùng lại hàm của packet này: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r3.md (review riêng, không phải đối tượng ở đây).
- Việc tách packet và thứ tự làm do chủ kho chọn, không phải đối tượng review.

## Điểm cần soi
- Mục 2.4: điều kiện mcpPid ở luồng tunnel khi start vừa khởi động tiến trình nền; thử giữ cổng trong supervise; bước chuẩn bị tính trên bản vừa đọc lại; đổi tunnelId hay cổng.
- Mục 2.3: có thứ tự xen kẽ nào làm mất token mới hoặc làm lệnh ép xoay vô hiệu không.
- Mục 2.1, 2.2: khoá, tạo tệp, lỗi đọc trên cả Windows và Linux.
- Mục 6: mỗi tiêu chí G1 tới G17 làm được, đỏ tất định, và mỗi quy tắc ở mục 2 có đột biến làm ca đỏ. Ước lượng ở mục 3 có trung thực không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU LƯỢT TRƯỚC: từng finding của lượt trước vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đọc. Chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ F08;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-ghi-trang-thai", loai "dac_ta", luot 2, doi_tuong "2ee1acf04445f7d9b7e8fee208b5bc95d8a08f089f7d00ad3624ab0d93f802f1", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 7 finding của lượt trước; finding mang sang phải có trong findings với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong, finding_ids [] và muc_cao_nhat_con_mo null.

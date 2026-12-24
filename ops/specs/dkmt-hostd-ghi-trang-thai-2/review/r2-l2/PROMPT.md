# Review đặc tả lượt 2: dkmt-hostd-ghi-trang-thai-2 r2 (Issue #1874)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 1cc904f2c9353b75ed10ed2e8684f14322f46804.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp còn mở từ lượt trước, giữ nguyên class_slug: dieu-kien-ghi-truong-va-chuyen-trang-thai, nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien. Lớp đã đóng ở lượt trước: khoa-va-ghi-nguyen-tu-tep-trang-thai, tuan-thu-trinh-bay-dac-ta; quét lại cả các lớp ấy, vì bản này đổi mã và quy tắc. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md, sha256 5c0206d94c073454971f8914eb18ac263c02db18104b8e2b916541d44e016679.
- Lượt trước: ops/specs/dkmt-hostd-ghi-trang-thai-2-r1.md, ops/specs/dkmt-hostd-ghi-trang-thai-2/review/r1-l1/VERDICT.md. Kiểm F01 và F02 đã đóng thật chưa, và có ca hay quy tắc nào của r1 bị đánh rơi mà không có lý do.
- Mã nền là master d6177c9 (commit này không đổi mã), thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs, netroute.rs; scripts/devtunnel-host.ps1, build-rust.sh; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Mục 7 nang_tran chờ chủ kho duyệt: đánh giá lý do và mức, đừng báo việc chưa duyệt là lỗi. Việc tách packet và thứ tự làm đã chốt, không phải đối tượng review.
- Packet làm sau, dùng lại hàm của packet này: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md (review riêng).
## Điểm cần soi
- Mục 2.3, 2.4: danh tính nay gồm bốn phần (thêm "đã có tệp hay chưa") và không còn ngoại lệ cho giá trị trống. Có lỗi giả nào lúc vận hành thường, hay đường nào người dùng từ xa kẹt không thoát được không.
- Bảng "trường × phép chuyển" ở 2.4: từng ô có đúng với 2.5 tới 2.8 không, có phép chuyển nào thiếu hàng không.
- Mục 2.6: một luật token cho ba nơi; dò mọi thứ tự chạy xen của start, refresh-token, supervise, stop và hai luồng nền.
- Mục 6: mỗi quy tắc ở mục 2 có ca và đột biến; lý do của từng ô "—"; mỗi mục tiêu ở mục 5 có đột biến phá thẳng.
- Mục 11: lời khai về ca G2 có trung thực, có đủ để người thi công xử lý không.
## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU LƯỢT TRƯỚC: từng finding của lượt trước (F01 và F02) vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đọc. Chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ F03;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-ghi-trang-thai-2", loai "dac_ta", luot 2, doi_tuong "5c0206d94c073454971f8914eb18ac263c02db18104b8e2b916541d44e016679", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 2 finding của lượt trước; finding mang sang phải có trong findings với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong, finding_ids [] và muc_cao_nhat_con_mo null; lớp không có finding và đã đóng từ lượt trước thì không đưa vào. Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.

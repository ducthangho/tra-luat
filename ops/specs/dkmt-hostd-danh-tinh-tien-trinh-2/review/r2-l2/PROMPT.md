# Review đặc tả lượt 2: dkmt-hostd-danh-tinh-tien-trinh-2 r2 (Issue #1875)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 1cc904f2c9353b75ed10ed2e8684f14322f46804.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp còn mở từ lượt trước, giữ nguyên class_slug: tieu-chi-nghiem-thu-khong-chay-duoc-hoac-thieu-rang. Lớp đã đóng ở lượt trước: dong-bo-tep-trang-thai-va-thu-tu-tat, mac-ket-khong-ro-va-tu-dong-hoi-phuc; quét lại cả các lớp ấy, vì bản này đổi mã và quy tắc. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r2.md, sha256 e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491.
- Lượt trước: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2-r1.md, ops/specs/dkmt-hostd-danh-tinh-tien-trinh-2/review/r1-l1/VERDICT.md. Kiểm S11 đã đóng thật chưa, và có ca hay quy tắc nào của r1 bị đánh rơi mà không có lý do.
- Mã nền là master d6177c9 (commit này không đổi mã), thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs, netroute.rs; scripts/devtunnel-host.ps1, build-rust.sh; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Mục 7 nang_tran chờ chủ kho duyệt: đánh giá lý do và mức, đừng báo việc chưa duyệt là lỗi. Việc tách packet và thứ tự làm đã chốt, không phải đối tượng review.
- Packet làm trước mà đặc tả này dựa vào: ops/specs/dkmt-hostd-ghi-trang-thai-2-r2.md (review riêng); chỉ báo chỗ hai bên mâu thuẫn.
- Chủ kho đã chọn: chỉ tắt khi chứng minh được là của mình; không rõ thì giữ nguyên và báo lỗi. Việc luồng tunnel, status, refresh-token vẫn dùng is_ours là phạm vi đã chốt, khai ở mục 4; đừng báo là lỗi, chỉ kiểm lời khai có trung thực không.
## Điểm cần soi
- Mục 6: từng ô của các bảng quy tắc × nơi áp dụng có ca bắt đầu từ trạng thái khác trạng thái phải có ở cuối không; bảng 26 dòng của T3 có đúng với 2.2, 2.3 không; đột biến theo từng trường, từng vai.
- Mục 6.3: từng câu của mục 2 có ca chưa; lời khai "không sửa mã, ca có sẵn của #1874" có đúng không.
- Đặc tả này đã dựng lại trên r2 của #1874: có chỗ nào mâu thuẫn hay còn trỏ hành vi của bản cũ không.
- Mục 2 được khai là không đổi so với r1, trừ chỗ trỏ sang bản mới của #1874: kiểm lại bằng cách đọc hai bản.
## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU LƯỢT TRƯỚC: từng finding của lượt trước (S11) vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đọc. Chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ S12;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-danh-tinh-tien-trinh-2", loai "dac_ta", luot 2, doi_tuong "e495a11a1fa95061c8844a5ef9955c45529e79675785f77dba0dea6885472491", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 1 finding của lượt trước; finding mang sang phải có trong findings với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong, finding_ids [] và muc_cao_nhat_con_mo null; lớp không có finding và đã đóng từ lượt trước thì không đưa vào. Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.

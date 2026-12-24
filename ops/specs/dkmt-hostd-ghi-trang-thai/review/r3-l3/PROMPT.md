# Review đặc tả lượt 3: dkmt-hostd-ghi-trang-thai r3 (Issue #1871)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 619e7c20a98d08468a0129e8d7bfa22d07c6628e.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Lớp còn mở từ lượt trước, giữ nguyên class_slug: dieu-kien-ghi-truong-va-chuyen-trang-thai, khoa-va-ghi-nguyen-tu-tep-trang-thai, nghiem-thu-thieu-co-lap-va-lo-hong-dot-bien, tuan-thu-trinh-bay-dac-ta. Quét lại trọn từng lớp này, kể cả chỗ lượt trước không nêu. Xét thêm biểu hiện MỚI do bản vá sinh ra.
3. Chỉ mở class_slug mới khi cơ chế thật sự khác; ghi vì sao không thuộc lớp cũ.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-ghi-trang-thai-r3.md, sha256 c59e4f5ed2d847ae61a57f511995ed4b4a53687f8f5604bbb0495957f3f34018.
- Lượt trước: ops/specs/dkmt-hostd-ghi-trang-thai-r2.md, ops/specs/dkmt-hostd-ghi-trang-thai/review/r2-l2/VERDICT.md, ops/specs/dkmt-hostd-ghi-trang-thai/review/verdict_lop/dac_ta-2.json. Mục 0 của r3 khai cách xử lý; đó là lời khai, hãy tự kiểm.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs, main.rs, http_server.rs, bridge.rs; rust/common/osutil.rs, basics.rs; scripts/devtunnel-host.ps1; references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Packet làm sau, dùng lại hàm của packet này: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r4.md (review riêng, không phải đối tượng ở đây).
- Chủ kho đã chọn việc tách packet và thứ tự làm; không phải đối tượng review. Mục 7 nang_tran chờ chủ kho duyệt: đánh giá lý do và mức, đừng báo việc chưa duyệt là lỗi. Đây là revision cuối được phép.

## Điểm cần soi
- Mục 2.3: luật từ chối có chặn nhầm start, refresh-token hay lịch nền trong lúc vận hành thường không; có đường nào người dùng từ xa kẹt mà không thoát được không.
- Mục 2.4 tới 2.7: chạy xen start, stop, refresh-token, supervise và hai luồng nền; có thứ tự nào vẫn mất token mới, mất PID, dùng nhầm cầu nối cũ, hay ghi trạng thái cũ vào trạng thái mới không.
- Mục 2.1, 2.2: khoá, đọc dưới khoá, tệp tạm, rename và quyền trên Windows và Linux; thời gian giữ khoá.
- Mục 6: mỗi tiêu chí làm được, đỏ tất định; mỗi quy tắc ở mục 2 có đột biến làm ca đỏ; danh sách việc ra ngoài đã đủ chưa.
## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- mục ĐỐI CHIẾU LƯỢT TRƯỚC: từng finding của lượt trước vào đúng một nhãn ĐÃ VÁ THẬT, VÁ HỜ, VÁ SINH LỖI MỚI, CHƯA VÁ, kèm bằng chứng tự đọc. Chưa ĐÃ VÁ THẬT thì mang sang, giữ id và class_slug. Finding mới dùng id từ F08;
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-ghi-trang-thai", loai "dac_ta", luot 3, doi_tuong "c59e4f5ed2d847ae61a57f511995ed4b4a53687f8f5604bbb0495957f3f34018", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ 7 finding của lượt trước; finding mang sang phải có trong findings với cùng id và class_slug; bang_lop có dòng cho mọi lớp mở ở lượt trước, lớp đã hết thì trang_thai dong, finding_ids [] và muc_cao_nhat_con_mo null.

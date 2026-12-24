# Review đặc tả lượt 1: PROVIDER-DEEPSEEK-THI-CONG r1 (Issue #1899)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 1ce4261aae2255d78a7ae82432626bac7285f592.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến của lớp; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Báo gọn mọi biểu hiện cùng cơ chế vào một finding.
2. Mỗi finding một class_slug ổn định. Nếu cơ chế trùng một lớp ở mục 9 của đặc tả thì dùng đúng slug ấy; chỉ mở slug mới khi cơ chế thật sự khác, và ghi vì sao.
3. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r1.md, sha256 5e44ef8f9f4e7b163609a4a603df26e5469a44b35189d7ebb813b01eb641fb39.
- Mã nền (commit này không đổi mã): ops/lease_publish.py, ops/lease_publish_test.py, .claude/dev/packet_loop.py, .claude/dev/packet_loop_test.py, ops/bien_nhan_v2.py, .claude/dev/launcher.py.
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ (0036, 0041, 0045, 0050, 0053, 0055, 0060, 0067, 0068, 0069); .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1 và 10 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Các quyết định Q1 tới Q8 ở mục 1 là của chủ kho, không phải đối tượng review; chỉ kiểm đặc tả có làm đúng chúng không.

## Điểm cần soi (không giới hạn ở đây)
- Mọi nơi trong hai cổng và mã khác của kho đang liệt kê provider, họ model, surface hay transport, hoặc rẽ nhánh riêng cho google_antigravity: có nơi nào đặc tả bỏ sót khiến lease hay state deepseek bị xử lý sai, bị nhận nhầm, hoặc lách được điều kiện mục 2.3 không.
- Mọi đường vào có thể đưa deepseek vào vai reviewer, hoặc cho provider khác mượn họ deepseek: init, record-lease, begin-attempt, record-review, status, kiem-merge, ngữ cảnh lease, lease role reviewer, successors.
- Mã thoát ở bảng 2.4 có khớp mã nền không. Bảng 6.1 và 6.2: mỗi điều của mục 2 đã có ca chưa; mỗi đột biến có thật sự làm đỏ đúng ca ấy không; có ca nào xanh vì lý do khác không.
- Mục 2.6 và A3 tới A5: đếm có khớp protocol hiện tại không; còn chỗ nào của protocol phải đổi mà chưa nêu không.
- Mục 2.5 có mâu thuẫn với ADR-0036, 0041, 0045, 0050, 0060, 0067 không; điểm nào khai "0 cổng" mà thật ra có cổng, hoặc ngược lại.
- Mục 4 khai _1174_* không nhận packet mới tự do, và thêm HO_CANON sẽ làm mọi record-review có biên nhận dừng ở mã 11: kiểm bằng mã.
- Mục 8 và luat_dung có đúng ADR-0067, ADR-0069 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch;
- từng finding: id từ S01, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "PROVIDER-DEEPSEEK-THI-CONG", loai "dac_ta", luot 1, doi_tuong "5e44ef8f9f4e7b163609a4a603df26e5469a44b35189d7ebb813b01eb641fb39", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu []. Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.

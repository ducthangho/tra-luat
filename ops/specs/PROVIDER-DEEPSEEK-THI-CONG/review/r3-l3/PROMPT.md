# Review đặc tả lượt 3: PROVIDER-DEEPSEEK-THI-CONG r3 (Issue #1899)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 332d86fd9b652c57250c1eb41d70ab0918095155.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. TRƯỚC HẾT, mục "ĐỐI CHIẾU LƯỢT TRƯỚC": xếp TỪNG finding của lượt 2 (S02, S03, S06) vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng tự đọc được trên r3 và mã nền. Verdict lượt 2: ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/r2-l2/VERDICT.md; bản ghi: ops/specs/PROVIDER-DEEPSEEK-THI-CONG/review/verdict_lop/dac_ta-2.json. Lượt 1 ở r1-l1 và dac_ta-1.json, chỉ để tham khảo.
2. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Gộp mọi biểu hiện cùng cơ chế vào một finding. Báo hết trong lượt này.
3. Giữ nguyên class_slug của các lượt trước khi cùng cơ chế; chỉ mở slug mới khi cơ chế thật sự khác, và ghi vì sao.
4. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
5. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r3.md, sha256 b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186. Bản trước để so: ops/specs/PROVIDER-DEEPSEEK-THI-CONG-r2.md.
- Mã nền (commit này không đổi mã): ops/lease_publish.py, ops/lease_publish_test.py, .claude/dev/packet_loop.py, .claude/dev/packet_loop_test.py, ops/bien_nhan_v2.py, .claude/dev/launcher.py.
- Luật: docs/PROTOCOL_DA_PHIEN.md; docs/adr/ (0036, 0041, 0045, 0050, 0053, 0055, 0060, 0067, 0068, 0069); .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Bản thử nêu ở mục 1, 6 và 10 nằm ngoài kho, bạn không đọc được. Kết quả của nó là lời khai của người soạn: đừng coi là bằng chứng, cũng đừng báo việc không đọc được là lỗi; xếp vào "Không đo được".
- Các quyết định Q1 tới Q8 ở mục 1 là của chủ kho, không phải đối tượng review; chỉ kiểm đặc tả có làm đúng chúng không.

## Điểm cần soi (không giới hạn ở đây)
- Mục 2.4, bảng thứ tự với chốt sẵn có: từng dòng có khớp mã nền không (hàm, chốt đứng trước, chốt đứng sau, mã thoát); còn hàm nào có va chạm thứ tự mà bảng chưa nêu không.
- Phạm vi kích hoạt của `_ds_hop_le` ở sáu chỗ: có state hợp lệ nào của packet deepseek hay của provider khác bị khoá oan không; có state sửa tay nào nhắc deepseek vẫn được nhận không.
- `_doi_ho_canon` và ba nơi gọi `_du_dieu_kien_approve`: danh sách nơi đọc HO_CANON có đủ không; chốt ở `accept` có đổi hành vi của packet cũ (claude, openai, gemini) không.
- Bảng 6.2, các dòng P04, P06, P08, P09a tới P09d: đầu vào có dựng được không, mã có đúng theo mã nền không, đột biến nêu cạnh có làm đỏ đúng ca không.
- Mục 1, 2.5, 7, 8 và bảng A6 có nhất quán với nhau và với ADR-0060, ADR-0067 không; câu nào hỏi hay chờ chủ kho mà thiếu mã E, hoặc lấy lời nói trước khi băm tồn tại làm thẩm quyền.
- Phần r2 đã sạch (mục 6.1, 6.3, 2.6) chỉ cần kiểm chỗ r3 có sửa.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- ĐỐI CHIẾU LƯỢT TRƯỚC (ba dòng);
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve;
- từng finding: finding mang sang giữ id cũ, finding mới từ S08; mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- "Đã kiểm và sạch"; "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "PROVIDER-DEEPSEEK-THI-CONG", loai "dac_ta", luot 3, doi_tuong "b00a93c129b63942059e74ffe1577bb978672c30e60116ea3d3df19129d78186", luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ ba finding lượt 2. bang_lop gồm đúng các lớp mở ở lượt 2 cộng các lớp có finding ở lượt này; lớp đã đóng ghi trang_thai "dong", finding_ids [], muc_cao_nhat_con_mo null. Finding lượt trước mang nhãn khác ĐÃ VÁ THẬT phải có mặt trong findings với cùng id và class_slug. Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.

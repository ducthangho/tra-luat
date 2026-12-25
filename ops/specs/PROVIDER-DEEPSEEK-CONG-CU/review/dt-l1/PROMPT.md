# Review đặc tả lượt 1: PROVIDER-DEEPSEEK-CONG-CU r1 (Issue #1927)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ. Thư mục làm việc là clone kho tại commit 25f962c6796cbfd8a825de225fbf5b479105eabf.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal, KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Chỉ một lần đọc ngoài thư mục (kể cả thư mục tạm, thư mục nhà, hay tệp do công cụ tự lưu) cũng làm hỏng cả lượt; tệp dài thì đọc từng khoảng dòng. Trả TOÀN BỘ verdict trong câu trả lời cuối. Dẫn chứng dạng tệp:dòng, không dùng liên kết file://.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068 của repo)
1. Làm theo TỪNG LỚP, không theo từng dòng. Với mỗi lớp: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền mà bất biến ấy có thể vỡ; kiểm từng chỗ; rồi mới báo. Gộp mọi biểu hiện cùng cơ chế vào một finding. Báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định. Lớp nào trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Mỗi lớp còn mở phải có đề xuất vá cho CẢ LỚP ở một chỗ, và một ca kèm đột biến khoá cả lớp.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai, tiêu chí không đo được hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.

## Đối tượng
- Đặc tả: ops/specs/PROVIDER-DEEPSEEK-CONG-CU-r1.md, sha256 2c66a92c7eb75ad4078ceb83fa416d9eca0d926102a2758a257a03a38dc833d0.
- Bản thử: ops/specs/PROVIDER-DEEPSEEK-CONG-CU/ban-thu.patch. Đây là diff người soạn đã chạy; đọc nó để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công.
- Mã nền: ops/lease_publish.py (kiem_github, kiem, _kiem_deepseek), scripts/pkg_secret_scan.py, .claude/dev/packet_loop.py (HO_CANON), .claude/dev/ci_dang_ky_test.py.
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md; docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0045, 0053, 0055, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Quyết định của chủ kho kể ở mục 1 không phải đối tượng review; chỉ kiểm đặc tả có làm đúng chúng không.
- Số đo người soạn đã chạy là lời khai; bạn không chạy lại được thì xếp vào `Không đo được`, đừng báo là lỗi.

## Điểm cần soi (không giới hạn ở đây)
- Rò rỉ: có đường nào đưa nội dung chưa công khai, bí mật hay khoá API vào yêu cầu, biên nhận hay log không; mục 2.2 và 2.1 mục 4 có đủ không.
- Đếm lượt (2.3): có đường nào gọi được lượt thứ tư, hoặc mất lượt oan, theo đúng đặc tả không; phần còn hở có được khai ở mục 10 không.
- Áp nguyên văn (2.4): có bản vá nào áp ra khác điều DeepSeek viết, chạm tệp ngoài write set, hoặc commit lệch mà kiem vẫn đạt không.
- Mục 2.1 dựa vào kiem_github trả mã 9: đọc mã nền xem suy luận ấy có đúng với lease hết hạn, lease bị thay, lease đã rút không.
- Bảng 6: ca có dựng được không, đột biến nêu cạnh có làm đỏ đúng ca không, vế hợp đồng nào của mục 2 chưa có ca.
- Mục 2.6 và diff của ADR-0071 trong bản thử: có nói quá điều công cụ làm được không; có mâu thuẫn với protocol hay ADR khác không.
- Mục 3, 7, 8: khối nang_tran, mã E4 và E5 có đúng ADR-0053, ADR-0067, ADR-0069 không.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó:
- băm đặc tả như được giao (ghi rõ bạn không tự tính băm);
- bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve;
- từng finding, id từ C01: mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất vá cả lớp;
- `Đã kiểm và sạch`; `Không đo được`.
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id `PROVIDER-DEEPSEEK-CONG-CU`, loai `dac_ta`, luot 1, doi_tuong `2c66a92c7eb75ad4078ceb83fa416d9eca0d926102a2758a257a03a38dc833d0`, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider `google_antigravity`, model_family `gemini`}, nguon `stdout`, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding, doi_chieu []. Không thêm khoá nào khác. Chỉ một khối json, đặt cuối cùng.

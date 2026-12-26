# Review đặc tả lượt 3: BIEN-NHAN-DEEPSEEK r3 (Issue #1964)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 9e8dfa57fccfc4420862696f3ce9bc611f708477.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Bộ packet_loop_test.py đầy đủ chạy rất lâu: chỉ chạy ca chọn lọc. Dẫn chứng dạng tệp:dòng.

## Đối tượng
- Đặc tả: ops/specs/BIEN-NHAN-DEEPSEEK-r3.md, sha256 94f4771884f8efd5ae2b573cf4fa3512370e064e53d73aa461e802d2dfba8992.
- Bản thử: ops/specs/BIEN-NHAN-DEEPSEEK/ban-thu-A.patch và ban-thu-AB.patch (đã gồm A), áp lên nền 3a2435b8 hoặc commit hiện tại. Đọc và chạy để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Mã nền: ops/bien_nhan_v2.py (_thieu, _nguon_tra_model, _giai_ho_va_bc), .claude/dev/packet_loop.py (HO_CANON, _nc_hop_le, _ds_hop_le, _doi_ho_canon, _du_dieu_kien_approve, cmd_init, cmd_record_review, cmd_mo_lai, cmd_accept), ops/lease_publish.py (_kiem_deepseek và các chốt danh tính quanh nó), ops/deepseek_ban_va.py (lenh_goi).
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md; docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0045, 0050, 0053, 0060, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Quyết định của chủ kho (tách A và B, dùng Codex làm reviewer) không phải đối tượng review. Bạn thuộc họ được phần B cho thêm quyền: đừng đánh giá nên hay không nên chọn B; chỉ kiểm phần B nói đúng, đủ và đo được.

## ĐỐI CHIẾU LƯỢT TRƯỚC (làm trước hết)
Verdict lượt 2: ops/specs/BIEN-NHAN-DEEPSEEK/review/dt-l2/VERDICT.md. Finding còn mở sau lượt 2 chỉ có C01; C02 đã đóng ở lượt 2. Xếp C01 vào đúng một nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT, kèm bằng chứng bạn tự đo trên r3 và bản thử mới; chạy lại phản chứng của cả lượt 1 và lượt 2. Mục 11 của r3 nói cách vá: một bất biến hai tập bằng nhau thay cho vá từng trường.
Soi kỹ bất biến ấy: nó có phát biểu đúng và đủ không; ma trận ở t314 và ds1899_danh_tinh có thật sự phủ mọi tổ hợp và cả hai chiều không; ngoài bề mặt và vận chuyển còn trường nào của lease mà packet DeepSeek khai hợp lệ ở đầu vòng nhưng không bao giờ ghi được kết quả không. Các giới hạn đã khai ở mục 10 (human_audited là đường audit riêng ở K4, human để trống trường, lease Codex ngoài DeepSeek): kiểm lời khai có đúng sự thật không.
Phần A không đổi từ r2 (ban-thu-A.patch giống hệt); chỉ cần kiểm lại chỗ phần B chạm vào nó. Rồi quét lại mọi lớp.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định. Giữ nguyên slug của lượt 1, lượt 2 khi cùng cơ chế. Trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm. Người cố ý sửa công cụ hay bịa biên nhận nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.
5. Mỗi finding P2 trở lên có phản chứng hay dẫn chứng cụ thể, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Điểm cần soi (không giới hạn ở đây)
- Ba ca c14, c40, c76 của bien_nhan_v2_test.py cần object 0bf2a8a7a094d9df0a84eec807c5c5e5d89d87c2 và ref refs/remotes/origin/master; clone này đã có object ấy.
- A2: có biên nhận nào khai deepseek sai vai hay lệch provider và họ mà vẫn qua; có biên nhận hợp lệ nào bị bắt nhầm, kể cả executor Antigravity, Claude, Codex, human, và biên nhận cũ.
- A3: bỏ ba chốt có thật sự không còn đường tới, hay còn đường làm hỏng (KeyError, họ lạ trong state cũ, lane mặc định, lane ADR-0054, đường WP1174).
- A4: ca âm và ca dương có đo đúng điều đặc tả nói cho từng lệnh, từng lane không.
- Mục Chuyển tiếp: thứ tự land, các PR đang mở dựa trên nền cũ, lệnh goi của ops/deepseek_ban_va.py đọc HO_CANON trên origin/master.
- Phần B: hai cổng có chấp nhận đúng cùng một tập không; lease Executor và lease Reviewer có khớp nhau; danh tính Codex thiếu trường, bề mặt codex_service; cross_approved; bộ đếm lời gọi Codex.
- Mục 0 và 3: cơ chế chọn phan_b có đủ rõ để hai người đọc cùng làm một việc; nang_tran có đúng ADR-0053; mã E có đúng ADR-0067.
- Mục 6: vế nào của mục 2 chưa có ca hay đột biến; tiêu chí nào không thể đỏ; số đo có tái lập được không.
- Có tài liệu, skill hay mã nào khác trong kho nói luật reviewer của deepseek hay điều kiện chưa dùng được mà write set bỏ sót không.

## Đầu ra
Câu trả lời cuối là toàn bộ verdict. Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả bạn tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; bảng ĐỐI CHIẾU LƯỢT TRƯỚC (dòng C01); từng finding (finding mang sang giữ id cũ, finding mới từ C03), mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch (kèm lệnh đã chạy và kết quả); mục Không đo được. Dòng cuối cùng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema, packet_id BIEN-NHAN-DEEPSEEK, loai dac_ta, luot 3, doi_tuong 94f4771884f8efd5ae2b573cf4fa3512370e064e53d73aa461e802d2dfba8992, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp mở ở lượt 2 cộng các lớp có finding ở lượt này (lớp đã đóng ghi trang_thai dong, finding_ids [], muc_cao_nhat_con_mo null), doi_chieu [{finding_id_truoc, class_slug, nhan, bang_chung}] đủ một finding lượt 2 là C01. Finding lượt trước mang nhãn khác ĐÃ VÁ THẬT phải có trong findings với cùng id và class_slug. luc phải muộn hơn luc của ops/specs/BIEN-NHAN-DEEPSEEK/review/verdict_lop/dac_ta-2.json. Kiểm bằng packet_loop.py kiem-verdict có --truoc trỏ tệp ấy. Không thêm khoá nào khác.

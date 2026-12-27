# Review đặc tả lượt 1: DEEPSEEK-REVIEWER-CODEX r1 (Issue #1992)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 05b1a2a3b869c03894452455bf48d614463c7587.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Bộ packet_loop_test.py đầy đủ chạy rất lâu: chỉ chạy ca chọn lọc. Dẫn chứng dạng tệp:dòng.

## Đối tượng
- Đặc tả: ops/specs/DEEPSEEK-REVIEWER-CODEX-r1.md, sha256 cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f.
- Bản thử: ops/specs/DEEPSEEK-REVIEWER-CODEX/ban-thu.patch, áp lên nền 9bf300c6 hoặc commit hiện tại. Đọc và chạy để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Mã nền: ops/lease_publish.py (_kiem_deepseek, _kiem_provider_identity, kiem), .claude/dev/packet_loop.py (_ds_hop_le, _nc_hop_le, cmd_init, _verify_lease_ref, _du_dieu_kien_approve, cmd_record_review, cmd_mo_lai, cmd_accept, kiem-merge K4), ops/bien_nhan_v2.py (_thieu, PROVIDER_HOP_DONG), ops/deepseek_ban_va.py (doc_lease).
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md; docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0045, 0050, 0053, 0060, 0063, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Packet mới, tách từ #1964 (ADR-0069 Q3 mục 2). Hồ sơ ba lượt cũ nằm ở tag: git show luu-tru/ops/bien-nhan-deepseek-spec:ops/specs/BIEN-NHAN-DEEPSEEK/review/dt-l3/VERDICT.md (và dt-l1, dt-l2). C01 ở đó (lớp lo-vai-va-danh-tinh-hai-cong) là lý do packet này tồn tại: kiểm nó có được đóng cho cả lớp không. Còn hở thì báo thành finding mới của packet này, giữ slug cũ.

## Cách làm: REVIEW THEO PHÂN LỚP (ADR-0060 và ADR-0068)
1. Theo TỪNG LỚP: nêu một câu bất biến; liệt kê MỌI chỗ trong đặc tả, bản thử và mã nền nó có thể vỡ; kiểm từng chỗ; gộp mọi biểu hiện cùng cơ chế vào một finding; báo hết trong lượt này.
2. Mỗi finding một class_slug ổn định. Trùng cơ chế với mục 9 của đặc tả thì dùng đúng slug ở đó.
3. Phạm vi đe doạ: phiên điều phối làm đúng quy trình nhưng có thể nhầm. Người cố ý sửa công cụ hay bịa biên nhận nằm ngoài.
4. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở. Chỉ xếp P2 trở lên khi làm đúng đặc tả sẽ sinh hành vi sai cụ thể, tiêu chí không đo được, hoặc trái luật; gợi ý trình bày hay chi tiết người thi công tự quyết được là P3.
5. Mỗi finding P2 trở lên có phản chứng hay dẫn chứng cụ thể, đề xuất vá cả lớp ở một chỗ, và ca kèm đột biến.

## Điểm cần soi (không giới hạn ở đây)
- Ba ca c14, c40, c76 của bien_nhan_v2_test.py cần object 0bf2a8a7a094d9df0a84eec807c5c5e5d89d87c2; clone này đã có. Năm ca t136 t139 t222 t231 t235 của lease_publish_test.py đỏ sẵn ở máy này (Git không báo TLS). Đặt PYTHONDONTWRITEBYTECODE=1.
- Bất biến §2: có cấu hình nào của packet deepseek mà cổng lease, init hay record-lease nhận rồi cuối vòng từ chối, trên MỌI trường chứ không chỉ bốn trường của bảng; có cấu hình hợp lệ nào bị bắt nhầm, kể cả lease ngoài DeepSeek, lease cũ, lease Reviewer người.
- Quyết định chỉ nhận cross_approved cho reviewer model: có chặn mất đường hợp lệ nào đang có luật (ADR-0063 human audit, WP1174, same_provider_approved) không, có trái ADR hay protocol nào không.
- §4 loại các lỗ chung ra ngoài phạm vi: ranh giới ấy có hợp lý và có khai đúng không.
- §6: vế nào của §2 chưa có ca hay đột biến; tiêu chí nào không thể đỏ; số đo có tái lập được không.
- §3 nang_tran, §8 mã E, §9 lớp mang sang: đúng ADR-0053, ADR-0067, ADR-0069 không.
- Tài liệu, skill hay mã nào khác trong kho nói luật reviewer của deepseek mà write set bỏ sót.

## Đầu ra
Câu trả lời cuối là toàn bộ verdict. Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả bạn tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; từng finding với id C01, C02…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch (kèm lệnh đã chạy và kết quả); mục Không đo được. Dòng cuối cùng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema, packet_id DEEPSEEK-REVIEWER-CODEX, loai dac_ta, luot 1, doi_tuong cdddda25ab5e6b233445bcc35631fdec694f4337e1f9288c8233a64f5095c55f, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu []. Không thêm khoá nào khác.

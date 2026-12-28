# Review đặc tả lượt 2: DEEPSEEK-REVIEWER-CODEX-2 r2 (Issue #2113)

Bạn là reviewer độc lập (họ OpenAI), không có quyền ghi vào kho. Đây là review ĐẶC TẢ, chưa phải review mã. Thư mục làm việc là clone kho tại commit 625cb181ed72137cd76ff6db6ee51bc8ff242bb5.
Bạn ĐƯỢC chạy lệnh để đo. Mọi tệp bạn tạo đặt trong /tmp/claude-0/s/017973176297/scratchpad/rvc/nhap; muốn áp bản thử thì sao chép cây sang đó rồi git apply. KHÔNG sửa, commit hay đổi gì trong thư mục làm việc. KHÔNG push, KHÔNG gọi gh, KHÔNG gọi API nào ngoài mạng, KHÔNG đọc hay in biến môi trường, khoá, token, ~/.codex, ~/.claude, ~/.config. Bộ packet_loop_test.py đầy đủ chạy rất lâu: chỉ chạy ca chọn lọc. Dẫn chứng dạng tệp:dòng.

## Đối tượng
- Đặc tả: ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r2.md, sha256 f48eec4a75b94e0e302548b896605807769e14868285c661c205579dea04f3af.
- Bản thử: ops/specs/DEEPSEEK-REVIEWER-CODEX-2/ban-thu-r2.patch, áp lên commit hiện tại (mã nền là b11a2ef0). Đọc và chạy để kiểm đặc tả có khớp hành vi thật và để tìm lỗ. Nó chưa phải mã thi công; lỗi chỉ nằm ở bản thử mà đặc tả đã nói đúng thì là P3.
- Mã nền: ops/lease_publish.py (_kiem_deepseek, _kiem_provider_identity, kiem), .claude/dev/packet_loop.py (_ds_hop_le, _nc_hop_le, cmd_init, _verify_lease_ref, _du_dieu_kien_approve, cmd_record_review, cmd_mo_lai, cmd_accept, kiem-merge K4), ops/bien_nhan_v2.py (_thieu, PROVIDER_HOP_DONG), ops/deepseek_ban_va.py (doc_lease).
- Luật: docs/adr/0071-deepseek-executor-chi-soan-ban-va.md; docs/PROTOCOL_DA_PHIEN.md; docs/adr/ 0045, 0050, 0053, 0060, 0063, 0067, 0068, 0069; .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Packet kế nhiệm của #1992 (ADR-0069 Q3 mục 2). Hồ sơ #1992: git show 98fe525438e64461ada69299c61186461b67e6a0:ops/specs/DEEPSEEK-REVIEWER-CODEX/review/ma-l4/VERDICT.md (và dt-l1, ma-l1, ma-l2, ma-l3). Đặc tả #1992 r1 đã được approve; đặc tả này giữ nguyên hợp đồng §2, đổi §1, §4, §6, §9, §10.
- Chủ kho đã quyết trong chat ngày 28-12-2026: khai M01 của #1992 là giới hạn có sẵn trên master và để ngoài phạm vi; phần sửa thuộc #2114. Quyết định ấy không phải đối tượng review. Việc của bạn là kiểm lời khai có đúng không: M01 có thật sự có sẵn trên nền không, ranh giới ở §4 có viết đủ rõ để reviewer mã áp được không, và T9 có thật sự chứng minh không đột biến nào trong bảng §6 chết vì sập không.
- Lượt 1 (r1, băm 20df3f03) là changes_requested: C01 P2 (loi-phep-do-thanh-dat), C02 P3 (so-dem-dot-bien-khong-khop-pham-vi). Toàn văn: ops/specs/DEEPSEEK-REVIEWER-CODEX-2/review/dt-l1/VERDICT.md trong thư mục làm việc. Thêm mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp từng finding ấy vào đúng một nhãn, kèm bằng chứng bạn tự đo. Diff hai bản: git diff --no-index ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r1.md ops/specs/DEEPSEEK-REVIEWER-CODEX-2-r2.md.
- Công cụ T9: ops/specs/DEEPSEEK-REVIEWER-CODEX-2/do_t9.py và do_lease.py. Chạy trên bản sao đã áp bản thử: do_t9.py <kho> i/4 chạy được bốn mảnh song song, mỗi mảnh khoảng hai phút; --tu-kiem dưới hai phút. Tìm đường nào khiến chúng xanh trong khi một đột biến của bảng §6 chỉ chết vì sập. Công cụ này là phép đo của packet, không vào kho mã.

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
- C01 của đặc tả #1992 (nhãn đếm đột biến ds* sai tập): đã sửa ở đây chưa.
- §6: vế nào của §2 chưa có ca hay đột biến; tiêu chí nào không thể đỏ; số đo có tái lập được không.
- §3 nang_tran, §8 mã E, §9 lớp mang sang: đúng ADR-0053, ADR-0067, ADR-0069 không.
- Tài liệu, skill hay mã nào khác trong kho nói luật reviewer của deepseek mà write set bỏ sót.

## Đầu ra
Câu trả lời cuối là toàn bộ verdict. Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả bạn tự tính; bảng lớp (class_slug, bất biến, số chỗ đã quét, finding, trạng thái, mức cao nhất còn mở), kể cả lớp đã sạch, kể cả khi approve; từng finding với id giữ nguyên với finding cũ còn mở, finding mới từ C03, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng, bằng chứng, đề xuất vá; mục Đã kiểm và sạch (kèm lệnh đã chạy và kết quả); mục Không đo được. Dòng cuối cùng: KET_LUAN: approve hoặc KET_LUAN: changes_requested.
Ngoài ra ghi đúng một đối tượng JSON verdict_lop.v1 (ADR-0069 Q5) vào tệp KET_QUA_FILE được giao: schema, packet_id DEEPSEEK-REVIEWER-CODEX-2, loai dac_ta, luot 2, doi_tuong f48eec4a75b94e0e302548b896605807769e14868285c661c205579dea04f3af, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider codex, model_family openai}, nguon stdout, ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}] gồm đúng các lớp có finding ở lượt này, doi_chieu đúng hai phần tử cho C01 và C02, mỗi phần tử đúng bốn khoá finding_id_truoc, class_slug, nhan (CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT), bang_chung (chuỗi khác rỗng). Không thêm khoá nào khác.

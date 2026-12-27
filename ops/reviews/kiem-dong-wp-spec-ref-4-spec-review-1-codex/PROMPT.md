Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA 522d033915c6cabb42cf2642dd642f08ab87fcea. Mỗi finding một class_slug ổn định; dùng lại slug ở mục 5b của đặc tả khi cùng lớp; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0–P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Việc: REVIEW ĐẶC TẢ (chưa có mã) ops/specs/kiem-dong-wp-spec-ref-4-r1.md, lượt 1, packet Issue #1985. Đây là kế nhiệm lần ba. Ba packet trước dừng cứng theo ADR-0069. Verdict gần nhất (packet -3): git fetch origin ops/kiem-dong-wp-spec-ref-3-spec-r1 rồi git show 0ab79cd:ops/reviews/kiem-dong-wp-spec-ref-3-spec-review-1-codex/VERDICT.md; packet -4 chỉ vá F03 (N3) và F10 (N2) của verdict ấy, đối chiếu bằng git diff 592da85:ops/specs/kiem-dong-wp-spec-ref-3-r1.md 522d033915c6cabb42cf2642dd642f08ab87fcea:ops/specs/kiem-dong-wp-spec-ref-4-r1.md và xếp F03, F10 vào bốn nhãn CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI, ĐÃ VÁ THẬT. Verdict cũ hơn: git fetch origin ops/kiem-dong-wp-spec-ref-2-spec-r1, rồi git show 131f790:ops/reviews/kiem-dong-wp-spec-ref-2-spec-review-3-codex/VERDICT.md (và review-1, review-2). Chủ kho đã chọn dời việc đo độ đủ của đột biến sang review mã (N3 cộng full_mutant_audit ADR-0060 M9). Đặc tả không còn danh mục chốt; đừng đòi lại danh mục ấy ở mức đặc tả, nhưng hãy xét N3 có đủ ràng buộc để review mã làm được việc đó không.

Tự đo:
1. Q1 có chép đúng doc_dac_ta, doc_blob, _duong_sach, _khop không? Ca NUL (F10 lượt trước) đã được xử lý đúng ở N2 không, và quy định chỉ bắt ValueError/OSError từ _git_do có an toàn không?
2. N1 và N2 có đo đúng hành vi, có ca nào đỏ hay xanh vì lý do khác không?
3. N3 có hợp ADR-0060 M9 và ADR-0069 Q2 không?
4. Mục 5b có đúng ADR-0069 Q3 không?
5. Q2 vào D4 có làm vỡ ca hiện có hay luồng mien_cong D4 không? Trần 450 dòng thêm có khả thi không? H1 đúng dạng không?

Không sửa tệp nào. Viết VERDICT tiếng Việt: bảng finding, bảng lớp. Dòng không rỗng CUỐI CÙNG phải đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: request_changes

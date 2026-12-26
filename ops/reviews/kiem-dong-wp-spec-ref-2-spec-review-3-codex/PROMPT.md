Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA 7cbb6102aa320b82c33f5dab68e55d9f871295fe. Mỗi finding một class_slug ổn định; dùng lại slug của packet tiền nhiệm khi cùng lớp (bảng mục 5b của đặc tả); quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0–P3; approve chỉ khi 0 P0, P1, P2 mở. Chốt phân loại Windows theo đúng thứ tự của M3.

Việc: REVIEW ĐẶC TẢ (chưa có mã) ops/specs/kiem-dong-wp-spec-ref-2-r3.md, lượt 3, packet Issue #1985. Đây là packet KẾ NHIỆM của kiem-dong-wp-spec-ref, dừng cứng theo ADR-0069 Q4 mục 4 sau ba lượt review đặc tả. Ba verdict cũ: git fetch origin ops/kiem-dong-wp-spec-ref-spec-r1 rồi git show 7937c91:ops/reviews/kiem-dong-wp-spec-ref-spec-review-3-antigravity/VERDICT.md (và -review-1-codex, -review-2-antigravity). Đặc tả cũ: git show 729a833:ops/specs/kiem-dong-wp-spec-ref-r1.md. Bản kế nhiệm giữ Q1–Q4, chỉ viết lại mục 5 nghiem_thu thành tiêu chí đo (N1 đột biến từng chốt trên Linux và Windows) thay vì danh sách ca dựng sẵn.

Lượt 2 (Codex, trên 3005dd5, đặc tả r2): git show 7cbb6102aa320b82c33f5dab68e55d9f871295fe:ops/reviews/kiem-dong-wp-spec-ref-2-spec-review-2-codex/VERDICT.md; lượt 1: ...-review-1-codex/VERDICT.md. Bản vá: git diff 3005dd5:ops/specs/kiem-dong-wp-spec-ref-2-r2.md 7cbb6102aa320b82c33f5dab68e55d9f871295fe:ops/specs/kiem-dong-wp-spec-ref-2-r3.md. Mục ĐỐI CHIẾU LƯỢT TRƯỚC xếp finding F03 của lượt 2 vào bốn nhãn kèm bằng chứng tự đo; chạy lại chính các phản chứng mục 3 của lượt 2 trên danh mục N1 mới. r3 là revision cuối được phép (ADR-0069 Q2).

Tự đo, đừng nhận lời khai:
1. Q1 còn chép đúng thứ tự và mọi vế của doc_dac_ta, doc_blob, _duong_sach, _khop trong ops/kiem_dong_wp_gate.py không?
2. Mục 5 mới có đóng được các finding còn mở của lượt 3 cũ (F03, F04, F05, F07) theo cấu trúc không: N1 có đủ chặt để một executor không thể nộp bảng đột biến yếu (ca chết vì lý do khác, chốt bị bỏ sót, nền Windows không đo) mà vẫn đạt; N3 loại ca thay _git_do có đúng không; N5 trỏ nguyên văn M3 có hở không?
3. Mục 5b hinh_dang_ke_thua có đúng ADR-0069 Q3 không? Tách có đúng Q3 mục 2 không (packet_id mới, đặc tả mới)?
4. Q2 vào D4 có làm vỡ ca hiện có trong .claude/dev/packet_loop_test.py hay luồng mien_cong D4 không? Trần 450 dòng thêm và write set hai tệp có khả thi với N1 không?
5. H1 đúng dạng # <packet_id> r<N> — <tên>.

Không sửa tệp nào. Viết VERDICT tiếng Việt: bảng finding (id, class_slug, mức, chỗ, bằng chứng tự đo, đề xuất), bảng lớp. Dòng không rỗng CUỐI CÙNG phải đúng một trong hai: KET_LUAN: approve hoặc KET_LUAN: request_changes

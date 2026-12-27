Bạn là reviewer độc lập (Codex) review ĐẶC TẢ, lượt 1, của packet wp1929 r1 trong repo này. Người soạn là phiên Claude. Trả lời bằng tiếng Việt.

Thư mục làm việc hiện tại là sandbox. `cay-kho/` là clone đầy đủ, HEAD = b4509cfe3c9e8fbbd3533ea008e90a5a4011b056.
Đối tượng review: `cay-kho/ops/specs/wp1929-r1.md`, sha256 phải là 3b3f33fa3190f8bcf91977a22ced09673a5311e60f8fa3e6cec7d83e8b17a31c (kiểm trước, lệch thì dừng và báo blocked).
Kèm theo: `cay-kho/ops/specs/wp1929/ban-thu.patch` là bản thử của người soạn (áp trên origin/master 93ada135), chỉ là căn cứ, không phải ứng viên.
`bang-chung/`: T.json và B.json là biên nhận hai lượt chạy khô trên kho thật bằng bản thử và mã nền; `ngay-nhanh.txt` là ngày committer, SHA, tên nhánh đọc từ gương của T; `so.py` là script so (đường dẫn trong đó là của máy người soạn). Lượt này không có mạng; đừng gọi GitHub.

Áp ADR-0060 và ADR-0068 của repo này. Mỗi finding một class_slug ổn định; quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

Phải đọc: đặc tả; docs/adr/0070-*.md; ops/don_rac.py (lenh_nhanh, xet_xoa, TienDo, dung_guong, main); phần liên quan trong ops/don_rac_test.py; .github/workflows/ops-don-rac-lich.yml; docs/THE_VONG_VA_REVIEW.md; .claude/skills/soan-spec/SKILL.md mục 2 và 4; ADR-0060 M3, M9; ADR-0067; ADR-0069.

Việc cần đo, không chỉ đọc:
1. Dựng một bản sao rời trong sandbox từ 93ada135f6b702c21e6f30efd1395b044def4b2a, áp ban-thu.patch, chạy `python3 -B ops/don_rac_test.py --mot-ca <ca>` cho ba ca mới y01, y02, y03 và ca h4_toi_da_cu_nhat_truoc; chạy ba ca mới với DON_RAC_MA trỏ mã nền (có lease_publish.py cạnh nó). Trọn bộ mất khoảng 2 đến 5 phút nếu chạy tuần tự, không bắt buộc.
2. Đo lại từng con số trong đặc tả đo được offline: blob ở mốc, 530/484/129/138/392/355, kích thước bản thử, số ca và đột biến.
3. Kiểm từng mục tiêu G1–G5 có chiếu vào write_set, có tiêu chí có thể đỏ, có đột biến; tiêu chí A1–A5 có xanh giả hay đỏ oan không; đặc tả có mâu thuẫn nội tại, có trái ADR-0070, ADR-0067, ADR-0069 hay luật L1–L7 của soan-spec không; có chỗ người thi hành phải đoán không.
4. Săn ít nhất 6 hướng độc lập về cách luật này có thể xoá nhầm nhánh dưới 7 ngày, giữ nhầm vô hạn, hay làm hỏng lượt dọn: mỗi hướng ghi giả thuyết, lệnh, output thật cắt gọn, kết luận LỖI / KHÔNG PHẢI LỖI / KHÔNG ĐO ĐƯỢC.
5. Chốt phân loại Windows theo đúng thứ tự các bước của M3 cho write_set và bản thử: required hay not_required, kèm lý do.

Giới hạn: chỉ ghi trong sandbox này, không sửa `cay-kho/` (dùng bản sao rời), không push. Finding phải là vấn đề thật, có hậu quả nêu được; góp ý câu chữ để P3. Với mỗi finding từ P2 trở lên nêu rõ câu hay mục cần đổi và đề nghị cách vá cho cả lớp.

Ghi `VERDICT.md` ở gốc sandbox NGAY từ đầu với `verdict: blocked`, cập nhật dần, cuối cùng đủ các mục: verdict (approve | changes_requested | blocked), reviewed_sha, spec_sha256, BẢNG LỚP (slug, finding IDs, mức còn mở, phương án chung, phép kiểm và giới hạn), FINDING chi tiết, BẢNG SĂN, BẢNG ĐO (khẳng định, đặc tả khai, đo được, khớp?), CHỐT WINDOWS.
Câu trả lời cuối cùng tóm tắt ngắn; dòng KHÔNG RỖNG cuối cùng phải là đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

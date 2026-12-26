Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Đây là review ĐẶC TẢ (chưa có mã): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
KHÔNG tự soạn dữ liệu phá hay mã khai thác: hướng thử mới thì mô tả bằng lời. Không sửa tệp, không commit, không ghi GitHub, không gọi mạng.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: 92c7b4ded3afaa7bca1b7c0ef3b5aab5432dc9a9. Đặc tả: `ops/specs/wp1981-r2.md` (Issue #1981), revision 2, lượt review đặc tả 3 của packet, lượt 1 của revision 2.
Lượt 2: `9a711ba4c6f0d037e9b587f4c96561691d39e0d0` (`ops/specs/wp1981-r1.md`), verdict ở `/tmp/claude-0/s/589887527048/scratchpad/rvw/truoc-1981-2.md`; lượt 1 ở `truoc-1981-1.md` cùng thư mục.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử đủ chức năng (không phải ứng viên): `/tmp/claude-0/s/589887527048/scratchpad/tac/thu3/`. Chạy bộ ca: `cd /tmp/claude-0/s/589887527048/scratchpad/tac/thu3 && GIT_CONFIG_GLOBAL=/dev/null python3 -B .githooks/pre_push_test.py` (khoảng 10 giây, mong `14/14 dat`).

Làm theo thứ tự:
1. `git diff 9a711ba4c6f0d037e9b587f4c96561691d39e0d0:ops/specs/wp1981-r1.md 92c7b4ded3afaa7bca1b7c0ef3b5aab5432dc9a9:ops/specs/wp1981-r2.md`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F-13, F-14, từng biểu hiện, bằng chứng tự đo.
2. Mỗi câu trong mục *Giới hạn* là một lời khai vận hành: đo từng câu trên clone tạm; câu nào sai thì nêu, gom hết trong lượt này.
3. Rà nhanh phần còn lại, chỉ nêu P2 trở lên khi có hậu quả cụ thể và bằng chứng đo; còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ.

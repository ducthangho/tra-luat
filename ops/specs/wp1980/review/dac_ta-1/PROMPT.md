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
SHA: 4c81a4fc6781db27d6f09714c07de8d2569a030f. Đặc tả: `ops/specs/wp1980-r1.md` (Issue #1980), revision 1, lượt review đặc tả 1. Dữ liệu kèm: `ops/specs/wp1980/do/`.
Packet kế nhiệm của wp1959 theo ADR-0069 Q3. Thiết kế mã, write set và A1 đến A8 giữ nguyên từ wp1959 r3; mục canary sau merge bị bỏ. Sáu verdict của wp1959 để đối chiếu lớp kế thừa: `/tmp/claude-0/s/589887527048/scratchpad/rvw/truoc-1959-1.md` đến `truoc-1959-6.md`. Bản cũ: `git show 7bd8ae8e762906175be3926a8767a1c469f94079:ops/specs/wp1959-r3.md`.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử để tham khảo, đã chuyển mọi đồ gá cũ ở bảng A7, chưa có ca mới (không phải ứng viên): `/tmp/claude-0/s/589887527048/scratchpad/tac/thu1/ops/`.

Làm theo thứ tự:
1. So đặc tả này với wp1959 r3: phần nào đổi, và việc bỏ mục canary có để lại lời khai, tham chiếu hay tiêu chí nào treo không.
2. Năm lớp kế thừa: kiểm nhanh từng lớp còn đóng, hoặc phần sinh ra nó thật sự không còn.
3. Xét trọn đặc tả như executor sắp thi công: chỗ nào còn khiến làm sai, xanh giả hay đỏ giả. Chạy lại A1 (ba đối chứng) nếu cần.
4. Finding mới chỉ ở mức P2 trở lên khi có hậu quả cụ thể và bằng chứng đo; còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ phải dùng đúng `class_slug` cũ.

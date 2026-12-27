Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Đây là review ĐẶC TẢ (chưa có mã): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: e45b991386cedb5bef41df16f7adfabce1b715eb. Đặc tả: `ops/specs/wp2015-r1.md` (Issue #2015), revision 1, lượt review đặc tả 1. Mã nền ở cùng checkout.
Bản thử để tham khảo và đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: hai lần chạy của lượt CI 52035161783; phép quét người giữ lease lúc 04:22Z.

Làm theo thứ tự:
1. Kiểm từng lời khai kỹ thuật ở *Nguyên nhân*, *muc_tieu*, *ngoai_pham_vi* với mã nền; đo lại các con số ở *Kích thước* và số ca, số đột biến của B.
2. A1 đến A5: tiêu chí nào có thể xanh giả hay đỏ giả; bảy đột biến có thật sự bị t144 giết vì đúng lý do; có cách làm sai nào mà cả A1 lẫn A2 đều không bắt.
3. Khối YAML, tiêu đề, dòng khai trần, pham_vi_e và điều kiện mốc có đúng luật repo không (PROTOCOL, ADR-0053, 0055, 0060, 0067, 0069, skill soan-spec).
4. Kèm bảng lớp, rồi kết luận.

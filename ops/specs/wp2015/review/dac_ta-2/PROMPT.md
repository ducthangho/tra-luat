Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Đây là review ĐẶC TẢ (chưa có mã): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: b3b234db34bdf5fab0e4a79b5cd97daacfca3704. Đặc tả: `ops/specs/wp2015-r1.md` (Issue #2015), revision 1, lượt review đặc tả 2 (lượt cuối được phép của revision này). Mã nền ở cùng checkout.
Lượt 1: `e45b991386cedb5bef41df16f7adfabce1b715eb`, verdict ở `ops/specs/wp2015/review/dac_ta-1/stdout.log`: F01 đến F04 mức P2, F05 mức P3.
Bản thử mới để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu2/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: hai lần chạy của lượt CI 52035161783; phép quét người giữ lease lúc 04:22Z.

Làm theo thứ tự:
1. `git diff e45b991386cedb5bef41df16f7adfabce1b715eb b3b234db34bdf5fab0e4a79b5cd97daacfca3704 -- ops/specs/wp2015-r1.md`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F01 đến F05, đủ mọi biểu hiện, bằng chứng tự đo; chạy lại hai phản chứng của F02 và F03 trên bản thử mới.
2. Bản vá có sinh lỗi mới không: 16 tổ hợp, lượt hai thư mục lỗi, N8 và N9 có bị giết đúng lý do, các con số ở *Kích thước*.
3. Phần không đổi đã được rà ở lượt 1; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ.

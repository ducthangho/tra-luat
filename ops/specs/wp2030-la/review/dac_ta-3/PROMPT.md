Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 3 (lượt 1 của revision 2): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: 812431534e6db08310960163dc62837590346099. Đặc tả: `ops/specs/wp2030-la-r2.md` (Issue #2030), revision 2, SHA-256 926bc088d5ebc5a916b5e8ba71d080046851ea80d1de374416e483be520247b5. Mã nền ở cùng checkout.
Bản ở lượt 2: `ops/specs/wp2030-la-r1.md` (cùng checkout). Verdict lượt 1, 2: `ops/specs/wp2030-la/review/dac_ta-<1,2>/stdout.log`, biên nhận lớp ở `ops/specs/wp2030-la/review/verdict_lop/`.
Bản thử để đo lại, không phải ứng viên, KHÔNG đổi so với lượt 2: `/tmp/claude-0/s/152083527211/scratchpad/banthu30/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease lúc 07:43Z; phép đo trên Windows (đầu ra thô: `/tmp/claude-0/s/152083527211/scratchpad/win_do.txt`, script: `/tmp/claude-0/s/152083527211/scratchpad/do_win.py`).

Làm theo thứ tự:
1. Diff hai bản. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F02 của lượt 2, bằng chứng tự đo; xác nhận câu mới đúng cho từng ca được nêu tên.
2. Dựng lại tệp từ các khối ở mục *Mã ghim* và so blob OID; xác nhận khối mã không đổi so với r1.
3. Quét cả lớp: mọi câu khác trong đặc tả nói ca nào hay đột biến nào canh được điều gì, và mọi câu có thể rộng hơn phép đo. Báo hết trong lượt này.
4. Phần không đổi đã được rà hai lượt; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ. Xuất `verdict_lop.v1` cho lượt 3 ra thư mục tạm và ghi đường dẫn.

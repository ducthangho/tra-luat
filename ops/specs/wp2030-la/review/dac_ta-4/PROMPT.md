Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 4 (lượt 1 của revision 3): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: a69c350d50a15c49b920c054c4692c49a331c5d2. Đặc tả: `ops/specs/wp2030-la-r3.md` (Issue #2030), revision 3, SHA-256 0bc67ec1c055ba3d7af5e304f6a80136dd4cc4966fa11516d1d45413df4548c0. Mã nền ở cùng checkout (cây này đã gồm master `00e522e5defaf43051eb945a68da48f20251bb0f`).
Lý do có lượt này: r2 đã approve ở lượt 3, nhưng wp1535 (PR #2042) vào master và đổi cả hai tệp của write set, nên r3 ghim lại mã nền. Bản ở lượt 3: `ops/specs/wp2030-la-r2.md`. Verdict lượt 1, 2, 3: `ops/specs/wp2030-la/review/dac_ta-<1,2,3>/stdout.log`, biên nhận lớp ở `ops/specs/wp2030-la/review/verdict_lop/`.
Bản thử MỚI để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu30b/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease lúc 11:02Z; phép đo trên Windows (đầu ra thô: `/tmp/claude-0/s/152083527211/scratchpad/win_do4.txt`).

Làm theo thứ tự:
1. Diff r2 và r3: mọi thay đổi phải do việc ghim lại mã nền, không lén đổi mục tiêu, tiêu chí hay phạm vi. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: lượt 3 có 0 finding, ghi rõ như thế.
2. Hai blob mốc khớp master nêu trên; dựng lại tệp từ các khối *Mã ghim* và so blob OID; kiểm wp1535 (`git diff 08d1752de73dc5a79dec79973301fcf99d40b936 00e522e5defaf43051eb945a68da48f20251bb0f -- ops/ci_duong_nhanh.py ops/ci_duong_nhanh_test.py`) không đụng hay tương tác với hàm `kiem_symlink_treo_ca_cay`, ca `t145` và sáu mẫu neo.
3. Tự đo lại trên bản thử: `t145`, vế đỏ trên mã nền, 23 đột biến mới, 40 đột biến cũ liên quan, số ca và số đột biến ở B và ở bản thử, kích thước.
4. Mọi con số và mốc giờ trong r3 còn sót của mốc cũ thì báo hết trong lượt này.
5. Phần không đổi đã được rà ba lượt; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ. Xuất `verdict_lop.v1` cho lượt 4 ra thư mục tạm và ghi đường dẫn.

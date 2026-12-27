Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 2 (lượt cuối của revision này): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: cc368a1710b2a0f73a854da7cd263be8bddb2fab. Đặc tả: `ops/specs/wp2030-la-r1.md` (Issue #2030), revision 1, SHA-256 50f8bc15bd94a72977538853e5d3a9d184e444b7356faa54e57f42b7bb83ad47. Mã nền ở cùng checkout.
Bản ở lượt 1: `git show 3fd03c1c5cda2f5bc8568f90d1e33ae0a2949983:ops/specs/wp2030-la-r1.md`. Verdict lượt 1: `ops/specs/wp2030-la/review/dac_ta-1/stdout.log`, biên nhận lớp ở `ops/specs/wp2030-la/review/verdict_lop/dac_ta-1.json`.
Bản thử mới để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu30/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease lúc 07:43Z; phép đo trên Windows (đầu ra thô: `/tmp/claude-0/s/152083527211/scratchpad/win_do.txt`, script đo mã lỗi: `/tmp/claude-0/s/152083527211/scratchpad/do_win.py`).

Làm theo thứ tự:
1. Diff hai bản. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F01, F02, F03, đủ mọi biểu hiện, bằng chứng tự đo: chạy lại phản chứng của lượt 1 trên bản thử mới.
2. Dựng lại tệp từ các khối ở mục *Mã ghim* và so blob OID; đọc phần mã mới, nhất là biểu thức điều kiện `winerror`/errno và thứ tự ưu tiên toán tử.
3. A1, A2: ca và hai mươi ba đột biến có đúng như đặc tả khai không, có đột biến nào chết sai lý do không.
4. Lời khai còn lại có rộng hơn phép đo không: số ở *Kích thước*, phần Windows, *chua_do_duoc*, docstring.
5. Phần không đổi đã được rà ở lượt 1; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ. Nếu được, xuất `verdict_lop.v1` cho lượt 2 ra thư mục tạm và ghi đường dẫn.

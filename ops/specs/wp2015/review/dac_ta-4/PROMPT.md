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
SHA: ad085188d3d7dbe7baea3c99a3da3eba4161b6e3. Đặc tả: `ops/specs/wp2015-r3.md` (Issue #2015), revision 3, lượt review đặc tả 4 của packet (lượt 1 của revision này). Mã nền ở cùng checkout.
Bản cũ: `ops/specs/wp2015-r2.md`. Verdict lượt 3: `ops/specs/wp2015/review/dac_ta-3/stdout.log`; lượt 1, 2 ở cùng thư mục cha.
Bản thử mới để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu4/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: hai lần chạy của lượt CI 52035161783; phép quét người giữ lease lúc 04:22Z; mục sổ xet_lai_cach_lam của lượt 3 đã đăng ở #2015 (comment 8112264562).

Làm theo thứ tự:
1. `git diff --no-index ops/specs/wp2015-r2.md ops/specs/wp2015-r3.md`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F02 của lượt 3, đủ mọi biểu hiện, bằng chứng tự đo; chạy lại hai phản chứng của lượt 3 trên bản thử mới.
2. Cách làm mới: bốn điều `t145` đòi có thật sự loại mọi cách bỏ, gộp hay cắt bớt dòng của `khong_doc_duoc` không; `t145` có xanh giả hay đỏ giả với cách viết hợp lệ mà đặc tả cho phép không; N12 đến N16 có bị giết đúng lý do.
3. Các con số ở *Kích thước*, phân loại Windows, bảng đếm lớp ở *hinh_dang_ke_thua*.
4. Phần không đổi đã được rà ba lượt; chỉ nêu thêm P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ.

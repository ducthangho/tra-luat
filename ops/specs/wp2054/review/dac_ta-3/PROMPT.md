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
SHA: a19e48fe65aff7761b4354b50a65846b94ef38b2. Đặc tả: `ops/specs/wp2054-r2.md` (Issue #2054), revision 2, SHA-256 ed3edd59750750a0ec4c2e100d13b29d0ff51311047498c4af678d3a36628c90. Mã nền ở cùng checkout (master `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`).
Lượt 2: `678d9684bcd5bfe83aa389a1a50fae322797cb78` (`ops/specs/wp2054-r1.md`), verdict ở `ops/specs/wp2054/review/dac_ta-2/stdout.log`: F1, F2 đóng; F3, F4 mức P2 còn mở. Biên nhận lượt 1 trong kho đã sửa `doi_tuong` thành băm đặc tả, đúng như lượt 2 chỉ ra.
Bản thử để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu54/ops/ci_duong_nhanh_test.py` (SHA-256 bắt đầu `ba68607fd3b867fc`). Lượt 2 chỉ nhầm đường dẫn là lỗi bàn giao của người soạn, nay đã đúng. So với bản lượt 2 chỉ đổi câu chữ docstring và chú thích, vì ca `t98b` đỏ khi chú thích có số đo không neo. Muốn chạy thì chép checkout sang thư mục tạm rồi đặt tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease; phép đo `kiem_sub` trên hai máy Windows; khoá máy; các số đo tại máy khác. Trọn bộ A3 trên bản thử đang chạy, chưa có kết quả.

Làm theo thứ tự:
1. `git diff --no-index ops/specs/wp2054-r1.md ops/specs/wp2054-r2.md`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F3, F4 đủ mọi biểu hiện, bằng chứng tự đo (F1, F2 nêu còn đóng).
2. F3: mục *Theo dõi sau land* còn đường nào cho kết quả đạt mà pha đột biến không chạy đủ không; có va với M8, `kiem-dong-wp` hay A5 không.
3. F4: còn câu nào cho phép phiên điều phối ghi thay executor không; phép thử quyền có đo được và nằm trong khuôn router không; bàn giao bundle có khớp PROTOCOL §6 không.
4. Chạy `t146`, `t98b` và 12 đột biến trên bản thử. Phần không đổi đã rà ở lượt 1 và 2; chỉ nêu thêm P2 trở lên khi có bằng chứng mới.
5. Kèm bảng lớp, xuất `verdict_lop.v1` (packet_id wp2054, loai dac_ta, luot 3) ra thư mục tạm và ghi đường dẫn, rồi kết luận.

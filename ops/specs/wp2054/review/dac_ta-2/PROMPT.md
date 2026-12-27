Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 2 (revision 1): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: 678d9684bcd5bfe83aa389a1a50fae322797cb78. Đặc tả: `ops/specs/wp2054-r1.md` (Issue #2054), revision 1, SHA-256 39df9eebd9b23c61b6bf01050a90bf17ffae7ac041ebc9569b0f116802bcbf86. Mã nền ở cùng checkout (master `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`).
Lượt 1: `da92745d0d8154ccdb931c8bd54f1af06182669c`, verdict ở `ops/specs/wp2054/review/dac_ta-1/stdout.log`: F1, F2, F3 đều P2.
Bản thử mới để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu54/ops/ci_duong_nhanh_test.py`. Muốn chạy thì chép checkout sang thư mục tạm rồi đặt tệp ấy vào.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease; phép đo `kiem_sub` trên hai máy Windows lúc 13:27Z; khoá máy; các số đo tại máy khác.
Chủ kho vừa dặn thêm: đọc kỹ launcher để biết cách gọi agy và lấy credentials, dùng agy qua subscription. Mục *Cách chạy executor* được viết lại theo lời ấy.

Làm theo thứ tự:
1. `git diff da92745d 678d9684 -- ops/specs/wp2054-r1.md`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F1, F2, F3 đủ mọi biểu hiện, bằng chứng tự đo; chạy lại cả năm phản chứng của F2 trên bản thử mới, và 12 đột biến.
2. Phần mới *Cách chạy executor*: đối chiếu từng câu với `.claude/dev/launcher.py` (`_kiem_lenh_agy_run`), `.claude/dev/agy_route.py` (`_kiem_doi_so_exec`, `dung_env`, `kiem_sub`) và `docs/GOI_AGENT_DA_NEN.md`: khuôn lệnh có qua được cả hai bộ kiểm đối số không, tên trường `run.json` có đúng không, khai lease có qua `ops/lease_publish.py` không.
3. Bản vá có sinh lỗi mới không: phép tính chi phí treo, ngưỡng 45 giây, ba thời điểm của A5 so với ADR-0060 M5, M6, M8, các con số.
4. Phần không đổi đã rà ở lượt 1; chỉ nêu thêm P2 trở lên khi có bằng chứng mới. Kèm bảng lớp, xuất `verdict_lop.v1` (packet_id wp2054, loai dac_ta, luot 2) ra thư mục tạm và ghi đường dẫn, rồi kết luận.

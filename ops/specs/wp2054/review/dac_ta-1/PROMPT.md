Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ, VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 1 (revision 1): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: da92745d0d8154ccdb931c8bd54f1af06182669c. Đặc tả: `ops/specs/wp2054-r1.md` (Issue #2054), revision 1, SHA-256 0b5d31aad21a139bc5c0656f205a32dc074b741e4f9f265420c603d62543a451. Mã nền ở cùng checkout (master `cc8e7827c958a4e3ab8d06010f4fad39caaca9ff`).
Bản thử để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu54/ops/ci_duong_nhanh_test.py`. Muốn chạy thì chép checkout sang thư mục tạm rồi đặt tệp ấy vào.
Log thô của các job `gate-ops` nêu trong đặc tả: `/tmp/claude-0/s/152083527211/scratchpad/ci54/<job>.log`; số đo tại máy khi ghim hai lõi: `/tmp/claude-0/s/152083527211/scratchpad/ci54/do_tai_may.txt`.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease lúc 13:22Z; `agy models` trên hai máy Windows; các số đo tại máy khác.

Làm theo thứ tự:
1. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: ghi "lượt đầu, không có".
2. Nguyên nhân: đọc `chay_con`, `THOI_HAN_CA`, `t56`, `DAU_DO`; kiểm wp1535 (`f53acdf`) đúng là thứ thêm `DO7`; đo lại các con số trong bảng từ log thô.
3. Hạn: suy luận 1,6 < k < 2,0 có đứng vững không, 125 giây mỗi cảnh có hợp lý không, chi phí khi ca treo thật có tính đúng không. Tìm đường nào khác còn áp hạn cũ cho `t56`, kể cả nền khác Linux.
4. Nghiệm thu: A1 có đủ răng không; chạy trên bản thử `t146`, `t56c`, `t56d` và bảy đột biến; thử thêm đột biến bạn nghĩ ra mà A1 không bắt được. Số ca, số đột biến ở B và bản thử, kích thước. A3, A4 có làm được không.
5. Phân công executor `google_antigravity` và khối `yaml` có hợp luật repo không (ADR-0045, `ops/lease_publish.py`); Windows và `full_mutant_audit` theo M3, M9.
6. Con số, mốc giờ, OID nào sai thì báo hết trong lượt này. Kèm bảng lớp, xuất `verdict_lop.v1` (packet_id wp2054, loai dac_ta, luot 1) ra thư mục tạm và ghi đường dẫn, rồi kết luận.

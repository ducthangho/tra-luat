Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Chốt phân loại Windows theo đúng thứ tự của M3.
Đây là review ĐẶC TẢ (chưa có mã), lượt đặc tả 1: xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
Không sửa tệp trong checkout, không commit, không ghi GitHub, không gọi mạng. Được ghi thư mục tạm.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích bằng `--mot-ca` nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: 3fd03c1c5cda2f5bc8568f90d1e33ae0a2949983. Đặc tả: `ops/specs/wp2030-la-r1.md` (Issue #2030), revision 1. Mã nền ở cùng checkout.
Bản thử để đo lại, không phải ứng viên: `/tmp/claude-0/s/152083527211/scratchpad/banthu30/ops/` (hai tệp). Muốn chạy thì chép checkout sang thư mục tạm rồi đặt hai tệp ấy vào.
Đặc tả của packet trước: `git show af7937504b755cbc95130f5dec0bab5cc78725f5:ops/specs/wp2015-r3.md`; verdict của nó ở `ops/specs/wp2015/review/` cùng commit.
Dữ kiện ngoài kho do người soạn đo, bạn không gọi mạng nên ghi là dữ kiện được cấp: câu yêu cầu của chủ kho; phép quét người giữ lease lúc 07:43Z.

Làm theo thứ tự:
1. Dựng lại tệp từ các khối ở mục *Mã ghim* và so blob OID.
2. Đọc mã ghim cùng `os.walk`, `shutil.copytree` của thư viện chuẩn: có lỗi đọc nào ở phần lá vẫn mất hoặc đội tên không; có cây nào đang ĐỎ mà thành xanh, hay đang xanh mà thành ĐỎ oan không; phân biệt "đích treo" với lỗi khác có đúng trên Linux và Windows không.
3. A1, A2: ca và mười bảy đột biến trong bản thử có đúng như đặc tả khai không, có đột biến nào chết sai lý do không; thử vài đột biến của riêng bạn trên bản sao tạm.
4. A3 đến A5, phạm vi, việc giữ #2030 mở, E4/E5, dòng khai trần, các con số ở *Kích thước*.
5. Bảng lớp, rồi kết luận.

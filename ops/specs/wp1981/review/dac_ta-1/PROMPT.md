Bạn là reviewer độc lập, phiên mới, CHỈ ĐỌC. Trả lời bằng tiếng Việt.
Áp ADR-0060 và ADR-0068 của repo này. Chỉ đọc, trên đúng SHA được giao. Mỗi finding một class_slug ổn định;
quét cả lớp trước khi báo; luôn kèm bảng lớp. Từ lượt hai, xếp từng finding lượt trước vào CHƯA VÁ, VÁ HỜ,
VÁ SINH LỖI MỚI hay ĐÃ VÁ THẬT, kèm bằng chứng tự đo. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.
Đây là review ĐẶC TẢ (chưa có mã): xét đặc tả có đủ, đúng, nhất quán, đo được và làm được trong write set không.
P2 trở lên phải là thứ khiến executor làm sai, nghiệm thu xanh giả/đỏ giả, vi phạm luật repo, hoặc lời khai sai; góp ý hành văn là P3.
Mỗi finding: id, mức, class_slug, đường dẫn:dòng, bằng chứng tự đo (lệnh + kết quả), cách sửa đề nghị.
KHÔNG tự soạn dữ liệu phá hay mã khai thác: hướng thử mới thì mô tả bằng lời. Không sửa tệp, không commit, không ghi GitHub, không gọi mạng.
Không chạy bộ test đầy đủ (quá lâu); chạy từng ca nhắm đích nếu cần. Xong trong khoảng 15 phút.
Dòng không rỗng CUỐI CÙNG của stdout phải đúng một trong hai: `KET_LUAN: approve` hoặc `KET_LUAN: changes_requested`.

## Việc
SHA: cdcf6463a07645720789f555cb085798ffbd4afa. Đặc tả: `ops/specs/wp1981-r1.md` (Issue #1981), revision 1, lượt review đặc tả 1.
Packet kế nhiệm của wp1961 theo ADR-0069 Q3, thu hẹp còn đúng việc chống quên. Ba verdict của wp1961 để đối chiếu lớp kế thừa: `/tmp/claude-0/s/589887527048/scratchpad/rvw/truoc-1961-1.md` đến `truoc-1961-3.md`. Bản cũ: `git show d71c14ebcc41240cee4b2cfd203aa3983202d45a:ops/specs/wp1961-r2.md`.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử đủ chức năng (không phải ứng viên, chỉ để kiểm đặc tả làm được và con số đúng): `/tmp/claude-0/s/589887527048/scratchpad/tac/thu3/`.
Chạy bộ ca của nó: `cd /tmp/claude-0/s/589887527048/scratchpad/tac/thu3 && GIT_CONFIG_GLOBAL=/dev/null python3 -B .githooks/pre_push_test.py` (khoảng 10 giây, mong `14/14 dat`).

Làm theo thứ tự:
1. Tám lớp kế thừa ở mục `hinh_dang_ke_thua`: với từng lớp, thiết kế mới có thật sự bỏ hay đóng nó như bảng nói không, kèm bằng chứng tự đo.
2. Mục tiêu, *Giới hạn* và *Ngoài phạm vi*: lời khai nào còn rộng hơn cơ chế. Thu hẹp có nêu rõ ca lọt là cách đóng lớp hợp lệ; hãy xét nó có trung thực và đủ không.
3. A1 đến A6 và bảng D0 đến D8: mỗi vế âm có đổi đúng một giá trị và đòi đúng lý do không; phép đo nào ở A6 không chạy được hay cho xanh giả.
4. Luồng đẩy hợp lệ nào bị chặn mà không có đường ra. Finding mới chỉ ở mức P2 trở lên khi có hậu quả cụ thể và bằng chứng đo; còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ phải dùng đúng `class_slug` cũ.

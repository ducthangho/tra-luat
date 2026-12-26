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
SHA: d85a137a34381246035c71ac3827f7dae7b04daf. Đặc tả: `ops/specs/wp1981-r2.md` (Issue #1981), revision 2, lượt review đặc tả 4 của packet, lượt 2 của revision 2.
Lượt 3: `92c7b4ded3afaa7bca1b7c0ef3b5aab5432dc9a9`, verdict ở `/tmp/claude-0/s/589887527048/scratchpad/rvw/truoc-1981-3.md`; lượt 1, 2 ở `truoc-1981-1.md`, `truoc-1981-2.md` cùng thư mục.
Mục sổ `xet_lai_cach_lam` neo lượt 3 cho hai lớp: https://github.com/ducthangho/tra-luat/issues/1981#issuecomment-8100685810 (không cần mở mạng). Cách làm mới: đặc tả chỉ khai điều mã bảo đảm; bỏ lệnh khôi phục và mọi khẳng định về worktree khác.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử đủ chức năng (không phải ứng viên): `/tmp/claude-0/s/589887527048/scratchpad/tac/thu3/`. Chạy bộ ca: `cd /tmp/claude-0/s/589887527048/scratchpad/tac/thu3 && GIT_CONFIG_GLOBAL=/dev/null python3 -B .githooks/pre_push_test.py` (khoảng 10 giây, mong `14/14 dat`).

Làm theo thứ tự:
1. `git diff 92c7b4ded3afaa7bca1b7c0ef3b5aab5432dc9a9 d85a137a34381246035c71ac3827f7dae7b04daf -- ops/specs/`. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC` cho F-13, F-14, từng biểu hiện, bằng chứng tự đo. Xoá lời khai sai là cách đóng hợp lệ khi phần còn lại đúng và không giấu một giới hạn quan trọng.
2. Từng câu ở mục *Giới hạn* và ba nhánh của `bat`: có câu nào còn khẳng định rộng hơn điều mã bảo đảm không.
3. Rà nhanh phần còn lại, chỉ nêu P2 trở lên khi có hậu quả cụ thể và bằng chứng đo; còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ.

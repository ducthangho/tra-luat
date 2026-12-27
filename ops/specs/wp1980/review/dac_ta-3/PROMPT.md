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
SHA: 1ccbd68102d6b315607380352f019f20ceaa0575. Đặc tả: `ops/specs/wp1980-r2.md` (Issue #1980), revision 2, lượt review đặc tả 3 của packet, lượt 1 của revision này.
Lượt 2 (approve r1, SHA-256 `39018b19922c793e8aec412a5f3cbcebe56233c36e5ff151c8b9e601108d887b`): `ops/specs/wp1980/review/dac_ta-2/stdout.log` và `ops/specs/wp1980/review/verdict_lop/dac_ta-2.json` trong checkout.
Checkout này chứa sẵn `master` tại `5ffa0ac99a422550e68fe8f741a25913b918bb5d`, nên `ops/` và `.claude/dev/` là mã nền thật.
Sandbox cho ghi thư mục tạm. KHÔNG được sửa, thêm hay xoá tệp nào trong checkout, không commit.
Bản thử để tham khảo (không phải ứng viên), ghép trên nền ấy: `/tmp/claude-0/s/589887527048/scratchpad/tac/thu4/ops/`. Chạy một ca: `cd /tmp/claude-0/s/589887527048/scratchpad/tac/thu4 && python3 -B ops/ci_duong_nhanh_test.py --mot-ca <tên ca>`.
Script đo của người soạn cho đoạn K2b: `/tmp/claude-0/s/589887527048/scratchpad/land/k2b.py` (548 cặp) và `k2b_that.py` (gọi `_b4_tinh_lai`). Đừng chạy trọn hai bộ test: đã chạy, log ở `/tmp/claude-0/s/589887527048/scratchpad/g81/r2B-cdn.log`, `r2T-cdn.log`, `r2B-lease.log`, `r2T-lease.log`.

Làm theo thứ tự:
1. `git diff --no-index ops/specs/wp1980-r1.md ops/specs/wp1980-r2.md`: mọi chỗ đổi có đúng như r2 tự khai không, có chỗ nào đổi thiết kế, write set, tiêu chí hay đột biến mà không khai không. Mục `ĐỐI CHIẾU LƯỢT TRƯỚC`: lượt 2 không có finding, ghi rõ; F01 của lượt 1 còn đóng trên nền mới không.
2. Điều kiện mốc mới và `ops/specs/wp1980/do/moc_ham.py`: chạy lại ba kết quả r2 khai; danh sách 13 hàm có đủ mọi ca và đồ giả ở bảng A7 không (so với diff của bản thử); có đầu vào nào làm nó ra rc 0 sai không (mô tả bằng lời là đủ); nới phần còn lại của tệp test có mở lỗ nào không.
3. PR #1987 (`git diff 04fd3eeffdd54a2f2ae3b509c7d669e0771c94d0 5ffa0ac99a422550e68fe8f741a25913b918bb5d -- ops/ci_duong_nhanh_test.py .github/workflows/ci.yml`) và #1993 có làm sai câu nào còn giữ từ r1 không.
4. Đoạn K2b: lý do và số đo có đúng không; còn bên nào khác dùng `chuan_hoa_cap`, `phan_loai`, `doc_diff` hay output của `ops/ci_duong_nhanh.py` mà đặc tả chưa xét không.
5. Rà nhanh phần còn lại; chỉ nêu P2 trở lên khi có hậu quả cụ thể và bằng chứng đo, còn lại ghi P3. Kèm bảng lớp; finding thuộc lớp cũ dùng đúng `class_slug` cũ (danh sách ở mục hinh_dang_ke_thua).

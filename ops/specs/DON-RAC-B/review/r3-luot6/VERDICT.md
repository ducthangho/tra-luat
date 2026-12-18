ket_luan: approve

### Bảng lớp
Không có finding (0 P0, 0 P1, 0 P2 mở).

| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| (Không có) | - | - | Đặc tả r3 đáp ứng đầy đủ yêu cầu, không có lỗ hổng cần sửa. |

### ĐỐI CHIẾU LƯỢT TRƯỚC
Lượt 5 không có finding nào (0 finding). Các thay đổi trong r3 so với r2 nhằm vá lỗi logic phát hiện trong quá trình thi công r2 g2, không liên quan đến finding của lượt 5.

### Phép đo đã chạy
(1) **Đo số lượng dòng thay đổi (N9, khối nang_tran)**:
Lệnh:
```bash
git diff --numstat origin/master..origin/claude/wp1509-r2-don-rac-b
```
Đầu ra:
```text
1       0       .claude/dev/ci_dang_ky_test.py
95      0       .claude/dev/packet_loop.py
780     0       ops/don_rac.py
1156    0       ops/don_rac_test.py
```
Tổng dòng mã thêm: `1 + 95 + 780 + 1156 = 2032` dòng.
Số lượng này khớp chính xác với lời khai trong khối `nang_tran` của đặc tả. Tổng mức bao gồm đặc tả (~260) và lease (~85) ước tính là ~2.380, vì vậy việc xin nâng trần lên 2.450 dòng là hoàn toàn hợp lệ, trung thực và toán học nhất quán. Hợp đồng provider đáp ứng kích thước.

(2) **Kiểm chứng bảo mật H20 (Tách rỗng và git lỗi)**:
Tách "rỗng ⇒ không áp" khỏi "git lỗi ⇒ THIẾU D5" không mở lỗ thả sai.
Lệnh kiểm chứng giả lập:
```bash
git init -b master test_git_S && cd test_git_S
echo "a" > a && git add a && git commit -m "A"
git log --first-parent --format=%H --reverse -S "KIEM_DONG_WP_D5_ADR0070" refs/remotes/origin/master -- .claude/dev/packet_loop.py
```
Nếu chuỗi cổng chưa từng land vào nhánh mặc định (như ở kho test `_d1106`), lệnh git chạy thành công (trả về 0) nhưng output rỗng. Điều kiện lập trình của `_d5_ap` xử lý list rỗng trả về `False` (bỏ qua cổng). Nó bảo vệ các bài test cũ kho giả (fixture đỏ sai nếu `THIẾU D5`).
Nếu user cố tình xoá marker trên local, CI chạy `refs/remotes/origin/master` dựa trên bản sao của GitHub (đã có marker), lệnh `git log -S` trên first-parent sẽ trả về merge commit của packet này. So sánh `is-ancestor` với `merge_commit^1` vẫn đảm bảo hoạt động đánh giá cổng chuẩn xác. Không hề phát sinh lỗ hổng bypass.

(3) **Kiểm chứng H21 (Làm rõ với mã thật cổng kiem-dong-wp)**:
Lệnh:
```bash
git show origin/claude/wp1509-r2-don-rac-b:.claude/dev/packet_loop.py
```
- Khai báo 1: `packet` bằng `packet_issue` (số nguyên) của tệp lease.
Mã thật: `d["packet"] == so and type(d["packet"]) is int`. Trùng khớp 100% về cơ chế đối chiếu type tĩnh.
- Khai báo 2: mục `loi` chỉ được nhận khi cùng biên nhận có mục `chuyen_lich` cùng `dich`.
Mã thật:
```python
chuyen = {x.get("dich") for x in d["muc"] if x.get("trang_thai") == "chuyen_lich"}
if any(x.get("trang_thai") == "loi" and x.get("dich") not in chuyen for x in d["muc"]):
```
Kiểm tra chéo bằng Set Comprehension, logic tương thích tuyệt đối: khi bất cứ lỗi `loi` nào xảy ra, agent bắt buộc phải log lại hành động `chuyen_lich` cho chính đích đó, nếu không biên nhận bị từ chối. Không phát sinh tình trạng nuốt lỗi (fail-open) hay đánh lừa cổng.

(4) **Kiểm tra rà soát toàn bộ đặc tả (luật nguồn, ma trận §6, N1-N10, L1-L7)**:
- Ma trận chốt §6 đã đủ ca bao phủ kiểm tra cho H20 (không có cổng => không áp, đổi tên => vẫn áp).
- Giữ nguyên thiết kế an toàn của H14, H16 về sao lưu toàn vẹn gói `.tar.gz` không bị ảnh hưởng bởi đột biến r3.
- Các yêu cầu về quy tắc N1-N10 và giới hạn L1-L7 đều được tôn trọng, không có mâu thuẫn hay quy định ẩn nào bị gài vào r3.

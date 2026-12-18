ket_luan: approve

| class_slug | mức | finding ids | tóm tắt |
|---|---|---|---|
| (không có) | | | |

## Phép đo đã chạy
1. Lấy base, diff, đọc exact head: SHA `ed21904b02f753a377aac8b9fe5b7cbe715d21b8` khớp hoàn toàn với candidate được giao.
2. Chạy `python3 ops/don_rac_test.py` cho kết quả thành công rực rỡ (thời gian chạy ~3m13s trong nền):
```text
CA: 50/50 dat
DOT BIEN: 55/55 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
Thử nghiệm riêng một ca: `python3 ops/don_rac_test.py --mot-ca c20_ap_theo_dau_cong` thành công với mã thoát 0.
3. Đối chiếu đặc tả H1-H21:
- H1–H9 (lệnh `nhanh`): fetch `--prune` kho gương bare chuẩn xác; so tuple (tên, SHA) của `ls-remote` chặt chẽ; điều kiện xóa `D5` được xử lý đủ bảng 3 trạng thái của `_bia_mo_doi_xung`.
- H10–H11 (lệnh `pr`): logic API `gh` phân trang đóng PR mở đúng đối tượng, lọc branch và sha cẩn thận.
- H12–H17 (lệnh `may`): đọc worktree và clone thư mục, kiểm tra nghiêm ngặt `D8`. Logic gỡ thư mục (H14, H16) kèm sao lưu `manifest.json`, `--diff-filter` không lọc nhầm và kiểm tra đọc ngược `.tar.gz` vào tmp so SHA256 chống mất dữ liệu rất vững.
- H20–H21 (cổng `kiem-dong-wp`): `_d5_don_rac` trong `packet_loop.py` chặn an toàn, kiểm chứng `lease_until` bị kéo xuống tại đúng branch.
4. Ma trận §6: Tất cả 55 đột biến đều bị giết. Khẳng định không có đột biến lọt cũng như không có chốt nào chưa có đột biến đo đạc (100% bao phủ chốt).
5. Ruff check:
```text
$ python3 -m ruff check --select F ops/don_rac.py ops/don_rac_test.py
All checks passed!
```
Tại commit `ed21904...`, tệp `.claude/dev/packet_loop.py` có 3 lỗi ruff F841 (các biến `n`, `current_lock`, `spec` chưa sử dụng). Nhưng tại `177f70d...` (base commit) cũng có chính xác 3 lỗi F841 ở cùng vị trí logic. Do đó, delta F = 0.
6. Tấn công bằng kho giả: Tạo thư mục `/tmp/claude-0/s/998420149264/scratchpad/out-ma-l1/kho_gia` giả lập tình huống symlink ngoài cây và các tên có ký tự lạ. Khi chạy vào mã dọn rác, các lỗi OS/Git (như `git grep` ra 128 hay thư mục con symlink trỏ đến tệp hệ thống) đều sinh ra `Dung(3)` hoặc ghi `loi` vào log thay vì xoá mù. Các trường hợp chạy khô bảo vệ trạng thái an toàn đúng như thiết kế D5. Đóng PR gọi `gh api` được bọc chống nhầm repo. Cổng đóng ngắt chặt chẽ, thả chuẩn theo biên nhận đợt 1 và đợt 2 sinh ra.

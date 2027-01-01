# Gói D phần 2 (#2244): việc đã chốt phạm vi, chưa có đặc tả

Ngày 01-01-2027 (giờ Việt Nam) chủ kho chốt trong phiên: "Đồng ý sửa lỗi `.dang-xoa-` trong phần 2".

1. **Phần sót `.dang-xoa-`.** Hiện script bọc gỡ mọi thư mục trong gốc clone có tên bắt đầu bằng `.dang-xoa-`, không kiểm nó đã qua sao lưu chưa. Phải sửa trước phần 3: chỉ gỡ khi có bằng chứng chính công cụ đã sao lưu và đổi tên nó; thiếu bằng chứng thì giữ và ghi vào biên nhận.
2. `chay-may.ps1` vào kho: gọi script bọc từ bản công cụ tải về, thử lại khi fetch hỏng, báo khi bản trên máy khác bản trong kho.
3. Đăng ký `ops/don_rac_may_boc.py` vào bảng phụ thuộc ở `.claude/dev/ci_dang_ky_test.py` (chuyển từ G3 của r3).

Tệp này không phải đặc tả và không cấp quyền thi công.

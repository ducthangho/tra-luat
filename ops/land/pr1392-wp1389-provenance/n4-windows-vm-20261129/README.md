# N4 Windows native — phép đo bổ sung trên tra-luat-win

Phiên `tl-pw-59f4922e5f0f` ngày 29-11-2026 trên VM thay thế.
Khối PowerShell và lockfile trích từ head đã merge
`2c1c611c8d0e9c5f8ae0fac9150a6787f73721fe`. Node 26.13.0 và npm
11.20.0 được cài riêng. URL đo là `https://example.com/`.

Setup, pin, capture, cleanup và gỡ chạy với mã thoát tổng 0.
Máy xác nhận thư mục daemon của phiên đã vắng sau gỡ. Hai snapshot
`before.json` và `after.json` trùng từng byte, với 13 tệp .err
đối chứng giữ nguyên loại, kích thước, SHA-256 và mtime.

13 tệp .err là fixture tạo riêng trong cache của lượt đo trên VM.
Điều kiện giữ nguyên 13 tệp lịch sử trên Desktop chưa được đo ở lượt
này. ZIP chứa 33 tệp log và snapshot, đã kiểm CRC và SHA-256 sau chuyển.
Ảnh, PDF và body đo vẫn lưu trong thư mục riêng của lượt chạy trên VM.

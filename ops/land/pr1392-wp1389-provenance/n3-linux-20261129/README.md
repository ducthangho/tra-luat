# N3 Linux — đo bổ sung cho WP #1389

Đo mới ngày 29-11-2026 trên mã Playwright trích từ exact head đã merge
`2c1c611c8d0e9c5f8ae0fac9150a6787f73721fe`. Phiên `tl-pw-2ddb76777d78`
chạy trong cache và bản cài riêng trên Codex Cloud Linux, truy cập trang
kiểm thử công khai `https://example.com/`. Đây là phép đo bổ sung,
tách biệt với lượt gốc `tl-pw-f0be0486b58f` tại `511cf5f`.

- Setup và kiểm pin đạt. Xem `setup-clean.log` và `raw/00-pins.log`.
- Capture thu phản hồi HTTP 200, nội dung, PNG và PDF. Xem `raw/commands.tsv`.
- Close và delete-data trả rc 0. Verify trả rc 1 với thông báo phiên đã
  đóng, đúng theo đặc tả. `raw/11-daemon.err` là bản sao 0 byte.
- Cleanup và Gỡ đạt. Thư mục daemon của lượt đo đã vắng. Snapshot tệp
  cache cô lập trước và sau trùng nhau, gồm tệp đối chứng ngoài phiên.
- Gói nén lưu nguyên byte các tệp. 31 tệp trong `raw/` khớp manifest gốc
  khi đối chiếu từng tên tệp. `raw/SHA256SUMS` giữ đường dẫn của runtime.

Gói gốc `wp1389-n3-linux-evidence.tar.gz` có SHA-256
`ba1b99485a830d3375403c77309da2a96f3b612b6b85643330ca43d99fa635e8`.
Hồ sơ này bổ sung N3. D2 còn phụ thuộc chứng cứ N2/N4 và biên bản đóng WP.

## Đối chiếu metadata sau lượt đo

`cache-stat-readback.txt` ghi phép đọc lại trên cùng runtime. Tệp đối
chứng giữ mtime và ctime bằng giờ tạo, trước khi Setup bắt đầu. Cache
chỉ còn tệp đối chứng và hai thư mục `b`, `daemon`. Đây là bằng chứng
bổ sung sau lượt đo. Snapshot gốc ghi tên tệp và SHA-256, thiếu trường
mtime ở cả hai thời điểm theo §5 N3.

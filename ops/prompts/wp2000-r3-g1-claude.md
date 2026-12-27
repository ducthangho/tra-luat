# Prompt thi công · wp1685-y2b r3 · generation 1 (#2000)

Vai: executor Claude, trên clone cách ly. Đặc tả: `ops/specs/wp1685-y2b-r3.md`, SHA-256 `364b5486463edebb9a262aa714018c3f91392bfeb4e39a85a5d296981968b2ac`. Kiểm băm, revision và lease còn hạn trước khi viết; lệch thì dừng.

1. Dựng ứng viên T: đúng một commit, cha là `9729a96761b22a37d2924297e14e37188d3b82ca`, chỉ bốn tệp của write_set. Bản thử `78556d26f8e17531404fafb6dacb533b017c03ba` được dùng làm nguồn chép.
2. Làm xong hai việc bắt buộc trước khi xin review mã, theo quyết định của chủ kho trên #2000:
   - `Y2BDT3-01`: điều kiện thứ 32, W quét đủ mọi dòng stdout. Ca cho dòng thừa đứng trước dòng admission, giữa các dòng và sau dòng settling, cho cả hai từ khóa, với `published`, `recovered` và `idle`; mutant bỏ dòng đầu và mutant bỏ dòng cuối chết đúng chỗ.
   - `Y2BDT3-02`: script đột biến chỉ tính một đối chứng âm khi ca đã tới điểm đo và đỏ bằng đúng dòng khai của đối chứng ấy; lỗi nạp hay lỗi dựng là chưa đo.
3. Danh sách phải có ca chốt ở 31 điều kiện của r3 cộng điều kiện 32. Không thêm điều kiện nào khác.
4. Nghiệm thu A1 tới A5 trên T, ở Linux và DESKTOP-T9R33P2 (B rồi T, cùng một lệnh). Ghi thật mọi kết quả đỏ.
5. Không push ứng viên, không mở PR, không merge, không land.

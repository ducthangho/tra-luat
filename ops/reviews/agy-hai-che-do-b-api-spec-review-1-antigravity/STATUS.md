# #1808 · Đặc tả R1, lượt 1 · BLOCKED

Điều phối ghi nhận gián đoạn trên ASUS. Đây là biên nhận hạ tầng. Không có phán quyết nội dung.

- Antigravity CLI 1.6.1, họ Gemini theo cấu hình, model yêu cầu gemini-4-neon-high, chế độ plan, đường thực chạy sub. Không gọi dự phòng API. Model phục vụ không đo độc lập.
- Phiên 68dbe99d-ba2c-45e7-8667-e527e10c4c45. SHA và tree đầu/cuối trùng nhau. Đặc tả có SHA-256 3abe81a2b816446a3b4742b3fd6390043a90b12ddd0277bcb66dc544eea64071.
- Lệnh thực tế dùng --thu-tu sub. Trường order_requested trong biên nhận mô tả thứ tự ưu tiên, không phải argv. Đầu ra 3952 byte khớp SHA-256 trong receipt.json. CLI báo ERROR do timeout, wrapper trả 4, không có dòng verdict. Không coi đầu ra dở dang là bảng lớp hay kết luận.
- Kênh điều khiển gián đoạn. Mốc kết thúc phía wrapper 04:02:36Z ngày 21-12-2026. Nhật ký ngoài không ghi được rc nhưng đã ghi RELEASED lúc 04:26:38Z. Mã thoát lấy từ receipt.json và check.out. Không dùng thời lượng lượt này để đo hiệu năng.

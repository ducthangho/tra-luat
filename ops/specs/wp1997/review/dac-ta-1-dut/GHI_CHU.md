# Lời gọi Codex thứ nhất: đứt giữa chừng, không có verdict

- Đối tượng: `wp1997-r1.md` sha256 `b7d0678d277b5bedb838bf9c935d764b2f2a962eb4b862fe6ef20c73e29c2efe`, commit `493d9ed32d22a128dfde99b06dc2994314e2d72c` (bản nháp, chưa đóng băng). Chạy 31-12-2026 09:59Z tới 10:05Z, mã thoát 1; dịch vụ dừng lượt vì bộ lọc nội dung (`cyber_policy`), trong lúc reviewer đang tự dựng các bố trí thử. Không tính là lượt có verdict; vẫn tính một lời gọi.
- Hai kết quả reviewer đã đo được trước khi đứt (script `../../do-bo-tri.py`, do reviewer viết), điều phối nhận cả hai và sửa trong bản r1 hiện tại:
  1. Bản nháp đổi tên trước, xoá sau. Một mục chờ xoá đang mượn đối tượng của clone đứng sau: ở B lượt dừng vì mục ấy; ở bản nháp clone cho mượn bị đổi tên trước, mục ấy thành `D8.neo`, lượt đi tiếp và xoá một mục đủ hạn khác mà B giữ lại.
  2. stderr không ghi được thì mất biên nhận dù tệp biên nhận vẫn ghi được.

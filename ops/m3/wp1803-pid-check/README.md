# wp1803 · Kiểm tra PID sau khi không lấy được danh tính

Chẩn đoán độc lập của Dispatcher ngày 20-12-2026 trên DESKTOP-T9R33P2, khóa 15:29:04–15:30:02 UTC, đã nhả và đọc lại 0 byte. Hai PID Python có sẵn 7596 và 7664. Cùng B deda408bd3a2056063ca2eacb62d7a9d11852971 và T b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32, tree fc2fd3bab0de79119fa42ccff9d7810acb9b552d, checkout sạch trước/sau. [Đối chứng trước](../wp1803-t62-timing/README.md). [Quyền cấp g4 khi đủ điều kiện](https://github.com/ducthangho/tra-luat/issues/1803#issuecomment-7887235190). Chưa cấp lease g4, chưa sửa ứng viên.

Chạy python -B -u timing.py ngoài checkout với Python hệ thống, dùng lenh_run của T và cây mẹ → giữa → cháu thật. Đặt mốc đồng bộ để điều khiển thời điểm thoát của tiến trình giữa. Sau khi đọc khóa của PID giữa, ghi thêm kết quả liệt kê Toolhelp và thăm dò _song_windows. Cả hai phép dò bổ sung chỉ ghi lại kết quả. Riêng nhóm masked chủ động chuyển khóa đọc được thành None trong bộ nhớ để mô phỏng việc không đọc được danh tính. Không thay quyền hệ điều hành. Không gọi AI trong lúc đo.

| Tình huống | PID trong lần liệt kê thứ hai | _song_windows | Kết quả T |
|---|---|---|---|
| between · tiến trình giữa thoát sau khi chụp bảng PID, trước khi đọc khóa | vắng 3/3 | False 3/3 | 125 cả 3 |
| masked · tiến trình giữa sống, giả lập thiếu khóa | có 3/3 | True 3/3 | 125 cả 3 |
| held · tiến trình giữa sống, khóa thật | có 3/3 | True 3/3 | 124 cả 3 |

Hai nhóm đầu có cùng lý do `qua han: job rong, anh chup khong do duoc`. Tất cả 9 lượt đều có job_windows=true, log_bam_cay_da_chet=true, không thấy cháu còn sống sau 0,5 giây. [Dữ liệu](out/run.jsonl) gồm khóa gốc, khóa đưa vào phép kiểm, quan hệ PID, mã thoát và băm từng run.json.

Đề xuất khi đủ quyền sửa: nếu mất khóa, chỉ xem xét bỏ qua đúng PID đã có chứng cứ biến mất. Phải giữ các PID khác đã thu được, không suy từ tình trạng của mẹ ra con cháu. Còn PID, từ chối quyền, lỗi liệt kê hoặc không xác định thì giữ hành vi bảo thủ. Đối chiếu t81, r766, t62 và đột biến trên bản vá. Chưa xác minh hành vi sau vá. Thí nghiệm không chứng minh nguyên nhân lịch sử của hai lượt thiếu run.json, không thay 18/20 và không phải M3.

Kiểm 15 tệp Windows bằng sha256sum -c SHA256SUMS. README.md và .gitattributes được neo riêng bằng Git.

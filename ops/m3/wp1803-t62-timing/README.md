# wp1803 · Kiểm chứng thời điểm thoát của tiến trình trung gian

Phép chẩn đoán của Dispatcher trên DESKTOP-T9R33P2 ngày 20-12-2026, 13:34:07–13:35:02 UTC. [Quyết định tiếp tục](https://github.com/ducthangho/tra-luat/issues/1803#issuecomment-7887235190). Chưa cấp lease g4. Không thay đổi mã ứng viên, không thay kết quả nghiệm thu F 18/20, không dùng ma/5. Hai tệp nguồn và Git HEAD được kiểm trước/sau. Máy giữ khóa trong lượt, nhả 0 byte. Python hệ thống 3.12, PATH đầy đủ, PID Python có trước 7596, 7664, 23304. Không gọi AI trong phép đo.

- B deda408bd3a2056063ca2eacb62d7a9d11852971
- T b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32, tree fc2fd3bab0de79119fa42ccff9d7810acb9b552d
- Lệnh ngoài checkout là python -B -u timing.py. Mã thoát từng lượt lấy từ lenh_run và run.json. [Nhật ký](out/run.jsonl) và [sổ đo](out/measure.csv).

## Phép thử

Dùng cây tiến trình thật mẹ → giữa → cháu, cùng hạn 3 giây. Bộ điều phối gọi lenh_run trong tiến trình riêng và bọc hàm đọc bảng PID để đặt điểm đồng bộ, ghi lại khóa định danh. Không giả kết quả API Windows. Thí nghiệm chủ động điều khiển thứ tự, chờ các PID sẵn sàng, dùng chương trình con riêng. Không dùng làm 9 lượt t62 nghiệm thu. Ba vòng xoay thứ tự.

| Khi tiến trình giữa thoát | Kết quả | Bằng chứng |
|---|---|---|
| Trước khi liệt kê PID | 3/3 trả 124 | PID giữa vắng trong ảnh, job rỗng |
| Sau khi liệt kê, trước khi đọc khóa | 3/3 trả 125 | PID giữa có trong ảnh, đã được mẹ thu hồi, khóa null. Lý do `qua han: job rong, anh chup khong do duoc` |
| Còn sống khi chụp, bị dừng cùng job | 3/3 trả 124 | Khóa đọc được, job rỗng |

Cả 9 lần đều gán job, log_bam_cay_da_chet=true và phép dò riêng sau 0,5 giây thấy cháu đã chết. Ở nhánh giữa, launcher.py:730–734 bỏ cả ảnh vì một PID không có khóa. Dòng 1458–1459 trả ca_cay=False ngay cả khi job rỗng, dòng 3194 chọn 125. Kết quả xác nhận một cơ chế tái hiện được. Không hồi suy hai lỗi F-08, F-17 cũ vì chúng thiếu run.json. Không coi thiếu quyền đọc PID là bằng chứng đã thoát. Tiêu chí 20/20 giữ nguyên.

## Kiểm chứng và giới hạn

SHA256SUMS gồm 15 tệp từ Windows, kiểm bằng sha256sum -c SHA256SUMS. Hai tệp paths.py.txt và paths.jsonl là mô phỏng độc lập trên Linux trước lượt Windows, không thuộc manifest. Chúng cùng README và .gitattributes được neo bằng commit Git. Script gắn với môi trường thí nghiệm, không chạy từ cây niêm phong.

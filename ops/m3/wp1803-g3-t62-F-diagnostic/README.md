# wp1803 r3/g3 · Chẩn đoán t62 trên F ngày 20-12-2026

Đợt chẩn đoán của Dispatcher trên mã giữ nguyên, không thay kết quả [nghiệm thu 18/20](../wp1803-g3-b2578ef0/README.md). Chủ kho không miễn hai lượt đỏ. Không mở attempt thi công, không ghi chuyển trạng thái, không đổi bộ đếm, không gọi reviewer hay mô hình trong phép đo.

## Đính chính căn cứ dừng

[Biên bản dda2a21e](https://github.com/ducthangho/tra-luat/blob/dda2a21e70e8531871e5c57de5a5fb97d9a8c592/ops/handoff/wp1803-g3-stop-t62.yaml) đã dùng SHA-256 của một dòng thông báo làm bằng chứng chạm ngưỡng hai lỗi nội dung. Băm đó xác nhận thông báo trùng, chưa đủ để xác lập hai lần lặp của cùng lỗi nội dung. Nhiều nhánh trả 125 dẫn tới cùng dòng. Hồ sơ cũ vẫn được giữ. Chưa khẳng định có quyền mở attempt sửa tiếp.

Đối chiếu tại [master 119bb69](https://github.com/ducthangho/tra-luat/tree/119bb69bdd89f30ad730d882351a0cddcdccc3a4). Không suy quyền miễn từ việc cổng máy không đọc một điều kiện.

- PROTOCOL §12 và ADR-0017 giữ quy tắc dừng nếu cùng fingerprint nội dung hai lần. Không có quy tắc tại đó coi từng lần lặp của một ca là một attempt hoặc tự dùng băm một dòng log làm fingerprint nội dung. Phép đo này thu thêm bằng chứng để phân loại, không tiếp tục vòng vá.
- ADR-0043 tách attempt (tuyên bố DONE), vòng review và lời gọi. ADR-0048 thay trần vòng cũ, ADR-0069 Q1–Q4 áp tối đa 5 vòng mã cho đặc tả này. Có [4 biên nhận mã](../../specs/wp1803/review/verdict_lop/), 0 lời gọi Codex review ghi nhận. Hai lần gọi Antigravity không ra verdict không tăng số vòng. Không mặc định quyền dùng vòng 5.
- Trên đường state, packet_loop.py:1024–1078 tăng attempts_used khi begin-attempt hợp lệ. Lease ghi packet_attempt bằng 3. Không tìm thấy sổ begin_attempt/void_attempt được xác minh hay đủ tuyên bố DONE để suy số attempt thực tế. Không ghi 0 hoặc 3 vào state. Đo thêm trên SHA cũ không phải tuyên bố DONE.
- packet_loop.py:236–241, 1275–1280 và 3322–3339 dùng ID ổn định. ma/2 có F-01 đến F-05, ma/3 có F-06 và F-07, ma/1 và ma/4 không có finding. Không đếm dòng đối chiếu đã đóng như một finding mới. Các số trùng ở review đặc tả thuộc lớp khác. Không thấy ID mã nào lặp, hoặc lớp có ba lượt không approve. Kết luận này giới hạn ở các biên nhận đọc được.

## Điều kiện và bằng chứng

- Lease cce24938241e32a51de8ab10f0a68f2e3b114474, hết hạn 2026-12-21T08:40:59Z. Spec c1584f515235f6219fd2b5a1e032521ab6b320dc99a9ef10cc746594de60f399. B deda408bd3a2056063ca2eacb62d7a9d11852971. T b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32, tree fc2fd3bab0de79119fa42ccff9d7810acb9b552d. Checkout sạch trước và sau. Trường head trong từng run.json thuộc kho tạm của fixture. Xem [nhật ký điều phối](out/run.jsonl) để kiểm T.
- DESKTOP-T9R33P2, PATH đầy đủ và Python hệ thống 3.12.10. Có sẵn hai PID Python 7596 và 7664. Khóa 11:26:17–11:34:54 UTC, cách nhịp tối đa 50 giây. Đã xác minh 0 byte sau nhả. [Sổ đo](out/measure.csv).
- Chạy python -B -u trace.py bên ngoài checkout. Mỗi lượt mở tiến trình mới gọi launcher_test.main với --lap-ca t62_qua_han_ma_khong_giet_het_cay_phai_tra_125 --lan 1 --nhat-ky. Bọc San.__exit__ trong bộ nhớ để sao chép nguyên byte run.json sau khi ca kiểm tra xong, trước khi dọn. Khác lần nghiệm thu ở cách nạp test, thư mục phiên và thời điểm chạy. Không chỉnh launcher, hạn 3 giây, điều kiện hay nhánh trả mã.
- Nhóm 1 có 20 lượt không tái hiện 125, nên chạy thêm đúng 20 lượt như kế hoạch. Cả 40 ca rc=0, launcher trả 124, lý do `qua han: job: da tat ca cay`, job_windows, giet_tron_ven và log_bam_cay_da_chet đều true. Có 40 run_id khác nhau. Thời gian ca từ 10,896 đến 12,968 giây. Các tệp F-08 và F-17 ở đây là lượt mới.
- Với T, launcher.py:1446–1473, 1518–1523 và 3190 ghi lý do theo đường xử lý. Hai lượt đỏ cũ không có run.json để phân biệt thiếu job, lỗi dừng hoặc truy vấn job, job còn PID, thiếu ảnh chụp, hay PID ngoài job chưa xác nhận. Không hồi suy nguyên nhân và không kết luận M3.
- Kiểm 126 tệp của máy đo bằng `sha256sum -c SHA256SUMS` trong thư mục này. README.md và .gitattributes được thêm trên cloud. Không chạy lại trace.py trong thư mục niêm phong.

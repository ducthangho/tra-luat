# wp1803 r3/g2 · Đo Windows ngày 20-12-2026

Dispatcher Codex, lease `wp1803-r3-g2-codex` tại `4f4f0d79922f13f994657178ec796d216a5dc897`.
Đặc tả `5290725e0c5562279b964fd51e04b6ee0bf4ba6214e0d0411b9fefbaef2d69bf`.
Máy DESKTOP-T9R33P2, thư mục riêng `C:\tl-win\codex1803g2`. Hai PID Python có trước là 7596 và 7664. Không gọi mô hình trong phép đo.

| Mốc | Commit | Tree | Qua | Bỏ qua | Đỏ | rc |
|---|---|---|---:|---:|---:|---:|
| B | deda408bd3a2056063ca2eacb62d7a9d11852971 | b3a0343fb3f65fcf9459c148ef1145946faf55ae | 370 | 111 | 1 | 1 |
| T | ef610814824aa5e574755b7fe6b3eeb2964da6fb | ec6fe834761b77ad6e259bf6663e960fb7fc9fba | 367 | 111 | 6 | 1 |

## Phạm vi và cách đọc

- `prep.py` kiểm tra manifest r7e, nhập bundle T vào bản sao Windows và kiểm tra hai checkout. `python -B -u measure.py` chạy 120 lượt riêng, 6 lượt đột biến rồi toàn bộ launcher_test lần lượt trên B và T ở F trong cùng tiến trình điều phối 23196. Hai suite bắt đầu lúc 07:20:30 và 07:42:12 UTC. Dùng kết quả cặp này cho mục 4 Windows và trình M3 mục 5. Không áp ngoại lệ M3(a.1) của #1748, không quy đổi skip, không kết luận M3.
- H dùng runner.build_env của r7e với Python venv. F dùng Python hệ thống 3.12.10 và PATH đầy đủ. Mỗi môi trường có r1252 qua 20/20, t62 đỏ 20/20 (125 thay vì 124), r927 bỏ qua 20/20 đúng nguyên văn sau phần effort.
- Đổi xhigh thành low làm r927 đỏ đúng chữ ký ở H và F. Bỏ cfg làm r927 đỏ với spawn=DO ở H. Bỏ gán job cho t62 qua ở H và đỏ ở F cùng thông báo với bản gốc. Chưa chứng minh t62 phân biệt được đột biến.
- `snapshot-F` chỉ bỏ cập nhật trường, giá trị khởi tạo còn tồn tại và ca qua. Sau cặp B/T, `extra.py` lấy lại khóa riêng. Xóa hẳn trường trước lần ghi cuối làm r1252 đỏ đúng chữ ký. Hai lượt trace bổ sung đọc run.json của t62 trước khi fixture dọn. PID được báo ngoài job trùng PID con trực tiếp ở H và F. Đây là quan sát, chưa xác minh nguyên nhân.
- `summary.json` ghi số liệu chính. `ids.json` giữ từng ID và kết quả, gồm cả các ca dùng fixture chung. `out/run.jsonl`, `out/*.journal` và `out/*.log` giữ mốc, lệnh, rc và đầu ra. `out/measure.csv` gồm 131 dòng của phiên. Các log bổ sung có tên snapshot_final, trace-H và trace-F.
- `measure.err` ghi KeyboardInterrupt tại tiến trình cha chờ trong group(). Không xác nhận rc thành công của tiến trình cha. Bộ điều phối tách nhóm ghi done, hai nhật ký đều có dấu kết thúc, đủ 482 và 484 ID riêng biệt, hai checkout sạch khi kiểm lại. Khoảng cách nhịp tim tối đa 301 giây. Hai lần nhả khóa đều ghi 0 byte.
- Chạy `sha256sum -c SHA256SUMS` trong thư mục này để kiểm 274 tệp từ máy đo. README.md và .gitattributes được thêm khi đóng gói trên cloud, nằm ngoài manifest Windows. Không chạy lại bộ đo tại đây.

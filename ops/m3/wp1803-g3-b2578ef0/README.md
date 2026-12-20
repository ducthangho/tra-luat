# wp1803 r3/g3 · Biên bản Windows ngày 20-12-2026

Lease `wp1803-r3-g3-codex` ở cce24938241e32a51de8ab10f0a68f2e3b114474. Đặc tả r3/g3 tại 82f97ed94675a7509bae9dda763a859aff009000, SHA-256 c1584f515235f6219fd2b5a1e032521ab6b320dc99a9ef10cc746594de60f399. [Các lượt review](../../reviews/wp1803-r3-g3/README.md). T đã qua ma/4. Không có miễn trừ.

| Mốc | Commit | Tree |
|---|---|---|
| B | deda408bd3a2056063ca2eacb62d7a9d11852971 | b3a0343fb3f65fcf9459c148ef1145946faf55ae |
| T | b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32 | fc2fd3bab0de79119fa42ccff9d7810acb9b552d |

## Điều kiện đo

- DESKTOP-T9R33P2, thư mục riêng `C:\tl-win\codex1803g3`. Hai PID Python có trước là 7596 và 7664. Đã kiểm SHA, tree, tổ tiên, checkout sạch, manifest harness r7e, bundle T từ B. Bốn commit sau B lần lượt là ef610814, 6741589c, 99d94c30, b2578ef0.
- Trước khi vá, diag.py đo trực tiếp trên ef610814. Sau khi hai con thoát 0 và 259, WaitForSingleObject trả 0, khóa thời gian vẫn trùng, phép dò cũ vẫn báo sống. Xem đầu out/run.jsonl. Đây là chẩn đoán của ứng viên trước.
- Sau ma/4, một lệnh `python -B -u measure.py`, nhóm riêng PID 28176. Khóa 09:43:50–10:48:07 UTC, khoảng nhịp tim tối đa 301 giây. Đã đọc lại 0 byte sau khi nhả. Không gọi AI trong phép đo. Sổ [measure.csv](out/measure.csv) gồm cả các dòng chẩn đoán và review trước phép đo. Nhật ký [run.jsonl](out/run.jsonl) chứa lệnh, SHA, thời lượng, rc và băm kết quả.
- H dùng runner.build_env của r7e và Python venv. F dùng Python hệ thống 3.12.10 và PATH đầy đủ. Mỗi lượt ổn định gọi riêng một ca với `--lap-ca <ID> --lan 1`.

## Nghiệm thu

1. r1252 qua 20/20 ở H và 20/20 ở F. r927 bỏ qua đúng lý do 20/20 ở mỗi môi trường. t62 qua 20/20 ở H, 18/20 ở F. [F-08](out/F-t62-08.log) và [F-17](out/F-t62-17.log) cùng ghi `da giet het cay ma tra 125 (phai 124)`. Không đạt yêu cầu 20/20. Chưa xác định nhánh nội bộ gây hai lần trả 125. Không suy nguyên nhân từ log cũ.
2. Hai lần đổi xhigh thành low làm r927 đỏ ở chốt effort trên H và F.
3. Bỏ gán job làm t62 đỏ ở H và F với thông báo riêng `khong gan Job Object`. Bỏ cfg làm r927 đỏ spawn=DO ở H. Xóa hẳn trường snapshot trước khi ghi cuối làm r1252 đỏ. Bốn đột biến bổ sung ở F kiểm việc nhận nhầm 124, tín hiệu handle, lỗi job và tin taskkill. Tổng cộng 10 lượt đột biến có TinHieuChotCa đúng ca, xem [summary.json](summary.json).
4. Cặp đầy đủ bên dưới có cùng tập đỏ. Theo đối chiếu tĩnh tên hàm gọi trực tiếp hoặc gián tiếp _bin_python_gia trong launcher_test.py, B có 18 qua và 3 bỏ qua, T có 19 qua và 3 bỏ qua. Cách đếm không bao phủ lời gọi động. Linux tại chỗ ghi ở hồ sơ review, CI Ubuntu chưa chạy.
5. Cặp M3 để chủ kho xét. B rồi T trong cùng tiến trình điều phối, cùng launcher_test toàn bộ ở F. ID khớp danh sách @ca từng SHA. Không áp quy tắc đặc biệt của wp1748. Giữ nguyên mọi skip, không kết luận M3.

| Mốc | Bắt đầu UTC | Giây | Tổng | Qua | Bỏ qua | Đỏ | rc |
|---|---|---:|---:|---:|---:|---:|---:|
| B | 10:05:44 | 1259,23 | 482 | 370 | 111 | 1 | 1 |
| T | 10:26:45 | 1281,66 | 486 | 374 | 111 | 1 | 1 |

Ca đỏ chung là t53_doctor_bao_du_khi_du. T không thêm ID đỏ. Bốn ID mới đều qua. [Kết quả từng ID](ids.json), [nhật ký B](out/full-B.journal) và [nhật ký T](out/full-T.journal). Hai lượt đỏ t62 ở mục 1 vẫn được giữ riêng.

Trong thư mục này, chạy `sha256sum -c SHA256SUMS` để kiểm 282 tệp từ máy Windows. README.md và .gitattributes thêm trên cloud. Các script là bản ghi của phiên có đường dẫn phụ thuộc máy và bundle, không chạy trực tiếp trong cây kho.

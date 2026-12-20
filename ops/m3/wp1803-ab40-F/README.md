# wp1803 · Chẩn đoán 40 cặp t62 trên F · 20-12-2026

Phép đo riêng của Dispatcher theo yêu cầu chủ kho, giữ #1803 blocked. G3 đã bị rút hạn ở 71795eaa400a2f758cd0faed609b95d9f8a8df3d. Không ghi vào ứng viên, không chuyển state, không gọi AI trong phép đo, không mở attempt, không gọi ma/5. [Nghiệm thu 18/20](https://github.com/ducthangho/tra-luat/tree/7efe77e9b6ba8b607205491ac36863770ec94e99/ops/m3/wp1803-g3-b2578ef0) và [chẩn đoán trước 40/40](https://github.com/ducthangho/tra-luat/tree/4d75d679d6ef1cf38cf3b6f88626ebbafd17f2fa/ops/m3/wp1803-g3-t62-F-diagnostic) giữ riêng. Không kết luận M3.

## Đối tượng

DESKTOP-T9R33P2, Python hệ thống 3.12.10, PATH đầy đủ. Checkout riêng từ bản sao đã bảo toàn, HEAD b2578ef05c6da4f7fb99fac5b90a03e6e6edaa32, tree fc2fd3bab0de79119fa42ccff9d7810acb9b552d, nền deda408bd3a2056063ca2eacb62d7a9d11852971. Đã kiểm lại HEAD, tree, hai tệp nguồn và trạng thái sạch. Trường head trong từng run.json thuộc kho tạm do t62 dựng. Hai PID Python có sẵn 7596 và 7664. Mỗi đợt dùng khóa riêng, nhịp tim trước mỗi ca, đã nhả khóa và đọc lại 0 byte.

- A chạy CLI gốc bằng python -B -u launcher_test.py --lap-ca t62_qua_han_ma_khong_giet_het_cay_phai_tra_125 --lan 1 --nhat-ky <journal>. Tiến trình điều phối ngoài quan sát run.json. Không đụng tệp trong khi ghi ngoài việc đọc chia sẻ.
- B dùng cùng trình thông dịch và đối số test, import launcher_test, bọc San.__exit__ trong bộ nhớ để chép run.json trước khi dọn, rồi gọi main. Hai cách giữ nguyên mai_sau(3), điều kiện kiểm tra và mã launcher.
- [Chỉ mục 80 lượt](index.csv) ghép theo pair. Cặp lẻ AB, chẵn BA, 20 mỗi thứ tự. rc là mã test, code là ma_thoat của launcher. duration tính từ trước khi tạo tiến trình test đến khi kết thúc, gồm chi phí nạp và thu thập. Mỗi dòng có ba SHA-256 cho run.json, đầu ra và journal. [Tệp gốc](out/) giữ tên theo nhóm và số cặp.

## Tính đủ và các lần bị gián đoạn

Tổng số lệnh test thực sự bắt đầu là 83. Có 81 lượt hoàn tất với run.json cuối và mã 124 (A 40, B 41). Hai lượt A khác đỏ ở chốt thiếu PID cháu, không có mã launcher cuối xác minh được. Không quy chúng thành 124 hoặc 125. Không loại bỏ log của chúng.

1. [Khởi động](startup/out/) 12:13:25–12:14:30 UTC. A-01 chạy với thư mục tạm riêng, lỗi trước khi có cặp hoàn chỉnh, không thu được run.json. Giữ log và journal. Trở lại thư mục tạm mặc định của F.
2. [Đợt đầu](interrupted/out/run.jsonl) 12:15:59–12:18:09 UTC. Đủ cặp 01–05. Ở cặp 06, B qua, A thiếu PID cháu, chỉ giữ được [bản trung gian](interrupted/A-06.run.incomplete) ở trạng thái dang_chay. Cả hai lượt của cặp này được giữ riêng ngoài chỉ mục. Bản sao trực tiếp và bản sao trong interrupted/out của cùng tệp tính một lần.
3. [Đợt tiếp](out/run.jsonl) 12:24:52–12:37:33 UTC. Chạy lại nguyên cặp 06 theo BA và tiếp tục tới 40. Với A, bộ thu chỉ mở tệp từ 1.920 byte để tránh đọc bản ban đầu và bản chỉ có PID. Đây là ngưỡng quan sát theo kích thước, có thể bỏ sót bản nhỏ. Vẫn phải có ket_thuc_utc và ma_thoat. Dữ liệu 01–05 nằm trong out cùng 06–40. Lệnh và sổ đo 01–05 nằm trong interrupted/out. Chưa xác định việc mở tệp sớm có gây nhiễu hay không.

## Kết quả 40 cặp đầy đủ

| Nhóm | Test qua | Mã 124 | Mã 125 | Trung vị giây | Khoảng giây |
|---|---:|---:|---:|---:|---:|
| A | 40/40 | 40 | 0 | 9,719 | 8,765–11,109 |
| B | 40/40 | 40 | 0 | 11,578 | 10,750–14,812 |

80/80 có job_windows, giet_tron_ven, log_bam_cay_da_chet đều true và ly_do_dung khớp nguyên văn `qua han: job: da tat ca cay` (launcher.py dòng 1465). Không có lượt 125 được xác nhận để phân nhánh. Không thể hồi suy nguyên nhân F-08 và F-17 của đợt nghiệm thu cũ.

B chậm hơn A ở 40/40 cặp, trung vị hiệu từng cặp B trừ A là 1,797 giây. Trung vị thoi_luong_giay trong run.json là 2,553 giây ở A và 2,417 giây ở B. Chênh lệch thời gian toàn ca chưa đủ để quy nguyên nhân 125. Thay đổi cách quan sát và hai lần mất bản ghi cuối ở A hạn chế kết luận.

Kiểm bằng sha256sum -c SHA256SUMS tại đây. Manifest Windows gồm 270 tệp, bao gồm đợt khởi động và lần gián đoạn. README.md, index.csv và .gitattributes thêm khi đóng gói, được neo bởi Git. Không chạy lại script trên hiện vật đã niêm phong.

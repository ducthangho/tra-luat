# Số đo lúc soạn wp2180 r1

Đo ngày 30-12-2026, khoảng 13:50Z tới 14:05Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. Nền B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r1.patch`, tree `67ff059963bffeb179f820ca02bc82713c3e0850`. Tệp này không thuộc phần đóng băng.

| tiêu chí | lệnh | kết quả |
|---|---|---|
| A1 | dựng T trên B sạch, `git diff --check`, `git ls-files -s` | rc 0; hai blob đúng bảng |
| A2 | `do.py T`, thư mục tạm trên đĩa thật | rc 0; 74 ca, nền 74/74, 21/21 đột biến ok; khoảng 2 phút rưỡi |
| A3 | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100 tới t103 | bốn lần rc 0 |
| A3 | `idiom_py_test.py`; `doctrine-scan` trên T | `TỔNG: ĐẠT`; rc 0, 21 tệp, 0 vi phạm |
| A3 | `gate-packet-loop` | chưa có PR |

A3 đo trên đúng T ở trên.

| số đếm | B | T |
|---|---:|---:|
| ca đăng ký, tên riêng | 2113, 2113 | 2115, 2115 |
| ca chạy trên Linux | 2112 | 2114 |
| đột biến | 2392 | 2399 |

Đối chứng: chỉ thêm hai ca vào B thì cả hai đỏ bằng `Chot2180`. `do.py` trên B, trên cây không tồn tại và khi thiếu đối số: đều rc 2.

Chín cách làm hỏng G1 tự dựng ngoài bảng, chạy qua `trung2180_chay_suite`: bảy bị bắt bằng `Chot2180` (đặt chốt sau nhánh Windows, chỉ bắt bản liền kề, chỉ bắt bản không liền kề, giữ bản đầu, dừng hẳn vòng lặp, đổi thành bỏ qua, ghi sai số lần). Hai sống vì hành vi không đổi: đếm trong tập đã lọc, và dùng `CliSapDo` thay `_TinDungGia` (cũng là tín dụng giả).

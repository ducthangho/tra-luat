# Số đo lúc soạn wp2180 r3

Đo ngày 30-12-2026, khoảng 14:40Z tới 15:05Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. Nền B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r3.patch`, tree `d93db5d58e2d0625e834c141c682c1181d26ad30`. Tệp này không thuộc phần đóng băng.

| tiêu chí | lệnh | kết quả |
|---|---|---|
| A1 | áp bản vá lên B sạch, `git diff --cached --check`, `git ls-files -s` | rc 0; hai blob đúng bảng |
| A2 | `do.py T`, thư mục tạm trên đĩa thật | rc 0; 73 ca, nền 73/73, bỏ qua 0, 24/24 đột biến ok |
| A3 | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100 tới t103 | bốn lần rc 0 |
| A3 | `idiom_py_test.py`; `doctrine-scan` trên T | `TỔNG: ĐẠT`; rc 0, 21 tệp, 0 vi phạm |
| A3 | `gate-packet-loop` | chưa có PR |

Một lượt A2 trước đó bị hệ điều hành giết vì hết bộ nhớ (rc 137) khi chạy cùng nhiều phép đo khác; lượt ấy bỏ, bảng ghi lượt chạy lại riêng.

| số đếm | B | T |
|---|---:|---:|
| ca đăng ký, tên riêng | 2113, 2113 | 2115, 2115 |
| ca chạy trên Linux | 2112 | 2114 |
| đột biến; trong đó nhắm tệp kiểm thử | 2392; 103 | 2403; 114 |

## Nhóm ca và đột biến có sẵn của A2

- Duyệt tĩnh: từ mã của từng ca, theo tên toàn cục, biến đóng và giá trị mặc định, tìm ca tới được `chay_suite`. Ngoài họ `wp1174_` (một ca), không ca nào tới được mà nằm ngoài nhóm A2.
- Đếm lời gọi khi chạy: 70 ca có sẵn gọi thẳng. Ca còn lại, `dot_bien_test_khai_bao_chay_va_giet_dung_ca`, gọi `chay_suite` của module đột biến nên cách duyệt trên không thấy.
- Trong 114 đột biến nhắm tệp kiểm thử, 21 cái sửa thân `chay_suite`: 12 có sẵn, 9 của packet này. Hai cái còn lại của packet sửa `ten_trung`.

## Đối chứng

- B chỉ thêm hai ca: cả hai đỏ bằng `Chot2180`.
- Thêm một bản `wp1174_windows_claim_rejected` trùng: B trả 2112 tên như không có gì; T thoát lỗi và nêu tên.
- `do.py` trên B, trên cây có một tệp lạ, trên cây không tồn tại và khi thiếu đối số: đều rc 2.
- Đặt một `.pyc` cũ cùng giờ sửa và cùng kích thước, trong đó thân `trung2180_chay_suite` chỉ in dấu: nạp thường thì chạy bản cũ; nạp qua `do.py` thì chạy mã nguồn thật.

Cách làm hỏng tự dựng, không nằm trong bảng đột biến:

- `chay_suite` và `ten_trung`: 21 cách, 20 bị bắt bằng `Chot2180`. Cách còn lại đếm trong tập đã lọc, không đổi hành vi.
- `ca_dang_ky`: 8 cách, cả 8 bị bắt (bỏ tên chỉ chạy trên Windows, bỏ họ `wp1174_`, cắt còn 50 tên, không sắp tên, mất họ `wp1174_` khi trả về, đảo thứ tự trả về, chỉ in mà không thoát, đặt chốt sau `main()`).

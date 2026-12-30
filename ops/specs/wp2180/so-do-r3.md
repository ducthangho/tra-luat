# Số đo lúc soạn wp2180 r3

Đo ngày 30-12-2026, khoảng 14:40Z tới 15:36Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. Nền B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r3.patch`, tree `3857bb9b8001ddcbc5ab3b3266211e2361576e34`. Tệp này không thuộc phần đóng băng.

| tiêu chí | lệnh | kết quả |
|---|---|---|
| A1 | áp bản vá lên B sạch, `git diff --cached --check`, `git ls-files -s` | rc 0; hai blob đúng bảng |
| A2 | `do.py T`, thư mục tạm trên đĩa thật | rc 0; 80 ca, nền 80/80, bỏ qua 0, 25/25 đột biến ok |
| A3 | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100 tới t103 | bốn lần rc 0 |
| A3 | `idiom_py_test.py`; `doctrine-scan` trên T | `TỔNG: ĐẠT`; rc 0, 21 tệp, 0 vi phạm |
| A3 | `gate-packet-loop` | chưa có PR |

Một lượt A2 trước đó bị hệ điều hành giết vì hết bộ nhớ (rc 137) khi chạy cùng nhiều phép đo khác; lượt ấy bỏ, bảng ghi lượt chạy lại riêng.

| số đếm | B | T |
|---|---:|---:|
| ca đăng ký, tên riêng | 2113, 2113 | 2115, 2115 |
| ca chạy trên Linux | 2112 | 2114 |
| đột biến; trong đó nhắm tệp kiểm thử | 2392; 103 | 2404; 115 |

## Nhóm ca và đột biến có sẵn của A2

- Duyệt tĩnh: từ mã của từng ca, theo tên toàn cục, biến đóng và giá trị mặc định, tìm ca tới được `chay_suite`. Ngoài họ `wp1174_` (một ca), không ca nào tới được mà nằm ngoài nhóm A2.
- Đếm lời gọi khi chạy: 70 ca có sẵn gọi thẳng. Ca còn lại, `dot_bien_test_khai_bao_chay_va_giet_dung_ca`, gọi `chay_suite` của module đột biến nên cách duyệt trên không thấy.
- Bảy ca có sẵn đọc sổ ca hay bảng đột biến, tìm bằng cùng cách duyệt tĩnh. Bản nháp trước làm đỏ `moc_dot_bien_phai_khop_DUNG_MOT_CHO` vì mốc của đột biến mới khớp ba chỗ, và A2 khi ấy không chứa ca này nên không thấy.
- Trong 115 đột biến nhắm tệp kiểm thử, 22 cái sửa thân `chay_suite`: 12 có sẵn, 10 của packet này. Hai cái còn lại của packet sửa `ten_trung`.

## Đối chứng

- B chỉ thêm hai ca: cả hai đỏ bằng `Chot2180`.
- Thêm một bản `wp1174_windows_claim_rejected` trùng: B trả 2112 tên như không có gì; T thoát lỗi và nêu tên.
- `do.py` trên B, trên đường dẫn không tồn tại, trên thư mục con của một kho, khi thiếu đối số và khi chạy `python -O`: đều rc 2.
- Ba cách đưa mã lạ vào cây mà `git status` vẫn trống (gói `.pyc` bị ignore che `launcher.py`, sửa tệp rồi `assume-unchanged`, đo thư mục con): hai cách đầu `do.py` vẫn nạp `launcher.py` của commit, cách ba là rc 2.

Cách làm hỏng tự dựng, không nằm trong bảng đột biến:

- `chay_suite` và `ten_trung`: 23 cách, 22 bị bắt bằng `Chot2180`. Cách còn lại đếm trong tập đã lọc, không đổi hành vi.
- `ca_dang_ky`: 9 cách, cả 9 bị bắt (chỉ nhận tên đăng ký đúng hai bản, bỏ tên chỉ chạy trên Windows, bỏ họ `wp1174_`, cắt còn 50 tên, không sắp tên, mất họ `wp1174_` khi trả về, đảo thứ tự trả về, chỉ in mà không thoát, đặt chốt sau `main()`).

Trước lượt review này, một phiên độc lập đã tấn công thử hai bản nháp của r3 và nêu mười một điểm (một P1, hai P2, tám P3); cả mười một đã vá trong bản này. P1 là ca mốc đột biến ở trên. Hai P2: chốt chỉ chạy ở lượt nền chưa có ca bắt, và `do.py` đo thư mục thay vì commit.

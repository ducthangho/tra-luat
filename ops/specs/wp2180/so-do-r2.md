# Số đo lúc soạn wp2180 r2

Đo ngày 30-12-2026, khoảng 14:10Z tới 14:30Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. Nền B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r2.patch`, tree `c552a2d6a72654de50e5fa43553c6abbee43db75`. Tệp này không thuộc phần đóng băng.

| tiêu chí | lệnh | kết quả |
|---|---|---|
| A1 | áp bản vá lên B sạch, `git diff --cached --check`, `git ls-files -s` | rc 0; hai blob đúng bảng |
| A2 | `do.py T`, thư mục tạm trên đĩa thật | rc 0; 73 ca, nền 73/73, bỏ qua 0, 22/22 đột biến ok |
| A3 | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100 tới t103 | bốn lần rc 0 |
| A3 | `idiom_py_test.py`; `doctrine-scan` trên T | rc 0; rc 0, 21 tệp, 0 vi phạm |
| A3 | `gate-packet-loop` | chưa có PR |

| số đếm | B | T |
|---|---:|---:|
| ca đăng ký, tên riêng | 2113, 2113 | 2115, 2115 |
| ca chạy trên Linux | 2112 | 2114 |
| đột biến; trong đó nhắm tệp kiểm thử | 2392; 103 | 2401; 112 |

## Nhóm ca có sẵn của A2

- Duyệt tĩnh: từ mã của từng ca, theo tên toàn cục, biến đóng và giá trị mặc định, tìm ca tới được `chay_suite`. Ngoài họ `wp1174_` (một ca), không ca nào tới được mà nằm ngoài nhóm A2.
- Đếm lời gọi khi chạy: 70 ca có sẵn gọi thẳng. Ca còn lại, `dot_bien_test_khai_bao_chay_va_giet_dung_ca`, gọi `chay_suite` của module đột biến nên cách duyệt trên không thấy.

## Đối chứng

- B chỉ thêm hai ca: cả hai đỏ bằng `Chot2180`.
- T với chốt G2 đặt sau `main()` như r1: `trung2180_ca_dang_ky` đỏ, 640/1086 sổ sai.
- Thêm một bản `wp1174_windows_claim_rejected` trùng: B trả 2112 tên như không có gì; T thoát lỗi và nêu tên.
- `do.py` trên B, trên cây không tồn tại và khi thiếu đối số: đều rc 2.

Mười bảy cách làm hỏng G1 tự dựng, chạy qua `trung2180_chay_suite`: mười lăm bị bắt bằng `Chot2180`. Đó là: đặt chốt sau nhánh Windows; chỉ bắt bản liền kề; chỉ bắt bản không liền kề; giữ bản đầu; dừng hẳn vòng lặp; đổi thành bỏ qua; ghi sai số lần; bỏ họ `cong_d2b_`; bỏ họ `cong_c_k4v_`; bỏ đúng một tên đang đăng ký; chỉ nhóm trùng đầu; bỏ nhóm trùng đầu; báo cả tên ngoài bộ lọc; bỏ chốt khi bộ lọc có hai tên; bỏ hai ca đầu khi đếm. Hai cách sống vì hành vi không đổi: đếm trong tập đã lọc, và miễn một tên không có trong sổ.

# Số đo lúc soạn wp2176 r2

Đo ngày 30-12-2026, A1 tới A5 của r2 trong khoảng 11:55Z tới 12:06Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. Nền B là `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`; T là B cộng `noi-dung-r2.patch`, tree `f79866b873b39a8443f875e1451460f1f02b5e47`. Tệp này không thuộc phần đóng băng.

| tiêu chí | lệnh | kết quả |
|---|---|---|
| A1 | `git apply --index` trên B sạch, `git diff --cached --check`, `git ls-files -s` | rc 0; hai blob đúng bảng |
| A2, A3 | `do.py T cham2176_ t2176_,t822_m6_boqua_rua_sap,t2114_bo_boqua,bien_nhan_root_xuong_dong_tha_vo_dieu_kien` | rc 0; 6 ca, nền 6/6, 25/25 đột biến ok |
| A4 | `do.py T - @nham j/12` với j từ 0 tới 11 | 124 đột biến: 123 ok, 0 đỏ, 1 bỏ qua là `luong_canonical_chay_that_dao_os_name`. 11 phần rc 0, một phần rc 3 |
| A5 | `ops/ci_duong_nhanh_test.py --mot-ca` cho t100, t101, t102, t103 | bốn lần rc 0 |
| A5 | `packet_loop.py doctrine-scan --root .` trên T | rc 0, 21 tệp, 0 vi phạm |
| A5 | trọn sổ ca | chưa chạy trên r2; để CI của PR |

Mười hai đột biến có ca đích `wp1174_`, hoặc thuộc họ `m1174_`, `m1393_`, được đo thêm một lần với thư mục tạm trên đĩa thật: rc 0, đủ `ok`. Số ở `/dev/shm` của riêng nhóm này không dùng làm bằng chứng, vì nền ấy có thể làm ca đỏ thay cho đột biến.

Đối chứng của `do.py`:

| thử | rc |
|---|---|
| cây không tồn tại | 2 |
| một tiền tố ca đúng kèm một tiền tố không khớp | 2 |
| ca chỉ chạy trên Windows | 3 |
| đột biến `k2g2156_bo_loc_event` đang đỏ sẵn (#2177) | 1 |
| đột biến có gạch nối trong tên, `pl_f01_bo_bo-dem` | 0 |

Đổi màu khi áp phạm vi (2) và (3) vào B mà chưa vá ca hay đột biến nào, đo trên trọn bảng trước lượt review 1: (2) đổi 0 đột biến; (3) đổi đúng ba: `bien_nhan_root_xuong_dong_tha_vo_dieu_kien`, `t822_m6_boqua_rua_sap`, `t2114_bo_boqua`.

Lúc 12:06Z `origin/master` là `8a708cf`. Hai blob của write set ở đó vẫn đúng blob ở B, bản vá áp sạch, và `idiom_py_test.py` (tệp duy nhất dưới `.claude/dev/` đổi từ B) vẫn đạt sau khi áp.

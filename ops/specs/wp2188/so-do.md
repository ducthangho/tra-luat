# Số đo lúc soạn wp2188 r1

Đo ngày 30-12-2026, từ 16:57Z tới 17:01Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung.patch`, tree `e105c4282992955778a45bd7223bd9d12ab75432`. Tệp này không thuộc phần đóng băng. Các khối lệnh được trích thẳng từ đặc tả rồi chạy.

| tiêu chí | kết quả |
|---|---|
| A1 | hai blob đúng bảng, `git diff --check` rc 0 |
| A2 | rc 0; `nền: 80/80 đạt · BỎ QUA: 0`; 51 dòng `ok … → giết` |
| A3, trên T | sáu dòng `rc=1`, mỗi đường nêu đúng tên; dòng cuối có `câu đầu của ca_dang_ky`, kết bằng `False` |
| A3, trên B | `gộp: 1`, `nền: 1/1 đạt`, rc 0 |
| A4 | t100 tới t103 rc 0; `idiom_py_test` `TỔNG: ĐẠT`; `doctrine-scan` 21 tệp, 0 vi phạm |
| A4, `gate-packet-loop` | chưa có PR |

Hai ca mới cũng xanh trên Python 3.12.3. `ruff --select F` trên hai tệp: B 13 lỗi, T 13 lỗi.

## Thử làm hỏng, ngoài bảng đột biến

Một phiên độc lập soi thử bản nháp trước lượt review này, nêu hai P2 và sáu P3; cả tám đã vá. 39 cách làm hỏng của phiên ấy, chạy lại trên bản này:

- Mọi cách sửa ở lời gọi trong `chay_suite`, ở `ca_dang_ky`, ở `nap()` và ở `main()` của bộ chia mảnh đều làm ca đỏ.
- Hai cách còn xanh vì không đổi hành vi: thay `raise SystemExit` bằng `sys.exit`, bọc thân hàm bằng `try` chỉ bắt `TypeError`.
- Còn xanh mà có đổi hành vi, đúng hai giới hạn ghi trong đặc tả: `main()` của `packet_loop_test.py` gộp sổ trước khi gọi `chay_suite`; và sáu điều kiện trong `doi_ten_rieng` dựa vào độ dài sổ đúng 2114 hay trên 4300, biến môi trường, nền, kiểu tuple, chữ cái đầu của tên.

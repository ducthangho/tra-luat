# Số đo lúc soạn wp2181 r3

Đo ngày 31-12-2026, từ 00:40Z tới 02:35Z, trên container Linux x86_64, Python 3.13.18, Git 2.43.0. B là `6504f7156defc7ff10f3270a222bd521b6aab081`; T là B cộng `noi-dung-r3.patch`. Tệp này không thuộc phần đóng băng. Các khối lệnh được trích thẳng từ đặc tả rồi chạy.

| tiêu chí | kết quả |
|---|---|
| A1 | blob đúng bảng, một tệp, `git diff --check` rc 0 |
| A2 | rc 0, `A2: ĐẠT`: 87/87 ca, 56/56 đột biến |
| A3, trên B | `A3: lỗi có thật, đúng cột B · 4 dòng · rc 1` |
| A3, trên T | `A3: ĐẠT, đúng cột T · 11 dòng · rc 1` |
| A4 | t100 tới t103 rc 0; `idiom_py_test` `TỔNG: ĐẠT`; `doctrine-scan` 21 tệp, 0 vi phạm |
| A4, `gate-packet-loop` | chưa có PR mã |

`master` lúc 02:36Z là `f99f9a6e69b9ecd56f935a75f0cb0c349a645b57` (merge #2194): chỉ đổi `ops/don_rac_test.py`, blob của tệp trong write set không đổi so với B.

## Đột biến đổi màu

- Áp G1 và G2 lên B mà chưa sửa ca nào: đúng ba đột biến đổi từ đạt sang đỏ, nêu tên trong đặc tả.
- 129 đột biến nhắm tệp kiểm thử: 128 giết đúng, một bỏ qua vì chỉ đo trên Windows. 112 cái có sẵn chạy trên bản nháp chỉ khác T ở phần ca mới.
- Nạp trọn 2418 đột biến: không cái nào khai ca đích hay đối chứng vắng khỏi sổ.

## Thử làm hỏng, ngoài bảng đột biến

- Làm hỏng giàn của năm ca mới, 48 cách. Phần lớn ra tín dụng giả. Phần còn ra khẳng định thuộc các loại đặc tả đã nêu ở mục Giới hạn: bản tính mong đợi sai, hay dây nối của thân ca sai.
- Khối A3: thay một dòng bằng kết quả của tên khác (110 cách ở T, 12 cách ở B), xoá một dòng, lặp một dòng: không cách nào ra đạt. Bỏ bước làm mất đối chứng thì khối dừng, không có dòng kết luận.
- Phép so của khối A2, với đầu ra giả: tên thiếu, lặp, lạ, lặp thay thiếu, dòng đỏ hay bỏ qua, ca thiếu hay lặp, dòng nền lệch, rc 1 đều bị bác.
- Giả lập trên Linux nền từ chối tên thư mục có xuống dòng: năm ca mới vẫn xanh. Đây không phải phép đo trên Windows.

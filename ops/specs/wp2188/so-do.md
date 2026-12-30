# Số đo lúc soạn wp2188 r3

Đo ngày 30-12-2026, từ 18:03Z tới 18:08Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r3.patch`, tree `e340df420e7da9cd2f659ff24672c1a430271015`. Tệp này không thuộc phần đóng băng. Các khối lệnh được trích thẳng từ đặc tả rồi chạy.

| tiêu chí | kết quả |
|---|---|
| A1 | hai blob đúng bảng, `git diff --check` rc 0 |
| A2 | rc 0; `nền: 80/80 đạt · BỎ QUA: 0`; 53 dòng `ok … → giết` |
| A3, trên T | tám dòng `rc=1`, mỗi đường nêu đúng tên; ba dòng cuối `False`, đúng ba thông báo nêu ở đặc tả |
| A3, trên B | `gộp: 1`, `nền: 1/1 đạt`, rc 0 |
| A4 | t100 tới t103 rc 0; `idiom_py_test` `TỔNG: ĐẠT`; `doctrine-scan` 21 tệp, 0 vi phạm |
| A4, `gate-packet-loop` | chưa có PR |

Hai ca mới cũng xanh trên Python 3.12.3. `ruff --select F` trên hai tệp: B 13 lỗi, T 13 lỗi.

## Thử làm hỏng, ngoài bảng đột biến

80 cách, gồm phản chứng của Codex lượt 1 và lượt 2 cùng phần lớn các cách một phiên soi thử độc lập dựng qua ba lần đọc bản nháp r3.

- Còn xanh ba cách. Hai cách đúng giới hạn ghi trong đặc tả: `packet_loop_test.py` tự gộp sổ, ở mức module hoặc trong `main()`, trước khi có cửa nào được gọi. Cách thứ ba là đối chứng không đổi hành vi: sửa thân `chia`.
- Bốn cách làm hỏng cả lượt chạy nên không ra kết quả ca nào: bọc `chay_suite` bằng hàm cùng tên ở cuối tệp, ném `KeyboardInterrupt`, một tên thay thế thiếu đối số, và giá trị mặc định trỏ `CASES`. Các cách còn lại làm ít nhất một trong hai ca mới đỏ.
- Tắt riêng phần cấu trúc của bộ chia mảnh, phần hành vi vẫn tự bắt cả hai phản chứng của F05, đo trên bản nháp r3 đầu; phần hành vi không đổi từ đó.

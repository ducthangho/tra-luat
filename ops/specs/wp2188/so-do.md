# Số đo lúc soạn wp2188 r2

Đo ngày 30-12-2026, từ 17:20Z tới 17:25Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung-r2.patch`, tree `d68ab187707b38305aa67a1d65e207aefbfdde0b`. Tệp này không thuộc phần đóng băng. Các khối lệnh được trích thẳng từ đặc tả rồi chạy.

| tiêu chí | kết quả |
|---|---|
| A1 | hai blob đúng bảng, `git diff --check` rc 0 |
| A2 | rc 0; `nền: 80/80 đạt · BỎ QUA: 0`; 53 dòng `ok … → giết` |
| A3, trên T | sáu dòng `rc=1`, mỗi đường nêu đúng tên; dòng cuối có `câu đầu của ca_dang_ky`, kết bằng `False` |
| A3, trên B | `gộp: 1`, `nền: 1/1 đạt`, rc 0 |
| A4 | t100 tới t103 rc 0; `idiom_py_test` `TỔNG: ĐẠT`; `doctrine-scan` 21 tệp, 0 vi phạm |
| A4, `gate-packet-loop` | chưa có PR |

Hai ca mới cũng xanh trên Python 3.12.3. `ruff --select F` trên hai tệp: B 13 lỗi, T 13 lỗi.

## Thử làm hỏng, ngoài bảng đột biến

46 cách: 39 cách từ các lượt trước và 7 cách dựng theo Codex lượt 1 (F01, F02, ba biến thể F03, F04, và gộp sổ ở lệnh gom).

- 41 cách làm ít nhất một trong hai ca mới đỏ. Bốn cách làm hỏng cả lượt chạy, nên không ra kết quả ca nào: bọc `chay_suite` bằng hàm cùng tên ở cuối tệp, ném `KeyboardInterrupt`, một tên thay thế thiếu đối số, và giá trị mặc định trỏ `CASES`.
- Một cách còn xanh, đúng giới hạn ghi trong đặc tả: `main()` của `packet_loop_test.py` gộp sổ trước khi gọi `chay_suite`.

Phép duyệt cấu trúc, thử 12 cách đổi tên `ca_dang_ky`: thấy tám (`def`, `async def`, `import`, `import … as`, gán, `for`, `:=`, `with … as`); không thấy bốn (`globals()[...]`, `setattr`, `class`, `import *`), đúng bốn dạng đặc tả nêu.

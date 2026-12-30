# Số đo lúc soạn wp2188 r1

Đo ngày 30-12-2026, khoảng 16:27Z tới 16:45Z, trên container Linux x86_64, 4 nhân, Python 3.13.18, Git 2.43.0. B là `60404e6a4815962d81a3a197362996f137bd251d`; T là B cộng `noi-dung.patch`, tree `63bb400dadf70988a7daf6372cdad8a1de8b06d9`. Tệp này không thuộc phần đóng băng. Các khối lệnh được trích thẳng từ đặc tả rồi chạy.

| tiêu chí | kết quả |
|---|---|
| A1 | hai blob đúng bảng, `git diff --check` rc 0 |
| A2 | rc 0; `nền: 80/80 đạt · BỎ QUA: 0`; 51 dòng `ok … → giết` |
| A3, trên T | sáu dòng `rc=1`, mỗi đường nêu đúng tên; dòng cuối `False` |
| A3, trên B | `gộp: 1`, `nền: 1/1 đạt`, rc 0 |
| A4 | t100 tới t103 rc 0; `idiom_py_test` `TỔNG: ĐẠT`; `doctrine-scan` 21 tệp, 0 vi phạm |
| A4, `gate-packet-loop` | chưa có PR |

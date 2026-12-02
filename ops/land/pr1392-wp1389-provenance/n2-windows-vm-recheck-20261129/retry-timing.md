# Điều tra hai ca retry PowerShell 7

Đọc lại metadata của lượt ma trận chưa sửa trên `tra-luat-win`.
`ready` được ghi sau khi tiến trình giữ mở tệp, trước khi ngủ 2 giây.
`11-daemon-path.txt` được ghi trước lần chép và xóa đầu tiên.

| Shell | Đối chứng | Từ ready tới biên nhận (ms) | Kết quả |
|---|---|---:|---|
| PowerShell 5.1 | no-copy-retry | 1484.3670 | Đột biến bị bắt |
| PowerShell 5.1 | no-delete-retry | 1532.2300 | Đột biến bị bắt |
| PowerShell 7 | no-copy-retry | 2849.6270 | Đột biến lọt |
| PowerShell 7 | no-delete-retry | 2666.0239 | Đột biến lọt |

Ở PowerShell 7, biên nhận được ghi sau cửa sổ danh định 2 giây.
Kết quả phù hợp với giả thuyết tiến trình giữ tệp đã nhả trước I/O.
Lượt cũ không có timestamp nhả lock trực tiếp.

Đối chứng riêng trên VM dùng chính fragment đã ghim và sửa thời gian
giữ của fixture trong scratch lên 4 giây. Kết quả dòng cuối:

```text
PASS L1-read-locked-4s rc=0
PASS L3-delete-locked-4s rc=0
PASS M-no-copy-retry delta_ms=3877.4087 rc=1
PASS M-no-delete-retry delta_ms=2017.9992 rc=1
FOCUSED pass=4 fail=0
FOCUSED_EXIT=0
```

SKILL SHA-256 `5b965c597b07e2357fed072018edc8b8a5e7b608303405be81a1a8c649945879`,
fragment Cleanup SHA-256 `e57ec50561224388849b27b37fed732cab4c1b0c70b5d05768151a20050827e8`,
Node 26.13.0. Lượt tập trung xác minh hành vi khi còn lock. Ma trận
nguyên bản PowerShell 7 vẫn được ghi rc 1, 120/122, sáu ca không đo được.

# N2 Windows — đo bổ sung trên tra-luat-win

Đo ngày 29-11-2026 trên SKILL.md và residue_matrix.ps1 của head
`2c1c611c8d0e9c5f8ae0fac9150a6787f73721fe`, Node 26.13.0,
trong scratch với đường dẫn Windows đầy đủ. ZIP giữ nguyên stdout
và stderr của cả hai shell.

| Shell | Mã thoát | Kết quả | Không đo được |
|---|---:|---:|---:|
| PowerShell 5.1 | 0 | 122/122 | 6 |
| PowerShell 7 | 1 | 120/122 | 6 |

PowerShell 7 đỏ ở hai đối chứng đột biến: `no-copy-retry` cho L1
và `no-delete-retry` cho L3 không tạo khác biệt. Chưa xác định nguyên
nhân; phép đo này không thay thế kết quả N2 gốc. Lượt thử trước đó
dùng đường dẫn 8.3 và dừng ở L2 khi không đọc được biên nhận.
Log gốc VM 128/128 của cả hai shell được lưu riêng trong
`../n2-windows-vm/`. D2 tiếp tục mở.

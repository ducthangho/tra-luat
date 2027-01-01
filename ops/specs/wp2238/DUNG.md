# wp2238 dừng ở r3

Lượt 3 (Codex): `changes_requested`, còn một P2. Lớp `pham-vi-chot-giu-thu-muc` xuất hiện lần thứ năm, là dừng cứng theo ADR-0069 Q4 mục 3. Packet này không review tiếp, không merge. Bản vá thử còn ở [`noi-dung-r1.patch`](noi-dung-r1.patch).

F01 lượt 3: câu "ở hai hàng đầu, T làm mất commit chỉ còn trong reflog của M" sai ở hàng thứ hai. Khi thư mục git của M nằm trong A, T chỉ xoá cây làm việc của M; dữ liệu git của M còn trong A. Ở B, xoá A mới làm mất dữ liệu ấy. Codex suy từ mã; điều phối chưa đo theo OID.

## Đo trên máy thật, chỉ đọc, 01-01-2027 (giờ Việt Nam)

Nguồn: mục `thu_muc` trong biên nhận mới nhất của mỗi máy (`may-20261231T093733Z-kho.json` ở DESKTOP, `may-20261231T080714Z-kho.json` ở ASUS). Chỉ xét mục có `.git` trực tiếp; kho nằm sâu hơn bên trong thì không xét.

| | DESKTOP | ASUS |
|---|---:|---:|
| mục thư mục trong biên nhận | 286 | 99 |
| mục có `.git`, đọc được bằng git | 30 | 3 |
| mục có `.git`, git không đọc được | 1 | 2 |
| có `modules` (K1, G1) | 0 | 0 |
| có tệp mang cờ `assume-unchanged` | 0 | 0 |
| có tệp mang cờ `skip-worktree` | 9 | 0 |
| tệp mang cờ mà còn trên đĩa (K1, G2) | 0 | 0 |
| kho mượn đối tượng (K2) | 7 | 0 |
| mục được script bọc giữ vì đang là nguồn (`may.nguon_chung`) | 15 | 3 |

- Chín kho có cờ `skip-worktree` đều là sparse checkout, không tệp mang cờ nào có trên đĩa. K1 không bảo vệ được thư mục nào đang có. Kho này chưa từng có `.gitmodules` trong lịch sử các ref đã tải.
- Script bọc của lịch trên cả hai máy đã giữ thư mục đang là nguồn cho kho khác (đọc `objects/info/alternates` và `gitdir:` của các thư mục nằm trực tiếp dưới gốc clone). Nó không thấy kho mượn nằm sâu hơn, và lệnh `don_rac.py may` gọi thẳng thì không có chốt này.
- Ba kho mượn ở DESKTOP trỏ tới nguồn trên ổ C: không còn: `wp1634-m3-bc-20261208/source`, `wp1657-ci-red-20261209/repo` và `repo-verified`. Chưa xác định nguồn mất khi nào và vì sao.

## Đề nghị

Không lập packet kế nhiệm cho K1: ghi phần còn lại thành nợ ở #2133 rồi đóng #2238. K2 (#2239) hạ xuống thành nợ cùng chỗ, vì script bọc đã che trường hợp đang gặp trên hai máy. Mở lại khi có kho con, có tệp sửa dưới cờ ẩn, hoặc khi lịch thôi dùng script bọc.

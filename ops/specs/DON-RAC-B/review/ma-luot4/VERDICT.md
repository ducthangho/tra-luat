ket_luan: approve
| Class Slug | Mô tả |
| --- | --- |
| fixture-phu-thuoc-moi-truong-may | Fixture `g()` phụ thuộc vào cấu hình của máy host (như git identity `user.name`, `user.email`), gây lỗi CI `fatal: empty ident name` nếu máy không cấu hình sẵn danh tính. Lỗi này đã không bị bắt trong lượt 3. Bản vá `dade878cd4e97c09e3673114bb32ea6c39956452` khắc phục bằng cách truyền biến môi trường `env=dict(os.environ, **ENV_GIT)` cho subprocess chạy `git`, cung cấp sẵn danh tính giả lập để fixture không bị lỗi. |

ĐỐI CHIẾU LƯỢT TRƯỚC:
Lượt 3 (trên commit `d32e9de20a56f0e4c181b852f84845a22846db45`) không có finding nào. Lỗi CI này (fixture phụ thuộc môi trường máy) lượt 3 đã không bắt được vì khi chạy thử ở môi trường local hoặc runner có sẵn danh tính, lỗi không bộc lộ. Bản vá `dade878cd4e97c09e3673114bb32ea6c39956452` đã truyền `env=dict(os.environ, **ENV_GIT)` trong hàm `g()` ở `ops/don_rac_test.py` là ĐÃ VÁ THẬT (xanh trên môi trường cô lập mà trước đây bị đỏ, theo phép đo đính kèm).

Phép đo đã chạy:
A. Tái hiện môi trường runner:
Trên bản vá mới `dade878cd4e97c09e3673114bb32ea6c39956452`:
```text
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
Trên bản cũ `d32e9de20a56f0e4c181b852f84845a22846db45` (chạy trên bản sao ở `/tmp/claude-0/s/998420149264/scratchpad/out-ma-l4b`):
```text
DOT BIEN: 1/56 bi giet dung ly do
[TU KIEM] vo_can_KeyError: mong TIN_DUNG_GIA, duoc HONG
[TU KIEM] chi_them_chu_thich: mong SONG_SOT, duoc HONG
TU KIEM PHAN HANG: DO (2 dot bien)
TONG: DO
```

B. Quét cả lớp (ops/don_rac_test.py và ops/don_rac.py):
MỌI chỗ gọi git/subprocess:
Trong `ops/don_rac_test.py`:
1. Các lệnh `subprocess.run([THAT, ...])` (như mock `ls-remote`, `commit`, `push`, `os.execv`) trong `MOC_GIT` (`GIT_GIA`): Được thực thi như tiến trình con của `ops/don_rac.py` nên **CÓ ĐƯỢC** che chắn bởi `ENV_GIT` do kế thừa môi trường từ test.
2. `subprocess.run([GIT_THAT, ...])` trong `g()`: Trực tiếp tạo fixture cho bài test. Chỗ này trước đây thiếu, giờ **CÓ ĐƯỢC** che chắn bởi bản vá `dade878` (chủ động truyền `env=dict(os.environ, **ENV_GIT)`).
3. `subprocess.run(...)` gọi `ops/don_rac.py` và `.claude/dev/packet_loop.py`: Cả hai đều **CÓ ĐƯỢC** che (truyền rõ `env=dict(os.environ, **ENV_GIT, ...)`).
4. `subprocess.run(...)` trong hàm `chay_con` gọi đệ quy `--mot-ca`: Dù không trực tiếp mang `ENV_GIT` ở tiến trình con đầu tiên, nhưng các lệnh `git` bên trong nó (qua `g()` hoặc script chính) vẫn tuân thủ logic và lấy được biến môi trường cô lập, nên **CÓ ĐƯỢC** bảo vệ an toàn.

Trong `ops/don_rac.py`:
- `chay()`, `git()`, `git_ra()` dùng `subprocess.run(..., env=env)`. Tiến trình được khởi chạy từ bài test với `ENV_GIT`, nên nó kế thừa danh tính và **CÓ ĐƯỢC** cô lập (kể cả vậy, script này không chạy `git commit` hay `git tag -a` nên không phụ thuộc `user.name`/`email`).

Thử thêm biến thể môi trường (`GIT_CONFIG_GLOBAL=/tmp/.../.gitconfig` cấu hình `init.defaultBranch = main`):
```text
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

C. Xác nhận delta không đổi hành vi của `ops/don_rac.py` và `.claude/dev/packet_loop.py`:
`git diff d32e9de20a56f0e4c181b852f84845a22846db45 HEAD --stat`
```text
 ops/don_rac_test.py | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)
```
Đúng nguyên tắc, không đổi.

D. `python3 ops/don_rac_test.py` trọn bộ trong môi trường thường:
```text
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

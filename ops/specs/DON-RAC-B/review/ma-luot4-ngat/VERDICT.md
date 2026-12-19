ket_luan: approve

### ĐỐI CHIẾU LƯỢT TRƯỚC
Lượt 3 (approve trên commit d32e9de) không có finding. Lỗi CI này ở lượt 3 đã không bắt được vì môi trường cục bộ vẫn có user.name/user.email ẩn lọt qua test. Bản vá (dade878cd4e97c09e3673114bb32ea6c39956452) đã thêm `env=dict(os.environ, **ENV_GIT)` vào fixture `g()`. Đây là hành động **ĐÃ VÁ THẬT** vì hiện tại `g()` không còn gọi git với danh tính mặc định của hệ thống CI, giúp chạy an toàn kể cả khi Runner bị rỗng cấu hình user.name. Test cho thấy chạy trong môi trường hoàn toàn rỗng `GIT_CONFIG_NOSYSTEM=1` và `HOME` ảo đã XANH, trong khi trước đó ĐỎ.

### Bảng Lớp Lỗi (Class Slug)
| Class Slug | Mức | Mô tả | Trạng thái |
|------------|-----|-------|------------|
| fixture-phu-thuoc-moi-truong-may | P1 | Fixture trong test gọi git mà không cô lập biến môi trường/cấu hình máy | Đóng (Đã vá thật) |

*(Chỉ có 1 lớp lỗi và không phát hiện vị trí nào khác rò rỉ môi trường máy chủ)*

---
### Các Finding

**F01 - Fixture g() thiếu môi trường git ảo (đã đóng)**
- **Class slug**: `fixture-phu-thuoc-moi-truong-may`
- **Mức**: P1
- **Vị trí**: `ops/don_rac_test.py:133`
- **Mô tả**: Hàm `g()` gọi `git` thông qua `subprocess.run` nhưng không truyền vào biến môi trường giả lập `ENV_GIT`, dẫn đến việc lệ thuộc vào danh tính git trên máy. Khi lên GitHub Actions CI không có danh tính, commit bị hỏng. 
- **Bằng chứng**: Chạy bản cũ trên `d32e9de` với môi trường trống bị báo lỗi `Author identity unknown` (ĐỎ).
- **Đề xuất sửa**: Commit hiện tại `dade878...` đã sửa đúng bằng cách thêm `env=dict(os.environ, **ENV_GIT)` (ĐÃ VÁ THẬT).

---
### Quét Cả Lớp (Mọi lệnh gọi subprocess/git)
Tất cả các vị trí gọi subprocess hoặc git trong `ops/don_rac_test.py` và `ops/don_rac.py` đều đã được rà soát:
1. `ops/don_rac_test.py:133` - Fixture `g()`. Đã được cô lập hoàn toàn nhờ truyền `ENV_GIT` qua bản vá này (ĐÃ VÁ THẬT).
2. `ops/don_rac_test.py:220` - Phương thức `KhoGia.chay()`. Hàm này gọi `subprocess.run(..., env=env)`. Thuộc tính `env` này đã được dựng (tại dòng 218) bao bọc bằng `ENV_GIT`, nên CÓ được che.
3. `ops/don_rac_test.py:111, 115, 126, 127` - Bản thân shell giả lập `GIT_GIA` gọi git trực tiếp nhưng đoạn script này được gọi qua shell chạy ngầm từ `KhoGia.chay` hoặc `packet_loop` trong các ca test. Do caller đã thiết lập sẵn `ENV_GIT` vào `os.environ`, tiến trình `GIT_GIA` tiếp tục kế thừa tự nhiên. CÓ được che.
4. `ops/don_rac_test.py:999` - Khởi chạy `.claude/dev/packet_loop.py` qua lệnh `subprocess.run(..., env=dict(os.environ, **ENV_GIT, ...))`. CÓ được che.
5. `ops/don_rac_test.py:1101` - Hàm `chay_con` gọi lại file test qua tham số `--mot-ca`. Bản thân lệnh gọi này không truyền `ENV_GIT` từ parent, nhưng khi tiến trình con khởi động sẽ cấp mới lại `KhoGia` và gán `ENV_GIT` ở đó, vì vậy hệ thống test gốc bên trong tiến trình con CÓ được che.
6. `ops/don_rac.py` gọi hàm `chay()` (dòng 58) để gọi git ở production. CLI cần profile người dùng để commit nên ở ngữ cảnh sử dụng thực, nó không che bằng `ENV_GIT`. Tại ngữ cảnh chạy qua unit test, tiến trình Python `ops/don_rac.py` được cấp môi trường chạy có `ENV_GIT` từ `KhoGia`, do vậy con trỏ git của nó cũng kế thừa `ENV_GIT`. CÓ được che theo thiết kế.

---
### Phép đo đã chạy

**A. Tái hiện môi trường runner CI**
Chạy test cho commit mới `dade878...` trong môi trường trống và cô lập:
```bash
HOME=/tmp/claude-0/s/998420149264/scratchpad/out-ma-l4/empty-home GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py
```
*Kết quả (4 dòng tổng):*
```
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

Chạy tương tự trên bản sao của commit cũ `d32e9de...`:
```bash
HOME=/tmp/claude-0/s/998420149264/scratchpad/out-ma-l4/empty-home GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 python3 ops/don_rac_test.py
```
*Kết quả (4 dòng tổng):*
```
[TU KIEM] vo_can_KeyError: mong TIN_DUNG_GIA, duoc HONG
[TU KIEM] chi_them_chu_thich: mong SONG_SOT, duoc HONG
TU KIEM PHAN HANG: DO (2 dot bien)
TONG: DO
```

**B. Quét biến thể môi trường khác (init.defaultBranch=main)**
Thử với biến thể `init.defaultBranch=main` trong file `GIT_CONFIG_GLOBAL` tạm cho commit `dade878...`:
```bash
HOME=/tmp/claude-0/s/998420149264/scratchpad/out-ma-l4/fake-config-home GIT_CONFIG_GLOBAL=/tmp/claude-0/s/998420149264/scratchpad/out-ma-l4/fake-config-home/.gitconfig python3 ops/don_rac_test.py
```
*Kết quả (4 dòng tổng):*
```
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
Chứng tỏ `ENV_GIT` đã che toàn diện khỏi môi trường cấu hình bên ngoài.

**C. So sánh khác biệt hành vi**
Lệnh `git diff d32e9de HEAD --stat ops/don_rac.py .claude/dev/packet_loop.py` trả về rỗng, chứng minh delta không làm đổi hành vi của các tệp logic thật của dự án.

**D. Trọn bộ trong môi trường thường**
Chạy full bộ test (môi trường bình thường có chứa sẵn danh tính):
```bash
python3 ops/don_rac_test.py
```
*Kết quả (4 dòng tổng):*
```
CA: 51/51 dat
DOT BIEN: 56/56 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```
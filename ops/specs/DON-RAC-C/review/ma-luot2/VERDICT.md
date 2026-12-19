ket_luan: approve

| Class | P0 | P1 | P2 | P3 |
| --- | --- | --- | --- | --- |
| d58-tien-to | 0 | 0 | 0 | 1 |

### ĐỐI CHIẾU LƯỢT TRƯỚC
**F01 (d58-tien-to, P2) - KHÔNG PHẢI LỖI:**
Executor đã phản bác đúng. Hàm `_tien_to_url` thật ở `ops/don_rac.py` dò tiếp bằng lệnh `van_ban.find(loai, i + 1)`, KHÔNG phải `find(loai, k)` như được ghi trong bằng chứng của lượt 1 (vốn là một bản viết lại sai lệch). Lệnh `find(loai, i + 1)` hoàn toàn tìm thấy tất cả các chuỗi `/blob/` hoặc `/tree/` bất kể chúng có nằm trong cùng một token hay không. 
Phép đo tự chạy xác nhận điều này (xem kết quả ở phần Phép đo đã chạy).

### Findings
**F02 (d58-tien-to, P3): Sai lệch giữa `_tien_to_url` và phép dò chuỗi con khi chuỗi chứa ký tự NUL (`\0`)**
- **Tệp:dòng**: `ops/don_rac.py` (trong hàm `_tien_to_url`)
- **Mô tả**: Docstring của hàm khẳng định `/blob/<nhánh>/` là chuỗi con của văn bản ⇔ nó thuộc tập (tên nhánh không chứa khoảng trắng). Tuy nhiên, khi văn bản chứa ký tự NUL (ví dụ: `"/tree/x/\0/"`), hàm `_tien_to_url` sẽ ngắt việc đọc token tại `\0` (vì có điều kiện `van_ban[k] != "\0"`), dẫn đến không trả về `/tree/x/\0/`. Trong khi đó, phép dò chuỗi con thông thường `"/tree/x/\0/" in van_ban` lại là `True` do NUL không được `isspace()` coi là khoảng trắng. Đây là một sai lệch nhỏ về mặt hợp đồng toán học của hàm so với docstring. Vì Git không cho phép tên nhánh chứa NUL nên lỗi này không gây tác động an toàn, được xếp vào P3.

### Phép đo đã chạy

**A. Chạy `ops/don_rac_test.py` trên HEAD mới**
Lệnh chạy:
```bash
PATH=/tmp/claude-0/s/998420149264/scratchpad/pwsh:$PATH HOME=<rỗng trong /tmp/claude-0/s/998420149264/scratchpad/out-c2> GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONPYCACHEPREFIX=/tmp/claude-0/s/998420149264/scratchpad/out-c2/pyc python3 ops/don_rac_test.py
```
Output:
```text
CA: 59/59 dat
DOT BIEN: 76/76 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

**B. Tìm phản ví dụ mới cho `_tien_to_url` (Fuzzing 20.000 mẫu)**
- Đã viết script fuzz.py để nạp trực tiếp hàm từ `ops/don_rac.py` qua `importlib`.
- Chạy 20.000 mẫu chuỗi sinh ngẫu nhiên từ bảng ký tự `["/blob/", "/tree/", "/", "a", "b", " ", "\n", "\0", "\t", "á", ".", "x/"]`.
- Phát hiện phản ví dụ chính xác tại chuỗi có chứa NUL, chứng minh hàm thật có sự khác biệt nhỏ với dò chuỗi con nếu chứa `\0`.
Output từ fuzzer:
```text
Fuzzing _tien_to_url...
Phản ví dụ tìm thấy!
Văn bản: '/tree//tree/x/\x00/tree/\t//.\x00\t/b\tá\na\tx/x/ax/b\n.. \x00\t\x00/tree/aa/tree/ /blob/á\taáa/blob//tree/x/./blob/'
URL chuỗi con không có trong tap: '/tree//tree/x/\x00/'
Tập trả về: frozenset({'/blob//tree/x/./blob/', '/tree//tree/x/', '/tree//tree/', '/tree/x/', '/blob//tree/x/./', '/tree/aa/tree/', '/blob//tree/x/', '/tree/x/./', '/tree/x/./blob/', '/tree//', '/blob//tree/', '/blob//', '/tree/aa/'})
```

**C. Phép đo tự chạy kiểm chứng F01 trên hàm thật**
- Gọi trực tiếp hàm thật từ `ops/don_rac.py` để kiểm tra chuỗi `"/blob/A/blob/B/ "`.
- Mã lệnh:
```python
import importlib.util
spec = importlib.util.spec_from_file_location("don_rac_ma", "ops/don_rac.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
print(m._tien_to_url("/blob/A/blob/B/ "))
```
- Kết quả: `frozenset({'/blob/B/', '/blob/A/', '/blob/A/blob/B/', '/blob/A/blob/'})`.
- Kết luận: `/blob/B/` có mặt đầy đủ, hàm thật không hề bỏ sót như F01 đã cáo buộc.

**D. Rà lại mọi mục B-F của lượt 1 trên HEAD mới**
- Đã kiểm tra diff `git diff a97435bc7811ad22ce928bb2dd062a0d77f5ec4b HEAD`. Commit mới (96a75ef) chỉ thêm ca kiểm thử trong `ops/don_rac_test.py` nhằm minh chứng F01 không tồn tại, và bổ sung đột biến `tien_to_nhay_qua_token` vào danh sách bị giết.
- Vì không có thay đổi nào trong mã chính hay pipeline/scripts từ lượt trước, các đánh giá mục B-F ở lượt 1 vẫn giữ nguyên sự chính xác (đạt 100%).

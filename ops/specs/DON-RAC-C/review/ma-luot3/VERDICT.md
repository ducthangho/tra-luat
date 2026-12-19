ket_luan: approve

| Lớp | P0 | P1 | P2 | P3 |
| --- | :-: | :-: | :-: | :-: |
| tong_loi_mo | 0 | 0 | 0 | 1 |
| docstring-nul | 0 | 0 | 0 | 1 |
| bash-tran-ngoai-danh-sach | 0 | 0 | 0 | 0 |

## ĐỐI CHIẾU LƯỢT TRƯỚC
F02 (`docstring-nul`): Vẫn P3, chưa vá (giữ nguyên).
Lỗi CI gate ĐỎ ở cổng cây thật của `ops/bash_nen.py` do ca `l02` trong `ops/don_rac_test.py` gọi `bash` trần đã được xếp vào lớp `bash-tran-ngoai-danh-sach`. Bản vá HEAD (`fae7161a42394452219157bb5d7611713ad18da2`) sử dụng `tim_bash()` thay thế. Lỗi CI này ĐÃ VÁ THẬT (đã kiểm chứng đo đạt DAT trên bộ quét cây thật và chạy pass don_rac_test.py).

## Findings
- F02 (docstring-nul): P3 (Chưa vá, giữ nguyên).

## Phép đo đã chạy
A. Lệnh tổng `don_rac_test.py`:
`PATH=/tmp/claude-0/s/998420149264/scratchpad/pwsh:$PATH HOME=/tmp/claude-0/s/998420149264/scratchpad/out-c3/home GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 PYTHONPYCACHEPREFIX=/tmp/claude-0/s/998420149264/scratchpad/out-c3/pyc python3 ops/don_rac_test.py`
Output:
```
CA: 59/59 dat
DOT BIEN: 76/76 bi giet dung ly do
TU KIEM PHAN HANG: DAT (2 dot bien)
TONG: DAT
```

B. Chạy bộ quét cổng cây thật:
`python3 -c "import sys;sys.path.insert(0,\"ops\");import bash_nen;from pathlib import Path;rc,d=bash_nen.quet(Path(\".\").resolve());print(rc,d[\"trang_thai\"],d[\"ngoai_danh_sach\"])"`
Output:
```
<unknown>:3816: SyntaxWarning: invalid escape sequence '\d'
<unknown>:3777: SyntaxWarning: invalid escape sequence '\s'
<unknown>:5920: SyntaxWarning: invalid escape sequence '\d'
<unknown>:2148: SyntaxWarning: invalid escape sequence '\s'
<unknown>:2148: SyntaxWarning: invalid escape sequence '\s'
0 DAT {}
```

C. Quét cả lớp (subprocess):
Các lời gọi `subprocess.run` trong `ops/don_rac.py` và `ops/don_rac_test.py` đều truyền biến hoặc danh sách lenh đã được xử lý bằng mảng (chẳng hạn `bash`, `pw`, `THAT` lấy từ Python env). Bản vá ở dòng 630 của `ops/don_rac_test.py` đã khắc phục chính xác điểm gọi `"bash" -c`. Cổng bộ quét cây thật (`ops/bash_nen.py`) chạy cũng cho kết quả từ điển `ngoai_danh_sach` là rỗng `{}`. Do đó, không có lời gọi `bash`, `sh`, hoặc `pwsh` trần nào bị sót hay không bị bộ quét bắt.

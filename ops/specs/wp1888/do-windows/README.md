# wp1888 r4: đo Windows tập trung trên DESKTOP-T9R33P2, 24-12-2026 (UTC)

Python 3.12.10. B = `9e72107b9b027d2e367b0bed6ae0238a442b4428`, T = `5636235547ec057f0f550f716bc9e6c7e919dcaf`, cây sạch trước khi đo.
Chủ kho miễn K6 và cho đo tập trung, nên không chạy `launcher_test.py` trọn vẹn.

| Phép đo | Lượt 1, 19:19–19:30Z | Lượt 2, 19:33–19:43Z |
|---|---|---|
| A4 ở B | 3/3 ném đúng `PermissionError` | 3/3 như lượt 1 |
| A4 ở T | 3/3 trả `(None, '')`, `returncode=1` | 3/3 như lượt 1 |
| `launcher_agy_test.py` ở B | nhật ký bị lượt 2 ghi đè | 19/19 · 78/78 |
| `launcher_agy_run_test.py` ở B | nhật ký bị lượt 2 ghi đè | 8/8 · 33/33 |
| `launcher_agy_api_test.py` ở B | **ĐỎ ở `t01`** | 9/9 · 22/22 |
| `launcher_agy_test.py` ở T | 19/19 · 82/82 | 19/19 · 82/82 |
| `launcher_agy_run_test.py` ở T | 8/8 · 33/33 | 8/8 · 33/33 |
| `launcher_agy_api_test.py` ở T | 9/9 · 22/22 | 9/9 · 22/22 |

- **Lượt 2 không chủ định.** Script chờ khoá không nhận ra lượt 1 đã phóng, nên phóng lại khi khoá trống. Vì vậy số lượt đo
  vượt suất của đặc tả (A4 6 lượt, A5 một cặp), và nhật ký lượt 1 mất phần đã nêu.
- **Ca đỏ ở B, lượt 1:** `LoiCa: t01: sai kq: {'trang_thai': 'KHONG_DO_DUOC', 'thong_diep': 'het han truoc khi goi wrapper', …, 'ma_thoat': 124}`.
  Không lặp ở lượt 2. Nguyên nhân chưa đo được. T xanh cả hai lượt và T không sửa đường mã ấy.
- Theo chữ của A5, lượt 1 là ĐỎ vì một bộ agy ở B không đạt; lượt 2 đạt. Báo cả hai, không lấy lượt 2 thay lượt 1.
- Nhật ký A4 của lượt 1 đọc qua phiên lúc 19:20Z rồi bị ghi đè; `luot-2.log` là nhật ký còn nguyên.

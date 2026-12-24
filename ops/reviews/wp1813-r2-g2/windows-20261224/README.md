# wp1813 r2/g2 · đo Windows trên DESKTOP-T9R33P2, 24-12-2026

- B `72a409fc6b83d89cae023f547bcf449ad2facd66`, C `3dd15c054cdddb586c47f106dfdb55b3ed4eb391`, T `fc1425011968a810058e96feb43af25a45d3cbce`; đặc tả sha256 `5e79e8ea0267b8811ded71218a3b6b920610a94468e9dddae4e41471d1e54aca`.
- Khoá máy giữ trong từng bước, nhả sau mỗi bước. Mọi bước rc 0, stderr 0 byte.

| Bước | Giờ (UTC) | Kết quả |
|---|---|---|
| a123 (A1, A2, A3, A7) | 09:05:25–09:33:54 | 140 lượt, đạt. r1252 và t62 qua 20/20 ở H và F; r927 bỏ qua 20/20 đúng lý do; 16/16 lượt đột biến bị bắt đúng ca đích; 4/4 đối chứng qua |
| timing (A6) | 10:18:03–10:18:58 | 9/9: between 124, masked 125, held 124, mỗi kiểu 3 lượt |
| a5 (A5), cặp thứ nhất và duy nhất | 10:24:08–11:11:13 | đạt, bảng dưới |

## A5

| Bộ | B | T |
|---|---|---|
| `launcher_test.py` | 486 ID: 375 qua, 111 bỏ qua, 0 đỏ | 491 ID: 380 qua, 111 bỏ qua, 0 đỏ |
| `launcher_agy_test.py` | 18/18 ca, 76/76 đột biến | 19/19 ca, 78/78 đột biến |
| `launcher_agy_run_test.py` | 8/8 ca, 33/33 đột biến | 8/8 ca, 33/33 đột biến |
| `launcher_agy_api_test.py` | 9/9 ca, 22/22 đột biến | 9/9 ca, 22/22 đột biến |

- T thêm đúng 5 ID, đều qua trên Windows và Linux; không ID nào mất, không ID nào đổi trạng thái hay đổi lý do.
- Linux trên đúng T (container phiên, 491 ID): 489 qua, 2 bỏ qua, 0 đỏ. Hai ID bỏ qua trên Linux đều qua trên Windows. Cả 111 ID bỏ qua trên Windows đều qua trên Linux. Từng ID: `bang-ID-bo-qua.md`.

## Giới hạn

- `skipped` không phải `passed`. M3(a) và K6 không xanh; 14 ID trong bảng là thiếu đồ gá Windows chứ không phải ca chỉ có trên POSIX.
- r1252, t62 và r927 không đỏ ở lượt B này, nên A5 không tự chứng minh bản vá chữa lỗi. Bằng chứng ấy nằm ở a123 và các đột biến.
- Trong a5, WSL bật lúc 10:56:38Z, commit trống tụt có lúc còn 2,05 GB (`out/tai-nguyen.csv`). Chưa biết ai bật. Ngưỡng 4 GB chỉ là điều kiện vào; lượt đo không đứt, nhật ký đủ.
- Bản đăng thay tên tài khoản Windows bằng `<user>`. Băm bản gốc ở `SHA256-ban-goc.txt`; băm mọi tệp trong `out` ở `SHA256-out-goc.txt`. Hồ sơ từng lượt của a123 còn trên máy, chưa đăng.
- `kiem-merge.txt`: rc 12, thiếu K3 và K6. K5 chưa được xét vì phụ thuộc K3; hai P3 mở là F-11 và F-12.

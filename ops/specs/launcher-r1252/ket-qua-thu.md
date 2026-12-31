# Kết quả chạy thử trên máy cloud, 31-12-2026, khoảng 16:54Z

Linux, Python 3.13.18 (CI Ubuntu dùng 3.11). Chỉ chạy ba đột biến có ca đích `r1252_ngat_khi_chup`, bằng chính `chay_dot_bien()` của `launcher_test.py` sau khi lọc `DOT_BIEN`.

| Cây | r1252_bo_xu_ly_ngat_truoc | r1252_bo_xu_ly_ngat_sau | r1252_thu_hep_vung_ngat | ca nền 5 lần |
|---|---|---|---|---|
| f2745ad6 (trước #2198) | OK giet 1/1 | OK giet 1/1 | OK giet 1/1 | không chạy |
| c1a01883 (master) | SAI giet 0/1 | OK giet 1/1 | OK giet 1/1 | 5/5 qua |
| c1a01883 + ban-thu.patch | OK giet 1/1 | OK giet 1/1 | OK giet 1/1 | 5/5 qua |

Reviewer lượt 1 chạy lại độc lập trên Python 3.11 và 3.13: cùng kết quả ở cả ba cây; ca sau vá 20/20 trên mỗi bản Python; ép `_la_posix()` trả False trên Linux thì ca vẫn qua và ba đột biến vẫn bị giết (mô phỏng, không phải Windows thật).

Chưa chạy: trọn bộ ca, trọn bộ đột biến sau vá, Windows sau vá.

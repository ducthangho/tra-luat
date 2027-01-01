ket_luan: approve

# Verdict đặc tả `dot-bien-theo-ham` r3, lượt 3

- Đặc tả: `23c9e7242141c57cc659b70a58da782b977017478344982cbc5c4d5a08328558`
- Bản vá: `57b1598e07d13b032666882b0bf0c235fa80c126b1bbdd2c52c02adaef2da7e7`, khớp `ban_ma_sha256` và bằng từng byte `git diff d1e2a19 1373a89`.
- Reviewer: phiên mới, không phải người soạn. Mọi phép sửa thử chạy trên bản sao riêng, đã xoá. Linux.
- Mở: 0 P0, 0 P1, 0 P2, **4 P3**. F11, F12, F13 đã vá thật; F14, F15 vá chưa hết nên mang sang cùng id; F16, F17 là mới.

Cách đo: sửa thật một chỗ, nạp bảng thật của bộ, gọi `loc()` với SHA gốc là HEAD, xem mục nào được chọn; thêm kho git mẫu cho các dạng bốn bộ chưa có.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F11 | ĐÃ VÁ THẬT | Bỏ `ragy_env_khoa` khỏi `CA` của `agy_route_test.py`, giữ `def`: chạy đủ 95/95 (lượt 2: 0/95). Thêm `CA["a115_moi"] = lambda: None` vào `gate_output`: đủ 247/247 và 2/2 tự kiểm. `CA.pop(...)` ở `land_evidence_nguon`: đủ 145/145. Đột biến `bo_cau_ca` chết |
| F12 | ĐÃ VÁ THẬT | Thêm một câu vào từng hàm của tệp đích, số mục trung bình: `land_evidence_nguon` 8,0 trên 145 (lượt 2: 105,6); `agy_route` 2,1 trên 95 (40,4); `gate_output` 10,6 trên 247 (24,6); `don_rac` 5,7 trên 342 (33,2). Sửa `MA_TRAN` không còn kéo đủ (165/247, 138/145). Đột biến `cau_main_noi_canh` chết |
| F13 | ĐÃ VÁ THẬT | Kho mẫu, đủ sáu đường: (1) đổi biểu thức sinh, đổi hằng nó dùng: chọn; (2) đổi thứ tự `K=1; X=K+1; K=2`: chạy đủ; (3) giá trị thành hàm cùng tên: chọn; (4) hàm trong `try`, tên nhập trong `if`: chọn cả hai; (5) thuộc tính lớp, cả dạng có chú kiểu: chọn; (6) thêm và bỏ `from __future__`: chạy đủ |
| F14 | VÁ HỜ | Lặp lại 9 đột biến làm sót: 6 chết, **3 vẫn sống** qua đủ 11 ca (chi tiết ở dưới). 5 đột biến phần sổ nay chết cả 5 (29/29 trong `dot_bien_chon_bo`) |
| F15 | VÁ HỜ | `ket-qua-thu.md` đã là bản r3. Mốc cuối của mô phỏng đã đúng d1e2a19, nhưng mốc đầu và nhãn của bảng lịch sử vẫn lệch phép đo (chi tiết ở dưới) |

## Finding còn mở, đều P3 (F14, F15 mang sang; F16, F17 mới)

### F16 · P3 · `sot-dot-bien-dung-luat` · bảy dạng còn sót trên kho mẫu, bốn bộ thật không vướng
`loc()` chọn 0 mục khi:
1. xoá hay đổi tên một phương thức, thuộc tính đè của lớp con mà ca chỉ nhận qua tham số: cạnh tên thuộc tính chỉ lấy từ bản mới, nên lớp vừa sửa không còn được với tới. Trái chữ "bị xoá" ở M1.2;
2. `if __name__ != "__main__": V = e()`, hoặc nhánh `else` của câu ấy: mã bỏ qua mọi `if` có chữ `__name__` trong điều kiện, rộng hơn câu cuối M2 chỉ nói `== "__main__"`;
3. câu biến đổi lại bảng, ví dụ `DOT_BIEN = tuple((a, t, x, y + "z", c) for ... in DOT_BIEN)`: đổi câu ấy đổi mọi hàng, nhưng hàng khai trực tiếp vẫn được coi là không đổi;
4. thuộc tính khai trong `if` bên trong thân lớp; `K.H = 1` viết ngoài lớp; trường của `namedtuple`; câu gán chuyển qua một `def` khai hai lần.

Vì sao P3: đã quét bảng, câu `if` và mọi lớp của bốn bộ. Không bộ nào có lớp con đè nhau, câu biến đổi bảng, hay `if __name__` khác `== "__main__"`. Trên bộ thật, xoá `Kho.doc` chọn 311 thay vì 331 và xoá `Cong.__init__` chọn 15 thay vì 54, nhưng khi ấy ca gọi chúng gãy ngay ở ca nền.
Gợi ý cho gói sau: (1) lấy hợp `toi` của bản mới và bản cũ; (2) chỉ bỏ qua đúng `== "__main__"` và không có `else`; (3) câu dùng lại tên bảng mà đổi thì chạy đủ; (4) khai thêm vào mục 7 điểm 3.

### F14 · P3 · `ca-co-mat-khong-do` · còn đột biến làm sót mà 11 ca không thấy
- Ba cái của lượt 2: `canh` ghi đè thay vì gộp; giá trị chỉ được gán trong `if`/`for`; hai hàng trùng tên chỉ giữ hàng sau. Cả ba đã chứng minh trên kho mẫu: bản gốc chọn, bản đột biến không.
- 27 đột biến mới. `chon_dot_bien.py`: 22, chết 3, sống 19. Trong 19 có 8 chứng minh được là làm sót: câu `CA` bị xoá hẳn mà vẫn chọn; thứ tự chỉ xét `Assign`; thứ tự bỏ câu không gắn tên; câu `if __name__` ra khỏi `vo_danh`; thuộc tính lớp có chú kiểu; hàm bị xoá mà nơi gọi còn nguyên; giá trị bắc cầu quá một chặng; `import x as y` bên trong `if`. 11 cái kia tương đương, chỉ chạy thừa, hoặc tôi chưa dựng được ca sót.
- Phần sổ: 5, chết 3, sống 2: mẫu agy không đòi chữ `khong bi cham`; mẫu chọn cho dòng lạ chen giữa `CA:` và `DOT BIEN CHON:`. Cả hai vẫn bị rc của bộ và cặp số bằng nhau chặn.
- Mã hiện tại đúng ở mọi chỗ này; thiếu là thiếu chốt cho lần sửa sau.

### F15 · P3 · `loi-khai-rong-hon-phep-do` · nhãn cửa sổ ở mục 6
- Bảng ghi "tới d1e2a19" nhưng số là của a1d97f0f3, thiếu chính merge d1e2a19 (chạm `ops/land/`, kéo hai bộ). Tính lại trọn bằng script riêng: `gate_output` 62 merge, 14.157 → 3.893 (đặc tả: 61, 13.910); `land_evidence_nguon` 46, 6.670 → 2.176 (đặc tả: 45, 6.525). `don_rac` 54, 8.706 → 2.586 và `agy_route` 15, 1.221 → 1.065 khớp. Cột "Sau" đúng cả bốn, không merge nào khác lệch.
- Mô phỏng "179 merge từ 01-12-2026" thật ra bắt đầu khoảng 18:25 giờ UTC ngày ấy, vì `git log --since=2026-12-01` lấy giờ hiện tại. Từ 0 giờ: 182 merge, 106 có bộ chạy, 40,8 → 6,9; 31,7 → 19,4; 35 → 61. Kết luận không đổi.
- Không cần sửa đặc tả vì việc này: ghi đính chính vào `ket-qua-thu.md` là đủ.

### F17 · P3 · `chon-thua` · hai thay đổi vô hại vẫn kéo nhiều
- Đổi chỗ hai dòng `import` cạnh nhau: chạy đủ ở cả bốn bộ, với lý do "câu gán đổi thứ tự". M2 chỉ nói câu gán; mã xét mọi câu không phải hàm, lớp. Lịch sử tháng 12 không merge nào vướng.
- Bỏ một hàng khai ở `gate_output` chọn 48 mục, vì hàng cũ bị tính vào câu sinh.
- Thêm một ca vào `agy_route_test.py` luôn chạy đủ 95 mục (2 trong 15 merge). M2 đã khai; trọn bộ ấy khoảng 190 giây nên giá nhỏ. Ba bộ kia dùng `@ca`: thêm một ca không kéo gì (riêng `gate_output` 32 mục có ca `lambda`, như trước).

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `sot-dot-bien-dung-luat` | F16 | mở | P3 |
| `ca-co-mat-khong-do` | F14 | mở | P3 |
| `loi-khai-rong-hon-phep-do` | F15 | mở | P3 |
| `chon-thua` | F17 | mở | P3 |
| `chot-cu-bi-noi` | | đóng | |

Ba lớp đầu có mặt ở cả ba lượt. Lượt này `approve` nên theo `ADR-0069` Q4 mục 1 không tính là một lần xuất hiện: mỗi lớp vẫn ở hai lần. Nhưng lượt review mã nào không `approve` mà gặp lại một lớp ấy thì là lần thứ ba, phải ghi sổ `xet_lai_cach_lam`. r3 cũng là bản đặc tả thứ ba, hết trần `ADR-0069` Q2: nên đưa bốn P3 này sang gói sau (cùng lúc áp cho các bộ còn lại), đừng mở r4.

## Đã thử và không thấy lỗi

- Đối chứng độc lập bằng so chữ, bắc cầu. Tệp đích, sửa từng hàm và giá trị: `don_rac` 67, `gate_output` 38, `land_evidence_nguon` 35, `agy_route` 67 chỗ, không sót mục nào. Tệp bộ: `agy_route_test` đủ 47 chỗ, `land_evidence_nguon_test` đủ 130 chỗ (bỏ cạnh qua chuỗi trong `MA_TRAN`, đã khai ở mục 7 điểm 3), `gate_output` 37 chỗ (một phần năm), `don_rac_test` 20 chỗ (một phần chín). Chỉ lệch 3 mục, đều do thước của tôi bắt chữ trong chuỗi và lời mô tả.
- Bỏ cạnh của câu `if __name__` không làm mất phần khung nào của ba bộ; ở `agy_route_test` chỉ `MODUN_GOC` và `CHI_POSIX` từ chạy đủ thành 0 mục, đúng luật "`main` chỉ xét chính nó".
- Thêm import mới, hằng mới, hàm mới không ai dùng: 0 mục ở mọi tệp (trừ 32 mục `lambda` nói trên).
- A1 11/11 và 58/58; A2 28 ca đạt, 29 đột biến và bản nền đúng tập, `loi_phu_thuoc()` rỗng; A6 `doctrine-scan` sạch, `doc-claims-check` bằng nền. numstat 8 tệp, +735, −24, khớp mục 3 và `nang_tran`; `git diff --check` sạch.
- Chạy thật qua `chay_moi` của sổ, chế độ `chon`, sửa `_kiem_doi_so_exec`: `23/23 ca QUA · 1/1 dot bien GIET, bo qua 94`, sổ nhận ĐẠT, khoảng 19 giây. Chế độ đủ gỡ biến, bộ chạy trọn.
- Các số lẻ ở mục 6 và `ket-qua-thu.md` đúng: `main` của `don_rac.py` 6/342 và 4 mục tự kiểm, `_kiem_doi_so_exec` 1/95, `ragy_env_khoa` 8/95, chú thích cạnh neo tự kiểm 0/145 và 1/2.
- Mục 7 nêu đủ hệ quả lớn và đúng mức; chỗ nên thêm chỉ là F16.

## Chưa đo được

- A3 trọn vẹn và A4 của `don_rac_test`, `gate_output` trên r3: `ket-qua-thu.md` ghi đang chờ. Hai tiêu chí này theo mục 5 phải xong trước review; approve này không thay chúng. Phải có kết quả đạt trước khi trình duyệt băm. A5 trên r3 chờ trước lease, đúng như đặc tả.
- Đối chứng so chữ cho phần còn lại của `gate_output_doi_chieu_test.py` và `don_rac_test.py`.
- Windows, runner thật, A7 tới A9. Thời lượng ca nền ở mục 1.

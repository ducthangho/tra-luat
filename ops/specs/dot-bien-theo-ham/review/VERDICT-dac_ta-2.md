ket_luan: changes_requested

# Verdict đặc tả `dot-bien-theo-ham` r2, lượt 2

- Đặc tả: `018b081a55b5295572412959c1e254b769e58a4b1be79c3fa6602684ccd6a026`
- Bản vá: `8d5f7cdd92e9e99897752c80236270979444198142f6cab99af23e40b9c62863`, khớp `ban_ma_sha256`, và bằng từng byte `git diff a1d97f0f3 217c7d9`.
- Reviewer: phiên mới, không phải người soạn. Mọi phép sửa thử chạy trên bản sao riêng, đã xoá. Linux.
- Mở: 0 P0, 0 P1, **1 P2**, 4 P3. Mười finding lượt 1 đều đã vá thật.

Cách đo: sửa thật một chỗ, nạp bảng thật của bộ, gọi `loc()` với SHA gốc là HEAD, xem mục nào được chọn; thêm kho git mẫu cho các ca bốn bộ chưa có.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | `agy_route_test.py`: sửa `Ban.env`, `Ban.chay`, `Ban._gom_pid`, `usage_json`, `AGY_GIA` đều chạy đủ 95/95 (lượt 1: 0/95). `gate_output` sửa `tam_rieng`: 247/247 (lượt 1: 42) |
| F02 | ĐÃ VÁ THẬT | Xoá từng dòng giữa của mọi hàng khai nhiều dòng mà vẫn đủ phần tử: đúng 3 hàng cũ (`L7_goc_list_mo_goi`, `mB8_L8_truoc_chot_cutover`, `N18_usage_truoc_models`), cả 3 nay được chọn, mỗi lần đúng 1 mục |
| F03 | ĐÃ VÁ THẬT | Bảng rỗng: cả bốn bộ rc 1, sổ từ chối ở chế độ `chon` lẫn chế độ đủ. Dòng `0/0 ... bo qua 0` với rc 0 cũng bị từ chối; `TONG: DO` rồi tới khối chọn bị từ chối (ca `chon-bang-rong-la-do`) |
| F04 | ĐÃ VÁ THẬT | Thêm chú thích cạnh `THU_MUC = "ops/land"`: mục tự kiểm được chọn (1/2); nhật ký `--chay` của người soạn cho bộ `land_evidence_nguon` ĐỎ đúng ở đó |
| F05 | ĐÃ VÁ THẬT | A1 chạy lại 11/11 ca, 44/44 đột biến. Các luật lượt 1 nêu (lớp, đủ tên `KHUNG`, neo bắc hai đơn vị, neo ngoài đơn vị, tên thuộc tính, tên bị xoá, phần sinh, `TU_KIEM`, mẫu agy) nay đều có đột biến chết. Bỏ `DB` khỏi `BANG` còn sống nhưng trên bộ thật rơi về chạy đủ, không sót. Phần thiếu mới ở F14 |
| F06 | ĐÃ VÁ THẬT | Kho mẫu: vòng `for` ghi bảng, `V = e()`, hằng `MOI` dùng trong hàng khai đều được chọn; đột biến gỡ từng đường đều chết |
| F07 | ĐÃ VÁ THẬT | `color.ui=always` và thuộc tính `-diff`: sửa `token_nguon` vẫn chọn 104/145, y như khi không đặt. Mã không còn đọc diff |
| F08 | ĐÃ VÁ THẬT | Bảng thật 342, 247, 145, 95. Tính lại trọn mục 6 bằng script riêng trên cả bốn bộ: 8.706→2.675, 13.910→3.973, 6.525→2.176, 1.221→1.010, không merge nào lệch. A3 không còn đòi `TỔNG: ĐẠT` |
| F09 | ĐÃ VÁ THẬT | Mục 7 điểm 2, 4, 5 nay nêu đủ ba hệ quả. Sửa `ops/lease_publish.py` cho 0/342, đúng như đã khai |
| F10 | ĐÃ VÁ THẬT | `lap_lich(None, {"ops/don_rac.py"})`: 30 bộ chạy, không bộ nào `chon` |

## Finding mới

### F11 · P2 · `chot-cu-bi-noi` · gỡ một ca khỏi danh sách `CA` của `agy_route_test.py` thì PR xanh
- Chỗ: `ops/chon_dot_bien.py`, `BANG` có `CA` nên câu `CA = [...]` không vào `in_`, cũng không vào phép so hàng; `agy_route_test.py` `main()` chỉ kiểm `dich not in ten_ca` trên các mục được chọn.
- Đo đầu tới cuối: bỏ `ragy_env_khoa` khỏi `CA`, giữ nguyên `def` và các hàng khai trỏ tới nó. Lượt chọn in `22/22 ca QUA · 0/0 dot bien GIET, bo qua 95 khong bi cham`, rc 0, sổ nhận là ĐẠT. Chạy các đột biến của ca ấy như trước gói này: `ca dich ragy_env_khoa khong co`, 0/8, rc 1.
- Vì sao P2: đây là chốt cũ duy nhất bắt được việc bỏ đăng ký một ca (ví dụ tạm bỏ khi gỡ lỗi rồi quên), và `ragy_env_khoa` là ca canh khoá lọt sang agy. Trái M1.2 ("ca đích ... bị xoá"). Mục 7 điểm 3 chỉ nói quan hệ gọi hàm qua bảng khai, không nói việc này.
- Quét lớp: ba bộ kia đăng ký bằng `@ca` nên gỡ là hàm đổi, mục được chọn. Nhưng thêm `CA["a115_moi"] = lambda: None` vào `gate_output_doi_chieu_test.py` thì mục đích `a115` không được chọn, trong khi `chay_dot_bien` của nó đòi tiền tố khớp đúng một ca và sẽ báo HỎNG.
- Gợi ý: câu nào khai hay ghi vào `CA` mà đổi thì `KhongDo` (chạy đủ). Với bốn bộ, câu ấy hiếm khi đổi. Kèm một ca và một đột biến.

### F12 · P3 · `chon-thua` · câu `if __name__ == "__main__"` kéo gần như mọi thứ vào phần bị chạm
- Chỗ: `Ban.__init__`, nhánh câu không khai tên: mọi tên trong câu được nối vào nhau, nên `sys`, `__name__`, `SystemExit` với tới `main` và toàn bộ những gì `main` gọi.
- Hai hệ quả, đều theo chiều chạy thừa, không sót:
  - Tệp đích: sửa một hàm mà `main` với tới thì mọi đơn vị có `type(e).__name__` hay `sys` bị coi là chạm. Số đột biến trung bình khi sửa lần lượt từng hàm, trước rồi sau khi bỏ câu ấy: `land_evidence_nguon` **105,6 → 8,5** trên 145 (đủ 15 hàm); `agy_route` **40,4 → 5,0** trên 95 (31/40 hàm); `gate_output` 24,6 → 11,1 trên 247 (đủ 20 hàm); `don_rac` 33,2 → 7,2 trên 342 (19/51 hàm).
  - Tệp bộ: khung với tới `main` qua `chay_con > sys > main`, nên sửa thứ chỉ `main` dùng (`MA_TRAN`, `ID_TEP`) cũng chạy đủ. Trái M2 ("`main`" chỉ xét chính nó) và trái chính đột biến `main_cung_bac_cau`, vốn chết trên tệp mẫu vì tệp mẫu không có câu `if __name__`.
- Trên lịch sử thì lợi ít: 1.010 → 973, 3.973 → 3.889, 2.675 → 2.586, 2.176 không đổi, vì mã đích của bốn bộ ít bị sửa trong tháng 12. Con số ở mục 6 vẫn đúng. Nhưng đúng loại PR sửa một hàm của các tệp này thì gói đang bỏ phí phần lớn lợi ích.
- Gợi ý: không nối cạnh cho câu `if __name__ == "__main__"` (vẫn giữ nó trong `vo_danh`), thêm câu ấy vào tệp mẫu.

### F13 · P3 · `sot-dot-bien-dung-luat` · sáu đường còn sót, hiện bốn bộ chưa vướng
Đo trên kho mẫu, `loc()` đều chọn 0 mục:
1. mục sinh bằng vòng lặp mà bộ dữ liệu trong vòng mang sẵn tên mục, ví dụ `tuple((a, "...", b + "1", "t1") for a, b in (("m", "..."),))`: đổi biểu thức sinh hay hằng nó dùng thì không chạy, trái câu cuối M1.3;
2. đổi thứ tự câu mức mô-đun làm giá trị khác đi (`K=1; X=K+1; K=2`);
3. giá trị bị thay bằng hàm cùng tên (vế `- self.ban.ham`);
4. hàm hay tên nhập khai bên trong `if`/`try` mức mô-đun: không có cạnh, nên ca gọi nó không với tới thứ nó dùng;
5. thuộc tính (không phải phương thức) của lớp mà ca chỉ nhận qua tham số;
6. thêm hay bỏ `from __future__ import annotations`.

Quét bảng thật và tệp đích của bốn bộ: không gặp dạng nào ở chỗ có đột biến neo. Gợi ý: (1) chỉ coi là hàng khai khi nó là phần tử trực tiếp của bảng; (3) và (4) sửa một dòng; còn lại sửa cùng hoặc khai ở mục 7 điểm 3.

### F14 · P3 · `ca-co-mat-khong-do` · 14 đột biến tự bịa còn sống mà không tương đương
- `chon_dot_bien.py`, 37 đột biến mới chạy trọn 11 ca: 13 chết, 24 sống. Trong 24, có 9 đã chứng minh trên kho mẫu là làm **sót** mục mà bản gốc chọn đúng: `in_` chỉ giữ lần khai cuối; `canh` ghi đè thay vì gộp; hai lớp cùng tên phương thức; giá trị chỉ được gán trong `if`/`for`; hàng khai không bắc cầu; câu sinh không bắc cầu; bỏ một câu không gắn tên mà không chạy đủ; `import x as y` lấy `x`; hai hàng trùng tên. 15 cái kia tương đương, chạy thừa, làm bộ đỏ, hoặc chưa chứng minh được là sót.
- Phần sổ, 11 đột biến hợp lệ: 6 chết, 5 sống: mẫu chọn không đòi dòng `TU KIEM`; không đòi `TONG: DAT`; mẫu agy không đòi đủ ca; diff rỗng vẫn vào chế độ `chon`; bỏ `land_evidence_nguon_test` khỏi `MAU_CHON` (an toàn, chỉ mất tác dụng). Năm cái này còn rc của bộ chặn phía trước.
- Bốn nơi gọi `loc()` vẫn chưa có ca tự động.
- Lớp này không chặn vì mã hiện tại đúng ở cả 14 chỗ; thiếu là thiếu chốt cho lần sửa sau.

### F15 · P3 · `loi-khai-rong-hon-phep-do` · cửa sổ của phép mô phỏng khác cửa sổ đã ghi
- Mục 6 mô phỏng tới `c1a018839`, không phải a1d97f0f3 như bảng ngay trên. Chạy lại đúng lệnh: 176 merge, 101 có bộ chạy, 40,8 → 6,9, 32,1 → 19,6, 33 → 58: khớp. Chạy tới a1d97f0f3: 181 và 105, 40,8 → 7,2, 31,9 → 19,6, 34 → 60. Kết luận không đổi.
- `ket-qua-thu.md` lúc tôi đóng verdict (18:14 UTC) vẫn là bản r1 (25 đột biến, 19 đột biến sổ, 328 mục), nên chưa đỡ được A1 tới A6 của r2. Phải cập nhật trước khi trình duyệt băm.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `chot-cu-bi-noi` | F11 | mở | P2 |
| `sot-dot-bien-dung-luat` | F13 | mở | P3 |
| `ca-co-mat-khong-do` | F14 | mở | P3 |
| `loi-khai-rong-hon-phep-do` | F15 | mở | P3 |
| `chon-thua` | F12 | mở | P3 |
| `tu-kiem-nghi-sai-luc` | | đóng | |
| `khong-do-duoc-thanh-bo-qua` | | đóng | |
| `he-qua-khai-thieu` | | đóng | |
| `pham-vi-che-do-lech` | | đóng | |

Bốn lớp đầu đã có mặt ở hai lượt. Theo `ADR-0068`, lượt thứ ba còn gặp thì phải dừng vá và xét lại cách làm.

## Đã thử và không thấy lỗi

- Đối chứng độc lập bằng so chữ: sửa 73 hằng của tệp đích và 93 hàm của bốn bộ, đòi mọi mục mà ca đích với tới theo tên. Chỉ lệch ở đường đi qua bảng `MA_TRAN` và chuỗi, tức các ca WAVE C vốn luôn chạy trọn và điều mục 7 điểm 3 đã khai.
- Hàm khai hai lần, hàm lồng, lớp lồng, `import *`, import tương đối, `AnnAssign`, `match`, phương thức trùng tên hàm, giá trị bị xoá, hằng khác kiểu: chọn đúng hoặc chạy đủ. Tệp có BOM luôn chạy đủ. Neo rỗng thì chạy; neo bắt đầu hay kết thúc bằng xuống dòng: đúng.
- Giá trị ghi từ trong hàm (`global`) không được theo; đó là quan hệ hàm A, hàm B mà mục 7 điểm 2 đã khai. Trong tệp đích chỉ có `_CWD_CHAY` ở `agy_route.py` và các biến giao dịch ở `packet_loop.py`, `ci_dang_ky_test.py`.
- 32 mục của `gate_output` có ca đăng ký bằng `lambda` đều chạy khi tệp bộ đổi. `def` tìm được khớp ca thật ở mọi mục còn lại của bốn bộ.
- A2 chạy lại: 26 ca đạt, 24 đột biến và bản nền đúng tập, `loi_phu_thuoc()` rỗng. `doctrine-scan` sạch. numstat 8 tệp, +614, −24 khớp mục 3 và `nang_tran`. Con số 69% ở mục 1 tính lại ra 68,8%.
- Đọc nhật ký của người soạn, không chạy lại: A3 đúng như đặc tả (`agy_route` 40/40, bỏ qua 55; `land_evidence_nguon` đỏ vì mục tự kiểm); A5 2373/2374, chỉ `p651-M4-yaml-tho-goc` lọt.

## Chưa đo được

- A4 của `don_rac_test` trên r2 (không được chạy trọn). `doc-claims-check` của A6.
- Windows, runner thật, A7 tới A9.
- Thời lượng ca nền 330, 120, 105, 16 giây ở mục 1: chỉ thấy cùng cỡ với nhật ký của người soạn.

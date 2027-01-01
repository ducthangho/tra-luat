ket_luan: changes_requested

# Verdict đặc tả `dot-bien-theo-ham` r1, lượt 1

- Đặc tả: `0d1f3d2554438f41e88c09a23e2faf47c1941654961612b21c58cdc4fe3e0f0c`
- Bản vá: `e4475723c785b5c70fa7fb952fa273b1146890347b8163d5adcefb62c6e4ad08`, khớp `ban_ma_sha256`, và bằng đúng `git diff a1d97f0f3 98439d9`.
- Reviewer: phiên mới, chỉ đọc hai cây được giao; mọi phép sửa thử chạy trên bản sao riêng (đã xoá). Linux, Python 3.13.
- Mở: 2 P1, 3 P2, 5 P3.

Cách đo chung: sửa thật một chỗ trên bản sao, nạp bảng thật của bộ, gọi `loc()` với SHA gốc là HEAD, xem mục nào được chọn.

## Finding

### F01 · P1 · `sot-dot-bien-dung-luat` · sửa giàn thử `Ban` của `agy_route_test.py` thì 0/95 đột biến chạy
- Chỗ: `ops/chon_dot_bien.py`, `Ban.don_vi`/`toi()` và `KHUNG`; `agy_route_test.py` lớp `Ban`, `chay_ca`.
- Trái M1.2 ("hàm trong tệp bộ mà ca ấy gọi tới, theo tên") và ý M2 (khung). Mọi ca nhận `b` rồi gọi `b.env()`, `b.chay()`, `b.usage()`. `don_vi` chỉ ghi tên lớp `Ban`, không ghi tên phương thức; người duy nhất nhắc tên `Ban` là `chay_ca`. `KHUNG` chỉ xét chính năm hàm, không xét thứ chúng gọi tới.
- Đo `loc()`: sửa `Ban.env`, `Ban.chay` (bỏ timeout), `AGY_GIA` (agy giả), `usage_json`: cả bốn lần **0/95**.
- Đo đầu tới cuối: thêm vào `Ban._gom_pid` một vòng xoá trường `cam`. Lượt chọn in `23/23 ca QUA · 0/0 dot bien GIET, bo qua 95`, rc 0. Chạy tám đột biến của `ragy_env_khoa` trên cùng cây: **6/8 sống** (nền 8/8 bị giết), gồm `A2_khoa_goc_vao_agy`, `P0_endpoint_vao_agy`.
- Không hiếm: 7 merge sửa tệp bộ này sau khi nó ra đời, 4 merge chạm `Ban` hay hằng nó dùng, 3 trong đó không chạm `KHUNG`.
- Quét lớp: `don_rac_test` sửa `Kho` hay `GH_GIA` chọn 311/342 (đúng, vì ca gọi `kho()`). `gate_output_doi_chieu_test` sửa `tam_rieng`, thứ `chay_ca` bọc quanh mọi ca, chỉ chọn 42/247. `land_evidence_nguon_test` không thấy.
- Gợi ý: (a) chạy đủ khi `bo.ban.toi(KHUNG có trong tệp) & bo.don_vi` khác rỗng; (b) đưa tên phương thức của lớp vào đồ thị, trỏ về lớp. Thêm ca có lớp giàn mà ca đích chỉ nhận qua tham số.

### F02 · P1 · `sot-dot-bien-dung-luat` · xoá thuần một dòng trong hàng khai đột biến thì hàng ấy bị bỏ qua
- Chỗ: `loc()`, vế `dong_muc[ten] & bo.dong`; `TepDoi.dong` chỉ chứa dòng thêm. Dòng xoá (`+c,0`) nằm ở biến cục bộ `xoa`, không vào phép so.
- Trái M1.3: hàng vừa sửa phải chạy.
- Đo: mọi hàng nhiều dòng mà bỏ một dòng giữa vẫn đủ phần tử, có 3 hàng, **cả 3 bị bỏ qua**: `L7_goc_list_mo_goi` (dòng 1422) và `mB8_L8_truoc_chot_cutover` (dòng 1470) của `land_evidence_nguon_test.py`, `N18_usage_truoc_models` (dòng 808) của `agy_route_test.py`. Nội dung thay thế đã khác, lượt chọn 0 đột biến.
- Gợi ý: so hàng theo tên giữa bản cũ và bản mới (`ast.dump` của phần tử), không so theo dòng thêm. Cách này phủ luôn phần sinh bằng vòng lặp.

### F03 · P2 · `chot-cu-bi-noi` · bảng đột biến rỗng nay qua được ở hai bộ
- Chỗ: `gate_output_doi_chieu_test.py` (vế `or bo_qua is not None`), `agy_route_test.py` (dòng return), `MAU_CHON` (nhận `0/0` kèm `bo qua 0`).
- Đo: thay cả bảng `DB` bằng `[]`, chạy thật với biến: `23/23 ca QUA · 0/0 dot bien GIET, bo qua 0 khong bi cham`, rc 0; `chay_moi` ở chế độ `chon` nhận là ĐẠT. Dòng tương ứng của bộ `gate_output` cũng được nhận. Ở chế độ đủ cả hai đều ĐỎ như trước. `don_rac_test` và `land_evidence_nguon_test` còn giữ `len(DOT_BIEN) > 0`.
- Cùng lớp: `_DONG_CHON` bỏ vế cấm `^(TONG|TU KIEM PHAN HANG): DO` mà mẫu đủ có. Bản in có `TONG: DO` của WAVE C rồi tới khối chọn, rc 0: chế độ `chon` nhận, chế độ đủ từ chối.
- Gợi ý: gate giữ `len(DOT_BIEN) > 0`, agy thêm `len(DB) > 0`; `MAU_CHON` đòi tổng chạy cộng bỏ qua khác 0 và giữ vế cấm.

### F04 · P2 · `tu-kiem-nghi-sai-luc` · sửa `TU_KIEM` hay neo của nó thì tự kiểm không chạy, rồi lượt tuần đỏ
- Chỗ: ba bộ `ops/*`, vế `TU_KIEM if bo_qua is None else ()`; `BANG` có `TU_KIEM`; M3.
- Đo: sửa `TU_KIEM` của `don_rac_test` và `land_evidence_nguon_test`: 0 mục, tự kiểm nghỉ, dòng in vẫn là `BO QUA (khung khong doi)`.
- Neo của `TU_KIEM` nằm trong mã đích. Thêm một chú thích cuối dòng `THU_MUC = "ops/land"` ở `land_evidence_nguon.py`: lượt chọn không chạy tự kiểm, còn hàm tự kiểm thật cho `chi_them_chu_thich mong SONG_SOT duoc HONG`. Trước gói này PR ấy đỏ ngay. Sau gói này PR xanh, và `ci-dot-bien-du.yml` trên `master` đỏ vào Chủ nhật dù không lỗi hành vi nào. Mục 7 không nêu.
- Gợi ý: cho `TU_KIEM` qua cùng phép chọn (hàng, ca đích, neo); hoặc rẻ hơn, chạy cả `TU_KIEM` khi neo của nó không còn đúng một chỗ hay câu `TU_KIEM` đổi.

### F05 · P2 · `ca-co-mat-khong-do` · 25/25 đột biến của A1 không phủ nhiều luật mà M1, M2 nêu đích danh
- Đo: 22 đột biến tự bịa cho `chon_dot_bien.py`, chạy trọn 11 ca: 3 bị giết, **19 sống**. Một số trong 19 cái là tương đương hay chỉ hiện trên Windows (bỏ `rev-parse`, bỏ `--no-renames`, bỏ đổi CRLF).
- Đã chứng minh không tương đương trên bộ thật: bỏ `ClassDef` khỏi `don_vi` thì sửa `Kho` của `don_rac_test` rơi từ 311/342 xuống **0/342**; `KHUNG` còn hai tên thì sửa `phan_hang` của `land_evidence_nguon_test` không còn chạy đủ (138/145, tự kiểm nghỉ).
- Sống khác, đọc mã thấy đổi hành vi: neo nhiều dòng chỉ xét đơn vị đầu; neo ngoài mọi đơn vị thì bỏ qua; bỏ phần tên thuộc tính trong `_dung`; bỏ tên mức mô-đun bị xoá; bỏ `don_vi` ở phần sinh; bỏ `CA`, `DB`, `TU_KIEM` khỏi `BANG`; chỉ bắt `KhongDo`.
- Phần sổ: `chon-dong-tong` chỉ thử mẫu của `don_rac_test`; mẫu riêng của `agy_route_test` không ca nào đo. Bốn nơi gọi `loc()` cũng không có ca tự động, chỉ có lần chạy tay ở A3.
- Gợi ý: thêm ca cho lớp, cho đủ năm tên `KHUNG`, neo bắc hai đơn vị, neo ở chú thích, tên bị xoá, mẫu agy, cùng ca của F01 tới F04; mỗi ca một đột biến.

### F06 · P3 · `sot-dot-bien-dung-luat` · ba đường bắc cầu chưa đi, hiện bốn bộ chưa vướng
- Đo trên kho mẫu: (a) `for` mức mô-đun gán bảng từ hằng vừa đổi, hàm dùng bảng: không chọn; (b) `X = f()`, sửa `f`, hàm hay ca dùng `X`: không chọn; (c) hàng khai dùng một hằng `MOI` cho phần thay, sửa `MOI`: không chọn.
- Quét bốn bộ và tệp đích: chỉ thấy (a) và (b) ở `ci_dang_ky_test.py`, ở tên không đột biến nào neo; không thấy (c). Nên P3.
- Gợi ý: sửa cùng F01, F02, hoặc khai ở mục 7 điểm 3.

### F07 · P3 · `khong-do-duoc-thanh-bo-qua` · diff không có `@@` đọc được thì coi là không sửa
- Đo: kho đặt `color.ui=always`, hay tệp mang thuộc tính `-diff`: sửa hàm `b` mà `loc()` chọn `[]` thay vì chạy đủ. Trái tinh thần M2. CI hiện không đặt hai thứ này.
- Gợi ý: thêm `--no-color --text`; đầu ra diff khác rỗng mà không khớp `@@` nào thì `KhongDo`.

### F08 · P3 · `loi-khai-rong-hon-phep-do` · số và trạng thái nghiệm thu lệch
- Mục 1 viết "cả 328 đột biến của `don_rac_test`"; tại `base_sha` là **342**, và 120 ca thay vì 118 như `ket-qua-thu.md`. Tức số A3 của bộ này đo trên nền khác.
- A3 đòi dòng cuối `TỔNG: ĐẠT`; lượt `--chay` đã làm kết thúc `TỔNG: ĐỎ` (thiếu `actionlint`) và chạy 0 đột biến. Chưa có lượt `--chay` nào có đột biến được chọn. A4 ghi "trước review" nhưng lúc review còn đang chạy.
- Mục 6, bộ `gate_output`: script thử đếm 4 phần tử sinh bằng vòng lặp là 4 mục và không bao giờ tính chúng là phải chạy, trong khi bảng thật có 247 mục chứ không phải 204. Ghi chú "chỉ giữ nguyên hay ít đi" bỏ sót chiều này. Các tổng khác tôi cộng lại khớp, mô phỏng thời gian chạy lại ra đúng số đã khai.

### F09 · P3 · `he-qua-khai-thieu` · mục 7 thiếu ba hệ quả
- Tệp phụ trợ không phải tệp đích không kéo đột biến nào: sửa `ops/gate_output_doi_chieu.py` hay `_test.py` cho 0/145 ở `land_evidence_nguon_test`; sửa `ops/lease_publish.py` cho 0/342 ở `don_rac_test`. Mục 7 điểm 2 chỉ nói "hàm A, hàm B".
- `canh_do_lien_tiep.py` chỉ báo khi hai lượt có mặt đều đỏ; lượt `packet-loop-dot-bien` theo lịch bị vắng thì không gì báo. Hằng đêm thì đêm sau tự bù, hằng tuần thì mất cả tuần.
- `m9-hang-tuan` r2 mục 1 dựa vào bảng ghi CI của PR đã chạy "rồi, đủ" cho bộ bị chạm. Sau gói này câu ấy sai với bốn bộ; cần nói để chủ kho duyệt hai băm mà không hiểu nhầm.

### F10 · P3 · `pham-vi-che-do-lech` · PR vào nhánh khác `master`
- M5 nói SHA gốc là SHA sổ đang dùng để chọn bộ. Với PR vào nhánh khác, sổ cố ý không dùng SHA nào (30/30 bộ chạy), nhưng bốn bộ vẫn `chon` theo nhánh kia (đo `lap_lich(None, {"ops/don_rac.py"})`).
- K2 nay lọc theo số PR và nhánh đích (#2156) nên không thấy đường lách trực tiếp. Còn ngờ khi PR được đổi nhánh đích sang `master` mà không có lượt mới: chưa đo được.
- Gợi ý: dùng `doi` thay `doi_che_do` cho chế độ `chon`, hoặc ghi rõ trong M5.

## BẢNG LỚP

| class_slug | Finding | Trạng thái | Mức cao nhất còn mở |
|---|---|---|---|
| `sot-dot-bien-dung-luat` | F01, F02, F06 | mở | P1 |
| `chot-cu-bi-noi` | F03 | mở | P2 |
| `tu-kiem-nghi-sai-luc` | F04 | mở | P2 |
| `ca-co-mat-khong-do` | F05 | mở | P2 |
| `khong-do-duoc-thanh-bo-qua` | F07 | mở | P3 |
| `loi-khai-rong-hon-phep-do` | F08 | mở | P3 |
| `he-qua-khai-thieu` | F09 | mở | P3 |
| `pham-vi-che-do-lech` | F10 | mở | P3 |

## Đã thử và không thấy lỗi

- Hằng mức mô-đun lan bắc cầu, decorator, neo bắc hai đơn vị (sửa đơn vị sau), hàm giúp, tên ca là tiền tố, ca đăng ký lúc chạy: chọn đúng. Tệp xoá, đổi tên, tệp mới: đọc mã, đều rơi về chạy đủ. Wave C luôn chạy trọn.
- Lượt tuần: `ci-dot-bien-du.yml` gọi `--chay` không có biến diff nên `lap_lich(None, None)` chạy cả 30 bộ ở chế độ đủ và gỡ `TL_CHON_DOT_BIEN`; **cả bốn bộ nằm trong lượt ấy**. Không thấy lỗ nào mà cả lượt trước merge lẫn lượt tuần đều không chạy tới.
- Biến: `loc()` gỡ khỏi `os.environ`, sổ gỡ ở chế độ khác; không thấy rò. Dòng chọn ở chế độ đủ làm bộ ĐỎ.
- `danh_gia_gate.py` chỉ đọc dòng `TỔNG` cuối và dòng `CI_DANG_KY … ĐỎ` của `gate-registry`: không hỏng. Không thấy mã nào khác đọc `DOT BIEN:` của bốn bộ hay dòng thời gian.
- Không ca thử nào giả định lịch hằng đêm; chỉ còn hai đặc tả cũ (`wp1619`, `wp1622`) nhắc.
- numstat 8 tệp, +515, −25 khớp khối `nang_tran`; bốn trường đủ theo `ADR-0053`. A1 chạy lại: 11/11, 25/25. `kiem()` và `loi_phu_thuoc()` rỗng.
- Lời chủ kho lúc 20:33 và 20:34 đỡ được hướng chọn trong từng bộ và lịch hằng tuần.

## Chưa đo được

- A4 với `don_rac_test` và `gate_output_doi_chieu_test`, A5 (`phan_chung()`): lúc review đang chạy ở phiên soạn; nhật ký của họ có `agy_route` 95/95 và `land_evidence` 145/145. Tôi không chạy lại.
- A2 (19 đột biến của sổ), A6: không chạy lại.
- Windows thật, runner thật, A7 tới A9.
- Hành vi trường `pull_requests` của GitHub khi PR đổi nhánh đích (F10). Giờ và nguyên văn lời chủ kho: chỉ đối chiếu với ghi nhớ của dự án, không nghe bản ghi cuộc gọi.

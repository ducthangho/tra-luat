ket_luan: approve

# Review đặc tả m9-hang-tuan r2, lượt 2 (phiên Claude độc lập, chỉ đọc, 31-12-2026)

- `m9-hang-tuan-r2.md` sha256 `cf4135026a87ffc4f6bec1813e2d2b0024109ed2954c2772107df07cba604622`
- `ban-ma-r2.patch` sha256 `6e88fdd60fa3a38a701ffd38c60339bb2ef5c4817c06c8070d4af26c99e79916`, khớp `ban_ma_sha256`. Đo trước khi đọc và đo lại lúc viết: không đổi.
- Nền 8bd1021c655162fa8d6641519eba51a5e683ef53.
- Đếm mở: 0 P0, 0 P1, 0 P2, 5 P3 (F09 tới F13). Cả năm vá bằng câu chữ, không đòi đổi mã.

## ĐỐI CHIẾU LƯỢT TRƯỚC

| Finding | Nhãn | Bằng chứng tự đo |
|---|---|---|
| F01 | ĐÃ VÁ THẬT | `VUNG_M9` có hai tệp `nhanh_don_duoc*`. Gỡ từng tệp trong bốn tệp (hai cái của đặc tả, hai cái tự bịa) thì `cong_m9_pham_vi_git` đỏ |
| F02 | ĐÃ VÁ THẬT | Câu M9 mới chỉ nói "bộ khác trong `gate-registry` có tệp nguồn hay tệp test bị chạm". Gọi `lap_lich` với `pretooluse_guard.py`, `ci_provenance.py`, `.claude/settings.json`: bộ tương ứng ra `day_du`. `packet_loop`, `launcher` tách riêng đúng với hai workflow. Hai đầu vào của `ci_provenance_test` được khai ở mục 1 và 4 |
| F03 | ĐÃ VÁ THẬT | Mục 1 và 6.4 khớp kết quả chạy `_danh_gia` bằng dữ liệu giả: tuần đỏ ra `khung_do`; tuần sau xanh mà chưa đóng tay ra `slot_cu_chua_dong`; đã đóng tay ra `khung_xanh`. Đã có luật ai xử lý. Còn chỗ hẹp ở F11, F12 |
| F04 | ĐÃ VÁ THẬT | `ci_dang_ky_test.py` vào vùng; đột biến `m9_bo_so_dang_ky` chết. Mục 4 có điều kiện thứ tự, 6.5 nói phần cộng dồn |
| F05 | ĐÃ VÁ THẬT | `SKILL.md` có vế `che_do_dich`; `k2b` gọi `k7_run` đúng như thế |
| F06 | ĐÃ VÁ THẬT | M4 và câu cuối M9 đều nói tiêu chí viện dẫn M9 thì theo M9 mới; A7 của `ci-nghi-buoc` r3 đúng là viện dẫn M9, và ba tệp của gói ấy ngoài vùng |
| F07 | ĐÃ VÁ THẬT | Đột biến tắt nhánh run xanh làm `cong_m9_dev_run_xanh` đỏ; gỡ dòng miễn làm `cong_m9_dev_mien` đỏ |
| F08 | ĐÃ VÁ THẬT | Nới sang `canh-tuoi-audit.yml`, `ci.yml`, so không phân biệt hoa thường, so theo tên tệp đều chết. A5 ghi rõ lệnh chạy từ `origin/master` |

## Đã đo và đạt

- Bản vá áp nguyên văn trên nền, trùng từng byte với cây `kho`; numstat 3/2, 26/22, 1/1, 10/3, tổng 40 dòng thêm, khớp mục 3.
- 53 ca `cong_m9_*` và 106 ca `cong_c_*`: 0 đỏ. Thêm 27 ca `mc_*` (dòng `mien_cong`, có ca miễn K7): 0 đỏ; họ này nằm ngoài A1.
- `cong_b4_*`: `cong_b4_thu_tu_sau_k7` đỏ cả ở nền lẫn bản vá, cùng cách. Các ca khác tôi chỉ so log của người soạn: x0 tới x3 có 76 ca đỏ, trùng tên đủ 76 ca của nền.
- Chín đột biến mới của đặc tả và `m9_pham_vi_bo_tep_xoa`: 10 trên 10 chết vì assertion của đúng ca đích, không phải lỗi vô can.
- 11 đột biến tự bịa vào vùng: 9 chết. Hai cái sống (thêm `launcher-windows.yml`; nhận mọi `ops/nhanh_don_duoc*.py`) chỉ nới vùng, lệch về phía an toàn, và đặc tả không hứa chặn.
- `doctrine-scan`, `adr-song` sạch.

**Bảng mục 1, từng hàng:** hàng 2 đúng (`ke_hoach` ra `nhe`, `gate-nhanh-manh` chạy ca đích). Hàng 3 đúng (chín bộ và `phan_chung`; riêng `ci_provenance_test` chạy đủ đột biến). Hàng 4 đúng. Hàng 5 đúng. Hàng 6 đúng. Hàng 1 viết thiếu, xem F09.

**Đường dẫn còn sót:** không tìm thấy tệp nào khác. Tôi gọi `lap_lich` cho 23 đường dẫn, và chạy 28 bộ của sổ dưới `strace` (tối đa 40 giây mỗi bộ, khoảng một nửa chưa chạy hết) để so tệp mở thật với `PHU_THUOC`: 0 tệp ngoài bảng, trừ bốn tệp của bản vá và một `.gitignore`, chỉ xuất hiện khi kho tạm đang có tệp bị sửa. Sửa job `gate-registry` của `ci.yml` thì `loi_workflow_dot_bien_du` buộc sửa theo `ci-dot-bien-du.yml`, nên vẫn kéo audit.

**Luật mới:** không mâu thuẫn ADR hay PROTOCOL ở mức chặn. `ADR-0067` giữ câu "không miễn lượt bắt buộc" và vẫn đúng. `KHUNG_DONG_TAY` làm được bằng mã hiện có: điền một khung thật vào hằng rồi chạy `canh_tuoi_audit_test.py --ca` ra 514 trên 514.

## Finding

### F09 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** mục 1, hàng đầu của bảng: "trừ bốn bộ chế độ nhẹ | rồi, đủ".

Ba trong bốn bộ ấy (`pretooluse_guard_test`, `subagent_ghi_detect_test`, `ci_provenance_test`) chạy đủ đột biến khi PR chạm chính tệp nguồn hay tệp test của chúng (`ke_hoach` ra `day_du`). Chỉ `nhanh_don_duoc_test` là ngoại lệ. Bảng loại cả bốn mà không hàng nào nói về ba bộ kia, nên người đọc tưởng còn một lỗ. Lệch về phía bi quan; câu trong ADR thì đúng.

**Gợi ý:** "trừ `nhanh_don_duoc_test`".

### F10 · `con-so-cu` · P3
**Chỗ:** mục 1 và 6.6: "Từ 01-12, trên 173 merge … 13 chạm `ci_dang_ky_test.py`".

Đếm theo cha thứ nhất, từ 00:00 ngày 01-12, tại đúng `base_sha`: **177** merge, **15** chạm `ci_dang_ky_test.py`, 0 chạm `nhanh_don_duoc*`, 2 chạm `ci-dot-bien-du.yml`. Tỉ lệ 8,5%, nên câu "khoảng 8%" và "phần lớn để thêm một bộ mới" (9 trên 15 chỉ thêm một hay hai dòng) vẫn đứng. Hai nguồn lệch: `--since=2026-12-01` không kèm giờ thì git lấy giờ lúc chạy, làm mất merge #1589 ngày 01-12; và số cũ đếm trước khi #2226 merge.

**Gợi ý:** 15 trên 177, ghi SHA và mốc giờ.

### F11 · `canh-luot-tuan-sai-ma` · P3
**Chỗ:** M3, 6.4, câu `KHUNG_DONG_TAY` trong ADR.

Khung của tuần hiện hành chưa đóng tay được: mã chỉ nhận khung `<= P`, tức khung trước khung hiện hành. Đo: tuần đỏ, đã điền khung ấy vào hằng, 2 giờ sau và 6 ngày sau vẫn `khung_do`; sang tuần sau có lượt xanh mới thành `fresh`. Điền sớm trong gói vá không hỏng gì, nhưng gói vá land trong 24 giờ thì báo động **vẫn đỏ tới lượt tuần xanh kế tiếp**, và lượt gọi tay không tắt được. Câu 6.4 "vẫn báo cho tới khi có PR thêm khung ấy" vì vậy hơi lạc quan. Không nói ra thì phiên sau dễ tưởng gói vá chưa ăn.

**Gợi ý:** thêm một câu ở 6.4: "mục đóng tay chỉ có hiệu lực từ khung tuần sau; trong tuần đỏ, bằng chứng đã vá là một lượt gọi tay xanh trên `master`".

### F12 · `luat-24-gio-chua-du-neo` · P3
**Chỗ:** M3 và ADR: "phiên điều phối mở gói vá trong 24 giờ"; "Hiện chưa văn bản nào nói ai xử lý lượt tuần đỏ".

Hai điểm. (a) Không nói 24 giờ tính từ lúc nào: lượt đỏ, comment trên #1520, hay lúc có người đọc. Đặc tả tự ghi chưa đo có ai nhận được comment, nên mốc phải rõ. (b) PROTOCOL, đoạn *Làn quickfix*, đã nói lỗi do workflow hay test dùng chung thì **chủ kho** có thể mở Packet quickfix bằng một comment dẫn run đỏ. Hai câu sống chung được (điều phối mở gói thường, chủ kho mở quickfix), nhưng nên nói rõ để phiên điều phối không tự mở làn quickfix. Luật này là kỷ luật, không cổng nào canh.

**Gợi ý:** "trong 24 giờ kể từ khi lượt tuần kết thúc đỏ; gói thường, làn quickfix vẫn do chủ kho mở".

### F13 · `he-qua-chua-noi-du` · P3
**Chỗ:** 6.3: "nếu một PR làm yếu chốt của bộ mà nó không chạm".

Lượt audit trước merge không chỉ bắt chốt yếu mà còn chạy ca nền của đủ 29 bộ. Khi bảng `PHU_THUOC` khai thiếu một phụ thuộc, PR **làm đỏ hẳn** một bộ cũng chỉ lộ ở lượt tuần, hoặc ở PR kế tiếp chạm bộ ấy; `push` cũng chọn bộ theo diff. `registry-chon-bo` mục 8 đã nêu và chủ kho đã duyệt hệ quả ấy, nhưng khi đó M9 cũ còn chặn trước merge cho PR có mã. 6.5 chỉ nói bộ nào còn lượt đủ ở đâu.

Vì sao không phải P2: chủ kho đã duyệt đúng hệ quả này, và phép đo `strace` ở trên không thấy phụ thuộc nào khai thiếu.

**Gợi ý:** đổi thành "làm yếu chốt, hoặc làm đỏ một bộ mà bảng phụ thuộc khai thiếu".

## Bảng lớp

| class_slug | Finding | Mức cao nhất còn mở | Đã quét lượt này |
|---|---|---|---|
| `cham-ma-khong-co-luot-du` | F01 (đã vá) | không | 23 đường dẫn qua `lap_lich`, 28 bộ qua `strace`, các script mà job audit gọi |
| `loi-khai-rong-hon-phep-do` | F02, F05 (đã vá), F09 | P3 | mục 1 từng hàng, M1 tới M5, ADR M9 và *Cưỡng chế*, SKILL |
| `canh-luot-tuan-sai-ma` | F03 (đã vá), F11 | P3 | `_danh_gia` với sáu tình huống; `--ca` với hằng có mục |
| `cong-don-ba-goi` | F04 (đã vá) | không | `registry-chon-bo` r3, `ci-nghi-buoc` r3, PR, push, đêm, tuần |
| `dac-ta-dang-mo` | F06 (đã vá) | không | A7 và write set của `ci-nghi-buoc` |
| `ca-co-mat-khong-do` | F07 (đã vá) | không | mọi ca còn dùng `_DEV`, `_GH` |
| `tieu-chi-rong-hon-phep-do` | F08 (đã vá) | không | A1 tới A6; 11 đột biến tự bịa |
| `con-so-cu` | F10 | P3 | mọi con số đếm được bằng git ở mục 1 và 6 |
| `luat-24-gio-chua-du-neo` | F12 | P3 | PROTOCOL §10.2.3, *Làn quickfix*, ADR-0067 |
| `he-qua-chua-noi-du` | F13 | P3 | mục 6 so với §10.1 và `registry-chon-bo` mục 8 |

`loi-khai-rong-hon-phep-do` và `canh-luot-tuan-sai-ma` đã xuất hiện ở hai lượt review; thêm một lượt nữa là chạm điều kiện dừng của `ADR-0068` Q1 mục 7. Vì vậy nên sửa cả năm P3 một lần nếu ra r3, hoặc xin miễn P3.

## Chưa đo được

- A5, A6, CI thật, Windows, trọn bảng đột biến `packet_loop_test.py`. Tôi chạy 10 trên 50 đột biến `m9_*`; con số 50 trên 50 là của người soạn.
- Số liệu REST ở mục 1 (60 lượt, 72 phút), run 39738880374, người đang giữ lease `wp2208`, và câu I1, Q8b của Mission #1172: chỉ có trên GitHub, không hỏi theo ràng buộc.
- `cong_b4_*`: chỉ tự chạy một ca, còn lại đọc log. 76 ca đỏ sẵn trên máy này chưa biết xanh ở máy đủ môi trường hay không.
- Phép `strace` bị cắt ở 40 giây nên với các bộ dài chỉ thấy phần đầu.

## Ghi chú tuân thủ

Khi chạy các bộ của sổ dưới `strace`, một bộ test có sẵn trong kho đã thử nối `api.githubcopilot.com`; proxy từ chối (403), không gì được gửi đi. Từ lượt sau tôi chạy trong namespace không mạng. Đã xoá các bản sao kho tạm; không sửa, không đẩy gì lên kho.

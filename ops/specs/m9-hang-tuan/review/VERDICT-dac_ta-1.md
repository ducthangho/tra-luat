ket_luan: changes_requested

# Review đặc tả m9-hang-tuan r1, lượt 1 (phiên Claude độc lập, chỉ đọc, 31-12-2026)

- `m9-hang-tuan-r1.md` sha256 `1baab6bd068435fa2af63261bb430509cc6458a246dd09a1781518f0dbac3b9b`
- `ban-ma.patch` sha256 `6b6fd6f0e6786f4e4be3f49733d61355f587d465c40eb3903e5947dabc50b82d`, khớp `ban_ma_sha256`.
- Đếm: 0 P0, 0 P1, 4 P2, 4 P3.

Hướng đi đúng và có lời chủ kho đỡ. Bốn P2 đều là chỗ đặc tả hoặc câu luật mới nói rộng hơn sự thật, vá bằng câu chữ và (F01) có thể thêm vài đường vào vùng.

## Đã đo và đạt

- Bản vá áp nguyên văn trên 3718d1d6d, bốn tệp trùng từng byte với cây `kho`. Numstat 3/3, 19/20, 1/1, 6/3, khớp mục 3.
- 53 ca `cong_m9_*` trên bản vá: 0 đỏ. `doctrine-scan`, `adr-song` sạch.
- Chín đột biến tự bịa vào `_cham_m9`: năm cái làm sai hay hẹp vùng (chứa chuỗi, bỏ mode lạ, chỉ tệp đầu, chỉ tên tệp, `all`) đều chết. Bốn cái sống đều chỉ nới vùng, tức lệch về phía an toàn (F08).
- K7 ngoài `_cham_m9` không đổi; K2b vẫn dùng chung `k7_run`. Không chốt nào bị nới ngoài ý định.
- Số ở mục 1 khớp dữ liệu REST đã tải sẵn: 60 lượt, 56 gọi tay, 43 xanh, trung vị 71,6 phút, dài nhất 108,3.
- Bốn lượt lịch 05, 12, 19, 26-12 trên `master` đều xanh. `canh-tuoi-audit` 46 trên 46 lượt xanh từ 20-12.
- A5 đúng: diff chạm `.claude/dev/**`, `_cham_m9` cũ trả True.

## Finding

### F01 · `cham-ma-khong-co-luot-du` · P2
**Chỗ:** mục 1 đoạn cuối, M1, mục 6 điểm 3.

Mục 6.3 nói rủi ro chỉ nằm ở "bộ mà nó không chạm". Sai với `nhanh_don_duoc`: PR sửa chính `ops/nhanh_don_duoc.py` hay `ops/nhanh_don_duoc_test.py` cũng không còn lượt đủ nào trước merge. `gate-registry` luôn chạy bộ ấy ở chế độ nhẹ (`CI_DANG_KY_DOT_BIEN_MANH`), còn `gate-nhanh-manh` chỉ chạy ca đích nên không thấy ca ngoài đích chết theo.

**Bằng chứng, dựng lại từ lịch sử:** commit 056b316 với đột biến `gop-bo-kiem-nhom` (đích khai `r552`): r552 đỏ, mức PR tính là giết đúng; r554 cũng đỏ, nên mức đủ tính là sai. Ở b9318cc r554 xanh lại. Commit vá a56a321 ghi thẳng nguồn phát hiện là "full_mutant_audit 39738880374". Tức lượt audit trên head từng bắt đúng loại lỗi mà gói này dời sang sau merge, ở PR chạm chính bộ ấy.

Vế này cũng rộng hơn lời chủ kho: nguyên tắc 20:33 là động vào đâu kiểm ở đấy.

**Gợi ý:** thêm hai tệp ấy vào vùng M1. Chi phí gần bằng không: 0 trên 173 merge từ 01-12 chạm chúng. Hoặc giữ vùng một tệp và nói rõ ở 6.3 để chủ kho duyệt.

### F02 · `loi-khai-rong-hon-phep-do` · P2
**Chỗ:** `ban-ma.patch`, ADR-0060 M9: "đột biến của bộ mà PR chạm vẫn chạy ở CI của PR".

Câu này thành luật mà sai với ba bộ:
- `packet_loop_test`: `gate-packet-loop-manh` chạy ca nền, "KHÔNG đột biến"; bảng đột biến chỉ ở `packet-loop-dot-bien.yml` (đêm). Chính PR này sửa bảng ấy mà CI của nó không chạy.
- `launcher_test`: trên PR `ci.yml` chạy không có `--dot-bien`; bước `--dot-bien` nằm ở `launcher-windows.yml`, workflow riêng không thuộc check bắt buộc.
- `nhanh_don_duoc_test`: chỉ ca đích (F01).

Ngoài ra đột biến của `ci_provenance_test` không chạy khi PR chỉ chạm `ops-danh-gia-gate.yml` hay `ops/specs/wp1473-r2.md`, hai tệp bộ ấy có đọc. Tôi gọi `ke_hoach()` với từng tệp: cả hai ra chế độ nhẹ.

**Gợi ý:** viết hẹp lại, ví dụ "bộ trong `gate-registry` có tệp nguồn hay test bị chạm vẫn chạy đột biến ở CI của PR; `packet_loop`, `launcher` và ma trận đủ của `nhanh_don_duoc` theo workflow riêng".

### F03 · `canh-luot-tuan-sai-ma` · P2
**Chỗ:** mục 1 ("báo khi biên nhận tuần quá 8 ngày") và mục 6.3 ("báo khi biên nhận xanh gần nhất quá 8 ngày").

Chạy thật `_danh_gia` của `ops/canh_tuoi_audit.py` với dữ liệu giả:

| Tình huống | Mã trả về |
|---|---|
| Lượt tuần đỏ, 2 giờ sau | báo ngay, `khung_do` (watchdog chạy 6 giờ một lần) |
| Lượt tuần vắng, 12,5 giờ sau | báo, `khung_vang` |
| Tuần E đỏ, tuần sau xanh | vẫn báo, `slot_cu_chua_dong`; `dong_den` không tiến |
| Thêm một tuần xanh nữa | vẫn báo như trên |

Vậy phát hiện nhanh hơn đặc tả nói, nhưng hồi phục thì kẹt: sau một lượt đỏ thật, vá xong và tuần sau xanh vẫn không tắt được báo động. Lượt gọi tay không được tính (chỉ đọc `event=schedule`). Muốn tắt phải chạy lại đúng lượt cũ cho xanh, việc không thể nếu lỗi nằm trong mã ở SHA ấy, hoặc mở PR sửa `KHUNG_DONG_TAY`.

Đặc tả cũng chưa nói lượt tuần đỏ thì ai xử lý, hạn bao lâu, đỏ liên tiếp thì sao. Tiền lệ trong kho không yên tâm: `packet-loop-dot-bien` đỏ 19 đêm liền (24-11 tới 12-12-2026). Trước đây K7 giữ phần này; sau gói này chỉ còn một comment trên Issue 1520, và mã tự ghi kênh giao tin `chua_do`.

**Gợi ý:** sửa hai câu theo bảng; thêm vào M3/ADR một câu luật: lượt tuần đỏ thì ai mở gói vá, hạn bao lâu, cách đóng khung cũ. Nêu điểm kẹt ở mục 6.

### F04 · `cong-don-ba-goi` · P2
**Chỗ:** mục 3 và 4 (không nói gì về hệ quả khi gộp với `registry-chon-bo`).

`registry-chon-bo` r3 được duyệt khi còn A11: audit trên head với `chay=29`, vì M9 cũ bắt mọi PR chạm `.claude/dev/**`. Gộp hai gói thì PR sau này sửa chính bộ chọn `ci_dang_ky_test.py` chỉ chạy `phan_chung()` và chín bộ đọc sổ; lượt `push` cũng chọn theo diff; audit trên head hết bắt buộc. Lượt chạy đủ 29 bộ duy nhất còn lại là lượt tuần. Mục 8 của gói kia có xin lệch §10.1 cho việc ấy, nhưng khi đó M9 vẫn còn chặn trước merge; không đặc tả nào trong hai gói nói lớp chặn cuối cùng này mất.

Tệp ấy cũng là thứ ba trong bốn job audit gọi trực tiếp (`--chay`, `--kiem-bien-nhan-du`, `--thu-bien-nhan-audit`).

Ngoài điểm này tôi không tìm ra lỗ mà cả trước merge, `push`, lượt đêm lẫn lượt tuần đều không bắt: các bộ của `ci-nghi-buoc` còn lượt `push`, 29 bộ của sổ còn lượt tuần. Vì vậy gói bỏ lượt đủ ở `push` không được land trước khi lượt tuần nhận các bộ ấy; mục 4 nên ghi thành điều kiện thứ tự.

**Gợi ý:** thêm `ci_dang_ky_test.py` vào vùng M1 (13 trên 173 merge từ 01-12 chạm nó), hoặc nêu hệ quả ở mục 6 để chủ kho duyệt.

### F05 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** M4, `land-packets/SKILL.md`. Câu mới nói hai tham số `--dot-bien-du-*` chỉ cần khi chạm tệp audit. K2b cũng đọc chúng ở lớp `che_do_dich` (`k7_run` trong `k2b`), kể cả khi PR không chạm tệp ấy. Đặc tả mục 4 có nói, SKILL thì không. Thêm một vế.

### F06 · `dac-ta-dang-mo` · P3
**Chỗ:** M3, câu "Đặc tả tự đòi audit thì vẫn theo". `ci-nghi-buoc` r3 A7 đòi audit "theo ADR-0060 M9", nên land sau gói này vẫn phải chờ 72 phút hay phải hỏi lại. Nhiều đặc tả cũ chép `full_mutant_audit: required` từ M9. Nói rõ: tiêu chí viện dẫn M9 thì theo M9 mới; chỉ tiêu chí có lý do riêng mới giữ. Cổng không đọc dòng này, nên nó là kỷ luật.

### F07 · `ca-co-mat-khong-do` · P3
**Chỗ:** bản vá phần test. `cong_m9_dev_run_xanh` và `cong_m9_dev_mien` dùng `_DEV`, nay ngoài vùng, nên đạt mà không còn đi qua nhánh run xanh hay dòng miễn. Hành vi vẫn được đo ở ca khác (`cong_m9_mien_crlf`, `cong_m9_run_thieu_attempt_truoc`). Đổi hai ca sang `_GH`.

### F08 · `tieu-chi-rong-hon-phep-do` · P3
**Chỗ:** A2, A5. A2 khai đỏ khi vùng "rộng hơn M1", nhưng nới thêm `canh-tuoi-audit.yml`, `ci_dang_ky_test.py`, `nhanh_don_duoc_test.py` hay so không phân biệt hoa thường đều sống. A5 dựa vào việc chạy `kiem-merge` bằng mã `master`, mà K7 không tự kiểm điều ấy; chạy từ head của PR thì K7 xanh oan. Ghi lệnh chạy từ checkout `origin/master`.

## Bảng lớp

| class_slug | Finding | Mức cao nhất | Đã quét |
|---|---|---|---|
| `cham-ma-khong-co-luot-du` | F01 | P2 | bốn bộ có chế độ nhẹ; mọi script bốn job audit gọi |
| `loi-khai-rong-hon-phep-do` | F02, F05 | P2 | mục 1, M1 tới M4, ADR-0060 M9 và Cưỡng chế, SKILL |
| `canh-luot-tuan-sai-ma` | F03 | P2 | `_danh_gia`, luật thông báo, `canh-do-lien-tiep` |
| `cong-don-ba-goi` | F04 | P2 | đủ ba đặc tả, các sự kiện PR, push, đêm, tuần |
| `dac-ta-dang-mo` | F06 | P3 | hai gói song song, `ops/specs` |
| `ca-co-mat-khong-do` | F07 | P3 | mọi ca `cong_m9_*` dùng `_DEV` |
| `tieu-chi-rong-hon-phep-do` | F08 | P3 | A1 tới A6 |

## Trả lời các câu còn lại

- **Chỗ khác còn khai luật M9 cũ (câu 2):** quét `docs`, `.claude`, `.agents`, `ops/*.py`, workflow, PROTOCOL, thẻ, ADR. PROTOCOL, thẻ, ADR-0067 và ADR-0072 chỉ trỏ tới "M9" nên không mâu thuẫn; không cổng hay bộ test nào khác giả định vùng cũ. Ba câu chữ đặc tả khai là đủ (câu ở `nhanh_don_duoc_test.py` nằm ở chú thích đầu khối `targeted_mutant_gate` cũng như ở dòng in).
- **Muộn nhất khoảng 7 ngày:** đúng khi lượt tuần có chạy. Lượt tuần vắng thì thành khoảng 14 ngày; nên thêm vế ấy.
- **Bằng chứng ủng hộ nên thêm vào mục 1:** 43 lượt xanh, 12 lượt bị huỷ, 1 lượt đang chạy, không lượt nào đỏ.

## Chưa đo được

- A5, A6, CI thật, Windows.
- Trọn bảng đột biến của `packet_loop_test.py`; tôi chưa chạy lại 46 đột biến `m9_*`, chỉ đọc log "giet 46 / 46" và tự thử chín cái khác.
- 76 ca `cong_b4_*`, `cong_c_*` đỏ sẵn trên máy này: chỉ biết trùng tên ở hai bên (theo log người soạn), không biết chúng xanh ở máy đủ môi trường.
- Người có trách nhiệm có nhận được comment trên Issue 1520 hay không.
- Ma trận đủ của `nhanh_don_duoc` tại master hiện tại: chỉ dựng lại cặp r552, r554 ở hai commit cũ.

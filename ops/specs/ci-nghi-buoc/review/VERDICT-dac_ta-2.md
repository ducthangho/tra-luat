ket_luan: changes_requested

doi_tuong_sha256:
- `ci-nghi-buoc-r2.md`: `57021324c13502e4e127df7b204ae3be7a9efb57e243f5e9cb0f9c739cd4830e`
- `ban-ma-r2.patch`: `021546fe6b55945ff90b3f0c1d0d09e44fad3cbf1a5093bb28e885c37126b5e7` (khớp `ban_ma_sha256`)

Đo trước khi đọc và lúc 13:40Z, không đổi. Nền `d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e`. Lượt 2, 31-12-2026, 12:52Z tới 13:41Z, Python 3.13.18, máy cloud Linux, không có `actionlint`, `shellcheck`, `pwsh`.

Còn mở: 0 P0, 0 P1, 1 P2 (F07, một vế), 3 P3 (F12, F13, F14). F07 chỉ cần sửa lời ở mục 8, không cần đổi bản vá.

## Bảng đóng F01 tới F11

| Id | Trạng thái | Bằng chứng tự đo |
|---|---|---|
| F01 | đóng | PR làm hỏng `ops/bien_dich_py311.py`: `phan_loai` chạy. Bỏ tệp khỏi bảng thì `tng1`, `tng2` đỏ |
| F02 | đóng | Xem mục "F02" ở dưới |
| F03 | đóng | PR thêm symlink treo `rasoat/treo.md`: `nghi` rỗng. Đảo điều kiện, hoặc chỉ đổi log mà vẫn xuất giá trị, thì `tng2` đỏ. Lời ở điểm (b) đã sửa |
| F04 | đóng | PR xoá 27 báo cáo `rasoat/`: `tl` chạy. Bỏ `rasoat/` khỏi bảng thì `tng1`, `tng2` đỏ |
| F05 | đóng | PR đổi `ops/bash_nen.py`: `phan_loai`, `lease`, `tl` chạy. Trên cây cô lập `lease`, ca `t32` xanh; thêm `--bo ops/bash_nen.py` thì đỏ `ModuleNotFoundError: bash_nen` |
| F06 | đóng, còn F13 (P3) | `kiem-cay-co-lap.py` dựng đúng cây như đặc tả nói. Chạy lại nguyên bản nhóm `vong_doi_gate`: rc 0, 101 giây, giữ 8 trên 20.705 tệp |
| F07 | **còn mở, P2** | Vế T3 chưa khai, xem dưới |
| F08 | đóng ở đặc tả, còn F12 (P3) | M5, A9, Hoàn tác khớp mã: `push` và `workflow_dispatch` cho `nghi` rỗng; `che_do` bỏ tám bước ở merge hồ sơ như M5 nói |
| F09 | đóng, còn F14 (P3) | `ca_wp1535_cay_that` và `c11` đọc `ops/land/` thật trong `gate-registry`. Xoá biên nhận mẫu wp461: `phan_loai`, `bien_nhan`, `lease` chạy. Bỏ mục wp461 hay pr933 khỏi bảng thì `tng1` đỏ |
| F10 | đóng | `LICENSE`, `tools/x.py` cho `nghi` rỗng. 190 trên 190 tệp trong gói khớp `_GOI`; thử thêm 15 đường dẫn mới, đường nào vào gói thì đều bị coi là mục lạ |
| F11 | đóng | `ket-qua-thu.md` có lệnh, băm, thời điểm, interpreter. Các dòng còn "đang chạy" ghi ở "Chưa đo được" |

### F02, chi tiết

Dựng kho Git tạm, chạy bộ phân loại thật và thân shell thật của `nguon-hai`, rồi áp biểu thức output cấp job.

- `nghi` rỗng khi: hàm trả đủ 7 nhóm (cả PR lẫn `push`); vô hiệu `NGHI_CHUNG` kèm bỏ tiền tố của chính bộ phân loại; đổi tên, xoá, đổi mode bộ test; xoá bộ phân loại; đổi tên `ci.yml`; thêm tệp cùng tiền tố; `.gitattributes` đặt `*.py -diff` kèm sửa mã; SHA head không khớp merge ref; diff rỗng; PR vào nhánh khác; `push`; `workflow_dispatch`.
- `cho_nghi=co` khi PR chỉ có tệp khác, khi PR sửa rồi hoàn nguyên bộ phân loại (diff cuối không có), và khi `master` đã đổi `ci.yml` còn PR thì không. Cả ba đều đúng.
- PR từ fork: `head.sha` vẫn là cha thứ hai của merge ref, nên đi cùng đường như trên (đọc biểu thức, chưa chạy trên GitHub).
- Bước lỗi, quá giờ hay bị bỏ thì `cho_nghi` vắng và biểu thức trả rỗng. `git diff` lỗi (rc trên 1) rơi vào nhánh `else`, cũng rỗng. `continue-on-error` vì vậy chỉ làm chạy nhiều hơn, không làm nghỉ thêm.

### F07 · `khai-lech-protocol-thieu` · P2 · còn một vế

**Chỗ:** mục 8, sáu điểm và câu "Giữ nguyên, không lệch".
**Lỗi:** §10.1 dòng T3 đòi "full selftest và release gates trên Windows + Linux cho frozen integration SHA". `ADR-0072` ghi T3, T4, T5 giữ nguyên. Sau gói này lượt CI của PR, tức lượt có trước khi merge, có thể bỏ tới mười bước selftest, nên không còn là bằng chứng T3 đủ. Mục 8 không nhắc T3: sáu điểm lệch không có nó, còn câu "Giữ nguyên" chỉ nêu T4.
**Bằng chứng:**
- Tìm `T2`, `T3` trong mục 8 của r2: không có dòng nào.
- Gói song song `registry-chon-bo` r3 lệch cùng kiểu và đã khai ở điểm 4: "T3 và T4 … lượt PR dùng làm bằng chứng land … T2 không đổi".
- Đo: PR chỉ có `changelog.d/x.md` cho đủ 7 nhóm nghỉ.

**Vì sao P2:** chủ kho duyệt băm dựa vào danh sách này, và đây là vế nói về cổng ngay trước merge.
**Vá:** thêm một điểm ở mục 8: lượt PR dùng làm bằng chứng land (T3) có thể thiếu các bước nghỉ; lượt đủ chuyển sang `push` sau merge. Nói luôn T2 không đổi. Tiện thể ở điểm 3, nêu cả runner, catalog, trạng thái chung và manifest hay package, vì §10.1 liệt kê chúng.

Các vế khác của §10.1 đã đối chiếu và có khai đúng: đường chưa ánh xạ, `skipped` không phải evidence, tách harness, chạy bóng, đổi chính bộ chọn, bộ phân loại lỗi, T4.

## Finding mới

### F12 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** `ops/ci_duong_nhanh.py` dòng 148, chú thích của `NHOM_NGHI`.
**Lỗi:** còn câu "push vao master khong bao gio nghi buoc nao". Đó là câu F08 đã bác: merge chỉ có hồ sơ vẫn bỏ tám bước theo `che_do`. Đặc tả đã sửa, chú thích trong bản vá thì chưa.
**Vá:** "luật `nghi` không áp cho push". Chỉ sửa khi bản vá phải ra bản mới vì lý do khác.

### F13 · `nghiem-thu-khong-do-duoc-bang-thieu` · P3
**Chỗ:** A10, vế "chạy lại `lease` với `--bo ops/bash_nen.py` thì đỏ"; `kiem-cay-co-lap.py`.
**Lỗi:** công cụ chỉ kết luận theo rc của cả nhóm. Trên máy này nhóm `lease` đỏ sẵn vì môi trường, nên "bỏ thì đỏ" đạt mà không chứng minh gì.
**Bằng chứng:** `bash ops/environment/update-linux.sh --selftest` rc 1, 42/48, cùng sáu ca đỏ (`curl-system`, `managed-repair-agy`, `managed-postcheck-agy`, `agy-digest`, `agy-layout`, `mutant-curl-system`) trên cây đầy đủ lẫn cây cô lập, có hay không có `--bo`.
**Vá:** ở `ket-qua-thu.md`, so tên ca đỏ của ba lượt (cây đầy đủ, cô lập, cô lập kèm `--bo`). Răng là các ca chỉ đỏ ở lượt thứ ba, ví dụ `t32`. Khai sáu ca trên làm ngoại lệ.

### F14 · `ly-do-khong-khai-sai` · P3
**Chỗ:** `ket-qua-thu.md`, dòng `t56` của bảng ngoại lệ.
**Lỗi:** ghi cổng thay là "chính ba bước ấy, không bước nào nghỉ". Bước `kiem-re` chỉ chạy khi `che_do == duong_nhanh`, nên ở PR có mã nó không chạy.
**Không hở thật:** ở PR có mã, dữ liệu ấy do nhóm `lease`, hai bộ land trong `gate-registry` và chốt symlink ở M3 giữ, đúng như điểm (a) mục 3.
**Vá:** dẫn sang điểm (a).

Sáu ngoại lệ còn lại của `phan_loai` chính đáng: `t22` được nhóm `lease` chạy trên đúng dữ liệu ấy; `k01` đỏ khi thêm bộ test chưa đăng ký, và `kiem()` trong `gate-registry` cũng bắt; `y17` tự kéo nhóm của bước; `t20a`, `t20d`, `t23` chỉ mượn một lease cũ làm mẫu.

## Bảng lớp

| Lớp | Finding | Trạng thái | Phép kiểm đóng lớp |
|---|---|---|---|
| `bang-phu-thuoc-khai-thieu` | F01, F03, F04, F05 | đóng | Ba bảng (đặc tả, mã, bảng tay) khớp từng phần tử; cây cô lập; theo dõi tệp mở và cây nhiễu ở dưới |
| `bo-chon-tu-mien` | F02 | đóng | Hai đột biến của lượt 1 vẫn để bước chạy ở PR và `push` |
| `khai-lech-protocol-thieu` | F07 | mở, P2 | Mục 8 nêu T3 và T2 |
| `nghiem-thu-khong-do-duoc-bang-thieu` | F06, F13 | P2 đóng, còn P3 | So tên ca đỏ thay vì so rc |
| `loi-khai-rong-hon-phep-do` | F08, F12 | còn P3 | Sửa chú thích dòng 148 |
| `ly-do-khong-khai-sai` | F09, F14 | còn P3 | Dòng `t56` dẫn đúng cổng |
| `goi-phat-hanh-theo-danh-sach-loai-tru` | F10 | đóng | Mục cấp một lạ cho `nghi` rỗng |
| `bang-chung-nghiem-thu-vang` | F11 | đóng | Tệp có mặt |

## Đã kiểm và đạt

- **Bản vá:** `git apply` nguyên văn trên nền; numstat 39/11, 46/1, 206/54; ba tệp giống từng byte cây `r2kho`, và `git diff` của cây ấy cho đúng băm bản vá.
- **Ca:** 157 trên 158 ca rc 0 trên cây đầy đủ, gồm mọi ca đề bài nêu. `t118` quá 60 giây khi máy bận, chạy lại rc 0. Ca còn lại là `t56`, xem "Chưa đo được".
- **Đột biến của bộ:** đếm được 790, trong đó 25 cái `ng_*`. Chạy 25 cái ấy và 11 cái YAML bị sửa neo: 36 trên 36 bị giết.
- **Đột biến tự bịa:** 21 cái vào phần mới (11 vào `ci.yml`, 10 vào bảng và chốt symlink), 21 bị giết.
- **A5:** năm hàm `loi_*`, `loi_env_registry` và `kiem` đều rỗng.
- **Tệp selftest thật sự mở** (móc `open` của Python, lọc tệp theo dõi). Phép này bù chỗ cây cô lập không thấy: tệp "có thì đọc". Ngoài bảng: `tl` 0 trên 226 (112 giây đầu), `eol` 0 trên 216 (105 giây đầu), `phat_hanh` 0 trên 217, `bien_nhan` 0 trên 357, `lease` 0 trên 1.170 (các ca đọc dữ liệu, trừ `t82` chép cả cây).
- **Cây nhiễu:** thêm 13 tệp xấu ngoài bảng (Python và YAML hỏng cú pháp, CRLF, byte không phải UTF-8, dấu xung đột, tên có dấu, symlink hợp lệ). Trong 158 ca `phan_loai` chỉ `k01` đỏ, đúng ngoại lệ đã khai; `t56` quá giờ. Mười một lượt `--chi-ca` của `lease` (`t82` không kịp trong 60 giây), 39 ca `bien_nhan`, `golden-test`, `determinism-audit`, `ci_phamvi_test` xanh.
- **Số học mục 1:** tính từ bảng được 5.794 phút, hợp với 5.589 phút khai.

## Chưa đo được

- `ket-qua-thu.md` đọc lại lúc 13:40Z vẫn ghi "đang chạy" cho: trọn 790 đột biến (A2), `bien_nhan`, `lease`, `lease --bo`, và một lượt liền của `phat_hanh`. Lúc ấy không thấy tiến trình nào của các lượt đó trên máy; reviewer không dừng chúng. Phiên soạn cần xem chúng đã xong hay chết giữa chừng.
- `t56`: quá 112 giây khi chạy một mình, vượt trần hai phút mỗi lệnh. Lời khai rc 0 của phiên soạn chưa kiểm lại.
- Trọn `eol`, `tl`, `bundled-fragment check`, và trọn `lease`, `bien_nhan` (cũng vì trần hai phút).
- Số REST ở mục 1 và mục 4; runner thật của GitHub; Windows; PR từ fork trên GitHub.

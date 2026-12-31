ket_luan: changes_requested

doi_tuong_sha256:
- `ci-nghi-buoc-r1.md`: `ba0609b5ea5086d312bcf6f0fb53a8075dd525de23301a21defbed12e715f220`
- `ban-ma.patch`: `a91d699bffa7bac3b36ef9b59b4bb9dc14ba2849e088601cbdfd5629490a19f0` (khớp `ban_ma_sha256`; đo trước khi đọc và sau khi xong, không đổi)

Nền `d5ed5b2e5dc880415ba2ba3fc8f3b46cfb74574e`. Lượt 1, 31-12-2026, 11:35Z tới 12:15Z, Python 3.13.18, PyYAML 6.0.3, máy cloud Linux, không có `actionlint`, `shellcheck`, `pwsh`. Mức: 2 P1, 5 P2, 4 P3.

## Findings

### F01 · `bang-phu-thuoc-khai-thieu` · P1
**Chỗ:** mục 3 dòng `phan_loai`; `NHOM_NGHI["phan_loai"]`; `NGHI_TEP["phan_loai"]`.
**Lỗi:** `ops/bien_dich_py311.py` là đối tượng được kiểm của `ops/ci_duong_nhanh_test.py` (dòng 5584 nạp tệp, ca `t1975a`, `t1975b`, `t1975d`, hằng `BD` ở dòng 5987 và các đột biến `wp1975_*`), nhưng không nằm trong bảng. Tìm `bien_dich_py311` trong mọi `*.py`, `*.yml`, `*.sh` sống: không bộ nào khác kiểm nó.
**Bằng chứng tự đo:**
- Bỏ dòng `hong.append(x)` của tệp ấy (công cụ gặp tệp hỏng cú pháp mà vẫn trả rc 0): `--mot-ca t1975a_…` ĐỎ, `rc=0 "HỎNG .claude/dev/c.py: SyntaxError … bien_dich_py311: 3/3"`.
- `phan_loai_nghi("pull_request", {"ops/bien_dich_py311.py"}, "master", "master")` trả `NGHI: 7/7 nhom nghi`. Bộ kiểm không chạy, còn bước `bien dich Python 3.11` chạy bằng chính công cụ đã hỏng nên luôn xanh. PR xanh.
- Cây cô lập chỉ có tệp nhóm `phan_loai` khai: `t1975a/b/d`, `t56d`, `t97`, `t1967` đỏ `FileNotFoundError … ops/bien_dich_py311.py`; thêm đúng tệp ấy thì cả sáu xanh.

**Vá:** thêm `ops/bien_dich_py311.py` vào ba chỗ (đặc tả, mã, bảng tay). Làm F06 để đóng cả lớp.

### F02 · `bo-chon-tu-mien` · P1
**Chỗ:** M3, M5; `if:` của bước `ci-duong-nhanh selftest`; `y09`.
**Lỗi:** trước bản vá, bước này chạy vô điều kiện trên Linux, vì nó là cổng duy nhất canh bộ phân loại và các `if:` (chú thích `ci.yml` dòng 773-774 và 798-799, docstring `y09`). Nay nó nghỉ hay chạy là do output của chính mã PR vừa sửa. `NGHI_CHUNG` không cứu được khi chính hàm hay hằng ấy hỏng.
**Bằng chứng tự đo** (diff = `ops/ci_duong_nhanh.py`):
- đặt `NGHI_CHUNG = ()` và bỏ tiền tố của chính nó khỏi `phan_loai`: PR trả đủ 7 nhóm, bước `ci-duong-nhanh selftest` SKIP;
- cho hàm trả đủ 7 nhóm ngay dòng đầu: SKIP ở cả `pull_request` lẫn `push`. Lớp bù ở M5 mất theo, và mất cho tới khi có người nhìn ra;
- `ops/ci_duong_nhanh_test.py` thuộc `DA_NOI` của sổ đăng ký (dòng 115), không thuộc `MOI`, nên `gate-registry` và `ci-dot-bien-du.yml` (A7) không chạy nó. Không còn lớp nào khác.

**Vá:** đưa hai bảo đảm ra khỏi mã bị kiểm.
1. Mọi `if:` thành `(github.event_name != 'pull_request' || !contains(…))`, để M5 đúng ở tầng YAML.
2. Bước `phan_loai` có thêm nguồn thứ hai độc lập: hoặc một bước shell trong `chuan-bi` so diff với `.github/workflows/`, `ops/ci_duong_nhanh*`; hoặc phân loại bằng bản `ops/ci_duong_nhanh.py` của nhánh gốc (như K2b tính bằng mã `master`) rồi lấy giao hai kết quả.
3. Thêm hai đột biến trên và ca chứng minh bước vẫn chạy.

### F03 · `bang-phu-thuoc-khai-thieu` · P2
**Chỗ:** điểm (b) mục 3; nhóm `lease`, ca `t82_A10_…` (`shutil.copytree(HERE.parent, …)`, dòng 4416).
**Lỗi:** (b) nói tệp không liên quan không đổi kết quả. Sai với symlink treo: `copytree` ném lỗi. `eol-policy survey` không bắt, còn `kiem-re` (nơi có `kiem_symlink_treo_ca_cay`) không chạy ở PR có mã.
**Bằng chứng tự đo:** thêm symlink treo `rasoat/treo.md` vào index: `t82` ĐỎ `shutil.Error … No such file`; `eol_policy.py --all --json` rc 0, `violations: []`; phân loại 7/7 nhóm nghỉ. Sau merge, `kiem_symlink_treo_ca_cay` trả lỗi trên cả cây, nên mọi PR chỉ có hồ sơ cũng đỏ ở `kiem-re`, kể cả PR không chạm symlink ấy.
**Vá:** `chuan-bi` hoặc `gate` luôn chạy `kiem_symlink_treo_ca_cay` (dưới 1 giây), hoặc diff có mục mode `120000`/`160000` thì `nghi` rỗng. Sửa lời ở (b).

### F04 · `bang-phu-thuoc-khai-thieu` · P2
**Chỗ:** nhóm `tl`; `scripts/tl_selftest.py` dòng 28014-28017, ca `r249_bao_cao_rasoat_ngoai_goi`.
**Lỗi:** ca đòi `rasoat/` tồn tại và có ít nhất 4 tệp `*.md`. `rasoat/` không được khai, và bộ test mới còn dùng `rasoat/x.md` làm mẫu "không chạm nhóm nào".
**Bằng chứng tự đo:** chạy đúng thân ca trên cây gốc (30 tệp) trả True; dời 27 báo cáo đi trả False. PR dọn `rasoat/` cho 7/7 nhóm nghỉ.
**Vá:** thêm `rasoat/` vào `tl`, đổi mẫu trong `tng1`, `tng2`.

### F05 · `bang-phu-thuoc-khai-thieu` · P2
**Chỗ:** nhóm `lease`; `ops/lease_publish_test.py` dòng 2644, 2668 `import bash_nen`.
**Lỗi:** bảng khai `ops/bash_nen.py` cho `phan_loai` và `tl` nhưng quên `lease`.
**Bằng chứng tự đo:** cây cô lập nhóm `lease`: 15 ca trong 125 ca đầu đỏ, 14 ca xanh lại khi thêm đúng tệp ấy (ca thứ 15 thiếu `actionlint`); bốn ca đọc lại (`t32`, `t40`, `t59`, `t66`) đều báo `ModuleNotFoundError: No module named 'bash_nen'` và xanh trên cây đầy đủ. Chạy tiếp tới 339 ca: không còn ca đỏ nào do thiếu tệp (còn lại do máy thiếu `actionlint`, do phiên bản TLS của Git, hoặc quá giờ).
**Giảm nhẹ:** `phan_loai`, `tl` và G5 vẫn chạy khi tệp này đổi; một phép thử đổi giá trị trả về của `tim_bash` không làm riêng `lease` đỏ.
**Vá:** thêm `ops/bash_nen.py` vào `lease`.

### F06 · `nghiem-thu-khong-do-duoc-bang-thieu` · P2
**Chỗ:** A3, A4 mục 7; cách đo ở mục 3.
**Lỗi:** không tiêu chí nào đỏ khi bảng khai thiếu so với thứ selftest thật sự đọc. `y17` chỉ kiểm tệp gọi trên dòng `run:`. `tng1` so hai bản chép của cùng một lời khai, nên thiếu ở cả hai bản thì xanh. Bằng chứng: F01, F04, F05 tồn tại trong khi `y17`, `tng1`, `tng2` đều rc 0. Phép atime chỉ thấy tệp được mở, không thấy `exists`, `glob`, `lstat`. Mục 4 cũng không thay được: chỉ có 7 lượt đỏ và không lượt nào thử một phụ thuộc bị quên.
**Vá:** thêm tiêu chí "cây cô lập" như A6 của `registry-chon-bo` r2: với từng nhóm, commit một cây chỉ còn tệp nhóm khai cùng `NGHI_CHUNG`, chạy trọn selftest; đỏ khi ca nào đỏ ở đó mà xanh trên cây đầy đủ, trừ danh sách ngoại lệ khai tên từng ca. Kèm một đột biến (bỏ `ops/bash_nen.py` khỏi `lease` phải đỏ).

### F07 · `khai-lech-protocol-thieu` · P2
**Chỗ:** mục 8.
**Lỗi:** §10.1 còn các vế mà gói lệch nhưng không khai:
1. Đổi chính bộ chọn phải chạy đủ. Đặc tả nói `NGHI_CHUNG` lo việc này; F02 cho thấy không chắc chắn.
2. "Job `skipped` không phải evidence: classifier + aggregator bắt buộc tạo kết quả dương". Nay bước `skipped` trơn trong job `success`; `gate` và `gate-ops` không in dòng nào nói vì sao (lý do chỉ có ở log `chuan-bi`). Quy ước #674 ghi trong `ci.yml` đòi bước bị bỏ phải tự nói lý do.
3. Điều kiện trước khi bật bộ chọn: harness đã tách nhóm cô lập.
4. Chốt "bước gọi test của packet không bị bỏ" của `y09` (Q6-i, #674) bị nới. Chú thích `ci.yml` dòng 773-774 và 798-799 vẫn nói cổng ấy là duy nhất.

Hệ quả cho chủ kho cũng nói nhẹ: "master đỏ khoảng một giờ sau" không gồm F02 (`push` cũng nghỉ, không ai thấy) và F03 (mọi PR hồ sơ đỏ theo).
**Vá:** khai đủ các vế, sửa đoạn hệ quả theo phần còn lại sau khi vá F02 và F03; thêm một bước `echo` lý do ở hai job, sửa chú thích.

### F08 · `loi-khai-rong-hon-phep-do` · P3
**Chỗ:** M5, A9, mục 8 "T4 giữ nguyên", mục Hoàn tác.
**Lỗi:** "Mỗi merge vẫn có một lượt đủ" và "`workflow_dispatch` không bao giờ nghỉ bước nào" sai với diff toàn hồ sơ. Đo: `push` với `ops/leases/x.yaml` cho `che_do=duong_nhanh`, `nghi=` rỗng; 8 trong 10 bước vẫn bị `che_do` bỏ (chỉ `phan_loai` và `bien_nhan` chạy). Hành vi này có từ trước, chỉ lời khai sai. A9 sẽ đỏ oan nếu lượt `push` đầu tiên là hồ sơ.
**Vá:** ghi "merge có mã"; dispatch phải chọn `che_do=day_du`; A9 nêu tên bước ngoại lệ `tl selftest (luot PR …)`.

### F09 · `ly-do-khong-khai-sai` · P3
**Chỗ:** điểm (a), (d) mục 3.
**Lỗi:**
- (a) nói `ops/land/` do nhóm `lease` kiểm ở PR có mã. Bảng `lease` không có `ops/land/`. Nơi kiểm thật là `kiem_ho_so_land_test` và `land_evidence_nguon_test` trong `gate-registry` (docstring `kiem_land_evidence`, `kiem_ho_so_land`); `registry-chon-bo` r2 vẫn khai `ops/land/` cho hai bộ ấy nên hiện không hở.
- `t56` dùng ba tệp hồ sơ cụ thể làm mẫu: `ops/reviews/wp461-review-1-codex-verdict.receipt.yaml`, `ops/land/pr1614-…`, `ops/land/pr909-…`. Xoá tệp đầu là `t56` ném lỗi (đọc từ mã, chưa chạy).
- (d) dựa vào "đã land, không sửa" nhưng không dẫn cổng nào giữ điều đó.

**Vá:** sửa lý do (a); khai ba tệp mẫu vào `phan_loai` và `ops/land/pr933-wp929-provenance/` vào `bien_nhan`.

### F10 · `goi-phat-hanh-theo-danh-sach-loai-tru` · P3
**Chỗ:** `_GOI` cho `eol`, `phat_hanh`, `tl`.
**Lỗi:** gói phát hành theo danh sách loại trừ, còn `_GOI` là danh sách cho phép. Đo: tạo `LICENSE`, `pyproject.toml`, `tools/x.py` thì `_release_should_include` trả True cả ba, mà cả 7 nhóm nghỉ. Hôm nay 190/190 tệp trong gói đều khớp `_GOI`, nên chỉ hở với đường dẫn mới. Chưa dựng được ca đỏ; `release-check` và `release-bundle` vẫn chạy.
**Vá:** tệp ở gốc kho hoặc thư mục cấp một không có trong danh sách đã biết thì `nghi` rỗng.

### F11 · `bang-chung-nghiem-thu-vang` · P3
**Chỗ:** mục 7: A1, A2, A5 "trước review", kết quả ở `ket-qua-thu.md`.
**Lỗi:** thư mục gói không có tệp ấy lúc review, nên con số "783 đột biến bị giết" chưa có bằng chứng kèm.
**Vá:** đặt tệp kết quả (lệnh, rc, thời điểm, interpreter) cạnh đặc tả trước lượt sau.

## Bảng lớp

| Lớp | Finding | Mức cao nhất | Cách vá chung | Phép kiểm đóng lớp |
|---|---|---|---|---|
| `bang-phu-thuoc-khai-thieu` | F01, F03, F04, F05 | P1 | Đo lại từng nhóm bằng cây cô lập, bổ sung bảng ở ba chỗ | Tiêu chí mới ở F06: mỗi nhóm xanh trên cây cô lập; bốn phản ví dụ trên không còn cho nhóm tương ứng nghỉ, hoặc có phép kiểm luôn chạy bắt được |
| `bo-chon-tu-mien` | F02 | P1 | `push` và bước `phan_loai` không phụ thuộc riêng vào mã PR | Hai đột biến ở F02 vẫn để bước chạy ở `pull_request` và `push` |
| `nghiem-thu-khong-do-duoc-bang-thieu` | F06 | P2 | Thêm tiêu chí đo thứ thật sự đọc | Bỏ `ops/bash_nen.py` khỏi cả hai bảng thì tiêu chí đỏ |
| `khai-lech-protocol-thieu` | F07 | P2 | Khai đủ từng vế của §10.1 | Đối chiếu từng câu §10.1 với mục 8 |
| `loi-khai-rong-hon-phep-do` | F08 | P3 | Thu hẹp lời khai | `push` hồ sơ cho đúng tập bước đã khai |
| `ly-do-khong-khai-sai` | F09 | P3 | Dẫn đúng cổng thay thế | Mỗi điểm nêu tên cổng và lệnh đo |
| `goi-phat-hanh-theo-danh-sach-loai-tru` | F10 | P3 | Đường dẫn cấp một lạ thì chạy đủ | `LICENSE`, `tools/x.py` cho `nghi` rỗng |
| `bang-chung-nghiem-thu-vang` | F11 | P3 | Nộp tệp kết quả | Tệp có mặt, số khớp |

## Đã kiểm và đạt

- **Bản vá:** `git apply` nguyên văn trên nền; numstat 12/9, 39/1, 153/49 đúng lời khai; `git diff` của bản sao cho đúng băm `a91d699b…`. Trong trần `ADR-0053` (3 tệp, 204 dòng thêm).
- **Ca:** `y01` tới `y17`, `y13b`, `t2151a/b/c`, `t16`, `t17`, `t94d`, `t110`, `t117`, `t140`, `t141`, `tng1`, `tng2` đều rc 0.
- **Răng:** 783 đột biến và 18 cái `ng_*` đúng số khai; cả 18 cái `ng_*` và 5 đột biến YAML bị sửa neo đều bị giết. 8 đột biến tự bịa (bỏ output `nghi`, dùng `nghi` ở job, gắn thẻ cho `py_compile`, output mặc định khác rỗng, bỏ kiểm đường dẫn, hạ chữ thường, thừa tiền tố, bỏ dấu phẩy đầu) đều đỏ.
- **Chốt cũ:** `y09`, `t94d` đổi sang so nguyên văn với bảng viết tay, vẫn chặt về hình dạng; phần nới là nội dung của F02 và F07.
- **Fail-closed (đọc mã và chạy ca):** output rỗng, vắng hay null thì `contains` sai nên bước chạy; `contains` không phân biệt hoa thường, không gây hại vì thẻ không lồng nhau. `chuan-bi` đỏ thì không có check bắt buộc, PR bị chặn. Đổi tên và xoá: mọi lệnh diff dùng `--no-renames`. PR vào nhánh khác chạy hết.
- **A5:** năm hàm `loi_*` và `kiem` trên cây đã vá đều rỗng.
- **K2, K2b:** K2 đọc kết luận job, không đọc bước, nên không đổi. K2b đọc bước của 8 mảnh `gate-cong-cu`, gói không chạm. Lời khai mục 6 về K2b và `TL_GIAM_G5_BO_MOI` đúng với mã.
- **`danh_gia_gate`:** `ops-danh-gia-gate.yml` tự chạy chỉ cho lượt `push`, nên mốc `gate_output` của merge có mã không đổi. Gọi tay trên một lượt PR có bước nghỉ sẽ ra `not_measured: thieu buoc`, nên ghi một câu ở mục 6.
- **Cây cô lập:** `vong_doi_gate` 28/28; `golden-test`, `determinism-audit` rc 0. `ci_phamvi_test` đỏ vì cần `CLAUDE.md`, `ops/`, `docs/`… tồn tại ở gốc; bước `ci_phamvi.py --kiem-bam` luôn chạy phủ chỗ này.
- **Số học mục 1:** tổng tiết kiệm tính lại từ bảng khoảng 5.900 phút, hợp với 5.693 phút khai.

## Chưa đo được

- Số REST ở mục 1 và mục 4 (không gọi GitHub).
- Trọn 783 đột biến; trọn `eol`, `tl`, `bundled-fragment check` trên cây cô lập (dài hơn 2 phút mỗi lệnh). `tl` theo dấu 115 giây đầu rồi đọc mã; `bien_nhan` chạy 113 giây đầu, không thấy đỏ.
- 14 ca `lease` chưa tới lượt và 11 ca quá giờ; các ca cần `actionlint`; `t112`, `t118` quá giờ trên cây cô lập.
- Windows và runner thật của GitHub.

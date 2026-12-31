# Review đặc tả lượt 2 · `wp2195` r2 · #2195

**`changes_requested`** · 0 P0, 0 P1, 1 P2 (`F02`, mang sang từ lượt 1 — `VÁ HỜ`), 1 P3 (`F05`, mới).

Bản sửa `wp2195` r2 trên nền có `#2181` (`93db604e`, blob `09df1547` của `.claude/dev/packet_loop_test.py`) đã **đóng thật** ba trong bốn finding lượt 1:
- **`F01` (`acceptance-observation`, P2 — `ĐÃ VÁ THẬT`):** bỏ hẳn `gian` và `phan_chung` theo sổ `xet_lai_cach_lam` (`issuecomment-8245578011`), để lại đúng 5 lệnh sạch trong `r2/nghiem_thu.py` (`duong --nen`, `duong`, `bien`, `dot_bien`, `ca`); đọc trọn 152 dòng và tự đo 17 bộ đối số sai (`rc=2`) cùng 3 lệnh trên Windows (`bien 0 4`, `dot_bien 0 15`, `duong`) xác nhận **0** chỗ in `ok` hay trả `rc=0` mà không đo gì.
- **`F03` (`windows-path-length-margin`, P3 — `ĐÃ VÁ THẬT`):** cập nhật đúng đỉnh tức thời `140` ký tự sau thư mục tạm cho `gd2065_kep_mgm` (`119` là tệp `.git` hậu-checkout) và `176` ký tự cho `gd2065_sp_n1`.
- **`F04` (`spec-stale-reference`, P3 — `ĐÃ VÁ THẬT`):** sửa `#2065` thành `#2195` ở mục `pham_vi_e` dòng 256.
- Ba điều `cham2181_khoa` đòi soát (ca vắng đỏ và nêu tên; `BoQua` không có `OSError` là tín dụng giả; đối chứng lấy từ bộ gốc) đều giữ đúng; cả `S1`–`S7` của lượt 1 nay đều làm `gd2065_kep_canh` đỏ, và cả hai đột biến mới (`gd2065_t_canh_tu_cham`, `gd2065_t_canh_nuot_loi_nap`) chết đúng lý do.

Tuy nhiên, tự phá và tự đo phát hiện **1 finding P2 còn mở (`F02` — `VÁ HỜ`)** và **1 finding P3 mới (`F05`)**:

1. **`F02` (`guard-clamp-test-coverage`, P2 — mang sang từ lượt 1, `VÁ HỜ`):** Sau khi r2 bỏ `NT gian` và chuyển toàn bộ nhiệm vụ canh nhánh kẹp vào `gd2065_kep_canh` + `cham2181_khoa`, vẫn còn **bốn hàm trợ giúp trực tiếp nằm trên đường quyết định `GIET`** (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`) **không nằm trong `BAM` của `cham2181_khoa`**, đồng thời `gd2065_kep_canh` còn các điểm mù hành vi trên chính các hàm đó (không tiêm lỗi `TemporaryDirectory` vào `_gd_ban_test`; không kiểm đường dẫn cùng độ dài/tệp chép ở `_gd_ban_sp`; không tiêm lỗi ở lượt M2 sau khi G xanh; không kiểm `_gd_nap_goc` trỏ `HERE` hay phân biệt tên ca thật `gd2065_kep_mgm`; `nguyen_ven` dùng cùng đường dẫn thay vì bản sao khác đường dẫn; `KET` thiếu `Chot` bọc `CliSapDo`). Tự đo M3 & M4 chứng minh **5 cách sửa** (`N1`, `N2` trên `_gd_ban_test`; `N3`, `N4` trên `_gd_ban_sp`; `N9` trên `_gd_nap_goc`) đều qua trọn `gd2065_kep_canh` (`SONG`), `cham2181_khoa` (`SONG`), `gd2065_kep_mgm` và mọi lệnh của `r2/nghiem_thu.py` mà vẫn cấp **`GIET` giả**.
2. **`F05` (`spec-change-tracking-precision`, P3 — mới):** Bảng `thay_doi_so_voi_r1` hàng `F01` (dòng 50) ghi *"Hai lệnh `duong`, `bien` giữ nguyên byte như r1"*, trong khi diff thực tế giữa `nghiem_thu.py` (r1) và `r2/nghiem_thu.py` đổi 2 dòng trong hàm `duong()` (dòng 58 và 61) để phù hợp nền `#2181` cho `duong --nen` (đúng như gạch đầu dòng ngay dưới mục đó nêu).

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md`.
- **Kho đọc `GOC\kho` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\kho`):**
  - Exact HEAD SHA: `9b963649673f8ce0f64501def6bbe8016a45b9a1` (khớp yêu cầu).
  - Exact tree hash: `e132afc3d7ec7a9850aa9642a2e272d17e5f7f7d`.
  - Worktree: sạch trước và sau phiên (`git status --short --ignored` rỗng; `is-shallow=false`).
- **Đặc tả:** `ops/specs/wp2195-r2.md`, SHA-256 `b67fe1181ecf6c986d63613907d5ee8d62ab94cfea0d325cf3386729a47ca7fe` (khớp yêu cầu, `25726` byte).
- **Ba tệp kèm trong `kho\ops\specs\wp2195\`** (khớp SHA-256 bảng đặc tả):
  - `noi-dung-r2.patch`: `76226e09663082f87ff23eb3be2080fc0e3b72b2e1bab274bfa9feddc9d1673b` (`21891` byte)
  - `r2/nghiem_thu.py`: `bbf61bc71c03ba495884397bd0a52ceaa4f6bc211f4c729a47fe1ab2edc6bda1` (`8832` byte)
  - `r2/tiem_nen.py`: `b1ecc3e9c61c7e18370687394abc0c2508bd40a8206120f99e9f244877db1ab6` (`2906` byte)
- **Cây chạy `GOC\cay-H3` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\cay-H3`):**
  - Exact HEAD SHA: `93db604e87aa8392ebc9040f594a8249d417687a`, tree `f6fb7628d85a5519f05417dfdd670394c010e65b`, blob `packet_loop_test.py` tại HEAD: `09df15470ff56d7ff64b0bfd33b3b6d031f3e7ff`.
  - Trạng thái: bẩn duy nhất `.claude/dev/packet_loop_test.py`, diff trùng byte `noi-dung-r2.patch` (`21891` byte), `git patch-id --stable`: `dd36f50fe621ee88494da7cf89eb0e6ea09c245a`, `git diff --numstat`: `228` thêm / `7` xoá. Không chỉnh sửa `kho` hay `cay-H3`; chỉ ghi vào `GOC\rv2` và dọn sạch tệp tạm trước khi chốt.
- **Cây sạch `GOC\cay-B3`:** không cấp quyền truy cập trong hộp cát (`Permission denied`); mã nền `93db604e` đối chiếu trực tiếp qua `git -C cay-H3 show HEAD:...`. Commit `continuation_base` `f2745ad606ee57d4f5b1373d442837b263d1bc08` không có trong clone cục bộ (`git cat-file -t` trả 128), nên việc đối chiếu blob của nó với `93db604e` là `KHÔNG ĐO ĐƯỢC` offline.
- **Đối chiếu lời khai `GOC\do3` (chỉ đọc, không chép làm số tự đo):**
  - `do3\kq.txt` gặp `MAT KHOA` ở lượt đầu (`06:06:24Z`); `do3\chay2.ps1` + `do3\kq2.txt` chạy trọn một luồng (`07:22:23Z`–`09:02:22Z`): `nen` 48s (`11/11`: 8 `GIET`, 2 `TIN_DUNG_GIA`, 1 `BO_QUA`), `ca` 581s (`40/40 ca xanh · đỏ {}`), `dotbien0..3` (689s + 1025s + 1109s + 811s: tổng 15/15 đột biến `gd2065_` duy nhất đạt `ok` với nền xanh trọn `3/3`, `4/4`, `4/4`, `4/4` và `BỎ QUA: 0`), `duong` 855s (`44/44`), `bien` 880s (`25/25`); toàn bộ 8 tệp `*.err` đều 0 byte; tổng thời lượng = `5998s ≈ 100,0 phút` (khớp *"tổng khoảng 100 phút"*). `do3\nghiem_thu.py` trùng nội dung `kho\ops\specs\wp2195\r2\nghiem_thu.py`.
  - Phần tự chạy được trong hộp cát (`bien 0 4`: 5/7 `ok`; `dot_bien 0 15`: 2/2 đột biến `ok`, nền 2/3; `duong`: 24/44 `ok`; 12/12 ca không `git push` của A5 `SONG`) khớp 100% với `do3`; các ca dùng `git push` cục bộ (`goi_d4`, `n1_*`, và hàng `git_con_mot_lan` của `gd2065_kep_mgm`) hỏng `rc=128` trong hộp cát ⇒ ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình suy luận rất cao trong phiên chạy; danh tính họ model tự khai theo cấu hình phiên, chưa có biên nhận máy đo độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** `Windows-11-10.0.26300-SP0 AMD64`, Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, `LongPathsEnabled = 0`, `TEMP = C:\Users\<nguoi-dung>\AppData\Local\Temp` (35 ký tự), chạy tuần tự từng lệnh một trong hộp cát chuẩn (không gọi mạng, không bypass sandbox, không gọi `agy`/`codex`, không dừng tiến trình ngoài, không đụng `KHOA.txt`).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding của lượt 1 (`ops/reviews/wp2195-r1-spec-review-1-antigravity/VERDICT.md`, `ops/specs/wp2195/review/verdict_lop/dac_ta-1.json`, trên `wp2195-r1.md` SHA-256 `3e048974...13b9`):

| Finding lượt 1 | `class_slug` | Mức lượt 1 | Nhãn đối chiếu | Bằng chứng tự đo trên `wp2195` r2 (`9b963649`, `cay-H3` `93db604e` + `noi-dung-r2.patch`) |
|---|---|---:|---|---|
| **F01** | `acceptance-observation` | P2 | **ĐÃ VÁ THẬT** | r2 bỏ hẳn hai lệnh `gian` và `phan_chung` (M2: gọi `r2/nghiem_thu.py gian 0 14` và `phan_chung 0 10` đều trả `rc=2` cùng 15 bộ đối số sai khác). Đọc trọn 152 dòng `r2/nghiem_thu.py` và chạy trực tiếp trên Windows (M5 `bien 0 4`, M6 `dot_bien 0 15`, M7 `duong`): cả 5 lệnh còn lại (`duong --nen`, `duong`, `bien`, `dot_bien`, `ca`) đều đòi bằng chứng dương, đủ số dòng, đúng tập lượt trúng và tiền tố lý do bác; không có chỗ nào in `ok` hay trả `rc=0` mà không đo gì (mọi ca đụng `git push` rc 128 trong hộp cát đều ra `LECH`/`rc=1`). **Xét việc bỏ `gian`/`phan_chung` đối với điều đặc tả vẫn hứa:** trên mã bản vá nguyên vẹn, chốt kẹp ở `chay_suite` vẫn giữ trọn hai vế *Điều được hứa* cho cả `sr1985_` và `gd2065_`, nên bản thân chiến lược bỏ script tự kiểm ngoài kho để canh trực tiếp trong bộ test kho (CI) là đóng đúng lớp `acceptance-observation`. Tuy nhiên, mất lượt chạy thực địa của `gian` trên `gd2065_kep_mgm` (như tiêm `mkdtemp ENOSPC` vào `_gd_ban_test`) làm lộ các khoảng trống của bộ canh thay thế trong kho (`gd2065_kep_canh` + `cham2181_khoa`) — phần hở này thuộc lớp `guard-clamp-test-coverage` (`F02`, giữ mở `VÁ HỜ`). |
| **F02** | `guard-clamp-test-coverage` | P2 | **VÁ HỜ** | **Phần đã đóng:** chạy lại đủ `S1`–`S7` của lượt 1 trên `cay-H3` (M3, M4): cả 7/7 đều làm `gd2065_kep_canh` đỏ (`S1`: `GIET`, 1 tổ hợp lệch; `S2`: `GIET`, 7; `S3`: `GIET`, 6 — đã bắt đủ 6 ngoại lệ ngoài `OSError`; `S4a`/`S4b`: `GIET`, 5/50; `S5`: `GIET`, 49; `S6`: `GIET`, 51 — đã bắt đường tự chấm; `S7`: đỏ 49 tổ hợp và kẹp ngoài hạ về `TIN_DUNG_GIA` đúng chiều an toàn). Cả 6 đột biến `gd2065_t_canh_*`, gồm 2 đột biến mới `gd2065_t_canh_tu_cham` (51 lệch, `GIET/M`) và `gd2065_t_canh_nuot_loi_nap` (1 lệch `RuntimeError('gd')`, `GIET/M`), đều chết đúng lý do (M2). **Phần còn hở (giữ `F02`, P2):** `cham2181_khoa` chỉ khoá 3 trong 7 hàm của chốt kẹp (`chay_suite`, `_chay_mot_luot`, `_gd_kep`), để hở hoàn toàn 4 hàm trợ giúp trên cùng đường chấm (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`), đồng thời `gd2065_kep_canh` chưa đo lỗi `TemporaryDirectory` trong `_gd_ban_test`, chưa kiểm chép tệp cùng độ dài đường dẫn và lỗi lượt M2 trong `_gd_ban_sp`, chưa kiểm `_gd_nap_goc` trỏ `HERE` hay phân biệt tên `gd2065_kep_mgm`, dùng cùng đường dẫn cho `nguyen_ven` và thiếu `Chot` bọc `CliSapDo`. Tự đo M3 & M4: 5 cách sửa (`N1`, `N2` trên `_gd_ban_test`; `N3`, `N4` trên `_gd_ban_sp`; `N9` trên `_gd_nap_goc`) đều qua cả `gd2065_kep_canh` (`SONG`), `cham2181_khoa` (`SONG`), `gd2065_kep_mgm` và mọi lệnh `r2/nghiem_thu.py` mà vẫn cấp **`GIET` giả**. |
| **F03** | `windows-path-length-margin` | P3 | **ĐÃ VÁ THẬT** | `wp2195-r2.md` (dòng 51 và dòng 71) đã sửa rõ đỉnh tức thời của `gd2065_kep_mgm` là `140` ký tự sau thư mục tạm (ghi rõ `119` là tệp `.git` còn lại sau bước `checkout`) và `gd2065_sp_n1` là `176` ký tự (còn dư ≥43 ký tự trên `windows-latest`). Diff `noi-dung-r1.patch` vs `noi-dung-r2.patch` xác nhận `_gd_kep_mgm`, `_gd_ban_sp`, `_gd_ban_test` không đổi byte nào nên cấu trúc độ dài đường dẫn giữ nguyên. |
| **F04** | `spec-stale-reference` | P3 | **ĐÃ VÁ THẬT** | `wp2195-r2.md` mục `pham_vi_e` dòng 256 đã sửa `#2065` thành `#2195`. Rà trọn tệp `wp2195-r2.md`: không còn chỗ nào ghi nhầm `#2065` ngoài hai tham chiếu lịch sử chính đáng (dòng 35 và dòng 87). |

---

## Bảng đo thực tế

Mọi lệnh Python chạy tuần tự từng lệnh một với `PYTHONPATH=cay-H3\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `python -W ignore`.

| # | Mục tiêu | Lệnh rút gọn | rc | Phân loại & kết quả tự đo |
|---|---|---|---:|---|
| M1 | Preflight SHA, tree, băm tệp, A1, OID trần, classifier, băm 6 hàm khoá, `LongPathsEnabled`, Ruff, diff r1–r2 | `git -C kho rev-parse HEAD`, `HEAD^{tree}`, `status --short --ignored`; SHA-256 `wp2195-r2.md` & 3 tệp kèm; `git -C cay-H3 diff HEAD \| git patch-id --stable`; `--numstat`; kiểm OID ADR-0055/0053; `_tinh_lop_tu_write_set`; SHA-256 6 hàm khoá B & H; `winreg` `LongPathsEnabled`; `python -m ruff --version`; diff `wp2195-r1.md` vs `r2.md` & `r1/nghiem_thu.py` vs `r2/nghiem_thu.py` | 0 (git/py) / 1 (ruff) / 128 (`f2745ad6`) | `passed`: `kho` `9b963649...b9a1` (tree `e132afc3...7f7d`, sạch, `is-shallow=false`); `wp2195-r2.md`=`b67fe118...a7fe`; 3 tệp kèm khớp SHA-256; `cay-H3` HEAD `93db604e...687a` (tree `f6fb7628...e65b`, blob `09df1547...e7ff`), diff trùng byte `noi-dung-r2.patch` (`21891` byte), `patch-id=dd36f50fe621ee88494da7cf89eb0e6ea09c245a`, `numstat=228 7`; OID ADR-0055 (`0/128/True`), ADR-0053 (`0/128/True`); classifier=`sensitive`; 6 băm `cham2181_khoa` khớp H (`cham_dot_bien`, `_legacy_main`, `_phan_loai_giet` trùng B từng byte); `LongPathsEnabled=0`, `TEMP` dài 35; **phát hiện `F05` (P3):** `r2/nghiem_thu.py` đổi 2 dòng trong `duong()` trái câu "giữ nguyên byte" dòng 50. `KHÔNG ĐO ĐƯỢC`: `ruff` (`No module named ruff`); `f2745ad6` vắng trong clone cục bộ (`rc=128`) |
| M2 | Số đếm B & H, AST, `ci.yml`, 12 ca A5 không `git push`, 15 mỏ neo `gd2065_*`, 6 đột biến `gd2065_t_canh_*`, 3 `t2188_*`, 3 `t2181_*`, 25 mỏ neo `BIEN`, 17 đối số sai (`rv2/probe1.py`, 7m34s) | `python -W ignore rv2\probe1.py` | 0 (tổng) / 2 (17/17 đối số sai) | `passed`: B=`2120` ca (`29` `sr1985_`), `2418` đột biến (`0` nhắm `sr1985_`); H=`2122` ca (`29` `sr1985_`, `2` `gd2065_`, `2` `moc_`, `2` `trung2188_`, `5` `cham2181_` = `40` ca A5), `2433` đột biến (`11` `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST`, `4` `gd2065_sp_*`); AST OK 3/3; `ci.yml` ghim `ruff==0.17.8`; 12/12 ca không `git push` (`gd2065_kep_canh`, `sr1985_n2_*`, `sr1985_tiem_loi_git`, `moc_*`, `trung2188_*`, `cham2181_*`) trả `SONG` (`None`); 15/15 mỏ neo `gd2065_*` khớp duy nhất (`counts=[1]`); 6/6 `gd2065_t_canh_*` (`khong_kep` 50 lệch, `khong_doi_lop` 50, `lap_gia` 5, `nap_hong_giet` 7, **`tu_cham` 51 `GIET/M`**, **`nuot_loi_nap` 1 `RuntimeError('gd')` `GIET/M`**), 3/3 `t2188_*` & 3/3 `t2181_*` đều chết `GIET` đúng lý do; 25/25 mỏ neo `BIEN` khớp; 17/17 đối số sai (gồm `gian 0 14`, `phan_chung 0 10`) trả `rc=2` |
| M3 | Chạy lại `S1`–`S7` lượt 1 và săn 17 phép phá mới `N1`–`N14` trên bản sao `cay-H3` (`rv2/probe2_sabotage.py`, 9m00s) | `python -W ignore rv2\probe2_sabotage.py` | 0 | **Xác nhận đóng `S1`–`S7` & phát hiện `F02` (`VÁ HỜ`, P2):** `S2`–`S6` trả `GIET` trên `gd2065_kep_canh` (`7, 6, 5/50, 49, 51` lệch), `S7` đỏ `49` lệch → `TIN_DUNG_GIA` an toàn (`S1` gặp lỗi đọc thoáng qua ở lượt chung và được chạy riêng xác nhận tại M4). **Phát hiện lọt cả `gd2065_kep_canh=SONG` lẫn `cham2181_khoa=SONG`:** `N1`, `N2` (`_gd_ban_test`), `N3`, `N4`, `N11` (`_gd_ban_sp`), `N9`, `N14` (`_gd_nap_goc`), `N10` (`_gd_ban_test`), `N6b` (`_gd_doi` `type is str`), `N7a` (`_gd_ban_test` G `phan`); đồng thời `N5` (`goc == mut`), `N8` (`gd2065_` bỏ `not _co_sap_do`), `N12` (lỗi M2 trong `_gd_kep`), `N13` (return sớm trong `chay_suite`) lọt `gd2065_kep_canh=SONG` (chỉ bị `cham2181_khoa=GIET` bắt) |
| M4 | Xác minh `S1` riêng lẻ & bằng chứng `GIET` giả chạy được cho `N1`, `N2`, `N3`, `N4`, `N9`, kiểm `N11` (`rv2/probe3_verify.py`, 2m36s) | `python -W ignore rv2\probe3_verify.py` | 0 | **`S1` xác nhận đóng (`GIET`, 1 tổ hợp lệch `sr1985_thu` nguyên vẹn)**; **chứng minh `F02` (`VÁ HỜ`, P2) bằng 5 phép `GIET` giả chạy được (cả 5 đều `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`):** `N1` → `GIET` dưới `mkdtemp ENOSPC` kéo dài; `N2` → `GIET` khi G gặp `mkdtemp ENOSPC`; `N3` → `GIET` trên lỗi đường dẫn (`lens=[91, 83, 91]`) trong khi `cay-H3` sạch (`lens=[91, 97, 97]`) trả `TIN_DUNG_GIA`; `N4` → `GIET` khi M2 gặp `copyfile ENOSPC`; `N9` → `GIET` dưới một sự cố đơn lẻ trên `gd2065_kep_mgm` |
| M5 | **Mục 5 — A3 mảnh 0/4** (`r2/nghiem_thu.py bien 0 4`, 4m18s) | `PYTHONPATH=cay-H3\.claude\dev python -W ignore kho\ops\specs\wp2195\r2\nghiem_thu.py bien 0 4` | 1 | 5/5 biến thể không `git push` (`A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`) đạt **`ok` (`GIET`)**; 2/2 biến thể `n1_*` (`D07`, `D13`) `LECH` (`TIN_DUNG_GIA`, `CliSapDo: ... git push ... 128`) → `TONG: 5/7`, `rc=1` (hành vi thật `D07`, `D13`: `KHÔNG ĐO ĐƯỢC`) |
| M6 | **Mục 5 — A4 mảnh nhỏ 0/15** (`r2/nghiem_thu.py dot_bien 0 15`, 2m48s) | `PYTHONPATH=cay-H3\.claude\dev python -W ignore kho\ops\specs\wp2195\r2\nghiem_thu.py dot_bien 0 15` | 1 | Nền `['gd2065_kep_canh', 'gd2065_kep_mgm', 'sr1985_tiem_loi_git']`: `2/3 đạt · BỎ QUA: 0` (`gd2065_kep_canh` và `sr1985_tiem_loi_git` xanh; `gd2065_kep_mgm` đỏ ở `git_con_mot_lan` vì `git push` 128 trong hộp cát, bị kẹp trả `bản nguyên vẹn`); **2/2 đột biến `ok`** (`gd2065_t_canh_khong_kep` và `gd2065_sp_i`, mỗi đột biến `giết 1 ca đích · 3 đối chứng khác họ còn sống`), `AC 18`/`AC 19` `ok` (`78/78`) → `TONG: rc=1 · nền xanh trọn: False · 2/2 đột biến ok · thiếu []` (hành vi thật `gd2065_kep_mgm` phần `git push`: `KHÔNG ĐO ĐƯỢC`) |
| M7 | **Mục 5 — A2** (`r2/nghiem_thu.py duong` trọn 44 dòng, 7m06s) | `PYTHONPATH=cay-H3\.claude\dev python -W ignore kho\ops\specs\wp2195\r2\nghiem_thu.py duong` | 1 | 24/24 dòng không `git push` (`git_bo_thu N2`, `boqua N2/I`, `boqua_os N2`, `git N2/I` × `[]`, `[1]`, `[1,2]`, `[1,2,3]`) đều **`ok`** (6 `SONG`, 3 `BO_QUA [1]`, 15 `TIN_DUNG_GIA` khớp lượt và tiền tố lý do); 20/20 dòng `goi_d4` & `n1_*` `LECH` (`TIN_DUNG_GIA []`, `CliSapDo: ... git push ... 128`) → `TONG: 24/44`, `rc=1` (hành vi thật 20 dòng sau: `KHÔNG ĐO ĐƯỢC`) |
| M8 | Sạch cây & `kiem-verdict` | Dọn sạch tệp/thư mục tạm trong `rv2`; kiểm `git status --short --ignored` trên `kho` & `cay-H3`; `python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2195\review\verdict_lop\dac_ta-1.json rv2\dac_ta-2.json` | 0 | `passed`: `kho` sạch hoàn toàn; `cay-H3` giữ nguyên duy nhất `.claude/dev/packet_loop_test.py` cùng `patch-id=dd36f50f...245a`; `rv2` chỉ chứa `VERDICT.md` và `dac_ta-2.json`; `kiem-verdict` hợp lệ `rc=0` |

Tóm tắt trạng thái đo tách biệt:
- **`passed`:** M1 (trừ Ruff và `f2745ad6`), M2, M3/M4 (đóng `S1`–`S7`), 5/7 hàng `bien 0 4` (M5), 2/2 đột biến và 2/3 ca nền `dot_bien 0 15` (M6), 24/44 hàng `duong` (M7), M8.
- **`failed` (phát hiện lỗi thực tế của r2):** M3 & M4 (5 cách sửa `N1`, `N2`, `N3`, `N4`, `N9` trên 3 hàm trợ giúp không khoá trong `cham2181_khoa` đều qua `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG` và cấp `GIET` giả ⇒ **`F02` `VÁ HỜ`, P2**); M1 (diff `r1/nghiem_thu.py` vs `r2/nghiem_thu.py` cho thấy `duong()` đổi 2 dòng trái câu "giữ nguyên byte" ở dòng 50 ⇒ **`F05`, P3**). *(Mã thoát `rc=1` ở M5, M6, M7 do `git push` trong hộp cát.)*
- **`skipped`:** 0.
- **`not_run`:** `duong --nen` (`cay-B3` không đọc được trong hộp cát), 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 14 mảnh `dot_bien` (`1..14 / 15`), `NT ca` trọn 40 ca (đã chạy 12/12 ca không `git push` tại M2), A7, A8.
- **`KHÔNG ĐO ĐƯỢC`:** hành vi thật các ca dùng `_d1106_kho` (`git push`: `goi_d4`, `n1_*`, 5/14 hàng của `gd2065_kep_mgm`) trong hộp cát AppContainer Windows (`rc=128`); bare Ruff lint A6 (`No module named ruff`); blob của `continuation_base` `f2745ad6` (vắng trong clone cục bộ, `rc=128`); trạng thái trực tuyến GitHub (Issue `#2195`, sổ `issuecomment-8245578011`, PR `#2207`, CI master `f2745ad6`, người giữ lease).

---

## Kiểm tra chi tiết: `gd2065_kep_canh`, `cham2181_khoa`, bản vá, `r2/nghiem_thu.py` và A1–A8

### 1. Khẳng định "vét cạn 7 kết cục" của `gd2065_kep_canh` và luật `GIET`

- **Ở biên giá trị trả về của `_chay_mot_luot` cho `sr1985_` và `gd2065_`:** `_chay_mot_luot` chỉ trả đúng **4** kiểu giá trị Python trong `ket[ten]`: `None` (`SONG`), `BoQua` (`BO_QUA`), `_TinDungGia` (`TIN_DUNG_GIA`), và `str` thuần (`GIET`). Bảy phần tử `KET` của `_gd_kep_canh` (`""`, `"do"`, `"ten_khac"`, `"loai_khac"`, `"sap"`, `"boqua"`, `"boqua_os"`) phủ đủ cả 4 kiểu trả về ấy (49 tổ hợp `g × m2` khi `m1 == "do"`, 6 trường hợp `m1 != "do"` cho mỗi nhóm = 110 lượt, cộng 3 lượt nguyên vẹn/tệp thiếu và 14 lượt ngoại lệ nạp/chép = 127 lượt).
- **Nhưng ở biên nhánh ngoại lệ đầu vào của `_chay_mot_luot` và các hàm trợ giúp của chốt kẹp, khẳng định "vét cạn" còn hở các nhánh sau:**
  1. `ChotB4(ten, ...)` / `ChotSr1985(ten, ...)` mang `CliSapDo` trong `__cause__`/`__context__` (`_co_sap_do(ex) == True`): `sr1985_cham_ha_tang` kiểm cho `sr1985_`, **chưa ca nào kiểm cho `gd2065_`** (`N8`: gỡ `not _co_sap_do(ex)` riêng nhánh `gd2065_` vẫn cho `gd2065_kep_canh = SONG`, M3; chỉ `cham2181_khoa` bắt được). Tương tự, `cham2181_boqua` chỉ đặt `sr1985_x` trong `ho`, chưa có `gd2065_x`, và `KET` chưa có `BoQua` mang `CliSapDo` hay `Chot` sai họ/lớp con.
  2. Ngoại lệ ngoài khối `try:` của `_chay_mot_luot` (`d.mkdir` ném `OSError`, hoặc `BaseException` như `SystemExit`): `_chay_mot_luot` không trả dict mà ném thẳng ra ngoài (ở M1 thì `chay_suite` sập, không cấp `GIET`; ở G/M2 thì `Exception` bị `_gd_kep` bắt thành `_TinDungGia("kẹp M–G–M hỏng: ...")`).
  3. **Luật `GIET` trong 127 lượt chấm:** đúng về mặt đại số trên 127 lượt được dựng, nhưng bỏ sót bốn vế vận hành quan trọng của G1:
     - *Hai bản trùng byte khác đường dẫn:* cả hai hàng `nguyen_ven` đều truyền **đúng cùng một `Path`** (`goc` cho `gd2065_thu`, `CANONICAL` cho `sr1985_thu`), nên đổi `goc.read_bytes() == mut.read_bytes()` thành `goc == mut` (`N5`) vẫn cho `gd2065_kep_canh = SONG` (M3; chỉ `gd2065_kep_mgm` hàng `nguyen_ven` và `cham2181_khoa` bắt).
     - *Lỗi bước kẹp bên trong `_gd_ban_test` và lượt M2 của `_gd_ban_sp`:* `nap` chỉ tiêm lỗi vào `_gd_nap_goc` (cho `gd2065_thu`) và lần gọi đầu `shutil.copyfile` = lượt G (cho `sr1985_thu`), không bao giờ tiêm lỗi vào `tempfile.TemporaryDirectory` của `_gd_ban_test` (`N1`, `N2` lọt trọn) hay lượt M2 của `_gd_ban_sp` (`N4`, `N12` lọt).
     - *Đường dẫn G và M2 cùng độ dài ở `_gd_ban_sp`:* `gd2065_kep_canh` chỉ kiểm `x.script.read_bytes() == CANONICAL.read_bytes()`, không kiểm tệp đã chép vào thư mục tạm mới `d` hay hai lượt G/M2 có đường dẫn bằng nhau (`N3` lọt trọn cả bộ test lẫn NT).
     - *`_gd_nap_goc` nạp đúng `HERE / "packet_loop_test.py"` và đơn ca trong `CASES`:* `N14` (`Path(__file__)`) và `N9` (lách theo tên `"gd2065_kep_mgm"`) đều cho `gd2065_kep_canh = SONG` và `cham2181_khoa = SONG`; `N13` (return sớm trong vòng `for` của `chay_suite`) lọt `gd2065_kep_canh` vì `CASES` chỉ có 1 ca.

### 2. Soát ca `cham2181_khoa` và ba điều ca ấy đòi

- Cả 6 băm trong `BAM` khớp chính xác SHA-256 của 6 hàm ở `cay-H3` (M1, M2: `cham2181_khoa` trả `SONG`), và 3 đột biến `t2181_boqua_ve_str`, `t2181_khoa_dieu_kien_hiem`, `t2181_khoa_gan_lai` đều chết đúng lý do (M2).
- **Ba điều ca đòi soát trước khi đổi băm:**
  1. *Ca vắng vẫn đỏ và nêu tên:* **ĐÚNG.** `cham_dot_bien` (`d8e71610...`) và `_legacy_main` (`6db3bd1d...`) không đổi một byte so với nền `93db604e`; `chay_suite` chỉ cập nhật khoá sẵn có trong `ket.items()`, không thêm/xoá khoá; `cham2181_cham` và `cham2181_dau_cuoi` đều `SONG` (M2).
  2. *`BoQua` không có `OSError` vẫn là tín dụng giả:* **ĐÚNG.** Nhánh `except BoQua` trong `_chay_mot_luot` giữ nguyên vẹn (`_TinDungGia("BỎ QUA không có OSError đo được: ...")`); `chay_suite` chỉ kẹp khi `_phan_loai_giet(v) == "GIET"`, nên M1 giữ nguyên `_TinDungGia`, còn ở G hay M2 đều bị `_gd_kep` bác thành `_TinDungGia`; `cham2181_boqua` xanh và `t2181_boqua_ve_str` chết (M2).
  3. *Đối chứng vẫn lấy từ bộ gốc:* **ĐÚNG.** `_legacy_main` không đổi một byte (`doi_chung = _doi_chung_khac_ho(phai_chet) + ...`); `cham2181_dau_cuoi` xanh (M2) và `dot_bien 0 15` xác nhận 3 đối chứng khác họ còn sống (M6).
- **Khoảng hở của chính `cham2181_khoa` ở bản vá này (`F02`):** docstring của ca khẳng định *"Khoá nguyên văn … các hàm quyết định một đột biến được tính là gì: không bộ thử nào liệt kê hết mọi điều kiện có thể thêm vào"*. Bản vá tách đường kẹp thành 7 hàm, nhưng chỉ thêm `_chay_mot_luot` và `_gd_kep` vào `BAM`, **bỏ lại 4 hàm trợ giúp quyết định trực tiếp `GIET`** là `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi` ngoài vòng khoá.

### 3. Đọc trọn bản vá `noi-dung-r2.patch` và `r2/nghiem_thu.py`

- **Chỗ in `ok` / trả `rc=0` mà không đo gì trong `r2/nghiem_thu.py`:** **0 chỗ.** Cả 5 lệnh (`duong --nen`, `duong`, `bien`, `dot_bien`, `ca`) đều kiểm bằng chứng dương, đủ số dòng và mã thoát khớp (`rc=2` ở 17/17 đối số sai, M2). Lưu ý `dot_bien` cố tình luôn kèm `gd2065_sp_i` trong `chon` để vòng `M.chay` có ít nhất một lượt `T.chay_suite` (do đột biến test chạy trên module mới `suite`), tránh lỗi đếm `dem[1] == 0`.
- **Đường làm mất điểm một lần giết thật (đều rơi về `TIN_DUNG_GIA`, đúng chiều an toàn đã khai):** sự cố rơi vào lượt G (`bản gốc cũng đỏ`); sự cố rơi vào lượt M2 biến chốt đỏ thành `_TinDungGia`/`BoQua` (`đỏ không lặp lại`); lỗi I/O ngay ở bước kẹp (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `read_bytes`); truyền nhầm `script` trùng byte `CANONICAL` (đã ghi ở *Cách dùng cho reviewer*).
- **Đối chiếu *Điều được hứa*, L1, L2:** trên mã bản vá nguyên vẹn, hai vế *Điều được hứa* đứng vững; giới hạn L1 ($p^2(1-p) \le 4/27 \approx 14,8\%$ tại $p=2/3$) và L2 khớp chính xác mô hình kẹp M–G–M.

### 4. Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, `thay_doi_so_voi_r1`, trần, `pham_vi_e`, *Việc của Executor* và diff r1–r2

- **A1–A8 & số đếm:** A1 (`dd36f50fe621ee88494da7cf89eb0e6ea09c245a`, 1 tệp `+228/−7`), A2 (`11` cặp, `44/44`, `--nen`: 8 `GIET`, 2 `TIN_DUNG_GIA`, 1 `BO_QUA`), A3 (`25` biến thể), A4 (`15` đột biến `gd2065_`: 11 `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST` + 4 `gd2065_sp_*`), A5 (`NT ca`: 40 ca = 29 + 2 + 2 + 2 + 5), A6 (Ruff `F` bản ghim CI `0.17.8`), A7 (sau approve theo `ADR-0072` Q1), A8 (M3 + M9 trước merge). Số đếm nền B (`2120` ca, `29` `sr1985_`, `2418` đột biến, `0` nhắm `sr1985_`) và H (`2122` ca, `2433` đột biến) khớp tự đo M2.
- **`hinh_dang_ke_thua`:** 6 lớp kế thừa từ `wp2065` (mỗi lớp vào `wp2195` là 2) và bảng đếm sau lượt 1 (`acceptance-observation`: 3 kèm sổ `issuecomment-8245578011`; `guard-clamp-test-coverage`, `windows-path-length-margin`, `spec-stale-reference`: 1) khớp chính xác `dac_ta-1.json` của `wp2195` và `dac_ta-1..3.json` của `wp2065`.
- **Trần & *Việc của Executor* & `pham_vi_e`:** 3 dòng khai trần đầu đặc tả qua đủ 3 phép kiểm OID `ADR-0055`/`ADR-0053` (M1); `+228` dòng thêm nằm trong trần `ADR-0053` (≤6 tệp / ≤450 dòng); classifier `_tinh_lop_tu_write_set` trả `sensitive` (M1); *Việc của Executor* giữ đủ P0 + chạy A1–A6 ngoài hộp cát `agy`; `pham_vi_e` đúng `#2195`, không chạm E4/E5.
- **So diff r1 với r2:** mọi đổi mã và đặc tả đều khớp `thay_doi_so_voi_r1`, **trừ một chỗ khai sai byte** (`F05` P3): hàng `F01` bảng `thay_doi_so_voi_r1` ghi *"Hai lệnh `duong`, `bien` giữ nguyên byte như r1"*, trong khi diff thực tế cho thấy thân hàm `duong()` đổi 2 dòng cho `duong --nen` trên nền `#2181`.

---

## Finding

### F02 · `guard-clamp-test-coverage` · **P2** *(mang sang từ lượt 1 — `VÁ HỜ`; lần tính tích luỹ: 2)*

- **Vị trí:** `ops/specs/wp2195/noi-dung-r2.patch` (`.claude/dev/packet_loop_test.py` dòng 9366–9391: `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`; dòng 21865–21933: `_gd_kep_canh` và bảng `MUTANTS`; dòng 23810–23823: `case_cham2181_khoa`).
- **Nguyên nhân lớp & quét cả lớp:** r2 chuyển toàn bộ nghĩa vụ canh chốt kẹp từ `NT gian`/`phan_chung` vào bộ test trong kho (`gd2065_kep_canh` + `cham2181_khoa` + `MUTANTS`), đã đóng sạch `S1`–`S7` của lượt 1, **nhưng để hở một nửa đường quyết định `GIET`** trên hai mặt cùng gốc:
  1. **`cham2181_khoa` bỏ sót 4 hàm trợ giúp trên đường chấm (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`):** bản vá chỉ khoá băm 3 trong 7 hàm của chốt kẹp (`chay_suite`, `_chay_mot_luot`, `_gd_kep`), nên bất kỳ sửa đổi/hồi quy/điều kiện lách nào nằm trong bốn hàm còn lại đều qua `cham2181_khoa` (`SONG`).
  2. **`gd2065_kep_canh` không phủ hành vi của bốn hàm trợ giúp và bốn vế biên:**
     - **Lỗi `TemporaryDirectory` trong `_gd_ban_test` (`N1`, `N2`):** `gd2065_kep_canh` chỉ tiêm 7 ngoại lệ vào `_gd_nap_goc`, không bao giờ tiêm lỗi vào `tempfile.TemporaryDirectory` bên trong `_gd_ban_test`. Nếu `_gd_ban_test` nuốt `OSError` trả `None` (`N2` — lỗi phòng thủ dọn tệp tự nhiên) hoặc bắt `Exception` trả `None if la_goc else "ChotB4: fake"` (`N1`), thì khi lượt G (hoặc G & M2) gặp `mkdtemp ENOSPC`, chốt kẹp cấp **`GIET` giả** mà **cả `gd2065_kep_canh`, `cham2181_khoa`, `gd2065_kep_mgm` lẫn mọi lệnh `r2/nghiem_thu.py` đều xanh**.
     - **Không kiểm chép tệp / đường dẫn cùng độ dài và lỗi lượt M2 trong `_gd_ban_sp` (`N3`, `N4`, `N12`):** xoá đúng 1 dòng `(d / Path(script).name).write_bytes(ban.read_bytes())` và truyền thẳng `ban` vào `_chay_mot_luot(ban, d, {ten})` (`N3`) phá bất biến G1 (*"lượt G và lượt M thứ hai có đường dẫn cùng độ dài, chỉ khác nội dung tệp ấy"*) — G chạy trên `HERE/packet_loop.py` còn M1/M2 chạy trên `mut_dir/packet_loop.py` — nhưng qua trọn `gd2065_kep_canh`, `cham2181_khoa`, `gd2065_kep_mgm` và mọi lệnh NT; khi đường dẫn `mut_dir` dính sự cố mà `HERE` không dính, `N3` cấp **`GIET` giả** trong khi bản sạch `cay-H3` trả `TIN_DUNG_GIA`. Tương tự, `gd2065_kep_canh` chỉ tiêm lỗi `shutil.copyfile` ở lượt G (lần gọi đầu), không bao giờ tiêm lỗi ở lượt M2 sau khi G xanh (`N4` qua trọn toàn bộ test + NT và cấp `GIET` giả khi M2 gặp `ENOSPC`).
     - **Không kiểm `_gd_nap_goc` trỏ `HERE` hay không bị lách theo tên `gd2065_kep_mgm` (`N9`, `N14`):** `gd2065_kep_canh` gọi `_gd_nap_goc()` trước khi đổi `__file__` và chỉ chạy ca giả `"gd2065_thu"`, không khoá `_gd_nap_goc` trong `cham2181_khoa`. Sửa `_gd_nap_goc` nạp `Path(__file__)` (`N14`) qua cả `gd2065_kep_canh` lẫn `cham2181_khoa` (chỉ lộ ở `dot_bien`); sửa `_gd_nap_goc` bỏ kẹp khi `v1` mang `"gd2065_kep_mgm"` (`N9`) qua trọn `gd2065_kep_canh`, `cham2181_khoa`, `gd2065_kep_mgm` lẫn mọi lệnh `r2/nghiem_thu.py` (kể cả 15/15 `dot_bien`) và làm một sự cố đơn lẻ trên `gd2065_kep_mgm` thành **`GIET` giả**.
     - **Ba điểm mù phụ trên hàm đã khoá (lọt `gd2065_kep_canh` nếu chỉ xét ca canh):** `nguyen_ven` truyền cùng `Path` (`goc`/`CANONICAL`) thay vì bản sao khác đường dẫn (`N5` `if goc == mut:` ⇒ `SONG`); `KET` thiếu `Chot` bọc `CliSapDo` (`N8` gỡ `not _co_sap_do` cho `gd2065_` ⇒ `SONG`); `CASES` chỉ có 1 ca (`N13` return sớm trong vòng `for` của `chay_suite` ⇒ `SONG`).
- **Hậu quả cụ thể:** Cả lỗi hồi quy tự nhiên (`N2` trong `_gd_ban_test`, `N3` trong `_gd_ban_sp`) lẫn sửa đổi phá kẹp có chủ đích (`N1`, `N4`, `N9`) trên các hàm trợ giúp của chốt kẹp đều cấp **`GIET` giả** dưới sự cố hạ tầng đơn lẻ mà **toàn bộ bộ test của kho (CI, `gd2065_kep_canh`, `gd2065_kep_mgm`, `cham2181_khoa`) lẫn mọi lệnh `r2/nghiem_thu.py` đều không phát hiện**.
- **Cách tái hiện chạy được (đã chạy độc lập tại M3 & M4 trong `rv2`, tất cả đều cho `{'gd2065_kep_canh': 'SONG', 'cham2181_khoa': 'SONG'}` và ra `GIET` giả):**
  1. **`N2` (`_gd_ban_test` nuốt `OSError` trả `None`):** bọc `with tempfile.TemporaryDirectory(...)` trong `try: ... except OSError: return None` ⇒ `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`; khi lượt G gặp `OSError(28, "ENOSPC")` ở `TemporaryDirectory` còn M1/M2 đỏ `ChotB4` ⇒ `chay_suite` trả **`GIET`** (`ChotB4: ('gd2065_fake', 'sustained glitch')`).
  2. **`N3` (`_gd_ban_sp` bỏ chép `ban` vào `d`):** xoá dòng `(d / Path(script).name).write_bytes(ban.read_bytes())`, đổi `d / Path(script).name` thành `ban` ⇒ `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`; chạy cùng ca nhạy độ dài đường dẫn trên bản trung tính (`lens=[91, 83, 91]`): `N3` trả **`GIET`**, trong khi `cay-H3` sạch (`lens=[91, 97, 97]`) trả **`TIN_DUNG_GIA`**.
  3. **`N1` (`_gd_ban_test` bắt `Exception` trả `None if la_goc else "ChotB4: fake"`):** `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`; dưới `TemporaryDirectory` ném `OSError(28, "ENOSPC")` kéo dài qua G & M2 ⇒ `chay_suite` trả **`GIET`**.
  4. **`N4` (`_gd_ban_sp` bắt `Exception` lượt M2 trả `"ChotSr1985: fake"`):** `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`; khi M1 gặp glitch và lượt M2 gặp `shutil.copyfile` `OSError(28, "ENOSPC")` ⇒ `chay_suite` trả **`GIET`**.
  5. **`N9` (`_gd_nap_goc` bỏ kẹp cho `"gd2065_kep_mgm"`):** `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`; một sự cố đơn lẻ trên `gd2065_kep_mgm` trả ngay **`GIET`**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `case_cham2181_khoa`, `_gd_kep_canh` và `MUTANTS` trong `.claude/dev/packet_loop_test.py` (`noi-dung-r2.patch` → r3), cập nhật số liệu/băm/diff tương ứng ở đặc tả và `nghiem_thu.py` (`dot_bien`).
  - *Vá thế nào:*
    1) **Đóng lớp ở tầng khoá băm (`cham2181_khoa`):** thêm đủ 4 hàm `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi` vào `BAM` (cùng 6 hàm hiện có thành 10 hàm) và đổi phép gán `_gd_nap_goc` trong `_gd_kep_canh` sang `globals()["_gd_nap_goc"]` (giống đúng cách dòng 21891 đã làm cho `_gd_kep`) để không dính chốt `gan`.
    2) **Đóng lớp ở tầng hành vi (`_gd_kep_canh`):**
       - thêm lượt tiêm ngoại lệ (`OSError`, `RuntimeError`) vào `tempfile.TemporaryDirectory` cho `gd2065_thu` (đòi `TIN_DUNG_GIA` + `"kẹp M–G–M hỏng: "` + `"M"`), chặn `N1`/`N2`;
       - ở `sr1985_thu`, ghi nhận `x.script` qua các lượt và đòi `x.script.parent == x.tmp.parent` cùng `len(str(G_script)) == len(str(M2_script))` (chặn `N3`), cộng một lượt tiêm `shutil.copyfile` hỏng **ở lượt M2** sau khi G xanh (đòi `TIN_DUNG_GIA` + `"kẹp M–G–M hỏng: "` + `"MG"`, chặn `N4`/`N12`);
       - đổi hai hàng `nguyen_ven` sang dùng **tệp tạm riêng có nội dung trùng byte** với `goc` / `CANONICAL` (chặn `N5`), thêm một trường hợp `Chot(ten) from CliSapDo` vào `KET` (chặn `N8`), và khẳng định `Path(o.__file__) == goc` (chặn `N14`);
       - thêm 1–2 đột biến mới trong `MUTANTS` (`gd2065_t_canh_ban_sp_khong_chep` cho `N3`, và `gd2065_t_canh_ban_test_nuot_loi` cho `N2`) để chứng minh chốt mới có răng.
  - *Ca test khoá nó:* Chạy lại `N1`, `N2`, `N3`, `N4`, `N5`, `N8`, `N9`, `N12`, `N14`: tất cả phải bị `gd2065_kep_canh` và/hoặc `cham2181_khoa` bắt đỏ (`GIET`), đồng thời mọi đột biến `gd2065_*` đều `ok` trong `NT dot_bien` và `cham2181_khoa` vẫn xanh.
  - *Bản vá này có thể đẻ ra gì:* Đổi `noi-dung-*.patch` sẽ đổi `patch-id`, `numstat` (khoảng +20 tới +35 dòng, vẫn rất xa trần 450 của `ADR-0053`), số đột biến trong `dot_bien` (`assert len(moi) == ...` và `manh(a, ...)`), và đòi chạy lại A1–A6 trên revision mới.

---

### F05 · `spec-change-tracking-precision` · **P3** *(mới)*

- **Vị trí:** `ops/specs/wp2195-r2.md` (mục `thay_doi_so_voi_r1`, dòng 50).
- **Vấn đề:** Ô `cách xử lý ở r2` hàng `F01` ghi *"Hai lệnh `duong`, `bien` giữ nguyên byte như r1; `dot_bien` chỉ đổi số đột biến"*. Diff thực tế giữa `ops/specs/wp2195/nghiem_thu.py` (r1) và `ops/specs/wp2195/r2/nghiem_thu.py` cho thấy chỉ `bien` giữ nguyên byte, còn hàm `duong()` đã sửa 2 dòng (dòng 58 và dòng 61) cho `duong --nen` trên nền `#2181` (nội dung đã được nêu đúng ở gạch đầu dòng ngay dưới mục đó). Lỗi diễn đạt/theo dõi thay đổi ⇒ **P3**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Dòng 50 mục `thay_doi_so_voi_r1` của đặc tả `wp2195` (khi ra r3).
  - *Vá thế nào:* Sửa thành *"Lệnh `bien` giữ nguyên byte như r1; `duong` giữ nguyên phần không cờ và chỉ đổi 2 dòng cho `--nen` theo #2181 (mục dưới); `dot_bien` đổi số đột biến"*.
  - *Ca test khoá nó:* `diff -u ops/specs/wp2195/nghiem_thu.py ops/specs/wp2195/r2/nghiem_thu.py` khớp đúng lời khai.
  - *Bản vá này có thể đẻ ra gì:* Chỉ sửa văn bản đặc tả, không đổi mã.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

### Các lớp của lượt 2 (khớp `dac_ta-2.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2195`) | Nguồn, cách vá chung & phép kiểm đóng lớp |
|---|---|---|---:|---:|---|
| `acceptance-observation` | `[]` | `dong` | `null` | 3 (kế thừa 2 + `dac_ta` 1; **đóng ở lượt 2**) | Đã đóng bằng cách bỏ `gian`/`phan_chung`, giữ 5 lệnh sạch trong `r2/nghiem_thu.py` (0 chỗ `ok`/`rc=0` mù; 17/17 đối số sai trả `rc=2`) |
| `guard-clamp-test-coverage` | `["F02"]` | `mo` | `P2` | **2** (`dac_ta` 1 + `dac_ta` 2) | Khoá thêm `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi` vào `cham2181_khoa` (dùng `globals()["_gd_nap_goc"]` trong `_gd_kep_canh`); bổ sung phủ hành vi `TemporaryDirectory`, đường dẫn cùng độ dài/lỗi M2 ở `_gd_ban_sp`, `nguyen_ven` khác đường dẫn, `Chot` bọc `CliSapDo` và `Path(o.__file__) == goc` vào `_gd_kep_canh` cùng đột biến khoá |
| `windows-path-length-margin` | `[]` | `dong` | `null` | 1 (`dac_ta` 1; **đóng ở lượt 2**) | Đã sửa rõ đỉnh `140` (hậu-checkout `119`) và `176` trong `wp2195-r2.md` |
| `spec-stale-reference` | `[]` | `dong` | `null` | 1 (`dac_ta` 1; **đóng ở lượt 2**) | Đã sửa `#2065` thành `#2195` tại `pham_vi_e` dòng 256 |
| `spec-change-tracking-precision` | `["F05"]` | `mo` | `P3` | 1 (mới ở `dac_ta` 2) | Sửa câu "giữ nguyên byte như r1" cho `duong` tại mục `thay_doi_so_voi_r1` khớp diff thật `nghiem_thu.py` |

### Trạng thái 6 lớp kế thừa từ `wp2065` (`hinh_dang_ke_thua`, `ADR-0069` Q3–Q4)

| `class_slug` kế thừa | Vào `wp2195` | `dac_ta` 1 | `dac_ta` 2 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---:|---|
| `acceptance-observation` | 2 | +1 (`F01`) | **0 (đóng)** | 3 | Đóng ở lượt 2; không phát sinh thêm mục sổ `xet_lai_cach_lam` |
| `review-scope-invariant` | 2 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `spec-ref-acceptance-coverage` | 2 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `baseline-population-evidence` | 2 | 0 | 0 | 2 | Số đếm B/H, A1–A5, `do3` khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 0 | 2 | Khai `windows: required`, A8 neo M3 (a)–(c) và M9; tách rõ NT Windows không thay A8 |
| `spec-ref-source-semantics` | 2 | 0 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| H1 | Đối chiếu lượt trước (`F01`–`F04`): tái chạy `S1`–`S7` và đột biến mới trên r2 | Chạy `S1`–`S7` trên bản sao `cay-H3` trong `rv2` qua `chay_suite` (M3, M4); kiểm exact kill reason của 6 đột biến `gd2065_t_canh_*` (M2); kiểm 17 đối số sai `r2/nghiem_thu.py` (M2); rà diff r1–r2 | `F01`, `F03`, `F04` **ĐÃ VÁ THẬT**; `S1`–`S7` cả 7/7 nay làm `gd2065_kep_canh` đỏ và 2 đột biến mới chết đúng lý do, nhưng `F02` còn hở ở 4 hàm trợ giúp (**`VÁ HỜ`**) |
| H2 | Kiểm khẳng định "vét cạn 7 kết cục" của `gd2065_kep_canh` & luật `GIET` | Phân tích trọn nhánh `_chay_mot_luot` (L9311–9345) và 127 kịch bản `_gd_kep_canh` (L21865–21916); thử `N5`, `N8`, `N12`, `N13` (M3) | 7 kết cục phủ đủ 4 kiểu trả về của `_chay_mot_luot`, nhưng bỏ sót `Chot(ten) from CliSapDo` (`N8`), `nguyen_ven` khác đường dẫn (`N5`), lỗi lượt M2 (`N12`), và đa ca trong `CASES` (`N13`) |
| H3 | Săn cách sửa `_gd_kep`, `_gd_ban_sp`, `_gd_ban_test`, `_gd_doi`, `_gd_nap_goc`, `chay_suite` cấp `GIET` giả lọt cả bộ test lẫn NT | Chạy 17 kịch bản tự phá `N1`–`N14` (`N6a/b/c`, `N7a/b`) trên bản sao `cay-H3` kiểm đồng thời `gd2065_kep_canh` và `cham2181_khoa` (M3); chạy chứng minh A/B `GIET` giả cho `N1`, `N2`, `N3`, `N4`, `N9` (M4) | **Bắt được `F02` (`VÁ HỜ`, P2):** `N1`, `N2` (`_gd_ban_test`), `N3`, `N4` (`_gd_ban_sp`), và `N9` (`_gd_nap_goc`) đều cho `gd2065_kep_canh=SONG`, `cham2181_khoa=SONG`, qua cả `gd2065_kep_mgm` và mọi lệnh NT, và cấp **`GIET` giả** đo được |
| H4 | Soát `cham2181_khoa` và 3 điều ca đòi + kiểm tương thích `#2181` & `#2188` | Kiểm SHA-256 6 hàm khoá giữa B (`93db604e`) và H (`cay-H3`, M1); chạy đủ 5 ca `cham2181_*`, 2 ca `trung2188_*`, 3 đột biến `t2188_*`, 3 đột biến `t2181_*` (M2) | Ba điều `cham2181_khoa` đòi đều còn đúng và 100% ca/đột biến `#2181`/`#2188` đạt/chết đúng; nhưng `BAM` bỏ sót 4 hàm trợ giúp kẹp (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`) ⇒ nhập cùng gốc `F02` |
| H5 | Đọc trọn `noi-dung-r2.patch` và `r2/nghiem_thu.py` tìm `ok`/`rc=0` mù, đường mất điểm giết thật, *Điều được hứa*, L1/L2 | Đọc từng dòng 300 dòng `noi-dung-r2.patch` và 152 dòng `r2/nghiem_thu.py`; kiểm 25 mỏ neo `BIEN`, 15 mỏ neo `gd2065_*`, 17 đối số sai (M2) | **0** chỗ in `ok`/`rc=0` mù trong `r2/nghiem_thu.py`; mọi đường mất điểm thật đều về `TIN_DUNG_GIA` an toàn; *Điều được hứa*, L1, L2 đứng vững trên mã nguyên vẹn |
| H6 | Chạy trực tiếp trên Windows (`bien 0 4`, `dot_bien 0 15`, `duong`) từng lệnh một & đối chiếu `GOC\do3` | Chạy M5 (`bien 0 4`), M6 (`dot_bien 0 15`), M7 (`duong`); đọc đối chiếu toàn bộ `do3\kq2.txt`, `chay2.ps1`, 8 log và 8 `.err` | Phần không `git push` khớp 100% với `do3` (`bien 0 4` 5/7 `ok`; `dot_bien 0 15` 2/2 đột biến `ok`, nền 2/3; `duong` 24/44 `ok`); phần `git push` 128 ghi `KHÔNG ĐO ĐƯỢC` |
| H7 | Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, OID trần, `pham_vi_e`, *Việc của Executor* & so diff r1–r2 | Chạy M1, M2, diff trọn `wp2195-r1.md` vs `wp2195-r2.md` và `r1/nghiem_thu.py` vs `r2/nghiem_thu.py`, kiểm `continuation_base` `f2745ad6` | Khớp A1–A8, số đếm B/H (`2120/2418` → `2122/2433`), `hinh_dang_ke_thua`, OID `ADR-0055`/`0053`, classifier `sensitive`; **bắt được `F05` (P3):** dòng 50 khai `duong` giữ nguyên byte dù đổi 2 dòng cho `--nen` |
| H8 | Chốt phân loại Windows theo đúng thứ tự `ADR-0060` M3 và M9 | Đối chiếu diff `.claude/dev/packet_loop_test.py` và nội dung `noi-dung-r2.patch` với các bước 1→2→3→4 của M3 và M9 | Dừng tại bước 2 ⇒ `windows: required` + bắt buộc `full_mutant_audit` (M9) |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của `wp2195` sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib` (`noi-dung-r2.patch` thêm dòng có `subprocess.run`, `encoding="utf-8"`, `pathlib.Path.read_bytes`);
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.**

Hệ quả cho PR mã tương lai: bắt buộc chạy trên máy Windows của chủ kho qua Desktop Commander theo `ADR-0057`/`0058`/`0059` (đưa ứng viên bằng git bundle theo **M4**, cộng thêm vào Windows CI, không thay), đạt đủ **M3 (a)–(c)** (cặp nền B và ứng viên H cùng máy trong cùng một lệnh, trọn tập test bắt buộc không `skipped`/`not_run`, tập đỏ H ⊆ tập đỏ B, ca đỏ trong write set do chủ kho quyết). Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` là bắt buộc** (K7). Phép đo `r2/nghiem_thu.py` ngoài hộp cát của người soạn (`GOC\do3`) và các phép đo trong hộp cát ở lượt review này đều **không** thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` (`git push` cục bộ) trong hộp cát AppContainer Windows:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, 2/7 hàng `bien 0 4` (`D07`, `D13`), 20/44 hàng `duong`, và 5/14 hàng của `gd2065_kep_mgm` (gồm hàng `git_con_mot_lan` làm nền `dot_bien 0 15` ra `2/3 đạt`) — tất cả bị chặn ở `git push` `rc=128` trong hộp cát này và ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Bare Ruff lint (A6):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python cục bộ chưa cài `ruff` (`No module named ruff`).
- **`GOC\cay-B3` và `duong --nen`:** thư mục `cay-B3` bị `Permission denied` trong hộp cát (`duong --nen` `not_run`); mã nền `93db604e` đối chiếu trực tiếp qua `git -C cay-H3 show HEAD:...`.
- **Đối chiếu `continuation_base` `f2745ad606ee57d4f5b1373d442837b263d1bc08` với `93db604e`:** commit `f2745ad6` không có trong clone cục bộ (`git cat-file -t` trả `128`), không gọi mạng ⇒ việc xác nhận blob `packet_loop_test.py` tại `f2745ad6` trùng `09df1547` của `93db604e` là `KHÔNG ĐO ĐƯỢC` offline.
- **Các mảnh còn lại của `r2/nghiem_thu.py`:** 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 14 mảnh `dot_bien` (`1..14 / 15`), và `NT ca` trọn 40 ca (`not_run` để giữ tổng lượt dưới 60 phút; 12/12 ca không `git push` của A5 đã tự chạy xanh tại M2).
- **A7, A8 và P0 thực thi trên máy Executor:** 16 mảnh `packet_loop_test_manh.py --manh`/`--gom`, `tl.py --selftest`, lượt Windows M3 (a)–(c) ngoài hộp cát, `full_mutant_audit` (M9), và gọi thật `launcher.py run ... agy_route.py exec`.
- **Trạng thái trực tuyến trên GitHub (không gọi mạng):** chưa kiểm trực tuyến Issue `#2195`, sổ `xet_lai_cach_lam` `issuecomment-8245578011`, PR `#2207`, CI master `f2745ad6`, và người đang giữ lease `.claude/dev/packet_loop_test.py`.

KET_LUAN: changes_requested

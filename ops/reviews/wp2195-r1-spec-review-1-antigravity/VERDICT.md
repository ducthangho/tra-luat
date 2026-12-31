# Review đặc tả lượt 1 · `wp2195` r1 · #2195

**`changes_requested`** · 0 P0, 0 P1, 2 P2 (`F01`, `F02`), 2 P3 (`F03`, `F04`).

Bản vá mã `ops/specs/wp2195/noi-dung-r1.patch` trên nền `6504f715` tương thích tốt với `#2188` (`doi_ten_rieng`, `trung2188_ham`, `trung2188_hai_cua` và cả 3 đột biến `t2188_*` nhắm `chay_suite` đều đạt/chết đúng lý do), giữ vững hai vế của mục *Điều được hứa*, và đã đóng **thực sự** hai lỗ hổng cốt lõi của `wp2065` lượt 3:
- **`F02` cũ (phần `NT gian` tẩy `CliSapDo`):** đã gỡ đổi chuỗi `CliSapDo` và khớp mẫu toàn bộ lý do; tự đo `gian 6 14` trong hộp cát (nơi `git push` trả 128) nay báo **`LECH`, `rc=1`** thay vì `ok`, `rc=0`, còn `gian 1 14` (`mkdtemp_enospc keo_dai`) đạt `ok`, `rc=0`, và 3 phép phá `PHA` của `phan_chung` trên `mkdtemp_enospc keo_dai` đều bắt được.
- **`F07` cũ (độ dài đường dẫn Windows `LongPathsEnabled = 0`):** dời `gd2065_kep_mgm` sang `TemporaryDirectory(prefix="h-")` ngoài `c.tmp` làm cả bốn lượt (nền, đột biến M1, kẹp G, kẹp M2) đều hạ đỉnh xuống **`140` ký tự sau `%TEMP%`** (`176` trên `DESKTOP-T9R33P2`, `180` trên `windows-latest`, dự phòng 79–83 ký tự dưới ngưỡng 259), và ngay cả đột biến sản phẩm sâu nhất `gd2065_sp_n1` cũng chỉ **`176` sau `%TEMP%`** (`212`/`216`, dự phòng 43–47 ký tự).

Tuy nhiên, phép tự phá và tự đo phát hiện **2 finding P2** (gồm một finding thuộc lớp kế thừa **`acceptance-observation`**) và **2 finding P3**:

1. **`F01` (`acceptance-observation`, P2 — lớp kế thừa từ `wp2065`: vào `wp2195` là 2 → lần tính 3, cần mục sổ `xet_lai_cach_lam` theo `ADR-0069` Q3/Q4.2):** Phép nghiệm thu mới **A4c (`ops/specs/wp2195/nghiem_thu.py`, hàm `phan_chung`)** chỉ kiểm phủ định thô (`not dung` / `hang != "GIET"` / `rc == 1`) nên vẫn in **`ok`** và thoát **`rc=0`** mà **không đo** thứ nó khai là canh:
   - `phan_chung 8 10` (`bien | không đột biến`) **không hề gọi `bien()`**: phá `bien()` thành luôn trả `True` (`ok`) vẫn cho `phan_chung 8 10` ra **`ok`, `rc=0`** (`B1`); làm `chay()` sập trả `TIN_DUNG_GIA` (`CliSapDo`) vẫn ra **`ok`, `rc=0`** (`B2`).
   - `phan_chung 0..6` (`gian ...`) chỉ kiểm `not dung`, không đòi lý do thất bại khớp phép phá: xoá sạch mọi phép phá (`PHA` rỗng — **không phá gì**) trong hộp cát có `git push` rc 128 vẫn cho `phan_chung 1 10` ra **`ok`, `rc=0`** (`B3`, 189s).
   - `phan_chung 7 10` (`duong | không kẹp`) không đòi `GIET`: thay `chay_suite` bằng stub sập `CliSapDo` (`TIN_DUNG_GIA`, `B5`) hay stub luôn `SONG` (`B6`) đều vẫn ra **`ok`, `rc=0`**.
   - `phan_chung 9 10` (`dot_bien | trả giả`) chỉ đòi `rc == 1 and v.startswith("TONG: rc=1")`, chấp nhận mọi nguyên nhân `rc=1` bất kỳ, và `PHA["trả giả"]` xoá đúng dòng mỏ neo của chính `gd2065_t_canh_khong_kep` ở mảnh `0 14`.
   - Đồng thời, khi tự phá nhánh kẹp `gd2065_` trong `chay_suite` theo **7 cách khác `PHA`** (`S1`–`S7`), cả 7 đều cho `NT gian 1 14` và `gian 2 14` in **`ok`, `rc=0`**; riêng `S1` (bỏ kiểm tra nguyên vẹn), `S2` (nạp hỏng thành `GIET`), `S3` (thu hẹp `except` thành `OSError`, bỏ qua ngoại lệ khác) và `S4` (bỏ `_gd_doi` ở `_gd_ban_test`) qua trọn 14/14 hàng `NT gian`.
2. **`F02` (`guard-clamp-test-coverage`, P2 — mới):** Hai cách sửa nhánh kẹp `gd2065_` cấp **`GIET` giả** vượt qua `gd2065_kep_canh` (và với `S3`, vượt qua **cả bộ test lẫn toàn bộ `nghiem_thu.py`**):
   - **`S3` (`except OSError` + `except Exception: pass` ở `chay_suite` `else:`):** cấp **`GIET` giả** khi `_gd_nap_goc()` ném `UnicodeDecodeError`/`ImportError`/`SyntaxError`/`RuntimeError` (`S3_FALSE_GIET: GIET`), nhưng **`gd2065_kep_canh` xanh trọn (`SONG`)**, cả 14/14 đột biến `MUTANTS` xanh, và toàn bộ `NT` (`gian` 14/14 — tự đo `gian 0/1/2 14` đều `ok`, `rc=0` — `duong`, `bien`, `phan_chung`) đều không thấy.
   - **`S6` (tự chấm chính mình: đổi `o._gd_kep` thành `_gd_kep`, `ket[ten] = kq`, và `_gd_ban_test` trả `_TinDungGia`):** cấp **`GIET` giả** khi đột biến của `_gd_kep` (`bo_goc`) gặp sự cố kéo dài (`S6_SELF_JUDGE_FALSE_GIET: GIET`), nhưng **`gd2065_kep_canh` vẫn xanh trọn (`SONG`)** — không ca nào trong kho (`packet_loop_test.py` / CI) canh việc dùng `o._gd_kep` của bộ gốc thay cho `_gd_kep` của bản đột biến.
3. **`F03` (`windows-path-length-margin`, P3 — mới):** Đặc tả mục `thay_doi_so_voi_wp2065_r3` khai *"tệp dài nhất dưới thư mục ấy là 119 ký tự, tính sau thư mục tạm"*. Con số `119` thực chất chỉ là tệp `.git/objects/...` còn sót **sau** khi `_d1106_kho` chạy `git checkout -q master`; đỉnh tức thời tạo trên đĩa trước bước checkout ấy là **`140` ký tự sau `%TEMP%`** (`w\ops\land\...\provenance.yaml` = 77 ký tự), và đột biến sản phẩm `gd2065_sp_n1` do bản vá thêm vào đạt **`176` ký tự sau `%TEMP%`**.
4. **`F04` (`spec-stale-reference`, P3 — mới):** Mục `pham_vi_e` dòng 235 ghi nhầm **`#2065`** thay vì **`#2195`** (*"#2065 không thuộc Mission nào có `plan_hash` đã duyệt"*).

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md`.
- **Kho đọc `GOC\kho` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\kho`):**
  - Exact HEAD SHA: `cb288ebb3f0c9dec5184ee37c01a492e73a33dda` (khớp yêu cầu).
  - Exact tree hash: `5ef5bd99aba1a07ea6faf8d0ff9b5b232a58c0b9`.
  - Worktree: sạch trước và sau phiên (`git status --short --ignored` rỗng; `is-shallow=false`).
- **Đặc tả:** `ops/specs/wp2195-r1.md`, SHA-256 `3e048974c4fe5ac07d141943b369ff07d9a4f273d0c1b9df7fbaa7a6e18f13b9` (khớp yêu cầu).
- **Ba tệp kèm trong `kho\ops\specs\wp2195\`** (đều khớp SHA-256 bảng đặc tả):
  - `noi-dung-r1.patch`: `29cd2cc49a6d0e5c03238694195bef09469d9f1415df1733f8f7d7002c90902f` (`18271` byte)
  - `nghiem_thu.py`: `3afcc2dc66d290b8f74ef2b52e3e476dda3e2d199f18dd7c009ad3aa745b2d51` (`17046` byte)
  - `tiem_nen.py`: `b1ecc3e9c61c7e18370687394abc0c2508bd40a8206120f99e9f244877db1ab6` (`2906` byte, trùng byte với `wp2065/r3/tiem_nen.py`)
- **Cây chạy `GOC\cay-H` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\cay-H`):**
  - Exact HEAD SHA: `6504f7156defc7ff10f3270a222bd521b6aab081`, tree `e340df420e7da9cd2f659ff24672c1a430271015`.
  - Trạng thái: bẩn duy nhất `.claude/dev/packet_loop_test.py`, diff trùng nguyên byte `noi-dung-r1.patch`, `git patch-id --stable`: `32cd99829b76453b170a993042b019bb78192d60`, `git diff --numstat`: `205` thêm / `5` xoá. Không chỉnh sửa `kho` hay `cay-H`; chỉ ghi vào `GOC\rv1` và dọn sạch tệp tạm trước khi chốt.
- **Cây sạch `GOC\cay-B`:** không cấp quyền truy cập trong hộp cát (`Permission denied` khi gọi git); mã nền `6504f715` đọc trực tiếp từ `git -C cay-H show HEAD:...`.
- **Đối chiếu lời khai `GOC\do1` (chỉ đọc, không chép làm số tự đo):**
  - `do1\chay.ps1` + `do1\kq.txt`: `nen` 81s (`11/11`), `pc9` 413s (`1/1`), `dotbien` 2874s (`14/14 ok`, nền `6/6` đạt, `BỎ QUA: 0`), `duong` 838s (`44/44`), `bien` 622s (`25/25`), `gian` sập sau 5 dòng `ok` với `rc=-1073740022` (`0xC000070A`, 847s), `phanchung` 1637s (`10/10`, `phanchung.err` 580 byte chỉ là thông báo detached HEAD của `git clone`).
  - `do1\chay2.ps1` + `do1\kq2.txt`: 7 mảnh `gian0..6` đạt `2/2` mỗi mảnh (`14/14`, tổng 3535s). Tổng sáu phép đạt = `9587s ≈ 159,8 phút` (khớp *"khoảng 160 phút"*).
  - Phần tự chạy được trong hộp cát (`bien 0 4`: 5/7 `ok`; `duong`: 24/44 `ok`; `gian 1 14`: 1/1 `ok`; `phan_chung 0/2/4/8 10`: 4/4 `ok`) khớp 100% với `do1`. Các ca đụng `git push` cục bộ (`goi_d4`, `n1_*`) và `git clone --shared` (`phan_chung 9 10`) hỏng `rc=128` trong hộp cát ⇒ ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình suy luận rất cao trong phiên chạy; danh tính họ model tự khai theo cấu hình phiên, chưa có biên nhận máy đo độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** `Windows-11-10.0.26300-SP0 AMD64`, Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, `LongPathsEnabled = 0`, `TEMP = C:\Users\<nguoi-dung>\AppData\Local\Temp` (35 ký tự), chạy tuần tự từng lệnh trong hộp cát chuẩn (không gọi mạng, không bypass sandbox, không gọi `agy`/`codex`, không dừng tiến trình ngoài, không đụng `KHOA.txt`).

---

## Đánh giá F02 và F07 của `wp2065` lượt 3

*(Packet mới `wp2195`, không có `doi_chieu` trong `dac_ta-1.json`; mục này đối chiếu trực tiếp hai finding mở cuối cùng của `wp2065` r3 theo yêu cầu review.)*

| Finding `wp2065` r3 | Kết luận trên `wp2195` r1 | Bằng chứng tự đo |
|---|---|---|
| **`F02` (`acceptance-observation`, P2):** `NT gian` tẩy `"CliSapDo"` thành `"Cli-SapDo"` và không khớp lý do bác / tập lượt, khiến `gian` in `ok` (`rc=0`) cả khi `git push` sập lượt G lẫn khi phá ruột nhánh kẹp `gd2065_`; đồng thời nhánh kẹp `gd2065_` chưa có ca/đột biến trong kho | **Giải quyết ĐƯỢC phần `CliSapDo` của `gian` và 3 phép phá `PHA`, NHƯNG CHƯA ĐÓNG TRIỆT ĐỂ CẢ LỚP (`F01`, `F02` mới, P2)** | **Phần đã sửa thật:** trên `cay-H` trong hộp cát, `NT gian 6 14` (`mkdtemp_enospc mot_lan`) nay báo **`LECH`, `rc=1`** (236s) khi lượt G sập `CliSapDo: ... git push ... 128` (hết `ok` giả của r3); `gian 1 14` đạt `ok`, `rc=0` (14,6s); `phan_chung 0/2/4 10` (`cụt`, `trả giả`, `không kẹp` trên `mkdtemp_enospc keo_dai`) đều `1/1 ok`, `rc=0`; `gd2065_kep_canh` xanh (`SONG`) và 4/4 đột biến `gd2065_t_canh_*` chết đúng hàng/lý do (M2). **Phần hở còn lại/mới phát sinh:** (a) cửa `NT phan_chung` mới lại rơi đúng lớp `acceptance-observation` (`F01` P2): `phan_chung 8 10` không gọi `bien()` (`B1`/`B2` `rc=0`), `phan_chung 1 10` với `PHA` rỗng trong hộp cát vẫn `ok`/`rc=0` (`B3`), `phan_chung 7 10` vẫn `ok`/`rc=0` khi `chay_suite` sập `CliSapDo` hay luôn `SONG` (`B5`/`B6`); (b) 7 cách phá khác `PHA` (`S1`–`S7`) vẫn qua `gian 1/2 14` (`rc=0`), và **`S3`** (`except OSError` + `except Exception: pass`) lọt **cả `gd2065_kep_canh` lẫn toàn bộ `NT`**, còn **`S6`** (tự chấm `_gd_kep` thay `o._gd_kep`) lọt toàn bộ bộ test trong kho (`F02` P2). |
| **`F07` (`windows-path-length-margin`, P3):** `mut_M1` dài `213` sau `%TEMP%` (`249`/`253` trên Windows), lệch lời khai `201`, chỉ còn 6–10 ký tự dự phòng dưới MAX_PATH 260 | **ĐÃ GIẢI QUYẾT THẬT rủi ro đường dẫn Windows; còn lệch con số khai `119` vs đỉnh thực `140`/`176` (`F03`, P3)** | M3 tính từng tầng từ mã `noi-dung-r1.patch` và đo tệp thật `pr1440-wp1319-provenance`: nhờ `with tempfile.TemporaryDirectory(prefix="h-", ignore_cleanup_errors=True)` trong `_gd_kep_mgm`, cả bốn lượt (nền, đột biến M1, kẹp G, kẹp M2) đều có cùng độ dài tối đa **`140` ký tự sau `%TEMP%`** (`176` local, `180` CI; dự phòng **79–83 ký tự** dưới ngưỡng cắt 259). Đột biến sản phẩm sâu nhất `gd2065_sp_n1` (trong `mut_<16>\k-...`) đạt **`176` sau `%TEMP%`** (`212` local, `216` CI; dự phòng **43–47 ký tự**). Con số `119` trong đặc tả chỉ là tệp `.git/objects/...` còn lại sau khi `git checkout -q master` đã xoá `w\ops\land\...\provenance.yaml` (`F03` P3). |

---

## Bảng đo thực tế

Mọi lệnh Python chạy tuần tự từng lệnh một với `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `python -W ignore`.

| # | Mục tiêu | Lệnh rút gọn | rc | Phân loại & kết quả tự đo |
|---|---|---|---:|---|
| M1 | Preflight SHA, tree, băm tệp, A1, `LongPathsEnabled`, Ruff | `git -C kho rev-parse HEAD`, `HEAD^{tree}`, `status --short --ignored`; SHA-256 `wp2195-r1.md` & 3 tệp kèm; `git -C cay-H diff HEAD \| git patch-id --stable`; `--numstat`; `winreg` `LongPathsEnabled`; `python -m ruff --version` | 0 (git/py) / 1 (ruff) | `passed`: `kho` `cb288ebb...3dda` (tree `5ef5bd99...c0b9`, sạch, `is-shallow=false`); `wp2195-r1.md`=`3e048974...13b9`; 3 tệp kèm khớp SHA-256; `cay-H` HEAD `6504f715...b081` (tree `e340df42...1015`), diff trùng byte `noi-dung-r1.patch` (`18271` byte), `patch-id=32cd99829b76453b170a993042b019bb78192d60`, `numstat=205 5`; `LongPathsEnabled=0`, `TEMP` dài 35; Ruff: `KHÔNG ĐO ĐƯỢC` (`No module named ruff`) |
| M2 | OID ADR-0055/0053, classifier, số đếm B & H, AST, `ci.yml`, A5 không `git push`, 4 đột biến `gd2065_t_canh_*`, 3 đột biến `t2188_*`, 25 mỏ neo `BIEN`, 16 đối số sai `nghiem_thu.py` | 3 phép OID ADR-0055 & ADR-0053; `_tinh_lop_tu_write_set`; đếm `CASES`/`MUTANTS`; AST 3 tệp; chạy `rv1/e1_check.py` (8 ca A5, 7 đột biến, 25 mỏ neo `BIEN`, 16 bộ đối số sai, 4m33s) | 0 (tổng) / 2 (16/16 đối số sai) | `passed`: ADR-0055 (`0`/`128`/`True`), ADR-0053 (`0`/`128`/`True`); classifier=`sensitive`; H=`2117` ca (B=`2115`, `29` `sr1985_`, `2` `gd2065_`, `2` `moc_`, `2` `trung2188_`), `2415` đột biến (B=`2401`, `10` `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST`, `4` `gd2065_sp_*`); AST OK 3/3; `ci.yml` ghim `ruff==0.17.8`; 8/8 ca A5 không `git push` trả `SONG` (`None`); 4/4 `gd2065_t_canh_*` (`khong_kep`→`mot_lan`, `khong_doi_lop`→`mot_lan`, `lap_gia`→`lap_gia`, `nap_hong_giet`→`nap_hong`) & 3/3 `t2188_*` chết đúng lý do; 25/25 mỏ neo `BIEN` khớp; 16/16 đối số sai trả `rc=2` |
| M3 | Tính chính xác độ dài đường dẫn Windows (`LongPathsEnabled = 0`, F07) | Tính từng tầng từ `_gd_kep_mgm`, `_gd_ban_sp`, `_chay_mot_luot`, `_d1106_kho`, `_d2b_chep`, `_legacy_main` và đo tệp thật `pr1440-wp1319-provenance` | 0 | `passed` (rủi ro MAX_PATH đã đóng) / **phát hiện `F03` (P3)**: `gd2065_kep_mgm` (cả 4 lượt nền/mut/G/M2) đỉnh tức thời `140` sau `%TEMP%` (`176` local, `180` CI; dư 79–83 ký tự dưới 259), hậu-checkout `.git/objects/...` đúng `119`; `gd2065_kep_canh` M1 `109`; `gd2065_sp_n1` G/M2 `176` sau `%TEMP%` (`212` local, `216` CI; dư 43–47 ký tự) |
| M4 | Kiểm `NT gian` sạch trong hộp cát & phản chứng `NT phan_chung` (`rv1/e2_sabotage.py`, 11m50s) | Chạy `gian 1 14` & `gian 6 14` trên `cay-H`; test `gd2065_kep_canh` trên 7 cách phá `S1`–`S7`; test `phan_chung 8 10` (`B1` ruột `bien` luôn `True`, `B2` `chay` sập `CliSapDo`), `phan_chung 1 10` (`B3` `PHA` rỗng), `phan_chung 7 10` (`B5` `chay_suite` sập `CliSapDo`) | 0 (script) / `gian 1 14`: 0 / `gian 6 14`: 1 / `B1,B2,B3,B5`: **0** | **Xác nhận sửa `CliSapDo` trên `gian` & phát hiện `F01` (P2):** `gian 1 14`=`ok`, `rc=0` (14,6s); `gian 6 14`=`LECH`, `rc=1` (236,0s, `git push` 128). **`B1`** (`bien` luôn `True`): `phan_chung 8 10` **`ok`, `rc=0`** (10,8s); **`B2`** (`chay` sập `CliSapDo`): **`ok`, `rc=0`** (5,8s); **`B3`** (`PHA` rỗng trong hộp cát): `phan_chung 1 10` **`ok`, `rc=0`** (189,0s); **`B5`** (`chay_suite` sập `CliSapDo`): `phan_chung 7 10` **`ok`, `rc=0`** (4,5s). `gd2065_kep_canh` bắt `S1,S2,S4,S5,S7`, **bỏ lọt `S3` và `S6` (`SONG`)** |
| M5 | Phá nhánh kẹp `gd2065_` theo 7 cách khác `PHA` (`rv1/e2b_sabotage_fixed.py`, 6m26s) | Dựng bản sao có đủ `.claude/dev/*.py` + `ops/{kiem_dong_wp_gate,gate_output_doi_chieu}.py` trong `rv1`, chạy `NT gian 1 14` & `gian 2 14` trên `S1`–`S7`, `gian 0 14` + chứng minh `GIET` giả cho `S3`, chứng minh tự chấm `GIET` giả cho `S6`, và `B6` (`phan_chung 7 10` khi `duong` luôn `SONG`) | 0 (mọi phép `gian 1/2 14`, `S3 gian 0 14`, `B5`, `B6`) | **Phát hiện `F01` & `F02` (P2):** cả **7/7** phép phá `S1`–`S7` đều cho `NT gian 1 14` và `gian 2 14` in **`ok`, `rc=0`** (15,5–20,6s mỗi lệnh); `S3` cho `gian 0 14` (`sao_enospc keo_dai`) **`ok`, `rc=0`** (98,8s) và chứng minh cấp **`GIET` giả** (`S3_FALSE_GIET: GIET`) khi `_gd_nap_goc()` ném `UnicodeDecodeError`; `S6` giữ `gd2065_kep_canh`=`SONG` trong khi cấp **`GIET` giả** (`S6_SELF_JUDGE_FALSE_GIET: GIET`) khi `_gd_kep` bị đột biến dưới sự cố kéo dài; **`B6`** (`duong` luôn `SONG`): `phan_chung 7 10` **`ok`, `rc=0`** (4,5s) |
| M6 | **Mục 6 — A3 mảnh 0/4** (`nghiem_thu.py bien 0 4`) | `PYTHONPATH=cay-H\.claude\dev python -W ignore kho\ops\specs\wp2195\nghiem_thu.py bien 0 4` (4m44s) | 1 | 5/5 biến thể không `git push` (`A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`) đạt **`ok` (`GIET`)**; 2/2 biến thể `n1_*` (`D07`, `D13`) `LECH` (`TIN_DUNG_GIA`, `CliSapDo: ... git push ... 128`) → `TONG: 5/7`, `rc=1` (hành vi thật `D07`, `D13`: `KHÔNG ĐO ĐƯỢC`) |
| M7 | **Mục 6 — A2** (`nghiem_thu.py duong` trọn 44 dòng) | `PYTHONPATH=cay-H\.claude\dev python -W ignore kho\ops\specs\wp2195\nghiem_thu.py duong` (8m3s) | 1 | 24/24 dòng không `git push` (`git_bo_thu N2`, `boqua N2/I`, `boqua_os N2`, `git N2/I` × `[]`, `[1]`, `[1,2]`, `[1,2,3]`) đều **`ok`** (6 `SONG`, 3 `BO_QUA [1]`, 15 `TIN_DUNG_GIA` khớp lượt và lý do); 20/20 dòng `goi_d4` & `n1_*` `LECH` (`TIN_DUNG_GIA []`, `CliSapDo: ... git push ... 128`) → `TONG: 24/44`, `rc=1` (hành vi thật 20 dòng sau: `KHÔNG ĐO ĐƯỢC`) |
| M8 | **Mục 6 — A4c** (`nghiem_thu.py phan_chung` từng mảnh một trên `cay-H`) | Chạy lần lượt 5 lệnh riêng: `phan_chung 0 10` (16s), `2 10` (21s), `4 10` (18s), `8 10` (13s), `9 10` (16s) | 0 (`0,2,4,8`) / 1 (`9`) | `0 10` (`gian mkdtemp_enospc keo_dai \| cụt`): `ok`, `rc=0`; `2 10` (`... \| trả giả`): `ok`, `rc=0`; `4 10` (`... \| không kẹp`): `ok`, `rc=0`; `8 10` (`bien \| không đột biến`): `ok`, `rc=0`; `9 10` (`dot_bien \| trả giả`): `rc=1` (`git clone --shared` trả 128 trong hộp cát ⇒ hành vi thật: `KHÔNG ĐO ĐƯỢC`) |
| M9 | Sạch cây & `kiem-verdict` | Xoá 3 script tạm trong `rv1`; kiểm `git status --short --ignored` trên `kho` & `cay-H`; `python kho\.claude\dev\packet_loop.py kiem-verdict rv1\dac_ta-1.json` | 0 | `passed`: `kho` sạch hoàn toàn; `cay-H` giữ nguyên duy nhất `.claude/dev/packet_loop_test.py` cùng `patch-id=32cd9982...2d60`; `kiem-verdict` trả `HỢP LỆ` |

Tóm tắt trạng thái đo tách biệt:
- **`passed`:** M1 (trừ Ruff), M2, M3 (an toàn đường dẫn), M4 (`gian 1 14`, `gian 6 14` bắt `LECH`), 5/7 hàng `bien 0 4` (M6), 24/44 hàng `duong` (M7), 4/5 mảnh `phan_chung` (M8), M9.
- **`failed` (phát hiện lỗi thực tế của r1):** M4 & M5 (`phan_chung` in `ok`/`rc=0` ở `B1`, `B2`, `B3`, `B5`, `B6` và `gian` in `ok`/`rc=0` ở 7/7 phép phá `S1`–`S7` ⇒ **`F01` P2**; `S3` lọt cả `gd2065_kep_canh` lẫn `NT` và cấp `GIET` giả, `S6` lọt `gd2065_kep_canh` và cấp `GIET` giả ⇒ **`F02` P2**); M3 (`119` hậu-checkout vs đỉnh tức thời `140` / `gd2065_sp_n1` `176` ⇒ **`F03` P3**); rà đặc tả (`#2065` ở `pham_vi_e` dòng 235 ⇒ **`F04` P3**). *(Mã thoát `rc=1` ở M6, M7 và `phan_chung 9 10` ở M8 do `git push`/`git clone --shared` trong hộp cát.)*
- **`skipped`:** 0.
- **`not_run`:** `duong --nen` (`cay-B` không đọc được trong hộp cát), 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 12 mảnh `gian` còn lại, 5 mảnh `phan_chung` còn lại (`1, 3, 5, 6, 7 / 10`), `dot_bien` đầy đủ 14 đột biến trên `cay-H`, 27 ca `sr1985_*` + `gd2065_kep_mgm` có `git push` của A5, A7, A8.
- **`KHÔNG ĐO ĐƯỢC`:** hành vi thật các ca dùng `_d1106_kho` (`goi_d4`, `n1_*`, 5/14 hàng của `gd2065_kep_mgm`) và `git clone --shared` (`phan_chung 9 10`) trong hộp cát AppContainer Windows (`rc=128`); bare Ruff lint A6 (`No module named ruff`); trạng thái trực tuyến Issue `#2195`, `#2065`, `#2181`, CI master `6504f715`, và người giữ lease hiện tại.

---

## Kiểm tra chi tiết bản vá, `gd2065_kep_canh`, `#2188`/`#2181` và A1–A8

1. **Đọc trọn bản vá `noi-dung-r1.patch` (205 thêm, 5 xoá) & đối chiếu *Điều được hứa*, L1, L2:**
   - **Đường cấp điểm giả:** Trên mã bản vá nguyên vẹn, không tìm thấy đường nào cho đột biến không đổi hành vi hay bản nguyên vẹn được `GIET` bởi một sự cố hạ tầng đơn lẻ ngoài L1 và L2 đã khai:
     - Bản nguyên vẹn (`goc.read_bytes() == mut.read_bytes()`) bị chặn ngay trước khi gọi `luot` ở cả hai nhánh `sr1985_` và `gd2065_`; lỗi `read_bytes()` hay `_gd_nap_goc()` đều bị bắt và đổi thành `_TinDungGia`.
     - Mọi ngoại lệ ngoài `ChotSr1985(ten, ...)` / `ChotB4(ten, ...)` (hoặc có `_co_sap_do`) bị `_chay_mot_luot` đổi thành `_TinDungGia`; `BoQua` không có `OSError` bị `chay_suite` đổi thành `_TinDungGia` trước kẹp; `BoQua` có `OSError` giữ `BO_QUA`.
     - L1 ($p^2(1-p) \le 4/27 \approx 14,8\%$ tại $p=2/3$) và L2 (thao tác chỉ đột biến mới làm và hỏng kéo dài) khớp chính xác mô hình lỗi của kẹp M–G–M.
   - **Đường làm mất điểm một lần giết thật (đều về `TIN_DUNG_GIA`, đúng chiều an toàn đã khai):**
     - Sự cố rơi vào lượt G (`bản gốc cũng đỏ`); sự cố ở M2 đổi chốt đỏ thành `_TinDungGia`/`CliSapDo` (`đỏ không lặp lại`); lỗi I/O ở chính bước kẹp (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`); truyền nhầm `script` trùng byte `CANONICAL` (đã ghi ở *Cách dùng cho reviewer*).
     - Ghi chú biên: `sr1985_cham_ha_tang` bắt đầu bằng `sr1985_` nên nếu sau này có đột biến `MUTANTS_NHAM_TEST` nhắm ca này thì `CANONICAL == script` sẽ ra `bản nguyên vẹn` (`TIN_DUNG_GIA`); hiện 0 đột biến nhắm ca này (ngoài phạm vi đổi tên của packet).
2. **`gd2065_kep_canh` và bốn đột biến `gd2065_t_canh_*`:**
   - Ca chạy thật trên hai module thật (`self` và `o = _gd_nap_goc()`), khôi phục `CASES, _gd_nap_goc, __file__` trong `finally:` ở từng hàng, không rò trạng thái.
   - Cả 4 đột biến đều chết đúng hàng/lý do (M2): `gd2065_t_canh_khong_kep` (hàng `mot_lan`; lưu ý kẹp ngoài bỏ qua `kq` vì chính đột biến đã xoá lệnh gán `ket[ten] = ...`), `gd2065_t_canh_khong_doi_lop` (`mot_lan`), `gd2065_t_canh_lap_gia` (`lap_gia`), `gd2065_t_canh_nap_hong_giet` (`nap_hong`).
   - Tuy nhiên, hai cách sửa cấp điểm giả **`S3`** và **`S6`** vẫn lọt `gd2065_kep_canh` (xem **`F02`**).
3. **Tương thích `#2188` và phần giao nhau `#2181`:**
   - **`#2188`:** `doi_ten_rieng(CASES)` là câu lệnh đầu tiên của `chay_suite`, và ngoài khối `#2188` chỉ có đúng 2 dòng nhắc `doi_ten_rieng` (`def doi_ten_rieng(cases):` ở dòng 9302 và `    doi_ten_rieng(CASES)` ở dòng 9393). Tự đo M2: `trung2188_ham`, `trung2188_hai_cua` đều `SONG` (`None`), cả 3 đột biến `t2188_bo_loi_goi`, `t2188_co_dieu_kien`, `t2188_theo_bo_loc` đều chết đúng trên `trung2188_hai_cua`. Tương thích hoàn toàn.
   - **`#2181`:** chưa nằm trong cây `kho` (`cb288ebb`). Phần giao nhau đã khai khớp chính xác mã: nhánh `except BoQua as ex:` nằm trọn trong `_chay_mot_luot` (dòng 9327–9329, không bị `noi-dung-r1.patch` sửa), còn `chay_suite` mới chỉ xét `sr1985_` và `gd2065_`; quy tắc không cấp hai lease cùng giữ tệp và rebase khi land sau là hợp lệ.
4. **Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, trần, `pham_vi_e`, *Việc của Executor*:**
   - **A1–A8 & số đếm:** A1 (`32cd9982...2d60`, 1 tệp `+205/−5`), A2 (`11` cặp, `44/44`, `--nen` `11/11`: 10 `GIET` + 1 `BO_QUA`), A3 (`25` biến thể), A4a (`14` hàng), A4c (`10` hàng — dính `F01`), A4b (`14` đột biến `gd2065_`: 10 `gd2065_t_*` + 4 `gd2065_sp_*`), A5 (`35` khoá: 29 + 2 + 2 + 2), A6 (Ruff `F` bản ghim CI `0.17.8`), A7 (sau approve theo `ADR-0072` Q1), A8 (M3 + M9 trước merge). Số đếm nền B (`2115` ca, `29` `sr1985_`, `2401` đột biến, `0` nhắm `sr1985_`) khớp chính xác với H (`2117` ca, `2415` đột biến).
   - **`hinh_dang_ke_thua`:** đối chiếu trực tiếp `wp2065/review/verdict_lop/dac_ta-{1,2,3}.json` và bảng kế thừa của `wp2065-r3.md` — đúng 6 lớp có ≥2 lần ở `wp2065` (`acceptance-observation`: 5, và 5 lớp kế thừa còn lại: 2), mỗi lớp vào `wp2195` là đúng 2; các lớp 1 lần (`mgm-signature-instability`, `mgm-fault-model-contract`, `windows-executor-portability`, `spec-patch-docstring-drift`, `spec-change-tracking-precision`, `windows-path-length-margin`) không kế thừa. Chính xác.
   - **Trần & *Việc của Executor*:** 3 dòng khai đầu đặc tả qua đủ 3 phép kiểm OID `ADR-0055`/`ADR-0053` (M2); kích thước `+205` nằm trong trần `ADR-0053` (≤6 tệp / ≤450 dòng thêm); *Việc của Executor* giữ đủ P0 (đọc lại byte, kiểm `python -m ruff --version`, 4 trường danh tính, bác `khai_bao_cli`) và bước 3 chạy ngoài hộp cát `agy`.
   - **`pham_vi_e`:** không chạm E4/E5, đúng hiện trạng cổng `ADR-0067`; còn 1 lỗi chép nhầm `#2065` thay vì `#2195` (`F04` P3).

---

## Finding

### F01 · `acceptance-observation` · **P2** *(lớp kế thừa từ `wp2065`: vào `wp2195` = 2 → lần tính **3**, cần một mục sổ `xet_lai_cach_lam` neo lượt `dac_ta` 1 theo `ADR-0069` Q3 & Q4.2)*

- **Vị trí:** `ops/specs/wp2195/nghiem_thu.py` (dòng 121–205: `ban_test`, `gian`, `mot_gian`; dòng 208–265: `PHA`, `PHAN_CHUNG`, `phan_chung`); `ops/specs/wp2195-r1.md` (bảng `nghiem_thu`, hàng A4a và A4c).
- **Nguyên nhân lớp & quét cả lớp:** Cùng lớp `acceptance-observation`: cửa nghiệm thu tự kiểm mới **`NT phan_chung` (A4c)** chỉ kiểm điều kiện phủ định thô (`not dung`, `hang != "GIET"`, `rc == 1 and v.startswith("TONG: rc=1")`) mà không đòi bằng chứng dương rằng phép đo bị hỏng **đúng vì phép phá đã tiêm** — và ở hàng `bien` thậm chí không gọi hàm `bien()` — nên tiếp tục in **`ok` và thoát `rc=0`** cả khi phép đo bị vô hiệu hoá, bị sập giàn (`CliSapDo`), hay không hề có phép phá nào. Quét đủ cả bốn nhánh của `phan_chung` và toàn bộ `gian`:
  1. **`phan_chung` hàng 8 (`bien | không đột biến`, dòng 238–240):** Gọi thẳng `chay(viet(SRC + "\n# trung tính\n"), I)` thay vì gọi `bien()`, rồi chỉ kiểm `hang != "GIET"`. Nếu `bien()` bị nới thành luôn in `ok`, hoặc nếu `chay()` sập (`TIN_DUNG_GIA`/`CliSapDo`), `phan_chung 8 10` vẫn in `ok` và thoát `rc=0`.
  2. **`phan_chung` hàng 0–6 (`gian ...`, dòng 224–232):** Chỉ kiểm `not dung` từ `mot_gian()`, không đòi `hang`/`v`/`trung` khớp cơ chế của từng `pha` (`GIET` cho `không kẹp`; `"kẹp giàn hỏng: OSError: pha ruột"` cho `cụt`; `"phá ruột:"` cho `trả giả`; `"khong-co-lenh-nay"` cho `git push hỏng`). Bất kỳ lỗi môi trường/hạ tầng nào làm `mot_gian` trả `False` (như `git push` rc 128 trong hộp cát) đều khiến hàng 1, 3, 5, 6 in `ok` (`rc=0`) dù không có phép phá nào.
  3. **`phan_chung` hàng 7 (`duong | không kẹp`, dòng 233–237):** Chỉ kiểm `not (any(x[1] for x in dong) or len(dong) != 3)` mà không đòi `all(x[2] == "GIET" for x in dong)`. Khi `chay_suite` sập `CliSapDo` (`TIN_DUNG_GIA`) hoặc không tiêm gì (`SONG`), `phan_chung 7 10` vẫn in `ok` (`rc=0`).
  4. **`phan_chung` hàng 9 (`dot_bien | trả giả`, dòng 242–256):** Chỉ kiểm `ra.returncode == 1 and v.startswith("TONG: rc=1")`, chấp nhận mọi nguyên nhân `rc=1` bất kỳ (kể cả sập nền `git push` hay lỗi setup); ngoài ra `PHA["trả giả"]` xoá đúng dòng mỏ neo của `gd2065_t_canh_khong_kep` (chính đột biến mà mảnh `0 14` chọn) nên làm `dot_bien` đỏ vì mất mỏ neo/nền chứ không đo riêng việc bắt đột biến trả tín dụng giả.
  5. **`gian()` (A4a, dòng 121–205):** Do `ban_test()` luôn nối `"\n# trung tính\n"`, không tiêm lỗi vào `_gd_nap_goc()` và không tạo `TIN_DUNG_GIA` ở M2, 4 cách phá nhánh kẹp (`S1` bỏ kiểm nguyên vẹn, `S2` nạp hỏng thành `GIET`, `S3` thu hẹp `except`, `S4` bỏ `_gd_doi`) qua trọn 14/14 hàng `NT gian`, và 3 cách phá khác (`S5` hạ M–G–M xuống M–G, `S6` tự chấm `_gd_kep`, `S7` `la_goc=False`) qua 9–13/14 hàng (tự đo M5: cả 7/7 đều cho `gian 1 14` và `gian 2 14` in `ok`, `rc=0`).
- **Hậu quả cụ thể:** A4c (`NT phan_chung`) được thiết kế làm chốt chống lặp `F02` (*"thứ làm nó đỏ: phép đo nào bị nới tới mức vẫn đạt khi thứ nó canh đã bị phá"*), nhưng bản thân A4c lại cho **`ok`, `rc=0`** ngay cả khi hàm `bien()` bị phá thành luôn trả `ok`, khi không có phép phá nào (`PHA` rỗng) trên môi trường lỗi `git push`, hoặc khi `duong`/`bien` sập hoàn toàn (`CliSapDo`).
- **Cách tái hiện chạy được (đã chạy tại M4 & M5 trong `rv1`, tất cả đều in `ok`, `TONG: 1/1`, `rc=0`):**
  1. *`B1` (`phan_chung 8 10` mù trước `bien()` luôn `ok`):* Trên bản sao `nghiem_thu.py`, sửa dòng 91 (`yield f"{ten} {ca[7:]}", hang == "GIET", ...`) thành `yield f"{ten} {ca[7:]}", True, "SONG", "luon-ok", ""`, rồi chạy `nghiem_thu.py phan_chung 8 10` ⇒ **`ok   bien | không đột biến   SONG`**, `TONG: 1/1`, **`rc=0`** (10,8s).
  2. *`B2` (`phan_chung 8 10` nhận `CliSapDo` làm `ok`):* Thay nhánh `bien` trong `phan_chung` trả `hang, v = "TIN_DUNG_GIA", "CliSapDo: gian sap hoan toan"` ⇒ **`ok   bien | không đột biến   TIN_DUNG_GIA`**, `TONG: 1/1`, **`rc=0`** (5,8s).
  3. *`B3` (`phan_chung 1 10` đạt với `PHA` rỗng trong hộp cát):* Đổi `PHA = {"cụt": [], "trả giả": [], "không kẹp": []}` rồi chạy `nghiem_thu.py phan_chung 1 10` trong hộp cát (nơi `git push` rc 128) ⇒ **`ok   gian mkdtemp_enospc mot_lan | cụt   TIN_DUNG_GIA [1]`**, `TONG: 1/1`, **`rc=0`** (189,0s).
  4. *`B5`/`B6` (`phan_chung 7 10` nhận sập `CliSapDo` hay `SONG` làm `ok`):* Thay dòng 234 (`T.chay_suite = ...`) bằng stub luôn trả `T._TinDungGia("CliSapDo: sap")` (`B5`) hoặc `None` (`B6`), chạy `nghiem_thu.py phan_chung 7 10` ⇒ **`ok   duong | không kẹp   TIN_DUNG_GIA []`** (`rc=0`, 6,2s) và **`ok   duong | không kẹp   SONG []`** (`rc=0`, 4,5s).
  5. *`S1`–`S7` trên `NT gian 1 14` & `2 14` (M5):* Chạy 7 phép phá khác `PHA` trên bản sao `cay-H` trong `rv1` ⇒ cả 7/7 trả **`ok`, `rc=0`** trên `gian 1 14` và `gian 2 14`; riêng `S3` trả **`ok`, `rc=0`** cả trên `gian 0 14` (`sao_enospc keo_dai`, 98,8s).
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Hàm `phan_chung()` (và tùy chọn thêm 1 hàng `nguyen_ven` vào `GIAN`) trong `ops/specs/wp2195/nghiem_thu.py`, cùng mô tả A4c/A4a trong `ops/specs/wp2195-r1.md`.
  - *Vá thế nào:*
    1) Ở `phan_chung`: đòi **bằng chứng dương** cho đúng cơ chế lỗi của từng hàng:
       - `gian | không kẹp`: đòi `not dung and hang == "GIET" and "CliSapDo" not in v`;
       - `gian | cụt`: đòi `not dung and v.startswith("kẹp giàn hỏng: OSError: pha ruột")`;
       - `gian | trả giả`: đòi `not dung and v.startswith("phá ruột:")`;
       - `gian | git push hỏng`: đòi `not dung and "khong-co-lenh-nay" in v`;
       - `duong | không kẹp`: đòi `len(dong) == 3 and all(not x[1] and x[2] == "GIET" for x in dong)`;
       - `bien | không đột biến`: gọi chính `bien(0, 1)` (hoặc chạy `BIEN` với bản trung tính qua chính hàm `bien`) và đòi `not dung and hang == "SONG"`;
       - `dot_bien | trả giả`: giữ nguyên dòng mỏ neo hoặc dùng mảnh khác không đụng mỏ neo bị sửa, và kiểm dương chuỗi lý do đỏ cụ thể của `gd2065_kep_canh` (không chấp nhận `rc=1` vì lỗi hạ tầng khác).
    2) Thêm `nguyen_ven` vào `GIAN` (hoặc khoá chặt hợp đồng ranh giới giữa A4a `NT gian` và `gd2065_kep_canh` sau khi vá `F02`).
  - *Ca test khoá nó:* Chạy lại `B1`, `B2`, `B3`, `B5`, `B6`: tất cả phải chuyển thành **`LECH`, `rc=1`**; chạy `phan_chung 0 1` trên cây lành ngoài hộp cát đạt `10/10 ok`, `rc=0`.
  - *Bản vá này có thể đẻ ra gì:* Khi `bien | không đột biến` đi qua `bien()` với `a == b` (bản trung tính), cần lưu ý khôi phục `BIEN` trong `finally:` để không làm bẩn các hàng sau trong cùng tiến trình.

---

### F02 · `guard-clamp-test-coverage` · **P2** *(mới)*

- **Vị trí:** `ops/specs/wp2195/noi-dung-r1.patch` (`.claude/dev/packet_loop_test.py` dòng 21863–21899: `_gd_kep_canh` và bốn đột biến `gd2065_t_canh_*`; dòng 9379–9408: `_gd_ban_test`, `chay_suite`).
- **Nguyên nhân lớp & quét cả lớp:** Ca canh mới `gd2065_kep_canh` và 4 đột biến `gd2065_t_canh_*` được thêm để canh nhánh kẹp `gd2065_` của `chay_suite`, nhưng bỏ sót hai bất biến cốt lõi của G1:
  1. **Không canh ngoại lệ ngoài `OSError` khi nạp bộ gốc (`S3`):** Trong `_gd_kep_canh`, hàng `nap_hong` chỉ ném `OSError(24, "gd")`, và `MUTANTS` chỉ đột biến `str(...)` thay vì thu hẹp `except Exception`. Nếu nhánh `else:` trong `chay_suite` đổi thành `except OSError:` + `except Exception: pass`, mọi lỗi nạp khác (`UnicodeDecodeError`, `ImportError`, `SyntaxError`, `RuntimeError`) giữ nguyên `ket[ten] = v` thành **`GIET` giả** — nhưng **cả `gd2065_kep_canh`, cả 14 đột biến `MUTANTS`, lẫn toàn bộ `nghiem_thu.py` (`gian` 14/14, `phan_chung` 10/10, `duong` 44/44, `bien` 25/25)** đều không phát hiện.
  2. **Không canh việc chấm bằng `o._gd_kep` của bộ gốc thay cho `_gd_kep` của chính bản đột biến (`S6`):** Trong `_gd_kep_canh`, `self._gd_kep` và `o._gd_kep` giống hệt nhau nên ca không phân biệt được gọi `o._gd_kep(...)` với tự gọi `_gd_kep(...)`. Nếu nhánh `else:` đổi sang tự chấm (`kq = _gd_kep(...)`, `ket[ten] = kq`, `_gd_ban_test` dùng `_TinDungGia`), **`gd2065_kep_canh` vẫn xanh trọn (`SONG`)** và toàn bộ bộ test/CI trong kho không có ca hay đột biến nào bắt được, trong khi đột biến của `_gd_kep` (`bo_goc`) gặp sự cố kéo dài lại tự cấp **`GIET` giả** (mở lại đúng lỗi tự chấm của `wp2065` r2). *(Chỉ hàng 10 của `NT gian` bên ngoài mới bắt được `S6`, và `NT gian` không chạy trong CI.)*
- **Hậu quả cụ thể:** Một thay đổi phá nhánh kẹp `gd2065_` theo kiểu `S3` cấp `GIET` giả khi `_gd_nap_goc()` ném ngoại lệ ngoài `OSError` mà **cả bộ test lẫn mọi phép nghiệm thu NT đều xanh 100%**; thay đổi kiểu `S6` mở lại đường đột biến tự chấm chính nó và cấp `GIET` giả mà **toàn bộ CI (`packet_loop_test.py`) xanh 100%**.
- **Cách tái hiện chạy được (đã chạy tại M4 & M5 trong `rv1`):**
  1. *`S3` lọt cả bộ test lẫn `NT gian`, cấp `GIET` giả:* Trên bản sao `cay-H`, thay khối `except Exception as ex:` ở `chay_suite` (dòng 9406–9407) bằng `except OSError as ex: ket[ten] = _TinDungGia(...)` + `except Exception: pass`:
     - `chay_suite(CANONICAL, td, {'gd2065_kep_canh'})` ⇒ **`SONG | None`** (M4).
     - `NT gian 0 14` (`sao_enospc keo_dai`, 98,8s), `gian 1 14` (16,4s), `gian 2 14` (20,2s) ⇒ cả ba **`ok`, `rc=0`** (M5).
     - Khi `_gd_nap_goc` ném `UnicodeDecodeError('utf-8', b'\xff', 0, 1, 'corrupt')` ⇒ `chay_suite` trả **`GIET`** (`S3_FALSE_GIET: GIET | "ChotB4: ('gd2065_thu', 'infra glitch')"`, M5).
  2. *`S6` lọt toàn bộ bộ test trong kho, cấp `GIET` giả:* Trên bản sao `cay-H`, đổi `o._TinDungGia` → `_TinDungGia` trong `_gd_ban_test`, đổi `o._gd_kep(...)` → `_gd_kep(...)` và `ket[ten] = kq` trong `chay_suite`:
     - `chay_suite(CANONICAL, td, {'gd2065_kep_canh'})` ⇒ **`SONG | None`** (M4, M5); `NT gian 1 14` & `2 14` ⇒ **`ok`, `rc=0`** (M5).
     - Khi `_gd_kep` của bản đột biến bỏ vế `g is not None` dưới sự cố kéo dài (cả M lẫn G cùng đỏ `ChotB4`) ⇒ `chay_suite` trả **`GIET`** (`S6_SELF_JUDGE_FALSE_GIET: GIET`, M5).
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `_gd_kep_canh` và bảng `MUTANTS` trong `.claude/dev/packet_loop_test.py` (`noi-dung-r1.patch`), cập nhật số hàng/số đột biến và `patch-id`/`numstat` ở `wp2195-r1.md` cùng `nghiem_thu.py` (`dot_bien`).
  - *Vá thế nào:*
    1) Trong `try:` của `_gd_kep_canh`, đầu độc tạm `globals()["_gd_kep"] = lambda v1, *a: v1` (lưu và khôi phục trong `finally:`) — mọi đường tự chấm `_gd_kep` lập tức đỏ ở hàng `mot_lan`/`goc_do`/`nguyen_ven`; thêm đột biến `gd2065_t_canh_tu_cham` thay `o._gd_kep(` thành `_gd_kep(` (hoặc cặp thay `o._gd_kep` + `_gd_doi`).
    2) Thêm 1 hàng `nap_hong_khac` trong `_gd_kep_canh` cho `_gd_nap_goc` ném `RuntimeError("gd")` (hoặc `UnicodeDecodeError`), đòi `TIN_DUNG_GIA` + `"kẹp giàn hỏng: RuntimeError: "` + `"M"`, và thêm đột biến `gd2065_t_canh_chi_oserror` đổi `except Exception as ex:` (trong `else:` của `chay_suite`) thành `except OSError as ex:`.
  - *Ca test khoá nó:* Chạy lại `S3` và `S6` trên `gd2065_kep_canh`: cả hai phải đỏ (`ChotB4("gd2065_kep_canh", ...)`), và hai đột biến mới đều `ok` trong `NT dot_bien`.
  - *Bản vá này có thể đẻ ra gì:* Thay đổi `noi-dung-r1.patch` làm đổi `patch-id`, `numstat`, tổng số đột biến `gd2065_` (14 → 16, nhớ cập nhật `assert len(moi) == ...` và `manh(a, ...)` trong `nghiem_thu.py`), và đòi chạy lại A1–A6 trên revision mới.

---

### F03 · `windows-path-length-margin` · **P3** *(mới)*

- **Vị trí:** `ops/specs/wp2195-r1.md` (mục `thay_doi_so_voi_wp2065_r3` dòng 55).
- **Vấn đề:** Đặc tả ghi *"Đo trên Linux: tệp dài nhất dưới thư mục ấy là 119 ký tự, tính sau thư mục tạm"*. Phép tính từng tầng (M3) cho thấy:
  - `119` là độ dài của tệp `.git` còn lại **sau** bước `git checkout -q master` (`h-XXXXXXXX\k-ZZZZZZZZ\sr1985_n-<16>\d1106-YYYYYYYY\w\.git\objects\ab\<38hex>` = `119` ký tự sau `%TEMP%`).
  - Đỉnh tức thời thực sự tạo ra trên đĩa **trước** bước `git checkout -q master` trong `_d1106_kho` là `w\ops\land\pr1440-wp1319-provenance\ci-provenance-44669622916\provenance.yaml` (77 ký tự) ⇒ **`140` ký tự sau `%TEMP%`** (`176` trên `DESKTOP-T9R33P2`, `180` trên `windows-latest`, dự phòng 79–83 ký tự dưới ngưỡng 259).
  - Ngoài ra, đột biến sản phẩm `gd2065_sp_n1` (do bản vá này thêm vào `MUTANTS`) chạy trong `packet_loop_test_XXXXXXXX\mut_<16>\k-ZZZZZZZZ\...` đạt **`176` ký tự sau `%TEMP%`** (`212` local, `216` CI; dự phòng 43–47 ký tự dưới 259).
  - Rủi ro chạm trần 260 của `F07` cũ đã được giải quyết thật; đây thuần là sai số báo cáo con số đo nên xếp **P3**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Bảng `thay_doi_so_voi_wp2065_r3` hàng `F07` trong `ops/specs/wp2195-r1.md`.
  - *Vá thế nào:* Ghi rõ đỉnh tức thời của `gd2065_kep_mgm` là **`140` ký tự sau thư mục tạm** (`119` là tệp `.git/objects` còn lại sau checkout), và `gd2065_sp_n1` đạt **`176` ký tự sau thư mục tạm** (`212` local / `216` CI, đều xa ngưỡng 259).
  - *Ca test khoá nó:* Phép tính độ dài đường dẫn trên `pr1440-wp1319-provenance\...\provenance.yaml` qua cả 4 lượt `gd2065_kep_mgm` và `gd2065_sp_n1`.
  - *Bản vá này có thể đẻ ra gì:* Không đổi mã; chỉ cập nhật văn bản đặc tả khi ra r2.

---

### F04 · `spec-stale-reference` · **P3** *(mới)*

- **Vị trí:** `ops/specs/wp2195-r1.md` (mục `pham_vi_e` dòng 235).
- **Vấn đề:** Câu *"Chủ kho duyệt băm (E2): **#2065** không thuộc Mission nào có `plan_hash` đã duyệt, nên QĐ2 của `ADR-0067` không cho tự đóng băng"* sót số Issue cũ `#2065` chép từ `wp2065-r3.md` thay vì `#2195`. Lỗi diễn đạt ⇒ **P3**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* Dòng 235 mục `pham_vi_e` của đặc tả `wp2195`.
  - *Vá thế nào:* Đổi `#2065` thành `#2195` (hoặc `#2195` kế nhiệm `#2065`).
  - *Ca test khoá nó:* Rà soát mọi chỗ nhắc `#2065` trong đặc tả `wp2195` chỉ dùng cho tham chiếu lịch sử.
  - *Bản vá này có thể đẻ ra gì:* Không đổi mã.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

### Các lớp của lượt 1 (khớp `dac_ta-1.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2195`) | Nguồn, cách vá chung & phép kiểm đóng lớp |
|---|---|---|---:|---:|---|
| `acceptance-observation` | `["F01"]` | `mo` | `P2` | **3** (kế thừa 2 + `dac_ta` 1) | **Cần 1 mục sổ `xet_lai_cach_lam` neo `(dac_ta, 1)` theo `ADR-0069` Q3/Q4.2** (lần 5 mới dừng cứng). Đòi bằng chứng dương khớp cơ chế phá trong mọi nhánh `phan_chung`, gọi thật `bien()` ở hàng 8, khoá bằng 5 phản chứng `B1,B2,B3,B5,B6` đều ra `LECH` (`rc=1`) |
| `guard-clamp-test-coverage` | `["F02"]` | `mo` | `P2` | 1 (mới) | Đầu độc tạm `globals()["_gd_kep"]` trong `_gd_kep_canh`, thêm hàng `nap_hong_khac` (ngoại lệ ngoài `OSError`) và 2 đột biến tương ứng trong `MUTANTS`; khoá bằng việc `S3` và `S6` đều bị `gd2065_kep_canh` bắt đỏ và cả 2 đột biến chết trong `NT dot_bien` |
| `windows-path-length-margin` | `["F03"]` | `mo` | `P3` | 1 (mới) | Sửa con số đường dẫn trong đặc tả từ `119` (hậu-checkout) thành đỉnh tức thời `140` cho `gd2065_kep_mgm` và `176` cho `gd2065_sp_n1` |
| `spec-stale-reference` | `["F04"]` | `mo` | `P3` | 1 (mới) | Đổi `#2065` thành `#2195` ở mục `pham_vi_e` dòng 235 |

### Trạng thái 6 lớp kế thừa từ `wp2065` (`hinh_dang_ke_thua`, `ADR-0069` Q3–Q4)

| `class_slug` kế thừa | Vào `wp2195` | `dac_ta` 1 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---|
| `acceptance-observation` | 2 | **+1 (`F01`)** | **3** | Cần 1 mục sổ `xet_lai_cach_lam` mới neo `lop=acceptance-observation loai=dac_ta luot=1` (Q4.2, Q6) |
| `review-scope-invariant` | 2 | 0 | 2 | Không phát hiện vi phạm |
| `spec-ref-acceptance-coverage` | 2 | 0 | 2 | Không phát hiện vi phạm |
| `baseline-population-evidence` | 2 | 0 | 2 | Số đếm B/H, A1–A5, `do1` khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 2 | Khai `windows: required`, A8 neo M3 (a)–(c) và M9; tách rõ NT Windows không thay A8 |
| `spec-ref-source-semantics` | 2 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| S1 | Tái kiểm `F02` cũ trên `NT gian` và phá nhánh kẹp `gd2065_` theo 7 cách khác `PHA` | Chạy `gian 1 14` & `gian 6 14` trên `cay-H` (M4); chạy 7 phép phá `S1`–`S7` trên bản sao cô lập trong `rv1` với `NT gian 1 14`, `2 14`, `0 14` (M5) | Xác nhận `gian 6 14` đã hết lỗi `CliSapDo` (`LECH`, `rc=1`); **bắt được `F01` (P2):** cả 7/7 phép phá `S1`–`S7` đều qua `gian 1/2 14` (`ok`, `rc=0`), riêng `S1`–`S4` qua trọn 14/14 hàng `gian` |
| S2 | Săn chỗ khác trong `nghiem_thu.py` in `ok` / trả `rc=0` mà không đo gì | Đọc trọn 317 dòng `nghiem_thu.py`; kiểm 16 bộ đối số sai (M2); chạy phản chứng `B1`, `B2`, `B3`, `B5`, `B6` trên `phan_chung` (M4, M5) | 16/16 đối số sai đều trả `rc=2`; **bắt được `F01` (P2):** `phan_chung` trả `ok`, `rc=0` ở cả 5 phản chứng (`B1` ruột `bien` luôn `True`, `B2` `chay` sập `CliSapDo`, `B3` `PHA` rỗng trong hộp cát, `B5`/`B6` `duong` sập/luôn `SONG`) |
| S3 | Soi `gd2065_kep_canh`, 4 đột biến `gd2065_t_canh_*` và săn cách sửa cấp `GIET` giả lọt cả bộ test lẫn NT | Chạy `gd2065_kep_canh` và 4 đột biến `gd2065_t_canh_*` xem exact kill reason (M2); thử 7 phép phá `S1`–`S7` trên `gd2065_kep_canh` và chạy chứng minh `GIET` giả cho `S3`, `S6` (M4, M5) | 4/4 đột biến `gd2065_t_canh_*` chết đúng hàng/lý do; **bắt được `F02` (P2):** `S3` cấp `GIET` giả khi `_gd_nap_goc` ném `UnicodeDecodeError` và lọt cả bộ test lẫn mọi lệnh `NT`; `S6` (tự chấm) cấp `GIET` giả dưới sự cố kéo dài và lọt toàn bộ bộ test trong kho |
| S4 | Đọc trọn 264 dòng `noi-dung-r1.patch` tìm đường tín dụng giả / mất điểm giết thật & đối chiếu *Điều được hứa*, L1, L2 | Đọc từng hàm `_chay_mot_luot`, `_gd_kep`, `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`, `chay_suite`, `_gd_tiem`, `_gd_kep_mgm`, `_gd_kep_canh` | Không tìm thấy đường cấp `GIET` giả trên mã nguyên vẹn ngoài L1/L2; chiều mất điểm thật đều về `TIN_DUNG_GIA` an toàn; ghi chú biên `sr1985_cham_ha_tang` (0 đột biến nhắm) |
| S5 | Tái kiểm `F07` cũ — tính độ dài đường dẫn Windows (`LongPathsEnabled = 0`) cho 4 lượt + đột biến sản phẩm | Kiểm `LongPathsEnabled=0`, `TEMP` (M1), tính từng tầng trên tệp thật `pr1440-wp1319-provenance` (M3) | Rủi ro MAX_PATH của F07 đã đóng thật (`140` sau `%TEMP%` cho 4 lượt `gd2065_kep_mgm`, `176` cho `gd2065_sp_n1`, dư 43–83 ký tự dưới 259); **bắt được `F03` (P3):** số `119` trong đặc tả chỉ là tệp `.git` hậu-checkout |
| S6 | Kiểm tương thích `#2188` (`doi_ten_rieng`, `trung2188_*`) và phần giao nhau `#2181` | Kiểm vị trí `doi_ten_rieng`, chạy `trung2188_ham`, `trung2188_hai_cua`, `moc_*`, và 3 đột biến `t2188_*` nhắm `chay_suite` (M2); soi nhánh `BoQua` ở `_chay_mot_luot` | Tương thích hoàn toàn với `#2188`; phần giao nhau `#2181` khai đúng mã |
| S7 | Chạy trực tiếp trên Windows (`bien 0 4`, `duong`, `phan_chung`) từng lệnh một & đối chiếu `GOC\do1` | Chạy M6 (`bien 0 4`), M7 (`duong` trọn 44 hàng), M8 (`phan_chung 0/2/4/8/9 10`); đọc đối chiếu toàn bộ log `do1` | Phần chạy được trong hộp cát (`bien 0 4` 5/7, `duong` 24/44, `phan_chung` 4/5) khớp 100% với `do1`; phần `git push`/`git clone --shared` hỏng `rc=128` ghi `KHÔNG ĐO ĐƯỢC` |
| S8 | Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, OID trần, `pham_vi_e`, *Việc của Executor* và thứ tự `ADR-0060` M3 | Kiểm M1, M2, đối chiếu `wp2065` `dac_ta-1..3.json`, đọc trọn `wp2195-r1.md` | Khớp toàn bộ A1–A8, số đếm, 6 lớp kế thừa (mỗi lớp 2), OID ADR-0055/0053, classifier `sensitive`; chốt Windows `required` tại bước 2 M3 + M9; **bắt được `F04` (P3):** `#2065` ở `pham_vi_e` dòng 235 |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của `wp2195` sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib` (`noi-dung-r1.patch` thêm dòng có `subprocess.run`, `encoding="utf-8"`, `pathlib.Path.read_bytes`);
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.**

Hệ quả cho PR mã tương lai: bắt buộc chạy trên máy Windows của chủ kho qua Desktop Commander theo `ADR-0057`/`0058`/`0059` (đưa ứng viên bằng git bundle theo **M4**, cộng thêm vào Windows CI, không thay), đạt đủ **M3 (a)–(c)** (cặp nền B và ứng viên H cùng máy trong cùng một lệnh, trọn tập test bắt buộc không `skipped`/`not_run`, tập đỏ H ⊆ tập đỏ B, ca đỏ trong write set do chủ kho quyết). Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` là bắt buộc** (K7). Phép đo `nghiem_thu.py` ngoài hộp cát của người soạn (`GOC\do1`) và các phép đo trong hộp cát ở lượt review này đều **không** thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` (`git push`) và `git clone --shared` trong hộp cát AppContainer Windows:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, 2/7 hàng `bien 0 4` (`D07`, `D13`), 20/44 hàng `duong`, 5/14 hàng của `gd2065_kep_mgm` (`git_con_mot_lan`, `doc_tep_mot_lan`, `doc_tep_keo_dai`, `that_g`, `that_n1`), và `phan_chung 9 10` (`dot_bien | trả giả`, `git clone --shared` trả 128) — tất cả bị chặn ở `rc=128` trong hộp cát này và ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Bare Ruff lint (A6):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python cục bộ chưa cài `ruff` (`No module named ruff`, `shutil.which('ruff')=None`).
- **`GOC\cay-B` và `duong --nen`:** thư mục `cay-B` bị `Permission denied` trong hộp cát (`duong --nen` `not_run`); nội dung nền `6504f715` đối chiếu qua `git -C cay-H show HEAD:...`.
- **Các mảnh còn lại của `nghiem_thu.py`:** 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 12 mảnh `gian`, 5 mảnh `phan_chung` (`1, 3, 5, 6, 7 / 10`), và `dot_bien` trọn 14 đột biến trên `cay-H` (`not_run` để giữ tổng lượt dưới 60 phút).
- **A7, A8 và P0 thực thi trên máy Executor:** 16 mảnh `packet_loop_test_manh.py --manh`/`--gom`, `tl.py --selftest`, lượt Windows M3 (a)–(c) ngoài hộp cát, `full_mutant_audit` (M9), và gọi thật `launcher.py run ... agy_route.py exec` (thuộc giai đoạn thi công/sau approve).
- **Trạng thái trực tuyến trên GitHub (không gọi mạng):** chưa kiểm trực tuyến Issue `#2195`, sổ tách `issuecomment-8239101230` trên `#2065`, `#2181`, CI master `6504f715`, và người đang giữ lease `.claude/dev/packet_loop_test.py`.
- **Nguyên nhân lần `python.exe` sập `0xc000070a` ở `do1/gian.log`:** `KHÔNG ĐO ĐƯỢC` trong phiên review này.

KET_LUAN: changes_requested

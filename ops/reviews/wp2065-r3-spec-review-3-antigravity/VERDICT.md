# Review đặc tả lượt 3 · `wp2065` r3 · #2065

**`changes_requested`** · 0 P0, 0 P1, 1 P2 (`F02`), 1 P3 (`F07`) · Hội tụ lớp lượt 2 → 3: `|F|/|U| = 1/2` (**50%**).

Bản vá mã `ops/specs/wp2065/noi-dung-r3.patch` đã đóng **thực sự** cơ chế cốt lõi của `F02` ở lượt 2 trên ca canh `gd2065_kep_mgm` (đưa chính ca canh qua kẹp M–G–M với bộ test gốc `o = _gd_nap_goc()` làm người chấm, `_gd_doi` đổi lớp qua biên module, và `TemporaryDirectory` riêng): toàn bộ phép tự tiêm độc lập `B1a`–`B1f` trên cây r3 đều trả `TIN_DUNG_GIA` (`CANONICAL` 5/5, bản trung tính 4/4 phần chạy xong trước hạn lệnh, và `B1f` chế độ nền rỗng `--dot-bien` không còn cấp `ok`), đồng thời `gd2065_t_bo_goc` vẫn giữ `GIET` dưới sự cố một lần ở M1 và chuyển an toàn sang `TIN_DUNG_GIA` khi sự cố rơi vào G. `F06` (`spec-change-tracking-precision`) và bốn finding cũ (`F01`, `F03`, `F04`, `F05`) đều đạt **`ĐÃ VÁ THẬT`**.

Tuy nhiên, phép nghiệm thu mới **A4a (`ops/specs/wp2065/r3/nghiem_thu.py` hàm `gian`)** — vốn là cửa nghiệm thu **duy nhất** kiểm nhánh kẹp ca canh `gd2065_` — lại **tự sinh lỗ hổng quan sát cùng lớp `F02` (`acceptance-observation` — `VÁ SINH LỖI MỚI`, P2)**:

1. **`F02` (`acceptance-observation`, P2 — `VÁ SINH LỖI MỚI`, lớp kế thừa từ `-7`, chạm lần tính thứ 5):** Trong `r3/nghiem_thu.py` dòng 167–168, `gian()` chỉ kiểm `hang in ("TIN_DUNG_GIA", "BO_QUA")` và `trung[:1] == [1]` (không đòi lý do bác đúng vế `bản gốc cũng đỏ` / `đỏ không lặp lại: None`, không đòi `trung == [1, 2, 3]` ở `keo_dai`), rồi **chủ động đổi chuỗi `"CliSapDo"` thành `"Cli-SapDo"` khi `dung` đúng**, làm mù hoàn toàn chốt `HONG` của `cham()`. Hậu quả đo trực tiếp bằng hai phản chứng chạy được:
   - Trên **`cay-H3b` nguyên vẹn** trong hộp cát Windows (nơi `git push` trả 128 và ném `CliSapDo`), `r3/nghiem_thu.py gian 2 4` vẫn in **`ok`** cho cả 3 hàng (`TONG: 3/3`) và thoát **`rc=0`**, dù `mkdtemp_enospc mot_lan` sập ở lượt G vì `CliSapDo: ... git push ... 128` (bản gốc đỏ vì `CliSapDo`, chưa đo phục hồi M2).
   - **Độc lập hộp cát** (chạy y hệt trên Linux và Windows ngoài hộp cát): khi **phá sạch nhánh `else:` kẹp `gd2065_`** trong `chay_suite` thành `ket[ten] = _TinDungGia(f"pha ruot gian: {v}")` (không bao giờ gọi `_gd_nap_goc`, `o._gd_kep`, `_gd_ban_test`, `_gd_doi`), `r3/nghiem_thu.py gian 2 4` vẫn in **`ok`** cả 3 hàng (`git_unicode keo_dai`, `mkdtemp_enospc mot_lan`, `B1f`) với `trung=[1]`, **`TONG: 3/3`**, thoát **`rc=0`** (42,4s).
2. **`F07` (`windows-path-length-margin`, P3 — mới):** Đặc tả mục `nghiem_thu` khai *"bản này còn 201"* ký tự tính sau thư mục tạm trên Windows (`LongPathsEnabled = 0`). Đo và tính chính xác trên mã r3 cho thấy `201` chỉ là độ dài của lượt `baseline` (`237` trên `DESKTOP-T9R33P2`, `241` trên `windows-latest`), trong khi lượt đột biến M1 của `gd2065_t_kep_hong_van_giet` (chạy qua hàng 8–9 `doc_tep_*` trước khi đỏ ở hàng 10 `kep_hong`) đạt **`213` ký tự sau thư mục tạm** (`mut_XXXXXXXXXXXXXXXX` dài hơn `baseline` 12 ký tự) ⇒ `249` ký tự trên `DESKTOP-T9R33P2` (còn 10 ký tự dự phòng), `253` trên `windows-latest` (`runneradmin`, còn 6 ký tự dự phòng), và vượt ngưỡng cắt thực đo `260` ký tự (`FileNotFoundError`) hễ `len(TEMP) >= 46`.

**CẢNH BÁO DỪNG CỨNG `ADR-0069` Q4.3 & Q2:** `F02` đưa lớp kế thừa `acceptance-observation` lên **lần xuất hiện thứ 5** (2 kế thừa từ `-7` + `dac_ta` 1 + `dac_ta` 2 + `dac_ta` 3). Theo **`ADR-0069` Q4 mục 3 và Q3**, lần xuất hiện thứ 5 là **dừng cứng bắt buộc tách sang packet kế nhiệm** (Q3 mục 2, không ghi sổ để đi tiếp, và không áp nhánh thu hẹp Q3 mục 1 vì dừng cứng Q4 độc lập với trần 3 revision của Q2).

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md`.
- **Kho đọc `GOC\kho` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065\kho`):**
  - Exact HEAD SHA: `e11300e31d6fd60a6c61b745bc2a3f63fd4898e0` (khớp yêu cầu).
  - Exact tree hash: `071cd05fbfeb9b2f0e1b2133250cb44035d324e7`.
  - Worktree: sạch trước và sau toàn bộ phiên (`git status --short --ignored` rỗng; `is-shallow=false`).
- **Đặc tả:** `ops/specs/wp2065-r3.md`, SHA-256 `cb0b4bfeefdd77c8c1e8ac742186ab4ea0a6d350ffd2a49800a75705dfaa643e` (khớp yêu cầu).
- **Ba tệp kèm r3 trong `kho\ops\specs\wp2065\`** (đều khớp SHA-256 bảng đặc tả):
  - `noi-dung-r3.patch`: `a6f991fc63b855f25fa571001789b40c49d19c9f2b7fd0d052379a840e8caf81`
  - `r3/nghiem_thu.py`: `6e9a4107d59a177a8b0f870220b172ec5fc520de79cb6533f9dab0e91930eb63`
  - `r3/tiem_nen.py`: `b1ecc3e9c61c7e18370687394abc0c2508bd40a8206120f99e9f244877db1ab6`
- **Cây chạy `GOC\cay-H3b` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065\cay-H3b`):**
  - Exact HEAD SHA: `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, tree `eed5ee8f645abe931d1089640d29331792b7bbf1`.
  - Trạng thái: bẩn duy nhất `.claude/dev/packet_loop_test.py`, diff trùng nguyên byte với `noi-dung-r3.patch` (`14969` byte), `git patch-id --stable`: `cc4c790957d4edadf69c5fbb183dfd29da827cb6`, `git diff --numstat`: `167` thêm / `4` xoá. Không chỉnh sửa `kho` hay `cay-H3b`; mọi tệp tạm chỉ tạo trong `GOC\rv3` và đã dọn sạch trước khi chốt.
- **Đối chiếu lời khai `GOC\do3b` và `GOC\do3` (chỉ đọc, không chép làm số tự đo):**
  - `do3b\chay.ps1` chạy tuần tự 4 phép trên `cay-H3b` (`dotbien` 1775s, `duong` 480s, `bien` 432s, `gian` 3066s — tổng 5753s, cả bốn `rc=0`, `*.err` đều 0 byte); cộng `do3\nen.log` (`do3\kq1.txt`: `nen rc=0 55s` trên `kho` = B, byte `packet_loop*.py` trùng `c2bd2a89`) là `5808s ≈ 96,8 phút` (khớp *"tổng khoảng 97 phút"*). `do3b\sua.py` xác nhận bản vá `do3b\mau3.patch` khớp SHA-256 `a6f991fc...`; `do3b\chay.ps1` ghi `SONG SONG voi: session_015GtxrZLX6kapqVuph5gZeM`.
  - `do3\dotbien.log` (bản nháp r3 cũ, nơi `_gd_ban_test` còn lồng `k-` trong `tmp`) đỏ đúng 6/10 đột biến `gd2065_t_*` (`TÍN DỤNG GIẢ`); `do3\cd1.py` chỉ bọc `T.chay_suite` ở lượt nền chứ không bọc `suite` đột biến nên `do3\cd1.err` không ghi được thông báo lỗi gốc của lần đỏ — khớp lời khai của đặc tả.
  - Trên phần tự chạy được trong hộp cát (`bien 0 4`: 5/7 `ok`; `duong`: 24/44 `ok`, gồm cả 4/4 `boqua_os`), kết quả tự đo khớp 100% với `do3b`. Các ca đụng `git push` cục bộ (`goi_d4`, `n1_*`) trong hộp cát trả `HONG` (`rc=128`) theo đúng thiết kế và ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình suy luận rất cao trong phiên chạy; mức bằng chứng họ model: tự khai theo cấu hình phiên, không có biên nhận máy đo độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** `Windows-11-10.0.26300-SP0` (64-bit), Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, `LongPathsEnabled = 0`, `TEMP = C:\Users\<nguoi-dung>\AppData\Local\Temp` (35 ký tự), chạy tuần tự từng lệnh một trong hộp cát chuẩn (không gọi mạng, không bypass sandbox, không dừng tiến trình ngoài, không đụng `KHOA.txt`).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 6/6 finding từ lượt 1 và lượt 2 (`F01`–`F06`) bằng phép đo tự chạy trên `cay-H3b` và bản sao trong `rv3`. *(Lưu ý `ADR-0069` Q5 / `packet_loop.py kiem-verdict`: trong `dac_ta-3.json`, mảng `doi_chieu` chỉ chứa các finding của lượt liền trước `dac_ta-2.json` là `F02` và `F06` để qua chốt `_vl_chuyen`; bảng dưới đối chiếu trọn `F01`–`F06` theo yêu cầu kiểm toàn chuỗi.)*

| ID lượt trước | `class_slug` | Mức trước | Nhãn đối chiếu | Bằng chứng tự đo trên r3 |
|---|---|---|---|---|
| `F01` | `mgm-signature-instability` | P2 (đóng ở r2) | **`ĐÃ VÁ THẬT`** | Bản vá r3 giữ nguyên việc bỏ hẳn phép so dấu hiệu đỏ (`_gd_kep` chỉ đòi `goc != mut`, `g is None`, `m` là `GIET` mở đầu `ChotSr1985: ` / `ChotB4: `); tự đo M7 (`bien 0 4`): `ok M-UPPER-OID n2_dong_nhat_bo_thu GIET`. |
| `F02` | `acceptance-observation` | P2 (mở ở r2) | **`VÁ SINH LỖI MỚI`** | **Phần đã vá thật:** bản vá mã `noi-dung-r3.patch` kẹp chính `gd2065_kep_mgm` qua `o._gd_kep` — tự tiêm độc lập M3/M4 (`exp_b1_part1.py`, `exp_b1_part2.py`) cho `B1a`–`B1e` trên `CANONICAL` 5/5 `TIN_DUNG_GIA` (`turns=1`, `hits=[1]`), `B1a`–`B1d` trên bản trung tính 4/4 `TIN_DUNG_GIA` (`turns=3`, `hits=[1, 2, 3]`, `bản gốc cũng đỏ`), `B1f` nền rỗng `--dot-bien` không còn `ok` (`gd2065_t_bo_goc` ⇒ `VẪN XANH` không lỗi / `TÍN DỤNG GIẢ` dưới `ENOSPC`, `rc=1`, `hits=10`); 12/12 đối số sai của `r3/nghiem_thu.py` trả `rc=2` (M2); `dot_bien` kiểm nền xanh trọn (`BỎ QUA: 0`) và dòng `ok` từng đột biến. **Lỗi mới cùng lớp do bản vá r3 sinh ra:** cửa nghiệm thu mới A4a (`r3/nghiem_thu.py gian` dòng 167–168) đổi `"CliSapDo"` thành `"Cli-SapDo"` khi `dung` đúng và không đòi lý do bác đúng vế hay `trung == [1, 2, 3]` ở `keo_dai`. Tự đo M5: `NT gian 2 4` trên **`cay-H3b` nguyên vẹn** trong hộp cát trả **`TONG: 3/3`, `rc=0`** dù `mkdtemp_enospc mot_lan` sập ở lượt G vì `CliSapDo: ... git push ... 128`; và khi **phá sạch nhánh `else:` kẹp `gd2065_`** (không gọi `_gd_nap_goc`/`o._gd_kep`, độc lập hộp cát), `NT gian 2 4` vẫn trả **`TONG: 3/3`, `rc=0`** (42,4s). Mang sang thành `F02` (P2). |
| `F03` | `mgm-fault-model-contract` | P2 (đóng ở r2) | **`ĐÃ VÁ THẬT`** | `chay_suite` vẫn bác ngay `BoQua` không `OSError` ở lượt 1 trước khi kẹp; tự đo M8 (`duong`): 8/8 hàng `boqua` (`N2`, `I`) đều `ok` (`TIN_DUNG_GIA`, `[1]`), 4/4 hàng `boqua_os` đều `ok` (`BO_QUA`, `[1]`); lời hứa & L1/L2 mở rộng nhất quán sang `gd2065_kep_mgm`. |
| `F04` | `windows-executor-portability` | P3 (đóng ở r2) | **`ĐÃ VÁ THẬT`** | A6 giữ `python -m ruff check --select F` bản ghim CI (`ruff==0.17.8` xác minh ở `ci.yml:198,1148`), P0 giữ kiểm `python -m ruff --version` (M1 đo `No module named ruff` ⇒ P0 dừng fail-closed), 4 trường danh tính + bác `khai_bao_cli`, chạy mảnh lần lượt, bước 3 chạy ngoài hộp cát `agy`. |
| `F05` | `spec-patch-docstring-drift` | P3 (đóng ở r2) | **`ĐÃ VÁ THẬT`** | Docstring `_sr_cham_ha_tang` trong `noi-dung-r3.patch` giữ khớp `_chay_mot_luot`; A1 khớp `patch-id=cc4c7909...7cb6` và `numstat=167 4` (M1). |
| `F06` | `spec-change-tracking-precision` | P3 (mở ở r2) | **`ĐÃ VÁ THẬT`** | `hinh_dang_ke_thua` đã sửa rõ thành *"sáu lớp kế thừa ở bảng thứ nhất"* và tách ngưỡng cho *"Lớp mới ở bảng thứ hai"*, thêm cột `dac_ta 2`; `thay_doi_so_voi_r2` khai đủ hai điểm sót của r2 (`BoQua` kèm `OSError` và `#2176`); `boqua_os` được đưa lại vào A2 (44 tổ hợp, 11 dòng nền B) và tự đo M8 cho 4/4 hàng `boqua_os` `ok` (`SONG`, `BO_QUA [1]`). |

Tỷ lệ hội tụ theo lớp lượt 2 → 3 (`PROTOCOL §12`): `U = 2` lớp mở cuối lượt 2 (`acceptance-observation`, `spec-change-tracking-precision`); `F = 1` lớp đóng (`spec-change-tracking-precision`) ⇒ **`|F|/|U| = 1/2` (50%)**. Lớp mang sang: `acceptance-observation` (`F02`, P2). Lớp mới: `windows-path-length-margin` (`F07`, P3).

---

## Bảng đo thực tế

Mọi lệnh Python chạy tuần tự từng lệnh một với `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `python -W ignore`.

| # | Mục tiêu | Lệnh rút gọn | rc | Phân loại & kết quả tự đo |
|---|---|---|---:|---|
| M1 | Preflight SHA, tree, băm tệp, A1, `LongPathsEnabled`, Ruff | `git -C kho rev-parse HEAD`, `HEAD^{tree}`, `status --short --ignored`; SHA-256 `wp2065-r3.md` & 3 tệp r3; `git -C cay-H3b diff HEAD \| git patch-id --stable`; `--numstat`; `winreg` `LongPathsEnabled`; `python -m ruff --version` | 0 (git/py) / 1 (ruff) | `passed`: `kho` `e11300e3...98e0` (tree `071cd05f...24e7`, sạch, `is-shallow=false`); `wp2065-r3.md`=`cb0b4bfe...643e`; 3 tệp kèm khớp SHA-256; `cay-H3b` HEAD `c2bd2a89...a7d9` (tree `eed5ee8f...bbf1`), diff trùng byte `noi-dung-r3.patch`, `patch-id=cc4c790957d4edadf69c5fbb183dfd29da827cb6`, `numstat=167 4`; `LongPathsEnabled=0`, `TEMP` dài 35; Ruff: `KHÔNG ĐO ĐƯỢC` (`No module named ruff`) |
| M2 | OID ADR-0055/0053, classifier, số đếm B & H3b, AST, `ci.yml`, 12 đối số sai `r3/nghiem_thu.py` | Kiểm 3 phép OID ADR-0055 & ADR-0053; `_tinh_lop_tu_write_set`; đếm `CASES`/`MUTANTS` trên `kho` & `cay-H3b`; `ast.parse`; quét `ci.yml`; chạy `r3/nghiem_thu.py` với 12 bộ đối số sai (1m11s) | 0 (tổng) / 2 (12/12 đối số sai) | `passed`: ADR-0055 (`0`/`128`/`True`), ADR-0053 (`0`/`128`/`True`); classifier=`sensitive`; B=`2113` ca (`29` `sr1985_`), `2392` đột biến (`0` nhắm `sr1985_`); H3b=`2114` ca (`29` `sr1985_`, `1` `gd2065_`, `2` `moc_`), `2402` đột biến (`6` `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST`, `4` `gd2065_sp_*`); AST OK 3/3; `ci.yml` ghim `ruff==0.17.8` & Python `3.11`/`3.12`; 12/12 đối số sai (`[]`, `la`, `duong --co-la`, `bien 4 4`, `bien -1 4`, `gian 14 14`, `dot_bien 10 12`, `dot_bien 0 0`...) trả `rc=2` |
| M3 | **F02 tự tiêm độc lập `B1a`–`B1e`** (`rv3/exp_b1_part1.py`, không gọi `NT gian`) | Chạy `chay_suite` trên bản sao cô lập trong `rv3` (bỏ 5 hàng `git push`, giữ nguyên 100% `_gd_nap_goc`/`_gd_ban_test`/`_gd_doi`/`_gd_kep`/`chay_suite`, nền sạch `SONG None` 110,1s): tiêm `B1a`–`B1e` kéo dài trên `CANONICAL` và bản test trung tính (dừng ở 14m30s trước trần 15 phút khi đang chạy `NEU_P_B1e`) | 0 (phần đã in, dừng trước hạn 15 phút) | `passed` (xác nhận mã r3 đóng `B1a`–`B1e`): `CLEAN_BASE_CANONICAL=SONG None`; 5/5 `CAN_B1a`–`CAN_B1e` ⇒ **`TIN_DUNG_GIA`** (`turns=1`, `hits=[1]`, `bản nguyên vẹn, không có gì để giết`); 4/4 `NEU_P_B1a`–`NEU_P_B1d` ⇒ **`TIN_DUNG_GIA`** (`turns=3`, `hits=[1, 2, 3]`, `bản gốc cũng đỏ`); `NEU_P_B1e` và `NEU_1_B1a` dừng trước hạn 15 phút (`not_run`/chưa kết thúc) |
| M4 | **F02 tự tiêm độc lập `B1f` + giết thật dưới sự cố M1 / G** (`rv3/exp_b1_part2.py`) | Chạy `M.chay(T, [], {'gd2065_t_bo_goc', 'gd2065_sp_i'})` khi xoá `git_keo_dai` (không lỗi vs `ENOSPC` trong `shutil.copyfile` ở `k-*`); chạy `gd2065_t_bo_goc` khi tiêm `ENOSPC` `mkdtemp("sr-")` ở lượt 1 (M1) và lượt 2 (G) (6m50s) | 0 (proc) / `rc=1` (`M.chay` cả hai) | `passed` (xác nhận mã r3 đóng `B1f` và giữ giết thật): `B1f_NO_FAULT`: `gd2065_t_bo_goc` **`VẪN XANH`** (`rc=1`); `B1f_WITH_ENOSPC` (`hits=10`): `gd2065_t_bo_goc` **`chỉ chết vì CLI SẬP ⇒ TÍN DỤNG GIẢ`** (`rc=1`, không còn `ok`); `REAL_KILL_FAULT_M1`: **`GIET`** (`turns=3`, `hits=[1]`); `REAL_KILL_FAULT_G`: **`TIN_DUNG_GIA`** (`turns=3`, `hits=[2]`, `bản gốc cũng đỏ`) |
| M5 | **Đo Windows MAX_PATH (260) + Phản chứng `NT gian` false-`ok`/`rc=0`** (`rv3/exp_nt_gian_and_path.py`) | (A) Tạo thư mục/tệp `w\ops\land\...\provenance.yaml` (77 ký tự) ở tổng độ dài 249, 253, 258, 259, 260, 264; (B) chạy `r3/nghiem_thu.py gian 2 4` trên `cay-H3b` nguyên vẹn; (C) đọc `v` thô của `mkdtemp_enospc mot_lan`; (D) phá ruột nhánh `else:` kẹp `gd2065_` trong `chay_suite` rồi chạy `r3/nghiem_thu.py gian 2 4` (6m36s) | 0 (cả proc, (B) `rc=0`, (D) `rc=0`) | **PHÁT HIỆN `F02` (`VÁ SINH LỖI MỚI`, P2) & `F07` (P3):** (A) `249`/`253`/`258`/`259` `OK`; `260` `FileNotFoundError(errno=2)` (`dir=244`); `264` `FileNotFoundError(winerror=206)` (`dir=248`); tính độ dài r3: `baseline=201`, **`mut_M1=213`** (`249` trên `<nguoi-dung>`, `253` trên `runneradmin`); (B) `NT gian 2 4` trên `cay-H3b` trong hộp cát in **`3/3 ok`, `TONG: 3/3`, `rc=0`** (216,5s); (C) `v` thô của `mkdtemp_enospc mot_lan` có **`has_CliSapDo=True`, `bản gốc cũng đỏ: ... CliSapDo: ... git push ... 128`**; (D) nhánh `else:` kẹp `gd2065_` bị phá sạch vẫn cho `NT gian 2 4` in **`3/3 ok` (`trung=[1]`), `TONG: 3/3`, `rc=0`** (42,4s) |
| M6 | Tính chính xác độ dài đường dẫn `do3` vs `do3b` | Quét tệp thật trong `kho/ops/land/pr1440-wp1319-provenance` và cộng từng tầng thư mục của `_legacy_main`, `_gd_ban_test`, `_gd_kep_mgm`, `_gd_ban_sp`, `_d1106_kho` | 0 | `passed`: đuôi dài nhất `77` (`w\ops\land\pr1440-wp1319-provenance\ci-provenance-44669622916\provenance.yaml`); `do3`: `baseline=205`, `mut_M1=217`, `mut_GM2=228` (`264` trên `<nguoi-dung>` > 259); `do3b`: `baseline=201` (`237`), **`mut_M1=213`** (`249` trên `<nguoi-dung>`, `253` trên `runneradmin`), `mut_GM2=177` (`213`) |
| M7 | **A3 mảnh 0/4** (`r3/nghiem_thu.py bien 0 4`) | `PYTHONPATH=cay-H3b\.claude\dev python -W ignore kho\ops\specs\wp2065\r3\nghiem_thu.py bien 0 4` (2m21s) | 1 | 5/5 biến thể không `git push` đạt **`ok` (`GIET`)**: `A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`; 2/2 biến thể `n1_*` (`D07`, `D13`) in **`HONG TIN_DUNG_GIA CliSapDo: ... git push ... 128`** → `TONG: 5/7`, `rc=1` (hành vi thật `D07`, `D13`: `KHÔNG ĐO ĐƯỢC`) |
| M8 | **A2** (`r3/nghiem_thu.py duong` trọn 44 dòng trên `cay-H3b`) | `PYTHONPATH=cay-H3b\.claude\dev python -W ignore kho\ops\specs\wp2065\r3\nghiem_thu.py duong` (4m45s) | 1 | 24/24 dòng không `git push` (`git_bo_thu N2`, `boqua N2/I`, **`boqua_os N2`**, `git N2/I` × `[]`, `[1]`, `[1,2]`, `[1,2,3]`) đều **`ok`** (6 `SONG`, 3 `BO_QUA [1]`, 15 `TIN_DUNG_GIA` khớp lượt và lý do); 20/20 dòng `goi_d4` & `n1_*` in **`HONG TIN_DUNG_GIA [] CliSapDo: ... git push ... 128`** → `TONG: 24/44`, `rc=1` (hành vi thật 20 dòng sau: `KHÔNG ĐO ĐƯỢC`) |
| M9 | Sạch cây & `kiem-verdict` | Dọn sạch tệp/thư mục tạm trong `rv3`; kiểm `git status --short --ignored` trên `kho` & `cay-H3b`; `python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2065\review\verdict_lop\dac_ta-2.json rv3\dac_ta-3.json` | 0 | `passed`: `kho` sạch hoàn toàn; `cay-H3b` giữ nguyên duy nhất `.claude/dev/packet_loop_test.py` cùng `patch-id=cc4c7909...7cb6`; `kiem-verdict` trả `HỢP LỆ` |

Tóm tắt trạng thái đo tách biệt:
- **`passed`:** M1 (trừ Ruff), M2, M3 (9/9 ca đã xong), M4, M6, M9, 5/7 hàng `bien 0 4` (M7), 24/44 hàng `duong` (M8).
- **`failed` (phát hiện lỗi thực tế của r3):** M5(B, C, D) (`r3/nghiem_thu.py gian 2 4` trả `3/3 ok` + `rc=0` cả khi `CliSapDo` làm sập lượt G lẫn khi phá sạch nhánh kẹp `gd2065_` ⇒ `F02` P2); M5(A) + M6 (đường dẫn `mut_M1` dài 213 sau `%TEMP%`, lệch lời khai `201` ⇒ `F07` P3). *(Mã thoát `rc=1` của M7, M8 do `HONG` vì `git push` trong hộp cát là đúng thiết kế.)*
- **`skipped`:** 0.
- **`not_run`:** `NEU_P_B1e` và `NEU_1_B1a` (dừng M3 trước trần 15 phút), `duong --nen`, 3 mảnh `bien` còn lại (`1 4`, `2 4`, `3 4`), 3 mảnh `gian` còn lại (`0 4`, `1 4`, `3 4`), `dot_bien` đầy đủ 10 đột biến trên `cay-H3b`, A5 trọn 32 khoá, A7, A8.
- **`KHÔNG ĐO ĐƯỢC`:** hành vi thật các ca dùng `_d1106_kho` (`goi_d4`, `n1_*`, 5/14 hàng của `gd2065_kep_mgm`) trong Windows AppContainer sandbox (`git push` rc 128); bare Ruff lint A6 (`No module named ruff`); trạng thái trực tuyến Issue #2065 (hai mục sổ `issuecomment-8218310543` và `issuecomment-8220713670`, Issue #2176, CI master `c2bd2a89`).

---

## Kiểm tra nội dung đặc tả r3, diff r2→r3 và phép kẹp ca canh

1. **Phép kẹp ca canh `gd2065_kep_mgm` trong mã r3 (`_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`, `_gd_kep`, `chay_suite`):**
   - **Cơ chế đổi lớp `_gd_doi`:** `None if v is None else str(v) if phan(v) == "GIET" else lop(str(v))` xử lý đúng toàn bộ 4 hạng (`SONG`, `GIET`, `TIN_DUNG_GIA`, `BO_QUA`) ở cả hai chiều (`_gd_ban_test` gửi kết quả về lớp `o._TinDungGia` của bên chấm; `chay_suite` đổi kết quả của `o._gd_kep` về `_TinDungGia` của bên nhận). `BoQua` ở lượt G/M2 được hạ về `_TinDungGia`, nên không bao giờ cho phép cấp `GIET` mà `BoQua(OSError)` ở lượt M1 vẫn giữ nguyên `BO_QUA`.
   - **Bộ test gốc `_gd_nap_goc`:** nạp tươi `HERE / "packet_loop_test.py"`, dùng `o._gd_kep` của mã gốc chấm, nên đột biến ở `_gd_kep` (như `gd2065_t_bo_goc`) không tự chấm chính nó. Thư mục tạm `TemporaryDirectory(prefix="k-", ignore_cleanup_errors=True)` tự dọn và không làm mất điểm thật vì lỗi khoá tệp `.git` khi dọn trên Windows.
   - **Tìm đường được điểm giả / mất điểm thật:**
     - Không tìm thấy đường cho đột biến `gd2065_` hay `sr1985_` được điểm giả vì sự cố giàn đơn lẻ (ngoài giới hạn L1/L2 đã khai): `B1a`–`B1f` đều đã bị chặn thành `TIN_DUNG_GIA`.
     - Về chiều mất điểm thật: sự cố rơi vào lượt G đổi giết thật thành `TIN_DUNG_GIA` (đã tự đo ở M4 `REAL_KILL_FAULT_G` và đã khai đúng là chiều an toàn); sự cố một lần ở M1 trên `gd2065_t_bo_goc` vẫn giữ `GIET` (M4 `REAL_KILL_FAULT_M1`). Lưu ý nhỏ về bất đối xứng độ dài đường dẫn: M1 của `gd2065_kep_mgm` trong `_legacy_main` chạy ở `mut_XXXXXXXXXXXXXXXX` (`213` sau `%TEMP%`) trong khi G và M2 chạy ở `TEMP\k-XXXXXXXX` (`177` sau `%TEMP%`), còn ở `sr1985_` M1 chạy ở `tmp` (`165`) còn G và M2 chạy ở `tmp\k-XXXXXXXX` (`176`). Không mở đường tín dụng giả (vì G và M2 cùng độ dài ở cả hai nhánh), nhưng khi `len(TEMP) >= 46` thì M1 của `gd2065_t_kep_hong_van_giet` chạm MAX_PATH (`F07`).
     - Ngoài ra, `MUTANTS` không có đột biến nào nhắm nhánh `else:` của `chay_suite` (`_gd_nap_goc`/`_gd_doi`/`_gd_ban_test`), nên **A4a (`r3/nghiem_thu.py gian`)** là cửa nghiệm thu duy nhất khoá nhánh này — làm lỗ hổng false-`ok`/`rc=0` ở `NT gian` (`F02`) trở nên trực tiếp ảnh hưởng.
2. **A1–A8, số đếm, `hinh_dang_ke_thua`, `thay_doi_so_voi_r2`, `pham_vi_e`, trần, *Việc của Executor* và diff r2→r3:**
   - **A1–A8 & số đếm:** A1 (`cc4c7909...7cb6`, `167`/`4`), A2 (`11` cặp, `44/44`, `11/11` trên B gồm 10 `GIET` + 1 `BO_QUA`), A3 (`25` dòng), A4a (`14` hàng), A4b (`10` đột biến), A5 (`32` khoá), A6 (Ruff `F`), A7 (sau approve theo `ADR-0072` Q1), A8 (trước merge theo `ADR-0060` M3, M9) — số đếm và thứ tự đều khớp.
   - **Trần & `pham_vi_e`:** Ba dòng khai đầu tệp (`ADR-0055`, `ADR-0053`, `ADR-0069`) qua đủ 3 phép kiểm OID (M2); kích thước `1` tệp `+167/−4` trong trần `ADR-0053`; `pham_vi_e` không thêm điểm hỏi ngoài E1–E5, đúng hiện trạng cổng `ADR-0067`; *Việc của Executor* giữ đủ P0 và bước 3 ngoài hộp cát `agy`.
   - **`hinh_dang_ke_thua` & diff r2→r3:** Mọi thay đổi kiến trúc từ r2 sang r3 đều đã khai (kẹp `gd2065_kep_mgm`, tách A4a/A4b, đối số sai `rc=2`, `dot_bien` đòi `BỎ QUA: 0`, sửa `hinh_dang_ke_thua`, đo lại `boqua_os`, ghi rõ `#2176`, thêm chú thích bỏ số dòng trong thông điệp `F811` ở A6, và đoạn Windows `do3` vs `do3b`). Điểm lệch duy nhất trong diff là con số đường dẫn *"bản này còn 201"* (bỏ sót nhánh `mut_M1 = 213`, ghi thành `F07` P3) và câu `do_nen` 1 giữ *"Mười lượt ra `GIET`"* cùng câu *"giữ nguyên, và A2 đo lại nó"* là nhất quán với 11 dòng nền B (`10 GIET + 1 BO_QUA`).

---

## Finding

### F02 · `acceptance-observation` · **P2** *(mang sang từ lượt 1 & lượt 2 — `VÁ SINH LỖI MỚI`; lớp kế thừa từ `-7`: lần tính 4 → **5**, **CHẠM DỪNG CỨNG `ADR-0069` Q4.3**)*

- **Vị trí:** `ops/specs/wp2065/r3/nghiem_thu.py` (dòng 6, 31, 158–168: `cham()` và `gian()`); `ops/specs/wp2065-r3.md` (mục `thay_doi_so_voi_r2` dòng 45, mục `nghiem_thu` dòng 170–172 và hàng A4a dòng 180).
- **Nguyên nhân lớp & quét cả lớp:** Cùng lớp nguyên nhân `acceptance-observation`: phép nghiệm thu A4a (`r3/nghiem_thu.py gian`) chấp nhận `ok` và thoát `rc=0` mà không phân biệt kết quả bác thật của chốt kẹp M–G–M với sập giàn (`CliSapDo`) hay nhánh kẹp bị phá ruột, vì ba nguyên nhân cùng lớp ở `gian()` (dòng 167–168) và `cham()` (dòng 31):
  1. **Tẩy chuỗi `"CliSapDo"` thành `"Cli-SapDo"` trước khi giao cho `cham()` (dòng 168):** `str(v).replace("CliSapDo", "Cli-SapDo") if dung else str(v)` vô hiệu hoá hoàn toàn chốt `HONG` của `cham()` cho cả 11/14 hàng sự cố (`GIAN[0..10]`, đều có `doi == "KHONG"`), trái thẳng với hợp đồng của đặc tả (*"Dòng mang `CliSapDo` là `HONG`: giàn hỏng, chưa đo được, không phải đạt"*) và docstring dòng 6 của chính `r3/nghiem_thu.py`. Khi sự cố ngoài ý muốn (như `git push` rc 128 trong hộp cát, hay bất kỳ lỗi fixture nào ở hàng 7–9/13–14) làm sập lượt G trên 5 hàng `*_mot_lan` (nơi lượt G phải xanh để đo phục hồi ở M2!), `v` mang `"bản gốc cũng đỏ: ... CliSapDo: ..."`, nhưng `gian()` vẫn cho `dung = True`, tẩy `"CliSapDo"`, và `cham()` in **`ok`**.
  2. **Không kiểm lý do bác đúng vế và không kiểm đủ tập lượt trúng `trung == list(luot)` (dòng 167):** Khác với `duong()` (vốn kiểm `dem["trung"] == list(luot)` và chuỗi lý do `"đỏ không lặp lại"` vs `"bản gốc cũng đỏ"`), `gian()` chỉ kiểm `hang in ("TIN_DUNG_GIA", "BO_QUA")` và `trung[:1] == [1]`. Do đó:
     - Mọi hàng `keo_dai` (`GIAN[0..4]` và `B1f` `GIAN[10]`) đều qua `ok` với chỉ `trung == [1]` ngay cả khi lượt G và lượt M2 **chưa từng chạy**;
     - Mọi hàng `mot_lan` (`GIAN[5..9]`) đều qua `ok` ngay cả khi bị bác bởi `"bản gốc cũng đỏ"` (G sập) hay `"kẹp giàn hỏng"` / `"kẹp M–G–M hỏng"` thay vì `"đỏ không lặp lại: None"` (G xanh và M2 phục hồi xanh).
  3. **Biểu hiện phụ còn lại:** `cham()` dòng 31 vẫn chỉ phân biệt `HONG` với `LECH` bằng chuỗi `"CliSapDo" in v` (tuy vẫn trả `rc=1`, không in `ok`).
- **Hậu quả cụ thể:** A4a (`NT gian`) là cửa nghiệm thu **duy nhất** kiểm nhánh kẹp ca canh `gd2065_` (`_gd_nap_goc`, `o._gd_kep`, `_gd_ban_test`, `_gd_doi`), vì `MUTANTS` không có đột biến nào nhắm nhánh `else:` của `chay_suite`. Do lỗ hổng này: (a) chạy đúng lệnh `NT gian 2 4` (hoặc `0 4`) trên môi trường bị sập `git push` (`CliSapDo`) vẫn trả **`TONG: 3/3`, `rc=0`** dù lượt G sập `CliSapDo` và chưa đo phục hồi M2; (b) phá hỏng hoàn toàn nhánh kẹp `gd2065_` trong `chay_suite` vẫn cho **11/14 hàng `NT gian` in `ok`** và hai mảnh `gian 0 4`, `gian 2 4` thoát **`rc=0` (`TONG: 3/3`)**, độc lập với hộp cát (tái hiện y hệt trên Linux và Windows ngoài hộp cát).
- **Cách tái hiện chạy được (đã chạy tại M5 trong `rv3`, cả hai trả `TONG: 3/3`, `rc=0`):**
  1. *Trên `cay-H3b` nguyên vẹn trong hộp cát Windows (sập `git push` rc 128):*
     `PYTHONPATH=cay-H3b\.claude\dev PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 python -W ignore kho\ops\specs\wp2065\r3\nghiem_thu.py gian 2 4`
     ⇒ thoát **`rc=0`**, in `ok git_unicode keo_dai TIN_DUNG_GIA [1, 2, 3]`, **`ok mkdtemp_enospc mot_lan TIN_DUNG_GIA [1]`**, `ok sao_enospc keo_dai, bo_goc, xoá canh TIN_DUNG_GIA [1, 2, 3]`, **`TONG: 3/3`** — trong khi `v` thô của `mkdtemp_enospc mot_lan` là **`bản gốc cũng đỏ: ChotB4: ('gd2065_kep_mgm', "git_con_mot_lan: ... CliSapDo: sr N1: dựng kho hỏng: CalledProcessError: Command '['git', 'push', '-q', 'origin', 'master']' returned non-zero exit status 128.")`**.
  2. *Phá ruột nhánh `else:` kẹp `gd2065_` (độc lập hộp cát, chạy y hệt trên Linux và Windows ngoài hộp cát):*
     Trên bản sao `cay-H3b\.claude\dev\packet_loop_test.py`, thay toàn bộ nhánh `else:` trong `chay_suite` (dòng 9390–9396) bằng `else: ket[ten] = _TinDungGia(f"pha ruot gian: {v}")`, rồi chạy `r3/nghiem_thu.py gian 2 4` với `PYTHONPATH` trỏ bản sao ⇒ thoát **`rc=0`** (42,4s), in **`ok` cả 3/3 hàng** (`git_unicode keo_dai [1]`, `mkdtemp_enospc mot_lan [1]`, `sao_enospc keo_dai, bo_goc, xoá canh [1]`), **`TONG: 3/3`**, dù `_gd_nap_goc` và `o._gd_kep` chưa từng được gọi.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7 — áp cho packet kế nhiệm sau khi tách theo `ADR-0069` Q4.3):**
  - *Vá ở đâu:* `gian()` trong `nghiem_thu.py` (tương ứng A4a) và mục `nghiem_thu` A4a của đặc tả kế nhiệm; cân nhắc thêm 1 đột biến giàn nhắm nhánh `else:` của `chay_suite` hoặc khoá bằng phản chứng ở A4a.
  - *Vá thế nào:*
    1) **Xoá hẳn `.replace("CliSapDo", "Cli-SapDo")` ở dòng 168.** Muốn không bị `cham()` gắn nhầm `HONG` cho chính sự cố chủ ý ở lượt đã tiêm (`mkdtemp_enospc`/`git_unicode` tạo `CliSapDo` trong chuỗi lỗi của lượt bị tiêm), gắn dấu phân biệt vào thông điệp tiêm của `su_co` (ví dụ `OSError(28, "gd_tiem")` / `UnicodeDecodeError(..., "gd_tiem")`) hoặc kiểm trực tiếp cấu trúc lý do bác của `_gd_kep` thay vì tẩy sạch mọi `"CliSapDo"`.
    2) Với `doi == "KHONG"` trong `gian()`:
       - Hàng `mot_lan` (`luot == (1,)`): đòi `hang == "TIN_DUNG_GIA"`, `trung == [1]`, và `str(v).startswith("đỏ không lặp lại: None; ")` (chứng minh dương rằng lượt G xanh trọn không `CliSapDo`, và lượt M2 phục hồi xanh trọn không `CliSapDo`!).
       - Hàng `keo_dai` (`luot == (1, 2, 3)`): đòi `hang == "TIN_DUNG_GIA"`, `trung == [1, 2, 3]`, và `str(v).startswith("bản gốc cũng đỏ: ChotB4: ('gd2065_kep_mgm', ")` kèm tên đúng hàng bị tiêm (`sach:` / `git_keo_dai:` / `that_n2:` / `that_git_mot_lan:`) — không nhận `"kẹp giàn hỏng"`, `"kẹp M–G–M hỏng"`, `"pha ruot gian"`, hay `"git_con_mot_lan: ... git push ... 128"`.
  - *Ca test khoá nó:* Chạy lại đúng hai phản chứng của M5: (1) `NT gian 2 4` trong hộp cát sập `git push` phải báo **`HONG`** (hoặc `LECH`) ở `mkdtemp_enospc mot_lan` và thoát **`rc=1`**; (2) phá nhánh `else:` trong `chay_suite` phải làm cả 11 hàng sự cố của `NT gian` thành **`LECH`** và mọi mảnh thoát **`rc=1`**; trên cây lành ngoài hộp cát tất cả 14/14 hàng đạt `ok` (`rc=0`).
  - *Bản vá này có thể đẻ ra gì:* Siết tên hàng bị lệch trên `keo_dai` sẽ phụ thuộc thứ tự hàng trong `bang` của `_gd_kep_mgm` (nếu sau này đổi thứ tự hàng trong `bang` thì phải cập nhật tên hàng tương ứng trong `NT gian`), nhưng đây là cùng tệp đặc tả và tránh hoàn toàn việc một `CliSapDo` ở hàng khác lén cho `ok`.

---

### F07 · `windows-path-length-margin` · **P3** *(mới)*

- **Vị trí:** `ops/specs/wp2065-r3.md` (mục `nghiem_thu` đoạn đo Windows, dòng 194–196); `ops/specs/wp2065/noi-dung-r3.patch` (`_gd_kep_mgm` tại `.claude/dev/packet_loop_test.py:21832` và `_gd_ban_sp` tại `:9357`).
- **Vấn đề (quét cả lớp độ dài đường dẫn trên Windows `LongPathsEnabled = 0`):**
  1. Đặc tả ghi: *"Ở bản nháp ấy đường dẫn dài nhất đo trên Linux là 228 ký tự tính sau thư mục tạm, cộng tiền tố thư mục tạm của Windows thì quá 260; **bản này còn 201** và đạt 10/10."*
  2. Phép tính từ mã r3 và đo cắt thực tế trên Windows (`LongPathsEnabled = 0`, M5A & M6) xác nhận:
     - Ngưỡng cắt thực đo cho tệp dài nhất `w\ops\land\pr1440-wp1319-provenance\ci-provenance-44669622916\provenance.yaml` (77 ký tự) là **`259` = OK**, **`260` = `FileNotFoundError(errno=2)`**, **`264` = `FileNotFoundError(winerror=206)` (`dir_len=248`)** — khớp hoàn toàn việc `do3` (`mut_GM2 = 228` ⇒ `264` trên `DESKTOP-T9R33P2`) đỏ 6/10.
     - Tuy nhiên ở bản r3 hiện tại (`do3b`), **`201` chỉ là độ dài của lượt `baseline`** (`packet_loop_test_XXXXXXXX\baseline\gd2065_k-...\h-...\k-...\sr1985_n-...\d1106-...\w\...\provenance.yaml` ⇒ `237` trên `DESKTOP-T9R33P2`, `241` trên `windows-latest`). Ở lượt đột biến M1 của `gd2065_t_kep_hong_van_giet` (chạy qua hàng 8–9 `doc_tep_*` trước khi đỏ ở hàng 10 `kep_hong`), `mut_XXXXXXXXXXXXXXXX` dài hơn `baseline` 12 ký tự nên đường dẫn dài nhất thực sự là **`213` ký tự tính sau thư mục tạm** ⇒ **`249`** trên `DESKTOP-T9R33P2` (chỉ còn 10 ký tự dự phòng), **`253`** trên `windows-latest` (`C:\Users\runneradmin\AppData\Local\Temp`, chỉ còn **6 ký tự dự phòng**), và lỗi `FileNotFoundError` hễ `len(TEMP) >= 46` (vd tên người dùng Windows dài ≥18 ký tự hoặc `TMP` đặt trong thư mục phiên làm việc).
- **Gợi ý cách vá (4 phần theo PROTOCOL §7 — áp cho packet kế nhiệm):**
  - *Vá ở đâu:* Đoạn đo đường dẫn trong mục `nghiem_thu` của đặc tả, và (khuyến nghị) `_gd_kep_mgm` / `_gd_ban_sp` trong bản vá mã.
  - *Vá thế nào:* Sửa con số trong đặc tả nêu rõ cả hai mốc (`baseline = 201`, `mut_M1 = 213`, dự phòng còn 10 ký tự trên `DESKTOP-T9R33P2` và 6 ký tự trên `windows-latest`); hoặc gọn hơn là để `_gd_kep_mgm` (hoặc `_gd_ban_sp`) tạo thư mục tạm ở `TemporaryDirectory(prefix="h-", ignore_cleanup_errors=True)` giống `_gd_ban_test`, cắt hẳn 47 ký tự của `packet_loop_test_XXXXXXXX\mut_YYYYYYYYYYYYYYYY\` để cả `baseline` lẫn `mut_M1` đều chỉ còn `166` ký tự sau `%TEMP%`.
  - *Ca test khoá nó:* Đo `max(len(relpath))` trên cả `baseline` và `mut_M1` của `gd2065_t_kep_hong_van_giet` trong phép đo đường dẫn Windows (`<= 259` với `len(TEMP) = 46`).
  - *Bản vá này có thể đẻ ra gì:* Nếu dời thư mục tạm của `_gd_kep_mgm` ra `TemporaryDirectory`, phải giữ `ignore_cleanup_errors=True` để tránh lỗi dọn `.git` trên Windows làm mất điểm giết thật; cập nhật lại `patch-id` và `numstat` ở A1.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

### Các lớp của lượt 3 (khớp `dac_ta-3.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2065`) | Nguồn, cách vá chung & phép kiểm đóng lớp |
|---|---|---|---:|---:|---|
| `acceptance-observation` | `["F02"]` | `mo` | `P2` | **5** (2 kế thừa + `dac_ta` 1 + `dac_ta` 2 + `dac_ta` 3) | **DỪNG CỨNG `ADR-0069` Q4.3 — tách sang packet kế nhiệm (Q3 mục 2).** Ở packet kế nhiệm: bỏ `.replace("CliSapDo", "Cli-SapDo")` trong `gian()`, đòi lý do bác đúng vế (`đỏ không lặp lại: None` ở `mot_lan`, `bản gốc cũng đỏ` + đúng hàng bị tiêm + `trung == [1, 2, 3]` ở `keo_dai`), khoá bằng 2 phản chứng M5 (hộp cát `git push` ⇒ `HONG`/`rc=1`; phá ruột nhánh `else:` ⇒ `LECH`/`rc=1`) |
| `spec-change-tracking-precision` | `[]` | `dong` | `null` | 1 (không tăng) | Đã đóng ở r3: sửa câu rõ bảng ở `hinh_dang_ke_thua`, bổ sung cột `dac_ta 2`, khai đủ hai điểm sót r2 (`boqua_os`, `#2176`) và đo lại `boqua_os` trong A2 (M8: 4/4 `ok`) |
| `windows-path-length-margin` | `["F07"]` | `mo` | `P3` | 1 (mới) | Ghi đúng `mut_M1 = 213` (không phải `201`) trong đặc tả; khuyến nghị chuyển thư mục tạm của `_gd_kep_mgm` sang `TemporaryDirectory(ignore_cleanup_errors=True)` để hạ từ `213` xuống `166` sau `%TEMP%`. Đóng bằng đo lại đường dẫn tối đa trên cả `baseline` và `gd2065_t_kep_hong_van_giet` |

### Trạng thái 6 lớp kế thừa từ `-7` (`hinh_dang_ke_thua`, `ADR-0069` Q3–Q4)

| `class_slug` kế thừa | Vào `wp2065` | `dac_ta` 1 | `dac_ta` 2 | `dac_ta` 3 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---:|---:|---|
| `acceptance-observation` | 2 | +1 (`F02`) | +1 (`F02`) | **+1 (`F02`)** | **5** | **DỪNG CỨNG (`ADR-0069` Q4.3): phải tách sang packet kế nhiệm (Q3 mục 2), không ghi sổ để đi tiếp** |
| `review-scope-invariant` | 2 | 0 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `spec-ref-acceptance-coverage` | 2 | 0 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `baseline-population-evidence` | 2 | 0 | 0 | 0 | 2 | Số đếm nền B/H3b, G2, G3, A1–A5, `do3b` khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 0 | 0 | 2 | Khai `windows: required`, A8 neo M3 (a)–(c) và M9; tách rõ NT Windows không thay A8 |
| `spec-ref-source-semantics` | 2 | 0 | 0 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

*(Bốn lớp mới của lượt 1 `mgm-signature-instability`, `mgm-fault-model-contract`, `windows-executor-portability`, `spec-patch-docstring-drift` đã đóng từ lượt 2 và tiếp tục không tái phát ở lượt 3.)*

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| S1 | Tái kiểm độc lập `B1a`–`B1e` trên `CANONICAL` và bản test trung tính (không gọi `NT gian`) | Tự viết bộ tiêm `rv3/exp_b1_part1.py` giữ nguyên 100% `_gd_nap_goc`/`_gd_ban_test`/`_gd_doi`/`_gd_kep`/`chay_suite` (M3) | **Mã bản vá r3 đạt:** 5/5 `CAN_B1a`–`B1e` ⇒ `TIN_DUNG_GIA` (`turns=1`, `bản nguyên vẹn`); 4/4 `NEU_P_B1a`–`B1d` ⇒ `TIN_DUNG_GIA` (`turns=3`, `bản gốc cũng đỏ`); `NEU_P_B1e` dừng trước hạn 15 phút |
| S2 | Tái kiểm độc lập `B1f` (nền rỗng `--dot-bien` khi xoá `git_keo_dai`) và hai chiều giết thật dưới sự cố M1 / G | Tự chạy `rv3/exp_b1_part2.py` (M4) qua `M.chay(T, [], ...)` không lỗi & có `ENOSPC`, và `gd2065_t_bo_goc` dưới sự cố lượt 1 / lượt 2 | **Mã bản vá r3 đạt:** `B1f` không lỗi ⇒ `VẪN XANH` (`rc=1`), có `ENOSPC` ⇒ `TÍN DỤNG GIẢ` (`rc=1`, `hits=10`, hết `ok` giả); giết thật gặp sự cố M1 giữ `GIET`, gặp sự cố G chuyển an toàn `TIN_DUNG_GIA` |
| S3 | Soi biên module của kẹp ca canh (`_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`, `TemporaryDirectory`, `chay_suite`) | Đọc từng dòng `noi-dung-r3.patch:9338–9400`; phân tích 4 hạng `_phan_loai_giet`, phân nhánh `ban is goc`, độ phủ `MUTANTS` | `_gd_doi` đổi đúng đủ 4 hạng qua biên module; không tìm thấy đường tín dụng giả mới trong mã vá r3; phát hiện `MUTANTS` chưa có đột biến cho nhánh `else:` nên A4a (`NT gian`) là chốt duy nhất |
| S4 | Săn đường in `ok` hoặc trả `rc=0` mà không đo gì trong `r3/nghiem_thu.py` và `noi-dung-r3.patch` | Đọc trọn 220 dòng `r3/nghiem_thu.py` & `r3/tiem_nen.py`; kiểm 12 đối số sai (M2); chạy `NT gian 2 4` trên `cay-H3b` trong hộp cát, đọc `v` thô, và chạy `NT gian 2 4` khi phá sạch nhánh `else:` kẹp `gd2065_` (M5) | **Bắt được `F02` (`VÁ SINH LỖI MỚI`, P2):** `NT gian 2 4` trả `TONG: 3/3`, `rc=0` cả khi `CliSapDo` (`git push` rc 128) làm sập lượt G lẫn khi phá sạch toàn bộ nhánh `else:` kẹp `gd2065_` (42,4s, độc lập hộp cát); 12/12 đối số sai đều trả `rc=2` |
| S5 | Kiểm lời khai đường dẫn Windows 260 ký tự (`LongPathsEnabled = 0`) | Đo `LongPathsEnabled` (M1), thăm dò trực tiếp ngưỡng `mkdir`/`write_bytes` ở 249..264 ký tự (M5A), và tính từng tầng `do3` vs `do3b` trên tệp thật `pr1440-wp1319-provenance` (M6) | Xác nhận ngưỡng cắt thật `259` OK / `260` `FileNotFoundError` / `264` `WinError 206` khớp `do3` (228+36=264); **bắt được `F07` (P3):** `do3b` có `mut_M1 = 213` (không phải `201`), chỉ còn 10 ký tự dự phòng trên `DESKTOP-T9R33P2` và 6 ký tự trên `windows-latest` |
| S6 | Chạy trực tiếp trên Windows (`bien 0 4`, `duong` trọn 44 dòng) và đối chiếu `GOC\do3b`, `GOC\do3` | Chạy M7 (`bien 0 4`, 2m21s) và M8 (`duong`, 4m45s) tuần tự trên `cay-H3b`; đọc đối chiếu `do3b\*.log`, `do3b\chay.ps1`, `do3b\kq.txt`, `do3\dotbien.log`, `do3\cd1.py`, `do3\cd1.err`, `do3\nen.log` | Phần đo được trong hộp cát (`bien 0 4`: 5/7 `ok`; `duong`: 24/44 `ok`, gồm 4/4 `boqua_os`) khớp 100% với `do3b`; phần `git push` ra `HONG` (`KHÔNG ĐO ĐƯỢC` hành vi thật); `do3\cd1.err` xác nhận vì sao chưa thu được lỗi gốc lần đỏ 6/10 |
| S7 | Tái kiểm `F01`, `F03`, `F04`, `F05`, `F06` và so `diff -u` toàn văn r2 vs r3 | Chạy `difflib.unified_diff` trên `wp2065-r2.md` vs `wp2065-r3.md`; kiểm M1, M2, M7, M8 | **Đạt (`F01`, `F03`, `F04`, `F05`, `F06` đều `ĐÃ VÁ THẬT`):** Mọi thay đổi kiến trúc r2→r3 đều được khai; số đếm, A1–A8, OID `ADR-0055`/`0053`, classifier `sensitive`, `pham_vi_e`, *Việc của Executor* đều khớp |
| S8 | Xác minh thứ tự `ADR-0060` M3 và điều kiện dừng `ADR-0069` Q2/Q4.3 | Đối chiếu diff r3 với từng bước M3 (1→4) và M9; đếm tích luỹ 6 lớp kế thừa từ `-7` qua `dac_ta-1`, `dac_ta-2`, `dac_ta-3` | Chốt Windows `required` tại bước 2 M3 + bắt buộc `full_mutant_audit` (M9); xác nhận `acceptance-observation` chạm lần tính **5** ⇒ dừng cứng Q4.3 |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của packet sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib`;
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.**

Hệ quả cho PR mã tương lai: bắt buộc chạy trên máy Windows của chủ kho qua Desktop Commander theo `ADR-0057`/`0058`/`0059` (đưa ứng viên bằng git bundle theo **M4**, cộng thêm vào Windows CI, không thay), đạt đủ **M3 (a)–(c)** (cặp nền B và ứng viên H cùng máy trong cùng một lệnh, trọn tập test bắt buộc không `skipped`/`not_run`, tập đỏ H ⊆ tập đỏ B, ca đỏ trong write set do chủ kho quyết). Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` là bắt buộc** (K7). Phép đo `nghiem_thu.py` ngoài hộp cát của người soạn (`GOC\do3b`) và các phép đo trong hộp cát ở lượt review này đều **không** thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` trong hộp cát AppContainer Windows:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, 2/7 hàng `bien 0 4` (`D07`, `D13`), 20/44 hàng `duong`, và 5/14 hàng của `gd2065_kep_mgm` (`git_con_mot_lan`, `doc_tep_mot_lan`, `doc_tep_keo_dai`, `that_g`, `that_n1`) — tất cả bị chặn ở `git push` cục bộ (`rc=128`) trong hộp cát này và đã ghi `KHÔNG ĐO ĐƯỢC` cho hành vi thật.
- **Bare Ruff lint (A6):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python cục bộ chưa cài `ruff` (`No module named ruff`, `shutil.which('ruff')=None`).
- **`NEU_P_B1e` và `NEU_1_B1a` trong M3:** dừng lệnh `exp_b1_part1.py` tại mốc 14m30s để tuân thủ trần 15 phút mỗi lệnh (đã đo xong `CAN_B1a`–`CAN_B1e` 5/5 và `NEU_P_B1a`–`NEU_P_B1d` 4/4 đều trả `TIN_DUNG_GIA`).
- **`duong --nen`, 3 mảnh `bien` còn lại (`1 4`, `2 4`, `3 4`), 3 mảnh `gian` còn lại (`0 4`, `1 4`, `3 4`), trọn 10 đột biến `dot_bien` trên `cay-H3b`, và trọn 32 khoá A5:** `not_run` trong lượt review này để giữ tổng thời lượng lượt dưới 60 phút.
- **A7, A8 và P0 thực thi trên máy Executor:** 16 mảnh `packet_loop_test_manh.py --manh`/`--gom`, `tl.py --selftest`, lượt Windows M3 (a)–(c) ngoài hộp cát, `full_mutant_audit` (M9), và gọi thật `launcher.py run ... agy_route.py exec` — chưa chạy (thuộc giai đoạn thi công/sau approve).
- **Trạng thái trực tuyến trên GitHub (không gọi mạng):** chưa kiểm trực tuyến nội dung và hiệu lực Q6 của hai mục sổ `issuecomment-8218310543`, `issuecomment-8220713670`, Issue #2176 và CI master `c2bd2a89`.

KET_LUAN: changes_requested

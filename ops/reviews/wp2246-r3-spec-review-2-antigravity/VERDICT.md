# Verdict đặc tả wp2246 r3 (lượt 2) — `approve`

**0 finding mở (0 P0, 0 P1, 0 P2, 0 P3).** Cả 11/11 finding lượt 1 của Codex (`M01`, `M02`, `F01`–`F09`) thuộc 6/6 lớp đều **`ĐÃ VÁ THẬT`**; 3/3 nhận xét kế thừa từ lượt r2 bị dừng đã được vá đúng và đủ; biến thể "mã -1" được chứng minh tương đương sau `_git_do`; không tìm thấy đường hở mới nào cấp `GIET` giả hay khiến `nghiem_thu.py` in `ok` / trả `rc=0` mù. Đủ điều kiện **`approve`** theo `ADR-0060`, `ADR-0068`, `ADR-0069`.

Đã ghi `dac_ta-2.json` (`verdict_lop.v1`, 12 khoá) và xác minh bằng `packet_loop.py kiem-verdict --truoc ... dac_ta-1.json rv3\dac_ta-2.json` (`rc=0`, **HỢP LỆ**).

---

## 1. Đối tượng review và danh tính reviewer

| Thuộc tính | Giá trị xác minh |
|---|---|
| Repository đặc tả (`GOC\ws`) | HEAD `46c3cc84047ecffa046f1e9eeb650c1925e8c8df` |
| Tree `GOC\ws` | `6f37cb95c88c449129c38aeded4df750c3073c06` (worktree sạch đầu và cuối lượt) |
| Đặc tả đối tượng | `ops/specs/wp2246-r3.md` — SHA-256 `9339abe6f70bfb2ece7032d9a1739aefe4e29bdde662d3598e527f5dafc1bb90` (khớp tuyệt đối) |
| Cây chạy kiểm (`GOC\cay`) | Base `b890a24b26be7a3602904ea2f1eb4107c1aed50e`, `M .claude/dev/packet_loop_test.py`, blob `676cdb35600ed695f1f33631b2d4ea94f4d77df8` (`+379/−12`) |
| Patch-id bản vá r3 | `cd6f96d1610682556ec366c0d75d459aeb972bb2` (`git patch-id --stable < noi-dung-r3.patch`) |
| Hiện vật đi kèm | Khớp 14/14 SHA-256 trong bảng tệp của `wp2246-r3.md` |
| Trục / Lượt | `dac_ta` / lượt `2` (kế thừa `dac_ta-1.json` của Codex trên r1; r2 bị bộ lọc `cyber_policy` của nhà cung cấp dừng, không có verdict) |
| Review Class / Risk | `sensitive` (`lease_publish._tinh_lop_tu_write_set([".claude/dev/packet_loop_test.py"]) == "sensitive"`) |
| Model & Reviewer | Google Antigravity (model họ Gemini) — `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local` |
| Môi trường đo cục bộ | Windows 11, `C:\Python313\python.exe` (Python 3.13.1), `-W ignore`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `TEMP/TMP` trỏ `GOC\rv3` |

---

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC

Nguồn đối chiếu: `ops/reviews/wp2246-r1-spec-review-1-codex/VERDICT.md` và `ops/specs/wp2246/review/verdict_lop/dac_ta-1.json` (11 finding, 6 lớp).

| ID cũ | Mức cũ | `class_slug` | Nhãn | Bằng chứng tự đo trên r3 (`GOC\cay`, `GOC\ws`) |
|---|---|---|---|---|
| **M01** | P2 | `clamp-companion-copy-integrity` | **ĐÃ VÁ THẬT** | `_gd_ban_sp` chụp `(tên, bytes)` tệp kèm một lần bằng `os.listdir` + `read_bytes` rồi kiểm đủ tên và byte của thư mục mới tạo trước khi chạy từng lượt. Tái hiện phản chứng Codex (`shutil.copyfile` trả bình thường nhưng tạo `launcher.py` rỗng) cùng 3 biến thể mở rộng (`reversed` sai byte cùng cỡ, `missing` không tạo, `extra_file` thừa tệp `la.py`) ở cả lượt G (lần gọi 1) và lượt M₂ (lần gọi 3): **8/8 ra `TIN_DUNG_GIA`** (`kẹp M–G–M hỏng: OSError: bản chép khác nguồn: ...`), B02 sạch giữ **`GIET`**. Đột biến mới `gd2065_t_canh_khong_soat_byte` đạt `ok` trong `NT dot_bien 9 30` (giết 1 ca đích, 3 đối chứng sống). |
| **M02** | P2 | `guard-clamp-test-coverage` | **ĐÃ VÁ THẬT** | `_gd_tiem` lưu kết quả từng lượt trong `dem["kq"]`; `gd2065_kep_mgm` đòi hậu quả đặc thù của sự cố xuất hiện trong thông điệp ở **đúng tập lượt đã định** và vắng ở lượt khác (không chỉ đếm tệp dấu). Tái hiện trực tiếp phản chứng Codex (`return b"{}"` cho `doc_tep` và `CompletedProcess([], 1, b"", b"")` cho `git_con`) qua `packet_loop.py kiem-dong-wp` + `sitecustomize.py`: bản gốc `git_con` ra `rc=12`, có dấu và có chuỗi hậu quả `KHÔNG ĐO ĐƯỢC: git check-ref-format trả mã -1` (`has_hq=True`), bản thay thế Codex ra `rc=12`, `spec_ref_sai` (`has_hq=False`, bị bắt vì `thay != trung`); bản gốc `doc_tep` ra `rc=12`, `KHÔNG ĐO ĐƯỢC: ...cmt.json: OSError: [Errno 5] gd` (`has_hq=True`), bản thay thế Codex ra `rc=12`, `has_hq=False` (bị bắt). Ba đột biến `giu_dau_bo_loi_git`, `giu_dau_bo_loi_tep`, `m2_giu_dau_bo_loi` đã có trong `MUTANTS` và ghim đích `gd2065_kep_mgm` trong `r3/nghiem_thu.py`. |
| **F01** | P3 | `guard-clamp-test-coverage` | **ĐÃ VÁ THẬT** | `_gd_kep_mgm` kiểm `list(kq) != [ca]` trước khi đọc `kq[ca]`. Tái hiện phản chứng Codex trên hàng `sach` (chạy xong rồi bỏ khoá `sr1985_tiem_loi_git` khỏi từ điển trả về của `chay_suite`): bị bắt ngay bằng `ChotB4: ('gd2065_kep_mgm', 'sach: kết quả phải có đúng ca sr1985_tiem_loi_git, được []')`. Hàng `sach` hợp lệ trả `{ca: None}` xanh bình thường. |
| **F02** | P2 | `acceptance-observation` | **ĐÃ VÁ THẬT** | A1 (`NT blob`) tự dựng cây độc lập từ B + `noi-dung-r3.patch` và đối chiếu cả blob tệp lẫn tree OID với H, đồng thời kiểm đúng 1 tệp đổi và mode `100644`; `git patch-id` chỉ là bằng chứng phụ. Tự chạy trong kho bare ở `rv3` nối `alternates` tới `ws\.git\objects`: `NT blob` trả `rc=0` (khớp blob `676cdb35600ed695f1f33631b2d4ea94f4d77df8` và tree `ba0686e936c21cc675a7d15dffe5d9241873d636`); `pha_nghiem_thu.py blob_cach` (`"gd"` → `"g d"`, giữ nguyên patch-id) trả `rc=0` (`bị bắt blob_cach: rc nghiệm thu '1'`, blob H lệch `1e8e0392...` vs `676cdb35...`). |
| **F03** | P2 | `acceptance-observation` | **ĐÃ VÁ THẬT** | A2 (`r3/nghiem_thu.py` hàm `duong`) khai rõ số lượt chạy mong đợi (`luot_ran`: 1 hoặc 3) và đối chiếu đồng thời `trung`, `luot_ran` và danh sách lượt mang hậu quả `thay` cho từng hàng. Tái hiện trực tiếp phản chứng Codex `thieu_m2` trên hàng `git / sr1985_tiem_loi_git / (1, 2)`: bản gốc cho `luot_ran=3, thay=[1, 2]`; biến thể dừng sớm sau G cho `luot_ran=2 != 3` (bị bắt đỏ ngay). |
| **F04** | P3 | `acceptance-observation` | **ĐÃ VÁ THẬT** | `r3/nghiem_thu.py` dùng `SRC.count(a) != 1` (khớp đúng một chỗ trên toàn tệp sản phẩm, không dùng `assert a in SRC[i:]`). Tự đo trên `cay\.claude\dev\packet_loop_test.py` (hay `packet_loop.py` mục tiêu của `BIEN`): **25/25** mỏ neo của `BIEN` có `SRC.count(a) == 1`. Chạy `pha_nghiem_thu.py neo_trung`: `rc=0` (`bị bắt neo_trung: rc nghiệm thu '1'`). |
| **F05** | P2 | `acceptance-observation` | **ĐÃ VÁ THẬT** | `r3/nghiem_thu.py` ghim độc lập `DICH` (30 đột biến `gd2065_*` kèm đúng tập ca đích, khớp 100% `T.MUTANTS`) và `CA` (40 tên ca duy nhất của 5 nhóm, khớp 100% `T.CASES`), từ chối tập đích rỗng/sai tên/thiếu/thừa và không chỉ dựa vào tiền tố `ok`. Tự chạy 5 phép phá của `r3/pha_nghiem_thu.py` (`dich_rong`, `dich_sai`, `thieu_dot_bien`, `thua_dot_bien`, `ca_trao`): **5/5 `bị bắt`** (`rc=0`, NT trả lỗi). |
| **F06** | P2 | `acceptance-observation` | **ĐÃ VÁ THẬT** | A7 đòi đủ 5 check Ubuntu bắt buộc của `packet_loop.py` (`CHECK_BAT_BUOC` dòng 2643: `gate`, `gate-cong-cu-gop`, `gate-ops`, `gate-packet-loop`, `gate-registry`) đều `success` trên đúng H qua `kiem-merge` K2 (`ĐẠT`, không phải `MIỄN`). A8 tách rạch ròi 3 nghĩa vụ: A8a (CI Windows / M3, K6 `mien_cong` neo H), A8b (`full_mutant_audit` / M9, K7 `mien_cong` neo H), A8c (CI hậu merge, D2 `mien_cong` neo `merge_commit`). Tự gọi `packet_loop._doc_mien_cong` xác nhận K6/K7 neo H khớp, sai SHA bị bỏ qua; D2 neo `merge_commit` khớp, neo H bị bỏ qua. |
| **F07** | P2 | `review-history-evidence` | **ĐÃ VÁ THẬT** | Đủ 7 tệp `verdict_lop.v1` nguồn (`wp2065-dac_ta-1..3.json`, `wp2195-dac_ta-1..3.json`, `wp2195-ma-1.json`) cùng `r3/ke_thua/dem_lop.py` đã nằm trong `ops/specs/wp2246/r3/ke_thua/` và khớp băm. Chạy `packet_loop.py kiem-verdict` trên cả 8 tệp JSON (7 tệp kế thừa + `dac_ta-1.json` của `wp2246`): **8/8 `rc=0` (`HỢP LỆ`)**. Chạy `r3/ke_thua/dem_lop.py`: `rc=0`, dựng lại đúng 7 lớp kế thừa (mỗi lớp vào `wp2246` bằng 2), tính `M02, M03` trong `wp2195-ma-1` là 1 lần theo cặp `(loai, luot)`. |
| **F08** | P3 | `spec-evidence-accuracy` | **ĐÃ VÁ THẬT** | Đặc tả r3 ghi chuẩn: `.glob(` xuất hiện ở 5 dòng (tự đo: L3067, L3787, L8103, L14284, L22057), AST nhận 3 lời gọi thật (L3067, L8103, L14280/14284), 0 trên đường chấm `sr1985_`/`gd2065_`; A6 ghi rõ lệnh ruff trả `rc=1` ở cả B và H (13 lỗi nền) còn phép so đa tập trả `rc=0` (tự đo cục bộ với `ruff 0.15.15 --output-format concise --select F`: B `rc=1` 13 lỗi, H `rc=1` 13 lỗi, đa tập chuẩn hoá trùng khớp tuyệt đối); `r3/ket-qua-linux.txt` giữ lệnh, `rc` và đầu ra cho từng phép A1–A6. |
| **F09** | P3 | `patch-context-whitespace` | **ĐÃ VÁ THẬT** | Tự quét `ops/specs/wp2246/noi-dung-r3.patch`: **0 dòng** lỗi khoảng trắng cuối dòng (`tw = []`); `git diff --check 0c1fc4c..HEAD` và `git diff --check 091c695..HEAD` đều `rc=0` (11 dòng khoảng trắng r1 chỉ còn trong `noi-dung-r1.patch` lịch sử đóng băng trước đó). A1 chứng minh áp bản vá sạch ra đúng blob `676cdb35600ed695f1f33631b2d4ea94f4d77df8`. |

**Tỷ lệ hội tụ:** đóng **11/11** finding lượt trước (`100%`), đóng **6/6** lớp lượt trước (`100%`).

---

## 3. Ba nhận xét kế thừa từ lượt r2 bị dừng và biến thể "mã -1"

1. **Hậu quả từng lượt khi sự cố kéo dài (`m2_khong_hong` / `guard-clamp-test-coverage` & `acceptance-observation`)**: **Đã sửa đủ.** `_gd_tiem` lưu riêng thông điệp từng lượt vào `dem["kq"]`; `gd2065_kep_mgm` và A2 kiểm `thay == list(trung)` (lượt có tiêm phải thấy hậu quả, lượt không tiêm không được thấy). Tự tái hiện `m2_khong_hong` trên hàng `git / sr1985_tiem_loi_git / (1, 2, 3)`: bản gốc `luot_ran=3, thay=[1, 2, 3]`; bản bỏ lỗi ở M₂ cho `trung=[1, 2, 3]` nhưng `thay=[1, 2]` (bị bắt ngay). Đột biến `gd2065_t_m2_giu_dau_bo_loi`, `pha_thu.py` E4/E5 và `pha_nghiem_thu.py m2_khong_hong` đều khớp.
2. **`dem_lop.py` bỏ lượt `approve` (`ADR-0069` Q4 mục 1)**: **Đã sửa đủ.** Diff `r2/ke_thua/dem_lop.py` → `r3/ke_thua/dem_lop.py` thêm điều kiện bỏ qua bản ghi có `ket_luan == "approve"`. Tự chạy `r3/ke_thua/dem_lop.py` (`rc=0`): bỏ qua `wp2195-dac_ta-3.json`, `spec-waiver-gate-mechanism` còn 1 lần (không kế thừa), 7 lớp kế thừa khớp 100% bảng `hinh_dang_ke_thua`.
3. **A8c neo `mien_cong` theo `merge_commit`, mã `D2`**: **Đã sửa đủ.** Đọc trực tiếp `packet_loop.py` (`_doc_mien_cong` và `cmd_kiem_dong_wp`) và gọi thử `_doc_mien_cong`: dòng `mien_cong` có `D2` neo `merge_commit` được nhận (`({'D2': ...}, False)`), còn neo H bị bỏ qua (`({}, False)`). *(Ghi chú vận hành không chặn ở mục 7.)*
4. **Biến thể "mã -1" (`CompletedProcess([], -1, b"", b"")` thay vì `OSError` trong CLI con)**: **Đúng là tương đương.** Trong `packet_loop.py`, `_git_do` bắt `OSError` rồi trả đúng `(-1, b"")`. Tự chạy trực tiếp CLI `packet_loop.py kiem-dong-wp` với `sitecustomize.py` trên kho cục bộ không cần `git push`: `OSError(24, "gd")` và `CompletedProcess([], -1, b"", b"")` cho **`rc=12` và `stderr` giống hệt từng byte** (`THIẾU D4 spec_ref: KHÔNG ĐO ĐƯỢC: git check-ref-format trả mã -1`). Từ sau `_git_do`, sản phẩm không có đường nào phân biệt hai trạng thái này, nên việc không canh riêng kiểu ngoại lệ là hợp lý.

---

## 4. Soi phần bản vá khác r1 và `r3/nghiem_thu.py` / `r3/pha_nghiem_thu.py`

### 4.1. Săn đường cấp `GIET` giả trong bản vá (`_gd_ban_sp`, `_gd_tiem`, `_gd_kep_mgm`, `_gd_kep_canh`, `MUTANTS`, `cham2181_khoa`)

- Đã đọc trọn diff `r1 → r3` và kiểm thử đối kháng trực tiếp trên bản sao trong `rv3`:
  - **Đường `H1` (`_gd_ban_sp` bỏ sót kiểm tra `Path(script).name` trong vòng `co != doi`)**: `gd2065_kep_canh` xanh nhưng **`cham2181_khoa` đỏ ngay**. Về bản chất, ngay cả khi `write_bytes` tệp script bị làm rỗng hoặc không ghi (không ném lỗi), nếu xảy ra ở lượt G thì G bị lỗi/không xanh → `TIN_DUNG_GIA`; nếu xảy ra ở lượt M₂ thì bản đột biến trung tính không tạo ra chốt của chính ca (hoặc CLI sập) → `TIN_DUNG_GIA`. Do đó không tạo được `GIET` giả.
  - **Đường `H3` (`_TinDungGia` nằm ngoài 15 định nghĩa trong `BAM` của `cham2181_khoa`, chèn cửa hậu đổi kết quả `sr1985_n1_d2_sai` ngoài `gd2065_kep_mgm`)**: `cham2181_khoa` xanh nhưng **`gd2065_kep_canh` đỏ ngay** nhờ vòng cuối chạy chung mọi tên ca đã đăng ký của nhóm `sr1985_` và `gd2065_`.
  - **Đường `phan tu bo minh` (1/80 mục `..x` trong `r3/pha_thu.py`)**: bị **`cham2181_khoa` bắt đỏ**; về ngữ nghĩa, `if g is not None:` bác mọi lượt G không xanh bất kể phân loại bằng bộ nào, nên không cấp `GIET` giả.
  - **15 định nghĩa khoá băm của `cham2181_khoa`**: đã bao phủ toàn bộ đường chấm kẹp (`chay_suite`, `_chay_mot_luot`, `_gd_kep`, `_gd_ban_sp`, `_gd_ban_test`, `_gd_nap_goc`, `_gd_doi`, `_GdGiu`, v.v.). Không tìm thấy cách sửa nào cấp `GIET` giả mà lọt qua đồng thời cả hai ca canh, `cham2181_khoa`, 30 đột biến `MUTANTS` và NT (ngoại trừ sửa cùng lúc cả hàm lẫn băm, thuộc phạm vi review mã như yêu cầu nêu rõ).

### 4.2. Đọc trọn `r3/nghiem_thu.py` (208 dòng) và `r3/pha_nghiem_thu.py` (89 dòng)

- **Chỗ in `ok` hoặc trả `rc=0` mù**: **Không phát hiện.**
  - `blob`: dựng cây từ B + patch, so cả blob tệp ứng viên, tree OID, số tệp đổi (`1`) và mode (`100644`); sai bất kỳ điều kiện nào trả `rc=1`.
  - `duong`: so trọn bộ 44 hàng gồm `(hang, trung, luot_ran, thay)`; chỉ `rc=0` khi `dat == 44`.
  - `bien`: đòi `SRC.count(a) == 1` cho từng mỏ neo trong 25 `BIEN`; mảnh trống bị chặn; chỉ `rc=0` khi mọi biến thể trong mảnh ra `GIET`.
  - `dot_bien`: kiểm `DICH` (30 đột biến ghim cứng) khớp tên và tập ca đích với `T.MUTANTS`, không chấp nhận tập đích rỗng, nền xanh trọn, `BỎ QUA == 0`, mỗi đột biến giết đúng số ca đích và 3 đối chứng khác họ sống.
  - `ca`: kiểm tập 40 tên ghim cứng `CA` khớp `T.CASES`, không cho đánh tráo tên ca; chỉ `rc=0` khi đủ `40/40`.
  - Đối số sai: kiểm **9/9** dạng đối số sai đều trả **`rc=2`**.
  - `pha_nghiem_thu.py`: đủ 9 phép phá (`blob_cach`, `thieu_m2`, `m2_khong_hong`, `neo_trung`, `dich_rong`, `dich_sai`, `thieu_dot_bien`, `thua_dot_bien`, `ca_trao`). Đã tự chạy 7 phép ngắn (`blob_cach` + 6 phép không cần `git push` toàn suite) và tái hiện logic 2 phép A2 (`thieu_m2`, `m2_khong_hong`): tất cả đều bị bắt đúng chỗ.
- **Đường làm mất điểm một lần giết thật & đối chiếu "Điều được hứa", L1, L2**:
  - Đột biến thật có thể bị trả `TIN_DUNG_GIA` (mất điểm tạm thời, an toàn — không tạo dương tính giả) khi lượt M₂ dính sự cố hạ tầng không xuất hiện ở G hoặc bước kẹp hỏng (`os.listdir`, `copyfile`, `mkdtemp`, nạp bộ gốc). Điều này khớp đúng mô tả ở mục "Điều được hứa" và phần lưu ý ngay dưới L2 (chạy lại và ghi cả hai lượt).
  - L1 (cả M₁ và M₂ hỏng mà G không hỏng, xác suất cực đại `p²(1−p) = 4/27 ≈ 14,8%` tại `p = 2/3`) và L2 (thao tác chỉ đột biến mới làm và hỏng kéo dài) được phát biểu chính xác về mặt toán học và phạm vi.

---

## 5. Kiểm tra A1–A8c, bảng băm, kế thừa, trần, `pham_vi_e`, Việc của Executor và diff r1–r3

- **A1–A8c**: Đầy đủ, có tiêu chí `rc`, có phép phản chứng đỏ rõ ràng, phù hợp lời miễn của chủ kho (`issuecomment-8272843837` — miễn CI Windows, `full_mutant_audit`, CI hậu merge; chỉ chạy test tập trung; ca đỏ vẫn phải xử lý) mà không che giấu ca đỏ hay làm sai lệch nghĩa vụ `ADR-0060`.
- **14/14 tệp trong bảng SHA-256**: Khớp tuyệt đối 14/14; 4 hàm giữ nguyên (`_phan_loai_giet`, `cham_dot_bien`, `_legacy_main`, `_co_sap_do`) trùng từng byte với nền `b890a24b`.
- **Số đếm**: `git diff --numstat` = `379 / 12`; `cham2181_khoa` = 15 định nghĩa; `MUTANTS` mới = 30 (`26 gd2065_t_` + `4 gd2065_sp_`, đúng +13 so với `wp2195`, và mục `thay_doi_so_voi_r1` ghi 29 là đúng ở cột "sửa ở r2" trước khi r3 thêm `m2_giu_dau_bo_loi`); `CA` = 40; `BIEN` = 25; `pha_thu.py` = 80 mục (khớp 80 dòng trong `r3/ket-qua-linux.txt`: 79 đỏ ca canh, 1 `..x`, 0 `...`).
- **Trần**:
  - `ADR-0053@8ab10079...` và `ADR-0055@d2e3052d...` đều qua 3 phép kiểm OID (`at_L=0`, `at_L^1=128`, `in_first_parent_B=True`).
  - Kích thước: 1 tệp, +379/−12 ≤ trần 6 tệp / 450 dòng thêm (`sensitive`).
  - Dưới `ADR-0069` Q2, trần thấp hơn thắng (tối đa 5 vòng review mã / 5 lượt gọi Codex review mã / 2 lời gọi Codex mỗi revision đặc tả / 3 revision đặc tả được review).
- **`pham_vi_e` & Việc của Executor**: Chỉ sửa `.claude/dev/packet_loop_test.py` (không chạm E4/E5); yêu cầu chủ kho duyệt băm/lease/merge (E2) đúng `ADR-0067` QĐ2; bước P0 + áp bản vá sạch không sửa thêm + chạy A1–A6 ngoài hộp cát rõ ràng, đúng vai.
- **Diff `r1` vs `r3`**: Rà soát cả đặc tả lẫn bản vá — **0 thay đổi chưa khai báo**.

---

## 6. Bảng đo tự thực hiện

**Danh tính & môi trường đo:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`; Windows 11, `C:\Python313\python.exe` (3.13.1), `PYTHONPATH=GOC\cay\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `TEMP/TMP=GOC\rv3`.

### 6.1. Phép đo `passed`

| # | Lệnh / Phép đo | rc | Kết quả dương tính (rút gọn) |
|---|---|---:|---|
| 1 | `git -C ws rev-parse HEAD HEAD^{tree}`, `status --short`, `sha256` 15 tệp, `git -C cay diff --numstat` & `hash-object`, `patch-id` | 0 | `ws` HEAD `46c3cc84...`, tree `6f37cb95...`, sạch; spec sha256 `9339abe6...`; 14/14 tệp đính kèm khớp; `cay` blob `676cdb35...` (+379/−12); patch-id `cd6f96d1...`; 4 hàm nền trùng byte |
| 2 | `A1`: `r3/nghiem_thu.py blob <bare_rv3> H B noi-dung-r3.patch` (kho bare nối `alternates` tới `ws\.git\objects`) | 0 | `TONG: {'blob H': '676cdb35...', 'blob B+bản vá': '676cdb35...'} · cây H ba0686e9..., cây B+bản vá ba0686e9... · 1 tệp đổi · đạt` |
| 3 | `r3/pha_nghiem_thu.py blob_cach` (trên kho bare ở `rv3`) | 0 | `bị bắt blob_cach: rc nghiệm thu '1' · TONG: {'blob H': '1e8e0392...', 'blob B+bản vá': '676cdb35...'}` |
| 4 | `r3/pha_nghiem_thu.py` 6 phép ngắn: `neo_trung`, `dich_rong`, `dich_sai`, `thieu_dot_bien`, `thua_dot_bien`, `ca_trao` | 0 | **6/6 `bị bắt`** (NT trả lỗi ở cả 6 phép phá) |
| 5 | `r3/nghiem_thu.py` 9 lời gọi đối số sai | 2 | **9/9 trả đúng `rc=2`** |
| 6 | 11 ca nhanh `A5` trên `cay` (không dùng `git push`) | 0 | **11/11 `SONG`**: 5 ca `cham2181_*`, 2 ca `moc_*`, 2 ca `trung2188_*`, `gd2065_kep_canh`, `sr1985_tiem_loi_git` |
| 7 | Tái hiện M01 (B02 sạch + 8 biến thể `shutil.copyfile` sai nội dung ở G và M₂: `empty`, `reversed`, `missing`, `extra_file`) | 0 | B02 sạch `GIET`; **8/8 biến thể ra `TIN_DUNG_GIA`** (`bản chép khác nguồn`) |
| 8 | Tái hiện M02 + biến thể "mã -1" bằng `packet_loop.py kiem-dong-wp` + `sitecustomize.py` | 0 | `git_con` gốc `rc=12 has_hq=True` vs Codex `rc=12 has_hq=False` (bị bắt); `doc_tep` gốc `rc=12 has_hq=True` vs Codex `rc=12 has_hq=False` (bị bắt); `git_con` biến thể `rc=-1` trùng từng byte `stderr` với `OSError(24)` |
| 9 | Tái hiện F01 (bỏ khoá `sr1985_tiem_loi_git` ở hàng `sach`), F03 (`thieu_m2`) và r2#1 (`m2_khong_hong`) | 0 | F01 bị bắt `ChotB4`; `thieu_m2` `luot_ran=2 != 3` (bị bắt); `m2_khong_hong` `thay=[1,2] != [1,2,3]` (bị bắt) |
| 10 | Săn lỗi đối kháng `H1_skip_script_verify` & `H3_tindunggia_backdoor_n1_d2_sai` trên bản sao trong `rv3` | 0 | `H1`: `cham2181_khoa=RED`; `H3`: `gd2065_kep_canh=RED` |
| 11 | `packet_loop.py kiem-verdict` trên 8 tệp JSON kế thừa + `dac_ta-1.json`, và `r3/ke_thua/dem_lop.py` | 0 | **8/8 `HỢP LỆ`**; `dem_lop.py` `rc=0`, bỏ `approve`, ra đúng 7 lớp kế thừa |
| 12 | Kiểm A6 Ruff (`ruff 0.15.15 check --output-format concise --select F` trên B và H), quét `.glob(` / AST, `git diff --check`, `_doc_mien_cong`, OID `ADR-0053`/`0055` | 0* | Ruff trả `rc=1` ở cả B (13 lỗi) và H (13 lỗi), phép so đa tập chuẩn hoá trả **khớp (`True`)**; `.glob(` 5 dòng / 3 AST (0 đường chấm); `diff --check 0c1fc4c..HEAD` & `091c695..HEAD` `rc=0`; `_doc_mien_cong` K6/K7 neo H và D2 neo `merge_commit` khớp; 2 OID ADR đạt 3/3 kiểm tra |
| 13 | `packet_loop.py kiem-verdict --truoc ws\...\dac_ta-1.json rv3\dac_ta-2.json` | 0 | `kiem-verdict HỢP LỆ: wp2246 dac_ta-2 ket_luan=approve` |

*\*Phép so đa tập A6 đạt (`rc=0`); bản thân lệnh `ruff check` trả `rc=1` trên cả B và H như đặc tả đã khai.*

### 6.2. Phép đo `failed` do giới hạn hộp cát Windows (không phải lỗi đặc tả/bản vá)

| # | Lệnh | rc | Đầu ra thực tế & giải thích nguyên nhân |
|---|---|---:|---|
| 14 | `r3/nghiem_thu.py bien 0 5` (3 phút 37 giây) | 1 | **`ok` 3/3 biến thể không dùng `git push`** (`A02`, `B02`, `B09` đều `GIET`); **`LECH` 2/2 biến thể dùng `git push`** (`D06 n1_kdd`, `D13 n1_d2_sai` — `CliSapDo: sr N1: dựng kho hỏng: git push -q origin master rc=128`). Đo độc lập cho thấy MSYS2 `sh.exe` lỗi hộp cát `NtCreateDirectoryObject(\BaseNamedObjects\msys-2.0S5-...): 0xC0000022` → ghi `KHÔNG ĐO ĐƯỢC` cho hành vi thật của `n1_*`. |
| 15 | `r3/nghiem_thu.py dot_bien 9 30` (6 phút 44 giây) | 1 | **2/2 đột biến `ok`** (`gd2065_t_canh_khong_soat_byte` và `gd2065_sp_i`, mỗi đột biến giết 1 ca đích, 3 đối chứng khác họ sống, `thiếu []`); nền `2/3` xanh (`gd2065_kep_canh`, `sr1985_tiem_loi_git`, `BỎ QUA: 0`), `gd2065_kep_mgm` đỏ ở đúng hàng 7 (`git_con_mot_lan`) do cùng lỗi hộp cát `git push rc=128` (chứng minh hàng 1–6 `sach` tới `boqua_hai_lan` đã xanh trên Windows Python 3.13). |

### 6.3. Phân tách `skipped` và `not_run`

- **`skipped`**: `0` (không có phép đo nào bị bỏ qua được tính đạt).
- **`not_run`**: nêu chi tiết ở Mục 11.

---

## 7. Findings và ghi chú vận hành

- **Findings mở: 0** (`0 P0`, `0 P1`, `0 P2`, `0 P3`). Không phát hiện finding mới (`F10+`) nào có hậu quả tới objective hay điều kiện nghiệm thu.
- **Hai ghi chú vận hành không chặn (không nâng thành finding):**
  1. Dòng 5 của `ops/specs/wp2246/r3/ket-qua-linux.txt` (`== A1 NT blob: rc=0`) bị cắt chữ ở ký tự thứ 229 (`... · 1`, khuyết đuôi `tệp đổi · đạt`); không ảnh hưởng bằng chứng vì `rc=0`, cả hai blob, cả hai tree và `git show --numstat` ngay bên dưới đều nguyên vẹn và đã tự chạy lại `NT blob` khớp hoàn toàn.
  2. Khi đóng WP với `mien_cong` mã `D2` của A8c, nếu biên bản điền `moc_10_2_2.gate_output: owner_waived` thì `packet_loop.py` (`_d2b`) sẽ đòi thêm `gate_output_mien` (hoặc miễn thêm `D2b`); người vận hành dùng `gate_output: not_measured` khi chỉ gắn mã `D2`.

---

## 8. Bảng lớp

Nguồn: `wp2246 / dac_ta-2`, đối tượng `9339abe6f70bfb2ece7032d9a1739aefe4e29bdde662d3598e527f5dafc1bb90`.

| `class_slug` | Finding mở | Mức cao nhất còn mở | Trạng thái | Kết quả đóng lớp |
|---|---|---|---|---|
| `clamp-companion-copy-integrity` | `[]` | `null` | `dong` | M01 đã vá thật (8/8 phản chứng sai nội dung ở G/M₂ ra `TIN_DUNG_GIA`, `canh_khong_soat_byte` đạt `ok`) |
| `guard-clamp-test-coverage` | `[]` | `null` | `dong` | M02, F01 và r2#1 (`m2_khong_hong`) đều đã vá thật; không lọt đường `GIET` giả |
| `acceptance-observation` | `[]` | `null` | `dong` | F02–F06 và r2#1/r2#3 đều đã vá thật; 7/7 phép phá ngắn + 9/9 đối số sai đều bị bắt |
| `review-history-evidence` | `[]` | `null` | `dong` | F07 và r2#2 đã vá thật; 8/8 JSON `kiem-verdict` hợp lệ, `dem_lop.py` khớp bảng kế thừa |
| `spec-evidence-accuracy` | `[]` | `null` | `dong` | F08 đã vá thật; `.glob(`, Ruff 13/13 lỗi nền, 14/14 băm và bảng số đếm khớp phép đo |
| `patch-context-whitespace` | `[]` | `null` | `dong` | F09 đã vá thật; 0 dòng trailing whitespace trong `noi-dung-r3.patch`, `diff --check` sạch |

---

## 9. Bảng hướng săn (8 hướng)

| # | Hướng săn | Cách thử / Phép kiểm | Kết quả |
|---|---|---|---|
| 1 | Toàn vẹn bản chép tệp kèm (M01) | Bơm 4 kiểu hỏng im lặng (`empty`, `reversed` cùng cỡ, `missing`, `extra_file`) vào `shutil.copyfile` ở cả G và M₂; chạy `dot_bien 9 30` cho `canh_khong_soat_byte` | Bị chặn 8/8 (`TIN_DUNG_GIA`); B02 sạch giữ `GIET`; đột biến `ok` |
| 2 | Hậu quả từng lượt & tương đương "mã -1" (M02, r2#1) | Chạy trực tiếp `packet_loop.py kiem-dong-wp` với `sitecustomize.py` cho `OSError`, phản chứng Codex (`rc=1` / `b"{}"`) và biến thể `rc=-1`; kiểm `m2_khong_hong` trên `sr1985_tiem_loi_git` | Phản chứng Codex và `m2_khong_hong` bị bắt; `rc=-1` trùng byte `stderr` với `OSError` sau `_git_do` |
| 3 | Thiếu khoá kết quả ở hàng sạch (F01) | Cô lập hàng `sach`, xoá khoá `sr1985_tiem_loi_git` khỏi từ điển kết quả | Bị bắt ngay (`ChotB4`) |
| 4 | Săn đường luồn cấp `GIET` giả ngoài vùng băm / ca canh | Tự tạo đột biến đối kháng `H1` (`_gd_ban_sp` bỏ kiểm `script`), `H3` (`_TinDungGia` cửa hậu cho `sr1985_n1_d2_sai`), và kiểm mục `..x` (`phan tu bo minh`) trong `pha_thu.py` | `H1` và `..x` đỏ `cham2181_khoa` (và không cấp `GIET` giả); `H3` đỏ `gd2065_kep_canh`; 0 đường hở |
| 5 | Đường `ok` / `rc=0` mù trong `r3/nghiem_thu.py` (F02–F05) | Đọc trọn 208 dòng NT + 89 dòng `pha_nghiem_thu.py`; chạy `NT blob`, 7 phép phá ngắn (`blob_cach`, `neo_trung`, `dich_rong`, `dich_sai`, `thieu_dot_bien`, `thua_dot_bien`, `ca_trao`), 9 đối số sai và tái hiện `thieu_m2` | 0 đường `ok`/`rc=0` mù; 7/7 phép phá bị bắt; 9/9 đối số sai trả `rc=2`; `thieu_m2` bị bắt |
| 6 | Bằng chứng dương A7 & cơ chế miễn A8a–c (F06, r2#3) | Đối chiếu `CHECK_BAT_BUOC` trong `packet_loop.py` với A7; gọi trực tiếp `_doc_mien_cong` thử K6/K7 neo H vs sai SHA và D2 neo `merge_commit` vs neo H | Khớp 5/5 check Ubuntu và đúng cơ chế neo SHA của `kiem-merge` / `kiem-dong-wp` |
| 7 | Hồ sơ kế thừa lớp & `dem_lop.py` (F07, r2#2) | Chạy `kiem-verdict` trên 8 tệp `verdict_lop.v1`; đọc diff r2→r3 của `dem_lop.py` và chạy trực tiếp | 8/8 hợp lệ (`rc=0`); bỏ lượt `approve`; tái tạo đúng 7 lớp kế thừa |
| 8 | Độ chính xác lời khai, khoảng trắng, trần và diff r1–r3 (F08, F09) | Chạy Ruff trên B và H; đếm dòng/AST `.glob(`; kiểm 14 SHA-256, 4 hàm giữ nguyên, 2 OID ADR, `git diff --check` và diff trọn r1 vs r3 | Khớp 100%; 0 khoảng trắng thừa trong patch r3; 0 thay đổi chưa khai báo |

---

## 10. Chốt phân loại Windows theo đúng thứ tự `ADR-0060` M3 (cho PR mã tương lai)

Đánh giá theo đúng trình tự M3 của `ADR-0060` trên phạm vi PR mã tương lai của `wp2246` (`.claude/dev/packet_loop_test.py`):

1. **Bước 1 (`archive` theo M8):** Không khớp — không phải lane chỉ chạm tài liệu/archive mà sửa trực tiếp tệp kiểm thử Python trong `.claude/dev/`.
2. **Bước 2 (`required`):** **KHỚP — DỪNG TẠI ĐÂY.** PR sửa `.claude/dev/**` (`.claude/dev/packet_loop_test.py`), có thao tác `subprocess`, `encoding=`, `pathlib` trong `*.py`, và chính đặc tả khai `windows: required`.
3. **Bước 3–4 (`recommended` / `not_applicable`):** Không xét tiếp vì đã chốt ở Bước 2.

- **Kết luận phân loại M3:** **`windows: required`**.
- **Đối chiếu lời miễn của chủ kho (`issuecomment-8272843837`):** Chủ kho miễn nghĩa vụ cổng CI Windows (A8a / K6), `full_mutant_audit` (A8b / K7) và chờ CI hậu merge (A8c / D2) cho riêng #2246, giữ yêu cầu "chỉ chạy các test tập trung" và "Nếu chạy phát hiện ca đỏ thì vẫn phải xử lý". Đặc tả ghi đúng lời miễn này mà **không hạ phân loại M3** (`windows: required` được giữ nguyên trong frontmatter) và khẳng định rõ **"Lời miễn không phủ ca đỏ"**.

---

## 11. Phần chưa đo được

- **`KHÔNG ĐO ĐƯỢC` (giới hạn hộp cát Windows & ngoại tuyến):**
  - Hành vi thật của nhóm `sr1985_goi_d4`, `sr1985_n1_*` (gồm `D06`, `D13` trong `NT bien 0 5` và hàng 7–14 của `gd2065_kep_mgm` trong `NT dot_bien 9 30`) trên máy này do hộp cát chặn MSYS2 `sh.exe` (`0xC0000022`) khiến `git push` cục bộ trả `rc=128`.
  - Trạng thái `origin/master` trực tuyến, danh sách lease trực tuyến và nội dung trực tuyến của `issuecomment-8272843837` / `issuecomment-8273369841` (không gọi mạng theo lệnh).
- **`not_run` (không coi là `passed`):**
  - Toàn bộ 44 hàng A2 (`NT duong`), 20 biến thể còn lại của A3 (`NT bien`), 28 đột biến còn lại của A4 (`NT dot_bien`), 29 ca còn lại của A5 (`NT ca`) và 80 phép `r3/pha_thu.py` trên Windows.
  - Ruff đúng phiên bản CI `0.17.8` (cục bộ đo bằng `ruff 0.15.15`, cho cùng 13/13 lỗi nền và delta rỗng).
  - CI Ubuntu trên PR thật (A7), CI Windows, `full_mutant_audit`, `tl.py --selftest`, và CI hậu merge.

`ws` và `cay` được giữ nguyên chỉ đọc, không sửa/commit/push, không gọi mạng hay tiến trình ngoài phạm vi.

KET_LUAN: approve

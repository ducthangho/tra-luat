# Review đặc tả lượt 2 · `wp2065` r2 · #2065

**`changes_requested`** · 0 P0, 0 P1, 1 P2 (`F02`), 1 P3 (`F06`) · Hội tụ lớp lượt 1 → 2: `|F|/|U| = 4/5` (**80%**).

Bản `wp2065` r2 đã vá thật **4/5 finding của lượt 1** (`F01`, `F03`, `F04`, `F05`) và đóng được toàn bộ các lỗ hổng quan sát cụ thể của lượt 1 trên `nghiem_thu.py` (`CliSapDo` → `HONG` + `rc=1`, phá ruột `_gd_kep` → `LECH` + `rc=1`, xoá `git_keo_dai`/`doc_tep_keo_dai` → `gd2065_t_bo_goc` không còn `ok`). Việc bỏ hẳn phép so dấu hiệu đỏ không mở lỗ mới nào trái với *Điều được hứa*, và L1/L2 được khai đúng phạm vi.

Tuy nhiên, còn **1 lỗi P2 mở** thuộc cùng lớp cũ **`F02` (`acceptance-observation` — `VÁ HỜ`)** cần đóng trước khi đóng băng:

1. **`F02` (`acceptance-observation`, P2 — `VÁ HỜ`, lớp kế thừa từ `-7`, lên lần tính 4):** Ca canh `gd2065_kep_mgm` (`_gd_mot_hang` / `_gd_kep_mgm`) chỉ nâng `CliSapDo` khi chuỗi `str(v)` chứa đúng chữ `"CliSapDo"` và chỉ chạy hàng sạch `sach` trên duy nhất ca `I` (`sr1985_tiem_loi_git`). Dưới **năm sự cố giàn/hạ tầng kéo dài** đã có sẵn trong danh mục sự cố của kho (`ENOSPC` ở `shutil.copyfile` trong `_gd_kep`, `ENOSPC` ở `tempfile.mkdtemp(prefix="sr-")` ngoài `try:` của `_sr_kho_nho`, `UnicodeDecodeError` ở `_g`, `BoQua` kèm `OSError`, và `EMFILE` ở `G._chay` trên `N2` / `EIO` đọc `cmt.json` trên `K`), `gd2065_kep_mgm` vẫn ném `ChotB4` (**`GIET`**) ngay trên `CANONICAL`. Khi chạy ở chế độ nền rỗng `--dot-bien` của `full_mutant_audit`, ngay cả khi **đã xoá sạch cả hai hàng canh `git_keo_dai` và `doc_tep_keo_dai`**, `ENOSPC` trong `_gd_kep` vẫn khiến `M.chay` in **`ok gd2065_t_bo_goc → giết 1 ca đích · 3 đối chứng khác họ còn sống`** và thoát **`rc=0` (`TỔNG: ĐẠT`)**. Kèm lỗ hở nhỏ cùng lớp ở kiểm tra đối số mảnh/cờ của `nghiem_thu.py`.
2. **`F06` (`spec-change-tracking-precision`, P3 — mới):** Trong `hinh_dang_ke_thua`, câu *"Mỗi lần một lớp trong bảng xuất hiện ở packet này cần một mục sổ `xet_lai_cach_lam` mới; lần thứ ba ở đây là dừng cứng"* đứng ngay dưới bảng thứ hai (*Đếm ở packet này*, chứa 4 lớp mới ở lần tính 1) nên dễ đọc nhầm sang cả 4 lớp mới; và `thay_doi_so_voi_r1` chưa khai hai thay đổi ở diff r1→r2 (bỏ hàng `2b` `BoQua(OSError)` khỏi A2 dù `do_nen` vẫn giữ khẳng định bảo toàn, và đổi nợ `WP2065-CA-KHAC-CHUA-KEP` sang `#2176`).

**Lưu ý `ADR-0069` Q2, Q4.2 & Q6:** `F02` đưa lớp kế thừa `acceptance-observation` lên **lần tính thứ 4** (2 kế thừa từ `-7` + `dac_ta` 1 + `dac_ta` 2). Chưa chạm dừng cứng lần 5 và r3 vẫn nằm trong trần 3 revision đặc tả của Q2, nhưng phiên điều phối **phải dừng vá để xét lại cách làm và ghi một mục sổ `uy_quyen_quyet_dinh.v1` (`loai: xet_lai_cach_lam`) MỚI** neo `lop=acceptance-observation loai=dac_ta luot=2` trước khi sang r3.

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md`.
- **Kho đọc `GOC\kho` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065\kho`):**
  - Exact HEAD SHA: `bebe1437e051707f5726c98fe1d550da644c8a06` (khớp yêu cầu).
  - Exact tree hash: `60c9a354a465d59192e80a4dc34dea778f8665de`.
  - Worktree: sạch trước và sau toàn bộ phiên (`git status --short --ignored` rỗng; `is-shallow=false`).
- **Đặc tả:** `ops/specs/wp2065-r2.md`, SHA-256 `fbac063933b004624e7b4878f8ffcb857a82d919d9f7838afa71ec570ca6ed11` (khớp yêu cầu).
- **Ba tệp kèm r2 trong `kho\ops\specs\wp2065\`** (đều khớp SHA-256 đặc tả khai):
  - `noi-dung-r2.patch`: `333bcf7efdf959129787f3292bfcdb34dfe97108bfa8a73c56965c6f2c615317`
  - `nghiem_thu.py`: `64767b953c4aba7c6b589b87de058c677dab2d6b46486b66ad61c1f0f46deaa1`
  - `tiem_nen.py`: `0c1567426c1f6bc53a5a27406c29c897e584f02ec344d722bd0fdbaed5d3fa5a`
- **Cây chạy `GOC\cay-H2` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2065\cay-H2`):**
  - Exact HEAD SHA: `c2bd2a89bdcf2641c8a816a8fa221de77752a7d9`, tree `eed5ee8f645abe931d1089640d29331792b7bbf1`.
  - Trạng thái: bẩn duy nhất `.claude/dev/packet_loop_test.py`, diff khớp nguyên byte với `noi-dung-r2.patch` (`git patch-id --stable`: `0d160e022cb43a820359b53ff178e1b84c246e11`, `git diff --numstat`: `151` thêm / `4` xoá). Không chỉnh sửa `kho` hay `cay-H2`; mọi bản sao thử nghiệm tạo tạm và đã dọn sạch trong `GOC\rv2`.
- **Đối chiếu lời khai `GOC\do2` (chỉ đọc, không chép làm số tự đo):**
  - Các tệp `do2\mau2.patch`, `do2\nghiem_thu.py`, `do2\tiem_nen.py` đọc trực tiếp khớp từng dòng với ba tệp tương ứng trong `kho\ops\specs\wp2065\`.
  - `do2\chay.ps1` chạy `nen` trên `kho` (đã xác minh `.claude/dev/packet_loop_test.py` và `packet_loop.py` ở `kho` `bebe1437` trùng nguyên byte với `c2bd2a89`), sau đó chạy `duong`, `bien 0 1`, `dot_bien 0 1` trên `cay-H2`.
  - `do2\kq.txt` ghi tổng thời gian `60 + 514 + 488 + 1378 = 2440s ≈ 40,7 phút` (khớp câu *"tổng khoảng 41 phút"* trong đặc tả); `nen.log` 10/10, `duong.log` 40/40, `bien.log` 25/25, `dotbien.log` 5/5 nền + 10/10 đột biến `gd2065_` `ok`.
  - Trên phần tự chạy được trong sandbox (các ca không gọi `git push`: 5/10 hàng `duong --nen`, 20/40 hàng `duong`, 5/7 hàng `bien 0 4`, 3/3 `M-*` của F01), kết quả tự đo khớp 100% với `do2`. Phần đụng `git push` cục bộ (`goi_d4`, `n1_*`) trong sandbox ra `HONG` (đúng thiết kế) và ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật, không thay bằng lời khai `do2`.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình suy luận rất cao trong phiên chạy; mức bằng chứng họ model: tự khai theo cấu hình phiên, không có biên nhận đo máy độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** `Windows-11-10.0.26300-SP0` (64-bit), Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, chạy tuần tự từng lệnh một trong sandbox chuẩn (không gọi mạng, không bypass sandbox, không dừng tiến trình ngoài, không đụng `KHOA.txt`).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu đầy đủ 5/5 finding của lượt 1 (`ops/reviews/wp2065-r1-spec-review-1-antigravity/VERDICT.md`, `dac_ta-1.json`) bằng phép đo tự chạy trên `cay-H2` và bản sao trong `rv2`:

| ID lượt trước | `class_slug` | Mức lượt 1 | Nhãn đối chiếu | Bằng chứng tự đo |
|---|---|---|---|---|
| `F01` | `mgm-signature-instability` | P2 | **`ĐÃ VÁ THẬT`** | Bản vá r2 bỏ hẳn `_gd_dau` và phép so dấu hiệu đỏ; `_gd_kep` chỉ đòi `goc != mut`, `ra[0] is None`, `_phan_loai_giet(ra[1]) == "GIET"` với tiền tố `ChotSr1985: ` và giữ thông điệp cả hai lượt M. Tự đo tại M4 (`bien 0 4`: `ok M-UPPER-OID n2_dong_nhat_bo_thu GIET`) và M6 (ép `GIT_AUTHOR_DATE`/`GIT_COMMITTER_DATE` khác nhau giữa 3 lượt): cả 3/3 `M-PATH` (`N2`), `M-SHORT-OID` (`I`, `5d4a8db` vs `498af38`), `M-UPPER-OID` (`N2`) đều trả `GIET` qua `chay_suite` (`turns=3`, `m2 != m1 = True`). Không mở lỗ trái *Điều được hứa*. |
| `F02` | `acceptance-observation` | P2 | **`VÁ HỜ`** | Đã vá thật phần lớn lỗi lượt 1: `nghiem_thu.py` lấy `rc` làm tiêu chí, mọi `CliSapDo` (`git push` rc 128) ra `HONG` + `rc=1` (M4, M5, M10); xoá `git_keo_dai` & `doc_tep_keo_dai` khiến `gd2065_t_bo_goc` ra `ĐỎ` `TÍN DỤNG GIẢ` trong sandbox (M7, `rc=1`) và `VẪN XANH` trên tập không `git push` (M8, `rc=1`); phá ruột `_gd_kep` (M9a trả `_TinDungGia("phá ruột")`, M9b áp `bo_goc+bo_lap+kep_hong_van_giet`) đều làm `nghiem_thu.py duong` in 9/9 `LECH` trên phần đo được và thoát `rc=1`. **Tuy nhiên**, ca canh `gd2065_kep_mgm` vẫn cho `GIET` (`ChotB4`) ngay trên `CANONICAL` dưới 5 sự cố giàn/hạ tầng kéo dài không mang chữ `"CliSapDo"` (M11: `B1a` `ENOSPC` trong `_gd_kep`, `B1b` `ENOSPC` ở `_sr_kho_nho` `mkdtemp`, `B1c` `UnicodeDecodeError` ở `_g`, `B1d` `BoQua(OSError)`, `B1e` `EMFILE` ở `G._chay` trên `N2`), và ở chế độ nền rỗng `--dot-bien` (M12 `B1f`) `ENOSPC` trong `_gd_kep` vẫn cấp `ok gd2065_t_bo_goc` (`TỔNG: ĐẠT`, `rc=0`) dù đã xoá sạch `git_keo_dai` và `doc_tep_keo_dai`. Kèm hở kiểm tham số mảnh/cờ ở `nghiem_thu.py`. Mang sang thành `F02` (P2). |
| `F03` | `mgm-fault-model-contract` | P2 | **`ĐÃ VÁ THẬT`** | `chay_suite` đổi thành bác ngay mọi `GIET` của `sr1985_`/`gd2065_` không mở đầu bằng `ChotSr1985: ` hoặc `ChotB4: ` (chặn `BoQua` không `OSError` ở lượt 1); `_gd_kep` cũng đòi `ChotSr1985: ` ở M2; thêm hàng `boqua_hai_lan` (G2) và đột biến `gd2065_t_boqua_giet` (G3). Tự đo tại M5 (`duong` 8/8 hàng `boqua` `ok`) và M6: tiêm `BoQua("gd")` ở lượt `(1, 3)` trên cả `N2` lẫn `I` đều dừng ngay lượt 1 (`cls=TIN_DUNG_GIA`, `luot=1`, `trung=[1]`); `BoQua` kèm `OSError` vẫn giữ `BO_QUA`; `gd2065_kep_mgm` trên `CANONICAL` trong sandbox trả `TIN_DUNG_GIA` (`CliSapDo`), không còn `GIET`. Đặc tả thu hẹp *Điều được hứa* về `cho các ca sr1985_`, thêm **ở mọi lần gọi**, và viết lại L1 phủ hai sự cố khác nhau + tranh chấp tài nguyên chập chờn `p²(1−p) ≤ 14,8%`. |
| `F04` | `windows-executor-portability` | P3 | **`ĐÃ VÁ THẬT`** | A6 đổi sang `python -m ruff check --select F, bản ghim của CI` (đã đối chiếu `.github/workflows/ci.yml` ghim `ruff==0.17.8`); A3/A4 cho phép chạy lần lượt trên máy ít RAM; P0 bổ sung kiểm `python -m ruff --version` khớp CI (tự đo M13 cho `No module named ruff`, nên chốt P0 dừng fail-closed trước khi vào bước áp vá), đối chiếu đủ 4 trường danh tính với lease và ghi rõ `khai_bao_cli` chỉ là lời khai; bước 3 tách phiên điều phối chạy A1–A6 ngoài hộp cát của `agy` trên cùng máy. |
| `F05` | `spec-patch-docstring-drift` | P3 | **`ĐÃ VÁ THẬT`** | `noi-dung-r2.patch` (`.claude/dev/packet_loop_test.py:21704`) đã cập nhật docstring `_sr_cham_ha_tang` thành `chạy từng ID qua _chay_mot_luot (đo riêng lớp phân loại một lượt, không qua kẹp #2065)`, khớp lệnh gọi tại dòng 21725; A1 cập nhật đúng `patch-id` và `numstat` (M1, M2). |

Tỷ lệ hội tụ theo lớp (`PROTOCOL §12`): `U = 5` lớp mở cuối lượt 1; `F = 4` lớp đóng (`mgm-signature-instability`, `mgm-fault-model-contract`, `windows-executor-portability`, `spec-patch-docstring-drift`) ⇒ **`|F|/|U| = 4/5` (80%)**. Lớp mang sang: `acceptance-observation` (`F02`, P2). Lớp mới: `spec-change-tracking-precision` (`F06`, P3).

---

## Bảng đo thực tế

Mọi lệnh chạy Python trên `cay-H2` (và bản sao trong `rv2`) đặt `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, chạy tuần tự từng lệnh một (`python -W ignore`).

| # | Mục tiêu | Lệnh rút gọn | rc | Phân loại & kết quả tự đo |
|---|---|---|---:|---|
| M1 | Preflight SHA, tree, băm tệp | `git -C kho rev-parse HEAD`, `HEAD^{tree}`, `status --short --ignored`; SHA-256 `wp2065-r2.md` & 3 tệp r2 | 0 | `passed`: `kho` `bebe1437e051707f5726c98fe1d550da644c8a06` (tree `60c9a354...65de`, sạch, `is-shallow=false`); `wp2065-r2.md` = `fbac0639...ed11`; `noi-dung-r2.patch` = `333bcf7e...5317`; `nghiem_thu.py` = `64767b95...eaa1`; `tiem_nen.py` = `0c156742...fa5a` |
| M2 | **A1**, OID ADR-0055/0053, classifier, đối chiếu B | `git -C cay-H2 diff HEAD \| git patch-id --stable`; `--numstat`; kiểm 3 phép OID ADR-0055 & ADR-0053; `_tinh_lop_tu_write_set`; so byte `packet_loop*.py` giữa `kho` và `cay-H2` HEAD | 0 | `passed`: `cay-H2` HEAD `c2bd2a89...a7d9` (tree `eed5ee8f...bbf1`), dirty duy nhất `.claude/dev/packet_loop_test.py`, diff trùng byte `noi-dung-r2.patch`, `patch-id=0d160e022cb43a820359b53ff178e1b84c246e11`, `numstat=151 4`; ADR-0055 (`0`/`128`/`True`) & ADR-0053 (`0`/`128`/`True`); `_tinh_lop_tu_write_set` = `sensitive`; `kho` HEAD trùng byte `cay-H2` HEAD cho `packet_loop_test.py` và `packet_loop.py` |
| M3 | Số đếm nền B và ứng viên H2 | Nạp `packet_loop_test.py` ở `kho` (`B`) và `cay-H2` (`H2`), đếm `CASES`, `MUTANTS`, `MUTANTS_NHAM_TEST` | 0 | `passed`: `B` = `2113` ca (`29` `sr1985_`), `2392` đột biến (`0` nhắm `sr1985_`); `H2` = `2114` ca (`29` `sr1985_`, `1` `gd2065_kep_mgm`, `2` `moc_`), `2402` đột biến (`6` `gd2065_t_*` đều thuộc `MUTANTS_NHAM_TEST`, `4` `gd2065_sp_*` nhắm `sr1985_`) |
| M4 | **A3 mảnh 0/4** (`nghiem_thu.py bien 0 4`) | `PYTHONPATH=cay-H2\.claude\dev python -W ignore kho\ops\specs\wp2065\nghiem_thu.py bien 0 4` (2m18s) | 1 | 5/5 biến thể không `git push` đạt **`ok` (`GIET`)**: `A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`; 2/2 biến thể `n1_*` (`D07`, `D13`) in **`HONG TIN_DUNG_GIA CliSapDo: ... git push ... 128`** → `TONG: 5/7`, `rc=1` (hành vi thật của `D07`, `D13`: `KHÔNG ĐO ĐƯỢC` trong sandbox) |
| M5 | **A2** (`nghiem_thu.py duong` trọn 40 dòng trên `cay-H2`) | `PYTHONPATH=cay-H2\.claude\dev python -W ignore kho\ops\specs\wp2065\nghiem_thu.py duong` (3m57s) | 1 | 20/20 dòng không `git push` (`git_bo_thu N2`, `boqua N2`, `boqua I`, `git N2`, `git I` × `[]`, `[1]`, `[1,2]`, `[1,2,3]`) đều **`ok`** (5 `SONG`, 15 `TIN_DUNG_GIA` khớp lượt và lý do; `boqua` dừng ở `[1]`); 20/20 dòng `goi_d4` & `n1_*` đều **`HONG TIN_DUNG_GIA [] CliSapDo: ... git push ... 128`** → `TONG: 20/40`, `rc=1` (hành vi thật 20 dòng sau: `KHÔNG ĐO ĐƯỢC`) |
| M6 | **F01 & F03 & A5 phần đo được** (`exp_f01_f03.py` trong `rv2`) | Chạy `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` với `GIT_*_DATE` khác nhau giữa 3 lượt; `BoQua(1,3)` & `BoQua(OSError)` trên `N2`/`I`; `chay_suite(CANONICAL)` cho `gd2065_kep_mgm`, `sr1985_cham_ha_tang`, 2 ca `moc_` (2m6s) | 0 | `passed`: 3/3 F01 `GIET` (`turns=3`, `m2 != m1 = True`: `5d4a8db` vs `498af38` ở `M-SHORT-OID`, đường dẫn khác ở `M-PATH`, OID hoa ở `M-UPPER-OID`); `BoQua(1,3)` ở `N2`/`I` ⇒ `TIN_DUNG_GIA`, `luot=1`, `trung=[1]`; `BoQua(OSError)` ⇒ `BO_QUA`; `sr1985_cham_ha_tang` & 2 ca `moc_` ⇒ `SONG`; `gd2065_kep_mgm` trên `CANONICAL` trong sandbox ⇒ `TIN_DUNG_GIA` (`CliSapDo: gd git_con_mot_lan: giàn hỏng: ...`) |
| M7 | **F02 phản chứng 1a** (xoá `git_keo_dai` & `doc_tep_keo_dai`, bảng đủ trong sandbox) | `M.chay(T, ['gd2065_kep_mgm', 'sr1985_tiem_loi_git'], {'gd2065_t_bo_goc', 'gd2065_sp_i'})` trên bản sao trong `rv2` | 0 (proc) / `rc=1` (`M.chay`) | `passed` (xác minh chốt `CliSapDo`): nền `gd2065_kep_mgm` `ĐỎ` (`CliSapDo`, `1/2 đạt`), đột biến `gd2065_t_bo_goc` bị bác (`ĐỎ ... chỉ chết vì CLI SẬP ⇒ TÍN DỤNG GIẢ, không phải giết`), `TỔNG: 2 lỗi`, `M.chay rc=1` |
| M8 | **F02 phản chứng 1b** (xoá `git_keo_dai` & `doc_tep_keo_dai` + 4 hàng `git push` để đo răng thật) | Cùng lệnh `M.chay` trên bản sao trong `rv2` không chứa 4 hàng bị chặn `git push` | 0 (proc) / `rc=1` (`M.chay`) | `passed` (xác minh răng): nền `2/2 đạt`, **`ĐỎ đột biến gd2065_t_bo_goc: ca ['gd2065_kep_mgm'] VẪN XANH ⇒ ca đó không đo gì`**, `ok gd2065_sp_i`, `TỔNG: 1 lỗi`, `M.chay rc=1` |
| M9 | **F02 phản chứng 2** (phá ruột `_gd_kep` rồi chạy `nghiem_thu.py duong`, 2 kiểu) | (a) `_gd_kep` trả ngay `_TinDungGia("phá ruột")`; (b) áp cùng lúc `bo_goc`+`bo_lap`+`kep_hong_van_giet` trên bản sao `rv2` trỏ `ROOT=cay-H2` | 1 (cả hai) | `passed` (xác minh `duong` phát hiện phá ruột): cả (a) và (b) đều trả **`rc=1`**, `TONG: 11/40`, **9/9** dòng sự cố không `boqua` không `git push` đều **`LECH`** (ở (a) `phá ruột` + thiếu lượt; ở (b) ra `GIET` thay vì `TIN_DUNG_GIA`), 20 dòng `git push` ra `HONG` |
| M10 | **A2 trên nền B** (`nghiem_thu.py duong --nen` trên `kho`) | `PYTHONPATH=kho\.claude\dev python -W ignore kho\ops\specs\wp2065\nghiem_thu.py duong --nen` (36s) | 1 | 5/5 dòng không `git push` (`git_bo_thu N2`, `boqua N2/I`, `git N2/I`) đều **`ok GIET [1]`**; 5/5 dòng `goi_d4` & `n1_*` đều **`HONG TIN_DUNG_GIA [] CliSapDo: ... git push ... 128`** → `TONG: 5/10`, `rc=1` |
| M11 | **Săn lỗ hở ca canh `B1a`–`B1e`** trên bản sao `rv2` (bỏ 5 hàng `git push`, nền sạch `SONG`) | Chạy `chay_suite(CANONICAL, ..., {'gd2065_kep_mgm'})` dưới 5 sự cố giàn kéo dài: `B1a` `ENOSPC` trong `_gd_kep` `shutil.copyfile`; `B1b` `ENOSPC` ở `_sr_kho_nho` `mkdtemp("sr-")` trên `N2`; `B1c` `UnicodeDecodeError` ở `_g` trên `N2`; `B1d` `BoQua(OSError)` trên `N2`; `B1e` `EMFILE` ở `G._chay` trên `khac.md` (`N2`) | 0 | **PHÁT HIỆN `F02` (`VÁ HỜ`)**: nền sạch = `SONG None`, nhưng cả **5/5** sự cố giàn kéo dài trên `CANONICAL` đều khiến `gd2065_kep_mgm` trả **`GIET` (`ChotB4: ('gd2065_kep_mgm', ...)`)** thay vì `CliSapDo`/`TIN_DUNG_GIA` |
| M12 | **Săn lỗ hở `B1f`** (chế độ nền rỗng `--dot-bien` của `full_mutant_audit`) | Trên bản sao `M8` (đã xoá `git_keo_dai` & `doc_tep_keo_dai` nên `gd2065_t_bo_goc` sống), tiêm `ENOSPC` vào `shutil.copyfile` trong `_gd_kep` của `gd2065_t_bo_goc`, chạy `M.chay(T, [], {'gd2065_t_bo_goc', 'gd2065_sp_i'})` (1m12s) | 0 (`M.chay rc=0`) | **PHÁT HIỆN `F02` (`VÁ HỜ`)**: in **`ok gd2065_t_bo_goc → giết 1 ca đích · 3 đối chứng khác họ còn sống`**, **`TỔNG: ĐẠT`**, **`B1f_RC=0`** dù cả hai hàng canh của `gd2065_t_bo_goc` đã bị xoá sạch |
| M13 | **A6** (Ruff) & AST | `python -m ruff --version`; `shutil.which('ruff')`; `ast.parse(cay-H2\.claude\dev\packet_loop_test.py)`; kiểm `.github/workflows/ci.yml` | 1 (ruff) / 0 (AST) | Bare Ruff lint: **`KHÔNG ĐO ĐƯỢC`** (`No module named ruff`, `shutil.which('ruff')=None`); `ci.yml` ghim `ruff==0.17.8` (dòng 195–199, 1145–1149); `ast.parse` = OK |
| M14 | Sạch cây & `kiem-verdict` | Dọn sạch script/thư mục tạm trong `rv2`; kiểm `git status --short --ignored` ở `kho` & `cay-H2`; `python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2065\review\verdict_lop\dac_ta-1.json rv2\dac_ta-2.json` | 0 | `passed`: `kho` sạch hoàn toàn; `cay-H2` giữ nguyên duy nhất `.claude/dev/packet_loop_test.py` cùng `patch-id=0d160e022cb43a820359b53ff178e1b84c246e11`; `kiem-verdict HỢP LỆ: wp2065 dac_ta-2 ket_luan=changes_requested` |

Tóm tắt phân loại trạng thái đo:
- **`passed`:** M1–M3, M6–M9, 5/7 hàng `bien 0 4` (M4), 20/40 hàng `duong` (M5), 5/10 hàng `duong --nen` (M10), AST parse (M13).
- **`failed` (phát hiện lỗi thực tế của bản vá r2):** M11 (`B1a`–`B1e` trả `GIET` trên `CANONICAL`), M12 (`B1f` trả `ok` + `rc=0` khi xoá hàng canh). (Các mã thoát `rc=1` của M4, M5, M10 do `HONG` vì `git push` trong sandbox là đúng thiết kế của `nghiem_thu.py`, không phải lỗi sản phẩm.)
- **`skipped`:** 0 (không bỏ qua ca nào trong tập đã gọi).
- **`not_run`:** 3 mảnh còn lại của `bien` (`1 4`, `2 4`, `3 4`), `dot_bien` đầy đủ 10 đột biến, 28/29 ca `sr1985_` lẻ ở A5, A7, A8.
- **`KHÔNG ĐO ĐƯỢC`:** hành vi thật của các ca dùng `_d1106_kho` (`goi_d4`, `n1_*`: 2/7 hàng M4, 20/40 hàng M5, 5/10 hàng M10, 5 hàng của `gd2065_kep_mgm`) trong Windows AppContainer sandbox (`git push` rc 128); bare Ruff lint A6 (`No module named ruff`); trạng thái trực tuyến của Issue #2065 (mục sổ `xet_lai_cach_lam` lượt 1, `#2176`, CI master `c2bd2a89`).

---

## Kiểm tra nội dung đặc tả r2, diff r1→r2 và việc bỏ phép so dấu hiệu đỏ

1. **Bỏ phép so dấu hiệu đỏ so với *Điều được hứa*, L1 và L2 (mục 2 của yêu cầu):**
   - *Điều được hứa* cho `sr1985_` gồm hai vế: (a) sản phẩm nguyên vẹn (`goc == mut`) không bao giờ ra `GIET` — giữ nguyên bằng `if goc == mut: return _TinDungGia(...)`; (b) với đột biến không đổi hành vi, một sự cố đơn (khoảng thời gian liên tục mà một thao tác hỏng **ở mọi lần gọi** và cũng có trong G) không tạo được `GIET` — chứng minh tuần tự `M1 < G < M2` không dùng tới so sánh chuỗi lỗi giữa M1 và M2 (nếu khoảng phủ cả M1 và M2 thì phủ trọn G nên `ra[0]` đỏ; nếu không thì một lượt M xanh).
   - Hệ quả duy nhất của việc bỏ so dấu hiệu là: hai sự cố **khác nhau** rơi vào M1 và M2 mà chừa G nay cũng lọt; đặc tả đã khai thẳng điều này vào **L1** (*"Cả hai lượt M dính sự cố mà lượt G thì không, dù hai sự cố khác nhau"*), cùng mô hình tranh chấp gián đoạn `p²(1−p) ≤ 4/27 ≈ 14,8%`. **L2** khai đúng. Không phát hiện lỗ mới nào trái với *Điều được hứa*.
2. **A1 tới A8, số đếm, `hinh_dang_ke_thua`, `pham_vi_e`, trần và *Việc của Executor* (mục 5):**
   - **A1–A8 & `ADR-0072`:** A1–A6 trước review mã, A7 sau approve (`ADR-0072` Q1), A8 trước merge (`ADR-0060` M3, M9) — đúng thứ tự. Số đếm khớp 100% tự đo (`151/4`, `patch-id`, `2113/2114` ca, `2392/2402` đột biến, 14 = 1+9+4 hàng G2, 10 = 6+4 đột biến G3, 40 = 10×4 dòng A2, 25 = 22+3 dòng A3, 32 = 29+1+2 khoá A5, `147 − 22 = 125` ở `chua_do_duoc`).
   - **Trần:** Hai dòng khai OID `ADR-0055` và `ADR-0053` qua đủ 3 phép đo trên `kho` (M2); dòng `tran_dung_som: ADR-0069` hợp lệ (trần thực dụng vòng mã = 5, lời gọi Codex mã = 5, revision đặc tả = 3; kích thước 1 tệp +151/−4 ≪ 6 tệp / +450).
   - **`pham_vi_e` & `luat_dung`:** Không thêm điểm hỏi ngoài E1–E5; không chạm E4/E5; #2065 không thuộc Mission có `plan_hash` đã duyệt và cổng `cap_lease`/`tu_merge` chưa kích hoạt nên E2 cho duyệt băm, cấp lease, duyệt merge là đúng.
   - ***Việc của Executor*:** P0 đầy đủ (`agy_route.py exec`, `ruff --version` khớp CI, 4 trường danh tính đối chiếu lease, bác `khai_bao_cli`); bước 3 giao phiên điều phối chạy A1–A6 ngoài hộp cát của `agy` trên cùng máy không trái `PROTOCOL_DA_PHIEN.md` §2/§7/§8.1.
   - **Diff r1→r2:** Mọi thay đổi kỹ thuật lớn đều khai trong `thay_doi_so_voi_r1`, trừ hai điểm nhỏ cùng lỗi diễn đạt bảng ở `hinh_dang_ke_thua` ghi tại **`F06` (P3)**.

---

## Finding

### F02 · `acceptance-observation` · **P2** *(mang sang từ lượt 1 — `VÁ HỜ`; lớp kế thừa từ `-7`: lần tính 3 → **4**, cần mục sổ `xet_lai_cach_lam` mới neo `dac_ta` lượt 2)*

- **Vị trí:** `ops/specs/wp2065-r2.md` (mục `thay_doi_so_voi_r1` dòng 48; mục `muc_tieu` G2 dòng 122–125; mục `nghiem_thu` A2–A4); `ops/specs/wp2065/noi-dung-r2.patch` (`_gd_mot_hang` và `_gd_kep_mgm` tại `.claude/dev/packet_loop_test.py:21800–21836`, cộng tương tác với `_sr_kho_nho:21424–21429`); `ops/specs/wp2065/nghiem_thu.py` (dòng 31, 87–99, 105–119).
- **Nguyên nhân lớp & quét cả lớp:** Cùng lớp nguyên nhân `acceptance-observation`: cơ chế phân biệt *giàn/hạ tầng hỏng* với *chốt kẹp hỏng* ở ca canh `gd2065_kep_mgm` dựa vào phép dò chuỗi quá hẹp (`"CliSapDo" in str(v)`) và một hàng sạch duy nhất trên ca `I`, khiến nhiều sự cố giàn/hạ tầng kéo dài rơi ra ngoài lưới lọc rồi biến thành `ChotB4` (**`GIET`**). Quét toàn bộ bản vá r2 và `nghiem_thu.py` thấy đủ **hai nhóm biểu hiện cùng lớp**:
  1. **Ca canh `gd2065_kep_mgm` (`_gd_mot_hang:21811–21814`, `_gd_kep_mgm:21828–21835`) cấp `GIET` giả cho đột biến (kể cả trên `CANONICAL`) dưới 5 sự cố giàn/hạ tầng kéo dài:**
     - *(a) Lỗi OS trong chính bước kẹp (`_gd_kep`) ở các hàng `kieu != "sao"` (đường #8 của bảng sự cố):* `_gd_kep` bắt mọi `OSError` (vd `ENOSPC`/`EACCES` ở `shutil.copyfile`, `mkdtemp`) và trả `_TinDungGia("kẹp M–G–M hỏng: OSError: ...")` — **không có chuỗi `"CliSapDo"`**. Hàng `sach` không đi qua `_gd_kep` nên xanh; hàng `git_mot_lan` không kiểm chuỗi lý do bác nên nhận nhầm `("TIN_DUNG_GIA", [1])` là đạt; rồi `git_keo_dai` (`dem["trung"] == [1] != [1, 2, 3]`) và bốn hàng `that_*` lệch hai lần liên tiếp ⇒ `_gd_kep_mgm` ném `ChotB4` (**`GIET`**).
     - *(b) Ngoại lệ fixture của `sr1985_` không bọc `CliSapDo`:* `_sr_kho_nho:21424` gọi `tempfile.mkdtemp(prefix="sr-", dir=c.tmp)` **ngoài khối `try:`** (`ht_mkdtemp` của `#1985`) và `:21428` chỉ bắt `(OSError, CalledProcessError)`, không bắt `UnicodeDecodeError` (`ht_g_unicode` của `#1985`). `_chay_mot_luot` gói chúng thành `_TinDungGia("OSError: ...")` / `_TinDungGia("UnicodeDecodeError: ...")` — **không có `"CliSapDo"`** ⇒ khi xảy ra trên `N2`/`G`/`D`/`K` (hoặc sau khi `sach` đã qua), lệch hai lần ⇒ **`GIET`**.
     - *(c) `BoQua` mang nguyên nhân `OSError` (`BO_QUA`):* `_gd_mot_hang` không kiểm `isinstance(v, BoQua)` (không có `"CliSapDo"`), nên `BO_QUA` kéo dài trên `N2`/`G`/`D`/`K` lệch hai lần ⇒ **`GIET`**.
     - *(d) Sự cố kéo dài trên các đường mà `sach` (`I`) không chạy tới (`N2` `G._chay`, `D`/`K` CLI con hoặc `cmt.json`, `G` `goi_d4`):* Hàng `sach` chỉ chạy `I` (`sr1985_tiem_loi_git`). Khi một sự cố kéo dài đánh vào `N2` (đường #2: `EMFILE` ở `G._chay` trên `khac.md`) hoặc `K` (đường #5: `EIO` đọc `cmt.json`), `sach` vẫn xanh; `that_n2`/`that_n1` nhận `_TinDungGia("bản gốc cũng đỏ: ...")` (không có `"CliSapDo"`) hai lần liên tiếp ⇒ **`GIET`**.
  2. **Biểu hiện phụ cùng lớp ở `nghiem_thu.py`:**
     - `dot_bien(k, n)` (dòng 90–98) không kiểm `0 <= k < n` hay `moi[k::n]` khác rỗng trước khi tự chèn `gd2065_sp_i`, nên mảnh rỗng `dot_bien 10 12` vẫn chạy 1 đột biến và có thể trả `rc=0`; tương tự `bien 4 4` (lệch chỉ số 1-based) bỏ qua phần tử 0 `A02` mà vẫn trả `rc=0`; `duong --co-la` im lặng coi là `nen=False` và lệnh con gõ sai rơi vào nhánh `else:` chạy `bien`.
     - `cham()` (dòng 31) chỉ gắn nhãn `HONG` bằng `"CliSapDo" in v`, nên ngoại lệ fixture không mang chữ `"CliSapDo"` (như `OSError` ở `_sr_kho_nho:21424` hay `UnicodeDecodeError`) bị gắn nhãn `LECH` thay vì `HONG` (tuy vẫn trả `rc=1`, không in `ok`).
- **Hậu quả cụ thể:** Trong cổng bắt buộc `full_mutant_audit` (`ci-dot-bien-du.yml`, chạy `packet_loop_test_manh.py --dot-bien j/M` với **lượt nền rỗng `manh = []`**) hoặc khi sự cố hạ tầng khởi phát giữa vòng đột biến của `main()`, bất kỳ sự cố nào trong 5 trường hợp trên đều biến `gd2065_kep_mgm` thành **`GIET`** và cấp tín dụng **`ok`** (`rc=0`) cho đột biến `gd2065_t_*` — ngay cả khi hàng canh thật sự của đột biến ấy đã bị xoá sạch và đối chứng khác họ (`DOI_CHUNG_DOCTRINE`, không dùng git/kẹp) vẫn xanh.
- **Cách tái hiện chạy được (đã chạy tại M11 và M12 trong `rv2`, `rc=0`):**
  1. Trên bản sao `cay-H2\.claude\dev\packet_loop_test.py` trong `rv2` (bỏ 5 hàng đụng `git push` để tránh rào cản sandbox; nền sạch trả `SONG None`), chạy `T.chay_suite(T.CANONICAL, tmp, {"gd2065_kep_mgm"})["gd2065_kep_mgm"]`:
     - `B1a` (tiêm `OSError(28, "No space left on device")` vào `shutil.copyfile` khi đích nằm trong `kg-`/`km-`) ⇒ **`GIET`** (`ChotB4: ('gd2065_kep_mgm', 'gd kẹp lệch: git_keo_dai: đòi TIN_DUNG_GIA/[1, 2, 3], được TIN_DUNG_GIA/[1] — kẹp M–G–M hỏng: OSError: [Errno 28] ...')`).
     - `B1b` (tiêm `OSError(28)` vào `tempfile.mkdtemp(prefix="sr-")` cho `N2`) ⇒ **`GIET`** (`ChotB4: ... bo_thu_mot_lan ... OSError: [Errno 28] ...`).
     - `B1c` (tiêm `UnicodeDecodeError` vào `_g` cho `N2`) ⇒ **`GIET`** (`ChotB4: ... UnicodeDecodeError ...`).
     - `B1d` (tiêm `BoQua("os_err") from OSError(24, "EMFILE")` cho `N2`) ⇒ **`GIET`** (`ChotB4: ... được BO_QUA/[] ...`).
     - `B1e` (tiêm `OSError(24, "EMFILE")` vào `G._chay` cho `khac.md` ở `N2`) ⇒ **`GIET`** (`ChotB4: ... that_n2: đòi GIET/[], được TIN_DUNG_GIA/[] — bản gốc cũng đỏ: ...`).
  2. `B1f` (M12 — chứng minh cấp điểm giả ở chế độ nền rỗng `--dot-bien`): xoá cả hai hàng `git_keo_dai` và `doc_tep_keo_dai` khỏi `_gd_kep_mgm` (đã đo tại M8 rằng không có sự cố thì `gd2065_t_bo_goc` `VẪN XANH`), tiêm `OSError(28)` vào `shutil.copyfile` trong `kg-`/`km-` của đột biến `gd2065_t_bo_goc`, rồi chạy `M.chay(T, [], lambda ds: {"gd2065_t_bo_goc", "gd2065_sp_i"})` ⇒ in **`ok gd2065_t_bo_goc → giết 1 ca đích · 3 đối chứng khác họ còn sống`**, **`TỔNG: ĐẠT`**, **`rc=0`**.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `_gd_mot_hang` và `_gd_kep_mgm` trong `.claude/dev/packet_loop_test.py` (tức `noi-dung-r3.patch`), `ops/specs/wp2065/nghiem_thu.py`, và mô tả G2 / A1–A4 trong `ops/specs/wp2065-r3.md`.
  - *Vá thế nào:*
    1) Trong `_gd_mot_hang`:
       - Nếu `"CliSapDo" in str(v)` hoặc `isinstance(v, BoQua)` ⇒ `raise CliSapDo(...)`.
       - Nếu `_phan_loai_giet(v) == "TIN_DUNG_GIA"` mà `str(v)` không mở đầu bằng tập lý do hợp lệ của chính chốt (`("sản phẩm nguyên vẹn", "bản gốc cũng đỏ", "đỏ không lặp lại", "BỎ QUA ")`, cộng `"kẹp M–G–M hỏng: "` **chỉ khi `kieu == "sao"`**) ⇒ `raise CliSapDo(...)` (chặn trọn `B1a`, `B1b`, `B1c`, `B1f` bằng danh sách cho phép thay vì tìm chuỗi `"CliSapDo"`).
       - Với các hàng `doi == "TIN_DUNG_GIA"`, đòi thêm chuỗi lý do khớp đúng vế đã bác (như `nghiem_thu.py duong` đang làm) để `kẹp M–G–M hỏng` không vượt qua nhầm ở `git_mot_lan`.
    2) Trong `_gd_kep_mgm`: khi một hàng lệch (`x is not None`), ngoài việc chạy lại `_gd_mot_hang(c, goc, *hang)`, chạy thêm một lượt sạch `_chay_mot_luot(CANONICAL, Path(tempfile.mkdtemp(prefix="g-", dir=c.tmp)), {hang[2]})[hang[2]]` trên chính ca `hang[2]`; nếu bản gốc không xanh (`is not None`) ⇒ `raise CliSapDo(...)`. Chỉ tốn thêm chi phí trên nhánh lệch (0 ms trên đường xanh), và chặn trọn `B1e` trên mọi ca `N2`, `G`, `D`, `K`, `I` mà vẫn giết trọn 6 đột biến `gd2065_t_*`.
    3) Trong `nghiem_thu.py`: kiểm `0 <= k < n` và `moi[k::n]` khác rỗng ở `dot_bien` / `bien`, bác lệnh con hoặc cờ lạ (`rc != 0`), và dùng cùng quy tắc danh sách cho phép tiền tố chốt ở `cham()` để phân loại `HONG` cho ngoại lệ fixture không có chuỗi `"CliSapDo"`.
  - *Ca test khoá nó:* Chạy lại 6 phản chứng `B1a`–`B1f`: cả `B1a`–`B1e` trên `CANONICAL` phải trả `TIN_DUNG_GIA` (`CliSapDo`), `B1f` ở chế độ nền rỗng phải báo `ĐỎ ... chỉ chết vì CLI SẬP ⇒ TÍN DỤNG GIẢ` (`rc=1`), còn đủ 6 đột biến `gd2065_t_*` khi giàn lành vẫn `ok` (và xoá `git_keo_dai` + `doc_tep_keo_dai` vẫn làm `gd2065_t_bo_goc` sống).
  - *Bản vá này có thể đẻ ra gì:* Đổi `"kẹp M–G–M hỏng: "` ở hàng `kieu != "sao"` thành `CliSapDo` nghĩa là nếu sau này có lỗi lập trình (vd `NameError`) trong thân `try:` của `_gd_kep`, `gd2065_kep_mgm` sẽ ra `CliSapDo` (`TIN_DUNG_GIA`) thay vì `GIET` — lượt nền vẫn ĐỎ (`rc=1`) đúng tinh thần Q8 (không cấp điểm đột biến từ crash), nhưng nên giữ nguyên nhánh `kieu == "sao"` để `gd2065_t_kep_hong_van_giet` tiếp tục bị hàng `kep_hong` giết. Cập nhật lại `patch-id`, `numstat` và SHA-256 ở A1.

---

### F06 · `spec-change-tracking-precision` · **P3**

- **Vị trí:** `ops/specs/wp2065-r2.md` (mục `hinh_dang_ke_thua` dòng 239–240; mục `thay_doi_so_voi_r1` dòng 40–52; mục `do_nen` dòng 69 so với bảng `nghiem_thu` A2).
- **Vấn đề (quét cả lớp độ khớp giữa câu chữ thay đổi/kế thừa của đặc tả r2 với diff r1→r2):**
  1. Trong `hinh_dang_ke_thua`, sau khi chèn thêm bảng thứ hai (*Đếm ở packet này*, chứa 4 lớp mới ở lần tính 1), câu cũ ở cuối mục *"Mỗi lần một lớp **trong bảng** xuất hiện ở packet này cần một mục sổ `xet_lai_cach_lam` mới; lần thứ ba ở đây là dừng cứng"* trở nên mơ hồ — nó chỉ đúng với bảng thứ nhất (6 lớp kế thừa vào ở lần tính 2), không đúng với 4 lớp mới ở bảng thứ hai.
  2. Mục `thay_doi_so_voi_r1` không nêu hai thay đổi có thật trong diff r1→r2: (a) bỏ dòng `2b` (`BoQua` kèm `OSError` ⇒ `BO_QUA`) khỏi A2 (trong khi `do_nen` dòng 69 vẫn viết *"giữ nguyên"* mà không còn dòng nào trong A2 hay G2 đo lại nó); (b) thay mã nợ `WP2065-CA-KHAC-CHUA-KEP` bằng `Issue #2176 theo dõi` ở `ngoai_pham_vi`.
- **Gợi ý cách vá (4 phần theo PROTOCOL §7):**
  - *Vá ở đâu:* `ops/specs/wp2065-r3.md` (mục `hinh_dang_ke_thua`, `thay_doi_so_voi_r1`, và tuỳ chọn A2/`nghiem_thu.py`).
  - *Vá thế nào:* Sửa câu cuối `hinh_dang_ke_thua` thành *"Mỗi lần một lớp trong **bảng kế thừa trên** xuất hiện ở packet này..."* (và cập nhật bảng *Đếm ở packet này* thêm cột `dac_ta` 2); liệt kê đủ thay đổi của r2/r3 trong bảng thay đổi giữa các revision, đồng thời hoặc bổ sung lại 1 dòng kiểm `BoQua` kèm `OSError` (`BO_QUA`) vào `nghiem_thu.py duong` hoặc ghi rõ nó không nằm trong A2.
  - *Ca test khoá nó:* Đọc `diff -u` giữa r2 và r3, đối chiếu từng hunk thay đổi với bảng thay đổi và đếm lại số lần xuất hiện lớp khớp `dac_ta-1.json` + `dac_ta-2.json`.
  - *Bản vá này có thể đẻ ra gì:* Nếu thêm dòng `2b` trở lại `nghiem_thu.py duong`, số dòng `KH` của A2 đổi (40 → 41) và SHA-256 `nghiem_thu.py` đổi — cần đồng bộ bảng A2 và bảng SHA-256.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

### Các lớp của lượt này (khớp `dac_ta-2.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2065`) | Nguồn, cách vá chung & phép kiểm đóng lớp |
|---|---|---|---:|---:|---|
| `mgm-signature-instability` | `[]` | `dong` | `null` | 1 (không tăng) | Đã đóng ở r2 (bỏ phép so dấu hiệu); đã tự đo `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` đều trả `GIET` khi khác ngày/OID/đường dẫn (M4, M6) |
| `acceptance-observation` | `["F02"]` | `mo` | `P2` | **4** (2 kế thừa + `dac_ta` 1 + `dac_ta` 2) | `_gd_mot_hang` (danh sách cho phép tiền tố chốt thay vì tìm `"CliSapDo"`, nâng `BoQua` và lỗi ngoài tập thành `CliSapDo`, kiểm lý do bác); `_gd_kep_mgm` (khi lệch kiểm thêm `_chay_mot_luot(CANONICAL)` trên đúng ca `hang[2]`); `nghiem_thu.py` (kiểm `0 <= k < n`, mảnh rỗng, cờ/lệnh lạ, `HONG` không chỉ theo chữ `"CliSapDo"`). Đóng bằng chạy lại `B1a`–`B1f` đều không cấp `GIET`/`ok` + 6 đột biến `gd2065_t_*` vẫn bị giết. **Cần mục sổ `xet_lai_cach_lam` mới neo `dac_ta` 2** |
| `mgm-fault-model-contract` | `[]` | `dong` | `null` | 1 (không tăng) | Đã đóng ở r2 (`chay_suite` chặn `BoQua` lượt 1, *Điều được hứa* thu hẹp `sr1985_` + **ở mọi lần gọi**, L1 phủ hai sự cố khác nhau & tranh chấp chập chờn); đã tự đo `BoQua(1,3)` dừng ở `[1]` và `BoQua(OSError)` giữ `BO_QUA` (M5, M6) |
| `windows-executor-portability` | `[]` | `dong` | `null` | 1 (không tăng) | Đã đóng ở r2 (A6 dùng `python -m ruff` + kiểm ở P0, A3/A4 cho chạy lần lượt, P0 đủ 4 trường + bác `khai_bao_cli`, bước 3 chạy ngoài hộp cát `agy`); đã đối chiếu diff và `ci.yml` (M13) |
| `spec-patch-docstring-drift` | `[]` | `dong` | `null` | 1 (không tăng) | Đã đóng ở r2 (docstring `_sr_cham_ha_tang` khớp `_chay_mot_luot`, A1 khớp `patch-id` và `numstat`, M1–M2) |
| `spec-change-tracking-precision` | `["F06"]` | `mo` | `P3` | 1 (mới) | Ghi rõ *"trong bảng kế thừa trên"* ở `hinh_dang_ke_thua`; khai đủ mọi thay đổi diff giữa các revision (gồm dòng `2b` và `#2176`). Đóng bằng đối chiếu `diff -u` r2→r3 |

### Trạng thái 6 lớp kế thừa từ `-7` (`hinh_dang_ke_thua`, `ADR-0069` Q3–Q4)

| `class_slug` kế thừa | Vào `wp2065` | `dac_ta` 1 | `dac_ta` 2 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---:|---|
| `acceptance-observation` | 2 | +1 (`F02`) | **+1 (`F02`)** | **4** | **Bắt buộc xét lại cách làm + ghi mục sổ `xet_lai_cach_lam` MỚI neo `dac_ta` 2** (chưa chạm lần 5 dừng cứng; r3 còn 1 lần nữa là chạm dừng cứng) |
| `review-scope-invariant` | 2 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `spec-ref-acceptance-coverage` | 2 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `baseline-population-evidence` | 2 | 0 | 0 | 2 | Mọi số đếm nền, G2, G3, A1–A5, `do2` khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 0 | 2 | Khai `windows: required`, A8 neo M3 (a)–(c) và M9; tách rõ NT Windows không thay A8 |
| `spec-ref-source-semantics` | 2 | 0 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| S1 | Tái kiểm 3 đột biến `F01` và hệ quả bỏ phép so dấu hiệu đỏ so với *Điều được hứa*, L1, L2 | Chạy `bien 0 4` (M4) và `M-PATH`, `M-SHORT-OID`, `M-UPPER-OID` với `GIT_*_DATE` khác nhau mỗi lượt (M6); chứng minh lại logic tuần tự M1–G–M2 và rà văn bản *Điều được hứa* / L1 / L2 | **Đạt (`F01` `ĐÃ VÁ THẬT`, 0 finding mới):** 3/3 trả `GIET` khi M1 ≠ M2; bỏ so dấu hiệu không mở lỗ trái *Điều được hứa*; L1 đã khai đủ hai sự cố khác nhau & tranh chấp chập chờn `p²(1−p) ≤ 14,8%` |
| S2 | Tái kiểm `BoQua` lượt 1 & 3, `BoQua(OSError)` và ranh giới phân loại `sr1985_`/`gd2065_` | Rà `_chay_mot_luot`, `chay_suite`, `_gd_kep`; chạy `BoQua(1,3)` và `BoQua(OSError)` trên `N2`/`I` (M5, M6) | **Đạt (`F03` `ĐÃ VÁ THẬT`):** `BoQua(1,3)` dừng ngay lượt 1 (`TIN_DUNG_GIA`, `trung=[1]`); `BoQua(OSError)` giữ nguyên `BO_QUA`; `gd2065_` vào nhóm `ChotB4` |
| S3 | Tái kiểm hai phản chứng `F02` lượt 1 (xoá `git_keo_dai`+`doc_tep_keo_dai`; phá ruột `_gd_kep`) | Chạy `M.chay` trên bản xoá 2 hàng canh (M7, M8) và `nghiem_thu.py duong` trên 2 kiểu phá ruột `_gd_kep` (M9a, M9b) | **Hai phản chứng cũ đều đã đỏ (`rc=1`):** M7 trả `TÍN DỤNG GIẢ`, M8 làm `gd2065_t_bo_goc` `VẪN XANH`, M9a/M9b trả 9/9 `LECH` + `rc=1` |
| S4 | Săn chỗ ca canh `gd2065_kep_mgm` cấp điểm đột biến vì giàn/hạ tầng hỏng (không mang chữ `"CliSapDo"`) | Đọc kỹ `_gd_mot_hang`, `_gd_kep_mgm`, `_sr_kho_nho`, `_gd_kep`; chạy 5 phản chứng kéo dài `B1a`–`B1e` trên `CANONICAL` (M11) và `B1f` ở chế độ nền rỗng `--dot-bien` khi xoá 2 hàng canh (M12) | **Bắt được `F02` (`VÁ HỜ`, P2):** 5/5 sự cố giàn/hạ tầng kéo dài biến `gd2065_kep_mgm` thành `GIET` (`ChotB4`) trên `CANONICAL`; `B1f` in `ok gd2065_t_bo_goc`, `TỔNG: ĐẠT`, `rc=0` dù đã xoá sạch hàng canh |
| S5 | Săn chỗ `nghiem_thu.py` in `ok` hoặc trả `rc=0` không đo gì / rò `CliSapDo` | Rà toàn bộ 119 dòng `nghiem_thu.py` và 58 dòng `tiem_nen.py`; chạy `bien 0 4` (M4), `duong` (M5), `duong --nen` (M10); kiểm biên tham số `k, n` và cờ/lệnh con | Mọi ca `CliSapDo` đều ra `HONG` + `rc=1`; không thấy false-`ok` trên đầu vào hợp lệ; **bắt biểu hiện phụ của `F02`** về thiếu kiểm `0 <= k < n`, mảnh rỗng `dot_bien`, cờ/lệnh lạ và `cham()` chỉ dò chuỗi `"CliSapDo"` |
| S6 | Chạy thực tế trên Windows và đối chiếu `GOC\do2` | Chạy tuần tự `bien 0 4` (M4), `duong` (M5), `duong --nen` (M10), A5 phần đo được (M6); đối chiếu với `do2\chay.ps1`, `kq.txt`, `*.log` | Phần đo được trong sandbox khớp 100% với `do2`; các tệp bản vá/script của `do2` khớp từng dòng với `kho`; phần `git push` ghi rõ `KHÔNG ĐO ĐƯỢC` thay vì mượn số của `do2` |
| S7 | Kiểm số đếm, A1–A8, trần (`ADR-0053`/`0055`/`0069`), `pham_vi_e` (`ADR-0067`), `Việc của Executor`, Ruff & `F04`/`F05` | Đo M1–M3, M13; đọc `ci.yml`, `ADR-0053`/`0055`/`0060`/`0067`/`0068`/`0069`/`0072` và `PROTOCOL_DA_PHIEN.md` | **Đạt (`F04` & `F05` `ĐÃ VÁ THẬT`):** Mọi số đếm, `patch-id`, `numstat`, 3 phép đo OID, classifier `sensitive`, `pham_vi_e`, P0 và thứ tự `ADR-0072` đều khớp |
| S8 | So `diff -u` toàn văn r1 vs r2 và đối chiếu `thay_doi_so_voi_r1` cùng `hinh_dang_ke_thua` | Chạy `difflib.unified_diff` trên `wp2065-r1.md` vs `wp2065-r2.md` và `noi-dung-r1.patch` vs `noi-dung-r2.patch` | **Bắt được `F06` (P3):** Câu *"trong bảng"* cuối `hinh_dang_ke_thua` mơ hồ sau khi chèn bảng thứ hai; `thay_doi_so_voi_r1` bỏ sót việc gỡ dòng `2b` (`BoQua(OSError)`) khỏi A2 và đổi `WP2065-CA-KHAC-CHUA-KEP` → `#2176` |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của `wp2065` sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib`;
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.**

Hệ quả cho PR mã tương lai: bắt buộc chạy trên máy Windows của chủ kho qua Desktop Commander theo `ADR-0057`/`0058`/`0059` (đưa ứng viên bằng git bundle theo **M4**, cộng thêm vào Windows CI, không thay), đạt đủ **M3 (a)–(c)** (cặp nền B và ứng viên H cùng máy trong cùng một lệnh, trọn tập test bắt buộc không `skipped`/`not_run`, tập đỏ H ⊆ tập đỏ B, ca đỏ trong write set do chủ kho quyết). Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` là bắt buộc** (K7). Phép đo `nghiem_thu.py` ngoài hộp cát của người soạn (`GOC\do2`) và các phép đo trong sandbox ở lượt review này đều **không** thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` trong sandbox AppContainer Windows:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, 2/7 hàng `bien 0 4` (`D07`, `D13`), 20/40 hàng `duong`, 5/10 hàng `duong --nen`, và 5/14 hàng của `gd2065_kep_mgm` (`git_con_mot_lan`, `doc_tep_mot_lan`, `doc_tep_keo_dai`, `that_g`, `that_n1`) — tất cả bị chặn ở `git push` cục bộ (`rc=128`) trong sandbox này và đã ghi `KHÔNG ĐO ĐƯỢC` cho hành vi thật.
- **Bare Ruff lint (A6):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python cục bộ chưa cài `ruff` (`No module named ruff`, `shutil.which('ruff')=None`).
- **Ba mảnh `bien` còn lại (`1 4`, `2 4`, `3 4`), trọn 10 đột biến `dot_bien`, và 28/29 ca `sr1985_` lẻ ở A5:** `not_run` trong lượt review này (đã chạy đại diện theo yêu cầu `bien 0 4`, trọn `duong`, trọn `duong --nen`, 3/3 `M-*`, `gd2065_kep_mgm`, `sr1985_cham_ha_tang`, 2 ca `moc_`, và các phản chứng `gd2065_t_bo_goc`/`gd2065_sp_i`).
- **A7, A8 và P0 thực thi trên máy Executor:** 16 mảnh `packet_loop_test_manh.py --manh`/`--gom`, `tl.py --selftest`, lượt Windows M3 (a)–(c) ngoài sandbox, `full_mutant_audit` (M9), và gọi thật `launcher.py run ... agy_route.py exec` — chưa chạy (thuộc giai đoạn thi công/sau approve).
- **Trạng thái trực tuyến trên GitHub (không gọi mạng):** chưa kiểm trực tuyến sự tồn tại và hợp lệ Q6 của mục sổ `xet_lai_cach_lam` neo `dac_ta` lượt 1 trên Issue #2065, Issue #2176 và trạng thái CI `c2bd2a89`.

KET_LUAN: changes_requested

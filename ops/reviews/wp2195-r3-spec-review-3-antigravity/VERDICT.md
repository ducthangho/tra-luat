# Review đặc tả lượt 3 · `wp2195` r3 · #2195

**`approve`** · 0 P0, 0 P1, 0 P2 mở · 1 P3 mới (`F06`, diễn đạt cơ chế đọc miễn của cổng `kiem-merge`/`kiem-dong-wp` và mục `chua_do_duoc`; không chặn `approve` theo `ADR-0060` M1 và `ADR-0069` Q5).

Bản sửa `wp2195` r3 (`ops/specs/wp2195-r3.md` SHA-256 `40726daa...0d33` trên `GOC\kho` `7f15a069...8ecf`, bản vá `noi-dung-r3.patch` áp trên `cay-H4` `93db604e` có `patch-id` `6655eca3...9cd2`, `+282/−7`) đã **đóng thật** cả hai finding còn mở từ lượt 2:
- **`F02` (`guard-clamp-test-coverage`, P2 — `ĐÃ VÁ THẬT`):** `cham2181_khoa` nâng từ 6 lên **14 hàm khoá** (đủ cả 7 hàm của chốt kẹp, `_co_sap_do`, `_gd_tiem`, hai ca canh `_gd_kep_mgm`, `_gd_kep_canh` cùng `_phan_loai_giet`, `cham_dot_bien`, `_legacy_main`), không có gán lại (`gan=[]`), 0/2435 đột biến đưa `cham2181_khoa` vào `doi_chung` và 0 mỏ neo hỏng. Ca `gd2065_kep_canh` mở rộng lên 8 kết cục (`chot_sap` = chốt bọc `CliSapDo`), tiêm lỗi `mkdtemp`/`copyfile` trước G và trước M2, kiểm khuôn đường dẫn & tệp chép cùng độ dài, bản sao nguyên vẹn khác đường dẫn, nơi nạp bộ gốc `HERE`, và chạy chung toàn bộ tên ca đăng ký của hai nhóm; thêm 2 đột biến khoá `gd2065_t_canh_ban_sp_khong_chep` và `gd2065_t_canh_ban_test_nuot_loi`. Tái chạy toàn bộ **25 biến thể** (`S1`–`S7` và `N1`–`N14`, gồm cả 5 phép cấp `GIET` giả lượt 2 là `N1`, `N2`, `N3`, `N4`, `N9`): **25/25** làm `cham2181_khoa` đỏ (`GIET`), **23/25** làm `gd2065_kep_canh` đỏ (duy nhất `N6b` tương đương đại số trên 4 kiểu trả về của `_chay_mot_luot` và `N7a` đổi phân loại lượt G không thể sinh `GIET` giả giữ `SONG` trên `gd2065_kep_canh`, và cả hai đều bị `cham2181_khoa` bắt đỏ).
- **`F05` (`spec-change-tracking-precision`, P3 — `ĐÃ VÁ THẬT`):** sửa câu về `duong` tại hàng `F01` mục `thay_doi_so_voi_r1` khớp đúng diff thực tế (`bien` giữ nguyên byte, `duong` đổi 2 dòng cho `--nen` theo `#2181`); diff r2–r3 của bản vá và `r3/nghiem_thu.py` khớp hoàn toàn khai báo tại `thay_doi_so_voi_r2`.
- **Ghi nhận 1 finding P3 mới (`F06`, `spec-waiver-gate-mechanism`):** đặc tả ghi trung thực nguyên văn lời miễn của chủ kho, giữ đúng phân loại `ADR-0060` M3 = `required` / M9 khớp và khai rõ r3 chưa đo Windows; tuy nhiên câu *"Lease và bản ghi hoàn tất chép lại lời này, để cổng `kiem-merge` không bị đọc thành đã chạy"* (mục `nghiem_thu`, dòng 225–226) diễn đạt lệch cơ chế đọc miễn thực tế của `packet_loop.py` (`kiem-merge` K6/K7 và `kiem-dong-wp` D2 đọc miễn từ `--chu-kho-comment` theo `ADR-0060` *Quyền miễn của chủ kho*, không đọc từ lease hay M8), và mục `chua_do_duoc` dòng 305 chưa liệt kê `CI hậu merge` cùng lượt local 16 mảnh / `tl.py --selftest` được miễn theo *"chỉ chạy test tập trung"*.

---

## Đối tượng, danh tính và phạm vi

- **Áp luật:** `ADR-0060` (M1–M3, M5–M9, M12, *Quyền miễn của chủ kho*), `ADR-0068` (INV-12 review theo lớp), `ADR-0069` (Q1–Q6), `ADR-0072` (Q1–Q4), `ADR-0067` (E1–E5), `ADR-0053`, `ADR-0055`, `docs/PROTOCOL_DA_PHIEN.md`.
- **Kho đọc `GOC\kho` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\kho`):**
  - Exact HEAD SHA: `7f15a069c505fd0480e16d8c496abe7e18268ecf` (khớp yêu cầu).
  - Exact tree hash: `001eea7607ccf6052f57af90c733b7209bba9c1e`.
  - Worktree: sạch trước và sau phiên (`git status --short --ignored` rỗng; `is-shallow=false`).
- **Đặc tả:** `ops/specs/wp2195-r3.md`, SHA-256 `40726daab4f25819e21cfe6cd3500f850cc32873bdf2c360d44b1aa1ba740d33` (khớp yêu cầu, `28506` byte).
- **Ba tệp kèm trong `kho\ops\specs\wp2195\`** (khớp SHA-256 bảng đặc tả):
  - `noi-dung-r3.patch`: `1a59e19e6b9b70a5efde1139271e9b6813eb1cc7078976f642e0fa049a53aeb3` (`26159` byte)
  - `r3/nghiem_thu.py`: `9746ce88bd8800252d60accac8a4ee9bd5d70137523fd290666563247632b1de` (`8832` byte)
  - `r3/tiem_nen.py`: `b1ecc3e9c61c7e18370687394abc0c2508bd40a8206120f99e9f244877db1ab6` (`2906` byte, trùng byte với `r2/tiem_nen.py`)
- **Cây chạy `GOC\cay-H4` (`F:\tl-win\session_015Gtxrc8QRTPAKLNxuzaxUG\wp2195\cay-H4`):**
  - Exact HEAD SHA: `93db604e87aa8392ebc9040f594a8249d417687a`, tree `f6fb7628d85a5519f05417dfdd670394c010e65b`, blob `packet_loop_test.py` tại HEAD: `09df15470ff56d7ff64b0bfd33b3b6d031f3e7ff`.
  - Trạng thái: bẩn duy nhất `.claude/dev/packet_loop_test.py`, diff trùng byte `noi-dung-r3.patch` (`26159` byte), `git patch-id --stable`: `6655eca33a3094992c4576f7cea4fdc49a349cd2`, `git diff --numstat`: `282` thêm / `7` xoá. Không chỉnh sửa `kho` hay `cay-H4`; chỉ ghi vào `GOC\rv3` và dọn sạch tệp tạm trước khi chốt.
- **Cây sạch `GOC\cay-B3`:** không cấp quyền truy cập trong hộp cát (`Permission denied`); mã nền `93db604e` đối chiếu trực tiếp qua `git -C cay-H4 show HEAD:...`. Commit `continuation_base` `f2745ad606ee57d4f5b1373d442837b263d1bc08` không có trong clone cục bộ (`git cat-file -t` trả `128`), nên việc đối chiếu blob của nó với `93db604e` là `KHÔNG ĐO ĐƯỢC` offline.
- **Đối chiếu `GOC\do3`:** chứa log Windows của **r2** (`patch-id dd36f50f...245a`, `do3\kq2.txt` chạy `07:22:18Z`–`09:02:22Z`, tổng `5998s ≈ 100 phút`, đủ `nen 11/11`, `ca 40/40`, `dotbien0..3` 15/15, `duong 44/44`, `bien 25/25`, toàn bộ `.err` 0 byte), **không phải** của r3; đặc tả r3 ghi trung thực rằng r3 chưa đo Windows và chỉ dẫn kết quả r2 như bối cảnh.
- **Reviewer (model đã chạy):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - Model (tên đọc được): Gemini thế hệ mới (cấu hình suy luận rất cao trong phiên chạy; tự khai theo cấu hình phiên, chưa có biên nhận máy đo độc lập cho model ID phục vụ — yếu hơn `do_may` theo `PROTOCOL §8` / `ADR-0065`).
- **Môi trường đo:** `Windows-11-10.0.26300-SP0 AMD64`, Python `3.12.10` (`MSC v.1943 64 bit AMD64`), Git `2.56.0.windows.4`, `LongPathsEnabled = 0`. Ghi nhận quan trọng về đĩa: ổ `C:` trên máy chạy chỉ còn **`55,6 MB` trống** (`55615488` byte), trong khi một lượt `gd2065_kep_canh` ghi **`168,8 MB`** (`683` thư mục con từ ~330 bản sao `packet_loop.py` `545,6 KB`), nên lượt đo đầu dùng `TEMP` mặc định trên `C:` đụng `WinError 112` / `Errno 28` (`No space left on device`); các phép đo sau chuyển `TEMP`/`TMP` về `rv3\tmp` trên ổ `F:` (`11,8 GB` trống, tiền tố dài 58 ký tự, vẫn dưới trần `259` của `LongPathsEnabled=0`) rồi dọn sạch trước khi chốt. Mọi lệnh chạy tuần tự từng lệnh một trong hộp cát chuẩn (không gọi mạng, không bypass sandbox, không gọi `agy`/`codex`, không dừng tiến trình ngoài, không đụng `KHOA.txt`).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC

Đối chiếu từng finding của lượt 2 (`ops/reviews/wp2195-r2-spec-review-2-antigravity/VERDICT.md`, `ops/specs/wp2195/review/verdict_lop/dac_ta-2.json`, trên `wp2195-r2.md` SHA-256 `b67fe118...a7fe`):

| Finding lượt 2 | `class_slug` | Mức lượt 2 | Nhãn đối chiếu | Bằng chứng tự đo trên `wp2195` r3 (`7f15a069`, `cay-H4` `93db604e` + `noi-dung-r3.patch`) |
|---|---|---:|---|---|
| **F02** | `guard-clamp-test-coverage` | P2 | **ĐÃ VÁ THẬT** | `cham2181_khoa` khoá đủ **14 hàm** (gồm đủ 4 hàm trợ giúp bị bỏ sót ở r2 là `_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `_gd_doi`, cộng `_co_sap_do`, `_gd_tiem`, `_gd_kep_mgm`, `_gd_kep_canh`), khớp 14/14 băm SHA-256 và `gan=[]` (M1, M2). Ca `gd2065_kep_canh` mở rộng phủ trọn các điểm mù lượt 2 (8 kết cục kèm `chot_sap`, `mkdtemp`/`copyfile` trước G và trước M2, kiểm khuôn đường dẫn cùng độ dài và tệp `["packet_loop.py", "phu.py"]`, bản sao nguyên vẹn khác đường dẫn, kiểm `Path(o.__file__) == goc` khi đổi `__file__`, chạy chung mọi tên ca đăng ký hai nhóm); 2 đột biến mới (`gd2065_t_canh_ban_sp_khong_chep` 64 lệch, `gd2065_t_canh_ban_test_nuot_loi` 8 lệch) chết đúng lý do (M3, M5). Chạy lại đủ **25 biến thể `S1`–`S7` và `N1`–`N14`** (bảng dưới, M4): **25/25** làm `cham2181_khoa` đỏ (`GIET`), **23/25** làm `gd2065_kep_canh` đỏ — toàn bộ 5 phép cấp `GIET` giả của r2 (`N1`, `N2`, `N3`, `N4`, `N9`) đều đỏ ở **cả hai** ca; chỉ `N6b` và `N7a` giữ `SONG` trên `gd2065_kep_canh` (không cấp `GIET` giả) và đều bị `cham2181_khoa` bắt đỏ. |
| **F05** | `spec-change-tracking-precision` | P3 | **ĐÃ VÁ THẬT** | `wp2195-r3.md` hàng `F01` mục `thay_doi_so_voi_r1` (dòng 62) đã sửa thành *"`bien` giữ nguyên byte như r1; `duong` đổi hai dòng cho `--nen` theo #2181 (dưới bảng); `dot_bien` đổi số đột biến"*, khớp diff thực tế r1–r2. Đồng thời diff r2–r3 của `noi-dung-r3.patch`, `r3/nghiem_thu.py` (chỉ đổi 2 số `15`→`17`) và `r3/tiem_nen.py` (trùng byte) khớp hoàn toàn khai báo ở `thay_doi_so_voi_r2` (M1). |

### Bảng tái đo `S1`–`S7` (lượt 1) và `N1`–`N14` (lượt 2) trên cây `r3` (`cay-H4`, M4)

| Mã | Phép phá chốt kẹp | `gd2065_kep_canh` | `cham2181_khoa` | Ghi chú bằng chứng tự đo |
|---|---|---|---|---|
| `S1` | `_gd_kep`: bỏ kiểm nguyên vẹn (`if False:`) | **ĐỎ (`GIET`, 1 lệch)** | **ĐỎ (`GIET`)** | `sr1985_thu` nguyên vẹn không bị chặn |
| `S2` | `chay_suite`: `kẹp giàn hỏng` trả `str` | **ĐỎ (`GIET`, 7 lệch)** | **ĐỎ (`GIET`)** | 7 loại ngoại lệ nạp thành `GIET` |
| `S3` | `chay_suite`: thu hẹp `except OSError` + `except Exception: pass` | **ĐỎ (`GIET`, 6 lệch)** | **ĐỎ (`GIET`)** | 6 ngoại lệ ngoài `OSError` lọt |
| `S4a` | `_gd_ban_test`: bỏ `_gd_doi(...)` | **ĐỎ (`GIET`, 6 lệch)** | **ĐỎ (`GIET`)** | `ten_khac` ở M2 lọt qua biên module |
| `S4b` | `chay_suite`: bỏ `_gd_doi(kq, ...)` | **ĐỎ (`GIET`, 81 lệch)** | **ĐỎ (`GIET`)** | `_TinDungGia` của `o` thành `GIET` |
| `S5` | `_gd_kep`: bỏ vế M2 (`if False:`) | **ĐỎ (`GIET`, 8 lệch)** | **ĐỎ (`GIET`)** | Hạ M–G–M xuống M–G bị bắt |
| `S6` | Tự chấm chính mình (`_gd_kep` thay `o._gd_kep`) | **ĐỎ (`GIET`, 82 lệch)** | **ĐỎ (`GIET`)** | `_gd_kep` bị đầu độc tạm trong `chay_thu` bắt ngay |
| `S7` | `_gd_ban_test`: luôn chạy `la_goc=False` | **ĐỎ (71 lệch → kẹp ngoài hạ `TIN_DUNG_GIA` an toàn)** | **ĐỎ (`GIET`)** | M1 đỏ 71 chỗ, kẹp ngoài hạ `TIN_DUNG_GIA` (không cấp điểm giả); `cham2181_khoa` giết trực tiếp |
| `N1` | `_gd_ban_test`: nuốt `Exception` trả `None` / `"ChotB4: fake"` | **ĐỎ (`GIET`, 14 lệch)** | **ĐỎ (`GIET`)** | **Đóng lỗ hổng r2:** tiêm `mkdtemp` G & M2 bắt trọn 14 lượt |
| `N2` | `_gd_ban_test`: nuốt `OSError` trả `None` | **ĐỎ (`GIET`, 2 lệch)** | **ĐỎ (`GIET`)** | **Đóng lỗ hổng r2:** tiêm `mkdtemp OSError` G & M2 bắt đủ 2 lượt |
| `N3` | `_gd_ban_sp`: bỏ `write_bytes`, truyền thẳng `ban` | **ĐỎ (`GIET`, 64 lệch)** | **ĐỎ (`GIET`)** | **Đóng lỗ hổng r2:** chốt khuôn `(sg, sm) == (dg/name, dm/name)` bắt 64 lượt |
| `N4` | `_gd_ban_sp`: nuốt `Exception` lượt M2 trả `"ChotSr1985: fake"` | **ĐỎ (`GIET`, 7 lệch)** | **ĐỎ (`GIET`)** | **Đóng lỗ hổng r2:** tiêm `copyfile` lần 3 (M2) bắt đủ 7 ngoại lệ |
| `N5` | `_gd_kep`: đổi `read_bytes()` sang `goc == mut` | **ĐỎ (`GIET`, 1 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** `ban_sao`/`sp_sao` khác đường dẫn bắt ngay |
| `N6a` | `_gd_doi`: luôn trả `str(v)` khi `v is not None` | **ĐỎ (`GIET`, 81 lệch)** | **ĐỎ (`GIET`)** | Bắt đủ 81 tổ hợp không phải `GIET` |
| `N6b` | `_gd_doi`: đổi `phan(v) == "GIET"` thành `type(v) is str` | XANH (`SONG`) | **ĐỎ (`GIET`)** | Tương đương đại số trên 4 kiểu trả về của `_chay_mot_luot` cho 2 nhóm (không cấp `GIET` giả); bị `cham2181_khoa` bắt đỏ |
| `N6c` | `_gd_doi`: đổi `None` thành `""` | **ĐỎ (`GIET`, 9 lệch)** | **ĐỎ (`GIET`)** | Mất vế G xanh |
| `N7a` | `_gd_ban_test`: dùng `_phan_loai_giet` bộ chạy cho cả G | XANH (`SONG`) | **ĐỎ (`GIET`)** | Mọi G khác `None` vẫn bị `if g is not None:` bác (không cấp `GIET` giả, khớp ghi chú đặc tả); bị `cham2181_khoa` bắt đỏ |
| `N7b` | `_gd_ban_test`: dùng `o._phan_loai_giet` cho cả M2 | **ĐỎ (`GIET`, 6 lệch)** | **ĐỎ (`GIET`)** | `_TinDungGia` của bộ chạy sai lớp nên thành `GIET` ở M2 |
| `N8` | `_chay_mot_luot`: bỏ `not _co_sap_do` riêng `gd2065_` | **ĐỎ (`GIET`, 2 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** kết cục mới `chot_sap` bắt ngay |
| `N9` | `_gd_nap_goc`: bỏ kẹp riêng tên `gd2065_kep_mgm` | **ĐỎ (`GIET`, 2 lệch)** | **ĐỎ (`GIET`)** | **Đóng lỗ hổng r2:** vòng chạy chung mọi tên đăng ký `gd2065_` bắt ngay |
| `N10` | `_gd_ban_test`: không dùng `TemporaryDirectory`, chạy thẳng `gettempdir()` | **ĐỎ (`GIET`, 78 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** chốt `dg != dm` và `not dg.exists()` bắt 78 lượt |
| `N11` | `_gd_ban_sp`: bỏ chép `*.py` phụ (`phu.py`) | **ĐỎ (`GIET`, 78 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** chốt `pg == pm == ["packet_loop.py", "phu.py"]` bắt 78 lượt |
| `N12` | `_gd_kep`: nuốt lỗi lượt M2 trả `v1` | **ĐỎ (`GIET`, 14 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** tiêm `mkdtemp`/`copyfile` trước M2 bắt đủ 14 lượt |
| `N13` | `chay_suite`: `return ket` sớm sau ca kẹp đầu tiên | **ĐỎ (`GIET`, 4 lệch)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** vòng chạy chung 2 ca `gd2065_` và 29 ca `sr1985_` bắt ngay |
| `N14` | `_gd_nap_goc`: nạp `Path(__file__)` thay `HERE / "packet_loop_test.py"` | **ĐỎ (`TIN_DUNG_GIA`: `FileNotFoundError`)** | **ĐỎ (`GIET`)** | **Đóng điểm mù r2:** đổi `__file__` sang `khac.py` làm `nap_that()` hỏng `FileNotFoundError` ngay lượt đầu (đỏ nền); `cham2181_khoa` giết trực tiếp |

---

## Bảng đo thực tế

Mọi lệnh Python chạy tuần tự từng lệnh một với `PYTHONPATH=cay-H4\.claude\dev`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `python -W ignore` (từ M3 trở đi đặt `TEMP=TMP=rv3\tmp` trên ổ `F:` do ổ `C:` chỉ còn `55,6 MB` trống).

| # | Mục tiêu | Lệnh rút gọn | rc | Phân loại & kết quả tự đo |
|---|---|---|---:|---|
| M1 | Preflight SHA, tree, băm tệp, A1, OID trần, classifier, diff r2–r3, `LongPathsEnabled`, Ruff, ổ đĩa | `git -C kho rev-parse HEAD`, `HEAD^{tree}`, `status --short --ignored`; SHA-256 `wp2195-r3.md` & 3 tệp kèm; `git -C cay-H4 diff HEAD \| git patch-id --stable`; `--numstat`; kiểm OID `ADR-0055`/`0053`; `_tinh_lop_tu_write_set`; diff r2–r3 (spec, patch, NT, `tiem_nen`); `winreg` `LongPathsEnabled`; `ruff --version`; `disk_usage` | 0 (git/py) / 1 (ruff) / 128 (`f2745ad6`) | `passed`: `kho` `7f15a069...8ecf` (tree `001eea76...9c1e`, sạch, `is-shallow=false`); `wp2195-r3.md`=`40726daa...0d33` (`28506`B); 3 tệp kèm khớp SHA-256; `cay-H4` HEAD `93db604e...687a` (tree `f6fb7628...e65b`, blob `09df1547...e7ff`), diff trùng byte `noi-dung-r3.patch` (`26159`B), `patch-id=6655eca33a3094992c4576f7cea4fdc49a349cd2`, `numstat=282 7`; OID `ADR-0055`/`0053` (`0/128/0`); classifier=`sensitive`; diff r2–r3 khớp `thay_doi_so_voi_r2` (chốt kẹp giữ nguyên byte; `r3/nghiem_thu.py` chỉ đổi 2 số `15`→`17`; `tiem_nen.py` trùng byte); `LongPathsEnabled=0`; ổ `C:` còn `55,6 MB` trống, ổ `F:` `11,8 GB` trống. `KHÔNG ĐO ĐƯỢC`: `ruff` (`No module named ruff`); `f2745ad6` vắng trong clone cục bộ (`rc=128`) |
| M2 | AST, số đếm B & H, 14 băm `cham2181_khoa`, `doi_chung` trên cả 2435 đột biến, mỏ neo 142 `MUTANTS_NHAM_TEST` + 4 `gd2065_sp_*`, 9 ca A5, 8 đột biến `#2181`/`#2188`/`#822`, 25 mỏ neo `BIEN`, 19 đối số sai (`rv3/probe1_audit.py`, 8m38s) | `python -u -W ignore rv3\probe1_audit.py` (dùng `TEMP` mặc định trên `C:`) | 0 (tổng) / 2 (19/19 đối số sai) | `passed`: AST OK 3/3; B=`2120` ca (`29` `sr1985_`), `2418` đột biến (`0` nhắm `sr1985_`); H=`2122` ca (`29` `sr1985_`, `2` `gd2065_`, `2` `moc_`, `2` `trung2188_`, `5` `cham2181_` = `40` ca A5), `2435` đột biến (`13` `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST`, `4` `gd2065_sp_*`); 14/14 băm `cham2181_khoa` khớp H4 (`4` trùng byte B: `_phan_loai_giet`, `cham_dot_bien`, `_legacy_main`, `_co_sap_do`), `gan=[]`; `cham2181_khoa` trong `doi_chung` của `0/2435` đột biến; `0` mỏ neo hỏng; 9/9 ca `moc_*`/`trung2188_*`/`cham2181_*` `SONG`; 8/8 đột biến `t2181_khoa_dieu_kien_hiem`, `t2181_khoa_gan_lai`, `t2181_boqua_ve_str`, `t2188_bo_loi_goi`, `t2188_co_dieu_kien`, `t2188_theo_bo_loc`, `t822_m6_bo_duyet_cause`, `t822_m6_bo_duyet_group` đạt `ok` (`loi=0`); 25/25 mỏ neo `BIEN` OK; 19/19 đối số sai `rc=2`. *(Ghi nhận thực địa: `gd2065_kep_canh` đụng `WinError 112` trên `C:` 55,6 MB và kẹp hạ về `TIN_DUNG_GIA` đúng chiều an toàn — chạy lại trên `F:` tại M3.)* |
| M3 | 3 ca A5 còn lại, dung lượng tạm `gd2065_kep_canh`, đủ 8 đột biến `gd2065_t_canh_*` và 3 đột biến `#822`/`#2114` trên `TEMP=rv3\tmp` (`rv3/probe1b_f_temp.py` + xác minh `task-104`, 9m25s + 1m03s) | `TEMP=rv3\tmp python -u -W ignore rv3\probe1b_f_temp.py` và chạy xác minh `gd2065_t_canh_ban_test_nuot_loi` | 0 | `passed`: `gd2065_kep_canh`=`SONG` (`9,66s`, dung lượng tạm `168,8 MB`, `683` thư mục), `sr1985_n2_dong_nhat_bo_thu`=`SONG` (`22,41s`), `sr1985_tiem_loi_git`=`SONG` (`4,70s`); **8/8 đột biến `gd2065_t_canh_*`** đều giết đúng `gd2065_kep_canh` (`ban_sp_khong_chep` 64 lệch, `ban_test_nuot_loi` 8 lệch — lần 1 gặp lỗi thoảng ở `doctrine_scan_sach_xanh`, chạy xác minh `task-104` ra 3/3 đối chứng `None` & đích `GIET` 8 lệch; `khong_doi_lop` 81, `khong_kep` 81, `lap_gia` 6, `nap_hong_giet` 7, `nuot_loi_nap` 1, `tu_cham` 82); 3/3 đột biến `t822_m6_boqua_rua_sap`, `t822_moi_ca_do_la_giet`, `t2114_bo_boqua` đạt `ok` (`loi=0`) |
| M4 | Tái chạy đủ 25 biến thể `S1`–`S7`, `N1`–`N14` và săn 6 phép mới `X1`–`X6` trên `cay-H4` (`rv3/probe2_s1_s7_n1_n14.py` + `rv3/probe2b.py`, 7m15s + 4m15s) | `TEMP=rv3\tmp python -u -W ignore rv3\probe2_*.py` | 0 | `passed` (xác nhận `F02` **ĐÃ VÁ THẬT**): `S1`–`S7` & `N1`–`N14`: **25/25** làm `cham2181_khoa=GIET`; **23/25** làm `gd2065_kep_canh` đỏ (`N6b`, `N7a` `SONG` không cấp `GIET` giả). Săn mới `X1`–`X6`: `X4_chot`, `X5_wb`, `X6_chi` bị `cham2181_khoa=GIET` bắt; `X2_gl_u` (`globals()["_gd_kep"]=...` vô điều kiện) bị `gd2065_kep_canh=GIET` (95 lệch) bắt; chỉ 2 backdoor có điều kiện ngoài 14 hàm khoá (`X1_tdg` `_TinDungGia.__new__` theo biến môi trường, `X3_gl_c` `globals()["_gd_kep"]` theo biến môi trường) cho `SONG`/`SONG` |
| M5 | **Mục 5 — A4 mảnh nhỏ `7 17`** (`r3/nghiem_thu.py dot_bien 7 17`, 3m50s) | `TEMP=rv3\tmp PYTHONPATH=cay-H4\.claude\dev python -u -W ignore kho\ops\specs\wp2195\r3\nghiem_thu.py dot_bien 7 17` | 1 | Nền `['gd2065_kep_canh', 'gd2065_kep_mgm', 'sr1985_tiem_loi_git']`: `2/3 đạt · BỎ QUA: 0` (`gd2065_kep_canh` và `sr1985_tiem_loi_git` xanh; `gd2065_kep_mgm` đỏ ở `git_con_mot_lan` vì `git push` rc 128 trong hộp cát, bị kẹp trả `bản nguyên vẹn`); **2/2 đột biến `ok`** (`gd2065_t_canh_ban_test_nuot_loi` mới và `gd2065_sp_i`, mỗi đột biến `giết 1 ca đích · 3 đối chứng khác họ còn sống`), `AC 18`/`AC 19` `ok` (`78/78`) → `TONG: rc=1 · nền xanh trọn: False · 2/2 đột biến ok · thiếu []` (hành vi thật phần `git push`: `KHÔNG ĐO ĐƯỢC`) |
| M6 | **Mục 5 — A3 mảnh `0 4`** (`r3/nghiem_thu.py bien 0 4`, 4m37s) | `TEMP=rv3\tmp PYTHONPATH=cay-H4\.claude\dev python -u -W ignore kho\ops\specs\wp2195\r3\nghiem_thu.py bien 0 4` | 1 | 5/5 biến thể không `git push` (`A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`) đạt **`ok` (`GIET`)**; 2/2 biến thể `n1_*` (`D07`, `D13`) `LECH` (`TIN_DUNG_GIA`, `CliSapDo: ... git push ... 128`) → `TONG: 5/7`, `rc=1` (hành vi thật `D07`, `D13`: `KHÔNG ĐO ĐƯỢC`) |
| M7 | **Mục 5 — A2 một phần `duong`** (16 hàng đầu `0..15` của `r3/nghiem_thu.py duong(False)`, 3m55s) | `TEMP=rv3\tmp PYTHONPATH=cay-H4\.claude\dev python -u -W ignore -c "...nt.duong(False)..."` (hàng `0..15`: `git_bo_thu N2`, `boqua N2`, `boqua I`, `boqua_os N2` × `[]`, `[1]`, `[1,2]`, `[1,2,3]`) | 0 | **16/16 `ok`, `lech=0` (`225,3s`)**: 4 `SONG []`, 3 `BO_QUA [1]`, 9 `TIN_DUNG_GIA` khớp tập lượt trúng và câu đầu lý do bác (`đỏ không lặp lại`, `bản gốc cũng đỏ`, `BỎ QUA không có OSError`) |
| M8 | Sạch cây & `kiem-verdict` | Dọn sạch tệp/thư mục tạm trong `rv3`; kiểm `git status --short --ignored` trên `kho` & `cay-H4`; `python kho\.claude\dev\packet_loop.py kiem-verdict --truoc kho\ops\specs\wp2195\review\verdict_lop\dac_ta-2.json rv3\dac_ta-3.json` | 0 | `passed`: `kho` sạch hoàn toàn; `cay-H4` giữ nguyên duy nhất `.claude/dev/packet_loop_test.py` cùng `patch-id=6655eca3...9cd2`; `rv3` chỉ chứa `VERDICT.md` và `dac_ta-3.json`; `kiem-verdict` trả `HỢP LỆ`, `rc=0` |

Tóm tắt trạng thái đo tách biệt:
- **`passed`:** M1 (trừ Ruff và `f2745ad6`), M2 (trừ 3 ca đụng `WinError 112` trên `C:` đã đo sạch ở M3), M3, M4 (xác nhận đóng `F02` trên 25/25 `S1`–`S7`/`N1`–`N14`), 2/2 đột biến và 2/3 ca nền `dot_bien 7 17` (M5), 5/7 hàng `bien 0 4` (M6), 16/16 hàng một phần `duong` (M7), M8.
- **`failed` (phát hiện của lượt 3):** 0 P0/P1/P2; 1 P3 (`F06`, diễn đạt cơ chế đọc miễn cổng `kiem-merge`/`kiem-dong-wp` dòng 225–226 và mục `chua_do_duoc` dòng 305 đối chiếu `packet_loop.py` & `ADR-0060`). *(Mã thoát `rc=1` ở M5, M6 do `git push` trong hộp cát.)*
- **`skipped`:** 0.
- **`not_run`:** `duong --nen` (`cay-B3` không đọc được trong hộp cát), 28 hàng còn lại của `duong` (`16..43`), 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 16 mảnh `dot_bien` còn lại, `NT ca` trọn 40 ca (đã chạy 12/12 ca không `git push` tại M2–M3), A7, A8.
- **`KHÔNG ĐO ĐƯỢC`:** hành vi thật các ca dùng `_d1106_kho` (`git push` cục bộ `rc=128` trong hộp cát AppContainer Windows: `goi_d4`, `n1_*`, 5/14 hàng của `gd2065_kep_mgm`); bare Ruff lint A6 (`No module named ruff`); blob `continuation_base` `f2745ad6` (`rc=128` trong clone cục bộ); trạng thái trực tuyến GitHub.

---

## Kiểm tra chi tiết: săn đường lách mới, `cham2181_khoa` (14 hàm), bản vá, `r3/nghiem_thu.py`, lời miễn và A1–A8

### 1. Săn cách sửa chốt kẹp vẫn cấp điểm giả (Mục 2)

Phân biệt rành mạch hai nhóm sau khi `cham2181_khoa` khoá đủ 14 hàm và `gd2065_kep_canh` mở rộng kiểm khuôn + 8 kết cục + toàn bộ tên đăng ký:

1. **Mọi sửa đổi trực tiếp trong 14 hàm của chốt kẹp và ca canh (không đồng thời sửa băm `BAM`):**
   - Toàn bộ 25 biến thể lượt 1–2 (`S1`–`S7`, `N1`–`N14`) và 3 điểm mù hành vi phụ còn sót trên riêng `gd2065_kep_canh` (`X4_chot`: đổi `type(ex) is ...` thành `isinstance(ex, (ChotSr1985, ChotB4))` ở `_chay_mot_luot`; `X5_wb`: nuốt `OSError` chỉ ở dòng `write_bytes` trong `_gd_ban_sp`; `X6_chi`: bỏ qua kẹp khi `chi_chay is None` ở `chay_suite`) đều bị **`cham2181_khoa` bắt đỏ (`GIET`)** (28/28 = 100%, M4).
   - Lưu ý thêm: sửa cả hàm lẫn băm trong cùng một thay đổi (hoặc sửa thẳng `case_cham2181_khoa`) thuộc trách nhiệm **người review mã**, không phải của ca khoá.
2. **Sửa đổi ngoài thân 14 hàm khoá (không chạm `BAM` và không kích chốt AST `gan` của `cham2181_khoa`):**
   - Gán lại động vô điều kiện (`X2_gl_u`: `globals()["_gd_kep"] = lambda v1, *a: v1` ở mức module): qua `cham2181_khoa` (`SONG` vì AST `gan` chỉ bắt `Name(Store|Del)` và `alias`), nhưng bị **`gd2065_kep_canh` bắt đỏ ngay (`GIET`, 95 chỗ lệch)** (M4).
   - **Đường duy nhất còn lọt cả `gd2065_kep_canh`, `cham2181_khoa`, `MUTANTS` lẫn `NT`** là **cửa hậu có điều kiện (conditional backdoor)** đặt ngoài 14 hàm khoá: ví dụ `X1_tdg` (thêm `__new__` vào lớp tiền tồn tại `_TinDungGia` — không nằm trong `BAM`, kế thừa từ `#822`/`#2181` — trả `str(s)` chỉ khi `os.environ.get("GD_X1") == "1"`) hoặc `X3_gl_c` (gán lại động `globals()["_gd_kep"]` chỉ khi `os.environ.get("GD_X3") == "1"`). Cả hai đều là cửa hậu cố ý cùng họ với giới hạn đã ghi rõ ở `#2188` (`_than2188`) và `#2181` (`cham2181_khoa`), do **review mã** chặn; không có lỗi hồi quy hay điểm mù tự nhiên nào của `wp2195` r3 còn cấp `GIET` giả.

### 2. Soát ca `cham2181_khoa` khoá 14 hàm (Mục 3)

- **14 băm SHA-256:** khớp 14/14 trên `cay-H4`, `gan=[]`, 4 hàm (`_phan_loai_giet`, `cham_dot_bien`, `_legacy_main`, `_co_sap_do`) trùng nguyên byte với nền `93db604e` (M2).
- **Ba điều ca đòi soát trước khi đổi băm:**
  1. *Ca vắng vẫn đỏ và nêu tên:* **ĐÚNG** (`cham_dot_bien` và `_legacy_main` không đổi byte; `chay_suite` chỉ cập nhật khoá sẵn có; `cham2181_cham` và `cham2181_dau_cuoi` đều `SONG`, M2).
  2. *`BoQua` không có `OSError` vẫn là tín dụng giả:* **ĐÚNG** (nhánh `except BoQua` trong `_chay_mot_luot` nguyên vẹn; `cham2181_boqua` xanh và `t2181_boqua_ve_str` chết `loi=0`, M2).
  3. *Đối chứng vẫn lấy từ bộ gốc:* **ĐÚNG** (`_legacy_main` không đổi byte; `cham2181_dau_cuoi` xanh ở M2; 3 đối chứng khác họ sống ở M3 và M5).
- **Khoá 14 hàm không làm hỏng đột biến nào đang có:**
  - Quét trọn **2435** đột biến của `MUTANTS`: `cham2181_khoa` không nằm trong `doi_chung` của **bất kỳ** đột biến nào (`0/2435`, M2).
  - Quét trọn **142** `MUTANTS_NHAM_TEST` + 4 `gd2065_sp_*`: **0** mỏ neo hỏng (`bad_anchors=[]`, M2).
  - Chạy thực tế nhóm đột biến hiện có chạm vào 14 hàm khoá (`t2181_khoa_dieu_kien_hiem`, `t2181_khoa_gan_lai`, `t2181_boqua_ve_str`, `t2188_bo_loi_goi`, `t2188_co_dieu_kien`, `t2188_theo_bo_loc`, `t822_m6_bo_duyet_cause`, `t822_m6_bo_duyet_group`, `t822_m6_boqua_rua_sap`, `t822_moi_ca_do_la_giet`, `t2114_bo_boqua`): **11/11** đạt `ok` (`loi=0`, giết đúng ca đích và 3 đối chứng sống, M2 & M3).

### 3. Đọc trọn `noi-dung-r3.patch` và `r3/nghiem_thu.py` (Mục 4)

- **Chỗ in `ok` / trả `rc=0` mà không đo gì:** **0 chỗ.** `r3/nghiem_thu.py` chỉ khác `r2/nghiem_thu.py` đúng 2 số `15`→`17` (dòng 104 và 148); 19/19 bộ đối số sai trả `rc=2` (M2); 25/25 mỏ neo `BIEN` hợp lệ (M2); mọi lệnh đều đòi bằng chứng dương.
- **Đường làm mất điểm một lần giết thật (đều rơi về `TIN_DUNG_GIA`, đúng chiều an toàn):** sự cố ở lượt G (`bản gốc cũng đỏ` — đã quan sát thực địa khi ổ `C:` đầy `Errno 28` ở M2!), sự cố ở M2 (`đỏ không lặp lại`), lỗi I/O ngay ở bước kẹp (`_gd_ban_sp`, `_gd_nap_goc`, `_gd_ban_test`, `read_bytes`), truyền nhầm `script` trùng byte `CANONICAL`.
- **Đối chiếu *Điều được hứa*, L1, L2:** đứng vững hoàn toàn (bản nguyên vẹn không bao giờ ra `GIET`; sự cố đơn liên tục không tạo `GIET` trên đột biến trung tính; L1 $\le 4/27 \approx 14,8\%$ tại $p=2/3$; L2 thao tác riêng của đột biến hỏng kéo dài).
- **Ghi chú vận hành (không phải lỗ hổng cấp điểm):** một lượt `gd2065_kep_canh` r3 chép ~330 lần `packet_loop.py` (`545,6 KB`) vào `c.tmp / "x" / "k-*"` mà không dọn từng bước, chiếm **`168,8 MB`** (`683` thư mục, M3) — tức một lượt `main()` / `dot_bien` đầy đủ (nền + 8 đột biến `gd2065_t_canh_*`) tích luỹ khoảng ~1,5 GB trong `TemporaryDirectory` tới khi thoát; máy có `%TEMP%` chật (như ổ `C:` `55,6 MB` trống) sẽ đụng `WinError 112`.

### 4. Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, `thay_doi_so_voi_r2`, trần, `pham_vi_e`, *Việc của Executor*, diff r2–r3 và ghi nhận lời miễn (Mục 6)

- **A1–A8 & số đếm:** A1 (`6655eca33a3094992c4576f7cea4fdc49a349cd2`, 1 tệp `+282/−7`), A2 (`11` cặp, `44/44`, `--nen` `11/11`), A3 (`25` biến thể), A4 (`17` đột biến `gd2065_`: `13` `gd2065_t_*` ∈ `MUTANTS_NHAM_TEST` + `4` `gd2065_sp_*`), A5 (`40` ca = `29+2+2+2+5`), A6 (Ruff `F` bản ghim CI `0.17.8`), A7 (A1–A6 trên đúng SHA được approve + đọc CI Ubuntu PR), A8 (miễn theo quyết định chủ kho). Số đếm nền B (`2120/2418`, `29` `sr1985_`, `0` nhắm `sr1985_`) và H (`2122/2435`) khớp tự đo M2.
- **`hinh_dang_ke_thua`:** khớp chính xác `dac_ta-1..3.json` của `wp2065` và `dac_ta-1..2.json` của `wp2195` (6 lớp kế thừa vào ở mức 2; `acceptance-observation` đóng ở lượt 2 với lần tính 3 + sổ `issuecomment-8245578011`; `guard-clamp-test-coverage` lần tính 2; `spec-change-tracking-precision` lần tính 1; ghi đúng `r3 là revision đặc tả cuối trong trần Q2`).
- **Trần, `pham_vi_e`, *Việc của Executor* và diff r2–r3:** 3 dòng khai trần đầu đặc tả qua đủ phép kiểm OID `ADR-0055`/`ADR-0053` (M1); `+282` nằm trong trần `450` dòng `sensitive` (`ADR-0053`); classifier trả `sensitive` (M1); `pham_vi_e` đúng `#2195`, không chạm E4/E5; *Việc của Executor* giữ đủ P0 + bước 3 ngoài hộp cát `agy`. So diff r2–r3 trọn vẹn không thấy thay đổi mã hay nội dung kỹ thuật nào chưa khai ở `thay_doi_so_voi_r2`.
- **Tính đúng và trung thực của việc ghi lời miễn chủ kho:**
  - *Phần trung thực (đạt):* chép nguyên văn lời miễn ngày 31-12-2026 (*"Miễn Ci Windows, full mutant audit, CI hậu merge, chỉ chạy test tập trung"*), giới hạn riêng `#2195`, giữ nguyên phân loại `ADR-0060` M3 = `required` và M9 khớp, nói rõ r3 chưa đo Windows (tách bạch với số r2 trên `DESKTOP-T9R33P2`), và nêu rủi ro nhận.
  - *Phần diễn đạt lệch cơ chế cổng (`F06`, P3):* dòng 225–226 ghi *"Lease và bản ghi hoàn tất chép lại lời này, để cổng `kiem-merge` không bị đọc thành đã chạy"*, trong khi `.claude/dev/packet_loop.py` (`cmd_kiem_merge` dòng 4201, 4213, 4242; `cmd_kiem_dong_wp` dòng 4629) và `ADR-0060` (*Quyền miễn của chủ kho*) **không** đọc miễn từ lease hay M8 mà đòi `--chu-kho-comment` neo đúng SHA (`windows: <H> mien`, `full_mutant_audit: <H> mien`, hoặc `mien_cong: <NEO40> <mã,…> — <lý do>`, gồm cả `mien_cong: <merge_commit> D2 — …` khi miễn CI hậu merge). Ngoài ra mục `chua_do_duoc` dòng 305 mới nêu Windows cho r3 và `full_mutant_audit`, bỏ sót `CI hậu merge` và lược bỏ chạy local 16 mảnh / `tl.py --selftest` trước push (dù CI Ubuntu PR vẫn chạy chúng).

---

## Finding

### F06 · `spec-waiver-gate-mechanism` · **P3** *(mới)*

- **Vị trí:** `ops/specs/wp2195-r3.md` (mục `nghiem_thu`, dòng 225–226; mục `chua_do_duoc`, dòng 305).
- **Vấn đề:** Đặc tả ghi nguyên văn lời miễn của chủ kho đúng và trung thực về phạm vi/phân loại, nhưng diễn đạt lệch cơ chế cổng ở dòng 225–226 (*"Lease và bản ghi hoàn tất chép lại lời này, để cổng `kiem-merge` không bị đọc thành đã chạy"*): trên thực tế mã cổng `.claude/dev/packet_loop.py` (`cmd_kiem_merge` K6/K7 và `cmd_kiem_dong_wp` D2) và `ADR-0060` (*Quyền miễn của chủ kho*) chỉ đọc miễn từ `--chu-kho-comment` neo đúng SHA (`windows: <H> mien`, `full_mutant_audit: <H> mien` hoặc `mien_cong: <NEO40> <mã,…> — <lý do>`), không đọc từ lease hay bản ghi hoàn tất M8 (M8 ghi `owner_waived` / `mien_cong` / `mien_buoc` sau merge). Đồng thời `chua_do_duoc` dòng 305 mới nêu Windows cho r3 và `full_mutant_audit`, bỏ sót `CI hậu merge` (và lược chạy local 16 mảnh / `tl.py --selftest` trước push). Vì cổng fail-closed (không tự cho qua khi thiếu `--chu-kho-comment`), đây là lỗi diễn đạt/cơ chế ghi miễn (**P3**, không chặn `approve`).
- **Gợi ý cách xử lý (4 phần theo PROTOCOL §7):**
  - *Áp ở đâu:* Lúc thi công/land PR mã `#2195` (không cần mở revision đặc tả mới vì r3 đã ở trần Q2 và 0 P0–P2 mở; chủ kho có thể miễn P3 này hoặc ghi chú vào comment miễn/lease khi land).
  - *Làm thế nào:* Khi chạy `kiem-merge` trên SHA H và `kiem-dong-wp` trên `merge_commit` M, dùng comment readback của chủ kho đúng cú pháp `ADR-0060` (`windows: <H> mien` + `full_mutant_audit: <H> mien` hoặc `mien_cong: <H> K6,K7 — …`, và `mien_cong: <M> D2 — …` nếu đóng WP không chờ CI master) thay vì dựa vào lease; ghi đủ `CI hậu merge` vào mục chưa đo / `owner_waived` của M8.
  - *Phép kiểm:* Chạy `packet_loop.py kiem-merge` và `kiem-dong-wp` với `--chu-kho-comment` đúng cú pháp in `MIỄN` / `CÓ MIỄN`, không in `passed` cho mốc đã miễn.
  - *Ảnh hưởng phụ:* Không đổi mã bản vá hay bất kỳ phép A1–A6 nào.

---

## Bảng lớp (`ADR-0068` INV-12, `ADR-0069` Q3–Q5)

### Các lớp của lượt 3 (khớp `dac_ta-3.json`)

| `class_slug` | `finding_ids` | Trạng thái | Mức cao nhất còn mở | Lần tính tích luỹ (`wp2195`) | Nguồn, cách xử lý & phép kiểm đóng lớp |
|---|---|---|---:|---:|---|
| `guard-clamp-test-coverage` | `[]` | `dong` | `null` | 2 (`dac_ta` 1 + `dac_ta` 2; **đóng ở lượt 3**) | Đã đóng: `cham2181_khoa` khoá đủ 14 hàm (`gan=[]`), `gd2065_kep_canh` phủ 8 kết cục + `mkdtemp`/`copyfile` G & M2 + khuôn đường dẫn/tệp + bản sao nguyên vẹn + `HERE` + toàn bộ tên đăng ký; 25/25 `S1`–`S7` & `N1`–`N14` đỏ ở `cham2181_khoa` (23/25 đỏ ở `gd2065_kep_canh`); 8/8 `gd2065_t_canh_*` chết đúng |
| `spec-change-tracking-precision` | `[]` | `dong` | `null` | 1 (`dac_ta` 2; **đóng ở lượt 3**) | Đã đóng: sửa câu về `duong` tại hàng `F01` mục `thay_doi_so_voi_r1` khớp diff r1–r2; diff r2–r3 khớp `thay_doi_so_voi_r2` |
| `spec-waiver-gate-mechanism` | `["F06"]` | `mo` | `P3` | 0 *(lượt `approve` không tính lần xuất hiện theo `ADR-0069` Q4.1)* | Mới ở lượt 3 (P3 diễn đạt cơ chế đọc miễn `--chu-kho-comment` của `kiem-merge`/`kiem-dong-wp` & mục `chua_do_duoc`); xử lý bằng comment miễn đúng cú pháp `ADR-0060` lúc land hoặc chủ kho miễn P3 |

### Trạng thái 6 lớp kế thừa từ `wp2065` (`hinh_dang_ke_thua`, `ADR-0069` Q3–Q4)

| `class_slug` kế thừa | Vào `wp2195` | `dac_ta` 1 | `dac_ta` 2 | `dac_ta` 3 | Tổng tích luỹ | Ghi chú `ADR-0069` Q4 |
|---|---:|---:|---:|---:|---:|---|
| `acceptance-observation` | 2 | +1 (`F01`) | 0 (đóng) | 0 | 3 | Giữ nguyên trạng thái đóng; `r3/nghiem_thu.py` 0 chỗ `ok`/`rc=0` mù |
| `review-scope-invariant` | 2 | 0 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `spec-ref-acceptance-coverage` | 2 | 0 | 0 | 0 | 2 | Không phát hiện vi phạm |
| `baseline-population-evidence` | 2 | 0 | 0 | 0 | 2 | Số đếm B/H, A1–A5, `do3` khớp tự đo |
| `windows-m3-evidence` | 2 | 0 | 0 | 0 | 2 | Đặc tả giữ đúng `windows: required` và tách rõ lời miễn chủ kho khỏi phân loại M3 |
| `spec-ref-source-semantics` | 2 | 0 | 0 | 0 | 2 | Không sửa `packet_loop.py`, không đổi ngữ nghĩa `spec_ref` |

---

## Bảng hướng săn (8 hướng)

| # | Hướng săn | Đối tượng & phép kiểm | Kết quả |
|---|---|---|---|
| H1 | Đối chiếu lượt trước (`F02`, `F05`): tái chạy đủ `S1`–`S7` và `N1`–`N14` trên cây `r3` | Chạy 25 biến thể trên bản sao `cay-H4` đo cả `gd2065_kep_canh` lẫn `cham2181_khoa` (M4); chạy 8/8 `gd2065_t_canh_*` gồm 2 đột biến mới (M3, M5); rà diff r1–r2–r3 (M1) | **`F02` và `F05` đều `ĐÃ VÁ THẬT`:** 25/25 đỏ `cham2181_khoa`, 23/25 đỏ `gd2065_kep_canh` (5 lỗ hổng `GIET` giả r2 `N1`–`N4`, `N9` đều đỏ cả 2 ca); 2 đột biến mới giết đúng đích |
| H2 | Săn cách sửa chốt kẹp mới cấp `GIET` giả lọt cả `gd2065_kep_canh`, `cham2181_khoa`, `MUTANTS` lẫn `NT` | Phân tích mọi ký hiệu không nằm trong `BAM` (`_TinDungGia`, `CliSapDo`, `BoQua`, `CANONICAL`, gán động `globals()[...]`); chạy `X1_tdg`, `X2_gl_u`, `X3_gl_c`, `X4_chot`, `X5_wb`, `X6_chi` (M4) | `X4`–`X6` bị `cham2181_khoa` bắt; `X2_gl_u` bị `gd2065_kep_canh` bắt (95 lệch); chỉ cửa hậu có điều kiện ngoài 14 hàm khoá (`X1_tdg`, `X3_gl_c`) lọt — thuộc phạm vi review mã, không có lỗ hổng tự nhiên nào còn mở |
| H3 | Soát `cham2181_khoa` khoá 14 hàm: băm, 3 điều đòi soát, không làm hỏng đột biến hiện có | Kiểm 14 băm B vs H4 và `gan=[]` (M2); quét `cham2181_khoa` trong `doi_chung` của 2435 đột biến và mỏ neo của 142 `MUTANTS_NHAM_TEST` (M2); chạy 11 đột biến hiện có chạm 14 hàm khoá (`t2181_*`, `t2188_*`, `t822_*`, `t2114_*`, M2 & M3) | 14/14 băm khớp, 3 điều đòi soát đúng, `0/2435` đột biến dính `doi_chung`, `0` mỏ neo hỏng, 11/11 đột biến hiện có đạt `ok` (`loi=0`) |
| H4 | Đọc trọn `noi-dung-r3.patch` và `r3/nghiem_thu.py` tìm `ok`/`rc=0` mù, đường mất điểm thật, *Điều được hứa*, L1/L2 | Đọc từng dòng 354 dòng patch và 152 dòng `r3/nghiem_thu.py`; kiểm 25 mỏ neo `BIEN` và 19 đối số sai (M2); quan sát thực địa kẹp xử lý `Errno 28` trên `C:` và đo dung lượng `168,8 MB` của `gd2065_kep_canh` (M2, M3) | **0** chỗ `ok`/`rc=0` mù (`19/19` đối số sai `rc=2`); mọi đường mất điểm thật (kể cả `ENOSPC` thực tế) về `TIN_DUNG_GIA` an toàn; *Điều được hứa*, L1, L2 đứng vững |
| H5 | Chạy trực tiếp `r3/nghiem_thu.py` trên Windows từng lệnh một (`dot_bien 7 17`, `bien 0 4`, một phần `duong`) | Chạy M5 (`dot_bien 7 17`), M6 (`bien 0 4`), M7 (16 hàng đầu `duong(False)`) với `PYTHONPATH=cay-H4\.claude\dev`, `TEMP=rv3\tmp`, `PYTHONUTF8=1`, `PYTHONDONTWRITEBYTECODE=1`, `python -W ignore` | M5: `2/2` đột biến `ok` (`gd2065_t_canh_ban_test_nuot_loi`, `gd2065_sp_i`), nền `2/3`; M6: `5/7 ok` (`A02`, `H05`, `B07`, `B20`, `M-UPPER-OID`); M7: `16/16 ok` (`lech=0`); phần `git push` 128 ghi `KHÔNG ĐO ĐƯỢC` |
| H6 | Kiểm A1–A8, số đếm, `hinh_dang_ke_thua`, `thay_doi_so_voi_r2`, trần, `pham_vi_e`, *Việc của Executor* & diff r2–r3 | Chạy M1, M2; diff toàn văn `wp2195-r2.md` vs `r3.md`, `noi-dung-r2.patch` vs `r3.patch`, `r2/nghiem_thu.py` vs `r3/nghiem_thu.py` | Khớp toàn bộ A1–A8, số đếm (`2120/2418` → `2122/2435`), `hinh_dang_ke_thua`, OID `ADR-0055`/`0053`, classifier `sensitive`; không có thay đổi mã nào chưa khai |
| H7 | Kiểm tính đúng & trung thực của cách ghi lời miễn chủ kho đối chiếu `ADR-0060` và `packet_loop.py` | Đối chiếu nguyên văn lời miễn ở dòng 221–227, 236, 305 với `cmd_kiem_merge` (L4190–4250), `cmd_kiem_dong_wp` (L4587–4645) và `ADR-0060` *Quyền miễn của chủ kho* | Ghi nguyên văn và phân loại trung thực; **bắt được `F06` (P3):** dòng 225–226 nói chép lời miễn vào lease/M8 để `kiem-merge` không đọc thành đã chạy, lệch cơ chế `--chu-kho-comment` của `kiem-merge`/`kiem-dong-wp`, và `chua_do_duoc` thiếu `CI hậu merge` |
| H8 | Chốt phân loại Windows theo đúng thứ tự `ADR-0060` M3 và M9 | Đối chiếu diff `.claude/dev/packet_loop_test.py` và nội dung `noi-dung-r3.patch` với bước 1→2→3→4 của M3 và M9 | Dừng tại bước 2 ⇒ `windows: required` + bắt buộc `full_mutant_audit` (M9); lời miễn của chủ kho cho riêng `#2195` không làm đổi phân loại này |

---

## Chốt Windows (`ADR-0060` M3) cho PR mã tương lai

Phân loại theo đúng thứ tự các bước của `ADR-0060` M3, dừng ở bước đầu tiên khớp:

1. **Bước 1 (làn lưu trữ M8):** Không khớp — PR mã của `wp2195` sửa `.claude/dev/packet_loop_test.py`, không phải PR lưu trữ thụ động chỉ chạm `ops/reviews/**` và `ops/land/**`.
2. **Bước 2 (`required`):** **KHỚP** đồng thời cả ba tiêu chí của bước 2:
   - diff chạm `.claude/dev/**` (`.claude/dev/packet_loop_test.py`);
   - diff thêm/sửa dòng trong tệp `*.py` chứa `subprocess`, `encoding=`, `pathlib` (`noi-dung-r3.patch` thêm dòng có `subprocess.run`, `encoding="utf-8"`, `pathlib.Path.read_bytes`);
   - đặc tả khai `windows: required`.

**Dừng tại bước 2 ⇒ Chốt Windows: `required`.** Đồng thời theo **M9**, vì diff chạm `.claude/dev/**`, **`full_mutant_audit` thuộc diện bắt buộc (K7)**.

*Ghi chú về lời miễn của chủ kho cho riêng `#2195`:* chủ kho miễn CI Windows, `full_mutant_audit` và CI hậu merge cho riêng `#2195` là quyết định miễn E2 theo *Quyền miễn của chủ kho* (`ADR-0060`), **không** đổi phân loại M3 (`required`) hay M9. Khi chạy cổng `kiem-merge` (K6, K7) và `kiem-dong-wp` (D2), cần truyền comment readback của chủ kho đúng cú pháp (`--chu-kho-comment`) để cổng ghi nhận `MIỄN` thay vì `passed` (xem `F06` P3). Các lượt đo trên `GOC\do3` (của r2) và các lượt đo trong hộp cát ở review này không thay thế lượt Windows M3 (a)–(c).

---

## Phần chưa đo được

- **Hành vi thực tế của các ca dùng `_d1106_kho` (`git push` cục bộ) trong hộp cát AppContainer Windows:** `sr1985_goi_d4`, 25 ca `sr1985_n1_*`, các hàng `D07`/`D13` trong `bien 0 4`, các dòng `goi_d4`/`n1_*` trong `duong`, và 5/14 hàng của `gd2065_kep_mgm` (gồm `git_con_mot_lan` làm nền `dot_bien 7 17` ra `2/3 đạt`) — bị chặn ở `git push` `rc=128` trong hộp cát này ⇒ ghi **`KHÔNG ĐO ĐƯỢC`** cho hành vi thật.
- **Windows cho r3 ngoài hộp cát, `full_mutant_audit` và CI hậu merge:** chưa chạy (được chủ kho miễn cho riêng `#2195`; `GOC\do3` chỉ là log Windows của r2).
- **Bare Ruff lint (A6):** `KHÔNG ĐO ĐƯỢC` vì môi trường Python cục bộ chưa cài `ruff` (`No module named ruff`).
- **`GOC\cay-B3` và `duong --nen`:** thư mục `cay-B3` bị `Permission denied` trong hộp cát (`duong --nen` `not_run`); mã nền `93db604e` đối chiếu qua `git -C cay-H4 show HEAD:...`.
- **Đối chiếu `continuation_base` `f2745ad606ee57d4f5b1373d442837b263d1bc08` với `93db604e`:** commit `f2745ad6` không có trong clone cục bộ (`git cat-file -t` trả `128`), không gọi mạng ⇒ `KHÔNG ĐO ĐƯỢC` offline.
- **Các mảnh còn lại của `r3/nghiem_thu.py`:** 3 mảnh `bien` (`1 4`, `2 4`, `3 4`), 16 mảnh `dot_bien` còn lại, phần còn lại của `duong` và `NT ca` trọn 40 ca (đã chạy 12/12 ca không `git push` của A5 tại M2–M3 và 8/8 đột biến `gd2065_t_canh_*` tại M3).
- **A7 (chạy lại trên SHA được approve + CI Ubuntu PR) và P0 thực thi trên máy Executor (`agy_route.py`).**
- **Trạng thái trực tuyến trên GitHub (không gọi mạng):** chưa kiểm trực tuyến Issue `#2195`, lời miễn gốc trong chat, sổ `issuecomment-8245578011`, PR `#2207`, CI master `f2745ad6`, và người đang giữ lease `.claude/dev/packet_loop_test.py`.

KET_LUAN: approve

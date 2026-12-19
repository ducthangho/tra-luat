VERDICT: request_changes

# Review đặc tả lượt 3 — `K4-VERDICT-CO-BAM` r3 (Issue #1695)

## Định danh & môi trường đo
- **Đặc tả lượt 3:** `SPEC.md`, `sha256`: `20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca` (tự kiểm khớp bằng `sha256sum SPEC.md`).
- **Đặc tả lượt 2 tham chiếu:** `SPEC_R2.md`, `sha256`: `d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976` (khớp blob `6c6e52b:ops/specs/K4-VERDICT-CO-BAM-r2.md`); verdict lượt 2: `VERDICT_DAC_TA_2.md`, `dac_ta-2.json`; lượt 1: `VERDICT_DAC_TA_1.md` (blob `6d98058:ops/specs/K4-VERDICT-CO-BAM-r1.md`, `sha256`: `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3`).
- **Kho nền `cay-kho/`:** `HEAD` `9b76f8684ca11d193af799a562046ebdef2336de`, `tree` `abd3e7e451a7d6fb57a6e2500ab244d653350685`, `git status --ignored --short` sạch (chỉ đọc, không sửa `cay-kho/` hay `SPEC.md`, không gọi mạng; mọi thử nghiệm chạy trên thư mục tạm tự dọn trong `out/`).
- **Thời điểm đo:** `2026-12-19T16:11:14Z` (Linux `uid=0`, Python 3.13.18).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine`.
- **Tổng hợp:** Đối chiếu 5 finding lượt 2 ⇒ `3 ĐÃ VÁ THẬT` (`S02`, `S04`, `S10`), `2 VÁ SINH LỖI MỚI` (`S01`, `S06`); phát sinh thêm `1` finding mới mức P3 (`S11`). Tổng mở ở lượt 3: **3 finding (`0 P0`, `0 P1`, `2 P2`, `1 P3`) thuộc 3 lớp mở** ⇒ **`request_changes`** (ADR-0060/ADR-0068 đòi 0 P0–P2 mở mới `approve`). Mọi quyết định Q1–Q12 của chủ kho (kể cả Q9 mới sau lượt 2: launcher tự cấp `{KET_QUA_FILE}` trong thư mục lượt) được tôn trọng nguyên vẹn; không quyết định nào làm mục tiêu vô nghĩa hay mở lỗ an ninh không vá được.
- **Lưu ý lịch sử `ADR-0069` (dữ liệu cho phiên điều phối, không phải finding):** Đây là lượt 3 của `dac_ta` (`revision: 3`, chạm trần 3 revision đặc tả ở Q2), và hai lớp `hop-dong-duong-dan-va-toctou-ket-qua` cùng `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` đều đã xuất hiện ở cả 3 lượt `changes_requested` (mốc xét lại cách làm ở Q4 mục 2 và đường thu hẹp/tách ở Q3).

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`S01`, `S02`, `S04`, `S06`, `S10`)

| ID lượt 2 | `class_slug` (giữ lượt trước) | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| `S01` | `hop-dong-duong-dan-va-toctou-ket-qua` | **`VÁ SINH LỖI MỚI`** | Cả 3 lỗi lượt 2 đã đóng hoặc mất đối tượng theo thiết kế mới: đổi Q9 loại bỏ cờ `--ket-qua-tep` và đường dẫn do người gọi chọn nên triệt tiêu hoàn toàn bề mặt `abspath`/`sym/..`/NUL ở `(1a)` (không phải đẩy ra ngoài scope mà giải quyết chặt hơn ở tầng thiết kế), đồng thời `(1c)` bổ sung đóng fd đã ghim trên mọi đường thoát; nhánh Windows `(1b)` đã kiểm `lstat` `S_ISREG` và không reparse point trước khi mở, xếp lệch `(st_dev, st_ino)` và đổi danh tính thư mục lượt vào `khong_hop_le`; `(1d)` giữ nguyên `chay_cac_chot` không ghi `run.json` (tự chạy `launcher.py run --expected-head 0000...` ⇒ `rc=4`, `run_root` không tồn tại). **Tuy nhiên bản viết lại `(1a)`/`(1d)` sinh 3 lỗi mới cùng lớp trên nền `launcher.py` `9b76f86`:** (1) `(1a)` đòi *"dùng lại fd ấy nếu `--chup-workspace` đã mở"* còn `(1b)` đọc `ket-qua.json` qua `dir_fd=fd` SAU `_cho_cay_chet_truoc_bam` (dòng 3080) cùng khối băm log (dòng 3133), nhưng `launcher.py:3056–3057` đóng `dfd_luot` ngay cuối khối `if ban_ghi["chup_workspace"]:` — đo Python 3.13: `os.open("ket-qua.json", O_RDONLY \| O_NOFOLLOW \| O_NONBLOCK, dir_fd=dfd)` sau `os.close(dfd)` ném `OSError errno=9 (EBADF)` ⇒ mọi lượt reviewer bật `--chup-workspace` rơi sai sang `khong_doc_duoc`; đồng thời `launcher.py:2926` bọc `_mo_thu_muc_luot` trong `contextlib.suppress(OSError)`, nếu lọt `dfd_luot=None` sang `(1b)` thì đo Python 3.13: `os.open("ket-qua.json", ..., dir_fd=None)` im lặng đọc `./ket-qua.json` từ CWD (`b'FROM_CWD'`); (2) `(1a)` nói *"Ghim lỗi ⇒ lượt kết thúc trước khi sinh con theo (1d), không sinh con"* nhưng không chốt mã `Chan`, `trang_thai` (`"hong"`), đóng `f_out`/`f_err` hay `_khoa_chup_som`; (3) `(1d)` tự mâu thuẫn về `ket_qua_tep` sau `_cap_id` (*"`ket_qua_trang_thai: "khong_chay"`, ba khoá còn lại `null` (`ket_qua_tep` `null` nếu chưa tới `_cap_id`)"*), nêu chưa chính xác probe *"trước `_cap_id`"* (`launcher.py:2779` có gọi `_cap_id` trước `_ghi_so`, phải là trước lúc thay chỗ giữ), và bỏ sót `KeyboardInterrupt` khi chụp đầu (dòng 2906–2912). Mang sang **`S01` (P2)**. |
| `S02` | `hop-dong-duong-dan-va-toctou-ket-qua` | **`ĐÃ VÁ THẬT`** | `C2` (dòng 164) đã bổ sung ca đo đọc đúng một lần trong tiến trình (bọc hàm mở tệp đếm số lần mở `--offline-ket-qua` ⇒ đúng 1, kèm ca đổi nội dung ở lần mở thứ hai khẳng định K4 vẫn kết luận theo lần đọc đầu) và đột biến `đọc lại tệp để băm thay vì dùng sha của _doc_json`. Đối chiếu `packet_loop.py:2968`: `_doc_json` đọc bytes một lần qua `Path(duong).read_bytes()` và trả `(obj, sha256)` trên cùng mảng byte. |
| `S04` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | Cả 3 điểm của lượt 2 đã vá dứt điểm: (1) `C4` (dòng 166) thêm hai ca chuỗi rỗng (`--human-audit-comment` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ; `--offline-run-json` + `--offline-stdout` hợp lệ + `--offline-ket-qua ""` ⇒ đỏ), giết đột biến `is not None`; (2) `B2` (dòng 158) thêm ca thứ tự (cháu ghi sau khi con thoát hoặc tiêm qua `_cho_cay_chet_truoc_bam` theo mẫu `_r387_va`), giết đột biến `băm trước _cho_cay_chet_truoc_bam`; (3) `C2` (dòng 164) khôi phục ca `ket_luan: "approve"` còn một lớp mở P2 và chốt đối chứng `loai: "dac_ta"` giữ `doi_tuong == H` 40 hex — đo trực tiếp trên `_vl_noi_tai` (`packet_loop.py:7638`): cả hai ném `ValueError` (`approve mà còn lớp mở P0–P2` và `doi_tuong sai độ dài/dạng theo loai`). |
| `S06` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`VÁ SINH LỖI MỚI`** | 4 trong 5 điểm lượt 2 đã vá tốt: `B3` đổi sang tiêm `PermissionError` (chạy được cả `root` và Windows), bọc FIFO trong tiến trình con có hạn giờ ngắn chuyển hết giờ thành `TinHieuChotCa`, và đo ca tráo thư mục lượt ở cả `_CO_DIR_FD = True` lẫn `False`; `C3` thêm `F07,F08` + đột biến `chỉ cấm khoảng trắng`; `C7` thêm đường `--human-audit-comment`, chỉ stdout, K5 đỏ và đủ 5 đột biến; `D1` cập nhật đúng Q9 mới với khẳng định đầy đủ `launcher tự cấp đường dẫn trong thư mục lượt` + 5 đột biến (đo trên `docs/GOI_AGENT_DA_NEN.md` nền `9b76f86`: 0 đoạn khớp). **Tuy nhiên `B5` vẫn chưa kín và bản viết lại r3 sinh thêm lỗi đo lường L3 ở `B6`, `B5`, `B2`, `C3`, `B1`:** (1) `B6` viết `chup_workspace (nếu bật)` cho phép bỏ qua `--chup-workspace` ⇒ đột biến `đặt tệp kết quả trong workspace` (đổi cả chỗ thay lẫn chỗ đọc vào workspace) vẫn ra `xong`/`co` và sống sót, đồng thời không ca `B1`–`B6` nào bắt buộc đo cặp `--chup-workspace` + `{KET_QUA_FILE}` (bỏ lọt lỗi đóng sớm `dfd_luot` ở dòng 3057); (2) `B5` chỉ đo probe và `_phong`, bỏ sót đường `prompt` (có trong mẫu `r1252_ket_thuc_som_du_khoa:15699`) và bỏ trống hoàn toàn đường `ghim lỗi` của `(1a)`/`(1d)`, đồng thời đặt đột biến `bỏ khoá ở đường _phong` xung đột với kiến trúc điền sẵn `ban_ghi` ở `launcher.py:2821` (khi điền sẵn ở dòng 2821 để phủ `prompt`/`hạn chót` thì không có bước gán riêng ở `_phong`, nên đột biến `bỏ khoá ở đường _phong` bất tử hoặc ép bỏ dòng 2821 làm hỏng 4 đường kia); (3) `B2` đánh rơi khẳng định giá trị tuyệt đối của `run.json["ket_qua_tep"]` so với r2; (4) `C3` chỉ kiểm đường stdout đỏ mà không kiểm `--human-audit-comment` đỏ (trong khi `packet_loop.py:3927–3930` chạy `_human_merge` đầu tiên trong `k4`); (5) `B1` đặt `{KET_QUA_FILE}` mỗi đối số 1 lần nên đo Python 3.13 cho thấy `x.replace("{KET_QUA_FILE}", tep, 1)` vẫn thay sạch cả hai đối số (`leftover=False`). Mang sang **`S06` (P2)**. |
| `S10` | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | `(3b)` dòng 125–126 đã sửa chính xác thành *"đối tượng qua `_vl_noi_tai` (không ném `ValueError`; hàm trả tập lớp `mo`, khác rỗng khi có P3 mở)"*, khớp phép đo trực tiếp trên `packet_loop.py:7638–7688` (`_vl_noi_tai` trên bản ghi approve có P3 mở trả `{'lop-p3'}`; có P2 mở ném `ValueError`). |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `hop-dong-duong-dan-va-toctou-ket-qua` | P2 | 1 (`S01`) | `mo` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P2 | 1 (`S06`) | `mo` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | P3 | 1 (`S11`) | `mo` |

*(Hai lớp `k4-k5-va-mien-cong-che-nhau` và `sai-luat-luat-dung-va-ma-e` đã đóng từ lượt 2 và tiếp tục không có biểu hiện mới ở lượt 3; theo `ADR-0069` Q5 mục 3, `bang_lop` trong `dac_ta-3.json` chỉ gồm hợp của các lớp có finding lượt này với các lớp `mo` ở lượt 2.)*

---

## Chi tiết từng finding còn mở

### `S01` · P2 · `hop-dong-duong-dan-va-toctou-ket-qua`
- **Chỗ trong đặc tả:** §7 mục 1 `(1a)` (dòng 96–101), `(1b)` (dòng 102–110), `(1c)` (dòng 111–112), `(1d)` (dòng 113–118).
- **Cơ chế:**
  1. **Xung đột vòng đời `dfd_luot` và `suppress(OSError)` khi dùng chung với `--chup-workspace` trên nền `launcher.py` `9b76f86`:**
     - `(1a)` chỉ định *"mở fd bằng `_mo_thu_muc_luot` (dùng lại fd ấy nếu `--chup-workspace` đã mở)"*, và `(1b)` mở `ket-qua.json` bằng `os.open("ket-qua.json", O_RDONLY | O_NOFOLLOW | O_NONBLOCK, dir_fd=fd)` **SAU `_cho_cay_chet_truoc_bam`** (dòng 3080), cùng khối băm `stdout.log`/`stderr.log` (dòng 3133–3144).
     - Trên mã nền `launcher.py` `9b76f86`, `dfd_luot` được mở ở dòng 2926–2927 (`with contextlib.suppress(OSError): dfd_luot = _mo_thu_muc_luot(thu_muc)`) và bị **đóng ngay ở dòng 3056–3057** (`finally: if dfd_luot is not None: os.close(dfd_luot)` cuối khối `if ban_ghi["chup_workspace"]:`), tức **trước** dòng 3080 và dòng 3133.
     - Hai rủi ro trực tiếp khi thi hành theo câu chữ `(1a)`: (i) nếu không dời `os.close(dfd_luot)` ra một khối `finally` bao phủ tới sau khối băm `ket-qua.json`, mọi lượt reviewer chạy thực tế với `--chup-workspace` + `{KET_QUA_FILE}` (đúng bất biến `INV-14`) sẽ gọi `os.open(..., dir_fd=dfd_luot)` trên fd đã đóng ⇒ `EBADF` ⇒ `ket_qua_trang_thai: "khong_doc_duoc"` (hoặc tệ hơn, mở nhầm thư mục khác nếu số fd được cấp lại); (ii) nếu giữ nguyên `with contextlib.suppress(OSError):` ở dòng 2926 khi `--chup-workspace` cùng bật với `{KET_QUA_FILE}` và để lọt `dfd_luot = None` sang `(1b)`, `os.open("ket-qua.json", ..., dir_fd=None)` trong Python không báo lỗi mà **im lặng mở `./ket-qua.json` tại thư mục làm việc hiện hành (CWD)**!
  2. **Hợp đồng `"Ghim lỗi"` ở `(1a)` thiếu quy cách kết cục:**
     - `(1a)` chỉ ghi *"Ghim lỗi ⇒ lượt kết thúc trước khi sinh con theo (1d), không sinh con"*, nhưng cả `(1a)` lẫn `(1d)` đều không quy định: mã thoát `Chan` (vd `MA_THAM_SO` = 2 như nhánh `_phong` lỗi ở dòng 2945), giá trị `trang_thai` (`"hong"`, kèm `ket_thuc_utc`, `ly_do_dung`), việc đóng `f_out`/`f_err` (đã mở từ dòng 2880–2884), và việc giữ đủ `_khoa_chup_som(ban_ghi["chup_workspace"], chup_truoc)` khi `--chup-workspace` bật.
  3. **`(1d)` tự mâu thuẫn về giá trị `ket_qua_tep` trên các đường thoát sớm sau `_cap_id`, và mô tả chưa khớp hết đường thoát sớm của `launcher.py`:**
     - `(1d)` viết: *"thì bốn khoá có, `ket_qua_trang_thai: "khong_chay"`, **ba khoá còn lại `null` (`ket_qua_tep` `null` nếu chưa tới `_cap_id`)**."*
     - Trong bốn khoá (`ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`), *"ba khoá còn lại `null`"* khẳng định `ket_qua_tep` luôn là `null` trên mọi đường thoát sớm; mệnh đề trong ngoặc *"(`ket_qua_tep` `null` nếu chưa tới `_cap_id`)"* lại ngụ ý sau `_cap_id` thì `ket_qua_tep` khác `null` (`<thư mục lượt>/ket-qua.json`), chỉ hai khoá băm/byte là `null`. `B5` cũng chỉ chốt `ket_qua_tep is None` cho đường probe, bỏ trống cho `_phong`, khiến executor phải tự đoán.
     - Ngoài ra, trên nền `launcher.py:2777–2781`, đường probe lỗi (`e.probe is not None`) thực ra **có gọi `_cap_id(run_root)`** (dòng 2779) để tạo thư mục ghi `run.json` (chỉ là trước `_cap_id` nhánh chính ở dòng 2818 và trước bước thay `{KET_QUA_FILE}`); và `(1d)` bỏ sót đường `KeyboardInterrupt` khi chụp đầu (`launcher.py:2906–2912`, trả `130`, ghi `run.json` `trang_thai: "bi_ngat"` trước khi sinh con).
- **Bằng chứng tự đo (Python 3.13.18 trên `cay-kho/` `9b76f86` và thư mục tạm trong `out/`):**
  - `os.open("ket-qua.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dfd)` sau `os.close(dfd)` ⇒ `OSError errno=9 (EBADF)`.
  - `os.open("ket-qua.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=None)` khi CWD có `ket-qua.json` ⇒ mở thành công, đọc ra `b'FROM_CWD'`.
  - Đọc trực tiếp `cay-kho/.claude/dev/launcher.py`: dòng 2777–2793 (probe lỗi gọi `_cap_id` dòng 2779 và `_ghi_so` dòng 2781), dòng 2818–2837 (`_cap_id`, `ban_ghi`, `_ghi_so`), dòng 2849 & 2873 (prompt lỗi ném `Chan` không gọi lại `_ghi_so`), dòng 2906–2912 (`KeyboardInterrupt` khi chụp đầu gọi `_ghi_so`), dòng 2925–2927 (`suppress(OSError)` quanh `_mo_thu_muc_luot`), dòng 3056–3057 (đóng `dfd_luot` trước `_cho_cay_chet_truoc_bam` dòng 3080 và vòng băm log dòng 3133).
  - Chạy thật `launcher.py run` với nhị phân không tồn tại + `{KET_QUA_FILE}` ⇒ `rc=15`, `run_json_exists=True`, `giai_doan='probe'`, `trang_thai='hong'`; với `--expected-head 0000...` ⇒ `rc=4`, `run_root_exists=False`.
- **Đề xuất sửa:**
  - `(1a)` và `(1c)`: nêu rõ khi dùng chung `dfd_luot` với `--chup-workspace`, phải **bỏ `os.close(dfd_luot)` ở cuối khối `chup_workspace` (dòng 3057)** và giữ `dfd_luot` mở qua `_cho_cay_chet_truoc_bam` cho tới sau khi băm `ket-qua.json`, đóng duy nhất trong một khối `finally` ngoài cùng trên mọi đường thoát; khi `{KET_QUA_FILE}` bật không được nuốt `OSError` của `_mo_thu_muc_luot` (hoặc nếu `dfd_luot is None` khi `_CO_DIR_FD`, hay `danh_tinh_luot is None` khi không `_CO_DIR_FD` ⇒ chốt ghim lỗi). Chốt rõ kết cục ghim lỗi: đóng `f_out`/`f_err`, cập nhật `ban_ghi` (`trang_thai: "hong"`, `ket_thuc_utc`, `ly_do_dung`, giữ `_khoa_chup_som` nếu bật) và `_ghi_so`, rồi ném `Chan(MA_THAM_SO, ...)`, không gọi `_phong`.
  - `(1d)`: chọn dứt khoát MỘT quy ước cho `ket_qua_tep` sau `_cap_id` — hoặc `ket_qua_sha256` và `ket_qua_byte` là `null` còn `ket_qua_tep` là `null` ở đường probe (chưa thay chỗ giữ) và `<thư mục lượt>/ket-qua.json` ở mọi đường sau `_cap_id` nhánh chính (điền sẵn vào `ban_ghi` ngay lúc tạo ở dòng 2821, bao phủ cả `prompt đổi`, `{PROMPT_FILE}` thiếu, `KeyboardInterrupt` chụp đầu, quá hạn chụp đầu, ghim lỗi, `_phong` lỗi), hoặc cả ba khoá đều `null` ở mọi đường thoát sớm (bỏ câu trong ngoặc); sửa cụm *"trước `_cap_id`"* thành *"trước lúc thay chỗ giữ (đường probe có `e.probe`)"*.

---

### `S06` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §8 `B1` (dòng 157), `B2` (dòng 158), `B5` (dòng 161), `B6` (dòng 162), `C3` (dòng 165).
- **Cơ chế (đạt hình thức mà chốt vẫn hở hoặc đột biến bất tử/sống sót — vi phạm L3 của `soan-spec`):**
  1. **`B6` để `chup_workspace (nếu bật)` khiến đột biến `đặt tệp kết quả trong workspace` có thể sống sót và bỏ trống tương tác `--chup-workspace` + `{KET_QUA_FILE}`:**
     - `B6` viết: *"`--run-root` ngoài workspace, workspace sạch ⇒ lượt `xong`, `co`; `chup_workspace` (nếu bật) không thấy thay đổi trong workspace | đặt tệp kết quả trong workspace."*
     - Nếu ca `B6` chạy KHÔNG bật `--chup-workspace` (được cụm *(nếu bật)* cho phép), và đột biến dời cả chỗ thay lẫn chỗ đọc `ket-qua.json` vào trong `workspace`, thì `trang_thai` vẫn là `"xong"` và `ket_qua_trang_thai` vẫn là `"co"` ⇒ **đột biến sống sót**.
     - Nghiêm trọng hơn, khi `B6` không bắt buộc bật `--chup-workspace`, **không một ca nào trong `B1`–`B6`** chạy cặp `--chup-workspace` + `{KET_QUA_FILE}` (chính là lệnh chạy reviewer thực tế), nên lỗi đóng sớm `dfd_luot` ở `launcher.py:3057` (`S01`) lọt hoàn toàn qua bộ test.
  2. **`B5` bỏ sót đường `prompt` cùng đường `"ghim lỗi"`, và đột biến `bỏ khoá ở đường _phong` va chạm kiến trúc `ban_ghi` (`launcher.py:2821`):**
     - `(1d)` đòi đủ 4 khoá `ket_qua_*` (`khong_chay`) cho mọi đường sau `_cap_id` trước khi sinh con: `prompt đổi` (dòng 2849), `{PROMPT_FILE}` thiếu `--prompt-file` (dòng 2873), `KeyboardInterrupt` chụp đầu (dòng 2906), hạn chót sau chụp đầu (dòng 2914), `ghim lỗi`, và `_phong` ném lỗi (dòng 2937).
     - Trên nền `launcher.py`, dòng 2849 và dòng 2873 ném `Chan` mà **không gọi lại `_ghi_so`** — chúng chỉ có đủ 4 khoá khi `ban_ghi` được điền sẵn ngay lúc khởi tạo ở dòng 2821 (trước `_ghi_so` dòng 2837, đúng kiến trúc `r1252_bo_dien_san_khoa` ở `launcher_test.py:17172`).
     - Khác với `chup_truoc` trong `#1252` (được tính sau dòng 2821 ở dòng 2905 rồi cập nhật `snapshot_truoc_sha256` tại khối `except` của `_phong` dòng 2941, nên `r1252_popen_loi_thieu_khoa` mới có điểm bám riêng), với `ket_qua_*` **không có gì thay đổi giữa dòng 2821 và `_phong`**. Vì vậy: (i) nếu điền sẵn ở dòng 2821 (cách đúng duy nhất để phủ 6 đường sau `_cap_id`) thì không có phép gán riêng nào ở `_phong` — thêm thừa một dòng cập nhật ở `_phong` để tạo đột biến `bỏ khoá ở đường _phong` sẽ sinh **đột biến bất tử**; (ii) ngược lại, nếu không điền sẵn ở dòng 2821 mà chỉ gán ở `probe` và `_phong`, thì cả `B5` lẫn 3 đột biến của nó đều xanh trong khi 4 đường `prompt`/ngắt/hạn chót mất sạch 4 khoá!
     - Đồng thời, toàn bộ yêu cầu fail-closed *"Ghim lỗi ⇒ lượt kết thúc trước khi sinh con theo (1d), không sinh con"* ở `(1a)` không có một ca đo hay đột biến nào trong `B1`–`B6` (tiêm `_mo_thu_muc_luot` ném `OSError` / `_danh_tinh` trả `None` + đột biến bỏ chốt ghim lỗi).
  3. **`B2` đánh rơi khẳng định `run.json["ket_qua_tep"]` so với r2:**
     - `(1b)` yêu cầu ghi `ket_qua_tep` là đường dẫn tuyệt đối đã thay, nhưng `B1` chỉ kiểm đối số con nhận, `B2` chỉ kiểm `co`, `ket_qua_sha256`, `ket_qua_byte`, còn `B5` chỉ kiểm `ket_qua_tep is None` ở đường probe. Một cài đặt ghi `run.json["ket_qua_tep"] = "ket-qua.json"` (tương đối) hoặc `None` khi `co` vẫn xanh trọn `B1`–`B6` và giết sạch đột biến.
  4. **`C3` chưa đo nhánh `--human-audit-comment` đỏ cạnh `--offline-ket-qua` có P3:**
     - `(3c)` yêu cầu *"P3 của một tệp đọc được và qua `_vl_noi_tai` được gom TRƯỚC khi K4 kết luận đỏ vì bất kỳ đường nào khác (Q10)"*.
     - Trên nền `packet_loop.py:3927–3930`, `k4()` chạy `if a.human_audit_comment: ... _human_merge(...)` **đầu tiên** (và `mc_bang_phu_thuoc` dòng 21028 giữ câu `'raise ValueError("K4 human cần K1 hợp lệ")'`). Vì `C3` chỉ kiểm ca đường `stdout` đỏ (`**KET_LUAN: approve**`) cạnh tệp approve có `F07`, một bản cài đặt giữ nguyên `_human_merge` thoát sớm ở đầu `k4()` vẫn xanh trọn `C1`–`C7` và giết sạch đột biến, nhưng đánh rơi `offline:F07` khỏi K5 mỗi khi `--human-audit-comment` đỏ (vd K1 đỏ/`spec is None` hoặc thiếu `--human-remote-run`). (Chiều ngược lại: nếu dời `--offline-ket-qua` lên trên mà để lỗi ở đó ném sớm trước `_human_merge`, P3 từ `--human-audit-comment` hợp lệ lại bị rơi — nên hai đường cần gom lỗi độc lập thay vì thoát sớm.)
  5. **`B1` — Đột biến `chỉ thay lần đầu` còn khoảng mơ hồ với `str.replace(..., 1)`:**
     - Idiom thay chỗ giữ của `launcher.py:2864` là `[x.replace("{PROMPT_FILE}", ...) for x in lenh_con]`. Trong `B1`, hai đối số chỉ mang mỗi đối số một lần `{KET_QUA_FILE}`, nên đột biến tự nhiên nhất `x.replace("{KET_QUA_FILE}", tep, 1)` vẫn thay hết cả hai đối số (không làm đỏ `B1`).
- **Bằng chứng tự đo (Python 3.13.18 trên `cay-kho/` `9b76f86`):**
  - `launcher_test.py:15698–15715` (`r1252_ket_thuc_som_du_khoa` thử cả `probe`, `popen`, `prompt`) và dòng 17154 (`r1252_popen_loi_thieu_khoa` bám vào `snapshot_truoc_sha256` dòng 15713), dòng 17172 (`r1252_bo_dien_san_khoa` bỏ điền sẵn ở `ban_ghi` dòng 2821).
  - `packet_loop.py:3926–3930` (`_human_merge` đứng trước nhánh offline trong `k4`) và `packet_loop_test.py:21028` (`mc_bang_phu_thuoc`).
  - Python 3.13: `[x.replace("{KET_QUA_FILE}", "/abs/run/ket-qua.json", 1) for x in ["--out={KET_QUA_FILE}", "{KET_QUA_FILE}"]]` ⇒ `['--out=/abs/run/ket-qua.json', '/abs/run/ket-qua.json']` (`leftover=False`), trong khi lặp 2 lần trong một đối số (`--a={KET_QUA_FILE}&b={KET_QUA_FILE}`) ⇒ `leftover=True`.
- **Đề xuất sửa:**
  - `B6`: bỏ `(nếu bật)` — **bắt buộc bật `--chup-workspace`** cùng `{KET_QUA_FILE}` với `--run-root` ngoài workspace, khẳng định `trang_thai == "xong"`, `snapshot_ket_qua == "sach"`, `ket_qua_trang_thai == "co"` (và `_mo_thu_muc_luot` chỉ mở 1 lần khi dùng lại fd) ⇒ vừa giết chắc `đặt tệp kết quả trong workspace` (`ghi_workspace`, rc 16), vừa đo trực tiếp vòng đời dùng chung `dfd_luot` qua dòng 3057.
  - `B5`: bổ sung đường `prompt` (vd `[PY, "{PROMPT_FILE}", "{KET_QUA_FILE}"]` không `--prompt-file`, đúng mẫu `r1252_ket_thuc_som_du_khoa`) và đường `ghim lỗi` (tiêm `_mo_thu_muc_luot` ném `OSError` khi `_CO_DIR_FD=True` và `_danh_tinh` trả `None` khi `_CO_DIR_FD=False` ⇒ `Chan(MA_THAM_SO)`, 0 lần gọi `_phong`, `trang_thai == "hong"`, `ket_qua_trang_thai == "khong_chay"`), kèm chốt giá trị `ket_qua_tep` đúng quy ước đã chọn ở `(1d)`. Thay đột biến `bỏ khoá ở đường _phong` bằng `bỏ điền sẵn khoá ở ban_ghi sau _cap_id` (mẫu `r1252_bo_dien_san_khoa`) và thêm đột biến `nuốt lỗi ghim (vẫn sinh con)`.
  - `B2`: khôi phục khẳng định `run.json["ket_qua_tep"] == str(thu_muc / "ket-qua.json")` (tuyệt đối) kèm đột biến ghi đường dẫn tương đối/`None` cho `ket_qua_tep`.
  - `C3`: thêm ca `--human-audit-comment` đỏ (vd thiếu `--human-remote-run` hoặc K1 đỏ) + `--offline-run-json` + `--offline-ket-qua` approve có P3 `F07` ⇒ K5 vẫn nêu `offline:F07` (kèm đột biến kiểm `_human_merge` thoát sớm trước khi gom P3 offline; và giữ P3 của đường người khi đường tệp đỏ).
  - `B1`: đặt `{KET_QUA_FILE}` hai lần trong cùng một đối số (ngoài đối số thứ hai) để giết cả đột biến `x.replace(..., 1)` lẫn đột biến chỉ thay đối số đầu.

---

### `S11` · P3 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §8 đoạn chạy thử trên nền `9b76f86` (dòng 173–174).
- **Cơ chế:**
  - Dòng 173–174 ghi: *"Chạy thử trên nền `9b76f86` trước khi đóng băng: B1–B6, C1, C2, C3, C4, C7, D1 phải ra màu "chưa làm" **(cờ chưa tồn tại ⇒ lỗi tham số, hoặc 0 khớp)**; C5 và C6 xanh sẵn trên nền là đúng (răng từ đột biến)."*
  - Cụm *"cờ chưa tồn tại ⇒ lỗi tham số"* là tàn dư từ r2 khi launcher còn cờ `--ket-qua-tep`. Sau khi đổi Q9 ở r3, §6 khai rõ *"không thêm cờ dòng lệnh cho launcher"*. Trên nền `9b76f86`, `B1`–`B6` không thoát lỗi tham số mà chạy bình thường (`rc=0`), truyền nguyên văn chuỗi `"{KET_QUA_FILE}"` cho con và không ghi khoá `ket_qua_*` nào vào `run.json` — nên chúng vẫn ra màu "chưa làm", nhưng vì chỗ giữ không được thay và `run.json` thiếu khoá `ket_qua_*` (còn "cờ chưa tồn tại ⇒ lỗi tham số" chỉ áp cho `C1`–`C4` và các ca dùng `--offline-ket-qua` của `C7`, trong khi `D1` là "0 khớp").
- **Bằng chứng tự đo:** Chạy thật `python3 -B cay-kho/.claude/dev/launcher.py run --workspace cay-kho --run-root <tmp> -- python3 -c "import sys; print(sys.argv[1])" "{KET_QUA_FILE}"` trên nền `9b76f86` ⇒ `rc=0`, `stdout.log = '{KET_QUA_FILE}'`, `ket_qua_keys = []`.
- **Đề xuất sửa:** Sửa cụm trong ngoặc ở dòng 173–174 thành: *"(B1–B6: `{KET_QUA_FILE}` không được thay và `run.json` thiếu khoá `ket_qua_*`; C1–C4, C7: cờ `--offline-ket-qua` chưa tồn tại ⇒ lỗi tham số hoặc thiếu dòng `MIỄN-HỆ-QUẢ`; D1: 0 đoạn khớp)"*.

---

## Đã kiểm và sạch
- **Định danh, băm & ngữ pháp `ADR-0063` trên `SPEC.md` r3:**
  - `sha256sum SPEC.md` = `20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca` (khớp prompt).
  - `SPEC_R2.md` khớp `6c6e52b:ops/specs/K4-VERDICT-CO-BAM-r2.md` (`d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976`); `6d98058:ops/specs/K4-VERDICT-CO-BAM-r1.md` = `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3`.
  - `_che_khong_render` trả 0 lỗi, 0 byte `\r`, `bad_lines = []`, `packet_id = ['K4-VERDICT-CO-BAM']`, `revision = ['3']`, H1 khớp tuyệt đối.
- **Khai ADR, trần & quy tắc quản trị (§4, §5, §9, §10, §11, §12, §13):**
  - `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: cả 3 phép đo hiệu lực đạt (`cat-file -e` rc 0, `^1` rc 128, thuộc `rev-list --first-parent origin/master`, `is-shallow-repository == false`), không kèm `ADR-0052`.
  - `tran_dung_som: ADR-0069`, `windows: required`, không khai `dieu_kien_merge` (áp mặc định `ADR-0060` theo `ADR-0062` N1), không khối `nang_tran`, không ngân sách mềm.
  - `review_class: sensitive` đo khớp bằng `ops/lease_publish.py._tinh_lop_tu_write_set` trên đủ 5 đường dẫn của `write_set` (cả 5 tệp đều tồn tại trên `9b76f86`, ≤ 6 tệp, ước ~400 dòng thêm ≤ 450 của `ADR-0053`, có kế hoạch cắt mục 5 theo Q5). Mỗi mục `muc_tieu` 1–5 chiếu được vào đúng một tệp trong `write_set` (L2).
  - §10 `luat_dung`, §11 `pham_vi_e` (`E5`), §12 `hinh_dang_ke_thua` (`khong_ap_dung`), §13 thứ tự & lease đều khớp `ADR-0067`, `ADR-0069` và `soan-spec` L4/L7.
- **Khớp mã nền §3 và đối chiếu `#1788`/`#1796` trên `cay-kho/master` `9b76f86`:**
  - `packet_loop.py`: `k4` dòng 3926–3942, `_vl_noi_tai` dòng 7638 (`approve` sạch ⇒ `set()`; `approve` có P3 mở ⇒ `{'lop-p3'}`; `approve` có P2 mở ⇒ `ValueError`; `changes_requested` có P3 mở ⇒ `{'lop-p3'}`; `blocked` 0 finding ⇒ `set()`; `schema` sai / `loai: "dac_ta"` với 40 hex ⇒ `ValueError`).
  - `MAU_run_e83564b0.json` có đúng 47 khoá cấp đầu, 0 khoá `ket_qua_*`; `MAU_verdict_lop_ma-2.json` qua `_vl_noi_tai` trả `set()`; `ADR-0069-VERDICT-CHEP-TAY` có tại `docs/adr/0069-dung-som-vong-va.md:169`; commit `6bf7c6e`, `c9f5168` (#1788), `9b76f86` (#1796) đều tồn tại trên `cay-kho`.
  - Tương tác `#1788` (`mien_cong:`) ở `(3g)` và `C7` đầy đủ, không đụng `phu[...]` nên bảo toàn `mc_bang_phu_thuoc` (`packet_loop_test.py:21023`). Cổng D5 `#1796` (`packet_loop.py:4206–4294`) nằm trong `kiem-dong-wp`, không chồng lấn `kiem-merge` K4/K5 hay `launcher.py`.
  - `packet_loop.py doctrine-scan --root cay-kho` ⇒ `rc=0`, `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine`; `adr-song --root cay-kho` ⇒ `rc=0`, `69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1`.
- **Thiết kế Q9 mới (`{KET_QUA_FILE}` trong thư mục lượt) & chốt an ninh K4 trong phạm vi khai báo:**
  - `_cap_id` (`launcher.py:1914–1970`) tạo mới thư mục lượt bằng `mkdir(parents=False)` nguyên tử nên tệp `ket-qua.json` vắng lúc sinh con.
  - Thử trực tiếp `openat(dir_fd, ..., O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` trên Linux 3.13: tệp thường (`tiếng Việt` = 14 byte) ⇒ `is_reg=True`; vắng ⇒ `FileNotFoundError (ENOENT)`; symlink thường & symlink treo ⇒ `OSError (ELOOP)`; thư mục ⇒ `is_reg=False (S_ISDIR)`; FIFO ⇒ mở không chặn, `is_reg=False (S_ISFIFO)`; Unix socket ⇒ `OSError (ENXIO)`.
  - Nhánh K4 đường mới `(3a)`–`(3g)` cùng `C1`, `C2`, `C4`, `C5`, `C6`, `C7`: đọc một lần bằng `_doc_json`, chặn khoá trùng/`NaN`/`Infinity`, chặn TOCTOU đọc hai lần, chặn `run.json` sai `head`/`trang_thai`/`ma_thoat` (cả `False` lẫn `1`)/`ket_qua_trang_thai`/`ket_qua_sha256`, chặn `verdict_lop.v1` sai `packet_id`/`doi_tuong`/`ket_luan` (và kéo theo `schema`/`loai` qua `_vl_noi_tai`), chặn chuỗi rỗng `""` và nửa cặp kể cả khi có `--human-audit-comment`, chặn `id` P3 chứa khoảng trắng hay dấu phẩy `,`, cảnh báo `MIỄN-HỆ-QUẢ  K5` khi miễn K4.
  - `D1` trên `docs/GOI_AGENT_DA_NEN.md` nền `9b76f86`: cả 7 token đều cho 0 đoạn khớp, đạt L6(a)–(c) và đủ 5 đột biến; `B3`, `B4`, `G1`, `G2`, §14 rõ ràng và nhất quán (trừ các điểm đã tách vào `S01`, `S06`, `S11`).

## Không đo được
- **Nguồn ngoài mạng / GitHub:** Nội dung các comment GitHub dẫn ở §1–§3 (#1683 `issuecomment-7670309225`, #1695 `issuecomment-7869205992`, stdout gốc / trường `response` 2937 ký tự của run `e83564b0`, phiên chat Q1–Q12 và chỉ thị đổi Q9) và trạng thái lease sống trên remote (`ops/lease_publish.py ai-dang-giu` cho 5 tệp): không gọi mạng theo quy tắc review. (Xác nhận cục bộ từ lịch sử git `cay-kho`: `6bf7c6e49` merge #1774, `c9f5168da` merge #1788, `9b76f8684` merge #1796.)
- **Thực thi thật trên Windows:** Nhánh không `dir_fd` của `(1b)` (`lstat` reparse point, `(st_dev, st_ino)` trên Windows, hành vi `os.rename` thư mục lượt đang mở tệp trên Windows ở `B3`) và lượt ghép nền/ứng viên Windows M3 (`G2`): môi trường review là Linux, chỉ đo trực tiếp được trên máy chủ kho ở lượt M3.
- **Quyền đọc tệp trên tài khoản POSIX không phải root:** Container review chạy với `uid=0`, nên không đo trực tiếp `chmod 0o000` (nhánh `PermissionError` của `B3` đã chuyển sang tiêm qua helper).
- **Kích thước diff thật (`git diff --numstat`) và kết quả chạy bộ test/đột biến trên mã vá (`G1`, `G2`):** Đây là review đặc tả, chưa có mã triển khai.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/dac_ta-3.json` (đã kiểm qua `packet_loop.py kiem-verdict out/dac_ta-3.json --truoc dac_ta-2.json` ⇒ `rc=0`, `kiem-verdict HỢP LỆ: K4-VERDICT-CO-BAM dac_ta-3 ket_luan=changes_requested`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "dac_ta",
  "luot": 3,
  "doi_tuong": "20a1cca523da9fa61f1b8e9d749dddaf80910db92b72849c6fe8709ab2eb07ca",
  "luc": "2026-12-19T16:11:14Z",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "out/VERDICT.md",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "S01",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "muc": "P2"
    },
    {
      "id": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S11",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P3"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "finding_ids": [
        "S01"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [
        "S11"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Cả 3 lỗi lượt 2 của S01 đã được xử lý: đổi Q9 loại bỏ cờ --ket-qua-tep và đường dẫn do người gọi chọn nên triệt tiêu hẳn đối tượng abspath/sym/.. và NUL của (1a), đồng thời (1c) bổ sung đóng fd đã ghim trên mọi đường thoát; nhánh Windows ở (1b) đã kiểm S_ISREG và không reparse point trên lstat trước khi mở, xếp lệch (st_dev, st_ino) và đổi danh tính thư mục lượt vào khong_hop_le; (1d) giữ nguyên chay_cac_chot không ghi run.json (đo thật --expected-head 0000... trả rc=4, run_root không tồn tại). Tuy nhiên bản viết lại (1a)/(1d) sinh 3 lỗi hợp đồng và vòng đời ghim mới trên launcher.py 9b76f86: (1) (1a) yêu cầu dùng lại dfd_luot nếu --chup-workspace đã mở, còn (1b) mở ket-qua.json bằng dir_fd=fd SAU _cho_cay_chet_truoc_bam (dòng 3080) cùng khối băm log (dòng 3133), nhưng trên mã nền launcher.py dòng 3056–3057 đóng dfd_luot ngay cuối khối chup_workspace (đo Python 3.13: os.open với dir_fd đã đóng ném OSError errno=9 EBADF ⇒ mọi lượt reviewer có --chup-workspace rơi sai sang khong_doc_duoc); đồng thời dòng 2926 đang bọc _mo_thu_muc_luot bằng contextlib.suppress(OSError), nếu để lọt dfd_luot=None sang (1b) thì đo Python 3.13 cho thấy os.open('ket-qua.json', ..., dir_fd=None) im lặng mở ./ket-qua.json ngay tại CWD (đọc ra b'FROM_CWD'); (2) (1a) nói 'Ghim lỗi ⇒ lượt kết thúc trước khi sinh con theo (1d), không sinh con' nhưng không chốt mã thoát Chan, trang_thai ('hong'), đóng f_out/f_err hay giữ _khoa_chup_som khi bật --chup-workspace; (3) (1d) tự mâu thuẫn về ket_qua_tep sau _cap_id ('ket_qua_trang_thai: khong_chay, ba khoá còn lại null (ket_qua_tep null nếu chưa tới _cap_id)' — nếu cả ba khoá còn lại đều null thì vế trong ngoặc vô nghĩa, còn nếu ket_qua_tep là đường dẫn sau _cap_id thì chỉ hai khoá null), nêu chưa chính xác đường probe 'trước _cap_id' (dòng 2779 có gọi _cap_id trước _ghi_so; phải là trước lúc thay chỗ giữ) và bỏ sót đường KeyboardInterrupt trong _chup_an_toan (dòng 2906–2912)."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "C2 (dòng 164 SPEC.md r3) đã bổ sung phép đo đọc một lần trong tiến trình (bọc hàm mở tệp đếm số lần mở đường dẫn --offline-ket-qua == 1, kèm ca đổi nội dung tệp ở lần mở thứ hai khẳng định K4 vẫn kết luận theo lần đọc đầu) và đột biến 'đọc lại tệp để băm thay vì dùng sha của _doc_json'. Đối chiếu packet_loop.py:2968, _doc_json đọc bytes một lần qua Path(duong).read_bytes() và trả cặp (obj, sha256) trên cùng mảng byte."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Cả 3 lỗi lượt 2 của S04 đã được vá triệt để trên SPEC.md r3: (1) C4 (dòng 166) thêm hai ca chuỗi rỗng (--human-audit-comment hợp lệ + --offline-ket-qua \"\" ⇒ đỏ; --offline-run-json + --offline-stdout hợp lệ + --offline-ket-qua \"\" ⇒ đỏ), giết dứt điểm đột biến 'kiểm hiện diện bằng giá trị thật thay is not None'; (2) B2 (dòng 158) thêm ca thứ tự (cháu ghi sau khi con thoát hoặc tiêm qua _cho_cay_chet_truoc_bam theo mẫu _r387_va), giết đột biến 'băm trước _cho_cay_chet_truoc_bam'; (3) C2 (dòng 164) khôi phục ca 'ket_luan: approve còn một lớp mở P2' và chốt đối chứng 'loai: dac_ta với doi_tuong == H 40 hex' — tự đo trên _vl_noi_tai của packet_loop.py 9b76f86: cả hai đều ném ValueError ('approve mà còn lớp mở P0–P2' và 'doi_tuong sai độ dài/dạng theo loai')."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "4 trong 5 lỗ hở lượt 2 đã vá tốt: B3 chuyển sang tiêm PermissionError (chạy được cả root lẫn Windows), bọc FIFO trong tiến trình con có hạn giờ chuyển hết giờ thành TinHieuChotCa, đo ca tráo thư mục lượt ở cả _CO_DIR_FD=True và False; C3 thêm ca F07,F08 + đột biến chỉ cấm khoảng trắng; C7 phủ đủ --human-audit-comment, chỉ stdout, K5 đỏ + 5 đột biến; D1 đổi đúng theo Q9 mới với khẳng định đủ 'launcher tự cấp đường dẫn trong thư mục lượt' + 5 đột biến (đo trên GOI_AGENT_DA_NEN.md 9b76f86: 0 đoạn khớp). Tuy nhiên B5 vẫn hở và bản viết lại r3 sinh thêm lỗi đo lường L3 ở B6, B5, B2, C3, B1: (1) B6 ghi 'chup_workspace (nếu bật)' cho phép chạy không bật --chup-workspace ⇒ đột biến 'đặt tệp kết quả trong workspace' (đổi cả chỗ thay lẫn chỗ đọc vào workspace) vẫn ra xong/co và sống sót, đồng thời không ca nào trong B1–B6 bắt buộc đo cặp --chup-workspace + {KET_QUA_FILE} (bỏ lọt lỗi đóng sớm dfd_luot ở launcher.py:3057); (2) B5 chỉ đo probe và _phong (bỏ sót đường prompt có trong mẫu r1252_ket_thuc_som_du_khoa:15699 và bỏ trống hoàn toàn đường 'ghim lỗi' của 1a/1d), đồng thời đặt đột biến 'bỏ khoá ở đường _phong' mâu thuẫn kiến trúc launcher.py:2821 (muốn các đường prompt dòng 2849/2873 không gọi lại _ghi_so vẫn có 4 khoá thì phải điền sẵn ở ban_ghi dòng 2821 — khi ấy không còn chỗ gán riêng ở _phong nên đột biến 'bỏ khoá ở đường _phong' thành bất tử hoặc ép bỏ điền sẵn ở dòng 2821 làm hỏng 4 đường thoát sớm kia); (3) B2 đánh rơi kiểm tra giá trị tuyệt đối của run.json['ket_qua_tep'] so với r2 (không ca B1–B6 nào kiểm ket_qua_tep khi co); (4) C3 chỉ thử đường stdout đỏ khi kiểm gom P3 trước kết luận đỏ, còn packet_loop.py:3927–3930 chạy _human_merge đầu tiên trong k4 ⇒ giữ nguyên thứ tự ấy vẫn qua trọn C3 nhưng đánh rơi offline:F07 khi --human-audit-comment đỏ (trái 3c 'bất kỳ đường nào khác'); (5) B1 chỉ đặt {KET_QUA_FILE} mỗi đối số một lần nên đo Python 3.13 cho thấy đột biến x.replace('{KET_QUA_FILE}', tep, 1) vẫn thay hết cả hai đối số (leftover=False)."
    },
    {
      "finding_id_truoc": "S10",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "(3b) dòng 125–126 SPEC.md r3 đã sửa chính xác thành 'đối tượng qua _vl_noi_tai (không ném ValueError; hàm trả tập lớp mo, khác rỗng khi có P3 mở)', khớp phép đo trực tiếp trên packet_loop.py:7638–7688 (approve có P3 mở trả {'lop-p3'}, approve có P2 mở ném ValueError)."
    }
  ]
}
```

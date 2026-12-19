VERDICT: request_changes

# Review đặc tả lượt 2 — `K4-VERDICT-CO-BAM` r2 (Issue #1695)

## Định danh & môi trường đo
- **Đặc tả lượt 2:** `SPEC.md`, `sha256`: `d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976` (đo khớp bằng `sha256sum SPEC.md`).
- **Đặc tả lượt 1 tham chiếu:** `SPEC_R1.md`, `sha256`: `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3` (khớp blob `6d98058:ops/specs/K4-VERDICT-CO-BAM-r1.md`); verdict lượt 1: `VERDICT_DAC_TA_1.md`, `dac_ta-1.json`.
- **Kho nền `cay-kho/`:** `HEAD` `9b76f8684ca11d193af799a562046ebdef2336de`, `tree` `abd3e7e451a7d6fb57a6e2500ab244d653350685`, `git status --short` sạch (chỉ đọc, không sửa `cay-kho/` hay `SPEC.md`, không gọi mạng).
- **Thời điểm đo:** `2026-12-19T15:46:10Z` (Linux `uid=0`, Python 3.13).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine`.
- **Tổng hợp:** Đối chiếu 9 finding lượt 1 ⇒ `5 ĐÃ VÁ THẬT` (`S03`, `S05`, `S07`, `S08`, `S09`), `2 VÁ HỜ` (`S02`, `S06`), `2 VÁ SINH LỖI MỚI` (`S01`, `S04`); phát sinh thêm `1` finding mới (`S10`). Tổng mở ở lượt 2: **5 finding (`2 P1`, `3 P2`, `0 P3`) thuộc 3 lớp mở** (2 lớp đã đóng: `k4-k5-va-mien-cong-che-nhau`, `sai-luat-luat-dung-va-ma-e`) ⇒ **`request_changes`** (ADR-0060/ADR-0068 đòi 0 P0–P2 mở mới `approve`). Các quyết định Q1–Q12 của chủ kho được giữ nguyên.

---

## ĐỐI CHIẾU LƯỢT TRƯỚC (`S01`–`S09`)

| ID lượt 1 | `class_slug` (giữ lượt 1) | Nhãn | Bằng chứng tự đo |
|---|---|---|---|
| `S01` | `hop-dong-duong-dan-va-toctou-ket-qua` | **`VÁ SINH LỖI MỚI`** | Đã sửa cờ `append`, bỏ `resolve()` thành phần cuối, ghim `dir_fd`, mở `O_NOFOLLOW \| O_NONBLOCK`, băm sau `_cho_cay_chet_truoc_bam` và đọc một luồng. **Nhưng r2 sinh 3 lỗi mới trực tiếp trong `(1a)`/`(1b)`/`(1d)`:** (1) `(1a)` chạy `os.path.abspath(os.path.expanduser(raw))` TRƯỚC khi tách `(cha, ten)` — đo Python 3.13: `abspath` rút gọn `out/sub/.`, `out/sub/` thành `ten='sub'` và `out/no1/no2/..` thành `ten='no1'` (biến chốt `ten != '.' / '..'` thành mã chết), còn trên `<dir>/sym/../v.json` (`sym -> /other/real` có sẵn `/other/v.json`) `abspath` ghim nhầm `<dir>` (thấy vắng) trong khi OS `open()` đọc đúng tệp cũ `/other/v.json`; `(1a)` cũng chưa chốt chỉ `FileNotFoundError` là vắng (lỗi `OSError` khác/`ValueError` byte NUL phải ⇒ `Chan` mã 2) và chưa đóng `dir_fd` trong `finally`; (2) nhánh Windows của `(1b)` không kiểm `S_ISREG` trên `lstat` trước `open` ⇒ khi con tạo thư mục (`B3`), `open()` trên Windows ném `PermissionError` rơi sai sang `khong_doc_duoc` thay vì `khong_hop_le`, đồng thời thiếu trạng thái cho lệch `(st_dev, st_ino)`; (3) `(1d)` đòi ghi 4 khoá `khong_chay` khi *"chốt hay probe chặn"*, trái `launcher.py:2755`: chạy thật `launcher.py run --expected-head 0000...` trả `rc=4` và không tạo `run_root`/`run.json` nào (chỉ `chay_cac_probe` lỗi `e.probe is not None` dòng 2777 và các đường sau `_cap_id` qua `ban_ghi` dòng 2821 mới ghi `run.json`). Mang sang **`S01` (P1)**. |
| `S02` | `hop-dong-duong-dan-va-toctou-ket-qua` | **`VÁ HỜ`** | `(3b)` đã bắt buộc đọc `--offline-ket-qua` đúng một lần qua `_doc_json(a.offline_ket_qua, RC_GATE)` và `C2` đã thêm ca khoá trùng `ket_luan`, `NaN` cùng đột biến `thay _doc_json bằng json.loads`. Tuy nhiên vế TOCTOU đọc hai lần của `S02` vẫn **không có ca đo lẫn đột biến** trong `C2`: cài đặt gọi `_doc_json(a.offline_ket_qua, RC_GATE)[0]` để parse rồi gọi lại `Path(a.offline_ket_qua).read_bytes()` để băm (đúng mẫu dòng 3937–3938 `packet_loop.py`) vẫn xanh trọn `C1`–`C7` và giết sạch 11 đột biến của `C2`. Mang sang **`S02` (P2)**. |
| `S03` | `k4-k5-va-mien-cong-che-nhau` | **`ĐÃ VÁ THẬT`** | Đối chiếu `(3a)`, `(3c)`, `(3g)` với `packet_loop.py` `9b76f86` (dòng 3926–3948, 4038) và `packet_loop_test.py:21023`: `(3a)` xét hiện diện mọi cờ offline bằng `is not None` và chặn nửa cặp kể cả khi có `--human-audit-comment`; `(3c)` buộc gom P3 từ tệp đọc được và qua `_vl_noi_tai` TRƯỚC khi K4 kết luận đỏ vì bất kỳ đường nào khác, và siết `id` P3 khớp `[A-Za-z0-9_.-]+` (chặn cả khoảng trắng lẫn dấu phẩy `,` để khớp `re.fullmatch(rf"mien_p3: {h} (\S+)")` và `split(",")` ở dòng 3946); `(3g)` thêm dòng `  MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn` khi K4 miễn mà có `--offline-ket-qua` hay `--human-audit-comment` và K5 đạt, không đổi bảng `phu` nên giữ nguyên `mc_bang_phu_thuoc`. (Phần thiếu ca test `""` ở `C4` và dấu phẩy `,` ở `C3` thuộc lớp `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`, báo ở `S04` và `S06`.) |
| `S04` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`VÁ SINH LỖI MỚI`** | Đã xử lý đủ 5 điểm bất tử/bị che ở r1 (`schema`/`loai` tách thành đối chứng hệ quả `_vl_noi_tai`, `ma_thoat: False` + `1`, `vang` giữ băm khớp, `changes_requested` có P3 mở + `blocked` 0 finding, bỏ đột biến `đẩy cả lớp đã đóng` ở `C3`). **Nhưng r2 sinh 2 đột biến sống sót mới làm `G1` bất khả thi và làm rơi 1 ca cốt lõi của r1:** (1) `C4` đòi giết `kiểm hiện diện bằng giá trị thật thay is not None`, nhưng KHÔNG một ca nào trong `C1`–`C7` truyền chuỗi rỗng `""` nên `bool(x) == (x is not None)` trên mọi ca ⇒ đột biến sống 100%; (2) `B2` đòi giết `băm trước _cho_cay_chet_truoc_bam`, nhưng ca `B2` chỉ cho con ghi P rồi thoát 0 ⇒ P đã ghi xong trước `p.wait()` và trước `_cho_cay_chet_truoc_bam` ⇒ đột biến sống 100%; (3) viết lại `C2` đánh rơi ca r1 `bản ghi approve còn lớp mở P2 (bị _vl_noi_tai từ chối)` (chính là bất biến §3 mục 6), và đối chứng `loai: "dac_ta"` chưa chốt `doi_tuong == H` (40 hex). Mang sang **`S04` (P1)**. |
| `S05` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`ĐÃ VÁ THẬT`** | §7(2), §7(4), §8 mở đầu và `G1` đã tách đúng `TinHieuChotCa` (`launcher_test.py:190`) với `ChotB4(tên_ca, …)` (`packet_loop_test.py:19848`, thêm `"cong_c_k4v_"` vào nhánh `ChotB4` của `chay_suite` dòng 9261); `G1` tách lệnh `launcher_test.py`, `launcher_test.py --dot-bien`, `packet_loop_test.py` (chạy cả `MUTANTS`), và đòi bằng chứng dương `doctrine-scan --root .` (`sạch`, số tệp > 0, `0 chỗ chép doctrine` — tự chạy trên `cay-kho`: `rc=0`, `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine`). |
| `S06` | `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | **`VÁ HỜ`** | Đã vá `B1` (`đặt chốt sau chay_cac_probe`), `B2` (đường dẫn tương đối + UTF-8 nhiều byte + đột biến `ket_qua_byte`), `C2` (`trang_thai == "ghi_workspace"` + đột biến) và 5 phép thử `D1`. **Nhưng vẫn còn 5 lỗ hở L3/L6 ở `B3`, `B5`, `C3`, `C7`, `D1`:** (1) `B3` cho `P không đọc được` dùng `chmod` và bỏ qua trên `root` (tự đo `uid=0`: `chmod 0o000` vẫn đọc ra `b'secret'`), làm đột biến `không bắt OSError` sống (`SAI`) hoặc `KHONG_DO` trên container `root` và Windows (thay vì tiêm `PermissionError` qua helper như `r1252_khong_do_duoc` dòng 15275, kèm chuyển `OSError` không mong muốn thành `TinHieuChotCa` tránh `loi` tín dụng giả ở `cham_mot_ca:235`); ca FIFO thiếu hạn giờ chuyển treo thành `TinHieuChotCa` trong khi `chay_dot_bien:19784` chạy in-process không timeout ⇒ đột biến `mở không O_NONBLOCK` treo vĩnh viễn; ca đổi thư mục cha bỏ trống nhánh dự phòng `_danh_tinh`; (2) `B5` nêu *"chốt nền chặn"* sai hợp đồng `launcher.py` (`chay_cac_chot` không ghi `run.json`) và chưa đo đủ hai vị trí `_ghi_so` trước sinh con (`probe` dòng 2777 và `ban_ghi` dòng 2821 / `_phong` lỗi); (3) `C3` chỉ thử `F 07` (khoảng trắng), thiếu `F07,F08` (dấu phẩy); (4) `C7` không đo `--human-audit-comment`, stdout-only và K5 không `dat`; (5) `D1` chỉ khớp `thư mục cha` thiếu vế khẳng định `phải có sẵn` (L6b). Mang sang **`S06` (P2)**. |
| `S07` | `sai-luat-luat-dung-va-ma-e` | **`ĐÃ VÁ THẬT`** | Đối chiếu §10 (dòng 173–184) với `ADR-0067` (bảng E1–E5, QĐ2/QĐ4/QĐ5), `ADR-0069` Q3 và `soan-spec` L7: (i) dẫn protocol §12 và `ADR-0069` Q2–Q4 (thu hẹp/tách, không `nang_tran`, không E2 vì trần); (ii) xếp duyệt băm đặc tả, revision mở rộng `write_set`, cấp lease, duyệt merge M7 vào `E5`; (iii) xếp Windows M3 offline quá hạn / quota CI / credential chết vào `E2`; (iv) xếp đảo Q1–Q12 vào `E3`; cả ba mã đều ghi đủ dữ kiện bắt buộc mang theo theo bảng `ADR-0067`. |
| `S08` | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | Cột `mục tiêu` của `C6` đã đổi sang `3e` (dòng 159); dòng chạy thử nền `9b76f86` (dòng 165–166) đã thêm `C2`, `C7` vào nhóm "chưa làm" và chuyển `C6` sang nhóm xanh sẵn trên nền cùng `C5` (răng từ đột biến), khớp phép đo trên nền `9b76f86`. |
| `S09` | `sai-so-lieu-tham-chieu-va-phan-loai-nen` | **`ĐÃ VÁ THẬT`** | Tự kiểm đủ 4 điểm: §3 mục 4 sửa thành `47 khoá cấp đầu` (đo khớp `len(MAU_run_e83564b0.json) == 47`); §6 sửa `xem §12` thành `xem §14`; §13 ghi rõ `docs/GOI_AGENT_DA_NEN.md chưa đo lúc ấy` và trạng thái đã merge của `#1788 (c9f5168)` và `#1796 (9b76f86)` (khớp `git log`); §14 thêm gạch đầu dòng K4 chỉ chạy `_vl_noi_tai`, không chạy `_vl_chuyen`. |

---

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `hop-dong-duong-dan-va-toctou-ket-qua` | P1 | 2 (`S01`, `S02`) | `mo` |
| `k4-k5-va-mien-cong-che-nhau` | — | 0 | `dong` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P1 | 2 (`S04`, `S06`) | `mo` |
| `sai-luat-luat-dung-va-ma-e` | — | 0 | `dong` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | P2 | 1 (`S10`) | `mo` |

---

## Chi tiết từng finding còn mở

### `S01` · P1 · `hop-dong-duong-dan-va-toctou-ket-qua`
- **Chỗ trong đặc tả:** §7 mục 1 `(1a)` (dòng 89–96), `(1b)` (dòng 97–105), `(1d)` (dòng 107–108).
- **Cơ chế:**
  1. **`(1a)` dùng `os.path.abspath(os.path.expanduser(raw))` TRƯỚC khi tách `(cha, ten)` làm chết chốt `ten != '.' / '..'` và lái sai thư mục cha khi có `symlink/..`:**
     - Trong Python, `os.path.abspath` gọi `os.path.normpath`: cắt dấu phân cách cuối (`/`) và rút gọn từ vựng `/.` lẫn `/..` TRƯỚC bước tách. Hậu quả:
       - Mệnh đề *"tên tệp khác rỗng, khác `.` và `..`"* trở thành **mã chết** đối với `.` và `..`.
       - Đầu vào mang hình dạng thư mục như `out/sub/.`, `out/sub/`, `out/no1/no2/..` (khi `out` đã tồn tại còn `sub`/`no1` chưa tồn tại) bị rút gọn thành `(cha=".../out", ten="sub"|"no1")` và lọt qua `(1a)` như tệp thường.
       - Nghiêm trọng hơn với symlink trong đường dẫn cha: nếu `<dir>/sym` là symlink trỏ tới `/other/real` (và `/other/v.json` ĐÃ tồn tại sẵn), đầu vào `--ket-qua-tep <dir>/sym/../v.json` bị `os.path.abspath` rút gọn từ vựng thành `<dir>/v.json` (vắng ⇒ qua `(1a)` và ghim `<dir>`), trong khi hệ điều hành và tiến trình con giải tham chiếu `sym` trước `..` nên mở đúng tệp cũ `/other/v.json`.
     - Ngoài ra, `(1a)` chỉ viết *"`os.lstat(ten, dir_fd=fd)` thành công, kể cả symlink treo"*, chưa đóng hai ca lỗi fail-closed: (i) `lstat` ném `OSError` khác `FileNotFoundError` (vd `PermissionError` khi thư mục cha quyền `0444`, mở được bằng `O_RDONLY | O_DIRECTORY` nhưng không có bit `+x`) hay `ValueError` (byte NUL `\x00` trong tên tệp) phải ⇒ `Chan` mã 2 (chỉ `FileNotFoundError` mới là vắng); (ii) phải đóng `dir_fd` đã ghim trong khối `finally` trên mọi đường thoát sớm của `lenh_run` để không rò rỉ file descriptor.
  2. **Nhánh Windows của `(1b)` phân loại sai thư mục thành `khong_doc_duoc` (làm vỡ `B3` trên Windows M3 `G2`) và thiếu kết cục lệch `(st_dev, st_ino)`:**
     - `(1b)` ghi: *"Windows: kiểm `_danh_tinh` của thư mục cha còn bằng lúc khởi chạy, `lstat` không phải reparse point, rồi mở và so `(st_dev, st_ino)` giữa `lstat` và `fstat`; `fstat` phải `S_ISREG`... `khong_hop_le` khi là symlink (kể cả treo), thư mục, FIFO hay mọi thứ không `S_ISREG`... `khong_doc_duoc` khi mở hay đọc ném `OSError` khác."*
     - Trên Windows, nếu tiến trình con tạo `P` là một **thư mục** (ca bắt buộc của `B3`), `lstat(P)` thành công và KHÔNG phải reparse point; sau đó `os.open(P, O_RDONLY)` trên Windows ném **`PermissionError` (WinError 5 / `EACCES`)** (CRT/Win32 không mở thư mục bằng `open()` thường). Theo đúng câu chữ `(1b)`, thư mục sẽ bị xếp vào `khong_doc_duoc` thay vì `khong_hop_le`, trái với chính `(1b)` và làm đỏ `B3` trên Windows M3 (`G2`).
     - Đồng thời, bảng trạng thái ở `(1b)` chưa liệt kê trường hợp `(st_dev, st_ino)` giữa `lstat` và `fstat` lệch nhau (phải là `khong_hop_le`).
  3. **`(1d)` mâu thuẫn hợp đồng nền `launcher.py` (`chay_cac_chot` không tạo `run.json`):**
     - `(1d)` viết: *"Lượt kết thúc trước khi sinh con (**chốt** hay probe chặn) mà đã khai cờ thì bốn khoá vẫn có, `ket_qua_trang_thai: "khong_chay"`, băm và byte `null`."*
     - Trên nền `cay-kho/.claude/dev/launcher.py` `9b76f86`, `chay_cac_chot(a)` (dòng 2755) ném `Chan` TRƯỚC `_cap_id(run_root)` và **không bao giờ tạo thư mục lượt hay ghi `run.json`**. Các đường thoát trước khi sinh con thật sự có ghi `run.json` (tương ứng đúng hai chỗ đặt `_khoa_chup_som` ở dòng 2784 và 2821) là: (i) `chay_cac_probe` thất bại có `e.probe is not None` (`giai_doan: "probe"`, dòng 2777); và (ii) các đường sau `_cap_id` đi qua `ban_ghi` (dòng 2821–2943: prompt TOCTOU, `{PROMPT_FILE}` thiếu `--prompt-file`, ngắt/quá hạn khi chụp đầu, `_phong` lỗi `OSError`/`ValueError`). Giữ chữ *"chốt hay probe chặn"* sẽ ép executor hoặc đổi hành vi `chay_cac_chot` (phá hợp đồng cũ của `launcher.py`), hoặc viết ca `B5` không khớp đặc tả.
- **Bằng chứng tự đo (Python 3.13 trên `cay-kho/` `9b76f86` và thư mục tạm trong `out/`):**
  - `os.path.split(os.path.abspath(os.path.expanduser(raw)))`:
    - `'out/sub/.'` ⇒ `ten='sub'` (trong khi `os.path.split` trên chuỗi thô trả `cha='out/sub', ten='.'`);
    - `'out/sub/'` ⇒ `ten='sub'` (chuỗi thô: `cha='out/sub', ten=''`);
    - `'out/no1/no2/..'` ⇒ `ten='no1'` (chuỗi thô: `cha='out/no1/no2', ten='..'`).
  - Với `a/sym -> other/real` và `other/v.json` chứa `{"old": true}`:
    - `abspath-first` trên `a/sym/../v.json` ⇒ ghim `.../a`, `lexists` = `False`;
    - `split-first` + `realpath(cha)` ⇒ ghim `.../other`, `lexists` = `True`;
    - `open(".../a/sym/../v.json").read()` ⇒ `'{"old": true}'`.
  - Chạy thật `python3 cay-kho/.claude/dev/launcher.py run --workspace cay-kho --run-root <tmp>/runs --expected-head 0000... -- python3 -c pass`: `rc=4`, `run_root exists: False`, `entries: []`.
- **Đề xuất sửa:**
  - `(1a)`: kiểm byte NUL (`\x00` ⇒ `Chan` mã 2) và tách `cha, ten = os.path.split(os.path.expanduser(raw))` TRƯỚC mọi chuẩn hoá (không dùng `abspath` trước khi tách); cấm `ten in ("", ".", "..")` hoặc chứa dấu phân cách đường dẫn; sau đó `cha_real = os.path.realpath(cha or ".")` và ghim `cha_real` (`O_RDONLY | O_DIRECTORY` hoặc `_danh_tinh` kèm kiểm `S_ISDIR`); chỉ `FileNotFoundError` từ `lstat` là vắng, mọi `OSError`/`ValueError` khác ⇒ `Chan` mã 2; đóng `dir_fd` trong `finally` của `lenh_run`.
  - `(1b)`: nhánh Windows kiểm cả `not reparse_point` LẪN `S_ISREG(st_l.st_mode)` trên `lstat` TRƯỚC khi mở (khác `S_ISREG` hoặc là reparse point ⇒ `khong_hop_le`), rồi mở và so `(st_dev, st_ino)` với `fstat` cùng `S_ISREG(st_f.st_mode)` (lệch ⇒ `khong_hop_le`).
  - `(1d)`: sửa *"chốt hay probe chặn"* thành *"mọi đường kết thúc sớm trước khi sinh con có ghi `run.json` (`chay_cac_probe` lỗi có `e.probe`, và các đường sau `_cap_id` như lỗi prompt/chụp đầu/`_phong` — cùng các vị trí `_ghi_so` của `_khoa_chup_som`)"*; giữ nguyên hành vi `chay_cac_chot` không tạo `run.json`.

---

### `S02` · P2 · `hop-dong-duong-dan-va-toctou-ket-qua`
- **Chỗ trong đặc tả:** §7 mục 3 `(3b)` (dòng 116–117), §8 `C2` (dòng 155).
- **Cơ chế:**
  - `(3b)` đã quy định *"đọc `--offline-ket-qua` ĐÚNG MỘT LẦN bằng `_doc_json(a.offline_ket_qua, RC_GATE)` (lấy cả đối tượng và sha256 trên cùng mảng byte)"*, nhưng `C2` chỉ kiểm `khoá trùng ket_luan`, `giá trị NaN` và đột biến `thay _doc_json bằng json.loads`.
  - Nếu executor viết theo đúng thói quen của đường stdout cũ (`packet_loop.py:3937–3938`): gọi `v = _doc_json(a.offline_ket_qua, RC_GATE)[0]` để parse JSON rồi gọi thêm `hashlib.sha256(Path(a.offline_ket_qua).read_bytes()).hexdigest()` để so băm, bản cài đặt đó:
    - vẫn từ chối khoá trùng và `NaN`;
    - vẫn đạt trọn `C1`–`C7` và giết sạch cả 11 đột biến của `C2`;
    - nhưng **đọc tệp hai lần**, mở lại nguyên cửa sổ TOCTOU giữa lúc parse và lúc băm mà `S02` đã chỉ ra.
  - Theo luật L3 (`soan-spec`), thuộc tính *"đọc đúng một lần"* ở `(3b)` chưa có phép đo và đột biến làm đỏ.
- **Bằng chứng tự đo:** Đối chiếu trực tiếp `SPEC.md` dòng 116–117 (`(3b)`) và dòng 155 (`C2`) với `packet_loop.py` dòng 2968 (`_doc_json` trả `(obj, sha256)`) và dòng 3937–3938 (`k4` đường cũ gọi `_doc_json(...)[0]` và `Path(...).read_bytes()` tách rời).
- **Đề xuất sửa:** Thêm vào `C2` một ca kiểm trong tiến trình (bọc `Path.read_bytes` hoặc đổi nội dung tệp ở lần đọc thứ hai / đếm số lần đọc `--offline-ket-qua` phải bằng `1`) kèm đột biến `đọc lại tệp để băm thay vì dùng sha từ _doc_json`.

---

### `S04` · P1 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §8 `B2` (dòng 149), `C2` (dòng 155), `C4` (dòng 157), `G1` (dòng 162).
- **Cơ chế (vi phạm luật L3 của `soan-spec` — làm `G1` bất khả thi vì đột biến sống sót):**
  1. **`C4` — Đột biến `kiểm hiện diện bằng giá trị thật thay is not None` KHÔNG BỊ GIẾT bởi bất kỳ ca nào trong `C1`–`C7`:**
     - `C4` đòi giết đột biến này, nhưng tất cả các ca trong `C4` (và toàn bộ `C1`–`C7`) chỉ truyền đường dẫn tệp khác rỗng hoặc bỏ qua cờ (`None`); **không một ca nào truyền chuỗi rỗng `""`** cho `--offline-ket-qua`, `--offline-run-json` hay `--offline-stdout`.
     - Với mọi `x` khác rỗng và với `None`, `bool(x) == (x is not None)` ⇒ đột biến sống sót 100%, làm `G1` thất bại.
  2. **`B2` — Đột biến `băm trước _cho_cay_chet_truoc_bam` KHÔNG BỊ GIẾT bởi phép đo `B2`:**
     - `B2` mô tả phép đo duy nhất: *"P tương đối; con ghi P nội dung UTF-8 nhiều byte (tiếng Việt) rồi thoát 0 ⇒ `ket_qua_trang_thai == "co"`..."*.
     - Vì tiến trình con đã ghi xong P TRƯỚC khi thoát (trước khi `p.wait()` trả về), dời khối băm P lên TRƯỚC `_cho_cay_chet_truoc_bam` vẫn đọc được trọn vẹn tệp P đã ghi xong ⇒ `B2` vẫn XANH ⇒ đột biến sống sót 100%, làm `G1` thất bại.
  3. **`C2` — Đánh rơi ca cốt lõi từ r1 (`approve` còn lớp mở P2) và đối chứng `loai: "dac_ta"` thiếu ràng buộc `doi_tuong`:**
     - `SPEC_R1.md` dòng 111 có ca *"bản ghi approve còn lớp mở P2 (bị `_vl_noi_tai` từ chối)"* (khớp đúng bất biến cốt lõi ở §3 mục 6). Khi viết lại `C2` ở r2, ca này bị **xóa mất**, chỉ còn đối chứng `schema sai; loai: "dac_ta"`.
     - Đồng thời, đối chứng `loai: "dac_ta"` chưa chốt `doi_tuong` dùng `H` (40 hex): nếu fixture đặt `doi_tuong` 64 hex (hợp lệ cho `dac_ta`), phép so `doi_tuong == H` chặn trước nên ca ấy không còn đo `_vl_noi_tai` (cần ghi rõ: `loai: "dac_ta"` kèm `doi_tuong == H` 40 hex, cộng khôi phục ca `approve` còn lớp mở P2 để giết `bỏ gọi _vl_noi_tai` trên đúng quy tắc nghiệp vụ chính).
- **Bằng chứng tự đo:**
  - Kiểm từng ca `C1`–`C7` trong `SPEC.md` dòng 154–160: 0 ca truyền `""` cho bất kỳ cờ `--offline-*` nào.
  - Kiểm `launcher.py` dòng 2980–3150: `p.wait()` kết thúc ở dòng 2980/2984, `_cho_cay_chet_truoc_bam` chạy ở dòng 3080; con ghi P trước khi thoát ⇒ tệp tồn tại trước dòng 3080.
  - So sánh `SPEC_R1.md` dòng 111 với `SPEC.md` dòng 155: cụm *"bản ghi approve còn lớp mở P2"* biến mất khỏi `C2`.
- **Đề xuất sửa:**
  - `C4`: thêm ca chuỗi rỗng, ví dụ `--human-audit-comment <hợp lệ> --offline-ket-qua ""` và/hoặc `--offline-run-json <hợp lệ> --offline-stdout <hợp lệ> --offline-ket-qua ""` ⇒ K4 đỏ (dưới `bool(...)`, `""` bị nuốt thành vắng ⇒ K4 xanh, giết dứt điểm đột biến `is not None`).
  - `B2`: thêm ca thứ tự — tiến trình con không ghi P, hook `_cho_cay_chet_truoc_bam` (trong tiến trình thử, tương tự mẫu `_r387_va` ở `launcher_test.py:16860`) ghi P khi được gọi (hoặc cháu ghi P sau khi con thoát) ⇒ băm trước `_cho_cay_chet_truoc_bam` thấy `vang` và làm `B2` đỏ bằng `TinHieuChotCa` trên cả Linux lẫn Windows.
  - `C2`: khôi phục ca `ket_luan: "approve"` còn một lớp mở P2 (bị `_vl_noi_tai` từ chối), và ghi rõ đối chứng `loai: "dac_ta"` giữ `doi_tuong == H` (40 hex).

---

### `S06` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §8 `B3` (dòng 150), `B5` (dòng 152), `C3` (dòng 156), `C7` (dòng 160), `D1` (dòng 161).
- **Cơ chế (đạt hình thức mà chốt vẫn hở hoặc hỏng khi chạy đột biến — vi phạm L3 và L6):**
  1. **`B3` — Ca `P không đọc được` dùng `chmod` bỏ qua trên `root`, ca FIFO chưa bọc hạn giờ chống treo, và bỏ nhánh dự phòng `_danh_tinh`:**
     - Trên container chạy bằng `root` (`uid=0`, đúng môi trường thi công/review thực tế) và trên Windows (`G2`), `chmod 0o000` không chặn được việc đọc tệp. Nếu bỏ qua phần này bên trong ca gộp `B3`, đột biến `không bắt OSError` sẽ **sống sót (`SAI`, làm hỏng `G1`)**; nếu tách ca riêng trả chuỗi bỏ qua, đột biến thành `KHONG_DO` trên `root` và thêm ca `skipped` trên Windows M3. Hơn nữa, nếu ca chạy trong tiến trình mà không chuyển `OSError` văng từ `lenh_run` thành `TinHieuChotCa` (hoặc chạy tiến trình con), `cham_mot_ca` (`launcher_test.py:235`) sẽ xếp ngoại lệ `OSError` của đột biến `không bắt OSError` là `loi` (**tín dụng giả**)! Tiền lệ chuẩn đã có sẵn trong `launcher_test.py:15275` (`r1252_khong_do_duoc`): tiêm `PermissionError` qua helper mở/đọc để chạy và giết đột biến trên mọi nền (`root`, non-root, Windows).
     - Với ca FIFO và đột biến `mở không O_NONBLOCK`: `chay_dot_bien()` (`launcher_test.py:19784`) gọi `cham_mot_ca(fn)` **trong tiến trình không có timeout**. Nếu ca FIFO không chạy qua tiến trình con hoặc luồng có hạn giờ ngắn (đổi `TimeoutExpired` thành `bang(False, ...)` để ném `TinHieuChotCa`), đột biến `mở không O_NONBLOCK` sẽ **treo vĩnh viễn** `launcher_test.py --dot-bien`.
     - Ca đổi thư mục cha trong `B3` chỉ ghi `(chỉ nền có dir_fd)` và không có đột biến cho nhánh dự phòng `_danh_tinh` (Windows), dù `r1252_doi_to_tien_thu_muc_luot` (`launcher_test.py:15663`) đã chứng minh đo được cả `_CO_DIR_FD = True` lẫn `_CO_DIR_FD = False` ngay trên Linux.
  2. **`B5` — Sai tên đường thoát sớm (`chốt nền`) và thiếu độ phủ hai vị trí `_ghi_so`:**
     - `B5` ghi *"khai cờ mà chốt nền chặn trước khi sinh con ⇒ bốn khoá có, `khong_chay`"*, nhưng `chay_cac_chot` không ghi `run.json` (xem `S01` mục 3). Hai vị trí `_ghi_so` thật sự trước khi sinh con là `probe` lỗi (`launcher.py:2777`) và `ban_ghi` sau `_cap_id` (`launcher.py:2821`, phủ lỗi `_phong`/prompt/chụp đầu). Như tiền lệ `r1252_ket_thuc_som_du_khoa` (`launcher_test.py:15693`, `17154`, `17172`), `B5` cần đo CẢ HAI vị trí (probe lỗi và `_phong`/prompt lỗi) cùng hai đột biến tương ứng.
  3. **`C3` — Thiếu ca `id` P3 chứa dấu phẩy `,`:**
     - `C3` chỉ thử `id` P3 là `"F 07"` (khoảng trắng). Một cài đặt chỉ cấm khoảng trắng (`not any(c.isspace() ...)` thay vì `[A-Za-z0-9_.-]+`) vẫn xanh trọn `C3` và giết `bỏ kiểm mẫu id`, nhưng để lọt `"F07,F08"` làm gãy `split(",")` của K5 (`packet_loop.py:3946`).
  4. **`C7` — Thiếu ca kiểm điều kiện đầy đủ của `(3g)`:**
     - `(3g)` đòi in `MIỄN-HỆ-QUẢ  K5` khi *"K4 miễn VÀ có `--offline-ket-qua` hay `--human-audit-comment` VÀ K5 đạt"*, nhưng `C7` chỉ đo `--offline-ket-qua` đỏ (khi miễn và không miễn). Một cài đặt bỏ vế `or a.human_audit_comment is not None`, hoặc bỏ lọc đường stdout-only (in thừa khi miễn K4 trên đường cũ), hoặc bỏ vế `and "K5" in dat` vẫn xanh trọn `C7`.
  5. **`D1` — L6(b) thiếu vế khẳng định cho `thư mục cha`:**
     - §7(5) đòi mô tả *"thư mục cha phải có sẵn và tệp phải vắng lúc khởi chạy"*, nhưng `D1` chỉ khớp cụm danh từ `thư mục cha` (không kèm `phải có sẵn`) ⇒ đoạn viết ngược *"thư mục cha không cần có sẵn"* vẫn xanh `D1`.
- **Bằng chứng tự đo (Python 3.13 trên `cay-kho/` `9b76f86`):**
  - Container `uid=0`: tạo tệp `chmod 0o000`, `os.open(..., O_RDONLY | O_NOFOLLOW | O_NONBLOCK, dir_fd=dfd)` + `os.read` trả nguyên `b'secret'`.
  - Đọc trực tiếp `launcher_test.py`: `cham_mot_ca` dòng 235 (`except Exception: return "loi"`), `r1252_khong_do_duoc` dòng 15275 (tiêm `PermissionError`), `r1252_doi_to_tien_thu_muc_luot` dòng 15663 (chạy cả `_CO_DIR_FD = False`), `r1252_ket_thuc_som_du_khoa` dòng 15693 (thử cả `probe`, `popen`, `prompt`), `chay_dot_bien` dòng 19784 (gọi `cham_mot_ca` không timeout).
- **Đề xuất sửa:**
  - `B3`: đổi ca `P không đọc được` sang tiêm `PermissionError` qua helper (chạy được cả `root`, non-root và Windows, bọc chạy con hoặc bắt `OSError` → `bang(False, ...)` để ném `TinHieuChotCa`); ghi rõ ca FIFO chạy có hạn giờ ngắn chuyển `TimeoutExpired` thành `TinHieuChotCa`; mở rộng ca đổi thư mục cha đo cả hai chế độ `_CO_DIR_FD = True` và `_CO_DIR_FD = False` kèm đột biến bỏ kiểm `_danh_tinh`.
  - `B5`: đổi *"chốt nền chặn"* thành *"hai đường thoát sớm trước khi sinh con có ghi `run.json`: `chay_cac_probe` hỏng (`e.probe`) và `_phong`/prompt lỗi sau `_cap_id`"*, mỗi đường một đột biến.
  - `C3`: thêm ca `id` P3 chứa dấu phẩy (`F07,F08` ⇒ K4 đỏ).
  - `C7`: bổ sung ca K4 miễn trên đường `--human-audit-comment` đỏ ⇒ có dòng `MIỄN-HỆ-QUẢ  K5`, và ca K4 miễn trên đường chỉ `--offline-stdout` (không `--offline-ket-qua`, không `--human-audit-comment`) hoặc K5 đỏ ⇒ không có dòng ấy.
  - `D1`: khớp cụm đầy đủ `thư mục cha phải có sẵn` (hoặc tương đương đầy đủ khẳng định) thay vì chỉ `thư mục cha`, kèm đột biến đổi thành `thư mục cha không cần có sẵn` ⇒ đỏ.

---

### `S10` · P2 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §7 mục 3 `(3b)` (dòng 119).
- **Cơ chế:**
  - `(3b)` dòng 119 ghi điều kiện đạt của đường mới: **`đối tượng qua _vl_noi_tai (tập lỗi rỗng)`**.
  - Trên nền `cay-kho/.claude/dev/packet_loop.py` `9b76f86` (dòng 7638–7688), `def _vl_noi_tai(d) -> set:` **không trả về tập lỗi**:
    - Khi bản ghi vi phạm luật, `_vl_noi_tai` **ném `ValueError`** qua `_vl_can(...)` (dòng 7626, xem cách gọi ở `cmd_kiem_verdict` dòng 7711–7719).
    - Khi bản ghi hợp lệ, `_vl_noi_tai` **trả về tập `class_slug` đang ở trạng thái `"mo"`**: `return {x["class_slug"] for x in bl if x["trang_thai"] == "mo"}` (dòng 7688).
  - Với một bản ghi `approve` hợp lệ CÓ lớp P3 mở (đúng trường hợp của `(3c)` và `C3`), `_vl_noi_tai(v)` trả tập **KHÁC RỖNG** (vd `{'lop-p3'}`).
  - Câu chú thích sai *"tập lỗi rỗng"* trong yêu cầu chuẩn `(3b)` tự mâu thuẫn với `(3c)`/`C3`: nếu executor bám nguyên văn kiểm `not _vl_noi_tai(v)`, mọi bản ghi `approve` còn P3 mở sẽ bị K4 từ chối oan.
- **Bằng chứng tự đo (Python 3.13 trên `cay-kho/.claude/dev/packet_loop.py` `9b76f86`):**
  - `_vl_noi_tai(MAU_verdict_lop_ma-2.json)` ⇒ `set()` (vì 0 lớp mở).
  - `_vl_noi_tai(bản ghi approve có P3 mở F07)` ⇒ `{'lop-p3'}` (`bool == True`, KHÔNG phải tập lỗi).
  - `_vl_noi_tai(bản ghi approve có P2 mở F01)` ⇒ ném `ValueError: approve mà còn lớp mở P0–P2` (không trả tập lỗi).
- **Đề xuất sửa:** Sửa `(3b)` dòng 119 từ `đối tượng qua _vl_noi_tai (tập lỗi rỗng)` thành `đối tượng qua _vl_noi_tai (không ném ValueError; hàm trả tập lớp mo, khác rỗng khi có P3 mở)`.

---

## Đã kiểm và sạch
- **Định danh & băm đặc tả:** `sha256sum SPEC.md` = `d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976` (khớp prompt). `SPEC_R1.md` và `6d98058:ops/specs/K4-VERDICT-CO-BAM-r1.md` cùng băm `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3`. Ngữ pháp định danh `ADR-0063` trên `SPEC.md` r2 sạch (`_che_khong_render` 0 lỗi, 0 byte `\r`, `packet_id = ['K4-VERDICT-CO-BAM']`, `revision = ['2']`, H1 khớp tuyệt đối).
- **Khai ADR, trần & quy tắc quản trị (§4, §5, §9, §10, §11, §12, §13):**
  - `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` và `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: cả 3 phép đo hiệu lực đều đạt (`cat-file -e` rc 0, `^1` rc 128, thuộc `rev-list --first-parent origin/master`, `is-shallow-repository == false`), không kèm `ADR-0052`.
  - `tran_dung_som: ADR-0069`, `windows: required`, không khai `dieu_kien_merge` (áp mặc định `ADR-0060` theo `ADR-0062` N1), không khối `nang_tran`, không ngân sách mềm.
  - `review_class: sensitive` khớp `ops/lease_publish.py` dòng 62–63; `write_set` 5 tệp tường minh (≤ 6 tệp, ước ~400 dòng thêm ≤ 450 dòng thêm của `ADR-0053`, có kế hoạch cắt mục 5 theo Q5 nếu vượt), mỗi mục `muc_tieu` 1–5 chiếu được vào đúng một tệp trong `write_set` (đạt L2).
  - §10 `luat_dung`, §11 `pham_vi_e` (`E5`), §12 `hinh_dang_ke_thua` (`khong_ap_dung`), §13 thứ tự & lease đều khớp `ADR-0067`, `ADR-0069` và `soan-spec` L4/L7.
- **Khớp mã nền §3 và đối chiếu `#1788`/`#1796` trên `cay-kho/master` `9b76f86`:**
  - `packet_loop.py`: `k4` dòng 3926–3942, `_vl_noi_tai` dòng 7638 (từ chối `approve` còn P0–P2 và `changes_requested` 0 lớp mở); `MAU_run_e83564b0.json` có đúng 47 khoá cấp đầu và 0 khoá `ket_qua_*`; `MAU_verdict_lop_ma-2.json` qua `_vl_noi_tai` sạch; `ADR-0069-VERDICT-CHEP-TAY` ở `docs/adr/0069-dung-som-vong-va.md:169`.
  - Tương tác `#1788` (`c9f5168da`, `mien_cong:`) đã được chốt đúng ở `(3g)` và không sửa `phu[...]` (`mc_bang_phu_thuoc` dòng 21023 được bảo toàn). Cổng D5 `#1796` (`9b76f8684`, dòng 4206–4294) thuộc `kiem-dong-wp`, không chồng lấn K4/K5 hay `launcher.py`.
  - Thử trực tiếp trên POSIX `openat(dir_fd, ..., O_RDONLY | O_NOFOLLOW | O_NONBLOCK)`: symlink thường & symlink treo trả `ELOOP` (errno 40), thư mục mở được và `fstat` ra `S_ISDIR` (`S_ISREG == False`), FIFO mở không chặn và `fstat` ra `S_ISFIFO` (`S_ISREG == False`).
  - `docs/GOI_AGENT_DA_NEN.md` trên nền `9b76f86` cho 0 đoạn khớp `D1` (cả 8 token đều có 0 đoạn); `doctrine-scan --root cay-kho` sạch (`rc=0`, 12 tệp, 0 chỗ chép doctrine).
- **Chốt K4 đường mới chống giả mạo trong phạm vi khai báo:**
  - Chặn tệp đổi sau khi launcher băm (so `ket_qua_sha256` với sha256 nội dung), chặn `run.json` khác `head` / `trang_thai != "xong"` / `ma_thoat` bool hay ≠ 0 / `ket_qua_trang_thai != "co"`, chặn `verdict_lop.v1` khác `packet_id` của lease hoặc khác `doi_tuong == H` (kéo theo `loai == "ma"` và `schema == "verdict_lop.v1"` qua `_vl_noi_tai`), chặn hai đường che nhau (`and`, gom P3 trước kết luận đỏ đường khác, `MIỄN-HỆ-QUẢ  K5`). (Các điểm còn hở đã tách thành `S01`, `S02`, `S04`, `S06`, `S10` ở trên.)
- **Mục tiêu `1c`, `1e`, `3a`, `3c`, `3d`, `3e`, `3f`, `3g`, `2`, `4` và tiêu chí `B1`, `B4`, `B6`, `C1`, `C5`, `C6`, `G1`, `G2`:** Thiết kế phù hợp phạm vi và các quyết định Q1–Q12 (trừ các điểm giao với `S01`, `S02`, `S04`, `S06`, `S10`).

## Không đo được
- **Các nguồn ngoài mạng / GitHub:** Nội dung các comment GitHub dẫn ở §1–§3 (#1683 `issuecomment-7670309225`, #1695 `issuecomment-7869205992`, stdout 3543 byte / trường `response` 2937 ký tự của run `e83564b0`, phiên chat Q1–Q12) và trạng thái lease sống trên remote (`ops/lease_publish.py ai-dang-giu` cho cả 5 tệp): không gọi mạng theo quy tắc review. (Xác nhận cục bộ từ lịch sử `cay-kho`: `6bf7c6e49` merge #1774, `c9f5168da` merge #1788, `9b76f8684` merge #1796.)
- **Hành vi thực thi trên Windows:** Chốt symlink treo (`B1`), phân loại thư mục/reparse point/junction (`B3`), kiểm `_danh_tinh` và so `(st_dev, st_ino)` nhánh Windows ở `(1b)`: môi trường review là Linux, chỉ đo trực tiếp được ở lượt Windows M3 (`G2`). (Phân tích lỗi `open()` thư mục trên Windows ở `S01` dựa trên ngữ nghĩa chuẩn của Win32/Python CRT, chưa chạy thật trên Windows tại phiên này.)
- **Hành vi `chmod 0o000` trên tài khoản POSIX không phải root:** Container review chạy với `uid=0` (đã đo được `chmod 0o000` vẫn đọc được), nên nhánh `PermissionError` thật từ filesystem quyền `0o000` không đo được trên tài khoản hiện tại.
- **Kích thước diff thật (`git diff --numstat`) và kết quả chạy bộ test/đột biến trên mã vá (`G1`, `G2`):** Đây là review đặc tả, chưa có mã triển khai.

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Khớp nguyên văn tệp `out/dac_ta-2.json` (đã kiểm qua `packet_loop.py kiem-verdict out/dac_ta-2.json --truoc dac_ta-1.json`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "dac_ta",
  "luot": 2,
  "doi_tuong": "d03baa02fe1d6414882fb60f8810e3a3e0d7e0c17db1ab1bec620573a4bc4976",
  "luc": "2026-12-19T15:46:10Z",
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
      "muc": "P1"
    },
    {
      "id": "S02",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "muc": "P2"
    },
    {
      "id": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P1"
    },
    {
      "id": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S10",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P2"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "finding_ids": [
        "S01",
        "S02"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "k4-k5-va-mien-cong-che-nhau",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S04",
        "S06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "finding_ids": [],
      "trang_thai": "dong",
      "muc_cao_nhat_con_mo": null
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [
        "S10"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "S01",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Đã vá cờ append, bỏ resolve() thành phần cuối, ghim dir_fd, mở O_NOFOLLOW|O_NONBLOCK, băm sau _cho_cay_chet_truoc_bam và đọc một luồng. Nhưng r2 sinh 3 lỗi mới trong (1a)/(1b)/(1d): (1) đo Python 3.13 trên os.path.abspath(os.path.expanduser(raw)) TRƯỚC split: 'out/sub/.' -> ten='sub', 'out/sub/' -> ten='sub', 'out/no1/no2/..' -> ten='no1' (khiến chốt ten!='.'/'..' thành mã chết và nhận đường dẫn kết thúc bằng /, /., /..); trên '<dir>/sym/../v.json' (sym->/other/real có sẵn /other/v.json), abspath ghim nhầm <dir> (vắng) trong khi OS open() đọc tệp cũ '/other/v.json'; ngoài ra (1a) chưa chốt chỉ FileNotFoundError là vắng (OSError khác/ValueError NUL phải Chan 2) và chưa đóng dir_fd trong finally; (2) nhánh Windows của (1b) không kiểm S_ISREG trên lstat trước open ⇒ con tạo thư mục (ca B3) bị Windows open() ném PermissionError rơi sang khong_doc_duoc thay vì khong_hop_le, và thiếu trạng thái khi (st_dev, st_ino) lệch; (3) (1d) đòi ghi 4 khoá khong_chay khi 'chốt hay probe chặn', trái launcher.py:2755 — chạy thật launcher.py --expected-head 0000... ra rc=4 và không tạo run_root/run.json nào (chỉ probe lỗi dòng 2777 và đường sau _cap_id dòng 2821 ghi run.json)."
    },
    {
      "finding_id_truoc": "S02",
      "class_slug": "hop-dong-duong-dan-va-toctou-ket-qua",
      "nhan": "VÁ HỜ",
      "bang_chung": "(3b) đã bắt buộc đọc --offline-ket-qua đúng một lần bằng _doc_json(a.offline_ket_qua, RC_GATE), và C2 đã thêm ca khoá trùng ket_luan, giá trị NaN cùng đột biến thay _doc_json bằng json.loads. Tuy nhiên vế TOCTOU đọc hai lần của S02 vẫn không có ca đo lẫn đột biến trong C2: cài đặt gọi _doc_json(...)[0] để parse rồi gọi lại Path(a.offline_ket_qua).read_bytes() để băm (đúng mẫu dòng 3937-3938 packet_loop.py) vẫn xanh trọn C1-C7 và giết đủ 11 đột biến C2."
    },
    {
      "finding_id_truoc": "S03",
      "class_slug": "k4-k5-va-mien-cong-che-nhau",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Đối chiếu SPEC.md r2 (3a), (3c), (3g) với packet_loop.py 9b76f86 (dòng 3926-3948, 4038) và packet_loop_test.py:21023: (3a) xét hiện diện mọi cờ offline bằng is not None và chặn nửa cặp kể cả khi có --human-audit-comment; (3c) gom P3 từ tệp hợp lệ qua _vl_noi_tai TRƯỚC khi K4 kết luận đỏ vì bất kỳ đường nào khác và siết id P3 khớp [A-Za-z0-9_.-]+ (chặn cả khoảng trắng lẫn dấu phẩy để khớp regex/split(',') ở k5 dòng 3946); (3g) in MIỄN-HỆ-QUẢ K5 khi K4 miễn mà có --offline-ket-qua hoặc --human-audit-comment và K5 đạt, không sửa bảng phu nên giữ nguyên mc_bang_phu_thuoc."
    },
    {
      "finding_id_truoc": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "VÁ SINH LỖI MỚI",
      "bang_chung": "Cả 5 đột biến bất tử/bị che ở r1 (schema/loai, ma_thoat False+1, vang giữ băm khớp, changes_requested có P3 mở + blocked, bỏ 'đẩy cả lớp đã đóng') đã được sửa. Nhưng r2 sinh 2 đột biến sống sót mới làm G1 bất khả thi và làm rơi 1 ca cốt lõi r1: (1) C4 đòi giết đột biến 'kiểm hiện diện bằng giá trị thật thay is not None', nhưng không một ca nào trong C1-C7 truyền chuỗi rỗng '' nên bool(x)==(x is not None) trên mọi ca ⇒ đột biến sống 100%; (2) B2 đòi giết 'băm trước _cho_cay_chet_truoc_bam', nhưng ca B2 chỉ cho con ghi P rồi thoát 0 ⇒ P đã hoàn tất trước p.wait() và trước _cho_cay_chet_truoc_bam ⇒ đột biến sống 100%; (3) viết lại C2 làm rơi mất ca r1 'bản ghi approve còn lớp mở P2 (bị _vl_noi_tai từ chối)' (bất biến §3 mục 6), và đối chứng loai: 'dac_ta' không chốt doi_tuong == H (40 hex)."
    },
    {
      "finding_id_truoc": "S05",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Đối chiếu SPEC.md r2 §7(2), §7(4), §8 mở đầu, G1 với launcher_test.py:190 và packet_loop_test.py:9261, 19848: đã tách TinHieuChotCa cho launcher_test.py và ChotB4(tên_ca, ...) cho packet_loop_test.py (thêm 'cong_c_k4v_' vào nhánh ChotB4 của chay_suite); G1 tách riêng lệnh chạy launcher_test.py, launcher_test.py --dot-bien, packet_loop_test.py (chạy cả MUTANTS), và đòi bằng chứng dương của doctrine-scan --root . (tự chạy trên cay-kho: rc=0, 'doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine')."
    },
    {
      "finding_id_truoc": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "nhan": "VÁ HỜ",
      "bang_chung": "Đã bổ sung đúng các ca r1 ở B1 (sau chay_cac_probe), B2 (P tương đối + UTF-8 + ket_qua_byte), C2 (trang_thai ghi_workspace) và 5 phép thử D1. Nhưng vẫn còn 5 lỗ hở đo lường L3/L6: (1) B3 cho 'P không đọc được' dùng chmod bỏ qua trên root (tự đo uid=0: chmod 0o000 vẫn đọc ra b'secret'), khiến đột biến 'không bắt OSError' sống hoặc KHONG_DO trên container root và Windows thay vì tiêm PermissionError như r1252_khong_do_duoc (launcher_test.py:15275); ca FIFO chưa bắt timeout->TinHieuChotCa trong khi chay_dot_bien:19784 chạy in-process không timeout ⇒ đột biến 'mở không O_NONBLOCK' treo vĩnh viễn; ca đổi thư mục cha bỏ trống nhánh dự phòng _danh_tinh; (2) B5 ghi 'chốt nền chặn' sai hợp đồng launcher.py (chay_cac_chot không ghi run.json) và không tách đo đủ hai vị trí _ghi_so trước sinh con (probe:2777 và ban_ghi:2821); (3) C3 chỉ thử 'F 07' (khoảng trắng), thiếu 'F07,F08' (dấu phẩy); (4) C7 thiếu ca --human-audit-comment, stdout-only và K5 không dat; (5) D1 khớp cụm 'thư mục cha' thiếu vế khẳng định 'phải có sẵn' (L6b)."
    },
    {
      "finding_id_truoc": "S07",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Đối chiếu SPEC.md r2 §10 (dòng 173-184) với ADR-0067 (bảng E1-E5, QĐ2/QĐ4/QĐ5), ADR-0069 Q3 và soan-spec L7: (i) dẫn protocol §12 và ADR-0069 Q2-Q4, nói rõ thu hẹp/tách không nang_tran, không E2 vì trần; (ii) duyệt băm đặc tả, revision mở rộng write_set, cấp lease, duyệt merge M7 xếp đúng E5 kèm diff/băm, lý do, ai thêm quyền; (iii) Windows M3/quota CI/credential chết xếp E2 kèm mức đã dùng, còn thiếu, để làm gì; (iv) đảo Q1-Q12 xếp E3 kèm quyết định, bằng chứng, hậu quả."
    },
    {
      "finding_id_truoc": "S08",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "SPEC.md r2 đổi cột mục tiêu của C6 thành 3e (dòng 159) và sửa dòng chạy thử nền 9b76f86 (dòng 165-166): đưa C2 và C7 vào nhóm 'chưa làm' (cờ mới chưa tồn tại / D1 đo trên docs/GOI_AGENT_DA_NEN.md ra 0 đoạn), chuyển C6 sang nhóm xanh sẵn trên nền cùng C5 (răng từ đột biến)."
    },
    {
      "finding_id_truoc": "S09",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "nhan": "ĐÃ VÁ THẬT",
      "bang_chung": "Tự kiểm cả bốn mục trên SPEC.md r2 và nền 9b76f86: §3 mục 4 sửa thành 47 khoá cấp đầu (khớp len(MAU_run_e83564b0.json)==47); §6 sửa 'xem §12' thành 'xem §14'; §13 ghi rõ docs/GOI_AGENT_DA_NEN.md chưa đo lúc 15:00Z và #1788 (c9f5168)/#1796 (9b76f86) đã merge vào master (khớp git log); §14 thêm gạch đầu dòng K4 chỉ chạy _vl_noi_tai, không chạy _vl_chuyen."
    }
  ]
}
```

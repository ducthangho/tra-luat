# VERDICT — Review đặc tả wp2149 r1 (lượt 1, Agy độc lập, chỉ đọc)

- **Đối tượng:** `wp2149-r1.md` (sha256: `06b1ba8bfb0073e60a7b8852b6ac226d1a77e7a673428f3e6eb12fdcba15a9d2`, đã kiểm khớp trước khi đọc)
- **Mốc kho (HEAD):** `82cec991191d436ff5d2133abd31df8851af2cf5` (worktree sạch, chỉ đọc)
- **Reviewer:** Google Antigravity (`google_antigravity`, phiên độc lập, chỉ đọc) — mô hình Gemini Helium (High)
- **Chuẩn áp dụng:** `ADR-0060`, `ADR-0068` (`INV-12`), `ADR-0069` Q2–Q4, `ADR-0072`, `ADR-0073`, `ADR-0053`, `ADR-0055`, `ADR-0067`, `docs/PROTOCOL_DA_PHIEN.md` §3.2, §8, §8.3, §12.
- **Lượt:** 1 (review đặc tả, chưa có mã T)

## Tóm tắt

Đặc tả đúng hướng tổng thể (bắt `SIGTERM`/`SIGHUP` trong `lenh_run`, tách nhịp ra tệp `nhip` riêng khỏi `run.json`, suy `launcher_song` ba trạng thái ở `status`, ghi `mo_coi` qua `stop`, phân loại đúng Windows `required` theo `ADR-0060` M3 trước miễn). Tuy nhiên, còn **2 lớp P1** và **3 lớp P2** mở (cùng 2 lớp P3), nên chưa đủ điều kiện approve (`approve` đòi 0 P0, P1, P2 mở):

1. **P1 — `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run`**: thiết kế M1 "ném lớp con `KeyboardInterrupt` để mọi khối `except KeyboardInterrupt` sẵn có xử lý đúng như SIGINT" bỏ hở nhiều đoạn sau khi sổ đã ghi `dang_chay` (gồm cả lúc vừa `_phong` con và trong `_ghi_so` cuối), mâu thuẫn với 3 khối `except KeyboardInterrupt` sẵn có (đều cứng `130`, thiếu tên tín hiệu, hoặc giữ `ma_thoat` của con), chưa chặn tín hiệu tái nhập trong `_giet_cay`/`_ghi_so` cuối, và chưa chốt điều kiện main thread / `SIG_IGN`.
2. **P1 — `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false`**: M3/M4 gọi thẳng `_con_song_dung_khoa(launcher_pid, launcher_khoa_danh_tinh)`, nhưng trên POSIX hàm này **không bao giờ trả `None`** — khi `_khoa_danh_tinh` trả `None` nó ép thành `False` (có thể biến launcher đang sống thành `mo_coi`), khi thiếu `khoa` nó trả `True`/`False` thay vì `None`, và đầu vào `launcher_pid` thiếu/sai kiểu sẽ ném lỗi. (Trong kho đã có sẵn khuôn an toàn hơn là `_launcher_da_chet`.)
3. **P2 — `hien-trang-so-lieu-luu-tru-khong-khop`**: khẳng định "16 `run.json` lưu trữ kẹt ở `dang_chay` (quét `ops/**/run.json`)" không khớp kết quả đo trên `82cec991` (3 tệp đúng tên `run.json`, 13 tệp `*run*.json`, 17 tệp nếu grep cả `ops/` kể cả `.py`/`.txt`).
4. **P2 — `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu`**: nhiều chốt của M1–M4 chưa có ca/đột biến tương ứng trong A1–A4 (`nhip_loi`, chu kỳ mặc định ≤ 30s, `os.replace`, `launcher_khoa_thieu_ly_do`, `nhip_cuoi_utc`, hai chế độ `status`, gọi `stop` lần hai lên `mo_coi`, PID tái dùng, đường lỗi), và câu "chạy nhắm đích bằng cơ chế đột biến của tệp" chưa khớp CLI hiện có của `launcher_test.py`.
5. **P2 — `hop-dong-nhip-chua-khep-dua-luong-va-bien-test`**: chưa khoá cơ chế/vòng đời nhịp (nếu dùng luồng nền phải `Event` + `join` trong `finally` và cấm `mkdir`), chưa loại trừ biến môi trường test trong `launcher.py`, và chưa nêu rõ tên tệp tạm riêng / đọc `nhip` lỗi về `null`.

## Bảng lớp

| `class_slug` | Mức cao nhất | Số biểu hiện | Vị trí trong đặc tả | Trạng thái |
|---|---:|---:|---|---|
| `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` | P1 | 4 | M1 (dòng 54–63), A1 (dòng 90) | mở |
| `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` | P1 | 4 | M3 (dòng 72–76), M4 (dòng 78–84), A3 (dòng 92) | mở |
| `hien-trang-so-lieu-luu-tru-khong-khop` | P2 | 1 | Hiện trạng (dòng 48) | mở |
| `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` | P2 | 7 | M1–M4, A1–A4 (dòng 88–93), Kiểm chung (dòng 105) | mở |
| `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` | P2 | 3 | M2 (dòng 65–70), A2 (dòng 91) | mở |
| `dinh-danh-launcher-thieu-ranh-gioi-may` | P3 | 1 | M2 (dòng 67), M3 (dòng 74–75) | mở |
| `mau-thuan-nho-cau-chu-va-bien-du-tran` | P3 | 4 | nguon_cap_viec (dòng 32), M2 (dòng 70), A5 (dòng 94), Kiểm chung (dòng 116) | mở |

Tổng: **7 lớp** (0 P0, 2 P1, 3 P2, 2 P3), **24 biểu hiện**.

## Chi tiết từng finding

### 1. `m1-ngoai-le-khong-bao-phu-du-duong-lenh-run` — **P1** (4 biểu hiện)

- **Vị trí trong đặc tả:** M1 (`wp2149-r1.md:54-63`), A1 (`wp2149-r1.md:90`).
- **Bằng chứng trích mã** (`.claude/dev/launcher.py` tại `82cec991`):
  1. **Khoảng hở không có `except KeyboardInterrupt` giữa lần `_ghi_so` `dang_chay` đầu tiên (L3591) và `_ghi_so` cuối cùng (L3967):**
     - L3591–L3665: đọc/băm/ghi `prompt.snapshot`, `_ghi_so` lần hai (L3625), mở `f_out`/`f_err` (L3637, L3641).
     - L3681–L3777: mở `dfd_kq`/`dfd_luot`, kiểm profile drift, **gọi `p = _phong(...)` (L3716)**, `_nhot_job_roi_tiep_tuc(p)` (L3721), `bo_loc.bat_dau()`/`sandbox.bat_dau()` (L3724, L3726), `_khoa_danh_tinh(p.pid)` (L3759), `_ghi_so` cập nhật `pid` (L3769), và `print(...)` (L3770–L3774). `except (OSError, ValueError, RuntimeError)` ở L3727 **không bắt** `KeyboardInterrupt` (là `BaseException`). Tín hiệu tới đây để lại con `p` đang sống mồ côi và `run.json` kẹt `dang_chay` (thậm chí `pid: null` khiến `stop` về sau từ chối bằng `"so khong co pid"`).
     - L3801–L3813: `finally:` (`bo_loc.ket_thuc(10)`, `sandbox.ket_thuc(5)`) và `bo_loc.ghi_so`/`sandbox.ghi_so`.
     - L3869–L3967: sau `_cho_cay_chet_truoc_bam`, gồm `_doc_so`, `_doc_ket_qua`, băm `stdout.log`/`stderr.log` (L3945+), `tam.go()` (L3963), và **chính `_ghi_so` cuối (L3967)**. Trong `_ghi_so` (L2479–L2499), nếu tín hiệu tới trước `os.replace` (L2492), `finally` chỉ xoá tệp tạm: `run.json` không cụt nhưng vẫn **kẹt `dang_chay` vĩnh viễn**.
  2. **Ba khối `except KeyboardInterrupt` sẵn có không đáp ứng hợp đồng M1 (`ly_do_dung` có tên tín hiệu, `ma_thoat` và rc là `128 + số tín hiệu`):**
     - L3667 (`chup_truoc`): không cập nhật `ma_thoat` (còn `null`), `ly_do_dung` cứng `"bi ngat trong luc chup workspace truoc; chua sinh con"`, `return 130` cứng.
     - L3837 + L3881–L3884 (`chup_sau`): `ma = 130` cứng, `ly_do_dung` cứng `"bi ngat trong luc chup workspace sau"`, và `ma_thoat` ở L3920 ghi `ma_that` (mã thoát thật của con theo `#1252 §2.4` và `r1252_ngat_khi_chup`).
     - L3864 + L3893–L3896 (`_cho_cay_chet_truoc_bam`): `ma = 130` cứng, `ly_do_dung` cứng `"bi ngat trong luc doi cay truoc khi bam log"`, và `ma_thoat` ở L3920 ghi `ma_that` (theo `#387` và `r387_m2_ngat_trong_luc_doi_ghi_bi_ngat`).
     - *(Lưu ý neo đột biến sẵn có: sửa khối L3862–L3866 sẽ chạm `_R387_KHOI_CHO` ở `launcher_test.py:18166`, làm đỏ `t117` nếu không cập nhật đồng bộ.)*
  3. **Thiếu chặn tái nhập tín hiệu trong lúc dọn dẹp:** M1 (`wp2149-r1.md:59`) chỉ nói "trình xử lý chỉ ném ngoại lệ". Nếu tín hiệu thứ hai (ví dụ `SIGTERM` lặp hoặc `SIGTERM` rồi `SIGHUP` khi thu hồi container) tới trong lúc `_giet_cay` đang ngủ chờ con chết (L1677, tới 2s) hoặc đang chạy `tam.go()` / `_ghi_so` cuối, ngoại lệ lần hai sẽ cắt ngang việc giết cây và chốt sổ.
  4. **Thiếu điều kiện biên khi cài/trả trình xử lý:** không nêu chỉ cài trên main thread (`threading.current_thread() is threading.main_thread()`, ngoài main thread `signal.signal` ném `ValueError`), không nêu có ghi đè `signal.SIG_IGN` không (ví dụ chạy dưới `nohup` bỏ qua `SIGHUP` — ghi đè mù sẽ làm tiến trình chết vì `SIGHUP`), và không nêu lưu/trả từng cái an toàn nếu bước cài sau lỗi.
- **Đề xuất sửa:**
  - Quy định rõ trong M1 một vùng bảo vệ bao phủ trọn từ sau `_ghi_so` `dang_chay` (L3591) tới hết `_ghi_so` cuối (L3967), bao gồm cả trường hợp con đã `_phong` nhưng chưa tới `p.wait()`.
  - Sau khi bắt tín hiệu lần đầu, chuyển trình xử lý sang trạng thái hoãn/bỏ qua (ghi cờ) trong suốt lúc dọn (`_giet_cay`, `tam.go()`, `_ghi_so` cuối) để sổ chắc chắn được chốt.
  - Làm rõ hợp đồng cho 3 nhánh phụ (`chup_truoc`, `chup_sau`, `_cho_cay_chet_truoc_bam`): trả rc `128 + signum`, ghi tên tín hiệu vào `ly_do_dung`, và nói rõ `ma_thoat` giữ nguyên mã thật của con ở hai nhánh `#1252`/`#387` (không tự mâu thuẫn với câu "`ma_thoat` và rc là `128 + số tín hiệu`").
  - Ghi rõ kiểm main thread, chính sách với `SIG_IGN` (nhất là `SIGHUP`), và trả lại từng trình xử lý cũ trong `finally` kể cả khi `lenh_run` ném `Chan` hoặc lỗi bất ngờ.

### 2. `ba-trang-thai-khong-do-duoc-bi-ep-thanh-true-false` — **P1** (4 biểu hiện)

- **Vị trí trong đặc tả:** M3 (`wp2149-r1.md:72-76`), M4 (`wp2149-r1.md:78-84`), A3 (`wp2149-r1.md:92`).
- **Bằng chứng trích mã** (`.claude/dev/launcher.py` tại `82cec991`):
  1. **Trên POSIX, `_con_song_dung_khoa` (L803–L811) không có bất kỳ nhánh `return None` nào:**
     - L811: `return _khoa_danh_tinh(pid) == khoa`. Khi launcher vẫn sống nhưng `_khoa_danh_tinh(pid)` trả `None` (ví dụ `PermissionError` đọc `/proc/<pid>/stat`, `ps` timeout trên Darwin), biểu thức thành `None == khoa` → **`False`**. `status` báo `launcher_song: false`, và `stop` theo M4 sẽ phân loại nhầm lượt **đang chạy** thành **`mo_coi`**.
     - Hệ quả kép: `lenh_run:3871` chỉ giữ `"da_dung"` (`if so_moi.get("trang_thai") == "da_dung":`), không giữ `"mo_coi"` — nếu launcher còn sống chốt sau đó thì nó lại ghi đè `"mo_coi"` thành `"xong"`.
  2. **Thiếu/rỗng `launcher_khoa_danh_tinh` trả `True`/`False` thay vì `None`:**
     - L808–L809 (POSIX): `if not khoa: return True` — nếu PID đang có tiến trình giữ (kể cả **PID đã bị cấp lại**), trả **`True`** giả. Nếu không có tiến trình nào mang PID đó, L806 trả **`False`** dù không có khoá để xác minh.
     - L848 (Windows, `_song_windows`): `return None if not hien else (not khoa or hien == khoa)` — cũng trả **`True`** khi `khoa` là `None`/`""`.
     - Trái trực tiếp với M2 (có thể ghi `launcher_khoa_danh_tinh: null`), M3 (`null` khi không đo được hay sổ cũ thiếu trường), và doctrine của `lenh_stop:4024-4031` (`t32`).
  3. **`_con_song(pid)` (L855–L924) ép lỗi đo thành `False`:** L898–L899 (`read_text` ném `OSError`/`ValueError`/`IndexError` khi `co_tep` là `True`) và L916–L917 (`os.kill(pid, 0)` ném `OSError` khác `ProcessLookupError`/`PermissionError`) đều trả `False`.
  4. **Đầu vào thiếu/lệch kiểu từ sổ cũ:** gọi thẳng `_con_song_dung_khoa(None, None)` sẽ ném lỗi kiểu (`TypeError` trên POSIX/Windows); `launcher_pid` âm (như `-1`) hoặc `bool` không được chặn (trên POSIX `os.kill(-1, 0)` tác động diện rộng).
  - *(Cảnh báo khi triển khai)*: không được sửa mù `_con_song_dung_khoa` để trả `None`, vì `_giet_cay._con_lai()` tại L1668 dùng `if _con_song_dung_khoa(q, k)` (sẽ coi `None` là đã chết). Trong khi đó `launcher.py:1988-1995` đã có sẵn `_launcher_da_chet(so)` (từ `wp1906`) giữ đúng doctrine: chỉ `ProcessLookupError` là chết, `hien is None` không kết luận chết, kiểm `type(pid) is int and 0 < pid < 2**31`.
- **Đề xuất sửa:**
  - M3 quy định một hàm ba trạng thái riêng cho `launcher_song` (không gọi trần `_con_song_dung_khoa`):
    - Thiếu/sai kiểu `launcher_pid` (`not (type(pid) is int and 0 < pid < 2**31)`) hoặc thiếu/rỗng `launcher_khoa_danh_tinh` (`type(khoa) is not str or not khoa`) → `None`.
    - Trên POSIX: `os.kill(pid, 0)` (`ProcessLookupError` → `False`; `PermissionError`/`OSError` khác → `None`); nếu zombie (`Z`) → `False`; `hien = _khoa_danh_tinh(pid)` (`hien is None` → `None`; ngược lại `hien == khoa`, nên PID tái dùng với khoá khác → `False`).
    - Trên Windows: gọi `_song_windows(pid, khoa)` sau khi đã kiểm `khoa` khác rỗng.
  - Ở `lenh_run:3871`, xem xét giữ cả `"mo_coi"` (như `"da_dung"`).
  - Bổ sung vào A3 các ca: PID tái dùng (khoá khác → `false`), `launcher_khoa_danh_tinh: null` khi PID sống và khi PID chết (→ `null`), giả lập `_khoa_danh_tinh` trả `None` khi launcher sống (→ `null`), và `launcher_pid` thiếu/sai kiểu (→ `null`).

### 3. `hien-trang-so-lieu-luu-tru-khong-khop` — **P2** (1 biểu hiện)

- **Vị trí trong đặc tả:** *Hiện trạng, đo trên mốc soạn* (`wp2149-r1.md:48`).
- **Bằng chứng tự đo trên `82cec991191d436ff5d2133abd31df8851af2cf5`:**
  - Đặc tả ghi: *"Kho có 16 `run.json` lưu trữ kẹt ở `dang_chay` (đếm bằng cách quét `ops/**/run.json`), ví dụ `ops/reviews/wp1236-spec-r9-3-claude/run-lan1-bi-cat.json`."*
  - `git grep -l 'dang_chay' -- 'ops/**/*run*.json'` trả **13** tệp (có ví dụ `run-lan1-bi-cat.json`, nhưng tên tệp không phải `run.json`).
  - Lọc đúng `ops/**/run.json` chỉ có **3** tệp:
    - `ops/acceptance/llm-khoan-docx/r1/review-35-codex/run.json`
    - `ops/land/pr1051-wp1006-t27-provenance/verdicts/reviews/cr-1051-r5/run.json`
    - `ops/land/pr832-wp831-provenance/review-doc-lap-a-51ae5c0/run.json`
  - `git grep -E -l '"trang_thai"[[:space:]]*:[[:space:]]*"dang_chay"' -- ops/` trả **17** tệp (13 tệp JSON + 1 tệp `base-launcher.py` + 3 tệp `stdout.txt`). Con số 16 có khả năng là 17 trừ tệp `.py` hoặc từ một mẫu quét không ghi rõ.
- **Đề xuất sửa:** Ghi kèm lệnh quét chính xác và số đo khớp trên `82cec991` (3 tệp đúng tên `run.json`, hoặc 13 tệp JSON khớp `*run*.json`, tách riêng khỏi tệp log/mã).

### 4. `tieu-chi-nghiem-thu-bo-sot-chot-muc-tieu` — **P2** (7 biểu hiện)

- **Vị trí trong đặc tả:** M1–M4, A1–A4 (`wp2149-r1.md:88-93`), *Kiểm chung và quyền* (`wp2149-r1.md:105`).
- **Bằng chứng trích mã / đối chiếu đặc tả:**
  1. **M2 `nhip_loi`:** không có ca và không có đột biến nào kiểm việc lỗi ghi nhịp không làm hỏng lượt và đếm đúng vào `nhip_loi`.
  2. **M2 chu kỳ mặc định ≤ 30s, ghi nguyên tử (`os.replace`), dừng nhịp trước chốt sổ:** A2 chỉ ghim chu kỳ ngắn để test chạy nhanh, không kiểm hằng mặc định ≤ 30s, không canh việc ghi qua `os.replace`, và không kiểm không còn lần ghi `nhip` nào sau khi chốt sổ / trả về từ `lenh_run`.
  3. **M2 `launcher_khoa_danh_tinh` / `launcher_khoa_thieu_ly_do`:** thiếu đột biến bỏ ghi `launcher_khoa_danh_tinh`; thiếu ca khi `_khoa_danh_tinh(os.getpid())` trả `None` phải ghi `launcher_khoa_thieu_ly_do`; chưa kiểm hai trường này có mặt ngay từ lần ghi `dang_chay` **đầu tiên** (lúc `pid` con còn `null`).
  4. **M3 `nhip_cuoi_utc` và hai chế độ `status`:** A3 không kiểm `nhip_cuoi_utc` (có tệp, thiếu tệp, vắng ở lượt kết thúc) và không nói rõ phải kiểm cả chế độ `--id` (L3984–L3992) lẫn chế độ danh sách (L3993–L4009, hiện chỉ chọn 8 khoá cố định).
  5. **M4 `stop` trên lượt mồ côi:** A4 chưa kiểm nhánh `nhip` thiếu (`khong_co`), chưa kiểm chốt `t31`/`t32` và mã thoát `0`/`125`/`10` trên lượt `mo_coi`, và chỉ ghi "`mo_coi` có trong `TRANG_THAI_KET_THUC`" thay vì gọi `stop` lần hai lên lượt đã `mo_coi` để giết đột biến bỏ `mo_coi` khỏi `TRANG_THAI_KET_THUC`.
  6. **M1 biên cài/trả và tín hiệu trước `dang_chay`:** A1 chưa kiểm tín hiệu tới trước khi có sổ `dang_chay` giữ hành vi cũ, chưa kiểm trả trình xử lý cũ trên đường lượt **hỏng** (`Chan`/lỗi sinh con), và chưa kiểm nhánh thiếu `SIGHUP` (`getattr(signal, "SIGHUP", None)`).
  7. **Cơ chế chạy đột biến nhắm đích không tồn tại ở CLI:** `wp2149-r1.md:88` ghi *"chạy nhắm đích bằng cơ chế đột biến của tệp"*, nhưng `phan_tich_doi_so` (`.claude/dev/launcher_test.py:22080-22130`) chỉ có `--dot-bien` (chạy trọn bảng `DOT_BIEN` + `DOT_BIEN_HOOK` + `DOT_BIEN_HARNESS`), không có cờ lọc `R2149_DOT_BIEN`. Cũng chưa nêu rõ phải nối `*R2149_DOT_BIEN` vào `DOT_BIEN` (L20928–L20932) và kiểm `kiem_registry(CA)` / `t116` / `t117`.
- **Đề xuất sửa:** Bổ sung từng ca/khẳng định/đột biến trên vào A1–A4; nêu rõ cách chạy nhắm đích `R2149_DOT_BIEN` (gọi `chay_dot_bien()` với bảng tạm giống khuôn `r1079` tại `launcher_test.py:12119` trên bản sao ngoài clone review), và ghi rõ nghĩa vụ nối `*R2149_DOT_BIEN` vào `DOT_BIEN` + giữ xanh `kiem_registry(CA)`, `t116`, `t117`.

### 5. `hop-dong-nhip-chua-khep-dua-luong-va-bien-test` — **P2** (3 biểu hiện)

- **Vị trí trong đặc tả:** M2 (`wp2149-r1.md:65-70`), A2 (`wp2149-r1.md:91`).
- **Bằng chứng trích mã / phân tích:**
  1. **Vòng đời luồng/vòng nhịp chưa khoá:** đặc tả không chọn giữa luồng nền và vòng cắt lát `p.wait(timeout=chu_ky)`. Nếu executor dùng luồng nền, đặc tả chưa bắt buộc `stop_event.set(); thread.join()` trong `finally` trước khi đọc `nhip_loi`, chốt `run.json` hay rời `lenh_run` (kể cả khi bị M1 ngắt hay ném lỗi); và chưa cấm hàm ghi nhịp gọi `mkdir(parents=True, exist_ok=True)` như `_ghi_so` (L2484) — nếu gọi, một nhịp trễ có thể đua và **tạo lại thư mục lượt đã bị xoá**. *(Vòng cắt lát `p.wait(timeout=chu_ky)` khớp luôn mẫu wall-clock ở `docs/PROTOCOL_DA_PHIEN.md` §12 L1449–L1453 và triệt tiêu race luồng.)*
  2. **Biến môi trường test trong tệp `sensitive`:** A2 cho phép *"một hằng hay biến môi trường chỉ dùng cho test"*. Thêm biến môi trường điều khiển chu kỳ nhịp trong `launcher.py` mở thêm bề mặt cấu hình sản phẩm: nếu thiếu validate/sàn, giá trị `0`/âm/rác gây busy-loop I/O hoặc crash.
  3. **Tên tệp tạm và lỗi đọc `nhip`:** chưa yêu cầu tên tệp tạm riêng từng lần ghi + xoá trong `finally` (theo bài học ở `_ghi_so:2489`), và M3 chưa quy định trả `null` khi tệp `nhip` rỗng, không đọc được (`OSError`) hoặc sai định dạng UTC.
- **Đề xuất sửa:** Chốt ưu tiên vòng cắt lát `p.wait(timeout=chu_ky)` (hoặc nếu dùng thread thì buộc `Event` + `join` trong `finally` trước khi đọc `nhip_loi` / chốt sổ + cấm `mkdir`); chốt dùng hằng mức module (test vá qua `_tai_launcher_thu()` như `r387`/`r1252`), không thêm biến môi trường sản phẩm; ghi rõ tệp tạm riêng + dọn `finally` và M3 đọc `nhip` fail-safe về `null`.

### 6. `dinh-danh-launcher-thieu-ranh-gioi-may` — **P3** (1 biểu hiện)

- **Vị trí trong đặc tả:** M2 (`wp2149-r1.md:67`), M3 (`wp2149-r1.md:74-75`).
- **Bằng chứng:** `_khoa_danh_tinh` trên Linux (`launcher.py:514`) chỉ lưu `linux:<starttime_ticks>`, không kèm `platform.node()`. Khác với `_launcher_da_chet` (`launcher.py:1990`: `if so["may"] != platform.node(): return False`), nếu `status` đọc `run.json` chép từ máy/container khác (đúng bối cảnh tệp lưu trữ `ops/`), nó có thể trả `true`/`false` giả thay vì `null`.
- **Đề xuất sửa:** Cân nhắc lưu thêm `launcher_may` (`platform.node()`) ở M2 và trả `null` khi khác máy ở M3; hoặc ghi rõ giới hạn cùng máy trong `chua_do_duoc` / `ngoai_pham_vi`.

### 7. `mau-thuan-nho-cau-chu-va-bien-du-tran` — **P3** (4 biểu hiện)

- **Vị trí trong đặc tả:** `nguon_cap_viec` (`wp2149-r1.md:32`), M2 (`wp2149-r1.md:70`), A5 (`wp2149-r1.md:94`), *Kiểm chung và quyền* (`wp2149-r1.md:88`, `wp2149-r1.md:116`).
- **Bằng chứng:**
  1. *Hiện trạng* đo bằng Python 3.13.18; A5 đòi *"lặp lại bảng ... cùng lệnh, cùng máy"*, còn dòng 88 đòi phép đo trước review dùng Python 3.12 — cần nói rõ A5 dùng cùng Python với *Hiện trạng* hay ghi chú khác phiên bản trong biên nhận.
  2. Ước lượng `110 + 260 = 370` dòng thêm nằm khá sát trần `sensitive` 450 dòng thêm của `ADR-0053` (dư ~80 dòng); sau khi vá các lớp P1/P2 có thể vượt trần, nên dự trù trước đường xử lý theo `ADR-0053`.
  3. M2 chưa chốt rõ khi không lỗi ghi nhịp thì ghi `nhip_loi: 0` hay bỏ trường này.
  4. Khi chỉ miễn `D2`, `ADR-0073:139` nhấn mạnh vẫn phải kiểm tay `landed: true`, đủ bốn mốc `moc_10_2_2` và `nghiem_thu` của M8; nên dẫn nhắc ngắn bên cạnh dòng miễn `D2`.
- **Đề xuất sửa:** Làm rõ bốn điểm nhỏ trên trong bản r2.

## Đã kiểm mà không thấy lỗi

- Băm SHA-256 của `wp2149-r1.md` khớp `06b1ba8bfb0073e60a7b8852b6ac226d1a77e7a673428f3e6eb12fdcba15a9d2`; HEAD khớp `82cec991191d436ff5d2133abd31df8851af2cf5`; worktree sạch.
- Nguyên nhân mã trong *Hiện trạng*: xác nhận `.claude/dev/launcher.py` không có `signal.signal(...)` nào; `lenh_run` chỉ bắt `KeyboardInterrupt` (L3667, L3797, L3837, L3864); `run.json` chỉ có `pid`/`khoa_danh_tinh` của con; `SIGINT` trả `130` và `bi ngat: SIGTERM: cay da sach` khớp L3797–L3800 và L1689.
- Hai dòng khai trần `ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab` và `ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544` đều thoả `cat-file` tại OID (`rc=0`), tại `^1` (`rc=128`), và nằm trên `--first-parent HEAD`; `tran_dung_som: ADR-0069` khớp mẫu `ADR-0069` Q1 (nên trần thực tế là 5 vòng / 5 lời gọi theo Q2).
- `ops/lease_publish.py._tinh_lop_tu_write_set(['.claude/dev/launcher.py', '.claude/dev/launcher_test.py'])` trả đúng `sensitive`; `write_set` 2 tệp và ước lượng 370 dòng thêm trong trần `ADR-0053` (6 tệp / 450 dòng thêm).
- Phân loại Windows theo đúng thứ tự `ADR-0060` M3: bước 1 (làn lưu trữ M8) không khớp; bước 2 khớp `.claude/dev/**` → dừng ở `required` trước bước miễn tài liệu. Đúng với lời khai của đặc tả.
- Cú pháp hai dòng `mien_cong:` dùng đúng dấu gạch dài `\u2014` (`—`), khớp regex `_MIEN_RE` ở `.claude/dev/packet_loop.py:3547` với mã hợp lệ (`K6,K7` ∈ `MIEN_MA_K`, `D2` ∈ `MIEN_MA_D`); không tự ghi `not_required` hay "đạt".
- Không cần dòng `dieu_kien_merge: ADR-0060@...` (`ADR-0062` đã áp mặc định, `docs/THE_VONG_VA_REVIEW.md:23`).
- `pham_vi_e` (`E4` không, `E5` có fail-closed cho công cụ gọi agent) khớp `ADR-0067`; `hinh_dang_ke_thua: khong_ap_dung` khớp `ADR-0069` Q3.
- Bảy ca cũ nêu ở A4 (`t31`, `t32`, `t33`, `t50`, `t69`, `r1252_stop_giu_trang_thai_ket_thuc`, `r387_m1_stop_trong_luc_cho_khong_bi_de`) đều không bị phá bởi việc `stop` ghi `mo_coi` khi `launcher_song is False` (`t31`/`t69`/`r1252` chạy trên lượt đã kết thúc; `t32` dừng ở L4031 vì thiếu khoá con; `t33` có launcher sống; `t50`/`r387` giả lập `da_dung`).
- `loai_tru` trong `_chup_workspace` (`launcher.py:3662`) đã loại toàn bộ `run_root` khi nằm trong `workspace`, nên ghi tệp `nhip` trong thư mục lượt không gây báo giả `ghi_workspace`.
- `ky_ban_ghi_luot` (`launcher.py:108-119`) ký mọi khoá trừ `chu_ky`, nên thêm `launcher_pid`/`launcher_khoa_danh_tinh`/`nhip_loi` không phá HMAC.
- A1–A4 đều ra màu "chưa làm" rõ ràng trên mốc nền `82cec991`.

## Phần chỉ đọc / không đo được

- Môi trường review chạy trên **Windows**, nên không tự đo lại bảng tín hiệu POSIX (`SIGINT`, `SIGTERM`, `SIGHUP`, `SIGKILL`) trên Linux bằng `launcher.py run ... -- sleep 120`.
- Không có mạng / quyền GitHub API: chưa đọc trực tiếp Issue #2149, comment #1967, và trạng thái lease `wp2138-r1-g1-google_antigravity` trên remote (trên `HEAD` cục bộ `ops/leases/` không thấy tệp/ref chứa `wp2138`).
- Chưa fetch `origin/master` để kiểm `git rev-list --first-parent origin/master` (chỉ kiểm trên `--first-parent HEAD`).
- Không chạy `launcher_test.py` hay `packet_loop.py` trên bản sao ngoài kho (review đặc tả, chưa có mã T).
- Hành vi `SIG_IGN`/`nohup` và ngắt tín hiệu giữa `_ghi_so`/`p.wait` trên Linux được suy luận từ mã nguồn, chưa thực nghiệm trực tiếp.

KET_LUAN: changes_requested

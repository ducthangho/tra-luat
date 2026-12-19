VERDICT: request_changes

# Review đặc tả lượt 1 — `K4-VERDICT-CO-BAM` r1 (Issue #1695)

## Định danh & môi trường đo
- **Đặc tả:** `SPEC.md`, `sha256`: `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3` (đo khớp bằng `sha256sum SPEC.md`).
- **Kho nền `cay-kho/`:** `HEAD` `9b76f8684ca11d193af799a562046ebdef2336de`, `tree` `abd3e7e451a7d6fb57a6e2500ab244d653350685`, `git status --short` sạch (chỉ đọc, không sửa `cay-kho/` hay `SPEC.md`, không gọi mạng).
- **Thời điểm đo:** `2026-12-19T15:21:23Z` (Linux, Python 3.13).
- **Danh tính reviewer:** `provider: google_antigravity`, `model_family: gemini`, `execution_surface: antigravity_cli`, `transport: machine`.
- **Tổng hợp:** 9 finding mở (`4 P1`, `4 P2`, `1 P3`) thuộc 5 lớp ⇒ `request_changes` (ADR-0060/ADR-0068 đòi 0 P0–P2 mở mới `approve`). Các quyết định Q1–Q12 của chủ kho được giữ nguyên; mọi finding an ninh dưới đây đều nằm trong phạm vi đã khai hoặc làm lời khai/mục tiêu ở §7–§8, §14 hỏng cơ chế.

## Bảng lớp (ADR-0068)

| `class_slug` | mức cao nhất | số biểu hiện | trạng thái |
|---|---:|---:|---|
| `hop-dong-duong-dan-va-toctou-ket-qua` | P1 | 2 (`S01`, `S02`) | `mo` |
| `k4-k5-va-mien-cong-che-nhau` | P1 | 1 (`S03`) | `mo` |
| `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu` | P1 | 3 (`S04`, `S05`, `S06`) | `mo` |
| `sai-luat-luat-dung-va-ma-e` | P2 | 1 (`S07`) | `mo` |
| `sai-so-lieu-tham-chieu-va-phan-loai-nen` | P2 | 2 (`S08`, `S09`) | `mo` |

---

## Chi tiết từng finding

### `S01` · P1 · `hop-dong-duong-dan-va-toctou-ket-qua`
- **Chỗ trong đặc tả:** §7 mục 1 `(1a)`–`(1c)` (dòng 72–78), §8 `B1`–`B3` (dòng 104–106), §14 (dòng 156–158).
- **Cơ chế:**
  1. **Tự mâu thuẫn `resolve()` với chốt symlink treo và symlink con:** `(1a)` yêu cầu *"đường dẫn được resolve thành tuyệt đối; nếu đường dẫn ấy ĐÃ tồn tại (kể cả symlink treo) thì `Chan` mã 2"*. Trong `launcher.py` (dòng 1530, 2775, 2806, 3167), idiom *"resolve thành tuyệt đối"* là `Path(p).expanduser().resolve()`. Gọi `.resolve()` TRƯỚC kiểm tồn tại sẽ giải tham chiếu symlink treo sang đích không tồn tại, khiến ngay cả `os.path.lexists()` cũng trả `False` ⇒ symlink treo lọt qua `(1a)`! Tương tự, tại `(1b)`, nếu gọi `.resolve()` trước kiểm symlink để lấy `ket_qua_tep` (*"đường dẫn tuyệt đối đã resolve"*), symlink do con tạo trỏ tới tệp thường có sẵn bị giải tham chiếu thành tệp thường (`is_symlink() == False`, `is_file() == True`) và bị ghi `"co"`. Ngoài ra, nếu kiểm cờ bằng `if a.ket_qua_tep:` thì `--ket-qua-tep ""` bị nuốt thành không khai cờ; nếu dùng `action="store"` mặc định của argparse thì lặp `--ket-qua-tep A --ket-qua-tep B` bỏ qua `A` (trái tiền lệ `--agent` ở `launcher.py` dòng 2750, 6394).
  2. **Lỗ symlink thư mục cha phá chính lời khai §14:** Giả sử `--ket-qua-tep /tmp/work/sub/v.json` với `sub` chưa tồn tại (hoặc rỗng) lúc khởi chạy (`lexists == False`, qua `(1a)`). Trong lúc chạy, tiến trình con (hoặc bên khác) tạo/đổi `sub` thành symlink trỏ tới thư mục cũ chứa tệp thường `v.json` ĐÃ tồn tại trước lúc khởi chạy. Lúc thoát `(1b)`, cả `os.lstat(p)` lẫn `os.open(p, O_RDONLY | O_NOFOLLOW)` chỉ kiểm thành phần cuối `v.json` ⇒ thấy `S_ISREG=True`, mở và băm tệp cũ thành `"co"`. Điều này bác thẳng câu khai ở §14 (*"launcher chỉ chứng minh tệp xuất hiện SAU lúc khởi chạy"*). Chính `launcher.py` (dòng 2931–3045) đã phải dùng `_mo_thu_muc_luot`/`_cung_thu_muc`/`_danh_tinh` để chống lái đường dẫn thư mục cho snapshot.
  3. **TOCTOU `lstat`→`open`, FIFO treo launcher, symlink treo do con tạo, `ket_qua_byte` lệch băm, lỗi đọc `OSError` và vị trí băm so với `_cho_cay_chet_truoc_bam`:**
     - Nếu `(1b)` tách `lstat` và `open(p, "rb")`, hoán đổi thành symlink hay FIFO giữa hai lời gọi sẽ theo symlink hoặc treo `open()` vô hạn; đếm `ket_qua_byte` bằng `stat().st_size` riêng (kiểu dòng 3141 `launcher.py`) có thể lệch số byte thật đã đưa vào `sha256`.
     - Nếu `(1b)` kiểm `if not p.exists(): "vang"` trước `is_symlink()`, symlink treo do con tạo bị xếp sai thành `"vang"` thay vì `"khong_hop_le"`.
     - `(1b)` không quy định trạng thái khi tệp thường không đọc được (`PermissionError`/`OSError` — nếu không bắt sẽ sập `lenh_run` trước `_ghi_so`, phá `(1c)`), không nói rõ hành vi khi `lenh_run` thoát sớm trước sinh con (probe/snapshot/`_phong` lỗi ở dòng 2776, 2916, 2925, 2945), và không chốt băm `ket_qua_tep` SAU `_cho_cay_chet_truoc_bam` (dòng 3080, cùng khối băm `stdout.log`/`stderr.log` ở dòng 3138) để tránh băm non khi tiến trình cháu chưa flush xong.
- **Bằng chứng tự đo (trên thư mục tạm trong `out/`, Python 3.13):**
  - `dangling.json -> nonexistent_target.json`: `os.path.lexists(dang) = True`, nhưng `res = dang.resolve()` cho `nonexistent_target.json` và `os.path.lexists(res) = False`.
  - `child_sym -> old_approved.json`: `child_sym.is_symlink() = True`, nhưng `child_sym.resolve().is_symlink() = False` và `child_sym.resolve().is_file() = True`.
  - Đổi thư mục cha `run_sub -> old_dir` (chứa `v.json` có sẵn từ trước): trên `run_sub/v.json`, `os.lstat` trả `S_ISREG = True, S_ISLNK = False` và `os.open(..., O_RDONLY | O_NOFOLLOW)` mở thành công đọc nguyên `{"preexisting": true}`.
  - Symlink treo do con tạo `child_dang -> nope.json`: `child_dang.exists() = False`, `child_dang.is_symlink() = True`, `os.path.lexists(child_dang) = True`.
- **Đề xuất sửa:**
  - `(1a)`: khai `--ket-qua-tep` với `action="append"`, từ chối lặp cờ và chuỗi rỗng/chỉ khoảng trắng bằng `Chan(2)`. Chuẩn hoá tuyệt đối KHÔNG giải tham chiếu thành phần cuối (`os.path.abspath(os.path.expanduser(raw))`), kiểm `os.path.lexists` TRƯỚC mọi phép resolve; ghim tổ tiên đã tồn tại (hoặc đòi thư mục cha đã tồn tại và ghim `(st_dev, st_ino)` / `dir_fd` như `_danh_tinh`/`_mo_thu_muc_luot` của `launcher.py`), ghi `ket_qua_tep` bằng `parent_real / ten_tep` (không resolve thành phần cuối).
  - `(1b)`: chạy SAU `_cho_cay_chet_truoc_bam` (cùng khối băm `stdout.log` ở dòng 3138). Xác nhận không có thành phần symlink mới sinh từ tổ tiên đã ghim tới tệp; phân loại bằng `lstat` (`FileNotFoundError`/`NotADirectoryError` ⇒ `"vang"`, khác `S_ISREG` kể cả symlink treo/thư mục/FIFO ⇒ `"khong_hop_le"`); trên POSIX mở bằng `os.open(..., O_RDONLY | O_NOFOLLOW | O_NONBLOCK)` + `os.fstat(fd)` xác nhận `S_ISREG`, tính `ket_qua_sha256` và `ket_qua_byte` trên ĐÚNG một luồng đọc từ `fd`; quy định rõ lỗi `OSError` lúc mở/đọc (vd `PermissionError`) ra `"khong_hop_le"` (hoặc `"khong_doc_duoc"`), băm/byte `null`, giữ nguyên `ma_thoat` theo `(1c)`. Bổ sung ca symlink thư mục cha vào `B3`.

---

### `S02` · P1 · `hop-dong-duong-dan-va-toctou-ket-qua`
- **Chỗ trong đặc tả:** §7 mục 3 `(3b)` (dòng 84–87), §8 `C2` (dòng 111).
- **Cơ chế:**
  - `(3b)` chỉ ghi *"`ket_qua_sha256` bằng sha256 của tệp đưa vào; tệp là JSON hợp lệ qua `_vl_noi_tai`"* mà không bắt buộc đọc tệp ĐÚNG MỘT LẦN bằng `_doc_json(a.offline_ket_qua, RC_GATE)` (dòng 2968 `packet_loop.py`).
  - Nếu executor đọc tệp một lần để tính `sha256` rồi đọc lần thứ hai để phân tích JSON: mở cửa sổ TOCTOU giữa lúc băm và lúc parse (tệp đổi giữa hai lần đọc vượt qua K4 với nội dung chưa từng được băm).
  - Nếu executor dùng `json.loads` chuẩn thay vì `_doc_json`: chấp nhận khoá trùng (ví dụ `{"ket_luan": "changes_requested", ..., "ket_luan": "approve"}` hoặc ghi đè `findings` có P1 bằng `"findings": []` đứng sau) và chấp nhận `NaN`/`Infinity` — vi phạm trực tiếp luật JSON nghiêm của `ADR-0069` Q5 (*"JSON chuẩn: không khoá trùng, không `NaN`, không `Infinity`"*). `C2` chỉ thử *"JSON hỏng"*, không thử khoá trùng/`NaN`, nên bản cài đặt dùng `json.loads` đạt trọn `C2`.
- **Bằng chứng tự đo (trên `cay-kho/.claude/dev/packet_loop.py`, thư mục tạm trong `out/`):**
  - Với `{"schema":"verdict_lop.v1","ket_luan":"changes_requested","ket_luan":"approve"}`: `json.loads` chấp nhận và trả `{'schema': 'verdict_lop.v1', 'ket_luan': 'approve'}`; `packet_loop._doc_json(path, 12)` đọc bytes đúng một lần, trả cặp `(obj, sha256)` và từ chối ngay với `rc=12` (`ValueError: khoá trùng 'ket_luan' — bằng chứng mâu thuẫn`).
- **Đề xuất sửa:** Ghi rõ trong `(3b)` rằng K4 đọc `--offline-ket-qua` đúng một lần qua `_doc_json(a.offline_ket_qua, RC_GATE)` để lấy cả đối tượng JSON (cấm khoá trùng/`NaN`/`Infinity`) lẫn `sha256` trên cùng một mảng byte; bổ sung ca khoá trùng (vd lặp `ket_luan`) và `NaN` vào `C2`.

---

### `S03` · P1 · `k4-k5-va-mien-cong-che-nhau`
- **Chỗ trong đặc tả:** §7 mục 3 `(3a)`, `(3c)`, `(3d)`, `(3f)` (dòng 83–91), §8 `C2`–`C4` (dòng 111–113).
- **Cơ chế:**
  1. **Hai đường `(3d)` + `mien_cong: <H> K4` (#1788 trên nền `9b76f86`) làm P3 lọt khỏi K5:** Trong `cmd_kiem_merge` (dòng 4003–4009 `packet_loop.py`), `k4()` chạy trước rồi `k5()` chạy whenever `"K3" in dat or "K3" in mien`. Khi người gọi truyền CẢ `--offline-stdout` lẫn `--offline-ket-qua` (bản ghi approve hợp lệ chứa P3 mở `F07`), nếu `k4()` kiểm `--offline-stdout` trước rồi `_die(...)` khi stdout đỏ (ví dụ lỗi format `**KET_LUAN: approve**`): nhánh `--offline-ket-qua` không kịp chạy ⇒ `("offline", "F07")` KHÔNG vào `p3` ⇒ `K5` báo **ĐẠT** dù còn P3 mở! Khi chủ kho dùng `mien_cong: <H> K4 — ...` (#1788) để miễn đúng lỗi K4, `kiem-merge` trả **`rc=0`** (`CÓ MIỄN: K4`) mà `offline:F07` lọt hoàn toàn, không hề có cảnh báo `MIỄN-HỆ-QUẢ K5` (dòng 4038 chỉ in `MIỄN-HỆ-QUẢ K5` cho `"K3" in dung`). Tương tự, nếu bản thân nhánh `--offline-ket-qua` làm K4 đỏ (ví dụ `head` hay `ma_thoat` sai) và K4 được miễn qua `mien_cong: <H> K4`, K5 vẫn đạt mà không báo hệ quả thiếu P3 từ K4. Đồng thời lưu ý `packet_loop_test.py::mc_bang_phu_thuoc` (dòng 21023–21034) khoá cứng tập `phu[...]` là `{K5←K3, K6←K1, K2b←K2}` và khoá nguyên chuỗi `'raise ValueError("K4 human cần K1 hợp lệ")'` trong `cmd_kiem_merge`.
  2. **Đường `--human-audit-comment` có thể nuốt im lặng `--offline-ket-qua` thiếu `--offline-run-json`:** Hiện tại dòng 3931 `packet_loop.py` viết `if not (a.offline_run_json or a.offline_stdout): if a.human_audit_comment: return`. Nếu sửa `(3a)` mà không thêm `a.offline_ket_qua` vào điều kiện hiện diện này (và không kiểm bằng `is not None` để chặn chuỗi rỗng `""`), truyền `--human-audit-comment <đạt> --offline-ket-qua <đỏ>` (không `--offline-run-json`) sẽ thoát sớm ở `return` và cho K4 **ĐẠT** — trái `ADR-0063` (*"Khi truyền cả model và human, cả hai phải hợp lệ trên cùng H"*). `C1`–`C4` cũng hoàn toàn thiếu các ca kiểm nửa-cặp: `--offline-ket-qua` không có `--offline-run-json`, `--offline-run-json` đứng một mình (thiếu cả stdout lẫn ket-qua), và `--human-audit-comment` đi cùng `--offline-ket-qua`.
  3. **Lệch định dạng `findings[].id` giữa `_vl_noi_tai` và `k5()`:** `_vl_noi_tai` (dòng 7656) chỉ đòi `_vl_chuoi(f["id"])` (`type is str and bool(x.strip())`), chấp nhận cả khoảng trắng và dấu phẩy `,`; trong khi `k5()` (dòng 3946) khớp `re.fullmatch(rf"mien_p3: {h} (\S+)", x)` và tách `split(",")`. Bản ghi có P3 `id = "F 07,F08"` qua `_vl_noi_tai` và K4, vào K5 thành `offline:F 07,F08` không bao giờ khớp được với bất kỳ dòng `mien_p3:` hợp lệ nào.
- **Bằng chứng tự đo (đối chiếu `packet_loop.py` `9b76f86` và thử `_vl_noi_tai`):**
  - `packet_loop.py` dòng 3926–3935 (điều kiện thoát sớm `human_audit_comment`), dòng 4003–4009 (thứ tự `K4`→`K5`), dòng 4038 (`MIỄN-HỆ-QUẢ  K5` chỉ kiểm `"K3" in dung`), `packet_loop_test.py` dòng 21023–21034 (`mc_bang_phu_thuoc`).
  - `_vl_noi_tai` chấp nhận `findings: [{"id": "F 07,F08", "class_slug": "lop-p3", "muc": "P3"}]` (trả `mo = {'lop-p3'}`), không khớp regex `\S+` / `split(",")` của `k5()`.
- **Đề xuất sửa:**
  - Chốt trong §7(3): (i) kiểm hiện diện mọi cờ offline bằng `is not None`: có bất kỳ cờ nào trong `--offline-run-json`, `--offline-stdout`, `--offline-ket-qua` thì bắt buộc có `--offline-run-json` VÀ ít nhất một trong `--offline-stdout` / `--offline-ket-qua` (áp dụng cả khi có `--human-audit-comment`); (ii) khi có cả hai đường `(3d)` (hoặc human + offline), không dừng sớm bỏ qua việc kiểm/đọc P3 của đường còn lại — mọi lỗi được gom vào K4 nhưng P3 từ một `--offline-ket-qua` hợp lệ vẫn đi vào `p3` cho K5; (iii) định nghĩa rõ tương tác với #1788 `mien_cong: <H> K4`: nếu `"K4" in dung` và `"K5" in dat` khi có `--offline-ket-qua` (hoặc `--human-audit-comment`), in `  MIỄN-HỆ-QUẢ  K5: P3 từ K4 không chắc đầy đủ vì K4 miễn` (không đụng `phu[...]` để giữ bất biến `mc_bang_phu_thuoc`, và giữ nguyên dòng `'raise ValueError("K4 human cần K1 hợp lệ")'`); (iv) ở `(3c)`, chặn `id` của P3 chứa khoảng trắng hoặc `,` ngay tại K4 (hoặc giới hạn mẫu `id` không có `\s` và `,`). Bổ sung ca tương ứng vào `C2`/`C3`/`C4`.

---

### `S04` · P1 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §7 mục 3 `(3b)`–`(3c)` (dòng 84–88), §8 `C2`, `C3`, `G1` (dòng 111–112, 117).
- **Cơ chế (vi phạm luật L3 của `soan-spec/SKILL.md` — làm `G1` bất khả thi):**
  `G1` đòi *"trọn bảng không đột biến nào sống"*, nhưng `C2` và `C3` yêu cầu các đột biến tương đương (bất tử về mặt toán học) hoặc không bị giết bởi ca tương ứng:
  1. **`C2` — đột biến bỏ `loai == "ma"` là bất tử:** `cmd_kiem_merge` (dòng 3896) buộc `H` là 40 hex. Trong `_vl_noi_tai` (dòng 7621, 7644), `VL_DOI_TUONG` buộc `doi_tuong` là **64 hex** cho `dac_ta`/`ke_hoach` và chỉ **40 hex** cho `ma`. Do đó không tồn tại bất kỳ đầu vào nào vừa qua `_vl_noi_tai` vừa có `doi_tuong == H` mà `loai != "ma"` ⇒ mọi đột biến bỏ phép so `loai == "ma"` trong K4 đều **luôn sống sót**.
  2. **`C2` — đột biến bỏ `schema == "verdict_lop.v1"` là bất tử:** `_vl_noi_tai` (dòng 7641) đã kiểm `_vl_can(d["schema"] == "verdict_lop.v1", ...)`, nên đột biến bỏ phép so `schema` ở K4 cũng **luôn sống sót**.
  3. **`C2` — `run.json` `ma_thoat` là `True` không giết được đột biến bỏ `type(...) is int` LẪN đột biến bỏ `== 0`:** Trong Python, `True == 0` là `False` VÀ `type(True) is int` là `False`. Do đó trên ca `ma_thoat: True`, bỏ `type(...) is int` (chỉ còn `r.get("ma_thoat") == 0`) vẫn ra `False` (K4 vẫn đỏ ⇒ đột biến sống!), và bỏ `== 0` (chỉ còn `type(r.get("ma_thoat")) is int`) cũng vẫn ra `False` (K4 vẫn đỏ ⇒ đột biến sống!). Để giết cả hai, phải có `ma_thoat: False` (`False == 0` là `True`, `type(False) is int` là `False`) VÀ `ma_thoat: 1` (`type(1) is int` là `True`, `1 == 0` là `False`).
  4. **`C2` — hai ca dễ bị chốt khác che làm sống đột biến:**
     - `ket_luan == "changes_requested"` trên fixture 0 finding bị `_vl_noi_tai` bác ngay (`changes_requested mà không có lớp mở nào`, dòng 7687) ⇒ đột biến bỏ `v["ket_luan"] == "approve"` sống sót trừ khi fixture có ít nhất một lớp P3 mở (hoặc thêm ca `ket_luan == "blocked"` với 0 finding, vốn qua `_vl_noi_tai`).
     - `ket_qua_trang_thai == "vang"` nếu đồng thời đặt `ket_qua_sha256: null` (như output thật của launcher) thì bị `ket_qua_sha256 == sha` chặn sẵn ⇒ đột biến bỏ `ket_qua_trang_thai == "co"` sống sót trừ khi fixture giữ `ket_qua_sha256` khớp tệp.
  5. **`C3` — đột biến `đẩy cả lớp đã đóng` bất tử theo bất biến `_vl_noi_tai`:** Trong `_vl_noi_tai` (dòng 7660–7668), mọi dòng `bang_lop` có `trang_thai == "dong"` bắt buộc không có finding nào (`finding_ids == []`). Trên mọi bản ghi hợp lệ qua `_vl_noi_tai`, duyệt `v["findings"]` hay duyệt `bang_lop[*]["finding_ids"]` không lọc `trang_thai == "mo"` cho kết quả giống hệt nhau ⇒ đột biến bỏ lọc `trang_thai == "mo"` là **đột biến tương đương (bất tử)** (hơn nữa mô tả ca `C3` không hề đặt lớp `dong` nào trong fixture).
- **Bằng chứng tự đo (Python 3.13 trên `packet_loop.py` `9b76f86`):**
  - `val=True`: `full=False | drop_type=False | drop_eq0=False` (cả hai đột biến sống); `val=False`: `full=False | drop_type=True | drop_eq0=False`; `val=1`: `full=False | drop_type=False | drop_eq0=True`.
  - `_vl_noi_tai`: `schema sai` ⇒ REJECT (`schema phải là verdict_lop.v1`); `loai=dac_ta + doi_tuong=H(40)` ⇒ REJECT (`doi_tuong sai độ dài/dạng theo loai`); `loai=dac_ta + doi_tuong=64hex` ⇒ PASS nhưng `doi_tuong == H` là `False`; `changes_requested + 0 findings` ⇒ REJECT (`changes_requested mà không có lớp mở nào`); `changes_requested + open P3` ⇒ PASS; `blocked + 0 findings` ⇒ PASS; `dong class with finding` ⇒ REJECT (`trang_thai/mức phải là ('mo', 'P3')`).
- **Đề xuất sửa:**
  - Trong `(3b)` và `C2`: tách rõ các phép kiểm ĐỘC LẬP của K4 (mỗi phép có một đột biến giết được) khỏi hệ quả do `_vl_noi_tai` + `doi_tuong == H` cưỡng chế (`schema == "verdict_lop.v1"`, `loai == "ma"` — giữ ca âm đối chứng nhưng không đòi đột biến bất tử); thay `ma_thoat: True` bằng cặp `ma_thoat: False` + `ma_thoat: 1`; nêu rõ fixture `ket_qua_trang_thai == "vang"` phải giữ `ket_qua_sha256` khớp tệp; nêu rõ fixture `ket_luan == "changes_requested"` có lớp P3 mở và thêm ca `ket_luan == "blocked"` (0 finding).
  - Trong `(3c)` và `C3`: đổi diễn đạt theo bất biến thật của `verdict_lop.v1` (mọi finding trong `v["findings"]` đã thuộc lớp `mo` sau `_vl_noi_tai`, đẩy mọi finding `muc == "P3"` với khoá `("offline", f["id"])`), thay đột biến `đẩy cả lớp đã đóng` bằng đột biến giết được thật (vd không đẩy P3 vào `p3`; đẩy `class_slug` thay `id`; đổi tiền tố khác `"offline"`).

---

### `S05` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §7 mục 4 (dòng 92), §8 mở đầu (dòng 99–100) và `G1` (dòng 117).
- **Cơ chế:**
  - §8 (dòng 99–100) yêu cầu chung cho mọi tiêu chí: *"tính là giết khi ca đích đỏ bằng `TinHieuChotCa` của chính ca ấy (không tín dụng giả)."*
  - Trên nền `9b76f86`, `TinHieuChotCa` chỉ tồn tại trong `launcher_test.py` (dòng 190). `packet_loop_test.py` KHÔNG có `TinHieuChotCa`; lớp chốt không tín dụng giả trong `packet_loop_test.py` là `ChotB4` (dòng 19844), và `chay_suite` (dòng 9261) CHỈ áp điều kiện `type(ex) is ChotB4 and ex.args[:1] == (ten,)` cho hai tiền tố `("cong_b4_", "cong_d2b_")`.
  - Tiền tố `cong_c_k4v_*` (§7 mục 4) rơi vào nhánh `else:` (dòng 9266), nơi mọi ngoại lệ thường (`KeyError`, `TypeError`, `AssertionError` trần, lỗi dựng fixture) đều được tính là giết đột biến — hở đúng quy tắc chống tín dụng giả mà §8 đòi.
  - Ngoài ra, `G1` gộp `--dot-bien trọn bảng` cho cả hai tệp test trong khi chỉ `launcher_test.py` nhận cờ `--dot-bien`; `packet_loop_test.py` không có parser `--dot-bien` (chạy thẳng `main()` sẽ chạy cả nền lẫn `MUTANTS`, hoặc qua `packet_loop_test_manh.py`), và `doctrine-scan` trong `G1` chỉ đòi `rc 0` thay vì bằng chứng dương (`doctrine-scan: sạch — đã quét N tệp, 0 chỗ chép doctrine`, xem `CLAUDE.md`).
- **Bằng chứng tự đo (trên `cay-kho/` `9b76f86`):**
  - Đếm `TinHieuChotCa` trong `.claude/dev/packet_loop_test.py`: 1 lần xuất hiện (dòng 5511, chỉ là chú thích); 0 định nghĩa lớp. `ChotB4` định nghĩa tại dòng 19844; `chay_suite` dòng 9261 kiểm `if ten.startswith(("cong_b4_", "cong_d2b_")):`.
  - `launcher_test.py --help` có `--dot-bien`; `packet_loop_test.py` dòng 16015 `def main()` không nhận `argv`/`--dot-bien` (chạy `--help` chạy thẳng cả suite).
- **Đề xuất sửa:** Sửa §7(4) và §8 ghi rõ: `launcher_test.py` dùng `TinHieuChotCa` (chạy `launcher_test.py` và `launcher_test.py --dot-bien`); `packet_loop_test.py` thêm `"cong_c_k4v_"` vào nhánh `ChotB4` của `chay_suite` dòng 9261 và mọi ca `cong_c_k4v_*` ném `ChotB4(tên_ca, ...)` khi lệch (chạy trọn `packet_loop_test.py` gồm cả `MUTANTS`); `G1` đòi bằng chứng dương của `doctrine-scan --root .` (`sạch`, `0 chỗ chép doctrine`, số tệp > 0).

---

### `S06` · P2 · `tieu-chi-va-dot-bien-khong-do-hoac-bat-tu`
- **Chỗ trong đặc tả:** §8 `B1`, `B2`, `B3`, `C2`, `D1` (dòng 104–106, 111, 116).
- **Cơ chế (đạt hình thức mà chốt vẫn hở — vi phạm L3 và L6 của `soan-spec/SKILL.md`):**
  1. **`B1` thiếu đột biến đặt chốt sau probe nhưng trước `_phong`:** `(1a)` đòi `Chan(2)` *"trước mọi probe và trước khi sinh tiến trình con"*, nhưng `B1` chỉ có đột biến `đặt chốt sau _phong`. Nếu chốt bị đặt sau `chay_cac_probe` (dòng 2768) và trước `_cap_id`/`_phong` (hoặc ca kiểm yếu nhánh `_probe_spawn`), `đặt chốt sau _phong` vẫn chết trong khi probe (`_probe_ghi` ghi đĩa, `_probe_spawn` chạy con) đã kịp chạy (cùng lớp lỗi `r1774_probe_spawn_truoc_qd` của #1774).
  2. **`B2` không ràng buộc `P` là đường dẫn tương đối và không kiểm UTF-8 cho `ket_qua_byte`:** Nếu `B2` truyền `P` đã là đường dẫn tuyệt đối (`tmp / "kq.json"`), đột biến `ghi đường dẫn tương đối` sẽ **không làm đỏ `B2`**! Đồng thời không có ràng buộc nội dung UTF-8 nhiều byte (tiếng Việt như `verdict_lop.v1`) hay đột biến cho `ket_qua_byte`, nên lỗi đếm ký tự thay vì byte (`len(str)`) vẫn qua `B2`.
  3. **`B3` thiếu kiểm `ket_qua_byte is None`, `ket_qua_tep` và bỏ sót ca "không phải tệp thường" (thư mục/FIFO) và symlink treo do con tạo:** `(1b)` ghi *"nếu là symlink hay không phải tệp thường thì `khong_hop_le`, hai trường băm/byte là `null`"*, nhưng `B3` chỉ nêu `băm null` và chỉ thử symlink tới tệp có nội dung. Một cài đặt chỉ kiểm `is_symlink()` (bỏ `S_ISREG` ⇒ thư mục/FIFO hỏng hoặc treo) hoặc kiểm `exists()` trước `is_symlink()` (symlink treo con tạo thành `"vang"`) vẫn đạt `B3`.
  4. **`C2` bỏ sót hoàn toàn điều kiện `trang_thai == "xong"` của `run.json`:** Trong `launcher.py` (dòng 3097–3107), khi `--chup-workspace` phát hiện reviewer ghi vào workspace, `run.json` vẫn có `ma_thoat == 0`, `head == H`, `ket_qua_trang_thai == "co"` và `ket_qua_sha256` khớp, chỉ đổi `trang_thai = "ghi_workspace"`. Bỏ điều kiện `r.get("trang_thai") == "xong"` ở đường mới K4 vẫn **xanh trọn `C1`–`C6`**!
  5. **`D1` hở theo luật L3 và L6(b):** §7(5) đòi mô tả `--ket-qua-tep`, **"tệp phải vắng lúc khởi chạy"**, bốn khoá `run.json`, và `kiem-merge --offline-ket-qua`. Nhưng `D1` chỉ tìm 4 tên khoá + `--offline-ket-qua` — **thiếu chính cờ `--ket-qua-tep`**, **thiếu `kiem-merge`**, **thiếu lời khẳng định tệp phải vắng lúc khởi chạy**, và thiếu cặp đột biến bắt buộc của L6(b) (ngắt dòng lại giữ nghĩa ⇒ vẫn xanh; đổi hậu tố khẳng định ⇒ đỏ). Một đoạn ghi *"tệp có sẵn vẫn ghi `ket_qua_tep` `ket_qua_sha256` `ket_qua_byte` `ket_qua_trang_thai` `--offline-ket-qua`"* (bỏ hẳn `--ket-qua-tep` và viết ngược luật khởi chạy) vẫn xanh `D1`.
- **Bằng chứng tự đo:**
  - Đối chiếu trực tiếp từng dòng `B1`, `B2`, `B3`, `C2`, `D1` ở `SPEC.md` dòng 104–116 với §7 dòng 72–94 và `launcher.py` dòng 2768, 3097–3107.
  - Trên `docs/GOI_AGENT_DA_NEN.md` nền `9b76f86`: cả 6 chuỗi (`ket_qua_tep`, `ket_qua_sha256`, `ket_qua_byte`, `ket_qua_trang_thai`, `--offline-ket-qua`, `--ket-qua-tep`) đều cho số lần xuất hiện = `0`.
- **Đề xuất sửa:** Bổ sung: (`B1`) đột biến `đặt chốt sau chay_cac_probe` (trước `_phong`); (`B2`) bắt buộc `P` là đường dẫn tương đối + nội dung tiếng Việt UTF-8 nhiều byte + đột biến `ket_qua_byte`; (`B3`) kiểm `ket_qua_byte is None` + `ket_qua_tep` tuyệt đối, thêm ca con tạo thư mục và symlink treo + đột biến bỏ `S_ISREG` / kiểm `exists()` trước `is_symlink()`; (`C2`) thêm ca `trang_thai == "ghi_workspace"` (giữ `ma_thoat == 0`, băm khớp) + đột biến bỏ `trang_thai == "xong"`; (`D1`) đòi khớp trong CÙNG một đoạn (sau gộp khoảng trắng từng đoạn) đủ `--ket-qua-tep`, khẳng định tệp phải vắng lúc khởi chạy, bốn khoá `ket_qua_*`, `kiem-merge --offline-ket-qua`, kèm đột biến ngắt dòng lại (xanh) và đảo hậu tố/xoá tên cờ (đỏ) theo L6(b).

---

### `S07` · P2 · `sai-luat-luat-dung-va-ma-e`
- **Chỗ trong đặc tả:** §10 `luat_dung` (dòng 128–132).
- **Cơ chế:**
  1. **Thiếu dữ kiện bắt buộc phải mang theo khi hỏi (luật L7 `soan-spec/SKILL.md` và bảng `ADR-0067`):** L7 quy định mục `luat_dung` ghi *"Mã E1, E2 hay E3 của danh sách đóng, **kèm thứ ADR ấy bắt mang theo khi hỏi**"*. §10 dòng 131–132 nêu `E2:` và `E3:` nhưng bỏ trống hoàn toàn phần phải mang theo (`E2`: mức đã dùng, còn thiếu bao nhiêu, để làm gì; `E3`: quyết định nào, bằng chứng, hậu quả nếu giữ nguyên; `E5`: diff, lý do, ai được thêm quyền gì).
  2. **Xếp sai mã E trái `ADR-0067`:**
     - Dòng 131 xếp *"duyệt băm đặc tả này, cấp lease, duyệt merge (M7)"* vào **`E2`**. Theo bảng chuyển tiếp và QĐ2/QĐ4/QĐ5 của `ADR-0067`, *"Duyệt băm đặc tả"* đã có hiệu lực từ land ADR-0067 và chỉ còn hỏi ở **`E3, E4, E5`** — không bao giờ là `E2`! Với packet chạm `E5` (§11), cả duyệt băm đặc tả, cấp lease và duyệt merge M7 đều là **`E5`** (đổi cổng merge K4); `E2` dành cho thiếu tài nguyên/quyền (vd máy Windows M3 offline quá hạn, thiếu quyền mở Issue).
     - Dòng 132 xếp *"chạm tệp ngoài `write_set`"* vào `E3`: đổi quyết định Q1–Q12 của chủ kho đúng là `E3`, còn phát sinh tệp ngoài `write_set` trên packet `E5` là phải sửa đặc tả sang revision mới trình chủ kho duyệt băm theo `E5` (chỉ thành `E3` khi đảo một quyết định chủ kho đã chốt như Q5).
  3. **Dòng 130 cần nói rõ quan hệ giữa §12 và `ADR-0069` Q3:** Với đặc tả mang `tran_dung_som: ADR-0069`, chạm trần bốn trục Q2 hay dừng cứng Q4 đi đường thu hẹp/tách theo `ADR-0069` Q3 (không `nang_tran`, không hỏi `E2` theo câu cũ của protocol §12).
- **Bằng chứng tự đo:** Đối chiếu trực tiếp `SPEC.md` dòng 128–132 với `cay-kho/docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md` (bảng E1–E5 dòng 25–31, QĐ2/QĐ4/QĐ5 dòng 38–57, bảng chuyển tiếp dòng 202–217), `cay-kho/docs/adr/0069-dung-som-vong-va.md` Q3 (dòng 44–58) và `cay-kho/.claude/skills/soan-spec/SKILL.md` L7 (dòng 111–116).
- **Đề xuất sửa:** Sửa §10 chỉ gồm hai loại dòng đúng L7: (i) điểm dừng `docs/PROTOCOL_DA_PHIEN.md` §12 và `ADR-0069` Q2–Q4 (chạm trần/dừng cứng ⇒ thu hẹp hoặc tách theo Q3, không `nang_tran`, không hỏi E2); (ii) các mã `E1`, `E2`, `E3`, `E5` đúng phân loại `ADR-0067` (duyệt băm đặc tả/revision mở rộng `write_set`, cấp lease, duyệt merge M7 thuộc `E5`; thiếu máy Windows M3/quota/quyền thuộc `E2`; đổi Q1–Q12 thuộc `E3`), mỗi mã ghi đủ thứ `ADR-0067` bắt mang theo khi hỏi.

---

### `S08` · P2 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §8 dòng 115 (`C6`) và dòng 120–121 (*"Chạy thử trên nền trước khi đóng băng"*).
- **Cơ chế (vi phạm L5 và L6 đoạn cuối của `soan-spec/SKILL.md`):**
  1. Dòng 120–121 khai: *"Chạy thử trên nền trước khi đóng băng: B1–B6, C1, C3, C4, **C6**, D1 phải ra màu 'chưa làm' (cờ chưa tồn tại ⇒ lỗi tham số hoặc 0 khớp); C5 xanh trên nền là đúng."*
  2. Nhưng `C6` (dòng 115) cố ý **KHÔNG truyền `--offline-ket-qua`**, chỉ đưa stdout JSON một dòng chứa `\nKET_LUAN: approve` vào đường cũ và đòi `K4 đỏ`. Trên nền `9b76f86`, `k4()` tách dòng và so `dong[-1].strip() == "KET_LUAN: approve"` ⇒ **ĐÃ ĐỎ sẵn** ⇒ `C6` trên nền **XANH sẵn** (giống `C5`, canh bất biến đường cũ, răng từ đột biến `nới phép so dòng cuối sang "chứa chuỗi"`), hoàn toàn không ra màu "chưa làm"!
  3. Ngược lại, **`C2`** (dùng cờ mới `--offline-ket-qua`, thật sự ra màu "chưa làm" trên nền) lại bị **bỏ sót** khỏi danh sách dòng 120.
  4. Cột `mục tiêu` của `C6` ghi `3b` (đường mới) trong khi `C6` đo đường cũ (`3e`).
- **Bằng chứng tự đo (Python 3.13 theo đúng biểu thức dòng 3938–3941 `packet_loop.py` `9b76f86`):**
  - Với `c6_stdout = {"conversation_id": "1", "status": "ok", "response": "ok\nKET_LUAN: approve"}`: `len(dong) = 1`, `dong[-1].strip() == "KET_LUAN: approve"` là **`False`** (K4 trên nền đã đỏ ⇒ `C6` xanh trên nền), còn `"KET_LUAN: approve" in stdout` là **`True`** (đột biến nới sang chứa chuỗi làm `C6` đỏ).
- **Đề xuất sửa:** Đổi cột `mục tiêu` của `C6` thành `3e`; sửa dòng 120–121 thành: `B1–B6, C1, C2, C3, C4, D1` ra màu "chưa làm" trên nền `9b76f86`; `C5` và `C6` xanh sẵn trên nền là đúng (răng từ đột biến).

---

### `S09` · P3 · `sai-so-lieu-tham-chieu-va-phan-loai-nen`
- **Chỗ trong đặc tả:** §3 mục 4 (dòng 37), §6 (dòng 66), §13 (dòng 145–147), §14 (dòng 153–159).
- **Cơ chế:**
  1. **§3 mục 4 (dòng 37):** Khai `MAU_run_e83564b0.json` có **46 khoá**, nhưng số đo thật trên đúng tệp mẫu là **47 khoá** cấp đầu (`len(d) == 47`). Kết luận *"không khoá nào là tệp đầu ra hay verdict"* vẫn đúng và con số không chống đỡ lời khai thẩm quyền nên mức P3.
  2. **§6 (dòng 66):** Con trỏ nội bộ sai: *"Không kiểm họ model của reviewer so với executor (Q11; **xem §12**)."* §12 là `hinh_dang_ke_thua` (không nhắc họ model hay Q11); mục đúng là **§14** (`chua_do_duoc`, dòng 154).
  3. **§13 (dòng 145–147):** Kết quả đo `ai-dang-giu` lúc 15:00Z chỉ liệt kê 4 tệp (`packet_loop.py`, `packet_loop_test.py`, `launcher.py`, `launcher_test.py`), bỏ sót tệp thứ 5 trong `write_set` là `docs/GOI_AGENT_DA_NEN.md` (dù dòng 149 ngay dưới đòi đo lại cho *"cả năm tệp"*). Nên ghi rõ thêm rằng cả #1788 (`c9f5168da`) lẫn #1796 (`9b76f8684`) đều đã merge vào `origin/master` nền `9b76f86` (chỉ còn chờ nhả lease).
  4. **§14 (`chua_do_duoc`):** Chưa khai giới hạn rằng đường mới K4 chỉ chạy `_vl_noi_tai` trên bản ghi đơn lẻ của lượt cuối, KHÔNG chạy `_vl_chuyen` đối chiếu với `luot - 1` (nên một bản ghi `luot >= 2` bỏ trống `doi_chieu` hay bỏ sót lớp mở từ lượt trước vẫn qua K4 nếu không chạy riêng `kiem-verdict --truoc`).
- **Bằng chứng tự đo:**
  - `len(json.loads(Path("MAU_run_e83564b0.json").read_text())) == 47`.
  - `SPEC.md` dòng 66 ghi `xem §12`; dòng 138–141 (§12) không nhắc Q11/họ model; dòng 154 (§14) có câu Q11.
  - `git log -n 10 --oneline` trong `cay-kho`: `9b76f8684` là `Merge #1797 — DON-RAC-C2 (#1796)`, `c9f5168da` là `Merge #1792 — land MIEN-CONG-K r6 (#1788)`.
  - `_vl_noi_tai` (dòng 7671 `packet_loop.py`) chỉ cấm `doi_chieu` khác rỗng ở `luot == 1`, không đòi `doi_chieu` khác rỗng ở `luot >= 2`.
- **Đề xuất sửa:** Sửa `46 khoá` → `47 khoá` (cấp đầu) ở §3 mục 4; sửa `xem §12` → `xem §14` ở §6; bổ sung trạng thái `docs/GOI_AGENT_DA_NEN.md` vào số đo 15:00Z ở §13; thêm một gạch đầu dòng ở §14 nêu rõ K4 chỉ chạy `_vl_noi_tai` một lượt, không chạy `_vl_chuyen`.

---

## Đã kiểm và sạch
- **Định danh & băm đặc tả:** `sha256sum SPEC.md` = `c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3` (khớp prompt). Ngữ pháp định danh `ADR-0063` trên `SPEC.md` sạch (`_che_khong_render` 0 lỗi, LF chuẩn, không CRLF, H1 khớp `packet_id: K4-VERDICT-CO-BAM` và `revision: 1`).
- **Khai ADR & trần (§9, đầu tệp):**
  - `tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544`: cả 3 phép đo hiệu lực `ADR-0055` đạt (`cat-file -e <L>:...` rc 0, `<L>^1:...` rc 128, thuộc `rev-list --first-parent origin/master`, `is-shallow-repository == false`), không kèm dòng `ADR-0052`.
  - `tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab`: cả 3 phép đo hiệu lực `ADR-0053` đạt (rc 0, rc 128, thuộc first-parent `origin/master`).
  - `tran_dung_som: ADR-0069`: đúng mẫu `ADR-0069` Q1 và `soan-spec` §3; không chép số trần, không ngân sách mềm, không khối `nang_tran`.
  - `windows: required`: đúng `ADR-0060` M3 (chạm `.claude/dev/**` và khai tường minh). Không khai `dieu_kien_merge` ⇒ áp mặc định `ADR-0060` theo `ADR-0062` N1.
- **`review_class` (§4), `write_set` (§5), `pham_vi_e` (§11), `hinh_dang_ke_thua` (§12):**
  - `review_class: sensitive` khớp classifier `ops/lease_publish.py` (dòng 62–63 liệt kê `.claude/dev/packet_loop.py` và `.claude/dev/launcher.py` là `sensitive`).
  - `write_set` liệt kê tường minh 5 tệp (không ký tự đại diện, dưới trần 6 tệp của `ADR-0053`); mỗi mục `muc_tieu` 1–5 chiếu được vào đúng một tệp trong `write_set` (đạt L2).
  - `pham_vi_e`: khai chạm `E5`, không chạm `E4`, chờ chủ kho duyệt băm — đúng `ADR-0067` và L7.
  - `hinh_dang_ke_thua: khong_ap_dung` — đúng L4 vì không phải packet khắc phục một packet đã land.
- **Khớp mã nền §3 (trừ số khoá 46→47 ở `S09`):**
  - `packet_loop.py` hàm `k4` đúng dòng 3926–3942 trên `9b76f86`; điều kiện đường cũ đúng như mô tả.
  - `_vl_noi_tai` đúng dòng 7638 trên `9b76f86`, thật sự bác `ket_luan: approve` khi còn lớp mở P0–P2 (dòng 7686); `MAU_verdict_lop_ma-2.json` qua `_vl_noi_tai` sạch (`set()`).
  - Nợ `ADR-0069-VERDICT-CHEP-TAY` tồn tại nguyên văn tại `docs/adr/0069-dung-som-vong-va.md:169`.
  - Ba ca hồi quy `cong_c_k4_head`, `cong_c_k4_ma_thoat`, `cong_c_k4_stdout` có mặt tại `packet_loop_test.py` dòng 9514–9516 (đúng `C5`; lưu ý thêm có ca `cong_c_k4_changes` ở dòng 9517 và hai đột biến bám chuỗi `c1106_k4_bo_head`/`c1106_k4_bo_stdout_sha` ở dòng 9587–9588 cần giữ/cập nhật khi sửa `k4`).
  - `doctrine-scan --root cay-kho` sạch (`rc=0`, 12 tệp, 0 chỗ chép doctrine).
- **Đối chiếu cổng D5 (#1796) trên `cay-kho/master` `9b76f86`:** D5 chỉ sửa `_d5_ref_giu_tren_may_chu`, `_d5_nha_that`, `_d5_don_rac` trong `kiem-dong-wp` (dòng 4206–4294 `packet_loop.py`), `.claude/skills/land-packets/SKILL.md` và `ops/don_rac_test.py` — không chồng lấn hay mâu thuẫn với K4/K5 hay `launcher.py`. (Phần tương tác với #1788 `mien_cong:` đã báo ở `S03`.)
- **Mục tiêu `1c`, `1d`, `1e`, `3e`, `3f` và tiêu chí `B4`, `B5`, `B6`, `C1`, `C5`, `G2`:** Về mặt thiết kế phù hợp phạm vi và các quyết định Q1–Q12 (trừ phần giao cắt với `S01`–`S06`, `S08` đã tách rõ ở trên).

## Không đo được
- **Nội dung các comment GitHub dẫn ở §1–§3** (#1683 comment `7670309225`, #1695 comment `7869205992`, nội dung `stdout` 3543 byte / `response` 2937 ký tự của run `e83564b0`, và số liệu phiên chat Q1–Q12): chỉ đọc bản sao cục bộ, không gọi dịch vụ mạng theo quy tắc review. (Xác nhận được commit merge `6bf7c6e49` trong lịch sử cục bộ của `cay-kho` đúng là merge #1774 có miễn K4.)
- **Trạng thái lease sống trên remote GitHub (`ops/lease_publish.py ai-dang-giu`):** không chạy được vì không gọi mạng; chỉ xác nhận được từ lịch sử cục bộ của `cay-kho` rằng #1788 (`c9f5168da`) và #1796 (`9b76f8684`) đã merge vào `origin/master` nền `9b76f86`, và tag lưu trữ `wp1796-g1-lease` chứa lease `wp1796-r1-g1-claude`.
- **Hành vi Windows của symlink treo (`B1`), phân loại `khong_hop_le` (`B3`), reparse point/junction và đường mở tệp không theo symlink:** môi trường review là Linux, chỉ đo được ở lượt Windows M3 (`G2`).
- **Kích thước diff thật (`git diff --numstat`) và kết quả chạy bộ test/đột biến trên bản vá (`G1`, `G2`):** đây là review đặc tả (chưa có mã).

---

## Phụ lục: bản ghi `verdict_lop.v1` (ADR-0069 Q5)

Bản ghi khớp nguyên văn tệp `out/dac_ta-1.json` (đã tự kiểm qua `packet_loop.py kiem-verdict`):

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "K4-VERDICT-CO-BAM",
  "loai": "dac_ta",
  "luot": 1,
  "doi_tuong": "c73f4a1b8a87985019f71b3e16f7dcbb17f15f662888055661100e4754f5ccf3",
  "luc": "2026-12-19T15:21:23Z",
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
      "muc": "P1"
    },
    {
      "id": "S03",
      "class_slug": "k4-k5-va-mien-cong-che-nhau",
      "muc": "P1"
    },
    {
      "id": "S04",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P1"
    },
    {
      "id": "S05",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S06",
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "muc": "P2"
    },
    {
      "id": "S07",
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "muc": "P2"
    },
    {
      "id": "S08",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P2"
    },
    {
      "id": "S09",
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "muc": "P3"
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
      "finding_ids": [
        "S03"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "tieu-chi-va-dot-bien-khong-do-hoac-bat-tu",
      "finding_ids": [
        "S04",
        "S05",
        "S06"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    },
    {
      "class_slug": "sai-luat-luat-dung-va-ma-e",
      "finding_ids": [
        "S07"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "sai-so-lieu-tham-chieu-va-phan-loai-nen",
      "finding_ids": [
        "S08",
        "S09"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    }
  ],
  "doi_chieu": []
}
```

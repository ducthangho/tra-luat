# Báo cáo Review mã độc lập — `wp1890` (`ma-2`, revision 2, generation 1)

- **Kết luận (`ket_luan`):** **`approve`** (**`0`** finding `P0–P3` còn mở; cả **`2/2`** lớp từ `ma-1` đã đóng thật; **`3/3`** finding `ma-1` được xác nhận **`ĐÃ VÁ THẬT`** bằng phản chứng chạy được và meta-mutant độc lập)
- **Thời điểm UTC (`luc`):** `2026-12-24T16:31:55Z`
- **Packet / Mission:** `wp1890` (`revision: 2`, `generation: 1`, `review_class: sensitive`, `windows: required`, Issue `#1890`, PR `#1892`, Pha `B2a-1` của Mission `#1814` — Stable Slice 1)
- **Định danh Reviewer:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `model_served / effort_served`: `KHONG_DO_DUOC` (không có nguồn đo máy xác thực model ID/effort phục vụ từ máy chủ; tuân thủ `ADR-0065`)
  - `independent_from_executor_session`: `true` (Executor là `claude`, phiên review lượt 2 mới độc lập, chỉ-đọc `C:\Users\ThangHD\tl-work\wp1890-review`; mọi script kiểm chứng/phản chứng đặt tại `C:\Users\ThangHD\tl-work\wp1890-bundle-m2\`)
  - **Giới hạn snapshot theo §8.2:** `git -C C:\Users\ThangHD\tl-work\wp1890-review status --porcelain --ignored` rỗng đầu và cuối phiên chứng minh không có delta quan sát được ở hai mốc; không chứng minh lịch sử chưa từng ghi rồi hoàn nguyên. Chạy trong Windows sandbox + `PYTHONDONTWRITEBYTECODE=1` + `"C:\Program Files\Python312\python.exe" -B`.

---

## 1. Xác minh Preflight, Toàn vẹn Git, Bất biến `H1 -> H2`, Trần `ADR-0053` và Phân loại Windows (M3)

Nguồn đo trực tiếp: `C:\Users\ThangHD\tl-work\wp1890-bundle-m2\kiem_chung_m2.py` (phần 1).

| Hạng mục | Giá trị đo thực tế | Kết quả |
|---|---|---|
| Repo chỉ-đọc | `C:\Users\ThangHD\tl-work\wp1890-review` (`agent/wp1890-r2-g1-claude`), `status --porcelain --ignored` rỗng (`0` dòng) | ĐẠT |
| Exact `HEAD` (`H2`) | `d12f4c867dd530697a781668816d1df458f72dc5` (parent duy nhất `H1 = f61d9dfbfdad38fd9792fbb8ae1cddfe5aabf767`, grandparent `base_sha = 45e4593340b38c88d25b2e500ea8262738d40778`) | ĐẠT |
| Exact `HEAD^{tree}` (`T2`) | `54d07bf7ca5654e4b40b1d3d016121eb442293f8` | ĐẠT |
| Quan hệ tổ tiên `B0 -> base -> H1 -> H2` | `git merge-base --is-ancestor` trả `rc=0` cho cả 3 chặng (`B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0`) | ĐẠT |
| Đặc tả đóng băng `wp1890-r2.md` | `sha256 = ebbdc396d71fb938d3d8a278c2a191eaca6ba118f72360c8df2420e37f4e8c1d` (khớp byte-for-byte với `prompt.snapshot`) | ĐẠT |
| Đối chiếu `diff_base_to_h2.patch` & `diff_h1_to_h2.patch` | Khớp byte-for-byte với `git diff`: `diff_base_to_h2.patch` (`27910` byte), `diff_h1_to_h2.patch` (`7965` byte) | ĐẠT |
| Write set & trần `ADR-0053` | Đúng `3` tệp mới (`A`), `382 / 450` dòng thêm (`16` + `17` + `349`, `0` dòng xóa, `<= 6` tệp). Delta `H1..H2`: duy nhất `M ops/tool_manager/test_khoa_thuc_te.py` (`+28 -8`, tăng ròng `+20` dòng) | ĐẠT |
| Bất biến byte 2 tệp JSON so với `H1` | `khoa_cong_cu.json`: `H1 == H2 == disk` (`3103` byte, `16` dòng, `sha256 = e9bad9425e8014b8c4e9a251e89b72d63ea947c1f84dd9bec884fd77fb3f1bbb`); `theo_doi_nguon.json`: `H1 == H2 == disk` (`1115` byte, `17` dòng, `sha256 = f6e56dfc8ec07a6c812a886a5766881f825151faf117337dfaac4172f9292230`) | ĐẠT |
| Tệp `test_khoa_thuc_te.py` tại `H2` | `H2 == disk` (`22679` byte, `349` dòng, `sha256 = 65190a322c1efa37c13302d6814795d2d793ccc5a61d79f2ac5b085f947a6d48`), `0` import trần, `0` lời gọi đồng hồ tường (`datetime.now`/`utcnow`/`time.time`) | ĐẠT |
| Vệ sinh byte & `git diff --check` | Cả 3 tệp: `0` BOM, `0` CRLF, kết thúc đúng `1` LF (`\n`), `0` trailing whitespace, `0` tab; `git diff --check base..H2` `rc=0` (`0` dòng) | ĐẠT |
| Phân loại Windows (`ADR-0060` M3) | Dừng ở **bước 2 → `required`** (đặc tả khai `windows: required` VÀ `ops/tool_manager/test_khoa_thuc_te.py` chứa `subprocess`, `pathlib`, `encoding=`) | CHỐT `required` |
| `full_mutant_audit` (`ADR-0060` M9) | Diff chạm `ops/**/*.py` (`ops/tool_manager/test_khoa_thuc_te.py`) → **bắt buộc** | CHỐT bắt buộc |

---

## 2. Kết quả chạy kiểm thử độc lập trên `HEAD = d12f4c867dd530697a781668816d1df458f72dc5`

Môi trường đo: Windows native (`win32`), `"C:\Program Files\Python312\python.exe"` (`Python 3.12.10`), `PYTHONDONTWRITEBYTECODE=1`, cờ `-B`, chạy trực tiếp từ gốc kho `C:\Users\ThangHD\tl-work\wp1890-review`.

| Phép đo | Lệnh | Mã thoát | Trạng thái | Bằng chứng dương / chi tiết |
|---|---|---:|---|---|
| `unittest` chế độ 1 (`filepath`) | `python -B -m unittest ops/tool_manager/test_khoa_thuc_te.py -v` | `0` | `passed` | `Ran 11 tests in 25.161s` — `OK` (`0` failed, `0` errors, `0` skipped); `len(bang_dot_bien()) == 60` đột biến nguyên tử (tăng `+9` so với `51` ở `H1`), toàn bộ chết đúng đích bằng `ChotDo` |
| `unittest` chế độ 2 (`dotted`) | `python -B -m unittest ops.tool_manager.test_khoa_thuc_te -v` | `0` | `passed` | `Ran 11 tests in 27.923s` — `OK` (`0` failed, `0` errors, `0` skipped) |
| `unittest` chế độ 3 (`discover -p`) | `python -B -m unittest discover -s ops/tool_manager -p test_khoa_thuc_te.py -v` | `0` | `passed` | `Ran 11 tests in 29.874s` — `OK` (`0` failed, `0` errors, `0` skipped) |
| `unittest` chế độ 4 (`discover -s ops/tool_manager`, kèm hồi quy `test_doi_chieu.py` & `test_danh_muc_khoa.py`) | `python -B -m unittest discover -s ops/tool_manager -v` | `0` | `passed` | `Ran 49 tests in 146.226s` — `OK` (`test_danh_muc_khoa`: 18, `test_doi_chieu`: 20, `test_khoa_thuc_te`: 11; tổng `138` đột biến A4 = `60 + 50 + 28`; `0` failed, `0` errors, `0` skipped) |
| CLI thật `danh_muc_khoa.py` tại `t0` / `+604800s` / `+604801s` | `python -B ops/tool_manager/danh_muc_khoa.py --catalog ops/cong_cu.yaml --lock ops/tool_manager/khoa_cong_cu.json --watch ops/tool_manager/theo_doi_nguon.json --now-utc <ts>` | `0` / `0` / `3` | `passed` | `t0` (`2026-12-24T08:37:00Z`) & `+604800s` (`2026-12-31T08:37:00Z`): `rc=0`, `stderr=0`, `0` CR, `watch_file_stale=False`, `11` hàng (`1 ok`, `3 update_available`, `7 unpinned_explained`); `+604801s` (`2026-12-31T08:37:01Z`): `rc=3`, `watch_file_stale=True`, `11 stale` |
| Độc lập thứ tự nạp module & gọi trực tiếp | `kiem_chung_m2.py 3` (`3` hoán vị thứ tự nạp `test_khoa_thuc_te` / `test_doi_chieu` / `test_danh_muc_khoa` + gọi trực tiếp `A2('test_cach_ly').test_cach_ly()`) | `0` | `passed` | Cả 3 hoán vị nạp đạt `Ran 46 tests` `OK` (`rc=0`); gọi trực tiếp khi `VET_CHAY is None` in `DIRECT_OK` (`rc=0`) — xác nhận `setUpModule()` không sinh báo giả khi thứ tự `os.listdir` thay đổi |
| Bộ phản chứng đối chiếu `f01`–`f03` & meta-mutant | `kiem_chung_m2.py 3` + `kiem_chi_tiet_m2.py` (chạy trên bản sao trong `TemporaryDirectory`) | `0` | `passed` | `100%` phản chứng mục tiêu (`12` ca `f01` + `3` ca lẻ `A2.test_cach_ly`, `11` ca `f02`, `13` ca `f03`/`MAU_MENH_DE`, `5` meta-mutant trọng yếu) đạt đúng kỳ vọng (`ChotDo`, `0 ERROR`, `0 skipped`), đối chứng dương `benign_extra_env` xanh (`rc=0`, `0` báo giả) |
| Bare Ruff lint (`--select F,W ops/tool_manager/`) | `python -B -m ruff check --no-cache --select F,W ops/tool_manager/` | `1` | **`not_measured`** | `No module named ruff` và `shutil.which('ruff') == None` trên máy Windows hiện tại (kiểm tĩnh phụ bằng `ast` + quét byte sạch — **không** thay thế bare Ruff lint) |
| Kiểm thử trên Linux (`Ubuntu 24.04`) & `ASUS` (`Python 3.13`) | — | — | `not_run` | Ngoài phạm vi phiên review cục bộ trên máy Windows này; đo tại CI Linux / máy đích theo đặc tả |

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`doi_chieu` — bắt buộc theo `PROTOCOL_DA_PHIEN.md` §8 & `ADR-0068`)

Mọi bằng chứng dưới đây đều do Reviewer tự thực thi trên bản sao cách ly của `HEAD = d12f4c867dd530697a781668816d1df458f72dc5` bằng `C:\Users\ThangHD\tl-work\wp1890-bundle-m2\kiem_chung_m2.py` và `C:\Users\ThangHD\tl-work\wp1890-bundle-m2\kiem_chi_tiet_m2.py` (ngoài repo chỉ-đọc).

### 3.1 `wp1890-r2-m1-f01` (`ngoai-le-chotdo-va-rang-dot-bien-a2-a4-chua-khep`, P2) → **`ĐÃ VÁ THẬT`**

- **Thay đổi trong `H2` (`ops/tool_manager/test_khoa_thuc_te.py`):**
  - `vet_nap()` (L28) chuyển sang chụp `{t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}` (so cả khóa lẫn định danh đối tượng module, đồng bộ với `test_danh_muc_khoa.py:54`).
  - Bổ sung `VET_CHAY = None` và `setUpModule()` (L38–42) để chụp trạng thái sau khi `unittest discover` nạp xong các tệp test và **trước khi `A1` chạy**.
  - `A2.test_cach_ly()` (L214) kiểm `self.assertEqual(vet_nap(), VET_CHAY or VET_SAU)` song song với `VET_SAU == VET_DAU`, kiểm delta quanh `chay_trong(...)`, và kiểm vắng `"danh_muc_khoa"`, `"doi_chieu"`.
  - `bang_dot_bien()` (L271, L312–317) mở rộng nhóm `14` thêm 4 đột biến có răng thật: `14 spec`, `14 setdefault`, `14 cong_cu`, `14 trao`.
- **Bằng chứng phản chứng tự đo:**
  - Chạy trọn `A1 + A2 + A3`:
    * `sys.modules[spec.name] = mod` (`danh_muc_khoa.py`): `rc=1`, `fails=['cach_ly', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `sys.modules.setdefault('doi_chieu_leaked', mod)` (`danh_muc_khoa.py`): `rc=1`, `fails=['cach_ly', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `sys.modules['test_doi_chieu'] = mod` (`danh_muc_khoa.py`): `rc=1`, `fails=['cach_ly', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `sys.modules['cong_cu'] = mod` và `sys.modules[spec.name] = mod` (`doi_chieu.py`): cả hai `rc=1`, `fails=['cach_ly', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * Rò `sys.path` 1 lần (`if 'tl-x' not in sys.path: ...`) và tráo `sys.modules['yaml']` 1 lần: cả hai `rc=1`, `fails=['cach_ly', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
  - Chạy trọn bộ gồm cả `A4` (`discover -p test_khoa_thuc_te.py`): `spec.name`, `setdefault('doi_chieu_leaked')`, `test_doi_chieu`, `doi_chieu->cong_cu` đều chết sạch với `rc=1`, `fails=['cach_ly', 'dot_bien', 'khong_goi_ngoai']`, `errs=[]`, `chot=3` (`0 ERROR`).
  - Chạy chế độ 4 (`discover -s ops/tool_manager`) với rò `sys.modules['test_doi_chieu'] = mod`: `rc=1`, `chot=20`, `errs=[]` (bắt được cả ở `test_khoa_thuc_te.A2.test_cach_ly` nhờ so định danh đối tượng `{t: m}`).
  - Chạy lẻ duy nhất `A2.test_cach_ly` (không chạy `A1` trước) trên 3 đột biến `spec.name`, `setdefault`, `cong_cu`: cả 3 `rc=1`, `FAIL: test_cach_ly`.
  - **Meta-mutant kiểm răng `A4`:**
    * Xóa dòng `self.assertEqual(vet_nap(), VET_CHAY or VET_SAU)` (L214) → `A4` chết ngay: `rc=1`, `FAIL: test_dot_bien ... [14 setdefault]`.
    * Hạ `vet_nap()` từ `{t: m}` về tập tên `{t}` → `A4` chết ngay: `rc=1`, `FAIL: test_dot_bien ... [14 trao]`.
  - **Kiểm không báo giả:** cả 4 chế độ `unittest` đạt `rc=0`, `3/3` hoán vị thứ tự import module (`test_khoa_thuc_te` đứng đầu / giữa / cuối) đạt `46/46` (`rc=0`), và gọi trực tiếp `A2('test_cach_ly').test_cach_ly()` khi `VET_CHAY is None` đạt `rc=0`.

### 3.2 `wp1890-r2-m1-f02` (`kiem-yaml-al-ver-mau-thuan-kieu-va-ho-fail-open`, P2) → **`ĐÃ VÁ THẬT`**

- **Thay đổi trong `H2` (`ops/tool_manager/test_khoa_thuc_te.py`):**
  - `A2.test_ban_ke()` (L175–180) kiểm `isinstance(moi_truong, dict) and all(isinstance(k, str) for k in moi_truong)`, khẳng định `[k for k in moi_truong if k.upper() == "AL_VER"] == ["AL_VER"]`, rồi mới đọc `v = moi_truong["AL_VER"]` và kiểm `type(v) is str and v == pin_al(khoa)`.
  - `bang_dot_bien()` (L289–290) thêm 3 đột biến nhóm `10b`: `10b hai khoa`, `10b chu thuong`, `10b khoa so`.
- **Bằng chứng phản chứng tự đo:**
  - Chạy trọn `A1 + A2 + A3` trên 11 đột biến của `ops/cong_cu.yaml` (`actionlint.cai.moi_truong`):
    * `{AL_VER: "1.7.7", al_ver: "1.7.12"}` (va chạm ghi đè trên Windows): `rc=1`, `fails=['ban_ke', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `{AL_VER: "1.7.7", al_ver: "1.7.7"}` (trùng khóa sau gấp hoa/thường): `rc=1`, `fails=['ban_ke', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `{al_ver: "1.7.7"}` (chỉ có chữ thường, gãy Linux): `rc=1`, `fails=['ban_ke', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * `{AL_VER: "1.7.7", 1: "bad"}` (khóa không phải `str`): `rc=1`, `fails=['ban_ke', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
    * Các biến thể biên `{}` / `{AL_VER: 1.7}` / `{AL_VER: true}` / `{AL_VER: null}` / `"bad"` / `[]` / `null`: toàn bộ `7/7` chết `rc=1`, `fails=['ban_ke', 'khong_goi_ngoai']`, `errs=[]`, `chot=2`.
  - **Đối chứng dương (không báo giả):** `{AL_VER: "1.7.7", FOO: "bar"}` (có thêm biến môi trường hợp lệ khác) trả `rc=0`, `0` failure.
  - **Meta-mutant kiểm răng `A4`:** hoàn nguyên L175–179 về `v = moi_truong.get("AL_VER") if isinstance(moi_truong, dict) else None` (bản `H1`) → `A4` chết ngay: `rc=1`, `FAIL: test_dot_bien ... [10b hai khoa]` và `[10b khoa so]`.

### 3.3 `wp1890-r2-m1-f03` (`ngoai-le-chotdo-va-rang-dot-bien-a2-a4-chua-khep`, P3) → **`ĐÃ VÁ THẬT`**

- **Thay đổi trong `H2` (`ops/tool_manager/test_khoa_thuc_te.py`):**
  - `moc_chup()` (L122–123) bọc riêng `(luc + timedelta(seconds=giay)).strftime("%Y-%m-%dT%H:%M:%SZ")` bằng `except OverflowError as e: raise ChotDo(...) from None` (giữ nguyên ranh giới `(yaml.YAMLError, ValueError, OSError)` của `giai_ma()`).
  - `bang_dot_bien()` (L282–283) bổ sung đột biến `"7 tran bien"` đặt gốc `checked_at_utc = "9999-12-31T00:00:00Z"`.
  - Đồng thời xử lý luôn quan sát không chặn từ `ma-1`: siết `MAU_MENH_DE` (L24) từ `\s*` sang `[ \t]*` và bổ sung đột biến `"12g trang"` (L305, `\N{IDEOGRAPHIC SPACE}`).
- **Bằng chứng phản chứng tự đo:**
  - `checked_at_utc = "9999-12-31T00:00:00Z"` ở gốc `theo_doi_nguon.json` (và ca đặt cả gốc lẫn toàn bộ `sources`, cùng ca sát biên `"9999-12-25T00:00:00Z"`): cả 3 ca trả `rc=1`, `fails=['khong_goi_ngoai', 'qua_han', 'trong_han']`, **`errs=[]`**, `chot=3` (loại bỏ hoàn toàn 2 `ERROR: OverflowError` ở `H1`).
  - Biên thấp `"0001-01-01T00:00:00Z"` trên Windows Python 3.12: `f03_root_0001` (`rc=1`, `fails=['qua_han', 'trong_han']`, `errs=[]`, `chot=2`) và `f03_all_0001` (`rc=0`, `errs=[]`) — không ném `ValueError`/`OverflowError`.
  - Meta-mutant xóa `except OverflowError` → `A4` chết ngay: `rc=1`, `FAIL: test_dot_bien ... [7 tran bien]`.
  - Siết `[ \t]*` trong `MAU_MENH_DE`:
    * 4 khoảng trắng ngoài ASCII/dọc (`\u3000`, `\u00a0`, `\x0b`, `\x0c`) trên `PyYAML>=<ws>6.0` đều chết `rc=1`, `fails=['khong_goi_ngoai', 'tap_khoa', 'yeu_cau']`, `errs=[]`, `chot=3`.
    * Trên gói được ghim ở `requirements.txt` (`pypdf==<ws>7.4.2`): `\u3000` và `\u00a0` bị `yeu_cau` chặn (`fails=['khong_goi_ngoai', 'tap_khoa', 'trong_han', 'yeu_cau']`, `errs=[]`, `chot=4`), còn khoảng trắng ASCII `' '` và tab `'\t'` được `yeu_cau` chấp nhận đúng PEP 508 (chỉ `trong_han` đỏ vì đổi phân bố `KY_VONG`, giống `12h dat`).
    * Meta-mutant đổi `[ \t]*` về `\s*` → `A4` chết ngay: `rc=1`, `FAIL: test_dot_bien ... [12g trang]`.

---

## 4. Quét lỗi mới & hồi quy trên `H2`

- Đã đọc và kiểm tra toàn bộ diff `H1 -> H2` (`+28 -8` dòng trên `ops/tool_manager/test_khoa_thuc_te.py`) cùng toàn bộ 349 dòng hiện hành.
- **Số finding mới (`P0–P3`):** **`0`**.
- **Ghi chú kỹ thuật (không phải finding):** trong `A2.test_cach_ly()`, dòng `self.assertEqual(vet_nap(), truoc)` (L213) nay được bao phủ bởi `self.assertEqual(vet_nap(), VET_CHAY or VET_SAU)` (L214) trong chạy trọn bộ (nên xóa riêng L213 vẫn qua A4, còn xóa L214 bị `14 setdefault` giết ngay). Lời gọi `chay_trong(moc_chup(), nap("danh_muc_khoa"))` ngay trên L213 vẫn cần thiết cho trường hợp chạy lẻ `A2.test_cach_ly` khi `A1` không chạy trước (đã xác nhận bằng 3 ca `solo_*` ở mục 3.1), và giữ L213 làm phòng vệ theo lớp không sinh báo giả hay bỏ lọt lỗi nào.

---

## 5. Bảng lớp (`bang_lop` — `ADR-0068` & `ADR-0069`)

- **Số lớp mở ở lượt `ma-2`:** **`0`** (cả **`2/2`** lớp mở ở `ma-1` đã đóng thật).
- **Số biểu hiện (finding) mở ở lượt `ma-2`:** **`0`** (`0` P0, `0` P1, `0` P2, `0` P3).
- **Hai lớp kế thừa `ADR-0069` (`hinh_dang_ke_thua`, mang sẵn 2 lần từ `#1882`):** `bo-tach-pip-fail-open-duong-dan-va-cu-phap` và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` — **`0`** xuất hiện ở cả `ma-1` và `ma-2` (ngoài phạm vi `B2a-1`).
- **Tình trạng đếm lớp `ADR-0069` Q4:** cả hai lớp dưới đây dừng ở `2` lần xuất hiện (`dac_ta-1` + `ma-1`), **`0`** tái diễn ở `ma-2`, đóng sạch trước ngưỡng lần 3.

| `class_slug` | `finding_ids` mở (`ma-2`) | Trạng thái | Mức cao nhất còn mở | Lịch sử lượt / SHA | Cách vá chung đã xác minh | Phép kiểm đóng lớp đã chạy |
|---|---|---|---|---|---|---|
| `ngoai-le-chotdo-va-rang-dot-bien-a2-a4-chua-khep` | `[]` *(đóng `wp1890-r2-m1-f01`, `wp1890-r2-m1-f03`)* | **`dong`** | `null` | `dac_ta-1` (`526e67e3`) → `ma-1` (`f61d9dfbfdad38fd9792fbb8ae1cddfe5aabf767`) → `ma-2` (`d12f4c867dd530697a781668816d1df458f72dc5`) | `vet_nap()` chụp `{t: m}` + `setUpModule()` chụp `VET_CHAY` + `A2.test_cach_ly` so `VET_CHAY or VET_SAU` + A4 `#14` (`spec`/`setdefault`/`cong_cu`/`trao`); `moc_chup()` đổi `OverflowError` thành `ChotDo` + A4 `7 tran bien`; `MAU_MENH_DE` siết `[ \t]*` + A4 `12g trang`. | 4/4 chế độ `unittest` xanh (`11/11` × 3, `49/49` discover all, `60` A4 mutants); 12/12 đột biến rò + 3/3 chạy lẻ `test_cach_ly` + 3/3 tràn biên năm `9999` + 4/4 khoảng trắng ngoài ASCII đều chết bằng `ChotDo` (`0 ERROR`); 4/4 meta-mutant liên quan bị A4 giết đích danh (`14 setdefault`, `14 trao`, `7 tran bien`, `12g trang`). |
| `kiem-yaml-al-ver-mau-thuan-kieu-va-ho-fail-open` | `[]` *(đóng `wp1890-r2-m1-f02`)* | **`dong`** | `null` | `dac_ta-1` (`526e67e3`) → `ma-1` (`f61d9dfbfdad38fd9792fbb8ae1cddfe5aabf767`) → `ma-2` (`d12f4c867dd530697a781668816d1df458f72dc5`) | Siết `A2.test_ban_ke()` kiểm `moi_truong` là `dict` khóa `str`, đúng duy nhất khóa `["AL_VER"]` theo `.upper()`, và `type(v) is str and v == pin_al(khoa)`, khóa thêm A4 `10b hai khoa`/`chu thuong`/`khoa so`. | 11/11 đột biến `actionlint.cai.moi_truong` chết đúng `ban_ke` + `khong_goi_ngoai` bằng `ChotDo` (`0 ERROR`); đối chứng dương `{AL_VER: "1.7.7", FOO: "bar"}` xanh `rc=0`; meta-mutant hoàn nguyên về `H1` bị A4 giết ở `10b hai khoa` và `10b khoa so`. |

---

## 6. Phần chưa đo được (`chua_do_duoc`)

1. **Bare Ruff lint (`python -B -m ruff check --select F,W ops/tool_manager/`):** `not_measured` trên máy Windows hiện tại do `ruff` chưa được cài (`No module named ruff`, `shutil.which('ruff') == None`).
2. **Đa nền tảng ngoài máy hiện tại:** chưa chạy trên Linux (`Ubuntu 24.04`) và `ASUS` (`Python 3.13`) — ghi nhận là `not_run` trong phiên review cục bộ này.
3. **Danh tính model/effort phục vụ (`ADR-0065`):** `KHONG_DO_DUOC` do giao diện không cấp biên nhận đo máy cho model ID/effort phục vụ.
4. **Giới hạn snapshot read-only (§8.2):** `git status --porcelain --ignored` rỗng chỉ xác nhận không có khác biệt giữa đầu và cuối phiên review.

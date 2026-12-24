# Báo cáo Review Mã Độc Lập — `wp1872` (`ma-1`, revision 2, generation 1)

- **Packet:** `wp1872` (`revision: 2`, `generation: 1`, `review_class: sensitive`, `windows: required`, Issue `#1872`, PR `#1877`, Pha B1 của Mission `#1814`)
- **Kho đích (chỉ-đọc):** `C:\Users\ThangHD\tl-work\wp1872-review`
- **Nhánh:** `agent/wp1872-r2-g1-claude`
- **Exact `HEAD` (`H_B1`):** `d5719f652790a0c829d189825bc68b55e219632d`
- **Exact `HEAD^{tree}` (`T_B1`):** `75d45ea66adab95bfd26daa66ee6c9f95218f36d`
- **Base SHA (`parent`):** `f3dd70f8bd308466df603ced47b087ba469248cd` (`tree: 5390117d37408e6e62a03c952ca6fd4a47dbfcdc`; `B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0` là tổ tiên của `base_sha`, `base_sha` là tổ tiên của `H_B1`, EOL base `1880346d2be3c0be9a93de7624ee108d99b6c88c` là tổ tiên của `H_B1`)
- **Đặc tả đóng băng:** `C:\Users\ThangHD\tl-work\wp1872-bundle-m1\wp1872-r2.md` (`sha256: 472f9cf95eeef37141f6977dd5e87c72423fcc9c5eeea2029079dffa763fa31e`)
- **Danh tính Reviewer thực tế:** `provider: google_antigravity`, `model_family: gemini` (họ Gemini mức suy luận mở rộng), `execution_surface: antigravity`, `transport: machine/local`
- **Môi trường đo thực tế:** Windows (`MSC v.1943 64 bit (AMD64)`), `"C:\Program Files\Python312\python.exe" -B` (`Python 3.12.10`), `PYTHONDONTWRITEBYTECODE=1`, chạy ngoại tuyến trong sandbox chuẩn (không gọi mạng LIVE, không ghi vào checkout chỉ-đọc)
- **Thời điểm UTC:** `2026-12-24T06:20:00Z`
- **Kết luận lượt `ma-1`:** **`changes_requested`** (0 `P0`, 0 `P1`, **1 `P2`** mở, **1 `P3`** mở; mã nguồn sản phẩm `ops/tool_manager/danh_muc_khoa.py` đạt toàn bộ hợp đồng `F01–F06` và `§1–§4`, cả 2 finding đều nằm ở tệp test `ops/tool_manager/test_danh_muc_khoa.py`)

---

## 1. Phân loại Windows theo `ADR-0060` M3 (đúng thứ tự)

1. Không phải PR thuộc làn lưu trữ M8 → bước 1 không khớp.
2. Diff chạm các tệp mã `*.py` có chứa `subprocess`, `encoding=`, `pathlib`, `os.name` (gián tiếp qua `doi_chieu`/`cong_cu` và trực tiếp `subprocess`, `encoding=`, `pathlib` trong `ops/tool_manager/*.py`), đồng thời đặc tả đóng băng `wp1872-r2.md` khai tường minh `windows: required` → **dừng ở bước 2: `windows: required`**.

*Phạm vi đo nền tảng ở lượt này:* đã đo trực tiếp trên Windows với `Python 3.12.10` (`passed` bộ `A1–A4` và 39/39 phép phản chứng CLI). Nền Linux (`Ubuntu 24.04`) và Windows `ASUS` (`Python 3.13`) là **`not_measured`** trong phiên này.

---

## 2. Preflight, toàn vẹn Git, trần `ADR-0053` và EOL

| Hạng mục | Lệnh / phép đo | Kết quả (`rc` & bằng chứng dương) | Trạng thái |
|---|---|---|---|
| Exact `HEAD` / `tree` / nhánh | `git -C C:\Users\ThangHD\tl-work\wp1872-review rev-parse HEAD HEAD^{tree} --abbrev-ref HEAD` | `rc=0`; `d5719f652790a0c829d189825bc68b55e219632d`, `75d45ea66adab95bfd26daa66ee6c9f95218f36d`, `agent/wp1872-r2-g1-claude` | `passed` |
| Tổ tiên `B0 ≼ base_sha ≼ H_B1` và EOL base | `git merge-base --is-ancestor` cho 3 cặp | `rc=0` cả 3 cặp; `parent(H_B1) == base_sha`; thông điệp commit không chứa marker bỏ qua CI | `passed` |
| Khớp nguyên byte gói diff | So `git diff base_sha..H_B1` với `diff_base_to_hb1.patch` | Khớp nguyên byte (`32302 == 32302`) | `passed` |
| SHA-256 đặc tả đóng băng | `hashlib.sha256` trên `wp1872-r2.md` | `472f9cf95eeef37141f6977dd5e87c72423fcc9c5eeea2029079dffa763fa31e` | `passed` |
| Write set & trần `ADR-0053` | `git diff --numstat base_sha..H_B1` | Đúng 2 tệp mới cô lập: `ops/tool_manager/danh_muc_khoa.py` (`135` dòng) + `ops/tool_manager/test_danh_muc_khoa.py` (`300` dòng) = **`435 / 450` dòng** (dư `15` dòng) | `passed` |
| Định dạng CRLF / BOM / whitespace | Đọc byte thô + `git diff --check` + `python -B .githooks/eol_policy.py --all --json` | `0` CRLF, `0` BOM ở cả 2 tệp; `git diff --check` `rc=0`; `eol_policy.py` `rc=0` (`ok: true`, `checked: 19250`, `violations: []`) | `passed` |
| Phụ thuộc gói | Quét `import` tĩnh trên cả 2 tệp | Chỉ stdlib + `PyYAML` (`yaml`); không thêm gói ngoài | `passed` |
| `ruff check --select F,W` | `python -B -m ruff` / `where.exe ruff` / tìm nhị phân trên máy | Không cài `ruff` trong môi trường sandbox này (`No module named ruff`, `ruff: None`) | `not_measured` |
| Soát AST/khoảng trắng tĩnh thay thế (không thay bare `ruff`) | Quét `ast.parse` + W191/W291/W292/W293/W391 + F401/F541/F601 | `AST_OK`, `0` lỗi W191/W291/W292/W293/W391/F401/F541/F601 ở cả 2 tệp | `passed` (bổ trợ) |
| Độ sạch checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1872-review status --porcelain --ignored` | Rỗng (`0` dòng trước và sau mọi phép thử) | `passed` |

---

## 3. Kết quả thực thi độc lập bộ test `A1–A4` và hồi quy Pha A

1. **Bộ nghiệm thu `A1–A4` theo lệnh đặc tả:**
   - Lệnh: `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s ops/tool_manager -p test_danh_muc_khoa.py -v` (chạy tại gốc kho `C:\Users\ThangHD\tl-work\wp1872-review` với `PYTHONDONTWRITEBYTECODE=1`)
   - Kết quả: `rc=0`, **`Ran 18 tests in 61.171s — OK`**, `passed=18`, `failed=0`, `skipped=0`, `errors=0`.
   - `A4.test_dot_bien`: nền xanh (`0` lỗi) và **`46/46` (`100%`)** đột biến trong `DOT_BIEN` bị giết bằng tín hiệu `ChotDo` riêng (`rc=1`, `0 ERROR`, `0 skipped`, đúng tập ca đích).
2. **Hồi quy bộ `A1–A3` Pha A (`test_doi_chieu.py`):**
   - Lệnh: `"C:\Program Files\Python312\python.exe" -B -m unittest test_doi_chieu.A1 test_doi_chieu.A2 test_doi_chieu.A3` (tại `ops/tool_manager`)
   - Kết quả: `rc=0`, **`Ran 19 tests in 4.869s — OK`**, `0 skipped`.
3. **Kịch bản phản chứng CLI độc lập ngoài kho (`C:\Users\ThangHD\tl-work\wp1872-bundle-m1\verify_ma1.py`):**
   - Kết quả: `rc=0`, **`39/39` phép kiểm phản chứng trên `ops/tool_manager/danh_muc_khoa.py` đều đạt** (0 lỗi):
     - **F01/F03/F05:** nạp cách ly `doi_chieu.py` bằng `spec_from_file_location("_tl_doi_chieu_isolated", ...)`, hoạt động cả khi chạy từ `cwd` ngoài kho (`outside_cwd_rc=0`, `8` hàng trên `ops/cong_cu.yaml` thật); `dc._nap_cong_cu()` nằm ngoài vùng bắt lỗi; `dc._doc_ban_ke` bọc trong `warnings.catch_warnings()` + `warnings.simplefilter("ignore")` giữ `stderr == b""` cả với `[[x]` (`rc=3`) lẫn `([[a]])` (`rc=0`); `stdout` là UTF-8 + LF thẳng vào `sys.stdout.buffer` kể cả dưới `PYTHONIOENCODING=cp1252` + `PYTHONUTF8=0` và emoji `\U0001F600` (`0` CRLF).
     - **F02/F06:** tái dùng trực tiếp `doi_chieu._doc_anh`, `_cap_khong_trung`, `parse_constant=int`, `_kiem_mien_chuoi`, `_chuan`, `_chuoi_sach`; từ chối BOM, UTF-8 hỏng, surrogate đơn và cặp đảo `\uDE00\uD83D`, khóa YAML số nguyên `123`, `!!float nan`, anchor/alias/merge key `<<`, `NaN`/`Infinity`; chấp nhận cặp surrogate JSON hợp lệ `\uD83D\uDE00`.
     - **§1–§2:** `_doc_utc` chấp nhận ngày nhuận `2024-02-29T23:59:59Z`, từ chối trọn 15 biến thể lỗi (`0000-01-01`, `2026-02-29`, `2026-04-31`, tháng `00`, ngày `32`, `24:00:00`, `:60`, offset `+00:00`/`-00:00`, `.000Z`, chữ `t` thường, chữ số toàn rộng `\uff12`, khoảng trắng đầu/cuối); giữ bất biến `sources[i].checked_at_utc <= watch.checked_at_utc <= now_utc`; từ chối chu trình `transitive_of` độ dài 1, 2, 3, 4, chu trình tách rời và chu trình Unicode `\u0390 -> \u0399\u0308\u0301`, chấp nhận DAG kim cương `e -> d -> b -> a`, `c -> a` và giữ nguyên chuỗi thô `"B"` ở `rows[].transitive_of`.
     - **§3–§4:** kiểm chặt ưu tiên 1–6 và mã thoát `2 > 3 > 0`: `actionlint` chỉ có trong `watch` ra `unexplained` (`rc=2`); `actionlint` trong `catalog` có `ban_ghim: null` ra `policy_violation` (`rc=2`); `actionlint` trong `catalog == "1.7.7"` vắng `lock` ra `unexplained` (`rc=2`); `"ActionLint"` khác hoa thường ra `policy_violation` và giữ tên hiển thị `"ActionLint"`; `actionlint` vắng `catalog` nhưng trong `lock` (`requirements.txt`, `pin: null`) ra `policy_violation`; thứ tự tên hiển thị `catalog > lock > watch` (`PyYAML`, `Ruff`, `OnlyWatch`); `unexplained` thắng `stale` khi có bản mới chưa giải trình dù `watch` quá hạn; `stale` thắng `update_available` khi đã giải trình nhưng `watch` quá hạn; `latest_released: null` lúc tươi cho `watch_stale: false`, `status: "stale"`, `rc=3`; `verified: false` + `evidence_ref` + `approved_version: null` hợp lệ ra `unpinned_explained` (`rc=0`); `verified: false` + `approved_version: "1"` ra `policy_violation` (`rc=2`); `watch.sources == []` kiểm đúng `watch_file_stale` tại mốc `604800`s vs `604801`s.
4. **Kiểm định tương tác CI (`ci.yml`, `ci_dang_ky_test.py`):**
   - Quét toàn bộ `.github`, `.claude`, `ops`, `scripts`: không có tệp nào ngoài 4 tệp trong `ops/tool_manager/` tham chiếu `tool_manager`, `test_doi_chieu`, hay `danh_muc_khoa`.
   - `ci.yml` và `ci_dang_ky_test.py` hiện không gọi `ops/tool_manager/test_*.py` (`ci_dang_ky_test.py` chỉ quét `*_test.py` ở mức đỉnh `ops/` và các thư mục `GOC`), khớp phạm vi đóng băng B1 của `wp1872-r2.md` ("Không sửa `.github/workflows/*.yml` trong B1").
5. **Kiểm định nhập từ gốc kho & đột biến đối nghịch bổ sung (`C:\Users\ThangHD\tl-work\wp1872-bundle-m1\verify_mutants_and_deep.py`):**
   - Phát hiện **2 lớp lỗi thật** trong `ops/tool_manager/test_danh_muc_khoa.py` (trình bày chi tiết ở §4 và §5).
   - Xác nhận dương tính cho `A2.test_noi_day` dòng 195: `KE + "x:\n  z: 1\n"` chạy đạt `rc=0`, nên các biến thể `!!float nan`, `<<`, `&n`, `\uD800` trong `x:` thực sự bị bắt bởi `_BoNapChat` / `_kiem_mien_chuoi`.
   - Trong 22 đột biến đối nghịch ngoài `DOT_BIEN`: 14 đột biến bị `A1–A3` giết; 4 đột biến là đột biến tương đương (`M1_drop_parse_constant` vì lược đồ đóng cấm mọi `float`; `M2_drop_iso_check` trên Python 3.12 vì `fromisoformat` đã từ chối `24:00:00`; `M11_drop_k_not_in_ke_in_can_giai_trinh` vì `chu == CHU and k not in ke` đã bị Quy tắc 1 chặn trước; `M15_doc_utc_allow_trailing_space_regex` vì `fromisoformat(s[:-1] + "+00:00")` vẫn từ chối mọi hậu tố sau `Z`); và **4 đột biến phi-tương-đương sống sót** (`M5`, `M6`, `M7`, `M22`, cộng điểm kiểm `M18` trên `sys.modules`) — ghi nhận vào lớp `do-phu-ca-bien-va-dot-bien-a1-a4`.

---

## 4. Bảng lớp (`ADR-0068` / `PROTOCOL §8.3`)

*Lượt 1 (`ma-1`): `doi_chieu = []`. Đếm riêng: **2 lớp mở** / **2 finding (biểu hiện gom theo lớp)**.*

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Nguồn lượt / SHA | Cách vá chung theo lớp | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `import-sibling-phu-thuoc-sys-path` | `wp1872-r2-m1-f01` | `mo` | `P2` | `ma-1` · `d5719f652790a0c829d189825bc68b55e219632d` | Thay `from test_doi_chieu import ...` ở `ops/tool_manager/test_danh_muc_khoa.py:11` bằng nạp theo vị trí tệp qua `importlib.util.spec_from_file_location` (`Path(__file__).resolve().with_name("test_doi_chieu.py")`, dùng chung helper với `nap()`), không phụ thuộc `sys.path` và không ghi tên trần `"test_doi_chieu"` vào `sys.modules`. | Chạy từ gốc kho đủ 3 lệnh: `python -B -m unittest ops/tool_manager/test_danh_muc_khoa.py`, `python -B -m unittest ops.tool_manager.test_danh_muc_khoa.A1`, và `python -B -m unittest discover -s ops/tool_manager -p test_danh_muc_khoa.py -v` đều `rc=0`, `0` skipped, `0` errors. |
| `do-phu-ca-bien-va-dot-bien-a1-a4` | `wp1872-r2-m1-f02` | `mo` | `P3` | `ma-1` · `d5719f652790a0c829d189825bc68b55e219632d` | Bổ sung ca biên trong `A1` của `ops/tool_manager/test_danh_muc_khoa.py` (không tăng quá vài dòng, giữ dưới trần `450`): (a) `actionlint` có `ban_ghim: null` trong `catalog` + `lock=[]` → `policy_violation`; (b) `actionlint` chỉ có trong `watch` → `unexplained`; (c) khác hoa/thường giữa tên `catalog` (`"PyYAML"`) và `lock` (`"pyyaml"`) xác nhận `rows[].key == "PyYAML"`; (d) khác hoa/thường ở chuỗi phiên bản `pin` để khóa so nguyên chuỗi. | 4 đột biến phi-tương-đương `M5`, `M6`, `M7`, `M22` trên `danh_muc_khoa.py` đều bị `A1–A3` giết (`rc=1` bằng `ChotDo`), đồng thời tổng dòng thêm giữ `<= 450`. |

---

## 5. Chi tiết từng Finding (kèm bằng chứng phản chứng chạy được)

### `wp1872-r2-m1-f01` — `import-sibling-phu-thuoc-sys-path` (`P2`)

- **Vị trí:** `ops/tool_manager/test_danh_muc_khoa.py:11`:
  ```python
  from test_doi_chieu import CHAN, CUOI, LOI, BiChan, ChotDo, bo_chan, ke, muc
  ```
- **Bản chất lỗi:** Tệp test dùng lệnh `import` trần tên module cùng thư mục (`test_doi_chieu`), nên chỉ chạy được khi `ops/tool_manager` có mặt trong `sys.path` (như khi gọi `unittest discover -s ops/tool_manager` không kèm `-t`, hoặc khi `cwd == ops/tool_manager`). Mọi lệnh gọi `unittest` chuẩn từ gốc kho theo đường dẫn tệp hoặc tên module phân cấp đều **nổ `ModuleNotFoundError` ngay lúc nạp** (`0` ca chạy). Đây là suy giảm khả năng chạy độc lập so với tệp chị em `ops/tool_manager/test_doi_chieu.py` của Pha A (`#1815 R3`) vốn chạy sạch ở mọi kiểu gọi từ gốc kho.
- **Bằng chứng phản chứng thực thi trên `d5719f652790a0c829d189825bc68b55e219632d`** (chạy từ gốc kho `C:\Users\ThangHD\tl-work\wp1872-review` qua `verify_mutants_and_deep.py`):
  1. `python -B -m unittest ops/tool_manager/test_danh_muc_khoa.py` → **`rc=1`**, `ERROR: test_danh_muc_khoa (unittest.loader._FailedTest.test_danh_muc_khoa)` → `ModuleNotFoundError: No module named 'test_doi_chieu'`.
  2. `python -B -m unittest ops.tool_manager.test_danh_muc_khoa` → **`rc=1`**, `ERROR: test_danh_muc_khoa` → `ModuleNotFoundError: No module named 'test_doi_chieu'`.
  3. Đối chứng dương trên cùng thư mục với `ops/tool_manager/test_doi_chieu.py` (Pha A):
     - `python -B -m unittest ops/tool_manager/test_doi_chieu.py -k test_tung_trang_thai` → **`rc=0`** (`Ran 1 test in 0.081s — OK`).
     - `python -B -m unittest ops.tool_manager.test_doi_chieu.A1` → **`rc=0`** (`Ran 4 tests in 0.218s — OK`).
  4. *(Lưu ý tách biệt tránh báo oan)*: `unittest discover -p test_danh_muc_khoa.py` từ `.` trả `Ran 0 tests` (`rc=5`) và `unittest discover -s ops/tool_manager -t .` trả `ImportError: Start directory is not importable` trên **cả** `test_doi_chieu.py` lẫn `test_danh_muc_khoa.py` do `ops/` và `ops/tool_manager/` không có `__init__.py` — đó là cơ chế mặc định của `unittest discover` với thư mục không phải package, không phải lỗi của tệp này.
- **Bằng chứng chạy được cho hướng vá** (thử trên bản sao tạm ngoài kho qua `C:\Users\ThangHD\tl-work\wp1872-bundle-m1\verify_hint_f01.py`, không chạm `wp1872-review`):
  - Dùng `importlib.util.spec_from_file_location("_tl_test_doi_chieu", Path(__file__).resolve().with_name("test_doi_chieu.py"))` (dùng chung helper với `nap()`, chỉ thêm ~1–2 dòng, tổng vẫn `~436/450` dòng):
    * `python -B -m unittest ops/tool_manager/test_danh_muc_khoa.py -k A1` → `rc=0` (`Ran 7 tests — OK`)
    * `python -B -m unittest ops/tool_manager/test_danh_muc_khoa.py -k A2` → `rc=0` (`Ran 8 tests — OK`)
    * `python -B -m unittest ops/tool_manager/test_danh_muc_khoa.py -k A3` → `rc=0` (`Ran 2 tests — OK`)
    * `python -B -m unittest ops.tool_manager.test_danh_muc_khoa.A1` → `rc=0` (`Ran 7 tests — OK`)
    * `python -B -m unittest discover -s ops/tool_manager -p test_danh_muc_khoa.py -k A1` → `rc=0` (`Ran 7 tests — OK`)
    * `python -B -m unittest discover -s ops/tool_manager -k test_tung_trang_thai` → `rc=0` (`Ran 2 tests — OK`)

---

### `wp1872-r2-m1-f02` — `do-phu-ca-bien-va-dot-bien-a1-a4` (`P3`)

- **Vị trí:** `ops/tool_manager/test_danh_muc_khoa.py` (`A1.test_actionlint`, `A1.test_mot_chu_so_huu`, `Goc.chay`).
- **Bản chất lỗi:** Mã sản phẩm `ops/tool_manager/danh_muc_khoa.py` cài đặt **đúng** các nhánh biên của §3 và F03 (đã kiểm dương tính trong `verify_ma1.py`), nhưng bộ test `A1–A3` hiện để **sống sót 4 đột biến hành vi phi-tương-đương** (vi phạm trực tiếp đặc tả `wp1872-r2.md` §3) và 1 kiểm tra hẹp trên `sys.modules` (F03):
  1. **`M5_actionlint_allow_null_pin_in_cat`** (`danh_muc_khoa.py:80`: đổi `pin != ACTIONLINT` thành `pin is not None and pin != ACTIONLINT`):
     - Phản ví dụ vi phạm §3 Quy tắc 1: `catalog = {"actionlint": null}`, `lock.entries = []`, `watch.sources = []` → đặc tả đòi `policy_violation` (mã thật trả đúng), đột biến trả `unexplained`.
     - Kết quả dưới `A1–A3`: **`SURVIVED` (`rc=0`, `0` fail)** vì `test_actionlint` chỉ duyệt `("1.7.8", "1.7.7-rc1")`, thiếu `None`.
  2. **`M6_actionlint_drop_k_in_ke`** (`danh_muc_khoa.py:80`: đổi `k == "actionlint" and k in ke and pin != ACTIONLINT` thành `k == "actionlint" and pin != ACTIONLINT`):
     - Phản ví dụ vi phạm §3 Quy tắc 1 ("áp khi `'actionlint' in (catalog.keys() | lock.keys())`") & Quy tắc 2: `actionlint` chỉ xuất hiện trong `watch` (vắng cả `catalog` lẫn `lock`) → đặc tả đòi `unexplained` (mã thật trả đúng), đột biến trả `policy_violation`.
     - Kết quả dưới `A1–A3`: **`SURVIVED` (`rc=0`, `0` fail)** vì `test_actionlint` chưa có ca `actionlint` chỉ ở `watch`.
  3. **`M7_swap_display_key_cat_vs_lock`** (`danh_muc_khoa.py:103`: đảo ưu tiên tên hiển thị `lock` lên trước `catalog`):
     - Phản ví dụ vi phạm §3 ("Tên hiển thị `key` lấy theo thứ tự ưu tiên: tên trong `catalog` → tên trong `lock` → tên trong `watch`"): `catalog = {"PyYAML": null}`, `lock = [{"key": "pyyaml", ...}]` → đặc tả đòi `rows[].key == "PyYAML"`, đột biến xuất `"pyyaml"`.
     - Kết quả dưới `A1–A3`: **`SURVIVED` (`rc=0`, `0` fail)** vì mọi ca trong `A1–A3` đều ghi cùng chữ hoa/thường giữa `catalog` và `lock`.
  4. **`M22_catalog_pin_vs_lock_pin_case_insensitive`** (`danh_muc_khoa.py:87`: đổi `ghim != pin` thành `str(ghim).lower() != str(pin).lower()`):
     - Phản ví dụ: `catalog = {"a": "1.0-RC1"}`, `lock = [{"key": "a", "pin": "1.0-rc1", ...}]` → đột biến bỏ qua khác biệt hoa/thường và trả `ok` thay vì `policy_violation`.
     - Kết quả dưới `A1–A3`: **`SURVIVED` (`rc=0`, `0` fail)**.
  5. *(Phụ, trong cùng lớp đo F03)* **`M18_sys_modules_pollute`**: `Goc.chay` chỉ so `[m for m in sys.modules if m.startswith("_tl_")]`, nên đột biến chèn `sys.modules["doi_chieu_leaked"] = mod` trong `_nap_doi_chieu()` sống sót (`rc=0`).
- **Hướng vá gọn (không đội trần `ADR-0053`):**
  - Thêm `None` vào danh sách `sai` của `test_actionlint` và thêm 1 dòng `self.hop` cho `actionlint` chỉ có trong `watch` (giết `M5` và `M6`).
  - Trong `test_mot_chu_so_huu`, đổi `kh("PyYAML", "6", owner_source=CI, rationale="r")` ở ca cuối thành `kh("pyyaml", "6", ...)` trong khi `catalog` giữ `"PyYAML"` (0 dòng thêm, giết `M7`), và kiểm một cặp khác hoa/thường `pin` (giết `M22`).
  - Trong `Goc.chay`, có thể so `[m for m in sys.modules if "doi_chieu" in m or "cong_cu" in m or m.startswith("_tl_")]` (0 dòng thêm, giết `M18`).

---

## 6. Phần chưa đo được (`not_measured` / `not_run`)

- **`ruff check --select F,W`:** **`not_measured`** trong phiên này vì môi trường Windows sandbox không có nhị phân/gói `ruff` (đã đối chiếu AST và khoảng trắng W/F cơ bản nhưng không thay bare `ruff`).
- **Linux (`Ubuntu 24.04`) và Windows `ASUS` (`Python 3.13`):** **`not_measured`** trong phiên này (chỉ chạy trên máy Windows hiện tại với `Python 3.12.10`).
- **CI GitHub Actions (`gate`, `ci-dot-bien-du.yml` theo M9):** **`not_run`** trong phiên review offline read-only.
- **Giới hạn snapshot chỉ-đọc (`§8.2`):** `git status --porcelain --ignored` rỗng ở mốc đầu và cuối chứng minh không có delta quan sát được trong `C:\Users\ThangHD\tl-work\wp1872-review`; mọi tệp tạm/phản chứng (`verify_ma1.py`, `verify_mutants_and_deep.py`, `verify_hint_f01.py`, `ma_1_report.md`) đều nằm ngoài kho tại `C:\Users\ThangHD\tl-work\wp1872-bundle-m1\`.
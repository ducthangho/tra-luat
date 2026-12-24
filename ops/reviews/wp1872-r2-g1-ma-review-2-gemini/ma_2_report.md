# Báo cáo Review Mã Độc Lập — `wp1872` (`ma-2`, revision 2, generation 1)

- **Packet:** `wp1872` (`revision: 2`, `generation: 1`, `review_class: sensitive`, `windows: required`, Issue `#1872`, PR `#1877`, Pha B1 của Mission `#1814`)
- **Kho đích (chỉ-đọc):** `C:\Users\ThangHD\tl-work\wp1872-review`
- **Nhánh:** `agent/wp1872-r2-g1-claude`
- **Exact `HEAD` (`H_B2`):** `caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc`
- **Exact `HEAD^{tree}` (`T_B2`):** `ca0ea226e7999df8d1d0b2c5337a096538a0f74f`
- **Ứng viên lượt 1 (`H_B1` = `parent(H_B2)`):** `d5719f652790a0c829d189825bc68b55e219632d`
- **Base SHA (`base_sha`):** `f3dd70f8bd308466df603ced47b087ba469248cd` (`B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0`; EOL base `1880346d2be3c0be9a93de7624ee108d99b6c88c`)
- **Đặc tả đóng băng:** `C:\Users\ThangHD\tl-work\wp1872-bundle-m2\wp1872-r2.md` (`sha256: 472f9cf95eeef37141f6977dd5e87c72423fcc9c5eeea2029079dffa763fa31e`)
- **Verdict tiền nhiệm (`ma-1`):** `C:\Users\ThangHD\tl-work\wp1872-bundle-m2\ma_1_ket_qua.json` (`changes_requested`, 2 finding mở: `wp1872-r2-m1-f01` [`P2`], `wp1872-r2-m1-f02` [`P3`])
- **Danh tính Reviewer thực tế:** `provider: google_antigravity`, `model_family: gemini` (họ Gemini mức suy luận mở rộng), `execution_surface: antigravity`, `transport: machine/local`
- **Môi trường đo thực tế:** Windows (`AMD64`), `"C:\Program Files\Python312\python.exe" -B` (`Python 3.12`), `PYTHONDONTWRITEBYTECODE=1`, chạy ngoại tuyến trong sandbox chuẩn (không gọi mạng LIVE, không ghi vào checkout chỉ-đọc)
- **Thời điểm UTC:** `2026-12-24T06:46:55Z`
- **Kết luận lượt `ma-2`:** **`approve`** (`0` `P0`, `0` `P1`, `0` `P2`, `0` `P3` còn mở; cả `2/2` finding của `ma-1` được xác nhận **`ĐÃ VÁ THẬT`** bằng thực thi dương tính độc lập; không phát sinh hồi quy hay lỗi mới trên vòng vá `H_B1 -> H_B2`)

---

## 1. Phân loại Windows theo `ADR-0060` M3 (đúng thứ tự)

1. Không phải PR thuộc làn lưu trữ M8 → bước 1 không khớp.
2. Diff chạm các tệp mã `*.py` (`ops/tool_manager/danh_muc_khoa.py`, `ops/tool_manager/test_danh_muc_khoa.py`) có chứa `subprocess`, `encoding=`, `pathlib`, đồng thời đặc tả đóng băng `wp1872-r2.md` khai tường minh `windows: required` → **dừng ở bước 2: `windows: required`**.

*Phạm vi đo nền tảng ở lượt này:* đã đo trực tiếp trên máy Windows hiện tại với `Python 3.12` (`passed` trọn bộ `A1–A4` và mọi kịch bản đối chiếu/phản chứng). Nền Linux (`Ubuntu 24.04`) và Windows `ASUS` (`Python 3.13`) là **`not_measured`** trong phiên này.

---

## 2. Preflight, toàn vẹn Git, trần `ADR-0053` và EOL

| Hạng mục | Lệnh / phép đo | Kết quả (`rc` & bằng chứng dương) | Trạng thái |
|---|---|---|---|
| Exact `HEAD` / `tree` / nhánh / cha | `git -C C:\Users\ThangHD\tl-work\wp1872-review rev-parse HEAD "HEAD^{tree}" HEAD^` và `--abbrev-ref HEAD` | `rc=0`; `HEAD=caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc`, `tree=ca0ea226e7999df8d1d0b2c5337a096538a0f74f`, `parent=d5719f652790a0c829d189825bc68b55e219632d` (`H_B1`), nhánh `agent/wp1872-r2-g1-claude` | `passed` |
| Tổ tiên `B0 ≼ base_sha ≼ H_B1 ≼ H_B2` và EOL base | `git merge-base --is-ancestor` cho 4 cặp | `rc=0` cả 4 cặp (`B0<=base`, `base<=H_B1`, `H_B1<=H_B2`, `eol_base<=H_B2`); thông điệp commit không chứa marker bỏ qua CI | `passed` |
| Khớp nguyên byte gói diff | So `git diff base_sha..H_B2` với `diff_base_to_hb2.patch` và `git diff H_B1..H_B2` với `diff_hb1_to_hb2.patch` | Khớp nguyên byte cả hai (`33643 == 33643`, `9021 == 9021`) | `passed` |
| SHA-256 đặc tả đóng băng | `hashlib.sha256` trên `C:\Users\ThangHD\tl-work\wp1872-bundle-m2\wp1872-r2.md` | `472f9cf95eeef37141f6977dd5e87c72423fcc9c5eeea2029079dffa763fa31e` (khớp) | `passed` |
| Write set & trần `ADR-0053` | `git diff --numstat base_sha..H_B2` và `--name-status` | Đúng 2 tệp mới (`A`): `ops/tool_manager/danh_muc_khoa.py` (`135` dòng) + `ops/tool_manager/test_danh_muc_khoa.py` (`307` dòng) = **`442 / 450` dòng** (dư `8` dòng dưới trần cứng) | `passed` |
| `danh_muc_khoa.py` bất biến byte so với `H_B1` | So `git show H_B1:ops/tool_manager/danh_muc_khoa.py`, `git show H_B2:...` và bản trên đĩa | Trùng nguyên byte (`7564` byte, `sha256: a2b91aea71133e55604e7e04a32772596905edaa33718646043f39d50f5ada42`) | `passed` |
| Định dạng CRLF / BOM / whitespace | Đọc byte thô + `git diff --check base_sha..H_B2` + `python -B .githooks/eol_policy.py --all --json` | `0` CRLF, `0` CR, `0` BOM ở cả 2 tệp; `git diff --check` `rc=0`; `eol_policy.py` `rc=0` (`ok: true`, `checked: 19250`, `violations: []`) | `passed` |
| Phụ thuộc gói | Quét `import` AST trên cả 2 tệp | Chỉ stdlib + `PyYAML` (`yaml`); không còn `from test_doi_chieu` hay `import test_doi_chieu` | `passed` |
| `ruff check --select F,W` | `python -B -m ruff --version` và `shutil.which("ruff")` | Không cài `ruff` trong môi trường Windows sandbox này (`rc=1`, `No module named ruff`, `which: None`) | `not_measured` |
| Soát AST/khoảng trắng tĩnh bổ trợ (không thay bare `ruff`) | Quét `ast.parse` + `F401`/`F541`/`F601` + `W191`/`W291`/`W292`/`W391` | `AST_OK`, `0` lỗi trên cả 2 tệp | `passed` (bổ trợ) |
| Độ sạch checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1872-review status --porcelain --ignored` | Rỗng (`0` dòng trước và sau toàn bộ quá trình kiểm chứng) | `passed` |

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`§8` & `ADR-0068`/`0069`)

Tất cả phép đo đối chiếu dưới đây được reviewer tự thực thi trực tiếp trên `caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc` (các script phản chứng đặt tại `C:\Users\ThangHD\tl-work\wp1872-bundle-m2\verify_ma2_*.py`, ngoài checkout chỉ-đọc).

### 3.1. `wp1872-r2-m1-f01` (`import-sibling-phu-thuoc-sys-path`, `P2`) → **`ĐÃ VÁ THẬT`**

- **Thay đổi trong `H_B1 -> H_B2`:**
  - Xóa hoàn toàn `from test_doi_chieu import ...` ở dòng 11 `ops/tool_manager/test_danh_muc_khoa.py`.
  - Hợp nhất helper `nap(ten="danh_muc_khoa_thu", tep=LENH)` (dòng 14–19) dùng `importlib.util.spec_from_file_location` + `module_from_spec` + `exec_module` và nạp `test_doi_chieu.py` theo đường dẫn cạnh tệp:
    `PHA_A = nap("_tl_test_doi_chieu", Path(__file__).resolve().with_name("test_doi_chieu.py"))` (dòng 20–21).
- **Bằng chứng đo dương tính độc lập:**
  1. **Không rò tên module vào `sys.modules`:** khi thực thi `import ops.tool_manager.test_danh_muc_khoa` từ gốc kho (`verify_ma2_f01.py`), kết quả `rc=0`: `has_bare_test_doi_chieu=false`, `has_tl_test_doi_chieu=false`, `has_doi_chieu=false`, `has_tl_doi_chieu=false`; quét tĩnh xác nhận `0` câu lệnh `from test_doi_chieu` / `import test_doi_chieu`.
  2. **Đủ 4 kiểu gọi `unittest` trực tiếp từ gốc kho `C:\Users\ThangHD\tl-work\wp1872-review`:**
     - Kiểu 1: `"C:\Program Files\Python312\python.exe" -B -m unittest ops/tool_manager/test_danh_muc_khoa.py -k A1 -k A2 -k A3` → **`rc=0`**, **`Ran 17 tests in 3.796s — OK`**, `0` skipped, `0` errors.
     - Kiểu 2: `"C:\Program Files\Python312\python.exe" -B -m unittest ops.tool_manager.test_danh_muc_khoa.A1` → **`rc=0`**, **`Ran 7 tests in 2.923s — OK`** (và chạy trọn `A1 A2 A3` theo tên phân cấp: **`rc=0`**, **`Ran 17 tests in 8.014s — OK`**).
     - Kiểu 3: `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s ops/tool_manager -k test_tung_trang_thai` → **`rc=0`**, **`Ran 2 tests in 0.444s — OK`** (chạy đồng thời cả `test_doi_chieu.py` và `test_danh_muc_khoa.py`).
     - Kiểu 4: `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s ops/tool_manager -p test_danh_muc_khoa.py -v` → **`rc=0`**, **`Ran 18 tests in 73.431s — OK`**, `passed=18`, `failed=0`, `skipped=0`, `errors=0`; `A4.test_dot_bien` giết trọn **`51/51`** đột biến bằng `ChotDo` (`rc=1`, `0 ERROR`).
  3. **Kiểm bổ sung ngoài gốc kho:** chạy `unittest discover -s C:\Users\ThangHD\tl-work\wp1872-review\ops\tool_manager -p test_danh_muc_khoa.py -k A1` từ `cwd=C:\Users\ThangHD\tl-work\wp1872-bundle-m2` → **`rc=0`**, **`Ran 7 tests in 0.594s — OK`**.

### 3.2. `wp1872-r2-m1-f02` (`do-phu-ca-bien-va-dot-bien-a1-a4`, `P3`) → **`ĐÃ VÁ THẬT`**

- **Thay đổi trong `H_B1 -> H_B2`:**
  - `A1.test_actionlint`: mở rộng `sai` thêm `None` (có `verified=bool(sai)` giữ hợp lệ lược đồ `--lock`) để khóa `actionlint: null` trong `catalog` với `lock=[]` → `policy_violation`, và thêm ca `actionlint` chỉ có trong `watch` → `unexplained`.
  - `A1.test_mot_chu_so_huu`: đổi `kh("PyYAML", ...)` ở ca cuối thành `kh("pyyaml", ...)` khi `catalog` giữ `"PyYAML"` để khóa ưu tiên tên hiển thị `catalog > lock`; bổ sung cặp khác hoa/thường `("a", "1-RC1", kh("a", "1-rc1", ...))` và `("a", "1-RC1", kh("a", "1-RC1", approved_version="1-rc1", ...))` để khóa so nguyên chuỗi phiên bản.
  - `A1.test_giai_trinh`: bổ sung ca `({"a": "1-RC1"}, kh("a", "1-RC1"), td("a", "1-rc1"), UP)` khóa so nguyên chuỗi giữa `latest_released` và `approved_version`.
  - `Goc.chay`: mở rộng kiểm tra `sys.modules` từ lọc tiền tố `_tl_` thành toàn bộ module ngoài `sys.stdlib_module_names` (`{t: m for t, m in sys.modules.items() if t.partition(".")[0] not in sys.stdlib_module_names}`).
  - `DOT_BIEN` trong `A4`: tăng từ `46` lên **`51`** đột biến duy nhất (`51/51` cặp `(cu, moi)` phân biệt), bổ sung trực tiếp cả 5 đột biến của `ma-1` (`M5`, `M6`, `M7`, `M22`, `M18`).
- **Bằng chứng thực thi đột biến độc lập (`verify_ma2_f02_and_regressions.py`, bản sao tạm ngoài kho):**

| Đột biến | Mô tả ngắn | `rc` | Ca đỏ (đúng đích) | `ChotDo` | `ERROR` / `skipped` / tín dụng giả | Kết quả |
|---|---|---|---|---|---|---|
| `baseline` (không đột biến) | Nền `A1–A3` | `0` | `[]` | `False` | `0` / `0` / `0` | `OK (17/17)` |
| `M5_actionlint_allow_null_pin_in_cat` | Bỏ chặn `actionlint: null` ở `catalog` | `1` | `['actionlint']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M6_actionlint_drop_k_in_ke` | Bỏ điều kiện `k in ke` cho `actionlint` | `1` | `['actionlint']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M7_swap_display_key_cat_vs_lock` | Đảo ưu tiên tên hiển thị `lock` trước `catalog` | `1` | `['mot_chu_so_huu']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M22_catalog_pin_vs_lock_pin_case_insensitive` | So `ghim != pin` không phân biệt hoa/thường | `1` | `['mot_chu_so_huu']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M18_assign_sys_modules_pollute` | `sys.modules['doi_chieu_leaked'] = mod` | `1` | `16/17` ca (`A1`+`A2`+`ban_ke_that`) | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M18_setdefault_sys_modules_pollute` | `sys.modules.setdefault('doi_chieu_leaked', mod)` | `1` | `['actionlint']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M18_cong_cu_leaked_assign` (bổ sung) | `sys.modules['cong_cu_leaked'] = mod` | `1` | `16/17` ca | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M23_approved_vs_pin_case_insensitive` (bổ sung) | So `duyet != ghim` không phân biệt hoa/thường | `1` | `['mot_chu_so_huu']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M24_latest_vs_approved_case_insensitive_rationale` (bổ sung) | So `moi != duyet` không phân biệt hoa/thường (giải trình) | `1` | `['giai_trinh']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |
| `M25_latest_vs_approved_case_insensitive_update` (bổ sung) | So `moi != duyet` không phân biệt hoa/thường (`update_available`) | `1` | `['giai_trinh']` | `True` | `0` / `0` / `0` | **BỊ GIẾT** |

- **Ổn định `A4` và không hồi quy Pha A (`test_doi_chieu.py`):**
  - `A4.test_dot_bien` trên `H_B2`: nền `(0, set(), [], False)`, **`51/51` (`100%`)** đột biến bị giết bằng `ChotDo` (`rc=1`, đúng tập ca đích, `0 ERROR`, `0 skipped`, `0` tín dụng giả).
  - Hồi quy Pha A `ops/tool_manager/test_doi_chieu.py` (`A1–A3`): chạy theo tên phân cấp (`ops.tool_manager.test_doi_chieu.A1 A2 A3`) → **`rc=0`**, **`Ran 19 tests in 8.088s — OK`**; chạy theo `discover -s ops/tool_manager -p test_doi_chieu.py -k A1 -k A2 -k A3` → **`rc=0`**, **`Ran 19 tests in 3.774s — OK`**, `0` skipped.

---

## 4. Bảng lớp (`ADR-0068` / `PROTOCOL §8.3`)

*Đếm riêng: **0 lớp mở**, **2 lớp đã đóng**; **0 finding mở** ở lượt `ma-2`.*

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Nguồn lượt / SHA | Cách vá đã xác minh | Phép kiểm đóng lớp đã đo |
|---|---|---|---|---|---|---|
| `import-sibling-phu-thuoc-sys-path` | `[]` | `dong` | `null` | Mở ở `ma-1` (`d5719f652790a0c829d189825bc68b55e219632d`), đóng ở `ma-2` (`caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc`) | Nạp `test_doi_chieu.py` theo vị trí tệp qua `nap("_tl_test_doi_chieu", ...)` dùng `importlib.util.spec_from_file_location`, không phụ thuộc `sys.path`, không ghi `"test_doi_chieu"` vào `sys.modules`. | Đủ 4 kiểu gọi `unittest` từ gốc kho + 1 kiểu ngoài kho đều `rc=0`, `0` skipped, `0` errors (`18/18 OK` cho bộ đầy đủ); `sys.modules` sạch (`has_bare_test_doi_chieu=false`). |
| `do-phu-ca-bien-va-dot-bien-a1-a4` | `[]` | `dong` | `null` | Mở ở `ma-1` (`d5719f652790a0c829d189825bc68b55e219632d`), đóng ở `ma-2` (`caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc`) | Bổ sung ca biên trong `A1.test_actionlint`, `A1.test_mot_chu_so_huu`, `A1.test_giai_trinh`, mở rộng rào `sys.modules` trong `Goc.chay` cho mọi tên ngoài `sys.stdlib_module_names`, thêm 5 đột biến vào `DOT_BIEN` (`51/51`) và giữ tổng dòng `442 <= 450`. | Cả 5 đột biến `M5`, `M6`, `M7`, `M22`, `M18` (cả biến thể gán lẫn `setdefault`) và 4 đột biến bổ sung (`M23–M25`, `cong_cu_leaked`) đều bị giết (`rc=1`, `ChotDo`, `0 ERROR`); `A4` đạt `51/51`. |

---

## 5. Soát hồi quy & rủi ro mới do bản vá `H_B1 -> H_B2`

1. **Rào `sys.modules` ngoài `sys.stdlib_module_names` trong `Goc.chay`:**
   - **Độ sạch trên mã thật:** kiểm tra trước/sau khi chạy `A1.test_tung_trang_thai` ghi nhận đúng `25` tên ngoài stdlib (`__main__`, `ops*`, `yaml*`, `_cython_*`, `sitecustomize`) và **`delta == []`**. Không có dương tính giả trên Windows `Python 3.12`.
   - **Độc lập thứ tự trên mã thật:** chạy **từng ca đơn lẻ** trong tiến trình mới cho cả **`17/17`** ca thuộc `A1–A3` đều trả `rc=0` (`OK`); chạy **đảo ngược hoàn toàn thứ tự** (`A3 -> A2 -> A1`, ngược bảng chữ cái) trả `rc=0`, `Ran 17 tests in 3.312s — OK`; chạy dưới `PYTHONIOENCODING=cp1252` và `PYTHONUTF8=0` trả `rc=0`, `Ran 17 tests in 3.397s — OK`.
   - **Biên thiết kế của đột biến `M18` (`setdefault`):**
     - Với rò rỉ dạng gán thông thường (`sys.modules['doi_chieu_leaked'] = mod` như trong `ma-1`), **`16/17`** ca đỏ dù chạy xuôi hay ngược (`rc=1`, `ChotDo`).
     - Với đột biến `setdefault` trong `DOT_BIEN` (dòng 260, chú thích `# chỉ ca đầu thấy tên MỚI`): khi chạy xuôi chuẩn (`A1 -> A2 -> A3`), `unittest` sắp phương thức theo bảng chữ cái tất định nên `A1.test_actionlint` luôn chạy đầu và bắt rò rỉ (`rc=1`, `fails=['actionlint']`); khi chạy ngược toàn bộ (`A3 -> A2 -> A1`), đột biến vẫn bị giết ở ca đầu tiên gọi `chay()` (`rc=1`, `fails=['ban_ke_that']`); chạy đơn lẻ `test_actionlint` hay `test_tung_trang_thai` đều giết được (`rc=1`). Duy nhất chạy đơn lẻ `A2.test_loi_on_ao` trên `setdefault` thì không bắt vì chính ca này gọi `mod._nap_doi_chieu()` ở ngoài `chay()` để gắn mock (nhưng vẫn bắt được rò rỉ dạng gán). Do `A4.chay_ban_sao` tự điều khiển câu lệnh `unittest` tất định và trên mã thật không có rò trạng thái giữa các ca, đây chỉ là giới hạn vận hành đã được ghi chú rõ, **không phải lỗi hồi quy**.
2. **Thay đổi cách chạy `A4.chay_ban_sao` từ gốc kho giả (`cwd=goc.parent`, `ops.tool_manager.test_danh_muc_khoa.A1..A3`):**
   - **Ưu tiên `cwd` trước `PYTHONPATH` (PEP 420 namespace package):** thử nghiệm chạy đột biến `M5` trong bản sao tạm khi đặt `PYTHONPATH=C:\Users\ThangHD\tl-work\wp1872-review` (trỏ vào kho thật không đột biến) vẫn giết đúng đột biến (`rc=1`, `fails=['actionlint']`, `ChotDo=True`, `0 ERROR`), chứng minh bản sao đột biến luôn thắng bản gốc nhờ `sys.path[0] == cwd`.
   - **Tương thích đường dẫn Windows có khoảng trắng & tiếng Việt Unicode:** dựng bản sao trong thư mục tạm có tiền tố `"thu nghiem tiếng việt "` và chạy `A1–A3` theo đúng lệnh của `A4` → `rc=0`, `Ran 17 tests in 3.862s — OK`.
   - **Tương thích gọi `A4` qua tên module phân cấp:** gọi trực tiếp `ops.tool_manager.test_danh_muc_khoa.A4.chay_ban_sao("nen")` → `(0, set(), [], False)`.

---

## 6. Phần chưa đo được (`not_measured` / `not_run`) và phạm vi kết luận

- **`ruff check --select F,W`:** **`not_measured`** trong phiên này vì môi trường Windows sandbox không cài nhị phân/gói `ruff` (đã soát AST/F/W cơ bản như bằng chứng bổ trợ, không thay bare `ruff`).
- **Linux (`Ubuntu 24.04`) và Windows `ASUS` (`Python 3.13`):** **`not_measured`** trong phiên này (chỉ đo trên máy Windows hiện tại với `Python 3.12`).
- **CI GitHub Actions (`gate`, `ci-dot-bien-du.yml` theo M9) và connector PR:** **`not_run`** trong phiên review offline read-only.
- **Giới hạn snapshot chỉ-đọc (`§8.2`):** `git -C C:\Users\ThangHD\tl-work\wp1872-review status --porcelain --ignored` rỗng ở cả mốc đầu và cuối chứng minh không có delta quan sát được trong checkout chỉ-đọc; toàn bộ tập lệnh kiểm chứng (`verify_ma2_step1.py`, `verify_ma2_f01.py`, `verify_ma2_f02_and_regressions.py`, `verify_ma2_edge.py`) và báo cáo `ma_2_report.md` đặt ngoài kho tại `C:\Users\ThangHD\tl-work\wp1872-bundle-m2\`.
- **Phạm vi kết luận:** kết luận `approve` của lượt `ma-2` là verdict review mã offline trên exact SHA `caf0e060a67857e9b4d4fdbaa8d12c2d04bc2fdc`; theo `ADR-0060` M6/M7, mọi điều kiện CI đa nền tảng, Windows `ASUS` Py 3.13, connector và phê duyệt của chủ kho vẫn do phiên điều phối xác minh riêng trước khi bỏ draft hay merge.
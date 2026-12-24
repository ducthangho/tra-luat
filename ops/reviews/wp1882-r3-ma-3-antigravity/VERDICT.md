# Báo cáo Review Mã Độc Lập — Lượt 3 (`ma-3`) — Packet `wp1882` r3 (Pha B2a)

## 1. Thông tin định danh & Mỏ neo bất biến

- **Packet:** `wp1882` (`revision: 3`, `generation: 1`, `review_class: sensitive`, `windows: required`, Issue `#1882`, PR `#1886`, Mission `#1814` Pha B2a)
- **Kho chỉ đọc đã đo:** `C:\Users\ThangHD\tl-work\wp1882-review` (nhánh `agent/wp1882-r3-g1-claude`)
- **Exact `HEAD` (`H_B2a3` / `reviewed_sha`):** `12526e5973800732308c80c0c0684a7c727aabd2`
- **Exact `HEAD^{tree}` (`T_B2a3`):** `3e8868674cdb3a0d13e03336597cae88d19526ff`
- **Exact `base_sha`:** `8d3bbd76742e205b8da5d5c89b198ab1493a6501` (`B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0`)
- **Ứng viên lượt trước (`H_B2a2`, cha duy nhất của `H_B2a3`):** `1d70ba3e9b2e10508d1d498657161b5e9988c92b` (cha của `H_B2a2` là `H_B2a1 = f6cfca3b51abfcd426d4b88c6b081269088816f9`, cha của `H_B2a1` là `base_sha`)
- **Đặc tả đóng băng (`wp1882-r3.md`):** `sha256 = d8301a8cbaa6c5ad5f043b4c7d11747312711365f8e4ed58af8f9483d909f5c3` (khớp byte tuyệt đối với `C:\Users\ThangHD\tl-work\wp1882-bundle-m3\wp1882-r3.md`)
- **Diff đóng băng:**
  - `diff_base_to_hb2a3.patch` khớp byte tuyệt đối với `git diff 8d3bbd76..12526e59` (`sha256` tiền tố `d3ae7c2cfe417b6f`)
  - `diff_hb2a2_to_hb2a3.patch` khớp byte tuyệt đối với `git diff 1d70ba3e..12526e59` (`sha256` tiền tố `d6b857dcb57cb78e`, chỉ sửa `ops/tool_manager/test_khoa_thuc_te.py`, `+53/-36`)
- **Thời điểm review (UTC):** `2026-12-24T14:10:30Z`
- **Danh tính Reviewer thực tế:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini` (Gemini Neon XHigh)
  - `execution_surface`: `antigravity_cli` (phiên độc lập, chỉ đọc trên clone `wp1882-review`)
  - `transport`: `local_cli`
- **Kết luận lượt `ma-3`:** **`changes_requested`** (`0` `P0`, `0` `P1`, `2` `P2` còn mở — cả `wp1882-r3-m1-f01` và `wp1882-r3-m1-f02` đều đã đóng 100% các phản chứng cụ thể của `ma-1`/`ma-2` nhưng chính bản vá `H_B2a3` vừa tạo **hồi quy A/B mới** vừa để lọt **lỗ hổng fail-open trực tiếp ngay trong logic mới viết** nên cả hai xếp nhãn **`VÁ SINH LỖI MỚI`**; lớp `wp1882-r3-m1-f03` đã đóng ở `ma-2` và kiểm hồi quy `ma-3` xác nhận vẫn đóng sạch).
- **Phân loại Windows theo đúng thứ tự `ADR-0060` M3:**
  1. Không thuộc làn lưu trữ (M8) → xét bước 2.
  2. Diff thêm `ops/tool_manager/test_khoa_thuc_te.py` chứa `subprocess`, `pathlib`, kiểm trực tiếp kịch bản PowerShell Windows và đặc tả đóng băng `wp1882-r3.md` khai tường minh `windows: required` → **dừng ở bước 2: `windows: required`**.

---

## 2. Preflight, Toàn vẹn, Bất biến dữ liệu và Kết quả chạy bộ test

### 2.1. Preflight, Bất biến byte & Trần kích thước `ADR-0053` — **ĐẠT**

| Hạng mục | Kết quả đo thực tế | Trạng thái |
|---|---|---|
| `git -C ... rev-parse HEAD` | `12526e5973800732308c80c0c0684a7c727aabd2` | `passed` |
| `git -C ... rev-parse 'HEAD^{tree}'` | `3e8868674cdb3a0d13e03336597cae88d19526ff` | `passed` |
| Chuỗi tổ tiên (`rev-list --parents -n 1`) | `H_B2a3 (12526e59) -> H_B2a2 (1d70ba3e) -> H_B2a1 (f6cfca3b) -> base_sha (8d3bbd76)` (tuyến tính, 1 cha mỗi commit) | `passed` |
| Write set (`git diff --numstat base..HEAD`) | 3 tệp mới cô lập: `ops/tool_manager/khoa_cong_cu.json` (`+16/-0`), `ops/tool_manager/theo_doi_nguon.json` (`+17/-0`), `ops/tool_manager/test_khoa_thuc_te.py` (`+412/-0`) | `passed` |
| Trần `ADR-0053` (`sensitive`: ≤ 6 tệp, ≤ 450 dòng thêm) | **`3` tệp, `445 / 450` dòng thêm** (còn đệm **`5` dòng**) | `passed` |
| Bất biến byte `khoa_cong_cu.json` so với `H_B2a1` & `H_B2a2` | `sha256` tiền tố `8cc7a4efbbf8578c`, `3117 B`, `16` dòng LF, `0` BOM, `0` CR, khớp byte 100% với `H_B2a1` và `H_B2a2` | `passed` |
| Bất biến byte `theo_doi_nguon.json` so với `H_B2a1` & `H_B2a2` | `sha256` tiền tố `f6e56dfc8ec07a6c`, `1115 B`, `17` dòng LF, `0` BOM, `0` CR, khớp byte 100% với `H_B2a1` và `H_B2a2` | `passed` |
| Vệ sinh byte `test_khoa_thuc_te.py` | `sha256` tiền tố `16e0680e1bac62ce`, `32184 B`, `412` dòng LF, `0` BOM, `0` CR, kết thúc đúng 1 LF | `passed` |
| `git diff --check base..HEAD` | `rc=0`, đầu ra rỗng | `passed` |
| Bare Ruff lint (`python -B -m ruff check --select F,W ops/tool_manager/`) | `No module named ruff` trong Python 3.12 của máy Windows đo hiện tại (không dùng contract thay bare lint) | `not_run` |
| Kiểm tĩnh bổ trợ (AST + W191/W291/W292/W293/W391 trên `test_khoa_thuc_te.py`) | `AST OK`, `412` dòng, `0` tab, `0` khoảng trắng cuối dòng, kết thúc đúng 1 LF | `passed` (không thay `ruff` CI) |

### 2.2. Kết quả chạy thực tế trên `C:\Users\ThangHD\tl-work\wp1882-review` (Windows, Python 3.12, `-B`, `PYTHONDONTWRITEBYTECODE=1`)

| Lệnh kiểm thử | Mã thoát (`rc`) | `passed` | `failed` | `skipped` | `not_run` | Bằng chứng dương |
|---|---:|---:|---:|---:|---:|---|
| `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s ops/tool_manager -p test_khoa_thuc_te.py -v` | `0` | `21` | `0` | `0` | `0` | `Ran 21 tests in 35.326s`, `OK`; `A4` giết đủ **`72/72`** đột biến bằng `ChotDo` (`rc=1`, `0 ERROR`, `0 skipped`, `SO_CA=20`) |
| Mode 1 (`filepath`): `... -m unittest ops/tool_manager/test_khoa_thuc_te.py -k A1 -k A2 -k A3 -v` | `0` | `20` | `0` | `0` | `0` | `Ran 20 tests in 2.195s`, `OK` |
| Mode 2 (`dotted`): `... -m unittest ops.tool_manager.test_khoa_thuc_te -k A1 -k A2 -k A3 -v` | `0` | `20` | `0` | `0` | `0` | `Ran 20 tests in 2.608s`, `OK` |
| Mode 3 (`discover -p`): `... -m unittest discover -s ops/tool_manager -p test_khoa_thuc_te.py -k A1 -k A2 -k A3 -v` | `0` | `20` | `0` | `0` | `0` | `Ran 20 tests in 2.763s`, `OK` |
| Mode 4 (`discover` toàn thư mục): `... -m unittest discover -s ops/tool_manager -k A1 -k A2 -k A3 -v` | `0` | `56` | `0` | `0` | `0` | `Ran 56 tests in 41.589s`, `OK`; `A2 test_doi_chieu trong sys.modules: True` (delta `== 0`, không đỏ giả) |
| Hồi quy: `... -m unittest ops/tool_manager/test_doi_chieu.py ops/tool_manager/test_danh_muc_khoa.py -v` | `0` | `38` | `0` | `0` | `0` | `Ran 38 tests in 94.125s`, `OK` (gồm trọn `A4` của cả 2 bộ) |
| `... -m ruff check --select F,W ops/tool_manager/` | `1` (thiếu gói) | `0` | `0` | `0` | `1` | `No module named ruff` — ghi rõ `not_run` trên máy Windows này |

---

## 3. Bảng lớp (`ADR-0068`) — Lượt 3 (`ma-3`)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Nguồn lượt/SHA & tóm tắt hiện trạng |
|---|---|---|---|---|
| `bo-tach-pip-fail-open-duong-dan-va-cu-phap` | `wp1882-r3-m1-f01` | `mo` | `P2` | Xuất hiện lần **3** (`ma-1@f6cfca3b`, `ma-2@1d70ba3e`, `ma-3@12526e59`, **`VÁ SINH LỖI MỚI`**): 9/9 ca `ma-1` + 7/7 ca `ma-2` đã chết `ChotDo`, không báo giả trên 14 workflow + 8 script thật. Nhưng bản vá `H_B2a3` (a) gây **hồi quy A/B báo giả** ở `pip_ci()` (`:161`) khi bước Bash có `@(` (kể cả trong `# @(a|b)`) đi cùng nối dòng `\` (`H_B2a2` `ALLOW` → `H_B2a3` `KILL`); (b) viết sai lượng từ `all(...)` ở `:107` cho `pip @a`/`pip $CMD` khiến `& pip @a 'requests==1'`, `& $PyTen @PyDau -m pip @a 'PyYAML==6.0.5'`, `& python -m pip @a 'PyYAML'`, `python -m pip $CMD requests==1` đều lọt `rc=0`; (c) `bo_khoi` (`:63`) chỉ trải `@(...)`, bỏ lọt `$(...)` nhiều dòng (`& $PyTen @PyDau $(\n ... \n)`, `Run 'python' $(\n ... \n)`) và `(?<=[^\s;|&({,])#[^\n]*` nuốt trọn phần còn lại của dòng sau `a#b`, vô hiệu hóa trải `@(...)` (`Noi a#b; & ... @(...)` lọt `rc=0`). |
| `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` | `wp1882-r3-m1-f02` | `mo` | `P2` | Xuất hiện lần **3** (`ma-1@f6cfca3b`, `ma-2@1d70ba3e`, `ma-3@12526e59`, **`VÁ SINH LỖI MỚI`**): 8/8 ca `ma-1` + 10/10 ca `ma-2` đã chết `ChotDo`, `G10` và `==` Bash không báo giả. Nhưng bản vá `H_B2a3` (a) gây **hồi quy A/B báo giả** từ `(?<=[^\s;|&({,])#[^\n]*` ở `bo_khoi` (`:63`): `Noi a#b; $AlVer = '1.7.7' # ok` từng `ALLOW` ở `H_B2a2`, nay `KILL` ở `H_B2a3`, đồng thời làm **lọt nối dòng nháy ngược** ``Noi a#b; $AlVer `\n = '1.7.12'`` và ``Noi a#b; $env:AL_VER `\n = '1.7.12'`` (`PASS rc=0`, `pwsh` thật gán `1.7.12`); (b) mở rộng dấu phẩy `param` `(?:,(?=\s*[\[$]))?` ở `gia_tri` (`:137`) cho cả `$env:AL_VER` (vốn cấm trong `param`) lẫn `$AlVer` ngoài `param`, khiến `$env:AL_VER = $AlVer,\n $x`, `$env:AL_VER = '1.7.7',\n $x`, `$AlVer = '1.7.7',\n $x` đều lọt `rc=0` (`pwsh` thật đổi `$env:AL_VER` thành `"1.7.7 0"`); (c) cùng lớp còn sót gán song song PowerShell (`$AlVer, $x = '1.7.12', '1.7.7'`, `$env:AL_VER, $x = ...`), `Set-Item Env:/AL_VER '1.7.12'`, và nối dòng `\` trong Bash (`AL_VER\\\n=1.7.12`). |
| `loi-cau-truc-ban-ke-nem-error-thay-vi-chotdo` | `[]` | `dong` (từ `ma-2`) | `null` | Đã đóng ở `ma-2` (`1d70ba3e`). Kiểm hồi quy `ma-3` (`12526e59`): `F03_L17_drop_moi_truong`, `F03_L17b_moi_truong_list`, `F03_missing_entries` đều `KILL(ChotDo)` (`rc=1`, `0 ERROR`, `0 skipped`). *Lưu ý lược đồ `verdict_lop.v1`: theo `ADR-0069` Q5 mục 3 và `.claude/dev/packet_loop.py` (`kiem-verdict`), `bang_lop` trong tệp `ket-qua.json` chỉ được chứa tập lớp có finding lượt này hợp tập lớp `mo` của lượt liền trước (`2` lớp `f01`, `f02`), nên lớp đã đóng từ `ma-2` không lặp lại trong mảng `bang_lop` JSON.* |

> **Lưu ý tín hiệu dừng sớm & xét lại cách làm (`ADR-0068` Q1 mục 7, `ADR-0069` Q3–Q4 — dữ liệu cho phiên điều phối, reviewer không tự quyết):**
> - Hội tụ theo lớp: chuyển tiếp `ma-1 → ma-2` đạt `|F|/|U| = 1/3 = 33,3% < 50%`; chuyển tiếp `ma-2 → ma-3` đạt `|F|/|U| = 0/2 = 0% < 50%` (**hai chuyển tiếp liên tiếp dưới 50%**).
> - Số lần xuất hiện theo lớp: cả `bo-tach-pip-fail-open-duong-dan-va-cu-phap` và `gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi` đều chạm **lần xuất hiện thứ 3** (`ma-1`, `ma-2`, `ma-3`).
> - Đồng thời `H_B2a3` đã ở mức **`445 / 450` dòng** (chỉ còn đệm `5` dòng dưới trần `ADR-0053`). Phiên điều phối cần xét checkpoint theo `ADR-0069` Q3/Q4/Q6 (và/hoặc cân nhắc rút ranh giới kiểm cú pháp chặt, thay vì tiếp tục đắp regex từng nhánh cho hai shell đầy đủ như bài học `r351` trong `session-start.sh`).

---

## 4. ĐỐI CHIẾU LƯỢT TRƯỚC (`ma-2` → `ma-3`)

Toàn bộ phép đo đối chiếu và phản chứng mới được chạy độc lập trên bản sao kho đầy đủ (đủ 14 workflow `.github/workflows/*.yml` + đủ 8 script nhóm B + `ops/cong_cu.yaml`, `requirements.txt`, `ops/tool_manager/*`) trong `tempfile.TemporaryDirectory()` bởi `C:\Users\ThangHD\tl-work\wp1882-bundle-m3\probe_m3.py` (kết quả JSON tại `probe_m3_results.json`), đối chứng A/B `H_B2a2` vs `H_B2a3` tại `ab_probe_m3.py`, và kiểm ngữ nghĩa thực thi trực tiếp trên `pwsh` thật tại `check_semantics.py` và `check_extra.py`.

### 4.1. `wp1882-r3-m1-f01` (`bo-tach-pip-fail-open-duong-dan-va-cu-phap`, `P2`) → **`VÁ SINH LỖI MỚI`**

- **Phần đã đóng từ `ma-1` (9/9 ca, 12 biến thể — `probe_m3.py`, 100% `KILL(ChotDo)`, `rc=1`, `0 ERROR`, `0 skipped`):**
  - `L5` (`python -m pip.__main__ install requests` & `requests==1`), `L6` (``OUT=`pip install requests` `` & `requests==1`), `L7` (`${PIP:-pip} install requests`), `L8` (`pip-3.12 install requests`), `L9` (`& C:\Python312\Scripts\pip.exe install PyYAML==6.0.5 requests`), `L10` (`& .\venv\Scripts\pip.exe install PyYAML==6.0.5`), `L11` (`Run 'python' @(\n '-m','pip','install',\n 'PyYAML==6.0.5'\n)`), `L20` (`& C:\venv\Scripts\pip3.exe install requests`), `ps_var_pip_exe` (`& $toolVenv\Scripts\pip.exe install PyYAML==6.0.5` trên cả `update-windows.ps1` và `chay-cong-windows.ps1`).
- **Phần đã đóng từ `ma-2` (7/7 ca, 8 biến thể — `probe_m3.py`, 100% `KILL(ChotDo)`, `rc=1`, `0 ERROR`, `0 skipped`):**
  - `NEW_PIP1_ci_pwsh_backtick_cont` (``python -m pip install PyYAML==6.0.3 `\n  requests==1`` trong `ci.yml` `shell: pwsh`): `KILL(ChotDo)`, `fails=['tap_khoa', 'workflow']`.
  - `NEW_PIP1b_ci_pwsh_backtick_unpinned` (``... `\n  PyYAML==6.0.5``): `KILL(ChotDo)`, `fails=['tap_khoa', 'workflow']`.
  - `bash_backtick_cmdsub_in_pip` (``python -m pip install PyYAML==6.0.3 `echo requests==1` ``): `KILL(ChotDo)`, `fails=['tap_khoa', 'workflow']`.
  - `NEW_PIP2_cw_ps_array_nocomma` (`& $PyTen @PyDau @(\n '-m','pip','install','PyYAML==6.0.3'\n 'requests==1'\n)`): `KILL(ChotDo)`, `fails=['chay_cong_windows']`.
  - `NEW_PIP2b` / `NEW_PIP2c` (`Run 'python' @(\n '-m','pip','install','uv'\n 'PyYAML'\n)` và `'PyYAML>=6.0'` trong `update-windows.ps1`): `KILL(ChotDo)`, `fails=['update_windows']`.
  - `NEW_PIP2d_cw_ps_array_comma_then_comment` (`'-m','pip','install','PyYAML==6.0.3', # extra\n 'requests==1'`): `KILL(ChotDo)`, `fails=['chay_cong_windows']`.
  - `NEW_PIP2e_cw_ps_splat_pip_at_open` (`& pip @(\n 'install','requests==1'\n)`): `KILL(ChotDo)`, `fails=['chay_cong_windows']`.
  - Kiểm không báo giả: `BASE_CLEAN` (14 workflow + 8 script thật) và `F01_FP_apt_get_python3_pip` (`apt-get install -y python3-pip`) đều `PASS(rc=0)`.
- **LỖI MỚI DO `H_B2a3` SINH RA & LỖ HỔNG CÙNG LỚP TRỰC TIẾP TRONG MÃ MỚI VIẾT (`probe_m3.py`, `ab_probe_m3.py`, `check_semantics.py`):**
  1. **Hồi quy A/B báo động giả ở `pip_ci()` (`test_khoa_thuc_te.py:161`):**
     - Mã `H_B2a3`: `for ps in (False, True)[:1 + ("@(" in r)]` kích hoạt `lenh_pip(r, ps=True)` trên bất kỳ bước workflow Bash nào chứa chuỗi con `"@("` (kể cả trong dòng chú thích `# extglob @(a|b)` hay Bash extglob). Khi bước Bash đó dùng nối dòng chuẩn `\`, nhánh `ps=True` không nối `\` nên báo lỗi giả `pip install không ghim cứng hoặc có cờ lạ: ['--quiet', '\\']`.
     - Đối chứng A/B (`M3_PIP5_FP_ci_bash_at_paren_comment`): `H_B2a2` → `ALLOW([[('pyyaml', '6.0.3')]])`, `H_B2a3` → `KILL(ChotDo)` (`fails=['tap_khoa', 'workflow']`).
  2. **Sai lượng từ `all(...)` ở chốt splatting/biến vừa thêm trong `lenh_pip` (`test_khoa_thuc_te.py:107`):**
     - Mã `H_B2a3`: `all(t in CO_AN_TOAN or t[:1] in "@$" for t in x[i + 1:])` được viết để chặn `pip @a` / `pip $cmd`, nhưng vì dùng `all(...)`, chỉ cần thêm **bất kỳ đối số gói nào** đứng sau `@a` hoặc `$CMD` là `all(...)` lập tức thành `False` và bỏ qua toàn bộ lệnh!
     - Bằng chứng thực thi `pwsh` thật (`check_semantics.py`): `$a = @('install', 'requests==1'); & python.exe ... @a 'extra==2'` → `['install', 'requests==1', 'extra==2']`.
     - Bằng chứng full-repo (`probe_m3.py`, 5/5 sống sót `PASS rc=0`):
       * `M3_PIP4_cw_splat_with_extra_arg`: `& pip @a 'requests==1'` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_PIP4b_cw_python_pip_splat_extra`: `& $PyTen @PyDau -m pip @a 'PyYAML==6.0.5'` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_PIP4c_ci_pwsh_splat_extra`: `& python -m pip @a requests==1` trong `ci.yml` (`shell: pwsh`) → **`PASS(rc=0)`**.
       * `M3_PIP4d_ci_bash_var_subcmd_extra`: `CMD=install\npython -m pip $CMD requests==1` trong `ci.yml` (`shell: bash`) → **`PASS(rc=0)`**.
       * `M3_PIP4e_uw_python_pip_splat_pyyaml`: `& python -m pip @a 'PyYAML'` trong `update-windows.ps1` → **`PASS(rc=0)`**.
  3. **Trải mảng PowerShell `bo_khoi` (`test_khoa_thuc_te.py:63-74`) sót biểu thức con mảng `$(...)` và nuốt `@(` sau `a#b`:**
     - `PS` chỉ khớp `@?\(` (trải `@(...)`), bỏ lọt cặp song sinh `$(...)` trong PowerShell — thực thi `pwsh` thật (`check_semantics.py`): `& python.exe ... $(\n '-m','pip','install','PyYAML==6.0.3'\n 'requests==1'\n)` truyền đủ 5 đối số `['-m', 'pip', 'install', 'PyYAML==6.0.3', 'requests==1']`:
       * `M3_PIP1_cw_subexpr_nocomma` (`chay-cong-windows.ps1`) → **`PASS(rc=0)`**.
       * `M3_PIP2_uw_subexpr_nocomma_unpinned` (`'PyYAML'`) và `M3_PIP2b` (`'PyYAML>=6.0'`) trong `update-windows.ps1` → **`PASS(rc=0)`**.
     - Nhánh `(?<=[^\s;|&({,])#[^\n]*` trong `(?P<giu>...)` của `PS` (`:63`) ăn trọn **đến hết dòng** thay vì chỉ giữ riêng ký tự `#`, khiến mọi `@(` đứng sau `a#b` trên cùng dòng không được đưa vào `ngoac` và mảng không được trải (thực thi `pwsh` thật `TEST_HASH_AT_ARRAY` vẫn truyền đủ 5 đối số):
       * `M3_PIP3_cw_hash_swallows_at_array` (`Noi a#b; & $PyTen @PyDau @(\n '-m','pip','install','PyYAML==6.0.3'\n 'requests==1'\n)`) → **`PASS(rc=0)`**.
       * `M3_PIP3b_uw_hash_swallows_at_array` (`Noi a#b; Run 'python' @(\n '-m','pip','install','uv'\n 'PyYAML'\n)`) → **`PASS(rc=0)`**.

---

### 4.2. `wp1882-r3-m1-f02` (`gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`, `P2`) → **`VÁ SINH LỖI MỚI`**

- **Phần đã đóng từ `ma-1` (8/8 ca — `probe_m3.py`, 100% `KILL(ChotDo)`, `rc=1`, `0 ERROR`, `0 skipped`):**
  - `L12` (`$env:AL_VER = '1.7.12'`), `L13` (`AL_VER+="0"` ở `ci.yml`), `L23` (`AL_VER+="0"` ở `session-start.sh`), `L25` (`${env:AL_VER} = '1.7.12'`), `dg_plus_eq` (`AL_VER+="0"` ở `dung_goi_review.sh`), `cw_alver_braced` (`${AlVer} = '1.7.12'`), `cw_alver_plus_eq` (`$AlVer += '0'`), `cw_env_alver_plus_eq` (`$env:AL_VER += '0'`).
- **Phần đã đóng từ `ma-2` (10/10 ca — `probe_m3.py`, 100% `KILL(ChotDo)`, `rc=1`, `0 ERROR`, `0 skipped`):**
  - `NEW_AL1` (`AL_VER+="1.7.7"` ở `ci.yml`), `NEW_AL2` (`AL_VER+="1.7.7"` ở `session-start.sh`), `NEW_AL2b` (`AL_VER+="$AL_VER"` ở `session-start.sh`), `NEW_AL3` (`AL_VER+="$AL_VER"` ở `dung_goi_review.sh`), `NEW_AL4` (`$AlVer += '1.7.7'` ở `chay-cong-windows.ps1`), `NEW_AL4b` (`$env:AL_VER += $AlVer`), `NEW_AL5` (`$env:AL_VER += '1.7.7'` ở `ci.yml` `shell: pwsh`), `NEW_AL6_cw_inline_hash_block` (`Noi 'ok' # <#\n$AlVer = '1.7.12'\n#>`), `NEW_AL7_cw_ps_semi_in_quote` (`$AlVer = '1.7.7;1'`), `NEW_AL7b_cw_ps_hash_in_quote` (`$AlVer = '1.7.7#2'`).
  - Kiểm không báo giả: `F02_FP_G10_ps_block_comment` (`<# $AlVer = '1.7.12' #>`) và `F02_FP_bash_eq_eq` đều `PASS(rc=0)`.
- **LỖI MỚI DO `H_B2a3` SINH RA & LỖ HỔNG CÙNG LỚP TRỰC TIẾP TRONG MÃ MỚI VIẾT (`probe_m3.py`, `ab_probe_m3.py`, `check_semantics.py`, `check_extra.py`):**
  1. **Hồi quy A/B báo động giả & lọt nối dòng nháy ngược do `(?<=[^\s;|&({,])#[^\n]*` ở `bo_khoi` (`test_khoa_thuc_te.py:63`):**
     - **Hồi quy A/B (`M3_AL6_FP_cw_hash_then_comment`):** câu lệnh PowerShell hợp lệ `Noi a#b; $AlVer = '1.7.7' # ok` (`pwsh` thật xác nhận `[1.7.7]`) — vì `#[^\n]*` ăn trọn tới hết dòng, chú thích `# ok` cuối dòng không bị cắt và `gia_tri` không còn dừng ở `#` → **`H_B2a2`: `ALLOW`**, **`H_B2a3`: `KILL(ChotDo)`** (`fails=['chay_cong_windows']`).
     - **Fail-open nối dòng nháy ngược:** `#[^\n]*` nuốt cả dấu `` ` `` cuối dòng khiến `` `\r?\n `` không khớp để nối dòng (`pwsh` thật xác nhận `TEST_HASH_BACKTICK: [1.7.12]`):
       * `M3_AL1_cw_hash_swallows_backtick`: ``Noi a#b; $AlVer `\n  = '1.7.12'`` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_AL1b_cw_hash_swallows_env_backtick`: ``Noi a#b; $env:AL_VER `\n  = '1.7.12'`` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_AL1c_ci_pwsh_hash_swallows_env_backtick`: ``Write-Output a#b; $env:AL_VER `\n  = '1.7.12'`` trong `ci.yml` (`shell: pwsh`) → **`PASS(rc=0)`**.
  2. **Mở rộng dấu phẩy `param(...)` trong `gia_tri` (`test_khoa_thuc_te.py:137`) làm lọt phép gán mảng nhiều dòng trên cả `$env:AL_VER` lẫn `$AlVer`:**
     - Mã `H_B2a3`: `(?=(?:,(?=\s*[\[$]))?\s*(?:$|[;)}]))` áp dụng đồng loạt cho mọi lời gọi `gan(..., ps=True)`, kể cả `$env:AL_VER` (vốn **không bao giờ** hợp lệ trong khối `param(...)` của PowerShell!).
     - Thực thi `pwsh` thật (`check_semantics.py`): `$x = '0'; $env:TEST_AL_VER = '1.7.7',\n  $x` đặt `$env:TEST_AL_VER` thành **`"1.7.7 0"`** (và `$AlVer = '1.7.7',\n  $x` đặt `$AlVer` thành `Object[]` `@('1.7.7', '0')`).
     - Bằng chứng full-repo (`probe_m3.py`, 3/3 sống sót `PASS rc=0`):
       * `M3_AL2_cw_comma_var_arr`: `$AlVer = '1.7.7',\n  $x` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_AL2b_cw_env_comma_var_arr`: `$env:AL_VER = $AlVer,\n  $x` trong `chay-cong-windows.ps1` → **`PASS(rc=0)`**.
       * `M3_AL2c_ci_pwsh_env_comma_var_arr`: `$env:AL_VER = '1.7.7',\n  $x` trong `ci.yml` (`shell: pwsh`) → **`PASS(rc=0)`**.
  3. **Các biến thể gán biến cùng lớp còn sót:**
     - Gán song song PowerShell (`pwsh` thật `check_extra.py` xác nhận `MULTI_VAR: AlVer=1.7.12 x=1.7.7 ; MULTI_ENV: AL_VER=1.7.12 y=1.7.7`): `M3_AL3_cw_multi_assign` (`$AlVer, $x = '1.7.12', '1.7.7'`), `M3_AL3b_cw_env_multi_assign`, `M3_AL3c_ci_pwsh_env_multi_assign` đều **`PASS(rc=0)`**.
     - Dấu gạch chéo xuôi trong đường dẫn provider PowerShell: `M3_AL4_cw_env_fwd_slash` & `M3_AL4b_ci_pwsh_env_fwd_slash` (`Set-Item Env:/AL_VER '1.7.12'`, vì `AL_PS` ở `:144` chỉ bắt `\\?` thay vì `[/\\]?`) → **`PASS(rc=0)`**.
     - Nối dòng `\` trong Bash (`dong_chay(..., ps=False)` ở `:133` không gọi `dong_logic`): `M3_AL5_ss_bash_bs_cont`, `M3_AL5b_dg_bash_bs_cont`, `M3_AL5c_ci_bash_bs_cont` (`AL_VER\\\n=1.7.12`) → **`PASS(rc=0)`**.

---

### 4.3. Kiểm hồi quy lớp đã đóng ở `ma-2` — `wp1882-r3-m1-f03` (`loi-cau-truc-ban-ke-nem-error-thay-vi-chotdo`, `P3`)

- `F03_L17_drop_moi_truong` (`ops/cong_cu.yaml` mất `moi_truong` của `actionlint`): `KILL(ChotDo)`, `fails=['ban_ke']`, `errors=[]`.
- `F03_L17b_moi_truong_list` (`moi_truong: []`): `KILL(ChotDo)`, `fails=['ban_ke']`, `errors=[]`.
- `F03_missing_entries` (`"entries"` → `"muc"`): `KILL(ChotDo)`, `15 fails`, `errors=[]`.
- **Kết luận:** không có hồi quy; lớp `f03` vẫn đóng hoàn toàn.

---

## 5. Gợi ý hướng vá theo lớp (§7 — bắt buộc 4 phần cho mỗi finding; dữ liệu tham khảo, không phải mệnh lệnh)

Đã kiểm thử cô lập hướng vá tối giản trên bản sao kho đầy đủ tại `C:\Users\ThangHD\tl-work\wp1882-bundle-m3\verify_m3_hints.py`: **chỉ tăng `+1` dòng** (`test_khoa_thuc_te.py`: `412 → 413` dòng, tổng 3 tệp **`446 / 450`** dưới trần cứng `ADR-0053`), giữ `BASE_CLEAN` xanh trên đủ 14 workflow + 8 script thật, và đóng toàn bộ **`48/49`** ca kiểm tra (tất cả `f01_m2`, `f02_m2`, `m3_f01`, `m3_f02`, `M3_PIP5_FP`, `M3_AL6_FP` đều khớp kỳ vọng; duy nhất `M3_PIP6_FP` là giới hạn fail-closed sẵn có của `dong_logic` với `#` trong nháy trước `\`).

### 5.1. Gợi ý cho `wp1882-r3-m1-f01` (`bo-tach-pip-fail-open-duong-dan-va-cu-phap`)

1. **Vá ở đâu:** `ops/tool_manager/test_khoa_thuc_te.py`, tại 3 điểm: `PS`/`bo_khoi` (`:63-74`), `lenh_pip` (`:107`), và `pip_ci` (`:161`) — đúng nơi trực tiếp định nghĩa bộ tiền xử lý PowerShell, chốt `pip` không thấy `install`, và bộ chọn nhánh `ps` cho workflow.
2. **Vá thế nào (đường rẻ nhất đóng lớp, `+0` dòng cho riêng f01):**
   - Trong `PS` (`:63`): đổi `(?<=[^\s;|&({,])#[^\n]*` → `(?<=[^\s;|&({,])#` (chỉ giữ đúng ký tự `#` dính sau từ, không nuốt phần còn lại của dòng) và đổi `@?\(` → `[@$]?\(`, đồng thời trong `bo_khoi` coi cả `@(` lẫn `$(` là mảng nhiều dòng cần trải và phải được đóng.
   - Trong `lenh_pip` (`:107`): thay `all(t in CO_AN_TOAN or t[:1] in "@$" for t in x[i + 1:])` bằng `(set(x[i + 1:]) <= CO_AN_TOAN or any(t[:1] in "@$" for t in x[i + 1:]))` — hễ lệnh `pip` (không thấy `install`) chứa bất kỳ đối số bắt đầu bằng `@` hoặc `$` nào (dù có gói đi kèm phía sau), đều từ chối fail-closed (đã quét toàn bộ 14 workflow + 8 script + `cong_cu.yaml` bằng `check_extra.py`: `0` lệnh `pip` hợp lệ không có `install` nào dùng `@`/`$`).
   - Trong `pip_ci` (`:161`): chỉ chạy thêm nhánh `ps=True` khi `run` thực sự có `@(`/`$(` ngoài chú thích đầu dòng và không dùng nối dòng Bash `\` ở cuối dòng (hoặc đọc trường `shell` của step trong `workflow()` để tránh ép `ps=True` lên step `shell: bash` thuần).
   - *Phương án kiến trúc (đắt hơn, đáng cân nhắc tại checkpoint lần 3 của `ADR-0069`):* khi chạy trên host có `pwsh`, phân tích trực tiếp cây AST của PowerShell bằng `[System.Management.Automation.Language.Parser]::ParseInput(...)` hoặc siết fail-closed thô hơn (cấm hẳn `$(`, `@a`, nối dòng nhiều kiểu trong script cài đặt) như triết lý `r351` ở `session-start.sh`.
3. **Ca test khoá nó:** bổ sung vào `test_tach_pip` và `DOT_BIEN` các phản chứng: `& pip @a 'requests==1'`, `& $PyTen @PyDau -m pip @a 'PyYAML==6.0.5'`, `CMD=install; python -m pip $CMD requests==1`, `Run 'python' $(\n '-m','pip','install','uv'\n 'PyYAML'\n)`, `Noi a#b; & $PyTen @PyDau @(\n '-m','pip','install','PyYAML==6.0.3'\n 'requests==1'\n)`, cùng đối chứng không báo giả `# @(a|b)\npython -m pip install --quiet \\\n  PyYAML==6.0.3`. Đột biến phải chết: đổi lại `any` → `all` ở `:107`, bỏ `$(` khỏi `bo_khoi`, hoặc trả lại `#[^\n]*` đều phải làm đỏ `test_tach_pip` / `A4`.
4. **Bản vá này có thể đẻ ra gì:**
   - Trải cả `$(` trong `bo_khoi` có thể báo giả (`ChotDo`) nếu một step workflow Bash (chạy qua `gan_run(..., ps=True)`) có `$(` với dấu `)` không cân bằng (vd. `case` bên trong `$(...)` không nằm trong nháy); trên 14 workflow hiện hành đã đo là `0` báo giả (`verify_m3_hints.py`).
   - Nếu `pip_ci` chỉ loại `ps=True` theo `not re.search(r"\\\s*$", r, re.M)`, một step `shell: pwsh` có chú thích kết thúc bằng `\` cùng `@(...)` sẽ không chạy nhánh `ps=True` (nhánh `ps=False` vẫn chặn các token dính dấu `,`, nhưng nên ưu tiên đọc trường `shell` của YAML step nếu có).

### 5.2. Gợi ý cho `wp1882-r3-m1-f02` (`gan-bien-al-ver-bo-lot-pwsh-va-noi-chuoi`)

1. **Vá ở đâu:** `ops/tool_manager/test_khoa_thuc_te.py`, tại `PS` (`:63`, dùng chung với `f01`), `dong_chay` (`:133`), `gan` (`:134-139`), `GAN_PS` (`:141`), `AL_PS` (`:143-144`), và `gan_cw` (`:149-151`) — đúng hàm chịu trách nhiệm tiền xử lý và bắt mọi phép gán `AL_VER`/`AlVer`.
2. **Vá thế nào (đường rẻ nhất đóng lớp, `+1` dòng so với `H_B2a3`):**
   - Bỏ `[^\n]*` ở `PS` (`:63`) để giữ riêng `#` dính sau từ: tự động chữa cả hồi quy `Noi a#b; $AlVer = '1.7.7' # ok` lẫn lỗ hổng ``Noi a#b; $AlVer `\n = '1.7.12'``.
   - Trong `dong_chay(..., ps=False)` (`:133`): gọi `dong_logic(van_ban)` trước khi lọc dòng `#` để nối dòng `\` trong Bash (`AL_VER\\\n=1.7.12`).
   - Trong `gan(...)`: tách quyền chấp nhận dấu phẩy cuối dòng `param(...)` thành cờ riêng `phay=False` (chỉ bật `phay=True` cho `AL_BIEN` trong `gan_cw`, **tắt tuyệt đối** cho `AL_PS` / `$env:AL_VER`), và siết lookahead dấu phẩy thành `(?:,(?=\s*\[))?` (chỉ nhận tham số có khai báo kiểu `[...]` nối tiếp trong `param(...)`, đồng thời cập nhật fixture `nen_cw` ở `test_bat_gan` sang `param([string]$AlVer = '1.7.7',\n[string]$K = '1')` đúng cú pháp PowerShell thật).
   - Trong `GAN_PS` (`:141`): thêm nhánh gán song song `|(?:,\s*\$\{?[\w:]+\}?)+\s*=` trong lookahead `(?=...)` để `$AlVer, $x = ...` và `$env:AL_VER, $x = ...` mang chuỗi `, $x = ...` vào giá trị và bị từ chối.
   - Trong `AL_PS` (`:144`): đổi `env:\\?AL_VER` → `env:[/\\]?AL_VER` để bắt cả `Set-Item Env:/AL_VER`.
3. **Ca test khoá nó:** bổ sung vào `test_bat_gan` và `DOT_BIEN`: ``Noi a#b; $AlVer `\n = '1.7.12'``, `$env:AL_VER = $AlVer,\n $x`, `$AlVer = '1.7.7',\n $x`, `$AlVer, $x = '1.7.12', '1.7.7'`, `$env:AL_VER, $x = '1.7.12', '1.7.7'`, `Set-Item Env:/AL_VER '1.7.12'`, `AL_VER\\\n=1.7.12`, cùng đối chứng không báo giả `Noi a#b; $AlVer = '1.7.7' # ok`. Đột biến phải chết: bật `phay=True` cho `AL_PS` hoặc bỏ nhánh gán song song phải làm đỏ `test_bat_gan` / `A4`.
4. **Bản vá này có thể đẻ ra gì:**
   - Dạng `$AlVer = '1.7.7',\n [string]'1.7.12'` (phép gán mảng ngoài `param(...)` mà phần tử sau tình cờ mở đầu bằng `[`) vẫn lọt nếu không phân biệt vùng bên trong `param(...)` với thân script; thực tế `chay-cong-windows.ps1:115` đặt `[string]$AlVer = '1.7.7'` ở cuối `param(...)` nên không có dấu phẩy — nếu bỏ hẳn `phay` (cấm dấu phẩy ở cả `AL_BIEN`), khe hở đó cũng đóng triệt để với chi phí chỉ là đổi lại nếu tương lai thêm tham số sau `$AlVer`.
   - Với `dong_logic` trong `dong_chay(..., ps=False)`: nếu một script Bash có dòng chú thích hợp lệ hoặc lệnh có `#` trong chuỗi trước `\` nối dòng cùng dòng `AL_VER`, hành vi vẫn đi theo hướng fail-closed (không fail-open).

---

## 6. Môi trường, phần chưa đo được & Vệ sinh workspace

- **Môi trường đo:** Windows (PowerShell sandbox, `"C:\Program Files\Python312\python.exe" -B`, `PYTHONDONTWRITEBYTECODE=1`, `pwsh` cục bộ kiểm ngữ nghĩa thực thi PowerShell), không gọi mạng LIVE, không chạy `scripts/tl.py --selftest` trong `C:\Users\ThangHD\tl-work\wp1882-review`.
- **Phần chưa đo được (`not_run` / `not_measured`):**
  - `python -B -m ruff check --select F,W ops/tool_manager/`: `not_run` trên máy đo Windows này vì môi trường Python 3.12 hiện tại chưa cài gói `ruff` (`No module named ruff`); cần đo bare lint trên Linux/CI có `ruff==0.15.15`.
  - Thực thi `bash` thật cho `M3_AL5` (`AL_VER\\\n=1.7.12`): `not_measured` trên sandbox Windows (`ops/bash_nen.py tim` trả `KHONG_DO_DUOC`, `rc=1`); kết luận về `AL_VER\\\n=1.7.12` dựa trên quy tắc chuẩn POSIX Shell §2.2.1 (`\<newline>` line continuation trước tokenization).
  - Thực thi cmdlet `Set-Item Env:/AL_VER` trực tiếp trong `pwsh` sandbox: `not_measured` (module `Microsoft.PowerShell.Management` không nạp được trong sandbox hạn chế); kết luận dựa trên đối chiếu đặc tả provider path của PowerShell và độ đối xứng với `env:\\?AL_VER` trong mã nguồn (`:144`).
  - Lượt chạy trên Linux (`Ubuntu 24.04`) và `ASUS` (Python 3.13): ngoài bề mặt máy đo Windows hiện tại (`not_run`).
- **Vệ sinh workspace & kiểm định biên nhận:**
  - Toàn bộ script kiểm chứng/phản chứng chỉ đặt trong `C:\Users\ThangHD\tl-work\wp1882-bundle-m3\` (`check_semantics.py`, `check_extra.py`, `probe_m3.py`, `probe_m3_results.json`, `ab_probe_m3.py`, `verify_m3_hints.py`, `ma_3_report.md`).
  - Hậu kiểm `git -C C:\Users\ThangHD\tl-work\wp1882-review status --porcelain --ignored` rỗng (`0` dòng), `HEAD` (`12526e5973800732308c80c0c0684a7c727aabd2`) và `HEAD^{tree}` (`3e8868674cdb3a0d13e03336597cae88d19526ff`) bất biến (`snapshot_ket_qua = sach`, `tep_doi_tong = 0`).
  - Tệp `C:\Users\ThangHD\tl-work\wp1882-runs-m3\8cb760ea\ket-qua.json` được kiểm hợp lệ trực tiếp bằng `.claude/dev/packet_loop.py kiem-verdict --truoc C:\Users\ThangHD\tl-work\wp1882-bundle-m3\ma_2_ket_qua.json C:\Users\ThangHD\tl-work\wp1882-runs-m3\8cb760ea\ket-qua.json`.
  - Lưu ý giới hạn (§8.2): snapshot đầu/cuối sạch chứng minh `0` delta quan sát được tại hai mốc đo dưới chế độ đọc-only và `-B` / `PYTHONDONTWRITEBYTECODE=1`.

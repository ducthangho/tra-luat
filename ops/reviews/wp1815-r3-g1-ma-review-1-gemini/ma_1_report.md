# Báo cáo Review Mã Độc Lập — `wp1815` (Lượt 1 · `ma-1`)

- **Packet:** `wp1815` (`revision: 3`, `generation: 1`, `review_class: sensitive`, PR `#1866`, Pha A — Mission `#1814`)
- **Kho đích (chỉ-đọc):** `C:\Users\ThangHD\tl-work\wp1815-review-m1`
- **Nhánh:** `agent/wp1815-r3-g1-claude`
- **Exact `HEAD` (`H_A1`):** `4d78ed593afa5a0ba5bea4dc37415aa35bcb186d`
- **Exact `tree` (`T_A1`):** `62c05a99fc61d93a7ff51377de66482947dc7cd1`
- **`base_sha`:** `6c047b9fe5294ae77abfcbb63c75e60403c38b4b` (`B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0`)
- **Đặc tả đóng băng:** `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\wp1815-r3.md` (`sha256: adac7e7ace805676da0c9449b49814cb73046001e996f0dd12f6e694cf9d11f4`)
- **Thời điểm verdict (UTC):** `2026-12-23T21:09:17Z`
- **Reviewer Identity:**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity_cli` (phiên độc lập, read-only với checkout đích)
  - `transport`: `local_cli`
- **Môi trường đo:** Windows (`win32`), Python `3.12.10` (`"C:\Program Files\Python312\python.exe" -B`, `PYTHONDONTWRITEBYTECODE=1`), `PyYAML 6.0.3`, không mạng LIVE.
- **Kết luận (`ket_luan`):** **`changes_requested`** (`0` P0, `0` P1, `2` P2, `2` P3 mở).

---

## 1. Xác minh toàn vẹn, write set, trần kích thước và phân loại ADR-0060

| Hạng mục | Lệnh đo | Mã thoát | Bằng chứng dương | Kết quả |
|---|---|---|---|---|
| Exact `HEAD` / `tree` / nhánh | `git -C C:\Users\ThangHD\tl-work\wp1815-review-m1 rev-parse HEAD 'HEAD^{tree}' --abbrev-ref HEAD` | `0` | `4d78ed593afa5a0ba5bea4dc37415aa35bcb186d`, `62c05a99fc61d93a7ff51377de66482947dc7cd1`, `agent/wp1815-r3-g1-claude` | `passed` |
| SHA-256 đặc tả `wp1815-r3.md` | Python `hashlib.sha256` | `0` | `adac7e7ace805676da0c9449b49814cb73046001e996f0dd12f6e694cf9d11f4` (khớp tuyệt đối) | `passed` |
| Write set & trần `ADR-0053` | `git -C ... diff --numstat 6c047b9f..4d78ed59` | `0` | Đúng 2 tệp: `ops/tool_manager/doi_chieu.py` (`+159/0`), `ops/tool_manager/test_doi_chieu.py` (`+286/0`); tổng `445 <= 450` dòng, `2 <= 6` tệp | `passed` |
| EOL / BOM / khoảng trắng | Python kiểm byte + `git diff --check` | `0` | `0` CRLF, `0` CR, `0` BOM, `0` trailing whitespace, `0` tab, kết thúc LF ở cả 2 tệp; `git diff --check` rỗng | `passed` |
| Phụ thuộc ngoài | Python `ast.parse` quét mọi `import`/`from` | `0` | Chỉ stdlib Python 3.12 + `yaml` (`PyYAML`); `0` import thừa (`unused_imports=[]`) | `passed` |
| `ruff check --select F,W` | `"C:\Program Files\Python312\python.exe" -B -m ruff check --select F,W ...` | `1` | `No module named ruff`; `shutil.which("ruff") is None` | `not_run` (chưa đo được do thiếu `ruff`; đã thay bổ trợ kiểm AST tĩnh `unused_imports=[]`, `trailing_ws=[]`, không thay thế `ruff`) |
| Bộ test `A1–A4` độc lập | `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s C:\Users\ThangHD\tl-work\wp1815-review-m1\ops\tool_manager -p test_doi_chieu.py -v` | `0` | `Ran 20 tests in 22.553s — OK` (`20/20 passed`, `0 failed`, `0 skipped`); đủ `21/21` đột biến `A4` đều `rc=1` với `ChotDo` và đúng tập đích; `A3` chặn `19` hàm trên `win32` | `passed` |
| Vệ sinh checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1815-review-m1 status --porcelain --ignored` | `0` | `0` dòng (cây sạch hoàn toàn, `tep_doi_tong = 0`) | `passed` |

### Phân loại theo `ADR-0060`
- **Windows (`ADR-0060` M3):** **`required`** (dừng tại bước 2 của M3: đặc tả khai tường minh `windows: required` ở `wp1815-r3.md:11`, đồng thời diff thêm tệp `.py` chứa `os.name`, `sys.platform`, `subprocess`, `encoding=`, `pathlib`).
- **`full_mutant_audit` (`ADR-0060` M9):** **bắt buộc** (diff chạm `ops/**/*.py`).

> **Lưu ý trần kích thước (`ADR-0053`):** Diff hiện là `445/450` dòng thêm (chỉ còn dư **5 dòng**). Khi vá các finding dưới đây, Executor cần giữ tổng số dòng `<= 450` (các cách vá gợi ý bên dưới đều rất gọn, chỉ cộng thêm tối đa ~2–4 dòng ròng nếu tinh gọn hợp lý).

---

## 2. Bảng lớp (`bang_lop` — `ADR-0068` Q1)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Tóm tắt nguyên nhân gốc |
|---|---|---|---|---|
| `fstat-check-after-read` | `wp1815-r3-m1-f01` | `mo` | `P2` | `_doc_anh` lấy `dau = os.fstat(...)` trước `f.read()` nhưng trì hoãn kiểm `S_ISREG(dau.st_mode)` và đồng nhất `(dev, ino, size, mtime_ns)` tới SAU `f.read()`, đồng thời chưa đóng `fd` nếu `os.fdopen` ném lỗi; test `test_tep_doi_giua_chung` lại khóa cứng hành vi đọc xuyên `fstat1` sai. |
| `test-stdout-buffer-unflushed` | `wp1815-r3-m1-f02` | `mo` | `P2` | `Goc.chay` đọc `ra.buffer.getvalue()` mà không gọi `ra.flush()`, làm mù hoàn toàn mọi ghi vào lớp văn bản `sys.stdout` (khiến ca kiểm `-h` và phát hiện rác stdout bị rỗng răng). |
| `yaml-duplicate-nan-key` | `wp1815-r3-m1-f03` | `mo` | `P3` | `_BoNapChat.compose_mapping_node` kiểm trùng khóa bằng `len(set(khoa)) == len(khoa)` bỏ lọt khóa trùng `!!float nan` (và `.nan` + `!!float nan` hoặc `!!set`) do `nan != nan` với các đối tượng `float('nan')` riêng biệt. |
| `test-contract-coverage-gaps` | `wp1815-r3-m1-f04` | `mo` | `P3` | Bộ kiểm thử `A1–A3` còn hai khoảng mù đột biến đã chứng minh: bỏ `NFC` lớp ngoài trong `NFC(casefold(NFC(tên)))` sống sót (`rc=0`), và lời gọi `os.system` bị nuốt ở nhánh lỗi đọc bản kê (`cong_cu.doc_ban_ke`) sống sót (`rc=0`). |

*`ĐỐI CHIẾU LƯỢT TRƯỚC`: rỗng (`doi_chieu: []`) vì đây là lượt review mã đầu tiên (`luot: 1`).*

---

## 3. Chi tiết các Finding (kèm quét cả lớp và bằng chứng chạy được)

### Finding `wp1815-r3-m1-f01` — `fstat-check-after-read` (**P2**)

- **Vị trí:**
  - `ops/tool_manager/doi_chieu.py:45-58` (`_doc_anh`)
  - `ops/tool_manager/test_doi_chieu.py:149-164` (`A2.test_tep_doi_giua_chung`)
- **Căn cứ đặc tả (`wp1815-r3.md`):**
  - `F02`: *"Loại symlink, thư mục, FIFO và thiết bị bằng lstat và stat.S_ISREG trước khi mở, kiểm lại fstat trên handle. Đọc đúng một lần thành bytes bất biến mỗi đầu vào, so định danh thiết bị và inode, kích thước và mtime_ns trước mở, trên handle trước và sau đọc, và lstat sau đọc, sai khác hoặc độ dài không khớp thì invalid_input."*
  - `F01`: *"Đóng mọi file bằng context manager."*
- **Cơ chế lỗi:**
  1. Trong `_doc_anh(duong)`:
     ```python
     truoc = os.lstat(duong)
     _doi(stat.S_ISREG(truoc.st_mode), "không phải tệp thường")
     with os.fdopen(os.open(duong, CO_MO), "rb") as f:
         dau = os.fstat(f.fileno())
         du_lieu = f.read()
         cuoi = os.fstat(f.fileno())
     sau = os.lstat(duong)
     vet = {(stat.S_IFMT(s.st_mode), s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns) for s in (truoc, dau, cuoi, sau)}
     ```
     Hàm gọi `dau = os.fstat(f.fileno())` trước `f.read()`, nhưng **không kiểm `stat.S_ISREG(dau.st_mode)` và khớp vết với `truoc` trước khi gọi `f.read()`**. Nếu đường dẫn đổi sang FIFO/thiết bị/tệp khác giữa `lstat` và `os.open` (đặc biệt trên Windows nơi `O_NOFOLLOW` không tồn tại nên `CO_MO` mang `0`), `f.read()` vẫn chạy không giới hạn (có thể treo vĩnh viễn trên FIFO/device hoặc đọc tràn bộ nhớ) trước khi `vet` được kiểm sau đó.
  2. Tương tác với test: `test_tep_doi_giua_chung:163` hiện khẳng định `self.assertEqual(dem, {"lstat": 2, "fstat": 2})` cho cả các ca sai ở `("fstat", 1)` (kể cả `st_mode`), vô tình khóa cứng hành vi không fail-fast trước `f.read()`.
  3. Cùng lớp bảo vệ tài nguyên handle trong `_doc_anh`: `os.fdopen(os.open(duong, CO_MO), "rb")` không bảo vệ `fd` bằng `os.close(fd)` nếu `os.fdopen` ném ngoại lệ sau khi `os.open` đã trả `fd` hợp lệ.
- **Quét cả lớp trên toàn bộ 2 tệp:**
  - Mọi thao tác mở tệp OS đều đi qua `_doc_anh` (`_doc_ban_ke` và `_doc_quan_sat` đều ủy quyền vào đây).
  - `io.StringIO(van_ban)` trong `_doc_ban_ke:94` đã dùng `with` và không giữ OS descriptor (đã xác minh `closed=True` ở cả nhánh thành công lẫn lỗi).
- **Bằng chứng chạy được (đo bằng `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\verify_hypotheses.py` trên exact HEAD `4d78ed59...`):**
  - Mock `os.fstat` trả `st_mode = stat.S_IFIFO | 0o600` và theo dõi `FileIO.read()`:
    `4. fstat1=S_IFIFO raised: tệp đổi trong lúc đọc read_called BEFORE reject: [True]`
  - Chứng minh dương tính: dù `fstat` trên handle đã báo `S_IFIFO` (không phải tệp thường), `_doc_anh` vẫn gọi `f.read()` trước khi từ chối.
- **Hướng vá theo lớp:**
  - Trong `_doc_anh`: tách hàm lấy dấu vết `v = lambda s: (stat.S_IFMT(s.st_mode), s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)`, kiểm `_doi(v(dau) == v(truoc), "tệp đổi trong lúc đọc")` ngay sau `dau = os.fstat(f.fileno())` và TRƯỚC `du_lieu = f.read()` (vì `truoc` đã qua `S_ISREG`, điều kiện `v(dau) == v(truoc)` đồng thời chứng nhận `S_ISREG(dau.st_mode)` và khớp `(dev, ino, size, mtime_ns)`). Gói `fd = os.open(...)` với `try: f = os.fdopen(fd, "rb") except BaseException: os.close(fd); raise`.
  - Trong `test_tep_doi_giua_chung`: với ca lệch ở `("fstat", 1)`, khẳng định fail-fast `dem == {"lstat": 1, "fstat": 1}` và `read()` không bị gọi; với các ca lệch ở `("fstat", 2)`, `("lstat", 2)` và sai `st_size` đồng loạt vẫn giữ `dem == {"lstat": 2, "fstat": 2}`.

---

### Finding `wp1815-r3-m1-f02` — `test-stdout-buffer-unflushed` (**P2**)

- **Vị trí:** `ops/tool_manager/test_doi_chieu.py:52-63` (`Goc.chay`)
- **Căn cứ đặc tả & kỷ luật kiểm thử:**
  - `wp1815-r3.md` `F05` & `A2`: mọi đầu vào/đối số sai (gồm `-h`) chỉ được xuất đúng `{"error":"invalid_input"}\n` ra stdout, stderr rỗng.
  - `CLAUDE.md`: *"Ca có MẶT khác ca có ĐO."*
- **Cơ chế lỗi:**
  ```python
  ra, err = io.TextIOWrapper(io.BytesIO(), encoding="cp1258"), io.StringIO()
  ...
  with bo_chan() as self.dem, contextlib.redirect_stdout(ra), contextlib.redirect_stderr(err):
      ...
  self.assertEqual((builtins.open, sys.path, dict(os.environ)), truoc)
  return ma, ra.buffer.getvalue(), err.getvalue()
  ```
  `Goc.chay` không gọi `ra.flush()` trước khi đọc `ra.buffer.getvalue()`. Mọi dữ liệu ghi qua lớp văn bản `sys.stdout` (như `print(...)` hoặc `argparse` in trợ giúp khi `add_help=True`) nằm lại trong bộ đệm của `TextIOWrapper` và bị bỏ qua hoàn toàn khi `ra.buffer.getvalue()` trả về. Hệ quả là ca kiểm `"-h"` trong `test_doi_so_va_vung_loi` hoàn toàn rỗng răng với lỗi quên `add_help=False`, và toàn bộ `A1–A3` (phần chạy trong tiến trình) mù trước các lệnh `print()` lọt ra stdout.
- **Quét cả lớp trên toàn bộ 2 tệp:**
  - `err` trong `Goc.chay` là `io.StringIO()` (không có lớp buffer tách rời, `.getvalue()` đọc ngay mọi ký tự đã ghi).
  - Các lệnh gọi `subprocess.run(..., capture_output=True)` trong `test_goi_ngoai` và `A4` thu trực tiếp pipe của tiến trình con nên không bị lỗi này.
  - Chỉ duy nhất `Goc.chay` dùng `io.TextIOWrapper(io.BytesIO(), ...)` mà thiếu `ra.flush()`.
- **Bằng chứng chạy được (đo trên bản sao độc lập trong `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\verify_hypotheses.py` và `verify_fixes_proof.py`):**
  1. Đột biến `doi_chieu.py:142` `add_help=False` → `add_help=True`:
     - CLI thật (`python -B doi_chieu.py -h`): `rc=3`, `stdout=b'{"error":"invalid_input"}\nusage: doi_chieu.py [-h] --catalog CATALOG --observed OBSERVED\r\n\r\noptions:\r\n  -h, --help      ...'` (hỏng định dạng JSON + sinh CRLF).
     - `unittest test_doi_chieu.A2.test_doi_so_va_vung_loi`: **`rc=0` (VẪN XANH)**.
  2. Đột biến `doi_chieu.py:155` chèn `print("NOISE");` trước `return _xuat(*_doi_chieu(ke, qs))`:
     - `unittest test_doi_chieu.A1`: **`rc=0` (VẪN XANH)**.
  3. Đối chứng vá: thêm `ra.flush()` trước `return ma, ra.buffer.getvalue(), err.getvalue()` → cả hai đột biến `add_help=True` và `print("NOISE")` lập tức **ĐỎ (`rc=1`)**.
- **Hướng vá theo lớp:**
  - Thêm `ra.flush()` trước khi đọc `ra.buffer.getvalue()` trong `Goc.chay` (tốt hơn là đóng/flush trong cùng hàm trước khi return).

---

### Finding `wp1815-r3-m1-f03` — `yaml-duplicate-nan-key` (**P3**)

- **Vị trí:** `ops/tool_manager/doi_chieu.py:30-34` (`_BoNapChat.compose_mapping_node`)
- **Căn cứ đặc tả (`wp1815-r3.md`):**
  - Hợp đồng: *"Không chấp nhận trùng khóa JSON/YAML"*.
- **Cơ chế lỗi:**
  ```python
  khoa = [self.construct_object(k, deep=True) for k, _ in nut.value]
  _doi(len(set(khoa)) == len(khoa), "khóa YAML trùng")
  ```
  Trong PyYAML `6.0.3`, `SafeConstructor.construct_yaml_float` chỉ tái dùng singleton `self.nan_value` cho dạng `.nan`/`.NaN`/`.NAN`; với nhãn tường minh `!!float nan` nó gọi `float(value)` và tạo ra một đối tượng `float('nan')` mới mỗi lần. Vì trong Python `nan != nan` và hai đối tượng mới khác nhau về `is`, `set(khoa)` giữ cả hai phần tử (`len(set(khoa)) == len(khoa)`), cho phép lọt mapping YAML (hoặc `!!set`) chứa nhiều khóa `NaN` trùng nhau ở mọi mapping ngoài tập tên `cong_cu`.
- **Quét cả lớp trên toàn bộ 2 tệp:**
  - JSON (`_cap_khong_trung`): mọi khóa object JSON đều là `str` (luôn phản xạ `x == x`), không bị ảnh hưởng.
  - YAML (`_BoNapChat.compose_mapping_node`): đã kiểm mọi kiểu khóa băm được mà `SafeLoader` dựng (`None`, `bool`, `int`, `float`, `str`, `bytes`, `date`/`datetime`):
    - `1` vs `true`, `0` vs `false`, `1` vs `1.0`, `null` vs `~`, `yes` vs `true`, `0.0` vs `-0.0`, `.inf` vs `!!float +inf`, `.nan` vs `.NaN` đều đã bị `set(khoa)` chặn đúng (`invalid_input`).
    - Duy nhất `float('nan')` qua `!!float nan` (và cặp `.nan` + `!!float nan`, kể cả trong `!!set`) vi phạm tính phản xạ `x == x` và vượt qua `set(khoa)`.
- **Bằng chứng chạy được (đo trực tiếp trên CLI của exact HEAD `4d78ed59...` qua `verify_hypotheses.py`):**
  1. Bản kê chứa `extra:\n  !!float nan: 1\n  !!float nan: 2\n`:
     - CLI thật trả **`rc=0`**, `stdout=b'{"rows":[{"key":"a","observed":"1","pin":"1","status":"match"}],"schema_version":1}\n'`, `stderr=b''` (đáng lẽ `rc=3`, `{"error":"invalid_input"}\n`).
  2. Bản kê chứa `extra:\n  .nan: 1\n  !!float nan: 2\n`:
     - CLI thật trả **`rc=0`** (đáng lẽ `rc=3`).
- **Hướng vá theo lớp:**
  - Dùng sentinel `_NAN = object()` ở mức module và chuẩn hóa khóa trước khi đưa vào `set`:
    `khoa = [_NAN if isinstance(x, float) and x != x else x for x in (self.construct_object(k, deep=True) for k, _ in nut.value)]`
  - Thêm ca hồi quy vào `test_trung_khoa`.

---

### Finding `wp1815-r3-m1-f04` — `test-contract-coverage-gaps` (**P3**)

- **Vị trí:**
  - `ops/tool_manager/test_doi_chieu.py:105` (`A2.test_trung_khoa`)
  - `ops/tool_manager/test_doi_chieu.py:232-235` (`A3.test_goi_ngoai`)
- **Căn cứ đặc tả (`wp1815-r3.md`):**
  - Hợp đồng: *"Khóa so sánh tên là NFC(casefold(NFC(tên))), chỉ cấm va chạm bên trong từng tập."*
  - `A3`: *"Trong tiến trình test, cài chặn trước khi nạp mới cả module lệnh và cong_cu, giữ qua đường thành công và lỗi. ... Đường sản phẩm phải có số đếm bằng 0 kể cả khi nuốt ngoại lệ."*
- **Cơ chế lỗi (2 khoảng mù trong cùng lớp độ phủ kiểm thử hợp đồng):**
  1. **Thiếu phép thử khóa `NFC` lớp ngoài của `NFC(casefold(NFC(tên)))`:** `doi_chieu.py:72` cài đặt đúng công thức 3 bước, nhưng trong `test_trung_khoa:105` 4 cặp `("a","A")`, `("\u00e9","e\u0301")`, `("\u00df","SS")`, `("\u1fb4","\u03b1\u0345\u0301")` chỉ giết được đột biến bỏ `NFC` lớp trong (`drop_inner_nfc`) chứ **không giết được đột biến bỏ `NFC` lớp ngoài** (`unicodedata.normalize("NFC", ten).casefold()`).
  2. **Thiếu khẳng định `self.dem == {}` trên nhánh lỗi đọc bản kê (`_doc_ban_ke` / `cong_cu.doc_ban_ke`):** `Goc.chay` gắn `bo_chan()` cho mọi ca nhưng không kiểm `self.dem == {}`; chỉ `test_goi_ngoai` kiểm `self.dem == {}` và vòng lặp `for q, ma in ((QS, 0), ("{", 3)):` chỉ thử bản kê hợp lệ + quan sát hợp lệ/lỗi, chưa thử nhánh lỗi bản kê.
- **Quét cả lớp (kiểm thử đột biến mở rộng ngoài `A4` bằng `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\mutant_audit.py`):**
  - Chạy `33` đột biến độc lập bổ sung ngoài `21` đột biến có sẵn của `A4`: `27/33` bị giết; trong `6` đột biến sống sót:
    - `3` là tương đương / phòng thủ tầng hai: `drop_merge_check` (đã bị `SafeLoader.construct_object` bác `ConstructorError` trên `tag:yaml.org,2002:merge`), `drop_O_BINARY` (đã đo trên Windows: CPython 3.12 `os.fdopen(fd, "rb")` tự đặt `_O_BINARY` nên tệp CRLF vẫn `rc=0`), `drop_parse_constant` (schema JSON quan sát cấm hoàn toàn kiểu `float` ở mọi trường).
    - `1` thuộc finding `wp1815-r3-m1-f02` (`add_help_true` do thiếu `ra.flush()`).
    - `2` là hai khoảng mù của finding này: `drop_outer_nfc` và `swallowed_system_in_cat_err_only`.
- **Bằng chứng chạy được (đo qua `mutant_audit.py` và `verify_hypotheses.py`):**
  1. Đột biến `doi_chieu.py:72` thành `unicodedata.normalize("NFC", ten).casefold()` → `unittest A1 A2 A3` trả **`rc=0` (SURVIVED)**.
     - Cặp đối chứng chứng minh sự khác biệt thật: `x = "\u0390"`, `y = "\u0399\u0308\u0301"`:
       `casefold(NFC(x)) == '\u03b9\u0308\u0301' != '\u03ca\u0301' == casefold(NFC(y))`, trong khi `NFC(casefold(NFC(x))) == '\u0390' == NFC(casefold(NFC(y)))`.
  2. Đột biến `doi_chieu.py:96` chèn `try: os.system("echo x") except Exception: pass` trong nhánh `except SystemExit:` của `cong_cu.doc_ban_ke(duong)` → `unittest A1 A2 A3` trả **`rc=0` (SURVIVED)**.
- **Hướng vá theo lớp (tốn `0` dòng thêm):**
  - Thêm `("\u0390", "\u0399\u0308\u0301")` vào tuple trong `test_trung_khoa:105`.
  - Mở rộng vòng lặp `test_goi_ngoai:232` sang cả nhánh lỗi bản kê: `for kk, q, ma in ((k, QS, 0), (k, "{", 3), (k.replace("probe:", "prob:"), QS, 3)):`.

---

## 4. Ma trận kiểm định `F01–F06` và `A1–A4` (độc lập bởi Reviewer)

Tập lệnh phản chứng độc lập đặt ngoài repo review tại:
- `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\verify_ma1.py` (`189/189 passed`, `0 failed`, `rc=0`)
- `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\mutant_audit.py` (`33` đột biến ngoài `A4`: `27 killed`, `3 equivalent`, `3 real gaps`)
- `C:\Users\ThangHD\tl-work\wp1815-bundle-m1\verify_hypotheses.py` & `verify_fixes_proof.py` (tái hiện dương tính từng finding)

| Mục | Nội dung kiểm định | Kết quả | Ghi chú / Liên kết Finding |
|---|---|---|---|
| `F01` | Vùng bắt lỗi giới hạn ở parse đối số + đọc/kiểm 2 đầu vào (kể cả `doc_ban_ke`); không bắt `KeyboardInterrupt`; lỗi nạp `ops/cong_cu.py` (thiếu/lỗi cú pháp) & lỗi nội bộ `_doi_chieu` ồn ào (`rc=1`, stdout rỗng); đóng file bằng `with` | **Có lỗi biên** | Đạt phần vùng bắt lỗi, `KeyboardInterrupt`, cô lập `_nap_cong_cu` và đóng `StringIO`; còn điểm rò `fd` lý thuyết nếu `os.fdopen` ném lỗi (ghi cùng `wp1815-r3-m1-f01`). |
| `F02` | `lstat` + `S_ISREG` trước mở; `fstat` trước/sau đọc; `lstat` sau đọc; so `(S_IFMT, st_dev, st_ino, st_size, st_mtime_ns)` & `len(data) == st_size`; không mở lại đường dẫn; thử `NUL` & junction thật trên Windows | **Chưa đóng trọn** | Chặn tốt `NUL`, junction, thư mục, symlink/FIFO mô phỏng, và đọc đúng 1 lần; nhưng `dau = os.fstat(...)` chưa được kiểm TRƯỚC `f.read()` (`wp1815-r3-m1-f01`). |
| `F03` | Nạp `ops/cong_cu.py` bằng `spec_from_file_location`, `__name__ == "_tl_cong_cu_isolated" != "__main__"`, không sửa `sys.path`/`sys.modules`/`os.environ`/`builtins.open`; `_open_rieng` chỉ nhận `(duong_ke, encoding="utf-8")`, từ chối `Path`/`mode="r"`/sai encoding; `StringIO` đóng ở cả nhánh ok & lỗi | **Đạt** | Đã xác minh thực thi toàn bộ điều kiện F03 (cả nhánh thành công và nhánh lỗi `doc_ban_ke`). |
| `F04` & `A3` | Chặn `socket.{socket.connect, socket.connect_ex, create_connection, getaddrinfo}`, `subprocess.Popen`, `os.{system, startfile, spawn*, exec*, posix_spawn*}` không dùng `create=True`; đối chứng dương tạo dấu được; đối chứng `subprocess.run` → `Popen` và `create_connection` → `getaddrinfo`; 2 đột biến nuốt ngoại lệ trong `A4` đỏ đúng `goi_ngoai`; đối chiếu `ops/cong_cu.yaml` thật (`actionlint=1.7.7`, `jsonschema=4.26.0`, `PyYAML=None`, ...) | **Có khoảng mù nhỏ ở test** | Sản phẩm không gọi mạng/tiến trình; `test_goi_ngoai` cần thêm nhánh lỗi bản kê để đóng `self.dem == {}` trên đủ hai nhánh lỗi (`wp1815-r3-m1-f04`). |
| `F05` | Mã thoát `0/2/3`, ưu tiên `drift (2) > missing|unknown (3) > 0`; stdout UTF-8 + đúng 1 LF trên Windows kể cả dưới `PYTHONIOENCODING=cp1252` & `PYTHONUTF8=0` và đầu vào CRLF; stderr rỗng khi đầu vào sai và khi regex sinh `FutureWarning` | **Sản phẩm đạt · Test có lỗ hổng** | CLI thật đạt đủ F05; harness `Goc.chay` trong `test_doi_chieu.py` thiếu `ra.flush()` nên bỏ sót ghi văn bản ra `sys.stdout` (`wp1815-r3-m1-f02`). |
| `F06` & `A2 Unicode` | Cấm BOM, UTF-8 strict (gồm raw WTF-8 `\xed\xa0\x80`); kiểm đệ quy không đệ quy-stack mọi `str` (khóa + giá trị lồng kể cả `probe.ten`, `probe.lenh`, `probe.regex`, `!!omap`, `!!pairs`, `!!set`); cấm `\uD800`, `\U0000D800`, `\uDC00`, `\uD83D\uDE00` phía YAML và surrogate đơn/đảo phía JSON; nhận `U+1F600` thật, `\U0001F600` YAML & cặp `\uD83D\uDE00` JSON; cấm anchor/alias/merge key `<<` và trùng khóa | **Có lỗi biên YAML & khoảng mù test** | Miền chuỗi F06 và cấm anchor/alias/merge đạt vững; còn lỗ hổng khóa trùng `!!float nan` (`wp1815-r3-m1-f03`) và thiếu ca giết `drop_outer_nfc` (`wp1815-r3-m1-f04`). |
| `A1–A4` | `python -B -m unittest discover -s ops/tool_manager -p test_doi_chieu.py -v` trên Windows | **20/20 passed, 0 skipped** | Đủ 21 đột biến `A4` (`rc=1`, `ChotDo`, không `ERROR`, không `skipped`). Phần chưa đo được trên máy này: chạy lại `A4` trên Linux (và `ruff`). |

---

## 5. Tổng hợp tách riêng kết quả đo (`AGENTS.md` §5)

- **`passed`:**
  - Xác minh Git integrity (`HEAD`, `HEAD^{tree}`, `base_sha`, `diff --numstat`, `diff --check`, `status --porcelain --ignored`).
  - Xác minh `wp1815-r3.md` SHA-256, EOL/BOM/whitespace, phụ thuộc stdlib + `PyYAML`.
  - Bộ test `A1–A4`: `20/20` tests (`0` lỗi, `0` bỏ qua), `21/21` đột biến `A4` đỏ đúng đích trên Windows.
  - Bộ kiểm chứng phản chứng độc lập `verify_ma1.py`: `189/189` checks.
- **`failed` (tìm ra finding):**
  - `verify_hypotheses.py` & `mutant_audit.py` tái hiện dương tính 4 finding mở: `wp1815-r3-m1-f01` (P2), `wp1815-r3-m1-f02` (P2), `wp1815-r3-m1-f03` (P3), `wp1815-r3-m1-f04` (P3).
- **`skipped`:** `0`.
- **`not_run` (chưa đo được trong môi trường này):**
  - `ruff check --select F,W` (không cài `ruff` trong Python 3.12 cục bộ).
  - Chạy `A4` trên nền Linux (phiên này chỉ đo trên Windows; `symlink`/`FIFO` thật cấp POSIX chỉ có nhánh thực trên POSIX, trên Windows chỉ chạy phần mô phỏng `os.lstat` cộng thêm kiểm thử `NUL` và directory junction thật).
  - `scripts/tl.py --selftest` (bị cấm tường minh trong chỉ thị vệ sinh workspace của phiên review read-only này).

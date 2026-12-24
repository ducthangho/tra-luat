# Báo cáo Review Mã Độc Lập — `wp1815` (Lượt 2 · `ma-2`)

- **Packet:** `wp1815` (`revision: 3`, `generation: 1`, `review_class: sensitive`, PR `#1866`, Pha A — Mission `#1814`)
- **Kho đích (chỉ-đọc):** `C:\Users\ThangHD\tl-work\wp1815-review-m1`
- **Nhánh:** `agent/wp1815-r3-g1-claude`
- **Exact `HEAD` (`H_A3`):** `e74e8818191fc1cc8d9c8b628002ebe1b28f73f4`
- **Exact `tree` (`T_A3`):** `f4c61b589da99580b269f1dd9a2fd8e52594a1f6`
- **`base_sha`:** `6c047b9fe5294ae77abfcbb63c75e60403c38b4b` (`B0 = 30866b0807c382ffc6df4141e51f3938b1680bb0`)
- **Lượt tiền nhiệm (`ma-1`):** `4d78ed593afa5a0ba5bea4dc37415aa35bcb186d` (`ma_1_ket_qua.json`, `2026-12-23T21:09:17Z`, `4` findings `wp1815-r3-m1-f01..f04`)
- **Đặc tả đóng băng:** `C:\Users\ThangHD\tl-work\wp1815-bundle-m2\wp1815-r3.md` (`sha256: adac7e7ace805676da0c9449b49814cb73046001e996f0dd12f6e694cf9d11f4`)
- **Thời điểm verdict (UTC):** `2026-12-24T02:48:20Z`
- **Reviewer Identity (`docs/PROTOCOL_DA_PHIEN.md` & `ops/KE_HOACH_THI_CONG_DA_PROVIDER.md`):**
  - `provider`: `google_antigravity`
  - `model_family`: `gemini`
  - `execution_surface`: `antigravity`
  - `transport`: `machine/local`
  - `independent_from_executor_session`: `true` (phiên độc lập, read-only với checkout đích; toàn bộ tập lệnh phản chứng đặt ngoài checkout tại `C:\Users\ThangHD\tl-work\wp1815-bundle-m2`)
- **Môi trường đo:** Windows (`win32`), Python `3.12.10` (`"C:\Program Files\Python312\python.exe" -B`, `PYTHONDONTWRITEBYTECODE=1`), `PyYAML 6.0.3`, không mạng LIVE.
- **Kết luận (`ket_luan`):** **`approve`** (`0` P0, `0` P1, `0` P2, `0` P3 còn mở; `4/4` finding lượt `ma-1` được xác nhận **`ĐÃ VÁ THẬT`** bằng thực nghiệm độc lập trên exact `H_A3`).

---

## 1. Xác minh toàn vẹn, write set, trần kích thước và phân loại ADR-0060

| Hạng mục | Lệnh đo | Mã thoát | Bằng chứng dương | Kết quả |
|---|---|---|---|---|
| Exact `HEAD` / `tree` / nhánh | `git -C C:\Users\ThangHD\tl-work\wp1815-review-m1 rev-parse HEAD 'HEAD^{tree}' --abbrev-ref HEAD` | `0` | `e74e8818191fc1cc8d9c8b628002ebe1b28f73f4`, `f4c61b589da99580b269f1dd9a2fd8e52594a1f6`, `agent/wp1815-r3-g1-claude` | `passed` |
| Chuỗi tổ tiên Git | `git -C ... merge-base --is-ancestor` (`B0 <= base_sha <= H_A1 <= H_A3`) | `0` | `rc=0` cho cả 3 quan hệ tổ tiên; 2 commit vá trên `H_A1`: `36baf8f9a`, `e74e88181` | `passed` |
| SHA-256 đặc tả `wp1815-r3.md` | Python `hashlib.sha256` | `0` | `adac7e7ace805676da0c9449b49814cb73046001e996f0dd12f6e694cf9d11f4` (khớp tuyệt đối) | `passed` |
| Write set & trần `ADR-0053` | `git -C ... diff --numstat 6c047b9fe5294ae77abfcbb63c75e60403c38b4b..e74e8818191fc1cc8d9c8b628002ebe1b28f73f4` | `0` | Đúng 2 tệp: `ops/tool_manager/doi_chieu.py` (`+161/0`, `7380` B), `ops/tool_manager/test_doi_chieu.py` (`+289/0`, `20233` B); tổng `450 <= 450` dòng thêm, `2 <= 6` tệp | `passed` |
| EOL / BOM / khoảng trắng | Python kiểm byte trực tiếp trên checkout + `git diff --check` | `0` | `0` CRLF, `0` CR, `0` BOM, `0` trailing whitespace, `0` tab, kết thúc LF ở cả 2 tệp; `git diff --check` rỗng (`b''`) | `passed` |
| Phụ thuộc ngoài & import thừa | Python `ast.parse` quét toàn bộ `import`/`from` | `0` | Chỉ stdlib Python 3.12 + `yaml` (`PyYAML`); `unused_imports={}` ở cả 2 tệp | `passed` |
| `ruff check --select F,W` | `shutil.which("ruff")` | `—` | `ruff` không được cài trong môi trường cục bộ (`None`) | `not_run` (chưa đo được do thiếu công cụ; kiểm AST tĩnh bổ trợ không thay thế `ruff`) |
| Bộ test `A1–A4` độc lập | `"C:\Program Files\Python312\python.exe" -B -m unittest discover -s C:\Users\ThangHD\tl-work\wp1815-review-m1\ops\tool_manager -p test_doi_chieu.py -v` | `0` | `Ran 20 tests in 30.801s — OK` (`20/20 passed`, `0 failed`, `0 skipped`); đủ `27/27` đột biến `A4` (`rc=1`, `ChotDo`, đúng tập đích, `0 ERROR`); `A3` chặn `19` hàm thật trên `win32` | `passed` |
| Kiểm tra schema `verdict_lop.v1` | `.claude/dev/packet_loop.py kiem-verdict <ket-qua.json> --truoc ma_1_ket_qua.json` | `0` | `kiem-verdict HỢP LỆ: wp1815 ma-2 ket_luan=approve` | `passed` |
| Vệ sinh checkout chỉ-đọc | `git -C C:\Users\ThangHD\tl-work\wp1815-review-m1 status --porcelain --ignored` | `0` | `0` dòng (`b''`, cây sạch hoàn toàn, `tep_doi_tong = 0`) | `passed` |

> **Ghi chú kỹ thuật về bản chiếu patch trong gói bundle:** Hai tệp `diff_base_to_ha3.patch` (`29919` B) và `diff_ha1_to_ha3.patch` (`14437` B) trong `wp1815-bundle-m2` bị chuyển mã/EOL do công cụ đóng gói trên Windows so với `git diff` nguyên byte (`28460` B và `13874` B). Reviewer đã đọc và đo trực tiếp trên cây checkout chỉ-đọc tại exact `HEAD = e74e8818191fc1cc8d9c8b628002ebe1b28f73f4`, `tree = f4c61b589da99580b269f1dd9a2fd8e52594a1f6` (cả 2 tệp nguồn đều UTF-8 chuẩn, `0` CRLF, `0` BOM).

### Phân loại theo `ADR-0060`
- **Windows (`ADR-0060` M3):** **`required`** (dừng tại bước 2 của M3 theo đúng thứ tự: đặc tả khai tường minh `windows: required` tại `wp1815-r3.md:11`, đồng thời diff thêm mã `.py` dùng `os.name`, `sys.platform`, `subprocess`, `encoding=`, `pathlib`).
- **`full_mutant_audit` (`ADR-0060` M9):** **bắt buộc** (diff chạm `ops/**/*.py`).

---

## 2. ĐỐI CHIẾU LƯỢT TRƯỚC (`ma-1` → `ma-2` · `ADR-0068` Q1 & PROTOCOL §8/§8.3)

Tất cả phép đo đối chiếu bên dưới do Reviewer tự viết và chạy độc lập trên exact `H_A3` (`e74e8818191fc1cc8d9c8b628002ebe1b28f73f4`) bằng `C:\Users\ThangHD\tl-work\wp1815-bundle-m2\verify_ma2.py` (`55/55` checks `PASS`, `31/33` đột biến mở rộng bị giết, `2/33` tương đương toán học) và bộ `A1–A4` gốc (`20/20` tests, `27/27` đột biến `A4`).

| `finding_id_truoc` | `class_slug` | Mức `ma-1` | Nhãn đối chiếu | Tóm tắt bằng chứng tự đo trên `H_A3` |
|---|---|---|---|---|
| `wp1815-r3-m1-f01` | `fstat-check-after-read` | `P2` | **`ĐÃ VÁ THẬT`** | `_doc_anh` kiểm `_vet(dau) == _vet(truoc)` TRƯỚC `f.read()` và đóng `fd` bằng `os.close(fd)` khi `os.fdopen` ném lỗi; `8/8` phản chứng `fstat1` lệch (`S_IFIFO`/`S_IFCHR`/`S_IFDIR`/`S_IFLNK`/`dev`/`ino`/`size`/`mtime_ns`) dừng trước `read()` (`events=['lstat','fstat','close']`), `3/3` lỗi `os.fdopen` (`OSError`/`MemoryError`/`KeyboardInterrupt`) gọi đúng `os.close(fd)` và bảo toàn `KeyboardInterrupt`; `9/9` đột biến `_vet`/`dau`/`cuoi`/`sau` + `2/2` đột biến `A4` đều đỏ đúng đích. |
| `wp1815-r3-m1-f02` | `test-stdout-buffer-unflushed` | `P2` | **`ĐÃ VÁ THẬT`** | `Goc.chay` gọi `ra.flush()` trước `ra.buffer.getvalue()`; đột biến `add_help=True` bị giết ở `doi_so_va_vung_loi` (`A4`, `rc=1`, `ChotDo`), đột biến `print("NOISE")` nhánh thành công/lỗi và `sys.stdout.write("X")` không `\n` đều bị giết (`rc=1`, `ChotDo`, `9–11` ca đỏ). |
| `wp1815-r3-m1-f03` | `yaml-duplicate-nan-key` | `P3` | **`ĐÃ VÁ THẬT`** | `_BoNapChat.compose_mapping_node` quy mọi `float` NaN về sentinel `_NAN = object()`; `7/7` phản chứng trùng NaN (`!!float nan` + `!!float nan`, `.nan` + `!!float nan`, `-nan`/`+nan`, `NaN`/`NAN`, `!!set` trùng NaN, mapping lồng) đều trả đúng `(3, b'{"error":"invalid_input"}\n', b'')`; đơn khóa `!!float nan` vẫn hợp lệ (`rc=0`); đột biến bỏ `_NAN` bị giết ở `trung_khoa` (`A4`, `rc=1`, `ChotDo`). |
| `wp1815-r3-m1-f04` | `test-contract-coverage-gaps` | `P3` | **`ĐÃ VÁ THẬT`** | `test_trung_khoa` thêm cặp `("\u0390", "\u0399\u0308\u0301")` (cả YAML lẫn JSON) giết đột biến bỏ `NFC` lớp ngoài (`A4`, `rc=1`, `trung_khoa`, `ChotDo`) lẫn bỏ `NFC` lớp trong và bỏ `casefold`; `test_goi_ngoai` mở rộng sang nhánh lỗi bản kê `(k.replace("probe:", "prob:"), QS, 3)` giết đột biến `os.system('tl-x')` bị nuốt quanh `cong_cu.doc_ban_ke` (`A4`, `rc=1`, `goi_ngoai`, `ChotDo`) lẫn nhánh lỗi quan sát. |

### Chi tiết đối chiếu từng finding

1. **`wp1815-r3-m1-f01` (`fstat-check-after-read`) — `ĐÃ VÁ THẬT`**
   - **Thay đổi xác minh được:**
     - `ops/tool_manager/doi_chieu.py:45-64`: tách `_vet(s)` trả `(stat.S_IFMT(s.st_mode), s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)`; bọc `fd = os.open(duong, CO_MO)` bằng `try: f = os.fdopen(fd, "rb") except BaseException: os.close(fd); raise`; kiểm `_doi(_vet(dau) == _vet(truoc), "tệp đổi trước khi đọc")` ngay sau `dau = os.fstat(f.fileno())` và TRƯỚC `du_lieu = f.read()`, sau đó kiểm `_doi(_vet(cuoi) == _vet(sau) == _vet(truoc), "tệp đổi trong lúc đọc")`.
     - `ops/tool_manager/test_doi_chieu.py:155-171, 188-190, 265-266`: `test_tep_doi_giua_chung` theo dõi lượt gọi `read()` qua lớp con `io.FileIO`, khẳng định `dem == collections.Counter(lstat=n, fstat=n, read=n - 1 + (tep == self.qs))` (lệch ở mốc 1 dừng trước `read()`); `test_doc_dung_mot_lan` xác minh `os.close(fd)` khi `os.fdopen` ném `OSError` (và đóng `fd` rò của đột biến trước khi dọn `TemporaryDirectory` trên Windows ở commit `e74e88181`); bổ sung 2 đột biến `A4`.
   - **Phản chứng độc lập trên `H_A3` (`verify_ma2.py`):**
     - `fstat1` trả `S_IFIFO`, `S_IFCHR`, `S_IFDIR`, `S_IFLNK`, `diff_dev`, `diff_ino`, `diff_size`, `diff_mtime`: cả `8/8` ca đều ném `ValueError: tệp đổi trước khi đọc` với đúng trình tự `events=['lstat', 'fstat', 'close']` — **0 lần gọi `read()`**.
     - `os.fdopen` ném `OSError` / `MemoryError` → trả `(3, b'{"error":"invalid_input"}\n', '')` và `os.close` được gọi đúng `[call(fd)]`; `os.fdopen` ném `KeyboardInterrupt` → vẫn gọi đúng `[call(fd)]` và để `KeyboardInterrupt` thoát ra ngoài không bị nuốt (`got_ki=True`).
     - Kiểm thử đột biến mở rộng (`9/9` bị giết với `ChotDo` ở `tep_doi_giua_chung`): xóa hẳn kiểm `dau`, đẩy kiểm `dau` xuống sau `f.read()`, chỉ kiểm `S_ISREG(dau.st_mode)` trước `f.read()` rồi kiểm `_vet` sau, bỏ `cuoi`, bỏ `sau`, bỏ từng trường `S_IFMT`/`st_dev`/`st_ino`/`st_mtime_ns` trong `_vet`.

2. **`wp1815-r3-m1-f02` (`test-stdout-buffer-unflushed`) — `ĐÃ VÁ THẬT`**
   - **Thay đổi xác minh được:** `ops/tool_manager/test_doi_chieu.py:59` thêm `ra.flush()` trước `return ma, ra.buffer.getvalue(), err.getvalue()`; `DOT_BIEN:266` thêm đột biến `("add_help=False", "add_help=True", {"doi_so_va_vung_loi"})`.
   - **Phản chứng độc lập trên `H_A3` (`A4` & `verify_ma2.py`):**
     - `add_help=True` → `rc=1`, `do=['doi_so_va_vung_loi']`, `ChotDo=True`.
     - `print("NOISE")` trước `_xuat` ở nhánh thành công → `rc=1`, `11` ca đỏ, `ChotDo=True`.
     - `print("NOISE")` trước `_xuat(3, loi)` ở nhánh lỗi → `rc=1`, `9` ca đỏ, `ChotDo=True`.
     - `sys.stdout.write("X")` (không xuống dòng, nằm trong bộ đệm text) → `rc=1`, `11` ca đỏ, `ChotDo=True`.
   - **Quét cả lớp:** không còn `TextIOWrapper` nào khác trong 2 tệp; `err` là `io.StringIO()` không qua tầng buffer tách rời; các lệnh `subprocess.run(..., capture_output=True)` thu trực tiếp pipe tiến trình con.

3. **`wp1815-r3-m1-f03` (`yaml-duplicate-nan-key`) — `ĐÃ VÁ THẬT`**
   - **Thay đổi xác minh được:** `ops/tool_manager/doi_chieu.py:14, 33` khai `_NAN = object()` và chuẩn hóa `khoa = [_NAN if isinstance(x, float) and x != x else x for x in khoa]` trước `set(khoa)`; `ops/tool_manager/test_doi_chieu.py:101, 267` thêm 2 ca trùng NaN và 1 đột biến `A4`.
   - **Phản chứng độc lập trên `H_A3` (`verify_ma2.py`):**
     - `!!float nan` + `!!float nan`, `.nan` + `!!float nan`, `!!float -nan` + `!!float +nan`, `!!float NaN` + `!!float NAN`, `!!set` trùng `!!float nan`, `!!set` trùng `.nan` + `!!float nan`, mapping lồng trùng `!!float nan`: cả `7/7` ca CLI thật trả đúng `(3, b'{"error":"invalid_input"}\n', b'')`.
     - Đối chứng dương: một khóa `!!float nan: 1` đơn lẻ trong `extra:` không bị báo oan (`rc=0`).
     - Quét toàn lớp khóa YAML trong `SafeConstructor`: `1`/`true`, `0`/`false`, `1`/`1.0`, `0.0`/`-0.0`, `.inf`/`!!float +inf`, `null`/`~`, `datetime` cùng thời điểm khác múi giờ, khóa không băm được (`list`/`map`) đều trả `LOI`.
     - Đột biến bỏ `_NAN` bị giết đúng tại `trung_khoa` (`A4`, `rc=1`, `ChotDo=True`).

4. **`wp1815-r3-m1-f04` (`test-contract-coverage-gaps`) — `ĐÃ VÁ THẬT`**
   - **Thay đổi xác minh được:** `ops/tool_manager/test_doi_chieu.py:103-105` thêm `("\u0390", "\u0399\u0308\u0301")` vào `test_trung_khoa` (kiểm cả hai đầu vào); `:225` mở rộng `test_goi_ngoai` sang `(k.replace("probe:", "prob:"), QS, 3)`; `:263-264, 268` thêm 2 đột biến `A4` tương ứng.
   - **Phản chứng độc lập trên `H_A3` (`A4` & `verify_ma2.py`):**
     - Kiểm toán học & đối chiếu chéo CLI với `("\u0390", "\u0399\u0308\u0301")`: `NFC(casefold(NFC(x))) == NFC(casefold(NFC(y))) == 'ΐ'` trong khi `casefold(NFC(x)) == 'ΐ' != 'ΐ' == casefold(NFC(y))`; CLI khớp bản kê `"\u0390"` với quan sát `"\u0399\u0308\u0301"` thành `match` và giữ nguyên tên bản kê `"\u0390"`.
     - Đột biến bỏ `NFC` lớp ngoài (`A4`), bỏ `NFC` lớp trong (`verify_ma2.py`), và bỏ `casefold` (`verify_ma2.py`) đều bị giết (`rc=1`, `ChotDo=True`).
     - Đột biến `os.system('tl-x')` bị nuốt ở nhánh lỗi `cong_cu.doc_ban_ke` (`A4`) và ở nhánh lỗi `_doc_quan_sat` (`verify_ma2.py`) đều bị giết tại `goi_ngoai` (`rc=1`, `ChotDo=True`).

---

## 3. Bảng lớp (`bang_lop` — `ADR-0068` Q1)

| `class_slug` | `finding_ids` | `trang_thai` | `muc_cao_nhat_con_mo` | Ghi chú đóng lớp |
|---|---|---|---|---|
| `fstat-check-after-read` | `[]` | `dong` | `null` | Đóng hoàn toàn trên `H_A3` (`wp1815-r3-m1-f01`: `ĐÃ VÁ THẬT`). |
| `test-stdout-buffer-unflushed` | `[]` | `dong` | `null` | Đóng hoàn toàn trên `H_A3` (`wp1815-r3-m1-f02`: `ĐÃ VÁ THẬT`). |
| `yaml-duplicate-nan-key` | `[]` | `dong` | `null` | Đóng hoàn toàn trên `H_A3` (`wp1815-r3-m1-f03`: `ĐÃ VÁ THẬT`). |
| `test-contract-coverage-gaps` | `[]` | `dong` | `null` | Đóng hoàn toàn trên `H_A3` (`wp1815-r3-m1-f04`: `ĐÃ VÁ THẬT`). |

*Không phát sinh lớp mới hay finding `P0–P3` mới nào trên `H_A3` (`findings: []`).*

---

## 4. Kiểm rà lỗi mới & ma trận nghiệm thu `F01–F06`, `A1–A4` trên `H_A3`

Tập lệnh kiểm chứng độc lập ngoài kho: `C:\Users\ThangHD\tl-work\wp1815-bundle-m2\verify_ma2.py` (`55/55` checks `PASS`, `0 FAIL`; `31/33` đột biến mở rộng ngoài `A4` bị giết với `ChotDo`, `2` đột biến còn lại được chứng minh tương đương toán học: `drop_dict_check_qs` vì `qs["schema_version"]` liền sau ném `TypeError` cho mọi kiểu không phải `dict`, và `missing_before_outside` vì mọi `k ∈ ke.keys() | qs.keys()` khiến hai nhánh loại trừ lẫn nhau).

| Mục | Nội dung kiểm định độc lập trên `H_A3` | Kết quả | Bằng chứng |
|---|---|---|---|
| `F01` | Vùng bắt lỗi giới hạn ở parse đối số + đọc/kiểm 2 đầu vào; lỗi nạp/thiếu `ops/cong_cu.py` (`SyntaxError`, thiếu tệp) trả `rc=1`, stdout rỗng; lỗi nội bộ `_doi_chieu` không bị nuốt; `KeyboardInterrupt` thoát thẳng kể cả từ `os.fdopen` và `os.fstat`; đóng file bằng `with` + `os.close(fd)` khi `os.fdopen` lỗi | **Đạt** | `f01_broken_cong_cu_noisy`, `f01_missing_cong_cu_noisy`, `f01_fdopen_*`, `catch_BaseException_main`, `catch_nap_cong_cu_inside_try`, `test_doi_so_va_vung_loi`. |
| `F02` | `lstat` + `S_ISREG` trước mở; `fstat` kiểm `_vet(dau) == _vet(truoc)` TRƯỚC `f.read()`; kiểm `_vet(cuoi) == _vet(sau) == _vet(truoc)` & `len(du_lieu) == truoc.st_size`; chặn `NUL` Windows; đọc đúng 1 lần; không mở lại đường dẫn | **Đạt** | `8/8` ca `f01_failfast`, `win_NUL_catalog/observed`, `9/9` đột biến `_vet`/`dau`/`cuoi`/`sau`, `test_loai_tep`, `test_tep_doi_giua_chung`, `test_doc_dung_mot_lan`. |
| `F03` | Nạp `ops/cong_cu.py` bằng `spec_from_file_location` với tên `_tl_cong_cu_isolated != "__main__"`, không ghi `sys.modules`/`sys.path`/`os.environ`/`builtins.open`; `_open_rieng` chỉ chấp nhận `(duong_ke, encoding="utf-8")`; `StringIO` đóng ở cả nhánh ok & lỗi; `yaml.safe_load` dùng cùng `SafeLoader` | **Đạt** | `f03_isolated_mod_name`, `f03_stringio_closed_both`, `3/3` đột biến `_open_rieng`, `test_open_rieng`. |
| `F04` & `A3` | Chặn `19` thuộc tính thật trên `win32` (không `create=True`, `19/19` là callable); đối chứng dương tạo dấu + chặn `subprocess.run`/`create_connection` → `getaddrinfo`; chạy sạch qua nhánh thành công, lỗi quan sát và lỗi bản kê với `dem == {}`; đối chiếu bản kê thật `ops/cong_cu.yaml` (`9` dòng gồm `actionlint=1.7.7` và `extra-tool` → `outside`) | **Đạt** | `CHAN_all_callable`, `a3_real_catalog_cli`, `test_doi_chung_bo_chan`, `test_goi_ngoai`, `test_ban_ke_that`, `4/4` đột biến nuốt lời gọi ngoài bị giết. |
| `F05` | Mã thoát `0/2/3`, ưu tiên `drift (2) > missing|unknown (3) > 0`; stdout UTF-8 + đúng 1 LF trên Windows kể cả dưới `PYTHONIOENCODING=cp1252`, `PYTHONUTF8=0`, đầu vào CRLF và ký tự ngoài BMP; stderr rỗng cả khi regex gây `FutureWarning` (`([[x]])` lẫn `[[x]`); harness `Goc.chay` có `ra.flush()` | **Đạt** | `win_cp1252_crlf_utf8_lf`, `FutureWarning valid regex CLI`, `4/4` đột biến `_xuat` (`ascii`/`sort_keys`/`crlf`/`separators`), `4/4` đột biến `f02`. |
| `F06` & `A2 Unicode` | Cấm BOM, WTF-8 surrogate bytes (`\xed\xa0\x80`), surrogate YAML (`\uD800`, `\U0000D800`, `\uDC00`, `\uD83D\uDE00`) và JSON ở mọi tầng kể cả trong `!!omap`, `!!pairs`, `!!set`, `probe.ten`; chấp nhận `U+1F600` thật và cặp JSON hợp lệ; quét đủ cả `12` tag của `yaml.constructor.SafeConstructor`; cấm anchor/alias/merge key (`<<` cả khóa lẫn giá trị) và trùng khóa kể cả `NaN` | **Đạt** | `29/29` ca YAML/Unicode trong `verify_ma2.py`, `test_unicode_xuat/long/json`, `test_trung_khoa`, `test_ban_ke_hong`, `test_quan_sat_hong`. |
| `A1–A4` | Bộ kiểm thử hợp đồng + đột biến trên bản sao tạm | **Đạt (`20/20`, `27/27`)** | `Ran 20 tests in 30.801s — OK`, `0 failed`, `0 skipped`, `27/27` đột biến `A4` đỏ đúng đích với `ChotDo`. |

> **Ghi chú biên quan sát được (không phải lỗi vi phạm đặc tả):** Trong PyYAML `6.0.3`, `SafeConstructor.construct_yaml_omap` chủ động parse `!!omap` từ `SequenceNode` thành Python `list` gồm các 2-tuple mà không kiểm trùng khóa. Tuy nhiên mọi trường schema hợp lệ của bản kê (`root`, `cong_cu`, từng công cụ, từng `probe`) đều đòi hỏi `dict`, nên `!!omap` chỉ có thể xuất hiện ở khóa phụ bị bỏ qua và không thể gây ghi đè khóa bản kê; mọi chuỗi surrogate bên trong khóa/giá trị `!!omap`, `!!pairs`, `!!set` đều đã bị `_kiem_mien_chuoi` chặn trả `invalid_input`.

---

## 5. Tổng hợp tách riêng kết quả đo (`AGENTS.md` §5)

- **`passed`:**
  - Xác minh toàn vẹn Git (`HEAD = e74e8818191fc1cc8d9c8b628002ebe1b28f73f4`, `HEAD^{tree} = f4c61b589da99580b269f1dd9a2fd8e52594a1f6`, chuỗi tổ tiên `B0 <= base_sha <= H_A1 <= H_A3`, `diff --numstat` = `450/450` dòng trên đúng 2 tệp, `diff --check` rỗng, `status --porcelain --ignored` rỗng).
  - Xác minh SHA-256 `wp1815-r3.md`, vệ sinh byte (`0` CRLF, `0` BOM, `0` trailing whitespace), AST phụ thuộc (`stdlib` + `PyYAML`, `0` import thừa).
  - Bộ test `A1–A4`: `20/20` tests (`0` failed, `0` skipped), đủ `27/27` đột biến `A4` đỏ đúng đích bằng `ChotDo` trên Windows.
  - Phản chứng & đối chiếu độc lập `verify_ma2.py`: `55/55` checks `PASS`; `31/33` đột biến mở rộng bị giết (`2/33` tương đương toán học); `4/4` finding `ma-1` xác nhận `ĐÃ VÁ THẬT`.
  - Xác thực JSON verdict bằng `.claude/dev/packet_loop.py kiem-verdict` với `--truoc ma_1_ket_qua.json`: `rc=0`.
- **`failed`:** `0` (`0` finding `P0–P3` còn mở).
- **`skipped`:** `0`.
- **`not_run` (phần chưa đo được trong phiên này):**
  - `ruff check --select F,W`: `ruff` không có mặt trên môi trường Windows cục bộ này.
  - Chạy `A1–A4` (gồm nhánh `os.mkfifo` và `symlink_to` thật) trên nền **Linux**: phiên này chỉ chạy trên Windows (`win32`); kiểm định POSIX chỉ mới đối chiếu tĩnh (`posixpath.islink` tương thích với mock `SimpleNamespace` của `test_tep_doi_giua_chung`), cần kết quả CI Ubuntu cho exact `HEAD` này.
  - `scripts/tl.py --selftest`: bị cấm tường minh trong chỉ thị vệ sinh checkout chỉ-đọc của phiên review này; cần bằng chứng dương riêng ở cổng worker/CI trên cùng exact `HEAD`.
  - Ghi chú assurance: lượt review này được thực hiện bởi `google_antigravity` (`model_family: gemini`, `execution_surface: antigravity`, `transport: machine/local`) trên nhánh do executor khác họ model thực hiện (`agent/wp1815-r3-g1-claude`); việc công nhận mức assurance và quyết định merge/land thuộc cổng điều phối và người có thẩm quyền theo `ADR-0060` và `docs/PROTOCOL_DA_PHIEN.md` §8.

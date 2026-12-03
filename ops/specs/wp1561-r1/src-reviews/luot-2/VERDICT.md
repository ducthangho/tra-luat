VERDICT: changes_requested

reviewed_sha: `86e966ff2f78d91da22624f5d9bf848e9ec52dbb`
reviewed_tree: `d8b1f17aef0a7c9fb401095448790d7d93a23ff1`

**Kết luận:** Hai dòng `read_text` đã có `encoding="utf-8"`, và H2 import được dưới locale cp1258 thật. Nhưng bản vá thêm một lỗi mới cùng lớp. Đột biến mới `rv1_f01_bo_utf8_import` chỉ được xếp GIET khi máy chạy suite đang ở UTF-8. Trên máy không UTF-8 (`utf8_mode=0`, locale cp1258), chính môi trường mà M3 Windows sẽ dùng, suite H2 ra **`DOT BIEN: 351/352`, `TONG: DO`, rc 1**. Đây là P2 trong phạm vi, nên tôi chưa approve.

**Cách làm khác lệnh được giao:**
- Lệnh `git`, `mkdir` và chuyển hướng shell đều cần phê duyệt. Thư mục scratchpad thì bị chặn.
- Tôi đọc object git bằng một script Python chỉ đọc. Mọi bản sao, đột biến và log nằm ở `rv1561-m2/rv2-work/`, ngoài `src/`. Mọi lần chạy đều có `RLIMIT_AS` 4 GiB, Python 3.13.18.
- Để mô phỏng không UTF-8, tôi không vá `io.open` như executor. Tôi dựng locale thật bằng `localedef` (`vi_VN.CP1258` và `en_US.CP1252`, `LOCPATH` riêng). Đo được: `locale.getencoding()` = CP1258, `sys.flags.utf8_mode` = 0, `stdout` = cp1258.

## Finding

| id | sev | slug | tệp:dòng | mô tả | bằng chứng chạy được | gợi ý |
|---|---|---|---|---|---|---|
| RV2-F01 | **P2** | `platform-default-encoding` (oracle đột biến phụ thuộc host) | `ops/canh_tuoi_audit_test.py:2611-2613` (đột biến `rv1_f01_bo_utf8_import`) và `:2627-2629` (`chay_con` truyền nguyên `os.environ`) | Đột biến này gỡ `encoding=` ở `_nem_src`, dòng chạy lúc import. Trên máy không UTF-8, tiến trình `--mot-ca` bên ngoài đã hỏng ngay lúc import bản sao đột biến, với `UnicodeDecodeError` và rc 1. Nó hỏng trước khi tới ca n17, nên không có `DO:n17_mac_dinh_cp1252` và rc không phải 3. Kết quả bị xếp `TIN_DUNG_GIA`, suite ra `TONG: DO`, và regex `MOI` của B không khớp. CI Windows hiện đặt `PYTHONUTF8: "1"` nên không lộ lỗi này. M3 Windows (`utf8_mode=0`) và máy cp1258 của chủ kho thì sẽ ĐỎ. | Toàn bộ suite H2 dưới `vi_VN.CP1258`: `CA: 514/514`, `[DOT BIEN TIN_DUNG_GIA] rv1_f01_bo_utf8_import … rc=1 … UnicodeDecodeError … 0x81 in position 44496`, `DOT BIEN: 351/352`, `TONG: DO`, rc 1 (log `rv2-work/logs-h2-cp1258.log`). Regex `MOI` của B: không khớp. `--mot-ca n17` trên bản đột biến dưới `en_US.CP1252` cũng ra rc 1. | Thêm `PYTHONUTF8="1"` vào `env` của `chay_con` (+1/−1 dòng). Ca n17 vẫn tự đặt `PYTHONUTF8=0` cho tiến trình con của nó, nên phép đo không đổi. **Đã đo trên bản sao `h2fix`:** dưới cp1258 ra `514/514`, `352/352`, `TONG: DAT`, rc 0; dưới UTF-8 ra `514/514`, `352/352`, `TONG: DAT`, rc 0. |

## Đối chiếu RV1-F01: **VÁ SINH LỖI MỚI**

- **Hai dòng đã sửa đúng lớp.** `:2347` và `:2560` giờ là `read_text(encoding="utf-8")`.
  - H1 dưới cp1258 thật: `--mot-ca n2_thuong_khong_doi` lỗi `UnicodeDecodeError` ngay ở dòng 2560 khi import, rc 1.
  - H2 dưới cp1258 thật: cùng ca đó rc 0. Cả 514 ca đều đạt dưới cp1258.
- **Lỗi mới.** Đột biến thêm vào để canh lỗi này lại phụ thuộc mã hoá của máy chạy (RV2-F01).

## Đo lại cổng

| cổng | lời khai | đo của tôi | khớp? |
|---|---|---|---|
| Băm H2, tree, cha | 86e966ff…, d8b1f17a…, cha 30d59d3b… | Giống hệt. Hash commit tự kiểm khớp. Ref nhánh trỏ đúng H2 | ✓ |
| Diff H1..H2 | 1 tệp, +42/−2, sha256 a1dec0ea… | Đúng một tệp `ops/canh_tuoi_audit_test.py`, +42/−2. sha256 của tệp evidence khớp | ✓ |
| Numstat B..H2 | +367/−3 (≤ 450) | +42/−1 và +325/−2, tổng +367/−3 | ✓ |
| Suite UTF-8 (`--chi-tiet`) | 514/514, 352/352, TONG DAT | `CA: 514/514`, `DOT BIEN: 352/352`, `TU KIEM: DAT (5)`, `TONG: DAT`, rc 0, 172 s. Socket chạy được ở đây | ✓ |
| Regex `MOI` của B | khớp | `('514','514','352')` trên log của tôi (đã bỏ dòng chỉ có ở `--chi-tiet`) và trên log điều phối (đã bỏ dòng `rc=0`) | ✓ |
| Suite dưới cp1258 thật | (không khai) | **`351/352`, `TONG: DO`, rc 1** | ✗ (RV2-F01) |
| `ci_dang_ky_test.py` | 1677/1677, rc 0 | `PHẢN CHỨNG: 1677/1677 đỏ đúng`, `TỔNG: ĐẠT`, rc 0 | ✓ |
| Ruff F | 0 | `All checks passed!` ở B, H1, H2. Máy này có ruff **0.16.9**, không phải 0.15.15 | ✓ (khác phiên bản) |
| Hồi quy H1 | 513 ca, 350 đột biến giữ nguyên | 0 ca mất, 0 đột biến mất, 0 đột biến đổi neo/thay/ca đích. Mới: ca `n17_mac_dinh_cp1252`, đột biến `rv1_f01_bo_utf8_dong` và `rv1_f01_bo_utf8_import`. `TU_KIEM` vẫn 5. Tệp sản phẩm H1 = H2 | ✓ |
| Chuỗi bỏ-qua-CI, GitHub thật | 0 | Diff và commit message không có chuỗi nào. Ca n17 không dùng mạng | ✓ |
| `src/` sạch | — | HEAD = H2, 0 tệp lạ. Chỉ 3 tệp `*.cmd` khác blob, và chỉ khác CRLF đúng theo `.gitattributes` | ✓ |

## Đột biến

Tôi chạy trên bản sao, ca đích `n17_mac_dinh_cp1252`, trong hai môi trường: thường (UTF-8) và locale cp1258 thật. Tôi cũng chạy ca n17 gốc trong 5 môi trường: thường, cha có `PYTHONUTF8=1`, cha có `PYTHONIOENCODING=utf-8`, locale cp1258, và cha chạy `-X utf8`. Cả 5 lần đều rc 0, nên ca gốc không phụ thuộc host.

| tên | thay đổi | thường | cp1258 thật |
|---|---|---|---|
| R01 (= `rv1_f01_bo_utf8_dong`) | gỡ `encoding=` ở `_nem_dong` | GIẾT, rc 3 | GIẾT, rc 3 |
| R02 (= `rv1_f01_bo_utf8_import`) | gỡ `encoding=` ở `_nem_src` | GIẾT, rc 3 | **rc 1, bị xếp `TIN_DUNG_GIA`** (RV2-F01) |
| R03 | `_nem_dong` dùng `encoding="locale"` | GIẾT | GIẾT |
| R04 | `_nem_src` dùng `"latin-1"` | GIẾT (assert đối chiếu bytes) | GIẾT |
| R05 | `_nem_src` dùng `errors="replace"`, không `encoding=` | GIẾT | GIẾT |
| R06 | `_nem_dong` dùng `errors="ignore"`, không `encoding=` | SỐNG | SỐNG |

R06 sống nhưng **tương đương** với bản gốc. Các neo của `_nem_dong` đều là ASCII, nên chữ hỏng mã hoá (mojibake) không làm lệch số dòng. Tôi không tính đây là finding.

Nhận xét về ca n17:
- Ca này đo đúng lớp: gỡ `encoding=` thì ĐỎ đúng tên ca nhờ `TinHieuChotCa`, và có phép thử âm cp1252.
- Nó không phụ thuộc CRLF, vì `.gitattributes` đặt `* text=auto eol=lf`.
- Bản thân ca n17 đạt dưới cp1258 thật. Chỗ hỏng chỉ nằm ở bộ phân hạng đột biến, như RV2-F01.

## Vị trí I/O và phán

- Tôi quét AST cả hai tệp ở H2 và thấy 99 lời gọi đáng ngờ. 80 vị trí trùng với `io-sites.json` (92 mục). 19 vị trí executor không liệt kê đều là `json.dumps`/`json.loads` trong bộ nhớ, không có I/O, nên executor **không bỏ sót** chỗ nào.
- **Mô-đun sản phẩm:** chỉ có một `print`, và nó in JSON ASCII (`:1095`). `open(tom_tat, "a", encoding="utf-8")` (`:1098`) ổn. Còn lại là I/O nhị phân. Không có `subprocess`.
- **Tệp test:**
  - Mọi `read_text`/`write_text` đều có `encoding="utf-8"`: các dòng 142, 205, 478, 2252, 2347, 2560, 2640, 2646, 2665.
  - `stdout`/`stderr` được cấu hình lại sang utf-8 ở `:34`.
  - Hai lời gọi `subprocess` (`:2605`, `:2628`) đều nhận bytes và tự `decode("utf-8", "replace")`.
  - `Path(module).open()` ở `:2589` là phép thử âm có chủ đích.
- **Phán:** sạch ở mức từng lời gọi. Lỗi duy nhất trong lớp này là RV2-F01, nằm ở môi trường mà bộ phân hạng đột biến truyền cho tiến trình con.

## KHÔNG ĐO ĐƯỢC

- **Windows thật và M3.** Tôi chỉ mô phỏng bằng locale glibc. Phần console, đường dẫn và `subprocess` riêng của Windows chưa đo.
- **CI.** CI/M9 chưa chạy.
- **Phiên bản công cụ.** Tôi chỉ đo trên Python 3.13.18. Ruff trên máy này là 0.16.9, không phải 0.15.15.
- **Độ tươi ref remote.** Chưa kiểm.
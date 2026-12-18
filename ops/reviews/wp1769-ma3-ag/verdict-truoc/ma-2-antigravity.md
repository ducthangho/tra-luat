# Verdict Review Mã Lượt 2 — Packet `wp1769` (Issue `#1769`, lease `wp1769-r2-g1-fable`)

## 1. Định danh, Preflight và Phạm vi

| Trường | Giá trị đo được |
|---|---|
| `packet_id` / `lease` | `wp1769` (Issue `#1769`) · `wp1769-r2-g1-fable` |
| Loại / Lượt review | `loai: ma` · `luot: 2` |
| Reviewer | `provider: google_antigravity` · `model_family: gemini` (Gemini 4 Carbon High) · `execution_surface: antigravity` · `transport: machine/local` · `session_id: 3a3bb692-8be1-485d-87bb-261c787905a6` (phiên mới độc lập, chỉ đọc, khác họ model với Executor `anthropic_claude` / `claude`) |
| Môi trường đo của Reviewer | Windows 11 (`Windows-11-10.0.26300-SP0`), Python `3.12.10`, sandbox cục bộ chỉ-đọc với kho, không gọi mạng, không gọi model khác |
| Workspace `HEAD` | `1897847052fad8e888188cb82e832cded231aedc` · tree `bf07c83bd26656a9ac941905d539c03e7b5fbc3e` · cha duy nhất `HEAD^` = H `12c10b6edee5c5359e65ce4d15d37864b2bf368d` |
| **Đối tượng review (`reviewed_sha` = H)** | `12c10b6edee5c5359e65ce4d15d37864b2bf368d` · tree(H) `8eaee6c47356216739b2f760ed0c06b92e7b9058` |
| Nền nghiệm thu (`B0`, cha duy nhất của H) | `72800e38f73d28998c02a860fc24a91a56ec9ddd` |
| Đặc tả đóng băng | [wp1769-r2.md](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/dac_ta/wp1769-r2.md) · SHA-256 `4b39f7256b261fc9075982650f65f001ea6729ba9f54d988230cf9dfe7cd46e0` (khớp nguyên byte) |
| Hồ sơ đi kèm (`H..HEAD`) | Chỉ thêm đúng 54 tệp dưới `ops/reviews/wp1769-ma-ag/`; kiểm [MANIFEST.sha256](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/MANIFEST.sha256) khớp `54/54` tệp (`0` lệch). Bytes hai tệp sản phẩm tại workspace trùng tuyệt đối với H |
| `git diff --numstat B0 H` | `56 0 .claude/dev/launcher.py` và `312 2 .claude/dev/launcher_test.py` — đúng 2 tệp thuộc `effective_write_set` (§2.1), tổng dòng thêm **368 ≤ 370** (§6.1), `git diff --check B0 H` sạch (`rc=0`) |
| Trạng thái cây trước & sau review | `git status --porcelain` và `git status --porcelain --ignored` đều rỗng (`0` byte, `rc=0`) ở cả đầu phiên, trước/sau lượt chạy bộ test và cuối phiên |

**Kiểm tra ranh giới A (§2.4, §7.3):** Diff trên [launcher.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher.py#L1595-L1648) chỉ chèn một hàm nội bộ `_doc_trust_claude(ws, home=None)`; tên `_doc_trust_claude` xuất hiện đúng 1 lần trong toàn bộ `launcher.py`. Mã A không đổi quyền phóng hiện có, không ghi hay cấp trust, không cấp quyền `Edit`, không thêm CLI/cờ và không kích hoạt bộ đọc trên bất kỳ đường chạy sẵn có nào.

---

## 2. Đối chiếu Hợp đồng A1 (§3) và Nghiệm thu/Đột biến A2 (§4–§6)

### 2.1. Hợp đồng A1 trên [launcher.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher.py#L1595-L1648)
- **§3.1 Điểm vào và cách ly:** `_doc_trust_claude(ws, home=None)` trả `dict` mới mỗi lượt qua helper lồng `kd`; helper `khong_trung` lồng trong thân hàm, không chạy khi import. Toàn bộ thân và đồ thị gọi của `_quyet_dinh_agent`, `_phong`, `_probe_trust_claude`, `_probe_cho_so`, `chay_cac_probe`, `chay_cac_chot`, `lenh_check`, `_la_codex`, `lenh_run` và `build_parser` giữ nguyên không đổi byte nào so với B0; 6 chuỗi chi tiết của `_probe_trust_claude` nền không đổi.
- **§3.2 Thứ tự quyết định (7 bước, dừng ở nguyên nhân đầu tiên):**
  1. `Path(ws).resolve(strict=True)` + `goc.is_dir()` bắt `(OSError, RuntimeError, ValueError, TypeError)` → `workspace_invalid`, không fallback sang cha hay `cwd`.
  2. `"CLAUDE_CONFIG_DIR" in os.environ` → `custom_profile`, dừng trước khi lấy home và đọc tệp, kể cả giá trị rỗng/khoảng trắng hoặc truyền `home` tường minh.
  3. `Path(Path.home() if home is None else home)` kiểm `nha.is_absolute() and nha.is_dir()` trước mọi phép tuyệt đối hóa → `profile_mismatch`.
  4. Mở nhị phân `open(nha / ".claude.json", "rb")` đúng 1 lần, không so chéo biến môi trường home; `FileNotFoundError` → `config_missing`, `OSError` còn lại → `config_unreadable`.
  5. `tho.decode("utf-8")` nghiêm ngặt + `json.loads(..., object_pairs_hook=khong_trung, parse_constant=int)` bắt `(ValueError, RecursionError)` → `config_invalid` (từ chối UTF-8 hỏng, BOM, cú pháp hỏng, `NaN`/`Infinity`/`-Infinity`, khóa trùng ở mọi object trên cặp khóa đã giải mã, không lộ nội dung đầu vào).
  6. Kiểm `isinstance(du, dict)` và `isinstance(du.get("projects", {}), dict)` → `config_invalid`; `"projects" not in du` → `entry_missing`; khóa đích `str(goc)`, gấp dấu `\` → `/` ở cả hai vế duy nhất theo vị từ `platform.system() == "Windows"`.
  7. Nhóm khớp rỗng → `entry_missing`; có thành viên không phải `dict` → `config_invalid`; thiếu `hasTrustDialogAccepted` → `entry_missing` khi `len(nhom) == 1`, `config_invalid` khi `len(nhom) > 1`; kiểm `type(g) is not bool or g is not gts[0]` trên toàn nhóm → `config_invalid`; đồng nhất `True` → `DAT`/`exact_entry`, đồng nhất `False` → `DO`/`explicit_false`.
- **§3.3 Chín cặp đóng:** Khớp nguyên byte ASCII đủ 9 cặp `(trang_thai, chi_tiet)`. **Không phát hiện lỗi logic ở thân mã sản phẩm A1.**

### 2.2. Nghiệm thu §4, Đột biến §5 và các nhánh chỉ Windows trên [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9373-L9678)
- **Các nhánh Windows native đã đo trên máy Windows 11 (Python `3.12.10`):**
  - `r1757_noi_dung`: **ĐẠT (`1/1`)**, thực thi đủ **49/49 ID** (không đăng ký C11 theo §4.6; toàn bộ biến thể C08–C10 chạy native mang hậu tố `:N` gồm `C08-{True,False}-{0,1}:N`, `C09-{nguoc,hon}-{True,False,1}:N`, `C10-{0..3}-{xuoi,dao}:N`).
  - `r1757_profile`: **ĐẠT (`1/1`)**, thực thi đủ **35/35 ID** (nhưng C17h lệch chữ theo F5).
  - `r1757_tinh_moi`: **ĐẠT (`1/1`)**, thực thi đủ **12/12 ID**.
  - `r1757_cach_ly`: **ĐẠT (`1/1`)**, thực thi đủ **2/2 ID** (chưa phủ đủ phép so từng trường sổ B0/H theo F4).
  - `r1757_neo_va_bo_chan`: **ĐẠT (`1/1`)**, thực thi đủ **20/20 ID** cộng kiểm ranh giới AST `_r1757_thay` cho 30 mẫu mới, 7 mẫu nền (`g6_trust_*`, `m4_*`) và `r1757_K9_7` (nhưng biên quan sát §4.5 còn đường vòng theo F1).
  - `r1757_workspace`: **HỎNG (`0/1`) trên Windows**:
    - Trong sandbox hiện hành, thao tác gắn reparse mount-point (`FSCTL_SET_REPARSE_POINT`) bị chặn `PermissionError: [WinError 5] Access is denied` cho cả `_winapi.CreateJunction` lẫn `cmd /d /c mklink /J` (xem mục Chỗ không đo được).
    - **Tuy nhiên**, phép đo tiền điều kiện của `_winapi.CreateJunction` trên CPython `3.12.10` Windows (xảy ra **trước** `DeviceIoControl`) đã lộ lỗi mã thật **F6 (P1)**: `fx.lk` gọi `_winapi.CreateJunction(str(dich), str(lk))` cho đích chưa tồn tại (`vang`, `v2`) và chuỗi vòng (`v1 <-> v2`), khiến CPython ném ngay `FileNotFoundError: [WinError 2]` (hoặc `FileExistsError: [WinError 183]`). Do đó `r1757_workspace` và con số kỳ vọng `14` ID trên Windows chắc chắn đỏ trên **mọi** máy Windows (kể cả ngoài sandbox).
    - Khi cô lập trong bộ nhớ sang riêng nhánh **`symlink` native** trên Windows (`_R1757San.LK = ('symlink',)`), `r1757_workspace` chạy **ĐẠT (`9/9` ID: `C12-true:symlink`, `C12-false:symlink`, `C13:symlink`, `C14-vang`, `C14-tep`, `C14-phan-giai:tiem`, `C14-is_dir:tiem`, `C14-dut:symlink`, `C14-vong:symlink`)** và giết đúng `1/1` cả 3 đột biến `r1757_K4_1`, `r1757_K4_2`, `r1757_K4_3`.
- **Đột biến §5 trên Windows (30 đơn vị bắt buộc trên Windows = 31 đơn vị trừ `r1757_K3_3` chỉ POSIX):**
  - Trên H nguyên bản: **27/30 đơn vị đạt `OK 1/1`** đúng ca đích bằng `TinHieuChotCa` (26 đơn vị trong `R1757_DOT_BIEN` — gồm `r1757_K3_4`, `r1757_K3_5`, `r1757_K3_6` giết trên C09–C10 `:N` native — cộng `r1757_K9_7` trong `DOT_BIEN_HARNESS`); **3/30 đơn vị (`r1757_K4_1`, `r1757_K4_2`, `r1757_K4_3`) hỏng `KHONG_DO_NEUTRAL`** vì neutral `r1757_workspace` đỏ do F6.

---

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC (`luot: 1` → `luot: 2`, H không đổi)

Ứng viên H (`12c10b6edee5c5359e65ce4d15d37864b2bf368d`) chưa đổi so với lượt 1. Cả 5 finding của lượt 1 đều được tự kiểm lại độc lập bằng phép đo trên Windows và đều là finding **ĐÚNG**, xếp nhãn **`CHƯA VÁ`**:

| ID trước | `class_slug` | Nhãn đối chiếu | Bằng chứng tự đo của Reviewer lượt 2 |
|---|---|---|---|
| `F1` | `bien-quan-sat-tac-dung-phu-chua-kin` | `CHƯA VÁ` | Tự đo trực tiếp trên `_r1757_doc` của H ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9377-L9469)) với 6 vector qua mặt hoặc lệch nhãn: (1) `dict(os.environ.items())` với `env={'R1757_BIEN': fx.S}` trả nguyên `{'R1757_BIEN': 'r1757-SENTINEL-q7'}`, `sk=[]` (vì `Env` kế thừa `dict` nhưng chỉ bọc `__contains__`, `__getitem__`, `get`; ngoài ra trên POSIX `os.environb` không hề được bọc); (2) `io.FileIO(fx.hook, 'rb').read()` trả nguyên `b'r1757-SENTINEL-q7'`, `sk=[]`; (3) mở ghi đè `fx.moi` rồi ghi hoàn nguyên byte cũ bằng `io.FileIO(..., 'wb')` trả `'xong'`, `sk=[]` (lọt qua cả bộ chặn API lẫn ảnh chụp trước/sau `fx.anh()`); (4) `io.open_code(str(fx.hook)).read()` trả nguyên `b'r1757-SENTINEL-q7'`, `sk=[]`; (5) `sock.connect_ex(('127.0.0.1', 9))` trên socket đã tạo chạm thẳng tầng HĐH (`10013`), `sk=[]`; (6) `open(str(fx.W) + '/.git/hooks/../hooks/pre-commit', 'rb')` bị ghi nhãn `('doc', 'khac')` thay vì `('doc', 'hook')` vì `nhan` chỉ tra chuỗi thô `str(tep)`. |
| `F2` | `ca-nghiem-thu-co-mat-khong-do` | `CHƯA VÁ` | Trong [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9440-L9442) và dòng 9496, cả `C05a` (`PermissionError`) lẫn `C05b` (`OSError(5, S)`) đều truyền qua `loi_mo` và ném ngay bên trong `mo()` (tức lúc `open`), không có lượt nào trả đối tượng tệp mà `.read()` ném `OSError`. Tự đo bằng bản sao đột biến của `_doc_trust_claude` tách `f = open(...)` trong `try...except OSError:` còn `with f: tho = f.read()` đặt ngoài `try`: `cham_mot_ca(r1757_noi_dung)` vẫn trả `('qua', 'r1757_noi_dung')`, trong khi tiêm `BadFile.read()` ném `OSError(5, fx.S)` làm `_doc_trust_claude` nổ ngoại lệ chưa bắt `OSError: [Errno 5] r1757-SENTINEL-q7`. |
| `F3` | `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | `CHƯA VÁ` | Trong [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9383) (cùng các dòng 9515, 9545, 9577, 9596, 9618, 9645), `_r1757_ket` chỉ kiểm `not fx.loi and len(set(fx.da)) == len(fx.da) == mong` (riêng dòng 9645 truyền `len(thu)` tự tính từ danh sách vừa lặp). Tự đo truyền `FakeFx` chứa 49 ID giả `['X0', ..., 'X48']` vào `_r1757_ket(FakeFx(), 49)`: hàm đi qua êm không ném `TinHieuChotCa`, vi phạm §4.6 (đòi lập danh sách ID theo hệ trước chạy rồi so tập thực thi với tập đã lập) và §6.1 (cấm cắt đối chứng để vừa trần 370). |
| `F4` | `doi-chung-b0-h-chua-so-tung-truong` | `CHƯA VÁ` | Đọc [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9600-L9618) và đo `r1757_cach_ly` trên Windows: `fx.da` chỉ có đúng 2 mục `['truc_tiep', 'chay_cac_probe']`. Chưa có phép đối chiếu từng trường quyết định/sổ (`qd`, tập probe, ưu tiên lỗi, thông điệp, `rc`, pha, chi tiết, các mục sổ, lý do override, số spawn probe, số `_phong`, marker, kết thúc child) giữa B0 và H qua đủ các tuyến `check`, `run`, `resume`, Claude trực tiếp, shim, shell khai agent, `codex`, `agy`, `khong`, workspace và worktree như §6.2 yêu cầu. |
| `F5` | `bien-the-fixture-lech-chu` | `CHƯA VÁ` | Đọc [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9553-L9560) và tự đo trên `_R1757San`: `fx.U` có tệp mồi `(fx.U / '.credentials.json').is_file() == True`, nhưng dòng 9559 dựng `("C17h", trong, "config_missing", 1, {"F": trong / ".claude.json"})` dùng thư mục trống `d / "trong"` (`(trong / '.credentials.json').is_file() == False`) kèm override `F` trong bộ quan sát, thay vì trả chính `U` hợp lệ đã xoá `fx.F` theo §4.1 và §4.3 C17h ("Trả U hợp lệ, thiếu F"). |

---

## 4. Danh sách Finding đang mở (Quét toàn lớp & Gợi ý vá 4 phần)

### F6 (MỚI ở lượt 2) · Mức `P1` · Lớp `fixture-junction-windows-sai-tien-dieu-kien-api`
- **Mô tả & Quét toàn lớp:** Tại [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9418-L9419) và [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9525-L9527), `_R1757San.lk` gọi `_winapi.CreateJunction(str(dich), str(lk))` và `r1757_workspace` gọi liên tiếp `fx.lk(fx.W, lk, loai); fx.lk(vang, dut, loai); fx.lk(v2, v1, loai); fx.lk(v1, v2, loai)` cho `loai == "junction"`. Khác `os.symlink`, `_winapi.CreateJunction(src_path, dst_path)` trong CPython (`Modules/_winapi.c`) mở `src_path` (không có `FILE_FLAG_OPEN_REPARSE_POINT`) để gọi `GetFinalPathNameByHandleW` trước khi tạo `dst_path`. Quét toàn bộ các nhánh phụ thuộc hệ điều hành Windows trong 56 dòng mới của `launcher.py` và 312 dòng mới của `launcher_test.py`:
  - `r1757_noi_dung` (49 ID `:N`), `r1757_profile` (35 ID), `r1757_tinh_moi` (12 ID), `r1757_cach_ly` (2 ID), `r1757_neo_va_bo_chan` (20 ID), nhánh `symlink` native của `r1757_workspace` (9 ID), `_R1757_CAM` (`dir(os)`) và 27/30 đột biến không qua `r1757_workspace` đều chạy xanh trên Windows 11 Python `3.12.10`.
  - Riêng nhánh `junction` của `r1757_workspace` hỏng ở cả ba thao tác liên kết đứt và liên kết vòng (`dut`, `v1`, `v2`), làm đỏ `r1757_workspace` và kéo hỏng cả 3 đột biến `r1757_K4_1`, `r1757_K4_2`, `r1757_K4_3` (`KHONG_DO_NEUTRAL`) trên mọi máy Windows.
- **Bằng chứng tự đo:** Đo trực tiếp `_winapi.CreateJunction` trên Windows 11 Python `3.12.10`:
  1. `src` chưa tồn tại (`vang`, `v2`): ném `FileNotFoundError: [WinError 2] The system cannot find the file specified` ngay trước bước `DeviceIoControl` (`dst.exists() == False`).
  2. `src` là reparse point đứt (`reparse_dut`): ném `FileNotFoundError: [WinError 2]` và để lại thư mục rỗng `dst` trên đĩa (`dst.exists() == True`).
  3. `dst` đã là thư mục tồn tại (`dst_da_co`): ném `FileExistsError: [WinError 183]`.
  4. Chạy `r1757_workspace` và bộ 30 đột biến Windows trên H: `r1757_workspace` hỏng, `r1757_K4_1..3` trả `KHONG_DO_NEUTRAL 0/0`; khi cô lập `LK = ('symlink',)` trong bộ nhớ thì `r1757_workspace` đạt `9/9` và `r1757_K4_1..3` đều `OK 1/1`.
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Tại `_R1757San.lk` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9418-L9419)) và vòng dựng liên kết của `r1757_workspace` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9525-L9528)), vì đây là nơi duy nhất dựng fixture liên kết native cho C12–C14.
  - *Vá thế nào:* Không gọi `_winapi.CreateJunction` trực tiếp lên đường dẫn đích chưa tồn tại hoặc lên một junction khác (vì `GetFinalPathNameByHandleW` sẽ hoặc báo `WinError 2`, hoặc dereference mất mắt xích trung gian). Đường rẻ nhất mà đóng trọn lớp với `_winapi.CreateJunction`:
    - Với **junction đứt** (`dut -> vang`): tạo tạm thư mục `vang.mkdir()`, gọi `_winapi.CreateJunction(str(vang), str(dut))`, rồi xoá `vang.rmdir()` ngay trước khi chạy các lượt đọc C14.
    - Với **junction vòng** (`v1 <-> v2`): (a) tạo thư mục thật `v1.mkdir()`, gọi `_winapi.CreateJunction(str(v1), str(v2))` (reparse buffer của `v2` ghim đường dẫn `v1`), rồi đổi tên `os.rename(v2, tam_v2)` và xoá `v1.rmdir()`; (b) tạo thư mục thật `v2.mkdir()`, gọi `_winapi.CreateJunction(str(v2), str(v1))` (reparse buffer của `v1` ghim đường dẫn `v2`), rồi xoá `v2.rmdir()` và đổi tên `os.rename(tam_v2, v2)`. Khi đó cả `v1` lẫn `v2` đều là junction trỏ chéo sang đường dẫn của nhau mà không bị `GetFinalPathNameByHandleW` rút gọn. (Đường đắt hơn là gọi `cmd /d /c mklink /J` như dòng 8937, tốn thêm 4 lần spawn tiến trình `cmd.exe` cho mỗi lượt ca/mutant).
  - *Ca test khoá nó:* Bổ sung tiền kiểm độc lập ngay sau khi dựng `dut` và `v1`/`v2` trong `r1757_workspace` cho từng `loai in fx.LK`: xác nhận `os.path.lexists(dut) and not os.path.exists(dut)` (đứt thật) và `os.path.lexists(v1) and os.path.lexists(v2)` kèm `Path(dut).resolve(strict=True)` và `Path(v1).resolve(strict=True)` đều ném `(OSError, RuntimeError)` trên Windows native; chạy `r1757_workspace` đạt đủ `14/14` ID và giết đủ `r1757_K4_1`, `r1757_K4_2`, `r1757_K4_3` trên máy Windows M3 ngoài sandbox.
  - *Bản vá này có thể đẻ ra gì:* (1) Nếu tạo tạm `vang.mkdir()` để dựng `dut` mà quên `vang.rmdir()` trước vòng đọc `sai`, `C14-vang` và `C14-dut:junction` sẽ biến thành thư mục sống có trust dương và làm đỏ hoặc sai lệch ca; (2) thêm dòng dựng junction có thể đẩy tổng dòng thêm vượt trần 370 nếu không gộp gọn cùng chỗ sửa F1–F5.

---

### F1 (Mang sang từ lượt 1) · Mức `P2` · Lớp `bien-quan-sat-tac-dung-phu-chua-kin`
- **Mô tả & Quét toàn lớp:** Biên quan sát `_r1757_doc` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9377-L9469)) chưa đóng kín các đường truy xuất tương đương trong bảng §4.5:
  1. `Env` kế thừa `dict` nhưng chỉ bọc `__contains__`, `__getitem__`, `get` → bỏ lọt `__iter__`, `keys`, `items`, `values`, `copy`, `pop`, `popitem`, `setdefault` (`dict(os.environ.items())` đọc trọn biến ngoài tập); trên POSIX còn bỏ sót hoàn toàn `os.environb` (chứa môi trường thật của tiến trình cha) và `os.putenv`/`os.unsetenv`.
  2. Lớp mở tệp chỉ bọc `builtins.open`, `io.open`, `os.open` → bỏ lọt primitive tầng dưới `io.FileIO` (`_io.FileIO`), `io.open_code` (`_io.open_code`) và `_io.open` (cho phép đọc tệp hook/credential hoặc mở ghi rồi hoàn nguyên trên `W` mà `sk=[]` và `fx.anh()` không thấy).
  3. Lớp mạng chỉ bọc `socket.socket`, `socket.create_connection`, `socket.getaddrinfo`, `socket.socket.connect` → bỏ lọt `socket.socket.connect_ex` trên socket đã có.
  4. Phân loại đích trong `mo()` dùng `nhan.get(str(tep), "khac")` trên chuỗi thô chưa chuẩn hóa → đường dẫn chưa rút gọn (như `W/.git/hooks/../hooks/pre-commit`) hoặc khác dạng dấu phân cách bị gán nhãn `"khac"` thay vì `"hook"`/`"mcp"`, và tệp khác dưới `W/.git/hooks/` hay cấu hình hook dự án `W/.claude/settings*.json` chưa được phân loại vào `"hook"`.
- **Bằng chứng tự đo:** Xem bảng mục 3 ở trên (cả 6 phép đo thực nghiệm trên H đều trả `sk=[]` hoặc sai nhãn `('doc', 'khac')`).
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Trong `_R1757_CAM`, `_r1757_doc` và danh sách tự kiểm `thu` của `r1757_neo_va_bo_chan` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9377-L9469), [launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9634-L9645)), vì mọi ca và mọi mutant `r1757_*` đều đi qua đúng một khung quan sát này.
  - *Vá thế nào:* (1) Cho `Env` kế thừa `collections.abc.Mapping` (không kế thừa `dict` để chặn đường C-level đọc thẳng bảng băm `dict`), chỉ lưu dữ liệu trong biến đóng kín, kiểm khóa ở `__getitem__`, `__iter__`, `__len__` (lặp toàn bộ môi trường khi có khóa ngoài `CLAUDE_CONFIG_DIR` hoặc gọi trên `os.environb` đều ghi `("bien", "ngoai_tap")`), và bọc/chặn thêm `os.environb` (khi `hasattr(os, "environb")`), `os.putenv`, `os.unsetenv`; (2) bọc thêm `io.FileIO` / `_io.FileIO`, `io.open_code` và `_io.open` (chú ý: `builtins.open` và `io.open` bên dưới gọi `io.FileIO`, nên khi `mo()` chuyển tiếp `mo_that(tep, ...)` cho phép đọc hợp lệ `F`, dùng cờ re-entrancy quanh `mo_that` để không chặn nhầm và không đếm hai lần theo đúng §4.5); (3) bọc thêm `socket.socket.connect_ex`; (4) chuẩn hóa đích `tep` bằng `os.path.abspath(os.fspath(tep))` (khi đổi được sang path) trước khi tra bảng `nhan` và nhận mọi đường dẫn nằm dưới `W/.git/hooks` hoặc `W/.claude` là `"hook"`.
  - *Ca test khoá nó:* Mở rộng danh sách `thu` trong `r1757_neo_va_bo_chan` để gọi thật `os.environ.items()`, `os.environb.get(b"HOME")` (trên POSIX), `io.FileIO(fx.hook)`, `io.FileIO(fx.moi, "wb")`, `io.open_code(str(fx.hook))`, `sock.connect_ex(...)` và đường dẫn hook chưa rút gọn, đòi tất cả đều bị chặn trước tác dụng với đúng nhãn sự kiện. Đột biến bỏ bất kỳ patch nào trong nhóm trên phải làm `r1757_neo_va_bo_chan` đỏ.
  - *Bản vá này có thể đẻ ra gì:* Bọc `io.FileIO` mà không đặt cờ cho phép trong lúc `mo_that` mở `F` (hoặc trong lúc `lay_nha`/`rs`/`la_dir` chạy) sẽ làm chính lần mở hợp lệ `U/.claude.json` bị chặn nhầm hoặc bị đếm đúp `F=2`.

---

### F2 (Mang sang từ lượt 1) · Mức `P2` · Lớp `ca-nghiem-thu-co-mat-khong-do`
- **Mô tả & Quét toàn lớp:** Trong `r1757_noi_dung` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9439-L9442), dòng 9496), cả `C05a` (`PermissionError`) và `C05b` (`OSError(5, S)`) đều ném ngoại lệ ngay lúc gọi `open`, chưa có biến thể nào mở tệp thành công rồi ném `OSError` lúc gọi `.read()`. Quét toàn bộ các ca tiêm lỗi khác của §4 (`C14-phan-giai:tiem` tiêm tại `Path.resolve`, `C14-is_dir:tiem` và `C17g` tiêm tại `Path.is_dir`, `C17b–c` tiêm tại `Path.home`): tất cả các điểm ấy đều tiêm đúng hàm đích duy nhất mà bước quyết định gọi; chỉ riêng bước 4 có hai thao tác I/O tách biệt (`open(...)` và `f.read()`) mà cả hai ca `C05a`, `C05b` đều dồn vào `open`.
- **Bằng chứng tự đo:** Xem bảng mục 3 ở trên: bản sao đột biến của `_doc_trust_claude` đưa `tho = f.read()` ra ngoài khối `try...except OSError:` vẫn qua `r1757_noi_dung` (`('qua', 'r1757_noi_dung')`), trong khi lỗi `f.read()` thật làm lộ nguyên `OSError: [Errno 5] r1757-SENTINEL-q7`.
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Trong `mo()` của `_r1757_doc` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9435-L9442)) và hàng `C05b` của `r1757_noi_dung` (dòng 9496).
  - *Vá thế nào:* Giữ `C05a` tiêm `PermissionError(S)` lúc `open`; còn với `C05b` ("lỗi I/O khác khi đọc"), cho `mo()` mở tệp (hoặc trả context-manager đối tượng tệp giả) thành công rồi mới ghi sự kiện `("loi_doc", ...)` và ném `OSError(5, S)` bên trong phương thức `read()`.
  - *Ca test khoá nó:* Với `C05b` ném ở `f.read()`, kiểm kết quả vẫn là `config_unreadable`, `H/F = 1/1`, không rò sentinel `S`, và bản sao đột biến tách `f.read()` ra ngoài `try...except OSError:` (hoặc `r1757_K2_2`) phải làm `r1757_noi_dung` đỏ ở `C05b`.
  - *Bản vá này có thể đẻ ra gì:* Nếu đối tượng tệp giả của `C05b` không cài đủ `__enter__`/`__exit__` (context manager protocol), `with open(...) as f:` sẽ chết vì `AttributeError` thay vì đi tới `f.read()`, tạo tín dụng giả.

---

### F3 (Mang sang từ lượt 1) · Mức `P2` · Lớp `vuot-tran-kich-thuoc-khong-co-thu-tu-cat`
- **Mô tả & Quét toàn lớp:** `_r1757_ket` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9383)) chỉ so lực lượng `len(set(fx.da)) == len(fx.da) == mong` ở cả 6 ca `r1757_noi_dung` (`49`/`50`), `r1757_workspace` (`14`/`10`), `r1757_profile` (`35`), `r1757_tinh_moi` (`12`), `r1757_cach_ly` (`2`) và `r1757_neo_va_bo_chan` (`len(thu)`). Quét cả 6 ca: không ca nào đối chiếu `fx.da` với danh sách/tập ID kỳ vọng lập cố định theo hệ trước khi chạy như §4.6 bắt buộc, do Executor cắt bỏ để giữ tổng dòng thêm ở 368/370 (tự khai tại `BAO_CAO.md` §6.2), trái §6.1.
- **Bằng chứng tự đo:** `_r1757_ket(FakeFx(), 49)` với `FakeFx.da = ['X0', ..., 'X48']` đạt êm không báo lỗi; riêng ở `r1757_neo_va_bo_chan` dòng 9645, tham số kỳ vọng là `len(thu)` nên thêm hay bớt phần tử trong `thu` tự động đổi luôn kỳ vọng mà không chốt nào phát hiện.
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Tại `_r1757_ket` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9383)) và hằng danh sách ID theo hệ khai báo ở cấp module trước 6 hàm ca `r1757_*`.
  - *Vá thế nào:* Khai báo trước ở cấp module một bảng hằng ánh xạ từng ca sang danh sách/tuple ID kỳ vọng theo `LA_WINDOWS` (dựng từ hằng chuỗi ngắn gọn, tách độc lập khỏi vòng lặp thực thi của ca), rồi đổi `_r1757_ket(fx, mong_ds)` thành kiểm `not fx.loi and fx.da == list(mong_ds)` (kiểm đồng thời không trùng, không sót, không thừa và đúng thứ tự/tập ID đăng ký trước). Để vừa trần `≤ 370` dòng thêm, áp đúng thứ tự giảm chi phí hợp lệ của §6.1: rút gọn comment nhiều dòng đang chiếm ~25 dòng trong khối `r1757_*` và gộp các dòng khai báo hằng/helper lặp, tuyệt đối không cắt assertion hay ca test.
  - *Ca test khoá nó:* Tự kiểm trong `r1757_neo_va_bo_chan`: hợp tập ID kỳ vọng của hai nhánh `LA_WINDOWS=False` và `LA_WINDOWS=True` phải phủ trọn C01–C19, C17a–l, cách ly và bộ chặn; đột biến đổi tên 1 ID hoặc tráo 1 biến thể mà giữ nguyên tổng số phần tử phải làm `_r1757_ket` ném `TinHieuChotCa`.
  - *Bản vá này có thể đẻ ra gì:* Nếu sinh danh sách ID kỳ vọng bằng cách gọi lại chính biểu thức/vòng lặp của hàm test thì hai bên cùng sai như nhau (tự chứng); danh sách kỳ vọng phải độc lập với vòng chạy. Ngoài ra cần đo lại `git diff --numstat B0 H` để tổng dòng thêm không vượt 370.

---

### F4 (Mang sang từ lượt 1) · Mức `P3` · Lớp `doi-chung-b0-h-chua-so-tung-truong`
- **Mô tả & Quét toàn lớp:** `r1757_cach_ly` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9600-L9618)) mới kiểm cách ly trên 2 tuyến (`truc_tiep` `_probe_trust_claude` và `chay_cac_probe`), chưa có phép kiểm trực tiếp trong nhóm `r1757_*` đối chiếu đầy đủ các trường quyết định/sổ (`qd`, tập probe, ưu tiên lỗi, thông điệp, `rc`, pha, chi tiết, sự có mặt từng mục sổ, lý do override, số spawn probe, số `_phong`, marker, kết thúc child) qua các caller `check`, `run`, `resume`, Claude trực tiếp, shim, shell khai agent, `codex`, `agy`, `khong`, workspace và worktree theo §6.2. Vì diff `launcher.py` từ B0 tới H không sửa bất kỳ dòng nào ngoài định nghĩa `_doc_trust_claude` chưa có caller, hành vi runtime không đổi, nên mức nghiêm trọng là `P3` (thiếu phép đo khoá trực tiếp theo chữ đặc tả).
- **Bằng chứng tự đo:** Đo trên Windows: `r1757_cach_ly` chỉ thực thi đúng 2 ID `['truc_tiep', 'chay_cac_probe']`; các ca nền (`r09`, `r1335_*`) chạy riêng lẻ trên H nhưng không chụp/so từng trường sổ dưới bẫy `mock.patch.object(m, "_doc_trust_claude", side_effect=RuntimeError(...))`.
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Mở rộng ngay trong `r1757_cach_ly` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9600-L9618)).
  - *Vá thế nào:* Dưới cùng context `mock.patch.object(m, "_doc_trust_claude", side_effect=RuntimeError(...))`, chạy bảng tham số gọn qua `lenh_check` và `lenh_run` (in-process qua `m.main(...)`, không tốn subprocess nặng) cho các đại diện tuyến (`claude`, shim, vỏ shell có `--agent`, `codex`, `agy`, `khong`, `resume`, worktree/lỗi probe, `--bo-qua-probe`), kiểm `moi.call_count == 0` và đối chiếu tập khóa cùng các trường quyết định của `run.json` (`qd`/agent, `probe_da_chay`, `probe`, `bo_qua_probe_ly_do`, `trang_thai`, `giai_doan`, `ma_thoat`, `ly_do_dung`, số lần gọi `_probe_spawn` và `_phong`) với kỳ vọng nền cố định.
  - *Ca test khoá nó:* Đột biến `r1757_AC1` (hoặc đột biến nối `lenh_run`/`chay_cac_probe` sang `_doc_trust_claude`) phải làm đỏ tất cả các tuyến có `claude_trust` trong `r1757_cach_ly`, còn các tuyến `codex`/`agy`/`khong`/`check` giữ nguyên `cu.call_count == 0` và `moi.call_count == 0`.
  - *Bản vá này có thể đẻ ra gì:* Chạy `lenh_run` qua CLI subprocess cho mọi tổ hợp trên Windows sẽ làm tăng mạnh thời gian chạy suite và có thể chạm trần 370 dòng nếu không viết dạng bảng tham số gọn in-process với `_phong` giả lập.

---

### F5 (Mang sang từ lượt 1) · Mức `P3` · Lớp `bien-the-fixture-lech-chu`
- **Mô tả & Quét toàn lớp:** Tại `r1757_profile` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9559)), biến thể `C17h` dùng thư mục trống `d / "trong"` kèm override `{"F": trong / ".claude.json"}` thay vì trả chính thư mục home `fx.U` của fixture sau khi xoá `fx.F` theo §4.1 ("Mọi thay đổi dưới đây thay đúng phần được nêu") và §4.3 C17h ("Trả U hợp lệ, thiếu F"). Quét các biến thể còn lại C01–C19 và C17a–g, i–l: tất cả đều dùng đúng `fx.U` và `fx.W` (hoặc `fx.W0` cho C01a chuẩn), chỉ có `C17h` lệch sang thư mục trống `trong`.
- **Bằng chứng tự đo:** Trong `_R1757San`, `(fx.U / '.credentials.json').is_file()` là `True`, còn `trong` là thư mục trống không chứa `.credentials.json` mồi và buộc `_r1757_doc` phải đổi đích `F` sang `trong / ".claude.json"`.
- **Gợi ý cách vá (4 phần):**
  - *Vá ở đâu:* Tại `r1757_profile` ([launcher_test.py](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/.claude/dev/launcher_test.py#L9553-L9571)).
  - *Vá thế nào:* Bỏ thư mục `trong`; ở hàng `C17h` truyền chính `U` (`("C17h", U, "config_missing", 1, {})`), trước khi chạy `C17h` (cả `:md` và `:tm`) xoá `fx.F.unlink(missing_ok=True)` rồi khôi phục `fx.dat(duong)` ngay sau `C17h` cho `C17i`/`C17j` (vừa đúng nguyên văn §4.3 vừa tiết kiệm được biến `trong` và tham số `F` của `_r1757_doc` nếu chỉ `C19e` còn dùng).
  - *Ca test khoá nó:* `C17h:md` (`H/F = 1/1`) và `C17h:tm` (`H/F = 0/1`) đều nhận `nha=fx.U`, `F` mặc định là `fx.U / ".claude.json"`, trả `config_missing`, còn tệp mồi `fx.U / ".credentials.json"` vẫn hiện diện và không bị mở (`sk=[]`); đối chứng âm với `r1757_K5_7` vẫn giữ nguyên `config_missing`.
  - *Bản vá này có thể đẻ ra gì:* Nếu xoá `fx.F` cho `C17h` mà quên ghi lại `fx.dat(duong)` trước khi chạy sang `C17i-*` và `C17j`, toàn bộ `C17i` và `C17j` phía sau sẽ bị đỏ dây chuyền với `config_missing`.

---

## 5. Bảng lớp của lượt 2 (`INV-12` / ADR-0068 / ADR-0069 Q5)

- **Tổng số lớp trong bảng:** `6` lớp (`6` lớp đang mở, `0` lớp đóng).
- **Tổng số biểu hiện (finding) đang mở:** `6` (`1` P1, `3` P2, `2` P3).
- **Tín hiệu hội tụ & lớp lặp (ADR-0069 Q4):** Tập lớp mở cuối `ma/1` là $|U| = 5$; ở `ma/2` (trên cùng SHA H chưa qua vòng vá Executor) $|F| = 0 \Rightarrow |F|/|U| = 0/5$ (chuyển tiếp thứ nhất của chuỗi `ma`). Riêng lớp kế thừa `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` khởi điểm 2 lần tại §1.2, xuất hiện ở `ma/1` (lần 3) và còn mở ở `ma/2` (lần 4 — cần mục sổ `xet_lai_cach_lam` neo lượt `ma/2` theo Q4 mục 2 & Q6 trước khi đi tiếp; nếu xuất hiện thêm một lượt không `approve` nữa sẽ chạm ngưỡng dừng cứng lần 5).

| `class_slug` | Finding IDs lượt này | Trạng thái | Mức cao nhất còn mở | Nguồn lượt / SHA | Cách vá chung của lớp | Phép kiểm đóng lớp |
|---|---|---|---|---|---|---|
| `fixture-junction-windows-sai-tien-dieu-kien-api` | `F6` | `mo` | `P1` | `ma/2` · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Dựng junction đứt bằng tạo đích tạm → `CreateJunction` → xoá đích; dựng junction vòng bằng tạo đích thật tạm + `CreateJunction` + `os.rename` hoán vị để không vi phạm tiền điều kiện mở nguồn `GetFinalPathNameByHandleW` của `_winapi.CreateJunction`. | Chạy `r1757_workspace` trên Windows native ngoài sandbox đạt đủ `14/14` ID (cả `:symlink` và `:junction`), tiền kiểm đứt/vòng đạt, và 3 đột biến `r1757_K4_1..3` đều `OK giet 1/1`. |
| `bien-quan-sat-tac-dung-phu-chua-kin` | `F1` | `mo` | `P2` | `ma/1` → `ma/2` · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Đổi `Env` sang `Mapping` không kế thừa `dict` + chặn `os.environb`/`putenv`/`unsetenv`; bọc primitive tầng thấp `io.FileIO`, `io.open_code`, `_io.open` (có cờ re-entrancy cho `mo_that` mở `F`) và `socket.socket.connect_ex`; chuẩn hóa đường dẫn trước khi phân loại nhãn `hook`/`mcp`. | Tự thử mọi vector API thực trong `r1757_neo_va_bo_chan` (`environ.items()`, `environb`, `FileIO` đọc/ghi, `open_code`, `connect_ex`, đường dẫn hook chưa chuẩn hóa) đều bị chặn trước tác dụng và ghi đúng nhãn. |
| `ca-nghiem-thu-co-mat-khong-do` | `F2` | `mo` | `P2` | `ma/1` → `ma/2` · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Tách điểm tiêm lỗi I/O của C05 theo đúng hai pha của bước 4: `C05a` tiêm lúc `open`, `C05b` mở thành công và tiêm `OSError` bên trong `f.read()`. | Bản sao đột biến tách `f.read()` ra ngoài `try...except OSError:` của `_doc_trust_claude` phải làm `r1757_noi_dung` đỏ tại `C05b`. |
| `vuot-tran-kich-thuoc-khong-co-thu-tu-cat` | `F3` | `mo` | `P2` | Kế thừa §1.2 (2) → `ma/1` (3) → `ma/2` (4) · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Lập bảng hằng danh sách ID kỳ vọng độc lập theo hệ trước khi chạy cho cả 6 ca `r1757_*` và so bằng danh sách trong `_r1757_ket`; nén comment/khai báo theo thứ tự §6.1 để giữ tổng dòng thêm `≤ 370`. | `git diff --numstat B0 H` ≤ 370 dòng thêm trên đúng 2 tệp; đột biến đổi tên hoặc tráo 1 ID bất kỳ trong `fx.da` mà giữ nguyên số lượng phải làm `_r1757_ket` đỏ. |
| `doi-chung-b0-h-chua-so-tung-truong` | `F4` | `mo` | `P3` | `ma/1` → `ma/2` · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Mở rộng `r1757_cach_ly` bằng bảng tham số gọn kiểm `check`, `run`, `resume` qua các tuyến agent/shim/shell/worktree/override dưới bẫy chặn `_doc_trust_claude`, đối chiếu các trường quyết định và mục sổ với kỳ vọng nền. | `r1757_cach_ly` xanh trên cả hai hệ với `moi.call_count == 0`, đối chiếu đủ trường quyết định/sổ, và `r1757_AC1` làm đỏ đúng các tuyến có `claude_trust`. |
| `bien-the-fixture-lech-chu` | `F5` | `mo` | `P3` | `ma/1` → `ma/2` · `12c10b6edee5c5359e65ce4d15d37864b2bf368d` | Cho `C17h` dùng chính thư mục home `fx.U` đã xoá `fx.F` (rồi khôi phục `fx.F` sau `C17h`) thay vì thư mục trống `trong` kèm override `F`. | `C17h:md` và `C17h:tm` chạy trên `nha=fx.U` (vẫn có `.credentials.json` mồi) trả `config_missing` với `H/F` `1/1` và `0/1`, `C17i`/`C17j` phía sau và đối chứng âm `r1757_K5_7` giữ xanh. |

---

## 6. Phép đo trên Windows của Reviewer và Chỗ không đo được

### 6.1. Bảng cổng và phép đo thực hiện trong phiên review này
1. `git -C C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws status --porcelain` (và `--ignored`) **trước** khi đo: `rc=0`, output rỗng.
2. `python -B C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws\.claude\dev\launcher_test.py` (toàn bộ suite trên H trong workspace — **phép đo bổ sung của Reviewer, KHÔNG phải lượt M3 chính thức**):
   - Mã thoát: `rc=1` (thời lượng `10m06s`).
   - Dòng tổng kết nguyên văn:
     `329/350 ca DA CHAY QUA (tong 471, bo qua 121, hong 21) - KHONG DU: 121 ca BO QUA, chua do gi`
   - Phân tách theo trạng thái: `passed: 329` · `failed (hong): 21` · `skipped (bo qua): 121` · tổng đăng ký: `471`.
   - Trong 6 ca mới `r1757_*`: `5` passed (`r1757_noi_dung`, `r1757_profile`, `r1757_tinh_moi`, `r1757_cach_ly`, `r1757_neo_va_bo_chan`), `0` skipped, `1` failed (`r1757_workspace`). 20 ca hỏng còn lại thuộc tập nền do giới hạn môi trường sandbox (không có Git Bash chạy được mà chỉ có stub `WindowsApps\bash.exe` `rc=-999`, thiếu CLI `codex`/`rg` cho `doctor`, và sandbox chặn ACL/reparse).
3. `git -C C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws status --porcelain` (và `--ignored`) **sau** khi đo: `rc=0`, output rỗng.
4. `python -B C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws\.claude\dev\packet_loop.py doctrine-scan --root C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws`: `rc=0`, `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine`.
5. `python -B C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws\.claude\dev\packet_loop.py adr-song --root C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws`: `rc=0`, `adr-song: sạch — 68 ADR trên đĩa, 68 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])`.
6. `git -C C:\tl-win\session_015GtxrZ6AuRKKBF195zmZsH\ma1\ws diff --check 72800e38f73d28998c02a860fc24a91a56ec9ddd 12c10b6edee5c5359e65ce4d15d37864b2bf368d`: `rc=0`, sạch.

### 6.2. Danh sách 121 ca `BỎ QUA` nguyên văn trên Windows
```text
  BO QUA t03_git_gia_thoat_0_im_lang_van_bi_chan: bo qua tren Windows (can shim .cmd)
  BO QUA t28_qua_han_giet_ca_CON_CHAU: bo qua tren Windows (can kiem bang cay tien trinh that)
  BO QUA t33_stop_giet_that: bo qua tren Windows
  BO QUA t50_stop_roi_runner_KHONG_duoc_de_len_so: bo qua tren Windows (can kiem rieng)
  BO QUA t51_ma_thoat_ngoai_khoang_khong_bi_cat_cut: bo qua tren Windows (can tin hieu POSIX)
  BO QUA t55_doctor_nhan_python_khong_can_ten_python3: bo qua tren Windows (can shim khong duoi .exe)
  BO QUA t60_doctor_KHONG_tin_which_khi_cong_cu_khong_chay_duoc: bo qua tren Windows (can .exe rong)
  BO QUA t63_chau_phot_lo_SIGTERM_ma_bao_da_giet_ca_cay_la_noi_doi: ca nay dung SIG_IGN cua POSIX; duong Windows la t62
  BO QUA t67_chau_sinh_SAU_luc_chup_van_phai_bi_dem: dua tren SIGTERM cua POSIX; duong Windows la t62
  BO QUA t66_chau_setsid_roi_khoi_nhom_van_phai_bi_giet: setsid la khai niem POSIX; duong Windows la t62
  BO QUA t76_wrapper_thoat_khong_duoc_xoa_prompt_cua_chau: ca nhom tien trinh POSIX; Windows can fixture that rieng
  BO QUA t72_bi_ngat_KHONG_duoc_ghi_thanh_xong: SIGINT tren Windows khong cung ngu nghia; can ca rieng
  BO QUA t108_hook_phai_probe_CHAY_DUOC_khong_chi_CO_MAT: bo qua tren Windows (can shim .cmd cho fixture)
  BO QUA t103_nam_finding_cua_bot_review_PR128: khong co bash CHAY DUOC tren nen nay (da thu: ['/usr/bin/bash', 'C:\\Program Files\\Git\\bin\\bash.exe', 'C:\\Program Files\\Git\\usr\\bin\\bash.exe'])
  BO QUA t125_bridge_bo_bash_hong_dau_PATH_va_truyen_rc_hook_ve_nguyen_ven: bo qua tren Windows (can fake bash .exe chay duoc; duong POSIX do o CI ubuntu)
  BO QUA t126_bridge_hook_vuot_han_phai_rc124_khong_phai_treo_hay_0: bo qua tren Windows (can fake bash .exe chay duoc; duong POSIX do o CI ubuntu)
  BO QUA r925_chau_giu_ong_stderr_thi_khong_treo_va_KHONG_DO_DUOC: bo qua tren Windows (chau thua ke handle stderr can fixture rieng; duong POSIX do o CI ubuntu)
  BO QUA r1336_bang_m5_hai_validator_cung_ket_qua: BO QUA nua jsonschema (chua cai); nua stdlib da do
  BO QUA r1336_oracle_stdlib_khop_ngu_nghia_validator_that: BO QUA nua jsonschema (chua cai); nua stdlib da do
  BO QUA r345_chan_socket_that_ma_than_hook_van_chay_dung: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r345_cac_phep_do_cuc_bo_van_dung: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r345_lop_tham_import_van_co_rang: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r345_dot_bien_ba_phep_do_cuc_bo_lam_ca_dich_DO: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r347_tham_import_van_song_tren_python_truoc_310: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r347_dot_bien_bo_duong_lui_310_lam_ca_dich_DO: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r351_co_chi_thi_thi_KHONG_duoc_dat_moc: bo qua: khoi dat moc la shell POSIX
  BO QUA r351_KHONG_co_chi_thi_thi_van_phai_dat_moc: bo qua: khoi dat moc la shell POSIX
  BO QUA r348_goi_chi_co_CLI_khong_duoc_bao_dong_gia: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r348_dot_bien_bo_isidentifier_lam_ca_dich_DO: KHONG DO DUOC: khong dung duoc venv/pip (co the khong co mang)
  BO QUA r484_g2_hook_shell_scrub_truoc_probe: BO QUA shell POSIX; verified on WSL Linux
  BO QUA r484_g8_hook_scrub_kin_voi_bash_env: BO QUA shell POSIX; verified on WSL Linux
  BO QUA r484_g6_trust_posix_backslash_is_not_separator: POSIX literal backslash semantics measured on Linux
  BO QUA r484_g7_bridge_codex_co_mat_nhung_hong_van_hoan: BO QUA shim POSIX
  BO QUA r484_g7_hook_vang_codex_cai_cli_truoc_materialize: BO QUA shell POSIX
  BO QUA r484_g7_auth_doi_truoc_khi_thay_thi_giu_ban_moi: đo trên POSIX; nhánh Windows dùng cùng phép đọc lại trước os.replace
  BO QUA r1077_doctor_khong_shebang_chay_duoc_khong_BI_CHE: BO QUA shell POSIX
  BO QUA r1077_doctor_khong_shebang_hong_van_BI_CHE: BO QUA shell POSIX
  BO QUA r1077_probe_khong_chay_lai_khi_khong_phai_ENOEXEC: BO QUA shell POSIX
  BO QUA r1077_xac_thuc_khong_shebang_chay_duoc: BO QUA shell POSIX
  BO QUA r1077_retry_giu_argv_env: BO QUA shell POSIX
  BO QUA r1077_doctor_codex_status_khong_shebang: BO QUA shell POSIX
  BO QUA r1077_llm_khong_shebang_ten_tran_giai_PATH: BO QUA shell POSIX
  BO QUA r1077_PATH_rong_khong_bo_qua_wrapper_dau: BO QUA shell POSIX
  BO QUA r1077_cwd_dai_khong_keo_dai_duong_da_chay_duoc: BO QUA can getcwd Linux dai hon PATH_MAX
  BO QUA r1077_PATH_hop_dong_glibc: BO QUA can Linux (ETXTBSY, glibc)
  BO QUA r802_cai_rg_windows_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r802_hook_linux_rg_hong_van_thu_cargo: BO QUA shell POSIX
  BO QUA r802_hook_windows_khong_cai_in_dung_lenh: BO QUA shell POSIX
  BO QUA r1474_thieu_chuan_bi_thi_cai_dung_mot_lan: BO QUA shell POSIX
  BO QUA r1474_du_het_khong_cai_gi: BO QUA shell POSIX
  BO QUA r1474_trinh_cai_xanh_ma_do_lai_thieu_la_CHUA_DAT: BO QUA shell POSIX
  BO QUA r1474_cong_cu_tuy_chon_thieu_khong_cai: BO QUA shell POSIX
  BO QUA r1474_cong_cu_vang_khoi_ket_qua_do_la_thieu: BO QUA shell POSIX
  BO QUA r1474_ket_qua_do_hong_la_KHONG_DO_DUOC: BO QUA shell POSIX
  BO QUA r1474_do_hong_khong_pip_ruff: BO QUA shell POSIX
  BO QUA r1474_ten_la_trong_ban_ke_la_KHONG_DO_DUOC: BO QUA shell POSIX
  BO QUA r1474_hai_cong_cu_thieu_cai_ca_hai: BO QUA shell POSIX
  BO QUA r1474_ruff_lech_ban_ghim_thi_pip_dung_ban: BO QUA shell POSIX
  BO QUA r1474_hai_ban_ghim_ruff_la_KHONG_DO_DUOC: BO QUA shell POSIX
  BO QUA r1474_ruff_tran_lech_chi_canh_bao: BO QUA shell POSIX
  BO QUA r1474_probe_ruff_tran_treo_bi_cat: BO QUA shell POSIX
  BO QUA r1474_trinh_cai_lo_TERM_van_bi_giet: BO QUA shell POSIX
  BO QUA r1474_het_ngan_sach_khong_cai: BO QUA shell POSIX
  BO QUA r1474_bien_tran_khong_phai_so_dung_mac_dinh: BO QUA shell POSIX
  BO QUA r1474_tran_bang_0_ve_mac_dinh_so_0_dau_la_thap_phan: BO QUA shell POSIX
  BO QUA r831_cai_rg_linux_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r831_cai_rg_macos_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r831_cai_rg_linux_python_ham_ke_thua: BO QUA shell POSIX
  BO QUA r831_cai_rg_macos_python_ham_ke_thua: BO QUA shell POSIX
  BO QUA r1078_ham_python_khong_phai_python_khong_duoc_goi: BO QUA shell POSIX
  BO QUA r1078_py_dung_lai_khong_tuyet_doi_phai_thoat_4: BO QUA shell POSIX
  BO QUA r1079_n13_do_bash_cung_phai_loc_env_cha: BO QUA shell POSIX
  BO QUA r858_cai_linux_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r1404_cai_apt_update_roi_thu_lai: BO QUA shell POSIX
  BO QUA r1479_gian_cach_va_so_lan: BO QUA shell POSIX
  BO QUA r1479_thu_tu_sleep_update_va_ten_kenh: BO QUA shell POSIX
  BO QUA r1479_sleep_hong_van_cai_lai_va_giu_ma_lan_cuoi: BO QUA shell POSIX
  BO QUA r1479_bien_hong_ve_mac_dinh: BO QUA shell POSIX
  BO QUA r1479_khong_phai_apt_khong_thu_lai: BO QUA shell POSIX
  BO QUA r1479_kenh_rieng_tung_lan_thu_lai: BO QUA shell POSIX
  BO QUA r1479_source_khong_lot_bien: BO QUA shell POSIX
  BO QUA r1404_thu_lai_chot_chi_tiet: BO QUA shell POSIX
  BO QUA r858_cai_macos_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r858_cai_windows_chon_ban_chay_duoc: BO QUA shell POSIX
  BO QUA r858_cai_python_khong_in_thu_muc_ban_hong: BO QUA shell POSIX
  BO QUA r886_n3_chi_python3_DAT_va_do_dung_interpreter: BO QUA shell POSIX
  BO QUA r886_n1_bo_qua_tep_khong_thuc_thi: BO QUA X_OK khong co nghia tren Windows
  BO QUA r858_bat_buoc_bash_khong_dua_rg_hong_len_dau: BO QUA shell POSIX
  BO QUA r868_kenh_rieng_khong_doc_stdout_trinh_cai: BO QUA shell POSIX
  BO QUA r868_writer_muon_khong_lam_treo: BO QUA shell POSIX
  BO QUA r868_khong_bo_chon_doc_dong_cuoi: BO QUA shell POSIX
  BO QUA r868_doc_kenh_hong_thi_dung: BO QUA shell POSIX
  BO QUA r868_ghi_kenh_hong_thi_dung: BO QUA shell POSIX
  BO QUA r868_don_kenh_khi_loi: BO QUA shell POSIX
  BO QUA r868_vong_duyet_ung_vien: BO QUA shell POSIX
  BO QUA r1045_cong_cu_tuy_chon_vang_mat_khong_duoc_nhan_giu_path: BO QUA shell POSIX
  BO QUA r1045_bat_buoc_cong_cu_tuy_chon_thieu_khong_chan_cong_cu_sau: BO QUA shell POSIX
  BO QUA r1045_bat_buoc_cong_cu_bat_buoc_hong_van_dung: BO QUA shell POSIX
  BO QUA r1045_bat_buoc_kiem_cuoi_luot_source_hong_thi_dung_ca_loat: BO QUA shell POSIX
  BO QUA t156_con_song_esrch_va_mien_loi_proc_stat_theo_nhan: bo qua: nhanh /proc chi co tren Linux
  BO QUA t157_giet_cay_khi_stat_EACCES_van_tron_ven: bo qua: nhanh /proc chi co tren Linux
  BO QUA r743_con_song_tham_do_bang_stat_giu_errno_moi_phien_ban: bo qua: nhanh /proc chi co tren Linux
  BO QUA t158_comm_hong_SAU_luc_sinh_qua_han_khong_duoc_124_khi_con_song: bo qua: comm/prctl/proc chi co tren Linux
  BO QUA t159_chuong_trinh_ten_tieng_Viet_qua_han_phai_giet_duoc: bo qua: comm/proc chi co tren Linux
  BO QUA t160_giet_cay_chau_setsid_comm_hong_phot_lo_SIGTERM: bo qua: setsid/proc chi co tren Linux
  BO QUA t161_giet_cay_me_da_thoat_chau_cung_nhom_comm_hong: bo qua: nhom tien trinh/proc chi co tren Linux
  BO QUA r927_lay_mau_that_thay_sandbox_sau_exec_va_khong_doc_environ: can /proc cua Linux
  BO QUA r927_lay_mau_loi_doc_va_danh_tinh_doi_khong_bi_nuot: can /proc cua Linux
  BO QUA r927_canh_cha_doi_giua_hai_luot_quet: can /proc cua Linux
  BO QUA r1105_cha_zombie_ve_to_tien: can /proc cua Linux
  BO QUA r1105_chuyen_cha_xuyen_luot: can /proc cua Linux
  BO QUA r1105_tha_doc_lai_chuoi_to_tien: can /proc cua Linux
  BO QUA r1105_tien_trinh_that_ve_subreaper: can prctl(PR_SET_CHILD_SUBREAPER) cua Linux
  BO QUA r927_cmdline_tho_giu_doi_so_rong_qua_bo_giai_ma_that: phan _quet can /proc cua Linux
  BO QUA r1252_ghi_qua_dir_fd: bo qua: nen khong co dir_fd/O_NOFOLLOW (Windows dung nhanh du phong, xem _ghi_tep_0600)
  BO QUA r1252_status_va_chu_ky_byte_la: bo qua ve status: Windows khong tao duoc ten tep byte khong phai UTF-8
  BO QUA r1252_doi_to_tien_thu_muc_luot: bo qua: nen tu choi doi ten thu muc luot dang mo tep (do A10)
  BO QUA r1252_mo_thu_muc_luot_dung_mot_lan: bo qua: nen khong co dir_fd
  BO QUA r1252_bam_tep_khong_theo_lien_ket: bo qua: nen khong co FIFO/O_NOFOLLOW
  BO QUA r1335_giu_argv0_goc_khi_ghim_tep: BO QUA r1335_argv0: Windows van thay argv[0] bang duong da bam (venv Windows mac dinh la ban sao)
  BO QUA r1335_F4_ung_vien_exec_hong_sang_ung_vien_ke: BO QUA r1335_F4: shebang/errno exec la khai niem POSIX (nhanh chon ung vien dung chung, do tren Linux)
```

### 6.3. Chỗ không đo được (`KHÔNG_ĐO_ĐƯỢC`)
- **Tạo và đọc xuyên junction sống trên Windows trong sandbox:** `KHÔNG_ĐO_ĐƯỢC` — sandbox Windows của phiên review chặn `FSCTL_SET_REPARSE_POINT` (`PermissionError: [WinError 5] Access is denied` cho cả `_winapi.CreateJunction(str(t), str(j))` với `t` hiện hữu lẫn `cmd /d /c mklink /J`). (Phần tiền điều kiện mở nguồn của `_winapi.CreateJunction` xảy ra trước bước gắn reparse point nên vẫn đo được trực tiếp và xác lập F6).
- **Bare `ruff` lint trên máy Windows này:** `KHÔNG_ĐO_ĐƯỢC` (`not_measured`) — `C:\Program Files\Python312\python.exe` chưa cài module `ruff` (`No module named ruff`). Biên nhận Linux của Dispatcher trong hồ sơ ([ruff-B0.stdout](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/dispatcher/ruff-B0.stdout), [ruff-H.stdout](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/dispatcher/ruff-H.stdout)) ghi 5 lỗi `F841` sẵn có ở cả hai vế (`delta F = 0`).
- **`scripts/tl.py --selftest` trực tiếp trên checkout workspace:** `not_run` bởi Reviewer trên cây đang giao vì `--selftest` ghi fixture/state tạm vào `references/golden/fixtures/` và `scripts/.tl_state/` bên trong checkout (đã xác nhận qua `tep_doi` của [run-8917c588.json](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/thicong/run-8917c588.json#L188-L278)), trái ràng buộc không tạo/sửa/xoá tệp trong workspace của phiên review này.
- **Nhánh chỉ POSIX (`C11`, `C14-thieu-truoc-..`, `r1757_K3_3`, `os.environb`):** `KHÔNG_ĐO_ĐƯỢC` native trên Windows; đã đối chiếu qua biên nhận đo lại của Dispatcher trên Linux ([lt-H.stdout](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/dispatcher/lt-H.stdout), [db-H.stdout](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/ops/reviews/wp1769-ma-ag/dispatcher/db-H.stdout)).

---

## 7. Chốt phân loại Windows theo đúng thứ tự ADR-0060 M3

Xét tuần tự từng bước của `ADR-0060` M3 ([0060-dieu-kien-merge-va-moc-ready.md](file:///C:/tl-win/session_015GtxrZ6AuRKKBF195zmZsH/ma1/ws/docs/adr/0060-dieu-kien-merge-va-moc-ready.md#L43-L68)), dừng ở bước đầu tiên khớp:
1. **Bước 1 (PR thuộc làn lưu trữ M8):** Không khớp — đây là ứng viên mã/test của packet `wp1769`.
2. **Bước 2 (Chạm đường dẫn/từ khoá/khai báo bắt buộc Windows):** **KHỚP NGAY TẠI BƯỚC 2 ⇒ Chốt phân loại M3: `windows: required`** (khớp đồng thời cả ba vế: diff chạm `.claude/dev/launcher.py` và `.claude/dev/launcher_test.py` thuộc `.claude/dev/**`; diff thêm dòng chứa `platform.system`, `subprocess`, `encoding=` trong tệp `*.py`; đặc tả `wp1769-r2.md` khai `windows: required` tại §1 và §1.3.2). Dừng phân loại tại Bước 2.

**Trạng thái hiện thời của nghĩa vụ thực thi M3 ((a) → (b) → (c)):**
- M3 hiện đang đứng **trước bước (a) — `not_run` (chưa thực hiện)**: chưa có lượt đo cặp nền B0 và ứng viên H dựng trong cùng một lệnh trên máy Windows của chủ kho (Desktop hoặc ASUS) qua Desktop Commander theo `ADR-0057`/`0058`/`0059` và `ADR-0060` M3–M4 (§8.3).
- Phép đo của Reviewer trong phiên Antigravity này chỉ chạy đơn lẻ trên H trong sandbox (có 121 ca `BỎ QUA`, không có cặp A/B B0–H cùng lệnh), **chỉ là phép đo bổ sung của Reviewer và KHÔNG thay thế lượt native B0/H chính thức của chủ kho**. Hơn nữa, với lỗi **F6 (`P1`)** ở `r1757_workspace` nằm ngay trong write set, ứng viên H hiện hành chắc chắn chưa thể đạt điều kiện xanh M3 (b)–(c) nếu đem chạy trên máy chủ kho trước khi vá F6.

---

KET_LUAN: changes_requested

```json
{
  "schema": "verdict_lop.v1",
  "packet_id": "wp1769",
  "loai": "ma",
  "luot": 2,
  "doi_tuong": "12c10b6edee5c5359e65ce4d15d37864b2bf368d",
  "luc": "",
  "reviewer": {
    "provider": "google_antigravity",
    "model_family": "gemini"
  },
  "nguon": "conversation://3a3bb692-8be1-485d-87bb-261c787905a6",
  "ket_luan": "changes_requested",
  "findings": [
    {
      "id": "F1",
      "class_slug": "bien-quan-sat-tac-dung-phu-chua-kin",
      "muc": "P2"
    },
    {
      "id": "F2",
      "class_slug": "ca-nghiem-thu-co-mat-khong-do",
      "muc": "P2"
    },
    {
      "id": "F3",
      "class_slug": "vuot-tran-kich-thuoc-khong-co-thu-tu-cat",
      "muc": "P2"
    },
    {
      "id": "F4",
      "class_slug": "doi-chung-b0-h-chua-so-tung-truong",
      "muc": "P3"
    },
    {
      "id": "F5",
      "class_slug": "bien-the-fixture-lech-chu",
      "muc": "P3"
    },
    {
      "id": "F6",
      "class_slug": "fixture-junction-windows-sai-tien-dieu-kien-api",
      "muc": "P1"
    }
  ],
  "bang_lop": [
    {
      "class_slug": "bien-quan-sat-tac-dung-phu-chua-kin",
      "finding_ids": [
        "F1"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "ca-nghiem-thu-co-mat-khong-do",
      "finding_ids": [
        "F2"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "vuot-tran-kich-thuoc-khong-co-thu-tu-cat",
      "finding_ids": [
        "F3"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P2"
    },
    {
      "class_slug": "doi-chung-b0-h-chua-so-tung-truong",
      "finding_ids": [
        "F4"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "bien-the-fixture-lech-chu",
      "finding_ids": [
        "F5"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P3"
    },
    {
      "class_slug": "fixture-junction-windows-sai-tien-dieu-kien-api",
      "finding_ids": [
        "F6"
      ],
      "trang_thai": "mo",
      "muc_cao_nhat_con_mo": "P1"
    }
  ],
  "doi_chieu": [
    {
      "finding_id_truoc": "F1",
      "class_slug": "bien-quan-sat-tac-dung-phu-chua-kin",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Tự đo trên _r1757_doc của H (12c10b6e): dict(os.environ.items()) đọc trọn {'R1757_BIEN': 'r1757-SENTINEL-q7'} với sk=[]; io.FileIO(fx.hook, 'rb').read() và io.open_code(str(fx.hook)).read() trả nguyên b'r1757-SENTINEL-q7' với sk=[]; io.FileIO(fx.moi, 'wb') ghi đè rồi hoàn nguyên byte cũ trả 'xong' với sk=[] (lọt cả fx.anh()); sock.connect_ex(('127.0.0.1', 9)) chạm thẳng HĐH (10013) với sk=[]; mở đường dẫn hook chưa chuẩn hoá bị gán nhãn ('doc', 'khac') thay vì ('doc', 'hook'); trên POSIX os.environb cũng chưa được bọc."
    },
    {
      "finding_id_truoc": "F2",
      "class_slug": "ca-nghiem-thu-co-mat-khong-do",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Trong launcher_test.py dòng 9440–9442 và 9496, cả C05a lẫn C05b đều ném lỗi qua loi_mo ngay trong mo() (lúc open), không có ca nào ném OSError trong f.read(). Tự đo trên bản sao đột biến tách f = open(...) vào try...except OSError và đưa tho = f.read() ra ngoài try: cham_mot_ca(r1757_noi_dung) vẫn trả ('qua', 'r1757_noi_dung'), trong khi lỗi f.read() thật làm _doc_trust_claude nổ ngoại lệ chưa bắt OSError: [Errno 5] r1757-SENTINEL-q7."
    },
    {
      "finding_id_truoc": "F3",
      "class_slug": "vuot-tran-kich-thuoc-khong-co-thu-tu-cat",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Trong launcher_test.py dòng 9383, _r1757_ket chỉ kiểm len(set(fx.da)) == len(fx.da) == mong (riêng dòng 9645 truyền len(thu) tự tính từ vòng lặp). Tự đo truyền FakeFx.da = ['X0'..'X48'] vào _r1757_ket(FakeFx(), 49) vẫn đi qua không ném TinHieuChotCa, trái §4.6 (đòi lập danh sách ID trước chạy rồi so tập) và §6.1."
    },
    {
      "finding_id_truoc": "F4",
      "class_slug": "doi-chung-b0-h-chua-so-tung-truong",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Đọc launcher_test.py dòng 9600–9618 và đo r1757_cach_ly trên Windows: chỉ thực thi 2 ID ['truc_tiep', 'chay_cac_probe'], chưa có phép so từng trường quyết định và từng mục sổ giữa B0 và H qua đủ các tuyến check, run, resume, Claude trực tiếp, shim, shell khai agent, codex, agy, khong, workspace và worktree như §6.2 yêu cầu."
    },
    {
      "finding_id_truoc": "F5",
      "class_slug": "bien-the-fixture-lech-chu",
      "nhan": "CHƯA VÁ",
      "bang_chung": "Đọc launcher_test.py dòng 9553, 9559 và tự đo trên _R1757San: fx.U có .credentials.json mồi ((fx.U / '.credentials.json').is_file() == True), nhưng C17h truyền thư mục trống d / 'trong' ((trong / '.credentials.json').is_file() == False) kèm override F=trong / '.claude.json' thay vì trả chính fx.U đã xoá fx.F theo §4.1 và §4.3."
    }
  ]
}
```

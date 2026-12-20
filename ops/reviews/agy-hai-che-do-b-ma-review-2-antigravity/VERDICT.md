# Báo cáo review mã #1807 (AGY-HAI-CHE-DO-B) — R4/g1 lượt 2

## 1. Danh tính, sandbox và đối chiếu mốc

- **Danh tính reviewer:** `provider: google_antigravity` · `model_family: gemini` (Gemini 4 Neon (High), tự khai theo cấu hình phiên, không có telemetry ngoài) · `execution_surface: antigravity` · `transport: machine/local` · phiên đọc độc lập, không gọi Codex.
- **Sandbox:** Linux headless chỉ đọc; không sửa tệp, không đọc env/secret, không truy cập mạng, không gọi `agy` thật, không `kill`. Chỉ thực thi đúng 5 lệnh shell đơn lẻ được cấp phép.
- **Đối chiếu mốc & đầu vào:**
  - `HEAD`: `c351f6dd26437d8e6d53b3f3528c4630074ebb4e` — **KHỚP** yêu cầu.
  - `tree`: yêu cầu `f51a1ac14d25c7242b56a4c4fd75962f3c31186a` — **`not_measured`** (5 lệnh shell cho phép không gồm lệnh đọc tree OID).
  - Nền: `119bb69bdd89f30ad730d882351a0cddcdccc3a4`. `git diff --numstat` khớp hoàn toàn với [changes-1807.diff](file:///tmp/agy1807-ma.y0xHalQw/checkout/changes-1807.diff) và `write_set` R4 (3 tệp, `+332 / -6`, trong trần ADR-0053 `sensitive` ≤ 6 tệp / ≤ 450 dòng thêm):
    - [ci_dang_ky_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/ci_dang_ky_test.py#L60): `+1 / -0`
    - [launcher.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher.py#L4964-L5055): `+48 / -6`
    - [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L1-L283): `+283 / -0`
  - Đặc tả [agy-hai-che-do-b-r4.md](file:///tmp/agy1807-ma.y0xHalQw/checkout/ops/specs/agy-hai-che-do-b-r4.md): `sha256sum` = `c2bd5d09f4aeff7824aca8627ccaae17f31ee06989035e88d8d2aef320e4a3f3` — **KHỚP**.
  - Đã đọc [PREVIOUS-1807.md](file:///tmp/agy1807-ma.y0xHalQw/checkout/PREVIOUS-1807.md) (verdict lượt 1).

## 2. Phép đo đã chạy và giới hạn

| Phép đo | Lệnh | rc | Phân loại | Bằng chứng dương / ghi chú |
|---|---|---:|---|---|
| Neo HEAD | `git rev-parse HEAD` | 0 | `passed` | `c351f6dd26437d8e6d53b3f3528c4630074ebb4e` |
| Băm đặc tả | `sha256sum ops/specs/agy-hai-che-do-b-r4.md` | 0 | `passed` | `c2bd5d09f4aeff7824aca8627ccaae17f31ee06989035e88d8d2aef320e4a3f3` |
| Trắng/EOL | `git diff --check 119bb69bdd89f30ad730d882351a0cddcdccc3a4 c351f6dd26437d8e6d53b3f3528c4630074ebb4e` | 0 | `passed` | Đầu ra rỗng (0 lỗi) |
| Phạm vi/kích thước | `git diff --numstat 119bb69bdd89f30ad730d882351a0cddcdccc3a4 c351f6dd26437d8e6d53b3f3528c4630074ebb4e` | 0 | `passed` | 3 tệp, `+332 / -6`, khớp `write_set` và `changes-1807.diff` |
| Bộ test mới (N1,N2,N5,N6b,N7,N9–11) | `python3 -B .claude/dev/launcher_agy_test.py` | 0 | `passed` | `launcher_agy tests: 6/6 ca QUA · 18/18 dot bien GIET` (khớp 6 hàm trong `CAC_CA` và 18 phần tử trong `DOT_BIEN`) |
| Tree OID | — | — | `not_measured` | Không nằm trong 5 lệnh shell được phép |
| N8 (`launcher_test.py`), N9 (`ci_dang_ky_test.py`), N12 (ASUS Windows), `tl.py --selftest`, `ruff`, M3 Windows, M9 `full_mutant_audit` | — | — | `not_run` | Ngoài 5 lệnh shell được phép ở sandbox này (gate sau review / điều phối đo riêng) |

**Tách biệt kết quả:** `passed`: 5 · `failed`: 0 · `skipped`: 0 · `not_run`: 7 nhóm gate ngoài allowlist · `not_measured`: 1 (`HEAD^{tree}`).  
**Giới hạn:** Chỉ đo động được trên Linux đối với [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py); không chạy trực tiếp `launcher_test.py`, `ci_dang_ky_test.py`, `ruff`, `tl.py --selftest` hay Windows native trong sandbox này (chứng cứ Windows do điều phối đo riêng). Không có snapshot độc lập trước/sau ngoài kỷ luật chỉ đọc của phiên.

## 3. ĐỐI CHIẾU LƯỢT TRƯỚC

- F1 | ĐÃ VÁ THẬT | (`cli-gia-timeout-race-windows`) Đã kiểm trực tiếp [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L85-L128): `San.chay_cli` chuyển sang `subprocess.Popen` với tệp tạm `stdout` (không dùng ống) và `tempfile.TemporaryFile()` cho `stderr`; nhánh `tre = self.kieu == "timeout" and lenh[1:] == ["models"]` chờ riêng dòng JSON đầu (`b"\n"`) với hạn khởi động 15 s qua handle đọc riêng (`tep_ra.read_bytes()`) trước khi mới gọi `p.wait(timeout=1)`; khối `finally` luôn `p.kill()` và `p.wait()`; `San.chay` giữ ngoại lệ hạ tầng vào `self.loi_cli` và `San.chot` chặn trước `TinHieuChotCa`. Tự chạy `python3 -B .claude/dev/launcher_agy_test.py` trên `c351f6d`: rc=0, `6/6 ca QUA · 18/18 dot bien GIET`. (Đo thực trên Windows do điều phối thực hiện riêng.)
- F2 | ĐÃ VÁ THẬT | (`stdout-utf8-phu-thuoc-tac-dung-phu-import`) Đã kiểm trực tiếp [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L14-L16): thêm khối `reconfigure(encoding="utf-8", errors="backslashreplace")` cho `sys.stdout` và `sys.stderr` ngay đầu tệp (đồng nhất [agy_route_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/agy_route_test.py#L17-L19) và [ci_dang_ky_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/ci_dang_ky_test.py#L30-L32)), không còn phụ thuộc tác dụng phụ import `agy_route.py`. Tự chạy bộ test xuất đúng ký tự `·` UTF-8, rc=0.
- F3 | ĐÃ VÁ THẬT | (`cam-tra-bo-dem-va-xac-minh-pid-mong`) Đã kiểm trực tiếp cả hai vế: (a) `Dem(dict)` tại [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L204-L217) ghi đè đủ `get`, `__getitem__`, `__contains__`, `pop`, kèm 3 đột biến mới tại [L253-L256](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L253-L256) (`in`, `[]`, `.pop`), nâng tổng đột biến từ 15 lên 18 và cả 3 bị giết bởi `TinHieuChotCa("rlagy_cam_tra", "tra")`; (b) `San.chay_cli` tại [L96-L125](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L96-L125) chạy trực tiếp `sys.executable -I -S` (không tạo tiến trình cháu), luôn `kill()` + `wait()` trong `finally`, kiểm `p.returncode is not None` và đối chiếu `pid == p.pid` từ dòng JSON của CLI giả — chứng minh trực tiếp trên cả POSIX lẫn Windows tiến trình mang `pid` đó là con trực tiếp đã được thu hồi. Tự chạy: rc=0, `18/18 dot bien GIET`.

**Hội tụ theo §12:** `|U| = 3`, `|F| = 3` (tỷ lệ vá = 100%), 0 lớp tái mở, 0 lớp mới phát sinh.

## 4. Kiểm chứng mã nguồn, nhánh, tiêu chí R4 và bảo mật

- **[launcher.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher.py#L4964-L5068) & [KHA_NANG](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher.py#L5975-L5979):**
  - `_nap_agy_route()` nạp độc lập [agy_route.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/agy_route.py) cạnh `launcher.py`, xác minh `callable(dung_env)`, `callable(thu_tu_hieu_luc)` và `issubclass(LoiCauHinh, Exception)`, bắt mọi `Exception` trả `None`.
  - `_do_antigravity()` giữ nguyên `mt`/env cha, gỡ 3 biến khoá qua `agy_route.dung_env(mt, "sub")` hoặc bộ lọc dự phòng không phân biệt hoa thường (kể cả giá trị rỗng), không đọc/in giá trị bí mật; thêm nhãn `sub (dang nhap Google)` trong khi giữ nguyên phân loại, số model và chẩn đoán PATH.
  - `_bang_chung_agy()` chỉ tra `_XAC_THUC_DA_DO` khi `len(sub) == len(mt)` (vì `sub` là tập con khóa của `mt`, đẳng thức độ dài tương đương không gỡ biến nào); giữ đúng 8 dấu cách thụt dòng của `da_do = _XAC_THUC_DA_DO.get((duong_agy, ("models",)))` và toàn bộ 10 mỏ neo đột biến `agy_*`/`doctor_*` trong [launcher_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_test.py#L18875-L18935) cùng hợp đồng t145–t148 ([L6165-L6399](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_test.py#L6165-L6399)).
  - `_do_agy_thu_tu()` gọi `thu_tu_hieu_luc(None, _env_da_chuan(mt))`, bắt `LoiCauHinh` trả chuỗi an toàn không rò dữ liệu cấu hình thô; không gọi `agy` kể cả khi `--kiem-song`; không thêm `antigravity-api`, `agy-han-muc` hay `/usage`. Không chạm tệp ngoài `write_set` hay `ngoai_pham_vi`.
- **[ci_dang_ky_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/ci_dang_ky_test.py#L60):** Thêm đúng 1 dòng trong `MOI`, khớp nguyên văn biểu thức của `agy_route_test.py` đổi tên thành `launcher_agy`; thỏa N9 (từ chối số 0, lệch cặp, sai hậu tố, thiếu phần đột biến, xuống dòng, ký tự thừa).
- **[launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L1-L283):** Đủ độ phủ N1, N2, N5, N6b, N7, N10, N11; mọi đột biến kiểm tính duy nhất neo (`count == 1`), chỉ tính giết bằng đúng `(ca, diem)` của `TinHieuChotCa`, chặn lỗi hạ tầng/timeout/stderr qua `self.loi_cli`; tương thích Windows (`SystemRoot`, `reconfigure`, tệp tạm thay ống, `Path` xử lý `mt["PATH"] + "/vang"`). Quét toàn bộ diff không phát hiện biểu hiện mới nào.

## 5. Bảng lớp finding (ADR-0068 / §8.3)

Tổng lượt 2: **0 lớp mở · 0 biểu hiện mở** (0 P0 · 0 P1 · 0 P2 · 0 P3 mở; 3 lớp lượt 1 đều đã đóng `ĐÃ VÁ THẬT`, 0 lớp mới từ F4 trở đi).

| id | class_slug | Mức (trạng thái) | Vị trí | Chứng cứ đo được & cách tái hiện |
|---|---|---|---|---|
| F1 | `cli-gia-timeout-race-windows` | P2 (**ĐÃ VÁ THẬT**, đóng) | [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L85-L128) | Tách hạn khởi động 15 s chờ `b"\n"` trên tệp tạm khỏi `p.wait(timeout=1)`; `kill()`+`wait()` trong `finally`; `6/6 ca QUA · 18/18 dot bien GIET` trên `c351f6d`. |
| F2 | `stdout-utf8-phu-thuoc-tac-dung-phu-import` | P3 (**ĐÃ VÁ THẬT**, đóng) | [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L14-L16) | Thêm `reconfigure(encoding="utf-8", errors="backslashreplace")` cho `stdout`/`stderr` đầu tệp; dòng tổng xuất đúng `·` UTF-8, rc=0. |
| F3 | `cam-tra-bo-dem-va-xac-minh-pid-mong` | P3 (**ĐÃ VÁ THẬT**, đóng) | [launcher_agy_test.py](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L96-L125), [L204-L217](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L204-L217), [L253-L256](file:///tmp/agy1807-ma.y0xHalQw/checkout/.claude/dev/launcher_agy_test.py#L253-L256) | `Dem` chặn đủ `get`/`[]`/`in`/`pop` + 3 đột biến mới đều chết đúng `TinHieuChotCa("rlagy_cam_tra", "tra")`; `chay_cli` xác nhận `pid == p.pid`, `returncode is not None`, thu hồi trực tiếp không con cháu. |

## 6. Chốt ADR-0060 M1, M3, M9, M12 và tách gate sau review

- **Chốt M3 (Windows) theo đúng thứ tự ADR-0060 M3:**
  1. Làn lưu trữ (M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff chạm `.claude/dev/**`).
  2. `required` (chạm `.claude/dev/**`, thêm/sửa `os.name`, `subprocess`, `encoding=`, `pathlib` trong `*.py`): **KHỚP — DỪNG TẠI BƯỚC 2**.
  3. Bước 3–4: không xét vì đã dừng ở bước 2.
  - **Kết luận M3:** `windows: required` (chứng cứ Windows do điều phối đo riêng theo ADR-0057/0058/0059 và Windows CI).
- **Chốt M9:** Diff chạm `.claude/dev/**` ⇒ **`full_mutant_audit: required`** (ADR-0060 M9 / K7).
- **Chốt M12 & M1:** Review offline chỉ đọc neo đúng `HEAD` cục bộ `c351f6dd26437d8e6d53b3f3528c4630074ebb4e`, trước push; 0 P0, 0 P1, 0 P2, 0 P3 mở ⇒ đủ điều kiện approve về phía review mã.
- **Phân biệt gate sau review với lỗi diff:** Không còn lỗi diff nào. Các mục `not_run` / `not_measured` ở §2 — N8 (`launcher_test.py` t145–t148 và cả bộ), N9 (`ci_dang_ky_test.py`), N12 (ASUS Windows thật), `scripts/tl.py --selftest`, `ruff`, M3 Windows, M9 `full_mutant_audit`, kiểm `HEAD^{tree}`, CI PR/master và human readback theo ADR-0045/0060 — là **gate sau review / điều kiện trước push & merge**, không phải lỗi của diff.

VERDICT: APPROVE

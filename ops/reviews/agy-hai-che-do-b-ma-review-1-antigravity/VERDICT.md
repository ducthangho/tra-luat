# Báo cáo review mã #1807 (AGY-HAI-CHE-DO-B) — R4/g1 lượt 1

## 1. Danh tính, sandbox và đối chiếu mốc

- **Danh tính reviewer:** `provider: google_antigravity` · `model_family: gemini` (mô hình chọn: Gemini 4 Neon (High), tự khai theo cấu hình phiên, không có telemetry ngoài) · `execution_surface: antigravity` · `transport: machine/local` · phiên đọc độc lập, không gọi Codex.
- **Sandbox:** Linux headless chỉ đọc; không sửa tệp, không đọc env/secret, không truy cập mạng, không gọi `agy` thật, không kill. Chỉ chạy đúng 5 lệnh shell được cấp phép.
- **Đối chiếu mốc & đặc tả:**
  - `HEAD`: `bee504aa4f1db7b453d5232e73e8e94a16004349` — **KHỚP** yêu cầu.
  - `tree`: yêu cầu `98926e5dcd2df7da1b98a4d1c5d9bebadddd0df1` — **`not_measured`** (bộ 5 lệnh shell cố định không gồm `git rev-parse HEAD^{tree}`).
  - Nền: `119bb69bdd89f30ad730d882351a0cddcdccc3a4`; `git diff --numstat` và [changes-1807.diff](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/changes-1807.diff) khớp 3 tệp thuộc đúng `write_set` R4 (`+299 / -6`, trong trần ADR-0053 `sensitive` ≤ 6 tệp / ≤ 450 dòng thêm):
    - [ci_dang_ky_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/ci_dang_ky_test.py#L60): `+1 / -0`
    - [launcher.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher.py#L4964-L5055): `+48 / -6`
    - [launcher_agy_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L1-L250): `+250 / -0`
  - Đặc tả [agy-hai-che-do-b-r4.md](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/ops/specs/agy-hai-che-do-b-r4.md): `sha256sum` = `c2bd5d09f4aeff7824aca8627ccaae17f31ee06989035e88d8d2aef320e4a3f3` — **KHỚP**.

## 2. Phép đo đã chạy và giới hạn

| Phép đo | Lệnh | rc | Trạng thái | Bằng chứng dương / ghi chú |
|---|---|---:|---|---|
| Neo HEAD | `git rev-parse HEAD` | 0 | `passed` | `bee504aa4f1db7b453d5232e73e8e94a16004349` |
| Băm đặc tả | `sha256sum ops/specs/agy-hai-che-do-b-r4.md` | 0 | `passed` | `c2bd5d09f4aeff7824aca8627ccaae17f31ee06989035e88d8d2aef320e4a3f3` |
| Trắng/EOL | `git diff --check 119bb69... bee504a...` | 0 | `passed` | Đầu ra rỗng (0 lỗi) |
| Phạm vi/kích thước | `git diff --numstat 119bb69... bee504a...` | 0 | `passed` | 3 tệp, +299/-6, khớp `write_set` & `changes-1807.diff` |
| Bộ test mới (N1,N2,N5,N6b,N7,N9-11) | `python3 -B .claude/dev/launcher_agy_test.py` | 0 | `passed` | `launcher_agy tests: 6/6 ca QUA · 15/15 dot bien GIET` (khớp 6 ca trong `CAC_CA`, 15 đột biến trong `DOT_BIEN`) |
| Tree OID | — | — | `not_measured` | Không có lệnh đọc tree trong 5 lệnh cho phép |
| N8 (`launcher_test.py`), N9 (`ci_dang_ky_test.py`), `tl.py --selftest`, `ruff`, N12 (ASUS Windows) | — | — | `not_run` | Ngoài 5 lệnh shell được phép ở lượt này (xem §5) |

**Giới hạn:** Không chạy được `launcher_test.py`, `ci_dang_ky_test.py`, `ruff`, hay phép thử Windows native trong sandbox này; không đo được trực tiếp `HEAD^{tree}` và không có snapshot độc lập trước/sau ngoài kỷ luật chỉ đọc của phiên.

## 3. Kiểm chứng mã nguồn, nhánh và tiêu chí R4

- **Lõi [launcher.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher.py#L4964-L5055) & [KHA_NANG](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher.py#L5975-L5979): ĐẠT về chức năng và bảo mật.**
  - `_nap_agy_route()` nạp [agy_route.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/agy_route.py) theo `Path(__file__).with_name(...)`, kiểm tra `callable(dung_env)`, `callable(thu_tu_hieu_luc)` và `issubclass(LoiCauHinh, Exception)`, bắt `Exception` trả `None`.
  - `_do_antigravity()` gọi `route.dung_env(mt, "sub")`, dự phòng lọc 3 biến khoá không phân biệt hoa thường kể cả biến rỗng, không sửa `mt`/env cha, không in giá trị khoá.
  - `_bang_chung_agy()` giữ nguyên 8 dấu cách thụt dòng của `da_do = _XAC_THUC_DA_DO.get((duong_agy, ("models",)))` để giữ nguyên mỏ neo đột biến `agy_bo_qua_ket_qua_doctor` của [launcher_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_test.py#L18888-L18940), và chỉ tra bộ đệm khi `len(sub) == len(mt)` (vì `sub` là tập con khóa của `mt`, đẳng thức độ dài tương đương không gỡ biến nào).
  - `_do_agy_thu_tu()` gọi `thu_tu_hieu_luc(None, _env_da_chuan(mt))`, bắt `LoiCauHinh` trả lý do an toàn không rò dữ liệu cấu hình thô; không gọi `agy` kể cả khi `--kiem-song`.
  - Đã đối chiếu tĩnh toàn bộ mục `antigravity`, `CONG_CU`, `LAM_DUOC_VIEC` và 13 mỏ neo đột biến `agy_*`/`antigravity_*` trong [launcher_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_test.py#L6044-L6217) và [launcher_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_test.py#L18888-L18940): giữ nguyên ký tự, không phá mục cũ, không chạm tệp ngoài `ngoai_pham_vi`.
- **Đăng ký [ci_dang_ky_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/ci_dang_ky_test.py#L60): ĐẠT.** Thêm đúng 1 dòng trong `MOI`, khớp nguyên văn biểu thức của `agy_route_test.py` đổi tên thành `launcher_agy`; thỏa N9 (từ chối số 0, lệch cặp, sai hậu tố, thiếu phần đột biến, xuống dòng, thêm chữ).
- **Bộ test [launcher_agy_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L1-L250):** Phủ tốt N1, N2, N5, N6b, N7, N10, N11 (có chốt `self.dang_chay` chống nuốt lỗi hạ tầng thành tín dụng giết giả). Tuy nhiên phát hiện **1 lớp P2** và **2 lớp P3** về độ tin cậy/tương thích Windows ở chính harness test này (bảng lớp dưới).

## 4. Bảng lớp finding (ADR-0068 / §8.3)

Tổng lượt 1: **3 lớp · 3 biểu hiện** (0 P0 · 0 P1 · **1 P2** · **2 P3**).

| id | class_slug | Mức | Vị trí | Chứng cứ & cách tái hiện | Cách vá chung & phép kiểm đóng lớp |
|---|---|---|---|---|---|
| F1 | `cli-gia-timeout-race-windows` | **P2** | [launcher_agy_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L87-L98) | Khi `self.kieu == "timeout"`, `San.chay` gọi `subprocess.run([sys.executable, "-I", "-S", "-c", CLI, ...], timeout=1)` rồi dòng 97 đọc `json.loads(out.readline())` vô điều kiện. Ngân sách 1 s gộp cả thời gian khởi chạy Python + nạp 4 mô-đun + flush dòng JSON đầu lẫn chờ timeout. Trên runner Windows (Defender/khởi động nguội thường vượt 1 s — xem tiền lệ `launcher.py:3455`) hoặc CI tải cao, con bị giết trước khi in dòng JSON ⇒ `out.readline()` rỗng ⇒ `JSONDecodeError`, làm đỏ oan `gate-registry`. **Tái hiện:** chèn `time.sleep(1.1)` trước `print(json.dumps(...))` trong `CLI` hoặc chạy dưới tải nặng ⇒ `rlagy_sub` sập `json.JSONDecodeError` thay vì qua. | Chuyển `San.chay` nhánh `timeout` sang `Popen`: chờ dòng JSON đầu xuất hiện trên `out` với hạn khởi động riêng (vd. 15 s) rồi mới chờ timeout ngắn và giết + `wait()` (trên Windows kèm dọn cây nếu có), đặt `self.dang_chay = False` nhất quán. Đóng lớp khi `rlagy_sub` và `rlagy_nap_loi` qua tất định kể cả khi khởi động con trễ >1 s. |
| F2 | `stdout-utf8-phu-thuoc-tac-dung-phu-import` | **P3** | [launcher_agy_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L1-L15), [L245](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L245) | Dòng tổng in ký tự `·` (U+00B7) nhưng đầu tệp không gọi `sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")` như [agy_route_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/agy_route_test.py#L17-L19) và [ci_dang_ky_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/ci_dang_ky_test.py#L30-L32). Hiện chỉ thoát lỗi trên Windows nhờ tác dụng phụ ngầm của `agy_route.py` lúc `rlagy_go` chạy trước; nếu `rlagy_nap_loi` chạy trước hoặc `agy_route.py` thôi đổi `sys.stdout` khi import, Windows không đặt `PYTHONUTF8=1` sẽ xuất byte `0xB7` (cp1252/cp1258) khiến `ci_dang_ky_test.py` giải mã thành `\xb7` và đánh ĐỎ mẫu `MOI` (hoặc `UnicodeEncodeError` trên cp437/ascii). | Thêm khối `for _s in (sys.stdout, sys.stderr): if hasattr(_s, "reconfigure"): _s.reconfigure(encoding="utf-8", errors="backslashreplace")` ở đầu `launcher_agy_test.py`. Kiểm bằng chạy bộ với `PYTHONIOENCODING=ascii` vẫn xuất đúng UTF-8 `·` và rc=0. |
| F3 | `cam-tra-bo-dem-va-xac-minh-pid-mong` | **P3** | [launcher_agy_test.py](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L97), [L182-L194](file:///tmp/agy1807-ma.xCgfl9Zv/checkout/.claude/dev/launcher_agy_test.py#L182-L194) | (a) `Dem(dict)` trong `rlagy_cam_tra` chỉ ghi đè `.get()`, không chặn `__getitem__`/`__contains__`/`pop` (hiện khớp `.get()` của mã, nhưng không chặn nếu tra bằng `in`/`[]`). (b) `San.chay` ghi `pid` vào `self.log` nhưng không ca nào kiểm tra lại tiến trình `timeout` đã thoát hẳn theo N11 (dù `subprocess.run` đã `kill()`+`wait()` con trực tiếp). | Ghi đè thêm `__getitem__`, `__contains__`, `pop` trong `Dem` (nâng độ phủ chốt N6b); và trên POSIX kiểm tra `os.kill(pid, 0)` báo `ProcessLookupError` sau ca `timeout` như `agy_route_test.py`. |

## 5. Chốt ADR-0060 M3, M9 và tách gate sau review

- **Chốt M3 (Windows) theo đúng thứ tự ADR-0060 M3:**
  1. Làn lưu trữ (M8 — chỉ `ops/reviews/**`, `ops/land/**` thụ động): **không khớp** (diff chạm `.claude/dev/**`).
  2. `required` (chạm `.claude/dev/**` hoặc thêm/sửa `os.name`, `subprocess`, `encoding=`, `pathlib` trong `*.py`): **KHỚP — DỪNG TẠI BƯỚC 2** (diff sửa/thêm 3 tệp `.claude/dev/*.py` và chứa đủ `os.name`, `subprocess`, `encoding=`, `pathlib`).
  3. Bước 3–4: không xét vì đã dừng ở bước 2.
  - **Kết luận M3:** `windows: required` (cần chạy hai lượt nền + ứng viên cùng lệnh trên máy Windows của chủ kho theo ADR-0057/0058/0059, cộng thêm vào Windows CI).
- **Chốt M9:** Diff chạm `.claude/dev/**` ⇒ **`full_mutant_audit: required`** (ADR-0060 M9 / K7).
- **Phân biệt gate sau review với lỗi diff:** Các mục chưa chạy ở lượt review đọc cục bộ này — N8 (`launcher_test.py` t145–t148 và toàn bộ), N9 (`ci_dang_ky_test.py` và `--chay`), N12 (ASUS Windows thật), `scripts/tl.py --selftest`, `ruff`, M3 Windows, M9 `full_mutant_audit`, CI PR/master — là **gate sau review / ngoài tập 5 lệnh sandbox**, **không** tính là lỗi diff. Tuy nhiên theo ADR-0060 M1 còn **1 P2 mở (`F1`)** và 2 P3 mở (`F2`, `F3`, cần đóng có bằng chứng hoặc chủ kho miễn neo exact SHA trước merge) nên chưa thể approve.

VERDICT: REQUEST_CHANGES

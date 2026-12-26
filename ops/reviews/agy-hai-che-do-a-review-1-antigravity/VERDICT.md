# Review mã agy-hai-che-do-a — Antigravity lượt 1 (commit 2d4566c)

- provider: google_antigravity · surface: antigravity · auth: GEMINI_API_KEY qua `tl agent-creds-exec --gemini`
- status: SUCCESS · duration_seconds: 205.931086162 · total_tokens: 127753

### Báo cáo Review: Packet #1802 (agy hai chế độ)

**BẢNG CLASS_SLUG**
| class_slug | Mức | Mô tả | Trạng thái |
|---|---|---|---|
| `thieu_test_khong_thay_agy` | P3 | Thiếu ca test xử lý rc=127 khi không tìm thấy agy (PATH hỏng hoặc biến trỏ sai) | Mở |
| `thieu_test_oserror_chay` | P3 | Thiếu ca test xử lý nhánh bắt `OSError` khi `subprocess.run` lượt chính ném ngoại lệ (rc=4) | Mở |

---

### 1. Đối chiếu D1–D10 và mục tiêu 1–8 của đặc tả với mã
- **D1 (Thứ tự hiệu lực & Tệp):** Mã kiểm tra đúng trình tự `--thu-tu` > `TL_AGY_ORDER_FILE` (mặc định `~/.tra_luat_agy.json`) > `TL_AGY_ORDER` > mặc định `sub,api`. File hỏng trả `rc 2` (hàm `doc_tep`), không dùng chung `~/.tra_luat_llm.json`.
- **D2 & D3 (Chuyển đường trước chạy, models trước /usage):** Đúng đặc tả. `kiem_sub` gọi `agy models` trước (trần 120s, không `--settings`), lỗi thì lập tức huỷ bỏ. Gọi `/usage` tiếp theo với `TL_AGY_USAGE_TIMEOUT` (mặc định 30s), nếu hỏng/treo trả rc=None thì tự sinh `han_muc=KHONG_DO_DUOC` và vẫn duyệt đường `sub`.
- **D6 (An ninh khoá):** Hàm `dung_env` gỡ toàn bộ `KHOA_GO`. Đường `api` kế thừa ĐÚNG một biến `GEMINI_API_KEY` từ `TL_GEMINI_API_KEY`. Nếu thiếu, tự chèn `tl agent-creds-exec --gemini` vào trước lệnh gọi agy.
- **Mục tiêu 8 (Đăng ký CI):** Mẫu regex ĐÃ đăng ký chuẩn xác vào `.claude/dev/ci_dang_ky_test.py` cho `MOI`.
- **Hoàn toàn khớp:** Không phát hiện bất kỳ chỗ lệch nào so với các quyết định kỹ thuật hay ý định của chủ kho.

### 2. Chạy test và thử nghiệm đột biến
- **Lệnh thực thi:** `timeout 600 python3 .claude/dev/agy_route_test.py`
- **Dòng tổng thực tế thu được:**
  ```text
  agy_route tests: 14/14 ca QUA · 18/18 dot bien GIET
  ```
- **Đột biến thử nghiệm thêm SỐNG (Báo cáo P3):**
  - **`thieu_test_khong_thay_agy`**: Trong `.claude/dev/agy_route.py` (dòng 242-244), đoạn mã `if not agy: ... return 127`. Khi đột biến điều kiện thành `if False:` trên bản sao ngoài cây, bộ test *vẫn báo xanh* ⇒ Chưa có bài test nào kiểm tra tình huống agy bị xoá/không vào PATH.
  - **`thieu_test_oserror_chay`**: Trong `.claude/dev/agy_route.py` (dòng 266-268), đoạn `except OSError` trả `return 4`. Khi sửa `return 4` thành `return 0`, bộ test *vẫn báo xanh* ⇒ Chưa có bài test nào đẩy lượt chạy thật vào tình huống ném `OSError`.

### 3. An ninh khóa
- **Không rò rỉ:** Biến khoá `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` hoàn toàn được gỡ khỏi môi trường khi đi qua `dung_env` đường `sub`.
- **Nhánh `api`:** Chỉ kế thừa một khoá hợp lệ duy nhất, nếu rỗng gọi uỷ quyền cho lệnh `tl agent-creds-exec`.
- Thông tin xuất ra `stderr` là các debug luồng (`nhóm`, `hạn mức`, `nguồn thứ tự`), tuyệt đối không dump nội dung biến môi trường.

### 4. Logic chuyển đường sau khi chạy & Vấn đề treo
- **Chuyển đường SAU khi chạy?** **Không có.** Sau khối lệnh `rc = subprocess.run(...)` (dòng 265), mã lập tức xét `if rc == 0: return 0` và nếu `rc != 0` thì in log *"KHONG chuyen duong"* và `return 4`. Hoàn toàn không lặp (`continue`) sang đường thứ hai.
- **Hiện tượng treo?** **Không treo cục bộ.** 
  - Khâu định tuyến (kiểm tra `models` & `/usage`) được bọc `stdin=subprocess.DEVNULL` và tham số `timeout=120` và `timeout=30`. Sẽ không bị chôn vùi trong OAuth prompt nếu agy bị đứng.
  - Lượt chạy `exec` thật thả trần `timeout` và kế thừa `stdin`, điều này là chủ ý vì agy cần nhận input tương tác từ user.

### 5. Windows
- **API POSIX?** Không. Mã dùng chuẩn tương thích như `subprocess.run`, `Path`, `os.environ`, và `shutil.which`. Không gọi `fcntl`, `os.fork` hay các sys-call độc quyền Unix.
- **Agy giả trên Test:** Mã test `agy_route_test.py` hoàn toàn có chèn bộ giả lập cmd: `agy_gia.cmd` trên nt (`if os.name == 'nt'`) nhờ vậy test giả hoạt động xuyên suốt, kể cả trên máy Windows.

VERDICT: APPROVE


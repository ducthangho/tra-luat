# Biên bản P0 — cách ly đường `sub` của agy (`.claude/dev/agy_route.py exec`)

Điều kiện O2 để mở đường gửi prompt của `agy_route.py exec` (packet AGY-SUB-MO-PROMPT, Issue #1869). Biên bản khai
**đúng** những gì router cách ly và những gì **không** cách ly được. Router giữ `P0_BIEN_BAN =
"ops/agy/bien-ban-p0.md@<sha256 64 hex thường>"` và kiểm băm byte thô của tệp này ngay trước khi gửi prompt; sửa tệp mà
không đổi hằng qua một packet mới thì đường gửi prompt đóng lại.

Mốc đo: mã `.claude/dev/agy_route.py` trên `origin/master` `bc3ae80` (đo 2026-12-23T21:15Z). Số dòng dẫn theo mốc ấy.

## 1. Danh mục đã cách ly

### 1.1. Thứ tự (`lenh_exec`)
Kiểm đối số → giải binary tuyệt đối + băm SHA-256 → kiểm nguồn tệp (1.3) → `agy --version` qua helper sàn `AGY_VER`
của `ops/cloud_agent_creds.py` (chạy rời, lỗi nạp hay đầu ra mâu thuẫn ⇒ `rc=2`) → `agy models` → `agy -p /usage` →
chốt O1/O2 → kiểm lại `binary_sha256` và `env_hash` (`kiem_lai_bien_nhan`) → gửi prompt.

### 1.2. Biến môi trường (`dung_env`) và thứ tự đường
- Gỡ mọi biến có tên `GEMINI`/`GOOGLE` kèm `KEY`, `TOKEN` hoặc `CREDENTIALS`, cùng `GOOGLE_GENAI_USE_VERTEXAI`,
  `TL_MASTER_KEY`, `TL_AGENT_CREDS_FILEID` (không phân biệt hoa thường).
- `thu_tu_hieu_luc` chỉ nhận đường `sub`; cờ, tệp thứ tự hay biến còn ghi `api` ⇒ `rc=2`.

### 1.3. Tệp cấu hình (`kiem_nguon_sub`)
- **Thư mục nhà ứng viên:** HỢP của `HOME`, `USERPROFILE`, `HOMEDRIVE`+`HOMEPATH`. Tập rỗng ⇒ chặn.
- **Ở mỗi thư mục nhà:** `~/.gemini/.env`, `~/.gemini/settings.json`, `~/.gemini/antigravity-cli/settings.json`.
- **Từ `cwd`:** `.env`, `.gemini/settings.json`, `.gemini/.env`, leo lên tới tổ tiên GẦN NHẤT là gốc kho hoặc một thư
  mục nhà; `cwd` ngoài cả hai thì chỉ kiểm đúng `cwd`. Các thư mục trên đường leo KHÔNG được kiểm
  `.gemini/antigravity-cli/settings.json`.
- **Bị chặn:** trong `.env` (dạng `KHOA=…` và `KHOA: …`), mọi khoá `GEMINI`/`GOOGLE` kèm `KEY`/`TOKEN`/`CREDENTIALS` và
  `GOOGLE_GENAI_USE_VERTEXAI`; trong `settings.json`, khoá ép provider, `selectedType`/`selectedAuthType` (không phân
  biệt hoa thường), mọi khoá chứa `API_KEY`/`APIKEY` có giá trị khác rỗng.
- **Fail-closed:** thư mục hay tệp không đọc được, lỗi UTF-8, JSON hỏng ⇒ chặn trước `--version`.

### 1.4. Cờ dòng lệnh (`_kiem_doi_so_exec`)
- Trước dấu `--` của đối số agy: chỉ nhận cờ trong `_CO_BOOL` và `_CO_GIA_TRI`; cờ lạ ⇒ từ chối. Cấm lặp cờ giá trị
  (trừ `--add-dir`), cấm giá trị bắt đầu bằng `-`, cấm `=` sau cờ bool, cấm 19 subcommand của `_LENH_CON_CAM`
  (`login`, `logout`, `mcp`, `models`, `usage`…) trước prompt.
- Ở mọi vị trí, kể cả sau `--`: từ chối `--settings`, `--provider`, `--model-provider`, `--api-key`, `--apikey`,
  `--auth`, `--auth-type`.
- `_CO_GIA_TRI` CHO PHÉP `--project`, `--add-dir`, `--agent`, `--resume`/`-r`, `--conversation`.

### 1.5. Binary
Đường dẫn tuyệt đối và SHA-256 của tệp được gọi (với wrapper `.cmd`/`.bat`/script/symlink: băm chính tệp ấy).
`kiem_lai_bien_nhan` kiểm lại băm và `env_hash` ngay trước prompt; nó KHÔNG kiểm lại tệp cấu hình.

## 2. Giới hạn đã khai — KHÔNG cách ly được

1. **TOCTOU tệp cấu hình:** tệp ở 1.3 có thể đổi giữa lúc kiểm và lúc gửi prompt.
2. **Kho đăng nhập hệ điều hành:** keyring, Credential Manager, phiên OAuth agy lưu sẵn — router không đọc, không kiểm.
3. **Nguồn ngoài danh mục:** tệp hay biến agy đọc mà 1.2–1.3 không liệt kê, kể cả thư mục mà `--project`/`--add-dir`
   trỏ tới, và thư mục trên đường leo không được kiểm `antigravity-cli/settings.json`.
4. **TOCTOU binary và wrapper:** binary có thể bị tráo giữa `kiem_lai_bien_nhan` và lúc chạy; giữa `--version` và
   `models`/`/usage` không kiểm lại băm; với wrapper, chỉ băm wrapper, không băm binary hay runtime thật nó gọi.
5. **TOCTOU của chính tệp P0:** tệp có thể đổi sau lúc kiểm băm. Băm chống trôi biên bản ngoài quy trình, KHÔNG chống
   chủ thể có quyền ghi cây kho (người sửa được tệp này cũng sửa được `agy_route.py`).
6. **Lời gọi trước chốt O2:** `agy --version`, `agy models`, `agy -p /usage` chạy trước chốt O1/O2, kể cả khi P0 sai.
7. **Runtime và tài khoản:** router không cách ly MCP, plugin, extension hay lưu trữ nội bộ của agy, và không xác minh
   định tuyến hay mức dùng phía tài khoản Google.

Gọi chung: `cach ly theo danh muc, chua chung minh day du`. Hằng `GIOI_HAN_CACH_LY` trong `agy_route.py` liệt kê đủ bảy
giới hạn này để biên nhận `bien_nhan_cach_ly.v1` khớp biên bản.

## 3. Lời chấp nhận của chủ kho (O2)

- Comment trên Issue #1869: `https://github.com/ducthangho/tra-luat/issues/1869#issuecomment-8008505657`
  (`ducthangho`, nguyên văn `O2: chấp nhận "cach ly theo danh muc, chua chung minh day du"`).
- Phạm vi: mọi lượt `agy_route.py exec` sau khi packet này land. Thu hẹp hay rút lại: đổi tệp này (băm đổi ⇒ đóng tới khi
  hằng được cập nhật qua packet mới).

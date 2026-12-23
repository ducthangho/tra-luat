# Biên bản P0 — cách ly đường `sub` của agy (`.claude/dev/agy_route.py exec`)

Biên bản này là điều kiện O2 để mở đường gửi prompt của `agy_route.py exec` (packet AGY-SUB-MO-PROMPT, Issue #1869).
Nó khai **đúng** những gì router đang cách ly và những gì **không** cách ly được. Router giữ `P0_BIEN_BAN` bằng
`ops/agy/bien-ban-p0.md@<sha256 của tệp này>` và kiểm băm mỗi lượt: sửa tệp mà không cập nhật hằng thì đường gửi
prompt đóng lại.

## 1. Danh mục đã cách ly (đo trên mã `agy_route.py` của `master` `6c047b9`)

- **Biến môi trường** (`dung_env`): gỡ mọi biến có tên `GEMINI`/`GOOGLE` kèm `KEY`, `TOKEN` hoặc `CREDENTIALS`,
  `GOOGLE_GENAI_USE_VERTEXAI`, `TL_MASTER_KEY`, `TL_AGENT_CREDS_FILEID` (không phân biệt hoa thường).
- **Tệp cấu hình** (`kiem_nguon_sub`, bước 2): trên HỢP các thư mục nhà ứng viên (`HOME`, `USERPROFILE`,
  `HOMEDRIVE`+`HOMEPATH`): `~/.gemini/.env`, `~/.gemini/settings.json`, `~/.gemini/antigravity-cli/settings.json`;
  `.env` và `.gemini/settings.json` (kèm `.gemini/.env`) từ `cwd` tới gốc kho/nhà bao quanh. Có khoá ép provider,
  `selectedType`/`selectedAuthType`, hoặc `GOOGLE_GENAI_USE_VERTEXAI` ⇒ chặn trước `models`.
- **Cờ dòng lệnh** (`_kiem_doi_so_exec`): từ chối `--settings`, `--provider`, `--model-provider`, `--api-key`,
  `--apikey`, `--auth`, `--auth-type` và mọi cờ ngoài danh sách cho phép.
- **Binary**: giải đường dẫn tuyệt đối, băm SHA-256, kiểm lại băm và `env_hash` ngay trước khi gửi prompt; `--version`
  đạt sàn `AGY_VER`.

## 2. Giới hạn đã khai — KHÔNG cách ly được

1. **Cửa sổ TOCTOU** đối với tệp cấu hình trên đĩa, giữa bước (2) và lúc gửi prompt: tệp có thể bị sửa sau khi đã kiểm.
2. **Kho đăng nhập của hệ điều hành** (keyring, Credential Manager, phiên OAuth agy lưu sẵn): router không đọc, không
   kiểm, và agy có thể dùng chúng.
3. **Nguồn ngoài danh mục ở mục 1**: mọi tệp hay biến mà agy đọc nhưng không có trong danh mục trên.

Gọi chung: `cach ly theo danh muc, chua chung minh day du`.

## 3. Lời chấp nhận của chủ kho (O2)

- Chủ kho chấp nhận ba giới hạn ở mục 2: comment trên Issue #1869 — `https://github.com/ducthangho/tra-luat/issues/1869#issuecomment-8008505657`.
- Phạm vi: mọi lượt `agy_route.py exec` sau khi packet này land. Muốn thu hẹp hay rút lại thì đổi tệp này (băm đổi ⇒
  đường gửi prompt đóng tới khi hằng được cập nhật qua một packet mới).

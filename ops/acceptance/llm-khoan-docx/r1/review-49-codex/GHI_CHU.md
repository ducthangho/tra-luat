# Ghi chú hồ sơ review offline lượt 49 (packet #1525)

- Lượt 49 = lời gọi Codex 50/50 (trần 50 đã hết). `reviewed_sha` `52a3f8ed06c8e429b8ea711d1633dc89c0ba9f51` (spec r50, lease r50).
- Kết luận: REQUEST_CHANGES, 0 P0–P2, 1 lớp P3 mới `dinh-dang-ho-so-review` (ba dòng SHA trong hồ sơ lượt 48 kết bằng dấu cách,
  `git diff --check` rc 2). Hai lớp P3 trước (`dong-bo-tran-review`, `huong-dan-docx`) xác nhận ĐÓNG.
  Vá ở r51 (`ops/specs/llm-khoan-docx-r51.md` §2.53). Chủ kho 03-12-2026 chọn *"Vá + mien_p3, không gọi Codex"*: head r51
  nghiệm thu bằng audit người `human_exact_head_audit.v1` (ADR-0063) thay cho review model, không thêm lời gọi Codex.
- Bản lưu giữ nguyên byte bản gốc (`VERDICT.md`, `PROMPT.md`, `run.json`); verdict không có liên kết markdown và không có dấu
  cách cuối dòng; đường dẫn `tệp:dòng` đọc theo cây tại `reviewed_sha`.

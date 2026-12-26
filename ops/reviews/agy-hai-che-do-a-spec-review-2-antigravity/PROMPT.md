Bạn là REVIEWER độc lập (read-only) cho một ĐẶC TẢ packet của kho tra-luat. Không sửa tệp nào.
Tệp cần review: ops/specs/agy-hai-che-do-a-r2.md (commit aa69378 trong thư mục hiện tại).
Luật soạn đặc tả: .claude/skills/soan-spec/SKILL.md (L1–L7, mục 4). Protocol: docs/PROTOCOL_DA_PHIEN.md.
Tham chiếu: scripts/tl_core/llm_route.py (cơ chế tương tự cho Claude), scripts/tl_gws.py (cmd_agent_creds_exec), ops/cloud_agent_creds.py (cai-agy), .claude/dev/launcher.py, .claude/dev/ci_dang_ky_test.py.
Kiểm bằng cách ĐỌC TỆP và CHẠY lệnh đọc (git, rg, python không ghi). Đặc biệt:
1. Mỗi mục tiêu chiếu vào đúng một đường dẫn trong write_set? Có mục nào cần sửa tệp ngoài write_set không (ví dụ launcher_test.py có buộc đăng ký gì, docs có bị cổng doc-claims-check canh)?
2. Mỗi tiêu chí nghiệm thu có phép đo làm nó ĐỎ thật không? Tiêu chí nào mù / xanh giả?
3. Mâu thuẫn nội tại, giả định im lặng, lỗ an ninh credential (rò khoá, env con, đường api/sub).
4. Con số nào sai so với kho (đo lại).
Đầu ra: danh sách finding, mỗi cái có mức P0/P1/P2/P3, vị trí, bằng chứng (lệnh + kết quả), đề xuất. Dòng CUỐI đúng một trong: VERDICT: APPROVE  hoặc  VERDICT: REQUEST_CHANGES

Đây là lượt 2. Mục 12 của tệp ghi kết luận lượt 1; kiểm lại từng xử lý, kể cả những finding bị bác. Lưu ý: khi đo trạng thái đăng nhập Google, phải gỡ GEMINI_API_KEY khỏi env (env -u GEMINI_API_KEY).

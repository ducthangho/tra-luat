# Số đo của Executor trên T (lời khai), Linux, 25-12-2026 04:09Z đến 04:11Z

B = d5bc664effc7ea9dac2bb3e038cb137fec124498 · T = 091381a843bd1f4115b6db06f0ae7a2780b74fb2 (tree 471c95c721353acbcf43d047f5901197339ee66e)

- Sáu vế của B: đạt, chi tiết ở Issue #1891 (issuecomment-8055492187). N = 19, K = 82.
- A1: rlagy_khong_job xanh ở T; M1 đến M6 bị giết đúng ca, đúng chốt khoa, tra1, tra2, cho2, tra3, cho3 (main so e.args). Đối chứng cùng lượt: cả sáu sống với ca của B.
- A2: T: launcher_agy_test.py 19/19 ca · 88/88 đột biến; launcher_agy_run_test.py 8/8 · 33/33; launcher_agy_api_test.py 9/9 · 22/22. B: 19/19 · 82/82; 8/8 · 33/33; 9/9 · 22/22. DOT_BIEN của T trừ B: mất 0, mới 6.
- A4: đúng một tệp (+15/-4); cắt rlagy_khong_job và các câu gán hay cộng dồn DOT_BIEN theo AST thì phần còn lại của B và T giống nhau từng byte; năm dòng b.chot( cũ còn đủ; git diff --check rc 0; ruff 0.15.15 --select F: cùng một cảnh báo F821 goi_api ở B và T.
- Chưa có lúc giao review: A3 (cặp Windows), CI, full_mutant_audit; selftest đang chạy.

# Số đo của Executor trên T (lời khai), Linux, 25-12-2026 05:33Z đến 05:35Z, đo lại toàn bộ sau bản vá F-01

B = d5bc664effc7ea9dac2bb3e038cb137fec124498 · T = d4399ea80ae1e516d8f4b4c982fd4e51fc59b09c (tree cf01f3a72a5f01609d5327f85d9b29b5b8cc60da)

- Sáu vế của B: đạt, chi tiết ở Issue #1891 (issuecomment-8055492187). N = 19, K = 82.
- A1: rlagy_khong_job xanh ở T; M1 đến M6 bị giết đúng ca, đúng chốt khoa, tra1, tra2, cho2, tra3, cho3 (main so e.args). Đối chứng cùng lượt: cả sáu sống với ca của B.
- A2: T: launcher_agy_test.py 19/19 ca · 88/88 đột biến; launcher_agy_run_test.py 8/8 · 33/33; launcher_agy_api_test.py 9/9 · 22/22. B: 19/19 · 82/82; 8/8 · 33/33; 9/9 · 22/22. DOT_BIEN của T trừ B: mất 0, mới 6.
- A4: đúng một tệp (+16/-4); cắt rlagy_khong_job và các câu gán hay cộng dồn DOT_BIEN theo AST thì phần còn lại của B và T giống nhau từng byte; năm dòng b.chot( cũ còn đủ; git diff --check rc 0; ruff 0.15.15 --select F: cùng một cảnh báo F821 goi_api ở B và T.
- Chưa có lúc giao review: A3 (cặp Windows), CI, full_mutant_audit; selftest 1793/1793 ở 091381a8, đang chạy lại ở T.
- Bản vá F-01: `T1T2.patch` (091381a8 sang T, một dòng thành hai): `if i > 1:` ra ngoài, không còn phát chốt cho1. Nhãn mới chạy đúng năm: tra1, tra2, cho2, tra3, cho3.
- Quét lớp chot-dong-luon-dung-trong-vong-lap trong tệp: không còn chốt nào có vế bỏ qua kèm nhãn động.

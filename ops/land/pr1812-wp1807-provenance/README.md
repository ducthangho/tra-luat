# Hậu kiểm PR #1812 · #1807 R4/g1

Merge commit `30866b0807c382ffc6df4141e51f3938b1680bb0`, tree `a47af27fd82cb3a8749804057bb6975e35b281d6`. Hai cha theo thứ tự là `bf13aaf3bd24bdde4a6329247c5f30cc91126679` và `c351f6dd26437d8e6d53b3f3528c4630074ebb4e`.

- Run 50712773701, push master, attempt 1. REST và các log job từ GitHub xác nhận 39/39 job chạy đúng merge commit. Bộ đối chiếu kiem-gate kiểm năm check bắt buộc của suite 137028740581.
- Workflow definition đo riêng qua GraphQL WorkflowRun.file và do-wd, đối chiếu blob Git với SHA-256 trong wd-ci.json. Không suy từ REST head. Đối chiếu tương tự cho launcher-windows.yml tại run 50712773717.
- Thu bằng ops/ci_provenance.py với bộ đọc log từ GitHub Connector vì proxy chặn chuyển hướng tải log. Log đã giải mã được mã hoá lại UTF-8. Không đưa nội dung log thô vào kho. Bảng proof ghi băm và các mốc theo job.
- Giữ nguyên các trường not_measured của bộ thu cơ sở, vì nó không tự đo định nghĩa và không nhận đủ các bước qua MOI. Chứng cứ bổ sung cho Gate output là artifact 17403414144 từ ops-danh-gia-gate run 50719272029, SHA-256 ZIP `072fdcd58df6b61bd4731cfe699c369a0a19bad6b591c5e732be281f6967cb0d`. Đã nhập qua --dg-run, đối chiếu băm với GitHub, kiểm 39/39 job có dấu hiệu dương bằng ops/gate_output_doi_chieu.py.
- Launcher master chạy Linux 481/481 ca đã chạy, bỏ qua 2, 898/898 đột biến đo được. Windows 372/372 ca đã chạy, bỏ qua 111, 696/696 đột biến đo được. Không tính lượt bỏ qua thành đạt.
- Trên PR, checkout `5409c1ff7fdb13acef70b72776fc0d5b1d2ee988` có cùng tree tích hợp. PR chạy selftest 1792/1792, không tạo bằng chứng exact-identity của lane master. M9 chạy trên head ứng viên. K1 và K6 được chủ kho miễn, M3 thực tế được đo riêng.

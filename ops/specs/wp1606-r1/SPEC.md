# wp1606 r1 — sáu P3 kế nhiệm N2
packet_id: wp1606
revision: 1
mission_issue: 1172
packet_issue: 1606
risk: sensitive
review_class: sensitive
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
tran_loi_goi_codex: ADR-0055@d2e3052d479d140b7e7b91df41ec4914fab7d544
dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
windows: required

Nền 2253fd24430a05c8f20499d69305940494c8cb2f sau land #1688. Chủ kho yêu cầu thi công #1606 và toàn bộ P3 đã chuyển vào ngày 13/12/2026. Nguồn #1606 các bình luận 7383060285, 7435703546 và 7656597421. H01 và H02 đã đóng, giữ hồi quy. Chỉ sửa .claude/dev/ci_dang_ky_test.py và .github/workflows/ci.yml. Trần 300 dòng thêm, không đổi cổng thẩm quyền, quyền token, launcher hoặc mã nghiệp vụ.

## Điều kiện nghiệm thu
1. I01 guard-pair-indistinguishable. Đưa KHONG_AP_DUOC qua chính ca_loi_1521, bảo toàn ngoại lệ và hạng. Đo ma trận hai mutant hang-dau và meta-loi với ca cũ và ca mới. Hai chữ ký phải khác nhau bằng kết quả hành vi. Không đổi lỗi vô can thành GIET.
2. I02 global-api-patch-leaks-into-library-cleanup. Chụp và phục hồi os.walk, pathlib.Path.lstat cùng các API fixture trước dọn thư mục kể cả khi lỗi. Đo danh tính thật, trả False khi phát hiện rò và không có ngoại lệ gốc, bảo toàn ngoại lệ vô can. Hai mutant api-walk-toan-cuc và api-stat-toan-cuc phải GIET đúng lý do, dọn thật thành công. Giữ nhánh _rmtree_impl và nhánh Python cũ, kiểm mutant bỏ phục hồi.
3. F09 NO-1521-PIN-PYTHON-RECEIPT. Chỉ ghim actions/setup-python của gate-registry ở 3.12.16, đã dùng thành công trên master bbf8a43 job 151103004041. Rà vùng, cập nhật đúng BAM_GATE_REGISTRY, bắt thay đổi patch hoặc quay về 3.12 qua kiểm cấu hình. Không nới allowlist, không đổi job khác. Kiểm byte ci.yml khác GỐC khiến K5 chạy đủ. Không buộc máy cục bộ dùng đúng patch.
4. positive-probe-narrow-catch-asymmetry. Tên hợp lệ bị từ chối bởi đúng TenFixtureWindows1521 với đúng đường và thành phần có thật phải làm ca đỏ xác định ở mọi probe dương. Sai đường, sai thành phần, lớp con hoặc lỗi vô can phải ném nguyên lỗi. Giữ biên âm, literal POSIX, kiểm tên Windows trên cả hai nền.
5. stderr-diagnostic-noise-on-mutant-kills. Chặn chẩn đoán K5 dự kiến trong lượt đột biến GIET đúng đích (gồm ten-fixture-ghi). Ca thường sai vẫn hiện chẩn đoán. Không nuốt lỗi vô can, không mất stderr bất thường, không che thất bại hoặc đổi stdout/hạng. Kiểm cả nhánh không phải GIET.
6. windows-extended-unc-temp-path. So cả hai phía theo ngữ nghĩa Windows cho ổ đĩa và UNC thường/mở rộng, kể cả dạng hỗn hợp. Không đồng nhất UNC với đường tương đối, không chấp nhận thiết bị hoặc đích khác, không resolve đích treo. Giữ các điều kiện symlink-15 về lỗi, tên, kiểu link và đích mất. Đối chứng POSIX và Windows, kiểm cả đích còn tồn tại.

Mỗi chốt có ca có tên và đối chứng phá chốt trên bản sao. Kiểm không mất neo, không hạ hạng, hồi quy K3, K5, symlink-15, J01, som-bo/du, bổ sung mutant cho nhánh mới. Python 3.12 và 3.14 Linux, Windows mục tiêu, Ruff F, diff --check, kiểm workflow và selftest trước push. Ghi SHA/tree, lệnh, rc, ca và tên mutant. Không kế thừa miễn từ #1521. Tách executor Codex và reviewer độc lập Antigravity Gemini 4 Neon High đọc đúng SHA và tự đo; audit chủ kho trước push. ADR-0060, kiểm merge và M7 riêng. Hoàn tác bằng revert thay đổi của PR này.

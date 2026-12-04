# WP1624 — Revision thi công r1

dieu_kien_merge: ADR-0060@36d7c5dcdcbbb27176b75135125b9009f9fe0587
tran_kich_thuoc_sensitive: ADR-0053@8ab100793df9831505f495543a74044b91c2c9ab
windows: required

Packet: #1624. Review Class: sensitive. Executor: một phiên Codex Astra XHigh cô lập.
Base đề nghị: 764b59dbbc8b311b395c5ff5ef9720783cc4b6f3 (đọc lại trước lúc cấp lease).
Đầu vào thực thi bất biến: wp1624-local-lease-v11.md, SHA-256 988f8c6458583e367888711d3579f4e84a7ea6e243108e471057d84d5c2844b7. Đối chiếu đúng byte trước khi mở lượt.
Hai phê duyệt thiết kế neo review snapshot ff0277b906f299b98221346786eb3bdd49e32e59, tree fa5db25f5e6126c2c7b01bf3a25e7c930a95dd26. Ứng viên mã cần hai verdict riêng trên cùng exact commit/tree.

Phạm vi ghi trước provisioning, đề nghị dispatcher chốt closure:
- ops/wp1615_lease_gate.py
- ops/wp1615_lease_gate_test.py
- ops/specs/wp1624-local-lease-v2.md (khối pin trống)

Thi công cổng #1624 theo đúng đặc tả v11, dùng dữ liệu và khóa giả. Phần đăng ký authority thật, cập nhật ref sản phẩm, lease #1615, cấu hình dịch vụ và profile thật nằm ngoài phạm vi. Dừng nếu cần thay đổi đặc tả hoặc mở rộng phạm vi. Đo git diff --numstat trước khi gửi review và áp trần đã ghim; nếu vượt trần, ghi số đo tại checkpoint trước khi tiếp tục.

Nghiệm thu tám nhóm trong đặc tả v11. Windows theo M3, nền và ứng viên trên cùng máy trong một lệnh, có manifest test ID/kết quả/RC, không bỏ qua ca bắt buộc. Giữ CI và full_mutant_audit theo M9. Hai reviewer độc lập qua launcher, Claude Code Desktop và Antigravity Gemini 4 Hydrogen High+, đối chiếu cùng commit/tree cục bộ theo M12 trước push. Giữ mã lớp ổn định và đối chiếu bằng chứng theo ADR-0068@0fc97916ed5a505ff5d7ad8adf106949432684c0 và Protocol §8.3. Handoff ghi phạm vi, bằng chứng, phần chưa đo và exact commit/tree.

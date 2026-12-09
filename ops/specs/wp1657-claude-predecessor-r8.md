# WP1657 · thay điều kiện chấp nhận đầu vào riêng

Giữ toàn bộ đặc tả và phạm vi công việc của WP1657 `ops/specs/wp1657-private-phase-r7.md`. Trường hợp riêng của B `eab24cffa344473228e4a1da4ecfab454adce270`, tree `c4d4a8c05113a04c12a8f9848dde6d5ea86e0075`, đầu vào cho C phải có verdict approve của chính work order `wp1656-r12-g11-opus55-decision-eab24cffa344` bằng Claude Code native `claude-opus-5-5`, không có finding mở và đủ sáu lớp đã khép. Sau khi ghi/đọc lại B và thu quyền, Dispatcher kiểm lease, holder và cấp đúng một work order Codex C đã dự trù. Không khởi chạy lại AGY B. Reviewer độc lập đã dành cho chính sản phẩm C và K3 C vẫn được giữ.

C r8/g11 giữ năm tệp và trần hiện hành; lịch sử C `c5919a5419ccf25e56250d6413797589571bfd1f`, điểm chung cần kiểm `db545b3aabf472bb7ae007cba7119c2a9b0f05ff`. Tạo cây ghép riêng bằng git merge-tree và đối chiếu lại trên đúng B đã duyệt trước khi cấp quyền. C không được ghi lên PR công khai, merge hoặc rollout theo phụ lục này.

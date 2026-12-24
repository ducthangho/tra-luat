# Review đặc tả lượt 1: dkmt-hostd-danh-tinh-tien-trinh r1 (Issue #1867, phần A)

Bạn là reviewer độc lập (họ Google), CHỈ ĐỌC. Đây là review ĐẶC TẢ, chưa có mã. Thư mục làm việc là clone kho tại commit 28157de0d3e9822e2260205ab676ddad3db98324.
Chỉ dùng công cụ đọc và tìm trong tệp của thư mục này. KHÔNG chạy lệnh terminal (phiên không có người duyệt nên sẽ bị từ chối), KHÔNG ghi hay sửa tệp, KHÔNG mở tệp ngoài thư mục này. Trả TOÀN BỘ verdict trong câu trả lời cuối.

Áp ADR-0060 và ADR-0068 của repo: mỗi finding một class_slug ổn định (chữ thường không dấu, nối bằng gạch ngang); quét cả lớp trước khi báo; luôn kèm bảng lớp. Mức P0 tới P3; approve chỉ khi 0 P0, P1, P2 mở.

## Đối tượng
- Đặc tả: ops/specs/dkmt-hostd-danh-tinh-tien-trinh-r1.md, sha256 3498ef0ae3d3213d30c8fb74f7a0984b81ae77e3856c4f3aedeef0d99375ca07.
- Mã nền, thư mục .agents/skills/dieu-khien-may-tinh/: rust/dkmt-hostd/src/supervisor.rs (HostState, is_ours, stop_tracked, cmd_start, cmd_stop, cmd_refresh_token, supervise_tunnel, run_supervise_daemon, format_status_output), rust/dkmt-hostd/src/main.rs, rust/common/osutil.rs, scripts/devtunnel-host.ps1 (Test-ProcessAlive, Stop-TrackedProcess, chỗ ghi trạng thái, chỗ gọi dkmt-hostd.exe), references/devtunnel.md.
- Luật: docs/PROTOCOL_DA_PHIEN.md, docs/adr/ (0053, 0055, 0060, 0067, 0068, 0069), .claude/skills/soan-spec/SKILL.md (L1 tới L7).
- Q1 tới Q6 do chủ kho chọn; chỉ báo khi một quyết định làm mục tiêu vô nghĩa, kèm cơ chế. Riêng dòng 1 của mục 2.3 (cho tắt node khi giờ lưu khớp chính xác) là phần người soạn thêm: hãy đánh giá.

## Việc
1. Kiểm mọi điều đặc tả nói về mã nền, dẫn tệp:dòng.
2. Mục 2: tìm tình huống mà làm ĐÚNG đặc tả vẫn (a) tắt nhầm tiến trình của người khác, (b) làm máy mất đường điều khiển từ xa, (c) để lại hai cầu nối hoặc hai tunnel, (d) kẹt không thoát được trạng thái KhongRo. Xét nâng cấp từ tệp trạng thái đang có giờ sai, đường dẫn khác nhau (scripts so với bản cài nơi khác, symlink, hoa thường, tiền tố \\?\), cuộc đua giữa start, supervisor và rotate_token cùng ghi tệp trạng thái, bản PowerShell và bản Rust ghi xen kẽ (kể cả khi PowerShell bỏ hoặc giữ trường lạ), chuyển devtunnel sang direct, khởi động lại máy.
3. Mục 2.4: TerminateProcess trên cùng handle có đủ quyền và đủ chặt không; tắt cầu nối có làm Desktop Commander con bị bỏ lại không; Linux có nên bắt buộc pidfd không.
4. Mục 6: từng tiêu chí T1 tới T14 có làm được trong mod tests của tệp ấy không (tên tiến trình thử phải thuộc danh sách cho phép, chương trình giả cho devtunnel, chữ ký Microsoft trên Windows), có đỏ được không, đột biến nào giữ ca xanh mà vẫn bỏ được chốt không.
5. Write set hai tệp có đủ không, review_class, Windows, trần, luat_dung (mã E), pham_vi_e, chua_do_duoc có đúng luật không. Các câu tự mâu thuẫn trong đặc tả.

## Đầu ra
Dòng đầu: VERDICT: approve hoặc VERDICT: changes_requested. Sau đó: băm đặc tả như được giao (ghi rõ bạn không tự tính băm); bảng lớp (class_slug, mức, số biểu hiện, trạng thái); từng finding (id S01…, mức, class_slug, chỗ trong đặc tả, cơ chế hỏng cụ thể, bằng chứng tệp:dòng, đề xuất sửa cho cả lớp); mục "Đã kiểm và sạch"; mục "Không đo được".
Cuối cùng là một khối rào json chứa bản ghi verdict_lop.v1 đúng ADR-0069 Q5: schema, packet_id "dkmt-hostd-danh-tinh-tien-trinh", loai "dac_ta", luot 1, doi_tuong là sha256 trên, luc (UTC dạng YYYY-MM-DDTHH:MM:SSZ), reviewer {provider "google_antigravity", model_family "gemini"}, nguon "stdout", ket_luan, findings [{id, class_slug, muc}], bang_lop [{class_slug, finding_ids, trang_thai, muc_cao_nhat_con_mo}], doi_chieu [].

ket_luan: request_changes

| Lớp (class_slug) | Mô tả lớp |
| --- | --- |
| `spec-adr-mismatch-looser` | Luật trong văn bản thực thi lỏng hơn hoặc thiếu chi tiết đo lường bắt buộc đã quy định trong đặc tả |
| `spec-adr-mismatch-extra` | Thêm quy định, yêu cầu kiểm tra hoặc trích dẫn tài liệu không nằm trong đặc tả đóng băng |
| `protocol-adr-contradiction` | Sửa Protocol làm mâu thuẫn với một ADR đang có hiệu lực do xoá nhầm phần không được uỷ quyền thay thế |

### F01 — Thiếu công cụ đo bắt buộc ở D5(8)
- **class_slug:** `spec-adr-mismatch-looser`
- **Mức:** P1
- **Vị trí:** `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` mục D5(8).
- **Mô tả:** Văn bản ADR-0070 ở mục D5(8) đã bỏ đi cụm "(ứng viên lấy bằng REST search/issues theo tên nhánh, rồi lọc tại chỗ) và tệp trên nhánh mặc định (`git grep`)" so với đặc tả §3 mục D5(8). Điều này làm mất đi tính cụ thể của việc dùng công cụ nào để quét tìm URL hiện vật theo tên nhánh, khiến luật trở nên lỏng hơn so với đặc tả đã đóng băng.
- **Bằng chứng:** Trong đặc tả §3 D5(8) ghi rõ: "trên TOÀN KHO — thân và comment của mọi Issue, PR (ứng viên lấy bằng REST search/issues theo tên nhánh, rồi lọc tại chỗ) và tệp trên nhánh mặc định (`git grep`) — không chỗ nào...". Trong văn bản ADR-0070 D5(8) tương ứng hiện tại chỉ ghi: "trên toàn kho — thân và comment của mọi Issue, PR, và tệp trên nhánh mặc định — không chỗ nào...".
- **Đề xuất sửa:** Bổ sung lại chính xác cụm công cụ thực thi bị thiếu vào mục D5(8) của `ADR-0070` để khớp nguyên văn phương pháp đo với đặc tả.

### F02 — Thêm phần Cưỡng chế và trỏ tệp không tồn tại ngoài đặc tả
- **class_slug:** `spec-adr-mismatch-extra`
- **Mức:** P2
- **Vị trí:** `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` dòng 82 (mục "Cưỡng chế").
- **Mô tả:** Executor đã tự ý thêm một mục "Cưỡng chế" quy định về việc cổng `kiem-dong-wp` đọc D10 khi `DON-RAC-B` land và trỏ tới "(đặc tả `ops/specs/wp1509-r3.md`, mục H20-H21)". Điều này vi phạm nguyên tắc "không thêm luật ngoài đặc tả", đồng thời khiến `doc-claims-check` bị hỏng (báo lỗi `PATH_MISSING` ở cờ L1) vì tệp `wp1509-r3.md` chưa tồn tại trong repo hiện tại.
- **Bằng chứng:** Đặc tả `ops/specs/wp1507-r2.md` không có mục "Cưỡng chế" cũng như không hề đề cập đến việc trỏ tới `wp1509-r3.md`. Phép đo `doc-claims-check --strict --json` trả về một flag lỗi đỏ: `"file": "docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md", "line": 82, "claim": "ops/specs/wp1509-r3.md", "reason": "PATH_MISSING"`.
- **Đề xuất sửa:** Xoá bỏ mục "Cưỡng chế" khỏi `ADR-0070` vì không được đặc tả uỷ quyền và vi phạm kiểm tra. Hoặc nếu muốn giữ lại theo yêu cầu ngoại lệ từ chủ kho, cần xin uỷ quyền để cập nhật đặc tả, và gắn nhãn `[bo-qua-claims-check]` (nếu hỗ trợ) hoặc dùng đường dẫn hợp lệ.

### F03 — Xoá trái phép lệnh `packet preserve` mâu thuẫn ADR-0028
- **class_slug:** `protocol-adr-contradiction`
- **Mức:** P1
- **Vị trí:** `docs/PROTOCOL_DA_PHIEN.md` mục §4 (khoảng dòng 397).
- **Mô tả:** Executor khi thay thế quy định giữ nhánh/PR 30 ngày ở §4 đã tiện tay xoá luôn câu lệnh "`/packet preserve` kéo dài thời hạn.". Việc này tạo ra sự mâu thuẫn với `ADR-0028` (vẫn còn ghi "Lệnh có thẩm quyền `/packet preserve` giữ artifact lâu hơn."). Đặc tả của packet `DON-RAC-A` chỉ uỷ quyền thay thế "Phần giữ nhánh/PR 30 ngày" (D12), hoàn toàn không uỷ quyền loại bỏ cơ chế `/packet preserve` đối với artifact.
- **Bằng chứng:** Trong `docs/PROTOCOL_DA_PHIEN.md` tại bản base, có đoạn: "Remote branch/PR stale giữ đến khi mission kết thúc cộng 30 ngày; `/packet preserve` kéo dài thời hạn.". Diff mới thay thế bằng đoạn "Remote branch, PR và thư mục làm việc... theo `ADR-0070`." nhưng xoá luôn ý thứ hai. Trong khi đó, `ADR-0070` mục D12 ghi rõ chỉ: "Phần giữ nhánh/PR 30 ngày của `ADR-0028` và câu tương ứng ở protocol §4 bị thay bởi D1–D7". Phép đo N7 trong `nghiem_thu_a.py` bị "mù" vì chỉ kiểm tra vế âm cụm "30 ngày" mà không kiểm tra `/packet preserve` bị xoá.
- **Đề xuất sửa:** Khôi phục lại quy định về `/packet preserve` dành cho artifact tại Protocol §4, có thể viết lại gọn vào ý sau: "Cleanup chỉ bắt đầu sau khi báo cáo cuối...; artifact hết hạn không được dùng làm bằng chứng mission complete, lệnh `/packet preserve` kéo dài thời hạn giữ artifact."

### Phép đo đã chạy
- Kiểm tra trạng thái Git (`git diff --numstat` đúng 6 tệp, đúng base).
- Đối chiếu thủ công văn bản D1-D13 giữa đặc tả và ADR-0070 (phát hiện F01, F02).
- So khớp những thay đổi tại ADR-0060, ADR-0067, Protocol §4, §13.1, §20, kiem-dong-wp (phát hiện F03).
- Chạy `python3 .claude/dev/packet_loop.py adr-song --root .` (đạt, mã thoát 0).
- Chạy `python3 .claude/dev/packet_loop.py doctrine-scan --root .` (đạt, mã thoát 0).
- Chạy `doc-claims-check --strict --json` (bắt được lỗi PATH_MISSING tại dòng 82 của ADR-0070 - F02).
- Chạy `python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma1/nghiem_thu_a.py .` (các tiêu chí đo bằng script tự động hiện tại đều ghi nhận DAT, tuy nhiên đã phát hiện tiêu chí N7 bị mù trước F03).

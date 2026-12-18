ket_luan: approve

| Lớp (class_slug) | Mô tả lớp |
| --- | --- |
| `spec-adr-mismatch-extra` | Thêm quy định, yêu cầu kiểm tra hoặc trích dẫn tài liệu không nằm trong đặc tả đóng băng |
| `spec-adr-mismatch-looser` | Luật trong văn bản thực thi lỏng hơn hoặc thiếu chi tiết đo lường bắt buộc đã quy định trong đặc tả |
| `protocol-adr-contradiction` | Sửa Protocol làm mâu thuẫn với một ADR đang có hiệu lực do xoá nhầm phần không được uỷ quyền thay thế |

### ĐỐI CHIẾU LƯỢT TRƯỚC

- **F02 (spec-adr-mismatch-extra)**: **ĐÃ VÁ THẬT**. Lệnh `cat docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md | grep "Cưỡng chế"` không trả về kết quả nào. Mục "## Cưỡng chế" và toàn bộ nội dung trực thuộc đã được xoá bỏ hoàn toàn khỏi tệp `ADR-0070`, khớp hoàn toàn với cấu trúc 13 đề mục theo đặc tả `DON-RAC-A` §3. Các thay đổi khác trong `ADR-0070` không thêm nội dung nào nằm ngoài phạm vi đặc tả.

### Phép đo đã chạy

1. **Đối chiếu D1–D13 với đặc tả §3; và mục tiêu 2-6 với các văn bản đổi:**
   - Lệnh: Kiểm tra trực tiếp `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md`, `docs/PROTOCOL_DA_PHIEN.md`, `docs/adr/0060-dieu-kien-merge-va-moc-ready.md`, `docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md` từ đầu mút `4d6cee9b7a9d5c90793df6b75c26d606b5bfd391`.
   - Kết quả: Các đề mục D1–D13 chuẩn xác, đủ ý, không lỏng hơn hay thêm luật, khớp với nội dung đặc tả. Đã cập nhật đúng yêu cầu đối với ADR-0060 M7/M8, thay thế trường "nhả lease" bằng `lease_cuoi` và chú thích `ADR-0070 D10`. Ở ADR-0067 thay đổi định nghĩa `hau_merge` từ 4 thành 6 việc, bổ sung vào trường hợp E4. Tại Protocol §13.1 và §20 đã thêm chính xác những dòng được chỉ định liên quan đến `ADR-0070` và sửa thông tin các `ADR-0028`, `ADR-0058`, `ADR-0059`, `ADR-0060`, `ADR-0067`.

2. **Tìm chỗ văn bản mới mâu thuẫn (ADR-0060, ADR-0067, 0028, 0057..0059, protocol, kiem-dong-wp):**
   - Lệnh: Tra soát và đối chiếu `docs/PROTOCOL_DA_PHIEN.md` mục §4.
   - Kết quả: Phân đoạn `Local worktree stale được dọn khi process dừng. Remote branch, PR và thư mục làm việc của packet được dọn hai đợt quanh việc nhả lease ngay sau ghi sổ, phần chưa dọn được thì lịch dọn dự phòng làm, theo ADR-0070; /packet preserve kéo dài thời hạn giữ artifact (ADR-0028).` đã khôi phục lại câu `/packet preserve` (khắc phục mâu thuẫn từ lượt review 1). Cổng `kiem-dong-wp` trong `.claude/dev/packet_loop.py` kiểm tra D10 theo tiến trình hiện tại không có xung đột, yêu cầu đọc `lease_cuoi` của M8 hợp lệ. Mâu thuẫn không tồn tại.

3. **Chạy các script kiểm tra và tự viết thêm đột biến:**
   - Lệnh `adr-song`: `python3 .claude/dev/packet_loop.py adr-song --root .` 
     -> Output: `adr-song: sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1...` (Đạt)
   - Lệnh `doctrine-scan`: `python3 .claude/dev/packet_loop.py doctrine-scan --root .` 
     -> Output: `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine` (Đạt)
   - Lệnh `doc-claims-check`: `git config core.abbrev 7 && python3 scripts/tl.py doc-claims-check --strict --json` 
     -> Output JSON trả về `"flags": []`, không có flag cảnh báo liên quan. (Đạt)
   - Lệnh `nghiem_thu_a.py`: `python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma3/nghiem_thu_a.py /tmp/claude-0/s/998420149264/scratchpad/review-a-ma3` 
     -> Output: `N3 DAT`, `N4 DAT`, `N5 DAT`, `N6 DAT`, `N7 DAT`. (Đạt)
   - Lệnh `db_a.py`: `cd /tmp/claude-0/s/998420149264/scratchpad/review-a-ma3 && python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma3/db_a.py /tmp/claude-0/s/998420149264/scratchpad/out-a-ma3`
     -> Đột biến A đã bắt đỏ thành công 11/11 trường hợp vi phạm. Các tiêu chí đều đã được bảo vệ. (Đạt)

4. **Kiểm tra thống kê file sửa đổi:**
   - Lệnh: `git diff --numstat 0e9cd05e9ce58e75586f6115bbd7b3ed99787000..HEAD`
   - Output: 
     ```
     11	8	docs/PROTOCOL_DA_PHIEN.md
     5	3	docs/adr/0060-dieu-kien-merge-va-moc-ready.md
     2	2	docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
     83	0	docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md
     83	0	ops/leases/wp1507-r2-g2-claude.yaml
     177	0	ops/specs/wp1507-r2.md
     ```
   - Kết quả: Chạm đúng 6 file được chỉ định, tổng số dòng thêm = 361 dòng (≤ 450 dòng thêm). Phù hợp yêu cầu đặc tả và tiêu chuẩn.

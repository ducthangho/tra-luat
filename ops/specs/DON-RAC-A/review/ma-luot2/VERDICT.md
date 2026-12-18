ket_luan: request_changes

| Lớp (class_slug) | Mô tả lớp |
| --- | --- |
| `spec-adr-mismatch-extra` | Thêm quy định, yêu cầu kiểm tra hoặc trích dẫn tài liệu không nằm trong đặc tả đóng băng |
| `spec-adr-mismatch-looser` | Luật trong văn bản thực thi lỏng hơn hoặc thiếu chi tiết đo lường bắt buộc đã quy định trong đặc tả |
| `protocol-adr-contradiction` | Sửa Protocol làm mâu thuẫn với một ADR đang có hiệu lực do xoá nhầm phần không được uỷ quyền thay thế |

### ĐỐI CHIẾU LƯỢT TRƯỚC

- **F01 (spec-adr-mismatch-looser)**: **ĐÃ VÁ THẬT**. Lệnh `cat docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md | grep "D5"` cho thấy văn bản D5(8) đã khôi phục chính xác cụm đo lường bắt buộc `(ứng viên lấy bằng REST search/issues theo tên nhánh, rồi lọc tại chỗ) và tệp trên nhánh mặc định (git grep)`.
- **F02 (spec-adr-mismatch-extra)**: **VÁ HỜ**. Executor đã loại bỏ trích dẫn tệp không tồn tại, khiến `doc-claims-check` không còn báo lỗi, nhưng **VẪN GIỮ LẠI** nguyên mục "## Cưỡng chế". Mục này nằm ngoài 13 nội dung bắt buộc (`**D1` đến `**D13`) được đặc tả uỷ quyền, vi phạm luật "không thêm luật ngoài đặc tả". (Sẽ giữ nguyên class_slug và báo lại ở dưới).
- **F03 (protocol-adr-contradiction)**: **ĐÃ VÁ THẬT**. Lệnh `cat docs/PROTOCOL_DA_PHIEN.md | grep "packet preserve"` xác nhận tại §4, executor đã bổ sung lại đoạn "`/packet preserve` kéo dài thời hạn giữ artifact (`ADR-0028`)", giải quyết xong mâu thuẫn. Đột biến `cau_30_ngay` và `bo_ghi_chu_0059` trong `db_a.py` đã nghiệm thu tốt phần này.

### F02 — Thêm đề mục "Cưỡng chế" nằm ngoài đặc tả
- **class_slug:** `spec-adr-mismatch-extra`
- **Mức:** P2
- **Vị trí:** `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` (phần "Cưỡng chế").
- **Mô tả:** Mặc dù đã xử lý được lỗi đường dẫn hỏng, nhưng đề mục "## Cưỡng chế" vẫn không bị gỡ bỏ theo yêu cầu của F02 lượt trước. Mục này không nằm trong cấu trúc nội dung bắt buộc do đặc tả `DON-RAC-A` §3 quy định (chỉ bao gồm 13 mục từ `**D1 —` đến `**D13 —`). Việc tự ý thêm đề mục dù chỉ mang tính chất ghi chú (Cổng kiem-dong-wp đọc D10 từ land của DON-RAC-B) vẫn cấu thành vi phạm "không thêm luật ngoài đặc tả". Nội dung tương đương đã được quy định hợp lệ ở `D13`.
- **Bằng chứng:** Trích dẫn output lệnh grep:
  ```
  $ grep -A 2 "## Cưỡng chế" docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md
  ## Cưỡng chế
  
  Lúc land ADR này: **0 cổng** đọc D1–D13; đây là kỷ luật Land Operator...
  ```
  Trong khi đặc tả §3: "Nội dung bắt buộc của ADR-0070 (mỗi mục một tiêu đề `**Dk —` riêng, đủ 13 mục)".
- **Đề xuất sửa:** Xoá bỏ hoàn toàn mục "## Cưỡng chế" và toàn bộ văn bản trực thuộc khỏi tệp `ADR-0070`.

### Phép đo đã chạy

1. **Đối chiếu D1–D13 với đặc tả §3; và mục tiêu 2-6 với các văn bản đổi:**
   - Lệnh: Đọc thủ công và đối chiếu (xem trực tiếp trên output `git diff 0e9cd05e9ce58e75586f6115bbd7b3ed99787000..HEAD`).
   - Kết quả: Các đề mục D1–D13 chuẩn xác, đủ ý, không thiếu điều kiện (như D5(8) đã sửa lại đủ). Các sửa đổi trong ADR-0060, ADR-0067 và protocol §13.1, §20, §4 được dịch đủ và chính xác với mục tiêu 2–6. Không có dấu hiệu bóp méo nội dung.
2. **Tìm chỗ văn bản mới mâu thuẫn (ADR-0060, ADR-0067, 0028, 0057..0059, protocol, kiem-dong-wp):**
   - Lệnh: `grep -A 30 "def cmd_kiem_dong_wp" .claude/dev/packet_loop.py` và đối chiếu logic `kiem-dong-wp`.
   - Kết quả: Cổng `kiem-dong-wp` hiện hành đã chuyển sang kiểm tra khoá `"lease_cuoi"`. M8 mới trong `ADR-0060` đã cập nhật để yêu cầu trường `"lease_cuoi"` (thay cho "nhả lease" trước đây). Do cổng `kiem-dong-wp` sẽ đòi D10 sau đợt DON-RAC-B (theo D13), nên không có sự mâu thuẫn với tiến trình hiện hành. Phân đoạn `/packet preserve` đã được bổ sung trở lại, khớp với ADR-0028.
3. **Chạy các script kiểm tra và tự viết thêm đột biến:**
   - Lệnh `adr-song`: `python3 .claude/dev/packet_loop.py adr-song --root .` -> Đạt (Output: `adr-song: sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1`).
   - Lệnh `doctrine-scan`: `python3 .claude/dev/packet_loop.py doctrine-scan --root .` -> Đạt (Output: `doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine`).
   - Lệnh `doc-claims-check`: `git config core.abbrev 7 && python3 scripts/tl.py doc-claims-check --strict --json` -> Đạt (Không có flag đỏ cảnh báo nào cho tệp mới sửa, F02 claim lỗi đã sạch).
   - Lệnh `nghiem_thu_a`: `python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma2/nghiem_thu_a.py .` -> Đạt (Toàn bộ N3-N7 đều đạt).
   - Đột biến `db_a.py`: Đã xem xét 11 tiêu chí đột biến có sẵn đều trả kết quả mong muốn (`DOT BIEN A: 11 / 11`). Tuy nhiên phát hiện N3 hiện tại (mù) chưa bắt lỗi D14 hoặc mục "Cưỡng chế" vì regex đặc thù. Đã kiểm thủ công bằng grep như trình bày ở F02.
4. **Kiểm tra thống kê file sửa đổi:**
   - Lệnh: `git diff --numstat 0e9cd05e9ce58e75586f6115bbd7b3ed99787000..HEAD`
   - Output: 
     ```
     11	8	docs/PROTOCOL_DA_PHIEN.md
     5	3	docs/adr/0060-dieu-kien-merge-va-moc-ready.md
     2	2	docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
     88	0	docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md
     83	0	ops/leases/wp1507-r2-g2-claude.yaml
     177	0	ops/specs/wp1507-r2.md
     ```
   - Kết quả: Có đúng 6 file được thay đổi. Tổng số dòng thêm: 11+5+2+88+83+177 = 366 <= 450. Đạt yêu cầu.
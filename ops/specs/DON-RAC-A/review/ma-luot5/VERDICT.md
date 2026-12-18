ket_luan: approve

| Class | Tên lỗi | Lần xuất hiện | Hướng dẫn |
| --- | --- | --- | --- |

### 1. Đối chiếu lượt trước
- **F01 (adr-0070-contradiction-preserve):** CHƯA VÁ, nhưng **không phải lỗi**. Lượt 4 cho rằng việc bỏ câu '/packet preserve' gây mâu thuẫn với `ADR-0028`. Thực tế ở exact head `4d6cee9b...`, câu này không bị bỏ mà được sửa thành "`/packet preserve` kéo dài thời hạn giữ artifact (ADR-0028)", hoàn toàn đúng tinh thần của `ADR-0028` là giữ artifact, còn phần giữ nhánh/PR 30 ngày bị D12 của `ADR-0070` thay thế. Lập luận của executor là chính xác, không tính đây là lỗi mở.
- **F02 (adr-0070-contradiction-kiem-dong-wp):** CHƯA VÁ, nhưng **không phải lỗi**. Lượt 4 cho rằng D1 đảo thứ tự làm cổng `kiem-dong-wp` không đọc được tệp lease vì nhánh chứa nó đã bị xoá ở D4. Thực tế: (1) tệp `ops/leases/wp1507-r2-g2-claude.yaml` nằm trong write set nên tồn tại trên cây mã của nhánh đích sau khi merge; (2) `kiem-dong-wp` nhận `--lease` là đường dẫn tệp để đọc cục bộ (`Path(a.lease).read_bytes()`); (3) tag `luu-tru/*` vẫn giữ nguyên nội dung. Không có mâu thuẫn. Lập luận của executor là chính xác, không tính đây là lỗi mở.

### 2. Các phép kiểm tra đặc thù
1. **Đối chiếu D1–D13 của ADR-0070 với đặc tả §3:** Đầy đủ, không lỏng hơn, không thêm luật ngoài đặc tả. Việc sửa đổi ở `ADR-0060`, `ADR-0067`, và protocol phản ánh đúng đợt dọn rác và các quy định hậu merge.
2. **Tìm kiếm mâu thuẫn với các văn bản khác:**
   - Cổng `kiem-dong-wp` yêu cầu trường `"lease_cuoi"`, và danh sách tối thiểu của `ADR-0060` M8 vẫn giữ nguyên trường này (không thay bằng `nha_lease` mà chuyển thông tin nhả sang biên nhận D10 đăng sau). Không có sự mâu thuẫn.
   - Không có xung đột với nội dung của `ADR-0057..0059` hay các nội dung mới land từ #1719 (phần tinh gọn quy trình). Protocol §13.1 và §20 đã được chèn nội dung `ADR-0070` một cách mượt mà và đúng thẩm quyền (khi đã được chủ kho duyệt băm đặc tả chạm E5).
3. **Bài kiểm tra độ dài và Diff:** Có chính xác 6 tệp bị thay đổi. Tổng số dòng thêm là 361 (≤ 450), đạt giới hạn kích thước theo yêu cầu.

### Phép đo đã chạy
```text
$ git diff --numstat 0e9cd05e9ce58e75586f6115bbd7b3ed99787000..HEAD
11      8       docs/PROTOCOL_DA_PHIEN.md
5       3       docs/adr/0060-dieu-kien-merge-va-moc-ready.md
2       2       docs/adr/0067-danh-sach-dong-va-uy-quyen-thuong-truc.md
83      0       docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md
83      0       ops/leases/wp1507-r2-g2-claude.yaml
177     0       ops/specs/wp1507-r2.md

$ python3 .claude/dev/packet_loop.py adr-song --root .
adr-song: sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])

$ python3 .claude/dev/packet_loop.py doctrine-scan --root .
doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine

$ git config core.abbrev 7 && python3 scripts/tl.py doc-claims-check --strict --json
... "flags": [], "ok": true ...

$ python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma5/nghiem_thu_a.py .
N3 DAT
N4 DAT
N5 DAT
N6 DAT
N7 DAT

$ python3 /tmp/claude-0/s/998420149264/scratchpad/out-a-ma5/db_a.py /tmp/claude-0/s/998420149264/scratchpad/out-a-ma5
... DOT BIEN A: 11 / 11
```
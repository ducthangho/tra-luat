ket_luan: request_changes

| Class Slug | Mức | Mô tả |
|---|---|---|
| `adr-0070-contradiction-preserve` | P1 | Mâu thuẫn logic: giữ `/packet preserve` nhưng xoá nhánh/PR không điều kiện. |
| `adr-0070-contradiction-kiem-dong-wp` | P0 | Mâu thuẫn thực thi: `kiem-dong-wp` cần tệp lease đã bị đợt 2 xoá. |

### F01: Mâu thuẫn nội dung `/packet preserve` ở §4
- **Class:** `adr-0070-contradiction-preserve`
- **Mức độ:** P1
- **Vị trí:** `docs/PROTOCOL_DA_PHIEN.md` dòng 397 và `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` D5, D8.
- **Mô tả:** Protocol §4 vẫn giữ câu `/packet preserve kéo dài thời hạn giữ artifact (ADR-0028)`, trong khi ADR-0070 D5 (luật xoá nhánh) và D8 (luật dọn trên máy) thực hiện dọn dẹp vô điều kiện đối với các artifact sau khi land mà không hề có ngoại lệ cho `/packet preserve`. Điều này gây mâu thuẫn trực tiếp và có thể gây nhầm lẫn về hiệu lực của lệnh này.
- **Bằng chứng:** Diff của protocol §4 ghi `...theo ADR-0070; /packet preserve kéo dài thời hạn giữ artifact (ADR-0028).` nhưng ADR-0070 không định nghĩa luật loại trừ này.
- **Đề xuất sửa:** Xoá hẳn cụm từ liên quan đến `/packet preserve` khỏi Protocol §4 như mục tiêu rà soát mâu thuẫn đã chỉ ra ("câu '/packet preserve' vừa bỏ").

### F02: Mâu thuẫn trình tự thi công với cổng `kiem-dong-wp`
- **Class:** `adr-0070-contradiction-kiem-dong-wp`
- **Mức độ:** P0
- **Vị trí:** `docs/adr/0070-don-rac-hai-dot-sau-land-va-lich-don-du-phong.md` mục D1 và cổng `kiem-dong-wp` tại `.claude/dev/packet_loop.py` dòng 4099, 4126.
- **Mô tả:** ADR-0070 D1 quy định thứ tự: `don_rac_dot_2` → `kiem-dong-wp`. Trong đợt 2 (D4), nhánh `ops/**` chứa lease sẽ bị xoá. Tuy nhiên, cổng `kiem-dong-wp` hiện hành (chưa sửa ở DON-RAC-A) đọc tệp lease trên đĩa (`Path(a.lease).read_bytes()`) để kiểm tra `lease_cuoi`. Việc xoá nhánh và worktree trước khi chạy `kiem-dong-wp` sẽ khiến tiến trình chết do `OSError` (không tìm thấy tệp lease).
- **Bằng chứng:** Hàm `cmd_kiem_dong_wp` đòi file lease tồn tại và gọi `.read_bytes()`. Nếu Land Operator thi công dọn tay (do mã cổng chưa sửa) theo đúng thứ tự D1, lỗi sẽ xảy ra do tệp không còn.
- **Đề xuất sửa:** Đảo lại thứ tự trong D1: chạy `kiem-dong-wp` TRƯỚC `don_rac_dot_2`, hoặc quy định rõ Land Operator phải giữ lại bản sao file lease cục bộ khi chạy cổng cho đến khi cổng được cập nhật trong `DON-RAC-B`.

Phép đo đã chạy:
- Chạy thử `nghiem_thu_a.py`:
  ```
  N3 DAT
  N4 DAT
  N5 DAT
  N6 DAT
  N7 DAT
  ```
- Chạy thử đột biến `db_a.py`:
  ```
  xoa_D9 N3 DO ['N3']
  ...
  DOT BIEN A: 11 / 11
  ```
- Chạy thử `adr-song`:
  ```
  adr-song: sạch — 69 ADR trên đĩa, 69 dòng trong §20, khớp 1–1 (tha thiếu trạng thái: ['0016'])
  ```
- Chạy thử `doctrine-scan`:
  ```
  doctrine-scan: sạch — đã quét 12 tệp, 0 chỗ chép doctrine
  ```
- Chạy thử `doc-claims-check`:
  ```
  { "ok": true, "flags": [], ... }
  ```
- Kiểm tra `git diff --numstat`: 6 file thay đổi, 361 dòng thêm (dưới 450 dòng).

ĐỐI CHIẾU LƯỢT TRƯỚC: lượt 3 không có finding. (Lượt này độc lập toàn bộ trên cùng head và đã phát hiện 2 mâu thuẫn P0/P1 như trên).

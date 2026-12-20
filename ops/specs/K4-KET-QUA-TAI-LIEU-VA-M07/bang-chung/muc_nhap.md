### `{KET_QUA_FILE}` — tệp kết quả của lượt, có băm

Viết `{KET_QUA_FILE}` ở đâu trong lệnh thì chỗ đó được thay bằng đường dẫn tuyệt đối
`<thư mục lượt>/ket-qua.json`, ở mọi lần xuất hiện, kể cả khi lồng trong một đối số
lớn (`--out={KET_QUA_FILE}`). Launcher tự cấp đường dẫn này; người gọi không chọn vị trí
và không có cờ nào để đổi nó.

Lệnh có `{KET_QUA_FILE}` thì `run.json` có bốn khoá `ket_qua_tep`, `ket_qua_sha256`,
`ket_qua_byte`, `ket_qua_trang_thai`, giá trị trạng thái ban đầu là `khong_chay`. Launcher điền khi lập bản ghi sau `_cap_id`,
trước khi kiểm prompt và thay chỗ giữ. Lỗi chốt hoặc probe trước `_cap_id` thì chưa có các khoá này. Lệnh không có `{KET_QUA_FILE}` thì `run.json` không có khoá `ket_qua_*` nào.

`ket_qua_trang_thai` nhận một trong năm giá trị:

- `khong_chay`: lượt dừng trước khi đọc tệp (prompt đổi, ghim thư mục lỗi, không sinh được con);
- `co`: đọc được một tệp thường; `ket_qua_sha256` và `ket_qua_byte` là băm và số byte của đúng lần đọc ấy;
- `vang`: không tìm thấy tệp (`FileNotFoundError`);
- `khong_hop_le`: đường dẫn không phải tệp thường (thư mục, symlink, FIFO), hoặc trên nền không có `dir_fd` thì danh tính thư mục lượt thiếu hay đổi, gặp reparse point hoặc lệch `(st_dev, st_ino)`;
- `khong_doc_duoc`: tệp thường mà mở hay đọc lỗi.

Tệp được đọc một lần, một luồng, sau `_cho_cay_chet_truoc_bam`, cùng mốc với băm
`stdout.log` và `stderr.log`. Phép đợi ấy có hạn: hết hạn, bị ngắt hay nền không dò được thì tệp vẫn được đọc, và
`log_bam_cay_da_chet` ghi `false`. `ma_thoat` của lượt không đổi theo trạng thái tệp kết quả.

Đưa `run.json` và tệp ấy cho cổng merge:

```
python .claude/dev/packet_loop.py kiem-merge ... --offline-run-json <thư mục lượt>/run.json --offline-ket-qua <thư mục lượt>/ket-qua.json
```

`--offline-run-json` phải đi cùng `--offline-stdout`, `--offline-ket-qua`, hoặc cả hai;
dùng cả hai thì cả hai phải đạt. Với `--offline-ket-qua`, cổng đòi `ket_qua_trang_thai`
là `co`, `ket_qua_sha256` khớp băm tệp, và tệp là bản ghi `verdict_lop.v1` hợp lệ nội tại,
`packet_id` khớp lease, `doi_tuong` là head và `ket_luan` là `approve`. P3 còn mở chuyển sang K5.

# N3 Linux native — snapshot trước và sau có metadata

Đo bổ sung ngày 29-11-2026 trên mã exact head đã merge
`2c1c611c8d0e9c5f8ae0fac9150a6787f73721fe`, phiên `tl-pw-9d12e5d01187`.
Lượt này bổ sung trường mtime mà gói N3 trước còn thiếu.

Setup, pin, capture từ example.com, cleanup và gỡ đều đạt. Snapshot
JSONL lưu loại, kích thước và mtime cho từng mục, SHA-256 cho tệp.
Đối chiếu trước/sau xác nhận không có tệp mới, tệp .err đối chứng
giữ nguyên mọi trường và thư mục daemon của phiên đã vắng.
Bằng chứng áp dụng cache Linux cô lập tạo cho lượt đo.

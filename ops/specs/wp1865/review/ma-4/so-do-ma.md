# Số đo của executor và phiên điều phối (lời khai, reviewer không cần tin)

T = d98e38bc7049f832bc0f9220c2eef94de4e8f0b6, B = c404dd5c7673b923dd0a7e37f5acb8da66468a68. Linux, 26-12-2026.

- `tung_ca.py` ở T: 56 ID đều passed. Trọn bộ trên cùng nội dung, Python 3.13 và 3.12: 20/82, 19/88, 8/33, 9/22 (ca/đột biến), rc 0.
- `goc_cham.py` ở T: D=0, 5, 9 xanh; D=15, 60 `TinHieuChotCa` ở `don`. Đối chứng thay dòng chốt bằng `pass`, D=60: `RuntimeError`.
- Phản chứng của ma/3 chạy lại sau vá: touch hỏng cùng stderr gãy giữ `TinHieuChotCa` của han; gọi trong except của caller không đụng caller; /proc lỗi EIO ở đột biến don ra lỗi giàn, không con nào còn sống; wait ném TimeoutError truyền ra ở cả ba probe, 0 prompt; đọc stderr hỏng giữ rc 0, 1, 2.
- Ma trận tiêm lỗi của executor: route 76/76 ô, rlagy_treo và main 67/67 ô, trên Linux và Wine 9.0. Wine không thay Windows thật.
- Tài liệu không đổi, băm 9ca8d9c4…5380b63. ruff F bằng B. 4 tệp, +286/−69.
- Chưa đo: Windows thật, CI, full_mutant_audit.

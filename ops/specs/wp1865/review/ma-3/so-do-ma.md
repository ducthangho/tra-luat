# Số đo của executor và phiên điều phối (lời khai, reviewer không cần tin)

T = 2578d37cbfae0f0f529fe755482ba729af2be23b, B = c404dd5c7673b923dd0a7e37f5acb8da66468a68. Linux, 26-12-2026.

- `tung_ca.py` ở T: 56 ID đều passed. Trọn bộ trên cùng nội dung, Python 3.13 và 3.12: 20/82, 19/88, 8/33, 9/22 (ca/đột biến), rc 0.
- `goc_cham.py` ở T: D=0, 5, 9 xanh; D=15, 60 `TinHieuChotCa` ở `don`. Đối chứng thay dòng chốt bằng `pass`, D=60: `RuntimeError`.
- Phản chứng của ma/2 chạy lại sau vá: touch hỏng ở đột biến han giữ `TinHieuChotCa` kèm ghi chú và không tính giết; con chậm 14 giây ở đột biến don không tính giết; cháu ghi muộn thì exec rc 2; RLIMIT_NOFILE=4 thì exec rc 3.
- Wine 9.0 (không thay Windows thật): `_doc_dau` đúng trên 3.12.8 và 3.13.1; `launcher_agy_test` 19/88; `mmap` trên Windows tự lseek về 0 nên không dùng.
- Tài liệu không đổi, băm 9ca8d9c4…5380b63. ruff F bằng B. 4 tệp, +166/−57.
- Chưa đo: Windows thật, CI, full_mutant_audit.

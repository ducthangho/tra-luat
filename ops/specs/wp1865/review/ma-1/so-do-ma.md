# Số đo của executor và phiên điều phối (lời khai, reviewer không cần tin)

T = ac5a46969655af27b7623b6a1b1d8b46654a3060, B = c404dd5c7673b923dd0a7e37f5acb8da66468a68. Linux, 26-12-2026.

- `tung_ca.py` ở T: 56 ID đều passed. Trọn bộ (executor đo trước commit, cùng nội dung): 20/82, 19/88, 8/33, 9/22 (ca/đột biến), rc 0.
- `goc_cham.py` ở T: D=0, 5, 9 xanh; D=15, 60 `TinHieuChotCa` ở `don`, có `goc da thoat=False`. Đối chứng thay dòng chốt bằng `pass`, D=60: `RuntimeError`. Ở B: D=0 xanh, D=5 `TinHieuChotCa` ở `don`.
- A3: SHA-256 tài liệu của T khớp 9ca8d9c4…5380b63. `git diff --check` rc 0; 4 tệp, +122/−40; `doctrine-scan` sạch; `doc-claims-check` cùng một cờ như B; ruff F: agy_route 0, hai tệp test mỗi tệp 1, bằng B.
- Chưa đo lúc soạn tệp này: Windows, CI, full_mutant_audit, tl.py --selftest trên T.

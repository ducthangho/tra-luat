# Bàn giao thi công launcher-r1252
- Áp `ban-thu.patch` lên base của lease (+2 dòng, một tệp).
- Đo A1, A2, A7: script để ngoài checkout, nạp `launcher_test.py`, lọc `DOT_BIEN` còn ba mục có đích `r1252_ngat_khi_chup`, đặt `DOT_BIEN_HOOK` và `DOT_BIEN_HARNESS` rỗng, gọi `chay_dot_bien()`, đọc từng dòng ID.
- Lease chỉ cấp khi `ai-dang-giu .claude/dev/launcher_test.py` trả NGƯỜI_GIỮ 0 (wp2175-r3-g1 giữ tới 2027-01-01T09:02:22Z).

## Nền mới, đo 2026-12-31T17:15Z
- `origin/master` = 3e6a64ec458e16ef0849b1b3d8ec7df44deb247e (merge PR #2229). So với base của r3 (c1a01883) chỉ đổi `ops/don_rac.py`, `ops/don_rac_test.py`; ADR, workflow và `packet_loop.py` không đổi.
- `launcher_test.py` blob fc018b90, `launcher.py` blob e88f700b: giống hệt base của r3. `ban-thu.patch` vẫn áp được. r3 giữ nguyên băm d518829d, không cần review lại.
- Người giữ `launcher_test.py`: wp2175-r3-g1 (1 lease còn hạn).

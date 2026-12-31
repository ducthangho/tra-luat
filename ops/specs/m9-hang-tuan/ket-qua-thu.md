# Kết quả thử bản vá m9-hang-tuan r2

Đặc tả `m9-hang-tuan-r2.md` sha256 cf4135026a87ffc4f6bec1813e2d2b0024109ed2954c2772107df07cba604622; bản vá `ban-ma-r2.patch` sha256 6e88fdd60fa3a38a701ffd38c60339bb2ef5c4817c06c8070d4af26c99e79916, áp trên `master` 8bd1021c655162fa8d6641519eba51a5e683ef53. Máy cloud Linux 4 lõi. Chạy 31-12-2026, từ 16:20Z. Chưa đẩy gì lên kho.

- **A1:** 53 trên 53 ca `cong_m9_*` đạt. `cong_b4_*` và `cong_c_*`: 76 ca đỏ, trùng tên đủ 76 ca đỏ sẵn của nền (môi trường máy cloud).
- **A2:** `cong_m9_pham_vi_git` và `cong_m9_ranh_gioi_pham_vi` đạt.
- **A3:** 50 trên 50 đột biến `m9_*` bị giết đúng ca đích.
- **A4:** `doctrine-scan` và `adr-song` sạch; `doc-claims-check` 394 điểm, bằng nền.
- **Áp lại trên `master` mới c1a018839** (sau PR #2220, #2221): áp nguyên văn được, A1 (`cong_m9_*` 53 trên 53), A3 50 trên 50, A4 sạch.  `master` 3e6a64ec (thêm PR #2229, chỉ `ops/don_rac*`) không chạm tệp nào của gói; bản vá vẫn áp nguyên văn.
- **Chưa chạy:** A5, A6, Windows, trọn bảng đột biến của `packet_loop_test.py`.

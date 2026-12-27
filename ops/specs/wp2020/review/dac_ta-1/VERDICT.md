Reviewed commit: 093cedafcc9b195885c85e90c30ed9dc0908a96c

**Review đặc tả wp2020-r1, lượt 1 — yêu cầu sửa.** Còn 1 P1 và 2 P2 mở.

### Kết quả kiểm tra

1. **Danh tính.** HEAD đúng H, checkout sạch. SHA-256 đặc tả khớp `1a0b70f2633eb25807edc913244a2d0fb3a596eeb29302e00d992e29203faa82`. Diff so với base chỉ thêm `ops/specs/wp2020-r1.md`.

2. **Hai lỗi gốc đều có thật.** Trên H, `may --packet 7 --ap-dung` gỡ worktree đang checkout nhánh 8 và clone còn worktree liên kết. Thư mục liên kết bên ngoài còn tồn tại nhưng mất gitdir. Lệnh sau đó dừng rc 3 khi gặp worktree mất gitdir.

3. **B1–B5.** Bản nháp phân biệt đúng nhánh checkout, SHA trùng, HEAD rời mơ hồ, clone lẫn nhánh, `.git` dạng tệp và worktree mất thư mục chưa prune. Còn xung đột giữa các chốt và thiếu phản chứng biên, xem S-01, S-02.

4. **Nghiệm thu.** Tự chạy 18/18 ca đạt, 6/6 đột biến bị giết, không neo hỏng. Ruff F sạch cả hai phía. Diff nháp hai tệp, +52/−1, phù hợp ước lượng. Các số đo này chưa chứng minh đủ B1–B5.

5. **Phạm vi.** `write_set` đúng hai tệp, dưới trần sensitive 6 tệp/450 dòng thêm. `depends_on` và điều kiện chờ nhả lease hợp lý. Phần Không làm phù hợp phạm vi. Ngân sách dẫn Q2–Q3 đúng. `hinh_dang_ke_thua` cần sửa theo S-03.

6. **Windows.** H không thuộc M8, không khớp M3 bước 2, khớp bước 3 vì chỉ thêm Markdown ⇒ `not_required`. Với diff nháp, bước 1–3 không khớp, bước 4 chốt `not_required` vì dùng hàm Git hiện hữu, không thêm xử lý nền tảng. M9 bắt buộc `full_mutant_audit` cho diff Python, không bắt buộc cho H.

7. **Săn thêm.**
   - Giả thuyết tên đường dẫn làm sai số worktree — `xu_ly_git`, `.count("worktree ")` — **KHÔNG PHẢI LỖI nguy hiểm**. Clone đơn tên `worktree space` bị giữ thừa.
   - Giả thuyết lỗi Git bị coi là HEAD rời — `git`, `xu_ly_git`, N3 — **LỖI**, S-02.
   - Giả thuyết bỏ sót đúng một worktree liên kết — B4, N2, `m12d` — **LỖI**, S-02.
   - Giả thuyết mất lịch sử lớp khi tách packet — Q3, dòng 34–35 — **LỖI**, S-03.

### Findings

**S-01 · P2 · `thieu-thu-tu-chot-thu-muc` · dòng 48–53, 62–64.** Clone checkout nhánh 7, còn nhánh 8 và worktree liên kết đồng thời phải ghi `D8.nhieu_packet` theo B3 và `D8.worktree` theo B4. Đo được bản nháp chọn mã đầu khi lọc packet, mã sau khi không lọc. B2 cũng yêu cầu bỏ qua nơi B4 yêu cầu ghi giữ. Cần quy định thứ tự lọc chủ và ưu tiên mã giữ, kể cả giao với `D8.app`, `D8.giu`, rồi nghiệm thu các giao điểm.

**S-02 · P1 · `thieu-phan-chung-bien-d8` · dòng 49–53, 62–68.** Nghiệm thu cho phép lọt biến thể gỡ nhầm. Đã chạy ba phản chứng trong kho tạm:

- Bỏ `bool(dang)` khỏi điều kiện tập con, cả `m12c`, `m12d` vẫn xanh. HEAD rời tại `origin/master~1` không có đầu nhánh máy chủ vẫn bị gỡ.
- Đổi ngưỡng worktree từ `>1` thành `>2`, `m12d` vẫn xanh. Clone có đúng một liên kết bị gỡ, HEAD bên ngoài mất.
- Tiêm rc 128 cho `symbolic-ref` trên worktree nhánh `unrelated` trùng SHA riêng của packet 7. Bản nháp trả rc 0 và gỡ worktree.

Cần thêm ca biên 0/1/nhiều đầu nhánh, đúng một liên kết, liên kết mất thư mục và lỗi Git khác trạng thái HEAD rời. Mỗi điều kiện độc lập cần đột biến đích.

**S-03 · P2 · `bo-lich-su-lop-ke-thua` · dòng 29–35.** Q3 yêu cầu kế nhiệm liệt kê mọi lớp tiền nhiệm xuất hiện ít nhất hai lần. Đặc tả xác nhận lớp gây dừng nhưng khai `[]`. Chuyển phần sửa sang #2019 không tạo ngoại lệ Q3. Cần phục hồi danh sách kế thừa theo lịch sử #1977, giữ nguyên phạm vi thi công.

### Bảng lớp

| class_slug | Finding | Mức | Trạng thái |
|---|---|---|---|
| `thieu-thu-tu-chot-thu-muc` | S-01 | P2 | Mở |
| `thieu-phan-chung-bien-d8` | S-02 | P1 | Mở |
| `bo-lich-su-lop-ke-thua` | S-03 | P2 | Mở |

**Không đo được:** lịch sử đầy đủ #1977, lease #2003 đang hoạt động và first-parent của `origin/master` vừa fetch. Ba OID ADR đều đạt kiểm tra tạo tệp và thuộc first-parent H. Không chạy toàn bộ suite.

Đã ghi `ket-qua.json` đúng vị trí. `kiem-verdict` hợp lệ, rc 0. Kho vẫn sạch.

KET_LUAN: changes_requested

**BÁO CÁO REVIEW LƯỢT 11 — PACKET #1802**
Căn cứ: ADR-0060, ADR-0068.
Base SHA: `37c2ae6` | Target SHA: `eee51a86e2a0cb382bca6439a64ed1c1eed7bd39`

### 1. KẾT QUẢ THỰC THI KIỂM CHỨNG (Preflight & Tests)
- **(1) Kiểm tra Diff:** Lệnh `git diff 37c2ae6 eee51a86e2a0cb382bca6439a64ed1c1eed7bd39` xác nhận chính xác thay đổi trong lớp `Ban` (khởi tạo `self.pid_treo = []`, thêm hàm `_gom_pid()` để thu thập danh sách PID bị treo từ log ảo, và gọi dọn dẹp các tiến trình này bằng `taskkill`/`os.kill` trong `don()`). Ngoài ra, file lease đã được nâng `review_calls_limit` lên 11 hợp lệ.
- **(2) Trạng thái sau test CI:** Chạy `python3 .claude/dev/agy_route_test.py` hoàn thành trong 112s (kết quả *18/18 ca QUA · 40/40 dot bien GIET*). Kiểm tra ngay bằng `ps -eo pid,args | grep -E 'agy_gia|agyrt-'` xác nhận không có bất kỳ tiến trình con cháu nào bị rò rỉ.
- **(3) Bắt lỗi bằng đột biến:** Thực hiện tạo bản sao `mutated_agy_route_test.py` và xoá bỏ vòng lặp `for pid in self.pid_treo: ... kill` bên trong `don()`. Chạy bản sao và bắt `ps` trong một script kẹp liền kề phát hiện thành công ba tiến trình treo còn sống nhăn răng (PID `2330`, `2519`, `2525` chạy `agy_gia.py -p /usage`). Đã dọn dẹp các PID rò rỉ cụ thể bằng `kill -9`. Điều này chứng minh vòng lặp giết trong `don()` là có tác dụng thực tế chặn triệt để tín hiệu đỏ từ CI gate-registry.
- **(4) Chống nuốt lỗi (Swallow Check):** Mã bẫy `subprocess.TimeoutExpired` gọi `self._gom_pid()` nhưng lập tức `raise TinHieuChotCa(...)` giữ lại toàn bộ tham số thông báo lỗi cũ, đảm bảo không làm mất tín hiệu của ca khi hết thời gian chạy. 

### 2. QUÉT LỚP `Ban`

| Phương thức | Trạng thái | Ghi chú |
| :--- | :--- | :--- |
| `__init__` | OK | Khởi tạo mảng `pid_treo` an toàn. |
| `env` | OK | Không bị ảnh hưởng. |
| `chuyen_huong` | OK | Không bị ảnh hưởng. |
| `chay` | OK | Lồng ghép đúng `_gom_pid()`, trả về mã lỗi và ngoại lệ không thất thoát. |
| `_gom_pid` | OK | Xử lý file rỗng an toàn (`if self.log.exists()`), nhặt đúng mốc báo treo để điền PIDs. |
| `don` | OK | Có try-catch bắt `OSError`/`SubprocessError`, không sợ lỗi Race-Condition nếu PID đã chết trước đó. |

### 3. TỔNG HỢP FINDINGS (0 P0, P1, P2 MỞ)

Không có finding mới. Các logic xử lý tiến trình thừa không ảnh hưởng tới tiến trình mẹ (test harness) và ngăn việc zombie process làm đỏ CI.

---
**ĐỐI CHIẾU LƯỢT TRƯỚC:** lượt 9 không có finding mở; lượt 10 chết trước verdict.

VERDICT: APPROVE

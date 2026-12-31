# Review đặc tả agy-hai-che-do-a — Antigravity lượt 7 (r6, commit cab9085)

- provider: google_antigravity · surface: antigravity · auth: GEMINI_API_KEY qua `tl agent-creds-exec --gemini`
- status: SUCCESS · duration_seconds: 72.777681099 · total_tokens: 57795

Báo cáo Review Đặc tả `ops/specs/agy-hai-che-do-a-r6.md`

### 1. Xác nhận lý do tại Mục 16
Phân tích tại mục 16 của chủ kho là **hoàn toàn chính xác**. Tôi đã chạy thử nghiệm trực tiếp trên `scripts/tl_core/llm_route.py` (truyền biến `TL_LLM_ORDER_FILE` vào thư mục tạm `/tmp/test_llm_order.json`) và thu được kết quả:
- Hàm `luu_thu_tu("api,sub")` ghi đè toàn bộ tệp thành một dict duy nhất: `{"thu_tu": "api,sub"}` (mọi khoá khác nếu có sẽ bị xoá sạch).
- Hàm `xoa_thu_tu()` gọi `tep.unlink()`, xoá toàn bộ tệp.
- Hàm `thu_tu_hieu_luc()` ném lỗi `ValueError` nếu tệp không có đúng khoá `"thu_tu"`.

Do đó, nếu `agy_route` dùng chung tệp này (ví dụ lưu dưới dạng khoá `agy`), các thao tác của Claude (`tl llm-order`) chắc chắn sẽ xoá mất cấu hình của `agy` và ngược lại. Quyết định tách riêng ra tệp `~/.tra_luat_agy.json` là bắt buộc và hợp lý.

### 2. Kiểm tra tính nhất quán (diff r5 với r6)
- **Sót từ khoá cũ:** Không còn bất kỳ vị trí nào trong r6 dùng chung tệp hay khoá `agy` để lưu thứ tự cho agy. Các dòng nhắc tới `~/.tra_luat_llm.json` hay `TL_LLM_ORDER_FILE` hiện tại chỉ tồn tại để xác định giới hạn cấm can thiệp (Mục tiêu 2) hoặc để mô tả lịch sử/giải thích lý do ở Mục 16.
- **D1, Mục tiêu 2 và N3:** Nhất quán tuyệt đối. D1 chốt nơi đọc là `~/.tra_luat_agy.json` (qua `TL_AGY_ORDER_FILE`). Mục tiêu 2 yêu cầu lệnh viết vào đúng tệp đó và không chạm vào tệp của llm. N3 là ca test để bảo vệ Mục tiêu 2.
- **Tính hiệu quả của N3 (Màu ĐỎ):** Phép đo N3 sẽ cài nội dung canh gác vào `TL_LLM_ORDER_FILE` và theo dõi byte/mtime. Đột biến ở N3 ép `agy_route` trỏ nhầm vào `TL_LLM_ORDER_FILE`. Khi đó, các lệnh `order api,sub` hoặc `order --reset` chắc chắn sẽ làm thay đổi byte, mtime hoặc xoá mất tệp canh gác. Việc này trực tiếp đánh vỡ (làm ĐỎ) điều kiện bảo toàn tệp ở vế dương của N3, nên phép đo này hoàn toàn hợp lệ và có tác dụng phòng thủ thật.

### Danh sách Finding

Đặc tả r6 đã xử lý triệt để rủi ro xung đột lưu trữ và đạt chất lượng tốt. Không có finding tiêu cực (P0-P2). Dưới đây là finding xác nhận (P3).

| class_slug | Mức | Vị trí | Bằng chứng | Đề xuất |
|---|---|---|---|---|
| `xac_nhan_ly_do_muc_16` | P3 | Mục 16, `scripts/tl_core/llm_route.py` | `luu_thu_tu` đè toàn tệp, `xoa_thu_tu` gọi `unlink` làm mất mọi khoá chung. Lý do tách tệp là chính xác. | Giữ nguyên đặc tả r6, tiếp tục thi công. |

### Bảng Lớp (ADR-0068)

| class_slug | Mức | Phân loại |
|---|---|---|
| `xac_nhan_ly_do_muc_16` | P3 | Đo lường / Xác nhận thiết kế độc lập |

VERDICT: APPROVE


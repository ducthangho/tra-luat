# Review đặc tả agy-hai-che-do-a — Antigravity

- commit review: `aa69378e83d6f5cb21c322c2a298af9a3faf92b6`
- provider: google_antigravity · surface: antigravity · auth: GEMINI_API_KEY qua `tl agent-creds-exec --gemini`
- status: SUCCESS · total_tokens: 92051

Dưới đây là báo cáo review cho đặc tả `ops/specs/agy-hai-che-do-a-r2.md`:

### 1. Phạm vi `write_set` và các cổng canh gác
- **Mục tiêu vs `write_set`:** Mục tiêu 1-5 chiếu đúng vào `.claude/dev/agy_route.py`, mục tiêu 6 chiếu vào `.claude/dev/launcher_test.py` và mục tiêu 7 chiếu vào `docs/GOI_AGENT_DA_NEN.md`. Khớp hoàn toàn với `write_set` tại Mục 3.
- **Có cần sửa tệp ngoài `write_set` không?** Không.
  - **`launcher_test.py`:** Tệp này đã nằm sẵn trong danh sách `DA_NOI` của `ci_dang_ky_test.py` (lệnh đo: `grep "launcher_test" .claude/dev/ci_dang_ky_test.py`), nên thêm ca kiểm thử `ragy_*` vào đây KHÔNG yêu cầu phải sửa đăng ký.
  - **`doc-claims-check`:** Cổng này thực sự canh ngặt tài liệu, nhưng Mục tiêu 7 đã giải quyết triệt để vấn đề này (chỉ viết `python .claude/dev/agy_route.py` và các lệnh `tl` **đã có thật**, tuyệt đối không chế lệnh `tl agy…` ảo để không bị cổng đâm).

### 2. Tiêu chí nghiệm thu (Đỏ thật / Xanh giả)
- Mọi tiêu chí từ **N1 đến N14** đều có định nghĩa vế đột biến tương ứng và logic bắt ĐỎ rất chính xác.
  - Vấn đề ở N9 (r1) đã được sửa triệt để: Đã ghi nhận chính xác 3 biến canh gác trong env cha và phân cực cụ thể cho env con của cả hai đường `sub` và `api`. Đột biến "bỏ một tên khỏi danh sách gỡ" chắn chắn làm N9 thành đỏ.
  - N8 và D2 đã hết mâu thuẫn: Trả rc=4 và lệnh chạy lại là nhất quán nếu agy thật chết sau khi khởi chạy. 
  - N10 đã bổ sung vế dương (phải CÓ đúng 1 dòng trạng thái) ngoài vế âm (không chứa giá trị canh gác), bịt hoàn toàn nguy cơ xanh giả do im lặng.

### 3. Mâu thuẫn nội tại & An ninh credential
- **Mâu thuẫn:** Không còn. Tất cả các điểm bắt lỗi từ R1 đã được hấp thụ đúng vào D6, N8, N9, N10 và Mục 1. Quyết định `env -u GEMINI_API_KEY agy models` hoàn toàn chính xác để đo độc lập trạng thái đăng nhập tài khoản Google mà không bị nhiễu bởi luồng API key.
- **An ninh credential:** Quyết định **D6** làm rất chặt: gỡ `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` khỏi env của con. Nếu đi đường `api` mà cha cấp `TL_GEMINI_API_KEY`, chỉ truyền vào đúng `GEMINI_API_KEY`. Nếu không có, đẩy việc cho `tl agent-creds-exec`. Cam kết không in, không export, không ghi file đã khóa mọi đường rò rỉ.

### 4. Kiểm chứng các con số với kho
- **Chi phí lệnh `tl` (ngoài `ops/`):** 
  - Lệnh đo: `rg -l "llm-order|agent-creds-exec" | grep -v "^ops/" | wc -l`
  - Kết quả: **16** tệp. (Khớp với con số "≥ 15 tệp" của Mục 1).
- **Tiền lệ kích thước (packet `llm-order`, commit `5dc92e2`):**
  - Lệnh đo: `git diff --shortstat 5dc92e2^1 5dc92e2`
  - Kết quả: `56 files changed, 10318 insertions(+), 49 deletions(-)` (Khớp hoàn toàn).
  - Kích thước tệp mã: `git show 5dc92e2:scripts/tl_core/llm_route.py | wc -l` trả `769`, và `llm_route_test.py` trả `1072`. (Khớp hoàn toàn).

### Danh sách Finding
Không có finding (P0/P1/P2) nào. Đặc tả đã xử lý toàn bộ các lỗ hổng logic, credential và các lấn cấn về ranh giới `write_set` / CI của lượt R1.

VERDICT: APPROVE


# Review đặc tả agy-hai-che-do-a — Antigravity

- commit review: `f32bbeb9cf299f613e9638b5ad33313e168e4e18`
- provider: google_antigravity · surface: antigravity · auth: GEMINI_API_KEY qua `tl agent-creds-exec --gemini`
- status: SUCCESS · total_tokens: 152456

Dưới đây là kết quả review đặc tả `agy-hai-che-do-a-r1.md` dựa trên protocol hiện hành và các quy tắc viết đặc tả:

**1. Phạm vi `write_set` và các tệp bên ngoài**
* **[P0]** Mọi mục tiêu đều chiếu đúng 1-1 vào `write_set`. Tuy nhiên, mục 7 có chạm đến `docs/GOI_AGENT_DA_NEN.md`. Tệp này nằm trong `docs/`, do đó **chắc chắn bị cổng `doc-claims-check` canh**. Mặc dù không cần sửa tệp ngoài `write_set`, đặc tả cần cực kỳ cẩn thận: `doc-claims-check` kiểm tra tính hợp lệ của mọi lệnh bắt đầu bằng `tl <cmd>`. Lệnh `tl agent-creds-exec` đã được khai báo hợp lệ trong `scripts/tl.py` và `scripts/tl_gws.py`, nhưng nếu tài liệu vô tình viết `tl agy` hay `tl agy_route`, cổng sẽ báo ĐỎ (lỗi `TL_COMMAND_UNKNOWN`). Riêng `.claude/dev/launcher_test.py` KHÔNG cần đăng ký thêm ở `ci_dang_ky_test.py` vì file đó đã đăng ký sẵn, các ca test được tự động nhận diện qua `@ca`.
* **Đề xuất**: Ghi rõ trong mục 4 (`ngoai_pham_vi`) rằng `docs/GOI_AGENT_DA_NEN.md` bị `doc-claims-check` giám sát, nên mọi lệnh CLI viết vào tài liệu phải tuân thủ dùng đúng lệnh `tl` đã có thật (như `tl agent-creds-exec`).

**2. Tiêu chí mù / xanh giả**
* **[P1] Tiêu chí N10 là tiêu chí XANH GIẢ (mù).** N10 quy định "giá trị canh gác của khoá không xuất hiện trong stdout/stderr". Đây hoàn toàn là một vế âm. Theo Luật L6 (a), nếu chỉ có vế âm thì "xóa trắng tệp cũng ĐẠT". Nếu script `agy_route` lỗi sớm và không in ra gì (hoặc in rỗng), tiêu chí này mặc nhiên xanh giả.
* **Đề xuất**: N10 cần bổ sung vế dương: phải in ra env và xác nhận các cấu hình môi trường khác CÓ xuất hiện trong log, chỉ bị che/loại bỏ đúng giá trị canh gác của khóa.
* **[P3]** N13 ghi "canh bất biến, xanh sẵn trên nền". Điều này là hợp lệ theo Luật L6, nhưng cần giải thích rõ đột biến áp dụng nằm trong logic của bộ harness launcher test.

**3. Mâu thuẫn nội tại, giả định im lặng và lỗ hổng an ninh credential**
* **[P0] Lỗ an ninh rò rỉ khóa (Credential Leak)**: Quyết định D6 và N9 cho đường `sub` yêu cầu gỡ `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `TL_GEMINI_API_KEY` khỏi env của tiến trình con. Nhưng với đường `api`, D6 CHỈ nói "đặt thành GEMINI_API_KEY" mà **BỎ QUÊN** việc gỡ `TL_GEMINI_API_KEY` (khóa chủ gốc của cha) và `GOOGLE_API_KEY`. Tiến trình con `agy` ở chế độ API sẽ kế thừa nguyên vẹn khóa chủ từ cha, gây rò rỉ secret xuống con và tiềm ẩn nguy cơ xung đột ưu tiên đọc của `GOOGLE_API_KEY`.
* **[P1] Mâu thuẫn nội tại D2 vs N8**: D2 yêu cầu "Lượt agy đã khởi chạy mà lỗi (kể cả hết hạn mức) ⇒ DỪNG rc=4, in lệnh chạy lại bằng `--thu-tu api`." Điều này ép MỌI lỗi (sai cú pháp, thiếu file, rc=1 của `agy models`) thành lỗi rc=4 chuyển đường. Việc cướp mọi mã lỗi này mâu thuẫn trực tiếp với N8 (N8 chỉ test riêng trường hợp lỗi cụ thể kèm chữ "quota exceeded").
* **[P2] Giả định im lặng về hiệu năng**: Đoạn 11 mục 5 thừa nhận "thời gian `/usage` + `agy models` ... ~8s trên DESKTOP". Nếu `agy_route` phải kiểm tra `agy models` hoặc `/usage` ĐỒNG BỘ TRƯỚC MỖI LƯỢT chạy, nó chèn thêm >8 giây delay vào mọi lời gọi LLM. Đây là cái giá quá đắt mà spec chưa đặt ra điểm hỏi hay phương án cache.
* **Đề xuất**: D6 và N9 phải bắt buộc gỡ `TL_GEMINI_API_KEY` và `GOOGLE_API_KEY` trong chế độ `api`. D2 phải sửa thành "chỉ chuyển đường nếu lỗi là hết hạn mức (bắt được chữ quota/hết hạn)".

**4. Sai số đo so với kho (Số bị trôi)**
* **[P1] Phiên bản agy trên cloud**: Mục 1 khai "bản agy trên cloud: 1.5.16".
  * *Bằng chứng*: Chạy lệnh `agy --version` trên container trả về `1.6.1`. (Số 1.5.16 là của `AGY_VER` trong `ops/cloud_agent_creds.py`, nhưng thực tế cài đặt đã trôi lên 1.6.1).
* **[P1] Trạng thái đăng nhập Google trên cloud**: Mục 1 khai "`launcher.py doctor` -> `antigravity CO_MAT · chua dang nhap` (rc=1)".
  * *Bằng chứng*: Chạy lệnh `python .claude/dev/launcher.py doctor` hiện tại in ra `DUNG_DUOC antigravity da xac thuc qua agy models (26 model)`. Môi trường đã đăng nhập hợp lệ.
* **Đề xuất**: Cập nhật lại số liệu nền ở Mục 1 theo số đo thực tế tại thời điểm đóng băng spec này để tránh làm Reviewer ở vòng duyệt sau bị fail-closed vì lệch trạng thái (đúng theo Luật L5).

VERDICT: REQUEST_CHANGES


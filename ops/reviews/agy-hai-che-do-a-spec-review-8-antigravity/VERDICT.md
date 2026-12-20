# Review đặc tả agy-hai-che-do-a — Antigravity lượt 8 (r7, commit d0ab16b)

- provider: google_antigravity · surface: antigravity · auth: GEMINI_API_KEY qua `tl agent-creds-exec --gemini`
- status: SUCCESS · duration_seconds: 121.735342916 · total_tokens: 110194

### 1. Kết quả đo lại bảng mục 17 (Bằng chứng độc lập)
Đã thiết lập `HOME` rỗng tạm thời, không đăng nhập, bọc mỗi lệnh qua `timeout 40` để đo lại 5 dòng trong bảng mục 17:
- **Dòng 1** (`env -u GEMINI_API_KEY agy -p /usage ...` với `settings` ép gemini): **XÁC NHẬN**. `agy` thoát ngay lập tức, trả về **rc=1** kèm thông báo `"modelProvider is set to "gemini" ... GEMINI_API_KEY ... not set"`.
- **Dòng 2** (`cùng lệnh + --settings {"modelProvider":""}`): **XÁC NHẬN**. `agy` bỏ ép buộc khoá, in URL OAuth yêu cầu đăng nhập rồi treo chờ. Bị cắt ở 40 giây (timeout trả **rc=124**).
- **Dòng 3** (`HOME sạch, agy models`): **XÁC NHẬN**. `agy` thoát ngay lập tức với **rc=1** kèm lỗi `"Please sign in to view available models..."`.
- **Dòng 4** (`HOME sạch, agy -p /usage ...`): **XÁC NHẬN**. `agy` in URL OAuth yêu cầu đăng nhập và treo chờ mã uỷ quyền. Bị cắt ở 40 giây (timeout trả **rc=124**).
- **Dòng 5** (`agy models --settings {…}`): **BÁC**. Tài liệu ghi *"models KHÔNG nhận --settings: in trang trợ giúp, rc=0"*. Thực tế, khi truyền cờ không tồn tại cho tiểu lệnh, CLI báo lỗi `Error: flags provided but not defined: -settings` và thoát với **rc=1**.

### 2. Diff r6 với r7: Tính nhất quán và phép đo đột biến
- **Sự nhất quán (D3, D4, D5, N14, N18, N19):** Rất nhất quán. Thứ tự dò đã được lật ngược trong D3 (`models` đi trước). D5 được cập nhật khớp với logic mới ("sau khi models đã rc=0"). Cột đột biến (bên phải) của N14, N18, N19 đều nhắm thẳng vào việc bảo vệ logic đổi thứ tự và gắn trần thời gian này. 
- **Đột biến có làm ĐỎ thật không?** **CÓ THẬT**. 
  - **N14:** Nếu đột biến "gọi `/usage` trước `models`", test sẽ ĐỎ vì Assert mock sẽ đếm hoặc bắt sai thứ tự (test yêu cầu đúng 1 lời gọi `models` trước, sau đó đến `/usage`).
  - **N18:** Test mô phỏng máy chưa đăng nhập. Nếu đột biến lén "gọi `/usage` trước `models`", nhánh gọi `/usage` sẽ bị treo vĩnh viễn (như đo ở dòng 4 mục 17). Điều này phá vỡ kỳ vọng của N18 là "exec kết thúc trong < trần" và "0 lời gọi /usage", chắc chắn ĐỎ.
  - **N19:** Đột biến "bỏ trần thời gian của /usage", khi gặp /usage treo, tiến trình `exec` cũng sẽ treo vô hạn. Nó vi phạm khẳng định "exec không treo" trong N19, chắn chắn ĐỎ.
- **Còn câu nào giả định `/usage` gọi trước `models` không?** **KHÔNG CÒN**. Toàn bộ văn bản đã được rà soát. Tại mục 13 có câu *"Thời gian /usage + agy models thêm vào mỗi lượt"*, đây thuần tuý là phép cộng thời gian (a+b) tính overhead, không hề ngụ ý về trình tự thời gian.

### 3. Findings

**Finding 1**
- `class_slug`: `phep_do_agy_models_settings_sai_rc`
- `vị trí`: Bảng mục 17, dòng cuối (`agy models --settings {…}`).
- `mức`: P2
- `bằng chứng`: Kết quả đo với agy 1.6.1 trả về mã lỗi **rc=1** kèm thông điệp `Error: flags provided but not defined: -settings` chứ không phải rc=0 như ghi chép.
- `đề xuất`: Sửa `rc=0` thành `rc=1` tại dòng 5 của bảng mục 17. (Kết luận logic phía sau "đừng truyền `--settings` cho `models`" không bị ảnh hưởng và vẫn chuẩn xác).

### Bảng lớp (Class Table)

| class_slug | mức | mô tả |
|---|---|---|
| `phep_do_agy_models_settings_sai_rc` | P2 | Ghi nhận sai mã thoát (rc) của lệnh agy models khi nhận cờ không hợp lệ trong phép đo nền ở mục 17. |

VERDICT: REQUEST_CHANGES
Đã nhận được toàn bộ kết quả đo từ tác vụ nền. Các kết quả này khớp hoàn toàn với những gì tôi đã đo đạc và trình bày ở kết luận (Finding 1) phía trên: `agy models` khi nhận cờ không hợp lệ sẽ trả về `rc=1`, còn `agy -p /usage` khi gặp yêu cầu đăng nhập sẽ bị treo và cắt bởi timeout (trả về `rc=124`).

Không có thay đổi nào thêm đối với verdict. Báo cáo review bên trên vẫn giữ nguyên giá trị.


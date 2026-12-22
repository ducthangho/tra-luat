# Sổ rà đặc tả Trust Folder

- R1 `2c85a3dda13110788da6d894cac9da30e1794e8217720fef7371c1bb4e805e58`.
- Antigravity R1 qua Common Launch trên Desktop, tuyến tài khoản đã đăng nhập. Run launcher `155252c2`. CLI kết thúc mã 3, `finished_reason=print_timeout`, 1 turn ghi trong đầu ra lỗi, response rỗng. Không có verdict và không phát lại R1.
- Claude Code qua API đã cấp chưa chạy. ASUS ngoại tuyến. Cloud hiện có Claude API preflight nhưng Common Launch chuẩn chặn trước spawn vì không đọc được Trust Folder trong profile mặc định. Không dùng model khác hay đường gọi khác để ghi thay verdict Claude Code.
- Codex mức suy luận high đọc R1 và mã canonical. Bản vá riêng `codex-patch-candidate.md`, SHA-256 `b3dd1a34531946f364bbcda5869fa3b811b49a06ad4049f2faa47221deb4aac1`. Đã áp dụng các chỉnh sửa vào R2, giữ R1 nguyên vẹn.
- R2 `867417f6fcb7895bb942700e6493be39738abd103b30c3bddb7171add1bafe84`. Vá các điểm: ma trận trạng thái/lý do/mã thoát đóng; không kiểm workspace/profile hay đọc trust với agent chưa hỗ trợ; metadata xuất từ cùng phép quan sát; không echo lỗi thô; phân biệt thao tác mạng trực tiếp và I/O ở ổ từ xa; ràng buộc cwd/user/profile/env tại biên spawn; không cho phép bypass chốt trust bằng cờ bỏ probe; đếm probe version riêng với child tác vụ.
- Kiểm cục bộ R2: parse được JSON mẫu, có 11 cặp quyết định và đúng một dòng mã 0 cho `DAT/exact_entry`. Bản công tác khớp từng byte với R2.
- Antigravity R2 qua Common Launch, model đã nhận diện `gemini-4-carbon-medium`, run `63d43cda`. CLI kết thúc mã 3 với `print_timeout`, không có verdict. Kiểm quota riêng sau đó qua launcher đạt `SUCCESS`, 0 turn. Chưa quy timeout cho quota.
- Codex kiểm phần hợp nhất R2 và ghi hai chỉnh sửa P3. R3 `19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1` giữ veto khi `CLAUDE_CONFIG_DIR` có mặt kể cả rỗng, và chốt mã 15 cho bất nhất tại biên trust trong khi giữ nguyên lỗi nền đã phát sinh.
- Antigravity R3 dùng tuyến ACP qua Common Launch Desktop, run `2e477c1e`, cùng tài khoản đã đăng nhập. Xác minh kết quả trên đúng SHA trước khi áp dụng verdict. Trạng thái bắt đầu chưa phải verdict.
- Lượt Antigravity R2 cũng hết print timeout và không có verdict. Sau đó dùng ACP qua cùng launcher, cùng tài khoản subscription, không chuyển sang API key.
- Antigravity R3: launcher run `2e477c1e`, session `d75ed4a5-9d0d-4339-bf60-33bd20db0e79`, mã thoát 0. Verdict độc lập `approve` trên đúng SHA-256 `19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1`, không có finding chặn. [Nguyên văn verdict](review-antigravity-r3.md).
- Ghi chú không chặn của Antigravity: packet B phải chốt tên token nguyên nhân đã lọc cho trường hợp lệch ràng buộc và wrapper. Việc này thuộc điều kiện chốt đặc tả riêng của B. Ghi tại sổ này, không đổi bytes của R3 đã được duyệt.
- Codex mức high đọc lại hai chỉnh sửa P3 trên cùng R3 và xác nhận đã xử lý. Đây là xác nhận kỹ thuật của phiên vá, không tính là verdict độc lập thứ hai.
- Trạng thái: R3 có **Antigravity approve**. Chưa có verdict Claude Code API, chưa đủ hai review được yêu cầu. Chưa đóng băng hay mở việc thi công.

## Bàn giao lượt Claude Code API

Đã chuẩn bị entry point `claude-review-r3.py` và bộ đọc chứng cứ launcher đi kèm. Script chỉ nhận ASUS, fixture đã cấp trust tại `D:\tl-win\wp1715-claude-jsonl\fixture` và exact Git HEAD. Nó từ chối document sai SHA, OAuth, endpoint không đúng, profile override và lần chạy đã có. Chỉ có mode `send` mới gọi model. Mode `preflight` chỉ kiểm fixture, launcher và auth. Mode `read` kiểm log launcher, exact input, session và verdict mà không gọi lại model.

Đã kiểm cú pháp, mẫu verdict, exact SHA của input và tính toàn vẹn bundle. ASUS vẫn ngoại tuyến khi kiểm lại. Chưa chuyển mã hay khởi chạy review model trên ASUS. Profile Cloud mặc định vẫn là điểm chặn đã biết. Không dùng kết quả Codex hoặc Antigravity thay verdict Claude Code.

## Kết quả thử lại trên Desktop

- Đã xác minh `DESKTOP-T9R33P2` có tuyến Anthropic chính thức. Claude CLI báo `api_key` và `firstParty` sau khi bỏ biến OAuth khỏi tiến trình thử. Dùng fixture tổng hợp `F:\wp1715-stdio-4c13\agy-launcher-subscription\fixture`, exact Git HEAD `089186ffca08fb0ddecc8f02e159644dfebcae50`.
- Qua console native chỉ dành cho fixture, chọn “Yes, I trust this folder” khi hộp thoại hiển thị đúng đường dẫn. Đọc lại profile mặc định thấy entry chính xác có `hasTrustDialogAccepted=true`. Đóng console mà không nhập prompt. Lượt thử pseudoconsole không hiện hộp thoại và không gửi prompt.
- Lượt qua npm CMD shim `380b087d` dừng tại giới hạn dòng lệnh của Windows, stdout 0 byte và stderr “The command line is too long.”. Chưa khởi chạy Claude cho prompt review đó.
- Common Launch 1.5.0 gọi executable Claude native ở lượt `200ff80c`, probe trust `DAT`, rc 0, một turn thành công. Claude Code qua Anthropic API báo model `claude-opus-5-5`, session `9889959f-477b-4ee4-a075-0efd98308241`. Đã kiểm run hoàn tất, đúng fingerprint lệnh, đúng SHA Git của fixture, đúng hash/độ dài stdout và đúng digest trong verdict.
- **Claude Code approve** đúng SHA-256 `19c2c17650636028a48bea2dba85e82f37aae20ddb6ed34fcc8b0a539c27eba1`. [Nguyên văn verdict](review-claude-r3.md).
- **R3 đủ hai verdict approve theo yêu cầu review**, có thể trình chốt đặc tả. Bản được duyệt giữ nguyên từng byte. Chưa mở việc thi công hay merge.

### Ghi chú không chặn khi triển khai

| Nguồn | Việc làm tại mốc tương ứng |
| --- | --- |
| Claude §2 | T1 kiểm đối số rỗng `--workspace ""` trước khi xét provider. Trả lỗi cú pháp mã 2 cho cả Claude, Codex và AGY. |
| Claude §2 | T1 từ chối cờ `--agent` hoặc `--workspace` lặp với mã 2. Test stdout rỗng, lý do lọc, không đọc trạng thái native. |
| Claude §3 | Skill hướng dẫn kiểm nguyên dạng đường dẫn Windows khi xảy ra `entry_missing`. Không tự gộp hoa/thường ngoài quy tắc của A. |
| Claude §3 | T1 thêm ca đối chiếu cùng mã thoát giữa output người đọc và `--json`. |
| Antigravity §4 | Packet B chốt token đã lọc cho lệch ràng buộc và wrapper chưa chứng minh đích. |

# Windows UI Automation trong Chrome

Đây là quy trình cho phiên tương tác Windows của chính người dùng. Không cần cổng gỡ lỗi, cookie, hồ sơ sao chép hay quyền quản trị. Dùng giao diện người dùng khi chủ máy yêu cầu. Đầu tiên kiểm tra `list_devices` và tên máy (nếu làm từ xa). Mở một cửa sổ Chrome thông thường dẫn đến trang đã chọn. Không mở lại nếu đã có đúng cửa sổ. Không điều khiển qua tọa độ mù.

## Xác định đích

- **Antigravity Web (`-Site Antigravity`)**: dùng `https://antigravity.google.com`. Mở **Customizations → Skills** (hoặc **Plugins → Skills**), nhấn **`+` / `Add Skill`** rồi chọn thư mục skill đã qua kiểm tra `--profile antigravity-remote --hash` (`≤ 2 MiB`, `≤ 100 tệp`). Skill đã tải lên sẽ lưu theo tài khoản và tự động nạp trong các phiên Remote Agent.
- **ChatGPT cá nhân (`-Site ChatGPT`)**: dùng `https://chatgpt.com/plugins` hoặc `https://chatgpt.com/skills`. Chọn Kỹ năng (`Skills`), Thêm kỹ năng (`Add`), Tải lên từ máy tính (`Upload from your computer`) rồi chọn tệp `.zip`.
- **Claude.ai cá nhân (`-Site Claude`)**: dùng `https://claude.ai/customize/skills/yours` (có thể chuyển hướng tới `https://claude.ai/plugins/yours`). Kiểm tra mục cá nhân, mở `Add → Upload plugin` hoặc `Create skill → Upload a skill` theo nhãn thật. Không chia sẻ cho tổ chức.
- **Codex Cloud (`-Site Codex`)**: ZIP không dùng để cấu hình trang Environments. Đặt thư mục skill ở `.agents/skills` của workspace/repo được phép hoặc `~/.agents/skills` cho người dùng của máy Cloud đó.
- Gặp đăng nhập, MFA/2FA, CAPTCHA, quyền quản trị hoặc yêu cầu xem xét, dừng ngay và báo chủ tài khoản. Không đọc ô mật khẩu, không lấy dữ liệu đăng nhập và không tương tác với UAC.

## Chạy từng bước

Dùng PowerShell Windows trong phiên tương tác. Dùng `-Action List` để tìm cửa sổ Chrome khớp trang đích, sau đó `-Action Inspect` với `-WindowId` vừa tìm. Chỉ sử dụng kết quả khi đúng host và đúng tài khoản cá nhân.

~~~powershell
$ui = '.\scripts\windows-uia.ps1'

# Ví dụ với ChatGPT (tải tệp ZIP):
& $ui -Site ChatGPT -Action List
& $ui -Site ChatGPT -Action Inspect -WindowId $id
& $ui -Site ChatGPT -Action Select -WindowId $id -Role TabItem -Label 'Ky nang'
& $ui -Site ChatGPT -Action Select -WindowId $id -Role Button -Label 'Them ky nang'
& $ui -Site ChatGPT -Action Select -WindowId $id -Role MenuItem -Label 'Tai len tu may tinh'
& $ui -Site ChatGPT -Action Upload -WindowId $id -ZipPath $zip -Sha256 $expectedZipSha

# Ví dụ với Antigravity Web (tải thư mục Personal Skill lên cho Remote Agent):
$meta = python .\scripts\install.py $skillDir --profile antigravity-remote --hash | ConvertFrom-Json
& $ui -Site Antigravity -Action List
& $ui -Site Antigravity -Action Inspect -WindowId $id
& $ui -Site Antigravity -Action Select -WindowId $id -Role Button -Label 'Add Skill'
& $ui -Site Antigravity -Action Upload -WindowId $id -FolderPath $skillDir -Sha256 $meta.tree_sha256
~~~

Mỗi bước đọc lại cây giao diện. `Label` là nhãn chính xác (có thể bỏ dấu tiếng Việt). Khi dùng `-Action Upload`, phải có đúng một hộp chọn `#32770` thuộc cửa sổ Chrome đã xác minh, đối chiếu SHA-256 của tệp `.zip` (với `-ZipPath`) hoặc mã băm cây thư mục `tree_sha256` kèm ngưỡng 100 tệp / 2 MiB (với `-FolderPath`), và kiểm tra ô đường dẫn đã nhận đúng chuỗi trước khi nhấn nút xác nhận. Chỉ báo đã cài sau khi thấy tên skill xuất hiện trong danh sách cá nhân trên trang.

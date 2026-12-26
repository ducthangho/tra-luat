# Chrome cho Antigravity Web, ChatGPT, Claude.ai và Codex Cloud

Với phiên Chrome đang mở, đọc [windows-uia.md](windows-uia.md) trước. Với Antigravity (Local, Remote Agent & GitHub), đọc [antigravity.md](antigravity.md) trước. Mục dưới là phương án Playwright độc lập. Claude có thể chuyển sang `claude.ai/plugins/yours`. Codex Cloud cần kiểm tra phạm vi cài đặt thực tế.

## Mở đúng phiên

Mở một dịch vụ mỗi lần trên đúng máy bằng Chrome có giao diện. Chỉ tạo môi trường Python riêng và cài `playwright` nếu đã được phép. Ví dụ:

~~~powershell
$py = '.\browser-env\Scripts\python.exe'
$ui = '.\cai-dat-skill\scripts\browser.py'
& $py $ui antigravity --wait 600
~~~

Các giá trị `site` hỗ trợ gồm:
- `antigravity`: giao diện web `https://antigravity.google.com/` (mục **Customizations → Skills** hoặc **Plugins → Skills** để tải thư mục Personal Skills cho Remote Agent).
- `gpt`: trang Plugins/Skills của ChatGPT (`https://chatgpt.com/plugins`).
- `editor`: trình tạo skill ChatGPT (`https://chatgpt.com/skills/editor`).
- `claude`: trang Skills cá nhân của Claude.ai (`https://claude.ai/customize/skills/yours`).
- `codex`: trang môi trường Codex Cloud (`https://chatgpt.com/codex/settings/environments`).

Script sử dụng Chrome riêng trong `%LOCALAPPDATA%\SkillBrowser\<hồ-sơ>` (`gpt` cho ChatGPT/Codex, `claude` cho Claude, `antigravity` cho Antigravity) và không mở cổng điều khiển từ xa. Chỉ sử dụng trên máy cá nhân tin cậy. Đóng cửa sổ riêng sau khi hoàn tất trước khi chạy lệnh mới. Nếu xuất hiện `HANDOFF`, chuyển ngay cho chủ máy. Nếu xác minh lặp lại, dừng tự động hóa và dùng giao diện thông thường. Không thay đổi cơ chế bảo vệ.

## Đọc trước, thao tác sau

Chạy không có `--step` để xem các nút (`controls`), ô tải tệp (`upload_fields`) và ô tải thư mục (`dir_upload_fields`) hiện có trên trang. Không suy đoán tài khoản hoặc kết luận đã cài. Chủ máy phải xác minh đúng tài khoản và phạm vi cá nhân. Tạo chuỗi `--step` dựa vào nhãn và vai trò quan sát thực tế; không ghép chuỗi tùy ý do trang cung cấp vào lệnh shell.

Kiểm tra nguồn, nội dung và mã SHA-256 trước. Chỉ khi người dùng yêu cầu cài đúng gói này và xác nhận đúng phạm vi mới dùng `--apply`:

~~~powershell
# Ví dụ 1: Tải ZIP đơn skill lên ChatGPT
$zip = '.\cai-dat-skill.zip'
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash
& $py $ui gpt --step 'tab=Skills' --step 'button=Add' --step 'choose-menu=Upload from your computer' --zip $zip --sha256 $hash --apply --wait 90

# Ví dụ 2: Tải thư mục Personal Skill (<= 2 MiB, <= 100 tệp) lên Antigravity Web cho Remote Agent
$dir = 'C:\Users\admin\.agents\skills\cai-dat-skill'
$meta = python .\cai-dat-skill\scripts\install.py $dir --profile antigravity-remote --hash | ConvertFrom-Json
& $py $ui antigravity --skill cai-dat-skill --step 'button=Add Skill' --dir $dir --sha256 $meta.tree_sha256 --apply --wait 90
~~~

Với nút mở hộp chọn tệp/thư mục dùng `choose=NHÃN`, với menu dùng `choose-menu=NHÃN`. Nếu trang có đúng một `input[type=file]` hoặc `input[type=file][webkitdirectory]`, dùng `upload=field` hoặc `upload=dir`. Sau khi nộp, kiểm tra trạng thái Installed/hiển thị tên skill trong tài khoản. Nếu `Needs Review`, báo chủ tài khoản; nếu `Blocked`, dừng.

- **Antigravity Web (`antigravity.google.com`)**: dùng **Customizations → Skills** (hoặc **Plugins → Skills**) → **`+` / `Add Skill`** để tải thư mục skill (`≤ 2 MiB`, `≤ 100 tệp`). Ngoài cách này, ưu tiên đồng bộ qua kho GitHub riêng tư (`.agents/skills/<name>`) theo [antigravity.md](antigravity.md).
- **ChatGPT**: dùng [Plugins](https://chatgpt.com/plugins) → Skills → Add → Upload from your computer với `.zip` từng skill. Không upload vào Admin console hay publish. [OpenAI Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
- **Claude.ai**: dùng [Skills](https://claude.ai/customize/skills/yours) theo [hướng dẫn Anthropic](https://support.claude.com/en/articles/12512180-use-skills-in-claude). Không tự bật quyền thực thi mã hay chia sẻ tổ chức.
- **Codex Cloud**: dùng [Environments](https://chatgpt.com/codex/settings/environments). Không tải ZIP vào trang cấu hình môi trường; skill dự án đặt ở `.agents/skills` trong repo được phép (dùng chung cách lưu `--store-repo` với Antigravity Remote Agent).

Trợ lý chỉ hỗ trợ tập nút giới hạn. Nếu trang đổi bố cục hoặc thiếu nút, chuyển cho người dùng thao tác trực tiếp và không báo thành công giả.
